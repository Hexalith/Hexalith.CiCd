---
id: 320
type: story
title: "Restore Parties native CI with the qualified Platform source"
parent: epic-cicd
covers: [R5, R10, R16]
context: [_bmad-output/specs/spec-cicd/evidence/23/tenants-v8-2-3-release-evidence.md, _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-deliver-the-builds-catalog-for-tenants-8-2-3.md, _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-resolve-parties-release-codeql-alerts-plan.md, setup/Hexalith.Parties.yml, references/Hexalith.Parties/docs/ci.md, docs/nightly.md]
after: [321, 319]
refined: false
hitl: false
risk: high
---

# Restore Parties native CI with the qualified Platform source

## Description

Parties consumes the accepted Builds catalog for Tenants 8.2.3 and the matching qualified Platform source. Green native CI returns one revision for final Nightly and scan acceptance.

## Requirements

- **R16** IF the Platform source receipt differs from the accepted catalog inputs, THEN Parties shall refuse native qualification.
- **R10** WHEN qualifying the private Admin UI, Parties shall verify the delivered EventStore SDK against its matching owner source.
- **R5** WHEN sealing the native build receipt, Parties shall match the module CLI to the delivered Builds producer version and source.
- **R5** WHEN executing native profiles, Parties shall reuse one audited Release build with the qualified Platform revision.
- **R10** IF owner preparation fails, THEN Parties shall report the failing operation with sanitized evidence.
- **R16** WHEN requesting migration acceptance, the Parties owner shall provide green hosted main CI for the selected commit.

## Verification

| Input | Evidence required |
| --- | --- |
| [Accepted delivery](story-deliver-the-builds-catalog-for-tenants-8-2-3.md) and [qualified Platform source](../epic-cicd.md#resuming-platform-source-qualification) | Start from fresh Parties main. Check the live Builds pin against the accepted render. Match the Platform tag, receipt, source gitlink, owner lock and intake to the same catalog and both [8.2.3 image indexes](../../../../specs/spec-cicd/evidence/23/tenants-v8-2-3-release-evidence.md#package-and-image-checks). Reject stale or crossed inputs. Preserve the owned perimeter. |
| [Stage 2 failure](https://github.com/Hexalith/Hexalith.Parties/actions/runs/50679409873/job/156381328978) | The private UI refused EventStore 7.5.0. The CLI selected 6.22.3 against delivered Builds 6.23.0. Re-evaluate the delivered SDK, matching producer source and CLI version plus commit at pickup. Demonstrate compatibility and negative mismatch cases before admitting any new version. |
| [Platform handoff](story-qualify-platform-source-with-the-released-tenants-packages.md) | Verify Tenants runtime source and binaries against the corrected stream proof. Repeat synthetic tenant creation. Confirm owner preparation succeeds and tests actually execute. The earlier HTTP 500 and Tenants duplicate grant failure have no proven common cause. |
| Hosted Parties main | Require the standalone `python3 references/Hexalith.Builds/check.py` before pushing. Verify ordinary integration, browser coverage, receipt provenance and passing `platform-package`, `lifecycle-package` and `attached-lifecycle-package` results with verified cleanup. Record the SHA, tree, CI run, attempt and receipt digests. |
| Handoff | Return that SHA to [Parties migration](../epic-cicd.md#notes) for fresh Nightly, both processed CodeQL checks and the deciding independent scan. A changed head requires fresh CI. |

## References

- Parent — [Custom jobs and migration](../epic-cicd.md#requirements)
- Parties — [Product qualification](https://github.com/Hexalith/Hexalith.Parties/blob/7b1abf7deac86200a22cb27f1f88dce0728991be/docs/ci.md#local-verification) and [central setup](../../../../../setup/Hexalith.Parties.yml)
- Evidence — [Owner preparation](story-resolve-parties-release-codeql-alerts-plan.md#synthetic-tenant-preparation) and [SDK and CLI review](story-resolve-parties-release-codeql-alerts-plan.md#builds-6220-review)

## Notes

- High risk because preparation can fail before any native test runs. Check that the attached lifecycle receipt identifies the same build as the other profiles.
- The [earlier CLI failure](https://github.com/Hexalith/Hexalith.Parties/actions/runs/50644224324/job/156271058573) remains relevant. The [December 20 baseline](../../../../specs/spec-cicd/evidence/23/tenants-v8-2-3-release-evidence.md#builds-and-parties-baseline) now fails before that check. A successful delivery alone cannot qualify the product.
