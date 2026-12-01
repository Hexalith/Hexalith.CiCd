---
title: 'Duplicate-scan discovery fails closed on late pins and recipe operands'
type: 'bugfix'
created: '2026-12-01'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Story 15 reviews left four open discovery gaps (`deferred-work.md` DW-47, DW-52, DW-54, DW-55). Two can wrongly pass a module: an authorized pin that fails during a non-executing Python path probe is stored only in `pin_probe_errors` and never becomes a row error (DW-54), and a second `npm run` of the same recipe with different script operands is skipped by `npm_seen` so those operands are never discovered (DW-55). The other two miss the final inventory recheck that `.NET` and `taskkill` already have: a Docker or Git call classified before a later pinned source can add a tracked `docker` or `git` binary stays accepted (DW-47, DW-52).

**Approach:** Four targeted fixes in `tools/scan_discovery.py`, with focused `tools/tests/test_scan.py` regressions modeled on the existing pin-probe, npm, Docker/Git, and late-pin `.NET` recheck tests. Decisions:
- DW-54: at the end of `discover()`, before returning, append one discovery error per `pin_errors` entry and per `pin_probe_errors` entry that was not promoted into `pin_errors`. Keep the existing completeness rule: only `pin_errors` blanks `errorSources`.
- DW-55: for the main recipe (`selected == recipe`), include the remaining operands in the `npm_seen` key so each distinct operand set is discovered. Cap distinct operand sets per `(directory, recipe)` at 32; exceeding the cap is a discovery error. Lifecycle `pre`/`post` keys stay `(directory, selected)`.
- DW-47 / DW-52: record Docker and Git call sites the same way as `taskkill_sites`, add `docker_error` / `git_error` helpers mirroring `taskkill_error`, and include them in the final recheck loop near the end of `discover()`.
- Mark DW-47, DW-52, DW-54 and DW-55 done in `deferred-work.md` with resolutions linking this spec. Update `docs/duplicate-scan.md` only if a sentence becomes false.

</frozen-after-approval>

## Implementation Notes

- `tools/scan_discovery.py`:
  - Added `DOCKER_EXECUTABLES`, `GIT_EXECUTABLES`, `MAX_NPM_OPERAND_SETS`, `docker_sites` / `git_sites`, and `docker_error` / `git_error`.
  - Final recheck loop now includes Docker and Git beside taskkill and .NET.
  - End of `discover()` emits `pinned-source acquisition failed` / `pinned-source probe failed` row errors so swallowed probe failures cannot leave an empty error list.
  - Main npm recipe keys are `(directory, recipe, operands)`; the 32-set cap runs only after the duplicate-key skip so a repeat of an earlier set does not fail.
- `tools/tests/test_scan.py`: npm operand discovery uses `python3 -m` module operands (path literals in the shell script would hide the cache bug). Docker/Git late-pin tests include an empty-pin control. Existing pin-probe count assertions accept the new probe diagnostic.
- `docs/duplicate-scan.md`: probe failures are row errors; Docker/Git note late-pin recheck; npm notes distinct operand sets and the 32-set cap.
- Mutation check: the four new regressions fail against the original `scan_discovery.py` and pass with the fix.
- Verification: `test_scan.py -k ScanTests` passed 152 tests on the real detector after the review patches.

## Review Triage Log

Blind Hunter, pass 1 (8 findings):

- medium, patched: operand-limit check ran before the `npm_seen` duplicate skip, so a 33rd identical set would fail. Order is now skip, then cap, then add.
- medium, patched: `docs/duplicate-scan.md` still called probe failures non-matching data. Updated to describe the new row errors and the `pin_errors`-only completeness blanking rule.
- low, patched: Docker and Git docs lacked the late-pin recheck sentence used for .NET.
- low, patched: spec notes and verification were empty while deferred-work already pointed here; filled on finalize.
- medium, patched: added `test_npm_recipe_operand_sets_are_capped`.
- low, patched: Docker/Git late-pin test now has an empty-pin control like the managed-assembly recheck test.
- low, patched: npm docs state distinct operand sets and the 32-set cap.
- low, patched in part: probe-only test now asserts `errorSources` length matches errors (completeness not forced through `pin_errors`).
