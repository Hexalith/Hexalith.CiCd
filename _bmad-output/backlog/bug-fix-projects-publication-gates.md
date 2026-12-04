---
type: "bug"
title: "Fix Projects package-fixture and G-6 publication checks"
after: []
hitl: false
risk: "low"
---

# Fix Projects package-fixture and G-6 publication checks

## Description

Restore the retained Projects package-fixture and owning G-6 checks that blocked the authorized push. In `_bmad-output/specs/spec-cicd/evidence/18/qualify-owning-g6.py`, make scheduler host-port selection respect the Docker host's Windows exclusions when running from WSL, with bounded handling of publication collisions and exact cleanup of probe-owned containers. Preserve the advertised scheduler port, private loopback binding, original product assertions and error propagation; do not restart Docker, change shared settings or stop unrelated containers.

The package fixture attempted to discover a Folders EventStore executable outside the actual Folders Server output closure. Preserve the concurrent producer repair that compiles the existing eighteen policies into Server and the consumer's actual-owner selection. Improve zero/ambiguous artifact diagnostics in `PackageActualOwnerInfrastructure.Load` without selecting an arbitrary match, searching unrelated outputs, or substituting a fake owner. Add behavior regressions and verify actual Server composition plus its eighteen declarations and thirty-six golden variants. Treat the concurrently repaired Folder owner as an explicit prerequisite: qualify local snapshots honestly and do not claim remote availability, registration or pre-push acceptance for unpublished inputs. Preserve all concurrent changes and owned CI/CD portions. Use run-with-temp for disposable jobs, retain useful evidence and await every child before returning. Once the fixes are qualified, continue the earlier authorized publication only where all repository gates and credential boundaries permit.

</frozen-after-approval>

## Requirements

Verify the outcome against the qualification and implementation notes in the attached plan.

## References

- plan — [bug-fix-projects-publication-gates-plan.md](bug-fix-projects-publication-gates-plan.md)
