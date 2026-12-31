# Story 1.323 · Platform and Projects release assessment · 2026-12-31

**Merged, unreleased, incompatible.** Keep [Platform preparation](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-fix-platform-native-preparation-for-projects.md) and [Projects migration](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-migrate-projects-plan.md#local-release-requalification-2026-12-27) blocked. The [December 27 results](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-fix-platform-native-preparation-for-projects-result.md) remain historical evidence on their own inputs.

## Remote state

Read back GitHub main, releases, resolved tags, runs and artifacts at 14:18–14:24 UTC and reconfirmed heads and stable releases at 14:27 UTC with verified interactive AD-7 `jpiquot`, both token overrides absent. Matched local Git objects by SHA. No remote writes or dependency changes.

| Main | Commit | Tree | Latest stable GitHub release |
| --- | --- | --- | --- |
| [Platform](https://github.com/Hexalith/Hexalith.Platform/commit/18108769542bc8f9d2a1c9230cbd734b5892d78f) | `18108769542bc8f9d2a1c9230cbd734b5892d78f` | `70c8b1c429d2962d516e845c690c067b6ead3fdc` | [v2.34.0](https://github.com/Hexalith/Hexalith.Platform/releases/tag/v2.34.0) #500068016, mutable, `699e58078831535134ff8c99ce4693928df799fd` |
| [Projects](https://github.com/Hexalith/Hexalith.Projects/commit/120b6b6e36782d8b0e3b64754f5b907121700f66) | `120b6b6e36782d8b0e3b64754f5b907121700f66` | `b2f4688cd0f60865f71abd167213cf7fcace6935` | [v2.2.0](https://github.com/Hexalith/Hexalith.Projects/releases/tag/v2.2.0) #467517394, mutable, `78718eb986195774975e1c1badb3377d21abd40b` |
| [Builds](https://github.com/Hexalith/Hexalith.Builds/commit/a075c39633016a6fd249d6afef4a844c9b009f50) | `a075c39633016a6fd249d6afef4a844c9b009f50` | `c43094681bfbca0dacbed84612da79972d25e95f` | [v6.27.2](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.27.2) #505402825 at main |

- Platform main descends from `14e296149f3510bac9218ea21d576c703831c11c` (producer) and `55a8eb917d871f48e5b0a35c61cf778d812e595c` (declarations) via [93c0dc66](https://github.com/Hexalith/Hexalith.Platform/commit/93c0dc66fcf9d6171cc90a97908a607d90871522). All four [repair blobs and modes](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-fix-platform-native-preparation-for-projects-result.md#source-and-scope) match. **17 of 18 gitlinks changed.** The last successful [source publication](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52180184521) covers the unrepaired parent. Reject v2.34.0 and earlier tags.
- Projects main contains `129b32013e157a94302977096f1e5b826020e31b` with an identical tree. Preserve the JWT and grant fixes. It selects [Platform v2.33.0](https://github.com/Hexalith/Hexalith.Platform/releases/tag/v2.33.0) at `504e7ebf429db1c8c3ef6599db01f528dcb1c13d`, Tenants `bb8d3fec` and both EventStore links at `2ecaf16c` per the [original inputs](../18/2026-12-27-projects.md#authority-and-release-selection). Platform main still tests Projects `16f07307fe64ba6f1ac37169c188a3d108575aa9`. Its manifest matches current Projects, but its Platform and Tenants links differ. The Projects v2.2.0 package snapshot is a separate input.
- [Projects CI](https://github.com/Hexalith/Hexalith.Projects/actions/runs/52965701475/job/163989124108) attempt 1 failed the legacy shared skill renderer (26 failures, 20 errors, log SHA-256 `358a4a3a5dd7a4703ced3c4b75c9d71ab0f31265fa9333b41f6d1c5a9ccb0c5e`). Product jobs skipped. Route this separately under R10. Preserve unpublished sibling work `1cb10045` (ordinary bootstrap evidence on other inputs) and `adb56b47` (gitlink changes). Neither establishes native or browser acceptance.
- CiCd `33d284fc629d55a2d4e1b0f397afad559a03a40d` selects v6.27.1 in `builds-version`. Its checkout gitlink `7aba23eb` differs. Neither module has setup, committed managed CI JSON or a delivered ref at readback. Recheck adoption before acting.

## Platform release refusal

All four runs below were attempt 1 on `18108769`. Verified downloaded archive SHA-256 against GitHub and read both refusal receipts. Neither publisher ran.

| Run | Outcome | SHA-256 of log or linked archive |
| --- | --- | --- |
| [Tuple preflight](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52967188163/job/163994061230) | Source resolution rejected EventStore. Host and tuple execution skipped. | `f8d33881dedda90b1c3628449079b748bf47b929ec56e9a9c322877ad649a4e3` |
| [Catalog binding](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52967188118) | [Passed](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52967188118/artifacts/18331245615) | `8a51164130d17cd438e440d96a1debf7c12ff1451d1783b390f8b6adfa9e4d07` |
| [Source check](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52967283447) | [Refused](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52967283447/artifacts/18330698216) `unsuccessful-callback` | `0f12a2e2e922aede79a965d014bfc4ad7df1bf82feb7eb8459f30526d9d5cd54` |
| [Source check](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52967782184) | [Refused](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52967782184/artifacts/18331052458) `unsuccessful-latest-run` | `ccdc78d54b7444e34e8b6427666aa06937db62c3bd8e060a686895d1ab7dda47` |

Replayed [read_selection](https://github.com/Hexalith/Hexalith.Platform/blob/18108769542bc8f9d2a1c9230cbd734b5892d78f/eng/current_tuple_source.py#L54-L77) against Git objects. Eight package declarations passed selection at `55a8eb91`. Main reproduced the first refusal. Compared all four [binding](https://github.com/Hexalith/Hexalith.Platform/blob/18108769542bc8f9d2a1c9230cbd734b5892d78f/eng/current-tuple-source.json) entries (blob `eaae420bfcbcb1e59266633b7c349cca63906deb`) to main independently.

| Owner | Bound source | Main gitlink | Manifest comparison |
| --- | --- | --- | --- |
| EventStore | `b9ab1f7f9c5b21c565eba68f4f5e9f8033eec2f1` | `23bcf15b2730e408a3cf2667663bda2960015d31` | Same bytes |
| Parties | `a8688a6b348611a1518b6942023c2a596b9bff67` | `ede14d892381c76855c542430a1e5c346e0a73ef` | Same bytes |
| Tenants | `f7c7b7e6d1bee245c89ba09f8a8ef492aceea8d6` | `25ce2e279a43bf75eb91c96e2839f6a76c1689f1` | Adds tenant lifecycle commands. SHA-256 `5343ced672855f9d075eb3ec1b18e0f335329ebda5414e1993a67048255038a3` |
| Memories | `a276183a4dcd3d92202ba6265d991620ff904448` | `29f3715e0b50226860aee9042cc6d94f31338575` | Adds package MTP candidate profile. SHA-256 `309472350b25bb265584de0e12d15560da379590e24aaf60d50fec916d99a648` |

Review intended owner selections first. Use [Platform's binding procedure](https://github.com/Hexalith/Hexalith.Platform/blob/18108769542bc8f9d2a1c9230cbd734b5892d78f/eng/tuple-source-preparation.md) on the approved tree. Keep owner source identities separate from released package provenance. Refresh alone cannot resolve the independent Builds refusal.

## Exact Builds alignment

Authenticated the published, stable, immutable `github-actions[bot]` releases, tag commits on main, release markers and package publication assets. Used Platform's [tool verifier](https://github.com/Hexalith/Hexalith.Platform/blob/18108769542bc8f9d2a1c9230cbd734b5892d78f/eng/builds_tool_lock.py) in memory. All four Module.Cli versions passed NuGet signature and registry SHA-512 verification. Both 6.25.x results match their Platform locks.

| Release | Commit | Use | Publication asset SHA-256 |
| --- | --- | --- | --- |
| [v6.25.0](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.25.0) #499431199 | `4abb324547789db4f304f0a56fda67b3f90f1866` | Projects main and Platform v2.33.0 | `716fbe3af8e9314c8572b9559bd8c39fc180337865f3c4e2b2d0d8bcc15e3569` |
| [v6.25.1](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.25.1) #499522029 | `29b3dcba9735912b0e321dc5b2287313eb6d490e` | v2.34.0, repair, current Platform CLI and tuple | `d451de1656343cb1eed7f34d404715d8c72e0e55bbd5e119e664701762f17304` |
| [v6.27.1](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.27.1) #505166127 | `2d3665a65ca6647b57537dffa4351f0e4e8e659d` | Current Platform gitlink and CiCd managed version | `b74ec039c5e2b626fc9195ec62d585275c052a4a2a7c30abea25a8daf02010c5` |
| [v6.27.2](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.27.2) #505402825 | `a075c39633016a6fd249d6afef4a844c9b009f50` | Latest only | `908db3afabf6cf29de2f0a96df47ef448bc07f126b4bbf0ca711544d2f882cb7` |

[verify_release](https://github.com/Hexalith/Hexalith.Platform/blob/18108769542bc8f9d2a1c9230cbd734b5892d78f/eng/builds_publication.py#L44-L62) accepted the repair and rejected current main when checked separately. Platform's tuple, tool lock, CLI and range still require 6.25.1 at the floor of `[6.25.1, 7.0.0-0)`. Projects 6.25.0 is below it. A version inside the range must still match the exact release, gitlink and tool identities.

**Smallest pre-adoption proposal, pending approval.** Preserve the repaired 8.0.0 package baseline by selecting **v6.25.1 at 29b3dcba** on both sides. Central handling must restore Platform's owned Builds gitlink and advance Projects' owned Builds gitlink. Keep Platform's version/tag, floor and tool lock consistent. Projects must move `.config/dotnet-tools.json` Module.Cli and `Directory.Packages.props` HexalithBuildsModuleCliVersion together, keeping roll-forward false and verifying the exact PackageFixtures.AppHost PackageDownload and Tooling hint path. Preserve the separate Evidence CLI and hosted G-6 contract. Recheck signed tool, 24 owner packages, intake and eight declarations including changed Folders 2.7.5, McpCli 6.0.5, Memories 4.4.0 and Parties 4.2.0. The approved repaired Platform tag must also replace Projects' v2.33.0 link before consumer qualification.

**Alternative if the maintainer requires current managed alignment.** v6.27.1 and v6.27.2 share catalog blob `960020a7672ceb053a34822870e12ba2f045bad4` but have different tool and commit identities. Both change EventStore to 8.2.0, Tenants to 8.3.0 and Memories to 4.6.0 among other changes. Obtain explicit owner scope for those changes and requalify both modules, including both EventStore paths, before accepting either. The existing tool lock SHA-256 `fc3d7ddf9dc0ec8c9ebab4a07964b113c11a4ee5237c01a0b84853849fa0541c`, owner lock `48d748bd66fb468c70be8ddd27f08016e62e1343d4c8f3b06cfd8a65a76939a1` and provenance `01beb10fe4a6c90d53e94a025f211a9117b39fa87c90630513106631efb1c8eb` describe the earlier cohort. Neither route is approved or qualified. No global rollback is proposed.

## Custody investigation

Two December 27 first passes failed `WholeSigningActorBudgetPreservesOriginalAndStateIoBoundary("stage-save")` at [line 687](https://github.com/Hexalith/Hexalith.Platform/blob/18108769542bc8f9d2a1c9230cbd734b5892d78f/tests/Hexalith.Platform.Custody.Tests/DeletionCapabilitySigningActorTests.cs#L663-L691). Each had 975/976, followed by three 7/7 diagnostic runs and 976/976 unchanged. The production and test directories are unchanged since `55a8eb91`.

**Hypothesis to test.** [ActorPendingFixture](https://github.com/Hexalith/Hexalith.Platform/blob/18108769542bc8f9d2a1c9230cbd734b5892d78f/tests/Hexalith.Platform.Custody.Tests/ActorPendingFixture.cs#L26-L38) signals Finished inside the async save callback just before its returned task completes. [PrivateActorStateIoLifetime](https://github.com/Hexalith/Hexalith.Platform/blob/18108769542bc8f9d2a1c9230cbd734b5892d78f/src/Hexalith.Platform.Custody/PrivateActorStateIoLifetime.cs#L4-L23) checks the returned task. A continuation can see the signal while the task is still pending. Lookup already expects Unavailable in this case, obscuring early exclusion. Sign can also return Unavailable instead of Unknown. The original failures lack the task timing evidence needed to prove this cause. Test both sides of actual task completion deterministically, retaining the 30-second budget, unchanged pending bytes, zero signatures, original request identity and restart assertions.

Diagnostic only on `18108769` with its recorded Builds `2d3665a6` in standalone direct clones under `run-with-temp`, private caches, SDK 11.0.101, runtime 11.0.1, CI=true and DOTNET_PROCESSOR_COUNT=6. Ran `dotnet build tests/Hexalith.Platform.Custody.Tests/Hexalith.Platform.Custody.Tests.csproj -c Release -p:UseHexalithProjectReferences=false --disable-build-servers -m:4`, then the Release DLL with xUnit XML, full and with the method selector. Build log SHA-256 `1083b0f79da8bc38674ccea6877a27766a4d0e78ddfc9cfeba53cfb329dbe223`, DLL `1e57b0ee4d7e51e8f2d598ee63e3d1c2a470db5cf69d6607a7de8c48de461d9b`.

| Run | Result | SHA-256 |
| --- | --- | --- |
| First full | 976/976 | `233d6f75eb2f7b6f5f51455219bee5739b4c0b7e564230947f986119a7610522` |
| Focused | 7/7 | `bafa66e52df806e5555e6278a9ad3a070cf03d44e417dee37f517f8814a12b0d` |
| Separate copy of same runtime, 24 focused invocations | 168/168 including 24 stage-save | `89bbd46308f689131c60657423a4c749b402100c387cfd04c1072dcaaa7d96b1` (sorted XML checksum list) |
| Second full | 976/976 | `0a710249371a670e540ce9688cbc3ca39e4db7226bb9ce63c4cfb8ee0ed61a3f` |

No reproduction on this different catalog. No clearance of the earlier failure or full Platform qualification.

## Nine unverified live cases

AttemptStore 48/49 and Protection 686/694 previously returned exit zero with skips. The [tuple inventory](https://github.com/Hexalith/Hexalith.Platform/blob/18108769542bc8f9d2a1c9230cbd734b5892d78f/eng/tuple-ci-current-suites.json) cannot certify these cases. No live service was exercised during assessment.

| Required coverage | Availability and execution boundary |
| --- | --- |
| 1 hosted [AttemptStore writer](https://github.com/Hexalith/Hexalith.Platform/blob/18108769542bc8f9d2a1c9230cbd734b5892d78f/tests/Hexalith.Platform.AttemptStore.Tests/HostedAttemptStoreTests.cs#L16-L75) | All seven `ATTEMPT_STORE_LIVE_*` settings absent. Require operator approval of [the hosted fixture](https://github.com/Hexalith/Hexalith.Platform/blob/18108769542bc8f9d2a1c9230cbd734b5892d78f/docs/contracts/attempt-store-v1.md), retained staging writes, canary and denial checks. Operator provides endpoint, region, bucket and separate scoped reader/writer pairs through the process environment. Never record values. Require actual serialization and scope assertions. |
| 7 [OpenBao cases](https://github.com/Hexalith/Hexalith.Platform/blob/18108769542bc8f9d2a1c9230cbd734b5892d78f/eng/ext-protection-1/probe_erc_native.py) | Local Docker lacks the exact OpenBao 2.6.2 digest `sha256:11fd73a2102cda9c55d5d881a8c3210303146a7ec1e8ac76f526e175c6d24641`. On an equipped isolated runner use `eng/ext-protection-1/probe_erc_native.py` with the Release DLL and frozen runtime manifest, both SHA-256 bound, fresh output per invocation. Run default five erasure cases, `--diagnostic` for BootstrapAndWrapOneRoot and `--bootstrap` for shipped genesis separately. Verify 5 + 1 + 1, isolation and cleanup. |
| 1 [real Dapr/Redis case](https://github.com/Hexalith/Hexalith.Platform/blob/18108769542bc8f9d2a1c9230cbd734b5892d78f/eng/ext-protection-1/probe_dapr_source.py) | Local Redis 7.4-alpine is present. The harness requires daprd 1.18.7 and the local binary is 1.19.3. Use the exact isolated runtime with `eng/ext-protection-1/probe_dapr_source.py --assembly "$dll" --output "$fresh"`. Require one pass per phase (large, legacy-seed, legacy-default-refusal, legacy-read), measurements and cleanup. |

Bind independent results to the same candidate and binaries. Reconcile all nine by name with zero outstanding skips or failures, retaining the original results. Unavailable inputs stay unverified. No substituted services, manual enable flags or blanket waiver.
