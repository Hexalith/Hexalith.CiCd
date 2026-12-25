---
type: "epic"
title: "Deliver and operate managed Hexalith CI/CD"
parent: "initiative-cicd"
status: "in-progress"
covers: ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "R9", "R10", "R11", "R12", "R13", "R14", "R15", "R16"]
refined: true
sources: ["_bmad-output/initiative-cicd/archive-v6/spec-cicd/SPEC.md"]
companions: ["_bmad-output/initiative-cicd/architecture-cicd-2026-11-07/architecture-cicd-2026-11-07.md", "_bmad-output/specs/spec-cicd/enforcement.md", "_bmad-output/specs/spec-cicd/gate-classification.md", "_bmad-output/initiative-cicd/tickets/epic-cicd/adoption-execution.md", "_bmad-output/initiative-cicd/tickets/epic-cicd/baseline-and-targets.md", "_bmad-output/initiative-cicd/tickets/epic-cicd/module-inventory.md", "_bmad-output/initiative-cicd/tickets/epic-cicd/pipeline-stages.md"]
after: []
risk: "high"
---

# Deliver and operate managed Hexalith CI/CD

## Description

**Pain to solve.** Hexalith has 18 interdependent .NET repositories, built by one maintainer working with AI coding agents. Each repository runs its own CI/CD, and agents "fix" red builds by editing workflows, adding gates, or re-pinning Builds. As of 2026-11-07, the main CI workflow fails on 60–100% of runs in 9 of the 15 repositories that have one, and the 90th-percentile run time reaches 65 minutes. Most failures come from CI checking itself, not from the product. Human review can't fix this: there is one human, agents can bypass review, and GitHub Free offers no org-wide enforcement. So this repository (Hexalith.CiCd) becomes the only place CI/CD changes. Hexalith.Builds is the shared runtime, with one CI pipeline and one release pipeline. This repository renders, delivers, enforces, and audits the CI/CD of the other 17 repositories, the modules. Every decision is measured against the same principles: fully automated, fast, simple, pragmatic, and nothing done twice. Three groups are served:
- The maintainer: a red build means the product is broken, and releases are there every morning.
- Module agents: a short pipeline whose failures point at the product.
- Agents in this repository: one view across every module.

The architecture spine (first companion) decides how each capability is built, in AD-1 to AD-21. Where this spec and an AD conflict on how, build to the AD and raise an update.

## Outcome

The 17 managed modules receive the same CI/CD contract with fast feedback, policy recovery and independently verifiable release outcomes.

## Requirements

- R1 (CAP-1, parent R1): **Shared CI pipeline**
  - **intent:** Every module runs CI through one reusable Builds CI workflow, called from a rendered thin caller.
  - **success:**
    - All 17 modules call the same Builds CI workflow through a rendered `ci.yml` and `.github/hexalith-ci.json`.
    - `domain-ci.yml` (v1) and `domain-ci-v2.yml` (v2) are deleted.
    - Each module's `.github/workflows/` holds only rendered files.
    - Builds runs the same workflow from its own `builds-ci.yml` (R15).
- R2 (CAP-2, parent R2): **Fail-fast CI**
  - **intent:** A CI run reports the cheapest, most-likely failure first and stops there.
  - **success:** On a commit with a failing unit-test project, the run fails at that project. No later test project, hook, or integration test runs. Every test inside the failing project still runs. Main CI p90 is ≤ 10 min for a standard module.
- R3 (CAP-3, parent R3): **Local pre-push check**
  - **intent:** Agents run the guard, build, and unit-test stages locally with one command before they push.
  - **success:** A single Builds-provided command, run on a commit, gives the same pass or fail as CI stages 1–3 on that commit.
- R4 (CAP-4, parent R4): **Module setup, rendering, and delivery**
  - **intent:** A setup file per module in this repository turns on shared stages and enables custom actions. This repository renders every owned file from it and delivers them, so one CI/CD change reaches every module in one pass.
  - **success:**
    - Re-rendering from unchanged setup files produces no diff.
    - Enabling a custom action needs only a setup-file change here.
    - Owned files reach a module only through delivery, as one `build(cicd): …` commit, and only when there is a diff. The restore job (R8) is the one exception.
    - A module that fails its own checks is skipped and reported, and the other modules are still delivered. The skipped module's guard, restore and release keep enforcing its last accepted render, so the rejected render never turns it red. Every delivery run re-applies that render, even while this repository's global checks fail. A module with no accepted render yet gets nothing.
    - Validation covers what changed ([enforcement.md](../../../specs/spec-cicd/enforcement.md)). A prose or receipt change completes without reading Builds or any module. A change to one module's setup checks that module and the shared checks it reads. Any other or ambiguous change runs every check. A push whose changes against an accepted commit are only prose and receipts starts no delivery. Scheduled delivery still re-applies every accepted render.
    - A repository is onboarded when the maintainer preconditions are met (AD-21) and it is added here as a submodule with its setup file. It then comes under delivery, the guard, the scheduler, and the duplicate scan.
- R5 (CAP-5, parent R5): **Custom actions at hook points**
  - **intent:** A module's custom actions in `.github/actions/**` run at named hook points inside the shared CI job and reuse its build and environment. Independently prepared hosted jobs and explicit private-service qualifications use the selected Builds contract's generic job model.
  - **success:**
    - The only hook points are `after-unit-tests`, `after-integration-tests`, and `nightly`.
    - An enabled hook runs without repeating checkout, restore, build, or environment setup.
    - A hook that needs browsers or Dapr enables that shared knob. An independently prepared custom job uses its validated setup, runner, matrix and dependencies.
    - An action declared for Windows or macOS runs in its own job on that runner, only after the main job passes.
    - Native Aspire hooks enable the shared trusted Linux toolchain and retain module-owned isolated case execution and provenance. An optional complete-job timeout is bounded to six hours; existing modules keep the 30-minute default.
    - Approved manual qualifications use a designated private Linux runner and approval environment, only on an explicit dispatch selection after green CI at the same source SHA. They receive only explicitly named environment secrets and the exact per-run authority digest; ordinary CI and unattended nightly jobs receive none of these secrets. The private job builds once with environment preparation disabled, preserving its owner-provisioned fixture runtimes.
    - EventStore's MVP qualifies the applicable on-premises Kubernetes/kind and native product lanes. Ordinary CI keeps the offline Azure schema, payload, invariant and security checks without Azure secrets. Live Azure qualification and provisioning of its private runner, approval environment, authority and secret custody are deferred until post-MVP. The explicit owner-authorized manual contract remains intact.
- R6 (CAP-6, parent R6): **One Builds version**
  - **intent:** Every module references one exact Builds release tag, through the callers, `hexalith-ci.json`, and the submodule, moved together by delivery.
  - **success:**
    - No CI run uses two Builds versions.
    - Within one night of a Builds release, all modules reference it, unless it is a new major, is listed in `builds-skip`, or is not an acceptable tag (Constraints). A module skipped by its own checks stays on its previous tag, and the red delivery run reports it.
    - A rollback to an older tag is not undone by the next night's bump.
    - A Builds bump commit never triggers a module release.
- R7 (CAP-7, parent R7): **Token-level block**
  - **intent:** GitHub rejects module-agent token pushes that touch `.github/workflows/**`, and refuses module-agent workflow dispatches.
  - **success:**
    - A push made with a module-agent token that changes a workflow file is refused.
    - A `workflow_dispatch` made with a module-agent token is refused.
- R8 (CAP-8, parent R8): **Guard**
  - **intent:** CI/CD changes made outside this repository fail on PRs and are undone on `main`.
  - **success:**
    - A PR that changes an owned file fails with the diff and the ownership message.
    - A push to `main` that changes an owned file fails with the same message. A restore commit repairs it and starts a new CI run. Restore skips `.github/workflows/**`. While the delivered Builds tag differs from the running one, it also skips the Builds gitlink, its `.gitmodules` section, and `hexalith-ci.json`. It writes `hexalith-ci.json` only once the module's workflows equal the delivered render.
    - No such change persists beyond the next CI run. What restore skips doesn't persist beyond the next delivery, within 1 h, even in a module that delivery skips.
    - A release run on a commit whose owned files differ from the delivered state fails.
- R9 (CAP-9, parent R9): **Module-specific custom actions**
  - **intent:** Custom actions contain no generic building blocks and no code shared with another module. Shared code moves to Builds.
  - **success:**
    - The guard rejects a custom action that uses any deny-listed building block.
    - The daily scan, which runs in its own workflow, fails and names the code when a fragment appears in the custom actions of two or more modules.
    - Zero such fragments remain.
- R10 (CAP-10, parent R10): **Product-only gates**
  - **intent:** Every gate that remains checks the product.
  - **success:**
    - After migration, no job or step checks the CI itself, agent tooling, story evidence, or workflow YAML.
    - No module test asserts workflow YAML.
    - Kept module-specific product checks run as custom actions.
- R11 (CAP-11, parent R11): **Agent rules**
  - **intent:** Module agents are told that CI/CD is owned here, and Claude Code agents are denied edits to owned paths.
  - **success:**
    - Every module's `AGENTS.md`, `CLAUDE.md`, and `.github/copilot-instructions.md` carry the delivered CI/CD-ownership block, which the guard checks.
    - AI.Tools' shared guide links to that block and no longer says releases happen on merge.
    - Every `.claude/settings.json` has the deny entries, checked by the guard, and keeps its own allow list.
    - `bmad-testarch-ci` is absent from all modules.
- R12 (CAP-12, parent R12): **Shared release pipeline**
  - **intent:** Every module releases through one reusable Builds release workflow. It publishes only a commit whose CI passed and whose owned files match the delivered state, builds packages once with the real version, and completes when rerun.
  - **success:**
    - On a red `main`, the release fails with "main is red, nothing released".
    - With no releasable commit, it succeeds with "nothing to release".
    - With `HEXALITH_RELEASE_PUBLISH_ENABLED` set to `false`, it succeeds with "publishing disabled". Any value other than `true` or `false` fails it.
    - Rerunning a failed release finishes it without duplicates, from the build of the run that created its draft. A version is never republished from different content.
    - The tag is created last, and the release never commits to `main`.
    - The four release patterns and the three `recover-partial-release.yml` copies are gone.
- R13 (CAP-13, parent R13): **Nightly release scheduler**
  - **intent:** Each night, this repository starts the release workflow of Builds and of every adopted module whose callers match their delivered state, all at once. It publishes the GitHub releases those runs can't publish themselves, and reports whether they all succeeded.
  - **success:**
    - Each morning, every module with a green `main`, releasable commits, and no blocking finding (R14) has a new release:
      - Its packages and containers are pushed by a run in its own Actions tab.
      - That run also publishes the GitHub release and its tag, unless GitHub refuses its token because the release commit's workflows differ from `main`'s. That is always the case when a release is completed after a bump. This repository's nightly run then publishes it with the App.
    - A failure shows as a failed run in that repository and turns this repository's nightly run red.
    - An adopted module whose live callers differ from its delivered state, whose adoption push failed, or whose immutable releases are off is not released, and turns the nightly run red.
    - `HEXALITH_RELEASE_PUBLISH_ENABLED` set to `false` stops that module from publishing.
    - A `workflow_dispatch` of `nightly.yml` on `main` with `qualify-bump` false runs the same jobs as the 02:17 UTC schedule. Anything that needs a nightly outcome may start one instead of waiting for the night. The maintainer or an interactive CiCd session starts it, never a module agent.
    - Judge each module on its eligibility, its own release run's CodeQL and release-or-nothing result, and its delivery after a bump. For module acceptance, also require a passing scan row for that module's dispatch commit. A failed row is still acceptable when its only errors are discovery coverage gaps that a human decision has reviewed and CiCd records for that module, each by path, diagnostic and a digest of the reported source line. Any other error, any finding involving that module, or a changed line at a recorded gap fails acceptance. Until the daily scan moves, use the nightly attempt's scan artifact. After the move, use the first qualifying daily scan covering that revision (AD-18). Failures in nightly jobs fail the night. The independent scan reports failures in its own workflow.
- R14 (CAP-14, parent R14): **Nightly security analysis**
  - **intent:** CodeQL analyzes each module once per nightly run (R13), inside its release run, and never on a push or PR. High and critical findings block that night's release.
  - **success:**
    - No module runs CodeQL on a push or PR.
    - An open high or critical CodeQL alert from the release analysis blocks that module's release.
    - A package with a high or critical vulnerability (NU1903, NU1904) blocks the release, and so does an audit that can't run (NU1900, NU1905).
    - The guard rejects module files that waive or bypass the release audit ([enforcement.md](../../../specs/spec-cicd/enforcement.md)).
- R15 (CAP-15, parent R15): **Builds tests its pipeline by running it**
  - **intent:** Builds' own CI lints its workflows and runs the reusable CI against Builds itself and its sample module. Builds releases through the same nightly run as the modules.
  - **success:**
    - A Builds change that breaks the sample module's CI fails Builds' CI.
    - No Builds test asserts workflow text.
    - After the first release, which is dispatched by hand, the only unattended Builds release is the nightly one. Any other dispatch comes from an interactive CiCd session.
- R16 (CAP-16, parent R16): **Migration**
  - **intent:** All 17 modules move onto the shared pipelines, simplest first, and the legacy CI/CD in Builds is deleted.
  - **success:**
    - Each module is adopted by one delivery commit. It is done when its CI is green and its own outcome in a nightly run started after its adoption (R13), scheduled or dispatched, passes: CodeQL passes and the release succeeds or reports nothing to release.
    - All 17 modules are managed from here.
    - Builds then holds only the AD-20 end state:
      - `.github/workflows/` holds only `ci.yml`, `release.yml`, `builds-ci.yml`, `builds-release.yml`, and `ci-cd-standards.md`;
      - `Github/` and `Tools/` hold only what those workflows and `check.py` use;
      - the root `package.json` carries no legacy release configuration.

## Story Coverage Matrix

| Requirement | v7 story IDs |
| --- | --- |
| R1 | 4, 5, 271 |
| R2 | 5, 8 |
| R3 | 6 |
| R4 | 1, 4, 41, 42, 43, 7, 281, 282, 301, 303, 283, 284, 285, 318, 321 |
| R5 | 8, 10, 293, 20, 311, 312, 320 |
| R6 | 7, 82, 281, 285, 318, 321, 322, 319 |
| R7 | 1, 101, 303 |
| R8 | 41, 51, 53, 7 |
| R9 | 52, 9, 287, 314 |
| R10 | 11, 13, 14, 15, 17, 18, 19, 20, 311, 21, 312, 22, 24, 23, 315, 320 |
| R11 | 102 |
| R12 | 31, 32, 33, 34, 35, 36, 317, 318, 321 |
| R13 | 34, 81, 82, 11, 291, 293, 20, 292, 313, 314, 317, 321 |
| R14 | 32, 33, 52, 313, 316, 317 |
| R15 | 2, 3, 10, 36, 37, 41, 81, 321 |
| R16 | 1, 11, 291, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 24, 23, 25, 26, 271, 272, 314, 315, 317, 322, 319, 320 |

## Constraints

- Builds holds all shared CI/CD code and is changed only by agents in this repository. Builds is the runtime, not a managed module: it has no setup file and is never rendered, delivered to, bumped, duplicate-scanned, or guarded against a delivered ref. In Builds, the guard runs only against the sample module's fixture perimeter (AD-19).
- Everything a module's CI and release depend on is committed in the module, except the expected state that the guard and the release drift check read from this repository's `delivered/<Repo>`. Builds contains no module names or module-specific conditions (AD-1, AD-2, AD-8).
- Delivery is the only writer of owned files into modules. The guard's restore job is the one exception (AD-6, AD-8).
- In each module, this repository owns (AD-4):
  - `.github/workflows/`, as a whole directory: an unrendered file is drift
  - `.github/hexalith-ci.json` and `.github/dependabot.yml`
  - the Builds submodule pointer and its `.gitmodules` section
  - the deny entries in `.claude/settings.json`
  - the marked CI/CD block in `AGENTS.md`, `CLAUDE.md`, and `.github/copilot-instructions.md`

  The following must be absent from modules: semantic-release and commitlint config (including `.commitlintrc*`) and dependencies, the commitlint `.husky` hook line, every `Directory.Build.rsp`, and `bmad-testarch-ci`. Semantic-release and commitlint exist only in Builds. `.github/actions/**` is module-owned: it is linted and scanned, but never restored.
- GitHub Free has no org rulesets, no required workflows, and no push rulesets that restrict workflow paths on public repos. Enforcement is token scoping, the guard, the release drift check, nightly's pre-dispatch check, and hourly delivery, nothing else ([enforcement.md](../../../specs/spec-cicd/enforcement.md)).
- Agent Apps (AD-7):
  - `claude`, `cursor`, and `semgrep-app` are installed on no managed repository.
  - `chatgpt-codex-connector` is installed only on the modules that use it, never on this repository or Builds. There it keeps Workflows write access that the org can't remove, so it can publish its own module through an edited workflow on `main`.
  - That is accepted. Per-module publish credentials limit it to that module, and the guard, nightly's pre-dispatch check, the release drift check, and hourly delivery repair the files.
- Agents push directly to `main`. Human review, CODEOWNERS, and required-status-check rulesets are not enforcement layers. The design assumes careless agents, not malicious ones.
- `uses:` can't be an expression, so Builds calls custom actions only at fixed, named hook points.
- Shared CI is one job, run in a fixed order: cheapest and most likely to fail first (`pipeline-stages.md`). Separate jobs follow the selected contract (AD-8, AD-12):
  - enabled hosted custom jobs, including validated Linux/matrix lanes, run after main CI; nightly/manual lanes use the separate qualification workflow
  - the restore job, which isolates write permission from custom actions
  - the approved manual private-service qualification job described in R5; it is never automatically dispatched
- Nothing runs twice:
  - CodeQL runs only in the nightly release.
  - CI checks out Builds and only the other submodules that the module's package-mode build or its tests read, as listed in its `submodules` knob (`pipeline-stages.md`).
  - Optional `npmWorkspaces` and `dotnetTools` preparation is default-disabled, strict, contained and performed once before hooks; it never makes hooks rebuild shared outputs (`pipeline-stages.md`, story 18).
  - Commitlint runs inside the guard.
  - The release trusts green CI for the same SHA, skips the tests, and packs once.
  - Tool suites run when their inputs change; the nightly bump runs only the checks that read the Builds pin.
  - Dependency review is dropped. NuGet audit runs only in the release build.
  - Known exceptions: a module with a `nightly` hook compiles twice a night; a separately requested private qualification builds once on its designated runner because no cross-run binary transfer exists.
- A gate exists only if it checks the product: compilation, tests, security and dependency scans, commit format, or package publishing ([gate-classification.md](../../../specs/spec-cicd/gate-classification.md)).
- Evidence in this repository keeps decisions and identities: revisions, tree and blob ids, digests, and run and artifact links. Raw logs, tree dumps, generated patches, packages, test results and earlier attempts stay in Actions or `$TMPDIR`, and executed code lives under `tools/` (`AGENTS.md`). A check outside the delivery verdict rejects new raw, executable or over-256-KiB files under `_bmad-output/`. History is never rewritten.
- Builds is referenced by exact release tag, and its `v*` tags can't be moved or deleted (the AD-21 tag ruleset, applied to Builds by AD-19). The callers, `hexalith-ci.json`, and the submodule move together. Adopting a new major or rolling back is a commit in this repository, at any time (AD-10).
  - Modules take only an acceptable tag: its GitHub release is published, immutable, and authored by `github-actions[bot]`, and its commit is an ancestor of Builds' `main`. This repository's global checks reject any other.
  - Immutable releases are turned on in Builds before its first rewritten release, and in each module right after its adoption (AD-19, AD-21).
  - Scheduled and dispatched Nightly runs (R13) share [one successful automatic bump per UTC night](../../../../docs/nightly.md#builds-bumps-and-rollback). The bump takes the newest acceptable tag within the current major, skipping the tags in `builds-skip`.
- Builds releases on every commit type except `docs`, `test`, and `style`, with no prerelease channel, so a central package change in `Props/Directory.Packages.props` always reaches the modules through the next bump.
- Release publication consumes the authenticated original artifact without checkout, source execution or rebuilding: uncompressed OCI `containers/*.tar` preserve their complete platform index and child/config/layer bytes. Official Skopeo 1.22.3 uses `copy --all --preserve-digests`, pinned by image digest and reported source commit in Builds `Tools/spikes/publish-tools.json`; a conflicting version root fails before any publication write and the complete remote graph is verified afterward (AD-11, AD-17; story 3-1).
- SHA-pinned NuGet/login v1.2.0 runs inside the remote `publish` composite in the caller-owned `hexalith-release` job. Nested login and same-context caller login both passed; no caller-key fallback input is added. Signed build provenance and `attestations: write` are excluded: a later publisher's default attestation identifies its own source/run, not the original package/image build. OCI labels are not signed attestations (AD-17; story 3-1).
- Each module releases independently. Dependency bumps are non-releasable `build(deps)` commits that ship with the module's next releasable change. A `fix(deps)` commit forces a release. There is no release cascade.
- A release starts only from `workflow_dispatch` on `main`, never on a push. The scheduler dispatches it nightly, and module agents can't. Every release step is safe to rerun. `HEXALITH_RELEASE_PUBLISH_ENABLED` stays as a per-repository kill switch, and its value must be exactly `true` or `false`.
- Every Builds file that a managed module uses today, directly or through a Builds workflow, stays unchanged until all 17 modules are adopted. Callers outside them are not waited for. New pipeline code goes in new files, and a Builds-only workflow is deleted in the change that ships its replacement (AD-20). Tests aren't frozen: a change that renames or deletes a Builds-only workflow deletes every test that asserts its text, even inside a frozen directory.
- Claude Code deny rules go in each module's `.claude/settings.json`, never in machine-wide managed settings: a deny there would also block agents here from editing Builds.
- Credentials (AD-7):
  - One organization GitHub App is installed on all current and future Hexalith repositories. It delivers managed CI/CD files, dispatches release workflows, and publishes their GitHub releases. R4 and R16 govern which repositories enter managed CI/CD.
    - Its private key exists only in this repository's `cicd-app` environment, restricted to `main`. The reviewed consumers are seven workflows and ten jobs: delivery, four nightly App jobs, and five closed manual migration jobs. The [App inventory](../../../../docs/cicd-app-inventory.md) records every token, profile, target, owner disposition and retirement condition; `tools/check_app_inventory.py` enforces the reviewed source boundary during global validation.
    - Those jobs must run only isolated standard-library Python, git, and SHA-pinned actions. The inventory retains the visibility diagnostic's inline non-isolated Python discrepancy and the optional proposal token's ungranted Pull requests scope. The 2026-11-22 implementation readback verifies the active installation's `all` mode, effective grants and main-only environment. The earlier selected-list HTTP 403 and story 11's `Hexalith.Docs` exception describe the historical selected-mode policy.
    - Each job mints its own short-lived tokens with explicit owner, repository set and permission inputs and uses none more than 50 minutes after minting.
  - Org owners and agents in this repository can reach the App key through a push to `main`. This is accepted under the careless-agent model. The key never enters a module.
  - Each repository's publish job runs in its own `hexalith-release` environment, from `main` only. The environment holds that module's own registry push identity. After adoption, the module's only nuget.org Trusted Publishing policy names that environment and is scoped to the module's package IDs.
  - Nothing unattended uses a personal token.
  - Module agents use a token that has no Workflows, Administration, Actions, Variables, or Secrets write access.
  - Agents in this repository use a second token, scoped to Builds and this repository, in interactive sessions only.
  - Agent sessions never run with the maintainer's personal `gh` login, which has the `workflow` scope. The one exception is a read-only GET the user explicitly authorizes in an interactive session, run with that profile for the single command (AD-7).
- Actions limits:
  - Reusable workflows nest at most 10 levels deep, with at most 50 called workflows per run.
  - From 2026-12-02, `pull_request_target` is blocked by default on public repos.
  - Artifacts and logs are kept at most 90 days on public repos, and GitHub removes runs past retention. A draft release can be completed only while its build artifact exists.

## Boundaries

- The other public Hexalith repositories (about 43); only the 18 in `references/` are managed. The final legacy deletion doesn't wait for them, and breaks the 14 that still run `Github/package-release@main` (`module-inventory.md`).
- Upgrading the GitHub plan to get org-wide rulesets or required workflows.
- Changes to product test suites, beyond how CI runs them.
- Unifying .NET SDK versions: each module's `global.json` stays module-owned, and CI/CD never rewrites it.
- Deployment to runtime environments.
- Defending against malicious agents.
- Enforcement through human review, CODEOWNERS, or required-status-check rulesets.
- Reordering stages automatically from run history; a pre-push hook.
- A same-night release cascade in dependency order.
- Repacking CI-built packages for the release.
- Central failure detail: the nightly run reports only pass or fail with run links, and the details stay in each module's own run.

## Done when

- Each morning, every module with releasable changes and no blocking finding has a new release, started by the scheduler with nobody touching it. A red CI run in any module means the product is broken. Any CI/CD edit made outside this repository has already been undone. An edit that restore can't reach, such as a workflow file or the Builds pin while a bump is being delivered, is undone within an hour, even in a module that delivery skips.
- The numeric targets, such as main CI success ≥ 95% in every repository and p90 ≤ 10 min, are in `baseline-and-targets.md`, measured the same way as the 2026-11-07 baseline.

## Notes

### Platform publication after local qualification

- Decision: 2026-12-25 — Accept [1.322 cancellation qualification](tickets/story-qualify-the-platform-cancellation-repair-locally-result.md) as **done for local proof only**. The [December 25 evidence](../../../specs/spec-cicd/evidence/26/platform-publication-2026-12-25.md#qualified-preparation-branch) distinguishes the original candidate from the separately authorized preparation push. Use the repeated checks on `fddcc60e` over `e942adf4`. Retire the local Runtime and selector hold. Preserve both result histories and the [started Platform plan](tickets/story-qualify-platform-source-with-the-released-tenants-packages-plan.md).
- Decision: 2026-12-25 — Resume [1.319 Platform source](tickets/story-qualify-platform-source-with-the-released-tenants-packages.md) **in progress** after 1.321 and 1.322. First establish a releasable range with the maintainer. The [test-only branch](../../../specs/spec-cicd/evidence/26/platform-publication-2026-12-25.md#publication-boundary) alone yields no release. Keep the existing authority boundaries. No new PR, merge, pin change, dispatch or release is authorized by this decision.
- Decision: 2026-12-25 — Retain [1.321 catalog verification](tickets/story-verify-the-delivered-builds-catalog-for-tenants-8-2-4.md) as completed history. [Managed v6.24.0 delivery](../../../specs/spec-cicd/evidence/26/platform-publication-2026-12-25.md#managed-delivery-and-native-ci) reached Parties. Platform still pins v6.23.4. Reconcile both against Tenants 8.2.6 under the six checks below. These inputs supersede the December 24 targets for ongoing work. No rollback or replay.
- Decision: 2026-12-25 — [1.320 Parties native CI](tickets/story-restore-parties-native-ci-with-the-qualified-platform-source.md) still requires both delivery and the approved 1.319 publication. Parties signed off v2.31.0, the parent. The earlier attached profile failed at startup. Resolve the post-delivery tool mismatch before native testing. Neither run qualifies the replacement. Keep [1.21 migration acceptance](#migration-and-release-decisions) separate under the December 14 procedure.

#### Confirmed Builds pins for Platform publication

- Decision: 2026-12-25 — The maintainer confirmed that [1.319 Platform source](tickets/story-qualify-platform-source-with-the-released-tenants-packages.md) may retain pre-adoption Platform’s Builds v6.23.4 alongside the managed v6.24.0 delivery to Parties for the [recorded Tenants 8.2.6 inputs](../../../specs/spec-cicd/evidence/26/platform-publication-2026-12-25.md#platform-and-parties-inputs). This settles the pin choice only. Prove compatibility on the actual candidate and recheck any changed inputs. No pin change, release override or advance Parties sign-off is authorized.

#### Resuming Platform source qualification

1. **Check the release path first.** Fetch fresh Platform main, the preparation branch and the last published tag with recursion disabled. Compare the three test changes, parent, tree and dependencies to the [verified branch](../../../specs/spec-cicd/evidence/26/platform-publication-2026-12-25.md#qualified-preparation-branch). Review the actual proposed main range under Platform’s locked analyzer. Coordinate inclusion with a change that qualifies for release under the existing rules. Keep the test classification truthful. Never force a tag or change release policy. Use a standalone clone under `run-with-temp` outside other Git trees, a private NuGet cache and direct dependencies only. Keep preparation out of bulk merges. If main moved, check for equivalent fixes and reapply only missing product changes on fresh main.
2. **Confirm authority and delivery.** Recheck committed adoption, setup, delivered refs and the [two Builds selections](../../../specs/spec-cicd/evidence/26/platform-publication-2026-12-25.md#platform-and-parties-inputs). Apply the [confirmed pin decision](#confirmed-builds-pins-for-platform-publication) while those inputs match. The [Platform preparation approval](tickets/story-migrate-platform-plan.md#intent) preserves owned bytes, modes and gitlink. The [spent exception](tickets/story-qualify-platform-source-with-the-released-tenants-packages-plan.md#one-time-platform-authorization-and-candidate) grants no successor pin. If alignment requires moving Platform’s pin, stop for an explicitly authorized path and verify it before preparation. After adoption use central delivery and the standalone Builds checker.
3. **Verify the committed locks.** Follow [Platform release adoption](https://github.com/Hexalith/Hexalith.Platform/blob/fddcc60e15cbbf125b4b9ee720c74bfbf54a995b/eng/tuple-source-preparation.md#adopting-a-builds-release). Match the gitlink, tuple, CLI manifest, supported range floor, generated tool lock and executable version plus commit to one immutable release. Reproduce the 24-package owner lock from committed pins including the recorded Parties project closure. For an authorized update, commit pins first and the regenerated owner lock next. Verify signatures, NuGet SHA-512 and loaded DLLs against signed members. Reconcile the actual owner closure with the delivered Parties catalog and document differences. Refuse unexplained drift.
4. **Verify source and intake separately.** Check all direct dependencies. For EventStore, Parties, Tenants and Memories compare each mode 160000 gitlink with its checkout, source revision and committed declaration digest. Regenerate the [source binding](https://github.com/Hexalith/Hexalith.Platform/blob/fddcc60e15cbbf125b4b9ee720c74bfbf54a995b/eng/tuple-source-preparation.md#preparing-candidate-tuple-sources) on the staged tree and again on the commit. Verify all eight package snapshots and provenance independently against released tags, commits and declarations. Check the [append-only intake](https://github.com/Hexalith/Hexalith.Platform/blob/fddcc60e15cbbf125b4b9ee720c74bfbf54a995b/docs/contracts/module-intake-v1.md#release-entries) against the fresh base. Match the Tenants 8.2.6 producer, five signed packages, distinct domain and API indexes, classification and run evidence. Keep historical entries and verify the other owners including Folders server, workers and UI. Append only authenticated missing entries. Refuse mixed versions and unverified admission claims.
5. **Bind local evidence to the candidate.** Apply [all exact-input checks](../../../../docs/pre-adoption-publication.md#select-the-applicable-procedure) before any further push. Recheck changed delivery inputs and repeat full qualification on a changed candidate. Retain the workload proof purpose, cancellation and late-fault assertions, worker occupancy through completion, deadlines and limits. Match the [complete qualification](../../../specs/spec-cicd/evidence/26/platform-publication-2026-12-25.md#qualified-preparation-branch) including Protection, all eight Works files (`WorksRegistryWriter.targets` and `WorksRegistryUiGateway.cs` included), unexpected-file refusal and all 39 groups with the real .NET 11 collector and zero skips. Verify exits, counts, XML and binaries. Keep package-mode Release, graph, SDK, Catalog Builder, owner reader, product and source-release checks, released audit, action checks, full-range commit lint and owned-content comparison. No partial retries or new skips.
6. **Require one hosted source.** Verify successful main push runs for source resolution, host evidence, current, base, extensions, aggregate verdict and Catalog Builder consumer binding. Check the latest attempt of each latest qualifying run. Reject a newer failure even if an earlier attempt passed. Match both run IDs and attempts to a published source receipt, new release and peeled tag for that same repaired main SHA. Record the tree, pins, locks, intake, binding and artifact digests. Reject PR-only, skipped, stale, failed and no-release outcomes. Require fresh Parties approval of the replacement tag and SHA before handoff.

### Tenants 8.2.4 and Platform qualification

The following December 24 decisions record the earlier sequencing and evidence. The [December 25 decisions](#platform-publication-after-local-qualification) govern resumption.

- Decision: 2026-12-24 — Accept [1.321 catalog verification](tickets/story-verify-the-delivered-builds-catalog-for-tenants-8-2-4.md) as **done for delivery only**. The [December 24 record](../../../specs/spec-cicd/evidence/23/tenants-v8-2-4-release-evidence.md) supplies both consumers with the same verified inputs. This resolves the release and delivery holds for the current ticket. The [8.2.3 plan](tickets/story-deliver-the-builds-catalog-for-tenants-8-2-3-plan.md) retains the superseded candidate and its original findings. Only its board status changes.
- Decision: 2026-12-24 — Run [1.322 local Platform qualification](tickets/story-qualify-the-platform-cancellation-repair-locally.md) next. Keep Runtime and the selectors together because both must pass on one clean candidate. Reuse the [isolated cancellation repair](tickets/story-qualify-platform-source-with-the-released-tenants-packages-plan.md#cancellation-and-isolated-repair). Its Authority results cannot clear the [remaining failures](tickets/story-qualify-platform-source-with-the-released-tenants-packages-plan.md#complete-runs-on-separate-revisions). No parallel change to the same candidate.
- Decision: 2026-12-24 — [1.319 Platform source](tickets/story-qualify-platform-source-with-the-released-tenants-packages.md) has its delivery input and remains blocked pending complete local proof. Require the [six resumption checks](#resuming-platform-source-qualification), a new hosted main publication for the repaired source and fresh Parties approval. [1.320 Parties native CI](tickets/story-restore-parties-native-ci-with-the-qualified-platform-source.md) still depends directly on both 1.321 and 1.319. Its [later startup timeout](tickets/story-restore-parties-native-ci-with-the-qualified-platform-source.md#notes) earns no native credit. Keep the December 14 migration decision separate.

#### Accepted delivery evidence

| Requirement | December 24 finding |
| --- | --- |
| R12 · [Tenants recovery](../../../specs/spec-cicd/evidence/23/tenants-v8-2-4-release-evidence.md#tenants-release) | Recovery 50764873769 published the original 50690102458 artifact without rebuilding. Five signed archives and distinct domain and API indexes match Tenants 8.2.4 at `81250a56cc42bff4aaf984c221b8af7479cf7085`. |
| R6, R15 · [Catalog and CLIs](../../../specs/spec-cicd/evidence/23/tenants-v8-2-4-release-evidence.md#builds-selection-and-publication) | Builds v6.23.2 at `7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73` passed CI 51530932839 including the sample guard. Both signed CLIs match. All 338 package-mode selections agree with the audit, with 16 explained changes including five Tenants defaults. The 8.2.3 merge added only a historical declaration. |
| R13 · [Publication and bump](../../../specs/spec-cicd/evidence/23/tenants-v8-2-4-release-evidence.md#delivery-and-propagation) | Direct run 51534036661 published Builds. Scheduled Nightly 51549536096 selected run 51549989116, which reported nothing to release at that SHA. The bump passed despite the red overall Nightly. |
| R4, R6 · [Delivery](../../../specs/spec-cicd/evidence/23/tenants-v8-2-4-release-evidence.md#delivery-and-propagation) | Render parity, five pin suites (209 tests), validation and report 17756861650 confirm CiCd `144ef51db595c486f67c23ff43e9909d613f44cd` pushed Parties `4a35fe5b264928b27e9efd5f64ddaaced4559996`. Report 17784373527 advanced the accepted ref to `3a4969bb23a543d8062ac2d2d5d658eb48080965` without another push. Parties `fbc5c0c231b844b1336c9ce89f08afccdd01fa59` retains both callers, config, Dependabot, modes and the released Builds gitlink. |

The later local tracking ref for `delivered/Hexalith.Parties` at `f51cf77974edeb7d301eb0dd12d6285c25b2dcda` has the same rendered Parties tree `f1ef0de921c9f284d5e39c3d7c181b016eca9044` and pin. Recheck live refs before use. The newer umbrella Builds checkout does not select the runtime.

#### Earlier December 24 decisions

The qualification results above supersede the earlier ordering, statuses and instruction to resume on v2.29.0. All verification requirements remain in force.

- Decision: 2026-12-24 — [1.321 catalog verification](tickets/story-verify-the-delivered-builds-catalog-for-tenants-8-2-4.md) now uses the [verified Tenants 8.2.4 release and Builds v6.23.2 delivery](../../../specs/spec-cicd/evidence/23/tenants-v8-2-4-release-evidence.md). Both declarations survived the merge. Only 8.2.4 is selected. Retire the 8.2.3 push, single-family rollout and release steps. Preserve the started plans and 1.318 history. No downgrade, release replay, manual pin, backfill, bulk sync or additional bump. Reassess newer inputs before use.
- Decision: 2026-12-24 — Keep the existing order and statuses. The catalog evidence is available for review. Resume [1.319 Platform source](tickets/story-qualify-platform-source-with-the-released-tenants-packages.md) with the Secrets Authority cancellation cases in isolation on the verified v2.29.0 source. Both published Platform versions already pin Builds v6.23.2. Use the version Parties actually approved. The [v2.29.1 publication](../../../specs/spec-cicd/evidence/23/tenants-v8-2-4-release-evidence.md#platform-and-parties) has different source bindings. Neither publication alone proves those regressions or grants permission to change a pin.
- Decision: 2026-12-24 — [1.320 Parties native CI](tickets/story-restore-parties-native-ci-with-the-qualified-platform-source.md) still requires both handoffs. Check the existing product repair on the exact hosted tree before proposing more changes. Delivery passed while the first post-bump CI and overall Nightly failed. Keep 1.21 migration acceptance separate under the December 14 procedure.

### Earlier decisions

#### December 20 rollout superseded on December 24

- Decision: 2026-12-20 — Apply the [existing UTC night guard](../../../../docs/nightly.md#builds-bumps-and-rollback) to this rollout. The December 20 bump already advanced the pin once. A second dispatch cannot force another automatic bump that night.
- Decision: 2026-12-20 — Start the remaining work with [1.321 Builds catalog delivery](tickets/story-deliver-the-builds-catalog-for-tenants-8-2-3-plan.md). The [verified 8.2.3 release](../../../specs/spec-cicd/evidence/23/tenants-v8-2-3-release-evidence.md) supplies both images and five packages independently of the earlier reviews. Preserve [1.318 delivery history](tickets/story-deliver-the-builds-catalog-for-tenants-plan.md) for 8.2.1. No older release, backfill, rollback or wholesale dependency sync supplies the new handoff.
- Decision: 2026-12-20 — Keep [1.319 Platform source](tickets/story-qualify-platform-source-with-the-released-tenants-packages.md) in progress and pause implementation until 1.321 supplies accepted delivery and the maintainer confirms the owned pin path. The following checks govern resumption in place of the obsolete 8.2.1 target. Preserve the [started plan](tickets/story-qualify-platform-source-with-the-released-tenants-packages-plan.md) and its original inputs. [1.320 Parties native CI](tickets/story-restore-parties-native-ci-with-the-qualified-platform-source.md) consumes both results directly. The December 14 migration acceptance procedure below still applies.

#### Migration and release decisions

- Decision: 2026-12-19 — Keep 1.21 (Migrate Parties) in progress. Hold final acceptance. The [December 18 analysis](../../../specs/spec-cicd/evidence/21/parties-codeql-triage.md#december-18-release-analysis-after-the-prefix-correction) passed both Parties security checks on a revision with red CI. [Later CI](https://github.com/Hexalith/Hexalith.Parties/actions/runs/50387439534) failed before native qualification. Retain the completed Parties adoption cleanup and native reuse prerequisite. Keep 1.313 (Parties CodeQL) and 1.314 (independent discovery) in review for the December 14 same-commit checks below.
- Decision: 2026-12-19 — Start with [1.315 Tenants CI and duplicate grant](tickets/story-qualify-tenants-main-ci-for-release.md). [1.316 Tenants security findings](tickets/story-resolve-tenants-release-codeql-blockers.md) can proceed independently. Recheck CI on their combined candidate before [1.317 Tenants release](tickets/story-release-tenants-with-the-corrected-stream-proof.md). Require a successful central rehearsal with Tenants publication disabled before the maintainer authorizes a separate release under the existing migration checklist. A migration verdict alone cannot supply the corrected packages and images.
- Decision: 2026-12-19 — [1.318 Builds delivery](tickets/story-deliver-the-builds-catalog-for-tenants.md) feeds [1.319 Platform source qualification](tickets/story-qualify-platform-source-with-the-released-tenants-packages.md), then [1.320 Parties native CI](tickets/story-restore-parties-native-ci-with-the-qualified-platform-source.md). Each handoff requires the actual released or hosted inputs. No same-night cascade or dependency on closing the entire Tenants or Platform migration. These stories own the [remaining cross-module work](tickets/story-resolve-parties-release-codeql-alerts-plan.md#remaining-release-gates) previously tracked in the Parties CodeQL plan. Preserve all existing plans and the final Nightly and scan procedure below.
- Decision: 2026-12-19 — Accept the known external `Hexalith.EventStore.ServiceDefaults` `7.2.0` cold-start `AllowsRequestDiagnostic` logging race for this Tenants release cohort (zero `Hexalith.Tenants` production defect), and track the `ReadDiagnosticsPrivacyScope` + `ConditionalWeakTable<HttpContext, object>` fix separately in `Hexalith.EventStore` (linked from [EventStore #455](https://github.com/Hexalith/Hexalith.EventStore/issues/455) or a dedicated EventStore issue) without blocking 1.317–1.320.
- Decision: 2026-12-19 — Keep [1.315 Tenants CI qualification](tickets/story-qualify-tenants-main-ci-for-release.md) in review until green hosted push CI completes on current Tenants `main` (`a64062730c1a521cd36c6fbcc87bdf56284855e5`, delivered from CiCd `3d6b34372186124ef1e0e25d86c622ec2e2c80c8`, CI [run 50484106967](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50484106967) in progress, or successor) before running [1.317 Tenants release](tickets/story-release-tenants-with-the-corrected-stream-proof.md). Mark [1.316 Tenants CodeQL blockers](tickets/story-resolve-tenants-release-codeql-blockers.md) done.

- Decision (2026-12-14) — AD-21 cleanup for Story 1.21 (Migrate Parties) is complete at evidence commit `023d64ab00eafad7b84bc03022f9b4f986cd0e9a`. Keep the migration in progress. Start story 1.313 first because both release security gates blocked publication. Story 1.314 can begin diagnosis independently. Both follow-ups are required for migration closure. [1.313 Resolve Parties release CodeQL alerts](tickets/story-resolve-parties-release-codeql-alerts.md), [1.314 Restore Parties duplicate-scan discovery](tickets/story-restore-parties-duplicate-scan-discovery.md), [hosted evidence](../../../specs/spec-cicd/evidence/21/hosted-attempt-2026-12-14.md)
- Decision (2026-12-14) — After verifying the follow-up fixes, confirm green hosted CI on Parties `main`, accepted delivery and idle Nightly and Delivery queues. The maintainer or an authorized interactive CiCd session starts a **fresh** `nightly.yml` on CiCd `main` with `qualify-bump=false`. Start independent `scan.yml` on CiCd `main` after that attempt begins while Parties `main` matches the dispatch SHA. The first qualifying scan row for that exact SHA decides scan acceptance. Run `python3 tools/nightly_acceptance.py --run <id> --module Hexalith.Parties --receipt <path>`. Record the Nightly and release run attempts, accepted delivery, dispatched SHA, and deciding scan run, attempt, artifact name, ID and SHA-256. Close Story 1.21 only after both CAP-13 and CAP-16 pass for Parties, including both release CodeQL gates and a successful release or validated nothing-to-release outcome. [Nightly acceptance reader](../../../../docs/nightly.md#testing-on-demand), [duplicate scan runbook](../../../../docs/duplicate-scan.md)

- Decision (2026-12-06): Gated `1.271` (Delete legacy Builds CI/CD) behind all 17 module migrations (`11`, `12`, `13`, `14`, `15`, `16`, `17`, `18`, `19`, `20`, `21`, `22`, `24`, `23`, `25`, `26`) per AD-20 and R16, and gated `1.272` (Rewrite the standard and re-measure) behind those same 17 module migrations plus `271` per `module-inventory.md` (`ci-cd-standards.md` is rewritten once legacy files are deleted).

### Assumptions

- The rules of the current `ci-cd-standards.md` that this spec doesn't override carry over: SDK from `global.json`, explicit secrets (never `secrets: inherit`), and tests per project. The standard is rewritten to match this spec, with exact tags, nightly dispatch, and one CI and one release pattern.
- For the p90 target, a "standard module" is one whose CI runs only shared stages and fixed-point hooks, with no job on another runner.
- Success rates are re-measured with the baseline method (`baseline-and-targets.md`).

## References

- parent — [initiative-cicd.md](../../initiative-cicd.md)
- source — [SPEC.md](../../archive-v6/spec-cicd/SPEC.md)
- companion — [architecture-cicd-2026-11-07.md](../../architecture-cicd-2026-11-07/architecture-cicd-2026-11-07.md)
- companion — [enforcement.md](../../../specs/spec-cicd/enforcement.md)
- companion — [gate-classification.md](../../../specs/spec-cicd/gate-classification.md)
- companion — [adoption-execution.md](adoption-execution.md)
- companion — [baseline-and-targets.md](baseline-and-targets.md)
- companion — [module-inventory.md](module-inventory.md)
- companion — [pipeline-stages.md](pipeline-stages.md)
