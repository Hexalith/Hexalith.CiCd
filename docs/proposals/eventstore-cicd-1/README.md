# EventStore publication authority workflow repair (CICD-1)

The [CiCd owner patch](eventstore-cicd-1.patch) removes the obsolete Phase 4
test invocation from Publication authority and retires the Phase 4 transition
fixtures workflow. That workflow's governance fixtures and report checker were
deleted in EventStore commit `0eaa531adf6b0442644287c1268c643706d80b54`.
The retained publication authority suite still runs in Publication authority.
The Release generator tests, including status-link coverage, still run in
EventStore's existing required `ci / build-and-test` job. The retired workflow's
job is absent from the required status checks on EventStore's `main`.

All other Publication authority steps are byte-identical, including both
Python suites, the Release Contracts build and both profile test classes,
the bridge-isolation check, and the live evaluation job. The CiCd
pre-adoption verifier's product-path allowlist drops the five deleted Phase 4
test paths and continues to refuse changes to owned workflows.

| Identity | Value |
| --- | --- |
| EventStore base commit | `0da02bb0c8e82d958afd31bff19755459e9a0a5d` |
| EventStore base tree | `e74c261c0b68dda65d169630583606ff11e43756` |
| Publication authority workflow before | `ef0c4f52524708f76afb3fb7e6b85bbbf8dffd01` |
| Publication authority workflow after | `6290067da9999b522f2697ed28d67becac9c02fd` |
| Retired Phase 4 workflow | `0d935de491dbcf3cecd755b053e5ef61e7bf7f01` |
| Proposed EventStore tree | `9308fc13d1bc36a20eae4883c44fd6d12f97737c` |
| Patch SHA-256 | `a493ce0ae4c866ca0a3450dc2f3ed74e0b1322f990f66268c34bc8525d81e0c3` |

EventStore is pre-adoption. The Builds checker exits 1 because
`.github/hexalith-ci.json` is absent. The Story 20 preparation verifier covers
product changes and rejects both workflow paths in this patch.

Independent application produced the recorded candidate tree. Workflow lint,
the 17 preparation verifier tests, all 25 bridge-build tests, all 235
filtered Release Contracts tests, and all 322 Release generator tests passed
locally.

The retained authority suite reported 23 errors in 29 tests because its
fixtures reference removed APIs including `REGISTRY`, `changed_push`, and
`subject_digest`. The bridge-isolation check passed its initial isolation
cases and stopped in the capability-handoff fixture at the same missing
`REGISTRY` API. Requalify the patch and run all retained fixture commands
against fresh EventStore `main` with the AD-26 fixture corrections before
approved CiCd owner delivery. Confirm the hosted fixture job after delivery.
The [hosted run for this base](https://github.com/Hexalith/Hexalith.EventStore/actions/runs/46263890811)
fails at the retained authority suite.

The current Story 20 preparation allowlist also excludes the EventStore
authority implementation and its fixtures. Their AD-26 correction requires
its own approved EventStore publication route. The wider Phase 4 and OQ8
workflow cleanup is tracked in EventStore's
[governance change proposal](https://github.com/Hexalith/Hexalith.EventStore/blob/0da02bb0c8e82d958afd31bff19755459e9a0a5d/_bmad-output/planning-artifacts/sprint-change-proposal-2026-11-29.md#L131).
