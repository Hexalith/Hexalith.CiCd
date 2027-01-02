# Pipeline stages

The stage order and step sequence of each pipeline. Serves CAP-2, 3, 5, 6, 12, 13, 14, and 15. The mechanics are in the architecture spine (AD-12 to AD-19).

## What Builds keeps

- One reusable CI workflow (`ci.yml`): new and minimal, modeled on Commons' 1.6-minute CI.
- One reusable release workflow (`release.yml`), which holds the nightly `codeql` and `nightly-hook` jobs.
- One isolated reusable SonarQube Cloud analysis workflow (`sonar.yml`, minor additive Builds public API, AD-10/AD-20) using Secretless OIDC for trusted `push` to `main` (Builds qualification scope only; managed caller enrollment deferred to rollout).
- A few composite actions, including `prepare` and `publish`, which callers reference.
- Builds' own `builds-ci.yml` and `builds-release.yml`.

Edge cases become knobs in the setup file or custom actions:
- Dapr, browsers, and a registry login: the `dapr`, `browsers`, and `registry` knobs.
- Optional locked npm workspaces and exact local .NET tools: `npmWorkspaces: []` and `dotnetTools: false`.
- Aspire AppHost tests: shared stage 4.
- Windows: an extra job.

## Product CI job (one job, fixed order)

| # | Stage | Typical cost |
|---|---|---|
| 1 | Guard (`../../../specs/spec-cicd/enforcement.md`) plus commitlint. Then validate configuration and run the enabled offline documentation check in prepare. | seconds |
| 2 | Restore, then a Release build in package mode with `-warnaserror`, analyzers included, and NuGet audit off | minutes |
| 3 | Run unit tests project by project, stopping at the first failed project. Finish any hosted `tests.debugSource` qualification, then run the native README sample step once if enabled. | — |
| 4 | Environment setup, run once (locked npm workspaces, exact .NET tools, Dapr, browsers, registry pull login, as enabled). Then the `after-unit-tests` hook, integration tests project by project, and the `after-integration-tests` hook. | — |

- **Order rule:** cheapest and most likely to fail first. Whenever a stage is added, review the order with the run-history method in `baseline-and-targets.md`.
- **Test stages:** test projects are the solution's projects with `IsTestProject=true`. A name ending in `IntegrationTests`, `Integration.Tests`, or `AppHost.Tests`, or containing `E2E`, goes to stage 4. Everything else goes to stage 3. The setup file can only move a project to stage 4 or hand it to an enabled hook or job. There is never a plain skip (AD-13).
- **`solution: none`** ends after the guard and documentation preparation. Reject `readmeSamples: true` without a solution.
- **[README samples](../../../../docs/ad-12-native-readme-samples.md)** require boolean `readmeSamples: true`. False or absent skips the step. The hosted unit composite checks the saved successful unit state against the module root and configuration before packing stage-2 outputs. Each isolated consumer uses SDK 11 and targets only `net11.0`. Any failure blocks environment setup, both hooks and integration tests regardless of documentation mode.
- **Submodules:** For a module with a solution, shared CI initializes Builds and the direct gitlinks named in the module's `submodules` list. Story 2-3 defines the list. Story 2-4 initializes those recorded commits without recursion and exposes the validated paths to Windows preparation (AD-12). The legacy `initialize-build` cloned every declared submodule, 2–17 per module at the time of the inventory.
  - Story 1 found, by static reading on 2026-11-08, that a package-mode build or its tests read sibling submodules in 8 modules. They do it through ungated AppHost or test-host references, sibling sources compiled with no condition, root `.slnx` files that list sibling projects, or tests that read sibling files:
    - ChatBot: EventStore, Platform, Tenants, Parties, Projects, Memories, Commons, FrontComposer, Timesheets.
    - Commons: PolymorphicSerializations (root `.slnx`; `Commons.Standalone.slnx` is clean).
    - Folders: Platform (`AppHost.csproj:33-34`), plus Commons, EventStore, FrontComposer, Memories and Tenants in the root `Hexalith.Folders.slnx` (`Hexalith.Folders.CI.slnx` lists none).
    - Parties: EventStore (test hosts, tests).
    - Platform (stale checkout): EventStore, Memories.
    - Projects: EventStore, Tenants.
    - Tenants: Platform (`AppHost.csproj:34-35`), EventStore (tests), plus Commons, EventStore, FrontComposer and Memories besides Builds in the root `Hexalith.Tenants.slnx` (`Hexalith.Tenants.Standalone.slnx` lists none).
    - Works: Platform, Parties (`IntegrationTests.csproj:37-63`).
  - The other 9 (AI.Tools, Agents, Conversations, EventStore, FrontComposer, McpCli, Memories, PolymorphicSerializations, Timesheets) are clean: their sibling references are gated by `'$(UseHexalithProjectReferences)' == 'true'` or by per-dependency `*FromSource` switches.
- **SDK:** comes from `global.json`.

Story 23's next compatible Builds contract adds `ciTimeoutMinutes` (1–360,
default 30), forwarded to the existing shared CI job timeout. Its environment
step records a private Dapr initialization receipt before the single init and
exports its path only after successful initialization and metadata inspection.
Product consumers must verify the receipt against the current job and backend
before provisioning private material; the receipt does not certify an empty
database. These additions require a published compatible pin before adoption.

## Isolated analysis for Builds qualification

Keep the four-stage product `ci` job and `ci.yml` caller permissions unchanged
(so nightly `bump-push`, AD-18, is unaffected). Apply AD-7, AD-10, AD-12,
AD-14, AD-20 and AD-21 to `Hexalith.Builds` qualification only via an
isolated post-CI `sonar` job calling reusable `sonar.yml` (`needs: dotnet` in
`builds-ci.yml`; opt-in `needs: ci` in managed `ci.yml` is deferred until
Builds proves the shared scanner and Docs updates its verifier).

- **Trigger and identity gate:** Gate the `sonar` job strictly to trusted
  `push` on `refs/heads/main` in the upstream repository, excluding the
  sample invocation, forks, pull requests and `workflow_dispatch` runs.
  Require the AD-21-verified project (`Hexalith_Hexalith.Builds` in
  `hexalith-a`) and match the product job's `source-sha` to the push SHA.
- **Secretless OIDC isolation:** Keep legacy `SONAR_TOKEN` retired and do not
  provision static Sonar tokens. Mint ephemeral credentials strictly
  inside `sonar.yml` via SHA-pinned `SonarSource/sonarqube-auth-action`
  (`export-env: false`). Grant `id-token: write` only to the `sonar` job
  (never `ci`, `restore`, or custom hooks), never pass `id-token: write` or
  Sonar credentials to custom actions or hooks, and forbid custom actions
  from invoking Sonar scanners or calling `sonar.yml`. Keep NuGet Trusted
  Publishing bound exclusively to `release.yml` / `builds-release.yml` with
  environment `hexalith-release`.
- **Scanner, coverage, and failure policy:** Run pinned `dotnet-sonarscanner`
  with verified Cobertura coverage, zero hooks, and same-SHA retry
  deduplication (at most one submitted analysis per verified project and
  revision). A completed red quality gate exits 0 and records the real
  result; OIDC/scanner error, Compute Engine failure, project mismatch,
  missing coverage, or timeout fails closed (preserving AD-16's green-CI
  release requirement). A skipped run supplies no qualification evidence.

## Hook points

- The hook points are exactly `after-unit-tests`, `after-integration-tests`, and `nightly` (the last runs in the release). Each has one action, at `.github/actions/<hook>`, run only when the setup file enables it.
- There is no hook after the build. Hooks must not invoke Builds or repeat the native sample step.
- Custom actions and hooks never receive `id-token: write` or Sonar credentials, and must not invoke Sonar scanners or call `sonar.yml` (AD-14).
- An action that needs browsers or Dapr is a hook with that knob on.
- An action that needs another operating system gets an extra job, rendered into the module's caller. It runs after the main job passes and repeats checkout, restore, and build through `prepare`. It takes `solution` and the other knobs it needs from the main job's outputs, reads no JSON, and sets up no environment. Its action can assume only a restored, Release-built workspace.
- Script hooks through `run:` are not used: they are unstructured and tend to grow into a second pipeline.
- The custom-action contract is in AD-14.

## Local check

- `python3 references/Hexalith.Builds/check.py` runs the same guard, offline documentation check, Release build, ordinary unit tests and optional README sample executor as CI. The Debug/source qualification and hooks run only on hosted CI.
- Agents are told to run it before they push.
- There is no pre-push hook: hooks slow every push and can be skipped with `--no-verify`.

## Nightly run

`nightly.yml` in this repository runs at 02:17 UTC, or when dispatched on `main` (CAP-13), as a chain of jobs (AD-18). Jobs that use the App run in `cicd-app` and mint their own tokens.

1. **Dispatch.** It first waits, up to two hours, for two consecutive complete scans with no active `deliver.yml` run on `main`. A module is adopted when its `delivered/<Repo>` branch exists and its live `main` has `.github/hexalith-ci.json`. Each adopted module whose live `ci.yml` and `release.yml` equal those on its branch gets its `release.yml` dispatched, along with the branch's commit. A drifted module is not dispatched, and fails the night. So do a branch without the file (a failed adoption push) and an adopted module with immutable releases off. Builds' `builds-release.yml` is dispatched too. Anything beyond the Free plan's 20 concurrent jobs waits in GitHub's queue.
2. **Each release run** (AD-16, AD-17). It runs on `main` only:
   1. Resolves the release SHA once. The SHA is that of a marked draft if one exists (complete mode), otherwise the dispatched commit (create mode).
   2. Create mode: checks the owned files against the dispatched `delivered/<Repo>` commit. Drift fails red.
   3. Applies the kill switch: `false` succeeds with "publishing disabled", and any value other than `true` fails.
   4. Create mode: if CI on that SHA isn't green, fails red: "main is red, nothing released".
   5. Runs CodeQL (`build-mode: none`, one job per language) and the `nightly` hook, whatever the kill switch says. An open high or critical alert from this analysis, or a failing hook, blocks the release.
   6. Create mode: if no releasable commit exists since the last tag, succeeds: "nothing to release". Otherwise it builds and packs once with the next version, which is one step above the last tag, or `1.0.0` when there is no tag. Packages with a high or critical vulnerability, or an audit that can't run, fail the build. The packages and uncompressed OCI archives (`packages/*.nupkg`, `containers/*.tar`) are kept as the run's `release` artifact for 90 days. With SDK 10.0.403, it publishes each platform once via single-RID SDK publication and assembles the platform index without changing child/config/layer bytes, avoiding multi-RID source-label truncation.
   7. Create mode: only after the artifact exists, creates a marked draft release naming the SHA, the run, and the artifact. If `main`'s workflows changed during the run, it creates nothing: "workflows changed on main during the release, nothing released".
   8. The caller's `publish` job runs in `hexalith-release`. Its remote `publish` composite validates the original artifact without checkout or building, performs SHA-pinned NuGet/login v1.2.0 inside the composite (no caller-key input), then pushes the NuGet packages (`--skip-duplicate`) and the original OCI archives by version tag with pinned official Skopeo 1.22.3, `copy --all --preserve-digests`. A conflicting registry root fails before any NuGet or registry write and is rechecked before copy; the complete remote graph must match the archive afterward. Signed build provenance is excluded because default publisher identity cannot establish the earlier build on completion/replay; no `attestations: write` permission is added. If the release SHA's workflows equal `main`'s, it publishes the draft, which creates the tag last. Otherwise it ends `ready`, because GitHub refuses that token.
3. **Wait.** It waits for every run, for at most 5 hours by default, extending across bounded continuation jobs (each under 6 hours) when a dispatched module configures a longer `nightlyTimeoutMinutes` hook allowance (story 29-3).
4. **Publish-ready.** With the App, it publishes each draft whose run ended `ready`, after the same checks. It then writes the pass/fail summary with links. A run passes only when it succeeded with `published`, `nothing`, or `disabled`, or ended `ready` and was published here. A run still going after the configured wait deadline, or one without a readable outcome, counts as failed.
5. **Bump.** It bumps Builds (below), whatever the earlier results, then waits up to 90 minutes for the bump's delivery and for each delivered module's CI on that commit.
6. **Keepalive.** It calls GitHub's enable API for `nightly.yml`, `deliver.yml` and `scan.yml`, and commits `build(cicd): keepalive` after 50 idle days.

The night fails if any release, the publishing of a ready draft, the bump, its delivery, or the module CI it triggers fails. The duplicate scan runs in `scan.yml` and reports in its own run (`../../../specs/spec-cicd/enforcement.md`).

- **Reruns:** a rerun completes a marked draft from the `release` artifact of the run that created it, without rebuilding. If that artifact is gone, the draft is deleted when none of its packages or images was published. Otherwise the run fails: "draft vX.Y.Z cannot be completed: its build artifact is gone". The release never commits to `main`.
- **What runs twice:** one compile per released module per night, plus one more for a module with a `nightly` hook.
- **CodeQL trade-off:** moving it to the nightly run removes a quarter to a third of the runs in most repositories. The cost is that a finding can take up to 24 hours to appear, but it still blocks the release.

## Builds version bump

- Modules reference Builds by an exact release tag, never by `@main` or a raw SHA. The tag appears in the callers, in `hexalith-ci.json`, and as the submodule pointer.
- After publish-ready, `nightly.yml` moves `builds-version` to the newest acceptable tag (SPEC Constraints) in the current major that isn't in `builds-skip`. It does this on the current tip of this repository's `main`, re-renders, and runs the global checks that read the pin, with no secret. Those are every global check except the tool suites, plus the suites that read `builds-version`. A failed check pushes nothing and fails the night. Suites that don't read the pin can't be affected by a bump; they run when their own inputs change, and the delivery of the bump commit still runs every check.
- A separate job pushes `build(cicd): bump Builds to vX.Y.Z` with `GITHUB_TOKEN`, and only when every changed file is `builds-version` or a rendered file whose only change is the old tag replaced by the new one. The one exception is new `hexalith-ci.json` keys set to their schema defaults. That job then dispatches delivery, which ships the bump to every module. A non-fast-forward fails the night, and the next night retries. `build(cicd)` is not releasable.
- A new major is adopted with one commit here that changes `builds-version`, `templates/`, and `setup/` together.
- A rollback sets `builds-version` to the older tag, adds the bad tag to `builds-skip`, and removes setup keys that the older schema lacks. A rollback across a major reverts that major's adoption commit.

## Release propagation

- Dependency bumps are `build(deps)` commits. They don't release; they ship with the module's next releasable change.
- To force a release, for example for a security fix, an agent commits the bump as `fix(deps): …`.
- Hexalith package versions are pinned centrally in Builds' `Props/Directory.Packages.props`. Builds releases on every commit type except `docs`, `test`, and `style`, so a change there always produces a Builds release. Modules receive it through the next bump.
- Known effect: a module's published package keeps referencing an older Hexalith version until that module changes.

## Builds' own CI and release

- `builds-ci.yml` runs `actionlint`, `zizmor`, and the Python tests on its scripts. It checks Builds' public API against the last release tag. It also runs the reusable `ci.yml` twice:
  - against Builds itself, for the build and test stages;
  - against the sample module in `Samples/Hexalith.Sample/`, using test-only inputs that module callers never set. Only this call runs the guard, against the sample's fixture perimeter, and its commitlint covers Builds' own commits. One Windows job, shaped like a rendered one, runs `prepare` on this call's outputs.
- For Builds Sonar qualification (AD-12), `builds-ci.yml` adds an isolated post-CI `sonar` job (`needs: dotnet`) calling `./.github/workflows/sonar.yml` strictly on trusted `push` to `refs/heads/main`.
- Tests that assert workflow text are deleted in the change that renames or deletes the workflow they read.
- `builds-release.yml` mirrors a module's `release.yml`, without the drift check. `nightly.yml` dispatches it, so the only unattended Builds release is the nightly one; other dispatches come from interactive CiCd sessions. For comparison, it released 44 times last month.
- The first release from the new pipeline is dispatched by hand, and its tag seeds `builds-version`. Builds' release preconditions are re-checked right before that dispatch. If the run ends `ready`, the maintainer publishes the draft by hand after publish-ready's checks. Any other dispatch outside nightly that ends `ready` waits for the next night.

## Dependency review

Dependency review is dropped:
- The release build turns high and critical vulnerabilities (NU1903, NU1904), and an audit that can't run (NU1900, NU1905), into errors. It overrides module settings, so these block the release like CodeQL findings.
- CI runs with NuGet audit off, so an advisory published overnight never turns CI red.
- Audit waivers exist only in Builds' `Props/`. When a module is onboarded, a CiCd agent adds its waivers there, and adoption waits for a `builds-version` that contains them.

What is lost: the license check and the npm coverage. Today dependency review runs only on PRs, so with direct pushes to `main` it rarely runs.


Story 18 extends the additive CI contract at the next acceptable Builds release.
The renderer materializes `npmWorkspaces: []` and `dotnetTools: false` from that
pinned schema; strict readers still require every field. Both are disabled when
`solution` is `none`. Existing tagged readers and rendered modules retain their
unchanged contract until adoption. The nightly bump may add only default-valued
keys; enabling a workspace/tool manifest requires an explicit setup change.

Preparation validates contained committed package/lock inputs and exact local
tool versions before installing anything. It performs `npm ci --ignore-scripts`,
signature verification and trusted-config tool restore once after stage 3
succeeds. The separate nightly-hook job prepares the same environment once. Node 24
is supplied by the guard in CI and set up without caching in nightly preparation.
Browsers use locked npm Playwright or existing built .NET Playwright tooling;
requesting browsers without either fails. Module hooks inspect or run the shared
Release/package outputs and contain no generic tool/browser setup or solution
rebuilds. New API consumers remain distinct package product checks.

## Approved EventStore migration routing (2026-11-16)

The refreshed product inventory and identities are in `../../../specs/spec-cicd/evidence/20/`. The live
legacy caller uses `domain-ci.yml`; its historical v2/13-test description is
obsolete. All ordinary projects compile once in the shared Release/package build.
Payload vectors and the Azure live project's offline authority-schema class run
in `after-unit-tests`; that class receives no Azure secrets. The shared classifier
runs browser and other ordinary integration projects. Enabled exclusions route
`Server.LiveSidecar`, `IntegrationTests` (`AssemblyParallelizationTests`), and
`PayloadProtection.LiveSidecar` lifecycle and `KubernetesCrypto` (with pinned
`kind` `0.31.0`) to `after-integration-tests` on Dapr `1.19.3` (reusing verified
host binaries or installing from `deploy/dapr/qualification/runtime-lock-1.19.3.json`).
`PublishedCompatibility` (still listed in `setup/Hexalith.EventStore.yml`
`tests.exclude` without execution in `scripts/ci-product-checks.py`) and
`folded-snapshot-compatibility` are pre-existing unexecuted drift tracked in
`../../deferred-work.md`. Shared infrastructure stays on the Builds pin (`v6.17.3`
at adoption; `v6.17.4` delivered subsequently). The `nightly` action owns
the Kafka-only Phase A v2 broker matrix (`runtime-lock-1.19.2-kafka-only-v2.json`
with pinned `references/Hexalith.Platform/docs/implementation/story-4-17-kafka-phase-a.json`)
and explicit `Lane=LiveScale` checks on Dapr `1.19.3`.

Ordinary CI (`Hexalith.EventStore.CI.slnx`, `additionalSdkVersion: '10.0.404'`,
`dapr: true`, `aspire: true`, `browsers: true`, `ciTimeoutMinutes: 180`,
`releaseTimeoutMinutes: 60`, `nightlyTimeoutMinutes: 120`) retains the
actor-admission diagnostics, broker execution profile, Phase B rehearsal
verifier, and profile bridge product controls. Browser JavaScript is included
in the CodeQL language set alongside C# and Python. `Hexalith.Builds` `v6.17.3`
resolved the earlier `v6.13.0` `.NET 10` SDK toolchain restriction; EventStore
was adopted via Delivery run `48965941001` (`delivered/Hexalith.EventStore` at
`03f7174f38cd89f3fa656ad72235ddd9765f16ec`), expiring its pre-adoption bootstrap
exception (normal `check.py` is now mandatory), and tool-only root npm and Husky
assets were retired post-adoption via PR `#443`.

The sole Azure service lane uses the generic rendered `qualification.yml`: an
explicit `job=payload-azure` dispatch plus exact `authority-sha256`. The default
`nightly` selection never selects Azure. It depends on fresh successful shared
`qualification-ci` from the same SHA, uses its designated private runner and approval
environment, builds once with `prepare.environment: preserve`, and passes only
the two named authority/custody secrets plus generic `HEXALITH_AUTHORITY_SHA256`
and `HEXALITH_SOURCE_SHA` to the module action. No unattended
release or nightly job runs Azure faults. Runtime-owner authority, private
networking, source binding, expiry and custody checks remain unchanged.

For MVP, qualify the applicable on-premises Kubernetes/kind and native
routes. Live Azure and its private runner, environment, authority and
custody provisioning are deferred until post-MVP.
