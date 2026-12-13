# Story 21 prerequisite: `Hexalith.Platform` Builds `v6.17.4` lock refresh — 2026-12-12

Refreshed `Hexalith/Hexalith.Platform` `main` to `Hexalith.Builds` `v6.17.4`
(`75991ae36de8a7f590953b91d9b13af64b4df45b`) under Story 21's approved minimal
Platform alignment decision (avoiding Story 26 CI/CD migration scope) and
Story 26's pre-adoption verification substitute so `Hexalith.Platform` can
publish a tagged release whose `eng/owner-packages.lock.json` matches the active
`v6.17.4` catalog (`EventStore 6.0.0`, `Memories 4.2.0`, `McpCli 6.0.0`,
`Tenants 8.1.3`, `Parties 4.0.3`, `Conversations 2.5.1`, `Folders 2.6.2`,
`Projects 2.2.0`).

## Exact identities

| Input / Output | Identity |
| --- | --- |
| Fresh Platform base (`origin/main`) | `bf8146280cb7f2e248f071814f04a7a3f8df632e`, tree `ad12ace88d7e179b30f1a591a43ea834b42de09d` (unadopted: `.github/hexalith-ci.json` HTTP 404) |
| Published commit 1 | `1ac1257ff2458d46a053223ac989fd51d144d932`, tree `02f53f6f4db005bb2488a125eda45893b540892a` (`build(deps): adopt Builds v6.17.4 and patch TestExtension cryptography audit`) |
| Published commit 2 (`origin/main`) | `9d2f20dafc0fdd461ca36576ff3a09261aea5926`, tree `b6e10ddd7ef6850b58c8dd639821269b07f2f342` (`build(deps): refresh Platform tuple locks and catalog counts for Builds v6.17.4`) |
| Push profile | `gh-module-agent` (`GH_CONFIG_DIR="$HOME/.config/gh-module-agent"`, `GH_TOKEN`/`GITHUB_TOKEN` unset) |
| Selected Builds release | `v6.17.4`, commit `75991ae36de8a7f590953b91d9b13af64b4df45b` |
| Hosted CI runs (`9d2f20da`) | [Platform tuple CI preflight 49014351397](https://github.com/Hexalith/Hexalith.Platform/actions/runs/49014351397), [Catalog builder consumer binding 49014351455](https://github.com/Hexalith/Hexalith.Platform/actions/runs/49014351455) |

## Changed entries (`bf814628..9d2f20da`, 13 paths)

All `.github/workflows/**`, `.github/dependabot.yml`, `.gitmodules`, `AGENTS.md`,
`CLAUDE.md`, `.github/copilot-instructions.md`, `.claude/settings.json`, and all
17 non-`Builds` `references/*` gitlinks remained byte-, mode-, and OID-identical
to `bf814628`.

- `.config/dotnet-tools.json` (`100644`, `bf45804cc8cca33e6bc907d1dbb8022e7b4138f1`)
- `eng/builds-tool.lock.json` (`100644`, `0de735adb40d7cd3a62f354075657877d7eca983`)
- `eng/builds-tuple.json` (`100644`, `307ddcf5af655744610f6f525026503298ce11b7`)
- `eng/cluster-management/rancher_running_restore_capture.py` (`100644`, `e1f18cc7aa2e43cc7ed87d15f882e83600d7dc8a`) — lazy-load `cryptography.hazmat.primitives.ciphers.aead.AESGCM` in live capture only so clean PyYAML-only CI venv passes all 494 offline unit tests
- `eng/current-tuple-source.json` (`100644`, `5636a1fdf8b382297cf3a7985cdef061be8cd4a5`)
- `eng/owner-packages.lock.json` (`100644`, `31ffe3c14da48c34e00ed9c36162a923bafaa695`)
- `hexalith-platform.json` (`100644`, `b6cb8210832119dc12b31e8b907c791ce5f0de41`)
- `references/Hexalith.Builds` (`160000`, `75991ae36de8a7f590953b91d9b13af64b4df45b`)
- `src/Hexalith.Platform.Composition/Declarations/provenance.json` (`100644`, `cbc6c861df9845a2919d15e059b78424967539dc`)
- `tests/Hexalith.Platform.Composition.Tests/PlatformCurrentPackageArtifactTests.cs` (`100644`, `f3d32e434e36b8999aa50c9d7b6af7b69f19f41e`) — `Memories 4.2.0` owner catalog count `72/48` -> `73/49`
- `tests/Hexalith.Platform.Composition.Tests/PlatformReaderMutationControls.cs` (`100644`, `3daf018fa5ddd2f95451aaf9e5a604b8f83c71f3`) — `Memories 4.2.0` owner catalog count `72/48` -> `73/49`
- `tests/catalog-builder/verify_owner_package_lock_reader.py` (`100644`, `80219ca5ad06cb096b8181d7a124201aa4d114ee`) — `Memories 4.2.0` owner catalog count `72/48` -> `73/49`
- `tests/fixtures/Hexalith.Platform.TestExtension/Hexalith.Platform.TestExtension.csproj` (`100644`, `5bf4029355ba4c3c678b4367b4262b60ccacd219`) — `<PackageReference Include="Microsoft.Bcl.Cryptography" PrivateAssets="all" />` resolves `NU1903` (`GHSA-jhxf-6qff-p2jg`) while preserving the single-dependency `.nuspec` (`Hexalith.EventStore.DomainService`)

## Pre-push exact-input verification (`run-with-temp`, all 16 checks passed)

| Check | Outcome & log SHA-256 |
| --- | --- |
| `eng/builds_tool_lock.py` (NuGet verify + SHA-512) | Pass: `7d28bd87ad4280a12941b83373c0438e44e0824054379d4d3364587e20cb09b4` |
| `eng/owner_packages_lock.py` & `--check` | Pass: gen `eeb769c149968daebed8e2a3ff242e74e2b5270c3a14accc4c7742e2616c2a42`, check `260479c38b2738e18828b6dc642b0a51e01277892fbf0d84f46bf5573610db73` |
| Clean PyYAML-only venv `eng/cluster-management` (494 tests) | Pass: `d4e06a10d25e944acdca1cb7496089ddf5d31b329ace1626e92c118ea00bb7bc` |
| `eng/module_intake.py --check --against bf814628` | Pass: `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `eng/verify-platform-pins.py` | Pass: `b998d16b9d5dc095ddff622405b935827576bd2fbab510f840fb7b79453ead57` |
| `eng/builds_publication.py --revision HEAD` | Pass: `490076c239ee60303e93ed08a30871eb0acf1a40b0fee00af531abb5c04dbcf7` |
| 19 `eng/test_*.py` suites & `eng/ext-host-1` tests | Pass: `e7c27beb1c6f15b56aec1ca2f498af3228de467c2937b9d5efef3af191f76bf3` & `336e819a87dfa4cfc3ab249e034e094d61a72ddc70db32bed3a2585a68326b01` |
| `tests/catalog-builder/verify_sdk_gates.py` (355 gates) | Pass: `7268d74be668fa0b693d66389e95d50f1cd22540b32b14dc50e65d46e207990d` |
| `CatalogBuilder` Release build (`-warnaserror`) | Pass: `ed5fced12f7a1d132b01b845a90599971f20cf950cca7dcd0fa65c96fd35d30b` |
| `verify_catalog_builder.py` & `verify_owner_package_lock_reader.py` (`73/49`) | Pass: `f8cbbc10ca0a1138c407bb375ded3c423aa8c0e55f0a97f5c709fb31557fadc5` & `57e526f225fafc30041d056365e65923a9c9de579a7523e52e870f3008f5f0b7` |
| `eng/run_tuple_ci.py --audit-only --suite current` | Pass: `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `Composition.Tests` Release build (`-warnaserror`) | Pass: `be6f4d3e928ef57bc4dc8288c5e6ac7e97563796801fdaac0a8cd3a90cc88564` |
| `TestExtension` `.nuspec` single-dependency check | Pass: `61d404ede859a473f9c37550fe3427eb67a9469205ef94155d5c45a15ae648db` |
| Builds `v6.17.4` locked guard npm (`npm ci --ignore-scripts` + `npm audit signatures`) | Pass: `ec0ba2c9d01b6ff73dc850155de7c1c34009d48a480cfaf720039399a31e1459` |
| Builds `v6.17.4` `audit_lint`, `guard_actions`, dual commitlint (`1ac1257f..9d2f20da`), owned-perimeter & 17-gitlink invariance | Pass: `8639d840c78f145d29449be32c89a1e23237f4af6af08fb69343157170de234d` |

## Follow-up: `Hexalith.Builds` `v6.17.5` (`System.Text.Json 11.0.1`) & `Hexalith.Platform` `93e5a2a1` (2026-12-13)

On `9d2f20da`, hosted [Catalog builder consumer binding 49014351455](https://github.com/Hexalith/Hexalith.Platform/actions/runs/49014351455) succeeded, while [Platform tuple CI preflight 49014351397](https://github.com/Hexalith/Hexalith.Platform/actions/runs/49014351397) passed `resolve-sources` and exposed three external/audit defects:

1. `apphost.cs` (`agents-local-scaffold`) hit `NU1903` on `System.Text.Json 11.0.0` (`GHSA-jhxf-6qff-p2jg`, `GHSA-mr7c-36pq-2g89`) and transitive `Microsoft.Bcl.Cryptography 10.0.2`, while `eng/verify-platform-pins.py` requires `apphost.cs` `System.Text.Json` to match `Hexalith.Builds:Props/Directory.Packages.props`.
2. `eng/test_source_sdk_propagation.py` (`restore_edge` synthetic `ManagePackageVersionsCentrally=false` `RestoreOwner.csproj`) hit `NU1903` on transitive `Microsoft.Bcl.Cryptography 10.0.2`.
3. `eng/test_verify_works_host.py` missed `patch('verify_works_host.works_managed_runtime.inventory', ...)` in 3 unit tests, failing when `ubuntu-latest` upgraded its installed `.NET` runtime to `11.0.1`.

### Published follow-up identities

| Input / Output | Identity |
| --- | --- |
| `Hexalith.Builds` `main` security patch | `ff45e876574d22115305f4a7615bec0171e02fb8` (`System.Text.Json 11.0.1`) -> `fd265f672b1c6413aabc138ea89c6cf98c1ccd5a` (audit refresh); [Builds CI 49082727682](https://github.com/Hexalith/Hexalith.Builds/actions/runs/49082727682) success; [Builds Release 49084541503](https://github.com/Hexalith/Hexalith.Builds/actions/runs/49084541503) published immutable `v6.17.5` (`github-actions[bot]`) |
| `Hexalith.Platform` `main` follow-up | `93e5a2a1dc6d678e5ab8fdc3155a83f01d34507b` (tree `55928e021281bca2e29f12d3430b6952890a7a3b`, 8 paths: `.config/dotnet-tools.json`, `apphost.cs`, `eng/builds-tool.lock.json`, `eng/builds-tuple.json`, `eng/test_source_sdk_propagation.py`, `eng/test_verify_works_host.py`, `hexalith-platform.json`, `references/Hexalith.Builds` -> `fd265f67`) |
| `93e5a2a1` pre-push verification digests (`run-with-temp`, all passed) | `builds_tool_lock.log` `50584e7af6cbd4c5837922a79aa9d47b4d1cc9c8d687cf519f35941b97fafff9`; `owner_lock_check.log` `1a4eb322501c606aabae33bf0797238367ea662e2cc5710e7b53f251016b4e6b`; `verify_pins_and_pub.log` `b024cf55dd23443fd4d33dc057ec1cd61502920adecee6aa789841ba2b709903`; `apphost_build.log` `616aa7e3e28b060f3d973f0c7f19a5d439961b0697cdee199e2a4aed2744468f`; `works_host_tests.log` `3ced8d1d78888a02e261966a796aaa739604e0afcc3adf49ee489b0c692bd8a8` (94/94 under simulated `.NET 11.0.1`); `source_sdk_propagation.log` `d97e74413b404e7ba9ef796ce44d72a9fc26c8a5c002f93da88eac8b0f750b97` (30/30); `catalog_and_tuple_audit.log` `dde0f24a13564bf82dc76594fc4a0fb393890b68dbd95237b6c7aba1e6d891db`; `policy_and_perimeter.log` `a908563d34e15ced01e150fac9eb4273193f0c0592f148916b3ba84143d929fa` |
| Hosted CI runs (`93e5a2a1`) | [Catalog builder consumer binding 49087085240](https://github.com/Hexalith/Hexalith.Platform/actions/runs/49087085240), [Platform tuple CI preflight 49087085271](https://github.com/Hexalith/Hexalith.Platform/actions/runs/49087085271) |
