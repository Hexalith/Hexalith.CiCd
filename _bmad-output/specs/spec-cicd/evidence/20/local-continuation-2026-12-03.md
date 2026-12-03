# Story 20 local continuation — 2026-12-03

Retain the local product candidate and staged registration, but do not
publish or register EventStore. The compatible hosted historical toolchain,
complete scanner evidence and maintainer preconditions are not established.
The exact preparation gate also detects a product security-test failure
against tracked source-bound fixture data.
No pushes, workflow dispatches or administration writes were made. No EventStore
nested submodules were initialized.

## Exact inputs

| Input | Commit, tree and relevant blob identities |
| --- | --- |
| CiCd main | `d0a86c4e06680eb4b3c5e4b94f3dfe825e407525`, tree `7a34004877cfa24459120b3cb50ab7bc0a308000`; `builds-version` blob `7a981d6d523b1304cfdd2c2e9affcc109ffaa254`, renderer `8e0959e358376d141183ef0c7f4fd259abf63a11`, validator `f69476ee4b6c1f9b566bec17bdee8fd1689b1579`, scanner `eb469326f2e08701b2cd1176bc57f6e97563d54e` |
| Published Builds v6.13.0 | `46ccf74424acb17366f556aec3222ad2b6c8d99f`, tree `5945a55fa2e572228d6ab8dd0f3cfbe793d444c8`; loader `ca9209362bd78383d6b8ca6d1f391becc5cd5c01`, schema `5a75c8e9aac3b769c581feedfbf9af5c0b9feea3`. Release metadata confirmed stable, published, immutable and authored by GitHub Actions. |
| EventStore fresh main | `79c13be9612f6a85164dd31de79c9e1678add91e`, tree `ed477ac5ac11990e8106eb10fc84072c00160425`; solution `0e6201c2089983ee1bdec644fa27a2bbd69ae3cb`, `global.json` `701104b3d54283ad578b7e1e71aca01d1a59d523`. Its Builds gitlink already selects v6.13.0. |
| EventStore local-only candidate | Branch `story/20-eventstore-current-preparation`, commit `986a3cbbb3e8a929a6c9721921aabcb5b8781724`, tree `213cd1fc9a9235d2120e1deeac986cd5e65665f7`; product hook `8adeac254c150b78fba0b898f2d3557726e9cd27`, CI guide `b4c9f0fea7fd44d8f4fae0f8987298a8a3ecadd0`. |
| Local registration and preparation inputs | [Planned registration](planned-registration.yml) blob `47b0abd76262613945b69d2be750f19b21ffbc7e`, SHA-256 `c34063ac098a9e4f834c8a89a2a67133faa442c88f7cb563ff9547ece7e13229`; preparation plan blob `bc754372f6e204a4c96c49c23dfe95f4e88e7951`, SHA-256 `56a2e145a8755c0bd4c307afc7ac0bc1572fcb2535d79c2ff1c989839d69f3a7`. |

CiCd-agent readbacks used the configured `gh-cicd-agent` profile with no token
overrides. Its account, CiCd main and EventStore main were readable. The
specific `delivered/Hexalith.EventStore` ref returned HTTP 404 after that
successful known-ref read. The live EventStore tracking ref was refreshed
non-recursively. The superproject gitlink, production `setup/`, `rendered/`
and all owned portions of the module remain untouched.

## AD-21 readback and ordered handoff

This refresh supplements the [exact 27 November checklist](ad21-preflight-and-handoff-2026-11-27.md).
The command-local maintainer profile was used only for the following readbacks,
with no ambient token overrides. SHA-256 of the filtered results
`c7da395b7b1552de717ff44b69b338f01c54375f656729d4b5defc6f30f4a574`.

| Independently confirmed today | Required next action |
| --- | --- |
| Two active repository branch rulesets, no inherited or tag ruleset. `14479516` still requires PR/status checks and has two user bypass actors. `26299155` protects the finite Parties release branch. | Maintainer replaces main rules with deletion/non-fast-forward protection and no bypass, retires the finite ruleset when its owner permits, and configures deletion/update protection for `refs/tags/v*` with no bypass. |
| `hexalith-release` absent. | Maintainer creates it for main only and binds EventStore's own Zot push identity. |
| EventStore missing from the organization NuGet user variable and the Actions/Dependabot registry pull pairs, each currently scoped to 11 repositories. | Maintainer adds the module to the listed selections. |
| CiCd App selects all repositories. The Codex connector also selects all with Contents and Workflows write. Cursor selects specific repositories. | Maintainer restricts Codex connector access to explicitly approved repositories and independently confirms Cursor excludes EventStore. |
| Default branch main, secret scanning and push protection enabled, 90-day retention, default CodeQL not configured, Dependabot security updates disabled, zero drafts in the latest 100 releases. Immutability is off and the publish switch is true. | Keep current legacy publishing until cutover, set publishing false during adoption, and turn immutability on after accepted delivery. Re-enable publishing only under explicit maintainer authorization before the CAP-16 nightly run. |

NuGet trusted-publisher and Zot identity/custody readbacks remain unverified
from this session. Cursor's repository selection was not verified. Independent
scoped-App repository access is checked during adoption. The Azure private
runner, approval environment, authority and secret custody provisioning are
post-MVP, as is live Azure execution.

## Product and shared contract disposition

- The local candidate routes actor-admission diagnostics, broker execution
  profile and profile bridge offline suites through the managed product hook.
  It removes only the two pure deferred-work/agent-instruction tests from the
  Contracts suite. Existing managed package, consumer, browser, Azure offline,
  live-sidecar, Kubernetes and broker routes remain. Keep legacy publishing,
  root npm, Husky and legacy-only tooling until accepted adoption.
- The staged plan continues to build once in Release/package mode, with the
  180-minute CI, 60-minute release and 120-minute nightly-hook budgets.
  The CodeQL languages cover C#, Python and the shipped Admin UI JavaScript.
  The legacy CodeQL evidence exclusions and shared hosted analysis runtime
  have not been qualified. Historical skip counts do not establish current
  `failSkips` and per-project minimum-count settings.
- The inherited `test_builds_pin_alignment.py` is mixed. Its Dapr lock,
  binary/hash, archive and package/tool checks are product assertions worth
  retaining. Its real-repo check also asserts the active Builds gitlink and
  Story 3.21 release evidence against v6.13.0. That coincides with this preview
  but will fail a later authorized central bump. Preserve the test during
  preparation. Before activation, separate the fixture integrity checks from
  the legacy pin/evidence assertions so the adopted hook no longer governs
  the centrally owned pin. Keep its legacy stand-alone proof until
  accepted adoption.
- The manual private lane still needs explicit `job=payload-azure`, fresh
  source-bound green CI, exact `authority-sha256`, the designated environment
  and runner, and only the named secrets at the action. Render and loader
  acceptance do not grant Azure authority. Do not preprovision or run it for
  MVP. Preserve applicable Kubernetes/kind and native qualification for
  the on-premises target `192.168.1.30`. No cluster access was performed
  in this local step.
- The current immutable release rejects an additional .NET 10 SDK. The tagged
  published-source consumer chooses `10.0.402` with `latestPatch`; folded
  snapshot runs a net10.0 consumer, and the API compatibility tool also
  targets net10.0. The local verifier now checks the tagged consumer policy
  (10.0.402 or a later stable 10.0.4xx patch) and stable .NET 10
  Core/ASP.NET runtimes separately from the rendered inputs. Before
  activation, obtain a released shared hosted toolchain path and verify it on
  an actual runner. Builds' guard rejects module actions invoking
  `actions/setup-dotnet`. Do not infer hosted support from local runtime presence.
- The refreshed preparation verifier retains the exact Azure-to-offline test
  route, current validated plan, narrow exact paths and commit-by-commit
  ownership checks. The already approved snapshot-specific verifier keeps its
  original independent input fixture. The EventStore exception expires at
  adoption, after which normal `check.py` is obligatory.

## Local results

| Check | Result and verification SHA-256 |
| --- | --- |
| Fresh local stage candidate render and parity, exact v6.13.0 | Pass, six generated files. `hexalith-ci.json` `a9084e2083552bb09e850ff91c52b0987fd7e9011b91d5b03c017086252cb645`, CI `5a6ebb757d065e54dd14dae6b5df731cabb139a50fc9819b41443f2b950828aa`, release `84a147e7bafd55be5bc678cf2121aa0906d508ccd0137588ff04022b7b646d8a`, manual qualification `f29ed2a91d3a0fb63c2b4bbca6849544002a41a6184b6d4dcd038c8b893aa29b`, Dependabot `779a7659ec7c86fb709cb6e77b43cb4ec26c871a96c588df0b0c655e376dec32`, perimeter `344af4ca753fac526476a6602927db34dda1e1c3ef5a98807903100c8a46142c`. |
| Locked `validate.py --scope module` and its nested `check_global.py --scope module` | Pass on disposable committed candidate `fbe227a15fff681b02b8ec948305f15b209acb45` (tree `c31f99991d6fa98e7f19f668d9666df3cd49abb5`). Release and rendered interface checks, online audits of 28 workflows and all nine live-main module checks passed. SHA-256 stdout `4cdc36777d0ddfcaa9f4b368457ed13f71c55f91b4a67d8e012b513953000328`, stderr `39542f68b54bb2f8fad4d5b256221e3b6d0d0c928d9cd36cf5b4d6cad3fa5b2a`. This was module scope, not the full activation gate. |
| Preparation verifier controls on Python 3.12 and 3.14 | 22 pass on each, including exact released loader/schema, historical latest-patch selection, local runtime refusal and refusal of a configured SDK override not installed locally. `b836f0d34126c6f748d75fc55fa2da0e4250fc50997e5fa44dea0128a600e0c9`, `de9f4acabd3bb8a71d3d9f163ed9052b332c84d4dc125d430bd5aa92e6f27899`. |
| CiCd renderer and validator suites | Python 3.12 and 3.14 each pass 54 renderer and 80 validator controls. Renderer SHA-256 `eeabe42a76e7172e33ae80e482f1630a9a7670a0533493bf0ee2d6ad35241087` and `c7c5c82db1b2693934ec7b165a67fe574fefb7e7f07e21a5246087fd9f8a1a9c`. Validator `61da4175758162218958109b853edb12df3dd82004bf3e0955913b854800c7a2` and `5c885f41df2911f41daf344a4e939a62154b8b7f5cc311a6a50e262cb1054f65`. |
| Immutable Builds v6.13.0 contract suites | Each Python version passed 24 config, 55 pipeline, 41 local checker and 28 public API controls. Config SHA-256 `c2bf39c7cf62f0dd432a186247863bf2c09d3e40453cef1dc819321329f4fb0c` and `a11ef31620d740115940410c2a09ab541f8e98785763a24b14709def67a67faf`. Pipeline `22ebcad90a639df37ed56274a13060bc67fe84cf21404af338562d5f46de1715` and `79997352ef3630b300f13ad8384e5c3d42b20ac1ba40d07e2d76f984bc0f221b`. Local checker `5a607f988e1f0ae3c54f79c80e12be061e9498de184075118e9e6cf8db53c876` and `c13e95065352f3275f0f13e282fa3c0debaf0fb55e472bf7a98950dff7879eae`. Public API `71a41a7e91b8b699b612e5b6b294e209c26405b0d2923d56d186344722bb997f` and `c7cab7cbad1b825848bcd702dc4220750f72684b8542706771d9dd89ee662ff4`. |
| Newly routed EventStore product suites | 34 pass (3 diagnostics, 6 broker profile, 25 profile bridge). `d3019476a62864bf66bcd405bd2262b2798eab141af5b868685836634c0af083`. |
| Local tagged consumer SDK selection | EventStore v3.128.2 commit `935c21ac5ebc5e50738ae6ee79dc661acd2fd5a8`, tree `6ed69f339bc8492851fafaa758a6c6ec0e20056e`. Its unchanged `global.json` blob `846f502c2d5c5f468f7875e7aa126688fa40ba0a` (SHA-256 `4ec97d7c7e6bee864d2da2c965f18b94b0bd84e71058427f1f6fa69ee6824652`) selected 10.0.404 on this machine. Current EventStore selected 11.0.100. Neither readback establishes hosted SDK availability. |
| Exact EventStore preparation verifier | **Fail closed.** History/owned bytes/action/audit/commit checks passed and shared Release/package-mode build finished with zero errors and warnings. All 21 classified unit projects ran. Twenty passed, including all 192 Azure offline adapter cases without skips, and Server.Tests failed on the tracked-content test described below. The package and consumer hook was not reached. Log SHA-256 `310cbac53cd419d372ae60977b49d199323faadb92fd7a27e81fa82a958ab667`, report `b98d7c52beb4be838ffc09fdc785ca1fc4911a463ecf8518421ce5bbd201b6b2`. |
| Separate exact-source Azure/payload offline replay | Pass on a fresh shared Release/package-mode build, with its named Azure and manual authority inputs unset. The authority-schema class passed 15, the payload suite passed 1,245, and the invariant case passed 1. Zero failures or skips in any of the three runs. SHA-256 `3367229910fb31e16043276f6469cd18511725e96f0b98d77d9225ccc891e6e7`. This was a focused offline replay, not the blocked full hook, green hosted CI or any live Azure qualification. |
| Current scanner, exact local EventStore candidate | Fail, 25 selected files and 72 discovery errors with no qualified locations. Genuine jscpd 5.4.3 signatures verified. Its pinned-source rejection of `references/Hexalith.Builds` makes discovery incomplete; there are also 13 shell diagnostics in `scripts/run-with-temp.sh` and 14 in folded-snapshot's `run.sh`. Single-module disposable scope, no cross-module or hosted claim. Report SHA-256 `2e58179a9745cf0918622af594d83263c157ad0fcf1132798ac3f5c626583633`. |

Resolve the scanner's executable-source and pinned-source blockers without
weakening policy or breaking signed fixture commitlint provisioning. Rerun
complete qualification before submitting any remaining located Python gaps
for review. Do not add a waiver for the current unlocated diagnostics.
The adopted browser/ordinary integration, on-premises Kubernetes/kind,
live-sidecar and broker lanes were not exercised in this continuation.

### Independent product security gate

The exact pre-adoption unit run also hit
`SecretsProtectionTests.TrackedReusableContent_DoesNotContainUsableSecrets`
in `Server.Tests`. This is the EventStore tracked-content secret test, not the
CiCd duplicate scanner. All 16 path/line hits are unchanged from the fresh
base. Examination used structure and identities without printing values.

| Reported lines | Disposition |
| --- | --- |
| `tools/qualify-dapr-brokers.py:513` | Runtime loopback broker endpoint list, not a credential. Exact active SHA-256 `b7dfe8dd160e5bb8614440b002ea72d0e19d3be1e29c28ecb7a0703c5c52fdf2` matches the v2 runtime lock binding. |
| `tools/tests/test_dapr_kafka_only_qualification.py:411,419,2131,2141,2148` | Test-only loopback endpoint and four negative controls for fake private material. Exact active SHA-256 `1b35efd93758c04ea994336c0872d89a35feddf9e27315a18b6ace0623ec3a43` matches the v2 runtime lock binding. |
| `tools/tests/test_dapr_phase_b_rehearsal.py:594,620,625,655,660` | Test-only refusal templates already interpolate runtime canaries. A cosmetic rewrite would not clear the gate. |
| Archived v1 `tools/tests/test_dapr_kafka_only_qualification.py:269,277,1471,1481,1488` | Historical copies of the loopback and negative controls. The archived blob `3f2f74f2d2bd197cd389625ad305a96732ff7535` has SHA-256 `92158b028ccba57ba99d2da09b6c8fb2af0f2086bfecdbdd75ff2a9c876ed574`, exactly the v1 lock binding. |

Preserve the scanner and both source bindings. Replacing the flagged active
literals alone cannot clear the immutable v1 archive finding. Any remediation
must preserve the historical evidence and be separately qualified with the
fixture owners. This security gate blocks the pre-adoption push.

## Operator sequence after this local step

1. Resolve the product/contract blockers above. Refresh EventStore main
   without recursing, carry forward only approved product changes and rerun
   the refreshed preparation verifier on the exact candidate and selected
   release. Require a zero exit and re-read base, head and adoption state
   immediately before any separately authorized module-agent push. Do not use
   the 27 November SHA or Builds version in place of current readbacks.
2. Follow the [maintainer checklist](ad21-preflight-and-handoff-2026-11-27.md#exact-maintainer-handoff-checklist-ad-21-order)
   for the cutover switch, protection, environment, trust, and scoped grants.
   The readbacks above confirm what still needs to change. Re-read all of
   them after provisioning, using the authorized profile.
3. Only after product actions exist on fresh live main and preconditions
   pass, promote the planned configuration to `setup/Hexalith.EventStore.yml`
   and regenerate `rendered/` against the acceptable release. Commit the
   chosen pin, actual fresh EventStore gitlink, setup and render together.
   Require locked `check_global.py` and `validate.py --scope full` on that
   commit. The CiCd-agent publication and App delivery are separate steps.
4. Read back the accepted `delivered/Hexalith.EventStore` commit, the
   matching adopted perimeter and green CI, including offline Azure and the
   applicable Kubernetes/kind/native routes. Enable immutability and retire
   legacy trust and custody grants immediately after adoption as specified.
   Retire the tool-only npm/Husky assets and remaining legacy-only checks
   using the ordinary successful module `check.py` before any product push.
5. After green adopted CI and authorized release enablement, require
   EventStore's own authenticated CAP-13/CAP-16 rows from a main-branch central
   nightly run started after adoption, scheduled or authorized with
   `qualify-bump: false`. Require eligibility, green CodeQL, verified
   publication or valid `nothing`, qualifying scan evidence, and any
   required post-bump delivery. A disabled or missing release is not a pass.
