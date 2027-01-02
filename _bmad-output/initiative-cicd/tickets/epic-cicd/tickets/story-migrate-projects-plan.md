---
title: '18 — Migrate Projects'
type: "chore"
created: '2026-11-16'
status: in-progress
baseline_commit: 'c74b5c8f5787fb33bfd85c1c4430b6de39674198'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/specs/spec-cicd/evidence/18/planning.md'
  - '{project-root}/_bmad-output/specs/spec-cicd/evidence/18/design.md'
ticket: 18
v6_key: "18"
baseline_revision: "c74b5c8f5787fb33bfd85c1c4430b6de39674198"
interactive: true
review: "medium"
review_model: "session model"
---

Derived from the unchanged, published [v6 approval record](../../../../implementation-artifacts/spec-18-migrate-projects.md). The original approval remains authoritative.

See the [December 27 requalification](#local-release-requalification-2026-12-27) for current inputs and remaining gates.

## Migrated acceptance contract

Ticket requirement trace — R10, R16. This is the v7 mapping of the original scope, not new verification evidence.

Move Projects onto the shared pipelines, deleting its workflow-policy gate and story-named jobs and adding Dependabot (R10, R16).

Original v6 acceptance and handoff (story 18)

Check the AD-21 maintainer preconditions first, including the hexalith-release environment with this module's own Zot push identity and a nuget.org policy scoped to its package IDs, added beside the existing one. Product-side changes (custom actions, gate-rule deletions, deleting module NuGet audit waivers and a tool-only root package.json, its lockfile and .husky/) go in references/Hexalith.Projects with the module-agent token; never edit owned files there. A CiCd agent adds the waivers to Builds' Props/, and adoption waits for a builds-version that contains them. Then commit submodule + setup file + render here; delivery adopts the module. Right after adoption, the maintainer turns on immutable releases, deletes the other nuget.org policies, and removes the repo from the legacy org secrets, the NUGET_API_KEY scope, and the legacy Zot push.


<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Projects runs legacy workflows, workflow-policy and historical evidence gates, and lacks Dependabot.

**Approach:** Migrate through AD-21 delivery, retaining genuine product coverage as shared stages or enabled custom actions; accept only green adopted CI and a successful nightly run (CAP-13) after adoption.

## Boundaries & Constraints

**Always:** Wait for the accepted story-11 pilot checkpoint before adoption. Use fresh main, module-agent for product pushes, CiCd-agent for CiCd/Builds, command-local maintainer for administration. Preserve concurrent work. Reuse Release/package outputs; keep all real browser, contract, package and persisted-state assertions. Require the normal Builds checker before module pushes unless a scoped preparation exception is explicitly approved. Use `run-with-temp` for disposable jobs and standalone module clones; initialize no nested submodules.

**Never:** Edit owned module portions, weaken audits/tests, add skips, remove mixed product tests by their story labels, broaden credentials after refusals, dispatch a substitute acceptance night, or revoke legacy access before authenticated adoption. Do not relax the source-only fixture's production safeguard.

**Human decisions (2026-11-16):** Include a distinct Release/package ephemeral browser-fixture path and its required generic Builds support in this migration, preserving all product checks. Approve the Projects-only pre-adoption substitute: released commitlint/audit checks, unchanged owned-tree proof, complete Release/package build/tests and retained product-hook qualification, with recorded source/results. This exception ends at adoption; the normal checker remains mandatory afterward and the exception covers no other module.

## I/O & Edge-Case Matrix

| State | Expected behavior |
| --- | --- |
| Verified prerequisites and qualified product hooks | One App delivery establishes rendered CI/release, Dependabot and perimeter; preserve foreign content. |
| Missing runtime support, refused API or changed main | Record the exact result; stop dependent adoption, refresh and revalidate. |
| Historical evidence/workflow assertion | Retire the gate; preserve separately identified product assertions. |
| No releasable change | Accept authenticated nothing-to-release; never force a version. |

</frozen-after-approval>

## Code Map

- `evidence/18/{planning,design}.md` under the main spec folder — exact observations and complete file/API design; no missing public EventStore API has been established.
- Projects `tests/e2e/`, existing source qualifiers and fixture hosts — reuse product assertions; keep source-only profiles unchanged. Verified Aspire prebuilt metadata suppresses child builds.
- Builds `Github/lib/{ci_config,ci_environment,ci_pipeline}.py` and CI schema — strict contract/preparation extension; published FrontComposer tool replaces source rebuilding.
- CiCd `tools/{render,validate,scan,scan_discovery}.py` — existing delivery and closed reachability model; extend scanner coverage honestly.

## Tasks & Acceptance

**Execution:**

- [ ] `evidence/18/` — refresh revisions and verify/provision AD-21 in order: App selection, stale analyses/drafts/orphans, rulesets, main-only environment, scoped Zot/NuGet, disabled scans, publish switch, retention and grants. Adopt only after pilot acceptance.
- [ ] Projects `tests/Hexalith.Projects.PackageFixtures{,.AppHost}/`, `Hexalith.Projects.CI.slnx` — add nonpackable prebuilt fixture/driver; seed through authenticated product commands, verify independent durable state and complete browser phases. Test readiness/output/cleanup failures and production isolation.
- [x] Folders `src/Hexalith.Folders.Server/{Hexalith.Folders.Server.csproj,FolderServerCatalogAdapterSource.cs}`, shared `src/Hexalith.Folders.EventStore/{FoldersCatalogAdapterSource,FoldersCatalogAdapters}.cs`, and `tests/Hexalith.Folders.Server.Tests/` — expose the actual owner's existing compiled command policies through the public SDK catalog seam from one module implementation; retain all Debug guards. Qualify exact declarations and all 36 retained canonical-intent cases, owner/server/gateway product suites and available required checks. Require the independently qualified corrected remote owner commit before delivered gitlinks or Projects adoption; this nonpackable executable repair needs no new Folder adapter NuGet package/version. Normal Folder checker/push prerequisites apply; no Folder push/publication is authorized by the Projects preparation exception.
- [ ] Projects `src/Hexalith.Projects.UI.Contracts/*.csproj`, `tests/tools/run-*-gate.ps1`, `scripts/`, `.config/dotnet-tools.json`, `.github/actions/{after-unit-tests,nightly}/action.yml`, `tests/e2e/package.json` — retain generator output, use inspector 6.0.0 and no-rebuild package checks; run browser driver nightly. Preserve C# suites, OpenAPI assertions and owning cross-module tests. Delete workflow assertions and tool-only root npm files.
- [x] Builds `schemas/hexalith.ci.v1.json`, `Github/lib/{ci_config,ci_environment,ci_pipeline}.py`, CI/environment/prepare composites and configurations — add default `npmWorkspaces: []`, `dotnetTools: false`; prepare locked tools/npm/browsers once. Cover defaults, strict readers, unsafe/missing inputs and install failures in existing contract/environment/prepare suites; qualify an acceptable release.
- [x] CiCd `tools/{scan,scan_discovery}.py`, `tools/jscpd/`, `.jscpd.json`, `tools/tests/`, `docs/duplicate-scan.md`, SPEC/spine — add static JS/TS/npm/import reachability and document additive contract; test complete scope and fail-closed indirection. Preserve thresholds and cross-module semantics.
- [ ] `setup/Hexalith.Projects.yml`, `rendered/`, `references/Hexalith.Projects`, `builds-version` — register the CI solution, four direct dependencies from the design, Dapr/browsers, tools/npm and two hooks. Commit prepared remote main plus cause/render together; fully validate before push.
- [ ] `evidence/18/` — authenticate accepted ref/report/App commit and tree preservation; immediately enable immutability and remove only Projects' legacy scopes. Before the first post-adoption nightly scan, delete `.github/actions/prepare-g6-catalog/` in a module-agent Projects commit that passes the normal checker (gate rule; no scanner exclusion). Verify normal checker, green CI and genuine next-night outcomes.

**Acceptance Criteria:**

- Given accepted pilots and verified prerequisites, when delivery adopts Projects, then rendered shared workflows replace legacy gates and add Dependabot without losing product coverage or foreign content.
- Given qualified package-mode hooks, when shared CI/checker run, then build/unit stages and enabled product checks succeed without repeated generic setup, source-mode substitution or workflow assertions.
- Given adopted green main, when a nightly run (CAP-13) after adoption finishes, then authentic successful release or nothing-to-release, scan and delivery outcomes establish CAP-16 completion.

### Review Findings

- [x] [Review][Patch] (Resolved from Decision D1) Update `Hexalith.Projects` non-owned `references/Hexalith.Tenants` (`7023a1b7`) and `references/Hexalith.Folders` (`feacfe13`) gitlinks (leaving `references/Hexalith.Builds` for release/delivery) [Hexalith.Projects/references/Hexalith.Tenants] — staged locally only.
- [ ] [Review][Patch] (Resolved from Decision D2) Run the retained `Hexalith.Projects` nightly browser hook (`npm --prefix tests/e2e run test:package`) on `EventStore v5.8.0` [Hexalith.Projects/.github/actions/nightly/action.yml]
- [x] [Review][Patch] (Resolved from Decision D3) Run `Hexalith.Tenants` missing Story 23 substitute checks (`test_eventstore_cohort_compilation.py`, full package-mode unit suites, action-policy lint) on `7023a1b7` (and after Tenants patches) [Hexalith.Tenants/tests/scripts/test_eventstore_cohort_compilation.py]
- [x] [Review][Patch] (Resolved from Decision D4) Add `HexalithCatalogMcpCliVersion` catalog-parity escape hatch in `Hexalith.Tenants` `Directory.Build.targets` matching `HexalithEventStoreVersion` [Hexalith.Tenants/Directory.Build.targets:56]
- [x] [Review][Patch] Add Builds regression test verifying `Hexalith.Projects.CI.slnx` layout resolves neutral catalog defaults (no retired 5.6.0 override) [Hexalith.Builds/Tools/test-authoritative-package-catalog.ps1:230]
- [x] [Review][Patch] Add Folders test verifying packed `Hexalith.Folders.Contracts` inherits the central `HexalithMcpCliVersion` [Hexalith.Folders/tests/Hexalith.Folders.Contracts.Tests/McpCli/PackedContractsClosureTests.cs:32]
- [x] [Review][Patch] Add Projects check verifying `references/Hexalith.EventStore.PackageMode` matches the released `v5.8.0` cohort commit (`b100b81c`) [Hexalith.Projects/tests/tools/test_release_package_tools.py:718]
- [x] [Review][Patch] Derive `Hexalith.EventStore.Server` version from `tools/release-packages.json` in `_consumer_packages.py` and verify restored manifest dependency versions [Hexalith.Projects/scripts/_consumer_packages.py:52]
- [x] [Review][Patch] Include `mcp=mcp` in `self.subTest(...)` to disambiguate `5.0.2` vs `5.0.3` profiles [Hexalith.Tenants/tests/scripts/test_catalog_package_consumer.py:49]
- [x] [Review][Patch] Add mixed `5.0.2`/`5.0.3` and `5.0.3-preview.1`/`5.0.4` rejection cases to `test_catalog_package_consumer.py` [Hexalith.Tenants/tests/scripts/test_catalog_package_consumer.py:161]
- [x] [Review][Patch] Assert ordinary default `HexalithMcpCliVersion == '5.0.3'` in `test_catalog_artifact_guards.py` [Hexalith.Tenants/tests/scripts/test_catalog_artifact_guards.py:107]
- [x] [Review][Defer] Remaining Story 18 Acceptance Criteria and four Execution Tasks outside Blocker 1 remain uncompleted [Hexalith.CiCd/_bmad-output/implementation-artifacts/spec-18-migrate-projects.md:53] — deferred: pre-existing remaining Story 18 scope outside this Blocker 1 cohort slice (Platform integration lifecycle, full browser qualification on `EventStore v5.8.0`, CiCd registration, App delivery, post-adoption cleanup, and genuine CAP-13/CAP-16 nightly acceptance).

#### Rejected

- **`false` (`blind-hunter`) — `Hexalith.Builds/Tools/package-version-audit.json` refreshes `hexalith-projects` instead of `hexalith-eventstore`/`hexalith-conversations`/`hexalith-tenants`:** Refuted — deleting the Projects `<When>` block changed `catalogRawSha256` without changing any neutral `PackageVersion` entry; `validate-package-version-audit.ps1:1266` requires a non-empty `refreshedFamilies` array in incremental mode and passes cleanly with zero stale entries.
- **`false` (`blind-hunter`) — Stale `Hexalith.EventStore.PackageMode` SHA (`295b5a6b`) in `Hexalith.Projects/.g6-local-audit/current-audit.json`:** Refuted — `git grep` across `Hexalith.Projects` confirms zero active code, tests, or CI workflows read `.g6-local-audit/current-audit.json`; it is a pre-existing historical local snapshot (`rootSha: 8c3119f47`) whose other gitlinks are also historical.
- **`spec-edit` (`acceptance-auditor`) — Missing SHA-256 digests/run links for pre-push policy checks, owned-tree proofs, Builds validators, and Folders `check.py`, plus 8-char Builds SHA `7891ec12` in `spec-18-migrate-projects.md:1127-1150`:** Confirmed factual omission (`medium`), rejected from code patching per review rule because the fix edits the spec under review.
- **`spec-edit` (`blind-hunter`) — `spec-18-migrate-projects.md:1058-1065` misattributes `1cf7346b`'s `NU1109` failure to `Hexalith.Builds v6.13.0` (`46ccf744`) instead of untagged `fb30a006`:** Confirmed factual inaccuracy (`medium`, `1cf7346b:references/Hexalith.Builds` is `fb30a00693d797c4063af0b6e573664b89c09570`, sharing `Props/Directory.Packages.props` blob `c12a1e0d`), rejected from code patching per review rule because the fix edits the spec under review.
- **`spec-edit` (`blind-hunter`) — Missing Builds `commitlint`, `tools/check_evidence.py`, Tenants approval citation, and release-sequencing notes in `../../../../implementation-artifacts/spec-18-migrate-projects.md`:** Verified `tools/check_evidence.py` passes on `48c94f29..106fa2d5` and the substantive Tenants approval gap is tracked under the `decision-needed` entry above; the remaining omissions only edit the spec under review and are rejected per review rule.

## Implementation Notes

- 2026-11-17: Local implementation and reconciliation are recorded in
  [the implementation evidence](../../../../specs/spec-cicd/evidence/18/implementation.md).
  The immutable combined six-module qualification restored successfully but
  failed its unchanged Release/package build with fourteen CS0234 errors:
  current Projects query declarations require `QueryResultContractAttribute`,
  absent from the selected published SDK. No dependent product tests, hooks or
  runtime phases ran, and the private workspace was removed. The exact source
  trees and command results are in
  [the qualification manifest](../../../../specs/spec-cicd/evidence/18/matrix-reconciled-qualification.json).
- Scanner parent audit rejected an opaque Git regex shortcut. Computed operands
  now refuse until native value provenance is proved; the delivered G6 action
  remains unchanged and included. Historical green discovery from the rejected
  shortcut is not acceptance evidence. Full scanner results and the remaining
  candidate diagnostic are tracked in the implementation evidence.
  Full scanner suites passed 121 tests on both interpreters before the final
  narrow hardening; all eight affected groups passed on the final source on both.
  [Final verification](../../../../specs/spec-cicd/evidence/18/matrix-final-verification.json)
  preserves those boundaries and the remaining candidate refusal.
- All tasks remain unchecked because each still has a qualification or adoption
  requirement outstanding. The normal published SDK prerequisite must be met
  before rerunning the complete combined product lane. The implementation step's
  repository/hosted-operation restriction also leaves AD-21 administration,
  authenticated adoption, required owner/release prerequisites, normal checker,
  adopted CI and the genuine next scheduled night unperformed. Status remains
  `in-progress`; no completion or CAP-16 acceptance is claimed.
- 2026-11-18: The public NuGet index now lists EventStore Contracts 5.3.0 and
  5.3.1. Their tags (`05e4f6d40d4731f7acf435f3c678959efc672269`,
  `3371f29fd7df1469a2c71f185292b2bd0592ae0e`) contain
  `src/Hexalith.EventStore.Contracts/Queries/QueryResultContractAttribute.cs`;
  v5.2.0 does not. Projects `Directory.Packages.props` still defaults
  `HexalithEventStoreVersion` to 5.1.1. Confirm the published package, then
  rerun the combined qualification on fresh inputs.
- 2026-11-18 (later): The published 5.3.x packages were confirmed. The unpushed
  Projects branch `story/18-eventstore-query-contracts` (`038f2f40`) adopts
  EventStore 5.3.1, Tenants 8.0.2 and explicit AppHost package references.
  Released v6.3.2 policy checks and the audited restore pass. The Release build
  now stops on five Conversations query symbols that are absent from the
  published 2.0.0 package. They come from unreleased Conversations main
  `f1a2b3da`, and today's Conversations releases failed. Story 11 is still
  unaccepted, the AD-21 state is unchanged and the G-6 action scanner refusal
  remains. Nothing was pushed, provisioned or adopted. See
  [the refresh evidence](../../../../specs/spec-cicd/evidence/18/refresh-20261118.json).
- 2026-11-18: Parked by human decision. Resume with a fresh-input rerun once
  both hold: a published Conversations package contains the five symbols from
  `f1a2b3da468760d4188f604045deb098af8ead52`, and story 11 is accepted. Keep
  Projects branch `story/18-eventstore-query-contracts`
  (`038f2f4088415c6371b4ac0aad8cff7fd9438d62`) unpushed in its separate
  worktree until the Projects-only pre-adoption checks pass on it.
- 2026-11-19: Human decision: the Projects product push no longer waits for story 11. Story 11 still gates adoption, as the Always rule says.
  - **Trigger:** a published Conversations package contains the five symbols.
  - **Steps:**
    1. Rebase `038f2f40` onto freshly fetched Projects main.
    2. Select that Conversations version. The Builds catalog still defaults to 2.0.0, so set `HexalithConversationsVersion` as a dependency minimum until the catalog moves.
    3. Pass the Projects-only pre-adoption checks with exact inputs, then push with module-agent.
  - **Why:** the ChatBot latest-dependencies story needs a Projects main that builds in package mode.
  - **Conversations status:** its release is blocked because main CI is red. On `298eb57e8c3580e81d50bfc5fc7579cb6a0fa789`, the Windows prepare job fails in Builds v6.3.1 with "hosted Windows checkout requires the job token". The 2026-11-19 release reported "main is red, nothing released".
  - **Fix path:** Builds `73acaceb` and `a8e2ae292a45070e95646bf6db8a7f7a8704c1d3` fix it after v6.3.3. The fix reaches Conversations through the next Builds release, the nightly bump and delivery.
  - **Evidence:** [main readback](../../../../specs/spec-cicd/evidence/19/latest-dependencies/main-readback-20261119.json).
- 2026-11-19 08:53 UTC: The [public NuGet index](https://api.nuget.org/v3-flatcontainer/hexalith.conversations.contracts/index.json)
  still ends at 2.0.0 (index SHA-256
  `43506685628fa6a300cbcd145fd5b36fb6a28abe0074652b403e094dc3d3cbea`). The published
  package SHA-256 is `bba5483dbaea023b08f66c163516cd142086eb93c2306d79979dbb9de10e74bd`.
  Assembly inspection confirmed that `GetConversationQuery` lacks `AdvisoryMetadataOnly`,
  `NativeMembershipOnly`, `QueryType` and `NativeMembershipPurpose`, and
  `ConversationDetailResult` lacks `ReadPurpose` (inspection output SHA-256
  `92ef06d85b9fea329684de6546ea6e5893ae9f8dee594e4ce60d0e851199439c`).
  Projects preparation remains at commit `038f2f4088415c6371b4ac0aad8cff7fd9438d62`,
  tree `c6b30c0eb626c2f7c0ad9c351ed6e381131372ec`, with a clean worktree. The
  package prerequisite still blocks the rebase, qualification and push. The
  [story 11 record](../../../archive-v6/implementation-artifacts/spec-11-pilot-migration-commons-and-polymorphicserializations.md)
  still shows `in-progress`, so adoption remains gated separately.
- 2026-11-19: [Local Folders owner qualification](../../../../specs/spec-cicd/evidence/18/folder-owner-local-20261119.json)
  on cached main `4d371566dff0f1fc0ac1dbaf606a1eaf6c92c9fc` passed the audited
  Release build, both adapter controls covering 18 declarations and 36 canonical
  intent cases, all 124 gateway tests, and 1,451 Server tests. Eleven explicit
  Keycloak component cases and authenticated remote and hosted check evidence
  remain outstanding for the owner prerequisite.
- 2026-11-26: Resumed adoption for [CiCd issue #9](https://github.com/Hexalith/Hexalith.CiCd/issues/9).
  Story 11 passed in [nightly run 44566082537](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/44566082537).
  Projects main `46568b4509d896372129b51f5c8719dfd493d3e8`, tree
  `5146e66b7499c362a94d09b0d2be094585b6885b`, passed its
  [legacy CI run](https://github.com/Hexalith/Hexalith.Projects/actions/runs/45838436409).
  Both product actions and their lockfiles are on main. The G-6 deterministic
  support and PostgreSQL replay assertions already run in their EventStore owner
  suites. The Projects catalog preparation action remains until delivery
  replaces the legacy caller.
- The maintainer readback confirms CiCd App installation `179966090` covers all
  repositories. Projects has no rulesets or `hexalith-release` environment.
  Default CodeQL and Dependabot security updates are off, push protection is
  enabled, retention is 90 days, and the publish switch is `true`. There are
  seven published releases, zero drafts, and 414 analyses from the legacy
  CodeQL caller. The sorted analysis ID list SHA-256 is
  `9678dca7adfac1851c38eb61bf67e785c7cf47fc567c2383bbd29d4194a4bd32`.
  Tag `v1.1.0` points to `66b7e1bd12eade0f43b464744d3ddc588d858f19`
  and is reachable from later release tags. GitHub returns 404 for its release,
  and nuget.org returns 404 for the corresponding five package IDs in its
  release manifest. The selected Actions and Dependabot pull grants and
  `HEXALITH_NUGET_USER` initially excluded Projects. NuGet Trusted Publishing
  required an interactive package-owner sign-in before policy readback.
- The approved cleanup removed all 414 legacy analyses and `v1.1.0` through
  the maintainer profile. The first six analysis deletions succeeded. GitHub
  returned no continuation URLs, so a verified remaining inventory was
  processed by ref in reverse creation order. The final 408-request ledger has
  SHA-256 `c5d55bb50a214206f9319b58c5fd0bda32cebaf5c6e46ee57f86692058004ee0`.
  Readback shows an empty CodeQL analysis inventory and HTTP 404 for the old
  tag ref and release.
- The maintainer created and verified `Protect main` ruleset `28175414` and
  `v tags` ruleset `28175416`, with their precise branch/tag conditions and
  empty bypass lists. Environment `hexalith-release` (`28663748343`) has the
  single `main` deployment branch policy `68387800`. The legacy `production`
  environment remains present under ID `22314003854` through cutover.
- The approved Zot restart at 16:06 UTC moved `distribution-registry` to
  generation 27 with one ready replica. ConfigMap `51624342` (configuration
  SHA-256 `ddfa2175a59b741ccd41facf2cc372d2a687ee4eb1486f51554d9be6fbe78527`)
  grants the Projects publisher read/create/update on `projects` and
  `projects/**`. Registry authentication returned HTTP 200 and a foreign
  repository read returned HTTP 403. The Projects release environment now
  contains the two scoped registry secret names. The deployed Zot binary
  verified the proposed configuration, and readback preserved all previous
  registry ACL entries and authentication rows.
- After the package-owner sign-in, NuGet created active policy `29361` for
  owner `Hexalith`, organization ID `80614290`, and Projects repository ID
  `871087402`. The policy permits new packages and versions matching
  `Hexalith.Projects*` through `release.yml` in `hexalith-release`. Reloaded
  readback confirmed the scoped policy and all 23 prior policies, including
  the `production` policy `20857`. Projected readback SHA-256
  `6e7caa73da12969da804be08618bd64ef2d5e7e162b46416a720ac2f554d1174`.
- The maintainer added Projects to the Actions and Dependabot registry pull
  grants and to the `HEXALITH_NUGET_USER` Actions variable. Each selected
  repository list grew from nine to ten and preserved every prior entry.
  Maintainer readback also confirmed default CodeQL off, Dependabot security
  updates off, 90-day retention, push protection enabled, `main`-only
  deployment and publish switch `true`. Receipt SHA-256
  `ea700f3080822e836fdeb25518228353f672afed67d91b28cdc7da6d4297347e`.
- The registration preview combines the original four direct checkouts and
  hooks with `aspire: true` for the Aspire 17 package fixture. The disposable
  CiCd tree `caa60de49dc62ed6ed739079ad9acc6429f41097` at Builds `v6.8.5`
  passed render and render check. All eight per-module validation checks passed.
  Global validation returned false after `tools/tests/test_scan.py` hit the
  existing 600-second suite limit (log SHA-256
  `c425089912436046635ce8401d56e7712937e46376b1ee3ee887d63ffc3016ec`). An
  isolated rerun of the committed scanner suite with a 1,800-second diagnostic
  deadline also timed out in the final `ScanTests` cases. The local PowerShell
  tool took 20.79 seconds for a simple startup probe. Diagnostic SHA-256
  `0a55329aa9e1636f6e3ecb5bb2c66f4f893d75cf019578bed587b800e8aa76b1`.
  The Folders pin `c00bad4d364dc25800cf9dc41220c1eba512fed9`
  has [failed hosted CI](https://github.com/Hexalith/Hexalith.Folders/actions/runs/45826937192).
  Folders successor `2791d7a82825238da15a1bfb77c544079a7f7d09` passed its
  [contract-spine run](https://github.com/Hexalith/Hexalith.Folders/actions/runs/45844093834)
  and [hosted CI](https://github.com/Hexalith/Hexalith.Folders/actions/runs/45844094422).
  The Projects fixture still needs qualification against the successor pin.
- The committed CiCd scanner selected 54 Projects files after the planned
  removal of the legacy G-6 action. It still refused the package hook's direct
  computed assembly invocation at `scripts/_consumer_packages.py:161`
  (scope and error digest `ac53ecdbe07f2607b9ef52da9f45c996620b70fccd91b692ace578fc66a27fc9`).
  A disposable probe launched the same prebuilt consumer using the SDK's
  `Run` target and the installed package manifest. It opened the manifest from
  a private path containing spaces and propagated the failure of an invalid
  manifest. The committed scanner then traced the same 54 files with no
  Projects diagnostics. The revised package tooling passed all 46 tests
  (SHA-256 `fa3b0ef7c7f275c23f9df52377312d40fe5c53e143b3c604ae40fd19f330b6db`).
  The retained hook ran all six API consumers, including the actual package
  extension's healthy readiness and wrong-major refusal (SHA-256
  `08973f749d7d2e790ca4fe6d259497b666ea52a63b66b9a407055f0171737a01`).
- The full audited Release build against the four-checkout projection and
  Folders `2791d7a8` passed. All eight suites ran and passed 3,315 cases. The
  standalone Server suite skipped one Dapr-gated restart control that the
  retained nightly compatibility phase explicitly exercises. Aggregate SHA-256
  `81498c28966bbac2ec00b0a640e8bdb98e1e437202f28f316744f6e57e412a78`.
  The real browser fixture initially enrolled `Folders.Server.dll` as both
  owner and adapter. It now uses the Folders Contracts and EventStoreExtensions
  assemblies from the selected executable's Release directory, which passes
  catalog construction. The actual Gateway at EventStore `df6a96ab` refuses 45
  command operation digests at activation because its `SubmitCommandResponse`
  includes `ResultPayloadOmissionReason`, absent from the published `5.6.0`
  Contracts used by the AppHost. All query and projection operation digests
  match (diagnostic SHA-256
  `4d45b865ebc619f7a78f60039d2de95a53038801963e0c942a6cc2c08e0f1980`).
  The disposable tree `914d27541e16f94a077b465bcd413b47f8df3b43` selects the
  released EventStore source `295b5a6ba584167f21cfef40787477b8814e32da` and
  Folders `2791d7a8`. Audited restore/build, all eight C# suites, FrontComposer
  inspection and all six package consumers passed. Six actual owners and
  workers committed the catalog. Duplicate delivery, full replay and the
  compatibility SDK host/store restart passed. The full browser hook failed
  the audit-storage ordinary-read control, the stale tenant-access assertion,
  Chromium creation read-model convergence, and the final actual-owner browser
  phase. The bounded output records an `InvalidOperationException` for the
  last phase. Full native log SHA-256
  `36b081ac91148cc6f8e6b45d246c7f8b6eb864a784d3fac0587bb5afd56c01e3`.
- Projects main advanced to `8faccc8d87f60abd47b1eed0b45b80418b6a0455`, tree
  `34962406848424e06095191f2332369a01d3d62b`, with a documentation-only commit
  recording the approved durable-task source-mode tuple at EventStore
  `df6a96ab`. The `5.6.0` Gateway alignment belongs to the disposable package
  rehearsal. The published SDK still ends at `5.6.0`. Adoption remains pending
  a compatible package-mode source selection and successful retained
  qualification.
- [Legacy CI for the new Projects main](https://github.com/Hexalith/Hexalith.Projects/actions/runs/45855546456)
  succeeded. A refreshed CiCd registration preview selecting that revision
  passed render check and authenticated `tools/validate.py --scope module` on
  preview commit `fa8ebd2fc3398a704603fcfd92837436c048fba7`, tree
  `3ac566088b9cf0ad5cb2271345fa4f4b65387982`. All eight module checks and the
  online audits for 25 workflows passed. The scoped run excludes the full
  scanner test suite. Validation SHA-256
  `ff83b256f90ec8e88e16d752252b18a630158c84a5ffc11ec7e5833471a0cff4`.

- The local Projects Story 5.21 worktree had been removed. Recovered its
  29-path backup patch (SHA-256
  `b0693fa0d06f64ae8bd7f0f2e613d4d77c075b17212de64d1344d1184cc86cc9`)
  with a clean three-way apply on freshly fetched Projects main
  `84e29c39460511e34b022b6b5cac1c19e70538e6`, tree
  `8bd46b5b5d83b61d1aa5359b933e7ae068a7af03`. One overlapping Folders
  test change was already on main. The recovered candidate tree was
  `0548e7b7aeecf55a44dce5e4c0f486a7494a9b13`.
- The isolated audit reproduction selected EventStore Gateway v5.6.0
  `295b5a6ba584167f21cfef40787477b8814e32da`, tree
  `32c0e679697bcaaea104e21477b3aec6555b9a73`, with published Contracts,
  DomainService and Aspire 5.6.0. The Contracts archive names the same commit
  and has SHA-256
  `e08f653c0b1ec0b10f283969c8acaf5ab5d4dbf094cfcdb6a033133a1bf660a5`.
  Other checkouts were Builds `deccbc3bcf4ed687ecf4d556ebe356fe57148777`,
  Tenants `d34f353abb59213ac021e81da6885b78ee3231fd`, Folders
  `2791d7a82825238da15a1bfb77c544079a7f7d09` and Platform
  `80a60039b46ea6bdccd9eeac5091551bc59643fa`. Their trees in that order were
  `0285a6dfb4360675021418da2033ffcaf3b4cdf0`,
  `1679d29778073c9527aedccdc919dc18cdc20315`,
  `772b58e3cb751fab352c5b8c4aa6f64b7cbf49a5`, and
  `4b4d0838ccc1bd62fdf71dd7e7ee159d819cdbf5`. Audited restore passed
  (SHA-256 `33b75ca14a8cc6ea9f6f6915d9fe20c32465d0c3a19e5e3193d4abe99302560a`).
  Release build passed with zero warnings and errors (SHA-256
  `f238f55f774289e26a7cc999fd855ff0f54b06e77b9a5c8bc09804f13b349fc0`).
- Five native controls passed through audited inspection. The ordinary-list
  assertion in `WaitForNonDescriptiveControlAsync` failed first with “The
  active audit fault did not recover a Complete non-descriptive control within
  its budget.”
  Attempts 1 and 15 returned HTTP 404, with response SHA-256 values
  `2ca48a99ed739d6e27fcad69dc7420489f8d54729cb3bd2cec8dc114b02fc592` and
  `5c86cb761b0b4dbe0e4e78b64d9a27d95392edf27e9ebf7e182d5be462c3f712`.
  The owned Redis ACL had 82 allowed key patterns and its bounded log showed
  five denial groups, all on new audit keys. The persisted tenant projection
  was enabled at version 2 with one principal and was 358.8 seconds old
  during the fault. Supported reads require current evidence within the
  300-second freshness budget. The native driver exited 1 (runtime SHA-256
  `583a072231296407864f6138c6459b895299d8fdb112025e6a1f3f87b95c99a1`).
  The package AppHost now budgets one hour for ordinary fixture phases, which
  have a 45-minute lifetime, and retains 90 seconds for the stale-access proof.
  The audit ACL and ordinary-read assertions are unchanged.
- The full driver on candidate tree `ec6ffb862f7a607644c9e79ebe0a820c5669efa1`
  passed the audit-storage row. Both ordinary list and open returned Complete
  HTTP 200 on the first attempt before the inspected refusals, and authorized
  recovery returned HTTP 200 after restoration. The row result SHA-256 is
  `df64987fc6e88ac4b179e332958b7980a00195dd5ae2e818792041fa0268b09a`.
  The next persisted-state row reached a Complete retained cursor before the
  real `RevokeFolderAccess` command returned HTTP 500 (response SHA-256
  `82dfd5e55a2e35dba8e464059c03f69f78f3bcdd877eedf90b7a4361a66a9aed`).
  Duplicate delivery passed. Full replay reached the rebuilt read-truth
  comparison and a positive open returned HTTP 404. The unchanged 90-second
  recovery configuration also exposed a seed-time HTTP 500 on `SetProjectFolder`
  in the full run (response SHA-256
  `3a26c10ee955c1120cf8a19c6454fe48541964ec751b25e7aaf95c62f0f695e7`).
  The follow-up gives the disposable Folders host the same one-hour freshness
  window and retains the Projects recovery deadline.
  The full driver ran all six named phases and exited 1 (runtime SHA-256
  `5204b3f3d0a54863e0f8b31e3f0f63cb07de203c1bae310a9def0d04cb1d728e`).
- The recovery fixture now uses the retained v1 read's required
  `inspectDescriptiveMetadata=true` opt-in with its existing scoped OIDC
  credential. The Chromium name-only lifecycle test checks the persisted Active
  result through authorized quarantine inspection, checks Pending Folder and
  ordinary-read refusal, and still requires the ordinary Archived read after
  archive. Cleanup can observe the same quarantined project before archiving.
- The package build of candidate tree `a25acecc015da85712deb02427a21ee7dbaecde3`
  passed with zero warnings and errors (SHA-256
  `1eceaf57036373ec0ac65a4ee48f8c0aab5dab9fa59e085925c64211fbc5fab3`).
  Eight C# suites recorded 3,315 passes, zero failures, and one skipped Dapr-gated
  restart case (SHA-256
  `574420733d24e8f511c5d55a7dec6059b83f5846f8d6fa689c30d303e56aa150`).
  That case passed separately in the live compatibility fixture. All 46 package
  tooling tests passed (SHA-256
  `b403e4ab476ab612dfe6d48965133ad2b3c1aa3b6369d4cf8095af6c84684d63`).
  FrontComposer 6.0.1 inspection passed (SHA-256
  `a20b6d929d735029327274d9e4169a44c971fdde73fa024983dc397eabebe661`), as did
  all six isolated consumers (SHA-256
  `202ea75a70c9f6034608a59a445247d62e85dfe811482f12674f274afc79db27`).
  TypeScript caught the local helper's missing `references` type before the
  driver could start. With the existing reference summary type added, the
  locked `tsc --noEmit` passed (SHA-256
  `7c9d1fd4106c42b1dc2d3fe817493910eb1bf28e39e82213b1901e2a440861e9`).
- The initial Chromium smoke collected eight tests and passed seven with zero
  skips. `renders protected Project data through server-side token relay only`
  failed during seed convergence after HTTP 202. Shared active-project seeds
  now wait for the quarantined projection, bind the owned sibling Folder
  through the supported command, and wait for the ordinary active read.
- The diagnostic run on tree `9e2ca21271f72adddd4b6e045ff5fa950a98e60f`
  passed the complete stale-access recovery phase. Pre-recovery HTTP 404 was
  observed at 104.4 seconds against the unchanged projection and the configured
  90-second budget. The same scoped token, both independent refresh writes,
  unchanged membership and roles, and source/projection watermarks passed.
  The four-line result SHA-256 is
  `6523cbd7ac69a37f6287d7edd8399dc69a498117cbc939efec0e1e78062d8054`.
- A follow-up recovery diagnostic on tree `b116721a08f0eaacd6effdeabd3f03d803f236d8`
  reached the stale denial at 90.0 seconds against the unchanged projection
  and then failed a recovery assertion. A follow-up with only Tenant membership
  and no initialized Project list returned an unexpected status before staleness
  on tree `2b4ea8f4a6ee92426a2ed8b2c40de2dd3b0a9f5d` (runtime SHA-256
  `e92b89381e3570e7d3872cc314df2c00091499de70aab7252cf6fb15df4e306f`).
  The recovery seed includes both genuine Tenant memberships and one bound
  primary Project to initialize the list. It keeps the existing status and
  persisted-authority assertions. The exact list contents, ordinary open and
  replay assertions run in their respective phases.
- The same diagnostic tree passed all nine native main controls with zero
  skips after the Folders fixture received the ordinary freshness window.
  This includes the audit-storage fault, the real Folder revocation and old
  cursor refusal, the Folder outage, and authenticated projection compatibility.
  The ten main case and scenario result lines have SHA-256
  `a966060fdd6b8d67ac0d75b224bb5acabcc205ebf4066812bb5a82c4df3ea920`.
  Full replay also passed with zero skips, including both tenants' rebuilt
  list/open truth and the invalidated pre-rebuild cursor. The two passes and
  the recovery retry's assertion failure are in the same diagnostic runtime
  SHA-256 `b115f94a09c950870ff5f758af729884d671f701c35661cbafd292c15bd63205`.
  Audited restore and Release build SHA-256 were
  `5ba34d83fc0521868bd5c244b000906451eec1e5821dc4bd64eb16410ab470b0` and
  `cb6147efa857a4b2681ee3fd4cbf9a65cc99ed3b04b75aece21f327d88303a6c`.
- The browser-fix candidate tree before the separate package checkout was
  `a93fe8c3b9e641c271acd4375599f6704e77c1d3` on the same refreshed Projects main.
  Audited restore SHA-256 is
  `a36ce3fbdceb6f08f32fdf6b9bbe110d9f77a735159c1bb0c1294357d5d2147b`.
  Release build passed with zero warnings and errors (SHA-256
  `a171030ceb573cf51c079f93f57534aaa65a6052ef4a082bfdaa15b1edcdc701`).
  The live stale-access diagnostic passed 1/1 with zero skips. The unchanged
  OIDC token progressed from HTTP 404 at a projection age of 90.67 seconds
  against the 90-second limit to HTTP 200. Eight retries produced one refresh
  and a distinct operation produced the second refresh. The persisted source,
  projection and snapshot watermarks all reached 5. The runtime and the two
  receipts generated inside that run's private fixture have SHA-256 values
  `8f652f4c759b99482f98bb1344bd65a582608aabf37bddc61d20b4a5e37f4f6a`,
  `379d8e29e538d3d45eb004c4e47a8002f3bb55622453fd584b7aee1298a79535`
  (observations) and
  `0d113515b61782bcd7b41d408261ab7c8bcea29e0db6a65dfd5c7a3cfb41219c`
  (result). An earlier receipt read from a tracked historical file is excluded
  from these run results.
- On browser candidate tree `ec6ffb862f7a607644c9e79ebe0a820c5669efa1`, the
  Chromium minimal-create control passed with zero skips, including Pending,
  ordinary refusal and Archived convergence (SHA-256
  `38900a2d6a51c02a44949b754f352ea5a4d45f975d44771f58a2bba1309f9912`). The
  compatibility smoke again passed seven of eight. Its seeded Project now
  converges and is archived successfully. The actual browser then shows
  `Project reads are unavailable` at `/projects/{id}` and cannot find
  `project-detail-name` (browser observation SHA-256
  `d90299b6e7c626ac8a19205a1e534ad9708641ee4b017cd335cbb5ace29361d3`).
  Compatibility exercises the retained UI, whose `LegacyRollback` selection
  requires exact-source Story 6.7 v4 evidence for all seven retained routes,
  verified native receipts and Projects maintainer/Test Architect acceptance.
  The previous local acceptance candidate was based on Projects `928f66f5`
  and its owner acceptance is pending. The product selector remains guarded.
  A diagnostic driver ran each compatibility browser phase after smoke failure.
  Full Chromium collected 146 cases, with 102 passes, 44 failures and zero
  skips. Repeat passed 14/14 and the expected-failure retry control passed 2/2
  with zero skips. Runtime SHA-256
  `d899c5c022e28d7beaac96e8ad2ba6f133bd436d08ece34e6839d7b5e2f9d62d`.
- The retained File Reference tests now opt in to descriptive inspection. The
  no-Folder-replacement case uses its own Pending Project and explicit
  quarantine view, preserving the before/after Folder assertion. All five
  Chromium File Reference tests passed with zero skips on tree
  `c39f49d551e01c6e8e24a3575105471fd47a0730` (runtime SHA-256
  `8f6c7167317e332d880488fa9b19d5fe3a467bd9975d2eb9dc52ed1d1ea02b2e`).
- The actual-owner browser control timed out at advisory seed readiness. Ten
  sampled real responses were HTTP 200 with incomplete observations and zero
  candidates, while the independent Project index, both details, both linked
  Folders and owner projections were present. A representative timing sample
  ranged from 3.79 to 4.07 seconds alongside a 168-second Tenant projection
  age, inside the existing 300-second Folder budget. Partial diagnostic
  observations SHA-256
  `30d4cde45c85d37b0ff46a3f80abcd480ee3ee2d9869971a9004c3fd091f3ff8`.
  A disposable trace of the aligned Gateway/SDK showed Accepted Folder owner
  calls taking 1,050–1,372 ms, followed by `TaskCanceledException` in the
  advisory executor. Two serial observations already exceed the unchanged
  two-second dependency budget. The instrumented runtime SHA-256 is
  `a84a385e37eb47a2ddb40460aa16c9913eacf6f3121b9b7a56b4df9f504bc326`.
  The complete positive advisory assertion still requires a transport that
  fits the existing budget with the initial and final owner checks intact.
  The above timing used the installed Dapr 1.19.1 sidecar. The diagnostic
  configured for the hosted Builds pin, 1.19.2, stopped at the bootstrap
  authority check before it could measure advisory (runtime SHA-256
  `696f7eec414c81f3db206c06bc16f493e588adbe069336e19581e3176b6a20e3`).
- The user approved a separate package-mode Gateway checkout pinned to
  EventStore v5.6.0 `295b5a6ba584167f21cfef40787477b8814e32da` and the published
  SDK 5.6.0. The source-mode gitlink remains
  `df6a96ab2a5bae24fe5951eee5429bda223cc675`. The source-mode Gateway's command
  contract uses `SubmitCommandResponse.ResultPayloadOmissionReason` from
  `360ed041d530d22f5c1f0fc8cd6bd9e8f3964a58`, which is absent from the public SDK
  5.6.0 (Contracts index SHA-256
  `628abeccc17a67457b6721471ecfec1bc141c39d463780a326696c4d7b3030c7`).
  The approval covers the source selection. The browser acceptance gates still
  apply before CiCd registration and Projects V2 publication.
- The Projects candidate uses a distinct direct gitlink at
  `references/Hexalith.EventStore.PackageMode` for the approved release. The
  public v5.6.0 tag and the initialized checkout both resolved to the approved
  commit. Both AppHosts resolved the new checkout in Release and the existing
  gitlink in Debug source mode. With the package checkout withheld, Release
  resolved no EventStore root. Mapping results SHA-256
  `bea3934035d1ffa74620e65077227a29a1b42b4a7940c82cb5c7efd5f8e85e7a`.
  Projects base `84e29c39460511e34b022b6b5cac1c19e70538e6`, candidate tree
  `4b6269ecebd4b3711f58a92f85a6bfb1aa47e3c6`. Audited Release restore passed
  (SHA-256 `ee5e4e6e0f0d21be3e12db2e6e31bc42275aaef902c2a2650ba6d9dd57ff70eb`).
  The restore assets confirm published EventStore Aspire and Contracts 5.6.0
  (SHA-256 `995823d106791ae2460475c77cf895a82f1722962d2b0b39b63fda34ad189a84`).
  The first live run found a fixed source-checkout path in the writer-protocol
  setup and stopped with `FileNotFoundException` (runtime SHA-256
  `110a271c7775c891fb5c7590aee63055b3800ad40bf09eaf1e941bdf7dfc3dcb`). The
  fixture now reads the Server assembly's source commit from the prebuilt
  output directory of the Gateway resource it actually starts.
  Candidate tree `375403ea5e74a5e915b764039b2e86aa54a784c6` passed audited
  Release restore and build with zero warnings and errors (SHA-256
  `c0e8f344a74249b75a31e124c0fef0110dba62e0f409355dc6b1e1da6dc5b5a1` and
  `b9fc5c45ca276c913370ee37e01b378025988ee5d6c52af348d3e680f03cd6f6`).
  The focused live recovery passed 1/1 with zero skips. The running Gateway's
  prebuilt Server assembly reported the approved `295b5a6b` source and the
  intended stale HTTP 404 occurred at 90.1 seconds. The complete recovery
  assertions passed (runtime SHA-256
  `35a1a9f74f75e266ebaed9941aaf4b4946fd46f67a65864a04a3c82ae91be93d`).
  Projects main advanced during the run to `ce6fff0b8d27347eef989643c8ec4b64961e1976`,
  tree `e3624bef60933897c009f05b60cd8da3f20a4260`, with a Story 7.1
  documentation change. The local candidate was carried forward byte-for-byte
  to that base. Its tree is `77f2628aa9f6c66607be06e41e92bdda7c2ba1ff` and its
  patch SHA-256 is `1de84eaa222f34a58f260f69d8cea20be452e69ad3e2c6c45ee9e1e7a7cb518b`.
  The run results above refer to the tested tree before the documentation update.
  The eventual CiCd setup will select this explicit package-mode gitlink for
  the dependency checkout after qualification.

### Local qualification on Projects `2067b57d`

- The detached `projects-story-18-candidate` worktree holds staged tree
  `6b5066ae7b1b6eaf267a6d22476b1d59362c83fd` on cached main
  `2067b57d8c72af9f83a404eefd80d33033d51268`. The recovered package-mode and
  Projects V2 changes were carried forward together for qualification. The
  existing Story 5.21 worktree was preserved. Package-mode checkouts used the
  following exact commits and trees.

  | Checkout | Commit | Tree |
  | --- | --- | --- |
  | Builds v6.8.5 | `deccbc3bcf4ed687ecf4d556ebe356fe57148777` | `0285a6dfb4360675021418da2033ffcaf3b4cdf0` |
  | EventStore.PackageMode v5.6.0 | `295b5a6ba584167f21cfef40787477b8814e32da` | `32c0e679697bcaaea104e21477b3aec6555b9a73` |
  | Tenants | `d34f353abb59213ac021e81da6885b78ee3231fd` | `1679d29778073c9527aedccdc919dc18cdc20315` |
  | Folders | `2791d7a82825238da15a1bfb77c544079a7f7d09` | `772b58e3cb751fab352c5b8c4aa6f64b7cbf49a5` |
  | Platform | `80a60039b46ea6bdccd9eeac5091551bc59643fa` | `4b4d0838ccc1bd62fdf71dd7e7ee159d819cdbf5` |

- Restore passed with NuGet audit enabled and the released trust configuration
  (`6de945a18de26a7509d0b293b4eb1bd5f65896d2d42e2fcdacb6bb1aa8adafc1`).
  The Release build passed without warnings or errors
  (`8591aa7e93743e4ac76402f5fa3ad2116e918ba9ffd6bc4b25885a65f2563441`).
  Eight C# suites recorded 3,315 passes, zero failures and one Dapr-gated skip
  (`a9f9d726990c9b0d5e20ea794ccd0374a49f45875a5e1cc09858421c2820dc2c`).
  That restart check passed in the live compatibility fixture. All 46 package
  tooling tests and all six isolated consumers passed (consumer SHA-256
  `2fb5abc51b47174cc91e0c86a4442d740a3b3b62c27faf657fecc90bbb1cb38f`).
  FrontComposer 6.0.1 inspection passed
  (`a20b6d929d735029327274d9e4169a44c971fdde73fa024983dc397eabebe661`).
  Locked npm install, signature verification and TypeScript checking passed.
- The browser driver on Dapr 1.19.1 passed the native main, duplicate-delivery,
  full-replay and tenant-access recovery phases without skips. Compatibility
  smoke passed seven of eight. The actual protected detail route remained
  unavailable because the package AppHost has no `Projects:Reads` selection
  and the local record has no Story 6.7 v4 acceptance for this source. The
  selector requires seven validated security slices and hash-bound native
  receipts for `LegacyRollback`. Full compatibility Chromium, repeat and retry
  phases were not reached. The separate actual-owner phase stopped before
  Chromium in `PackageReadAdvisoryReadiness.WaitAsync`. Projects `DW-80`
  records the owner-path performance work required to fit the existing deadline
  with all authorization observations intact. The driver exited 1 (SHA-256
  `5fd78548be715e1b72905e5d1e4bf5b4bd678167a5c040a3fa8e2c6211d5350e`).
  Hosted Dapr 1.19.2 parity remains open.
- Builds v6.8.5 passed 22 focused contract, environment, pipeline and Linux
  prepare tests (SHA-256
  `1281a208b3446f366cd2d49b7589a36a739e2765fd6ff2b7f26e5acbb0aab697`).
  Four npm and JavaScript reachability tests passed on CiCd
  `b74d2e80b46896a51f72c32387b45163954afb1f` (SHA-256
  `0256e7c2df542f507c389696f3bbe8853706cf6df6f014480b8b503d87771bdb`).
  The post-adoption scanner rehearsal selected 54 Projects sources without
  diagnostics after removing the legacy G-6 action in a private index.
  Full global validation remains pending.
- The [registration preview](../../../../specs/spec-cicd/evidence/18/setup-candidate.yml)
  selects the explicit package-mode checkout and passed render reproducibility
  (rendered CI configuration SHA-256
  `d15f3a39c071dde7e342d1ac37313df149fa1dd8d3a306f6c3244baca5ceb103`).
  Projects still needs complete browser qualification before active registration,
  App delivery and post-adoption CI/nightly acceptance.

### Browser prerequisites, 2026-11-27

- The [Projects read cutover runbook](../../../../../references/Hexalith.Projects/docs/read-cutover.md)
  requires a v4 packet for the intended revision and a rollback proof using
  its hash. The source-mode fixture produces native receipts for 77 cells
  and exercises seven authenticated retained reads. Projects' Epic 6
  retrospective assigns requalification to its maintainer and Test Architect.
- EventStore v5.6.0 `295b5a6ba584167f21cfef40787477b8814e32da` gates scoped
  decode and held metadata dispatch on its Debug build. The exact
  `src/Hexalith.EventStore.ServiceDefaults/Routing/RouteCatalogAuthority.cs`
  blob is `1e7f43a1337573c6a7035700f81128dab1f1965e`. The Projects fixture
  already requests these options. The Release advisory journey needs a
  qualified transport that completes the retained authorization observations
  within two seconds.

#### Projects Story 6.7 v4 requalification

The standalone `run-with-temp` fixture used Debug source references on .NET
`11.0.100` with private Dapr `1.19.1`. The source revision is the staged
candidate's base commit `2067b57d8c72af9f83a404eefd80d33033d51268`. The exact
tested tree is `6b5066ae7b1b6eaf267a6d22476b1d59362c83fd`, including all
14 pinned dependency gitlinks. The normalized contract SHA-256 is
`d0c83bbad389498757c84e3d5f4c7b4a850aa45ba9af64dbf428102f2310c4c8`.
The staged index checksum matched before and after the run.
[Source identity, dependency trees and receipt hashes](../../../../specs/spec-cicd/evidence/18/projects-story-6.7-v4-20261127.json)

| Check | Executed | Passed | Failed | Skipped | Unrun |
| --- | ---: | ---: | ---: | ---: | ---: |
| v4 comparison cells | 77 | 77 | 0 | 0 | 0 |
| v4 comparison cells in the configured rollback run | 77 | 77 | 0 | 0 | 0 |
| Authenticated retained reads after explicit rollback | 7 | 7 | 0 | 0 | 0 |
| Focused host, client and identity tests | 7 | 7 | 0 | 0 | 0 |

The production selector chose `Supported` for the hash-bound v4 packet.
Explicit `LegacyRollback` on that packet produced seven HTTP 200 reads with
current authority and persisted no-domain-write proof. Removing one required
legacy security slice selected `Unavailable`. The regression control also
selected `Unavailable` and the previously selected mode stayed `Supported`.

| Artifact | SHA-256 |
| --- | --- |
| v4 packet | `34d5c974bf3ac9360a65b2e39e82cf07a48e997f17f876622c7dc16c47c4ea7f` |
| Rollback proof referencing the v4 packet SHA-256 | `184f3bf8d7685a13200600eb322713721ec63da0fd96694c391311c338037606` |
| Native matrix xUnit XML | `0c22601dd5b69a6c49da4ea3800cf017fe00016d7ad569844657bcf05c3f6fb0` |
| Native rollback xUnit XML | `57639d29368a2090c8a54b80382ca9b4c68dd06a2f7541b270cc8838eecdbef7` |
| Source manifest | `17f4f18c7925f181931199213b928065142546f8bf468c0f4c21ae95aa8ed54c` |
| Handoff archive | `31314c59afea258561638089ce7673f4d1bb8242af7660e249f2a8b747a56140` |

The initial client filter discovered zero tests. The corrected exact-method
run passed all three client checks, and both receipts are retained. The
source mapper returned `prepared` with diagnostics `HXW011` and `HXW010`.

The local `projects-story-18-v4-evidence-20261127.tar.gz` archive sits alongside
the repository checkouts for the Projects maintainer and Test Architect.
The source-mode run preceded the acceptance decision below.

The handoff verifier reproduced the recorded packet, rollback and native
receipt results from the archived artifact directory. A copied Git index
resolved to the exact staged tree above, and the archive digest matched.

#### User acceptance, 2026-11-27

The user accepted the Story 6.7 v4 handoff for Projects base
`2067b57d8c72af9f83a404eefd80d33033d51268`, staged tree
`6b5066ae7b1b6eaf267a6d22476b1d59362c83fd`, packet SHA-256
`34d5c974bf3ac9360a65b2e39e82cf07a48e997f17f876622c7dc16c47c4ea7f`,
and rollback proof SHA-256
`184f3bf8d7685a13200600eb322713721ec63da0fd96694c391311c338037606`.
The decision covers the 77 source-mode comparisons, seven authenticated
rollback reads, and their bound native receipts and persisted-state checks.
Release/package browser qualification and CiCd registration remain open.

#### Independent Test Architect verdict, 2026-11-27

**PASS.** Murat, BMAD Test Architect, signs off on the Story 6.7 v4 source
handoff for Projects base `2067b57d8c72af9f83a404eefd80d33033d51268` and
staged tree `6b5066ae7b1b6eaf267a6d22476b1d59362c83fd`. The decision binds
packet SHA-256 `34d5c974bf3ac9360a65b2e39e82cf07a48e997f17f876622c7dc16c47c4ea7f`
and rollback proof SHA-256 `184f3bf8d7685a13200600eb322713721ec63da0fd96694c391311c338037606`.

An independent `run-with-temp` audit extracted the hash-verified archive,
reconstructed the archived patch in a private index, and matched all 14
dependency commit/tree pairs. It matched the 77 distinct cases in each matrix
to the production operation/scenario list and the named native xUnit test.
It reconciled all seven HTTP 200 rollback reads with the second matrix by
operation, correlation ID and response. Each read retained current authority,
required native membership, and equal byte hashes and ETags across 27
persisted records, with zero unexpected SDK writes. All nine native tests in
the six bound receipts passed with zero failures, skips or unrun tests. The
separate empty-filter receipt remains recorded as a discovery attempt.

The reviewed handoff receipt SHA-256 is
`7e899e0a4aa131a3e0021f702a8a46263def49ff554129fed866fa815e5724b4`.
The matrix producer blob is `665ac23c0d16f811208a3da80aa5af1bdb615015` and
the independent audit result SHA-256 is
`49417c2347a6e5bda1f6a7dc7bdd145abd4e1966fe8829b11d28f8ee993a7ad2`.
This verdict releases the source evidence for the isolated compatibility
browser lane. Release/package and adoption gates remain open.

#### Pre-adoption ownership verification

The base commit `2067b57d8c72af9f83a404eefd80d33033d51268` and candidate tree
`6b5066ae7b1b6eaf267a6d22476b1d59362c83fd` have identical Git modes and blob IDs
for the workflow, CI configuration, Dependabot, instruction and settings
paths, with the same Builds gitlink
`a6abb7908ec38dcb3fbd99d69e7ed29ae25794d2`. Comparing `.gitmodules` blobs
`bd26b49368994f97e8b053b790411b012145a78b` and
`28be8b5f3b15b169ea073b5eb93e6ced664250e6` byte for byte confirmed that the
candidate adds only the approved `Hexalith.EventStore.PackageMode` section.
The shared path-and-module projection SHA-256 is
`8fb56be5c8a2d1af7515f9e97535b63f8f8606394ac1f0770fc70c7fa587081a`.

### Release/package browser requalification, 2026-11-27

The standalone `run-with-temp` job rebuilt Projects base
`2067b57d8c72af9f83a404eefd80d33033d51268`, staged tree
`6b5066ae7b1b6eaf267a6d22476b1d59362c83fd`, with .NET 11.0.100, Node
26.4.0 and Playwright 1.65.1. GitHub readback confirmed the Projects base was
still `main`, EventStore `v5.6.0` pointed to
`295b5a6ba584167f21cfef40787477b8814e32da`, and Folders
`2791d7a82825238da15a1bfb77c544079a7f7d09` was reachable from Folders `main`.
The five direct checkout identities match the Release/package table above.
The browser lockfile blob is `a57537efd4f9a0960858fd1d6761dd2ef13786c5`,
the driver blob is `c05e13a55a490a54e4d7c836179416aaca89220a` and the
actual-owner browser specification blob is `c09b31faeddd8d701923b6fd2c20c2a7707411ae`.

| Check | Outcome | Log or result SHA-256 |
| --- | --- | --- |
| Released Builds v6.8.5 Dapr archive verification | CLI 1.19.1 and runtime 1.19.2 archives verified against blob `b8f2dde95a78fd750200991e495a31ebbb0c3add`. | `0abef3bbda8a84f77f0cd61910823768db071f90cbe6ad640702539e908ee403` |
| Trusted audited Restore | Exit 0. | `90cc7cb0e3813db3afa9671b4ace604394e14554fa602066474bf3473f002cee` |
| Analyzer-enabled Release/package build | Exit 0, zero warnings and errors. | `5d2fff9ded45ed7cd37074a47dab4760fef4ecfc6e27cc51a7a0ec0c5d8b71c6` |
| npm lock and signature checks | Exit 0 for locked install and signature verification. | `54d26afcfdd511f6e28011e09278646926b0a27373b914452cf279f67799e795`, `2398fdccabfc01c506fdb9b533ab2d74dffda14f18594d95fe7d2c2d9428c3f6` |
| TypeScript and Chromium setup | Exit 0 for both. | `7c9d1fd4106c42b1dc2d3fe817493910eb1bf28e39e82213b1901e2a440861e9`, `80b4ee2c721e7ae8e953ab6d2007596552636db146bb2442ebe5c9739ff394dd` |
| Released audit lint | Passed on the exact staged tree. | `b79322e229d97c5bfe75e715c2f8631582fe7ae0999be9c7caaa03de45a52b57` |
| Released and Projects commitlint | One disposable commit `0fafab09fb14175f2ad2db29c0c08bd03b97d31a` passed with pinned npm installation and signature verification. | `1c400bbde50d5aca32554dcc43ff15c5aaede47b2385d8f3be34066e46dbb43d` |

The commitlint probe used the exact message `build(cicd): prepare Projects
shared pipeline migration` (SHA-256
`948e69952e90807c6570ea15fa77d338345ec167d22f6944d10f9c8a7fb95780`). The
released guard lock blob is `58ba60b48f1ef0d0f5b43a36d511779be25cb4c5`,
SHA-256 `5741670cc02027a35ffa002c24e7b99162addade92016cda0995d5b813e49ca0`.
The final fresh range still requires pre-push readback and verification.

The disposable UI's ordinary `appsettings.json` selected `LegacyRollback`
with the accepted packet, its SHA-256, exact source revision and contract
fingerprint. Aspire launched the prebuilt UI with no environment name, so
the base configuration file supplied these values. Config SHA-256
`c6df573636431ccebf6b2a4954663313b0e67c26b3ddba71f9ae29ecc0f2dffb`.
Compatibility smoke passed 8/8 with zero skips, including the protected
detail route before and after reload under the server-side token relay.
The authentication test blob is `cbeeb9a4c0a56c5238344251addce4f46a0c9903`,
and smoke log excerpt SHA-256 is
`1de5a70954cd92693c009915f5a83acd6a7fdec33502aff7cc5f05dd5010c6e9`.
The unchanged Release SDK host/store-client restart test also passed 1/1
with zero skips (log excerpt SHA-256
`2764be0b13c8779429e9043c9b14c5ec5650596fb21c026c478126ab8b2afd59`).
The restored AppHost and Server resolved published EventStore 5.6.0
packages (assets SHA-256 `2ffadd244da5341e8b7e9b4a13a48948cf807a47f011848dd644a9d626f1ac28`
and `ad0719b12590eade7705dc412f0e89d8bc68d5e3c7f2ebe63b5999ffd20fd070`).

Full compatibility Chromium collected 146 tests with 90 passed, 56 failed
and zero skips. The 27.7-minute Playwright result SHA-256 is
`978b552548639a288e3d251125374b402fee52cb6ecc340f8ef523de859f703e`.
The full run's protected-detail authentication case failed during Project
creation acceptance after 30,000 ms. Other failures include missing
`project-detail-section-audit`, `project-detail-section-references` and
`project-detail-section-resolution`, plus inventory axe rules
`label-content-name-mismatch` and `target-size`. The failure report spans
14 specs, including all five File Reference cases. The driver's repeat,
retry and final compatibility persisted-state check were unrun after
Playwright exited 1.

**Compatibility gate owner and resume evidence.** Hexalith.Projects owns
the UI, browser fixtures and seed path. Resume with zero-skip results for
the unchanged smoke, full, repeat and retry suites, and a passing final
persisted-state check. The native and browser failure receipts must identify
the exact source and runtime tuple. The positive explicit rollback smoke
result remains valid for its recorded tuple.

The first package driver used Dapr 1.19.2 sidecars (executable SHA-256
`96d2a0aeaafc8993ed41151e184e2b1c67dc03fc21c9ba561c92e34cb5696596`).
The staged AppHost's Builds Module CLI 6.4.2 embedded catalog selected Dapr
1.19.1 for Sentry, placement and scheduler. The full driver exited 1
(runtime log SHA-256 `28cfae8b3e78e8a952776d121d4267cb59b10e83d9430d0f5bd86b8584e7ca06`).
Its four native phases recorded zero passes. `main` and `full-replay`
canceled in Folder seed `SendHumanAsync`, `duplicate` failed in
`VerifyBootstrapAsync`, and `tenant-access-recovery` canceled in
`VerifyTenantAccessRecoveryAsync`. The actual-owner browser phase also
canceled in `SendHumanAsync` while submitting the second Folder create.
The mixed-version run reached neither Folder advisory readiness nor its
Chromium case.

#### Actual-owner Folder lane with Dapr 1.19.2

The focused `run-with-temp` retry used the same Projects source tree and
direct checkout revisions. It passed `-p:HexalithBuildsModuleCliVersion=6.8.5`
to select the released tooling package whose embedded catalog sets the
control plane to Dapr 1.19.2. The compiled tooling assembly SHA-256 was
`421e3755833f5da5aa9cc2140d976f53f532e12c4b54977b53d57e0f93e01a77`.
The temporary phase selector called the existing `RunPhaseAsync` browser phase
through the standard `npm run test:package` entry point. Its diff SHA-256
was `1df7eb67b6df5fe585d223e344d7558473045aebb4d29e4533fc503835572a30`.
The phase, owner and browser assertions were byte-for-byte the staged ones.
The two-second executor deadline is in blob `89eb6ece32e451de54de36655866d1188ee7de2a`.

The first standalone launcher aborted with `TargetInvocationException`
before creating the fixture, exit 134, SHA-256
`28d16f285895a8dd2c704f15b4dae4a482e4da0d2138f304272f095e1bb71770`.
The normal-driver retry passed trusted audited Restore (SHA-256
`5693dd63b68aeca9492bc19a7de11e58a8bc5a48c4d0b0321c6c60e60eb2b774`) and
the Release/package build (SHA-256
`d743e63c4ab8646343d699c54788e7a8d2e384349fa3fb98f984c1edf9526ea7`).
Locked npm, signatures, TypeScript and Chromium setup passed again.

The running sidecar executable matched the verified 1.19.2 binary. The owned
Sentry, placement and scheduler images all used 1.19.2. The authenticated
bootstrap delivery receipt SHA-256 was
`65a754e7c00826f3282c337d2e09beb821d0f81e6ab52f176c6cfb6d48e0b31f`.
The fresh writer protocol activated, and both foreign-tenant Folder/Project
seeds completed. On the primary tenant, `CreateTenant` and `AddUserToTenant`
completed. The authenticated read of the persisted membership stream then
canceled at `PackageReadFixture.SendHumanAsync` through `StreamAsync` in
`SeedAsync` (`POST /api/v1/streams/read`). The fixture source blob is
`125e69e4ed64dc8ba5a353eea52b8a56e92174fc`. Gateway diagnostics included
`RouteCatalogUnavailableException`, `DaprException` and `RpcException`.

**Actual-owner gate failed.** The focused runtime exited 1 with
`browser:TaskCanceledException` (log SHA-256
`ff9ea51908cf99fc95a02080a97dc4b6f07b402e9815401fcc47a91c5b127c1d`). The
advisory readiness observer recorded zero requests, and Chromium ran zero
actual-owner tests. The runtime observer confirmed zero remaining owned
control-plane containers (result SHA-256
`21714bfaaed11bcd27895af8ddd6585ebdef048f0dcb38eef3e6d83fcf366f3a`).

**Owners and resume evidence.** Hexalith.EventStore owns the Gateway stream
transport. Hexalith.Projects owns the seed fixture, with Hexalith.Tenants
owning the membership source. Resume with an authenticated HTTP 200 Tenant
stream read and the completed membership event, followed by the unchanged
owner projection and persisted seed checks. For `DW-80`, Hexalith.EventStore
and Hexalith.Folders own the delegated transport and owner authorization.
The positive single- and multiple-Folder readiness observations, actual
Chromium case, authorization observations and before/after persisted-state
checks must pass on Dapr 1.19.2 with the existing two-second deadline.

**Story 18 remains in progress.** The browser failures hold the preparation
push and active CiCd registration. App adoption, the normal Builds checker,
adopted CI and the qualifying nightly outcome remain pending.

### Scanner diagnostic, 2026-11-27

On CiCd `554f61708709fc6d708064fd7a528d3b8d84a026`, tree
`a04d1849bc90589619912522f0567ce04f7fe5ee`, the locked `tools/tests/test_scan.py`
suite (blob `66be99bef05b3cc19dc5c7394f38446972bb1c35`) ran offline on Python
3.14.4. The diagnostic was stopped after 141 seconds, with 46 passing cases,
while the next PowerShell discovery case was executing. Exit 143, log SHA-256
`68dd4d796e6d6668ac6c9f44b0a20dbfb6704884ed5d1e5fc3845fa445cf4b8f`.
A simple noninteractive PowerShell 7.6.2 startup took 15.166 seconds with its
update check and telemetry disabled for that process. The full scanner and
global validation results remain pending.

The complete scanner suite subsequently passed on CiCd
`6803c761d5979b0c7639b3b762f3a0d53fdbff9e`, tree
`5db92e398b50280cd9bca60cc8055a96a362b100`, using the test blob
`f7d216cdcda15aaf9d01ed3ed025e7b2bd80c9dc`. Python 3.14.4 ran 228 tests with
zero failures or skips in 286.807 seconds against the existing 600-second
budget. The locked run verified the detector's npm signatures and exited 0.
Log SHA-256 is `56d460136711867f59915fc41d058cf0c006fcbbe471375b4cba8bd2f0a56b86`.
The full global and live-module validation verdict remains pending.

### Folders owner qualification, 2026-11-27

Folders `2791d7a82825238da15a1bfb77c544079a7f7d09`, tree
`772b58e3cb751fab352c5b8c4aa6f64b7cbf49a5`, is reachable from cached
`origin/main` and has the previously recorded hosted CI and contract-spine
passes. The actual Server supplies the catalog through `FolderServerCatalogAdapterSource`
and the shared implementation in the `Hexalith.Folders.EventStoreExtensions` project.
Both focused tests passed, covering all 19 declarations and all 36 golden
cases for the 18 retained commands. The golden fixture blob is
`4f3030f2b5d9fe25b51c997736274da9a9a64dac`.

A standalone local clone with its released Builds `v6.8.1`
`bf8a28b4bbcec619e8d9764d335f786f2bafb69e` passed trusted audited restore and
both analyzer-enabled Release/package builds without warnings or errors.
The gateway suite passed 128 tests. The ordinary Server suite passed 1,564,
with eleven explicit Keycloak cases delegated to the separate component
wrapper. Both suites had zero failures and zero skips. The ordinary run
exited 0 with log SHA-256
`dd5633f0d262e9fef21dfb526089dcfe379baac1f4fc79d98261603d3a67739f`.

The separate complete Server run used the Folders-pinned Platform
`3848af49f9afc91b174b4c716751fe49cb15dbba`, tree
`82497215aa4b3cdacdd96ace2c4dfdd8bc9ff5f1`. The provider built and passed
all 23 Maven tests. The existing `run-complete-project-tests.ps1` wrapper
ran the full Release assembly against private Keycloak 26.6.4 and passed all
1,575 tests, including the eleven explicit cases, with zero failures, errors,
skips or not-run results. The verifier observed zero remaining containers and
temporary paths. The run exited 0 with log SHA-256
`bb9ccd5f42bf1c5b6f7ee0d3a47de478dc7b253adfbb246e9bc49745536552fb` and
sanitized xUnit XML SHA-256
`49d879685ce3359d1695d797d0d6867c39553c9b78a30e7d74da51f3a5600610`.

### Projects cutover inventory

On cached Projects main `2067b57d8c72af9f83a404eefd80d33033d51268`, legacy
`ci.yml` blob `52a6ddda4139380c6e9d50d1fc95f5282d0ebd7c` and `release.yml`
blob `e91973d9d3c62c2114d3c5ef7ee6b9e551e185d8` still use the paths below.
Apply the cleanup after authenticated delivery replaces those callers, from
current adopted main and with the normal Builds checker before push.

| Legacy caller | Cutover |
| --- | --- |
| `ci.yml` jobs `workflow-gates` and `g6-current` | Remove `tests/tools/run-ci-workflow-gates.ps1`, `tests/tools/test_release_workflow.py`, and the workflow-reading portions of `test_run_ci_workflow_gates.py`, `test_run_g6_candidate_gate.py`, `test_run_g6_ci_gate.py` and `test_g6_mapper_build.py` in the same directory. Retire the jobs' story-evidence and agent-tooling checks. Keep unrelated local tooling and its behavioral tests. |
| `ci.yml` job `project-gates` | Retire `tests/tools/run-openapi-fingerprint-gate.ps1` once the shared unit stage runs the full `Client.Tests` suite, including `ClientGenerationTests`. The adopted `after-unit-tests` action calls `scripts/check-frontcomposer-output.py` against the prepared Release output. Keep generator-warning refusal and the actual package inventory, dependency, payload and isolated-consumer checks in the retained package hook. |
| `ci.yml` job `g6-current` and `release.yml` step `Acquire reviewed G-6 catalog` | Remove `.github/actions/prepare-g6-catalog/` before the first post-adoption scan. The 21 deterministic support methods and `IdempotencyAdmissionOq8PostgresqlTests.ProductionMatrix_IndependentProcessesPreserveAuthorityReplayExpiryAndLeakageInvariants` belong to EventStore's product suites. |
| `release.yml` steps `Install npm dependencies`, `Verify npm dependency provenance and signatures` and the `semantic-release` invocation | Remove the root `package.json` and `package-lock.json` after shared release takes over. Keep `tests/e2e/package.json` and its lockfile for the nightly fixture. |

The qualified product hook uses FrontComposer Inspector 6.0.1 from Projects
commit `7a9237b8b1f15015ffb996a7a01523a52ee7bf76`. The original design names
6.0.0. The adopted hook depends on Builds for tool restoration and inspects
the retained generator output without a build flag.

A fresh offline render and render check in scratch reproduced the Projects
registration preview using CiCd `554f61708709fc6d708064fd7a528d3b8d84a026`
and Builds v6.8.5 `deccbc3bcf4ed687ecf4d556ebe356fe57148777`. The rendered
Projects CI configuration SHA-256 is
`d15f3a39c071dde7e342d1ac37313df149fa1dd8d3a306f6c3244baca5ceb103`.

The current CiCd snapshot `6803c761d5979b0c7639b3b762f3a0d53fdbff9e` also
passed the baseline render and local global checks for App inventory, reviewed
coverage, committed inputs and outputs, schemas, and caller interfaces.
Adding the inactive setup candidate in scratch produced exactly five Projects
files and preserved all seven existing renders. Render check, schemas, and
caller interfaces passed for all eight registrations. The preview reproduced
the CI configuration digest above. Setup SHA-256 is
`db5d710f2be6596755dd8dd63a5b2864cbd5dad4753ea454cf7f01117be15068` and the
verification log SHA-256 is
`97fb6bac0a6cba186232ff10865ac256f87013e1ee6b1c4997b385c67fb087d3`.

### Local qualification refresh, 2026-12-02

- The standalone Projects checkout and its cached `origin/main` both resolve
  to `055dd9921c0586b8170eda63d3e4e0c0c616264d`, tree
  `f5eac4932b9e4a1b4286b375c80871d36856688c`. Both product hooks and the
  package fixture projects are already committed there. The historical staged
  candidate was not replayed over the newer G-6 successor changes, and the
  previously accepted v4 packet remains bound to its recorded source.
- The standalone Release/package run checked out these direct dependencies
  from the current Projects source, not from the historical registration
  rehearsal.

  | Dependency | Commit | Tree |
  | --- | --- | --- |
  | Builds | `dd392e1da66ed5c89bcce27ff6979639ceae4e37` | `a5d1a36629530604d9d2b6040f9665b394071ad0` |
  | EventStore.PackageMode | `c9098cd83a7ba600907c6ad7a5747530f8121ea3` | `c450b8e169e16c797fcadfd412dce89e515f34e1` |
  | Tenants | `793d805d7220fc0e40f8d4bedcd371bd480e9927` | `c2263dd0ad8bac421179cab7399682d778baa583` |
  | Folders | `37da86751ec255e68cd8d51277b0aeef8b715eda` | `4c2641465dd049dd201c53382fb16ee97633fe5d` |
  | Platform | `48560933950907204433377fb590fd4858aa01a7` | `30673fdb0376a9a2630df60c72cf60b9380400c5` |

  Audited restore and analyzer-enabled Release/package build passed without
  warnings or errors (log SHA-256
  `d4b8fca0b0afb3eaf6ff90563db517859b72f60cb2c7f286bb0764edb7e1413f`
  and `2662e378a68e624b9bc159ec0026cc9e0c4239cf4e7341523268b2f555a1427b`).
  The nine C# assemblies discovered 3,435 tests. There were 3,432 passes, two
  Platform failures described below and one Dapr-gated restart test skipped
  (suite receipt SHA-256
  `f4d16698d97b2abb4225c9bbb1ed0fc714c7b3bc879251dd6c970754b6bfd61d`).
  A focused run of the 92 fixture controls passed with no skips (log SHA-256
  `87a9d5819355d42379883c9f1bdfe465753e2e9f8989d9045a3ed7d4713d6f5f`).
  Locked npm install and TypeScript checks passed offline. All six candidate
  packages passed inventory and payload checks. The module tool restore and
  isolated package-consumer restore could not reach NuGet in the offline job
  (log SHA-256 `04ac904178203775458478a19500279f9b0615a1eb0e65aa886860f0289afc01`
  and `48668b4ff0e2bcb53b437c419b0c1fffb055e8ab617fbd415cc61b57618dc065`).
  This does not qualify the inspector or isolated consumer hook.

  The package AppHost still resolved published EventStore 5.6.0 libraries
  and Aspire 17.0.0 (assets SHA-256
  `937f4ca0edd64bfa6d0155cb47358cedf138e40c2ac4735e9682fb4ef8b231c9`).
  Its compiled Gateway source, however, uses the current package-mode
  gitlink, not the previously approved EventStore v5.6.0 source commit.
  The `SubmitCommandResponse.cs` blob changed from
  `167f128a4353645da6111c0fe268dfff456a1862` to
  `3f428b4e251edffe4e829863405386062e779f1e`, adding
  `ResultPayloadOmissionReason`. Record and requalify the intended Gateway
  source before using this run for adoption. Neither gitlink was changed.
- An inactive preview from CiCd `0a57e336a36db0fc6c51d7681add07286ba83b83`
  and Builds v6.12.4 `a22f775d9a96b6cf5e4f065bf8ed24106577ba99` used the
  existing setup candidate (SHA-256
  `db5d710f2be6596755dd8dd63a5b2864cbd5dad4753ea454cf7f01117be15068`).
  It generated five Projects files without changing any of the eight
  registered modules. Render reproducibility, schemas and pinned caller
  interfaces passed for all nine registrations in the preview. The Projects
  CI configuration SHA-256 is
  `6d5b8b685540e88896de8795c7e0506ec9fa476f2d001c4ad25e8f3ee4325c5c`.
  The locked offline renderer suite passed 53 tests without failures or skips.
- Local discovery with the locked TypeScript parser selected 56 sources from
  the Projects commit and refused only the still-active legacy G-6 action at
  `.github/actions/prepare-g6-catalog/prepare.py:47`. Simulating the approved
  post-adoption removal in a private Git index produced tree
  `7451339e4d35205916d20d1bde53050c3ed4ee92`, with 54 selected sources, zero
  diagnostics and source manifest SHA-256
  `8838a230abe99a29430e83cc54a4ab8636515b9c587fa51194f7f930b25c1a5e`.
  This was a discovery rehearsal, not a hosted duplicate-scan verdict.
- The new `Hexalith.Projects.Platform.IntegrationTests` native suite is in
  the CI solution and is selected by the preview's default integration
  classification. Its two tests failed `HXT106` without
  `HEXALITH_TEST_ENVIRONMENT_PATH` (log SHA-256
  `3e906441b43faf7516b77b17cb1e183a773e23c2ab23780d8dff4bdb69dd945f`).
  Projects manifest blob `44148c0379abe93e6558da390d672cd2137d3663` declares
  `durable-story-7-1` as a source suite. A direct check with the pinned
  Builds integration runner, blob `ea4f7371c80b5d002aff4da0ef513e30ff299a2f`,
  refused it with `integration requires declared package suites`. Before
  registration, qualify a lifecycle that supplies the real runner-owned
  descriptor and runs both native checks. Do not silently drop either test,
  fabricate the descriptor or change the declared mode without qualification.
- The unchanged nightly fixture ran with Dapr 1.19.2 sidecars (executable
  SHA-256 `96d2a0aeaafc8993ed41151e184e2b1c67dc03fc21c9ba561c92e34cb5696596`)
  and 1.19.2 control-plane images. `main` canceled at startup. During
  `duplicate`, the EventStore Gateway's `ObservedRouteCatalogHost` refused
  activation because installed owner operation schemas or eligibility differed
  from the proposed generation (Gateway blob
  `d04eeee46c5491c34c7d8957c32cf637cc0b91ae`, diagnostic SHA-256
  `db8114c9f73a260ec7145903151a75c9208324cb19f86678890ee855301a88ae`).
  This proves an inventory mismatch, not which operation or source change
  caused it. `full-replay` started but was interrupted. Tenant-access
  recovery, compatibility and actual-owner browser phases were unrun. No
  native scenario passes or Chromium cases were recorded (exit 143, log
  SHA-256 `d02a7a842b9797c4f179a4dbdfcbb1ee81dd08d532796fdb72251a88af9da31e`).
  Scoped cleanup verified zero remaining fixture processes or containers and
  no scratch directory (receipt SHA-256
  `a011126cc4233040ab091a2e1025e48683908cfae7e7fbce3e802625c82b40a9`).
- Story 18 remains in progress. Reconcile the Gateway and owner catalog
  observations, qualify the current read-routing evidence and unchanged
  browser suite, and supply the real Platform test lifecycle before
  registration. The bmad-build implementation step permits only local work.
  Active registration, hosted validation, App delivery, the normal checker
  and post-adoption CI/nightly acceptance remain unperformed.

### Fixture shutdown and Gateway alignment, 2026-12-02

- The local Projects fixture now coordinates SIGINT/SIGTERM through the
  driver, awaits current-phase disposal, and does not allocate another phase
  on cancellation. Package-only AppHost cleanup also checks the phase's
  isolation ID, private mTLS mount, full Docker ID, control-plane role and
  nonpersistent DCP label before removing a leftover session container.
  No production code, existing assertions, pins or owned policy changed.
  The local patch is against Projects commit
  `055dd9921c0586b8170eda63d3e4e0c0c616264d`; an isolated index reproduced
  the candidate tree `6b55a3feedc3c68c5126adee3888c0f4fe200ba4`.
- Scratch qualification used the previously approved package Gateway
  `295b5a6ba584167f21cfef40787477b8814e32da` (tree
  `32c0e679697bcaaea104e21477b3aec6555b9a73`), Builds v6.12.4
  `a22f775d9a96b6cf5e4f065bf8ed24106577ba99` (tree
  `ed15e8a3664c93d69ef065eaa620b219f0b61eba`), and the Tenants,
  Folders and Platform pins recorded above. The final patch passed audited
  Release/package restore and build with zero warnings or errors, and all
  99 focused C# controls passed. Restore, build and test SHA-256 digests are
  `32495d6b48d7d86342e087fb1c99638f35f83fcefb9b0bbb285fad7898f04e9f`,
  `3f6d2347d0089b0ae1bc6b153a0a8a99e5afbad5f2bc771cb160c1b293f7f3c6` and
  `cf358e8c6d92515aaa87ba5d0ff40ec0d10cb7022e40cdfc66b6c7fae3b6ee34`.
  Live startup SIGTERM exited 1, started no next phase, cleaned up all
  three fixture-owned Dapr control-plane containers and private scratch, and
  preserved a foreign Keep container. The observer verified DCP process
  drain after 27.67 seconds without forced cleanup. Signal receipt SHA-256
  is `20e7468289b915a47fee1eeb619c21028a108ffd4d0f4a0fa056f0e221553d23`.
- On the same dependency tuple, an earlier cancellation-only patch ran
  the standard `npm --prefix tests/e2e run test:package` with verified
  Dapr 1.19.2. The prior catalog refusal did not recur. Native `main`
  passed all nine controls and `duplicate` passed its one control. The
  local diagnostic deadline interrupted `full-replay` during authenticated
  seeding after bootstrap and writer activation. Tenant-access recovery,
  compatibility and actual-owner browser were not run. The observer removed
  six residual control-plane containers, which prompted the final teardown
  change above. Runtime SHA-256 is
  `1cff6beb7a9869d3e2a9b5c46f173c35133a5a7cd79fa3d4abb67caa7e60453b`.
  Those runtime results do not qualify the final patch, and neither the
  current nor the previously approved Gateway pin was changed in Projects.
- Before registration, run the unchanged package driver on the intended
  final tuple with the current-source read-routing and rollback evidence.
  Separately qualify the real Platform topology lifecycle. Builds v6.12.4
  native build sealing selects only package-mode profiles, while Projects
  declares `durable-story-7-1` in source mode. The shared integration stage
  alone does not supply the required runner-owned descriptor. Do not mark
  either native test as covered or remove it from the lane.
- The released Builds CLI 6.12.4 source runner also refused this profile
  before startup on clean Projects
  `055dd9921c0586b8170eda63d3e4e0c0c616264d` with all 14 committed
  direct gitlinks. It returned exit 3, `HXP020`:
  `parties: identity.dependencies: owner declaration is unavailable.`
  The Parties gitlink contains a manifest, but the normal composition's
  reference-owner selection and `--with-owner` both support only EventStore,
  Tenants and Memories. The runner needs an owner-supported composition
  that loads the Projects closure, not just another checkout of Parties.
  CLI assembly, diagnostic and evidence SHA-256 digests are
  `ba596a8016fb32b8e1bea4e0185c408f2709db78fb0d47518dc482c5422e204d`,
  `55faf1bf348396291a981a80d78144cb7ae1e19b1efc85afd9e8ca56b694f98f` and
  `8a3e3029cb8d725fbb856069ae24e519c872707a179feb942c39c23ca7ba1bc4`.

### Projects `1cf7346b` and Builds `v6.13.0` cohort refresh, 2026-12-02

- Projects `main` advanced to `1cf7346ba3cf1cb5b25a577cb119c09323455f6c`
  (tree `521ec2fac917f87693abb026a8a737d33a25bfde`), which includes the fixture
  cleanup commit `a27d80de5c62afbecbdddac3cda22ce8a78cd73c` (green legacy CI
  run `46835590574`) followed by a submodule sync commit whose
  [legacy CI run `46839337308`](https://github.com/Hexalith/Hexalith.Projects/actions/runs/46839337308)
  failed `Restore` with `NU1109`: `Hexalith.Builds` `v6.13.0`
  (`46ccf74424acb17366f556aec3222ad2b6c8d99f`, tree
  `5945a55fa2e572228d6ab8dd0f3cfbe793d444c8`, `Props/Directory.Packages.props`
  blob `c12a1e0d413dd0c388d8ff51400b927e7885af08`) bumped `HexalithFoldersVersion`
  to `2.4.0` (requiring `Hexalith.EventStore.* >= 5.8.0`) while retaining its
  stale `<When>` override pinning Projects to `HexalithEventStoreVersion=5.6.0`.
  Projects `1cf7346b` also moved `references/Hexalith.EventStore.PackageMode` to
  unreleased `21f66f7916c5a5e436d5ca53ac5461d63079265a` (past `v5.8.0` and
  breaking `9fd733c39`).
- A standalone `run-with-temp` probe on Projects `1cf7346b` with released
  `Hexalith.Builds` `v6.13.0` (`46ccf744`), `Hexalith.EventStore` `v5.8.0`
  (`b100b81c756c257dd3b58fe21a465890323d1680`, tree
  `e3a930f2f22e84024a01bcf3f493364bb9910261`), `Hexalith.Folders` `v2.4.0`
  (`153124f7195a86f62201298e953f86a505803bd1`, tree
  `76ed53c433f0da71a08d723119071ed4c8a5da5a`), `Hexalith.Tenants` `v8.1.3`
  (`793d805d7220fc0e40f8d4bedcd371bd480e9927`, tree
  `c2263dd0ad8bac421179cab7399682d778baa583`) and `Hexalith.Platform`
  `5e513e0f8802f371b9e91489afad5a33c1304e31` (tree
  `7acd6e4ffd3b6f2d0d1727933d70c1bdf45bda36`) exposed a three-way
  `Hexalith.McpCli.Abstractions` mismatch when moving to the `5.8.0` cohort:
  `Hexalith.Builds` `v6.13.0` defaults to `5.0.3`, `Hexalith.Folders`
  `Directory.Packages.props` (blob `1ec2121b6914cb115ed877e961ed83c6b13de704`)
  defaults to `5.0.0` under `UseNuGetDeps=true`, and `Hexalith.Tenants`
  `Directory.Build.targets` (blob `3b4db70dda26f4f30167420d5d0fe8ff3b3d69d9`)
  requires exact `5.0.2`.
- Passing `-p:HexalithEventStoreVersion=5.8.0 -p:HexalithConversationsVersion=2.3.0 -p:HexalithTenantsVersion=8.1.3 -p:HexalithMcpCliVersion=5.0.2`
  in the disposable workspace passed trusted audited Restore (log SHA-256
  `3d83e0eeda10d5d41107cf3bb32c1d9c7fadd547b9c454dc81d1cf1e4bcfef9d`),
  analyzer-enabled Release/package Build with zero warnings/errors (log SHA-256
  `64d4185bfa42525ba4d0a7a342b6d1943057ad41feb69ced3097f0213cce15a3`),
  FrontComposer `6.4.0` retained-output inspection (62 generated files, zero
  warnings/errors), and all eight non-Platform C# test suites (3,439 passed,
  0 failed, 1 Dapr-gated restart skip).
- In a second disposable probe with scratch catalog alignment,
  `scripts/check-package-dependencies.py` packed all six candidate packages and
  then failed manifest version checks because `tools/release-packages.json`
  (blob `de96f5358a4a02ede523f8abb2c82ed6d7f2b8ae`) still pins
  `Hexalith.EventStore.Contracts` (`5.6.0`) and `Hexalith.McpCli.Abstractions`
  (`5.0.1`), and `scripts/_consumer_packages.py` (blob
  `03e5c640e2da13acd08b277720baad56f9229a3c`) pins `Hexalith.EventStore.Server`
  at `[5.6.0]`. Moving package mode from the 2026-11-26 approved `v5.6.0`
  Gateway pin to `v5.8.0` also requires an explicit decision and coordinated
  catalog/manifest updates across Builds, Tenants, Folders and Projects.
- `Hexalith.Builds` `v6.13.0` retains both Platform-suite blockers unchanged:
  `Github/run-module-integration/run_module_integration.py` (blob
  `ea4f7371c80b5d002aff4da0ef513e30ff299a2f`) still rejects `mode: source`
  (`durable-story-7-1` in `module/hexalith.module-manifest.v2.json`, blob
  `44148c0379abe93e6558da390d672cd2137d3663`), and
  `src/libraries/Hexalith.Builds.Tooling/Runtime/CompositionQualificationOwners.cs`
  (blob `1346fd2c754460a7a13bd8692ed4dd858624d170`) still restricts
  `--with-owner` to `eventstore`, `tenants` and `memories`.
- `tools/render.py --check` passed on the clean CiCd tree (`48c94f29`). Story
  18 remains `in-progress`: active registration, App delivery, post-adoption
  cleanup, normal `check.py`, adopted CI and genuine nightly acceptance remain
  blocked by the package cohort conflict, the Platform integration lifecycle,
  and complete compatibility plus actual-owner browser qualification.

### Blocker 1 cohort alignment (`EventStore 5.8.0` / `McpCli 5.0.3`), 2026-12-02

Following the 2026-12-02 approval to align Projects package mode with the latest
released EventStore `v5.8.0` (`b100b81c756c257dd3b58fe21a465890323d1680`,
verified on GitHub `refs/tags/v5.8.0`), verified commits were prepared,
fast-forwarded to `main`, and pushed in dependency order (`gh-cicd-agent` for
Builds; `gh-module-agent` for Tenants, Folders, and Projects):

| Repository | Base (`origin/main`) | Local commit | Tree | Verification summary |
| --- | --- | --- | --- | --- |
| `Hexalith.Builds` | `46ccf74424acb17366f556aec3222ad2b6c8d99f` | `b25188c36e607bf5827d43ca0dfb1ee3bbd039c2` (on `7891ec12`) | `581fb2fddd6b141ea1fc605e491583782494f542` | Removed stale Projects `5.6.0` `<When>` override in `Props/Directory.Packages.props` and incrementally refreshed `Tools/package-version-audit.json`. Passed all 7 PowerShell catalog/audit validators and 3 Python catalog test suites. |
| `Hexalith.Tenants` | `eff81297cb98bddf6d03fa429ff1fb3bcf10a39c` | `7023a1b767d0fe743c96066e1dcfca9e74d64fbc` | `6e23984320cd30a0c7df207c569d82d0101eac08` | Aligned canonical `HexalithMcpCliVersion` to `5.0.3` (retaining historical `5.0.2` archive verification). Passed `test_catalog_package_consumer.py` (22/22), `test_catalog_artifact_guards.py` (4/4), `PackageGovernanceTests` (486/486), and `QuickstartDocumentationTests` (7/7). |
| `Hexalith.Folders` | `a20d9966ddc43adc71ee7628c5f4f1c0dcf9cd3e` | `feacfe136fb5a7252cfe7915134eb3ffdef5822e` | `18d52c5f922e17075d3cc8bcadbba7ace6d155e8` | Removed stale `UseNuGetDeps=true` `HexalithMcpCliVersion=5.0.0` default in `Directory.Packages.props` via isolated worktree (leaving `main` checkout untouched). Passed full `references/Hexalith.Builds/check.py` cleanly. |
| `Hexalith.Projects` | `1cf7346ba3cf1cb5b25a577cb119c09323455f6c` | `9dade3284acc5895fd244565e16434500bd20580` | `d40db3050cdc30dfb7e9c252f47d62b52a79d483` | Pinned `references/Hexalith.EventStore.PackageMode` to `v5.8.0` (`b100b81c756c257dd3b58fe21a465890323d1680`), updated `tools/release-packages.json` (`EventStore 5.8.0`, `McpCli 5.0.3`), `scripts/_consumer_packages.py` (`Hexalith.EventStore.Server` `[5.8.0]`), and `tests/tools/test_release_package_tools.py` (46/46 passed). Owned-path diff against `1cf7346b` is empty. |

- **Combined no-override `run-with-temp` verification** assembled Projects
  `9dade328` with Builds `b25188c3`, EventStore `v5.8.0` (`b100b81c7`), Tenants
  `7023a1b7`, Folders `feacfe13`, and Platform `5e513e0f`, with zero `-p:`
  package version overrides and isolated `DOTNET_CLI_HOME`:
  - Audited Restore (`NuGet.ci.Config`): PASS (SHA-256 `ae923d17120beecb19d791e3d02236818a10bc0c51112c87398b122d4b80bf1a`).
  - Release/package Build (`ContinuousIntegrationBuild=true`, `-warnaserror`): PASS, 0 warnings / 0 errors (SHA-256 `aebbef0002613bf64d96232f73a9459b8f66b5c262251930612e2e4cb222b58c`).
  - FrontComposer `6.4.0` retained-output check (`scripts/check-frontcomposer-output.py`): PASS (SHA-256 `4362ca83f640bb5b95abf3d766e37adaf503a5b8843095d806fa229dbbc10fca`).
  - Package dependency & isolated consumer gate (`scripts/check-package-dependencies.py`): PASS — packed and validated all 6 candidates, all 6 isolated real-API consumers, and the `Hexalith.Projects.EventStoreExtensions` + `Hexalith.EventStore.Server` `[5.8.0]` host probe (SHA-256 `f94737cba005051fd1ab7fca246dd7ddf94c583742938a08037c6d2fd5c3ef05`).
  - All 8 non-Platform C# test suites: PASS — 3,439 passed, 0 failed, 1 Dapr-gated restart skip in `Hexalith.Projects.Server.Tests` (aggregate SHA-256 `7b0cf55d96ba9a5e1af58f2b2042c05a938b77491776e215fbbb260a3fd20e16`).
- **Pre-push released policy checks (`Hexalith.Builds v6.13.0` `46ccf744`,
  `Github/guard/package-lock.json` blob
  `26dd11b8b9627210faba13b9d14fb1a35ca0674a`) and publication readback:**
  - `Hexalith.Tenants` (`eff81297..7023a1b7`): released `audit_lint` and pinned
    `commitlint` passed, owned-path diff is empty, and audited Release/package
    `Hexalith.Tenants.slnx` build passed (SHA-256
    `f2341c2d725a76b7bf1ef90c00006063907278f30d44517e21c2370702e6f9d2`).
  - `Hexalith.Projects` (`1cf7346b..9dade328`): released `audit_lint` and pinned
    `commitlint` passed and owned-path diff is empty.
  - Authenticated remote `refs/heads/main` readbacks after push matched exact
    published commits: `Builds` `b25188c3`, `Tenants` `7023a1b7`, `Folders`
    `feacfe13`, `Projects` `9dade328`.
- Remaining Story 18 blockers after Blocker 1 releases land: Platform
  integration suite lifecycle (`Hexalith.Projects.Platform.IntegrationTests` /
  `durable-story-7-1`), complete compatibility + actual-owner (`DW-80` on
  Dapr `1.19.2`) browser qualification on `EventStore v5.8.0`, and active CiCd
  registration/adoption/nightly acceptance.

### Local review follow-up on the EventStore 5.8.0 cohort

- Projects candidate tree `52d15ecfc46c6a787abaa24dab4ddffefd89e42b` is
  based on `9dade3284acc5895fd244565e16434500bd20580`. The non-owned Tenants
  and Folders gitlinks are staged locally at the reviewed commits from the
  cohort table. Their existing nested checkouts were not switched. The
  owned Builds gitlink remains `fb30a00693d797c4063af0b6e573664b89c09570`.
  The disposable qualification instead used Builds
  `b25188c36e607bf5827d43ca0dfb1ee3bbd039c2` for the neutral catalog, the
  committed EventStore `v5.8.0` package-mode gitlink
  `b100b81c756c257dd3b58fe21a465890323d1680`, Folders
  `feacfe136fb5a7252cfe7915134eb3ffdef5822e`, Tenants
  `7023a1b767d0fe743c96066e1dcfca9e74d64fbc`, and Platform
  `5e513e0f8802f371b9e91489afad5a33c1304e31`. This is not qualification of a
  released Builds pin.
- The first clean solution build dropped the Release configuration on
  out-of-solution owner references. The launch guard correctly rejected
  absent Release executables. The updated graph retains Release on those
  edges. The next run exposed a clash between the fixture's published
  `Hexalith.Folders` library and the actual Folders owner's project assembly.
  The private fixture now uses the real prebuilt owner's assembly identity
  and registers its reader before the owner applies its default. No
  production isolation guard or browser assertion changed.

| Check | Result | SHA-256 |
| --- | --- | --- |
| Projects audited restore and Release/package build | Passed with zero warnings, errors or Debug outputs. | `04d3d3df78b442f8fc53e5467e839a9be473fd5f0f056e922c7efdddff2654e7`, `23370cf3ae7b0605562f80b5fc22554b51cf10d0cae468f3fc030a673d6898a6` |
| Projects fixture safety and eight non-Platform suites | 46 fixture controls passed with no skips. All eight suites reported 3,441 passes, no failures and one existing Dapr-gated restart skip. | `2ae8b286f43f2c85ada669eab1f99b8674a6379c58c2998ab67c1f7a4ee6cf13`, `d313e2c772b3ef81213f2ea02c3b59250a2ff40c1398f16892b4a00942ed07b7` |
| Projects package dependency hook | All six packages and isolated real API consumers passed, including the EventStore host probe. The host now derives its SDK version from the manifest and validates resolved versions. | `00b5860f4b955f98d8e53b4de1dfe1d0c6199eefbc0387e502fc7cd8cc06bbf0` |
| Tenants baseline and patched tree `03f850ce54a31518f0227b9b637007f44f8d4763` | All seven package-mode suites passed on each, 11,436 tests per tree with no skips. Cohort compilation, catalog guards, released audit/action policy and actionlint passed before and after the patch. | `097e9efd06370ce034bc9b7a14fdde0b57866bc5dd80e1d6f67873cde033bcf9`, `05ebdc9d22d01ee28445d00b0731cd51604b9259af1ecf64f6c2804417431177` |
| Builds tree `aff33882d4e59baa88c03e24ae9d6e1dca70ab72` | Neutral catalog regression passed. The v6.13.0 override negative control rejected all four Projects layout cases. | `0f7131cfd145cc2d76550b51fc33ed9f2e6cab354ebfb109c893319ccff9cbed`, `046ba2e71820d15a8d99207008db0bd41e33788c9fca49b377c4c6996038a643` |
| Folders tree `368a29d6a2a0f3d2193aedff2dbbae72e4905d04` | Real packed Contracts closure inherited the central McpCli version, one test passed with no skips. | `d73e1cc2f7d6a38c63acc63a84a069fe47a4d72c082abd189ec68ae5626e9c3b` |

- The unchanged Projects nightly hook on Dapr 1.19.2 (executable SHA-256
  `96d2a0aeaafc8993ed41151e184e2b1c67dc03fc21c9ba561c92e34cb5696596`)
  passed all four native phases, including all nine `main` cases. It exited
  1 after both Chromium phases ran with zero skips. Compatibility smoke
  passed 7 of 8, failing the protected `project-detail-name` assertion
  without current-source accepted read-routing evidence. Full, repeat,
  retry and final compatibility assertions did not run. The actual-owner
  browser case passed seed and advisory startup and reached the Archived
  filter, then failed to observe `project-inventory-empty`. A scratch-only
  replay reproduced the failure with the view staying on All and no
  observed Blazor WebSocket around the click. That does not establish a
  cause or license changing the assertion. Full hook and diagnostic log
  SHA-256 are `03341ce99e762925fbde1d23e32c24e57d12ef084daa76234e48ad12c3d357df`
  and `a64c3556983b5ce7e045d3161695254b5ba30dd8c8c2fdb38f4f40c21bceaa78`.
- An inactive render preview on CiCd `28c133b0de7cc5569426b8768e8fc1e99a936ba1`
  produced five Projects files and changed no existing module render.
  The preview configuration SHA-256 is
  `e71dc6c116396841cce26397d7bee41fd34914dfb3132ad203c8fdd973d5992b`.
  Committed render parity also passed in a disposable local clone with the
  v6.13.0 tag sourced from the standalone Builds repository. The working
  submodule lacks that local tag and was not changed.
  Active registration remains blocked by the red browser lane, a released
  Builds catalog correction and the absence of a runner-owned topology for
  `durable-story-7-1`. The released runner rejects source profiles and
  its authenticated owner expansion cannot resolve Projects' Parties
  dependency. No hosted operations or publication were performed. App
  delivery, cleanup, the normal checker, adopted CI and CAP-13/CAP-16
  acceptance remain pending.

### Local browser and source-mapper repairs

- Projects package candidate tree `e50cfa038ae84f0c51effd1fe631ad388503d5c6`
  passed audited restore and Release build on the EventStore 5.8.0 cohort.
  The private prebuilt fixture loads the Fluent UI initializer, opts into the
  operator audit preview and requires signed authority for audit and task-status
  queries. Chromium verified that the advisory disclosure leaves persisted
  state unchanged and that no selection or association action is available.
  The complete actual-owner case and its telemetry and durable-state checks
  passed on Node 24.22.1 and Dapr 1.19.2 (one Chromium pass, zero skips,
  SHA-256 `9f317fb79327e651f5110f316b11804989f7bf075daaf53b5fbfc5baef0af6c6`).
  The scratch driver selected this phase only. It does not qualify the full
  nightly hook or the compatibility lane.
- Builds' source mapper now binds each required submodule to its own root by
  item identity. The regression reproduces Commons being checked under
  Platform on the old mapper and still refuses a missing Commons file on the
  corrected mapper even if the file is present under Platform. The workspace
  suite passed 137 tests with two existing Platform-layout skips and no
  failures (SHA-256 `5ed155f64fe9cbcc8faba0f07552c09e1bc5cfa933a43a58333fe5b38303cb2f`).
- Projects source tree `709143383b6bb0479e338bda9c47e17d274325af` with
  that unreleased mapper patch passed all 77 v4 comparisons and seven
  authenticated rollback reads. Missing or regressed security evidence was
  refused (rollback proof SHA-256
  `9f4f9df6f5d5be0fcda33d613176cc45f8376e7d37035dfb80505df35c8cc1ab`).
  This separate diagnostic does not establish owner acceptance of the final
  Projects candidate. Hosted restore was not rerun.
- `durable-story-7-1` still needs an authenticated runner-owned package topology
  and a released shared integration stage that consumes its handoff. The
  released runner refuses the current source declaration. No adoption,
  publication, App delivery or acceptance status changed.

### Current local pass — durable Platform integration

This pass is limited to `durable-story-7-1`. Implement a supported package
profile with authenticated runner-owned Platform topology and make the shared
integration stage verify the owner handoff and reuse prebuilt Release outputs.
Keep the existing source profile and both native cases intact. Prove both
cases run through the package route and that missing or mismatched owner
evidence is rejected. Do not relabel the source profile, hand-build a receipt,
or skip a check. If owner enrollment is missing, record the exact owning
repository and the contract change needed. Preserve the existing local
Projects browser and Builds source mapper fixes. Record exact inputs and
verification in this section. All work in this pass is local. Do not push,
release, register, adopt, or implement the remaining execution tasks in this pass.

#### Shared Builds consumer and Platform owner gap, 2026-12-02

- The local shared integration stage now selects an opted-in manifest package
  suite in place of bare `dotnet test` for that project. Other classified
  projects keep their ordinal execution and test policy. The stage requires
  prior verified package preparation and matching successful unit state. It
  passes the build-step receipt path and independent digest to the pinned
  module tool, which verifies the sealed Release inventory before allocation.
  Success also requires the same-job receipt, matching durable owner and
  selected package profile, a passing content-bound native TRX with distinct
  results and the configured minimum, and verified exact-run cleanup. The
  separately bounded finalizer retries only that owner on interruption. The
  runner-owned path refuses shared report/coverage aggregation rather than
  discarding it.
- **Enrollment remains blocked in `Hexalith.Platform`.** Projects pins
  `5e513e0f8802f371b9e91489afad5a33c1304e31` (tree
  `7acd6e4ffd3b6f2d0d1727933d70c1bdf45bda36`). In that object,
  `PlatformNativeBuildProducer.cs` (blob
  `b97f482014aef3f3823633a0fcad866b8c0e25ca`) accepts package companion
  preparation only for Parties and emits no Projects owner role.
  `PlatformAppModel.cs` (blob `952388b12b52abaaa4fb77775ed9f964e01c61f1`)
  admits prepared runs only for Parties and cannot start a sealed
  `projects/domain` entry. `PlatformServerBindings.cs` (blob
  `c5d0599d790b4ba4208ca1c72a088fd133b0db7e`) maps that owner only as a
  source project. The Platform owner must enroll Projects in both companion
  preparation and authenticated prepared launch, selecting a sealed
  `owner.projects` Release executable and the matching EventStore gateway,
  catalog reader and authenticated dependency closure. That closure must
  admit the actual catalog-pinned dependency bindings, including Parties,
  Folders and Conversations, and preserve the signed workload authentication,
  route bindings and isolated stores. The corresponding Builds contract is
  `CompositionDeclarationClosure` (current blob
  `bd5935958161137c26433c197ebe90f1f96f6bb1`). Its ordinary module selector
  only loads EventStore, Tenants and Memories reference declarations. Expand
  the authenticated closure for the Projects selector and require the
  release commit and manifest hash to match the selected catalog. Platform's
  respective Parties, Folders and Conversations snapshots already exist in
  provenance blob `3d48c023e8fe1f4a9c29a060b2185834c26efadd`. A Parties
  manifest or an owner-name allowlist change alone does not supply these
  contracts.
- The Projects manifest and native cases were not changed. After the Platform
  enrollment is available, add a distinct package profile for the existing MTP
  project, preserve `durable-story-7-1` in source mode, and require a minimum
  of two native cases in the eventual shared CI configuration. The managed
  route also requires the Projects tool manifest to declare the exact compatible
  `hexalith-module` version with `rollForward: false`. The current tool
  manifest (blob `aefac09e99685879d0512141fd41e77c4ed39872`) pins
  6.12.1 and omits that field. The pinned Platform contract (blob
  `da93327ece242d641b8b102a797f283e37cf9454`) admits
  `[6.12.2, 7.0.0-0)`, and its `eng/builds-tool.lock.json` (blob
  `626d1b1e0981deab1f0de64c47e6514035f25769`) locks 6.12.2. Select a
  compatible released CLI and matching Builds/Platform package locks
  after enrollment. Qualify both native
  cases with the real runner-owned descriptor and retain their TRX and verified
  cleanup before using this path as adoption evidence. No package profile,
  registration or hosted operation was performed in this pass.

| Builds verification | Exact inputs and outcome |
| --- | --- |
| Shared pipeline and owner helper | Local candidate tree `0adf82349adf004a941fa51de0d4f2a42ce48ecc` on Builds `b25188c36e607bf5827d43ca0dfb1ee3bbd039c2` includes the pre-existing source mapper patch. This pass's diff SHA-256 is `1e91e1c2aa08ef0ef59309ff13999f7a2ddfb04683f6dc6a11c2313e1c0ba97c`. Pipeline suite passed 58 tests on Python 3.14.4 (log SHA-256 `c4d2ded8006f048fd37a7c7d892eb1c5a45b7d6f8e7740b22be011652019ea20`). Owner suite passed 77 tests on Python 3.12.13 (log SHA-256 `71ddfe5100a625e96830472946fb916b50929b3b177f3350be45dd5ebdaee434`). The latter exercised missing/foreign job, owner, profile, result and report evidence, tampered report bytes, duplicate cases and skips. These are harness controls, not Platform product passes. `actionlint .github/workflows/ci.yml` and `git diff --check` exited 0. |
| Actual Builds CLI and prepared plan negative controls | Source tree `0c775a9f75a66ccf554aa9e9e97e5b8e69c38df2` contains Builds `b25188c36e607bf5827d43ca0dfb1ee3bbd039c2` plus the pre-existing source mapper patch. Audited restore and analyzer-enabled Release build of `Hexalith.Builds.Module.Tests` passed (log SHA-256 `36ab9d704b9e2f99bc78ba2b97d20163bb1def49a916114e12c8a37543f9dd17` and `fff98e10c9984b675365c280878ce8ef8cfdb8f6c6aa7f0002410ce8050559be`). The focused `PreparedNativeReceiptRefusesBeforeStartupAsync` and `PreparedNativePlanRejectsInventoryTampering` cases recorded three passes with no errors, failures, skips or unrun cases (log SHA-256 `679df98c97fdcc6569ac33b4c8618fdbd4b08a8fc2231813cd7d7e6a42abbb93`). |
| Shared CI adjacent controls | Python 3.14.4 `unittest discover -s Github/lib/tests` with `-p test_restore_adapter.py` and `-p test_ci_environment.py` passed 4 and 45 tests (log SHA-256 `fe0cc85cf7a3019d3126258ad0db1ca2f34bb91c56c6cccd06ebd946bf55a963` and `1770576f487a0a87e0750395bfde119f0dc63f93ae23c2cdaeb41c50fb2cb412`). |

Both unchanged Projects cases remain **unqualified through the owner-backed
package route**. A green local shared-stage control or a refusal of missing
evidence does not establish Platform enrollment.

#### Independent Projects negative controls, 2026-12-02

- The unchanged Projects source declaration (Git blob
  `44148c0379abe93e6558da390d672cd2137d3663`) was passed to the exact
  Projects-pinned cached CLI. `dotnet <cli.dll> test --manifest
  module/hexalith.module-manifest.v2.json --profile durable-story-7-1
  --mode package --output json` returned exit 1, `HXC002` (mode mismatch),
  and no run ID. CLI `6.12.1+dd4b4864bc44cdde05e9273b1654eeaef56befde`,
  assembly SHA-256 `02662e16df318ec16c2eb45d8eb3b21585830151e1b7df8f4930ec9f788a7caf`,
  stdout SHA-256 `a5f83564c27a505cb8447d44a67f2fc7a7446935a19fc7bec01b3d5595c23801`.
- A separate disposable negative control archived Projects
  `9dade3284acc5895fd244565e16434500bd20580` (tree
  `d40db3050cdc30dfb7e9c252f47d62b52a79d483`) and imported `Props/` and
  `NuGet.ci.Config` from Builds `b25188c36e607bf5827d43ca0dfb1ee3bbd039c2`
  (tree `581fb2fddd6b141ea1fc605e491583782494f542`). With SDK 11.0.100,
  `Configuration=Release`, `ContinuousIntegrationBuild=true`,
  `UseHexalithProjectReferences=false`, all-level NuGet audit (low threshold)
  and warnings as errors, signed-source restore and `--no-restore` build of
  `Hexalith.Projects.Platform.IntegrationTests.csproj` passed. The project
  resolved `Hexalith.EventStore.Testing.Integration/5.8.0`. Restore and build
  log SHA-256 digests are
  `defc63b9430314c50e74bfcdd4baec8a4df3231a032677fc35abca1483333278` and
  `2049d9fdf5a225b6ce26d8910fc4c48bc060d57d50c966679889da49024cb835`.
- Running the original Release DLL (SHA-256
  `76160f45ca50b4b23688d885a2a3d94db7ba9260733f49ddf992c5c90e2cf261`)
  directly with `--report-xunit-trx` and the descriptor environment variable
  unset produced exit 2. Both
  `ProjectsDomainAndEventStoreBindingsAreReadyWithOwnedPersistenceAsync` and
  `EventStoreGatewayRefusesAnonymousCommandStatusAsync` refused initialization
  with `HXT106`. Native total/fail/skip counts were 2/2/0. Log and TRX SHA-256
  are `1fb6a58c28881763da05fa9b6e79f1c20553e1d85400a474a9f14d33cfe5528f`
  and `2cdda1763e181742f7346d78c6718879845db98add596120bca6bf577922b992`.
  This proves missing-handoff refusal in both unchanged native cases. It
  does not establish a successful package route or a product assertion pass.

#### Released shared-stage and owner enrollment refresh, 2026-12-05

- Builds `v6.14.0` (`aca07ff3007d4ec06b76112c871b5b9fb3085dc5`, tree
  `816f3cf897a52826cf0332bbf423df38f414cb3d`) already supplies the shared
  consumer through `nativeBuildReuse`. Its integration stage verifies prior
  build and unit handoffs, replaces only the project paired with the package
  profile, and passes its configured minimum test count to the owner helper.
  The helper requires the matching same-job owner, successful package result,
  content-bound native TRX and exact-run cleanup. The pipeline suite (blob
  `4417acd8eb2dd8b6aa72a9c223fb6775f9c69f8f`) passed 64 tests on Python
  3.14.4. The owner suite (blob `153cd1602db2e4dd7b283cad567ae4a556ae7bba`)
  passed 84 on Python 3.12.13. Both ran from disposable archives of that
  tag, with no skips. The controls include the source/package profile pair,
  the two-case floor, refused missing and mismatched owner evidence, and
  exact-run cleanup. These are shared harness checks, not Projects product
  passes. No separate local shared-stage patch is needed for this pass.
- The standalone Projects checkout and its cached `origin/main` are
  `e9476479148eb86e6f7536cb97e6e5158e8de112` (tree
  `5ffb114cffbea9e58a1a943872abbc06c7e1`). It pins Platform
  `cfc327c6398b4be076bd9279b4532ddeff642b3e` (tree
  `4a93318a56bc13dd7a57cf96c825ff703aab6031`), which includes
  [the generated realm change](https://github.com/Hexalith/Hexalith.Platform/pull/66)
  for the exact **source** suite only. Platform still owns the missing
  package contract. Its companion producer (blob
  `b97f482014aef3f3823633a0fcad866b8c0e25ca`) accepts only Parties, its
  prepared AppHost (blob `1bb0f3f537ccafa7f47682accf23b9eef2dfc6c2`)
  rejects non-Parties selectors, and package server binding (blob
  `1d03a50b01881a82263633676673ab94ce44e6ca`) does not bind a sealed
  `owner.projects` executable. These three blobs also match cached
  Platform main `66149a49c20195a6a951c26a78ece0437b2838bc`.
  Platform must enroll an exact Projects Development/package profile in
  companion preparation and prepared launch, using the sealed Projects
  executable, matching gateway and catalog reader, signed workload issuer
  and scoped stores. `CompositionDeclarationClosure` in Builds (blob
  `4b435d3da9529da3c77b1706c5af7b38bf5d28aa`) now resolves the extra
  owners for the canonical Projects **source** selector only. The package
  selector must authenticate the catalog-selected release commit and
  declaration content for Parties, Folders and Conversations, and bind the
  selected closure to the run plan. Do not copy the source fallback or
  substitute the complete Platform image topology.
- The unchanged Projects manifest (blob
  `44148c0379abe93e6558da390d672cd2137d3663`) still declares only the
  source profile. `test --manifest module/hexalith.module-manifest.v2.json
  --profile durable-story-7-1 --mode package --output json` returned
  exit 1, `HXC002`, with no run ID on both Projects' cached CLI 6.12.1
  and the pinned Platform's cached CLI 6.13.1 (6.13.1 DLL SHA-256
  `55d2d77d375334316224976e7eb93ac313e02b72d6a37919935325a232d8840e`,
  identical JSON SHA-256
  `a5f83564c27a505cb8447d44a67f2fc7a7446935a19fc7bec01b3d5595c23801`).
  Updating the CLI alone cannot enroll the package suite.
- The exact unchanged integration test tree
  `429c6417553df805ff64647d750dbbaa0893878e` restored with all-level NuGet
  audit, low threshold and warnings as errors, and built with `--no-restore`
  in Release/package mode using SDK 11.0.100 and the Projects Builds gitlink
  `5407b72a68bdf02eb0129cecb691ea0f45a72ab5`. It resolved the published
  `Hexalith.EventStore.Testing.Integration/5.8.0`. Restore and build log
  SHA-256 are `ff4583a4cad36be8a1fab477112c5f5a57b10f84cf1d3c55a6024bc3b41bde0c`
  and `d89b8b836fc5bb78b11ad577bda52acb52541fad16d9f986be31d5a4ca05a868`.
  Running the prebuilt DLL with `--report-xunit-trx` and no
  `HEXALITH_TEST_ENVIRONMENT_PATH` produced exit 2 and two `HXT106` fixture
  refusals (two total, two failed, zero skipped; TRX SHA-256
  `07a2637330caef13bf4604741809786d8995e35802d8e3e28dbe3027615e4d4e`).
  No topology was launched and both scratch workspaces were removed.
- CiCd commit `a9c4be135d748c480744a31a4fcbbf6bffd66e0f` passed
  `run-with-temp uv run --locked --offline --script --python 3.12
  tools/render.py --check` at the existing `v6.14.0` pin. This checks only
  the registered modules. Projects is still unregistered and its cached main
  has no managed CI configuration. Hosted validation and the post-adoption
  checker did not run.

Leave the source declaration and the two native cases intact. After Platform
and Builds enroll and release the owner path, add the distinct package profile
and exact tool pin with `rollForward: false`, configure the shared two-case
minimum, and verify both passing native TRX rows and owner cleanup on the
same sealed Release build. This local pass changed no module code or pins,
did not qualify either case through the package route, and did not publish,
register or adopt Projects.


#### Local Projects package enrollment candidate, 2026-12-05

Implemented the local `durable-story-7-1-package` profile for the existing MTP
project. The `durable-story-7-1` source declaration and native test tree
`429c6417553df805ff64647d750dbbaa0893878e` are unchanged. The package companion
builds the active Projects executable, extension-enabled EventStore gateway,
and catalog reader in Release against the selected catalog. It seals them as
`owner.projects`, `owner.eventstore`, and `catalog-reader`. Only the exact
prepared Development profile can launch. It uses the generated signed
workload issuer and the existing run-scoped Redis and Dapr bindings.
Dependencies are taken from the Projects closure, with no complete-Platform
selector, McpCli workload, or Projects image substitution.

Builds authenticates the selected Parties, Folders, and Conversations
snapshots against the catalog's release commit and raw manifest SHA-256,
alongside the ordinary reference owners. The AppHost revalidates that closure
against the content identity in the signed prepared run plan. The released
`nativeBuildReuse` stage and its exact-run finalizer are unchanged. No
registered module, managed CI file, tool manifest, release, or adoption state
was changed in this pass.

**Revisions.** The starting revisions were Platform
`66149a49c20195a6a951c26a78ece0437b2838bc`, Builds
`aca07ff3007d4ec06b76112c871b5b9fb3085dc5` (tag `v6.14.0`), Projects
`e9476479148eb86e6f7536cb97e6e5158e8de112`, and CiCd
`a9c4be135d748c480744a31a4fcbbf6bffd66e0f`. Projects' committed Platform
gitlink was `cfc327c6398b4be076bd9279b4532ddeff642b3e`. The real producer
attempt used the patched source-built Builds tool (`6.14.0-local`), a
disposable Projects candidate `a8a0519a772672bce061b2ce2d0243fea95f4d69`
(tree `1801a26e8cf32c4292d90fb860221754982e2e63`) and disposable Platform
candidate `d7aea116949075d107504059eec7b21ca876ff71` (tree
`3351b2f75131fecfb7eadcfe8752f5b6bbf9b2a4`). Neither candidate was tagged,
published, or pushed.

**Qualification remains blocked before sealing.** The real
`prepare-native-build` exited 2 with no run ID or receipt. `HXW011` requires
a versioned **Hexalith.Platform** release containing this enrollment.
`HXW009` requires the direct **Hexalith.Projects** Builds gitlink
`5407b72a68bdf02eb0129cecb691ea0f45a72ab5` to match Platform's catalog pin
`222c9fbdc12a2380583b3bd62c12e55e05c4b2bd`, or the later **Hexalith.CiCd**
managed producer to supply its authenticated exact Builds authority.
An authorized successor must select one compatible catalog and exact issued
Builds tool that contains the closure change.

The **Hexalith.Platform** release also needs regenerated declaration
provenance and owner package locks, plus intake image digests for the
catalog-selected Folders and Conversations workloads. Under Platform's
current pin, Folders selects `2.6.0` at
`9d51727270a598ce79287fdc0780231c38176733` and Conversations selects
`2.4.1` at `2f23ba72ca55f1e5c526b27f5ba3dc397201b6be`. The retained
Platform evidence names Folders `2.5.0` and Conversations `2.4.0`.
Builds `v6.14.0` instead selects Folders `2.6.1` at
`16a73a080c64ea6d72bd1e07e8003ab51907e4c9` and EventStore `6.0.0` at
`c1faa0bf14cf189b24453d50611c8613e58be545`, whereas the retained
Platform EventStore lock is `5.8.0`. Builds already records the release
manifest hashes, which were independently matched to the Git blobs. Parties
`4.0.3` already matches Platform's snapshot. For the other owners identical
manifest bytes across releases do not substitute for matching release commits
or package and image locks.

No Projects workload was provisioned, so neither native case has a passing
sealed package run and there is no Projects exact-run cleanup receipt.
The runner listed zero environments before and after the refusal, and the
private workspace was removed. The shared harness's exact-run cleanup
controls are not a substitute for that missing product result.


**Local verification (SDK 11.0.100).** Both the unchanged MTP executable and the
Projects Server built in Release/package mode with all-level NuGet audit.
These independent builds are not a prepared run. The real package command
without a receipt refused with `HXW013`. The source profile still refused
package selection with `HXC002`. The unchanged executable without a descriptor
reported two total, zero passed, two failed, and zero skipped (both `HXT106`).

| Evidence | Outcome | SHA-256 |
| --- | --- | --- |
| Real producer response | `HXW011` and `HXW009`, no allocation | `39cb7b03c1ee03f1dd5c9003d417195798b7b94533d4d7c5a39face6fe26574f` |
| Missing native build receipt | `HXW013`, no allocation | `96f175849cfc149fb8deeecb89ce9ab792e7bf833d3e1803faa845000424420c` |
| Unchanged native TRX without a descriptor | 0/2 passed, no skips | `cd6f3ed125b4104c620408481e74bb8bbd60f7715acd720168f3a853f081a08f` |
| Builds declaration closure | 62 passed, 0 failed/skipped. Includes the valid Projects package closure, missing Parties evidence, wrong Folders commit, and wrong Conversations manifest hash. | `584094fac6c6fd8b15469d53252e093cc52d247f0b9767ea9d00d2591edf54e6` |
| Builds prepared receipt controls | 3 passed, 0 failed/skipped. Missing and mismatched receipts and plan tampering were refused. | `d0db91ba30d5186dc2822fd9664b1a990d9e9d2484649ad77a57931b4e9e88ea` |
| Platform Projects prepared admission | 2 passed, 0 failed/skipped. Missing and mismatched plans added no resources. Two unchanged source/prepared entry controls separately passed. | `465aeef67ad2086beab92b715e9edb1150f1e6e17d974b82ac073b2b6ec0f24b` |
| Shared `nativeBuildReuse` pipeline | 64 passed, 0 skipped on Python 3.14.4 | `385224919accfe49ec372e1d0459696cd8d198873c667096cbb52aa95a673070` |
| Shared owner evidence and exact-run cleanup fixture | 84 passed, 0 skipped on Python 3.12.13 | `e493e5b7b74abbfc426287e0c42d85c686a18ccd3da43be2aea700c90921dc11` |
| Local evidence inventory | Retained output, build logs, test logs, and exact candidate patches | `0ed286a46481516413b2aab1f238d832625e7b7adebf05ccc96558a8486e8bfa` |

Evidence was retained in the sibling workspace directory
`platform-projects-package-qualification-2026-12-05/`. Patch SHA-256s are
Platform `04392e660964cdba1bcda28d1baa18255f2b12fbabcc1bd871c856bfdd463cff`,
Builds `8e881ed8ff76f7061f5a0f68df3965f375a209933cfb7d75ba0ecfc7ab1c072b`,
and Projects `3c172b774851b920785662e115f8cfa5338a8d23eeec197a29f984a520a59ca1`.

#### Local release requalification, 2026-12-27

**Blocked before native sealing.** The [exact-input receipt](../../../../specs/spec-cicd/evidence/18/2026-12-27-projects.md) supersedes the December 5 blocker assessment for this candidate only. Earlier runs remain historical. No preparation push, registration, adoption, release or Nightly.

- Fresh Projects main `d9b96d06` already contains both profiles and the unchanged two native cases. It reproduces HXW011, HXW009 and HXW010. Human approval covers local Platform v2.33.0 and exact module CLI 6.25.0 with rollForward false, Tenants `bb8d3fec` and the separate pending JWT repair and tests. The local Projects branch `build/projects-platform-2-33` ends at `129b32013e157a94302977096f1e5b826020e31b`. Neither Gateway nor the owned Builds link changed.
- Platform v2.33.0 selects the existing Projects Builds v6.25.0. All 24 owner locks and eight declaration hashes matched. Builds v6.25.1 matches newer Platform main only. Do not select either unreleased main or advance restricted links without approval.
- The released native producer now reaches the Platform companion and fails HXW013. Hexalith.Platform must make Projects preparation honor the generated Conversations realm inputs used by prepared launch, test that path and release compatible inputs. After approval, repeat preparation and the two native cases on one sealed build. Require a matching owner receipt, two distinct passing TRX rows and exact-run cleanup. No allocation occurred.
- Both npm signature checks passed. Dependency audits reported 29 findings in the legacy root lock (one critical) and five in tests/e2e (four high). Keep both audit results visible pending remediation.
- Preserve the full browser and persisted-state matrix. D2's historical 5.8.0 run cannot qualify EventStore 8.0.0. The current CLI, generator, AppHost checkouts and Folders owner revisions in the receipt replace the old execution assumptions for this candidate. Retain the source-only production guard, legacy callers and normal post-adoption checker.
- The pilot checkpoint stands. AD-21 needs a live scope recheck and review of 106 CodeQL analyses since the prior cleanup. Keep legacy access through authenticated delivery. No approval here covers registration, cutover, access changes or a Folders push.

## Verification & AC Proof

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
| --- | --- | --- | --- |
| R10 | Projects module manifest and native suite, receipt § Native boundary | Released prepare-native-build and package admission controls | Blocked before sealing. Neither native case verified. |
| R16 | Projects owned tree and legacy workflows, receipt § Committed local candidate | Compare recursive modes, paths and objects against origin/main | Unchanged. Shared workflow replacement and Dependabot NOT VERIFIED. |
| AD-21 | Receipt § AD-21 readback | Read-only GitHub inventory | Partial. External scopes and stale analysis review pending. |
| Projects-only pre-adoption | Receipt § Reproduction and limits | Released policy, message range, full audited restore/build, suites and both product hooks | Incomplete. No push. |
| Accepted pilots and verified prerequisites | CiCd setup and rendered outputs | Offline render --check | Existing modules only. App delivery and foreign-content preservation after adoption NOT VERIFIED. |
| Qualified package-mode hooks | Projects after-unit-tests and nightly actions | Prebuilt DLLs, Python hooks and npm test:package | Release build passed with explicit catalog propagation. 3,731 distinct ordinary tests passed including isolated restart. Six consumers passed. Five bootstrap failures and one startup timeout blocked browser qualification. Shared CI and checker NOT VERIFIED. |
| CAP-13 | Post-adoption Nightly | No dispatch | NOT VERIFIED. Wait for a genuine post-adoption night. |
| CAP-16 | Release or nothing-to-release, scan and delivery | No adopted run | NOT VERIFIED. |

## Review

Medium independent review on the session model covered the JWT repair, both AppHosts, shared callers, fixture issuers, pins and qualification record. Review confirmed that the Projects root lock selects a different commitlint version. Projects root 21.2.4 passed all four messages separately from the released guard. Fixed the signed boolean grant and domain-qualified Folders allowlist with regression tests. The Tenants default cohort still needs shared-build propagation. The Platform companion and end-to-end gates remain open.

## Spec Change Log

- 2026-11-18 — Human approved the [on-demand nightly sprint change](../../../sprint-change-proposal-2026-11-18-on-demand-nightly/sprint-change-proposal-2026-11-18-on-demand-nightly.md) (section 4.5): a nightly run on `main`, scheduled or dispatched with `qualify-bump` false, satisfies this story's nightly criterion, judged on this module's own rows (CAP-13, CAP-16). Reworded the scheduled-night lines, including frozen ones; no other constraint changed.
- 2026-11-18 — Human chose how to clear the scanner refusal at `.github/actions/prepare-g6-catalog/prepare.py:47`: delete that legacy G-6 action in a module-agent Projects commit after adoption, before the first post-adoption nightly scan, instead of extending the scanner to prove the computed call. The legacy `ci.yml` uses it until adoption. Added this to the last execution task. The scanner stays fail-closed and no exclusion is added. No other constraint changed.
- 2026-11-19 — Human split the 2026-11-18 resume condition. The Projects product push waits only for a Conversations release with the five symbols; story 11 acceptance still gates adoption. No other constraint changed.
- 2026-11-26 — The user approved resuming this adoption alongside the package release and V2 qualification required by CiCd issue #9. Existing acceptance conditions apply.
- 2026-11-26 — The user approved removing the 414 identified legacy CodeQL analyses and the orphan Projects tag `v1.1.0` after the GitHub and NuGet release checks.
- 2026-11-26 — The user approved the shared Zot restart to establish the Projects-specific publishing scope. The rollout targets the existing deployment and the `projects` and `projects/**` policies.
- 2026-11-26 — The user approved the separate v5.6.0 Gateway pin for package mode and retained the existing EventStore source-mode pin.
- 2026-12-02 — The user approved moving Projects' package-mode Gateway pin from EventStore `v5.6.0` (`295b5a6ba584167f21cfef40787477b8814e32da`) to the latest released `v5.8.0` (`b100b81c756c257dd3b58fe21a465890323d1680`), aligning Blocker 1 across Builds, Tenants, Folders, and Projects, and subsequently authorized merging and pushing all verified branches to `main`. Existing acceptance conditions apply.
- 2026-12-27 — The user approved local qualification and commits for Platform v2.33.0, exact module CLI 6.25.0 with rollForward false and Tenants `bb8d3fec`. Include the pending JWT repair and tests in a separate verified commit. Keep Builds and Gateway unchanged.
- 2027-01-02 — Maintainer + Projects owner accepted Story 1.323 Step 5 handoff ([result](story-fix-platform-native-preparation-for-projects-result.md#january-2--step-5-complete--maintainer--projects-owner-handoff-acceptance)): `Platform v2.35.0` (`3bfe61806006`, `#506495126`, artifact `18404000307`) + `Builds v6.27.1` (`2d3665a6`, `#505166127`; Platform range `[6.27.1, 7.0.0-0)` admits `v6.28.0` post-adoption via `ConsumerBuildsIdentity`) + approved D3.4 consumer contract (`6.27.1` CLI/fixture, `EventStore 8.2.0`/`73f7c664` on `PackageMode` only keeping source `7f5f4b8b`, `McpCli 6.0.6`, retain `Tenants d1bb6180` & `Folders 8f3f1481`). Story 1.323 closed `done` and Story 1.18 unblocked (`in-progress`) for Projects requalification; separate Projects push/PR/adoption/pin approvals remain governed by Story 1.18.

## Review Triage Log

## Verification

The commands below describe the remaining delivery procedure. The [December 27 receipt](../../../../specs/spec-cicd/evidence/18/2026-12-27-projects.md) identifies which checks ran locally.

- `run-with-temp uv run --locked --script tools/render.py --check` — reproducible render.
- `run-with-temp uv run --locked --script tools/validate.py` — committed global/live-module verdict; authenticate privately using the intended profile.
- `run-with-temp python3 references/Hexalith.Builds/check.py` — successful normal post-adoption checker from a standalone Projects root.
- Run every preserved C# suite/product hook and the complete browser/persisted-state lane; verify exact App settings, artifact identities, tree preservation and actual scheduled-night results.
