---
title: 'Resolve Tenants release CodeQL blockers'
type: bugfix
ticket: 316
created: '2026-12-19'
status: built
baseline_revision: '1422c95fff3cac3f957390f4034b37af1db4a8f3'
route: oneshot
route_source: auto
risk: high
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-resolve-parties-release-codeql-alerts-plan.md
  - setup/Hexalith.Tenants.yml
  - docs/nightly.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** R14

[Tenants release attempt 1](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50457871585/attempts/1) reported 17 distinct blockers across three jobs. Reconcile the reports against authenticated instances and analyzed source. Require an owner, correction and targeted result for each confirmed defect. Any proposed false positive requires individual query evidence, a check and a dated maintainer decision before dismissal.

Hold the candidate while any blocker lacks a supported disposition. Preserve all three release-only categories, query scope and thresholds. Keep [CI qualification](story-qualify-tenants-main-ci-for-release.md) separate. [Story 1.317](story-release-tenants-with-the-corrected-stream-proof.md) requires fresh hosted CI on the integrated revision and all three processed checks in the normal release.

</frozen-after-approval>

## Implementation Notes

The three reports share one existing gate. Reuse its results in a single [Tenants evidence record](../../../../specs/spec-cicd/evidence/23/tenants-codeql-triage.md). The scope of product edits depends on the individual alert records.

On 2026-12-19 the three job logs matched the recorded digests and each listed #4 through #20. The Builds gate checks open main alerts across release categories. The CiCd agent could read the job logs but received HTTP 403 for individual and list requests to code scanning. All 17 dispositions remain outstanding. Hold the candidate pending authenticated records.

The maintainer then authorized one read-only main alert request. All 17 instances matched the release revision. See the [per-alert decisions](../../../../specs/spec-cicd/evidence/23/tenants-codeql-triage.md#dispositions). Tenants commit `df4260ab5334f5e2f7a8ca226194ac20d33debea` limits browser fixture choices, sets the HTTPS fixture minimum, syncs the two parser copies, retires previously archived replay code and strengthens catalog mask checks. The maintainer accepted #16 for the hosted runner only on 2026-12-19. GitHub dismissal remains pending. Added the combined-candidate handoff to story 1.317. No push or workflow dispatch.

Review correction `34ef0325f334b433d844149ff91e2d59fe154e03` is the Tenants handoff head. A local Git merge simulation against concurrent Tenants main `3508e4a09c2851b500292c4529772c2e8635ee43` produced tree `1b0b5b1a3267164c374b856587415296d1e99704` without conflicts. The branches remain separate. Only a fresh integrated run can qualify that source.

Tenants main advanced to that simulated base during verification. The local combined branch `fix/tenants-release-316-combined` now carries commit `93692246d428f9835b190537845e1b9931c4b8d6` on freshly fetched main. Use this combined commit for handoff. Its tree equals the simulation and the entire patch matches the reviewed changes byte for byte.

The combined candidate passed the standalone Builds check with 9,396 successes and zero skips. A later independent local Tenants commit covers the same alerts and conflicts in four files. The [release handoff](../../../../specs/spec-cicd/evidence/23/tenants-codeql-triage.md#release-handoff) records the exact revisions. Do not combine the two implementations without reconciling and retesting them.

On 2026-12-19 GitHub confirmed that `jpiquot` dismissed [Tenants alert #16](https://github.com/Hexalith/Hexalith.Tenants/security/code-scanning/16) as a false positive at `09:05:42Z`. This completes the pending disposition for the hosted runner. The release still requires fresh checks.

## Plan Change Log

## Review Triage Log

Quick review found one high-impact issue, patched. Removing the old SemVer expression broke the installed setup import and manifest metadata check. Reproduced the import failure, switched both callers to the canonical parser API, preserved local setup behavior and verified setup status, offline startup, pinned refs and manifest validation. No deferred findings.

## Verification

- Match attempt, dispatch commit, Builds revision, job IDs, category names, log digests and blocking ID sets to [story 1.316](story-resolve-tenants-release-codeql-blockers.md).
- Check every original and subsequent blocker against its authenticated link, rule, severity, category, location, source revision and owner. Keep unreadable or mismatched instances unresolved.
- For each correction verify its commit and focused regression results. Require the module's standalone Builds check before a push. For any proposed dismissal verify the individual maintainer decision and supporting evidence.
