---
title: '21: Commit, Qualify, and Push Parties v6.17.3 Product Prep'
type: chore
ticket: ''
created: '2026-12-12'
status: built
baseline_revision: 'bfc489764951bbf3eed78f0a407c92d2a69aa2bf'
route: full
route_source: auto
risk: high
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - docs/pre-adoption-publication.md
  - _bmad-output/implementation-artifacts/spec-21-migrate-parties.md
  - _bmad-output/specs/spec-cicd/evidence/21/readiness-2026-12-12.md
  - _bmad-output/specs/spec-cicd/evidence/21/preparation-push-2026-12-05.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** `references/Hexalith.Parties` (`fix/story-21-v6173-product-prep`, based on `origin/main` `fca671a38e494f68b5fa832731687859ee952b88`) holds 13 uncommitted product preparation edits aligning Parties with the Builds `v6.17.3` (`EventStore 6.0.0`) cohort, but they have not been committed, qualified under Story 21's approved pre-adoption substitute, or published to `Hexalith/Hexalith.Parties`.

**Approach:** Commit the 13 product changes cleanly, run Story 21's full pre-adoption substitute qualification in isolated `run-with-temp` standalone clones against immutable Builds `v6.17.3` (`790220851f5af95b5f1ec659bb05fb5636d518f2`), push the verified commit via `gh-module-agent`, verify remote readback, and record a compact exact-input qualification/publication receipt under `_bmad-output/specs/spec-cicd/evidence/21/`.

**Success signal:** Every required substitute check (fresh unadopted base, owned-perimeter byte/mode/gitlink invariance, released `v6.17.3` `audit_lint` + `guard_actions`, pinned dual-config exact-message commitlint over `origin/main..HEAD`, audited Release package-mode build and approved retained suites) passes on the exact committed tree, the pushed commit is verified remotely via `gh-module-agent`, and a compact receipt with digests is saved.

## Boundaries & Constraints

**Always:** Use `GH_CONFIG_DIR="$HOME/.config/gh-module-agent"` for `Hexalith.Parties` remote operations; keep `references/Hexalith.Parties` free of nested submodule initialization; run disposable clones, private NuGet caches, and raw logs inside `run-with-temp` `$TMPDIR`; run released guard checks from committed immutable Builds `v6.17.3` (`790220851f5af95b5f1ec659bb05fb5636d518f2`); lint every commit in `origin/main..HEAD` against both Builds `v6.17.3` `commitlint_bridge.mjs` and Parties `commitlint.config.mjs`; keep any added/modified file under `_bmad-output/` <= 256 KiB.

**Never:** Edit any owned-perimeter file, `references/Hexalith.Builds`, or any non-authorized `references/*` gitlink in `Hexalith.Parties`; invent `.github/hexalith-ci.json`; weaken NuGet audits, analyzers, or tests; add skip markers or `skip-checks` trailers; switch credentials on refusal; register `setup/Hexalith.Parties.yml`, render adoption, or claim adoption/hosted CI/nightly acceptance (Story 21 remaining tasks cover registration, AD-21 provisioning, Platform tag alignment, and App adoption); push `Hexalith.CiCd` `main`.

**Human decisions (2026-12-12):**
- Push the qualified commit directly to `Hexalith/Hexalith.Parties` `origin/main` (fast-forward from `fca671a38e494f68b5fa832731687859ee952b88`) via `gh-module-agent`.
- Full retained suites for this pre-adoption push = audited Release package-mode build (`HexalithSourceMappingMode=package` with Builds `v6.17.3`) of `Hexalith.Parties.Standalone.slnx` + all 16 retained unit test projects (`Aspire.Tests`, `Contracts.Tests`, `Authentication.Tests`, `Client.Tests`, `Server.Tests`, `Projections.Tests`, `Security.Tests`, `AdminPortal.Tests`, `ConsumerPortal.Tests`, `UI.Tests`, `Picker.Tests`, `Mcp.Tests`, `Tests`, `Sample.Tests`, `Ci.Tests`, `Catalog.Tests`) + `.github/actions/after-unit-tests` checks (manifest validation, `render-platform-declaration.py --check`, 4 Python `scripts/` contract suites, `test_restored_assets`, `tests/e2e` `test:config` + `typecheck`, and Playwright `npm run test:ui`). Document `Platform.*` lifecycle suites as blocked on untagged `references/Hexalith.Platform` (`f64f8d92` / `HXW011`) and live Dapr integration suites as out-of-scope for this push.
- Record `_bmad-output/specs/spec-cicd/evidence/21/preparation-push-2026-12-12.md`, append to `story-migrate-parties-plan.md`, update `references/Hexalith.Parties` gitlink after remote readback confirms the commit on `origin/main`, and commit locally on `Hexalith.CiCd` `main` (never pushing `Hexalith.CiCd` `main`).
- **Renegotiated 2026-12-12 (Blocker 1 — `McpCli` `NU1109`):** Authorize advancing the non-owned product dependency gitlink `references/Hexalith.McpCli` from `ba23f791efefcb4a9a82a73330f6dfad583e5a86` to immutable release `v6.0.0` (`abb88af37388ad9daede3a0f01e48b507eeb1a29`, authenticated remotely), keeping all 16 owned-perimeter entries (including `references/Hexalith.Builds`) and the other 10 direct `references/*` gitlinks byte-, mode-, and OID-identical to `fca671a38e494f68b5fa832731687859ee952b88`.
- **Renegotiated 2026-12-12 (Blocker 2 — `Tenants` `CS0246` in default standalone mode):** Scope this pre-adoption push's Release build gate to `HexalithSourceMappingMode=package` with Builds `v6.17.3` (matching shared CI's package-mode lane), and explicitly document default standalone mode (`HexalithSourceMappingMode != 'package'`) as blocked upstream on unreleased `references/Hexalith.Tenants` (`c6c774f0`) vs published NuGet `Hexalith.Tenants.Contracts` `8.1.3`.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| PREP-01 | Owned-perimeter invariance | Candidate tree vs base `fca671a3` | All 16 owned entries + 10 other `references/*` gitlinks byte/mode/OID identical; `references/Hexalith.McpCli` updated solely to immutable `v6.0.0` (`abb88af37388ad9daede3a0f01e48b507eeb1a29`); `.github/hexalith-ci.json` absent | Fail qualification and abort push |
| PREP-02 | Remote drift or sudden adoption | Live `Hexalith/Hexalith.Parties` `origin/main` re-check immediately before push | `origin/main` still `fca671a3` and `.github/hexalith-ci.json` returns HTTP 404 | Stop before push; rebase/re-qualify or switch to adopted `check.py` |
| PREP-03 | Commitlint mismatch | Commit message on `fix/story-21-v6173-product-prep` | Passes both Builds `v6.17.3` `Tools.lint_message` (no `chore`, no skip-ci) and Parties `commitlint.config.mjs` | Amend commit message and re-qualify before push |
| PREP-04 | Product build/test failure | Audited Release build (`NuGetAudit=true/all/low`, `TreatWarningsAsErrors=true`) + retained suites | Zero warnings/errors and passing retained suites | Fix product defect, re-commit, re-run full affected qualification; never weaken audits or add skips |
| PREP-05 | Guard / audit lint refusal | Exported `v6.17.3` `audit_lint.lint` + `guard_actions.lint` with locked `npm ci --ignore-scripts` + `npm audit signatures` | Both pass on exact committed candidate tree | Stop and report/fix product cause; never bypass online verification |

</frozen-after-approval>

## Code Map

- `references/Hexalith.Parties` (`fix/story-21-v6173-product-prep` at `fca671a38e494f68b5fa832731687859ee952b88`, tree `e215909ee9f59a6f176835b736499e9d8aaaefe9`) -- 13 modified product files (`.config/dotnet-tools.json`, `Directory.Build.props`, `Directory.Build.targets`, `Directory.Packages.props`, `Directory.Solution.targets`, `scripts/PartiesHostedRuntime.props`, `src/Hexalith.Parties.Aspire/Hexalith.Parties.Aspire.csproj`, `tests/Hexalith.Parties.Ci.Tests/{AspireRuntimePreparationTests,CommonsHttpRestoreRoutingTests,MemoriesRefreshCompilationTests,StandaloneSolutionTests}.cs`, `tests/Hexalith.Parties.Contracts.Tests/Hexalith.Parties.Contracts.Tests.csproj`, `tests/Hexalith.Parties.Tests/FitnessTests/RetainedCatalogViewTests.cs`).
- `references/Hexalith.Builds` (`v6.17.3`, commit `790220851f5af95b5f1ec659bb05fb5636d518f2`, immutable release confirmed) -- source for exported `Github/lib/{audit_lint,expected_state,guard_actions,guard_tools}.py`, `Github/guard/package-lock.json` (SHA-256 `6d5eb3e51a8cf1c7bdc0349444d8d09b4bc9f5a37d91447795008c09861fdb46`), and `Props/Directory.Packages.props` (`EventStore 6.0.0`, `Memories 4.2.0`, `McpCli 6.0.0`, `FrontComposer 6.4.0`, `Tenants 8.1.3`, `Commons 3.0.7`, `Microsoft.Bcl.Cryptography 11.0.1`).
- `references/Hexalith.Parties/.github/actions/after-unit-tests/action.yml` -- sole custom composite action (manifest validation, `render-platform-declaration.py --check`, 4 Python contract unittest modules, `tests/e2e` `test:config` + `typecheck`, `test_restored_assets`, Playwright `npm run test:ui`).
- `references/Hexalith.Parties/commitlint.config.mjs` -- owning repository commitlint config (must pass alongside Builds `v6.17.3` `commitlint_bridge.mjs`).
- `tools/qualification/pre-adoption/parties/qualify-push.py` -- historical reference pattern only (hardcoded to `a575021f`); do not modify; run fresh disposable qualification logic under `$TMPDIR`.
- `_bmad-output/specs/spec-cicd/evidence/21/preparation-push-2026-12-05.md` -- compact Markdown receipt format to follow for the new `preparation-push-2026-12-12.md` receipt.
- `_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-migrate-parties-plan.md` -- append concise publication entry under `## Preparation Publication` without touching `<frozen-after-approval>`.

## Tasks & Acceptance

**Execution:**
- [x] `references/Hexalith.Parties` -- advance non-owned `references/Hexalith.McpCli` gitlink to immutable `v6.0.0` (`abb88af37388ad9daede3a0f01e48b507eeb1a29`) without initializing nested submodules (`git update-index --cacheinfo 160000,abb88af37388ad9daede3a0f01e48b507eeb1a29,references/Hexalith.McpCli`), review `git diff --cached --check`, and amend/commit with a Conventional Commit message accepted by both Builds `v6.17.3` and Parties `commitlint.config.mjs` -- freezes exact candidate commit/tree for qualification.
- [x] `$TMPDIR` (via `run-with-temp`) -- prove owned-perimeter byte/mode/gitlink invariance across all 16 owned entries + 10 unchanged `references/*` gitlinks + authorized `references/Hexalith.McpCli` `abb88af3` vs `fca671a3`, and run exported immutable Builds `v6.17.3` `audit_lint.lint`, `guard_actions.lint`, and dual-config commitlint over `origin/main..HEAD` -- satisfies policy and perimeter gates.
- [x] `$TMPDIR` standalone clone (via `run-with-temp`) -- run audited Release package-mode restore/build (`UseHexalithProjectReferences=false`, `NuGetAudit=true`, `NuGetAuditMode=all`, `NuGetAuditLevel=low`, `TreatWarningsAsErrors=true`, `HexalithSourceMappingMode=package` with Builds `v6.17.3` catalog), all 16 retained unit test projects on the exact final candidate tree, and `.github/actions/after-unit-tests` checks including Playwright `npm run test:ui`, capturing SHA-256 digests of raw outputs in `$TMPDIR` (documenting default standalone mode as blocked upstream on unreleased `Tenants` `c6c774f0` vs NuGet `8.1.3`) -- proves exact candidate tree builds and passes all approved retained suites.
- [x] `references/Hexalith.Parties` -- re-verify live `origin/main` is still `fca671a38e494f68b5fa832731687859ee952b88` and unadopted (`.github/hexalith-ci.json` HTTP 404), push directly to `origin/main` via `GH_CONFIG_DIR="$HOME/.config/gh-module-agent"`, fast-forward local `main`, and authenticate remote ref readback via `git ls-remote origin refs/heads/main` -- publishes verified product preparation safely.
- [x] `_bmad-output/specs/spec-cicd/evidence/21/preparation-push-2026-12-12.md`, `_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-migrate-parties-plan.md`, and `references/Hexalith.Parties` gitlink -- record compact exact-input qualification/publication receipt (<= 256 KiB, zero raw logs), update Story 21 publication section, update submodule gitlink to the remotely verified commit, and commit locally on `Hexalith.CiCd` `main` (never pushing `Hexalith.CiCd` `main`), then verify with `tools/check_evidence.py` -- preserves durable audit trail.

**Acceptance Criteria:**
- PREP-01: WHEN comparing the pushed Parties commit tree against `fca671a38e494f68b5fa832731687859ee952b88`, all 16 owned entries and 10 non-McpCli direct `references/*` gitlinks shall match byte-, mode-, and OID-for-OID, `references/Hexalith.McpCli` shall equal immutable `v6.0.0` (`abb88af37388ad9daede3a0f01e48b507eeb1a29`), and `.github/hexalith-ci.json` shall remain absent.
- PREP-02: WHEN running exported immutable Builds `v6.17.3` (`790220851f5af95b5f1ec659bb05fb5636d518f2`) guard tooling with locked npm install and signature verification, `audit_lint`, `guard_actions`, and dual-config commitlint over every commit in `origin/main..HEAD` shall exit 0.
- PREP-03: WHEN restoring, building in audited Release package mode, and executing the approved retained product suites in a fresh standalone clone under `run-with-temp`, all required checks shall exit 0 with zero warnings/errors and recorded output SHA-256 digests.
- PREP-04: WHEN pushing via `gh-module-agent` after fresh-base re-verification, `git ls-remote origin refs/heads/main` shall confirm the exact qualified commit SHA on `Hexalith/Hexalith.Parties` `origin/main`, and `tools/check_evidence.py` shall exit 0 on the local `Hexalith.CiCd` receipt commit.

## Implementation Notes

- 2026-12-12: Full qualification of the initial 13-file candidate caught 6 Parties product defects (`HexalithCatalogMcpCliVersion` forwarding, hosted runtime `Microsoft.Bcl.Cryptography` `11.0.1` transitive pin for pre-`v6.17.3` Builds catalogs, `prepare-native-admin-ui-artifact.py` `6.0.0` allowlist, `.config/dotnet-tools.json` kept at `6.16.2` until Builds cutover, `docs/architecture.md` & `docs/project-overview.md` `Memories 4.2.0` tables, `EventStoreGatewayRoutingTests` EventStore `6.0.0` redacted query error detail, `CommonsHttpRestoreRoutingTests` & `StandaloneSolutionTests` expectations) plus two external submodule-pin blockers (`references/Hexalith.McpCli` `ba23f791` hardcoding `Commons.UniqueIds 3.0.5` causing `NU1109` in `Contracts.Tests`, and unreleased `references/Hexalith.Tenants` `c6c774f0` failing default standalone mode with `CS0246` against NuGet `8.1.3`).
- 2026-12-12 (after human renegotiation): Advanced non-owned `references/Hexalith.McpCli` to remotely verified immutable `v6.0.0` (`abb88af37388ad9daede3a0f01e48b507eeb1a29`) without initializing nested submodules, amended into single commit `496df9d0569c612b6815b8fae60ef658c3d4aee7` (tree `b54e3b48b31669077530385b3923320a8cceb546`), and ran complete exact-input qualification in `run-with-temp`: Step 2 perimeter/guard/commitlint passed, audited Release package-mode build (`HexalithSourceMappingMode=package` + Builds `v6.17.3`) passed with 0 warnings/errors, all 16 retained unit test projects passed (6,587 total cases, 6,586 passed, 1 pre-existing skipped in `Projections.Tests`, 0 failed, including `Contracts.Tests` 273/273), and all `.github/actions/after-unit-tests` checks passed (including 66 Python contract tests, `test_restored_assets`, and 84 Playwright Chromium UI/a11y tests).
- 2026-12-12: Re-verified `origin/main` = `fca671a3` and `.github/hexalith-ci.json` HTTP 404 immediately before pushing via `gh-module-agent`, verified post-push `git ls-remote origin refs/heads/main` = `496df9d0569c612b6815b8fae60ef658c3d4aee7`, fast-forwarded local `main`, recorded `_bmad-output/specs/spec-cicd/evidence/21/preparation-push-2026-12-12.md` (summary digest `caa4f94764c418d532fb1ba00660cef0a338615318108beaf64874e93a17918c`), updated `story-migrate-parties-plan.md`, updated `references/Hexalith.Parties` gitlink in `Hexalith.CiCd`, committed locally on `Hexalith.CiCd` `main` (`641ff00aea2fdc38312948f9c28b3b67339fc7ca`, never pushed), and passed `tools/check_evidence.py` (`871de6e85c35aa9a58155a8688154f78baf39e9b..641ff00aea2fdc38312948f9c28b3b67339fc7ca`).
- 2026-12-12 (review fixes): Published additive Parties follow-up `42dd003b7026e59734dacb99a550bd889341a044` (tree `9a690445398a1403c598d5343beb4c0c488991dc`) adding `.gitlink-signoff.tsv` `validated-advance` for `references/Hexalith.McpCli|abb88af3`, forwarding `HexalithCatalogMcpCliVersion` in `scripts/prepare-aspire-runtime-hosts.sh`, and updating `docs/architecture.md:80` (`5.8.0` -> `6.0.0`). Qualified with per-check SHA-256 digests (`perimeter_invariance`, Builds `v6.17.3` locked `npm ci`/`npm audit signatures`/`audit_lint`/`guard_actions`, dual commitlint, `scripts/gitlink-rc-gate.sh` `--diff` and `--push-range`, audited Release package-mode restore/build, `AspireRuntimePreparationTests` 153/153, `DocumentationFitnessTests` 10/10), pushed via `gh-module-agent`, verified remote readback, updated receipt and Story 21 publication note (`6,586 passed, 1 pre-existing skipped, 0 failed`), and committed locally on `Hexalith.CiCd` `main`.

## Plan Change Log

## Review Triage Log

### Pass 1 (`quick`) — high: 1, medium: 2, low: 2, false: 0, maybe-false: 0

| # | Location | Verdict | Route | Evidence |
|---|----------|---------|-------|----------|
| 1 | `references/Hexalith.Parties/.gitlink-signoff.tsv` | `high` | `patch` | Verified against `.gitlink-signoff.tsv` (last `Hexalith.McpCli` row is `ba23f791`) and live Actions run `48997311080` (`Release Candidate Gate` failed at `Root gitlink RC gate`). `.gitlink-signoff.tsv` is outside the owned perimeter and must carry a `validated-advance` row for `abb88af37388ad9daede3a0f01e48b507eeb1a29`. |
| 2 | `references/Hexalith.Parties/scripts/prepare-aspire-runtime-hosts.sh:159-171` | `medium` | `patch` | Verified lines 159–171 query/forward `HexalithCatalogEventStoreVersion` and `HexalithMcpCliVersion` when building `Hexalith.Tenants.csproj`, but omit `HexalithCatalogMcpCliVersion`, causing `Tenants`' `ValidateCanonicalBoundaryPackageCohort` to fail for `6.0.0`. |
| 3 | `_bmad-output/specs/spec-cicd/evidence/21/preparation-push-2026-12-12.md:25,77-102` | `medium` | `patch` | Verified against `docs/pre-adoption-publication.md:56-60,66-69`: receipt omits runner identity, exact invocation commands, and per-check output SHA-256 digests for owned-perimeter proof, Builds `v6.17.3` guard/audit + locked npm setup, dual commitlint, and fresh-base/remote-readback checks. |
| 4 | `_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-migrate-parties-plan.md:160-163` | `low` | `patch` | Verified line 161 writes `(6,587 cases, 0 failed)` without naming the 1 pre-existing skipped test in `Projections.Tests`, omitting skip visibility required by `docs/pre-adoption-publication.md:80`. |
| 5 | `references/Hexalith.Parties/docs/architecture.md:80` | `low` | `patch` | Verified line 80 still states `select EventStore 5.8.0 by default` beside edited line 74, contradicting `Directory.Packages.props` and `RetainedCatalogViewTests.cs` (`6.0.0`). |

## Verification

**Commands:**
- `git -C references/Hexalith.Parties diff --cached --check` -- expected: exit 0, no whitespace/conflict issues
- `run-with-temp <disposable qualification runner>` -- expected: owned-perimeter invariance pass, Builds `v6.17.3` `audit_lint` + `guard_actions` + dual commitlint pass, Release package-mode build + all approved retained suites pass with recorded SHA-256 digests
- `GH_CONFIG_DIR="$HOME/.config/gh-module-agent" git -C references/Hexalith.Parties ls-remote origin refs/heads/main` -- expected: exact qualified commit SHA
- `GITHUB_EVENT_NAME=pull_request GITHUB_SHA=$(git rev-parse HEAD) EVIDENCE_PR_BASE=871de6e85c35aa9a58155a8688154f78baf39e9b python3 -I tools/check_evidence.py` -- expected: exit 0 on the local `Hexalith.CiCd` receipt commit
