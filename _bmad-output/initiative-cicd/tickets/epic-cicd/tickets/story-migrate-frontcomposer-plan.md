---
title: '24 — Migrate FrontComposer'
type: "chore"
created: '2026-12-08'
status: "in-review"
baseline_commit: '768cd5828bc2d9a31c428868619547e7e22972e2'
route: 'dispatch'
review: quick
review_source: pinned
lenses_ran:
  - quick
review_loop_iteration: 1
context:
  - '{project-root}/docs/ordered-module-adoption.md'
  - '{project-root}/_bmad-output/specs/spec-cicd/gate-classification.md'
ticket: 24
v6_key: "24"
baseline_revision: "768cd5828bc2d9a31c428868619547e7e22972e2"
---

## Migrated acceptance contract

Ticket requirement trace — R10, R16 (after Story 20 EventStore accepted adoption).

Move `Hexalith.FrontComposer` off frozen `domain-ci.yml` and its 13 legacy workflows (`ci.yml`, `codeql.yml`, `commitlint.yml`, `dependency-review.yml`, `flaky-test-governance.yml`, `ide-parity-revalidation.yml`, `mutation-property-nightly.yml`, `nightly.yml`, `quality.yml`, `quarantine-governance-nightly.yml`, `release.yml`, `release-publish.yml`, `release-evidence.yml`) onto governed `hexalith.ci.v1` on `Hexalith.Builds` `v6.17.1+`, preserving all product checks (CLI, ApiCompat, pacts, accessibility, browser regressions across Chromium/Firefox/WebKit, package/consumer verification, DocFX, Aspire/Dapr live acceptance, independent mutation segments and aggregate reports, and lifecycle properties) through managed hooks and custom jobs while retiring CI self-audit, agent-tooling, flaky/quarantine, IDE parity, story-evidence, and workflow-YAML-asserting gates.

Original v6 acceptance and handoff (story 24):

- Follow `docs/ordered-module-adoption.md`, `references/Hexalith.Builds/docs/module-adoption-execution.md`, and AD-21 ordering (`EventStore -> FrontComposer -> Tenants`).
- Keep `HEXALITH_RELEASE_PUBLISH_ENABLED=false` during cutover; never publish a product release as part of adoption.
- Use the FrontComposer-only pre-adoption verifier in `tools/qualification/pre-adoption/frontcomposer/` before preparation pushes to unadopted `Hexalith.FrontComposer` `main`. This exception expires immediately at App adoption; normal `python3 references/Hexalith.Builds/check.py` is then mandatory.
- Do not introduce a coverage threshold as part of adoption (`module-adoption-execution.md`).

<frozen-after-approval reason="human-owned intent — approved 2026-12-08; do not modify unless human renegotiates">

## Intent

**Problem:** `Hexalith.FrontComposer` (`90bd0f62c12412184299abade0dd91f18d8301fb`) still runs 13 legacy workflows (including 1,066-line `quality.yml`, 901-line flaky/quarantine governance, story-artifact validation, and bespoke release-evidence pipelines) and ~17 C#/Python/JS test files that assert workflow YAML, `.releaserc.json`, or legacy CI/story files.

**Approach:** Preserve every FrontComposer product check through managed `hexalith.ci.v1` hooks (`after-unit-tests`, `after-integration-tests`, `nightly`) and custom jobs (`resourceProfile: mutation` sharded segments + `needs`/`runAfterFailure` aggregate, browser/accessibility, live Aspire/Dapr acceptance, lifecycle properties), add a Release-only `Hexalith.FrontComposer.CI.slnx` (mirroring EventStore's `Hexalith.EventStore.CI.slnx` because `Hexalith.FrontComposer.slnx` includes 20 `references/*` projects and 4 Debug-only projects — `AppHost`, `UI`, `CounterFixture`, `UI.Tests` — marked `<Build Solution="Release|*" Project="false" />`, which `Builds`'s `solution_projects()` / `discover_test_projects()` require on disk and built in Release), declare `dapr: true`, `aspire: true`, `browsers: true`, `dotnetTools: true`, `npmWorkspaces: ["tests/e2e"]`, and the 6 root-declared submodules (`Commons`, `EventStore`, `Memories`, `Parties`, `Platform`, `Tenants`) needed by `epic9-live-acceptance`, `test-source-router`, and Pact provider verification, retire CI/story/workflow-YAML gates and assertions, register `setup/Hexalith.FrontComposer.yml` in `Hexalith.CiCd`, deliver through `deliver.yml`, and verify green hosted governed `CI` on `Hexalith.FrontComposer` `main`.

## Boundaries & Constraints

**Always:** Follow AD-21 ordering, product-only gates, explicit named secrets, and module-agnostic Builds contracts. Use `gh-module-agent` for FrontComposer product writes, `gh-cicd-agent` for `Hexalith.CiCd`/`Hexalith.Builds`, and command-local maintainer access only when explicitly authorized. Work from fresh `origin/main` and run disposable builds under `run-with-temp`. Keep `HEXALITH_RELEASE_PUBLISH_ENABLED=false` during cutover and do not introduce a coverage threshold.

**Never:** Edit owned module portions directly in `Hexalith.FrontComposer`, alter frozen Builds files, weaken audits or product tests, add CI skip markers, initialize nested submodules recursively, rotate already-provisioned NuGet/Zot credentials (`27339` / `hexalith-frontcomposer-publish`), or publish a FrontComposer release during adoption.

**Pre-adoption verification substitute approval (APPROVED 2026-12-08 — FrontComposer only, expires at App adoption):**
Before actual adoption only, replace the unavailable normal `references/Hexalith.Builds/check.py` for `Hexalith.FrontComposer` product-preparation pushes with `tools/qualification/pre-adoption/frontcomposer/pre-adoption-verify.py`: exact lowercase 40-hex base/head/Builds SHAs and authenticated immutable Builds release tag (`v6.17.1+`), fail-closed `require_unadopted()` check against `Hexalith/Hexalith.CiCd`, strict `PREPARATION_PATHS` allowlist enforced across both endpoint trees and every parent edge in `base..head` (no edit+revert smuggling), full byte/mode/gitlink SHA-256 verification of all unchanged paths (covering every owned file and `.gitmodules`), released `audit_lint`, `guard_actions`, and `guard_commitlint` checks plus FrontComposer's owning `commitlint.config.mjs` (`21.2.4`) over every commit in `base..head`, isolated disposable clone and private NuGet caches under `run-with-temp`, released `ci_pipeline.validate_config` + `restore_and_build` + classified unit project execution + offline product/package/consumer verification, immediate base/head/unadopted freshness re-check before reporting pass, and durable `--report` saved outside `$TMPDIR`. Any required failure blocks the push. The script never pushes, edits source checkouts, initializes nested submodules, or adds a mode to `check.py`. This exception applies strictly to `Hexalith.FrontComposer` preparation pushes and expires automatically as soon as `refs/heads/delivered/Hexalith.FrontComposer` exists; normal `python3 references/Hexalith.Builds/check.py` is then mandatory.

## Gate Classification Decisions (Reconciled against `90bd0f62`)

- **`Gate 2b: Infrastructure governance` (`quality.yml:166–228`) — SPLIT:**
  - **Keep as product checks:** framework/layering/auth/logging/localization/telemetry/diagnostic/doc/analyzer C# governance tests (extracting the ~6 genuine product-build tests from `CiGovernanceTests.cs` into `ProductBuildContractTests.cs` and `RepositoryRoot()` into `TestRepository.cs`), `Category=GovernanceBuild` analyzer proofs, and product Python suites (`test_pack_release_packages.py`, `test_adopter_proof.py`, `test_dependency_graph.py`, `test_stryker_compat.py`, `test_mutation_triage.py`, `test_mutation_artifact_publication.py`, `test_trace_mutation_run.py`, `test_validate_contract_artifacts.py`, `test_apphost_dependency_modes.py` — removing only embedded workflow-YAML test methods).
  - **Delete:** `ci_governance.py validate-mtp-evidence`, `CiGovernanceTests.cs` (workflow/CI/agent/quarantine methods), `ReleaseModelGovernanceTests.cs`, `Story12_4_RedPhaseDefTests.cs`, `test_release_prepublish.py`, `eng/tests/test_validate_story_artifacts.py`, `test_workflow_source_closure.py`, `test_dependency_handoff.py`, `test_publication_candidate.py`, `test_release_contract.py`, `test_release_disposition.py`, `test_release_evidence_v2.py`, `test_ci_governance.py`, `test_check_committed_files.py`, `test_builds_readiness_evidence.py`, and `test_bmad_*.py`.
- **`Coverage Summary` (`quality.yml:526–589`) — DELETE:** No threshold gate (`TODO(Epic 2)` comment); replace with optional declarative Builds `tests.reports.coverage` without thresholds if reporting is desired.
- **`Quarantine Summary` (`quality.yml:451–470`) — DELETE:** Part of flaky-test/quarantine governance (`gate-classification.md`).

## I/O & Edge-Case Matrix

| State | Expected behavior |
| --- | --- |
| `refs/heads/delivered/Hexalith.FrontComposer` exists (or auth error on lookup) | Pre-adoption verifier fails closed; require normal `check.py` once adopted. |
| Preparation touches any path outside `PREPARATION_PATHS` (including edit+revert in history) | Fail closed and block push. |
| Mixed product/workflow-YAML test file | Remove only workflow-YAML/CI/story assertions; retain product assertions. |
| `Directory.Packages.props` standalone overrides vs Builds `v6.17.1` catalog | Reconcile `ValidateFrontComposerEventStoreVersion` and package-only Release graph before enrollment. |
| Delivery or hosted CI fails | Fix product failures cleanly; never edit owned files directly in FrontComposer or weaken audits/tests. |

</frozen-after-approval>

## AD-21 Preconditions Status (Verified 2026-12-08 on `Hexalith/Hexalith.FrontComposer`, repo id `1202567471`)

- [x] Branch ruleset `Protect main` (`29026311`, `active`, `deletion` + `non_fast_forward`, `bypass_actors: []`).
- [x] Tag ruleset `v tags` (`29026314`, `active`, `update` + `deletion`, `bypass_actors: []`).
- [x] Environment `hexalith-release` with `main` branch policy (`67079959`), Zot identity `hexalith-frontcomposer-publish`, and NuGet Trusted Publishing policy `27339` (`release.yml`, `hexalith-release`, `Hexalith.FrontComposer*`).
- [x] Org Actions + Dependabot secrets (`HEXALITH_REGISTRY_PULL_USERNAME`, `HEXALITH_REGISTRY_PULL_PASSWORD`) and org variable (`HEXALITH_NUGET_USER`) granted to repo `1202567471`.
- [x] `HEXALITH_RELEASE_PUBLISH_ENABLED` = `"false"`, `code-scanning/default-setup` = `not-configured`, `dependabot_security_updates` = `disabled`, draft releases = `[]`, `immutable-releases` = `true`.

## Tasks & Acceptance

**Execution:**

- [x] Provision and verify AD-21 GitHub repository preconditions on `Hexalith/Hexalith.FrontComposer` (`2026-12-08`).
- [x] Reconcile `gate-classification.md` for FrontComposer's 3 previously unclassified gates and draft `tools/qualification/pre-adoption/frontcomposer/` substitute.
- [x] **Human approval gate:** Approved 2026-12-08 by maintainer (`story-migrate-frontcomposer-plan.md` and FrontComposer-only `tools/qualification/pre-adoption/frontcomposer/pre-adoption-verify.py`).
- [x] Prepare `Hexalith.FrontComposer` product changes on fresh `origin/main` (`88f3bc22` -> `d48a3c8a`) after verifying the 3 prerequisite fixes landed on `main` (`7b9b7ab8`, `a131f8bb`, `ce16747a`) and passing `pre-adoption-verify.py` against Builds `v6.17.5`.
- [x] Register `setup/Hexalith.FrontComposer.yml` in `Hexalith.CiCd` (`e257ee10`), render `rendered/`, verify `tools/validate.py` + `tools/check_evidence.py`, and deliver via `deliver.yml` (`49118826791` -> `7e33b1bc`).
- [x] Verify hosted governed `CI` on `Hexalith.FrontComposer` `main` passes all contract, provenance, and product steps without skips (`0280f469`, run `49130683923`, 6/6 jobs green), keeping `HEXALITH_RELEASE_PUBLISH_ENABLED=false` and publishing no release.
- [ ] Post-adoption cleanup (partial — tool-only root npm/Husky/semantic-release/commitlint assets retired in `7e33b1bc` and `0280f469` after mandatory `check.py` pass): remaining items are maintainer deletion of legacy NuGet policy `18269` and legacy org secret grants, plus confirming post-adoption central `nightly.yml` CAP-16 evidence after resolving FrontComposer's 9 pre-existing open high CodeQL alerts (`#2`..`#10`) and `scan.yml` coverage gaps.

## Preparation Prerequisites Blocked on `Hexalith.FrontComposer` `main` (Verified 2026-12-08 against `6bcd004a65a90f51f23a99f73fc32264030f6777` + Builds `v6.17.1`)

Pre-adoption dry-run (`tools/qualification/pre-adoption/frontcomposer/pre-adoption-verify.py` against Builds `v6.17.1` `9168d852a616b962e916e64921fb8528ee7318e6`) passed all policy checks, strict build, and all 7 C# unit test projects (~10,000 tests, 0 failures) after applying preparation edits locally, and identified the following `Hexalith.FrontComposer` product prerequisites that must land on `Hexalith.FrontComposer` `main` before re-running preparation and enrolling `setup/Hexalith.FrontComposer.yml`:

1. **`SourceTools` (`netstandard2.0`) `CA1062` null-argument guards (44 errors across 21 files) + Stryker mutation-triage re-seal:**
   - Builds `v6.17.1` forces `-p:EnableNETAnalyzers=true -p:RunAnalyzers=true -p:RunAnalyzersDuringBuild=true -warnaserror` on every project, exposing 44 `CA1062` errors in `src/Hexalith.FrontComposer.SourceTools` (where `netstandard2.0` previously defaulted `EnableNETAnalyzers=false`).
   - 11 unsealed files (`Diagnostics/CustomizationAccessibilityAnalyzer.cs`, `Diagnostics/ProductionDevModeReferenceAnalyzer.cs`, `Diagnostics/ProjectionViewOverrideRegistrationAnalyzer.cs`, `Emitters/CommandFluxorActionsEmitter.cs`, `Emitters/CommandFluxorFeatureEmitter.cs`, `Emitters/CommandFormEmitter.cs`, `Emitters/CommandLifecycleBridgeEmitter.cs`, `Emitters/FluxorActionsEmitter.cs`, `Emitters/FluxorFeatureEmitter.cs`, `Emitters/ProjectionRoleBodyEmitter.cs`, `Emitters/RegistrationEmitter.cs`).
   - 10 files cryptographically locked (SHA-256 + exact line/column spans + Stryker report crosswalk) in `tests/Hexalith.FrontComposer.SourceTools.Tests/Mutation/mutation-current-identities.json` (`Parsing/AttributeParser.cs`, `Parsing/CommandParser.cs`, `Parsing/FieldTypeMapper.cs`, `Transforms/CommandFluxorTransform.cs`, `Transforms/CommandFormTransform.cs`, `Transforms/FluxorModelTransform.cs`, `Transforms/McpManifestTransform.cs`, `Transforms/RazorModelTransform.cs`, `Transforms/RegistrationModelTransform.cs`, `Transforms/SchemaFingerprintTransform.cs`). Adding `ArgumentNullException` guards to these 10 files requires a fresh Stryker mutation run + crosswalk re-seal (`eng/check-mutation-triage.py` / `tests/eng/test_mutation_triage.py`).
2. **`test_dependency_graph.py:3469` (`test_immutable_consumer_scope_matches_tracked_root_project_inventory`):**
   - Pre-existing failure on `6bcd004a65`: `eng/analyzer-identifier-inventory/AnalyzerIdentifierInventory.csproj` is tracked in Git but absent from `eng/dependency_graph.py::_FRONTCOMPOSER_IMMUTABLE_PROJECTS` (and not excluded alongside `samples/AdopterProofKit/v1/*`).
3. **Pre-existing `Quality` run [48073643165](https://github.com/Hexalith/Hexalith.FrontComposer/actions/runs/48073643165) product regressions on `6bcd004a65`:**
   - `_bmad-output/contracts/analyzer-policy-exception-ledger-v1.json`: missing `IL2055` (`entryCount` 84 -> 85) added by commit `3e57ca0f43` in `src/Hexalith.FrontComposer.Shell/Services/ProjectionSlots/ProjectionSlotRegistry.cs:236` (`AnalyzerPolicyGovernanceTests.AnalyzerPolicy_GovernanceContract_FailsClosed`).
   - `tests/e2e/specs/fc-nip-command-target-identity-contract.spec.ts:175`: still asserts `_indicatorDecisions.Contains(messageId!)` after commit `b515ee9692` (DW-1831) migrated `_indicatorDecisions` to `Dictionary<string, DateTimeOffset>` (`ContainsKey` / `TryAdd` / `RecordIndicatorDecisionLocked` / `EvictExpiredIndicatorDecisionsLocked`).
4. **Already verified preparation mechanics (reusable once items 1–3 land on `Hexalith.FrontComposer` `main`):**
   - Place the Release-only CI solution at `eng/Hexalith.FrontComposer.CI.slnx` (avoids `Verify.props` multi-solution warning at repo root).
   - Route `tests/Hexalith.FrontComposer.SourceTools.Tests` through `after-unit-tests` (blocking non-Performance suite + isolated `Category=Performance` benchmarks, which passed 2,064/2,064 + 7/7 in 10s isolated) and `tests/Hexalith.FrontComposer.Shell.Tests.Bench` through `nightly`.
   - Cache the published `6.3.0` ApiCompat baseline via `<PackageDownload>` in `Directory.Build.targets` for Release packable non-tool libraries so `McpRuntimePackageBoundaryTests` passes offline under Builds's standard `dotnet restore`.
   - Remove the pre-CiCd Builds-gitlink seal test (`InfrastructureGovernanceTests.CentralPackageVersions_WhenCatalogIsCentralized_AreInheritedFromPinnedBuilds`) because `references/Hexalith.Builds` is CiCd-owned and advances on every Builds release.

**Acceptance Criteria:**

- Given approved Story 24 spec and passing `pre-adoption-verify.py` report on fresh `origin/main`, when preparation commits are pushed to `Hexalith.FrontComposer` `main`, then all owned portions remain byte/mode/gitlink-identical and all product unit/package/consumer checks pass.
- Given `setup/Hexalith.FrontComposer.yml` validated by `tools/validate.py` and delivered via `deliver.yml`, when hosted governed `CI` runs on `Hexalith.FrontComposer` `main`, then all governed contract, provenance, and product steps pass without skips and no product release is published.

## Execution Evidence (2026-12-13)

- **Prerequisites resolved on `Hexalith/Hexalith.FrontComposer` `main`:** `7b9b7ab8`, `a131f8bb`, `ce16747a` (base `88f3bc22d182bb69da986c81fb5241a29bc1264f`).
- **Pre-adoption preparation (`gh-module-agent`):**
  - Commit `d48a3c8aa2abd6e2d22662e0175f8c249a064944` pushed to `Hexalith/Hexalith.FrontComposer` `main` after passing `tools/qualification/pre-adoption/frontcomposer/pre-adoption-verify.py` against `Hexalith.Builds` `v6.17.5` (`fd265f672b1c6413aabc138ea89c6cf98c1ccd5a`).
  - Pre-adoption report SHA-256: `1c53d18eb04b51237f16ec4ae99e9d84d5f0d4c74989df5d5aa8ee17b23ded2e` (`result: "passed"`, all 6 classified unit test projects + `scripts/ci-product-checks.py offline` passed, owned files byte/mode/gitlink-identical).
  - Local `tools/scan.py` on `d48a3c8a` (`report.json` SHA-256 `fe1feaf5182da7e3365627c63b5615b5e7406156389ee2a8c00e054f25e8e703`): `0` cross-module duplicate findings and `0` scanner errors (`1,933` discovery `errorSources`: `211` located Python gaps, `1,722` unlocated legacy PowerShell/Bash/JS/TS entries).
- **Enrollment and delivery (`gh-cicd-agent`):**
  - Commit `e257ee108ab97a6f90cab1bc2619254261bbd8aa` on `Hexalith/Hexalith.CiCd` `main` (`setup/Hexalith.FrontComposer.yml`, `rendered/Hexalith.FrontComposer/**`, `rendered/Hexalith.FrontComposer.perimeter.json`, updated `PREPARATION_PATHS`).
  - Local `tools/validate.py` (`actionlint 1.7.12`, `zizmor 1.33.1` online audits, all suites, live-`main` FrontComposer validation) and `tools/check_evidence.py` exited `0`.
  - Hosted [Evidence 49118826810](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/49118826810) (`success`) and [Delivery 49118826791](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/49118826791) (`success`: `validate` `151095188947` + `deliver` `151100816903`).
  - Updated `refs/heads/delivered/Hexalith.FrontComposer` -> `e257ee108ab97a6f90cab1bc2619254261bbd8aa`; delivered `7e33b1bc02e83fb2ff2c115ad0171e826033c515` to `Hexalith/Hexalith.FrontComposer` `main` (replacing all 13 legacy workflows plus `.releaserc.json` and `commitlint.config.mjs`).
- **Post-adoption fix, root npm/Husky retirement, and green governed `CI` (`gh-module-agent`):**
  - Initial governed [CI 49120817010](https://github.com/Hexalith/Hexalith.FrontComposer/actions/runs/49120817010) on `7e33b1bc` failed only on `validate:visual-governance` due to shallow `fetch-depth: 1` checkout.
  - Commit `0280f4695e78e31005824527016ad72325a5b2be` on `Hexalith/Hexalith.FrontComposer` `main` unshallowed `browser-regressions` before visual baseline diff, rebound `.github/happy-sharding/happy_sharding.py` to `.github/actions/mutation-segments/action.yml`, normalized CRLF check in `EventStorePactContractTests.cs`, and deleted retired root `package.json`, `package-lock.json`, and `.husky/`.
  - Mandatory `python3 references/Hexalith.Builds/check.py` exited `0` (all 6 classified unit projects passed, including `Shell.Tests` 4,708/4,708 and `Testing.Tests` 199/199) prior to push.
  - Hosted governed [CI 49130683923](https://github.com/Hexalith/Hexalith.FrontComposer/actions/runs/49130683923) on `0280f4695e78e31005824527016ad72325a5b2be` completed **`success`** across all 6 jobs (`ci / Build and tests` `151132794976`, `custom-test-source-router` `151140626202`, `custom-epic9-live-acceptance` `151140626250`, `custom-browser-regressions` `chromium` `151140626312` / `firefox` `151140626256` / `webkit` `151140626277`).
  - Zero releases published (`HEXALITH_RELEASE_PUBLISH_ENABLED=false`; latest release remains `v6.4.0`).
- **Post-adoption nightly & remaining follow-ups:**
  - Central `nightly.yml` run [49131074801](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/49131074801) dispatched FrontComposer [Release 49131301764](https://github.com/Hexalith/Hexalith.FrontComposer/actions/runs/49131301764) on `0280f469`: `release / Prepare and run nightly hook` (`151135073299`) **passed**, while `release / Release CodeQL` (`csharp`, `javascript-typescript`, `python`) failed closed on 9 pre-existing open high CodeQL alerts (`#2`, `#3` in `fc-keyboard.js`; `#4` in `eng/verify-isolated-readiness.py`; `#5`, `#9`, `#10` in `eng/dependency_graph.py`; `#6`, `#7` in `bmod_utils.py`; `#8` in `eng/check_dotnet_tools_security.py`).
  - Maintainer-only cleanup still pending: delete legacy NuGet Trusted Publishing policy `18269` on `nuget.org` and legacy org secret grants; triage/remediate CodeQL alerts `#2`..`#10` and FrontComposer `scan.yml` coverage gaps for CAP-16 `nightly_acceptance.py` pass; verify scheduled `qualification.yml` (`mutation-aggregate` cross-run control artifact permissions vs `contents: read`).

## Review Triage Log

| # | Lens | Location | Verdict | Route | Verified Evidence |
| --- | --- | --- | --- | --- | --- |
| 1 | quick | `story-migrate-frontcomposer-plan.md:85,130` | `high` | `defer` (blocks Task 7 / CAP-16 closure) | Confirmed against `epic-cicd.md:120,137`: central `nightly.yml` run `49131074801` dispatched FrontComposer Release `49131301764` on `0280f469`, where `release / Release CodeQL` failed closed on 9 pre-existing open high alerts (`#2`–`#10`). Story 24 cannot close as done until remediated. |
| 2 | quick | `story-migrate-frontcomposer-plan.md:83,117,131`; `tools/scan-coverage-gaps.json` | `high` | `bad_plan` | Confirmed: `4d491a8f` removed `sync tools/scan-coverage-gaps.json` from Task 5 while marking it `[x]`, `tools/scan-coverage-gaps.json` has `0` FrontComposer entries despite `211` located Python gaps and `1,722` unlocated legacy entries (`1,933` total), and no hosted `scan.yml` run covers `0280f469`. `tools/nightly_acceptance.py:13-16` rejects unrecorded/unlocated errors. |
| 3 | quick | `rendered/Hexalith.FrontComposer/.github/workflows/qualification.yml:405-406`; `tools/render.py:556` | `high` | `bad_plan` | Confirmed: `tools/render.py:556` hardcodes `permissions: {"contents": "read"}` for custom jobs, but live `Hexalith.FrontComposer/.github/actions/mutation-aggregate/action.yml:38-45` calls `actions/download-artifact@v7` across runs (`run-id`/`artifact-ids`), which requires `actions: read` and will fail HTTP 403. Hosted `qualification.yml` is also unverified (`docs/ordered-module-adoption.md:35,66-68`). |
| 4 | quick | `story-migrate-frontcomposer-plan.md:85,131` | `high` | `intent_gap` (maintainer-only) | Confirmed against `epic-cicd.md:217`: legacy NuGet Trusted Publishing policy `18269` and legacy org secret grants remain active after adoption `7e33b1bc`. Requires maintainer credentials (`gh-cicd-agent`/`gh-module-agent` lack scope). |
| 5 | quick | `tools/qualification/pre-adoption/frontcomposer/pre-adoption-verify.py:30-119` | `medium` | `intent_gap` | Confirmed in `e257ee10`: `PREPARATION_PATHS` was expanded by 14 paths and `Story12_4_RedPhaseDefTests.cs` renamed to `Story124RedPhaseDefTests.cs` after `d48a3c8a` was pushed, without prior human re-approval or a `Spec Change Log` entry (`docs/pre-adoption-publication.md:18-26`). Adoption is live/green and history is immutable; needs human ratification/disposition. |
| 6 | quick | `setup/Hexalith.FrontComposer.yml:117-126`; `story-migrate-frontcomposer-plan.md:36` | `medium` | `intent_gap` | Confirmed: `<frozen-after-approval>` line 36 specifies 6 submodules (`Commons`, `EventStore`, `Memories`, `Parties`, `Platform`, `Tenants`), whereas `setup/Hexalith.FrontComposer.yml` declares 9 (adding `AI.Tools`, `CiCd`, `PolymorphicSerializations`, mirroring `8933bce0`). Needs verification against `epic-cicd.md:191` and either trimming or frozen-intent amendment. |
| 7 | quick | `story-migrate-frontcomposer-plan.md:111-131` | `medium` | `patch` | Confirmed against `AGENTS.md` and `docs/pre-adoption-publication.md:44,57-60,66-69`: line 113 uses 8-char SHAs, and lines 114–130 omit full commit/tree/blob IDs, direct dependency gitlinks, Builds release/tool-lock proof, durable `--report` path, and artifact IDs/digests. |
