"""Read-only, fixed-input verification for Hexalith.Tenants 8.3.0 and Hexalith.EventStore 8.1.0."""
import base64
from datetime import UTC, datetime
import hashlib
import http.client
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

REGISTRY = "registry.hexalith.com"
FEED = "https://api.nuget.org/v3/index.json"
SDK_VERSION = "11.0.101"
RECEIPT_NAME = "tenants-8-3-0-eventstore-8-1-0.json"

TENANTS_SHA = "af1710e947f07d5ce9246f918215cc526302d271"
EVENTSTORE_SHA = "9a7bdde3d0a35aca1f08101754628cdf54eaeacf"

RELEASES = {
    "release_tenants": {
        "repository": "Hexalith/Hexalith.Tenants",
        "tag": "v8.3.0",
        "version": "8.3.0",
        "sha": TENANTS_SHA,
        "ci_run": 52153999707,
        "release_run": 52159776151,
        "publish_job": 161293150669,
        "artifact_id": 17996026881,
        "artifact_digest": "sha256:aac4641ff2251e45c2348a5ac6663b21e328683f64e5c0a5647506974e946b24",
        "containers": ("tenants", "tenants-api"),
        "pinned_packages": {
            "Hexalith.Tenants.Contracts": "8a62d33af4da1462619fcbbebe77d66335c697cae28e0d791ca3710f3e4eed2e",
            "Hexalith.Tenants.Server": "dde3ec8f821dc4e0edd4eb2e3f6f3d6c3e2f421c2294749cb0bf168fb8bb1592",
        },
    },
    "release_eventstore": {
        "repository": "Hexalith/Hexalith.EventStore",
        "tag": "v8.1.0",
        "version": "8.1.0",
        "sha": EVENTSTORE_SHA,
        "ci_run": 52120616177,
        "release_run": 52123890191,
        "publish_job": 161181959744,
        "artifact_id": 17981629945,
        "artifact_digest": "sha256:206cf261c5133ef49d4a5c0647fb14489073e407a227ed252f2d811e281cf56b",
        "containers": ("eventstore",),
        "pinned_packages": {},
    },
}

SERVER_DEPS = ("Client", "Contracts", "DomainService", "Server", "ServiceDefaults")
PACKAGES = {
    "Hexalith.Tenants.Contracts": (
        "8.3.0",
        TENANTS_SHA,
        ("Contracts",),
        "8a62d33af4da1462619fcbbebe77d66335c697cae28e0d791ca3710f3e4eed2e",
    ),
    "Hexalith.Tenants.Server": (
        "8.3.0",
        TENANTS_SHA,
        SERVER_DEPS,
        "dde3ec8f821dc4e0edd4eb2e3f6f3d6c3e2f421c2294749cb0bf168fb8bb1592",
    ),
}

IMAGES = {
    "tenants": {
        "module": "Tenants",
        "release_key": "release_tenants",
        "tag": "8.3.0",
        "version": "8.3.0",
        "revision": TENANTS_SHA,
        "required_dll": "Hexalith.Tenants.dll",
        "forbidden_dll": "Hexalith.Tenants.Api.dll",
    },
    "tenants-api": {
        "module": "Tenants",
        "release_key": "release_tenants",
        "tag": "8.3.0",
        "version": "8.3.0",
        "revision": TENANTS_SHA,
        "required_dll": "Hexalith.Tenants.Api.dll",
        "forbidden_dll": None,
    },
    "eventstore": {
        "module": "EventStore",
        "release_key": "release_eventstore",
        "tag": "8.1.0",
        "version": "8.1.0",
        "revision": EVENTSTORE_SHA,
        "required_dll": None,
        "forbidden_dll": None,
    },
}

CHECK_KEYS = (
    "release_tenants",
    "release_eventstore",
    "restore",
    "Hexalith.Tenants.Contracts",
    "Hexalith.Tenants.Server",
    "tenants",
    "tenants-api",
    "eventstore",
    "tenants_api_distinct",
)

INDEX_TYPES = (
    "application/vnd.oci.image.index.v1+json",
    "application/vnd.docker.distribution.manifest.list.v2+json",
)
MANIFEST_TYPES = (
    "application/vnd.oci.image.manifest.v1+json",
    "application/vnd.docker.distribution.manifest.v2+json",
)

DIGEST_RE = re.compile(r"sha256:[0-9a-f]{64}\Z")
SHA40_RE = re.compile(r"[0-9a-f]{40}\Z")
TAG_RE = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._-]{0,127}\Z")
PUBLICATION_ASSET_NAME = "hexalith-package-publication.v1.json"
MAX_GITHUB_BYTES = 2 * 1024 * 1024
MAX_OCI_METADATA_BYTES = 8 * 1024 * 1024
MAX_REDIRECTS = 5


class Mismatch(Exception):
    """Only fixed diagnostic strings may be included in the receipt."""


def require(condition, reason):
    if not condition:
        raise Mismatch(reason)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise Mismatch(f"GitHub API HTTP {code}")


class _PublicAssetRedirect(urllib.request.HTTPRedirectHandler):
    max_redirections = MAX_REDIRECTS

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urllib.parse.urljoin(req.full_url, newurl)
        parsed = urllib.parse.urlsplit(target)
        host = (parsed.hostname or "").lower()
        require(
            parsed.scheme == "https"
            and parsed.username is None
            and parsed.password is None
            and parsed.port is None
            and (host == "github.com" or host.endswith(".githubusercontent.com")),
            "Disallowed publication asset redirect",
        )
        redirected = super().redirect_request(req, fp, code, msg, headers, target)
        if redirected is not None:
            for name in list(redirected.headers):
                if name.lower() == "authorization":
                    del redirected.headers[name]
            for name in list(redirected.unredirected_hdrs):
                if name.lower() == "authorization":
                    del redirected.unredirected_hdrs[name]
        return redirected


def _is_positive_int(value):
    return type(value) is int and value > 0


def _valid_digest(value):
    return isinstance(value, str) and DIGEST_RE.fullmatch(value) is not None


def _read_bounded(stream, limit, reason):
    data = stream.read(limit + 1)
    require(len(data) <= limit, reason)
    return data


def github_api(repository, path):
    """Send a bounded GET strictly to https://api.github.com with no redirect forwarding."""
    endpoint = f"https://api.github.com/repos/{repository}/{path}"
    parsed = urllib.parse.urlsplit(endpoint)
    require(
        parsed.scheme == "https"
        and parsed.netloc == "api.github.com"
        and parsed.username is None
        and parsed.password is None,
        "Invalid GitHub API endpoint",
    )
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "Hexalith.CiCd-verify",
    }
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(endpoint, headers=headers)
    opener = urllib.request.build_opener(_NoRedirect())
    try:
        with opener.open(request, timeout=30) as response:
            raw = _read_bounded(response, MAX_GITHUB_BYTES, "Oversized GitHub API response")
    except urllib.error.HTTPError as error:
        error.close()
        raise Mismatch(f"GitHub API HTTP {error.code}") from None
    document = json.loads(raw)
    require(isinstance(document, dict), "Unexpected GitHub API JSON type")
    return document


def download_public_asset(url, repository, tag):
    """Download a public release asset without ever attaching GITHUB_TOKEN."""
    parsed = urllib.parse.urlsplit(url)
    expected_prefix = f"/{repository}/releases/download/{tag}/"
    require(
        parsed.scheme == "https"
        and (parsed.hostname or "").lower() == "github.com"
        and parsed.username is None
        and parsed.password is None
        and parsed.port is None
        and parsed.path.startswith(expected_prefix),
        "Unexpected publication asset URL",
    )
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/octet-stream",
            "User-Agent": "Hexalith.CiCd-verify",
        },
    )
    opener = urllib.request.build_opener(_PublicAssetRedirect())
    try:
        with opener.open(request, timeout=30) as response:
            return _read_bounded(response, MAX_GITHUB_BYTES, "Oversized publication payload")
    except urllib.error.HTTPError as error:
        error.close()
        raise Mismatch(f"Publication asset HTTP {error.code}") from None


def _peel_tag(repository, tag):
    ref = github_api(repository, f"git/ref/tags/{tag}")
    require(ref.get("ref") == f"refs/tags/{tag}", "Wrong tag ref")
    obj = ref.get("object")
    require(isinstance(obj, dict), "Malformed tag object")
    kind, sha = obj.get("type"), obj.get("sha")
    require(kind in ("commit", "tag") and isinstance(sha, str) and SHA40_RE.fullmatch(sha),
            "Invalid tag git object")
    seen = set()
    while kind == "tag":
        require(sha not in seen and len(seen) < 16, "Annotated tag cycle or excessive depth")
        seen.add(sha)
        annotated = github_api(repository, f"git/tags/{sha}")
        require(annotated.get("sha") == sha, "Annotated tag object mismatch")
        obj = annotated.get("object")
        require(isinstance(obj, dict), "Malformed annotated tag target")
        kind, sha = obj.get("type"), obj.get("sha")
        require(kind in ("commit", "tag") and isinstance(sha, str) and SHA40_RE.fullmatch(sha),
                "Invalid annotated tag target")
    return sha


def _parse_release_markers(body):
    require(isinstance(body, str) and body.strip(), "Missing release body")
    markers = {}
    for raw_line in body.splitlines():
        line = raw_line.strip()
        if not line.startswith("hexalith-release"):
            continue
        key, sep, value = line.partition(":")
        require(sep == ":", "Malformed release marker")
        key = key.strip()
        value = value.strip()
        require(key not in markers, "Duplicate release marker")
        markers[key] = value
    return markers


def _extract_payload_containers(payload):
    """Extract optional container digest expectations from a public publication payload."""
    containers = payload.get("containers")
    if containers is None or containers == [] or containers == {}:
        return {}
    extracted = {}

    def normalize_entry(repo_name, entry):
        require(isinstance(repo_name, str) and repo_name.strip() == repo_name and repo_name,
                "Malformed payload container name")
        require(repo_name not in extracted, "Duplicate payload container entry")
        record = {}
        if isinstance(entry, str):
            require(_valid_digest(entry), "Invalid payload container digest")
            record["parent_index"] = entry
        elif isinstance(entry, dict):
            parent = (
                entry.get("parent_index")
                or entry.get("indexDigest")
                or entry.get("parentDigest")
                or entry.get("digest")
            )
            child = (
                entry.get("child")
                or entry.get("childDigest")
                or entry.get("amd64Digest")
            )
            if parent is not None:
                require(_valid_digest(parent), "Invalid payload parent digest")
                record["parent_index"] = parent
            if child is not None:
                require(_valid_digest(child), "Invalid payload child digest")
                record["child"] = child
            require(bool(record), "Payload container entry missing digests")
        else:
            raise Mismatch("Malformed payload container entry")
        extracted[repo_name] = record

    if isinstance(containers, dict):
        for repo_name, entry in containers.items():
            normalize_entry(repo_name, entry)
    elif isinstance(containers, list):
        for item in containers:
            require(isinstance(item, dict), "Malformed payload container item")
            repo_name = item.get("repository") or item.get("name") or item.get("image")
            normalize_entry(repo_name, item)
    else:
        raise Mismatch("Malformed payload containers field")
    return extracted


def verify_release(release_key):
    spec = RELEASES[release_key]
    repo = spec["repository"]
    tag = spec["tag"]
    expected_sha = spec["sha"]

    peeled_sha = _peel_tag(repo, tag)
    require(peeled_sha == expected_sha, "Wrong tag revision")

    rel = github_api(repo, f"releases/tags/{tag}")
    author = rel.get("author")
    published = rel.get("published_at")
    require(
        rel.get("tag_name") == tag
        and rel.get("draft") is False
        and rel.get("prerelease") is False
        and rel.get("immutable") is True
        and isinstance(author, dict)
        and author.get("login") == "github-actions[bot]"
        and isinstance(published, str)
        and bool(published.strip()),
        "Release not published, immutable, or authored by github-actions[bot]",
    )
    try:
        parsed_published = datetime.fromisoformat(published)
    except ValueError:
        raise Mismatch("Malformed release published_at") from None
    require(parsed_published.tzinfo is not None, "Missing release published_at timezone")

    markers = _parse_release_markers(rel.get("body"))
    require(markers.get("hexalith-release") == expected_sha, "Wrong hexalith-release marker")
    require(markers.get("hexalith-release-run") == str(spec["release_run"]),
            "Wrong hexalith-release-run marker")
    require(
        markers.get("hexalith-release-artifact") == f"{spec['artifact_id']} {spec['artifact_digest']}",
        "Wrong hexalith-release-artifact marker",
    )
    raw_containers = markers.get("hexalith-release-containers", "")
    observed_containers = tuple(item.strip() for item in raw_containers.split(",") if item.strip())
    require(observed_containers == spec["containers"], "Wrong hexalith-release-containers marker")

    for run_id, workflow, event in (
        (spec["ci_run"], "ci", "push"),
        (spec["release_run"], "release", "workflow_dispatch"),
    ):
        run = github_api(repo, f"actions/runs/{run_id}")
        require(
            run.get("id") == run_id
            and run.get("head_sha") == expected_sha
            and run.get("event") == event
            and run.get("path") == f".github/workflows/{workflow}.yml"
            and run.get("status") == "completed"
            and run.get("conclusion") == "success",
            f"{workflow} run failed or mismatched",
        )

    job = github_api(repo, f"actions/jobs/{spec['publish_job']}")
    require(
        job.get("id") == spec["publish_job"]
        and job.get("run_id") == spec["release_run"]
        and job.get("name") == "publish"
        and job.get("head_sha") == expected_sha
        and job.get("status") == "completed"
        and job.get("conclusion") == "success",
        "Publish job failed or mismatched",
    )

    artifact = github_api(repo, f"actions/artifacts/{spec['artifact_id']}")
    wf_run = artifact.get("workflow_run")
    require(
        artifact.get("id") == spec["artifact_id"]
        and artifact.get("name") == "release"
        and artifact.get("digest") == spec["artifact_digest"]
        and artifact.get("expired") is False
        and isinstance(wf_run, dict)
        and wf_run.get("id") == spec["release_run"]
        and wf_run.get("head_sha") == expected_sha,
        "Audited payload artifact metadata mismatch",
    )

    assets = rel.get("assets")
    require(isinstance(assets, list), "Missing release assets")
    matching = [a for a in assets if isinstance(a, dict) and a.get("name") == PUBLICATION_ASSET_NAME]
    require(len(matching) == 1, "Missing or duplicate publication asset")
    asset = matching[0]
    download_url = asset.get("browser_download_url")
    require(isinstance(download_url, str) and bool(download_url), "Missing publication asset URL")

    raw_payload = download_public_asset(download_url, repo, tag)
    asset_sha256 = hashlib.sha256(raw_payload).hexdigest()
    asset_digest = asset.get("digest")
    if asset_digest is not None:
        require(_valid_digest(asset_digest) and asset_digest == "sha256:" + asset_sha256,
                "Publication asset digest mismatch")
    asset_size = asset.get("size")
    if asset_size is not None:
        require(_is_positive_int(asset_size) and len(raw_payload) == asset_size,
                "Publication asset size mismatch")

    payload = json.loads(raw_payload)
    require(isinstance(payload, dict), "Malformed publication payload JSON")
    require(
        payload.get("schema") == "hexalith.package-publication.v1"
        and payload.get("repository") == repo
        and payload.get("sha") == expected_sha
        and payload.get("version") == spec["version"]
        and payload.get("artifactId") == spec["artifact_id"]
        and payload.get("artifactDigest") == spec["artifact_digest"]
        and payload.get("artifactRun") == spec["release_run"],
        "Publication payload metadata mismatch",
    )

    packages = payload.get("packages")
    require(isinstance(packages, list), "Malformed publication payload packages")
    for pkg_id, expected_hash in spec["pinned_packages"].items():
        entries = [p for p in packages if isinstance(p, dict) and p.get("id") == pkg_id]
        require(len(entries) == 1 and entries[0].get("archiveSha256") == expected_hash,
                "Publication payload package archive SHA-256 mismatch")

    payload_containers = _extract_payload_containers(payload)
    return {
        "repository": repo,
        "tag": tag,
        "revision": expected_sha,
        "ci_run": spec["ci_run"],
        "release_run": spec["release_run"],
        "publish_job": spec["publish_job"],
        "artifact_id": spec["artifact_id"],
        "artifact_digest": spec["artifact_digest"],
        "containers": list(spec["containers"]),
        "publication_asset_sha256": asset_sha256,
        "payload_containers": payload_containers,
    }


def _registry_auth_header():
    user = os.environ.get("REGISTRY_PULL_USERNAME", "")
    password = os.environ.get("REGISTRY_PULL_PASSWORD", "")
    require(
        user.strip()
        and password.strip()
        and ":" not in user
        and "\r" not in user
        and "\n" not in user
        and "\r" not in password
        and "\n" not in password,
        "Pull secrets missing or invalid",
    )
    return "Basic " + base64.b64encode(f"{user}:{password}".encode("utf-8")).decode("ascii")


def fetch_oci(repository, reference, kind, *, size=None):
    """Stream a single authenticated GET directly to registry.hexalith.com without redirects or retries."""
    auth = _registry_auth_header()
    if kind == "index":
        require(isinstance(reference, str) and TAG_RE.fullmatch(reference), "Invalid tag reference")
        expected_digest = None
        path = f"/v2/{repository}/manifests/{reference}"
        accept = ", ".join(INDEX_TYPES)
    elif kind == "manifest":
        require(_valid_digest(reference), "Invalid manifest digest")
        expected_digest = reference
        path = f"/v2/{repository}/manifests/{reference}"
        accept = ", ".join(MANIFEST_TYPES)
    elif kind in ("config", "layer"):
        require(_valid_digest(reference), "Invalid blob digest")
        expected_digest = reference
        path = f"/v2/{repository}/blobs/{reference}"
        accept = "*/*"
    else:
        raise Mismatch("Invalid OCI request kind")

    headers = {
        "Authorization": auth,
        "Cache-Control": "no-cache",
        "Accept": accept,
    }
    conn = http.client.HTTPSConnection(REGISTRY, timeout=60)
    try:
        conn.request("GET", path, headers=headers)
        with conn.getresponse() as response:
            require(response.status == 200, f"Registry {kind} HTTP {response.status}")
            header_digest = response.getheader("Docker-Content-Digest")
            hashed = hashlib.sha256()
            count = 0
            data = bytearray()
            while chunk := response.read(1024 * 1024):
                count += len(chunk)
                hashed.update(chunk)
                if kind != "layer":
                    require(count <= MAX_OCI_METADATA_BYTES, "Oversized metadata")
                    data.extend(chunk)
            observed_digest = "sha256:" + hashed.hexdigest()
            require(size is None or count == size, f"Wrong {kind} size")
            if kind == "index":
                require(_valid_digest(header_digest) and header_digest == observed_digest,
                        "Wrong index digest header")
            else:
                require(observed_digest == expected_digest, f"Wrong {kind} digest")
                if header_digest is not None:
                    require(header_digest == expected_digest, "Wrong digest header")
            if kind == "layer":
                return None, observed_digest, count
            document = json.loads(data)
            require(isinstance(document, dict), f"Malformed {kind} JSON")
            return document, observed_digest, count
    finally:
        conn.close()


def expected_labels(repository):
    spec = IMAGES[repository]
    return {
        "source": "https://github.com/Hexalith/Hexalith." + spec["module"],
        "version": spec["version"],
        "revision": spec["revision"],
    }


def _select_linux_amd64_child(index_doc):
    require(
        index_doc.get("schemaVersion") == 2
        and index_doc.get("mediaType") in INDEX_TYPES
        and "layers" not in index_doc
        and isinstance(index_doc.get("manifests"), list)
        and len(index_doc["manifests"]) > 0,
        "Expected an OCI image index or Docker manifest list",
    )
    candidates = []
    for entry in index_doc["manifests"]:
        require(isinstance(entry, dict), "Malformed index descriptor")
        annotations = entry.get("annotations")
        if isinstance(annotations, dict) and annotations.get("vnd.docker.reference.type") == "attestation-manifest":
            continue
        platform = entry.get("platform")
        if not isinstance(platform, dict):
            continue
        os_name, arch = platform.get("os"), platform.get("architecture")
        if (os_name, arch) == ("unknown", "unknown"):
            continue
        if (os_name, arch) == ("linux", "amd64"):
            candidates.append(entry)
    require(len(candidates) == 1, "Expected exactly one linux/amd64 image descriptor")
    child = candidates[0]
    child_digest = child.get("digest")
    child_size = child.get("size")
    child_media = child.get("mediaType")
    require(_valid_digest(child_digest), "Invalid child manifest digest")
    require(_is_positive_int(child_size), "Invalid child manifest size")
    if child_media is not None:
        require(child_media in MANIFEST_TYPES, "Unexpected child manifest media type")
    return child_digest, child_size


def _token_matches_dll(token, dll_name):
    return token == dll_name or token.endswith("/" + dll_name) or token.endswith("\\" + dll_name)


def _verify_host_entrypoint(repository, cfg):
    spec = IMAGES[repository]
    required_dll = spec["required_dll"]
    forbidden_dll = spec["forbidden_dll"]
    if not required_dll and not forbidden_dll:
        return None
    entrypoint = cfg.get("Entrypoint")
    cmd = cfg.get("Cmd")
    tokens = []
    for field in (entrypoint, cmd):
        if field is None:
            continue
        require(isinstance(field, list) and all(isinstance(item, str) for item in field),
                "Malformed OCI Entrypoint or Cmd")
        tokens.extend(field)
    if required_dll:
        require(any(_token_matches_dll(token, required_dll) for token in tokens),
                "Wrong host assembly in Entrypoint/Cmd")
    if forbidden_dll:
        require(not any(_token_matches_dll(token, forbidden_dll) or forbidden_dll in token for token in tokens),
                "Unexpected API assembly in tenants Entrypoint/Cmd")
    return required_dll


def compare_payload_containers(repository, parent_digest, child_digest, release_row):
    if not isinstance(release_row, dict) or release_row.get("status") != "pass":
        return "release_unverified"
    payload_containers = release_row.get("payload_containers")
    if not isinstance(payload_containers, dict) or repository not in payload_containers:
        return "not_present_in_public_payload"
    expected = payload_containers[repository]
    require(isinstance(expected, dict) and bool(expected), "Malformed payload container comparison")
    if "parent_index" in expected:
        require(expected["parent_index"] == parent_digest, "Payload parent index digest mismatch")
    if "child" in expected:
        require(expected["child"] == child_digest, "Payload child digest mismatch")
    return "matched"


def image(repository, release_row=None):
    spec = IMAGES[repository]
    index_doc, parent_digest, _ = fetch_oci(repository, spec["tag"], "index")
    child_digest, child_size = _select_linux_amd64_child(index_doc)
    require(child_digest != parent_digest, "Child digest matches parent index")

    manifest, _, _ = fetch_oci(repository, child_digest, "manifest", size=child_size)
    require(
        manifest.get("schemaVersion") == 2
        and manifest.get("mediaType") in MANIFEST_TYPES
        and "manifests" not in manifest
        and isinstance(manifest.get("layers"), list)
        and len(manifest["layers"]) > 0,
        "Expected a child manifest with layers",
    )

    config_desc = manifest.get("config")
    require(
        isinstance(config_desc, dict)
        and _valid_digest(config_desc.get("digest"))
        and _is_positive_int(config_desc.get("size")),
        "Malformed config descriptor",
    )
    details, _, _ = fetch_oci(repository, config_desc["digest"], "config", size=config_desc["size"])
    require((details.get("os"), details.get("architecture")) == ("linux", "amd64"), "Wrong platform")

    cfg = details.get("config")
    require(isinstance(cfg, dict), "Missing OCI image config")
    labels = cfg.get("Labels")
    require(isinstance(labels, dict), "Missing OCI image labels")
    expected = expected_labels(repository)
    for key, value in expected.items():
        require(labels.get("org.opencontainers.image." + key) == value, f"Wrong OCI {key}")

    host_assembly = _verify_host_entrypoint(repository, cfg)

    for layer in manifest["layers"]:
        require(
            isinstance(layer, dict)
            and _valid_digest(layer.get("digest"))
            and _is_positive_int(layer.get("size")),
            "Malformed layer descriptor",
        )
        fetch_oci(repository, layer["digest"], "layer", size=layer["size"])

    comparison = compare_payload_containers(repository, parent_digest, child_digest, release_row)
    result = {
        "tag": f"{REGISTRY}/{repository}:{spec['tag']}",
        "parent_index": f"{REGISTRY}/{repository}@{parent_digest}",
        "child": f"{REGISTRY}/{repository}@{child_digest}",
        "platform": "linux/amd64",
        "labels": expected,
        "verified_layers": len(manifest["layers"]),
        "payload_digest_comparison": comparison,
    }
    if host_assembly:
        result["host_assembly"] = host_assembly
    return result


def _child_digest_from_ref(ref, repository):
    prefix = f"{REGISTRY}/{repository}@"
    if not isinstance(ref, str) or not ref.startswith(prefix):
        return None
    digest = ref[len(prefix):]
    return digest if _valid_digest(digest) else None


def verify_tenants_api_distinct(tenants_row, tenants_api_row):
    tenants_digest = _child_digest_from_ref(tenants_row.get("child"), "tenants")
    tenants_api_digest = _child_digest_from_ref(tenants_api_row.get("child"), "tenants-api")
    require(tenants_digest is not None and tenants_api_digest is not None, "Missing verified child digest")
    require(tenants_api_digest != tenants_digest, "tenants-api child digest matches tenants")
    require(tenants_row.get("host_assembly") == "Hexalith.Tenants.dll",
            "Missing verified tenants host assembly")
    require(tenants_api_row.get("host_assembly") == "Hexalith.Tenants.Api.dll",
            "Missing verified tenants-api host assembly")
    return {
        "tenants_child": tenants_row["child"],
        "tenants_api_child": tenants_api_row["child"],
        "distinct_child_digest": True,
        "tenants_host_assembly": "Hexalith.Tenants.dll",
        "tenants_api_host_assembly": "Hexalith.Tenants.Api.dll",
    }


def dependencies(names, version):
    return {"Hexalith.EventStore." + name: version for name in names}


def package(name, content):
    version, revision, deps, approved_hash = PACKAGES[name]
    observed = hashlib.sha256(content).hexdigest()
    require(observed == approved_hash, "Wrong archive SHA-256")
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        specs = [entry for entry in archive.namelist() if entry.endswith(".nuspec")]
        require(len(specs) == 1, "Expected exactly one nuspec")
        metadata = ET.fromstring(archive.read(specs[0])).find("{*}metadata")
    require(metadata is not None, "Missing nuspec metadata")
    require(
        metadata.findtext("{*}id") == name and metadata.findtext("{*}version") == version,
        "Wrong package identity",
    )
    repo = metadata.find("{*}repository")
    require(repo is not None, "Missing nuspec repository")
    source = "https://github.com/Hexalith/Hexalith.Tenants"
    require(
        repo.get("commit") == revision
        and repo.get("url", "").rstrip("/").removesuffix(".git") == source,
        "Wrong nuspec repository or commit",
    )
    expected = dependencies(deps, "8.1.0")
    direct = [
        (d.attrib["id"], d.attrib["version"])
        for d in metadata.findall(".//{*}dependency")
        if d.attrib.get("id", "").lower().startswith("hexalith.eventstore")
    ]
    require(sorted(direct) == sorted(expected.items()), "Wrong direct EventStore dependencies")
    return {
        "version": version,
        "sha256": observed,
        "hash_pinned": True,
        "commit": revision,
        "direct": expected,
    }


def verify_assets(assets, cache):
    require(isinstance(assets, dict), "Malformed project.assets.json")
    require(set(assets["project"]["restore"]["sources"]) == {FEED}, "Unexpected package feed")
    require(
        [Path(p).resolve() for p in assets["packageFolders"]] == [cache.resolve()],
        "Unexpected package cache or fallback folder",
    )
    target = assets["targets"]["net11.0"]
    for name in PACKAGES:
        require(name + "/8.3.0" in target, "Wrong restored Tenants version")
    resolved = sorted(p for p in target if p.lower().startswith("hexalith.eventstore"))
    require(
        resolved == sorted(f"{k}/{v}" for k, v in dependencies(SERVER_DEPS, "8.1.0").items()),
        "Wrong resolved EventStore closure",
    )
    return {"target": "net11.0", "sdk": SDK_VERSION, "feed": FEED, "resolved": resolved}


def restore(root):
    cache = root / "packages"
    (root / "global.json").write_text(
        json.dumps({"sdk": {"version": SDK_VERSION, "rollForward": "disable"}})
    )
    (root / "NuGet.Config").write_text(
        f'<configuration><packageSources><clear/><add key="nuget.org" value="{FEED}"/></packageSources>'
        "<fallbackPackageFolders><clear/></fallbackPackageFolders></configuration>"
    )
    (root / "Check.csproj").write_text(
        '<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><TargetFramework>net11.0</TargetFramework>'
        '</PropertyGroup><ItemGroup><PackageReference Include="Hexalith.Tenants.Contracts" Version="[8.3.0]"/>'
        '<PackageReference Include="Hexalith.Tenants.Server" Version="[8.3.0]"/></ItemGroup></Project>'
    )
    env = dict(
        os.environ,
        NUGET_PACKAGES=str(cache),
        NUGET_HTTP_CACHE_PATH=str(root / "http"),
        NUGET_SCRATCH=str(root / "scratch"),
        NUGET_PLUGINS_CACHE_PATH=str(root / "plugins"),
        DOTNET_CLI_HOME=str(root / "cli"),
        DOTNET_CLI_TELEMETRY_OPTOUT="1",
    )
    require(not cache.exists() and not (root / "http").exists(), "Package cache already present")
    result = subprocess.run(
        [
            "dotnet",
            "restore",
            "Check.csproj",
            "--configfile",
            "NuGet.Config",
            "--no-http-cache",
            "--force",
            "--disable-parallel",
            "-p:Configuration=Release",
        ],
        cwd=root,
        env=env,
        timeout=300,
        capture_output=True,
    )
    require(result.returncode == 0, "Clean NuGet.org restore failed")
    return verify_assets(json.loads((root / "obj/project.assets.json").read_bytes()), cache)


def read_restored_package(name, root):
    version = PACKAGES[name][0]
    path = f"{name.lower()}/{version}/{name.lower()}.{version}.nupkg"
    return (root / "packages" / path).read_bytes()


def attempt(operation, *args):
    try:
        return {"status": "pass", **operation(*args)}
    except Mismatch as error:
        return {"status": "failed", "reason": str(error)}
    except urllib.error.HTTPError as error:
        error.close()
        return {"status": "failed", "reason": f"HTTP {error.code}"}
    except Exception as error:
        # Raw transport, package and subprocess errors can contain private values.
        return {"status": "failed", "reason": type(error).__name__}


def identity():
    env = os.environ
    require(
        env.get("GITHUB_REPOSITORY") == "Hexalith/Hexalith.CiCd"
        and env.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
        and env.get("GITHUB_REF") == "refs/heads/main"
        and env.get("RUNNER_ENVIRONMENT") == "github-hosted"
        and env.get("RUNNER_OS") == "Linux"
        and env.get("RUNNER_ARCH") == "X64"
        and bool(env.get("GITHUB_RUN_ID", "").strip())
        and bool(env.get("GITHUB_RUN_ATTEMPT", "").strip())
        and bool(SHA40_RE.fullmatch(env.get("GITHUB_SHA", ""))),
        "Wrong runner or dispatch context",
    )
    url = f"https://github.com/Hexalith/Hexalith.CiCd/actions/runs/{env['GITHUB_RUN_ID']}"
    return {
        "run_url": url + "/attempts/" + env["GITHUB_RUN_ATTEMPT"],
        "workflow_sha": env["GITHUB_SHA"],
    }


def initial(context):
    return {
        **context,
        "clearance": "withheld",
        "reviewer": "pending independent review",
        "runner": "github-hosted ubuntu-24.04 x64",
        "sdk": SDK_VERSION,
        "targets": {
            "tenants": {
                "repository": RELEASES["release_tenants"]["repository"],
                "tag": RELEASES["release_tenants"]["tag"],
                "revision": TENANTS_SHA,
                "ci_run": RELEASES["release_tenants"]["ci_run"],
                "release_run": RELEASES["release_tenants"]["release_run"],
                "publish_job": RELEASES["release_tenants"]["publish_job"],
                "artifact_id": RELEASES["release_tenants"]["artifact_id"],
                "artifact_digest": RELEASES["release_tenants"]["artifact_digest"],
                "images": [f"{REGISTRY}/tenants:8.3.0", f"{REGISTRY}/tenants-api:8.3.0"],
            },
            "eventstore": {
                "repository": RELEASES["release_eventstore"]["repository"],
                "tag": RELEASES["release_eventstore"]["tag"],
                "revision": EVENTSTORE_SHA,
                "ci_run": RELEASES["release_eventstore"]["ci_run"],
                "release_run": RELEASES["release_eventstore"]["release_run"],
                "publish_job": RELEASES["release_eventstore"]["publish_job"],
                "artifact_id": RELEASES["release_eventstore"]["artifact_id"],
                "artifact_digest": RELEASES["release_eventstore"]["artifact_digest"],
                "images": [f"{REGISTRY}/eventstore:8.1.0"],
            },
        },
        "checks": {key: {"status": "unrun"} for key in CHECK_KEYS},
    }


def complete(checks):
    if not isinstance(checks, dict) or set(checks) != set(CHECK_KEYS):
        return False
    if any(not isinstance(row, dict) or row.get("status") != "pass" for row in checks.values()):
        return False

    for rel_key, spec in RELEASES.items():
        row = checks[rel_key]
        if (
            row.get("repository") != spec["repository"]
            or row.get("tag") != spec["tag"]
            or row.get("revision") != spec["sha"]
            or row.get("ci_run") != spec["ci_run"]
            or row.get("release_run") != spec["release_run"]
            or row.get("publish_job") != spec["publish_job"]
            or row.get("artifact_id") != spec["artifact_id"]
            or row.get("artifact_digest") != spec["artifact_digest"]
            or row.get("containers") != list(spec["containers"])
            or not isinstance(row.get("publication_asset_sha256"), str)
            or re.fullmatch(r"[0-9a-f]{64}", row["publication_asset_sha256"]) is None
            or not isinstance(row.get("payload_containers"), dict)
        ):
            return False

    restore_row = checks["restore"]
    expected_resolved = sorted(f"{k}/{v}" for k, v in dependencies(SERVER_DEPS, "8.1.0").items())
    if (
        restore_row.get("target") != "net11.0"
        or restore_row.get("sdk") != SDK_VERSION
        or restore_row.get("feed") != FEED
        or restore_row.get("resolved") != expected_resolved
    ):
        return False

    for name, (version, revision, deps, approved_hash) in PACKAGES.items():
        row = checks[name]
        if (
            row.get("version") != version
            or row.get("sha256") != approved_hash
            or row.get("hash_pinned") is not True
            or row.get("commit") != revision
            or row.get("direct") != dependencies(deps, "8.1.0")
        ):
            return False

    for repo, spec in IMAGES.items():
        row = checks[repo]
        parent_digest = _child_digest_from_ref(row.get("parent_index"), repo)
        child_digest = _child_digest_from_ref(row.get("child"), repo)
        if (
            row.get("tag") != f"{REGISTRY}/{repo}:{spec['tag']}"
            or parent_digest is None
            or child_digest is None
            or parent_digest == child_digest
            or row.get("platform") != "linux/amd64"
            or not _is_positive_int(row.get("verified_layers"))
            or row.get("labels") != expected_labels(repo)
        ):
            return False
        if spec["required_dll"] and row.get("host_assembly") != spec["required_dll"]:
            return False
        try:
            expected_comparison = compare_payload_containers(
                repo, parent_digest, child_digest, checks[spec["release_key"]]
            )
        except Mismatch:
            return False
        if (
            expected_comparison not in ("matched", "not_present_in_public_payload")
            or row.get("payload_digest_comparison") != expected_comparison
        ):
            return False

    distinct_row = checks["tenants_api_distinct"]
    tenants_child = _child_digest_from_ref(checks["tenants"].get("child"), "tenants")
    tenants_api_child = _child_digest_from_ref(checks["tenants-api"].get("child"), "tenants-api")
    if (
        tenants_child is None
        or tenants_api_child is None
        or tenants_api_child == tenants_child
        or distinct_row.get("distinct_child_digest") is not True
        or distinct_row.get("tenants_child") != checks["tenants"]["child"]
        or distinct_row.get("tenants_api_child") != checks["tenants-api"]["child"]
        or distinct_row.get("tenants_host_assembly") != "Hexalith.Tenants.dll"
        or distinct_row.get("tenants_api_host_assembly") != "Hexalith.Tenants.Api.dll"
    ):
        return False

    return True


def main(stage):
    context = identity()
    root = Path(os.environ["RUNNER_TEMP"])
    path = root / RECEIPT_NAME
    report = initial(context) if stage == "init" else json.loads(path.read_bytes())
    require(
        isinstance(report, dict) and all(report.get(k) == v for k, v in context.items()),
        "Receipt belongs to another run",
    )
    checks = report["checks"]

    def save():
        report["clearance"] = "withheld"
        report["reviewer"] = "pending independent review"
        report["utc"] = datetime.now(UTC).isoformat()
        temp = path.with_suffix(".tmp")
        temp.write_text(json.dumps(report, indent=2) + "\n")
        temp.replace(path)

    def check(key, operation, *args):
        checks[key] = attempt(operation, *args)
        checks[key]["utc"] = datetime.now(UTC).isoformat()
        save()
        print(key, checks[key]["status"], checks[key].get("reason", ""))

    if stage == "init":
        save()
        return True
    if stage == "release":
        for rel_key in RELEASES:
            check(rel_key, verify_release, rel_key)
        keys = tuple(RELEASES)
    elif stage == "images":
        for repo, spec in IMAGES.items():
            check(repo, image, repo, checks.get(spec["release_key"]))
        if checks["tenants"]["status"] == "pass" and checks["tenants-api"]["status"] == "pass":
            check("tenants_api_distinct", verify_tenants_api_distinct, checks["tenants"], checks["tenants-api"])
        keys = (*IMAGES, "tenants_api_distinct")
    elif stage == "packages":
        with tempfile.TemporaryDirectory(dir=root) as directory:
            scratch = Path(directory)
            check("restore", restore, scratch)
            if checks["restore"]["status"] == "pass":
                for name in PACKAGES:
                    check(name, lambda n: package(n, read_restored_package(n, scratch)), name)
        keys = ("restore", *PACKAGES)
    elif stage == "finish":
        passed = complete(checks) and os.environ.get("PRIOR_STATUS") == "success"
        report["automated_result"] = "passed" if passed else "incomplete or failed"
        save()
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary:
            print("## Tenants 8.3.0 + EventStore 8.1.0 — clearance withheld pending independent review",
                  file=summary)
            print(
                f"\n[Hosted attempt]({context['run_url']}) · {report['utc']} · {report['automated_result']}\n",
                file=summary,
            )
            for key, row in checks.items():
                print(f"- {key} — {row['status']}", file=summary)
        return passed
    else:
        raise ValueError("Invalid stage")
    return all(checks[key]["status"] == "pass" for key in keys)


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1]) else 1)
