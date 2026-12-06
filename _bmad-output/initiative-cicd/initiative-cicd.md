---
type: "initiative"
title: "Hexalith.CiCd"
status: "in-progress"
sources: ["_bmad-output/initiative-cicd/brief-cicd-2026-11-07/brief-cicd-2026-11-07.md", "_bmad-output/initiative-cicd/brief-cicd-2026-11-07/addendum.md", "_bmad-output/initiative-cicd/archive-v6/spec-cicd/SPEC.md", "_bmad-output/initiative-cicd/sprint-change-proposal-2026-11-18/sprint-change-proposal-2026-11-18.md", "_bmad-output/initiative-cicd/sprint-change-proposal-2026-11-18-on-demand-nightly/sprint-change-proposal-2026-11-18-on-demand-nightly.md", "_bmad-output/initiative-cicd/sprint-change-proposal-2026-11-19/sprint-change-proposal-2026-11-19.md", "_bmad-output/initiative-cicd/sprint-change-proposal-2026-11-22/sprint-change-proposal-2026-11-22.md", "_bmad-output/initiative-cicd/sprint-change-proposal-2026-11-27/sprint-change-proposal-2026-11-27.md", "_bmad-output/initiative-cicd/sprint-change-proposal-2026-11-27-readiness-blockers/sprint-change-proposal-2026-11-27-readiness-blockers.md", "_bmad-output/initiative-cicd/sprint-change-proposal-2026-11-27-readiness-concerns/sprint-change-proposal-2026-11-27-readiness-concerns.md"]
companions: ["_bmad-output/initiative-cicd/architecture-cicd-2026-11-07/architecture-cicd-2026-11-07.md"]
after: []
risk: "high"
---

# Hexalith.CiCd

## Description

Centralize CI/CD policy in Hexalith.CiCd and runtime in Hexalith.Builds for the 17 managed modules, so a failed run identifies a product failure instead of divergent CI.

## Outcome

Maintainers and module agents get consistent delivery and fast feedback, with eligible releases available each morning.

## Requirements

- R1 (CAP-1): **Shared CI pipeline.** Every module runs CI through one reusable Builds CI workflow, called from a rendered thin caller.
- R2 (CAP-2): **Fail-fast CI.** A CI run reports the cheapest, most-likely failure first and stops there.
- R3 (CAP-3): **Local pre-push check.** Agents run the guard, build, and unit-test stages locally with one command before they push.
- R4 (CAP-4): **Module setup, rendering, and delivery.** A setup file per module in this repository turns on shared stages and enables custom actions. This repository renders every owned file from it and delivers them, so one CI/CD change reaches every module in one pass.
- R5 (CAP-5): **Custom actions at hook points.** A module's custom actions in `.github/actions/**` run at named hook points inside the shared CI job and reuse its build and environment. Independently prepared hosted jobs and explicit private-service qualifications use the selected Builds contract's generic job model.
- R6 (CAP-6): **One Builds version.** Every module references one exact Builds release tag, through the callers, `hexalith-ci.json`, and the submodule, moved together by delivery.
- R7 (CAP-7): **Token-level block.** GitHub rejects module-agent token pushes that touch `.github/workflows/**`, and refuses module-agent workflow dispatches.
- R8 (CAP-8): **Guard.** CI/CD changes made outside this repository fail on PRs and are undone on `main`.
- R9 (CAP-9): **Module-specific custom actions.** Custom actions contain no generic building blocks and no code shared with another module. Shared code moves to Builds.
- R10 (CAP-10): **Product-only gates.** Every gate that remains checks the product.
- R11 (CAP-11): **Agent rules.** Module agents are told that CI/CD is owned here, and Claude Code agents are denied edits to owned paths.
- R12 (CAP-12): **Shared release pipeline.** Every module releases through one reusable Builds release workflow. It publishes only a commit whose CI passed and whose owned files match the delivered state, builds packages once with the real version, and completes when rerun.
- R13 (CAP-13): **Nightly release scheduler.** Each night, this repository starts the release workflow of Builds and of every adopted module whose callers match their delivered state, all at once. It publishes the GitHub releases those runs can't publish themselves, and reports whether they all succeeded.
- R14 (CAP-14): **Nightly security analysis.** CodeQL analyzes each module once per nightly run (CAP-13), inside its release run, and never on a push or PR. High and critical findings block that night's release.
- R15 (CAP-15): **Builds tests its pipeline by running it.** Builds' own CI lints its workflows and runs the reusable CI against Builds itself and its sample module. Builds releases through the same nightly run as the modules.
- R16 (CAP-16): **Migration.** All 17 modules move onto the shared pipelines, simplest first, and the legacy CI/CD in Builds is deleted.

## Done when

- Every managed module uses the shared delivery, CI, guard and release contract under the documented constraints.
- Nightly publishes eligible releases and reports checks and actionable failures with the agreed acceptance criteria.
- Main CI meets the measured success and p90 targets and the independent scan protects the shared/module boundary.

## Boundaries

- This initiative covers Hexalith.CiCd, its shared Hexalith.Builds runtime and the 17 managed modules only.
- Product test suites, SDK choices and deployment stay outside this initiative except where the canonical contract explicitly requires CI integration.

## Notes

- Decision (2026-12-06): Reconciled all seven v6 `sprint-change-proposal-2026-11-*` documents as adopted `sources:` on this initiative. Each proposal was approved and applied to `epic-cicd.md`, `tickets.toml`, and `architecture-cicd-2026-11-07.md` before the v6-to-v7 migration; zero unapplied requirement changes remain.

## References

- brief — [brief-cicd-2026-11-07.md](brief-cicd-2026-11-07/brief-cicd-2026-11-07.md)
- addendum — [addendum.md](brief-cicd-2026-11-07/addendum.md)
- source — [sprint-change-proposal-2026-11-18.md](sprint-change-proposal-2026-11-18/sprint-change-proposal-2026-11-18.md)
- source — [sprint-change-proposal-2026-11-18-on-demand-nightly.md](sprint-change-proposal-2026-11-18-on-demand-nightly/sprint-change-proposal-2026-11-18-on-demand-nightly.md)
- source — [sprint-change-proposal-2026-11-19.md](sprint-change-proposal-2026-11-19/sprint-change-proposal-2026-11-19.md)
- source — [sprint-change-proposal-2026-11-22.md](sprint-change-proposal-2026-11-22/sprint-change-proposal-2026-11-22.md)
- source — [sprint-change-proposal-2026-11-27.md](sprint-change-proposal-2026-11-27/sprint-change-proposal-2026-11-27.md)
- source — [sprint-change-proposal-2026-11-27-readiness-blockers.md](sprint-change-proposal-2026-11-27-readiness-blockers/sprint-change-proposal-2026-11-27-readiness-blockers.md)
- source — [sprint-change-proposal-2026-11-27-readiness-concerns.md](sprint-change-proposal-2026-11-27-readiness-concerns/sprint-change-proposal-2026-11-27-readiness-concerns.md)
- architecture — [architecture-cicd-2026-11-07.md](architecture-cicd-2026-11-07/architecture-cicd-2026-11-07.md)
- epic — [epic-cicd.md](tickets/epic-cicd/epic-cicd.md)
