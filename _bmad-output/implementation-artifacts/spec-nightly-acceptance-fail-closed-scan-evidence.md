---
title: 'Nightly acceptance fails closed on malformed or incomplete scan evidence'
type: 'bugfix'
created: '2026-12-01'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Story 15 reviews left five open gaps in how `tools/nightly_acceptance.py` judges duplicate-scan evidence (`deferred-work.md` DW-49, DW-50, DW-51, DW-53, DW-56). Two of them can wrongly pass acceptance: a finding whose endpoints name no module involves no module (DW-49), and exceeding the aggregate staging limit (`MAX_EXPORT`) fails only module rows, while modules staged earlier pass with incomplete cross-module coverage (DW-56). The other three are bound or race defects: the 8 MiB archive cap refuses scan artifacts whose two members may each reach 16 MiB (DW-53); independent Scan selection starts at the Nightly run's creation time rather than the current attempt's start (DW-50); and the deciding Scan's attempt is not revalidated after its report is downloaded (DW-51).

**Approach:** Make the five small, targeted fixes, each with a focused regression test, and keep existing behavior otherwise. Decided by the human (recommended option):
- DW-49: in `involving()`, treat an endpoint without a non-empty string `module` as malformed, so the finding involves every module. This also covers `tools/scan_gap_candidates.py`. Do not reject the whole report.
- DW-56: when aggregate staging exceeds `MAX_EXPORT`, `tools/scan.py` adds a run-level error to `report["errors"]` in addition to the existing row errors.
- DW-53: derive the reader's archive cap from the member caps (their sum plus 1 MiB of slack) rather than lowering what `scan.py` produces. The size error message reports the actual cap, and a contract test pins the reader's `report.json` member cap to `scan.py`'s `MAX_REPORT`.
- DW-50: bound independent Scan selection, both the listing query and the eligibility filter, by the current attempt's `run_started_at`, and validate that field in `authenticate_run()`.
- DW-51: after downloading a Scan run's report, re-read that run. If its attempt, head or completed status changed, the run is unproven and skipped, as an unreadable run is today.
- Update `docs/nightly.md` and `docs/duplicate-scan.md` where they describe the selection bound and the staging limit.

</frozen-after-approval>

## Implementation Notes

- `tools/nightly_acceptance.py`:
  - `MAX_ZIP` is replaced by a limit for each download: the sum of its members' caps plus `ZIP_OVERHEAD` (1 MiB). The scan artifact allows 33 MiB, single-JSON artifacts 3 MiB, and the size message reports the applicable limit. A review finding moved this from one global cap to a limit for each artifact.
  - The report's `run` block records `startedAt`, the attempt start that bounds Scan selection.
  - `involving()` treats an endpoint without a non-empty string `module` as involving every module.
  - `authenticate_run()` validates `run_started_at`, and `ScanSource.scan_runs()` bounds both the listing query and eligibility by it.
  - `ScanSource.report()` rereads the Scan run after the download. A changed id, attempt or head, a non-completed status, or a 404 makes the run `Unproven` and skipped. Other transport errors still stop the tool with exit 2, as `listing()` and `remote_release()` do.
- `tools/scan.py`: after the module loop, `total > MAX_EXPORT` appends a run-level error. The existing row errors are kept, and `total` keeps accumulating past the limit, so the check needs no extra flag.
- `tools/tests/test_nightly_acceptance.py`:
  - `World.run` carries `run_started_at`, every Scan producer run has its own route for the reread, and the listing route follows `run_started_at`.
  - `ProducerContractTests.source_constant` folds literal products, so it can read `MAX_REPORT` and pin the member caps to it.
- `tools/tests/test_scan.py`: the existing `MAX_EXPORT` tests assert the run-level error, including the case where the first module stays within the limit and passes its own row.
- `docs/nightly.md` and `docs/duplicate-scan.md`: the selection bound is now the current attempt, and the staging cap is described as a run-level error.
- Mutation check: run against the original production files, all 9 new or changed acceptance cases and both changed scan tests fail.
- `deferred-work.md`: DW-49, DW-50, DW-51, DW-53 and DW-56 are marked done on 2026-12-01, each with a resolution line linking this spec.

- Verification, on base `e8b6c994d8058862a98cf46914b0c190c2af9b76` plus this change:
  - `GH_TOKEN` from the CiCd-agent profile, `run-with-temp env UV_NO_CACHE=1 uv run --locked --script --python 3.12 tools/check_global.py`: exit 0, global tool suites passed. The log stays outside the repository; its SHA-256 is `71911187d616d152fb2b9c9badd2e640b0f60924da66d87136ccbc1d0095712d`.
  - After the last review patch: `test_nightly_acceptance.py` passed 69 tests on Python 3.12 and 3.14; `test_scan.py -k ScanTests` passed 148 tests on the real detector; `test_repository_inputs.py` passed.

## Review Triage Log

Blind Hunter, pass 1 (10 findings):

- medium, patched: both docs still told operators to start an on-demand Scan "after Nightly starts". Under the attempt-start bound, a rerun ignores earlier Scans, so the docs now say "after the current Nightly attempt starts" and that a rerun needs a new scan.
- low, patched: `docs/duplicate-scan.md` lacked the rule for an attempt that changes during the read, and the new `docs/nightly.md` sentence was not rewrapped.
- medium, patched: the five deferred-work entries were still open and did not link this spec.
- low, patched: the spec had no verification record. Results are recorded below.
- medium, patched: the test for a changed attempt changed `run_attempt` and `status` together, so removing either check alone still passed. It now has one subtest each for attempt, status, head and id, plus a non-404 transport error that exits 2.
- low, patched: the single 33 MiB `MAX_ZIP` loosened every artifact type. The limit is now computed for each download from its own member caps.
- low, rejected: an endpoint naming an unknown module still involves no judged module. Production findings take `module` from the staging manifest, which `tools/scan.py` builds from the registry. A wrong name requires a forged report, and the artifact is digest-bound to its run.
- low, patched in part: the report did not record the selection bound, so `startedAt` is added. Checking `run_started_at >= created_at` was rejected: GitHub sets both, and an inverted pair would only narrow selection.
- low, patched: the near-cap test used 10 MiB members. It now stores two members at exactly the 16 MiB caps, and a separate test covers the 3 MiB limit for single-JSON artifacts. The history wording in the comment is gone.
- low, rejected: the run-level staging error does not name the module. Every overflowing row already carries the row error naming its module, and hitting the 128 MiB cap is rare.

