---
title: 'Qualify Platform source with the released Tenants packages'
type: chore
ticket: 319
created: '2026-12-20'
status: in-progress
baseline_revision: '64c4bc0573fca4495efe30f2bb7f2ff1cdff6621'
route: oneshot
route_source: auto
risk: high
review: quick
review_source: pinned
lenses_ran: [quick, quick]
review_loop_iteration: 1
context:
  - _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-resolve-parties-release-codeql-alerts-plan.md
  - _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-migrate-platform-plan.md
  - docs/pre-adoption-publication.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** R6, R16

**Problem:** Parties needs a published Platform revision whose owner binaries match the released Tenants 8.2.1 packages. A stale catalog or lock can select incompatible assemblies.

**Approach:** Require the [released catalog and accepted Parties delivery](story-deliver-the-builds-catalog-for-tenants.md). If fresh Platform main has a different Builds gitlink, wait for the maintainer to confirm an authorized delivery path and verify the update before preparing product changes. Preserve owned bytes, modes and gitlinks under the [Platform approval](story-migrate-platform-plan.md#intent). Bind the CLI, tuple, range and signed tool lock to that exact release. Regenerate the owner lock from committed pins in the next commit. Reject any identity mismatch. Give [Parties](story-restore-parties-native-ci-with-the-qualified-platform-source.md) only a hosted, qualified main publication for the locked revision.

</frozen-after-approval>

## Implementation Notes

Platform already supplies the [pin and lock generators](https://github.com/Hexalith/Hexalith.Platform/blob/7eecfcc17c8eb47229fc526a7b4f452e0a082111/eng/tuple-source-preparation.md#adopting-a-builds-release) and publication gates. The expected product changes are version fields and generated locks.

### December 20 prerequisite check

**Handoff withheld.** Fresh main fetches and read-only GitHub checks found two blockers. [Story 1.318](story-deliver-the-builds-catalog-for-tenants.md) has yet to supply the released catalog for [Tenants 8.2.1](https://github.com/Hexalith/Hexalith.Tenants/releases/tag/v8.2.1). Platform also needs maintainer-confirmed delivery of its owned Builds pin before preparation.

- [Builds v6.22.3](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.22.3) is the latest immutable bot release. Its tag and release marker match Builds main `651ce6b45ea853d3d03bb09c785396b861e60b2d`. Catalog blob `5a4ab3f355095365200c434fb3d54d29cc31c4c9` defaults all five Tenants packages to 8.2.0. Parties main `ab401ee0aef2f4c740007a2cf8775c0f0f978abc` matches the callers, config and pin from CiCd accepted delivery `64c4bc0573fca4495efe30f2bb7f2ff1cdff6621`.
- Open [Builds PR #301](https://github.com/Hexalith/Hexalith.Builds/pull/301) at `d762d9e7e8927c12e1aff3125a945bde275fb997` selects 8.2.1 in catalog blob `31767ad588239bcd7588aa992f00bb72a61f0062`. [Dispatched CI passed](https://github.com/Hexalith/Hexalith.Builds/actions/runs/50616213306/attempts/1). Release and delivery remain outstanding.
- [Platform main](https://github.com/Hexalith/Hexalith.Platform/commit/7eecfcc17c8eb47229fc526a7b4f452e0a082111) has tree `9d2f6868da3deda5d59fdfdb2a243132a4809d81`. No committed adoption config, CiCd setup or delivered ref was present. Tuple, CLI, range floor and tool lock select Builds 6.22.2 at `13b0e048675ee8e3aa2a97eaa9e322d87bad680c`. Catalog `7032df11a916f4d6a87748727a92ce3214265d85` and owner lock `fc724b368c28f08ef296715f2005a0a90841fc46` agree on Tenants 8.1.3 for Client, Contracts and Server. The recorded Parties gitlink is `2e5be0f517f55fbd1ae707403be36e9f12a38639`.

Read-only Git, GitHub API and XML/JSON comparison output SHA-256 `3fd4e2df8fad263b9d6361ceb32b7bacfb59da89178de0f02300198fd2e486a3`. Recheck fresh inputs after delivery. No candidate, package verification, lock regeneration, product tests, push or hosted qualification was attempted.

### December 20 merge and qualification

[PR #301 merged](https://github.com/Hexalith/Hexalith.Builds/commit/a45be67246473b16d05c42dc616a1a23b6c3e10b) with the candidate catalog above. MSBuild 11.0.100 evaluated all five Tenants versions as 8.2.1. The sole catalog change from v6.22.3 was the Tenants default. Release declarations blob `8493020d3fdca3fef3b5dfcd8aa19a308649ec54` binds the peeled Tenants tag `64ce0b4e19e4f89099aad36d5600b0d7fe25bdc9` and manifest blob `9ece84579fb6f1a79a190bc9c19a2aa7b9e775ed` by SHA-256 `16eb566f21800e1be434afaac6dd48fd70ce6052b43f8a0b276bb6ea69d66746`.

Independent package check under `run-with-temp` used the Platform main tool-lock helpers, SDK 11.0.100 and [Tenants publication asset](https://github.com/Hexalith/Hexalith.Tenants/releases/download/v8.2.1/hexalith-package-publication.v1.json) 907696511, SHA-256 `37a1c3abe293917a860b5f2e480d55b6c212c9bad98ee5d7487aed3044e6a810`. All five archives passed `dotnet nuget verify --all`, nuget.org SHA-512 comparison and published file SHA-256 checks. Result SHA-256 `d2167548f765767a419bee3c32e34b321f51da13ca8e10e04f8ead47f715cfa1`. Platform lock and runtime checks remain outstanding.

The [sample guard](https://github.com/Hexalith/Hexalith.Builds/actions/runs/50636792406/job/156247721935) rejected the default merge subject under commitlint. With maintainer approval, pushed [one empty Builds commit](https://github.com/Hexalith/Hexalith.Builds/commit/27a6f6b1123fdc961388b149a0145ffa406a9f97) after verifying identical tree `044ea0ad7a65c57e99a31ce99e988c9dbfda15ab`. Pinned commitlint 21.3.0 passed with zero warnings or errors, log SHA-256 `4d705f967ac6ef0c2ea3e5c26007d2785c0d3d2d86383d27681089c5a6911eb6`. The maintainer authorized one central Nightly after [main CI](https://github.com/Hexalith/Hexalith.Builds/actions/runs/50637121089/attempts/1) succeeds and both Nightly and Delivery queues are idle.

All required Builds main CI jobs passed. With Nightly, Delivery and Builds release queues idle and both heads unchanged, dispatched [central Nightly attempt 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/50639062611/attempts/1) on CiCd main with `qualify-bump=false`. This run owns the Builds release request for [story 1.318](story-deliver-the-builds-catalog-for-tenants-plan.md).

### Released catalog and CLI

The [dispatch receipt](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/50639062611/artifacts/17371222636), verified SHA-256 `880d5f777a0b41b08a7583e39044e7583083955e399e6b5d98f3582d452d0a56`, selected [Builds release attempt 1](https://github.com/Hexalith/Hexalith.Builds/actions/runs/50639300591/attempts/1). Both CodeQL jobs and publication passed. The immutable [v6.22.4 release](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.22.4) by `github-actions[bot]` has ID 490117850. The peeled tag, release marker and CLI version `6.22.4+27a6f6b1123fdc961388b149a0145ffa406a9f97` agree with the green commit on Builds main and catalog blob `31767ad588239bcd7588aa992f00bb72a61f0062`.

The [publication record](https://github.com/Hexalith/Hexalith.Builds/releases/download/v6.22.4/hexalith-package-publication.v1.json) 911179974 matched SHA-256 `36ef2dce41161cee10238720633218e31a3c3e586ef200f1f89d5ab5179c2add` and [release artifact](https://github.com/Hexalith/Hexalith.Builds/actions/runs/50639300591/artifacts/17371039657) identity. After NuGet indexing, both CLI archives passed signature, registry SHA-512, archive and member SHA-256 comparisons under `run-with-temp`. Module CLI archive SHA-256 `b41358a76098dac9100f9db9a9910addff38896c92d1407eb1220cf7d7fe8e26`. Verification summary SHA-256 `cb146f30b9c85e1e9d73798558dbffdde9c08eb3acfce5ae1223a31ef649e230`. Platform must still qualify these inputs against its committed pins.

### Accepted delivery and remaining decision

[CiCd Delivery](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/50642012385/attempts/1) passed. The [delivery artifact](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/50642012385/artifacts/17372882859), verified SHA-256 `cf8e4b0778be03c74778ec2906e2c3c8e31a9e072490d6b71c6f4597a6611e36`, recorded accepted CiCd revision `a9891eed066c438f19092e9ca9178071fc0f1247` and pushed Parties revision `d0d80b87bafb654d7bed91d93ceef2cfbbf212a8`. The delivered ref and Parties main matched. All rendered workflows, configuration and Dependabot blobs and modes matched exactly. The mode 160000 Builds gitlink resolved to the v6.22.4 commit above. [Parties product CI](https://github.com/Hexalith/Hexalith.Parties/actions/runs/50644224324) is a separate result.

**Platform preparation remains on hold.** After delivery, fresh Platform main remained at `7eecfcc17c8eb47229fc526a7b4f452e0a082111` with Builds v6.22.2 and no adoption config or delivered ref. Await maintainer confirmation and an authorized update of the owned pin. Fetch again and recheck adoption before preparing the product pins and owner lock. No Platform changes or source handoff to Parties.

### One-time Platform authorization and candidate

On December 20 the maintainer explicitly authorized a single pre-adoption exception for the Builds 6.22.4 gitlink, matching product pins and generated Tenants 8.2.1 lock in an isolated Platform clone. A Platform PR is authorized only after all checks pass. Preserve every other owned file. No standing exception, adoption or merge is authorized.

The [catalog handoff](story-deliver-the-builds-catalog-for-tenants-plan.md#delivery-and-platform-handoff) confirmed the same release and delivery. A standalone clone started at fresh Platform main `7eecfcc17c8eb47229fc526a7b4f452e0a082111` under the module profile. Branch `build/platform-tenants-8-2-1` has the following commits.

- Pins `d0f9d6f52fd29a1630211dcfeb47c7dd95f27b0a`, tree `c30fdfefc21a6a95a4fd9aef5b3d7b63a5c8e6d3`. Updated the Builds gitlink, CLI manifest, tuple and range to 6.22.4 and generated the verified tool lock. Tool generator result SHA-256 `f6a2f9b67c3b6c57e8e07edff5737cd7312126a4e00745c56f6f8db9a6cf6e1d`.
- Owner lock `68eadaf7910341a06707a75972812c92b8d6c1f6`, tree `9ec8b87056dfcc2747e052a815dff52aaeef2d5b`. Generated from the pin commit including unchanged Parties source `2e5be0f517f55fbd1ae707403be36e9f12a38639`. Only Tenants Client, Contracts and Server changed in the 24-package lock. Published package provenance and current binding were regenerated. The separate Tenants source gitlink remains unchanged.

- Product repair `923a76d0e242bfcc83521ba67d0afc079a70b618`, tree `6397cbdf82f586bb3c6b48c7d08c23e21dc8232e`. The maintainer separately authorized fixing the pre-existing failure and rerunning qualification. [EventStore 7.4.0](https://github.com/Hexalith/Hexalith.EventStore/tree/713f7c77071133f39b4246d3fc15b7ec63d9880f/src/Hexalith.EventStore.Client/Gateway) requires a signed purpose. `OwnedWorkloadProof.cs` now selects the SDK value for each stream read, owner query and workload command. The verifier, expiry, key handling, test selection and assertions are unchanged.

All 13 affected Secrets Runtime cases failed on both the lock commit and the original main base. On the same base with only the signer change, 13 passed with zero skips. Respective log SHA-256 values were `d39850b3aad5bd131e02dcf86cc6d07ec1fdd3b313783df8eac9f5306f3fc7b8`, `3e0c4ecb4297a4ff93d02963ac8d8fad82805f2810bd3dbda866c3b19a98718d` and `d151b1b037fbb7f86a66f6bf0e9079d6400b7f2bb6b4e9ba22361a642a66b2ac`.

The [final Nightly report](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/50639062611/artifacts/17374091567), verified SHA-256 `3001efd0739cd01a62a5394418a4191eaa964ddf5e48009d9ed2da88cf7f61fd`, confirms Builds passed and the bump found no change. The overall run failed in Folders, FrontComposer, Memories, Parties and Works. The separately accepted delivery above remains the catalog handoff.

### Exact Platform candidate

The comparison against main preserved every mode and 34,843 entries. All 18 direct checkouts matched the committed gitlinks, with only Builds changed. The [candidate reference tree](https://github.com/Hexalith/Hexalith.Platform/tree/923a76d0e242bfcc83521ba67d0afc079a70b618/references) has recursive Git listing SHA-256 `cfaac019642b9451346c40641b5f3c5437f47f3ea0e3ff7f50ec5627dea22f5b`. Tree comparison runner SHA-256 `56179feea5e1129712c349da062fb2d56223acf252bfddcddfffb7efe42b2437`, result `d8f090e74240c21fbfa3cdcf9ad27613cd745e901123fa1cc6a147e8f06404bc`.

| Platform input | Candidate blob |
| --- | --- |
| CLI manifest | `fa697ed1d0e36091c1329605e4eba25454520641` |
| Builds tuple | `45e4f79fcb8ee3d30f346d896630a721ecc0e623` |
| Platform range | `f7b32f868c56ebdb417d81a9938a5e527e657a5e` |
| Tool lock | `ab6e79ab0fae4b43aca01cbae2491bd33068477c` |
| Owner lock | `980db5fdbd6cde2f40185fd30085697b51a175fb` |
| Declaration provenance | `7341a7cf4719d5b52b6954a2f9d547575e140dac` |
| Current tuple source | `d23767d9e6557c26c3ed5c1408579423092b4a78` |
| Workload proof | `430a565df5ebc9b049cd5aad4a8a1ac8e3fcf468` |

Local qualification uses a standalone clone under `run-with-temp`, .NET SDK 11.0.100 and Release package mode with the recorded tool. The released guard installed and audited its own tools from Builds `Github/guard/package-lock.json` blob `26dd11b8b9627210faba13b9d14fb1a35ca0674a`. The table records the SHA-256 of each successful result.

| Candidate check | SHA-256 |
| --- | --- |
| Builds publication at HEAD | `92e846edc6cadb2ff6febaf30151d0ea26d623434d578bdb325140a027281ff0` |
| Prepare recorded artifacts | `bf996161536d599c75a5264ac9616819e8f4626df1c666e3f9d82fe02b327c6b` |
| Verify checkout and package release identities | `650a5bbee306604dbf2583ace0990682f97f429b4e7daad4c9e6dd25f3040157` |
| Verify Platform pins | `b998d16b9d5dc095ddff622405b935827576bd2fbab510f840fb7b79453ead57` |
| Owner lock check | `e622205c60e6e78362ff7fe41dd2f7cc809cb8d13d4cc2a47226f680f429a8d5` |
| Recomputed binding identical to committed file | `dc6ed6825574d6c7f60251c7f759fd063ac90ed4acfb3c529549020b432ac499` |
| Released audit, action lint and push range commitlint | `5ef6f29640f23301b9a025e580997fefa6790cbb20ac8b968af3c97c6bc59a37` |
| Platform commitlint on three complete messages and PR title | `f4c867340284106edb6676977602bcbc3058a74d90605bb22652f3d1c82e0bfa` |
| Release solution build with project references disabled, 12 warnings and zero errors | `dd2db3d6de1fdca9da1569693d1924d0de112d644432e0280f711d4cefe1b564` |
| Current tuple audit, 33 project graphs verified | `51042325ff53c3c7298a506900768b11b3e0c00fac7d0d83a98913f2fa622b86` |
| `tests/catalog-builder/verify_sdk_gates.py` passed 355 evaluations | `d54f5d9f379b4d1dc90039615b56752393579eaa1ddf34bf4bdbadbb90ddf064` |
| Catalog Builder Release package build with warnings as errors | `024c4fa9922a958218df122a40e783856ae1cf0e7b0e60c285e134619a6de72d` |
| `tests/catalog-builder/verify_catalog_builder.py --builds-root references/Hexalith.Builds` passed | `d049d617f37f56ed4c4aba38809a33922e7d7991c62cfc6d249dd819e32108da` |
| `tests/catalog-builder/verify_owner_package_lock_reader.py --builds-root references/Hexalith.Builds` passed 22 cases | `76f4af8a086ae7de4acc11823b193dc14414ff0a5513ea20a216134af3d2e6cb` |
| Independent comparison of the reader receipt with 18 Release DLL copies and archive members | `8d957beedc2d561d0dab5b6fd04b51e9cb3e5bf2a69dd372d18f7d6b736d52d1` |
| `npm run test:source-release` passed 99 tests | `b6adfc287d2f324c1621bb7aa27a3b0af6c7da355434d181f8ed443ba43683f5` |
| `npm audit signatures` verified 315 registry signatures and 56 attestations | `be61ed78b50a4d669ac8d0898383d10a281b52500332831be242a7c1e90f1a18` |

The full reader verified 13 loaded owner assemblies against signed archive members and owner lock SHA-256 `9bbecb9219f4ebc4d8733c22a8f469f1fd03e00c77d24223cdd49bda14a03bd6`. Tenants Contracts matched `4020bf56eaac43c56f7e7800e6971e22e3adab660c846bfdc15687e6dd2d50ee` and Server matched `b19e4d762577425502e4250fb687b533f78fd2c132e04593d5ffec86d8550f51` in the reader and nine Release copies each. Client was locked and verified separately and was not loaded by this reader. Comparison runner SHA-256 `0aa61eb6e655b3145d10802f78f518d665f85e792db96434488141ae07ed2e85`.

Platform's unchanged npm lock blob `dd6a071a2a5d6511ca88d805c94940d9c5738543` installed successfully with one moderate advisory, log SHA-256 `100e850508565fbc22d6c6c0e94e22debf742834f8c6a4f126c3ca7b50d26fba`. No dependency audit settings were changed.

### Qualification and image publication blocker

The combined Platform head passed 178 Python checks covering tuple, lock, verification, release and contract controls. Combined log manifest SHA-256 `5f2b2100277b0a35ce4e06fbe9b10762ff1c86331462a116c474f8d47cbb3d37`. Direct Release runs of Identity, Custody, Custody Component, Secrets Inventory, Owner Services, Secrets Custody, Works and Protection passed 2,329 tests, manifest SHA-256 `6881185e661d758b52e1616456b785fb0842c19e77868148a1e755c3f4d44d43`. Works executed the Release DLL on .NET 11.0.0 against sibling source `c64fd8387379d8ab3fe06978d135f79d5032e7f5`. The remaining projects used `dotnet test --project … --no-build -c Release` on 11.0.1. Protection passed 679 with eight existing OpenBao and Dapr harness skips, log SHA-256 `675b02d752f5d11ac731047d45a4af02c5600e134d651e2732b4449b0ba0c336`.

On the combined commit, the full Secrets Runtime project passed 894 tests with no skips in 26 minutes 28 seconds. Result SHA-256 `1a4af053bfe588fd50a63246574f0a52af7df49deae085729eb8bc7b5f4a1974`.

Secrets Authority had one failed cancellation assertion in each of two runs. The HTTP late-mount case passed on rerun, which then failed the stalled-worker capacity case. The unchanged fixture signals entry on open before the blocking read. A cancellation between those steps can free a slot. No assertions, timeouts or worker limits changed. Results SHA-256 `22ae42f4031df26ed0c914505561709c7e7ddcd5d020bbb87fed6d3e2e47666e` and `093706359ec01a04dc4664cd4e5ae8a581396bf120c78f02c3b1a9dfd0b325fd`. Recheck both on the next candidate.

**Platform PR withheld.** The current suite's complete package checks require distinct, verified `tenants` and `tenants-api` indexes. Platform intake blob `76deef89cb85e5ce20c35e0096c3238fd87be79c` ends at Tenants 8.1.3. [Tenants release 8.2.1](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50532198683) lists only the domain image. Docker Buildx found domain index `sha256:5e97648241406d7ff53568672a057a06499fc251a05c2da2a44c29bb5678520f` and the correct historical API 8.1.3 index, but returned not found twice for API 8.2.1. Respective log SHA-256 values were `46a5cbf518123e9dc0df9c443b0b3dbf494cde6d2faba4019884a19f4de0f0ae`, `14ceca0bbc66a17a04b53d669e7171ac08d8bd6b987d5c906d2d482808f05180` and `10710fb1c20d0b5c6535a63d1e1e4f5edc47f39601be69805c50e8c20d8e0e06`. Skopeo lacked registry authentication and provided no corroboration. No partial intake or substitute digest was used.

The [release selector](https://github.com/Hexalith/Hexalith.Builds/blob/13b0e048675ee8e3aa2a97eaa9e322d87bad680c/Github/lib/release_build.py#L143) reads `HexalithPublishContainer`. Only the domain host selected it in Tenants 8.2.1. The maintainer authorized a separate Tenants PR after checks, followed by waiting for a new release. Preserve the 8.2.1 investigation as evidence. Reconfirm the replacement catalog and authorized pin before updating Platform, append complete owner intake using the verified release, regenerate locks and requalify.

Local Release execution used the `eng/tuple-ci-*-suites.json` selectors with each group's required count and the real .NET 11 collector. The runner validated each profile and XML report using `eng/run_tuple_ci.py` helpers. All 536 tests ran with no skips. Current passed 463 of 480, base passed 29 of 29, and extensions passed 26 of 27. Runner SHA-256 `211327fa3f19eedaf7d578d2c93fd0febf5dd4dad14d5d827bd295aaebae48d9`, log `c70540562ccc156510504fca9656493012acf52c9967de1f976069f599a27cb3`. Three current failures relate to missing release intake. The extension fixture refused `HostSources`. The unmodified base contains six Works host files outside the signed fixture inventory in `PlatformFixturePackageQualification.cs`. No identity checks were relaxed.

All 18 direct checkouts and the complete candidate tree still matched the original comparison after the run. During host process exhaustion, seven additional current groups failed, including Git source lookups, catalog evaluation and process exits. Re-executing the same selectors for groups 17, 18, 19, 20, 22, 23 and 24 on the unchanged tree passed all 48 cases with zero skips. Diagnostic runner SHA-256 `1ce473c6daad69e0a35a1ff7c84a44be2bc0ba69552c67a29d71b5b46b114b91`, log `b00a2d5cf31f624cb9b7503dd1e9c556d6bda038e4fc61a51c1679f4874706f7`. The failed full run still blocks qualification.

### Tenants API release fix

Fresh Tenants main `41dd9c2f654a1de242e71b364fc9a563c55392dc`, tree `c50b39f508307a210d41d38741c204c8fd94286c`, selected Builds v6.22.4. Isolated branch `fix/publish-tenants-api` at `ecd95f3502866357235722a809a08eea2d896280`, tree `02110ccb6b7f80b5e225355be5c37b81e1825b73`, opts the existing API project into release discovery and requires exactly both host publishers and their repository names. Project blob `c77da536e897679ff992c7332d10ecfdbe9cb9c8`, governance test blob `0013df6acd21916b880690cc237e862bd747af1c`. Released pinned commitlint passed on the exact message, log SHA-256 `e792b3160580ad553754e3f18582fabab3e7b99fd307404ba8e468a065a308d1`. The Tenants story gitlink check found no pointer changes, SHA-256 `5869dcceff587dadbc86f2d02a15b02a3d95d2792d2205c5f5e9af7229a09e39`.

Builds v6.22.4 `release_build.discover_projects` evaluated the committed solution with Release flags and a provisional 8.2.2 version for discovery only. It returned exactly the domain and API projects for `tenants` and `tenants-api` plus the original five packages. Runner SHA-256 `2af0ffed1b219086178a4dfbc435cd1102e0cc32e30d975c9fb09e3fcd4f6d5a`, result `d0453b32e1f0a85e0d7a2901522349b3261052f41283e904ab4aaac60ff63d62`. Nightly owns version selection and publication.

The first Tenants checker built successfully and stopped at post-build Git status when the host reached its thread limit. A direct status reproduced a threaded lstat failure. First log SHA-256 `62c59fd0ac9ec44c0d479f4fe4889c3994079b718f41f56ec19e0db52bbd69bf`. Reduced Git index threading in the disposable clone and its direct checkouts. On the unchanged commit, `python3 references/Hexalith.Builds/check.py` passed the guard, Release build and all 9,396 unit cases across five projects with zero skips, result SHA-256 `0de6510433c06ea25baaf045182b227d8f6949aa2f86ffa75764463604aa4723`. Unit-only coverage was 70.83% lines and 77.04% named branches. Hosted coverage includes additional projects.

The fresh comparison found zero commits behind main and exactly one ahead, with the two intended product files changed and no owned changes. Preflight SHA-256 `ab5a5da5e58abe02856d0ea357e06af2e1647a616c1618980afa88d378026cb2`. Pushed the authorized branch and opened [Tenants PR #97](https://github.com/Hexalith/Hexalith.Tenants/pull/97) for the next release, result SHA-256 `1826a36226b0876687450565ac03c2c04ef4c553fd16234ab26c4a575f60baa7`. [Hosted PR CI attempt 1](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50652780080/attempts/1) selected the verified head.

### Concurrent main changes and handoff decision

[Tenants PR #97 merged](https://github.com/Hexalith/Hexalith.Tenants/commit/6b72b0932638d1890f0a8c1747b580bf3b6ddbed) through a separate `/pushall` run. Tree `c789d2d2e0ca73b6caa02f9de752f868911f9e3a` matches both tested files. The only other changes from the tested head are five backlog documents. [Main CI attempt 1](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50653611602/attempts/1) applies to that merge. [Tenants 8.2.2](https://github.com/Hexalith/Hexalith.Tenants/releases/tag/v8.2.2) predates the fix and [published](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50639292354) only the domain image from `fb0ceac85eeb8e5409f522e71731383759afa5f2`. Wait for a later release containing the fix and both images.

**Platform main is unqualified.** I saved the candidate as a local branch in the sibling Platform repository before the checks passed. This made it visible to bulk merges. No Platform push or PR was issued by this workflow. A separate `/pushall` run [merged that local branch](https://github.com/Hexalith/Hexalith.Platform/commit/c44a797992c6d7b3f71537383bdc9e2e8e71c4ff) into main after `29fdc824bf109d4fe867442b26082b37908b5d4e` changed dependency references. [Main revision](https://github.com/Hexalith/Hexalith.Platform/commit/7205c58d5fd454c430ef9329f18631a6022f9bd4) has tree `78404d57f38cf8b9bac032078da30b9505ad6fa0`. All 18 gitlinks differ from the locally tested inputs above, listing SHA-256 `1c7fa557c56164bb7b76dbda704a1a25757542ff213f07dcbd33652910769004`. The Builds gitlink is `b2a7480fc0ab12660f23888199ab3473c713097a`, while the product tuple and CLI lock still select 6.22.4. The owner lock still selects 8.2.1. Main inspection SHA-256 `b33dbc84beca86c9884f1ceaed5de1b656aee8012e2a529d76b867b9506b3a07`.

[Source resolution failed](https://github.com/Hexalith/Hexalith.Platform/actions/runs/50653890146/job/156301326534) because the committed EventStore binding names `713f7c77071133f39b4246d3fc15b7ec63d9880f` while the merged gitlink names `a2bf800cf2705ec6b6550436cd5db846f732bec3`. Log SHA-256 `f5d0b9c0364e43effc8edfef510463e3915d100cc8426acefa2e8aab55f92716`. [Catalog Builder](https://github.com/Hexalith/Hexalith.Platform/actions/runs/50653890048/attempts/1) alone cannot establish qualification. No Platform revision has been handed off to Parties. Hold further Platform work until the next eligible owner release. Recheck fresh main, every owner binding and delivery approval before preparing any replacement. Keep unpublished work outside branches visible to bulk merges.

The [Catalog Builder artifact](https://github.com/Hexalith/Hexalith.Platform/actions/runs/50653890048/artifacts/17376958378) verified at SHA-256 `38c92429976d4e9c3edc4ba5c7c4f88e859572324ac5f59f3d25f1885ca81e08` and the job passed. The [tuple verdict](https://github.com/Hexalith/Hexalith.Platform/actions/runs/50653890146/job/156302224804) failed, with host evidence and tuple execution skipped. Both source release receipts name the exact merged SHA and refuse publication. The [first check](https://github.com/Hexalith/Hexalith.Platform/actions/runs/50654680245/artifacts/17377682230) reported `unsuccessful-latest-run`, verified SHA-256 `e140559a05a11259080753faa1667f1f034bc3e43d106a3b03902d2850303473`. The [second check](https://github.com/Hexalith/Hexalith.Platform/actions/runs/50654809088/artifacts/17377637720) reported `unsuccessful-callback`, verified SHA-256 `2bb2fd6445be8c3c6d22130c69416ee292ef299df171f4a05cb1d6c4cf2f027b`. Both publication jobs skipped.

## Plan Change Log

- December 20. The maintainer authorized the one-time gitlink exception, a PR conditional on passing local checks and a separate product fix. The hosted publication requirement remains in force.
- December 20. Missing Tenants API image prevented 8.2.1 qualification. The maintainer selected a separate Tenants release fix and a wait for the next release.

## Review Triage Log

- High, patched. The first receipt covered the isolated repair on the base. Direct Protection and Secrets Runtime results on the combined head are now recorded. Other failures block the Platform push.
- High, patched. The local graph audit stops before runtime verification. Added the three Catalog Builder receipts and the reader and Release assembly comparisons above.
- High, deferred until merge. The main push is required by `source-release.yml` for both exact-source workflows. The PR cannot establish R16 publication or authorize the Parties handoff.
- High, deferred on the second review. Platform requires both image digests from the same owner revision. The missing API index blocks 8.2.1. The Tenants fix affects future releases only.
- High, deferred on the second review. The Secrets Authority fixture can cancel between open and read. Requalify all directly affected tests before a Platform push.
- Medium, deferred on the second review. The existing Tenants test verifies direct project opt-ins. It would miss a conditional Release override or solution exclusion. Both projects are present and effective discovery passed on this candidate. A persistent evaluation check belongs with product governance.
- High, deferred on the second review. The first review's main publication requirement still applies after the owner release changes.

## Verification

- Fetch fresh main without recursion. Compare the immutable bot release, tag ancestry, catalog blob and effective Tenants selection with the accepted Parties callers, config and gitlink. Check Platform adoption and the delivered ref.
- In a standalone Platform checkout under `run-with-temp`, verify `eng/builds-tuple.json`, `.config/dotnet-tools.json`, `hexalith-platform.json` and `eng/builds-tool.lock.json` against the committed gitlink. Run `python3 eng/builds_publication.py --revision HEAD` and `python3 eng/prepare_builds_artifacts.py --require-recorded --output "$TMPDIR/artifacts"`. Require exact CLI version and source, signed packages and registry hashes.
- Run `python3 eng/owner_packages_lock.py` from committed pins including the recorded Parties closure. Commit the regenerated lock next and run `python3 eng/owner_packages_lock.py --check`. Verify Tenants versions, signatures, registry SHA-512 hashes, current tuple binding and loaded DLL SHA-256 values against archive members.
- Apply all [pre-adoption checks](../../../../../docs/pre-adoption-publication.md) within scope or require standalone `python3 references/Hexalith.Builds/check.py` after adoption. Requalify changed inputs before any push.
- Record commit, tree, locks, run attempts and artifacts for successful main source resolution, host evidence, current, base, extensions, aggregate, Catalog Builder and source publication. Verify the release tag and publication receipt point to that same revision.
