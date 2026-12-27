---
title: "Verify Tenants 8.3.0 and EventStore 8.1.0 artifacts"
ticket: "Hexalith.Tenants Backlog/9"
status: blocked
blocked_reason: "Registry Operations confirmation, hosted verification and independent Release Operations approval outstanding."
interactive: true
review: "medium"
baseline_revision: "2e01877aec76f386a281b0f2f5ab60d6ec62e7a8"
---

# Backlog/9 pre-dispatch receipt

**Clearance withheld at 2026-12-27 20:51 UTC.** No hosted verification attempt, runner attestation, registry reads or reviewer verdict. Keep Tenants Backlog/5, /6 and /7 blocked. Folders 5.13 and 5.14 and McpCli 6.1 retain their separate holds.

The [operator guide](../../docs/verify-tenants-gateway.md) describes the two approvals. The [workflow](../../.github/workflows/verify-tenants-gateway.yml) needs Registry Operations to confirm the hosted reader has pull-only access to all three repositories with no write or admin grants. Both organization secret names are available to CiCd. This metadata alone cannot establish registry grants.

## Verification & AC Proof

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
| --- | --- | --- | --- |
| REQ-01 | tools/verify_tenants_gateway.py:174 | Local CLI init and dispatch tests | Rejected local runner. Access confirmation NOT VERIFIED. |
| REQ-02 | tools/verify_tenants_gateway.py:60 | Live release() checks and both release ZIP hashes | Local pass for [Tenants](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/52159776151/artifacts/17996026881) and [EventStore](https://github.com/Hexalith/Hexalith.EventStore/actions/runs/52123890191/artifacts/17981629945). Both release declarations matched the pinned commits, publication runs, artifacts and container inventories. Hosted comparison NOT VERIFIED. |
| REQ-03 | tools/verify_tenants_gateway.py:142 | Fresh SDK 11.0.101 restore and package() checks | Local pass for both NuGet.org archive hashes and nuspec commits and five resolved EventStore 8.1.0 dependencies. Hosted restore NOT VERIFIED. |
| REQ-04 | tools/verify_tenants_gateway.py:124 | Read release-manifest.json and hash OCI descriptors in both ZIPs | All three archive indexes and children matched the [pins](../../tools/verify_tenants_gateway.py). Hosted tag and digest pulls NOT VERIFIED. |
| REQ-05 | tools/verify_option_b1.py:138 | Hash configs and 21 layers across the three archives | Archive platform, labels and host commands matched. Distinct domain and API children. Registry bytes NOT VERIFIED. |
| REQ-06 | tools/verify_tenants_gateway.py:153 | test_verify_tenants_gateway.py | Mismatches and unrun checks prevent a pass. |
| REQ-07 | tools/verify_tenants_gateway.py:174 | test_complete_run_still_requires_independent_review | Automation withholds clearance. Hosted attempt URL, observed digests and independent approval NOT VERIFIED. |
| Invariants & Boundaries | .github/workflows/verify-tenants-gateway.yml:15 | Diff and shared verifier tests | No registry requests, image builds, substitutions, bootstrap, historical story edits or changes to downstream work. |

## Review

Independent medium two-pass review on the session model found one defect. A release body could omit or contradict the declared inventory and still pass. Reproduced before the fix. The verifier now checks each declaration against the fixed release pair and rejects duplicates and aliases. No rejected findings.

After the fix, 64 tests passed across the gateway, Option B1, tag lookup and repository input suites. Actionlint and the App inventory check passed. CiCd validation and delivery are separate from artifact verification.
