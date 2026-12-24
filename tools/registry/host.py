"""Private GHCR handoff. Disabled pending qualification of the create-only guard."""
import argparse
from contextlib import contextmanager
import hashlib
from http.client import HTTPSConnection
import json
import os
from pathlib import Path
import subprocess
import tempfile

NAME = "ghcr.io/hexalith/zot"
TAG = NAME + ":2.1.20-hexalith.2"
RETIRED = "sha256:6c4cdce3cc11f4ba126fd7fbecbe866623c351fcdf7ff9853f56d3a9410d358b"
DIGEST = RETIRED
RETIRED_ARCHIVE = "f7d2973a66e8a9b1be3e022446edbca99a3ae2858d8aef8843d4855446ce40f4"
ARCHIVE = RETIRED_ARCHIVE
SOURCE = "ghcr.io/project-zot/zot-linux-amd64@sha256:95a837a0afacf5b7edc0c92493f04beee6891989b8d2fd50a00cf65a1e6d4fd5"
NS = "registry-distribution"
PULL = "zot-ghcr-pull"
PUBLISHER = "jpiquot"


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
            and deploy["status"].get("readyReplicas") == 1 and zot["image"] == SOURCE
            and zot["name"] == "zot" and not pod.get("imagePullSecrets"), "Re-review deployment drift")
    return deploy


def probe(deploy):
    live = deploy["spec"]["template"]["spec"]
    # No production volumes, labels, service endpoints or registry credentials.
    return {"apiVersion": "v1", "kind": "Pod", "metadata": {"generateName": "zot-pull-check-"},
            "spec": {"restartPolicy": "Never", "activeDeadlineSeconds": 120,
                     "serviceAccountName": live["serviceAccountName"], "automountServiceAccountToken": False,
                     "securityContext": live["securityContext"], "nodeSelector": live["nodeSelector"],
                     "imagePullSecrets": [{"name": PULL}],
                     "containers": [{"name": "check", "image": NAME + "@" + DIGEST,
                                     "imagePullPolicy": "Always", "args": ["--version"],
                                     "securityContext": {"allowPrivilegeEscalation": False,
                                                         "capabilities": {"drop": ["ALL"]},
                                                         "readOnlyRootFilesystem": True,
                                                         "runAsNonRoot": True, "runAsUser": 65532}}]}}


def verify_archive(path):
    with path.open("rb") as stream:
        require(hashlib.file_digest(stream, "sha256").hexdigest() == ARCHIVE, "Unexpected archive")
    source = "oci-archive:" + str(path.resolve())
    manifest = subprocess.check_output(["skopeo", "inspect", "--raw", source])
    require("sha256:" + hashlib.sha256(manifest).hexdigest() == DIGEST, "Unexpected OCI manifest")
    return source


def package_missing():
    # A failed GET is never sufficient evidence of absence.
    pages = subprocess.check_output(["gh", "api", "--paginate",
                                     "orgs/Hexalith/packages?package_type=container&per_page=100",
                                     "--jq", ".[].name"], text=True)
    return "zot" not in pages.splitlines()


def check_private():
    data = json.loads(subprocess.check_output(["gh", "api", "orgs/Hexalith/packages/container/zot"]))
    require(data["visibility"] == "private" and data["name"] == "zot", "Private package required")


@contextmanager
def login(username, reader):
    # Skopeo owns the password prompt. Only the dedicated reader may enter Kubernetes.
    require(os.isatty(0) and os.isatty(1), "Use a local interactive terminal")
    tmpdir = os.environ.get("TMPDIR", "")
    require(bool(tmpdir) and Path(tmpdir).is_dir(), "Run with run-with-temp (TMPDIR required)")
    with tempfile.TemporaryDirectory(dir=tmpdir) as temp:
        file = Path(temp, "config.json")
        file.write_text('{"auths":{}}')
        env = {"HOME": temp, "XDG_RUNTIME_DIR": temp, "PATH": os.environ["PATH"]}
        subprocess.run(["skopeo", "login", "--compat-auth-file", file, "--username", username, "ghcr.io"],
                       env=env, check=True)
        doc = json.loads(file.read_bytes())
        require(set(doc) == {"auths"} and set(doc["auths"]) == {"ghcr.io"}, "Unexpected login format")
        # Confirm actual identity and scopes against GitHub without printing the credential.
        conn = HTTPSConnection("api.github.com", timeout=20)
        try:
            conn.request("GET", "/user", headers={"User-Agent": "Hexalith-Zot-qualification",
                         "Authorization": "Basic " + doc["auths"]["ghcr.io"]["auth"]})
            response = conn.getresponse()
            require(response.status == 200 and json.load(response)["login"].lower() == username.lower(),
                    "GitHub identity mismatch")
            scopes = {v.strip() for v in (response.getheader("X-OAuth-Scopes") or "").split(",") if v.strip()}
            if reader:
                require(scopes == {"read:packages"} and username.lower() != PUBLISHER,
                        "A separate read:packages-only account is required")
            else:
                require(username == PUBLISHER and "write:packages" in scopes
                        and scopes <= {"write:packages", "read:packages"}, "Use a package-only publisher")
        finally:
            conn.close()
        yield file, env


def verify_remote(file, env):
    manifest = subprocess.check_output(["skopeo", "inspect", "--authfile", file, "--raw", "docker://" + TAG],
                                       env=env)
    require("sha256:" + hashlib.sha256(manifest).hexdigest() == DIGEST, "Unexpected remote digest")


def publish(source):
    require(package_missing(), "Package already listed. Stop and verify its owner and tags.")
    with login(PUBLISHER, False) as (file, env):
        require(package_missing(), "Package appeared during login")
        subprocess.run(["skopeo", "copy", "--preserve-digests", "--dest-authfile", file,
                        source, "docker://" + TAG], env=env, check=True)
        check_private()
        verify_remote(file, env)
    print("Private GHCR upload verified", DIGEST)


def check_reader(username):
    require(username.lower() != PUBLISHER, "Use a dedicated package reader")
    members = subprocess.check_output(["gh", "api", "--paginate",
                                       "orgs/Hexalith/members?role=member&per_page=100",
                                       "--jq", ".[].login"], text=True)
    require(username.lower() in members.lower().splitlines(),
            "Reader must be a verified non-admin Hexalith member")


def verify_node(deploy, name):
    labels = deploy["spec"]["selector"]["matchLabels"]
    selector = ",".join(f"{key}={value}" for key, value in labels.items())
    require(selector, "Missing registry selector")
    pods = json.loads(kubectl("get", "pods", "-l", selector, "-o", "json"))["items"]
    require(len(pods) == 1 and not pods[0]["metadata"].get("deletionTimestamp")
            and any(c["type"] == "Ready" and c["status"] == "True"
                    for c in pods[0]["status"].get("conditions", [])), "Require one ready registry pod")
    node = pods[0]["spec"]["nodeName"]
    require(node and json.loads(kubectl("get", name, "-o", "json"))["spec"]["nodeName"] == node,
            "Probe ran on the wrong node")


def install_reader(username):
    check_reader(username)
    check_private()
    with login(username, True) as (file, env):
        verify_remote(file, env)
        deploy = cluster()
        kubectl("create", "secret", "generic", PULL, "--type=kubernetes.io/dockerconfigjson",
                "--from-file=.dockerconfigjson=" + str(file))
    # Create only. Never overwrite or remove an existing Secret.
    name = kubectl("create", "-f", "-", "-o", "name", body=json.dumps(probe(deploy)).encode()).decode().strip()
    try:
        kubectl("wait", "--for=jsonpath={.status.phase}=Succeeded", "--timeout=130s", name)
        require(b"3b5796d834e8661ea661a5fcc47add8d4405aebf-hexalith.a74b2264" in kubectl("logs", name),
                "Zot build identity mismatch")
        verify_node(deploy, name)
    finally:
        kubectl("delete", name, "--wait=true", "--timeout=60s")
    print("Node pull verified. Registry Deployment and ACL unchanged.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--publish", type=Path, metavar="ARCHIVE")
    mode.add_argument("--reader", metavar="MACHINE_LOGIN")
    mode.add_argument("--check", type=Path, metavar="ARCHIVE")
    args = parser.parse_args()
    require(DIGEST != RETIRED and ARCHIVE != RETIRED_ARCHIVE,
            "Zot image retired. Qualify and review new archive and manifest pins first.")
    require("GH_TOKEN" not in os.environ and "GITHUB_TOKEN" not in os.environ
            and os.environ.get("GH_CONFIG_DIR") == str(Path.home() / ".config/gh"),
            "Use the authorized command-local maintainer profile")
    require(subprocess.check_output(["gh", "api", "user", "--jq", ".login"], text=True).strip() == PUBLISHER,
            "Unexpected maintainer")
    deploy = cluster()
    if args.publish:
        publish(verify_archive(args.publish))
    elif args.reader:
        install_reader(args.reader)
    else:
        require(args.check, "Select --check, --publish or --reader")
        verify_archive(args.check)
        kubectl("create", "--dry-run=server", "-f", "-", body=json.dumps(probe(deploy)).encode())
        print("Verified archive and pull-pod admission. Package listed:", not package_missing())


if __name__ == "__main__":
    main()
