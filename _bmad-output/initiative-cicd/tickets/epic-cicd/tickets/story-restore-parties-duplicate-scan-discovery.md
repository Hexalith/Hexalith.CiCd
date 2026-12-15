---
id: 314
type: story
title: Restore Parties duplicate-scan discovery
parent: epic-cicd
covers: [R9, R13, R16]
context:
  - _bmad-output/specs/spec-cicd/evidence/21/hosted-attempt-2026-12-14.md
  - docs/duplicate-scan.md
  - docs/nightly.md
after: []
refined: true
hitl: false
risk: high
---

# Restore Parties duplicate-scan discovery

## Description

**Owner** CiCd scan maintainer for diagnosis and the scan verdict. The Parties product maintainer owns corrections to its action or scripts when they violate the discovery contract. CiCd owns a shared discovery or parser defect. This CAP-16 scan follow-up and [1.313, Resolve Parties release CodeQL alerts](story-resolve-parties-release-codeql-alerts.md), feed the [Story 1.21 migration verdict](../epic-cicd.md#notes).

## Requirements

- **R16 — Diagnosis.** When investigating the failed run, the CiCd owner shall account for every reported discovery error against its exact source and call path.
- **R16 — Parties fix.** If a module invocation violates the documented discovery contract, the Parties owner shall make its committed product entry points discoverable.
- **R9 — CiCd fix.** If shared discovery misclassifies a supported invocation or has a shared parser defect, the CiCd owner shall correct the scanner.
- **R16 — Product coverage.** The Parties hook shall retain the existing profiles, assertions and failure behavior for its product tests.
- **R9 — Enforcement.** The independent scan shall retain its duplicate thresholds, reachable-source coverage and fail-closed behavior.
- **R13 — Exact inputs.** When verifying the fix, the CiCd owner shall record the exact scanner and Parties commits used in preflight.

## Verification

| Check | Acceptance |
| --- | --- |
| Baseline and diagnosis | Use [scan run 49342803697](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/49342803697), attempt 1, artifact `16786420972`, at CiCd `077efd7d5376af2aa98e69ebf3cf5536a9a45fa9` and Parties `1321dece3d5432d94911df7142e432ba2dd53507`. Reconcile all 88 errors with the committed statements and callers. Two originate in `.github/actions/after-unit-tests/action.yml` at the environment wrapper and computed manifest handoff. The other 86 originate in `scripts/prepare-aspire-runtime-hosts.sh`, including shell substitutions, compound syntax and unresolved operands or targets. Group diagnostics by root cause. For each group record the documented rule, a minimal representative input and the evidence supporting ownership. The original scan selected 37 files and reported zero duplicates involving Parties. |
| Fix and coverage | For Parties changes, compare green `references/Hexalith.Builds/check.py`, hosted CI, and actual hook results with the adoption baseline. Preserve the scrubbed environment, prepared runtime manifest, runtime cohort validation, native profiles, UI and Playwright coverage. Show that each original reachable script or its functional successor stays in scan scope. For CiCd changes, add focused fixtures proving the supported shape is discovered and ambiguous paths or commands still fail. Run the existing discovery and real duplicate-scan suites against the candidate scanner. |
| Enforcement | Demonstrate a Parties preflight with zero discovery errors, zero cross-module findings involving Parties and zero run-level errors using the intended scanner and product revisions. Retain the current 10-line/50-token policy and cross-module matching. Fix all 88 diagnostics through source or scanner changes. Keep the affected paths in reach and add no coverage gaps, exclusions, or suppressed errors. |

The follow-up is ready for Nightly when diagnosis, coverage and preflight checks pass. At the [Story 1.21 migration checkpoint](../epic-cicd.md#notes), the deciding independent report must show zero Parties discovery errors, zero cross-module findings involving Parties and zero run-level errors at the exact dispatch SHA. Record the scan controller SHA, run and attempt, dispatch SHA, artifact name and ID, and ZIP and report digests.

## References

- Parent requirements in [Deliver and operate managed Hexalith CI/CD](../epic-cicd.md#requirements)
- [Hosted adoption and scan evidence](../../../../specs/spec-cicd/evidence/21/hosted-attempt-2026-12-14.md)
- [Discovery rule for unmodeled indirection](../../../../../docs/duplicate-scan.md#rule-2-unmodeled-indirection-fails)
- [Nightly acceptance](../../../../../docs/nightly.md#testing-on-demand)

## Notes

- High risk because a clean report with reduced scope can hide duplication. Compare source inventories before and after the fix and justify each removed or replaced path.
