# Shared SonarQube Cloud analysis

**Approved for `Hexalith.Builds` qualification only (Secretless OIDC update).**
This policy supersedes the 31 December 2026 wording (`ff5c6608`) that referenced
an organization analysis token unavailable on the SonarQube Cloud Free plan.
The maintainer approved six amendments (AD-7, AD-10, AD-12, AD-14, AD-20,
and AD-21) implementing the SonarQube Cloud Free plan Secretless OIDC
architecture strictly for `Hexalith.Builds` qualification. The organization
maintainer must still record non-secret verification of the five AD-21
preconditions before Builds qualification runs. Managed module enrollment,
`setup/*.yml`, `rendered/`, `builds-version`, `tools/app-workflow-policy.json`,
delivery, registry changes, and badges remain withheld until Builds proves the
shared scanner and Docs updates its verifier.

| Decision | Approved rule for Builds qualification |
| --- | --- |
| AD-7 | Keep legacy `SONAR_TOKEN` retired and do not provision static Sonar tokens. Admit SonarQube Cloud Secretless Analysis (GitHub Actions OIDC) via SHA-pinned `SonarSource/sonarqube-auth-action` (`export-env: false`) strictly inside the isolated `sonar.yml` reusable workflow on trusted `push` to `main`. Grant `id-token: write` only to the `sonar` job (never `ci`, `restore`, or custom hooks), never attach `hexalith-release` or `cicd-app`, and never grant publish or delivery authority. Keep ephemeral Sonar credentials out of the product runner, setup, downloaded code, hooks, reports, logs, and artifacts. Keep NuGet Trusted Publishing bound exclusively to `release.yml` / `builds-release.yml` + environment `hexalith-release`. |
| AD-10 | Add `Hexalith/Hexalith.Builds/.github/workflows/sonar.yml` (`workflow_call` inputs, outputs, and caller permissions) as a minor additive Builds public API. Leave `ci.yml` caller permissions unchanged so nightly `bump-push` (AD-18) is unaffected. |
| AD-12 | Keep the `ci` job unchanged (four product stages in one job). Add an isolated post-CI `sonar` job (`needs: dotnet` in `builds-ci.yml`; opt-in `needs: ci` in managed `ci.yml` deferred to rollout) gated strictly to trusted `push` on `refs/heads/main`. Require pinned `dotnet-sonarscanner`, verified Cobertura coverage, zero hooks, same-SHA retry deduplication, exit-0 reporting for a completed red quality gate, and fail-closed behavior on OIDC/scanner error, Compute Engine failure, project mismatch, missing coverage, or timeout (preserving AD-16). |
| AD-14 | Forbid passing `id-token: write` or Sonar credentials to any custom action or hook, and forbid custom actions from invoking Sonar scanners or calling `sonar.yml`. Require evidence that the isolated `sonar` job runs zero hooks and keeps credentials out of all product-controlled steps and artifacts. |
| AD-20 | Extend the Builds end-state `.github/workflows/` list to include `sonar.yml`. |
| AD-21 | Retain `SONAR_TOKEN` retirement. Before Builds qualification, require organization-maintainer dated non-secret verification of: (a) unique project `Hexalith_Hexalith.Builds` in `hexalith-a` bound to `Hexalith/Hexalith.Builds` `main`, (b) Automatic Analysis disabled and the stale `.sonarcloud.properties` comment updated, (c) "Enable secretless analysis for GitHub Actions" enabled in `hexalith-a`, (d) Builds project ephemeral token lifetime set >= scan budget (60–90 min), and (e) legacy pilot projects (`Hexalith.Commons`, `Hexalith.PolymorphicSerializations`) held intact pending owner disposition. |

## Admit Builds for qualification

1. **CiCd maintainer.** The amended architecture (AD-7, AD-10, AD-12, AD-14,
   AD-20, AD-21) and pipeline preserve the four product stages in the unchanged
   `ci` job and leave `ci.yml` caller permissions untouched for nightly
   `bump-push` (AD-18). Only a successful `dotnet` product job in
   `builds-ci.yml` on trusted `push` to `refs/heads/main` can start the
   separate isolated `sonar` job calling `sonar.yml`. Opt-in `needs: ci` in
   managed `ci.yml` remains deferred to rollout.
2. **Organization maintainer.** Retain `SONAR_TOKEN` retirement. Before
   implementation/qualification, verify and record dated non-secret evidence
   for all five AD-21 preconditions:
   - (a) unique project `Hexalith_Hexalith.Builds` in organization `hexalith-a`
     bound to `Hexalith/Hexalith.Builds` branch `main`;
   - (b) Automatic Analysis disabled for `Hexalith_Hexalith.Builds` and the
     stale Automatic Analysis comment in `.sonarcloud.properties` updated;
   - (c) "Enable secretless analysis for GitHub Actions" enabled in `hexalith-a`;
   - (d) ephemeral token lifetime for `Hexalith_Hexalith.Builds` set >= scan
     budget (60–90 min);
   - (e) legacy pilot projects (`Hexalith.Commons`,
     `Hexalith.PolymorphicSerializations`) held intact pending owner
     disposition.
   A public dashboard or historical PR check cannot establish these settings.

## Qualify the shared path

The [Builds caller](https://github.com/Hexalith/Hexalith.Builds/blob/v6.27.2/.github/workflows/builds-ci.yml#L25-L46)
invokes shared CI for both the repository (`dotnet`) and a sample (`sample`).
Only the isolated post-CI `sonar` job (`needs: dotnet`) calling
`./.github/workflows/sonar.yml` on a trusted `push` to `refs/heads/main` in
`Hexalith/Hexalith.Builds` qualifies. Bind the project to
`Hexalith_Hexalith.Builds` in `hexalith-a` and verify that the successful
`dotnet` job's `source-sha` equals the push revision. Exclude the sample
invocation, hooks, forks, pull requests, and `workflow_dispatch` runs before
OIDC auth executes. A retry must not submit a second analysis for the same
project and revision (same-SHA retry deduplication).

Mint ephemeral credentials only inside `sonar.yml` via SHA-pinned
`SonarSource/sonarqube-auth-action` with `export-env: false`, granting
`id-token: write` solely to the `sonar` job (never `ci`, `restore`, or custom
hooks). Never attach `hexalith-release` or `cicd-app`, and keep NuGet Trusted
Publishing exclusive to `release.yml` / `builds-release.yml` +
`hexalith-release`. Run pinned `dotnet-sonarscanner` with verified Cobertura
coverage and zero hooks; the isolated `sonar` job must execute no custom action
and no executable content from build artifacts. Verify isolation without
printing credentials. Untrusted events (forks, PRs, manual dispatches, sample
runs) gate off `sonar` without failing the product build; on trusted `push` to
`refs/heads/main`, OIDC/scanner errors, Compute Engine failures, project
mismatches, missing coverage, and timeouts fail closed.

## Release the caller after qualification

1. Verify the trusted event (`push` on `refs/heads/main`), repository
   (`Hexalith/Hexalith.Builds`), candidate `sonar.yml` caller, source revision
   (`source-sha`), and project identity (`Hexalith_Hexalith.Builds` in
   `hexalith-a`). Match the CI run and completed analysis URLs, quality gate,
   and measured Cobertura coverage to that exact revision. Record the
   observations together. A skipped, stale, incomplete, PR-only, duplicate, or
   mismatched analysis provides no acceptance evidence.
2. Report a completed red quality gate with exit 0 as a real result. It does
   not by itself fail the `sonar` job, block AD-16 green-CI release, or prevent
   documentation acceptance. Any OIDC/scanner error, Compute Engine failure,
   project mismatch, missing coverage, or timeout fails closed and supplies no
   qualifying metrics, preserving AD-16's green-CI requirement for release.
3. Exercise untrusted-event and fork gating (forks, PRs, `workflow_dispatch`,
   sample invocation), OIDC/scanner errors, Compute Engine failures, timeouts,
   red quality gates, project mismatches, missing coverage, same-SHA retries,
   and duplicate enrollment before enabling managed callers. Verify that
   neither `id-token: write` nor ephemeral Sonar credentials reach `ci`,
   `restore`, custom actions, hooks, untrusted processes, logs, or artifacts,
   and that `ci.yml` caller permissions remain unchanged for nightly
   `bump-push` (AD-18).
4. Match the released Builds tag and commit to the qualified implementation
   (minor additive API adding `sonar.yml` under AD-10 and AD-20). Give CiCd and
   Docs the tag, commit, reusable workflow path
   (`Hexalith/Hexalith.Builds/.github/workflows/sonar.yml`), `workflow_call`
   inputs, outputs, caller permissions, and evidence from step 1. Managed
   enrollment (`needs: ci` in rendered `ci.yml`, `setup/*.yml`, `rendered/`,
   and delivery) requires a separate decision after Docs updates its verifier.
5. After future managed delivery, the Docs maintainer confirms the registry key
   and checks that the paired verifier can trace the pinned `sonar.yml`
   reusable caller to the shared analysis. Verify both `alert_status` and
   `coverage` against the published key. Keep badges pending if the verifier
   recognizes only direct scanner steps.
