# Verify Tenants 8.3.0 and EventStore 8.1.0 artifacts

[Verify Tenants 8.3.0 and EventStore 8.1.0 artifacts](../.github/workflows/verify-tenants-8-3-0-eventstore-8-1-0.yml) is a manual, read-only hosted check for **Hexalith.Tenants 8.3.0** (`af1710e947f07d5ce9246f918215cc526302d271`) and **Hexalith.EventStore 8.1.0** (`9a7bdde3d0a35aca1f08101754628cdf54eaeacf`). It starts no containers or services, does not use `cicd-app`, and has no path to publication, delivery, deployment, or bootstrap.

## Before dispatch

Registry Operations must confirm before dispatch that the approved pull-only identity covers all three repositories (`tenants`, `tenants-api`, and `eventstore`) on `registry.hexalith.com` and that the [organization secret policy](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets) grants `Hexalith/Hexalith.CiCd` access to `HEXALITH_REGISTRY_PULL_USERNAME` and `HEXALITH_REGISTRY_PULL_PASSWORD`. If access requires an environment, stop for owner approval before changing the workflow. Never pass credentials as workflow inputs.

The [standard GitHub-hosted `ubuntu-24.04` x64 runner](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) must reach the public GitHub API, NuGet.org, and `registry.hexalith.com` over HTTPS:

- Every registry request is a direct HTTPS `GET` to `registry.hexalith.com` using Basic authentication with no redirect following, no retries, and no local container daemon or image store.
- When `GITHUB_TOKEN` is supplied for public GitHub API rate-limit headroom, it is sent only to `https://api.github.com` and never forwarded across redirects or attached to public release asset downloads.
- The job never tests write permissions and never downloads private cross-repository Actions artifact ZIPs.

## Run on main

Once the workflow is merged to `main`, select **Actions → Verify Tenants 8.3.0 and EventStore 8.1.0 artifacts → Run workflow → main** in `Hexalith/Hexalith.CiCd`, or run:

```sh
gh workflow run verify-tenants-8-3-0-eventstore-8-1-0.yml --repo Hexalith/Hexalith.CiCd --ref main
```

Open the run and retain its attempt URL. Download the artifact `tenants-8-3-0-eventstore-8-1-0-<run ID>-<attempt>` within 30 days. Only `tenants-8-3-0-eventstore-8-1-0.json` is uploaded. If an attempt fails or is interrupted mid-run, inspect the partial receipt to identify `failed` or `unrun` checks. Missing receipt, skipped job, failed check, or missing human review means clearance remains withheld. Every new attempt starts from scratch.

## Independent review

A reviewer independent of the operator must inspect the completed attempt and its downloaded receipt (`tenants-8-3-0-eventstore-8-1-0.json`) before granting clearance:

1. **Attempt binding:** Confirm `run_url` (including attempt), `workflow_sha`, `runner` (`github-hosted ubuntu-24.04 x64`), `utc`, and `automated_result == "passed"`.
2. **Immutable GitHub releases and provenance:**
   - `release_tenants`: `Hexalith/Hexalith.Tenants` tag `v8.3.0` peeled to `af1710e947f07d5ce9246f918215cc526302d271`, immutable `github-actions[bot]` release, CI run `52153999707`, Release run `52159776151`, publish job `161293150669`, audited payload metadata `17996026881` (`sha256:aac4641ff2251e45c2348a5ac6663b21e328683f64e5c0a5647506974e946b24`), body container marker `tenants,tenants-api`, and `hexalith-package-publication.v1.json` asset verification.
   - `release_eventstore`: `Hexalith/Hexalith.EventStore` tag `v8.1.0` peeled to `9a7bdde3d0a35aca1f08101754628cdf54eaeacf`, immutable `github-actions[bot]` release, CI run `52120616177`, Release run `52123890191`, publish job `161181959744`, audited payload metadata `17981629945` (`sha256:206cf261c5133ef49d4a5c0647fb14489073e407a227ed252f2d811e281cf56b`), body container marker `eventstore`, and `hexalith-package-publication.v1.json` asset verification.
3. **Clean NuGet.org restore and packages:** Confirm `restore` used `.NET SDK 11.0.101`, `net11.0`, only `https://api.nuget.org/v3/index.json`, and an isolated cache, resolving all five `Hexalith.EventStore.*` dependencies (`Client`, `Contracts`, `DomainService`, `Server`, `ServiceDefaults`) strictly at `8.1.0`. Confirm exact `.nupkg` SHA-256 digests and nuspec repository/commit/dependency metadata for `Hexalith.Tenants.Contracts` `8.3.0` (`8a62d33af4da1462619fcbbebe77d66335c697cae28e0d791ca3710f3e4eed2e`) and `Hexalith.Tenants.Server` `8.3.0` (`dde3ec8f821dc4e0edd4eb2e3f6f3d6c3e2f421c2294749cb0bf168fb8bb1592`).
4. **OCI image pulls and `tenants-api` host identity:** For `tenants:8.3.0`, `tenants-api:8.3.0`, and `eventstore:8.1.0`, review the separately recorded `parent_index` and `linux/amd64` `child` digests, OCI labels (`source`, `version`, `revision`), `verified_layers`, and `payload_digest_comparison` (`matched` when container digests exist in the public publication payload, or `not_present_in_public_payload` when absent). Confirm `tenants_api_distinct` passed: `tenants-api:8.3.0` has a distinct `linux/amd64` child digest from `tenants:8.3.0`, `tenants-api:8.3.0` starts `Hexalith.Tenants.Api.dll`, and `tenants:8.3.0` starts `Hexalith.Tenants.dll`.
5. **Human clearance decision:** Record the clearance decision separately with a redacted reviewer reference, UTC timestamp, and the exact hosted attempt and artifact links. Automation always sets `clearance: "withheld"` and `reviewer: "pending independent review"`.
