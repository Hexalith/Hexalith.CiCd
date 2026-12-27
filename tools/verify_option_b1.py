"""Read-only, fixed-input verification for the approved Option B1 combination."""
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
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

REGISTRY = "registry.hexalith.com"
TENANTS = "8e5b12d4081e4c1ce9695d299fd028054745fcda"
FOLDERS = "75342a54011f8f8ba99233d3da3db410c17a18c5"
GATEWAY = "dd6675c3b4fb612bd29273fde91205a95ca1d435"
TENANTS_URL = "https://github.com/Hexalith/Hexalith.Tenants"
ISSUE = "https://github.com/Hexalith/Hexalith.EventStore/issues/455#issuecomment-"
CI_RUN, RELEASE_RUN, PUBLISH_JOB = 50507449675, 50511871804, 155888377148
# Owner records 7873118445 and 7819456474. Only linux/amd64 child manifests.
IMAGES = {
    "tenants": ("7e1255eb85cdd245079928a03683fce7acf3f302f36be6e57a8533d85e356a4a",
                "Tenants", "8.2.0", TENANTS),
    "eventstore": ("63c149575698a4821cd7bc2890106c0d2e9a98935c5535d749b4e625a43a1d1b",
                   "EventStore", "7.1.0", GATEWAY),
    "hexalith-folders-server": ("4e14e00d1ce08c589ef3bbbb06b48fbdccf03d0f37562657c6473385eaa41170",
                                "Folders", "2.7.1", FOLDERS),
    "hexalith-folders-ui": ("6a846c417c0e61f51b9daba3c708bd76199a30e1736fc448877f541886cf2848",
                            "Folders", "2.7.1", FOLDERS),
    "hexalith-folders-workers": ("1b8a19cefdaceb5b5d929df20aa7cec27cd8ddb0ea784e48cbcc05b032a54291",
                                 "Folders", "2.7.1", FOLDERS),
}
SERVER_DEPS = ("Client", "Contracts", "DomainService", "Server", "ServiceDefaults")
PACKAGES = {
    "Hexalith.Tenants.Contracts": ("8.2.0", TENANTS, ("Contracts",),
                                   "11f7f79b4caca09a65f98b7a305fb399f53a07d934ca9f8f846f227354276a69"),
    "Hexalith.Tenants.Server": ("8.2.0", TENANTS, SERVER_DEPS,
                                "a4874c1064ac9efb19303eaf515583d223ddff817688c6c802f93374017d791a"),
    "Hexalith.Folders": ("2.7.1", FOLDERS, ("Client", "Contracts"), None),
    "Hexalith.Folders.Contracts": ("2.7.1", FOLDERS, ("Contracts",), None),
}
FEED = "https://api.nuget.org/v3/index.json"
MANIFEST_TYPES = ("application/vnd.oci.image.manifest.v1+json",
                  "application/vnd.docker.distribution.manifest.v2+json")


class Mismatch(Exception):
    """Only fixed diagnostic strings may be included in the receipt."""


def require(condition, reason):
    if not condition:
        raise Mismatch(reason)


def github(path):
    endpoint = "https://api.github.com/repos/Hexalith/Hexalith.Tenants/" + path
    with urllib.request.urlopen(endpoint, timeout=30) as response:
        return json.load(response)


def release():
    ref = github("git/ref/tags/v8.2.0")
    require(ref["ref"] == "refs/tags/v8.2.0" and ref["object"]["type"] == "commit"
            and ref["object"]["sha"] == TENANTS, "Wrong tag revision")
    tag = github("releases/tags/v8.2.0")
    require(tag["tag_name"] == "v8.2.0" and tag["draft"] is False
            and tag["prerelease"] is False and tag["published_at"], "Release not published")
    for run_id, workflow, event in [(CI_RUN, "ci", "push"), (RELEASE_RUN, "release", "workflow_dispatch")]:
        run = github(f"actions/runs/{run_id}")
        require(run["id"] == run_id and run["head_sha"] == TENANTS and run["event"] == event
                and run["path"] == f".github/workflows/{workflow}.yml"
                and run["status"] == "completed" and run["conclusion"] == "success",
                f"{workflow} run failed or mismatched")
    job = github(f"actions/jobs/{PUBLISH_JOB}")
    require(job["id"] == PUBLISH_JOB and job["run_id"] == RELEASE_RUN and job["name"] == "publish"
            and job["head_sha"] == TENANTS and job["status"] == "completed"
            and job["conclusion"] == "success", "Publish job failed or mismatched")
    return {"revision": TENANTS}


INDEX_TYPE = "application/vnd.oci.image.index.v1+json"


def fetch_oci(repository, digest, kind, size=None, *, tag=None):
    """Stream a single authenticated GET. Never follow redirects or use a local image store."""
    user = os.environ.get("REGISTRY_PULL_USERNAME", "")
    password = os.environ.get("REGISTRY_PULL_PASSWORD", "")
    require(user.strip() and password.strip() and ":" not in user, "Pull secrets missing or invalid")
    require(re.fullmatch(r"sha256:[0-9a-f]{64}", digest), "Invalid digest")
    manifest = kind in ("manifest", "index")
    if tag is not None:
        require(kind == "index" and re.fullmatch(r"[0-9]+[.][0-9]+[.][0-9]+", tag), "Invalid index tag")
    path = f"/v2/{repository}/{'manifests' if manifest else 'blobs'}/{tag or digest}"
    accept = INDEX_TYPE if kind == "index" else ", ".join(MANIFEST_TYPES)
    headers = {"Authorization": "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode(),
               "Cache-Control": "no-cache", "Accept": accept if manifest else "*/*"}
    conn = http.client.HTTPSConnection(REGISTRY, timeout=60)
    try:
        conn.request("GET", path, headers=headers)
        with conn.getresponse() as response:
            require(response.status == 200, f"Registry {kind} HTTP {response.status}")
            require(response.getheader("Docker-Content-Digest", None if tag else digest) == digest, "Wrong digest header")
            hashed = hashlib.sha256()
            count = 0
            data = bytearray()
            while chunk := response.read(1024 * 1024):
                count += len(chunk)
                hashed.update(chunk)
                if kind != "layer":
                    require(count <= 8 * 1024 * 1024, "Oversized metadata")
                    data.extend(chunk)
            require(size is None or count == size, f"Wrong {kind} size")
            require("sha256:" + hashed.hexdigest() == digest, f"Wrong {kind} digest")
            if kind != "layer":
                return json.loads(data)
    finally:
        conn.close()


def expected_labels(repository):
    _, module, version, revision = IMAGES[repository]
    return {"source": "https://github.com/Hexalith/Hexalith." + module,
            "version": version, "revision": revision}


def image(repository):
    sha = IMAGES[repository][0]
    return verify_child(repository, "sha256:" + sha, expected_labels(repository))


def verify_child(repository, digest, expected, *, size=None, entrypoint=None):
    manifest = fetch_oci(repository, digest, "manifest", size)
    require(manifest.get("schemaVersion") == 2 and manifest.get("mediaType") in MANIFEST_TYPES
            and "manifests" not in manifest and isinstance(manifest.get("layers"), list)
            and manifest["layers"], "Expected a child manifest with layers")
    config = manifest["config"]
    details = fetch_oci(repository, config["digest"], "config", config["size"])
    require((details["os"], details["architecture"]) == ("linux", "amd64"), "Wrong platform")
    labels = details["config"]["Labels"]
    if entrypoint is not None:
        command = (details["config"].get("Entrypoint") or []) + (details["config"].get("Cmd") or [])
        require(command == entrypoint,
                "Wrong container entrypoint")
    for key, value in expected.items():
        require(labels.get("org.opencontainers.image." + key) == value, f"Wrong OCI {key}")
    for layer in manifest["layers"]:
        fetch_oci(repository, layer["digest"], "layer", layer["size"])
    return {"child": f"{REGISTRY}/{repository}@{digest}", "platform": "linux/amd64",
            "labels": expected, "verified_layers": len(manifest["layers"])}


def dependencies(names, version):
    return {"Hexalith.EventStore." + name: version for name in names}


def package(name, content, *, packages=PACKAGES, eventstore=None):
    version, revision, deps, approved_hash = packages[name]
    observed = hashlib.sha256(content).hexdigest()
    require(approved_hash is None or observed == approved_hash, "Wrong archive SHA-256")
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        spec, = [entry for entry in archive.namelist() if entry.endswith(".nuspec")]
        metadata = ET.fromstring(archive.read(spec)).find("{*}metadata")
    require(metadata.findtext("{*}id") == name and metadata.findtext("{*}version") == version,
            "Wrong package identity")
    repo = metadata.find("{*}repository")
    source = "https://github.com/Hexalith/" + ".".join(name.split(".")[:2])
    require(repo.get("commit") == revision and repo.get("url", "").rstrip("/").removesuffix(".git") == source,
            "Wrong nuspec repository or commit")
    expected = dependencies(deps, eventstore or ("7.2.0" if revision == TENANTS else "7.1.0"))
    direct = [(d.attrib["id"], d.attrib["version"]) for d in metadata.findall(".//{*}dependency")
              if d.attrib["id"].lower().startswith("hexalith.eventstore")]
    require(sorted(direct) == sorted(expected.items()), "Wrong direct EventStore dependencies")
    return {"version": version, "sha256": observed, "hash_pinned": approved_hash is not None,
            "commit": revision, "direct": expected}


def verify_assets(assets, cache, *, tenants="8.2.0", eventstore="7.2.0"):
    require(set(assets["project"]["restore"]["sources"]) == {FEED}, "Unexpected package feed")
    require([Path(p).resolve() for p in assets["packageFolders"]] == [cache.resolve()],
            "Unexpected package cache or fallback folder")
    target = assets["targets"]["net11.0"]
    for name in ("Hexalith.Tenants.Contracts", "Hexalith.Tenants.Server"):
        require(f"{name}/{tenants}" in target, "Wrong restored Tenants version")
    resolved = sorted(p for p in target if p.lower().startswith("hexalith.eventstore"))
    require(resolved == sorted(f"{k}/{v}" for k, v in dependencies(SERVER_DEPS, eventstore).items()),
            "Wrong resolved EventStore closure")
    return {"target": "net11.0", "feed": FEED, "resolved": resolved}


def restore(root, *, sdk="11.0.100", tenants="8.2.0", eventstore="7.2.0"):
    cache = root / "packages"
    (root / "global.json").write_text(json.dumps({"sdk": {"version": sdk, "rollForward": "disable"}}))
    (root / "NuGet.Config").write_text(
        f'<configuration><packageSources><clear/><add key="nuget.org" value="{FEED}"/></packageSources>'
        '<fallbackPackageFolders><clear/></fallbackPackageFolders></configuration>')
    (root / "Check.csproj").write_text(
        '<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><TargetFramework>net11.0</TargetFramework>'
        f'</PropertyGroup><ItemGroup><PackageReference Include="Hexalith.Tenants.Contracts" Version="[{tenants}]"/>'
        f'<PackageReference Include="Hexalith.Tenants.Server" Version="[{tenants}]"/></ItemGroup></Project>')
    env = dict(os.environ, NUGET_PACKAGES=str(cache), NUGET_HTTP_CACHE_PATH=str(root / "http"),
               NUGET_SCRATCH=str(root / "scratch"), NUGET_PLUGINS_CACHE_PATH=str(root / "plugins"),
               DOTNET_CLI_HOME=str(root / "cli"), DOTNET_CLI_TELEMETRY_OPTOUT="1")
    require(not cache.exists() and not (root / "http").exists(), "Package cache already present")
    result = subprocess.run(["dotnet", "restore", "Check.csproj", "--configfile", "NuGet.Config",
                             "--no-http-cache", "--force", "--disable-parallel", "-p:Configuration=Release"],
                            cwd=root, env=env, timeout=300, capture_output=True)
    require(result.returncode == 0, "Clean NuGet.org restore failed")
    return verify_assets(json.loads((root / "obj/project.assets.json").read_bytes()), cache,
                         tenants=tenants, eventstore=eventstore)


def download(name, root):
    version = PACKAGES[name][0]
    path = f"{name.lower()}/{version}/{name.lower()}.{version}.nupkg"
    if name.startswith("Hexalith.Tenants."):
        return (root / "packages" / path).read_bytes()
    request = urllib.request.Request("https://api.nuget.org/v3-flatcontainer/" + path,
                                     headers={"Cache-Control": "no-cache"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def attempt(operation, *args):
    try:
        return {"status": "pass", **operation(*args)}
    except Mismatch as error:
        return {"status": "failed", "reason": str(error)}
    except urllib.error.HTTPError as error:
        return {"status": "failed", "reason": f"HTTP {error.code}"}
    except Exception as error:
        # Raw transport, package and subprocess errors can contain private values.
        return {"status": "failed", "reason": type(error).__name__}


def identity():
    env = os.environ
    require(env.get("GITHUB_REPOSITORY") == "Hexalith/Hexalith.CiCd"
            and env.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
            and env.get("GITHUB_REF") == "refs/heads/main"
            and env.get("RUNNER_ENVIRONMENT") == "github-hosted"
            and env.get("RUNNER_OS") == "Linux" and env.get("RUNNER_ARCH") == "X64",
            "Wrong runner or dispatch context")
    url = f"https://github.com/Hexalith/Hexalith.CiCd/actions/runs/{env['GITHUB_RUN_ID']}"
    return {"run_url": url + "/attempts/" + env["GITHUB_RUN_ATTEMPT"], "workflow_sha": env["GITHUB_SHA"]}


def initial(context):
    return {**context, "clearance": "withheld", "reviewer": "pending independent review",
            "runner": "github-hosted ubuntu-24.04 x64",
            "expected_children": {repo: f"{REGISTRY}/{repo}@sha256:{pin[0]}" for repo, pin in IMAGES.items()},
            "owner_records": [ISSUE + "7873118445", ISSUE + "7819456474"],
            "tag": TENANTS_URL + "/releases/tag/v8.2.0",
            "ci": f"{TENANTS_URL}/actions/runs/{CI_RUN}",
            "publication": f"{TENANTS_URL}/actions/runs/{RELEASE_RUN}/job/{PUBLISH_JOB}",
            "checks": {key: {"status": "unrun"} for key in ("release", "restore", *PACKAGES, *IMAGES)}}


def complete(checks):
    if set(checks) != {"release", "restore", *PACKAGES, *IMAGES} or any(
            row.get("status") != "pass" for row in checks.values()):
        return False
    for repo, (sha, *_) in IMAGES.items():
        row = checks[repo]
        if (row.get("child") != f"{REGISTRY}/{repo}@sha256:{sha}"
                or row.get("platform") != "linux/amd64" or not row.get("verified_layers")
                or row.get("labels") != expected_labels(repo)):
            return False
    return True


def main(stage):
    context = identity()
    root = Path(os.environ["RUNNER_TEMP"])
    path = root / "option-b1.json"
    report = initial(context) if stage == "init" else json.loads(path.read_bytes())
    require(all(report.get(k) == v for k, v in context.items()), "Receipt belongs to another run")
    checks = report["checks"]

    def save():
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
    if stage == "images":
        for repo in IMAGES:
            check(repo, image, repo)
        keys = IMAGES
    elif stage == "release":
        check("release", release)
        keys = ["release"]
    elif stage == "packages":
        with tempfile.TemporaryDirectory(dir=root) as directory:
            scratch = Path(directory)
            check("restore", restore, scratch)
            for name in PACKAGES:
                if name.startswith("Hexalith.Tenants.") and checks["restore"]["status"] != "pass":
                    continue
                check(name, lambda n: package(n, download(n, scratch)), name)
        keys = ["restore", *PACKAGES]
    elif stage == "finish":
        passed = complete(checks) and os.environ.get("PRIOR_STATUS") == "success"
        report["automated_result"] = "passed" if passed else "incomplete or failed"
        save()
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as summary:
            print("## Option B1 — clearance withheld pending independent review", file=summary)
            print(f"\n[Hosted attempt]({context['run_url']}) · {report['utc']} · {report['automated_result']}\n",
                  file=summary)
            for key, row in checks.items():
                print(f"- {key} — {row['status']}", file=summary)
        return passed
    else:
        raise ValueError("Invalid stage")
    return all(checks[key]["status"] == "pass" for key in keys)


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1]) else 1)
