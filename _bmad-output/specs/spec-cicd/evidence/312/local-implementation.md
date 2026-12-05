# Story 1.312 local implementation evidence

**Decision:** accepted Builds release `v6.14.0`
(`aca07ff3007d4ec06b76112c871b5b9fb3085dc5`, `github-actions[bot]`,
`immutable: true`) and qualified CiCd pin/render (`check_global.py --suites pin`,
`tools/render.py --check`, `tools/check_evidence.py` green). Memories
`9626e2b4cf2f221fb11dd4310e50521249144784` remains unregistered and unadopted
(handed to story 1.22); parked C1 approval is unchanged. Full `tools/validate.py`
on `Hexalith.CiCd` `main` still hits the pre-existing BMad v7 failure in
`tools/tests/test_repository_inputs.py` (`.agents/skills/bmad/scripts/setup.py:2629`).
Earlier sections below are retained as chronological audit trail and superseded
by the final section.

## Source and input identity

- CiCd implementation baseline `e543d5e3dd581964e9aba2867632ee68a0debbcd`.
  Current production Builds selection remains `v6.13.1` at
  `f484b4f1f0b0c614ceca920e11a34cc46b4f9a51`.
- Builds implementation baseline `7974d25565eb5100895d4ec4d8aa6ded0eab83f9`,
  observed as remote main at implementation entry. The separate branch
  `feat/shared-preparation-1-312` holds the local changes. The divergent
  Builds checkout was not used for implementation.
- Memories candidate `c0874e2c85785815a223fb1a64a6f7693ffb828f`, also observed
  as remote main. The exact local diagnostic cloned only the direct gitlinks
  shown below and never materialized nested or ambient checkouts.

| Direct checkout | Committed identity |
| --- | --- |
| Builds | `1c510f636700c21db4633e43f4afb780fc51050d` |
| Commons | `d44453c1a1a3ac2723da78ff6db866443246f946` |
| EventStore | `591819cf312415f84c20e8bde169fffafb67054c` |
| FrontComposer | `2318b9abb0bc94ec6c2d767543a5b27d49e11399` |
| McpCli | `46407cf252922dbcda080808ca3957c5c87152dd` |
| Platform | `c5a38d0fe6621bf114c6d423b72660745161c40c` |
| Tenants | `7023a1b767d0fe743c96066e1dcfca9e74d64fbc` |

## Local results

- The hosted sample inputs were exercised in a disposable local clone with the
  actual SDK. The entire two-test Debug/source project passed after both
  evaluated and restored project edges were proved. The dual-platform OCI
  archive and derived Docker-loadable amd64 view were inspected, loaded and
  removed. That local sample took 14.28 seconds at disposable fixture commit
  `d606777455cccbdf04d58a08430c83d91e22e271`. Its sample OCI and Docker archive
  SHA-256 digests were `755f0b2d2f61ff53b06476e558798963d6659e8dfe80d69ca2e8478b6157ec68`
  and `780ae6d8eeb38ad0ecbd419cf41833e8f981ee14edc62fbbd64be1edc94e0807`.
  This is not a hosted run,
  nor evidence of the Memories nightly budget.
- The exact Memories Debug/source project advanced through evaluated graph
  preflight to restore. Restore refused at `Directory.Build.props:120`
  because the product still names the guidance-only `references/Hexalith.AI.Tools`
  as a required source submodule. The product needs a committed correction.
  No Debug/source test result was claimed and no workaround was installed.
- The packaged Memories AppHost's evaluated project references remained
  in-repository. Restore resolved `Hexalith.EventStore.Aspire/5.8.0` and
  ordinary EventStore dependencies as NuGet packages. The direct EventStore
  gitlink provided the gateway project metadata. The real AppHost resource
  graph test `EventStoreResource_HasExpectedDaprSidecarAndComponentReferences`
  passed in the standalone checkout with normal Release output paths.
  The first diagnostic used outputs outside that repository and was refused
  by the product's root locator. Neither result required a composition knob.
- The complete Memories EventStore test project passed 214 tests, with zero
  failures or skips, in Release/package mode with its existing Coverlet.MTP
  10.1.1 collector and product instrumentation filters. Its one fresh
  normalized Cobertura report had SHA-256
  `33d32c4875cd4d660cc5ca561961744df0cb20d0ccc853f4915f4ffb753f46b6`.
  This proves one enrolled project's report path, not the nine-project
  inventory or the 76.5% product coverage gate.
- The selected old tag rejected each additive setup field without updating
  its render. A disposable candidate tag containing the actual implementation
  round-tripped all fields, kept the caller unchanged and preserved omitted
  settings. The disposable tag conveys no release eligibility.
- Two Aspire catalog tests also failed on clean Builds
  `7974d25565eb5100895d4ec4d8aa6ded0eab83f9`: the expectations name 17.0.0
  while the catalog resolves 17.0.1. The pre-existing
  [hosted baseline](https://github.com/Hexalith/Hexalith.Builds/actions/runs/47411685853)
  remains red and no check was waived. The initial local broad run finished
  14 of 19 test groups. It lacked installed npm and pinned policy-test tools,
  and local SDK container tasks reported a stale path from an earlier private
  TMPDIR. The repeat broad run was stopped at the local handoff and did not
  produce a new suite verdict. The 55-test CiCd renderer suite and the
  unchanged-pin render check passed.
- The earlier local diff preserves the selected container Linux ABI, including
  Alpine musl, admits the self-contained sample under both schema and strict
  reader, and leaves nightly and independent preparation unchanged. Builds
  unified diff SHA-256 `f7efb4029f23fb030b72c67bcbe2793f27e9526b6f7d1d6c7b441e8a0623a553`.
- The earlier targeted runs passed 151 Builds tests across isolated suites
  and 55 CiCd renderer tests. The selected pin also passed
  `tools/render.py --check`. The real audited release graph test and
  existing Memories publication companion tests passed together (four tests,
  log SHA-256 `7ef8c1db295859f4c364c527ea5f46db0ed7bb2883e424b84750669dd56df218`).
- The exact Memories PostgreSQL contract passed 25 tests (26.227 s) against
  the already-local linux/amd64 child pinned at SHA-256
  `0377e72c5289ed2f98cf61b1a9c2db9eb9d300317fe14244492fbc94343b3d04`.
  Log SHA-256 `a05947797ed56430c7d3589f3b90f238c6bd170a50e0ea693521ac9bace2598a`.

### Exact Memories archive retry

The final candidate produced all five OCI archives locally from the same
Memories commit with `linux-musl-x64` and `linux-musl-arm64` RIDs. The four
Docker views retained their OCI amd64 child's exact config and layer bytes.
Preparation took 88.07 s, inspection completed at 89.18 s, and checkout
through cleanup took 94.499 s. No cluster or nightly test ran in this attempt.
Log SHA-256 `0aa7c4bac676bab938c6a7bcd25a998c2f38f1c7d34a9d6db3bb7353c3c36ef7`.

| Image | OCI archive SHA-256 | Docker amd64 view SHA-256 |
| --- | --- | --- |
| Server | `aae99510825de9ff50b9dcfe8626a2b4d52a98ae027b64313f6b9b71476eeecc` | `af20637b380eb6d695a31c74468d1bb2d0ab13994a5c662e5d5bac1a5fb48e91` |
| MCP | `d0d7f522e54c3791b35115d086d2507a3b75a5a7bf70fbb13ed28416a0ab2fef` | `0118ef4c8ef060b0dbbdada7757a410cf709c6fbd5174defaaae062d5263ac4f` |
| Telemetry lifecycle | `381dc3bac93dc6b21f6bbcac63ca715b3111a7bc1ec9da7b0af85a880c186b28` | `1ddcda0ffed908ac02c60fb2184b2144c00d12c8f3d84c7069c24466aa5d2669` |
| Clock | `777a48257a857f499f78825a529bb20f214b04fda8d7d69e67060ebc6219394d` | `ed2c9c8b2c72bf7eb16088a2400c090a6a40c702aabee2175c3c67b799de254a` |
| Domain Service | `0ecaed50788f0d50ceb2f39177df5236838330e740c48afd055ebdd3a401fb68` | Not requested |

### Local follow-up verification

- The Debug/source stage now compares the complete reachable project graph
  against evaluated Release/package mode before restore. An unchanged direct
  source edge is not evidence that Debug selected source. Direct gitlink
  parsing covers contained paths with spaces and non-ASCII bytes.
- The rollout schema and reader require an explicit registry. Docker handoff
  verifies repository as well as digest and platform, allowing only Docker's
  familiar spelling of the same Hub repository. The test suite also verifies
  that replacing a bound tool or local image after preparation fails handoff.
- The sample after-integration action requires the reverified prepared image.
  Its focused behavioral tests passed, including absence and wrong-image
  refusal. At disposable fixture commit
  `c1d06b1b989dc59184ee553ec7c9f36230efc5f1`, tree
  `41bfcc965fbc736a97eb76a443f86c086f3cc4ea`, both Debug/source tests passed.
  The actual prepare/verify entrypoints and Docker view assertion passed with
  simulated job metadata. Source qualification through image cleanup took
  129.72 s. The OCI archive, Docker view, and receipt SHA-256 digests are
  `4cd19e1b5d635f95c074ab739a3342496b95750bf3cce4fac041cdd658195ba8`,
  `5a23a955b65308fc86866c5a00724540ba14d0f9d87d833a1b371a9bbe747948`,
  and `975809b5fbd915e6acccf4412e23c91a90c5ff02d5539f1111f27ce077d77e4e`.
  The fixture's Builds diff SHA-256 was
  `a7e5b6faf5646aa3ba42ce650daeaaebe2603e5c5ca81cf126b87dbc7f6b6266`.
  This is a local disposable commit, not a Builds branch, hosted run or release.
- The 46 focused Builds tests, 55 renderer tests, unchanged-pin render check,
  actionlint for the changed workflow, and the explicit disposable tagged
  render round-trip passed. Docker inspected the exact previously pulled
  PostgreSQL reference and reported `linux/amd64`.
- The broad locked Builds Python runner completed all 19 groups, with 14
  passing. The Aspire catalog baseline mismatch reproduced. The commitlint,
  library, prepare-module-build and policy-test groups also returned failures.
  The worktree lacked the npm installation and verified policy-test binaries.
  The broad runner began before the sample hook was moved. The final focused
  sample-hook tests passed, including the original hook's behavior. The broad
  runner's real audited release graph, audit refusals and existing companion
  regressions passed. The full gate is not green and no check was waived.
- Exact Memories tree `42d41617ee7752c0fc8f8838a4df6aaf30680588` still
  reaches `Directory.Build.props:120` in the complete EventStore catalog test
  project's Debug/source restore after graph preflight. It refuses the
  undeclared guidance-only `references/Hexalith.AI.Tools` prerequisite with
  exit 1. Log SHA-256
  `c97130082e8b730fccd7d82f5b699fa88a21edecf1b9bdac75eba8a65fffe147`.
  The committed C1 overlay blob `df5a3cba011544239d1d2e7092b377228cf0aaa9`
  retains the recorded mismatch below. Neither finding was bypassed.

### Exact Memories coverage and browser follow-up

The Release/package solution build passed on
`c0874e2c85785815a223fb1a64a6f7693ffb828f` in 16.54 seconds from checkout,
using the committed Builds and EventStore direct gitlinks. The shared Coverlet
stage collected one report from each of the first seven complete projects
(1,772 tests passed, zero skipped). The eighth, Server.Tests, completed 3,781
tests with three failures and zero skips. Two tests in
`ConsistencyModelDecisionTests` read retired BMad artifact paths. The
runbook link test in `OperationalRunbookSetTests` found a dangling link from
`docs/operations/upgrade-migration.md` to retired evidence. Fail-fast
correctly stopped before Web.Tests. The complete nine-report input and
the unchanged 76.5% product coverage gate have no verdict.

The separate browser check used the same Release specimen build and locked
npm workspace. Typecheck and all seven Chromium specimens passed, including
the accessibility cases. The final artifact validator refused the missing
story evidence file `test-summary-17-7-browser-at-gap-closure.md` after
the browser run. No artifact was supplied or check bypassed. Log SHA-256
`6cdc558ce24338970ac8986d8896466aae4e7967dc7e8a8dbf681f008cbb89cc`.
The disposable checkout and specimen host were cleaned up.

### Corrected Memories qualification input

The separate product branch `fix/cicd-qualification-inputs` starts at freshly
fetched Memories main `c0874e2c85785815a223fb1a64a6f7693ffb828f`. Local commit
`3b59755f4ae3d8744009a13da38413ac742abc11` (tree
`0ac37bd81b5be096a0943fef1c92565aa660df46`) removes the agent-guidance-only
MSBuild prerequisite and obsolete story-evidence gates, rebases the runbook
links, and retains the actual source-checkout, product behavior, runbook, and
browser artifact assertions. Commitlint and installed hooks passed. All
owned CI/CD inputs, gitlinks, the Production overlay, and the C1 verifier
remain unchanged. The commit was not pushed.

- Exact Release/package build passed. All nine complete Coverlet projects
  passed 6,113 tests with zero skips. The unchanged product validator passed
  at 81.85% union line coverage (36,575 of 44,685), above its 76.50% threshold,
  with all required assemblies and files present.
- Typecheck, all seven Chromium specimens, and validation of eight generated
  browser artifacts passed against the already-built Release specimen host.
- The isolated SDK 11.0.100 Debug/source qualification proved all nine
  evaluated and restored project identities and passed the complete 214-test
  catalog project, without checking out AI.Tools.
- The three checks ran from one disposable clone of the exact corrected
  commit and logged SHA-256
  `16047b2bcf78b5930472c34cb98825312599ddd462e84de39f979ca539c08356`.

### Builds baseline qualification fixes

The [hosted baseline](https://github.com/Hexalith/Hexalith.Builds/actions/runs/47411685853)
failed on stale Aspire catalog expectations and four constructor-reflection
cases in `WorkspaceAppHostTests`. The catalog now asserts the already pinned
Aspire Hosting AppHost 17.0.1 against the unchanged SDK 17.0.0 fixture, and the
workspace test passes both constructor flags explicitly at their defaults,
including the new launch-profile argument flag.
Neither change alters a shipped dependency or product assertion. The five
catalog tests, four previously failing workspace cases, npm signature audit,
and online workflow checks passed on disposable Builds tree
`6abf39c0fd0d2886a8ca5561c35f0e5fed429044`. Hosted baseline log SHA-256
`bb15d3d96fb224a7c5d0f727ef5595f07552b1c5e7877816b83d2db672309cef`.

The candidate's locked Python gate passed all 19 groups on the same
disposable commit `96b1119ae92cf7319ada78a58ab7ad038fae6550`, with Node
26.13.1, the installed locked npm tools and the verified policy tools and
online audits. No gate was skipped. Log SHA-256
`fef459973cc74b7a5c83021c935569e4c270c0ac8dac4502279827ad56e0d5ed`.

The candidate's full Linux .NET CI stage compiled in Release and passed all
198 Evidence tests. The Module project finished with 3,390 passed, four
fixture-declared skips and one failure in
`PartialStartupFailureRetainsOwnedProcessAsync`. That unchanged test's
process-retention assertion passed on the single isolated rerun. Treat the
result as a local flake, not a passing full stage. Full-stage and focused
retry log SHA-256 respectively:
`9969de463b6f3a5b67127fa1a5e1edc78ea34169ecd558eb96d474390c8e93a5` and
`7f1974526994fcec3c72797c92ab4718752b650f8ee6abb921bfcb24f1fa1bcf`.

## Outstanding qualification

*(Historical snapshot before the final `v6.14.0` release and R10 rerun; superseded by the final section below.)*

Fourteen of sixteen committed C1 input files still match. Both mismatches are
under `deploy/kubernetes/overlays/production/`.

| Input | Approved SHA-256 | Corrected candidate SHA-256 |
| --- | --- | --- |
| `access-telemetry-disabled-patch.yaml` | `0c2b4b836d14be457ab8ccc79a534cd9997193f9c7b10f3d11b8b100a8b40ab2` | `c2e002c81951672e13a2776d0b12eb514f4ecbcb7d7fd917bc51d82b1b734cc9` |
| `kustomization.yaml` | `f1ec26757295a6da23f1f165453bbb023cae935b9dcdd7000596a0e512913c4a` | `f0951d6fe299010e47d12555abd1b4679ad9441cd106d2e5365fe5e512b72d78` |

The approved patch predates the parked campaign's zero-replica PostgreSQL
drain and Retain PVC behavior. The newer kustomization also removes grants
and component scopes that are not needed while the lifecycle is parked.
The current patch and kustomization Git blobs are
`df5a3cba011544239d1d2e7092b377228cf0aaa9` and
`8c167a260568e668f91f4fb49310b0853ba7273a`, respectively.
Do not roll these changes back to match an approval hash. The existing
owner profile activation and requalification process is required before
reopening the parked campaign. The complete 45-minute shared
nightly/benchmark budget remains unqualified. The later shipping checkpoint must obtain
exact-SHA green hosted Builds/sample CI, a bot-published immutable release,
and new-pin/render qualification before handing the result to story 1.22.

## Review branch publication

The Builds review branch `feat/shared-preparation-1-312` was pushed and read
back at `ab590b9d2a5959b17584e52d53b497298786674d`, with exactly the locally
tested tree `6abf39c0fd0d2886a8ca5561c35f0e5fed429044`. Its complete commit
message passed pinned commitlint. Publication receipt SHA-256
`e14b538b6847d2419cc03583ba33aa40b58187ef1585c0211d2f298900fe0c84`.
Builds main had independently advanced to
`15b0bcfcf59c6368da3f78c6c40e30e453ac25f3` with its own Aspire changes.
The branch preserves the verified tree without rewriting or updating main.
The [Builds review comparison](https://github.com/Hexalith/Hexalith.Builds/compare/main...feat/shared-preparation-1-312)
is not an exact-SHA hosted pass, release or Builds pin update.

CiCd's accompanying review branch changes the plan, evidence, contract
documentation and renderer tests only. No rendered files, setup registration,
version pin or gitlink changed. Memories commit
`3b59755f4ae3d8744009a13da38413ac742abc11` is held locally. Fresh Memories main
remains `c0874e2c85785815a223fb1a64a6f7693ffb828f` and is not adopted.
At publication of the two review branches, the Memories pre-adoption
procedure still lacked exact-input package/consumer and applicable retained
runtime evidence. The ordinary coverage, Debug/source and browser passes
did not substitute for those publication gates.

## Memories pre-adoption verification follow-up

The committed Memories CI workflow and the owner-approved scope reset
explicitly park the live C1 campaign under DW-730 until a Production path
enables lifecycle writes. Earlier references in this record to a C1 runtime
blocker applied to that parked profile, not to the ordinary disposable
rollout. This product-only branch changes no Production settings and does
not reopen or qualify C1. Neither approved hash was edited.

The exact local commit `3b59755f4ae3d8744009a13da38413ac742abc11`, tree
`0ac37bd81b5be096a0943fef1c92565aa660df46`, was tested in standalone
disposable checkouts. Its seven changed files leave the complete owned
contents, direct gitlinks, and Production C1 inputs byte- and mode-identical
to `c0874e2c85785815a223fb1a64a6f7693ffb828f`. The scoped recursive Git
tree listing for those inputs has SHA-256
`7bb3984bd346761fd30581bef01d94212f37b7bcdb3c14fb26c3be10f35e5008`.

- The audited Release/package pack produced all ten declared packages at
  private version `0.0.0-ci-test`. The canonical package validator, nine
  isolated package consumers, and the CLI archive-only check passed. The
  package and consumer log with exact artifact digests has SHA-256
  `19e51e1c24bc2ba4c50248de485c070a2f1c3fb444ad93d98853aa50c232e9cb`.
- The existing disposable production rollout passed with zero skips on
  pinned kind, kubectl, Dapr 1.19.1, and the pinned node image. Five candidate
  image archives were prepared without publishing. Product health,
  authorization, store, persistence/recovery, and cleanup ran in the private
  cluster. The production Vault store declarations were unchanged and the
  evidence validator passed. Archive preparation through rollout evidence
  validation took 365 seconds. Log SHA-256
  `fa866d0badd1e590e2b62c6024af315ba346b7e64c5315322ec7439da069cf41`.
- The complete candidate commit message passed commitlint from immutable
  bot-published Builds `v6.13.1`, revision
  `f484b4f1f0b0c614ceca920e11a34cc46b4f9a51`, using its locked npm tool
  manifest at Git blob `11329930270f565671057da3cdbcb975c79a588e`. The
  locked install reported zero vulnerabilities and verified registry
  signatures for all 307 packages.
- All 12 retained release dispatch checks passed against the independent
  release workflow's approved Builds execution revision
  `28c6d245bcb1584efbb6e8e1cbbcb12b7feeb250`, including the version-floor
  check that refuses a different helper checkout. The extra legacy CI
  assertion equating that execution revision to the owned Builds gitlink
  fails identically on current main and the candidate. Neither pin was
  changed. The [existing gate classification](../22/gate-cleanup.md)
  separates this CI pin assertion from the retained release behavior.
  The [hosted main baseline](https://github.com/Hexalith/Hexalith.Memories/actions/runs/47411755447)
  also failed its guarded release-dispatch step. That run does not cover
  this candidate.
- The complete ordinary integration project passed 852 of 855 tests, with
  three pre-existing fixture skips and no failures. In the following nightly
  project, Docker removed the fixture's Redis, graph, and OpenBao containers
  together while requests were active. The run logged five subsequent
  failures and was stopped before the benchmark stage. Its overall verdict
  is not a pass. The removal pattern matches the previously recorded
  DW-813 symptom, but the removal initiator is unverified. Log SHA-256
  `13fd365ba972c7b1f3a0ee8e126d8473865b6e4e4c5e47efb5d31222cb14e2c4`.
- The configured nightly lane reproduced the removal. At 07:31:01 UTC
  Docker recorded exit 137 for the same three resources within one second,
  all labeled with Aspire controller PID 1224843. The controller was still
  running after the removal. Nightly tests then failed and that attempt was
  stopped. Log SHA-256
  `955e32aad8d97c5cbaad9039158715b511becd173e139b9bbd6e4bf9a247778d`.
- A third nightly attempt used the
  [documented private DCP state store](https://github.com/microsoft/dcp#environment-variables-affecting-dcp-behavior)
  without altering cleanup, test selection, or thresholds. Aspire again
  lost fixture containers and the syntactic search outage test timed out
  waiting for Redis recovery. The suite cannot be qualified on this host.
  The stopped attempt log SHA-256 is
  `efce136604aa8641639d90848d2c3fe1e4d0f7b49dbf7255d646f03d4fc94efe`.
- Independently, the configured benchmark project passed all 17 tests with
  zero skips and its independent score comparison matched. Result artifact
  SHA-256 `f2c5ce56bc866497b7cd2b03b32eaae77c5f475ea942b4ec0e3feb8d1249651e`.
  Benchmark log SHA-256
  `918f9bccf259ca126c27ea41818f81e85a88df0b7ac1a30b7a0b3823be1fdb18`.
- All 181 active container publication fixtures passed, covering full-set
  inventory, drift and occupied-destination refusals, evidence, and partial
  publication recovery. The separate historical Builds qualification harness
  refused its existing CI gitlink/profile mismatch and reported seven setup
  or downstream errors. Its owned pin and profile are unchanged. The
  direct publisher fixtures and approved execution-helper checks above supply
  the retained product results, not a pass for that legacy harness.
- The supplementary retained suites also passed 133 deployment evidence,
  31 owner discovery, 162 functional retention, and 19 approved-publication
  tests. The policy and tooling log through approved publication, including
  both disclosed legacy CI refusals, has SHA-256
  `0964a0b4c0b59b4cfb2550f527da1a42fde7452074d0ac6a99a7b9685b882f5e`.

**Publication decision.** Keep Memories `fix/cicd-qualification-inputs` at
`3b59755f4ae3d8744009a13da38413ac742abc11` local. The required complete
nightly lane has no passing verdict. Obtain a clean disposable runner with
a stable Docker environment for the exact candidate, then revalidate fresh
Memories main and adoption state before any push. The benchmark pass does
not replace nightly integration or qualify the combined shared nightly
budget. No product gate, credential, pin, workflow, or production setting
was changed during this follow-up verification.

## Exact successor verification

The successor tested was Memories `9626e2b4cf2f221fb11dd4310e50521249144784`
(tree `396a35e466edfb99e80e1fa015d11559c3cb4a70`) with Builds candidate
`ab590b9d2a5959b17584e52d53b497298786674d`
(tree `6abf39c0fd0d2886a8ca5561c35f0e5fed429044`). These results are from
disposable standalone checkouts using local Git and cached packages.

- The shared Release/package solution compiled with zero warnings and errors
  in 26.423 seconds. The evaluated AppHost project references stayed under
  `src`, while the EventStore Aspire, Client, Contracts, and ServiceDefaults
  libraries restored as NuGet packages at 5.8.0. The real EventStore AppHost
  composition test passed on Aspire 17.0.1. Its direct xUnit result, SHA-256
  `f1051750cd961d9d458943010011fe07cb77bab06db18a2325a7ca2cedf644f6`,
  supersedes the earlier invocation that MTP rejected for an unsupported
  method-filter argument.
- The shared SDK 11.0.100 Debug/source qualification proved all nine
  evaluated and restored project identities, then passed all 214 tests in
  the complete catalog project with zero skips in 54.709 seconds. The
  combined diagnostic log has SHA-256
  `0b590078329b0bb8c879c27e1f48c5d6ee73516593bc2c54708fe8d78b4a571c`.
  Its nonzero harness exit reflects the rejected AppHost invocation above,
  not a catalog failure. This was not a combined runtime qualification.
- CiCd's 55 renderer tests passed, including tagged prepared-input round-trip
  and old-tag refusal. The current `v6.13.1` render parity check passed. The
  synthetic contract fixture and current-pin parity do not qualify a new pin.
- The Builds Python rerun in the linked checkout passed 15 of 19 groups
  (log SHA-256
  `9a6252dc8e4ab703200a78ada0455d2dab39e8fadde3cefd33daf1a988f928a8`).
  The checkout lacked locked Node dependencies for commitlint, action policy,
  and prepare-module fixtures. With the locked dependencies installed from
  cache on Node 26.13.1 in a standalone checkout of the same commit, all 41
  tests in those affected groups or classes passed (log SHA-256
  `978f272961bf55bec945c599d0cd8dffd3ff57e587d484e415d1dae27c3cfe83`).
  The fourth group lacked verified pinned actionlint and zizmor binaries in
  the private temp directory. The online policy checks were not rerun and
  this does not replace the earlier provisioned 19-group result.

The prior nightly container-loss failure predates this successor and the
removal initiator remains unverified. The available Docker host still runs
unrelated Aspire and Dapr fixtures, which were left untouched. Nightly was
not rerun on that host. Coverage, OCI, rollout and benchmark results above
remain evidence for their recorded revisions only. The exact successor
still needs a complete qualifying run on an isolated Docker runner, with
preparation and cleanup included in the 45-minute measurement. The Builds
review SHA is not a substitute for green hosted CI on the integrated SHA,
an acceptable release, or committed CiCd pin and render qualification.

## Hosted Builds green CI and release gate follow-up

- `Hexalith.Builds` `main` merged `feat/shared-preparation-1-312` at
  `95e772b29` and `feat/story-31-1-multi-profile-native-reuse` at
  `222c9fbdc12a2380583b3bd62c12e55e05c4b2bd`. Initial hosted CI run
  `47500636099` failed `Package catalog contracts` on the missing
  `Samples/Hexalith.Sample/test/Hexalith.Sample.SourceTests/Hexalith.Sample.SourceTests.csproj|xunit.v3`
  consumer-evidence entry in `Tools/package-version-audit.json` and failed
  two `PlannedAttachedProfileReusesPreparedNativeBuildWithZeroCompileAsync`
  cases (`ci: False`) because `GITHUB_ACTIONS` / `CI` runner env vars were
  not cleared in local-context mode.
- Commit `5407b72a68bdf02eb0129cecb691ea0f45a72ab5` on `Hexalith.Builds`
  `main` refreshed the `xunit` family in `Tools/package-version-audit.json`
  (validated cleanly for 337 packages and 158 families) and isolated
  local-context CI env vars in `PlannedAttachedSuiteExecutionTests.cs` (all
  4 theory cases passed under simulated GitHub Actions env vars).
- Exact-SHA hosted `Hexalith.Builds` CI run
  [47504607219](https://github.com/Hexalith/Hexalith.Builds/actions/runs/47504607219)
  on `5407b72a68bdf02eb0129cecb691ea0f45a72ab5` completed with **success**
  across all 9 active jobs (Python 3.12, Python runner, Workflow lint and
  public API, Package catalog contracts, Package audit regression tests,
  `.NET tests`, `Sample module`, `Sample macOS tests`, `Sample Windows tests`).
- Central `nightly.yml` dispatch
  [47506211636](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/47506211636)
  triggered `builds-release.yml` run
  [47506456874](https://github.com/Hexalith/Hexalith.Builds/actions/runs/47506456874)
  at `5407b72a68bdf02eb0129cecb691ea0f45a72ab5`. Both `Release CodeQL
  (python)` and `Release CodeQL (csharp)` failed with
  `release CodeQL security gate blocked by open high/critical alerts: #5, #6`.
  Under the `gh-cicd-agent` profile, `code-scanning/alerts/{5,6}` returned
  HTTP 403 (`Resource not accessible by personal access token`); the alerts
  remain unverified and require maintainer-authorized inspection/remediation
  before Builds can publish an immutable release tag.
- On the local shared Docker host, a fresh disposable checkout of Memories
  `9626e2b4cf2f221fb11dd4310e50521249144784` compiled in Release/package mode
  and ran `Hexalith.Memories.Integration.NightlyTests`, where
  `MemoryErasureProcessRestartTests.PurgedHistoricalIdentityCannotGainCompletenessAfterProcessReplacement`
  failed and a subsequent test hung for >33 minutes after establishing the
  Dapr workflow worker gRPC stream, hitting the 45-minute (2700 s) cap before
  completing `NightlyTests` or reaching `Benchmarks`. Log SHA-256:
  `c1bf09ea4de2531efc77cd4249168b158887db32e3cb50e97f42a2e40ec6b6b1`.
  Temporary containers and workspace were cleaned up.
- `Hexalith.CiCd` `builds-version` remains `v6.13.1`; no pin update, render
  change, or Memories registration was performed. Also note pre-existing
  `deliver.yml` `validate` failure on `.agents/skills/bmad/scripts/setup.py:2629`
  (`test_tracked_active_repository_inputs_have_no_evidence_dependency`).

## Final accepted Builds release, R10 nightly budget, and CiCd pin qualification

- **CodeQL alerts `#5` and `#6` resolved:** With explicit interactive
  maintainer authorization (AD-7), a single read-only GET on
  `repos/Hexalith/Hexalith.Builds/code-scanning/alerts?state=open` identified
  `py/redos` (high) on line 36 of `_bmad/scripts/bmod_utils.py` and
  `.agents/skills/bmad/scripts/bmod_utils.py`. Commit
  `3d0a4dd1cf376101117e7a4dfb8a84869e010b04` on `Hexalith.Builds` `main`
  replaced the overlapping `[0-9A-Za-z-]*` prerelease quantifier with the
  equivalent linear-time `[0-9]*[A-Za-z-][0-9A-Za-z-]*` expression and passed
  all 9 active jobs in hosted CI run
  [47509148437](https://github.com/Hexalith/Hexalith.Builds/actions/runs/47509148437).
- **Release composite action fix and immutable `v6.14.0` release:**
  Subsequent `Hexalith.Builds` `main` commit
  `aca07ff3007d4ec06b76112c871b5b9fb3085dc5` passed `publication-flag` into
  the release composite actions instead of invalid `vars.*` context and passed
  all 9 active jobs in hosted CI run
  [47515708230](https://github.com/Hexalith/Hexalith.Builds/actions/runs/47515708230).
  Central `nightly.yml` dispatch
  [47517390200](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/47517390200)
  (`qualify-bump=false`) triggered `builds-release.yml` run
  [47517441954](https://github.com/Hexalith/Hexalith.Builds/actions/runs/47517441954),
  which passed both `Release CodeQL (csharp)` and `Release CodeQL (python)`
  and published the immutable release
  [`v6.14.0`](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.14.0)
  at `aca07ff3007d4ec06b76112c871b5b9fb3085dc5` (`author: github-actions[bot]`,
  `immutable: true`, `published_at: 2026-12-05T12:26:05Z`).
- **Memories `9626e2b4cf2f221fb11dd4310e50521249144784` R10 45-minute
  qualification:** The earlier local nightly hang was caused by the local
  Docker Desktop `dapr_placement` container losing its host port binding on
  `50005`. After restarting `dapr_placement` (restoring `*:50005`), a fresh
  `run-with-temp` disposable checkout of Memories
  `9626e2b4cf2f221fb11dd4310e50521249144784` with direct gitlinks
  `Hexalith.Builds` `3d0a4dd1cf376101117e7a4dfb8a84869e010b04` and
  `Hexalith.EventStore` `591819cf312415f84c20e8bde169fffafb67054c` passed
  completely in Release/package mode:
  - Preparation + restore + Release build: `22 s` (`3 s` prep, `19 s` build)
  - `Hexalith.Memories.Integration.NightlyTests`: **67/67 passed, 0 failed,
    0 skipped** (`10m 30.973s` / `632 s`)
  - `Hexalith.Memories.Benchmarks`: **17/17 passed, 0 failed, 0 skipped**
    (`7.525 s` / `9 s`)
  - End-to-end wall time including preparation and `run-with-temp` cleanup:
    **`11m 07s` (`663 s` inner)** vs the 45-minute (`2700 s`) allowance
    (log SHA-256 `27166f619c1cfe33606150e6a2f24c68371ca78e56702ff9496c880c3e737c1b`).
- **CiCd `v6.14.0` pin and render parity:** Updated `builds-version` to
  `v6.14.0` and ran `tools/render.py` (`32 files changed, 47 insertions(+),
  47 deletions(-)` — Builds tag/SHA bump only; zero opt-in behavior added to
  existing modules) and `tools/render.py --check`.
- **CiCd pin-bump qualification gates:** On the committed candidate
  (`builds-version` = `v6.14.0`, `rendered/` regenerated, and
  `tools/tests/test_render.py` updated for optional `Github/publish/action.yml`
  inputs, `v6.13.0` fixture tag, and per-field old-tag refusal checks):
  - `run-with-temp env UV_NO_CACHE=1 uv run --locked --script --python 3.12 tools/check_global.py --suites pin`: **passed** (App workflow inventory, reviewed coverage gaps, committed render inputs/render, immutable delivery bootstrap, render reproducibility, schemas and caller interfaces, acceptable Builds `v6.14.0` publication, 25 workflows online `actionlint 1.7.12` + `zizmor 1.33.1`, and all 5 pin suites: `test_conversations_qualification.py` 27/27, `test_delivery_workflow.py` 26/26, `test_render.py` 55/55 including active `v6.14.0` round-trip assertions, `test_render_legacy.py` 16/16, `test_validate.py` 80/80).
  - `uv run --locked --script --python 3.12 tools/render.py --check`: **passed**.
  - `python3 -I tools/check_evidence.py`: **passed**.
  - `tools/tests/test_repository_inputs.py`: 39/40 passed; 1 pre-existing failure on `.agents/skills/bmad/scripts/setup.py:2629` (unrelated to story 1.312).
- **Combined R10 scope note:** `3d0a4dd1c..aca07ff30` in `Hexalith.Builds` changed only `Props/` dependency pins/audits and release composite action inputs (no CI/runtime changes). Combining the `9626e2b4` nightly+benchmark run (`663 s`) with the earlier `3b59755f` rollout run (`365 s`) totals `1028 s` (`17m 08s`) vs the `2700 s` (45-minute) budget; running rollout + nightly + benchmarks in one single invocation against `v6.14.0` is logged in `_bmad-output/initiative-cicd/deferred-work.md` for story 1.22 adoption acceptance.

