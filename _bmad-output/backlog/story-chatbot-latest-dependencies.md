---
type: "story"
title: "19 follow-up: Move ChatBot to latest dependencies"
after: []
hitl: false
risk: "low"
---

# 19 follow-up: Move ChatBot to latest dependencies

## Description

**Problem:** ChatBot `main` (`0fd555f3`) already runs on `net11.0` and Builds `v6.8.1`, but its Builds pin (`bf8a28b4`), CLI tool (`6.7.0`), and 15 sibling `references/*` gitlinks lag CiCd's `builds-version` (`v6.8.5`) and latest local submodule `main` commits, and its package-mode build and live/release suites are unverified on that cohort.

**Approach:** Advance ChatBot from `0fd555f3` to Builds `v6.8.5` (`deccbc3b`, CLI `6.8.5`) and CiCd's current `references/*` commits, fix only incompatibilities required for zero-warning package-mode compilation, and verify the build, core suites, required live refusal cases, and release-gate loader clearance.

## Requirements

Verify the recorded acceptance criteria and retain the outcome in the plan.

**Execution:**
- [x] `/home/administrator/projects/hexalith/chatbot-story-19-latest` -- create worktree on `story/19-chatbot-latest-dependencies` from `/home/administrator/projects/hexalith/chatbot` (`0fd555f3`) -- isolate edits from clean `main` and CiCd.
- [x] ChatBot `references/*` and `.config/dotnet-tools.json` -- apply all 16 SHAs from `targets-20261127.json` (Builds `v6.8.5` `deccbc3b`) and bump `hexalith.builds.module.cli` to `6.8.5` -- match approved `builds-version` and latest sibling sources.
- [ ] ChatBot `Directory.*`, `eng/`, `src/`, `tests/` -- resolve any compile, analyzer, or package-mode runtime breaks under `v6.8.5` with zero warnings and no weakened assertions -- keep Release build and test integrity.
- [ ] Standalone `run-with-temp` copy -- run Release build, all core suites, `Hexalith.ChatBot.Live.IntegrationTests`, `Hexalith.ChatBot.Release.Tests`, and owned-file comparison vs `0fd555f3` -- verify every matrix row and confirm zero leaked containers/processes.
- [ ] ChatBot branch `story/19-chatbot-latest-dependencies` and `_bmad-output/specs/spec-cicd/evidence/19/latest-dependencies/verification-20261127.json` -- commit verified ChatBot changes locally (no push) and record SHAs, owned-file check, test counts, and SHA-256 log digests -- preserve compact auditable evidence.

**Acceptance Criteria:**
- Given the updated ChatBot worktree on Builds `v6.8.5` and target gitlinks, when built in standalone package-mode Release (`-warnaserror`), then build passes with 0 warnings/errors and all core suites pass with zero unexpected skips.
- Given `require-runtime.py`, when `Hexalith.ChatBot.Live.IntegrationTests` and `Hexalith.ChatBot.Release.Tests` run, then 3/3 live cases pass (0 skipped) and 2/2 release cases clear owner preparation and fail only at `ValidateAtomicParticipationAsync`.
- Given the final candidate vs `0fd555f3`, when owned paths are compared, then all 7 owned files are byte- and mode-identical, `.github/{hexalith-ci.json,dependabot.yml}` remain absent, and only `references/Hexalith.Builds` changes among owned items.

## References

- plan — [story-chatbot-latest-dependencies-plan.md](story-chatbot-latest-dependencies-plan.md)
