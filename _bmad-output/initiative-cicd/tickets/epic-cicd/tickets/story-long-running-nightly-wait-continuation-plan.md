---
title: '29-3: Long-running nightly wait continuation'
type: "feature"
created: '2026-12-03'
status: "done"
route: 'dispatch'
review_loop_iteration: 0
context: []
baseline_commit: '4a649b50a90247e18f9f2360fdaa7ce2dc0c99a1'
ticket: 293
v6_key: "29-3"
baseline_revision: "4a649b50a90247e18f9f2360fdaa7ce2dc0c99a1"
---

## Migrated acceptance contract

Ticket requirement trace — R5, R13. This is the v7 mapping of the original scope, not new verification evidence.

Extend the central nightly wait controller, workflow and docs to cover a module's configured nightlyTimeoutMinutes (up to 360 minutes) plus subsequent version, build and publication stages without exceeding GitHub's 6-hour job limit or reusing stale tokens, while preserving the 45-minute default and existing behavior for all other modules (R5, R13; AD-7, AD-18).

Original v6 acceptance and handoff (story 29-3)

Implement the remaining CiCd items 4-5 of _bmad-output/implementation-artifacts/prerequisite-19-long-running-nightly-hooks.md (items 1-3 already shipped in Builds v6.1.0 and CiCd render). Per _bmad-output/specs/spec-cicd/evidence/19/blockers-20261118.json, begin implementation only after the maintainer decides ChatBot's product scope (EventStore 5 net11.0 retarget and atomic participation). Work in tools/nightly.py, tools/nightly_runtime.py, .github/workflows/nightly.yml, docs/nightly.md, setup/README.md, their tests, and if a new cicd-app continuation job is added, docs/cicd-app-inventory.md and tools/app-workflow-policy.json (AD-7). Preserve fresh scoped App mints under 50 minutes, exact run/attempt correlation, cancellation, truthful timeouts and final verdicts; test boundaries with simulated clocks without multi-hour sleeps.


<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Central `nightly.yml` waits once, for 300 minutes, inside a single 330-minute `wait` job. A module whose release hook is allowed `nightlyTimeoutMinutes` up to 360 (ChatBot needs 360) cannot finish that hook and its later version, build, draft and outcome jobs before the wait expires. This blocks story 19 (`prerequisite-19-long-running-nightly-hooks.md` items 4–5).

**Approach:** Record each dispatched module's configured hook allowance, then derive the aggregate wait deadline from it. Without an override the deadline stays at 300 minutes. When the deadline is longer, continue polling in a bounded continuation wait job that uses the same authenticated handoff and fresh 40-minute poll mints. Document how the hook allowance relates to the wait deadline (CAP-5, CAP-13; AD-7, AD-18).

## Boundaries & Constraints

**Always:**
- Keep the 45-minute hook default and today's 300-minute aggregate wait when no dispatched module overrides it.
- Keep every job under GitHub's 6-hour limit. Mint a new, read-only Actions token, scoped to the pending dispatched repositories, for each poll slice. Record mint epochs before the mint. Use every token within 50 minutes.
- Never fall back to an older token.
- Keep exact run/attempt correlation, cancellation handling, truthful "unfinished at wait deadline" failures and final verdicts for every module.
- Only the first wait job sets `wait.started` and `wait.deadline`. Continuations inherit them.
- Read allowances only from the delivered, byte-verified render. Fail eligibility, before any dispatch, when a value is unreadable or out of range.
- Test the boundaries with the existing simulated clocks. No real multi-hour sleeps.
- Update the App workflow policy and inventory by hand to match.

**Human decision, 2026-12-03:** Only the hook extends the wait. Horizon = `300 + max(0, max dispatched hookMinutes − 45)` minutes, at most 615, so exactly one continuation wait job (two wait jobs in total). `releaseTimeoutMinutes` does not extend the wait; a longer build that misses the deadline fails truthfully.

**Never:**
- Raise any module's hook timeout, or change the Builds release contract or `builds-version`.
- Add another scheduler or a new trigger.
- Reuse a handoff from another run, phase or attempt.
- Regenerate `*.py.lock`, edit `rendered/**`, skip tests, or set `ZIZMOR_OFFLINE`.
- Register or adopt ChatBot. That is story 19.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Default modules | No dispatched module sets `nightlyTimeoutMinutes` | Deadline is `started + 300 min`. The continuation job mints nothing and passes the state through unchanged. Verdicts are unchanged. | N/A |
| Long hook | One dispatched module sets 360 | Deadline is `started + (300 + 360 − 45) min`. Polling continues in the continuation job with fresh mints until that module completes or the deadline passes. | N/A |
| Deadline passes | The long run is still in progress at the deadline | Finalize records "release unfinished at wait deadline". Publish-ready gives verdict `fail`. Sibling modules keep their verdicts. | Night fails |
| Invalid allowance | Delivered `hexalith-ci.json` holds 0, 361, `true`, a string or a float | That module's eligibility fails and it is not dispatched. Other modules proceed. | Recorded on the row |
| Not adopted, or Builds | No `delivered/<Repo>` ref, or the Builds target | Allowance recorded as 45. It never extends the deadline. | N/A |
| Cancelled | Run cancelled during either wait job | Operations are suppressed and finalize records the cancellation. No mint happens after cancellation. | Night fails |
| Bad handoff | Continuation artifact is missing, foreign or invalid | Conservative failed state. No poll mint. | Night fails |

</frozen-after-approval>

## Code Map

- `tools/nightly.py`
  - `SECONDS` (L24) and `PHASES`/argparse: phase names and controller budgets.
  - `initialize` L153-154: sets the fixed `300 * 60` deadline.
  - `select` L289-334: already opens `cicd.git` at `deliveredSha`. Read `rendered/<Repo>/.github/hexalith-ci.json` there. Only `.github/hexalith-ci.json` existence is checked today, at L318.
  - `handoff` L116-125: artifact name `hexalith-nightly-{predecessor}-{attempt}`.
  - `permit` L209-212 and `poll` L424-496: reuse unchanged for continuation slices.
  - `finalize` L525-529.
- `tools/nightly_runtime.py`
  - `ROW_KEYS`/`STATE_KEYS` L770.
  - `validate_state` L778-861: it hard-checks `deadline == started + 300*60` (L854). Recompute the deadline from the row allowances instead.
  - The allowed artifact members are near L643.
  - `Budget` L122-155 must not change.
- `tools/nightly_acceptance.py` L64-74: a mirrored copy of `ROW_KEYS`/`STATE_KEYS`/`ROW_VALUES`. Keep it identical.
- `.github/workflows/nightly.yml`:
  - `wait` L649-938 has 9 permit/mint/poll slices, then finalize and upload of `hexalith-nightly-wait-<attempt>`.
  - `publish-ready` L940 has `needs: wait` and reads `needs.wait.outputs.artifact_id`.
  - Copy the `wait` job shape for the continuation.
- Builds `release.yml` order: `resolve` → `codeql` ‖ `nightly-hook` (N) → `version` 15 → `build` (`release-timeout-minutes`, 45) → `draft` 15 → `outcome` 5. Read it at the `builds-version` tag (`v6.13.0`). The local Builds checkout is behind, so fetch the tag first.
- Tests:
  - `tools/tests/test_nightly_workflow.py`: L465 asserts deadline 18000 and at least 8 polls. L481 checks timeouts. L1029 has the exact job-timeout map. L160 checks mint scopes. L519 tests cancellation.
  - `tools/tests/test_nightly.py`: L449-485 slice edges. L739 deadline across slices.
  - `tools/tests/test_nightly_runtime.py` L905-913 and `tools/tests/nightly_publish_cases.py:665`: the 19000 deadline.
  - `tools/tests/test_nightly_acceptance.py`.
  - `tools/tests/nightly_support.py` L110-127 supplies the fake clock.
- Policy:
  - `tools/app-workflow-policy.json`, under `workflows[".github/workflows/nightly.yml"]`: job `boundary`, `tokens`, `context_steps`, `selector_sources` hashes and bounds, `reviewed_revision`.
  - `docs/cicd-app-inventory.md` L3-17: the mint table, currently 78 mints and 10 jobs.
- Docs:
  - `docs/nightly.md`: L36-38 "one five-hour deadline", L61-66 nine slices, L76-79 job limits. L274 says dispatch is 105 minutes but it is actually 180; fix it.
  - `setup/README.md` L126-131.

## Tasks & Acceptance

**Execution:**
- [x] `tools/nightly_runtime.py`, `tools/nightly_acceptance.py` -- Add a row key `hookMinutes` (int 1–360, default 45). Validate the wait deadline as `started` plus the horizon derived from the dispatched rows. Keep the mirror identical. -- This gives a closed, recomputable handoff contract.
- [x] `tools/nightly.py` -- In `select`, record each eligible module's allowance from its delivered render, failing eligibility on invalid values. Compute the horizon in the first wait job. Add a continuation wait phase that re-validates the predecessor handoff, inherits `wait`, and polls only while targets are pending and the deadline has not passed. -- This stretches the wait beyond one job.
- [x] `.github/workflows/nightly.yml` -- Add one continuation wait job, 330 minutes with 9 slices, mirroring `wait`'s permissions, environment, mint step and pinned actions. Chain the artifacts, and point `publish-ready` at the last wait job. -- Bounded jobs and fresh scoped mints.
- [x] `tools/tests/test_nightly*.py`, `nightly_publish_cases.py`, `test_nightly_acceptance.py` -- Cover every matrix row. Check the simulated-clock cases: the 615-minute run finishes within the job limits, every poll is less than 3000 s after its mint, and default runs produce no continuation mint. Update the pinned values. -- Proof without sleeps.
- [x] `tools/app-workflow-policy.json`, `docs/cicd-app-inventory.md` -- Record the new job boundary, tokens, steps, selector hashes and reviewed revision by hand. -- AD-7 inventory.
- [x] `docs/nightly.md`, `setup/README.md`, `_bmad-output/implementation-artifacts/prerequisite-19-long-running-nightly-hooks.md` -- Explain the allowance-to-horizon rule, the continuation and the job limits. Fix the 105→180 statement. Mark items 4–5 implemented, but not shipped until merged to `main`. -- Docs match behavior.

**Acceptance Criteria:**
- Given the current registry, when rendered and checked, then `tools/render.py --check` reports no `rendered/` change and global checks pass.
- Given any wait configuration, when a nightly runs, then no job exceeds 360 minutes and no poll uses a token minted more than 50 minutes earlier.

## Implementation Notes

- 2026-12-03: Implemented locally in commit `94af83a4` (on top of `4a649b50`). Added `hookMinutes` and recomputed `wait_horizon` in `tools/nightly_runtime.py` and mirrored `ROW_KEYS` in `tools/nightly_acceptance.py`; added `wait-continuation` phase and `WAIT_JOB_POLL_SECONDS` (310 min) in `tools/nightly.py`; added `wait-continuation` job in `.github/workflows/nightly.yml`; updated `tools/app-workflow-policy.json`, `docs/cicd-app-inventory.md`, `docs/nightly.md`, `setup/README.md`, `prerequisite-19-long-running-nightly-hooks.md`, and the nightly/acceptance/inventory test suites.
- 2026-12-03: Applied review patches across `docs/nightly.md`, `docs/cicd-app-inventory.md`, `tools/nightly_acceptance.py`, and the nightly/acceptance/workflow test suites. Re-verified `test_nightly` (75), `test_nightly_runtime` (45), `test_nightly_acceptance` (69), `test_nightly_workflow` (36), `test_app_inventory` (21), and `check_app_inventory.py` (7 workflows, 11 jobs, 87 tokens) with zero skips. Full `check_global.py` with a read-only GitHub token and `test_scan.py` remain required before pushing to `main`.

## Spec Change Log

## Review Triage Log

- BH-1 (`docs/nightly.md`, `tools/nightly.py` — continuation window after early first-job stop): `low` → `patch`. `wait_limit` must stay capped at `budget.started + 310m` to stay under GitHub's 330m/6h job timeout, and 2+ failed mints already fail the night via `state["errors"]` while `UNFINISHED` truthfully says "or interrupted wait"; however `docs/nightly.md` overstates "always reaches the 615-minute maximum" without qualifying the full first-job window / one-failed-mint tolerance.
- BH-2 (`docs/nightly.md`, `docs/cicd-app-inventory.md`, `tools/nightly.py` — default-horizon continuation minting claim): `medium` → `patch`. `permit()` allows continuation mints whenever pending targets remain before `wait_limit`, which includes an interrupted default-horizon wait; `docs/cicd-app-inventory.md` ("only when a dispatched hook allowance extends it") and `docs/nightly.md` overstate a restriction that `permit()` does not enforce (unlike `tools/app-workflow-policy.json`, which states the exact rule).
- BH-3 (`tools/nightly_runtime.py` — recomputed deadline vs mutating `dispatch`/`hookMinutes`): `false` → rejected. `state["wait"]["deadline"]` is stored, no post-dispatch code mutates `dispatch` or `hookMinutes`, and recomputing the horizon in `validate_state` is the intentional tamper-evident handoff contract.
- BH-4 (`tools/nightly_runtime.py`, `tools/nightly_acceptance.py` — `hookMinutes` contract on `eligibility: "failed"` and acceptance parity): `low` → `patch` (acceptance parity part only). Allowing 1–360 on `eligibility == "failed"` in `validate_state` is required because `dispatch_target` sets `eligibility="failed"` after `select()` has already recorded `hookMinutes` when the immutable-releases check fails; however `nightly_acceptance.row_problems` omits the `Builds`/`pending`/`not-adopted` == 45 check.
- BH-5 (`tools/nightly.py` — live `.github/hexalith-ci.json` existence-only check): `false` → rejected. `nightly-timeout-minutes` is baked into `.github/workflows/release.yml` (`templates/.github/workflows/release.yml.j2:24-26`), which `select()` byte-compares against `deliveredSha`; a drifted live `hexalith-ci.json` cannot change the running hook timeout.
- BH-6 (`tools/tests/test_nightly.py` — delivered render vs newer undelivered CiCd HEAD render): `low` → `patch`. `select()` reads `cicd.blob(accepted, ...)`, so the code is right, but `Workspace.allowances()` advances both `delivered/<Repo>` and `HEAD` together; no test pins that an older delivered render wins over a newer undelivered CiCd `HEAD` render or drifted live config.
- BH-7 (`tools/tests/test_nightly_workflow.py` — mint failure inside `wait-continuation`): `low` → `patch`. `poll()` mint failure is tested on `poll_02_token`, but no test exercises `continue_02_token` failing in `wait-continuation` to verify its YAML step wiring and single-mint-failure resilience across the 615-minute horizon.
- BH-8 (untracked story record and sprint-status): `false` → rejected (and excluded as an edit to this build's spec). The build is still in step 4 (`in-review`) before final presentation/commit, and this repository has no `sprint-status.yaml`.
- BH-9 (`tools/app-workflow-policy.json` — `reviewed_revision` points to base commit `4a649b50`): `false` → rejected. `docs/cicd-app-inventory.md:98` explicitly defines `reviewed_revision` as the source reviewed before the policy update (matching prior policy commit `9690a9a5`; a Git commit cannot embed its own SHA).
- BH-10 (`tools/scan.py` — duplicate-scan impact of continuation YAML): `false` → rejected. `tools/scan.py` scans only registered module repositories from `rt.registry(trusted, revision)`, never `Hexalith.CiCd`'s own `.github/workflows/nightly.yml`.
- BH-11 (`tools/tests/test_nightly.py` — duplicated `fixture` and unbound `NightlyControllerTests.dispatch` call): `low` → `patch`. `WaitContinuationTests.fixture` duplicates `NightlyControllerTests.fixture` verbatim and calls an unbound method on a sibling `TestCase` subclass, risking setup divergence.
- BH-12 (`tools/tests/test_nightly_workflow.py` — seed contract test omits `runtime.validate_state`): `low` → `patch`. `test_every_seed_row_keeps_the_closed_row_contract` checks only key sets and `hookMinutes == 45` instead of calling `runtime.validate_state`, and evaluates `seeds` before skipping jobs outside `controller.SECONDS`.
- BH-13 (`.github/workflows/nightly.yml` — continuation job runs on default nights): `false` → rejected. The frozen spec explicitly requires passing default-horizon state through unchanged without minting to preserve the strict single-predecessor handoff chain, and `docs/nightly.md` already requires unattended `cicd-app` runs without reviewer approval.
- BH-14 (`docs/nightly.md` — explicit `null` not listed in invalid-value examples): `low` → `patch`. Explicit `"nightlyTimeoutMinutes": null` fails eligibility (tested), and adding `null` to the doc's example list removes any ambiguity with omission.
- EC-1 (`tools/nightly.py:wait_limit`/`finalize`, `docs/nightly.md` — early first-job exit shrinks continuation window): `low` → `patch` (grouped with BH-1). Code cap is required for the 330m job limit and `UNFINISHED` truthfully reports "or interrupted wait"; fix the unconditional "always" phrasing in `docs/nightly.md`.
- EC-2 (`tools/nightly.py:permit`, `docs/nightly.md` — continuation mints on interrupted default horizon): `medium` → `patch` (grouped with BH-2). Fix `docs/nightly.md` and `docs/cicd-app-inventory.md` to match `permit()` and `tools/app-workflow-policy.json`.
- EC-3 (`.github/workflows/nightly.yml:wait-continuation`, `tools/nightly.py:finalize` — cancellation between `wait` and `wait-continuation`): `false` → rejected. Cancellation between phases skips downstream jobs (`if: !cancelled()`) and fails the workflow run with conclusion `cancelled` without producing `nightly.json`, identical to cancellation between `dispatch` and `wait`.
- EC-4 (`tools/nightly_acceptance.py:row_problems` — pre-29-3 `nightly.json` lacking `hookMinutes`): `low` → rejected. Fails closed explicitly on historical runs, is unlikely in everyday use once 29-3 merges to `main`, and adding a legacy branch would weaken the closed `ROW_KEYS` mirror contract.
- EC-5 (`tools/nightly_acceptance.py:row_problems` vs `tools/nightly_runtime.py` — default-only rule and `wait.deadline` check): `low` → `patch` (grouped with BH-4). `validate_nightly` intentionally never checked `wait` before story 29-3, but adding the `Builds`/`pending`/`not-adopted` == 45 check to `row_problems` closes the row-contract mirror gap.
- VG-1 (`tools/tests/test_nightly.py` — pre-verified gap: `releaseTimeoutMinutes` ignored not pinned by any test): `medium` → `patch`. No test fixture includes `releaseTimeoutMinutes` to pin the 2026-12-03 human decision that only `nightlyTimeoutMinutes` extends the wait.

## Verification

**Commands:**
- `run-with-temp uv run --locked --script --python 3.12 tools/tests/test_nightly.py -v`, and the same for `test_nightly_runtime.py`, `test_nightly_workflow.py`, `test_nightly_acceptance.py` (add `--offline` where the suite has zero dependencies, or use `python3 -B` for stdlib-only suites) -- expected: all pass, zero skips.
- `python3 -B tools/check_app_inventory.py` (or its documented invocation) -- expected: pass.
- After committing locally: `run-with-temp env UV_NO_CACHE=1 uv run --locked --script --python 3.12 tools/check_global.py` -- expected: pass.
