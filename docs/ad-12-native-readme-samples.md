---
title: "AD-12 amendment for native README samples"
template: decision-record
version: 1.4.0
category: decisions
status: accepted
created: "2026-12-24"
updated: "2026-12-24"
sources:
  - "../_bmad-output/initiative-cicd/architecture-cicd-2026-11-07/architecture-cicd-2026-11-07.md"
  - "../_bmad-output/initiative-cicd/tickets/epic-cicd/pipeline-stages.md"
  - "../tools/render.py"
  - "../../docs/_bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-deliver-full-docs-checker-sample-step-and-release-selector-in-builds.md"
  - "../../docs/_bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-deliver-full-docs-checker-sample-step-and-release-selector-in-builds-plan.md"
  - "../../docs/_bmad-output/initiative-docs/launch-ledger.md"
  - "../../docs/_bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md"
  - "https://github.com/Hexalith/Hexalith.Builds/tree/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73"
  - "https://github.com/Hexalith/Hexalith.Builds/actions/runs/51530932839"
---

# AD-12 amendment for native README samples

## Status

**Accepted on 24 December 2026.** The maintainer approved [the reviewed amendment][reviewed] in this session (“approve”). The decision covers [AD-12, CI job shape][ad12], the managed input compatibility rule and the .NET 11 requirement for README samples. Story 2.6 remains open.

| Decision | Rule | Disposition |
| --- | --- | --- |
| CiCd stage order | Admit the native step and the compatibility rule below. | Approved |
| README sample framework | Require SDK 11 and `net11.0` only. Test missing targeting packs on .NET 11. | Approved for README samples |
| Release sequence | Qualify a new release after approval. v6.23.2 permits alternate targets. | Pending hosted qualification and maintainer release |

## Context

[Docs Story 2.6][story] requires CiCd admission **before** the Builds release. The 20 December plan tested `eb67ea70bbd960e6efe1918c8f8783edaeabaedd`. [Builds v6.23.2][release] now contains that candidate. CiCd already selects it in [builds-version](../builds-version). At release time the [stage table][stages] omitted the sample check. This approval applies prospectively.

## Decision drivers

Prove that a consumer can use the packages built from this revision (R1, R5). Preserve early failure, one shared job and local reproduction (CAP-2, CAP-3, CAP-5, R20). Keep one owner for each check and measure CI cost (NFR-5, NFR-7).

## Options considered

| Option | Benefit | Cost |
| --- | --- | --- |
| Keep pilot hooks only | No immediate migration | Duplicates sample logic and omits the local gate. Hooks cannot call Builds. |
| Add a separate job | Isolates consumer work | Requires another checkout and proof that transferred outputs belong to this build. |
| **End stage 3 with one native step** | Reuses Release outputs and stops before setup or hooks | Each enabled example adds an isolated restore, build and run. External dependencies need an upstream. |

## Decision

**Builds will run one optional packaged README step at the end of stage 3.** The [pipeline stages][stages] follow [AD-12][ad12]. Keep the existing guard, audit, coverage, timeout and cleanup rules.

| Position | Rule |
| --- | --- |
| After stage 1 guard and commitlint | During prepare, validate settings and run the enabled offline documentation check before restore, including for `solution: none`. Stop on guard, configuration or blocking check failure. A valid no-solution run ends here. |
| Stage 2 | Restore and build once in Release package mode. Preserve the existing preparation and workspace lifetime. |
| Stage 3 | Run classified unit projects in order, stopping at the first failed project. Complete any configured hosted `tests.debugSource` qualification. On success, the unit composite must run `--phase samples` exactly once if its validated `readmeSamples` output is `true`. Fail if the saved unit state is missing or its root or configuration differs. |
| Stage 4 | After stage 3 succeeds, set up the environment once, run the enabled `after-unit-tests` hook, integration tests and the enabled `after-integration-tests` hook, in that order. |

**Configuration.** In the [managed configuration][config] and [setup registry][setup], CiCd owns `setup/<Repo>.yml` → `.github/hexalith-ci.json`. Builds validates the [schema][schema] and [loader rules][loader]. The top-level `readmeSamples` accepts only a boolean. Absent or false skips execution. True requires a solution with Release package outputs. Reject true with `solution: none`, strings, numbers and null. No caller input, repository switch or new hook.

**Execution.** Follow [Docs AD-9][ad9]. Pack the same revision’s stage-2 outputs with `--no-build --no-restore` at a unique unpublished version. Verify the archive inventory, IDs, versions and nuspec-selected README against the project README or root fallback. Allow only UTF-8 BOM and CRLF normalization. Extract every required root “Use the package” and package `## Usage` group. Earlier consecutive `csharp` blocks define types, the last holds the program, and one following `text` block gives expected output. A prompt cannot replace it. Tool-only and obsolete pages may omit C# examples.

**Framework policy.** Use SDK 11 and target `net11.0` for README samples. Omit `--tfm` or specify `--tfm net11.0`. Reject other targets before packing and verify the actual SDK in each isolated consumer before restore. The [hosted composite][unit] uses the repository SDK without an override. The [v6.23.2 executor][executor] still accepts other targets.

Give each consumer an empty private cache shared by `NUGET_PACKAGES` and `--packages`. Clear inherited sources and fallback folders. Map every verified local ID, including transitives, exclusively to `local-sample-feed` and only `*` to one upstream for external dependencies and targeting packs. Before build, verify local versions in `obj/project.assets.json` against `feed_versions`, then confirm feed origin and archive bytes. Never substitute an upstream copy or publish the temporary feed.

Fail stage 3 on any packing, extraction, restore, provenance, compilation or execution error, timeout or line-by-line stdout mismatch, even with `docs: warn` or `off`. Skip environment setup, hooks and integration tests on failure.

[Local checking][local] uses the same executor after successful units, without hosted Debug/source qualification or hooks. [Custom actions][hooks] must neither invoke Builds nor repeat the native step.

## Consequences

- **Rendering belongs to Story 2.7.** At CiCd `f9893f4442f9626b618d3d1aaee29b696665395d`, all 13 registered configurations have `docs: warn`. All omit `readmeSamples` and `docsSuppressions`. The [renderer][render] applies the schema default for `docs` only among these three. A disposable render accepted explicit true, false and `[]`, rejected quoted true and rejected true without a solution. Baseline render parity passed.
- **Compatibility rule for AD-1 and AD-3.** Accept omissions in existing documents as samples disabled, no suppressions and legacy docs off. For rollout, explicitly render all three settings through setup. Preserve reviewed modes and exceptions. Use false and `[]` where no opt-in or exception applies. Managed checks use the module profile. Own CI and standalone callers retain their committed `.github/hexalith-docs.json`.
- **Pilot transition.** Reconcile the 17-module target with the 13 registrations in Story 2.7. Coordinate removal of duplicate sample work with Commons and PolymorphicSerializations owners when native execution reaches them. Keep pilot coverage until then. Managed rollout is independent of Story 2.6 qualification.
- **Scope.** Story 2.7 delivery, commit lint and Sonar decisions remain separate. Selector policy admission precedes any module republish. This decision grants no promotion, migration, publication or visibility approval.

## Confirmation

[Immutable release 495763046][release] resolves to `7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73`, tree `f7aeeefe1017a02739c63aa3018425bc968d92b3`. [Main CI][ci] and [release dispatch][dispatch] succeeded on that commit. The [workflow][workflow], [unit composite][unit], [pipeline][pipeline] and [executor][executor] match the 20 December candidate. The shared Markdown scanner changed to recognize `--!>` comment endings. The released suite covers both endings.

| Evidence | Result on the release revision |
| --- | --- |
| [Hosted sample][sample] | Units and Debug/source passed. One sample invocation at 06:56:58 UTC produced `42` at 06:57:11 from `README.md` line 19 on `net11.0`. Environment setup followed, then the hook at 06:58:05. Assets selected `Hexalith.Sample/0.0.0-sample.v29023b4b37100d619c56aa64`. Archive SHA-256 `360d7f4adabe81e071d8fc8439965cfaaa1e0df2c443e2219cbaf0a64bf534d8`. |
| [Builds own check][own] | Warning mode, module profile, **0.193 s**. Local and hosted JSONL matched across 386 findings, one fail-level, 385 reports, zero suppressed. SHA-256 `dd4187d07ce491cc92af68ec8cff141c9e4191d4f05ee41fd81781ec2800bbd6`. The unit output was false and the job skipped the sample command. |
| [Python 3.12][python], [catalog][catalog], [workflow lint][lint] | 19/19 locked groups, five package-family tests and online audit passed. Includes guard and local parity, malformed settings, failed units, state drift, hook blocking and archive checks. [Selector tests][selector] verified exact module `docs(readme)` from 2.3.4 to 2.3.5, other docs no release, feature and breaking precedence, and Builds exclusions for docs, test and style. |
| Local replay | 14 sample tests and five package-family tests passed. The sample solution passed two units and printed `42`. Replay log SHA-256 `24a2ef474091742a1d54caa52a04ea2ddd093f41c7e383c315480812bfd2e191`. |
| Controlled feeds | SDK 11.0.101 printed `42` for both net11.0 and net10.0. Metadata showed local A → local B → upstream C, unused local D and upstream 10.0.16 targeting packs. With originals upstream and cached, missing A or B failed NU1101, higher-only A failed NU1102 and assets validation rejected B/1.0.0. All four stopped before build. Log SHA-256 `c9d199b2bbaf00ec845c85832817bb2dfd9e81ab2a2ed7cb32c85edf1f80e496`. |

The sample took about 13 seconds on one fixture. Measure [standard-module p90 against 10 minutes][baseline] after rollout. Story 3.11 owns the two-minute EventStore comparison.

### .NET 11 alignment after v6.23.2

The [original verification matrix][matrix] and [original Docs AD-9][ad9] allowed a second target. The amended Docs contract requires .NET 11 only. The controlled-feed result above records the older test. It gives no qualification credit for the new restriction.

The local Builds sample passed two unit tests and printed `42` on `net11.0`. Both verifiers rejected other targets. The replacement fixture kept the .NET 11 runtime and pruning metadata, then removed the reference pack from an isolated SDK copy. Restore metadata confirmed that the explicit upstream supplied `Microsoft.NETCore.App.Ref` 11.0.1. All four missing or higher-only local package cases stopped before build. Matrix log SHA-256 `d0fbd5c999039d042f92b1712a3081c02a13e6f7d236e2beaf706af9a7e63667`.

The first pipeline run passed 73 of 74 tests. The timeout-budget test exhausted its budget before process startup on both the unmodified baseline and the edited copy. On 24 December the Python 3.12 rerun passed all 74 tests without any changes to timeouts or assertions. Log SHA-256 `dc0ccf6d9a85636bcb1ecfb4e189937186d8d2ff4552d316bb28163610c53e43`. Repeat the suite on the frozen release candidate.

### Remaining gates

1. **Builds maintainer** must confirm the managed inputs with CiCd before rendering. CiCd approved stage 3 before the next release. Repeat the full qualification on its frozen revision and record the tag, SHA, hosted sample, checker timing and selector results. Preserve both Docs pins until hosted Builds qualification and the release are recorded.
2. **Docs maintainer** must coordinate the [workflow][docswf] (`acefd8f54695ad722e0a339881a90906c9dc173d`) and direct gitlink (`94e0d13a358b8e945fd20245eb46043a36fbde36`) at the same qualified SHA. Preserve `warn`, `hub` and empty suppressions. The released checker preview on Docs `04b986a8d66d913f6a56fc7733ddfd9eb0bfed8d` reported one missing MIT license advisory. Confirm rights separately.
3. **Docs verification** requires the [story commands][story] on a committed candidate with history, 19 direct pins and the approved external BmadSkills revision. Run tests, source and 16-rule audit, paired check and standalone checker. Reconcile [inventory totals][ledger] in the same change. Without fresh owner evidence keep Docs pending at zero, return Builds to pending at two and retain AI.Tools pending, giving 18/21 confirmed if unchanged.
4. **Before closure**, record the candidate SHA, both successful hosted job URLs and elapsed time. Match Documentation check to the standalone result and Documentation registry to the paired result separately, including findings, suppressions and exits. Before promotion, refresh 21-source calibration for changed patterns and require zero weekly findings per new rule in fail-mode repositories. Revisit visibility separately for each new candidate.

## Links

The [original Story 2.6 specification][story] establishes the release sequence. The Docs working copies listed in `sources` at approval define the .NET 11 requirement. Their pre-approval SHA-256 digests were `ee5cfd188079d194572e4e557d7426433a6d911b66c53eb2feeb07ae7d367e98` for the specification and `c8b988f7c32491c9ed72eb6b5b21f8328ca935b744a677a5df8aff81cbef3ede` for the plan. The plan records the local verifier revisions and reproduction steps.

[reviewed]: https://github.com/Hexalith/Hexalith.CiCd/blob/0ef140af89c9a5ee13e693cb4ba2dbbeca1038c2/docs/ad-12-native-readme-samples.md
[ad12]: ../_bmad-output/initiative-cicd/architecture-cicd-2026-11-07/architecture-cicd-2026-11-07.md#ad-12--ci-job-shape
[stages]: ../_bmad-output/initiative-cicd/tickets/epic-cicd/pipeline-stages.md
[story]: https://github.com/Hexalith/Hexalith.Docs/blob/04b986a8d66d913f6a56fc7733ddfd9eb0bfed8d/_bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-deliver-full-docs-checker-sample-step-and-release-selector-in-builds.md#release-sequence-and-evidence
[matrix]: https://github.com/Hexalith/Hexalith.Docs/blob/04b986a8d66d913f6a56fc7733ddfd9eb0bfed8d/_bmad-output/initiative-docs/tickets/epic-keep-documentation-accurate-through-ci-and-release/tickets/story-deliver-full-docs-checker-sample-step-and-release-selector-in-builds.md#verification
[release]: https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.23.2
[config]: ../_bmad-output/initiative-cicd/architecture-cicd-2026-11-07/architecture-cicd-2026-11-07.md#ad-1--ci-is-materialized-in-the-modules-commit
[setup]: ../_bmad-output/initiative-cicd/architecture-cicd-2026-11-07/architecture-cicd-2026-11-07.md#ad-3--setup-files-are-the-module-registry-and-the-only-per-module-input
[schema]: https://github.com/Hexalith/Hexalith.Builds/blob/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73/schemas/hexalith.ci.v1.json
[loader]: https://github.com/Hexalith/Hexalith.Builds/blob/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73/Github/lib/ci_config.py
[ad9]: https://github.com/Hexalith/Hexalith.Docs/blob/04b986a8d66d913f6a56fc7733ddfd9eb0bfed8d/_bmad-output/initiative-docs/architecture-docs-2026-11-11/architecture-docs-2026-11-11.md#ad-9--readme-samples-run-as-one-builds-step
[local]: https://github.com/Hexalith/Hexalith.Builds/blob/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73/Github/lib/local_check.py#L169-L192
[hooks]: ../_bmad-output/initiative-cicd/architecture-cicd-2026-11-07/architecture-cicd-2026-11-07.md#ad-14--custom-action-contract
[render]: ../tools/render.py
[ci]: https://github.com/Hexalith/Hexalith.Builds/actions/runs/51530932839
[dispatch]: https://github.com/Hexalith/Hexalith.Builds/actions/runs/51534036661
[workflow]: https://github.com/Hexalith/Hexalith.Builds/blob/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73/.github/workflows/ci.yml#L99-L169
[unit]: https://github.com/Hexalith/Hexalith.Builds/blob/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73/Github/ci-unit-tests/action.yml#L42-L50
[pipeline]: https://github.com/Hexalith/Hexalith.Builds/blob/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73/Github/lib/ci_pipeline.py#L1228-L1264
[executor]: https://github.com/Hexalith/Hexalith.Builds/blob/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73/Github/lib/readme_samples.py
[sample]: https://github.com/Hexalith/Hexalith.Builds/actions/runs/51530932839/job/159256843951
[own]: https://github.com/Hexalith/Hexalith.Builds/actions/runs/51530932839/job/159256843960
[python]: https://github.com/Hexalith/Hexalith.Builds/actions/runs/51530932839/job/159256843500
[catalog]: https://github.com/Hexalith/Hexalith.Builds/actions/runs/51530932839/job/159256843886
[lint]: https://github.com/Hexalith/Hexalith.Builds/actions/runs/51530932839/job/159256843848
[selector]: https://github.com/Hexalith/Hexalith.Builds/blob/7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73/Github/lib/tests/test_release_version.py
[baseline]: ../_bmad-output/initiative-cicd/tickets/epic-cicd/baseline-and-targets.md
[docswf]: https://github.com/Hexalith/Hexalith.Docs/blob/04b986a8d66d913f6a56fc7733ddfd9eb0bfed8d/.github/workflows/documentation.yml
[ledger]: https://github.com/Hexalith/Hexalith.Docs/blob/04b986a8d66d913f6a56fc7733ddfd9eb0bfed8d/_bmad-output/initiative-docs/launch-ledger.md
