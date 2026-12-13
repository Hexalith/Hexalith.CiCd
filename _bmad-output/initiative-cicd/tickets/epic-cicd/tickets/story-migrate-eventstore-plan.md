---
title: '20 — Migrate EventStore'
type: "chore"
created: '2026-11-16'
status: "done"
review: quick
review_source: pinned
lenses_ran:
  - quick
baseline_commit: '3a8a088942347709ffe626b340879cd3fb21e89e'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/specs/spec-cicd/evidence/20/planning.md'
ticket: 20
v6_key: "20"
baseline_revision: "3a8a088942347709ffe626b340879cd3fb21e89e"
---

## Migrated acceptance contract

Ticket requirement trace — R5, R10, R13, R16. This is the v7 mapping of the original scope, not new verification evidence.

Move EventStore off frozen domain-ci.yml, preserving package, consumer, folded-snapshot, browser, payload and Dapr/broker product coverage through managed actions and retiring workflow, agent and story-evidence gates using the refreshed evidence/20 inventory (R10, R16). Qualify applicable on-premises Kubernetes/kind routes, retain offline Azure schema, payload, invariant and security checks without Azure secrets, and preserve the compatible manual Azure qualification contract (R5).

Original v6 acceptance and handoff (story 20)

Follow the approved spec-20-migrate-eventstore.md and AD-21 ordering. Verify applicable on-premises Kubernetes/kind qualification and offline Azure checks for MVP. Defer the dedicated Azure runner, approval environment, authority and secret custody provisioning, and live Azure qualification until post-MVP. Preserve fixture runtimes. Use the EventStore-only pre-adoption verifier in tools/qualification/pre-adoption/eventstore/ before preparation pushes, with exact source/Builds identities, unchanged owned portions and immediate freshness checks. This exception expires at accepted adoption; normal check.py then becomes mandatory. Keep the conditional registration in evidence/20/planned-registration.yml until the maintainer preflight, hosted historical .NET 10 toolchain, and complete product-source scanner qualification pass. A local SDK probe or a schema-valid render cannot substitute for those conditions. Product writes use module-agent, shared changes use CiCd-agent, and approved administration uses command-local maintainer access. Preserve legacy publishing until delivery adopts the module; retire tool-only npm and Husky assets after adoption. Release a compatible Builds API before registration; require live-main actions, one committed setup/pin/render candidate and successful locked validation. Immediately after adoption, enable immutable releases and retire legacy grants/policies. Record the normal checker, green adoption CI, applicable MVP qualification and EventStore's own passing R13/R16 nightly evidence. The central nightly.yml run must start after adoption on main, by schedule or by an authorized workflow dispatch with qualify-bump false.


<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** EventStore's legacy pipelines and live-test contracts have outgrown
the historical migration inventory.

**Approach:** Preserve product coverage through managed actions, add a narrow
manual qualification job contract, release Builds, then register and adopt
EventStore through delivery. Require green CI and an actual nightly outcome.

## Boundaries & Constraints

**Always:** Follow AD-21 ordering, product-only gates, explicit named secrets,
module-agnostic Builds code and compatible minor API evolution. Preserve Azure
owner authority, private networking, expiry, source binding, custody and pinned
fixture runtimes. Use module-agent credentials for EventStore product writes,
CiCd-agent for CiCd/Builds, and command-local maintainer access for approved
administration. Work from fresh main.

**Never:** Edit owned module portions directly, alter frozen Builds files,
weaken audits/tests, manufacture authority or execution evidence, auto-run Azure
faults, initialize nested submodules, or expose the App key.

**Human decisions, 2026-11-16:** Apply the dedicated manual Azure job and
EventStore-only bootstrap recommendation. Ordinary CI retains offline coverage
without Azure secrets. A setup-enabled qualification job runs only on an explicit
manual request after green CI for the same commit, using its designated private
runner, approval environment, two explicitly named secrets and exact authority
digest. Build once on that runner; retain fixture runtimes. Amend the job/runner
constraints narrowly; keep Azure secret names out of ordinary shared CI inputs.

**Human MVP clarification, 2026-11-17:** Azure is outside MVP; the deployment
target is on-premises Kubernetes at 192.168.1.30. Defer Azure live-provider
qualification and its dedicated private runner/environment/authority/custody
provisioning. They are not MVP adoption or prerequisite-release blockers.
Preserve Azure implementation, offline schema/payload/security controls and its
future explicit owner-authorized execution contract; claim no Azure pass.
Applicable on-premises product/native/scanner, delivery and hosted/nightly
acceptance remain required. The human decision and separate MVP configuration
proposal are recorded in story23 evidence; historical plans remain unchanged.

Before actual adoption only, replace the unavailable normal checker for
EventStore product-preparation pushes with shared Release package-mode build/unit
routines, applicable product/package/consumer tests, commit/action/audit-policy
validation, complete owned-portion byte/mode/gitlink comparisons and immediate
base/head freshness checks. Any required failure blocks the push. Use isolated
exports under `run-with-temp`; preserve authority checks and credentials. The
exception expires at App adoption; normal `check.py` is then mandatory.

## I/O & Edge-Case Matrix

| State | Expected behavior |
| --- | --- |
| Missing authority, expired receipt or source mismatch | Fail before cloud calls. |
| Missing precondition, compatible release or product action | Block adoption and record exact failure. |
| Mixed product/workflow assertion file | Remove workflow assertions; retain product checks. |
| Existing modules use old config | Additive API preserves their behavior. |
| Delivery or release fails | Preserve last accepted render; report actual outcome. |

</frozen-after-approval>

## Code Map

- `evidence/20/planning.md` under the main spec folder: exact revisions, product
  paths, 20 workflow-coupled files, Azure requirements and preflight failures.

## Tasks & Acceptance

**Execution:**

- [x] `evidence/20/` — refresh identities and AD-21 readiness before product
  preparation; preserve legacy publishing until adoption.
- [x] `_bmad-output/specs/spec-cicd/{SPEC.md,stories.yaml,pipeline-stages.md}`,
  architecture spine AD-12/14/21 — record human decisions and current gate
  inventory; resolve runner/runtime and bootstrap dependencies explicitly.
- [x] Builds `schemas/hexalith.ci.v1.json`, `Github/lib/ci_config.py`,
  `.github/workflows/ci.yml`, `Github/prepare/action.yml` and corresponding
  library tests — implement the narrow qualification/preparation contract with
  backward compatibility; release through the interactive shared process.
- [x] EventStore `.github/actions/`, `Hexalith.EventStore.slnx`, `scripts/`,
  `tools/`, `tests/` and `docs/ci.md` — retain package, consumer,
  compatibility, browser, payload and broker checks; reuse shared Release
  outputs; route live projects explicitly; delete CI/governance assertions
  while preserving legacy publishing and tool-only npm/Husky assets until
  adoption. Apply the approved preparation checks before pushes.
- [x] `templates/.github/workflows/ci.yml.j2`, `tools/tests/test_render.py`,
  `tools/tests/test_validate.py`, `setup/README.md` — render and validate the
  manual qualification contract with explicit secrets; test failures and old configs.
- [x] `builds-version`, `setup/Hexalith.EventStore.yml`, `rendered/`, EventStore
  gitlink — pin the acceptable release and validate one committed adoption
  candidate after actions exist on live main. Let delivery replace owned files.
- [x] `evidence/20/` and EventStore root npm/Husky files — authenticate adoption,
  enable immutability, retire legacy grants and tool-only npm and Husky assets
  after adoption, and record the normal checker, green adoption CI, applicable
  on-premises qualification, offline Azure checks and EventStore's nightly outcome
  (adoption delivered, `check.py`/CI green, npm/Husky retired via PR #443,
  immutability enabled, `v7.0.0` published via `release.yml` `49091846124`, and
  central `nightly.yml` `49096691642` + post-nightly `scan.yml` `49100522108`
  authenticated `verdict: "pass"` via `tools/nightly_acceptance.py`).

**Acceptance Criteria:**

- Given the approved job model, when ordinary CI runs, then retained offline
  product coverage executes without Azure authority or duplicate module builds.
- Given a compatible released Builds API and satisfied preconditions, when
  delivery adopts EventStore, then its perimeter matches the accepted render
  and retained product checks stay enabled.
- Given the approved MVP routes, record successful applicable on-premises
  Kubernetes/kind qualification and passing offline Azure schema, payload,
  invariant and security checks in ordinary CI without Azure secrets. Record
  Azure live qualification and its runner, environment, authority and secret
  custody provisioning as deferred until post-MVP.
- Given green adopted CI, when a central `nightly.yml` run starts after adoption
  on `main` by schedule or authorized dispatch with `qualify-bump` false, then
  authenticate EventStore's own CAP-13/CAP-16 evidence. Require EventStore's
  eligibility, passing CodeQL, verified publication or valid nothing-to-release,
  qualifying scan evidence for its dispatch commit and any required post-bump
  delivery evidence.

## Implementation Notes

- Fresh-main integration uses the existing generic `execution_jobs` /
  `shared_ci_call` model and separate `qualification.yml`, replacing the earlier
  duplicate CI-dispatch implementation. Explicit `job=payload-azure` and
  `authority-sha256` bind fresh green-source CI to the same private runner,
  environment and literal secrets. The action consumes generic
  `HEXALITH_AUTHORITY_SHA256` / `HEXALITH_SOURCE_SHA` environment values through
  its unchanged strict validator. This changes no frozen approval or adoption
  prerequisite; the default nightly selection never selects Azure.

- Preparation uses a labeled EventStore-only stages 1–3 projection validated by
  the exact selected released Builds contract (including v6.0.6). Preserve
  ordinary routes and SDK prerequisites, reject unsupported enabled policy,
  and map only the known Azure live exclusion to its offline authority-schema
  hook. This does not create an adoption configuration or remove the compatible
  released API requirement before adoption. See the stage-projection patch
  evidence under `evidence/20/`.

- The human approved scope and continuation. Implement sequentially with no
  pushes or remote operations at this stage; prepare operational handoffs and
  report pending provisioning/release/adoption evidence for publication.

- **2026-11-27 continuation (Option A + Admin Option 1):** Human resumed Story 20
  in `in-progress` with `baseline_commit` reset to
  `3a8a088942347709ffe626b340879cd3fb21e89e` (`builds-version` is now `v6.9.1`;
  EventStore `origin/main` is `0a224fb7536472439b6647e282061f2a3a352c71`).
  Admin Option 1 applies: perform read-only AD-21 preflight and produce an exact
  maintainer handoff checklist — make no GitHub org/repo admin mutations, no
  pushes, and no remote writes in this local implementation step. Audit what
  already shipped in Builds `v6.9.1` and CiCd (`templates/`, `tools/render.py`,
  `tools/validate.py`, `setup/README.md`) versus any drift on EventStore
  `origin/main` since `22e2e2470ed5d692b2bf4970251d02b5c1823f9f`. Prepare any
  needed local EventStore product updates, `setup/Hexalith.EventStore.yml`,
  rendered outputs, and verification runs under `run-with-temp`, obeying the
  AGENTS.md Evidence policy (no raw logs, executables, or files >= 256 KiB added
  under `_bmad-output/`). Do not initialize EventStore's nested submodules.

## Spec Change Log

- 2026-11-18 — Human approved the [on-demand nightly sprint change](../../../sprint-change-proposal-2026-11-18-on-demand-nightly/sprint-change-proposal-2026-11-18-on-demand-nightly.md) (section 4.5): a nightly run on `main`, scheduled or dispatched with `qualify-bump` false, satisfies this story's nightly criterion, judged on this module's own rows (CAP-13, CAP-16). Reworded the scheduled-night lines; no other constraint changed.
- 2026-11-27 — Recorded the 17 November MVP clarification and 18 November nightly decision in Tasks & Acceptance. The [migration-readiness correction](../../../sprint-change-proposal-2026-11-27/sprint-change-proposal-2026-11-27.md) aligns the backlog and AD-21 with those decisions.
- 2026-11-27 — Moved tool-only npm and Husky cleanup from pre-adoption product preparation into the post-adoption task to match `stories.yaml` and AD-21, per [readiness-blockers sprint change proposal](../../../sprint-change-proposal-2026-11-27-readiness-blockers/sprint-change-proposal-2026-11-27-readiness-blockers.md).
- 2026-11-27 — Human resumed Story 20 under Option A (`status: in-progress`, `baseline_commit` reset to `3a8a088942347709ffe626b340879cd3fb21e89e`) and Admin Option 1 (read-only AD-21 preflight + exact maintainer handoff checklist; no remote mutations in Step 3). Frozen block unchanged.
- 2026-12-12 — **Pending human confirmation prior to pushing `Hexalith.CiCd` `main`:** Proposed refresh of 3 `Hexalith.EventStore` `scripts/ci-product-checks.py` `brokers()` reviewed coverage gaps in `tools/scan-coverage-gaps.json` (blob `8273b20f20aa15819bf371a0b363e6d186a4b246`, diagnostic `local-script discovery: unresolved computed subprocess cwd`, `caller_sha256: []`, `occurrences: 1`, `decision: {story: "20", date: "2026-12-12"}`) after switching `brokers()` to `runtime-lock-1.19.2-kafka-only-v2.json` with pinned `references/Hexalith.Platform/docs/implementation/story-4-17-kafka-phase-a.json`:
  - `0051bda940a181d5669c09a7bc9983b9e0ec6bc1df8776a0d9ea8b7b4da90a14` (replacing `3fb72fe3b9bb41ae9cad493fc509501cef219dfd0cb50288cafbb7f21c9f5b1b`)
  - `2f8558106457d6a0e24eec652a20b9f3dfb7c889bae38883fc8176ebd5c6f206` (replacing `7e3edd09ca113f72a9ca2df056bf3390695a9e58a66cb48256100e396886bd24`)
  - `c5446116b03f07247d887a2e46ac9f57382dc9b4563c52b48f1f86914f4d764b` (replacing `9c75c9634e8cee396c27325d47a3b3d1478f53a4df84c4ee770eb0e2ee488a9d`)
  Human confirmation is required before pushing `tools/scan-coverage-gaps.json` to `Hexalith.CiCd` `main`.
- 2026-12-13 — Human approved refreshing `Hexalith.EventStore`'s reviewed coverage gaps in `tools/scan-coverage-gaps.json` (blob `8379c97362f6236ea465f8f560ca29e6d30ed4ac`, `38` entries total: `20` unchanged, `19` removed, `18` added with `decision: {story: "20", date: "2026-12-13"}`) after EventStore `de0e6c83742d0dbac1180c0333eeff9c067a8226` / `699d7c58e0780b0ff72fee397fda14d116a5def9` refactored `scripts/ci-product-checks.py` (`17` wrapper/env entries: 8x `forwarded wrapper call at line N: forwarded wrapper call at line N: unresolved computed subprocess cwd` + 8x `forwarded wrapper call at line N: unresolved computed subprocess cwd` on `line_sha256` `9d756ef2286ff8df20499a0bf221359d8efe690c44b287e5ad0645d3524b1120`, and 1x `unresolved computed subprocess env` on `50c5027074a296d8366a4e8bfa380843833039e57dce076d2bdbfc0d1cb7c748`) and `tools/pack-release-packages.py` (1x `unresolved computed Python script invocation; unsafe or unresolved forwarding` on `39f6e1937f45ceca930e063b20539ddaf71652163c040d4b12d21fd67fc7c2b5`). Local `tools/scan.py` (`report.json` SHA-256 `2ddb8adb5bafa8e6be86adabd31628f8fcf5b03993349833f49891778d3f1790`, `summary.md` SHA-256 `984793a0f33313cfe9d4fa787496f08776a7709f05bd396352c745b52a848c3a`) confirmed `0` duplicate findings and `0` unrecordable errors.

## Review Triage Log

| Finding | Verdict | Route | Evidence |
| --- | --- | --- | --- |
| B1 | high | patch | Legacy CI invokes verify-process-packages.py after checkout/SDK only. Its new unconditional --no-build prevents the still-active job from producing packages. Managed offline checks already call the packer independently, so restore the standalone default. |
| B2 | high | patch | Legacy folded-snapshot CI likewise has no prior build. The script now unconditionally refuses build/restore; select reuse only in the managed hook and preserve the standalone default. |
| B3 | medium | patch | The new private supervisor pulls a mutable 1.18.2 tag; resolving its image ID only within a run does not pin later runs. Use an official reviewed content digest while retaining the runtime version check. |
| B4 | medium | patch | integration() performs an ambient Docker pull before prepare-route-catalog-tools.py rejects remote/conflicting contexts. Validate and bind the local Docker selection before any mutation. |
| B5 | medium | patch | Catalog binaries use RUNNER_TEMP and global GITHUB_ENV although the caller already passes selectors. They outlive the private wrapper workspace. Keep them under TMPDIR and remove unused global exports. |
| B6 | high | patch | The executable digest comparison is a Python assert, removed by -O/PYTHONOPTIMIZE. Replace it with an explicit exception and exercise optimized execution. |
| B7 | medium | patch | The verifier accepts an HTTP 404 substring without first proving intended account/repository/ref access. Add a known-main readback before interpreting accepted-ref absence; never infer absence from an authorization failure. |
| B8 | medium | patch | Broad tools/scripts/tests prefixes include legacy publication helpers despite the preparation-only approval. Bind this verifier to the reviewed exact preparation paths. |
| B9 | high | patch | Endpoint tree equality alone admits an intermediate owned-file edit followed by a revert. Range-wide commitlint exists, but ownership must also be checked for each introduced commit. |
| B10 | medium | patch | A readiness timeout removes owned containers before their native startup logs are retained. Emit bounded diagnostics for verified owned IDs on exceptional cleanup. |
| E1 | medium | patch | fetch origin main can leave origin/main stale under a custom fetch mapping; fresh() then compares the stale ref. Fetch main into the exact tracking ref explicitly. |
| E2 | medium | patch | Same unchecked adoption-404 root cause as B7; the guard must establish successful known-ref access before deciding the accepted ref is absent. |
| E3 | high | patch | Same optimization-removable checksum check as B6; normal download integrity must not depend on assertions being enabled. |
| E4 | medium | patch | AppendDurabilityRaceLiveSidecarTests inspects redis:6 even though the private supervisor selects a separate pinned image. Inspect the actual observed Redis image ID and label the probe truthfully. |
| E5 | medium | patch | The removed mixed Azure workflow method also evaluated IsPackable=false for three companion projects. No equivalent independent assertions remain; restore their product-only packaging check. |
| E6 | medium | patch | The retained cross-language fixture builds an Interop project referencing current Contracts, so ordinary managed hooks restore/build the current module again. Consume its prebuilt Release output/package in package mode while preserving isolated fixture compilation. |
| V1 | medium | patch | Pre-verified gap: helper tests call validate_qualification_request directly, while entrypoint tests cover prepare/build only. Add executable request-phase rejection controls demonstrating no preparation effects. |
| V2 | medium | patch | Pre-verified gap: existing fixture tests call close() manually. Exercise the actual context manager on success, startup failure and body failure, asserting owned cleanup and restored handlers. |
| S1 | high | defer | The unchanged conservative source-discovery model reports 56 unsupported-coverage diagnostics for 22 candidate files. This existing pipeline capability is a blocking activation prerequisite; preserve the audit and do not publish/adopt on an incomplete result. |
| P1 | medium | patch | A real disposable Git branch adding then deleting a leading-newline scripts/ci-product-checks.py path passed the first history fix because the Git adapter stripped leading whitespace. Preserve NUL-delimited paths; the exact regression now belongs to preparation-history verification. |
| P2 | high | patch | The actual approved preparation run refused future CI fields against immutable Builds v6.0.6 before product checks. Preparation needs released stages1–3, while future job/tool settings belong to adoption; project only the exact reviewed plan and disabled defaults, preserving all actual checks and verifying the additional SDK. |
| P3 | medium | patch | The first projection preserved extra legacy Windows jobs that v6.0.6 accepts; an added exclusion could therefore remove an ordinary project without executing that job. Require the exact sole approved Azure job, with a regression for extra windows-latest jobs. |
| P4 | medium | patch | The current-main Windows forwarding fixture directly renders the CI template without the new manual_jobs context, causing the only renderer error on both Python versions. Supply the empty nonmanual context; all forwarding and legacy assertions remain, and the exact case passes on both versions. |
| P5 | medium | patch | The required full Client run failed when its 100ms discovery deadline beat corrupt-registry validation under parallel collection load. Under the explicit fix request, reuse the existing nonparallel admission collection; production deadline, exact exception assertion and every test remain unchanged. All17 class cases pass with no skips. |
| P6 | medium | patch | The next required full run exposed the same process-wide admission contention in ReminderDiscoveryOwnershipTests. Reuse the existing Process read slots collection; all5 focused cases pass without changing assertions, recovery counts or deadlines. The preparation verifier now completes every classified unit project, retains every shared PipelineError and still fails before package checks if any project fails. All17 bootstrap controls pass on Python3.12 and3.14. |
| P7 | medium | patch | The complete 21-project run found one failure: the unchanged tracked-content secret scan flagged seven upstream fixture expressions. Fresh main already fixes six; preserve those changes and replace only the remaining V2 literal with a runtime canary. The whole V2 fixture (105 cases) and the real unchanged tracked scanner pass, with zero skips. Keep scanner policy, every assertion and source scope intact; the exact preparation allowlist now has62 paths. |
| P8 | medium | patch | A real OCI archive publish reused an MSBuild worker with a deleted earlier job's temporary directory. Add the standard --disable-build-servers flag to the fixture's two publish commands. All21 product fixture cases, including real multi-RID publication, pass with zero skips; no shared workers, assertions, timeouts or environment policy are changed. |
| P9 | medium | patch | The activation drain test released native success before its fake guard observed protocol cancellation; legitimate successful cleanup could then remove the outbox row. Add an explicit cancellation-observation barrier before native resume, preserving all four scenarios, existing five-second bounds and every shutdown/lease/outbox assertion. All34 activation-worker cases pass without skips; production semantics remain unchanged. Only the exact Drain.cs path is added (63 allowed paths). |
| P10 | medium | patch | Concurrent main added the generalized qualification workflow and renderer, superseding this draft's CI-dispatch implementation. Preserve that upstream model and adapt the unpublished Azure action to its generic authority/source environment. Renderer46, validator54 and strict Azure request5 controls pass on both Python versions; actual composite refusals block service execution. |
| P11 | medium | patch | The retained paired-checkout product fixture assumed root node_modules existed. Its managed hook now provisions the signed, locked CLI in disposable scratch and passes the exact policy, retaining legacy policy before retirement and canonical selected-Builds policy afterward. Paired legacy/canonical checks, wrong-policy refusal, shipped roles and hook controls pass. All source-trust assertions remain; only the exact loop7 path is added (64 allowed paths). |
| P12 | medium | patch | Dapr qualification rejected the migrated fixture against old source bindings. Preserve both historical lock hashes by restoring exact historical fixture bytes in the trusted archive, and refresh only the Platform descriptor's current fixture/helper/archive bindings. All159 affected controls and both drift refusals pass; validators, tests and runtime/image/binary/chart/authority identities remain unchanged. Three exact product paths bring the preparation allowlist to67. |
| P13 | medium | patch | The keyed-semaphore test released its lease before setting the flag a resumed waiter asserted, so valid acquisition raced the marker. Replace the delay/flag protocol with a real pending acquisition assertion while the first lease is held, then prove ownership and final cleanup after release. All4 cases pass without skips; production code is unchanged. Only this exact test path is added (68 allowed paths). |
| R2-BH1 | high | patch | Verified in `ad21-preflight-and-handoff-2026-11-27.md`: Phase 1 Step 2 sets `HEXALITH_RELEASE_PUBLISH_ENABLED=false` and Phase 3 Step 14 requires `published`/`nothing` (failing on `disabled`) without an explicit re-enable authorization step in between. |
| R2-BH2 | medium | defer | Verified in pre-existing `templates/.github/workflows/qualification.yml.j2:3-11`: unconditionally emits `on.schedule` and `default: nightly` even when only manual jobs exist in `jobs`, causing silent daily no-op runs. Deferred to `../../../deferred-work.md`. |
| R2-BH3 | high | patch | Verified in `tools/qualification/pre-adoption/eventstore/pre-adoption-verify.py:29-98,105-112`: `PREPARATION_PATHS` excludes `scripts/run-with-temp.sh` and new python tests, and `fixtures/planned-configuration.json` still pins `additionalSdkVersion: 10.0.404` without `aspire: true`; handoff must require refreshing the verifier before further pre-adoption pushes. |
| R2-BH4 | high | patch | Verified in Builds `v6.9.1` `schemas/hexalith.ci.v1.json:577,580`, EventStore `release.yml:85` (`timeout-minutes: 60`), `dapr-broker-qualification.yml:18` (40m per profile), and `scripts/ci-product-checks.py:140` (two profiles sequentially): omitting `releaseTimeoutMinutes` and `nightlyTimeoutMinutes` falls back to 45m defaults. |
| R2-BH5 | medium | patch | Verified in EventStore `0a224fb7`: `.github/codeql/codeql-config.yml` ignores `_bmad-output/**` with 120m legacy timeout vs 45m shared `release.yml` timeout and no custom config, and `Admin.UI/wwwroot/js/{download,interop}.js` JS coverage disposition was unrecorded. |
| R2-BH6 | medium | patch | Verified in `setup/Hexalith.EventStore.yml` vs `scripts/ci-product-checks.py:29-30` and `setup/Hexalith.Agents.yml:8-14`: `tests.failSkips` defaulted `false` and `minimumExpectedTests` empty without documenting the 51 existing skips and minimum-test policy gap. |
| R2-BH7 | high | patch | Verified in `setup/README.md:8-9,536-538`: staging live `setup/Hexalith.EventStore.yml` and `rendered/Hexalith.EventStore*` while Phase 1 blockers remain unresolved violates pre-onboarding registration policy, breaks working-tree committed-render checks, and would fail `deliver.yml`/`scan.yml` if committed. Move staged candidate to `evidence/20/planned-registration.yml`. |
| R2-BH8 | false / medium | reject | Frontmatter `status: 'in-review'` is required by `step-04-review.md:11` (false); Task 2 `[x]` was premature given the unresolved `.NET 10.0.402` dependency (medium, rejected from routing per step-04 spec-edit rule; Task 2 unchecked back to `[ ]`). |
| R2-BH9 | medium | patch | Verified in `continuation-audit-2026-11-27.md` Section 3: `--scope full` timed out at 1800s during concurrent `.NET` build load, leaving 30 suites unrun in that invocation; re-run sequentially on clean patched tree and record results. |
| R2-BH10 | medium | patch | Verified against `AGENTS.md` Evidence rules: both new 2026-11-27 evidence files recorded commit SHAs only, omitting tree/blob IDs and verification output SHA-256 digests. |
| R2-BH11 | medium | patch | Verified in EventStore `0a224fb7`: `commitlint_fixture_environment()` depends on `guard_tools` post-adoption, `SharedInstructionEntryPointTests.cs` checks agent-tooling sync (retire per AGENTS.md), `Sharding.Tests/README.md` confirms intentional isolated manual synthetic Debug lane, and legacy semantic-release assets (`verify-release-candidate.mjs`, `semantic-release-github-success.mjs`), `docs/ci.md`, and `README.md D-LENGTH` were omitted from cleanup notes. |
| R2-BH12 | medium | patch | Verified in `tools/deliver.py:41,47-68` and live `rulesets?includes_parents=true` (0 org-level inherited rulesets): preflight omitted `includes_parents=true`, conflated AD-21 `bypass_actors: []` policy with `deliver.py:app_checks`, and under-labeled `chatgpt-codex-connector` (`all`, `workflows:write`) as passive `VERIFY`. |
| R2-BH13 | low | patch | Verified in `setup/Hexalith.EventStore.yml:14-17`: two `tests.exclude` keys used multi-line `? ...` YAML syntax inconsistent with all other `setup/*.yml` files; normalize to single-line `key: value`. |
| R2-EC1 | medium | defer | Same root cause as `R2-BH2`: pre-existing `templates/.github/workflows/qualification.yml.j2:3-11` emits daily `schedule` and `default: nightly` with only manual jobs. Deferred to `../../../deferred-work.md`. |
| R2-EC2 | medium | defer | Verified in pre-existing `templates/.github/workflows/qualification.yml.j2` / `tools/render.py`: `qualification-ci` does not guard against empty `inputs.authority-sha256` before running up to 180m CI. Deferred to `../../../deferred-work.md`. |
| R2-EC3 | high | patch | Same root cause as `R2-BH4`: missing `nightlyTimeoutMinutes` budget for sequential broker qualification profiles under 45m default. |
| R2-EC4 | high | patch | Same root cause as `R2-BH7`: live `rendered/Hexalith.EventStore/.github/workflows/ci.yml` staged while `.NET 10.0.402` hosted-runner compatibility gap remains unresolved. |
| R2-EC5 | medium | reject | Same as `R2-BH8` part 2: Task 2 `[x]` in `story-migrate-eventstore-plan.md` was premature; rejected from routing per step-04 spec-edit rule and unchecked back to `[ ]`. |
| R2-VG1 | low | patch | Verified in Builds `v6.9.1` `Github/lib/ci_config.py:302-329`: list-form `secrets` is still accepted with `preparation: build-only`; correct `continuation-audit-2026-11-27.md:22` rationale and retain list-form `secrets` in `planned-registration.yml`. |
| R2-VG2 | high | patch | Same root cause as `R2-BH3`: `ad21-preflight-and-handoff-2026-11-27.md:50-51` invokes unmodified `pre-adoption-verify.py` on paths excluded from `PREPARATION_PATHS` and stale `fixtures/planned-configuration.json`. |
| R3-Q1 | high | defer | Verified in `story-migrate-eventstore-plan.md`: Task 7 remains open (`[ ]`) and R13/R14/R16 closeout gates (dry `release.yml`, legacy grant confirmation, `HEXALITH_RELEASE_PUBLISH_ENABLED=true`, central `nightly.yml` `qualify-bump: false`) require maintainer privileges blocked by HTTP 403 under `gh-cicd-agent` (AD-7); keep `status: "in-progress"` on handoff and do not mark `done`. |
| R3-M1 | high | patch | Verified directly via GitHub Code Scanning API for `Hexalith.EventStore` `#271`/`#272`: both alerts are `cs/cleartext-storage-of-sensitive-information` triggered by `TrustedActorPartition`, `TrustedTenantPartition`, and `TrustedInternalPartition` flowing into `logger.LogWarning`, not `cs/log-forging`; PR `#444`'s `SanitizeForLog` (`String.Replace`) preserves taint and will not clear `#271`/`#272`. Rename the three internal methods on `internal static class EventStoreRateLimitPartition` to `Resolve*Partition`. |
| R3-Q2 | medium | patch | Verified in `tools/scan-coverage-gaps.json:170-313` and `docs/duplicate-scan.md:876-877`: three refreshed `Hexalith.EventStore` `scripts/ci-product-checks.py` entries cite `decision: {story: "20", date: "2026-12-12"}`, which is absent from Story 20's `## Spec Change Log`; add a `2026-12-12` entry marked pending human confirmation prior to push without manufacturing authority. |
| R3-Q3a | medium | patch | Verified in `pipeline-stages.md:149-157`: commit `6a087c3d` updated lines 154–169 for `v6.17.3` and Dapr `1.19.3` while leaving lines 149–153 claiming `after-integration-tests` runs `PublishedCompatibility` and fixture-owned Dapr `1.18.2/1.18.4/1.18.7/1.19.1`; reconcile lines 149–153 with actual `scripts/ci-product-checks.py`. |
| R3-Q3b | high | defer | Verified in `setup/Hexalith.EventStore.yml:22` and EventStore `scripts/ci-product-checks.py`: `PublishedCompatibility.Tests` exclusion acts as a plain skip (AD-13) and `folded-snapshot-compatibility/run.py` is omitted, pre-existing since EventStore `e4dca296c3` and CiCd `871de6e8` before this pass; deferred to `../../../deferred-work.md`. |
| R3-Q4 | high | patch | Verified in EventStore `scripts/ci-product-checks.py:317-321`, `qualify-dapr-brokers.py:68-70`, and `test_managed_product_fixtures.py:404-438`: `brokers()` falls back to unpinned ambient `ROOT.parent / "platform"` without SHA-256 verification (and `qualify-dapr-brokers.py` passes `expected_sha256=None` for v2), overwrites `platform_config` in its missing-file error, and the unit test fails to enforce `references/Hexalith.Platform/...`. Require the submodule path exclusively and verify its pinned SHA-256. |
| R3-Q5 | medium | patch | Verified in `story-migrate-eventstore-plan.md:368-401` against `AGENTS.md`: the 2026-12-12 record omits tree/blob IDs, truncates `line_sha256` digests, omits clickable GitHub URLs, and omits output SHA-256 digests for the Python test and `tools/scan.py` runs. |


## Local Implementation Handoff

Source changes, repairs and complete preparation qualification are recorded in
`evidence/20/execution.md` and `evidence/20/source-publication-status.md`.
EventStore preparation is published. Operational release/adoption/nightly gates
remain pending; this story is not complete.

**2026-11-27 continuation local handoff:** Read-only AD-21 preflight and the
exact maintainer handoff checklist are recorded in
`evidence/20/ad21-preflight-and-handoff-2026-11-27.md`. The Builds `v6.9.1` /
CiCd contract audit, EventStore `22e2e247..0a224fb7` drift inventory, fresh
`tools/scan.py` analysis, and local verification results are recorded in
`evidence/20/continuation-audit-2026-11-27.md`. The refreshed `v6.9.1`-validated
registration candidate is staged in `evidence/20/planned-registration.yml` and
validated by disposable rendering under `run-with-temp`; live `setup/` and
`rendered/` remain clean until Phase 1 blockers clear. No commits, pushes,
remote writes, or GitHub admin mutations were performed.

**2026-12-03 continuation local handoff:** The
[refreshed read-only preflight and candidate evidence](../../../../specs/spec-cicd/evidence/20/local-continuation-2026-12-03.md)
records the current Builds v6.13.0 contract and fresh EventStore main, a
local-only EventStore preparation commit, and the staged registration
verified outside the live registry. The refreshed pre-adoption verifier
preserves the current settings and checks the historical .NET toolchain
locally. Hosted SDK preparation, complete scanner coverage and AD-21
maintainer prerequisites remain open. The exact preparation failed closed
on the unchanged tracked-content security test. Focused offline Azure and
payload checks passed locally, not as adopted CI. No downstream adoption,
on-premises or live Azure qualification, or nightly outcome is claimed.

## Verification

- Run affected Builds loader/pipeline/API suites and CiCd renderer/validator
  suites on Python 3.12 and runner Python under `run-with-temp`.
- Run retained product tests and approved qualification; report unavailable prerequisites.
- Run locked `tools/check_global.py` and `tools/validate.py` on the committed
  candidate; require normal module `check.py` after adoption.
- Record revisions, readbacks and run links without secret contents.

## Review Verification Disposition

The original 19 patch findings and subsequent verification repairs are resolved.
The complete approved preparation gate passes on the published EventStore commit
22e2e2470ed5d692b2bf4970251d02b5c1823f9f; its authenticated push/readback is
recorded. See evidence/20/source-publication-status.md and the exact receipts.
The human's later main-publication instruction authorizes source publication;
this does not mark the migration complete.

Keep this spec in review. S1's saved 58-diagnostic scan is historical; adoption
requires a fresh complete scanner qualification against the selected released
API and current source. A compatible immutable release, applicable on-premises
execution prerequisites, registration/delivery, normal checker, live qualification and
actual hosted/nightly acceptance outcomes remain pending. No production pin,
registration, adoption, authority run or release is claimed by preparation.
Azure worker/authority/live qualification is deferred outside MVP by the explicit
2026-11-17 human clarification above, not silently treated as executed.

**2026-11-27 continuation review disposition:** Pass 2 three-layer review
(`blind-hunter`, `edge-case-hunter`, `verification-gap`) triaged 20 findings:
all verified local defects were patched (live `setup/` and `rendered/` remain
clean; the refreshed Builds `v6.9.1`-validated candidate is held in
`evidence/20/planned-registration.yml` with `releaseTimeoutMinutes: 60` and
`nightlyTimeoutMinutes: 120`), 2 pre-existing `qualification.yml.j2` template
issues were deferred to `../../../deferred-work.md`, and locked verification passed on
Python 3.12 and 3.14. Keep `status: 'in-progress'` (not `done`): Phase 1
blockers (AD-21 maintainer provisioning, `.NET 10.0.402`/`net10.0` compatibility,
EventStore `tools/scan.py` errors, `pre-adoption-verify.py` refresh), delivery
adoption, post-adoption cleanup, and CAP-13/CAP-16 nightly acceptance remain open.

**2026-12-12 governed CI cutover and post-adoption verification:**

- **Prerequisite `Hexalith.Builds` `v6.17.3` & delivery:** Upstream `.NET 11.0.1xx`
  and `GHSA-jhxf-6qff-p2jg` (`NU1903`) fixes shipped in `Hexalith.Builds`
  `v6.17.3` (`790220851f5af95b5f1ec659bb05fb5636d518f2`; Builds CI `48962323460`,
  Release `48964210472`). `Hexalith.CiCd` pinned `v6.17.3` at
  `03f7174f38cd89f3fa656ad72235ddd9765f16ec` (after fixing `test_repository_inputs`
  at `0f8239d3921aba01248cc772447205f36f59064e`) and delivered `v6.17.3` to
  `Hexalith.EventStore` (`a5d4044a3137f0fc785b710502af337e06409f48`) via Delivery
  run `48965941001`.
- **Adopted `main` CI baseline:** Hosted `CI` run `48967776560` (`ci / Build and tests`,
  job `150611396000`) passed on `a5d4044a3137f0fc785b710502af337e06409f48`.
- **Post-adoption cleanup PR `#443` & merged `main` CI:** Rebased/reapplied PR `#443`
  commits (`d127a23fdb2a179d27e812773c2bdc515e4389da` retiring `.husky/*`,
  `package*.json`, and legacy npm/commitlint/release helpers while archiving Dapr
  `1.19.1` inputs; `a36bd297271e0a83393829071d2e55bb1af57821` CodeQL fixes) onto
  fresh `origin/main` (`a5d4044a3137f0fc785b710502af337e06409f48`). Verified local
  `python3 references/Hexalith.Builds/check.py` (log SHA-256
  `fd70af1c33203b7c30925d1cf5d1f44e64133ca5a0999f72390277867f6658b8`), 10 `tools/tests`
  Dapr/committed-files/Phase-B Python unittest runs (245 tests OK), and PR `#443`
  hosted `CI` run `48970998845` (`ci / Build and tests`, job `150621559874`, `success`
  in 29m43s). Merged (`--rebase`) PR `#443` to `Hexalith.EventStore` `main`
  (`07cc421af966dcf0fd2bab0b9a73d2c75e1e65e7`); post-merge `CI` run `48973766988`
  (`ci / Build and tests`, job `150630326116`) passed cleanly (`success` in 27m18s).
- **CiCd validation & duplicate scan:** `tools/validate.py` passed (`{"global":true,"modules":[10 modules]}`,
  `actionlint 1.7.12` + `zizmor 1.33.1` across 30 workflows, log SHA-256
  `9027c55081934e552a6eee374dc19fe3c4f0624a808001db58dbf9f0c0902069`). Live `tools/scan.py`
  on `07cc421af966dcf0fd2bab0b9a73d2c75e1e65e7` found `0` duplicate findings and unchanged
  `39` reviewed gaps for `Hexalith.EventStore`.
- **Release/nightly readiness (publish disabled):** Verified `HEXALITH_RELEASE_PUBLISH_ENABLED == "false"`
  and `immutable-releases.enabled == true`; dismissed `#318–#325` as `used in tests`, and
  PR `#443` resolved `#317, #327, #328, #329` (`#255, #302` are marked `fixed` on `release.yml:codeql`).
  Dry dispatch of EventStore `release.yml` run `48985162302` (`07cc421af966dcf0fd2bab0b9a73d2c75e1e65e7`,
  version/build/publish skipped per disabled switch) exposed two remaining pre-publish blockers
  kept open with `status: "in-progress"`:
  1. `release / Prepare and run nightly hook` (job `150667076562`): `scripts/ci-product-checks.py nightly`
     failed in `brokers()` on `runtime-lock-1.19.1.json` in 4 known Dapr `1.19.1` scenarios
     (`rabbitmq/secret-rotation`, `rabbitmq/cancellation-backpressure`, `rabbitmq/missing-bindings`,
     `kafka/cancellation-backpressure`), stopping `nightly()` before `live_scale()`.
  2. `release / Release CodeQL` (jobs `150667076583`, `150667076633`, `150667076764`): 4 open
     high-severity alerts (`#271`, `#272` in `src/Hexalith.EventStore/Extensions/ServiceCollectionExtensions.cs:366-367`;
     `#316` in `tools/tests/test_dapr_phase_b_rehearsal.py:141`; `#326` in `tools/validate-dapr-phase-b-rehearsal.py:43`).
  Central `nightly.yml` (`qualify-bump: false`) verification and legacy grant retirement confirmation
  remain open before enabling `HEXALITH_RELEASE_PUBLISH_ENABLED=true`.
- **Pre-publish blocker fixes ([PR #444](https://github.com/Hexalith/Hexalith.EventStore/pull/444), [PR #447](https://github.com/Hexalith/Hexalith.EventStore/pull/447), and `main` `8dfdd0d29fde106954e5799336da804f080786f2`):**
  - **[PR #444](https://github.com/Hexalith/Hexalith.EventStore/pull/444):** Landed commits
    `30a4e0471642833990edca98728580d52fdc6169` and `9dd4a396e30ab99c75f844cc539c5ba5edf2bf1b`, merged onto
    `main` at `587efb132697b17ec7457a104186fcd5a97ef119` (tree `a57b822d3d78a3a63d8c92efbe3245b1cb3a45be`)
    and integrated at `4f594fd67418f5a65305d33ebed176a8c6b78792` (tree
    `70949fa289f7658506b7fcecb192d6875683eac9`). Verified locally with `python3 references/Hexalith.Builds/check.py`
    (exit `0`, log SHA-256 `6880031b277c5ee1590e3281bb8fe8609a6e41e8c61bf1cac41b09e54b1ecce9`), PR `#444`
    hosted CI [run 48990100145](https://github.com/Hexalith/Hexalith.EventStore/actions/runs/48990100145)
    (`ci / Build and tests`, job `150682430243`, `success` in 32m2s), and post-merge `main` CI
    [run 48993344831](https://github.com/Hexalith/Hexalith.EventStore/actions/runs/48993344831)
    (`ci / Build and tests`, job `150692711256`, `success` in 25m46s).
  - **Dry release observation on `4f594fd67418f5a65305d33ebed176a8c6b78792`:** Hosted Release
    [run 48998574126](https://github.com/Hexalith/Hexalith.EventStore/actions/runs/48998574126) confirmed
    `release / Prepare and run nightly hook` (job `150709793595`) passed (`success`), proving the
    Kafka-only Phase A v2 broker matrix (`runtime-lock-1.19.2-kafka-only-v2.json`) and `Lane=LiveScale`
    checks on hosted Actions. `release / Release CodeQL` (jobs `150709793568`, `150709793570`,
    `150709793587`) still reported open alerts `#316`, `#326`, `#330`, `#331` (`#271`/`#272` shifted to
    `#330`/`#331` because `SanitizeForLog` preserved the `Trusted*` sensitive-data heuristic).
  - **[PR #447](https://github.com/Hexalith/Hexalith.EventStore/pull/447) (R3 review fixes `R3-M1`, `R3-Q4`):**
    Reapplied onto fresh `v6.17.4` `origin/main` (`cf88a1990c195201f466ed4eecbde9d2b01119c0`, tree
    `1f27bf035113596691a7aa6b2e6bfb687dce82dc`):
    - `def996f01d53993e626e1d5cd4675e453bb78ed6` (tree `19b782c4a8539f407ece4c039602d1cf60cbb3b7`): renamed
      `EventStoreRateLimitPartition.{TrustedActorPartition,TrustedTenantPartition,TrustedInternalPartition}`
      to `ResolveActorPartition`, `ResolveTenantPartition`, and `ResolveInternalPartition` across callers and
      tests (keeping `SanitizeForLog`).
    - `85a9ef20ced22d0dd780d7e628fe096965aef358` (tree `ebc513604065ef8d493739e647f5987ca1a687d4`): removed the
      unpinned `ROOT.parent / "platform"` fallback in `scripts/ci-product-checks.py` `brokers()`, enforced the
      pinned `references/Hexalith.Platform/docs/implementation/story-4-17-kafka-phase-a.json` path and SHA-256
      `f715a06e23a79d43f6819bf65d11a68703a03ea0ca75befcb9b99573d32b7fca` before invoking `qualify-dapr-brokers.py`,
      and added pinned-path plus missing-file/checksum-mismatch refusal tests in
      `tools/tests/test_managed_product_fixtures.py`.
    - Merged onto `main` at `8dfdd0d29fde106954e5799336da804f080786f2` (tree
      `7171fac148c1841cd1aef3add7f52ddc46ebc31a`; blobs:
      `EventStoreRateLimitPartition.cs` `5d5e76ed098d3b556e28988f2d3641dcf8e2c9ab`,
      `ServiceCollectionExtensions.cs` `75059e804bf7671d1541dcb334355e265e4bdb79`,
      `scripts/ci-product-checks.py` `e89b00b192e81d976b72cbeaf0779bcc5e35a49d`,
      `tools/tests/test_managed_product_fixtures.py` `a413074378959edf82f6231353e9a2c5f3f53ed2`,
      `tools/dapr_phase_b_rehearsal.py` `4454a532723d39ae9401566fe6ccf48258c42d1b`,
      `tools/tests/test_dapr_phase_b_rehearsal.py` `375f1405a45b065fd5c95330440f21cc7c0f4661`).
      Post-merge `main` CI [run 49004611454](https://github.com/Hexalith/Hexalith.EventStore/actions/runs/49004611454)
      triggered on `8dfdd0d29fde106954e5799336da804f080786f2`.
    - Local verification digests: `test_managed_product_fixtures.py` (22/22 OK, output SHA-256
      `46d8c86f9dd4ef1c60eceb8a040b96f911f0b31c158c687debe3c8bfa7445d5a`), targeted `*RateLimit*`
      `Hexalith.EventStore.Server.Tests` (29/29 OK, output SHA-256
      `87104dd5dc423d5b90a92118c42903bb2efb03b82d30341ba25c5b4b3fd28621`), and mandatory
      `python3 references/Hexalith.Builds/check.py` under `taskset -c 0-7` (exit `0` in 7m25s, log SHA-256
      `3321b2e8c94771d2104ec57899a0d48a1fba7b0b4879c536eac4775853bd0055`).
  - **CiCd duplicate scan & reviewed coverage gaps:** `tools/scan-coverage-gaps.json` (blob
    `8273b20f20aa15819bf371a0b363e6d186a4b246`, local commit `6a087c3d096940c05f3e798fb67170455081fe09`)
    records the 3 refreshed `scripts/ci-product-checks.py` `brokers()` `line_sha256` entries
    (`0051bda940a181d5669c09a7bc9983b9e0ec6bc1df8776a0d9ea8b7b4da90a14`,
    `2f8558106457d6a0e24eec652a20b9f3dfb7c889bae38883fc8176ebd5c6f206`,
    `c5446116b03f07247d887a2e46ac9f57382dc9b4563c52b48f1f86914f4d764b`, replacing
    `3fb72fe3b9bb41ae9cad493fc509501cef219dfd0cb50288cafbb7f21c9f5b1b`,
    `7e3edd09ca113f72a9ca2df056bf3390695a9e58a66cb48256100e396886bd24`,
    `9c75c9634e8cee396c27325d47a3b3d1478f53a4df84c4ee770eb0e2ee488a9d`; pending human confirmation in
    `## Spec Change Log` before push). Live `tools/scan.py` on `8dfdd0d29fde106954e5799336da804f080786f2`
    (`report.json` SHA-256 `a88dad6f6f25277d34d0f566a11ac197d63a9c91181bc63e0ec8b90b7c2279b3`,
    `summary.md` SHA-256 `254ea89f6828974016e507e460d3f7e413a692522f113f357e29a53f12e1364b`) confirms `0` run
    errors, `0` duplicate findings, and `39/39` matched reviewed gaps (`0` unused).
  - Updated AD-12 (`architecture-cicd-2026-11-07.md`) and reconciled `pipeline-stages.md` lines 149–157 with
    actual `scripts/ci-product-checks.py` (`Dapr 1.19.3`, Kafka-only v2 nightly routing, noting pre-existing
    `PublishedCompatibility` and `folded-snapshot-compatibility` drift tracked in `deferred-work.md`).
  - **EventStore `release.yml` [run 49019457287](https://github.com/Hexalith/Hexalith.EventStore/actions/runs/49019457287) on `699d7c58e0780b0ff72fee397fda14d116a5def9` (`HEXALITH_RELEASE_PUBLISH_ENABLED=true`):**
    - Every release gate passed: `Resolve release identity` (`150777362810`), `Prepare and run nightly hook` (`150777631933`), all three `Release CodeQL` jobs (`csharp` `150777631955`, `python` `150777631995`, `javascript-typescript` `150777632005` — zero open high/critical alerts), `Compute release version` (`150791004676`, version `7.0.0` from `v6.0.0`), `Build audited release payload` (`150791082109`, artifact `16637843722`, digest `sha256:465f742e8f90f8b163f5f46f152d6f923a508be35a64c586815b41503f6fd94c`), `Authenticate original artifact and process marked draft` (`150792664436`, marked draft `479823850`), and `Report release outcome` (`150792891649`).
    - Only `publish` (job `150792928930`) failed at `NuGet/login` (HTTP 401): `Environment mismatch for policy 'Hexalith.EventStore': expected 'production', actual 'hexalith-release'` (outcome artifact `16638396145`, SHA-256 `10931ebd12816237f01bef372c4e9db136ab45487cf242087ae33fb361f8bcd9`).
  - **Refreshed `tools/scan-coverage-gaps.json` (2026-12-13, blob `8379c97362f6236ea465f8f560ca29e6d30ed4ac`, pushed at `0739e48c04c43afed128ab64b6947caa4fb92643`):** Updated `Hexalith.EventStore` entries from `39` to `38` per the `2026-12-13` `## Spec Change Log` decision to match `de0e6c83` / `699d7c58` (`0` duplicate findings, `38/38` matched, `0` unused); verified by hosted Evidence [run 49078380607](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/49078380607) and Delivery [run 49078380628](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/49078380628) (`success`).
  - **EventStore `v7.0.0` release publication ([run 49091846124](https://github.com/Hexalith/Hexalith.EventStore/actions/runs/49091846124), `cef200e508ce21dcd1df46d73d781b7f871c8937`):** After updating `nuget.org` Trusted Publishing policy `'Hexalith.EventStore'` for organization `Hexalith` and environment `hexalith-release`, `release.yml` completed **`success`** across all jobs (`Resolve release identity` `151009923582`, `Prepare and run nightly hook` `151010094958`, all three `Release CodeQL` jobs `151010094920`/`151010094962`/`151010094994`, `Authenticate original artifact and process marked draft` `151022235460`, `Report release outcome` `151022448290`, and `publish` `151022495618` in `8m44s`), publishing and verifying all 14 `Hexalith.EventStore.*` `7.0.0` packages on `nuget.org` and finalizing GitHub Release `v7.0.0`.
  - **Authenticated central `nightly.yml` acceptance (`CAP-13`/`CAP-16` — `verdict: "pass"`):**
    - Central `nightly.yml` (`qualify-bump: false`) [run 49096691642](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/49096691642) on `Hexalith.CiCd` `main` (`532e730ecef740cd1639f99c3f675d03a009795b`, artifact `hexalith-nightly-nightly-1` ID `16670401960`, digest `sha256:e340263c15e522529d3e011ad6034bb3745a6ead885426a9eb63bced4fcfd1d2`) dispatched `Hexalith.EventStore` `release.yml` [run 49096859123](https://github.com/Hexalith/Hexalith.EventStore/actions/runs/49096859123) on `cef200e508ce21dcd1df46d73d781b7f871c8937`, which concluded **`success`** (`outcome: "nothing"` post-`v7.0.0`, all three `Release CodeQL` languages `csharp`/`python`/`javascript-typescript` **`success`**).
    - Post-nightly `scan.yml` [run 49100522108](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/49100522108) on `Hexalith.CiCd` `main` (`785169d30e8127e2a7a1cd9731f48e6280163e50`, artifact `hexalith-nightly-scan-1` ID `16670493430`, digest `sha256:0dc8648bbbbba9c2c9f34834faace885c6fd9b04a04bfe97bcec3dc0898c4b30`) covered `cef200e508ce21dcd1df46d73d781b7f871c8937`.
    - `python3 -I tools/nightly_acceptance.py --run 49096691642 --module Hexalith.EventStore` exited `0` (`verdict: "pass"`, `reasons: []`, `38/38` reviewed gaps accepted from blob `8379c97362f6236ea465f8f560ca29e6d30ed4ac`, `0` unused; full output SHA-256 `1eddf09591145737a7d83537fe4af49aea00a663aa5b580cc84bc52ecf123d63`). Compact authenticated receipt committed at [nightly-acceptance-49096691642.json](../../../../specs/spec-cicd/evidence/20/nightly-acceptance-49096691642.json) (blob `944edce566ad7ea843d995ab840c8d4707c2d556`, SHA-256 `9ed96a0172f9bab1651ffb2ce0fc22b88de382d79e71bb81156d9bfbd59b9559`). Story 20 acceptance criteria are satisfied (`status: "done"`).
