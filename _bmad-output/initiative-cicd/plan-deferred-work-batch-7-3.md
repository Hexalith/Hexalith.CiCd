---
title: 'Deferred Work Priority Batch 3 (7 Cross-Repo Items)'
type: feature
ticket: ''
created: '2026-12-13'
status: built
baseline_revision: '3dde1459043925fd616d47e58be389ade1f35cd7'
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
  - references/Hexalith.Builds/AGENTS.md
  - references/Hexalith.McpCli/AGENTS.md
  - _bmad-output/initiative-cicd/deferred-work.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** 45 deferred-work entries remain open in `_bmad-output/initiative-cicd/deferred-work.md`. Both high-severity entries (`DW-44`, `DW-65`) require external maintainer/owner administration, and five medium/low items (`L22`, `DW-58`, `L832`, `L835`, `DW-63`) are already resolved on current submodule `main` branches, leaving seven top-priority verified defects across `references/Hexalith.Builds` (`DW-1`, `DW-22`, `L623`) and `references/Hexalith.McpCli` (`DW-48`, `DW-59`, `DW-62`, `DW-64`).

**Approach:** Implement each of the seven items fully in its own dedicated subagent, verify each with targeted real-process/.NET/Python tests and commit checks, and commit each separately in its owning repository with a Conventional Commit referencing the item plus a paired ledger update in `Hexalith.CiCd` (`_bmad-output/initiative-cicd/deferred-work.md`) recording the full 40-char commit SHA. Success signal: all seven items have separate verified commits, targeted `.NET`/Python/`commitlint`/`check_evidence.py` checks pass, all blocked or already-fixed higher/peer items are accounted for as skipped, and the remaining open deferred-work count is exact.

## Boundaries & Constraints

**Always:**
- Implement each of the 7 items in a dedicated subagent and commit each separately with a Conventional Commit referencing the item (`DW-1`, `DW-22`, `L623`, `DW-48`, `DW-59`, `DW-62`, `DW-64`).
- Follow each repository's commit and hygiene conventions (`Hexalith.Builds` validates commit subjects with `npx --no-install --ignore-scripts commitlint --verbose` and rejects `chore:`; `Hexalith.CiCd` uses Conventional Commits and `tools/check_evidence.py`; `Hexalith.McpCli` requires every new guard to have a test that fails when the guard is removed).
- Wrap scratch-producing test commands with `run-with-temp` and keep all temporary fixtures under `$TMPDIR` (never hardcoded `/tmp/...`).
- Preserve all historical evidence text verbatim in `_bmad-output/initiative-cicd/deferred-work.md`; append only `status: done 2026-12-13` and `resolution:` lines with full 40-char commit SHAs.
- If any item turns out blocked during implementation, skip it, note why, and take the next priority actionable item (`L627`: option-safe `tests.additional` SDK paths in `references/Hexalith.Builds/Github/lib/ci_pipeline.py`) so 7 items complete in total.

**Never:**
- Push commits to `origin/main` in any repository, or advance `Hexalith.CiCd` submodule gitlinks to unpushed local submodule commits.
- Edit `rendered/**`, `*.py.lock`, `.github/workflows/**`, or `<!-- hexalith-cicd:begin/end -->` blocks in module checkouts.
- Introduce `unittest.skip*`, weaken existing assertions/guards, or replace real-process/filesystem tests with mocks.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| DW-1 | Workspace nested under ancestor Git repo | `PlatformManifestTestWorkspace` created when `$TMPDIR` lies inside a Git repository or worktree | `ManifestPathValidator.FindRepositoryRoot` resolves `workspace.Root` rather than climbing into the ancestor repo | Existing manifest tests remain isolated and pass |
| DW-22 | Attached child mutates owner routing-catalog proofs | Attached child modifies `platform-components/<env>-catalog` bytes before exiting | `NativeTestExecutor` re-verifies post-exit proof bytes against pre-launch `SelectedRoutingCatalogSnapshot` and rejects drift | Fails closed with diagnostic before later attachments trust proofs |
| L623 | Unmaterialized catalog with conditioned `PackageVersion` | `CompositionDeclarationOptions.CatalogPackageVersion` reads `Directory.Packages.props` with conditioned `<ItemGroup>` and no `catalog-versions.json` | Conditioned `<PackageVersion>` (e.g., `Hexalith.Platform.TestExtension`) is excluded from default catalog lookup (`null`) | Unconditional entries still resolve cleanly |
| DW-48 | Post-consumer staged package byte tampering | `smoke_bootstrap_consumer.py` mutates staged `.nupkg` bytes while keeping receipt intact | `ProductControllerTests` triggers `product_ci.package_checks` post-consumer `check_prepared_with_digest` | Raises `ValueError`; removing line 151 fails the test |
| DW-59 | Standalone live run or failed prepare scratch cleanup | `tools/live-topology/ci.py` fails in `prepare()` or finishes/fails standalone `run()` | Deletes `privateDirectory` (`live-*`) while preserving `evidence`; split `run_boundary()` retains `privateDirectory` for `run_remaining()` | Cleanup runs in `except`/`finally` without masking primary failure |
| DW-62 | Nested platform test credentials & artifact capture | `scripts/run-paired-platform-tests.py` runs with credential env vars (`NUGET_*`, tokens) and secrets in child stdout/stderr/XML | Strips credential env vars via `is_credential_variable`; stages XML privately and redacts stdout/stderr/XML/`command.json` before retention | Fails closed if redaction cannot complete |
| DW-64 | Repeated `SIGTERM` during subprocess cleanup | Second `SIGTERM` arrives while `product_process.run` is inside `supervisor.close` with an owned detached descendant and a foreign process | Owned detached descendant is still killed and reaped while the foreign process survives | No leaked owned descendant processes |

</frozen-after-approval>

## Code Map

- `references/Hexalith.Builds/test/Hexalith.Builds.Module.Tests/PlatformManifestTestWorkspace.cs` -- Test workspace root creator (L21-26); currently lacks a `.git` boundary marker. Used by **DW-1**.
- `references/Hexalith.Builds/src/libraries/Hexalith.Builds.Tooling/Manifest/ManifestPathValidator.cs` -- `FindRepositoryRoot` (L23-42) climbs parents for `.git` or `Hexalith.Builds.slnx`. Do not weaken production validator; isolate the test workspace. Used by **DW-1**.
- `references/Hexalith.Builds/test/Hexalith.Builds.Module.Tests/AttachAdmissionTests.cs` -- `CiSessionPreservesAppHostUntilWithdrawalCanBeVerifiedAsync` (L1841-1875) & `ReadyOwnerAsync` (L2064). Used by **DW-1**.
- `references/Hexalith.Builds/src/libraries/Hexalith.Builds.Tooling/Runtime/NativeTestExecutor.cs` -- `ExecuteSelectedAsync` (L415-858), pre-launch `SelectedRoutingCatalogSnapshot.ReadAsync` (L543), workspace exposure (L564). Used by **DW-22**.
- `references/Hexalith.Builds/src/libraries/Hexalith.Builds.Tooling/Runtime/SelectedRoutingCatalogSnapshot.cs` -- Routing-catalog proof snapshot reader/comparison (L29-65). Used by **DW-22**.
- `references/Hexalith.Builds/test/Hexalith.Builds.Module.Tests/NativeTestExecutorTests.cs` & `SelectedRoutingCatalogSnapshotTests.cs` -- Attached execution and routing-catalog snapshot tests (L906-1005). Used by **DW-22**.
- `references/Hexalith.Builds/src/libraries/Hexalith.Builds.Tooling/Runtime/CompositionDeclarationOptions.cs` -- `CatalogPackageVersion` (L143-168), `ReadDefaultCatalogProperty` (L206-215, reuse unconditional-ancestor check pattern), `ReadCatalogPackageVersion` (L238-262). Used by **L623**.
- `references/Hexalith.Builds/test/Hexalith.Builds.Module.Tests/Workspace/CompositionCatalogPackageViewTests.cs` -- Default catalog package lookup tests (L510-524). Used by **L623**.
- `references/Hexalith.McpCli/scripts/product_ci.py` -- `package_checks` post-consumer `check_prepared_with_digest` (L151). Used by **DW-48**.
- `references/Hexalith.McpCli/scripts/tests/test_product_ci.py` -- `ProductControllerTests` (L142-155, L313-334) and paired platform tests (L990+). Used by **DW-48** and **DW-62**.
- `references/Hexalith.McpCli/tools/live-topology/ci.py` -- `prepare` `privateDirectory` creation (L974) and `except` (L1397-1400), `run_boundary`, `run_remaining`, standalone `run` (L2187-2237). Used by **DW-59**.
- `references/Hexalith.McpCli/tools/live-topology/test_ci.py` -- Live-topology `ci.py` unit/process test suite. Used by **DW-59**.
- `references/Hexalith.McpCli/scripts/run-paired-platform-tests.py` -- `run_tests` env filtering and artifact writing (L47-88); reuse `scripts/smoke-paired-tool.py:57` and `evidence_redaction` (`is_credential_variable`, `require_evidence_credentials`, `sanitized`, `sanitized_xml`, `sanitized_values`). Used by **DW-62**.
- `references/Hexalith.McpCli/scripts/product_process.py` -- `run` (L551-555), `_fallback_cleanup` (L494-512), `kill_owned_group` (L386-394), `LinuxTree`. Used by **DW-64**.
- `references/Hexalith.McpCli/scripts/tests/test_product_process.py` -- Real-process subprocess cleanup tests. Used by **DW-64**.
- `_bmad-output/initiative-cicd/deferred-work.md` -- Ledger entries at L26 (`DW-1`), L206 (`DW-22`), L623 (`L623`), L656 (`DW-48`), L766 (`DW-59`), L794 (`DW-62`), L812 (`DW-64`). Baselines: CiCd `3dde1459043925fd616d47e58be389ade1f35cd7`, Builds `7215ef9d9fc32064b8cbae596026d9729df78184`, McpCli `2814add1a942589ca5f7fd7283e2b3b756466200`.

## Tasks & Acceptance

**Execution:**
- [x] `references/Hexalith.Builds/test/Hexalith.Builds.Module.Tests/PlatformManifestTestWorkspace.cs` (subagent 1, commit 1: **DW-1**) -- Isolate `PlatformManifestTestWorkspace.Root` with a `.git` boundary marker (verifying no test depends on missing `.git`) and add a regression test proving `ManifestPathValidator.FindRepositoryRoot` does not escape into an enclosing Git repo; commit in Builds and record SHA in `_bmad-output/initiative-cicd/deferred-work.md`.
- [x] `references/Hexalith.Builds/src/libraries/Hexalith.Builds.Tooling/Runtime/NativeTestExecutor.cs` & `SelectedRoutingCatalogSnapshot.cs` & tests (subagent 2, commit 2: **DW-22**) -- Re-verify on-disk routing-catalog proof bytes against the pre-launch `SelectedRoutingCatalogSnapshot` after attached child execution, failing closed on tamper/drift, and add a regression test in `NativeTestExecutorTests.cs`/`SelectedRoutingCatalogSnapshotTests.cs`; commit in Builds and record SHA in `_bmad-output/initiative-cicd/deferred-work.md`.
- [x] `references/Hexalith.Builds/src/libraries/Hexalith.Builds.Tooling/Runtime/CompositionDeclarationOptions.cs` & `Workspace/CompositionCatalogPackageViewTests.cs` (subagent 3, commit 3: **L623**) -- Require unconditional `<PackageVersion>` and unconditional ancestor elements in `ReadCatalogPackageVersion` (matching `ReadDefaultCatalogProperty`), and add unmaterialized conditioned-`ItemGroup` unit tests; commit in Builds and record SHA in `_bmad-output/initiative-cicd/deferred-work.md`.
- [x] `references/Hexalith.McpCli/scripts/tests/test_product_ci.py` (subagent 4, commit 4: **DW-48**) -- Add a `ProductControllerTests` test mutating staged `.nupkg` bytes during `smoke_bootstrap_consumer.py` while leaving the receipt intact, verifying `package_checks` raises `ValueError` at `scripts/product_ci.py:151` and confirming test sensitivity if line 151 is omitted; commit in McpCli and record SHA in `_bmad-output/initiative-cicd/deferred-work.md`.
- [x] `references/Hexalith.McpCli/tools/live-topology/ci.py` & `test_ci.py` (subagent 5, commit 5: **DW-59**) -- Clean `privateDirectory` on failed `prepare()` (after writing receipt) and in standalone `run()`'s `finally` after `collect_live_diagnostics` while preserving `evidence` and leaving split `run_boundary()` intact; add tests in `test_ci.py`; commit in McpCli and record SHA in `_bmad-output/initiative-cicd/deferred-work.md`.
- [x] `references/Hexalith.McpCli/scripts/run-paired-platform-tests.py` & `scripts/tests/test_product_ci.py` (subagent 6, commit 6: **DW-62**) -- Filter child env via `evidence_redaction.is_credential_variable`, call `require_evidence_credentials`, stage XML privately, and redact stdout/stderr/XML/`command.json` via `sanitized`/`sanitized_xml`/`sanitized_values` before artifact retention; add tests in `test_product_ci.py`; commit in McpCli and record SHA in `_bmad-output/initiative-cicd/deferred-work.md`.
- [x] `references/Hexalith.McpCli/scripts/product_process.py` & `scripts/tests/test_product_process.py` (subagent 7, commit 7: **DW-64**) -- Harden `product_process.run` / `_fallback_cleanup` / `LinuxTree` so a repeated `SIGTERM` during `supervisor.close` still kills and reaps owned detached descendants without touching foreign processes; add a Linux repeated-`SIGTERM` fixture test; commit in McpCli and record SHA in `_bmad-output/initiative-cicd/deferred-work.md`.

**Acceptance Criteria:**
- DW-1: WHEN `PlatformManifestTestWorkspace` runs under an ancestor Git repository, `ManifestPathValidator.FindRepositoryRoot` shall resolve `workspace.Root` and `AttachAdmissionTests` plus the new isolation regression test shall pass.
- DW-22: WHEN an attached child modifies owner `platform-components/<env>-catalog` proof files before exiting, `NativeTestExecutor` shall detect the byte mismatch against the pre-launch snapshot and fail closed.
- L623: WHEN `CompositionDeclarationOptions.CatalogPackageVersion` inspects a catalog without `catalog-versions.json`, it shall return `null` for packages inside conditioned `<ItemGroup>`/`<PackageVersion>` elements while still returning unconditional package versions.
- DW-48: WHEN staged `.nupkg` bytes change during consumer execution while the receipt stays intact, `ProductControllerTests` shall prove `product_ci.package_checks` rejects the tampered package via its post-consumer byte check.
- DW-59: WHEN standalone live execution finishes or `prepare()` fails, `tools/live-topology/ci.py` shall remove `privateDirectory` (`live-*`) while preserving `evidence`, without deleting `privateDirectory` during split `run_boundary()`.
- DW-62: WHEN `scripts/run-paired-platform-tests.py` executes with credential environment variables and secret strings in child output/XML, it shall strip credential env vars from the child and persist only redacted stdout, stderr, XML, and `command.json`.
- DW-64: WHEN a second `SIGTERM` interrupts `product_process.run` during `supervisor.close`, every owned detached descendant shall be terminated and reaped while an unrelated foreign process survives.
- Integrity: WHEN all seven items are committed separately and recorded in `_bmad-output/initiative-cicd/deferred-work.md`, `tools/check_evidence.py`, Builds `commitlint`, and all targeted `.NET`/Python test suites shall pass with zero pushed commits and zero unintended gitlink bumps.

## Implementation Notes

- **Task 1 (DW-1):** `Hexalith.Builds` `f770736f2de6101274619e6067a24e82e298feaf` + `Hexalith.CiCd` ledger `d68fbdee21c1108c8f2fdc9f9347416f20861afd`. Isolated `PlatformManifestTestWorkspace.Root` with a root `Hexalith.Builds.slnx` boundary marker (avoiding an empty `.git` directory that would trip `WorkspaceRootResolver.HasGitMarker` on real `git rev-parse`), added `PlatformManifestTestWorkspace.CreateUnder`, and added `WorkspaceIsolatesRepositoryRootFromEnclosingGitAncestor` (`directory` and `file` `.git` ancestor cases).
- **Task 2 (DW-22):** `Hexalith.Builds` `325adb7fd5cc6d424b62a743cb47d61e87d8e407` + `Hexalith.CiCd` ledger `49f2f2a1c971d619cd85acbb9f364e288d973821`. Added `SelectedRoutingCatalogSnapshot.VerifyUnchangedAsync` and wired post-exit verification in `NativeTestExecutor.ExecuteSelectedAsync` failing closed with `HXT008` (`ToolExitCode.EvidenceSchemaOrPolicy`) on drift/tamper; added 14 unit cases and 6 end-to-end attached execution cases.
- **Task 3 (L623):** `Hexalith.Builds` `6f39e33adbd8fcfe4fd1c8ec2c47a227bdd252ad` + `Hexalith.CiCd` ledger `4db6f3a101cf6d61c3623dcd95defba27e6b97a5`. Extracted `HasUnconditionalAncestors`, scoped unmaterialized `ReadCatalogPackageVersion` to direct `<Project>/<ItemGroup>/<PackageVersion>` elements without `Condition` on element or ancestors, and added 11 unmaterialized catalog cases.
- **Task 4 (DW-48):** `Hexalith.McpCli` `4ef60073d62f9d18db5704c1f335595290c83079` + `Hexalith.CiCd` ledger `985ac6e924a84d5e1f9ee4aa0f4224601c7f7ea4`. Added `ProductControllerTests.test_controller_refuses_mutated_package_bytes_after_consumer_succeeds` exercising `product_ci.py:151` post-consumer byte check (sensitivity confirmed by removing line 151 in an isolated `$TMPDIR` copy).
- **Task 5 (DW-59):** `Hexalith.McpCli` `fa7e0713168030a0cbf6fb8b16b90ca4e55851c6` + `Hexalith.CiCd` ledger `4ba48f65b8e7946642bc9d23702fab41be1300a8`. Added path-safe `remove_private_directory` / `cleanup_private_directory` cleaning `privateDirectory` after failed `prepare()` receipt save and in `run()`/`run_remaining()` `finally` after `collect_live_diagnostics()` while retaining `privateDirectory` during split `run_boundary()`; added 5 test methods in `test_ci.py`.
- **Task 6 (DW-62):** `Hexalith.McpCli` `c299d27dd45f24c94642ab7d9193cd2b3f67e3a3` + `Hexalith.CiCd` ledger `6a002bd3dbe33e734b95ccb076278ed9c1767e3e`. Enforced `require_evidence_credentials(host_env)`, stripped `EVENTSTORE_*`/`MCPCLI_*`/`NUGET_*`/`is_credential_variable` keys from child env, privately staged XML, redacted stdout/stderr/XML/`command.json`/`suite-outcomes.json`/errors, and added 4 `ProductPlatformTests` methods.
- **Task 7 (DW-64):** `Hexalith.McpCli` `88e0969ceae5bf6a336ea8575f9825bdcb0f4274` + `Hexalith.CiCd` ledger `73545460f53bc8f7edd364d3fef8d4c80757e944`. Added post-`Popen` POSIX `_CancellationGuard`, `LinuxTree.force_kill_owned`, and `close(child, 0)` escalation on interrupted `close()`, verified with real-process repeated-`SIGTERM` and interrupted-`close`/fallback tests in `test_product_process.py`.
- **Coordinator verification (step-03):** Builds `.NET` MTP suite (`AttachAdmissionTests`, `PlatformManifestValidationTests`, `NativeTestExecutorTests`, `SelectedRoutingCatalogSnapshotTests`, `CompositionCatalogPackageViewTests`, `DirectCatalogDeclarationTests`) 554/554 passed (0 skipped); `test_product_ci.py` 38/38 passed; `test_ci.py` 206/206 passed; `test_product_process.py` 29/29 passed; Builds `commitlint` 3/3 passed; `tools/check_evidence.py` passed (`3dde1459..73545460`).
- **Review patches & final verification (step-04):** Applied all 6 Pass 1 `quick`-lens patches (`Hexalith.Builds` `ee128dfe865045c91c535fa124ac08e1f6c68f10` for DW-22, `2b09bebba05f6730e2a060b2abaab0533745f56b` for L623; `Hexalith.McpCli` `1fbcd3a3cbfff1331b3e84a6dcc9aba8e9008546` for DW-64, `7151fcbd5d6d1730cb99abd5bf25feb30554a85c` for DW-59, `d9e252e4caaa663d8f0b3396ab6f91928271901a` for DW-62; `Hexalith.CiCd` ledger commits `a891e01ec530ef0fe3f82118b5de3ba6339c61df`, `c7b62f3ebd457e4d262c6843e7c8b74d42725257`, `d9d45cb74d98b6d22024a8b9b6b67dd696cb3437`). Re-ran full verification suite after patches: Builds `.NET` MTP suite 639/639 passed (0 skipped); `test_product_ci.py` 38/38 passed; `test_ci.py` 206/206 passed; `test_product_process.py` 32/32 passed; Builds `commitlint` 5/5 passed; `tools/check_evidence.py` passed (`3dde1459..d9d45cb7`).

## Plan Change Log

## Review Triage Log

### Pass 1 (`quick` lens — 2026-12-13)
- Verdict counts: `high: 4`, `medium: 2`, `low: 0`, `false: 0`, `maybe-false: 0`.
- `references/Hexalith.Builds/src/libraries/Hexalith.Builds.Tooling/Runtime/NativeTestExecutor.cs:543,805-807,849-860` & `AttachedSuiteSupervisor.cs:405-491` (`DW-22`) — **high**, route: `patch` — Verified: `NativeTestExecutor` compares post-exit proofs only against the current attached run's own pre-launch read and neither `AttachedSuiteSupervisor` nor `CompositionRunSession` captures an owner baseline before admitting attachments, so if attached run #1 tampers with `platform-components/<env>-catalog/*` and fails `HXT008`, attached run #2 reads the tampered bytes as its baseline and passes. Patch: capture the owner's `SelectedRoutingCatalogSnapshot` once in `AttachedSuiteSupervisor` before admitting attachments (stored on an internal property of `CompositionRunSession`), verify on-disk proofs against that owner baseline before launch and after exit in `NativeTestExecutor`, and add a two-attachment tamper test.
- `references/Hexalith.Builds/src/libraries/Hexalith.Builds.Tooling/Runtime/CompositionDeclarationOptions.cs:254-259` & `Props/Directory.Packages.props:13,206,407-409` (`L623`) — **high**, route: `patch` — Verified: rejecting every `<PackageVersion>` with a non-whitespace `Condition` breaks unmaterialized default-view lookups for `Hexalith.EventStore.Contracts` (L206), `Microsoft.Build`, `Microsoft.Build.Framework`, and `Microsoft.Build.Locator` (L407-409), whose conditions evaluate to true in MSBuild's default view. Patch: add a bounded private default-view MSBuild condition evaluator in `CompositionDeclarationOptions` (using `ReadDefaultCatalogProperty`, `""` for unset properties/default `MSBuildProjectName`, `==`/`!=`/`or`/`and`/`!`/`true`/`false`/`StartsWith`/`EndsWith`/`Equals`/parentheses, failing closed on unsupported expressions) so real default-view packages resolve while `Hexalith.Platform.TestExtension` and false conditions stay `null`, and add real-catalog assertions for all four packages.
- `references/Hexalith.McpCli/scripts/product_process.py:678-697,815-822` (`DW-64`) — **high**, route: `patch` — Verified: `guard.close()` in the inner `finally:` unblocks pending `SIGTERM`/`SIGINT` and invokes deferred handlers before `if cleanup_errors:`, letting a repeated `SIGTERM` mask `RuntimeError('Product process cleanup failed; see ...')`. Patch: prevent deferred/pending cancellation re-delivery from masking non-empty `cleanup_errors` while still restoring handlers and unmasking signals, and add a repeated-`SIGTERM` + `cleanup_errors` test.
- `references/Hexalith.McpCli/scripts/product_process.py:399-403,418-476,700-723` (`DW-64`) — **high**, route: `patch` — Verified: `_fallback_cleanup` calls `force_kill_owned(child)` before `child.wait(timeout=5)` while `force_kill_owned` breaks immediately if `targets` holds only `child.pid` with `returncode is None` (missing detached grandchildren reparented on `child` exit), and `_best_effort_owned` silently returns `{}` if `owned()` fails before `_known_owned` is populated. Patch: reap `child` before (or re-run) `force_kill_owned`, surface `owned()` failures in `force_kill_owned` while probing direct children safely without touching baseline, and add regression tests covering 1st-call `owned()` failure and post-`child.kill()` reparented grandchildren.
- `references/Hexalith.McpCli/scripts/product_process.py:570-584,772-780` (`DW-64`) — **medium**, route: `patch` — Verified: `WindowsJob.close` unconditionally calls `CloseHandle(self.handle)` in `finally` without clearing `self.handle`, so retrying `supervisor.close(child, 0)` after `SystemExit`/`KeyboardInterrupt` operates on and double-closes a closed job handle. Patch: manage `WindowsJob.handle` lifecycle safely so an interrupted `close(child, grace)` keeps the handle valid for `close(child, 0)` (or closes once via a tracked `None` guard) and add a unit test with a fake `WindowsJob`.
- `references/Hexalith.McpCli/tools/live-topology/ci.py:193-194` & `scripts/run-paired-platform-tests.py:50-51` (`DW-59`, `DW-62`) — **medium**, route: `patch` — Verified: neither the symlinked `expected_parent` guard in `remove_private_directory` nor the `not staged_xml.is_file()` non-regular-file guard in `_stage_redacted_xml` has a test that fails when the guard is removed, violating `references/Hexalith.McpCli/AGENTS.md:124`. Patch: add a symlinked-`expected_parent` test in `test_ci.py` and a directory-at-`staged_xml` test in `test_product_ci.py`.

## Design Notes

- **DW-1 workspace boundary:** Verify whether any test in `Hexalith.Builds.Module.Tests` expects `PlatformManifestTestWorkspace` to have no `.git` marker before adding `.git` inside `Root` (e.g., an empty `.git` directory or marker file matching `ManifestPathValidator.FindRepositoryRoot`). Add a focused test creating a nested workspace inside a temporary ancestor directory containing `.git` to prove containment deterministically.
- **DW-22 post-exit proof re-verification:** Keep the pre-launch `SelectedRoutingCatalogSnapshot` read at `NativeTestExecutor.cs:543`, and after attached child completion re-read/compare on-disk bytes for all captured proof files (plus reject added/removed/modified files), reporting an explicit `ToolDiagnostic` failure so later attachments cannot consume tampered proofs.
- **L623 unconditional XML walk:** Reuse the exact unconditional-ancestor check style from `ReadDefaultCatalogProperty` (`CompositionDeclarationOptions.cs:206-215`) inside `ReadCatalogPackageVersion` so conditioned `<PackageVersion>` and conditioned enclosing `<ItemGroup>`/`<Project>` nodes are ignored when no materialized `catalog-versions.json` exists.
- **DW-59 scratch lifecycle:** Guard removal with path-safety containment checks (only remove the created `privateDirectory` if it exists and differs from `evidence`). Ensure `prepare()` writes its failure receipt to `evidence` before removing `privateDirectory`, and standalone `run()` calls `collect_live_diagnostics` before deleting `privateDirectory` in `finally`.
- **DW-62 reuse existing redaction:** Mirror `scripts/smoke-paired-tool.py:57` and `evidence_redaction.py` (`is_credential_variable`, `require_evidence_credentials`, `sanitized`, `sanitized_xml`, `sanitized_values`). Write raw child test XML to a private temp file outside the artifact directory and emit redacted XML to the artifact directory only after redaction succeeds.
- **DW-64 repeated SIGTERM resilience:** Inside `product_process.py`, ensure repeated `SIGTERM` during `supervisor.close(child, grace)` either defers re-raising until owned-tree `SIGKILL`+reap finishes or routes `_fallback_cleanup` through `supervisor.force_kill_owned()` / `LinuxTree` descendant tracking rather than only `kill_owned_group(child)` + `child.kill()`.
- **Commit topology:** Commit each code/test fix separately in its owning submodule (`Hexalith.Builds` or `Hexalith.McpCli`) and add a matching per-item ledger commit in `Hexalith.CiCd` updating `_bmad-output/initiative-cicd/deferred-work.md` (keeping `Hexalith.CiCd` submodule gitlinks unstaged so unpushed submodule SHAs are not recorded).

## Verification

**Commands:**
- `run-with-temp dotnet test references/Hexalith.Builds/test/Hexalith.Builds.Module.Tests/Hexalith.Builds.Module.Tests.csproj --filter "AttachAdmissionTests|PlatformManifest"` -- expected: exit 0, all tests pass (covers DW-1)
- `run-with-temp dotnet test references/Hexalith.Builds/test/Hexalith.Builds.Module.Tests/Hexalith.Builds.Module.Tests.csproj --filter "NativeTestExecutorTests|SelectedRoutingCatalogSnapshotTests"` -- expected: exit 0, all tests pass (covers DW-22)
- `run-with-temp dotnet test references/Hexalith.Builds/test/Hexalith.Builds.Module.Tests/Hexalith.Builds.Module.Tests.csproj --filter "CompositionCatalogPackageViewTests|DirectCatalogDeclarationTests"` -- expected: exit 0, all tests pass (covers L623)
- `run-with-temp python3 -B -m unittest discover -s references/Hexalith.McpCli/scripts/tests -p "test_product_ci.py" -v` -- expected: exit 0, all tests pass (covers DW-48 & DW-62)
- `run-with-temp python3 -B -m unittest discover -s references/Hexalith.McpCli/tools/live-topology -p "test_ci.py" -v` -- expected: exit 0, all tests pass (covers DW-59)
- `run-with-temp python3 -B -m unittest discover -s references/Hexalith.McpCli/scripts/tests -p "test_product_process.py" -v` -- expected: exit 0, all tests pass (covers DW-64)
- `printf '%s\n' "<commit-subject>" | (cd references/Hexalith.Builds && npx --no-install --ignore-scripts commitlint --verbose)` -- expected: exit 0 for every `Hexalith.Builds` commit
- `GITHUB_EVENT_NAME=pull_request GITHUB_SHA=$(git rev-parse HEAD) EVIDENCE_PR_BASE=3dde1459043925fd616d47e58be389ade1f35cd7 python3 -I tools/check_evidence.py` -- expected: exit 0
