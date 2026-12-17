---
title: Resolve Parties release CodeQL alerts
type: bugfix
ticket: 313
created: '2026-12-15'
status: built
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

## Review Triage Log

Quick review found 1 high, 1 medium and 1 low item.

| Finding | Verdict | Route | Evidence |
|---|---|---|---|
| An SDK launch failure could retain an earlier run's log. | Medium | Patch | The previous code opened the log after the child returned. Log creation now precedes startup, and the reused-directory timeout regression passed. |
| The canonical BMAD structural pre-pass was missing. | Low | Patch | Ran the separate pre-pass on the candidate and locked baseline. The findings match. Candidate SHA-256 `82dd70441d1134a5b836bd79f0b2245726ecfcaa67ee2c5f855474c15e45249d`, baseline SHA-256 `9be7cf05bacb4d53d1193c07bd5d8f45d6120ca4f67510e6d20a0ddb3473fd39`. |
| Hosted CI and both release gate verdicts are outstanding. | High | Defer | Both gates failed at the original SHA. The candidate requires publication, green main CI and a fresh Nightly run before the release acceptance criteria can be judged. |

## Design Notes

Validate SemVer with delimiter splitting and ASCII identifier checks. Preserve the difference between syntactic validity and release orderability, including build metadata and the special `-dev` behavior. Use a single canonical patch for both installed copies. The upstream checkout is local because the configured account has read access to upstream.

## Verification

- Run the adjacent Redis Python unit suite and the live runner using `run-with-temp` and the current Parties test binary. Verify the ACL denial, repair, sentinel absence, loopback and cleanup using sanitized receipt fields.
- Run `python3 -B -m unittest discover -s tests/core-tools/bmad` in the canonical checkout. Run the same grammar, ordering and bounded validation cases against each Parties copy and exercise runtime `setup_check.py` through `_bmad/scripts/render_skill.py`.
- Run the `download-https-downgrade`, `download-uppercase-https` and new identity cases in `release_artifact_cases.py` with the exact Builds checkout. Require genuine TLS verification failures in the negative cases.
- Run `run-with-temp python3 -B references/Hexalith.Builds/check.py` from standalone Parties. Match hosted CI and both release gate logs to the dispatched commit and retain links and evidence digests.

## Code Review

### 2026-12-16

> **Code review complete.** 4 `decision-needed` resolved (3 `patch`, 1 rejected), 25 `patch`, 0 `defer`, 6 rejected.

- [ ] [Review][Patch] Pass `daprApiToken` to `PartyMemoryPersistenceRuntimeTests.cs` via child environment variable instead of writing it in cleartext to `private.json` [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:149, 200-204]
- [ ] [Review][Patch] Align `hexalith.builds.module.cli` to `6.19.1` to unblock Parties PR #82 hosted CI (`HXW009`), merge PR #82 once green, and verify Python + C# CodeQL clearance in a fresh Nightly run [Hexalith.Parties PR #82]
- [ ] [Review][Patch] Fail fast on `ssl.SSLCertVerificationError` in `Downloader.get` with `PublicationError("TLS certificate verification failed")` and update `release_artifact_cases.py:674-678` [scripts/verify-release-publication.py:268-290]
- [ ] [Review][Patch] `client_tls` SSLContext omits `minimum_version = ssl.TLSVersion.TLSv1_2`, risking re-triggering CodeQL Alert #4 (`py/insecure-protocol`) [tests/Hexalith.Parties.Ci.Tests/release_artifact_cases.py:625]
- [ ] [Review][Patch] `Downloader._connect` can overwrite `SSLCertVerificationError` with a later address's `OSError` on multi-address hosts [scripts/verify-release-publication.py:157-166]
- [ ] [Review][Patch] `parse_orderable_semver` and `compare_prerelease` raise unhandled `ValueError` on >4300-digit numeric SemVer segments [skills/core-tools/bmad/scripts/bmod_utils.py:574-582, 619-620]
- [ ] [Review][Patch] `qualify()` crashes with `TypeError`/`KeyError` when Docker inspect returns `None` or missing `6379/tcp` port bindings [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:127-131]
- [ ] [Review][Patch] `execute_tests()` opens `inventory-runtime-tests.log` with default umask before `chmod(0o600)` and follows symlinks [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:77-79]
- [ ] [Review][Patch] No test verifies the TLS 1.2 protocol floor (`server_tls.minimum_version`) that fixes Alert #4 (`py/insecure-protocol`) [tests/Hexalith.Parties.Ci.Tests/release_artifact_cases.py:622-624]
- [ ] [Review][Patch] Canonical BMAD SemVer fix (`6a14d73b`) is local-only and untracked in `deferred-work.md` [_bmad-output/initiative-cicd/deferred-work.md:909-911]
- [ ] [Review][Patch] CiCd evidence records cite inconsistent fix commits (`8e85e5cf` vs PR #82 `8cbce431`) and stale publication status [_bmad-output/specs/spec-cicd/evidence/21/parties-codeql-triage.md:16, 22]
- [ ] [Review][Patch] `run_owned()` stdin `input` delivery is mocked away in `test_inventory_runtime.py` [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:52-56]
- [ ] [Review][Patch] `set_acl()` rejection of non-`"OK"` Redis replies has no unit test [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:101-102]
- [ ] [Review][Patch] `finalize()` verification of temporary private-configuration removal has no unit test [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:230-234]
- [ ] [Review][Patch] `qualify()` rejection of non-loopback Redis bindings has no unit test [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:127-130]
- [ ] [Review][Patch] `qualify()` rejection when the SDK test omits ACL repair has no unit test [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:205-207]
- [ ] [Review][Patch] `qualify()` Dapr secret-environment isolation and credential-redaction wiring to `execute_tests()` have no unit test [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:150-160, 205]
- [ ] [Review][Patch] `execute_tests()` redaction loop lacks `if credential:` guard against empty strings [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:87-89]
- [ ] [Review][Patch] `set_acl()` does not enforce its documented whitespace/quote/backslash-free precondition [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:95-102]
- [ ] [Review][Patch] `run_owned()` silently discards `input` if caller omits `stdin=subprocess.PIPE` [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:52-56]
- [ ] [Review][Patch] `finalize()` omits `privateConfigurationRemoved` when `TemporaryDirectory.cleanup()` raises `OSError` [_bmad-output/initiative-parties/tests/five-owner-config-and-recovery-deferred-items-2026-10-23/inventory-runtime.py:230-236]
- [ ] [Review][Patch] `exercise_download()` creates and starts sockets/threads before entering `try ... finally` [tests/Hexalith.Parties.Ci.Tests/release_artifact_cases.py:628-646]
- [ ] [Review][Patch] `download-https-untrusted-certificate` uses an empty trust store instead of a separate ephemeral CA [tests/Hexalith.Parties.Ci.Tests/release_artifact_cases.py:625-627]
- [ ] [Review][Patch] Upstream `test_bmod_utils.py` omits parsed-field assertions, standalone `"1.2.3-00"`/`"1.2.3-0"`, and hyphen-heavy ReDoS witness inputs [tests/core-tools/bmad/test_bmod_utils.py:15-86]
- [ ] [Review][Patch] `test_long_malformed_semver_finishes_within_deadline` fails under `PYTHONSAFEPATH=1` [tests/core-tools/bmad/test_bmod_utils.py:81-86]

#### Rejected

- **Removing `SEMVER` breaks callers / diverges from Builds & Works** (`false`): Grep across `../bmad-method-story-1-313` and `../parties-story-1-313` confirms zero remaining `SEMVER` references, and Story 1.313 explicitly mandates deterministic linear-time validation.
- **Redirecting `daprd` stdout/stderr to `DEVNULL` removes startup diagnostics** (`low`): Intentionally avoids persisting sidecar logs on disk; safe in-memory capture with redaction adds complexity beyond a direct correction for a rarely seen developer diagnostic path.
- **`Downloader` default `https_context=None` unexercised / production script scope** (`false`): `http.client.HTTPSConnection(..., context=None)` uses Python stdlib's default TLS 1.2+ verifying context, and adding optional `https_context` was required to remove global `SSL_CERT_FILE` mutation.
- **No committed Parties CI tests for `.agents/skills/bmad` and `_bmad` SemVer copies** (`false`): Epic R10 (product-only gates) forbids module CI gates that test agent tooling; BMAD tests belong in the canonical BMAD repository.
- **`_bmad/scripts/` only modified `bmod_utils.py`** (`false`): `_bmad/scripts/` does not contain `setup.py` or `validate_manifests.py`.
- **`test_inventory_runtime.py` is never run by Parties CI or `dotnet test`** (human decision — rejected): Preserves Epic R10 product-only gates by not wiring `_bmad-output/` story evidence into Parties CI; kept as a manual qualification check.
