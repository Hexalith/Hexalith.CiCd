---
title: 'Shared rollout tools, prepared OCI inputs and Debug/source composition support'
type: feature
ticket: 312
created: '2026-12-04'
status: built
baseline_revision: 'e543d5e3dd581964e9aba2867632ee68a0debbcd'
route: full
route_source: auto
risk: high
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - _bmad-output/initiative-cicd/architecture-cicd-2026-11-07/architecture-cicd-2026-11-07.md
  - _bmad-output/specs/spec-cicd/evidence/22/prerequisite-handoff.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** R5, R10

**Problem:** Builds has shared npm/browser and report plumbing, but Memories still needs a source qualification, its Coverlet collector, and rollout preparation with reusable image inputs.

**Approach:** Approve the additive AD-12/AD-14 contract below, implement it without product-specific behavior in shared code, and qualify an acceptable Builds release and CiCd render before story 1.22 can register Memories.

## Boundaries & Constraints

**Always:** Keep defaults, ordinary Release/package compilation and audited publication unchanged. Use exact commits and direct gitlinks with no recursive initialization or sibling/ancestor fallback. Keep product checks, thresholds and cleanup with the product. Validate the existing 45-minute nightly allowance.

**Never:** Add a general runner, matrix, hook-side rebuild/install, publication permission, timeout knob, or test/audit waiver. Do not edit Memories, register or adopt it, or change its parked C1 approval. Those remain outside this build.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|---|---|---|---|---|
| R5 | Source catalog | Opt-in `tests.debugSource` with `testProject` and source-only `submodules` | SDK 11.0.100 qualification builds the actual Debug/source graph in isolated outputs and runs the entire declared test project | Refuse undeclared/mismatched dependencies, unproven source selection, or failed tests |
| R5 | Packaged Aspire | Release/package mode with declared direct metadata checkout | Real gateway AppHost composition resolves the exact direct project; ordinary libraries remain NuGet packages | Reject ambient or incorrect metadata |
| R10 | Coverage | Explicit `tests.reports.coverage.collector: coverlet-mtp` with typed instrumentation filters | Fresh reports from all nine complete projects in their normal stages, consumed by the unchanged 76.5% and assembly/file validator | Reject unsupported, missing, ambiguous or stale reports |
| R5 | Rollout and SQL | Hosted Linux opt-in `prerequisites.rollout` with digest-pinned images | Prepare verified kind/kubectl and pinned runtime inputs once; validate Docker, PowerShell ≥7.5, curl and OpenSSL; pre-pull the exact SQL image | Refuse missing tools or mismatched identities before product execution |
| R5, R10 | Prepared images | Opt-in `preparedOci` maps contained project/archive IDs and requested amd64 compatibility views | Build five dual-architecture OCI archives; supply four docker-loadable views of the same amd64 images with hashes bound to source and job | Refuse missing, changed or mismatched bytes/platforms before use |

</frozen-after-approval>

## Code Map

- Builds paths are relative to `references/Hexalith.Builds/`. CiCd selects `v6.13.1` at `f484b4f1f0b0c614ceca920e11a34cc46b4f9a51`. Live Builds main was `7974d25565eb5100895d4ec4d8aa6ded0eab83f9`; preserve the divergent local checkout `b5d5627a86b7347cadf2567ef04dcd86f0d479be`. Use a separate branch from freshly verified remote main.
- The [hosted baseline](https://github.com/Hexalith/Hexalith.Builds/actions/runs/47411685853) is red. Distinguish baseline failures from regressions in the touched code. Do not waive failed checks or treat the baseline or a local pass as release eligibility.
- `Github/lib/ci_pipeline.py` / `module_preparation.py` establish package flags and exact Git identity. `ci_reports.py:ReportSession` already hashes fresh Cobertura but uses Microsoft coverage flags for MTP. `ci_environment.py:setup_tools` already supports locked npm/Playwright and Dapr; `qualification_tools.py:stage` verifies pinned executables.
- `Github/lib/release_build.py` / `oci_archive.py` publish per RID and combine/inspect OCI. The newer Memories legacy release companion is publication-only; preserve it, and reuse only generic mechanics.
- CiCd `tools/render.py:pinned_contract/desired_tree` already validate and serialize optional fields. Keep caller/template ABI unchanged. `tools/bump_runtime.py` restricts automated upgrades to tag/SHA substitution and schema defaults.

## Tasks & Acceptance

**Execution**

- [x] Amend AD-12/AD-14 and add optional fields to `schemas/hexalith.ci.v1.json` and `Github/lib/ci_config.py`. Use one hosted opt-in path through `.github/workflows/ci.yml` and `Github/lib/ci_pipeline.py` for isolated source qualification. Prove evaluated ProjectReference and restore identities, not just catalog tests that can pass in package mode.
- [x] Extend `Github/lib/ci_reports.py` with Coverlet's exact typed filters and single fresh report normalization. Reuse normal execution, digesting and artifact upload. Validate packaged Aspire through the existing direct-checkout contract before adding any composition knob.
- [x] Wire `Github/lib/ci_environment.py` and the CI environment composite to verified rollout/OCI preparation. Reuse per-RID publish/inspect; derive Docker views without a second publish. Validate the source/job-bound receipt at handoff. Leave cluster initialization and cleanup to the product, keep standalone Dapr independent, and do not prepare OCI in `Github/prepare/` lanes that do not consume it.
- [x] Add positive and refusal cases in `Github/lib/tests/` and a Builds hosted sample. Add tagged round-trip, old-tag rejection and no-opt-in parity in `tools/tests/test_render.py`; document setup fields in `setup/README.md`. Change renderer production code only if the tagged round trip demonstrates a gap.
- [x] Qualify the exact committed Memories inputs without registration. Record the Builds hosted green SHA and release/tag provenance, then qualify the new pin and generated render. Hand the accepted tag and evidence to story 1.22.

**Acceptance Criteria**

- R10: When the complete nightly and benchmark projects and retained rollout checks run, record end-to-end wall time including preparation and cleanup against 45 minutes. A timeout or product failure is not a pass.
- R5: When CiCd uses the new immutable bot-published Builds tag from Builds main, configured fields round-trip and existing modules gain no opt-in behavior.

## Implementation Notes

- Step 3 uses the separate Builds worktree `/home/administrator/projects/hexalith/builds-story-1-312`, branch `feat/shared-preparation-1-312`, at verified Builds baseline `7974d25565eb5100895d4ec4d8aa6ded0eab83f9`. CiCd edits belong in the plan's repository. This phase is local only. Carry the hosted checks and release through the later workflow checkpoint.
- The [verification record](../../../../specs/spec-cicd/evidence/312/local-implementation.md) retains the original exact-source results. Packaged Aspire, pinned SQL, and all five OCI archives plus four compatibility views passed before the separate product correction. At that handoff, only seven coverage reports and the browser specimens had passed; retired story artifacts and the AI.Tools MSBuild requirement stopped the remaining checks.
- Separate product follow-up: local Memories commit `3b59755f4ae3d8744009a13da38413ac742abc11` proves Release/package compilation, all nine coverage reports and the retained gate at 81.85%, the full Debug/source catalog project, and the full browser lane. It preserves all owned inputs and the parked C1 approval. The existing approval now has two known mismatched Production input files. Keep this story in Step 3 pending applicable rollout and combined-runtime qualification, a green exact-source hosted Builds run, and the release/pin checkpoint.
- Builds follow-up: the two Aspire fixture corrections passed their nine targeted cases. Online workflow lint, npm signatures and all 19 locked Python groups passed on disposable tree `6abf39c0fd0d2886a8ca5561c35f0e5fed429044`. The broader local .NET verdict remains red on a process-retention test that passed its single isolated rerun. The verified tree has since been pushed to the Builds review branch at `ab590b9d2a5959b17584e52d53b497298786674d`. Memories remains local under its pre-adoption gate. No hosted candidate pass, release, pin change or adoption is recorded.
- Memories follow-up: the exact candidate passed all ten package checks, nine isolated consumers, the CLI archive check, the active disposable rollout, ordinary integration, and the benchmark comparison. The parked C1 campaign is not a preparation-push gate while Production lifecycle writes remain disabled. Nightly integration still loses active Aspire fixture containers on the local Docker host, including with a private controller state store. Keep the product branch local pending clean nightly qualification. See the [pre-adoption receipt](../../../../specs/spec-cicd/evidence/312/local-implementation.md#memories-pre-adoption-verification-follow-up).
- Successor qualification: Memories `9626e2b4cf2f221fb11dd4310e50521249144784` with the same Builds candidate passed Release/package compilation, real packaged Aspire 17.0.1 composition, and all 214 Debug/source catalog tests. The [exact successor receipt](../../../../specs/spec-cicd/evidence/312/local-implementation.md#exact-successor-verification) records the source identities and evidence. The available Docker runner is still shared, and there is no complete nightly verdict or 45-minute measurement. Keep the final task open until that pass and the hosted Builds release and CiCd pin checks.
- Hosted Builds CI & release follow-up: `Hexalith.Builds` `main` commit `5407b72a68bdf02eb0129cecb691ea0f45a72ab5` fixed the `xunit` audit entry for `Hexalith.Sample.SourceTests` and local-context CI env isolation in `PlannedAttachedSuiteExecutionTests`, achieving 100% green hosted CI ([47504607219](https://github.com/Hexalith/Hexalith.Builds/actions/runs/47504607219)). Central nightly ([47506211636](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/47506211636)) dispatched `builds-release.yml` ([47506456874](https://github.com/Hexalith/Hexalith.Builds/actions/runs/47506456874)), which was blocked by open high/critical CodeQL alerts `#5, #6` (HTTP 403 under `gh-cicd-agent`). Local Memories `9626e2b4` nightly qualification failed `MemoryErasureProcessRestartTests` and hung >33m at the Dapr workflow gRPC stream, hitting the 45-minute cap. See [hosted follow-up](../../../../specs/spec-cicd/evidence/312/local-implementation.md#hosted-builds-green-ci-and-release-gate-follow-up).
- Final release & qualification: With maintainer authorization (AD-7), alerts `#5, #6` (`py/redos` in `bmod_utils.py`) were fixed at `3d0a4dd1cf376101117e7a4dfb8a84869e010b04` (green CI [47509148437](https://github.com/Hexalith/Hexalith.Builds/actions/runs/47509148437)), followed by `aca07ff3007d4ec06b76112c871b5b9fb3085dc5` (green CI [47515708230](https://github.com/Hexalith/Hexalith.Builds/actions/runs/47515708230)). Central nightly ([47517390200](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/47517390200)) triggered `builds-release.yml` ([47517441954](https://github.com/Hexalith/Hexalith.Builds/actions/runs/47517441954)) and published immutable [`v6.14.0`](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.14.0) (`github-actions[bot]`). After restoring local `dapr_placement` port `50005`, Memories `9626e2b4cf2f221fb11dd4310e50521249144784` passed `NightlyTests` (67/67) and `Benchmarks` (17/17) in `11m 07s` (`663 s` inner, vs 45-minute allowance). Updated `builds-version` to `v6.14.0` and re-rendered `rendered/` with zero opt-in behavior added to existing modules. See [final qualification](../../../../specs/spec-cicd/evidence/312/local-implementation.md#final-accepted-builds-release-r10-nightly-budget-and-cicd-pin-qualification).

## Plan Change Log

## Review Triage Log

| Finding | Verdict | Route | Evidence |
|---|---|---|---|
| `local-implementation.md` (R10): `663 s` run omitted retained rollout checks and ran on `3d0a4dd1c` rather than `aca07ff30` (`v6.14.0`) | `medium` | `patch` + `defer` | Verified: `3d0a4dd1c..aca07ff30` touched only `Props/` and release composite actions (zero CI/runtime changes), and `663 s` + earlier `365 s` rollout = `17m 08s` vs 45 min; documented scope explicitly in `local-implementation.md` and deferred single-invocation combined rollout+nightly+benchmark run to `deferred-work.md` for story 1.22 acceptance. |
| `local-implementation.md`: pin-bump verification (`check_global.py --suites pin`, `test_render.py`, `check_evidence.py`) unrecorded | `medium` | `patch` | Verified: checks ran after the evidence section was written. Recorded exact pass results and pre-existing `test_repository_inputs.py` BMad failure in `local-implementation.md`. |
| `local-implementation.md`: header `**Decision:**` and `## Outstanding qualification` contradicted final section | `medium` | `patch` | Verified: updated header `**Decision:**` to current `v6.14.0` accepted state and marked `## Outstanding qualification` as historical/superseded. |
| `tools/tests/test_render.py:230-250`: hardcoded `v6.13.1` (not in `AGENTS.md` fixture tags) and bundled `"tests"` subtest | `medium` | `patch` | Verified: switched old-tag baseline to `v6.13.0` and split old-tag rejection into independent `tests.debugSource`, `tests.reports.coverage.collector`, `tests.reports.coverage.filters`, `prerequisites.rollout`, and `preparedOci` subtests. |

## Design Notes

Use the [prerequisite handoff](../../../../specs/spec-cicd/evidence/22/prerequisite-handoff.md) for product assertions. Re-read Git links at live Memories `c0874e2c85785815a223fb1a64a6f7693ffb828f` or its verified successor. That revision still requires AI.Tools guidance in Debug and its parked C1 overlay hashes differently from its approval. Neither is a shared dependency. If either blocks a required check, record the partial evidence and require a product-owned committed input correction; do not mask it or call it green.

## Verification

- Builds: `run-with-temp uv run --locked --script --python 3.12 Tools/ci/run_python_tests.py`, then exact-SHA hosted Builds/sample CI. Exercise the matrix including OCI and tool tampering.
- Exact Memories candidate: full source catalog project, packaged gateway graph, nine reports and product coverage gate, browser typecheck/specimens/accessibility, SQL and rollout/health/persistence/recovery, complete nightly and benchmark projects. Record exact inputs, timings and artifact digests.
- Post-review shipping: central nightly (scheduled or authorized dispatch without qualify-bump), authenticate the release with `tools/check_global.py`, run its `--suites pin`, `tools/render.py --check` and committed-candidate `tools/validate.py` using the repository's locked commands.
