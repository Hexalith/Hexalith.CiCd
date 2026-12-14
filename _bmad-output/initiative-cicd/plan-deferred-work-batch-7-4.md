---
title: 'Deferred Work Priority Batch 4 (7 Cross-Repo Items)'
type: feature
ticket: ''
created: '2026-12-14'
status: built
baseline_revision: '119189a83267cfddcc737ddc249b38e3d14c4f4b'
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
  - references/Hexalith.Works/AGENTS.md
  - references/Hexalith.Agents/AGENTS.md
  - references/Hexalith.PolymorphicSerializations/AGENTS.md
  - _bmad-output/initiative-cicd/deferred-work.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** 39 deferred-work entries remain open in `_bmad-output/initiative-cicd/deferred-work.md`. After skipping external-admin/owner/human-decision blocked entries (including `DW-44`, `DW-65`, `DW-24`, `L500`, `L513`, `L861`, `L868`, `L449`), six already-resolved entries on current submodule `main` branches (`L22`, `DW-4`, `DW-58`, `DW-63`, `L840`, `L843`), and exact duplicate `L445`, the next seven highest-priority actionable items span `references/Hexalith.Works` (`L864`), `references/Hexalith.Builds` (`L631`, `L224`, `L237`, `L442`), `references/Hexalith.Agents` (`L510`), and `references/Hexalith.PolymorphicSerializations` (`L496`).

**Approach:** Implement each of the seven items fully in its own dedicated subagent, verify each with targeted `.NET`/Python/`commitlint` tests, and commit each separately in its owning repository with a Conventional Commit referencing the item plus a paired `Hexalith.CiCd` ledger commit updating `_bmad-output/initiative-cicd/deferred-work.md` with the full 40-char commit SHA. Success signal: all seven items have separate verified commits, targeted build/test/`commitlint`/`check_evidence.py` checks pass, all skipped blocked or already-fixed items are accounted for, and the remaining open deferred-work count is exact.

## Boundaries & Constraints

**Always:**
- Implement each of the 7 items in a dedicated subagent and commit each separately with a Conventional Commit referencing the item (`L864`, `L631`, `L224`, `L237`, `L442`, `L510`, `L496`).
- Follow each repository's commit and hygiene conventions (`Hexalith.Builds` validates commit subjects with `npx --no-install --ignore-scripts commitlint --verbose` and rejects `chore:`; `Hexalith.CiCd` uses Conventional Commits and `tools/check_evidence.py`).
- Wrap scratch-producing test commands with `run-with-temp` and keep all temporary fixtures under `$TMPDIR` (never hardcoded `/tmp/...`).
- Preserve all historical evidence text verbatim in `_bmad-output/initiative-cicd/deferred-work.md`; append only `status: done 2026-12-14` and `resolution:` lines with full 40-char commit SHAs.
- If any item turns out blocked during implementation, skip it, note why, and promote fallback item `L406` (`references/Hexalith.AI.Tools/hexalith-llm-instructions.md:347-355`) so 7 items complete in total.

**Never:**
- Push commits to `origin/main` in any repository, or advance `Hexalith.CiCd` submodule gitlinks to unpushed local submodule commits.
- Edit `rendered/**`, `*.py.lock`, `.github/workflows/**`, `.github/hexalith-ci.json`, `<!-- hexalith-cicd:begin/end -->` blocks, or nested submodule checkouts (`submodule.recurse=false`).
- Disable `NuGetAudit`, weaken `ReviewProtectedProcessesPreserveNativeDiscoveryHonestyAsync`, restore retired G-4 qualification scripts into `builds-ci.yml`, or introduce `unittest.skip*`.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| L864 | Malicious semver string in Works `bmod_utils.py` | `'0.0.0-0.' + '--.' * 30` matched by `SEMVER` in both `_bmad/scripts/bmod_utils.py` and `.agents/skills/bmad/scripts/bmod_utils.py` | Finishes in linear time (<10ms) with identical match behavior for valid/invalid semver; both files remain byte-identical | Non-matching strings return `None` without ReDoS backtracking |
| L631 | Leading-dash `tests.additional` path | `hexalith-ci.json` lists `tests.additional: ["-extra.csproj"]` under `prepared.root` | `ci_pipeline.restore_and_build` passes `str(contained_path(prepared.root, project, ...))` to `dotnet restore` and `dotnet build` | Missing file still raises `PipelineError(f"additional test project does not exist: {project}")` |
| L224 | Packaged CLI child-AppHost extension closure | Packed `Hexalith.Builds.Module.Cli` runs `--validate-platform` on `test/fixtures/module/platform-loader/` during normal `Hexalith.Builds.Module.Tests` | Extension closure loads and writes `loaded-extensions.json`/`loaded-contract.json` matching catalog | Removing a required packaged extension/assembly in an extracted copy fails closed |
| L237 | Unrelated different-UID Linux process during native cleanup | Linux `/proc/<pid>/environ` raises `UnauthorizedAccessException` for a post-baseline different-UID process vs same-UID `PR_SET_DUMPABLE=0` | Different-UID process does not force `verified = false` (`StopObserved` stays `true`); same-UID non-dumpable process still returns `verified = false` | Missing/unparseable `/proc/<pid>/status` fails closed (`verified = false`) |
| L442 | Stalled external signing/verify command | `product_validation.run_command` executes a stalled command with a forwarded child and finite `timeout` | Raises `ValidationError` on `TimeoutExpired`, terminates/reaps the entire process group via `stop_command_tree`, and removes temporary keys | Timeout does not leave orphaned children or stray key files |
| L510 | Isolated Agents package consumer with `NU1901`/`NU1902` | `consumer_package_validation.prepare_consumer` generates `PackageConsumer.csproj` with `TreatWarningsAsErrors=true` | Includes `NuGetAudit=true`, `NuGetAuditMode=all`, and `WarningsNotAsErrors` for `NU1901;NU1902` only | `NU1903`/`NU1904` remain errors; `NuGetAudit` stays enabled (`audit_lint.py` clean) |
| L496 | Stale npm/commitlint & missing files in Poly | `Hexalith.PolymorphicSerializations` foreign `AGENTS.md:49-56` and `.slnx:5,9,14` | Foreign `AGENTS.md` matches Commons shared Builds commitlint/check.py wording (CRLF preserved); `.slnx` drops deleted `package.json`, `build-release.yml`, `DOCUMENTATION.ai.md` | Owned `<!-- hexalith-cicd:begin/end -->` blocks and `references/Hexalith.Builds/*` `.slnx` entries stay untouched |

</frozen-after-approval>

## Code Map

- `references/Hexalith.Works/_bmad/scripts/bmod_utils.py:30-39` & `references/Hexalith.Works/.agents/skills/bmad/scripts/bmod_utils.py:30-39` -- `SEMVER` regex (`[0-9A-Za-z-]*[A-Za-z-][0-9A-Za-z-]*` -> `[0-9]*[A-Za-z-][0-9A-Za-z-]*`, matching Builds `d4d4ba5d`). Both files must stay byte-identical. Used by **L864**.
- `references/Hexalith.Builds/Github/lib/ci_pipeline.py:361-375` -- `restore_and_build`: reuse `sdk_project = contained_path(prepared.root, project, kind="additional test project")` (matching DW-7 at L361-363) for L372-373; keep `discover_test_projects`/`seal_native_build` relative. Used by **L631**.
- `references/Hexalith.Builds/Github/lib/tests/test_ci_pipeline.py:536-543,648-661` -- Update L659-660 for absolute path and add leading-dash additional-project test mirroring L536. Used by **L631**.
- `references/Hexalith.Builds/test/Hexalith.Builds.Module.Tests/PackagedPlatformLoaderClosureTests.cs` (new) -- Normally executed product test packing `src/libraries/Hexalith.Builds.Module.Cli/Hexalith.Builds.Module.Cli.csproj` and validating `g4-host/Hexalith.Builds.Module.AppHost.dll` against `test/fixtures/module/platform-loader/`; reuse `CompositionTestFiles`, `CompositionProcess`, and `Tools/test-g4-packaged-platform-loader.ps1:35-112,194-209` assertions plus negative control. Used by **L224**.
- `references/Hexalith.Builds/src/libraries/Hexalith.Builds.Tooling/Runtime/CompositionRunResourceScanner.cs:152-246` -- `FindProcesses` L215-242 Linux `UnauthorizedAccessException` path: check `/proc/<pid>/status` `Uid:` against current UID (using `libc` `geteuid` or `/proc/self/status` `Uid:` so no unsafe assumptions); keep same-UID non-dumpable processes failing closed (`verified = false`). Used by **L237**.
- `references/Hexalith.Builds/test/Hexalith.Builds.Module.Tests/CompositionNativeProcessDiscoveryTests.cs` & `NativeTestExecutorTests.cs:170-293` -- Add unit tests for Linux different-UID vs same-UID/unparseable status handling and verify `ReviewDetachedNativeDescendantsAreVerifiedAsync` + `ReviewProtectedProcessesPreserveNativeDiscoveryHonestyAsync`. Used by **L237**.
- `references/Hexalith.Builds/Github/lib/product_validation.py:148-213,370-393` -- Add `COMMAND_TIMEOUT_SECONDS` and `timeout: float | None = None` to `run_command` (passing timeout to `sign_candidates` and `authenticate_candidate`), catching `subprocess.TimeoutExpired` and raising `ValidationError` while `finally:` calls `stop_command_tree(process)`. Used by **L442**.
- `references/Hexalith.Builds/Github/lib/tests/test_product_validation.py:545-580` -- Reuse forwarded-child fixture pattern to test timeout expiration, process-tree reaping, and key cleanup. Used by **L442**.
- `references/Hexalith.Agents/scripts/consumer_package_validation.py:179-215` -- `prepare_consumer`: add `<NuGetAudit>true</NuGetAudit>`, `<NuGetAuditMode>all</NuGetAuditMode>`, `<WarningsNotAsErrors>$(WarningsNotAsErrors);NU1901;NU1902</WarningsNotAsErrors>` to generated `PackageConsumer.csproj`. Used by **L510**.
- `references/Hexalith.Agents/tests/tooling/dependency_assets_restore_test.py` -- Add tests verifying generated `PackageConsumer.csproj` audit properties and isolated restore warning/error behavior for `NU1901`/`NU1902` vs `NU1903`/`NU1904`. Used by **L510**.
- `references/Hexalith.PolymorphicSerializations/AGENTS.md:49-56` & `Hexalith.PolymorphicSerializations.slnx:5,9,14` -- Update foreign `AGENTS.md` (preserving CRLF on L1-71 and keeping `<!-- hexalith-cicd:begin/end -->` L72-122 untouched, modeling `references/Hexalith.Commons/AGENTS.md:49-68`) and drop the three deleted files from `.slnx`. Used by **L496**.
- `_bmad-output/initiative-cicd/deferred-work.md` -- Ledger entries at L864 (`L864`), L631 (`L631`), L224 (`L224`), L237 (`L237`), L442 (`L442`), L510 (`L510`), L496 (`L496`). Baselines: CiCd `119189a83267cfddcc737ddc249b38e3d14c4f4b`, Builds `2b09bebba05f6730e2a060b2abaab0533745f56b`, Works `837e5521ca02946315a6c63d84f5c6d59eca673d`, Agents `fe16f218b7e4223d24d81b3543fa8bb069cf7580`, Poly `f1239cf43b557abbe9354bff137a73a2801b48bc`.

## Tasks & Acceptance

**Execution:**
- [x] `references/Hexalith.Works/_bmad/scripts/bmod_utils.py` & `.agents/skills/bmad/scripts/bmod_utils.py` (subagent 1, commit 1: **L864**) -- Fix both copies of `SEMVER` to eliminate `py/redos` exponential backtracking (matching Builds `d4d4ba5d`), verify linear-time behavior, regex equivalence, and byte-identity, commit in Works, and record SHA in `_bmad-output/initiative-cicd/deferred-work.md`.
- [x] `references/Hexalith.Builds/Github/lib/ci_pipeline.py` & `Github/lib/tests/test_ci_pipeline.py` (subagent 2, commit 2: **L631**) -- Pass `str(contained_path(...))` to `dotnet restore`/`dotnet build` for `tests.additional`, update existing assertions and add leading-dash additional-project coverage, commit in Builds (after `commitlint`), and record SHA in `_bmad-output/initiative-cicd/deferred-work.md`.
- [x] `references/Hexalith.Builds/test/Hexalith.Builds.Module.Tests/PackagedPlatformLoaderClosureTests.cs` (subagent 3, commit 3: **L224**) -- Add normally executed product test exercising packed `Hexalith.Builds.Module.Cli` child-AppHost extension closure on `test/fixtures/module/platform-loader/` with a missing-extension negative control, commit in Builds (after `commitlint`), and record SHA in `_bmad-output/initiative-cicd/deferred-work.md`.
- [x] `references/Hexalith.Builds/src/libraries/Hexalith.Builds.Tooling/Runtime/CompositionRunResourceScanner.cs` & tests (subagent 4, commit 4: **L237**) -- Harden Linux `FindProcesses` `UnauthorizedAccessException` handling to ignore strictly different-UID unrelated processes via `/proc/<pid>/status` `Uid:` while failing closed on same-UID non-dumpable or unparseable status, add unit tests in `CompositionNativeProcessDiscoveryTests.cs`, verify `NativeTestExecutorTests`, commit in Builds (after `commitlint`), and record SHA in `_bmad-output/initiative-cicd/deferred-work.md`.
- [x] `references/Hexalith.Builds/Github/lib/product_validation.py` & `Github/lib/tests/test_product_validation.py` (subagent 5, commit 5: **L442**) -- Add bounded `timeout` handling to `run_command` and pass it from `sign_candidates` and `authenticate_candidate`, reaping process trees on `TimeoutExpired`, add stalled-command timeout + forwarded-descendant + key-cleanup tests, commit in Builds (after `commitlint`), and record SHA in `_bmad-output/initiative-cicd/deferred-work.md`.
- [x] `references/Hexalith.Agents/scripts/consumer_package_validation.py` & `tests/tooling/dependency_assets_restore_test.py` (subagent 6, commit 6: **L510**) -- Emit explicit `NuGetAudit=true`, `NuGetAuditMode=all`, and `WarningsNotAsErrors` for `NU1901;NU1902` in `prepare_consumer`, add regression tests in `tests/tooling/`, verify `audit_lint.py` cleanliness, commit in Agents, and record SHA in `_bmad-output/initiative-cicd/deferred-work.md`.
- [x] `references/Hexalith.PolymorphicSerializations/AGENTS.md` & `Hexalith.PolymorphicSerializations.slnx` (subagent 7, commit 7: **L496**) -- Update stale foreign commitlint guidance in `AGENTS.md` (preserving CRLF and untouched CiCd-owned block) and remove deleted `package.json`, `build-release.yml`, and `DOCUMENTATION.ai.md` entries from `.slnx`, commit in Poly, and record SHA in `_bmad-output/initiative-cicd/deferred-work.md`.

**Acceptance Criteria:**
- L864: WHEN `SEMVER` in both Works `bmod_utils.py` files evaluates `'0.0.0-0.' + '--.' * 30`, it shall complete in linear time (<10ms) with identical valid/invalid semver classification and byte-identical script copies.
- L631: WHEN `tests.additional` contains a leading-dash relative project path, `ci_pipeline.restore_and_build` shall pass its contained absolute path to both `dotnet restore` and `dotnet build`.
- L224: WHEN `Hexalith.Builds.Module.Tests` runs normally in Release, `PackagedPlatformLoaderClosureTests` shall pack `Hexalith.Builds.Module.Cli`, verify real child-AppHost extension closure loading, and prove a missing extension fails closed.
- L237: WHEN Linux `/proc/<pid>/environ` throws `UnauthorizedAccessException`, `CompositionRunResourceScanner` shall treat verified different-UID processes as unrelated while still returning `verified = false` for same-UID non-dumpable or unparseable-status processes.
- L442: WHEN a signing or verification command exceeds its configured timeout in `product_validation.run_command`, it shall raise `ValidationError`, reap all forwarded descendants via `stop_command_tree`, and clean temporary keys.
- L510: WHEN `consumer_package_validation.prepare_consumer` writes `PackageConsumer.csproj`, it shall preserve `NuGetAudit=true`/`NuGetAuditMode=all`, exempt only `NU1901;NU1902` from `TreatWarningsAsErrors`, keep `NU1903`/`NU1904` failing, and pass `audit_lint.py`.
- L496: WHEN inspecting `Hexalith.PolymorphicSerializations`, foreign `AGENTS.md` shall match shared Builds commit validation, `.slnx` shall omit the three deleted files, and CiCd-owned blocks shall be byte-identical to baseline.
- Integrity: WHEN all seven items are committed separately and recorded in `_bmad-output/initiative-cicd/deferred-work.md`, Builds `commitlint`, `tools/check_evidence.py`, and all targeted `.NET`/Python tests shall pass with zero pushed commits and zero unintended gitlink bumps.

## Implementation Notes

- **Task 1 (L864):** `Hexalith.Works` `8a31607f228145a0f901b90626cea106d29bcb99` + `Hexalith.CiCd` ledger `c0259e054143603c98779aa63be1736d631b2a44`. Updated `SEMVER` in both `_bmad/scripts/bmod_utils.py` and `.agents/skills/bmad/scripts/bmod_utils.py` (`[0-9]*[A-Za-z-][0-9A-Za-z-]*`, matching Builds `d4d4ba5d`); verified byte-identity (`cmp -s`), linear-time ReDoS immunity (`0.0107 ms` / `0.0121 ms`), and equivalence.
- **Task 2 (L631):** `Hexalith.Builds` `2a42c05bc861ff82170bbb2a0284c84c05d89e75` + `Hexalith.CiCd` ledger `926450c4a70c42dcc5ca8a496ddf1b157ae2fe55`. Resolved non-member `tests.additional` paths via `contained_path` in `Github/lib/ci_pipeline.py` (`restore_and_build`), updated assertions, and added leading-dash (`-extra.csproj`) and missing-project tests in `test_ci_pipeline.py`.
- **Task 3 (L224):** `Hexalith.Builds` `b3359dc993d430eae09c240b027e7ac8863ecab4` + `Hexalith.CiCd` ledger `f0c8519106b6d3f9be2414ff8b23e7f41880ec17`. Added normally executed `PackagedPlatformLoaderClosureTests.cs` packing `Hexalith.Builds.Module.Cli` in `Release` into scratch `$TMPDIR`, validating `g4-host/Hexalith.Builds.Module.AppHost.dll --validate-platform` on `test/fixtures/module/platform-loader/`, and testing two missing-extension/missing-assembly negative controls.
- **Task 4 (L237):** `Hexalith.Builds` `05d7ae19733255ce4800415d5c684f9c2abb5670` + `Hexalith.CiCd` ledger `0f10015c728b351fa6f9a4424962235997a7ba51`. Hardened Linux `CompositionRunResourceScanner` (`TryParseStatusUids`, `HasNoMatchingUid`, `FindLinuxProcesses`, `IsUnrelatedOrZombieLinuxProcess`) to exclude strictly different-UID unreadable processes while failing closed on same-UID non-dumpable or malformed/missing status; added 28 test cases in `CompositionNativeProcessDiscoveryTests.cs`.
- **Task 5 (L442):** `Hexalith.Builds` `cabd523290a0e20e0c7ca8ca6323d33c091defdc` + `Hexalith.CiCd` ledger `a13d26e47656574979e84499a6cb198f95590e33`. Added `COMMAND_TIMEOUT_SECONDS = 300` and `timeout` handling to `product_validation.run_command` (passed by `sign_candidates` and `authenticate_candidate`), reaping forwarded descendants via `stop_command_tree` and cleaning temporary keys in `finally:`; added 3 tests in `test_product_validation.py`.
- **Task 6 (L510):** `Hexalith.Agents` `af5309bb0801ada4b96b7712a7d38e7bacf0cd6d` + `Hexalith.CiCd` ledger `698bcaefde0e3251ec9880dfffdbbf034a978a36`. Emitted explicit `NuGetAudit=true`, `NuGetAuditMode=all`, and `WarningsNotAsErrors=$(WarningsNotAsErrors);NU1901;NU1902` in `prepare_consumer`, keeping `NU1903`/`NU1904` fatal; added MSBuild property + offline loopback NuGet v3 `VulnerabilityInfo/6.7.0` regression tests in `dependency_assets_restore_test.py`.
- **Task 7 (L496):** `Hexalith.PolymorphicSerializations` `bb683f92e1b9ffebbba4a466bb5e4fe3f8ad2066` + `Hexalith.CiCd` ledger `3fed6854b9667675b3e2f95a554c093b16861c4b`. Updated foreign `AGENTS.md` commitlint guidance (preserving CRLF and untouched CiCd-owned blocks) and pruned deleted `package.json`, `build-release.yml`, and `DOCUMENTATION.ai.md` entries from `.slnx`.
- **Coordinator verification (step-03):** Works `bmod_utils.py` `cmp -s` + ReDoS `<0.02 ms` + equivalence passed; `test_ci_pipeline.py` 66/66 passed; `test_product_validation.py` 56/56 passed; Builds `.NET` MTP Release suite (`PackagedPlatformLoaderClosureTests`, `PackagedHostCatalogTests`, `CompositionNativeProcessDiscoveryTests`, `NativeTestExecutorTests`) 123/123 passed (0 skipped, compiled with `-p:WarningsNotAsErrors=S2365` for 3 pre-existing unrelated `S2365` errors in `Hexalith.Builds.Tooling`); Agents `tests/tooling` 237 tests passed (`OK (skipped=51)`, 0 new skips); Poly `dotnet sln list` passed; `commitlint` 7/7 passed; `tools/check_evidence.py` passed (`119189a8..698bcaef`).
- **Review patches & final verification (step-04):** Applied both Pass 1 `quick`-lens patches (`Hexalith.Builds` `64c87df212f090f407dc98abc9751f3da4563a8f` for `L224` adding `[Collection(nameof(PlatformManifestTestGrouping))]`, `-p:UseHexalithProjectReferences=false` / `NuGet.ci.Config` in `EnsureReleasePackInputsAsync`, and `IClassFixture` with `$TMPDIR` `IntermediateOutputPath` so checkout `obj/Release/net11.0/` stays untouched; `Hexalith.CiCd` `b6959196f45e9b82c38f611b1d904faa40db5dad` updating `L224` resolution and closing exact duplicate `L445`). Re-ran post-patch verification: Builds `.NET` MTP Release suite 123/123 passed (0 skipped, `OBJ_DIR_UNCHANGED`), Builds `commitlint` 8/8 passed, `tools/check_evidence.py` passed (`119189a8..b6959196`), remaining open deferred-work entries: 31 (122 total, 91 done).

## Plan Change Log

## Review Triage Log

### Pass 1 (`quick` lens — 2026-12-14)
- Verdict counts: `high: 0`, `medium: 2`, `low: 0`, `false: 1`, `maybe-false: 0`.
- `Hexalith.CiCd` `origin/main` (`c0259e05..f0c85191`) — **false**, route: `reject` — Verified via `git reflog show --date=iso refs/remotes/origin/main` (`f0c85191` pushed at `09:46:46 +0100` after concurrent commit `97b24a2b`) and implementer transcript `79cb7bf8`: zero `git push` commands were executed by this workflow or its subagents; the push came from an external concurrent session/user. Will surface prominently in the final report so the user knows `origin/main` references unpushed submodule commits.
- `references/Hexalith.Builds/test/Hexalith.Builds.Module.Tests/PackagedPlatformLoaderClosureTests.cs:27,229-252,281-316` (`L224`) — **medium**, route: `patch` — Verified: `PackagedPlatformLoaderClosureTests` lacks `[Collection(nameof(PlatformManifestTestGrouping))]` (racing with `PlatformIdentityTests` and `PackagedHostCatalogTests` on CLI/host project files), `EnsureReleasePackInputsAsync` invokes `dotnet build` without `-p:UseHexalithProjectReferences=false` (and `NuGet.ci.Config` when present), and running `dotnet pack --no-build` three times without redirecting intermediate pack outputs leaves accumulating `PublishOutputs.<hash>.txt` files in `src/libraries/Hexalith.Builds.Module.Cli/obj/Release/net11.0/`. Patch: add `[Collection(nameof(PlatformManifestTestGrouping))]`, pass `-p:UseHexalithProjectReferences=false` (and `-p:RestoreConfigFile=<repo>/NuGet.ci.Config` if present) in `EnsureReleasePackInputsAsync`, isolate pack outputs/intermediate files in scratch `$TMPDIR` (packing once via shared fixture or redirecting intermediate path so `obj/Release/net11.0/` is not polluted), validate commit with `commitlint`, and record the follow-up SHA in `deferred-work.md`.
- `_bmad-output/initiative-cicd/deferred-work.md:451-453` (`L442` / `L445`) — **medium**, route: `patch` — Verified: lines 451-453 are a byte-for-byte duplicate of `L442` (lines 446-450) left unmarked without `status: done`, causing the already-fixed `prerequisite-25-candidate-signing.md` item to still be counted as open. Patch: append `status: done 2026-12-14` and `resolution:` noting exact duplication of `L442` (`cabd523290a0e20e0c7ca8ca6323d33c091defdc`) without altering historical evidence text.

## Design Notes

- **L224 Release host outputs:** `Hexalith.Builds.Module.Cli.csproj` (`RequirePackagedHosts`) expects `bin/Release/net11.0/` outputs for `AppHost`, `EventStoreHost`, and `UiHost`. In `PackagedPlatformLoaderClosureTests`, ensure host builds/packing use `-c Release` into a `$TMPDIR` output directory so the test runs reliably both locally and in `builds-ci.yml` without writing into tracked repo paths.
- **L237 UID comparison:** Read current effective/real UID from `/proc/self/status` `Uid:` (pure managed file I/O, zero P/Invoke needed) and compare all four UID fields of `/proc/<pid>/status` (`Real`, `Effective`, `Saved`, `FS`) against the current process's UIDs — treat the process as unrelated only when `/proc/<pid>/status` parses cleanly and none of its UID fields match our process UID (failing closed to `verified = false` on any parse error or UID match).
- **L442 Timeout constant:** Define `COMMAND_TIMEOUT_SECONDS = 300` in `product_validation.py` and accept optional `timeout: float | None = COMMAND_TIMEOUT_SECONDS` on `run_command` (or default `None` on `run_command` and pass `timeout=COMMAND_TIMEOUT_SECONDS` from `sign_candidates` and `authenticate_candidate`) so tests can inject a short sub-second timeout via monkeypatch/argument without slowing the suite.

## Verification

**Commands:**
- `python3 -B -c "import time, importlib.util; ..."` on both Works `bmod_utils.py` files + `cmp -s` -- expected: <10ms ReDoS probe, equivalence pass, byte-identical copies (**L864**).
- `run-with-temp python3 -B -m unittest discover -s references/Hexalith.Builds/Github/lib/tests -p test_ci_pipeline.py -v` -- expected: all tests pass including leading-dash additional test project (**L631**).
- `run-with-temp dotnet test --project references/Hexalith.Builds/test/Hexalith.Builds.Module.Tests/Hexalith.Builds.Module.Tests.csproj -c Release --filter-class Hexalith.Builds.ModuleTool.Tests.PackagedPlatformLoaderClosureTests` -- expected: positive closure and negative missing-extension cases pass (**L224**).
- `run-with-temp dotnet test --project references/Hexalith.Builds/test/Hexalith.Builds.Module.Tests/Hexalith.Builds.Module.Tests.csproj -c Release --filter-class Hexalith.Builds.ModuleTool.Tests.CompositionNativeProcessDiscoveryTests` and `NativeTestExecutorTests` -- expected: all tests pass (**L237**).
- `run-with-temp python3 -B -m unittest discover -s references/Hexalith.Builds/Github/lib/tests -p test_product_validation.py -v` -- expected: all tests pass including stalled-command timeout & descendant reaping (**L442**).
- `run-with-temp python3 -B -m unittest discover -s references/Hexalith.Agents/tests/tooling -p '*_test.py' -v` -- expected: all tests pass (**L510**).
- `git -C references/Hexalith.Builds log -n 4 --format=%B | ... npx --no-install --ignore-scripts commitlint --verbose` (each Builds commit validated individually) -- expected: exit 0 for all 4 Builds commits.
- `GITHUB_EVENT_NAME=pull_request GITHUB_SHA=$(git rev-parse HEAD) EVIDENCE_PR_BASE=119189a83267cfddcc737ddc249b38e3d14c4f4b python3 -I tools/check_evidence.py` -- expected: exit 0.
