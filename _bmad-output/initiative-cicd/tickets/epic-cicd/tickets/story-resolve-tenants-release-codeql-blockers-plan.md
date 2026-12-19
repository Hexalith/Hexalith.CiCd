---
title: 'Resolve Tenants release CodeQL blockers'
type: bugfix
ticket: 316
created: '2026-12-19'
status: built
baseline_revision: '645a079d4c6f626a9b421e4efd03b4ae949c1140'
route: oneshot
route_source: auto
risk: high
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 1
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

**Maintainer resolution (2026-12-19):** Adopt live Tenants `origin/main` commit `261d1143d69d8e4283b78116f0f5207ac0921165` (`fix(tenants): resolve open high CodeQL alerts blocking release`, atop Builds `v6.22.1` delivery `85e3da6467576bae5903807c2336cd95478421d0`) as the authoritative Story 1.316 remediation, superseding local branch `93692246d428f9835b190537845e1b9931c4b8d6`. Add committed focused regression tests for Alerts `#4`–`#5` (browser fixture query allowlist) and `#6` (Dapr HTTPS server TLS 1.2 minimum) on a fresh branch from `origin/main`, verify them and the standalone Builds `v6.22.1` check, and reconcile CiCd evidence and the Story 1.317 handoff.

</frozen-after-approval>

## Implementation Notes

The three reports share one existing gate. Reuse its results in a single [Tenants evidence record](../../../../specs/spec-cicd/evidence/23/tenants-codeql-triage.md). The scope of product edits depends on the individual alert records.

On 2026-12-19 the three job logs matched the recorded digests and each listed #4 through #20. The Builds gate checks open main alerts across release categories. The CiCd agent could read the job logs but received HTTP 403 for individual and list requests to code scanning. All 17 dispositions remain outstanding. Hold the candidate pending authenticated records.

The maintainer then authorized one read-only main alert request. All 17 instances matched the release revision. See the [per-alert decisions](../../../../specs/spec-cicd/evidence/23/tenants-codeql-triage.md#dispositions). Tenants commit `df4260ab5334f5e2f7a8ca226194ac20d33debea` limits browser fixture choices, sets the HTTPS fixture minimum, syncs the two parser copies, retires previously archived replay code and strengthens catalog mask checks. The maintainer accepted #16 for the hosted runner only on 2026-12-19. GitHub dismissal remains pending. Added the combined-candidate handoff to story 1.317. No push or workflow dispatch.

Review correction `34ef0325f334b433d844149ff91e2d59fe154e03` is the Tenants handoff head. A local Git merge simulation against concurrent Tenants main `3508e4a09c2851b500292c4529772c2e8635ee43` produced tree `1b0b5b1a3267164c374b856587415296d1e99704` without conflicts. The branches remain separate. Only a fresh integrated run can qualify that source.

Tenants main advanced to that simulated base during verification. The local combined branch `fix/tenants-release-316-combined` now carries commit `93692246d428f9835b190537845e1b9931c4b8d6` on freshly fetched main. Use this combined commit for handoff. Its tree equals the simulation and the entire patch matches the reviewed changes byte for byte.

The combined candidate passed the standalone Builds check with 9,396 successes and zero skips. A later independent local Tenants commit covers the same alerts and conflicts in four files. The [release handoff](../../../../specs/spec-cicd/evidence/23/tenants-codeql-triage.md#release-handoff) records the exact revisions. Do not combine the two implementations without reconciling and retesting them.

On 2026-12-19 GitHub confirmed that `jpiquot` dismissed [Tenants alert #16](https://github.com/Hexalith/Hexalith.Tenants/security/code-scanning/16) as a false positive at `09:05:42Z`. This completes the pending disposition for the hosted runner. The release still requires fresh checks.

Following Step 4 review pass 1, the maintainer selected live Tenants `origin/main` `261d1143d69d8e4283b78116f0f5207ac0921165` (atop Builds `v6.22.1` delivery `85e3da64`; hosted CI [run 50469675291](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50469675291) succeeded at `2026-12-19T10:08:27Z`) as authoritative, superseding `93692246`. Added committed focused regression checks for `#4`–`#5` (`tenants-focus-browser-validation.html` + `validate-tenants-focus-browser.sh`) and `#6` (`test_dapr_read_policy_evidence.py`) on fresh local branch `fix/tenants-release-codeql-316-tests`, patched the server-thread startup guard after pass-2 review to final commit `a646c6a3029de1503d21c27b1bafe658fa5691fe` (tree `7d3be606502162dd3be9792e84c523702e127974`). Verified red→green on both regression checks, 8/8 `test_source_catalog_profile.py`, `bmod_utils.py` SemVer/ReDoS (`<= 0.17 ms`), `GlobalAdministratorsPageTests` (355/355), `AuditAvailabilityStateTests` (74/74), Builds `v6.22.1` `guard_tools.Tools.lint_message` (log SHA-256 `e945963eda1defef44ab8f6016477ea8e27e8dac15a31fa41f2e4a021adb8bac`), `validate-story-gitlinks.py`, and standalone `python3 references/Hexalith.Builds/check.py` (0 failures, 0 skips, log SHA-256 `3e44288374e11b688ca5d979e84b1339854c8ad08d683160d3ca152dcdb0bc02`). Restored `#local-corrections` in [tenants-codeql-triage.md](../../../../specs/spec-cicd/evidence/23/tenants-codeql-triage.md), logged all four deferred findings in `deferred-work.md`, and appended a single superseding handoff note to story 1.317. At maintainer request, pushed `fix/tenants-release-codeql-316-tests` (`a646c6a3029de1503d21c27b1bafe658fa5691fe`) with the restricted `gh-module-agent` profile and opened [Tenants PR #95](https://github.com/Hexalith/Hexalith.Tenants/pull/95) against `main` (PR CI [run 50476436191](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50476436191)). Maintainer merged PR #95 at `2026-12-19T10:39:30Z` atop PR #94 (`4badf959872d07b1d6fb83f4091bdaa7ca5baec6`) as merge commit `589e49e03dfd7ccaede2b7ad2059a7bc8e5557d4`, tree `1f37c4566e722091d26a3f5ff0f3a5f965dd7a31` (identical diff to `a646c6a3`). Main push CI [run 50477324018](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50477324018) failed Stage 1 guard (`commitlint subject-empty, type-empty` on the GitHub merge commit message, log SHA-256 `829b97499c15662dbfd042fa1163309da91aa69f3d8e4e83e3c4c8f7d0c45178`). At maintainer request, added empty Conventional Commit `4a599b0339ef22b1f0db56682072af4d4c63f4af` (`test(tenants): qualify merged 1.315 and 1.316 main head`, preserving tree `1f37c4566e722091d26a3f5ff0f3a5f965dd7a31`), verified commitlint (log SHA-256 `b9de2c095967b7fc25b3a8efb7e22836d08b4671620a79a0971ae3b9d339b220`) and standalone Builds `v6.22.1` `check.py` (0 failures, 0 skips; log SHA-256 `e906551bae696cd4827d3bb96af5ec5093512819bde639e240c0f10c97704ade`), and pushed `589e49e0..4a599b03` to `Hexalith/Hexalith.Tenants` `main` via `gh-module-agent`; hosted `main` CI [run 50478514841](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50478514841) passed Stage 1 guard and is in progress for Story 1.317.

## Plan Change Log

- 2026-12-19 (loopback 1) — Triggered by Step 4 review findings: stale handoff `93692246` (parent `3508e4a0`, Builds `v6.22.0`) superseded on live Tenants `origin/main` by `261d1143`, contradictory Story 1.317 notes, missing committed regression tests for `#4`–`#6`, and non-ancestral pre-rebase `baseline_revision` (`1422c95f`). Amended `<frozen-after-approval>` with the maintainer's resolution adopting `261d1143` + focused `#4`–`#6` regression tests on a fresh `origin/main` branch, updated `baseline_revision` to rebased equivalent `645a079d4c6f626a9b421e4efd03b4ae949c1140`, and expanded `## Verification` to require red-then-green proof for `#4`–`#6` plus standalone `check.py` against Builds `v6.22.1`. KEEP: verified alert `#4`–`#20` source identities/digests, verified `#16` GitHub dismissal evidence (`2026-12-19T09:05:42Z`), non-rewritten git history, and separation from Story 1.315.

## Review Triage Log

Quick review found one high-impact issue, patched. Removing the old SemVer expression broke the installed setup import and manifest metadata check. Reproduced the import failure, switched both callers to the canonical parser API, preserved local setup behavior and verified setup status, offline startup, pinned refs and manifest validation. No deferred findings.

### Step 4 review pass 1 (2026-12-19)

| Finding | Verdict | Route | Evidence |
| --- | --- | --- | --- |
| Designated Tenants handoff `93692246` (`fix/tenants-release-316-combined`, parent `3508e4a0`, Builds `v6.22.0`) is stale and superseded on live `origin/main` by competing CodeQL commit `261d1143`. | High | Intent gap | Live `Hexalith/Hexalith.Tenants` `origin/main` advanced past `3508e4a0` through PR #92 (`21f808fe`), PR #93 (`27dadc25`), Builds `v6.22.1` delivery (`85e3da64`), and competing commit `261d1143d69d8e4283b78116f0f5207ac0921165` (hosted CI run `50469675291` in progress). `tenants-codeql-triage.md:68` still states GitHub `main` pointed to `3508e4a0`; choosing `261d1143` vs reconciling `93692246` onto `origin/main` requires maintainer resolution. |
| Story 1.317 handoff notes (`story-release-tenants-with-the-corrected-stream-proof.md:51-53`) list three conflicting commits (`df4260ab`, `34ef0325`, `93692246`), retain a stale `#16` pending-dismissal check, and omit `261d1143`. | Medium | Intent gap | Verified lines 51–53 still contradict `tenants-codeql-triage.md:60` (dismissal verified at `2026-12-19T09:05:42Z`) and omit live `origin/main` `261d1143`; grouped with the candidate-selection gap above (and ticket cleanup cannot be edited directly by `bmad-build`). |
| Missing committed focused regression tests for Alerts `#6` (`py/insecure-protocol`) and `#4`–`#5` (`js/xss`). | Medium | Bad plan | In both `93692246` and live `261d1143`, `qualify-dapr-read-retries.py` sets `sslctx.minimum_version = ssl.TLSVersion.TLSv1_2` with no committed test checking the TLS 1.2 floor (`test_dapr_read_policy_evidence.py` only AST-parses `report`), and `tenants-focus-browser-validation.html` has no committed test rejecting invalid query parameters (`validate-tenants-focus-browser.sh` passes only valid allowlisted names, and `tenants-codeql-triage.md:51` cites no log digest for the nine invalid-parameter checks). |
| Agent-executed dismissal (`PATCH`) of Tenants alert `#16` using the maintainer's personal `gh` profile (`tenants-codeql-triage.md:60`) exceeds AD-7's read-only `GET` exception. | Medium | Defer | Verified against `epic-cicd.md:217`, `architecture-cicd-2026-11-07.md:232`, and `enforcement.md:11`. Alert `#16`'s dismissal itself was maintainer-directed and verified on GitHub; reconciling AD-7 policy/spec wording or logging a standing exception edits specs/rules and routes to `defer`. |
| Orphaned pre-rebase `baseline_revision` (`1422c95f`) in 1.315/1.316 plans and unrelated `HEAD` commit `d9d45962` (`fix: g6 catalog`) bundling stories and `docs/proposals/tenants-ci-duration/*`. | Medium | Defer | `1422c95f` is non-ancestral after rebase onto `726c699c` (rebased equivalent `645a079d`). `d9d45962` was committed outside Story 1.316 with an inaccurate Conventional Commit subject and `docs/proposals/tenants-ci-duration/*` (which triggers `Shared` scope delivery under `enforcement.md:77` on push). |
| Story 1.315 plan (`story-qualify-tenants-main-ci-for-release-plan.md:55`) requires "all four branch targets at 100%" while Tenants configures three. | Medium | Defer | `setup/Hexalith.Tenants.yml:47-50` and `rendered/Hexalith.Tenants/.github/hexalith-ci.json:96-100` list three `branchTargets` (`TenantAggregate.cs`, `GlobalAdministratorsAggregate.cs`, `TenantAuditOwnership.cs`). Outside Story 1.316 (belongs to Story 1.315). |
| `docs/projects-g6-sdk.md:29-31` cites policy base `51073462`, whereas `tools/app-workflow-policy.json:3` records non-ancestral pre-squash commit `4206334e`. | Medium | Defer | `4206334e5edf7275bf03acd34387261f7923fc16` fails `git merge-base --is-ancestor` against `HEAD` (from squashed PR #32 `726c699c` on `origin/main`). Pre-existing and unrelated to Story 1.316. |

### Step 4 review pass 2 (2026-12-19)

| Finding | Verdict | Route | Evidence |
| --- | --- | --- | --- |
| Renaming `## Local corrections` in `tenants-codeql-triage.md:45` broke `#local-corrections` on line 53 of `story-release-tenants-with-the-corrected-stream-proof.md`, while lines 51–53 retain superseded notes ahead of line 54. | Medium | Patch | Restored `## Local corrections` in `tenants-codeql-triage.md` so `#local-corrections` resolves cleanly; `bmad-build` cannot directly edit ticket files, so line 54 explicitly supersedes lines 51–53 via `tickets.py note`. |
| Plan verification requires `tools/check_evidence.py`, which inspects committed `HEAD` only, and the loopback edits were not yet committed or checked. | Medium | Patch | Commit the Story 1.316 changes and verify `python3 -I tools/check_evidence.py` exits 0 on the committed `HEAD`. |
| Unrelated commit `d9d45962` (`fix: g6 catalog`) and `docs/proposals/tenants-ci-duration/*` (`Shared` scope delivery trigger without local `check_global.py`/`validate.py`; `README.md:18` cites orphaned `f162484b`). | Medium | Defer | Carried; unrelated to Story 1.316. Left working-tree `docs/proposals/tenants-ci-duration/README.md` untouched and appended entry to `deferred-work.md`. |
| AD-7 deviation on agent-executed personal-profile dismissal of `#16` and four Pass 1 deferred findings were not yet logged in `deferred-work.md`. | Medium | Defer | Carried; now that no loopback blocks exit, appended all four deferred entries (AD-7 deviation, `d9d45962`/proposals, Story 1.315 plan, and `tools/app-workflow-policy.json` `reviewed_revision`) to `deferred-work.md`. |
| Story 1.315 plan (`story-qualify-tenants-main-ci-for-release-plan.md:7,55`) has orphaned `baseline_revision` (`1422c95f`) and cites "four" branch targets instead of three. | Medium | Defer | Carried; outside Story 1.316. Logged in `deferred-work.md`. |
| Cleanup deadlock in `824423c4:tests/scripts/test_dapr_read_policy_evidence.py:108-128` if `thread.start()` raises before `serve_forever()` (`backend.shutdown()` blocks indefinitely). | Medium | Patch | Fixed to assign `thread` only after `server_thread.start()` succeeds, producing `a646c6a3029de1503d21c27b1bafe658fa5691fe` (blob `cb70dd5748ac48128a410337c2d4df3b464e2e94`); re-verified `#6` red→green, commitlint, gitlink check, and full standalone Builds `v6.22.1` `check.py` (0 failures, 0 skips). |

## Verification

- Match attempt, dispatch commit, Builds revision, job IDs, category names, log digests and blocking ID sets to [story 1.316](story-resolve-tenants-release-codeql-blockers.md).
- Check every original and subsequent blocker against its authenticated link, rule, severity, category, location, source revision and owner. Keep unreadable or mismatched instances unresolved.
- Verify `261d1143d69d8e4283b78116f0f5207ac0921165` on `origin/main` plus the follow-up regression-test commit on a fresh branch from `origin/main`: red-then-green focused tests for `#4`–`#5` (real Chromium rejection of untrusted `module`/`css`/`availabilityCss` query values in `validate-tenants-focus-browser.sh`) and `#6` (TLS 1.2 minimum enforcement and loopback TLS 1.2 handshake in `test_dapr_read_policy_evidence.py`), `scripts/tests/test_source_catalog_profile.py`, `bmod_utils.py` SemVer/ReDoS checks, commitlint, and standalone `python3 references/Hexalith.Builds/check.py` against delivered Builds `v6.22.1`.
- For any proposed dismissal verify the individual maintainer decision and supporting evidence, and run `tools/check_evidence.py` on the CiCd evidence changes.
