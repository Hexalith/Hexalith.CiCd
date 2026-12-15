---
id: 313
type: story
title: Resolve Parties release CodeQL alerts
parent: epic-cicd
covers: [R13, R14]
context:
  - _bmad-output/specs/spec-cicd/evidence/21/hosted-attempt-2026-12-14.md
  - docs/nightly.md
after: []
refined: true
hitl: true
risk: high
---

# Resolve Parties release CodeQL alerts

## Description

**Owner** Parties product maintainer, with a Parties coding agent for fixes. The maintainer reviews each proposed false positive. This CAP-13 release follow-up and [1.314, Restore Parties duplicate-scan discovery](story-restore-parties-duplicate-scan-discovery.md), feed the [Story 1.21 migration verdict](../epic-cicd.md#notes).

## Requirements

- **R13 — Alert identity.** When triage starts, the Parties owner shall record the rule, location, alert instance and disposition for each of alerts #1–#4.
- **R14 — Genuine findings.** If the alert trace confirms a security defect, the Parties owner shall correct the defect at its source.
- **R14 — False positives.** If proposing false positive, the Parties owner shall submit alert-specific evidence for maintainer review before any dismissal.
- **R14 — Release analysis.** The Parties release shall enforce both Python and C# CodeQL gates at their existing scope and severity thresholds.

## Verification

Use [release run 49343253779](https://github.com/Hexalith/Hexalith.Parties/actions/runs/49343253779), attempt 1, at `1321dece3d5432d94911df7142e432ba2dd53507`. Match [#1](https://github.com/Hexalith/Hexalith.Parties/security/code-scanning/1), [#2](https://github.com/Hexalith/Hexalith.Parties/security/code-scanning/2), [#3](https://github.com/Hexalith/Hexalith.Parties/security/code-scanning/3) and [#4](https://github.com/Hexalith/Hexalith.Parties/security/code-scanning/4) to the analyzer's query and locations at that SHA. The two gate logs list the four IDs. The configured CiCd profile received HTTP 403 for alert details, so the precise ID-to-location mapping and dispositions require authenticated maintainer evidence.

| Reported location | Fix if confirmed | Acceptance check |
| --- | --- | --- |
| Local Redis qualification fixture | Use only per-run fixture credentials, pass them via a private fixture secret mechanism, and keep credential values out of command arguments, retained config, logs and receipts. Keep the listener loopback-bound and the Redis ACL exercised by the qualification. Confirm the exact exposure against the alert trace. | The existing Redis ACL qualification still exercises denial and recovery. Confirm loopback binding, fixture cleanup, and absence of credential values in retained evidence. |
| SemVer parser under `.agents/skills/bmad` | Replace the vulnerable matcher with deterministic, linear-time SemVer validation in the canonical BMAD source and sync the installed copy. Preserve the supported version grammar and return values. | The installed copy accepts and rejects the existing SemVer cases and handles long malformed input within bounded time. |
| SemVer parser under `_bmad` | Regenerate or sync this runtime copy from the same corrected BMAD source, so both invocation paths receive the fix. | Exercise the `_bmad` entry point against the same cases and verify both copies agree. |
| Loopback HTTPS test fixture | Trust the fixture's ephemeral CA or certificate only in the fixture client and enforce certificate identity and hostname validation for the loopback endpoint. | The existing HTTPS case passes with the fixture certificate. Untrusted and mismatched identities are rejected. |

For each fixed alert, retain its URL, rule ID, original source location and commit, fix commit or PR, and targeted check result. The subsequent release analysis at the dispatched commit must show the finding cleared. For each proposed false positive, give the maintainer the alert URL, rule ID, original commit and blob, exact location, query trace, input provenance, relevant trust or execution boundary, and a targeted check showing why the reported flow or effect cannot occur. For the Redis path, trace credential generation, principals with access, lifetime and retention. For either parser copy, trace all entry points and prove any relied-on input bound is enforced before matching. For HTTPS, prove the client's actual trust and peer-identity checks for the reported call. Record the maintainer's dated decision and link its evidence. Only the maintainer dismisses a substantiated false positive with the matching GitHub reason and evidence link. Unverified alerts remain open. [GitHub code scanning review](https://docs.github.com/en/code-security/how-tos/manage-security-alerts/manage-code-scanning-alerts/resolve-alerts)

The follow-up is ready for Nightly when the targeted checks pass, the maintainer has recorded any false-positive dispositions, and the candidate passes the normal Parties pre-push check and hosted CI. Preserve the owned release caller, effective query coverage and fail-closed gate behavior.

At the [Story 1.21 migration checkpoint](../epic-cicd.md#notes), both release CodeQL jobs must upload analysis, pass their processed-alert checks, and report zero open high or critical blocking alerts on the dispatched commit.

## References

- Parent requirements in [Deliver and operate managed Hexalith CI/CD](../epic-cicd.md#requirements)
- [Hosted evidence at `023d64ab`](../../../../specs/spec-cicd/evidence/21/hosted-attempt-2026-12-14.md)
- [Python gate](https://github.com/Hexalith/Hexalith.Parties/actions/runs/49343253779/job/151844321268) and [C# gate](https://github.com/Hexalith/Hexalith.Parties/actions/runs/49343253779/job/151844321186)
- [CodeQL regex guidance](https://codeql.github.com/codeql-query-help/python/py-polynomial-redos/) and [certificate validation guidance](https://codeql.github.com/codeql-query-help/python/py-request-without-cert-validation/)

## Notes

- High risk because dropping a blocking alert can ship a defect. Review the release gate results and the alert decisions together against the dispatch SHA before accepting the follow-up.
