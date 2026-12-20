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

The maintainer confirms how Platform receives the owned Builds pin. Platform consumes the released catalog and supplies Parties with a qualified source revision and matching owner package lock.

## Requirements

- **R16** IF the owned pin needs updating, THEN the maintainer shall confirm an authorized delivery path before Platform preparation proceeds.
- **R6** WHEN selecting the delivered Builds release, Platform shall bind its pins to the exact release source.
- **R6** WHEN regenerating the owner lock, Platform shall resolve the Tenants packages from the committed catalog.
- **R16** WHEN handing off to Parties, the Platform owner shall provide a hosted main source publication for that locked revision.
- **R16** IF any owner identity differs from its verified input, THEN Platform shall reject the candidate.

## Verification

| Input | Evidence required |
| --- | --- |
| [8.2.3 catalog](story-deliver-the-builds-catalog-for-tenants-8-2-3.md) and [resumption checks](../epic-cicd.md#resuming-platform-source-qualification) | Check the published Builds CLI, release tuple, version range, gitlink and signed tool lock on the committed source. Check adoption against fresh main. The [Platform preparation approval](story-migrate-platform-plan.md#intent) requires unchanged owned bytes, modes and gitlink. If the pin differs, wait for an authorized update. Never edit it in product preparation. |
| Proposed push | Before adoption require all [exact-input checks](../../../../../docs/pre-adoption-publication.md#select-the-applicable-procedure) within the approved scope. After adoption require the normal standalone Builds check. Requalify changed inputs. |
| Committed pins | Verify the next commit regenerates the owner lock from those pins, including the recorded Parties closure. Check package signatures, registry hashes, Tenants version, current source binding and lock verification. |
| Hosted Platform main | Record the source revision, lock identities, successful source resolution, host evidence, current, base and extension suites, aggregate and source publication. Local graph validation alone leaves the handoff open. Give Parties the qualified published revision. |

## References

- Parent — [One Builds version and migration](../epic-cicd.md#requirements)
- Platform — [Adopting an owner release](https://github.com/Hexalith/Hexalith.Platform/blob/c23cf5e16eb95dd3ea358e5c02469d22b4c79dbd/eng/tuple-source-preparation.md#adopting-an-owner-release)
- Evidence — [Current source and intake baseline](../../../../specs/spec-cicd/evidence/23/tenants-v8-2-3-release-evidence.md#platform-baseline)

## Notes

- High risk because a stale lock can select incompatible owner binaries. Compare the loaded owner assembly digests with the verified package members.
