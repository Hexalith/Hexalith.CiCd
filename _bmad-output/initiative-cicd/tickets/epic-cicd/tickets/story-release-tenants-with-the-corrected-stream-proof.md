---
id: 317
type: story
title: "Release Tenants with the corrected stream proof"
parent: epic-cicd
covers: [R12, R13, R14, R16]
context:
  - _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-migrate-tenants-plan.md
  - _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-qualify-tenants-main-ci-for-release-plan.md
  - _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-resolve-parties-release-codeql-alerts-plan.md
  - _bmad-output/specs/spec-cicd/evidence/23/tenants-codeql-triage.md
  - docs/nightly.md
after: [315, 316]
refined: true
hitl: true
risk: high
---

# Release Tenants with the corrected stream proof

## Description

The maintainer completes all non-switch Tenants AD-21 pass-2 safeguards with publication disabled before a central rehearsal. After green main CI, CodeQL remediation, and a passing rehearsal, the maintainer authorizes publication so the Builds owner receives verified packages and images from an immutable Tenants release.

## Requirements

- **R16** WHEN preparing Tenants for rehearsal, the maintainer shall verify all non-switch AD-21 pass-2 safeguards with publication disabled.
- **R12** IF release authority or eligibility is unverified, THEN the maintainer shall withhold publication.
- **R12** WHEN approving the release candidate, the release owner shall confirm green hosted push CI on that exact main commit.
- **R13** WHEN considering publication, the maintainer shall first verify a passing central Tenants rehearsal with publication disabled.
- **R13** WHEN Tenants is eligible, the central Nightly shall dispatch the delivered Tenants release workflow.
- **R14** WHEN analyzing the release, each configured CodeQL job shall pass its processed-alert check.
- **R12** WHEN handing off to Builds, the release owner shall identify an immutable Tenants release containing the SDK-issued stream proof.
- **R12** IF the release outcome is disabled, nothing, unfinalized, or stale-source, THEN the release owner shall hold Builds catalog intake.
- **R13** WHEN the immutable release completes, the release owner shall record a passing Nightly acceptance receipt covering the exact dispatch scan.

## Invariants & Boundaries

- Must not change: Tenants' three release-only CodeQL categories (`python`, `javascript-typescript`, `csharp`), query scope, and high/critical blocking thresholds; unrelated live consumers of `hexalith-legacy-publish` (such as Parties and EventStore); independent per-module release semantics (no release cascade).
- Must not accept: A `disabled`, `nothing`, unfinalized draft, or stale-source outcome as Builds catalog intake, or publication without separate maintainer authorization after the passing rehearsal.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| R12 | [CI qualification](story-qualify-tenants-main-ci-for-release.md) plus [CodeQL dispositions](story-resolve-tenants-release-codeql-blockers.md) on current Tenants `main` | Green hosted push CI on the exact `main` commit against the delivered `v6.22.1` render, with bound EventStore SDK stream-read proof, five validated package archives, consumers, and accepted delivery. | Hosted CI run, artifact digests, and `delivered/Hexalith.Tenants` check |
| R16, R12 | Upfront [AD-21 pass-2 safeguards](story-migrate-tenants-plan.md#tasks--acceptance) before rehearsal | Maintainer confirms immutable releases enabled, `hexalith-release` environment `main`-only with scoped Zot push identity, legacy NuGet policies `18796` and `18797` deleted (leaving sole policy `27252`), Tenants removed from org `HEXALITH_ZOT_USERNAME`/`HEXALITH_ZOT_API_KEY`, `tenants`/`tenants-api` (`+ /**`) write grants stripped from `hexalith-legacy-publish` (preserving unrelated consumers), and `HEXALITH_RELEASE_PUBLISH_ENABLED=false`. | Maintainer verification receipt |
| R13, R14 | Central main `nightly.yml` rehearsal (`qualify-bump=false`, switch `false`, idle Nightly and Delivery queues) | Eligible dispatch with accepted callers and immutable releases confirmed, three passing processed CodeQL checks (`python`, `javascript-typescript`, `csharp`), passing folded-snapshot `nightly` hook, and `disabled` release outcome. If red, keep switch `false` and return failures to owners. | Nightly dispatch/wait artifacts and Tenants release run logs |
| R12, R13, R14 | Separate maintainer publish authorization (`HEXALITH_RELEASE_PUBLISH_ENABLED=true`) and central main `nightly.yml` (`qualify-bump=false`, idle Nightly and Delivery queues) | Correlated dispatch and release attempts, green nightly hook, all three CodeQL uploads with zero open high/critical alerts, audited payload, and final immutable release with recorded tag, peeled source, version, package identities, and image digests proving the stream-proof fix (including when completing an older draft). | Nightly artifacts, release run logs, and immutable GitHub release readback |
| R12 | `disabled`, `nothing`, unfinalized draft, or stale source | Hold Builds catalog intake; none supplies the required corrected release. | Negative handoff check against peeled tag and release outcome |
| R13, R16 | Successful immutable release plus independent `scan.yml` on CiCd `main` started after the Nightly attempt | First qualifying scan row for the exact dispatch SHA and passing `tools/nightly_acceptance.py --run <id> --module Hexalith.Tenants` receipt returned to Story 1.23 separately from Story 1.318 catalog intake. | `tools/nightly_acceptance.py` exit 0 receipt |

Verify: Confirm green hosted push CI on current Tenants `main`, maintainer evidence for all non-switch AD-21 pass-2 safeguards, a passing disabled rehearsal Nightly (`qualify-bump=false`), a passing publishing Nightly (`HEXALITH_RELEASE_PUBLISH_ENABLED=true`) producing an immutable release whose peeled tag contains the stream-proof fix, and a passing `tools/nightly_acceptance.py` receipt covering the exact dispatch SHA.

## References

- parent — [Release and migration](../epic-cicd.md#requirements) and [cross-ticket decisions](../epic-cicd.md#notes)
- architecture — [Architecture spine (AD-16, AD-17, AD-18, AD-21)](../../../architecture-cicd-2026-11-07/architecture-cicd-2026-11-07.md)
- evidence — [Tenants CodeQL release handoff](../../../../specs/spec-cicd/evidence/23/tenants-codeql-triage.md#release-handoff)
- evidence — [Tenants 1.315 CI and EventStore root cause](story-qualify-tenants-main-ci-for-release-plan.md#qualification-verdict-and-release-handoff)
- evidence — [Stream proof discrepancy](story-resolve-parties-release-codeql-alerts-plan.md#synthetic-tenant-preparation) and [remaining gates](story-resolve-parties-release-codeql-alerts-plan.md#remaining-release-gates)
- checklist — [Tenants AD-21 pass-2 tasks](story-migrate-tenants-plan.md#tasks--acceptance)
- runbook — [Nightly acceptance](../../../../../docs/nightly.md#testing-on-demand) and [duplicate scan](../../../../../docs/duplicate-scan.md)

## Notes

- High risk because releases are immutable. Cross-check the package and container source identities against the peeled tag before selecting the version for Builds catalog intake.
- Reconciled Tenants `main` handoff (2026-12-19; supersedes earlier local branches `df4260ab`, `34ef0325`, `93692246`, `e1f4f3f7`, and pre-PR-#95 notes — do not re-apply them): `261d1143d69d8e4283b78116f0f5207ac0921165` (CodeQL fixes; hosted CI [run 50469675291](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50469675291) passed), GitHub dismissal of alert `#16` by `jpiquot` (`2026-12-19T09:05:42Z`), [PR #94](https://github.com/Hexalith/Hexalith.Tenants/pull/94) (`4badf959872d07b1d6fb83f4091bdaa7ca5baec6`, `BUG-06` notes blob `077a9f46b9da155cf4f137dd1c25d6190c0e9ea9`), [PR #95](https://github.com/Hexalith/Hexalith.Tenants/pull/95) (`589e49e03dfd7ccaede2b7ad2059a7bc8e5557d4`, `#4`–`#6` regression checks; PR CI [run 50476436191](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50476436191) passed), `4a599b0339ef22b1f0db56682072af4d4c63f4af` (CI [run 50478514841](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50478514841) cancelled on PR #96 merge), [PR #96](https://github.com/Hexalith/Hexalith.Tenants/pull/96) (`75b03e1b34403e97f5cf4b92560783bcff2bc62d`, CI [run 50479241460](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50479241460) failed Stage 1 guard on merge subject), and delivery commit `a64062730c1a521cd36c6fbcc87bdf56284855e5` (from CiCd `3d6b34372186124ef1e0e25d86c622ec2e2c80c8`, hosted CI [run 50484106967](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50484106967) in progress) are on Tenants `main`. Story 1.315 stays in `review` until green hosted push CI completes on current Tenants `main`.
- Baseline readback (2026-12-19): the [release identity job](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50457871585/job/155690424803) reported publishing disabled (log SHA-256 `47d19b8767885cb27d2ba6920164bba75a5e3ce1d1f6637eaa2c4db3b0cd71a4`), and direct CiCd-agent reads of immutability and the switch returned HTTP 403; maintainer verification during Pass 2 establishes current values.
- Decision (2026-12-19): Execute all non-switch AD-21 pass-2 safeguards in one upfront maintainer pass (immutable releases ON, `hexalith-release` `main`-only with scoped Zot push identity, delete legacy NuGet policies `18796` and `18797` leaving sole policy `27252`, remove Tenants from org `HEXALITH_ZOT_USERNAME`/`HEXALITH_ZOT_API_KEY`, strip `tenants`/`tenants-api` (`+ /**`) write grants from `hexalith-legacy-publish`) while keeping `HEXALITH_RELEASE_PUBLISH_ENABLED=false` for the central rehearsal, then flip to `true` only after the rehearsal passes and separate release authorization is granted.
- Cross-ticket decisions recorded in [epic-cicd.md](../epic-cicd.md#notes) (2026-12-19): accept the external `Hexalith.EventStore.ServiceDefaults` `7.2.0` cold-start `AllowsRequestDiagnostic` logging race for this Tenants release cohort (tracking the EventStore fix separately across 1.317–1.320), keep Story 1.315 in `review` until green hosted push CI completes on current Tenants `main` (`a6406273`, run `50484106967` or successor), and mark Story 1.316 `done`.
