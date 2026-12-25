# Platform source correction for Story 1.319 · 25 December 2026

**Hold publication and the Parties handoff.** P05 passed on the local correction. The live CiCd revision changed during verification, and the proposed v6.24.2 catalog failed the full owner-lock comparison. The [latest main push](https://github.com/Hexalith/Hexalith.Platform/commit/454c07b48634382ccdfa054b6b110854be6ee08c) still has the conflicting gitlinks. Its source publisher refused the release. Parties still approves v2.31.0 only.

This separate receipt follows the [earlier refusal](platform-qualification-1-319-2026-12-25.md) and the [December 25 checks](../../../../initiative-cicd/tickets/epic-cicd/epic-cicd.md#resuming-platform-source-qualification). The maintainer chose local qualification of the combined range and then authorized correcting the source and pin drift, resolving P05 and repeating qualification. I limited that correction to the standalone Platform clone. The [started plan](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-qualify-platform-source-with-the-released-tenants-packages-plan.md) and [1.319](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-qualify-platform-source-with-the-released-tenants-packages.md) remain unchanged. No remote write, release override, adoption or Parties change.

## 1. Release eligibility

I fetched current main and the [published v2.31.0](https://github.com/Hexalith/Hexalith.Platform/releases/tag/v2.31.0) without recursion. The preparation ref was gone. Its [test commit](https://github.com/Hexalith/Hexalith.Platform/commit/fddcc60e15cbbf125b4b9ee720c74bfbf54a995b) remains an ancestor of main with sole parent `e942adf4814da7413e7f3168e1dd30b7247d5f66` and tree `60956b783db430fc38b67c61a90ca4ef8791194f`. All [three repaired blobs](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-qualify-the-platform-cancellation-repair-locally-result.md#recovery-and-source-identity) retain mode 100644 and identical bytes. No test needed reapplication. The sole change after `192e2f2e` was documentation.

| Source in order | Commit | Tree |
| --- | --- | --- |
| Fresh Platform main | `454c07b48634382ccdfa054b6b110854be6ee08c` | `3a8af1bfb6739b5b80d8126ae789bda9a652cd98` |
| Local pin restoration | `51cc79fbf5e72ae1037bd934158dc921101677ad` | `6b2ca8b78fdaf80de0813a79d079a84ac6016140` |
| Local observer correction and tests | `9f7bab4ef038af61dfa199ce65b8dda34642aacf` | `ef0d8f5c1b8f6aacaf4188e86de62e32ac29c1c7` |

Before preparing changes, Node 24.22.1 and locked commit-analyzer 13.0.1 returned **minor** for the 13 commits from v2.31.0 to main, including [the offline Keycloak feature](https://github.com/Hexalith/Hexalith.Platform/commit/0aaf93d6de4f760c247446c79cf68528227aa1f6), and **no release** for the original test commit alone. After correction the two local fixes alone gave **patch**. The proposed 15-commit range from v2.31.0 gave **minor**. The [release configuration](https://github.com/Hexalith/Hexalith.Platform/blob/454c07b48634382ccdfa054b6b110854be6ee08c/release.config.mjs) and lock blobs remained `d88d60c28f7d55f7f3e298570c33567d3f84c393` and `ca078fc782ffe33a13089189b3176ee9ea7069aa`. Keep the original test classification. If main publishes first, wait for an eligible feature or fix and reassess the actual remaining range.

## 2. Authority and delivery

The interactive checks used the verified jpiquot profile. No committed Platform adoption config, CiCd setup, rendered Platform tree or delivered Platform ref existed. The one-time exception remains spent. The new local correction restored [confirmed Platform Builds v6.23.4](../../../../initiative-cicd/tickets/epic-cicd/epic-cicd.md#confirmed-builds-pins-for-platform-publication) and the four owners in [the existing source binding](https://github.com/Hexalith/Hexalith.Platform/blob/454c07b48634382ccdfa054b6b110854be6ee08c/eng/current-tuple-source.json). All five were the selections before `93e2db5b`. The other 13 direct gitlinks stayed at fresh main.

| Mode 160000 | Main | Restored |
| --- | --- | --- |
| Builds | `ffca10d4ca4fee8071ee2dd6cdb2260e3a652664` | `82ffd84987ea2acc46319bb44edcc413bae9404c` |
| EventStore | `47294ff43f532cf791fe40884112b727024dcfa4` | `7642e92e54ded6f5337a0ab8f86929b34c1ce515` |
| Memories | `8ec318abbc8d75babcb6c9c2f3a3eab37a9539fb` | `9a7ce6e7331649b7e482a2bdb2138e147e344936` |
| Parties | `762ffa146233808d31ed28974352112b6dc4c675` | `ad643f2fc5cba8a2d2f2ac075cbed8854f0c24fa` |
| Tenants | `95becaffda20a9bfa98b863eba1546e74637da12` | `f7c7b7e6d1bee245c89ba09f8a8ef492aceea8d6` |

[CiCd delivery 51833427971 · 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/51833427971/attempts/1) **failed overall**. [Report 17869163587](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/51833427971/artifacts/17869163587) shows Works withheld. It records Parties pushed and accepted from CiCd `78a8631257137a970bb7fe4aced7a0a6dfe3549b`. The four rendered files and modes match [Parties main](https://github.com/Hexalith/Hexalith.Parties/commit/9ad1b0eb202320fb9e0ffd6d2c657bce99947ff6), tree `3ef90a2dd52bb5f6d1ef0da7f8f1d242f317b968`. Its CLI remains 6.23.4. The following comparison keeps the historical approval distinct from the external delivery.

## 3. Released pins and packages

[Builds v6.23.4](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.23.4) matched the immutable release, gitlink, tuple, CLI manifest, supported range `[6.23.4, 7.0.0-0)`, regenerated tool lock, 331 tool members and executable `6.23.4+82ffd84987ea2acc46319bb44edcc413bae9404c`. Regeneration from the committed pins reproduced the 24-package owner lock byte for byte. No lock commit was needed.

I restored all four graphs separately under Platform's catalog, the confirmed [Parties v6.24.0](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.24.0) at `6c46e86d4660713d3091757a8eeaebfdf6d234c4` and the externally delivered [v6.24.1](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.24.1) at `b921aab637a151c3382f2b67dcb95bb10785ba3d`. The Parties project closure matched. Both Parties catalogs used props blob `b7efbb3a6f2793f49eab94938492ec952d97c485` and resolved identical graphs. Platform used `91cf8cddc2347f4542f553136902e9f156b3cc9f`. All three selected declaration blob `64f4c034ef6bfd7d6c1676c38b972646db66789c`.

All 24 signed package identities and NuGet SHA-512 hashes matched across all three selections. Both full and private EventStore reader receipts matched 13 loaded DLLs to the signed members. Tenants Client 8.2.6 was independently locked. Contracts and Server 8.2.6 loaded. The 71 other package IDs differed in version only, with 65 differences in Composition, 61 in Catalog Builder, 64 in EventStoreHost and 44 in Parties. The archive maps each difference. This check grants no successor pin or migration approval.

## 4. Source and intake

All 18 direct checkouts matched their gitlinks with no nested initialization. All four source revisions matched their committed declaration SHA-256 values. The binding reproduced before commit from the staged tree and again from the exact commit. All eight release snapshots matched the remote peeled tags, provenance and owner manifests. The Parties source `ad643f2f`, published 4.0.3 package source `11f8a6cba608ef79a5c8fe96c789c3fe6ab66b05` and managed checkout `9ad1b0eb` serve distinct roles.

Intake matched fresh main with no missing entries. Seven successful producers, 58 signed NuGet archives and 17 image indexes verified, including Folders server, workers and UI. [Tenants 8.2.6](https://github.com/Hexalith/Hexalith.Tenants/releases/tag/v8.2.6) matched [run 51698825846 · 1](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/51698825846/attempts/1) at `f7c7b7e6`, additive classification and declaration SHA-256 `16eb566f21800e1be434afaac6dd48fd70ce6052b43f8a0b276bb6ea69d66746`. I checked [the producer ZIP](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/51698825846/artifacts/17814856694) against [the publication record](https://github.com/Hexalith/Hexalith.Tenants/releases/download/v8.2.6/hexalith-package-publication.v1.json). The unsigned producer archives and signed release archives have different hashes. All five matched every member, with only `.signature.p7s` added. The signed hashes matched intake. The OCI manifests, config and layers verified under the distinct domain and API indexes.

| Tenants evidence | SHA-256 |
| --- | --- |
| Producer ZIP | `b8336db83c3887985a1efea9f2eb7d9cb4ba2b41f52dff208e30b88edf4c62e7` |
| Publication record | `a4574871e88952f6a6e7dba32937572e65070456a04b9929f4e4fdbbd2d68499` |
| Domain index | `892231f05c24da6faeee8e69d5e12fb4165dd0a8c76cc7d2c35f41c64463e7f3` |
| API index | `27948c52c23679b36494e646ab27d3644def64bb9b6bb4a9a2038f7f74afdce2` |

## 5. Local qualification

### P05 read budget

I isolated the change in `ErasureRootObservationSelection.cs` and `ProtectionQualificationNativeProjection.cs`. Native cases had looked up both the guard attempt and admission for every direct guard call, even when the projection used only the fresh guard cell and native calls. Unrelated guard history increased the cost of each missing lookup. The observer now uses the embedded owner checks to select those reads. Generic recipes, hold order and signing still load the exact records. Signing references, recovery, independent effect boundaries, current-state reads and the final version check remain in place.

Two of seven new `ErasureRootObservationSelectionTests.cs` cases failed before the correction. All seven passed after it. P05 and P29 require no direct guard archive lookup in the focused fixture. P20, P21, P22, P39 and the generic recipe still recovered both originals.

Separate instrumented P05 trials exercised the original HTTP and Python verification path. Before correction, one of 20 exceeded the limit with 75 reads against 69. After correction, 19 runs used 47 and one used 48, from 39 at baseline. Each trial added 40 unrelated same-target batches and 128 unrelated guard attempts. The original maximum of 30 additional reads, less than one additional MiB, equal response and independent Python verification remain mandatory. In the full uninstrumented suite, P05 passed with 39 to 47 reads and 258,823 to 435,317 bytes.

### Committed source

The job used `run-with-temp` outside other Git trees and a private NuGet cache. I cleared all diagnostic build outputs before [exact-input qualification](../../../../../docs/pre-adoption-publication.md#bind-qualification-to-the-proposed-source). The released audit and action checks passed on the final candidate tree. Released commit lint passed for both local commits. The released guard lock SHA-256 was `6d5eb3e51a8cf1c7bdc0349444d8d09b4bc9f5a37d91447795008c09861fdb46`. Project lint passed for all 15 commits. npm verified 315 registry signatures and 56 attestations. The owned-content comparison allowed only the five exact restored gitlinks and these three code and test files. All 33,233 remaining entries matched main in identity and mode.

| Mode 100644 | Main blob | Candidate blob |
| --- | --- | --- |
| `ErasureRootObservationSelection.cs` | `19a8da06cd447d0b3e0db4982ee3f87a8e80a4da` | `4bb8bd7ffb2aa6cd9306a99920123c66c31387f6` |
| `ProtectionQualificationNativeProjection.cs` | `75ef2a5afeec75f22b76ef435fbb51500a8f9399` | `51b5963b915e7bef58686ca681de68c13ffde847` |
| `ErasureRootObservationSelectionTests.cs` | New | `8c6f66db48d730d59ed171a17fa87d69ca7280eb` |

The package-mode Release build used SDK 11.0.101 and produced 12 CS0618 warnings and zero errors. All 157 package DLL copies matched the signed members. The Works host used SDK 11.0.100 and catalog EventStore 7.6.0. Host inventory matched exactly 13 files, including eight Works files with `WorksRegistryWriter.targets` and `WorksRegistryUiGateway.cs`. All 12 inventory tests passed, including unexpected-file refusal. The standalone group 29 probe passed. Its deliberate checkout inside a Git repository returned 1 for the Tenants declaration as required.

Authority passed 111/111. The four focused cancellation and late-fault cases passed five times each. The [blocked-read probe](../../../../../tools/qualification/platform/BlockedReadTests.cs#L13-L92) passed five times against the identical Authority DLL. Four cancelled reads retained all four slots until completion. Capacity returned and no audit or late-fault sentinel escaped. The HTTP test observed client cancellation before injecting server abort. Independent disconnect propagation and the [overwritten shared-cancellation control](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-qualify-the-platform-cancellation-repair-locally-result.md#verification--ac-proof) remain **NOT VERIFIED**. The admission control entered, joined and signalled. The delayed workload proof failed at the earlier time, passed on receipt and failed at expiry. Proof purpose, deadlines, limits and production proof blob `430a565df5ebc9b049cd5aad4a8a1ac8e3fcf468` stayed fixed.

| Check | Result |
| --- | --- |
| Identity, Custody, Custody Component | 360/360, 921/921, 9/9 |
| Secrets Inventory, Owner Services, Secrets Custody | 90/90, 2/2, 178/178 |
| Works and Secrets Runtime | 268/268 and 894/894 |
| Protection | 686 passed, zero failures, eight existing Dapr, Redis and OpenBao skips matched by name and remain **NOT VERIFIED** |
| Current, base, extensions | 481/481, 29/29 and 27/27 across 39 groups. The .NET 11 collector verified selectors, exits, XML and binaries, with zero skips. Substituted selectors and exit 2 with passing XML were rejected. |
| Source release, Python verification, offline admin exposure | 99/99, 168/168, 204/204 |
| Graph, SDK, Catalog Builder, owner reader | Current graph verified, 355 SDK evaluations passed, Catalog Builder passed, reader 22/22. No runtime acceptance. |

The final check recorded **96 checks with one refusal**. `P-authority` detected a different live CiCd revision at exit. The other 95 checks met their criteria, including rejection controls. The 168 assembly hashes matched at entry and exit. I used one complete run on the committed candidate, with no partial retries or new skips.

### Change during verification

At 20:53:16 UTC [CiCd main](https://github.com/Hexalith/Hexalith.CiCd/commit/e2ba345568f157f88f5d11b76b329ea5f636c7f3) requested [Builds v6.24.2](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.24.2) at `62ebf2f5dee1d18e635d7d32b521728482bdb7f0`. [Delivery 51846010955 · 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/51846010955/attempts/1) was running. The accepted Parties ref and actual gitlink still selected v6.24.1. The desired catalog changed the default Conversations version from 2.6.0 to 2.6.1 and added the corresponding historical declaration. Its props and declaration blobs were `b1a895f502447f4f388cbe495bfb636eec52b198` and `636f585e33434e8a08559a85127a3368de0a9a6a`.

A separate four-graph comparison authenticated all 24 selected packages. The Parties, Composition and EventStoreHost graphs remained identical to v6.24.1. Both pre-existing reader receipts matched all 13 signed members in this comparison. Catalog Builder changed `Hexalith.Conversations`, `Hexalith.Conversations.Contracts` and `Hexalith.Conversations.EventStoreExtensions` to 2.6.1. The last two belong to the owner lock. [Platform's lock check](https://github.com/Hexalith/Hexalith.Platform/blob/454c07b48634382ccdfa054b6b110854be6ee08c/eng/owner_packages_lock.py#L298-L306) rejected both. They remain locked at 2.6.0. Comparison SHA-256 `03831a6397c58552eb8a3b46c1ca0f7b54ac4529a0c7ebcdeda5a5e085916844`. This separate check grants no qualification credit or authorization to change the pins.

## 6. Hosted main and handoff

At 20:53:06 UTC I checked the most recent qualifying runs and their latest attempts. The local SHA had no hosted result. The following jobs ran on `454c07b4`.

| Run and attempt | Result |
| --- | --- |
| [Tuple 51839321827 · 1](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51839321827/attempts/1) | [Source resolution](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51839321827/job/160266166241) rejected the EventStore gitlink. Host evidence and the tuple job covering current, base and extensions skipped. The aggregate failed. Job log SHA-256 `88cf15ab190804434a5c73d8ae6f3617b13390168817aaa62d7d24c8bf31bbe0`. |
| [Catalog Builder 51839321841 · 1](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51839321841/attempts/1) | Consumer binding passed. [Artifact 17869556429](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51839321841/artifacts/17869556429) reports 355 SDK checks, 22 reader cases and `candidateAcceptance=false`. ZIP SHA-256 `7408675e1c1cb8addb8fd21961f1271bd3eb6a9a34354e5cc8247a0af7856937`. |
| [Publisher 51839913804 · 1](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51839913804/attempts/1) | Verification failed. Publish skipped. [Receipt 17869881884](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51839913804/artifacts/17869881884) returned `refused` with `unsuccessful-latest-run`. ZIP SHA-256 `5a4c783422b78de4f32ec01db9e4c6c4c1ad3db1878910d62498c76a4d4895ac`. |

The [v2.31.0 publisher receipt](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51803220024/artifacts/17855123039) still matched tuple 51794610011 and Catalog Builder 51794609992, both attempt 1, for peeled `e942adf4` only. ZIP SHA-256 `d50f42c844b6de220c9d8bb6178c49a07b9695d4038e6e862d2cf830ad5b4269`. The [Parties sign-off](https://github.com/Hexalith/Hexalith.Parties/blob/9ad1b0eb202320fb9e0ffd6d2c657bce99947ff6/.gitlink-signoff.tsv) covers that version and SHA alone.

**Keep the handoff closed.** Any remote preparation needs separate authority for the exact change to the owned Builds gitlink. Recheck adoption, pins, range and live inputs before landing. Repeat full qualification on changed inputs. Require successful main push jobs, a published receipt naming both attempts, a new release and peeled tag for the same repaired main SHA. Require fresh Parties approval of that exact tag and SHA. No native CI or migration credit.

## Verification & AC Proof

| ID | Implementation | Executed test or command | Observed result |
| --- | --- | --- | --- |
| R16 · proposed main range | `release.config.mjs`, locked plugin | `analyze.mjs` over four ranges | Minor for the combined range. The test alone yields no release. |
| R16 · authority | [Confirmed selection](../../../../initiative-cicd/tickets/epic-cicd/epic-cicd.md#confirmed-builds-pins-for-platform-publication) and maintainer correction | `git ls-remote`, `live.py`, delivery report | Local restoration only. Platform remains unadopted. Live Parties selection verified separately. |
| R6 · exact Builds source | `eng/builds_tuple.py:58–74` | `builds_tool_lock.py`, CLI, `verify-platform-pins.py` | Immutable v6.23.4 and generated lock match. |
| R6 · signed owner compatibility | `eng/owner-packages.lock.json` | `owner_packages_lock.py --check`, `compare-catalog.py`, `cross.py` | Three sets of 24 packages, two readers, 13 matching assemblies. |
| R16 · reject owner drift | `eng/current_tuple_source.py:54–129` | `sources.py`, `prepare_tuple_sources.py binding`, `intake.py` | Main rejected. Local four sources, eight package declarations and seven producer records match. |
| R16 · blocked reads | `AdministratorChannelTests.cs:163–341`, `BlockedReadTests.cs:13–92` | Authority project, focused repetitions and probes | All five retained four occupied slots until completion and recovered. |
| R16 · withhold without evidence | `ErasureRootObservationSelection.cs:24–35`, `ProtectionQualificationNativeProjection.cs:12–34` | Seven regressions, original P05, full projects, `strict.py`, `verdict.py` | 95 met their criteria. Live authority refused. No hosted acceptance. |
| R16 · successful main and publication | `tuple-ci.yml`, `catalog-builder.yml`, `source-release.yml` | `observe.py`, `callbacks.py`, `hostcheck.py` | Refused on latest attempts. Repaired main publication **NOT VERIFIED**. |
| R16 · reject other sources | Publisher record, released tag and actual push jobs | Downloaded receipt, matched run IDs, attempts and Git objects | Rejected v2.31.0 and local-only results. No PR or skipped-job credit. |
| R16 · Parties approval | `.gitlink-signoff.tsv` | `git show` on live Parties main | Replacement approval **NOT VERIFIED**. Native CI and migration remain separate. |

## Evidence identities

The local bundle requires `454c07b4` and advertises `9f7bab4e` as HEAD. In a fresh bare repository with only the required base and its history, bundle verification and restore reproduced the candidate, parent, tree and complete delta. The companions under `/mnt/data/Platform-1.319-9f7bab4e/` include the bundle, this receipt, a checksum manifest and 82 archived records and scripts. The archive retains all 18 gitlinks, exact command and XML digests, selector child records, reader identities, package comparisons, diagnostics and hosted observations.

| Input or result | SHA-256 |
| --- | --- |
| Release ranges | `28fcae0e6979ef1dd91e76879c5cdebbc769113a3b3f43e054d4dffaadcecd6c` |
| Raw eight-path delta | `9612fa05b8b255629d4778327767e346824b8ba579a7c31e49811d4ebeee0618` |
| Delivery ZIP | `3a3a439559375d91df8787e7f13ca6539f2e1823b252bdb63789b49746a4099e` |
| Tool lock | `2a7945d69b80f17c2cf04fccdf2b156c98b5138252a1a97596dc8483cf2297a6` |
| Tool archive | `a94f16132529581b2ef350f1d6f3f253823176084382d046f1dfc86453d55bef` |
| Owner lock | `839a62a76091e3b91fad3cd45b5585db3b242fbb3b6ceba2a616cc765faa813d` |
| Intake | `c48c88b4506f91fb1330a2cd010ffa35b1c060eb96676275954e9627bcaf4d47` |
| Source binding | `db4c4ea0302028cfd90028b87b8d0b727c62480183eb0f79424c8a33d9a95fa6` |
| Package provenance | `262fc9ad4c69f7aac904694d8264060045b88608fbb77424a6f80decd96eaddb` |
| Catalog comparison | `454bdbc3a479f4e2222e1314ef1243d090348e38fc1f7a3170feea9d8297511e` |
| Loaded member map | `9c875158c1d480ed8542d61a07ca758e58c9c0e498ff0b1f19d9d4cdc3344d41` |
| Authority XML | `feedeefb92cfe792278a08ab40d01aa3fca19862e02cfb2fcf5b83b2b700e602` |
| Runtime XML | `d01af4fedcff768eda9273462e6119af5e89e3b229d2dccf29216a06aeb699a0` |
| Protection XML | `9ef92cfc4b494f4e19eeb91d680c8529c8f9e2ede54cb4f7d3bc03b4669fcede` |
| Collector manifest | `e8e550fab11823ce274569cf1fc5530069d1812152a2f4d848a6abfb150269dd` |
| Binary inventory | `68143af15b7cd3b47ca5d4292fb7398573be23d15d8d54f89616ec97d45f0ee7` |
| Local verdict | `b6537dcb3e65d2a790512f4eca804e23d44f4502d81217fd80fd222ddaf80217` |
| Git bundle | `993957f4a4e73349136d3fd389aa4c0762ef8f438f24521ec6a6118a2e6524d5` |
| Evidence ZIP | `4cdd8532d123d1520c88dcb10515d8055607d18b76cdfb1a598e85ea45cfb7c4` |

## Review

Independent medium two-pass review covered both local changes, the embedded owner checks, callers, custody indexes, exact input bindings and tests. It found no defect. I checked the delivered Parties catalog separately from the historical approval. Independent medium receipt review found the guard lock digest missing its last digit and an ambiguous audit scope. I corrected the digest against the committed blob and audit result, checked all full-length identities and separated the final-tree audit from the two-commit lint result. Hosted publication and fresh approval remain outside local proof.
