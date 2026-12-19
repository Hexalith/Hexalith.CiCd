---
title: 'Qualify Tenants main CI for release'
type: bugfix
ticket: 315
created: '2026-12-19'
status: in-progress
baseline_revision: '1422c95fff3cac3f957390f4034b37af1db4a8f3'
route: oneshot
route_source: auto
risk: high
review: ''
review_source: ''
lenses_ran: []
review_loop_iteration: 0
context:
  - _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-resolve-parties-release-codeql-alerts-plan.md
  - setup/Hexalith.Tenants.yml
  - _bmad-output/initiative-cicd/tickets/epic-cicd/adoption-execution.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** R10, R16

The [Tenants release candidate](story-qualify-tenants-main-ci-for-release.md) needs complete push CI on current main and a substantiated resolution of the [duplicate grant P1](https://github.com/Hexalith/Hexalith.Tenants/blob/b7d8085fb6765fcd2a317f031f53154b4d536324/_bmad-output/backlog/bug-duplicate-administrator-grant-intermittently-returns-500.md). A misleading administrator outcome could cause operators to act on an incorrect grant status.

Verify the candidate and investigate the intermittent 500 with the owner's isolated Gateway checks. Require a failing then passing regression or independent evidence explaining why Tenants needs no change. Require a redacted 409 ProblemDetails, denial before dispatch and the 422/404 removal controls. Withhold qualification on any missing or failing result. Preserve all gates, concurrent work and dependency pins. Security remediation and release belong to stories 1.316 and 1.317.

</frozen-after-approval>

## Implementation Notes

The existing Tenants suite and request probe cover the required operations. Reuse those checks and record a decision here. A correction depends on reproducing the failure.

### Candidate

Tenants [main](https://github.com/Hexalith/Hexalith.Tenants/commit/b7d8085fb6765fcd2a317f031f53154b4d536324) was `b7d8085fb6765fcd2a317f031f53154b4d536324`, tree `5a41466d5f74864aa3aacdba03ff8a705ae4ad5c`. The CI config blob `5c343c57cda453470e36dae86efed68b09dfde5e` matched the CiCd render. The Builds gitlink matched the reusable workflow at v6.22.0 (`b3f1e2a9c67a0c974a022697707aab8cfb7a3247`). The EventStore gitlink was `946688d8e2aa177e9117d54c9eef52fb5dbe836a`.

[Attempt 1](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50425032248/job/155584379859) stopped at Stage 1 guard owned CI/CD content during Git `cat-file`. Verified job log SHA-256 `ac9a6025fdca138bf6eeb6d70c34272f4784c5783cd49f1eec8dcc213b595e50`. The lookup succeeded on [attempt 2](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50425032248/attempts/2). The first failure remains unexplained.

### Duplicate administrator grant

Rechecked the [failed push](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50399478167/job/155497907645) at `d33ea9a8dff7dbddda96925bb54eb88219d786ac`, tree `aadb4a59afb331da309a366f865973e852cb2ef0`. The [ordinary artifact](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50399478167/artifacts/17273918617) matched SHA-256 `374f82cea7abfb244c30cd148575c6932fa2b0953136af2a84e622a981ab2de1`. Its sole failure among 790 tests was the duplicate grant. The test trace stops at the assertion. The job logged a redacted null reference after MVC selected Submit and before any visible command pipeline entry. Both that job and the [passing PR](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50391711515/job/155471129652) recorded 118 caught rate-limit configuration failures. Both log hashes match the [earlier investigation](story-resolve-parties-release-codeql-alerts-plan.md#green-tenants-pr-and-integration).

The [owner's investigation](https://github.com/Hexalith/Hexalith.Tenants/blob/b7d8085fb6765fcd2a317f031f53154b4d536324/_bmad-output/backlog/bug-duplicate-administrator-grant-intermittently-returns-500-plan.md) continued locally at `2e2f0b1eccb00f12682870f1a9a91b2be937abcc`, tree `42bd5edf5e0b83f8fb2b34e26f984457e70f5f2d`. Its test-only request probe (blob `e147f27a1eea6f485f21a7f84a145bd7cb5d667e`) observes the throwing operation and leaves exception handling to the published Gateway. The owner's injected fault verifies the probe. It does not identify the original operation.

## Plan Change Log

## Review Triage Log

## Verification

- Compare GitHub main and its tree before and after the push run. Bind job logs and artifact digests to the attempt. Check SDK producer, guard, build, unit, catalog, package, integration, Dapr and Chromium results, zero skipped tests, line coverage above 80%, all four branch targets at 100% and five passing route receipts.
- Use isolated Release package copies for the focused duplicate test, CommandApiRuntimeIntegrationTests and ordinary integration. Compare any request failure with the owner's diagnostics and retain only safe operation names.
