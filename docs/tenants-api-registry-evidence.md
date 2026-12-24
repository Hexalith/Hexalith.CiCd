# Tenants Backlog/8 registry qualification

**2026-12-24, 06:31–06:42 UTC · clearance withheld** for
`registry.hexalith.com/tenants-api:8.2.0`. Live inspection was read-only.
No registry configuration, credentials, hosted workflows or Tenants artifacts
changed. No Tenants build, publication, deployment or bootstrap ran.

## Initial live observations

- Kubernetes showed one ready Zot pod, one desired replica, Recreate strategy
  and a ConfigMap subPath mount. The pod started after the last ConfigMap
  change. Resource version `61004838` and SHA-256 of the raw `config.json`
  `8830803f4ce7a06e2b4b43254c44b8f5f63b3c1b28c974fa9fa186cdbfcd128a`
  matched at both reads. This is control-plane evidence. The mounted file
  was not independently read. Storage has no remote driver configured,
  retention keeps all tags and sync is absent.
- The documented Tenants publisher and legacy publisher both have read,
  create and update on `tenants`, `tenants-api` and their descendants.
  Two administrator entries also permit deletion. The approved pull account
  has only read grants and no admin grant. There is no dedicated ACL entry.
  No Kubernetes Secret or registry password was read.
- [Tenants main](https://github.com/Hexalith/Hexalith.Tenants/commit/8564b69ea154af8a439364dc8231d27570369b6d)
  was protected. [Environment 27510578803](https://github.com/Hexalith/Hexalith.Tenants/settings/environments/27510578803/edit)
  allowed only branch `main`, with one required reviewer, self-review
  prevented and administrator bypass disabled. The configured CiCd profile
  received HTTP 403 listing environment and repository secret names. Actual
  credential bindings and absence of broader fallback secrets remain unverified.
  No credential switch was attempted.
- Backfill runs numbered zero. The latest [hosted pull-only lookup](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/51290846988/attempts/1)
  recorded absence on December 23 at 08:52:46 UTC. No fresh absence claim
  is made. Tenants Release still owes owner-held provenance reconciliation.
- CiCd base `17e799e768d51c58dde637f3d99e0fb4bae194be` matched both hosted
  workflow blobs. Backfill changes from `b4a3f8e7ed407e1ee07db3c6210cb7849fc5f948`
  to local `0730b4533141cb514892d724f501ed0a40e938a1`. Release remains
  `11458a0285efe480589406fde3632eda171293fe`. Both backfill phases use
  Builds v6.23.1 at `77f4b55bf596b7bd2a06cc70bcebb0a0d95b05ba`.

## Initial isolated qualification

The cached production image matched the pod image ID
`ghcr.io/project-zot/zot-linux-amd64@sha256:95a837a0afacf5b7edc0c92493f04beee6891989b8d2fd50a00cf65a1e6d4fd5`.
Its executable reported v2.1.20 at `3b5796d834e8661ea661a5fcc47add8d4405aebf`.
[Authorization](https://github.com/project-zot/zot/blob/3b5796d834e8661ea661a5fcc47add8d4405aebf/pkg/api/authz.go#L699-L725)
classifies the request before the [storage lock](https://github.com/project-zot/zot/blob/3b5796d834e8661ea661a5fcc47add8d4405aebf/pkg/storage/imagestore/imagestore.go#L563-L615).
The [qualification runner](../tools/registry/verify.sh) compared that executable
with patched source using Go 1.26.12, search and metrics, temporary local
storage, synthetic htpasswd entries, the proposed ACL and empty OCI indexes
on loopback. The candidate is a test binary. The full image checks below supersede this first binary test.

| Same new tag, eight distinct overlapping writes | Stock plus ACL | Patched plus ACL |
| --- | --- | --- |
| Dedicated principal only | 8 accepted | 1 accepted, 7 HTTP 409 |
| Dedicated and regular publishers, tag and digest forms | 8 accepted | 1 accepted, 7 HTTP 409 |

The pull account retrieved the winner's exact bytes in both patched cases.
Sequential scope checks passed on both binaries. The dedicated account
could start an upload and create by digest and approved tag. Other tags,
domain, child and unrelated writes, updates and deletion were refused.
The pull account could read and could not write. The candidate refused
replacement by regular, legacy and admin writers, atomic multi-tag conflicts
and deletion by tag or digest. It accepted normal domain and child publication,
a new API version, identical retry and untagged deletion.

| SHA-256 input or result | Digest |
| --- | --- |
| ACL patch | `ae2530788aae9776e19fb20d09c7fc33e41496e8791c63f66b4220ca53f05443` |
| Proposed config, compact sorted JSON | `8609da63015b37b419298d5613a45235f6c463efa93250b5be502833bceefdb8` |
| Zot source patch | `cbb5832373194d7cb5356cacafb6488d1731701990a6cdd2677b5965a541cc00` |
| Local candidate executable | `1aee419e8db05d8c916f48ad3cf390381ccf6690d6c465d9226ab8ac2cea3c19` |
| Qualification stdout | `590ba42cff71f8e6d89ac42221f46a1d948f07b56986064d77141b66f9bfd95e` |

Focused upstream Zot authorization tests passed. CiCd passed 58 renderer,
40 repository input and five pull lookup tests, render parity and actionlint
with the repository configuration. Full online global validation was not run.

## Approved follow-up on December 24 at 10:15–10:22 UTC

The requester approved production qualification and conditional registry and
credential changes in this session. Tenants image operations remain excluded.
**Live activation is blocked.** No new account was created and neither the
Deployment nor the ConfigMap was modified.

CiCd advanced to `689bc2eb9f5d943e46bc2d7859173d8d7aee1a56` and protected
[Tenants main](https://github.com/Hexalith/Hexalith.Tenants/commit/f5c1567052cf990b712c142bdabf527d0322ac18)
now uses Builds v6.23.2 at `7077a301e6156e21f0f5fdf74d9cc3c6e8a2ac73`.
The pinned backfill workflow, publisher and library were unchanged between
Builds versions. The hosted backfill blob `9f425f4621f29d2f166eaaac00fe392a9d0696b8`
still uses ordinary credentials. The new local blob is
`c70321f07763ec0ca47cb8e3c3328113acf9d0b1`. The normal release blob remains
`d2e79ae6d1dbf6e17bd0904c7c3a6391f626b2a1`. All 58 renderer tests, parity and
configured actionlint passed again. No backfill run was dispatched.

### Full image result

The [Dockerfile](../tools/registry/Dockerfile) keeps the deployed amd64 base
and replaces only the Zot executable, with matching extension flags and the
[upstream UI release](https://github.com/project-zot/zui/releases/tag/commit-fbbd359).
The [container checks](../tools/registry/qualify_image.py) ran the exact OCI
image on a private loopback network, with two CPUs, 4 GiB, read-only root,
dropped capabilities, ephemeral storage and the candidate config. A local
OIDC discovery stub replaced the issuer. All session keys, application secrets
and passwords were synthetic. No external provider login or live registry
write was attempted.

The full image passed the scope, pull, admin, deletion and release checks
above. Each concurrent case returned one HTTP 201 and seven HTTP 409 responses,
and the pull account retrieved the accepted bytes. Focused upstream tests
passed with the full extension set. The OCI manifest, configuration, source
patch label and all 18 layer digests were verified. A second build using
the same toolchain and local build cache reproduced the archive checksum
and passed the same container tests. The combined verification log SHA-256
was `28dd33d27bb22046741cd376269267c8c2ca58e0584b25b8715fd13fda3165ed`.

| Asset | SHA-256 |
| --- | --- |
| UI archive | `ebb9d428288480e357a69f8c3e32cdd36219700b9d325143a7e2813070f890c3` |
| Full Zot binary | `0c9d308910860b7f5dfb01681c21d8e5c03e8a8f6c005158eccd4b8e84251640` |
| OCI manifest for Linux amd64 | `6c4cdce3cc11f4ba126fd7fbecbe866623c351fcdf7ff9853f56d3a9410d358b` |
| Local handoff archive `zot-v2.1.20-hexalith-cbb58323.oci.tar` | `f7d2973a66e8a9b1be3e022446edbca99a3ae2858d8aef8843d4855446ce40f4` |

## Personal profile readback on December 24 at 12:19–12:20 UTC

The requester authorized the maintainer profile for this follow-up. GitHub
GET requests used only the command-local personal configuration, with both
token environment variables unset. The session default did not change.
This readback supersedes the earlier credential metadata blocker.

- Protected Tenants main, both hosted workflow blobs and CiCd main still
  match the 10:15 review. The [release environment](https://github.com/Hexalith/Hexalith.Tenants/settings/environments/27510578803/edit)
  permits only branch `main` and requires one independent reviewer.
  Self-review and administrator bypass are disabled. The backfill run count
  remains zero.
- Environment public-key access succeeded. The only two environment secrets
  are the existing registry username and password. The repository has zero
  Actions secrets. The approved pull pair is available at organization scope.
  There is no `HEXALITH_TENANTS_API_BACKFILL_PASSWORD` at any of the three
  scopes. The visible organization inventory also contains the legacy Zot
  pair. The candidate caller references neither the legacy nor ordinary pair.
  GitHub does not expose secret values. No write permission was inferred from
  these reads.
- The Kubernetes htpasswd check counted one record each for the normal
  publisher and approved reader and zero for the candidate. Only counts
  were returned. No password, hash, Secret payload or token was recorded.
  ConfigMap version `61004838` and its raw digest are unchanged. Deployment
  version `61811490` is still running one ready replica of the original
  image. There are no explicit pod image pull secrets.
- The [hosted pull-only lookup](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/51529516426/attempts/1)
  at 06:53:04 UTC confirmed that the tag list omitted 8.2.0 and the manifest
  returned HTTP 404 `MANIFEST_UNKNOWN`. This was an existing run. Its result
  establishes absence only at that time.

### Remaining activation gates

1. **Image hosting remains unresolved.** The personal profile has
   `read:packages` without `write:packages`. It returned no visible Hexalith
   container packages. The verified image remains a local archive pending
   a durable, writable location that the node can pull independently of
   the registry being replaced. No image was uploaded.
2. The Kubernetes server accepted the candidate ConfigMap with the expected
   version in dry-run mode. Keep the existing ACL and credentials until
   the protected image is available. The shared registry uses one Recreate
   replica backed by a single ReadWriteOnce hostpath volume. Confirm the
   trusted digest, maintenance window, provider integration and recovery
   copy before changing the service.
3. After the protected image is active, verify that the candidate name is
   reserved across authentication providers, including the OIDC
   `preferred_username` mapping. Provision the dedicated htpasswd record
   and protected environment password together. Confirm the existing
   publisher and reader still work. No credential has been provisioned.
4. Deliver the new caller through CiCd and verify its hosted blob. Keep
   old runs and the ordinary publisher out of the backfill path. Retain the
   release-owner provenance and fresh pull-only gates before any request
   for Tenants build approval.

### Hosting preflight on December 24 at 12:40 UTC

The personal GitHub CLI authorization prompt closed without a new grant.
A fresh account scope read still showed package read access only. No package
was uploaded or made public. The Deployment and its named service account
have no explicit image pull secret. One Recreate replica currently pulls
upstream Zot from GHCR with `IfNotPresent`. A local Skopeo copy preserved the
qualified manifest digest. That check does not establish a pull from a node
without a cached image.

Keep the registry image independent of the service it runs. Prefer private
Hexalith GHCR with a dedicated reader unless a suitable independent host
is already available. Public distribution requires an explicit visibility
decision. Before replacing the only pod, verify a pull by digest with the
intended cluster identity and confirm recovery access to the prior image.

### Private GHCR rollout attempt on December 24 at 12:41–12:50 UTC

**Decision.** The requester selected private Hexalith GHCR and a separate
cluster reader. [Operator instructions](tenants-api-backfill.md#private-ghcr-hosting)
cover the two interactive steps. No image was published. No credential,
Kubernetes resource or Tenants artifact changed.

- CiCd HEAD `a6f3e0f559acc1987888f54daa5d5d92659be3e6` differs from the
  previous review only in an unrelated gitlink. The handoff archive and
  manifest matched the qualified digests above. Renderer parity, configured
  actionlint, nine hosting tests, 40 repository input tests and five
  pull-only lookup tests passed.
- Kubernetes accepted server-side dry runs of the ConfigMap, the Deployment
  pinned to `ghcr.io/hexalith/zot` at the verified manifest digest with
  `zot-ghcr-pull`, and the disposable pull check. Admission warned about
  the existing registry UID 0. The proposed Deployment retains its current
  storage permissions. The separate non-root version check passed locally
  with UID 65532, all capabilities dropped and a read-only root filesystem.
  A live node pull has not run.
- The personal profile still had package read access only. The local
  Skopeo login for the private publisher timed out without authentication.
  The subsequent organization package listing contained no Zot entry.
  Resume at the interactive publisher step with the qualified archive.
- The requested login is a GitHub user but was absent from the organization
  member listing, and the active organization administrator could not
  confirm membership. The local CiCd profile resolves to the same personal
  account as the maintainer. Neither is verified as a dedicated machine
  reader. No invitation or package grant was issued. Establish ownership
  of a separate non-admin organization member before proceeding. The
  reader check stopped before login or Secret creation.
- The namespace still has no `zot-ghcr-pull` Secret. Rechecks found one
  ready original pod, Deployment version `61811490` and ConfigMap version
  `61004838` with its original digest. Keep the current service in place
  until the private package and its pull from the target node are verified.

### Retirement of `6c4cdce3…` and create-only correction on December 24

**Retired candidate.** OCI manifest
`sha256:6c4cdce3cc11f4ba126fd7fbecbe866623c351fcdf7ff9853f56d3a9410d358b`
(archive `f7d2973a66e8a9b1be3e022446edbca99a3ae2858d8aef8843d4855446ce40f4`) is
retired. Its base patch allowed same-digest retries for all writers, so
overlapping identical backfill writes could both succeed before Zot
authorization observed the winning tag. Leave any existing copy untouched;
do not import, upload or deploy it.

- [create-only.patch](../tools/registry/create-only.patch) restricts
  same-digest retries inside Zot's storage lock to authenticated non-backfill
  writers. Combined with [zot-v2.1.20.patch](../tools/registry/zot-v2.1.20.patch),
  it keeps ordinary identical release retries intact while refusing overlapping
  identical backfill writes with HTTP 409.
- [Dockerfile](../tools/registry/Dockerfile), [verify.sh](../tools/registry/verify.sh)
  and [host.py](../tools/registry/host.py) now pin build identity
  `v2.1.20-hexalith.a74b2264` and proposed tag
  `ghcr.io/hexalith/zot:2.1.20-hexalith.2`. [host.py](../tools/registry/host.py)
  refuses `--check`, `--publish` and `--reader` before any external call while
  the retired digest remains pinned, requires a valid private `TMPDIR` before
  login, and checks that the disposable pull probe ran on the ready registry
  node.
- The hardcoded `tools/registry/deployment.json` was replaced by
  [deployment.json.j2](../tools/registry/deployment.json.j2) with seven
  resource/image preconditions and placeholder `[[ qualified_manifest_sha256 ]]`.
- The CiCd caller candidate at `20619ada` renders
  [container-backfill.yml](../rendered/Hexalith.Tenants/.github/workflows/container-backfill.yml)
  as Git blob `5b0d78db523331a3fcb5b086652fd23c57e95151` (superseding
  `c70321f0…`), enforcing `github.ref_protected`, `github.run_attempt == '1'`,
  empty artifact inputs for `build`, non-empty artifact inputs for `publish`,
  no publication credentials in `build`, hardcoded
  `registry-username: hexalith-tenants-api-backfill`, and
  `HEXALITH_TENANTS_API_BACKFILL_PASSWORD` only in `publish` under
  `environment: hexalith-release`. Ordinary
  [release.yml](../rendered/Hexalith.Tenants/.github/workflows/release.yml)
  remains unchanged (`d2e79ae6d1dbf6e17bd0904c7c3a6391f626b2a1`).

| Artifact | Digest |
| --- | --- |
| `tools/registry/create-only.patch` (SHA-256) | `1d4cf580b19adbbca16af727dfd02d0d472c4f4066e865d88bc18b20009bf2d7` |
| Combined patch `zot-v2.1.20.patch` + `create-only.patch` (SHA-256) | `a74b2264ac06872d70c49e1b3a2339e8d148821c3a9feb47c2be8513d995c743` |
| `rendered/Hexalith.Tenants/.github/workflows/container-backfill.yml` (Git blob) | `5b0d78db523331a3fcb5b086652fd23c57e95151` |
| `rendered/Hexalith.Tenants/.github/workflows/release.yml` (Git blob) | `d2e79ae6d1dbf6e17bd0904c7c3a6391f626b2a1` |

Isolated verification passed offline with no live registry, cluster or image
operations: 58 renderer tests (`tools/tests/test_render.py`), 17 registry host
and protection tests (`tools/tests/test_registry_host.py`, verified with
`TMPDIR` unset), five pull-only lookup tests
(`tools/tests/test_check_tenants_api_tag.py`), render parity
(`tools/render.py --check`), and App workflow inventory
(`tools/check_app_inventory.py`). Full Go/OCI image qualification
(`tools/registry/verify.sh --image`) was not run; it requires explicit build
approval and a Linux amd64 host with Go 1.26.12. Note also a separate
pre-existing failure in `tools/tests/test_repository_inputs.py` caused by
`.agents/skills/bmad/scripts/setup.py:2998` from commit `0bda66c1`, which must
be resolved before pushing to CiCd `main`.

### Repeat the qualification

Use Linux amd64, Go 1.26.12, Docker with Buildx OCI export, Python 3 with
bcrypt and jsonpatch, curl, patch, and read access to the reviewed ConfigMap.
The client image must be available locally as
`python@sha256:4766d8b510c428e595d74b9cc5bbb2fae8e26316fffb4adc89908d79aacd58a2`.
For container-free binary-only replay (builds from pinned Zot/ZUI sources
with a synthetic ACL and no containers), run
`run-with-temp bash tools/registry/verify.sh --binary-only <retired-archive>`
from CiCd. After explicit approval to qualify a replacement OCI image, run
`kubectl -n registry-distribution get configmap distribution-registry-config -o json | run-with-temp bash tools/registry/verify.sh --image`
from CiCd. Input drift stops qualification. See the [operator sequence](tenants-api-backfill.md#operator-sequence-after-separate-approvals).
