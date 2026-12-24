"""Verify recovery archives and test the self-hosted registry server independently of Zot."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import time

NAME = "registry.hexalith.com/infrastructure/zot"
TAG = NAME + ":2.1.20-hexalith.2"
DIGEST = "sha256:be2be1bc574f9ce443c39890bdd5db6d07d01f3a01ac0db5eb3d0a981a3be8cf"
ARCHIVE = "078be025a439fed285a78af48fdb952e4b82abd32185f0cbd22da26cd0317314"
SOURCE = "ghcr.io/project-zot/zot-linux-amd64@sha256:95a837a0afacf5b7edc0c92493f04beee6891989b8d2fd50a00cf65a1e6d4fd5"
NS = "registry-distribution"
STOCK_ARCHIVE = "620486edea6e2080391ab51ce07f9623741051531527e7c17bef23ac5f2c4916"
PATCHED = NAME + "@" + DIGEST
RELEASE = b"3b5796d834e8661ea661a5fcc47add8d4405aebf"


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def kubectl(*args, body=None):
    return subprocess.check_output(["kubectl", "--namespace", NS, *args], input=body)


def cluster():
    namespace = json.loads(kubectl("get", "namespace", NS, "-o", "json"))
    require(namespace["metadata"]["uid"] == "4eed62db-7d25-4d17-98ab-bf4989a21537", "Wrong namespace")
    deploy = json.loads(kubectl("get", "deploy", "distribution-registry", "-o", "json"))
    spec = deploy["spec"]
    pod = spec["template"]["spec"]
    zot, = pod["containers"]
    require(spec["replicas"] == 1 and spec["strategy"]["type"] == "Recreate"
            and deploy["status"].get("readyReplicas") == 1
            and zot["image"] in (SOURCE, PATCHED) and zot["imagePullPolicy"] == "IfNotPresent"
            and pod["nodeSelector"] == {"kubernetes.io/hostname": "node1"}
            and zot["name"] == "zot" and not pod.get("imagePullSecrets"), "Re-review deployment drift")
    return deploy


def probe(deploy, image, *, pull=False):
    require(image in (SOURCE, PATCHED), "Unreviewed image")
    live = deploy["spec"]["template"]["spec"]
    # No production volumes, labels, service endpoints or registry credentials.
    return {"apiVersion": "v1", "kind": "Pod", "metadata": {"generateName": "zot-pull-check-"},
            "spec": {"restartPolicy": "Never", "activeDeadlineSeconds": 120,
                     "serviceAccountName": live["serviceAccountName"], "automountServiceAccountToken": False,
                     "securityContext": live["securityContext"], "nodeSelector": live["nodeSelector"],
                     "containers": [{"name": "check", "image": image,
                                     "imagePullPolicy": "IfNotPresent" if pull else "Never", "args": ["--version"],
                                     "securityContext": {"allowPrivilegeEscalation": False,
                                                         "capabilities": {"drop": ["ALL"]},
                                                         "readOnlyRootFilesystem": True,
                                                         "runAsNonRoot": True, "runAsUser": 65532}}]}}


def verify_archive(path, image):
    expected = {SOURCE: STOCK_ARCHIVE, PATCHED: ARCHIVE}[image]
    with path.open("rb") as stream:
        require(hashlib.file_digest(stream, "sha256").hexdigest() == expected, "Unexpected archive")
    source = "oci-archive:" + str(path.resolve())
    manifest = subprocess.check_output(["skopeo", "inspect", "--raw", source])
    require("sha256:" + hashlib.sha256(manifest).hexdigest() == image.split("@")[1],
            "Unexpected OCI manifest")


def version_check(image, *, pull=False):
    spec = probe(cluster(), image, pull=pull)
    name = kubectl("create", "-f", "-", "-o", "name", body=json.dumps(spec).encode()).decode().strip()
    try:
        for _ in range(60):
            pod = json.loads(kubectl("get", name, "-o", "json"))
            require(pod["spec"]["containers"][0]["imagePullPolicy"] == spec["spec"]["containers"][0]["imagePullPolicy"],
                    "Pull policy changed at admission")
            status = pod["status"]
            if status["phase"] == "Succeeded":
                require(pod["spec"]["nodeName"] == "node1" and
                        pod["spec"]["containers"][0]["image"] == image and
                        len(pod["spec"]["containers"]) == 1, "Unexpected node or image")
                output = kubectl("logs", name)
                require(RELEASE in output and (b"hexalith.a74b2264" in output) == (image == PATCHED),
                        "Zot build identity mismatch")
                print("Verified", image, "on", pod["spec"]["nodeName"], "with", spec["spec"]["containers"][0]["imagePullPolicy"])
                return
            for container in status.get("containerStatuses", []):
                reason = container["state"].get("waiting", {}).get("reason")
                require(reason in (None, "ContainerCreating", "PodInitializing"), "Startup stopped: " + str(reason))
            require(status["phase"] != "Failed", "Pod failed")
            time.sleep(1)
        raise SystemExit("Pod readiness timeout")
    finally:
        kubectl("delete", name, "--wait=true", "--timeout=60s")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", action="store_true", help="Select upstream rollback image")
    parser.add_argument("--archive", type=Path, help="Verify an archive without using Kubernetes")
    parser.add_argument("--pull", action="store_true", help="Allow the kubelet to fetch a missing image")
    args = parser.parse_args()
    image = SOURCE if args.stock else PATCHED
    if args.archive:
        verify_archive(args.archive, image)
        print("Verified archive for", image)
    else:
        version_check(image, pull=args.pull)


if __name__ == "__main__":
    main()
