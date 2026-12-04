---
title: 'Delivery: the single write path into modules'
type: "feature"
created: '2026-11-14'
status: "done"
baseline_commit: 58341fa67826946b5e09538c74c61547aca7583d
baseline_revision: "6d229cab21a30887722e1e1ed58088bb134daad7"
review_loop_iteration: 1
followup_review_recommended: false
context:
  - '{project-root}/_bmad-output/initiative-cicd/tickets/epic-cicd/epic-cicd.md'
  - '{project-root}/_bmad-output/initiative-cicd/architecture-cicd-2026-11-07/architecture-cicd-2026-11-07.md'
warnings: [oversized]
deferred: []
ticket: 7
v6_key: "7"
---

## Migrated acceptance contract

Ticket requirement trace — R4, R6, R8. This is the v7 mapping of the original scope, not new verification evidence.

Add the deliver job to deliver.yml, in environment cicd-app: after validation it runs the App per-module checks, advances each passing module's delivered/<Repo> ref only forward, then re-applies the render at every existing ref with Builds' library, even when the global checks fail, and pushes one build(cicd) commit with an App token when there is a diff, on push, hourly at minute 47, and by hand (R4, R6, R8; AD-6, AD-7). Runs on main are never cancelled, each run uploads delivery.json, a skipped module keeps its previous ref and is reported, and the 26-hour nightly freshness check applies only once nightly.yml has run.

Original v6 acceptance and handoff (story 7)

Work in this repo. The App key stays in cicd-app and never enters a module, Builds, or an agent session; the deliver job runs only stdlib Python, git, and SHA-pinned actions (AD-7). Delivery starts only once builds-version ships the perimeter schema and library.


<intent-contract>

## Intent

**Problem:** `deliver.yml` validates desired state but has no writer. Modules need one delivery path that advances accepted state only after their checks pass and repairs their previously accepted state even when the candidate fails validation.

**Approach:** Add the main-only `deliver` job and stdlib controller. Advance each eligible `delivered/<Repo>` ref forward, apply every existing valid ref's committed render through that ref's released Builds perimeter library, and report every result in `hexalith-delivery/delivery.json` (CAP-4, CAP-6, CAP-8; AD-3–7, AD-10).

## Boundaries & Constraints

**Always:** Work in this superproject. Keep exactly the existing `validate` job plus the new `deliver` job. Preserve main push, PR, hourly minute 47 and manual triggers, main concurrency group `deliver` without cancellation, and cancelling `deliver-validate-<ref>` elsewhere. Run delivery only on `refs/heads/main`, after validation regardless of its result, in `cicd-app`. A manual cancel stops further mints, ref advances and module writes, while the report is still finalized and uploaded (review-1 decision). Consume bounded JSON, committed Git objects and anonymous live-main reads. Isolate failures per module and retain accepted refs on skipped updates. Repair accepted state even on failed globals. Use each ref's exact acceptable Builds tag and all perimeter entries. Preserve foreign product content. Upload one report on every entered delivery run, including empty registry and recoverable setup/runtime failures.

**Never:** Retrieve the App private key into this session, a local credential, Builds, a module, fixtures, logs or an artifact. Only the SHA-pinned mint action in the `cicd-app` job receives it. Privileged execution consists of `python3 -I` with stdlib-only CiCd/tagged Builds scripts, Git and SHA-pinned actions. Do not import renderer/validator/global-check modules, parse setup/workflow YAML, execute module code/hooks/filters, recurse submodules, extract downloaded artifacts, run uv/npm/lints/tests, sign App JWTs, or use personal tokens there. Never force-push, rebase a generated commit, deliver an unaccepted render to a skipped module, deliver to Builds, or write a module that has no accepted ref. This story adds infrastructure, not production setup files, onboarding, nightly scheduling, publication or the later instruction/deny policy.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
| --- | --- | --- | --- |
| Advance and apply | Global verdict true; anonymous and App checks pass | Create/advance accepted ref to exact candidate; apply complete accepted perimeter to live module main; one `build(cicd): …` commit only if its tree changes | Record accepted and pushed full SHAs |
| Idempotence | Live main already matches accepted perimeter | Preserve module head; no commit or push | `unchanged` |
| Candidate rejected for one module | Anonymous/App check fails | Keep its previous ref and repair from it; healthy siblings advance and deliver | Name skipped check; aggregate run fails |
| Failed/missing/malformed global verdict | `global` is false, or verdict is missing/malformed | No App precondition checks or ref advances; repair every valid existing ref using trusted accepted tools | Aggregate run fails; no rejected candidate tools execute |
| No accepted state | Module has no ref | No files delivered; eligible passing module may first obtain its accepted ref | Report `no-ref` when not accepted; failed checks remain failures |
| Old run or ref race | Candidate does not descend from current ref | Never move backwards or sideways; report `superseded by <full-sha>` and apply current accepted state | Supersession alone is not a failure; other failures still dominate |
| Invalid accepted ref | Target is not ancestral to current CiCd main | Name and exclude that ref from application and trusted-tools selection; continue other modules | Aggregate run fails |
| Concurrent product push | Module main changes between fetch and push | Refetch, rebuild index from new main and reapply; initial attempt plus at most three reapplications | Exhaustion fails this module; no force/rebase; preserve concurrent product commits |
| Unusable Builds release/source | Unacceptable release, missing perimeter capability or clone/tag mismatch | Fail before executing that tag's code or writing its module | Continue siblings; preserve accepted ref |
| App unavailable for one module | Its scoped mint or authenticated operation fails | Record module failure; continue other slots; never broaden token scope | Existing ref remains; no unauthenticated write |
| Nightly freshness | Hourly event; nightly history absent, fresh or older than 26 hours | Valid empty history, or a nightly workflow absent from a successful workflow-inventory read, exempts freshness (review-1 decision); age exactly 26 hours passes; older fails while repairs still run | API/authorization/malformed-data errors are failures, not absence |

</intent-contract>

## Code Map

- `.github/workflows/deliver.yml:1` — only `validate` exists. Triggers, cache mode, concurrency and read-only permissions already meet the contract. `jobs.validate.outputs.verdict` forwards `steps.validate.outputs.verdict`; preserve failure-output propagation.
- `tools/validate.py:139` / `emit_verdict:167` — exact handoff is `{"global": boolean, "modules": [sorted passing setup stems]}`. A global failure can coexist with passing module names. This list is not the registry. Invalid/missing output is conservatively global-failed.
- `tools/render.py:326` — registry filename rules and Builds exclusion; reproduce only filename enumeration from committed objects in the stdlib writer. `tools/validate.py:106` already owns anonymous action/submodule checks. Do not rerun or import these dependency-bearing tools in delivery.
- `tools/check_global.py:66,301,355` — perimeter capability preflight, acceptable-tag predicates and automatic discovery of locked `tools/tests/test_*.py`. Read-only design references; import transitively loads Jinja2/PyYAML/jsonschema. New suites automatically join validation.
- `builds-version` — `v5.1.0`. Fresh read-only verification on 2026-11-14 found published immutable bot release `443617691`, tag source `9ebc31f606bc02f8a0ec2f1ec344127e2468c6b4`, matching remote/local tag and ancestor of live Builds main. That released tree ships the perimeter schema/loader/library: the delivery-start prerequisite is currently satisfied. Recheck at runtime; never infer capability from mutable checkout HEAD.
- **At `v5.1.0`**, Builds `Github/lib/perimeter_config.py:174` — `load_bytes(data, *, source=...)`; schema resolves relative to exported trusted source. Keep `Github/lib/` and `schemas/` layout.
- **At `v5.1.0`**, Builds `Github/lib/perimeter.py:64,99,685,721` — `Git(repository, *, index_file=None)`, `Snapshot(git, ref)`, `compare(document, actual, *, expected, rendered_root, builds, selected=None)`, `apply(document, repository, *, expected, rendered_root, builds, selected=None)`. Apply writes only the index; delivery owns acquisition, commits and pushes. Use every entry, without restore's selection exclusions.
- **At `v5.1.0`**, `perimeter.py:774` constructs a plain internal `Git`, losing an adapter subclass. Sanitize the entire Python process before importing/calling tagged code; hardening only an outer subclass is insufficient.
- Current Builds `Github/lib/restore.py:82,139,254` and `expected_state.py:51` — design references for private Git/index, anonymous acquisition, nonexecuting Git and scoped authenticated push. Current submodule HEAD is `14f87f2dc5dfce9832154b9fd3aa8159fe3ab73c`; its newer code must not substitute for released `v5.1.0`. Do not invoke restore policy or copy its exclusions/CI dispatch into delivery.
- `tools/tests/test_validate.py:51` — disposable Git workspace patterns; Builds `Github/lib/tests/test_restore.py` and `Github/lib/tests/test_expected_state.py` — behavioral isolation/race patterns. Read-only references.
- `setup/README.md` — current render/validation operations, deliberately empty production registry and deferred story-10-2 policy. Extend with delivery/report/bootstrap maintenance instructions; do not create adoption evidence.
- All 21 prior story specs were examined through delegated continuity investigation. They are `done`, with completed execution lists. Relevant decisions are distilled above; their historical unfinished notes do not reopen completed work. The guard and release consume the accepted ref; restore skips workflows and transition-sensitive entries, making full delivery repair necessary. Cross-repository `$/` qualification remains first-adoption work.

## Tasks & Acceptance

**Execution:**

- [x] `tools/delivery_runtime.py` — add bounded JSON/HTTP and Git adapters plus exact-tag acquisition. Use canonical fixed GitHub remotes/endpoints, identity checks, pagination/time/size caps and no redirects. Reproduce acceptable-release validation without importing dependency-bearing tools. Before cloning/executing each ref's Builds version, verify published immutable bot release, peel annotated tags, verify ancestry to live Builds main, require released perimeter capability and verify acquired tag object/peeled source. Export regular source/schema blobs from Git objects.
- [x] `tools/delivery_bootstrap.py` — add a minimal stdlib selector, initialized failure report and safe JSON state/output handling. Fetch live CiCd main and all `delivered/*` refs without executing their contents. Verify candidate identity/ancestry and parse the exact verdict with strict types, duplicate-key rejection and limits. Accept advancing names only from candidate committed `setup/*.yml`. Treat missing/malformed verdict as global-failed. Choose candidate tools only for a valid true global verdict; otherwise choose the first valid delivered target encountered in `git rev-list --topo-order main` (newest first). Invalid refs are recorded and excluded. Materialize only regular trusted `tools/` blobs into private storage and invoke selected scripts through `python3 -I`. No valid source, or missing controller at that source, produces a failed report and zero writes, with no candidate fallback.
- [x] `tools/deliver.py` — add initialize/module/finalize operations over private bounded JSON state. Enumerate repair targets from all existing delivered refs, unioned with candidate registry on a passing global verdict; on failed globals use accepted-source registry for discovery and never let rejected setup changes suppress existing repairs. Reject Builds and malformed identities. On passing globals perform exactly the App-readable checks below, intersect with anonymous passing names, and create/advance each eligible ref only forward to the validated full candidate SHA. Re-read after races and before applying; record supersession. Keep rejected modules' refs. Process all valid accepted refs even after sibling/global failures.
- [x] `tools/delivery_runtime.py`, `tools/deliver.py` — implement isolated module transactions with a shallow filtered no-checkout/sparse object acquisition, private bare Git storage and index, no submodule recursion, hooks disabled, LFS smudge disabled and no inherited config/helpers/attributes/credentials. Capture tokens privately, then replace the process environment before loading tagged code. Read committed main into the index, apply/recompare all perimeter entries using that ref's tagged library, compare trees, and `commit-tree` with fresh main as sole parent. Push with a process-local `http.https://github.com/.extraheader`, never argv/URL/files. Retry only genuine non-fast-forward races after a changed main, at most three reapplications; auth/transport failures remain failures. Preserve foreign files/partial content and do not parse malformed whole module files before replacing them.
- [x] `tools/deliver.py` — add hourly nightly-freshness checks and report reduction. For schedule events use the latest main `nightly.yml` run's UTC creation time, regardless of conclusion; valid empty workflow/run history means not activated. A nightly workflow missing from a successful inventory read is not activated: GitHub retains workflows that ran in the inventory after their file is deleted, so never page repository-wide run history. Authorization failures cannot exempt freshness. Keep repairing if stale or unreadable. Accumulate all failures; finalize report before returning aggregate nonzero.
- [x] `tools/tests/test_delivery_runtime.py`, `tools/tests/test_deliver.py`, `tools/tests/test_delivery_bootstrap.py` and adjacent locks — test the matrix through executed entrypoints, disposable real Git remotes, bounded HTTP fixtures and fake clocks. Export the actual local `v5.1.0` library/schema blobs for compatibility cases; do not replace them with current HEAD or a fake perimeter engine. Exercise all nine entry kinds, malformed whole/partial content, whole-directory extras and modes, foreign partial preservation, zero-diff second run, invalid refs/tag identities, poisoned Git/Python environment, nonexecuting hooks/clean filters, per-module errors, forward/equal/stale/racing refs, retry parentage/exhaustion and token-age failures. Matrix scenarios must observe final remote refs/trees, absence of marker execution and actual report bytes.
- [x] `tools/delivery_bootstrap.py`, `tools/delivery_runtime.py`, `tools/deliver.py`, `.github/workflows/deliver.yml` — commit the tested bootstrap/runtime/controller sources first in this superproject, obtain their canonical full commit SHA directly with `git rev-parse HEAD`, and make that source remotely fetchable before enabling delivery. Then edit the workflow to check out the bootstrap from that literal immutable source SHA into a dedicated sparse path. Never bind the selector to the candidate or a moving ref. This two-change ordering supplies the concrete trust anchor; no fabricated hash or unbound placeholder may ship.
- [x] `.github/workflows/deliver.yml` — add exactly one main-only `deliver` job with `needs: validate` and a `!cancelled()` dependency-result condition (any validation result, but not a cancelled run). Keep `permissions` minimal, `cache-mode: none`, credentials unpersisted, no nested submodules and a 40-minute hard timeout. Invoke the immutable selector with `python3 -I`; pass expressions through `env`/action inputs. Implement 17 sequential ordinal module slots for the canonical 17-module scope, with repo names supplied exclusively by selector JSON outputs. No second module-name list. Ref/registry union overflow fails before writes and still reports. Empty slots skip minting entirely. Each occupied slot has its own pinned mint action with explicit owner/repository/permissions, followed by selected controller processing; a failed mint or controller must not suppress later slots. A failed CiCd-scoped mint blocks ref writes but still permits independently authenticated repairs. A finalizer reduces failures only after all slots, and an always-run pinned upload publishes exactly `hexalith-delivery` containing `delivery.json`. The immutable bootstrap supplies fallback reporting/finalization when selected tools are unavailable, so a missing source cannot suppress the failure artifact.
- [x] `.github/workflows/deliver.yml`, `tools/delivery_runtime.py` — use a separate CiCd-scoped token for accepted refs and nightly reads, with Contents/Workflows write and Actions read. Per-module tokens hold Contents/Workflows write and Administration read when App checks are needed; repair-only execution omits unnecessary Administration access. Mint only through `actions/create-github-app-token@64ab729a6294000f5aa4a4bc0b73d1f32bc45510` (`# v3.3.0`) with explicit `owner`, nonempty `repositories` and `permission-*`. Only that action receives `HEXALITH_CICD_APP_PRIVATE_KEY` and `HEXALITH_CICD_APP_CLIENT_ID`. Bound all operations by a 36-minute soft deadline, reserve report/upload time, and reject token use beyond 50 minutes from minting using conservative monotonic age accounting. Do not persist token values in JSON state. Use pinned checkout `3d3c42e5aac5ba805825da76410c181273ba90b1` and upload `cf430e030ddbb5b0abf93d22962f4752f3646cd9` with version comments.
- [x] `tools/tests/test_delivery_workflow.py` and its locked PEP 723 dependencies — add an executable no-secret harness that parses the real workflow, evaluates its relevant job/step/output/condition mappings and runs actual script commands with external actions substituted at their invocation boundary. Demonstrate main delivery after success/failure/missing validation, PR exclusion, individual mint failure, controller failure isolation, empty slots, overflow, source pinning and artifact upload after errors. Observe execution and resulting report/ref changes, rather than assert YAML source spelling. Confirm controller imports succeed under `python3 -I` without third-party site packages.
- [x] `setup/README.md` — document report fields, trusted-source selection, ordinal capacity, bootstrap SHA maintenance, failures, runtime prerequisite and token/key boundaries. Run focused tests on Python 3.12 and runner Python, existing tool suites and global checks outside `cicd-app`. Leave all module and Builds sources unchanged.
- [x] `_bmad-output/specs/spec-cicd/evidence/7/verification.md` — after the implementation's main push activates the workflow, read back its exact-source run/job conclusions and download/inspect the authenticated `hexalith-delivery` report. Record full source/run/artifact identities and confirm the empty production registry causes no module/ref writes. Keep this hosted integration proof separate from disposable multi-module race/failure tests; do not create setups or retrieve the App key for qualification.

**Review-1 fixes (in place on the committed implementation; bootstrap pin `03d130f82366dec8ed70a21a14177ae55ea09ca1` unchanged — no fix touches `tools/delivery_bootstrap.py`):**

- [x] `tools/delivery_runtime.py` (G1) — `API.get` rejects `../../../../specs/spec-cicd/stories`/`../../../../specs/spec-cicd` *segments* of the pre-query path instead of any `../../../../specs/spec-cicd` substring, so the Builds `compare/<sha>...<sha>` request is accepted and `/repos/Hexalith/x/../y` still refused.
- [x] `tools/tests/delivery_support.py` (G1, G11) — replace the fixture `API` class that overrides `get`/`pages` with a fake urllib opener behind the real `rt.API`: serve the same fixture JSON by path and query (paginated `total_count` wrappers, Dependabot absence as HTTP 404, `fail_app` as HTTP 403, `config["api"]` overrides as status/body), and record each request with its `Authorization` header. Every controller and workflow test then crosses the real path guard, JSON limits and pagination.
- [x] `tools/tests/delivery_support.py` (G12) — set `uploadpack.allowFilter=true` and `uploadpack.allowAnySHA1InWant=true` on every fixture bare remote so `--filter=blob:none` is honored; assert in one controller test that a module acquisition is really partial before apply.
- [x] `tools/deliver.py`, `tools/tests/test_delivery_runtime.py`, `setup/README.md:234-235` (G2) — remove the repository-run fallback in `nightly`: a missing workflow is `not-activated`. Update the nightly unit test and README wording.
- [x] `.github/workflows/deliver.yml`, `tools/tests/test_delivery_workflow.py` (G3) — job `if: ${{ !cancelled() && github.ref == 'refs/heads/main' }}`; the CiCd mint, initialize and every permit/mint/process step use `!cancelled()`; select, finalize and upload keep `always()`. Let the harness cancel after a chosen step and show that later mints/processes are skipped, finalize marks unstarted rows failed, the upload still runs and the untouched module remote is unchanged.
- [x] `tools/delivery_runtime.py`, `tools/deliver.py` (G4) — every Builds rejection reason names the cleaned tag and, where applicable, the mismatching object SHAs or the missing capability path; extend the existing bad-release, tag-mismatch and missing-capability tests to assert them.
- [x] `tools/tests/test_deliver.py` (G5) — failed global with the validator's real shape `{"global": false, "modules": [all names]}` after a candidate render change: refs unchanged, advancement `skipped`, module trees equal the accepted render, no App-check request recorded.
- [x] `tools/tests/test_deliver.py` (G6) — one case per closed App check (installation inventory without the repo, missing/inactive/extra-rule/extra ruleset, retention 30, CodeQL `configured`, Dependabot 200): that module skips advancement with a reason naming the check while its sibling advances.
- [x] `tools/tests/test_delivery_workflow.py` (G7, G8) — record each mint's inputs and each process step's `MODULE_TOKEN`/`--slot`. Assert `permission-administration` is `read` on checking runs for registry slots (and `''` on repair-only runs), and run a 17-module capacity scenario where every slot's mint repository, received token and `--slot N` match `slot_NN` and every row is processed.
- [x] `tools/tests/test_delivery_workflow.py`, `tools/check_global.py` (G9) — the checkout substitute copies exactly the step's `sparse-checkout` paths, taking bytes from `<source_sha>:<path>` when that object exists locally. Add an online `check_global.py` check that reads both bootstrap files at `source_sha` through the contents API with the read-only token and compares them with the manifest hashes.
- [x] `tools/tests/test_deliver.py` (G10) — assert the delivered commit's subject `build(cicd): apply <accepted> from Hexalith.CiCd`, author/committer `github-actions[bot] <41898282+github-actions[bot]@users.noreply.github.com>` and sole parent equal to the previous module head.
- [x] `tools/tests/test_delivery_runtime.py` (G11) — assert a token-bearing `Git.run` environment carries exactly `http.https://github.com/.extraheader = AUTHORIZATION: basic base64(x-access-token:<token>)`, `API.get` sends `Authorization: Bearer <token>`, and the production `Transport().remote()` is `https://github.com/Hexalith/<repo>.git`.

**Acceptance Criteria:**

- Given a passing candidate and multiple modules with mixed checks, when the real main delivery path runs, then only eligible accepted refs advance, rejected refs stay fixed, every valid existing ref is reapplied, foreign module content remains, each changed module gets one `build(cicd)` commit pushed with its scoped App token and the artifact exposes both successful repairs and failures.
- Given a failed or absent global verdict and drift in accepted modules, when the same workflow runs, then it uses an immutable selector and newest accepted tools, executes no rejected-candidate tools/App checks/ref advances, repairs all valid accepted renders and uploads a report while failing the run.
- Given invalid/nonancestor accepted refs or a rejected/unavailable Builds tag, when delivery runs, then those sources execute no code and write no module; valid siblings continue, and the report names every rejected identity.
- Given PR, main push, hourly and main manual events, when the executable workflow harness dispatches them, then PR performs validation only, all main events reach the post-validation App job, main delivery is not cancelled by validation runs, and every entered delivery execution attempts the single report upload.
- Given repeated delivery and concurrent product/ref updates, when the controller applies accepted state, then unchanged modules receive no commit, accepted refs never retreat, race retries preserve the newer product parent, and exhausted or non-race write failures leave an explicit failed result.
- Given the selected release lacks the perimeter schema/library, or a scoped mint fails, or untrusted configuration attempts command execution, when delivery proceeds, then the affected writes fail closed, other eligible modules continue, and the App key/tokens never appear in module trees, state, artifacts or diagnostics.
- Given an hourly run before nightly history exists, at exactly 26 hours and beyond 26 hours after a recorded run, when freshness is evaluated, then only the last case is stale; failed/cancelled nightly runs count as runs, API failures are reported separately, and repair still executes.
- Given the implementation is active on main with the current empty production registry, when its exact-source hosted delivery finishes, then its actual Actions artifact contains the final report, the job conclusion agrees with that report, and no module or accepted ref has been written.

## Spec Change Log

- **Review 1 (2026-11-14), in-place loopback chosen by the human.** Triggers: B3/E2/E3/E14 (`bad_spec`, G2: the nightly fallback paged all main runs and hits GitHub's 1,000-result cap within weeks) and B6/E1 (`intent_gap`, G3: `always()` let writes continue after a manual cancel). Amended: the frozen Boundaries and nightly matrix row record the human's decisions (cancel stops writes; missing-from-inventory means not activated); the nightly task and the deliver-job condition were reworded; review-1 fix tasks were added for G1–G12. Known-bad states avoided: hourly runs permanently failing freshness; an uncancellable delivery; production Builds acquisition always refused by the path guard (T1). The human declined the literal revert-and-re-derive because the implementation is committed, live on main and hosted-qualified. KEEP: everything else in the committed implementation — the two-job layout, 17 ordinal slots with selector-supplied names, the immutable bootstrap pin `03d130f82366dec8ed70a21a14177ae55ea09ca1`, the report contract, private-state and token isolation, the closed App checks, retry rules, the real v5.1.0 engine and disposable remotes in tests, and the exact-source hosted evidence for `4eef1f4ab257dadf5836d9cbc7b395a99784721f`.

## Review Triage Log

Review 1 (2026-11-14) of baseline `6d229cab21a30887722e1e1ed58088bb134daad7` through `dd72116022ecc9892987d84846f8cbde91266260`. Layers: blind (B), edge-case (E), verification-gap (V, pre-verified); T = found during triage verification.

| ID | Location | Claim | Verdict | Route | Evidence |
| --- | --- | --- | --- | --- | --- |
| T1 | `tools/delivery_runtime.py:248,392` | API path guard rejects the Builds `compare/<sha>...<sha>` request | high | patch (G1) | `".." in path` is true for the compare URL. The fixture API replaces `rt.API.get`, so no test reaches the guard. A scratch run of the real `Transport.builds("v5.1.0")` raised `noncanonical GitHub API path`. Every production acquisition, and so every repair and advance, fails. |
| B3, E2, E14 | `tools/deliver.py:99-104`; `tools/delivery_runtime.py:25,288-293` | The nightly fallback pages every main run; it fails after 1,000 or 2,000 runs | high | bad_spec (G2) | `nightly.yml` is absent from the live inventory, so every schedule run takes the fallback. Docs cap branch-filtered results at 1,000; `MAX_PAGES` caps at 2,000; an incomplete inventory raises. CiCd has 17 main runs today, and the hourly schedule adds 24 a day. |
| E3 | `tools/delivery_runtime.py:282-283` | A changing `total_count` mid-paging spuriously fails freshness | medium | bad_spec (G2) | Same unbounded live run listing. Beyond 100 runs, any run created during paging raises `paginated API inventory changed`. |
| B6, E1 | `.github/workflows/deliver.yml:64-606` | `always()` lets mints and module writes continue after a manual cancel | medium | intent_gap (G3) | Docs: `always()` "returns true, even when canceled". The task asks for an "unconditional dependency-result condition"; the architecture says main runs "are never cancelled" (concurrency). Whether an operator cancel must stop writes is not captured. |
| E16 | `tools/delivery_runtime.py:366-406`; `tools/deliver.py:124-126` | Builds rejection reasons omit the rejected tag/object identities | medium | patch (G4) | AC 3 requires the report to name every rejected identity. Messages such as `Builds acquired tag/source identity mismatch` name none. |
| V1 | `tools/deliver.py:258` | Failed-global advancement gate untested with the validator's real `global:false` + names shape | medium | patch (G5) | Pre-verified: deleting `state["global"] and` passes all suites; the probe advanced both refs to a rejected candidate. |
| V2 | `tools/deliver.py:31-78` | Closed App checks have no negative cases | medium | patch (G6) | Pre-verified: returning before the ruleset enumeration passes all suites. |
| V3 | `.github/workflows/deliver.yml:135…` | Administration-read on checking mints is never asserted | medium | patch (G7) | Pre-verified: replacing all 17 expressions with `''` passes the harness. |
| B8, V4 | `.github/workflows/deliver.yml:174-609` | Slots 3–17 are never executed or structurally checked | medium | patch (G8) | Pre-verified: three cross-slot miswirings pass the harness. Current wiring is consistent. |
| B9, E12, V5 | `tools/tests/test_delivery_workflow.py:108-122`; `tools/tests/fixtures/delivery-bootstrap.json` | The bootstrap pin check trusts its own manifest and ignores `sparse-checkout` | medium | patch (G9) | Pre-verified: the hashes match `03d130f` today, but the manifest is compared only with the working tree. |
| V6 | `tools/deliver.py:205-206` | Delivery commit subject, identity and parentage are not asserted | medium | patch (G10) | Pre-verified: a `fix:` subject passes all 14 controller tests. |
| V7 | `tools/delivery_runtime.py:160-170,258,320` | Authenticated header, Bearer token and production remote are never observed | medium | patch (G11) | Pre-verified: changing the header scope and name passes all suites. |
| E15 | `tools/tests/delivery_support.py:221` | `file://` fixture remotes ignore `--filter`, so partial-clone lazy fetch is unqualified | medium | patch (G12) | Reproduced: the fetch warns `filtering not recognized by server, ignoring` and transfers every object. |
| E4 | `tools/deliver.py:77-78` | Dependabot endpoint may return 200 `{"enabled":false}` for a compliant repository | maybe-false | defer (high if true) | Docs document 200 = enabled and 404 = not enabled, but the 200 schema carries an `enabled` boolean. The CiCd-agent token gets 403. Settle by reading the endpoint with Administration-read on a repository with alerts on and security updates off. |
| E13 | `tools/deliver.py:190,271`; `tools/delivery_runtime.py:400-412` | Per-slot Builds re-acquisition exhausts the 36-minute budget | maybe-false | defer (medium if true) | A real v5.1.0 acquisition took 26–27 s from the dev host (57 lazily fetched blobs), twice per eligible module. That is about 15–20 min for 17 modules, not shown to exceed 36 min. Settle by timing a multi-module hosted run. |
| B1, E6 | `tools/delivery_bootstrap.py:110,126-142`; `tools/deliver.py:251-252` | A registered module with an invalid ref gets a slot and a generic controller failure | low | rejected | Real, but it only adds a generic reason and an unused scoped mint to a run that already fails for the invalid ref. The fix needs the pinned bootstrap (a re-pin). |
| B2, E10 | `tools/delivery_bootstrap.py:161,171`; `.github/workflows/deliver.yml:66` | Finalize/upload time is not reserved past the 36-minute soft deadline | low | rejected | A successful slot can end after 36:00 only within the 1-second minimum Git timeout. A job overrun needs a ~3-minute checkout plus a ~3-minute upload. The fix changes the pinned bootstrap. |
| B4 | `.github/workflows/deliver.yml:138…` | A budget-skipped slot is reported as a mint failure | low | rejected | Occurs only in the 35–36 minute window. The reason text is misleading, but the run fails correctly. |
| B5 | `tools/delivery_runtime.py:415-439` | Tagged Builds code shares the process with the scoped tokens | — | rejected (intent) | The intent names "tagged Builds scripts" as privileged execution, and the Code Map requires sanitizing the whole process before calling tagged code. Release acceptance is the trust boundary. |
| B7, E5 | `tools/deliver.py:57-60` | Ruleset `update` parameters would reject a valid `v*` ruleset | false | rejected | Live Builds `v tags` (26812219), Platform tag (24657570) and CiCd `delivered` rulesets return `{"type":"update"}` with no parameters. |
| B10 | `tools/deliver.py:314-319`; `tools/delivery_bootstrap.py:170-183` | Controller crashes leave no diagnostic class | low | rejected | Child diagnostics are deliberately not relayed, and in-try failures are already recorded. The fix adds new reporting paths. |
| B11 | `tools/delivery_runtime.py:48-52` | `Hexalith.CiCd` and Git-invalid names are not reserved | low | rejected | Needs a committed `setup/Hexalith.CiCd.yml` or a dot-prefixed setup. The same rule pre-exists in `tools/render.py:327`. The fix is a new guard. |
| B12 | `setup/README.md` | No recovery runbook for persistent failures | low | rejected | Every failure mode is reported. A runbook is additive documentation. |
| B13 | `_bmad-output/specs/spec-cicd/evidence/7/verification.md:7,36,61-64` | Stale counts and workstation details | false | rejected | The 12-test table records that run, and the audit section records the later 14. The profile path is documented provenance. |
| E7 | `tools/delivery_bootstrap.py:170-172` | Timeout kills Python only; an orphan Git push may land | low | rejected | Needs a module taking over 10 minutes or an exact-deadline race. The fix adds process-group handling to the pinned bootstrap. |
| E8 | `tools/deliver.py:166-167,213` | `[remote rejected]` lock races are not retried | low | rejected | A narrow server-side race, reported as an explicit failure. The next hourly run repairs it. |
| E9 | `tools/delivery_runtime.py:354-358` | An empty module repository can never receive a first delivery | low | rejected | The canonical scope is 17 existing repositories with `main`. |
| E11 | `tools/delivery_runtime.py:395-396` | A null `base_commit` raises `AttributeError` | low | rejected | Still fails closed, because the exception is caught per slot. Only the reason text differs. |

## Design Notes

**App-readable checks are deliberately closed.** With each module's scoped token verify installation accessibility, exactly active AD-21 `main` branch and `v*` tag ruleset targets/conditions/rules, code-scanning default setup `not-configured`, Dependabot security updates disabled, and artifact/log retention exactly 90 days. Enumerate inherited rulesets and details, comparing semantic sets rather than names/IDs/order. Main has deletion/non-fast-forward rules; `v*` has update/deletion rules. Ignore hidden `bypass_actors`; all other onboarding preconditions remain manual. Do not add environment, immutable-release, credential or nuget.org checks to delivery.

**Token isolation within two jobs.** One mint naming every setup repo can fail collectively if one installation entry is missing. Seventeen ordinal slots avoid this and keep a single final report without introducing extra jobs or parsing YAML in the App job. Never invoke the mint action with owner plus empty repositories: that widens scope to the installation. Per-slot errors are accumulated; finalization is the only ordinary aggregate-failure exit. A scope/mint failure cannot authorize advancing that module's ref.

The validator job can fail because one module failed while still emitting `global: true`. Use the well-formed global field to select advancement versus replay; a failed job conclusion alone must not suppress eligible siblings. Missing or malformed output always selects replay.

**Report contract.** Write JSON atomically from bootstrap onward. Include run ID/attempt/event, full candidate SHA, tools-source SHA (nullable when unavailable), global verdict, overall failure reasons, freshness result, and a deterministic row per discovered module. Each row includes repository, accepted ref SHA (nullable), advancement result (`advanced`, `unchanged`, `superseded`, `skipped`, `failed`), application result (`pushed`, `unchanged`, `no-ref`, `failed`), pushed module SHA when any, retry count and sanitized check/error reasons. Separate advancement from application: a skipped/superseded module can still receive a repair, and nightly must be able to identify every pushed commit. Failed global/module checks or a failed push make the run fail even when repairs succeed. Supersession and a legitimate empty registry alone do not.

**Endpoint-specific absence.** The Dependabot security-updates check documents HTTP 404 for disabled. Accept that response only alongside successful scoped installation and Administration-protected metadata reads; never reinterpret generic 403/404 authorization failures as compliant configuration. Cap JSON bodies/pagination, reject redirects, redact tokens and escape diagnostic controls. Existing session auth was verified as the CiCd-agent profile with no token overrides; no maintainer profile or App key was used.

Primary API references checked during planning: [pinned mint interface](https://github.com/actions/create-github-app-token/blob/64ab729a6294000f5aa4a4bc0b73d1f32bc45510/action.yml), [installation repository access](https://docs.github.com/en/rest/apps/installations#list-repositories-accessible-to-the-app-installation), [ruleset detail](https://docs.github.com/en/rest/repos/rules#get-a-repository-ruleset), [CodeQL default setup](https://docs.github.com/en/rest/code-scanning/code-scanning#get-a-code-scanning-default-setup-configuration), [Dependabot status](https://docs.github.com/en/rest/repos/repos#check-if-dependabot-security-updates-are-enabled-for-a-repository), [retention](https://docs.github.com/en/rest/actions/permissions#get-artifact-and-log-retention-settings-for-a-repository).

## Verification

**Commands for implementation:**

- `uv run --locked --script tools/tests/test_delivery_bootstrap.py`, `uv run --locked --script tools/tests/test_delivery_runtime.py`, `uv run --locked --script tools/tests/test_deliver.py`, `uv run --locked --script tools/tests/test_delivery_workflow.py` — all behavioral suites pass offline after dependencies are installed; repeat each with `--python 3.12` and runner Python. Commit adjacent locks.
- `uv run --locked --script tools/tests/test_render.py` and `uv run --locked --script tools/tests/test_validate.py` — existing render/verdict behavior remains green.
- `uv run --locked --script tools/check_global.py` — committed inputs/render, exact release/interfaces, all automatically discovered suites and pinned online workflow lints pass with a read-only token outside privileged delivery.
- `git diff --check` and `git status --short` — clean formatting; only planned superproject files change, no module/Builds gitlink change.

Planning validation does not claim these future implementation tests ran. Qualification uses disposable remotes and inert token sentinels; no production adoption, workflow dispatch, App secret read or administrative mutation is required to complete this plan.

## Auto Run Result

Status: ready-for-dev

Halted after planning as explicitly requested. The ready-for-development gate passed: tasks have concrete paths/actions and dependency order; acceptance criteria observe workflow/report and remote Git behavior using Given/When/Then; trust, credential, release prerequisite and failure/retry decisions are resolved. The spec exceeds the template's size target and carries `warnings: [oversized]`.

Planning used three subagents for all prior-story continuity and focused source/API investigation. The superproject was clean on `main` at baseline `6d229cab21a30887722e1e1ed58088bb134daad7`. Only this story spec was created; implementation tasks remain unchecked. No source implementation, commit, push, workflow dispatch, module/Builds edit, administrative mutation or App-key access occurred.

The current pin `v5.1.0` satisfies the perimeter prerequisite: release `443617691` is published, immutable and authored by `github-actions[bot]`; released source `9ebc31f606bc02f8a0ec2f1ec344127e2468c6b4` matches the tag, is ancestral to live Builds main, and contains the perimeter schema/library/loader. Runtime must repeat those checks for each accepted ref. Read-only checks used the intended CiCd-agent profile, with no GH_TOKEN/GITHUB_TOKEN overrides; the App private key stayed in `cicd-app`.

Verification for this planning run: canonical Git revisions and clean initial metadata/tree checked; rendered workflow/template and all canonical companions loaded; all 21 prior stories incorporated; tagged library and current integration interfaces inspected; official action/API contracts checked; final specification re-read against the gate and whitespace checked. Implementation tests and hosted delivery qualification remain tasks for the next run.


## Implementation Progress

The source-only changes were committed and pushed before workflow activation:
`8844abd40ab72c3d5547d37d803aec3fbc35c45c` introduced the tested writer,
then `03d130f82366dec8ed70a21a14177ae55ea09ca1` added the tested mint-time
budget gate. The workflow's immutable sparse bootstrap checkout uses the latter
literal full SHA. No module or Builds source/gitlink changed.

The executable suites exercise the real v5.1.0 perimeter engine and disposable
Git remotes. Bootstrap (9), runtime (6), controller (12, including the final
expired-state check) and workflow harness (7 scenarios) cover selection,
advancement, repair, failures, races, credentials and report bytes. The extra
expired-state test exposed and corrected a fixture clock that had not used the
private state's start time; the corrected case passes on Python 3.12 and 3.14.
The existing render (32) and validate (49) suites pass. Online actionlint and
zizmor pass after correcting job-level context availability. The final full global
check passes every gate and automatically discovered suite. Exact-source hosted
run `43575098671` at `4eef1f4ab257dadf5836d9cbc7b395a99784721f` completed
success with validate job `132388130840` and delivery job `132389605207` both
successful. Authenticated artifact `14106088036` contains the final successful
empty-registry report; its archive digest matches the API digest. All 17 module
mints and all 17 module controllers were skipped, and accepted refs stayed empty.
Full identities and the inspected report are recorded in
`_bmad-output/specs/spec-cicd/evidence/7/verification.md`.

The shared root filesystem reached capacity during qualification. Only this
task's generated bytecode was removed; subsequent temporary fixtures and a
private uv cache use `/dev/shm`. No unrelated workspaces or caches were deleted.


## Review-1 Implementation Verification

Completed G1–G12 locally from baseline `58341fa67826946b5e09538c74c61547aca7583d`.
The real HTTP adapter now receives fixture traffic, and filtered fixture remotes
exposed a v5.1.0 compatibility requirement: acquire bounded regular committed
`.gitattributes` blobs before the released engine constructs its attribute tree.
The module acquisition remains partial. Frozen, digest-checked bootstrap source
fixtures support offline shallow checkouts without changing the live bootstrap
or its immutable pin.

All 42 focused tests passed on Python 3.12.13 and Python 3.14.4: bootstrap 9,
runtime 7, controller 16 and workflow 10. Controller scenarios include eight
negative App checks; workflow scenarios cover cancellation and all 17 slots.
Runner Python also passed render 32 and validate 50. Local committed-input,
committed-render, reproducibility and schema/interface gates, isolated stdlib
controller import, actionlint 1.7.12 and whitespace checks passed. The complete
edge-case matrix remains covered by executed bootstrap/runtime/controller/workflow
scenarios, including real remote refs/trees and uploaded report bytes.

Exact commands, output and G1–G12 coverage are saved in the local
[verification log](../../../../specs/spec-cicd/evidence/7/review-1-local-verification.log).
Online release/bootstrap-content/zizmor checks and hosted requalification were
not run because implementation step 3 prohibits remote operations. Existing
hosted qualification is preserved. Render/validate were not repeated on Python
3.12 because its locked `rpds-py` wheel was unavailable offline; both passed on
Python 3.14.4. No module/Builds gitlink, production bootstrap, manifest pin, remote
ref or hosted configuration changed.


### Review 2 Triage (2026-11-14)

Reviewed the local diff from `58341fa67826946b5e09538c74c61547aca7583d`.
The edge-case layer returned no findings. Each blind-layer finding and both
pre-verified verification gaps are recorded individually below, before grouping.

| ID | Location | Claim | Verdict | Route | Evidence |
| --- | --- | --- | --- | --- | --- |
| R2-B1 | `tools/deliver.py:194` | Eager attribute acquisition rejects an unchanged module with a foreign attribute blob larger than 2 MiB | low | rejected | The isolated probe reproduces the failure, while preserving every remote ref/tree. Such an oversized attribute file is unlikely in ordinary use; skipping acquisition requires new comparison/branching logic, while the bounded committed-blob limit is intentional. |
| R2-B2 | `tools/deliver.py:85` | Malformed workflow inventory entries can exempt nightly freshness | medium | patch (P1) | `API.pages` checks the wrapper/list, but nightly filters `[{}]` into no matches and returns not-activated. Validate entry path/id before deciding absence; malformed API data must fail. |
| R2-B3 | `tools/delivery_runtime.py:399` | Ancestry rejection omits returned base/merge-base identities | low | patch (P2) | The error includes only requested source/main SHAs despite checking different response SHAs. Add cleaned returned identities to this existing diagnostic. |
| R2-B4 | `tools/tests/delivery_support.py:184` | HTTP fixture accepts missing/wrong scoped credentials | medium | patch (P3) | The opener records headers but dispatches exclusively on URL; a different-repository Bearer token still receives compliant App responses. Reject inappropriate fixture credentials and cover that rejection. |
| R2-B5 | `tools/tests/test_delivery_workflow.py:279` | Cancellation tests miss the permit-to-mint window | medium | patch (P4) | Current cancellation points leave the later permit output unset or finish a full slot. Cancelling after `module_01_budget` is needed to detect an always-run mint with an already-active permit. |
| R2-B6 | `tools/tests/test_delivery_workflow.py:262` | Mint Contents/Workflows permissions are unasserted | medium | patch (P9) | Action substitution checks scope and Administration but ignores Contents/Workflows. Incorrect permission inputs can therefore pass simulated delivery. Assert required permission inputs on every executed mint. |
| R2-B7 | `tools/tests/test_deliver.py:79` | Repository/main metadata checks have no negative cases | medium | patch (P5) | The eight new cases cover installation, rulesets, retention and security features; none changes metadata `full_name` or `default_branch`. Add both negative cases with accepted repair and sibling advancement. |
| R2-B8 | `tools/tests/test_delivery_runtime.py:84` | Successful API pagination past page one is uncovered | low | patch (P6) | Current pagination tests exercise malformed/limit failures; normal fixture inventories fit one page. Add a successful multi-page real-API fixture case with the required identity on a later page. |
| R2-B9 | `tools/delivery_runtime.py:400` | Ancestry-response rejection lacks focused negative tests | medium | patch (P10) | Delivery fixture comparisons always match; `test_validate` covers a separate checker, not this runtime. Cover divergent/null and mismatching base/merge-base responses before source export/execution. |
| R2-B10 | `tools/delivery_runtime.py:393` | Annotated-tag identity diagnostic is untested | low | patch (P11) | Runtime fixture refs always identify commits, so its annotated response identity check never runs. Cover annotation success and expected/received mismatch diagnostics. |
| R2-V1 | `tools/check_global.py:477` | Bootstrap gate can be deleted without failing tests | medium | patch (P7) | Pre-verified: deleting the call passes all 50 validation tests. Helper coverage bypasses run, and runner/CLI mocks replace the helper. Exercise a real helper digest failure through run and assert its verdict/diagnostic. |
| R2-V2 | `tools/deliver.py:194` | Nested attribute acquisition is unprotected | medium | patch (P8) | Pre-verified: root-only prefetch passes all 16 controller tests; a nested-attribute fixture passes current code and fails that mutation with mktree. Add nested committed attributes to the existing filtered delivery case and assert preserved bytes. |

Each surviving entry has its own root cause and remains a separate patch entry.
No finding requires changing the intent or implementation plan.


### Review 2 Resolution and Final Verification

All eleven surviving patch entries P1–P11 are resolved. Nightly inventory now
rejects malformed identities; ancestry diagnostics include returned base and
merge-base identities. The fixtures enforce scoped API credentials, and tests
cover the post-permit cancellation window, required mint permissions, metadata
rejection, successful pagination, annotated tags, malformed ancestry responses,
the actual global bootstrap gate, and preserved nested attribute bytes.

Final verification on the patched tree passed all 48 focused tests on each of
Python 3.12.13 and Python 3.14.4: runtime 12, controller 17, workflow 10 and
bootstrap 9. Python 3.14.4 additionally passed render 32 and validate 51.
The isolated `python3 -I -S -B` controller import, local actionlint and whitespace
checks passed. Every child process finished and run-with-temp removed its private
scratch directory. No remote operation occurred.

The final [verification output](../../../../specs/spec-cicd/evidence/7/final-local-verification.log) and
[targeted patch checks](../../../../specs/spec-cicd/evidence/7/review-1-followup-local-verification.log)
are saved locally. Live online gates and hosted requalification remain unrun;
the earlier hosted evidence is unchanged. The earlier Python 3.12 regression
wheel limitation remains applicable only to render/validate, whose final runner
passes are recorded above.


### Hosted Requalification (2026-11-14)

After the user authorized the push, `d5e3611b29d0d0decf054cb4ce55d0f96b4c229f`
was pushed to main and requalified at its exact source. Delivery run
`43586771910` succeeded: validate job `132422865247` and deliver job
`132424239258`. All 51 module steps were skipped. Artifact `14110674238` holds
the final successful empty-registry report, and its archive digest matches the
API digest. Accepted refs stayed empty. The online global check passed every
gate, including the immutable-bootstrap content check and zizmor 1.32.0. The
live online gates and hosted requalification noted above are therefore
complete. Identities are recorded in
`_bmad-output/specs/spec-cicd/evidence/7/verification.md`.
