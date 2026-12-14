# Story 21 — `Hexalith.Parties` Preparation Qualification & Push Evidence (2026-12-14)

## Upstream Prerequisites Shipped

| Repository | Release / Tag | Commit SHA | Verification & Publication |
| --- | --- | --- | --- |
| `Hexalith/Hexalith.Builds` | `v6.17.6` (immutable release `480739295`) | `b29ee6fa6279d52e9b873a539eea546121ec9fc1` | Hosted CI [`49150704666`](https://github.com/Hexalith/Hexalith.Builds/actions/runs/49150704666) (9/9 jobs green), release [`49153111958`](https://github.com/Hexalith/Hexalith.Builds/actions/runs/49153111958) green; `Hexalith.Builds.Module.Cli 6.17.6` indexed on nuget.org (`SHA-512` `nAUn7QBaDpNhuUlBlHnEM+rjKwfXfe5IFzQGt8XMTdhNeEM/JiJpiTTAMnZhl3JQfZAOuypTu3Xp5fUo3ajxIA==`). |
| `Hexalith/Hexalith.Platform` | `v2.22.0` (release `480906192`) | `22ba1944e0840bd6ebaa5a986b7fd218d471e34f` | `Platform tuple CI preflight` [`49169382274`](https://github.com/Hexalith/Hexalith.Platform/actions/runs/49169382274), `Catalog builder consumer binding` [`49169382186`](https://github.com/Hexalith/Hexalith.Platform/actions/runs/49169382186), and `Qualified Platform source release` [`49178268683`](https://github.com/Hexalith/Hexalith.Platform/actions/runs/49178268683) all green. |
| `Hexalith/Hexalith.McpCli` | `v6.0.0` (unchanged) | `abb88af37388ad9daede3a0f01e48b507eeb1a29` | Retained unchanged; `Hexalith.Parties/scripts/verify-mcpcli-contracts.py` aligns `Hexalith.Commons.UniqueIds` via `CustomAfterDirectoryBuildProps` read from the candidate `.nuspec`. |

## Published `Hexalith.Parties` Preparation Commit

- **Repository:** `Hexalith/Hexalith.Parties` (`main`, unadopted — `.github/hexalith-ci.json` HTTP 404 before push)
- **Push credential:** `gh-module-agent` (AD-7)
- **Baseline `origin/main`:** `69aa8414d86935bf513cd2a158de1b82e8aff5ab`
- **Published commit:** `425ae050f743012c858038cb70e596c57540d183`
- **Published tree:** `26ea4c537147a715d877233ca577d5705ac50bfa`
- **Pre-push `git ls-remote`:** `69aa8414d86935bf513cd2a158de1b82e8aff5ab	refs/heads/main`
- **Post-push `git ls-remote`:** `425ae050f743012c858038cb70e596c57540d183	refs/heads/main`
- **Owned perimeter & non-Platform gitlinks:** Verified byte-, mode-, and OID-identical across `.github/workflows/*`, `.github/dependabot.yml`, `references/Hexalith.Builds` (`4335a9671d11b25daa3cb64bb803e6483c3e0b64`), and all other non-Platform submodules; `.github/hexalith-ci.json` absent.

## Exact-Input Pre-Adoption Substitute Verification

| Check | Scope | Result & Digest |
| --- | --- | --- |
| `scripts/gitlink-rc-gate.sh` | `--diff` and `--push-range` vs `69aa8414d86935bf513cd2a158de1b82e8aff5ab` | Passed (`references/Hexalith.Platform BUMP ok — validated-advance @ 22ba1944e084`); `--diff` SHA-256 `13140d6eefce5b5a718a3f592d2fb8183ce7691af6b5293b03ef20c3886981c1`, `--push-range` SHA-256 `f9880f619159e1ddf83dadc084be768a924e576e81d50f954705b600927da1cd` |
| Guard tools (`v6.17.6`) | `audit_lint`, `guard_actions`, `npm ci --ignore-scripts`, `npm audit signatures`, dual `commitlint` (Builds + Parties) | Passed; lock SHA-256 `6d5eb3e51a8cf1c7bdc0349444d8d09b4bc9f5a37d91447795008c09861fdb46`, raw message SHA-256 `cef2b658161f197a1fdc2b2ea3df549fd5b854b9f0ab770ea705c675a39cc3ed` |
| Exact-`425ae050` audited Release build | `Hexalith.Parties.Standalone.slnx` under `prepare_qualified_environment` (`v6.17.6`) | Passed (0 warnings, 0 errors) |
| `release_build.py` (exact `425ae050`) | 11 NuGet packages + 3 dual-RID Alpine OCI archives (`linux/amd64` + `linux/arm64`), version `4.1.0`, frozen timestamp `2026-12-13T19:00:00Z` | Passed — `parties` `712ccd6f8a4297b2512b78e87acd4a42826adcf45edfbd72343c840943d88cbc`, `parties-mcp` `2dd65733d3f4969ff5ab47fcee697ccd503c7f162a473c1bc6d62cf204d2359b`, `parties-ui` `a1ed0ac01cb5bc1a2ff5bdf7b09a9a28c7d315483a673f81cef2191d0ddcb243` |
| Post-delivery `v6.17.6` simulation — sealed native build | Disposable copy (`425ae050f743012c858038cb70e596c57540d183` + `references/Hexalith.Builds @ b29ee6fa6279d52e9b873a539eea546121ec9fc1`, never pushed) | Passed; receipt SHA-256 `32269b9ce9a2ed4de189c1c347cd0137b8c49812fae7f69653f4e00035ee0680` |
| Unit tests | All 16 unit test projects (`Hexalith.Parties.*.Tests`) | Passed (16/16 projects, 0 failures) |
| `.github/actions/after-unit-tests` | `hexalith-module validate`, `render-platform-declaration.py --check`, 5 Python contract suites (incl. `test_verify_mcpcli_contracts`), `test_restored_assets`, `tests/e2e` (`npm ci`, `npm audit signatures`, `test:config`, `typecheck`, Playwright Chromium `test:ui`) | Passed (`  83 passed (57.1s)`, Playwright stdout SHA-256 `23a1efcdb5720f10a707df308ffa514615934c9c6dfe16bcb52cb39cacaa3a62`, Python contracts SHA-256 `29ed633deabdacbad398d79f467fccdb1b4fd9d117065ad30425724a2457b3f3`) |
| Regular integration suites | `Hexalith.Parties.IntegrationTests`, `Hexalith.Parties.Runtime.IntegrationTests` | Passed (2/2 projects, 0 failures) |
| Live native `platform-package` | Run `fb094212ea974622b4c29667606f31bb` (sealed native build, isolated `HEXALITH_DAPR_HOME`) | Passed (`status=completed`, `exitCode=Success`, `remainingEmpty=true`, output SHA-256 `8df3edb7ee19b46991c4a754dd36ceabd57f3dc0bd84706095aa7f389e905f69`) |
| Live native `lifecycle-package` + `attached-lifecycle-package` | Owner run `7ddaf217ae944f91135e1d15e456f04e`, attached run `c426aa63e7c019047c80f87587336e6b` (attempt `1fcdbea6cc0635c4dbd1d7b0b0308db6`) | Passed (`owner exitCode=Success`, `attached outcome=passed`, `attached exitCode=0`, `leftoverWorkIds=[]`, `remainingEmpty=true`, output SHA-256 `4bb5c7cd8c2125cb80e64c379969674be3222ba45bf25d6f9ca84eebaa57e3e6`) |
| `tools/scan.py` & `tools/validate.py` preflight | Candidate `Hexalith.CiCd` registration (`v6.17.6`, `setup/Hexalith.Parties.yml`, `425ae050f743012c858038cb70e596c57540d183`) | `scan.py`: `Hexalith.Parties: pass` (35 selected files, 0 coverage gaps, 0 duplicates); `validate.py`: exit 0 (`global: true`, all 12 modules including `Hexalith.Parties: passed`) |
