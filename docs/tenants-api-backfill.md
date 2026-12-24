# Tenants API 8.2.0 image recovery

The Tenants caller supports one additional image, `registry.hexalith.com/tenants-api:8.2.0`
for Linux amd64. The [immutable release](https://github.com/Hexalith/Hexalith.Tenants/releases/tag/v8.2.0)
and its five packages and domain image must be preserved. The
[Option B1 verifier](verify-option-b1.md) does not approve the reader.

## Registry clearance is pending

**Withhold build and publication clearance.** No production action is authorized by
this packet. Obtain a separate explicit decision before each upload, credential
or access change, deployment, delivery and Tenants operation. Never test a
write against the production target. See the [redacted qualification record](tenants-api-registry-evidence.md).
Enrollment is already enabled. Before either dispatch, verify that the
delivered caller on protected Tenants main pins the same reviewed Builds
commit for both phases and matches the [rendered workflow](../rendered/Hexalith.Tenants/.github/workflows/container-backfill.yml).
Existing deliveries still use the ordinary publisher until the new caller lands.
Withhold approval for those deliveries and their reruns.
The new caller accepts only [first attempts on protected
main](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts#github-context).
A mismatched phase or artifact field set can skip both jobs. Check that the
intended job actually ran and produced the required evidence.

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
for the OCI graph and just one tag, `8.2.0`. The ACL cannot authenticate an
archive or restrict untagged bytes to one graph. The reviewed Builds action
checks the run, archive, project, dependencies and graph. Keep the principal
short-lived and withhold the password from all other jobs.

[Zot authorization](https://zotregistry.dev/v2.1.19/articles/immutable-tags/)
alone failed the overlapping write test. Apply the [base guard](../tools/registry/zot-v2.1.20.patch)
and [create-only correction](../tools/registry/create-only.patch) in order
to pinned Zot source in isolation. The combined guard checks the current index inside Zot's storage lock before a tag can change.
It protects **all tags in the exact API repository**, including against
ordinary, legacy and administrator writes. It allows identical release retries
and new tags. The dedicated account cannot retry even identical bytes
once a tag exists. Deletion by tag or digest cannot free a tagged manifest.
Untagged cleanup, nested repositories and `tenants` retain their existing behavior.
This relies on one Zot writer with local storage, keep-all retention and no
external index writers. Requalify if those conditions change. A metadata
failure after index commit can leave a protected tag in place. Stop and
reconcile by digest instead of deleting it or retrying publication.

## Registry server hosting decision

**Hold both rollout paths.** The previous server image `6c4cdce3…`
accepted overlapping identical backfill writes. The [evidence](tenants-api-registry-evidence.md)
retires that digest. Leave any existing copy untouched. A new server image
requires explicit build approval, full isolated qualification, an unused
tag, and separate approval for hosting. This is independent of the Tenants
application image.

| Option | How recovery works | Benefit | Cost and open checks |
| --- | --- | --- | --- |
| Private Hexalith GHCR | A dedicated package reader pulls the pinned server digest even while Zot is unavailable. | A replacement node can start without a manual import. This matches the story. | A Hexalith owner must verify package inventory, reserve first use, approve a separate reader and own rotation. GHCR access is required at recovery time. |
| Self-hosted Zot plus offline recovery | Store the server in Zot. Before restart, import verified server and rollback archives into the node runtime and prove both start with pulls disabled. Repeat on an empty replacement node with Zot offline. | Reuses the existing registry and avoids a new package credential if operators import offline. | Zot cannot serve its own image during an outage. A cache miss requires an authorized node operator and independent, off-workstation archives. The separate operator record reports a failed pull. This changes the story's hosting decision. |
| Defer hosting to Registry Operations | Keep stock running with no backfill access while an owner supplies an existing independent host or recovery procedure. | No immediate infrastructure or credential change. | The blocker remains until an owner proves a digest-pinned cold start and rollback. No such alternative is verified. |

**Recommend private GHCR** for the single-writer service. It removes the
dependency on a running Zot instance during recovery. Retain separately
stored recovery archives and test them. If ownership or access cannot be
verified, keep the current service in place. Do not treat cached layers or
two copies on one workstation as recovery proof.

## Private GHCR hosting

1. After approval to qualify a replacement, test the exact full server image
   with the production extensions and the reviewed policy in isolation. Record
   the new archive, manifest, executable and combined patch hashes. Review
   new pins in the [hosting helper](../tools/registry/host.py) and substitute
   only the verified lowercase 64-hex manifest hash in the [Deployment
   template](../tools/registry/deployment.json.j2). The helper currently stops
   before any external call. The proposed tag is
   `ghcr.io/hexalith/zot:2.1.20-hexalith.2`.
2. Before upload, obtain owner confirmation of private visibility, exclusive
   package creation, a non-admin reader and a rotation contact. Stop on
   incomplete inventory, drift or conflict. Use only a separately authorized
   interactive profile for the helper's preflight. Never switch profiles to
   resolve a refusal. Its package check cannot serialize writers.
3. Only with explicit upload approval, use the helper with a short-lived
   package-only writer and digest preservation. Check private visibility and
   downloaded bytes, then revoke the writer. Reconcile interruptions before
   any retry. Keep credentials out of arguments, logs and evidence.
4. Obtain separate approvals for the reader grant, Secret creation and probe
   before using the combined reader step. Grant Read on this package only and
   use a separate `read:packages` token. Create `zot-ghcr-pull` once in
   `registry-distribution`. Use it only on the registry pod template. Leave
   the service account, Tenants release secrets and Zot reader intact.
   Verify the disposable, volume-free `Always` probe on the actual registry
   node and prove recovery from an empty cache separately. Reconcile a
   partial Secret on failure and leave the Deployment untouched.

## Operator sequence after separate approvals

1. Registry Operations must match the newly qualified image
   and patch to the reviewed artifacts. Confirm private hosting, a target node
   pull and separate empty-cache recovery before scheduling any restart.
   Reserve the new name across htpasswd, OIDC `preferred_username` and inherited
   roles. Confirm provider compatibility. Drain writes and take restorable
   copies of data, policy, authentication bindings and Deployment. Confirm
   rollback image access, one local writer, keep-all retention and no sync.
2. Review the [Deployment JSON Patch](../tools/registry/deployment.json.j2)
   against `registry-distribution/distribution-registry` at resource version
   `61811490`. Confirm the namespace UID with the hosting helper and verify
   the pod has no existing pull secrets. Stop and re-review any drift.
   Change only the image and pod pull secret, retaining Recreate. Keep the
   baseline ACL and credentials until the new running digest, readiness,
   OIDC and existing pulls are verified.
   Then review the [ACL delta](../tools/registry/tenants-api.json) against the
   decoded `data["config.json"]` of `distribution-registry-config`. Require
   resource version `61004838` on the write and verify both [configuration
   hashes](tenants-api-registry-evidence.md#initial-isolated-qualification).
   Preserve unrelated data. Replace the pod for the subPath mount under
   change control. Verify the mounted policy, image ID, readiness and existing
   paths again before granting access. Never enable the principal on stock Zot.
3. Confirm the new name is unused across authentication providers and has no
   inherited privileges. After explicit credential approval, add only this
   htpasswd entry and bind its password exclusively in the Tenants
   `hexalith-release` environment. Confirm no same-name repository or
   organization fallback. Require exactly the main branch, a separate
   reviewer, no self-review and no administrator bypass. Keep the existing
   [environment protection](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)
   on ordinary releases. Never store credentials in evidence.
4. Require passing full CiCd validation before controlled delivery. Compare
   both hosted workflows with the reviewed blobs. Record the protected main
   SHA and green CI, UTC time, independent reviewer and approval links.
   Require Registry Operations to bind the active image, mounted policy,
   writer count and effective grants to the isolated results. Confirm
   unchanged reader and ordinary publisher access. Retain the December 24
   owner confirmation and check for new provenance. Refresh the pull-only
   check below immediately before requesting build approval.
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
