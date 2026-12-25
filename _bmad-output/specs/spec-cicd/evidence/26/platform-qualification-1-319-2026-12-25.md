# Platform source qualification for Story 1.319 · 25 December 2026

**Hold publication and the Parties handoff.** During local qualification, [Platform main](https://github.com/Hexalith/Hexalith.Platform/commit/192e2f2ea03e7bc79025a3bdfce3653b4dacefd2) absorbed the three repairs in a bulk merge. All 18 direct gitlinks changed. The new Builds selection conflicts with the confirmed pin, and source resolution failed. Separately, Protection failed on the original local candidate `5423dda1`. Its results apply only to that tree. [Check 6](#6-hosted-main-and-handoff) records the superseding source.

The maintainer selected local qualification of the combined range while eligible. Keep [1.319](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-qualify-platform-source-with-the-released-tenants-packages.md) in progress under the [six resumption checks](../../../../initiative-cicd/tickets/epic-cicd/epic-cicd.md#resuming-platform-source-qualification). This investigation made no remote write, release override, adoption or pin change.

## 1. Release range at entry

[Platform main](https://github.com/Hexalith/Hexalith.Platform/commit/b19b7c398f22657ab978caf778bcadc906d528b0) advanced five commits from [v2.31.0](https://github.com/Hexalith/Hexalith.Platform/releases/tag/v2.31.0) at `e942adf4814da7413e7f3168e1dd30b7247d5f66`. The [preparation branch](platform-publication-2026-12-25.md#qualified-preparation-branch) still matched `fddcc60e15cbbf125b4b9ee720c74bfbf54a995b`, sole parent `e942adf4`, tree `60956b783db430fc38b67c61a90ca4ef8791194f`. Its bundle, receipt, 65 archived checksums, test blobs and modes verified. Main retained all three original test blobs. No equivalent patch was present.

In a standalone clone under `TMPDIR=/var/tmp run-with-temp`, reapplying only the original `test` commit produced the following local candidate. All 18 gitlinks stayed fixed. All 33,233 entries outside the tests matched the new base, including owned bytes and modes.

| Input | Commit | Tree |
| --- | --- | --- |
| Fresh main | `b19b7c398f22657ab978caf778bcadc906d528b0` | `2b77556cda51af15a03bb86940530105ed35a2c2` |
| Local candidate | `5423dda1e1a1c03bb9b52abf6309c6b8f4c4f6a3` | `5fbde9580fd8047961a9a5a5373129de7dfae842` |

With Node 24.22.1, lock blob `ca078fc782ffe33a13089189b3176ee9ea7069aa` and [release configuration](https://github.com/Hexalith/Hexalith.Platform/blob/b19b7c398f22657ab978caf778bcadc906d528b0/release.config.mjs) blob `d88d60c28f7d55f7f3e298570c33567d3f84c393`, commit-analyzer 13.0.1 returned **minor** for both `v2.31.0..b19b7c39` and `v2.31.0..5423dda1`. Both include [the offline Keycloak feature](https://github.com/Hexalith/Hexalith.Platform/commit/0aaf93d6de4f760c247446c79cf68528227aa1f6). Both `v2.31.0..fddcc60e` and `b19b7c39..5423dda1` returned **no release**. Analysis SHA-256 `f54718a40d107a95d77f5b3a07607047c1cb21b884329481099483e21ddf665a`.

## 2. Authority and delivery at entry

CiCd `aad2b0d748db5a6891a5fd063cdf0f9c1c84da6e` had no Platform setup, render or delivered ref. Platform lacked committed adoption config. The [pre-adoption procedure](../../../../../docs/pre-adoption-publication.md) applies. The spent exception grants no further pin change.

The [delivery report](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/51821241112/artifacts/17862598367) matched SHA-256 `80fab1952fcb01e22415a6a920511271888866d349c6a18d2c56af7f4cd334cb`. Attempt 1 accepted `70f79dd2e33f88eff201333cef294a8257030549`, matching `delivered/Hexalith.Parties`. [Parties](https://github.com/Hexalith/Hexalith.Parties/commit/762ffa146233808d31ed28974352112b6dc4c675) at `762ffa146233808d31ed28974352112b6dc4c675` matched all four rendered files and modes plus the delivered gitlink. Its CLI manifest still named 6.23.4. Keep that mismatch with [1.320](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-restore-parties-native-ci-with-the-qualified-platform-source.md).

## 3. Committed pins and package closure

| Consumer | Immutable Builds release | Peeled commit | Catalog blob |
| --- | --- | --- | --- |
| Platform | [v6.23.4](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.23.4) | `82ffd84987ea2acc46319bb44edcc413bae9404c` | `91cf8cddc2347f4542f553136902e9f156b3cc9f` |
| Parties | [v6.24.0](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.24.0) | `6c46e86d4660713d3091757a8eeaebfdf6d234c4` | `b7efbb3a6f2793f49eab94938492ec952d97c485` |

The tuple, CLI manifest, supported floor, regenerated tool lock, tag, release marker and running CLI matched `6.23.4+82ffd84987ea2acc46319bb44edcc413bae9404c`. All 331 tool members matched the signed archive. Both catalogs share declaration blob `64f4c034ef6bfd7d6c1676c38b972646db66789c`.

`eng/owner_packages_lock.py --check` reproduced 24 packages with NuGet signature and SHA-512 verification. Platform's recorded Parties project at `ad643f2fc5cba8a2d2f2ac075cbed8854f0c24fa` and delivered Parties main had the same six external owner references. Separate restores across Composition, Catalog Builder, EventStoreHost and the Parties project closure matched all 24 archive hashes under both catalogs. Outside the lock, 71 distinct dependencies changed versions, including Commons 3.0.9 to 3.0.10. The four graphs had 65, 61, 64 and 44 changes respectively. The 22 reader cases passed. Both successful reads matched 13 loaded assemblies to signed members under both restores, including Tenants Contracts and Server 8.2.6. Client 8.2.6 was locked separately. All 157 Release copies matched.

## 4. Source and intake

The 18 clean direct checkouts matched their mode 160000 entries with recursion disabled. EventStore, Parties, Tenants and Memories matched the committed declaration digests. Both `git write-tree` and the commit reproduced the binding. All eight package snapshots matched released tags, commits, declaration blobs and provenance. The Parties source above is distinct from its 4.0.3 package producer `11f8a6cba608ef79a5c8fe96c789c3fe6ab66b05`.

The append-only check against `b19b7c39` passed with no intake changes. Seven release runs, 58 signed NuGets and 17 image indexes verified, including Folders server, workers and UI. Historical EventStore 6.0.0 intake remains separate from the 7.6.0 SDK packages. Both consumers selected [Tenants 8.2.6](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/51698825846/attempts/1) at `f7c7b7e6d1bee245c89ba09f8a8ef492aceea8d6`. Its five signed packages and additive classification matched. Attestation was null. No image admission credit.

| Index | SHA-256 |
| --- | --- |
| `tenants` | `892231f05c24da6faeee8e69d5e12fb4165dd0a8c76cc7d2c35f41c64463e7f3` |
| `tenants-api` | `27948c52c23679b36494e646ab27d3644def64bb9b6bb4a9a2038f7f74afdce2` |

## 5. Local qualification on `5423dda1`

Each attempt used its own standalone clone, direct dependencies and private NuGet cache. Two discarded attempts supplied **no passing credit**. In the first, the host-resolution suite inherited a tool override and the Works refusal fixture lacked a sibling checkout. In the second, a symlink resolved to the trusted direct checkout. Works passed 266/268 and 267/268 respectively. The third run started from scratch. It left the host-resolution tests in control of their environment and gave the refusal fixture a physically distinct `../works` checkout at the same direct pin `fdc43f6eb20511125ce63eb124f1a85d920a2f6a`. The preview still used `references/Hexalith.Works`.

| Discarded evidence | SHA-256 |
| --- | --- |
| First host-resolution log, 11 failures | `b10b3161efac1a70375ed52d951baa22f1a54108d52e58684193511c76585ea9` |
| First Works XML, two failures | `ffb7c5294df8e9d5704705b905f9e758ef15ea518cc4d20d43eae21f5f25acab` |
| Second Works XML, one failure | `b887e3716fe70c4680d5be890094b635d64a37b2b8d2753183b854120c641ba6` |

The package-mode Release build used SDK 11.0.101 under `latestPatch`. It produced 12 CS0618 warnings and zero errors. The isolated Works host used 11.0.100 with EventStore 7.6.0 from the Platform catalog. The host check found exactly 13 files, including eight Works files with `WorksRegistryWriter.targets` and `WorksRegistryUiGateway.cs`. All 12 inventory tests passed, including unexpected-source and extra-directory refusal.

Authority passed 111/111 and five repeats of four cancellation and late-fault cases. The [blocked-read probe](../../../../../tools/qualification/platform/BlockedReadTests.cs#L29-L90) passed five times with the identical Authority DLL. Four workers stayed occupied through cancellation. The fifth caller received immediate refusal. Four late faults drained, capacity recovered and no audit or diagnostic marker leaked. The fixture waited for client cancellation before injecting server abort. The delayed admission and replay controls passed. Deadlines, worker limits and `bound-workload-command` stayed intact in the unchanged production tree. The [previously overwritten shared-cancellation control](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-qualify-the-platform-cancellation-repair-locally-result.md) remains **NOT VERIFIED**.

The Linux x86_64 runner invoked `python3 -B "$VERIFY/policy.py"` (archived as `scripts/tools/policy.py`) with the clean Builds v6.23.4 checkout. [Release 497131605](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.23.4) identified [run 51758623318](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51758623318) and [artifact 17837817470](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51758623318/artifacts/17837817470), marker SHA-256 `22ba1b805e301436837b79ee3f275368cef999b5b5db9e583871649fed5cceb4`. The locked install and signature audit passed with [`Github/guard/package-lock.json`](https://github.com/Hexalith/Hexalith.Builds/blob/82ffd84987ea2acc46319bb44edcc413bae9404c/Github/guard/package-lock.json) blob `26dd11b8b9627210faba13b9d14fb1a35ca0674a`, SHA-256 `6d5eb3e51a8cf1c7bdc0349444d8d09b4bc9f5a37d91447795008c09861fdb46`.

The released audit and action checks passed. The pinned guard accepted the actual one-commit push range. Platform commitlint accepted that range and all six commits since v2.31.0. The policy log SHA-256 is `d85423586c986ab952d665d7506afb710733918fdaa1ccdd5d208090b9fd33be`. The 15 Python suites passed 168 tests. The offline admin-exposure suite passed 204 tests including the new feature. Source-release controls passed 99/99. The historical Tenants 8.2.4 check passed separately.

The 894 Runtime cases passed. The other complete suites passed with zero skips, including Identity 360, Custody 921, Custody.Component 9, Secrets.Inventory 90, OwnerServices 2, Secrets.Custody 178 and Works 268. The .NET 11 collector passed all 39 groups with zero skips. The 35 current groups ran 481 tests, the two base groups 29 and the two extension groups 27. Independent checks matched selectors, counts, child exits, XML, assemblies and SDK members. They rejected a substituted selector and exit 2 with intact passing XML. Group 29 passed in isolation and in the full run. Its deliberate Git ancestor control failed at the expected Tenants declaration.

The live base check stopped the publication procedure after Runtime. The already running collector finished. The remaining local checks ran as historical evidence only. No product test was retried in this run.

**Protection failed with exit 1.** Of 687 discovered cases, 678 passed, one failed and the same eight Dapr/Redis and OpenBao cases skipped. Those eight remain **NOT VERIFIED**. All names matched discovery. After 40 unrelated batches and 128 guard attempts, P05 returned the same response but made **73 archive reads** against a maximum of **69** (baseline 39 plus 30). [Line 124](https://github.com/Hexalith/Hexalith.Platform/blob/b19b7c398f22657ab978caf778bcadc906d528b0/tests/Hexalith.Platform.Protection.Tests/ProtectionQualificationLoop4EvidenceTests.cs#L98-L126) is unchanged, blob `23e231994c7b7cffeaab585e6e397f0d213bca0d`. The cause remains undetermined. Keep the bound and resolve this failure before a full rerun. No inference about P05 on merged main.

The independent graph audit verified 34 project paths. Catalog Builder passed with EventStore SDK 7.6.0 and Tenants 8.2.6. All 355 SDK gate evaluations passed. Entry and exit snapshots of 168 DLLs and 331 published tool members matched. The candidate and its 18 checkouts stayed clean. Of 96 local checks, **two refused**. The live authority check (`P-authority`) rejected changed inputs and the Protection project (`P-Protection`) exited 1. The Secrets Authority test project passed separately.

## 6. Hosted main and handoff

The 19:04 UTC push changed the decision. [`192e2f2ea03e7bc79025a3bdfce3653b4dacefd2`](https://github.com/Hexalith/Hexalith.Platform/commit/192e2f2ea03e7bc79025a3bdfce3653b4dacefd2) has tree `3097cb91c31c54ae02c59f8c6a6fce08602d5b0b` and parents `ca69a6e87a84b36b757846fa67cc44a511ccc07a` and `fddcc60e15cbbf125b4b9ee720c74bfbf54a995b`. The remote preparation ref disappeared. The exact three test blobs and modes are on main. **No repair is missing.** The unchanged locked analyzer returned **minor** for the 12 commits in `v2.31.0..192e2f2e` and **no release** for `b19b7c39..192e2f2e`.

[Commit `93e2db5b`](https://github.com/Hexalith/Hexalith.Platform/commit/93e2db5b5d04997323c520aa4b60c7402d9ccdc3) replaced all 18 gitlinks. Builds now selects `ffca10d4ca4fee8071ee2dd6cdb2260e3a652664`, with no matching remote tag at inspection. The tuple, CLI manifest and tool lock still name 6.23.4. The tool and owner locks, intake, provenance and source binding have unchanged bytes. All four source revisions conflict with the [committed binding](https://github.com/Hexalith/Hexalith.Platform/blob/192e2f2ea03e7bc79025a3bdfce3653b4dacefd2/eng/current-tuple-source.json).

| Owner | Bound source | Main gitlink |
| --- | --- | --- |
| EventStore | `7642e92e54ded6f5337a0ab8f86929b34c1ce515` | `47294ff43f532cf791fe40884112b727024dcfa4` |
| Parties | `ad643f2fc5cba8a2d2f2ac075cbed8854f0c24fa` | `762ffa146233808d31ed28974352112b6dc4c675` |
| Tenants | `f7c7b7e6d1bee245c89ba09f8a8ef492aceea8d6` | `95becaffda20a9bfa98b863eba1546e74637da12` |
| Memories | `9a7ce6e7331649b7e482a2bdb2138e147e344936` | `8ec318abbc8d75babcb6c9c2f3a3eab37a9539fb` |

In a second standalone checkout of the merged SHA, `python3 -B eng/test_current_tuple_source.py` passed 17 tests. Calling [`read_selection`](https://github.com/Hexalith/Hexalith.Platform/blob/192e2f2ea03e7bc79025a3bdfce3653b4dacefd2/eng/current_tuple_source.py#L54-L69) on the actual commit reproduced the [hosted EventStore refusal](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51833664629/job/160248050237). Job log SHA-256 `ce3220074bee70290821595f79d3f07f2e96f3c6ae4311c8ce5996e80a0db9c5`.

| Latest main attempts | Result |
| --- | --- |
| [Tuple 51833664629 · 1](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51833664629/attempts/1) | Source resolution and aggregate verdict failed. Host evidence and the tuple job covering current, base and extensions skipped. |
| [Catalog Builder 51833664616 · 1](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51833664616/attempts/1) | Consumer binding passed on `192e2f2e`. [Artifact 17866793998](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51833664616/artifacts/17866793998) confirms 355 SDK checks, 22 reader cases and `candidateAcceptance=false`. ZIP SHA-256 `ba995990c13fc720c0edc92625e9d68a177cc8b433b91df17a48444243e91755`. |
| [Publisher 51834269283 · 1](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51834269283/attempts/1) | Verification failed. Publish skipped. [Artifact 17866654732](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51834269283/artifacts/17866654732) reports `refused` with `unsuccessful-latest-run` for `192e2f2e`. ZIP SHA-256 `ac821582ce275a1b9377184fce65c55a6b884ea364d1eb8e168280fa39352ea7`. |

[The preceding callback](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51834236194/artifacts/17867047145) ran on the new workflow but refused `b19b7c39` with `main-advanced`. Its two green push runs cannot count for the merge. The [v2.31.0 receipt](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51803220024/artifacts/17855123039) still matched tuple 51794610011 and Catalog Builder 51794609992, both attempt 1, for peeled `e942adf4` only. Publisher attempt 1 ZIP SHA-256 `d50f42c844b6de220c9d8bb6178c49a07b9695d4038e6e862d2cf830ad5b4269`.

The 19:25:22 UTC Platform check confirmed the attempts and tag above. Platform remained unadopted. At 19:24:59 UTC the managed Parties delivery still selected v6.24.0. **An external delivery then changed Parties.** At 19:30:15 UTC [run 51833029935 · 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/51833029935/attempts/1) had passed. [Report 17867618072](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/51833029935/artifacts/17867618072), ZIP SHA-256 `9d71701ec6c5d665b52e7ee3bdc534cbd1c7002305575e2d221515bd9703b8b7`, confirmed the accepted ref `16d3814217b72e11545de77be5581d5c8c6ffe17`. All four rendered blobs and modes matched [Parties `9f5adea0bb842dfe0d6cc6cbff83781c1ace4e26`](https://github.com/Hexalith/Hexalith.Parties/commit/9f5adea0bb842dfe0d6cc6cbff83781c1ace4e26), tree `98a7af1c8643843bbe0b3c1a480db9b4f1d96706`. [Delivery 51833427971](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/51833427971/attempts/1) for CiCd main `78a8631257137a970bb7fe4aced7a0a6dfe3549b` was still running.

The new Parties gitlink matched immutable [Builds v6.24.1](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.24.1) at `b921aab637a151c3382f2b67dcb95bb10785ba3d`. Its catalog and declaration blobs matched v6.24.0. The Parties source projects, Tenants gitlink and CLI manifest stayed unchanged. A separate four-graph restore matched all 24 signed package identities and all 13 loaded members from both earlier reader receipts. Comparison log SHA-256 `52a40618c5eab30448d0ee04694d15ff6a84d5c7258a30afcf78b0143fdfb134`. This comparison grants no pin change or qualification credit. The [Parties sign-off](https://github.com/Hexalith/Hexalith.Parties/blob/9f5adea0bb842dfe0d6cc6cbff83781c1ace4e26/.gitlink-signoff.tsv) still covers v2.31.0 only.

**Resume only with an authorized correction of the source and pin drift.** Start again at release eligibility. If main publishes the feature first, wait for a genuine feature or fix. Preserve the test classification. Repeat the six checks on fresh inputs. Require a published receipt, tag and release on the same successful repaired main SHA and fresh Parties approval of that tag and SHA. No native CI or migration credit.

## Verification & AC Proof

| ID | Implementation | Executed test or command | Observed result |
| --- | --- | --- | --- |
| R16 · release range | `release.config.mjs`, locked plugin | `analyze.mjs` over the ranges above | Both combined ranges yielded minor. The repair alone yielded no release. |
| R16 · authority | [Confirmed pins](../../../../initiative-cicd/tickets/epic-cicd/epic-cicd.md#confirmed-builds-pins-for-platform-publication) | `git ls-remote`, `verify_live` | Refused changed inputs. No authority to change the pin. |
| R6 · exact Builds source | `eng/builds-tuple.json`, CLI manifest and tool lock | `eng/verify-platform-pins.py`, tool regeneration, CLI version | Matched v6.23.4 locally. Main gitlink differs. |
| R6 · compatibility | `eng/owner-packages.lock.json` | Owner lock check, two restores and reader | 24/24 packages, 13/13 loaded assemblies for the entry inputs. |
| R16 · reject owner drift | `eng/current_tuple_source.py:54–69` | `read_selection`, `drift.py` | Rejected live main. Four mismatches. |
| R16 · worker occupancy | `AdministratorChannelTests.cs:163–341`, `BlockedReadTests.cs:29–90` | Authority project, focused repetitions, blocked-read probes | All five probes retained all four slots through cancellation and recovered capacity. |
| R16 · withhold publication | `eng/run_tuple_ci.py` and [preparation procedure](../../../../../docs/pre-adoption-publication.md#bind-qualification-to-the-proposed-source) | `collect.py`, `strict.py`, `verdict.py` | Protection failed on superseded input. Full qualification on current main **NOT VERIFIED**. |
| R16 · hosted main publication | `.github/workflows/tuple-ci.yml`, `catalog-builder.yml`, `source-release.yml` | Latest attempts and ZIP verification | Refused. No repaired release. |
| R16 · reject other sources | Publisher receipt and peeled tag | `observe.py`, `callbacks.py` | Rejected the old published SHA and the superseded green SHA. |
| R16 · Parties approval | `.gitlink-signoff.tsv` | `git show` on Parties main | Replacement approval **NOT VERIFIED**. Handoff closed. |

## Reproducible inputs and results

The [three blob pairs](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-qualify-the-platform-cancellation-repair-locally-result.md#recovery-and-source-identity) matched in both comparisons. The raw delta SHA-256 was `73750b70eb5c30e130ed35ca04efe6ded6cf2c43383e1cf47e8a9209efef5990`. Production proof blob `430a565df5ebc9b049cd5aad4a8a1ac8e3fcf468` stayed fixed. The local bundle restored the exact commit, tree and three files in a fresh bare repository with only the required parent. The companion files are under `/mnt/data/Platform-1.319-5423dda1/`. The archive contains the full gitlink inventory, test identities, command and XML digests, selector manifest, catalog differences, source drift and hosted observations.

| Input or result | SHA-256 |
| --- | --- |
| `eng/builds-tool.lock.json` | `2a7945d69b80f17c2cf04fccdf2b156c98b5138252a1a97596dc8483cf2297a6` |
| `eng/owner-packages.lock.json` | `839a62a76091e3b91fad3cd45b5585db3b242fbb3b6ceba2a616cc765faa813d` |
| `eng/module-intake.json` | `c48c88b4506f91fb1330a2cd010ffa35b1c060eb96676275954e9627bcaf4d47` |
| `eng/current-tuple-source.json` | `db4c4ea0302028cfd90028b87b8d0b727c62480183eb0f79424c8a33d9a95fa6` |
| Catalog comparison | `454bdbc3a479f4e2222e1314ef1243d090348e38fc1f7a3170feea9d8297511e` |
| Loaded member map | `9c875158c1d480ed8542d61a07ca758e58c9c0e498ff0b1f19d9d4cdc3344d41` |
| Protection XML | `8e10cae1dd2728a9c494337f7cf3464bf43de1bf60a043ec457f3306eb095b00` |
| Protection log | `42fd5f78cd9e8b89d0c42e018a9ac72cf6b8e515c0912186fd64f91e95fc8432` |
| Selector manifest | `730d392abecb985e34032fee99d5963adafd9c8d02cc76d6b2e87048ed471e69` |
| Entry and exit binary inventory | `28fb7d53d76f605e65e63cb774e4d8824b04f17c1dee1911511f2f6be634786a` |
| Local verdict | `150a30c1e674b760967ea3bfd1fe21cd0fa9e36ab86e55a26f3dc5481a9b633b` |
| Platform Git bundle for `5423dda1` | `4ff2c93fb93739ee4ec4bcc896eaabf0a0247d90d5523b1ba257ad75b67e64e4` |
| `evidence.zip`, 75 verified records and scripts | `a9e37365d083cc23636c35abace049bb619e8f52120916ae6171dee886f297b9` |

## Review

Medium review covered the three test diffs, their fixture and production callers, the unchanged proof purpose, cancellation order, cleanup and limits. It found no defect in the reapplied diffs. The independent receipt review verified both companion hashes, the archive manifest and the local links. It led to two corrections. The policy evidence now identifies the released guard lock. The cancellation finding covers the injected abort only. The failed P05 test and the live source drift remain open.
