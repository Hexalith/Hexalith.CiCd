"""Run full-image checks with the reviewed configuration and disposable secrets.

Use a loopback-only network namespace shared by the test client, discovery
stub and candidate. Neither container can reach live services.
"""
from contextlib import contextmanager
import json
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import time

import qualify

CLIENT = "sha256:4766d8b510c428e595d74b9cc5bbb2fae8e26316fffb4adc89908d79aacd58a2"
ISSUER = "http://127.0.0.1:8080"


@contextmanager
def container(*args):
    cid = subprocess.check_output([
        "docker", "run", "--pull=never", "--detach", "--read-only",
        "--cap-drop=ALL", "--security-opt=no-new-privileges", *args,
    ], text=True).strip()
    try:
        yield cid
    finally:
        subprocess.run(["docker", "rm", "-f", "-v", cid], check=True, stdout=subprocess.DEVNULL)


def fixture(root, config):
    conf = root / "conf"
    conf.mkdir()
    config["http"]["auth"]["openid"]["providers"]["oidc"]["issuer"] = ISSUER
    (conf / "config.json").write_text(json.dumps(config))
    (conf / "htpasswd").mkdir()
    headers = qualify.credentials(conf / "htpasswd", config["http"]["accessControl"])
    (conf / "session").mkdir()
    (conf / "session/sessionKeys.json").write_text(json.dumps({
        "hashKey": secrets.token_hex(32), "encryptKey": secrets.token_hex(16)}))
    (conf / "oidc").mkdir()
    (conf / "oidc/credentials.json").write_text(json.dumps({
        "clientID": "fixture", "clientSecret": secrets.token_hex(24)}))
    discovery = root / "discovery/.well-known"
    discovery.mkdir(parents=True)
    (discovery / "openid-configuration").write_text(json.dumps({
        "issuer": ISSUER, "authorization_endpoint": ISSUER + "/auth",
        "token_endpoint": ISSUER + "/token", "jwks_uri": ISSUER + "/keys"}))
    return headers


def inside(mode):
    headers = json.load(sys.stdin)
    config = json.loads(Path("/fixture/config.json").read_text())
    for _ in range(100):
        try:
            with qualify.socket.create_connection((qualify.LOCAL, 5000), timeout=1):
                break
        except OSError:
            time.sleep(.2)
    else:
        raise RuntimeError("Image failed startup")
    if mode == "sequential":
        qualify.exercise(5000, headers, config["http"]["accessControl"], stock=False)
    else:
        qualify.race(5000, headers, config["http"]["accessControl"], stock=False, mode=mode)


def verify(image):
    config = qualify.policy(json.load(sys.stdin))
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        headers = fixture(root, config)
        with container("--network=none", "-v", f"{root}/discovery:/discovery:ro",
                       "-v", f"{root}/conf/config.json:/fixture/config.json:ro",
                       "-v", f"{Path(__file__).resolve().parent}:/test:ro",
                       CLIENT, "python", "-m", "http.server", "8080", "--bind", "127.0.0.1",
                       "--directory", "/discovery") as client:
            for mode in ("sequential", "backfill", "mixed", "identical"):
                with container("--network=container:" + client, "--cpus=2", "--memory=4g",
                               "--tmpfs=/tmp", "--tmpfs=/var/lib/zot/distribution",
                               "-v", f"{root}/conf:/etc/zot:ro", image):
                    subprocess.run(["docker", "exec", "-i", client, "python", "-B",
                                    "/test/qualify_image.py", "--inside", mode],
                                   input=json.dumps(headers), text=True, timeout=180, check=True)


if __name__ == "__main__":
    if sys.argv[1] == "--inside":
        inside(sys.argv[2])
    else:
        verify(sys.argv[1])
