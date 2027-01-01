---
id: 323
type: story
title: "Fix Platform native preparation for Projects"
parent: epic-cicd
covers: [R6, R10, R16]
context: [_bmad-output/specs/spec-cicd/evidence/323/2027-01-01-platform-sources.md, _bmad-output/specs/spec-cicd/evidence/323/Story-1.323-diagnostic-2026-12-31.md, _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-fix-platform-native-preparation-for-projects-result.md, _bmad-output/specs/spec-cicd/evidence/323/2026-12-31-platform-projects.md, _bmad-output/specs/spec-cicd/evidence/18/2026-12-27-projects.md, _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-migrate-projects-plan.md, _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-migrate-platform-plan.md, docs/pre-adoption-publication.md]
after: []
refined: false
hitl: true
risk: high
---

# Fix Platform native preparation for Projects

## Description

Hexalith.Platform prepares the Projects package profile with the same generated Conversations realm inputs as authenticated launch. The maintainer and Projects owner approve an exact compatible Platform release for Story 1.18 to requalify.

The [December 27 attempt](../../../../specs/spec-cicd/evidence/18/2026-12-27-projects.md#native-boundary) stopped before sealing. Platform v2.33.0 left `UseGeneratedRealm` false in `PlatformNativeBuildProducer`. The Conversations domain then required `Authentication:WorkloadJwtBearer:Authority` before the run could supply it. No signed receipt, run ID, owner allocation or native TRX resulted.

## January 1 decision point

**Step 1 complete and independently reviewed. Step 2 approved for local work only. Implementation and review are pending. Keep 1.323 Platform preparation and 1.18 Projects migration blocked.** The [January 1 readback](../../../../specs/spec-cicd/evidence/323/2027-01-01-platform-sources.md) supersedes December’s revision choices and alignment recommendation. The [December 31 diagnostic](../../../../specs/spec-cicd/evidence/323/Story-1.323-diagnostic-2026-12-31.md) and [December 27 results](story-fix-platform-native-preparation-for-projects-result.md#qualification-on-the-exact-candidate) stand for their original inputs only.

[Review finding F1](story-fix-platform-native-preparation-for-projects-result.md#code-review) is closed. Keep the [reviewed local tree](../../../../specs/spec-cicd/evidence/323/2027-01-01-platform-sources.md#reviewed-custody-evidence) `2ec90abd3fc114c20df10e6fc50777761513884c` over `afa3e99b` separate from Step 2. Both saves now prove persistence before completion. All 982 tests passed with zero skips. Reversing the callback and save order failed both targeted suites. The earlier `be0f7f37` tree is superseded. Main still lacks the local test repair. Preserve the three reviewed blobs for later integration and requalification. The two merged native and declaration fixes remain intact.

### Approval checklist and execution order

Record approver, date, exact inputs and scope at each gate. Steps 1 and 2 have approval. The checkboxes track approvals. No approval transfers between steps.

- [x] **1 · Custody fixture and regressions.** Approved December 31. Local work completed and reviewed January 1. Retain the [result and replay evidence](story-fix-platform-native-preparation-for-projects-result.md#source-and-replay).
- [x] **2 · Platform source binding.** Approved January 1 for the [exact selection below](#step-2-approval-proposal). Stop after isolated regeneration and verification for review. No implementation evidence yet.
- [ ] **3 · Central Builds and consumer alignment.** CiCd maintainer and both owners must agree on [exact inputs and a compliant route](#dependency-scope). Recheck Step 2 on the centrally established base. Reserve Projects edits for 1.18 after Step 5 and separate authorization.
- [ ] **4 · Combined local and live qualification.** Coordinate with 1.26 Platform adoption. Confirm the preparation procedure and separately authorize the pinned runner, hosted writes, denial tests, scoped identities and retention. Integrate the reviewed fixture and approved binding only on an approved base. Require [all checks](#qualification-on-one-candidate) on that same candidate.
- [ ] **5 · Publication and Projects handoff.** Require separate maintainer authorization for publication after qualification. Require [release proof](#verification) and explicit maintainer and Projects owner acceptance of the exact tag, SHA, Builds identity and consumer inputs before handoff. No automatic unblock.

### Step 2 approval proposal

**Approved by the maintainer on 2027-01-01.** The approval covers retaining the four direct gitlinks on Platform `f82b0a1c53e9224183223114d0c526cfff5d5687` (tree `e27be666b254da8b3b75fb804378d7b943710041`) and generating a local review candidate changing only the four `ownerSources.*.sourceRevision` values in `eng/current-tuple-source.json`. The maintainer approved the four rows together as proposed in CiCd `4f76c85e6b72ad5aa2fe8bf942872de4af1c7a50`, including isolated local verification and a receipt. Stop for review. Any different Platform base or source selection requires a new decision.

#### Platform source selection

| Owner | Current binding | Approved revision, already selected by Platform |
| --- | --- | --- |
| EventStore | `23bcf15b` | `7790b3606e44b853e657155bbe679669b994816d` |
| Parties | `ede14d89` | `eb242e26fec0f1c20308ccdae6d2083e65db72c0` |
| Tenants | `25ce2e27` | `04835cd3aacc9d70b25b793b7e88a8581430b07b` |
| Memories | `29f3715e` | `f816920c839893ced2eefa924e9ab67d160dd6f1` |

The [four comparisons](../../../../specs/spec-cicd/evidence/323/2027-01-01-platform-sources.md#four-owner-comparisons) show why. Platform recorded December’s proposed revisions in `047088d0`, then advanced all 18 links in `afa3e99b`. Keep the direct sources principle. Retire the old target SHAs. All four canonical declarations still match, including Tenants lifecycle and Memories candidate profile. Source code changed in all four repositories, so this decision authenticates source identity only. Rolling links back or advancing to owner heads would change dependencies and requires another decision.

#### Step 2 verification after approval

1. Reconfirm [the approval readback and adoption state](../../../../specs/spec-cicd/evidence/323/2027-01-01-platform-sources.md#approval-readback), the exact Platform base, tool scripts, gitlinks, bound commits and canonical manifest SHA-256 values. Capture the original EventStore refusal. Stop on drift in approved inputs or adoption, missing objects, permission refusal or an intervening repair. Never substitute checkout bytes, moving refs or a local tag.
2. Follow [Platform source preparation](https://github.com/Hexalith/Hexalith.Platform/blob/f82b0a1c53e9224183223114d0c526cfff5d5687/eng/tuple-source-preparation.md) in a standalone scratch clone. From the clean index obtain the full tree with `git write-tree`. Run `python3 -B eng/prepare_tuple_sources.py binding --source <full-tree-sha> --output <fresh-file>`. Review before staging only the binding. Regenerate to separate fresh outputs from the staged tree and isolated local commit. Require byte equality with their Git blobs.
3. Require exactly four revision replacements. Keep schema, keys, all four declaration hashes, package provenance SHA-256 `8c1ac8deaaef1b5ec455912b6ececdc84d382ea39583fd1d7c43a5048c16e4d2`, eight package snapshots and all other bytes, modes and links unchanged. Compare full trees including owned paths. Do not overlay Custody, edit dependencies, locks or intake, or change any other product file.
4. Require `current_tuple_source.read_selection` on the staged tree and commit, then `verify_checkout` at that exact commit with direct owners initialized and all eight actual package tags and canonical release blobs authenticated. Run `python3 -B eng/test_current_tuple_source.py -v` (17 controls at readback). Require zero skips and failures, including wrong owner HEAD with unchanged bytes, crossed tags, missing tags, snapshot tampering and duplicate fields. No graph-only credit.
5. Independently record `builds_publication.verify_release` against the recorded Builds link via the authorized GitHub CLI reader. The known 6.27.1/6.27.2 refusal remains a Step 3 blocker. Unexpected results require reassessment. Keep the reviewable binding outside scratch, record base, candidate commit/tree, before/after blobs, digest, diff scope, commands, exits, counts and first failures. Keep logs private. Stop for review even on success.

### Dependency scope

**Step 3 remains undecided.** [Current release and package evidence](../../../../specs/spec-cicd/evidence/323/2027-01-01-platform-sources.md#builds-and-consumer-alignment) withdraws the scoped v6.25.1 recommendation. Platform has already advanced its tuple, CLI, range floor, tool lock, owner lock, snapshots and intake. Reverting would cross the new range floor and reverse 20/24 lock changes.

- **Central decision.** The [approval readback](../../../../specs/spec-cicd/evidence/323/2027-01-01-platform-sources.md#approval-readback) supersedes the earlier preference for v6.27.1. CiCd policy now selects v6.27.2, matching the Platform gitlink. Platform metadata still requires v6.27.1 at `2d3665a65ca6647b57537dffa4351f0e4e8e659d`. Projects and CiCd link untagged `7aba23eb`. Step 3 must reassess the exact tool, range, lock and consumer choices. Only the central owner may establish the approved module links through a compliant route. No global rollback or module-side pin edits. Stop if no compliant route exists.
- **Platform proof.** Reverify signed CLI, Tooling, disabled roll-forward, 24 packages including the run-built Parties closure, eight snapshots and intake. Recheck source bindings after alignment. Require explicit approval for any regeneration beyond Step 2. Investigate the [earlier signed fixture startup failure](../../../../specs/spec-cicd/evidence/323/2027-01-01-platform-sources.md#hosted-evidence) during qualification.
- **Projects contract only.** Reassess the earlier 6.25.1 CLI, 6.0.5 McpCli and conditional EventStore, Tenants and Folders reversions against the new catalog. Under 6.27.1 assess the Module CLI and fixture property together from 6.25.0, PackageDownload and Tooling DLL, five EventStore rows from 8.0.0 to 8.2.0 and four McpCli rows from 6.0.4 to 6.0.6. Review both EventStore paths against released `73f7c664e8323be142acf45e5019de3c5e33e31b`. The current exact 8.0.0/`2ecaf16c` gate requires an explicit contract decision. Preserve it until then. Check all 14 link changes including Tenants and Folders executables, actual nuspecs, propagated catalog properties and six consumers. Keep Evidence CLI 6.23.2 and hosted G-6 separate. Only a qualified stable release may replace Projects’ Platform link.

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
| R6 · Compatible release | Compare the [current alignment](../../../../specs/spec-cicd/evidence/323/2027-01-01-platform-sources.md#builds-and-consumer-alignment) with the approved Platform tree, tuple, CLI range, tool lock and proposed Projects fixture contract. Verify actual consumer resolution in 1.18. | Require one exact immutable commit, release marker, signed CLI and Tooling identity with roll-forward disabled. Verify signatures, SHA-512 and loaded members for all 24 owner packages. Verify all eight snapshots and append-only intake (six matching rows, 16 image records at baseline). Preserve distinct source and package identities. |
| R16 · Tuple resolution | Check every direct gitlink and required checkout. Run `current_tuple_source.read_selection` and `builds_publication.verify_release` independently on the approved commit. | Each of the four revisions and canonical digests matches its direct source. Package snapshots match their own released catalog. Crossed inputs still refuse. Graph-only checks earn no execution credit. |
| R10 · Pending save | For both saves, hold the selected callback after backend persistence and exercise lookup and recovery before actual task completion. Compare the original fixture with the repair. | Original early signal exposes premature recovery. Repaired `Finished` remains pending. `CheckReady` excludes turns with no new state calls or admissions. Keep `Entered` and `Release` distinct. Propagate fault and cancellation from the selected task. |
| R10 · Completed save | Await the exact task returned to the actor. Exercise stage-save and terminal-save recovery and restart. | Stage lookup still returns `Unavailable` but reaches state I/O. Signing returns `Unknown` with original pending bytes, journal count, payload and request ID, zero signatures and durable restart. Terminal lookup and restart retain `Signed` with exactly one signature. |
| R10 · Regression coverage | Run all seven signing budget cases, `ActorPendingFixtureTests`, `ExportKeyDeliveryActorTests`, `CustodyKeyLifecycleTests` and the full Release Custody suite before review and again on the final candidate. | All pass with zero skips, including new deterministic controls. Retain the 30-second virtual budget, all wait bounds and assertions. No sleeps, timing relaxation, actor edits or diagnostic retry credit. |
| R16 · Live evidence | Match the hosted writer, seven OpenBao cases and one Dapr/Redis case to candidate, assembly, harness and result digests. | All nine pass by name, including all four Dapr phases, with owned cleanup or documented hosted retention. Missing inputs and skipped cases stay open. |
| R16 · Platform qualification | On one exact candidate run the approved package-mode Release build, tests, compatibility and package checks, tuple selectors, Catalog Builder, released policy, npm audit and signatures, action lint and locked commitlint over every full message in the push range. | Record base, commit, tree, gitlinks, relevant blobs, lock and result digests, commands, counts and owned-tree comparison. Failures or incomplete required checks block publication. Preserve all audits and assertions. |
| R16 · Release readiness | Analyze the actual latest-tag range with the locked release rules. Recheck adoption, authority, base, candidate, dependency availability and owned content before any authorized push. | Require a truthful releasable range. No forced tag or reclassification. Repeat affected checks on drift. |
| R16 · Handoff | For Platform tuple CI preflight (resolve-sources, host-evidence, all three tuple groups and tuple-verdict) and Catalog builder consumer binding require the latest attempt of each latest matching main push run on the repaired SHA to pass. Match both run IDs and attempts to Qualified Platform source release. | Require a `published` receipt and non-draft, non-prerelease tag newer than v2.34.0 peeled to the same repaired main SHA. Record release ID, tree, run links, attempts and artifact digests. Repeat the companion and declaration regressions on that released source. Recheck mutable tags at consumption. Reject PR-only, untagged main, stale, skipped, failed, cancelled or no-release results. Record explicit maintainer/Projects-owner approval of the replacement tag, SHA and compatible inputs before changing Projects. |

Verify: Trace the failing companion case to its passing regression on the released source. Independently match that release to the approved Projects inputs. Hand off the receipt without claiming a Projects test pass.

## Projects requalification

[Story 1.18](story-migrate-projects-plan.md#local-release-requalification-2026-12-27) owns these checks **after** the approved handoff. Its [full acceptance contract](story-migrate-projects-plan.md#tasks--acceptance) remains in force.

1. Refresh Projects main and dependencies from the [January 1 readback](../../../../specs/spec-cicd/evidence/323/2027-01-01-platform-sources.md#remote-snapshot). Recheck [JWT and fixture grant repairs](../../../../specs/spec-cicd/evidence/18/2026-12-27-projects.md#committed-local-candidate) and preserve bootstrap work. Apply only separately approved [consumer changes](#dependency-scope) with central handling of the Builds link. Reverify releases, locked CLI, owner packages, declarations, images, policy, whole commit range, owned tree and full audited Release/package build on the new inputs.
2. Run the released module tool's `prepare-native-build` against the real manifest in a fresh workspace. Bind `test.durable-story-7-1-package` to the Release/net11.0 MTP DLL, assets and project. Require a sealed build and signed receipt. Run `test --profile durable-story-7-1-package --mode package` through the authenticated running Platform descriptor with that same build. Preserve missing-receipt HXW013 and source/package mismatch HXC002 refusals.
3. Match the run ID and owner receipt to two distinct passing TRX rows with zero skips, `ProjectsDomainAndEventStoreBindingsAreReadyWithOwnedPersistenceAsync` (including isolated Redis) and `EventStoreGatewayRefusesAnonymousCommandStatusAsync` (HTTP 401). Verify exact-run cleanup and empty runner inventory. Reject bare DLL runs, reruns on a different build, historical TRX and fixture-only cleanup proof.
4. Repeat all eight ordinary suites including isolated Dapr/Redis restart, package gates, six consumers, retained generator output and both product hooks. Resolve the separate HXW006 shared-stage mapping failure and both npm audit failures. Diagnose bootstrap command status and activation timeout. Require all six browser phases, all four scenarios, both authorities, readiness, production guard, Playwright, independent durable state, denial, telemetry and teardown. Earlier 3,731 ordinary passes and nine browser configuration passes give no native or browser acceptance credit.
5. Apply the Projects-only pre-adoption procedure before any authorized preparation push. Reconfirm AD-21 including live Zot and NuGet scopes and a refreshed review of CodeQL analyses (106 at the December 27 baseline). Preserve legacy access through authenticated App cutover. Retain the normal post-adoption checker, maintainer cleanup, green adopted CI and genuine post-adoption Nightly with release or authenticated nothing-to-release, CodeQL, independent scan and applicable delivery evidence. No automatic unblock or acceptance.

## Next development prompt

Step 2 approval is recorded. Use this prompt in a fresh session to start implementation.

```text
$bmad-agent-dev Story 1.323 — Platform source binding only. First verify the dated maintainer approval for the exact Step 2 table. If absent or different, stop. Keep 1.323 and 1.18 blocked. Read the story, January 1 source receipt, result and review, and December 31 diagnostic. Follow CiCd AGENTS.md including command-local verified jpiquot, no GH_TOKEN or GITHUB_TOKEN, gh auth git-credential for HTTPS, and nonrecursive Git.

Use a standalone run-with-temp clone under $TMPDIR. Confirm fresh Platform origin/main f82b0a1c53e9224183223114d0c526cfff5d5687 and tree e27be666b254da8b3b75fb804378d7b943710041, adoption and the exact binding inputs in the January 1 receipt, including its approval readback. Retain the Step 2 table’s direct EventStore 7790b360, Parties eb242e26, Tenants 04835cd3 and Memories f816920c revisions using their full identities. Stop on input drift or access refusal.

Follow “Step 2 verification after approval” exactly. Generate only eng/current-tuple-source.json from the exact Git tree. Prove the four revision-only changes and byte parity on the staged tree and scratch commit. Authenticate owner checkouts, package releases and snapshots. Run the isolated source controls. Record the separate Builds refusal without fixing it. Preserve a reviewable local result and evidence outside scratch. Stop for review.

Leave the reviewed 2ec90abd Custody archive separate. No other product edits, shared checkout edits, gitlink, dependency, lock, owned-file or Projects changes. No Steps 3–5, live tests, push, PR, merge, dispatch, publication, adoption, delivery or access changes.
```

## Replan for 2026-12-31

Historical baseline. Use the [January 1 decision point](#january-1-decision-point) for current inputs. The [15:15 UTC diagnostic](../../../../specs/spec-cicd/evidence/323/Story-1.323-diagnostic-2026-12-31.md#readback) updates the [earlier assessment](../../../../specs/spec-cicd/evidence/323/2026-12-31-platform-projects.md). The [December 27 Platform results](story-fix-platform-native-preparation-for-projects-result.md#qualification-on-the-exact-candidate) remain evidence only for their recorded inputs.

- Platform main `18108769` contains `14e29614` and `55a8eb91`. All four repair blobs and modes match. **Do not replay them.** Stable v2.34.0 points to the unrepaired parent `699e5807`. [Tuple preflight stopped at EventStore](../../../../specs/spec-cicd/evidence/323/2026-12-31-platform-projects.md#platform-release-refusal), Catalog Builder alone passed and both source checks refused publication.
- Projects main advanced from `120b6b6e` through bootstrap `1cb10045` to **`adb56b47`**, tree `8a808a3950c2bba65d622e081af7476cfbefc472`. **14 gitlinks changed.** Preserve bootstrap, JWT and grant work. Route the legacy skill-renderer failure separately under R10. Neither that CI run nor earlier ordinary passes prove native readiness.
- The [controlled Custody probe](../../../../specs/spec-cicd/evidence/323/Story-1.323-diagnostic-2026-12-31.md#custody-regression) established a fixture race. `Finished` can fire after backend persistence while the save task returned to the actor is pending. Early notification reproduced both failures (5/7). Late notification and joining the task each passed 7/7, with 976/976 on the joined full run and unchanged production DLL. December 27 lacked a task trace. Its individual failures cannot be attributed conclusively. Disposable instrumentation supplies no repair or qualification credit.

## References

- Current inputs — [January 1 source readback](../../../../specs/spec-cicd/evidence/323/2027-01-01-platform-sources.md) and [Custody result and review](story-fix-platform-native-preparation-for-projects-result.md#code-review)
- Diagnostic — [December 31 receipt](../../../../specs/spec-cicd/evidence/323/Story-1.323-diagnostic-2026-12-31.md) · original SHA-256 `56d76a2cdc5728a87c036deab6ab3361ac61fcf1105cf1894062c72e2b9c0dbc`
- Parent — [R6, R10 and R16](../epic-cicd.md#requirements)
- Diagnosis and inputs — [Projects qualification, December 27](../../../../specs/spec-cicd/evidence/18/2026-12-27-projects.md)
- Authority — [Platform preparation](story-migrate-platform-plan.md#intent), [Projects preparation](story-migrate-projects-plan.md#boundaries--constraints) and [publication procedure](../../../../../docs/pre-adoption-publication.md#select-the-applicable-procedure)

## Notes

- Decision: 2026-12-31 — The controlled race resolves the diagnostic question for both saves. Repair and regression proof were pending at that point. Separate step 1 from source approval, superseding the combined first approval in the diagnostic receipt.
- Decision: 2026-12-31 — The maintainer approved step 1 only against the replan at `93620eb1`. Recheck the diagnostic baseline `18108769` against fresh Platform main. Approval covers the local fixture repair and regression tests for stage-save and terminal-save. Implementation and evidence review followed under this approval. Keep both stories blocked.
- Decision: 2027-01-01 — Record Step 1 complete on reviewed tree `2ec90abd`, superseding the outstanding proof above. Hold both stories for the [Step 2 decision](#step-2-approval-proposal). No later approval granted.
- Decision: 2027-01-01 — The maintainer approved [Step 2 only](#step-2-approval-proposal) as proposed at `4f76c85e`. Keep both stories blocked through local verification and review. Steps 3–5 remain separately gated.
- Unknown: Which central Builds alignment route, Projects inputs and qualification runner will the owners authorize for Steps 3 and 4?
- High risk because a broader realm exemption could mask missing authentication inputs. As an additional review check, inspect the companion output and retained diagnostics for leaked generated secrets without recording their values.
