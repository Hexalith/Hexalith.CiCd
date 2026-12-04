---
title: '17 — Migrate Folders'
type: "chore"
created: '2026-11-16'
status: "done"
baseline_commit: '7d32df03405c876df6f098aec4036207bf35af1d'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/specs/spec-cicd/evidence/17/planning.md'
ticket: 17
v6_key: "17"
baseline_revision: "7d32df03405c876df6f098aec4036207bf35af1d"
---

Derived from the unchanged, published [v6 approval record](../../../../implementation-artifacts/spec-17-migrate-folders.md). The original approval remains authoritative.

## Migrated acceptance contract

Ticket requirement trace — R10, R16. This is the v7 mapping of the original scope, not new verification evidence.

Move Folders onto the shared pipelines. Its kept product checks become the first custom actions (end-to-end and accessibility as hooks with the browsers knob, contract-spine, and nightly-drift as the nightly hook), its drift and policy lanes are classified with the gate rule, and its 27 YAML-asserting tests are deleted (R10, R16).

Original v6 acceptance and handoff (story 17)

Check the AD-21 maintainer preconditions first, including the hexalith-release environment with this module's own Zot push identity and a nuget.org policy scoped to its package IDs, added beside the existing one. Product-side changes (custom actions, gate-rule deletions, deleting module NuGet audit waivers and a tool-only root package.json, its lockfile and .husky/) go in references/Hexalith.Folders with the module-agent token; never edit owned files there. A CiCd agent adds the waivers to Builds' Props/, and adoption waits for a builds-version that contains them. Then commit submodule + setup file + render here; delivery adopts the module. Right after adoption, the maintainer turns on immutable releases, deletes the other nuget.org policies, and removes the repo from the legacy org secrets, the NUGET_API_KEY scope, and the legacy Zot push.


<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Folders still uses legacy pipelines and duplicates product checks among CI, drift and policy lanes.

**Approach:** Preserve product coverage as centrally enabled hooks, remove CI/tooling/story-evidence assertions, then adopt through AD-21 delivery and verify the next nightly outcome.

## Boundaries & Constraints

**Always:** Preserve concurrent work in the approved isolated branch. Respect migration order and predecessor checkpoints before adoption. Use module-agent for product writes, CiCd-agent for CiCd/Builds, command-local maintainer for administration. Preserve SDK11 and published targets, product checks and foreign content. Keep waivers only in released Builds Props. Use `run-with-temp`; record full revisions and actual failures.

**Never:** Edit owned module portions, initialize nested submodules, obtain the App key, weaken audits/tests, inherit the pilots' exception, invent live-provider evidence, duplicate test execution, revoke legacy access before adoption, or count a `qualify-bump` run or another module's row as its nightly outcome.

**Human decision, 2026-11-16:** Approved a Folders-only pre-adoption checker substitute: released policy/commit checks, exact owned-tree preservation, package-mode Release build and every retained test/product hook with saved revisions/results. This applies only to exact product-preparation commits before real adoption. The normal checker resumes after adoption; no owned-file edits, nested initialization, credential broadening or audit/test bypasses are authorized.

## I/O & Edge-Case Matrix

| State | Expected behavior |
| --- | --- |
| Missing prerequisite, denied API or main race | Stop the dependent write; preserve exact evidence and revalidate. |
| Mixed product/workflow test | Remove forbidden assertions; preserve product behavior checks. |
| Project assigned to a hook | Execute its complete retained suite once; shared discovery delegates it. |
| Missing runtime, failed product test or unavailable audit | Fail explicitly; never add a skip or waiver in the module. |
| No releasable change | Record genuine nothing-to-release; do not force a version. |

</frozen-after-approval>

## Code Map

- `evidence/17/planning.md` under the main spec folder: revisions, AD-21 GET/UI readbacks, exact mixed-test map and preparation proposal.
- Folders `Hexalith.Folders.CI.slnx`, `global.json`, `Directory.Build.props`, `src/Hexalith.Folders.Client/` — package build, SDK11, audit waiver and net10 generator/tool-runtime seam.
- Folders `tests/Hexalith.Folders.Contracts.Tests/{Deployment,OpenApi}/`, `scripts/tests/`, `tests/tools/` — classify each assertion; retain contract, generated-client, browser, Dapr-security and provider behavior.
- Builds `Github/lib/{ci_pipeline,ci_environment,local_check,guard_actions,audit_lint}.py` — released shared classification/environment/checking; no module setup action may replace these.
- CiCd `tools/{render,validate,check_global,scan}.py`, `setup/README.md` — existing render, committed-candidate and live-action validation; preserve other registrations.

## Tasks & Acceptance

**Execution:**

- [x] `evidence/17/` — verify predecessors; provision AD-21 in order: App selection, assessed stale CodeQL/legacy remnants, exact rulesets, main-only release environment, isolated Zot push pair, additive `Hexalith.Folders*` NuGet policy, disabled default scans, exact switch, retention and org grants. Capture baseline and preserve legacy access.
- [x] Folders `tests/Hexalith.Folders.Contracts.Tests/{Deployment,OpenApi}/`, `scripts/tests/`, `tests/tools/` — apply the recorded per-method gate map; remove workflow/tooling/story assertions and redundant scheduled wrappers, retain all product and deployment-security tests. Update gate classification evidence; 27 is an old estimate, not a deletion quota.
- [x] Folders `package.json`, `package-lock.json`, `Directory.Build.props` — retire tool-only npm files and module audit waiver; remove `.husky/` only if present. Record actual central-waiver needs; any required Builds `Props/` change must ship before adoption.
- [x] Folders `src/Hexalith.Folders.Client/{Hexalith.Folders.Client.csproj,Generation/}`, `tests/tools/run-forgejo-smart-http-alpine-smoke.ps1` — align nonpublished generator/runtime execution with SDK11, scope NSwag runtime roll-forward, propagate shared build/audit settings and fix Alpine runtime mismatch. Preserve generated-byte and real provider assertions.
- [x] Folders `.github/actions/{after-unit-tests,after-integration-tests,nightly}/action.yml`, `tests/tools/` — create composite hooks reusing shared outputs/environment. Run complete Contracts/Client projects once in the first hook; complete UI.E2E including accessibility once in the second; distinct provider smoke/classification/redaction checks nightly. Verify nonvacuous execution and failure propagation.
- [x] `setup/Hexalith.Folders.yml`, `rendered/`, `references/Hexalith.Folders` — after approved preparation proof and protected-token publication, register CI solution, Dapr/browsers, three hooks and four required direct submodules. Delegate complete hook-owned projects with `tests.exclude`; preserve automatic AppHost/integration classification. Commit prepared remote gitlink, setup and render together; validate before central publication.
- [x] `evidence/17/` — authenticate delivered ref, report, sole adoption parent and full tree preservation; immediately enable immutable releases and retire only this module's legacy NuGet/secret/key/Zot access. Record normal checker, green CI and next scheduled release outcome before story-17 acceptance.

**Acceptance Criteria:**

- Given verified prerequisites and predecessor checkpoints, when delivery adopts Folders, then one authenticated commit establishes its perimeter and preserves product/foreign content.
- Given a retained suite failure, when its shared stage or hook executes, then CI fails without lost coverage, duplicate runs or an allow-not-runnable exemption.
- Given generated artifacts and provider checks, when the SDK11 package build and nightly hook execute, then artifact identity and actual provider behavior pass with compatible runtimes.
- Given adopted green main, when a nightly run (CAP-13) after adoption completes, then successful publication or nothing-to-release and immediate credential retirement establish CAP-16 completion.

## Implementation Notes

- 2026-12-01 readiness requalification ([receipt](../../../../specs/spec-cicd/evidence/17/local-readiness-20261201.json)) against CiCd `6bd0997180fafdca500c88825fad209ca03440ad`, released Builds `v6.12.1` (`dd4b4864bc44cdde05e9273b1654eeaef56befde`), and live `Hexalith.Folders` `main` `fcedb1dd3d28a03071d7d81a4d2d7f50646ab0b0` (tree `8cc37a5ae974a9572cc10e534833089958ad8a9b`, 49 commits ahead of the merged `3f0b1b303c7a648f2406e16194f36d931e225bac` Python-hook commit):
  - **Resolved since 2026-11-29:** All predecessor checkpoints (Stories 11–16, including `McpCli` and `Conversations`) are now `done`; the Python hook migration (`3f0b1b303c7a648f2406e16194f36d931e225bac`) is merged on Folders `main`; `tools/scan_discovery.py` + `tools/scan_gap_candidates.py` report `0` `.ps1` errors and `26` Python coverage-gap candidates (`0` non-candidates, `15` selected files).
  - **Passing gates against Builds `v6.12.1`:** `tools/render.py --check` (production and disposable `v6.12.1` candidate); released `v6.12.1` `audit_lint` and `guard_actions`; disposable audited package-mode Release restore and build (`0` warnings, `0` errors); `dotnet format whitespace` and `CI=true dotnet format analyzers`; all 8 non-excluded shared-CI unit test projects (2,734 tests, 0 failures, 0 skips); `Contracts.Tests` (805/805), `Client.Tests` (447/447), `Hexalith.Folders.Tests` (2,761 passed, 0 skipped, 2 explicit), `scripts.tests.test_release_packages` (5/5), `run_capacity_smoke_ci_gates.py`, `run_capacity_calibration_gates.py`, and `run_nightly_drift_gates.py --provider-profile pinned-snapshots`. Confirmed `module/hexalith.module-manifest.v2.json` is a `<None>` data file only (`moduleManifest: null`) and three projects declare `<ContainerRepository>` (`hexalith-folders-{server,ui,workers}`).
  - **Remaining blockers holding adoption:** (1) AD-21 administration on `Hexalith/Hexalith.Folders` is still unprovisioned (live read-only GETs via `gh-cicd-agent` confirm `rulesets: []`, only the `production` environment without `hexalith-release`, and orphan tag `v1.1.0` -> `e88aca956ff24cd6371a5fe3446034c45c70e644` with HTTP 404 release; org grants, stale CodeQL cleanup, isolated Zot push pair, and additive `Hexalith.Folders*` NuGet Trusted Publishing policy require an explicitly authorized interactive maintainer session per AD-7); (2) re-retiring legacy workflow-YAML assertions on Folders `main` — 20 C# files in `tests/Hexalith.Folders.Contracts.Tests/`, `scripts/tests/test_prepare_ci_topology_projects.py`, plus active hook defect `tests/tools/run_capacity_calibration_gates.py:226` reading `.github/workflows/release.yml` — must be sequenced with adoption so unadopted legacy `contract-spine.yml` does not break beforehand; (3) human review decision needed for the 26 Python scan coverage-gap candidates in `tools/scan-coverage-gaps.json`; (4) legacy coverage-gate disposition (`v6.12.1` `ci_config.py` forbids excluded projects in `tests.reports.coverage.projects`, and `Hexalith.Folders.Tests` alone yields 66.47% line / 77.32% branch without `src/Hexalith.Folders.Aspire/`). Production `setup/`, `rendered/`, remote settings, and concurrent uncommitted work in `/home/administrator/projects/hexalith/folders` were left untouched.

- 2026-11-29 Python hook migration and runtime-blocker resolution ([receipt](../../../../specs/spec-cicd/evidence/17/python-hooks-qualification-20261129.json)): migrated the 6 hook-executed PowerShell scripts to Python 3.12 stdlib, pointed `.github/actions/{after-unit-tests,after-integration-tests,nightly}/action.yml` at them, isolated Core's 2 external-provider tests and AppHost's 10 opt-in Aspire/FR58 tests as `Explicit = true`, wired Platform Keycloak 26.6.4 SPI JAR build + `--sdk-assembly` (11/11) and `--apphost-assembly` (5/5) runs into `run_complete_project_tests.py`, and regenerated the PD10 v2 conformance manifest. Rebased cleanly onto `Hexalith.Folders` `origin/main` `aa54404301aacfdb716ff20160d16ea719219970` (`3f0b1b303c7a648f2406e16194f36d931e225bac`, tree `39f179231419aa8747ecd665ac04122c88cff026`), qualified against released Builds `v6.11.3` (`e66d782a769ac98afca6ee347171de2df1137198`) with exact owned-tree preservation (0 owned paths changed), `audit_lint`, `guard_actions`, `commitlint`, CiCd scanner (`0` `.ps1` errors, `26` Python gap candidates, `0` non-candidates), audited Release build, and all 11 hooks passing, then published `story/17-python-hooks-and-runtime-fixes` via `gh-module-agent` (verified remotely at `3f0b1b303c7a648f2406e16194f36d931e225bac`). Production registration, AD-21 provisioning, predecessor closure, adoption, and nightly acceptance remain open.

- 2026-11-29 readiness requalification ([receipt](../../../../specs/spec-cicd/evidence/17/local-readiness-20261129.json)) against CiCd `46d59b5965a53eca51ef55773f2039182bb1cc3c`, released Builds `v6.11.3` (`e66d782a769ac98afca6ee347171de2df1137198`), and live Folders `main` `d0c26aa7db3bd058d6661faa74b8888acfb5c360` (tree `0b66d13ef8f27d8c12ca8685313ef1219944f910`):
  - **Passing gates:** `tools/render.py --check` exits 0; released `v6.11.3` `audit_lint` and `guard_actions` both pass on Folders `d0c26aa7db3bd058d6661faa74b8888acfb5c360`; disposable audited package-mode Release restore and build of `Hexalith.Folders.CI.slnx` against `v6.11.3` and Folders' four direct dependency pins (`McpCli`, `Memories`, `Platform`, `Tenants`) passes with **0 warnings and 0 errors** (log SHA-256 `6d5b03decbea81adb9434243f76f9d1b75d9ed62ede2c90303c7c61ae5426976`).
  - **Open blockers holding adoption:** (1) Predecessors Stories 15 (`McpCli`) and 16 (`Conversations`) remain `in-progress`; (2) AD-21 administration on `Hexalith/Hexalith.Folders` is not provisioned (live read-only GETs confirm `rulesets: []` and only the `production` environment; `hexalith-release`, org grants, Zot push pair, additive `Hexalith.Folders*` NuGet policy, stale CodeQL cleanup, and `v1.1.0` tag assessment require interactive maintainer authorization); (3) `e0d3217d17c9cb2c4a7227bf24a505bf54389fca` and `ecda102dd54b771a44d72fe1d078223869f09bc4` restored legacy `package.json`/`package-lock.json` and 13 retired CI/workflow/tooling files on Folders `main` (20 Contracts test files currently reference `.github/workflows`) so unadopted legacy CI stayed green; (4) `tools/scan_discovery.py` (`96c96dcb3e07dc3dfb9f3d46c5fda9482eab1033`) still reports **354 errors** across 7 hook-reachable `.ps1` scripts (digest `bfa169fcfaa7029aa68ace4e19833f70128954dba5bfe26261d4b15bcf82a71d`), and `tools/nightly_acceptance.py` disallows coverage gaps outside Python sources; (5) hook runtime blockers remain (`Fr58PublicMutationSearchRoundTripTests.LivePathPrerequisitesSatisfied()` returns `false` and 6 explicit `WorkloadEnrollmentComponentTests` require Platform component manifests; `Hexalith.Folders.Tests` skips 2 provider tests rejected by strict complete-project counting; `Hexalith.Folders.Server.Tests` requires a Maven/Java 21 build of `keycloak-workload-binding-1.0.0-SNAPSHOT.jar` absent from shared `ci.yml`); (6) Folders has since added `module/hexalith.module-manifest.v2.json`, `.config/dotnet-tools.json` (`6.11.0`), and a legacy coverage gate (75% line / 80% branch on `FolderArchiveTenantGate.cs`) not yet reflected in the candidate setup. No production setup, rendered delivery, owned module file, remote setting, or concurrent work in `/home/administrator/projects/hexalith/folders` was modified.

- The 2026-11-18 resume used CiCd `dc931eafa9f50c68f847650ea0d7aa60c8bfce0e`
  and two locally available Folders snapshots. An explicit, versionless
  `Aspire.Hosting.AppHost` reference fixes `NU1009`. Audited Release restore
  and build plus the complete Contracts, Client, UI.E2E and prepared Server
  suites passed against the umbrella dependency pins. The later cached main
  restore fails with `NU1506` because Tenants and Builds both declare
  `Aspire.Hosting.Dotnet`. The exact AppHost edit is available in the detached
  worktree `/home/administrator/projects/hexalith/folders-story-17-candidate`
  based on `a53fcb940fa1114fe3ead0af2775af388e39432c`. Publication requires a
  fresh fetch and [exact-input qualification](../../../../../docs/pre-adoption-publication.md).
- The [2026-11-18 qualification](../../../../specs/spec-cicd/evidence/17/local-resume-20261118.md)
  supersedes earlier results where it retested the same gate. Released audit,
  action and candidate commit checks passed, and local script discovery still
  failed. The complete core run rejected two provider skips and AppHost timed
  out. The Server hook needs shared preparation of its Keycloak fixture, and
  the selected delivery release still needs a compatible Aspire catalog.
  Predecessor checkpoints, publication, AD-21 adoption and the nightly outcome
  remain open.

- Resume, 2026-11-16: implementation checkout is `/home/administrator/projects/hexalith/cicd-story-17-resume`, branch `story/17-migrate-folders-resume`, created from freshly fetched CiCd main `b836159cea272e5211333296936106cf82833a27`. Resolve `{project-root}` context paths to this checkout. Preserve the original baseline and frozen intent. The prior published Folders candidate and source evidence are available in the clean sibling checkout `/home/administrator/projects/hexalith/cicd-story-17`; use its Git objects read-only to populate local direct checkouts if needed. Continue local implementation and verification sequentially; no pushes, remote Git operations, provisioning, adoption, or credential changes in step 03. Preserve both earlier workspaces.

- Implementation follows the rendered step-03 local-only boundary: no pushes, remote Git operations or external provisioning in this handoff. Prepare the concrete local candidate and verification; leave live rollout tasks unchecked until that boundary is explicitly resolved. This does not narrow final story acceptance. Read source dependencies from existing local Git objects rather than changing the original workspace.

- Resume qualification, 2026-11-16: [current evidence](../../../../specs/spec-cicd/evidence/17/resume.md)
  revalidates the exact published local candidate against CiCd
  `b836159cea272e5211333296936106cf82833a27`. Production and candidate render,
  local validator boundaries, classification and all nine strict-runner
  boundaries pass. The eight unchanged historical audit declarations and
  940 unchanged discovery diagnostics still fail. Reconstructed prior source
  proves that the retained failing tests and sprint controls are unchanged;
  the evidence distinguishes required real component/owner/provider setup
  from the frozen FR58 product prerequisites. No additional product edit,
  production registration, remote operation or acceptance completion is claimed.

- Publication authorization, 2026-11-16: after the local qualification handoff, the human requested `push all changes to main`. Publish this resume's spec update and verification evidence on current CiCd main, preserving the recorded failed gates and incomplete acceptance. The earlier local-only statements describe implementation; this subsequent request authorizes publication of the handoff.

- Current local readiness, 2026-11-16: [limited requalification](../../../../specs/spec-cicd/evidence/17/local-readiness-20261116/README.md)
  pins committed CiCd `0f25d19ba712eee9aae59d118251b854bbffd120` and the
  unchanged committed Folders candidate. Changed rendering and discovery sources were checked:
  production/candidate render and local validator boundaries pass, all five
  proposal output hashes remain identical, and discovery retains the exact
  940 diagnostics. Unchanged product, audit, classification and strict-runner
  outcomes were preserved by source identity without duplicate execution.
  No additional safe product edit was established. Frozen prerequisites,
  shared policy failures and live acceptance remain incomplete; production
  registration, owned module content and gitlinks were not changed.

## Spec Change Log

- 2026-11-18 — Human approved the [on-demand nightly sprint change](../../../sprint-change-proposal-2026-11-18-on-demand-nightly/sprint-change-proposal-2026-11-18-on-demand-nightly.md) (section 4.5): a nightly run on `main`, scheduled or dispatched with `qualify-bump` false, satisfies this story's nightly criterion, judged on this module's own rows (CAP-13, CAP-16). Reworded the scheduled-night lines, including frozen ones; no other constraint changed. The manual-dispatch prohibition became a ban on counting `qualify-bump` runs or another module's row.
- 2026-12-01 — Maintainer authorized interactive AD-21 GitHub and Zot provisioning on `Hexalith/Hexalith.Folders` using command-local `GH_CONFIG_DIR=/home/administrator/.config/gh` and `kubectl --context jpiquot@local -n registry-distribution` (receipt [ad21-provisioning-20261201.json](../../../../specs/spec-cicd/evidence/17/ad21-provisioning-20261201.json)), confirmed leaving historical orphan tag `v1.1.0` (`e88aca956ff24cd6371a5fe3446034c45c70e644`) untouched beneath the new `v tags` ruleset, decided to keep hook exclusions (`Contracts`, `Client`, `Server`, `AppHost`, `UI.E2E`, `Core`) and omit Builds `v6.12.1` native `tests.reports.coverage` from `setup/Hexalith.Folders.yml`, approved recording all 26 inspected Python scan coverage-gap entries (14 in pinned `references/Hexalith.Platform/infrastructure/keycloak-workload-binding/{component_fixture,run_owned,run_owned_component,verify_component}.py` and 12 in `tests/tools/run_forgejo_smart_http_alpine_smoke.py`) in `tools/scan-coverage-gaps.json` (story `"17"`, date `"2026-12-01"`), directed verifying and adding the additive `Hexalith.Folders*` NuGet Trusted Publishing policy directly in `nuget.org` (`30307`), and authorized landing the 1-line `Hexalith.Platform` `verify_component.py:76` root-group fix (`4327b5d6c4a046529d0c9b80a183c73c456c06fa`) for non-1000 GitHub runner UIDs.

## Review Triage Log

## Verification

- `run-with-temp uv run --locked --script tools/render.py --check` — reproducible cause/render.
- `run-with-temp uv run --locked --script tools/validate.py` — full committed/global/live-action verdict, using intended read-only authentication privately.
- `run-with-temp python3 references/Hexalith.Builds/check.py` — successful post-adoption standalone-module check.
- Execute complete delegated projects, built browser checks, provider smoke and deterministic generation under disposable product workspaces; retain exact inputs, outputs and nonzero failures. Inspect authenticated settings/delivery trees and the real scheduled-night outcome.
- 2026-12-01 live adoption, hardening, and CAP-13 nightly closure ([task7-closure-20261201.json](../../../../specs/spec-cicd/evidence/17/task7-closure-20261201.json), [ad21-provisioning-20261201.json](../../../../specs/spec-cicd/evidence/17/ad21-provisioning-20261201.json), [pre-adoption-qualification-20261201.json](../../../../specs/spec-cicd/evidence/17/pre-adoption-qualification-20261201.json), [nightly-acceptance-46744385431.json](../../../../specs/spec-cicd/evidence/17/nightly-acceptance-46744385431.json)):
  - Provisioned AD-21 preconditions (`Protect main` and `v tags` rulesets, main-only `hexalith-release` environment, additive org pull/NuGet grants, isolated Zot principal `hexalith-folders-publish` for `hexalith-folders-{server,ui,workers}`, and reload-verified additive NuGet Trusted Publishing policy `30307`).
  - Qualified and pushed product-only cleanup commit `b2a4ce7e7ce5dd136f187c788b5005cb655bbe0d` (`0` owned changes; Builds `v6.12.1` `audit_lint`, `guard_actions`, `commitlint`, 8 shared unit projects 2,734/2,734, all 11 hooks including Contracts 718/718, Client 451/451, Core 2,781+2 explicit, Server 1,799+11 live Keycloak, AppHost 180+5 live Keycloak, UI.E2E 64/64, Forgejo 16.0.3/15.0.7, and 26/26 scan gap parity).
  - Registered `setup/Hexalith.Folders.yml` + `rendered/` + `tools/scan-coverage-gaps.json` in CiCd `222b0d98d334dfcf800b2095a008bbb3fce384ec` (`tools/validate.py` passed `"global": true`, all 8 modules). Delivery `46720479050` adopted Folders as `49edc5f0d1fc5bf098ae93d9e908af72ab53209d` (sole parent `b2a4ce7e7ce5dd136f187c788b5005cb655bbe0d`, `delivery.json` SHA-256 `eb6aca08e625bace4c8b03cca9a2a06e66d7ec62a6b2f4687b1cbfd24b556d71`).
  - Immediately enabled immutable releases (`enabled: true`), deleted legacy `NUGET_USER` variable, `production` environment, latest legacy `codeql.yml` analysis `2290379858` (`0` open alerts), and retired legacy NuGet policy `17941` (`folders-production`, reload-verified absent while `30307` remains Active).
  - Fixed `Hexalith.Platform` `verify_component.py:76` (`--user os.getuid():0`, `4327b5d6c4a046529d0c9b80a183c73c456c06fa`) for non-1000 GitHub runner UIDs, advanced Folders' Platform pin (`723f8023100835dcd74e53dc02761f29a0f14baa`), verified standalone `python3 references/Hexalith.Builds/check.py` (exit `0`, 0 failures, 0 skips) on both `49edc5f0d1fc5bf098ae93d9e908af72ab53209d` and `723f8023100835dcd74e53dc02761f29a0f14baa`, and observed two consecutive green hosted CI runs (`46739318359` on `v6.12.1` and `46743025046` on `v6.12.4` `153124f7195a86f62201298e953f86a505803bd1`).
  - Paired central `nightly.yml` `46744385431` (`qualify-bump=false`, controller `beabddb80d50f04da06a230337ed403d825ee9a2`) and `scan.yml` `46744392190` succeeded for `Hexalith.Folders`: Release `46753997877` passed `Release CodeQL (csharp)` and `nightly` hook, and published immutable `v2.4.0` (`immutable: true`) with all 5 NuGet packages (`Hexalith.Folders`, `.Contracts`, `.Client`, `.Testing`, `.Aspire`) live at `2.4.0` on `nuget.org`; `python3 -I tools/nightly_acceptance.py --run 46744385431 --module Hexalith.Folders` exited `0` with `verdict: "pass"`, `reviewedGaps: {accepted: 26, unused: 0}`, and `0` duplicate findings. Remaining blockers: none.

## Local handoff status, 2026-11-16

The local product candidate and proposed six-project hook ownership are recorded
in `evidence/17/implementation.md` and `evidence/17/final-candidate.json`. The
registration/render are review artifacts under `evidence/17/registration-candidate/`;
production setup, rendered delivery, and the superproject gitlink are unchanged.
No remote Git, provisioning, adoption, credential retirement, or manual release
dispatch was performed.

The full audited Release build, fresh .NET11-only generators, product source
quality checks, complete Contracts suite, browser suite, capacity operations, and
real Forgejo smoke have saved source-bound outcomes. The final Client fixture
alignment is checked separately. Retained explicit security controls and the
frozen FR58 proof fail on genuine prerequisites; incomplete suites remain red
under the strict runner. Eight unchanged historical `auditSources` declarations
and the current PowerShell discovery limitation block policy proof.

All acceptance criteria remain in progress. Passing local component checks does
not establish protected publication, authenticated adoption, green delivered CI,
or the next genuine scheduled release outcome.

## Publication instruction, 2026-11-16

The human requested `push all changes` after the blocked handoff. The existing
work is published on `story/17-migrate-folders` branches, preserving the failed
verification status and all adoption prerequisites. The Folders branch is
verified at `d27487f405cb52dabdc6ce8dc16af543b2ddd625`; its tree is the exact
previously qualified local candidate. This CiCd commit records that remotely
available gitlink and the handoff. It adds no production setup or rendered
Folders registration and does not establish story acceptance. See
[publication details](../../../../specs/spec-cicd/evidence/17/publication.md).
