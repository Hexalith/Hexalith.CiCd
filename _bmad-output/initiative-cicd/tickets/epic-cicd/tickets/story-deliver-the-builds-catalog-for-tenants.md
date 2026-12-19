---
id: 318
type: story
title: "Deliver the Builds catalog for Tenants"
parent: epic-cicd
covers: [R4, R6, R12]
context: [_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-resolve-parties-release-codeql-alerts-plan.md, docs/nightly.md, builds-version]
after: [317]
refined: false
hitl: false
risk: high
---

# Deliver the Builds catalog for Tenants

## Description

Builds selects the verified Tenants version and releases the catalog for Platform. CiCd delivers that Builds release to Parties.

## Requirements

- **R12** WHEN updating the catalog, the Builds owner shall select the verified Tenants release containing the stream proof correction.
- **R6** WHEN selecting the new Builds pin, CiCd shall require an acceptable immutable Builds release containing that catalog.
- **R4** WHEN delivering to Parties, CiCd shall apply the rendered policy through normal delivery.
- **R6** IF the live pin differs from the accepted render, THEN the owner shall withhold the handoff.

## Verification

| Input | Evidence required |
| --- | --- |
| [Tenants release](story-release-tenants-with-the-corrected-stream-proof.md) | Compare the effective catalog selection with the released package and image version. The baseline Builds 6.22.0 selects Tenants 8.1.3. Verify green Builds CI and its own Nightly release with the updated catalog. |
| Released Builds tag | Check immutable bot release, tag ancestry, catalog blob and actual Tenants selection. Verify pin suites, render parity and accepted delivery. Match Parties callers, config and Builds gitlink to the exact tag. Give Platform the version, commit and catalog identity. |
| Skipped delivery or old catalog | Retain the last accepted render. Report the failed check and withhold the new selection until proven. Track any Parties product failure separately from delivery. |

## References

- Parent — [Delivery and versioning](../epic-cicd.md#requirements)
- Runbook — [Builds bumps](../../../../../docs/nightly.md#builds-bumps-and-rollback)
- Baseline — [Tenants selection](story-resolve-parties-release-codeql-alerts-plan.md#tenants-publication-and-release-eligibility)

## Notes

- High risk because the catalog reaches multiple modules. Check the delivered diff for unintended changes to other package selections.
