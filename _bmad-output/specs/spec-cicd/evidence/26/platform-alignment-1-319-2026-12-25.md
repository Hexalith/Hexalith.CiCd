# Platform Builds v6.24.2 alignment for Story 1.319 · 25 December 2026

**Local qualification passed. Publication and the Parties handoff remain blocked.** The candidate at `787c1f3729e31b6f8929a107784356e9ba281c97` resolves the owner-lock mismatch and aligns the file AppHost. It exists only in the accompanying local Git bundle. Platform main still fails source resolution, its publisher refused the release and Parties approves only the prior tag. No remote writes occurred.

The maintainer authorized local alignment with Builds v6.24.2, regeneration of the locks and Conversations 2.6.1 evidence, and full qualification. This separate receipt follows the [prior catalog refusal](platform-correction-1-319-2026-12-25.md#change-during-verification) and the [six December 25 checks](../../../../initiative-cicd/tickets/epic-cicd/epic-cicd.md#resuming-platform-source-qualification). [Story 1.319](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-qualify-platform-source-with-the-released-tenants-packages.md) stays in progress. The [started plan](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-qualify-platform-source-with-the-released-tenants-packages-plan.md) stays unchanged.

## 1. Release eligibility

I fetched [Platform main](https://github.com/Hexalith/Hexalith.Platform/commit/454c07b48634382ccdfa054b6b110854be6ee08c) and the [latest publication](https://github.com/Hexalith/Hexalith.Platform/releases/tag/v2.31.0) before changing files. The preparation branch `fix/platform-cancellation-1-322` no longer existed. The [test commit](https://github.com/Hexalith/Hexalith.Platform/commit/fddcc60e15cbbf125b4b9ee720c74bfbf54a995b) remains in main with parent `e942adf4814da7413e7f3168e1dd30b7247d5f66` and tree `60956b783db430fc38b67c61a90ca4ef8791194f`. All three [repaired test blobs](platform-publication-2026-12-25.md#qualified-preparation-branch) match exactly, including their modes. I kept the original test commit.

The locked analyzer 13.0.1 returned **no release** for that test alone. The 13 commits from v2.31.0 through main include [feature 0aaf93d6](https://github.com/Hexalith/Hexalith.Platform/commit/0aaf93d6de4f760c247446c79cf68528227aa1f6) and yield **minor**. The five local commits yield **patch** in isolation. The proposed 18-commit range yields **minor**. The release configuration and npm lock retain blobs `d88d60c28f7d55f7f3e298570c33567d3f84c393` and `ca078fc782ffe33a13089189b3176ee9ea7069aa`. The maintainer chose this combined range for qualification. If main publishes first, the maintainer requested a wait for a new eligible feature or fix and a fresh check of the actual range. That sequencing decision applies even though the five local commits currently yield patch.

| Platform source in order | Commit | Tree |
| --- | --- | --- |
| Main | `454c07b48634382ccdfa054b6b110854be6ee08c` | `3a8af1bfb6739b5b80d8126ae789bda9a652cd98` |
| Builds and owner pins | `b52f451c7025af9bbfeaac3e24c25634afce367b` | `6f71a4ad31f46325f466593b88060b3051f04c4c` |
| Owner lock, binding and provenance | `39147516a7e5b9968ff77d57542f8d16b0acbfd1` | `17ce86ea54ba781de2843e84cbb3283487ffb778` |
| Conversations intake | `39bae74d4cb1643e6bdc0bfdd02f5fafdbdc7c1a` | `3f56c2cd2c5b2905412c10075e37137aa935d240` |
| P05 correction and tests | `80e7ed376aafe8a0859162030ba379b1552968b3` | `6ee19eca6b1c5be52e778520287dffff7bbd4886` |
| AppHost alignment and final candidate | `787c1f3729e31b6f8929a107784356e9ba281c97` | `0719b13ac1eb29d2fa88a9ac234368c0214299c2` |

## 2. Authority and delivery

The [earlier pin decision](../../../../initiative-cicd/tickets/epic-cicd/epic-cicd.md#confirmed-builds-pins-for-platform-publication) covered Platform v6.23.4 and Parties v6.24.0 on different inputs. The separate local authorization covers the new Builds gitlink. The spent exception and prior preparation approval grant no publication authority. Platform still lacks committed adoption configuration, a CiCd setup entry, rendered policy and a delivered ref. All GitHub reads used the verified `jpiquot` profile.

[Delivery 51846010955 · 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/51846010955/attempts/1) failed overall because Works was withheld. [Artifact 17873200995](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/51846010955/artifacts/17873200995) confirms that CiCd `e2ba345568f157f88f5d11b76b329ea5f636c7f3` pushed Parties `1bbd7056d744223e132fc1b2a1628553ed301d52` and advanced the accepted ref. [Run 51849113507 · 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/51849113507/attempts/1) on CiCd `6b11a052f62be6ea3f69dc3b0e22cb3ccfa7872f` passed validation, skipped delivery and produced no report. The desired and accepted Parties render tree `2662d5b87460b8f593a85c3e66a29fb9be882e6b` matches all four files and modes on Parties.

[Parties main](https://github.com/Hexalith/Hexalith.Parties/commit/205316559c1527b1e679c745b4379cdee0a0856a) advanced during preparation to `205316559c1527b1e679c745b4379cdee0a0856a`, tree `c15079103ab2a07ecd164ec6b864ff92a7123b50`. I checked the new CLI, Builds sign-off and Aspire changes before continuing. The CLI and gitlink now agree on v6.24.2. The Tenants and Platform links and the Platform approval did not change.

At exit, [scheduled delivery 51855721206 · 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/51855721206/attempts/1) advanced the accepted Parties ref to `6b11a052f62be6ea3f69dc3b0e22cb3ccfa7872f`. [Report 17876540398](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/51855721206/artifacts/17876540398) records an unchanged application and no push. Works alone prevented overall success. I compared both accepted CiCd commits and the actual Parties tree. The setup, templates, rendered files, tools, workflows, Builds selection, owner inputs and sign-off all stayed identical. A second live check at 22:26:59 UTC confirmed the new ref. `reconciliation.json` records this comparison.

## 3. Released pins and packages

[Builds v6.24.2](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.24.2) is immutable. Its tag, tuple, CLI manifest, supported range `[6.24.2, 7.0.0-0)`, regenerated tool lock and all 331 published members agree with the executable `6.24.2+62ebf2f5dee1d18e635d7d32b521728482bdb7f0`. Both catalogs use props blob `b1a895f502447f4f388cbe495bfb636eec52b198` and declarations blob `636f585e33434e8a08559a85127a3368de0a9a6a`.

I committed pins first, then regenerated and committed the 24-package owner lock from those pins. Only `Hexalith.Conversations.Contracts` and `Hexalith.Conversations.EventStoreExtensions` changed, from 2.6.0 to 2.6.1. The generator and two independent restores checked signatures and NuGet SHA-512. Platform and delivered Parties agreed on every package version for each of the four graphs.

| Restored graph | Packages per catalog | Version differences |
| --- | ---: | ---: |
| Composition | 123 | 0 |
| Catalog Builder | 101 | 0 |
| EventStoreHost | 100 | 0 |
| Parties owner references | 68 | 0 |

I also restored the [actual Parties executable project](https://github.com/Hexalith/Hexalith.Parties/blob/205316559c1527b1e679c745b4379cdee0a0856a/src/Hexalith.Parties/Hexalith.Parties.csproj) in a separate clean checkout with its delivered Builds dependency. The executable references four owner packages directly. Its [Contracts project](https://github.com/Hexalith/Hexalith.Parties/blob/205316559c1527b1e679c745b4379cdee0a0856a/src/Hexalith.Parties.Contracts/Hexalith.Parties.Contracts.csproj#L18-L20) adds EventStore Contracts and McpCli Abstractions. All six distinct owner references across the project graph and all nine resolved owner packages matched. Its 138 packages include all 68 from the narrower owner-reference restore at the same versions. The extra 70 packages lie outside the owner set. `party-graph.json` lists each difference and the nine signed archive hashes. This comparison gives no native CI credit.

The full and private EventStore reader receipts each matched 13 loaded assemblies to signed members in both restores. Tenants Contracts and Server 8.2.6 were among those 13. Tenants Client 8.2.6 and the two changed Conversations packages received separate archive checks.

### File AppHost

The first committed pin check identified SDK 17.0.1 against 17.0.2. I aligned the AppHost, Docker, Kubernetes, Redis, Keycloak preview, .NET package directives and `aspire.config.json` with the catalog. A Release build then returned zero while MSBuild reported `MSB3277`. The file entry selected IdentityModel 8.23.0, McpCli Abstractions 6.0.3 and Commons UniqueIds 3.0.9. The mapped Composition model selected 8.26.0, 6.0.4 and 3.0.10. I rejected the mismatch, pinned OpenIdConnect, McpCli Abstractions and UniqueIds to the catalog in `apphost.cs`, rebuilt from clean outputs and compared the two dependency manifests. All shared Hexalith and IdentityModel versions agree. The 11 AppHost owner DLLs match signed members. The Release build emitted seven CS0618 warnings and no MSB3277. An independent Debug restore selected 13 source projects, Commons UniqueIds 3.0.10, McpCli Abstractions 6.0.4 and all seven IdentityModel packages at 8.26.0. This verifies restore only.

## 4. Source and intake

All 18 direct checkouts match their committed gitlinks, with no nested initialization. The 13 links outside this table retain the main selections. For each of the four owners below, the checkout, source revision and committed declaration digest agree. The regenerated source binding matches both the staged tree and final commit.

| Mode 160000 | Main | Candidate |
| --- | --- | --- |
| Builds | `ffca10d4ca4fee8071ee2dd6cdb2260e3a652664` | `62ebf2f5dee1d18e635d7d32b521728482bdb7f0` |
| EventStore | `47294ff43f532cf791fe40884112b727024dcfa4` | `7642e92e54ded6f5337a0ab8f86929b34c1ce515` |
| Memories | `8ec318abbc8d75babcb6c9c2f3a3eab37a9539fb` | `9a7ce6e7331649b7e482a2bdb2138e147e344936` |
| Parties | `762ffa146233808d31ed28974352112b6dc4c675` | `ad643f2fc5cba8a2d2f2ac075cbed8854f0c24fa` |
| Tenants | `95becaffda20a9bfa98b863eba1546e74637da12` | `f7c7b7e6d1bee245c89ba09f8a8ef492aceea8d6` |

All eight package declarations match their release tags, commits and declaration bytes. The Parties source binding, its released 4.0.3 snapshot and current managed main serve different purposes. The Conversations snapshot stayed byte-identical. Its provenance now selects 2.6.1 at `8978540cfc6d8c561e17ec516a88b0f296bedbfd`.

The only intake change appends [Conversations 2.6.1](https://github.com/Hexalith/Hexalith.Conversations/releases/tag/v2.6.1). The comparison against fresh main preserved every historical entry. The current intake check covered seven producers, 58 signed packages and 17 image indexes, including the Folders server, workers and UI. The separate historical Tenants 8.2.4 check passed.

| Producer and proof | Signed packages | Domain and API index SHA-256 |
| --- | ---: | --- |
| [Tenants 8.2.6 · 51698825846 · 1](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/51698825846/attempts/1) · [artifact 17814856694](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/51698825846/artifacts/17814856694) | 5 | `892231f05c24da6faeee8e69d5e12fb4165dd0a8c76cc7d2c35f41c64463e7f3` and `27948c52c23679b36494e646ab27d3644def64bb9b6bb4a9a2038f7f74afdce2` |
| [Conversations 2.6.1 · 51759996215 · 1](https://github.com/Hexalith/Hexalith.Conversations/actions/runs/51759996215/attempts/1) · [artifact 17839232102](https://github.com/Hexalith/Hexalith.Conversations/actions/runs/51759996215/artifacts/17839232102) | 5 | `24b593486f21df31ac6c90a412e26bcfa60b5b3efbe153fc0a34cb21c0719557` and `9d4c53ee18d3b92780157b185c4cddfef0c05aa93c9e9612267c67f16aad0630` |

For each row, the producer artifact, publication record, signed package contents, OCI manifests and layers matched. Both declaration changes classify as additive. The intake provides no native admission or image attestation.

## 5. Local qualification

I used a standalone clone under `run-with-temp`, private NuGet caches and direct checkouts only. The [exact-input procedure](../../../../../docs/pre-adoption-publication.md#bind-qualification-to-the-proposed-source) covered all five local commits. The released guard audit, action checks and commit lint passed. The project linter passed all 18 commits since v2.31.0. npm verified 315 registry signatures and 56 attestations. The comparison allowed only the 13 regular files and five gitlinks in the recorded delta. All 33,223 other entries matched main in identity and mode.

The Release solution build used SDK 11.0.101, package references and the published Builds CLI. It reported 12 CS0618 warnings and zero errors. The 157 output copies of the 13 reader assemblies matched. The wider check searched for all 24 locked package assemblies, found 173 copies from 16 packages including those 157, and compared each with a signed member. Eight owner packages had no standalone DLL in the searched outputs. `owner-outputs-entry.json` lists the paths and hashes. Both inventories and all 168 measured test-output assembly hashes matched at entry and exit. The final verifier accepted all 98 checks, including the deliberate rejection controls. I used one complete run on the committed candidate, with no partial retries or new skips.

I reapplied the [P05 guard correction](platform-correction-1-319-2026-12-25.md#p05-read-budget) from `9f7bab4ef038af61dfa199ce65b8dda34642aacf` with its exact three-file delta. The full Protection run checked the seven regression cases and the original HTTP and Python verification path. With 40 unrelated same-target batches and 128 unrelated guard originals, P05 went from 39 to 47 reads and from 258,823 to 435,317 bytes. The original upper bounds of 30 extra reads and less than one extra MiB remained intact.

The four cancellation and late-fault tests passed five times each. The [blocked-read probe](../../../../../tools/qualification/platform/BlockedReadTests.cs#L13-L92) passed five times against the same Authority assembly. Four cancelled reads kept all four worker slots until completion. Capacity then recovered. No audit or late-fault sentinel escaped. The HTTP test observed client cancellation before injecting server abort. Independent disconnect propagation and the [overwritten shared-cancellation control](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-qualify-the-platform-cancellation-repair-locally-result.md#verification--ac-proof) remain **NOT VERIFIED**. The admission control entered, joined and signalled. The delayed workload proof failed at the earlier time, passed on receipt and failed at expiry. Proof purpose, timing limits and production proof blob `430a565df5ebc9b049cd5aad4a8a1ac8e3fcf468` stayed fixed.

The host inventory matched 13 files, including eight Works files with `WorksRegistryWriter.targets` and `WorksRegistryUiGateway.cs`. All 12 inventory tests passed, including unexpected-file refusal. The Works host check used SDK 11.0.100 and catalog EventStore 7.6.0. Live Works Registry qualification remains outside this run. The standalone group 29 probe passed. The nested-repository control returned 1 for the Tenants declaration as expected.

| Check | Result |
| --- | --- |
| Authority, Identity | 111/111 and 360/360 |
| Custody, Custody Component | 921/921 and 9/9 |
| Secrets Inventory, Owner Services, Secrets Custody | 90/90, 2/2 and 178/178 |
| Works and Secrets Runtime | 268/268 and 894/894 |
| Protection | 686 passed, zero failures. Eight existing Dapr, Redis and OpenBao skips matched by name and remain **NOT VERIFIED**. |
| Current, base, extensions | 481/481, 29/29 and 27/27 in 39 groups. The real .NET 11 collector verified selectors, exits, XML and binaries with zero skips. It rejected a substituted selector and exit 2 with intact passing XML. |
| Source release, Python verification, offline admin exposure | 99/99, 168/168 and 204/204 |
| Graph, SDK, Catalog Builder, owner reader | Current graph verified, 355 SDK evaluations passed, Catalog Builder passed, reader 22/22. No runtime acceptance. |
| CiCd evidence checker | 8/8 unit tests |

### Final verification

The first evaluation refused the change of accepted ref and two Runtime discovery names. The scheduled report and byte comparison in section 2 establish the effective inputs. The local verification script had removed escape characters from the XML names of two JSON theory arguments in `SecretsAuthorityFailureTests.cs`. The unmodified XML and discovery names already agreed. I compared the complete names including duplicates directly for all 360 Identity, 894 Runtime and 694 Protection cases. I evaluated the same original command results and XML again. Neither the candidate nor the executed tests changed.

## 6. Hosted main and handoff

At 22:25:12 UTC the latest GitHub checks still identified main `454c07b4`. The local candidate had no hosted runs. Both source publisher callbacks for main refused. The table shows the latest attempt of each most recent run.

| Latest hosted attempt | Result |
| --- | --- |
| [Tuple 51839321827 · 1](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51839321827/attempts/1) | [Source resolution](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51839321827/job/160266166241) rejected the EventStore gitlink. Host evidence and tuple execution skipped. No current, base or extensions pass. The aggregate verdict failed. |
| [Catalog Builder 51839321841 · 1](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51839321841/attempts/1) | Consumer binding passed on main. [Artifact 17869556429](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51839321841/artifacts/17869556429) uses the old owner lock. |
| [Source publisher 51839913804 · 1](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51839913804/attempts/1) | Verification failed. Publication skipped. [Receipt 17869881884](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51839913804/artifacts/17869881884) records `refused` with `unsuccessful-latest-run`. |

[Published receipt 17855123039](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51803220024/artifacts/17855123039) matches the [v2.31.0 publisher](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51803220024/attempts/1), both of its qualifying attempts and the peeled parent `e942adf4814da7413e7f3168e1dd30b7247d5f66`. The [Parties sign-off](https://github.com/Hexalith/Hexalith.Parties/blob/205316559c1527b1e679c745b4379cdee0a0856a/.gitlink-signoff.tsv) covers that parent only. Require a separately authorized landing, fresh successful main attempts and a published receipt, tag and release for the same repaired SHA, followed by explicit Parties approval of that tag and SHA. No PR, skipped job, earlier release or local result satisfies this requirement. Keep [1.320](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-restore-parties-native-ci-with-the-qualified-platform-source.md) and migration acceptance separate.

## Verification & AC Proof

| ID | Implementation (file and line or identity) | Executed test or command | Observed result |
| --- | --- | --- | --- |
| R16 · proposed main range | `release.config.mjs`, locked analyzer 13.0.1 | `analyze.mjs` over four ranges | Minor for the combined range. Test alone gives no release. |
| R16 · authority | [Confirmed selection](../../../../initiative-cicd/tickets/epic-cicd/epic-cicd.md#confirmed-builds-pins-for-platform-publication) and separate maintainer authorization | `git ls-remote`, `live.py`, verified report | Local v6.24.2 alignment only. No remote writes. |
| R6 · exact Builds source | `eng/builds_tuple.py:58–74`, `apphost.cs:2–18` | `builds_tool_lock.py`, CLI, `verify-platform-pins.py`, `file-host.py` | Immutable v6.24.2, tool members and AppHost selection match. |
| R6 · signed owner compatibility | `eng/owner-packages.lock.json`, Parties executable | `owner_packages_lock.py --check`, `compare-catalog.py`, `cross.py`, `party-graph.sh` | All 24 archives, 13 loaded assemblies and nine Parties owner packages agree. |
| R16 · reject owner drift | `eng/current_tuple_source.py:54–129`, `eng/module-intake.json` | `sources.py`, staged and committed binding, intake and artifact checks | Main and mixed file host rejected. Final four sources, eight package declarations and seven current intake entries match. |
| R16 · blocked reads | `AdministratorChannelTests.cs:163–341`, `BlockedReadTests.cs:13–92` | Authority project, focused repetitions and probes | All five probes retained occupancy and recovered capacity. |
| R16 · withhold without evidence | `ErasureRootObservationSelection.cs:24–35`, `ProtectionQualificationNativeProjection.cs:12–34` | Product projects, `strict.py`, `verdict.py` | 98/98 local criteria met. Hosted evidence still missing. Publication withheld. |
| R16 · hosted main publication | `tuple-ci.yml`, `catalog-builder.yml`, `source-release.yml` | `observe.py`, `callbacks.py`, `hostcheck.py` | Main publisher refused. Repaired main publication **NOT VERIFIED**. |
| R16 · reject other sources | Published receipt and peeled tag | Cross-check of qualifying runs, attempts, sources and jobs | Rejected v2.31.0 and local-only results for handoff. |
| R16 · Parties approval | `.gitlink-signoff.tsv` | `git show` at current Parties main | Replacement approval **NOT VERIFIED**. |

## Evidence identities

The local companion files are `Hexalith.Platform-1.319-787c1f3729e31b6f8929a107784356e9ba281c97.bundle`, `evidence.zip`, `receipt.md` and `SHA256SUMS`. The bundle requires the main commit in section 1. I verified the bundle, fetched it into a fresh bare repository with that base and compared the restored head, parent, tree and exact delta. The ZIP contains the full path and blob inventory in `identity.json`, individual command results in `checks.json`, and the procedures in `scripts/`. The inner checksum manifest covers all other entries.

| Item | SHA-256 |
| --- | --- |
| Scheduled delivery ZIP | `ea25332177e98374859c7bbec67116a8cb297749f96107a6c262dec1c0c19bf1` |
| Locked ranges | `2d86155b23b43ec68a1a2b7eb4ca93b290be22a04cbd6f063bdbe8a4c8b4f231` |
| 18-path delta | `81ee48ebe96e3daf6a321495ee2ae0a8f70522c8195cf6b92ca344b3f841c88a` |
| Delivery report ZIP | `3cf7720b516c01a54f989942605258333c74896a845f7bac1c9a750504e1e3f6` |
| Released guard lock | `6d5eb3e51a8cf1c7bdc0349444d8d09b4bc9f5a37d91447795008c09861fdb46` |
| Published Builds CLI archive | `60f8814460e71b451df63f4669da4ee8b68ec02691f1162317a931371fd6ddd5` |
| `apphost.cs` · `46a438e25004e85acdaa3292fd0f8ce079bcb622` | `bb16ae7bd4bf42bd9e779d6e56fd8c613c4315ba3ad1c10376fa0446cda8a14c` |
| `eng/builds-tool.lock.json` · `64efa595e6796db4bab05e5b52beee31ccd170d1` | `b131deb5342e727cedf002f743e51828203e9b8a7ef37573947ae752f9ad6bb5` |
| `eng/builds-tuple.json` · `a6ca2ac4d915436ba8df89389aebb935e7a980ec` | `da3473ef0b00cadaf993c31ffe308aad2f0aae59210b150bd433d8aa8e429f5f` |
| `eng/current-tuple-source.json` · `e90d75d22ee32291406d2991871bc8471a2cf2bf` | `5c07510607d89b83cdb3e4b12e53f84113731e504e034f77ec4e009deacd344a` |
| `eng/module-intake.json` · `cd1556978ed99ba193eea0f1c25835331ae8f9ba` | `22d15158855e37a401e7ff3cf69f27d5bb81be6c1a17d7fa65b591a58ac6a866` |
| `eng/owner-packages.lock.json` · `4a67da0296a16350c4248d573660ea1c5fb34d22` | `09d4af2ccf9c8ac6037189f54601d0f05fbaba8a1752b5e0ed38da9165a3ec3e` |
| `src/Hexalith.Platform.Composition/Declarations/provenance.json` · `54a895fa741f7d14b860ceac33386bbfb43db8ce` | `d56f3c131a9fae29bd5f5a015363f91b06cff984ecb16846cecb72759e2d5543` |
| Conversations producer ZIP | `9a48d6456e12c0452a00d6e86f7eafd0504756bd2c2daeb4c3c7339aec3094b1` |
| Conversations release record | `03d7e10a778d997eb831c6845c16b01cd27f3a94939fe3f084ff2bf5e06fe966` |
| Tenants producer ZIP | `b8336db83c3887985a1efea9f2eb7d9cb4ba2b41f52dff208e30b88edf4c62e7` |
| Tenants release record | `a4574871e88952f6a6e7dba32937572e65070456a04b9929f4e4fdbbd2d68499` |
| Owner DLL inventory | `c58abbf8f98bf488f054a171ecedbf1a714c37b9392a515291bedfddfdcd0ff5` |
| Assembly inventory | `45e3adb272a0fdf89f0c10dd62a83730fccc7824d5ad317958887f5082b5e0a1` |
| Authority XML | `a79d6b4654a44d23be02be0d6b086bafea0dd9de79ca9bdf04c0fd5e6a7d85d9` |
| Runtime XML | `63fcceca3cc1c51df48f9edfe555ffed2d3e1a0f323af73b19e066060d94c99f` |
| Protection XML | `cb0e152ab09cb4a0c722e6e556457905c8e34b2fdfba6144d89d6efe912ebd16` |
| 39-group collector manifest | `42d84867b5d7533fc4d33b1fcbc4d334eca8722692e075923088cd7d3b031b9c` |
| Verification result | `ab98c54a823bb258026d8c80b4313f4ef8d597912c1894032bceeccb1e074c98` |
| Main source resolution job | `88cf15ab190804434a5c73d8ae6f3617b13390168817aaa62d7d24c8bf31bbe0` |
| Hosted Catalog Builder ZIP | `7408675e1c1cb8addb8fd21961f1271bd3eb6a9a34354e5cc8247a0af7856937` |
| Hosted refusal ZIP | `5a4c783422b78de4f32ec01db9e4c6c4c1ad3db1878910d62498c76a4d4895ac` |
| Local Git bundle | `d586d6c97c02e7c46953de3ae10a382df1eb7c4cc0852121072be87a1b8eb9b4` |
| Local evidence ZIP | `b4ac02dc883fea1d3c8d45d417bbcc49d19084561ad1463ec85dbfc664ddb405` |

## Review

The medium two-pass review covered all 18 changed paths, the observer callers and embedded plan, the released catalog and source contracts, the AppHost package resolution and the authority rules. The reviewer rechecked the three additional AppHost directives on the final commit. No product findings remained. I verified the final Release assembly selection and separate Debug restore after the review. The separate evidence review checked the linked sources, local bundle, ZIP, result identities, discovery comparison and unchanged delivery. I clarified the four direct Parties references and the two additional references from Contracts. I retained the wait for a new feature or fix if main publishes first because the maintainer explicitly chose that sequence. No review findings remain. Hosted publication, the eight skipped integrations and replacement approval remain unverified.
