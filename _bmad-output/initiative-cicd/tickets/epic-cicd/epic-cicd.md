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
| R6 | 7, 82, 281, 285, 318, 321, 322, 319, 323 |
| R7 | 1, 101, 303 |
| R8 | 41, 51, 53, 7 |
| R9 | 52, 9, 287, 314 |
| R10 | 11, 13, 14, 15, 17, 323, 18, 19, 20, 311, 21, 312, 22, 24, 23, 315, 320 |
| R11 | 102 |
| R12 | 31, 32, 33, 34, 35, 36, 317, 318, 321 |
| R13 | 34, 81, 82, 11, 291, 293, 20, 292, 313, 314, 317, 321 |
| R14 | 32, 33, 52, 313, 316, 317 |
| R15 | 2, 3, 10, 36, 37, 41, 81, 321 |
| R16 | 1, 11, 291, 12, 13, 14, 15, 16, 17, 323, 18, 19, 20, 21, 22, 24, 23, 25, 26, 271, 272, 314, 315, 317, 322, 319, 320 |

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

### Projects native preparation

- Decision: 2027-01-01 — The maintainer approved [Step 2 of 1.323 Platform preparation](tickets/story-fix-platform-native-preparation-for-projects.md#step-2-approval-proposal) at `4f76c85e` for the four existing direct revisions on Platform `f82b0a1c`. Limit work to local binding regeneration, isolated verification and a receipt, then stop for review. Keep 1.323 and 1.18 Projects migration blocked. Reassess the new CiCd v6.27.2 pin separately in Step 3. No approval for Steps 3–5.

- Decision: 2027-01-01 — Record [Step 1 Custody review](tickets/story-fix-platform-native-preparation-for-projects-result.md#code-review) complete on local tree `2ec90abd`. [Fresh main](../../../specs/spec-cicd/evidence/323/2027-01-01-platform-sources.md) advanced all four sources and superseded the v6.25.1 proposal. Keep 1.323 Platform preparation and 1.18 Projects migration blocked. Await the [Step 2 source decision](tickets/story-fix-platform-native-preparation-for-projects.md#step-2-approval-proposal) only. Steps 3–5 remain separately gated. Preserve both migration plans, independent Platform adoption and the downstream order.

- Decision: 2026-12-31 — Maintainer approved [step 1 of 1.323 Platform preparation](tickets/story-fix-platform-native-preparation-for-projects.md#approval-checklist-and-execution-order) only. Local Custody fixture repair and regressions may proceed independently. Steps 2–5 await separate decisions. Keep Platform preparation and 1.18 Projects migration blocked.
- Decision: 2026-12-31 — The [15:15 UTC diagnostic](../../../specs/spec-cicd/evidence/323/Story-1.323-diagnostic-2026-12-31.md) confirms the Custody fixture race on both saves and supersedes the earlier Projects inputs. Keep [1.323 Platform preparation](tickets/story-fix-platform-native-preparation-for-projects.md#approval-checklist-and-execution-order) and [1.18 Projects migration](tickets/story-migrate-projects-plan.md#local-release-requalification-2026-12-27) blocked. Seek fixture-only approval first, independently of the four source selections, scoped central Builds v6.25.1 proposal and runner arrangements. Require one fully qualified candidate including nine live passes before separate publication and handoff decisions. Projects at `adb56b47` needs review of all 14 changed gitlinks before consumer work. Preserve the order **Platform preparation → Projects migration → legacy removal (1.271) → final measurement (1.272)** and all other migration prerequisites. No execution authority granted.
- Decision: 2026-12-31 — Keep [1.323 Platform preparation](tickets/story-fix-platform-native-preparation-for-projects.md#replan-for-2026-12-31) ahead of [1.18 Projects migration](tickets/story-migrate-projects-plan.md#local-release-requalification-2026-12-27). [Readback](../../../specs/spec-cicd/evidence/323/2026-12-31-platform-projects.md) confirms the repair merged but remains unreleased. Reconcile owner and Builds identities, resolve Custody and verify nine live tests before the approved release handoff. Preserve both migration plans and the existing dependency order. No new authority granted.
- Decision: 2026-12-27 — Take [1.323 Platform native preparation](tickets/story-fix-platform-native-preparation-for-projects.md) before [1.18 Migrate Projects](tickets/story-migrate-projects-plan.md#local-release-requalification-2026-12-27). This supersedes the earlier direction to resume Projects first. The [December 27 run](../../../specs/spec-cicd/evidence/18/2026-12-27-projects.md#native-boundary) stopped before sealing because the Platform companion required a Conversations authority supplied at authenticated launch. No native case ran.
- Decision: 2026-12-27 — Keep Projects blocked until a compatible Platform source release and fresh Projects owner approval are recorded. The repair can proceed independently of [1.26 Platform adoption](tickets/story-migrate-platform-plan.md#intent). Coordinate changes to the same Platform revision. Preserve both started plans and all existing approval limits. The [Projects requalification](tickets/story-fix-platform-native-preparation-for-projects.md#projects-requalification) remains part of 1.18. Legacy deletion and remeasurement still wait for migration acceptance.

### Parties final acceptance

**2026-12-27 — Sofia accepted Parties v4.2.1.** The [qualification at `fb7e972d`](../../../specs/spec-cicd/evidence/21/parties-eventstore-8-2026-12-27.md) satisfies the [December 14 procedure](#migration-and-release-decisions). [Push CI 52128851849 · 1](https://github.com/Hexalith/Hexalith.Parties/actions/runs/52128851849/attempts/1), release and scan all cover Parties `6ab8ae75d79afec3f6d4c4c3f2d8c84813748c79`. The Nightly and Delivery queues were idle and all 17 perimeter checks against delivery `9d974a1dea48a1562272035678204c3775a1e857` matched. The authorized [Nightly 52134901635 · 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52134901635/attempts/1) started after green CI on CiCd `8f1c46e4ffe3f7ebdaeb866abf5fd5bd80d85220` with `qualify-bump=false`. The earlier scheduled attempt started too soon.

- Decision: 2026-12-27 — Close [1.313 release CodeQL](tickets/story-resolve-parties-release-codeql-alerts.md) as **done** (R13, R14). All [five alerts](../../../specs/spec-cicd/evidence/21/parties-codeql-triage.md) were fixed in source. No one proposed or dismissed a false positive. The [Redis, HTTPS and both SemVer checks](../../../specs/spec-cicd/evidence/21/parties-requalification-2026-12-27.md#story-1313-verification-and-acceptance-evidence) cover unchanged inputs at dispatch. [Release 52135222223 · 1](https://github.com/Hexalith/Hexalith.Parties/actions/runs/52135222223/attempts/1) uploaded and processed Python and C# analyses with zero results, errors or open blockers.
- Decision: 2026-12-27 — Close [1.314 duplicate-scan discovery](tickets/story-restore-parties-duplicate-scan-discovery.md) as **done** (R9, R13, R16). The [diagnosis](../../../specs/spec-cicd/evidence/21/parties-scan-diagnosis.md) accounts for all 88 errors. Preflight and the first qualifying [independent scan 52135348350 · 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52135348350/artifacts/17986938539) on the same controller agreed. All 37 original paths plus three helpers remained in scope at 10 lines and 50 tokens. Six observations, zero gaps, discovery errors, matches involving Parties or run errors. The [scan record](../../../specs/spec-cicd/evidence/21/parties-eventstore-8-2026-12-27.md#fresh-nightly-and-independent-scan) binds both digests to `hexalith-nightly-scan-1` artifact `17986938539`.
- Decision: 2026-12-27 — Close [1.21 Migrate Parties](tickets/story-migrate-parties-plan.md) as **done** (R10, R16). Retain the [product gate dispositions](../../../specs/spec-cicd/evidence/21/preparation-dispositions.md), [App adoption and maintainer cleanup at `023d64ab`](../../../specs/spec-cicd/evidence/21/hosted-attempt-2026-12-14.md) and accepted native CI handoff. [Requalification on Builds v6.25.0](../../../specs/spec-cicd/evidence/21/parties-eventstore-8-2026-12-27.md#approved-intake-and-hosted-ci) confirms the maintainer's Platform v2.33.0 approval at `504e7ebf`, one build for all three native profiles, 50/50 native tests, empty cleanup and 86/86 browser checks. [Immutable v4.2.1](../../../specs/spec-cicd/evidence/21/parties-eventstore-8-2026-12-27.md#published-parties-v421) matches the dispatch source across 11 signed packages and three dual-architecture images with one publisher timestamp. The bump returned `no-change`, so no further delivery or CI was due. The [CAP-13 and CAP-16 receipt](../../../specs/spec-cicd/evidence/21/parties-nightly-52134901635.json) passed with no failure reasons. Verified SHA-256 `efdc95e2f5214427352c26a122337c4d30689112fa21f4d325cabdb23841a69d`.

#### Separate failures and remaining work

- [Nightly report 17990858113](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52134901635/artifacts/17990858113) remains red. Conversations, EventStore, Folders, McpCli, Tenants and Works each require separate release investigation. Keep Tenants' [ordinary integration failure](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/52127889892/job/161187609400) with [1.23 Migrate Tenants](tickets/story-migrate-tenants-plan.md). Parties used untagged Tenants executable source `bb8d3fec` with published packages 8.2.6. The `codex-agent` entry for that source is separate from the maintainer’s Platform approval.
- [Independent scan 52135348350](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52135348350/attempts/1) remains red for eight findings among peers and peer discovery errors. Retain those for the affected owners. No scan exception granted.
- The epic remains in progress. [1.24 FrontComposer](tickets/story-migrate-frontcomposer-plan.md), 1.23 Tenants and [1.292 ready publication](tickets/story-harden-nightly-ready-publication-plan.md) remain in review. Legacy deletion and remeasurement still require all migrations. No new story is ready. Resume [1.18 Migrate Projects](tickets/story-migrate-projects-plan.md#local-projects-package-enrollment-candidate-2026-12-05) first in build order to recheck the Platform release and Builds producer against current Projects inputs.

### Parties native CI acceptance and migration gates

The [final decisions](#parties-final-acceptance) supersede the earlier Parties holds below. The plans preserve the original checks, failed attempts and handoffs.

- Decision: 2026-12-27 — Accept [1.320 Parties native CI](tickets/story-restore-parties-native-ci-with-the-qualified-platform-source-result.md) as **done** for R5, R10 and the R16 handoff. Live Parties `main` was `b4aa462828315a977c35206c11f5bfb3082d79bd` (tree `32248d64d4693774839f47c0be3b97e9abe89df5`). [Push CI 52082264267 · 1](https://github.com/Hexalith/Hexalith.Parties/actions/runs/52082264267/attempts/1) used Builds `v6.24.3` (`f2b7186a7c9e95a74236320d12aa7ef2db4b38e5`). All 17 perimeter checks matched `delivered/Hexalith.Parties` at `42c40d695232f76a1421882595e3510c04d0209b` (render `7f0a0c34f5106e7cf359a2c0c2f76a005ea28e3f`). [Approved Platform v2.32.0](#platform-v2320-acceptance) (`239c87ad`), its sign-off and all nine owner packages matched. Both Tenants runtime manifests matched the child descriptors of the two intake indexes in the [8.2.6 release artifact](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/51698825846/artifacts/17814856694).
- Rechecked the [qualification receipt and hashes](../../../specs/spec-cicd/evidence/21/parties-native-ci-1-320-2026-12-27.md) against the job log and downloaded artifacts `17967021047` and `17965418668`. One Stage 2 receipt (`3bcf14fbe4c4f500e02e366b4917acdb73f14ce59754c2d11e22e1e8d5d31aeb`) covered all native profiles without Stage 4 recompilation. Raw TRX totals were 46/46, 3/3 and 1/1 with zero skips. Synthetic tenant creation, query, persisted events, cleanup and 86/86 browser checks passed. The Admin UI and CLI checks and historical refusal evidence stand. No Parties edit or pin change was needed.
- Decision: 2026-12-27 — Keep [1.313 release CodeQL](tickets/story-resolve-parties-release-codeql-alerts.md) and [1.314 independent discovery](tickets/story-restore-parties-duplicate-scan-discovery.md) **in review** and [1.21 Parties migration](tickets/story-migrate-parties-plan.md) **in progress**. Native reuse and qualification are complete. The [December 14 procedure](#migration-and-release-decisions) still requires a fresh attempt after green CI and preflight. No dispatch authorized here.

#### Scheduled evidence before the migration checkpoint

[Scheduled Nightly 52083793667 · 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52083793667/attempts/1) started at 08:49:36 UTC on December 27, before Parties CI completed at 09:08:39 UTC. Its [dispatch record](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52083793667/artifacts/17966041051) selected eligible Parties `b4aa4628` with delivery `42c40d69`. [Release 52084052616 · 1](https://github.com/Hexalith/Hexalith.Parties/actions/runs/52084052616/attempts/1) uploaded [C#](https://github.com/Hexalith/Hexalith.Parties/actions/runs/52084052616/job/161053502280) and [Python](https://github.com/Hexalith/Hexalith.Parties/actions/runs/52084052616/job/161053502337) results. Both processed-alert gates passed with zero alerts. [Outcome 17967284099](https://github.com/Hexalith/Hexalith.Parties/actions/runs/52084052616/artifacts/17967284099) reported [immutable v4.2.0](https://github.com/Hexalith/Hexalith.Parties/releases/tag/v4.2.0) at that SHA. The central run was still in progress at review.

The first independent [scan 52091888107 · 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52091888107/attempts/1) for that scheduled attempt passed Parties on the same SHA. Controller `7eb164fa771a552bd1448a1edf2b33a5e75567d5` retained all 37 baseline paths plus three helpers, with 40 verified source hashes, six observations, zero discovery or run errors and zero findings involving Parties. Eight findings elsewhere failed the scan overall. [hexalith-nightly-scan-1 · 17968598320](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52091888107/artifacts/17968598320) had ZIP SHA-256 `8056a2572b4982fdf3ced115bd48fbe0e32be3900ca4f4e5b17ae8a3327c3959` and report SHA-256 `75d7197c83781ddc5ae7bf8c2b43105c72e9f2f33dc5252ecd679c0fa5ad13de`.

#### Remaining Parties acceptance gates

1. **1.313 CodeQL.** Reconfirm targeted checks and [alert dispositions](../../../specs/spec-cicd/evidence/21/parties-codeql-triage.md), including both SemVer copies changed by [the BMAD sync](https://github.com/Hexalith/Hexalith.Parties/commit/af6b71d6eb7ef4f689237839d0b55eb0c3766c87) since the original fix. Any false positive requires maintainer evidence. Require both uploads and processed-alert checks with zero open high or critical findings at the fresh dispatch SHA.
2. **1.314 discovery.** Confirm preflight on the intended scanner and Parties revisions with unchanged coverage and 10-line/50-token thresholds. After the new Nightly starts, run independent `scan.yml` on CiCd `main` while Parties still matches the dispatch SHA. The first qualifying exact row decides. Require zero Parties discovery errors, cross-module matches involving Parties and run errors, without exclusions or gaps. Record both revisions, attempt, artifact name and ID, ZIP and report digests.
3. **1.21 migration.** Recheck live delivery, eligibility, green hosted CI and idle Nightly and Delivery queues before an authorized fresh CiCd `main` Nightly with `qualify-bump=false`. Requalify changed inputs. Require both follow-ups, successful publication with package and three-image provenance (source, version and common timestamp) or validated nothing to release, and any required post-bump delivery and CI. Record the correlated run attempts and a passing [CAP-13 and CAP-16 receipt](../../../../docs/nightly.md#testing-on-demand) from `python3 tools/nightly_acceptance.py --run <id> --module Hexalith.Parties --receipt <path>`. Publishing disabled does not qualify.

### Platform v2.32.0 acceptance

- Decision: 2026-12-26 — Accept and close [1.319 Platform source](tickets/story-qualify-platform-source-with-the-released-tenants-packages.md) as **done**. The [Platform qualification and handoff receipt](../../../specs/spec-cicd/evidence/26/platform-qualification-1-319-2026-12-26.md) proves all six resumption checks on pre-adoption Platform `main` commit `239c87adf2efd852dc8b7b35398b17df93fdb59a` (tree `0501b34a5f948691234dcd01ff852f5b93e5bff4`) under immutable [Builds v6.24.3](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.24.3) (`f2b7186a7c9e95a74236320d12aa7ef2db4b38e5`): truthful release-range analysis (`v2.31.0..239c87ad` minor), preserved `v6.24.3` gitlink and owned files, verified 24-package owner lock (`9c8b85bf...`) with zero drift against delivered Parties, restored Tenants `v8.2.6` source binding (`f7c7b7e6`) clearing `tuple` `test-7`, append-only intake (`conversations 2.6.1` and `parties 4.1.0`), `Protection` P05 read-budget repair, single-pass local qualification (`Authority` 111/111 + 5x focus + 5x `BlockedReadTests`, `Secrets.Runtime` 894/894, `Protection` 686/686, `Works` 268/268, host inventory 12/12, tuple `488`/`29`/`27` with zero skips), passing hosted `main` attempts ([tuple `51980367822 · 1`](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51980367822/attempts/1), [Catalog Builder `51980367865 · 1`](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51980367865/attempts/1)), published GitHub release [`v2.32.0`](https://github.com/Hexalith/Hexalith.Platform/releases/tag/v2.32.0) (ID `498731760`, [source release `51990474211 · 1`](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51990474211/attempts/1)), and explicit maintainer / Parties-owner approval recorded `2026-12-26T18:44:48Z`. Retain the three explicit unverified boundaries (eight existing Dapr/OpenBao `Protection` skips, overwritten `1.322` shared-cancellation control, live Works Registry) and keep [1.320 Parties native CI](tickets/story-restore-parties-native-ci-with-the-qualified-platform-source.md) and [1.21 migration acceptance](#migration-and-release-decisions) separate. Preserve the [started plan](tickets/story-qualify-platform-source-with-the-released-tenants-packages-plan.md) body as history; only its status changes to `done`.
- Decision: 2026-12-26 — Reconcile [1.320 Parties native CI](tickets/story-restore-parties-native-ci-with-the-qualified-platform-source.md) (`refined: true`, `risk: high`, `hitl: false`) with live Parties `main`, superseding step 6's expectation that `1.320` would commit the CLI and Platform advance: Parties already landed `.config/dotnet-tools.json` `6.24.3` (`af5ab8fc`) and Platform `v2.32.0` (`239c87ad`) with `.gitlink-signoff.tsv` line 1113 (`4a0a52fd`, green CI [`51993378473`](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51993378473)), followed by docs commits to `79106521` (CI [`51998897303`](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51998897303)). Accept `.gitlink-signoff.tsv` line 1113 (`owner` handle `antigravity`, backed by the `2026-12-26T18:44:48Z` maintainer approval in `1.319`) as-is, qualify against currently delivered Builds `v6.24.3` (`5ed97e78`) without waiting for `v6.24.4`/`v6.24.5` (holding and reassessing if a newer Builds release delivers to `delivered/Hexalith.Parties` before `1.320` finishes), and allow `1.320` to complete with an independent CiCd verification receipt without unnecessary Parties edits if live `main` CI and its hosted `hexalith-ci-results` and `ui-a11y-results` artifacts satisfy all `1.320` requirements.

### Builds v6.24.3 alignment and board reconciliation

- Decision: 2026-12-26 — Supersede the [December 25 mixed-pin decision](#confirmed-builds-pins-for-platform-publication) (`v6.23.4` / `v6.24.0`) and [Builds v6.24.2 alignment receipt](../../../specs/spec-cicd/evidence/26/platform-alignment-1-319-2026-12-25.md) for ongoing work. Both pre-adoption Platform (`3fbbf9f3003dd634114dc4160fd56bceec0db6d4`, and live remote `96645cb3b0b94bd599c117ce61d7b8c81d38dca8`) and managed Parties (`126a476944bc0ae8906b5ee573b2aa931bd73e47`) now select immutable [Builds v6.24.3](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.24.3) (`f2b7186a7c9e95a74236320d12aa7ef2db4b38e5`, props blob `927eda58372ad61dfdc92da750c1f0a5f20037d8`, declarations blob `eff1ea0883fcab0d4dd064b360ba1cf1e8e502de`). CiCd `c4c5ade6106ced8c203651fa059b6e0df5dad1aa` ([Delivery 51924158677 · 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/51924158677/attempts/1), artifact `17904575070`, ZIP SHA-256 `301c48ea3eea3a7845cd2f93781ed6c58d9d3aef40729be1bad47a5db943cae1`) delivered `v6.24.3` to all 13 registered modules; `558853d7082a4e5d695eb26074379ed344bc2921` ([Delivery 51929380606 · 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/51929380606/attempts/1), artifact `17905278418`, ZIP SHA-256 `38a0c4833fe17a496ab0ebea64e01ebe577938aa016962eedb747992f8f05931`) advanced all 13 `delivered/<Repo>` refs unchanged (rendered Parties tree `7f0a0c34f5106e7cf359a2c0c2f76a005ea28e3f`); `174f2e5e3d710dd469182ec99639599d8de1215c` (`v2026.12.26`, [Delivery 51932354380 · 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/51932354380/attempts/1), validate passed / deliver skipped) synced submodule pointers. No rollback to `v6.23.4` and no replay of the December 25 `v6.24.2` local bundle.
- Decision: 2026-12-26 — **Updated pin and publication authority for [1.319 Platform source](tickets/story-qualify-platform-source-with-the-released-tenants-packages.md):** Accept the maintainer's committed Builds `v6.24.3` alignment on pre-adoption Platform `main` (`645c041c`..`3fbbf9f3`, preserved by `96645cb3`). While Platform remains unadopted (no `setup/Hexalith.Platform.yml`, no `rendered/Hexalith.Platform/`, no `delivered/Hexalith.Platform`, no committed `.github/hexalith-ci.json`) and its owned bytes, modes, and `v6.24.3` Builds gitlink (`f2b7186a`) stay unchanged from fresh `origin/main`, Amelia is authorized under the existing [2026-11-16 pre-adoption Platform preparation approval](tickets/story-migrate-platform-plan.md#intent) and [pre-adoption publication procedure](../../../../docs/pre-adoption-publication.md) to qualify locally and land product-only Platform fixes (appending authenticated `eng/module-intake.json` entries for `conversations` `2.6.1` and `parties` `4.1.0`, resolving the hosted `tuple` `test-7` failure observed on `3fbbf9f3` / `96645cb3`, and landing the [P05 read-budget repair](../../../specs/spec-cicd/evidence/26/platform-correction-1-319-2026-12-25.md#p05-read-budget) if still required) so hosted Platform `main` CI and `Qualified Platform source release` succeed and publish a new source tag (`> v2.31.0`). Moving Platform's Builds gitlink away from `v6.24.3`, forcing a tag, overriding release rules, adopting Platform, or signing off Parties in advance remains unauthorized.
- Decision: 2026-12-26 — Reconcile [1.320 Parties native CI](tickets/story-restore-parties-native-ci-with-the-qualified-platform-source.md) against delivered `126a4769` (`v6.24.3`) and immutable [Parties v4.1.0](https://github.com/Hexalith/Hexalith.Parties/releases/tag/v4.1.0) (`20531655`, green push CI [51849964888](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51849964888) and direct Release [51854614712](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51854614712) under Builds `v6.24.2` and Platform `v2.31.0`, followed by green push CI [51923954800](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51923954800) on `a1bcced3`). Neither `v4.1.0` nor `a1bcced3` qualifies the Story `1.319` Platform replacement or Builds `v6.24.3`, and post-delivery push CI [51927146811](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51927146811) on `126a4769` stopped at Stage 2 (`HXW009`, exit 2) because `.config/dotnet-tools.json` still selects `6.24.2` against delivered `v6.24.3`. Keep `1.320` gated on `1.319` and keep [1.21 migration acceptance](#migration-and-release-decisions) separate under the December 14 procedure.
- Decision: 2026-12-26 — **Review board reconciliation:** Mark [1.315 Tenants CI qualification](tickets/story-qualify-tenants-main-ci-for-release.md) **done** (the December 19 hold condition is satisfied by `8e5b12d4` CI `50507449675` and `64ce0b4e` CI `50532174776` with merged `BUG-06` notes `077a9f46`, and external EventStore #455 accepted for this cohort). Mark [1.317 Tenants release](tickets/story-release-tenants-with-the-corrected-stream-proof.md) **done for historical release handoff**, ratifying the maintainer's dated `2026-12-19` / `2026-12-20` plan decisions `Q1`/`Q2`/`Q3`/`1A`/`2A` (waiving the disabled rehearsal on direct immutable `v8.2.0`/`v8.2.1` plus central Nightly `50537355861` / `50537577194`, routing the 207 Tenants scan discovery errors and 7 cross-module duplicate findings to `1.23`, and noting downstream catalog supply was superseded by `1.321` `v8.2.4` and `v6.24.3`). Mark [1.318 Builds catalog delivery](tickets/story-deliver-the-builds-catalog-for-tenants.md) **done** (completed `v8.2.1` / Builds `v6.22.4` delivery to Parties `d0d80b87` with zero review findings; preserved as completed history). Keep **five tickets in review** pending missing hosted evidence: [1.313](tickets/story-resolve-parties-release-codeql-alerts.md) and [1.314](tickets/story-restore-parties-duplicate-scan-discovery.md) (held for December 14 same-commit green Parties `main` CI + central Nightly CodeQL + deciding `scan.yml` after `1.320`), `1.23` Migrate Tenants (`nightly_acceptance.py` fails on 207 discovery errors and 7 cross-module duplicates deferred by Decision `1A`, `after = [24]` open, Phase B unchecked), `1.24` Migrate FrontComposer (2026-12-15 acceptance hold; hosted `Product qualification` failed `happy-1`, `happy-2`, and `custom-mutation-aggregate` on `49292174147` and `49354059586`), and `1.292` Harden nightly ready publication (2026-12-15 acceptance hold; zero hosted package-bearing `ready` central publications with immutable readback).

#### Updated Builds pin and publication authority

| Consumer | Revision in `174f2e5e` (and live `main`) | Builds pin | Status and authority |
| --- | --- | --- | --- |
| Pre-adoption Platform | `3fbbf9f3` (live `origin/main` `96645cb3`) | [v6.24.3](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.24.3) (`f2b7186a`) | Unadopted; latest published tag still `v2.31.0` (`e942adf4`). Both `3fbbf9f3` ([51930917615](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51930917615)) and `96645cb3` ([51946785061](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51946785061)) passed `resolve-sources`, `host-evidence`, and Catalog Builder (`51930917599` / `51946785001`), but failed `tuple` `test-7` and refused publication (`51932619368` / `51948400054`). Product-only fixes preserving `v6.24.3` and owned files are authorized under [Story 1.26 pre-adoption approval](tickets/story-migrate-platform-plan.md#intent). |
| Managed Parties | `126a4769` (live `origin/main` `126a4769`, latest release [v4.1.0](https://github.com/Hexalith/Hexalith.Parties/releases/tag/v4.1.0) at `20531655`) | [v6.24.3](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.24.3) (`f2b7186a`) | Adopted; `delivered/Hexalith.Parties` at `558853d7` (rendered tree `7f0a0c34`). Post-delivery CI [51927146811](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51927146811) failed Stage 2 `HXW009` (`.config/dotnet-tools.json` still `6.24.2`); `.gitlink-signoff.tsv` still signs off Platform `v2.31.0`. Reconciled in `1.320` after `1.319` publishes. |

#### Resuming Platform source qualification

1. **Check the release path on fresh main first.** Fetch fresh Platform `origin/main` (starting from live `96645cb3` or latest beyond `3fbbf9f3`) and the latest published tag (`v2.31.0` at `e942adf4`) with recursion disabled. Confirm the three [1.322 test repairs](../../../specs/spec-cicd/evidence/26/platform-publication-2026-12-25.md#qualified-preparation-branch) (`fddcc60e`, merged via `192e2f2e`) remain intact on `main`. Review the actual `latest-tag..candidate` range under Platform’s locked commit analyzer (`v2.31.0..main` already carries releasable `feat`/`fix` commits). Keep commit classifications truthful. Never force a tag or change release policy. Use a standalone clone under `run-with-temp` outside other Git trees, a private NuGet cache, and direct dependencies only; keep unpublished preparation out of bulk-mergeable branches.
2. **Confirm `v6.24.3` alignment and pre-adoption authority.** Recheck committed Platform adoption, CiCd `setup/`, `delivered/Hexalith.Parties` (`558853d7`), and the aligned [Builds v6.24.3 inputs](#updated-builds-pin-and-publication-authority). Apply the [2026-12-26 authority decision](#builds-v6243-alignment-and-board-reconciliation): preserve Platform's committed `v6.24.3` Builds gitlink (`f2b7186a`), owned bytes, and modes under the [Platform preparation approval](tickets/story-migrate-platform-plan.md#intent) while Platform remains pre-adoption. The [spent 8.2.1 exception](tickets/story-qualify-platform-source-with-the-released-tenants-packages-plan.md#one-time-platform-authorization-and-candidate) grants no new Builds pin change; if a newer Builds release supersedes `v6.24.3` and requires moving Platform’s Builds gitlink, stop for fresh maintainer authority before preparation. After adoption use central delivery and the standalone Builds checker.
3. **Verify the committed `v6.24.3` locks and AppHost alignment.** Follow [Platform release adoption](https://github.com/Hexalith/Hexalith.Platform/blob/3fbbf9f3003dd634114dc4160fd56bceec0db6d4/eng/tuple-source-preparation.md#adopting-a-builds-release). Match the gitlink, `eng/builds-tuple.json`, `.config/dotnet-tools.json`, `hexalith-platform.json` range `[6.24.3, 7.0.0-0)`, `eng/builds-tool.lock.json`, `apphost.cs`/`aspire.config.json`, and executable `6.24.3+f2b7186a7c9e95a74236320d12aa7ef2db4b38e5` to immutable Builds `v6.24.3`. Reproduce the 24-package `eng/owner-packages.lock.json` (`Tenants 8.2.6`, `Conversations 2.6.1`, `Parties 4.1.0`, `EventStore 7.6.0`, `McpCli 6.0.4`, `Folders 2.7.4`, `Memories 4.3.0`, `Projects 2.2.0`) from committed pins including the Parties project closure. Verify signatures, NuGet SHA-512, and loaded DLLs against signed members, and confirm zero owner-package drift against delivered Parties `v6.24.3`. Refuse unexplained drift.
4. **Verify source binding and complete append-only intake.** Check all 18 direct checkouts against their mode 160000 gitlinks. For EventStore, Parties, Tenants, and Memories compare each gitlink with its checkout, `eng/current-tuple-source.json` revision, and committed declaration digest, and verify all eight `provenance.json` snapshots against released tags, commits, and Builds `v6.24.3` declarations (`eff1ea08`). Regenerate the [source binding](https://github.com/Hexalith/Hexalith.Platform/blob/3fbbf9f3003dd634114dc4160fd56bceec0db6d4/eng/tuple-source-preparation.md#preparing-candidate-tuple-sources) on the staged tree and again on the commit. Check the [append-only intake](https://github.com/Hexalith/Hexalith.Platform/blob/3fbbf9f3003dd634114dc4160fd56bceec0db6d4/docs/contracts/module-intake-v1.md#release-entries) against fresh `main`: preserve all historical entries (including Tenants `8.2.6` and Folders server/workers/UI), verify authenticated release artifacts, signed NuGet hashes, and OCI image indexes for missing entries (specifically `conversations` `2.6.1` and `parties` `4.1.0`, where `eng/module-intake.json` at `3fbbf9f3` stops at `2.6.0` and `4.0.3`), and append only authenticated entries. Refuse mixed versions and unverified admission claims.
5. **Bind complete local evidence to the candidate.** Apply [all exact-input checks](../../../../docs/pre-adoption-publication.md#select-the-applicable-procedure) before any push. Resolve hosted `tuple` `test-7` and verify `Protection` P05 (landing the [P05 read-budget repair](../../../specs/spec-cicd/evidence/26/platform-correction-1-319-2026-12-25.md#p05-read-budget) if still absent or required on fresh `main`). Retain the workload proof purpose, cancellation and late-fault assertions, worker occupancy through completion, deadlines, and limits. Match the [complete qualification](../../../specs/spec-cicd/evidence/26/platform-alignment-1-319-2026-12-25.md#5-local-qualification) including `Protection` (zero failures; keep the eight unverified skips explicit), `Works`, host inventory (`WorksRegistryWriter.targets` and `WorksRegistryUiGateway.cs`), unexpected-file refusal, and all tuple selector groups (`current`, `base`, `extensions`) with the real .NET 11 collector and zero skips. Verify exits, counts, XML, binaries, package-mode Release, graph, SDK, Catalog Builder, owner reader, product and source-release checks, released audit, action checks, full-range commit lint, and owned-content comparison. No partial retries or new skips.
6. **Require one hosted main publication and Parties approval.** After pushing under pre-adoption authority, verify successful `main` push runs for `resolve-sources`, `host-evidence`, `tuple` (`current`, `base`, `extensions`), `tuple-verdict`, and `Catalog builder consumer binding`. Check the latest attempt of each latest qualifying run (reject a newer failure even if an earlier attempt passed). Match both run IDs and attempts to a `published` source receipt, new GitHub release, and peeled tag (`> v2.31.0`) for that exact repaired `main` SHA. Record the tree, pins, locks, intake, binding, and artifact digests. Reject PR-only, skipped, stale, failed, `v2.31.0`, and `no-release` outcomes. Record explicit maintainer/Parties-owner approval of the replacement tag and SHA in the `1.319` handoff receipt (without editing `Hexalith.Parties` during `1.319`); `1.320` then commits the matching `validated-advance` row in `Hexalith.Parties/.gitlink-signoff.tsv` alongside updating `references/Hexalith.Platform` and `.config/dotnet-tools.json`.

### Platform publication after local qualification

The following December 25 decisions record the earlier sequencing and evidence. The [December 26 decisions](#builds-v6243-alignment-and-board-reconciliation) govern resumption.

- Decision: 2026-12-25 — Accept [1.322 cancellation qualification](tickets/story-qualify-the-platform-cancellation-repair-locally-result.md) as **done for local proof only**. The [December 25 evidence](../../../specs/spec-cicd/evidence/26/platform-publication-2026-12-25.md#qualified-preparation-branch) distinguishes the original candidate from the separately authorized preparation push. Use the repeated checks on `fddcc60e` over `e942adf4`. Retire the local Runtime and selector hold. Preserve both result histories and the [started Platform plan](tickets/story-qualify-platform-source-with-the-released-tenants-packages-plan.md).
- Decision: 2026-12-25 — Resume [1.319 Platform source](tickets/story-qualify-platform-source-with-the-released-tenants-packages.md) **in progress** after 1.321 and 1.322. First establish a releasable range with the maintainer. The [test-only branch](../../../specs/spec-cicd/evidence/26/platform-publication-2026-12-25.md#publication-boundary) alone yields no release. Keep the existing authority boundaries. No new PR, merge, pin change, dispatch or release is authorized by this decision.
- Decision: 2026-12-25 — Retain [1.321 catalog verification](tickets/story-verify-the-delivered-builds-catalog-for-tenants-8-2-4.md) as completed history. [Managed v6.24.0 delivery](../../../specs/spec-cicd/evidence/26/platform-publication-2026-12-25.md#managed-delivery-and-native-ci) reached Parties. Platform still pins v6.23.4. Reconcile both against Tenants 8.2.6 under the six checks below. These inputs supersede the December 24 targets for ongoing work. No rollback or replay.
- Decision: 2026-12-25 — [1.320 Parties native CI](tickets/story-restore-parties-native-ci-with-the-qualified-platform-source.md) still requires both delivery and the approved 1.319 publication. Parties signed off v2.31.0, the parent. The earlier attached profile failed at startup. Resolve the post-delivery tool mismatch before native testing. Neither run qualifies the replacement. Keep [1.21 migration acceptance](#migration-and-release-decisions) separate under the December 14 procedure.

#### Confirmed Builds pins for Platform publication

- Decision: 2026-12-25 — The maintainer confirmed that [1.319 Platform source](tickets/story-qualify-platform-source-with-the-released-tenants-packages.md) may retain pre-adoption Platform’s Builds v6.23.4 alongside the managed v6.24.0 delivery to Parties for the [recorded Tenants 8.2.6 inputs](../../../specs/spec-cicd/evidence/26/platform-publication-2026-12-25.md#platform-and-parties-inputs). This settles the pin choice only. Prove compatibility on the actual candidate and recheck any changed inputs. No pin change, release override or advance Parties sign-off is authorized.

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
