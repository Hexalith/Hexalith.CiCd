# Platform Builds v6.24.3 qualification and v2.32.0 handoff receipt for Story 1.319 · 26 December 2026

**Local qualification, hosted Platform `main` publication, and explicit maintainer / Parties-owner approval all succeeded. Ready for Story `1.320` handoff.** Tag [`v2.32.0`](https://github.com/Hexalith/Hexalith.Platform/releases/tag/v2.32.0) (release `498731760`, published `2026-12-26T18:34:14Z` by `github-actions[bot]`) peels to [`239c87adf2efd852dc8b7b35398b17df93fdb59a`](https://github.com/Hexalith/Hexalith.Platform/commit/239c87adf2efd852dc8b7b35398b17df93fdb59a) (tree `0501b34a5f948691234dcd01ff852f5b93e5bff4`). Both qualifying hosted `main` push attempts (`51980367822 · 1` and `51980367865 · 1`) passed and match the `published` source receipt in run `51990474211 · 1`. On `2026-12-26` (`19:44:48+01:00` / `18:44:48Z`), the maintainer and Parties owner explicitly approved `v2.32.0` (`239c87adf2efd852dc8b7b35398b17df93fdb59a`) as the replacement source for Story `1.320`. `Hexalith.Parties` was not edited during Story `1.319` and still signs off `v2.31.0` (`e942adf4814da7413e7f3168e1dd30b7247d5f66`) until Story `1.320` lands the matching `validated-advance` row.

This receipt records the [six resumption checks](../../../../initiative-cicd/tickets/epic-cicd/epic-cicd.md#resuming-platform-source-qualification) under the [2026-12-26 Builds v6.24.3 authority decision](../../../../initiative-cicd/tickets/epic-cicd/epic-cicd.md#builds-v6243-alignment-and-board-reconciliation), superseding the December 25 `v6.24.2` local bundle in [platform-alignment-1-319-2026-12-25.md](platform-alignment-1-319-2026-12-25.md). [Story 1.319](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-qualify-platform-source-with-the-released-tenants-packages.md) is `built` and ready for [Story 1.320](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-restore-parties-native-ci-with-the-qualified-platform-source.md) handoff (only the maintainer marks `done`). The [started plan](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-qualify-platform-source-with-the-released-tenants-packages-plan.md) body stays preserved as history (frontmatter status updated to `built` via `tickets.py`). Native CI (`1.320`) and migration acceptance (`1.21`) remain separate.

## 1. Release eligibility and baseline

I fetched fresh [Platform `origin/main`](https://github.com/Hexalith/Hexalith.Platform/commit/96645cb3b0b94bd599c117ce61d7b8c81d38dca8) (`96645cb3b0b94bd599c117ce61d7b8c81d38dca8`) and [`v2.31.0`](https://github.com/Hexalith/Hexalith.Platform/releases/tag/v2.31.0) (peeled commit `e942adf4814da7413e7f3168e1dd30b7247d5f66`) into a standalone clone under `TMPDIR=/var/tmp run-with-temp` with submodule recursion disabled and private NuGet caches. The merged [Story 1.322 test commit `fddcc60e`](https://github.com/Hexalith/Hexalith.Platform/commit/fddcc60e15cbbf125b4b9ee720c74bfbf54a995b) remains intact in `main` and in the final candidate, with all three repaired test blobs and modes unchanged (`100644`):

- `tests/Hexalith.Platform.Protection.Tests/RestrictedPrivateCommandReceivingTests.cs`: `6e055b862284ce95a29e63507e51c831c256fd2e`
- `tests/Hexalith.Platform.Secrets.Authority.Tests/AdministratorChannelTests.cs`: `4576d258990df76c3ec8e3185ba2698ccbe23c3d`
- `tests/Hexalith.Platform.Secrets.Runtime.Tests/IndependentEffectAdmissionTests.cs`: `d1be241ee09b44c0ed9e39d4873dd96e259a2aae`

`src/Hexalith.Platform.Protection/OwnedWorkloadProof.cs` retained blob `430a565df5ebc9b049cd5aad4a8a1ac8e3fcf468`. Platform's release configuration (`release.config.mjs`, blob `d88d60c28f7d55f7f3e298570c33567d3f84c393`) and lock (`package-lock.json`, blob `ca078fc782ffe33a13089189b3176ee9ea7069aa`) stayed unchanged. The locked `@semantic-release/commit-analyzer` `13.0.1` evaluated all four ranges truthfully:

| Range | Commits | Release classification |
| --- | ---: | --- |
| `v2.31.0..fddcc60e` | 1 | `no-release` |
| `v2.31.0..96645cb3` | 35 | `minor` |
| `96645cb3..239c87ad` | 4 | `patch` |
| `v2.31.0..239c87ad` | 39 | `minor` |

| Platform source in order | Commit | Tree |
| --- | --- | --- |
| Fresh `origin/main` base | `96645cb3b0b94bd599c117ce61d7b8c81d38dca8` | — |
| Tenants source pin (`v8.2.6`) and binding | `39faf252f4a26ebdfff6b8ec48c3c519b97e99ef` | `f47e9fa08d43bab49e4d1224751fc2580fcb7284` |
| Append-only intake (`conversations 2.6.1`, `parties 4.1.0`) | `5d4deb688c53fa78c456d90521e08df2b386a27e` | `c6eac2ca95a1413f86081f2307f63db315a02d27` |
| Protection P05 read-budget repair and tests | `03c85712c92683f31c33e44d1d72ef7657d1c147` | `8d128ada2a0cbdd7a288272e8423663d435d5497` |
| AppHost IdentityModel alignment and final candidate | `239c87adf2efd852dc8b7b35398b17df93fdb59a` | `0501b34a5f948691234dcd01ff852f5b93e5bff4` |

## 2. Authority and Builds v6.24.3 alignment

Pre-adoption Platform remains unadopted (no `setup/Hexalith.Platform.yml`, no `rendered/Hexalith.Platform/`, no `delivered/Hexalith.Platform`, no committed `.github/hexalith-ci.json`). Both Platform (`96645cb3` and `239c87ad`) and managed Parties (`126a4769` and current `origin/main` `af5ab8fceea7074f2dec767d678f4c5da121c3de`) select immutable [Builds `v6.24.3`](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.24.3) (`f2b7186a7c9e95a74236320d12aa7ef2db4b38e5`, props blob `927eda58372ad61dfdc92da750c1f0a5f20037d8`, declarations blob `eff1ea0883fcab0d4dd064b360ba1cf1e8e502de`). During qualification, `delivered/Hexalith.Parties` advanced from `558853d7` to `5ed97e7895485b132a3d9c81ed3726648e9284bd` with zero changes in `setup/` or `rendered/` (Parties rendered tree `7f0a0c34f5106e7cf359a2c0c2f76a005ea28e3f` unchanged), and Parties `main` updated `.config/dotnet-tools.json` to `6.24.3` (`af5ab8fc`) while leaving `references/Hexalith.Builds` at `f2b7186a` and `.gitlink-signoff.tsv` at Platform `v2.31.0`.

Under the [2026-12-26 authority decision](../../../../initiative-cicd/tickets/epic-cicd/epic-cicd.md#builds-v6243-alignment-and-board-reconciliation), [Story 1.26 approval](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-migrate-platform-plan.md#intent), and [pre-adoption publication checks](../../../../../docs/pre-adoption-publication.md#bind-qualification-to-the-proposed-source), the candidate preserved Platform's committed `v6.24.3` Builds gitlink, all owned bytes, and all modes (only 7 changed paths; all 33,245 other repository entries identical to `96645cb3`). All GitHub reads and the pre-adoption Platform push used command-local `GH_CONFIG_DIR=/home/administrator/.config/gh-module-agent` (never the maintainer's personal profile).

## 3. Released pins, locks, AppHost, and Parties compatibility

Immutable Builds `v6.24.3` (release `498206441`, published `2026-12-26T08:46:24Z`, run `51922414476`, artifact `17901789716`, SHA-256 `64afd2c3d65f56c7d78aba43c930768cb96d75b33cc63d17ce16ceb8476c8a5c`) matched:

- `references/Hexalith.Builds`: `f2b7186a7c9e95a74236320d12aa7ef2db4b38e5`
- `eng/builds-tuple.json` (blob `feb042d577c80a263d83abfdf9a9aa7bbb4b461f`): `6.24.3` / `v6.24.3`
- `.config/dotnet-tools.json` (blob `880ee3414f2efa1a9b5b11c91f2250d1b6ea8acc`) and executable `hexalith-module`: `6.24.3+f2b7186a7c9e95a74236320d12aa7ef2db4b38e5`
- `hexalith-platform.json` (blob `bd2c7c5b7d4cc02c8680c14c3a9e54d27d8e7f38`): supported range `[6.24.3, 7.0.0-0)`
- `eng/builds-tool.lock.json` (blob `5fedbce1fc4e6e6d5b728fcea6dfa8f903eccf60`): exact match (`Hexalith.Builds.Module.Cli` `6.24.3`)
- `eng/verify-platform-pins.py`: passed with catalog LF blob SHA-256 `6b3b001d1a62317c73b22179888d742ab58b3cea8aced23de1a9fd192f81601b`
- `eng/owner-packages.lock.json` (blob `a34432e5f1064925fa552d9cbff24e7323d070e0`, SHA-256 `9c8b85bf259f09e8f24eb350311bfc575cc37b194d890d0b9b7197c32b7c75da`): 24 signed owner packages (`Tenants 8.2.6`, `Conversations 2.6.1`, `Parties 4.1.0`, `EventStore 7.6.0`, `McpCli 6.0.4`, `Folders 2.7.4`, `Memories 4.3.0`, `Projects 2.2.0`), verified by `eng/owner_packages_lock.py --check`.

### File AppHost and Parties parity

On `96645cb3`, `apphost.cs` pinned `Microsoft.IdentityModel.Tokens@8.26.0` and `Microsoft.IdentityModel.JsonWebTokens@8.26.0` but left `Microsoft.IdentityModel.Protocols`, `Microsoft.IdentityModel.Protocols.OpenIdConnect`, and `System.IdentityModel.Tokens.Jwt` at `8.23.0` against `Composition`'s `8.26.0`. Commit `239c87ad` added `#:package Microsoft.IdentityModel.Protocols.OpenIdConnect@8.26.0` to `apphost.cs` (blob `60fd358854be497c6b67901d7f7447fbbafcc36e`). A clean Release build (`-p:TreatWarningsAsErrors=true -p:NuGetAudit=true -p:NuGetAuditMode=all -p:NuGetAuditLevel=low`) emitted zero `MSB3277` warnings and seven existing `CS0618` `AddProject` obsolescence warnings, unified all seven `Microsoft.IdentityModel.*` / `System.IdentityModel.Tokens.Jwt` packages at `8.26.0`, and matched all 11 AppHost owner DLLs to verified signed NuGet archive members. Restoring live delivered Parties `af5ab8fc` against Builds `v6.24.3` resolved nine owner packages (`EventStore.Client/Contracts/DomainService/ServiceDefaults 7.6.0`, `McpCli.Abstractions 6.0.4`, `Memories.Client.Rest/Contracts 4.3.0`, `Tenants.Client/Contracts 8.2.6`) with **0 version drift** against Platform's lock. This comparison grants no native CI credit.

## 4. Source binding, tuple `test-7` resolution, and append-only intake

Hosted `tuple` `test-7` failed on `3fbbf9f3` (`51930917615`) and `96645cb3` (`51946785061`) because `references/Hexalith.Tenants` pointed to unreleased `a3b850cf`, which declares `tenants-create-run-tenant` and `tenants-disable-run-tenant` with `Eligibility = "service-only"`. Builds `v6.24.3` compiles `Hexalith.Platform.Composition` against `EventStore 7.6.0` (`7642e92e`), whose `RouteCatalogValidator` rejects `"service-only"` with `invalid-operation-eligibility`. Commit `39faf252` restored `references/Hexalith.Tenants` to released `v8.2.6` (`f7c7b7e6d1bee245c89ba09f8a8ef492aceea8d6`) and regenerated `eng/current-tuple-source.json` (blob `3367d2672e9116bf4e1505278a690c852a5ff020`) from the staged tree and committed tree while keeping `references/Hexalith.EventStore` (`da3f8ac9`) for `Memories` bound-stream-read declarations (`cc81780f...`).

All 18 direct checkouts match their mode `160000` gitlinks with zero nested submodules. The four source-bound owners and eight `src/Hexalith.Platform.Composition/Declarations/provenance.json` snapshots (blob `e617434ef77ebad19219bb2212f4d936fa7e32b7`) match their release tags, commits, and Builds `v6.24.3` declarations:

| Source-bound owner | Mode `160000` gitlink and binding revision | Declaration SHA-256 |
| --- | --- | --- |
| `eventstore` | `da3f8ac975d63163b68ec90eb1a037c28b29cadc` | `cc81780f0d8343e67387ee916c824df08f9a7eb0c805cedb8accd9de6c26bb53` |
| `memories` | `a198050c4f156db13a00b48a42026e6cb59ccb2f` | `56f6dc8134d3f7cea06910e923a4736a450e00241e8e4a565ac9226897881840` |
| `parties` | `205316559c1527b1e679c745b4379cdee0a0856a` | `a02a5e6c2213841ef1f0a573f3b69c5077c39bc9fcdb754b262c74f4bfb9d625` |
| `tenants` | `f7c7b7e6d1bee245c89ba09f8a8ef492aceea8d6` | `16eb566f21800e1be434afaac6dd48fd70ce6052b43f8a0b276bb6ea69d66746` |

Commit `5d4deb68` appended only authenticated missing release rows (`conversations 2.6.1` and `parties 4.1.0`) to `eng/module-intake.json` (blob `11a7cfc9b3820b3d9fd0fba5c19d026083e1e48b`), preserving Tenants `8.2.6`, historical Tenants `8.2.4`, Folders server/workers/UI, and every existing entry (`eng/module_intake.py --check` passed). Full verification covered all seven latest modules (58 signed packages, 17 OCI indexes) plus historical Tenants `8.2.4`. For both appended rows, producer artifact ZIPs, `hexalith-package-publication.v1.json`, unsigned and signed NuGet archive SHA-256/SHA-512/signatures/members, and uncompressed OCI container tarballs matched:

| Appended producer and proof | Packages | Image index SHA-256s |
| --- | ---: | --- |
| [`Conversations 2.6.1`](https://github.com/Hexalith/Hexalith.Conversations/releases/tag/v2.6.1) · release `497158622` · [run `51759996215 · 1`](https://github.com/Hexalith/Hexalith.Conversations/actions/runs/51759996215/attempts/1) · [artifact `17839232102`](https://github.com/Hexalith/Hexalith.Conversations/actions/runs/51759996215/artifacts/17839232102) | 5 | `conversations`: `24b593486f21df31ac6c90a412e26bcfa60b5b3efbe153fc0a34cb21c0719557`; `conversations-api`: `9d4c53ee18d3b92780157b185c4cddfef0c05aa93c9e9612267c67f16aad0630` |
| [`Parties 4.1.0`](https://github.com/Hexalith/Hexalith.Parties/releases/tag/v4.1.0) · release `497773266` · [run `51854614712 · 1`](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51854614712/attempts/1) · [artifact `17875925732`](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51854614712/artifacts/17875925732) | 11 | `parties`: `0b6003761cb9eea7e0f784853caf9270e0b1c16f679e4369aa99e26d90b7fa4a`; `parties-mcp`: `9ba8c47ff89f2ddcc1210be7f9e83b4e156271bd1403178ed0f62f6e961cd198`; `parties-ui`: `a17980434c341825b5a71b6a957299a2545820f0f3bab932953fa9b5e3770f22` |

## 5. Single-pass local qualification

Commit `03c85712` landed the [P05 read-budget repair](platform-correction-1-319-2026-12-25.md#p05-read-budget) across `ErasureRootObservationSelection.cs` (blob `4bb8bd7f`), `ProtectionQualificationNativeProjection.cs` (blob `51b5963b`), and `ErasureRootObservationSelectionTests.cs` (blob `8c6f66db`). Pre-fix reproduction failed `2/7` (`P05` and `P29`: 10 archive reads vs 5 expected); post-fix passed `7/7` (5 reads).

One complete single-pass qualification ran on committed candidate `239c87adf2efd852dc8b7b35398b17df93fdb59a` in a clean clone under `TMPDIR=/var/tmp run-with-temp` (outside any ancestor `.git`, with private NuGet caches, zero partial retries, and zero unexpected skips):

- **Pre-adoption policy and guards:** Released Builds `v6.24.3` guard (`audit_lint`, `guard_actions`, `guard_commitlint` on `96645cb3..239c87ad`) passed; Platform commitlint passed `4/4` push commits and `39/39` range commits (`v2.31.0..239c87ad`); `npm audit signatures` verified `315` registry signatures and `56` attestations; `npm run test:source-release` passed `99/99`; owned-file and tree comparison confirmed 7 changed paths and 33,245 unchanged entries.
- **Assembly and checkout integrity:** Release build with published `Hexalith.Builds.Module.Cli` `6.24.3` matched 168 owner DLL copies across 16 owner packages against signed NuGet members; entry and exit test assembly snapshots matched identically; all 18 checkouts were clean at exit.
- **Blocked-read and cancellation proof:** `AdministratorChannelTests` focused cancellation/late-fault cases (`4/4`) passed `5/5` runs; [`BlockedReadTests.cs`](../../../../../tools/qualification/platform/BlockedReadTests.cs) passed `5/5` runs against the byte-identical `Hexalith.Platform.Secrets.Authority.dll`, confirming four cancelled reads held all four worker slots until completion and then recovered capacity. The [overwritten shared-cancellation control](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-qualify-the-platform-cancellation-repair-locally-result.md#verification--ac-proof) remains **NOT VERIFIED**.

| Local suite | Result |
| --- | --- |
| `Authority`, `Authority-focus` (5x), `BlockedRead` (5x) | `111/111`, `5 x 4/4`, `5 x 1/1` (0 skips) |
| `Identity`, `Custody`, `Custody.Component` | `360/360`, `921/921`, `9/9` (0 skips) |
| `Secrets.Inventory`, `OwnerServices`, `Secrets.Custody` | `90/90`, `2/2`, `178/178` (0 skips) |
| `Works` (isolated SDK `11.0.100`, EventStore `7.6.0`, sibling `works` `4c14f0d2`) | `268/268` (0 skips; live Works Registry outside scope) |
| `Secrets.Runtime` (`-parallelMode none`) | `894/894` (0 skips) |
| `Protection` (`-parallelMode none`) | `686` passed, `0` failed; `8` existing Dapr/OpenBao integration skips matched by exact name (`OpenBaoBootstrapIntegrationTests`, `ErasureRootLoop6DaprIntegrationTests`, 5x `OpenBaoErasureRootIntegrationTests`, `OpenBaoNativeTransportDiagnostics`) — **NOT VERIFIED** |
| Host inventory (13 files incl. `WorksRegistryWriter.targets`, `WorksRegistryUiGateway.cs`) | `12/12` (incl. unexpected-file refusal) |
| Tuple collector (`current`, `base`, `extensions`) | `488/488` (35 groups), `29/29` (2 groups), `27/27` (2 groups); 0 skips; strict XML, exit, selector, binary checks, and negative controls |
| Graph audit, SDK gates, Catalog Builder, Owner reader | Graph verified (`candidateAcceptance: false`), `355` SDK evaluations, Catalog Builder passed, Owner reader `22/22` (`candidateAcceptance: false`, `runtimeAcceptance: false`) |
| Python engineering suites (15 files), `UnifiedGitlinkCatalogTests`, `eng/admin-exposure`, CiCd `test_check_evidence.py` | `169/169`, passed, `233/233`, `8/8` |

## 6. Hosted Platform `main` publication and handoff status

After revalidating remote refs, `239c87adf2efd852dc8b7b35398b17df93fdb59a` landed atomically on `Hexalith/Hexalith.Platform` `refs/heads/main` (`--force-with-lease=refs/heads/main:96645cb3...`). Every latest push run and attempt on `239c87adf2efd852dc8b7b35398b17df93fdb59a` succeeded on attempt `1`:

| Hosted workflow | Run · Attempt | Jobs (all `success`) | Verified outcome |
| --- | --- | --- | --- |
| `Platform tuple CI preflight` (`tuple-ci.yml`) | [`51980367822 · 1`](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51980367822/attempts/1) | `resolve-sources` (`160715200459`), `host-evidence` (`160715756642`), `tuple` (`160715756575`), `tuple-verdict` (`160747198822`) | `current` `488/488` (35 groups), `base` `29/29` (2 groups), `extensions` `27/27` (2 groups); 0 skips, 0 failures; `platformRevision == 239c87ad` |
| `Catalog builder consumer binding` (`catalog-builder.yml`) | [`51980367865 · 1`](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51980367865/attempts/1) | `consumer-binding` (`160715200675`) | Catalog Builder `passed` (15 cases), Owner lock reader `passed` (22 cases, `lockSha256: 9c8b85bf...`), `candidateAcceptance: false` |
| `Qualified Platform source release` (`source-release.yml`) | [`51990474211 · 1`](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51990474211/attempts/1) | `verify` (`160747289131`), `publish` (`160747451452`) | `status: published`, `eligible: true`, `tag: v2.32.0`, `source: 239c87ad`, exact match to runs `51980367822 · 1` and `51980367865 · 1` and all 5 job IDs; `candidateAcceptance: false`, `nativeAcceptance: false`, `storyAcceptance: false` |

An earlier `source-release.yml` callback (`51981134978`) ran when `Catalog builder` finished while `tuple` was still in progress; `51990474211 · 1` is the final run after both qualifying push attempts succeeded and created GitHub Release [`v2.32.0`](https://github.com/Hexalith/Hexalith.Platform/releases/tag/v2.32.0) (ID `498731760`, published `2026-12-26T18:34:14Z`, author `github-actions[bot]`). Live `git ls-remote` confirmed `refs/tags/v2.32.0^{}` equals `239c87adf2efd852dc8b7b35398b17df93fdb59a`. Subsequent docs-only commits on Platform `main` (`c77f0717`, `52e66fbb`, `f20125e2`) descend from `239c87ad` and leave tag `v2.32.0` unchanged.

### Handoff approval recorded

- **Approved replacement source for Story `1.320`:** Tag `v2.32.0` -> commit `239c87adf2efd852dc8b7b35398b17df93fdb59a` (tree `0501b34a5f948691234dcd01ff852f5b93e5bff4`), pinned to Builds `v6.24.3` (`f2b7186a7c9e95a74236320d12aa7ef2db4b38e5`).
- **Maintainer / Parties-owner decision:** Explicitly **APPROVED** in interactive session on `2026-12-26T18:44:48Z` (`2026-12-26T19:44:48+01:00`) for the Story `1.319` -> Story `1.320` handoff.
- **Parties repository state:** Live `Hexalith.Parties` `main` (`af5ab8fceea7074f2dec767d678f4c5da121c3de`) was not edited during Story `1.319`; `.gitlink-signoff.tsv` still authorizes Platform `v2.31.0` (`e942adf4814da7413e7f3168e1dd30b7247d5f66`) until Story `1.320` commits the matching `validated-advance` row (`references/Hexalith.Platform|239c87adf2efd852dc8b7b35398b17df93fdb59a|validated-advance|v2.32.0@239c87adf2efd852dc8b7b35398b17df93fdb59a|<owner>|2026-12-26`) and advances `references/Hexalith.Platform`. Native CI (`1.320`) and migration acceptance (`1.21`) remain separate.

## Verification & AC Proof

| ID | Implementation (file:line or identity) | Executed Test / Command | Observed Result |
| --- | --- | --- | --- |
| R16 · proposed main range | `release.config.mjs` (`d88d60c2`), `package-lock.json` (`ca078fc7`) | Locked `@semantic-release/commit-analyzer` `13.0.1` over 4 ranges (`release-ranges.json`) | `v2.31.0..fddcc60e`: `no-release`; `v2.31.0..96645cb3`: `minor`; `96645cb3..239c87ad`: `patch`; `v2.31.0..239c87ad`: `minor`. |
| R16 · authority | [2026-12-26 decision](../../../../initiative-cicd/tickets/epic-cicd/epic-cicd.md#builds-v6243-alignment-and-board-reconciliation), [Story 1.26 approval](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-migrate-platform-plan.md#intent) | Live ref check, owned-file diff (`sources-and-policy.json`), released Builds `v6.24.3` guard | Pre-adoption Platform preserved `v6.24.3` gitlink (`f2b7186a`) and all 33,245 unchanged entries; 7 product paths changed. |
| R6 · exact Builds source | `eng/builds-tuple.json`, `eng/builds-tool.lock.json`, `apphost.cs:2-18` | `builds_tool_lock.py`, `verify-platform-pins.py`, `dotnet build apphost.cs -c Release` | Immutable Builds `v6.24.3` (`498206441`), CLI `6.24.3+f2b7186a...`, 7 IdentityModel packages at `8.26.0`, 0 `MSB3277`, 11 AppHost owner DLLs matched. |
| R6 · signed owner compatibility | `eng/owner-packages.lock.json` (`9c8b85bf...`), live Parties `af5ab8fc` | `owner_packages_lock.py --check`, `apphost-and-parties.json`, assembly digest audit | All 24 locked archives, 168 loaded owner DLL copies (16 packages), and all 9 delivered Parties owner packages match with 0 drift. |
| R16 · reject owner drift | `eng/current-tuple-source.json` (`3367d267`), `eng/module-intake.json` (`11a7cfc9`) | `prepare_tuple_sources.py`, `module_intake.py --check`, producer ZIP/NuGet/OCI verification | 18 direct checkouts, 4 source bindings, 8 provenance snapshots, and 7 latest + historical `8.2.4` intake entries match; `test-7` resolved. |
| R16 · blocked reads | `AdministratorChannelTests.cs` (`4576d258`), [`BlockedReadTests.cs:1-103`](../../../../../tools/qualification/platform/BlockedReadTests.cs) | `Authority` (`111/111`), 5x focus (`4/4`), 5x `BlockedRead` (`1/1`) | All 5 probes held all 4 worker slots through completion and recovered capacity; overwritten shared-cancellation control remains **NOT VERIFIED**. |
| R16 · withhold without evidence | `ErasureRootObservationSelection.cs:25-34`, `ProtectionQualificationNativeProjection.cs:12-35`, `ErasureRootObservationSelectionTests.cs:1-61` | Pre-fix repro (`2/7` fail), post-fix (`7/7` pass), full single-pass qualification | All local suites passed (`Protection` `686/686`, `8` existing Dapr/OpenBao skips **NOT VERIFIED**; `Works` `268/268`; `Secrets.Runtime` `894/894`; tuple `488+29+27`, 0 skips). |
| R16 · hosted main publication | `tuple-ci.yml`, `catalog-builder.yml`, `source-release.yml` | `verify_hosted_release.py` on `239c87ad` (`hosted-publication-verified.json`) | `51980367822 · 1` (all 4 jobs), `51980367865 · 1`, and `51990474211 · 1` succeeded; release `v2.32.0` (`498731760`) published. |
| R16 · reject other sources | Published receipt `17927814498` (`0b09bab5...`), peeled tag `v2.32.0` | Cross-check of receipt source, qualifying runs/attempts/job IDs, and peeled tag | Exact match to `239c87adf2efd852dc8b7b35398b17df93fdb59a`; rejected `v2.31.0`, earlier failures (`51930917615`/`51946785061`), and local-only proof for handoff. |
| R16 · Parties approval | This receipt (`Handoff approval recorded`); `Hexalith.Parties/.gitlink-signoff.tsv` untouched at `af5ab8fc` | Explicit interactive maintainer / Parties-owner confirmation (`2026-12-26T18:44:48Z`) + live contents API readback | **APPROVED** for `v2.32.0` (`239c87adf2efd852dc8b7b35398b17df93fdb59a`). `Hexalith.Parties` remained untouched during `1.319`; `1.320` lands the matching `validated-advance` row. |

## Review

Executed independent two-pass `medium` review on the exact committed candidate `239c87adf2efd852dc8b7b35398b17df93fdb59a` using two fresh `research` subagents on the default session model:

1. **Pinning, Intake, AppHost, and Cross-Group Contracts (`9d01ff96`):** Checked `references/Hexalith.Tenants`, `eng/current-tuple-source.json`, `eng/module-intake.json`, `apphost.cs`, `eng/builds-tuple.json`, `eng/builds-tool.lock.json`, `eng/owner-packages.lock.json`, `provenance.json`, `sources-and-policy.json`, `apphost-and-parties.json`, `intake-verified.json`, `intake-producers-proof.json`, and `release-ranges.json`. Verdict: **0 defects**, 0 rejected findings.
2. **Protection P05 Read-Budget Repair (`9b981e0f`):** Checked `ErasureRootObservationSelection.cs`, `ProtectionQualificationNativeProjection.cs`, `ErasureRootObservationSelectionTests.cs`, embedded `ExtProtectionOwnerPlan`, all callers of `SelectAsync` / `Project`, and `p05-before-fix.log` / `p05-after-fix.log`. Verdict: **0 defects**, 0 rejected findings.

Unverified scope remains explicit: the 8 existing Dapr/OpenBao integration skips in `Protection`, the overwritten shared-cancellation control from `1.322`, and live Works Registry qualification. Explicit maintainer / Parties-owner approval of `v2.32.0` (`239c87adf2efd852dc8b7b35398b17df93fdb59a`) is recorded above; Story `1.320` native CI and Story `1.21` migration acceptance remain separate.

## Evidence identities

Local companion archive directory: `/mnt/data/Platform-1.319-v6.24.3-20261226/` (`Hexalith.Platform-1.319-239c87adf2efd852dc8b7b35398b17df93fdb59a.bundle`, `evidence.zip`, `hosted-publication-verified.json`, `receipt.md`, and `SHA256SUMS`). `evidence.zip` holds 206 entries with an inner `MANIFEST.json`.

| Item | SHA-256 |
| --- | --- |
| `apphost.cs` (`60fd358854be497c6b67901d7f7447fbbafcc36e`) | `9c7fd807c24191d836e860cb279cfcbe6f1d52c55cc501ce46a5577ce1768872` |
| `eng/builds-tuple.json` (`feb042d577c80a263d83abfdf9a9aa7bbb4b461f`) | `d5c51bf2cdddbecdde4111de12df276f3d5f5f7a7ac815125b3b98ba3c3b82e8` |
| `eng/builds-tool.lock.json` (`5fedbce1fc4e6e6d5b728fcea6dfa8f903eccf60`) | `2bdc671171b347046b66b2004879e12c324d2f961e69255958024ec3d08cca8b` |
| `eng/current-tuple-source.json` (`3367d2672e9116bf4e1505278a690c852a5ff020`) | `f1c7d6c6d9966d20a417c27025502567062591f308a89995a57e59a2c2f2a575` |
| `eng/module-intake.json` (`11a7cfc9b3820b3d9fd0fba5c19d026083e1e48b`) | `19ca0702b03ee5dcc1ebb0d2cffbaed69b7588f54940773bce0d9e793d817f0c` |
| `eng/owner-packages.lock.json` (`a34432e5f1064925fa552d9cbff24e7323d070e0`) | `9c8b85bf259f09e8f24eb350311bfc575cc37b194d890d0b9b7197c32b7c75da` |
| `src/Hexalith.Platform.Composition/Declarations/provenance.json` (`e617434ef77ebad19219bb2212f4d936fa7e32b7`) | `8eaba8d419936798def655473c825302b47bea2e967eb280d93c51f55c567cc5` |
| Released Builds `v6.24.3` guard lock | `6d5eb3e51a8cf1c7bdc0349444d8d09b4bc9f5a37d91447795008c09861fdb46` |
| Conversations `2.6.1` producer ZIP (`17839232102`) | `9a48d6456e12c0452a00d6e86f7eafd0504756bd2c2daeb4c3c7339aec3094b1` |
| Conversations `2.6.1` publication record | `03d7e10a778d997eb831c6845c16b01cd27f3a94939fe3f084ff2bf5e06fe966` |
| Parties `4.1.0` producer ZIP (`17875925732`) | `2f8cd11edd44da2bdf2e0e501bc3cf09994f866848383ef9eb727360b94ddb9d` |
| Parties `4.1.0` publication record | `a45664a1504cc449c161738070a42430c9c8e21188a074c86a563a76bf48fda3` |
| Local `Authority.xml` | `597b75cdc9128c482378430774b52856a020f18f100f7a11e9ee624eae3640fe` |
| Local `Secrets.Runtime.xml` | `8ff534c0ab11a42021aa2696e9b54710f9104df743ed70f1d577bfcdf8ab15a5` |
| Local `Protection.xml` | `c0e71826417bad24781d7777e357575343520e3b65e79c62134491740b037d0f` |
| Local 39-group `collector/manifest.json` | `a786b111abaec351aba57f0faeb6987cadd5db2e578a10c29eb0cbd7d31e75e9` |
| Local `qualification-summary.json` | `cebd3286c89f0af8f703f7129091b0ef82a3c8409b1394679494120694834be4` |
| Local `sources-and-policy.json` | `75611beff7f3cdcb572a261a8503e4dc8cc536564336ffb4c4cd9b8acfab761d` |
| Local `apphost-and-parties.json` | `195112c8bac5b972c796ae564216d8340f25032eb3b332365b0855acd4b4c33f` |
| Local Git bundle (`Hexalith.Platform-1.319-239c87ad...bundle`) | `34ee9a8c04bf4a8420c5c926e014b3d10d3a4439120a2118ad25bee04f428e70` |
| Local `evidence.zip` (1,887,132 bytes) | `a80b0abfeeab4b432a348ba70ab5397b8212006bc0da0302fa3da70fffaa56a9` |
| Hosted `platform-host-evidence-51980367822-1` (`17924473061`) | `78df1c7d53657f7eb53efa0193f9f94587bae1988b378ba42128f85df1c0cb46` |
| Hosted `platform-tuple-51980367822-1` (`17928431562`) | `defad9eb8df14257591b24fe0c70698b9a1b77e057eb2bfbfa80cd43f7577c6f` |
| Hosted `catalog-builder-consumer-binding` (`17925450281`) | `d8c157285c0de61ea614186b07066643cb7af865d0371d6047cd18dd4c39d95f` |
| Hosted `source-release-check-51990474211-1` (`17928319019`) | `2b2885e5d9718123eaf5900c887ffb62bc2ab468f168a82db550f1052d573d9a` |
| Hosted `source-release-51990474211-1` (`17927814498`) | `e4df6a84916c3399943f4b6f9e2fd2ce3b9e4d6ecba230bf8d9bd078519987ad` |
| Hosted `source-release.json` inner receipt | `0b09bab5ac709dd1f77e40fa1bff3221603d204e750719b1eb863e2630e8c1c1` |
| Hosted verification summary (`hosted-publication-verified.json`) | `a7af272791ed6dab955c0527485e219557c384bfefd9303c60f77f9771761b5e` |
