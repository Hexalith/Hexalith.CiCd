---
title: 'Restore Conversations compatibility on EventStore 6'
type: bugfix
ticket: ''
created: '2026-12-05'
status: draft
baseline_revision: '55e14f48d9739638be2f5eeca94b97dc49b1ed76'
route: full
route_source: auto
risk: medium
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Conversations Stage 2 fails before restoring the MinimalModule compatibility fixture because it expects EventStore `5.8.0`, but delivered Builds `v6.15.1` selects `6.0.0`.

**Approach:** Qualify the external package overlay and its four successor lockfiles against the delivered catalog. Keep the 17 measured fixture files, the catalog mismatch diagnostics, and CiCd-owned files unchanged.

**Success signal:** Conversations restores the qualified external graph in audited locked mode, builds it in Release, passes all seven compatibility assertions and the overlay and frozen-fixture checks, then earns green CI on the repaired revision before release is attempted.

</frozen-after-approval>

## Code Map

- `references/Hexalith.Conversations/tests/compatibility/MinimalModule/RegisteredCommand.targets` and its four external locks are fixed on Conversations `main` by `e5e304b9e50b771980c59ad05cde07e21609e34a`. Do not reapply the smaller local fix.
- `references/Hexalith.Platform/apphost.cs` owns the source file-based AppHost directives. Platform `main` at `c07b962dca92c3faa8413bbf484235d0e990b8ec` updated the SDK directive but still names Aspire Docker, Kubernetes and Redis `17.0.0` and Keycloak `17.0.0-preview.1.26567.5`.
- `references/Hexalith.Conversations/tests/packaged-client-journey/platform-apphost.cs.template` mirrors the pinned Platform directives. `test_run.py` checks the match and runs an audited Release build with the exact pair of Platform and Builds gitlinks. Do not weaken either assertion or use an untagged Platform pin.

## Implementation Notes

The focused edit is an explicit package-selection refresh and lock regeneration, not a workflow change. Use `references/Hexalith.Conversations/tests/compatibility/MinimalModule/README.md` for the established audited two-restore process. `RegisteredCommand.targets` must keep its direct and effective catalog checks. Update the independent expectation in `tests/tooling/test_minimal_module_compatibility_overlay.py`. Regenerate only `tests/compatibility/MinimalModule/locks/package/*.json`, never the fixture's original locks. Document what the qualification demonstrates. Base source `55e14f48d9739638be2f5eeca94b97dc49b1ed76` records Builds `2e144992d41844c50959b2de8ed8eb58ce390c00` and Platform `aef3f2c9888a7fdce3bc801a4362418abb7cb64c`.

Both nuget.org-only restores passed with auditing enabled and independent empty caches. The second restore preserved all four regenerated successor locks. The isolated Release build completed with zero warnings and errors, all seven native assertions passed, and both tooling suites passed (seven plus two tests). All 17 measured fixture files and CiCd-owned inputs stayed unchanged. The local qualification log SHA-256 is `23da661eaa2f6dd2b76710c7a0046a61e86f09763df6197578b7a3082812aa32`.

Local commit `2ec4fd4c690852d2e3362b91284c9dda26cfb2b1` (tree `386c89e16fad8086e3639ff35c19c559ddd302f3`) is retained unpushed. Conversations `main` independently received the fixture refresh plus Aspire alignment at `e5e304b9e50b771980c59ad05cde07e21609e34a` (tree `2488cba4635710a9c9bf0b7460fd71e9685c7460`), superseding the local commit. The standard local Builds check passed on that exact `main` revision with 3,605 unit tests (log SHA-256 `5f66b8cc566f4b15c851eda23346d8ca63719e6f43680a89487ab6d94594e33c`).

The [exact hosted Conversations job](https://github.com/Hexalith/Hexalith.Conversations/actions/runs/47560439916/job/145800223856) passed the original restore/build stage and failed later in the packaged-client journey test. The pinned Platform v2.18.1 header selects older Aspire hosting packages than Builds v6.15.1 imports, causing `NU1605` for Kubernetes, Redis and Keycloak. The latest published Platform v2.18.4 still uses the older directives. Platform candidate `c07b962dca92c3faa8413bbf484235d0e990b8ec` is untagged and failed the same audited build after its unmodified directives were synchronized (log SHA-256 `cf571143402d5e7b38e04abba5e3acda1dd2bf5361b1f9eb2812ceb1cb9000f4`). A disposable trial against that candidate with the four Aspire package directives aligned to `17.0.1` / `17.0.1-preview.1.26602.2` passed the audited Release build and verified the expected assets, including Pkcs (log SHA-256 `5ea706293e727c75e99b23d8485aae1139d9ef96b53e207fa5093d82250700ff`). This was diagnostic only, not a released Platform tuple or a passing hosted Conversations run.

## Plan Change Log

## Review Triage Log

- Quick review found no defects in the local seven-file fixture refresh. The noted exact-SHA hosted gap remains open on the superseding Conversations source because its later AppHost journey depends on the Platform repair described above.

## Open Questions

- Who will own the Platform release prerequisite? The Platform maintainer can align the file AppHost package directives and publish through the normal qualification flow, then Conversations can use the tagged source and synchronize the template. Alternatively, expand the work explicitly to prepare the Platform change for that maintainer. No untagged pin or release bypass is in scope.

## Verification

- Run the module runbook's NuGet.org-only force-evaluate and separate empty-cache locked restore, then build the isolated solution in Release and run `python3 tests/compatibility/MinimalModule/run_compatibility.py`.
- Run `test_minimal_module_compatibility_overlay.py` and `test_minimal_module_frozen_fixture.py` through `unittest` against the exact delivered Builds checkout. Require seven native assertions and unchanged fixture bytes.
- Run `python3 references/Hexalith.Builds/check.py` from a standalone Conversations checkout before any push, using the restricted module credential. Check hosted CI on that exact pushed SHA before resuming the central release flow.
