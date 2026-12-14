---
title: 'Deferred Work Priority Batch 5 (7 Remaining Actionable Cross-Repo Items)'
type: feature
ticket: ''
created: '2026-12-14'
status: built
baseline_revision: '242cb39f2eac31cbbc404899d591b21f9e011001'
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
  - references/Hexalith.EventStore/AGENTS.md
  - references/Hexalith.Agents/AGENTS.md
  - references/Hexalith.Projects/AGENTS.md
  - references/Hexalith.AI.Tools/AGENTS.md
  - _bmad-output/initiative-cicd/deferred-work.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** 30 deferred-work entries remain open in `_bmad-output/initiative-cicd/deferred-work.md`. Investigation confirmed 7 are already resolved on current submodule `main` branches (`L22`, `DW-4`, `L495`, `DW-58`, `DW-63`, `L854`, `L857`) and 16 are externally/architecturally blocked (`DW-44`, `DW-65`, `L13`, `L16`, `L19`, `DW-8`, `DW-9`, `DW-10`, `DW-23`, `DW-39`, `DW-61`, `L349`, `L491`, `L660`, `L871`, `L875`, plus the unbulleted Story 18 epic note at `L863`). Exactly 7 actionable items remain: `DW-24`, `DW-3`, `L510` (`Hexalith.Builds`), `L884` (`Hexalith.EventStore` + `Hexalith.CiCd`), `L525` (`Hexalith.Agents`), `L457` (`Hexalith.Projects`), and `L410` (`Hexalith.AI.Tools`).

**Approach:** Implement each of the 7 actionable items in priority order, each fully in its own dedicated subagent, verified with targeted tests/linters and committed separately with a Conventional Commit referencing the item plus paired `_bmad-output/initiative-cicd/deferred-work.md` updates, plus one separate housekeeping ledger commit closing the 7 already-resolved entries. Confirmed decisions (`1B 2B 3A 4A 5A 6B 7A`):
- **DW-24 (1B):** Call `comparison.require_clean()` before `dispatch_settings()` in `release_state.resolve` so create-mode drift fails closed without emitting `config-valid`/`codeql`/`nightly-hook`, skipping both security jobs while `release-outcome` still reports `failed`.
- **DW-3 (2B):** Keep `hexalith.ci.v1.json` unchanged; add bounded subprocess timeout + process-group tree reaping in `ci_pipeline.py` (`run_command` / `execute_test_projects`) derived from job budget with a sensible per-project cap (e.g. 15 min, env-overridable for tests) and zero MTP `--hangdump` extension flags.
- **L510 (3A):** Add optional additive `expectedPackages: string[]` (exact unique NuGet package IDs, rejected when `solution == "none"`) to `hexalith.ci.v1.json` + `ci_config.py`, and enforce exact set equality in `release_build.py` after `discover_projects` (no duplicate `release_publish.py` check).
- **L884 (4A):** Retire `Hexalith.EventStore.PublishedCompatibility.Tests` from `Hexalith.EventStore.CI.slnx` (keeping `Hexalith.EventStore.slnx` and standalone `tools/folded-snapshot-compatibility/run.py`), remove its dead `tests.exclude` entry from `setup/Hexalith.EventStore.yml`, and re-render `rendered/Hexalith.EventStore/` without touching `scripts/ci-product-checks.py` or `tools/scan-coverage-gaps.json`.
- **L525 (5A):** Wire the 6 clean product-hook/UI Python test suites + `pending_provider_storage_test.mjs` directly into `references/Hexalith.Agents/.github/actions/after-unit-tests/action.yml` with explicit scan-discoverable commands; keep the 8 story-evidence/governance suites local-only.
- **L457 (6B):** Override `LoadUnmanagedDll` in `PackageOwnerLoadContext` to explicitly refuse all unmanaged library loads (matching Builds' `DescriptorAssemblyLoadContext.LoadUnmanagedDll`) with unit tests in `PackageOwnerLoadContextTests.cs`.
- **L410:** Move "package publishing" from push/PR **CI** to **Release** in `references/Hexalith.AI.Tools/hexalith-llm-instructions.md:347-355`.
- **Housekeeping (7A):** Close the 7 verified already-resolved entries (`L22`, `DW-4`, `L495`, `DW-58`, `DW-63`, `L854`, `L857`) in one separate ledger-cleanup commit in `Hexalith.CiCd` citing their verified commit SHAs.

Success signal: all 7 items have separate verified commits, housekeeping closes the 7 already-resolved entries, targeted build/test/`render.py --check`/`commitlint`/`check_evidence.py` checks pass, and exactly 16 genuinely blocked open entries remain in `deferred-work.md`.

## Boundaries & Constraints

**Always:**
- Implement each of the 7 items fully in its own dedicated subagent and commit each separately with a Conventional Commit referencing the item (`DW-24`, `DW-3`, `L510`, `L884`, `L525`, `L457`, `L410`).
- Follow each repository's commit and hygiene conventions (`Hexalith.Builds` validates commit subjects with `npx --no-install --ignore-scripts commitlint --verbose` and rejects `chore:`; `Hexalith.CiCd` uses Conventional Commits and `tools/check_evidence.py`).
- Wrap scratch-producing build/test commands with `run-with-temp` and keep disposable workspaces under `$TMPDIR`.
- Preserve historical evidence text verbatim in `_bmad-output/initiative-cicd/deferred-work.md`; append only `status: done 2026-12-14` and `resolution:` lines with full 40-char commit SHAs.
- Keep `expectedPackages` strictly optional/additive in `hexalith.ci.v1.json` so existing v1 delivered configs and legacy pin fixtures stay valid.
- Preserve CRLF line endings in `references/Hexalith.AI.Tools/hexalith-llm-instructions.md` and `isCollectible: true` / SHA-256 / MVID / `SelectedPath` guards in `PackageOwnerLoadContext`.

**Never:**
- Push commits to `origin/main` in any repository, or advance `Hexalith.CiCd` submodule gitlinks to unpushed local submodule commits.
- Edit CiCd-owned files directly inside adopted module checkouts (`.github/workflows/**`, `.github/hexalith-ci.json`, `.github/dependabot.yml`, `references/Hexalith.Builds`, `<!-- hexalith-cicd:begin/end -->` blocks, `.claude/settings.json` denies).
- Hand-edit `rendered/**`, `*.py.lock`, or `tools/jscpd/package-lock.json`, or run recursive submodule operations (`submodule.recurse=false`).
- Add `--hangdump` or VSTest switches to MTP `dotnet test` invocations, add story-evidence/agent-tooling tests to module CI, edit `references/Hexalith.EventStore/scripts/ci-product-checks.py` or pinned Dapr `1.19.1` qualification files, or break `complete`-mode release isolation / Builds-root bypass / DW-25 logical path diagnostics.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| DW-24 | Create-mode drift with modified `codeql`/`hooks` | Dispatch SHA edits owned `.github/hexalith-ci.json` to clear `codeql` or add `nightly` hook | `comparison.require_clean()` raises before `dispatch_settings()`; `config-valid`, `codeql`, `nightly-hook`, `enabled` are not emitted; `release-outcome` reports `failed` | Missing expected state still fails closed; Builds-root bypass and `complete` mode unchanged |
| DW-3 | Hung `dotnet test` project in `ci_pipeline` | VSTest or MTP project stalls past per-project timeout with a spawned child process | `run_command` times out, terminates/reaps the entire process group, and raises `PipelineError` naming the hung project | Preserves normal non-zero exit codes, `test_flags` MTP filtering, and `--stop-on-fail off` |
| L510 | Packable project dropped or unexpected package added | `hexalith-ci.json` sets `expectedPackages: ["A", "B"]`; `discover_projects` finds `{"A"}` or `{"A", "B", "C"}` | `release_build.py` fails before restore/build/pack listing missing/unexpected package IDs | `ci_config` rejects non-empty `expectedPackages` when `solution == "none"`, duplicates, or invalid IDs; omitted field stays valid |
| L884 | EventStore AD-13 exclusion parity | `Hexalith.EventStore.CI.slnx` and `setup/Hexalith.EventStore.yml` -> `rendered/Hexalith.EventStore/` | `PublishedCompatibility.Tests` removed from `CI.slnx` and `setup/Hexalith.EventStore.yml`; `render.py --check` passes | `Hexalith.EventStore.slnx`, `scripts/ci-product-checks.py`, and `tools/scan-coverage-gaps.json` remain untouched |
| L525 | Agents `after-unit-tests` tooling coverage | `references/Hexalith.Agents/.github/actions/after-unit-tests/action.yml` runs on built checkout | Runs `check-built-packages.py`, 6 clean Python product-hook/UI suites, and `pending_provider_storage_test.mjs` | Zero wrapper scripts, 0 `scan-coverage-gaps.json` entries, 8 story-evidence suites excluded |
| L457 | Unmanaged DLL load in `PackageOwnerLoadContext` | Caller invokes `LoadUnmanagedDll("any-native-lib")` on `PackageOwnerLoadContext` | Throws `InvalidOperationException` refusing unmanaged library load instead of ambient OS fallback | Existing managed `Load`, `LoadOwner`, `SelectedPath`, and `LoadedHash` tests continue passing |
| L410 | Shared guide push/PR CI vs Release bullets | `references/Hexalith.AI.Tools/hexalith-llm-instructions.md:347-355` | Package publishing described under **Release**, removed from push/PR **CI** bullet | CRLF endings preserved; owned instruction files untouched |

</frozen-after-approval>

## Code Map

- `references/Hexalith.Builds/Github/lib/release_state.py:368-395`, `Github/lib/tests/test_release_state.py:492-506`, `test_release_adapters.py:298-315`, `test_release_outcome.py:396-418` -- **DW-24**: move `comparison.require_clean()` before `dispatch_settings(...)` and delete the redundant drift fallback in `except (ConfigError, ReleaseError):`; update the two tests expecting drifted `codeql`/`config-valid` emission to assert they are absent on drift while `release-outcome` still reports `failed`.
- `references/Hexalith.Builds/Github/lib/ci_pipeline.py:108-124,530-603`, `Github/lib/product_validation.py:148-213` (reuse process-group/tree reaping pattern), `Github/lib/tests/test_ci_pipeline.py:365-505` -- **DW-3**: add `timeout: float | None = None` + process-group reaping to `run_command`; derive bounded per-project timeout in `execute_test_projects` (default 15m, clamped to remaining `CI_JOB_TIMEOUT_MINUTES` when present, env-overridable for unit tests) and report hung project on timeout.
- `references/Hexalith.Builds/schemas/hexalith.ci.v1.json`, `Github/lib/ci_config.py:177-181,559-574`, `Github/lib/release_build.py:139-198,344-350`, `Github/lib/tests/test_ci_config.py`, `test_release_build.py` -- **L510**: add optional additive `expectedPackages` (`array` of unique package ID strings, disallowed when `solution == "none"`) and enforce exact set equality in `release_build.py` after `discover_projects`; preserve `require_mcpcli_packages` and `require_memories_projects`.
- `references/Hexalith.EventStore/Hexalith.EventStore.CI.slnx:71`, `setup/Hexalith.EventStore.yml:22`, `rendered/Hexalith.EventStore/**` (via `tools/render.py`) -- **L884**: remove `PublishedCompatibility.Tests` from `CI.slnx` and `setup/Hexalith.EventStore.yml:22`, re-render `rendered/`; do not touch `Hexalith.EventStore.slnx`, `scripts/ci-product-checks.py`, or `tools/scan-coverage-gaps.json`.
- `references/Hexalith.Agents/.github/actions/after-unit-tests/action.yml`, `tests/tooling/{built_package_hook_test.py,nuget_package_validation_test.py,release_package_integrity_test.py,ui_static_package_test.py,ui_consumer_assets_test.py,dependency_assets_restore_test.py,pending_provider_storage_test.mjs}` -- **L525**: invoke the 6 Python suites and 1 Node test explicitly in `action.yml`; keep 8 story-evidence suites untouched.
- `references/Hexalith.Projects/src/Hexalith.Projects.AppHost/PackageOwnerLoadContext.cs:10-108` (linked by `tests/Hexalith.Projects.PackageFixtures.AppHost/Hexalith.Projects.PackageFixtures.AppHost.csproj:12`), `tests/Hexalith.Projects.Integration.Tests/PackageOwnerLoadContextTests.cs` -- **L457**: add 4-line `LoadUnmanagedDll` refusal matching `references/Hexalith.Builds/src/libraries/Hexalith.Builds.Tooling/Manifest/DescriptorAssemblyLoadContext.cs:36-37`, plus unit test.
- `references/Hexalith.AI.Tools/hexalith-llm-instructions.md:347-355` -- **L410**: move package publishing wording from **CI** bullet to **Release** bullet keeping CRLF.
- `_bmad-output/initiative-cicd/deferred-work.md` -- Ledger updates for the 7 items plus 1 housekeeping commit closing `L22`, `DW-4`, `L495`, `DW-58`, `DW-63`, `L854`, `L857`. Baselines: CiCd `242cb39f2eac31cbbc404899d591b21f9e011001`, Builds `64c87df212f090f407dc98abc9751f3da4563a8f`, EventStore `d66002db98ba5147decff3c10739f293bd16a240`, Agents `af5309bb0801ada4b96b7712a7d38e7bacf0cd6d`, Projects `0d60fb6cc198ed30f9fbaca00087ee1db2bb4bb6`, AI.Tools `95fefcae46e363551882164f22a2ab6523651a22`.

## Tasks & Acceptance

**Execution:**
- [x] `references/Hexalith.Builds/Github/lib/release_state.py` & tests (subagent 1, commit 1: **DW-24**) -- Move `comparison.require_clean()` before `dispatch_settings()` in `resolve`, update drift tests (`test_release_state.py`, `test_release_adapters.py`, `test_release_outcome.py`), commit in Builds after `commitlint`, and update `deferred-work.md`.
- [x] `references/Hexalith.Builds/Github/lib/ci_pipeline.py` & `Github/lib/tests/test_ci_pipeline.py` (subagent 2, commit 2: **DW-3**) -- Add bounded `timeout` + process-group reaping to `run_command` and per-project timeout derivation in `execute_test_projects`, add hung-project + descendant-reap tests, commit in Builds after `commitlint`, and update `deferred-work.md`.
- [x] `references/Hexalith.Builds/schemas/hexalith.ci.v1.json`, `Github/lib/ci_config.py`, `release_build.py`, & tests (subagent 3, commit 3: **L510**) -- Add optional additive `expectedPackages` config validation and exact package-set enforcement in `release_build.py`, add unit tests in `test_ci_config.py` and `test_release_build.py`, commit in Builds after `commitlint`, and update `deferred-work.md`.
- [x] `references/Hexalith.EventStore/Hexalith.EventStore.CI.slnx`, `setup/Hexalith.EventStore.yml`, & `rendered/Hexalith.EventStore/**` (subagent 4, commit 4: **L884**) -- Remove `PublishedCompatibility.Tests` from `CI.slnx` (commit in EventStore) and from `setup/Hexalith.EventStore.yml`, run `tools/render.py`, verify `render.py --check` + `test_managed_product_fixtures.py`, and commit CiCd config + `deferred-work.md`.
- [ ] `references/Hexalith.Agents/.github/actions/after-unit-tests/action.yml` (subagent 5, commit 5: **L525** — DEFERRED by human decision 2026-12-14; kept open in `deferred-work.md`) -- Add explicit commands for the 6 clean Python product-hook/UI suites and `pending_provider_storage_test.mjs`, verify all 7 run green and scanner stays clean, commit in Agents, and update `deferred-work.md`.
- [x] `references/Hexalith.Projects/src/Hexalith.Projects.AppHost/PackageOwnerLoadContext.cs` & `tests/Hexalith.Projects.Integration.Tests/PackageOwnerLoadContextTests.cs` (subagent 6, commit 6: **L457**) -- Add explicit `LoadUnmanagedDll` refusal + unit test, run `PackageOwnerLoadContextTests`, commit in Projects, and update `deferred-work.md`.
- [x] `references/Hexalith.AI.Tools/hexalith-llm-instructions.md` (subagent 7, commit 7: **L410**) -- Move package publishing from push/PR **CI** bullet to **Release** bullet preserving CRLF, verify `diff --check`, commit in AI.Tools, and update `deferred-work.md`.
- [x] `_bmad-output/initiative-cicd/deferred-work.md` (housekeeping commit: **7A**) -- Mark the 7 verified already-resolved entries (`L22`, `DW-4`, `L495`, `DW-58`, `DW-63`, `L854`, `L857`) `status: done 2026-12-14` citing their verified submodule commit SHAs and verify `tools/check_evidence.py`.

**Acceptance Criteria:**
- DW-24: WHEN create-mode drift is detected in `release_state.resolve`, it shall fail before emitting `config-valid`, `codeql`, `nightly-hook`, or `enabled`, and `release-outcome` shall still report `outcome: failed`.
- DW-3: WHEN an ordinary `dotnet test` project hangs in `ci_pipeline.execute_test_projects`, `run_command` shall terminate its process group on timeout and raise `PipelineError` naming the hung project without passing unsupported MTP flags.
- L510: WHEN `expectedPackages` is set in `hexalith-ci.json`, `release_build.py` shall fail before restore/build/pack if evaluated packable package IDs differ from `expectedPackages`, and `ci_config.py` shall reject non-empty `expectedPackages` when `solution == "none"`.
- L884: WHEN `Hexalith.EventStore.CI.slnx` and `setup/Hexalith.EventStore.yml` are checked, `PublishedCompatibility.Tests` shall no longer appear as an unexecuted exclusion and `tools/render.py --check` shall exit 0.
- L525: WHEN `references/Hexalith.Agents/.github/actions/after-unit-tests/action.yml` runs, it shall invoke all 6 product-hook/UI Python suites and `pending_provider_storage_test.mjs` via explicit commands without running any of the 8 story-evidence suites.
- L457: WHEN `PackageOwnerLoadContext.LoadUnmanagedDll` is invoked, it shall throw `InvalidOperationException` instead of falling back to ambient OS search.
- L410: WHEN `references/Hexalith.AI.Tools/hexalith-llm-instructions.md:347-355` is inspected, package publishing shall appear under **Release** rather than push/PR **CI** with CRLF endings intact.

## Implementation Notes

- **DW-24** (`Hexalith.Builds` `2d441be2109195ea139c962e7593217333a3c091`; CiCd ledger `d8647a07e90c04a23ab43fc2c20d1871c40aaf53`): moved `comparison.require_clean()` before `dispatch_settings(...)` in `Github/lib/release_state.py:resolve` and updated drift tests across `test_release_state.py`, `test_release_adapters.py`, and `test_release_outcome.py`.
- **DW-3** (`Hexalith.Builds` `04514c5e54d5a0f2addaa9e3fd3100a4801031e8` + review follow-up `851bfb04922264f29ef1b2661f129b578f2b1e34`; CiCd ledger `b0324d90397f68b211775466f5f0ddab522e651f` + `6ab0198119d879b5d391e2b3e56b97d6eea026f1`): added `CommandTimeoutError(PipelineError)`, bounded `timeout` + process-group tree reaping in `Github/lib/ci_pipeline.py:run_command`, job-budget-derived per-project timeout with teardown reserve (`min(120s, 5%)`, 900s fallback when unbounded, explicit env override), `job-timeout-minutes` precedence and Stage 3 `ci.yml` forwarding, and multi-target failure preservation in `execute_test_projects`, with tests in `test_ci_pipeline.py`.
- **L510** (`Hexalith.Builds` `2835c692ac233f89befb209a00d0cea80abde2db`; CiCd ledger `5c2305bd446ed49ef9eae938df9b342d753981b5`): added optional additive `expectedPackages` to `schemas/hexalith.ci.v1.json` + `Github/lib/ci_config.py`, and `require_expected_packages` exact set equality check in `Github/lib/release_build.py`, with tests in `test_ci_config.py` and `test_release_build.py`.
- **L884** (`Hexalith.EventStore` `746326ec50fe5e4516b2935f43ac41042914be4f`; CiCd `9602d0bccc626fd3a73496ce486d93de3eae7480`): retired `PublishedCompatibility.Tests` from `Hexalith.EventStore.CI.slnx` and `setup/Hexalith.EventStore.yml`, and re-rendered `rendered/Hexalith.EventStore/.github/hexalith-ci.json`.
- **L457** (`Hexalith.Projects` `a5a0efd8320ac0ebb22cbd41a47c5954cd5c0762`; CiCd ledger `24c0928b63ece0f8f599807da441a75b9e702d99`): overrode `LoadUnmanagedDll` in `PackageOwnerLoadContext` to throw `InvalidOperationException` and added reflection + runtime P/Invoke tests in `PackageOwnerLoadContextTests.cs`.
- **L410** (`Hexalith.AI.Tools` `6446b50793094f843648feb55b6d541607d08939`; CiCd ledger `ceff0f9729d5900d8fa55888aa3e74136305318f`): moved package publishing from push/PR **CI** bullet to **Release** bullet in `hexalith-llm-instructions.md:347-355` preserving CRLF.
- **Housekeeping 7A** (CiCd `9c03c640214e100d30773a612f9bd612e27e25ae`): closed `L22`, `DW-4`, `L495`, `DW-58`, `DW-63`, `L854`, and `L857` in `deferred-work.md` with verified 40-char submodule SHAs.

## Plan Change Log

- **2026-12-14 — L525 deferred by human decision:** Testing the frozen `action.yml`-only wiring in `references/Hexalith.Agents` against `tools/scan_discovery.py` + `tools/jscpd/discover.cjs` produced 33 hard scan-discovery errors (`TEST_SOURCE = "test*.py"` excludes `*_test.py`, non-boundary Python constructs in `nuget_package_fixtures.py`/`release_package_integrity_test.py`/`dependency_assets_restore_test.py`/`scripts/validate-consumer-package-references.py`, and no JS test boundary for `pending_provider_storage_test.mjs`), contradicting the zero-gap constraint. Human approved deferring `L525` to a follow-up (kept `open` in `deferred-work.md`, `references/Hexalith.Agents` untouched at `af5309bb0801ada4b96b7712a7d38e7bacf0cd6d`) and proceeding to Stage Diff, Verification, and Review for the 6 completed items + 7A.

## Review Triage Log

| # | Lens | Location | Verdict | Route | Evidence |
|---|------|----------|---------|-------|----------|
| 1 | quick | `references/Hexalith.Builds/Github/lib/ci_pipeline.py:38,132-141,717,742,756` (DW-3) | `high` | `patch` | Verified: flat 15-min ceiling (`900.0s`) kills legitimate >15m suites when `job-timeout-minutes`/`ciTimeoutMinutes` is 60–180m (`builds-ci.yml:32-33` sets 60m for `Hexalith.Builds.Module.Tests`, DW-3 recorded ~17m). Derive per-project limit from effective job budget minus teardown reserve (`min(120.0, budget * 0.05)`) when a job budget is configured, falling back to `900.0s` only when unbounded, keeping `HEXALITH_CI_TEST_PROJECT_TIMEOUT_SECONDS` override. |
| 2 | quick | `references/Hexalith.Builds/Github/lib/ci_pipeline.py:843,998`, `.github/workflows/ci.yml:129-135` (DW-3) | `high` | `patch` | Verified: `run_unit_tests`/`run_integration_tests` read only `ciTimeoutMinutes`, ignoring `job-timeout-minutes` precedence (e.g. `rendered/Hexalith.McpCli/.github/hexalith-ci.json:6,14` has `ciTimeoutMinutes: 360`, `job-timeout-minutes: 30`), and `ci.yml:129-135` omits `CI_JOB_TIMEOUT_MINUTES` and `CI_JOB_STARTED_EPOCH` on Stage 3 `ci-unit-tests` (unlike Stage 4 `ci.yml:173-174`). |
| 3 | quick | `references/Hexalith.Builds/Github/lib/ci_pipeline.py:745-804` (DW-3) | `medium` | `patch` | Verified: in a multi-target reported project after an earlier TFM failed (`first_product_failure` set), pre-TFM budget exhaustion at lines 749–755 raises `CommandTimeoutError` directly (discarding the preserved product exit code), and a subsequent TFM timeout in `except CommandTimeoutError` (lines 769–783) never logs or stores `formatted_timeout` (dropping the hung-project diagnostic). |
| 4 | quick | `references/Hexalith.Projects/src/Hexalith.Projects.AppHost/PackageOwnerLoadContext.cs:82-85` (L457) | `false` | `reject` | Refuted against both working file and committed git blob (`git -C references/Hexalith.Projects show HEAD:src/Hexalith.Projects.AppHost/PackageOwnerLoadContext.cs`): `total=112 crlf=112 lf_only=[]`, lines 82–85 each end with `\r\n`. |

## Verification

**Commands:**
- `run-with-temp python3 -m unittest discover -s references/Hexalith.Builds/Github/lib/tests -p 'test_*.py'` -- expected: all Builds Python unit tests pass (DW-24, DW-3, L510).
- `npx --no-install --ignore-scripts commitlint --verbose` (in `references/Hexalith.Builds`) -- expected: exit 0 on each Builds commit.
- `run-with-temp python3 -B references/Hexalith.EventStore/tools/tests/test_managed_product_fixtures.py -v` and `uv run --locked --script --python 3.12 tools/render.py --check` -- expected: exit 0 (L884).
- `run-with-temp` running all 6 product-hook/UI Python suites + `node --test tests/tooling/pending_provider_storage_test.mjs` in `references/Hexalith.Agents` -- expected: all pass (L525).
- `run-with-temp dotnet test references/Hexalith.Projects/tests/Hexalith.Projects.Integration.Tests/Hexalith.Projects.Integration.Tests.csproj --filter PackageOwnerLoadContextTests` -- expected: all pass (L457).
- `git -C references/Hexalith.AI.Tools -c core.whitespace=cr-at-eol diff --check` -- expected: clean CRLF diff (L410).
- `GITHUB_EVENT_NAME=pull_request GITHUB_SHA=$(git rev-parse HEAD) EVIDENCE_PR_BASE=242cb39f2eac31cbbc404899d591b21f9e011001 python3 -I tools/check_evidence.py` -- expected: exit 0.
