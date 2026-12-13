---
title: 'Hexalith.CiCd Deferred Work Priority Batch'
type: feature
ticket: ''
created: '2026-12-12'
status: built
baseline_revision: '0739e48c04c43afed128ab64b6947caa4fb92643'
route: full
route_source: auto
risk: medium
review: quick
review_source: pinned
lenses_ran:
  - quick
review_loop_iteration: 0
context:
  - AGENTS.md
  - _bmad-output/initiative-cicd/deferred-work.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Under the `Hexalith.CiCd`-only scope, four actionable deferred-work items remain open (`DW-57` unauthenticated same-SHA release publication proof, `L601` unconditional schedule and `nightly` choice in manual-only qualification workflows, `L604` unguarded 180-minute `qualification-ci` when private manual dispatches omit `inputs.authority-sha256`, and `DW-36` scan eligible-source counter accounting), alongside seven stale already-resolved entries inflating the open count in `_bmad-output/initiative-cicd/deferred-work.md`.

**Approach:** Implement all 4 actionable `Hexalith.CiCd` items (`DW-57`, `L601`, `L604`, `DW-36`), each fully in its own subagent and committed separately with a Conventional Commit referencing the item and marking that item `status: done 2026-12-13` in `_bmad-output/initiative-cicd/deferred-work.md`. Follow with 1 dedicated ledger-reconciliation commit closing the 7 already-resolved stale entries (`L328`, `DW-60`, `L418`, `L433`, `L807`, `L320`, `L490`). Skip and report all 54 blocked/out-of-scope entries and the final remaining open count. Success signal: each item's targeted tests, `tools/render.py --check`, `tools/tests/test_repository_inputs.py`, and `tools/check_global.py` pass on committed state.

**Decisions:**
- **Batch scope:** Stay strictly inside `Hexalith.CiCd`; implement the 4 actionable items (`DW-57`, `L601`, `L604`, `DW-36`) instead of crossing into external submodule repositories or adding an `L608` CLI, and report all skipped/blocked entries.
- **DW-36 scope:** Verify pinned `jscpd 5.4.3` counting behavior across real corpora in tests and harden `tools/scan.py:findings` to enforce per-format `sources <= staged_by_format[fmt]` and per-format counter-sum equality against `total` (without fragile heuristic lower bounds).
- **Ledger updates:** Mark each implemented item `status: done 2026-12-13` in its own commit, plus 1 reconciliation commit closing the 7 already-resolved stale entries (`L328`, `DW-60`, `L418`, `L433`, `L807`, `L320`, `L490`).

## Boundaries & Constraints

**Always:**
- Stay strictly inside `Hexalith.CiCd` (zero edits or commits in `references/*` submodules).
- Implement each item in a dedicated subagent and commit it separately with a Conventional Commit referencing the item.
- Keep `templates/`, `setup/*.yml`, `builds-version`, and `rendered/` in lockstep via `uv run --locked --script --python 3.12 tools/render.py` (never hand-edit `rendered/**` or `*.py.lock`).
- Leave the pre-existing uncommitted Parties files untouched and unstaged (`_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-migrate-parties-plan.md`, `_bmad-output/specs/spec-cicd/evidence/21/platform-v6174-refresh-2026-12-12.md`, `tools/qualification/pre-adoption/parties/ad21_parties.py`).
- Keep tests isolated from mutable repo state (`tools/tests/test_repository_inputs.py`), free of `unittest.skip*`, and with online `zizmor` audits enabled.
- Wrap scratch-producing commands with `run-with-temp`, and never push to `origin/main`.

**Never:**
- Edit `references/*` submodules, `*.py.lock`, or `rendered/**` by hand.
- Weaken `check_global.py`, `validate.py`, `zizmor`, `actionlint`, or test isolation rules.
- Stage or commit the unrelated uncommitted Parties files or push commits to `origin/main`.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| DW-57-1 | Same-SHA published or ready release | `outcome.sha == dispatchHead`, `outcome in {"published","ready"}` (`publication=="published"`), valid `draftId`/`lastTag` | Authenticates full `publication_proof()`, skips `/compare/`, populates `publicationProof` in report and receipt | Fail closed on missing/forged `draftId`/`lastTag`, release, tag, producer, artifact, asset, or mid-check rerun |
| DW-57-2 | Same-SHA nothing outcome | `outcome.sha == dispatchHead`, `outcome == "nothing"` | Skips `publication_proof()` and `/releases/` calls; does not require `draftId`/`lastTag` | No error expected |
| DW-57-3 | Different-SHA published release | `outcome.sha != dispatchHead`, valid ancestor | Calls `/compare/{source}...{dispatchHead}` and full `publication_proof()` | Fail closed if `/compare/` is not ahead or proof mismatches |
| L601-1 | Manual-only qualification config | `jobs` has only `trigger: manual` (e.g. `Hexalith.EventStore`) | Rendered `qualification.yml` omits `on.schedule`, omits `"nightly"` from `inputs.job.options`, sets `default` to first sorted manual job | `actionlint`/`zizmor` pass on rendered workflow |
| L601-2 | Nightly + manual qualification config | `jobs` includes at least one `trigger: nightly` | Rendered `qualification.yml` keeps `on.schedule`, includes `"nightly"` first in `options` with `default: "nightly"` | No error expected |
| L604-1 | Private manual dispatch with empty digest | `inputs.job` selects private job closure, `inputs.authority-sha256 == ''` | `qualification-ci` `if:` evaluates false and skips before 180m CI runs | Private job skipped via `needs.qualification-ci.result == 'success'` |
| L604-2 | Non-private platform-authority manual/nightly dispatch | Non-private job needing `moduleManifest`/`windowsCheckout` outputs with empty `authority-sha256` | `qualification-ci` `if:` remains true without requiring `inputs.authority-sha256` | No error expected |
| DW-36-1 | Per-format counter overflow or sum drift | Report where `formats[fmt].sources > staged_by_format[fmt]` or any per-format counter sum (`clones`, `lines`, `tokens`, `duplicatedLines`, `duplicatedTokens`) != `total` | `tools/scan.py:findings` raises `ScanError` (fail closed) | Rejects malformed/inconsistent report |
| DW-36-2 | Legitimate token-floor filtering vs substantive corpus | Real pinned `jscpd 5.4.3` on comment-heavy below-floor files vs substantive multi-format copies | Below-floor files report `sources == 0` and pass coherently; substantive multi-format files report exact per-format counts and expected clones | No false positives on valid corpora |

</frozen-after-approval>

## Code Map

- `tools/nightly_acceptance.py` -- `judge_module` (L1104–1108), `publication_proof` (L596–654), `remote_release` (L481–503), `receipt` (L1223–1249, `MAX_RECEIPT = 16384` L106). Not in `tools/app-workflow-policy.json`.
- `tools/tests/test_nightly_acceptance.py` -- `World.row` (L177–186), `World.github` (L239–283), `ModuleVerdictTests` (L449–710); `World` is also imported by `tools/tests/test_scan.py`.
- `templates/.github/workflows/qualification.yml.j2` -- `on.schedule` (L3–4), `inputs.job` options/default (L7–11), `inputs.authority-sha256` (L16–20), `concurrency.group` (L23).
- `tools/render.py` -- `execution_jobs` (L496–637: `green_manual` L528, `private` L530, `authority` L533, `qualification-ci` L626–636), `desired_tree` (L682–687: `qualification_choices`).
- `rendered/Hexalith.EventStore/.github/workflows/qualification.yml` -- only registered module using qualification; regenerated by `tools/render.py` (never hand-edit).
- `tools/tests/test_render.py` -- qualification tests (L386–511), `lint_fixtures` (L1654–1701).
- `tools/tests/test_render_legacy.py` -- legacy qualification test (L271–315), `lint_fixtures` (L676–710).
- `tools/scan.py` -- `findings` (L169–231), `Detector.detect` (L159–166), `scan` (L452–489).
- `tools/tests/test_scan.py` -- real pinned `jscpd 5.4.3` tests (L3396–3420) and invalid-report fail-closed tests (L5006–5034).
- `_bmad-output/initiative-cicd/deferred-work.md` -- deferred-work ledger (`DW-36` L372, `L601` L601, `L604` L604, `DW-57` L713, stale resolved entries L320/L324/L328/L418/L433/L490/L493/L740/L807).

## Tasks & Acceptance

**Execution:**
- [x] `tools/nightly_acceptance.py` & `tools/tests/test_nightly_acceptance.py` (subagent 1, commit 1: DW-57) -- Authenticate same-SHA `published`/`ready` release publication proof, gate `/compare/` on `source != dispatchHead`, verify `MAX_RECEIPT` headroom, update/add tests, and mark `DW-57` done in `_bmad-output/initiative-cicd/deferred-work.md`.
- [x] `tools/render.py`, `templates/.github/workflows/qualification.yml.j2`, `rendered/Hexalith.EventStore/.github/workflows/qualification.yml`, `tools/tests/test_render.py`, `tools/tests/test_render_legacy.py` (subagent 2, commit 2: L601) -- Omit `on.schedule` and `"nightly"` dispatch choice for manual-only qualification configs, regenerate `rendered/`, update tests, and mark `L601` done.
- [x] `tools/render.py`, `rendered/Hexalith.EventStore/.github/workflows/qualification.yml`, `tools/tests/test_render.py`, `tools/tests/test_render_legacy.py` (subagent 3, commit 3: L604) -- Split `private_manual` from non-private `platform_manual` in `execution_jobs` so `qualification-ci` requires `inputs.authority-sha256 != ''` for private manual targets only, regenerate `rendered/`, add tests, and mark `L604` done.
- [x] `tools/scan.py` & `tools/tests/test_scan.py` (subagent 4, commit 4: DW-36) -- Verify pinned `jscpd 5.4.3` eligible-source counting contract across corpora, enforce per-format `sources <= staged_by_format[fmt]` and per-format counter sums matching `total` in `findings()`, add regression tests, and mark `DW-36` done in `_bmad-output/initiative-cicd/deferred-work.md`.
- [x] `_bmad-output/initiative-cicd/deferred-work.md` (subagent 5, commit 5: stale ledger reconciliation) -- Mark the 7 already-resolved stale entries (`L328`, `DW-60`, `L418`, `L433`, `L807`, `L320`, `L490`, plus their two `RESOLVED —` markers) as `done` with verified commit/evidence citations.

**Acceptance Criteria:**
- DW-57: WHEN `nightly_acceptance.py` judges a module with `outcome.sha == dispatchHead` and `outcome` in `{"published", "ready"}` (published), the controller shall authenticate full publication proof without calling `/compare/` and fail closed on missing/forged proof; WHEN `outcome == "nothing"`, it shall skip `/releases/` calls.
- L601: WHEN a module setup defines only `trigger: manual` qualification jobs, `tools/render.py` shall emit a `qualification.yml` without `on.schedule`, without `"nightly"` in `inputs.job.options`, and with `default` set to the first sorted manual job, passing `actionlint` and `zizmor`.
- L604: WHEN a private manual qualification job is dispatched with empty `inputs.authority-sha256`, `qualification-ci`'s `if:` expression shall evaluate false; WHEN a non-private platform-authority manual or nightly job is dispatched with empty `authority-sha256`, `qualification-ci` shall remain eligible.
- DW-36: WHEN `tools/scan.py:findings` validates a detector report, it shall reject per-format `sources > staged_by_format[fmt]` and any per-format counter sum mismatch against `total`, backed by real pinned `jscpd 5.4.3` tests covering below-floor comment-heavy and substantive multi-format corpora.
- Global integrity: WHEN all item commits are in place, `tools/render.py --check`, targeted test suites, `tools/tests/test_repository_inputs.py`, and `tools/check_global.py` shall pass on committed state with the three unrelated Parties files untouched.

## Implementation Notes

- **Task 1 (DW-57):** Updated `tools/nightly_acceptance.py` (`judge_module`, `publication_proof`, and `MAX_RECEIPT = 32 * 1024`) to authenticate full publication proof for same-SHA `published` and published `ready` outcomes while skipping `/compare/` when `source == dispatchHead` and skipping `/releases/` for `nothing` outcomes. Raising `MAX_RECEIPT` from 16 KiB to 32 KiB gives ~8.8 KiB headroom for a full 17-module passing published receipt (which weighs ~23.9 KiB with `publicationProof`, `reviewedGaps`, `scanObservations`, pushed bump, and pilot checkpoint). Updated `World` and tests in `tools/tests/test_nightly_acceptance.py` (73/73 pass), confirmed `tools/tests/test_repository_inputs.py` (40/40 pass) and `tools/tests/test_scan.py`'s `acceptance_tests.World` tests (3/3 pass), and marked `DW-57` done in `_bmad-output/initiative-cicd/deferred-work.md`.
- **Task 2 (L601):** Added `qualification_dispatch()` in `tools/render.py` (`qualification_has_nightly` + `qualification_choices`), updated `templates/.github/workflows/qualification.yml.j2` to omit `on.schedule` and `"nightly"` (and default `inputs.job` / `concurrency.group` to the first sorted manual job) when no `trigger: nightly` job exists, updated `setup/README.md`, and regenerated `rendered/Hexalith.EventStore/.github/workflows/qualification.yml` via `tools/render.py`. Updated/added tests and manual-only lint fixtures in `tools/tests/test_render.py` (56/56 pass + `--lint`: `actionlint 1.7.12` and online `zizmor 1.33.1` pass on 10 fixtures including both nightly+manual and manual-only qualification workflows) and `tools/tests/test_render_legacy.py` (16/16 pass), verified `tools/render.py --check`, `tools/tests/test_validate.py` (80/80 pass), and `tools/tests/test_repository_inputs.py` (40/40 pass), and marked `L601` done in `_bmad-output/initiative-cicd/deferred-work.md`.
- **Task 3 (L604):** Added `manual_dispatch_condition()` and split `private_manual` from non-private `platform_manual` (`platform_manual -= private_manual`) in `tools/render.py:execution_jobs()` so `qualification-ci` and manual closure jobs (including `runAfterFailure: True` aggregates and helpers selected by a private target) require `inputs.authority-sha256 != ''` for private manual targets while keeping non-private platform-authority manual and nightly targets unguarded by `inputs.authority-sha256`. Also enforced `qualification-ci`'s `if:` in `tools/check_global.py:check_interfaces()`, documented the guard in `setup/README.md`, and regenerated `rendered/Hexalith.EventStore/.github/workflows/qualification.yml` via `tools/render.py`. Added truth-table expression tests and a mixed private + platform-authority + aggregate lint fixture in `tools/tests/test_render.py` (57/57 pass + `--lint`: `actionlint 1.7.12` and online `zizmor 1.33.1` pass on 11 fixtures), updated `tools/tests/test_render_legacy.py` (16/16 pass) and `tools/tests/test_validate.py` (80/80 pass, verifying `check_interfaces` catches tampering with `qualification-ci`'s `if:`), verified `tools/render.py --check` and `tools/tests/test_repository_inputs.py` (40/40 pass), and marked `L604` done in `_bmad-output/initiative-cicd/deferred-work.md`.
- **Task 4 (DW-36):** Verified pinned `jscpd 5.4.3`'s eligible-source counting contract across real corpora (files must satisfy both `minLines=10` and `minTokens=50` under `.jscpd.json`'s `mode: "weak"`; comment-heavy/small below-floor files are omitted from `statistics.formats` with all-zero `total` and no per-file skip records, while substantive single- and multi-format corpora report exact per-format `sources <= staged_by_format[fmt]` and exact per-format counter sums matching `total` across all 6 counters). Hardened `tools/scan.py:findings()` to fail closed with `DeliveryError` (the module's standard error class) on per-format `sources > staged_by_format[fmt]` (including unstaged formats) and on any per-format counter-sum mismatch against `total` across `sources`, `clones`, `lines`, `tokens`, `duplicatedLines`, and `duplicatedTokens`. Added `FindingsStatisticsTests`, `ScanTests.test_pinned_detector_eligible_source_counting_contract`, and end-to-end report-mutation cases in `tools/tests/test_scan.py` (255/255 pass), verified `tools/tests/test_repository_inputs.py` (40/40 pass), and marked `DW-36` done in `_bmad-output/initiative-cicd/deferred-work.md`.
- **Task 5 (Stale ledger reconciliation):** Reconciled the 7 already-resolved stale entries (`L320`, `L328`, `L418`, `L433`, `L490`, `DW-60`, `L807`) plus the two historical `RESOLVED —` markers (`L324`, `L493`) in `_bmad-output/initiative-cicd/deferred-work.md` by preserving all historical text verbatim and appending `status: done 2026-12-13` and `resolution:` lines with full 40-char verified commit hashes (`06a3998be613e31affac5b69a755840e6a4bbcf3`, `ba62ae71d148d3c5951f4508f7ebaf1bf49ab858`, `42625e511967a65cec8df045352fdfe027f0ac5f`/`a1e0c310b1f1a50d78e6132890fae6bcba769f6d`/`5da249288476d21095c3c677563974bf90dccbbe`/`d37a20a3318daba15066faa28f651730a7e9939e`/`94af83a4c8434c69ec1baed730f7dcdf5c848584`/`7ddc9d485b52d7d74a7cb322e98a50e8b5445623`, `92149cf3e224751c3ef3f1c456407094f64c1f3a`/`81832d06f082456d81c4198d814acfab16dabf12`/`b5ba312de93cbaa55720ef803c551efcff976470`/`0739e48c04c43afed128ab64b6947caa4fb92643`, `1cd147cc509adbdd3187f4e1d89fb3b128627b79`, `ae86b1e027f465a56b660651d8de154670dadfd3`, `dc3d377da1277133e0cba17aa3345e9ff434ba96`) and evidence links. Confirmed `deferred-work.md` is 110,374 bytes (< 256 KiB), remaining open count is 54 (20 `DW-*` + 34 bullet entries), and `tools/check_evidence.py` passes on the committed revision.

## Plan Change Log

## Review Triage Log

### Pass 1 (`quick` lens — 2026-12-13)
- Verdict counts: `high: 0`, `medium: 0`, `low: 0`, `false: 0`, `maybe-false: 0`.
- Findings: None reported (`quick` lens verified `DW-57`, `L601`, `L604`, `DW-36`, the 7 stale-entry reconciliations, `AGENTS.md` lockstep/isolation/evidence rules, and commit boundaries against `/tmp/bmad-diff-deferred-batch-7-nXOyKP.patch`).

## Design Notes

- **DW-57 `/compare/` gating:** GitHub's `/compare/{sha}...{sha}` returns `status: "identical"` and `ahead_by: 0`, failing the different-SHA ancestry assertion. Skip `/compare/` when `source == row["dispatchHead"]` while keeping all other `publication_proof()` checks (outcome artifact, draft release, producer run, build artifact, publication asset trailers, peeled tag, and post-check run attempt re-read) identical.
- **L601 & L604 separation:** Keep L601 (`on.schedule` / `qualification_choices` / `concurrency.group`) and L604 (`private_manual` vs `platform_manual` `authority-sha256 != ''` guard in `execution_jobs`) in separate commits, re-running `tools/render.py` after each so every commit maintains `templates/` <-> `rendered/` parity.
- **DW-36 engine contract:** Pinned `jscpd 5.4.3` omits below-floor files from `statistics.total.sources` without emitting per-file skip records, so enforcing `sources == len(manifest)` or `sources > 0` would break legitimately small/comment-heavy inputs. Restrict invariant enforcement to provable structural bounds (`format.sources <= staged_by_format[fmt]` and exact per-format counter sums).

## Verification

**Commands:**
- `python3 -B tools/tests/test_nightly_acceptance.py -v` -- expected: all tests pass
- `run-with-temp uv run --locked --script --python 3.12 tools/render.py --check` -- expected: exit 0 (no drift)
- `run-with-temp uv run --locked --script --python 3.12 tools/tests/test_render.py -v` -- expected: all tests pass
- `run-with-temp uv run --locked --script --python 3.12 tools/tests/test_render_legacy.py -v` -- expected: all tests pass
- `run-with-temp uv run --locked --script --python 3.12 tools/tests/test_validate.py -v` -- expected: all tests pass
- `run-with-temp env UV_NO_CACHE=1 uv run --locked --script --python 3.12 tools/tests/test_scan.py -v` -- expected: all tests pass (including real `jscpd 5.4.3`)
- `python3 -B tools/tests/test_repository_inputs.py -v` -- expected: all tests pass
- `run-with-temp env UV_NO_CACHE=1 uv run --locked --script --python 3.12 tools/check_global.py` -- expected: exit 0 on committed state
