"""Qualify the reviewed ACL and two local Zot executables with synthetic OCI indexes.

Read a ConfigMap on stdin. Never contact a registry outside the local fixture.
Requires bcrypt and jsonpatch. See docs/tenants-api-backfill.md.
"""
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import hashlib
from http.client import HTTPConnection
import json
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import tempfile
from threading import Barrier
import time


BASE = "8830803f4ce7a06e2b4b43254c44b8f5f63b3c1b28c974fa9fa186cdbfcd128a"
TARGET = "8609da63015b37b419298d5613a45235f6c463efa93250b5be502833bceefdb8"
PATCH = "ae2530788aae9776e19fb20d09c7fc33e41496e8791c63f66b4220ca53f05443"
STOCK = "254297386ba43dec1368cc24ea28208afc64063ed5a279700d6e41726563e4b8"
CANDIDATE = "c7cd988a0ca8774a17038181647c5701a1f7ef8a53a200bac0ef544c3fc202bf"
API = "tenants-api"
TAG = "8.2.0"
RELEASE = "hexalith-tenants-publish"
BACKFILL = "hexalith-tenants-api-backfill"
READER = "hexalith-registry-pull"
LEGACY = "hexalith-legacy-publish"
MEDIA = "application/vnd.oci.image.index.v1+json"
LOCAL = "127.0.0.1"


def check(ok, message):
    if not ok:
        raise RuntimeError(message)


def apply_acl(source):
    import jsonpatch

    patch = Path(__file__).with_name("tenants-api.json").read_bytes()
    check(hashlib.sha256(patch).hexdigest() == PATCH, "Unreviewed ACL patch")
    return jsonpatch.apply_patch(source, json.loads(patch))


def policy(cm):
    raw = cm["data"]["config.json"]
    check(hashlib.sha256(raw.encode()).hexdigest() == BASE, "Config drift, re-review required")
    source = json.loads(raw)
    target = apply_acl(source)
    before = source["http"]["accessControl"]
    acl = target["http"]["accessControl"]
    repos = acl["repositories"]
    check(BACKFILL not in raw and READER not in acl["adminPolicy"]["users"], "Unexpected role")
    check(all(p["actions"] == ["read"] for r in repos.values()
              for p in r["policies"] if READER in p["users"]), "Pull account broadened")
    # Reverse only the intended changes, then compare the entire configuration.
    restored = json.loads(json.dumps(target))
    rules = restored["http"]["accessControl"]["repositories"]
    rules[API + "/**"] = rules.pop(API + "/*/**")
    added = rules[API]["policies"].pop()
    check(restored == source and before["repositories"][API] == rules[API + "/**"]
          and added["users"] == [BACKFILL] and added["actions"] == ["read", "create"],
          "Unexpected policy change")
    encoded = json.dumps(target, sort_keys=True, separators=(",", ":")).encode()
    check(hashlib.sha256(encoded).hexdigest() == TARGET, "Unexpected candidate configuration")
    print("Candidate config SHA256 (compact sorted JSON)", TARGET)
    return target


def credentials(root, acl):
    import bcrypt

    auth = root / "htpasswd"
    headers = {}
    with auth.open("w") as stream:
        for user in (BACKFILL, RELEASE, LEGACY, READER, acl["adminPolicy"]["users"][0]):
            password = secrets.token_hex(24)
            hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds=4))
            print(user + ":" + hashed.decode(), file=stream)
            basic = base64.b64encode(f"{user}:{password}".encode()).decode()
            headers[user] = {"Authorization": "Basic " + basic, "Content-Type": MEDIA, "Accept": MEDIA}
    return headers


@contextmanager
def registry(binary, acl):
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        headers = credentials(root, acl)
        auth = root / "htpasswd"
        with socket.socket() as sock:
            sock.bind((LOCAL, 0))
            port = sock.getsockname()[1]
        config = root / "config.json"
        config.write_text(json.dumps({
            "storage": {"rootDirectory": str(root / "storage"), "gc": False},
            "http": {"address": LOCAL, "port": str(port), "accessControl": acl,
                     "auth": {"htpasswd": {"path": str(auth)}, "failDelay": 0}},
            "extensions": {"search": {"enable": True}, "metrics": {"enable": True}},
            "log": {"level": "error"},
        }))
        with subprocess.Popen([Path(binary).resolve(), "serve", config], cwd=root,
                              env={"HOME": work, "TMPDIR": work}, stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL) as process:
            try:
                for _ in range(150):
                    check(process.poll() is None, "Local Zot exited")
                    with socket.socket() as probe:
                        if probe.connect_ex((LOCAL, port)) == 0:
                            break
                    time.sleep(.1)
                else:
                    raise RuntimeError("Local Zot startup timeout")
                yield port, headers
            finally:
                process.terminate()
                try:
                    process.wait(10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()


def index(label):
    return json.dumps({"schemaVersion": 2, "mediaType": MEDIA, "manifests": [],
                       "annotations": {"fixture": label}}).encode()


def digest(body):
    return "sha256:" + hashlib.sha256(body).hexdigest()


def exercise(port, headers, acl, *, stock):
    def request(user, method, repo, ref, body=None, expected=None, *, resource="manifests"):
        conn = HTTPConnection(LOCAL, port, timeout=15)
        try:
            conn.request(method, f"/v2/{repo}/{resource}/{ref}", body, headers[user])
            response = conn.getresponse()
            result = response.status, response.read()
            if expected is not None:
                check(response.status == expected, f"{method} {repo} {ref}: {response.status}, expected {expected}")
            return result
        finally:
            conn.close()

    child, b = index("child"), index("b")
    # A synthetic index of indexes exercises digest-only graph writes without
    # building an application image.
    parent = json.loads(index("a"))
    parent["manifests"].append({"mediaType": MEDIA, "digest": digest(child), "size": len(child)})
    a = json.dumps(parent).encode()
    for repo in ("tenants", "tenants-api/child", "tenants-api/child/grandchild", "unrelated"):
        request(BACKFILL, "PUT", repo, TAG, b, 403)
        request(BACKFILL, "PUT", repo, digest(b), b, 403)
        request(BACKFILL, "POST", repo, "uploads/", expected=403, resource="blobs")
    request(BACKFILL, "PUT", API, "8.2.1", b, 403)
    for tags in ("8.2.1", TAG + "&tag=8.2.1", "8.2.1&tag=" + TAG):
        request(BACKFILL, "PUT", API, digest(b) + "?tag=" + tags, b, 403)
    request(BACKFILL, "POST", API, "uploads/", expected=202, resource="blobs")
    request(READER, "PUT", API, TAG, a, 403)
    request(RELEASE, "PUT", "tenants", TAG, child, 201)
    request(RELEASE, "PUT", API + "/child", TAG, child, 201)
    request(RELEASE, "PUT", API + "/child/grandchild", TAG, child, 201)
    request(BACKFILL, "PUT", API, digest(child), child, 201)
    request(BACKFILL, "PUT", API, digest(a), a, 201)
    request(BACKFILL, "PUT", API, TAG, a, 201)
    for body in (a, b):
        request(BACKFILL, "PUT", API, TAG, body, 403)
        request(BACKFILL, "PUT", API, digest(body) + "?tag=" + TAG, body, 403)
    for ref in (TAG, digest(a)):
        request(BACKFILL, "DELETE", API, ref, expected=403)
    for user in (BACKFILL, READER):
        check(request(user, "GET", API, TAG, expected=200)[1] == a, "Read mismatch")
    if not stock:
        admin = acl["adminPolicy"]["users"][0]
        for user in (RELEASE, LEGACY, admin):
            request(user, "PUT", API, TAG, b, 409)
        request(RELEASE, "PUT", API, digest(b) + "?tag=other&tag=" + TAG, b, 409)
        request(RELEASE, "PUT", API, digest(b), b, 201)
        request(admin, "DELETE", API, digest(b), expected=202)
        request(READER, "GET", API, "other", expected=404)
        for ref in (TAG, digest(a)):
            request(admin, "DELETE", API, ref, expected=409)
        for _ in range(2):
            request(RELEASE, "PUT", API, "8.2.4", b, 201)
        request(RELEASE, "PUT", API, "8.2.4", a, 409)
        check(request(READER, "GET", API, "8.2.4", expected=200)[1] == b, "New release changed")
        check(request(READER, "GET", API, TAG, expected=200)[1] == a, "Lost protected tag")
        for repo in ("tenants", API + "/child", API + "/child/grandchild"):
            check(request(READER, "GET", repo, TAG, expected=200)[1] == child, "Sibling changed")
        check(request(READER, "GET", API, digest(child), expected=200)[1] == child, "Child changed")
    print("Scope, pull and sequential checks passed", "stock" if stock else "candidate")


def race(port, headers, acl, *, stock, mode):
    barrier = Barrier(8)
    writers = (BACKFILL, RELEASE, LEGACY, acl["adminPolicy"]["users"][0])

    def put(i):
        body = index("same" if mode == "identical" else str(i))
        conn = HTTPConnection(LOCAL, port, timeout=15)
        try:
            # Stream synthetic indexes together, with all requests in flight
            # before any one upload can finish.
            def chunks():
                yield body[:1]
                barrier.wait(timeout=10)
                time.sleep(.2)
                yield body[1:]

            user = writers[i % len(writers)] if mode == "mixed" else BACKFILL
            ref = digest(body) + "?tag=" + TAG if mode != "backfill" and i >= 4 else TAG
            conn.request("PUT", f"/v2/{API}/manifests/{ref}", chunks(),
                         {**headers[user], "Content-Length": str(len(body))})
            response = conn.getresponse()
            response.read()
            return response.status, body
        finally:
            conn.close()

    with ThreadPoolExecutor(max_workers=8) as pool:
        outcomes = list(pool.map(put, range(8)))
    winners = [body for code, body in outcomes if code == 201]
    print(mode, "stock" if stock else "candidate", "concurrent HTTP statuses",
          sorted(code for code, _ in outcomes))
    if stock:
        check(len(winners) > 1, "Stock control did not reproduce overlapping writes")
    else:
        check(len(winners) == 1 and all(code in (201, 409) for code, _ in outcomes),
              "Concurrent publication did not fail closed")
        conn = HTTPConnection(LOCAL, port, timeout=15)
        try:
            conn.request("GET", f"/v2/{API}/manifests/{TAG}", headers=headers[READER])
            response = conn.getresponse()
            check(response.status == 200 and response.read() == winners[0], "Winning bytes changed")
            print("Reader verified winner", digest(winners[0]))
        finally:
            conn.close()


def compare(original, candidate, access):
    check(hashlib.sha256(original.read_bytes()).hexdigest() == STOCK, "Unexpected stock binary")
    check(hashlib.sha256(candidate.read_bytes()).hexdigest() == CANDIDATE, "Unexpected patched executable")
    print("Testing executable SHA256", hashlib.sha256(candidate.read_bytes()).hexdigest())
    for executable, is_stock in ((original, True), (candidate, False)):
        with registry(executable, access) as client:
            exercise(*client, access, stock=is_stock)
        for mode in ("backfill", "mixed", "identical"):
            with registry(executable, access) as client:
                race(*client, access, stock=is_stock, mode=mode)


if __name__ == "__main__":
    original, candidate = map(Path, sys.argv[1:])
    compare(original, candidate, policy(json.load(sys.stdin))["http"]["accessControl"])
