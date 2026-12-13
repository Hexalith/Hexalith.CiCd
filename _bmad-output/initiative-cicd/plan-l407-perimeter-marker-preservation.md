---
title: 'L407: Fail Safely on Malformed or Duplicated Perimeter Markers'
type: bugfix
ticket: ''
created: '2026-12-13'
status: built
baseline_revision: '16662436318d20a1ab01d7ab6e078b6fa5fdf7ba'
route: full
route_source: auto
risk: high
review: quick
review_source: pinned
lenses_ran:
  - quick
review_loop_iteration: 0
context:
  - AGENTS.md
  - references/Hexalith.Builds/AGENTS.md
  - _bmad-output/initiative-cicd/deferred-work.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** In `references/Hexalith.Builds/Github/lib/perimeter.py:_marker()`, any regular UTF-8 instruction file containing unbalanced, reversed, nested, or duplicated perimeter markers (`<!-- hexalith-cicd:begin -->` / `<!-- hexalith-cicd:end -->`) is silently overwritten with only the owned policy block, destroying all foreign module instructions (`AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md`).

**Approach:** Replace the destructive overwrite branch in `_marker()` with an atomic `PerimeterError` naming `entry['path']`, matching the `_gitmodules` ambiguous-state refusal precedent, and update unit and downstream `guard`/`restore` tests in `references/Hexalith.Builds`. Commit the fix locally on `references/Hexalith.Builds` `main`, then record completion in a separate `Hexalith.CiCd` commit updating `_bmad-output/initiative-cicd/deferred-work.md`. Success signal: focused perimeter tests, the full `Hexalith.Builds` Python test suite, Builds `commitlint`, and `Hexalith.CiCd` `tools/check_evidence.py` all pass.

**Decisions:**
- **Q1 (Option A — Fail closed):** Raise `PerimeterError(f"{entry['path']}: malformed or duplicated perimeter markers")` for all unbalanced, reversed, nested, or duplicated markers in regular UTF-8 files (`begin != 1 or end != 1 or text.index(config.BEGIN) >= text.index(config.END)`), guaranteeing zero silent loss of foreign instructions.
- **Q2 (Option A — Separate ledger commit):** Commit the fix on `references/Hexalith.Builds` `main` (unpushed) and make a separate commit in `Hexalith.CiCd` marking L407 `status: done 2026-12-13` with the full 40-char Builds commit SHA and a note that production module delivery activates on the next Builds release tag and `builds-version` bump.

## Boundaries & Constraints

**Always:**
- Keep `references/Hexalith.Builds/Github/lib/` stdlib-only Python 3.12+ (no third-party imports).
- Preserve existing behavior for missing files (`data is None`), invalid UTF-8, non-regular targets (`120000` symlink / `160000` gitlink mapped to `b"\xff"`), zero-marker files (append owned block while preserving foreign text), and single well-formed marker pairs (minimal in-place replacement preserving foreign prefix/suffix and CRLF).
- Keep `_Plan` preflight atomic so a `PerimeterError` aborts before any Git index mutation or restore commit/push.
- Follow `Hexalith.Builds` Conventional Commits rules (commitlint rejects `chore:`; use `fix(perimeter): ...`).
- Keep `Hexalith.CiCd` repository rules intact (`tools/check_evidence.py`, no hand-edited `rendered/**` or `*.py.lock`).

**Never:**
- Edit owned CI/CD portions in module checkouts or modify `references/Hexalith.Builds/.github/workflows/**`.
- Push commits to `origin/main` in `Hexalith.Builds` or `Hexalith.CiCd`.
- Bump `Hexalith.CiCd`'s `builds-version`, `rendered/**`, or `references/Hexalith.Builds` submodule gitlink to an untagged/unpushed local Builds commit.
- Introduce `unittest.skip*` or weaken existing perimeter/restore/guard invariants.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| L407-1 | Missing file | `data is None` | `(False, block + "\n")` | No error expected |
| L407-2 | Invalid UTF-8 or non-regular target | `b"\xff"` (invalid UTF-8, symlink, or gitlink) | `(False, block + "\n")` | No error expected |
| L407-3 | No markers present | Valid UTF-8 foreign text with `begin == 0, end == 0` | `(False, foreign + newline + block + "\n")` preserving foreign text verbatim | No error expected |
| L407-4 | Single well-formed marker pair | `begin == 1, end == 1, start < end` (LF or CRLF) | Replaces only `text[start:stop]`, preserving foreign prefix/suffix verbatim; `compliant=True` iff normalized block matches | No error expected |
| L407-5 | Unbalanced begin or end marker | `begin == 1, end == 0` or `begin == 0, end == 1` with foreign text | File untouched; foreign text preserved | Raises `PerimeterError` naming `entry['path']` |
| L407-6 | Reversed or nested markers | `end` before `begin`, or `begin..begin..end..end` with foreign text | File untouched; foreign text preserved | Raises `PerimeterError` naming `entry['path']` |
| L407-7 | Duplicated marker pairs | Two or more `begin..end` pairs with foreign text | File untouched; foreign text preserved | Raises `PerimeterError` naming `entry['path']` |
| L407-8 | Atomic multi-entry repair | One valid drifted entry + one malformed marker entry in same manifest | Index remains completely unmodified | Raises `PerimeterError` in `_Plan.__init__` before any write |

</frozen-after-approval>

## Code Map

- `references/Hexalith.Builds/Github/lib/perimeter.py` -- `_text()` (L397–400), `_marker()` (L403–416, destructive branch at L413–414), `_partial()` (L576–579), `_Plan.__init__()` (L582–690; non-regular `b"\xff"` at L665), `compare()` (L692–695), `apply()` (L728–793). Reuse `PerimeterError` (L31) matching `_gitmodules` refusal pattern (L521, L535). Do not change `compare()`/`apply()` signatures or non-marker partial handlers.
- `references/Hexalith.Builds/Github/lib/perimeter_config.py` -- `BEGIN`/`END` constants (L25–26), `ConfigError` base class (L29–35). Read-only reference.
- `references/Hexalith.Builds/Github/lib/expected_state.py` -- `compare_repository()` (L316) wraps `PerimeterError` into `ExpectedStateError`; `Github/lib/guard.py` (L32–43) keeps `drift="false"` on error. Read-only verification target.
- `references/Hexalith.Builds/Github/lib/restore.py` -- `main()` (L283–295, L323) catches `PerimeterError` and exits 1 without committing/pushing. Read-only verification target.
- `references/Hexalith.Builds/Github/lib/tests/test_perimeter.py` -- Update two tests currently asserting foreign-text deletion (`test_absent_missing_targets_pass_and_malformed_partials_recreate_only_owned_content` L231–251, `test_valid_marker_replaces_only_block_and_duplicate_markers_recreate` L300–310) and add atomic refusal & edge-case tests modeled on L385–390 / L438–443.
- `references/Hexalith.Builds/Github/lib/tests/test_restore.py` -- Verify `PerimeterError` from malformed markers aborts restore atomically before commit/push (next to `test_unsafe_structural_conflict_fails_before_publication`, L326–335).
- `references/Hexalith.Builds/Github/lib/tests/test_guard.py` -- Verify malformed markers fail `guard` cleanly with `drift=false` and preserve foreign instructions.
- `_bmad-output/initiative-cicd/deferred-work.md` -- L407–409 ledger entry (preserve historical text; append `status: done 2026-12-13` and `resolution:` with full 40-char Builds commit SHA).
- `Hexalith.CiCd` `tools/deliver.py` (L202–204, L289) & `tools/tests/test_deliver.py` (L238–251) -- Confirmed no CiCd test asserts malformed-marker overwrite; no CiCd runtime code changes needed.

## Tasks & Acceptance

**Execution:**
- [x] `references/Hexalith.Builds/Github/lib/perimeter.py` -- Replace line 414 in `_marker()` with `raise PerimeterError(f"{entry['path']}: malformed or duplicated perimeter markers")` while keeping missing, invalid-UTF-8, non-regular, zero-marker, and single-pair branches intact -- eliminates silent foreign-text deletion atomically before any index mutation.
- [x] `references/Hexalith.Builds/Github/lib/tests/test_perimeter.py` -- Update L244–250 (keep invalid-UTF-8/malformed JSON/gitmodules recreation tested, move malformed marker assertions to dedicated refusal tests) and L307–310; add tests for unbalanced begin, unbalanced end, reversed markers, nested markers, duplicated pairs, invalid UTF-8/symlink recreation, and atomic multi-entry rollback (both `compare()` and `apply()`) -- proves foreign instructions are never silently wiped.
- [x] `references/Hexalith.Builds/Github/lib/tests/test_restore.py` & `references/Hexalith.Builds/Github/lib/tests/test_guard.py` -- Add integration tests confirming malformed instruction markers abort `restore` atomically without publishing and cause `guard` to fail closed with `drift=false` and a path diagnostic -- proves downstream safety across CI and repair paths.
- [x] `_bmad-output/initiative-cicd/deferred-work.md` -- After committing the fix in `references/Hexalith.Builds` `main`, preserve L407–409 verbatim and append `status: done 2026-12-13` plus `resolution:` citing the full 40-char Builds commit SHA and noting delivery activation on the next Builds release tag and `builds-version` bump; commit separately in `Hexalith.CiCd` -- keeps deferred-work ledger synchronized.

**Acceptance Criteria:**
- L407-AC1: WHEN `perimeter.compare()` or `perimeter.apply()` inspects a regular UTF-8 `marker-block` file with unbalanced, reversed, nested, or duplicated markers, the system shall raise `PerimeterError` naming `entry['path']` and leave the target file and its foreign text untouched.
- L407-AC2: WHEN a `marker-block` refusal triggers in `_Plan`, the system shall abort atomically before mutating any index entry, including when sibling entries in the same manifest have valid repairable drift.
- L407-AC3: WHEN `guard` or `restore` encounters a malformed `marker-block` file, `guard` shall fail with `drift=false` and a path-identifying diagnostic, and `restore` shall exit non-zero without committing or pushing.
- L407-AC4: WHEN `marker-block` targets a missing file, invalid UTF-8 bytes, a non-regular entry (`120000`/`160000`), a zero-marker file, or a valid single-pair file, the system shall preserve all existing compliant/repair behaviors.

## Implementation Notes

- **Builds fix (`references/Hexalith.Builds` commit `26ef82ded199690da4a26e2bf96790ef2a95239d`, parent `16662436318d20a1ab01d7ab6e078b6fa5fdf7ba`):** Replaced the destructive full-file overwrite branch in `Github/lib/perimeter.py:_marker()` (L414) with `raise PerimeterError(f"{entry['path']}: malformed or duplicated perimeter markers")`. Updated `Github/lib/tests/test_perimeter.py`, `Github/lib/tests/test_restore.py`, and `Github/lib/tests/test_guard.py` covering all 8 matrix rows (L407-1 through L407-8), including all five malformed/duplicated layouts (`unbalanced-begin`, `unbalanced-end`, `reversed`, `nested`, `duplicated-pairs`), symlink/gitlink non-regular recreation, CRLF preservation, atomic index rollback, `guard` `drift=false`, and `restore.main()` non-zero exit without push/dispatch.
- **CiCd ledger update (`Hexalith.CiCd` commit `b2fc841a783b3f2d45935d19a988acef0ebb55bc`, parent `053c4e286ac538cefea79f41540a61aa507ff234`):** Preserved L407–409 verbatim in `deferred-work.md` and appended `status: done 2026-12-13` and `resolution:` citing Builds commit `26ef82ded199690da4a26e2bf96790ef2a95239d`; left `builds-version`, `rendered/**`, and the `references/Hexalith.Builds` submodule gitlink untouched.
- **Verification:** `test_perimeter.py` 53/53 OK; combined `test_perimeter` + `test_restore` + `test_guard` + `test_expected_state` + `test_local_check` 152/152 OK; Builds `commitlint` passed (0 problems, 0 warnings); `Hexalith.CiCd` `tools/check_evidence.py` passed (`053c4e28..b2fc841a`). In `Tools/ci/run_python_tests.py`, 17/19 test groups passed with 0 errors/failures; the only 2 failures are pre-existing baseline issues unrelated to L407 (`test_guard_actions.py:29` expects `js-yaml 5.5.0` vs pre-existing bump `5.5.1` in `203e7523`, and `test_lint_workflows.py` requires `--install-only` binaries). Note: `references/Hexalith.Builds` `origin/main` advanced 17 commits during execution (`9d16f90e`); rebasing/merging before push will be needed when publishing.

- **Review Pass 1 patches (2026-12-13):** Preserved non-`RESTORE_*` host environment variables in `test_restore.py` (`test_malformed_marker_fails_atomically_before_publication`) so `PATH`, `SystemRoot`/`SYSTEMROOT`/`WINDIR`, and `TMPDIR`/`TMP`/`TEMP` remain intact during `R.main()`; amended `references/Hexalith.Builds` commit to `c27368e3836cbe0591b978102439c870b0aeddb0` (parent `16662436318d20a1ab01d7ab6e078b6fa5fdf7ba`, local/unpushed). Updated `deferred-work.md` line 411 with the amended 40-char SHA and explicit local/unpushed status, and amended `Hexalith.CiCd` ledger commit to `8faf948301224fdec2b39c9c77d690f7a34a95c4` (parent `053c4e286ac538cefea79f41540a61aa507ff234`, unpushed). Re-verified: `test_perimeter.py` 53/53 OK, combined 5-suite run 152/152 OK, Builds `commitlint` 0 problems/0 warnings, and `Hexalith.CiCd` `tools/check_evidence.py` exit 0.

- **Rebase & merge (2026-12-13):** Rebased `references/Hexalith.Builds` onto `origin/main` (`9d16f90ed15c5cebe84841e4bfb2aa6f182a7583`) on branch `fix/l407-perimeter-marker-preservation` (commit `8b0f587d8de9e19a8626b5872663425e4e9d5503`), re-verified 152/152 tests + `commitlint`, and merged via `Hexalith/Hexalith.Builds#273` (`b93770e5a2d31e422c45124538b60f9be0605386`). Rebased `Hexalith.CiCd` PR #27 onto `origin/main` (`e257ee108ab97a6f90cab1bc2619254261bbd8aa`) to update the recorded Builds SHA in `deferred-work.md`.
## Plan Change Log

## Review Triage Log

### Pass 1 (`quick` lens — 2026-12-13)
- Verdict counts: `high: 0`, `medium: 2`, `low: 0`, `false: 0`, `maybe-false: 0`.
- `references/Hexalith.Builds/Github/lib/tests/test_restore.py:361-380` — verdict: `medium`, route: `patch` — Verified against `restore.py:261-266`, `expected_state.py:59-61`, and `references/Hexalith.Builds/AGENTS.md:121`: `patch.dict(os.environ, env, clear=True)` with `RESTORE_*`-only keys strips `PATH`, `SystemRoot`/`SYSTEMROOT`/`WINDIR`, and `TMPDIR`/`TMP`/`TEMP` before spawning real `git` and `tempfile.TemporaryDirectory`, violating `AGENTS.md:121`, breaking Windows/non-default `PATH`, and escaping `$TMPDIR`. Patch to preserve non-`RESTORE_*` host environment variables.
- `_bmad-output/initiative-cicd/deferred-work.md:410-411` — verdict: `medium`, route: `patch` — Verified: amending the `Hexalith.Builds` commit for the `test_restore.py` patch changes its SHA, and the resolution line omits that the recorded Builds commit is local/unpushed on parent `16662436318d20a1ab01d7ab6e078b6fa5fdf7ba` (ahead of `origin/main` divergence and subject to SHA update if rebased when publishing). Patch the resolution line with the exact amended 40-char SHA and explicit local/unpushed status.

## Design Notes

- **Precedent in `perimeter.py`:** `_gitmodules()` already refuses ambiguous foreign-state collisions (`L521`, `L535`) by raising `PerimeterError(f"{entry['path']}: ...")` during `_Plan.__init__`, which both `compare()` and `apply()` execute before any index write. Reusing `PerimeterError` with a clear `entry['path']`-prefixed message keeps error handling uniform across `guard.py`, `restore.py`, `local_check.py`, and `Hexalith.CiCd/tools/deliver.py`.
- **Non-regular target distinction:** `_Plan.__init__` (L665) passes `b"\xff"` for symlinks/gitlinks, which `_text()` rejects with `UnicodeError` before marker counting. Keeping the `except (ValueError, UnicodeError): return False, (block + "\n").encode()` branch unchanged ensures missing files, binary/invalid-UTF-8 blobs, and non-regular entries continue to recreate owned content safely.

## Verification

**Commands:**
- `python3 -B -m unittest Github/lib/tests/test_perimeter.py -v` (in `references/Hexalith.Builds`) -- expected: all tests pass
- `run-with-temp uv run --no-cache --locked --script --python 3.12 Tools/ci/run_python_tests.py` (in `references/Hexalith.Builds`) -- expected: full Builds Python suite passes (0 failures, 0 errors)
- `printf '%s\n' "<commit-subject>" | npx --no-install --ignore-scripts commitlint --verbose` (in `references/Hexalith.Builds`) -- expected: exit 0
- `GITHUB_EVENT_NAME=pull_request GITHUB_SHA=$(git rev-parse HEAD) EVIDENCE_PR_BASE=053c4e286ac538cefea79f41540a61aa507ff234 python3 -I tools/check_evidence.py` (in `Hexalith.CiCd` after ledger commit) -- expected: exit 0
