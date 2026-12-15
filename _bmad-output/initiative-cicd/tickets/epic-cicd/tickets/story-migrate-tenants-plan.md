---
title: '23: Migrate Tenants'
type: chore
ticket: 23
v6_key: "23"
created: '2026-12-14'
status: in-review
baseline_commit: '9c75035a3943fb7382c3c16a718e7a75047303da'
baseline_revision: '9c75035a3943fb7382c3c16a718e7a75047303da'
route: full
route_source: auto
risk: high
review: quick
review_source: pinned
lenses_ran:
  - quick
review_loop_iteration: 1
context:
  - 'AGENTS.md'
  - 'docs/ordered-module-adoption.md'
  - 'docs/pre-adoption-publication.md'
  - '_bmad-output/specs/spec-cicd/gate-classification.md'
  - '_bmad-output/specs/spec-cicd/evidence/23/ad21-verification.json'
  - '_bmad-output/specs/spec-cicd/evidence/23/tenants-snapshot-implementation-handoff.md'
---

## Migrated acceptance contract

Ticket requirement trace — R10, R16. This is the v7 mapping of the original scope, not new verification evidence.

Move Tenants onto the shared pipelines, deleting story-guards and its 12 YAML-asserting tests (R10, R16). Its Python tooling under tests/ is classified with the gate rule.

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Tenants still runs bespoke pipelines, story guards and workflow assertions alongside substantial product qualification.

**Approach:** Follow AD-21: prepare the product, register/render in CiCd, and let App delivery adopt Tenants. Preserve product coverage; require green adopted CI and the next central nightly outcome.

## Boundaries & Constraints

**Always:** Preserve SDK 11.0.100, product assertions, coverage thresholds, scheduled performance checks and foreign content. Use module-agent for Tenants product writes, CiCd-agent for CiCd/Builds and command-local maintainer for administration. Meet AD-21 before product preparation. Share one Release package-mode solution build and environment; retain necessary project-specific product variants.

**Never:** Edit owned Tenants content directly, initialize nested submodules, weaken security/tests, copy generic setup into module hooks, fabricate delivered state, or revoke legacy publication before adoption. Require the standard local checker for module pushes unless the human explicitly approves a limited bootstrap exception.

**Human decisions, 2026-11-16:**

- Before adoption only, approve Tenants-specific verification for every exact product revision: released package-mode build/unit routines, applicable product checks, audit/action policy, pinned commitlint and preservation of owned bytes/modes/gitlinks. This does not certify an absent delivered baseline. The exception ends immediately at adoption; subsequent product pushes require the standard checker.
- Retain the named, gitlink-pinned upstream executables, Platform identity helpers, nonpackable Builds.Tooling and indispensable composition dependencies documented in the investigation. Ordinary Tenants library dependencies use published packages. Keep package-consumer checks and preserve live product assertions. Package/container topology redesign is separate work.

**Human decision, 2026-11-17:** Implement and release the additive upstream EventStore snapshot prerequisite described in the reviewed proposal. Preserve the named executable/topology and all existing command, discovery and replay paths; add supported actor deployment enrollment, then complete genuine bounded Tenants serializer/state parity and both-host integration. Refresh the accepted source graph through the owning CiCd delivery process and rerun unchanged acceptance requirements. This expands product work into EventStore; it does not authorize a module-owned replacement host, weaker snapshot admission/tests or early legacy revocation.

**MVP target clarification, 2026-11-17:** Azure is outside MVP. The target is on-premises Kubernetes at 192.168.1.30. Azure live qualification and its private worker/environment/authority/custody provisioning are deferred and do not block MVP adoption or the required prerequisite release. Preserve existing offline Azure product/security checks and cloud safety contracts; claim no Azure execution or qualification. All applicable on-premises product, scanner, release, native, delivery and acceptance requirements remain. See the explicit human [target decision](../../../../specs/spec-cicd/evidence/23/mvp-onprem-target-decision.json).

## I/O & Edge-Case Matrix

| State | Behavior |
| --- | --- |
| Preconditions or released prerequisites unavailable | Block adoption; distinguish absence from access refusal |
| Backend receipt retained, malformed or mismatched | Refuse private material provisioning |
| Product failure | Fix product while preserving assertions |
| No releasable change | Accept authenticated CAP-13/CAP-16 “nothing to release” from a central nightly run started after adoption (scheduled or authorized dispatch with `qualify-bump` false) |

</frozen-after-approval>

## Code Map

- **Baseline revisions (2026-12-14, review loop 1):** CiCd `9c75035a3943fb7382c3c16a718e7a75047303da`; Tenants `5436c44ce79f65ca20eef29b08fef2d90b3cbf7c`; Builds `v6.18.1` (`acefd8f54695ad722e0a339881a90906c9dc173d`); EventStore `v6.0.0` (`c1faa0bf14cf189b24453d50611c8613e58be545`).
- **Completed prerequisites (retired):** Builds `v6.18.1` ships Dapr receipts, `ciTimeoutMinutes`, native `tests.reports.coverage` (`lineComparison: greater-than`), `prerequisites.tlsTrust`, and hosted matrix jobs; EventStore `v6.0.0` ships `EventStoreAggregate<TState>.FoldedSnapshotCapture` and `EventStore:Snapshots:ActorQualifications`; FrontComposer (`1.24`) passed adoption and nightly (`49292179855`); legacy Zot key `099585e7-fd9e-4aac-9042-56426c1add7b` was retired to `hexalith-legacy-publish` in Story 13.
- **Worktree & root isolation:** Leave root `main` and unrelated files untouched. Create all temporary working copies inside `run-with-temp` (`$TMPDIR`) and commit onto local branches (`story-23-phase-a` in CiCd from `9c75035a...` and `story-23-phase-a` in `references/Hexalith.Tenants` from `5436c44c...`) — do NOT create sibling worktrees under `/home/administrator/projects/hexalith/` because external cleanup prunes them. Do NOT push or touch `origin/*` in Phase A.
- **Tenants product & folded-snapshot enrollment (`references/Hexalith.Tenants`):**
  - **Canonical `AggregateType` contract (CRITICAL):** `AdminOperationalIndexMetadata.CreateDomainMetadata` (`references/Hexalith.EventStore/src/Hexalith.EventStore.DomainService/AdminOperationalIndexMetadata.cs:300`) emits `typeof(TenantAggregate).FullName` (`"Hexalith.Tenants.Server.Aggregates.TenantAggregate"`), which `DaprCommandAggregateTypeResolver` returns on the upstream EventStore actor host; `AggregateActor.cs:1495-1496,2773` matches `FoldedSnapshotQualificationRegistry.Find(domain, aggregateType)` with `StringComparison.Ordinal`. Therefore `TenantFoldedSnapshotQualification.AggregateType` MUST be `typeof(TenantAggregate).FullName!` (`"Hexalith.Tenants.Server.Aggregates.TenantAggregate"`), NOT `nameof(TenantAggregate)`.
  - **Cohosted `TenantsDaprTestFixture` contract (CRITICAL):** `FoldedSnapshotQualificationRegistry` (`FoldedSnapshotQualificationRegistry.cs:13-17`) throws `ArgumentException("SnapshotCaptureUnsupported: duplicate qualification.")` if both `ActorQualifications` (`typeof(object)`) and `AddEventStoreFoldedSnapshotQualification<TenantState>` (`typeof(TenantState)`) are registered on the same `IServiceCollection`. In cohosted `TenantsDaprTestFixture.cs`, register ONLY `AddTenantFoldedSnapshotDomainQualification()` (which serves BOTH `AggregateActor.Find` and `DomainServiceRequestRouter.FindByProfile` on the shared container) PLUS an explicit `ICommandAggregateTypeResolver` mapping `TenantFoldedSnapshotQualification.Domain` (`"tenants"`) to `TenantFoldedSnapshotQualification.AggregateType` (`"Hexalith.Tenants.Server.Aggregates.TenantAggregate"`). Do NOT duplicate `ActorQualifications` in `TenantsDaprTestFixture.cs`. Keep `EventStore:Snapshots:ActorQualifications` on the separate EventStore process in `src/Hexalith.Tenants.AppHost/Program.cs` (preserving foreign entries).
  - `src/Hexalith.Tenants.Server/Aggregates/{TenantFoldedSnapshotQualification,TenantAggregate,TenantState}.cs` & `src/Hexalith.Tenants/Configuration/TenantFoldedSnapshotServiceCollectionExtensions.cs`: single immutable declaration, 18 finite bounds, pre-allocation detached copier `CopyState`, `TenantState.CreateDetachedCopy`, `TenantAggregate.FoldedSnapshotCapture` override + `IsMalformedMember` extraction (prevents Cobertura line-317 branch denominator collision), and complete 24-event `AddEventStoreBoundedV1DomainSerialization` (`JsonSerializerOptions.Default`).
  - `references/Hexalith.EventStore` gitlink: align from `c28462a7a38e78817d65845c728679bf6b8d7b10` to `c1faa0bf14cf189b24453d50611c8613e58be545` (`v6.0.0`).
  - **Legacy workflow continuity before adoption (CRITICAL):** Keep root `package.json`, `package-lock.json`, `scripts/validate-story-gitlinks.py`, `scripts/validate-changed-story-gitlinks.py`, `tests/scripts/test_validate_changed_story_gitlinks.py`, and legacy release/recovery scripts intact in Phase A so active legacy `commitlint.yml`, `story-guards.yml`, and `release.yml` remain green until delivery removes them; delete ALL of them in the Phase B post-adoption governed cleanup push (verified with mandatory `check.py`).
  - **4-file 100% isolation/auth branch coverage gate (CRITICAL):** Builds `v6.18.1` `ci_reports.py` rejects 0-branch `ChangeUserRoleValidator.cs` in `branchTargets`. Declare Builds' native `tests.reports.coverage` (`>80%` lines on 4 scopes, `100%` branches on the 3 branch-bearing files `TenantAggregate.cs`, `GlobalAdministratorsAggregate.cs`, `TenantAuditOwnership.cs`) AND keep `python3 scripts/validate-coverage.py --coverage-root TestResults/shared-ci` with ALL 4 `--isolation-auth-target` files (including `ChangeUserRoleValidator.cs`) in `.github/actions/after-integration-tests/action.yml` so zero coverage protection is weakened.
  - `.github/actions/{after-integration-tests,authenticated-routes}/action.yml`, `scripts/run-product-integration.py`, `scripts/run-dapr-retry-qualification.py`: keep ordinary DB0 tier + 4-file `validate-coverage.py` + Dapr retry/mutation in `after-integration-tests`; run the 5 isolated cold profiles (`rest`, `persisted`, `anonymous-ui`, `authenticated-ui`, `catalog-owner`) in hosted `jobs.authenticated-routes` matrix workers.
- **CiCd registration, verification & evidence (`/home/administrator/projects/hexalith/cicd`):**
  - `tools/qualification/pre-adoption/tenants/{pre-adoption-verify.py,test_pre_adoption_verify.py,fixtures/planned-configuration.json}`: fail-closed verifier bound to Builds `v6.18.1` (`acefd8f54695ad722e0a339881a90906c9dc173d`), checking `scratch` (`$TMPDIR`), `RUNNER_TEMP` (if set), and `args.repo` for retained/symlinked `tenants-catalog-active.json`, rejecting `--report` inside `TMPDIR` BEFORE `mkdir`/`save()`, running released `audit_lint`/`guard_actions`/`guard_commitlint` + legacy commitlint + `ci_pipeline` (Release build, unit + integration tests, native coverage AND 4-file `validate-coverage.py` against `TestResults/shared-ci`), ALL 9 `tests/scripts/test_*.py` suites, `scripts/tests`, all 4 Node browser-unit tests, and `dotnet pack` (5 packages) + `validate-nuget-packages.py` + `verify-catalog-package-consumer.py` + `validate-consumer-package-references.py`.
  - `setup/Hexalith.Tenants.yml` & `rendered/Hexalith.Tenants*`: rendered against `builds-version` `v6.18.1`; include `submodules: [Platform, EventStore, FrontComposer, Memories]`. In Phase A, keep `references/Hexalith.Tenants` gitlink at `5436c44ce79f65ca20eef29b08fef2d90b3cbf7c` (live remote `main`); advance the parent gitlink ONLY in Phase B after pushing the verified Tenants commit to remote `main`.

## Tasks & Acceptance

**Execution (Phase A — Local Preparation & Verification; pause before any push/remote op):**
- [x] `references/Hexalith.Tenants` (local branch `story-23-phase-a` from `5436c44ce79f65ca20eef2d90b3cbf7c` via `$TMPDIR` worktree): align product submodule `references/Hexalith.EventStore` to `c1faa0bf14cf189b24453d50611c8613e58be545` (`v6.0.0`); leave owned files, root `package*.json`, and `validate-*story-gitlinks*` untouched until Phase B post-adoption cleanup.
- [x] Tenants `src/Hexalith.Tenants.Server/Aggregates/{TenantFoldedSnapshotQualification,TenantAggregate,TenantState}.cs`, `src/Hexalith.Tenants/`, `src/Hexalith.Tenants.AppHost/Program.cs`, `tests/Hexalith.Tenants.IntegrationTests/Fixtures/TenantsDaprTestFixture.cs`, `SnapshotPerformanceTests.cs`, `SnapshotPerformanceProgress.cs`, `docs/deployment-readiness.md`, and focused tests: implement folded-snapshot qualification using canonical `AggregateType = typeof(TenantAggregate).FullName!` (`"Hexalith.Tenants.Server.Aggregates.TenantAggregate"`), single-registration cohosted `TenantsDaprTestFixture` with `ICommandAggregateTypeResolver` (no duplicate `ActorQualifications`), separate-host `AppHost` `ActorQualifications`, and add a cohosted DI resolution test proving `FoldedSnapshotQualificationRegistry.Find("tenants", typeof(TenantAggregate).FullName!)` and `FindByProfile` both succeed without throwing `ArgumentException` and match `AdminOperationalIndexMetadata`.
- [x] Tenants `.github/actions/{after-integration-tests,authenticated-routes}/action.yml`, `scripts/run-product-integration.py`, `scripts/run-dapr-retry-qualification.py`, and `scripts/tests/test_product_integration.py`: retain 4-file `scripts/validate-coverage.py --coverage-root TestResults/shared-ci` (preserving `ChangeUserRoleValidator.cs`) alongside ordinary DB0 tier + Dapr retry/mutation in `after-integration-tests`, and support single-profile matrix workers via `HEXALITH_JOB_PARAMETERS` in `authenticated-routes`.
- [x] CiCd `tools/qualification/pre-adoption/tenants/{pre-adoption-verify.py,test_pre_adoption_verify.py,fixtures/planned-configuration.json}` (local branch `story-23-phase-a` from `9c75035a3943fb7382c3c16a718e7a75047303da` via `$TMPDIR` worktree): fix `verify_backend_receipt_absent` (check `$TMPDIR`, `$RUNNER_TEMP`, and `--repo` before workspace creation), reject `--report` inside `TMPDIR` before `mkdir`/`save()` (and assert `not inside.exists()` in `test_pre_adoption_verify.py`), run all 9 `tests/scripts/test_*.py` suites, 4-file `validate-coverage.py`, and `dotnet pack` + NuGet/catalog/consumer validators, then qualify the local Tenants candidate against Builds `v6.18.1` (`acefd8f54695ad722e0a339881a90906c9dc173d`) and retain compact receipt `_bmad-output/specs/spec-cicd/evidence/23/pre-adoption-verify-phase-a.json`.
- [x] CiCd `setup/Hexalith.Tenants.yml` & `rendered/Hexalith.Tenants*` (local branch `story-23-phase-a`, keeping `references/Hexalith.Tenants` gitlink at `5436c44ce79f65ca20eef29b08fef2d90b3cbf7c`): render with locked `tools/render.py` against `v6.18.1`, verify `tools/render.py --check`, `tools/check_global.py` (with read-only CiCd-agent token), and `tools/check_evidence.py`. Stop and present local verification results for human go-ahead before Phase B.

**Execution (Phase B — Remote Cutover, Post-Adoption Cleanup & Acceptance; gated on human approval after Phase A):**
- [ ] Maintainer AD-21 pass-1 re-verification (live readback): confirm rulesets `27407790`/`27407792`, `hexalith-release` env/Zot secrets, NuGet policy `27252`, 5 org pull grants, zero newly accumulated legacy CodeQL analyses/drafts/orphan tags, App restrictions (`cursor`/`codex`), and set `HEXALITH_RELEASE_PUBLISH_ENABLED=false` for cutover.
- [ ] Push verified Tenants preparation commit (`gh-module-agent`), then commit updated Tenants gitlink + `setup/Hexalith.Tenants.yml` + `rendered/` (+ any reviewed `scan-coverage-gaps.json`), run full `tools/validate.py`, push to CiCd `main`, and authenticate `deliver.yml` adoption.
- [ ] Verify green governed `CI` (including `custom-authenticated-routes` matrix) on Tenants `main`; in the post-adoption governed cleanup push (verified with mandatory `python3 references/Hexalith.Builds/check.py`), delete root `package.json` + `package-lock.json`, `scripts/validate-{changed-,}story-gitlinks.py`, `tests/scripts/test_validate_changed_story_gitlinks.py`, and legacy release/recovery scripts & wrappers; run dry `nightly.yml` (`qualify-bump=false`) to confirm zero blocking CodeQL alerts and verify `nightly` performance hook with folded snapshots.
- [ ] Maintainer AD-21 pass-2 cleanup: enable immutable releases on Tenants, delete legacy NuGet policies `18796` and `18797` (leaving only `27252`), remove Tenants from org `HEXALITH_ZOT_USERNAME`/`HEXALITH_ZOT_API_KEY`, strip `tenants`/`tenants-api` (`+ /**`) write grants from `hexalith-legacy-publish` (preserving other live consumers like Parties/EventStore until verified empty), flip `HEXALITH_RELEASE_PUBLISH_ENABLED=true`, run central `nightly.yml` (`qualify-bump=false`), and record passing `tools/nightly_acceptance.py` receipt under `_bmad-output/specs/spec-cicd/evidence/23/`.

**Acceptance Criteria:**
- R10: WHEN Tenants runs governed CI after adoption, the system shall pass all preserved product unit, integration, browser, 4-file coverage (`>80%` line / `100%` named branches including `ChangeUserRoleValidator.cs`), package-consumer, Dapr retry, and folded-snapshot tests with zero story-guards, workflow-YAML, or CI-self gates.
- R16: WHEN central `nightly.yml` runs on `main` after adoption (scheduled or authorized `workflow_dispatch` with `qualify-bump` false), the system shall pass `tools/nightly_acceptance.py` for `Hexalith.Tenants` (eligibility, passing CodeQL, verified immutable publication or valid nothing-to-release, qualifying scan row, and scoped-only credentials/immutable releases enabled).

## Implementation Notes

- 2026-12-14 plan refresh: Superseded the stale 2026-11-17 handoff notes (historical receipts remain under [evidence/23](../../../../specs/spec-cicd/evidence/23/SESSION-HANDOFF.md)). Phase A executes locally via `$TMPDIR` worktrees and pauses before Phase B remote pushes/delivery/cleanup.
- 2026-12-14 review loop 1: Re-baselined onto CiCd `9c75035a3943fb7382c3c16a718e7a75047303da` and Builds `v6.18.1` (`acefd8f54695ad722e0a339881a90906c9dc173d`) after Step 4 `quick` review uncovered 7 verified findings (6 `high` `bad_plan`, 1 `medium` `patch`). Local `story-23-phase-a` branches reset cleanly for re-derivation.
- 2026-12-14 Phase A complete & reviewed: Tenants local commit `7d5d5e9f04f2dd5f9323e654de2e94d5a0522d81` (from `5436c44ce79f65ca20eef29b08fef2d90b3cbf7c`) and CiCd local commit `93bb58b3abaf78ec01c496840ea47ce53b6f712c` (from `9c75035a3943fb7382c3c16a718e7a75047303da`) passed `test_pre_adoption_verify.py` (9/9), full `pre-adoption-verify.py` against Builds `v6.18.1` (`acefd8f54695ad722e0a339881a90906c9dc173d`), `render.py --check`, `check_evidence.py`, full `check_global.py` (online `actionlint`/`zizmor` + all 34 suites), and Step 4 Pass 2 `quick` review (0 findings). Paused before Phase B remote cutover pending human approval.

## Plan Change Log

- **2026-12-14 (Review Loop 1 — `bad_plan` loopback):**
  - **Triggering findings:** (1) Duplicate `FoldedSnapshotQualification` registration in cohosted `TenantsDaprTestFixture` throwing `ArgumentException` and silently disabling folded snapshots; (2) `AggregateType = nameof(TenantAggregate)` mismatching `AdminOperationalIndexMetadata`/`DaprCommandAggregateTypeResolver` (`typeof(TenantAggregate).FullName`) and cohosted fallback (`"tenants"`); (3) Dropping `ChangeUserRoleValidator.cs` from the 4-file 100% branch gate to work around Builds `ci_reports.py`; (4) Deleting root `package*.json` and `validate-changed-story-gitlinks.py` before adoption breaks active legacy `commitlint.yml`/`story-guards.yml`/`release.yml`; (5) `pre-adoption-verify.py` omitted 9 `tests/scripts/` suites + NuGet/catalog/consumer checks and bound `v6.18.0` instead of rendered `v6.18.1`; (6) Vacuous `verify_backend_receipt_absent`, write-before-reject `TMPDIR` report bug, and unexecuted `inside`-TMPDIR assertion; (7) Advancing `references/Hexalith.Tenants` gitlink in CiCd Phase A before pushing Tenants `main`.
  - **Amended:** Updated baseline to `9c75035a...` / Builds `v6.18.1` (`acefd8f5...`); specified canonical `AggregateType = typeof(TenantAggregate).FullName!` + single-registration cohosted `TenantsDaprTestFixture` with `ICommandAggregateTypeResolver` + cohosted registry test; retained 4-file `scripts/validate-coverage.py --coverage-root TestResults/shared-ci` in `after-integration-tests` alongside native Builds coverage; deferred root `package*.json` and story-gitlink deletions to Phase B post-adoption cleanup; expanded `pre-adoption-verify.py` to run all 9 `tests/scripts/` suites, 4-file coverage, and pack/consumer validators against `v6.18.1` with real `$TMPDIR`/`$RUNNER_TEMP`/`--repo` receipt checks and no write before `TMPDIR` rejection; pinned Phase A CiCd `references/Hexalith.Tenants` gitlink to live `5436c44c...`.
  - **Known-bad states avoided:** Silent snapshot disablement in `TenantsDaprTestFixture` and `AppHost`, weakened 3-file coverage gate, red legacy CI on pre-adoption push, incomplete/stale-Builds pre-adoption receipt, and unpushed parent submodule gitlink.
  - **KEEP:** `TenantFoldedSnapshotQualification` 18 derived limits + pre-allocation `CopyState` + `TenantState.CreateDetachedCopy` + `TenantAggregate.FoldedSnapshotCapture` & `IsMalformedMember` extraction + 24-event `AddEventStoreBoundedV1DomainSerialization` + `docs/deployment-readiness.md` + 23-case parity/refusal suite; `run-product-integration.py` matrix modes + `run-dapr-retry-qualification.py` + `authenticated-routes/action.yml` + `setup/Hexalith.Tenants.yml` 5-case matrix with `references/Hexalith.Memories`; fail-closed 401/403/200/404 `require_unadopted()` and history-edge checks; `$TMPDIR` worktrees under `run-with-temp`.

## Spec Change Log

- 2026-11-27 — Human approved [readiness-blockers sprint change proposal](../../../sprint-change-proposal-2026-11-27-readiness-blockers/sprint-change-proposal-2026-11-27-readiness-blockers.md) renegotiating the frozen I/O matrix row and aligning acceptance/verification with AD-21 step 4, CAP-13, and CAP-16 (`nightly.yml` scheduled or authorized `workflow_dispatch` with `qualify-bump` false).

## Review Triage Log

### Pass 1 (`quick`, 2026-12-14) — 6 high, 1 medium, 0 low, 0 false, 0 maybe-false (routed to `bad_plan` loopback)

| # | Location | Verdict | Route | Evidence |
| --- | --- | --- | --- | --- |
| 1 | `TenantsDaprTestFixture.cs` | `high` | `bad_plan` | Verified in `FoldedSnapshotQualificationRegistry.cs:13-17` and `EventStoreDomainServiceExtensions.cs:144-173`: registering both `ActorQualifications` (`typeof(object)`) and `AddTenantFoldedSnapshotDomainQualification()` (`typeof(TenantState)`) on the same container throws duplicate `ArgumentException`, caught and silently swallowed in `AggregateActor.cs:1495-1503` / `DomainServiceRequestRouter.cs:272-280`. |
| 2 | `TenantFoldedSnapshotQualification.cs`, `AppHost/Program.cs`, `TenantsDaprTestFixture.cs` | `high` | `bad_plan` | Verified in `AdminOperationalIndexMetadata.cs:300`, `DaprCommandAggregateTypeResolver.cs:25-38`, and `AggregateActor.cs:1495-1496,5420-5431`: actor host resolves `typeof(TenantAggregate).FullName` (`"Hexalith.Tenants.Server.Aggregates.TenantAggregate"`) or fallback `"tenants"`, neither matching `nameof(TenantAggregate)` (`"TenantAggregate"`). |
| 3 | `setup/Hexalith.Tenants.yml`, `after-integration-tests/action.yml` | `high` | `bad_plan` | Verified in `ChangeUserRoleValidator.cs:1-15` (0 IL branches) and `ci_reports.py:357`: dropping `validate-coverage.py` and using 3-file `branchTargets` weakened the required 4-file 100% isolation/auth branch gate (R10, frozen constraints, `ordered-module-adoption.md:36`). |
| 4 | `Hexalith.Tenants` `package*.json`, `scripts/validate-*story-gitlinks.py` | `high` | `bad_plan` | Verified in `Builds/.github/workflows/commitlint.yml:38-39` (`npm ci`) and `Tenants/.github/workflows/story-guards.yml:39` (`validate-changed-story-gitlinks.py`): pre-adoption deletion breaks active legacy workflows before delivery removes them. |
| 5 | `pre-adoption-verify.py`, `pre-adoption-verify-phase-a.json` | `high` | `bad_plan` | Verified: verifier omitted the 9 `tests/scripts/test_*.py` suites and `dotnet pack` + package-consumer checks required by frozen 2026-11-16 decisions, and bound receipt to `v6.18.0` while `6f8105c4:builds-version` and `rendered/` pin `v6.18.1`. |
| 6 | `pre-adoption-verify.py`, `test_pre_adoption_verify.py` | `medium` | `patch` (subsumed by loopback) | Verified: `verify_backend_receipt_absent` checked newly created empty `workspace` instead of `$TMPDIR`/`--repo`; `save()` ran before rejecting `--report` inside `TMPDIR`; `inside` test variable was never asserted. |
| 7 | `references/Hexalith.Tenants` gitlink in `6f8105c4` | `high` | `bad_plan` | Verified via `git ls-tree`: `6f8105c4` updated parent gitlink to unpushed `d2aac816` in Phase A, violating `pre-adoption-publication.md:90-95` and Phase A/B separation. |

### Pass 2 (`quick`, 2026-12-14) — 0 high, 0 medium, 0 low, 0 false, 0 maybe-false

- No findings; all 7 Pass 1 findings verified resolved across CiCd `93bb58b3abaf78ec01c496840ea47ce53b6f712c`, Tenants `7d5d5e9f04f2dd5f9323e654de2e94d5a0522d81`, Builds `v6.18.1`, and `pre-adoption-verify-phase-a.json`.

## Design Notes

- **Canonical `AggregateType` & single cohosted registration:** `TenantFoldedSnapshotQualification.AggregateType` uses `typeof(TenantAggregate).FullName!` (`"Hexalith.Tenants.Server.Aggregates.TenantAggregate"`), matching `AdminOperationalIndexMetadata` and `DaprCommandAggregateTypeResolver`. Separate-process `AppHost` forwards `EventStore:Snapshots:ActorQualifications` to the EventStore container/process; cohosted `TenantsDaprTestFixture` registers only `AddTenantFoldedSnapshotDomainQualification()` plus an `ICommandAggregateTypeResolver` mapping `"tenants"` to `TenantFoldedSnapshotQualification.AggregateType`.
- **Preserving all 4 isolation/auth branch targets:** Builds `v6.18.1` `tests.reports.coverage` enforces `>80%` lines and `100%` branches on the 3 branch-bearing targets in CI and `check.py`, while `after-integration-tests` keeps `scripts/validate-coverage.py --coverage-root TestResults/shared-ci` with all 4 targets (including 0-branch `ChangeUserRoleValidator.cs`) without re-running any tests.
- **Isolated matrix workers:** `jobs.authenticated-routes` runs all 5 cold profiles in parallel isolated workers reusing `scripts/run-product-integration.py --profile-from-job-parameters`.
- **Legacy workflow continuity:** Keep root `package*.json`, `validate-*story-gitlinks*`, and legacy release/recovery scripts until Phase B post-adoption cleanup removes them after delivery replaces legacy workflows.
- **Legacy Zot safety & ticket boundaries:** Strip only Tenants' grants from `hexalith-legacy-publish` in Phase B unless live readback proves zero other consumers remain. Do not delete legacy Builds workflows (`1.271`) or rewrite `ci-cd-standards.md` (`1.272`).

## Verification

**Commands (Phase A — local):**
- `python3 -B tools/qualification/pre-adoption/tenants/test_pre_adoption_verify.py -v` -- expected: all unit & matrix refusal cases (including `inside`-TMPDIR non-write) pass, 0 skips.
- `run-with-temp python3 tools/qualification/pre-adoption/tenants/pre-adoption-verify.py --repo <tenants-worktree> --base 5436c44ce79f65ca20eef29b08fef2d90b3cbf7c --head <candidate-sha> --builds-repo references/Hexalith.Builds --builds-tag v6.18.1 --report <receipt>` -- expected: exit 0 (owned bytes/modes/gitlinks unchanged, released `audit_lint`/`guard_actions`/`guard_commitlint` + legacy commitlint pass, Release build + unit + integration + folded-snapshot parity + cohosted registry + native & 4-file coverage + all 9 `tests/scripts/` + `scripts/tests` + 4 Node tests + `dotnet pack` & NuGet/catalog/consumer checks pass).
- `uv run --locked --script --python 3.12 tools/render.py --check` -- expected: exit 0, zero render drift against `v6.18.1`.
- `run-with-temp bash -c 'GH_TOKEN="$(GH_CONFIG_DIR=/home/administrator/.config/gh-cicd-agent gh auth token)" UV_NO_CACHE=1 uv run --locked --script --python 3.12 tools/check_global.py'` -- expected: exit 0 (including online actionlint/zizmor and all tool suites).
- `GITHUB_EVENT_NAME=pull_request GITHUB_SHA=$(git rev-parse HEAD) EVIDENCE_PR_BASE=9c75035a3943fb7382c3c16a718e7a75047303da python3 -I tools/check_evidence.py` -- expected: exit 0.

**Manual / Phase B checks (after human approval to push):**
- Live AD-21 pass-1 & pass-2 readbacks, `tools/validate.py`, `deliver.yml` artifact receipt, hosted governed `CI` + `custom-authenticated-routes` green, post-adoption `python3 references/Hexalith.Builds/check.py` (with root `package*.json`, story-gitlink, and legacy release-script retirement), and `tools/nightly_acceptance.py --run <id> --module Hexalith.Tenants` verdict `pass`.
