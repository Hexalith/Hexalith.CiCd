# Story 1.323 · Platform source readback · January 1, 2027

**Both Platform preparation and Projects migration remain blocked.** The [story](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-fix-platform-native-preparation-for-projects.md#step-2-approval-proposal) records the maintainer’s January 1 approval for Step 2 only. This receipt supersedes the moving inputs in the [December 31 diagnostic](Story-1.323-diagnostic-2026-12-31.md#readback). Its runs remain historical.

## Approval readback

At 11:57 UTC, using the same verified interactive profile and read-only procedure, Platform, Projects and Builds main still matched the snapshot below. The latest stable release IDs for all eight repositories were unchanged. Platform still selects the same four direct sources and the same Builds gitlink. Neither Platform nor Projects has adoption configuration or a delivered branch. The approval is for the four revisions in the proposal at `4f76c85e6b72ad5aa2fe8bf942872de4af1c7a50`. Implementation and verification remain pending.

CiCd main advanced to [`f64f13f4e76b166fb82c92cc1c6f68651be5259e`](https://github.com/Hexalith/Hexalith.CiCd/commit/f64f13f4e76b166fb82c92cc1c6f68651be5259e), tree `1770b24de3ba6962ff4899fe575d6d5ce376861d`. Only `builds-version` (blob `9773035741c24cf54ed634d90156e6949a7367c5`) and rendered outputs changed. CiCd now selects v6.27.2. Platform’s v6.27.1 tuple still conflicts with its v6.27.2 link. Reassess alignment in Step 3. No dependency change was approved.

All four owner branches moved since the original snapshot. EventStore reached `b3caa95ae28b5f036831d434ea7adfeb836cfd6d`, Parties `81df6015065463d74d103a76fb04a4fafe7d24cd`, Tenants `e277c55c56f27f8871fd98f5c5484d7033954a8e` and Memories `fb01f93cc2bf01ab5e0f816dc024b74a94d3bf36`. These heads are informational. Keep the approved Platform gitlinks fixed.

## Remote snapshot

Read-only GitHub checks began at 10:45 UTC. All eight main heads were reconfirmed at 10:52 UTC. Verified `jpiquot` under interactive AD-7 with command-local `GH_CONFIG_DIR="$HOME/.config/gh"`, both token overrides absent and `gh auth git-credential` for HTTPS. Fetched remote main into private bare repositories under `run-with-temp` with recursion disabled. Used committed objects, GitHub release metadata, remote tags, refs and existing Actions evidence. No binding generation, dependency writes, builds, product or live tests, shared checkout changes or remote writes.

| Repository | Main commit | Tree | Latest stable release, ID and peeled commit |
| --- | --- | --- | --- |
| Platform | `f82b0a1c53e9224183223114d0c526cfff5d5687` | `e27be666b254da8b3b75fb804378d7b943710041` | [v2.34.0](https://github.com/Hexalith/Hexalith.Platform/releases/tag/v2.34.0) #500068016 · `699e58078831535134ff8c99ce4693928df799fd` |
| Projects | `83ca69afe45b8fed200219b58d1940c80a5a536b` | `e0c439d32597d02e3c900ede3b0d4153cd713aeb` | [v2.2.0](https://github.com/Hexalith/Hexalith.Projects/releases/tag/v2.2.0) #467517394 · `78718eb986195774975e1c1badb3377d21abd40b` |
| Builds | `159ebf90833e812c1bd0a8b9832a43b8c43c30cf` | `4f22e3f1601c786b9a1692237eac5c129a52567b` | [v6.27.2](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.27.2) #505402825 · `a075c39633016a6fd249d6afef4a844c9b009f50` |
| CiCd | `aaf682ed61e96cc7a376cb061ccc456eac2c326b` | `1b087956010599178b45efced796c3e5bba51bf2` | [v2026.12.26.1](https://github.com/Hexalith/Hexalith.CiCd/releases/tag/v2026.12.26.1) #498730379 · `73565bb98ea1c8aa5957fb2e6a7e1b1b4a4d2aa1` |

All four heads advanced since the diagnostic. All four stable releases stayed put. Only Builds reports immutable among these four. Recheck mutable tags at consumption. Platform and Projects remain **pre-adoption**. Neither has a committed `.github/hexalith-ci.json`, CiCd setup file, rendered directory or matching remote `delivered/Hexalith.*` branch (13 delivered refs). Preserve separate migration approvals and check again before acting. Missing configuration grants no authority.

## Reviewed Custody evidence

[Step 1 result](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-fix-platform-native-preparation-for-projects-result.md#december-31--step-1--custody-save-completion) and [independent review](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-fix-platform-native-preparation-for-projects-result.md#code-review) were preserved in local CiCd commit `c6ff77cd3619b30797c518b5b27a2326fbb9f871`, blob `8112f5554610cd186bfb84d07377a9738539f40b`, SHA-256 `a774505077fe634d9365172cde1b17ece3591db7e73e05a3d6e0b52efefdc801` before the blocker refresh. The earlier `be0f7f37` tree lacked the persistence-order assertion. F1 was patched and verified. The reviewed runs passed 7/7 budget, 6/6 fixture, 28/28 export, 43/43 lifecycle and 982/982 full, zero skips. Reversing persistence and callback gave 5/7 and 0/6, both exit 1.

Rechecked `/mnt/data/Platform-1.323-Custody-afa3e99b.zip` SHA-256 `7db600c47d59eadd129274a2f4b65d480e47c33358a85b8d2b7ae3878b18db0e` and comparison HTML `4e60deeee77f511da2f06a991f4342d612a9cd65476efd70b423d490e4d976bb`. The three 100644 entries match the tested blobs. In-memory tree reconstruction over `afa3e99b2dd04702b88c1671a1c8a7d910f94eb0` (tree `c0ea89088bf3a235a2f91703a8504eefc0406382`) yields **tree** `2ec90abd3fc114c20df10e6fc50777761513884c`, Custody tests `f4a309167d0cd7c7e67a46ba15162a5ff259736c`. Keep the archive separate. It is local and has no release credit.

Since that base, Platform added operational secrets verification and planning. Main still has the original Custody production tree `3396e51d1d56136fe2534b54390f3afb00334cf0` and tests `b878a6536dbe4ad226276fea82edb18ae25b3a0f`. The two native and declaration fixes `14e29614` and `55a8eb91` remain ancestors. All four [repair blobs](Story-1.323-diagnostic-2026-12-31.md#readback) and modes match. Do not replay. Only a later approved combined candidate can carry fresh qualification.

## Four owner comparisons

[Release repair](https://github.com/Hexalith/Hexalith.Platform/commit/047088d0f0ea6a122133a60b03922e83220f5646) recorded the December 31 recommendations. [Synchronization](https://github.com/Hexalith/Hexalith.Platform/commit/afa3e99b2dd04702b88c1671a1c8a7d910f94eb0) then advanced all 18 direct links. The [binding](https://github.com/Hexalith/Hexalith.Platform/blob/f82b0a1c53e9224183223114d0c526cfff5d5687/eng/current-tuple-source.json) stayed at blob `c8bc97df33680ab4647de2401cb6884856bcada3`, SHA-256 `cb623d2f048f247f5780bda1d2c3538cfbc2e1d3cd9c86268b8692935422d4fc`.

Compared each recorded `sourceRevision` with the corresponding 160000 entry under `references/`. Independently read `module/hexalith.module-manifest.v2.json` at **both** owner commits. SHA-256 covers canonical Git blob contents before checkout filters or JSON processing. For every row, both 100644 blobs are identical and both computed digests equal the recorded `declarationSha256`. All four revisions differ.

| Owner | Bound revision | Direct gitlink approved for Step 2 | Shared manifest blob | Bound and direct SHA-256 |
| --- | --- | --- | --- | --- |
| EventStore | `23bcf15b2730e408a3cf2667663bda2960015d31` | `7790b3606e44b853e657155bbe679669b994816d` | `7873647635a027095fd1160ef3afd1dd5ce241f4` | `cc81780f0d8343e67387ee916c824df08f9a7eb0c805cedb8accd9de6c26bb53` |
| Parties | `ede14d892381c76855c542430a1e5c346e0a73ef` | `eb242e26fec0f1c20308ccdae6d2083e65db72c0` | `f14d6c308108a7509cad1e35c88bb8255e17dea2` | `a02a5e6c2213841ef1f0a573f3b69c5077c39bc9fcdb754b262c74f4bfb9d625` |
| Tenants | `25ce2e279a43bf75eb91c96e2839f6a76c1689f1` | `04835cd3aacc9d70b25b793b7e88a8581430b07b` | `43ec153091bbc39f47d49406a51142630c09d015` | `5343ced672855f9d075eb3ec1b18e0f335329ebda5414e1993a67048255038a3` |
| Memories | `29f3715e0b50226860aee9042cc6d94f31338575` | `f816920c839893ced2eefa924e9ab67d160dd6f1` | `5655538cb1d46a312babd580571519aafa337b5b` | `309472350b25bb265584de0e12d15560da379590e24aaf60d50fec916d99a648` |

All are forward moves. EventStore, Parties, Tenants and Memories respectively advanced 7, 6, 9 and 4 commits with 17, 19, 3 and 2 changed files under `src/` and `module/`. Review actual behavior during qualification, particularly identity, Parties closure, Tenants reader/writer authority and Memories graph deletion. Matching declarations cannot prove runtime compatibility.

| Owner | Observed main | Latest stable release and tag commit |
| --- | --- | --- |
| EventStore | `8661a6bb00d325b47e5790bdee3bf254c1a3d1ea` | v8.2.2 · `8661a6bb00d325b47e5790bdee3bf254c1a3d1ea` |
| Parties | `2b28004a5748e322a01f393fb1712a03d39e4f7f` | v4.2.1 · `6ab8ae75d79afec3f6d4c4c3f2d8c84813748c79` |
| Tenants | `7a1900e06e1413fe8412330060209e69bb4cd543` | v8.3.1 · `d1bb61803ca8d22bf77085546307c7121498c6f1` |
| Memories | `5412bc797c22d4877535f1dbd1cd701e2905fb01` | v4.7.0 · `f816920c839893ced2eefa924e9ab67d160dd6f1` |

Owner heads and latest releases are context only. Only Memories’ direct link equals its latest tag. Keep the four Platform links fixed.

## Builds and consumer alignment

Ran the two read-only Platform checks independently from committed scripts `current_tuple_source.py` (`b094ff9653e60bb2aa4867ced480f84a004f996a`) and `builds_publication.py` (`7cf25fa169033c8fa63c1ff87da09dc94b731e86`) with official tag and release responses via `gh api`. Both `read_selection` and `verify_release` passed on `047088d0f0ea6a122133a60b03922e83220f5646` (tree `7b92f1f0f5827662cb0f75d2b2bdad3d050417d4`). On current main, selection refuses first at EventStore. Release verification separately rejects the v6.27.1 tag against the v6.27.2 gitlink. Step 2 cannot fix the latter.

| Builds release | Immutable tag commit matching the release marker | Role |
| --- | --- | --- |
| [v6.25.1](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.25.1) #499522029 | `29b3dcba9735912b0e321dc5b2287313eb6d490e` | Historical Platform lock, now below the range floor |
| [v6.27.1](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.27.1) #505166127 | `2d3665a65ca6647b57537dffa4351f0e4e8e659d` | CiCd `builds-version`, Platform tuple, tool manifest with roll-forward disabled, tool lock and range `[6.27.1, 7.0.0-0)` |
| [v6.27.2](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.27.2) #505402825 | `a075c39633016a6fd249d6afef4a844c9b009f50` | Current Platform link and latest stable Builds |

CiCd and Projects retain `7aba23ebf89913d35fc4d7b4c376f09729fadac9`, still untagged. It shares the 6.27.1 and 6.27.2 catalog blob `960020a7672ceb053a34822870e12ba2f045bad4` and release declarations `8ba5164ebd6b6cc54502d5fd894ca711f83265d4`. Unreleased Builds main has a different catalog `b417bb6c50f3d5db327ad20fbd356a61b3d93be8`. Require exact identity even for identical catalogs.

| Platform input | Blob | SHA-256 |
| --- | --- | --- |
| Tool lock | `bf5d4cd51658c21fc9259c5293cfb85d05d46c6c` | `6b55d261e56d2e61393f2a3a7de61d1fe92d206c92c2592daa0fc40731197c82` |
| Owner lock | `314d14a375005f7c09eb313628a14f11e9ed30cc` | `b132634a1b157329d61022c08858af15eb98daa85c35d503bdd4c6342bbef2c6` |
| Intake | `f6fd85ace7ba40b7796fdd350b9286f77a5a393d` | `092cdfe4cd64b2f2fd1a75ffa6b1b516d8432de1607d7f530b4fb4b5f07e02a0` |
| Package provenance | `d03346df9ff8cdbb71676f28281122642dd7defc` | `8c1ac8deaaef1b5ec455912b6ececdc84d382ea39583fd1d7c43a5048c16e4d2` |

Compared with `18108769`, 20 of 24 owner entries changed. All eight current snapshot digests agree with provenance, Builds release declarations, remote tags and canonical release blobs in the [December managed column](Story-1.323-diagnostic-2026-12-31.md#release-and-package-evidence). The set is EventStore 8.2.0, Parties 4.2.1, Tenants 8.3.0, Memories 4.6.0, Folders 2.7.6, Projects 2.2.0, McpCli 6.0.6 and Conversations 2.6.1. Preserve the Memories released digest `68e0bcec9ee9d57cb60745ed613297f7a2f78ff8697997c353cbfbde15860b65` separately from the source profile. Six exact intake rows cover 16 image records. EventStore uses the built gateway and McpCli has no workload. Counts are metadata only. No package signatures, restored closure, image contents or runtime compatibility requalified.

Projects advanced from `adb56b47` only in skills and their lockfile. Its 14 prior link changes stand. Platform now references Projects `adb56b4779cb56f186f2f760846b549335e6a201`, distinct from the package and consumer head. Projects still selects Platform `39bd15134c42c078ceacfea55f05c0286c969fee`, both EventStore paths `7f5f4b8bba32abc8aa92a060e3b0afdb8591edea`, Tenants `d1bb61803ca8d22bf77085546307c7121498c6f1` and Folders `8f3f14814822f838056d316df74f5e8dc7610adc`. Module CLI and fixture property remain 6.25.0. The PackageMode test still requires 8.0.0 at `2ecaf16cdea445be8310d0a1666528f8ddfd50a5`. The [push](https://github.com/Hexalith/Hexalith.Projects/actions/runs/53002510749) and [scheduled CI](https://github.com/Hexalith/Hexalith.Projects/actions/runs/53119533889) failed shared skill renderer validation, both attempt 1. Keep that policy issue separate from native readiness.

## Hosted evidence

- At `f82b0a1c`, [tuple preflight](https://github.com/Hexalith/Hexalith.Platform/actions/runs/53115507867/job/164478737169) failed resolving EventStore (log SHA-256 `d16a3d1b48bedf494dac3176593fde21999e763a1fe8eebc14e32abff36fe7ab`). [Catalog Builder](https://github.com/Hexalith/Hexalith.Platform/actions/runs/53115507788) passed. [First](https://github.com/Hexalith/Hexalith.Platform/actions/runs/53115548456) and [second](https://github.com/Hexalith/Hexalith.Platform/actions/runs/53116119056) source release checks failed verification. All attempt 1. No repaired release.
- At `047088d0`, [tuple execution](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52991789183/job/164076674777) got past resolution but failed the signed fixture component. [Attempt 1 artifact](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52991789183/artifacts/18345332910) SHA-256 `f4b4232d1e64d1f9d86cfeae0a360e1a4371e3d9fa5d89e84a2f24c329b3c44b` matched GitHub. The startup log (`3b82dc759313c83157e1e058473208c528b973e3ef89aefaf6f50a2edaebd3f4`) reports a missing `data` key. The [source workflow](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52992753349) was green with publish skipped. The harness is unchanged. Recheck during Step 4 without inferring the same failure on the next candidate or weakening the check.
