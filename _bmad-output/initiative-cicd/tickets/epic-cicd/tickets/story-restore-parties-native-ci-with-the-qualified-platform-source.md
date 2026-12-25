---
id: 320
type: story
title: "Restore Parties native CI with the qualified Platform source"
parent: epic-cicd
covers: [R5, R10, R16]
context: ["_bmad-output/specs/spec-cicd/evidence/23/tenants-v8-2-4-release-evidence.md", "_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-verify-the-delivered-builds-catalog-for-tenants-8-2-4.md", "_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-resolve-parties-release-codeql-alerts-plan.md", "setup/Hexalith.Parties.yml", "references/Hexalith.Parties/docs/ci.md", "docs/nightly.md", "_bmad-output/specs/spec-cicd/evidence/26/platform-publication-2026-12-25.md", "_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-qualify-platform-source-with-the-released-tenants-packages.md"]
after: [321, 319]
refined: false
hitl: false
risk: high
---

# Restore Parties native CI with the qualified Platform source

## Description

Parties verifies the accepted delivery and approved Platform replacement from Story 1.319 together in native CI. Green hosted CI returns one revision for final Nightly and scan acceptance.

## Requirements

- **R16** IF either [catalog delivery](../../../../specs/spec-cicd/evidence/26/platform-publication-2026-12-25.md#managed-delivery-and-native-ci) or [Platform qualification](story-qualify-platform-source-with-the-released-tenants-packages.md) lacks acceptance, THEN Parties shall keep native qualification on hold.
- **R16** IF the Platform receipt lacks verified compatibility with the delivered owner packages, THEN Parties shall refuse native qualification.
- **R10** WHEN qualifying the private Admin UI, Parties shall verify the delivered EventStore SDK against the approved Admin UI source.
- **R5** WHEN sealing the native build receipt, Parties shall match the module CLI to the delivered Builds producer version and source.
- **R5** WHEN executing native profiles, Parties shall reuse one audited Release build with the qualified Platform revision.
- **R10** IF owner preparation fails, THEN Parties shall report the failing operation with sanitized evidence.
- **R16** WHEN requesting migration acceptance, the Parties owner shall provide green hosted main CI for the selected commit.

## Verification

| Input | Evidence required |
| --- | --- |
| [Catalog history](story-verify-the-delivered-builds-catalog-for-tenants-8-2-4.md), [live delivery](../../../../specs/spec-cicd/evidence/26/platform-publication-2026-12-25.md#managed-delivery-and-native-ci) and [approved source](story-qualify-platform-source-with-the-released-tenants-packages.md) | Start from fresh Parties main. Check the accepted render, callers, config, modes and Builds gitlink. Verify the replacement tag, SHA, publication receipt and fresh gitlink sign-off. Check both Builds identities, signed owner closure, intake and the two [8.2.6 image indexes](../../../../specs/spec-cicd/evidence/26/platform-publication-2026-12-25.md#platform-and-parties-inputs). Reject an unapproved pair, a branch or the v2.31.0 parent. Preserve the owned perimeter. |
| [Stage 2 HXW009](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51823806193/job/160216646412) | Resolve the tool mismatch before native testing. Recheck package mode on the exact tree. For v6.24.0 verify YamlDotNet 18.1.2 with audits enabled, McpCli 6.0.4 and the Module CLI at 6.24.0 plus its Builds commit. Match the module-owned manifest, executing tool and sealed receipt to the delivered producer. Retain the refusal for mismatched versions or sources. Exercise EventStore SDK 7.6.0 with the approved v7.3.0 Admin UI source and mismatch refusals. Reassess newer inputs before use. |
| [Platform handoff](story-qualify-platform-source-with-the-released-tenants-packages.md) | Verify both consumer source pins independently of the signed 8.2.6 producer, even when the commits coincide. Verify the loaded binaries and corrected stream proof. Verify synthetic tenant creation, query, persisted events and cleanup. Confirm owner preparation succeeds and tests execute. The earlier HTTP 500 and Tenants duplicate grant failure have no proven common cause. |
| Hosted Parties main | Check [post-delivery CI](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51823806193/attempts/1) or its successor on the selected SHA first. Diagnose any attached startup failure separately from the owner profile. Require the standalone `python3 references/Hexalith.Builds/check.py` before pushing. Verify ordinary integration, browser coverage, receipt provenance and passing `platform-package`, `lifecycle-package` and `attached-lifecycle-package` results with verified cleanup. Record the SHA, tree, CI run, attempt and receipt digests. |
| Handoff | Return that SHA to [Parties migration](../epic-cicd.md#migration-and-release-decisions) for fresh Nightly, both processed CodeQL checks and the deciding independent scan. A changed head requires fresh CI. |

Verify: Match a green Parties main run to the approved source and delivered CLI, then check all three results and cleanup receipts against the same audited build.

## References

- Parent — [Custom jobs and migration](../epic-cicd.md#requirements)
- Parties — [Product qualification](https://github.com/Hexalith/Hexalith.Parties/blob/762ffa146233808d31ed28974352112b6dc4c675/docs/ci.md#local-verification) and [central setup](../../../../../setup/Hexalith.Parties.yml)
- Evidence — [Owner preparation](story-resolve-parties-release-codeql-alerts-plan.md#synthetic-tenant-preparation) and [SDK and CLI review](story-resolve-parties-release-codeql-alerts-plan.md#builds-6220-review)

## Notes

- 2026-12-25 — [The last pre-delivery run](../../../../specs/spec-cicd/evidence/26/platform-publication-2026-12-25.md#managed-delivery-and-native-ci) reached both owner test children. Attached startup failed with HXT008. Keep the earlier HXR021 evidence separate. No partial credit transfers to the replacement.
- 2026-12-24 — [CI attempt 1](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51621807991/job/159559261497) on `fbc5c0c231b844b1336c9ce89f08afccdd01fa59` passed Stage 2, unit tests and the browser hook. [Stage 4 artifact 17783999556](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51621807991/artifacts/17783999556), ZIP SHA-256 `8d7d6bb4d739c19721653839b67e755c43b7892b3bdd123b7f1e67c9e11e8e7d`, records `platform-package` startup timeout HXR021 at `apphost-start` (600 seconds, exit 3). No native test child ran. Both cleanup receipts verified empty inventories. The artifact does not establish a failing owner or common cause with Platform cancellation. Preserve the deadline and capture sanitized preparation progress on recurrence.
- The [subsequent release](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51628083910/job/159580297758) stopped on red CI despite both CodeQL jobs passing. [Nightly attempt 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/51622181353/attempts/1) failed Parties acceptance. Keep the fresh migration checks.
- High risk because preparation can fail before any native test runs. Check that the attached lifecycle receipt identifies the same build as the other profiles.
- Treat the [older CLI failure](https://github.com/Hexalith/Hexalith.Parties/actions/runs/50644224324/job/156271058573) as regression evidence. A successful delivery or source publication alone cannot qualify the product.
