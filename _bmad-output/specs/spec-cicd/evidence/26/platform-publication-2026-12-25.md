# Platform source publication evidence · 2026-12-25

[Story 1.319](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-qualify-platform-source-with-the-released-tenants-packages.md) can resume. The repair passed local qualification and reached a preparation branch. **The published Platform tag still points to its parent.** Checks below used the remote refs, Git objects, qualification archives and Actions artifacts. The product suites were not rerun during review.

## Qualified preparation branch

| Evidence | Verified scope |
| --- | --- |
| [Original local result](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-qualify-the-platform-cancellation-repair-locally-result.md#local-qualification-on-25-december-2026) | `b93050e47d9e7609df6ceadc84a71abcf3685510` on `673c7d4d2ec6a5a3de28a47273b5c0a42676b716` passed locally. Main then changed. Keep this bundle as history. |
| [Preparation receipt](https://github.com/Hexalith/Hexalith.CiCd/blob/b22b0c7f72ecd96bca6ab8d5ec0c78e029994af6/_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-qualify-the-platform-cancellation-repair-locally-result.md#preparation-branch-verified-on-25-december-2026) | Separate CiCd branch `docs/platform-cancellation-1-322`, blob `2941d1ee7bff7c481f6d6bb33170c6995af30fb7`, SHA-256 `faa74641370f8dee56a0af2e473e214132b755295c97f5d3b80040c3c0edcb43`. The maintainer requested the preparation push. No PR or merge was observed. |
| [Platform branch](https://github.com/Hexalith/Hexalith.Platform/commit/fddcc60e15cbbf125b4b9ee720c74bfbf54a995b) | `fix/platform-cancellation-1-322` at `fddcc60e15cbbf125b4b9ee720c74bfbf54a995b`, tree `60956b783db430fc38b67c61a90ca4ef8791194f`. Sole parent and live main `e942adf4814da7413e7f3168e1dd30b7247d5f66`, tree `bf40898c64c9c6e600593ead2e5c4eb3efeea10f`. The three test blob pairs and modes match the [recovery table](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-qualify-the-platform-cancellation-repair-locally-result.md#recovery-and-source-identity). All 18 gitlinks stayed fixed. |
| Repeated qualification on the branch | 89 required checks accepted. Authority 111/111 with five focused repetitions and five blocked-read probes, Runtime 894/894, Works 268/268, host 12/12 with eight Works files among 13. All 39 groups passed at 481 current, 29 base and 27 extensions with zero skips. The deliberate group 29 ancestor control failed as expected. Protection passed 679 with eight unverified skips. The overwritten shared-cancellation control remains unverified. |

At qualification, CiCd main was `3d6b528d1afddb7112ab78c238daa1d4eddbbd93`. The accepted Parties delivery was `9c83133d8d4f6bec1876c7965251518ff514e713` and Parties main was `793b1b31a59795f291bde4446818c76927c112e2`. Both consumers selected Builds v6.23.4. The later v6.24.0 delivery requires a fresh compatibility check.

The bundle prerequisite, branch commit, tree, delta and archive checksums matched. All 65 files listed in the archive manifest verified. Selector counts, child exits, XML identities and before/after assemblies agreed. The following SHA-256 values identify the files under `/mnt/data/Platform-1.322-push-e942adf4` and the recorded verdict.

| Item | SHA-256 |
| --- | --- |
| Platform Git bundle | `eaa47e2400c547a3d678e2d6d339f419e7054a84e7e2d54569a8851f132476ec` |
| Qualification ZIP | `580ffee9d674a941bfa413d589ce58cd142d738f83f21561686b9e1d9a6ff19f` |
| Final gate | `8ad07e8682b30fb9a9a7262768153cc7306ed670e6a308c0fa659724c3a93410` |
| Push receipt | `4173452add70c0339f08c1b41fb9096481561ce33ee280adf390f34a1b0d1332` |

## Publication boundary

[Platform v2.31.0](https://github.com/Hexalith/Hexalith.Platform/releases/tag/v2.31.0) resolves to `e942adf4`. Its [tuple](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51794610011/attempts/1) and [Catalog Builder](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51794609992/attempts/1) push runs match the [publication receipt](https://github.com/Hexalith/Hexalith.Platform/actions/runs/51803220024/artifacts/17855123039) from attempt 1, ZIP SHA-256 `d50f42c844b6de220c9d8bb6178c49a07b9695d4038e6e862d2cf830ad5b4269`. It covers none of the three changes.

The only commit in `v2.31.0..fddcc60e` is a `test` commit. With the candidate lockfile (blob `ca078fc782ffe33a13089189b3176ee9ea7069aa`) and [release configuration](https://github.com/Hexalith/Hexalith.Platform/blob/fddcc60e15cbbf125b4b9ee720c74bfbf54a995b/release.config.mjs), the isolated commit analyzer 13.0.1 returned **no release** for this range. This was an eligibility check only. The [source publisher](https://github.com/Hexalith/Hexalith.Platform/blob/fddcc60e15cbbf125b4b9ee720c74bfbf54a995b/eng/source-release/run.mjs) can succeed with `no-release`. Require a genuinely releasable range containing the repair and a `published` receipt for its actual main SHA.

## Platform and Parties inputs

| Consumer | Builds selection | Catalog blob |
| --- | --- | --- |
| Pre-adoption Platform main and branch | [v6.23.4](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.23.4) at `82ffd84987ea2acc46319bb44edcc413bae9404c` | `91cf8cddc2347f4542f553136902e9f156b3cc9f` |
| Managed Parties | [v6.24.0](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.24.0) at `6c46e86d4660713d3091757a8eeaebfdf6d234c4` | `b7efbb3a6f2793f49eab94938492ec952d97c485` |

Both immutable bot releases share declaration blob `64f4c034ef6bfd7d6c1676c38b972646db66789c`. The eight families in the [Platform owner lock](https://github.com/Hexalith/Hexalith.Platform/blob/fddcc60e15cbbf125b4b9ee720c74bfbf54a995b/eng/owner-packages.lock.json) match both catalog defaults for Tenants 8.2.6, EventStore 7.6.0, McpCli 6.0.4, Folders 2.7.4, Conversations 2.6.0, Memories 4.3.0, Parties 4.0.3 and Projects 2.2.0. Commons changed from 3.0.9 to 3.0.10 along with other dependency changes. Matching defaults alone cannot certify compatibility. The [8.2.4 delivery](../23/tenants-v8-2-4-release-evidence.md) remains historical.

The Platform tool lock, 24-package owner lock, intake and source binding SHA-256 values match the [original inputs](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-qualify-the-platform-cancellation-repair-locally-result.md#delivery-host-and-works) on the pushed tree. The [8.2.6 producer](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/51698825846/attempts/1) is `f7c7b7e6d1bee245c89ba09f8a8ef492aceea8d6`. Both consumers currently pin that Tenants source. The [intake](https://github.com/Hexalith/Hexalith.Platform/blob/fddcc60e15cbbf125b4b9ee720c74bfbf54a995b/eng/module-intake.json) records all five archive hashes and no attestation. The verified image indexes are `sha256:892231f05c24da6faeee8e69d5e12fb4165dd0a8c76cc7d2c35f41c64463e7f3` for `tenants` and `sha256:27948c52c23679b36494e646ab27d3644def64bb9b6bb4a9a2038f7f74afdce2` for `tenants-api`.

## Managed delivery and native CI

[Builds CI](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51813018308/attempts/1) and [release](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51815724650/attempts/1) passed on the v6.24.0 commit. The [original release artifact](https://github.com/Hexalith/Hexalith.Builds/actions/runs/51815724650/artifacts/17859089495) matches the release marker, SHA-256 `b28851f685e0e2477c8e1586473a25776c86760b6b32eb6c228ee25933bf3eed`.

[Delivery attempt 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/51821241112/attempts/1) validated and pushed all 13 registered modules. The [report](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/51821241112/artifacts/17862598367) ZIP SHA-256 is `80fab1952fcb01e22415a6a920511271888866d349c6a18d2c56af7f4cd334cb`. The candidate and `delivered/Hexalith.Parties` matched CiCd `70f79dd2e33f88eff201333cef294a8257030549`. Platform had no setup, committed adoption config or delivered ref.

[Parties main](https://github.com/Hexalith/Hexalith.Parties/commit/762ffa146233808d31ed28974352112b6dc4c675) at `762ffa146233808d31ed28974352112b6dc4c675`, tree `ae55158e207585bb2dc735ba5715fdda3e533ffb`, matched all four rendered blobs and modes in tree `bfb2a1af50605e2029c03960cfa437d2736796c9` plus the v6.24.0 gitlink. The [Module CLI manifest](https://github.com/Hexalith/Hexalith.Parties/blob/762ffa146233808d31ed28974352112b6dc4c675/.config/dotnet-tools.json) still names 6.23.4. The [gitlink sign-off](https://github.com/Hexalith/Hexalith.Parties/blob/762ffa146233808d31ed28974352112b6dc4c675/.gitlink-signoff.tsv) covers Platform v2.31.0 and EventStore v7.3.0.

On its parent `793b1b31a59795f291bde4446818c76927c112e2`, [Stage 4](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51805592357/job/160158523832) failed. [Artifact 17858930437](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51805592357/artifacts/17858930437), ZIP SHA-256 `2673205bf65fb6fcc235b2c9e5a4ee09ba106aa1708203fadd1f6fb9ec2b12e2`, records passing `platform-package` and `lifecycle-package` runs with complete cleanup. The attached profile failed at startup with HXT008 and exit 6. Its cleanup disposition was `not-requested`. Treat this separately from the earlier HXR021 timeout.

[Post-delivery CI attempt 1](https://github.com/Hexalith/Hexalith.Parties/actions/runs/51823806193/job/160216646412) on `762ffa14` stopped at Stage 2 with HXW009, exit 2. The executing Builds Tooling version or source differed from the owned producer. Job log SHA-256 `1a0a2090b228a0d678f042139b5c67d440c335a85961c20319a8062a8d31c286`. The 6.23.4 manifest (blob `d64b2717dda8d20d694e9f1ab558297784390d08`) is the first input to check against the actual executable and delivered v6.24.0 producer. No native profile ran on this SHA. This product failure leaves the delivery verdict intact.
