# Tenants API 8.2.0 image recovery

The Tenants caller supports one additional image, `registry.hexalith.com/tenants-api:8.2.0`
for Linux amd64. The [immutable release](https://github.com/Hexalith/Hexalith.Tenants/releases/tag/v8.2.0)
and its five packages and domain image must be preserved. The
[Option B1 verifier](verify-option-b1.md) does not approve the reader.

## Registry clearance is pending

See the [redacted qualification record](tenants-api-registry-evidence.md).
Enrollment is already enabled. Before either dispatch, verify that the
delivered caller on protected Tenants main pins the same reviewed Builds
commit for both phases and matches the [rendered workflow](../rendered/Hexalith.Tenants/.github/workflows/container-backfill.yml).
Existing deliveries still use the ordinary publisher until the new caller lands.
Withhold approval for those deliveries and their reruns.

The candidate uses one dedicated htpasswd account, `hexalith-tenants-api-backfill`.
The username is fixed in the caller to prevent selecting the ordinary publisher.
Only its publish step uses `HEXALITH_TENANTS_API_BACKFILL_PASSWORD`.
A missing password fails closed in Builds. Leave the normal registry pair and
pull-only credentials untouched.

The [Zot ACL patch](../tools/registry/tenants-api.json) is JSON Patch against
the decoded `config.json` inside the ConfigMap. Zot matches `tenants-api/**`
against the root too and chooses the longest match. Moving the identical child
policy to `tenants-api/*/**` leaves the exact root rule in charge. The dedicated
account gets read and create only there. Its condition allows untagged uploads
for the OCI graph and just one tag, `8.2.0`.

[Zot authorization](https://zotregistry.dev/v2.1.19/articles/immutable-tags/)
alone failed the overlapping write test. The [candidate source patch](../tools/registry/zot-v2.1.20.patch)
checks the current index inside Zot's storage lock before a tag can change.
It protects **all tags in the exact API repository**, including against
ordinary, legacy and administrator writes. It allows identical release retries
and new tags. Deletion by tag or digest cannot free a tagged manifest.
Untagged cleanup, nested repositories and `tenants` retain their existing behavior.
This relies on one Zot writer with local storage, keep-all retention and no
external index writers. Requalify if those conditions change. A metadata
failure after index commit can leave a protected tag in place. Stop and
reconcile by digest instead of deleting it or retrying publication.

## Private GHCR hosting

The approved destination for the patched **registry server** is
`ghcr.io/hexalith/zot:2.1.20-hexalith.1`. Its deployment reference is
`ghcr.io/hexalith/zot@sha256:6c4cdce3cc11f4ba126fd7fbecbe866623c351fcdf7ff9853f56d3a9410d358b`.
The [hosting helper](../tools/registry/host.py) checks the saved archive,
the cluster namespace identity, the existing Deployment and a disposable
pull probe. It does not activate the registry or bind the backfill account.

Run these steps from the CiCd root in an interactive operator terminal.
Use only the authorized command-local GitHub profile. Skopeo prompts for
[GitHub Packages credentials](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry#authenticating-with-a-personal-access-token-classic)
directly. Keep credentials out of arguments, files under source control,
chat, logs and evidence. The two login prompts must use distinct identities.
The examples assume the verified local archive in the handoff directory.

1. Check without writes. Stop on any drift. Confirm the organization allows
   creation of private packages and reserve the unused package name for this
   upload. The package check cannot serialize simultaneous publishers.

   ```sh
   run-with-temp env -u GH_TOKEN -u GITHUB_TOKEN GH_CONFIG_DIR="$HOME/.config/gh" python3 -I tools/registry/host.py --check /mnt/data/zot-v2.1.20-hexalith-cbb58323.oci.tar
   ```

2. Use a short-lived personal [package-write token](https://github.com/settings/tokens/new?scopes=write:packages)
   without repository or deletion permissions at the Skopeo prompt. This
   creates a private package on first publication. It checks visibility and
   the remote digest, and refuses an already listed package. Revoke the
   short-lived credential after upload. If interrupted, inspect the package
   before proceeding. Never delete or overwrite a conflicting tag.

   ```sh
   run-with-temp env -u GH_TOKEN -u GITHUB_TOKEN GH_CONFIG_DIR="$HOME/.config/gh" python3 -I tools/registry/host.py --publish /mnt/data/zot-v2.1.20-hexalith-cbb58323.oci.tar
   ```

3. Use a verified, non-admin Hexalith machine account. Grant it Read on
   this package only. Confirm
   its effective package access and record the token rotation owner.
   Substitute its login for `MACHINE_LOGIN` below. Use its own
   [read-only token](https://github.com/settings/tokens/new?scopes=read:packages).
   The helper verifies scope, login and manifest before creating
   `zot-ghcr-pull` in `registry-distribution`. It never replaces a Secret.
   A disposable pod on the registry node requests the digest with pull
   policy Always and runs only `--version` without the registry volumes.
   On a failed probe, leave the Deployment untouched and reconcile any
   created pull Secret before retrying.

   ```sh
   run-with-temp env -u GH_TOKEN -u GITHUB_TOKEN GH_CONFIG_DIR="$HOME/.config/gh" python3 -I tools/registry/host.py --reader MACHINE_LOGIN
   ```

Use the reader Secret only in the registry Deployment's pod template.
Leave the service account, Tenants release secrets and Zot reader intact.
A private GHCR pull authorization is separate from authentication to Zot.

## Operator sequence after separate approvals

1. Obtain Registry Operations review of the patch or an equivalent upstream
   implementation. Qualify the exact production image including its extensions
   in isolation, record the digest, and obtain explicit live change approval.
   Never install the fixture binary or enable the account on stock Zot.
2. Confirm one writer, unchanged configuration and a recovery copy under
   operator control. Coordinate the shared registry restart. Use a resource
   version precondition on the ConfigMap and preserve all unrelated data.
   The config uses a subPath mount. Verify the replacement pod's image,
   mounted policy and readiness before provisioning access.
3. Confirm the new name is unused across authentication providers and has no
   inherited privileges. After explicit credential approval, add only this
   htpasswd entry and bind its password exclusively in the Tenants
   `hexalith-release` environment. Confirm no same-name repository or
   organization fallback. Require exactly the main branch, a separate
   reviewer, no self-review and no administrator bypass. Keep the existing
   protection on ordinary releases. Never store credentials in evidence.
4. Verify CiCd delivery, effective permissions, unchanged reader and domain
   access and operator attestation of the active concurrency guarantee.
   Reconcile owner-held provenance with Tenants Release and refresh the
   pull-only check below before requesting build approval.
5. On trouble or completion, with approval revoke the dedicated binding and
   principal, then remove its ACL grant. Retain the immutable-tag guard.
   If a binary rollback is unavoidable, first suspend all API writes and
   preserve the winning digests. Restore the reviewed baseline under change
   control, recheck pulls and keep backfill blocked. Never roll back by
   deleting or retagging an image.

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
