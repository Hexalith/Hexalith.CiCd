# Tenants API 8.2.0 image recovery

The Tenants caller supports one additional image, `registry.hexalith.com/tenants-api:8.2.0`
for Linux amd64. The [immutable release](https://github.com/Hexalith/Hexalith.Tenants/releases/tag/v8.2.0)
and its five packages and domain image must be preserved. The
[Option B1 verifier](verify-option-b1.md) does not approve the reader.

## Registry clearance

Keep the backfill on hold until the live controls below are verified. Never
dispatch an older caller using ordinary registry credentials. Reject reruns
and verify the selected phase ran. Missing or extra artifact inputs may
cause the caller to skip both jobs.

1. Match the delivered workflow to the [rendered caller](../rendered/Hexalith.Tenants/.github/workflows/container-backfill.yml).
   Both phases require a first attempt on protected main and the same Builds
   revision. Only publication uses the main-only hexalith-release environment,
   independent approval and the fixed hexalith-tenants-api-backfill username.
   Check that HEXALITH_TENANTS_API_BACKFILL_PASSWORD exists only in that
   environment and that the ordinary release workflow is unchanged.
2. Reserve that exact username across the identity provider and Zot.
   Check the effective preferred_username mapping, including federation,
   renames, existing sessions and API keys. If the mapping can issue this
   name, withhold the ACL and password until it is excluded. Confirm that no
   administrator or additional group access applies to the dedicated user.
3. Check the [ACL patch](../tools/registry/tenants-api.json) against the
   decoded config.json. The descendant pattern moves because the original
   double-star also matched the root. Preserve all existing policy entries.
   The new user can read and create only in tenants-api, including untagged
   uploads for the OCI graph and just the approved tag. The pinned publisher
   verifies the graph and its provenance.
4. Require the [pinned Zot server](../tools/registry/deployment-self-hosted.json).
   Native authorization alone accepted concurrent writes in isolation.
   The two patches check each alias under the storage lock and protect
   tagged manifests against deletion. Ordinary identical retries remain
   valid. The dedicated writer can never repeat a tagged write.
   This assumes one local writer, no sync and keep-all retention.
5. Check the recovery copies and run the [offline checks](../tools/registry/verify_node.py)
   for both the new and rollback server on node1. Use the independent OCI
   archives if the node loses its cache. The registry cannot serve its own
   image during an outage. Confirm a restorable copy of registry data, drain
   writes and coordinate the single-replica Recreate restart.
6. Run `run-with-temp python3 -B tools/registry/dry_run.py` before the
   approved live change. Stop on revision drift. Preserve unrelated data
   using resource-version checks. Restart for the ConfigMap subPath mount.
   Check the running digest, mounted rules, OIDC, original domain digest
   and pulls before adding only the dedicated password and matching htpasswd
   entry. Preserve all other credential records. Never enable the account
   on stock Zot. Suspend API writes and revoke backfill access before a
   rollback. Remove the dedicated grant and credentials after use.

See the [redacted qualification record](tenants-api-registry-evidence.md).

## Check the tag before requesting a build

Run [Check Tenants API 8.2.0 registry tag](../.github/workflows/check-tenants-api-tag.yml)
on CiCd main. This separate read-only workflow uses the approved organization
pull binding on a hosted runner. Retain the run link and UTC summary.
Only a successful tag listing without 8.2.0 and an exact manifest response
of HTTP 404 with `MANIFEST_UNKNOWN` establish absence. Recover provenance
for a present digest. Stop on any other result. No result grants approval.

## Two manual dispatches

Use the delivered Tenants **Container backfill** workflow on main. Before
requesting a build, confirm authenticated tag absence and check with Tenants
Release for an existing digest and provenance. Recover any match without a write.
Stop on denied access, conflict, or missing evidence.

1. With explicit build approval, choose **build** and leave all artifact fields
   empty. Record the successful run ID, the ID and SHA-256 of
   `hexalith-container-backfill`, and its manifest. Check the API project,
   approved release revision, four EventStore 7.2.0 dependencies including
   the generator, index and child digest. No publication credentials enter this job.
2. Obtain separate approval binding that archive digest and the exact destination.
   Choose **publish** at the same main revision. Supply the build run ID,
   artifact ID and full archive digest including the `sha256:` prefix. The
   publisher authenticates the completed run and rechecks the release and tag.
   If main has advanced, stop for review. Never substitute another archive.

Independently retrieve the Linux amd64 child by digest. Verify the bytes and
source, version and revision labels, record the index separately, and compare
the original release inventory and domain digest before and after the write.
Keep the outcome, reviewer reference, UTC time and approval and run links in
the redacted reader receipt. Fixture verification, deployment and bootstrap
require their own decisions.
