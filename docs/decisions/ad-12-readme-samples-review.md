---
title: "AD-12 review of packaged README samples"
template: decision-record
version: 1.4.0
category: decisions
status: final
decision_status: accepted
created: "2026-12-24"
updated: "2026-12-24"
sources:
  - "../ad-12-native-readme-samples.md"
  - "../../_bmad-output/initiative-cicd/architecture-cicd-2026-11-07/architecture-cicd-2026-11-07.md"
  - "../../_bmad-output/initiative-cicd/tickets/epic-cicd/pipeline-stages.md"
  - "../../tools/render.py"
  - "../../../docs/_bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md"
  - "../../../docs/_bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-deliver-full-docs-checker-sample-step-and-release-selector-in-builds.md"
  - "../../../docs/_bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-deliver-full-docs-checker-sample-step-and-release-selector-in-builds-plan.md"
  - "https://github.com/Hexalith/Hexalith.Builds/tree/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73"
  - "https://github.com/Hexalith/Hexalith.Builds/actions/runs/51530932839"
---

# AD-12 review of packaged README samples

## Status

**Accepted on 24 December 2026.** The maintainer approved the restore clarification in this review (“Approve the restore clarification”) for proposal blob `1ff2f348a6eac5d8461dbc00b8aec3dda2788e77`. **Hold Docs adoption.** Builds v6.23.2 permits alternate targets.

The Docs Story 2.6 plan records prior approval of the [AD-12 amendment][decision] for the next release. The working decision, [spine][order] and [stage table][stages] matched its three Git blobs before this clarification. Only the spine changed, from `8ade24fef5f34126f07a82480f564fc69bcf942b` to `d1689ef96be8a18d05ebac9359957ffc3b0e9a10`. CiCd `cc4a69dbe5c4178bddcd68842ff15912e1b47a14` contains the [original draft][draft].

## Context

The [SDK and build convention][conventions] previously required the [signed, nuget.org-only configuration][nuget] “everywhere”. The [sample executor][consumer] generates a two-source configuration without that trusted-signer requirement. [Signed product validation][validation] retains the shared policy and adds its own candidate feed and trusted job author.

## Decision drivers

Prove that a fresh consumer can use this revision’s unpublished packages (R1, R5). Preserve local reproduction (R20), one implementation (NFR-5) and measurable CI cost (NFR-7).

## Options considered

A nuget.org-only restore cannot find the unpublished version. Extending the shared configuration would expose unrelated restores to a temporary feed. Per-example isolation costs a cold restore.

## Decision

**Builds will limit the following exception to generated README consumers.** It applies to the hosted stage and the same executor in local checks.

> Publisher and release builds retain the shared configuration, signature controls and applicable audits. Each stage 3 README consumer clears inherited sources and fallback folders and uses one empty private cache for `NUGET_PACKAGES` and `--packages`. Map every verified local ID, including transitives, exclusively to `local-sample-feed`. Map only `*` to one upstream for external packages and targeting packs. Before building, compare local versions in `obj/project.assets.json` with `feed_versions`. Verify feed origin and archive bytes. Fail on missing or substituted dependencies. Never publish this feed or reuse its settings for product validation.

## Consequences

The [single job][workflow] retains the approved order.

| Position | Verified contract |
| --- | --- |
| Guard through stage 2 | Guard and commitlint → validate settings → enabled offline documentation check → Release package restore and build. A valid `solution: none` stops before restore. |
| Stage 3 | Successful units → optional hosted Debug/source → [one sample invocation][unit] if enabled. Check [saved root and configuration][pipeline]. Pack the same outputs with `--no-build --no-restore` at a unique version. Verify archive READMEs and compare each example’s stdout line by line. |
| Stage 4 | Setup once → enabled `after-unit-tests` → integration → enabled `after-integration-tests`. Sample failure blocks all four even with docs off or warning. Preserve cleanup and diagnostics. |

The [local check][local] uses the same executor after units, without hosted Debug/source or hooks. Hooks cannot call Builds or repeat the step.

**Managed inputs.** [Render parity][render] passed. All 13 registrations use `docs: warn` and omit `readmeSamples` and `docsSuppressions`. Disposable renders confirmed the [schema][schema] and [loader][loader] contract.

| Setting | Omitted in delivered JSON | Story 2.7 rendering through setup |
| --- | --- | --- |
| `docs` | Off | Preserve reviewed mode. Schema default is warn. |
| `docsSuppressions` | None | Reviewed exceptions or `[]`. |
| `readmeSamples` | Disabled | Boolean only, false unless enabled. Reject true without a solution. No workflow input. |

Builds and CiCd confirm inputs before rendering. Story 2.7 reconciles the 17-module target and coordinates pilot removal on delivery.

## Confirmation

[Immutable v6.23.2][release], [main CI][ci] and [release dispatch][dispatch] agree on `7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73`. [Artifact 17747067599][artifact] matches the release trailer, SHA-256 `4e9c5a58adf65ba49a66e216b09b5721e928b7d3882a2bcf337a1305010e12cb`.

| Evidence | Result |
| --- | --- |
| [Hosted sample][sample] | Two unit and two Debug/source tests passed. One invocation took 13.1 s. README line 19 printed `42` on `net11.0` using `Hexalith.Sample/0.0.0-sample.v29023b4b37100d619c56aa64` before setup. |
| [Builds checker][own] | Samples skipped. Warning mode took 0.193 s. All 386 JSONL findings matched locally, one fail-level, 385 reports, zero suppressed. |
| [Python][python], [catalog][catalog], [lint][lint] | 19/19 groups, catalog and online lint passed. [Selector][selector] replay confirmed exact module `docs(readme)` patch, other docs excluded, feature and breaking precedence, Builds exclusions for docs, test and style. |
| Tag replay | 63 focused and five package-family tests passed. Two units passed and the sample printed `42`. Log SHA-256 `16eb20994e67f51c009744e50b28bd3e35401a4b3bc851e4806c2ce8cc95539e`. |

**Release blocker.** [Prepare][prepare] checks the declared SDK. The [executor][executor] accepted `net10.0` up to a mocked pack call and skips the isolated SDK check before restore. Builds main `67280ec94447d7151e5686904ad478e344bbcb2f` has the same executor. Applying the plan’s four-file patch there in isolation rejected `net10.0` before pack and passed 16 sample and five package-family tests. The separate Works catalog failure on `f2360dd6` cleared in a clean replay of `91fa61c90f435731f1dbfe4ef3d4767abc058cad` (5/5). Neither local run qualifies a release.

1. **Builds** must qualify and release a frozen .NET 11-only revision. Repeat required CI, hosted sample, checker timing, selector, missing reference pack and four negative restores. Record the tag, SHA, job links and package evidence.
2. **Docs** then moves both pins together, retains `warn`, `hub` and `[]`, and reconciles inventories. Record the Docs SHA, timings and successful job links. Compare findings, suppressions and exits separately for standalone versus Documentation check and paired versus Documentation registry. The [pilot run][pilot] used the old pins.

## Links

The [amendment][decision] records the archive checks, pilot transition and prior qualification. The working specification and plan in `sources` govern Story 2.6. This approval grants no pin change, rollout, publication or visibility change.

[decision]: ../ad-12-native-readme-samples.md
[draft]: https://github.com/Hexalith/Hexalith.CiCd/blob/0ef140af89c9a5ee13e693cb4ba2dbbeca1038c2/docs/ad-12-native-readme-samples.md
[conventions]: ../../_bmad-output/initiative-cicd/architecture-cicd-2026-11-07/architecture-cicd-2026-11-07.md#consistency-conventions
[order]: ../../_bmad-output/initiative-cicd/architecture-cicd-2026-11-07/architecture-cicd-2026-11-07.md#ad-12--ci-job-shape
[stages]: ../../_bmad-output/initiative-cicd/tickets/epic-cicd/pipeline-stages.md
[render]: ../../tools/render.py
[nuget]: https://github.com/Hexalith/Hexalith.Builds/blob/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73/NuGet.ci.Config
[validation]: https://github.com/Hexalith/Hexalith.Builds/blob/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73/Github/lib/product_validation.py#L435-L459
[consumer]: https://github.com/Hexalith/Hexalith.Builds/blob/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73/Github/lib/readme_samples.py#L179-L201
[prepare]: https://github.com/Hexalith/Hexalith.Builds/blob/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73/Github/lib/ci_pipeline.py#L441-L447
[artifact]: https://github.com/Hexalith/Hexalith.Builds/actions/runs/51534036661/artifacts/17747067599
[pilot]: https://github.com/Hexalith/Hexalith.Docs/actions/runs/50652986697
[release]: https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.23.2
[schema]: https://github.com/Hexalith/Hexalith.Builds/blob/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73/schemas/hexalith.ci.v1.json
[loader]: https://github.com/Hexalith/Hexalith.Builds/blob/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73/Github/lib/ci_config.py
[local]: https://github.com/Hexalith/Hexalith.Builds/blob/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73/Github/lib/local_check.py#L169-L192
[ci]: https://github.com/Hexalith/Hexalith.Builds/actions/runs/51530932839
[dispatch]: https://github.com/Hexalith/Hexalith.Builds/actions/runs/51534036661
[workflow]: https://github.com/Hexalith/Hexalith.Builds/blob/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73/.github/workflows/ci.yml#L99-L169
[unit]: https://github.com/Hexalith/Hexalith.Builds/blob/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73/Github/ci-unit-tests/action.yml#L42-L50
[pipeline]: https://github.com/Hexalith/Hexalith.Builds/blob/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73/Github/lib/ci_pipeline.py#L1228-L1264
[executor]: https://github.com/Hexalith/Hexalith.Builds/blob/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73/Github/lib/readme_samples.py#L426-L471
[sample]: https://github.com/Hexalith/Hexalith.Builds/actions/runs/51530932839/job/159256843951
[own]: https://github.com/Hexalith/Hexalith.Builds/actions/runs/51530932839/job/159256843960
[python]: https://github.com/Hexalith/Hexalith.Builds/actions/runs/51530932839/job/159256843500
[catalog]: https://github.com/Hexalith/Hexalith.Builds/actions/runs/51530932839/job/159256843886
[lint]: https://github.com/Hexalith/Hexalith.Builds/actions/runs/51530932839/job/159256843848
[selector]: https://github.com/Hexalith/Hexalith.Builds/blob/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73/Github/lib/tests/test_release_version.py
