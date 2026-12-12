# Story 21 readiness, AD-21 readback, and Builds v6.17.3 qualification — 2026-12-12

Story 21 remains **blocked** and `in-progress`. Both required Builds capabilities
(frozen publisher-created timestamp support and Story `31-1` multi-profile
`nativeBuildReuse` / `nativeAttachedProfiles`) are now shipped in CiCd's
selected `builds-version` (`v6.17.3`, commit
`790220851f5af95b5f1ec659bb05fb5636d518f2`), and all 11 NuGet packages plus all
3 container identities (`parties`, `parties-mcp`, `parties-ui` across
`linux-musl-x64` and `linux-musl-arm64`) are discovered cleanly by `v6.17.3`
`release_build.discover_projects`. However, AD-21 maintainer preconditions,
migration order, a frozen-spec qualification lane conflict, Platform release-tag
provenance, and live `Hexalith.Parties` product build defects on `v6.17.3` block
registration, adoption, and delivery.

## Exact inspected inputs

| Input | Identity |
| --- | --- |
| CiCd inspected revision / current `HEAD` (`origin/main`) | Inspected at `03f7174f38cd89f3fa656ad72235ddd9765f16ec`, current `HEAD` `871de6e85c35aa9a58155a8688154f78baf39e9b` (both `builds-version` = `v6.17.3`) |
| Selected Builds `v6.17.3` | Commit `790220851f5af95b5f1ec659bb05fb5636d518f2` (catalog: EventStore `6.0.0`, Memories `4.2.0`, McpCli `6.0.0`, FrontComposer `6.4.0`, Tenants `8.1.3`, Commons `3.0.7`, `Microsoft.Bcl.Cryptography` `11.0.1`) |
| Live `Hexalith/Hexalith.Parties` `origin/main` | Commit `fca671a38e494f68b5fa832731687859ee952b88`, tree `e215909ee9f59a6f176835b736499e9d8aaaefe9` (unadopted: `.github/hexalith-ci.json` HTTP 404) |
| Parties `origin/main` direct gitlinks | Builds `4335a9671d11b25daa3cb64bb803e6483c3e0b64` (`v6.16.2`), EventStore `22a3557acda9fb4d1a1a7dbf7a68660a9b2f1969`, Tenants `c6c774f0a50bc096f496bd71a54f79cdb7476c97`, Memories `91c34b00488070067e7a0564e40f795248161408`, Platform `f64f8d92d9badafbb4834d916e697b789507e0f8`, FrontComposer `90bd0f62c12412184299abade0dd91f18d8301fb`, Commons `69948bfd6b1efbd2a1a06d797cd03c9ea80a98dd`, McpCli `ba23f791efefcb4a9a82a73330f6dfad583e5a86` |
| Latest tagged `Hexalith.Platform` release | `v2.20.0`, commit `3da7273fb1458db12b7a2e69dddf7fe7653a3e52` (Builds pin `2a7c80630e4fe2a13b322fd4c1d9410adf64fa9a` / `v6.15.3`; `owner-packages.lock.json`: EventStore `6.0.0`, Memories `4.1.5`, McpCli `5.0.3`, Tenants `8.1.3`, Conversations `2.4.2`, Folders `2.6.1`) |
| `Hexalith/Hexalith.Parties` tag `v1.2.0` | Commit `cdd72b1d4a73013b04e909b5e3d82b59e61386d1` (`2026-10-07T10:22:59Z`, `fix(release): enable NuGet trusted publishing`); GitHub Release HTTP 404; NuGet.org `Hexalith.Parties.Contracts` `1.2.0` **exists** |

## AD-21 read-only preflight (`gh-cicd-agent`, no personal login)

Profile check: `GH_CONFIG_DIR=~/.config/gh-cicd-agent`, `GH_TOKEN`/`GITHUB_TOKEN`
unset. Positive control against adopted `Hexalith/Hexalith.Memories` confirmed
this profile reads both `environments` (`copilot`, `hexalith-release`,
`production`) and `rulesets?includes_parents=true` (`main`, `v tags`).

| Check | Verdict on `Hexalith/Hexalith.Parties` |
| --- | --- |
| `environments/hexalith-release` | **Proven absent** (HTTP 404; `environments` contains only `production`). |
| Branch (`main`) and tag (`v*`) rulesets | **Proven absent** (HTTP 200, `[]`). |
| Unmatched `v1.2.0` tag assessment | **Published NuGet version without GitHub Release**: `refs/tags/v1.2.0` -> `cdd72b1d` matches published NuGet.org `Hexalith.Parties.Contracts` `1.2.0` (19 versions through `4.0.3`). Do not delete as an unpublished orphan without maintainer disposition before setting the `v*` tag ruleset and immutable releases. |
| Repo settings (`artifact-and-log-retention`, `immutable-releases`, `code-scanning/default-setup`, `automated-security-fixes`, `branches/main/protection`, `actions/variables`, `actions/secrets`, `code-scanning/analyses`, `code-scanning/alerts`), `orgs/Hexalith/installations`, org secrets/variables grants, Parties-only Zot push identity, scoped `Hexalith.Parties*` NuGet Trusted Publishing policy | **Unverified (HTTP 403 under `gh-cicd-agent`)** — requires an explicitly authorized interactive maintainer session and nuget.org/Zot administration (AD-7 prohibits using the maintainer personal `gh` login in unattended sessions). |
| Adoption order (`docs/ordered-module-adoption.md`) | `Hexalith.FrontComposer` (Story 24) and `Hexalith.Tenants` remain unadopted (`setup/Hexalith.FrontComposer.yml` and `setup/Hexalith.Tenants.yml` absent). |

## Disposable `run-with-temp` qualification on `fca671a3` + Builds `v6.17.3`

All checks ran in isolated `run-with-temp` standalone clones with
`-c submodule.recurse=false` and private NuGet caches under `$TMPDIR`. No remote
mutation, push, registration, delivery, or owned-perimeter edit occurred.

| Check | Outcome |
| --- | --- |
| Builds `v6.17.3` `audit_lint` on exact `fca671a3` tree | **Pass** |
| Builds `v6.17.3` `guard_actions` on exact `fca671a3` tree | **Pass** |
| Builds `v6.17.3` `docs_check` (`warn` mode) | **Pass (1 warning)**: `README.md` is 381 lines (`D-LENGTH` target 150). |
| `dotnet tool restore` + `hexalith-module validate` (Parties + EventStore + Tenants + Memories manifests) | **Pass** (`validated: Success`). |
| Builds `v6.17.3` `discover_test_projects` on `Hexalith.Parties.Standalone.slnx` | **21 test projects discovered** (including `Platform.IntegrationTests`, `Platform.LifecycleTests`, `Platform.AttachedLifecycleQualification.Tests`, `Runtime.IntegrationTests`, `IntegrationTests`, `Aspire.Tests`, `Ci.Tests`). |
| Builds `v6.17.3` `release_build.discover_projects` on `Hexalith.Parties.Standalone.slnx` | **Pass**: 42 total projects, 11 packable packages (`AdminPortal`, `Aspire`, `Authentication`, `Client`, `ConsumerPortal`, `Contracts`, `EventStoreExtensions`, `Picker`, `Projections`, `Security`, `Testing`), 3 containers (`parties`, `parties-mcp`, `parties-ui`) each with `('linux-musl-x64', 'linux-musl-arm64')`. |
| CiCd `scan_discovery` on `fca671a3` `.github/actions/` | **35 files selected**, 6 existing test-boundary observations (non-TS checks clean; JS/TS parser requires the locked `tools/jscpd` TypeScript 6.0.3 runtime). |
| Audited Release package-mode restore & build without `HexalithSourceMappingMode=package` (default + `-p:HexalithEventStoreVersion=5.8.0`) | **Fail** (restore SHA-256 `a0026fa5c859dbdb5635e9b61dffa55d08c16ce2bf1cf03db7ad660cd172419f`, build SHA-256 `5f0f48ce7012442e3d48b466b5bb2d91d7ce59cf092147115a2f7dd2bf6f131b`): `NU1903` high-severity advisory `GHSA-jhxf-6qff-p2jg` (`Microsoft.Bcl.Cryptography` `10.0.2`) in `Hexalith.Parties.Aspire` and `references/Hexalith.Memories` runtime projects, plus `EventStore` `6.0.0` source incompatibility against `5.8.0` fallback packages. |
| Audited Release package-mode restore & build with `-p:HexalithSourceMappingMode=package` on Builds `v6.17.3` catalog | **Fail** on `Hexalith.Parties.Aspire` `NU1903` (`Microsoft.Bcl.Cryptography` `10.0.2`, `GHSA-jhxf-6qff-p2jg`) because `src/Hexalith.Parties.Aspire/Hexalith.Parties.Aspire.csproj` sets `<CentralPackageTransitivePinningEnabled>false</CentralPackageTransitivePinningEnabled>`, opting out of Builds `v6.17.3`'s `11.0.1` transitive pin. |
| Same package-mode probe with `CentralPackageTransitivePinningEnabled=true` in `Hexalith.Parties.Aspire` (disposable diagnostic only) | **Restore passed** with `NuGetAudit=true` / `all` / `low` and `TreatWarningsAsErrors=true`. **Build failed on exactly 2 remaining product errors**: (1) `tests/Hexalith.Parties.Contracts.Tests/McpCliCatalogTests.cs(4,23)` `CS0234` (`Hexalith.McpCli.Core` hint path evaluates `$(HexalithMcpCliVersion)` in `.csproj` body before `Directory.Packages.props` import when not supplied via props/CLI; `Hexalith.McpCli` `6.0.0` nupkg still ships `tools/net11.0/any/Hexalith.McpCli.Core.dll` and `CatalogBuilder`), and (2) `tests/Hexalith.Parties.EventStoreAdminUI.TestHost/Hexalith.Parties.EventStoreAdminUI.TestHost.csproj(133,5)` (`The declared native Admin UI output is missing`) because `Hexalith.Parties.RuntimeArtifacts.csproj` skips external runtime source references when `HexalithSourceMappingMode == 'package'`. |

## Blocking items before registration and adoption

1. **Frozen spec qualification lane renegotiation (human decision required):**
   `story-migrate-parties-plan.md` (`<frozen-after-approval>`, 2026-12-04) pins
   Story 21 qualification exclusively to EventStore `5.8.0`. Live
   `Hexalith.Builds` `v6.17.3` and live `Hexalith.Parties` `origin/main`
   (`fca671a3`) have moved to EventStore `6.0.0` (with Memories `4.2.0` and
   McpCli `6.0.0` in `v6.17.3`). Human renegotiation is required to either
   update Story 21's qualification lane to the `v6.17.3` (`EventStore 6.0.0`)
   cohort or define an explicit alternative.
2. **AD-21 maintainer provisioning and readback:**
   Provision `hexalith-release` (`main`-only branch policy, Parties-only Zot
   push identity), additive `Hexalith.Parties*` NuGet Trusted Publishing policy,
   exact `main` and `v*` rulesets (after deciding `v1.2.0` disposition),
   `hexalith-cicd` App installation selection, `HEXALITH_RELEASE_PUBLISH_ENABLED`,
   90-day retention, stale CodeQL cleanup, and org secret/variable grants.
3. **Platform release-tag and owner-lock alignment (`HXW011`):**
   `Hexalith.Parties` `fca671a3` pins `references/Hexalith.Platform` to
   `f64f8d92d9badafbb4834d916e697b789507e0f8`, which has no `v<SemVer>` release
   tag (`module_preparation.py` and `PlatformIdentityResolver.cs` reject
   untagged Platform commits with `HXW011`). Even latest tagged `Platform`
   `v2.20.0` (`3da7273f`) locks `Memories 4.1.5` and `McpCli 5.0.3` rather than
   `v6.17.3`'s `Memories 4.2.0` / `McpCli 6.0.0`.
4. **Live `Hexalith.Parties` product fixes (via `gh-module-agent` under pre-adoption substitute):**
   - Resolve `NU1903` (`Microsoft.Bcl.Cryptography` `10.0.2` / `GHSA-jhxf-6qff-p2jg`) in `src/Hexalith.Parties.Aspire/Hexalith.Parties.Aspire.csproj` without weakening audits.
   - Ensure `Hexalith.Parties.Contracts.Tests` resolves `Hexalith.McpCli.Core.dll` cleanly after `Directory.Packages.props` evaluation on `McpCli 6.0.0`.
   - Reconcile `Hexalith.Parties.EventStoreAdminUI.TestHost` with `HexalithSourceMappingMode=package` (`RuntimeArtifacts` boundary).
   - Add `4.2.0` to `ConfigureMemoriesSourceCompilation` in `Directory.Build.targets` (currently capped at `4.1.5`).
   - Update `references/Hexalith.Platform` to a tagged Platform release matching the active cohort, and align `.config/dotnet-tools.json` (`hexalith.builds.module.cli` `6.16.2` -> `6.17.3` when cutover runs).
   - After App delivery replaces legacy workflows, retire legacy-only files still invoked by `.github/workflows/*.yml` (`tests/ci-lifecycle/`, `scripts/gitlink-rc-gate.sh`, `scripts/qualify-disposable-ci.py`, `scripts/observe-current-owner-startup.py`, `scripts/story-2-8-proof-observer.py`, root `package.json` & `package-lock.json`).
5. **Adoption order:** Confirm whether Parties waits for `FrontComposer` (Story 24) and `Tenants` per `docs/ordered-module-adoption.md` or is authorized to proceed independently once items 1–4 clear.

## Human decisions recorded 2026-12-12

- **Qualification lane:** Updated Story 21's frozen qualification lane from EventStore `5.8.0` to Builds `v6.17.3` (`EventStore 6.0.0` with its matching package cohort).
- **`v1.2.0` disposition:** Preserve tag `v1.2.0` (`cdd72b1d4a73013b04e909b5e3d82b59e61386d1`, matching published NuGet `Hexalith.Parties.Contracts` `1.2.0`) and create a matching GitHub Release before enabling the `v*` ruleset and immutable releases.
- **Adoption scope:** Adopt `Hexalith.FrontComposer` (Story 24) and `Hexalith.Tenants` (Story 23) as well.
- **Next execution:** Commit this readiness evidence and plan update locally, then start preparing the `Hexalith.Parties` product fixes for Builds `v6.17.3`.
