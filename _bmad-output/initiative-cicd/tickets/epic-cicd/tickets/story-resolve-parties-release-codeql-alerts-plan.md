---
title: Resolve Parties release CodeQL alerts
type: bugfix
ticket: 313
created: '2026-12-15'
status: in-review
baseline_revision: '519c0d1df12ca8f4b2a074df11ea564b5a472657'
route: full
route_source: auto
risk: high
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - _bmad-output/specs/spec-cicd/evidence/21/hosted-attempt-2026-12-14.md
  - _bmad-output/specs/spec-cicd/evidence/21/parties-codeql-triage.md
  - docs/nightly.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** R13, R14

Four high-severity alerts blocked Parties release attempt 1 at `1321dece3d5432d94911df7142e432ba2dd53507`. Match each alert to its original instance, correct confirmed defects and prove clearance on the subsequent Nightly dispatch.

The maintainer authorized a one-time read-only lookup. The resulting evidence identifies a Redis credential alert, two SemVer regex alerts and a server TLS protocol alert. Use source fixes for all four.

## Boundaries & Constraints

- **Always** preserve the owned release caller, Python and C# query scope, severity thresholds and fail-closed gate behavior. Only the maintainer may dismiss an alert after reviewing its specific evidence and recording a dated decision.
- **Never** expand into story 1.314, which handles duplicate-scan discovery, or treat a green Parties CI run as an acceptance verdict for the release.

## I/O & Edge-Case Matrix

| ID | Input or condition | Expected behavior |
|---|---|---|
| R13 | When triage starts for alerts #1–#4 | Record the alert URL, rule, exact source location, original commit and blob, category or instance, and disposition individually. Keep unverified alerts open. |
| R14 | When the Redis qualification runs | Use a per-run credential through a fixture secret store and a private provisioning channel. The loopback Redis ACL denies and recovers access as before, the fixture cleans up, and argv, retained configs, logs and receipts contain no credential values. |
| R14 | When either BMAD entry point parses a version | Preserve accepted syntax, invalid input handling and ordering results. Validate long malformed inputs within a bounded check using the corrected parser only. |
| R14 | When the HTTPS fixture connects | Require TLS 1.2 or newer at the server. Accept the trusted ephemeral fixture identity and reject an untrusted certificate or mismatched hostname. |
| R14 | When a false positive is proposed | Submit the exact query trace, input provenance, trust boundary and targeted proof before any maintainer dismissal. Record the review date, decision and evidence link. |

</frozen-after-approval>

## Code Map

Paths below are relative to the Parties repository unless marked as BMAD upstream. See the [authenticated triage](../../../../specs/spec-cicd/evidence/21/parties-codeql-triage.md) for rule IDs and source identities.

- Use the isolated sibling checkout `../parties-story-1-313` and canonical upstream checkout `../bmad-method-story-1-313`. Preserve the source checkouts and CiCd's unrelated Tenants plan edit. This build stage prepares and verifies local changes.

- `_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py` provisions a per-run Redis user and executes the real C# ACL denial and recovery check. Reuse its ownership, timeout and cleanup machinery and its adjacent `test_inventory_runtime.py`. `tests/README.md` records the SDK qualification.
- BMAD upstream `skills/core-tools/bmad/scripts/bmod_utils.py` is the canonical SemVer source at `c978bf8542c3f13f734dc70356266d40514c3a94`. Parties `.agents/skills/bmad/scripts/bmod_utils.py` and `_bmad/scripts/bmod_utils.py` have the same baseline blob `0e0f4afe7376660b80dea78be90de6067b3510f9`. Trace `setup.py`, `validate_manifests.py`, `stamp_release.py` and runtime `setup_check.py` for their validation, metadata and ordering requirements.
- `tests/Hexalith.Parties.Ci.Tests/release_artifact_cases.py` issues a local certificate and sets process-wide `SSL_CERT_FILE`. `scripts/verify-release-publication.py` uses `Downloader` with `HTTPSConnection` and passes the host during TLS setup. `ReleaseArtifactVerificationTests.cs` enrolls the existing HTTPS cases.

## Tasks & Acceptance

- [x] `_bmad-output/specs/spec-cicd/evidence/21/parties-codeql-triage.md` — Match all four authenticated instances to attempt 1's source objects and record proposed dispositions.
- [x] `skills/core-tools/bmad/scripts/bmod_utils.py` and the two Parties copies — Fix confirmed parser findings first in a local canonical checkout at the locked revision, test upstream callers, then sync the materialized files. Record canonical provenance and identical copy digests.
- [x] `inventory-runtime.py` and `test_inventory_runtime.py` — Provision Redis credentials via stdin and resolve them in Dapr through a prefixed fixture child environment secret store. Keep the ACL scenario and qualify it against the current `net11.0` SDK test binary.
- [x] `release_artifact_cases.py`, `verify-release-publication.py` and `ReleaseArtifactVerificationTests.cs` — Set a TLS 1.2 floor on the fixture server, bind trust to the fixture client and exercise positive and negative certificate cases through the downloader.
- [x] [Parties PR #82](https://github.com/Hexalith/Hexalith.Parties/pull/82) — Record the maintainer merge and verify its tree matches the locally qualified candidate.
- [x] Builds `Github/lib/ci_pipeline.py` — Replay the audited Release build and native receipt producer from Parties `f8a4508c09ee55561f71b8a96ef53634154522c5`, with Builds `v6.19.1` and Platform `v2.23.0`.
- [x] Platform `src/Hexalith.Platform.Composition/PlatformApplicationGraph.cs` — Validate the public Phase B method's declaration list before resolving the workload graph.
- [x] [Platform PR #87](https://github.com/Hexalith/Hexalith.Platform/pull/87) — Publish the source fix with exact revisions and local verification digests.
- [x] Parties `scripts/prepare-native-admin-ui-artifact.py` — Reproduce the Stage 2 rejection at the freshly fetched Parties main with Builds `v6.20.0` selecting EventStore `7.1.0`.
- [x] Parties `scripts/prepare-native-admin-ui-artifact.py`, `Directory.Build.targets`, and the existing native UI, runtime capability and transport checks — Qualify the exact `7.1.0` cohort, preserving previous cohorts and the artifact's official archive and source-provenance checks. Run the standalone Builds pre-push check on the candidate commit.
- [x] Parties `.config/dotnet-tools.json` — Reproduce the hosted receipt producer's `HXW009` refusal, then align the module CLI with delivered Builds `v6.20.0`.
- [x] Parties `tests/Hexalith.Parties.Tests/Gateway/EventStoreGatewayRoutingTests.cs` — Resolve the packaged status controller with the SDK's preferred constructor in the existing protocol fixture.
- [ ] Parties product branch `fix/parties-eventstore-7-1-native-admin-ui` — Publish the verified branch and open a PR. Merge after hosted PR CI passes, then verify CI at the resulting main SHA.
- [ ] Builds `Github/lib/ci_pipeline.py` — Replay receipt sealing with the patched Platform source selected by a disposable gitlink and candidate tag. Retain the Parties product files, Builds `v6.19.1`, manifests, restore audit, and receipt validation for this historical replay.
- [ ] Platform `eng/tuple-source-preparation.md` and CiCd `docs/nightly.md` — Authenticate the rollout tuple at Builds `v6.20.0`, qualify the Platform release, and verify Parties consumes it with the normally delivered Builds release. Bind green Parties main CI and fresh Nightly dispatch to the same Parties commit.
- [ ] [Parties main CI](https://github.com/Hexalith/Hexalith.Parties/actions/runs/50012550624) — Confirm green hosted CI for the merged remediation.
- [ ] `docs/nightly.md` — Follow the release runbook once targeted checks, required maintainer dispositions, pre-push check and hosted CI pass. Record the exact fix revision, dispatch SHA, analysis categories, run attempts and outcomes in the story evidence.

**Acceptance Criteria**

- **R14** If the trace confirms a defect, the corresponding source fix shall pass its targeted checks and clear that finding in release analysis at the dispatched commit.
- **R13** When the follow-up reaches Nightly, Parties hosted CI shall be green for the candidate and any proposed false-positive disposition shall have maintainer evidence.
- **R14** When the subsequent release analyzes the dispatched commit, each language shall upload analysis, pass its processed-alert check and report zero open high or critical blocking alerts.

## Implementation Notes

- Canonical BMAD base `c978bf8542c3f13f734dc70356266d40514c3a94` supplied source blob `0e0f4afe7376660b80dea78be90de6067b3510f9`. The replacement validates SemVer segments without a regex. Installer tag checks validate syntax, release stamping continues to reject build metadata and `-dev`, and runtime comparison preserves precedence. The canonical source and both Parties copies now hash to Git blob `c83335664cd1e1150096bdc6eefeb7d1c4a46ace` and SHA-256 `39ee709cdf17a71e851c90094ff39af8156208b35dc9ca71ca3636e6b32750dd`. The installed `setup.py` and `validate_manifests.py` use the same canonical changes.
- All 383 upstream tests passed with `run-with-temp env PYTHONPATH=tools/tests uv run --frozen python -B -m unittest discover -s tests/core-tools/bmad` under locked Python 3.11.15. Direct system Python 3.14 needed the test helper path and failed the unreadable-path test on both the patch and the locked baseline. Baseline log SHA-256 `2a6651497407cc99a41afd2c83c7004d6b942bd844aa49352d2e586a7399f338`. Upstream quality checks passed after installing the locked docs-site dependencies in a disposable checkout. Unittest log SHA-256 `a8b337ef880bbec80a5b3d821cee2043343930519180004e82101fef0194db4e`. Quality log SHA-256 `eed0ff04e8d1e1ef55839c2d58d34af67da36b07a812a4b17c87c2e7815dad09`. Tests of grammar, ordering and bounded malformed-input validation passed for both installed copies. The runtime renderer reported the expected setup result for an outdated dependency and accepted the matching `-next` dependency. Parties SemVer and renderer log SHA-256 `ebf33a62746ea93ef7875b8c8e9b4148dc19ea7ed6cdb18c917837c130d61476`.
- Redis ACL changes take the generated credential over stdin. Dapr loads it from a prefixed child environment via secret references, and the runner redacts fixture credentials from its retained SDK test output. The nine adjacent unit tests passed. Log SHA-256 `3d8fa9c63561676398ec279d3c7164583090a5c40b14ee35aab484a65bc876e0`. The current `net11.0` SDK case lives in `Hexalith.Parties.Runtime.IntegrationTests`. The runner selects that fully qualified case, fails on skips and requires the repair grant. The focused run passed one test with Redis 7.4.12 and Dapr 1.19.3, with loopback binding, authenticated nondefault ACL user, denial and repair, sentinel absence and cleanup verified. Sanitized receipt SHA-256 `4cbda9b9a4157103098fbe45a08e71e39f05df7e3e45fe64b0123882f8b48156`.
- The loopback HTTPS fixture requires TLS 1.2 or newer. The existing downgrade and uppercase-scheme cases and the explicit trusted, untrusted and hostname-mismatch cases passed through the downloader with Builds `acefd8f54695ad722e0a339881a90906c9dc173d`. Both negative cases reported certificate verification failures before any HTTP request reached the server. Log SHA-256 `332645409f627343f36567e0a60cb0dd8d076892f32acfe7d43ce05528128608`.
- Disposable Parties verification candidate `3c07c7075df249714df45a4f89c665490044bd8e`, tree `559bf69b5d3a4f4ccdc20102e2d9c77862ff191e`, parent `1321dece3d5432d94911df7142e432ba2dd53507`, passed pinned commitlint and the standalone Builds pre-push check. The Release build and all 16 unit projects passed with 6,587 successes, one skip and zero failures. The live Redis rerun also passed on this candidate using the `net11.0` SDK test binary with SHA-256 `35a4e069ef373b68f0fb6f0a4b8e8cc5a6bce53eeab19ded1ec7ce0c37cd151a`. Combined check log SHA-256 `2f71b78e64b5026e4d8cea6d28c7c7f92df62594e0515469c49ab89e6a743ad1`. Hosted CI and Nightly release gate results are pending a published candidate.
- After review, Parties commit `8e85e5cf3949b187fd723c47cf13770fddcdf33d`, tree `dd570c0d927cb0633d3ef2f36776e7fcd2f92709`, supersedes the disposable candidate. The same 16 projects passed with 6,587 successes, one skip and zero failures. All 10 Redis driver tests, the live Redis and Dapr run, and all five HTTPS fixture cases passed. Combined check log SHA-256 `394c1f66cbb9658f47e88e12ea3efb9fa11eff2c24bb89c200a8796bc557e286`. The canonical BMAD change is local commit `6a14d73beddb6a39cb2df8f709c760771f328f98`, tree `9f7911850cf84564b34133b1db01643eede20e44`. Both code commits are local. Hosted CI and release acceptance remain open.

## Plan Change Log

- 2026-12-16 — [Parties PR #82](https://github.com/Hexalith/Hexalith.Parties/pull/82) reapplies the exact reviewed diff from `8e85e5cf3949b187fd723c47cf13770fddcdf33d` on freshly fetched `main` at `592428d19e89a236cc3b43cec85557b95ab44fb3`. GitHub confirmed PR head `8cbce43157fa5c3f01a5308580834c8e273b6664`, tree `029f7dbb00910c36bd2dc0c98c21e025c297437c`. The standalone Builds check passed with Builds `v6.19.1` at `bfa7787108f7abf82c518681b70740e893147e99`. The Release build and all 16 unit-test projects passed with 6,595 successes, one skip and zero failures. Verification log SHA-256 `872ced015ea0d2677d52a4e17e1a4d0cf7172416e7a7b59040b13cc281f7c1dc`. Story 1.313 remains in review pending the Python and C# CodeQL gates in a fresh Nightly run.

- 2026-12-17 — Hosted CI attempt 1 failed with `HXW009` at PR head `8cbce43157fa5c3f01a5308580834c8e273b6664`. Its authority recorded producer pin `6.18.1` and Builds `v6.19.1` at `bfa7787108f7abf82c518681b70740e893147e99`. The job reported that the executing Builds Tooling version/source differed from the owned producer. Job log SHA-256 `9271ca3f693847d88550d8d9f03046ea665996e7f3bef4aa25bbe4e7c0ae03cb`. [Failed CI job](https://github.com/Hexalith/Hexalith.Parties/actions/runs/49832728657/job/153544792984)
- 2026-12-17 — Parties review candidate `681155e9df8a3ec19d9bcd9522ce8a5aa9d90340`, tree `9e3feeb27d4174dde60318ff28f1c1e57458aae8`, updates the CLI manifest and addresses the fixture, SemVer and evidence patches. The restored runtime reports `6.19.1+bfa7787108f7abf82c518681b70740e893147e99`. The canonical BMAD follow-up is local commit `d981e82fb88b3d6fdace1a38c1d4d8ef28f25df8`, tree `57a504f9d53b73cf6e42554228e9f3154dbd42ab`. Both Parties parsers match canonical blob `35497c411f5bf4b53733f7cc9ce6c04e9cd7b692`, SHA-256 `0ad6613027ab8d0d783dc6045929c3f47c580e38ed81ab98dc033e0b88aad06e`.

- 2026-12-17 — Hosted CI attempt 1 for `681155e9df8a3ec19d9bcd9522ce8a5aa9d90340` checked out merge revision `d9a02c9ba38135ebc5b2a34577285e768fedc58c`, tree `f3161540e6ca5c6703f381aef8bbc6c2be843b96`. The owned guard passed. Setup failed on the untagged Platform gitlink `30c21c8211580bb3ee81666b1e04e90a6364203c` inherited from live Parties `main` at `fe40c935b69efd80be8118670a398c54bde671d7`. The job reported `Platform identity has no local release tag; fetch its identity tags before checking`. Log SHA-256 `065d845939d644661e2b99afd6956f4e57060e902c479c2e8bdde22dff4f3914`. [Failed merge-checkout job](https://github.com/Hexalith/Hexalith.Parties/actions/runs/50006793032/job/154146169982)
- 2026-12-17 — The operator authorized qualifying a released Platform pin in PR #82. Candidate `9c1d40fc02fbab98e6991f7185764a400fa5c60e`, tree `a702b21c6664f8ca5618b1921f2d78a34f9adf67`, includes fresh Parties `main` `fe40c935b69efd80be8118670a398c54bde671d7` and the previous PR head `681155e9df8a3ec19d9bcd9522ce8a5aa9d90340` as parents. Compared with the tested merge tree, it changes only the Platform gitlink and its sign-off. Platform `v2.23.0` resolves to `aff39bef5ae5c3834bb93f4ffe0eddccc6457bae`, the closest published release on the inherited Platform revision's history, with Builds catalog gitlink `b29ee6fa6279d52e9b873a539eea546121ec9fc1`. The Parties caller still selects Builds `v6.19.1` at `bfa7787108f7abf82c518681b70740e893147e99`. [Platform release](https://github.com/Hexalith/Hexalith.Platform/releases/tag/v2.23.0)

## Review Triage Log

Quick review found 1 high, 1 medium and 1 low item.

| Finding | Verdict | Route | Evidence |
|---|---|---|---|
| An SDK launch failure could retain an earlier run's log. | Medium | Patch | The previous code opened the log after the child returned. Log creation now precedes startup, and the reused-directory timeout regression passed. |
| The canonical BMAD structural pre-pass was missing. | Low | Patch | Ran the separate pre-pass on the candidate and locked baseline. The findings match. Candidate SHA-256 `82dd70441d1134a5b836bd79f0b2245726ecfcaa67ee2c5f855474c15e45249d`, baseline SHA-256 `9be7cf05bacb4d53d1193c07bd5d8f45d6120ca4f67510e6d20a0ddb3473fd39`. |
| Hosted CI and both release gate verdicts are outstanding. | High | Defer | Both gates failed at the original SHA. The candidate requires publication, green main CI and a fresh Nightly run before the release acceptance criteria can be judged. |
| The SemVer ordering patch changed the type of the legacy parsed core values. | Medium | Patch | The installer re-exports the function. Its integer tuple is preserved, including long numeric identifiers. Comparison orders validated decimal strings by length and value. |
| Python optimization disabled the parser deadline assertions. | Medium | Patch | The child now checks both parser results with an explicit failure, and its import path works with Python safe-path mode. |
| Dapr readiness could send the per-run token through a proxy or redirect. | High | Patch | The fixture uses a direct HTTP connection to its owned listener on 127.0.0.1 and closes the connection after each readiness probe. |
| A stalled TLS handshake could hold the listener during teardown. | Medium | Patch | The HTTPS listener accepts before the handshake so it runs in the request thread. The trusted TLS 1.2 case exercises a second connection while an earlier handshake is still pending. |
| Redis or Dapr startup failure could leave a previous SDK log next to a fresh failure receipt. | Medium | Patch | The runner clears its previous log before provisioning. The reused-directory failure check exercises the early failure path. |
| The Parties setup guide reported the previous CLI version. | Low | Patch | The README and setup guide now match the `6.19.1` manifest pin. |
| The local canonical BMAD change needed an upstream work item. | Medium | Patch | The deferred-work ledger tracks upstream publication and syncing future materializations. |

### Builds v6.20.0 follow-up

| Finding | Verdict | Route | Evidence |
|---|---|---|---|
| The native receipt producer ran the previous module CLI. | High | Patch | Hosted Stage 2 replay built the native UI, then confirmed `HXW009` on the producer identity. The standalone command runs the build without sealing. The Parties manifest and its setup instructions now select the exact delivered CLI. |
| The pinned Platform release cannot qualify the rollout. | High | Defer | The hosted Platform release refused its failed tuple callback. Parties can only select a published, qualified successor through the existing gitlink admission process. |
| Story release acceptance remains outstanding. | High | Defer | The only hosted main result at the baseline is red. Both CodeQL release gates require a fresh Nightly dispatch at the green Parties main SHA. |

## Design Notes

Validate SemVer with delimiter splitting and ASCII identifier checks. Preserve the difference between syntactic validity and release orderability, including build metadata and the special `-dev` behavior. Use a single canonical patch for both installed copies. The upstream checkout is local because the configured account has read access to upstream.

## Verification

- Run the adjacent Redis Python unit suite and the live runner using `run-with-temp` and the current Parties test binary. Verify the ACL denial, repair, sentinel absence, loopback and cleanup using sanitized receipt fields.
- Run `python3 -B -m unittest discover -s tests/core-tools/bmad` in the canonical checkout. Run the same grammar, ordering and bounded validation cases against each Parties copy and exercise runtime `setup_check.py` through `_bmad/scripts/render_skill.py`.
- Run the `download-https-downgrade`, `download-uppercase-https` and new identity cases in `release_artifact_cases.py` with the exact Builds checkout. Require genuine TLS verification failures in the negative cases.
- Run `run-with-temp python3 -B references/Hexalith.Builds/check.py` from standalone Parties. Match hosted CI and both release gate logs to the dispatched commit and retain links and evidence digests.

### 2026-12-17 initial candidate verification

| Check | Result | Log SHA-256 |
|---|---|---|
| Restore and execute `hexalith-module --version` | `6.19.1` with the delivered Builds source commit | `be10b1cdb40562c9cee17732685af2ed92759b3fb53ad5937350c6918b951ac9` |
| Inventory Redis fixture unit suite | 16 passed, including child stdin and environment, ACL refusals, private log handling and cleanup | `a99c13acc5ad46b4ba93591d77dfe3be5917d0564aa55a5bf982dd928d40cd14` |
| Targeted HTTPS downloader cases | Five passed, including TLS 1.2, distinct CA, hostname mismatch and immediate rejection with multiple addresses | `332645409f627343f36567e0a60cb0dd8d076892f32acfe7d43ce05528128608` |
| Canonical BMAD unit suite | 384 passed | `5e27d48515405400c8700d5209dc53bd9561fd9880bf036770d802d49acdb895` |
| Canonical BMAD quality and help freshness | Both passed. Help freshness ran separately against fetched `origin/dev`. | `1b406a4dc13db7fdc4e08ae7db2e4b7d4fa65987ab18a46cdaadbfb5e72ebc87`, `5d2848e482430db35d2b670d06d215c1a87d2e3f5d8af09a0cee46bf88520460` |
| Canonical BMAD structural pre-pass | Same findings as locked baseline | `b8788088f68474b5f2f1dbdfdeb6d64978ef6e737a701c5a241bef6b8b3a9961` |
| Bounded SemVer test with safe path and optimization | Passed with `PYTHONSAFEPATH=1` and `PYTHONOPTIMIZE=1` | `84fe24983e6e7aa6ea43e6cf38c0352f78d1873a5b40a44b77d855e53d1b57d6` |
| Installed parser copies and runtime renderer | Four parser checks per copy passed. The renderer reported the outdated dependency and accepted the matching `-next` dependency. | `ab8da9827f093d925b7a4e3e3baa700c55771ee4c6b1d619d475d85e677ace90`, `bc2ee3f50c2bd0558919e3c3841f93c9a4a6f8563a13ce67d0311ac9cd8bfabe` |
| Parties commitlint | Passed | `0b5b9620118e4bd72737fda2fd2313b2661b1d1002974afa5556a8f0bbf96d9e` |
| Standalone Parties Builds pre-push check | Guard and Release build passed. All 16 unit projects passed with 6,595 successes, one skip and zero failures. | `2ba19fb2b94f1428dd90b1848df84196f11490a67a204d75820bd55369525520` |
| Live Redis 7.4.12 and Dapr 1.19.3 qualification | The SDK test passed with ACL denial and recovery, a loopback listener, sentinel absence and removal of Redis, Dapr and private configuration. | Sanitized receipt `4cbda9b9a4157103098fbe45a08e71e39f05df7e3e45fe64b0123882f8b48156`, SDK log `fa70ad457cec5cdb993e184d44c723b99540ab691085c70fda57659bb4c5425b` |

The restricted module credential fast-forwarded [Parties PR #82](https://github.com/Hexalith/Hexalith.Parties/pull/82) to `681155e9df8a3ec19d9bcd9522ce8a5aa9d90340` after the standalone check passed. The maintainer owns the merge and the subsequent release acceptance remains open.

### 2026-12-17 released Platform candidate verification

The retired `scripts/gitlink-rc-gate.sh` is absent from the adopted repository. Qualification checks the live release, exact tag, Platform gitlink and matching committed sign-off together with the normal standalone Builds guard and tests.

| Check | Result | Log SHA-256 |
|---|---|---|
| Released gitlink and CLI identity | The sign-off matches Platform `v2.23.0` and its gitlink. The restored CLI matches the delivered Builds source. Both parser blobs match the canonical source, and the renderer accepted the matching `-next` dependency. | `e63251065b6c3c1a4e0737b6af3af40e396278f6776f8e4504e249f3bc85ee93` |
| Focused Redis and HTTPS fixtures | 16 inventory runner tests and five HTTPS cases passed at the Platform candidate. | `183c109d3686be841ac4c0ddc4947f1ca4820d007ab49eb7037b03d9479e29bc` |
| Platform pin commitlint | Passed | `04bae6a884ced2291aed334245957ff9c9ad31b051199a3d7a4646502b6864a0` |
| Standalone Parties Builds pre-push check | Warning-override check, owned guard, managed preparation, Release build and all 16 unit projects passed with 6,595 successes, one skip and zero failures. | `75ccb6acefa3928754e99aab926a6060ed94bce1e45dd39ec935740c5196d2b6` |
| Live Redis 7.4.12 and Dapr 1.19.3 qualification | The candidate's Release SDK test passed with ACL denial and recovery, a loopback listener, sentinel absence and removal of Redis, Dapr and private configuration. | Sanitized receipt `4cbda9b9a4157103098fbe45a08e71e39f05df7e3e45fe64b0123882f8b48156`, SDK log `202d38ec25cc06666342866afd432547edd0c1db3bf9261233e7ea3a6595e639` |

The restricted module credential fast-forwarded [Parties PR #82](https://github.com/Hexalith/Hexalith.Parties/pull/82) to `9c1d40fc02fbab98e6991f7185764a400fa5c60e` after the standalone check passed.

Hosted CI attempt 1 checked out `eff6ec14ff4a9a54ebce14257c45287892f4ede8` with the qualified candidate tree `a702b21c6664f8ca5618b1921f2d78a34f9adf67`. The owned guard, managed preparation with Platform `v2.23.0`, and Release compilation passed. The shared Builds `prepare-native-build` receipt step failed with `HXW013` and reported `Prepared native build receipt or output metadata could not be read.` Hosted unit and integration gates did not start. Job log SHA-256 `d9909d9936e169a2ad53cc3ec54f39e4d321244b8ec9a2735e013d3ee4bff562`. [Hosted attempt 1](https://github.com/Hexalith/Hexalith.Parties/actions/runs/50009032902/job/154153645856)

A disposable standalone checkout ran the same managed Release build with native sealing enabled on `9c1d40fc02fbab98e6991f7185764a400fa5c60e`. Compilation passed and the published Builds CLI reproduced `HXW013` in `prepare-native-build` with exit code 2. Log SHA-256 `2ea726c85a8d9192eec044d883be944a71ac7367f10ef45371157c19e6ced75e`.

A disposable probe at `1f46e2567136fd220e6c2ae945aa71dd1e69a32b`, tree `9e269bd9bdade8d7a7789b4fd765fc66ccae8a21`, selected the earlier signed Platform `v2.22.0` pin `22ba1944e0840bd6ebaa5a986b7fd218d471e34f`. It also failed `HXW013`, with the specific diagnostic that the Platform companion could not produce the audited reader and owner closure. Log SHA-256 `bfe593281f93d94f258b517d20d35777031c39401b3b6abb7e0d5f84a837aab0`. PR #82 retains the `v2.23.0` candidate.

The local first-chance exception trace on the PR head identifies `InvalidOperationException` in the published Builds `PlatformManifestCommand.BuildModelAsync` output check at line 119. That check requires a successful Platform model sub-build and its output assembly before the native receipt can be sealed. The failing child build's specific diagnostic remains unverified. Trace log SHA-256 `9a876d6fa0989532ecdb67cec301a2e4ebdbf456e29bc7036f0a5c3b2b5fb4b5`. [Pinned Builds model preparation source](https://github.com/Hexalith/Hexalith.Builds/blob/bfa7787108f7abf82c518681b70740e893147e99/src/libraries/Hexalith.Builds.Tooling/Runtime/PlatformManifestCommand.cs#L110-L121)

### Merge and post-merge verification

The maintainer merged PR #82 at 08:41:07 UTC on 2026-12-17. Parties `main` advanced to `f8a4508c09ee55561f71b8a96ef53634154522c5`, parent `fe40c935b69efd80be8118670a398c54bde671d7`, with the same qualified tree `a702b21c6664f8ca5618b1921f2d78a34f9adf67` as PR head `9c1d40fc02fbab98e6991f7185764a400fa5c60e`. [Merged PR](https://github.com/Hexalith/Hexalith.Parties/pull/82) · [Main CI](https://github.com/Hexalith/Hexalith.Parties/actions/runs/50012550624)

Scheduled Nightly `50010177235` attempt 1 dispatched Parties before the merge. Its dispatch artifact `17095019640`, SHA-256 `b52018f5b71491dd6c539de760a78f76a122de5cbe47e3eeaec9a3010fcccc36`, binds Parties release run `50010563459` attempt 1 to `fe40c935b69efd80be8118670a398c54bde671d7`. The post-merge Nightly verification remains open. [Dispatch artifact](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/50010177235/artifacts/17095019640) · [Pre-merge release run](https://github.com/Hexalith/Hexalith.Parties/actions/runs/50010563459)

Parties main CI `50012550624` attempt 1 ran at the merged SHA `f8a4508c09ee55561f71b8a96ef53634154522c5`. The ownership guard, managed preparation and Release compilation passed. The shared Builds `prepare-native-build` step failed with `HXW013` before the unit and integration gates. Job log SHA-256 `67c55b2e7fd4a5be0b33de7773e1092de8aed777e91f1f30df01080bef56a7a1`. Green main CI and fresh Python and C# release CodeQL verdicts at the dispatch SHA remain open. [Main CI failure](https://github.com/Hexalith/Hexalith.Parties/actions/runs/50012550624/job/154165533624)

### Native receipt reproduction at Parties main

A disposable standalone checkout reproduced the failure at Parties `f8a4508c09ee55561f71b8a96ef53634154522c5`, tree `a702b21c6664f8ca5618b1921f2d78a34f9adf67`, Builds `v6.19.1` at `bfa7787108f7abf82c518681b70740e893147e99`, and Platform `v2.23.0` at `aff39bef5ae5c3834bb93f4ffe0eddccc6457bae`. The shared local check ran the owned guard and managed preparation, with native sealing enabled through the shared CI build entry point. The audited Release build completed with zero warnings and errors. The published CLI returned exit 2 and `HXW013` before emitting a receipt. Log SHA-256 `fc6d5603e6af2116a137887a756b0dea035ba2ea441c326e63b6615c11eb9161`.

The published CLI's model child restored successfully and failed on `CA1062` at `PlatformApplicationGraph.cs:16`. The public `ResolvePhaseB` forwarded `declarations` into an iteration without validating it. Platform treats the diagnostic as an error. The child produced no model assembly, and the receipt boundary returned its generic refusal. Diagnostic log SHA-256 `5484ea1a4a1ad6442055ae25ff83e5d735d148963287646f006290eb9dcc2bb9`. [Failing Platform source](https://github.com/Hexalith/Hexalith.Platform/blob/aff39bef5ae5c3834bb93f4ffe0eddccc6457bae/src/Hexalith.Platform.Composition/PlatformApplicationGraph.cs#L14-L20)

Platform fix `42bc07d3e90939b25f934f09f398399a32d3e0a9`, tree `69546ff59cd138b8cf4238d8de10ac968af60ea3`, adds a null check before resolution. The patched blob is `8dfdd6409da3e850f008d0f4070bd2aa26b78c8f`. The released Platform revision and the PR base `53d37a8766d1af45ff08acb98b8fcd6ecd0fd3ac` have the same original source blob `97cc46a263adc1d53f9cd64ff5cca2b26e4ebdfa`. The independent quick review reported no findings.

Platform rehearsal `6b2aa6a59b852d0326a6c7b8d61ef14a4fa812b0` applies only the source patch to Platform `v2.23.0`. It compiled the model and reached the companion producer, which returned `HXW013` for the audited reader and owner closure. The selected Builds catalog requires EventStore `7.0.1` and the released Platform lock records `6.0.0`. The stock Platform lock generator verified 24 signed packages against the `v6.19.1` catalog. The generated lock SHA-256 is `8d15b41b928949ad9e556825270b9ab354b7741f1d85a6d8b26eca93d8d49427`. Replay log SHA-256 `622b895f390c7ab0c4b47fc545e81d2265ea38289dcb6c4c80799b03be347619`.

Platform's source-tuple preflight failed on `main` before the patch. The 17 local preflight unit tests passed, then exact-tree validation on the fix rejected the inherited EventStore gitlink because it differs from `eng/current-tuple-source.json`. The Platform patch changes only `PlatformApplicationGraph.cs`. [Platform main tuple preflight](https://github.com/Hexalith/Hexalith.Platform/actions/runs/49995247633/job/154108231533)

The local candidate with both the guard and regenerated owner lock selected Platform `b8444d63daef88262e3770fa8fdea2ac267720d5`, tree `177b6dc11152088ee00c8ccd0b9c602fd2ce4f45`, from Parties rehearsal commit `b197b981859c37993b308fba3e364b13f96789a3`, tree `93cee6dfe649f93b5fb6d7399deff5158b88329e`. Release compilation and model validation passed. The companion still refused the audited reader and owner closure. This rehearsal emitted no receipt. Log SHA-256 `84aeef6319a9bfd8d1780680886759c016b019e38289c97b9aaf0ab6de6e5757`.

A disposable diagnostic trace reached `CompositionDeclarationClosure.AuthenticateRelease`. Platform's embedded EventStore declaration provenance still selected `6.0.0` at `c1faa0bf14cf189b24453d50611c8613e58be545`. The Builds catalog required the released `7.0.1` declaration at `d05f325e690e2a597da658d3c2d6955ee2e1b131`. The companion enforces declaration provenance independently of the signed package lock. Diagnostic log SHA-256 `a48be451c04bda62363acc3d7868cfb92a8803aeefc44398d199135b3bc28e7b`.

The maintainer authorized a command-local Platform branch push and PR creation after the configured CiCd-agent credential returned HTTP 403. [Draft Platform PR #87](https://github.com/Hexalith/Hexalith.Platform/pull/87) contains the null guard at the verified fix SHA. Release qualification, the Parties pin, CI, and fresh Nightly acceptance remain open.

Platform's hosted catalog consumer-binding check passed at the fix commit. The hosted source-tuple preflight failed before executing the tuple, consistent with the inherited owner gitlink mismatch reproduced locally. [Consumer binding](https://github.com/Hexalith/Hexalith.Platform/actions/runs/50021227917/job/154194941440) · [Source tuple](https://github.com/Hexalith/Hexalith.Platform/actions/runs/50021227860/job/154194940946)

The local rollout-tuple rehearsal `f27a045b4748c86f40f3a8fb86bce3aa45a9fd03`, tree `b1b3be31d7c4bd2f80f0a01c1a7bcc8cda6c94d8`, selects published Builds `v6.20.0` at `1baff7c591cc184838d7b269301626b1b13c9ee3`. Published tool signature and archive hash, source binding, its 17 tests, the generated 24-package lock and aligned declaration provenance passed. This candidate raises Platform's tool range floor to `6.20.0`. The historical `6.19.1` replay uses the separate Platform candidate based on `v2.23.0`. Local tuple-preparation log SHA-256 `0ef7c1c153b37925e32c7f13fdc2e2c54ad480a75fce56336660a6518c493d8b`. [Published Builds release](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.20.0)

The stock release-declaration generator and its check aligned the embedded snapshot and provenance with the Builds `v6.19.1` catalog. The complete historical replay reached Platform's runtime binding with rehearsal Platform `f8b0a14dba8a48d372ab53d7056a0bceb0c11cbf` and Parties `b86214b295ced266cfeb6246d9e5fbb2de0b189b`. The companion still emitted no receipt. Instrumented reproduction identified `PlatformLocalProfile.Bind` refusing `eventstore/gateway/EventStore:OperationalStateStoreComponentPath`. The EventStore `7.0.1` and `7.1.0` release declarations require that input. Platform's Parties topology has only its actor-state binding for the relevant EventStore keys. Historical replay log SHA-256 `a7a5f284fab6bea35e60cb1fed8c494fa6b73c1fa644095d33ddbcac5fbcbd8c`. Diagnostic log SHA-256 `ea0393f5f0b85f68a3db10753cd4cf86dfc931b4d3465a4e23eb6cfd1c0416f7`.

The refreshed draft PR head is `f27a045b4748c86f40f3a8fb86bce3aa45a9fd03`. On that exact tree, the Platform catalog builder passed, all 22 owner-package reader cases passed using fresh NuGet package storage, and all 355 MSBuild SDK gate evaluations passed. Log SHA-256 values are `7317385315d74e788281f175711a31129bad36c570bd2df1ba752fae6164085f`, `f58188f7a421d73ba3f2ea6d95b7b0de4aceb1554fb211dcd29b9c58087d82a4`, and `6f36fc63d8dfa4453aead00a4422dc1701df86976895e87d2b02c917acc409f9`. The expanded PR includes those results and the remaining state-store blocker. The historical Parties replay repeated the companion refusal with fresh NuGet package storage, log SHA-256 `a662e283ed556197d72f8a6bd6b0f2c97f91cfbf6630e86022af83b57ec5e6dd`. [Updated Platform PR #87](https://github.com/Hexalith/Hexalith.Platform/pull/87)

The refreshed draft passed hosted `resolve-sources` at `f27a045b4748c86f40f3a8fb86bce3aa45a9fd03`. Host evidence, tuple execution, and refreshed catalog consumer binding started. [Hosted source binding](https://github.com/Hexalith/Hexalith.Platform/actions/runs/50024035237/job/154204513904)

CiCd delivery `50019925867` succeeded and applied Builds `v6.20.0` to Parties `main` at `e1075523efcd37982fb3930de88a4326179f3285`. This Parties commit still selects Platform `v2.23.0` and the module CLI `6.19.1`. Its main CI failed in Stage 2 before receipt preparation. The Parties private native EventStore Admin UI qualification refused the catalog's `7.1.0` SDK because its qualified versions end at `7.0.1`. Attempt 1 log SHA-256 `e0eebf0f718727a172e734402b0b5d30a0fef511449127aa809c7313e6253581`. The most recent Parties release run still belongs to the pre-merge Nightly dispatch. [CiCd delivery](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/50019925867) · [Parties main CI](https://github.com/Hexalith/Hexalith.Parties/actions/runs/50024528452/job/154206199085)

The refreshed draft also passed hosted catalog consumer binding at `f27a045b4748c86f40f3a8fb86bce3aa45a9fd03`. [Hosted catalog check](https://github.com/Hexalith/Hexalith.Platform/actions/runs/50024035626/job/154204514893)

### Builds v6.20.0 and EventStore 7.1.0 follow-up

Parties product branch `fix/parties-eventstore-7-1-native-admin-ui` starts at freshly fetched `origin/main` commit `e1075523efcd37982fb3930de88a4326179f3285`, tree `2c785e6821fdcf54afc79778f9a8b41a4daeaf11`. Builds `v6.20.0` at `1baff7c591cc184838d7b269301626b1b13c9ee3` selects EventStore `7.1.0`; Parties already pins that owner source at `dd6675c3b4fb612bd29273fde91205a95ca1d435`. The real native UI artifact preparer exited 1 on that baseline with the hosted exact-version error before compilation. Reproduction log SHA-256 `72faf20e10661c7e3f670861c1153351300770a51a0275276b91beb9e1152572`. The standalone Builds check also reproduced Stage 2's `MSB3073` exit 1 after the ownership guard passed. Standalone baseline log SHA-256 `8c4e73f2f71fe4c122f5f9c08e675bbb33f5f048312126f273b4f3bf97d2ac3b`. [Stage 2 failure, attempt 1](https://github.com/Hexalith/Hexalith.Parties/actions/runs/50024528452/job/154206199085)

Parties candidate `f4841e2faa3dffc62009d5ce1092afee9b4e6dbc`, tree `5ce6ba0adb944b185dc2d8c75afd27a9e009ff66`, qualifies the exact SDK in the native artifact preparer and selects the SDK's existing catalog, query-selector, projection transport and retired-callback behaviors. The private owner built in Release for `net11.0` and the receipt verified five official SDK archives. Native qualification log SHA-256 `6987b85cc03eca35df47b9bca8abe7d27ee13445341f99a24b818861d3b1b57d`. The pinned Builds commitlint passed, with log SHA-256 `89a577c79a0211c61ec53782190b1c3e1c62a5690752c833b6d992fad9d9a99f`.

The hosted Stage 2 receipt path, replayed separately on `f4841e2faa3dffc62009d5ce1092afee9b4e6dbc`, passed the audited solution build and refused receipt sealing with `HXW009` because module CLI `6.19.1` differed from the delivered Builds producer. Replay log SHA-256 `f54e4a7879239a30dabf409ffc2c071bf48db3f33669a8f2056ed804b0955059`. The branch head `7cd0bbb1958b8720b35b09745c6828b10c5cd6f4`, tree `b11c50b4871d865dd5b9e29eb8f8053b20f5fffb`, aligns the manifest and setup instructions with the official CLI, which restored and reported `6.20.0+1baff7c591cc184838d7b269301626b1b13c9ee3`. CLI restore and version log SHA-256 `947270fa317140e6fb050deea61495cc6760c6a78929935d163025924eb82ece`. [Builds v6.20.0](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.20.0)

The first standalone candidate cleared Stage 2 and passed all 485 tests in `Hexalith.Parties.Ci.Tests`, including native Admin UI qualification and asset staging. It then failed 80 routing tests at startup because the protocol fixture registers controllers as services and DI treated two public `CommandStatusController` constructors as ambiguous. The full-check failure log SHA-256 is `59c88d79fb9cf648e63cc04d176d41ec6780dad448ebb42dd5e04ffd67ace631`. Parties follow-up `1630b9d2bd064914531a1632dd7633be4f37d92c`, tree `df5112de0777743e10c199a6f777f8af8993cbb5`, makes that fixture honor the SDK's preferred constructor. The existing routing assertions and startup validators remain in place.

After the CLI alignment, the hosted Stage 2 receipt path completed the audited Release build and reached `HXW013` during sealing. The producer's diagnostic was `Prepared native build receipt or output metadata could not be read.` The replay emitted no receipt. Log SHA-256 `89b4ee431cc03b6773e2eb1722bb1c5ae467c603b9e4a046c39d5836919d4e4f`. The diagnostic replay at `1630b9d2bd064914531a1632dd7633be4f37d92c` traced that refusal to `CA1062` in the pinned Platform `v2.23.0` model's `PlatformApplicationGraph.ResolvePhaseB`: its public method dereferences `declarations` before validating it. This is the source defect fixed in merged PR #87. Diagnostic replay SHA-256 `0e28cc159cbfbd5c6b3aab0d2450fa87e7cdf7d5d16004369fde743aa237d478`.

The standalone `python3 references/Hexalith.Builds/check.py` passed on `1630b9d2bd064914531a1632dd7633be4f37d92c` using the pinned direct submodules. The delivered ownership guard and audited Release build passed. Across 16 projects, 6,598 tests passed with one pre-existing projection compatibility skip and zero failures. The 485-test CI assembly, 2,990-test Parties assembly and 487-test UI assembly all passed. Standalone check log SHA-256 `328d667dad153040634e2df250c984ab25a56b9656c31b798145979bd9215ae6`.

The maintainer authorized a branch push, PR and merge after green CI. A fresh fetch confirmed Parties main still at `e1075523efcd37982fb3930de88a4326179f3285`. GitHub refused the branch push over HTTPS with HTTP 403 under the configured CiCd-agent `gh` profile, account `jpiquot`; neither token environment variable was set. Read-only repository metadata was available, while the branch-protection endpoint separately refused the token. Remote branch lookup returned no matching ref. The latest Parties main CI remains the failed Stage 2 baseline, so publication, main CI, Nightly dispatch and the R13/R14 release verdict remain open. [Parties main CI](https://github.com/Hexalith/Hexalith.Parties/actions/runs/50024528452)

Platform PR #87 merged at `e3dc7668c584cf89090f3fbc9781bf9d7de9a7f6`. The exact-source tuple run resolved the sources and passed host evidence, then failed `PlatformMemoriesContainerTransportTests.GeneratedContainerSidecarRetainsOriginsCredentialsAndGatewayReadinessAsync` in the current tuple. The retained test output reports the missing `eventstore/gateway/EventStore:OperationalStateStoreComponentPath` binding. Release verification attempt 1 recorded `refused` with `unsuccessful-callback` and skipped publication. The latest published Platform release remains `v2.23.0`. [Platform PR #87](https://github.com/Hexalith/Hexalith.Platform/pull/87) · [Tuple run](https://github.com/Hexalith/Hexalith.Platform/actions/runs/50037891159) · [Release verification](https://github.com/Hexalith/Hexalith.Platform/actions/runs/50039798032)

## Code Review

### 2026-12-16

> **Code review complete.** 4 `decision-needed` resolved (3 `patch`, 1 rejected), 25 `patch`, 0 `defer`, 6 rejected.

- [x] [Review][Patch] Pass `daprApiToken` to `PartyMemoryPersistenceRuntimeTests.cs` via child environment variable instead of writing it in cleartext to `private.json` [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:149, 200-204]
- [x] [Review][Patch] Align `hexalith.builds.module.cli` to `6.19.1` and verify managed preparation clears the prior `HXW009` failure [Hexalith.Parties PR #82]. Merge handoff and the fresh Nightly gate checks are tracked in Tasks & Acceptance.
- [x] [Review][Patch] Fail fast on `ssl.SSLCertVerificationError` in `Downloader.get` with `PublicationError("TLS certificate verification failed")` and update `release_artifact_cases.py:674-678` [scripts/verify-release-publication.py:268-290]
- [x] [Review][Patch] `client_tls` SSLContext omits `minimum_version = ssl.TLSVersion.TLSv1_2`, risking re-triggering CodeQL Alert #4 (`py/insecure-protocol`) [tests/Hexalith.Parties.Ci.Tests/release_artifact_cases.py:625]
- [x] [Review][Patch] `Downloader._connect` can overwrite `SSLCertVerificationError` with a later address's `OSError` on multi-address hosts [scripts/verify-release-publication.py:157-166]
- [x] [Review][Patch] `parse_orderable_semver` and `compare_prerelease` raise unhandled `ValueError` on >4300-digit numeric SemVer segments [skills/core-tools/bmad/scripts/bmod_utils.py:574-582, 619-620]
- [x] [Review][Patch] `qualify()` crashes with `TypeError`/`KeyError` when Docker inspect returns `None` or missing `6379/tcp` port bindings [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:127-131]
- [x] [Review][Patch] `execute_tests()` opens `inventory-runtime-tests.log` with default umask before `chmod(0o600)` and follows symlinks [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:77-79]
- [x] [Review][Patch] No test verifies the TLS 1.2 protocol floor (`server_tls.minimum_version`) that fixes Alert #4 (`py/insecure-protocol`) [tests/Hexalith.Parties.Ci.Tests/release_artifact_cases.py:622-624]
- [x] [Review][Patch] Canonical BMAD SemVer fix (`6a14d73b`) is local-only and untracked in `deferred-work.md` [_bmad-output/initiative-cicd/deferred-work.md:909-911]
- [x] [Review][Patch] CiCd evidence records cite inconsistent fix commits (`8e85e5cf` vs PR #82 `8cbce431`) and stale publication status [_bmad-output/specs/spec-cicd/evidence/21/parties-codeql-triage.md:16, 22]
- [x] [Review][Patch] `run_owned()` stdin `input` delivery is mocked away in `test_inventory_runtime.py` [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:52-56]
- [x] [Review][Patch] `set_acl()` rejection of non-`"OK"` Redis replies has no unit test [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:101-102]
- [x] [Review][Patch] `finalize()` verification of temporary private-configuration removal has no unit test [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:230-234]
- [x] [Review][Patch] `qualify()` rejection of non-loopback Redis bindings has no unit test [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:127-130]
- [x] [Review][Patch] `qualify()` rejection when the SDK test omits ACL repair has no unit test [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:205-207]
- [x] [Review][Patch] `qualify()` Dapr secret-environment isolation and credential-redaction wiring to `execute_tests()` have no unit test [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:150-160, 205]
- [x] [Review][Patch] `execute_tests()` redaction loop lacks `if credential:` guard against empty strings [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:87-89]
- [x] [Review][Patch] `set_acl()` does not enforce its documented whitespace/quote/backslash-free precondition [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:95-102]
- [x] [Review][Patch] `run_owned()` silently discards `input` if caller omits `stdin=subprocess.PIPE` [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:52-56]
- [x] [Review][Patch] `finalize()` omits `privateConfigurationRemoved` when `TemporaryDirectory.cleanup()` raises `OSError` [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:230-236]
- [x] [Review][Patch] `exercise_download()` creates and starts sockets/threads before entering `try ... finally` [tests/Hexalith.Parties.Ci.Tests/release_artifact_cases.py:628-646]
- [x] [Review][Patch] `download-https-untrusted-certificate` uses an empty trust store instead of a separate ephemeral CA [tests/Hexalith.Parties.Ci.Tests/release_artifact_cases.py:625-627]
- [x] [Review][Patch] Upstream `test_bmod_utils.py` omits parsed-field assertions, standalone `"1.2.3-00"`/`"1.2.3-0"`, and hyphen-heavy ReDoS witness inputs [tests/core-tools/bmad/test_bmod_utils.py:15-86]
- [x] [Review][Patch] `test_long_malformed_semver_finishes_within_deadline` fails under `PYTHONSAFEPATH=1` [tests/core-tools/bmad/test_bmod_utils.py:81-86]

#### Rejected

- **Removing `SEMVER` breaks callers / diverges from Builds & Works** (`false`): Grep across `../bmad-method-story-1-313` and `../parties-story-1-313` confirms zero remaining `SEMVER` references, and Story 1.313 explicitly mandates deterministic linear-time validation.
- **Redirecting `daprd` stdout/stderr to `DEVNULL` removes startup diagnostics** (`low`): Intentionally avoids persisting sidecar logs on disk; safe in-memory capture with redaction adds complexity beyond a direct correction for a rarely seen developer diagnostic path.
- **`Downloader` default `https_context=None` unexercised / production script scope** (`false`): `http.client.HTTPSConnection(..., context=None)` uses Python stdlib's default TLS 1.2+ verifying context, and adding optional `https_context` was required to remove global `SSL_CERT_FILE` mutation.
- **No committed Parties CI tests for `.agents/skills/bmad` and `_bmad` SemVer copies** (`false`): Epic R10 (product-only gates) forbids module CI gates that test agent tooling; BMAD tests belong in the canonical BMAD repository.
- **`_bmad/scripts/` only modified `bmod_utils.py`** (`false`): `_bmad/scripts/` does not contain `setup.py` or `validate_manifests.py`.
- **`test_inventory_runtime.py` is never run by Parties CI or `dotnet test`** (human decision — rejected): Preserves Epic R10 product-only gates by not wiring `_bmad-output/` story evidence into Parties CI; kept as a manual qualification check.
