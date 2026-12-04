---
type: "story"
title: "Upgrade package versions across Hexalith"
after: []
hitl: false
risk: "low"
---

# Upgrade package versions across Hexalith

## Description

Refresh direct .NET dependencies for all Hexalith projects in the CiCd workspace, including Aspire, Dapr, Hexalith packages, and other dependencies. Update the shared Builds catalog first. Then align consumer-owned pins and verify each module against the resulting catalog.

## Requirements

Verify the recorded acceptance criteria and retain the outcome in the plan.

- [x] `../builds/Props/Directory.Packages.props` and audit/declaration files — compare the candidate packages with NuGet listings, apply supported changes and regenerate the revision-bound audit using existing Builds tools.
- [ ] Module package props, projects, and tool manifests — reconcile owner pins against the candidate catalog in clean checkouts. Preserve intentional fixture and compatibility pins unless their owning checks pass with the replacement.
- [x] `builds-version` / `rendered/` — use CiCd promotion rules only when an eligible published release exists. Otherwise document the exact unpublished candidate and leave delivery configuration unchanged.
- [x] Record one result per repository with baseline, changed pins, exact verification commands and outcome, and any remaining blockers.

**Acceptance Criteria**

- Given fresh baselines, when comparing every direct managed dependency with its package feed, then each outdated pin is upgraded or has a specific recorded exception.
- Given the candidate catalog and module pins, when running the Builds audit and module package-mode builds and affected tests, then checks pass or the exact module blocker is recorded without claiming it was upgraded successfully.
- Given pre-existing edits or an unpublished catalog candidate, when checking workspace and delivery state, then user changes and released policy remain intact.

## References

- plan — [story-upgrade-hexalith-package-versions-plan.md](story-upgrade-hexalith-package-versions-plan.md)
