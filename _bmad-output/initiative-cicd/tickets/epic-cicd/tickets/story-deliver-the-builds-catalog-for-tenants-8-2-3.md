---
id: 321
type: story
title: "Deliver the Builds catalog for Tenants 8.2.3"
parent: epic-cicd
covers: [R4, R6, R12, R13, R15]
context: [_bmad-output/specs/spec-cicd/evidence/23/tenants-v8-2-3-release-evidence.md, _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-deliver-the-builds-catalog-for-tenants-plan.md, docs/nightly.md, builds-version]
after: []
refined: true
hitl: false
risk: high
---

# Deliver the Builds catalog for Tenants 8.2.3

## Description

Builds releases the verified Tenants 8.2.3 catalog. CiCd delivers that release to Parties and gives Platform the exact catalog and CLI identities.

## Requirements

- **R12** WHEN selecting Tenants 8.2.3, the Builds owner shall authenticate all five packages against the release source.
- **R12** WHEN accepting Tenants 8.2.3, the Builds owner shall verify both distinct image indexes against the original artifact.
- **R6** WHEN evaluating the updated package catalog, Builds shall resolve every Tenants family member to 8.2.3.
- **R6** IF the change alters another family selection, THEN the Builds owner shall reject the update.
- **R15** WHEN qualifying the catalog, Builds CI shall verify the revision-bound audit on the release candidate.
- **R13** WHEN releasing the green main revision, Nightly shall identify the exact Builds release run.
- **R6** WHEN bumping the shared pin, CiCd shall select an acceptable immutable Builds tag containing the verified catalog.
- **R4** WHEN advancing Parties, CiCd shall deliver the generated policy through normal delivery.
- **R6** IF any release, delivery or live identity differs, THEN the CiCd owner shall withhold the handoff.
- **R6** WHEN delivery matches, the CiCd owner shall give Platform the verified Builds release, catalog, CLI and Parties delivery identities.

## Invariants & Boundaries

- Preserve unrelated package versions, prior release declarations, historical audit evidence and the last accepted render on refusal.
- Scope ends at verified delivery. Platform pin authorization, owner intake, native fixes and migration acceptance remain with their existing owners. No Tenants release, 8.2.0 recovery or module-side policy edits.

## Verification

| Case | Input | Expected result and check |
| --- | --- | --- |
| R12 · Release | [Tenants 8.2.3 evidence](../../../../specs/spec-cicd/evidence/23/tenants-v8-2-3-release-evidence.md) | Recheck tag, marker, CI, release attempt, outcome, original artifact and publication asset. Match the five listed and signed NuGet archives, registry SHA-512 and payload hashes. Compare both registry indexes and children to the artifact. Reject a missing API, duplicate root, mixed SHA or stale package. |
| R6 · Selection | Fresh Builds main and existing family automation | Reuse an exact audited update if already present. Otherwise follow the [single-family steps](https://github.com/Hexalith/Hexalith.Builds/blob/77f4b55bf596b7bd2a06cc70bcebb0a0d95b05ba/.github/workflows/update-package-families.yml) only for `hexalith-tenants` 8.2.3. The workflow dispatch discovers multiple families. Commit the shared default with the new `tenants/8.2.3` declaration bound to the verified commit and manifest hash. Regenerate the family audit from that commit with the prior audit as input. Preserve that ancestor through a merge commit with a conventional subject. |
| R6, R15 · Candidate | Catalog, declaration and audit commits | Run the [coordinated family tests and catalog, consumer and audit validators](https://github.com/Hexalith/Hexalith.Builds/blob/77f4b55bf596b7bd2a06cc70bcebb0a0d95b05ba/.github/workflows/builds-ci.yml#L127-L154). Compare effective package-mode MSBuild selections with fresh main and the audit. Only Aspire, Client, Contracts, Server and Testing move to 8.2.3 among 338 baseline entries. Evaluate the [Parties wrapper](https://github.com/Hexalith/Hexalith.Parties/blob/7b1abf7deac86200a22cb27f1f88dce0728991be/Directory.Packages.props) with `HexalithSourceMappingMode=package` and preserve standalone defaults. Require green audited revision and exact main CI including the sample guard. |
| R13, R15 · Release | Green Builds main, scheduled or separately authorized central Nightly on main with `qualify-bump=false` | Check existing dispatches and idle queues before any manual run. Correlate the Builds dispatch, attempt, CodeQL, release outcome, original artifact and publication asset. Require a stable, non-draft, immutable release by `github-actions[bot]` in the current major, outside `builds-skip`. Match local and remote peeled tag, marker, main ancestry, catalog, declaration, audit and both signed CLI packages. Verify CLI version and source. An older release or an unverified no-op leaves this open. |
| R4, R6 · Pin | Eligible release and current CiCd main | Use the [normal bump](../../../../../docs/nightly.md#builds-bumps-and-rollback). Render from the fetched tag, keep the pin and generated output together and verify the committed candidate. Require [render parity and all five pin suites](story-deliver-the-builds-catalog-for-tenants-plan.md#verification), validation and the hosted delivery verdict. Reject unrelated changes. Record the actual release and selected tag without predicting a version. |
| R4, R6 · Delivery | Authenticated `hexalith-delivery` report for the correct attempt | Match accepted CiCd SHA, `delivered/Hexalith.Parties`, actual pushed or unchanged Parties SHA and live main. Compare all caller, config and Dependabot blobs and modes and the 160000 Builds gitlink against the render and peeled tag. A skip, stale repair or mismatch cannot advance the selection. Recheck after any race. |
| R6 · Handoff | Accepted delivery | Record release tag, commit, tree, catalog/declaration/audit blobs, CLI versions and hashes, run attempts, report digest, accepted and live revisions. Give [Platform qualification](../epic-cicd.md#resuming-platform-source-qualification) that exact input. Report [Parties CI](story-restore-parties-native-ci-with-the-qualified-platform-source.md) and overall Nightly propagation separately, retaining failures. |

Verify: From the accepted Parties revision, follow the Builds gitlink back to its immutable tag. Resolve all five Tenants packages from that catalog and match them to the same 8.2.3 source as both image indexes.

## References

- Parent — [Managed delivery, versioning and release](../epic-cicd.md#requirements)
- Evidence — [Catalog and delivery baseline](../../../../specs/spec-cicd/evidence/23/tenants-v8-2-3-release-evidence.md#builds-and-parties-baseline)
- Precedent — [Earlier catalog qualification](story-deliver-the-builds-catalog-for-tenants-plan.md#december-20-catalog-qualification)
- Runbook — [Nightly dispatch](../../../../../docs/nightly.md#testing-on-demand) and [propagation](../../../../../docs/nightly.md#propagation-and-schedule-keepalive)

## Notes

- High risk because one pin reaches every adopted module. Compare the candidate separately with the last delivered tag to identify inherited differences such as EventStore 7.5.1 before rollout.
- Check for `automation/hexalith-tenants-8.2.3` and any existing PR, merge, release or delivery before writing. A newer selection requires reassessment. Never downgrade or start a duplicate release.
- The [December 20 automatic bump](https://github.com/Hexalith/Hexalith.CiCd/commit/b8fb1dde6d099404b6459e06ed725798d60f7b63) consumed that UTC night. Wait for the next eligible bump or obtain separate authorization for a fully verified manual pin. Prior dispatch and push approvals do not transfer.
