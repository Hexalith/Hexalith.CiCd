# Verify Option B1 artifacts

[Verify Option B1 artifacts](../.github/workflows/verify-option-b1.yml) is a manual, read-only check for Tenants 8.2.0, Gateway 7.1.0 and Folders 2.7.1. It starts no services and has no path to publication, deployment or bootstrap.

## Before dispatch

Registry Operations confirms that the approved pull-only pair covers all five repositories and that the [organization secret policy](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets) includes Hexalith.CiCd. The job expects `HEXALITH_REGISTRY_PULL_USERNAME` and `HEXALITH_REGISTRY_PULL_PASSWORD` through repository or organization secrets. If access requires an environment, stop for the owner to approve that binding. Never provide credentials as workflow inputs.

The [standard GitHub-hosted runner](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) must reach the public GitHub API, NuGet.org and `registry.hexalith.com` over HTTPS. The verifier sends Basic authentication only to that registry, rejects redirects and has no fallback identity. A refusal, networking restriction or unsupported authentication method requires Registry Operations review. The job does not test write permissions.

## Run on main

Once the workflow is on the default branch, select **Actions → Verify Option B1 artifacts → Run workflow → main** in Hexalith.CiCd, or run

```sh
gh workflow run verify-option-b1.yml --repo Hexalith/Hexalith.CiCd --ref main
```

Open the run and retain its attempt URL. Download `option-b1-<run ID>-<attempt>` within 30 days. Only `option-b1.json` is uploaded. If an attempt is interrupted, use its partial receipt to locate unrun checks. Missing receipt, skipped job, failed check or missing review means clearance remains withheld. A new attempt starts from scratch.

## Independent review

A reviewer independent of the operator should compare the successful attempt and its receipt with the [approved release record](https://github.com/Hexalith/Hexalith.EventStore/issues/455#issuecomment-7873118445) and [Gateway child record](https://github.com/Hexalith/Hexalith.EventStore/issues/455#issuecomment-7819456474).

1. Confirm the attempt URL, runner, UTC time and workflow revision. Check the linked Tenants tag, successful CI and publish job against the full approved revision.
2. Check both Tenants archive hashes and all four package identities, versions and nuspec commits. Confirm the five resolved EventStore dependencies are 7.2.0 and Folders retains direct 7.1.0 dependencies. Folders hashes are observations without owner pins.
3. Match each observed child to its repository and approved digest. Require `linux/amd64`, source, version, full revision and verified layers for Tenants, **Gateway** (`eventstore`), Folders server, UI and workers. Expected children alone provide no evidence.
4. Record the decision separately with a redacted reviewer reference, UTC time and the exact attempt and artifact links. Automation never grants clearance. Even a passing review covers only these artifacts. Approval and provenance for the separate `tenants-api` 8.2.0 reader remain required before deployment can be considered.
