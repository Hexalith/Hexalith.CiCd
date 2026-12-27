---
title: "Verify Tenants 8.3.0 and EventStore 8.1.0 artifacts"
ticket: "Hexalith.Tenants Backlog/9"
status: blocked
blocked_reason: "Independent Release Operations clearance outstanding for run 52170565948, attempt 1."
interactive: true
review: "medium"
baseline_revision: "2e01877aec76f386a281b0f2f5ab60d6ec62e7a8"
---

# Backlog/9 hosted verification receipt

**Eight automated checks passed. Clearance withheld pending independent Release Operations review.**

[Attempt 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52170565948/attempts/1) ran [the corrected verifier](https://github.com/Hexalith/Hexalith.CiCd/commit/fe7385f62d6ff57f85a897351d2d49b9c56fd7bf) on a GitHub-hosted Ubuntu 24.04 x64 runner. The [verification job](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52170565948/job/161324507132) recorded its verdict at 2026-12-27 20:59:57 UTC.

- [Artifact 18000476217](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52170565948/artifacts/18000476217) expires 2027-01-26 20:59:57 UTC. ZIP SHA-256 `d344f48173f8b58d1c3b770573229221645f22a4550a3bc26f59c3e563d20b85`.
- Its only file, `tenants-gateway.json`, has SHA-256 `b320d73abf11b895d3cb1352c84ceb8c0a1a534abafd545d97782e8a2bb965bf`. The unmodified JSON contains the full hashes, label comparisons, timestamps and provenance links.
- All eight results match [run 52169746311, attempt 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52169746311/attempts/1). Tenants records an owner exception `B9-H01` for that earlier attempt and artifact `18000490618` only. It does not cover this attempt.

## Verification & AC Proof

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
| --- | --- | --- | --- |
| REQ-01 | tools/verify_tenants_gateway.py:174 | Hosted init and authenticated image reads | Pull-only access attested at dispatch. Confirm the separate Registry Operations record before approval. Successful reads alone cannot establish absence of other grants. |
| REQ-02 | tools/verify_tenants_gateway.py:60 | Hosted release checks plus ZIP and publication file comparison | Both immutable tags, exact-source CI runs, publication jobs, release declarations and payloads matched [Tenants](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/52159776151/artifacts/17996026881) and [EventStore](https://github.com/Hexalith/Hexalith.EventStore/actions/runs/52123890191/artifacts/17981629945). |
| REQ-03 | tools/verify_tenants_gateway.py:142 | Hosted and local empty-cache SDK 11.0.101 restores | Both 8.3.0 archive hashes and nuspec commits matched. All five EventStore dependencies resolved to 8.1.0. |
| REQ-04 | tools/verify_tenants_gateway.py:124 | Hosted tag resolution and digest pulls | All three parent indexes and Linux amd64 children matched the audited ZIPs and [pins](../../tools/verify_tenants_gateway.py). |
| REQ-05 | tools/verify_option_b1.py:138 | Hosted config and layer reads plus direct archive checks | All 21 layer comparisons, platform, source, full revision, version and host commands matched. Distinct domain and API children. |
| REQ-06 | tools/verify_tenants_gateway.py:153 | Gateway suite and hosted finish | Unrun checks and mismatches prevent a pass. Automation withheld clearance. |
| REQ-07 | tools/verify_tenants_gateway.py:174 | Check artifact digest, JSON, attempt and revision | Receipt verified. Independent reviewer reference, UTC decision and verdict outstanding. |
| Invariants & Boundaries | .github/workflows/verify-tenants-gateway.yml:15 | Diff and shared verifier tests | No image builds, substitutions, bootstrap or changes to downstream work. |

Follow the [operator guide](../../docs/verify-tenants-gateway.md) to record the decision separately. This receipt authorizes no REST reader handoff, deployment, bootstrap, Folders or McpCli work.

## Review

Independent medium two-pass review on the session model found one defect. A release body could omit or contradict the declared inventory and still pass. Reproduced before the fix. The verifier now checks each declaration against the fixed release pair and rejects duplicates and aliases. No rejected findings.

After the fix, 64 tests passed across the gateway, Option B1, tag lookup and repository input suites. Actionlint and the App inventory check passed. [Hosted validation](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52169781646/job/161326628449) passed all global tool suites, including 1,235 tests across 38 unittest runs. Actionlint and online zizmor audits passed for 43 workflows. Validation log SHA-256 `9112fa165570ea9f3a3290f59d811e63ce497952b4c89e87e5755d732fe6c987`.
