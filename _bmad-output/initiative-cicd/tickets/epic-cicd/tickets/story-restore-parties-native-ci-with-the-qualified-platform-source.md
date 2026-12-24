---
id: 320
type: story
title: "Restore Parties native CI with the qualified Platform source"
parent: epic-cicd
covers: [R5, R10, R16]
context: [_bmad-output/specs/spec-cicd/evidence/23/tenants-v8-2-4-release-evidence.md, _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-verify-the-delivered-builds-catalog-for-tenants-8-2-4.md, _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-resolve-parties-release-codeql-alerts-plan.md, setup/Hexalith.Parties.yml, references/Hexalith.Parties/docs/ci.md, docs/nightly.md]
after: [321, 319]
refined: false
hitl: false
risk: high
---

# Restore Parties native CI with the qualified Platform source

## Description

Parties waits for accepted catalog delivery and an approved, newly published Platform repair before qualifying native CI. Green native CI returns one revision for final Nightly and scan acceptance.

## Requirements

- **R16** IF either [catalog delivery](story-verify-the-delivered-builds-catalog-for-tenants-8-2-4.md) or [Platform qualification](story-qualify-platform-source-with-the-released-tenants-packages.md) lacks acceptance, THEN Parties shall keep native qualification on hold.
- **R16** IF the Platform source receipt differs from the accepted catalog inputs, THEN Parties shall refuse native qualification.
- **R10** WHEN qualifying the private Admin UI, Parties shall verify the delivered EventStore SDK against the approved Admin UI source.
- **R5** WHEN sealing the native build receipt, Parties shall match the module CLI to the delivered Builds producer version and source.
- **R5** WHEN executing native profiles, Parties shall reuse one audited Release build with the qualified Platform revision.
- **R10** IF owner preparation fails, THEN Parties shall report the failing operation with sanitized evidence.
- **R16** WHEN requesting migration acceptance, the Parties owner shall provide green hosted main CI for the selected commit.

## Verification

| Input | Evidence required |
| --- | --- |
| [Accepted delivery](story-verify-the-delivered-builds-catalog-for-tenants-8-2-4.md) and [qualified Platform source](../epic-cicd.md#resuming-platform-source-qualification) | Start from fresh Parties main. Check the live Builds pin against the accepted render. Match the Platform tag, receipt, source gitlink, owner lock and intake to the same catalog and both [8.2.4 image indexes](../../../../specs/spec-cicd/evidence/23/tenants-v8-2-4-release-evidence.md#package-and-image-checks). Reject stale or crossed inputs. Preserve the owned perimeter. |
| [Delivered Stage 2 failure](../../../../specs/spec-cicd/evidence/23/tenants-v8-2-4-release-evidence.md#delivery-and-propagation) and [later repair](../../../../specs/spec-cicd/evidence/23/tenants-v8-2-4-release-evidence.md#platform-and-parties) | Recheck the actual main tree. Require YamlDotNet 18.1.2 with audits enabled, McpCli 6.0.2 and Module CLI 6.23.2 plus the Builds commit. Exercise SDK 7.5.1 against the retained EventStore v7.1.0 Admin UI source, including mismatch refusals. Require the exact replacement tag and SHA approved by Parties. Reject v2.29.0, the v2.29.1 parent, a local repair or results from a different tree. |
| [Platform handoff](story-qualify-platform-source-with-the-released-tenants-packages.md) | Distinguish both consumer source pins from the signed 8.2.4 producer. Verify the loaded binaries and corrected stream proof. Verify synthetic tenant creation, query, persisted events and cleanup. Confirm owner preparation succeeds and tests execute. The earlier HTTP 500 and Tenants duplicate grant failure have no proven common cause. |
| Hosted Parties main | Check [the existing run](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51621807991/attempts/1) or its exact-head successor first. Require the standalone `python3 references/Hexalith.Builds/check.py` before pushing. Verify ordinary integration, browser coverage, receipt provenance and passing `platform-package`, `lifecycle-package` and `attached-lifecycle-package` results with verified cleanup. Record the SHA, tree, CI run, attempt and receipt digests. |
| Handoff | Return that SHA to [Parties migration](../epic-cicd.md#notes) for fresh Nightly, both processed CodeQL checks and the deciding independent scan. A changed head requires fresh CI. |

## References

- Parent — [Custom jobs and migration](../epic-cicd.md#requirements)
- Parties — [Product qualification](https://github.com/Hexalith/Hexalith.Parties/blob/fbc5c0c231b844b1336c9ce89f08afccdd01fa59/docs/ci.md#local-verification) and [central setup](../../../../../setup/Hexalith.Parties.yml)
- Evidence — [Owner preparation](story-resolve-parties-release-codeql-alerts-plan.md#synthetic-tenant-preparation) and [SDK and CLI review](story-resolve-parties-release-codeql-alerts-plan.md#builds-6220-review)

## Notes

- 2026-12-24 — [CI attempt 1](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51621807991/job/159559261497) on `fbc5c0c231b844b1336c9ce89f08afccdd01fa59` passed Stage 2, unit tests and the browser hook. [Stage 4 artifact 17783999556](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51621807991/artifacts/17783999556), ZIP SHA-256 `8d7d6bb4d739c19721653839b67e755c43b7892b3bdd123b7f1e67c9e11e8e7d`, records `platform-package` startup timeout HXR021 at `apphost-start` (600 seconds, exit 3). No native test child ran. Both cleanup receipts verified empty inventories. The artifact does not establish a failing owner or common cause with Platform cancellation. Preserve the deadline and capture sanitized preparation progress on recurrence.
- The [subsequent release](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51628083910/job/159580297758) stopped on red CI despite both CodeQL jobs passing. [Nightly attempt 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/51622181353/attempts/1) failed Parties acceptance. Keep the fresh migration checks.
- High risk because preparation can fail before any native test runs. Check that the attached lifecycle receipt identifies the same build as the other profiles.
- Treat the [older CLI failure](https://github.com/Hexalith/Hexalith.Parties/actions/runs/50644224324/job/156271058573) as regression evidence. A successful delivery or source publication alone cannot qualify the product.
