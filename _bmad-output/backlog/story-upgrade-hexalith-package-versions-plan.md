---
title: 'Upgrade package versions across Hexalith'
type: "chore"
created: '2026-12-04'
status: "in-progress"
route: 'dispatch'
review_loop_iteration: 0
context: []
baseline_commit: 'a43085ae85939e4e3cf92f6d1838e5fe77a03507'
ticket: "story-upgrade-hexalith-package-versions"
baseline_revision: "a43085ae85939e4e3cf92f6d1838e5fe77a03507"
---


<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

Refresh direct .NET dependencies for all Hexalith projects in the CiCd workspace, including Aspire, Dapr, Hexalith packages, and other dependencies. Update the shared Builds catalog first. Then align consumer-owned pins and verify each module against the resulting catalog.

## Boundaries & Constraints

**Always:** Select the latest listed stable version compatible with each project's target framework, dependency constraints, and release contracts. For existing prerelease-only integrations, use the newest compatible release on their existing channel. Keep coordinated Hexalith families on a complete published set. Record any pin retained for compatibility or package/source identity, with the exact reason. Use fresh clean baselines and isolate verification in `run-with-temp`.

**Never:** Overwrite existing checkout changes, edit CiCd-owned module paths directly, promote an unreleased Builds revision through CiCd, or weaken build, audit, or test gates. Keep results local unless asked to publish.

| Scenario | Input / State | Expected Output / Behavior |
|---|---|---|
| Current dependency | Selected pin already matches the compatible listed release | Retain and report it |
| Compatible upgrade | All related packages and exceptions can move together | Update the owning declaration and exercise its consumers |
| Release or compatibility constraint | No complete compatible family or candidate Builds is unpublished | Record the blocker and verify the candidate locally without changing released pin policy |

</frozen-after-approval>

## Code Map

- `../builds/Props/Directory.Packages.props` is the shared catalog. `Props/release-declarations.json`, `Tools/ci/update_package_family.py`, and `Tools/package-version-{audit,exceptions}.json` govern complete Hexalith families, audit provenance, and explicit tooling pins.
- Builds `origin/main` is `0261d3ad49229f1cccf0faf6c67ac0774e917751`. It already uses Aspire Hosting/AppHost 17.0.1 and Dapr.Client 1.19.1. Aspire.AppHost.Sdk and several Aspire packages still use 17.0.0. The official family discovery returned no complete stable family update. A broad NuGet feed scan found 43 possible newer stable selections among 338 catalog declarations before listing and compatibility checks.
- CiCd `builds-version` is `v6.13.1` (`f484b4f1f0b0c614ceca920e11a34cc46b4f9a51`), also the newest published tag found. `setup/`, `rendered/`, and `docs/nightly.md` own delivery to registered consumers. `.gitmodules` defines the workspace reference inventory, including unregistered consumers.
- Most version selection is inherited. Inspect module `Directory.Packages.props`, AppHost SDK project declarations, and tool manifests for explicit differences. Start with Folders, McpCli, Memories, Parties, and Timesheets for Aspire overrides, and FrontComposer, Memories, Parties, and Works for Hexalith overrides. AI.Tools has no root .NET solution.

## Tasks & Acceptance

- [x] `../builds/Props/Directory.Packages.props` and audit/declaration files — compare the candidate packages with NuGet listings, apply supported changes and regenerate the revision-bound audit using existing Builds tools.
- [ ] Module package props, projects, and tool manifests — reconcile owner pins against the candidate catalog in clean checkouts. Preserve intentional fixture and compatibility pins unless their owning checks pass with the replacement.
- [x] `builds-version` / `rendered/` — use CiCd promotion rules only when an eligible published release exists. Otherwise document the exact unpublished candidate and leave delivery configuration unchanged.
- [x] Record one result per repository with baseline, changed pins, exact verification commands and outcome, and any remaining blockers.

**Acceptance Criteria**

- Given fresh baselines, when comparing every direct managed dependency with its package feed, then each outdated pin is upgraded or has a specific recorded exception.
- Given the candidate catalog and module pins, when running the Builds audit and module package-mode builds and affected tests, then checks pass or the exact module blocker is recorded without claiming it was upgraded successfully.
- Given pre-existing edits or an unpublished catalog candidate, when checking workspace and delivery state, then user changes and released policy remain intact.

## Implementation Notes

- Local candidate only. Builds tip `393ce83cfaa58f0015ef77f1951f0d238ee48fee`, tree `c48355c1ad5c1488a52a0f5b9cbe1d7322e930ca`, catalog blob `5adf618318c5631f824eb8265c24dc9314a947ed`, audit blob `4f70425c05c04c9f8d74841c7d37e3bf44acf688`. Catalog commit `83cea66fb7c55d695fb5edf8fba6e0b1b086b41b` records 43 upgrades. Official audit passed for 337 packages and 158 families. Current Dapr SDK and all complete Hexalith family selections remain unchanged.
- The candidate bundle, owner patches and per-repository verification report are in the local state directory `hexalith-package-refresh-20261204`. Archive SHA-256 `2ca3c647358a3a433a4df9b015ac02e34e2b2f7ce9e49e3f7bafc0d60c6d3870`. Results report SHA-256 `efb3ea4ca340946fda37c0734082fd2d05cdb914035160c1092037dbf8b3922b`. Archive and Git bundle integrity checks passed.
- Builds and 11 consumer Release solutions built. Full qualification remains open because some module tests failed or timed out and some source-identity or topology prerequisites are unavailable. Examples include the missing published tag for Conversations' exact Platform input and the unavailable 17.0.1 Aspire CLI GitHub archive. Retained the analyzer pin that produced S2365 failures at its newest version. The report lists each retained pin and module result.
- `git diff --exit-code HEAD -- builds-version rendered` passed. No promotion or publication. Existing checkouts were unchanged. Keep this story in progress until module qualification is resolved.
- Rollout repair candidate `3d0e58243cab2134354e69b21f5dae2a09e57101` replaces the missing Aspire GitHub archive with one pinned, signed NuGet native artifact. It verifies the package, signer, binary and embedded DCP/dashboard. All 46 CI environment tests, live setup and exact-target disposable AppHost start/stop passed.
- Platform file-based AppHost baseline and candidate both build with Builds in a real direct checkout. McpCli's isolated benchmark passed on baseline and candidate. The focused Timesheets owner-evidence method passed all 15 cases on both. EventStore's health test returned 503 on both because the in-process fixture had no activated route catalog. A fixture-only patch supplies a serving readback and all 12 rate-limiting tests pass with their original assertions. The live Redis-dependent fixture has a fixed port already in use by `dapr_redis` and was not run against that existing data store.
- The Parties McpCli 5.0.3 patch passes standalone restore and clears the Tenants cohort guard. Its standalone build then fails because pinned Memories source needs `RoutedObservationSnapshot`, absent from published Memories.EventStore 4.1.4 and 4.1.5. Conversations still requires a released Platform source with the same released Builds pin. Its required source has no release tag, and Platform v2.17.0 pins Builds v6.12.4. No tag or published policy was changed.
- The final rollout repair rerun passed both Builds workspace-plan cases on baseline and candidate, all 1,112 Timesheets server tests on the candidate, and 1,221 McpCli Core tests on each revision (five existing skips per lane). One earlier busy-run McpCli candidate exceeded the unchanged benchmark limit. The repair bundle SHA-256 is `1a74548a8f02ad5eb7cd819ed38d85753bca5e0de08b8374472ce0bb6007fba3` for the Builds Git bundle. See local `ROLLOUT-REPAIR.md` for runnable commands in the verification logs.

## Spec Change Log

## Review Triage Log

## Verification

- Buildings catalog audit generator and `pwsh -NoProfile -File Tools/validate-package-version-audit.ps1`.
- Each applicable module's documented package-mode Release build and affected test projects, plus source/topology checks where the selected cohort or AppHost is affected.
- If CiCd's published pin advances, render and check parity, then run `tools/check_global.py --suites pin` with the repository's documented wrapper and prerequisites.
