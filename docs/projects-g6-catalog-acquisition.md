# Projects G-6 catalog acquisition proposal

The CiCd-owned action in `.github/actions/prepare-g6-catalog/` corrects the missing
catalog object reported by [Projects run 43881420098](https://github.com/Hexalith/Hexalith.Projects/actions/runs/43881420098).
It belongs before Conversations `prepare-build`, after the direct dependencies
have been initialized. The mapper remains unchanged and performs no acquisition.

The caller supplies the full Platform revision from its committed direct gitlink.
The helper requires that revision to match Platform HEAD and the staged outer
gitlink. It derives the catalog commit from that revision's Builds gitlink,
requires the canonical root Builds declaration and effective origin, and fetches
only a missing exact commit with `--no-recurse-submodules --no-tags --depth=1`.
It verifies the commit and regular catalog blob, reports the exact bytes/hash,
and compares HEAD, raw index bytes, entries, refs and gitlinks before and after,
including on fetch failure. Git runs with isolated environment/configuration;
transport overrides and symlinked dependency paths are rejected. Timed-out Git
process groups are terminated and waited for before preservation is checked.
The action retains JSON and prints only bounded failure diagnostics.

Run its behavioral qualification from this repository:

```bash
run-with-temp python3 -B tools/tests/test_prepare_g6_catalog.py
run-with-temp uv run --locked --script --python 3.12 tools/tests/test_prepare_g6_catalog.py
```

Tests use synthetic repositories and a local transport substitution only at the
fetch boundary. The separate real-source proof retained in Folders uses the
production helper and approved GitHub Builds origin without substitution. It
starts with a depth-one Builds checkout, proves the selected commit missing,
acquires it, compares exact catalog bytes, and checks unchanged HEAD/index,
gitlinks and refs plus an idempotent second invocation. These tests qualify
acquisition only; they do not execute the mapper, restore or runtime G-6.

## Reviewed integration

`docs/proposals/projects-g6-catalog.patch` is the retained reviewed owner proposal.
It adds the local action and inserts its invocation before the existing restore
step in Projects source `4511105bb1f00b8cf762097523de74acc828a001`. The revision is
derived at execution from Projects HEAD; the historical catalog commit is never
hardcoded. All existing dependency pins and product gates are preserved.

The supported writer, `tools/deliver.py:apply_module`, requires a valid accepted
`delivered/Hexalith.Projects` ref and applies an entire rendered perimeter.
Projects is absent from `setup/` and has no observed accepted ref. The generic CI
template has no G-6 preparation extension. `templates/perimeter.json.j2` owns the
whole workflows directory and enforces the Builds pin from `builds-version`
(currently `v6.0.6`); enabling that delivery would perform the separately planned
Projects adoption in CiCd Story 18 and change policy/pins beyond this correction.

## Closed pre-adoption delivery exception

The `projects-g6-catalog` dispatch choice in the existing `deliver.yml` is a
task-specific AD-6 exception for this source-preparation correction. It keeps
AD-7's existing main-only `deliver` job, `cicd-app` environment and pinned App
action. Only main + workflow_dispatch + projects-g6-catalog uses the scoped
`deliver-projects-g6-catalog` concurrency group. Normal main/default runs retain
`deliver`; non-main validation groups and cancellation behavior stay unchanged.
Validation lanes run independently. Both modes' existing `deliver` job uses the
shared `deliver-owned-writes` job mutex with cancellation disabled, so their write
phases serialize. This key differs from the workflow-level `deliver` key.
It neither registers Projects nor
creates an accepted ref, resolves a Builds version, or applies a rendered
perimeter. The architecture document and Story 1.17 tracking are unchanged.

The closed manifest `docs/proposals/projects-g6-catalog.json` binds Projects base
`4511105bb1f00b8cf762097523de74acc828a001`, its entire tree, the reviewed patch
SHA256, every input/output path and blob, and complete output tree
`c5425f42f16a8fe328ae5ec9f7c3d3ad81bd0047`. The only output changes are
`.github/workflows/ci.yml`, `.github/actions/prepare-g6-catalog/action.yml` and
`.github/actions/prepare-g6-catalog/prepare.py`. The action bytes are reused
unchanged. Acquisition precedes Conversations prepare-build; the mapper stays
offline and fail-closed. All pins, product gates and other tree entries survive
byte for byte.

The manifest also binds `pre_push_gate`. On 2026-11-16 the owner responded
“fix” to the explicit request to authorize the reviewed-tree gate for this exact
three-file correction. Its production value is therefore
`reviewed-tree-owner-authorized`. That decision applies only to the base,
proposal and complete result tree above. It does not alter the normal checker,
adoption policy, dependency pins, credentials or any module product gate.
Any unexpected source or proposal still fails closed before delivery.

The secret-free validation job runs the acquisition, narrow delivery and existing
workflow behavioral suites, then constructs a plan from current exact CiCd main
and current Projects main in private bare Git repositories. That JSON output
binds qualification to the writer's source, manifest, patch, base and result
tree. Failed qualification, a missing plan or a non-main/non-dispatch invocation
prevents the narrow write job from running. Normal triggers and the default
`full` choice retain the existing delivery behavior.

Qualification proves that Projects is absent from both full-writer selectors:
the exact committed `setup/*.yml` registry and live `refs/heads/delivered/*` heads,
including case variants of its repository name. Only committed tree metadata and
a bounded anonymous `ls-remote` against the approved CiCd origin are read. That
single advertisement includes owner main and accepted heads together and requires
exactly one main SHA equal to the reviewed owner source. Accepted histories and
dependencies are never acquired. After the final owner/module source rereads,
the controller repeats those checks, then checks Projects main again after the
advertisement before a push or successful no-op. Any registration, accepted ref,
changed main or unavailable/malformed advertisement fails closed without a write.
Receipts retain each phase, exact owner and advertised main, advertisement and
registry/ref inventory hashes/counts, and both absence results. This exclusion keeps
the isolated pre-adoption correction from overlapping a full Projects writer.

The narrow write branch checks out the exact qualified CiCd source and mints
only Projects Contents/Workflows write. It skips normal selection, accepted-ref
and freshness tokens, module slots, report finalization and the normal artifact.
Only stdlib CiCd Python and bounded Git run with that token; no module code,
build, tests, dependency initialization or mapper runs there. Proposal application
uses a private bare object store and index, never a module working tree. The
controller requires the reviewed workflow, action, manifest and patch blobs to
be available and verified. Unchanged promised blob contents may remain missing;
the complete committed tree and three-path output checks still apply. It rejects
changed source, bytes, trees, missing required blobs, symlinks,
unexpected modes or extra paths before writing. It rereads owner and module main,
makes one non-forced push, then rereads the actual main SHA/tree. Refusal or a
race is retained with the exact failed operation, without retry, force, rebase
or automatic reapplication. An exact delivered tree with the reviewed base as
its sole direct parent is an idempotent no-op.

The owner invocation, after publishing and qualifying the task-owned CiCd source
and recording the exact-source owner authorization, is:

```bash
gh workflow run deliver.yml --repo Hexalith/Hexalith.CiCd --ref main \
  -f delivery=projects-g6-catalog
```

Dispatch through the existing scoped CiCd profile. If the App installation cannot
mint the Projects token, retain GitHub's failed mint step and the failed delivery
receipt; do not broaden credentials. Qualification and delivery retain separate
`projects-g6-qualification` and `projects-g6-delivery` JSON artifacts for 90 days.
Receipts identify the owner source, proposal binding, observed main, actual
delivered SHA/tree, push result and exact failed operation.

Local qualification is available with:

```bash
run-with-temp python3 -B tools/tests/test_deliver_g6_catalog.py
run-with-temp uv run --locked --script --python 3.12 tools/tests/test_deliver_g6_catalog.py
run-with-temp uv run --locked --script --python 3.12 tools/tests/test_delivery_workflow.py
```

These tests qualify the delivery mechanism; they do not establish actual delivery
or hosted acquisition/G-6 acceptance. The normal exact pinned Builds checker
is unchanged. On the clean proposed pre-adoption Projects source,
`python3 references/Hexalith.Builds/check.py` exits 1 because
`.github/hexalith-ci.json` is absent; the original failure remains retained.
The owner's exact-source exception permits this pre-adoption CiCd operation to
use its qualified reviewed-tree gate. It does not authorize adding adoption
configuration, suppressing the normal checker, or weakening a product gate.
After successful delivery, inspect Projects' exact three-path
diff and collect fresh CI/G-6 logs and artifacts tied to its delivered SHA.
Diagnose any subsequent hosted failure separately from catalog acquisition.
Publishing, A8 audit, deployment and v2 activation remain outside this correction.

Retained proof and full source identities are in Folders:
`_bmad-output/implementation-artifacts/evidence/story-1-17-g6-catalog-acquisition-2026-11-16/`.
The historical publication/audit/A8 work and Story 1.17 tracking are unchanged.

## Hosted qualification and external delivery prerequisite — 2026-11-16

[Owner run 43933951553](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/43933951553) qualified exact source `6fe837f2fafa0952d21e1690c61cef7a11e6eeab`: 17 acquisition, 28 controller and 17 workflow tests passed. The original patch, action/workflow blobs and all gitlinks are unchanged. Current-source requalification preserves the concurrent product preparation that advanced Projects from `981ceef13a1abc88219925e73c51a23eb9ac50c2` to the current base above.

Delivery then failed at App token creation: `GET /repos/Hexalith/Hexalith.Projects/installation` returned HTTP 404. The configured CiCd App needs an accessible installation covering Projects with its existing Contents/Workflows write capabilities. No App token or push was produced, no credentials/settings were broadened, and no corrected Projects CI/G-6 acceptance is claimed. The owner must resolve this external prerequisite, then use a fresh exact-source dispatch. Full retained receipts and continuation instructions are in `_bmad-output/implementation-artifacts/evidence/projects-g6-narrow-delivery-2026-11-16/authorized-resume-20261116T175933Z/README.md`.

## Actual delivery and fresh hosted result — 2026-11-16

The user completed the existing CiCd App's Projects access grant. Fresh owner
run [43939511545](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/43939511545)
at `2a1128e0106baed22999c4687d7d15e7639f22cf` passed all 62 behavioral cases,
production qualification and scoped App mint, then delivered Projects commit
`146d0f7e9964c82da23d31b51e6ab62efdcfdda6` as a direct child of the reviewed base.
Independent complete-tree comparison confirms exactly the three reviewed paths
changed, the expected result tree and unchanged pins, gitlinks and other entries.
No full adoption or direct maintainer module push was performed.

Fresh [Projects CI 43940159468](https://github.com/Hexalith/Hexalith.Projects/actions/runs/43940159468)
fails in the unchanged shared-skill fixture: `@dataclass(frozen=True)` decorates
`_write_text`, a function, raising `AttributeError: 'function' object has no
attribute '__mro__'` on import. G-6 is skipped behind `workflow-gates`; acquisition,
prepare-build and runtime qualification did not run. Separately,
[Commitlint 43940159230](https://github.com/Hexalith/Hexalith.Projects/actions/runs/43940159230)
fails before message validation because its resolved shared Builds workflow
runs `npm ci --ignore-scripts` without a Projects lockfile. Both failures and
their unchanged-source causes are retained; existing gates are preserved.

Delivery is complete. Hosted acquisition/G-6 runtime acceptance remains pending
separate owner corrections and a fresh exact-source run. Receipts and diagnostics:
`_bmad-output/implementation-artifacts/evidence/projects-g6-narrow-delivery-2026-11-16/accepted-resume-20261116T192656Z/README.md`.

## Story 7.1 matching G-6 narrow delivery — 2026-12-01

The closed `projects-g6-story-7-1` dispatch option in `.github/workflows/deliver.yml`
(`story-7-1` profile in `tools/deliver_g6_catalog.py`) reuses the same isolated
pre-adoption pattern without registering `Hexalith.Projects` in `setup/`, creating
an accepted `delivered/Hexalith.Projects` ref, or broadening App tokens.

`docs/proposals/projects-g6-story-7-1.json` and `docs/proposals/projects-g6-story-7-1.patch`
bind the exact three-path update on Projects `main`:

- `.github/workflows/ci.yml`: keep `dapr-version: '1.19.1'` and `.github/actions/prepare-g6-catalog/`
  before Conversations `prepare-build`, pin `dapr-runtime-version: '1.19.2'` (and E2E
  `runtime-version: '1.19.2'`), and select `tools/qualification/g6-current-policy-2026-11-30-dapr-runtime-1192.json`.
- `.github/workflows/release.yml`: keep `.github/actions/prepare-g6-catalog/` before fresh
  G-6 qualification and select `tools/qualification/g6-current-policy-2026-11-30-dapr-runtime-1192.json`
  for execution and validation.
- `references/Hexalith.Builds`: update the CiCd-owned Builds gitlink to the reviewed reachable
  execution source `dd392e1da66ed5c89bcce27ff6979639ceae4e37` (catalog SHA-256
  `d25b71e2f55c3bf2afd5e78424516831d933b2f3f550c4120597d9b56ca91519`).

Owner dispatch command:

```bash
gh workflow run deliver.yml --repo Hexalith/Hexalith.CiCd --ref main \
  -f delivery=projects-g6-story-7-1
```
