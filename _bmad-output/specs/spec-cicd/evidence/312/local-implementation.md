# Story 1.312 local implementation evidence

**Decision:** partial qualification only. No registration, adoption, release,
pin update or parked approval change was made. Do not treat this as authorization
to ship or as a passing 45-minute combined nightly run.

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
owner profile activation and requalification process is required. Disposable
rollout and recovery and the complete 45-minute nightly/benchmark budget
remain unqualified. The later shipping checkpoint must obtain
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
The approved Memories pre-adoption procedure lacks exact-input
package/consumer and complete applicable retained runtime evidence, including
the unresolved C1 approval mismatch. The ordinary coverage, Debug/source
and browser passes do not substitute for those publication gates.
