"""Private Zot handoff checks. All network and cluster calls use fixtures."""
from contextlib import nullcontext
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("registry_host", Path(__file__).parents[1] / "registry/host.py")
host = importlib.util.module_from_spec(spec)
spec.loader.exec_module(host)


def deployment():
    return {"status": {"readyReplicas": 1},
            "spec": {"strategy": {"type": "Recreate"}, "replicas": 1,
                     "template": {"spec": {"serviceAccountName": "registry-sa",
                                           "securityContext": {"seccompProfile": {"type": "RuntimeDefault"}},
                                           "nodeSelector": {"node": "registry"},
                                           "volumes": [{"name": "production"}],
                                           "containers": [{"name": "zot", "image": host.SOURCE}]}}}}


class HostTests(unittest.TestCase):
    def test_pull_check_uses_only_the_pinned_image_and_reader(self):
        pod = host.probe(deployment())["spec"]
        self.assertNotIn("volumes", pod)
        self.assertFalse(pod["automountServiceAccountToken"])
        self.assertEqual(pod["imagePullSecrets"], [{"name": "zot-ghcr-pull"}])
        self.assertEqual(pod["nodeSelector"], {"node": "registry"})
        container, = pod["containers"]
        self.assertEqual(container["image"], "ghcr.io/hexalith/zot@" + host.DIGEST)
        self.assertEqual(container["imagePullPolicy"], "Always")
        self.assertEqual(container["args"], ["--version"])
        self.assertTrue(container["securityContext"]["runAsNonRoot"])
        self.assertNotIn("volumeMounts", container)

    def test_foreign_namespace_and_deployment_drift_stop(self):
        with patch.object(host, "kubectl", return_value=b'{"metadata":{"uid":"other"}}'):
            with self.assertRaises(SystemExit):
                host.cluster()
        namespace = b'{"metadata":{"uid":"4eed62db-7d25-4d17-98ab-bf4989a21537"}}'
        for change in ({"replicas": 2}, {"strategy": {"type": "RollingUpdate"}}):
            doc = deployment()
            doc["spec"].update(change)
            with patch.object(host, "kubectl", side_effect=[namespace, json.dumps(doc)]):
                with self.assertRaises(SystemExit):
                    host.cluster()

    def test_archive_mismatch_stops_before_upload(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "wrong.tar"
            path.write_bytes(b"fixture")
            with patch.object(host.subprocess, "check_output") as run:
                with self.assertRaises(SystemExit):
                    host.verify_archive(path)
                run.assert_not_called()

    def test_package_existing_or_appearing_during_login_stops_upload(self):
        for checks in ([False], [True, False]):
            with patch.object(host, "package_missing", side_effect=checks), \
                    patch.object(host, "login", return_value=nullcontext(("file", {}))), \
                    patch.object(host.subprocess, "run") as run:
                with self.assertRaises(SystemExit):
                    host.publish("oci-archive:fixture")
                run.assert_not_called()

    def test_foreign_or_personal_reader_rejected(self):
        with patch.object(host.subprocess, "check_output", return_value="machine-account\n"):
            for name in (host.PUBLISHER, "outside", "machine", ""):
                with self.assertRaises(SystemExit):
                    host.check_reader(name)
            host.check_reader("Machine-account")

    def test_private_package_required(self):
        for visibility, user in (("public", "fixture"), ("internal", "fixture")):
            with patch.object(host.subprocess, "check_output",
                              return_value=json.dumps({"name": "zot", "visibility": visibility})), \
                    patch.object(host, "check_reader"), patch.object(host, "login") as login:
                with self.assertRaises(SystemExit):
                    host.install_reader(user)
                login.assert_not_called()

    def test_reader_scope_and_identity_checked_before_handoff(self):
        def fake_login(command, **kwargs):
            path = Path(command[command.index("--compat-auth-file") + 1])
            path.write_text(json.dumps({"auths": {"ghcr.io": {"auth": "fixture"}}}))

        for login, scopes, accepted in (
            ("other", "read:packages", False),
            ("fixture", "read:packages, write:packages", False),
            ("fixture", "repo, read:packages", False),
            ("fixture", "read:packages", True),
        ):
            with self.subTest(login=login, scopes=scopes), patch.object(host.os, "isatty", return_value=True), \
                    patch.object(host.subprocess, "run", side_effect=fake_login), \
                    patch.object(host, "HTTPSConnection") as conn:
                response = conn.return_value.getresponse.return_value
                response.status = 200
                response.read.return_value = json.dumps({"login": login})
                response.getheader.return_value = scopes
                if accepted:
                    with host.login("fixture", True) as (path, _):
                        self.assertTrue(path.is_file())
                    self.assertFalse(path.exists())
                else:
                    with self.assertRaises(SystemExit), host.login("fixture", True):
                        self.fail("unexpected reader accepted")

    def test_pull_check_cleanup_when_build_id_is_wrong(self):
        commands = []

        def kube(*args, **kwargs):
            commands.append(args)
            return b"pod/fixture" if args[:2] == ("create", "-f") else b""

        with patch.object(host, "check_reader"), patch.object(host, "check_private"), patch.object(host, "cluster", return_value=deployment()), \
                patch.object(host, "login", return_value=nullcontext(("file", {}))), \
                patch.object(host, "verify_remote"), patch.object(host, "kubectl", side_effect=kube):
            with self.assertRaises(SystemExit):
                host.install_reader("fixture")
            self.assertEqual(commands[0][:4], ("create", "secret", "generic", "zot-ghcr-pull"))
            self.assertEqual(commands[-1][:2], ("delete", "pod/fixture"))
            self.assertFalse(any("deploy" in cmd for cmd in commands))

    def test_wrong_digest_prevents_creating_secret(self):
        with patch.object(host, "check_reader"), patch.object(host, "check_private"), patch.object(host, "kubectl") as kube, \
                patch.object(host, "login", return_value=nullcontext(("file", {}))), \
                patch.object(host.subprocess, "check_output", return_value=b"unexpected"):
            with self.assertRaises(SystemExit):
                host.install_reader("fixture")
            kube.assert_not_called()


if __name__ == "__main__":
    unittest.main()
