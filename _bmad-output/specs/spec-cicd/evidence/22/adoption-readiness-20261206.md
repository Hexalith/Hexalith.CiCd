# Story 22: Adoption readiness and hook qualification (2026-12-06)

**Decision:** Story `31-2` prerequisite is satisfied (`Hexalith.Builds` `v6.15.2`,
immutable bot-published release) AND the duplicate-scan non-Python blocker is
**cleared** under maintainer-approved Option A1. Product-side hook
implementation, regression cleanup, legacy per-module release retirement,
Python 3.12 stdlib migration of all hook-reachable rollout/evidence/SQL/probe
paths, static Playwright configuration, and full local runtime qualification
(including full ordinary fast `Hexalith.Memories.IntegrationTests` and live
kind/Dapr/TLS OpenBao rollout) are **100% green** on standalone branch
`story/22-adoption-preparation` (`ec6dad8d716d56c7e9e6f52c7501a32d621f89a9`, tree
`0c3cde3d32d54062e0d7fa901c6bcdad511fba22`, based on live `Hexalith.Memories`
`main` `16c1d6274dc69f6a85093ab1e582ab283641b795`).

Only **one** gate remains before production registration, `Hexalith.Memories`
push, App delivery adoption, post-adoption cleanup, and CAP-13/CAP-16 nightly
acceptance:

1. **AD-21 maintainer provisioning (AD-7):** Live `gh-cicd-agent` readbacks on
   `Hexalith/Hexalith.Memories` confirm missing `v tags` ruleset and missing
   `hexalith-release` environment; `actions/variables` and `immutable-releases`
   return HTTP 403 under `gh-cicd-agent` (unverified); CiCd App selection, org
   grants, isolated Zot push identity, additive `Hexalith.Memories*` nuget.org
   Trusted Publishing policy, and paginated CodeQL/draft/tag cleanup require
   explicit interactive maintainer authorization.

## Verified prerequisite and live readback

- **Builds release `v6.15.2` (qualification target):**
  `0ac0eaa59ac82b3dc823741419bc22c7f9dc4bf7`, `author: github-actions[bot]`,
  `immutable: true`, `draft: false`, `prerelease: false`,
  `published_at: 2026-12-06T00:15:27Z` (includes Story `31-2` shipped in
  `v6.14.0`, Aspire 17.0.1 alignment, and Dapr port protection).
- **Live `Hexalith/Hexalith.Memories` `main` (`gh-cicd-agent` GET):**
  `16c1d6274dc69f6a85093ab1e582ab283641b795` (tree
  `36718a80603df9571dc81f3494b142e8688551d0`).
  - `rulesets`: only `main` (`id: 15760772`, active `deletion` +
    `non_fast_forward`, bypass actors `OrganizationAdmin` + `RepositoryRole 5`);
    `v tags` ruleset is **absent**.
  - `environments`: `copilot`, `production`; `hexalith-release` is **absent**.
  - `actions/variables`, `immutable-releases`: HTTP 403 (`gh-cicd-agent`, unverified).
- **Stale CodeQL config audit:** Checked `.github/` in `Hexalith.Memories`;
  only owned `.github/workflows/codeql.yml` exists. **Zero** stale repo-tracked
  `.github/codeql/**` config files existed.

## Candidate changes (`16c1d627..ec6dad8d`)

Standalone checkout: `/home/administrator/projects/hexalith/memories-story-22`,
branch `story/22-adoption-preparation`, two conventional commits (`build(ci):`):

1. `aa870d7a02b4300e95c9bd78435374b5b6623e39` (tree
   `43fe7b02cd9cdc076448400ddba677e6ecb101d9`): re-cleaned regressed obsolete
   root tooling/story/CI gates (`package.json`, `package-lock.json`,
   `.releaserc.json`, `commitlint.config.mjs`, `.githooks/`,
   `.agent/skills/bmad-testarch-ci/`, story/commitlint/integration-fast-coverage
   tooling and tests); removed `CompileIntegrationFastSurfaceNames` from
   `Hexalith.Memories.IntegrationTests.csproj`; decoupled `GraphContentProof.cs`;
   extended `tools/validate-coverage.py` with `--manifest`; authored initial
   `tools/validate-built-packages.py`, `tools/run-prepared-rollout.py`, and
   `.github/actions/{after-unit-tests,after-integration-tests,nightly}/action.yml`.
2. `ec6dad8d716d56c7e9e6f52c7501a32d621f89a9` (tree
   `0c3cde3d32d54062e0d7fa901c6bcdad511fba22`): Option A1 duplicate-scan
   remediation (54 files changed, +6,333 / -20,095):
   - **Retired legacy per-module release `.ps1` scripts (9) and dedicated
     release-pipeline Python test suites (6 dirs, preserving
     `tests/tooling/release_packages/consumers/` for Builds
     `product_validation.py`):**
     - Deleted `tools/{complete-partial-release,create-partial-publish-issue,pack-release,publish-containers,publish-nuget,publish-release,release-preflight,validate-release-packages,verify-container-registry}.ps1`.
     - Deleted `tests/tooling/release_packages/release_packages_test.py` and
       `tests/tooling/{release_preflight,release_dispatch,release_cutover,publish_containers,publish_nuget}/`.
     - Extracted all uncovered product-only package & container inventory
       assertions into `tools/validate_built_packages.py` (invoked by
       `tools/validate-built-packages.py`) and
       `tests/tooling/built_packages/test_validate_built_packages.py` (10
       packable + 7 non-packable `src/*/*.csproj` unconditional `<IsPackable>`,
       `.nuspec` metadata, internal dependency `[v, )` lower-bound range,
       `Redis` zero internal deps, `ServiceDefaults` NU5104 allowlist, `Mcp` ->
       `ServiceDefaults`, duplicate ID refusal, and 5 `<EnableContainer>`
       projects matching `tools/release-containers.json` with
       `["linux/amd64", "linux/arm64"]`).
   - **Migrated all hook-reachable rollout, OpenBao, health, manifest renderer,
     evidence validator, in-pod BusyBox probe, and C1 SQL linkage paths to
     Python 3.12 stdlib:**
     - Deleted `tools/{verify-production-deployment,validate-production-deployment-evidence,production-deployment-openbao,production-deployment-health,render-production-deployment,read-openbao-profile-pins}.ps1`
       and `tools/probe-dapr-secret-scope.sh`.
     - Created `tools/production_deployment_pins.py`,
       `tools/production_deployment_health.py`,
       `tools/render_production_deployment.py`,
       `tools/production_deployment_openbao.py`,
       `tools/validate_production_deployment_evidence.py`,
       `tools/verify_production_deployment.py`,
       `tools/access_telemetry_c1_linkage_sql.py`,
       `deploy/dapr/in-pod-secret-scope-probe.txt` (LF-normalized in-pod BusyBox
       probe data piped over stdin to `kubectl exec -i ... -- /bin/sh -s`), and
       `tools/access-telemetry-c1-interchange-sources.json` (declarative C1
       provenance path manifest read by `tools/access_telemetry_c1_interchange.py`
       so offline JSON validation does not drag parked C1 `.ps1` scripts into
       hook discovery).
     - Updated `tools/run-prepared-rollout.py` to call
       `verify_production_deployment` and `validate_production_deployment_evidence`
       directly in Python (zero `pwsh`).
     - Migrated `tests/tooling/production_deployment_evidence/test_production_deployment_evidence.py`
       and `tests/tooling/access_telemetry_c1_sql_contract/test_linkage_sql_contract.py`
       to pure Python 3.12 stdlib; updated `tests/tooling/runtime_secret_store/test_scope_probe.py`;
       renamed all retained unittest files to `test_*.py`.
   - **Static Playwright config & hook Test-boundary alignment:**
     - Made `tests/Hexalith.Memories.Web.E2E/playwright.config.ts` static
       (removed conditional `webServer` ternary at line 38).
     - Updated `.github/actions/{after-unit-tests,after-integration-tests}/action.yml`
       to use exact `env -u GITHUB_ENV -u GITHUB_PATH -u GITHUB_OUTPUT -u GITHUB_STATE -u GITHUB_STEP_SUMMARY python3 -m unittest discover -s <dir> -p "test_*.py"`,
       moving `PYTHONDONTWRITEBYTECODE: '1'` and `PYTHONHASHSEED: '0'` into step
       `env:`.

## Exact direct gitlinks at `16c1d627` / `ec6dad8d`

| Submodule | Exact committed SHA |
| --- | --- |
| `references/Hexalith.Builds` | `0c59d28c727d2e0ae3d7a856db74d8f86563a0f8` |
| `references/Hexalith.EventStore` | `c28462a7a38e78817d65845c728679bf6b8d7b10` |
| `references/Hexalith.Platform` | `f64f8d92d9badafbb4834d916e697b789507e0f8` |
| `references/Hexalith.Commons` | `69948bfd6b1efbd2a1a06d797cd03c9ea80a98dd` |
| `references/Hexalith.FrontComposer` | `90bd0f62c12412184299abade0dd91f18d8301fb` |
| `references/Hexalith.McpCli` | `14fd904c82d65a9730447525d7bac12bc7a0b983` |
| `references/Hexalith.Tenants` | `c6c774f0a50bc096f496bd71a54f79cdb7476c97` |

## Verification results (`run-with-temp`, Builds `v6.15.2`, commit `ec6dad8d`)

- **Duplicate-scan discovery & gap-candidate qualification (`tools/scan_discovery.py` + `tools/scan_gap_candidates.py` with real `tools/jscpd/` JS/TS parser):**
  - `exhausted: False`, **60 selected files** (`python: 48`, `typescript: 8`,
    `yaml: 3`, `javascript: 1`, **`powershell: 0`**, **`bash: 0`**).
  - **`non_acceptable_notes: 0`** (down from `2,111`; exit code `0` — zero
    `.ps1`, `.sh`, or `.ts` discovery errors).
  - **`python_gap_candidates: 90`** (across 92 Python discovery errors;
    `test-boundary observations: 0` because pre-existing
    `tools/access_telemetry_campaign_profile.py` and
    `tools/verify_access_telemetry_lifecycle.py` have dynamic `importlib`/`exec`
    sites in `unresolved_imports`). All 7 pure-logic new Python modules
    (`production_deployment_pins.py`, `production_deployment_health.py`,
    `validate_production_deployment_evidence.py`, `validate_built_packages.py`,
    `validate-built-packages.py`, `run-prepared-rollout.py`,
    `access_telemetry_c1_linkage_sql.py`) have **0** discovery errors.
- **Policy & ownership (`ec6dad8d`):** Builds `v6.15.2` `audit_lint` (**pass**),
  `guard_actions` (**exit 0**), `guard_commitlint` (`16c1d627..ec6dad8d`,
  **exit 0**), and byte/mode/gitlink equality across all `890` owned/preserved
  paths (**0 diffs**).
- **Disposable candidate setup & render (`Builds v6.15.2`):** Calibrated
  candidate `setup/Hexalith.Memories.yml` from `ciTimeoutMinutes: 90` down to
  **`ciTimeoutMinutes: 60`** (measured full CI wall time dropped from ~53m to
  ~30m after retiring legacy release suites and migrating evidence tests to
  Python). Passed `tools/render.py` and `tools/render.py --check` cleanly
  (rendered 4 files under `rendered/Hexalith.Memories`).
- **Job 1 — Audited Release build, Coverlet unit manifest, built packages, all 7
  `after-unit-tests` Python suites, full fast `IntegrationTests`, Playwright Web
  E2E, and C1 SQL contract (`ec6dad8d`, `run-with-temp`, Builds `v6.15.2`):**
  - Audited Release restore (`NuGetAudit=true`, `NuGetAuditMode=all`,
    `TreatWarningsAsErrors=true`): **pass** (`2.12s`).
  - Release build (`NuGetAudit=false`): **pass** (`25.22s`).
  - All 9 Coverlet unit projects via Builds `v6.15.2` `ci_reports.ReportSession`
    (`coverlet-mtp` + TRX) + `stage_manifest`: **6,167/6,167 passed, 0 failed,
    0 skipped** (`134.59s`).
  - `tools/validate-coverage.py --manifest TestResults/shared-ci/unit.json`:
    **pass** (`0.52s`) at **81.85%** (`36,575/44,685 >= 76.50%`), 9 unique
    reports, 15 required assemblies, 3 required `Program.cs` files.
  - `tools/validate-built-packages.py`: **pass** (`11.50s`) — 10 built Release
    NuGet packages + 5 container project declarations validated without
    rebuilding.
  - All 7 retained `after-unit-tests` Python suites: **326/326 passed** in
    **`607.90s` (`10m 08s`)** (down from `34.3m`):
    - `built_packages`: 8/8 (`0.07s`)
    - `coverage_gate`: 27/27 (`0.19s`)
    - `published_host_profile`: 2/2 (`13.50s`)
    - `benchmark_reproducibility`: 4/4 (`0.17s`)
    - `production_deployment_evidence`: 92/92 (`7.85s`)
    - `access_telemetry_owner_discovery`: 31/31 (`4.21s`)
    - `access_telemetry_functional_retention`: 162/162 (`581.90s`)
  - **Full ordinary fast `Hexalith.Memories.IntegrationTests`:** **pass**
    (`550.56s` = `9m 11s`) — **855 total, 852 succeeded, 0 failed, 3 skipped**.
  - **Web E2E Playwright (`static playwright.config.ts`):** **pass** (`26.49s`
    total: `npm ci` `0.78s`, `typecheck` `0.15s`, `test` `25.46s`,
    `validate:artifacts` `0.10s` = 8 bounded evidence artifacts).
  - **`access_telemetry_c1_sql_contract` (migrated Python 3.12 stdlib):**
    **pass** (`6.05s`, down from `28.94s`) — **25/25 passed**.
- **Job 2 — Prepared OCI + live Python rollout/OpenBao/evidence + NightlyTests +
  Benchmarks (`ec6dad8d`, `run-with-temp`, Builds `v6.15.2`):**
  - `ci_prepared_oci.build_source_archives`: **pass** (`41.44s`) — all 5
    dual-platform `linux-musl-{x64,arm64}` OCI archives + 4 `dockerAmd64` views
    (`server`: oci `88b6d163fe3465aa...` / dockerAmd64 `95c77a70752af1ac...`;
    `mcp`: oci `17ed7ff1bbfe5ecb...` / dockerAmd64 `b40ccd713ab18add...`;
    `access-telemetry`: oci `a90139e542d77ee6...` / dockerAmd64
    `db3e61dec613105e...`; `access-telemetry-clock`: oci `2cf473b40b1fd59c...` /
    dockerAmd64 `bdb08ebb9a33ccdb...`; `domain-service`: oci
    `0293162b05b31d3e...`).
  - `python3 tools/run-prepared-rollout.py` (100% Python 3.12 stdlib): **pass**
    (`273.55s` = `4m 34s`, down from `331.84s`) — real kind cluster, Dapr
    `1.19.1`, TLS OpenBao bootstrap + isolation + root revocation, unmodified
    `secretstores.hashicorp.vault`, LLM OpenBao secret/missing-version/MCP-scope
    verification via `deploy/dapr/in-pod-secret-scope-probe.txt`, Dapr ACL
    allow/deny, FalkorDB/Redis/Dapr-token/Server fault injection & restoration,
    kind teardown (`No kind clusters found.`), and Python
    `validate_production_deployment_evidence.py`.
  - Nightly Release restore + build: **pass** (`24.33s`).
  - `Hexalith.Memories.Integration.NightlyTests`: **67/67 passed, 0 failed, 0
    skipped** (`444.45s`).
  - `Hexalith.Memories.Benchmarks` pass 1 + pass 2 +
    `tools/compare-benchmark-results.py`: **pass** (`p1=5.30s` sha
    `2d150390d7c593d6...`, `p2=5.53s` sha `47f58c8af8b5406e...`, `cmp=0.02s`,
    `Independent benchmark results match.`).
  - Total combined elapsed time across Prepared OCI + Rollout + Build +
    NightlyTests + Benchmarks: **`794.62s` (`13m 15s`)** vs **`45m 00s`
    (`2,700s`)** budget.
- **Debug/source catalog qualification (`ec6dad8d`, Builds `v6.15.2`):**
  `ci_debug_source.qualify` evaluated and restored 9 projects and passed
  `Hexalith.Memories.EventStore.Tests` **214/214, 0 failed, 0 skipped**
  (`39.71s`).
- **Unchanged parked C1 approval:** Production overlay files under
  `deploy/kubernetes/overlays/production/` are byte-identical to `16c1d627`;
  parked DW-730 approval mismatch was not altered.
- **Not run (gated on AD-21 maintainer provisioning):** Remote pushes, AD-21
  administration, production `setup/Hexalith.Memories.yml` registration &
  `tools/scan-coverage-gaps.json` entry review, App delivery adoption,
  post-adoption credential cleanup, and hosted CI/nightly runs.

## Pass 2 — Rebase onto `02360271`, Python gap reduction (`90` -> `30`), and `v6.15.3` qualification (`c55f8cbc`)

- **Rebased base (`Hexalith.Memories` live `origin/main`):** `02360271243c9dd239d8af6b413adc817df84b23` (tree `08a979fc87a6edb06ce96f65d66fbf6b6ee47bb6` — `ci(dapr): update Dapr CLI to 1.19.1 and runtime to 1.19.3`).
- **Active Builds release (`builds-version`):** `v6.15.3` (commit `2a7c80630e4fe2a13b322fd4c1d9410adf64fa9a`, fetched strictly from local `/home/administrator/projects/hexalith/builds` into `references/Hexalith.Builds`).
- **Final candidate commit (`/home/administrator/projects/hexalith/memories-story-22`, branch `story/22-adoption-preparation`):**
  - Commit 1 (rebased Phase 1): `46238c90` (`build(ci): add shared pipeline hooks and remove obsolete tooling`)
  - Commit 2 (rebased Option A1): `854794b6` (`build(ci): migrate hook rollout scripts to Python and retire legacy release tooling`)
  - Commit 3 (FINAL HEAD): `c55f8cbc8705cbb9ce02bd047082b676b26524e9` (tree `b379d7a3b2a25e43d8de756493294b7abac9e1d8`) — `build(ci): clear Python dynamic-import blockers and consolidate rollout process runner`:
    - Ported `02360271`'s `DAPR_RUNTIME_VERSION = "1.19.3"` default into `tools/run-prepared-rollout.py` and `tools/verify_production_deployment.py`.
    - Eliminated the 2 non-test `unresolved_imports` (`tools/access_telemetry_campaign_profile.py` `spec_from_file_location`/`compile`/`exec` replaced with `set_capacity_module` hook + authenticated `campaign_capacity.py` CLI fallback; `tools/verify_access_telemetry_lifecycle.py` `_run_inline_kubectl` `compile`/`exec`/`os.environ` replaced with `set_inline_kubectl_handler` hook + `--end-of-options` on 3 `git show` calls).
    - Replaced bare `import access_telemetry_functional_retention as core` in `tools/access_telemetry_functional_target.py` with explicit `from access_telemetry_functional_retention import (...)` (eliminating import-index name collision against `tests/tooling/access_telemetry_functional_retention/` while keeping the test directory path unchanged for pre-adoption `ci.yml`).
    - Consolidated duplicated rollout `subprocess.run`/`subprocess.Popen` calls across `verify_production_deployment.py`, `production_deployment_openbao.py`, and `render_production_deployment.py` into `tools/production_deployment_process.py` (`23` -> `2` process boundaries).
    - Extracted `tools/validate_coverage.py` (thin CLI wrapper at `tools/validate-coverage.py`) so `test_validate_coverage.py` uses static import instead of `spec_from_file_location`; cleaned `verify-access-telemetry-lifecycle.py` (`3` -> `0`) and test-file search-path/env/reflection sites so all 17 `test_*.py` files have **0 errors**.
- **Duplicate-scan discovery & gap-candidate qualification (`c55f8cbc`, real `tools/jscpd/` TS parser):**
  - `exhausted: False`, **62 selected files** (`python: 50`, `typescript: 8`, `yaml: 3`, `javascript: 1`, `powershell: 0`, `bash: 0`).
  - **`non_acceptable_notes: 0`**, **`observations: 20`** (test boundary active; **0 errors across all 17 `test_*.py` files**).
  - **`python_gap_candidates: 30`** (down from `90`) across 8 `tools/*.py` files — all genuine external binary invocations (`kubectl`, `kind`, `dapr`, `docker`, `openssl`, `curl`, `jq`, `psql`, `buildsCli.dll`, `k3s`, `mount`, `tar`, `helm`, `ssh-keygen`, `cloud-localds`, `ssh`, `qemu`, `git grep`, `git merge-base`) unmodeled by `scan_discovery.py`:
    - **12 active CI/rollout/telemetry gaps (6 files):** `tools/production_deployment_process.py` (2: `run_command` line 30, `start_background_command` line 49), `tools/verify-backup-recovery.py` (1: line 27), `tools/access_telemetry_owner_discovery.py` (1: line 421), `tools/access_telemetry_functional_retention.py` (1: line 1724), `tools/access_telemetry_campaign_profile.py` (2: lines 130, 272), `tools/verify_access_telemetry_lifecycle.py` (5: lines 759, 2546, 4141, 4536, 5568).
    - **18 archived historical VM helper gaps (2 files):** `tools/access_telemetry_functional_target.py` (12: `_local` x10 at line 130 + `Popen` at lines 449, 723) and `tools/access_telemetry_functional_guest.py` (6: `run` x6 at line 39).
- **Full `v6.15.3` re-qualification on `c55f8cbc` (`run-with-temp`):**
  - Policy & ownership (`Builds v6.15.3`): `audit_lint` **exit 0**, `guard_actions` **exit 0**, `guard_commitlint` (`02360271..c55f8cbc`) **exit 0**, `883` owned/preserved paths **0 diffs** against `02360271`.
  - Disposable candidate `setup/Hexalith.Memories.yml` (`ciTimeoutMinutes: 60`, digest-pinned `prerequisites.rollout` images, `tests.debugSource.submodules`): `tools/render.py` **exit 0**, `tools/render.py --check` **exit 0** (4 rendered files).
  - CI path: audited Release restore (`1.21s`), Release build (`10.76s`), 9 Coverlet unit projects (`6,167/6,167`, `111.57s`), `validate-coverage.py --manifest` (**81.85%**, `36,575/44,685 >= 76.50%`, `0.52s`), `validate-built-packages.py` (10 packages + 5 containers, `10.31s`), all 7 `after-unit-tests` Python suites (`326/326`, `645.12s` = `10m 45s`), full ordinary `Hexalith.Memories.IntegrationTests` (**855 total, 852 succeeded, 0 failed, 3 skipped**, `549.05s` = `9m 09s`), Playwright Web E2E (`7/7` + 8 artifacts, `29.20s`), `access_telemetry_c1_sql_contract` (`25/25`, `6.32s`).
  - Nightly/Rollout/Debug-source path: `ci_prepared_oci.build_source_archives` (`77.80s`, 5 dual-platform OCI archives + 4 `dockerAmd64` views), live Python `tools/run-prepared-rollout.py` with **Dapr `1.19.3`** (`255.59s` = `4m 16s`, kind teardown `No kind clusters found.`), Nightly Release build (`15.64s`), `NightlyTests` (**67/67 passed**, `479.42s`), `Benchmarks` pass 1 (`5.87s`, sha `b371874dac469efb...`) + pass 2 (`6.15s`, sha `77b661b5702605a1...`) + `compare-benchmark-results.py` (`0.02s`, `Independent benchmark results match.`) — combined **`840.49s` (`14m 00s`) vs `45m 00s` budget**; `ci_debug_source.qualify` (`v6.15.3`, 9 projects, `214/214`, `57.44s`).
- **Push hold respected:** Because `python_gap_candidates == 30 > 0`, **NO push** was performed to `Hexalith.Memories` `main` — held pending maintainer decision on approving the 30 candidates (or retiring the 18 archived VM helper candidates to leave 12).

## Pass 3 — Maintainer-approved Option 1 (12 active gaps), rebase onto `ee83d071`, `v6.15.3` qualification, and push (`b9f19c9f`)

- **Maintainer approval (2026-12-06):** Approved detaching the 2 archived QEMU/SSH VM helpers (`tools/access_telemetry_functional_{target,guest}.py`) from hook reachability, approved the exact 12 remaining active Python gap candidates across 6 files (decision `{"story": "22", "date": "2026-12-06"}`), and authorized pushing the rebased, fully qualified commit to `Hexalith.Memories` `main` using the module-agent token.
- **Rebased base (`Hexalith.Memories` live `origin/main`):** `ee83d071d7a53966b7e978877733d103be4da3a0` (tree `62d57dad7eaad6e7d2acc2285948bcb38bfb6166`, Merge PR #80 `feat/34-1-accept-v1-ingestion-at-eventstore-first`).
- **Pushed commits on `Hexalith/Hexalith.Memories` `refs/heads/main` (`ee83d071..b9f19c9f`):**
  1. `3ab602bb` — `build(ci): add shared pipeline hooks and remove obsolete tooling`
  2. `4f217184` — `build(ci): migrate hook rollout scripts to Python and retire legacy release tooling`
  3. `c1d4902a` — `build(ci): clear Python dynamic-import blockers and consolidate rollout process runner`
  4. **`b9f19c9fb9b07ad8550145be706ad63fdfcb03a0`** (tree **`09801b5b98069f27fef65e54ca4bb3ce3a9f84c1`**) — `build(ci): detach archived VM helpers from functional-retention hook`: removed dead unreachable `access_telemetry_functional_target` imports from `tools/access_telemetry_functional_retention.py`, updated `test_retired_vm_preparation_refuses_before_missing_tools_or_bundle_writes` in `test_functional_retention.py`, and retired `tests/tooling/access_telemetry_functional_retention/test_functional_target.py` (keeping `tools/access_telemetry_functional_{target,guest}.py` archived in place per `sprint-change-proposal-2026-10-16.md`).
- **Duplicate-scan discovery & approved 12-entry gap artifact (`b9f19c9f`, real `tools/jscpd/` TS parser):**
  - `exhausted: False`, **59 selected files** (`python: 47`, `typescript: 8`, `yaml: 3`, `javascript: 1`, `powershell: 0`, `bash: 0`).
  - **`non_acceptable_notes: 0`**, **`observations: 20`** (**0 errors across all 16 `test_*.py` files**).
  - **`python_gap_candidates: 12`** — exact 12 approved active sites across 6 files (`tools/production_deployment_process.py`: 2, `tools/verify-backup-recovery.py`: 1, `tools/access_telemetry_owner_discovery.py`: 1, `tools/access_telemetry_functional_retention.py`: 1, `tools/access_telemetry_campaign_profile.py`: 2, `tools/verify_access_telemetry_lifecycle.py`: 5), saved in `hexalith.scan-coverage-gaps.v1` format to [`approved-scan-gaps-20261206.json`](./approved-scan-gaps-20261206.json) (`5,356` bytes; staged for Maintainer Pass 1 registration — `tools/scan-coverage-gaps.json` left untouched until `setup/Hexalith.Memories.yml` is registered).
- **Full `v6.15.3` pre-adoption qualification on `b9f19c9f` (`run-with-temp`):**
  - Policy & ownership (`Builds v6.15.3`): `audit_lint` **exit 0**, `guard_actions` **exit 0**, `guard_commitlint` (`ee83d071..b9f19c9f`) **exit 0**, `883` owned/preserved paths **0 diffs** vs `ee83d071`.
  - Job 1 — CI path (`1,286.90s` = `21m 27s`): audited Release restore (`2.69s`), Release build (`21.57s`), 9 Coverlet unit projects (`6,193/6,193`, `117.32s`), `validate-coverage.py --manifest` (**82.49%**, `37,573/45,547 >= 76.50%`, `0.50s`), `validate-built-packages.py` (10 packages + 5 containers, `10.13s`), all 7 `after-unit-tests` Python suites (**300/300**, `606.97s` = `10m 07s`: `built_packages` 8/8 `0.06s`, `coverage_gate` 27/27 `0.13s`, `published_host_profile` 2/2 `14.19s`, `benchmark_reproducibility` 4/4 `0.15s`, `production_deployment_evidence` 92/92 `7.57s`, `access_telemetry_owner_discovery` 31/31 `1.60s`, `access_telemetry_functional_retention` 136/136 `583.27s`), full ordinary `Hexalith.Memories.IntegrationTests` (**855 total, 852 succeeded, 0 failed, 3 skipped**, `482.31s` = `8m 02s`), Playwright Web E2E (`7/7` + 8 artifacts, `27.83s`), `access_telemetry_c1_sql_contract` (`25/25`, `6.59s`).
  - Job 2 — Nightly/Rollout/Debug-source path (`916.08s` = `15m 16s`): `ci_prepared_oci.build_source_archives` (`62.71s`, 5 dual-platform OCI archives + 4 `dockerAmd64` views: `server` oci `805ac5de6b314071...`/amd64 `204ccc7d1e8dc1a5...`, `mcp` oci `0b2b466eb051b3ed...`/amd64 `d337b5b803af02b8...`, `access-telemetry` oci `05cc854d1846641e...`/amd64 `ca1c80afd7f3e166...`, `access-telemetry-clock` oci `8a945e90b0bfacde...`/amd64 `c4ee9169eccf9964...`, `domain-service` oci `f395dccd3398859e...`), live Python `tools/run-prepared-rollout.py` with **Dapr `1.19.3`** (`350.66s`, kind teardown `No kind clusters found.`), Nightly Release build (`16.30s`), `NightlyTests` (**67/67 passed**, `414.01s`), `Benchmarks` pass 1 (`5.63s`, sha `697eb42a43033308...`) + pass 2 (`5.43s`, sha `2bdfe33dd3b13783...`) + `compare-benchmark-results.py` (`0.02s`, `Independent benchmark results match.`) — combined **`854.76s` (`14m 15s`) vs `45m 00s` budget**; `ci_debug_source.qualify` (`v6.15.3`, 9 projects, **219/219 passed**, `50.64s`).
- **Push receipt:** Confirmed `git ls-remote origin refs/heads/main == ee83d071d7a53966b7e978877733d103be4da3a0` immediately prior to push, pushed `HEAD:refs/heads/main` with `--force-with-lease` via the module-agent token (`/home/administrator/.config/gh-module-agent/token`), and verified post-push `refs/heads/main == b9f19c9fb9b07ad8550145be706ad63fdfcb03a0`. GitHub reported bypassing the PR requirement and 3 required status checks. Ready for Maintainer Pass 1 cutover (AD-21 provisioning + CiCd `setup/Hexalith.Memories.yml` + `tools/scan-coverage-gaps.json` + `rendered/` + `references/Hexalith.Memories` registration).
