---
title: "Read-only hosted verification for Tenants 8.3.0 and EventStore 8.1.0"
ticket: ""
source: "_bmad-output/initiative-cicd/spec-verify-tenants-8-3-0-eventstore-8-1-0.md"
status: built
interactive: true
review: "medium"
baseline_revision: "23206ad0931aae7372be829919407e618d2f85d4"
---

## Delivered Files

- `.github/workflows/verify-tenants-8-3-0-eventstore-8-1-0.yml` — manual, read-only hosted workflow (`permissions: {}`, `cache-mode: none`, job `permissions: { contents: read }`).
- `tools/verify_tenants_8_3_0_eventstore_8_1_0.py` — stdlib-only verifier covering `init`, `release`, `images`, `packages`, and `finish`.
- `tools/tests/test_verify_tenants_8_3_0_eventstore_8_1_0.py` — 12 offline `unittest` behavior tests.
- `docs/verify-tenants-8-3-0-eventstore-8-1-0.md` — operator dispatch and independent review runbook.

## Verification & AC Proof

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
| --- | --- | --- | --- |
| INV-1 | `.github/workflows/verify-tenants-8-3-0-eventstore-8-1-0.yml:6-15` | `uv run --locked --script --python 3.12 tools/check_app_inventory.py`; pinned `actionlint 1.7.12` + online `zizmor 1.33.1` | PASS (`7 workflows, 11 jobs, 87 tokens reviewed`; `43 explicit workflows passed online audits`) |
| INV-2 | `.github/workflows/verify-tenants-8-3-0-eventstore-8-1-0.yml:17-19`; `tools/verify_tenants_8_3_0_eventstore_8_1_0.py:867-900,1005-1011,1041-1052` | `python3 -B tools/tests/test_verify_tenants_8_3_0_eventstore_8_1_0.py -v` (`test_finish_fail_closed_and_always_withholds_clearance`) | PASS (`clearance: "withheld"` and `reviewer: "pending independent review"` enforced on both pass and fail) |
| INV-3 | `tools/verify_tenants_8_3_0_eventstore_8_1_0.py:136-138,833-843,1045-1051` | `python3 -B tools/tests/test_verify_tenants_8_3_0_eventstore_8_1_0.py -v` (`test_missing_or_invalid_pull_secrets_fail_before_network_and_never_leak`, `test_registry_redirects_errors_and_transport_exceptions_never_retry_or_leak`, `test_finish_fail_closed_and_always_withholds_clearance`) | PASS (zero credential, token, header, raw body, or raw exception leakage) |
| INV-4 | `tools/verify_tenants_8_3_0_eventstore_8_1_0.py:475-547` | `python3 -B tools/tests/test_verify_tenants_8_3_0_eventstore_8_1_0.py -v` (`test_registry_redirects_errors_and_transport_exceptions_never_retry_or_leak`, `test_full_index_to_amd64_child_pull_and_layer_verification`) | PASS locally against mocked HTTPS transport; live `registry.hexalith.com` pull `NOT VERIFIED` locally |
| INV-5 | `tools/verify_tenants_8_3_0_eventstore_8_1_0.py:145-173,190-248` | `python3 -B tools/tests/test_verify_tenants_8_3_0_eventstore_8_1_0.py -v` (`test_github_token_strictly_scoped_to_api_and_never_forwarded`) | PASS (`GITHUB_TOKEN` sent only to `api.github.com`, redirects refused, never sent to release asset URLs) |
| INV-6 | `git diff --stat` on protected Option B1, policy, and pre-existing working-tree files | `git diff --stat -- .github/workflows/verify-option-b1.yml tools/verify_option_b1.py tools/tests/test_verify_option_b1.py docs/verify-option-b1.md tools/app-workflow-policy.json`; `python3 -B tools/tests/test_verify_option_b1.py -v` | PASS (empty diff; 10/10 Option B1 tests pass; pre-existing uncommitted files untouched) |
| REQ-01 | `.github/workflows/verify-tenants-8-3-0-eventstore-8-1-0.yml:11-15`; `tools/verify_tenants_8_3_0_eventstore_8_1_0.py:846-864` | `python3 -B tools/tests/test_verify_tenants_8_3_0_eventstore_8_1_0.py -v` (`test_dispatch_boundary_and_cross_attempt_receipt_rejection`) | PASS locally; hosted `workflow_dispatch` on `main` `NOT VERIFIED` until merge |
| REQ-02 | `.github/workflows/verify-tenants-8-3-0-eventstore-8-1-0.yml:17-19,68-75`; `tools/verify_tenants_8_3_0_eventstore_8_1_0.py:993-1011` | `python3 -B tools/tests/test_verify_tenants_8_3_0_eventstore_8_1_0.py -v` (`test_dispatch_boundary_and_cross_attempt_receipt_rejection`) | PASS locally; hosted artifact upload `NOT VERIFIED` until merge |
| REQ-03 | `.github/workflows/verify-tenants-8-3-0-eventstore-8-1-0.yml:21-28,48-54,68-75` | Pinned `actionlint 1.7.12` + online `zizmor 1.33.1` via `tools/check_global.py::lint_workflows` | PASS (all action pins, sparse checkout, `persist-credentials: false`, `submodules: false`, and `python3 -I` verified) |
| REQ-04 | `tools/verify_tenants_8_3_0_eventstore_8_1_0.py:28-58,251-472` | `python3 -B tools/tests/test_verify_tenants_8_3_0_eventstore_8_1_0.py -v` (`test_release_*`); live read-only `init` + `release` against public GitHub API | PASS (`release_tenants pass`, `release_eventstore pass`; hosted `github.token` cross-repo public Actions REST behavior `NOT VERIFIED` locally) |
| REQ-05 | `.github/workflows/verify-tenants-8-3-0-eventstore-8-1-0.yml:48-60`; `tools/verify_tenants_8_3_0_eventstore_8_1_0.py:782-824` | `python3 -B tools/tests/test_verify_tenants_8_3_0_eventstore_8_1_0.py -v` (`test_restore_*`); live read-only `init` + `packages` on local `.NET SDK 11.0.101` | PASS (`restore pass` on `.NET SDK 11.0.101`; hosted `setup-dotnet` provisioning `NOT VERIFIED` until merge) |
| REQ-06 | `tools/verify_tenants_8_3_0_eventstore_8_1_0.py:61-74,727-779` | `python3 -B tools/tests/test_verify_tenants_8_3_0_eventstore_8_1_0.py -v` (`test_restore_*`); live read-only `init` + `packages` on local `.NET SDK 11.0.101` | PASS (`Hexalith.Tenants.Contracts pass`, `Hexalith.Tenants.Server pass`, 5 EventStore `8.1.0` packages resolved) |
| REQ-07 | `tools/verify_tenants_8_3_0_eventstore_8_1_0.py:76-104,475-694` | `python3 -B tools/tests/test_verify_tenants_8_3_0_eventstore_8_1_0.py -v` (`test_full_index_*`, `test_index_selection_*`, `test_missing_or_invalid_pull_secrets_*`) | PASS offline; live `registry.hexalith.com` pulls for `tenants:8.3.0`, `tenants-api:8.3.0`, `eventstore:8.1.0` `NOT VERIFIED` locally |
| REQ-08 | `tools/verify_tenants_8_3_0_eventstore_8_1_0.py:594-619,705-720,978-990` | `python3 -B tools/tests/test_verify_tenants_8_3_0_eventstore_8_1_0.py -v` (`test_tenants_api_distinct_digest_and_entrypoint_enforcement`, `test_finish_*`) | PASS offline; live `tenants` vs `tenants-api` image inspection `NOT VERIFIED` locally |
| REQ-09 | `tools/verify_tenants_8_3_0_eventstore_8_1_0.py:289-337,622-634,965-975` | `python3 -B tools/tests/test_verify_tenants_8_3_0_eventstore_8_1_0.py -v` (`test_payload_container_digest_comparison_absent_matched_and_mismatched`) | PASS (`not_present_in_public_payload`, `matched`, `release_unverified`, and mismatch failures all verified) |
| REQ-10 | `.github/workflows/verify-tenants-8-3-0-eventstore-8-1-0.yml:62-66`; `tools/verify_tenants_8_3_0_eventstore_8_1_0.py:902-990,1041-1052` | `python3 -B tools/tests/test_verify_tenants_8_3_0_eventstore_8_1_0.py -v` (`test_finish_fail_closed_and_always_withholds_clearance`) | PASS (fail-closed across `PRIOR_STATUS`, all 9 check keys, distinctness, and payload consistency) |

## Review

- **Executed level:** `medium` (independent two-pass review via fresh `research` subagent on the session model; Pass 1 spec-blind, Pass 2 contract/standards audit).
- **Verdict:** Clean — 0 verified defects, 0 rejected findings.
- **Unverified hosted-only boundaries:**
  1. Live authenticated pulls from `registry.hexalith.com` (`tenants:8.3.0`, `tenants-api:8.3.0`, `eventstore:8.1.0`) and Registry Operations pull-only ACL confirmation.
  2. Hosted `github.token` (`permissions: { contents: read }`) acceptance on cross-repository public Actions REST endpoints (`actions/runs`, `actions/jobs`, `actions/artifacts`) during the `release` step (local live `release` check ran unauthenticated against public GitHub API).
  3. Hosted `workflow_dispatch` on `main` (`actions/setup-dotnet` `11.0.101`, `GITHUB_STEP_SUMMARY`, and `actions/upload-artifact` retention).
