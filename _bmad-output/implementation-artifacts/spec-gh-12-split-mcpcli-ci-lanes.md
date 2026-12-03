---
title: 'GH-12 Split McpCli CI into parallel product and live lanes'
type: 'feature'
created: '2026-12-03'
status: 'done'
baseline_commit: '4a649b50a90247e18f9f2360fdaa7ce2dc0c99a1'
route: 'dispatch'
review_loop_iteration: 1
context: ['{project-root}/AGENTS.md']
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Windows and macOS wait for the full serial Linux hook even though they need only shared CI and the staged Linux package pair with its discovery capture.

**Approach:** Prepare the central policy change from [issue #12](https://github.com/Hexalith/Hexalith.CiCd/issues/12). Keep shared CI as the prerequisite, run three independent Linux jobs after it, and fan out to Windows and macOS as soon as Linux packaging succeeds.

## Boundaries & Constraints

**Always:** Use the existing `hexalith.ci.v1` contract and current `v6.13.0` pin. Verify compatibility with `v6.11.3` in scratch only. Keep the four shared direct roots (`EventStore`, `Tenants`, `Parties`, `Platform`); Projects is initialized by the Linux live action only. Keep every gate blocking. Change central setup and its rendered config and workflow together. Leave existing nightly work intact.

**Never:** Change the schema, Builds pin, module-side actions or approval lists, weaken the census, or push or deliver the switch while the upstream census remains red. Retire the old module action only in a follow-up after green hosted acceptance. This run prepares the local candidate and does not publish it.

**Approved review decisions:** Keep `ciTimeoutMinutes: 360` and set `job-timeout-minutes: 30`, preserving the existing 350-minute whole-workflow release wait. Extend central duplicate-scan discovery for the split prepared Python calls and retained hook. Preserve fail-closed behavior and the unchanged coverage-gap ledger.

## I/O & Edge-Case Matrix

| Rendered job | Needs | Minutes | Contract |
| --- | --- | ---: | --- |
| `ci` | none | 30 | Guard, Release build and six ordinary suites; no hooks or Dapr/Aspire setup |
| `custom-linux-packages` | `ci` | 20 | Fresh preparation; emits `mcpcli-product-packages` with the source-bound receipt and byte-bound discovery |
| `custom-linux-conformance` | `ci` | 90 | Fresh preparation; 18-root census followed by standalone conformance |
| `custom-linux-live` | `ci` | 300 | Fresh preparation; Projects checkout, guarded boundary and remaining live checks, and smoke |
| `windows-windows-product`, `windows-macos-product` | `ci`, `custom-linux-packages` | 60 each | Fresh preparation; consume and verify the same packages and discovery bytes without waiting for either heavy lane |

</frozen-after-approval>

## Code Map

- `setup/Hexalith.McpCli.yml`: disable shared Dapr/Aspire and hooks. Enable both on each `ubuntu-latest` job. Remap the integration project exclusion to `linux-live`. Keep the existing platforms and give each `needs: [linux-packages]`.
- `tools/render.py`: reuse `execution_jobs` and tagged `desired_tree`. The native timeout override already takes precedence for shared CI. Tagged `Github/lib/release_state.py::dispatch_settings` derives the release wait separately.
- `tools/scan_discovery.py`: extend `native_python_command`/`action` for the three exact McpCli split roles. For active jobs prove the immutable Builds `Github/prepare` binding, ordered steps, matching job name, runner and local Dapr/Aspire, and no competing caller or protected overrides. Leave the existing active shared-hook proof intact. For dormant migration actions, require exact reviewed action bytes and no competing local callers, then trace the same scripts. Match the entire literal live Python version guard and feed its literal source to ordinary Python discovery. Never execute it or generalize computed calls.
- `tools/validate.py::check_module` checks action files, not census results. The staged actions and active hook coexist on McpCli main `2ac2ed19d71df24696f7e2a5522e33db70fff852`. Its [hosted census](https://github.com/Hexalith/Hexalith.McpCli/actions/runs/47058523089/artifacts/15696767215) failed (22 errors, 93 rejected, seven stale, 18 roots), receipt SHA-256 `d90a9f4ac28d5b19ca70d60a74c950fd00599668eb2b23e342fd413bdca27540`.

## Tasks & Acceptance

**Execution:**

- [x] `setup/Hexalith.McpCli.yml` and `rendered/Hexalith.McpCli/.github/{hexalith-ci.json,workflows/ci.yml}` — Apply, regenerate and verify the approved split. No other module output changes.
- [x] `tools/scan_discovery.py` and `tools/tests/test_scan.py` — Prove all prepared Python callsites through staging and cutover without losing static coverage. Test wrong tag/name, setup, environment, order, callers, dormant identity and modified guard. Compare exact McpCli discovery before and after a scratch delivered-file overlay without editing approvals.
- [x] `tools/tests/test_render.py` — Use isolated fixtures for a durable split-graph and release-wait regression. Also verify the actual candidate, including the tagged resolver and `check_module` against exact local `origin/main`, and verify Builds `v6.11.3` at CiCd `a8e8d0e8b5d7ff31fb4fdceeeb584d3974274370` in scratch.

**Acceptance Criteria:**

- Given either Builds/renderer pair, when the candidate renders and its tagged contracts read it, then the matrix, four shared roots and blocking behavior hold and release wait is 350 minutes.
- Given staged or switched McpCli on exact inputs, when the duplicate scanner traces the actions, then all proved Python entry points remain in scope without new diagnostic identities or bypassing unproved bindings.
- Given the module census is failing, when local verification finishes, then no delivery runs, the active hook remains in place remotely, and hosted acceptance is not claimed.

## Implementation Notes

- Use sibling `../mcpcli` for exact cached main and action bytes without remote operations. Both Builds tags are local. Projects is only a dedicated live preparation prerequisite. The separate Linux census can initialize it as one of its 18 roots.
- Baseline McpCli discovery has five YAML launcher errors and 69 Python occurrences. Do not equate the latter count with approved coverage: some identities already differ from the ledger. Record the compatibility delta without modifying unrelated diagnostics or approvals.

## Spec Change Log

- Pass 1 paused the exact-issue candidate to resolve release-wait semantics and scanner readiness. The three issue files were restored to the baseline. KEEP the verified graph, integration exclusion, four shared roots, active upstream old hook until delivery, and rollout holds.
- The user approved both the native timeout override and scoped scanner changes. Scratch renders at both pins already confirmed 30-minute shared CI and 350-minute release wait.

## Review Triage Log

| Finding | Verdict | Route | Evidence |
| --- | --- | --- | --- |
| Blind 1 — shared timeout also shortens release wait | high | intent_gap | Tagged Builds `Github/lib/release_state.py` derives `ci-wait-minutes` from `ciTimeoutMinutes`, capped at 350, and waits for whole `ci.yml` success. New-release resolution can time out while the required live job is still running. Both scratch pins rendered the native override and returned 350 minutes from the exact release resolver with a 30-minute shared job. |
| Blind 2 — central duplicate scanner cannot discover prepared Python | medium | bad_spec | `tools/scan_discovery.py` scans dormant actions. The native recognizer requires an enabled shared hook and has no path for standalone Linux jobs. Exact action commands in the discovery fixture add two legacy-hook diagnostics after the switch, while packages and conformance already have three unresolved calls after upstream staging. Preserve scanner coverage and fail-closed checks. |
| Blind 3 — central validation does not enforce green census | medium | reject | `check_module` checks declared files, not product results. The submitted work is a local candidate with an explicit human pre-delivery gate, and it does not change delivery authorization or request an automated rollout check. The census remains blocking. |
| Verification 1 — no durable platform-edge regression check | medium | patch pending loopback | Ordinary render parity and document validation accept a missing package dependency or an added live dependency. The one-off exact graph checks passed, but the next candidate needs runnable regression coverage for both platform edges. |
| Pass 2 blind 1 — legacy `action.yaml` bypass | medium | patch | The generic hook path accepts this spelling while the McpCli role lookup missed it. Apply the same caller proof to both spellings and reject ambiguity. |
| Pass 2 blind 2 — caller aliases | medium | patch | Lexical normalization alone cannot prove a local target lacks a symlink or gitlink component; self-repository-qualified action references also need recognition. Reject ambiguous targets and duplicate callers. |
| Pass 2 blind 3 — disabled or missing solution | medium | patch | The active proof must not certify a preparation that the tagged Builds composite does not perform. Test a valid solution and both invalid cases. |
| Pass 2 blind 4 — valid `on :` workflow syntax | medium | patch | The scalar remained a YAML 1.1 Boolean when whitespace preceded the delimiter. Use strict GitHub-style workflow Boolean resolution without dropping duplicate-key checks. |
| Pass 2 blind 5 — unbounded repeated inventory | medium | patch | The new path had no file/byte limits and retried after every exception. Use existing limits and memoize a failure for the current snapshot. |
| Pass 2 blind 6 — existing shared check still required alone | false | reject | McpCli main ruleset `27386900` enforces deletion and non-fast-forward only; readback shows no required status checks or enabled classic protection. The product workflow still fails on any required lane. |
| Pass 2 blind 7 — cross-lane seal removed | false | reject | Issue #12 explicitly approves standalone conformance without `--live-preparation`. The live job independently retains guarded source binding and full acceptance. The fixture copies upstream bytes. |
| Pass 2 blind 8 — cold runner budget unmeasured | medium | reject | Offline checks validate the requested budget, not cold-run wall time. This work remains unpublished and the agreed hosted acceptance is already a rollout condition. |
| Pass 2 edge 1 — alternate filename bypass | medium | patch | The generic `action.yaml` fallback skips the McpCli competing-caller inventory. Same root as pass 2 blind 1. |
| Pass 2 edge 2 — solution disabled | medium | patch | A job entry with disabled solution does not establish a prepared interpreter. Same root as pass 2 blind 3. |
| Pass 2 edge 3 — `on :` spelling | medium | patch | Trigger-key rewriting missed valid whitespace before the colon. Same root as pass 2 blind 4. |
| Pass 2 edge 4 — unrelated fixture named `action.yml` | medium | patch | Parse scanner-scope actions and workflow-reachable external wrappers; unrelated unreferenced test fixtures cannot call the migration actions. |
| Pass 2 verification 1 — future registration drift | medium | reject | The renderer fixture covers graph generation and the actual current candidate passed exact-input assertions on both pins. Adding a mandatory module-specific policy enforcement rule for future config changes is not part of this local switch. |
| Pass 2 verification 2 — active command mutation not tested | medium | patch | Mutation of the literal comparison survived all new tests. Add a negative active package or conformance invocation fixture. |

## Verification

- Run locked `tools/render.py` and `--check`, `tools/tests/test_render.py`, and `tools/tests/test_scan.py` via `run-with-temp`. Record fixture, exact-source scanner and tagged compatibility results. Require a green upstream census and green six-job hosted acceptance before retiring the hook.

- The exact renders, tagged config reader, shared test classification, release resolver and `check_module` passed against McpCli `2ac2ed19d71df24696f7e2a5522e33db70fff852`. Builds v6.13.0 `46ccf74424acb17366f556aec3222ad2b6c8d99f` used CiCd `94af83a4c8434c69ec1baed730f7dcdf5c848584`; v6.11.3 `e66d782a769ac98afca6ee347171de2df1137198` used the scratch compatibility baseline above. Both confirmed 30-minute shared CI and 350-minute release wait.
- The staged tree and both scratch delivered-file overlays (`0965089087df9831d7a36bdd38f1590495ee2d0a`, `ec535c83409a0f29a080baefbae2726836e8b3fb`) produced 48 byte-identical selected sources and the same 69 Python diagnostics (identity SHA-256 `217f2200df0d0ca0f6282a6ec9fa3b44b4e33fff5d24e1e7f1a254afd0beb13e`). Only five launcher errors disappeared. The unchanged ledger still does not match 24 existing Python occurrences. This is a discovery comparison, not a hosted duplicate-scan verdict.
- Passed 244 locked scanner tests (log SHA-256 `0a37facf9cfb6f3a1d941e29907c13ad677e2c1e7d55812e81091e6ffb8a568e`), 54 renderer tests (`9edb77171c5464413b49b55d2ac7965466de2412ba7b9eaafcb6de33bbea73fa`), 40 repository-input tests, and nine McpCli product and live-lane fixture tests.
- After review fixes, exact staged/current `ece669c36900a884b30fcc8f831de2cd74221603` and staged/compatibility `e6a290e7440c3bb8eef8deb3d15f77660b4a0fc7` discovery comparisons again preserved 48 sources and 69 diagnostics. Render parity, 54 renderer tests (log SHA-256 `4f86324445e6606e848dc85f0f7f7d8312b70018c3158fb7b9b1336b67c4e9c8`) and 40 repository-input tests (`1cbb907fbd2e87e3d907d6109cf05164d3bc42e5b392cfafcf5cffe5609f7015`) passed on the final candidate.
- All 249 locked scanner tests passed after review fixes (log SHA-256 `9cfb772a54fc249dcdd9bed09d154ef6cff00676e21d5dc49931ec77b4d6d1b6`). Final setup, rendered JSON and rendered workflow blob IDs are `e5536d5a61389fa9500196bad869d4fd715e241f`, `c2b005768855c0e7f7970133fe304eb678890a8b` and `5fab69fd8b6e14f80ab93e1466581deea8a8af1d`.
