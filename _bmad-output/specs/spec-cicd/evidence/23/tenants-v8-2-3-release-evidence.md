# Tenants 8.2.3 release and consumer evidence

**Decision: 2026-12-20** — Accept the two-image release as input to [Story 1.321, Builds catalog delivery](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-deliver-the-builds-catalog-for-tenants-8-2-3-plan.md). The check covers release identity and availability. Platform qualification, Parties native CI and migration acceptance remain open.

## Release identity

- [Immutable stable v8.2.3](https://github.com/Hexalith/Hexalith.Tenants/releases/tag/v8.2.3), ID `490378321`, by `github-actions[bot]` at 20:35:12 UTC. Remote tag, release marker, manifest, NuGet repository commits and both image revisions agree on `eb748affd2a481faedfbecbdecaea7c349daa2b4`, tree `2b1f8816b79a2c4f3d6e8ffbc3f16df6a534e50f`. Git ancestry includes the stream proof `87146c86d9dd2703d0bbda51d4d65639f0498558`, API merge `6b72b0932638d1890f0a8c1747b580bf3b6ddbed` and EventStore repair `2f0c7f19fc36e7f430b41ce3dd933cede372ef3a`. Later main commits do not identify this release.
- The producer used Builds 6.22.4 at `27a6f6b1123fdc961388b149a0145ffa406a9f97` and EventStore 7.4.0 at `713f7c77071133f39b4246d3fc15b7ec63d9880f`. [Owner declaration](https://github.com/Hexalith/Hexalith.Tenants/blob/eb748affd2a481faedfbecbdecaea7c349daa2b4/module/hexalith.module-manifest.v2.json) blob `9ece84579fb6f1a79a190bc9c19a2aa7b9e775ed`, SHA-256 `16eb566f21800e1be434afaac6dd48fd70ce6052b43f8a0b276bb6ea69d66746`, classification `additive`. Earlier versions share those bytes. Check the version and commit independently.
- [Push CI](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50665662018/attempts/1) and [Release](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50674911980/attempts/1) succeeded on that commit. The main dispatch passed C#, Python and JavaScript/TypeScript CodeQL, the nightly hook, audited build, artifact authentication and publication. [Outcome](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50674911980/artifacts/17385924158) SHA-256 `3ce1e36242eb69092157739cc5c8c038dd5e128f04a1b2fcbd967844e0219839` reports `published` for that ID, SHA and version. This establishes no central Nightly or independent scan verdict.
- [Original artifact](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50674911980/artifacts/17385689121) ZIP SHA-256 `1946c71eb7f369599c4af1422aac1b981bd62c16480411b8f67559aabdd5e3b2`, manifest SHA-256 `835c0bc9f15741aae5da8d1b2f886be88ff8b97ec017a5b2e08671901ba9ae3f`. [Publication asset](https://github.com/Hexalith/Hexalith.Tenants/releases/download/v8.2.3/hexalith-package-publication.v1.json) ID `912450478`, SHA-256 `5e823c57751bfb02ea734208b946417e8be92284e00b3d464af3682c99579ef2`. Downloaded digests matched GitHub metadata. Asset, release and run identify the same artifact.

## Package and image checks

All five listed 8.2.3 packages passed `dotnet nuget verify --all` on SDK 11.0.101 and nuget.org catalog SHA-512 comparison. The signed archive hashes matched the asset. Every payload member matched the asset and original artifact by SHA-256, excluding the registry signature. Use the signed archive hashes for intake. Verification summary SHA-256 `4cd7d8025b1401caec6efb06d918e08a9b84f2276e55079667af5f104e206d6f`.

| NuGet package | Signed archive SHA-256 |
| --- | --- |
| Hexalith.Tenants.Aspire | `dc9ac68bf8e49cbde4e2e7d46dc2d93e6645395753fc358fa6333acc16554c8b` |
| Hexalith.Tenants.Client | `584714eeccf3e1a6f5849a6655761f6c899e88787c0a37ef9d286a92e05853a4` |
| Hexalith.Tenants.Contracts | `111201aa2ed5bc6bbcc46d4a720d2f5754daf6cb93bd91270174a1e607196d53` |
| Hexalith.Tenants.Server | `575cc3a698d821d1edfb385f2ebcd734efafdbe2b646e92c6ad984b3c99689af` |
| Hexalith.Tenants.Testing | `74d53ffafcd06a41e1ae0c37e8b8b5e239363c58477f8d0bb41e5bbf1333a915` |

Docker Buildx returned byte-identical registry indexes by tag and Linux manifests by digest against the two original OCI archives. Both configurations identify the release repository, revision and version. Archive descriptor sizes and SHA-256 values matched through configuration and layers. OCI summary SHA-256 `cde7c3581806724a1e26a32cb1b47c8369f6f4b94a62602ecc9c9497f581a2a5`.

| Registry tag | Index for intake | linux/amd64 child |
| --- | --- | --- |
| `registry.hexalith.com/tenants:8.2.3` | `sha256:83de97f1d0d183e0e3e40c778a3f8ce2659a0f84618ecb8e4086852206a69c41` | `sha256:37744fbc0db60ae31854b0c02407ff4e998fd58b6d05f5f99bd5cd0cc14a3a47` |
| `registry.hexalith.com/tenants-api:8.2.3` | `sha256:31b24816a5410246417dddd1e445b5aca1acd0c1afc854954e9954e0326be8c2` | `sha256:e8c20bddbaca1e0e0a6629b6b1d7fc71ee26af575e299f937199f9f11113beef` |

Require both roots from this release. Reject swapped, missing, repeated or child digests. OCI labels grant no signed runtime admission. The 8.2.0 API recovery workflow is enabled separately in CiCd. It supplies no 8.2.3 evidence. Neither 8.2.1 nor 8.2.2 shipped the pair.

## Consumer verification

Two independent checks ran under `run-with-temp` against the revisions below. Neither changed a checkout.

- The [Builds declaration resolver](https://github.com/Hexalith/Hexalith.Builds/blob/77f4b55bf596b7bd2a06cc70bcebb0a0d95b05ba/Tools/ci/release_declarations.py) at blob `f075d39dbe30237ccb22b4a8f7814ea838062d72` matched the Server nuspec, remote tag and declaration for `tenants/8.2.3`. Encoded record SHA-256 `883aa32116b03023eff3af2b9aefc276962a85b8a2b395ffea45a731aa3ba042`.
- The [Platform intake reader](https://github.com/Hexalith/Hexalith.Platform/blob/f9dff41d31239b86a0ae3aeaaafcc75cb5513242/eng/module_intake.py) at blob `da915f858003d1335723d27c1ab23c546ef68478` appended Tenants to a disposable copy and passed `--check --against` the inspected main revision. All five archive hashes, both root digests and the additive classification matched. Temporary manifest SHA-256 `734c515d359a0c0d31e7bbc5aff7c2325214b52a83a3d96a788fa53fdb896935`. The attestation field was null. The check supplies no runtime, lock or hosted qualification.

## Builds and Parties baseline

- [Builds main](https://github.com/Hexalith/Hexalith.Builds/commit/77f4b55bf596b7bd2a06cc70bcebb0a0d95b05ba) `77f4b55bf596b7bd2a06cc70bcebb0a0d95b05ba`, tree `993a272d6377d8a4b8276662f781209352ed159d`, catalog `7f1a32d4064567a50b9a426af54c26d04ea3508b`, declarations `511f98afe2aae0658c85aef9fb3e5ee1a91e9dfd`, audit `5b99fc581dde7937ecf97fc6fa38f4fd7e85b5b6`. The 338-entry audit selects 8.2.1 for all five Tenants packages. No 8.2.3 declaration or matching automation branch was present at inspection.
- [Builds v6.23.0](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.23.0) `2856ebb36645506e580277fee2cbc6fef3a8c3a4`, catalog `3df120cf8710b39d0c0c312cd5f7e02bc0e90d83`, still selects Tenants 8.2.1. Its EventStore 7.5.0 differs from main's [7.5.1](https://github.com/Hexalith/Hexalith.EventStore/releases/tag/v7.5.1) at `964bf9c0576b0918533f045e5fd0177106a284df`. Both catalogs select Folders 2.7.2.
- [Delivery](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/50676572673/attempts/1) and its [verified report](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/50676572673/artifacts/17388020784) SHA-256 `c20865520b479097abf40a25567e47c6c6a46bae0e0e7a661cf2981c295fd643` accepted CiCd `34a3f69150cd14614d5443696dd2298037961c32` and pushed Parties `7b1abf7deac86200a22cb27f1f88dce0728991be`, tree `27a992220883e851a3c9a253bb4190dc2b744ee4`. The delivered ref matched the accepted revision. Live workflows, config and Dependabot matched the rendered blobs and modes. The Builds gitlink matched the peeled v6.23.0 tag.
- [Parties Stage 2](https://github.com/Hexalith/Hexalith.Parties/actions/runs/50679409873/job/156381328978) refused SDK 7.5.0 in the private Admin UI. Job log SHA-256 `112ab7f534572448d876cf8c0c279028ab1d03caf95484f4271e494f99eb7115`. The accepted SDK list ends at 7.4.0. The product CLI manifest `547b2f28e88924de561fdc352daa802bcbd34c7d` still selects 6.22.3. Current Platform and EventStore gitlinks are `fa4daf9260dec90721a64889d56fa4e27bee9a60` and `dd6675c3b4fb612bd29273fde91205a95ca1d435`. Reassess both against the eventual delivery.

## Platform baseline

[Platform main](https://github.com/Hexalith/Hexalith.Platform/commit/f9dff41d31239b86a0ae3aeaaafcc75cb5513242) `f9dff41d31239b86a0ae3aeaaafcc75cb5513242`, tree `fd15bad40c51d801a3accdb70eecbc4c3f9e962b`. [Owner restoration](https://github.com/Hexalith/Hexalith.Platform/commit/908cfbc7aa90dbbe3674dad8d1bc9daf29dd3ae6) repaired the previous mismatch. [Pin rollback](https://github.com/Hexalith/Hexalith.Platform/commit/4a9f54ef194920a0c57c99f1ef05f56dd54c2b6e) and [lock refresh](https://github.com/Hexalith/Hexalith.Platform/commit/b146c01df52685fff0dd291982a5de13f37b4c23) restored Builds 6.22.2 at `13b0e048675ee8e3aa2a97eaa9e322d87bad680c`. Tuple, CLI, range floor and signed tool lock select that version. Owner lock `fc724b368c28f08ef296715f2005a0a90841fc46` selects Tenants 8.1.3, EventStore 7.4.0 and Folders 2.7.1. No Platform adoption config, CiCd setup or delivered ref was present.

All four gitlinks and their committed declaration hashes match binding blob `824dda1af2a5e0475021f43d5aac3d6876f0ac80`. Its package provenance digest `fad15bc014e9afe856d32247c83f21cdb9e84eded24d811af4d713c1bfc33bb1` matches blob `4ffb8f120f02591df71c94b6c89cbcb32401562e`. All eight snapshots match the recorded release declarations. Input comparison SHA-256 `47bccdef743d7c5373199815397278fa48a7efde9615ab84893c112b706b646f`.

| Owner | Bound source gitlink | Released package source at baseline |
| --- | --- | --- |
| EventStore | `713f7c77071133f39b4246d3fc15b7ec63d9880f` | 7.4.0 · `713f7c77071133f39b4246d3fc15b7ec63d9880f` |
| Parties | `2e5be0f517f55fbd1ae707403be36e9f12a38639` | 4.0.3 · `11f8a6cba608ef79a5c8fe96c789c3fe6ab66b05` |
| Tenants | `d4d727f049c5fb007fa16636327dbf17a622091d` | 8.1.3 · `793d805d7220fc0e40f8d4bedcd371bd480e9927` |
| Memories | `5d20a3da95d2789840f4f4578e702fcc5816c492` | 4.2.0 · `0abff155ee1ec24ed24d49afc2cda6866c1be071` |

The [Works fixture correction](https://github.com/Hexalith/Hexalith.Platform/commit/d7e06a172732a86dd041eed880641795c1aebcde) included all seven files. [Tuple](https://github.com/Hexalith/Hexalith.Platform/actions/runs/50674921704/attempts/1) and [Catalog Builder](https://github.com/Hexalith/Hexalith.Platform/actions/runs/50674921571/attempts/1) passed for that revision. [Source release v2.27.0](https://github.com/Hexalith/Hexalith.Platform/releases/tag/v2.27.0) and the [verified publication receipt](https://github.com/Hexalith/Hexalith.Platform/actions/runs/50681908993/artifacts/17388910995) SHA-256 `f709adcfb85cfd89fe3d4e00df813f646504665bb487def9b78709e8475a87a6` agree on `d7e06a172732a86dd041eed880641795c1aebcde`. This qualifies the older source only.

[Complete package checks](https://github.com/Hexalith/Hexalith.Platform/blob/f9dff41d31239b86a0ae3aeaaafcc75cb5513242/tests/Hexalith.Platform.Composition.Tests/PlatformCompleteEnvironmentTests.cs#L218-L260) also require Folders server and workers. Intake blob `7bec586a2a6ad4857801b6428c480c73ebe2b33a` ends at Folders 2.7.1 and Tenants 8.1.3. If the selected catalog retains [Folders 2.7.2](https://github.com/Hexalith/Hexalith.Folders/releases/tag/v2.7.2) at `9af9fdb5999276a64cd50cfcb505135e27beefdb`, verify the full release before intake. Buildx observed server index `sha256:753b7ab442b60fc0298be46db30201887adf89fd3066cc970d77e2716a484547` and workers index `sha256:dd05946d30e22b8d5da6e33e17f12b54043d4fba689d9456e2d5d01a667debaf`. These observations alone do not qualify Folders.
