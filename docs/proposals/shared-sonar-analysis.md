# Shared SonarQube Cloud analysis

**Awaiting CiCd approval.** Withhold scanner delivery until the maintainers
approve all four changes below and verify the shared Builds implementation.
Do not enable a pilot, issue credentials, change registry keys or add badges
on the strength of this proposal.

| Decision | Proposed change |
| --- | --- |
| AD-7 | A maintainer provisions an organization analysis token restricted to approved repositories and the isolated analysis path. Keep the legacy secret retired. Never put credentials in setup, product processes, downloaded code, hooks, reports or artifacts. |
| AD-12 | Run one shared analysis for the exact built revision on a trusted push to main for each enrolled .NET repository, including Builds in its own CI. Isolate the credential-bearing work from product execution. A missing token or fork skips analysis safely. Preserve the existing product gates. |
| AD-14 | Do not pass an analysis credential to a custom action or allow a hook to start a second scan. Require evidence that the shared runtime keeps the credential out of all product-controlled steps. |
| AD-21 | Verify organization access and a single distinct project for each repository before enrollment. Record whether each legacy pilot project will be reused. Leave existing keys and projects intact pending that decision. |

## Qualify the result

1. Verify the trusted event, repository, accepted caller release, source
   revision and project identity. Match the CI run and completed analysis
   URLs, quality gate and measured coverage to that exact revision. Record
   the observations together. A skipped, stale, incomplete, PR-only or
   mismatched analysis provides no acceptance evidence.
2. Report a completed red gate as a real result. It does not by itself
   prevent documentation acceptance. An authorized scanner error or timeout
   fails the analysis step and supplies no qualifying metrics. Retain the
   successful CI requirement for release.
3. Exercise tokenless and fork skips, timeouts, red gates, mismatched
   projects and duplicate enrollment before enabling the shared caller.
   Verify that no credential reaches a hook, untrusted process or artifact.
4. After delivery, the Docs maintainer confirms the registry key and checks
   that the paired verifier can trace the pinned reusable caller to the
   shared analysis. Verify both `alert_status` and `coverage` against the
   published key. Keep badges pending if the verifier recognizes only
   direct scanner steps.
