"""Authenticate the retired archive to extract stock Zot and replay checks offline.

Use synthetic accounts and a minimal ACL with the documented grants. Pass
--fixture with a locally built binary carrying both reviewed patches to verify
the create-only guard without containers; omitting --fixture replays against
the retired binary and reproduces its identical-write race failure. This checks
the executable and ACL delta, not the production configuration or pod.
"""
import argparse
from copy import deepcopy
import hashlib
import io
import json
from pathlib import Path
import tarfile
import tempfile

import host
import qualify as q


def synthetic_acl():
    rules = {"policies": [
        {"users": [q.RELEASE, q.LEGACY], "actions": ["read", "create", "update"]},
        {"users": [q.READER], "actions": ["read"]},
    ]}
    access = {
        "adminPolicy": {"users": ["fixture-admin"], "actions": ["read", "create", "update", "delete"]},
        "repositories": {key: deepcopy(rules) for key in ("tenants", "tenants/**", "tenants-api", "tenants-api/**")},
    }
    acl = q.apply_acl({"http": {"accessControl": access}})["http"]["accessControl"]
    grants = [repo for repo, rule in acl["repositories"].items()
              for entry in rule["policies"] if q.BACKFILL in entry["users"]]
    q.check(grants == [q.API], "Dedicated grant outside exact API repository")
    return acl


def binaries(path, work):
    # Authenticate the whole archive before parsing it. Never unpack arbitrary
    # filesystem entries. The base and final layers carry the two executables.
    with path.open("rb") as stream:
        q.check(hashlib.file_digest(stream, "sha256").hexdigest() == host.RETIRED_ARCHIVE, "Unexpected archive")
        stream.seek(0)
        with tarfile.open(fileobj=stream) as archive:
            def blob(digest):
                data = archive.extractfile("blobs/" + digest.replace(":", "/")).read()
                q.check(q.digest(data) == digest, "OCI digest mismatch")
                return data

            descriptor, = json.load(archive.extractfile("index.json"))["manifests"]
            q.check(descriptor["digest"] == host.RETIRED, "Unexpected manifest")
            manifest = json.loads(blob(host.RETIRED))
            config = json.loads(blob(manifest["config"]["digest"]))
            patch = Path(__file__).with_name("zot-v2.1.20.patch").read_bytes()
            q.check(config["config"]["Labels"]["com.hexalith.zot.patch.sha256"]
                    == hashlib.sha256(patch).hexdigest(), "Source patch drift")
            paths = []
            for item in manifest["layers"]:
                with tarfile.open(fileobj=io.BytesIO(blob(item["digest"]))) as layer:
                    for member in layer:
                        if member.name == "usr/local/bin/zot-linux-amd64" and member.isfile():
                            target = work / f"zot-{len(paths)}"
                            target.write_bytes(layer.extractfile(member).read())
                            target.chmod(0o700)
                            paths.append(target)
            original, candidate = paths
            q.check(hashlib.sha256(candidate.read_bytes()).hexdigest() == q.CANDIDATE,
                    "Unexpected archived executable")
            print("Verified archive, source patch label and OCI blobs", host.RETIRED)
            return original, candidate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--fixture", type=Path, help="Local test binary built from both reviewed patches")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        original, archived = binaries(args.archive, Path(work))
        q.compare(original, args.fixture or archived, synthetic_acl())


if __name__ == "__main__":
    main()
