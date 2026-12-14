---
title: '21: Migrate Parties'
type: "chore"
created: '2026-11-16'
status: "in-progress"
route: 'dispatch'
baseline_commit: '94b335c7483ba8fe76ad44de46ee3512017c9a11'
review_loop_iteration: 0
context: []
ticket: 21
v6_key: "21"
baseline_revision: "94b335c7483ba8fe76ad44de46ee3512017c9a11"
---

Derived from the unchanged, published [v6 approval record](../../../../implementation-artifacts/spec-21-migrate-parties.md). The original approval remains authoritative.

## Migrated acceptance contract

Ticket requirement trace — R10, R16. This is the v7 mapping of the original scope, not new verification evidence.

Move Parties off domain-ci v2, deleting rc-gate, the startup diagnostics, and the story-named jobs, and classifying its two CI-owner gates (R10, R16). It has 11 YAML-asserting tests to delete.

Original v6 acceptance and handoff (story 21)

Wait for story 31-1 (prerequisite-21-native-build-reuse.md) to ship in an acceptable Builds release before enabling package-mode native hooks, registering or adopting Parties. Check the AD-21 maintainer preconditions first, including the hexalith-release environment with this module's own Zot push identity and a nuget.org policy scoped to its package IDs, added beside the existing one. Product-side changes (custom actions, gate-rule deletions, deleting module NuGet audit waivers and a tool-only root package.json, its lockfile and .husky/) go in references/Hexalith.Parties with the module-agent token; never edit owned files there. A CiCd agent adds the waivers to Builds' Props/, and adoption waits for a builds-version that contains them. Then commit submodule + setup file + render here; delivery adopts the module. Right after adoption, the maintainer turns on immutable releases, deletes the other nuget.org policies, and removes the repo from the legacy org secrets, the NUGET_API_KEY scope, and the legacy Zot push.


<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Parties uses domain-ci v2 and obsolete CI-owner, startup and story gates mixed with real product qualification.

**Approach:** Follow AD-21 preparation, registration/render and App adoption. Preserve product coverage and three container identities; completion requires green shared CI and the next central nightly outcome.

## Boundaries & Constraints

**Always:** Module-agent for product writes; CiCd-agent for CiCd/Builds; command-local maintainer for administration. Preserve SDK 11.0.100, package-mode libraries, runtime cleanup and foreign content. Complete maintainer prerequisites and respect pilot acceptance/migration order before adoption.

**Never:** Directly edit Parties' owned perimeter, initialize nested submodules, weaken tests/audits/provenance, add skip markers, switch credentials after refusals, or revoke legacy publishing before adoption. Require the normal checker after adoption.

**Human decisions, 2026-11-16:**

- Approve a Parties-only pre-adoption checker substitute: fresh-main standalone source, package-mode build and retained product tests, released guard audit/action lint, pinned exact-message commitlint and byte/mode/gitlink proof that owned portions are unchanged. Record successful exact-input evidence for every preparation push. This exception ends at App adoption.
- Allow explicitly declared, gitlink-pinned runtime executable/composition source dependencies, including required helpers, while ordinary library dependencies remain packages. Preserve all native scenarios; this is no general source-build permission.
- Preserve publisher-time provenance. Ship generic frozen-created support separately in Builds, as recorded in `../../../../implementation-artifacts/prerequisite-21-frozen-release-timestamp.md`; block adoption until it is verified, released and available through the selected Builds pin.

**Human decision, 2026-12-04 (superseded 2026-12-12):** EventStore 5.8.0 with its matching package cohort is the only Story 21 qualification lane. Do not schedule or rerun older-version tests for this story. This changes qualification scope, not product compatibility or published support.

**Human decisions, 2026-12-12:**

- Update Story 21's qualification lane to the active Builds `v6.17.x` (`EventStore 6.0.0` with its matching package cohort; currently `v6.17.4` on `origin/main`), superseding the 2026-12-04 EventStore `5.8.0` lane. This changes qualification scope, not product compatibility or published support.
- Preserve Parties tag `v1.2.0` (`cdd72b1d4a73013b04e909b5e3d82b59e61386d1`, published on NuGet.org) and create a matching GitHub Release for `v1.2.0` before enabling the `v*` ruleset and immutable releases.
- Adopt `Hexalith.FrontComposer` (Story 24) and `Hexalith.Tenants` (Story 23) under `docs/ordered-module-adoption.md` (`EventStore -> FrontComposer -> Tenants`), without blocking `Hexalith.Parties` (Story 21) on Story 23 once Parties' AD-21 preconditions and a tagged `Hexalith.Platform` release matching the active `v6.17.x` cohort are ready. Unblock `Hexalith.Platform` via a minimal tuple-lock refresh and tagged release rather than waiting for Story 26 (`Platform` CI/CD migration).

## I/O & Edge-Case Matrix

| State | Behavior |
| --- | --- |
| Preconditions and qualification pass | Register/render; authenticate App adoption |
| Missing prerequisite or refused read | Block dependent work; distinguish absence from unverified access |
| Mixed CI/product test | Remove CI assertions; preserve product behavior |
| No releasable change | Accept authenticated nightly “nothing to release” |

</frozen-after-approval>

## Code Map

- Current preparation and exact-input verification: [implementation handoff](../../../../specs/spec-cicd/evidence/21/implementation-handoff.md), [accepted local verification](../../../../specs/spec-cicd/evidence/21/accepted-local-verification.json), and [dispositions](../../../../specs/spec-cicd/evidence/21/preparation-dispositions.md). Consult these before the earlier planning investigation. Story `31-1` ([native build reuse prerequisite](../../../../implementation-artifacts/prerequisite-21-native-build-reuse.md)) and the owner-emission boundary evidence record the remaining shared interfaces.
- `evidence/21/code-investigation.md`, `planning-preflight.json`, `pre-adoption-check.json` under `_bmad-output/specs/spec-cicd/`: exact revisions, gate inventory, dependencies and observed failures; read for implementation.
- Parties `Hexalith.Parties.Standalone.slnx`, `Directory.Build.{props,targets}`, `Directory.Packages.props`: graph/cohort and container provenance; three native suites currently have obsolete build exclusions.
- Parties `tests/Hexalith.Parties.Ci.Tests/`, `tests/ci-lifecycle/`, `scripts/`: mixed workflow/controller assertions and product runtime/package/asset checks; retain product coverage per inventory.
- Builds `Github/lib/{ci_pipeline,release_build}.py`, `Github/release-build/action.yml`: existing MTP/classifier and source/version release interface; no frozen-created input.
- CiCd `setup/README.md`, `tools/{render,validate}.py`, `templates/`, `rendered/`: existing registration, validation and delivery interfaces.

## Tasks & Acceptance

**Execution:**
- [ ] `evidence/21/` — verify/provision AD-21 App selection, stale CodeQL/release state, exact rulesets, main-only release environment, Parties-only Zot identity, scoped NuGet policy and org grants. Keep exact-true switch/90-day retention; create a matching GitHub Release for `v1.2.0` (preserving tag `cdd72b1d4a73013b04e909b5e3d82b59e61386d1`) before enabling `v*` ruleset and immutable releases. Resolve unreadable installation selection through maintainer UI/readback.
- [ ] Parties `tests/Hexalith.Parties.Ci.Tests/`, `tests/ci-lifecycle/`, obsolete controller scripts, root `package.json`/lock and active docs — remove CI/agent/story/YAML gates and tool-only manifests; preserve mixed product assertions and `tests/e2e` tooling. Delivery alone replaces all eight legacy workflows. Record both owner-gate dispositions; historical eleven-test count is stale.
- [ ] Parties standalone solution, native test projects, Admin UI test host and `scripts/{prepare-aspire-runtime-hosts,prepare-ci-package-dependencies,verify-catalog-runtime,verify-public-package-integration}.*` — implement the approved graph boundary. Build declared runtime owners once, reuse outputs, and preserve native authentication, persistence and cleanup. Include published Aspire assets in the graph. Qualify only the active Builds `v6.17.x` (`EventStore 6.0.0`) matching package cohort, including all three prepared native profiles, real attachment and cleanup. Remove obsolete build exclusions and old CI receipts.
- [ ] Parties `.github/actions/{after-unit-tests,after-integration-tests}/action.yml` and retained test projects — route all product suites exactly once; explicitly classify lifecycle tests as integration and separate environment-sensitive general tests. Preserve browser/accessibility, declaration, package and native checks with shared Dapr/browser/registry setup.
- [ ] Parties `Directory.Build.targets`, `src/Hexalith.Parties{,.Mcp,.UI}/*.csproj` — enroll all existing container identities and adapt shared source/version/created metadata with strict provenance. Require `../../../../implementation-artifacts/prerequisite-21-frozen-release-timestamp.md` to ship separately before adoption. No audit waiver was found; transfer none without evidence.
- [ ] `setup/Hexalith.Parties.yml`, `references/Hexalith.Parties`, `rendered/Hexalith.Parties/`, `rendered/Hexalith.Parties.perimeter.json` — register the verified remote product revision, standalone solution, hooks, environment and direct dependencies; commit registration/render together only after prerequisites.
- [ ] `evidence/21/` — verify candidate/App adoption and foreign-content preservation; immediately enable immutable releases and remove only scoped legacy policies/credential grants. Authenticate green CI, normal local checker and next nightly publication or valid no-release result.

**Acceptance Criteria:**
- Given adopted Parties, when shared CI runs, then every retained product suite executes successfully without CI/story/YAML gates or repeated hook builds.
- Given a releasable revision, when central nightly publishes, then packages and all three images retain exact source/version and the approved common timestamp.
- Given adoption, when cleanup and a nightly run (CAP-13) after adoption finish, then scoped publishing and green CI satisfy CAP-16.

## Implementation Notes

- 2026-11-16: A concurrent local-only build run started from CiCd `ec481fd50b280e2d41f9baecbd03945c833e4538` and Parties `a575021fc97a8eda664711089270b60f5e570ded`. It later discovered the separate published preparation recorded below. Its [older candidate and verification](../../../../specs/spec-cicd/evidence/21/preparation-a575-session-report.md) are retained separately. The checkout is clean at the published preparation, with the older changes preserved in a patch and named stash; see [preservation proof](../../../../specs/spec-cicd/evidence/21/preparation-a575-checkout-preservation.json). The canonical baseline above is preserved and full story acceptance remains incomplete.
- 2026-11-16: This bmad-build execution is local only: no push or remote operations, per the implementation workflow. Preserve pre-existing staged, unstaged and submodule changes. Remote freshness, administration, publication and adoption remain incomplete until an authorized execution can verify them. Shared frozen-created support remains a separate prerequisite.
- 2026-11-16: The human approved the complete spec and requested stopping before implementation. The approved intent is frozen; shared timestamp support remains a separate adoption prerequisite.
- 2026-11-16: Resumed in `/home/administrator/projects/hexalith/cicd-build-21` from freshly fetched main. The implementation phase permits local edits and verification only, with no pushes or remote operations. Complete independent product preparation while keeping prerequisite, delivery and nightly acceptance explicitly pending. Parties is on `build/21-product-preparation` at freshly fetched `a575021fc97a8eda664711089270b60f5e570ded`; only direct CiCd submodules are initialized.
- 2026-11-16: Local preparation removes obsolete gates, retains product observation checks, declares runtime artifacts, separates five live-runtime classes, and adapts container source/version identity. The complete Release build and thirteen prebuilt preparation records pass. Complete retained Ci.Tests passes 421 cases serially; complete general unit tests pass 2,800 cases; both report zero errors/failures/skips. Exact inputs, layered verification and earlier failures are preserved in the linked handoff. No commit, push, registration or adoption occurred.
- 2026-11-19: Historical human decision, superseded for Story 21 qualification on 2026-12-04: qualify EventStore 5.3.0 and 5.3.1 early as standalone preparation.
  - **Why:** ChatBot runs all owner children on one EventStore version, and Tenants requires 5.3.0 or 5.3.1. Parties `Directory.Build.targets` enables its catalog API, query selectors, catalog hosts and cancellable projections only through 5.1.1. The lists are at lines 6, 11, 15 and 35 of main `e88937fb6bc6d6ceaf66996abcf1f753102abf71`, blob `3b8f26b17d9f0d14b34c8b03978b957e246de3aa`. On 5.3.x, Parties compiles without owner declarations, and ChatBot's loader refuses it.
  - **How:**
    - Start from freshly fetched Parties main.
    - Add 5.3.0 and 5.3.1 to those four lists.
    - Run the retained suites in package mode on 5.3.1.
    - Push only this change with module-agent, under the approved Parties pre-adoption substitute and with exact-input evidence.
    - It does not wait for the other story-21 prerequisites.
    - Leave Parties' own default selection unchanged, including Builds' `HexalithPartiesSdk42CatalogView`.
  - **Compile probe, 2026-11-19, tests not run:**
    - Owner project: 0 warnings and 0 errors, with all catalog constants enabled.
    - Standalone solution: 38 projects built with no C# errors. The one failure was the native Admin UI prebuild prerequisite, which the probe skipped.
    - Evidence: [main readback](../../../../specs/spec-cicd/evidence/19/latest-dependencies/main-readback-20261119.json).
- Completion remains blocked on shared native test/model reuse, owner composition package routing, released frozen-created support and the live AD-21/adoption/nightly prerequisites. All execution checkboxes remain open because their full obligations are unsatisfied. Keep status `in-progress`; implementation has not reached the workflow review checkpoint.
- 2026-11-27: The local Parties candidate prepares the browser hook and builds both lifecycle assemblies in the standalone solution. The checked-out Parties pin already contains the EventStore 5.3.0 and 5.3.1 compatibility switches. Builds `v6.9.1` includes frozen-created support. Its native runner and model compiler still require story `31-1`, and an MSBuild evaluation reproduced the EventStore owner package-routing blocker. See the [local continuation](../../../../specs/spec-cicd/evidence/21/continuation-2026-11-27.md) for exact inputs, qualification, and remaining cutover work.
- 2026-12-04: The local Parties candidate carries the declaration and observation tests into the dormant after-unit hook and preserves both Alpine architectures for all three OCI identities under shared release discovery. All three combined archives passed the selected Builds parser. Builds `v6.13.0` and the current Parties-pinned Platform expose the prepared native interface, but the live package profiles, exact current owner boundary, browser scan coverage, and adoption prerequisites remain open. See the [local qualification and remaining work](../../../../specs/spec-cicd/evidence/21/continuation-2026-12-04.md).
- 2026-12-04 follow-up: Parties browser action discovery now has zero errors and the locked browser configuration tests pass. Both exact legacy dependency pins were refused by their configured origins, so native package qualification and adoption remain open. See [browser discovery and dependency readback](../../../../specs/spec-cicd/evidence/21/browser-qualification-2026-12-04.md).
- 2026-12-04 pin-recovery qualification: The proposed gitlink repair was exercised only in a disposable standalone copy. The prebuilt package UI passed all 84 Chromium cases. The audited full build still failed on the pinned Memories owner's package boundary, and the selected Builds shared integration refused the three retained native package profiles. No product or owned policy change was retained. See [exact inputs and local outcomes](../../../../specs/spec-cicd/evidence/21/pin-recovery-qualification-2026-12-04.md).
- 2026-12-04 local cutover candidate: The audited EventStore 5.8.0 standalone Release build passed with the Memories 4.2.0 handoff and both lifecycle projects included. Separate EventStore 5.1.1, 5.3.0 and 5.3.1 owner/catalog lanes each passed 20 tests. The Story 31-1 candidate selected all three prepared native profiles, but the Platform release-tag and Builds-catalog identity checks stopped receipt creation before any live run. The two-pin repair remains candidate-only and owner delivery is separate. See [exact inputs, outcomes and remaining native prerequisites](../../../../specs/spec-cicd/evidence/21/cutover-candidate-2026-12-04.md).
- 2026-12-04 pin-delivery readback: Live Parties main now points to different, reachable descendants of both proposed replacement pins. Do not apply the historical rollback to live main. The live pins still need exact EventStore 5.8.0 qualification, including a valid Platform/catalog/package-lock tuple before native execution. See [separate pin-delivery readback](../../../../specs/spec-cicd/evidence/21/cutover-candidate-2026-12-04.md#separate-pin-delivery-readback-2026-12-04).
- 2026-12-04 qualification replay: The 50-project EventStore 5.8.0 audited Release build and eight standalone graph cases passed again. The replay also recorded 20 passing catalog cases per older cohort separately for historical compatibility. Those results are not Story 21 cutover gates. The prepared runner again refused before launch (`HXW011`, `HXW009`), and none of the 79 local Platform release tags admits the cutover tuple. Live attachment and cleanup remain unrun. The Builds and McpCli pin repairs remain separate owner deliveries. See the [replay identities and results](../../../../specs/spec-cicd/evidence/21/cutover-candidate-2026-12-04.md#resume--disposable-replay).
- 2026-12-12 readiness and Builds `v6.17.3` qualification check: Both Builds prerequisites (frozen publisher-created timestamp and Story `31-1` multi-profile `nativeBuildReuse` / `nativeAttachedProfiles`) are shipped in CiCd's selected `builds-version` `v6.17.3` (`790220851f5af95b5f1ec659bb05fb5636d518f2`), and `v6.17.3` `audit_lint`, `guard_actions`, `docs_check` (warn), manifest validation, and `release_build.discover_projects` (11 packages + 3 dual-RID Alpine containers) pass on live Parties `origin/main` (`fca671a38e494f68b5fa832731687859ee952b88`). Story 21 remains blocked and `in-progress` on: (1) AD-21 maintainer preconditions (`hexalith-release` environment and branch/tag rulesets proven absent via `gh-cicd-agent`; admin/org/Zot/NuGet settings HTTP 403 unverified; `v1.2.0` tag `cdd72b1d4a73013b04e909b5e3d82b59e61386d1` matches published NuGet `Hexalith.Parties.Contracts` `1.2.0` without a GitHub Release), (2) frozen-spec conflict between the 2026-12-04 EventStore `5.8.0`-only lane and `v6.17.3` / live Parties `fca671a38e494f68b5fa832731687859ee952b88` (`EventStore 6.0.0`, `Memories 4.2.0`, `McpCli 6.0.0`), (3) untagged Parties `Platform` pin `f64f8d92d9badafbb4834d916e697b789507e0f8` (`HXW011`) and Platform `v2.20.0` (`3da7273fb1458db12b7a2e69dddf7fe7653a3e52`) owner-lock mismatch (`Memories 4.1.5` / `McpCli 5.0.3`), (4) live Parties product build failures on `v6.17.3` (`Hexalith.Parties.Aspire` `NU1903` on `Microsoft.Bcl.Cryptography` `10.0.2` due to `CentralPackageTransitivePinningEnabled=false`, `McpCliCatalogTests` `CS0234` hint-path evaluation order, `EventStoreAdminUI.TestHost` missing prebuilt Admin UI in `HexalithSourceMappingMode=package`, and `Directory.Build.targets` `ConfigureMemoriesSourceCompilation` stopping at `4.1.5`), and (5) adoption order (`FrontComposer` and `Tenants` remain unadopted). See [2026-12-12 readiness and AD-21 readback](../../../../specs/spec-cicd/evidence/21/readiness-2026-12-12.md).

- 2026-12-12 Builds `v6.17.3` `release_build.py` dual-RID Alpine OCI qualification on published Parties `42dd003b7026e59734dacb99a550bd889341a044`: in a disposable `run-with-temp` clone with Builds `v6.17.3` (`790220851f5af95b5f1ec659bb05fb5636d518f2`), `release_build.discover_projects` discovered 42 projects, 11 NuGet packages, and all 3 dual-RID Alpine containers (`parties`, `parties-mcp`, `parties-ui`, `linux-musl-x64` + `linux-musl-arm64`). With `-p:HexalithSourceMappingMode=package` (matching managed `moduleManifest` preparation), audited Release build (`rc=0`) and `release_build.publish_archives` passed for all 3 combined `linux/amd64` + `linux/arm64` OCI archives (source `42dd003b7026e59734dacb99a550bd889341a044`, version `4.1.0`, frozen timestamp `2026-12-12T17:00:00Z`; archive SHA-256: `parties` `2bf9ac402d5928eb2557b1f05aa7a966c71d10bacf79f6fe9521ac1ff417bf88`, `parties-mcp` `6c905302c80c38786f96a5920c7f5d952643297fb0f39ebd6374c67be90289b1`, `parties-ui` `ce25dfa3595bd616ee39d9b8cfad27cc7f539d2dd05e915a0cd95aeaa4d9e497`). Without `HexalithSourceMappingMode=package`, the release build still fails on upstream `Hexalith.Tenants` `c6c774f0` vs published `8.1.3` (`CS0246: ConfigurationKeyRequiredRejection`), confirming `setup/Hexalith.Parties.yml` must enable `moduleManifest`. Re-verify against active `v6.17.4` (whose diff from `v6.17.3` bumps only `Commons` `3.0.8`, `Conversations` `2.5.1`, and `PolymorphicSerializations` `2.0.7`) at cutover.

## Spec Change Log

- 2026-11-18 — Human approved the [on-demand nightly sprint change](../../../sprint-change-proposal-2026-11-18-on-demand-nightly/sprint-change-proposal-2026-11-18-on-demand-nightly.md) (section 4.5): a nightly run on `main`, scheduled or dispatched with `qualify-bump` false, satisfies this story's nightly criterion, judged on this module's own rows (CAP-13, CAP-16). Reworded the scheduled-night lines; no other constraint changed.
- 2026-11-19 — Human approved qualifying EventStore 5.3.0 and 5.3.1 in this story and shipping it as an early standalone preparation push, so that ChatBot can host the Parties owner beside Tenants. Extended the EventStore task and added an implementation note. No other constraint changed.
- 2026-11-27 — Linked Code Map line 45 to newly scheduled prerequisite story `31-1` and aligned the non-frozen `## Verification` bullet (line 106) with CAP-13, CAP-16 and AD-21 step 4 (scheduled `nightly.yml` or authorized `workflow_dispatch` with `qualify-bump` false), per [readiness-concerns sprint change proposal](../../../sprint-change-proposal-2026-11-27-readiness-concerns/sprint-change-proposal-2026-11-27-readiness-concerns.md). Frozen intent unchanged.
- 2026-12-04 — Human narrowed the qualification requirement to EventStore 5.8.0 only, superseding the older-version testing and early-preparation directions. Previous results remain historical evidence. No other constraint changed.
- 2026-12-12 — Human updated the Story 21 qualification lane to Builds `v6.17.3` (`EventStore 6.0.0` matching package cohort), approved creating a matching GitHub Release for published-NuGet tag `v1.2.0` (`cdd72b1d4a73013b04e909b5e3d82b59e61386d1`) rather than deleting it, and confirmed adopting `Hexalith.FrontComposer` (Story 24) and `Hexalith.Tenants` (Story 23) as well. Previous EventStore 5.8.0 results remain historical evidence. No other constraint changed.
- 2026-12-12 (follow-up) — Human approved generalizing Story 21's lane to active Builds `v6.17.x` (`EventStore 6.0.0` cohort; currently `v6.17.4` on `origin/main`), decoupling Story 21 cutover from waiting on Story 23 (`Tenants`) while preserving `EventStore -> FrontComposer -> Tenants` order for those three modules, and unblocking `Hexalith.Platform` via a minimal tuple-lock refresh and tagged release rather than waiting for Story 26 (`Platform` CI/CD migration). No other constraint changed.

## Review Triage Log

## Design Notes

External effects include settings, product pushes, delivery, credential revocation and publication. The footprint is Parties tests/graph/scripts/actions/metadata and CiCd registration/render/evidence. Shared timestamp support ships separately. API inspection establishes published fixture availability, not a successful build or live run.

## Verification

- Use `run-with-temp` for disposable work; preserve exact-input results in `evidence/21/`.
- Before product pushes require the approved substitute and pinned exact-message commitlint; after adoption require the normal checker from a standalone module clone.
- Run `uv run --locked --script tools/render.py --check`, then committed-candidate `tools/validate.py`; require global/Parties lint, schema, perimeter and live-action verdicts.
- Verify actual native/browser execution, container provenance/OCI identity, hosted CI, App delivery and Parties' own CAP-13/CAP-16 nightly outcome from a central `nightly.yml` run started after adoption on `main` (scheduled or authorized `workflow_dispatch` with `qualify-bump` false); no mock or unavailable permission proves acceptance.

## Preparation Publication

The human requested publication to main. Product preparation is published in
Parties commit `0f261ccd3b461102dcac35da2e074d15a195ebb4`; the corresponding CiCd
record preserves `in-progress`. See [publication proof](../../../../specs/spec-cicd/evidence/21/publication/publication.json)
and [pre-push qualification](../../../../specs/spec-cicd/evidence/21/publication/pre-push-qualification.json).
Registration/adoption and full acceptance remain pending their documented prerequisites.

The subsequent browser and lifecycle build preparation is published in Parties
commit `8daf30af7e413278f03f1ea744477e976a78fe16`. The
[fresh-main qualification](../../../../specs/spec-cicd/evidence/21/continuation-2026-11-27.md#fresh-main-preparation-publication)
records the exact candidate and latest package test results.

The Builds `v6.17.3` (`EventStore 6.0.0` cohort) product preparation (including
the authorized `references/Hexalith.McpCli` advance to immutable `v6.0.0`
`abb88af37388ad9daede3a0f01e48b507eeb1a29` and `.gitlink-signoff.tsv` signoff)
is published in Parties commits `496df9d0569c612b6815b8fae60ef658c3d4aee7`
(tree `b54e3b48b31669077530385b3923320a8cceb546`) and
`42dd003b7026e59734dacb99a550bd889341a044` (final tree
`9a690445398a1403c598d5343beb4c0c488991dc`) via `gh-module-agent`. All 16
retained unit test projects (6,586 passed, 1 pre-existing skipped in
`Projections.Tests`, 0 failed), all `.github/actions/after-unit-tests` checks
(including 84 Playwright Chromium cases), and `scripts/gitlink-rc-gate.sh`
(`--diff` and `--push-range`) passed in audited Release package mode
(`HexalithSourceMappingMode=package` + Builds `v6.17.3`). See
[2026-12-12 preparation publication](../../../../specs/spec-cicd/evidence/21/preparation-push-2026-12-12.md);
Parties remains unadopted (`in-progress`), with AD-21 provisioning, Platform
release-tag alignment, registration, App delivery, and nightly acceptance still
pending.

The Builds `v6.17.6` (`EventStore 6.0.0` cohort) + Platform `v2.22.0` (`22ba1944e0840bd6ebaa5a986b7fd218d471e34f`) final preparation commit is published in Parties commit `425ae050f743012c858038cb70e596c57540d183` (tree `26ea4c537147a715d877233ca577d5705ac50bfa`) via `gh-module-agent`, verified with all 16 unit suites, `.github/actions/after-unit-tests` (including Playwright), regular integration suites, all 3 live native profiles (`platform-package`, `lifecycle-package`, and real `attached-lifecycle-package` attachment with empty cleanup), and `release_build.py` (11 NuGet packages + 3 dual-RID Alpine OCI archives with frozen timestamp). AD-21 Pass 1 preconditions were provisioned and confirmed; `Hexalith.Parties` is now registered in `setup/Hexalith.Parties.yml` on Builds `v6.17.6` to trigger App adoption. See [2026-12-14 preparation publication](../../../../specs/spec-cicd/evidence/21/preparation-push-2026-12-14.md) and [AD-21 Pass 1 verification](../../../../specs/spec-cicd/evidence/21/ad21-pass1-2026-12-14.md); status stays `in-progress` pending App delivery, green hosted CI, normal `check.py`, AD-21 Pass 2, legacy retirement, and nightly acceptance.

## Hosted AD-21 cleanup and release attempt

The GitHub, NuGet and Zot publishing settings were corrected and read back.
The exact Parties main passed hosted CI and the normal standalone checker.
Nightly dispatched Parties release run 49343253779 at
`1321dece3d5432d94911df7142e432ba2dd53507`. The two release CodeQL jobs
failed on the same four open high-severity alerts and publication was skipped.
The independent scan also reported 88 local-script discovery errors on the
dispatched revision. CAP-13 and CAP-16 remain open. See
[hosted attempt evidence](../../../../specs/spec-cicd/evidence/21/hosted-attempt-2026-12-14.md).
