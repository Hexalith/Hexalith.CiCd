---
title: 'Deferred Work Priority Batch 2 (7 Cross-Repo Items)'
type: feature
ticket: ''
created: '2026-12-13'
status: built
baseline_revision: '55ac644e00d37321806cabf1e923cac3e9ae7761'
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
  - _bmad-output/initiative-cicd/deferred-work.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** After closing all four actionable `Hexalith.CiCd`-only items in `plan-deferred-work-batch-7.md`, 53 deferred-work entries remain open in `_bmad-output/initiative-cicd/deferred-work.md`. The two high-severity entries (`DW-44`, `DW-65`) require external maintainer administration, leaving seven top-priority verified medium-severity defects across `references/Hexalith.Builds` (`L225`, `L228`, `DW-32`, `L606`), `references/Hexalith.AI.Tools` (`L393`), and `references/Hexalith.Platform` (`L450`, `L454`).

**Approach:** Implement each of the seven items fully in its own dedicated subagent, verify each with targeted real-process/product tests and commitlint checks, and commit each separately in its owning repository with a Conventional Commit referencing the item plus a paired ledger update in `Hexalith.CiCd` (`_bmad-output/initiative-cicd/deferred-work.md`) recording the exact 40-char commit SHA. Success signal: all seven items have separate verified commits, targeted PowerShell/Python/evidence suites pass, `L22` (`Hexalith.Memories` `200cf0de`) and all blocked/unverified entries are accounted for as skipped, and the updated open deferred-work count is exact.

## Boundaries & Constraints

**Always:**
- Implement each of the 7 items in a dedicated subagent and commit each separately with a Conventional Commit referencing the item ID/line (`L225`, `L228`, `DW-32`, `L393`, `L450`, `L454`, `L606`).
- Follow each target repository's commit conventions (`Hexalith.Builds` rejects `chore:` and validates with `npx --no-install --ignore-scripts commitlint --verbose`; `Hexalith.CiCd` uses Conventional Commits and `tools/check_evidence.py`).
- Touch only product/foreign files in adopted module checkouts (`Hexalith.AI.Tools` `hexalith-llm-instructions.md` and `hexalith-git-instructions.md`); leave all `<!-- hexalith-cicd:begin/end -->` ownership blocks and `.github/workflows/` untouched.
- Keep `references/Hexalith.Builds` PowerShell and Python tooling cross-platform (Linux `x86_64` + Windows compatible), preserve `SystemRoot` if touching child env, and wrap scratch-producing commands with `run-with-temp`.
- Preserve all historical evidence text verbatim in `_bmad-output/initiative-cicd/deferred-work.md`; append only `status: done 2026-12-13` and `resolution:` lines with full 40-char commit SHAs.

**Never:**
- Push commits to `origin/main` in any repository, or advance `Hexalith.CiCd` submodule gitlinks to unpushed local submodule commits.
- Edit `rendered/**`, `*.py.lock`, owned CI/CD workflow files, or `<!-- hexalith-cicd:begin/end -->` blocks in module checkouts.
- Introduce `unittest.skip*`, weaken existing validator/fixture checks, or bypass real-process verification with mocks.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| L225-1 | Hung or noisy consumer evaluator | `Invoke-JsonEvaluation` runs a child that hangs past timeout or emits multi-MiB stdout/stderr | Terminates child + owned descendants, bounds captured stdout/stderr and diagnostic error tails, preserves AST standalone extraction | Throws bounded error naming description/timeout/limit |
| L225-2 | Exit-0 evaluator with stderr notice | Valid JSON on stdout plus warning line on stderr | Parses stdout JSON and forwards stderr notice to `[Console]::Error` | No error expected |
| L228-1 | Exited evaluator with leaked descendant | Direct evaluator spawns a sleeper retaining redirected stdout/stderr and exits immediately | Stream-drain deadline fires and owned descendant process is terminated before `Run` returns | Throws timeout error; descendant PID is dead |
| DW-32-1 | Poisoned ancestor `Directory.Build.rsp` | Ancestor `Directory.Build.rsp` overrides `FixtureVersion=9.9.9` above both consumer fixture and child `TMPDIR`/`TEMP`/`TMP` | Authoritative central catalog (`-noAutoResponse`) still resolves `1.2.3`, so consumer validator rejects `9.9.9` | Non-zero exit naming version mismatch |
| L393-1 | Module credential refusal precedence | Agent hits HTTP 403 / write refusal in a managed module checkout | Both `hexalith-llm-instructions.md` and `hexalith-git-instructions.md` explicitly state module-refusal no-switch overrides interactive maintainer fallback | No broadening of module credentials |
| L450-1 | Outer `SIGTERM` during component verification | `verify_component` / `ComponentFixture` receives `SIGTERM` while child is active | Signal handler unwinds `ComponentFixture.__exit__`, kills owned child tree, removes owned container + private directory, emits cleanup observation | Exits non-zero with cleanup completed |
| L454-1 | Noisy component child output | `ComponentFixture.run_tests` or `verify_component.py` consumer child emits megabytes of stdout/stderr | Captures bounded window in memory/disk without unbounded growth; retains sanitized diagnostic tail and valid xUnit verification | Fails cleanly if child fails or times out |
| L606-1 | `MSBuildProjectName`-conditioned catalog `<Import>` | Catalog imports `nested.props` under `Condition="$(MSBuildProjectName.StartsWith('Nested.'))"` containing `.Equals('Nested.Legacy')` | `conditioned_catalog_project_names` discovers `Nested.Legacy` and `runtime_toolchain_v2.inventory` evaluates `Nested.Legacy` via real MSBuild | Unmatched projects keep default evaluation |

</frozen-after-approval>

## Code Map

- `references/Hexalith.Builds/Tools/validate-consumer-package-authority.ps1` -- `Invoke-JsonEvaluation` (L142-195), `Invoke-ProjectEvaluation` (L197-209), main loop calls (L417, L444). Standalone function extracted via PowerShell AST by `test-consumer-package-authority-validator.ps1:119-125`; any inline `Add-Type` must guard against duplicate type loads.
- `references/Hexalith.Builds/Tools/test-consumer-package-authority-validator.ps1` -- AST extraction (L119-125), `Write-Utf8File` (L14-27), `New-ConsumerFixture` (L29-75), `Test-Scenario` (L77-113), `Invoke-JsonEvaluation` tests (L127-190). Used by both **L225** and **DW-32**.
- `references/Hexalith.Builds/Tools/validate-central-package-versions.ps1` -- `Hexalith.Builds.CentralCatalog.ProcessRunner.Run` (L114-214, stream-drain timeout L159-162, `finally` L173), `-noAutoResponse` at L218, `$probeDirectory` temp path at L105-109. Used by **L228**.
- `references/Hexalith.Builds/Tools/test-central-package-version-validator.ps1` -- `New-EvaluatorScript` (L61-95), `Invoke-Validator` (L97-132), `Test-Scenario` (L134-171). Used by **L228**.
- `references/Hexalith.AI.Tools/hexalith-llm-instructions.md` -- Git source-of-truth references (L30-32, L332-334), module-credential refusal rule (L380-381). Product file, not CiCd-owned. Used by **L393**.
- `references/Hexalith.AI.Tools/hexalith-git-instructions.md` -- Interactive maintainer-profile fallback (L49-55). Product file, not CiCd-owned. Used by **L393**.
- `references/Hexalith.Platform/infrastructure/keycloak-workload-binding/component_fixture.py` -- `ComponentFixture.__enter__`/`__exit__` (L81-109), `run_tests` (L111-143, unbounded `TemporaryFile` + `output.read()` at L121-135), `emit` (L145-160). Used by **L450** and **L454**.
- `references/Hexalith.Platform/infrastructure/keycloak-workload-binding/verify_component.py` -- main verifier orchestration (`with ComponentFixture(...)`, consumer child `subprocess.run(..., capture_output=True)` at L250-251, CLI entry L301-330). Used by **L450** and **L454**.
- `references/Hexalith.Platform/infrastructure/keycloak-workload-binding/test_component_fixture.py` -- 13 fast stdlib unit/real-process tests for `ComponentFixture` and `verify_component`. Used by **L450** and **L454**.
- `references/Hexalith.Builds/Tools/evaluated_catalog.py` -- `conditioned_catalog_project_names` (L97-110), `_local_name`, `_run`. Used by **L606**.
- `references/Hexalith.Builds/Tools/runtime_toolchain_v2.py` -- `inventory` (L186-213) consumes `conditioned_catalog_project_names` to trigger `evaluate_catalog(..., consumer_project_name=path.stem)`. Used by **L606**.
- `references/Hexalith.Builds/Tools/test_evaluated_catalog_modes.py` -- `EvaluatedCatalogModeTests` with real `dotnet msbuild` fixtures. Used by **L606**.
- `_bmad-output/initiative-cicd/deferred-work.md` -- Ledger entries at L225, L228, L312 (`DW-32`), L393, L450, L454, L606 (baselines: CiCd `55ac644e00d37321806cabf1e923cac3e9ae7761`, Builds `b93770e5a2d31e422c45124538b60f9be0605386`, AI.Tools `fbd7d5b2b6ca3d3812e85b34962ff50871958771`, Platform `b96d43b0ae1690e60dd00cb14214ff9964e27a69`).

## Tasks & Acceptance

**Execution:**
- [x] `references/Hexalith.Builds/Tools/validate-consumer-package-authority.ps1` & `Tools/test-consumer-package-authority-validator.ps1` (subagent 1, commit 1: **L225**) -- Bound `Invoke-JsonEvaluation` execution timeout, stream-drain deadline, stdout/stderr/diagnostic capture size, UTF-8/CreateNoWindow, and owned process-group/tree cleanup; add hung-process and noisy-output tests; commit in Builds and record SHA in `_bmad-output/initiative-cicd/deferred-work.md`.
- [x] `references/Hexalith.Builds/Tools/validate-central-package-versions.ps1` & `Tools/test-central-package-version-validator.ps1` (subagent 2, commit 2: **L228**) -- Track and terminate owned process group/descendants in `ProcessRunner.Run` even after the direct evaluator process has exited on stream-drain timeout; add real-process leaked-descendant regression test; commit in Builds and record SHA in `_bmad-output/initiative-cicd/deferred-work.md`.
- [x] `references/Hexalith.Builds/Tools/test-consumer-package-authority-validator.ps1` (subagent 3, commit 3: **DW-32**) -- Add real-process poisoned ancestor `Directory.Build.rsp` scenario (with `TMPDIR`/`TEMP`/`TMP` under the poisoned ancestor) proving `-noAutoResponse` keeps central catalog evaluation at `1.2.3` while catching consumer drift `9.9.9`; commit in Builds and record SHA in `_bmad-output/initiative-cicd/deferred-work.md`.
- [x] `references/Hexalith.AI.Tools/hexalith-llm-instructions.md` & `hexalith-git-instructions.md` (subagent 4, commit 4: **L393**) -- Explicitly state in both guides that the restricted module-credential refusal rule overrides the interactive maintainer-profile fallback without broadening module credentials; verify with `check.py` (if Builds submodule populated) or text inspection; commit in AI.Tools and record SHA in `_bmad-output/initiative-cicd/deferred-work.md`.
- [x] `references/Hexalith.Platform/infrastructure/keycloak-workload-binding/component_fixture.py`, `verify_component.py`, & `test_component_fixture.py` (subagent 5, commit 5: **L450**) -- Install/restore `SIGTERM` handler so outer `SIGTERM` unwinds `ComponentFixture.__exit__`, terminates owned child tree, and cleans containers/private files with observed cleanup telemetry; add real-process `SIGTERM` test; commit in Platform and record SHA in `_bmad-output/initiative-cicd/deferred-work.md`.
- [x] `references/Hexalith.Platform/infrastructure/keycloak-workload-binding/component_fixture.py`, `verify_component.py`, & `test_component_fixture.py` (subagent 6, commit 6: **L454**) -- Stream component-child stdout/stderr through a bounded incremental capture helper in `ComponentFixture.run_tests` and `verify_component.py` (replacing unbounded `TemporaryFile.read()` and `capture_output=True`); add noisy-child bounded-capture tests; commit in Platform and record SHA in `_bmad-output/initiative-cicd/deferred-work.md`.
- [x] `references/Hexalith.Builds/Tools/evaluated_catalog.py` & `Tools/test_evaluated_catalog_modes.py` (subagent 7, commit 7: **L606**) -- Extend `conditioned_catalog_project_names` to inspect raw catalog `<Import>` files gated by `MSBuildProjectName` conditions (e.g. `StartsWith`) in addition to preprocessed XML, preserving real MSBuild package-mode evaluation in `runtime_toolchain_v2.inventory`; add real `.NET` `StartsWith` import regression test; commit in Builds and record SHA in `_bmad-output/initiative-cicd/deferred-work.md`.

**Acceptance Criteria:**
- L225: WHEN `Invoke-JsonEvaluation` runs a hung or multi-MiB noisy evaluator, it shall terminate the owned process tree within its deadline and cap captured stdout/stderr and error diagnostics without breaking standalone AST extraction or exit-0 stderr forwarding.
- L228: WHEN an evaluator exits after spawning a descendant that holds redirected stdout/stderr open, `ProcessRunner.Run` shall time out stream draining and terminate the owned descendant process rather than skipping cleanup.
- DW-32: WHEN an ancestor `Directory.Build.rsp` overrides a fixture version above both the consumer project and child temp directory, the consumer package-authority test suite shall prove `-noAutoResponse` keeps the central baseline isolated and rejects the poisoned consumer value.
- L393: WHEN an agent reads either `hexalith-llm-instructions.md` or `hexalith-git-instructions.md`, both files shall unambiguously specify that the restricted module-credential refusal rule overrides the interactive maintainer-profile fallback.
- L450: WHEN `ComponentFixture` / `verify_component.py` receives `SIGTERM` during active child execution, it shall stop the owned child tree, clean owned containers and private temp directories, and emit observed cleanup status.
- L454: WHEN a component test child or consumer child emits output larger than the capture cap, `ComponentFixture.run_tests` and `verify_component.py` shall bound buffered bytes during execution while still validating xUnit XML and emitting sanitized truncated output.
- L606: WHEN a catalog conditionally imports a file based on `MSBuildProjectName` (such as `StartsWith`), `conditioned_catalog_project_names` shall discover conditional consumer names inside that import so `runtime_toolchain_v2.inventory` evaluates them with real MSBuild package-mode selection.
- Integrity: WHEN all seven items are committed separately and recorded in `_bmad-output/initiative-cicd/deferred-work.md`, `Hexalith.CiCd` `tools/check_evidence.py`, Builds `commitlint`, and all targeted test suites shall pass with zero pushed commits and zero unintended gitlink bumps.

## Implementation Notes

- **Task 1 (L225):** `Hexalith.Builds` `c0299cae7db7430beb66a66a4fbd670e8033cd70` + `Hexalith.CiCd` ledger `dbebc2e928c19c3c03e82d90b5efa165b73e89c7`. Hardened `Invoke-JsonEvaluation` with guarded inline `Hexalith.Builds.ConsumerAuthority.ProcessRunner` (timeouts, bounded stdout/stderr/diagnostics, cross-platform process-group/Job Object cleanup) and 5 real-process tests.
- **Task 2 (L228):** `Hexalith.Builds` `eeb1ae97a8a6bfc9ae42156456f937542d5ae42c` + `Hexalith.CiCd` ledger `4613724a4b8394db5ee25ba669ef8b6911edd6f3`. Hardened `Hexalith.Builds.CentralCatalog.ProcessRunner.Run` to terminate owned process groups/Job Objects post-exit on stream-drain timeout, verified by a real-process leaked-descendant test.
- **Task 3 (DW-32):** `Hexalith.Builds` `908236ca775b10738fa14ee8f83e508c4f47ade6` + `Hexalith.CiCd` ledger `500b9bacc178e5005e28f8b37a1b3c1d55beb671`. Added `-EnvironmentOverrides` and a real-process poisoned ancestor `Directory.Build.rsp` scenario covering consumer + `TMPDIR`/`TEMP`/`TMP` isolation (with negative-control check removing `-noAutoResponse`).
- **Task 4 (L393):** `Hexalith.AI.Tools` `424663db2da45d4bd72a5b4c5f2a1a0a3c3aa472` + `Hexalith.CiCd` ledger `32738b551a6edd2d7a1ecb961f46ff5326c72699`. Clarified in `hexalith-llm-instructions.md` and `hexalith-git-instructions.md` that the restricted module-credential refusal rule overrides the interactive maintainer-profile fallback without broadening credentials.
- **Task 5 (L450):** `Hexalith.Platform` `778609cf73aed23249daa8db0205b2c28afa3b42` (+ review patch `5ad5f782a154dc885c8ecd5fbcf54abed7f5bc9d`, PR `Hexalith/Hexalith.Platform#85`, rebased onto `353b7912`) + `Hexalith.CiCd` ledger `3af80a9abf3fd18d45c0de76520fd5d78f7c2731`. Added `TerminationRequested`, `sigterm_scope()`, scoped `ComponentFixture` `SIGTERM` install/restore/deferral, unified `run_child`, and 4 real-process `SIGTERM` cleanup tests.
- **Task 6 (L454):** `Hexalith.Platform` `3cc1199f271c1700d7fa0c27b5e7a24254508e62` (PR `Hexalith/Hexalith.Platform#85`, rebased onto `353b7912`) + `Hexalith.CiCd` ledger `c37849283787af6d3e0303781a25f515ffbf2832`. Replaced unbounded output spooling with incremental `BoundedOutputCapture` (1 MiB head+tail cap, boundary-safe redaction, bounded reader teardown) and 5 real-process noisy/timeout/leaked-pipe/SIGTERM tests.
- **Task 7 (L606):** `Hexalith.Builds` `e922fd4347561b1a277076a92caebcf5bd2f6c75` + `Hexalith.CiCd` ledger `d842b87b5514f336590f8c2e8301ce9c90b672ad`. Supplemented `conditioned_catalog_project_names` with cycle-safe iterative raw-XML `<Import>`/`<ImportGroup>` discovery and 2 real `.NET` tests.
- **Review patches & final verification:** Applied all 4 Pass 1 `quick`-lens patches (`Hexalith.Platform` `1bf3f4e379b9e33c78ec5ce8befd71ad6d73c5c9`, `Hexalith.Builds` `ac4da0579407e9a2d12d6f768429e660f9576a6a`, `f1421383706ea055532dd4297fa52e2420be7c94`, `c76cfee8b3a64a06b079d9cbad52da17b5aa1c7a`, `Hexalith.CiCd` ledger `8da3cc36d6a458a23ea3c6a3d0089bd400b19d0d`). Re-ran full verification suite after patches (`test-consumer-package-authority-validator.ps1`: 58 scenarios; `test-central-package-version-validator.ps1`: 28 scenarios; `validate-central-package-versions.ps1`: 338 entries; `validate-consumer-package-authority.ps1`: 36 projects; `test_evaluated_catalog_modes.py`: 6/6 OK; `test_component_fixture.py`: 22/22 OK with `-W error::ResourceWarning`; `tools/check_evidence.py` exit 0; `commitlint --verbose` 0 problems on all 7 Builds commits).

## Plan Change Log

## Review Triage Log

### Pass 1 (`quick` lens — 2026-12-13)
- Verdict counts: `high: 0`, `medium: 3`, `low: 1`, `false: 0`, `maybe-false: 0`.
- `references/Hexalith.Platform/infrastructure/keycloak-workload-binding/component_fixture.py:465-509` (`L450`) — **medium**, route: `patch` — Verified: `self._defer_termination` is restored at line 476 before entering the cleanup `try:` block at line 477, so a `SIGTERM` arriving between lines 476 and 477 skips `owned_processes.stop_child(child, existing_children)` and leaks `child`/`child.stdout`. Patch: launch `subprocess.Popen` inside the outer `try: ... finally:` with `if child is not None:` cleanup and restore `_defer_termination` inside the outer `try:` block.
- `references/Hexalith.Builds/Tools/evaluated_catalog.py:110-159` (`L606`) — **medium**, route: `patch` — Verified: `_iter_import_paths` follows every `<Import>` regardless of `Condition` and line 154 calls unguarded `ET.parse(current)` (crashing on inactive non-XML/unreadable targets), while property-expanded unconditional imports inlined by `-preprocess` are not seeded into the raw-XML walk so nested `MSBuildProjectName`-conditioned imports inside them are missed. Patch: guard `ET.parse` on imported files (`current != path`) against `(ET.ParseError, OSError)`, skip literal `Condition="false"`, and seed the raw-XML walk with existing file paths emitted in `-preprocess` file header comments.
- `references/Hexalith.Builds/Tools/test-consumer-package-authority-validator.ps1:290-368` (`L225`) — **medium**, route: `patch` — Verified: `Hung tree fixture` passes `-TimeoutSeconds 3` while cold-starting two nested `pwsh` processes (which can exceed 3s on Windows/loaded runners) and writes PID files non-atomically via `WriteAllText`. Patch: use atomic write-and-move PID files and raise `-TimeoutSeconds` to `8` (checking `'8 second'` and elapsed `< 25`s).
- `references/Hexalith.Builds/Tools/validate-central-package-versions.ps1:487-523` (`L228`) — **low**, route: `patch` — Verified: `ReadAsync` catches only `OperationCanceledException when (cancellationToken.IsCancellationRequested)`, so disposing `readCts`/`process` after `SettleReaders` times out can fault the in-flight task with `ObjectDisposedException`/`IOException`. Patch: catch `OperationCanceledException`, `ObjectDisposedException`, and `IOException` in `ReadAsync` matching the sibling `ConsumerAuthority.ProcessRunner`.

## Design Notes

- **Process-group cleanup on Linux & Windows (L225 & L228):** On Linux, a child spawned after its parent exits is reparented to PID 1, so `process.Kill(true)` post-exit misses it. Launch the evaluator in its own process group (`setsid` on Linux via `/usr/bin/setsid` or P/Invoke `kill(-pgid, SIGKILL)` with process-group leader PID == `process.Id`; on Windows, `process.Kill(true)` plus optional Job Object `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`), and in `finally` always signal the owned group on timeout/failure even when `process.HasExited` is true. Keep `Invoke-JsonEvaluation` self-contained inside its function body (with a guarded `Add-Type`) because `test-consumer-package-authority-validator.ps1:119-125` AST-extracts only that function.
- **SIGTERM handling (L450):** Install a scoped `signal.SIGTERM` handler (saving and restoring the previous handler in `finally`) inside `ComponentFixture.__enter__`/`__exit__` (and in `verify_component.py` main scope) that raises a dedicated `TerminationRequested(BaseException)` subclass so `try`/`finally` and `with` blocks always execute cleanup, including stopping active child processes via `owned_processes.stop_child`.
- **Bounded output capture (L454):** Replace `TemporaryFile` + `output.read()` in `component_fixture.py` and `capture_output=True` in `verify_component.py` with a small shared bounded-stream reader helper (`stdout=PIPE`, `stderr=STDOUT` or merged reader thread) that keeps a bounded head+tail (e.g., max 1 MiB total or fixed cap, draining remaining bytes to `/dev/null`/discard without buffering) so child execution never blocks on a full pipe and never exhausts RAM or disk. Ensure `verify_execution` still sees the xUnit summary/tail when valid output is normal-sized and detects truncation safely.
- **Conditioned catalog imports (L606):** `conditioned_catalog_project_names(path)` should keep the real `dotnet msbuild -preprocess` pass (which handles unconditional imports and property expansion) and supplement it by recursively walking `<Import Project="...">` elements in raw catalog XML whose `Condition` references `MSBuildProjectName` (resolving `$(MSBuildThisFileDirectory)` and relative paths against each file's parent directory, skipping missing/wildcard/SDK imports safely and tracking visited paths to prevent cycles), extracting `==`/`.Equals()` consumer names from both preprocessed and discovered imported files.
- **Commit topology:** Commit each item's code/test change separately in its owning submodule (`Hexalith.Builds`, `Hexalith.AI.Tools`, or `Hexalith.Platform`) and update `_bmad-output/initiative-cicd/deferred-work.md` in `Hexalith.CiCd` in a matching per-item ledger commit (keeping `Hexalith.CiCd` submodule gitlinks un-staged so no unpushed submodule SHA is recorded in `Hexalith.CiCd`).

## Verification

**Commands:**
- `run-with-temp pwsh -NoProfile -File references/Hexalith.Builds/Tools/test-consumer-package-authority-validator.ps1` -- expected: exit 0, all scenarios pass (covers L225 & DW-32)
- `run-with-temp pwsh -NoProfile -File references/Hexalith.Builds/Tools/test-central-package-version-validator.ps1` -- expected: exit 0, all scenarios pass (covers L228)
- `run-with-temp pwsh -NoProfile -File references/Hexalith.Builds/Tools/validate-central-package-versions.ps1` -- expected: exit 0
- `run-with-temp pwsh -NoProfile -File references/Hexalith.Builds/Tools/validate-consumer-package-authority.ps1 -RepositoryRoot references/Hexalith.Builds -CatalogPath references/Hexalith.Builds/Props/Directory.Packages.props` -- expected: exit 0
- `run-with-temp python3 -B references/Hexalith.Builds/Tools/test_evaluated_catalog_modes.py -v` -- expected: exit 0, all tests pass (covers L606)
- `run-with-temp python3 -B -m unittest discover -s references/Hexalith.Platform/infrastructure/keycloak-workload-binding -p test_component_fixture.py -v` -- expected: exit 0, all tests pass (covers L450 & L454)
- `GITHUB_EVENT_NAME=pull_request GITHUB_SHA=$(git rev-parse HEAD) EVIDENCE_PR_BASE=55ac644e00d37321806cabf1e923cac3e9ae7761 python3 -I tools/check_evidence.py` -- expected: exit 0
- `printf '%s\n' "<commit-subject>" | (cd references/Hexalith.Builds && npx --no-install --ignore-scripts commitlint --verbose)` -- expected: exit 0 for every `Hexalith.Builds` commit
