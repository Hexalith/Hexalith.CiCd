# Story 21 preparation publication — 2026-12-05

Published the Story 21 Parties product preparation (Platform declaration and
observation contract hook routing, Alpine container RID declarations, tracked
browser configuration/ownership fixtures, restored UI asset unittest, and
retirement of obsolete `story-7-8-release-readiness.spec.ts`) onto fresh
`Hexalith.Parties` `origin/main` under the approved Story 21 pre-adoption
substitute ([spec-21-migrate-parties.md](../../../../implementation-artifacts/spec-21-migrate-parties.md)).
This is a product preparation push only; Parties remains unadopted, and
registration, App delivery, native seal qualification, hosted CI, and nightly
acceptance remain open.

## Exact identities

| Input / Output | Identity |
| --- | --- |
| Fresh Parties base (`origin/main`) | `918847394ba094cbcf02a33f60e40886b3419f2e` (unadopted: `.github/hexalith-ci.json` absent) |
| Published Parties commit (`origin/main`) | `c997cbb90ade2a3da65e5e5f0a804fd3df7c18ea` |
| Published Parties tree | `c215dfb9965edc054ecaf8e36f799528b3ec67d7` |
| Commit subject | `build(cicd): prepare Parties declaration, container RID and browser hooks` |
| Push profile | `gh-module-agent` (`https://github.com/Hexalith/Hexalith.Parties.git`, verified via `git ls-remote origin refs/heads/main`) |
| Immutable Builds release | `v6.14.0`, commit `aca07ff3007d4ec06b76112c871b5b9fb3085dc5` (`draft: false`, `prerelease: false`, `immutable: true`, author `github-actions[bot]`) |
| Builds guard `package-lock.json` | Blob `26dd11b8b9627210faba13b9d14fb1a35ca0674a`, SHA-256 `6d5eb3e51a8cf1c7bdc0349444d8d09b4bc9f5a37d91447795008c09861fdb46` |
| Key product blobs | `.github/actions/after-unit-tests/action.yml` `1bae901ab1c2ad11e8fbe2df7ba3ced1a4bc0457`; `Directory.Build.targets` `7de2faad3d30f5e53223abc944e7bbecda98ae27`; `scripts/platform_declaration.py` `30a62f16e858a864530f11cc2bde3c9ec77aea3b`; `tests/Hexalith.Parties.Ci.Tests/ContainerProductTests.cs` `5e9654378f1fc5b417d4fdb30ed7eb961ef44acc`; `tests/Hexalith.Parties.UI.Tests/test_restored_assets.py` `de6d6e19f645769c074819c6d63d5109eb375650`; `tests/e2e/ownership.config.mjs` `b139a896a47c134fe0e6768067ba75c48d547d2a`; `tests/e2e/playwright.config.ts` `81df483f4ddba8564989c4a418b138f24c736bfa` |

## Verified direct dependency gitlinks (unchanged from base)

- `references/Hexalith.Builds`: `fa2ee2f2b4cb4eefa64f240882b6bdec83689c7c`
- `references/Hexalith.EventStore`: `591819cf312415f84c20e8bde169fffafb67054c`
- `references/Hexalith.Tenants`: `7023a1b767d0fe743c96066e1dcfca9e74d64fbc`
- `references/Hexalith.Memories`: `b10157b89071f1f9fe2a95702a83574f71ef89c1`
- `references/Hexalith.Platform`: `96254731bb8f13cd984e4347f37822157ae4aa4c`
- `references/Hexalith.FrontComposer`: `14218b10ca8d21c0d1d4a7d0b3e26e925bf3bb26`
- `references/Hexalith.Commons`: `d44453c1a1a3ac2723da78ff6db866443246f946`
- `references/Hexalith.McpCli`: `46407cf252922dbcda080808ca3957c5c87152dd`

## Exact-input qualification outcomes

All checks ran inside disposable standalone `run-with-temp` clones on the exact
candidate tree `c215dfb9965edc054ecaf8e36f799528b3ec67d7` with no nested
submodules initialized and private NuGet caches under `$TMPDIR`.

| Required check | Outcome |
| --- | --- |
| Owned-portion invariance (`91884739..c997cbb9`) | Pass: all 27 owned entries byte/mode/gitlink identical; exactly 23 product preparation files changed; `git diff --cached --check` clean. |
| Released Builds `v6.14.0` `audit_lint` & `guard_actions` | Pass: exported committed `aca07ff3` archive, locked npm install + signatures verified, `audit_lint.lint` and `guard_actions.lint` passed. |
| Pinned commitlint (`origin/main..HEAD`) | Pass: re-validated exact pushed commit `c997cbb90ade2a3da65e5e5f0a804fd3df7c18ea` against both Builds `v6.14.0` `commitlint` and Parties `commitlint.config.mjs`. |
| Platform declaration & Python observation suites | Pass: `dotnet tool run hexalith-module -- validate` (Parties + EventStore + Tenants + Memories manifests), `render-platform-declaration.py --check`, and `unittest` (`test_platform_declaration`, `test_runtime_observation_contract`, `test_public_runtime_observation_contract`, `test_public_reader_roles`). |
| Restored UI asset lookup | Pass: `test_restored_assets` unittest and legacy `verify-restored-assets.py` both passed. |
| Browser config & TypeScript check | Pass: exact SHA-256 verified Node `v26.13.1` / npm `11.20.0`, `npm ci --ignore-scripts`, `npm audit signatures`, `npm run test:config`, `npm run typecheck`, and `playwright --config=playwright.source.config.ts --list`. |
| Audited Release package-mode build & tests (`-p:UseHexalithProjectReferences=false`, `NuGetAudit=true`, `NuGetAuditMode=all`, `NuGetAuditLevel=low`, `TreatWarningsAsErrors=true`) | Pass: `Hexalith.Parties.Ci.Tests` (`ContainerProductTests`), `Hexalith.Parties.Contracts.Tests`, and `Hexalith.Parties.Catalog.Tests` all built with 0 warnings/errors and passed. |
| Fresh base / adoption re-check & remote push verification | Pass: `origin/main` verified unchanged at `91884739` and unadopted immediately before push; post-push `git ls-remote origin refs/heads/main` confirmed `c997cbb90ade2a3da65e5e5f0a804fd3df7c18ea`. |
