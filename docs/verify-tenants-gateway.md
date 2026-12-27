# Verify Tenants and Gateway artifacts

Use [Verify Tenants 8.3.0 and EventStore 8.1.0 artifacts](../.github/workflows/verify-tenants-gateway.yml) for the December 27 owner decision. This verification supersedes [Option B1](verify-option-b1.md) for [EventStore #455](https://github.com/Hexalith/Hexalith.EventStore/issues/455). It excludes Folders and starts no services.

## Before dispatch

1. Obtain Registry Operations confirmation that the hosted reader has pull-only access to `tenants`, `tenants-api` and `eventstore` at `registry.hexalith.com`, with no write or admin grants. Record the confirmation separately. A successful GET cannot prove the absence of other grants.
2. Confirm that the approved pair is bound through the GitHub Actions secrets `HEXALITH_REGISTRY_PULL_USERNAME` and `HEXALITH_REGISTRY_PULL_PASSWORD` for Hexalith.CiCd. Do not enter credentials as inputs or switch identities.
3. Only after confirmation, open the workflow in Actions, choose **Run workflow**, select **main** and attest to the confirmation. The checkbox defaults to off. A skipped job supplies no evidence.

## Review the attempt

Download `tenants-gateway-<run ID>-<attempt>` within 30 days. It contains only `tenants-gateway.json`. Have Release Operations review the successful attempt independently.

1. Match the attempt URL, UTC timestamp, workflow revision and hosted runner. Follow the receipt links to check both immutable tags, exact-source CI runs and publication jobs. Compare each release's source, run, artifact ID, SHA-256 and exact container list with the receipt. Missing, duplicate or conflicting declarations fail verification.
2. Confirm the empty-cache SDK 11.0.101 restore, both Tenants NuGet archive hashes, embedded revisions and all five resolved EventStore dependencies at 8.1.0.
3. Check each tag against its published OCI index and unique Linux amd64 child. Verify platform, source, full revision, version, host entrypoint and layers. Require separate children for the domain and API hosts.
4. Record the redacted reviewer reference, UTC time, run and artifact links and explicit verdict separately. Automation always withholds clearance. Any failed, skipped, missing or mismatched comparison blocks handoff. A new attempt starts from scratch.

### Source of the image pins

The [verifier](../tools/verify_tenants_gateway.py) binds the release ZIP hashes and image digests from the [Tenants publication](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/52159776151/artifacts/17996026881) and [EventStore publication](https://github.com/Hexalith/Hexalith.EventStore/actions/runs/52123890191/artifacts/17981629945). To reproduce the comparison, verify each ZIP hash, map the repository through `release-manifest.json` to its tar, then follow the tagged descriptor in the tar's `index.json`. That descriptor identifies the published index. Match its Linux amd64 descriptor to the child and check the hashed config and layers. The workflow rechecks public artifact metadata and verifies the registry bytes against those pins.

A passing review supplies artifact evidence for reader verification and isolated deployment preflight only. Reader checks, deployment approval, hosted bootstrap proof, a matching Folders release and enrollment remain separate gates. Leave #455 open until the owners supply the required evidence.
