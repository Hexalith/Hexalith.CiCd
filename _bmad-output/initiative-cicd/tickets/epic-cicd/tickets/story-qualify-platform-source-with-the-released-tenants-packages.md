---
id: 319
type: story
title: "Qualify Platform source with the released Tenants packages"
parent: epic-cicd
covers: [R6, R16]
context: ["_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-resolve-parties-release-codeql-alerts-plan.md", "_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-migrate-platform-plan.md", "docs/pre-adoption-publication.md", "_bmad-output/specs/spec-cicd/evidence/23/tenants-v8-2-4-release-evidence.md", "_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-qualify-the-platform-cancellation-repair-locally.md", "_bmad-output/specs/spec-cicd/evidence/26/platform-publication-2026-12-25.md", "_bmad-output/specs/spec-cicd/evidence/26/platform-correction-1-319-2026-12-25.md", "_bmad-output/specs/spec-cicd/evidence/26/platform-alignment-1-319-2026-12-25.md", "_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-qualify-the-platform-cancellation-repair-locally-result.md"]
after: [321, 322]
refined: true
hitl: true
risk: high
---

# Qualify Platform source with the released Tenants packages

## Description

Platform uses the accepted Builds `v6.24.3` delivery (`c4c5ade6` / `558853d7` / `174f2e5e`) and the merged Story `1.322` cancellation repairs (`fddcc60e`) on pre-adoption Platform `main` (`3fbbf9f3` / fresh `origin/main`) to qualify and publish a new Platform source release (`> v2.31.0`) for Parties. Parties explicitly approves the published replacement tag and commit before handoff.

**Resume on Builds `v6.24.3` under pre-adoption authority.** Both pre-adoption Platform `main` and managed Parties (`126a4769`, latest release `v4.1.0` at `20531655`) already select immutable Builds `v6.24.3` (`f2b7186a`), superseding the December 25 `v6.23.4` / `v6.24.0` mixed-pin decision. Platform `main` already carries the three `1.322` test repairs and releasable commits past `v2.31.0`, but hosted `tuple` CI still fails `test-7` (`eng/module-intake.json` stops at `conversations` `2.6.0` and `parties` `4.0.3`), `Protection` P05 must be verified, and Parties still signs off `v2.31.0` only.

## Requirements

- **R16** WHEN selecting a publication candidate, the Platform owner shall verify that its proposed main range qualifies for a source release.
- **R16** IF publication or a pin change falls outside existing authority, THEN the Platform owner shall obtain the maintainer’s approval before proceeding.
- **R6** WHEN preparing Platform, the owner shall verify the committed pins against the exact released Builds source.
- **R6** WHEN reconciling with Parties, the owner shall demonstrate compatibility of the signed owner packages with the accepted delivery.
- **R16** IF any owner identity differs from its verified input, THEN Platform shall reject the candidate.
- **R16** WHEN qualifying Secrets Authority, Platform shall demonstrate that cancelled blocked reads retain their worker slots until completion.
- **R16** IF a required check lacks passing evidence on the selected inputs, THEN Platform shall withhold publication.
- **R16** WHEN qualifying the replacement, the Platform owner shall supply a hosted main publication for the repaired revision.
- **R16** IF any publication evidence belongs to another source, THEN Platform shall refuse the handoff.
- **R16** WHEN selecting a replacement source, Parties shall explicitly approve its published tag and commit before handoff.

## Verification

Apply the [six resumption checks](../epic-cicd.md#resuming-platform-source-qualification) in order.

| Input | Evidence required |
| --- | --- |
| Fresh Platform `origin/main` (`3fbbf9f3` / `96645cb3` or latest) and release history | Fetch fresh `origin/main` and `v2.31.0` (`e942adf4`) with recursion disabled. Confirm the three merged `1.322` test repairs (`fddcc60e`) remain intact. Check the actual `latest-tag..candidate` range with the locked commit analyzer (`v2.31.0..main` already includes releasable `feat`/`fix` commits). Preserve truthful commit classifications and existing release rules. |
| [Aligned Builds `v6.24.3` delivery](../epic-cicd.md#updated-builds-pin-and-publication-authority) | Confirm pre-adoption Platform (`3fbbf9f3` / fresh `main`) and delivered Parties (`126a4769`, `delivered/Hexalith.Parties` at `558853d7`, `c4c5ade6` / `174f2e5e`) both select immutable Builds `v6.24.3` (`f2b7186a`, props `927eda58`, declarations `eff1ea08`). Preserve Platform's committed `v6.24.3` gitlink, owned bytes, and modes under the [2026-12-26 authority decision](../epic-cicd.md#builds-v6243-alignment-and-board-reconciliation); stop for fresh maintainer authority if a newer Builds release requires moving Platform's Builds gitlink. Verify tuple, CLI `6.24.3`, `[6.24.3, 7.0.0-0)` range, tool lock, AppHost pins, 24-package owner lock (`Tenants 8.2.6`, `Conversations 2.6.1`, `Parties 4.1.0`, `EventStore 7.6.0`, `McpCli 6.0.4`, `Folders 2.7.4`, `Memories 4.3.0`, `Projects 2.2.0`), zero owner-package drift vs delivered Parties, four source bindings, and eight release declarations. |
| Append-only intake and [local qualification](../../../../specs/spec-cicd/evidence/26/platform-alignment-1-319-2026-12-25.md#5-local-qualification) | Append only authenticated missing entries to `eng/module-intake.json` (`conversations` `2.6.1` and `parties` `4.1.0`, preserving Tenants `8.2.6` and all historical rows). Resolve `tuple` `test-7` and verify `Protection` P05 (landing the [P05 read-budget repair](../../../../specs/spec-cicd/evidence/26/platform-correction-1-319-2026-12-25.md#p05-read-budget) if still required). Run complete local qualification on the final committed candidate: blocked-read worker occupancy, cancellation/late-fault assertions, `Protection` (0 failures; 8 existing skips explicit), `Works`, host inventory (`WorksRegistryWriter.targets`, `WorksRegistryUiGateway.cs`), all tuple selector groups (`current`, `base`, `extensions`) with the real .NET 11 collector and zero skips, graph/SDK/Catalog Builder/owner reader, and source-release checks. No partial retries. |
| Proposed pre-adoption push | Verify the actual push range, base, tree, direct gitlinks, unchanged owned content (`v6.24.3` gitlink preserved), released audit/action checks, and full-range commit lint under [pre-adoption checks](../../../../../docs/pre-adoption-publication.md#bind-qualification-to-the-proposed-source) and [Story 1.26 approval](story-migrate-platform-plan.md#intent). After adoption require the standalone Builds checker. |
| Hosted Platform `main` | Require the latest `Platform tuple CI preflight` (`resolve-sources`, `host-evidence`, `tuple`, `tuple-verdict`) and `Catalog builder consumer binding` push attempts on the exact repaired `main` SHA to succeed. Match both run IDs and attempts to `Qualified Platform source release`'s `published` receipt, new GitHub release, and peeled tag (`> v2.31.0`). Reject PR-only, branch, `v2.31.0`, skipped, failed (`51930917615` / `51946785061`), or `no-release` outcomes. |
| [Parties decision](story-restore-parties-native-ci-with-the-qualified-platform-source.md) | Record explicit maintainer/Parties-owner approval of that exact replacement tag (`> v2.31.0`) and SHA in the `1.319` handoff receipt (without editing `Hexalith.Parties` during `1.319`) together with tree, Builds `v6.24.3` identity, lock, intake, binding and artifact digests, run IDs and attempts; `1.320` lands the matching `validated-advance` row in `Hexalith.Parties/.gitlink-signoff.tsv`. Keep native CI and migration acceptance separate. |

Verify: Trace the proposed replacement from its peeled tag (`> v2.31.0`) and `published` receipt to both passing hosted `main` attempts, the qualified `v6.24.3` Platform `main` tree, and fresh Parties approval.

## References

- Parent — [One Builds version and migration](../epic-cicd.md#requirements) and [December 26 authority decision](../epic-cicd.md#builds-v6243-alignment-and-board-reconciliation)
- Platform — [Adopting a Builds release](https://github.com/Hexalith/Hexalith.Platform/blob/3fbbf9f3003dd634114dc4160fd56bceec0db6d4/eng/tuple-source-preparation.md#adopting-a-builds-release) and [Adopting an owner release](https://github.com/Hexalith/Hexalith.Platform/blob/3fbbf9f3003dd634114dc4160fd56bceec0db6d4/eng/tuple-source-preparation.md#adopting-an-owner-release)
- Prior qualification — [P05 correction](../../../../specs/spec-cicd/evidence/26/platform-correction-1-319-2026-12-25.md) and [v6.24.2 alignment](../../../../specs/spec-cicd/evidence/26/platform-alignment-1-319-2026-12-25.md)
- Historical delivery — [1.321 catalog verification](story-verify-the-delivered-builds-catalog-for-tenants-8-2-4.md)

## Notes

- Preserve the [started plan](story-qualify-platform-source-with-the-released-tenants-packages-plan.md) as history. Its 8.2.1 exception has expired, and the December 25 `v6.24.2` local bundle (`787c1f37`) is superseded reference only (do not replay it onto `v6.24.3`).
- High risk because a stale lock or incomplete `module-intake.json` can select incompatible owner binaries or fail hosted `tuple` qualification. Compare loaded owner assembly digests with verified signed package members.
