"""Check both proposed changes against the original live objects without applying."""
import json
from pathlib import Path

import qualify as policy_check
from verify_node import PATCHED, cluster, kubectl, require

deployment = cluster()
config = json.loads(kubectl("get", "configmap", "distribution-registry-config", "-o", "json"))
candidate = policy_check.policy(config)
patch = [{"op": "test", "path": "/metadata/resourceVersion", "value": "61004838"},
         {"op": "replace", "path": "/data/config.json",
          "value": json.dumps(candidate, sort_keys=True, separators=(",", ":"))}]


def dry_run(obj, operations):
    return json.loads(kubectl("patch", obj["kind"].lower(), obj["metadata"]["name"],
                              "--dry-run=server", "--type=json", "--patch-file=/dev/stdin",
                              "-o", "json", body=json.dumps(operations).encode()))


returned = dry_run(config, patch)
require(json.loads(returned["data"]["config.json"]) == candidate, "Unexpected configuration")
ops = json.loads((Path(__file__).with_name("deployment-self-hosted.json")).read_bytes())
result = dry_run(deployment, ops)
deployment["spec"]["template"]["spec"]["containers"][0]["image"] = PATCHED
require(deployment["spec"] == result["spec"], "Unexpected Deployment changes")
print("Server accepted both dry runs and returned the reviewed changes.")
