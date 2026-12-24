---
id: 319
type: story
title: "Qualify Platform source with the released Tenants packages"
parent: epic-cicd
covers: [R6, R16]
context: [_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-resolve-parties-release-codeql-alerts-plan.md, _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-migrate-platform-plan.md, docs/pre-adoption-publication.md, _bmad-output/specs/spec-cicd/evidence/23/tenants-v8-2-4-release-evidence.md, _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-qualify-the-platform-cancellation-repair-locally.md]
after: [321, 322]
refined: false
hitl: true
risk: high
---

# Qualify Platform source with the released Tenants packages

## Description

Platform uses the accepted delivery and Story 1.322’s local candidate to qualify a repaired main publication for Parties. The maintainer confirms any required owned pin change and Parties approves the exact replacement source.

**Handoff blocked.** Parties pins v2.29.0. Its [hosted checks and verified inputs](story-qualify-platform-source-with-the-released-tenants-packages-plan.md#verification--ac-proof) stand for that source. The [HTTP cancellation failure and isolated repair](story-qualify-platform-source-with-the-released-tenants-packages-plan.md#cancellation-and-isolated-repair) require a replacement. The v2.29.1 publication covers the repair’s parent, with different source bindings. Neither tag qualifies the repair.

## Requirements

- **R16** IF the owned pin needs updating, THEN the maintainer shall confirm an authorized delivery path before Platform preparation proceeds.
- **R6** WHEN selecting the delivered Builds release, Platform shall bind its pins to the exact release source.
- **R6** WHEN regenerating the owner lock, Platform shall resolve the Tenants packages from the committed catalog.
- **R16** WHEN handing off to Parties, the Platform owner shall provide a hosted main source publication for that locked revision.
- **R16** IF any owner identity differs from its verified input, THEN Platform shall reject the candidate.
- **R16** WHEN qualifying Secrets Authority, Platform shall demonstrate that cancelled blocked reads retain their worker slots until completion.
- **R16** IF any required local check lacks passing evidence for the candidate, THEN Platform shall withhold publication.
- **R16** IF publication evidence belongs to another source, THEN Platform shall refuse the handoff.
- **R16** WHEN selecting a replacement source, Parties shall explicitly approve the newly qualified tag and commit before handoff.

## Verification

| Input | Evidence required |
| --- | --- |
| [Verified catalog](story-verify-the-delivered-builds-catalog-for-tenants-8-2-4.md) and [resumption checks](../epic-cicd.md#resuming-platform-source-qualification) | Verify the existing pins first in a standalone clone under `run-with-temp` with an isolated NuGet cache. Check the published Builds CLI, release tuple, version range, gitlink and signed tool lock on the committed source. Check adoption against fresh main. The [Platform preparation approval](story-migrate-platform-plan.md#intent) requires unchanged owned bytes, modes and gitlink. If the pin differs, wait for an authorized update. Never edit it in product preparation. |
| [Local candidate](story-qualify-the-platform-cancellation-repair-locally.md) | Require a recoverable repair and complete local proof. Check the [Runtime failures](story-qualify-platform-source-with-the-released-tenants-packages-plan.md#complete-runs-on-separate-revisions) and [selector failures](story-qualify-platform-source-with-the-released-tenants-packages-plan.md#selector-execution) against the full passing projects and all 39 groups on one clean revision. Keep incomplete integrations visible. Refuse combined retries, a lone probe or a previous hosted pass. |
| Proposed push | Refresh the base, adoption, delivery, authority and owned inputs. Before adoption require all [exact-input checks](../../../../../docs/pre-adoption-publication.md#select-the-applicable-procedure) within the approved scope. After adoption require the normal standalone Builds check. Requalify changed inputs. The local repair grants no push, PR, merge or publication authority. |
| Committed pins | Reproduce the 24-package lock from the candidate’s committed pins including its Parties closure. Match the signed tool, loaded DLLs, all eight package declarations and append-only intake to the [accepted release identities](../../../../specs/spec-cicd/evidence/23/tenants-v8-2-4-release-evidence.md#builds-selection-and-publication). Require Tenants Client, Contracts and Server 8.2.4 and both image roots. Reject mixed receipts. |
| Replacement source | Verify all direct checkouts. Regenerate the four source bindings from the exact staged tree and compare again on the committed candidate. The [repair](story-qualify-platform-source-with-the-released-tenants-packages-plan.md#repair-verification) inherits v2.29.1’s binding, which differs from v2.29.0’s. Check each owner gitlink and declaration separately from the package producer. |
| Secrets Authority | Use an isolated checkout of the selected source. Exercise the cancellation race with workers held at the read boundary. Prove blocked reads before cancellation, HTTP cancellation, late-mount fault containment and occupied slots until completion. Retain timeouts, worker limits and assertions. Run affected projects and the [full qualification](../epic-cicd.md#resuming-platform-source-qualification) on one clean revision. |
| Hosted Platform main | Verify successful source resolution, host evidence, current, base, extensions, aggregate and Catalog Builder consumer binding on the repaired main SHA. Bind both qualifying run IDs and attempts to that SHA, its new release tag and source publication receipt. Requalify moved inputs. Reject a PR, a skipped publication or receipts from v2.29.0 or v2.29.1. |
| [Parties decision](story-restore-parties-native-ci-with-the-qualified-platform-source.md) | Record fresh approval of that exact source alongside the tree, Builds pin, locks, intake, binding, runs and artifact digests. Withhold the handoff until it agrees with the accepted Builds v6.23.2 and Tenants 8.2.4 delivery. |

## References

- Parent — [One Builds version and migration](../epic-cicd.md#requirements)
- Platform — [Adopting an owner release](https://github.com/Hexalith/Hexalith.Platform/blob/37be3517a6367c7fa91737a6d1e7edea191af2a4/eng/tuple-source-preparation.md#adopting-an-owner-release)
- Evidence — [Selected Platform publication and intake](../../../../specs/spec-cicd/evidence/23/tenants-v8-2-4-release-evidence.md#platform-and-parties)

## Notes

- Preserve the [started plan](story-qualify-platform-source-with-the-released-tenants-packages-plan.md) as history. Its 8.2.1 exception has expired. Verify existing work before any edit.
- High risk because a stale lock can select incompatible owner binaries. Compare the loaded owner assembly digests with the verified package members.
