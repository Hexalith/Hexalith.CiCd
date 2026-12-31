---
id: 323
type: story
title: "Fix Platform native preparation for Projects"
parent: epic-cicd
covers: [R6, R10, R16]
context: [_bmad-output/specs/spec-cicd/evidence/323/Story-1.323-diagnostic-2026-12-31.md, _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-fix-platform-native-preparation-for-projects-result.md, _bmad-output/specs/spec-cicd/evidence/323/2026-12-31-platform-projects.md, _bmad-output/specs/spec-cicd/evidence/18/2026-12-27-projects.md, _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-migrate-projects-plan.md, _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-migrate-platform-plan.md, docs/pre-adoption-publication.md]
after: []
refined: false
hitl: true
risk: high
---

# Fix Platform native preparation for Projects

## Description

Hexalith.Platform prepares the Projects package profile with the same generated Conversations realm inputs as authenticated launch. The maintainer and Projects owner approve an exact compatible Platform release for Story 1.18 to requalify.

The [December 27 attempt](../../../../specs/spec-cicd/evidence/18/2026-12-27-projects.md#native-boundary) stopped before sealing. Platform v2.33.0 left `UseGeneratedRealm` false in `PlatformNativeBuildProducer`. The Conversations domain then required `Authentication:WorkloadJwtBearer:Authority` before the run could supply it. No signed receipt, run ID, owner allocation or native TRX resulted.

## Replan for 2026-12-31

**Story 1.323 Platform preparation and Story 1.18 Projects migration remain blocked.** The [15:15 UTC diagnostic](../../../../specs/spec-cicd/evidence/323/Story-1.323-diagnostic-2026-12-31.md#readback) updates the [earlier assessment](../../../../specs/spec-cicd/evidence/323/2026-12-31-platform-projects.md). The [December 27 Platform results](story-fix-platform-native-preparation-for-projects-result.md#qualification-on-the-exact-candidate) remain evidence only for their recorded inputs.

- Platform main `18108769` contains `14e29614` and `55a8eb91`. All four repair blobs and modes match. **Do not replay them.** Stable v2.34.0 points to the unrepaired parent `699e5807`. [Tuple preflight stopped at EventStore](../../../../specs/spec-cicd/evidence/323/2026-12-31-platform-projects.md#platform-release-refusal), Catalog Builder alone passed and both source checks refused publication.
- Projects main advanced from `120b6b6e` through bootstrap `1cb10045` to **`adb56b47`**, tree `8a808a3950c2bba65d622e081af7476cfbefc472`. **14 gitlinks changed.** Preserve bootstrap, JWT and grant work. Route the legacy skill-renderer failure separately under R10. Neither that CI run nor earlier ordinary passes prove native readiness.
- The [controlled Custody probe](../../../../specs/spec-cicd/evidence/323/Story-1.323-diagnostic-2026-12-31.md#custody-regression) established a fixture race. `Finished` can fire after backend persistence while the save task returned to the actor is pending. Early notification reproduced both failures (5/7). Late notification and joining the task each passed 7/7, with 976/976 on the joined full run and unchanged production DLL. December 27 lacked a task trace. Its individual failures cannot be attributed conclusively. Disposable instrumentation supplies no repair or qualification credit.

### Approval checklist and execution order

The checkboxes track approvals only. Step 1 is approved. Steps 2–5 remain pending. Record the approver, scope, exact inputs and date separately. Approval of one step grants no later authority. Source review, dependency decisions and runner arrangements can proceed while the fixture is repaired. Combine the results only on a fresh candidate.

- [x] **1 · Custody fixture and regressions — approved 2026-12-31.** The maintainer approved local test-only work on both save orderings. This step can proceed independently of source selection, Builds alignment and live access. Stop after the [fixture checks](#verification) and a reviewable local change with evidence.
- [ ] **2 · Platform source binding — confirm the four revisions.** Platform owner approves the [source selection](#platform-source-selection) before binding regeneration. This can proceed independently of step 1. Recheck the binding after central alignment.
- [ ] **3 · Central Builds and consumer alignment — prefer scoped v6.25.1.** CiCd maintainer and both owners agree on the [exact dependency scope](#dependency-scope) and a permitted central route. Establish the approved Platform base before step 4. Reserve all Projects changes for 1.18 after step 5 and separate authorization.
- [ ] **4 · Local and live qualification — hold for steps 1–3.** Maintainer confirms the Platform preparation procedure with the adoption owner. Operator provides the pinned isolated runner and separately authorizes hosted writes, denial tests, scoped identities and retention. Require all [local and live checks](#qualification-on-one-candidate) on the same candidate.
- [ ] **5 · Platform publication and Projects handoff — hold for step 4.** Maintainer separately authorizes publication actions on the qualified input. After the [release checks](#verification), maintainer and Projects owner must explicitly accept the exact released tag, SHA, Builds identity and consumer inputs. No December approval transfers. No automatic unblock.

### Platform source selection

[Four independent comparisons](../../../../specs/spec-cicd/evidence/323/Story-1.323-diagnostic-2026-12-31.md#four-independent-source-mismatches) establish stale source revisions even where manifest bytes match. Recommend retaining the direct revisions below, subject to owner approval and fresh readback. The receipt gives full commit IDs and canonical digests.

| Owner | Bound → proposed direct source | Manifest change |
| --- | --- | --- |
| EventStore | `b9ab1f7f` → `23bcf15b` | Same digest |
| Parties | `a8688a6b` → `ede14d89` | Same digest |
| Tenants | `f7c7b7e6` → `25ce2e27` | Run-tenant creation, disable and lifecycle |
| Memories | `a276183a` → `29f3715e` | Platform candidate package MTP profile |

Regenerate only `eng/current-tuple-source.json` using the Platform binding command in the receipt on the approved Git tree. Compare fresh output against the staged tree and again against the commit. Reverting sources requires another decision. Keep all eight released declarations independent of source manifests. The binding repair alone leaves the Builds refusal open.

### Dependency scope

The [release comparison](../../../../specs/spec-cicd/evidence/323/Story-1.323-diagnostic-2026-12-31.md#release-and-package-evidence) supports **immutable Builds v6.25.1** at `29b3dcba9735912b0e321dc5b2287313eb6d490e`. Only this tool matches Platform’s signed lock. It preserves EventStore 8.0.0 and matches 8/8 snapshots. The v6.27.1 catalog changes 20/24 owner entries across six families. The current lock check fails at Tenants 8.3.0. A managed upgrade including EventStore 8.2.0 requires a separate migration decision and full requalification.

- **Central prerequisite.** Leave CiCd `builds-version` at v6.27.1. Only the central owner may align both modules’ `references/Hexalith.Builds` links to `29b3dcba` through an explicitly approved pre-adoption route. Platform currently selects v6.27.1 (`2d3665a6`). Projects now selects untagged `7aba23eb`, also the CiCd checkout link. Equal catalogs and latest v6.27.2 cannot substitute for the exact release. No global rollback or module-side pin edit. Stop if no compliant route exists.
- **Platform before qualification.** Preserve the 6.25.1 tuple, CLI, range `[6.25.1, 7.0.0-0)` and signed tool lock. Reproduce the owner lock including the run-built Parties closure against the approved direct sources. Require explicit review of any required regeneration. Verify the [catalog, provenance and intake](../../../../specs/spec-cicd/evidence/323/Story-1.323-diagnostic-2026-12-31.md#release-and-package-evidence) including Folders 2.7.5, McpCli 6.0.5, Memories 4.4.0 and Parties 4.2.0. Distinguish Platform’s direct Projects `16f07307`, package 2.2.0 at `78718eb9` and consumer main.
- **Projects contract only.** Agree the [conditional changes](../../../../specs/spec-cicd/evidence/323/Story-1.323-diagnostic-2026-12-31.md#dependency-decision) for the later migration. Move Module.Cli and `HexalithBuildsModuleCliVersion` together from 6.25.0 to 6.25.1. Verify the AppHost fixture resolves the matching PackageDownload and Tooling DLL. Preserve Evidence CLI 6.23.2 and hosted G-6 separately. Align the four McpCli.Abstractions rows in `tools/release-packages.json` from 6.0.4 to 6.0.5 for Contracts, Projects, Client and Testing. Check actual nuspecs, six consumers and propagated EventStore/McpCli version and catalog properties (8.0.0/6.0.5).
- **Conditional Projects links.** Review all 14 deltas individually. After handoff seek separate approval to restore both EventStore paths from `7f5f4b8b` to `2ecaf16c`, Tenants from `d1bb6180` to `bb8d3fec` and Folders from `8f3f1481` to `cda8b6ce`. The current PackageMode index conflicts with the exact 8.0.0 assertion. Keep that gate. Folders Server and Workers now default to 8.1.1/6.0.6. Replace Platform `39bd1513` only with the approved repaired release. No blanket rollback.

### Qualification on one candidate

Use the [previous procedure](story-fix-platform-native-preparation-for-projects-result.md#package-and-qualification-procedure) on fresh inputs. Repeat all product, compatibility, declaration (including Memories negative controls), lock, native, package, SDK, asset, host, collector, Catalog Builder, owner-reader, extension and source-release checks. Use clean scratch outside any Git ancestor and a separate real pinned `works` sibling for the negative cases. Execute all current, base and extension selectors with the real .NET 11 collector. Reconcile XML, names, expected counts and exits. Historical 39 groups (488/29/27) are a comparison point only. Preserve first failures and the original suite results. No retry credit or reduced coverage. Keep raw logs and XML private and disposable, including the synthetic signing artifact printed on failure.

Reconcile [all nine named live cases](../../../../specs/spec-cicd/evidence/323/Story-1.323-diagnostic-2026-12-31.md#nine-cases-still-unverified) separately. Earlier AttemptStore 48/49 and Protection 686/694 left **0/9 verified**. Bind each pass to the candidate, Release binaries, runtime, harness and result digests. Require fresh outputs, zero errors or outstanding skips and verified cleanup or approved retention.

| Outstanding | Required evidence |
| --- | --- |
| 1 hosted AttemptStore writer | Seven process-only settings, distinct scoped reader/writer pairs, serialized contention, version history, pre-existing production canary and all denials. Explicit approval for retained staging writes under 30-day COMPLIANCE retention. Never log values. |
| 7 OpenBao | Pre-provision the receipt’s exact 2.6.2 digest. Verify the frozen Protection runtime manifest and assembly hashes. Five erasure, one diagnostic and one bootstrap pass in isolated owned containers with removal confirmed. |
| 1 Dapr/Redis | Same frozen runtime, daprd 1.18.7 (local 1.19.3 unsuitable) and pinned Redis 7.4-alpine. Require measured 1/1 for large, legacy-seed, legacy-default-refusal and legacy-read, sidecar shutdown and Redis removal. |

## Requirements

- **R10** WHEN the exact Projects `durable-story-7-1-package` MTP plan enters native preparation, `PlatformNativeBuildProducer` shall select the generated realm before resolving server bindings.
- **R10** WHEN resolving Conversations domain inputs, Platform shall defer the same run-owned values as authenticated prepared Development launch.
- **R10** IF a required input outside those generated bindings is missing, THEN Platform shall refuse preparation before sealing.
- **R10** IF a plan fails the existing Projects package selector, THEN the producer shall withhold the Projects realm behavior.
- **R10** WHEN preparation succeeds, Platform shall return the audited Release components for the selected package closure.
- **R10** IF prepared owner evidence is missing or mismatched, THEN Platform shall refuse launch before resource allocation.
- **R10** WHILE the selected save task is pending, the fixture shall keep `Finished` pending even after the backend saves.
- **R10** WHEN that task completes, the fixture shall propagate its success, fault or cancellation through `Finished`.
- **R10** WHILE state I/O remains pending, the actor shall exclude additional turns.
- **R10** WHEN signing recovers after stage-save completion, the actor shall return `Unknown` without signing.
- **R10** WHEN lookup recovers after terminal-save completion, the actor shall retain `Signed` with exactly one signature.
- **R16** WHEN selecting direct sources, Platform shall bind each approved revision to its canonical declaration digest.
- **R6** WHEN qualifying the replacement, the developer shall verify the exact immutable Builds identity agreed for both modules.
- **R16** IF any current owner binding or Builds release identity differs from the selected Git tree, THEN qualification shall stop before release.
- **R16** IF any required local check or named live case lacks a pass on the final candidate, THEN the maintainer shall withhold publication approval.
- **R16** WHEN handing off the fix, the developer shall identify a published stable Platform release containing the verified repair.
- **R16** IF compatibility, publication evidence or explicit Projects approval is absent, THEN the developer shall keep the handoff blocked.

## Invariants & Boundaries

Limit step 1 to Platform Custody test fixtures and regressions. Leave production behavior and the merged native repairs intact. Keep source binding and central dependency work separately approved. Preserve the existing selector, signed owner verification, package locks, catalog and declaration checks, gateway extension bindings, source profile and Parties signing proof. No global realm default, static authority, synthetic credentials, relaxed validation, alternate CLI, source substitution, local tag or fabricated descriptor.

Start from freshly fetched Platform `origin/main` with recursion disabled. Check for an existing repair first. Use standalone clones and private caches under `run-with-temp` with direct dependencies only. Follow the [Platform preparation approval](story-migrate-platform-plan.md#intent) and [exact-input procedure](../../../../../docs/pre-adoption-publication.md) within their scope. If adoption changes the release route before proof is complete, stop and replan the handoff. After adoption require the normal Builds checker. Preserve owned bytes, modes and gitlinks on the centrally established base. The product preparation procedure cannot move an owned pin. Recheck adoption, base and candidate immediately before any authorized push. Repeat affected checks on drift.

This story grants no new push, PR, merge, dispatch, release, pin, adoption or access authority. Stop at any unapproved step. Keep Projects edits, Builds repository changes, central pin operations, registration, delivery and Nightly outside this story. Before GitHub reads verify `env -u GH_TOKEN -u GITHUB_TOKEN GH_CONFIG_DIR="$HOME/.config/gh" gh api user --jq .login` returns `jpiquot`. Use that environment per command and `gh auth git-credential` for HTTPS Git. Stop on refusal without switching credentials. Earlier Parties decisions and the December 27 local Projects approvals do not cover a replacement.

## Verification

| Case | Input | Required observation |
| --- | --- | --- |
| R10 · Regression | Run an automated test through the actual companion and server binding path with the exact single Projects package selection, locked declarations and no pre-supplied realm values. | Show the missing Conversations authority on the unfixed path behind HXW013. Repeat with the repair. Resolve without a runner signing key or resource allocation. Compare against authenticated prepared launch, which supplies the values at run time. A selector-only test is insufficient. |
| R10 · Realm parity | Exercise Conversations domain `Authentication:WorkloadJwtBearer:{Authority,Issuer}` and `EventStore:Authentication:{Authority,TokenEndpoint,ClientId,ClientSecret}`. | All six run-owned inputs defer during preparation. Require the built catalog reader, active Projects executable and extension-enabled EventStore gateway (`catalog-reader`, `owner.projects`, `owner.eventstore`) with matching entry, assets and project identities. No McpCli workload or Projects image. |
| R10 · Negative controls | Omit a required non-realm binding. Vary module, mode, profile, entry or selection count. Exercise missing and mismatched prepared evidence, the source profile and a valid Parties run. | Missing inputs still fail. Invalid selections gain no Projects exemption. Launch refuses invalid evidence without resources. Preserve the source Development selection and Parties signing and owner checks. Run the existing native realm and prepared-entry suites alongside the new cases. |
| R6 · Compatible release | Compare the [release matrix](../../../../specs/spec-cicd/evidence/323/Story-1.323-diagnostic-2026-12-31.md#release-and-package-evidence) with the approved Platform tree, tuple, CLI range, tool lock and proposed Projects fixture contract. Verify actual consumer resolution in 1.18. | Require one exact immutable commit, release marker, signed CLI and Tooling identity with roll-forward disabled. Verify signatures, SHA-512 and loaded members for all 24 owner packages. Verify all eight snapshots and append-only intake (six matching rows, 16 image records at baseline). Preserve distinct source and package identities. |
| R16 · Tuple resolution | Check every direct gitlink and required checkout. Run `current_tuple_source.read_selection` and `builds_publication.verify_release` independently on the approved commit. | Each of the four revisions and canonical digests matches its direct source. Package snapshots match their own released catalog. Crossed inputs still refuse. Graph-only checks earn no execution credit. |
| R10 · Pending save | For both saves, hold the selected callback after backend persistence and exercise lookup and recovery before actual task completion. Compare the original fixture with the repair. | Original early signal exposes premature recovery. Repaired `Finished` remains pending. `CheckReady` excludes turns with no new state calls or admissions. Keep `Entered` and `Release` distinct. Propagate fault and cancellation from the selected task. |
| R10 · Completed save | Await the exact task returned to the actor. Exercise stage-save and terminal-save recovery and restart. | Stage lookup still returns `Unavailable` but reaches state I/O. Signing returns `Unknown` with original pending bytes, journal count, payload and request ID, zero signatures and durable restart. Terminal lookup and restart retain `Signed` with exactly one signature. |
| R10 · Regression coverage | Run all seven signing budget cases, `ExportKeyDeliveryActorTests`, `CustodyKeyLifecycleTests` and the full Release Custody suite before review and again on the final candidate. | All pass with zero skips, including new deterministic controls. Retain the 30-second virtual budget, all wait bounds and assertions. No sleeps, timing relaxation, actor edits or diagnostic retry credit. |
| R16 · Live evidence | Match the hosted writer, seven OpenBao cases and one Dapr/Redis case to candidate, assembly, harness and result digests. | All nine pass by name, including all four Dapr phases, with owned cleanup or documented hosted retention. Missing inputs and skipped cases stay open. |
| R16 · Platform qualification | On one exact candidate run the approved package-mode Release build, tests, compatibility and package checks, tuple selectors, Catalog Builder, released policy, npm audit and signatures, action lint and locked commitlint over every full message in the push range. | Record base, commit, tree, gitlinks, relevant blobs, lock and result digests, commands, counts and owned-tree comparison. Failures or incomplete required checks block publication. Preserve all audits and assertions. |
| R16 · Release readiness | Analyze the actual latest-tag range with the locked release rules. Recheck adoption, authority, base, candidate, dependency availability and owned content before any authorized push. | Require a truthful releasable range. No forced tag or reclassification. Repeat affected checks on drift. |
| R16 · Handoff | For Platform tuple CI preflight (resolve-sources, host-evidence, all three tuple groups and tuple-verdict) and Catalog builder consumer binding require the latest attempt of each latest matching main push run on the repaired SHA to pass. Match both run IDs and attempts to Qualified Platform source release. | Require a `published` receipt and non-draft, non-prerelease tag newer than v2.34.0 peeled to the same repaired main SHA. Record release ID, tree, run links, attempts and artifact digests. Repeat the companion and declaration regressions on that released source. Recheck mutable tags at consumption. Reject PR-only, untagged main, stale, skipped, failed, cancelled or no-release results. Record explicit maintainer/Projects-owner approval of the replacement tag, SHA and compatible inputs before changing Projects. |

Verify: Trace the failing companion case to its passing regression on the released source. Independently match that release to the approved Projects inputs. Hand off the receipt without claiming a Projects test pass.

## Projects requalification

[Story 1.18](story-migrate-projects-plan.md#local-release-requalification-2026-12-27) owns these checks **after** the approved handoff. Its [full acceptance contract](story-migrate-projects-plan.md#tasks--acceptance) remains in force.

1. Refresh Projects main and dependencies from the [updated baseline](#replan-for-2026-12-31). Recheck [JWT and fixture grant repairs](../../../../specs/spec-cicd/evidence/18/2026-12-27-projects.md#committed-local-candidate) and preserve bootstrap work. Apply only separately approved [consumer changes](#dependency-scope) with central handling of the Builds link. Reverify releases, locked CLI, owner packages, declarations, images, policy, whole commit range, owned tree and full audited Release/package build on the new inputs.
2. Run the released module tool's `prepare-native-build` against the real manifest in a fresh workspace. Bind `test.durable-story-7-1-package` to the Release/net11.0 MTP DLL, assets and project. Require a sealed build and signed receipt. Run `test --profile durable-story-7-1-package --mode package` through the authenticated running Platform descriptor with that same build. Preserve missing-receipt HXW013 and source/package mismatch HXC002 refusals.
3. Match the run ID and owner receipt to two distinct passing TRX rows with zero skips, `ProjectsDomainAndEventStoreBindingsAreReadyWithOwnedPersistenceAsync` (including isolated Redis) and `EventStoreGatewayRefusesAnonymousCommandStatusAsync` (HTTP 401). Verify exact-run cleanup and empty runner inventory. Reject bare DLL runs, reruns on a different build, historical TRX and fixture-only cleanup proof.
4. Repeat all eight ordinary suites including isolated Dapr/Redis restart, package gates, six consumers, retained generator output and both product hooks. Resolve the separate HXW006 shared-stage mapping failure and both npm audit failures. Diagnose bootstrap command status and activation timeout. Require all six browser phases, all four scenarios, both authorities, readiness, production guard, Playwright, independent durable state, denial, telemetry and teardown. Earlier 3,731 ordinary passes and nine browser configuration passes give no native or browser acceptance credit.
5. Apply the Projects-only pre-adoption procedure before any authorized preparation push. Reconfirm AD-21 including live Zot and NuGet scopes and a refreshed review of CodeQL analyses (106 at the December 27 baseline). Preserve legacy access through authenticated App cutover. Retain the normal post-adoption checker, maintainer cleanup, green adopted CI and genuine post-adoption Nightly with release or authenticated nothing-to-release, CodeQL, independent scan and applicable delivery evidence. No automatic unblock or acceptance.

## Next development prompt

Use this prompt in a fresh development session to start the approved work. Stop after step 1 for review.

```text
$bmad-agent-dev Story 1.323 — Fix Platform native preparation for Projects. Start only the approved step 1, the local Custody fixture repair and regression tests. Keep 1.323 and 1.18 blocked. Read the story, December 27 result, December 31 assessment and linked diagnostic receipt.

Follow CiCd AGENTS.md. Use fresh Platform origin/main in an isolated run-with-temp clone with private caches and direct dependencies only. Preserve the reviewable fix outside scratch and leave shared module checkouts untouched.

In ActorPendingFixture.Suspended, make Finished track the exact selected SaveStateAsync task returned to the actor, including faults and cancellation. Keep Entered and Release distinct. Demonstrate the old race and test both sides of task completion deterministically for stage-save and terminal-save. Preserve actor exclusion, deadlines and all recovery, signature and restart assertions.

Run the diagnostic Release build, all seven signing budget cases, ExportKeyDeliveryActorTests, CustodyKeyLifecycleTests and full Custody. Report first results, counts, exits, revisions and digests. Keep raw output private. Stop for review. No production, binding, dependency, owned-file or Projects changes, live tests, push, PR, merge, dispatch, publication or adoption.
```

## References

- Diagnostic — [December 31 receipt](../../../../specs/spec-cicd/evidence/323/Story-1.323-diagnostic-2026-12-31.md) · original SHA-256 `56d76a2cdc5728a87c036deab6ab3361ac61fcf1105cf1894062c72e2b9c0dbc`
- Parent — [R6, R10 and R16](../epic-cicd.md#requirements)
- Diagnosis and inputs — [Projects qualification, December 27](../../../../specs/spec-cicd/evidence/18/2026-12-27-projects.md)
- Authority — [Platform preparation](story-migrate-platform-plan.md#intent), [Projects preparation](story-migrate-projects-plan.md#boundaries--constraints) and [publication procedure](../../../../../docs/pre-adoption-publication.md#select-the-applicable-procedure)

## Notes

- Decision: 2026-12-31 — The controlled race resolves the diagnostic question for both saves. Repair and regression proof remain outstanding. Separate step 1 from source approval, superseding the combined first approval in the diagnostic receipt.
- Decision: 2026-12-31 — The maintainer approved step 1 only against the replan at `93620eb1`. Recheck the diagnostic baseline `18108769` against fresh Platform main. Approval covers the local fixture repair and regression tests for stage-save and terminal-save. Implementation and evidence review remain outstanding. Keep both stories blocked.
- Unknown: Which source revisions, central alignment route, consumer inputs and live runner will the owners authorize for steps 2–4?
- High risk because a broader realm exemption could mask missing authentication inputs. As an additional review check, inspect the companion output and retained diagnostics for leaked generated secrets without recording their values.
