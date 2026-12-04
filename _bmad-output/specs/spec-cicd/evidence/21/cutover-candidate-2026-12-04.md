# Story 21 local cutover candidate, 2026-12-04

The full audited Parties standalone Release build passed on EventStore 5.8.0 with
both lifecycle projects included. The qualified Story 31-1 runner selected all
three profiles but refused to seal their prepared receipt at Platform identity
validation. No native test, live attachment, or exact-down qualification is
claimed. Story 21 remains in progress.

## Exact inputs and ownership

| Input | Commit | Tree |
| --- | --- | --- |
| CiCd | `65913ef42c87c2a79dec7eb8c4a89428b4d3a379` | `964817f2040a0d027691f1f992ef6db994f420eb` |
| Parties pin-recovery baseline | `199dcdde41617715b3175b29f9b1f7ebf8cb7a75` | `14b65c97c32a4358c56e2ce9f094c1b06ddf664d` |
| Disposable Parties build | `9eb8c47c7374063674b23109c3b2b9c575e59cdf` | `ca577756c1d63921f82775ddb97e13cda245aa45` |
| Disposable EventStore owner fix, based on Parties' EventStore gitlink | `7bf2c9159e12ed4ceda951d9824107a20019e26c` | `a41a07561fbda55ffa2a0b80ef1f617588f584fe` |
| Qualified Story 31-1 Builds tool source | `21cd287d6619d55b9321ba108cfdf0b80f1c429b` | `064b802f895b3b951520d845b365ae9e86b1648f` |
| Memories 4.2.0 package producer | `0a7382e398b7d8684170fec3a7853b29142734a3` | `5299ba19e88db427d611f2f67e0c971393a56662` |
| Pinned Memories runtime source | `ab6bbfa63c7c5ec4169672c0a8263af18b8bae64` | `bfbbe74ce9e230e57b5f083a440ebfb6c076d55c` |
| Pinned Platform | `5e513e0f8802f371b9e91489afad5a33c1304e31` | `7acd6e4ffd3b6f2d0d1727933d70c1bdf45bda36` |

The [two-pin recovery proposal](../../../../../docs/proposals/parties-builds-pin-recovery-20261204.json)
was applied only in the disposable index. It reproduced tree
`d1464178428d3fcd3e54e5ea1be310c75139efaf` with Builds
`27599b9eddc5dbef8f7dac206e3a725aaac79a00` and McpCli
`f542d349478a54daf92782463ce591369a42bcca`. The disposable build tree adds the
EventStore candidate gitlink and two product files to that tree. Its standalone
solution blob is `3429caebef80f9096385150afb484097d78a6650` and solution-test blob
is `221976422219d29ed087251f93280c81f128f703`. Its Parties declaration is unchanged
at `f14d6c308108a7509cad1e35c88bb8255e17dea2`. Direct checkout commit/tree
identities are in the bootstrap log, SHA-256
`f978f8b70629582f1a952e0a13d87ce82d3a09ce9f2b04879fd5e6666dc912f3`.
No nested submodule was initialized.

The real CiCd reference checkout still records the original Builds
`3357264070ffe41a71d30cadec71a19edd723e40` and McpCli
`4d467f39f141ca8696ed90aff34ad136f494778f`. The separate Parties owner worktree at
`2ecd1ae16967cd41a97495416168da8f0172d11d` already had its own different
gitlinks and retains only the two product-file edits from this run. No
gitlink, workflow, config, or other owned perimeter change was made in either
real Parties checkout. This does not deliver either approved repair. CiCd
owns delivery of the Builds gitlink change. Parties owns the McpCli change.
There was no remote Git/GitHub operation, push, registration or adoption.

## EventStore graph and audited 5.8.0 cutover

With `HexalithUsePublishedSdkForHostedTests=true`, EventStore AppHost now
consumes the Aspire 5.8.0 package and retains its explicit executable
projects. When Aspire itself is built as a composition input, Contracts,
Client and ServiceDefaults resolve as 5.8.0 packages, with only the embedded
runtime-identity probe remaining as a source reference. The EventStore
executable consumes Gateway 5.8.0. The sample consumes DomainService 5.8.0
and retains its sample contract helper. On the current EventStore owner
checkout, the subscriber also consumes the packaged DomainService and retains
the sample executable dependency. The pinned EventStore subscriber had
neither source edge. The selector-off evaluation preserved existing source
references for developer/producer builds.

The working changes are in the standalone EventStore owner checkout at
`5a27267060c49e4f247f5a9f11db556dd04f6e81`. The exact five-project candidate
tree over that source is `0e9fc703c924d20f7026b502207bb630fca6dfe3`, patch
SHA-256 `16f70bf25c9e8755341832fdcdd24da873079ed52cccbea666a65eaa8fe48`.
Separately audited AppHost and Aspire Release builds passed with zero warnings
or errors on both EventStore trees. AppHost transitively built the real
EventStore executable. The resolved package closure for the Parties-pinned
candidate has SHA-256
`9f1c90be7aab8bc6633cd85754c85385f79a6fa4e2439b5efe013860b947a23b`.

The Parties cutover used SDK 11.0.100 with Commons 3.0.4, EventStore 5.8.0,
Tenants 8.1.2, FrontComposer 6.2.0, McpCli 5.0.2 and the unpublished Memories
4.2.0 family. All ten handoff archives matched their supplied hashes before
being copied to the private feed. NuGet audit used NuGet.org in `all` mode at
`low` severity with warnings treated as errors. Release package-mode
`dotnet restore Hexalith.Parties.Standalone.slnx` followed by
`dotnet build Hexalith.Parties.Standalone.slnx --no-restore` succeeded in
1m38.64s build time, with 0 warnings and 0 errors. All three native test
assemblies built. The eight standalone solution graph cases passed with
zero skips. The Memories server retained its access-telemetry contract helper
and resolved Memories packages at 4.2.0.

| Proof | SHA-256 |
| --- | --- |
| Full restore log | `a1c7ca19e85d2e18f2228a52eb6b1ec32edba7f3e929ed654c01eb919d9df6db` |
| Full build log | `f5e565b0c2c1107be3d0e1df7dac0e0322e5432859e2ddaa8ede5e33d5d2584e` |
| Full build binary log | `85506cc808b37f9b0f6870df6a348ac4618b9714cf97cc894377ae607bf9513d` |
| Solution graph test XML | `2d30f3398bd5f455a1151832f130c4a143812df7b814b19820fe863bdc195543` |
| Resolved package/asset identities for cutover and compatibility lanes | `eadb4930a38b36c0b375ee4ec731c19b433b80db4b4bc318afbb47529ca597d7` |

## Isolated EventStore compatibility lanes

Each lane used a separate checkout of the disposable Parties build, public
NuGet packages, SDK 11.0.100, and the same audit and warnings policy. All
three built the Parties owner and the dedicated Parties catalog test assembly
with 0 warnings and 0 errors, then ran all 20 catalog tests with zero failures
or skips. No lane used Tenants 8.1.2 or suppressed downgrade diagnostics. The
5.3.0 lane used Tenants 8.0.1 because 8.0.2 has a 5.3.1 dependency floor.
These are package-owner and catalog qualification results, not full standalone
or live topology qualification on the older SDKs.

| EventStore | Tenants | Other selected family versions | Catalog result XML SHA-256 |
| --- | --- | --- | --- |
| 5.1.1 | 8.0.1 | Commons 3.0.1, FrontComposer 6.0.0, Memories 4.0.0, McpCli 3.0.0 | `e8ac862d86ce40950ce8b6be91a468060a7d8a27c91eb1a31230980efe168702` |
| 5.3.0 | 8.0.1 | Same as 5.1.1 | `f1bc6b371d6b9aacf232c6b3f4daf517c6695f0c8b074a73759dc823c2e60f54` |
| 5.3.1 | 8.0.2 | Same as 5.1.1 | `7c4810245e36147e7f5400f5799c7e14a4d0af0aacc0dd7e236f03bc4c284904` |

## Prepared native stop point

The Story 31-1 Python selector accepted `platform-package` and
`lifecycle-package` as standalone owners and bound
`attached-lifecycle-package` to the lifecycle owner. The production
`prepare-native-build` path ran with the original audited test artifacts and
CLI `6.13.2-story21+21cd287d6619d55b9321ba108cfdf0b80f1c429b`, compiled
from the unchanged Story 31-1 commit. Local CLI assembly SHA-256
`eba65e3c2bd5d104ae6854d4b488351b02e5b8d3ad7a18f76ff9e52ddde997b5` and
Tooling assembly SHA-256
`49a63c533cc97f71923d106eb4a74d5640f1f293452d6c31273f24b4b9d64bd9`.

The seal exited 2 before creating any prepared receipt or launching resources.
It returned `HXW011` because the exact Platform pin has no local release tag,
and `HXW009` because that Platform commit pins Builds
`9ebef3185051adc0dc0c0393e9c33998f048d712`, not the approved recovered
`27599b9eddc5dbef8f7dac206e3a725aaac79a00`. The locally tagged Platform
`v2.17.0` is a different commit and pins a different Builds revision, so it
does not authenticate this tuple. Separately, the pinned Platform
`eng/owner-packages.lock.json` blob `959df00c1e59268763b5af8ae03ab3ab1f9e681c`
selects Memories 4.1.5 and McpCli 5.0.1, not the cutover build's package family.
That is an input mismatch by inspection, not a second executed native gate.
Seal output SHA-256
`a98d248e218ffb8997acb4fcd349b0f4c95794ee07321abff37817d8d2dff324`.

No Platform tag, package lock, or runner validation was changed to obtain a
pass. The next local replay needs an authentic Platform/catalog/package-lock
tuple for the cutover before real attachment and cleanup can be scored.
Raw logs and result XML are outside the repository in sibling directory
`verification-parties-story-21-resume`. The disposable job was removed.

## Separate pin-delivery readback, 2026-12-04

Live Parties `main` is `2ecd1ae16967cd41a97495416168da8f0172d11d` (tree
`4f70c84ff7d78d6b9b2f1947b24c78cac763a5e4`). Its `references/` tree
`02e590137314aea6e0c8b12f608286e5109c60d0` contains these mode-`160000`
gitlinks, both independently readable from their GitHub origins.

| Gitlink | Live commit | Live dependency tree |
| --- | --- | --- |
| Builds | `fa2ee2f2b4cb4eefa64f240882b6bdec83689c7c` | `8a3ab431348ba2fc25bb94f0b3d8290b860d4997` |
| McpCli | `46407cf252922dbcda080808ca3957c5c87152dd` | `fdcbc7b87ae644f0567912945e438a3a727aab3f` |

Both gitlinks changed in Parties commit `a14365adf62ce32a2ad0c3cec595c9cf561fd47d`.
Local Git ancestry checks confirm each live dependency commit descends from
the corresponding approved replacement. The earlier exact two-pin rollback
was not delivered. The live pins supersede it for the original missing-object
problem, so do not roll back either pin to replay the proposal. This confirms
live availability only. It does not carry the archived candidate's build pass
or supply a qualified Platform/catalog/package-lock tuple for native testing.
No remote mutation occurred during readback.

## Resume — Platform identity and package-lock inventory

The blocked seal is not resolved by using another locally available tag. The
standalone Platform repository, CiCd's Platform reference and Parties' Platform
reference together expose 79 distinct stable `v<SemVer>` release tags on 79
commits. None point to the Parties-pinned Platform commit, none pin the approved
recovered Builds commit, and none lock the exact cutover EventStore, Memories,
McpCli and Tenants versions simultaneously. This is a local-ref inventory, not
an assertion about current remote tags. Inventory SHA-256
`36dc7de65f893a844c39e66775902086c57970ea434e85170e98f2d0576ffd77`.

| Local Platform tag | Platform commit | Builds catalog pin | Owner-lock blob | EventStore / Memories / McpCli / Tenants |
| --- | --- | --- | --- | --- |
| `v2.17.0` | `afdad536652b92292f6f8501d7b4c39240fb5a76` | `a22f775d9a96b6cf5e4f065bf8ed24106577ba99` | `3e7a21dd72f5fd7697f1469a15fc3c08223e0d70` | 5.8.0 / 4.1.5 / 5.0.2 / 8.1.2 |
| `v2.18.0` | `c5a38d0fe6621bf114c6d423b72660745161c40c` | `f484b4f1f0b0c614ceca920e11a34cc46b4f9a51` | `8ff9250f55c3965a5f878647582e6e19fa050824` | 5.8.0 / 4.1.5 / 5.0.3 / 8.1.3 |
| `v2.18.1` | `aef3f2c9888a7fdce3bc801a4362418abb7cb64c` | `f484b4f1f0b0c614ceca920e11a34cc46b4f9a51` | `8ff9250f55c3965a5f878647582e6e19fa050824` | 5.8.0 / 4.1.5 / 5.0.3 / 8.1.3 |

No substitute tag, owner lock, managed-delivery record or runner validation was
changed. The qualified CLI's `prepare-native-build` exposes no authority
parameter and resolves the committed standalone package identity. A private
restore feed can supply exact 4.2.0 archives to the audited build, but does not
provide Platform catalog or owner-lock authority for a prepared run.

## Resume — disposable replay

From CiCd `65913ef42c87c2a79dec7eb8c4a89428b4d3a379`, a fresh
`run-with-temp` job reproduced recovery tree
`d1464178428d3fcd3e54e5ea1be310c75139efaf` and both Parties product blobs.
The disposable EventStore commit `abde0b11924e15282094affd3b5710eeadb4b1d6`
has the same owner fix tree `a41a07561fbda55ffa2a0b80ef1f617588f584fe`.
The disposable Parties cutover commit
`9c44900aa2ecbff9f25e290f575de83fe5fffdbd` has tree
`33f0bc1b2b85982b63160930d31eaecd68dc650e`; the new EventStore commit ID
accounts for the changed Gitlink relative to the earlier cutover tree.

The full Release restore and build succeeded with 50 build outputs and zero
warnings or errors. All 50 matched restore assets recorded `NuGetAudit=true`,
`NuGetAuditMode=all`, and `NuGetAuditLevel=low`. All ten input handoff archives
passed their handoff hashes. The six Memories 4.2.0 archives actually resolved
by the consumer matched the handoff bytes, including ServiceDefaults. The
package-mode EventStore AppHost and Aspire builds were checked on the pinned
candidate and the separate owner candidate. Resolved AppHost, Aspire and child
host assets selected EventStore packages only at 5.8.0 and had no source nodes
outside the explicit executable, composition and helper allowlist.

`prepare-native-build` again exited 2 with `HXW011` and `HXW009`. It selected
both owners and their attached profile but created no native receipt, so no
live run, attachment, or runner-owned cleanup could start. The next replay
needs an authentic Platform/catalog/owner-lock tuple admitting the cutover
cohort. This does not deliver either proposed gitlink repair.

The eight standalone solution graph cases and all 20 catalog tests per
historical lane passed again, with zero failures or skips. The replay used
separate working copies for 5.1.1 with Tenants 8.0.1, 5.3.0 with Tenants
8.0.1, and 5.3.1 with Tenants 8.0.2. The package assets confirmed each
lane's EventStore version. No downgrade diagnostics were suppressed. The older
results are separate historical compatibility evidence, not 5.8.0 cutover
gates. The wrapper removed the disposable job directory. This is scratch cleanup only,
not proof of teardown of a live topology.

| Replay proof | SHA-256 |
| --- | --- |
| Full restore log | `aa218747932aaad5bc5bc71651c112383f8245eff6e2465b4658162886b4dd75` |
| Full build log | `cfb89211c626089cd91fbd3da5d4ba9f71dcc6dd59d647d007b886da570251a7` |
| Full build binary log | `729366f46c1acea34518abb726a4d6d52257f22326273ef75b7e3ace0a48074d` |
| Audit settings in restore assets | `1f429d48eb8197b25082d1ef2ffa937ea38d081455d630cb81bfbaca103030de` |
| EventStore owner graph assets | `f302567f05c53249b4de78b9af92d798d33b631dbe90fc9d218a12aafeaa6cb4` |
| Resolved Memories archive identities | `5161a77ef44bd81ab0e34680089021f39b074fa18b91aaa5d895079cdcc4c896` |
| Resolved lane package assets | `32137c184a348b97f96baa25c1f2b428537dc5c517f01449cb4a136107c40cbc` |
| Standalone graph XML | `4a93a9bd68dfb1279b60d2d59eb093ecaf2c957d04b31633e329432e411fbcf9` |
| 5.1.1 catalog XML | `aab0cafeb8544221680008e9f117adbd0236d36b14b7914144cefe45f234cf9e` |
| 5.3.0 catalog XML | `8f0bca727a51334fc1c51f8dacfe04c76e5fcc7f55f4332ae5409cfc56ae0624` |
| 5.3.1 catalog XML | `d3320d94a2f43b928867e17240598b09a7822ec3c2d96bd09dd3895f45c4ea2f` |
| Native preparation log | `d31c8c32c4d4aeb2a03d6f7acaf613787df8c472cd9c7c7650834dd5ba5b9866` |

Replay logs and reports are outside the repository in sibling directory
`verification-parties-story-21-resume-recheck`. The retained Parties and
EventStore product files were unchanged by the replay, as was Parties'
owned perimeter. No push, registration or adoption was attempted.
