# Story 1.323 • Diagnostic receipt • 31 December 2026

**Blocked.** Neither 1.323 nor 1.18 is cleared. No dependency, policy, adoption, workflow, release, shared source or tracker changes. Only disposable test instrumentation. No Projects execution or live verification.

## Readback

Reconfirmed main heads and stable releases at 15:15 UTC. The [December 31 assessment](https://github.com/Hexalith/Hexalith.CiCd/blob/21de0211ef9d7ae382c1813df57952f40d5590d5/_bmad-output/specs/spec-cicd/evidence/323/2026-12-31-platform-projects.md) remains the historical baseline.

Ticket commit `21de0211ef9d7ae382c1813df57952f40d5590d5`. Read the December 27 Platform result and Projects evidence, and the December 31 assessment. Command-local AD-7 `jpiquot` verified via `gh api user --jq .login`, both token overrides absent. Used GitHub CLI HTTPS helper, nonrecursive fetch, standalone clones, direct Git objects and private caches under `TMPDIR=/var/tmp run-with-temp`. Git 2.53.0, Python 3.14.4, SDK 11.0.101, runtime 11.0.1. All digests below are SHA-256 unless identified as Git IDs.

| Remote main | Commit | Tree | Stable release at readback |
|---|---|---|---|
| Platform | 18108769542bc8f9d2a1c9230cbd734b5892d78f | 70c8b1c429d2962d516e845c690c067b6ead3fdc | v2.34.0 #500068016 |
| Projects | adb56b4779cb56f186f2f760846b549335e6a201 | 8a808a3950c2bba65d622e081af7476cfbefc472 | v2.2.0 #467517394 |
| Builds | a075c39633016a6fd249d6afef4a844c9b009f50 | c43094681bfbca0dacbed84612da79972d25e95f | v6.27.2 #505402825 |
| CiCd | 33d284fc629d55a2d4e1b0f397afad559a03a40d | fc8787a539480592bfb192469fd52b357722c94f | v2026.12.26.1 #498730379 |

Projects advanced from `120b6b6e36782d8b0e3b64754f5b907121700f66` through bootstrap `1cb10045952675ff438945da453dc194bee4347e` to the 14-gitlink sync above during the pass. Preserve the bootstrap work. [New Projects CI](https://github.com/Hexalith/Hexalith.Projects/actions/runs/52987504419/job/164061552171) failed shared skill renderer validation. No setup, committed managed CI JSON or delivered ref for either module. Recheck before any action.

Platform still contains `14e296149f3510bac9218ea21d576c703831c11c` and `55a8eb917d871f48e5b0a35c61cf778d812e595c` (tree `019902c1e54191cc3c3aaec4edf9fae71e4b0043`). All four repair blobs and 100644 modes match. No replay. Stable v2.34.0 still resolves to parent `699e58078831535134ff8c99ce4693928df799fd`. [Tuple failed](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52967188163), [catalog passed](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52967188118), [first](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52967283447) and [second](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52967782184) source checks failed, all attempt 1.

| Platform path at 18108769 | Git blob |
|---|---|
| eng/test_reference_module_declarations.py | 48b20bb53e636ff1575e7789b4f2861e034e2969 |
| scripts/test-reference-module-declarations.py | 089bfa3544603ab808494e117235e085fbd699c0 |
| src/Hexalith.Platform.Composition/PlatformNativeBuildProducer.cs | 931511dccb5f67afb23b96ca447a019e1d32664a |
| tests/Hexalith.Platform.Composition.Tests/PlatformProjectsCompanionTests.cs | 5a6f8c35adaa2ed92700525da8ffd513198c523c |
| eng/current-tuple-source.json | eaae420bfcbcb1e59266633b7c349cca63906deb |
| eng/builds-tuple.json | 156c6188eb2ed314281b4b9eb7b948d84f89b8d8 |
| eng/builds-tool.lock.json | 56d9f231a31bbedaa5923fc9df907cca674fb346 |
| eng/owner-packages.lock.json | 9d65a0f66b93c8b88c7eed3f805be43626ea5aec |
| eng/module-intake.json | 3f6feca1f5547eafecba8a14640a8582b25bdce1 |
| src/Hexalith.Platform.Composition/Declarations/provenance.json | 549271ecc4660471948c8b8ce37918f520d5cba8 |

## Four independent source mismatches

Gitlink syncs `cf0e3e8ff9ff946236e51189d7e9ce21ce4e7ba7` and `c57bf344122e407ab5035aaa4e8da47114334e6a` moved the sources and Builds without the corresponding metadata. Seventeen of 18 direct links differ from the repair. `current_tuple_source.read_selection(root, sha)` refuses at EventStore before checking the other three. Separately `builds_publication.verify_release(binding, recorded_gitlink(root, sha), read)` with a `gh api` reader rejects the v6.25.1 tag versus the v6.27.1 gitlink. On 55a8eb91 both controls pass, including eight snapshots. Readback digest ea4f682892cee0eaef209fbecd2a95d703f2faa3f280d609d46c81dce09df45a.

**Proposed owner decision** — keep the four current Platform direct revisions below if confirmed. Regenerate only the source binding from the approved Git tree with `python3 -B eng/prepare_tuple_sources.py binding --source <full-tree> --output <fresh-file>`. Review and stage the result after approval. Reverting all four sources to the bound column instead would require a distinct owner decision. Equal manifest bytes do not establish equal source.

| Owner | Bound commit | Current source / proposed sourceRevision | Proposed declarationSha256 |
|---|---|---|---|
| eventstore | b9ab1f7f9c5b21c565eba68f4f5e9f8033eec2f1 | 23bcf15b2730e408a3cf2667663bda2960015d31 | cc81780f0d8343e67387ee916c824df08f9a7eb0c805cedb8accd9de6c26bb53 |
| parties | a8688a6b348611a1518b6942023c2a596b9bff67 | ede14d892381c76855c542430a1e5c346e0a73ef | a02a5e6c2213841ef1f0a573f3b69c5077c39bc9fcdb754b262c74f4bfb9d625 |
| tenants | f7c7b7e6d1bee245c89ba09f8a8ef492aceea8d6 | 25ce2e279a43bf75eb91c96e2839f6a76c1689f1 | 5343ced672855f9d075eb3ec1b18e0f335329ebda5414e1993a67048255038a3 |
| memories | a276183a4dcd3d92202ba6265d991620ff904448 | 29f3715e0b50226860aee9042cc6d94f31338575 | 309472350b25bb265584de0e12d15560da379590e24aaf60d50fec916d99a648 |

EventStore and Parties retain their digests. Tenants adds create-run-tenant, disable-run-tenant and tenant-run-lifecycle. Memories adds the platform-candidate package MTP profile. Their previous hashes are the 6.25.1 release hashes below. Keep release provenance independent. Under v6.25.1 the package digest stays unchanged. Even under v6.27.1 the Memories source profile is absent from that package snapshot.

## Dependency decision

**Recommend a scoped pre-adoption v6.25.1 alignment**, pending Platform owner, Projects owner and central maintainer approval. Leave global CiCd `builds-version` at v6.27.1. CiCd's checkout link and the new Projects link both point at untagged `7aba23ebf89913d35fc4d7b4c376f09729fadac9`. Its catalog equals 6.27.1 but it is one commit later. Neither this nor latest 6.27.2 supplies the exact managed tool identity.

1. Central owner handles both `references/Hexalith.Builds` links to the exact 6.25.1 commit below. Platform currently selects 6.27.1, Projects now selects 7aba23eb. The previously approved Projects baseline was 6.25.0 at 4abb3245. Keep Platform `eng/builds-tuple.json`, `.config/dotnet-tools.json`, `hexalith-platform.json` range `[6.25.1, 7.0.0-0)` and signed tool lock. Recheck all owner packages, intake and declarations on the new direct sources, including the run-built Parties closure. Regenerate locks only from approved inputs if needed. No presumed pass.
2. In Projects change Module.Cli in `.config/dotnet-tools.json` and `HexalithBuildsModuleCliVersion` in `Directory.Packages.props` from 6.25.0 to 6.25.1. Keep rollForward false on both sides. Verify PackageFixtures.AppHost.csproj lines 37–39 resolve the exact PackageDownload and `tools/net11.0/any/Hexalith.Builds.Tooling.dll` via that property. Keep Evidence CLI 6.23.2 and hosted G-6 separate.
3. In Projects `tools/release-packages.json` lines 30, 57, 76 and 94 align Hexalith.McpCli.Abstractions 6.0.4 → 6.0.5 for Contracts, Projects, Client and Testing. The catalog supplies the reference. `scripts/_nuget.py:607–614` checks exact packaged dependencies. Revalidate actual nuspecs, six consumers and the propagated EventStore and McpCli version and catalog properties at 8.0.0 and 6.0.5. Tenants bb8d3fec defaults to 7.6.0 and 6.0.3. Keep the existing EventStore package gate.
4. Conditional Projects gitlink changes below require separate approval **after** the released handoff. Restore the December baseline for both EventStore paths and Tenants. Also propose restoring the tested Folders executable because PackageFixtures builds Server and Workers and the new Folders source defaults to EventStore 8.1.1 and McpCli 6.0.6. Review all other changed gitlinks without a blanket rollback. Platform itself still tests Projects `16f07307fe64ba6f1ac37169c188a3d108575aa9`, distinct from both consumer main and its 2.2.0 package.

| Projects reference | Current | Proposed |
|---|---|---|
| EventStore | 7f5f4b8bba32abc8aa92a060e3b0afdb8591edea | 2ecaf16cdea445be8310d0a1666528f8ddfd50a5 |
| EventStore.PackageMode | 7f5f4b8bba32abc8aa92a060e3b0afdb8591edea | 2ecaf16cdea445be8310d0a1666528f8ddfd50a5 |
| Tenants | d1bb61803ca8d22bf77085546307c7121498c6f1 | bb8d3feccfb4086af5202a77cd744b0f7edb2065 |
| Folders | 8f3f14814822f838056d316df74f5e8dc7610adc | cda8b6ce1286ab134f50ded9f770979f3e781dd3 |
| Platform | 39bd15134c42c078ceacfea55f05c0286c969fee | Pending stable repaired release newer than 2.34.0 |

The current PackageMode index disagrees with `tests/tools/test_release_package_tools.py:735–741` (8.0.0 and 2ecaf16c). This is a static comparison. The present Platform link has no local release tag and itself records a 6.27.1 gitlink against the 6.25.1 tuple.

**Managed alternative** — a separate migration. Keep Platform's 6.27.1 link, move Projects to it, set both CLIs and Projects fixture property to 6.27.1, raise the Platform range floor and tuple/tag, regenerate the signed tool lock, owner lock, eight-release provenance, changed Tenants snapshot, intake and final binding in dependency order. Require verified image records where applicable. Review both Projects EventStore paths at the released 8.2.0 SHA, five EventStore dependency rows in release-packages.json (27, 54, 71, 75, 90), the corresponding exact version/SHA assertion, four McpCli rows at 6.0.6, and the executable Tenants and Folders selections against the new catalog. Do not silently reinterpret the existing 8.0.0 assertion. This alternative needs a newly approved contract and complete qualification.

## Release and package evidence

All four stable immutable releases passed official tag and marker checks. Verified each Module.Cli archive with Platform `builds_tool_lock.lock_tool`, NuGet signature and advertised SHA-512, then ran its CLI `--version`. Only 6.25.1 matches the current tool lock.

| Version + commit | Release ID | Archive SHA-256 | Tooling DLL SHA-256 |
|---|---|---|---|
| 6.25.0+4abb324547789db4f304f0a56fda67b3f90f1866 | 499431199 | 6b29d43af4e28d884ab7819643e6111143b1418556eeff113310e6fb34c562d5 | 9a9c38eb5cb47db415a9976651d38ad64d5f5ef52ae36a662e400ea3bf164a32 |
| 6.25.1+29b3dcba9735912b0e321dc5b2287313eb6d490e | 499522029 | cd36817032b87ece1ef2a9e0a4e27d410c275be50b5e73001b072f21ab8ea403 | 6d445107300eba4c4184d1928989910e1a2f8d92d20cb87c88af094d80788d31 |
| 6.27.1+2d3665a65ca6647b57537dffa4351f0e4e8e659d | 505166127 | e00e6ca73ae28c03aecc13754016fe9eeb126838642e48e2939f1cfa7f890dea | 58bbb84baec258db1869ac2264f2b653ce755469207c773e285c99c09c6a0c7d |
| 6.27.2+a075c39633016a6fd249d6afef4a844c9b009f50 | 505402825 | 92edace7fac67b556a498b95e92ce5ef9299c01a43b6d84516cbde60c9d23259 | 84953f270104daea8007027838110a810c7b845141518dd0822318330763bc02 |

Catalog Git blobs are 48e9074a76c5c0851e37ca2e6c47f4442e18f74d (6.25.1) and 960020a7672ceb053a34822870e12ba2f045bad4 (6.27.1 and 6.27.2). The first moves nine locked entries in four families from the historical 6.25.0 selection. The managed catalog changes 20/24 relative to 6.25.1 across six families. It also advances FrontComposer 6.6.1 → 6.6.2 and Works 2.2.1 → 2.3.0.

Checked all 24 tag and canonical owner manifest comparisons across three catalogs against Builds release-declarations.json via Git objects and remote tags. The two candidate columns show the exact release commits. The last column is the 6.25.1 declaration digest. Only Tenants changes declaration bytes under 6.27.1, to the current Tenants source digest above.

| Owner | 6.25.0 | 6.25.1 | 6.27.1 | 6.25.1 declaration SHA-256 |
|---|---|---|---|---|
| eventstore | 8.0.0 | 8.0.0 2ecaf16cdea445be8310d0a1666528f8ddfd50a5 | 8.2.0 73f7c664e8323be142acf45e5019de3c5e33e31b | cc81780f0d8343e67387ee916c824df08f9a7eb0c805cedb8accd9de6c26bb53 |
| tenants | 8.2.6 | 8.2.6 f7c7b7e6d1bee245c89ba09f8a8ef492aceea8d6 | 8.3.0 af1710e947f07d5ce9246f918215cc526302d271 | 16eb566f21800e1be434afaac6dd48fd70ce6052b43f8a0b276bb6ea69d66746 |
| memories | 4.3.0 | 4.4.0 81860016d75228720fe197b6ba430e92a98f2a6c | 4.6.0 a276183a4dcd3d92202ba6265d991620ff904448 | 68e0bcec9ee9d57cb60745ed613297f7a2f78ff8697997c353cbfbde15860b65 |
| parties | 4.1.0 | 4.2.0 b4aa462828315a977c35206c11f5bfb3082d79bd | 4.2.1 6ab8ae75d79afec3f6d4c4c3f2d8c84813748c79 | a02a5e6c2213841ef1f0a573f3b69c5077c39bc9fcdb754b262c74f4bfb9d625 |
| folders | 2.7.4 | 2.7.5 cda8b6ce1286ab134f50ded9f770979f3e781dd3 | 2.7.6 d6b5454bc3a998a887c5531980b68f8dc06951b7 | bd3c5a501e95813c8fef795c6fd1e6d3bc12f9326b50012a0b2e22ce2008efbe |
| projects | 2.2.0 | 2.2.0 78718eb986195774975e1c1badb3377d21abd40b | 2.2.0 78718eb986195774975e1c1badb3377d21abd40b | 0c1b2769941786d230430f08b852a0afc053dc5eda0d0894946e004afa6ea092 |
| mcpcli | 6.0.4 | 6.0.5 417a214c77e9cdee44260d1cbd2ca2bca0c61123 | 6.0.6 ec3c91586d5095e35a9cc12a84879f036ebc9d84 | 79556a3d886e450cf8e7c8fedbf09e51300e8f9aa56e1cb7baedbd82a0037219 |
| conversations | 2.6.1 | 2.6.1 8978540cfc6d8c561e17ec516a88b0f296bedbfd | 2.6.1 8978540cfc6d8c561e17ec516a88b0f296bedbfd | e9c7fe584232f623b08729492f8f0ca9ea6722283e097abdcb81b3bec39d3496 |

Using Builds serialization order, provenance SHA-256 is `01beb10fe4a6c90d53e94a025f211a9117b39fa87c90630513106631efb1c8eb` for 6.25.1 (8/8 snapshot matches, six exact intake rows with 16 image records). Managed gives `8c1ac8deaaef1b5ec455912b6ececdc84d382ea39583fd1d7c43a5048c16e4d2` (7/8 byte matches, only Projects and Conversations exact intake with three image records). EventStore uses the built gateway, McpCli has no workload, and the active Projects executable cannot be replaced with an image. No live image validation.

`python3 -B eng/owner_packages_lock.py --check` passed 24 packages on 55a8eb91 with its own Builds and Parties links. On 18108769 it exited 1 at Tenants 8.3.0. Separately `owner_packages_lock.generate()` with audited restore, signature and registry checks yielded 24 packages. `require_current` rejected eight EventStore, two Folders, one McpCli, four Memories, two Parties and three Tenants entries. The committed tool and owner lock hashes are `fc3d7ddf9dc0ec8c9ebab4a07964b113c11a4ee5237c01a0b84853849fa0541c` and `48d748bd66fb468c70be8ddd27f08016e62e1343d4c8f3b06cfd8a65a76939a1`.

| Result | Digest |
|---|---|
| Release tools | 5f5a3b22361ee6590e13ed70c9dcea19d36a39acfe5eccce57cd3ba0e5673695 |
| Owner comparisons | 682b6c9270c715bc49bf33eb3c1d6a6d45c466be1f1d9271d0b2ee3cfae567f6 |
| Historical lock check | 5b462c0d2814d69874957cefad0573664d0d78592e0985b921997000acb5d9b5 |
| Main lock check | 02df3e7d3b30478e19d705cfc69dbb2c0f82d3dcef3cfc54e7694d5d9895cb19 |
| Independent mismatch | b2616f5e7a2b136dbdb41361e156e2d4adfb6d25ec70dccfb8ff1f3a43cd08d8 |

## Custody regression

Ran in Release with each XML written to a new directory. No added sleeps, assertion removals, actor edits or deadline extensions. The baseline and both-save probes used the same checkout path sequentially, with fresh result directories. The stage-only probe used another clone. The initial scratch preparation stopped before instrumentation on a CRLF comparison. The probe then preserved the original line endings.

```bash
export CI=true DOTNET_PROCESSOR_COUNT=6
s=Hexalith.Platform.Custody.Tests
dotnet build "tests/$s/$s.csproj" -c Release -p:UseHexalithProjectReferences=false --disable-build-servers -m:4
dll="$PWD/tests/$s/bin/Release/net11.0/$s.dll"
dotnet "$dll" -result-xml "$fresh/full.xml"
dotnet "$dll" -result-xml "$fresh/focused.xml" -method "$s.DeletionCapabilitySigningActorTests.WholeSigningActorBudgetPreservesOriginalAndStateIoBoundary"
```

The first probe controlled stage-save only. Its early signal failed the original recovery assertion (line 687 before instrumentation). Its late ordering passed stage-save but independently failed terminal-save at lookup. The next probe controlled both. Both observations are retained. The final probe and unchanged run used identical production DLL bytes (`6db06a2cbdbcc88734414e53c8100a3acbefd79bf6833063726cf02d5e6849f1`). The earlier stage-only probe used a separate build directory.

| Run | Passed | Failed | XML SHA-256 |
|---|---|---|---|
| full | 976/976 | — | 0c5d5f9df754ebf06bb4b3454bef72e3f0f357921427e4ce773a6a2cec93d0b3 |
| focused | 7/7 | — | a3873581605dfbb1a02f256c1a06f774f8783e73eee87f24eed2bac7ea751bc1 |
| early | 6/7 | stage-save | 7981a17e0a564df6bb1044a91307ae9f4e8a4818b9d3a693b85a0d64a0603b71 |
| late | 6/7 | terminal-save | 3c9bf11f6d60b2d8b633e0424f5d286cb4fb03f74ad0ba7c0239827df9c2d9fd |
| join | 7/7 | — | 174d89cc0af2c84c4adda12e2909e62f2ccddb8073c3753a2e6c5078d2ddb05f |
| bothearly | 5/7 | stage-save, terminal-save | 63dd74f6c3efb2fc8fe7988c3089d15824174ff4ca017e07ec637b4ae6f1671a |
| bothlate | 7/7 | — | 0e6dff6dc7c3dd248d8b99ce004a66f17ebb3c571890b18dc10212c0b2c8bdb9 |
| bothjoin | 7/7 | — | 09dd60bf3812f5373d5b3e030371b47a98eb2df24b6f2427a7a1537768388a73 |
| fulljoin | 976/976 | — | 7f14bd880250b07a0cabd3128094aba3767b19b22a6901daadd414af3b4e1a81 |

Both builds in the original clone exited 0 with zero warnings and errors. The three failing test processes exited 1. Other test processes exited 0. No skips or not-run cases. Runs overlap.

| Build | Log SHA-256 | Test DLL SHA-256 |
|---|---|---|
| baseline | ff484a4d8109ce557f1f8a5bbf25f0022919fe65ef7c2db202316e5827eb38d3 | 8a379e6fe7c55a21d979da1640cae69ce406132db784b301d851b6acc0c917b4 |
| diagnostic | dcaf91636693aabf4a2ea8afd6d4f8f01596250425077a88fe1fedb61cc4d1c8 | c484114288ad0379862a93bcb1e8f86d542746f956e178fd958a1189e26c9827 |
| both | 1df889c9b0f90b89f724665ccd92b38b4273475073c81a329c45bd28c41bd38e | c51e374e1980064ac51a07d542d4d97c2f02c96c2c347b8df5c4be642248f17a |

Only ActorPendingFixture.cs and DeletionCapabilitySigningActorTests.cs in scratch were instrumented. Test-only diff SHA-256 `48f8b08fbc0ba4b26d86179cad19273a3b99bdab03a25af01e8ad51e90a8c527`. After the 30-second virtual budget elapsed, the test observed the actual actor-held `_stateIo._pending` task and counted first-chance timeouts thrown by CheckReady. Release let the suspended backend save proceed. A separate latch observed its completion and a test-only barrier held the selected callback before return. The probe independently controlled Finished. Every original WaitAsync bound remained in place. The initial blocked lookup counted once in every ordering.

- **Early** held the callback after the backend saved and Finished fired. The task was still pending. Lookup and signing raised two more CheckReady exclusions with state-manager calls fixed at 12 and admissions at 2. Recovery returned Unavailable. Terminal lookup also returned Unavailable with no new state calls (40).
- **Late** released the callback and awaited the actual task before notifying. **Join** notified early but awaited the actual task before recovery. Both had zero additional exclusions. Stage lookup still returned Unavailable, now with calls increasing to 16. Signing reached 25 calls and returned Unknown. Original pending bytes, journal count, payload, request ID, zero signatures and restart all passed. Terminal lookup and restart retained Signed with exactly one signature.

This establishes the race and its sufficiency to reproduce the symptom. December 27 had no task trace, so attribution to those individual failures remains unverified. Failure diagnostics included a synthetic signing artifact in assertion output. Keep raw logs and XML private and disposable.

**Proposed test-only fix** — make Suspended expose the exact selected SaveStateAsync task, e.g. capture it once in a TaskCompletionSource<Task> and expose its unwrapped task as Finished, returning the same save task to the actor. Propagate faults and cancellation. Keep Entered and Release distinct. Add deterministic pending-after-backend and completed-task controls. Cover the two other fixture users (ExportKeyDeliveryActorTests and CustodyKeyLifecycleTests), all seven signing cases and the full suite on the final candidate. Leave production exclusion intact.

| Ordering trace | SHA-256 |
|---|---|
| bothearly | e50e1a0036d36216e34b1516e21fc41426390f70d912670e2941956c50b9476b |
| bothlate | 3c82e5570bb821fa365065951ab27d46e4e216817b7240fe54a3cbefd88c2708 |
| bothjoin | 2b7472d7c98e70418ea17013e3e799d582f4857784922f8f0b9db0587a911c87 |
| fulljoin | 2b7472d7c98e70418ea17013e3e799d582f4857784922f8f0b9db0587a911c87 |

## Nine cases still unverified

No service contacted for these checks, no image pulled and no installation changed. Require the exact final candidate and Release binaries, hashes for assembly, runtime, harness and results, named passes, no skips/errors and evidence of cleanup or authorized retention. Keep the original suite results. Use an isolated runner under run-with-temp with fresh absolute output paths. The following are future commands only.

**1 • AttemptStore** — HostedWriterSerializesAcquisitionAndProviderEnforcesScope. Zero of seven settings present. Obtain operator approval for retained staging writes, contention and denial checks, pre-existing production canary and documented 30-day COMPLIANCE retention. Supply ATTEMPT_STORE_LIVE_ plus ENDPOINT, REGION, BUCKET, WRITER_ACCESS_KEY, WRITER_SECRET_KEY, READER_ACCESS_KEY and READER_SECRET_KEY only to this process. Verify distinct scoped pairs, contention, version history, canary access and all denials. Never log the values.

```bash
dotnet "$attemptDll" -method Hexalith.Platform.AttemptStore.Tests.HostedAttemptStoreTests.HostedWriterSerializesAcquisitionAndProviderEnforcesScope -result-xml "$out/hosted.xml"
```

**2–8 • OpenBao** — Docker image inspect found no `quay.io/openbao/openbao:2.6.2@sha256:11fd73a2102cda9c55d5d881a8c3210303146a7ec1e8ac76f526e175c6d24641`. Pre-provision that exact digest on the isolated local Unix Docker daemon. Freeze the entire Protection runtime with an adjacent runtime-manifest.json listing every other regular file by relative path and SHA-256, no symlinks. Verify its hash and the DLL hash against recorded inputs. Use independent owned containers with verified removal. No manual enablement or replacement server.

```bash
probe=(python3 -B eng/ext-protection-1/probe_erc_native.py --test-assembly "$protectionDll" --test-assembly-sha256 "$dllSha" --runtime-manifest "$manifest" --runtime-manifest-sha256 "$manifestSha")
"${probe[@]}" --output "$out/erasure.json"
"${probe[@]}" --diagnostic --output "$out/diagnostic.json"
"${probe[@]}" --bootstrap --output "$out/genesis.json"
```

Require five erasure passes and one each in diagnostic and bootstrap.

- TrimRefusesLeakedOldCiphertextAndRetainsUnrelatedRoot
- ThousandTargetManifestReturnsCompleteOrderedOriginalVector
- PinRaceOrdersBeforeManifestOrLosesToTheCompleteManifest
- LostTrimAcknowledgementRecoversOnlyOriginalNativeEpochAndReceipt
- NativeTenantAndCompleteContextSubstitutionCannotDecrypt
- BootstrapAndWrapOneRoot
- ShippedApplyInstallsAllExactRuntimeOwnerGenesis

**9 • Dapr/Redis** — RealDaprSourceFramingRetainsLargeExactOriginalsAndReplaysWithDeadErc. Runner needs `$HOME/.dapr/bin/daprd` 1.18.7. Observed 1.19.3. Local redis:7.4-alpine image ID `sha256:7f7d30b7fdd09467bac58198a1f166dd69789d348d4fe859cccb20e0cf287fbe`. Use the same frozen Protection runtime. Require measured 1/1 in each of large (4 Mi), legacy-seed (8 Mi), legacy-default-refusal (4 Mi) and legacy-read (8 Mi), verified sidecar shutdown and owned Redis removal.

```bash
python3 -B eng/ext-protection-1/probe_dapr_source.py --assembly "$protectionDll" --output "$out/dapr.json"
```

| Harness at readback | SHA-256 |
|---|---|
| tests/Hexalith.Platform.AttemptStore.Tests/HostedAttemptStoreTests.cs | 50b16ae0a17de28799fbf9c8e074512eddb6ddae9552313d8035cb81304d0b85 |
| eng/ext-protection-1/probe_erc_native.py | 478cd874c97330bbf50fffd3876367b6d73b31ffb3c7f481b94eb8d9836b8dbd |
| eng/ext-protection-1/probe_dapr_source.py | 15d892c099059e1f980e3a31b52fbd5036f8c38daa40dcb0ce935700d3a7a9c4 |

## Approval sequence

1. Platform owner confirms the four sources and authorizes the fixture-only repair and regressions.
2. Central maintainer and both owners choose the exact alignment above, including the newly moved Projects links, Folders executable and release-package rows. Keep central ownership of Builds links. Confirm the pre-adoption procedure with the Platform adoption owner. Stop and replan if the route changes.
3. Operator supplies isolated pinned runtimes and separately authorizes the hosted fixture, scoped identities, denial tests and retention.
4. Only after one exact candidate passes all local product, compatibility, package, tuple, native, catalog, live, policy, whole-range message and owned-tree gates, separately authorize publication steps. Require latest successful matching main push attempts for both workflows, their IDs and attempts in a matching published source receipt, artifact digests, a non-draft stable tag newer than v2.34.0 peeled to that SHA and the released-source regression.
5. Maintainer and Projects owner separately approve that exact release, SHA, Builds identity and consumer inputs before any Projects changes. No approval transfers from December. Keep Story 1.18 blocked pending its own requalification, including signed sealed preparation, two native TRX results on one run and verified cleanup. Legacy removal and final measurement remain downstream.

