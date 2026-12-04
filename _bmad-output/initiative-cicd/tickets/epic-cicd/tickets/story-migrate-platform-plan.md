---
title: '26: Migrate Platform'
type: "chore"
created: '2026-11-16'
status: "in-progress"
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 'f95d46357e5378f2ed8a3da186fb4a543dc7b7ff'
context:
  - '{project-root}/_bmad-output/specs/spec-cicd/evidence/26/investigation.md'
ticket: 26
v6_key: "26"
baseline_revision: "f95d46357e5378f2ed8a3da186fb4a543dc7b7ff"
---

## Migrated acceptance contract

Ticket requirement trace — R16. This is the v7 mapping of the original scope, not new verification evidence.

Move Platform onto the shared pipelines, replacing its tuple CI preflight (R16). Its local checkout is stale, so read its current workflows from GitHub first.

Original v6 acceptance and handoff (story 26)

Update the submodule pointer first; the local checkout is stale. Check the AD-21 maintainer preconditions, including the hexalith-release environment with this module's own Zot push identity and a nuget.org policy scoped to its package IDs, added beside the existing one. Product-side changes (custom actions, gate-rule deletions, deleting module NuGet audit waivers and a tool-only root package.json, its lockfile and .husky/) go in references/Hexalith.Platform with the module-agent token; never edit owned files there. A CiCd agent adds the waivers to Builds' Props/, and adoption waits for a builds-version that contains them. Then commit submodule + setup file + render here; delivery adopts the module. Right after adoption, the maintainer turns on immutable releases, deletes the other nuget.org policies, and removes the repo from the legacy org secrets, the NUGET_API_KEY scope, and the legacy Zot push.


<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Platform's tuple, compatibility and publication workflows bypass
shared CI/CD. Adoption must preserve product qualification and signed producer
dependencies without retaining workflow/story gates.

**Approach:** Follow AD-21: provision, prepare product changes, register/render,
adopt through App delivery, then verify green CI and the next central nightly.

**Human decisions, 2026-11-16:**

- Before adoption only, approve Platform preparation pushes after exact-revision
  package-mode builds/tests, compatibility/package checks, policy/commit
  validation and owned byte/mode/gitlink preservation. Save results and rerun
  after changes. The exception ends at adoption; product failures still block.
- Retire the spent broker candidate-02 workflow through delivery. Preserve its
  tools, assertions, inputs, evidence and unresolved failures. No successor
  dispatch, recurring release gate or production eligibility is approved.
- Ship missing shared capabilities separately under
  `../../../../implementation-artifacts/prerequisite-26-platform-build-preparation.md`. Reuse story 16 and existing
  build/publication interfaces; add only demonstrated gaps. Adoption waits for
  a qualified acceptable shared release.

## Boundaries & Constraints

**Always:** Preserve SDK 11.0.100, package-mode CI, assertions, six CatalogBuilder
SDK cases and distinct Composition cohorts. Authenticate producer assemblies
before evaluation. Use module-agent for product writes, CiCd-agent for
CiCd/Builds and command-local maintainer access for administration. Preserve
foreign/concurrent work; use run-with-temp for disposable jobs.

**Never:** Directly edit owned Platform content, initialize nested submodules,
invent producer/catalog identities, weaken audits/tests, hide builds/setup in
hooks, publish from hooks, or revoke legacy access before adoption. Retain real
security upgrades. After adoption require the standard checker before pushes.

## I/O & Edge-Case Matrix

| State | Required behavior |
| --- | --- |
| Missing prerequisite, unavailable shared capability or denied read | Block adoption; distinguish absence from unverified access. |
| Wrong producer, altered archive or changed catalog/cohort | Fail before evaluation; no foreign-source fallback or relabeling. |
| Genuine product failure | Fix product with assertions retained. |
| Adoption and nightly | Verify exact delivery/perimeter; accept authenticated success or nothing-to-release. |

</frozen-after-approval>

## Code Map

- `../../../../implementation-artifacts/prerequisite-26-platform-build-preparation.md` beside this spec: separate
  scope, reuse rules and release acceptance required before adoption.
- `evidence/26/{investigation.md,source-inventory.json,preflight.json,package-inventory.json}`
  under `_bmad-output/specs/spec-cicd/`: full identities, gate inventory,
  authenticated settings, exact capability gaps and bootstrap failure.
- Platform `Directory.Build.{props,targets}`, `eng/{builds-tuple.json,prepare_builds_artifacts.py,run_tuple_ci.py}`:
  signed producer assembly preparation; preserve reference refusal and cohorts.
- Platform `Hexalith.Platform.slnx`, `tests/catalog-builder/verify_*.py`,
  `eng/test-extension-release/`, fixture/Identity `.csproj` and
  `eng/HistoricalPackageSecurity.props`: product coverage, package selection,
  payload/signature controls and secure versions. Companion identifies deletions.
- CiCd `setup/README.md`, `tools/{render,validate}.py`, `templates/`, `rendered/`:
  reuse registration/delivery and released Builds schemas/readers.

## Tasks & Acceptance

**Execution:**

- [ ] `evidence/26/` — verify/provision AD-21 prerequisites in order; retain
  sanitized before/after settings and exact access failures. Verify NuGet policy,
  module-only Zot ACL and App selection; inventory legacy cleanup targets.
- [ ] `../../../../implementation-artifacts/prerequisite-26-platform-build-preparation.md` — require verified released
  support before dependent preparation/adoption. Record its exact tag/source;
  story 26 consumes that release and does not implement the shared prerequisite.
- [ ] Platform inventory-listed test files, `eng/source-release/`, root npm
  files — remove obsolete CI/story/YAML tooling and split mixed controls to
  retain package/readiness assertions. Preserve owned release configuration for
  delivery's deletion. No tracked husky or active audit waiver was found.
- [ ] Platform solution/projects, product runners and
  `.github/actions/{after-unit-tests,after-integration-tests,nightly}/action.yml`
  as needed — classify tests, route cohorts through shared builds, enable needed
  environment/hooks and preserve source-mode behavior. Keep the spent broker
  qualification outside release gates and retain its open product work.
- [ ] Platform fixture/Identity `.csproj`, archive verifiers and
  `eng/HistoricalPackageSecurity.props` — explicitly enroll only intended
  TestExtension publication, prevent accidental Identity publication, retain
  signed SDK/source/declaration checks and security remediations. Release any
  newly discovered justified waivers in central Builds before adoption.
- [ ] `builds-version`, `setup/Hexalith.Platform.yml`, Platform gitlink and
  `rendered/Hexalith.Platform/` plus its perimeter — after verified preparation
  reaches main, register released prerequisites and render together; validate
  the committed candidate before pushing.
- [ ] `evidence/26/` — authenticate App adoption and foreign-content preservation;
  enable immutable releases and retire verified legacy policies/grants/identities
  immediately. Observe adopted CI, normal checker and next nightly.

**Acceptance Criteria:**

- Given adopted Platform, when shared CI runs, then all retained product cohorts
  pass without workflow/story gates or foreign-source compilation.
- Given a central Builds bump, when Platform prepares, then the active catalog
  and genuine producer/cohort identities remain separately verified.
- Given a releasable Platform revision, when central nightly publishes, then
  only intended packages use qualified original artifacts and public signatures
  are verified; normal pushes do not publish.
- Given successful App adoption, when cleanup and a nightly run (CAP-13) after adoption
  finish, then the owned perimeter is correct, CI is green and CAP-16 is met.

## Implementation Notes

Current bmad-build implementation step permits local work only: no pushes or
remote operations. Preserve the pre-existing dirty CiCd tree and concurrent
module work. Establish prerequisite availability from local release evidence;
do not implement the separately scoped shared prerequisite in this story.

Local prerequisite assessment, 2026-11-16:
[`evidence/26/local-readiness.md`](../../../../specs/spec-cicd/evidence/26/local-readiness.md)
records the exact selected `v6.0.6` contract, which lacks the required shared
preparation; newer local Builds source is untagged. The renderer check passed,
the Platform normal checker exited 2 because its nested executable is absent,
and all 29,700 tracked Platform entries and nested initialization states were
preserved. No dependent preparation, registration or remote operation ran;
all execution tasks and migration acceptance remain outstanding pending the
separate qualified shared release.

The separately approved prerequisite source has now been implemented and
reviewed under [its own spec](../../../../implementation-artifacts/spec-26-platform-shared-build-preparation.md).
Shared support and its failure paths passed local qualification; the
[final packet](../../../../specs/spec-cicd/evidence/26/final-verification/results.json)
records the results. Story 26 still awaits the acceptable shared release and
genuine Platform qualification. Its seven migration tasks remain open; no
Platform product change, registration, adoption or CAP-16 claim was made here.

## Spec Change Log

- 2026-11-18 — Human approved the [on-demand nightly sprint change](../../../sprint-change-proposal-2026-11-18-on-demand-nightly/sprint-change-proposal-2026-11-18-on-demand-nightly.md) (section 4.5): a nightly run on `main`, scheduled or dispatched with `qualify-bump` false, satisfies this story's nightly criterion, judged on this module's own rows (CAP-13, CAP-16). Reworded the scheduled-night lines; no other constraint changed.
- 2026-11-27 — Aligned the non-frozen `## Verification` bullet (lines 168–169) with CAP-13, CAP-16 and AD-21 step 4 (scheduled `nightly.yml` or authorized `workflow_dispatch` with `qualify-bump` false), per [readiness-concerns sprint change proposal](../../../sprint-change-proposal-2026-11-27-readiness-concerns/sprint-change-proposal-2026-11-27-readiness-concerns.md). Frozen intent unchanged.

## Review Triage Log

## Design Notes

The gitlink already equals fresh main. Source releases need no auxiliary assets.
Released v6.0.6 lacks preparation/cohort support; late hooks cannot fix it.
Settings, pushes, delivery, credential revocation and publication are external
effects; none has run.

## Verification

- Use the approved pre-adoption verification path for exact preparation
  revisions; after adoption run `python3 references/Hexalith.Builds/check.py`.
- Retain package-mode SDK/cohort, native fixture, payload/signature, compatibility
  and genuine product checks; run meaningful shared regressions for new APIs.
- Run `run-with-temp uv run --locked --script tools/render.py --check` and
  committed-candidate `tools/validate.py`; require global and Platform verdicts.
- Inspect authenticated delivery report, accepted/pushed full revisions,
  perimeter/preservation, adopted CI and Platform's own CAP-13/CAP-16 nightly
  outcome from a central `nightly.yml` run started after adoption on `main`
  (scheduled or authorized `workflow_dispatch` with `qualify-bump` false).
