---
id: 319
type: story
title: "Qualify Platform source with the released Tenants packages"
parent: epic-cicd
covers: [R6, R16]
context: ["_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-resolve-parties-release-codeql-alerts-plan.md", "_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-migrate-platform-plan.md", "docs/pre-adoption-publication.md", "_bmad-output/specs/spec-cicd/evidence/23/tenants-v8-2-4-release-evidence.md", "_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-qualify-the-platform-cancellation-repair-locally.md", "_bmad-output/specs/spec-cicd/evidence/26/platform-publication-2026-12-25.md", "_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-qualify-the-platform-cancellation-repair-locally-result.md"]
after: [321, 322]
refined: true
hitl: true
risk: high
---

# Qualify Platform source with the released Tenants packages

## Description

Platform uses the delivery history from Story 1.321 and the qualified repair from Story 1.322 to verify a new main release for Parties. Platform retains the confirmed Builds pins for qualification, and Parties approves the exact new tag and commit before handoff.

**Resume with release eligibility.** The [qualified preparation branch](../../../../specs/spec-cicd/evidence/26/platform-publication-2026-12-25.md#qualified-preparation-branch) already contains the three repairs. Its sole test commit yields no release by itself. Parties currently approves v2.31.0, the parent. The replacement handoff stays closed.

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
| [Preparation branch and release history](../../../../specs/spec-cicd/evidence/26/platform-publication-2026-12-25.md#publication-boundary) | Compare fresh main and the latest published tag with `fix/platform-cancellation-1-322`. Confirm the three test repairs. Check the actual proposed range with the locked analyzer. Coordinate the repair with the next genuine releasable change if the range still yields no release. Preserve the test commit and release rules. |
| [Current delivery](../../../../specs/spec-cicd/evidence/26/platform-publication-2026-12-25.md#platform-and-parties-inputs) | Verify the [maintainer-confirmed pins](../epic-cicd.md#confirmed-builds-pins-for-platform-publication) against Platform’s v6.23.4 and Parties’ delivered v6.24.0. Any pin change requires separate authority. Recheck adoption and live refs. Compare both catalog selections and signed packages, including Tenants Client, Contracts and Server 8.2.6. Verify both distinct image indexes, the owner lock, tool identity, four source bindings, eight release declarations and append-only intake. Reject crossed receipts or unapproved pin changes. |
| [Local qualification](story-qualify-the-platform-cancellation-repair-locally-result.md#verification--ac-proof) and [pushed candidate](../../../../specs/spec-cicd/evidence/26/platform-publication-2026-12-25.md#qualified-preparation-branch) | Use the repeated results only for `fddcc60e` and its exact inputs. Check the blocked reads, HTTP cancellation, late faults and recovered capacity. Keep the eight unverified Protection cases and overwritten control visible. Repeat complete checks on changed source, dependencies or locks. No combined retries. |
| Proposed landing | Verify the actual range, base, tree, direct gitlinks, owned content and [pre-adoption checks](../../../../../docs/pre-adoption-publication.md#bind-qualification-to-the-proposed-source) under [Platform authority](story-migrate-platform-plan.md#intent). After adoption require the standalone Builds checker. A prior push grants no further write authority. |
| Hosted Platform main | Require the latest tuple and Catalog Builder push attempts on the same repaired SHA to have succeeded. Check all jobs and the source publisher’s `published` receipt, tag target and GitHub release. Reject a branch, PR, v2.31.0 or earlier tag, skipped job or `no-release` result. |
| [Parties decision](story-restore-parties-native-ci-with-the-qualified-platform-source.md) | Record the new approval for that tag and SHA with tree, both Builds identities, lock, intake, binding and artifact digests, run IDs and attempts. Keep native CI and migration acceptance separate. |

Verify: Trace the proposed replacement from its peeled tag and publication receipt to both hosted attempts, the qualified main tree and the Parties owner’s approval.

## References

- Parent — [One Builds version and migration](../epic-cicd.md#requirements) and [December 25 decision](../epic-cicd.md#platform-publication-after-local-qualification)
- Platform — [Adopting an owner release](https://github.com/Hexalith/Hexalith.Platform/blob/fddcc60e15cbbf125b4b9ee720c74bfbf54a995b/eng/tuple-source-preparation.md#adopting-an-owner-release)
- Historical delivery — [1.321 catalog verification](story-verify-the-delivered-builds-catalog-for-tenants-8-2-4.md)

## Notes

- Preserve the [started plan](story-qualify-platform-source-with-the-released-tenants-packages-plan.md) as history. Its 8.2.1 exception has expired. Verify existing work before any edit.
- High risk because a stale lock can select incompatible owner binaries. Compare the loaded owner assembly digests with the verified package members.
