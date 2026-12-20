# Tenants API 8.2.0 image recovery

The Tenants caller supports one additional image, `registry.hexalith.com/tenants-api:8.2.0`
for Linux amd64. The [immutable release](https://github.com/Hexalith/Hexalith.Tenants/releases/tag/v8.2.0)
and its five packages and domain image must be preserved. The
[Option B1 verifier](verify-option-b1.md) does not approve the reader.

## Before enrollment

1. Release and qualify the Builds change containing `Github/lib/tenants-api-backfill.json`
   through the normal Builds process. Confirm that the pinned release validates
   this record during preparation and publication.
2. After advancing `builds-version` to that release, set `containerBackfill: true`
   in `setup/Hexalith.Tenants.yml`, regenerate with `tools/render.py` and review
   the delivered caller. Both steps must pin the same Builds commit. Leave
   enrollment off while the selected release lacks support.
3. Confirm required review and a main-only policy on `hexalith-release`, registry
   credentials scoped to the destination and registry protection against
   overwriting an existing version. A read immediately before copying cannot
   exclude a concurrent writer. Stop if any protection is missing.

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
