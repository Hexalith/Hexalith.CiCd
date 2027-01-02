---
name: 'Hexalith.CiCd'
type: architecture-spine
purpose: build-substrate
altitude: feature
paradigm: 'hub-and-spoke desired-state reconciliation (GitOps-style control loop)'
scope: 'CI/CD for the 18 managed Hexalith repos (17 modules + the Builds runtime): generator, delivery, guard, shared CI and release pipelines in Builds, nightly scheduler, duplicate scan, migration'
status: final
created: '2026-11-07'
updated: '2026-12-24'
binds: [CAP-1, CAP-2, CAP-3, CAP-4, CAP-5, CAP-6, CAP-7, CAP-8, CAP-9, CAP-10, CAP-11, CAP-12, CAP-13, CAP-14, CAP-15, CAP-16]
sources:
  - ../tickets/epic-cicd/epic-cicd.md
  - ../tickets/epic-cicd/pipeline-stages.md
  - ../../specs/spec-cicd/enforcement.md
  - ../../specs/spec-cicd/gate-classification.md
  - ../tickets/epic-cicd/module-inventory.md
  - ../tickets/epic-cicd/baseline-and-targets.md
  - ../archive-v6/spec-cicd/stories.yaml
companions:
  - .memlog.md
title: "Architecture Spine — Hexalith.CiCd"
---

# Architecture Spine — Hexalith.CiCd

## Precedence

SPEC-cicd decides *what*: capabilities, success criteria and constraints. This spine decides *how*. `stories.yaml` decides *who* builds each part and in what order. Its order must satisfy the ordering conditions in the ADs, which name conditions, not story numbers. Where the spec or a story's text conflicts with an AD on how something is built, build to the AD and raise the conflict as an architecture or spec update.

## Design Paradigm

**Hub-and-spoke desired-state reconciliation.** Hexalith.CiCd holds the desired state of every module's CI/CD and is the only writer of it into modules. Hexalith.Builds is the shared, module-agnostic runtime, consumed only by exact release tag. It is not a spoke (AD-19). Modules run what is committed in them, and the guard reconciles drift back to the last validated desired state.

| Role | Unit | Lives in |
| --- | --- | --- |
| Desired state (input) | per-module setup file | CiCd `setup/<Repo>.yml` |
| Desired state (output) | rendered owned files + perimeter | CiCd `rendered/<Repo>/…`, `rendered/<Repo>.perimeter.json`; validated copy per module on branch `delivered/<Repo>` |
| Controller | validate + deliver, nightly scheduler, duplicate scan | CiCd `tools/*.py`, `.github/workflows/` |
| Shared runtime | reusable CI and release workflows, composites, guard, perimeter library, local check, schemas, MSBuild props | Builds |
| Spoke (×17) | rendered callers + config, module-owned custom actions, product | each module repo |

## Invariants & Rules

```mermaid
flowchart LR
  subgraph CICD["Hexalith.CiCd (hub)"]
    SETUP["setup/*.yml"] --> RENDER["tools/render.py"] --> RENDERED["rendered/ on main"]
    DELIVER["deliver.yml"]
    DELIVERED["branches delivered/* (one per module)"]
    NIGHTLY["nightly.yml"]
    SCAN["scan.yml (daily)"]
  end
  subgraph BUILDS["Hexalith.Builds (runtime)"]
    BCI["ci.yml (reusable)"]
    BREL["release.yml (reusable)"]
    COMP["Github composites + lib"]
    SCHEMAS["schemas/"]
    PROPS["Props/ and MSBuild props"]
    BOWN["builds-ci.yml, builds-release.yml"]
  end
  subgraph MOD["Module (spoke)"]
    CALLER["rendered ci.yml, release.yml, hexalith-ci.json"]
    ACT[".github/actions/**"]
    PRODUCT["product code, gitlink references/Hexalith.Builds"]
  end
  RENDERED --> DELIVER
  DELIVER -- "advance per passing module" --> DELIVERED
  DELIVER -- "App: apply the render at each ref" --> CALLER
  DELIVER -. "anonymous clone: per-module checks" .-> ACT
  DELIVER -- "perimeter library at the ref's builds-version" --> COMP
  RENDER -- "schemas at builds-version" --> SCHEMAS
  NIGHTLY -- "App: dispatch, publish ready drafts" --> CALLER
  NIGHTLY -- "App: dispatch, publish ready drafts" --> BOWN
  NIGHTLY -- "bump commit" --> RENDERED
  NIGHTLY -- "bump-push: dispatch" --> DELIVER
  NIGHTLY -. "pre-dispatch check, delivered-sha" .-> DELIVERED
  SCAN -. "anonymous clone" .-> ACT
  CALLER -- "uses exact tag" --> BCI
  CALLER -- "uses exact tag" --> BREL
  CALLER -- "uses exact tag: prepare, publish" --> COMP
  CALLER -- "Windows job: literal ./" --> ACT
  PRODUCT -- "gitlink = buildsTag: MSBuild imports" --> PROPS
  BOWN -- "local ./" --> BCI
  BOWN -- "local ./" --> BREL
  BCI -- "$/ same commit" --> COMP
  BREL -- "$/ same commit" --> COMP
  BCI -- "literal ./ hook points" --> ACT
  BREL -- "literal ./ nightly hook" --> ACT
  BCI -- "restore job: owned files except workflows" --> CALLER
  BCI -. "guard: read-only git clone" .-> DELIVERED
  BREL -. "drift check: read-only git clone" .-> DELIVERED
```

These arrows are the allowed dependencies. Builds never names a module, module files never name CiCd, and custom actions never call Builds.

### AD-1 — CI is materialized in the module's commit

- **Binds:** CAP-1, CAP-2, CAP-3, CAP-5, CAP-12
- **Prevents:** a SHA's CI or release result depending on CiCd's state at run time
- **Rule:**
  - A module's CI/CD configuration is the rendered `.github/hexalith-ci.json`: `schema`, `buildsTag`, `solution`, `dapr`, `browsers`, `registry`, `npmWorkspaces`, `dotnetTools`, `codeql`, `tests`, `hooks`, `jobs`, `submodules`, `docs`, `docsSuppressions` and `readmeSamples`.
  - Builds' CI, Builds' release and `check.py` read it from the checkout, through the AD-4 loader.
  - Write each knob explicitly except where the selected contract allows omission. For existing documents, absent `docs` means off, absent `docsSuppressions` means no exceptions and absent `readmeSamples` disables the sample step. Additive native fields `aspire` and `job-timeout-minutes` may be omitted when the selected contract treats omission as disabled Aspire and the configured CI budget.
  - The rendered callers carry only what `uses:` and job structure need: the Builds tag, triggers, permissions, concurrency, `cache-mode`, the secrets passed by name, hosted Windows/macOS jobs (which consume validated `ci` outputs, AD-12), an explicitly selected CI timeout and the publish job with its environment.
  - At run time Builds reads CiCd only for the guard and the release drift check (AD-8, AD-17).

### AD-2 — Builds is module-agnostic

- **Binds:** CAP-1, CAP-2, CAP-5, CAP-15
- **Prevents:** per-module branches in shared CI/CD code that only one module exercises
- **Rule:** Builds' new pipeline code (workflows, composites and scripts) contains no module names, lists or module-specific conditions. All variation comes from `hexalith-ci.json` and the perimeter. The frozen legacy files (AD-20), the package catalog in `Props/` and its validators (AD-11) are outside this rule. Detecting Builds' own repository (AD-19) is not a module condition.

### AD-3 — Setup files are the module registry and the only per-module input

- **Binds:** CAP-4, CAP-9, CAP-13, CAP-16; render, deliver, nightly, duplicate scan
- **Prevents:** divergent module lists; free-form knobs; overrides that silently never apply; one module's state blocking all others; setup values rewriting the YAML they are rendered into
- **Rule:**
  - The managed modules are exactly `setup/*.yml` (file name = repo name), and every CiCd tool enumerates them. `setup/Hexalith.Builds.yml` is rejected (AD-19).
  - A setup file is `hexalith-ci.json` without `schema` and `buildsTag`; a setup file that contains either key fails.
  - The render adds `schema` (the `const` of the schema file at `builds-version`) and `buildsTag` (from `builds-version` only), and writes explicit values using schema defaults and the `codeql` rule below, subject to AD-1 compatibility.
  - Validation checks that rendered `hexalith-ci.json` against Builds' `schemas/hexalith.ci.v<N>.json` at `builds-version`, never the raw setup file. Unknown keys fail.
  - The schema constrains every string a template writes into YAML: hook, job and action names match `^[a-z0-9]+(-[a-z0-9]+)*$`, job names exclude reserved identifiers; hosted/private runners, triggers and matrices follow the selected Builds contract, and paths contain no control character and no `${{`. With `solution: none`, `jobs`, `hooks` and `tests` are empty, and `dapr`, `browsers` and `dotnetTools` are `false`, and `npmWorkspaces` is empty.
  - **Knobs:**
    - `solution`: a repo-relative path, or `none`, which ends CI after the guard and documentation preparation and produces only a GitHub release.
    - For managed rollout, render `docs` (off, warn or fail), `docsSuppressions` (reviewed exceptions or `[]`) and `readmeSamples` (boolean, false unless enabled) through setup. Preserve reviewed modes and exceptions. Reject `readmeSamples: true` with `solution: none`.
    - `dapr`, `browsers`, `registry`; default-disabled `dotnetTools` and `npmWorkspaces` (story 18).
    - Optional `aspire` (requires `dapr`) and native `job-timeout-minutes`, with AD-12's runtime and budget constraints.
    - At the next compatible Builds release, `ciTimeoutMinutes`: an integer from 1 to 360, default 30, materialized in the complete document and forwarded to the existing numeric `job-timeout-minutes` workflow input. Earlier tags retain their own contract and callers (story 23).
    - `codeql`: languages, never `actions`. The default is `[csharp]`, or `[]` with `solution: none`. `[]` skips analysis.
    - `tests.integration`, `tests.exclude`, `hooks`, `jobs`.
  - Adding an optional knob with a schema default is a minor Builds release (AD-10).
  - **Global checks**, which gate every ref advance: render with no diff; schemas; tool tests; actionlint and zizmor over CiCd's workflows and, passed by path, `rendered/*/.github/workflows/*.yml`; `builds-version` names an acceptable tag (AD-10). They are one CiCd script with no secret other than the job's read-only `GITHUB_TOKEN`. Tool tests run only when the candidate differs from every accepted commit outside the prose/receipt and module-input sets (`enforcement.md`, "What a change runs"); the nightly `bump` runs every global check except the tool suites, plus the suites that read `builds-version`. A ref advances only to a commit whose every differing input was covered by its run's checks.
  - **Per-module checks**, which gate only that module's `delivered/<Repo>` ref:
    - with anonymous reads, in every run: the repo is a submodule; every action named by `hooks`, `jobs` or `tests.exclude` exists on the module's live `main`; no job name equals a hook name; every `tests.exclude` target is an enabled hook or job;
    - with the App, in `main` runs only (AD-6), exactly these: the repo is in the App installation; its rulesets' targets, conditions and rules are exactly the AD-21 ones; code-scanning default setup and Dependabot security updates are off; its artifact and log retention is 90 days.

    Every other AD-21 precondition, including the rulesets' bypass actors (which the App can't read), is checked by hand at onboarding, never by delivery.
  - CiCd tools read module content from anonymous shallow clones of the module's live `main`, never from CiCd's submodule checkouts.

### AD-4 — Owned perimeter per module

- **Binds:** CAP-1, CAP-8, CAP-11, CAP-16; render, guard, restore, deliver
- **Prevents:** guard, restore and delivery disagreeing on what is owned or how it is compared; a schema change breaking pinned guards; readers accepting different documents; a broken owned file blocking its own repair; drifting copies of shared tool config; false drift from line endings, sparse clones or glob dialects
- **Rule:**
  - The render emits `rendered/<Repo>.perimeter.json`, validated by `schemas/hexalith.perimeter.v1.json` (Builds public API, document `schema: "hexalith.perimeter.v1"`).
  - **Closed entry kinds:** `whole`, `whole-dir`, `gitlink`, `gitmodules-section`, `json-superset`, `marker-block`, `absent-glob`, `absent-json`, `absent-line`.
  - Partial-entry text is inline. Whole-file content is `rendered/<Repo>/<path>`.
  - **One loader per document.** Builds' `Github/lib/` holds one stdlib loader each for `hexalith-ci.json` and the perimeter. Every reader uses it: CI, the release, the guard, restore, `check.py`, and delivery through its Builds clone.
    - It accepts exactly the `schema` value of the schema file at its own commit, and rejects unknown and missing keys.
    - An unknown `schema` value or entry kind fails with its fixed message.
    - `builds-ci.yml` runs the loaders and the JSON Schemas over the same valid and invalid fixtures.
  - **Repair comes before parsing.**
    - The guard compares the module's owned files with the expected state before anything parses the module's copy.
    - `check.py` compares the `HEAD` gitlink with the checked-out submodule commit first, which needs no JSON.
    - A module copy that can't be read, or that has an unknown `schema`, is drift: the ownership message, then restore.
    - Restore and delivery never parse the module's copy of a whole-file entry. They compare blobs and overwrite. A partial-entry file that can't be parsed is drift, and is rewritten holding only the owned part.
  - **One perimeter library** in Builds compares and applies entries. The guard, restore and delivery all use it, and Builds hard-codes no path list.
    - It enumerates and reads paths from git (the `HEAD` tree or the index), never from the working tree.
    - Globs are git wildmatch on repo-relative paths: `*` stops at `/`, and only `**/` crosses directories.

  | Path | Kind |
  | --- | --- |
  | `.github/workflows/` | `whole-dir`: an unrendered file is drift |
  | `.github/hexalith-ci.json`, `.github/dependabot.yml` | `whole` |
  | `references/Hexalith.Builds` | `gitlink` = `buildsTag`, resolved with `^{}` |
  | the `.gitmodules` section whose `path` is `references/Hexalith.Builds` | `gitmodules-section`: identified by `path`; owns `path` and `url` only, with no `branch` or `update`; keeps the existing section name (default `references/Hexalith.Builds`) and removes any other section with that path |
  | `.claude/settings.json` `permissions.deny` | `json-superset`; every other key is module-owned |
  | `AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md` | `marker-block` between `<!-- hexalith-cicd:begin -->` and `<!-- hexalith-cicd:end -->` |
  | `.releaserc*`, `release.config.*`, `commitlint.config.*`, `.commitlintrc*`, `**/Directory.Build.rsp`, `**/bmad-testarch-ci/**` | `absent-glob` |
  | `release`/`commitlint` keys and `semantic-release`/`@commitlint/*` dependencies in `package.json` | `absent-json` |
  | commitlint in `.husky/commit-msg` | `absent-line` |
  | `.github/actions/**` | module-owned: linted and scanned, never restored |

  - Every entry is judged on blob content read from git.
    - Whole files are compared as blobs. The render writes LF, UTF-8 without BOM, and a final newline.
    - Partial entries are judged semantically after CRLF is normalized to LF, and edited minimally, only when the check fails. A `json-superset`, `marker-block` or `gitmodules-section` entry whose file is missing creates it, holding only the owned part. An `absent-*` entry on a missing file is met.
    - The library writes only to the index, never through the working tree: blobs with `git hash-object -w --path=<path>`, so the module's attributes apply; entries with `git update-index --add --cacheinfo` (mode `160000` for the gitlink); deletions with `git rm --cached --sparse`.
  - semantic-release, its plugins and commitlint, with their config and npm pins, exist only in Builds.

### AD-5 — Rendering is committed with its cause

- **Binds:** CAP-4, CAP-6
- **Prevents:** setup and rendered output drifting apart in CiCd; bot commits racing authors; a render that changes with module state
- **Rule:**
  - `render.py` reads only `setup/`, `templates/`, `builds-version` and Builds at `builds-version`. Templates emit every value through a `tojson` filter, with `StrictUndefined`.
  - Whoever changes `setup/`, `templates/`, `builds-version` or `builds-skip` runs the render and commits the change together with `rendered/`. This includes the nightly bump and every rollback.
  - The global checks re-render and fail on any diff.
  - The only automated CiCd commits are the nightly bump and the keepalive (AD-18).

### AD-6 — One write path into modules

- **Binds:** CAP-4, CAP-6, CAP-8, CAP-11, CAP-16
- **Prevents:** several writers pushing conflicting owned-file states; unvalidated renders reaching modules or the guard; a skipped module receiving its rejected render through the guard or restore; stale renders written back after a race or a re-run; drift persisting in a skipped module or while CiCd `main` is broken; validate-only runs cancelling deliveries
- **Rule:**
  - CiCd `deliver.yml` is the only writer of owned files into modules. The one exception is the AD-8 restore job.
  - Opt-in managed producer preparation takes active catalog authority from the exact accepted delivered Builds release. The actual released Platform identity, its tool range and its historical catalog pin remain separately verified provenance. A caller-authored receipt grants no acceptance: the existing fixed anonymous delivered-state transport and successful perimeter comparison authenticate it. Candidate qualification is a distinct local-only authority and is rejected by production entry points.
  - `deliver.yml` is a top-level workflow with two jobs:
    - `validate`, with no secrets: it first classifies the change against the PR base or the accepted `delivered/*` commits, reading only CiCd. It then runs the global checks and the anonymous per-module checks that class requires (AD-3). It outputs one JSON object: the global-check verdict and the names of the modules that passed. It outputs the scope separately, because the immutable bootstrap accepts only those two keys.
    - `deliver`, on `main` only, after `validate` whatever its result, except on a push whose scope is `none`, in environment `cicd-app` (AD-7). A missing scope counts as full. It treats a missing `validate` output as a failed global check, and accepts only module names in `setup/*.yml`.
  - **Triggers:** push to `main`, `pull_request`, hourly at minute 47, manual dispatch.
  - **Concurrency:** runs on `main` use the group `deliver` and are never cancelled. Other runs use `deliver-validate-<ref>` and cancel in progress.
  - **The `deliver` job:**
    1. Run the App per-module checks (AD-3).
    2. If the global checks passed, then for each module that passes all its checks, advance CiCd branch `delivered/<Repo>` to the validated commit with an App token holding Contents and Workflows write on CiCd, provided that commit equals or descends from the ref. Otherwise report "superseded by `<sha>`". A ref never moves backwards, and a module that fails its checks keeps its ref.
    3. For every module that has a `delivered/<Repo>` ref, passing or not, take a shallow sparse clone of the module's live `main` and apply the render at that ref (perimeter and files) with Builds' perimeter library. Before cloning Builds at that ref's `builds-version`, confirm once per tag per run, with authenticated stdlib API reads that use an App token the job already holds, that it is an acceptable tag (AD-10), and check the clone's commit against the tag.
    4. If there is no diff, push nothing. Otherwise push one `build(cicd): …` commit with an App token.
    5. If the push is not a fast-forward, re-fetch and re-apply (at most 3 times). Never rebase, never force-push.
  - When the run's global checks failed, steps 1 and 2 are skipped, and steps 3–5 run with `tools/` taken from the newest commit that a `delivered/*` ref on `main` points to, never from the run's commit.
  - The `deliver` job uploads the artifact `hexalith-delivery` (one `delivery.json`): per module, the ref commit and the pushed module commit, or `unchanged`, `superseded` or `failed`.
  - A module with no ref yet gets nothing. A ref whose commit is not an ancestor of CiCd `main` fails the run, naming it; it is not applied, and its commit is never the `tools/` source. A failed global check, a module that fails its checks, or a failed push is reported, and the run fails.
  - Delivery starts only once `builds-version` names a tag that ships the perimeter schema and library (AD-10).
  - Once `nightly.yml` has run at least once, the hourly run also fails if the last `nightly.yml` run is more than 26 hours old.

### AD-7 — Credentials

- **Binds:** CAP-7, CAP-8, CAP-12, CAP-13; every CiCd workflow
- **Prevents:** unattended paths dying on token expiry; module runs or agents holding cross-repo write power; agents bypassing CiCd through its own repos; the App key or the publish credentials being reachable from a branch or from third-party code
- **Rule:**
  - **The App.** The Hexalith organization installs `hexalith-cicd` with **All repositories** access, covering current and future organization repositories. The App has Contents, Workflows and Actions write, and Administration, Metadata and Code scanning alerts read. Every workflow token explicitly scopes its owner, repository set and required permissions to the reviewed job. The committed setup registry, accepted delivery refs and fixed migration profiles bound automation targets, with CiCd and Builds targeted by their named jobs. The maintainer checks preconditions outside the App's read access at onboarding (AD-21).
  - **The key.** It exists only as a secret of the CiCd environment `cicd-app`. The standing consumers are `deliver.yml` (`deliver`) and `nightly.yml` (`dispatch`, `wait`, `publish-ready` and `delivery-wait`). The delivery job also carries the manual Projects G-6 catalog route. Five additional manual migration workflows reference the key. The [migration inventory](../sprint-change-proposal-2026-11-19/sprint-change-proposal-2026-11-19.md#app-key-inventory) identifies each job, owner role, repository selection, requested permissions and retirement decision. Review changes to any of these jobs, token steps or target selections against this boundary.
    - The [reviewed App inventory](../../../docs/cicd-app-inventory.md) names all seven workflows, ten privileged jobs and 76 mint steps. `tools/check_app_inventory.py` enforces `tools/app-workflow-policy.json` as an offline global check: environment and key discovery are independent; job conditions, token identities, every permission/input, manual profiles and matrix/selector context are bound. Trusted controller hashes preserve the dynamic repository bounds; expressions alone do not establish their runtime target set.
    - On 2026-11-22 at 17:07–17:08 UTC, hosted readback verified the active installation's `all` mode, effective grants, environment client-ID binding and sole deployment branch `main`. The inventory preserves the earlier selected-mode observation and HTTP 403, story 11's historical `Hexalith.Docs` exception, the visibility diagnostic's inline non-isolated Python discrepancy and the optional proposal token's ungranted Pull requests write request. Each migration route/profile is retained until the corresponding owner explicitly confirms its documented retirement condition. [Hosted inventory](../../../docs/cicd-app-inventory.md#hosted-observations-on-22-november-2026)
    - A job in `cicd-app` runs only stdlib Python (`python3 -I`) from CiCd's `tools/` and from Builds at an acceptable tag, git, and SHA-pinned actions, and parses only JSON. Render, validation, tests, linting and the scan run in jobs with no secrets.
    - Each job mints its own tokens with `actions/create-github-app-token`, passing `owner`, `repositories` and `permission-*` for each use. No token is used more than 50 minutes after it was minted. A job re-mints by running that action again as its own step (no CiCd script signs the App JWT), so a long wait alternates mint and poll steps.
    - The key is reachable by every CiCd Contents writer and every creator of an acceptable Builds tag: the org owners, CiCd-agent sessions and the CiCd App. A holder of the key could mint a token with the installation's grants across the organization. This is accepted under the careless-agent model. It never enters a module.
  - **Environments.** `cicd-app` and each repo's `hexalith-release` have one protection rule: deployment branch `main`, with no required reviewers and no wait timer.
  - **Sonar qualification in Builds (Secretless OIDC).** For `Hexalith.Builds` qualification only, after AD-21 verification, admit SonarQube Cloud Secretless Analysis (GitHub Actions OIDC) via SHA-pinned `SonarSource/sonarqube-auth-action` (`export-env: false`) strictly inside the isolated `sonar.yml` reusable workflow on trusted `push` to `main`. Do not provision static Sonar tokens and keep legacy `SONAR_TOKEN` retired. Grant `id-token: write` only to the `sonar` job (never `ci`, `restore`, or custom hooks), never attach `hexalith-release` or `cicd-app`, and never grant `sonar` publish or delivery authority. Keep ephemeral Sonar credentials out of the product runner, setup, downloaded code, hooks, reports, logs and artifacts. NuGet Trusted Publishing remains bound exclusively to `release.yml` / `builds-release.yml` + environment `hexalith-release`. Managed rollout stays withheld until Builds proves the shared scanner and Docs updates its verifier.
  - **Publish credentials.** Each managed repo's `hexalith-release` holds that module's own registry push pair, a Zot identity that can push only that module's repositories and is distinct from the legacy `HEXALITH_ZOT_*`. Only the publish job references it. After adoption, a module's only nuget.org Trusted Publishing policy is for `release.yml`, names `hexalith-release` and is scoped to the module's package-ID prefix (Builds from its rewrite, AD-19).
  - **Untrusted content in write jobs.** In `cicd-app` and restore jobs, git runs with no submodule recursion, `GIT_LFS_SKIP_SMUDGE=1` and `core.hooksPath=/dev/null`, and receives tokens only as a header scoped to `https://github.com/`. Artifacts and module JSON are read in memory with a size cap, never extracted. Each module is processed in isolation: one module's failure is reported without stopping the others.
  - **Module agents.** A fine-grained token on module repos only, with Contents and Pull requests write. It has no Workflows, Administration, Actions, Variables or Secrets write. Module agents start each branch from current `main`.
  - **CiCd agents.** A fine-grained token on Builds and CiCd only, with Contents, Workflows and Actions write, for interactive sessions only.
  - **App-based agents.** `claude`, `cursor` and `semgrep-app` are installed on no managed repo. `chatgpt-codex-connector` is installed only on the modules where it is used, never on CiCd or Builds; there it holds Workflows write that the org cannot remove. It can publish its own module's packages and containers through an edited workflow on `main`; this is accepted, limited to that module by the per-module scoping. The guard, nightly's pre-dispatch check (AD-18), the release drift check (AD-17) and hourly delivery repair the files.
  - Nothing unattended uses a personal token, and agent sessions never run with the maintainer's personal `gh` login. The one exception is a read-only GET that the user explicitly authorizes in an interactive session; it selects the maintainer's `gh` profile for that command only, with `GH_TOKEN` and `GITHUB_TOKEN` unset, and never becomes the session default.

### AD-8 — Guard and restore

- **Binds:** CAP-7, CAP-8, CAP-9, CAP-11, CAP-14
- **Prevents:** the guard enforcing an unvalidated render; custom actions holding write tokens or calling Builds; restore loops; restore splitting the lockstep set; module-owned audit or gate bypasses; module code or module config steering the guard or restore
- **Rule:**
  - The guard is stage 1 of every CI run. It reads the perimeter and expected files by anonymous shallow sparse git clone of its own module's CiCd branch `delivered/<Repo>`, never `main`, `raw.githubusercontent.com` or the REST contents API.
  - **It checks:**
    - the AD-4 perimeter;
    - that every enabled hook and job action exists, at the workspace root;
    - the custom-action deny list (`enforcement.md`), over every `action.yml` and `action.yaml` under `.github/actions/**`: each has `runs.using: composite`; each `uses:` names a directory under `.github/actions/` or a third-party action at a full commit SHA, never `Hexalith/Hexalith.Builds`. Any other local action path fails;
    - the audit lint, over every tracked file whose root element is an MSBuild `<Project>`, whatever its extension, plus `*.rsp` and NuGet config files matched case-insensitively: no NU1900, NU1903, NU1904 or NU1905 in a `NoWarn` element (under any parent) or attribute, no `NuGetAuditSuppress`, no `MSBuildWarningsAsMessages`, no `TreatAsLocalProperty` naming a `NuGetAudit*` property, no `auditSources`, and no `TestingPlatformCommandLineArguments` or `VSTestTestCaseFilter`;
    - for managed modules, require revision-specific maintainer approval for every commit that changes an agent entry point or dev container. Only the module's accepted CiCd delivery can supply [the approval record](../../../docs/documentation-checks.md#approve-a-protected-change). This check grants no write access to foreign content.
    - reject numbered story, epic, FR, NFR, UJ and SM identifiers in commit scopes and subjects and in PR titles. Preserve the full-message ban on workflow skip markers and trailers.
    - commitlint (PR: base..head; push: before..after; dispatch: `HEAD`), run with `--config` from the guard's own action path. Commitlint is part of the guard composite; the reusable `ci.yml` has no other commitlint step.
  - A missing ref or perimeter fails the guard.
  - **PR:** fail with the diff and the ownership message.
  - **Push to `main`:** fail the same way. A separate `restore` job (`GITHUB_TOKEN`: `contents: write`, `actions: write`) applies the perimeter in one commit, then dispatches `ci.yml` on `main`.
    - It runs only Builds code at the workflow's own commit, with `python3 -I`. It recomputes the expected state from `delivered/<Repo>` and takes nothing from the CI job except its drift flag. It never runs when `module-root` is set.
    - It skips `.github/workflows/**`. It writes the gitlink and the `.gitmodules` section only when the perimeter's tag equals the running workflow's tag, and `hexalith-ci.json` only when, in addition, the module's `.github/workflows/` already equals the delivered render. The running tag comes from the workflow's own ref (`job.workflow_ref`), never from the module's `hexalith-ci.json`.
    - On a non-fast-forward it stops; the newer commit's own CI takes over.
  - **`workflow_dispatch`:** check only, never restore.
  - What restore skips waits for the next delivery, at most one hour later (AD-6 re-applies every delivered module).
  - The CI build job has `contents: read`.

### AD-9 — Builds code runs from the workflow's own commit

- **Binds:** CAP-1, CAP-3, CAP-6, CAP-8
- **Prevents:** a re-pinned Builds pointer running an older guard that approves its own downgrade; two Builds versions in one run
- **Rule:**
  - Builds reusable workflows reference their own composites with `$/…`, and scripts resolve via `GITHUB_ACTION_PATH`.
  - Callers reference Builds composites (`prepare`, `publish`) at the same exact tag as the workflows.
  - The module's `references/Hexalith.Builds` is data only: MSBuild props and the local check.
  - Fallback if `$/` fails: Builds checks itself out at `job.workflow_sha`, the commit of the running reusable workflow.

### AD-10 — Builds versioning and lockstep

- **Binds:** CAP-5, CAP-6, CAP-15, CAP-16
- **Prevents:** modules on different Builds versions; auto-bumps to an interface the render doesn't match; rollbacks undone overnight; central package changes that never release; waivers spread across modules; an unvetted tag reaching every module; a minor breaking custom actions or module imports
- **Rule:**
  - **Public API (semver).** Builds' public API is:
    - nullable `moduleManifest` and `windowsCheckout`, validated CI preparation outputs and the `prepare-managed-build`/`prepare-qualified-build` runtime-free producer commands are additive minor interfaces. Omitted/null defaults retain legacy behavior; existing source/package producer modes and absent-authority serialized hashes remain unchanged. The mapping binds active managed catalog authority and truthful Platform provenance independently.
    - `Hexalith/Hexalith.Builds/.github/workflows/sonar.yml` (`workflow_call` inputs, outputs, and caller permissions) is a minor additive Builds public API for isolated SonarQube Cloud Secretless OIDC analysis (Builds qualification scope only; managed rollout deferred). Leave `ci.yml` caller permissions unchanged so nightly `bump-push` (AD-18) is unaffected;
    - the reusable workflows' `workflow_call` inputs, secrets and outputs (including `ci.yml`'s `solution` output, `release.yml`'s `delivered-sha` input and `sonar.yml`'s interface), and the caller permissions they require;
    - the `prepare` and `publish` composite interfaces;
    - the AD-14 hook and job contract: hook names, the action path, the inputs and environment passed, and the workspace guarantees;
    - `schemas/hexalith.ci.v1.json`, `schemas/hexalith.perimeter.v1.json` and `schemas/hexalith.release-outcome.v1.json`;
    - the `check.py` command line;
    - the MSBuild property names Builds reads or passes (`UseHexalithProjectReferences`, which modules define, and `HexalithPublishContainer`), the MSBuild files modules import (`Hexalith.Build.props`, `Hexalith.Package.props`, `Props/Directory.Packages.props`) and the `PackageVersion` set. Removing or renaming any of them is a major.

    The test-only inputs `module-root` and `expected-source` are outside it. The global checks validate rendered callers, `hexalith-ci.json` and perimeters against `builds-version`.
  - **API check.** `builds-ci.yml` compares the public API with the last release tag: `workflow_call` inputs, secrets and outputs; composite inputs; schema files; imported MSBuild files; the `PackageVersion` set. It fails a change that removes or renames any of them unless its commits carry a breaking-change marker.
  - **Schema versions.**
    - Each Builds tag ships at most one version of each of those three schemas. Adding a schema that no earlier tag shipped is a minor.
    - `hexalith.ci` may gain an optional knob in a minor.
    - A new perimeter entry kind or field, or any removal or change of meaning in any of the three, is `v<N+1>` and a Builds major.
    - The render and validation take the schema file name and `schema` value from Builds at `builds-version`.
  - **Lockstep.** Modules reference Builds only by exact release tag, in callers, `hexalith-ci.json` and the gitlink, all moved together by delivery.
  - **Acceptable tag.** A Builds tag is acceptable only if its GitHub release is published and immutable, authored by `github-actions[bot]`, and its commit is an ancestor of Builds `main`.
  - **Auto-bump.** The nightly auto-bump moves `builds-version` to the newest acceptable tag in the current major that is not in `builds-skip`.
    - A new major is adopted by one CiCd commit that changes `builds-version`, `templates/` and `setup/` together.
    - A rollback sets `builds-version` to the older tag, adds the bad tag to `builds-skip`, and removes setup keys that the older schema lacks. A rollback across a major reverts that major's adoption commit.
  - **Release rules.**
    - Builds releases on every commit type except `docs`, `test` and `style`, and has no prerelease channel.
    - In modules, `feat`, `fix` (including `fix(deps)`) and `perf` release. The exact `docs(readme)` type and scope select a patch for an eligible package README update. Other documentation changes, `build`, `ci` and `build(deps)` select no release. Feature and breaking increments keep precedence. Require module owner approval before requesting a republish and apply every AD-16 and AD-17 gate.
  - **Audit waivers.** NuGet audit waivers (`NuGetAuditSuppress`) exist only in Builds `Props/`, and only CiCd agents change them.
  - **Dependabot.** Module `dependabot.yml` never enables `github-actions` or `gitsubmodule`, and uses the prefix `build(deps)`.

### AD-11 — One language, scripts only

- **Binds:** all Builds and CiCd logic; CAP-3
- **Prevents:** logic spread across languages; untested inline YAML logic; CI and the local check running different code; floating or tampered tools
- **Rule:**
  - All logic is Python ≥ 3.12. Builds' own CI runs the script tests on 3.12 (`actions/setup-python`) and on the runner's `python3`.
  - Builds runtime scripts use the standard library only.
  - CiCd tools that run in a `cicd-app` job, or that push, use the standard library only and run with `python3 -I`. The other CiCd tools (render, validation, scan) declare PEP 723 inline dependencies, are locked with `uv lock --script` (the lock files are committed), and run with `uv run --locked`.
  - Third-party tools are called from scripts and pinned by version and integrity, in Builds or CiCd:
    - npm tools through a committed lockfile, `npm ci --ignore-scripts`, then `npm audit signatures`;
    - binaries that a Builds or CiCd script downloads itself, through a SHA-256 it checks before use. Tool-managed downloads (Playwright browsers, the Dapr runtime) are pinned by the tool's version.
    - the OCI publisher runs the official Skopeo container distribution at the version/image digest and upstream source commit pinned in Builds `Tools/spikes/publish-tools.json`; it verifies the exact reported version/source before copy.
  - Windows `prepare` consumes only validated CI outputs to select behavior; it never loads the module CI document. Opt-in protected checkout and producer preparation may use the runner's existing native Python 3.12+ for duplicate-safe byte/metadata handling. It installs no Python or product environment. Null callers retain the existing checkout and PowerShell build path.
  - A workflow `run:` step only invokes a script, except for one-liners. Expressions never appear inside `run:`; values reach scripts through `env:`.
  - Custom actions are module-owned and not bound by this rule.
  - The `Props/` catalog validators in Builds' `Tools/` are product checks, as in AD-2's `Props/` exception. Each is classified with the gate rule (`gate-classification.md`); the ones kept run in `builds-ci.yml` in their current language.

### AD-12 — CI job shape

- **Binds:** CAP-2, CAP-5, CAP-10, CAP-14
- **Prevents:** late failure reporting; hooks or integration tests running after a unit or sample failure; environment setup duplicated in custom actions; CI and the local check building differently; advisories turning CI red; a second reader of `hexalith-ci.json` on Windows
- **Rule:**
  - Product CI remains one job, in this order:
    1. Guard, which includes commitlint. Then validate configuration in prepare and run the enabled offline documentation check before restore. Managed modules use the module profile. Own CI and standalone callers use their committed `.github/hexalith-docs.json`. Stop on configuration errors or blocking findings.
    2. Restore, then a Release build in package mode without audit: `-warnaserror -p:UseHexalithProjectReferences=false -p:NuGetAudit=false`, plus the restore settings of the SDK convention.
       With `moduleManifest`, guard/configuration/direct identities and SDK setup precede one managed preparation, which runs before all project evaluation. A private revision-bound receipt and byte inventory keep that same producer workspace alive through every later job step. Local checking uses one scoped lifetime without fetch/init; release prepares before publication discovery and retains its audited flags and release import targets.
    3. Unit tests, project by project, stopping at the first failing project (AD-13). An explicit `tests.reports.coverage.collector: coverlet-mtp` passes only typed instrumentation filters to selected complete projects during their normal unit or integration stage. It admits exactly one fresh Cobertura report per invocation, normalizes it before the existing digest/aggregation/artifact path, and leaves product thresholds and coverage scope unchanged.
       An optional `tests.debugSource` adds one hosted Linux qualification after those ordinary tests pass. It checks out the same committed source in an isolated directory and initializes only the declared direct gitlinks, including the source-only list, at their committed identities. It admits one complete Microsoft.Testing.Platform project in SDK 11.0.100 Debug/source mode. The shared stage verifies evaluated project edges and NuGet restore identities, including actual source selection. It never uses an ambient, nested, sibling or ancestor checkout and never exports Debug build outputs or changes ordinary Release/package or audited publication.
       Finish stage 3 with one native README sample step when `readmeSamples` is true. After units and any hosted Debug/source qualification succeed, the unit composite runs `--phase samples` once. Require saved successful unit state for the same module root and configuration. Pack stage-2 Release outputs without rebuilding or restoring. Run the packaged examples in isolated SDK 11 consumers targeting only `net11.0`. Any failure blocks stage 4 even with `docs: warn` or `off`. See the [approved amendment of 24 December 2026](../../../docs/ad-12-native-readme-samples.md) for archive, restore, provenance and output checks.
    4. Builds environment setup, run once:
       - Dapr if `dapr`, at the one Dapr version pinned in Builds;
       - browsers if `browsers`, or if stage 4 holds an E2E project;
       - registry login if `registry`, with the pull-only pair.
       - opt-in `prerequisites.rollout` on hosted Linux x64 verifies kind, kubectl and the catalog Dapr CLI for product rollout, checks Docker, PowerShell 7.5 or later, curl and OpenSSL, and pre-pulls the exact declared node, SQL and runtime images. Standalone Dapr remains a separate opt-in. The shared stage never initializes a cluster.
       - opt-in `preparedOci` maps committed solution projects to private image IDs. It preserves the Linux runtime ABI, publishes locally once per architecture into a verified amd64/arm64 OCI graph, and derives requested Docker-loadable amd64 views from the same unmodified image config and layers. An independently digested receipt binds outputs, tools and image identities to the exact source, run, attempt and job and is revalidated at the hook boundary. Independent `prepare` and nightly jobs do not recreate these CI inputs.
       - the trusted Linux amd64 Aspire CLI and its verified embedded DCP/dashboard bundle, native prerequisites, namespace probe and pinned private Python tooling if `aspire`; this requires `dapr`. Exact Core/ASP.NET runtime selection is checked before hooks. Namespace configuration is bounded and allowed only on disposable GitHub-hosted runners.

       Then hook `after-unit-tests`, then integration tests project by project, then hook `after-integration-tests`.
  - **Builds qualification only (AD-19).** Keep the `ci` job unchanged (all four product stages in one job, unchanged caller permissions and product gates). Add an isolated post-CI `sonar` job calling reusable `sonar.yml` (`needs: dotnet` in `builds-ci.yml`; opt-in `needs: ci` in managed `ci.yml` deferred to rollout), gated strictly to trusted `push` on `refs/heads/main` in the upstream repository—excluding the sample invocation, forks, pull requests and `workflow_dispatch` runs before OIDC auth executes. Require the AD-21-verified project, match the product job's `source-sha` and push SHA, and require pinned `dotnet-sonarscanner`, verified Cobertura coverage, zero hooks (no custom actions or executable build-artifact content), and same-SHA retry deduplication so retries never submit a duplicate analysis for the same project and revision. Report a completed red quality gate with exit 0 (recording the CI run, completed analysis URL, project, revision, quality gate and measured coverage together without blocking documentation qualification), and fail closed on OIDC/scanner error, Compute Engine failure, project mismatch, missing coverage or timeout—preserving AD-16's green-CI release gate and all existing product checks.
  - The environment setup is one Builds composite. CI stage 4 and `prepare` on Linux use it.
  - `solution: none` stops after stage 1 and documentation preparation. It never restores, builds or runs samples.
  - For a module with a solution, shared CI initializes `references/Hexalith.Builds` and the additional direct gitlinks listed in `submodules` at their recorded commits. The root `.gitmodules` and Git index must identify each path. Initialization is non-recursive. Builds itself uses its own checkout and initializes only its configured direct gitlinks.
  - The reusable `ci.yml` passes Windows preparation a `submodules` output containing the initialized paths as a JSON array. For a consumer with a solution, the first path is `references/Hexalith.Builds`. For `solution: none`, the array is empty.
  - No CodeQL runs on a push or PR.
  - The module `ci.yml` triggers on `push` to `main`, `pull_request` and `workflow_dispatch`.
  - A custom action that needs browsers or Dapr is a hook with that knob on. Locked npm workspaces and exact local .NET tools are optional generic preparation knobs, run once after successful stage 3 and once in a separate nightly-hook job; hooks reuse Release/package outputs (story 18).
  - Validated custom `jobs` use hosted Linux, Windows or macOS runners, with optional bounded matrices and dependencies. Existing minimal Windows/macOS jobs retain their `windows-<name>` IDs; extended jobs use the selected runner and fresh shared preparation followed by the literal module action. `ci` jobs depend on ordinary CI; `manual` and `nightly` jobs belong to the separate owned `qualification.yml` workflow. The selected immutable Builds contract defines the available fields and platform preparation outputs.
  - Windows preparation preserves the native protected-checkout and module-authority contract. Hosted Linux preparation applies the validated shared environment; private Linux uses `environment: preserve` to build once while retaining owner-provisioned fixture runtimes. Optional `additionalSdkVersion` forwards the existing shared SDK input and never delegates SDK installation to module actions.
  - Optional `windowsCheckout` binds exact immutable archive tree IDs. Validated CI outputs also carry `global-json`, `module-manifest`, `module-authority`, `windows-checkout` and `source-revision`. The remote composite validates complete Git metadata, native ordinal path collisions and a protected temporary index for the materialized complement, computes a cone sparse-index checkout, and verifies exact tree/index identities. It never disables NTFS protection or expands the complete native index. Required direct gitlinks use contained separate exact checkouts, with no recursive or parent-helper initialization.

  - **Approved manual qualification (2026-11-16).** The generic qualification workflow uses explicit `job` selection on main, a designated private runner group/labels, approval environment and bounded timeout. Its default `nightly` choice never selects manual Azure qualification. Every selected private lane waits for fresh shared `qualification-ci` at the dispatch SHA. Builds `prepare` receives its successful `source-sha` and the dispatch `authority-sha256` in preservation mode. Only the product action receives literal configured secrets and `HEXALITH_AUTHORITY_SHA256`/`HEXALITH_SOURCE_SHA`; ordinary CI and release receive no Azure authority. Both mapped secrets and the compatible secret-name list plus `preparation: build-only` use this same model. Missing authority or prerequisites fail. Optional `ciTimeoutMinutes` keeps the selected contract's timeout/default and native-override precedence.
  - **EventStore toolchain boundary (resolved at `v6.17.3`, 2026-12-12).** Earlier `v6.13.0` restricted `additionalSdkVersion` to `.NET 11`, blocking registration while EventStore retained `.NET 10` consumer checks. `Hexalith.Builds` `v6.17.3` (`790220851f5af95b5f1ec659bb05fb5636d518f2`) supports `additionalSdkVersion: '10.0.404'` alongside `.NET 11` and resolves the `NU1903` audit baseline. EventStore is registered in `setup/Hexalith.EventStore.yml` and adopted via delivery (`delivered/Hexalith.EventStore` at `03f7174f38cd89f3fa656ad72235ddd9765f16ec`), expiring its pre-adoption bootstrap exception; ordinary module `check.py` is mandatory.

### AD-13 — Test-stage classification

- **Binds:** CAP-2, CAP-3, CAP-10
- **Prevents:** silent test loss; gate erosion through module-owned skips; CI and the local check classifying differently
- **Rule:**
  - Test projects are the projects in `solution` whose MSBuild `IsTestProject` is `true`. There is never a file glob.
  - A project is identified by its repo-relative `.csproj` path, with forward slashes.
  - Default stage: a name ending in `IntegrationTests`, `Integration.Tests` or `AppHost.Tests`, or containing `E2E`, goes to stage 4. Everything else goes to stage 3.
  - The only overrides are `tests.integration` and `tests.exclude` (project → enabled hook or job). There is no plain skip.
  - Projects run in ordinal path order within a stage, each with `dotnet test --project <path>` when `global.json` selects Microsoft.Testing.Platform, positionally otherwise.
  - One classifier in Builds serves CI and the local check.
  - Explicit `tests.minimumExpectedTests` maps discovered, nonexcluded project paths
    to positive integer floors; `tests.failSkips` rejects skips. Renderer defaults
    are `{}` and `false`, while tagged readers require both fields. The shared
    executor supports this policy on Microsoft.Testing.Platform with xUnit and
    rejects unsupported runners/frameworks before any tests run. Each project's
    tests finish before a failure stops its successor; no suite is run twice.

### AD-14 — Custom-action contract

- **Binds:** CAP-5, CAP-9, CAP-10
- **Prevents:** custom actions growing into a second pipeline; hooks with divergent shapes, permissions or secrets; two Builds versions in one run; a secret reaching every test in the CI job
- **Rule:**
  - Custom actions are composite only, at `.github/actions/<hook-name or job-name>/action.yml`, and always resolve from the workspace root.
  - The hooks are exactly `after-unit-tests`, `after-integration-tests` and `nightly`, with one action per hook point. That action may call local sub-actions.
  - An action may use any language. A hook action assumes a restored, Release-built workspace with the Builds environment set up; a Windows or macOS job's action assumes a restored, Release-built workspace only. No action rebuilds the module or calls Builds. Product-owned fixtures may provision isolated pinned runtimes/backends and fixture-consumer projects; they preserve shared infrastructure and reuse current-module Release outputs. Module-owned isolated launchers retain product audit/provenance checks, diagnostics and bounded cleanup.
  - It gets a read-only token. Every secret its job references is readable by all of that job's steps, so the CI job and `nightly-hook` hold only the pull-only registry pair. Private-service secrets go only to the approved manual qualification job (AD-12), passed explicitly by name; ordinary hooks and nightly receive no Azure authority.
  - Never pass `id-token: write` or Sonar credentials (ephemeral or static) to any custom action or hook, and forbid custom actions and hooks from invoking Sonar scanners or calling `sonar.yml`. The isolated `sonar` job runs zero hooks and executes no custom action or executable supplied through a build artifact. Verify these boundaries before distributing the shared caller.
  - Directories that are not enabled stay dormant: linted and scanned, never run.
  - Failure means a failed step. Actions may retain native product reports and bounded fixture diagnostics; story/agent/workflow governance evidence is not a product gate.
  - An enrolled hosted CI hook may consume verified private rollout inputs and prepared OCI/Docker archives produced by AD-12. Actions own cluster initialization, product health/persistence/recovery checks, coverage thresholds and assembly/file validation, product reports, and cluster cleanup. Actions must not rebuild, replace, install, republish, or substitute the prepared inputs. The prepared OCI version is a private test tag, not a release or publish permission.
  - EventStore's ordinary unit hook runs offline Azure authority-schema, payload and invariant checks on shared Release outputs, without Azure authority. Its other hooks retain historical package, native and broker fixture checks. Only the explicit manual job receives the exact source SHA, authority digest and two named Azure secrets. Run and provision that job only post-MVP under separate owner authority.

### AD-15 — Local check mirrors CI stages 1–3

- **Binds:** CAP-3
- **Prevents:** a local pass followed by a CI fail on the same commit
- **Rule:**
  - `python3 references/Hexalith.Builds/check.py` first compares the `HEAD` gitlink with the checked-out submodule commit, without reading any JSON.
  - It then reads `.github/hexalith-ci.json` through the AD-4 loader and checks that both equal `buildsTag`. A missing `buildsTag` fails.
  - It then runs the same guard (commitlint over `origin/main..HEAD`), the same enabled offline documentation check, build flags, classified unit tests and optional README sample executor as CI. Hosted Debug/source qualification stays in CI.
  - Hooks never run locally. There is no pre-push hook.

### AD-16 — The release SHA and its green CI

- **Binds:** CAP-12, CAP-13
- **Prevents:** releasing an untested commit; release and CI disagreeing about "green"; gates vouching for a different commit than the one shipped; pushes during the night changing what is released; a hand-made draft or tag steering a release
- **Rule:**
  - The `resolve` job of the reusable release fails unless `github.ref` is `refs/heads/main`. It resolves the release SHA once: the SHA of the marked draft if one exists (complete mode), otherwise `github.sha` of the dispatched run (create mode). It is never re-resolved, and more than one marked draft fails the run.
  - **Marked draft.** A draft is marked only if:
    - it was authored by `github-actions[bot]`;
    - its `target_commitish` equals its `hexalith-release:` trailer, and that SHA is an ancestor of `main`;
    - its `tag_name` is `v<semver>`, above the last `v*` tag other than its own `tag_name` reachable from that SHA.

    Every other draft is unmarked and never touched, except that a draft authored by `github-actions[bot]` whose body carries a `hexalith-release:` trailer but fails this test fails `resolve`, naming it.
  - **The last `v*` tag reachable from a SHA** is the highest `v<semver>` without a prerelease among the tags whose commit is an ancestor of that SHA. One Builds stdlib function computes it; `draft` outputs it as `last-tag`, `publish` takes it from there and nightly from `outcome.json`, and both re-check only ancestry. With no reachable `v*` tag, `version` ranges over the whole history and the only accepted version is `1.0.0`.
  - In create mode every gate and the build use the release SHA. In complete mode the gates ran in the run that created the draft (AD-17). `codeql` and `nightly-hook` always run at `github.sha`.
  - **Green CI** (create mode). The release reads, from the Actions API, the latest run of `ci.yml` for the release SHA with event `push` or `workflow_dispatch`. Only Builds passes another `ci-workflow` (`builds-ci.yml`); any other value fails.
    - Conclusion `success`: continue.
    - Anything else, or no run: fail with "main is red, nothing released".
    - In progress: wait up to 30 minutes, then decide.

### AD-17 — Release state machine

- **Binds:** CAP-12, CAP-13, CAP-14, CAP-16
- **Prevents:** partial releases needing recovery workflows; a version republished from different content; a stale draft blocking a module's releases; a release refused by GitHub or captured by a stray tag; a drifted caller shipping; module-owned audit bypasses; nuget.org rejecting logins from the shared workflow; module or third-party code holding write tokens, publish credentials or the outputs `publish` trusts; a poisoned cache reaching a package; an outcome that no job writes or two jobs write
- **Rule:**
  - **Module `release.yml`** (rendered, `workflow_dispatch` only, `cache-mode: none`) has two jobs:
    - `release`: `uses:` Builds' reusable `release.yml`, passing `delivered-sha` and the registry pull pair.
    - `publish`: `needs: release`, runs only if `publish == 'true'`, in environment `hexalith-release`, with `id-token: write`, `contents: write` and `actions: read`. Its one step is `uses: Hexalith/Hexalith.Builds/Github/publish@<tag>`.
  - **Reusable `release.yml`** (`cache-mode: none`). Every job declares `permissions:`, and the caller's `release` job grants their union (AD-10 caller permissions). The jobs that run module or third-party code (`codeql`, `nightly-hook`, `version`, `build`) get `contents: read`, no secret except `nightly-hook`'s pull pair, and `persist-credentials: false`.
    1. **`resolve`** (stdlib only; `contents: write`, which listing drafts needs, and `actions: read`):
       1. Resolve the release SHA and the mode (AD-16).
       2. Create mode: run the AD-4 perimeter comparison (the drift check only) on the release SHA against `delivered-sha`. The input is accepted only if it is the live `delivered/<Repo>` commit or one of its ancestors, fetched by branch, never by bare SHA; the live ref is used when it is absent. Drift fails red.
       3. Kill switch. `HEXALITH_RELEASE_PUBLISH_ENABLED` exactly `false` ends the run with "publishing disabled", creating or completing nothing. Exactly `true` continues. Any other value, including unset, fails red.
       4. Create mode: green CI (AD-16).
    2. **`codeql`** (a matrix over the `codeql` languages) and **`nightly-hook`** (AD-18) run at `github.sha`, whatever the kill switch says. The jobs below run only when `resolve` succeeded with the kill switch `true`, and `codeql` and `nightly-hook` each succeeded or were skipped.
       EventStore's staged selection includes C#, Python and its Admin UI JavaScript. Retain the release and nightly-hook timeout budgets (60 and 120 minutes) for its retained package and sequential broker workloads, and verify CodeQL on the shared hosted lane before accepting it.
    3. **Create mode:**
       - `version` computes the next version with `@semantic-release/commit-analyzer` and `@semantic-release/release-notes-generator` over `<last v* tag reachable from the SHA>..<SHA>`; semantic-release core is not run. Nothing found: "nothing to release".
       - `build` builds and packs once at the release SHA with `-warnaserror:NU1900;NU1903;NU1904;NU1905 -p:NuGetAudit=true -p:NuGetAuditMode=all -p:NuGetAuditLevel=low` and the restore settings of the SDK convention, and builds containers once as uncompressed OCI archives (`containers/*.tar`), retaining the complete platform index and unchanged child manifests/configs/layers. With SDK 10.0.403, publish each platform once via single-RID SDK publication and assemble only the index packaging, avoiding its multi-RID colon-containing label truncation. Publisher-created rule, pending central Builds release: the build phase (`release_build.py --phase build`) reads the publisher clock once, accepts only an exact UTC RFC 3339 second with a real date and time (else it fails before any SDK command), and passes it as Builds' generic `-p:ContainerProvenanceCreated` with `-p:ContainerGenerateLabelsImageCreated=false` to every project-discovery and declared-build MSBuild evaluation, restore, build, declared build, pack and container publish of that phase; that switch turns off both SDK created labels, and `release.targets` rebinds both, so every image's `org.opencontainers.image.created` and `org.opencontainers.artifact.created` labels carry it, and payload inspection requires each child's `image.created`, and `artifact.created` when present, to equal it. There is no input, environment override or other time source; SDK config `created` and child digests are not rewritten, and complete mode reuses the stored labels. An audit failure fails with "vX.Y.Z blocked by a vulnerable package". It uploads the artifact `release` (`packages/*.nupkg`, `containers/*.tar`, kept 90 days) and outputs only its artifact ID and digest.
       - `draft` (stdlib only, `contents: write`):
         - accepts `version` only if it is the last reachable `v*` tag with exactly one of major, minor or patch incremented (lower parts zeroed);
         - checks through the API that the artifact ID belongs to this run, is named `release` and has the digest `build` output;
         - lists drafts again: it reuses a marked draft whose `hexalith-release-run:` names this run, and fails if any other marked draft exists;
         - if the release SHA's `.github/workflows/` differs from `main`'s, creates nothing and fails with "workflows changed on main during the release, nothing released";
         - otherwise creates the marked draft: `tag_name` `v<version>`, `target_commitish` the full release SHA, and a body holding the notes and the trailers `hexalith-release: <sha>`, `hexalith-release-run: <run-id>`, `hexalith-release-artifact: <id> <sha256>`, `hexalith-release-packages: <ids>` and `hexalith-release-containers: <names>`.
    4. **Complete mode:**
       - `draft` (stdlib only) takes exactly the artifact named by `hexalith-release-artifact:`, from the run named by `hexalith-release-run:`. It first checks that that run's workflow path equals the running caller's (`github.workflow_ref`: `release.yml` in modules, `builds-release.yml` in Builds), and that it was a `workflow_dispatch` run on `main` at the draft's SHA. A run that no longer exists or fails this check counts as having no artifact; an artifact whose API digest differs fails the run.
       - Nothing is drift-checked, CI-checked, loaded from `hexalith-ci.json` at the draft's SHA, or built.
       - Without the artifact, the draft is deleted only when none of its listed packages exists at its version on nuget.org and none of its listed container tags exists in the registry (any answer other than a definite not-found counts as existing); the run then ends `nothing`. Otherwise it fails with "draft vX.Y.Z cannot be completed: its build artifact is gone".
    5. `draft` outputs `publish`, `version`, `sha`, `last-tag`, `draft-id`, `artifact-id`, `artifact-digest` and `artifact-run`.
  - **`publish` composite.** It takes those outputs plus the NuGet user and the registry push pair. It runs only stdlib Python, `dotnet nuget push`, the container push tool and SHA-pinned actions, and never checks out the repo.
    1. Download the artifact by ID from `artifact-run`, outside the working directory. Check its digest, each `.nupkg`'s version and repository commit against `version` and `sha`, that the draft is still marked, that no tag `v<version>` exists or that it points at `sha`, and that each container's version tag is absent or already resolves to its archive's root index, so a conflicting image tag fails before any NuGet or registry write.
    2. SHA-pinned `NuGet/login` v1.2.0 inside the remote composite (Trusted Publishing), under the caller's `hexalith-release` policy and `id-token: write`. The caller passes the NuGet user; no caller-login fallback or public `nuget-api-key` input is required (story 3-1 proved both placements).
    3. `dotnet nuget push --skip-duplicate`, from an empty directory, naming the source by its full URL.
    4. Push the original OCI archives by version tag with official Skopeo 1.22.3, `copy --all --preserve-digests`, through the AD-11 pinned distribution. Recheck the destination root immediately before copy; verify the remote root, platform manifests, configs and layers against the validated archive. Complete mode/retry consumes the original artifact without rebuilding or rewriting image content.
    5. If the release SHA's `.github/workflows/` equals `main`'s, publish the draft, setting `tag_name`, `target_commitish` and `draft: false` in one request. That creates `v<version>` last. Then check the returned release and that `v<version>` resolves to `sha`, or fail with "tag vX.Y.Z does not point at the built commit". Otherwise end `ready`: `GITHUB_TOKEN` can't publish it, and nightly's `publish-ready` does, with the same checks (AD-18). In complete mode after a bump, this is the normal path.
  - **Signed build provenance is excluded (story 3-1).** `publish` adds neither `actions/attest-build-provenance` nor `attestations: write`. The inspected default SLSA generator binds source, builder and invocation to the current publisher's OIDC identity; after a bump, those differ from the original build for both package bytes and image digests. Signing downloaded subjects cannot establish their original build without independent producer-signed evidence, which the read-only build does not emit. OCI labels are metadata. A custom publish receipt is not adopted as build provenance.
  - **Spike evidence:** [hosted run 42791957667](https://github.com/Hexalith/Hexalith.Builds/actions/runs/42791957667) at caller `515aaa3b0c5b668d86bdfed7065286a378052d62` resolved the no-checkout remote composite at `0705088e92d6703232e62dcbe44b3bf0a0980ee3`, published and replayed original artifact `13749161812` from run `42785806980`, with build skipped. Builds `docs/cicd-3-1-publish-composite-spike-results.md` retains all identities and the provenance source inspection.
  - **What is published:**
    - packages: the `IsPackable=true` projects in the solution;
    - containers: projects with `HexalithPublishContainer=true` that are not test projects.
  - **Outcome.** Each run writes the artifact `hexalith-release-outcome` once, from its last job, with `overwrite: true`. It holds `outcome.json`, validated by `schemas/hexalith.release-outcome.v1.json`: `schema`, `sha`, `version` when known, `outcome`, and for `ready` also `draftId` and `lastTag`.
    - The `publish` composite writes `published`, `ready` (publication left to `publish-ready`) or `failed`.
    - Only a successful `ready` result also uploads `hexalith-release-ready-<attempt>`, containing only `ready.json`. Its closed v1 document binds the repository, dispatch head, run and attempt to the outcome's source, version, draft and captured last tag. It also names the original producer and archive ID/digest, the sorted verified package IDs and container names, and the target's read-back canonical publication asset ID/size/digest. Existing readers still need only the unchanged v1 outcome. If the required proof upload fails, the target job and outcome both report failure.
    - When `publish` does not run, a final `if: always()` job of the reusable release writes `nothing` (which covers a deleted stale draft), `disabled` or `failed`.

    The outcome is `failed` whenever any job of the run failed. It is `disabled` only when the kill switch is `false` and `codeql` and `nightly-hook` succeeded or were skipped.
  - No cache reaches the release: besides `cache-mode: none`, Builds workflows set `package-manager-cache: false` on setup-node and `enable-cache: false` on setup-uv, and the release restores no NuGet cache.
  - The release never commits to `main`. Unmarked drafts are never touched.

### AD-18 — Nightly orchestration

- **Binds:** CAP-6, CAP-9, CAP-13, CAP-14, CAP-15
- **Prevents:** a bump moving heads under queued releases; one failure blocking the bump; silent nightly failures; a disabled or dropped scheduler; legacy workflows dispatched by mistake; a drifted caller released; stale CodeQL alerts blocking releases; tokens expiring mid-run; a bad Builds minor halting all delivery or surfacing a day late
- **Rule:**
  - `nightly.yml` runs at 02:17 UTC, or when dispatched on `main`, as the jobs below. Both triggers run the same jobs and steps: the controllers only check that the event is one of the two, and only the `qualify-bump` input changes which jobs run. A job that uses the App runs in `cicd-app` and mints its own tokens (AD-7). Every job stays under the 6-hour job limit.
    1. **`dispatch`** (App).
       - It first waits up to two hours for two consecutive complete scans with no active `deliver.yml` run on `main`. The wait uses up to three fresh CiCd Actions-read tokens, counts both scans within one polling slice, and reserves time for all target slots.
       - A module is **adopted** when `delivered/<Repo>` exists and its live `main` has `.github/hexalith-ci.json`. A module with the ref and no file has a failed adoption push, and fails the night. An adopted module with immutable releases off fails the night.
       - Each adopted module whose live `ci.yml` and `release.yml` equal those at `delivered/<Repo>` gets its `release.yml` dispatched, with `delivered-sha` set to that ref's commit. A drifted module is not dispatched, and fails the night.
       - Builds' `builds-release.yml` is dispatched too.
    2. **`wait`** (App). Polls every 60 seconds until all runs complete, for at most 5 hours by default—or across bounded continuation jobs when a dispatched module configures `nightlyTimeoutMinutes` beyond the single-job budget, each job staying under the 6-hour limit and re-minting fresh scoped tokens—and outputs each run's conclusion and outcome. It fails only when it can't list the runs.
    3. **`publish-ready`** (App, stdlib only), after `wait` whatever its result.
       - For each successful `ready` outcome, authenticate the exact attempt's ready proof with a bounded in-memory ZIP read. Check the original producer and archive API metadata against the proof, not mutable trailers alone, and do not download the archive. Match the marked draft and its inventories to the proof, confirm source ancestry and captured last tag, and confirm the canonical publication asset bytes and identity. The pinned Builds finalizer sends `publish` step 5's PATCH once without its workflow-tree comparison. Recheck draft/body and tag, asset metadata, then current successful attempt immediately before PATCH. Freshly read the immutable release by ID, its asset metadata, the peeled version tag, and the current attempt after finalization. A conflict or uncertain write fails the row without retry or rollback. The separate requests are not atomic. Tokens still hold Contents and Workflows write and Actions read only on the target repo.
       - It then writes the summary and the verdict per run: a conclusion other than `success` is failed, whatever the outcome; `success` with `published`, `nothing` or `disabled` passes; `ready` passes only if this job published that draft; no readable outcome, or still running after the configured wait deadline, is failed. It fails if any verdict is failed.
       - Roll out the compatible immutable Builds release and deliver its pin to eligible callers before enabling the strict central publication check. Afterward, older ready attempts without compatible proof fail closed. Verify a fresh hosted package-bearing ready attempt and retain the identities of the pin, attempt, proof, archive, asset and immutable result.
    4. *(retired: the duplicate scan moved to `scan.yml`, below.)*
    5. **`bump`** (no secrets other than a read-only `GITHUB_TOKEN`), after `publish-ready` whatever its result. It fetches the current tip of CiCd `main`, never the run's `github.sha`. On that tip it moves `builds-version` (AD-10), re-renders, and runs the AD-3 pin checks: a bump changes only `builds-version` and `rendered/**`, so suites that don't read the pin can't be affected by it. If they fail, nothing is pushed and the night fails, naming the tag. If nothing changes, the later bump jobs do nothing. It outputs the commit as an artifact ID.
    6. **`bump-push`** (stdlib only, `GITHUB_TOKEN` with `contents: write` and `actions: write`). It takes the commit by that artifact ID and pushes it as `build(cicd): bump Builds to vX.Y.Z`, only if:
       - its parent is the tip `bump` used, and that tip is still `main`;
       - its own API reads confirm that the new `builds-version` is the newest acceptable tag in the current major, not in `builds-skip`;
       - every changed file is `builds-version` or under `rendered/`, and each changed file under `rendered/` equals its parent copy with the old tag and its commit replaced by the new tag and its commit. The one exception: a `hexalith-ci.json` may also gain keys whose values equal the `default` in the new tag's `schemas/hexalith.ci.v<N>.json`.

       Any other difference, or a non-fast-forward, fails the night, naming the file; the next night retries. After the push it dispatches `deliver.yml` on `main`.
    7. **`delivery-wait`** (App), for at most 90 minutes:
       - it waits for the first `deliver.yml` run on `main` whose `deliver` job ran on the bump commit or a descendant (a cancelled run is not a result);
       - then, from that run's `delivery.json`, for each module it pushed to, the first completed, non-cancelled `ci.yml` run on `main` whose head is that commit or a descendant.

       Any of them that is not green fails the night.
    8. **`keepalive`** (`GITHUB_TOKEN`): calls the enable API for `nightly.yml`, `deliver.yml` and `scan.yml`. When CiCd's last commit is more than 50 days old, it commits `build(cicd): keepalive`.
  - The night fails when any job fails.
  - **`scan.yml`** (no secrets) runs daily on its own schedule and by hand. It runs the duplicate scan with jscpd and CiCd's committed config, never a config from the scanned module. It fails its own run, never the night. For module acceptance after the split, the reader selects the first completed qualifying scan on `main` created at or after the nightly start whose authenticated report covers the module's dispatch commit. Missing coverage leaves module acceptance unproven. Historical nightly attempts with a scan job use that attempt's artifact.
  - **Reusable `release.yml` jobs:**
    - `codeql`: when the `codeql` list is not empty, a matrix over its languages, with `build-mode: none` and category `hexalith-release/<language>`; otherwise skipped. It fails on open high or critical alerts whose most recent instance carries a `hexalith-release/` category.
    - `nightly-hook`: when enabled, Builds `prepare` (which sets up the environment on Linux, AD-12), then `./.github/actions/nightly`.
  - Modules have no `schedule:` triggers.

```mermaid
sequenceDiagram
  participant N as CiCd nightly.yml
  participant B as Builds builds-release.yml
  participant M as Module release.yml x17
  participant D as CiCd deliver.yml
  N->>B: dispatch with App
  N->>M: dispatch with App: adopted, undrifted, delivered-sha
  M->>M: resolve: SHA, drift check, kill switch, green CI
  M->>M: codeql and nightly-hook at github.sha
  M->>M: version, build, marked draft, publish job, tag last
  B-->>N: outcome
  M-->>N: outcome
  N->>N: wait: verdicts and summary
  N->>M: publish-ready: App publishes drafts left ready
  N->>N: bump: acceptable tag, re-render on the tip, pin checks
  N->>D: bump-push: substitution check, push, dispatch deliver.yml
  D->>M: validate, deliver: build(cicd) commit, module CI runs
  D-->>N: delivery-wait: delivery.json and module CI results
  N->>N: keepalive: enable API, commit after 50 idle days
```

### AD-19 — Builds is the runtime, not a spoke

- **Binds:** CAP-1, CAP-6, CAP-15, CAP-16
- **Prevents:** delivery overwriting Builds' reusable workflows; no path to a first Builds tag; Builds' release never finding its CI or its config; a self-test that skips the guard, the hooks or the module imports; a guard on Builds tripping over the audit waivers it holds; the renamed release failing its own identity checks
- **Rule:**
  - Builds has no setup file. It is never rendered, delivered to, guarded against a `delivered/` ref, bumped or duplicate-scanned, and only CiCd agents change it.
  - Builds carries a hand-written `.github/hexalith-ci.json` in the same schema, describing its own solution, without `buildsTag`. `buildsTag` is optional in the schema, and every reader requires it outside Builds' own repository.
  - **Own CI.** `builds-ci.yml` (push to `main`, pull_request, workflow_dispatch) runs actionlint, zizmor and the Python tests. It also calls `./.github/workflows/ci.yml` twice:
    - against Builds itself, for the build and test stages;
    - against `Samples/Hexalith.Sample/`, with the test-only inputs `module-root` and `expected-source`.
      - Under `module-root`, `solution`, project paths, `hexalith-ci.json`, the perimeter and the owned paths resolve. Hook and job actions still resolve from the workspace root, so the sample's actions live in Builds' root `.github/actions/`, and only the `Samples/` call enables them.
      - `expected-source` names a directory laid out like a `delivered/<Repo>` tree for `Hexalith.Sample`.
      - The sample imports Builds through the same MSBuild files a module imports.
      - One Windows job, shaped like a rendered one, runs `prepare` on that call's outputs.

    No Builds test asserts workflow text.
  - **The guard in Builds.** In Builds' own repository, the guard and the release drift check run only when `module-root` is set, against the fixture perimeter. The `Samples/` call's commitlint covers Builds' own commit range. In any other repository, `module-root` and `expected-source` are rejected.
  - **Own release.** `builds-release.yml` is hand-written.
    - It first exists as the renamed legacy `build-release.yml`, with its publishing logic and legacy settings (`NUGET_USER`, environment `production`) unchanged. The same change repoints every hard-coded `build-release.yml` or `ci.yml` identity in Builds-only release tooling, including the green-CI check, to `builds-release.yml` or `builds-ci.yml`.
    - Before `nightly.yml` dispatches it, it is rewritten to mirror the module `release.yml`: it passes `ci-workflow: builds-ci.yml` and `release-rules: builds`, and its publish job runs in `hexalith-release` and publishes via `$/Github/publish`.
  - **Preconditions.**
    - Before any CiCd-agent change to Builds: the AD-21 rulesets (`main` and `v*` tags) are set; the org agent Apps exclude Builds (AD-7); the nuget.org policy names `builds-release.yml` with environment `production`, scoped to `Hexalith.Builds*`.
    - Before the first rewritten release, and checked again right before the bootstrap dispatch:
      - the App is installed;
      - `HEXALITH_RELEASE_PUBLISH_ENABLED` is exactly `true` or `false`;
      - Builds can read the org secrets and variables;
      - the `hexalith-release` environment holds Builds' push pair, and the nuget.org policy names it instead of `production`;
      - immutable releases are on, and the artifact and log retention is 90 days;
      - every Builds `v*` tag has a published release, or the tag is deleted.
  - **Bootstrap.** The first Builds release from the new pipeline is dispatched by hand, and its tag seeds `builds-version`. If it ends `ready`, the maintainer publishes that draft by hand after the `publish-ready` checks (AD-18). Any other dispatch outside nightly that ends `ready` waits for the next night's `publish-ready`.
  - `nightly.yml` dispatches `builds-release.yml` as its one fixed extra dispatch.

### AD-20 — Legacy freeze until the last module has moved

- **Binds:** CAP-1, CAP-15, CAP-16; Builds `.github/workflows/`, `Github/`, `Tools/`
- **Prevents:** rewriting Builds `main` and breaking modules that still call it at `@main` or a SHA; legacy files outliving the migration; commitlint running twice, or not at all, on Builds; a rename that turns Builds' own CI red; tests that assert workflow text surviving the migration
- **Rule:**
  - **Freeze.** Every Builds file that a module uses today stays unchanged until the last module has moved. That covers direct use (a `uses:` of a Builds workflow or composite, at `@main` or a SHA) and use through a Builds workflow. It includes `domain-ci.yml`, `domain-ci-v2.yml`, `domain-release.yml`, `codeql.yml`, `commitlint.yml`, `dependency-review.yml`, `Github/initialize-build`, `Github/initialize-dotnet` and `Github/verify`. Builds' own workflows may stop using a frozen file but never change it.
  - Until the final deletion, Builds' `dependabot.yml` excludes the frozen paths. If a Dependabot PR still touches a frozen file, a CiCd agent reports the PR and the affected paths to a Builds maintainer. The maintainer closes the PR without merging it. This handoff uses the existing AD-7 grants.
  - The freeze covers what modules execute, not tests. A change that renames or deletes a Builds-only workflow also deletes every test that asserts that workflow's text, including tests inside frozen directories, and repoints any other test that reads it by name.
  - The last module has moved when all 17 managed modules are adopted (AD-18).
  - New pipeline code lives in new files.
  - **Builds-only workflows are deleted in the change that ships their replacement:**
    - **The rename**, before the reusable `ci.yml` lands: `ci.yml` and `build-release.yml` become `builds-ci.yml` and `builds-release.yml`; `builds-ci.yml` stops calling `dependency-review.yml`; `eventstore-maintenance-publisher.yml`, which has no caller, is deleted.
    - `commitlint-caller.yml` is deleted in the change that makes the guard's commitlint run in `builds-ci.yml` (AD-19). It comes after the ruleset cut.
    - Every legacy job and step in `builds-ci.yml` (the G-4 and G-6 qualification jobs and tests, the `Require every validation job to pass` aggregator, and the `codeql.yml` call) leaves it in the change that rewrites `builds-release.yml`. The same change classifies the `Props/` catalog validators (AD-11).
  - **Final deletion.** After the last module has moved, the legacy deletion removes everything outside the end state, including the `domain-*.md` docs. The [2026-12-27 owner exception](../../../docs/candidate-policy.md) retains `candidate-policy.yml`, `candidate-consumer.yml`, HXP301 and their governed helpers in the end state. Callers outside the 17 modules are not waited for. Known effect: the unmanaged repos that still run `Github/package-release@main` break on their next push.
  - **End state**, right after the final deletion:
    - `.github/workflows/` holds only `ci.yml`, `release.yml`, `sonar.yml`, `builds-ci.yml`, `builds-release.yml` and `ci-cd-standards.md`;
    - `Github/` and `Tools/` hold only what those workflows and `check.py` use;
    - the root `package.json` carries no legacy release configuration.

    A workflow added later is a Builds API change (AD-10) and extends this list.

### AD-21 — Onboarding sequence

Agents story 14 has published product preparation and remains unadopted. Preserve its original five floors,
SDK 11/net11/C#15, product checks and owned bytes. The approved preparation proof
requires full package-mode verification, real package consumers, released audit
and commit checks, and exact fresh-main base/head preservation before each push.
After delivery, the normal standalone module checker is mandatory. A failed hook
source scan blocks registration; no release, provisioned state or nightly result
is inferred from local preparation.
The [2026-11-21 registration preparation](../../specs/spec-cicd/evidence/14/registration-20261121/README.md)
renders `setup/Hexalith.Agents.yml` at `v6.4.4`. That pin contains the shared
count/skip fields and central NU1901/NU1902 treatment. The setup and render are
not committed. A disposable committed candidate passes global and per-module
validation for all seven modules. The fresh live-main scan discovers six Agents
hook sources with no errors and reports zero copies. Commons, Conversations,
McpCli, PolymorphicSerializations and Works still have unresolved discovery
expressions, so coverage is incomplete. On 2026-11-21 the human decided that
Agents' hook-source scan qualifies on the same test nightly acceptance applies:
its own row passes with no errors, the report has no run-level errors and no
finding involves Agents. Other modules' discovery failures stay with their
owning migrations. A copy found once they are fixed fails Agents' nightly row
and is fixed then. No scanner exception is approved. Registration follows the
AD-21 maintainer provisioning: rulesets, `hexalith-release`, organization
grants and stale-state cleanup.

- **Binds:** CAP-4, CAP-7, CAP-10, CAP-12, CAP-16; every module onboarding
- **Prevents:** migrations that need the App key in an agent session; deliveries rejected by rulesets; modules adopted with settings that bypass the ADs; legacy state misleading the new release; legacy credentials outliving their users; a first release failing on a waiver its tag lacks
- **Rule:**
  - **Organization precondition (maintainer):** Verify that the active Hexalith CiCd App installation uses **All repositories** (AD-7).
  - **Before Builds Sonar qualification (organization maintainer).** Retain legacy `SONAR_TOKEN` retirement (never re-enable `SONAR_TOKEN` or grant it to CiCd or Builds). Before Builds qualification, record dated non-secret verification of: (a) unique project `Hexalith_Hexalith.Builds` in `hexalith-a` bound to `Hexalith/Hexalith.Builds` `main`, (b) Automatic Analysis disabled and the stale `.sonarcloud.properties` comment updated, (c) "Enable secretless analysis for GitHub Actions" enabled in `hexalith-a`, (d) Builds project ephemeral token lifetime set >= scan budget (60–90 min), and (e) legacy pilot projects (`Hexalith.Commons`, `Hexalith.PolymorphicSerializations`) held intact pending owner disposition. Managed enrollment and changes to other projects require separate decisions after Builds proves the shared scanner and Docs updates its verifier.
  - **Once, before the first adoption (maintainer):**
    - create the `HEXALITH_*` org secrets and variables. The pull pair is a pull-only Zot account, stored as both an Actions and a Dependabot org secret;
    - restrict the legacy org secrets (`NUGET_API_KEY`, `HEXALITH_ZOT_*`, `AZURE_*`, `SONAR_TOKEN`) to the repos that still read them, never CiCd or Builds;
    - set `claude`, `cursor` and `semgrep-app` to exclude every managed repo, and `chatgpt-codex-connector` to the modules where it is used (AD-7);
    - set the org's Actions artifact and log retention to 90 days, the public-repo maximum;
    - turn on secret-scanning push protection for CiCd, Builds and every module;
    - keep the org's default workflow permission at `read`, and require approval for fork PRs from all external contributors.
  1. **Maintainer preconditions, once per repo, in this order:**
     - delete stale CodeQL configurations, unmarked drafts, and any draft or tag left by an incomplete legacy release;
     - set rulesets to exactly these, creating missing ones: `main` blocks deletion and force-push; `v*` tags block update and deletion. An orphan `v*` tag found later is deleted by the maintainer with that ruleset briefly disabled;
     - create the environment `hexalith-release` (AD-7) holding the module's own push pair, and add a nuget.org policy for `release.yml` naming it, scoped to the module's package-ID glob (for example `Hexalith.Commons*`), beside any existing policy;
     - turn off code-scanning default setup and Dependabot security updates;
     - set `HEXALITH_RELEASE_PUBLISH_ENABLED` to exactly `true` or `false`;
     - set the repo's Actions artifact and log retention to 90 days;
     - grant access to the org secrets and variables.

     Delivery verifies access to each adoption candidate with its repository-scoped App token (AD-3).
  2. **Module agents** prepare the product side with module-agent tokens:
     - custom actions;
     - deleting the gates and YAML-asserting tests the gate rule removes;
     - deleting module NuGet audit waivers;
     - deleting a root `package.json`, its `package-lock.json` and `.husky/` when they exist only for semantic-release or commitlint.

     They never touch owned files. A CiCd agent adds the module's waivers to Builds `Props/`, and adoption waits until `builds-version` names a tag that contains them.
  3. **A CiCd agent** adds the submodule, the setup file and the render in one CiCd commit. Delivery adopts the module once its per-module checks pass, in one `build(cicd): adopt Hexalith.CiCd` commit that replaces the perimeter and deletes the legacy workflows. The maintainer then, at once:
     - turns on immutable releases;
     - deletes every other nuget.org policy for the repo;
     - removes the repo from every legacy org secret, removes its package IDs from the legacy `NUGET_API_KEY` scope, and revokes the legacy Zot identity's push on its repositories.
  4. **Done** when the module's CI is green and its own outcome passes CAP-16
     in a central `nightly.yml` run started after adoption on `main`. Use a
     scheduled run or an authorized dispatch with `qualify-bump` false (CAP-13,
     AD-18). Require the module's own eligibility, passing CodeQL, verified
     publication or valid nothing-to-release, qualifying scan evidence for its
     dispatch commit and any required post-bump delivery evidence.

  **AI.Tools applicability and preparation decisions (human-approved 2026-11-16):**
  - `Hexalith.AI.Tools` is a documentation/skills repository registered with
    `solution: none`. It has no product tests, packages, containers, custom actions
    or NuGet waivers. Keep the main-only `hexalith-release` environment, normal
    organization grants, and normal GitHub release behavior, with
    `HEXALITH_RELEASE_PUBLISH_ENABLED` set to exactly `true`. Omit unused module
    Zot publishing credentials and package-scoped NuGet publishing policy. Those
    prerequisites become mandatory before adding any package or container target;
    an empty inventory does not imply a nothing-to-release result.
  - Before this repository's adoption only, its unavailable normal Builds checker
    may be replaced for the product preparation push by the released shared
    commitlint and audit checks, exact preservation of owned bytes, modes and
    gitlinks, documentation/removal consistency and normalized entrypoint checks.
    Save exact base/head revisions and results before any push. Do not author an
    owned bootstrap or initialize nested submodules. After delivery, require the
    normal checker in a standalone clone with Builds as a direct dependency.
  - Both decisions apply only to AI.Tools; they do not extend the pilots'
    preparation exception or waive AD-21 requirements for any other module.
    Adoption still waits for story 11's CAP-13 nightly checkpoint and
    acceptance. Local preparation and an unpushed registration are not adoption.

  **CiCd itself needs:**
  - the App, and the environment `cicd-app` (AD-7) holding `HEXALITH_CICD_APP_PRIVATE_KEY` and `HEXALITH_CICD_APP_CLIENT_ID`;
  - a ruleset that blocks deletion and force-push on `main`;
  - a ruleset on `delivered/**` that restricts creation, updates and deletion and blocks force-push, with the App as its only bypass actor;
  - CiCd and Builds with exactly the org owners as collaborators, no deploy keys, and no installation holding Contents, Workflows or single-file write except the CiCd App (AD-7).

- **EventStore-only bootstrap, approved 2026-11-16.** Before actual accepted
  adoption, `tools/qualification/pre-adoption/eventstore/pre-adoption-verify.py` replaces the unavailable module
  checker only for exact committed product-preparation pushes. It uses shared
  Release build/unit and policy routines, applicable package/consumer tests,
  complete unchanged owned byte/mode/gitlink comparisons, isolated exports under
  `run-with-temp`, and immediate source/adoption freshness checks. Required
  failures block pushes; owner-authorized live prerequisites are reported
  separately. It never edits owned portions, initializes nested submodules,
  changes push credentials or supplies Azure authority. At accepted adoption
  the exception expires and ordinary module `check.py` is mandatory. Keep
  legacy publishing and tool assets until adoption. EventStore requires a
  compatible released Builds API, applicable provisioning and on-premises
  Kubernetes/kind qualification, and offline Azure product and security checks
  without Azure secrets. Defer live Azure qualification and its dedicated
  runner, approval environment, authority and secret custody provisioning until
  post-MVP. Close Story 20 with the normal checker, green adopted CI and
  EventStore's own authenticated nightly evidence under step 4.
  Local candidate renders belong outside the live registry until the
  preconditions and complete scanner qualification pass. The EventStore
  stages 1–3 projection preserves the selected release's settings and maps
  only the approved Azure live exclusion to the offline schema hook. The
  current preparation checks the historical latest-patch SDK policy and
  runtime locally.
  It does not provision the hosted worker or substitute for hosted evidence.
  [Ordered adoption runbook](../../../docs/ordered-module-adoption.md#adoption-blockers-and-evidence-boundaries)

## Consistency Conventions

| Concern | Convention |
| --- | --- |
| Workflow files | Module (rendered): `ci.yml`, `release.yml`. Builds: reusable `ci.yml`, `release.yml`, `sonar.yml`; own `builds-ci.yml`, `builds-release.yml`. CiCd: `deliver.yml`, `nightly.yml`. |
| CiCd paths | `setup/Hexalith.<Name>.yml` → `rendered/Hexalith.<Name>/…` and `rendered/Hexalith.<Name>.perimeter.json`; `builds-version` holds one exact tag including `v`; `builds-skip` holds one tag per line; branches `delivered/Hexalith.<Name>`, one per module |
| Identifiers | projects: repo-relative `.csproj` path with `/`; hooks, jobs and actions in kebab-case (AD-3 pattern); job names never equal hook names; Builds' sample module: `Hexalith.Sample` |
| Schemas | New schemas follow Builds' convention: file `schemas/hexalith.<name>.v<N>.json`, JSON Schema draft 2020-12, `$id` `https://hexalith.com/schemas/<file>`, objects closed with `additionalProperties: false`; every document carries the required `schema: "hexalith.<name>.v<N>"`. Property names the schema defines are camelCase; keys that are data (project paths, hook and job names, foreign JSON keys) keep their own convention. |
| Commit types | Builds' commitlint config as it is today, plus one rule rejecting `[skip ci]`-family markers and `skip-checks` trailers: `type-enum` (build, ci, docs, feat, fix, perf, refactor, revert, style, test), header and body lines at most 200, footer lines at most 100 (config-conventional), merge commits linted (`defaultIgnores: false`); delivery and restore `build(cicd): …`; bump `build(cicd): bump Builds to vX.Y.Z`; keepalive `build(cicd): keepalive`; Dependabot `build(deps)` |
| Release markers | tags `v<version>`; draft `target_commitish` = the release SHA; draft body trailers `hexalith-release: <sha>`, `hexalith-release-run: <run-id>`, `hexalith-release-artifact: <id> <sha256>`, `hexalith-release-packages: <ids>` and `hexalith-release-containers: <names>`; CodeQL category `hexalith-release/<language>`; artifacts `release` (kept 90 days, the org retention), `hexalith-release-outcome` (one `outcome.json`) and, in CiCd, `hexalith-delivery` (one `delivery.json`) |
| Fixed messages | guard: "CI/CD is owned by Hexalith.CiCd. Fix the product code, not the pipeline." · loaders: "`<file>`: unsupported schema `<value>`. CI/CD is owned by Hexalith.CiCd." · "`<file>`: unsupported perimeter entry kind `<kind>`"; delivery: "superseded by `<sha>`"; release: "main is red, nothing released" · "nothing to release" · "publishing disabled" · "HEXALITH_RELEASE_PUBLISH_ENABLED must be exactly true or false" · "vX.Y.Z blocked by a vulnerable package" · "workflows changed on main during the release, nothing released" · "draft vX.Y.Z cannot be completed: its build artifact is gone" · "tag vX.Y.Z does not point at the built commit" |
| Secrets and variables | passed explicitly by name, never `secrets: inherit`. **Org**, restricted to the managed repos: `HEXALITH_NUGET_USER` (variable); `HEXALITH_REGISTRY_PULL_USERNAME`/`_PASSWORD` (Actions and Dependabot secrets; CI and `nightly-hook`). **Environment `hexalith-release`**, per repo: `HEXALITH_REGISTRY_USERNAME`/`_PASSWORD`, that repo's own Zot identity (publish job only). **Repo:** `HEXALITH_RELEASE_PUBLISH_ENABLED` (variable). **CiCd environment `cicd-app`:** `HEXALITH_CICD_APP_PRIVATE_KEY` (secret), `HEXALITH_CICD_APP_CLIENT_ID` (variable). |
| Workflow security | outside the AD-20 freeze: every workflow triggers only on `push`, `pull_request`, `schedule`, `workflow_dispatch` or `workflow_call`, and declares top-level `permissions: {}`, granting per job; both `release.yml` files and CiCd's `deliver.yml` and `nightly.yml` declare `cache-mode: none`, with setup-uv `enable-cache: false`; checkouts use `persist-credentials: false`, and a job that pushes passes its token explicitly; no expression inside `run:` |
| Concurrency | declared only in top-level workflows; module CI: `pull_request` runs in `ci-<ref>`, cancelling in progress, and push and dispatch runs in `ci-<sha>`, never superseded; `release` per repo; `deliver` for runs on `main`, never cancelled, and `deliver-validate-<ref>` for the others, cancelling in progress; `nightly` in CiCd; otherwise a pending run may be superseded by a newer one |
| Green | a workflow run with conclusion `success`; anything else is not green |
| Runners | Validated hosted Linux, Windows and macOS; approved manual private qualification uses its designated ephemeral Linux runner group (AD-12) |
| Action references | `Hexalith/Hexalith.Builds/…@vX.Y.Z` (exact tag); third-party actions by full commit SHA with a `# vX.Y.Z` comment; Builds' own composites via `$/`; actionlint runs with ignores for `$/` references, the `job.workflow_*` properties and the `cache-mode` key; zizmor runs with a committed config (ref-pin `Hexalith/*`, hash-pin all others, `self-repository` audit off, never `--fix`) and its online audits, over Builds workflows and `Github/**/action.yml`, CiCd workflows and `rendered/**`; in Builds, the frozen legacy workflows (AD-20) are listed under per-rule `ignore` entries until the final deletion |
| SDK and build | Use the SDK from the module's `global.json` with its `rollForward`, Release configuration, `-p:UseHexalithProjectReferences=false` and `-noAutoResponse`. Publisher and release builds use `-p:RestoreConfigFile=<Builds' NuGet config>`. The shared config maps every package to nuget.org, sets `signatureValidationMode` to `require` and trusts the nuget.org repository signature. Signed product validation extends that config with its candidate feed and trusted job author. Ordinary CI and local checks use `-p:NuGetAudit=false`. Preserve existing audited build, validation and release paths. |
| [AD-12 README consumer restore](../../../docs/ad-12-readme-samples-review.md#decision) | Only generated stage 3 README consumers may use the temporary `local-sample-feed` configuration without the shared trusted-signer requirement. Give each example an empty private cache. Map exact local IDs, including transitives, to that feed and only `*` to one upstream. Verify local versions, source and archive bytes before build. Never publish this feed or apply its settings to publisher builds, product validation or release. |
| Time | UTC everywhere; nightly 02:17; hourly delivery at minute 47; polling every 60 s; App tokens used at most 50 minutes after minting |

## Stack

| Name | Version |
| --- | --- |
| .NET SDK | per module `global.json` (10.0.403, most with `rollForward: latestPatch`); Builds 10.0.403 |
| Python | ≥ 3.12 floor (ubuntu-latest moving to 26.04: 3.14.4) |
| `actions/setup-python` (3.12 floor test) | v7.1.0 |
| uv | 0.13.7 |
| `astral-sh/setup-uv` | v10.3.3 |
| Jinja2 | 3.1.6 |
| PyYAML | 6.0.3 |
| jsonschema | 4.26.0 |
| Node.js / `actions/setup-node` | 24 (Maintenance LTS) / v7.1.0 |
| @semantic-release/commit-analyzer | 13.0.1 |
| @semantic-release/release-notes-generator | 14.1.1 |
| @commitlint/cli | 21.2.4 |
| @commitlint/config-conventional | 21.2.4 |
| jscpd | 5.4.3 |
| actionlint | v1.7.12 |
| zizmor | v1.32.0 |
| `actions/checkout` | v7.0.1 |
| `actions/setup-dotnet` | v6.1.0 |
| `actions/upload-artifact` | v7.0.2 |
| `actions/download-artifact` | v8.0.2 |
| `actions/create-github-app-token` (`client-id` input) | v3.3.0 |
| `github/codeql-action` | v4.39.3 |
| `NuGet/login` | v1.2.0 |
| Skopeo OCI archive publisher | official `quay.io/skopeo/stable:v1.22.3` at `sha256:2681eccb8b02c495b013c2669cbf7f41d5c0b0b0e644e7c69bd3ea9bcb20641f`; source `92397d5ba399784c6e2f9f229a4244b724743dba` |
| Dapr runtime / CLI (one pin each in Builds `Props/`) | 1.19.1 / 1.19.1 |
| GitHub Actions runner (`$/` support) | ≥ 2.336.0 |

## Structural Seed

```mermaid
flowchart TB
  MAINT["Maintainer + agents"] -->|"CiCd-agent token"| CICD["Hexalith.CiCd"]
  MAINT -->|"module-agent token"| MODS["17 module repos"]
  MAINT -->|"CiCd-agent token"| BUILDS["Hexalith.Builds"]
  APPS["Org agent App: chatgpt-codex-connector"] -.->|"Workflows write on the modules where used; guard, drift checks, delivery"| MODS
  CICD -->|"Repository-scoped App tokens from cicd-app"| MODS
  CICD -->|"Repository-scoped App token for dispatch"| BUILDS
  MODS -->|"uses exact tag"| BUILDS
  MODS -->|"Trusted Publishing from env hexalith-release"| NUGET["nuget.org"]
  BUILDS -->|"Trusted Publishing from env hexalith-release"| NUGET
  MODS -->|"pull in CI; push from env hexalith-release"| ZOT["Zot registry.hexalith.com"]
  MODS -.->|"EventStore only, deferred"| AZ["Azure"]
  subgraph GH["GitHub Free org, public repos, GitHub-hosted runners only"]
    CICD
    MODS
    BUILDS
  end
```

There are no runtime deployment environments (a spec non-goal); the two GitHub environments only gate credentials. Operations:
- **Failure signal:** `nightly.yml` goes red and GitHub's failure email goes to the last cron editor. Hourly delivery goes red if the nightly run stops.
- **Kill switch:** `HEXALITH_RELEASE_PUBLISH_ENABLED` per repo.
- **Rollback:** `builds-version` plus `builds-skip`.
- **Credentials:** the App key is rotated only on leak. The CiCd-agent and module-agent tokens are renewed at expiry (≤ 366 days, noticed in the next interactive session). App installation tokens live 1 hour.
- **Quotas:** the Free plan's 20 concurrent jobs, which the nightly releases queue behind; 6 hours per job; the App's installation rate limit (at least 5,000 calls an hour), shared by polling, delivery checks and dispatch; `GITHUB_TOKEN` at 1,000 calls an hour per repo; artifacts kept at most 90 days.
- **Re-measurement:** the baseline method in `baseline-and-targets.md`.

```text
Hexalith.CiCd/
  setup/Hexalith.<Name>.yml          # 17 files; the registry (AD-3)
  templates/                         # Jinja2 templates mirroring module paths
  rendered/Hexalith.<Name>/          # committed render (AD-5)
  rendered/Hexalith.<Name>.perimeter.json
  builds-version  builds-skip        # AD-10
  tools/                             # render.py, scan.py (PEP 723, locked); deliver.py, nightly.py (stdlib)
  .github/workflows/                 # deliver.yml, nightly.yml
  references/                        # submodules, agent context only
Hexalith.Builds/
  .github/workflows/                 # ci.yml, release.yml, sonar.yml (reusable); builds-ci.yml, builds-release.yml; ci-cd-standards.md
  .github/hexalith-ci.json           # hand-written (AD-19)
  .github/actions/                   # the sample module's hook and job actions (AD-19)
  Github/<composite>/                # guard, restore, tests, environment setup, prepare, publish, …
  Github/lib/                        # perimeter library, loaders, classifier (stdlib Python)
  schemas/hexalith.ci.v1.json, hexalith.perimeter.v1.json, hexalith.release-outcome.v1.json
  check.py                           # local check (AD-15)
  Samples/                           # existing consumer props templates; Hexalith.Sample/ module + fixture tree (AD-19)
  Props/                             # central package versions, audit waivers, Dapr pins
Hexalith.<Module>/
  .github/workflows/ci.yml, release.yml    # rendered
  .github/hexalith-ci.json, dependabot.yml # rendered
  .github/actions/<name>/action.yml        # module-owned composites
  references/Hexalith.Builds               # gitlink = buildsTag
```

## Capability → Architecture Map

| Capability | Lives in | Governed by |
| --- | --- | --- |
| CAP-1 Shared CI pipeline | Builds `ci.yml`; rendered module `ci.yml` + `hexalith-ci.json` | AD-1, AD-2, AD-4, AD-9, AD-19, AD-20 |
| CAP-2 Fail-fast CI | Builds `ci.yml` stage order, classifier | AD-1, AD-2, AD-12, AD-13 |
| CAP-3 Local pre-push check | Builds `check.py` | AD-1, AD-9, AD-11, AD-13, AD-15 |
| CAP-4 Setup and generation | CiCd `setup/`, `templates/`, `rendered/`, `deliver.yml` | AD-3, AD-5, AD-6, AD-21 |
| CAP-5 Custom actions at hook points | Builds `ci.yml`, `release.yml`; module `.github/actions/` | AD-1, AD-2, AD-10, AD-12, AD-14 |
| CAP-6 One Builds version | CiCd `builds-version`, `deliver.yml`, `nightly.yml` | AD-5, AD-6, AD-9, AD-10, AD-18, AD-19 |
| CAP-7 Token-level block | GitHub tokens, the App, environments `cicd-app` and `hexalith-release` | AD-7, AD-8, AD-21 |
| CAP-8 Guard | Builds guard, restore, perimeter library; CiCd `delivered/<Repo>` | AD-4, AD-6, AD-7, AD-8, AD-9 |
| CAP-9 Module-specific custom actions | guard deny list; CiCd `tools/scan.py` in `scan.yml` | AD-3, AD-8, AD-14, AD-18 |
| CAP-10 Product-only gates | gate rule applied at each module onboarding; custom actions | AD-12, AD-13, AD-14, AD-21 |
| CAP-11 Agent rules | delivered instruction blocks; `.claude/settings.json` deny; `bmad-testarch-ci` absent | AD-4, AD-6, AD-8 |
| CAP-12 Shared release pipeline | Builds `release.yml` + `publish`; module `release.yml` and its `hexalith-release` publish job | AD-1, AD-7, AD-16, AD-17, AD-21 |
| CAP-13 Nightly release scheduler | CiCd `nightly.yml` | AD-3, AD-7, AD-16, AD-17, AD-18 |
| CAP-14 Nightly security analysis | Builds `release.yml` `codeql` job; release-build audit gate; guard audit lint | AD-8, AD-12, AD-17, AD-18 |
| CAP-15 Builds tests its pipeline | Builds `builds-ci.yml` against itself and `Samples/` | AD-2, AD-10, AD-18, AD-19, AD-20 |
| CAP-16 Migration | onboarding sequence per module; legacy deletion in Builds | AD-3, AD-4, AD-6, AD-10, AD-17, AD-19, AD-20, AD-21 |

## Deferred

- **Story 1 tag check (resolved).** GitHub rejected GitHub Actions as a ruleset bypass actor. AD-21 therefore restricts updates and deletions of `v*` tags and leaves creation open. [Probe results](../../specs/spec-cicd/enforcement.md#accepted-residuals)
- **Story 8 check.** A `GITHUB_TOKEN` push that changes only `rendered/<Repo>/.github/workflows/*.yml` is accepted. If it isn't, `bump-push` runs in `cicd-app` with an App token scoped to CiCd Contents and Workflows write (still stdlib only), and its push triggers `deliver.yml`, so the explicit dispatch is dropped.
- **Submodules beyond Builds (resolved).** Story 1 identified eight modules whose package-mode build or tests read sibling submodules. Story 2-3 defined the `submodules` list and story 2-4 implemented checkout and the workflow output in AD-12. [Story 1 inventory](../tickets/epic-cicd/pipeline-stages.md)
- **EventStore Azure qualification (contract resolved, execution deferred).** AD-12 and AD-14 reserve explicitly named Azure authority/custody secrets for the separately selected private manual job. Its provisioning and live execution remain post-MVP.
- **Whether bot commits or the enable-API call reset the 60-day schedule disable.** This can't be tested within a story. The nightly enable-API call is the primary keepalive, and the keepalive commit is secondary. If both CiCd schedules stop, the maintainer re-enables them on GitHub's warning.
- **`$/` failing in story 2.** Apply the AD-9 fallback.
- **Aspire AppHost tests needing anything beyond the runner's Docker.** Confirmed in story 15 (McpCli).
- **Dapr pins.** `HexalithDaprRuntimeVersion` and `HexalithDaprCliVersion` in `Props/Directory.Packages.props` (1.18.7 and 1.18.2 today) are the one pin each, bumped to 1.19.1 in story 2 to match the 1.19 SDK.
- **SDK version unification.** Stays module-owned in `global.json`; CI/CD never rewrites it.
- **Dependabot ecosystems and schedule** beyond the AD-10 rules, and who merges module Dependabot PRs. Owned by story 4, which writes the render.
- **Builds composite names** beyond `prepare`, `publish`, the guard and restore. Owned by stories 2, 3 and 5.
- **Story 10 checks.** In 10-1, qualify the AD-7 module-agent token with three live checks before adoption: workflow-changing push and workflow-dispatch refusals (CAP-7), and a product-only branch push from current `main`. These use existing real module history and prove GitHub mechanics, not CiCd delivery. On 2026-11-15 the human deferred meaningful PR "Update branch" to story 11 because GitHub refused the historical-workflow head fixture before that operation could run. Record the three verified results and the unverified update for 10-2; its instructions temporarily prohibit Update branch. Before real pilot delivery, create a disposable product-only branch/PR from current main with unchanged workflows. After delivery introduces its real workflow changes on main, test that PR's meaningful Update branch with the same restricted credential and repeat product branching from fresh post-delivery main. Record exact pre-delivery base/head, delivery and post-delivery revisions, actual server results and cleanup; confirm or correct 10-2's restrictions before accepting story 11. Neither phase edits owned files or a module main ref, merges a probe PR, broadens credentials or treats fixture creation refusal as an Update branch result. The instruction block also forbids tests that assert workflow YAML, the only lasting control for CAP-10's rule, and skip markers such as `[skip ci]` on direct pushes.
  **Qualified by story 11, 2026-11-16:** Both post-delivery fresh-main product pushes passed the exact normal shared checker and succeeded with the restricted token. Both meaningful Update branch requests returned 202 and imported the actual delivered owned trees into the pre-delivery PR heads. Neither PR was merged; all probe refs are removed. This resolves the deferred permission observation, not the token-layer residual: the canonical instruction forbids importing owned CI/CD changes through Update branch and requires reapplying only product changes on current-main branches. The server allowance is stated accurately, without changing token permissions or the historical decision above. Exact revisions, outcomes and cleanup are in story 11's `post-delivery-update-branch.json`, `post-adoption-check.json` and `product-probe-cleanup.json` evidence.

- **The `hexalith-module` candidate gate (diagnostic HXP301).** Builds authenticates the dedicated issuer and consumer at the same immutable release commit. Enrollment starts empty. The [2026-12-27 owner exception](../../../docs/candidate-policy.md) retains the gate and its dedicated workflows through Story 27-1.
- **Skipping CodeQL on modules unchanged since the last analysis.** An optimization; revisit if nightly queue time matters.
- **Duplicate-scan threshold and early noise** from Python tooling in Memories and Tenants, until the gate rule deletes it. Tuned in story 9.

### Additive managed build-order interface

`HexalithIsolatedBuildContract` / `hexalith.isolated-build.v1` is an opt-in public
interface of the managed package producer. A nonshipping, non-test adapter may
name tracked source roots, exact build-order children, framework, namespaced
options and separate props/targets. The producer binds the declaration and
source bytes to the authenticated module revision and the actual active catalog,
retains strict locked restore/audits and preserves inherited release targets.
Only SDK-originated NuGet imports may be regenerated and compared against an
independent locked restore; arbitrary generated or authored imports are refused.
Legacy producer modes and ordinary project-reference property guards are unchanged.
The detailed interface/rationale and source-only evidence are recorded in
`evidence/16/implementation-and-verification.md`; this is shared generic support,
not a module-name exception or a qualification receipt that grants adoption.

Builds v6.2.0 adds a closed `buildProjects` alternative
`{id, project, isolatedContract}`. It requires managed `moduleManifest` authority,
committed descriptor/owner paths and the exact evaluated nonshipping adapter
shape and build-order references. Shared orchestration restores and builds the
adapter in separate SDK processes after the root solution, preserving distinct
SDK selections and canonical fixture outputs. Every isolated SDK invocation,
including preflight, disables node reuse so .NET 11's build server cannot share
resolver state. This route applies to CI, local
checking, Windows preparation and release preparation. Hooks only inspect or
execute the resulting product outputs. The existing finite-version build form
keeps its guards, private outputs and platform restrictions.

The same managed preparation lifetime retains an immutable producer inventory.
Unseeded consumer catalog selections use the existing SDK evaluator without
recording new entries or lock files in that inventory. Preseeded conditional
selections and ordinary legacy catalog caching retain their behavior. Neither
this declaration nor local source qualification grants adoption before the
implementing immutable Builds/CLI release is selected and qualified.

### Story 18 additive preparation and scan clarification (AD-3, AD-12, AD-14)

`npmWorkspaces: []` and `dotnetTools: false` become complete required fields only
at the next released schema/reader. Old tagged consumers remain unchanged. Paths,
committed manifests/locks, exact tool versions and install failures fail closed.
Node 24, locked npm without lifecycle scripts plus signature verification, trusted
NuGet tool restore and locked npm/built .NET Playwright preparation belong to
Builds. A hook adds only product inspection/execution and distinct consumer tests.
The nightly bump retains the default-only new-key rule.

Duplicate-scan closure adds JS/TS and literal npm/Playwright execution using a
controller-owned locked TypeScript 6.0.3 static parser. It includes complete test
workspaces and resolves relative/aliased imports and supported process literals,
without executing module configuration. Unresolved execution and unsafe paths
remain failures. Existing thresholds, limits, suppression rejection and
cross-module-only semantics are unchanged; `docs/duplicate-scan.md` specifies the
supported syntax and failure boundary.


### Story 26 prerequisite: authenticated build preparation (AD-12, AD-16, AD-17)

The shared preparation lifetime accepts optional `publishedBuilds: null`, mutually
exclusive with `moduleManifest`, selecting a committed closed historical signed
Builds handoff. Active accepted Builds/catalog authority remains independent of
the historical producer tag, source and catalog. Shared code authenticates release
metadata, manifest, archive/signature, extracted assemblies and executable before
project evaluation, revalidates identities and bytes on reuse and owns cleanup.
Only `HexalithBuildsPublishedToolRoot` and Release are producer exports.

Optional `buildProjects: []` declares at most 32 committed non-test compatibility
consumers, each with unique kebab-case `id`, safe `.csproj` `project` and finite
EventStore/Tenants/Memories version selections. Preparation is required. Shared
CI/local/release orchestration evaluates/restores/builds cases in order after the
root solution with unchanged strict package-mode flags and private SDK artifacts
paths. Cases never enter package discovery. Read-only product actions consume
`HexalithBuildProjects`, a validated JSON mapping from case IDs to private output
locations and selections, retained through the owning job. No hook builds or
privileged module callbacks are introduced; unsupported platform jobs fail closed.

Evaluated `HexalithVerifyPublishedPackage=true` enrolls a real packable project,
consistently across TFMs. The authenticated original release manifest carries
`verifyPublishedPackage: true` only when enabled. The existing publisher retains
every original nonsignature member digest in private state and requires a verified
public NuGet signature plus the identical nonsignature member body inventory.
ZIP encoding and the root `.signature.p7s` may differ. Unsafe/duplicate members,
changed bodies and unsigned packages fail before finalization. Verification uses
credential-free private processes and never runs module code.

These additions are source contracts pending central release and genuine Platform
qualification. Production pins, registrations, adoption and CAP-16 do not change.
