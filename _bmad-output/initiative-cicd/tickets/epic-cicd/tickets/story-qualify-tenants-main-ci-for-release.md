---
id: 315
type: story
title: "Qualify Tenants main CI for release"
parent: epic-cicd
covers: [R10, R16]
context: [_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-resolve-parties-release-codeql-alerts-plan.md, setup/Hexalith.Tenants.yml, _bmad-output/initiative-cicd/tickets/epic-cicd/adoption-execution.md]
after: []
refined: false
hitl: false
risk: high
---

# Qualify Tenants main CI for release

## Description

Tenants maintainers establish a green release candidate and resolve the duplicate administrator grant blocker for the immutable release.

## Requirements

- **R16** WHEN selecting a candidate, the Tenants owner shall verify hosted push CI on the exact current main commit.
- **R10** WHEN the Gateway rejects a duplicate administrator grant, it shall return the documented redacted 409 response.
- **R10** IF the caller lacks authority, THEN the Gateway shall deny the request before routing.
- **R10** WHEN reviewing the intermittent 500, the Tenants owner shall substantiate the cause under the existing P1 ticket.
- **R16** IF any required result is missing or red, THEN the release owner shall withhold qualification.

## Verification

| Input | Evidence required |
| --- | --- |
| [Tenants main CI, attempt 2](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50425032248/attempts/2) at `b7d8085fb6765fcd2a317f031f53154b4d536324` or its successor | Record commit, tree, run, attempt and outcome. Attempt 1 stopped at Git object lookup before testing the Chromium shutdown fix. A local guard pass and green CI at `bf31a7ef` cannot qualify this head. Route recurring guard or runner faults to their owner with the failing step. |
| Hosted candidate | Check the bound SDK producer, guard, build, unit, catalog and package checks, ordinary integration, Dapr controls and Chromium cleanup. Require zero skips, line coverage above 80%, 100% on named branch targets and passing receipts for rest, persisted, anonymous-ui, authenticated-ui and catalog-owner. |
| [Tenants duplicate grant P1](https://github.com/Hexalith/Hexalith.Tenants/blob/b7d8085fb6765fcd2a317f031f53154b4d536324/_bmad-output/backlog/bug-duplicate-administrator-grant-intermittently-returns-500.md) | Reuse the owner's investigation. Require a failing then passing regression or an independently evidenced cause showing no Tenants change is needed. Verify 409 ProblemDetails without identities or success text, plus zero unauthorized dispatches. A passing rerun alone leaves this open. |

## References

- Parent — [Migration and product gates](../epic-cicd.md#requirements)
- CI — [Tenants setup](../../../../../setup/Hexalith.Tenants.yml) and [coverage contract](../adoption-execution.md)
- History — [December 19 readback](story-resolve-parties-release-codeql-alerts-plan.md#december-19-hosted-and-local-readback)

## Notes

- High risk because a false administrator success can mislead operators. Also verify the last-administrator and absent-administrator removal controls return 422 and 404 respectively.
