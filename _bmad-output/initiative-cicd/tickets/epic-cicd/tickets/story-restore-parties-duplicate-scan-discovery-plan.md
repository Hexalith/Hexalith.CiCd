---
title: 'Restore Parties duplicate-scan discovery'
type: bugfix
ticket: 314
created: '2026-12-15'
status: built
baseline_revision: '0e120263260cb5a658cad20dede90eb4b2c19634'
route: full
route_source: auto
risk: high
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - _bmad-output/specs/spec-cicd/evidence/21/hosted-attempt-2026-12-14.md
  - docs/duplicate-scan.md
  - docs/nightly.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces** R9, R13, R16.

Restore Parties discovery for the runtime preparation invoked by its after-unit-tests action. The baseline has 88 errors, including three from shared Bash condition parsing. Make the product calls statically discoverable and correct the shared parser defect.

## Boundaries & Constraints

**Always** Keep cross-module matching at 10 lines and 50 tokens. Keep fail-closed discovery, the scrubbed build environment, the isolated absolute manifest, cohort and reuse validation, native profiles, and existing product assertions and failure behavior. Preserve browser, UI and Playwright coverage.

**Never** Add scan gaps, exclusions, or suppressed errors. Keep module-owned edits outside the delivered perimeter. Story 1.313 owns release CodeQL remediation. Story 1.21 owns the fresh Nightly and deciding post-dispatch scan.

## I/O & Edge-Case Matrix

| ID | Input / State | Expected behavior | Failure handling |
| --- | --- | --- | --- |
| R9 | Bash string test with inner `&&`, plus a command after the test | Discover the command and literal script references in the test | Unmodeled execution and computed targets still fail |
| R16 | Hosted Release hook and local packaged and native calls | Prepare the same projects and validate the same receipts | A failed build or invalid cohort fails before manifest handoff |
| R16 | Build reuse and native Admin UI ownership | Verify the existing marker and rebind the same outputs | Stale or incomplete inputs fail closed |
| R13 | Local explicit manifest or hosted runner selector | Resolve the intended absolute manifest | Invalid runner path or invalid manifest fails |

</frozen-after-approval>

## Code Map

- [Baseline diagnosis](../../../../specs/spec-cicd/evidence/21/parties-scan-diagnosis.md) maps all 88 errors and identifies the committed inputs and callers.
- `tools/scan_discovery.py` splits Bash segments in `Discovery.commands` and applies literal fallback independently. Existing Bash launchers and Python fixed tool argv proofs cover the intended driver. `tools/tests/test_scan.py` exercises both discovery and the signed detector.
- `references/Hexalith.Parties/.github/actions/after-unit-tests/action.yml` owns the hook. `scripts/prepare-aspire-runtime-hosts.sh` selects profiles, builds serially, binds receipts and hands off a completed manifest. `runtime-build-marker.py` and `validate-aspire-runtime-cohort.py` own validation.
- Parties `src/Hexalith.Parties.AppHost/PartiesDevelopmentCatalogBootstrap.cs` owns manifest validation. Its integration-test friends `PartyMemoryOwnedRuntimeTests.cs` and `PartyMemoryProducerRestartRuntime.cs` also read the override.
- Parties `scripts/test_runtime_build_reuse.py`, `AspireRuntimePreparationTests.cs` and `ExternalRuntimeCompilationTests.cs` stage explicit files. `ExternalRuntimeGraphTests.cs` checks the project inventory.

## Tasks & Acceptance

- [x] `tools/scan_discovery.py`, `tools/tests/test_scan.py`, `docs/duplicate-scan.md` — Handle list operators within bounded Bash string tests. Exercise nested execution, computed targets, and literal references in and after the test.
- [x] Parties `scripts/prepare-aspire-runtime-hosts.sh`, `scripts/prepare_aspire_runtime_hosts.py` — Retain the Bash CLI as a supported source-relative launcher. Port orchestration using fixed .NET operations and provable calls to both existing Python helpers. Preserve their contracts and update fixture copies and project-inventory assertions.
- [x] Parties `.github/actions/after-unit-tests/action.yml`, AppHost manifest resolver and existing integration callers — Unset the same build variables in the hook shell and export a literal runner selector after success. Resolve the same runner-temp manifest through the shared validator while preserving explicit local overrides.
- [x] `_bmad-output/specs/spec-cicd/evidence/21/parties-scan-diagnosis.md` — Record exact candidate commits and verification identities, digests and scope delta. Use fresh Parties `origin/main` for the product branch.

**Acceptance Criteria**

- R16. When the fix is verified, all 88 baseline errors shall have an ownership disposition with exact source and call path.
- R16. When Parties is scanned, every baseline path or functional successor shall be selected, including the newly visible marker and cohort validator.
- R9. When the real detector scans candidate Parties against the registered peers, Parties shall have zero discovery errors, zero cross-module findings and zero run-level errors.
- R13. When the scan preflight is recorded, it shall identify the exact scanner and Parties commits. At the migration checkpoint the deciding independent scan shall meet the same criteria at the dispatch SHA, with run, attempt, controller SHA, artifact name and ID, and ZIP and report digests.

## Implementation Notes

- The Parties checkout is on `fix/314-duplicate-scan-discovery` at freshly fetched `origin/main` commit `96ac7465a679cbdc54274cab87830de6f3566b8b`. CiCd is on `fix/314-parties-duplicate-scan`. Use local candidate commits to identify exact preflight inputs and leave the parent repository's Parties gitlink unstaged. The Build implementation step leaves publication and hosted qualification pending.
- Restored the qualified standalone EventStore `6.0.0` fallback after reproducing the three pre-existing Stage 3 failures. Existing assertions, package mode and explicit version overrides were preserved.
- Local review and verification passed on CiCd `9759523a4c9ab0975e4220d8e2bb044db62ab39f` and Parties `702e688be449ea27368056e35d5ec0233ca65434`. The [evidence](../../../../specs/spec-cicd/evidence/21/parties-scan-diagnosis.md) records the signed scan, hook and reuse results, and remaining hosted acceptance.

## Plan Change Log

## Review Triage Log

Quick review recorded one high, one medium and three low findings.

| Finding | Verdict | Route | Evidence |
| --- | --- | --- | --- |
| Joined Bash lines introduced a synthetic token boundary | High | Patch | The logical line join adds a space. The new string proof could certify that synthetic syntax and conceal a computed command. |
| The documented form omitted the physical line boundary | Low | Patch | The Bash logical parser handles one physical line by default. Document the bounded single-line form and test that the original checks still apply to joined lines. |
| A Bash call of a script declaring sh can be parsed in both dialects | Low | Reject | Literal fallback deliberately traverses the file's own declared interpreter as another context. A conflicting shebang is uncommon and suppressing that traversal could lose independent coverage. |
| A hosted selector could lose to an inherited local manifest | Medium | Patch | The old hook overwrote the inherited path. The current resolver tests the explicit path first, so an inherited value can select a different receipt. |
| The new C# resolver uses LF | Low | Patch | Parties' EditorConfig and the neighboring bootstrap source require CRLF. |

## Design Notes

Use the existing absolute path under `RUNNER_TEMP` and restrict the new selector to the hosted hook. Gate string condition handling on recognized operators and operands. Keep substitution checks and literal reachability active over the original text. Reuse existing scanner and manifest validation paths.

## Verification

- `run-with-temp env UV_NO_CACHE=1 uv run --locked --script --python 3.12 tools/tests/test_scan.py -v` with Node 24 and PowerShell 7 exercises discovery and real signature-verified detection.
- In isolated Parties, run `run-with-temp python3 -B -m unittest discover -s scripts -p 'test_runtime_build_reuse.py' -v` and repeat for `test_verify_catalog_runtime.py`. Run the changed C# fixture projects through `run-with-temp python3 -B references/Hexalith.Builds/check.py`. Compare exact-commit hosted CI and actual hook results with the adoption baseline. Diagnose any Stage 3 baseline failure before crediting the hook.
- Run `tools/scan.py` with the real detector at a committed CiCd candidate. Bind an unpublished Parties candidate to its exact committed object through the existing transport seam and include all registered peers. Compare 37 baseline paths, the added helpers, thresholds and verdicts. Record the report digest.
