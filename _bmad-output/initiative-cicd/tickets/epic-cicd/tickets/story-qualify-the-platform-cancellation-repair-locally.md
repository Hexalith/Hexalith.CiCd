---
id: 322
type: story
title: "Qualify the Platform cancellation repair locally"
parent: epic-cicd
covers: [R6, R16]
context: ["_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-qualify-platform-source-with-the-released-tenants-packages-plan.md", "_bmad-output/specs/spec-cicd/evidence/23/tenants-v8-2-4-release-evidence.md", "tools/qualification/README.md", "_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-migrate-platform-plan.md", "docs/pre-adoption-publication.md", "references/Hexalith.Platform/eng/tuple-source-preparation.md"]
after: [321]
refined: false
hitl: false
risk: high
---

# Qualify the Platform cancellation repair locally

## Description

Platform resolves the Secrets Runtime and tuple selector failures on the saved cancellation repair and returns one locally qualified candidate to Story 1.319.

## Requirements

- **R6** WHEN preparing the candidate, Platform shall bind its package-mode inputs to the [accepted Builds v6.23.2 delivery of Tenants 8.2.4](story-verify-the-delivered-builds-catalog-for-tenants-8-2-4.md).
- **R16** IF the saved repair differs from its recorded identity, THEN the developer shall stop reuse of that input.
- **R16** WHEN cancelling stalled administration, Platform shall retain every occupied worker slot until its read finishes.
- **R16** WHEN a cancelled mount later faults, Platform shall contain the fault without an audit entry or disclosure.
- **R16** WHEN investigating Secrets Runtime, the developer shall account for every [failing case and variant](story-qualify-platform-source-with-the-released-tenants-packages-plan.md#complete-runs-on-separate-revisions) with controlled evidence.
- **R16** WHEN testing the final candidate, Platform shall pass the complete Secrets Runtime project without skips.
- **R16** WHEN collecting the tuple suites, Platform shall pass every declared group at its exact count with zero skips.
- **R16** IF a required result fails, is missing or belongs to another input, THEN the developer shall withhold the candidate.
- **R16** WHEN all local checks pass, the developer shall supply [Story 1.319](story-qualify-platform-source-with-the-released-tenants-packages.md) with a reproducible candidate and its verification record.

## Invariants & Boundaries

The Platform owner makes any necessary product or fixture corrections under module authority in an isolated local clone. CiCd verifies the exact candidate. Keep the workload proof purpose fix, authorization checks, deadlines, worker limits, assertions, selectors, fixture inventory checks and audits intact. Preserve every owned byte, mode and gitlink.

No new skips, pin changes, shared branches, pushes, PRs, merges, workflow dispatches, releases, adoption or Parties edits. The [six resumption checks](../epic-cicd.md#resuming-platform-source-qualification) still govern the handoff. Story 1.319 owns the hosted work and approval.

## Verification

| Case | Input | Required result and check |
| --- | --- | --- |
| R6 · Baseline | [December 24 repair](story-qualify-platform-source-with-the-released-tenants-packages-plan.md#cancellation-and-isolated-repair) | Use `TMPDIR=/var/tmp run-with-temp` after confirming the scratch parent is outside every Git tree. Use a standalone clone under `$TMPDIR`, private NuGet caches, committed SDK policy and direct dependencies only. Fetch fresh Platform main with recursion disabled. Recheck adoption, authority, delivery and the existing pin before preparation. Apply resumption checks 1–4, including the 24-package lock, signed members, four source bindings, eight release declarations and both image indexes. |
| R16 · Recovery | Bundle identified below | Verify SHA-256, Git prerequisites, parent, commit, tree and the sole test-file delta before use. Compare against the untouched parent under identical conditions. If main moved, check for an equivalent fix first. Reapply only missing product changes to fresh main and record the new identity. Never import an old tree wholesale. Report an unavailable or mismatched input explicitly. |
| R16 · Authority | [Repair results](story-qualify-platform-source-with-the-released-tenants-packages-plan.md#repair-verification) and [blocked-read procedure](../../../../../tools/qualification/README.md#platform-administrator-cancellation) | Run the full uninstrumented Authority project (111/111 at baseline), five repetitions of the four cancellation and late-fault cases and five supplemental runs against a byte-identical Release DLL. Prove all four reads blocked before cancellation, HTTP client cancellation before server abort, three cancelled callers, immediate fifth refusal, four observed late faults, recovered capacity, empty audit and no diagnostic marker. A probe pass cannot offset a fixture failure. |
| R16 · Runtime | [Full failure matrix](story-qualify-platform-source-with-the-released-tenants-packages-plan.md#complete-runs-on-separate-revisions) | Keep v2.29.0 (892/894) distinct from the repair (884/894). Compare the unmodified v2.29.1 parent and repair under recorded load, timing and isolation. Explain all eight failing methods and their variants, including durable publication, temporal boundaries, contention and restart. Treat host load as a hypothesis. Fix demonstrated defects with regression proof. Require 894/894 baseline cases in one complete Release run plus any added regressions. |
| R16 · Selectors | [Failed groups 7 and 29](story-qualify-platform-source-with-the-released-tenants-packages-plan.md#selector-execution) | Current failed on v2.29.0 (478/480, groups 7 and 29) and the repair (479/480, group 29). Recheck the routing catalog owner build timeout separately from the fixture’s repository-root lookup. An isolated group 29 method passed outside a Git tree. Use that scratch layout for the full run without changing shared directories. |
| R16 · Collection | One clean revision | Run all 39 committed groups with the real .NET 11 collector. Independently verify child exit codes, XML digests, counts, source and binary identity. Require 480/480 current, 29/29 base and 27/27 extensions. Verify all seven signed Works files including `WorksRegistryUiGateway.cs` and refusal of unexpected files. |
| R6, R16 · Final proof | One clean committed candidate | Repeat the [complete local checks](../epic-cicd.md#resuming-platform-source-qualification) after any repair. Include affected projects, Protection, package-mode Release, graph and SDK gates, Catalog Builder, owner reader and loaded DLL comparisons, source-release controls, released policy, full-range commit lint and owned-content comparison. Record the eight historical Dapr/OpenBao skips as **not verified** unless actually executed. Never combine partial runs, even after resource exhaustion. |
| R16 · Return | Exact candidate or blocker | Retain a recoverable local Git bundle outside disposable scratch and outside the repo. Verify restoration against its base. In the new result record the base, commit, tree, dependency and blob identities, bundle digest, commands, counts and per-result SHA-256. Keep raw output out of tickets. On failure identify remaining cases and the next check. Neither outcome grants the Parties handoff. |

Verify: On one clean revision verify the complete Authority and Runtime projects, all 39 selector groups and the retained local checks against the accepted delivery. Reject partial retries.

## References

- Parent — [One Builds version and migration](../epic-cicd.md#requirements)
- Authority — [Platform preparation approval](story-migrate-platform-plan.md#intent) and [exact inputs](../../../../../docs/pre-adoption-publication.md#bind-qualification-to-the-proposed-source)
- Inputs — [Verified delivery](../../../../specs/spec-cicd/evidence/23/tenants-v8-2-4-release-evidence.md) and [prior command receipts](story-qualify-platform-source-with-the-released-tenants-packages-plan.md#local-command-receipts)

## Notes

- The saved input is `Hexalith.Platform-1.319.bundle` (observed at `/mnt/data/Hexalith.Platform-1.319.bundle`), SHA-256 `8ddc4837c953fc4fbdf111cb7b11ffe8b2772093420c361440a7b5ac09f92b27`. Its HEAD `015fccf4bdb6425fc4c310d72f479426fd939e69`, tree `08b9d21367bbd875533a2207ba0f5add1861c74f`, requires parent `2e8a69271a1190081e199b29f4e524e7ba1e68be` (v2.29.1). Only `AdministratorChannelTests.cs` changed to blob `4576d258990df76c3ec8e3185ba2698ccbe23c3d`. Preserve the original bundle.
- High risk because a passing rerun can hide a race. Check that the independent selector verifier rejects a failed child even with a passing XML count. Keep the overwritten shared-cancellation control **not verified**.
