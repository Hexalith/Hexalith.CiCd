"""Offline behavior checks for the verification-only Option B1 controller."""
from contextlib import redirect_stdout
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import verify_option_b1 as verify


def digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


class Response(io.BytesIO):
    status = 200

    def getheader(self, name, default):
        return default


class OptionB1Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        env = patch.dict(os.environ, {
            "RUNNER_ENVIRONMENT": "github-hosted", "RUNNER_ARCH": "X64", "RUNNER_OS": "Linux",
            "RUNNER_TEMP": tmp.name, "GITHUB_STEP_SUMMARY": str(self.root / "summary"),
            "GITHUB_REPOSITORY": "Hexalith/Hexalith.CiCd", "GITHUB_REF": "refs/heads/main",
            "GITHUB_EVENT_NAME": "workflow_dispatch", "GITHUB_SHA": "a" * 40,
            "GITHUB_RUN_ID": "145", "GITHUB_RUN_ATTEMPT": "2", "PRIOR_STATUS": "success",
            "REGISTRY_PULL_USERNAME": "test", "REGISTRY_PULL_PASSWORD": "inert",
        }, clear=True)
        env.start()
        self.addCleanup(env.stop)
        self.https = self.enterContext(patch.object(verify.http.client, "HTTPSConnection"))
        self.output = self.enterContext(redirect_stdout(io.StringIO()))
        self.receipt = self.root / "option-b1.json"

    def test_only_hosted_main_dispatch_and_same_attempt(self):
        for key, value in [("GITHUB_REF", "refs/heads/other"), ("GITHUB_EVENT_NAME", "push"),
                           ("RUNNER_ENVIRONMENT", "self-hosted"), ("GITHUB_REPOSITORY", "untrusted/fork")]:
            with self.subTest(key=key), patch.dict(os.environ, {key: value}):
                self.assertRaises(verify.Mismatch, verify.main, "init")
        verify.main("init")
        os.environ["GITHUB_RUN_ATTEMPT"] = "3"
        self.assertRaises(verify.Mismatch, verify.main, "images")
        self.https.assert_not_called()

    def test_no_secret_no_pull_and_all_targets_accounted_for(self):
        del os.environ["REGISTRY_PULL_PASSWORD"]
        verify.main("init")
        self.assertFalse(verify.main("images"))
        self.https.assert_not_called()
        rows = json.loads(self.receipt.read_text())["checks"]
        for repo in ["tenants", "eventstore", "hexalith-folders-server",
                     "hexalith-folders-ui", "hexalith-folders-workers"]:
            self.assertEqual("failed", rows[repo]["status"])
        self.assertFalse(verify.main("finish"))

    def test_denial_redirect_and_transport_errors_never_leak_credentials_or_retry(self):
        for status in [401, 403, 307]:
            response = Response(b"private data")
            response.status = status
            self.https.return_value.getresponse.return_value = response
            result = verify.attempt(verify.image, "eventstore")
            self.assertEqual({"status": "failed", "reason": f"Registry manifest HTTP {status}"}, result)
        self.assertEqual(3, self.https.call_count)
        self.https.return_value.request.side_effect = OSError("private data")
        verify.main("init")
        self.assertFalse(verify.main("images"))
        for secret in ("inert", "private data", "Authorization"):
            self.assertNotIn(secret, self.receipt.read_text() + self.output.getvalue())

    def pull(self, *, mismatch=None, layer=b"layer"):
        _, module, version, revision = verify.IMAGES["eventstore"]
        labels = {"source": "https://github.com/Hexalith/Hexalith.EventStore",
                  "revision": revision, "version": version}
        if mismatch in labels:
            labels[mismatch] = "wrong"
        details = {"architecture": "arm64" if mismatch == "platform" else "amd64", "os": "linux",
                   "config": {"Labels": {"org.opencontainers.image." + k: v for k, v in labels.items()}}}
        config = json.dumps(details).encode()
        manifest = {"schemaVersion": 2, "mediaType": verify.MANIFEST_TYPES[0],
                    "config": {"digest": digest(config), "size": len(config)},
                    "layers": [{"digest": digest(b"layer"), "size": 5}]}
        if mismatch == "index":
            manifest["mediaType"] = "application/vnd.oci.image.index.v1+json"
        data = json.dumps(manifest).encode()
        sha = "0" * 64 if mismatch == "digest" else hashlib.sha256(data).hexdigest()
        self.https.return_value.getresponse.side_effect = [Response(data), Response(config), Response(layer)]
        with patch.dict(verify.IMAGES, {"eventstore": (sha, module, version, revision)}):
            return verify.image("eventstore")

    def test_full_child_pull_authenticates_every_get_and_reads_layers(self):
        result = self.pull()
        self.assertEqual(1, result["verified_layers"])
        requests = self.https.return_value.request.call_args_list
        self.assertEqual(3, len(requests))
        for call in requests:
            self.assertEqual("GET", call.args[0])
            self.assertTrue(call.args[1].startswith("/v2/eventstore/"))
            self.assertTrue(call.kwargs["headers"]["Authorization"].startswith("Basic "))
        self.assertEqual("/v2/eventstore/manifests/" + result["child"].split("@")[1], requests[0].args[1])
        self.assertEqual("/v2/eventstore/blobs/" + digest(b"layer"), requests[2].args[1])

    def test_wrong_digest_index_platform_labels_or_corrupt_layer_fail(self):
        for field in ("digest", "index", "platform", "source", "version", "revision"):
            with self.subTest(field=field), self.assertRaises(verify.Mismatch):
                self.pull(mismatch=field)
        self.assertRaises(verify.Mismatch, self.pull, layer=b"wrong")

    def test_missing_gateway_or_failed_step_keeps_gate_closed(self):
        verify.main("init")
        report = json.loads(self.receipt.read_text())
        rows = report["checks"]
        self.assertEqual(11, len(rows))
        for row in rows.values():
            row["status"] = "pass"
        rows["eventstore"]["status"] = "unrun"
        self.assertFalse(verify.complete(rows))
        del rows["eventstore"]
        self.assertFalse(verify.complete(rows))
        for repo, (sha, module, version, revision) in verify.IMAGES.items():
            rows[repo] = {"status": "pass", "child": f"{verify.REGISTRY}/{repo}@sha256:{sha}",
                          "platform": "linux/amd64", "verified_layers": 1,
                          "labels": {"source": "https://github.com/Hexalith/Hexalith." + module,
                                     "version": version, "revision": revision}}
        with patch.dict(rows["eventstore"], child=rows["tenants"]["child"]):
            self.assertFalse(verify.complete(rows))
        self.receipt.write_text(json.dumps(report))
        with patch.dict(os.environ, PRIOR_STATUS="failure"):
            self.assertFalse(verify.main("finish"))
        self.assertTrue(verify.main("finish"))
        record = json.loads(self.receipt.read_text())
        self.assertEqual("withheld", record["clearance"])
        self.assertEqual("pending independent review", record["reviewer"])
        self.assertTrue(record["run_url"].endswith("/runs/145/attempts/2"))

    def test_restore_rejects_wrong_feed_cache_or_version(self):
        target = {f"Hexalith.EventStore.{name}/7.2.0": {} for name in verify.SERVER_DEPS}
        target.update({"Hexalith.Tenants.Contracts/8.2.0": {}, "Hexalith.Tenants.Server/8.2.0": {}})
        assets = {"project": {"restore": {"sources": {verify.FEED: {}}}},
                  "packageFolders": {str(self.root): {}}, "targets": {"net11.0": target}}
        self.assertEqual(5, len(verify.verify_assets(assets, self.root)["resolved"]))
        self.assertRaises(verify.Mismatch, verify.verify_assets, assets, self.root / "other")
        with patch.dict(assets["project"]["restore"]["sources"], {"other": {}}):
            self.assertRaises(verify.Mismatch, verify.verify_assets, assets, self.root)
        target["Hexalith.EventStore.Server/7.1.0"] = target.pop("Hexalith.EventStore.Server/7.2.0")
        self.assertRaises(verify.Mismatch, verify.verify_assets, assets, self.root)

    def test_nuspec_mismatch_and_unapproved_tenants_archive(self):
        name = "Hexalith.Folders.Contracts"
        def build(revision=verify.FOLDERS, dep="7.1.0", identity=name, version="2.7.1"):
            out = io.BytesIO()
            with zipfile.ZipFile(out, "w") as archive:
                archive.writestr("a.nuspec", f'<package><metadata><id>{identity}</id><version>{version}</version>'
                                 f'<repository commit="{revision}" url="https://github.com/Hexalith/Hexalith.Folders"/>'
                                 f'<dependencies><dependency id="Hexalith.EventStore.Contracts" version="{dep}"/>'
                                 '</dependencies></metadata></package>')
            return out.getvalue()
        self.assertFalse(verify.package(name, build())["hash_pinned"])
        for bad in [build(revision="wrong"), build(dep="7.2.0"), build(identity="other"), build(version="2.7.0")]:
            self.assertRaises(verify.Mismatch, verify.package, name, bad)
        with self.assertRaisesRegex(verify.Mismatch, "SHA-256"):
            verify.package("Hexalith.Tenants.Server", build())

    def test_restore_failure_still_checks_folders_and_withholds(self):
        verify.main("init")
        with patch.object(verify, "restore", side_effect=verify.Mismatch("restore failed")), \
                patch.object(verify, "download", return_value=b"unreadable") as download:
            self.assertFalse(verify.main("packages"))
        self.assertEqual(["Hexalith.Folders", "Hexalith.Folders.Contracts"],
                         [call.args[0] for call in download.call_args_list])
        rows = json.loads(self.receipt.read_text())["checks"]
        self.assertEqual("unrun", rows["Hexalith.Tenants.Server"]["status"])
        self.assertEqual("failed", rows["Hexalith.Folders"]["status"])
        self.assertFalse(verify.main("finish"))

    def test_release_checks_both_run_heads_and_publication(self):
        results = [{"ref": "refs/tags/v8.2.0", "object": {"type": "commit", "sha": verify.TENANTS}},
                   {"tag_name": "v8.2.0", "published_at": "date", "draft": False, "prerelease": False}]
        success = dict(head_sha=verify.TENANTS, status="completed", conclusion="success")
        results.extend([dict(success, id=verify.CI_RUN, path=".github/workflows/ci.yml", event="push"),
                        dict(success, id=verify.RELEASE_RUN, path=".github/workflows/release.yml",
                             event="workflow_dispatch"),
                        dict(success, id=verify.PUBLISH_JOB, run_id=verify.RELEASE_RUN, name="publish")])
        with patch.object(verify, "github", side_effect=results):
            self.assertEqual(verify.TENANTS, verify.release()["revision"])
        with patch.dict(results[0], ref="refs/heads/v8.2.0"), patch.object(verify, "github", side_effect=results):
            self.assertRaises(verify.Mismatch, verify.release)
        for row in results[2:]:
            for change in ({"head_sha": "other"}, {"conclusion": "failure"}):
                with patch.dict(row, change), patch.object(verify, "github", side_effect=results):
                    self.assertRaises(verify.Mismatch, verify.release)


if __name__ == "__main__":
    unittest.main()
