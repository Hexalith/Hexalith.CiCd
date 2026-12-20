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
- Story 1.317 handoff (2026-12-20, Decision 2A): select verified immutable Hexalith.Tenants v8.2.1 (id 489440340, peeled commit 64ce0b4e19e4f89099aad36d5600b0d7fe25bdc9, descendant of stream-proof fix 87146c86d9dd2703d0bbda51d4d65639f0498558, Builds v6.22.2 / EventStore 7.4.0); 5 NuGet packages verified against live NuGet.org and asset 907696511 (sha256:37a1c3abe293917a860b5f2e480d55b6c212c9bad98ee5d7487aed3044e6a810), tenants:8.2.1 OCI index sha256:5e97648241406d7ff53568672a057a06499fc251a05c2da2a44c29bb5678520f (linux/amd64 sha256:fb884f7bdef941b80c420e60456c54aaef954b60fec76d6c5fa7388755fd5341), central Nightly 50537355861 / Tenants 50537577194 passed (evidence: _bmad-output/specs/spec-cicd/evidence/23/tenants-v8-2-0-release-evidence.md).
