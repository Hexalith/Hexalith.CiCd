# Story 22 Hosted Adoption and Acceptance — 2026-12-07

Decisions, exact revisions, run/release/artifact identities, and digests for the
completed migration of `Hexalith/Hexalith.Memories` (repository ID
`1188027961`) onto the shared `Hexalith.Builds` CI and release pipelines
(`R10`, `R16`, `CAP-13`, `CAP-16`).

## AD-21 Preconditions and Post-Adoption Cleanup

- **Pass 1 cutover (2026-12-06, maintainer terminal; [recon](ad21-recon-20261206.md)):**
  - Deleted 13 historical orphan tags (`v3.0.22`..`v2.6.8`) prior to creating
    active `v tags` ruleset (`id=28875044`). Retained active `main` ruleset
    (`id=15760772`) and reconciled `bypass_actors: []` in the maintainer's
    personal terminal via `verify_ad21.py --fix-main-bypass` (`before_count: 2`,
    `status: updated`; [post-adoption readback](ad21-post-adoption-readback-20261207.md)).
    Deleted classic `main` branch protection that blocked `hexalith-cicd` App
    (`id=179966090`, `selection=all`).
  - Confirmed `retention=90`, `codeql_default_setup=not-configured`,
    `automated_security_fixes=false`, `HEXALITH_RELEASE_PUBLISH_ENABLED=true`.
    `cursor` App (`id=182926560`) has `selection=selected`; GitHub REST API
    `/user/installations/182926560/repositories` returns `HTTP 403` under PAT,
    and the maintainer confirmed directly in GitHub Org App settings UI on
    2026-12-07 that `cursor` excludes `Hexalith.Memories`.
  - Created main-only `hexalith-release` environment (`branch policy id=69765771`)
    with module-scoped `HEXALITH_REGISTRY_USERNAME`/`HEXALITH_REGISTRY_PASSWORD`,
    granted the 5 shared org pull secrets/variable, and added the additive
    nuget.org Trusted Publishing policy (`release.yml` + `hexalith-release`,
    glob `Hexalith.Memories*`).
- **Pass 2 cleanup (2026-12-06/07):**
  - Maintainer ran Pass 2 cleanup in personal terminal: enabled
    `immutable_releases=True` (verified by live readback) and removed
    `Hexalith.Memories` from legacy org secrets `HEXALITH_ZOT_API_KEY` and
    `HEXALITH_ZOT_USERNAME`.
  - Live Zot cluster readback (`registry-distribution/distribution-registry-config`,
    rv `56044432`, SHA-256
    `6e039b913a87b198595a89ff2b0a67631051fbe0ca1fb41936d98bb59a18ea25`,
    `Deployment/distribution-registry` gen `36/36`, ready `1`):
    `hexalith-memories-publish` is present in `distribution-registry-htpasswd`,
    absent from `adminPolicy`, and scoped solely to `memories`, `memories-mcp`,
    `memories-access-telemetry`, `memories-access-telemetry-clock`,
    `memories-domain-service` (plus `/**`); `hexalith-legacy-publish` holds
    zero write grants on any `memories*` repository.
  - Maintainer confirmed removal of legacy nuget.org Trusted Publishing
    policies for `Hexalith.Memories` (retaining only `release.yml` +
    `hexalith-release`, `Hexalith.Memories*`). Legacy `NUGET_API_KEY`
    (`954800`) is expired and excludes `Hexalith.Memories`.
  - Interactive CodeQL triage (acknowledged AD-7 exception: executed via
    command-local `GH_CONFIG_DIR="$HOME/.config/gh"` after explicit interactive
    maintainer confirmation `"je confirme"`, rather than in the maintainer's
    own terminal; all subsequent GitHub admin writes stay strictly in the
    maintainer's terminal): dismissed 12 audited non-blocking alerts (`#5`,
    `#6`, `#7`, `#43` as `false positive`; `#44`–`#51` as `used in tests`) and
    deleted 118 stale `.github/workflows/codeql.yml:analyze` analyses. Alerts
    `#52`–`#54` were fixed in product commit `07577bf5` and auto-resolved by
    CodeQL.

## Post-Adoption Foreign-Content Preservation

Verified directly from Git objects in `references/Hexalith.Memories` across
pre-adoption `b9f19c9fb9b07ad8550145be706ad63fdfcb03a0`, first adoption
`1943ddf732b85bae5506adda81b3016f5751b1f4`, and current adopted `main`
`0abff155ee1ec24ed24d49afc2cda6866c1be071`:

| Path | Pre-adoption (`b9f19c9f`) | First adoption (`1943ddf7`) & Current (`0abff155`) | Diff (`b9f19c9f..1943ddf7`) |
| --- | --- | --- | --- |
| `.claude/settings.json` | `46967a5aa152da8fa268bf969a04b71207334449` | `b43411beca65b9342c2891a92e7915e1dd3d0bf9` | `+8 / -0` (additive deny entries; foreign hooks/settings preserved) |
| `AGENTS.md` | `19dbc0eb6c140075e28cf2b249510d7bc4e9fa76` | `6acc0aa25f7e0385970fe46b473b64ae4640084d` | `+51 / -0` (additive ownership block; foreign instructions preserved) |
| `CLAUDE.md` | `19dbc0eb6c140075e28cf2b249510d7bc4e9fa76` | `6acc0aa25f7e0385970fe46b473b64ae4640084d` | `+51 / -0` (additive ownership block; foreign instructions preserved) |
| `.github/copilot-instructions.md` | `19dbc0eb6c140075e28cf2b249510d7bc4e9fa76` | `6acc0aa25f7e0385970fe46b473b64ae4640084d` | `+51 / -0` (additive ownership block; foreign instructions preserved) |
| `.gitmodules` | `0e5fc4f3ede4671bb2436d2a872f15f8bfee03af` | `0e5fc4f3ede4671bb2436d2a872f15f8bfee03af` | `+0 / -0` (byte-identical) |

## Adoption, Delivery, and Stabilization Revisions

| Repository | Revision / Release | Purpose & Verification |
| --- | --- | --- |
| `Hexalith.CiCd` | `49c0f64b07c7bed6a1529c61f294c3f350f24b04` | Registered `setup/Hexalith.Memories.yml`, `rendered/Hexalith.Memories*`, `references/Hexalith.Memories` (`b9f19c9f`), and 12 reviewed coverage gaps (`tools/scan-coverage-gaps.json` blob `c4fd3fc1e827346fb729c42db0bac87b4102b178`); full local `tools/validate.py` passed. |
| `Hexalith.Memories` | `1943ddf732b85bae5506adda81b3016f5751b1f4` | First App adoption commit via [Delivery 47674147233](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/47674147233) (attempt 2, `success`). |
| `Hexalith.Memories` | `b3385d9130d66273ff4e44928e0f399bca179999` | Keep `.github/hexalith-ci.json` LF in `.gitattributes`. |
| `Hexalith.Builds` | `v6.16.0` (`53afd9e9f88fc6c18533769b4c80dd6028d38feb`) | Trim trailing whitespace on `dapr --version` (`ci_rollout.py`) and tolerate CRLF checkout of `.github/hexalith-ci.json` (`ci_environment.py`); [CI 47681889559](https://github.com/Hexalith/Hexalith.Builds/actions/runs/47681889559), [Release 47683723520](https://github.com/Hexalith/Hexalith.Builds/actions/runs/47683723520); bumped in `Hexalith.CiCd` `a9beca30` ([Delivery 47685987001](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/47685987001)). |
| `Hexalith.Memories` | `925cf7fe869b0bb0dbd857548d197e40adf7f833` | Resolve `kubectl` from `PATH` in `test_owner_discovery.py`. |
| `Hexalith.CiCd` | `d7cf8b48383b3942e9318926d081e94c25571e9d` | Pin `sqlImage` to ADR 27.1-001 `linux/amd64` child digest (`0377e72c...`); [Delivery 47692869898](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/47692869898) -> `572c637c`; [Memories CI 47693479381](https://github.com/Hexalith/Hexalith.Memories/actions/runs/47693479381) `success` (`31m 48s`). |
| `Hexalith.Memories` | `07577bf5356a3a87fabf98a82b56adbd1a513738` | Enforce TLS 1.2 in `test_github_approvals.py` (`#54`) and linear-time semver regex in `bmod_utils.py` (`#52`, `#53`); `check.py` passed; [Memories CI 47713797507](https://github.com/Hexalith/Hexalith.Memories/actions/runs/47713797507) `success` (`33m 50s`). |
| `Hexalith.Memories` | `949f7c0024e6fe0891669107fffe86fe1621f151` | Enroll all 5 container `.csproj` files (`HexalithPublishContainer=true`) and dual-platform Alpine RIDs (`linux-musl-x64;linux-musl-arm64`) in `Directory.Build.targets`; `check.py` passed; [Memories CI 47785796462](https://github.com/Hexalith/Hexalith.Memories/actions/runs/47785796462) `success`. |
| `Hexalith.Builds` | `v6.16.1` (`b8ef4c255318e08d0d18515541ce93885983cb74`, release `472068320`, `immutable: true`) | Human-approved Option 1: gate legacy pre-adoption `memories_release.py` companion flow on companion presence in `release_draft.py`/`release_publish.py` so adopted `Hexalith.Memories` uses standard release publishing; [CI 47786582551](https://github.com/Hexalith/Hexalith.Builds/actions/runs/47786582551), [Release 47790373581](https://github.com/Hexalith/Hexalith.Builds/actions/runs/47790373581). |
| `Hexalith.CiCd` | `8abcda969286b274557e22b779f07de8996fd5e3` | Bumped `builds-version` to `v6.16.1` (`check_global.py --suites pin` passed); [Delivery 47794067924](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/47794067924) -> `0abff155ee1ec24ed24d49afc2cda6866c1be071`; [Memories CI 47797270358](https://github.com/Hexalith/Hexalith.Memories/actions/runs/47797270358) `success` (`34m 46s`). |

## Qualifying Central Nightly and Duplicate Scan (CAP-13, CAP-16)

- **Central Nightly (`qualify-bump=false`):** [47803185970](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/47803185970) (attempt 1, `workflow_dispatch`, CiCd head `8abcda969286b274557e22b779f07de8996fd5e3`), artifact `hexalith-nightly-nightly-1` (`id=16054803266`, `sha256:60b4285a8a013062c9ed71392e1eb3c84d1f7270cbd7e2d1966f8b176dcade95`).
- **Duplicate Scan:** [47803205248](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/47803205248) (CiCd head `8abcda969286b274557e22b779f07de8996fd5e3`), artifact `hexalith-nightly-scan-1` (`id=16053185847`, `sha256:68d514d10aeefb1b20d01a81672ba7055698b76dc4aaa3360f0963a660751c64`): `Hexalith.Memories` at `0abff155ee1ec24ed24d49afc2cda6866c1be071` — 59 files, 0 duplicate findings, 20 observations, exact 12 accepted reviewed coverage gaps (`unused: 0`).
- **Memories Release:** [47803494570](https://github.com/Hexalith/Hexalith.Memories/actions/runs/47803494570) (`attempt 1`, `conclusion: success`, `outcome: published`):
  - `Release CodeQL (csharp)`: `success`
  - `Release CodeQL (python)`: `success`
  - `Prepare and run nightly hook`: `success`
  - Published immutable GitHub Release **[`v4.2.0`](https://github.com/Hexalith/Hexalith.Memories/releases/tag/v4.2.0)** (`id=472175295`, `immutable: true`, `author: github-actions[bot]`, `target: 0abff155ee1ec24ed24d49afc2cda6866c1be071`, release artifact `16054101154`, `sha256:57667a64c3bba52bb1f0738445d24bc6544e81816f83106bc095a3209e0fb428`):
    - **10 NuGet packages:** `Hexalith.Memories.{Aspire,Cli,Client.Rest,Contracts,EventStore,EventStoreExtensions,Mcp,Redis,ServiceDefaults,Telemetry}`
    - **5 dual-platform OCI containers:** `memories`, `memories-access-telemetry`, `memories-access-telemetry-clock`, `memories-domain-service`, `memories-mcp`
- **Acceptance verdict:** `python3 -I tools/nightly_acceptance.py --run 47803185970 --module Hexalith.Memories` exited `0` (`verdict: pass`, `reasons: []`). Identity-only receipt: [nightly-acceptance-receipt-20261207.json](nightly-acceptance-receipt-20261207.json).
