---
title: '23: Migrate Tenants'
type: chore
ticket: 23
v6_key: "23"
created: '2026-12-14'
status: in-progress
baseline_commit: 'f7916d48ba64b9528e7160394b70cddcb4758c26'
baseline_revision: 'f7916d48ba64b9528e7160394b70cddcb4758c26'
route: full
route_source: auto
risk: high
review: ''
review_source: ''
lenses_ran: []
review_loop_iteration: 0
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

- **Baseline revisions (2026-12-14):** CiCd `f7916d48ba64b9528e7160394b70cddcb4758c26`; Tenants `5436c44ce79f65ca20eef29b08fef2d90b3cbf7c` (already contains Nov 17 `32280459` & `a1ad5f5b` plus 157 commits); Builds `v6.18.0` (`e3f218e6a9b61b805c00aa1cdaf8c0572d6b067e`); EventStore `v6.0.0` (`c1faa0bf14cf189b24453d50611c8613e58be545`).
- **Completed prerequisites (retired):** Builds `v6.18.0` ships Dapr receipts, `ciTimeoutMinutes`, native `tests.reports.coverage` (`lineComparison: greater-than`), `prerequisites.tlsTrust`, and hosted matrix jobs; EventStore `v6.0.0` ships `EventStoreAggregate<TState>.FoldedSnapshotCapture` and `EventStore:Snapshots:ActorQualifications`; FrontComposer (`1.24`) passed adoption and nightly (`49292179855`); legacy Zot key `099585e7-fd9e-4aac-9042-56426c1add7b` was already retired to `hexalith-legacy-publish` in Story 13.
- **Dirty root isolation:** Leave uncommitted `1.24` files (`story-migrate-frontcomposer-plan.md`, `evidence/24/nightly-acceptance-49292179855.json`) and 4 modified submodule pointers untouched; use isolated git worktrees for Tenants and CiCd code edits.
- **Tenants product & snapshot enrollment (`references/Hexalith.Tenants`):**
  - `src/Hexalith.Tenants.Server/Aggregates/TenantAggregate.cs` & `TenantState`: currently no `FoldedSnapshotCapture` override or bounded V1 serializer/detached copier.
  - `src/Hexalith.Tenants/Program.cs` & `src/Hexalith.Tenants.AppHost/`: enroll `AddEventStoreFoldedSnapshotQualification<TenantState>` on the Tenants domain host and `EventStore:Snapshots:ActorQualifications` on the pinned upstream EventStore actor host; keep `Hexalith.Tenants.AppHost.csproj` building the 3 pinned EventStore executables (`ReferenceOutputAssembly="false"`).
  - `tests/Hexalith.Tenants.IntegrationTests/Performance/SnapshotPerformanceTests.cs` & `Fixtures/TenantsDaprTestFixture.cs`: retain 1,000 tenants × 500 events, 30s rehydration assertion, and interval 100 (reconcile stale `50` comment in docs/tests without retuning workload).
  - `references/Hexalith.EventStore` gitlink: currently `c28462a7a38e78817d65845c728679bf6b8d7b10`; update to `c1faa0bf14cf189b24453d50611c8613e58be545` (`v6.0.0`) so `scripts/prepare-source-catalog-profile.py:243-248` matches the restored `Hexalith.EventStore.Aspire@6.0.0` producer.
  - Gate-rule & manifest cleanup: delete reintroduced `scripts/validate-story-gitlinks.py`, `scripts/validate-changed-story-gitlinks.py`, `tests/scripts/test_validate_changed_story_gitlinks.py`, and tool-only root `package.json` + `package-lock.json` (zero test references; keep `tests/performance/tenant-audit/package*.json`). `Directory.Build.props` already passes `audit_lint.py` (0 audit waivers). Defer legacy release/recovery script deletion (`scripts/{pack-release-packages,release-package-content,release-validation-context}.py`, `tests/scripts/{recovery_execution_fixture,release_registry_fixture,test_partial_release_recovery,test_release_artifact_verification,test_release_validation_context}.py` + `Contracts.Tests` wrappers) to post-adoption cleanup after delivery removes legacy `release.yml`/`recover-partial-release.yml`.
  - `.github/actions/{after-unit-tests,after-integration-tests,nightly}/action.yml` & new `.github/actions/authenticated-routes/action.yml`: keep `after-unit-tests` (Python/Node/Chromium/pack/consumer checks) and `nightly` (performance + `progress.json`); split the 5 cold profiles (`rest`, `persisted`, `anonymous-ui`, `authenticated-ui`, `catalog-owner`) into isolated hosted matrix workers via `authenticated-routes` per `docs/ordered-module-adoption.md`, leaving `after-integration-tests` with the ordinary integration tier (DB0) and real Dapr retry/mutation qualification; rely on Builds' native `tests.reports.coverage` (`>80%` line, `>=100%` named isolation branches) instead of duplicating coverage enforcement in `after-integration-tests`.
- **CiCd registration, verification & evidence (`/home/administrator/projects/hexalith/cicd`):**
  - `tools/qualification/pre-adoption/tenants/pre-adoption-verify.py` & `test_pre_adoption_verify.py`: new Tenants pre-adoption verifier modeled on `tools/qualification/pre-adoption/frontcomposer/pre-adoption-verify.py` (fail-closed `require_unadopted()`, exact 40-hex SHAs, `PREPARATION_PATHS` allowlist, owned bytes/modes/gitlinks preservation, released Builds `v6.18.0` `audit_lint`/`guard_actions`/`guard_commitlint` + `ci_pipeline`, durable report outside `$TMPDIR`).
  - `setup/Hexalith.Tenants.yml` & `rendered/Hexalith.Tenants*`: register solution `Hexalith.Tenants.slnx`, `dapr: true`, `aspire: true`, `browsers: true`, `npmWorkspaces: [tests/performance/tenant-audit]`, `prerequisites: {nodeVersion, npmVersion, apt: true, tlsTrust: true}`, `tests.integration` (`AppHost.Tests`, `Server.Tests`), `tests.exclude` (`IntegrationTests -> after-integration-tests`), `tests.reports.coverage` (`>80%` lines on 4 scopes, `100%` branches on 4 files), `hooks: [after-unit-tests, after-integration-tests, nightly]`, `jobs.authenticated-routes` (5-case matrix), and required direct `submodules` (`Platform`, `EventStore`, `FrontComposer`).
  - Historical Nov 2026 evidence stays intact under `_bmad-output/specs/spec-cicd/evidence/23/`.

## Tasks & Acceptance

**Execution (Phase A — Local Preparation & Verification; pause before any push/remote op):**
- [ ] `references/Hexalith.Tenants` (isolated worktree from `5436c44ce79f65ca20eef29b08fef2d90b3cbf7c`): align product submodule `references/Hexalith.EventStore` to `c1faa0bf14cf189b24453d50611c8613e58be545` (`v6.0.0`); delete `scripts/validate-story-gitlinks.py`, `scripts/validate-changed-story-gitlinks.py`, `tests/scripts/test_validate_changed_story_gitlinks.py`, and tool-only root `package.json` + `package-lock.json`; verify zero owned files/gitlinks changed.
- [ ] Tenants `src/Hexalith.Tenants.Server/Aggregates/TenantAggregate.cs`, `src/Hexalith.Tenants/`, `src/Hexalith.Tenants.AppHost/`, and focused tests: implement genuine bounded folded-snapshot qualification (`FoldedSnapshotCaptureProfile<TenantState>`, complete detached copier, bounded canonical V1 serializer, shared immutable declaration enrolled on both Tenants domain host and pinned EventStore actor host) with full-prefix vs fold-plus-tail parity (including empty-after-membership-history denial), finite limit/refusal tests, and stale `50` comment reconciliation per `tenants-snapshot-implementation-handoff.md`.
- [ ] Tenants `.github/actions/{after-unit-tests,after-integration-tests,authenticated-routes,nightly}/action.yml` & `scripts/run-product-integration.py`: support single-profile matrix invocation (`HEXALITH_JOB_PARAMETERS`) for isolated `authenticated-routes` workers (`rest`, `persisted`, `anonymous-ui`, `authenticated-ui`, `catalog-owner`), keep ordinary tier + Dapr retry/mutation in `after-integration-tests`, preserve receipt refusal/cleanup, and keep `guard_actions.py` clean.
- [ ] CiCd `tools/qualification/pre-adoption/tenants/pre-adoption-verify.py` & `test_pre_adoption_verify.py` (in isolated CiCd worktree): implement and unit-test the fail-closed Tenants pre-adoption verifier (covering all I/O matrix refusal cases), then run it against the local Tenants candidate commit and Builds `v6.18.0`, retaining a compact receipt under `_bmad-output/specs/spec-cicd/evidence/23/`.
- [ ] CiCd `setup/Hexalith.Tenants.yml` & `rendered/Hexalith.Tenants*` (in isolated CiCd worktree): author module setup, render with locked `tools/render.py`, run `tools/render.py --check`, `tools/check_global.py`, `tools/scan.py` (offline/local check for duplicate fragments or reviewable gaps), and `tools/check_evidence.py`. Stop and present local verification results for human go-ahead before any remote operation.

**Execution (Phase B — Remote Cutover, Post-Adoption Cleanup & Acceptance; gated on human approval after Phase A):**
- [ ] Maintainer AD-21 pass-1 re-verification (live readback): confirm rulesets `27407790`/`27407792`, `hexalith-release` env/Zot secrets, NuGet policy `27252`, 5 org pull grants, zero newly accumulated legacy CodeQL analyses/drafts/orphan tags, App restrictions (`cursor`/`codex`), and set `HEXALITH_RELEASE_PUBLISH_ENABLED=false` for cutover.
- [ ] Push verified Tenants preparation commit (`gh-module-agent`), then commit updated Tenants gitlink + `setup/Hexalith.Tenants.yml` + `rendered/` (+ any reviewed `scan-coverage-gaps.json`), run full `tools/validate.py`, push to CiCd `main`, and authenticate `deliver.yml` adoption.
- [ ] Verify green governed `CI` (including `custom-authenticated-routes` matrix) on Tenants `main`; retire legacy release/recovery scripts & wrappers (verified with mandatory `python3 references/Hexalith.Builds/check.py`); run dry `nightly.yml` (`qualify-bump=false`) to confirm zero blocking CodeQL alerts and verify `nightly` performance hook with folded snapshots.
- [ ] Maintainer AD-21 pass-2 cleanup: enable immutable releases on Tenants, delete legacy NuGet policies `18796` and `18797` (leaving only `27252`), remove Tenants from org `HEXALITH_ZOT_USERNAME`/`HEXALITH_ZOT_API_KEY`, strip `tenants`/`tenants-api` (`+ /**`) write grants from `hexalith-legacy-publish` (preserving other live consumers like Parties/EventStore until verified empty), flip `HEXALITH_RELEASE_PUBLISH_ENABLED=true`, run central `nightly.yml` (`qualify-bump=false`), and record passing `tools/nightly_acceptance.py` receipt under `_bmad-output/specs/spec-cicd/evidence/23/`.

**Acceptance Criteria:**
- R10: WHEN Tenants runs governed CI after adoption, the system shall pass all preserved product unit, integration, browser, coverage (`>80%` line / `100%` named branches), package-consumer, Dapr retry, and folded-snapshot tests with zero story-guards, workflow-YAML, or CI-self gates.
- R16: WHEN central `nightly.yml` runs on `main` after adoption (scheduled or authorized `workflow_dispatch` with `qualify-bump` false), the system shall pass `tools/nightly_acceptance.py` for `Hexalith.Tenants` (eligibility, passing CodeQL, verified immutable publication or valid nothing-to-release, qualifying scan row, and scoped-only credentials/immutable releases enabled).

## Implementation Notes

- 2026-12-14 plan refresh: Superseded the stale 2026-11-17 handoff notes (historical receipts remain under [evidence/23](../../../../specs/spec-cicd/evidence/23/SESSION-HANDOFF.md)). Re-baselined onto CiCd `f7916d48ba64b9528e7160394b70cddcb4758c26`, Tenants `5436c44ce79f65ca20eef29b08fef2d90b3cbf7c`, Builds `v6.18.0`, and EventStore `v6.0.0`. Per user direction, Phase A executes locally in isolated worktrees leaving dirty root `1.24` files untouched, and pauses for human approval before Phase B remote pushes/delivery/cleanup.

## Plan Change Log

## Spec Change Log

- 2026-11-27 — Human approved [readiness-blockers sprint change proposal](../../../sprint-change-proposal-2026-11-27-readiness-blockers/sprint-change-proposal-2026-11-27-readiness-blockers.md) renegotiating the frozen I/O matrix row and aligning acceptance/verification with AD-21 step 4, CAP-13, and CAP-16 (`nightly.yml` scheduled or authorized `workflow_dispatch` with `qualify-bump` false).

## Review Triage Log

## Design Notes

- **Isolated matrix workers vs serial hook:** `docs/ordered-module-adoption.md` requires keeping `rest`, `persisted`, `anonymous-ui`, and `authenticated-ui` in isolated workers. Splitting them (plus `catalog-owner`) into `jobs.authenticated-routes` (hosted Linux matrix with `prerequisites.tlsTrust: true`, `dapr: true`, `aspire: true`, `browsers: true`, `npmWorkspaces`) keeps each profile on a fresh runner in parallel while reusing `scripts/run-product-integration.py` with a single-profile flag — avoiding duplicate orchestration logic.
- **Native coverage gate:** Builds `v6.18.0` supports `tests.reports.coverage` with `lineComparison: greater-than`, `minimumLine: 80`, `minimumBranch: 100` (explicitly matching Tenants' scopes in `setup/README.md`). Declaring it in `setup/Hexalith.Tenants.yml` runs the same coverage rules in both hosted CI and local `check.py` without running a duplicate script in `after-integration-tests`.
- **Legacy Zot safety:** `099585e7-fd9e-4aac-9042-56426c1add7b` was already retired in Story 13 into `hexalith-legacy-publish`; Parties (`1.21`) Pass 2 is still open. Pass 2 strips only Tenants' grants (`tenants`, `tenants/**`, `tenants-api`, `tenants-api/**`) unless live readback proves zero other consumers remain.
- **Boundaries with later tickets:** Do not delete legacy Builds workflows (`1.271`) or rewrite `ci-cd-standards.md` (`1.272`).

## Verification

**Commands (Phase A — local):**
- `python3 -B tools/qualification/pre-adoption/tenants/test_pre_adoption_verify.py -v` -- expected: all unit & matrix refusal cases pass, 0 skips.
- `run-with-temp python3 tools/qualification/pre-adoption/tenants/pre-adoption-verify.py --repo <tenants-worktree> --base 5436c44ce79f65ca20eef29b08fef2d90b3cbf7c --head <candidate-sha> --builds-repo references/Hexalith.Builds --builds-tag v6.18.0 --report <receipt>` -- expected: exit 0 (owned bytes/modes/gitlinks unchanged, released `audit_lint`/`guard_actions`/`guard_commitlint` pass, Release build + unit tests + folded-snapshot parity + coverage pass).
- `uv run --locked --script --python 3.12 tools/render.py --check` -- expected: exit 0, zero render drift.
- `run-with-temp env UV_NO_CACHE=1 uv run --locked --script --python 3.12 tools/check_global.py` -- expected: exit 0 (committed `setup/Hexalith.Tenants.yml` + `rendered/` valid, online actionlint/zizmor pass).
- `GITHUB_EVENT_NAME=pull_request GITHUB_SHA=$(git rev-parse HEAD) EVIDENCE_PR_BASE=f7916d48ba64b9528e7160394b70cddcb4758c26 python3 -I tools/check_evidence.py` -- expected: exit 0.

**Manual / Phase B checks (after human approval to push):**
- Live AD-21 pass-1 & pass-2 readbacks, `tools/validate.py`, `deliver.yml` artifact receipt, hosted governed `CI` + `custom-authenticated-routes` green, post-adoption `python3 references/Hexalith.Builds/check.py`, and `tools/nightly_acceptance.py --run <id> --module Hexalith.Tenants` verdict `pass`.
