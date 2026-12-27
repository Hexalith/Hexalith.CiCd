---
id: 323
type: story
title: "Fix Platform native preparation for Projects"
parent: epic-cicd
covers: [R6, R10, R16]
context: [_bmad-output/specs/spec-cicd/evidence/18/2026-12-27-projects.md, _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-migrate-projects-plan.md, _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-migrate-platform-plan.md, docs/pre-adoption-publication.md]
after: []
refined: false
hitl: true
risk: high
---

# Fix Platform native preparation for Projects

## Description

Hexalith.Platform prepares the Projects package profile with the same generated Conversations realm inputs as authenticated launch. The maintainer approves an exact compatible Platform release for Story 1.18 to requalify.

The [December 27 attempt](../../../../specs/spec-cicd/evidence/18/2026-12-27-projects.md#native-boundary) stopped before sealing. Platform v2.33.0 left `UseGeneratedRealm` false in `PlatformNativeBuildProducer`. The Conversations domain then required `Authentication:WorkloadJwtBearer:Authority` before the run could supply it. No signed receipt, run ID, owner allocation or native TRX resulted.

## Requirements

- **R10** WHEN the exact Projects `durable-story-7-1-package` MTP plan enters native preparation, `PlatformNativeBuildProducer` shall select the generated realm before resolving server bindings.
- **R10** WHEN resolving Conversations domain inputs, Platform shall defer the same run-owned values as authenticated prepared Development launch.
- **R10** IF a required input outside those generated bindings is missing, THEN Platform shall refuse preparation before sealing.
- **R10** IF a plan fails the existing Projects package selector, THEN the producer shall withhold the Projects realm behavior.
- **R10** WHEN preparation succeeds, Platform shall return the audited Release components for the selected package closure.
- **R10** IF prepared owner evidence is missing or mismatched, THEN Platform shall refuse launch before resource allocation.
- **R6** WHEN qualifying the replacement, the developer shall prove compatibility with the exact immutable Builds release selected by Projects.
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
| R6 · Compatible release | Compare the [recorded pins](../../../../specs/spec-cicd/evidence/18/2026-12-27-projects.md#authority-and-release-selection) with fresh release metadata, peeled tags, gitlinks, tuple, CLI range, signed tool lock, owner packages, intake and declaration provenance. | Projects and Platform must agree on one exact immutable Builds commit. Baseline v6.25.0 (`4abb3245`) uses CLI and fixture PackageDownload 6.25.0 with roll-forward disabled, 24 locked packages and eight declarations. Platform main selected v6.25.1 (`29b3dcba` for Builds). If alignment needs a different pin, stop for separate authorization and central handling of owned changes. Requalify all changed inputs. |
| R16 · Platform qualification | On one exact candidate run the approved package-mode Release build, tests, compatibility and package checks, tuple selectors, Catalog Builder, released policy, action lint and locked commitlint over every full message in the push range. | Record base, commit, tree, gitlinks, relevant blobs, lock and result digests, commands, counts and owned-tree comparison. Failures or incomplete required checks block publication. Preserve all audits and assertions. |
| R16 · Handoff | For Platform tuple CI preflight and Catalog builder consumer binding require the latest attempt of each latest matching main push run on the repaired SHA to pass. Match both run IDs and attempts to Qualified Platform source release. | Require a `published` receipt and non-draft, non-prerelease tag newer than v2.33.0 peeled to the same repaired main SHA. Record release ID, tree, run links, attempts and artifact digests. Recheck mutable tags at consumption. Reject PR-only, untagged main, stale, skipped, failed, cancelled or no-release results. Record explicit maintainer/Projects-owner approval of the replacement tag, SHA and compatible inputs before changing Projects. |

Verify: Trace the failing companion case to its passing regression on the released source. Independently match that release to the approved Projects inputs. Hand off the receipt without claiming a Projects test pass.

## Projects requalification

[Story 1.18](story-migrate-projects-plan.md#local-release-requalification-2026-12-27) owns these checks **after** the approved handoff. Its [full acceptance contract](story-migrate-projects-plan.md#tasks--acceptance) remains in force.

1. Refresh Projects main and remote dependencies. Preserve the [local candidate](../../../../specs/spec-cicd/evidence/18/2026-12-27-projects.md#committed-local-candidate) at `129b3201`, including JWT and fixture grant repairs. Reconcile only approved changes. Keep Tenants `bb8d3fec`, both EventStore gitlinks at `2ecaf16c` (8.0.0) and owned Builds fixed absent separate approval. Reverify releases, locked CLI, owner packages, declarations, images, policy, whole commit range, owned tree and full audited Release/package build on the new inputs.
2. Run the released module tool's `prepare-native-build` against the real manifest in a fresh workspace. Bind `test.durable-story-7-1-package` to the Release/net11.0 MTP DLL, assets and project. Require a sealed build and signed receipt. Run `test --profile durable-story-7-1-package --mode package` through the authenticated running Platform descriptor with that same build. Preserve missing-receipt HXW013 and source/package mismatch HXC002 refusals.
3. Match the run ID and owner receipt to two distinct passing TRX rows with zero skips, `ProjectsDomainAndEventStoreBindingsAreReadyWithOwnedPersistenceAsync` (including isolated Redis) and `EventStoreGatewayRefusesAnonymousCommandStatusAsync` (HTTP 401). Verify exact-run cleanup and empty runner inventory. Reject bare DLL runs, reruns on a different build, historical TRX and fixture-only cleanup proof.
4. Repeat all eight ordinary suites including isolated Dapr/Redis restart, package gates, six consumers, retained generator output and both product hooks. Resolve the separate HXW006 shared-stage mapping failure and both npm audit failures. Diagnose bootstrap command status and activation timeout. Require all six browser phases, all four scenarios, both authorities, readiness, production guard, Playwright, independent durable state, denial, telemetry and teardown. Earlier 3,731 ordinary passes and nine browser configuration passes give no native or browser acceptance credit.
5. Apply the Projects-only pre-adoption procedure before any authorized preparation push. Reconfirm AD-21 including live Zot and NuGet scopes and review of the 106 CodeQL analyses. Preserve legacy access through authenticated App cutover. Retain the normal post-adoption checker, maintainer cleanup, green adopted CI and genuine post-adoption Nightly with release or authenticated nothing-to-release, CodeQL, independent scan and applicable delivery evidence. No automatic unblock or acceptance.

## References

- Parent — [R6, R10 and R16](../epic-cicd.md#requirements)
- Diagnosis and inputs — [Projects qualification, December 27](../../../../specs/spec-cicd/evidence/18/2026-12-27-projects.md)
- Authority — [Platform preparation](story-migrate-platform-plan.md#intent), [Projects preparation](story-migrate-projects-plan.md#boundaries--constraints) and [publication procedure](../../../../../docs/pre-adoption-publication.md#select-the-applicable-procedure)

## Notes

- High risk because a broader realm exemption could mask missing authentication inputs. As an additional review check, inspect the companion output and retained diagnostics for leaked generated secrets without recording their values.
