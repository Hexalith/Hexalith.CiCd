# Shared SonarQube Cloud analysis

**Approved on 31 December 2026 for Hexalith.Builds qualification only.**
The maintainer approved the four amendments and authorized isolated
analysis access for Builds. The organization maintainer must still verify
the project and the restricted access path before scanner delivery.
Managed enrollment, registry changes and badges remain outside this decision.

| Decision | Approved rule for Builds |
| --- | --- |
| AD-7 | A maintainer provisions an organization analysis token restricted to approved repositories and the isolated analysis path. Keep the legacy secret retired. Never put credentials in setup, product processes, downloaded code, hooks, reports or artifacts. |
| AD-12 | Run one shared analysis for the exact built revision on a trusted push to main for each enrolled .NET repository, including Builds in its own CI. Isolate the credential-bearing work from product execution. A missing token or fork skips analysis safely. Preserve the existing product gates. |
| AD-14 | Do not pass an analysis credential to a custom action or allow a hook to start a second scan. Require evidence that the shared runtime keeps the credential out of all product-controlled steps. |
| AD-21 | Verify organization access and a single distinct project for each repository before enrollment. Record whether each legacy pilot project will be reused. Leave existing keys and projects intact pending that decision. |

## Admit Builds for qualification

1. **CiCd maintainer.** The amended architecture and pipeline preserve
   the four product stages in one job. Only a successful product job can
   start the separate isolated analysis job.
2. **Organization maintainer.** Before implementation, confirm the Sonar
   organization, repository binding, primary branch and single project to
   reuse. Rule out a competing automatic scan and verify isolated access
   independently of the retired credential. Record the date and non-secret
   evidence. A public dashboard or historical PR check cannot establish
   these permissions.

## Qualify the shared path

The [Builds caller](https://github.com/Hexalith/Hexalith.Builds/blob/v6.27.2/.github/workflows/builds-ci.yml#L25-L46)
invokes shared CI for both the repository and a sample. Only the repository
invocation on a trusted push to `refs/heads/main` qualifies. Bind the
project to the verified repository and compare the successful job's
`source-sha` with the push revision. Exclude the sample, hooks, forks,
pull requests and manual runs before granting access. A retry must not
submit a second analysis for the same project and revision.

Keep the credential out of the product job. The isolated job must not run
product code, hooks or executable content from build artifacts. Verify the
origin and revision of any coverage input. Check isolation without printing
credentials. Missing access skips analysis without failing the product build.

## Release the caller after qualification

1. Verify the trusted event, repository, candidate caller, source
   revision and project identity. Match the CI run and completed analysis
   URLs, quality gate and measured coverage to that exact revision. Record
   the observations together. A skipped, stale, incomplete, PR-only,
   duplicate or mismatched analysis provides no acceptance evidence.
2. Report a completed red gate as a real result. It does not by itself
   prevent documentation acceptance. An authorized scanner error or timeout
   fails the analysis step and supplies no qualifying metrics. Retain the
   successful CI requirement for release.
3. Exercise tokenless and fork skips, errors, timeouts, red gates, mismatched
   projects, retries and duplicate enrollment before enabling managed callers.
   Verify that no credential reaches a hook, untrusted process or artifact.
4. Match the released tag and commit to the qualified implementation.
   Give CiCd and Docs the tag, commit, reusable workflow path, caller inputs
   and evidence from step 1. Managed enrollment needs a separate decision.
5. After delivery, the Docs maintainer confirms the registry key and checks
   that the paired verifier can trace the pinned reusable caller to the
   shared analysis. Verify both `alert_status` and `coverage` against the
   published key. Keep badges pending if the verifier recognizes only
   direct scanner steps.
