---
id: 319
type: story
title: "Qualify Platform source with the released Tenants packages"
parent: epic-cicd
covers: [R6, R16]
context: [_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-resolve-parties-release-codeql-alerts-plan.md, _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-migrate-platform-plan.md, docs/pre-adoption-publication.md]
after: [321]
refined: false
hitl: true
risk: high
---

# Qualify Platform source with the released Tenants packages

## Description

Platform verifies the published v2.29.0 source against the accepted Builds v6.23.2 and Tenants 8.2.4 delivery before handing it to Parties. The maintainer confirms the owned pin path for any required change.

## Requirements

- **R16** IF the owned pin needs updating, THEN the maintainer shall confirm an authorized delivery path before Platform preparation proceeds.
- **R6** WHEN selecting the delivered Builds release, Platform shall bind its pins to the exact release source.
- **R6** WHEN regenerating the owner lock, Platform shall resolve the Tenants packages from the committed catalog.
- **R16** WHEN handing off to Parties, the Platform owner shall provide a hosted main source publication for that locked revision.
- **R16** IF any owner identity differs from its verified input, THEN Platform shall reject the candidate.
- **R16** WHEN qualifying Secrets Authority, Platform shall demonstrate that cancelled blocked reads retain their worker slots until completion.
- **R16** IF publication evidence belongs to another source, THEN Platform shall refuse the handoff.

## Verification

| Input | Evidence required |
| --- | --- |
| [Verified catalog](story-verify-the-delivered-builds-catalog-for-tenants-8-2-4.md) and [resumption checks](../epic-cicd.md#resuming-platform-source-qualification) | Verify the existing pins first in a standalone clone under `run-with-temp` with an isolated NuGet cache. Check the published Builds CLI, release tuple, version range, gitlink and signed tool lock on the committed source. Check adoption against fresh main. The [Platform preparation approval](story-migrate-platform-plan.md#intent) requires unchanged owned bytes, modes and gitlink. If the pin differs, wait for an authorized update. Never edit it in product preparation. |
| Proposed push | Before adoption require all [exact-input checks](../../../../../docs/pre-adoption-publication.md#select-the-applicable-procedure) within the approved scope. After adoption require the normal standalone Builds check. Requalify changed inputs. |
| Committed pins | Reproduce the 24-package lock from the pin commit including the Parties closure. Match the signed tool, loaded DLLs, all eight package declarations, four source bindings and append-only intake against the [verified identities](../../../../specs/spec-cicd/evidence/23/tenants-v8-2-4-release-evidence.md#platform-and-parties). Require Tenants Client, Contracts and Server 8.2.4 and both image roots. Reject mixed receipts. |
| Secrets Authority | Use an isolated checkout of the selected source. Exercise the cancellation race with workers held at the read boundary. Prove blocked reads before cancellation, HTTP cancellation, late-mount fault containment and occupied slots until completion. Retain timeouts, worker limits and assertions. Run affected projects and the [full qualification](../epic-cicd.md#resuming-platform-source-qualification) on one clean revision. |
| Hosted Platform main | Match [v2.29.0](https://github.com/Hexalith/Hexalith.Platform/releases/tag/v2.29.0) to its own source resolution, host evidence, tuple suites, aggregate, Catalog Builder and publication receipt. Keep v2.29.1 separate. If a repair changes the source, require a new qualified main publication and Parties approval of the replacement before handoff. |

## References

- Parent — [One Builds version and migration](../epic-cicd.md#requirements)
- Platform — [Adopting an owner release](https://github.com/Hexalith/Hexalith.Platform/blob/37be3517a6367c7fa91737a6d1e7edea191af2a4/eng/tuple-source-preparation.md#adopting-an-owner-release)
- Evidence — [Selected Platform publication and intake](../../../../specs/spec-cicd/evidence/23/tenants-v8-2-4-release-evidence.md#platform-and-parties)

## Notes

- Preserve the [started plan](story-qualify-platform-source-with-the-released-tenants-packages-plan.md) as history. Its 8.2.1 exception has expired. Verify existing work before any edit.
- High risk because a stale lock can select incompatible owner binaries. Compare the loaded owner assembly digests with the verified package members.
