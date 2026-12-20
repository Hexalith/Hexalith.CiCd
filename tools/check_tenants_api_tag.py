"""Read the frozen Tenants API tag without build or publication capabilities."""
import base64
from datetime import UTC, datetime
import hashlib
import http.client
import json
import os
import sys

REGISTRY = "registry.hexalith.com"
REPOSITORY = "tenants-api"
TAG = "8.2.0"
READER = "hexalith-registry-pull"
ACCEPT = ", ".join(("application/vnd.oci.image.index.v1+json",
                    "application/vnd.oci.image.manifest.v1+json",
                    "application/vnd.docker.distribution.manifest.list.v2+json",
                    "application/vnd.docker.distribution.manifest.v2+json"))
LIMIT = 8 * 1024 * 1024


class Inconclusive(Exception):
    """Only fixed messages and numeric status codes may reach the job log."""


def read(path, authorization, *, manifest=False):
    headers = {"Authorization": authorization, "Cache-Control": "no-cache",
               "Accept": ACCEPT if manifest else "application/json"}
    connection = http.client.HTTPSConnection(REGISTRY, timeout=30)
    try:
        connection.request("GET", f"/v2/{REPOSITORY}/{path}", headers=headers)
        with connection.getresponse() as response:
            if response.status != 200 and not (manifest and response.status == 404):
                raise Inconclusive(f"Registry HTTP {response.status}")
            data = response.read(LIMIT + 1)
            if len(data) > LIMIT or response.getheader("Link"):
                raise Inconclusive("Oversized or paginated registry response")
            return response.status, data, response.getheader("Docker-Content-Digest")
    finally:
        connection.close()


def lookup():
    user = os.environ.get("REGISTRY_PULL_USERNAME")
    password = os.environ.get("REGISTRY_PULL_PASSWORD")
    if user != READER or not password:
        raise Inconclusive("Approved pull binding unavailable")
    authorization = "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode("ascii")
    _, body, _ = read("tags/list", authorization)
    listing = json.loads(body)
    if not isinstance(listing, dict) or listing.get("name") != REPOSITORY or "tags" not in listing:
        raise Inconclusive("Unexpected tag listing")
    tags = listing["tags"] if listing["tags"] is not None else []
    if not isinstance(tags, list) or not all(isinstance(tag, str) for tag in tags):
        raise Inconclusive("Invalid tags")
    status, body, header = read(f"manifests/{TAG}", authorization, manifest=True)
    if status == 404:
        error = json.loads(body)
        errors = error.get("errors") if isinstance(error, dict) else None
        if (TAG in tags or not isinstance(errors, list) or len(errors) != 1
                or not isinstance(errors[0], dict) or errors[0].get("code") != "MANIFEST_UNKNOWN"):
            raise Inconclusive("Conflicting listing or unconfirmed absence")
        return "Absent (tag list and HTTP 404 MANIFEST_UNKNOWN)"
    digest = "sha256:" + hashlib.sha256(body).hexdigest()
    document = json.loads(body)
    if TAG not in tags or header != digest or not isinstance(document, dict) or document.get("schemaVersion") != 2:
        raise Inconclusive("Conflicting listing, digest or manifest")
    return f"Present at {digest}. Recover original provenance before any further action"


def main():
    code = 1
    try:
        result = lookup()
        code = 0
    except Inconclusive as error:
        result = f"Inconclusive. {error}"
    except (OSError, http.client.HTTPException, ValueError, RecursionError):
        result = "Inconclusive. Registry transport or response error"
    receipt = f"{datetime.now(UTC).isoformat()} {REGISTRY}/{REPOSITORY}:{TAG} {result}. Clearance withheld."
    print(receipt)
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary:
        print(receipt, file=summary)
    return code


if __name__ == "__main__":
    sys.exit(main())
