# Story 21 preparation publication — 2026-12-12

Published the Story 21 Parties Builds `v6.17.3` (`EventStore 6.0.0` cohort)
product preparation (`496df9d0569c612b6815b8fae60ef658c3d4aee7`) and its
follow-up RC-gate signoff / script / architecture doc fix
(`42dd003b7026e59734dacb99a550bd889341a044`) onto fresh `Hexalith.Parties`
`origin/main` under the approved Story 21 pre-adoption substitute
([spec-21-migrate-parties.md](../../../../implementation-artifacts/spec-21-migrate-parties.md))
and the 2026-12-12 human lane and blocker decisions.
This is a product preparation push only; Parties remains unadopted, and
registration, AD-21 provisioning, Platform release-tag alignment, App adoption,
hosted CI, and nightly acceptance remain open.

## Exact identities

| Input / Output | Identity |
| --- | --- |
| Fresh Parties base (`origin/main`) | `fca671a38e494f68b5fa832731687859ee952b88`, tree `e215909ee9f59a6f176835b736499e9d8aaaefe9` (unadopted: `.github/hexalith-ci.json` HTTP 404) |
| Initial published Parties commit | `496df9d0569c612b6815b8fae60ef658c3d4aee7`, tree `b54e3b48b31669077530385b3923320a8cceb546` (`build(deps): align Parties product build and tests with Builds v6.17.3 cohort`, raw message SHA-256 `d2d9032aca4efe777f5385b7175e9ad63a4f9b60a5e666918a4ab954625db7d5`) |
| Final published Parties commit (`origin/main`) | `42dd003b7026e59734dacb99a550bd889341a044`, tree `9a690445398a1403c598d5343beb4c0c488991dc` (`fix(deps): sign off McpCli v6.0.0 gitlink, forward catalog McpCli version, and align architecture doc`, raw message SHA-256 `545b3aec5653c568d58a4d45c35fdaa24789fa769eb3ea9ab12a848f9d5005f0`) |
| Push profile | `gh-module-agent` (`GH_CONFIG_DIR="$HOME/.config/gh-module-agent"`, `GH_TOKEN`/`GITHUB_TOKEN` unset, `https://github.com/Hexalith/Hexalith.Parties.git`) |
| Immutable Builds release | `v6.17.3`, commit `790220851f5af95b5f1ec659bb05fb5636d518f2` (`draft: false`, `prerelease: false`, `immutable: true`, author `github-actions[bot]`, published `2026-12-12T10:53:50Z`) |
| Builds guard `package-lock.json` | Blob `26dd11b8b9627210faba13b9d14fb1a35ca0674a`, SHA-256 `6d5eb3e51a8cf1c7bdc0349444d8d09b4bc9f5a37d91447795008c09861fdb46` |
| Authorized `Hexalith.McpCli` release | `v6.0.0`, commit `abb88af37388ad9daede3a0f01e48b507eeb1a29` (`draft: false`, `prerelease: false`, `immutable: true`, author `github-actions[bot]`, published `2026-12-06T14:30:49Z`, `git ls-remote` verified `refs/tags/v6.0.0`) |
| Exact e2e Node runtime | `node-v26.13.1-linux-x64.tar.xz` (`node v26.13.1`, `npm 11.20.0`), SHA-256 `5c063e46bab0fbc1c17cc445d7ff129cbdcd0471be6ed83b6ab864f8143bc864` |
| Runners | Disposable stdlib Python 3 qualification jobs under `run-with-temp` (`$TMPDIR` isolated clones, `-c submodule.recurse=false`, private NuGet/npm caches); exported committed Builds `v6.17.3` `Github/lib/{audit_lint,expected_state,guard_actions,guard_tools}.py`; `.NET SDK 11.0.100`; `bash`; `node v26.13.1`/`npm 11.20.0` |
| Combined qualification summary digests | `496df9d0` full suite SHA-256 `caa4f94764c418d532fb1ba00660cef0a338615318108beaf64874e93a17918c`; `42dd003b` follow-up SHA-256 `98cb3f72b52c70578c5bac3c2057cedb2b19684edf5e05d29d54bc661a911a56` |

## Changed product entries (`fca671a3..42dd003b`, 21 paths)

- `.gitlink-signoff.tsv` (`100644`, `b08e63c966eabaae7c59a5244d0c1abd7f8f14e3` in `42dd003b`)
- `Directory.Build.props` (`100644`, `1ac7aea0b890768217d30a6e28e2c383f7ed68fb`)
- `Directory.Build.targets` (`100644`, `6007905fd8a4eddc19d20df9a78af1dab27c9371`)
- `Directory.Packages.props` (`100644`, `beeb7ba104c6082508235bd9d4858a3a6f333304`)
- `Directory.Solution.targets` (`100644`, `75a005407a2586b8943e61b31e9bb7f7439edcfd`)
- `docs/architecture.md` (`100644`, `74a77118afa2857e641983e43ef1ff640c88c92f` in `42dd003b`; `b3ad73ba` in `496df9d0`)
- `docs/project-overview.md` (`100644`, `1f5879a790322e564f1c18093a167b714185c091`)
- `references/Hexalith.McpCli` (`160000`, `ba23f791efefcb4a9a82a73330f6dfad583e5a86` -> `abb88af37388ad9daede3a0f01e48b507eeb1a29`)
- `scripts/PartiesHostedRuntime.props` (`100644`, `2218ac566493fa6ca3d86a7da7e2284fbfc69283`)
- `scripts/PartiesRuntimeGraph.props` (`100644`, `048ef1fd09c898bbd45429c1b3e439e06b127f81`)
- `scripts/prepare-aspire-runtime-hosts.sh` (`100644`, `a8761f65c4a2c80d9e4db67588a37c70eff57e78` in `42dd003b`)
- `scripts/prepare-native-admin-ui-artifact.py` (`100644`, `ee55e1c1bc3683561be5a71a3603c192c15ee142`)
- `src/Hexalith.Parties.Aspire/Hexalith.Parties.Aspire.csproj` (`100644`, `e76b05e5bbe3896520bee4948af96acce70fa327`)
- `tests/Hexalith.Parties.Ci.Tests/AspireRuntimePreparationTests.cs` (`100644`, `7c1794f85fd85edc8206445c6e7e774aa2e42c27`)
- `tests/Hexalith.Parties.Ci.Tests/CommonsHttpRestoreRoutingTests.cs` (`100644`, `2b6b6f878ba7efac7730f23724f52473340e31ab`)
- `tests/Hexalith.Parties.Ci.Tests/MemoriesRefreshCompilationTests.cs` (`100644`, `b32c06321b682025985b97d49427fac3dfc9dfe2`)
- `tests/Hexalith.Parties.Ci.Tests/StandaloneSolutionTests.cs` (`100644`, `b7a4ee51364a4107c5d8dbc08c538c2f810e7dcc`)
- `tests/Hexalith.Parties.Contracts.Tests/Hexalith.Parties.Contracts.Tests.csproj` (`100644`, `8996aa0bb4ca84cff934db6c44c4babba506da19`)
- `tests/Hexalith.Parties.EventStoreAdminUI.TestHost/Hexalith.Parties.EventStoreAdminUI.TestHost.csproj` (`100644`, `22261438cf00b594508ecda4bf920c4769d6aea4`)
- `tests/Hexalith.Parties.Tests/FitnessTests/RetainedCatalogViewTests.cs` (`100644`, `d56c277506e02dfe5e385c477301f65d39dbf150`)
- `tests/Hexalith.Parties.Tests/Gateway/EventStoreGatewayRoutingTests.cs` (`100644`, `0f4ed3de3b349ba0afb2e0401532187be6f3acf7`)

## Verified direct dependency gitlinks (`42dd003b`)

All 10 non-`McpCli` gitlinks (including owned `references/Hexalith.Builds`) are
byte-, mode-, and OID-identical to `fca671a3`; `references/Hexalith.McpCli`
advanced to immutable `v6.0.0` per the 2026-12-12 human renegotiation and is
signed off in `.gitlink-signoff.tsv`:

- `references/Hexalith.AI.Tools`: `592c4e12b91e014676a06290f3c426a29196a743` (unchanged)
- `references/Hexalith.Builds`: `4335a9671d11b25daa3cb64bb803e6483c3e0b64` (unchanged; `v6.16.2`)
- `references/Hexalith.CiCd`: `e48c9e9337389de4e0c1be5215b2d90353adf443` (unchanged)
- `references/Hexalith.Commons`: `69948bfd6b1efbd2a1a06d797cd03c9ea80a98dd` (unchanged)
- `references/Hexalith.EventStore`: `22a3557acda9fb4d1a1a7dbf7a68660a9b2f1969` (unchanged)
- `references/Hexalith.FrontComposer`: `90bd0f62c12412184299abade0dd91f18d8301fb` (unchanged)
- `references/Hexalith.McpCli`: `abb88af37388ad9daede3a0f01e48b507eeb1a29` (updated from `ba23f791efefcb4a9a82a73330f6dfad583e5a86` to `v6.0.0`; signed off in `.gitlink-signoff.tsv`)
- `references/Hexalith.Memories`: `91c34b00488070067e7a0564e40f795248161408` (unchanged)
- `references/Hexalith.Platform`: `f64f8d92d9badafbb4834d916e697b789507e0f8` (unchanged)
- `references/Hexalith.PolymorphicSerializations`: `2cfe7aafde70afc1594f6b741556621e15b3d212` (unchanged)
- `references/Hexalith.Tenants`: `c6c774f0a50bc096f496bd71a54f79cdb7476c97` (unchanged)

## Exact-input qualification outcomes — follow-up commit `42dd003b` (final tree `9a690445`)

All checks ran inside disposable standalone `run-with-temp` clones with
`-c submodule.recurse=false`, zero nested submodules initialized in
`references/Hexalith.Parties`, and private NuGet/npm caches under `$TMPDIR`.

| Check | Exact invocation | Outcome & output SHA-256 |
| --- | --- | --- |
| Owned-perimeter & gitlink invariance (`fca671a3..42dd003b` and `496df9d0..42dd003b`) | `run-with-temp python3` (`git ls-tree` + `git show` byte/mode/OID proof over 16 owned entries + 11 `references/*` gitlinks + `git cat-file -e :.github/hexalith-ci.json` absent) | Pass (16 owned entries + 10 non-`McpCli` gitlinks identical; `McpCli` = `abb88af3`; `.github/hexalith-ci.json` absent): `8bd102e78075bcb840fa3337ae0089deee66c495483c6d46b5bc28f41724b13a` |
| Builds `v6.17.3` locked guard npm install | `npm ci --ignore-scripts` (exported `79022085:Github/guard/package-lock.json`, SHA-256 `6d5eb3e5...`) | Pass: `93d3403dc37d5098772c8d0a535d62229fe76ce82ce8765d294e918e0cbb3115` |
| Builds `v6.17.3` guard npm signature verification | `npm audit signatures` | Pass: `ec0ba2c9d01b6ff73dc850155de7c1c34009d48a480cfaf720039399a31e1459` |
| Released Builds `v6.17.3` `audit_lint` | `audit_lint.lint(expected_state.tree_snapshot(..., '9a690445398a1403c598d5343beb4c0c488991dc'))` | Pass: `e242865972ed30fc570b217cf37c0516b0c667b0ac7a6f9cedaf9948f792635e` |
| Released Builds `v6.17.3` `guard_actions` | `guard_actions.lint(snapshot, Tools(tools_dir))` | Pass: `023e659d7c716bde56b9a6b4b88007f14a23dc83f2bcdf5ea671d1379b67c109` |
| Dual commitlint — Builds `v6.17.3` (`496df9d0..42dd003b`) | `node .../cli.js --config .../builds-v6.17.3/Github/guard/commitlint.config.mjs --color=false` + `Tools.lint_message` | Pass (0 errors, empty stdout/stderr): `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| Dual commitlint — Parties (`496df9d0..42dd003b`) | `node .../cli.js --config .../module-commitlint.config.mjs --color=false` | Pass (0 errors, empty stdout/stderr): `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| RC gitlink gate (`--diff`) | `bash scripts/gitlink-rc-gate.sh --diff fca671a38e494f68b5fa832731687859ee952b88` | Pass (`references/Hexalith.McpCli BUMP ok — validated-advance @ abb88af37388`): `608ec877cb026bf390534ef5eb272db73b4e54405b688cc6b2635bc5553fddc1` |
| RC gitlink gate (`--push-range`) | `bash scripts/gitlink-rc-gate.sh --push-range fca671a38e494f68b5fa832731687859ee952b88` | Pass (`references/Hexalith.McpCli BUMP ok — validated-advance @ abb88af37388 in 496df9d0569c`): `10f5040e8c32307a5bd6f0a1d60109a575674982837c86738e7324ab4a27c9e3` |
| Shell syntax check | `bash -n scripts/prepare-aspire-runtime-hosts.sh` | Pass: `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| Audited Release package-mode restore | `dotnet restore Hexalith.Parties.Standalone.slnx -p:Configuration=Release -p:UseHexalithProjectReferences=false -p:HexalithSourceMappingMode=package -p:HexalithBuildsRoot=$TMPDIR/builds-v6.17.3 -p:NuGetAudit=true -p:NuGetAuditMode=all -p:NuGetAuditLevel=low -p:TreatWarningsAsErrors=true` | Pass (0 warnings/errors): `a27e98354d3bff39c585e360b46337ec4de4ff67f162524931b487f3e2dddb61` |
| Audited Release package-mode build | `dotnet build Hexalith.Parties.Standalone.slnx -c Release --no-restore ...` | Pass (0 warnings/errors): `1d69abc343c15d3f8e8b1af083cb649197846161bd9f0857e00b387d7d87e300` |
| Targeted unit suite — `AspireRuntimePreparationTests` | `dotnet test --project tests/Hexalith.Parties.Ci.Tests/Hexalith.Parties.Ci.Tests.csproj --configuration Release --no-build --no-restore --filter-class Hexalith.Parties.Ci.Tests.AspireRuntimePreparationTests` | Pass (153/153, 0 failed, 0 skipped): `a5b3e32f73db68d6a19e9caf6ccf8ce5b0d08729f4669b450501ab0a99749ac9` |
| Targeted unit suite — `DocumentationFitnessTests` | `dotnet test --project tests/Hexalith.Parties.Tests/Hexalith.Parties.Tests.csproj --configuration Release --no-build --no-restore --filter-class Hexalith.Parties.Tests.FitnessTests.DocumentationFitnessTests` | Pass (10/10, 0 failed, 0 skipped): `25b48cfcd39d0bff1c70f86ae9ffa867ff59fe8d8e96e3dc0a6942b512be6f9e` |
| Pre-push fresh base & unadopted re-check (`42dd003b`) | `GH_CONFIG_DIR="$HOME/.config/gh-module-agent" git ls-remote origin refs/heads/main` + `gh api -i repos/Hexalith/Hexalith.Parties/contents/.github/hexalith-ci.json?ref=main` | Pass (`496df9d0569c612b6815b8fae60ef658c3d4aee7` + `HTTP/2.0 404 Not Found`): `61d0db17f15afe7a5cac4399a42fd85eac083de70efc126ceb41c1c15f12bdac` |
| Post-push remote readback (`42dd003b`) | `GH_CONFIG_DIR="$HOME/.config/gh-module-agent" git ls-remote origin refs/heads/main` | Pass (`42dd003b7026e59734dacb99a550bd889341a044`): `22109aedcf8a4710a288b897e30726b0607b2f4b25a2e18a7a888d777c991f94` |

## Full retained-suite qualification outcomes — base prep commit `496df9d0` (tree `b54e3b48`)

All 16 retained unit test projects and all `.github/actions/after-unit-tests`
checks ran on `496df9d0569c612b6815b8fae60ef658c3d4aee7` (the immediately
preceding commit; `42dd003b` modifies only `.gitlink-signoff.tsv`,
`scripts/prepare-aspire-runtime-hosts.sh`, and `docs/architecture.md`, verified
above).

| Required check | Outcome & output SHA-256 |
| --- | --- |
| Audited Release package-mode restore (`496df9d0`) | Pass (0 warnings/errors): `e736a90a3f90074ec6ae3efc5c150b46f57865a223dc1cda344366c751404b65` |
| Audited Release package-mode build (`496df9d0`) | Pass (0 warnings/errors): `fe75f84c2c2251a123fd87134239a366a3eb04514c4c05a38d8eeaf849342ab2` |
| `Hexalith.Parties.Aspire.Tests` | Pass (9/9, 0 failed, 0 skipped): `e9b96b19c2099d5002316ee7dfe6232bd84ecec84749c45e419033ad9d84f731` |
| `Hexalith.Parties.Contracts.Tests` | Pass (273/273, 0 failed, 0 skipped): `6100b2eb7c031c97b07d79f75d2f24a41f2bacaba331c560439b5bd97ef9f769` |
| `Hexalith.Parties.Authentication.Tests` | Pass (12/12, 0 failed, 0 skipped): `560a71cd3cc2dd0cf2e8e91e85b40d1b86cb6e1153fc4859938f5726e7cc6f25` |
| `Hexalith.Parties.Client.Tests` | Pass (347/347, 0 failed, 0 skipped): `5ebe1734b4166b28791d8e9cc1a27e113998792aba63591b33237e1c0c3af436` |
| `Hexalith.Parties.Server.Tests` | Pass (341/341, 0 failed, 0 skipped): `72c8956fb2889449f5db5cbe2f3a7aadbc4e9945210c05dc33ef644513a88e44` |
| `Hexalith.Parties.Projections.Tests` | Pass (466 passed, 1 pre-existing skipped, 0 failed): `068a93fcdd72b717f29749b4dc094775aa3d1e6d8b9a56f2708913554c8ca1f3` |
| `Hexalith.Parties.Security.Tests` | Pass (334/334, 0 failed, 0 skipped): `8253c8c1e93d8befaeb74f8bf59a206188f2feba18a442583636950e26999689` |
| `Hexalith.Parties.AdminPortal.Tests` | Pass (362/362, 0 failed, 0 skipped): `4e9c764e8834b7b830a58962966c593f25e194e4afc26455dd3665ded961adb3` |
| `Hexalith.Parties.ConsumerPortal.Tests` | Pass (141/141, 0 failed, 0 skipped): `6b73e96d9df60c9977b3bd0f5a93861c5a55829b82812bed17ae680d409bb26b` |
| `Hexalith.Parties.UI.Tests` | Pass (487/487, 0 failed, 0 skipped): `7f783de7f65210d45667c479f69a2d164bc7b65a2e98ed1091ab3acbfa56947f` |
| `Hexalith.Parties.Picker.Tests` | Pass (171/171, 0 failed, 0 skipped): `7057ea2e634a9d476dc545a88af215ead15cff304a8de24bd0e383cacc56c57b` |
| `Hexalith.Parties.Mcp.Tests` | Pass (94/94, 0 failed, 0 skipped): `8742e8cacfc69bf307281df57bbf4b319bc2c502472f8bd4f26660001a9b6f48` |
| `Hexalith.Parties.Tests` | Pass (2,990/2,990, 0 failed, 0 skipped): `4f7b07ef38f278330ee3847a189ae7329f8d1f6e7ec7f52031270124b9cb47c7` |
| `Hexalith.Parties.Sample.Tests` | Pass (66/66, 0 failed, 0 skipped): `46a16d575ae442a929f494f35bb890e97f85e0e59536f23d1dbfc9a0c9755856` |
| `Hexalith.Parties.Ci.Tests` | Pass (473/473, 0 failed, 0 skipped): `c7c3c3e82b6d11c6927f5b9fa99a5e01f369e88fa5240e89d0d8bcd181643791` |
| `Hexalith.Parties.Catalog.Tests` | Pass (20/20, 0 failed, 0 skipped): `40bae7fcb9e7b15c9abe755e40daf91234fb6092dd607a451b5a2028b6430601` |
| `after-unit-tests`: tool restore (`6.16.2`) & `hexalith-module validate` (4 manifests) | Pass (`validated: Success`): restore `92ce82828a3a8d176f72154e115d45ef38a56cfe7ffa2bb63c2a0c24f469f4e0`, validate `670f8f82620ce8ee37554566e6d02a245a5c0bab0f76359e0d2b35bed45cb199` |
| `after-unit-tests`: `render-platform-declaration.py --check` & 4 Python contract suites | Pass (66/66 OK): declaration `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`, contracts `ae7d520247d089113a693d97a02fc43e8b1ebb6fd50e6fb9faf2976ef4d89c60` |
| `after-unit-tests`: `test_restored_assets` (`CI=true`) | Pass (1/1 OK): `4861aa0db3aa10081f34e0d8a194d556418ef143afb9185ba32173745ed5d67a` |
| `after-unit-tests`: `tests/e2e` (`npm ci --ignore-scripts`, `npm audit signatures`, `test:config`, `typecheck`, Playwright `npm run test:ui`) | Pass (9 verified signatures, 6 attestations, `test:config` 0 failed, `typecheck` clean, Playwright **84/84 passed**): `npm ci` `2fbf0104c32d2b060cd81da4e74cffa15aa34b3e749a484801f748a29ebfbd8f`, signatures `43be682b5d8b8d7630dfd10bbfd7ae1e912599709cc86a67d401b8e052bbfe75`, `test:config` `7e2e87b97182fad4c13a85fa4b6749604d6cb441993d10f03e2de7cd3da8c1d9`, `typecheck` `9b5e7f499d4a7b0ba86c88c063ef897e384db99bc9cd1385f318d1a77104bbf5`, `test:ui` `58a09183f6de7dcb960fd9caeefcb0cb71c2c0968777296d0e61e3f2a0efa78b` |

## Explicit unrun / blocked boundaries (documented per human scope)

- **Default standalone Release build (`HexalithSourceMappingMode != 'package'`):** Blocked upstream on unreleased `references/Hexalith.Tenants` (`c6c774f0`, containing `6e2e2055` `ConfigurationKeyRequiredRejection`) vs latest published NuGet `Hexalith.Tenants.Contracts` `8.1.3` (`793d805d`), which fails `TenantProjectionHandler.cs(50,61)` with `CS0246` when `RuntimeArtifacts` builds `Hexalith.Tenants.csproj` with `HexalithUsePublishedSdkForHostedTests=true`. Pre-adoption build qualification is scoped to `HexalithSourceMappingMode=package` with Builds `v6.17.3` (matching shared CI).
- **`Platform.*` lifecycle suites:** Blocked on untagged `references/Hexalith.Platform` (`f64f8d92` / `HXW011`) and Platform `v2.20.0` owner-lock mismatch.
- **Live Dapr integration suites:** Out of scope for this pre-adoption preparation push.
- **Adoption & nightly status:** Parties remains unadopted (`setup/Hexalith.Parties.yml` absent); this push does not claim adoption, green hosted CI, or nightly acceptance (CAP-13/CAP-16).
