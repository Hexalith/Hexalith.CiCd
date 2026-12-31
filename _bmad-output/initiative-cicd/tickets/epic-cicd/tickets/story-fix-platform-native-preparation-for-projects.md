---
id: 323
type: story
title: "Fix Platform native preparation for Projects"
parent: epic-cicd
covers: [R6, R10, R16]
context: [_bmad-output/specs/spec-cicd/evidence/323/2026-12-31-platform-projects.md, _bmad-output/specs/spec-cicd/evidence/18/2026-12-27-projects.md, _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-migrate-projects-plan.md, _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-migrate-platform-plan.md, docs/pre-adoption-publication.md]
after: []
refined: false
hitl: true
risk: high
---

# Fix Platform native preparation for Projects

## Description

Hexalith.Platform prepares the Projects package profile with the same generated Conversations realm inputs as authenticated launch. The maintainer approves an exact compatible Platform release for Story 1.18 to requalify.

The [December 27 attempt](../../../../specs/spec-cicd/evidence/18/2026-12-27-projects.md#native-boundary) stopped before sealing. Platform v2.33.0 left `UseGeneratedRealm` false in `PlatformNativeBuildProducer`. The Conversations domain then required `Authentication:WorkloadJwtBearer:Authority` before the run could supply it. No signed receipt, run ID, owner allocation or native TRX resulted.

## Replan for 2026-12-31

**Keep both stories blocked.** [Current release and test evidence](../../../../specs/spec-cicd/evidence/323/2026-12-31-platform-projects.md) supersedes December 27 for scheduling. Platform main `18108769` contains both repairs, with all four files unchanged from `55a8eb91`. The latest stable v2.34.0 still points to their parent. Do not replay the patch. Projects main `120b6b6e` already has the exact tree of `129b3201`.

1. **Resolve the Platform inputs.** [Tuple preflight](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52967188163/job/163994061230) stopped at EventStore. Parties, Tenants and Memories also differ from the committed binding. Catalog binding passed alone. Both source release checks refused publication. Reconcile all four source identities and the two changed manifests independently of released declarations.
2. **Investigate Custody locally in parallel with the owner decision.** [Two fresh full passes and 25 focused passes](../../../../specs/spec-cicd/evidence/323/2026-12-31-platform-projects.md#custody-investigation) on different inputs leave the earlier stage-save failure unresolved. Prove the ordering at the actual save task boundary. Qualify the [nine live cases](../../../../specs/spec-cicd/evidence/323/2026-12-31-platform-projects.md#nine-unverified-live-cases) on the final candidate.
3. **Qualify and release only after approval.** Require the complete local result, both green exact-source push runs, a matching published receipt and the released-source regression. Obtain approval for the precise consumer handoff. No Projects execution or automatic status change follows from merge or release alone.

### Decisions and approvals still needed

- **Platform owner and CiCd maintainer** must confirm the intended direct owner sources and authorize the [exact Builds alignment](../../../../specs/spec-cicd/evidence/323/2026-12-31-platform-projects.md#exact-builds-alignment) with the Projects owner. For the existing EventStore 8.0.0 baseline, propose immutable **v6.25.1** at `29b3dcba9735912b0e321dc5b2287313eb6d490e`. Centrally reconcile Platform's v6.27.1 gitlink with its 6.25.1 tuple and lock, and Projects' 6.25.0 gitlink with the proposed CLI and fixture change. Any newer cohort requires a separately approved dependency scope and fresh qualification. No selection is authorized here.
- **Platform operator** must provide an equipped isolated runner for the pinned OpenBao and Dapr harnesses and approve the hosted AttemptStore write and denial tests with scoped access. Record unavailable cases individually. Preserve test and access boundaries.
- **Maintainer** must confirm the applicable preparation procedure and separately authorize publication actions on the qualified input. Coordinate with [Platform adoption](story-migrate-platform-plan.md#intent). **Maintainer and Projects owner** must then approve the exact stable replacement tag, SHA, Builds identity and consumer inputs before Story 1.18 changes anything. The December 27 local approval does not transfer.

## Requirements

- **R10** WHEN the exact Projects `durable-story-7-1-package` MTP plan enters native preparation, `PlatformNativeBuildProducer` shall select the generated realm before resolving server bindings.
- **R10** WHEN resolving Conversations domain inputs, Platform shall defer the same run-owned values as authenticated prepared Development launch.
- **R10** IF a required input outside those generated bindings is missing, THEN Platform shall refuse preparation before sealing.
- **R10** IF a plan fails the existing Projects package selector, THEN the producer shall withhold the Projects realm behavior.
- **R10** WHEN preparation succeeds, Platform shall return the audited Release components for the selected package closure.
- **R10** IF prepared owner evidence is missing or mismatched, THEN Platform shall refuse launch before resource allocation.
- **R6** WHEN qualifying the replacement, the developer shall prove compatibility with the exact immutable Builds release selected by Projects.
- **R16** IF any current owner binding or Builds release identity differs from the selected Git tree, THEN qualification shall stop before release.
- **R16** IF the Custody failure remains unexplained or any required live case lacks passing evidence on the qualified inputs, THEN the handoff shall remain blocked.
- **R16** WHEN handing off the fix, the developer shall identify a published stable Platform release containing the verified repair.
- **R16** IF compatibility, publication evidence or explicit Projects approval is absent, THEN the developer shall keep the handoff blocked.

## Invariants & Boundaries

Change only Platform product behavior and its regression tests. Preserve the existing selector, signed owner verification, package locks, catalog and declaration checks, gateway extension bindings, source profile and Parties signing proof. No global realm default, static authority, synthetic credentials, relaxed validation, alternate CLI, source substitution, local tag or fabricated descriptor.

Start from freshly fetched Platform `origin/main` with recursion disabled. Check for an existing repair first. Use standalone clones and private caches under `run-with-temp` with direct dependencies only. Follow the [Platform preparation approval](story-migrate-platform-plan.md#intent) and [exact-input procedure](../../../../../docs/pre-adoption-publication.md) within their scope. If adoption changes the release route before proof is complete, stop and replan the handoff. After adoption require the normal Builds checker. Preserve owned bytes, modes and gitlinks. Recheck adoption, base and candidate immediately before any authorized push. Repeat affected checks on drift.

This story grants no new push, PR, merge, dispatch, release, pin, adoption or access authority. Stop at any unapproved step. Keep Projects edits, Builds changes, registration, delivery and Nightly outside this story. For interactive GitHub operations verify the explicitly authorized command-local AD-7 profile. Stop on refusal without switching credentials. Earlier Parties decisions and the December 27 local Projects approvals do not cover a replacement.

## Verification

| Case | Input | Required observation |
| --- | --- | --- |
| R10 · Regression | Run an automated test through the actual companion and server binding path with the exact single Projects package selection, locked declarations and no pre-supplied realm values. | Show the missing Conversations authority on the unfixed path behind HXW013. Repeat with the repair. Resolve without a runner signing key or resource allocation. Compare against authenticated prepared launch, which supplies the values at run time. A selector-only test is insufficient. |
| R10 · Realm parity | Exercise Conversations domain `Authentication:WorkloadJwtBearer:{Authority,Issuer}` and `EventStore:Authentication:{Authority,TokenEndpoint,ClientId,ClientSecret}`. | All six run-owned inputs defer during preparation. Require the built catalog reader, active Projects executable and extension-enabled EventStore gateway (`catalog-reader`, `owner.projects`, `owner.eventstore`) with matching entry, assets and project identities. No McpCli workload or Projects image. |
| R10 · Negative controls | Omit a required non-realm binding. Vary module, mode, profile, entry or selection count. Exercise missing and mismatched prepared evidence, the source profile and a valid Parties run. | Missing inputs still fail. Invalid selections gain no Projects exemption. Launch refuses invalid evidence without resources. Preserve the source Development selection and Parties signing and owner checks. Run the existing native realm and prepared-entry suites alongside the new cases. |
| R6 · Compatible release | Compare the [release matrix](../../../../specs/spec-cicd/evidence/323/2026-12-31-platform-projects.md#exact-builds-alignment) with the approved Git trees, tuple, CLI range, tool lock, fixture PackageDownload, intake, package locks and provenance. | Require one exact immutable commit, release marker, signed CLI and Tooling identity with roll-forward disabled. Revalidate every selected owner package and declaration. Preserve distinct source and package identities. |
| R16 · Tuple resolution | Run the owner selection, checkout, released Builds and package checks against the approved committed tree and direct checkouts. | All four owner identities, canonical declaration digests, package snapshots and catalog match. Crossed inputs still refuse. Graph-only checks earn no execution credit. |
| R10 · Custody | Control suspended save, backend completion and returned task completion separately. Exercise all seven budget cases and the full Custody suite. | Pending I/O excludes new turns. After true completion, stage-save recovers Unknown with the original payload and request ID, zero signatures and durable restart. Require a demonstrated cause and regression, no timing relaxation or retry credit. |
| R16 · Live evidence | Match the hosted writer, seven OpenBao cases and one Dapr/Redis case to candidate, assembly, harness and result digests. | All nine pass by name, including all four Dapr phases, with owned cleanup or documented hosted retention. Missing inputs and skipped cases stay open. |
| R16 · Platform qualification | On one exact candidate run the approved package-mode Release build, tests, compatibility and package checks, tuple selectors, Catalog Builder, released policy, action lint and locked commitlint over every full message in the push range. | Record base, commit, tree, gitlinks, relevant blobs, lock and result digests, commands, counts and owned-tree comparison. Failures or incomplete required checks block publication. Preserve all audits and assertions. |
| R16 · Handoff | For Platform tuple CI preflight and Catalog builder consumer binding require the latest attempt of each latest matching main push run on the repaired SHA to pass. Match both run IDs and attempts to Qualified Platform source release. | Require a `published` receipt and non-draft, non-prerelease tag newer than v2.34.0 peeled to the same repaired main SHA. Record release ID, tree, run links, attempts and artifact digests. Recheck mutable tags at consumption. Reject PR-only, untagged main, stale, skipped, failed, cancelled or no-release results. Record explicit maintainer/Projects-owner approval of the replacement tag, SHA and compatible inputs before changing Projects. |

Verify: Trace the failing companion case to its passing regression on the released source. Independently match that release to the approved Projects inputs. Hand off the receipt without claiming a Projects test pass.

## Projects requalification

[Story 1.18](story-migrate-projects-plan.md#local-release-requalification-2026-12-27) owns these checks **after** the approved handoff. Its [full acceptance contract](story-migrate-projects-plan.md#tasks--acceptance) remains in force.

1. Refresh Projects main and remote dependencies. Verify the [JWT and fixture grant repairs](../../../../specs/spec-cicd/evidence/18/2026-12-27-projects.md#committed-local-candidate) already present on main. Preserve divergent local bootstrap work separately. Reconcile only approved changes. Keep Tenants `bb8d3fec`, both EventStore gitlinks at `2ecaf16c` (8.0.0) and owned Builds fixed absent separate approval. Reverify releases, locked CLI, owner packages, declarations, images, policy, whole commit range, owned tree and full audited Release/package build on the new inputs.
2. Run the released module tool's `prepare-native-build` against the real manifest in a fresh workspace. Bind `test.durable-story-7-1-package` to the Release/net11.0 MTP DLL, assets and project. Require a sealed build and signed receipt. Run `test --profile durable-story-7-1-package --mode package` through the authenticated running Platform descriptor with that same build. Preserve missing-receipt HXW013 and source/package mismatch HXC002 refusals.
3. Match the run ID and owner receipt to two distinct passing TRX rows with zero skips, `ProjectsDomainAndEventStoreBindingsAreReadyWithOwnedPersistenceAsync` (including isolated Redis) and `EventStoreGatewayRefusesAnonymousCommandStatusAsync` (HTTP 401). Verify exact-run cleanup and empty runner inventory. Reject bare DLL runs, reruns on a different build, historical TRX and fixture-only cleanup proof.
4. Repeat all eight ordinary suites including isolated Dapr/Redis restart, package gates, six consumers, retained generator output and both product hooks. Resolve the separate HXW006 shared-stage mapping failure and both npm audit failures. Diagnose bootstrap command status and activation timeout. Require all six browser phases, all four scenarios, both authorities, readiness, production guard, Playwright, independent durable state, denial, telemetry and teardown. Earlier 3,731 ordinary passes and nine browser configuration passes give no native or browser acceptance credit.
5. Apply the Projects-only pre-adoption procedure before any authorized preparation push. Reconfirm AD-21 including live Zot and NuGet scopes and a refreshed review of CodeQL analyses (106 at the December 27 baseline). Preserve legacy access through authenticated App cutover. Retain the normal post-adoption checker, maintainer cleanup, green adopted CI and genuine post-adoption Nightly with release or authenticated nothing-to-release, CodeQL, independent scan and applicable delivery evidence. No automatic unblock or acceptance.

## Next development prompt

```text
$bmad-agent-dev Resume blocked CiCd Story 1.323, Fix Platform native preparation for Projects, for a local diagnostic pass only. Read the ticket and December 27 result. Leave Story 1.18 blocked.

From the CiCd root read _bmad-output/specs/spec-cicd/evidence/323/2026-12-31-platform-projects.md. Verify env -u GH_TOKEN -u GITHUB_TOKEN GH_CONFIG_DIR="$HOME/.config/gh" gh api user --jq .login returns jpiquot. Use that command-local environment for all GitHub reads and gh auth git-credential for HTTPS Git. Refresh Platform, Projects, Builds and CiCd main, releases and adoption state. Use run-with-temp, private caches and standalone clones with submodule.recurse=false and exact direct dependencies. Preserve shared worktrees. Stop on permission refusal or changed release route. Check the repair blobs before doing any work. Do not reapply merged fixes.

1. Reproduce current_tuple_source.read_selection and builds_publication.verify_release separately on the actual Platform SHA. Compare all four bound sources and manifests, released declarations, owner locks and both modules' Builds inputs. Produce an exact proposed change list for owner review without changing pins or bindings.
2. From Platform run CI=true DOTNET_PROCESSOR_COUNT=6 dotnet build tests/Hexalith.Platform.Custody.Tests/Hexalith.Platform.Custody.Tests.csproj -c Release -p:UseHexalithProjectReferences=false --disable-build-servers -m:4. Run its unchanged net11.0 DLL with dotnet and -result-xml in a fresh directory, then repeat with -method Hexalith.Platform.Custody.Tests.DeletionCapabilitySigningActorTests.WholeSigningActorBudgetPreservesOriginalAndStateIoBoundary. In a disposable test-only reproduction control the Finished signal in ActorPendingFixture.Suspended independently of the actual SaveStateAsync task completion. Exercise both orderings. Capture the first failure and prove or disprove early CheckReady exclusion. Keep every assertion, deadline and actor safeguard. Report a minimal repair with regression evidence or the remaining uncertainty.
3. Check availability of the three live harnesses against the assessment without accessing hosted services or changing the machine. Return a compact receipt with exact revisions, commands, digests, counts, unresolved cases and owner decisions. Distinguish diagnostic evidence from release qualification.

No push, PR, merge, dispatch, publication, dependency or owned-file change, access change, adoption or Projects edit. Stop before implementing any unapproved repair or alignment. Keep the release and consumer gates in this ticket intact.
```

## References

- Parent — [R6, R10 and R16](../epic-cicd.md#requirements)
- Diagnosis and inputs — [Projects qualification, December 27](../../../../specs/spec-cicd/evidence/18/2026-12-27-projects.md)
- Authority — [Platform preparation](story-migrate-platform-plan.md#intent), [Projects preparation](story-migrate-projects-plan.md#boundaries--constraints) and [publication procedure](../../../../../docs/pre-adoption-publication.md#select-the-applicable-procedure)

## Notes

- Unknown: Which direct owner revisions and exact Builds release will the maintainers approve, and what caused the Custody stage-save failure?
- High risk because a broader realm exemption could mask missing authentication inputs. As an additional review check, inspect the companion output and retained diagnostics for leaked generated secrets without recording their values.
