# Tenants API 8.2.0 registry evidence

**2026-12-24 UTC. Clearance withheld.** No Tenants build, publication,
deployment or bootstrap took place. The approved self-hosted registry
approach uses a preloaded server and verified independent OCI archives.
See the [activation sequence](tenants-api-backfill.md).

## Live baseline

- Deployment version 61811490 ran one ready stock v2.1.20 replica with
  Recreate on node1. ConfigMap version 61004838 retained raw config.json
  SHA-256 `8830803f4ce7a06e2b4b43254c44b8f5f63b3c1b28c974fa9fa186cdbfcd128a`.
  The existing publisher and legacy identity can read, create and update
  both the domain and API repositories and descendants. The pull-only
  identity has only read permissions and no admin grant. The dedicated
  identity has no ACL or htpasswd record.
- At 13:39 the authenticated API manifest lookup returned 404 MANIFEST_UNKNOWN.
  The original tenants:8.2.0 digest remained
  `sha256:746dccadbb1897798b7b51f8e899827bceed1b455a35c4f7418dbc304941a182`.
  The [hosted pull-only check](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/51584154792/job/159433276906)
  established absence at 12:23. Recheck before clearance.
- At 13:47 the hosted caller blob was still
  `9f425f4621f29d2f166eaaac00fe392a9d0696b8`. It selects the ordinary publisher.
  Candidate blob `5b0d78db523331a3fcb5b086652fd23c57e95151` selects the dedicated
  identity only for publication. Both phases pin Builds
  `7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73`.
  The [release environment](https://github.com/Hexalith/Hexalith.Tenants/settings/environments/27510578803/edit)
  permits only branch main with independent approval and no admin bypass.
  The ordinary release workflow is unchanged.

## Tested server

[Zot authorization](https://zotregistry.dev/v2.1.19/articles/immutable-tags/)
alone accepted all eight overlapping writes in each control. The original
guard accepted eight identical backfill writes, so digest
`sha256:6c4cdce3cc11f4ba126fd7fbecbe866623c351fcdf7ff9853f56d3a9410d358b`
is retired. Never deploy that candidate.

The corrected Linux amd64 image used stock commit
`3b5796d834e8661ea661a5fcc47add8d4405aebf`, matching extensions and Go 1.26.12.
The full image with the proposed configuration passed isolated tests with
synthetic users, an OIDC discovery stub and empty OCI indexes. No live
registry data or credentials entered those tests.

| Eight overlapping writes | Corrected server | Reader result |
| --- | --- | --- |
| Dedicated, different content | 1 accepted, 7 HTTP 409 | Winner unchanged |
| Mixed ordinary, dedicated, legacy and admin | 1 accepted, 7 HTTP 409 | Winner unchanged |
| Dedicated, identical content | 1 accepted, 7 HTTP 409 | Winner unchanged |

Sequential tests rejected alias conflicts, tag and digest deletion,
out-of-scope writes and reader writes. They accepted new versions,
identical ordinary retries, untagged cleanup and domain and child publication.
Upstream authorization tests and a second offline archive replay passed.

| Object | SHA-256 |
| --- | --- |
| Both patches in application order | `a74b2264ac06872d70c49e1b3a2339e8d148821c3a9feb47c2be8513d995c743` |
| Executable | `c7cd988a0ca8774a17038181647c5701a1f7ef8a53a200bac0ef544c3fc202bf` |
| OCI manifest | `be2be1bc574f9ce443c39890bdd5db6d07d01f3a01ac0db5eb3d0a981a3be8cf` |
| Recovery archive | `078be025a439fed285a78af48fdb952e4b82abd32185f0cbd22da26cd0317314` |
| Stock recovery archive | `620486edea6e2080391ab51ce07f9623741051531527e7c17bef23ac5f2c4916` |
| Compact sorted candidate config | `8609da63015b37b419298d5613a45235f6c463efa93250b5be502833bceefdb8` |

At 13:37 the authorized Zot server upload to
`registry.hexalith.com/infrastructure/zot:2.1.20-hexalith.2` and full
download preserved the manifest digest. Both transfer output hashes were
`5a22d34342f765a816d81322201642d52d3679616eafd5317eec130091fb28cb`.
Both archives verified on the operator workstation and node1. At 13:38,
after import into containerd, the corrected build and rollback image
started twice with pull policy Never. All probes were removed. Both proposed
patches passed Kubernetes server dry runs. Admission flagged the existing
UID 0. No new pull secret is required.

## Outstanding controls

The combination of OIDC preferred_username, API keys and local passwords
requires checking the effective username mapping and any retained identities.
Do not enable a name shared by another login. The [OpenID specification](https://openid.net/specs/openid-connect-core-1_0.html#ClaimStability)
does not guarantee username uniqueness.

The registry uses one local 20 GiB OpenEBS volume. The available Velero
schedule covers Forgejo. No matching registry volume backup was found.
Verify data recovery before the restart. Archive checks cover server images
only. Reconcile the live change in the owning deployment source, confirm
the mounted configuration after restart, then verify dedicated provisioning
and protected caller delivery before granting clearance.
