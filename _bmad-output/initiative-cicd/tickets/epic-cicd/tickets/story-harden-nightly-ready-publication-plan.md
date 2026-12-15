---
title: 'Harden nightly ready publication'
type: bugfix
ticket: 292
v6_key: "29-2"
created: '2026-12-05'
status: built
baseline_revision: 'a9c4be135d748c480744a31a4fcbbf6bffd66e0f'
route: full
route_source: auto
risk: high
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - _bmad-output/initiative-cicd/architecture-cicd-2026-11-07/architecture-cicd-2026-11-07.md
  - _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-migrate-ai-tools-plan.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** R13 (nightly release scheduler), AD-7 (App isolation), AD-18 (nightly orchestration).

**Problem:** A successful `ready` outcome identifies a draft but doesn't identify the archive and inventory the target verified. The central publisher currently takes those from the live draft and can miss a rerun during its last asset lookup.

**Approach:** Bind central publication to proof from the exact successful target attempt. Recheck the live handoff before the write and verify the immutable result afterward. This is the remaining work from [Story 12's maintainer acceptance](story-migrate-ai-tools-plan.md#maintainer-acceptance--2026-11-24).

## Boundaries & Constraints

**Always:** Keep one central publish request, the pinned Builds finalizer, existing repository-scoped App grants and bounded in-memory artifact reads. Packages and images remain target-owned. Preserve older-source completion and package-bearing, container-only and GitHub-only releases.

**Never:** Infer provenance from mutable trailers alone, rebuild or republish payloads centrally, retry an uncertain PATCH, or change module permissions, release policy or Secrets. A concurrent change can fall between GET and PATCH. Detect it on readback when observable and fail the row, without claiming rollback or atomicity. [GitHub release update API](https://docs.github.com/en/rest/releases/releases#update-a-release)

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|---|---|---|---|---|
| R13 | Ready proof | Exact successful attempt and original archive | Draft, archive metadata, verified package/container inventories and canonical publication asset agree | Missing, malformed or conflicting evidence fails without PATCH |
| R13 | Changed preconditions | Attempt, marked draft, tag or asset changes before write and is observed | No publication | Fail the row, including a rerun observed after the final asset read |
| R13 | Immutable readback | PATCH requested once | Same successful attempt, same immutable release ID/body, same asset ID/size/digest and peeled tag at the original SHA | Conflict, unreadable result or uncertain PATCH fails without a second write |

</frozen-after-approval>

## Code Map

- `references/Hexalith.Builds/Github/lib/release_publish.py` — `authenticate` verifies original ZIP bytes and payload closure. `verify_packages`, OCI publication and `ensure_package_publication` complete target verification before `finalize_release` can return ready. The outcome phase owns file creation and cleanup.
- `references/Hexalith.Builds/Github/publish/action.yml` — SHA-pinned upload of the existing single-member v1 outcome. Keep that contract unchanged for pinned Builds readers and `tools/nightly_acceptance.py`.
- `tools/nightly.py:outcome/poll`, `tools/nightly_runtime.py:API.artifact_member` — run-scoped artifact selection, bounded ZIP/digest/JSON verification and post-read attempt check. Reuse this pattern for proof without changing nightly handoff rows.
- `tools/nightly_publish.py:publish_target/_ReleaseApi` — reuse pinned `selected_draft`, `producer`, `artifact_metadata`, package codec and `finalize_release`. Remove the obsolete `nightly_runtime.API.release_manifest` disk-backed path. Keep bare Git for ancestry.
- `tools/app-workflow-policy.json`, `docs/nightly.md`, AD-18 — bind any changed selector sources and document the new ready and rollout contracts. Current pin `v6.14.0` resolves to `aca07ff3007d4ec06b76112c871b5b9fb3085dc5`.

## Tasks & Acceptance

**Execution:**

- [x] `references/Hexalith.Builds/Github/lib/release_publish.py`, `Github/publish/action.yml` in Builds — emit a distinct, required `hexalith-release-ready-<attempt>` containing only `ready.json`, only after a successful ready result. Test with `Github/lib/tests/test_release_publish.py`.
- [x] `tools/nightly_runtime.py`, `tools/nightly_publish.py` — compare the live draft against a separate authenticated proof snapshot. Before the sole PATCH, recheck draft/body and tag, asset metadata, then current attempt. After finalization, fresh-read the release by ID, asset metadata, peeled tag and attempt before green.
- [x] `tools/tests/nightly_publish_cases.py`, `tools/tests/test_nightly_runtime.py` — test all matrix cases, including older-source, mismatched archive despite matching draft and asset, missing/malformed/stale proof, last-asset-read rerun and conflicts visible only after PATCH. Replace tests for retired disk ZIP reads with proof tests.
- [x] `tools/app-workflow-policy.json`, `docs/nightly.md`, AD-18 — bind the reviewed source and document the new handoff and rollout.
- [ ] `docs/nightly.md` rollout — release the compatible Builds producer, bump and deliver its pin, then activate the strict CiCd writer. Record exact evidence from a fresh hosted package-bearing ready publication here.

**Acceptance Criteria:**

- R13: When Builds emits ready proof, existing Nightly readers shall still accept its unchanged v1 outcome.
- R13: When a successful target reports published, nothing or disabled, Nightly shall reduce it without requiring ready proof.
- R13: When an eligible hosted package-bearing target hands off ready after rollout, the central writer shall record a verified publication with the exact source, attempt, archive, asset and immutable release identities.

## Implementation Notes

- BMad step 3 is local-only (no push or remote operations). Do not activate enforcement in production or run the hosted gate during this step. Build and verify both source changes locally. Preserve the existing Builds checkout, which diverges from its locally recorded origin/main. Prepare the durable Builds change in an isolated worktree from that recorded ref, record its full revision, and report the fresh remote check and rollout as outstanding. Store only disposable verification copies under the private TMPDIR.
- The unrelated Projects migration plan already had a concurrent edit at implementation start. Preserve it and keep it out of this story’s patch scope.

## Plan Change Log

## Review Triage Log

Quick review — high 3, medium 3, low 0, false 1, maybe-false 0.

| Verdict | Route | Evidence |
|---|---|---|
| medium | patch | The Builds composite uploads the v1 outcome before the required proof. A proof upload failure leaves a durable ready document on a failed job, in conflict with AD-17. |
| high | patch | A failed persisted row can re-enter `publish_target` through the publish command. Its new adapter has no memory of the earlier uncertain write. Keep failed publication terminal within the same Nightly attempt. |
| high | patch | The adapter captures the pre-write tag root but stops comparing it at PATCH. A pre-existing tag can change root and still peel to the same source, so the changed tag was observable but accepted. |
| medium | defer | The slot and PATCH share the pre-existing deadline. A write started late can leave too little time for readback. The approved contract correctly fails that row, but budgeting for predictable readback is a separate operator tuning issue. |
| high | patch | The policy's historical `reviewed_revision` does not identify the new selector bytes. Bind the exact reviewed sources to a real local source commit without staging concurrent edits. |
| false | reject | The Projects change is visible in the required all-working-tree diagnostic diff, but is a concurrent edit and is neither staged nor included in the Nightly change. Preserve it. |
| medium | reject | This is an open rollout gate, not a local code defect. No released proof-capable Builds pin, delivery or hosted package-bearing ready run exists yet. The R13 criterion remains required. |

## Design Notes

Use a closed v1 proof with repository, dispatch head, run and attempt, ready SHA/version/draft ID/last tag, original producer/ID/digest, sorted package IDs and container names, and the target-verified asset ID/size/digest. Select by exact attempt artifact name and creation time, verify metadata and bytes, and compare the payload to the correlated run/outcome. Check original GitHub artifact metadata against the digest already verified over bytes by the target. Central never downloads the original archive. Preserve existing producer restrictions for any special publication route.

Builds first, from freshly fetched main in an isolated checkout. Deliver the compatible immutable tag before activating strict CiCd publication for eligible callers. An older or incompatible ready attempt then fails closed. Keep non-ready behavior and App scope unchanged.

## Verification

- Builds checkout: `run-with-temp uv run --offline --python 3.12 --with PyYAML==6.0.3 --with jsonschema==4.26.0 python -B Github/lib/tests/test_release_publish.py -v`. Repeat for `test_release_outcome.py` and `test_release_complete.py` in the same directory.
- CiCd checkout: `run-with-temp uv run --offline --locked --script --python 3.12 tools/tests/test_nightly.py -v` and the same command with `tools/tests/test_nightly_runtime.py`.
- CiCd policy: `run-with-temp uv run --locked --script --python 3.12 tools/check_app_inventory.py`. Check the rollout pin with the repository's pin suites and delivery evidence.
- Hosted: use an eligible scheduled or authorized ordinary Nightly with a genuine package-bearing ready draft. Authenticate the Builds pin, target run/attempt, ready artifact ID/digest, original archive and inventories, publication asset ID/size/digest, central verdict, immutable release and peeled tag. Retain links/digests, not archives. A historical, directly published or nothing-to-release run does not close this gate.

### Local implementation evidence

- Builds candidate `80c5a5e7e65a962040a3a0919f070bafb4070997`, tree `27079731d5fdfdc4b3c5f487526ca54df851b8ad`, branch `fix/nightly-ready-proof`, in the isolated `builds-nightly-ready-proof` sibling worktree. Parent `15b0bcfcf59c6368da3f78c6c40e30e453ac25f3` is the locally recorded Builds `origin/main`, not a fresh remote observation. Publisher blob `d5fe02d3dcd38d6b545610aeb59351ecc235af50`, composite blob `ea93eadcf3a711e498b2efc5dfd504a902c05861`, publisher tests blob `a337286207490adbd78f95a94633de36e34ad89d`. The original Builds checkout stayed at `b5d5627a86b7347cadf2567ef04dcd86f0d479be`. The exact Builds commit message passed commitlint.
- Builds publisher (23 tests), outcome (38), and complete (23) passed with the offline commands above. The composite fixture verified the unchanged v1 outcome, the exact attempt proof on ready, and job failure for an unbound or failed required upload.
- CiCd source blobs are `b4b9027b2f23aba14861204ad0310c71e0f12942` (runtime) and `7ee8c3e7c5900402402a50b221ee175988940f4f` (publisher). The candidate App policy binds their byte hashes. The historical `reviewed_revision` is unchanged pending review and a committed CiCd source revision. The offline App inventory reported 7 workflows, 11 jobs and 87 mints, and its 21 mutation tests passed. No workflow, permission or secret was changed.
- The locked, offline CiCd suites above passed (78 Nightly and 45 Nightly runtime tests).
- The 30 publication cases also passed separately with exported helper objects from the existing pin `v6.14.0` (`aca07ff3007d4ec06b76112c871b5b9fb3085dc5`) and from the Builds candidate commit. This is local compatibility evidence, not proof of a release tag, pin bump or delivery.
- Local renderer parity passed, as did the five offline `check_global.run_tool_tests(..., "pin")` suites against the existing pin (204 tests). The full global check includes authenticated remote release and audit reads, so it was not run in this local-only step. A separate local `test_repository_inputs.py` run passed 39 of 40 tests. Its only failure flags the pre-existing evidence reference in `.agents/skills/bmad/scripts/setup.py:2629`, whose blob still equals the baseline `4c4067c4dac20ca2e3adee7f846dec85441f434c`.

### Review repair evidence

- Builds follow-up `76b167a547483ac9344dc6e01c17afcb807912cd`, tree `c5f4fcd30b439b6e03e2957cab5c087461b09cd3`, advances the local candidate branch from `80c5a5e7e65a962040a3a0919f070bafb4070997`. Publisher blob `d164889de1388bb18e548bbe2f3e4f684866f53f`, composite blob `e128a4980044b8ce61bb1ffd657a0c369488db4e`, publisher tests blob `bfb9f93710f4bba54d3f6738cfc6aae1d4f6a049`. Commitlint and all 23 publisher tests passed. The composite fixture checks that the required proof upload precedes the only v1 outcome upload and that a failed proof upload serializes a v1 `failed` outcome.
- Nightly publisher repair blob `50183b366e2ae596e73f797b1871a24ecf0bba4e`, SHA-256 `662abe7827ea07e5fa0beab90fcd519f3c6eb3ab66d276c4b8e3ac324d85d901`. `run-with-temp uv run --offline --locked --script --python 3.12 tools/tests/test_nightly.py -v TestNightlyPublication` passed 31 tests, including no repeat request for a failed row whose release is still a draft, rejection of a replaced tag root that still peels to the same SHA, and acceptance of a newly created tag. Only the publisher's policy byte hash was refreshed. The CiCd index and `reviewed_revision` were left untouched.
- The final App policy binds reviewed CiCd source commit `f7a4f720e07503092f83165eb33cbeefb7e5b3dd` (tree `0f6892a1f66aaad2560bc04861a4cd1c7ba4f64e`, local branch `fix/cicd-nightly-ready-proof-source`). Both selector files match the commit and the policy's SHA-256 hashes. The source commit contains only those files and passed pinned commitlint. The shared main checkout and its index were not committed or staged. The locked inventory and 21 mutation tests passed again.
- The runtime fixture now selects the legacy outcome by name when both artifacts are listed. Its clock-boundary assertion and all 45 runtime tests pass. Builds publisher, outcome, and completion suites passed again on the final Builds revision (23, 38, and 23 tests).
- Final locked CiCd Nightly suite passed all 79 tests. Matrix coverage includes package-bearing, container-only, and GitHub-only success, missing or mismatched proof without a write, an attempt change during the final asset read, and conflicting or unreadable post-write evidence without another PATCH.

### Rollout evidence outstanding

No remote operation ran in the local implementation step. Fresh Builds
`origin/main` verification, publication of a compatible immutable Builds tag,
CiCd pin qualification and delivery readback, activation of the strict CiCd
writer, and a fresh hosted package-bearing ready publication all remain open.

### Hosted rollout checkpoint — 2026-12-05

**Decision:** Keep story 1.292 open. Stop at the Builds CI gate. The proof producer is merged but unreleased, while the strict CiCd publisher is already on `main` and rejects `ready` outcomes without attempt-bound proof.

- **Producer and CI gate.** [Builds PR #250](https://github.com/Hexalith/Hexalith.Builds/pull/250) merged as `00ecfabeaff61b9df7795981bb25a6dbdcb57356` (tree `3ae4caac5aee6764c09c25a8e0fabc2632d55b75`). The merge contains proof-emitting composite blob `127900b018db876d79ec8e51f218dbba91e22b7e` and publisher blob `d164889de1388bb18e548bbe2f3e4f684866f53f`. [Hosted CI attempt 1](https://github.com/Hexalith/Hexalith.Builds/actions/runs/47535701798) did not clear the gate. The [sample guard job](https://github.com/Hexalith/Hexalith.Builds/actions/runs/47535701798/job/145722485790) completed with failure because commitlint rejected the merge commit (`subject-empty`, `type-empty`). Job log SHA-256 `413f026bf25f5faa3232e82d46a179366463aa465f4575a8163ff7a61623abb0`.
- **Release and CiCd pin.** The newest published immutable Builds release was [`v6.14.0`](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.14.0), authored by `github-actions[bot]` and resolving to `aca07ff3007d4ec06b76112c871b5b9fb3085dc5`. Its producer does not emit ready proof. [CiCd PR #22](https://github.com/Hexalith/Hexalith.CiCd/pull/22) merged the strict writer. Live CiCd `main` at `5067e0fd46cb81ad09a34542a9cdf5995d53002a` still pins `v6.14.0` and uses strict publisher blob `50183b366e2ae596e73f797b1871a24ecf0bba4e`.
- **Delivery readback.** All eight registered modules had live CI and release caller blobs matching their respective `delivered/<Repo>` renders at the common CiCd commit `3f02c86e3fe6735596f343c1638e95994df1c419`. Their common live release caller blob `bc1ccc80b03918b0326190a5d7592935ced7beef` still referenced `v6.13.1` for both the release workflow and publish composite. No proof-capable pin had reached a caller.
- **Handoff gate.** No `main` Nightly run had started after the strict-writer merge at the checkpoint. No release, delivery or Nightly was dispatched in this pass. The Builds maintainer owns restoring green hosted CI on a proof-capable `main` revision with the commit guard intact. After release and delivery, completion still requires a fresh hosted package-bearing `ready` result published by the central writer with the identities required by [the Nightly runbook](../../../../../docs/nightly.md#testing-on-demand).

### Hosted recovery and Builds release — 2026-12-05

- **Builds CI recovered.** The conventional documentation commit `3c33e746a6e95a5d6a8624679aa0ed2c137781fd` (tree `6ec7dd472c30f12c719c26ee50fa7eaaf5b14343`) preserved both producer blobs and the guard. Its exact [hosted CI, attempt 1](https://github.com/Hexalith/Hexalith.Builds/actions/runs/47536986602) passed. The rejected merge and original failed guard job remain in history.
- **CiCd validation and delivery recovered.** `cb8b25b32e4cf5d2b67dd9335f0ad8ceaecf8362` removed the duplicate BMad output default from executable setup code without changing the validator. All 40 repository-input tests passed locally. [Hosted validation and Delivery](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/47537330504) passed, with delivery artifact `15941176614` (`sha256:0e4c7152fb83151f5384161ef0d6d8f17e5b3031fe02c95877889469fda914bf`). All eight delivered refs pointed to that CiCd commit, and their live release callers matched the delivered release blob `8ef8564facdef8968b17dd69e2ecb442ba092bf3` at `v6.14.0`.
- **Compatible Builds release shipped.** [Builds Release, attempt 1](https://github.com/Hexalith/Hexalith.Builds/actions/runs/47538800302) passed CodeQL, build and publication on `3c33e746a6e95a5d6a8624679aa0ed2c137781fd`. The exact outcome was `published`, authenticated from artifact `15941565867` (`sha256:ecb6d01973844f153ed3ae14529aa0fe2932be7bf2bbf86cdafca9e6c32a465e`). The immutable bot-authored [`v6.15.0` release](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.15.0), release ID `470454358`, resolves to that exact SHA remotely and locally and contains both ready-proof producer blobs recorded above. The original build artifact was `15941216053` (`sha256:75c7127b8758a324b5f8e7a6a489efd0826168a22b19877267a0475bc18dda25`). The publication asset was `837328103`, 50575 bytes (`sha256:825331f28f0e3689f1c3440b6c40771bc8e5b1084320b6dbe568901c3d0ef850`).
- **Still open.** This was a direct Builds publication, not a central `ready` handoff. Deliver `v6.15.0` to eligible callers and verify a fresh package-bearing `ready` result through the central publisher before closing the story.

### Proof-capable pin delivered — 2026-12-05

- **Current producer.** Immutable, bot-authored [Builds `v6.15.1`](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.15.1), release ID `470481890`, peels to `2e144992d41844c50959b2de8ed8eb58ce390c00` and preserves the exact producer blobs recorded above. The publication asset `837447657` is 50,575 bytes (SHA-256 `75027edfce0a1be1d0c1b5e53f5a0c87b2180c06ec6cebf75685b3e8c0910911`) and binds the direct [Builds release run](https://github.com/Hexalith/Hexalith.Builds/actions/runs/47542858555). The two `6.15.1` CLI packages were independently downloaded from NuGet and all 376 payload member hashes matched the asset inventories.
- **Eligible callers.** [Delivery](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/47548286829) passed at CiCd `5d8492cad4b2c07d61fd5729aa5e53ba97201f7d` (artifact `15944428995`, SHA-256 `6e054f7f9fe3ae27f2001e276f1a0f7640f6c9b29336da6ee879a5893ef59aa2`). All eight `delivered/<Repo>` refs remained on that commit. Both live caller blobs matched the delivered render in each module, with the shared release caller blob `1def1d91eea8bd5183e13b3bd0cf2ffe91f6b271` pinning `v6.15.1`.
- **Still open.** The [last Nightly](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/47543724316) dispatched before that delivery and failed with no package-bearing ready handoff. Its wait-continuation artifact `15943563946` (SHA-256 `fa646846593ae75994486c2934b25e43da7d029e9c336bf5214c55e64421a322`) is failure evidence, not proof of central publication. Current consumer qualification still has open failures in Conversations, McpCli and Works. Do not mark the rollout complete until a fresh exact-source payload is published centrally and read back.

### Package-refresh successor — 2026-12-06

- [Standalone Builds Release](https://github.com/Hexalith/Hexalith.Builds/actions/runs/47584193924) succeeded for source `0ac0eaa59ac82b3dc823741419bc22c7f9dc4bf7`. Immutable bot-authored [`v6.15.2`](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.15.2), release ID `470750562`, peels to that source and retains the exact proof producer. Outcome artifact `15960333267` (SHA-256 `a4663cfbcfcc1146d42cf77a7dc91fd90d0119baac5a426fb051095e97f1a757`) is `published`, not `ready`. Publication asset `838790140` (SHA-256 `27e8d08e5f7b5e6257b0ff4fa7e74be108be932c531350489f6484d6d9e33842`) authenticated the two CLI packages on NuGet. Both package downloads matched their full 376-member publication inventory. This is a new published producer, not evidence that the central writer exercised `ready`.
- [CiCd Delivery, attempt 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/47587098530) passed on CiCd `5e6a1635b090a8b420db9879a8f59601d330435e`. Artifact `15962276066` (SHA-256 `8e2db51f122a03a26d7184ead86311ec86e6f347ab49b0201679fd68b9a8f41d`). All eight `delivered/<Repo>` refs resolve to this revision. The live CI and release callers and CI configuration match their rendered blobs, including common release caller blob `8b97dbdc8d2d0775c8dc2b5e84ff64747576d95f`, and all eight Builds gitlinks match `0ac0eaa59ac82b3dc823741419bc22c7f9dc4bf7`.
- **Hosted proof pending.** Dispatched standard [Nightly 47592553756, attempt 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/47592553756) on exact CiCd `5e6a1635b090a8b420db9879a8f59601d330435e`. Normal eligibility, CI and approval requirements remain in effect. The latest exact CI passed for Folders, Commons, AI.Tools, Agents and PolymorphicSerializations. Conversations and Works still need the catalog-aligned Platform release, and McpCli still needs approval of the exact census bindings. A genuine package-bearing `ready` outcome centrally published and independently read back is still required. The normal direct Builds publication and Delivery are necessary rollout evidence, not the proof.
- **Dispatch correlated.** The dispatch job passed and its authenticated artifact `15963347506` (SHA-256 `bf50f8b3e41a03732e28cd425f90ac3de86be60f905a80900aa10d68cf026439`) records successful dispatch for all eight eligible callers and standalone Builds. Commons target [47592714995](https://github.com/Hexalith/Hexalith.Commons/actions/runs/47592714995), attempt 1, was dispatched on `69948bfd6b1efbd2a1a06d797cd03c9ea80a98dd`. Started [coverage scan 47592796436](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/47592796436) after verifying the live module heads still matched the captured dispatch identities.
- **Coverage evidence.** The exact-attempt scan artifact `15963208559` (SHA-256 `e1d6d21c445f1c36a8bc232b256e867cb4894f206ce4cc1d47a1df332b2edfda`) matches all eight dispatch revisions. Commons, AI.Tools, Agents and PolymorphicSerializations have passing rows. Conversations, Folders, McpCli and Works have scan coverage errors. The scan had no duplicate findings and its overall verdict was failure. The [Conversations](https://github.com/Hexalith/Hexalith.Conversations/actions/runs/47592719639/job/145902565258) and [Works](https://github.com/Hexalith/Hexalith.Works/actions/runs/47592737929/job/145902619789) release resolvers separately rejected their red exact-source CI runs.
- **Commons directly published, not a ready handoff.** The exact [Commons target](https://github.com/Hexalith/Hexalith.Commons/actions/runs/47592714995) passed CodeQL and completed with `published` in outcome artifact `15963588150` (SHA-256 `2be12c2c6e79206cf34cc9d54e2bc711095a3127d1775a724b034afc86ceb6eb`). It has no ready-proof artifact. [Immutable Commons `v3.0.7`](https://github.com/Hexalith/Hexalith.Commons/releases/tag/v3.0.7), release ID `470800341`, peeled to `69948bfd6b1efbd2a1a06d797cd03c9ea80a98dd` and binds archive `15963069001` (SHA-256 `a0dfa9cded3569052c9c2cd327938d7d9037874258458e24b04930e9ee66671b`). Publication asset `839002855`, 10,604 bytes (SHA-256 `5337eb33e05198b98c177d08510998277c46ee5306e62576f55ab2752986acdd`), authenticated all 12 NuGet packages and their 88 payload members. This verifies publication but not the acceptance gate.
- **Rollout gate stays open.** As observed, Commons was the only fresh publication and was direct. AI.Tools, Agents, Folders, PolymorphicSerializations and the standalone Builds target reported `nothing`. Conversations and Works failed. The last target, [McpCli 47592728907](https://github.com/Hexalith/Hexalith.McpCli/actions/runs/47592728907), remains in the CI resolver on the exact commit whose [mandatory conformance job](https://github.com/Hexalith/Hexalith.McpCli/actions/runs/47592528893/job/145904464353) failed. GitHub denied stopping that release attempt under the configured module profile. Central Nightly remains in `wait`; there is no final central verdict or hosted ready proof to record. The release failures and exact-source scan coverage gaps still block acceptance. Do not retry merely to fabricate an eligible handoff.

### Acceptance Review — 2026-12-15

**Decision.** Keep Harden nightly ready publication in Review. The proof-capable Builds rollout and regression tests are recorded. The R13 hosted gate still requires a package-bearing target that reports `ready` and an exact-attempt central publication with verified immutable readback.

Reviewed 20 digest-verified final Nightly artifacts from [run 47543724316](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/47543724316) through [run 49347648594](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/49347648594), covering December 5–14. No target reported `ready` or had a central publication state of `published`. This includes the direct target publications in [Memories Nightly 47803185970](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/47803185970) and [FrontComposer Nightly 49292179855](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/49292179855). The latest final artifact, `hexalith-nightly-nightly-1` (`16798506581`, SHA-256 `5e23beb4d4626ea1d271b8834b9d000cd991f2c9cb270e4f00b7274bc13f5903`), records five `nothing` and eight `failed` outcomes.
