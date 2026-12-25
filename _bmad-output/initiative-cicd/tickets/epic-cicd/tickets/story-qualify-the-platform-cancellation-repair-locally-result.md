---
title: "Qualify the Platform cancellation repair locally"
ticket: 322
status: built
baseline_revision: "fc047cf3ecef89418838b367e7134e8e7d57abb5"
interactive: true
review: high
---

# Platform cancellation repair | Story 1.322

## Preparation branch verified on 25 December 2026

After the original local run, the maintainer requested a push. At 15:55 UTC the remote branch `fix/platform-cancellation-1-322` pointed to [Platform `fddcc60e15cbbf125b4b9ee720c74bfbf54a995b`](https://github.com/Hexalith/Hexalith.Platform/commit/fddcc60e15cbbf125b4b9ee720c74bfbf54a995b), tree `60956b783db430fc38b67c61a90ca4ef8791194f`. Main remained at its sole parent `e942adf4814da7413e7f3168e1dd30b7247d5f66`, tree `bf40898c64c9c6e600593ead2e5c4eb3efeea10f`. This was a [pre-adoption preparation push](story-migrate-platform-plan.md#intent). No PR, merge, dispatch, release, adoption or Parties handoff occurred.

The new parent includes the separate Secrets.Inventory change to `DaprHmacCurrentTrust.cs`, blob `46052ee5052377c6ed5af465f897988969bc13aa`. A fresh standalone clone received exactly the three test changes in the recovery table below. Their old and new blobs and modes match the original candidate. All other 33,219 entries matched the new parent, including all 18 gitlinks. The unchanged inventory SHA-256 is `71577020ed5bcedb3da7d00d8d423c2ce4abd03762bcb0aaaa9b30b90a37e108`.

The final checks found no Platform adoption configuration or delivery ref. CiCd main `3d6b528d1afddb7112ab78c238daa1d4eddbbd93` and the accepted delivery `9c83133d8d4f6bec1876c7965251518ff514e713` still agreed on the relevant inputs. The read-only check of Parties `793b1b31a59795f291bde4446818c76927c112e2` matched the delivered files and Builds v6.23.4 `82ffd84987ea2acc46319bb44edcc413bae9404c`. Platform retained the same pin. The signed cohort selected Tenants 8.2.6. Historical 8.2.4 was verified separately.

**All 89 required checks passed on the new commit.** The complete runs used a clean tree, isolated scratch space outside Git and no recursive checkout. Source and assembly checks matched at entry and exit.

| Check | Result on `fddcc60e` |
| --- | --- |
| Cancellation and timing | Authority 111/111, five runs of four focused cases and five blocked-read probes passed. Admission joined the blocked work. The delayed proof failed at the earlier timestamp, passed at receipt and failed at expiry. |
| Runtime and Protection | Runtime 894/894. Protection passed 679 with the same eight skips by name. One Dapr/Redis, six OpenBao and one native bootstrap case remain unverified. The two full suites ran sequentially without instrumentation. |
| Host and Works | Signed host inventory matched, including `WorksRegistryWriter.targets`. All 12 fixture checks passed. Works selected EventStore 7.6.0 from the pinned catalog and passed 268/268, including hard-link rejection. |
| Selectors | 39 groups passed with 481 current, 29 base and 27 extension cases. Groups 7 and 29 also passed individually. The ancestor-repository control failed as expected. The verifier rejected both a substituted selector and a nonzero exit with passing XML. |
| Other retained projects | Identity 360/360, Custody 921/921, Custody.Component 9/9, Secrets.Inventory 90/90, OwnerServices 2/2 and Secrets.Custody 178/178. |
| Build, dependencies and policy | Package-mode Release passed with 12 warnings. Graph, Catalog Builder, 22 reader cases, 355 SDK evaluations, 13 owner DLLs and 157 copies, 168 Python tests, 99 source-release tests, locked setup, signatures, released audit, action checks and full-message lint passed. |

The local evidence directory is `/mnt/data/Platform-1.322-push-e942adf4`. Its archive includes the runner, commands, dependency and blob identities, test names, XML and log digests, negative controls and final pre-push checks. The restored bundle reproduced the exact commit, tree and parent.

| Receipt | SHA-256 |
| --- | --- |
| `Platform-1.322-fddcc60e-evidence.zip` | `580ffee9d674a941bfa413d589ce58cd142d738f83f21561686b9e1d9a6ff19f` |
| `Hexalith.Platform-1.322-fddcc60e15cbbf125b4b9ee720c74bfbf54a995b.bundle` | `eaa47e2400c547a3d678e2d6d339f419e7054a84e7e2d54569a8851f132476ec` |
| `gate.py` result | `8ad07e8682b30fb9a9a7262768153cc7306ed670e6a308c0fa659724c3a93410` |
| Platform remote branch and main readback | `b70de8da78640f6c6e6c545735f332e4cb8944ae8b2c8f76e9a16352e5c339fe` |

## Local qualification on 25 December 2026

**Built and locally qualified.** This record applies only to Platform `b93050e47d9e7609df6ceadc84a71abcf3685510`. It grants no push, PR, merge, dispatch, release, adoption or Parties handoff. Story 1.319 still owns hosted work and approval.

The maintainer approved the existing Builds v6.23.4 delivery for this run, including the committed Tenants 8.2.6 cohort, separate historical 8.2.4 verification and exact counts **481 / 29 / 27**. These approved inputs supersede the story’s v6.23.2 and 480-current assumptions for this candidate only. No pin or suite changed.

### Recovery and source identity

- Fresh Platform main and sole parent `673c7d4d2ec6a5a3de28a47273b5c0a42676b716`, tree `2cee0fa885bd9a24f4b7d804fffedd1bab595163`. Candidate tree `edbf4d949baaf458ef213ed9e5ebd894a6bb02d3`. Both authority checks matched live main at application. The local bundle `Hexalith.Platform-1.322-b93050e47d9e7609df6ceadc84a71abcf3685510.bundle` has SHA-256 `2bcdffceed381bac43d83f96949377aeaa8d730b35936b6c09de95ee547ba65d`. A separate bare repository with the parent and no candidate verified the prerequisite, fetched HEAD and matched the commit, parent, tree and raw delta.
- Main moved after the candidate was frozen. The final read-only fetch at 14:33 UTC returned tree `bf40898c64c9c6e600593ead2e5c4eb3efeea10f`. The check at `e942adf4814da7413e7f3168e1dd30b7247d5f66` found a separate change to `Secrets.Inventory/DaprHmacCurrentTrust.cs` and verification tooling. No results transfer to newer main. Recheck for an equivalent repair and repeat all gates on any changed source.
- Original [blocker report](https://github.com/Hexalith/Hexalith.CiCd/blob/514bd1ff2add282cb5b691eb00d9eb2e41f13b26/_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-qualify-the-platform-cancellation-repair-locally-result.md) SHA-256 `cf41556e1e8f76a2f46ac5e389b99ec5871e7b1c556b239ae5a10b01bd2d3f31`. Rechecked the original bundle `8ddc4837c953fc4fbdf111cb7b11ffe8b2772093420c361440a7b5ac09f92b27`, prerequisite v2.29.1 `2e8a69271a1190081e199b29f4e524e7ba1e68be`, sole HEAD `015fccf4bdb6425fc4c310d72f479426fd939e69`, tree `08b9d21367bbd875533a2207ba0f5add1861c74f` and sole Authority test delta before use. The original bundle is intact. Sixteen direct references changed since that parent. Fresh main still had the original administrator test. Only its missing delta came from the bundle.
- The other two edits address failures reproduced on fresh main. Each path below has the prefix `tests/Hexalith.Platform.` and retains mode 100644. The Platform diff totals 27 insertions and six deletions across three tests. All 33,190 other entries match the base, including modes and all 18 gitlinks. Inventory digest `336723e7b074dbe4c8c61023967ef4d820ae88ef113de745c63bddf5e086a9a5`.

| Path suffix | Parent blob | Candidate blob |
| --- | --- | --- |
| `Secrets.Authority.Tests/AdministratorChannelTests.cs` | `4a62c623f146db892f5847883ff9307fd67be4d6` | `4576d258990df76c3ec8e3185ba2698ccbe23c3d` |
| `Secrets.Runtime.Tests/IndependentEffectAdmissionTests.cs` | `897b810c79db41a2e15703f8db6c3f4499a74adf` | `d1be241ee09b44c0ed9e39d4873dd96e259a2aae` |
| `Protection.Tests/RestrictedPrivateCommandReceivingTests.cs` | `dc9e6da11afae0c4f64803a45d52d902cd1df3fd` | `6e055b862284ce95a29e63507e51c831c256fd2e` |

### Delivery, host and Works

I used `TMPDIR=/var/tmp run-with-temp` outside Git with private NuGet caches, one diagnostic checkout and a fresh standalone qualification clone. Both fetched main with recursion disabled. Only direct dependencies were checked out, at their recorded commits. The second set used objects from the disposable first set. The committed SDK 11.0.100 policy selected 11.0.101 via latestPatch. All authenticated reads used the verified interactive profile.

Platform remained pre-adoption. No adoption config, setup entry or delivered Platform ref was present. The existing scoped preparation authority preserves every owned path. At intake CiCd `75a9718f2e20c3e0e1dfe24b10fd5720c5606fdf` and the Parties delivery `9c83133d8d4f6bec1876c7965251518ff514e713` agreed on policy. All four delivered blobs, modes and pin matched read-only Parties `eaf40cd915c66b7a350e5fa38a787d48d1a50f90`.

- [Builds v6.23.4](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.23.4) release 497131605, gitlink `82ffd84987ea2acc46319bb44edcc413bae9404c`. The CLI reported that version and commit. Regeneration matched the tool lock and all 24 signed owner packages including Tenants Client, Contracts and Server. All 331 tool members matched the archive receipt `a94f16132529581b2ef350f1d6f3f253823176084382d046f1dfc86453d55bef`.
- SHA-256 values for the tool lock, owner lock, intake and source binding are `2a7945d69b80f17c2cf04fccdf2b156c98b5138252a1a97596dc8483cf2297a6`, `839a62a76091e3b91fad3cd45b5585db3b242fbb3b6ceba2a616cc765faa813d`, `c48c88b4506f91fb1330a2cd010ffa35b1c060eb96676275954e9627bcaf4d47` and `db4c4ea0302028cfd90028b87b8d0b727c62480183eb0f79424c8a33d9a95fa6`. The staged tree and HEAD reproduced all four source bindings. Eight package declarations and provenance matched the selected catalog. Seven release runs, 58 signed NuGets and 17 image indexes verified. The initial diagnostic intake encountered a transient index read failure. The replacement and full candidate checks each verified the entire intake.
- [Tenants 8.2.6 run](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/51698825846), release 496791410, commit `f7c7b7e6d1bee245c89ba09f8a8ef492aceea8d6`. Separately verified the retained [8.2.4 run](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50764873769), release 490479504, commit `81250a56cc42bff4aaf984c221b8af7479cf7085` against the earlier catalog, five signed packages and both distinct indexes. Full image and package digests are in `inputs.json`.
- Main already reconciled the host. The 13 files include all eight Works entries, both `WorksRegistryWriter.targets` and `WorksRegistryUiGateway.cs`. Host project SHA-256 `a82fd5c4f0a636dd7f48070a99efecc63d73e5972c3950259817532c2bb11a4f`. No inventory edit was needed.
- Standalone Works `fdc43f6eb20511125ce63eb124f1a85d920a2f6a` with its own Builds v6.23.2 declared EventStore 7.5.1. In a mixed preview, 19 children failed with a missing .NET 10 MinVer runtime and a 7.5.1/7.6.0 version conflict. The documented Platform preview uses the same direct Works revision, its sibling Platform catalog and the parent's evaluated EventStore 7.6.0. The child's declared and selected versions agreed with the local candidate switch unset. A private 11.0.100 SDK, 11.0.0 runtime, 10.0.15 for MinVer and separate artifacts kept owner builds isolated. Both base and candidate passed 268/268. The hard-link case denied access, required cleanup failure, removed the owned name and preserved the alias.

### Controlled failures

The [December matrix](story-qualify-platform-source-with-the-released-tenants-packages-plan.md#complete-runs-on-separate-revisions) records v2.29.0 at 892/894 and the old repair at 884/894. The separate v2.29.1 comparison recorded 892/894 on the parent and 885/894 on the repair. I revalidated the archived clean revisions, elapsed times, load samples, XML identities and 39/39 isolated variants per side from archive `f70b283ebe160cbca2b1c99672e1131cca5aebf04a08d426ab88d5840a27f1e6`. These are historical observations. The new runs used the unchanged Runtime production and test trees on fresh main before the cleanup correction.

External diagnostic builds timed the real worker queue, volume fence, publication, durable acknowledgments, signing, retention and proof verification. The following maxima are milliseconds. Waits can overlap. The loads are sampled one-minute host averages. Counts cover only the selected methods.

| Diagnostic run | Pass | Load range | Worker grant | Acquired lock | Cancelled lock | Completed publish |
| --- | --- | --- | --- | --- | --- | --- |
| Runtime default | 11/39 | 47–72 | 10,348 | 24,595 | 29,988 | 10,624 |
| Runtime serial | 39/39 | 38–75 | 3.8 | 3,815 | none | 3,906 |
| Protection default | 43/44 | 51–78 | 315 | 13,806 | 1,184 | 11,550 |
| Protection serial | 44/44 | 55–91 | 0.64 | 1,741 | none | 1,892 |

- Joint phase, finalization and the spool test shared four durable workers. Phase success waited 10.35 s for admission. Spool waited 2.83 s against its 2 s entry assertion. The current-authority case cancelled during a 2.98 s fence wait. The independent bounded acquisition case and all four nested-budget cases passed both diagnostic schedules.
- The temporal fixture still tested before, at and after both boundaries. Two expiry cases lost time acquiring the fence. All three installed roles and all four envelope variants failed during the default run. Valid setup and retention must precede substitution. A failed setup does not establish a precision or authorization bug.
- Legacy liability, competing physical capacity, fresh enrollment and uncertain restart exercised real storage. The materialization-ack variant returned no evidence from begin-original after 29.998 s. All eight result boundaries passed in isolation and in the complete candidate. The restart tests retained the one-effect and lookup assertions. Caller timeout alone cannot establish the final durable state.
- One executor signature was already 24 s old at signing under default scheduling. In the serial trace all 22 measured proofs reached retention within six seconds. The oldest executor age observed at verification entry was 12 s. The Protection unknown-native variant took 30.6 s with an 11.4 s fence wait. The other 43 passed. Per-variant names, outcomes and timings for all 14 Runtime and nine Protection methods are in `diagnostic/timing.json`. External processes also held the root fence. These observations support contention as a contributor. They do not prove a single historical cause.
- Fresh Authority passed 110/111 and failed the HTTP cancellation case in the full run and in one of five focused runs when HTTP returned before cancellation. The saved repair signals at the chosen blocking point and cancels the client before server abort. The independent monitor probe proves all four reads have entered the wait.
- A six-second delayed replay callback exposed an unset release and unjoined caller after the five-second admission timeout. The new `finally` releases and joins the caller while preserving the original timeout failure. The candidate control observed the timeout and confirmed both cleanup conditions. The forced case covered replay. The ordinary test also covers the custom handler.
- A six-second delay before workload signing put receipt 8.36 s after the fixture's initial timestamp. The same proof failed at that stale timestamp, passed at receipt and failed past expiry. The test now verifies at receipt. Both delayed controls retained those three verdicts, with only the corrected fixture passing. The original intent time, five-second skew and 30-second validity remain intact.

## Verification & AC Proof

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
| --- | --- | --- | --- |
| R6 · Baseline | `eng/current_tuple_source.py:54–145`, `eng/owner_packages_lock.py:247–278` | `inputs.sh P`, `intake.py` current and historical | Pre-adoption, direct-only, 24 signed owners, 4 source bindings, 8 declarations, 7 runs, 58 packages and 17 indexes. Historical 8.2.4 separately verified. |
| R16 · Recovery | `AdministratorChannelTests.cs:163–206,230–277,316–341` | `recovery.sh`, `compare-history.py`, `apply.sh`, `close-bundle.sh` | All original identities verified. Exact saved blob reapplied. Restored bundle matched. |
| R16 · Authority | `AdministratorChannelTests.cs:163–206,316–341` | `dotnet test --project … --no-build -c Release`, `auth.sh P`, `gate.py auth` | **111/111**, five 4/4 repetitions. No skips. |
| R16 · occupied worker slots | `tools/qualification/platform/BlockedReadTests.cs:29–90` | Five independent probes against the byte-identical DLL | Four blocked reads, client cancellation before server abort, three cancelled callers, immediate fifth refusal, four late faults and capacity recovered. |
| R16 · late mount fault | `AdministratorChannelTests.cs:230–286`, `BlockedReadTests.cs:76–92` | Cancellation and timeout variants, plus five probes | Empty audit, no diagnostic sentinel. Overwritten shared-cancellation control **NOT VERIFIED**. |
| R16 · Runtime | `BoundedDurableFileOperation.cs:21–59`, `IndependentEffectAdmissionTests.cs:33–44` | Full Release DLL, `-parallelMode none -result-xml` | **894/894**, zero skips, 1,351.207 s, exact discovery match including 39/39 selected variants. |
| R16 · Selectors | `eng/run_tuple_ci.py:37–106` | `diagnose.sh P`, then full collection | Isolated 7 and 29 passed. A disposable Git ancestor reproduced the Tenants declaration refusal in 29. Full groups 7 and 29 passed 5/5 and 13/13. |
| R16 · Collection | `eng/run_tuple_ci.py:44–180`, `PlatformFixturePackageQualification.cs:155–192` | `collect.py`, `strict.py`, host fixture tests | **537/537**, 35 + 2 + 2 groups at 481/29/27, zero skips or failed exits. Rejected exit 2 with intact passing XML and rejected a substituted selector. Host 12/12 including refusal of unexpected files. |
| R6, R16 · Final proof | `RestrictedPrivateCommandReceivingTests.cs:68–82`, `WorksRegistryAccessTests.cs:265–290` | `ordinary.sh`, `works-platform.sh P`, delayed regressions | Protection 679 passed, zero failed, eight skipped out of 687, all discovered names accounted for. Eight historical Dapr/Redis and OpenBao tests **NOT VERIFIED**. Works 268/268, Identity 360/360, Custody 921/921, Custody.Component 9/9, Secrets.Inventory 90/90, OwnerServices 2/2, Secrets.Custody 178/178. |
| R6, R16 · Final proof | `eng/run_tuple_ci.py:319–388`, `tests/catalog-builder/verify_sdk_gates.py:100–138` | `dotnet build Hexalith.Platform.slnx -c Release -m:2 -p:UseHexalithProjectReferences=false` with verified tool root, `retain.sh P`, `compare.py`, `neutral.sh P`, `controls.sh` | Release passed with 12 existing CS0618 warnings. Graph, Catalog Builder, 22 owner-reader cases, 355 SDK evaluations, 13 loaded DLLs and 157 copies, 168 Python tests, 99 source-release tests, released audit, signature checks and full-range commit lint passed. |
| Invariants & Boundaries | `OwnedWorkloadProof.cs` blob `430a565df5ebc9b049cd5aad4a8a1ac8e3fcf468`, `policy.py:6–24` | Full tree comparison, `final-check.sh`, `gate.py` | All 89 required receipts accepted. Entry and exit hashes matched. No changes to purpose, authorization, deadlines, worker limits, selectors, inventory, assertions about behavior, audits, skip lists, pins or owned content. |
| R16 · Return | `close-bundle.sh:7–26` | Restore against exact parent, verify command receipts and XML | Recoverable local input available for Story 1.319 at this exact revision. No publication or Parties action. |

## Receipts and reproducibility

Use `/mnt/data/Platform-1.322-local-673c7d4d`. The evidence archive `Platform-1.322-b93050e4-evidence.zip` has SHA-256 `42bd013074e27b3e256d065d7532b58a0682aea858d508f4a93c05e3fdcc705e`. The archive contains exact arguments, UTC intervals, clean source checks, per-command and XML SHA-256 values, historical diagnostic comparisons, all 18 dependency identities, 331 tool member hashes, host and lock blobs, all 39 child commands, counts and executed names. See `README.md`, `commands.json`, `inputs.json`, `selectors.json`, `timing.json`, and `diagnostic/`. No raw test output is required to read the verdict. The complete Runtime and Protection projects used the uninstrumented Release DLLs, one after the other, with unrelated xUnit collections serialized. Each test retained its internal concurrency. No partial runs were combined.

| Result | SHA-256 |
| --- | --- |
| Authority XML | `2a89da959dbdff2f9336b5b95db42ba17c58a07ebf63f4e613be078c884a9ff0` |
| Secrets.Runtime XML | `a4addc834e6186c0e41e586eabc0e63a68f4ac18bb94c0caec1bfa601572539d` |
| Protection XML | `8cc4769b37c71a7e92f28c6b5eb39598f5800eb9967122bbb0da27222a2906b5` |
| Works XML | `964cd6c57ff0823791a2b9c414f2543bc6d56d574cdb6365fe2c0df49f3531fb` |
| works-inventory XML | `3668253eaf534f0c50a50ee8b84f1bd2f47a3765c841d2f366f6fa076ad05997` |
| Identity XML | `b240da86a11727b517693331b031143fe2bf3e640e561745c02d4ccebb674d57` |
| Custody XML | `4a438104f242845604df0a8f3affb6f5c45bdf58f14a92cb7b3c0879623c47ab` |
| Custody.Component XML | `c3a4637ac95abe02b5898edd735f5d0a1fb5cf71f8a0d6a756b08f90f0eecbed` |
| Secrets.Inventory XML | `f5307e7a01b8bac6eae5f5634dc5a42b449f4e867e0a0ca062579d3527403df1` |
| OwnerServices XML | `d861a191c2133a2eb710feca6fcfb1cb94328e0bced864aea62ac377f7e42a1b` |
| Secrets.Custody XML | `dbd5467f34e08ee9ad82af32b91e4ab403383f89e3a850cc3eaa7de7c8c0d07b` |
| Selector manifest | `fb70f5e8b79db3f64a452524fea69f4ac2e8b0682b45553e6686118d4222094e` |
| Independent collector check | `ffaeb378eeec3810c9c6a5cd7bcaa95373ae4d03a6067cdbe32f9af753a81e37` |
| Authority production DLL | `5a32d2c2b81f4fedd71d04afaa2e0b6f1652babebdd1bec413c9db35dde8ba58` |
| Graph result | `4d6086ad114de4f60ce4d166fc218299713ccef4ecd2da6566ea345d1c94aafd` |
| SDK result | `b527ae534506d26149455d2a65448657635b01198769e33a4ed1c5bbbc863ae2` |
| Owner comparison | `30497cc8f9b09923b5864e2ab7c4b408ad457e03b28cb133dee5f61e0b1d94ee` |
| Released policy | `0f8cb25528d07786a74f187bb0d8ac6b120b487790b6d38d141ced3e5c9cc411` |
| Source and bindings | `4a84b67fe64c26a53dd8a16589f6e9034912b796fe8b214dbe71f55d6505bcc0` |
| Release binaries at entry and exit | `674a7fa2615d0c364e44a0425e60e566585139600a911ea29a0b83e53fbc4d27` |
| Final gate report | `228317980bc60aeb460da426a370ba606b74cff6009bc23a136ab790ccf4c969` |

## Review

High-depth BMAD review used fresh session-model reviewers for control flow, cross-file behavior, test gaps and contract compliance. The independent final sweep found two empty expected method lists left by a historical summary and incomplete restoration instructions. The checker refused three isolated results. I bound both names to the committed groups and the earlier failure matrix, retained the refusal digest and checked all receipts again without changing test output. I documented the historical prerequisites and tested the separate offline restore. No Platform code changes followed review. No findings were dismissed. No external target was specified. The evidence runner deliberately continues after failures to collect diagnostics. The final independent gate rejects nonzero exits, missing jobs, changed inputs and unexpected counts. The only required failing control is group 29 under the disposable Git ancestor.

The five-second admission limit can still fail under competing parallel collections. The qualification isolates collections at the runner level, preserving the deadline. The fixture joins the caller on an admission timeout. Cancellation of the entire test runner can still interrupt the client before transport completion. That case was outside the forced-delay proof. No source-level scheduling change was needed for this local run.

## Previous attempt on the saved revision

<details>
<summary>Archived blocker report from before the fresh-main run</summary>

**Blocked. Withhold the candidate.** On the saved repair, Authority passed 111/111 and all 39 selectors passed 536/536. Runtime failed 9 of 894, Protection failed 11 of 687 with eight skips, and Works failed 20 of 268. No isolated result offsets a project failure.

[Story 1.319](story-qualify-platform-source-with-the-released-tenants-packages.md) remains blocked. [Story 1.320](story-restore-parties-native-ci-with-the-qualified-platform-source.md) stays in backlog behind 1.319 with native qualification on hold. The maintainer selected diagnostics on the saved pair after the fresh-main refusal. Main subsequently corrected its pin and source bindings. The signed host inventory still conflicts with that source. No qualified revision, new Platform commit, hosted verification, publication authorization or Parties handoff resulted.

This result is the only local CiCd edit for this work. The original bundle and earlier records remain intact. During the run CiCd advanced independently to `e76b37197bd15833566afa3066cb39364b4d71f2` and included the six-line in-progress file. I made no CiCd commit. The blocked status and this report remain uncommitted.

## Authority and provenance

- In a standalone clone under `TMPDIR=/var/tmp run-with-temp`, I fetched Platform main without recursion. Pickup `2ccce7761b9ed17d84e680de3560a4cbbfc624b9`, tree `b85309388d69bb960e6155afe9370b3483e09869`. Refresh `97d8f6adec6d789b3dc56a8bdc3404d0854538fa`, tree `c848fe71163efb527192aba4ea3a1b37dde7765e`.
- Subsequently fetched `870c4470f5be9f973b0b45c181c77ed5ed66149c`, tree `a19536179f95d626cd2428056756337a2a0523ee`. Its parent `c51b06111847c8ab1534ba2239a4ef0121687eb8` restored the accepted pin and updated the four bindings (blob `f0d33c82e18738c7ba56159fcbf6df19929a611f`). Publication and selection passed. The pickup blocker is historical. Fifteen gitlinks now differ from the saved repair and the authority test still lacks the repair.
- After the local Parties object lookup missed newer main, I checked a private bare copy. Live Parties `41f0e9ccf557a3490a3ecc6e8c6f8727e2bbc081` matched the delivered files and pin. Last fetch `84901b8240c1a4ed10d5a972d7311d670faa2649`, tree `cfa65678212d9892318937efa9143f180d332793`, also passed publication, binding selection and append checks. This revision updates the Works hard-link assertion. Its existing cleanup code differs from the saved repair. No qualification results transfer. Live Parties `3860c109d817eb9de44f76d55e070cd73f9cbd35` still matched the delivered content. The actual checkout checks for all 18 references below apply to the saved pair only.
- Checked adoption, CiCd setup and delivered refs. Platform pre-adoption approval preserves owned content. The [one-time exception](story-qualify-platform-source-with-the-released-tenants-packages-plan.md#one-time-platform-authorization-and-candidate) covered 6.22.4 and 8.2.1 only. At pickup CiCd main and the Parties delivery resolved to `fc047cf3ecef89418838b367e7134e8e7d57abb5`. The two workflows, CI config, Dependabot and Builds pin matched live Parties `fbc5c0c231b844b1336c9ce89f08afccdd01fa59`. No Parties writes.
- At pickup and first refresh the pin was `2fe3e652167a5ed5d216109890e4cd1c28614f85`. The [accepted delivery](../../../../specs/spec-cicd/evidence/23/tenants-v8-2-4-release-evidence.md) and the immutable Builds release [495763046](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.23.2) require `7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73`. Both initial publication checks failed. The first remote recheck also detected that main moved between reads. I fetched that revision before checking again. Initial source selection also refused EventStore. Independent comparison on those two inputs found **all four** recorded owner revisions stale. Sixteen of 18 direct gitlinks differed then. The Secrets trees still match the original parent. No equivalent cancellation fix was present. I did not transplant the saved tree or change a pin.
- Static check on `97d8f6ad`, `870c4470` and `84901b82` found a further conflict at `PlatformFixturePackageQualification.cs:155–191`. Main imports an extra `WorksRegistryWriter.targets` and the host project SHA-256 is `a82fd5c4f0a636dd7f48070a99efecc63d73e5972c3950259817532c2bb11a4f`. The committed fixture still admits 12 names and requires `1883dbd7af9c9ff0dfe0a863d185b93e4493131108d76d62a77cb943487df39b`. Fresh execution is **NOT VERIFIED**.
- Input `/mnt/data/Hexalith.Platform-1.319.bundle`. Recovery `/mnt/data/Platform-1.322-diagnostics/Hexalith.Platform-1.322-unqualified.bundle`. Both SHA-256 `8ddc4837c953fc4fbdf111cb7b11ffe8b2772093420c361440a7b5ac09f92b27`. Verified prerequisite and object identities before reuse. Rebuilt with `git -c submodule.recurse=false bundle create FILE HEAD ^2e8a69271a1190081e199b29f4e524e7ba1e68be`. Restored into a private bare repository containing the prerequisite and lacking the repair. `git -c submodule.recurse=false bundle verify FILE` and `git -c submodule.recurse=false fetch --no-tags --no-recurse-submodules FILE HEAD` reproduced the parent, commit, tree and raw diff. Repacked file is byte-identical.
- Parent v2.29.1 `2e8a69271a1190081e199b29f4e524e7ba1e68be`, tree `3a7c1205d0a73b5f27fe473592236d07323a96be`. Repair `015fccf4bdb6425fc4c310d72f479426fd939e69`, tree `08b9d21367bbd875533a2207ba0f5add1861c74f`. Only `tests/Hexalith.Platform.Secrets.Authority.Tests/AdministratorChannelTests.cs` changed, mode 100644, `4a62c623f146db892f5847883ff9307fd67be4d6` to `4576d258990df76c3ec8e3185ba2698ccbe23c3d`, +16/−4. All other entries of 33,140 match, including owned bytes, modes and gitlinks. Workload proof blob `430a565df5ebc9b049cd5aad4a8a1ac8e3fcf468`, token reader `92c8c88f1b37ac864d99cddb5f12f9d813c6bd54`, Runtime source tree `52312fd801f8de4fafd4fe47bc37b3aebe3b1256`, Runtime test tree `7bac8ebbd5019d030c45ad9041928fe9a18fa1f0`.

| Direct dependency | Parent and saved repair | Pickup and 870c4470 |
| --- | --- | --- |
| Hexalith.AI.Tools | `894a4078097b397cfd48d58df38411f2e0aa3c86` | `894a4078097b397cfd48d58df38411f2e0aa3c86` |
| Hexalith.Agents | `4d0f141b339cc0c418801827947f6a8d76406dfd` | `4a05cabb590095f9fa7f07edc6495b7846090616` |
| Hexalith.Builds | `7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73` | `2fe3e652167a5ed5d216109890e4cd1c28614f85` → `7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73` |
| Hexalith.ChatBot | `d37c36492b4923e85b714648f845f4d072b400bb` | `55902e39d28fa7eb8ecdd3b7064758af73f0b673` |
| Hexalith.CiCd | `a6f3e0f559acc1987888f54daa5d5d92659be3e6` | `fc047cf3ecef89418838b367e7134e8e7d57abb5` |
| Hexalith.Commons | `b86bbd6384a75662b0266b4edb0764ba467c6742` | `66016ead33c61fae97a15413d988174f9c6f262a` |
| Hexalith.Conversations | `048646f6dc9eed224069a786a9b5da61a99e08c6` | `f9ec778d28d581853b80eb876dd340ab6605955c` |
| Hexalith.EventStore | `339addc25d9ca3e971a29498136d21979b21c9f3` | `7642e92e54ded6f5337a0ab8f86929b34c1ce515` |
| Hexalith.Folders | `54872e47ae591a31eedf6f2ecc663d32d7747d87` | `4d26098b1ecfef3debfc5fdcb54ce3c2f04abed8` |
| Hexalith.FrontComposer | `8d465f30b33fe77e21a8948b430c13735efa2045` | `8d1a488f873cd0eb2268380bca89a83b20c66afb` |
| Hexalith.McpCli | `b32c9d042f1bb6a1dbf03d38a91f65ca2e90c63e` | `9fb0c10b9ff3279df7ff7e1b4f5968a986e16d69` |
| Hexalith.Memories | `ed5cc5bb5ca27955a12d7fe860f5dca193674810` | `7d131a37d03fe77f0b447962f21e9de7865a26a6` |
| Hexalith.Parties | `4a35fe5b264928b27e9efd5f64ddaaced4559996` | `fbc5c0c231b844b1336c9ce89f08afccdd01fa59` |
| Hexalith.PolymorphicSerializations | `ddf6878c4b028d14be099692340027299b2b03a4` | `ddf6878c4b028d14be099692340027299b2b03a4` |
| Hexalith.Projects | `090df3feb8f80460524107bf8b2e721f103eaf73` | `f82d0db8af840352543af7af71800fbfea634f8d` |
| Hexalith.Tenants | `b10c6a914cee888791d762343c3551fd71c7aa3f` | `73415fbab10807ec814725ccbf60e0f486cff8a8` |
| Hexalith.Timesheets | `7c3a36ed821fc6a493447cf4c6663ac3774bfc14` | `6b7a877da4c4306f76d87835ec9bd645adbe3032` |
| Hexalith.Works | `c3845823f509721e8dc1a9a1237c16f2f4cc4cc9` | `cbb9cd59d3f22d84b46b56dff5e28ea06d58fb78` |

## Saved pair inputs

Both detached checkouts used direct checkouts only, private NuGet caches and the committed 11.0.100 latestPatch policy (SDK 11.0.101). Compared the CLI manifest, supported floor, tuple, generated lock and executable version `6.23.2+7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73`. Signed CLI archive `e90d7653c1b1d167829b9ff3415cdd1444e6bcdba63097b6dc9623a632200df3`, 331 members. The 24-package owner check regenerated the committed lock in memory from the recorded pin and Parties closure, including registry SHA-512 and signatures. Catalog blob `b12503da3c5d1adb067c3405eb5aa074d4a0d2c3`, release declarations `2ebc74236a615682bc9cbf1cdb9d3ccfee9e152c`. Checked staged and committed bindings, eight release declarations and producer tags separately from owner checkouts.

| Saved repair file | Committed object |
| --- | --- |
| `.config/dotnet-tools.json` | `3a9cb7d5295d80df050733f26a5c8e6c6d1afc34` |
| `eng/builds-tool.lock.json` | `917d32c6510ccc6721cc43a8d79f3aaa22a88b9c` |
| `eng/builds-tuple.json` | `feb32c8ff34a8bd874cb67fda88253d35f0da025` |
| `eng/current-tuple-source.json` | `23d7625229e58799a861607827cdaee729c5af56` |
| `eng/module-intake.json` | `94ec91f2e003bb92920dc42ce720c3bb462188d5` |
| `eng/owner-packages.lock.json` | `2818f4a38c9711794cb93a46a2ab2f0ab8024801` |
| `eng/run_tuple_ci.py` | `20c759261e643ffef4e3a3148dede3a1f6a30b15` |
| `eng/tuple-ci-base-suites.json` | `349a4b7b23849351700e49c11dcd2d62d13934c1` |
| `eng/tuple-ci-current-suites.json` | `a4431b0b281b9de37b9c98bc401921fe102de610` |
| `eng/tuple-ci-extension-suites.json` | `4124bbb6eb61f807d430081b2e9bb46b55af7284` |
| `global.json` | `701104b3d54283ad578b7e1e71aca01d1a59d523` |
| `hexalith-platform.json` | `f1db9f049b4f55103a4c8175683ceaab1fb10548` |
| `package-lock.json` | `dd6a071a2a5d6511ca88d805c94940d9c5738543` |
| `src/Hexalith.Platform.Composition/Declarations/provenance.json` | `4c69210b77844402d25640f4e28b4648b0379818` |
| `src/Hexalith.Platform.Composition/PlatformFixturePackageQualification.cs` | `a57743f7cb8828579fdead7ada0ccfef87475b21` |
| `src/Hexalith.Platform.Protection/OwnedWorkloadProof.cs` | `430a565df5ebc9b049cd5aad4a8a1ac8e3fcf468` |

The seven latest intake entries passed release, run, tag, declaration classification, 58 signed NuGet archive and 17 Buildx index checks on each saved revision. Append-only check passed against the parent and refreshed main. Historical EventStore intake 6.0.0 stays separate from the catalog’s 7.5.1 packages. Folders 2.7.3 includes server, workers and UI. Conversations uses 2.5.3. Tenants 8.2.4 producer `81250a56cc42bff4aaf984c221b8af7479cf7085` matches [release 490479504](https://github.com/Hexalith/Hexalith.Tenants/releases/tag/v8.2.4) and [run 50764873769, attempt 1](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50764873769/attempts/1). Five archives matched. Domain index `6a0576f4c187754f1da84120497505167edabe25a245c14df405b835fa44cf39` and API index `5e773a5b00819db38651328cbb51209243af623bf6b04b9ccc06b2f20ea5fe99`. No image admission. The first intake diagnostic used an incorrect top-level lifecycle path. The full replacement used Platform’s classification routine. The receipts retain both attempts.

## Cancellation

Ran the uninstrumented Authority project before the focused and supplemental tests. Parent **109/111**, exit 2. Cancelled HTTP completed without the required exception. The fifth caller received cancellation instead of immediate I/O refusal. Per-run parent focused counts were 4, 1, 3, 4 and 3 of 4, including a failure with a late fault after cancellation. Repair **111/111**, then five independent 4/4 runs. Zero skips. Both sides passed five separate blocked-read runs. None replace the ordinary project tests.

The fixture waits for entry into the chosen blocking operation. Both HTTP cases observe client cancellation before signaling server abort. [BlockedReadTests.cs lines 13–92](../../../../../tools/qualification/platform/BlockedReadTests.cs#L13-L92) checks the released monitor after four blocked reads, cancellation of the HTTP request and three callers, immediate fifth refusal, no early slot reuse, four late faults, recovered capacity, empty audit and no diagnostic marker. The ordinary, production and supplemental Authority DLLs matched within each checkout. Parent SHA-256 `e486bc0fdf2c7c3a21c172d4c49c4caba26c98ad38d083f56f128c45ccc93138`, repair `dcbaf672914bc63e8e4779411ca7bd9ed42d5ccc658dcab2fc3bc387386ab2db`. The overwritten shared-cancellation control remains **NOT VERIFIED**.

## Runtime investigation

[Historical failures](story-qualify-platform-source-with-the-released-tenants-packages-plan.md#complete-runs-on-separate-revisions) are separate observations. v2.29.0 ran 892/894. The December repair ran 884/894. This comparison uses v2.29.1 as parent. Each full test ran in its own process with unchanged Release binaries and normal collection parallelism. Isolated controls use the same release DLL with one method and all data rows, alternating which revision goes first. No isolated pass counts toward a full project.

Parent 892/894, repair 885/894. Zero skips. Both exited 2. No new regression was authorized for the saved pair. Historical columns name failed data. The last four columns give passes / total. A dash indicates no historical failure in the linked matrix.

| # | Method | 2.29.0 | Old repair | Parent | Repair | Parent alone | Repair alone |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `JointPhaseFinalizerEntrypointTests.AcyclicPinnedInstallationsAdmitRealMetadataOnlyEntrypointWithoutNormalRuntimeOrSecondEffect` | phase-success | phase-success, finalize | 5/5 | 3/5 | 5/5 | 5/5 |
| 2 | `QualificationReceivingProjectionTests.ActualTemporalReaderSignedReceivingProjectorAndPythonClassifierPreserveExactNativePrecision` | S2.overlap-at | S2.expiry.after | 6/6 | 6/6 | 6/6 | 6/6 |
| 3 | `QualificationReceivingProjectionTests.ConcreteInstalledRoleCompositionServesVerifiedActualOwnerProof` | — | enrollment, executor | 3/3 | 3/3 | 3/3 | 3/3 |
| 4 | `OriginalCompletionLiabilityTests.FirstLargeLegacyOriginalMigratesBeforeFollowingEntriesAcrossCasLossAndRestart` | — | failed | 1/1 | 1/1 | 1/1 | 1/1 |
| 5 | `QualificationEnvelopeSubstitutionTests.SubstitutionAlwaysChangesAValidComponentIncludingWorkflowAndZeroBaselines` | — | principal, edge true | 4/4 | 4/4 | 4/4 | 4/4 |
| 6 | `IndependentPhysicalCapacityTests.ActualIndependentReceiversCompeteAcrossHeadsAndKeepAdmittedCompletionAfterLostPublicationAndOrdinaryExhaustion` | — | failed | 1/1 | 1/1 | 1/1 | 1/1 |
| 7 | `QualificationFreshCohortReceivingTests.RecipesPinnedBeforeFreshUuidReserveBindEnrollExecuteAndRecoverWithoutAnyPerRunInstallationUpdate` | — | failed | 1/1 | 0/1 | 1/1 | 1/1 |
| 8 | `IndependentAuthorityReceiverTests.ActualQualificationOwnerReceiverSignsExactOriginalAndUncertainRestartUsesLookupOnly` | — | failed | 1/1 | 0/1 | 1/1 | 1/1 |
| 9 | `IndependentAuthorityReceiverTests.ActualArchivePreflightAndSpoolReadUseOneCallerBudgetAndRetainStalledWorker` | — | — | 1/2 | 2/2 | 2/2 | 2/2 |
| 10 | `IndependentEffectAdmissionTests.AdmissionWinningBeforeRevocationDoesNotHoldNativeWorkLockAndLaterCallsDeny` | — | — | 0/1 | 0/1 | 1/1 | 1/1 |
| 11 | `BoundedInstallationAndPublicationTests.StalledAcquisitionBoundsCallersAndWorkersUntilKernelWorkReturns` | — | — | 1/1 | 0/1 | 1/1 | 1/1 |
| 12 | `IndependentResultCommitTests.EveryDurableResultBoundaryRecoversExactOriginalWithoutNewAdmissionOrCompletionFunds` | — | — | 8/8 | 7/8 | 8/8 | 8/8 |
| 13 | `IndependentResultCurrentAuthorityTests.CallerCancellationReturnsWhileTheInitialDaprReadAndAllFourSlotsRemainOwned` | — | — | 1/1 | 0/1 | 1/1 | 1/1 |
| 14 | `NestedDurableBudgetTests.NestedDefaultAndShorterCallerTokensCancelCooperativeWorkWithoutReleasingOwnershipEarly` | — | — | 4/4 | 3/4 | 4/4 | 4/4 |

| # | Variant | Parent | Repair | Parent alone | Repair alone |
| --- | --- | --- | --- | --- | --- |
| 1 | `(mode: "call-timeout")` | Pass 6.972s | Pass 17.056s | Pass 2.256s | Pass 1.493s |
| 1 | `(mode: "finalize")` | Pass 34.882s | Fail 60.001s | Pass 4.881s | Pass 4.879s |
| 1 | `(mode: "phase-success")` | Pass 19.869s | Fail 32.363s | Pass 4.005s | Pass 4.494s |
| 1 | `(mode: "phase-timeout")` | Pass 3.471s | Pass 5.424s | Pass 2.179s | Pass 2.043s |
| 1 | `(mode: "startup-timeout")` | Pass 5.124s | Pass 4.59s | Pass 1.829s | Pass 1.808s |
| 2 | `(caseId: "S2.expiry.after")` | Pass 29.063s | Pass 16.408s | Pass 10.7s | Pass 18.744s |
| 2 | `(caseId: "S2.expiry.at")` | Pass 34.285s | Pass 22.27s | Pass 12.902s | Pass 12.259s |
| 2 | `(caseId: "S2.expiry.before")` | Pass 38.221s | Pass 87.394s | Pass 11.887s | Pass 11.473s |
| 2 | `(caseId: "S2.overlap-after")` | Pass 30.272s | Pass 209.997s | Pass 10.045s | Pass 11.244s |
| 2 | `(caseId: "S2.overlap-at")` | Pass 26.737s | Pass 16.08s | Pass 9.828s | Pass 14.802s |
| 2 | `(caseId: "S2.overlap-before")` | Pass 26.467s | Pass 82.063s | Pass 9.62s | Pass 12.669s |
| 3 | `(role: "enrollment")` | Pass 69.382s | Pass 24.586s | Pass 18.605s | Pass 13.738s |
| 3 | `(role: "executor")` | Pass 42.096s | Pass 24.789s | Pass 17.222s | Pass 14.905s |
| 3 | `(role: "observer")` | Pass 45.122s | Pass 22.032s | Pass 13.16s | Pass 15.402s |
| 4 | `single` | Pass 9.707s | Pass 23.489s | Pass 2.372s | Pass 1.397s |
| 5 | `(field: "fingerprint", edge: False)` | Pass 15.33s | Pass 37.372s | Pass 0.469s | Pass 0.509s |
| 5 | `(field: "fingerprint", edge: True)` | Pass 27.845s | Pass 18.456s | Pass 0.534s | Pass 0.502s |
| 5 | `(field: "principal", edge: False)` | Pass 9.575s | Pass 24.936s | Pass 0.891s | Pass 0.444s |
| 5 | `(field: "principal", edge: True)` | Pass 9.078s | Pass 66.676s | Pass 1.264s | Pass 0.898s |
| 6 | `single` | Pass 29.789s | Pass 101.678s | Pass 2.581s | Pass 1.41s |
| 7 | `single` | Pass 52.778s | Fail 106.324s | Pass 4.296s | Pass 3.966s |
| 8 | `single` | Pass 1.62s | Fail 66.793s | Pass 1.407s | Pass 0.776s |
| 9 | `(method: "qualification-observation-original-preflight")` | Pass 0.707s | Pass 0.032s | Pass 0.238s | Pass 0.276s |
| 9 | `(method: "spool-current")` | Fail 2.423s | Pass 0.071s | Pass 0.012s | Pass 0.016s |
| 10 | `single` | Fail 5.627s | Fail 5.009s | Pass 0.772s | Pass 0.756s |
| 11 | `single` | Pass 0.145s | Fail 5.023s | Pass 0.143s | Pass 0.144s |
| 12 | `(boundary: "before-settle")` | Pass 10.212s | Pass 17.38s | Pass 9.948s | Pass 4.764s |
| 12 | `(boundary: "body-published")` | Pass 38.801s | Pass 27.284s | Pass 8.53s | Pass 6.412s |
| 12 | `(boundary: "body-transferred")` | Pass 14.442s | Pass 23.986s | Pass 11.148s | Pass 8.559s |
| 12 | `(boundary: "intent-ack")` | Pass 12.631s | Pass 27.981s | Pass 8.043s | Pass 6.46s |
| 12 | `(boundary: "materialization-ack")` | Pass 9.908s | Fail 51.867s | Pass 9.325s | Pass 4.914s |
| 12 | `(boundary: "metadata-published")` | Pass 21.351s | Pass 50.912s | Pass 8.155s | Pass 6.405s |
| 12 | `(boundary: "metadata-transferred")` | Pass 14.306s | Pass 28.917s | Pass 7.788s | Pass 6.699s |
| 12 | `(boundary: "settled-zero")` | Pass 12.932s | Pass 27.759s | Pass 10.498s | Pass 7.635s |
| 13 | `single` | Pass 0.344s | Fail 3.052s | Pass 0.447s | Pass 0.486s |
| 14 | `(input: False, shorter: False)` | Pass 0.479s | Pass 2.25s | Pass 0.031s | Pass 0.035s |
| 14 | `(input: False, shorter: True)` | Pass 0.621s | Pass 0.506s | Pass 0s | Pass 0s |
| 14 | `(input: True, shorter: False)` | Pass 0.358s | Pass 1.889s | Pass 0.002s | Pass 0.001s |
| 14 | `(input: True, shorter: True)` | Pass 0.49s | Fail 3.011s | Pass 0s | Pass 0s |

### Full repair failures

| Case | Verdict | Location |
| --- | --- | --- |
| `IndependentResultCurrentAuthorityTests.CallerCancellationReturnsWhileTheInitialDaprReadAndAllFourSlotsRemainOwned` | Fail 3.052s | `IndependentDaprAuthority.cs:line 43` |
| `BoundedInstallationAndPublicationTests.StalledAcquisitionBoundsCallersAndWorkersUntilKernelWorkReturns` | Fail 5.023s | `BoundedInstallationAndPublicationTests.cs:line 75` |
| `IndependentResultCommitTests.EveryDurableResultBoundaryRecoversExactOriginalWithoutNewAdmissionOrCompletionFunds(boundary: "materialization-ack")` | Fail 51.867s | `IndependentResultCommitTests.cs:line 96` |
| `IndependentEffectAdmissionTests.AdmissionWinningBeforeRevocationDoesNotHoldNativeWorkLockAndLaterCallsDeny` | Fail 5.009s | `IndependentEffectAdmissionTests.cs:line 34` |
| `IndependentAuthorityReceiverTests.ActualQualificationOwnerReceiverSignsExactOriginalAndUncertainRestartUsesLookupOnly` | Fail 66.793s | `IndependentAuthorityReceiverTests.cs:line 272` |
| `QualificationFreshCohortReceivingTests.RecipesPinnedBeforeFreshUuidReserveBindEnrollExecuteAndRecoverWithoutAnyPerRunInstallationUpdate` | Fail 106.324s | `QualificationFreshCohortReceivingTests.cs:line 77` |
| `JointPhaseFinalizerEntrypointTests.AcyclicPinnedInstallationsAdmitRealMetadataOnlyEntrypointWithoutNormalRuntimeOrSecondEffect(mode: "finalize")` | Fail 60.001s | `BoundedDurableFileOperation.cs:line 34` |
| `JointPhaseFinalizerEntrypointTests.AcyclicPinnedInstallationsAdmitRealMetadataOnlyEntrypointWithoutNormalRuntimeOrSecondEffect(mode: "phase-success")` | Fail 32.363s | `BoundedDurableFileOperation.cs:line 23` |
| `NestedDurableBudgetTests.NestedDefaultAndShorterCallerTokensCancelCooperativeWorkWithoutReleasingOwnershipEarly(input: True, shorter: True)` | Fail 3.011s | `NestedDurableBudgetTests.cs:line 24` |

- `JointPhaseFinalizerEntrypointTests.cs:18–120` exercises real metadata-only installation and durable finalization. Startup, completion and outer budgets remain 5, 30 and 60 seconds on the success paths. The old publication cancellation does not identify a failed durable step. Check admission, publication and acknowledgement times for each phase.
- `QualificationReceivingProjectionTests.cs:230–239,456–475` uses fixed native edges with fractional precision and ±1 ms inputs. The executor proof is checked after observer work under a separate wall clock. The signer and verifier bound validity to 30 seconds. A failed proof does not identify an edge error or prove expiry. Compare signing, receiving, verification and role-specific original reads. Retain the fractional refusal and native precision controls.
- `OriginalCompletionLiabilityTests.cs:125` checks migration of a large legacy original under injected compare-and-swap loss and restart. `IndependentPhysicalCapacityTests.cs:45` competes across heads, injects a lost reply and exhausts ordinary space. Check the winning head, reserved completion capacity and exact recovered bytes at each write. `InstalledQualificationOriginalStore.cs:18–42` can report a non-exact or missing result without identifying the cause.
- `QualificationEnvelopeSubstitutionTests` first needs a valid workflow and zero baseline before principal substitution. `QualificationFreshCohortReceivingTests` binds a fresh UUID after installation, then enrolls, executes and recovers. `IndependentAuthorityReceiverTests.cs:252` requires one execution and lookup-only recovery after uncertainty. Trace the first refused step, admission, original retention and lookup separately. A pending lookup alone cannot prove duplicate execution.
- Two additional parent timeouts occurred before the intended actions. The spool case missed the 2 s entry signal before cancellation at `IndependentAuthorityReceiverTests.cs:45`. Admission missed its 5 s signal before revocation at `IndependentEffectAdmissionTests.cs:34`. The latter path skips releasing and draining the replay callback on timeout. Review confirmed a cleanup risk. Record each loop branch and arrange guaranteed release and drain when authorized. Preserve both deadlines.

| Full Release run | Start UTC | Seconds | 1 min load range | Root lock observed / samples | XML SHA-256 |
| --- | --- | --- | --- | --- | --- |
| parent-runtime | 2026-12-24T22:44:47 | 2118.708 | [25.74560546875, 124.1943359375] | 6674/8086 | `34d70589fca3ef0ff0d94b0a44929db57dee9a42f3e6301ee7ea3edc6473ce8e` |
| repair-runtime | 2026-12-24T23:20:15 | 1228.388 | [26.84033203125, 107.826171875] | 3935/4921 | `5c256144fe3b4aaed5e849eed84c451358fa009520e3bdf42e0335494dd70c37` |

The full Runtime runs were sequential. They shared the same host and private package cache. Concurrent work differed. The parent overlapped preparation, builds, controls, selectors and Protection. The repair overlapped selectors. The records sample host load, pressure and root filesystem FLOCK ownership. PID 87151 was parent Runtime, 95633 was repair Protection, 10310 was repair Runtime. A held volume lock does not identify a waiting call. A 30 s default budget includes the four-slot durable queue. Queue contention, storage and proof age require direct per-operation measurement. Host load alone explains none of the assertions.

Observed on the saved repair, with no change to the failing calls or budgets.

- Joint phase `phase-success` cancelled at `BoundedDurableFileOperation.cs:23` while waiting for a worker for `JointPhaseCommand.cs:67`. `finalize` reached the outer 60 s boundary while awaiting admitted work at line 34 publishing evidence from test line 83. Neither result proves the final on-disk state.
- At `IndependentAuthorityReceiverTests.cs:272`, the one execution and one lookup assertions had passed. Executor proof verification returned false. The 66.793 s test duration includes work before signing. It cannot establish the age of the signature.
- At `QualificationFreshCohortReceivingTests.cs:77` public recovery returned 503 where 200 was required. At `IndependentResultCommitTests.cs:96` the expected exception occurred without hitting the materialization acknowledgement injection. Do not treat it as successful recovery.
- `NestedDurableBudgetTests.cs:24` failed the 3 s entry wait before inner cancellation. `BoundedInstallationAndPublicationTests.cs:75` failed the 5 s four-entry wait before cancellation. `IndependentResultCurrentAuthorityTests.cs:73` had reached the post-release 3 s recovery loop after checking the fifth call. Distinguish shared-pool admission, token propagation and recovery intervals.

The admission failure spans 7/23 samples with the parent Runtime PID and 19/19 with the repair PID. The repair’s stalled acquisition failure spans only 2/19 samples with that PID. The observations cannot distinguish one worker from a peer in the same process. One repair sample also contained a nonnumeric lock field, recorded separately from the holder.

All 14 method controls passed on each revision, 39 cases per side. The two complete projects still failed. The repeated admission timeout on both sides and different outcomes for unchanged Runtime source are insufficient to attribute any failure to the cancellation test delta. To isolate the first lost step, timestamp queue entry, grant, lock acquisition, durable acknowledgement, proof creation and verification in separate diagnostics. Keep the ordinary full project uninstrumented.

## Selectors

The [December runs](story-qualify-platform-source-with-the-released-tenants-packages-plan.md#selector-execution) reported 478/480 on v2.29.0 (7 and 29) and 479/480 on the repair (29). Each passed 29 base and 27 extension cases. Those observations supply no counts below.

| Profile | Groups | Pass | Required | Skip | Nonzero children |
| --- | --- | --- | --- | --- | --- |
| current | 35 | 480 | 480 | 0 | none |
| base | 2 | 29 | 29 | 0 | none |
| extensions | 2 | 27 | 27 | 0 | none |

One repair collection. Manifest SHA-256 `7db141dfa074a1ae9a0f06308491ac03e239ee4fea3c30fdb36afeed7a3737d5`.

| Group | Passed / total | Exit | XML SHA-256 |
| --- | --- | --- | --- |
| current-0 | 2/2 | 0 | `ad1c205533263694273588e1e3f48b329310817bc420b9acb0ef150d9a9931b2` |
| current-1 | 88/88 | 0 | `43214a0937dac293902252df5b826f7ed33a61ce5f45d018b9f0eae516eba629` |
| current-2 | 2/2 | 0 | `eb35908fe1df91808b6919dc192abf7a810851bfd99595df96a3c39f92c173d9` |
| current-3 | 25/25 | 0 | `f4e4f381ef23a96ec5367309c96b120f1d405de0edcf34d99e3b9c9d22845f7e` |
| current-4 | 51/51 | 0 | `53353a0eec26dc7847194de7fbbc5adebf6039c21317d9629f2fe1fcf7482272` |
| current-5 | 7/7 | 0 | `16bcb03ed5c7059e64692688107fa2a78f7b048dc07f8612cf49471ad5df67b5` |
| current-6 | 28/28 | 0 | `ec227c37ba790ae33b3e9ba11d12cdd6de97522e1dc08e53069a9d09f4aaf2f5` |
| current-7 | 5/5 | 0 | `4f2d54a68331f3cc8efd1e5369d85644148927b65b0abe2c160e231adb9e555a` |
| current-8 | 41/41 | 0 | `5c6f185950e4ea0b72e2f675b6acace2b46a5b3d30eca9b861695ca5b8fe843f` |
| current-9 | 2/2 | 0 | `94b66cc8c6ac60bbed82a8a23ebec0046f58d9b5fe9d574e6eb4ad9c66293160` |
| current-10 | 9/9 | 0 | `3666e9cd0a8f6445150ceec9973cb622e1f8421fd2d641f13df4a8872d4ae676` |
| current-11 | 2/2 | 0 | `1a84d740908bc5501c70d9223143470ceb43ced130c26b7a2651600b8a1c3e09` |
| current-12 | 7/7 | 0 | `86bc0dfe757b189eff0ac2c329bf1f589e17005912c51488e5c4260108306cf2` |
| current-13 | 7/7 | 0 | `ad2da5c7a6c712bf26e762c45e113bf4766a862f1fc376af350a984cfc1f534b` |
| current-14 | 4/4 | 0 | `5a6f9703ab9fc988270f5226938cf1210dafbcfe6bdff273f3607c1d88e6244c` |
| current-15 | 4/4 | 0 | `7bc1bdd9c88655b8c108c47eee8a08845bf1a18e6c1ea10ab3bfa9f1d45e041e` |
| current-16 | 6/6 | 0 | `9a451d99e5bdc9349a287dfe579bf9b15c41a2cef0fc32714ec2a4e3fcc68a59` |
| current-17 | 1/1 | 0 | `094a6bbe7e6386014e49ca3d2bfb9519a07dd3428e7e665cd598c1079086f816` |
| current-18 | 1/1 | 0 | `d166a563220d14599a29fb1f9c445fa5217f124dd93cbe9d201604009a532004` |
| current-19 | 1/1 | 0 | `787e8623eed24c65b9fb634490e2db09a7d53a890a85e0706302fcd6a620be55` |
| current-20 | 1/1 | 0 | `7b050548817348ed602fd9dae1fc2b6e545ddfe887b7c7995e8727072e4f3764` |
| current-21 | 39/39 | 0 | `b13a5e571f9115c4faf08ad9037ce8e4a57ea4aec047684e0b8148273c95f88d` |
| current-22 | 1/1 | 0 | `bc8bd8cbfc6026f8cbeb3e3a69612551b5110a34a72afa73cdaef8e12bbf347c` |
| current-23 | 25/25 | 0 | `01acdc2c631dc7262705d9a24de6f99c5837b9b4309d640f973f9340540f5622` |
| current-24 | 18/18 | 0 | `6cd35a81b5a6dad68c60ec775f6d49380d8b51705d76057f5bb7ed323670357a` |
| current-25 | 2/2 | 0 | `174e5f871578ed19271e9cd209993005d6279e5671760e0d05d0f9e2055ee8d1` |
| current-26 | 3/3 | 0 | `3ba44706d1cde282138c6a74a8f712df874a672c6e2f706a9cc0c35f8c03d61f` |
| current-27 | 3/3 | 0 | `34c510853accce46dbc3aa8cb27127b8ea333fe11478aa4e9b609f1e34aa0359` |
| current-28 | 3/3 | 0 | `02efe67806ea17a5c331661d2e27b6521415813f0a08d03609d6b081bbde3d83` |
| current-29 | 13/13 | 0 | `7b24322abdb7e44fbf08f50be334176427268ffb2b5ab51519d4535d24608d39` |
| current-30 | 3/3 | 0 | `965248ce8f08162ffee31bfaef0756da8e96533c4309d9c8a0a111fec7072294` |
| current-31 | 1/1 | 0 | `bd6d91896bc99e071d7c9711caff134baa90bbbd4b0f0d1a8a486b043295ea0c` |
| current-32 | 2/2 | 0 | `a9e08bc377799136b4170cf6329c00cf101305691204c6247b4067583e0856a9` |
| current-33 | 32/32 | 0 | `31cbc802c53656047ab8cda88d0dfb343828d6cbe73a5d7ea7f0dfa50f2f1aa2` |
| current-34 | 41/41 | 0 | `b8d28b118fc07f665cf8e44c00df11089d5de76a17bd05d28fc033ee419359ca` |
| base-0 | 27/27 | 0 | `e1509e86bac3886b87518e29013a38e35316161b68359bbf3f0d07b6fe929a0d` |
| base-1 | 2/2 | 0 | `398eecccf93dec0938721fdae90e19f8f4e112205ad2327be17e31066a031a07` |
| extensions-0 | 15/15 | 0 | `5dcf6ed31e3d8cae70ae13dfd0ed040b0d27e466b5c3cfe6d875f97f43511c06` |
| extensions-1 | 12/12 | 0 | `b5843836dea53d43aa404d63f1b9265fa923281a835892cbacfc6e547771490f` |

- Group 7 tests server-scoped Dapr listeners and tokens on a composed model, without starting the simulated executables. `PlatformRoutingCatalog.cs:146–165` builds the mapped owner under a five-minute or shorter remaining deadline. The isolated method and group are separate observations. The isolated test passed on both sides. Parent 69.362 s, repair 174.585 s of process time. The historical owner compilation timeout remains unexplained. Capture the build start, child exit and remaining reader deadline on recurrence.
- Group 29 calls `CompletePackageQualificationRefusesTamperedClosureAndMissingOrMismatchedLockEntries`. Each saved side passed the method from scratch outside Git. Only the deliberate negative controls used a new disposable Git ancestor. Both failed resolving `modules[0].lifecycle.tasks[0].executable` for Tenants. `ManifestPathValidator.cs:23–41` walked above the fixture. The full collection kept scratch outside Git and did not change shared directories.
- `PlatformFixturePackageQualificationTests` checks the seven signed Works files, including `WorksRegistryUiGateway.cs`, and refuses unexpected files. The selected class passed 12/12 on each saved side.

## Retained checks

Both package-mode Release builds produced 12 warnings and zero errors. On the repair, graph audit covered 34 projects, SDK evaluation passed 355, Catalog Builder passed 15 with verified consumer binding, and the reader passed 22. Thirteen DLLs per reader receipt and 157 local Release copies matched the signed members. Tenants Contracts `ca07745a64d67505741ed33449391a6b8f39252974617209e16690bdec6eca90` and Server `2c9344f9707eb0dc2d84d57ef7c61cfff416eb55265c13e76a41cf77cf142cc2` had nine copies each. Client was locked separately.

The source-resolution fixture inherited the published tool override on the first run, which failed 11 of 15. A complete run of all 15 Python suites with their native defaults passed 168 checks including the seven required suites (86). The released guard audit, action checks, locked install, signature audit and commit lint passed for the saved parent-to-repair range only. Platform’s `npm ci --ignore-scripts` reported one moderate advisory. `npm audit signatures` verified 315 signatures and 56 attestations. `npm run test:source-release` passed 99/99. No dependency or audit setting changes.

| Release project | Passed / total | Failed | Skipped | Exit |
| --- | --- | --- | --- | --- |
| Identity | 359/359 | 0 | 0 | 0 |
| Custody | 921/921 | 0 | 0 | 0 |
| Custody.Component | 9/9 | 0 | 0 | 0 |
| Secrets.Inventory | 90/90 | 0 | 0 | 0 |
| OwnerServices | 2/2 | 0 | 0 | 0 |
| Secrets.Custody | 178/178 | 0 | 0 | 0 |
| Works-direct-catalog | 248/268 | 20 | 0 | 1 |
| Protection | 668/687 | 11 | 8 | 2 |

- The first Works launch mixed an exact framework with patch roll-forward and exited 156 before tests. Running both frameworks at 11.0.0 on the mixed installation gave 241/268. A private Core and ASP.NET 11.0.0 installation with the direct EventStore source exposed missing SDK, then missing sibling catalog in child builds. All attempts have separate receipts.
- The complete Works DLL run with private SDK 11.0.100, pinned sibling Works `c3845823f509721e8dc1a9a1237c16f2f4cc4cc9` and sibling Builds v6.23.2 passed **248/268**. All 19 owner preparations failed HXW0003. `Works/Directory.Build.props:48,148` defaults to EventStore 7.4.0 and requires 7.5.1 from the catalog. No candidate bypass. Separately `WorksRegistryAccessTests.cs:280–289` expects the original marker removed for the hard-link case while `WorksRegistryCredentialFile.cs:209` refuses removal with multiple links. Verify the intended cleanup and the sibling's release selection on the exact next base.
- Protection **668/687**, 11 failures, eight existing skips. Dapr/Redis and OpenBao remain **NOT VERIFIED**. Observed transaction, native history, proof, restart, refusal and guard failures during overlap with parent Runtime. The timings do not identify their causes. Repeat the full project separately with queue and publication timing before claiming resolution.

| Case | Verdict | Location |
| --- | --- | --- |
| `OpenBaoErasureRootIntegrationTests.PinRaceOrdersBeforeManifestOrLosesToTheCompleteManifest` | Skip 0s | — |
| `OpenBaoErasureRootIntegrationTests.ThousandTargetManifestReturnsCompleteOrderedOriginalVector` | Skip 0s | — |
| `OpenBaoErasureRootIntegrationTests.NativeTenantAndCompleteContextSubstitutionCannotDecrypt` | Skip 0s | — |
| `OpenBaoErasureRootIntegrationTests.TrimRefusesLeakedOldCiphertextAndRetainsUnrelatedRoot` | Skip 0s | — |
| `OpenBaoErasureRootIntegrationTests.LostTrimAcknowledgementRecoversOnlyOriginalNativeEpochAndReceipt` | Skip 0s | — |
| `OpenBaoNativeTransportDiagnostics.BootstrapAndWrapOneRoot` | Skip 0s | — |
| `EventStorePrivateRecordingPortTests.CompleteAuthenticatedNativeHistoryMustValidateBeforeRecorderCompletion(tail: "conflicting")` | Fail 31.075s | `EventStorePrivateRecordingPortTests.cs:line 105` |
| `RestrictedPrivateCommandReceivingTests.ReplayTerminalRecoveryReceivingBoundaryRequiresFreshNativeProofExactBodyAndDeterministicTransport` | Fail 6.739s | `RestrictedPrivateCommandReceivingTests.cs:line 72` |
| `ErasureRootLoop2OwnerTests.ReceivingGuardRefusalSurvivesResultRetentionFailureWithoutRedispatchAndLaterHealthyProgress` | Fail 40.854s | `ErasureRootLoop2OwnerTests.cs:line 40` |
| `OpenBaoBootstrapIntegrationTests.ShippedApplyInstallsAllExactRuntimeOwnerGenesis` | Skip 0s | — |
| `Fr34IndependentCollectorTests.ExactOriginalNativeBytesAndConcreteReturnComparisonAreRetainedWithoutSecondUnseal(changedReturn: False, serializedLeak: True, escapedBase64: False)` | Fail 30.294s | `Fr34IndependentCollectorTests.cs:line 42` |
| `GuardedTransactionAnchorTests.ActualNativeTransactionPublishesExactCellAndReceiptAnchorsAndRecoversLostAcknowledgments(loss: "receipt-read")` | Fail 31.922s | `GuardedTransactionAnchorTests.cs:line 21` |
| `GuardedTransactionAnchorTests.ActualNativeTransactionPublishesExactCellAndReceiptAnchorsAndRecoversLostAcknowledgments(loss: "authority-ack")` | Fail 30.189s | `GuardedTransactionAnchorTests.cs:line 21` |
| `ErasureRootLoop6DaprIntegrationTests.RealDaprSourceFramingRetainsLargeExactOriginalsAndReplaysWithDeadErc` | Skip 0s | — |
| `Fr34DynamicOccurrenceTests.ActualFingerprintAuthorizerRejectsFullCommandSubstitutionBeforeAnyProtectedSubmission(field: "correlation")` | Fail 32.395s | `Fr34DynamicOccurrenceTests.cs:line 357` |
| `Fr34DynamicOccurrenceTests.ActualFingerprintAuthorizerRejectsFullCommandSubstitutionBeforeAnyProtectedSubmission(field: "extensions")` | Fail 31.142s | `Fr34DynamicOccurrenceTests.cs:line 357` |
| `Fr34DynamicOccurrenceTests.CompleteGateUsesActualReceivingProofProducerDomainPersistedReaderNativeManifestAndReadOnlyErasure(fault: "normal", expected: True)` | Fail 30.947s | `Fr34DynamicOccurrenceTests.cs:line 99` |
| `QualificationGuardJoinTests.ReceivingWorkflowJoinsFaultedEffectAndGenuinelyRunningTriggerBeforeReleasingOwnership` | Fail 31.917s | `QualificationGuardJoinTests.cs:line 35` |
| `JointPhasePreparingRecoveryTests.RestartUsesOnlyTheExactSignedPreparingIndexAndNeverRerunsEffects(metadataOnly: True, state: "exact")` | Fail 31.533s | `InstalledQualificationOriginalStore.cs:line 21` |

## Verification & AC Proof

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
| --- | --- | --- | --- |
| R6 · Baseline | `eng/builds_publication.py:44–50`, `eng/current_tuple_source.py:69` | `builds_publication.py --revision HEAD`, `read_selection`, lock, intake and source checks below | Initial fresh refusals, later correction. Saved pair only for full input diagnostics. |
| R16 · Recovery | `AdministratorChannelTests.cs:190–338` | `git bundle verify`, restore, raw diff, `cmp` | Exact saved delta. No fresh-base application in the diagnostic scope. |
| R16 · retain every occupied worker slot | `AdministratorChannelTokenReader.cs:12–43` | Full Authority and focused repetitions, `BlockedReadTests.cs:61–90` | Four held through completion. Parent fixture failures retained. |
| R16 · contain the fault | `AdministratorChannelTests.cs:230–266` | Late-fault cases and probe lines 89–92 | Repair 20/20 focused and 5/5 supplemental. No marker or audit entry. |
| R16 · Runtime investigation | `QualificationReceivingProjectionTests.cs:230–239` and matrix above | `runtime.sh`, `single.py` | Controlled comparisons only. Historical causes remain unresolved. |
| R16 · complete Secrets Runtime | `tests/Hexalith.Platform.Secrets.Runtime.Tests` | `dotnet test --project … --no-build -c Release` | Parent 892/894, repair 885/894. Zero skips. Both exited 2. |
| R16 · Selectors | `PlatformAppModelTests.cs:244`, `ManifestPathValidator.cs:23–41` | `diagnose.sh` | Separate owner build and repository-root controls. |
| R16 · Collection | `eng/run_tuple_ci.py:44–180` | `collect.py`, `verify.py`, `strict.py` | current 480/480, base 29/29, extensions 27/27. Independent check exit 0. |
| R6, R16 · Final proof | `eng/tuple-source-preparation.md`, [six checks](../epic-cicd.md#resuming-platform-source-qualification) | Build, project, graph, SDK, reader, source-release, audit, lint and identity receipts | Required gates failed. Fresh complete proof **NOT VERIFIED**. |
| R16 · withhold the candidate | Saved and latest input comparison above | Compared project verdicts and source identities | Withheld. No mixed credit. |
| R16 · Return | `recover.sh` and bundle above | Restored in prerequisite-only repository | Diagnostic recovery only. No qualified candidate, hosted run or handoff. |
| Invariants & Boundaries | `AdministratorChannelTests.cs:190–338` | Whole-tree comparison, source checks | No added changes to authorization, workload proof, limits, deadlines, audits, skip lists, assertions, inventory, selectors or owned files. No push, PR, merge, dispatch, adoption or publication. |

## Review

High depth with independent session-model reviewers for control flow, cross-file dependencies and removed behavior, test gaps, and contract compliance. Four independent reviewers checked the saved diff, callers, test paths and diagnostic tooling. A fifth fresh reviewer covered the final evidence and remaining gaps. No external reviewer target was supplied. The sweep confirmed one nonnumeric lock field. I separated it from PID counts, preserved the sample digest and verified the corrected archive. No further findings. Confirmed the signed collector member and XML selector checks were incomplete in the first scratch verifier. The additional checker requires both projects and remeasures the locked Builds libraries, methods or classes, binary snapshots, actual exit and exact XML counts. The receipt exporter now retains failed children even with missing or malformed XML. Missing-manifest and bad XML controls passed. Checked ordinary Authority binaries alongside the probes, retained fault-injection and temporal refusals, and recorded distinct environment settings.

The original collector times out its immediate process. All 39 children exited zero before their deadlines. The process group was observed through exit with no surviving member. Timeout cleanup of nested children remains untested. The admission-timeout cleanup risk remains unresolved.

**Verdict — blocked.** No removed product guard or rejected review finding. No inference of causation from load or isolated passes. The host fixture conflict is static on all refreshed revisions. The next verification must use the then-current main, reconcile the signed inventory and host project digest under module authority, check Works catalog selection, measure durable queue and proof timing, and repeat every gate on one clean revision after corrections. The authorized saved-pair diagnostics do not grant any source or publication handoff.

## Commands and evidence

The external archive `/mnt/data/Platform-1.322-evidence.zip` has SHA-256 `f70b283ebe160cbca2b1c99672e1131cca5aebf04a08d426ab88d5840a27f1e6`. It contains exact per-command receipts, digests, input records, executed selector identities, timing summaries and the local diagnostic scripts. Times use UTC. Raw logs, package archives, XML and temporary clones stay outside the ticket. All test counts below are local observations.

The two source checks per side reproduced the same digest, including all 18 clean direct checkouts. Exit checks matched the Authority and Runtime binaries measured after the builds. The loaded reader comparison also reproduced its digest. Neither full project result was replaced by a filtered run.

| Step | Command or source |
| --- | --- |
| Release | `dotnet build Hexalith.Platform.slnx -c Release -m:1 -p:UseHexalithProjectReferences=false -p:HexalithBuildsPublishedToolRoot="$HexalithBuildsPublishedToolRoot" --disable-build-servers` |
| Tools and owners | `python3 -B eng/builds_tool_lock.py --output FILE`, compare lock, `python3 -B eng/prepare_builds_artifacts.py --require-recorded --output DIR`, `python3 -B eng/verify-platform-pins.py`, `python3 -B eng/owner_packages_lock.py --check` |
| Full projects | `dotnet test --project "tests/$project/$project.csproj" --no-build -c Release`. Runtime adds detailed output and an xUnit XML report. Works runs its Release DLL on 11.0.0. |
| Selectors | `dotnet DLL FILTER SELECTOR … -result-xml FILE` with `DOTNET_ROLL_FORWARD=LatestPatch`. The archive has every argument. Failed-exit control supplied code 2 with intact passing XML. The checker refused it and refused a substituted selector. |
| Graph | `python3 -B eng/run_tuple_ci.py --audit-only --suite current --artifacts DIR --evidence NEW_DIR` |
| Consumer and SDK | `tests/catalog-builder/verify_catalog_builder.py`, `verify_owner_package_lock_reader.py`, `verify_sdk_gates.py` via `python3 -B` with fresh evidence destinations |
| Policy | Released `audit_lint`, `guard_actions` and `guard_commitlint`, plus `node_modules/.bin/commitlint --from 2e8a69271a1190081e199b29f4e524e7ba1e68be --to HEAD --verbose` |

| Job | Count | Exit | Log SHA-256 |
| --- | --- | --- | --- |
| `fresh-publication` |  | 1 | `507e20babf586051ab77c94103a08a4ff6e4abd78e03a35c134facba49507c57` |
| `fresh-binding` |  | 1 | `e198ba28a4f4742e03fe2cf2790ac23b1f7c3e5beff84444b10df56aa55c2485` |
| `parent-publication` |  | 0 | `b45299b9fa8e324cf34a10ba424259145c6c243acfc52628e3fc64639ef7eee4` |
| `parent-tool-lock` |  | 0 | `bbf480a4638351e04f9416734666b9295c9b8951e2a8598b03137dd71e42a5e6` |
| `parent-tool-cmp` |  | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `parent-prepare` |  | 0 | `c101f3b3886669e6a9491dbe17ae19ff4b8ef55dd41ab47b628d7c81a59c98b0` |
| `parent-version` |  | 0 | `1a4b0d062b56c2c9d33d1fae0df0d5af0d4d1fd84039b65a8a999e9bad49a9ad` |
| `parent-pins` |  | 0 | `b998d16b9d5dc095ddff622405b935827576bd2fbab510f840fb7b79453ead57` |
| `parent-sources` |  | 0 | `f2f52d42f4edfb1a7b1c476019010e470be763d03523e04db14aa548e0465555` |
| `parent-owner` |  | 0 | `9a308da25b637044b28f994465f6b3ca811a5440cf4fa148722ea741f8a2538b` |
| `parent-intake` |  | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `parent-decl` |  | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `parent-build` |  | 0 | `4ac63997b748e39121799b9eed1bec5c8043ba2d376c2ea353e8799a204ec40c` |
| `parent-intake-remote` |  | 1 | `eb62b56eea31e784a83c9ac437701fa23199326c3f80d13f1c048f2bd17ebc93` |
| `parent-intake-complete` |  | 0 | `a08903953de855bc4f9436b6afd34849485b1883ed793e7e1fd80632831777d7` |
| `repair-sources` |  | 0 | `e9a0ae474b6dd59a28e39bce8a67dbacb0f0c94e565e58ba992108e13e39057b` |
| `repair-intake` |  | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `parent-auth` | 109/111 | 2 | `32d63bebb6675a2246d109328da901dc825152da16fd032e000e7cc2bf44e6a9` |
| `repair-decl` |  | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `repair-publication` |  | 0 | `b45299b9fa8e324cf34a10ba424259145c6c243acfc52628e3fc64639ef7eee4` |
| `repair-tool-lock` |  | 0 | `bbf480a4638351e04f9416734666b9295c9b8951e2a8598b03137dd71e42a5e6` |
| `repair-tool-cmp` |  | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `parent-runtime` | 892/894 | 2 | `3dce87d1bd29581a7d4dc00ab770c99921a4afad0bff4bef9f7d69f5fda22a39` |
| `repair-prepare` |  | 0 | `a2d39ea56d99a4c8aaab361e7a495761caeeaf15603bfa429661c947d42f3fa7` |
| `parent-focus-1` | 4/4 | 0 | `e68d43630f6be99ffd9c5b3b37b6d08eeab252c2525ff72f5f0068d5a8f44684` |
| `parent-focus-2` | 1/4 | 1 | `a6683f6d7f76abee28f2779a0d33ef8dd1d215c4e085b8836edf39f4b899cac7` |
| `repair-version` |  | 0 | `1a4b0d062b56c2c9d33d1fae0df0d5af0d4d1fd84039b65a8a999e9bad49a9ad` |
| `repair-pins` |  | 0 | `b998d16b9d5dc095ddff622405b935827576bd2fbab510f840fb7b79453ead57` |
| `repair-owner` |  | 0 | `9a308da25b637044b28f994465f6b3ca811a5440cf4fa148722ea741f8a2538b` |
| `parent-focus-3` | 3/4 | 1 | `f0fdd7505d50fa3157e13537fbef824831128aa7ee4af8c60bf53f3e13d7c1b8` |
| `parent-focus-4` | 4/4 | 0 | `1414f4aa3ff1d7b29f924ea4a510a50eda801199286a68d2d1cc15ea0baf2ad3` |
| `parent-focus-5` | 3/4 | 1 | `be0efe91b1c7e3ce0466fb5905c72ebff3a4b220913e042afbd3e80f94a476a0` |
| `parent-probe-cmp` |  | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `parent-probe-sha` |  | 0 | `332b3587162c49a9f1ffe89b5dda218f4ff6959c9bc9a23967b347243d4c01c9` |
| `repair-build` |  | 0 | `75ce501be004d7dbfaa878ee1d44a2a7ae4443f2be1ca8d4b0f128d68af6942a` |
| `parent-probe-1` | 1/1 | 0 | `2b4ab8b6677d1ee603ea26e007f5b7b164ee93452d0614adfed2c3dfa12e795c` |
| `parent-probe-2` | 1/1 | 0 | `5ced58aeb9b757bb4bfc32c4ad0e23e41ec4bac007b8da6d6ac71a653e6fa691` |
| `repair-policy` |  | 0 | `e29d78caa1f76485a80c7f6806a6d4aebc2cb7431042ca9b5f60a5250214705d` |
| `parent-probe-3` | 1/1 | 0 | `c9e8b4b60cd47bc034384336a18e903361cfc2d032dbce9ab5b534abdcc5a019` |
| `parent-probe-4` | 1/1 | 0 | `75d0aa38e94a5ee0e02a0d99057c2e727e4e24d461703adcf0d5c8d6b5f9e937` |
| `parent-probe-5` | 1/1 | 0 | `68d68f9ec4c1c4a401456728f1198270b05ab1d91956c805b93beaad40c0c5e3` |
| `parent-g29` | 1/1 | 0 | `ab82af74484830397c78d0a6b6914f06dec60343cc65c18c048994d086b6317e` |
| `parent-g29-control` | 0/1 | 1 | `cd3e8e6347180af26a6728e84448458c007213f1355c3b748ec6984698abc95d` |
| `parent-g7` | 1/1 | 0 | `3273668d549ef84f952b48aa090a9824c32dec66ea08ebb717c0f62086a0126d` |
| `custody-input` |  | 1 | `d3134241963977e349f16ce005a6389a61a3324d7374308f1fb824abd22b7ff1` |
| `refresh-input` |  | 0 | `37935eea6d693bb42bc8ea7f576817f4afd73da8face97525fba30e0a4c8f661` |
| `repair-auth` | 111/111 | 0 | `aec67a13a5182cd3525c731282e0bc791e554af680fa2a66051af8bcb8faf2c6` |
| `repair-npm` |  | 0 | `65deb9e5241b812a875166db23ef95563f7d22115acacd5a0989202d640fb1ae` |
| `refresh-publication` |  | 1 | `507e20babf586051ab77c94103a08a4ff6e4abd78e03a35c134facba49507c57` |
| `refresh-binding` |  | 1 | `e198ba28a4f4742e03fe2cf2790ac23b1f7c3e5beff84444b10df56aa55c2485` |
| `repair-focus-1` | 4/4 | 0 | `42c657db9a67faffae38d5ea65abeecbe309a6f49d56477bfe0e772506654056` |
| `repair-npm-audit` |  | 0 | `9160ad9fdcab37235fb0b344fa08d3b29425e61a1e3c708bff3f06c0c58fea5b` |
| `repair-focus-2` | 4/4 | 0 | `7e69bfb073da303d3d0d75cdf84a6e1d29436909343b8d106453243e55db8953` |
| `repair-lint` |  | 0 | `74a4c77e71025d4895a93edbe1a65058a907ca136cb57e358c39621c50570506` |
| `repair-focus-3` | 4/4 | 0 | `30f8d743b6cc4a538aff3d50c6230c3d8ee85a988817b0ec080d2fd39f419c8e` |
| `repair-release` |  | 0 | `7ba9750c1289d9dce43f09e655f3ea42585430eab1013fb7c57dad1894d95192` |
| `repair-focus-4` | 4/4 | 0 | `4dd1fd813ecdddda954b595e42d385c4cc06d444ee5ced9a18360061a018fa98` |
| `repair-graph` |  | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `repair-focus-5` | 4/4 | 0 | `61de3c860424409ec6f7ee8500de3d0bb423ac683e1a4649a6679667925c456f` |
| `parent-works-inventory` | 12/12 | 0 | `a03c57a7e1bf10edae6ef9cd2117deb4674bab04351b1f2a0c8aef26716a9b85` |
| `repair-probe-cmp` |  | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `repair-probe-sha` |  | 0 | `f34c6ce737f7a7e93450db9fdbeac94a7d462286ad84ba9ebdf15655dfe44416` |
| `repair-probe-1` | 1/1 | 0 | `901293cf12fd78b0f7dad712645aaf4968eada3ed6c1d93521ca0037138702ee` |
| `repair-probe-2` | 1/1 | 0 | `4ff28b70c59af52f6f50bece15a16e879d723e4aa0575e81661675eecc20cf51` |
| `repair-probe-3` | 1/1 | 0 | `901293cf12fd78b0f7dad712645aaf4968eada3ed6c1d93521ca0037138702ee` |
| `repair-catalog-build` |  | 0 | `c5011c71ea02746c29403c0242c6e833bcbdc09f3676e9f3ea061a0129f3be89` |
| `repair-probe-4` | 1/1 | 0 | `816c0f05f1c3ce967ffb39e63884cbeeb1e1a706c323317726298c02ec9e1500` |
| `repair-probe-5` | 1/1 | 0 | `901293cf12fd78b0f7dad712645aaf4968eada3ed6c1d93521ca0037138702ee` |
| `repair-catalog` |  | 0 | `0e4f113e1b6515fccf02827ee159f3a41bb88ef512314388615ec33921e2c459` |
| `repair-collect` |  | 0 | `7191ee752491eab722742804648da742a4512589134e96fdf7ee96b218c3f46d` |
| `repair-py-builds_publication` | 13 tests | 0 | `3fab125560f13ef38773db6e1f0aced3c39221f80d1e72b5e8f8a93e9a2140b3` |
| `repair-py-builds_tool_lock` | 8 tests | 0 | `a0f4118b266d1b2e81f01bc13f32228de040de181429cff3366e1df13ed2001e` |
| `repair-py-current_tuple_source` | 17 tests | 0 | `76cd51abc198487aade49f11c4e6187fe9f39d63e0567e489d6cc6a242e43390` |
| `repair-py-module_intake` | 25 tests | 0 | `9cb7c07ec8af3119644e457e5779c110f3902c3b720c335808665f7ae058ff23` |
| `repair-reader` |  | 0 | `57e526f225fafc30041d056365e65923a9c9de579a7523e52e870f3008f5f0b7` |
| `repair-py-owner_packages_lock` | 11 tests | 0 | `bbcdf3389b2630bc9b94c09771303ea2fd385807b146a4f633f9aec3f740a834` |
| `repair-py-tuple_collectors` | 4 tests | 0 | `af55efa5c3ceb122f8184c380aa405d3f3b4e7e0c1e892773d0eff31d0645c8a` |
| `repair-py-tuple_output_identity` | 8 tests | 0 | `1065d6c1869979319fcc8f1366d377adb3e675432bb1e0cbb9d93c228860aa45` |
| `repair-py-builds_tuple` | 27 tests | 0 | `969e65d600ced5fa2e88695739ee0d2f4b92ebc02dbaa8ce51d61e5a87217a84` |
| `repair-py-tuple_runtime_context` | 2 tests | 0 | `b21b79cae9f9e209c33ceb9189f68b009cb729612dbecbb8ae04f0fb2c2482a9` |
| `repair-sdk` |  | 0 | `7268d74be668fa0b693d66389e95d50f1cd22540b32b14dc50e65d46e207990d` |
| `repair-py-historical_security_packages` | 4 tests | 0 | `5ba95f05bc9024c3b6956edb3a31edba9df999f504409a7e4e58dc08074b8141` |
| `restore` |  | 0 | `da2f78f6d567b56bef02c325d1049c39cdf45c35f2776d9ee2e9d409bcbab4aa` |
| `repair-py-host_builds_resolution` | 15 tests | 1 | `879a138054827e9b4f6b5c55c49ddb63a065b2b6dd066480ada33fc92c12ac11` |
| `repair-py-verify_platform_pins` | 20 tests | 0 | `88c8739d409d6639de2532f1af0248d8c1a5f7bb60a8cb3cc8f15f12462a3eb9` |
| `repair-py-tuple_sdk_suites` | 8 tests | 0 | `489d8fec4214192d21ef621f802a943fb57007a29204410d590ff3ceb58c5003` |
| `repair-py-catalog` | 2 tests | 0 | `946b9ca3569b0c5c52447c7d16a4a92cc7755818d5e0a3b4d9982ccf408beec0` |
| `repair-py-contracts` | 4 tests | 0 | `f76ae5603e31e722066e4a3c2a6ba649fe65571ca0fd372bd0c171aa25a20060` |
| `repair-dll` |  | 0 | `c4e4bd57d20cf8bef70320b15cba47b359c13ec2214fa60b8c9a4295900ceae9` |
| `repair-neutral-py-builds_publication` | 13 tests | 0 | `9a5d8d5738c39fba5b111fb052569d177e4c30850772872ed9c17c47923d15c4` |
| `repair-neutral-py-builds_tool_lock` | 8 tests | 0 | `988ce78dcbc6ad958a909868f1540f1f8e04035fd67fb203dd52fc889230c6b1` |
| `repair-neutral-py-current_tuple_source` | 17 tests | 0 | `7b4f71a0abf0084686e11cd145a069d62039af1257ff96cf11e2592b0056af6c` |
| `repair-neutral-py-module_intake` | 25 tests | 0 | `a70cbc5d362d84c1ffa583a77a96b3ea809077b2442a6ce887bfd686dd1d7853` |
| `repair-neutral-py-owner_packages_lock` | 11 tests | 0 | `8a38b148f8e928b5dd51a1a1387e6158537ac262aed69d22fb26f0233e584c17` |
| `repair-neutral-py-tuple_collectors` | 4 tests | 0 | `af55efa5c3ceb122f8184c380aa405d3f3b4e7e0c1e892773d0eff31d0645c8a` |
| `repair-neutral-py-tuple_output_identity` | 8 tests | 0 | `1b9010f3ee76d9299c23d33a008e23fde33424e267614ab416c262a38d66483f` |
| `repair-neutral-py-builds_tuple` | 27 tests | 0 | `80c08773364c3a5f27ba63b4e02ddfab5a6cf70efa969f4bff530a83360743e9` |
| `repair-neutral-py-tuple_runtime_context` | 2 tests | 0 | `3674a294a927760bad482e3db2c4a0db2d9744cfb271ff40c1c09c9ba16a58ea` |
| `repair-neutral-py-historical_security_packages` | 4 tests | 0 | `9ccbca660653633abba35a2222012d74952c83165e5c50422d7661daf8cf228a` |
| `repair-neutral-py-host_builds_resolution` | 15 tests | 0 | `347a5182a1d0afeb3ae34a1f9a64ca6eda729311348369080b74594fbcf91038` |
| `repair-neutral-py-verify_platform_pins` | 20 tests | 0 | `cc2864c561e858b2039fda04377bfa82328063c207d99c5da7ae6f73da954027` |
| `repair-neutral-py-tuple_sdk_suites` | 8 tests | 0 | `7c5860e4840dca48969a3f05b38885e180e487f941055b6219af44b4e5e22a60` |
| `repair-neutral-py-catalog` | 2 tests | 0 | `477ef8ad86dcbd3854ffa2f606fe94f2e512bd122cc5ba437db0cee2a710431d` |
| `repair-neutral-py-contracts` | 4 tests | 0 | `1088f95b2de0e1acb6827dda0713c9801544942b2dbb61a340a0eaebe5c1582d` |
| `repair-Identity` | 359/359 | 0 | `884bbac7f421510ea2fe37e2ef8c51b9dce2866fb3c1057636b6f33a70eac2c9` |
| `repair-Custody` | 921/921 | 0 | `e7795f1eca17041a78ae6155127e5e1337f3afd31375fa404951ec11081a4c13` |
| `parent-verify-binaries` |  | 0 | `47483a653cfabcf0f067f458a02922d8d51af6b9a1e0b67c085e7c3cd6c8bbe3` |
| `repair-Custody.Component` | 9/9 | 0 | `4c8faec51ccb357c75625009f4c797afba1c760bcdce7a1aeeb28283b7368fd1` |
| `repair-verify-binaries` |  | 0 | `5e5409079648014088bcb06efd0c8ac29e7414d689b60d56d5fec5cfc529855b` |
| `repair-Secrets.Inventory` | 90/90 | 0 | `807bd4c1dec9a58e633f7baedaa2029d0fe088775d141301879d77b61d202eed` |
| `repair-OwnerServices` | 2/2 | 0 | `e2d49c8a57c0fd9c57b8569a15c8a5beb062123ffa3ca5b510bcfbfc7169923c` |
| `repair-intake-complete` |  | 0 | `a08903953de855bc4f9436b6afd34849485b1883ed793e7e1fd80632831777d7` |
| `repair-Secrets.Custody` | 178/178 | 0 | `8260c3190f39c4d5fb35c73c5fc65f0e995d238164ac0cc0184a580a5f49a6d2` |
| `repair-host-static` |  | 0 | `2c43f5861e247a6226a06a685219cff063bfddd00277558e2daed3b8a05f047e` |
| `fresh-host-static` |  | 1 | `356b820451e328806ed481c71aa821d11008881b20a32be60ce12701e42f78b3` |
| `repair-Works` |  | 156 | `6c857e33bd50db905ea69cfd16c711ddc25ba3ceecc33e06d7e881459c0c1fc3` |
| `repair-Protection` | 668/687 | 2 | `1ceb8f3ad0ec6bdbfe3b331d777baf4c2f91b893f51c622e5c249b0d21011fe3` |
| `repair-Works-complete` | 241/268 | 1 | `669d02febdc0e99880c2d718c30f6e091a2d4d01b6d8f2b25dd2017f99508f7d` |
| `repair-Works-host` |  | 0 | `ab16a3bd08d249dd49fb2f9408815c56664adcbc319efe26a171db4762525413` |
| `repair-Works-direct` | 248/268 | 1 | `aa0e1d559fd16ada40f104fe6ca12c9796fa3cc40de918adf35465c989ede488` |
| `refresh-append` |  | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `repair-Works-sdk` |  | 0 | `27ac431704dc4ce3086ce6ff1644b4cb355bf37c86bc030a0b5ceb45920fc748` |
| `repair-Works-host-SDK` |  | 0 | `ab16a3bd08d249dd49fb2f9408815c56664adcbc319efe26a171db4762525413` |
| `repair-Works-direct-SDK` | 248/268 | 1 | `e5305cebbfa8f48413b97fbedc2982e173c7832b09a365d51ee3ceb1caa099ce` |
| `works-catalog` |  | 0 | `297e8d8598a682a6e654131f31272a89fe9643c6c811780e1424ba02c3e4a348` |
| `repair-Works-host-catalog` |  | 0 | `ab16a3bd08d249dd49fb2f9408815c56664adcbc319efe26a171db4762525413` |
| `repair-Works-direct-catalog` | 248/268 | 1 | `f6b2e2162e8924ee9fb81e4abaa9940a38a67ff22e13b01078a489788fdf9649` |
| `works-reasons` |  | 0 | `80f574f7d404b841ff180cc9d1a9f4ce568fa64bb063a0fd984f82418377dfbb` |
| `moved-input` |  | 1 | `de401b9a20eb29a3e4d758a4960ddf24990059fcafaafd3c688d5b90bbbb8fa0` |
| `moved-publication` |  | 0 | `b45299b9fa8e324cf34a10ba424259145c6c243acfc52628e3fc64639ef7eee4` |
| `moved-binding` |  | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `moved-append` |  | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `moved-host-static` |  | 1 | `356b820451e328806ed481c71aa821d11008881b20a32be60ce12701e42f78b3` |
| `moved-verified` |  | 0 | `fd2c06c0376bf58ff00dbae78ab08b49d1c77d6733be8fe77ea90f36646df7f4` |
| `repair-g29` | 1/1 | 0 | `5ba1fe157baf25b200418d27476d996d7bfb0a90bcec6bacf9e7feb1fca086ae` |
| `repair-g29-control` | 0/1 | 1 | `ced5ceee9f1bef448642be08a09eb8bcb10f3449ec5aaa799ca2ab27e7d72799` |
| `repair-g7` | 1/1 | 0 | `f6e846414a1e4f56e619ea5cbc9a666ffb231264dbe8915aabba82d7cdabd059` |
| `repair-works-inventory` | 12/12 | 0 | `d4d3ef92b62471cb5d02a4203454a30a555ec81ce2b2f1db05b938256aaab510` |
| `repair-runtime` | 885/894 | 2 | `bfad83e6d8f3107164d60e8af13cd9e154528b5d5b39e6a568fe6e91291ea672` |
| `parent-isolated-1` | 5/5 | 0 | `75e5921ccd268f6e9aead6b5395e5604ea196841f98cb1f2d962a8b04406d59d` |
| `repair-isolated-1` | 5/5 | 0 | `8f439739cfc17005a62346d400b257f03721dabe4a03009777ff8b736c755922` |
| `repair-isolated-2` | 6/6 | 0 | `e685a7d2a547acbb5d94337f282ad580ba552b680474b8a543b23e00b50231f0` |
| `parent-isolated-2` | 6/6 | 0 | `d7afa5f5741a67defe59862524de352039b6901d7cef9c3532af358dcdcc098b` |
| `parent-isolated-3` | 3/3 | 0 | `a2e6985ff8d9ea5668734a6084b9b3c292fa846c4da6f2a731ba4736f998d80b` |
| `repair-isolated-3` | 3/3 | 0 | `9db68721f736ecd1d959b6656268bdb4e6c690ef31cb5ca7407c4ffb03300bdf` |
| `repair-isolated-4` | 1/1 | 0 | `4e919225eaccd8d53e4d377d9053cb1f7c78bfab8c2f64ba8101e64f262cb81b` |
| `parent-isolated-4` | 1/1 | 0 | `1da8efa06b6557343ba13f4716e312faa0b08a573523d6364be4edec68d41861` |
| `parent-isolated-5` | 4/4 | 0 | `9edca0d232d7b0ddd783ed2c60c10243e5752bdaf47ccb74ac6cae9a9f8869bf` |
| `repair-isolated-5` | 4/4 | 0 | `bcf33a26380b6b02a2807081a8ebbf2133db22b325f23d061d23fa5ef3ed82ec` |
| `repair-isolated-6` | 1/1 | 0 | `48357f3b3ff1d491aa20241caa60eedbfa6cac86a5729c8b3680de7a0b6f9314` |
| `parent-isolated-6` | 1/1 | 0 | `b6bef1dd6788842b8cfa296b6f8cb64041ae3633b293a388b3538aa9cebc21ca` |
| `parent-isolated-7` | 1/1 | 0 | `794b4b64564e893b96d8780dab5d12fa04bafbfbb6ff379098ec0bd7d3c7d45c` |
| `repair-isolated-7` | 1/1 | 0 | `8aaf88391c602fa8e86b195628a8dd998c1517c3b8f3d3de2709a05d99ceee7e` |
| `repair-verify` |  | 0 | `f0168fd57a1d7641c573ca933859248a10c366011126d9189a551a0d4d692890` |
| `repair-isolated-8` | 1/1 | 0 | `eba3e0c888f09188aaa976fb758c1a5c5e07b013ca97b609915eca73c11475a7` |
| `repair-strict` |  | 0 | `884366d489b0f4e9fe23b2d8e23da79192e7a72a9934b8e6f579ee9f93a55c1d` |
| `parent-isolated-8` | 1/1 | 0 | `b7ff6fcec16c7179493f964708df08845f0035f813a41a759235f036f15ea15e` |
| `parent-isolated-9` | 2/2 | 0 | `f0067ca76f69739a883e78a675681731dbfe87d49eeeb10e1b6b2c38a666e75f` |
| `repair-isolated-9` | 2/2 | 0 | `8e2379bc6a1e2607504e8b0e82dd899bcf919ce010a16588b1f563c2d34038d5` |
| `repair-isolated-10` | 1/1 | 0 | `f5e4b24e3c191fc12cab769857ad0718297ee2f2eacd0839ef6dfeef4cbc1bd3` |
| `parent-isolated-10` | 1/1 | 0 | `8183afd5743bc1efb4879d75a82bb9933beb75d1a54d199ba42542f72cf81388` |
| `final-verified` |  | 0 | `896cb427c45619a210b5bb257d075b3d73208485688b6d64b196be0198ec14d8` |
| `parent-isolated-11` | 1/1 | 0 | `a25a21391f776dbb71df3f4c1190dc7d215bb7e93900b9ee7e6782aa411367cb` |
| `final-publication` |  | 0 | `b45299b9fa8e324cf34a10ba424259145c6c243acfc52628e3fc64639ef7eee4` |
| `repair-isolated-11` | 1/1 | 0 | `d5cabf801f042ce8857d398eab2bd346ecc9b76071ffbbce0a017e38b6918463` |
| `final-binding` |  | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `final-append` |  | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `final-host-static` |  | 1 | `356b820451e328806ed481c71aa821d11008881b20a32be60ce12701e42f78b3` |
| `repair-isolated-12` | 8/8 | 0 | `9b09da480c9a7a4adf382fb98d921cf7f8f911f13f5ac28865747d14495a3cce` |
| `parent-isolated-12` | 8/8 | 0 | `5644334888ef53179a635b41b0ce5b5c9d11da4f06fd13699fb4404a4a731c8c` |
| `parent-isolated-13` | 1/1 | 0 | `df1f9fc27c266e7dab6b13b7c5fe6b616d784ebbf37845cf376764e34af9d36f` |
| `repair-isolated-13` | 1/1 | 0 | `dd4fb45ab42c00ae6c4e559d959870367a7f50ac37352c00c513074cb65828ec` |
| `repair-isolated-14` | 4/4 | 0 | `a3c8dbcc4cdc76855069cf4d3f8d71cf8adc7b0dffa39fc40e9bd3f03b4997e8` |
| `parent-isolated-14` | 4/4 | 0 | `fb56d07916458bab9e379dd38f0975fe8dd2dbd56959cadc06fd3c18e1a3a82b` |
| `parent-exit-sources` |  | 0 | `f2f52d42f4edfb1a7b1c476019010e470be763d03523e04db14aa548e0465555` |
| `parent-exit-binaries` |  | 0 | `47483a653cfabcf0f067f458a02922d8d51af6b9a1e0b67c085e7c3cd6c8bbe3` |
| `repair-exit-sources` |  | 0 | `e9a0ae474b6dd59a28e39bce8a67dbacb0f0c94e565e58ba992108e13e39057b` |
| `repair-exit-binaries` |  | 0 | `5e5409079648014088bcb06efd0c8ac29e7414d689b60d56d5fec5cfc529855b` |
| `repair-exit-dll` |  | 0 | `c4e4bd57d20cf8bef70320b15cba47b359c13ec2214fa60b8c9a4295900ceae9` |

</details>
