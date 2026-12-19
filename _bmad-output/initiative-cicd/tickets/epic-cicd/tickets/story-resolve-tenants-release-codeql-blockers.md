---
id: 316
type: story
title: "Resolve Tenants release CodeQL blockers"
parent: epic-cicd
covers: [R14]
context: [_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-resolve-parties-release-codeql-alerts-plan.md, setup/Hexalith.Tenants.yml, docs/nightly.md]
after: []
refined: false
hitl: true
risk: high
---

# Resolve Tenants release CodeQL blockers

## Description

Tenants owners account for every blocking alert before the immutable release. The maintainer verifies alert evidence and decides any proposed false positive.

## Requirements

- **R14** WHEN reconciling the three reports, the Tenants owner shall identify each distinct blocking alert against its analyzed source.
- **R14** WHEN a finding is confirmed, the responsible owner shall correct its cause.
- **R14** IF an owner proposes a false positive, THEN the maintainer shall review the individual evidence before any dismissal.
- **R14** IF any blocking finding lacks a supported disposition, THEN the release owner shall hold the candidate.

## Verification

[Release attempt 1](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50457871585/attempts/1) analyzed `b7d8085fb6765fcd2a317f031f53154b4d536324`. All three processed checks reported the same 17 open high or critical alert IDs, #4 through #20. These lists establish neither the affected language of each finding nor its cause.

| Failed check | Job log SHA-256 |
| --- | --- |
| [Python](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50457871585/job/155690621104) | `9ad9d8f3be629bd59ee404b323fcffd94226a85c9444ace6b23b5d567cfd647b` |
| [JavaScript and TypeScript](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50457871585/job/155690621111) | `8be34c549b4d91d4ee063c2c2a316b337e137f0ee7f1252b63fc219517c5e6c1` |
| [C#](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50457871585/job/155690621135) | `f94b9b8a0c68a55adb3340bfea0c4451b993ea3b93a60c9a92c284c9bb7a5887` |

For each ID and any new blocker, verify an authenticated alert link, rule, location, source revision and owner. Match a correction to its commit and targeted result, or a substantiated false positive to the query evidence, check and dated maintainer decision. Unreadable findings remain open. Hand the combined candidate to [Tenants release](story-release-tenants-with-the-corrected-stream-proof.md) for fresh hosted CI and final processed checks in the normal release.

## References

- Parent — [Nightly security analysis](../epic-cicd.md#requirements)
- Policy — [Tenants languages](../../../../../setup/Hexalith.Tenants.yml) and [Nightly](../../../../../docs/nightly.md)

## Notes

- High risk because a missing analysis can conceal a blocker. Compare all three categories, query scope and thresholds to the original run. Keep CodeQL confined to release.
