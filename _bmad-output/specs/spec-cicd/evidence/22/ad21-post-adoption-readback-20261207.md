# Story 22 AD-21 Post-Adoption Sanitized Readback — 2026-12-07

Recorded from maintainer personal terminal executions of Pass 2 cleanup and
`python3 tools/qualification/pre-adoption/memories/verify_ad21.py --fix-main-bypass`
(account `jpiquot`, target `Hexalith/Hexalith.Memories`, ID `1188027961`).

## Verified Post-Adoption State

| Control | Observed Value |
| --- | --- |
| Repository | `Hexalith/Hexalith.Memories` (`id=1188027961`, `default=main`, `private=false`) |
| Retention | `90` days |
| Immutable releases | `true` |
| CodeQL default setup | `not-configured` |
| Automated security fixes | `false` |
| Classic `main` branch protection | `absent` (HTTP 404) |
| `main` ruleset (`id=15760772`) | `active`, `refs/heads/main`, rules `["deletion","non_fast_forward"]`, `bypass_actors: []` (reconciled from 2 actors via `--fix-main-bypass`, `status: updated`) |
| `v tags` ruleset (`id=28875044`) | `active`, `refs/tags/v*`, rules `["deletion","update"]`, `bypass_actors: []` |
| `hexalith-release` environment | `protected_branches: false`, `custom_branch_policies: true`, branch policy `main` (`id=69765771`), secrets `["HEXALITH_REGISTRY_PASSWORD","HEXALITH_REGISTRY_USERNAME"]` |
| Repo Actions variables | `HEXALITH_RELEASE_PUBLISH_ENABLED=true`, `NUGET_USER=jpiquot` |
| Orphan tags / drafts / prereleases | `orphan_tags_count=0`, `drafts=[]`, `prereleases_count=0` |
| Org Apps | `hexalith-cicd` (`id=179966090`, `selection=all`); `cursor` (`id=182926560`, `selection=selected`, maintainer confirmed in GitHub Org UI that `Hexalith.Memories` is excluded; repo-list API returns HTTP 403 under PAT) |
| Legacy org Actions secrets | `AZURE_APPLICATIONID`, `AZURE_APPLICATIONSECRET`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID`, `HEXALITH_ZOT_API_KEY`, `HEXALITH_ZOT_USERNAME`, `NUGET_API_KEY`, `SONAR_TOKEN` all `Hexalith.Memories=false` |
| Shared org pull secrets & variable | Actions `HEXALITH_REGISTRY_PULL_USERNAME`, `HEXALITH_REGISTRY_PULL_PASSWORD`, Dependabot `HEXALITH_REGISTRY_PULL_USERNAME`, `HEXALITH_REGISTRY_PULL_PASSWORD`, Actions variable `HEXALITH_NUGET_USER` all `Hexalith.Memories=true` |
| Zot ACL (`registry-distribution/distribution-registry-config`, rv `56044432`, gen `36/36`, ready `1`) | `hexalith-memories-publish` non-admin, scoped to `memories`, `memories-mcp`, `memories-access-telemetry`, `memories-access-telemetry-clock`, `memories-domain-service` (+ `/**`); `hexalith-legacy-publish` holds zero write grants on `memories*` |
| nuget.org Trusted Publishing | Maintainer confirmed legacy policies deleted; only `release.yml` + `hexalith-release` (`Hexalith.Memories*`) retained; legacy `NUGET_API_KEY` (`954800`) expired and excluded |
