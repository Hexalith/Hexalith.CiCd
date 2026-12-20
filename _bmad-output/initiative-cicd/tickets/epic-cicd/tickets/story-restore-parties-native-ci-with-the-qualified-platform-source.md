---
id: 320
type: story
title: "Restore Parties native CI with the qualified Platform source"
parent: epic-cicd
covers: [R5, R10, R16]
context: [_bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-resolve-parties-release-codeql-alerts-plan.md, setup/Hexalith.Parties.yml, references/Hexalith.Parties/docs/ci.md, docs/nightly.md]
after: [319]
refined: false
hitl: false
risk: high
---

# Restore Parties native CI with the qualified Platform source

## Description

Parties consumes the qualified Platform revision and delivered Builds tools so the migration can enter final Nightly and scan acceptance.

## Requirements

- **R10** WHEN qualifying the private Admin UI, Parties shall verify the delivered EventStore SDK against its matching owner source.
- **R5** WHEN sealing the native build receipt, Parties shall match the module CLI to the delivered Builds producer version and source.
- **R5** WHEN executing native profiles, Parties shall reuse one audited Release build with the qualified Platform revision.
- **R10** IF owner preparation fails, THEN Parties shall report the failing operation with sanitized evidence.
- **R16** WHEN requesting migration acceptance, the Parties owner shall provide green hosted main CI for the selected commit.

## Verification

| Input | Evidence required |
| --- | --- |
| [Stage 2 failure](https://github.com/Hexalith/Hexalith.Parties/actions/runs/50387439534) | At `3f66b90160e33171be67df851e45948bde278fb2` the UI refused SDK 7.2.0. The CLI selected 6.21.0 against Builds 6.22.0. Recheck the delivered versions at pickup. Demonstrate compatibility before admission, plus rejection of mismatched inputs. |
| [Published Platform revision](story-qualify-platform-source-with-the-released-tenants-packages.md) | Verify the selected Tenants packages and images contain the new proof. Repeat synthetic tenant creation. Confirm owner preparation succeeds and tests actually execute. The earlier HTTP 500 and Tenants duplicate grant failure have no proven common cause. |
| Hosted Parties main | Verify standalone pre-push check, ordinary integration, browser coverage, receipt provenance and passing `platform-package`, `lifecycle-package` and `attached-lifecycle-package` results with verified cleanup. Record the SHA, tree, CI run, attempt and receipt digests. |
| Handoff | Return that SHA to [Parties migration](../epic-cicd.md#notes) for fresh Nightly, both processed CodeQL checks and the deciding independent scan. A changed head requires fresh CI. |

## References

- Parent — [Custom jobs and migration](../epic-cicd.md#requirements)
- Parties — [Product qualification](https://github.com/Hexalith/Hexalith.Parties/blob/3f66b90160e33171be67df851e45948bde278fb2/docs/ci.md#local-verification) and [central setup](../../../../../setup/Hexalith.Parties.yml)
- Evidence — [Owner preparation](story-resolve-parties-release-codeql-alerts-plan.md#synthetic-tenant-preparation) and [SDK and CLI review](story-resolve-parties-release-codeql-alerts-plan.md#builds-6220-review)

## Notes

- High risk because preparation can fail before any native test runs. Check that the attached lifecycle receipt identifies the same build as the other profiles.
- Story 1.318 delivered Builds v6.22.4 (27a6f6b1123fdc961388b149a0145ffa406a9f97) to Parties d0d80b87bafb654d7bed91d93ceef2cfbbf212a8. [Push CI](https://github.com/Hexalith/Hexalith.Parties/actions/runs/50644224324/job/156271058573) passed compilation then failed native preparation with HXW009. The product tool manifest selected CLI 6.22.3. Recheck the live delivery and align the CLI version and source before native qualification.
