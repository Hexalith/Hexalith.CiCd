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

Parties verifies the accepted Builds `v6.24.3` delivery (`126a4769`, `delivered/Hexalith.Parties` at `558853d7`) and the approved Platform replacement (`> v2.31.0`) from Story `1.319` together in native CI. Green hosted CI returns one revision for final Nightly and scan acceptance under Story `1.21`.

## Requirements

- **R16** IF either [catalog delivery](../epic-cicd.md#builds-v6243-alignment-and-board-reconciliation) or [Platform qualification](story-qualify-platform-source-with-the-released-tenants-packages.md) lacks acceptance, THEN Parties shall keep native qualification on hold.
- **R16** IF the Platform receipt lacks verified compatibility with the delivered owner packages, THEN Parties shall refuse native qualification.
- **R10** WHEN qualifying the private Admin UI, Parties shall verify the delivered EventStore SDK against the approved Admin UI source.
- **R5** WHEN sealing the native build receipt, Parties shall match the module CLI to the delivered Builds producer version and source.
- **R5** WHEN executing native profiles, Parties shall reuse one audited Release build with the qualified Platform revision.
- **R10** IF owner preparation fails, THEN Parties shall report the failing operation with sanitized evidence.
- **R16** WHEN requesting migration acceptance, the Parties owner shall provide green hosted main CI for the selected commit.

## Verification

| Input | Evidence required |
| --- | --- |
| [Catalog history](story-verify-the-delivered-builds-catalog-for-tenants-8-2-4.md), [live `v6.24.3` delivery](../epic-cicd.md#updated-builds-pin-and-publication-authority) and [approved source](story-qualify-platform-source-with-the-released-tenants-packages.md) | Start from fresh Parties `main` (`126a4769` or successor). Check the accepted `v6.24.3` render (`558853d7`, tree `7f0a0c34`), callers, config, modes, and Builds gitlink (`f2b7186a`). Verify the Story `1.319` replacement tag (`> v2.31.0`), SHA, `published` receipt, and recorded maintainer/Parties-owner approval, then commit the matching `validated-advance` row in `.gitlink-signoff.tsv` alongside advancing `references/Hexalith.Platform` and `.config/dotnet-tools.json`. Check Builds `v6.24.3` owner closure (`Parties 4.1.0`, `Conversations 2.6.1`, `Tenants 8.2.6` with both [8.2.6 image indexes](../../../../specs/spec-cicd/evidence/26/platform-publication-2026-12-25.md#platform-and-parties-inputs)) and intake. Reject an unapproved pair, a branch, `v4.1.0` (`20531655`), or the `v2.31.0` parent. Preserve the owned perimeter. |
| [Stage 2 HXW009 on `126a4769`](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51927146811/job/160547628814) | Resolve the `.config/dotnet-tools.json` mismatch (`6.24.2` → `6.24.3`) before native testing. Recheck package mode on the exact tree. For Builds `v6.24.3` verify `McpCli 6.0.4` and `Hexalith.Builds.Module.Cli` at `6.24.3` plus its Builds commit (`f2b7186a`). Match the module-owned manifest, executing tool, and sealed receipt to the delivered producer. Retain refusal for mismatched versions or sources. Exercise `EventStore SDK 7.6.0` with the approved `v7.3.0` (`1885c4e8`) Admin UI source and mismatch refusals. Reassess newer inputs before use. |
| [Platform handoff](story-qualify-platform-source-with-the-released-tenants-packages.md) | Verify consumer source pins (`Tenants v8.2.6` at `f7c7b7e6`, `Platform` replacement `> v2.31.0`) independently of signed producers, even when commits coincide. Verify loaded binaries and corrected stream proof. Verify synthetic tenant creation, query, persisted events, and cleanup. Confirm owner preparation succeeds and tests execute. |
| Hosted Parties `main` | Check [post-delivery CI `51927146811`](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51927146811/attempts/1) or its successor on the selected SHA first. Diagnose any attached startup failure separately from the owner profile. Require standalone `python3 references/Hexalith.Builds/check.py` before pushing. Verify ordinary integration, browser coverage, receipt provenance, and passing `platform-package`, `lifecycle-package`, and `attached-lifecycle-package` results with verified cleanup. Record the SHA, tree, CI run, attempt, and receipt digests. |
| Handoff | Return that SHA to [Parties migration](../epic-cicd.md#migration-and-release-decisions) (`1.21`) for fresh central Nightly (`qualify-bump=false`), both processed CodeQL checks (`1.313`), and the deciding independent scan (`1.314`). A changed head requires fresh CI. |

Verify: Match a green Parties `main` run to the approved Platform replacement (`> v2.31.0`) and delivered `v6.24.3` CLI, then check all three native profile results and cleanup receipts against the same audited build.

## References

- Parent — [Custom jobs and migration](../epic-cicd.md#requirements) and [December 26 reconciliation](../epic-cicd.md#builds-v6243-alignment-and-board-reconciliation)
- Parties — [Product qualification](https://github.com/Hexalith/Hexalith.Parties/blob/126a476944bc0ae8906b5ee573b2aa931bd73e47/docs/ci.md#local-verification) and [central setup](../../../../../setup/Hexalith.Parties.yml)
- Evidence — [Owner preparation](story-resolve-parties-release-codeql-alerts-plan.md#synthetic-tenant-preparation) and [SDK and CLI review](story-resolve-parties-release-codeql-alerts-plan.md#builds-6220-review)

## Notes

- 2026-12-26 — [Parties v4.1.0](https://github.com/Hexalith/Hexalith.Parties/releases/tag/v4.1.0) (`20531655`, CI [51849964888](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51849964888), direct Release [51854614712](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51854614712)) and `a1bcced3` (CI [51923954800](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51923954800)) passed under Builds `v6.24.2` while pinning Platform `v2.31.0` (`e942adf4`). Delivery of Builds `v6.24.3` (`c4c5ade6` → `126a4769`) then failed Stage 2 (`HXW009`, exit 2, CI [51927146811](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51927146811/job/160547628814)) because `.config/dotnet-tools.json` still pins `6.24.2`. None of these runs qualifies the Story `1.319` Platform replacement or closes Story `1.21` / `1.313` / `1.314`.
- 2026-12-25 — [The last pre-delivery run](../../../../specs/spec-cicd/evidence/26/platform-publication-2026-12-25.md#managed-delivery-and-native-ci) reached both owner test children. Attached startup failed with HXT008. Keep the earlier HXR021 evidence separate. No partial credit transfers to the replacement.
- 2026-12-24 — [CI attempt 1](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51621807991/job/159559261497) on `fbc5c0c231b844b1336c9ce89f08afccdd01fa59` passed Stage 2, unit tests and the browser hook. [Stage 4 artifact 17783999556](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51621807991/artifacts/17783999556), ZIP SHA-256 `8d7d6bb4d739c19721653839b67e755c43b7892b3bdd123b7f1e67c9e11e8e7d`, records `platform-package` startup timeout HXR021 at `apphost-start` (600 seconds, exit 3). No native test child ran. Both cleanup receipts verified empty inventories. The artifact does not establish a failing owner or common cause with Platform cancellation. Preserve the deadline and capture sanitized preparation progress on recurrence.
- The [subsequent release](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51628083910/job/159580297758) stopped on red CI despite both CodeQL jobs passing. [Nightly attempt 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/51622181353/attempts/1) failed Parties acceptance. Keep the fresh migration checks.
- High risk because preparation can fail before any native test runs. Check that the attached lifecycle receipt identifies the same build as the other profiles.
- Treat the [older CLI failure](https://github.com/Hexalith/Hexalith.Parties/actions/runs/50644224324/job/156271058573) as regression evidence. A successful delivery or source publication alone cannot qualify the product.
- Approved 1.319 Platform replacement: v2.32.0 (239c87adf2efd852dc8b7b35398b17df93fdb59a, tree 0501b34a5f948691234dcd01ff852f5b93e5bff4, Builds v6.24.3 f2b7186a); receipt _bmad-output/specs/spec-cicd/evidence/26/platform-qualification-1-319-2026-12-26.md.
