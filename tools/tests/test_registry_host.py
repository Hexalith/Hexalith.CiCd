"""Private Zot handoff and registry protection checks. All network and cluster calls use fixtures."""
from contextlib import nullcontext
from copy import deepcopy
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch

REGISTRY_DIR = Path(__file__).parents[1] / "registry"


def load_registry_module(name, filename):
    spec = importlib.util.spec_from_file_location(name, REGISTRY_DIR / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


host = load_registry_module("registry_host", "host.py")
qualify = load_registry_module("registry_qualify", "qualify.py")


def deployment():
    return {"status": {"readyReplicas": 1},
            "spec": {"strategy": {"type": "Recreate"}, "replicas": 1,
                     "template": {"spec": {"serviceAccountName": "registry-sa",
                                           "securityContext": {"seccompProfile": {"type": "RuntimeDefault"}},
                                           "nodeSelector": {"node": "registry"},
                                           "volumes": [{"name": "production"}],
                                           "containers": [{"name": "zot", "image": host.SOURCE}]}}}}


class HostTests(unittest.TestCase):
    def test_retired_candidate_cannot_start_hosting(self):
        for flag in ("--publish", "--reader", "--check"):
            with self.subTest(flag=flag), patch("sys.argv", ["host.py", flag, "fixture"]), \
                    patch.object(host.subprocess, "check_output") as run:
                with self.assertRaisesRegex(SystemExit, "retired"):
                    host.main()
                run.assert_not_called()

    def test_probe_must_run_on_the_ready_registry_node(self):
        deploy = deployment()
        deploy["spec"]["selector"] = {"matchLabels": {"app": "registry"}}
        pod = {"metadata": {}, "spec": {"nodeName": "registry-a"},
               "status": {"conditions": [{"type": "Ready", "status": "True"}]}}
        for node in ("registry-b", "registry-a"):
            with patch.object(host, "kubectl", side_effect=[
                    json.dumps({"items": [pod]}), json.dumps({"spec": {"nodeName": node}})]):
                if node == "registry-b":
                    with self.assertRaisesRegex(SystemExit, "node"):
                        host.verify_node(deploy, "pod/check")
                else:
                    host.verify_node(deploy, "pod/check")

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

    def test_login_requires_private_tmpdir_before_running_skopeo(self):
        for env in ({}, {"TMPDIR": ""}, {"TMPDIR": "/nonexistent-hexalith-tmpdir"}):
            with self.subTest(env=env), patch.dict(os.environ, env, clear=True), \
                    patch.object(host.os, "isatty", return_value=True), \
                    patch.object(host.subprocess, "run") as run:
                with self.assertRaisesRegex(SystemExit, "TMPDIR"), host.login("fixture", True):
                    self.fail("login accepted missing or invalid TMPDIR")
                run.assert_not_called()

    def test_reader_scope_and_identity_checked_before_handoff(self):
        def fake_login(command, **kwargs):
            path = Path(command[command.index("--compat-auth-file") + 1])
            path.write_text(json.dumps({"auths": {"ghcr.io": {"auth": "fixture"}}}))

        with tempfile.TemporaryDirectory() as tmpdir:
            for login, scopes, accepted in (
                ("other", "read:packages", False),
                ("fixture", "read:packages, write:packages", False),
                ("fixture", "repo, read:packages", False),
                ("fixture", None, False),
                ("fixture", "read:packages", True),
            ):
                with self.subTest(login=login, scopes=scopes), \
                        patch.dict(os.environ, {"TMPDIR": tmpdir}), \
                        patch.object(host.os, "isatty", return_value=True), \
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


def apply_rfc6902(document, operations):
    """Minimal stdlib RFC 6902 applier for move/add operations in tests."""
    result = deepcopy(document)

    def resolve(pointer):
        parts = [part.replace("~1", "/").replace("~0", "~") for part in pointer.lstrip("/").split("/")]
        target = result
        for part in parts[:-1]:
            target = target[part]
        return target, parts[-1]

    for op in operations:
        kind = op["op"]
        if kind == "move":
            src_parent, src_key = resolve(op["from"])
            value = src_parent.pop(src_key)
            dst_parent, dst_key = resolve(op["path"])
            dst_parent[dst_key] = value
        elif kind == "add":
            parent, key = resolve(op["path"])
            if key == "-" and isinstance(parent, list):
                parent.append(deepcopy(op["value"]))
            else:
                parent[key] = deepcopy(op["value"])
        else:
            raise AssertionError(f"Unexpected RFC 6902 op in ACL patch: {kind}")
    return result


class RegistryProtectionTests(unittest.TestCase):
    def baseline_config(self):
        rules = {"policies": [
            {"users": [qualify.RELEASE, qualify.LEGACY], "actions": ["read", "create", "update"]},
            {"users": [qualify.READER], "actions": ["read"]},
        ]}
        return {
            "http": {
                "accessControl": {
                    "adminPolicy": {"users": ["fixture-admin"], "actions": ["read", "create", "update", "delete"]},
                    "repositories": {key: deepcopy(rules) for key in ("tenants", "tenants/**", "tenants-api", "tenants-api/**")},
                }
            }
        }

    def test_acl_patch_restricts_backfill_to_exact_tenants_api_and_preserves_other_grants(self):
        patch_bytes = (REGISTRY_DIR / "tenants-api.json").read_bytes()
        self.assertEqual(hashlib.sha256(patch_bytes).hexdigest(), qualify.PATCH)
        operations = json.loads(patch_bytes)
        source = self.baseline_config()
        patched = apply_rfc6902(source, operations)
        repos = patched["http"]["accessControl"]["repositories"]

        self.assertNotIn("tenants-api/**", repos)
        self.assertIn("tenants-api/*/**", repos)
        self.assertEqual(repos["tenants-api/*/**"], source["http"]["accessControl"]["repositories"]["tenants-api/**"])
        self.assertEqual(repos["tenants"], source["http"]["accessControl"]["repositories"]["tenants"])
        self.assertEqual(repos["tenants/**"], source["http"]["accessControl"]["repositories"]["tenants/**"])

        backfill_repos = [
            repo for repo, rule in repos.items()
            for entry in rule["policies"]
            if qualify.BACKFILL in entry["users"]
        ]
        self.assertEqual(backfill_repos, ["tenants-api"])
        self.assertNotIn(qualify.BACKFILL, patched["http"]["accessControl"]["adminPolicy"]["users"])

        added = repos["tenants-api"]["policies"][-1]
        self.assertEqual(added["users"], [qualify.BACKFILL])
        self.assertEqual(added["actions"], ["read", "create"])
        self.assertEqual(len(added["conditions"]), 1)
        self.assertEqual(
            added["conditions"][0]["expression"],
            "req.repository == 'tenants-api' && (req.action == 'read' || req.tag == '' || req.tag == '8.2.0')",
        )
        # Ordinary and reader policies on tenants-api remain intact.
        self.assertEqual(repos["tenants-api"]["policies"][:-1], source["http"]["accessControl"]["repositories"]["tenants-api"]["policies"])

    def test_qualify_policy_rejects_drift_broadened_reader_and_preexisting_backfill(self):
        fake_jsonpatch = SimpleNamespace(apply_patch=apply_rfc6902)
        with patch.dict(sys.modules, {"jsonpatch": fake_jsonpatch}):
            source = self.baseline_config()
            raw = json.dumps(source)
            with self.assertRaisesRegex(RuntimeError, "Config drift"):
                qualify.policy({"data": {"config.json": raw}})

            # Match BASE for the synthetic config so later guards are exercised directly.
            with patch.object(qualify, "BASE", hashlib.sha256(raw.encode()).hexdigest()):
                expected = apply_rfc6902(source, json.loads((REGISTRY_DIR / "tenants-api.json").read_bytes()))
                target_hash = hashlib.sha256(json.dumps(expected, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
                with patch.object(qualify, "TARGET", target_hash):
                    self.assertEqual(qualify.policy({"data": {"config.json": raw}}), expected)

                # Broadened pull account fails closed.
                broadened = deepcopy(source)
                broadened["http"]["accessControl"]["repositories"]["tenants"]["policies"][1]["actions"] = ["read", "create"]
                broadened_raw = json.dumps(broadened)
                with patch.object(qualify, "BASE", hashlib.sha256(broadened_raw.encode()).hexdigest()):
                    with self.assertRaisesRegex(RuntimeError, "Pull account broadened"):
                        qualify.policy({"data": {"config.json": broadened_raw}})

                # Pre-existing backfill account or admin reader fails closed.
                admin_reader = deepcopy(source)
                admin_reader["http"]["accessControl"]["adminPolicy"]["users"].append(qualify.READER)
                admin_reader_raw = json.dumps(admin_reader)
                with patch.object(qualify, "BASE", hashlib.sha256(admin_reader_raw.encode()).hexdigest()):
                    with self.assertRaisesRegex(RuntimeError, "Unexpected role"):
                        qualify.policy({"data": {"config.json": admin_reader_raw}})

    def test_deployment_template_pins_preconditions_and_excludes_retired_digest(self):
        self.assertFalse((REGISTRY_DIR / "deployment.json").exists())
        template_text = (REGISTRY_DIR / "deployment.json.j2").read_text(encoding="utf-8")
        self.assertNotIn(host.RETIRED.removeprefix("sha256:"), template_text)
        ops = json.loads(template_text)
        tests = [op for op in ops if op["op"] == "test"]
        mutations = [op for op in ops if op["op"] != "test"]
        self.assertEqual(len(tests), 7)
        self.assertEqual(
            {(op["path"], json.dumps(op["value"], sort_keys=True)) for op in tests},
            {
                ("/metadata/namespace", '"registry-distribution"'),
                ("/metadata/name", '"distribution-registry"'),
                ("/metadata/resourceVersion", '"61811490"'),
                ("/spec/replicas", "1"),
                ("/spec/strategy/type", '"Recreate"'),
                ("/spec/template/spec/containers/0/name", '"zot"'),
                ("/spec/template/spec/containers/0/image", json.dumps(host.SOURCE)),
            },
        )
        self.assertEqual(
            mutations,
            [
                {"op": "add", "path": "/spec/template/spec/imagePullSecrets", "value": [{"name": "zot-ghcr-pull"}]},
                {
                    "op": "replace",
                    "path": "/spec/template/spec/containers/0/image",
                    "value": "ghcr.io/hexalith/zot@sha256:[[ qualified_manifest_sha256 ]]",
                },
            ],
        )

    def test_zot_patch_bundle_and_qualification_pins_stay_consistent(self):
        base_patch = (REGISTRY_DIR / "zot-v2.1.20.patch").read_bytes()
        create_only = (REGISTRY_DIR / "create-only.patch").read_bytes()
        combined = hashlib.sha256(base_patch + create_only).hexdigest()
        short = combined[:8]
        self.assertEqual(combined, "a74b2264ac06872d70c49e1b3a2339e8d148821c3a9feb47c2be8513d995c743")

        dockerfile = (REGISTRY_DIR / "Dockerfile").read_text(encoding="utf-8")
        self.assertIn(f"FROM {host.SOURCE}", dockerfile)
        self.assertIn(f'org.opencontainers.image.version="v2.1.20-hexalith.{short}"', dockerfile)
        self.assertIn(f'com.hexalith.zot.patch.sha256="{combined}"', dockerfile)

        verify_sh = (REGISTRY_DIR / "verify.sh").read_text(encoding="utf-8")
        self.assertIn(combined, verify_sh)
        self.assertIn("zot-v2.1.20.patch", verify_sh)
        self.assertIn("create-only.patch", verify_sh)
        self.assertIn(f"-hexalith.{short}", verify_sh)

        host_src = (REGISTRY_DIR / "host.py").read_text(encoding="utf-8")
        self.assertIn(f"-hexalith.{short}", host_src)
        self.assertEqual(host.TAG, "ghcr.io/hexalith/zot:2.1.20-hexalith.2")
        self.assertEqual(host.DIGEST, host.RETIRED)
        self.assertEqual(host.ARCHIVE, host.RETIRED_ARCHIVE)

        base_text = base_patch.decode("utf-8")
        self.assertIn('immutableRepository      = "tenants-api"', base_text)
        self.assertIn("zerr.ErrManifestConflict", base_text)
        self.assertIn("http.StatusConflict", base_text)

        create_text = create_only.decode("utf-8")
        self.assertIn('user.GetUsername() != "hexalith-tenants-api-backfill"', create_text)
        self.assertIn("(!retry || existing.Digest != mDigest)", create_text)

    def test_concurrent_race_harness_rejects_duplicate_winners_and_verifies_single_winner(self):
        acl = self.baseline_config()["http"]["accessControl"]
        headers = {
            user: {"Authorization": "Basic Zml4dHVyZQ==", "Content-Type": qualify.MEDIA, "Accept": qualify.MEDIA}
            for user in (qualify.BACKFILL, qualify.RELEASE, qualify.LEGACY, qualify.READER, "fixture-admin")
        }

        def run_stub(allow_duplicate_winners, *, stock, mode):
            lock = threading.Lock()
            stored = {}

            class Handler(BaseHTTPRequestHandler):
                def log_message(self, format, *args):
                    pass

                def do_PUT(self):
                    length = int(self.headers.get("Content-Length", "0"))
                    body = self.rfile.read(length)
                    with lock:
                        if qualify.TAG not in stored or allow_duplicate_winners:
                            stored[qualify.TAG] = body
                            status = 201
                        else:
                            status = 409
                    self.send_response(status)
                    self.end_headers()

                def do_GET(self):
                    with lock:
                        body = stored.get(qualify.TAG)
                    self.send_response(200 if body is not None else 404)
                    self.end_headers()
                    if body is not None:
                        self.wfile.write(body)

            server = ThreadingHTTPServer((qualify.LOCAL, 0), Handler)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                qualify.race(server.server_address[1], headers, acl, stock=stock, mode=mode)
            finally:
                server.shutdown()
                server.server_close()

        for mode in ("backfill", "mixed", "identical"):
            with self.subTest(mode=mode):
                run_stub(False, stock=False, mode=mode)
                run_stub(True, stock=True, mode=mode)
                with self.assertRaisesRegex(RuntimeError, "fail closed"):
                    run_stub(True, stock=False, mode=mode)


if __name__ == "__main__":
    unittest.main()
