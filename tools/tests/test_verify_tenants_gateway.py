"""Offline behavior checks for the fixed Tenants and EventStore release pair."""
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

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import verify_tenants_gateway as verify

shared = verify.shared


def digest(body):
    return "sha256:" + hashlib.sha256(body).hexdigest()


class Response(io.BytesIO):
    status = 200

    def getheader(self, name, default):
        return digest(self.getvalue())


class VerificationTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.receipt = self.root / "tenants-gateway.json"
        self.log = self.enterContext(redirect_stdout(io.StringIO()))
        self.enterContext(patch.dict(os.environ, {
            "GITHUB_EVENT_NAME": "workflow_dispatch", "GITHUB_REPOSITORY": "Hexalith/Hexalith.CiCd",
            "GITHUB_RUN_ID": "12", "GITHUB_RUN_ATTEMPT": "1", "GITHUB_SHA": "a" * 40,
            "GITHUB_REF": "refs/heads/main", "RUNNER_ENVIRONMENT": "github-hosted",
            "RUNNER_ARCH": "X64", "RUNNER_OS": "Linux", "RUNNER_TEMP": str(self.root),
            "GITHUB_STEP_SUMMARY": str(self.root / "summary"), "PRIOR_STATUS": "success",
            "PULL_ACCESS_CONFIRMED": "true", "REGISTRY_PULL_USERNAME": "hexalith-registry-pull",
            "REGISTRY_PULL_PASSWORD": "fake-secret",
        }, clear=True))
        self.https = self.enterContext(patch.object(shared.http.client, "HTTPSConnection"))
        self.github = self.enterContext(patch.object(verify, "github"))
        self.github.side_effect = self.api

    @staticmethod
    def api(module, path):
        p = verify.RELEASES[module]
        tag = "v" + p["version"]
        green = dict(head_sha=p["revision"], status="completed", conclusion="success")
        return {
            f"git/ref/tags/{tag}": dict(ref="refs/tags/" + tag, object=dict(type="commit", sha=p["revision"])),
            f"releases/tags/{tag}": dict(tag_name=tag, target_commitish=p["revision"], immutable=True,
                                         draft=False, prerelease=False, published_at="2026-12-27"),
            f"actions/runs/{p['ci']}": dict(green, id=p["ci"], path=".github/workflows/ci.yml", event="push"),
            f"actions/runs/{p['release']}": dict(green, id=p["release"], path=".github/workflows/release.yml",
                                                 event="workflow_dispatch"),
            f"actions/jobs/{p['publish']}": dict(green, name="publish", id=p["publish"], run_id=p["release"]),
            f"actions/artifacts/{p['artifact']}": dict(id=p["artifact"], digest=p["digest"], name="release",
                                                       expired=False, workflow_run=dict(green, id=p["release"])),
        }[path]

    def test_only_confirmed_hosted_main_and_same_attempt(self):
        for key, value in [("PULL_ACCESS_CONFIRMED", "false"), ("RUNNER_ENVIRONMENT", "self-hosted"),
                           ("GITHUB_EVENT_NAME", "push"), ("GITHUB_REF", "refs/heads/other")]:
            with patch.dict(os.environ, {key: value}):
                self.assertRaises(shared.Mismatch, verify.main, "init")
        verify.main("init")
        os.environ["GITHUB_RUN_ATTEMPT"] = "2"
        self.assertRaises(shared.Mismatch, verify.main, "images")
        self.https.assert_not_called()

    def test_both_release_records_must_match(self):
        for module, pin in verify.RELEASES.items():
            self.assertEqual(pin["revision"], verify.release(module)["revision"])
            for fragment, change in [("releases/", {"immutable": False}), ("runs/", {"head_sha": "wrong"}),
                                     ("jobs/", {"conclusion": "failure"}), ("artifacts/", {"digest": "wrong"}),
                                     ("artifacts/", {"workflow_run": {"id": 0}})]:
                def drift(m, path):
                    return self.api(m, path) | (change if fragment in path else {})
                with self.subTest(module=module, field=fragment), patch.object(verify, "github", side_effect=drift):
                    self.assertRaises(shared.Mismatch, verify.release, module)

    def test_no_pull_without_approved_identity_and_no_fallback(self):
        verify.main("init")
        for key, value in (("REGISTRY_PULL_USERNAME", "another-user"), ("REGISTRY_PULL_PASSWORD", "")):
            with patch.dict(os.environ, {key: value}):
                self.assertFalse(verify.main("images"))
        self.https.assert_not_called()
        for code in (401, 403, 307):
            response = Response(b"private body")
            response.status = code
            self.https.return_value.getresponse.return_value = response
            self.assertFalse(verify.main("images"))
        self.assertEqual(9, self.https.call_count)
        self.assertFalse(verify.main("finish"))
        for secret in ("fake-secret", "private body", "Authorization"):
            self.assertNotIn(secret, self.receipt.read_text() + self.log.getvalue())

    def pull(self, fault=None):
        repo = "tenants-api"
        pin = verify.IMAGES[repo]
        labels = {"org.opencontainers.image." + k: v for k, v in verify.labels(repo).items()}
        host = "Hexalith.Tenants.dll" if fault == "host" else pin["host"]
        config = json.dumps(dict(os="linux", architecture="amd64",
                                 config=dict(Labels=labels, Entrypoint=["dotnet", "/app/" + host]))).encode()
        child = json.dumps(dict(schemaVersion=2, mediaType=shared.MANIFEST_TYPES[0],
                                config=dict(size=len(config), digest=digest(config)),
                                layers=[dict(size=4, digest=digest(b"data"))])).encode()
        item = dict(mediaType=shared.MANIFEST_TYPES[0], size=len(child), digest=digest(child),
                    platform=dict(os="linux", architecture="amd64"))
        index = json.dumps(dict(schemaVersion=2, mediaType=shared.INDEX_TYPE,
                                manifests=[item, item] if fault == "duplicate" else
                                [] if fault == "missing" else [item])).encode()
        self.https.return_value.getresponse.side_effect = [Response(b"other" if fault == "tag" else index),
                                                            Response(child), Response(config), Response(b"data")]
        with patch.dict(pin, index=digest(index), child=digest(b"wrong") if fault == "child" else digest(child)):
            return verify.image(repo)

    def test_resolves_tag_and_reads_approved_child_config_and_layer_by_digest(self):
        row = self.pull()
        self.assertEqual("Hexalith.Tenants.Api.dll", Path(row["entrypoint"][1]).name)
        calls = self.https.return_value.request.call_args_list
        self.assertEqual(4, len(calls))
        self.assertEqual(("GET", "/v2/tenants-api/manifests/8.3.0"), calls[0].args)
        self.assertEqual(("GET", "/v2/tenants-api/manifests/" + row["child_digest"]), calls[1].args)
        self.assertNotEqual(row["index_digest"], row["child_digest"])

    def test_wrong_index_child_or_host_never_passes(self):
        for fault in ("duplicate", "missing", "tag", "child", "host"):
            with self.subTest(fault=fault), self.assertRaises(shared.Mismatch):
                self.pull(fault)

    def test_failed_restore_leaves_package_checks_unrun(self):
        verify.main("init")
        with patch.object(shared, "restore", side_effect=RuntimeError("private text")) as restore:
            self.assertFalse(verify.main("packages"))
            self.assertEqual(dict(sdk="11.0.101", tenants="8.3.0", eventstore="8.1.0"), restore.call_args.kwargs)
        rows = json.loads(self.receipt.read_text())["checks"]
        for name in verify.PACKAGES:
            self.assertEqual("unrun", rows[name]["status"])
        self.assertNotIn("private text", self.receipt.read_text())
        self.assertFalse(verify.main("finish"))

    def test_complete_run_still_requires_independent_review(self):
        verify.main("init")
        self.assertTrue(verify.main("release"))
        report = json.loads(self.receipt.read_text())
        rows = report["checks"]
        self.assertEqual(8, len(rows))
        for repo, pin in verify.IMAGES.items():
            rows[repo] = dict(status="pass", index_digest=pin["index"], child_digest=pin["child"],
                              tag=f"{shared.REGISTRY}/{repo}:{verify.labels(repo)['version']}",
                              child=f"{shared.REGISTRY}/{repo}@{pin['child']}",
                              labels=verify.labels(repo), platform="linux/amd64", verified_layers=1,
                              entrypoint=["dotnet", "/app/" + pin["host"]])
        rows["restore"] = dict(status="pass", **verify.restore_record())
        for name, pin in verify.PACKAGES.items():
            rows[name] = dict(status="pass", version=pin[0], commit=pin[1], hash_pinned=True, sha256=pin[3],
                              direct=shared.dependencies(pin[2], "8.1.0"))
        self.assertTrue(verify.complete(rows))
        with patch.dict(rows["tenants-api"], child_digest=rows["tenants"]["child_digest"]):
            self.assertFalse(verify.complete(rows))
        for name, field in (("restore", "resolved"), ("Tenants", "payload"), ("EventStore", "publication"),
                            ("Hexalith.Tenants.Server", "sha256"), ("Hexalith.Tenants.Contracts", "direct"),
                            ("tenants-api", "entrypoint"), ("eventstore", "index_digest")):
            with patch.dict(rows[name], {field: None}):
                self.assertFalse(verify.complete(rows))
        for key in verify.CHECKS:
            with patch.dict(rows[key], status="unrun"):
                self.assertFalse(verify.complete(rows))
        self.receipt.write_text(json.dumps(report))
        with patch.dict(os.environ, PRIOR_STATUS="failure"):
            self.assertFalse(verify.main("finish"))
        self.assertTrue(verify.main("finish"))
        self.assertEqual("withheld", json.loads(self.receipt.read_text())["clearance"])


if __name__ == "__main__":
    unittest.main()
