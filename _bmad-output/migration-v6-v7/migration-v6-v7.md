---
type: migration
title: BMad Method v6 to v7 for Hexalith.CiCd
status: done
created: 2026-12-04
---

# BMad Method v6 to v7 for Hexalith.CiCd

## Decision and scope

- **User decision, 2026-12-04.** Carry in-progress work into v7. Do not wait for v6 completion. Preserve the status of the latest evidenced build, retain displaced records with their original statuses, and do not infer state from Git or from historical filenames.
- **Approved.** Keep the store in this repository at `_bmad-output/`, with one initiative, no workspace or separate history, no submodule changes and no push. The configured planning and implementation sources below plus the CiCd spec are the only sources identified. No other sources were supplied.
- **Approved.** Keep all seven dated change proposals as separate, historically meaningful documents. Default to folding unstarted stubs into entries, except retain the substantive, explicitly drafted Story 29-2 plan as `draft`. No version is discarded.
- **Approved.** Keep existing evidence and the three published pre-adoption approval sources at their original paths. Create v7 plans for the approval-bearing stories without changing the source approvals. Keep the two directly cited governance companions in place and link to them from the epic. These exceptions protect existing CI rules and publication citations, not the status of any work.
- **Approval, 2026-12-04.** The user approved this plan before any artifact moved or commit was made.

## Source and verified backup

- Input commit `ce9224c4d5347a7580fd1989f77245782bb79632` on `main`, clean before the plan. Git already records the pre-migration state.
- Read `core.output_folder` and the BMM legacy paths from `_bmad/config.toml`, checked its team and personal overrides.
- `_bmad-output/planning-artifacts/` has the dated CiCd brief and architecture and seven change proposals. `_bmad-output/implementation-artifacts/` has former build records, the deferred-work ledger and historical evidence. `_bmad-output/specs/spec-cicd/` supplies the canonical spec, 61 YAML entries, 46 primary story records and companions.
- Matching signals are the dated planning docs and `spec-cicd/SPEC.md` with `stories.yaml` and `stories/`. There are no classic `epics.md` or `sprint-status.yaml`, no same-named 6.13 pre-release spec folders and no existing v7 active initiative or preview-layout ticket tree.
- The full, ignored backup is `.v6-v7-migration-backup-20261204-1947/`. Before writing this draft, recursive content comparison passed for both `_bmad/` and `_bmad-output/`. The immutable backup contains the complete per-file inventory. Counts and SHA-256 digests of the sorted UTF-8 POSIX paths relative to `_bmad-output/`, joined with LF and one final LF, follow. Do not stage the backup.

| Source prefix | Files | Path-list SHA-256 |
| --- | ---: | --- |
| `planning-artifacts` | 36 | `9fb61312291d0625d686f778219610c003ea3a2c59dc9bffcfbc18ffd95b6613` |
| `implementation-artifacts` | 2396 | `cb91715721f37294319b6ebb68722fb9f8a9a7c941a22105ddf26c00db4bba7e` |
| `specs/spec-cicd` | 3284 | `19332d66e573cda82ddb7e2bc132b47a9d0e4562ab1c9090b9cabe00c0ecc9a9` |


## Target and moves

The initiative root is `_bmad-output/initiative-cicd/`. The epic root is `_bmad-output/initiative-cicd/tickets/epic-cicd/`. Paths in this table are relative to the output root.

| Source | Destination or disposition |
| --- | --- |
| `planning-artifacts/briefs/brief-cicd-2026-11-07/` | Move whole to `initiative-cicd/brief-cicd-2026-11-07/`. Rename `brief.md` to `brief-cicd-2026-11-07.md`. Retain the addendum and memlog. |
| `planning-artifacts/architecture/architecture-cicd-2026-11-07/` | Move whole to `initiative-cicd/architecture-cicd-2026-11-07/`. Rename `ARCHITECTURE-SPINE.md` to `architecture-cicd-2026-11-07.md`. Retain reviews and memlog. |
| `planning-artifacts/sprint-change-proposal-*.md` | Keep each dated version. Move each into `initiative-cicd/<old-stem>/<old-filename>`, preserving headings and history. |
| `specs/spec-cicd/SPEC.md`, `stories.yaml` | Archive bytes unchanged in `initiative-cicd/archive-v6/spec-cicd/`. The new `epic-cicd.md` is the live contract. At the old `SPEC.md` path, leave a small pointer to the live epic and unchanged archived contract so the existing repository instructions still resolve. |
| `specs/spec-cicd/{adoption-execution,baseline-and-targets,module-inventory,pipeline-stages}.md` | Move beside `epic-cicd.md`; preserve their content except for live references. |
| `specs/spec-cicd/{enforcement,gate-classification}.md` | Leave these governance companions in place. Reference them from the epic and keep their live cross-links working. The published agent instructions name these paths directly. |
| `specs/spec-cicd/.memlog.md` | Move beside `epic-cicd.md`, retaining decisions and their chronology. Preserve historical citations. |
| `specs/spec-cicd/stories/*.md` and selected numbered `implementation-artifacts/spec-*.md` | Join to plans per the table below. Move approved legacy duplicates byte-for-byte to `initiative-cicd/archive-v6/implementation-artifacts/` after folding their relevant history. |
| `implementation-artifacts/epic-{10,13,14}-context.md` | Archive unchanged in `initiative-cicd/archive-v6/implementation-artifacts/`. These caches are not authority for the v7 tree. |
| `implementation-artifacts/deferred-work.md` and `deferred-work-archive.md` | Move together to the initiative root. Keep ledger IDs, statuses and historical entries. Repair only live links whose targets moved. |
| Six active standalone specs | Move to a flat v7 `backlog/` leaf plus plan per the table below. Preserve each current state and source evidence. |
| Empty `archive/` | Add `.gitkeep`. No older planning proposal is being retired. |

### What stays at its current path

- Keep both evidence trees, `implementation-artifacts/evidence/` and `specs/spec-cicd/evidence/`, unmodified. Keep legacy top-level raw logs, patch files, run directories and preserved inputs under `implementation-artifacts/` untouched. At the snapshot, 1,698 tracked files across the two source sections would fail the evidence checker if re-added under new paths (size, filename or mode). The checker disables rename recognition. Published evidence receipts also rely on their current paths. No evidence policy change, exemption or audit bypass is proposed.
- Keep the pre-adoption approval files `spec-17-migrate-folders.md`, `spec-18-migrate-projects.md` and `spec-21-migrate-parties.md` unchanged under `implementation-artifacts/`. `docs/pre-adoption-publication.md` cites those exact approval records. Derive their v7 plans from them, reference the source, and keep the original historical links. The three v7 plans are deliberate derivatives, not moves.
- Keep `spec-17-fix-powershell-discovery.md`, `spec-21-frozen-release-timestamp.md`, `spec-26-platform-shared-build-preparation.md` and other implementation files not explicitly mapped above or below as historical/standalone inputs. Similar prefixes alone do not make those separate prerequisites duplicate builds. No extra closed work is reopened or synthesized. Keep `spec-fix-package-owner-loading.md` as standalone draft input.
- Keep source/config files outside the migration scope, including the module checkouts, workflow and validation tooling, installer-owned config, and governance prose outside the output store. The external reference list below separates path follow-ups from immutable historical references.

## Initiative and epic

Use the installed ticket template. Create `initiative-cicd.md` with initiative outcome and criteria summarized from the brief and canonical spec, and `tickets/tickets.toml` with one epic, numeric epic ID `1`. Build the epic from the 16 canonical capabilities and map `CAP-1..16` to epic requirements `R1..16`, keeping the old IDs parenthetically on requirements and adding parent requirement trace. Preserve the intent, all success conditions, constraints, non-goals, assumptions and unresolved questions without weakening the canonical contract. No PRD or classic epic coverage map exists. Trace entries from explicit capability references or clearly supported acceptance criteria, preserve handoff/verification text, and report unproven coverage instead of guessing. Use no declared dependency based merely on listing order. Check prerequisite-like statements against the canonical source and record unresolved explicit prerequisites or ambiguity for review.

**Done when.** The renderer and shared Builds runtime meet the spec's CI, guard, delivery, nightly release, duplicate-scan and all 17 module-acceptance criteria, under the retained repository constraints. The epic stays `in-progress`; the migration does not certify product completion.

### Epic entry and plan mapping

All rows belong to epic 1 in the YAML listing order. Retain the original ID in `v6_key`. Preserve undashed numeric IDs; remove the dash on compound IDs, with the first unused number assigned to a collision without reusing an existing undashed ID or a noncolliding converted ID. The plan destination basename is relative to the epic's `tickets/` directory. Canonical story records are under `specs/spec-cicd/stories/`; `spec-*.md` records in the table are under `implementation-artifacts/`. Entries marked `entry only` have no plan and no implied readiness.

| v6 ID | v7 ID | Title | v7 plan status | Build record | Plan filename |
| --- | ---: | --- | --- | --- | --- |
| 1 | 1 | Maintainer preconditions and remaining checks | done | `1-maintainer-preconditions-and-remaining-checks.md` | `story-maintainer-preconditions-and-remaining-checks-plan.md` |
| 2-1 | 2 | Rename Builds' own workflows | done | `2-1-rename-builds-own-workflows.md` + prior builds | `story-rename-builds-own-workflows-plan.md` |
| 2-2 | 3 | Builds' own quality checks | done | `2-2-builds-own-quality-checks.md` | `story-builds-own-quality-checks-plan.md` |
| 2-3 | 4 | CI config contract | done | `2-3-ci-config-contract.md` | `story-ci-config-contract-plan.md` |
| 2-4 | 5 | Fail-fast CI: build and unit tests | done | `2-4-fail-fast-ci-build-and-unit-tests.md` | `story-fail-fast-ci-build-and-unit-tests-plan.md` |
| 2-5 | 8 | Stage 4: environment setup and hook points | done | `2-5-stage-4-environment-setup-and-hook-points.md` | `story-stage-4-environment-setup-and-hook-points-plan.md` |
| 2-6 | 10 | Sample module self-test and the Windows job | done | `2-6-sample-module-self-test-and-the-windows-job.md` | `story-sample-module-self-test-and-the-windows-job-plan.md` |
| 3-1 | 31 | Spike: OCI containers and NuGet/login in the publish composite | done | `3-1-spike-oci-containers-and-nuget-login-in-the-publish-composite.md` | `story-spike-oci-containers-and-nuget-login-in-the-publish-composite-plan.md` |
| 3-2 | 32 | Release gate jobs and the outcome | done | `3-2-release-gate-jobs-and-the-outcome.md` | `story-release-gate-jobs-and-the-outcome-plan.md` |
| 3-3 | 33 | Create mode: version, audited build, marked draft | done | `3-3-create-mode-version-audited-build-marked-draft.md` | `story-create-mode-version-audited-build-marked-draft-plan.md` |
| 3-4 | 34 | The publish composite | done | `3-4-the-publish-composite.md` | `story-the-publish-composite-plan.md` |
| 3-5 | 35 | Complete mode: reruns finish from the original artifact | done | `3-5-complete-mode-reruns-finish-from-the-original-artifact.md` | `story-complete-mode-reruns-finish-from-the-original-artifact-plan.md` |
| 3-6 | 36 | Rewrite builds-release.yml onto the shared release | done | `3-6-rewrite-builds-release-yml-onto-the-shared-release.md` | `story-rewrite-builds-release-yml-onto-the-shared-release-plan.md` |
| 3-7 | 37 | Bootstrap the first Builds release | done | `3-7-bootstrap-the-first-builds-release.md` | `story-bootstrap-the-first-builds-release-plan.md` |
| 4-1 | 41 | Perimeter contract and library in Builds | done | `4-1-perimeter-contract-and-library-in-builds.md` | `story-perimeter-contract-and-library-in-builds-plan.md` |
| 4-2 | 42 | Setup files and the render | done | `4-2-setup-files-and-the-render.md` | `story-setup-files-and-the-render-plan.md` |
| 4-3 | 43 | Delivery's validate job | done | `4-3-delivery-s-validate-job.md` | `story-deliverys-validate-job-plan.md` |
| 5-1 | 51 | Guard drift detection and the release drift check | done | `5-1-guard-drift-detection-and-the-release-drift-check.md` | `story-guard-drift-detection-and-the-release-drift-check-plan.md` |
| 5-2 | 52 | Guard lints and commitlint | done | `5-2-guard-lints-and-commitlint.md` | `story-guard-lints-and-commitlint-plan.md` |
| 5-3 | 53 | Restore job | done | `5-3-restore-job.md` | `story-restore-job-plan.md` |
| 6 | 6 | Local check command | done | `6-local-check-command.md` | `story-local-check-command-plan.md` |
| 7 | 7 | Delivery: the single write path into modules | done | `7-delivery-the-single-write-path-into-modules.md` | `story-delivery-the-single-write-path-into-modules-plan.md` |
| 8-1 | 81 | Nightly releases | done | `8-1-nightly-releases.md` | `story-nightly-releases-plan.md` |
| 8-2 | 82 | Nightly Builds bump | done | `8-2-nightly-builds-bump.md` | `story-nightly-builds-bump-plan.md` |
| 9 | 9 | Nightly cross-module duplicate scan | done | `9-nightly-cross-module-duplicate-scan.md` | `story-nightly-cross-module-duplicate-scan-plan.md` |
| 10-1 | 101 | Module-agent token | done | `10-1-module-agent-token.md` + prior builds | `story-module-agent-token-plan.md` |
| 10-2 | 102 | Agent instructions and deny entries | done | `10-2-agent-instructions-and-deny-entries.md` | `story-agent-instructions-and-deny-entries-plan.md` |
| 11 | 11 | Pilot migration: Commons and PolymorphicSerializations | done | `11-pilot-migration-commons-and-polymorphicserializations.md` + prior builds | `story-pilot-migration-commons-and-polymorphicserializations-plan.md` |
| 28-1 | 281 | Self-contained maintenance test fixture | done | `28-1-self-contained-maintenance-test-fixture.md` | `story-self-contained-maintenance-test-fixture-plan.md` |
| 28-2 | 282 | One authenticated Builds lookup per delivery run | done | `28-2-one-authenticated-builds-lookup-per-delivery-run.md` | `story-one-authenticated-builds-lookup-per-delivery-run-plan.md` |
| 30-1 | 301 | Verify the CiCd App workflow inventory | done | `30-1-verify-the-cicd-app-workflow-inventory.md` | `story-verify-the-cicd-app-workflow-inventory-plan.md` |
| 30-3 | 303 | Reconcile organization-wide CiCd App access | done | `30-3-reconcile-organization-wide-cicd-app-access.md` | `story-reconcile-organization-wide-cicd-app-access-plan.md` |
| 30-2 | 302 | Document and reproduce validation from a fresh checkout | done | `30-2-document-and-reproduce-validation-from-a-fresh-checkout.md` | `story-document-and-reproduce-validation-from-a-fresh-checkout-plan.md` |
| 28-3 | 283 | Executable fixtures out of evidence | done | `28-3-executable-fixtures-out-of-evidence.md` | `story-executable-fixtures-out-of-evidence-plan.md` |
| 28-4 | 284 | Change-scoped validation and delivery | done | `28-4-change-scoped-validation-and-delivery.md` | `story-change-scoped-validation-and-delivery-plan.md` |
| 28-5 | 285 | Pin-scoped bump checks | done | `28-5-pin-scoped-bump-checks.md` | `story-pin-scoped-bump-checks-plan.md` |
| 28-6 | 286 | Evidence policy and growth stop | done | `28-6-evidence-policy-and-growth-stop.md` | `story-evidence-policy-and-growth-stop-plan.md` |
| 28-7 | 287 | Independent duplicate scan | done | `28-7-independent-duplicate-scan.md` | `story-independent-duplicate-scan-plan.md` |
| 28-8 | 288 | Remove raw evidence from the tree | done | `28-8-remove-raw-evidence-from-the-tree.md` | `story-remove-raw-evidence-from-the-tree-plan.md` |
| 29-1 | 291 | On-demand nightly acceptance | done | `29-1-on-demand-nightly-acceptance.md` | `story-on-demand-nightly-acceptance-plan.md` |
| 12 | 12 | Migrate AI.Tools | done | `12-migrate-ai-tools.md` + prior builds | `story-migrate-ai-tools-plan.md` |
| 13 | 13 | Migrate Works | done | `spec-13-migrate-works-2.md` + prior builds | `story-migrate-works-plan.md` |
| 14 | 14 | Migrate Agents | done | `14-migrate-agents.md` + prior builds | `story-migrate-agents-plan.md` |
| 15 | 15 | Migrate McpCli | done | `spec-15-migrate-mcpcli.md` | `story-migrate-mcpcli-plan.md` |
| 16 | 16 | Migrate Conversations | done | `spec-16-migrate-conversations.md` | `story-migrate-conversations-plan.md` |
| 17 | 17 | Migrate Folders | done | `spec-17-migrate-folders.md` (copy, original retained) | `story-migrate-folders-plan.md` |
| 18 | 18 | Migrate Projects | in-progress | `spec-18-migrate-projects.md` (copy, original retained) | `story-migrate-projects-plan.md` |
| 29-3 | 293 | Long-running nightly wait continuation | done | `29-3-long-running-nightly-wait-continuation.md` | `story-long-running-nightly-wait-continuation-plan.md` |
| 19 | 19 | Migrate ChatBot | in-progress | `spec-19-migrate-chatbot.md` | `story-migrate-chatbot-plan.md` |
| 20 | 20 | Migrate EventStore | in-progress | `spec-20-migrate-eventstore.md` | `story-migrate-eventstore-plan.md` |
| 31-1 | 311 | Shared native build reuse in Builds.Module.Cli | done | `31-1-shared-native-build-reuse-in-builds-module-cli.md` + prior builds | `story-shared-native-build-reuse-in-builds-module-cli-plan.md` |
| 21 | 21 | Migrate Parties | in-progress | `spec-21-migrate-parties.md` (copy, original retained) | `story-migrate-parties-plan.md` |
| 31-2 | 312 | Shared rollout tools, prepared OCI inputs and Debug/source composition support | entry only | — | — |
| 22 | 22 | Migrate Memories | in-progress | `spec-22-migrate-memories.md` | `story-migrate-memories-plan.md` |
| 24 | 24 | Migrate FrontComposer | entry only | — | — |
| 23 | 23 | Migrate Tenants | in-progress | `spec-23-migrate-tenants.md` | `story-migrate-tenants-plan.md` |
| 25 | 25 | Migrate Timesheets | in-progress | `spec-25-migrate-timesheets.md` | `story-migrate-timesheets-plan.md` |
| 26 | 26 | Migrate Platform | in-progress | `spec-26-migrate-platform.md` | `story-migrate-platform-plan.md` |
| 27-1 | 271 | Delete legacy Builds CI/CD | entry only | — | — |
| 27-2 | 272 | Rewrite the standard and re-measure | entry only | — | — |
| 29-2 | 292 | Harden nightly ready publication | draft | `29-2-harden-nightly-ready-publication.md` | `story-harden-nightly-ready-publication-plan.md` |


The eight active epic entries keep `in-progress`. Of the rest, 48 remain `done`, one is `draft` and four are entry-only. The older active records for **Works (13)** and **native build reuse (31-1)** are superseded by later completed records for the same stories. Preserve both older records as prior build history, including their original status, without reopening the two completed tickets. For Works, the numbered revision `spec-13-migrate-works-2.md` is the completed closeout. Use it as the primary moved plan, fold in the canonical story record's criteria and history, and archive that displaced canonical copy unchanged. For native-build reuse, the 2026-12-04 canonical plan is the latest and owns status. Folders' approval stays the adoption authority, not the distinct PowerShell discovery prerequisite.

### Standalone active builds

The six separate deliverables below carry `in-progress` as standalone backlog plans. Write intent and verification leaves without interpreting overlapping Projects qualification scopes as new dependencies or as duplicates. Do not create an extra epic or begin any product work.

| v6 file in implementation-artifacts | v7 leaf in backlog | v7 plan in backlog |
| --- | --- | --- |
| `spec-19-chatbot-latest-dependencies.md` | `story-chatbot-latest-dependencies.md` | `story-chatbot-latest-dependencies-plan.md` |
| `spec-fix-projects-publication-checks.md` | `bug-fix-projects-publication-checks.md` | `bug-fix-projects-publication-checks-plan.md` |
| `spec-fix-projects-publication-gates.md` | `bug-fix-projects-publication-gates.md` | `bug-fix-projects-publication-gates-plan.md` |
| `spec-gh-9-qualify-mcpcli-projects-live-ci.md` | `story-gh-9-qualify-mcpcli-projects-live-ci.md` | `story-gh-9-qualify-mcpcli-projects-live-ci-plan.md` |
| `spec-projects-g6-hosted-gate-repair.md` | `bug-projects-g6-hosted-gate-repair.md` | `bug-projects-g6-hosted-gate-repair-plan.md` |
| `spec-upgrade-hexalith-package-versions.md` | `story-upgrade-hexalith-package-versions.md` | `story-upgrade-hexalith-package-versions-plan.md` |


### Additional prior build sources

Archive each listed implementation source unchanged after joining its history. Where the proposed Works primary differs from the table's existing story record, the archived canonical story belongs under `archive-v6/spec-cicd/stories/`.

| v6 ID | Earlier/displaced record(s) |
| --- | --- |
| 2-1 | `spec-2-1-rename-builds-own-workflows.md` |
| 10-1 | `spec-10-1-module-agent-token.md` |
| 11 | `spec-11-pilot-migration-commons-and-polymorphicserializations.md` |
| 12 | `spec-12-migrate-ai-tools.md` |
| 13 | `spec-13-migrate-works.md`, `stories/13-migrate-works.md` |
| 14 | `spec-14-migrate-agents.md` |
| 31-1 | `spec-31-1-shared-native-build-reuse.md` |


Only assert a baseline when the record provides a trustworthy commit or equivalent. Validate source-specific baseline references where available, including ones from other repositories, without substituting current HEAD. Record missing or unresolved baselines. If amount of joined history risks the 256 KiB cap, retain original bytes in the archived sources and use explicit links in the live plan instead of duplicating large raw output.

## Paths, configuration, and Git

- Compute a path map for all moves, including links inside moved files back to old evidence paths and other moved documents. Resolve relative links, frontmatter paths, References, anchors and live key mentions with source-relative semantics. Repair live references in the store only. Do not rewrite archived records, historical evidence, or preserved approval files; list already-dead historical links separately. Keep the two retained live governance companions linked to current destinations where needed. Where other stored prose has internal live links, repair those without moving the prose.
- Set `[core] active_initiative = "initiative-cicd"` in ignored `_bmad/custom/config.user.toml`, preserving existing answers. No output-folder override is needed; no existing custom path setting names a planned move. TEA points outside the planning folder. No retired `bmad-agent-po` key-file exists to clean. Leave classic installer files and config values untouched, since the current `--clean` is broader than Method's artifact-migration scope. No 6.13 fold applies.
- Before moving, recheck the start commit, backup, clean index and target collisions. Use `git mv` for tracked moves. The pre-migration state is already committed; do not make an empty baseline commit. After approval, use local conventional commits for each changed migration phase, never stage the backup and never push. Validate the complete resulting diff against the input commit with `tools/check_evidence.py`.
- Outside the store the Method guide calls for reporting prior paths without editing those files. In the list below, old-target citations that resolve after the move remain historical references or supported compatibility paths. Any live citation to a moved file is a follow-up for the repository owner, including the README qualification link and moved story and proposal links in the App inventory guide. Do not rewrite exact historical patches or retained approval receipts.

<details>
<summary>External reference inventory from the input commit</summary>


- `.agent/skills/bmad-loop-resolve/SKILL.md` at 36
- `.agent/skills/bmad-workflow-builder/assets/sample-customize-product-brief.toml` at 27
- `.claude/skills/bmad-workflow-builder/assets/sample-customize-product-brief.toml` at 27
- `AGENTS.md` at 6, 12, 30
- `README.md` at 79
- `docs/cicd-app-inventory.md` at 127, 138, 175, 179, 194, 202
- `docs/contracts-prerequisites/approval.json` at 5
- `docs/contracts-prerequisites/eventstore-tests.json` at 502, 571
- `docs/contracts-prerequisites/mcp.json` at 4
- `docs/contracts-prerequisites/projects-source.json` at 2
- `docs/contracts-prerequisites/projects-tests.json` at 82
- `docs/duplicate-scan.md` at 889
- `docs/pre-adoption-publication.md` at 33, 34, 35, 77
- `docs/projects-ci-gates-repair.md` at 61
- `docs/projects-g6-catalog-acquisition.md` at 159, 166, 191
- `docs/proposals/contracts-prerequisites/projects-prerequisite-policy.patch` at 582, 1770, 2468, 2846
- `docs/proposals/works-builds-resync-20261117.json` at 120
- `setup/README.md` at 512, 587
- `tools/qualification/pre-adoption/parties/fixtures/current-preparation.patch` at 5, 383, 435, 731, 783, 2168, 2291, 2345, 2387, 2389, 2399, 2448, 11053, 16323, 16324, 16326, 16327, 16328, 16329, 16330, 16331, 16413, 16423, 18546, 18652, 18655, 18656, 18657, 18676, 18747, 19335, 19339, 21392


</details>

## Verification to record after approval

1. Reconcile every source file from the backup to a destination or the documented retained classes. Confirm protected evidence and approval sources are byte-identical.
2. Check both document run folders retained every original file and their new main filenames, all seven proposal versions are present, and initiative, backlog and archive exist.
3. Run `uv run _bmad/method/scripts/tickets.py --project-root "$PWD" status initiative-cicd`; reconcile 61 epic entries and six standalone builds with the manifest. Use `find` to confirm every plan joins its entry or backlog leaf and no epic story leaves were generated.
4. Verify build types, exact status counts and source identities, older status preservation, prior builds and recorded baselines. No retrospective or classic sprint status was found.
5. Check every covers ID is in the corresponding parent, capability and prerequisite preservation, and record any unmapped or unresolved source material. No pre-release same-named spec folder was found and there is no fold to verify.
6. Verify all rewritten live paths and anchors resolve, and all newly moved paths pass size, raw extension and executable checks. Report pre-existing dead historical paths separately.
7. Verify active initiative and unchanged output folder through the effective configuration, same-repository ownership, Git history for tracked moves, backup fidelity, unchanged build and publication policy and evidence-gate success against the exact input commit.
8. Record every checklist result, missing baselines and any remaining external path follow-up in this plan. Recheck Method v7-preview detection. Confirm all decisions and exceptions made at approval before declaring this complete.

## Verification record

Verified 2026-12-04 after the approved carry-forward. Input revision `ce9224c4d5347a7580fd1989f77245782bb79632`. Migration changes were verified through `417f5a09a0b2aef431dd29f4d08a975aca3b65e5` plus the final report/link corrections. No push, module edit, product build, release, migration of another module or audit exception was part of this work.

| Check | Result |
| --- | --- |
| Source coverage and backup | All 5716 backup output files reconcile to the current path or a mapped move. 5598 retained paths are byte-identical, including both evidence trees and the three published pre-adoption approvals. 13 archived source files are byte-identical. The two retained governance files were checked as live documents. The backup also retains the original BMad configuration. |
| Document layout and versions | Both dated run folders kept all files and now have matching main filenames. All seven change proposals remain. Initiative, flat backlog and archive are present. |
| Ticket store and status | Installed BMad `status`, `find` and `trace` passed. Epic 1 has 61 entries in the original order, with 48 done, eight in-progress, one draft plan and four entries without plans. The separate backlog has six in-progress builds. All 67 lookups resolve as designed. |
| Plan coverage and history | All 63 plans have a v7 build type and join one entry or backlog leaf. The two superseded active records for Works and native build reuse remain unchanged in the archive and do not reopen newer completed tickets. Nine explicit dependency edges across eight entries resolve with no order conflicts. External product-scope decisions and Builds release prerequisites remain in the original handoffs. |
| Requirement trace | All 16 inherited requirements resolve, with no dangling or uncovered requirements. V6 entries 30-2, 28-6 and 28-8 retain their exact verification scope without assigning unsupported capability coverage. Trace is clean. |
| Live paths and historical exceptions | Verified 584 local Markdown link/anchor and frontmatter references. Historical fenced examples and the archived files were not reinterpreted as live source. Previously dead historical links are listed below. The external references above were reported, not edited. |
| Configuration and layout detection | The effective active initiative is `initiative-cicd` in the ignored personal override, output remains `_bmad-output`, and the store resolves as `repo`. No moved module configuration key, 6.13 pre-release spec or remaining v7-preview flat breakdown was found. Other installer settings and modules were left unchanged. |
| Git, exact history and evidence policy | All 116 tracked moves were byte-exact in their move commits and verified with `git log --follow`. The backup is ignored and not tracked. No product/workflow files changed. The evidence checker was run against the exact migration input commit. |

### Historical references already unavailable

- `initiative-cicd/tickets/epic-cicd/tickets/story-bootstrap-the-first-builds-release-plan.md` retains `../../../../.bmad-loop/runs/20261111-102637-40e4/resolve/3-7/registry-prerequisite.json` from the original build record. That run artifact or local worktree was already unavailable; no substitute was asserted.
- `initiative-cicd/tickets/epic-cicd/tickets/story-migrate-memories-plan.md` retains `/home/administrator/projects/hexalith/cicd-story-22/AGENTS.md` from the original build record. That run artifact or local worktree was already unavailable; no substitute was asserted.
- `initiative-cicd/tickets/epic-cicd/tickets/story-spike-oci-containers-and-nuget-login-in-the-publish-composite-plan.md` retains `../../../../.bmad-loop/runs/20261110-023240-d0a1/resolve/3-1/prerequisite-evidence.json` from the original build record. That run artifact or local worktree was already unavailable; no substitute was asserted.

### Baseline availability

60 plans retain a locally resolvable source baseline. No baseline was inferred from the migration HEAD.

- No trustworthy baseline was recorded in the source for `backlog/bug-projects-g6-hosted-gate-repair-plan.md`.
- No trustworthy baseline was recorded in the source for `initiative-cicd/tickets/epic-cicd/tickets/story-harden-nightly-ready-publication-plan.md`.
- `initiative-cicd/tickets/epic-cicd/tickets/story-shared-native-build-reuse-in-builds-module-cli-plan.md` records `1c510f636700c21db4633e43f4afb780fc51050d`, which was not present in the local repository object stores checked. The original source field was preserved without claiming it was verified.

### Follow-up

- External links from the README and App inventory guide into moved proposals and stories remain for owner follow-up. The compatibility pointer at the old CiCd SPEC path, retained governance documents and pre-adoption approval citations still resolve. Historical patch and approval receipts are unchanged.
- Sofia, the Product Owner, now manages the initiative and ticket tree. Use BMad Build for the next eligible entry, Code Review for a historical plan, or Retrospective for the epic. Standalone intent remains valid input. The verified backup remains local for the owner to retain or remove.
