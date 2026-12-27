"""Offline behavior checks for the read-only Tenants 8.3.0 + EventStore 8.1.0 verifier."""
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
import urllib.error
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import verify_tenants_8_3_0_eventstore_8_1_0 as verify


def sha256_digest(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


class FakeHTTPResponse(io.BytesIO):
    def __init__(self, body: bytes, *, status: int = 200, headers: dict | None = None):
        super().__init__(body)
        self.status = status
        self._headers = {k.lower(): v for k, v in (headers or {}).items()}

    def getheader(self, name: str, default=None):
        return self._headers.get(name.lower(), default)


def build_nupkg(
    *,
    pkg_id: str,
    version: str = "8.3.0",
    repo_url: str = "https://github.com/Hexalith/Hexalith.Tenants.git",
    commit: str = verify.TENANTS_SHA,
    deps: dict[str, str] | None = None,
) -> bytes:
    if deps is None:
        deps = {"Hexalith.EventStore.Contracts": "8.1.0"}
    dep_xml = "".join(
        f'<dependency id="{dep_id}" version="{dep_ver}" />'
        for dep_id, dep_ver in deps.items()
    )
    nuspec = (
        '<?xml version="1.0" encoding="utf-8"?>'
        '<package xmlns="http://schemas.microsoft.com/packaging/2013/05/nuspec.xsd">'
        "<metadata>"
        f"<id>{pkg_id}</id>"
        f"<version>{version}</version>"
        f'<repository type="git" url="{repo_url}" commit="{commit}" />'
        f'<dependencies><group targetFramework="net11.0">{dep_xml}</group></dependencies>'
        "</metadata></package>"
    )
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_STORED) as archive:
        info = zipfile.ZipInfo(f"{pkg_id}.nuspec", date_time=(2026, 1, 1, 0, 0, 0))
        archive.writestr(info, nuspec.encode("utf-8"))
    return buf.getvalue()


def build_image_bundle(
    repo: str,
    *,
    layer_bytes: bytes = b"layer-content",
    delivered_layer_bytes: bytes | None = None,
    index_media: str = verify.INDEX_TYPES[0],
    child_media: str = verify.MANIFEST_TYPES[0],
    index_digest_header: str | None = "AUTO",
    platform_os: str = "linux",
    platform_arch: str = "amd64",
    extra_amd64_descriptors: int = 0,
    omit_amd64_descriptor: bool = False,
    include_attestation: bool = True,
    label_override: dict[str, str] | None = None,
    entrypoint: list[str] | None = None,
    cmd: list[str] | None = None,
    corrupt_child_bytes: bool = False,
):
    spec = verify.IMAGES[repo]
    labels = verify.expected_labels(repo)
    if label_override:
        labels.update(label_override)
    if entrypoint is None and cmd is None:
        if spec["required_dll"]:
            entrypoint = ["dotnet", spec["required_dll"]]
        else:
            entrypoint = ["dotnet", "Hexalith.EventStore.Server.dll"]
    cfg_obj = {"Labels": {"org.opencontainers.image." + k: v for k, v in labels.items()}}
    if entrypoint is not None:
        cfg_obj["Entrypoint"] = entrypoint
    if cmd is not None:
        cfg_obj["Cmd"] = cmd
    config_doc = {"os": platform_os, "architecture": platform_arch, "config": cfg_obj}
    config_bytes = json.dumps(config_doc, sort_keys=True).encode("utf-8")

    child_manifest = {
        "schemaVersion": 2,
        "mediaType": child_media,
        "config": {"digest": sha256_digest(config_bytes), "size": len(config_bytes)},
        "layers": [{"digest": sha256_digest(layer_bytes), "size": len(layer_bytes)}],
    }
    child_bytes = json.dumps(child_manifest, sort_keys=True).encode("utf-8")
    child_digest = sha256_digest(child_bytes)

    manifests = []
    if include_attestation:
        manifests.append({
            "mediaType": verify.MANIFEST_TYPES[0],
            "digest": "sha256:" + "1" * 64,
            "size": 512,
            "platform": {"os": "unknown", "architecture": "unknown"},
            "annotations": {"vnd.docker.reference.type": "attestation-manifest"},
        })
        manifests.append({
            "mediaType": verify.MANIFEST_TYPES[0],
            "digest": "sha256:" + "2" * 64,
            "size": 768,
            "platform": {"os": "linux", "architecture": "arm64"},
        })
    if not omit_amd64_descriptor:
        manifests.append({
            "mediaType": child_media,
            "digest": child_digest,
            "size": len(child_bytes),
            "platform": {"os": "linux", "architecture": "amd64"},
        })
    for idx in range(extra_amd64_descriptors):
        manifests.append({
            "mediaType": child_media,
            "digest": "sha256:" + f"{idx + 3}" * 64,
            "size": 999,
            "platform": {"os": "linux", "architecture": "amd64"},
        })

    if index_media in verify.MANIFEST_TYPES:
        index_doc = child_manifest
    else:
        index_doc = {
            "schemaVersion": 2,
            "mediaType": index_media,
            "manifests": manifests,
        }
    index_bytes = json.dumps(index_doc, sort_keys=True).encode("utf-8")
    parent_digest = sha256_digest(index_bytes)

    index_headers = {}
    if index_digest_header == "AUTO":
        index_headers["Docker-Content-Digest"] = parent_digest
    elif index_digest_header is not None:
        index_headers["Docker-Content-Digest"] = index_digest_header

    served_child = (child_bytes[:-1] + b" ") if corrupt_child_bytes else child_bytes
    served_layer = layer_bytes if delivered_layer_bytes is None else delivered_layer_bytes

    responses = [
        FakeHTTPResponse(index_bytes, headers=index_headers),
        FakeHTTPResponse(served_child, headers={"Docker-Content-Digest": child_digest}),
        FakeHTTPResponse(config_bytes, headers={"Docker-Content-Digest": sha256_digest(config_bytes)}),
        FakeHTTPResponse(served_layer, headers={"Docker-Content-Digest": sha256_digest(layer_bytes)}),
    ]
    return {
        "parent_digest": parent_digest,
        "child_digest": child_digest,
        "layer_digest": sha256_digest(layer_bytes),
        "responses": responses,
    }


def build_release_fixtures(rel_key: str, *, annotated: bool = False, containers_in_payload=None):
    spec = verify.RELEASES[rel_key]
    repo = spec["repository"]
    tag = spec["tag"]
    sha = spec["sha"]

    payload_obj = {
        "schema": "hexalith.package-publication.v1",
        "repository": repo,
        "sha": sha,
        "version": spec["version"],
        "artifactId": spec["artifact_id"],
        "artifactDigest": spec["artifact_digest"],
        "artifactRun": spec["release_run"],
        "packages": [
            {"id": pkg_id, "archiveSha256": pkg_hash, "files": {}}
            for pkg_id, pkg_hash in spec["pinned_packages"].items()
        ],
    }
    if containers_in_payload is not None:
        payload_obj["containers"] = containers_in_payload
    payload_bytes = json.dumps(payload_obj, sort_keys=True).encode("utf-8")
    asset_url = f"https://github.com/{repo}/releases/download/{tag}/{verify.PUBLICATION_ASSET_NAME}"

    body = "\n".join([
        f"# {spec['version']}",
        "",
        f"hexalith-release: {sha}",
        f"hexalith-release-run: {spec['release_run']}",
        f"hexalith-release-artifact: {spec['artifact_id']} {spec['artifact_digest']}",
        f"hexalith-release-containers: {','.join(spec['containers'])}",
    ])

    tag_obj_sha = "b" * 40
    api_map = {
        (repo, f"git/ref/tags/{tag}"): {
            "ref": f"refs/tags/{tag}",
            "object": {"type": "tag", "sha": tag_obj_sha} if annotated else {"type": "commit", "sha": sha},
        },
        (repo, f"git/tags/{tag_obj_sha}"): {
            "sha": tag_obj_sha,
            "object": {"type": "commit", "sha": sha},
        },
        (repo, f"releases/tags/{tag}"): {
            "tag_name": tag,
            "draft": False,
            "prerelease": False,
            "immutable": True,
            "author": {"login": "github-actions[bot]"},
            "published_at": "2026-12-27T19:54:14Z",
            "body": body,
            "assets": [
                {
                    "name": verify.PUBLICATION_ASSET_NAME,
                    "digest": sha256_digest(payload_bytes),
                    "size": len(payload_bytes),
                    "browser_download_url": asset_url,
                }
            ],
        },
        (repo, f"actions/runs/{spec['ci_run']}"): {
            "id": spec["ci_run"],
            "head_sha": sha,
            "event": "push",
            "path": ".github/workflows/ci.yml",
            "status": "completed",
            "conclusion": "success",
        },
        (repo, f"actions/runs/{spec['release_run']}"): {
            "id": spec["release_run"],
            "head_sha": sha,
            "event": "workflow_dispatch",
            "path": ".github/workflows/release.yml",
            "status": "completed",
            "conclusion": "success",
        },
        (repo, f"actions/jobs/{spec['publish_job']}"): {
            "id": spec["publish_job"],
            "run_id": spec["release_run"],
            "name": "publish",
            "head_sha": sha,
            "status": "completed",
            "conclusion": "success",
        },
        (repo, f"actions/artifacts/{spec['artifact_id']}"): {
            "id": spec["artifact_id"],
            "name": "release",
            "digest": spec["artifact_digest"],
            "expired": False,
            "workflow_run": {"id": spec["release_run"], "head_sha": sha},
        },
    }
    return api_map, asset_url, payload_bytes


class VerifyTenantsEventStoreTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        env = patch.dict(
            os.environ,
            {
                "RUNNER_ENVIRONMENT": "github-hosted",
                "RUNNER_ARCH": "X64",
                "RUNNER_OS": "Linux",
                "RUNNER_TEMP": tmp.name,
                "GITHUB_STEP_SUMMARY": str(self.root / "summary.md"),
                "GITHUB_REPOSITORY": "Hexalith/Hexalith.CiCd",
                "GITHUB_REF": "refs/heads/main",
                "GITHUB_EVENT_NAME": "workflow_dispatch",
                "GITHUB_SHA": "a" * 40,
                "GITHUB_RUN_ID": "901",
                "GITHUB_RUN_ATTEMPT": "2",
                "PRIOR_STATUS": "success",
                "REGISTRY_PULL_USERNAME": "pull-reader",
                "REGISTRY_PULL_PASSWORD": "super-secret-password",
                "GITHUB_TOKEN": "ghs_secret_github_token_value",
            },
            clear=True,
        )
        env.start()
        self.addCleanup(env.stop)
        self.https = self.enterContext(patch.object(verify.http.client, "HTTPSConnection"))
        self.output = self.enterContext(redirect_stdout(io.StringIO()))
        self.receipt = self.root / verify.RECEIPT_NAME

    def test_dispatch_boundary_and_cross_attempt_receipt_rejection(self):
        invalid_cases = [
            ("GITHUB_REPOSITORY", "Hexalith/Hexalith.Tenants"),
            ("GITHUB_REF", "refs/heads/feature"),
            ("GITHUB_EVENT_NAME", "push"),
            ("RUNNER_ENVIRONMENT", "self-hosted"),
            ("RUNNER_OS", "Windows"),
            ("RUNNER_ARCH", "ARM64"),
            ("GITHUB_SHA", "not-a-sha"),
        ]
        for key, value in invalid_cases:
            with self.subTest(key=key, value=value), patch.dict(os.environ, {key: value}):
                with self.assertRaises(verify.Mismatch):
                    verify.main("init")
        self.assertTrue(verify.main("init"))
        receipt = json.loads(self.receipt.read_text())
        self.assertEqual("withheld", receipt["clearance"])
        self.assertEqual("pending independent review", receipt["reviewer"])
        self.assertEqual(set(verify.CHECK_KEYS), set(receipt["checks"]))

        with patch.dict(os.environ, {"GITHUB_RUN_ATTEMPT": "3"}):
            with self.assertRaises(verify.Mismatch):
                verify.main("images")
        with patch.dict(os.environ, {"GITHUB_SHA": "b" * 40}):
            with self.assertRaises(verify.Mismatch):
                verify.main("release")
        self.https.assert_not_called()

    def test_missing_or_invalid_pull_secrets_fail_before_network_and_never_leak(self):
        for env_update in [
            {"REGISTRY_PULL_PASSWORD": ""},
            {"REGISTRY_PULL_USERNAME": "   "},
            {"REGISTRY_PULL_USERNAME": "bad:user"},
            {"REGISTRY_PULL_PASSWORD": "line1\nline2"},
        ]:
            with self.subTest(env_update=env_update), patch.dict(os.environ, env_update):
                self.https.reset_mock()
                verify.main("init")
                self.assertFalse(verify.main("images"))
                self.https.assert_not_called()
                report = json.loads(self.receipt.read_text())
                for repo in ("tenants", "tenants-api", "eventstore"):
                    self.assertEqual("failed", report["checks"][repo]["status"])
                    self.assertEqual("Pull secrets missing or invalid", report["checks"][repo]["reason"])
                self.assertEqual("unrun", report["checks"]["tenants_api_distinct"]["status"])
                self.assertFalse(verify.main("finish"))
                combined = self.receipt.read_text() + self.output.getvalue()
                for secret in ("super-secret-password", "bad:user", "line1\nline2", "Authorization"):
                    self.assertNotIn(secret, combined)

    def test_registry_redirects_errors_and_transport_exceptions_never_retry_or_leak(self):
        for status in (301, 302, 307, 401, 403, 404):
            self.https.return_value.getresponse.return_value = FakeHTTPResponse(
                b"secret-body-payload", status=status
            )
            result = verify.attempt(verify.image, "eventstore")
            self.assertEqual({"status": "failed", "reason": f"Registry index HTTP {status}"}, result)
        self.assertEqual(6, self.https.call_count)

        self.https.return_value.request.side_effect = OSError("super-secret-password leaked in error")
        verify.main("init")
        self.assertFalse(verify.main("images"))
        report = json.loads(self.receipt.read_text())
        for repo in ("tenants", "tenants-api", "eventstore"):
            self.assertEqual("OSError", report["checks"][repo]["reason"])
        summary_text = (self.root / "summary.md").read_text() if (self.root / "summary.md").exists() else ""
        combined = self.receipt.read_text() + self.output.getvalue() + summary_text
        for forbidden in ("super-secret-password", "secret-body-payload", "Authorization", "pull-reader"):
            self.assertNotIn(forbidden, combined)

    def test_full_index_to_amd64_child_pull_and_layer_verification(self):
        bundle = build_image_bundle("tenants", layer_bytes=b"tenants-layer-1")
        self.https.return_value.getresponse.side_effect = bundle["responses"]
        release_row = {"status": "pass", "payload_containers": {}}

        result = verify.image("tenants", release_row)
        self.assertEqual("registry.hexalith.com/tenants:8.3.0", result["tag"])
        self.assertEqual(f"registry.hexalith.com/tenants@{bundle['parent_digest']}", result["parent_index"])
        self.assertEqual(f"registry.hexalith.com/tenants@{bundle['child_digest']}", result["child"])
        self.assertNotEqual(result["parent_index"], result["child"])
        self.assertEqual("linux/amd64", result["platform"])
        self.assertEqual(1, result["verified_layers"])
        self.assertEqual("Hexalith.Tenants.dll", result["host_assembly"])
        self.assertEqual("not_present_in_public_payload", result["payload_digest_comparison"])

        requests = self.https.return_value.request.call_args_list
        self.assertEqual(4, len(requests))
        self.assertEqual("/v2/tenants/manifests/8.3.0", requests[0].args[1])
        self.assertIn(verify.INDEX_TYPES[0], requests[0].kwargs["headers"]["Accept"])
        self.assertEqual(f"/v2/tenants/manifests/{bundle['child_digest']}", requests[1].args[1])
        self.assertIn(verify.MANIFEST_TYPES[0], requests[1].kwargs["headers"]["Accept"])
        self.assertTrue(requests[2].args[1].startswith("/v2/tenants/blobs/sha256:"))
        self.assertEqual(f"/v2/tenants/blobs/{bundle['layer_digest']}", requests[3].args[1])
        for call in requests:
            self.assertEqual("GET", call.args[0])
            self.assertTrue(call.kwargs["headers"]["Authorization"].startswith("Basic "))
            self.assertEqual("no-cache", call.kwargs["headers"]["Cache-Control"])

    def test_index_selection_digest_platform_label_and_layer_mismatches_fail(self):
        cases = [
            ("single_arch_index", dict(index_media=verify.MANIFEST_TYPES[0])),
            ("missing_index_digest_header", dict(index_digest_header=None)),
            ("wrong_index_digest_header", dict(index_digest_header="sha256:" + "0" * 64)),
            ("zero_amd64_descriptors", dict(omit_amd64_descriptor=True)),
            ("multiple_amd64_descriptors", dict(extra_amd64_descriptors=1)),
            ("corrupt_child_manifest", dict(corrupt_child_bytes=True)),
            ("wrong_config_platform", dict(platform_arch="arm64")),
            ("wrong_source_label", dict(label_override={"source": "https://github.com/Other/Repo"})),
            ("wrong_version_label", dict(label_override={"version": "8.2.0"})),
            ("wrong_revision_label", dict(label_override={"revision": "0" * 40})),
            ("corrupt_layer_bytes", dict(delivered_layer_bytes=b"tampered-byte")),
            ("wrong_layer_size", dict(delivered_layer_bytes=b"short")),
        ]
        for label, kwargs in cases:
            with self.subTest(case=label):
                bundle = build_image_bundle("eventstore", **kwargs)
                self.https.return_value.getresponse.side_effect = bundle["responses"]
                with self.assertRaises(verify.Mismatch):
                    verify.image("eventstore", {"status": "pass", "payload_containers": {}})

    def test_tenants_api_distinct_digest_and_entrypoint_enforcement(self):
        # Wrong Entrypoint/Cmd rejected for both tenants and tenants-api
        bad_entrypoint_cases = [
            ("tenants", ["dotnet", "Hexalith.Tenants.Api.dll"], None),
            ("tenants", ["dotnet", "Hexalith.Tenants.dll", "Hexalith.Tenants.Api.dll"], None),
            ("tenants", ["dotnet", "FakeHexalith.Tenants.dll"], None),
            ("tenants-api", ["dotnet", "Hexalith.Tenants.dll"], None),
            ("tenants-api", ["dotnet", "FakeHexalith.Tenants.Api.dll"], None),
        ]
        for repo, ep, cmd in bad_entrypoint_cases:
            with self.subTest(repo=repo, ep=ep):
                bundle = build_image_bundle(repo, entrypoint=ep, cmd=cmd)
                self.https.return_value.getresponse.side_effect = bundle["responses"]
                with self.assertRaises(verify.Mismatch):
                    verify.image(repo, {"status": "pass", "payload_containers": {}})

        # Valid path-prefixed Cmd works
        bundle_cmd = build_image_bundle(
            "tenants-api", entrypoint=["dotnet"], cmd=["/app/Hexalith.Tenants.Api.dll"]
        )
        self.https.return_value.getresponse.side_effect = bundle_cmd["responses"]
        res = verify.image("tenants-api", {"status": "pass", "payload_containers": {}})
        self.assertEqual("Hexalith.Tenants.Api.dll", res["host_assembly"])

        # Distinct child digests pass; equal child digests fail
        t_row = {
            "status": "pass",
            "child": "registry.hexalith.com/tenants@sha256:" + "a" * 64,
            "host_assembly": "Hexalith.Tenants.dll",
        }
        api_distinct = {
            "status": "pass",
            "child": "registry.hexalith.com/tenants-api@sha256:" + "b" * 64,
            "host_assembly": "Hexalith.Tenants.Api.dll",
        }
        api_same = {
            "status": "pass",
            "child": "registry.hexalith.com/tenants-api@sha256:" + "a" * 64,
            "host_assembly": "Hexalith.Tenants.Api.dll",
        }
        distinct_res = verify.verify_tenants_api_distinct(t_row, api_distinct)
        self.assertTrue(distinct_res["distinct_child_digest"])
        with self.assertRaisesRegex(verify.Mismatch, "matches tenants"):
            verify.verify_tenants_api_distinct(t_row, api_same)

    def test_payload_container_digest_comparison_absent_matched_and_mismatched(self):
        bundle = build_image_bundle("eventstore", layer_bytes=b"es-layer")

        # Absent in public payload -> not_present_in_public_payload
        self.https.return_value.getresponse.side_effect = build_image_bundle("eventstore", layer_bytes=b"es-layer")["responses"]
        absent = verify.image("eventstore", {"status": "pass", "payload_containers": {}})
        self.assertEqual("not_present_in_public_payload", absent["payload_digest_comparison"])

        # Release unverified -> release_unverified
        self.https.return_value.getresponse.side_effect = build_image_bundle("eventstore", layer_bytes=b"es-layer")["responses"]
        unverified = verify.image("eventstore", {"status": "failed"})
        self.assertEqual("release_unverified", unverified["payload_digest_comparison"])

        # Present and matching -> matched
        matching_rel = {
            "status": "pass",
            "payload_containers": {
                "eventstore": {
                    "parent_index": bundle["parent_digest"],
                    "child": bundle["child_digest"],
                }
            },
        }
        self.https.return_value.getresponse.side_effect = build_image_bundle("eventstore", layer_bytes=b"es-layer")["responses"]
        matched = verify.image("eventstore", matching_rel)
        self.assertEqual("matched", matched["payload_digest_comparison"])

        # Present and mismatched parent or child -> fails
        for bad_entry in [
            {"parent_index": "sha256:" + "0" * 64},
            {"child": "sha256:" + "0" * 64},
        ]:
            with self.subTest(bad_entry=bad_entry):
                self.https.return_value.getresponse.side_effect = build_image_bundle("eventstore", layer_bytes=b"es-layer")["responses"]
                with self.assertRaises(verify.Mismatch):
                    verify.image("eventstore", {"status": "pass", "payload_containers": {"eventstore": bad_entry}})

    def test_release_verification_for_tenants_and_eventstore_including_annotated_tags(self):
        for rel_key, annotated in [("release_tenants", False), ("release_eventstore", True)]:
            with self.subTest(rel_key=rel_key, annotated=annotated):
                api_map, asset_url, payload_bytes = build_release_fixtures(rel_key, annotated=annotated)

                def fake_api(repo, path):
                    return api_map[(repo, path)]

                def fake_asset(url, repo, tag):
                    self.assertEqual(asset_url, url)
                    return payload_bytes

                with patch.object(verify, "github_api", side_effect=fake_api), \
                        patch.object(verify, "download_public_asset", side_effect=fake_asset):
                    res = verify.verify_release(rel_key)
                self.assertEqual(verify.RELEASES[rel_key]["sha"], res["revision"])
                self.assertEqual({}, res["payload_containers"])

        # Verify container extraction from list and dict payload formats
        api_map, asset_url, payload_bytes = build_release_fixtures(
            "release_tenants",
            containers_in_payload=[
                {"repository": "tenants", "indexDigest": "sha256:" + "1" * 64, "childDigest": "sha256:" + "2" * 64},
                {"repository": "tenants-api", "digest": "sha256:" + "3" * 64},
            ],
        )
        with patch.object(verify, "github_api", side_effect=lambda r, p: api_map[(r, p)]), \
                patch.object(verify, "download_public_asset", return_value=payload_bytes):
            res = verify.verify_release("release_tenants")
        self.assertEqual(
            {
                "tenants": {"parent_index": "sha256:" + "1" * 64, "child": "sha256:" + "2" * 64},
                "tenants-api": {"parent_index": "sha256:" + "3" * 64},
            },
            res["payload_containers"],
        )

    def test_release_rejects_non_immutable_wrong_author_markers_artifact_or_payload(self):
        spec = verify.RELEASES["release_tenants"]
        repo = spec["repository"]
        tag = spec["tag"]

        def run_with_mutation(mutate_api=None, payload_override=None):
            api_map, _, payload_bytes = build_release_fixtures("release_tenants")
            if mutate_api:
                mutate_api(api_map)
            served_payload = payload_bytes if payload_override is None else payload_override
            with patch.object(verify, "github_api", side_effect=lambda r, p: api_map[(r, p)]), \
                    patch.object(verify, "download_public_asset", return_value=served_payload):
                verify.verify_release("release_tenants")

        mutations = [
            ("non_immutable", lambda m: m[(repo, f"releases/tags/{tag}")].update(immutable=False)),
            ("draft", lambda m: m[(repo, f"releases/tags/{tag}")].update(draft=True)),
            ("prerelease", lambda m: m[(repo, f"releases/tags/{tag}")].update(prerelease=True)),
            ("wrong_author", lambda m: m[(repo, f"releases/tags/{tag}")].update(author={"login": "someone"})),
            ("wrong_containers_marker", lambda m: m[(repo, f"releases/tags/{tag}")].update(
                body=m[(repo, f"releases/tags/{tag}")]["body"].replace("tenants,tenants-api", "tenants")
            )),
            ("wrong_ci_conclusion", lambda m: m[(repo, f"actions/runs/{spec['ci_run']}")].update(conclusion="failure")),
            ("wrong_publish_job", lambda m: m[(repo, f"actions/jobs/{spec['publish_job']}")].update(name="other")),
            ("expired_artifact", lambda m: m[(repo, f"actions/artifacts/{spec['artifact_id']}")].update(expired=True)),
            ("wrong_artifact_digest", lambda m: m[(repo, f"actions/artifacts/{spec['artifact_id']}")].update(digest="sha256:" + "0" * 64)),
            ("wrong_asset_digest", lambda m: m[(repo, f"releases/tags/{tag}")]["assets"][0].update(digest="sha256:" + "0" * 64)),
        ]
        for label, fn in mutations:
            with self.subTest(case=label), self.assertRaises(verify.Mismatch):
                run_with_mutation(mutate_api=fn)

        # Wrong Tenants archive SHA-256 in publication payload
        api_map, _, payload_bytes = build_release_fixtures("release_tenants")
        tampered = json.loads(payload_bytes)
        tampered["packages"][0]["archiveSha256"] = "0" * 64
        tampered_bytes = json.dumps(tampered).encode("utf-8")
        api_map[(repo, f"releases/tags/{tag}")]["assets"][0]["digest"] = sha256_digest(tampered_bytes)
        api_map[(repo, f"releases/tags/{tag}")]["assets"][0]["size"] = len(tampered_bytes)
        with patch.object(verify, "github_api", side_effect=lambda r, p: api_map[(r, p)]), \
                patch.object(verify, "download_public_asset", return_value=tampered_bytes):
            with self.assertRaises(verify.Mismatch):
                verify.verify_release("release_tenants")

    def test_github_token_strictly_scoped_to_api_and_never_forwarded(self):
        captured_requests = []

        class FakeOpener:
            def open(self, req, timeout=30):
                captured_requests.append(req)
                return FakeHTTPResponse(b'{"ok": true}')

        with patch.object(verify.urllib.request, "build_opener", return_value=FakeOpener()):
            verify.github_api("Hexalith/Hexalith.Tenants", "releases/tags/v8.3.0")
            verify.download_public_asset(
                "https://github.com/Hexalith/Hexalith.Tenants/releases/download/v8.3.0/hexalith-package-publication.v1.json",
                "Hexalith/Hexalith.Tenants",
                "v8.3.0",
            )

        self.assertEqual(2, len(captured_requests))
        api_req, asset_req = captured_requests
        self.assertEqual("Bearer ghs_secret_github_token_value", api_req.get_header("Authorization"))
        self.assertIsNone(asset_req.get_header("Authorization"))

        # API redirect handler refuses any redirect (preventing token forwarding)
        no_redir = verify._NoRedirect()
        with self.assertRaisesRegex(verify.Mismatch, "GitHub API HTTP 302"):
            no_redir.redirect_request(api_req, None, 302, "Found", {}, "https://evil.example/steal")

        # Public asset redirect handler strips Authorization and rejects non-GitHub or HTTP targets
        asset_redir = verify._PublicAssetRedirect()
        with self.assertRaises(verify.Mismatch):
            asset_redir.redirect_request(asset_req, None, 302, "Found", {}, "http://objects.githubusercontent.com/a")
        with self.assertRaises(verify.Mismatch):
            asset_redir.redirect_request(asset_req, None, 302, "Found", {}, "https://evil.example/a")
        # Even if an Authorization header were injected, redirect strips it
        asset_req.add_header("Authorization", "Bearer should-be-stripped")
        redirected = asset_redir.redirect_request(
            asset_req, None, 302, "Found", {}, "https://release-assets.githubusercontent.com/file"
        )
        self.assertIsNone(redirected.get_header("Authorization"))

    def test_restore_assets_and_package_verification_and_restore_failure(self):
        target = {f"Hexalith.EventStore.{name}/8.1.0": {} for name in verify.SERVER_DEPS}
        target.update({
            "Hexalith.Tenants.Contracts/8.3.0": {},
            "Hexalith.Tenants.Server/8.3.0": {},
        })
        assets = {
            "project": {"restore": {"sources": {verify.FEED: {}}}},
            "packageFolders": {str(self.root): {}},
            "targets": {"net11.0": target},
        }
        verified = verify.verify_assets(assets, self.root)
        self.assertEqual(5, len(verified["resolved"]))
        self.assertEqual("11.0.101", verified["sdk"])

        # Reject wrong cache folder, extra feed, wrong EventStore version
        self.assertRaises(verify.Mismatch, verify.verify_assets, assets, self.root / "other")
        with patch.dict(assets["project"]["restore"]["sources"], {"https://other.feed/index.json": {}}):
            self.assertRaises(verify.Mismatch, verify.verify_assets, assets, self.root)
        bad_target = dict(target)
        bad_target["Hexalith.EventStore.Server/8.0.0"] = bad_target.pop("Hexalith.EventStore.Server/8.1.0")
        with patch.dict(assets["targets"], {"net11.0": bad_target}):
            self.assertRaises(verify.Mismatch, verify.verify_assets, assets, self.root)

        # Verify restore writes SDK 11.0.101 global.json, NuGet.Config, Check.csproj
        scratch = self.root / "restore-run"
        scratch.mkdir()

        def fake_dotnet(cmd, cwd, env, timeout, capture_output):
            self.assertIn("--no-http-cache", cmd)
            self.assertIn("--force", cmd)
            self.assertIn("--disable-parallel", cmd)
            self.assertEqual("11.0.101", json.loads((cwd / "global.json").read_text())["sdk"]["version"])
            self.assertIn("fallbackPackageFolders", (cwd / "NuGet.Config").read_text())
            obj_dir = cwd / "obj"
            obj_dir.mkdir()
            restored_assets = {
                "project": {"restore": {"sources": {verify.FEED: {}}}},
                "packageFolders": {str(cwd / "packages"): {}},
                "targets": {"net11.0": target},
            }
            (obj_dir / "project.assets.json").write_text(json.dumps(restored_assets))

            class Done:
                returncode = 0

            return Done()

        with patch.object(verify.subprocess, "run", side_effect=fake_dotnet):
            out = verify.restore(scratch)
        self.assertEqual("11.0.101", out["sdk"])

        # Package SHA-256 and nuspec checks
        contracts_bytes = build_nupkg(pkg_id="Hexalith.Tenants.Contracts")
        contracts_hash = hashlib.sha256(contracts_bytes).hexdigest()
        server_bytes = build_nupkg(
            pkg_id="Hexalith.Tenants.Server",
            deps={f"Hexalith.EventStore.{d}": "8.1.0" for d in verify.SERVER_DEPS},
        )
        server_hash = hashlib.sha256(server_bytes).hexdigest()
        # Real pinned hashes reject mismatched fixture bytes
        with self.assertRaisesRegex(verify.Mismatch, "SHA-256"):
            verify.package("Hexalith.Tenants.Contracts", contracts_bytes)
        with patch.dict(
            verify.PACKAGES,
            {
                "Hexalith.Tenants.Contracts": ("8.3.0", verify.TENANTS_SHA, ("Contracts",), contracts_hash),
                "Hexalith.Tenants.Server": ("8.3.0", verify.TENANTS_SHA, verify.SERVER_DEPS, server_hash),
            },
        ):
            self.assertTrue(verify.package("Hexalith.Tenants.Contracts", contracts_bytes)["hash_pinned"])
            self.assertTrue(verify.package("Hexalith.Tenants.Server", server_bytes)["hash_pinned"])

        # Bad nuspec fields fail even if hash matches
        for bad_bytes in [
            build_nupkg(pkg_id="Hexalith.Tenants.Contracts", commit="0" * 40),
            build_nupkg(pkg_id="Hexalith.Tenants.Contracts", repo_url="https://github.com/Other/Repo"),
            build_nupkg(pkg_id="Hexalith.Tenants.Contracts", version="8.2.0"),
            build_nupkg(pkg_id="Hexalith.Tenants.Contracts", deps={"Hexalith.EventStore.Contracts": "8.0.0"}),
        ]:
            bad_hash = hashlib.sha256(bad_bytes).hexdigest()
            with patch.dict(
                verify.PACKAGES,
                {"Hexalith.Tenants.Contracts": ("8.3.0", verify.TENANTS_SHA, ("Contracts",), bad_hash)},
            ):
                with self.assertRaises(verify.Mismatch):
                    verify.package("Hexalith.Tenants.Contracts", bad_bytes)

        # Restore failure leaves package checks unrun and fails finish
        verify.main("init")
        with patch.object(verify, "restore", side_effect=verify.Mismatch("Clean NuGet.org restore failed")):
            self.assertFalse(verify.main("packages"))
        rows = json.loads(self.receipt.read_text())["checks"]
        self.assertEqual("failed", rows["restore"]["status"])
        self.assertEqual("unrun", rows["Hexalith.Tenants.Contracts"]["status"])
        self.assertEqual("unrun", rows["Hexalith.Tenants.Server"]["status"])
        self.assertFalse(verify.main("finish"))

    def test_finish_fail_closed_and_always_withholds_clearance(self):
        verify.main("init")
        report = json.loads(self.receipt.read_text())
        checks = report["checks"]
        self.assertEqual(9, len(checks))

        for rel_key, spec in verify.RELEASES.items():
            checks[rel_key] = {
                "status": "pass",
                "repository": spec["repository"],
                "tag": spec["tag"],
                "revision": spec["sha"],
                "ci_run": spec["ci_run"],
                "release_run": spec["release_run"],
                "publish_job": spec["publish_job"],
                "artifact_id": spec["artifact_id"],
                "artifact_digest": spec["artifact_digest"],
                "containers": list(spec["containers"]),
                "publication_asset_sha256": "c" * 64,
                "payload_containers": {},
            }
        checks["restore"] = {
            "status": "pass",
            "target": "net11.0",
            "sdk": verify.SDK_VERSION,
            "feed": verify.FEED,
            "resolved": sorted(f"Hexalith.EventStore.{d}/8.1.0" for d in verify.SERVER_DEPS),
        }
        for name, (version, revision, deps, approved_hash) in verify.PACKAGES.items():
            checks[name] = {
                "status": "pass",
                "version": version,
                "sha256": approved_hash,
                "hash_pinned": True,
                "commit": revision,
                "direct": verify.dependencies(deps, "8.1.0"),
            }
        digests = {
            "tenants": ("1" * 64, "2" * 64),
            "tenants-api": ("3" * 64, "4" * 64),
            "eventstore": ("5" * 64, "6" * 64),
        }
        for repo, (p_sha, c_sha) in digests.items():
            spec = verify.IMAGES[repo]
            row = {
                "status": "pass",
                "tag": f"{verify.REGISTRY}/{repo}:{spec['tag']}",
                "parent_index": f"{verify.REGISTRY}/{repo}@sha256:{p_sha}",
                "child": f"{verify.REGISTRY}/{repo}@sha256:{c_sha}",
                "platform": "linux/amd64",
                "labels": verify.expected_labels(repo),
                "verified_layers": 3,
                "payload_digest_comparison": "not_present_in_public_payload",
            }
            if spec["required_dll"]:
                row["host_assembly"] = spec["required_dll"]
            checks[repo] = row
        checks["tenants_api_distinct"] = {
            "status": "pass",
            "tenants_child": checks["tenants"]["child"],
            "tenants_api_child": checks["tenants-api"]["child"],
            "distinct_child_digest": True,
            "tenants_host_assembly": "Hexalith.Tenants.dll",
            "tenants_api_host_assembly": "Hexalith.Tenants.Api.dll",
        }

        self.assertTrue(verify.complete(checks))

        # Tampered identical tenants-api child digest rejected
        with patch.dict(checks["tenants-api"], child=f"{verify.REGISTRY}/tenants-api@sha256:{'2' * 64}"), \
                patch.dict(checks["tenants_api_distinct"], tenants_api_child=f"{verify.REGISTRY}/tenants-api@sha256:{'2' * 64}"):
            self.assertFalse(verify.complete(checks))

        # Tampered payload_digest_comparison when release payload has container digest rejected
        with patch.dict(checks["release_eventstore"], payload_containers={"eventstore": {"child": "sha256:" + "9" * 64}}):
            self.assertFalse(verify.complete(checks))

        # PRIOR_STATUS != success fails finish even if all checks passed
        report["clearance"] = "tampered"
        self.receipt.write_text(json.dumps(report))
        with patch.dict(os.environ, {"PRIOR_STATUS": "failure"}):
            self.assertFalse(verify.main("finish"))
        failed_record = json.loads(self.receipt.read_text())
        self.assertEqual("incomplete or failed", failed_record["automated_result"])
        self.assertEqual("withheld", failed_record["clearance"])
        self.assertEqual("pending independent review", failed_record["reviewer"])

        # Passing finish still withholds clearance
        self.assertTrue(verify.main("finish"))
        passed_record = json.loads(self.receipt.read_text())
        self.assertEqual("passed", passed_record["automated_result"])
        self.assertEqual("withheld", passed_record["clearance"])
        self.assertEqual("pending independent review", passed_record["reviewer"])
        self.assertTrue(passed_record["run_url"].endswith("/runs/901/attempts/2"))
        summary = (self.root / "summary.md").read_text()
        self.assertIn("clearance withheld pending independent review", summary)
        self.assertNotIn("super-secret-password", summary)
        self.assertNotIn("ghs_secret_github_token_value", summary)


if __name__ == "__main__":
    unittest.main()
