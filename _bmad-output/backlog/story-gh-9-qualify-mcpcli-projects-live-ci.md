---
type: "story"
title: "Qualify Projects in McpCli live CI"
after: []
hitl: false
risk: "low"
---

# Qualify Projects in McpCli live CI

## Description

McpCli's required live lane fails `projects.list` with HTTP 503 because its committed Gateway catalog lacks Projects. Issue #9 makes the central checkout conditional on a qualified package-mode Release fixture. The user approved taking on McpCli Story 5.21 upstream with envelope paging.

## Requirements

Verify the recorded acceptance criteria and retain the outcome in the plan.

- [x] Projects adds v2 list routing, tests envelope paging and compatibility through the Gateway, and produces a Release Contracts candidate.
- [x] McpCli prepares sealed Projects server and worker Release outputs, composes both resources with the existing native runtime, and proves persisted tenant access for the scoped subject.
- [ ] McpCli exercises ordered populated first and continuation pages, an authorized detail, a denial without protected data, and the existing empty/Unavailable assertion through CLI and MCP. Retain the dependent package, host, synthetic identity and case evidence under Story 5.21 and DW-82.
- [ ] After the upstream fixture qualifies, add `references/Hexalith.Projects` to `setup/Hexalith.McpCli.yml`, regenerate the delivered configuration and verify the required live lane at the exact delivered revision.

**Acceptance Criteria**

- Given a package-mode Release topology with fresh tenant access and multiple persisted visible Projects, when both heads use the envelope page size and the returned cursor, then they return the exact project IDs in order across two pages and report continuation consistently.
- Given a populated fixture, when an authorized member requests detail and a scoped nonmember repeats the request, then the member receives the correct detail and the nonmember receives a refusal containing no protected data.
- Given a fresh fixture for the pre-existing approved vector, when either head runs the list, then the real handler returns the asserted empty/Unavailable response through the Gateway.

## References

- plan — [story-gh-9-qualify-mcpcli-projects-live-ci-plan.md](story-gh-9-qualify-mcpcli-projects-live-ci-plan.md)
