---
id: 317
type: story
title: "Release Tenants with the corrected stream proof"
parent: epic-cicd
covers: [R12, R13, R14, R16]
context: [_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-migrate-tenants-plan.md, _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-resolve-parties-release-codeql-alerts-plan.md, docs/nightly.md]
after: [315, 316]
refined: false
hitl: true
risk: high
---

# Release Tenants with the corrected stream proof

## Description

The maintainer confirms release authority and completes the Tenants migration safeguards. After CI and alert remediation, the Builds owner receives verified packages and images from an immutable Tenants release.

## Requirements

- **R16** WHEN preparing Tenants for release, the maintainer shall verify AD-21 pass 2 against the existing migration checklist.
- **R12** IF release authority or eligibility is unverified, THEN the maintainer shall withhold publication.
- **R12** WHEN approving the combined candidate, the release owner shall confirm green hosted CI on that exact source.
- **R13** WHEN considering publication, the maintainer shall first verify a passing Tenants rehearsal with publication disabled.
- **R13** WHEN Tenants is eligible, the central Nightly shall dispatch the delivered Tenants release workflow.
- **R14** WHEN analyzing the release, each configured CodeQL job shall pass its processed-alert check.
- **R12** WHEN handing off to Builds, the owner shall identify an immutable Tenants release containing the SDK-issued stream proof.

## Verification

| Input | Evidence required |
| --- | --- |
| [CI and P1 verdict](story-qualify-tenants-main-ci-for-release.md) plus [alert dispositions](story-resolve-tenants-release-codeql-blockers.md) | Recheck the integrated head after any correction. Check the bound stream-read proof against the delivered EventStore SDK, the five package archives, consumers and accepted delivery. |
| [Tenants rehearsal](story-migrate-tenants-plan.md#tasks--acceptance) | Verify accepted callers, immutable releases enabled and `HEXALITH_RELEASE_PUBLISH_ENABLED=false`. Require an eligible central main Nightly with `qualify-bump=false`, three passing processed checks and a passing folded-snapshot performance hook. Other modules can release during this run. If it fails, keep Tenants disabled and return failures to their owners. |
| [Pass 2](story-migrate-tenants-plan.md#tasks--acceptance) | Obtain maintainer evidence of immutable releases, main-only release environment, sole scoped NuGet policy, scoped registry rights and removal of Tenants' legacy grants. Preserve unrelated consumers. Require separate release authorization before enabling publication. Verify the switch is exactly `true`. |
| Scheduled or authorized main Nightly with `qualify-bump=false` | Correlate dispatch and release attempts, green nightly hook, Python, JavaScript/TypeScript and C# uploads with zero blocking findings, audited payload and final immutable release. Record tag, peeled source, version, package identities and image digests. Verify the released source contains the correction even when completing an older draft. |
| Disabled, nothing to release, unfinalized draft or stale source | Hold catalog intake. None supplies the required corrected release. |
| Successful release | Return the publishing dispatch, first qualifying independent scan row for the exact dispatch SHA and Nightly acceptance receipt to the Tenants migration. Track that verdict separately from catalog intake. |

## References

- Parent — [Release and migration](../epic-cicd.md#requirements)
- Evidence — [Stream proof discrepancy](story-resolve-parties-release-codeql-alerts-plan.md#synthetic-tenant-preparation) and [remaining gates](story-resolve-parties-release-codeql-alerts-plan.md#remaining-release-gates)
- Runbook — [Nightly acceptance](../../../../../docs/nightly.md#testing-on-demand)

## Notes

- On December 19 the [release identity job](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50457871585/job/155690424803) reported publishing disabled. Log SHA-256 `47d19b8767885cb27d2ba6920164bba75a5e3ce1d1f6637eaa2c4db3b0cd71a4`. Direct reads of immutability and the switch returned HTTP 403. Current values remain unverified.
- High risk because releases are immutable. Cross-check the package and container source identities against the peeled tag before selecting the version.
- For 1.316 integrate Tenants candidate df4260ab5334f5e2f7a8ca226194ac20d33debea with 1.315. Confirm the maintainer has resolved the GitHub state of #16 under the [hosted-only decision](../../../../specs/spec-cicd/evidence/23/tenants-codeql-triage.md#maintainer-decision-for-16) before the rehearsal.
- Use the reviewed 1.316 branch tip 34ef0325f334b433d844149ff91e2d59fe154e03 for integration. It includes the preceding correction and updates the installed parser callers.
- Tenants main advanced to 3508e4a09c2851b500292c4529772c2e8635ee43. The [combined handoff](../../../../specs/spec-cicd/evidence/23/tenants-codeql-triage.md#local-corrections) is 93692246d428f9835b190537845e1b9931c4b8d6 on fix/tenants-release-316-combined. It already includes both earlier 1.316 commits. Do not apply them again.
- Supersedes prior 1.316 notes (df4260ab, 34ef0325, 93692246, and pending #16): live Tenants origin/main 261d1143d69d8e4283b78116f0f5207ac0921165 (Builds v6.22.1, hosted CI 50469675291 passed) is authoritative, alert #16 is dismissed on GitHub (2026-12-19T09:05:42Z), and local branch fix/tenants-release-codeql-316-tests (a646c6a3029de1503d21c27b1bafe658fa5691fe) adds verified #4-#6 regression checks (Builds check.py passed) pending push/PR and fresh hosted CI + release CodeQL checks; see [Tenants evidence](../../../../specs/spec-cicd/evidence/23/tenants-codeql-triage.md#release-handoff).
