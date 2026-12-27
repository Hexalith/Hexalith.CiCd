"""Read-only artifact checks for the December 27 Tenants and Gateway decision."""
from datetime import UTC, datetime
import json
import os
from pathlib import Path
import sys
import tempfile
import urllib.request

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify_option_b1 as shared
from verify_option_b1 import require

TENANTS = "af1710e947f07d5ce9246f918215cc526302d271"
GATEWAY = "9a7bdde3d0a35aca1f08101754628cdf54eaeacf"
SDK = "11.0.101"
PACKAGES = {
    "Hexalith.Tenants.Contracts": ("8.3.0", TENANTS, ("Contracts",),
                                   "8a62d33af4da1462619fcbbebe77d66335c697cae28e0d791ca3710f3e4eed2e"),
    "Hexalith.Tenants.Server": ("8.3.0", TENANTS, shared.SERVER_DEPS,
                                "dde3ec8f821dc4e0edd4eb2e3f6f3d6c3e2f421c2294749cb0bf168fb8bb1592"),
}
RELEASES = {
    "Tenants": dict(version="8.3.0", revision=TENANTS, ci=52153999707, release=52159776151,
                    publish=161293150669, artifact=17996026881,
                    digest="sha256:aac4641ff2251e45c2348a5ac6663b21e328683f64e5c0a5647506974e946b24"),
    "EventStore": dict(version="8.1.0", revision=GATEWAY, ci=52120616177, release=52123890191,
                       publish=161181959744, artifact=17981629945,
                       digest="sha256:206cf261c5133ef49d4a5c0647fb14489073e407a227ed252f2d811e281cf56b"),
}
# From the digest-verified release ZIPs above. Each tar's index.json points
# to the published index, whose unique linux/amd64 descriptor pins the child.
IMAGES = {
    "tenants": dict(module="Tenants", archive="containers/container-10.tar",
                    index="sha256:c1c5e7f857231fcf3c0ac6c4cb0797c6cd892ffc9e61949d9db64cd5372ad5b1",
                    child="sha256:294752c8b160f7e29bdb7a3fd87a91f8611e3791faf9cedd817d201693679e47",
                    host="Hexalith.Tenants.dll"),
    "tenants-api": dict(module="Tenants", archive="containers/container-2.tar",
                        index="sha256:ea8159b6f469b7ea3bb7b365ec41494b24e80fbfb2c59c7171df13c889d9b308",
                        child="sha256:0898e35c7fdc06726a4b2f3ff267a22f164187e185399a245ef718bafaf6a64a",
                        host="Hexalith.Tenants.Api.dll"),
    "eventstore": dict(module="EventStore", archive="containers/container-28.tar",
                       index="sha256:e00d0e1739f0fea38aefc220e6e8c8a49dd302c5a49a19d60278fe4c45bfd3a7",
                       child="sha256:d69fba1a87b93610f80a1276d9203f5b999512a9a17983913d95f67e5ac9807f",
                       host="Hexalith.EventStore.dll"),
}
CHECKS = (*RELEASES, "restore", *PACKAGES, *IMAGES)


def source(module):
    return "https://github.com/Hexalith/Hexalith." + module


def github(module, path):
    with urllib.request.urlopen(f"https://api.github.com/repos/Hexalith/Hexalith.{module}/{path}",
                                timeout=30) as response:
        return json.load(response)


def verify_declarations(body, pin, containers):
    """Compare the immutable release's own declarations with the audited pins."""
    expected = {
        "hexalith-release": pin["revision"],
        "hexalith-release-run": str(pin["release"]),
        "hexalith-release-artifact": f"{pin['artifact']} {pin['digest']}",
        "hexalith-release-containers": ",".join(sorted(containers)),
    }
    require(isinstance(body, str), "Missing release declarations")
    seen = set()
    for line in body.splitlines():
        key, separator, value = line.partition(":")
        # Count case and whitespace aliases as conflicts, never as valid markers.
        if separator and key.strip().lower() in expected:
            require(key in expected and key not in seen and value == " " + expected[key],
                    "Conflicting release declarations")
            seen.add(key)
    require(seen == expected.keys(), "Missing release declarations")


def release(module):
    pin = RELEASES[module]
    sha, tag = pin["revision"], "v" + pin["version"]
    ref = github(module, f"git/ref/tags/{tag}")
    require(ref["ref"] == "refs/tags/" + tag and ref["object"]["type"] == "commit"
            and ref["object"]["sha"] == sha, "Wrong release tag")
    published = github(module, "releases/tags/" + tag)
    require(published["tag_name"] == tag and published["target_commitish"] == sha
            and published["immutable"] is True and published["draft"] is False
            and published["prerelease"] is False and published["published_at"], "Wrong immutable release")
    record = release_record(module)
    verify_declarations(published.get("body"), pin, record["containers"])
    for kind, event in (("ci", "push"), ("release", "workflow_dispatch")):
        run = github(module, f"actions/runs/{pin[kind]}")
        require(run["id"] == pin[kind] and run["head_sha"] == sha and run["event"] == event
                and run["path"] == f".github/workflows/{kind}.yml"
                and run["status"] == "completed" and run["conclusion"] == "success", f"Wrong {kind} run")
    job = github(module, f"actions/jobs/{pin['publish']}")
    require(job["id"] == pin["publish"] and job["run_id"] == pin["release"] and job["head_sha"] == sha
            and job["name"] == "publish" and job["status"] == "completed"
            and job["conclusion"] == "success", "Wrong publish job")
    payload = github(module, f"actions/artifacts/{pin['artifact']}")
    require(payload["id"] == pin["artifact"] and payload["name"] == "release"
            and payload["workflow_run"]["id"] == pin["release"] and payload["workflow_run"]["head_sha"] == sha
            and payload["digest"] == pin["digest"] and payload["expired"] is False, "Wrong release payload")
    return record


def release_record(module):
    pin = RELEASES[module]
    sha, tag = pin["revision"], "v" + pin["version"]
    url = source(module)
    run_url = f"{url}/actions/runs/{pin['release']}"
    return {"revision": sha, "tag": f"{url}/releases/tag/{tag}", "ci": f"{url}/actions/runs/{pin['ci']}",
            "publication": f"{run_url}/job/{pin['publish']}", "payload": f"{run_url}/artifacts/{pin['artifact']}",
            "digest": pin["digest"], "containers": {k: v["archive"] for k, v in IMAGES.items() if v["module"] == module}}


def labels(repo):
    module = IMAGES[repo]["module"]
    pin = RELEASES[module]
    return {"source": source(module), "version": pin["version"], "revision": pin["revision"]}


def image(repo):
    pin = IMAGES[repo]
    version = labels(repo)["version"]
    require(os.environ.get("REGISTRY_PULL_USERNAME") == "hexalith-registry-pull", "Missing approved reader")
    index = shared.fetch_oci(repo, pin["index"], "index", tag=version)
    require(index["schemaVersion"] == 2 and index["mediaType"] == shared.INDEX_TYPE, "Expected OCI index")
    matches = [item for item in index["manifests"] if item.get("platform", {}).get("os") == "linux"
               and item["platform"].get("architecture") == "amd64"]
    require(len(matches) == 1, "Expected one linux/amd64 manifest")
    child = matches[0]
    require(child["digest"] == pin["child"] and child["mediaType"] in shared.MANIFEST_TYPES
            and type(child["size"]) is int and child["size"] > 0, "Wrong child descriptor")
    entrypoint = ["dotnet", "/app/" + pin["host"]]
    result = shared.verify_child(repo, child["digest"], labels(repo), size=child["size"], entrypoint=entrypoint)
    return {**result, "tag": f"{shared.REGISTRY}/{repo}:{version}", "index_digest": pin["index"],
            "child_digest": child["digest"], "entrypoint": entrypoint}


def package(name, root):
    version = PACKAGES[name][0]
    path = root / "packages" / name.lower() / version / f"{name.lower()}.{version}.nupkg"
    return shared.package(name, path.read_bytes(), packages=PACKAGES, eventstore="8.1.0")


def restore_record():
    resolved = shared.dependencies(shared.SERVER_DEPS, "8.1.0")
    return {"target": "net11.0", "feed": shared.FEED, "resolved": sorted(f"{k}/{v}" for k, v in resolved.items())}


def complete(checks):
    if set(checks) != set(CHECKS) or any(row.get("status") != "pass" for row in checks.values()):
        return False
    expected = {"restore": restore_record(), **{module: release_record(module) for module in RELEASES}}
    for name, (version, revision, deps, sha) in PACKAGES.items():
        expected[name] = dict(version=version, commit=revision, sha256=sha, hash_pinned=True,
                              direct=shared.dependencies(deps, "8.1.0"))
    for key, fields in expected.items():
        if any(checks[key].get(k) != v for k, v in fields.items()):
            return False
    for repo, pin in IMAGES.items():
        row = checks[repo]
        if (row.get("index_digest") != pin["index"] or row.get("child_digest") != pin["child"]
                or row.get("tag") != f"{shared.REGISTRY}/{repo}:{labels(repo)['version']}"
                or row.get("child") != f"{shared.REGISTRY}/{repo}@{pin['child']}"
                or row.get("platform") != "linux/amd64" or row.get("labels") != labels(repo)
                or row.get("entrypoint") != ["dotnet", "/app/" + pin["host"]] or not row.get("verified_layers")):
            return False
    return checks["tenants"]["child_digest"] != checks["tenants-api"]["child_digest"]


def main(stage):
    context = shared.identity()
    require(os.environ.get("PULL_ACCESS_CONFIRMED") == "true", "Registry Operations confirmation required")
    root = Path(os.environ["RUNNER_TEMP"])
    path = root / "tenants-gateway.json"
    if stage == "init":
        report = {**context, "runner": "github-hosted ubuntu-24.04 x64", "sdk": SDK,
                  "pull_only_confirmation": "attested at dispatch", "clearance": "withheld",
                  "reviewer": "pending independent review", "checks": {k: {"status": "unrun"} for k in CHECKS}}
    else:
        report = json.loads(path.read_bytes())
        require(all(report.get(k) == v for k, v in context.items()) and report["clearance"] == "withheld",
                "Wrong receipt or attempt")
    checks = report["checks"]

    def save():
        report["utc"] = datetime.now(UTC).isoformat()
        temp = path.with_suffix(".tmp")
        temp.write_text(json.dumps(report, indent=2) + "\n")
        temp.replace(path)

    def check(key, operation, *args):
        row = shared.attempt(operation, *args)
        checks[key] = {**row, "utc": datetime.now(UTC).isoformat()}
        save()
        print(key, row["status"], row.get("reason", ""))

    if stage == "init":
        save()
        return True
    if stage == "release":
        keys = RELEASES
        for module in keys:
            check(module, release, module)
    elif stage == "packages":
        keys = ("restore", *PACKAGES)
        with tempfile.TemporaryDirectory(dir=root) as directory:
            scratch = Path(directory)
            check("restore", lambda: shared.restore(scratch, sdk=SDK, tenants="8.3.0", eventstore="8.1.0"))
            if checks["restore"]["status"] == "pass":
                for name in PACKAGES:
                    check(name, package, name, scratch)
    elif stage == "images":
        keys = IMAGES
        for repo in keys:
            check(repo, image, repo)
    elif stage == "finish":
        passed = complete(checks) and os.environ.get("PRIOR_STATUS") == "success"
        report["automated_result"] = "passed" if passed else "incomplete or failed"
        save()
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as summary:
            print("## Tenants and Gateway — clearance withheld pending independent review", file=summary)
            print(f"[Hosted attempt]({context['run_url']}) · {report['utc']} · {report['automated_result']}", file=summary)
            for key in CHECKS:
                print(f"- {key} — {checks[key]['status']}", file=summary)
        return passed
    else:
        raise ValueError("Invalid stage")
    return all(checks[key]["status"] == "pass" for key in keys)


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1]) else 1)
