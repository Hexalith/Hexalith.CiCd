---
title: '31-1 Shared native build reuse in Builds.Module.Cli'
type: "feature"
created: '2026-12-04'
status: "done"
route: 'dispatch'
baseline_commit: '1c510f636700c21db4633e43f4afb780fc51050d'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/prerequisite-21-native-build-reuse.md'
  - '{project-root}/_bmad-output/specs/spec-cicd/evidence/21/pin-recovery-qualification-2026-12-04.md'
ticket: 311
v6_key: "31-1"
---

## Migrated acceptance contract

Ticket requirement trace — R5, R10. This is the v7 mapping of the original scope, not new verification evidence.

Add an explicit, validated way for Hexalith.Builds.Module.Cli to reuse original audited Release test and composition artifacts in module hooks without restoring or compiling them, while keeping default behavior for existing consumers (R5, R10; AD-2, AD-10, AD-14). Ship and qualify the capability through an authorized Builds release before enabling package-mode native hooks in story 21.

Original v6 acceptance and handoff (story 31-1)

Implement the required shared capability in _bmad-output/implementation-artifacts/prerequisite-21-native-build-reuse.md (inspected interfaces in _bmad-output/specs/spec-cicd/evidence/21/runner-build-reuse.json). Work in references/Hexalith.Builds with CiCd-agent (module-agnostic per AD-2). Bind reused artifacts to source, package cohort, target framework, configuration and composition model; reject missing, stale, foreign or changed bytes; preserve private credential issuance, descriptor ownership, authenticated endpoints, persisted-state observation, cancellation, expiry, cleanup and native TRX validation. Prove reuse across profiles without compiler invocations and mismatch rejection through the same production boundary, then ship through an authorized Builds release. Separate from frozen-created support (done) and grants no Parties adoption or publication authority.


<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Builds `v6.13.1` seals multiple package-mode native profiles into one audited Release receipt, but `ci_pipeline.py`, `run_module_integration.py`, its finalizer, and `Hexalith.Builds.Module.Cli` only run one runner-owned profile and refuse multi-profile manifests like Parties (`platform-package`, `lifecycle-package`, `attached-lifecycle-package`).

**Approach:** Extend the shared integration stage, multi-owner finalizer, `schemas/hexalith.ci.v1.json`, and `Hexalith.Builds.Module.Cli`/`Tooling` in a dedicated `Hexalith.Builds` worktree (from `origin/main` `1c510f636700c21db4633e43f4afb780fc51050d`) so any module can run multiple sealed package profiles — including attached profiles on a real live owner — from one audited Release build with zero extra restore/compilation, per-profile verified reports, and exact cleanup on success, failure, and cancellation.

**Human decisions (2026-12-04):**
- Declare attached profile bindings via an optional additive `nativeAttachedProfiles` object (`{ "<attachedProfile>": "<ownerProfile>" }`, omitted by default, requiring `nativeBuildReuse: true`) in `schemas/hexalith.ci.v1.json` so Parties' unchanged manifest (`f14d6c308108a7509cad1e35c88bb8255e17dea2`) works directly and existing rendered configs stay unchanged.
- Preserve AD-12 fail-fast semantics across independent standalone owners: stop at the first failing project/profile, retain attempted reports, run exact cleanup, and fail.

## Boundaries & Constraints

**Always:**
- Stay module-agnostic (AD-2): no module names or hardcoded profile-name heuristics.
- Preserve single-profile behavior, `domain-ci-v2.yml` fixed `$RUNNER_TEMP/hexalith-ci-owner.json` receipt, default CI withdrawal (`CiJobEndWithdrawsActiveAttachmentBeforeCleanupAsync`), and Public API (`Tools/ci/check_public_api.py`, AD-10).
- Reuse the single Stage 2 `CI_PREPARED_NATIVE_BUILD` + `CI_PREPARED_NATIVE_BUILD_SHA256` with zero extra `dotnet restore` or `dotnet build`.
- Run attached profiles via real admission, `AttachedSuiteSupervisor`, narrowed JWT, private credentials, `TestEnvironmentDescriptor` (`AttachmentExpiresAtUtc`, `OriginalAttachmentRequestId`), and `PreparedNativeBuild` on a real live owner, bounded by the profile's manifest `executionTimeoutSeconds` and remaining job budget.
- Verify each profile's `test-result.json`, `native-*.trx` SHA-256, zero skips, and `minimumExpectedTests[project]`; retain per-profile reports under `TestResults/shared-ci/runner-owned/`.
- Run `exact_down` with empty `remainingResources` across every created owner slot on success, failure, timeout, and `SIGINT`/`SIGTERM`, cleaning remaining slots even if one fails.
- Refuse unpaired source profiles, self/cyclic/chained or unknown attachment bindings, tampered receipts/bytes, and non-allowlisted receipt paths without fallback compilation.

**Never:** Push, release, change `Hexalith.CiCd` `builds-version`/registrations, enable Parties hooks, or edit the 4 pre-existing uncommitted CiCd files.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Behavior | Error Handling |
|----------|--------------|-------------------|----------------|
| Single-profile | 1 package profile, no `nativeAttachedProfiles` | Legacy `$RUNNER_TEMP/hexalith-ci-owner.json` + `runner-owned/` | Tamper/mismatch fails `HXW013` before startup |
| Multi-profile + attach | Standalone owners + `nativeAttachedProfiles` on 1 sealed receipt | 0 restore/build; attached runs on live owner before teardown; per-profile TRX + `test-result.json` verified in `runner-owned/<profile>/` | Nonzero if any profile fails or TRX < `minimumExpectedTests` |
| Owner failure/timeout | Owner fails or times out | Bound attached & later profiles skipped (fail-fast); owner diagnostics retained; exact cleanup | Nonzero (`1`/`124`); zero leftovers |
| Attached failure | Owner passes, attached fails | Owner + attached reports retained; later profiles skipped; owner drains & cleans up | Nonzero; zero leftovers |
| Cancellation | `SIGINT`/`SIGTERM` mid-owner or mid-attached | Tool exits `130` within runner grace; `always()` finalizer drains & runs `exact_down` on all slots | Nonzero if any slot cleanup fails |
| Invalid input | Unpaired source, self/cycle/chain, unknown owner, tampered bytes, arbitrary receipt path | Refused before startup; no fallback compile | `PipelineError` / `ValueError` / `HXW013` |

</frozen-after-approval>

## Code Map

Worktree from `/home/administrator/projects/hexalith/builds` @ `1c510f636700c21db4633e43f4afb780fc51050d`:

- `schemas/hexalith.ci.v1.json` & `Github/lib/ci_config.py` -- add optional `nativeAttachedProfiles` (`minProperties: 1`, `maxProperties: 32`, identifier keys/values matching `^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$`, requires `nativeBuildReuse: true`, rejects self-attachment and chained/cyclic targets).
- `src/libraries/Hexalith.Builds.Module.Cli/ModuleCommandApplication.cs` (L413–583) -- repeatable `--attach-profile` on `test` (incompatible with `--attach-to`, requires v2 `test`); preserve prepared/attach guards.
- `src/libraries/Hexalith.Builds.Tooling/Runtime/ModuleCommandExecutionService.cs` (L1242–1400, L1527–1641) & `Diagnostics/ToolCommandResult.cs` -- verify `PreparedNativeBuild` for `[owner, ...attached]`, defer `RecordTestOutcomeAsync` while `owner.Status == Ready` so `AttachedSuiteCommand.ExecuteAsync` runs each attached suite via live `AttachedSuiteSupervisor`, emit `AttachedResults`, then commit owner outcome and run CI withdrawal/cleanup. Keep default CI withdrawal unchanged when `--attach-profile` is omitted.
- `src/libraries/Hexalith.Builds.Tooling/Workspace/NativeBuildPreparationService.cs` (L239–375) -- reuse existing multi-profile sealing and `ValidateSelection` (`hexalith.native-build.v1`).
- `Github/lib/ci_pipeline.py` (L628–730) -- generalize `runner_owned_project`, `run_integration_tests`, and `finalize_integration_owner` for multi-profile ordinal planning, fail-fast execution, single-profile legacy path, and multi-slot finalization.
- `Github/run-module-integration/run_module_integration.py` (L135–148, L596–597, L775–806, L918–962, L1071–1151) -- preserve `$RUNNER_TEMP/hexalith-ci-owner.json` (`domain-ci-v2.yml` + arbitrary-name refusal), allow `$RUNNER_TEMP/hexalith-ci-owners/<profile>/hexalith-ci-owner.json`, forward `--attach-profile`, verify owner & attached TRX/results, retain per-profile diagnostics, finalize all slots.
- `test/Hexalith.Builds.Module.Tests/` & `Github/{lib,run-module-integration}/tests/` -- C# & Python coverage.

## Tasks & Acceptance

**Execution:**
- [x] `schemas/hexalith.ci.v1.json`, `Github/lib/ci_config.py`, `Github/lib/tests/test_ci_config.py` -- add `nativeAttachedProfiles` closed schema/loader validation and contract fixtures -- module-agnostic (AD-2) declaration without altering existing renders.
- [x] `ModuleCommandApplication.cs`, `ToolCommandResult.cs`, `ModuleCommandExecutionService.cs` -- add `--attach-profile`, verify `[owner, ...attached]` against `PreparedNativeBuild`, run attached suites via real `AttachedSuiteCommand.ExecuteAsync` while owner is `Ready`, emit `AttachedResults`, preserve cleanup/cancellation -- live-owner attachment with 0 recompile.
- [x] `Github/run-module-integration/run_module_integration.py` -- allow strict per-profile receipt slots alongside legacy fixed receipt, forward `--attach-profile`, verify owner + attached TRX floors, retain per-profile diagnostics, finalize all slots -- preserves `domain-ci-v2.yml` and exact cleanup.
- [x] `Github/lib/ci_pipeline.py` -- generalize `runner_owned_project`, `run_integration_tests`, and `finalize_integration_owner` for multi-profile + attached fail-fast execution while keeping single-profile unchanged -- unblocks Parties' 3-profile manifest.
- [x] `test/Hexalith.Builds.Module.Tests/` & `Github/{lib,run-module-integration}/tests/` -- cover 3-profile reuse, 0 restore/compile proof, live attachment descriptor/JWT/expiry/failure/cancellation, per-profile TRX floors, multi-owner cleanup, mismatch refusals, and single-profile parity.

**Acceptance Criteria:**
- Given 1 audited Release receipt sealing 3 package profiles (2 standalone + 1 attached via `nativeAttachedProfiles`), when shared CI runs, then all 3 execute with 0 extra restore/compile, the attached profile runs via real live-owner admission/supervisor with valid attachment descriptor fields, and each profile's TRX report and minimum test floor are verified and retained separately.
- Given owner failure, attached failure, timeout, or `SIGINT`/`SIGTERM`, when in-step cleanup and the `always()` finalizer run, then active attachments drain before owner teardown and every created owner slot completes `exact_down` with empty `remainingResources`.
- Given single-profile manifests, `nativeBuildReuse: false`, or `domain-ci-v2.yml` fixed-receipt calls, when CI and Public API checks run, then behavior, receipt paths, and schema compatibility stay unchanged.

## Implementation Notes

- Dedicated `Hexalith.Builds` worktree created at `/home/administrator/projects/hexalith/builds-story-31-1` on branch `feat/story-31-1-multi-profile-native-reuse` from baseline `1c510f636700c21db4633e43f4afb780fc51050d`. All Builds edits and verification commands run inside that worktree.
- Local release candidate committed at `21cd287d6619d55b9321ba108cfdf0b80f1c429b` (tree `064b802f895b3b951520d845b365ae9e86b1648f`). Verified locally: C# Release targeted suites 409/409 passed (0 skipped), Python config 25/25, pipeline 63/63, `run_module_integration` 84/84, `ci_environment` 45/45, `Tools/ci/check_public_api.py` compatible (2,948 entries vs `v6.13.1`), exact Parties manifest blob `f14d6c308108a7509cad1e35c88bb8255e17dea2` probe passed, and CiCd `tools/render.py --check` passed. No push, release, CiCd pin edit, or Parties hook enablement occurred.

## Spec Change Log

## Review Triage Log

- `[verification-gap #1]` **high -> patch** — Pre-verified: `PlannedAttachedCliAndPreparedRefusalsFailBeforeStartupAsync` passes a non-`receipt.json` file with bogus SHA, rejecting before `ValidateSelection`; add a test with a valid digest-matching `receipt.json` sealing only the owner profile alongside `--attach-profile`, asserting pre-startup `HXW013` and `Starts == 0`.
- `[verification-gap #2]` **high -> patch** — Pre-verified: `finalize_all` legacy `$RUNNER_TEMP/hexalith-ci-owner.json` path is never executed unmocked; add an unmocked `finalize_all` test covering legacy receipt cleanup and exception isolation across legacy and slot cleanups.
- `[verification-gap #3]` **medium -> patch** — Pre-verified: `seal_native_build` validation of `nativeAttachedProfiles` (`ci_pipeline.py:414-418`) has no test; add `seal_native_build` refusal subtests for unknown/source-only attached and owner profiles with 0 `run_command` calls.
- `[verification-gap #4]` **medium -> patch** — Pre-verified: `ToolDiagnosticFormatter.FormatHuman` for `AttachedResults` has zero test coverage; add a human-format unit test in `ModuleCommandApplicationTests.cs`.
- `[verification-gap #5]` **medium -> patch** — Pre-verified: `--attach-profile` pre-startup refusals for `--evidence`, `--candidate-request`, mode mismatch, `RequiresOwnerGate`, and incompatible suites are untested; extend `PlannedAttachedCliAndPreparedRefusalsFailBeforeStartupAsync`.
- `[verification-gap #6]` **medium -> patch** — Pre-verified: `run_integration` pre-launch `ValueError` guards (`attached_profiles` + `owners`, `attached_minimum_tests`, `attached_evidence`) are untested; add pre-launch refusal tests in `test_run_module_integration.py`.
- `[verification-gap Other]` / `[blind-hunter #1]` / `[edge-case-hunter #5, #10]` **high -> patch** — Verified in `run_module_integration.py:619-663, 1372-1381`: `retain_attached_artifacts` falls through from `attached_evidence` to `slot_evidence_root`, permits collision with owner/sibling slot dirs, allows duplicate profile overwrite, and silently skips malformed entries; `run_integration` allows `attached_evidence` to collide with `evidence` or sibling destinations. Enforce strict allowlist when `attached_evidence` is supplied, block owner/slot directory collisions, reject duplicate/malformed entries, and reject colliding `attached_evidence` paths.
- `[blind-hunter #2]` **high -> patch** — Verified in `run_module_integration.py:803-828, 915` and `NativeTestHandoff.cs:82`: attached children carry `HEXALITH_G4_RUN_ID=<attachedRunId>`, so `unowned_survivors(record, owner["runId"])` kills surviving attached children before `exact_down` withdraws attachments. Protect verified `attachedRunId`s from `attachments.json` alongside `owner["runId"]`.
- `[blind-hunter #3]` / `[edge-case-hunter #6]` **high -> patch** — Verified in `run_module_integration.py:930-965`: `finalize_all` gives each slot the full `DOWN_TIMEOUT_SECONDS` sequentially without sharing a deadline across slots, risking 4-minute finalizer step expiry before active/interrupted slots run `exact_down`. Share a single monotonic deadline across `finalize_all` and finalize slots lacking a verified `cleanup-*.json` before re-verifying already-cleaned slots.
- `[blind-hunter #4]` **medium -> patch** — Verified in `run_module_integration.py:657-660, 538-558`: `retain_attached_artifacts` writes `test-result.json` before `retain_declared_diagnostics` verifies TRX/diagnostic digests, and `validate_diagnostic_attached` skips `attemptId` format/distinctness check when `attempt_id is None`. Verify declared diagnostics before writing `test-result.json`, and always require a valid 32-hex `bindings.run.attemptId` distinct from `owner["attemptId"]`.
- `[blind-hunter #5]` / `[edge-case-hunter #8]` **medium -> patch** — Verified in `run_module_integration.py:1142-1175`: `verify_shared_owner_result` silently ignores non-dict entries and duplicate `attachedRunId`s in `attachments.json`, allows extra unplanned entries, and omits checks for `item["status"] == "completed"`, `attachment["outcome"] == "passed"`, `durable["endReason"] == "terminal-outcome"`, `relayed_execution["attemptId"] == attempt_id`, and clean `durable["termination"]` (`failures == []`, `leftoverWorkIds == []`). Enforce all of these.
- `[blind-hunter #6]` **medium -> patch** — Verified in `ModuleCommandExecutionService.cs:1559-1570, 1650`: appending `attachedOutcome.Diagnostics` to `result.Diagnostics` before deferred `RecordTestOutcomeAsync` leaks attached rule IDs into owner `selected-test.json` and `lifecycle-*.json`. Snapshot clean owner `ownerResult` before the attached loop and pass it to `RecordTestOutcomeAsync`.
- `[blind-hunter #7]` / `[edge-case-hunter #1, #11]` **high -> patch** — Verified in `ModuleCommandExecutionService.cs:1497-1650`, `CompositionEngine.cs:868-882`, and `schemas/hexalith.test-result.v1.json:1495-1509`: on mid-attached cancellation, deferred `RecordTestOutcomeAsync` converts `result` to `cancelled` (`HXC130`) while retaining `native.TerminalCause = "tests-completed"`, failing `TestResultWriter` schema validation (`HXT008`) and dropping owner `test-result.json`. Pass `terminalCause: cancellationToken.IsCancellationRequested ? "run-cancelled" : native?.TerminalCause ?? fallbackTerminalCause`. (Keeping `selected-test.json` deferred until attached runs finish is intentional per `Design Notes` because `CompositionAttachAdmission.CheckOwnerState` refuses admission once `selected-test.json` exists.)
- `[blind-hunter #8]` **false** — `schemas/hexalith.module-manifest.v2.json:1364-1368` bounds `executionTimeoutSeconds` to `1..14400`, identical to `CompositionAttachment.MaximumHoldSeconds` (`14400`), and the spec requires bounding holds to the profile's manifest `executionTimeoutSeconds` and remaining job budget rather than adding hidden startup margin.
- `[blind-hunter #9]` **medium -> patch** — Verified in `ToolDiagnosticFormatter.cs:162-175`: `AppendField(builder, "test-result", result.TestResultPath)` runs after the `\nattached-profile=...` loop, appending the owner's `test-result` onto the last attached profile's line. Move owner `test-result` before the `AttachedResults` loop.
- `[blind-hunter #10]` / `[edge-case-hunter #2]` **medium -> patch** — Verified in `ModuleCommandExecutionService.cs:159, 1525-1534`: refusing `--attach-profile` + `--evidence` still passes `evidencePath` to `WriteResultAsync` (writing an evidence file on disk), and pre-start cancellation leaves `attachedResults = []` instead of `null` while omitting `plannedAttachedFailure.Diagnostics` from `batchDiagnostics`. Suppress `evidencePath` on `--attach-profile` refusal, add `plannedAttachedFailure.Diagnostics` to `batchDiagnostics`, and keep `attachedResults` `null` when empty.
- `[edge-case-hunter #3]` **medium -> patch** — Verified in `ModuleCommandExecutionService.cs:1979-1987`: if cleanup fails after an attached hold expires (`status == "withdrawn"`), overwriting `Status` with `plannedAttachedFailure.Status` masks the cleanup failure. Preserve `failed` status/outcome when owner cleanup/evidence failed (`result.Outcome.ExitCode != ToolExitCode.Success`).
- `[blind-hunter #11]` / `[edge-case-hunter #7]` **medium -> patch** — Verified in `run_module_integration.py:930-965`: `finalize_all` prints unescaped `entry.name` (allowing newline/workflow-command injection) and skips `job_status` validation when idle. Validate `job_status` upfront and escape `entry.name` with `repr()`.
- `[blind-hunter #12]` **low -> rejected** — `run_module_integration.py` CLI (`main()`) is only used by legacy `domain-ci-v2.yml` (which does not use `--attach-profile` or `finalize_all`); adding new CLI flags would add unnecessary public surface. (Rejecting `attached_minimum_tests` when `not prepared_native_build` and rejecting empty `profiles` per `edge-case-hunter #9` are handled as trivial patches.)
- `[edge-case-hunter #9]` **medium -> patch** — Verified in `run_module_integration.py:1358-1361`: `run_integration` with `profiles=[]`, `attached_profiles=[...]`, and `prepared_native_build=False` passes `profiles + attached` to `selected_manifest` and launches `hexalith-module test` with zero `--profile` flags. Require `if not profiles: raise ValueError(...)`.
- `[edge-case-hunter #4]` **medium -> patch** — Verified in `ci_pipeline.py:666-668`: non-string/unhashable `test["entry"]` raises uncaught `TypeError` on `{project for project, _ in package}` outside the `try` block. Validate `isinstance(test["entry"], str)` inside the `try` block.
- `[blind-hunter #13]` **low -> patch (batch split) / false (seal_native_build)** — In `ci_pipeline.py:798-808`, flushing `direct_batch` on an attached-only project with no owner splits contiguous direct batches (trivial 2-line fix: `if not owners_by_project.get(project): continue`). For `seal_native_build`, `prepare-native-build` immediately runs full manifest/profile validation via `PlatformManifestValidator` right after line 418.
- `[blind-hunter #14]` **low -> patch** — Verified in `README.md:374-375`: still states "The selected manifest must declare one native package suite for a classified integration project", which now contradicts multi-profile support and `nativeAttachedProfiles`. Update those sentences in `README.md`.

## Design Notes

- **Why `--attach-profile` runs before `RecordTestOutcomeAsync`:** `CompositionAttachAdmission.CheckOwnerState` (`CompositionAttachAdmission.cs:353–378`) refuses admission (`HXR035 owner-passed`) once `selected-test.json` records a terminal owner outcome, and CI teardown withdraws attachments immediately. Deferring `RecordTestOutcomeAsync` until planned `--attach-profile` suites finish via `AttachedSuiteCommand.ExecuteAsync` eliminates races, exercises real admission/JWT/descriptor/`PreparedNativeBuild`, keeps one gated `ToolSession` per owner, and preserves default CI withdrawal when `--attach-profile` is omitted.
- **Strict slot allowlist:** Keep `$RUNNER_TEMP/hexalith-ci-owner.json` for single-profile and `domain-ci-v2.yml`; allow only `$RUNNER_TEMP/hexalith-ci-owners/<profile>/hexalith-ci-owner.json` (valid identifier, no traversal/symlinks) for multi-profile slots so arbitrary filenames stay rejected.

## Verification

**Commands (in dedicated `Hexalith.Builds` worktree, with `run-with-temp`):**
- `run-with-temp dotnet test --project test/Hexalith.Builds.Module.Tests/Hexalith.Builds.Module.Tests.csproj -c Release` -- expected: all pass, 0 skips.
- `run-with-temp python3 Tools/ci/run_python_tests.py` -- expected: all Python suites pass.
- `uv run --locked --script Tools/ci/check_public_api.py` -- expected: exit 0 vs latest stable tag.
- `actionlint` / `zizmor` if workflow/action files change; clean commitlint; no pushes, releases, or Parties/CiCd edits.

## Prior builds

- [spec-31-1-shared-native-build-reuse.md](../../../archive-v6/implementation-artifacts/spec-31-1-shared-native-build-reuse.md) (original status `in-progress`). The unchanged record preserves prior criteria, implementation and review history.
