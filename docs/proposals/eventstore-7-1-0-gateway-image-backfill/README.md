# EventStore 7.1.0 Gateway Image Backfill Proposal

## Status

Proposal only. No CiCd workflow, module registration, rendered output, registry
ACL, secret, tag, release, or GitHub issue comment has been modified.

## Findings: Why No Supported Backfill Path Exists Today

Inspection of `Hexalith.CiCd` (`81f60d66`, pinned to `Hexalith.Builds`
`v6.20.1` / `53b8ac80c4`), `Hexalith/Hexalith.EventStore` (`main` and
`dd6675c3b4fb612bd29273fde91205a95ca1d435`), original release run
[`49654755024`](https://github.com/Hexalith/Hexalith.EventStore/actions/runs/49654755024),
and published GitHub Release `v7.1.0` (`id: 483981421`) confirms that CiCd does
not currently support an exact-source container image backfill for an
already-published immutable release:

1. **No backfill workflow or action exists.**
   - Neither `Hexalith.CiCd` (`.github/workflows/`) nor `Hexalith.Builds`
     `v6.20.1` (`.github/workflows/release.yml`, `Github/lib/release_*.py`)
     contains a container-only backfill path.
   - `docs/nightly.md` forbids Nightly from rebuilding or republishing packages
     or images.
   - `Hexalith.Builds` `release_draft.py` / `release_publish.py` only support
     publishing a strict successor version above `last-tag` or completing an
     unpublished bot draft (`draft: true`). Release `v7.1.0` is already
     published and immutable (`draft: false`, `immutable: true`,
     `refs/tags/v7.1.0` -> `dd6675c3b4fb612bd29273fde91205a95ca1d435`), with 14
     NuGet packages recorded in `hexalith-package-publication.v1.json` (asset
     `887534791`, `sha256:4ba002e9e12dc08d1047d36106b6cb1f1fd86aa0851490dc21af7dddc2d8eebb`),
     original release artifact `16938276663`
     (`sha256:c58d20013024fcdb20cee8990d9194ea88fba52edbbd23cb929a8dc37141761b`),
     and an empty `hexalith-release-containers:` trailer.
   - `Github/lib/memories_release.py` (`recover-partial-release.yml`) is
     repository-scoped to `Hexalith/Hexalith.Memories` and only replays an
     existing draft artifact.

2. **Three distinct root causes prevented container publication in run `49654755024`.**
   - **Container discovery property mismatch (EventStore source at `dd6675c3` and
     current `main`):** `setup/Hexalith.EventStore.yml` has `registry: false`,
     which only controls pull-only `docker login registry.hexalith.com` during
     CI preparation (`ci_environment.py`; compare `setup/Hexalith.Folders.yml`,
     which also omits `registry: true` yet published 3 images in `v2.7.0`). The
     actual reason run `49654755024` produced zero container archives is that
     `Hexalith.Builds` `Github/lib/release_build.py` (`discover_projects`)
     selects containers via `<HexalithPublishContainer>true</HexalithPublishContainer>`,
     whereas `src/Hexalith.EventStore/Hexalith.EventStore.csproj` at `dd6675c3`
     (and current `main`) sets only `<EnableContainer>true</EnableContainer>`
     and `<ContainerRepository>eventstore</ContainerRepository>`. (EventStore
     `v6.0.0` published `eventstore` only because its pre-adoption `release.yml`
     hardcoded `HEXALITH_CONTAINER_PROJECTS=src/Hexalith.EventStore/Hexalith.EventStore.csproj|eventstore`.)
   - **EventStore provenance MSBuild gate at `dd6675c3`:**
     `Directory.Build.targets` lines 84–107 (`ValidateContainerProvenanceInputs`)
     fail `_PublishSingleContainer` / `_PublishMultiArchContainers` unless
     `ContainerProvenanceSourceSha`, `ContainerProvenanceReleaseVersion`, and
     `ContainerProvenanceCreated` are supplied. In `Hexalith.Builds` `v6.20.1`,
     `release_build.py` passes `ContainerProvenanceSourceSha` and
     `ContainerProvenanceReleaseVersion` only when `memories=True`.
   - **Missing registry push credentials in EventStore `hexalith-release`:**
     In run `49654755024` job `publish` (`152971993115`), both
     `REGISTRY_USERNAME` and `REGISTRY_PASSWORD` were empty (unmasked blanks),
     and `https://registry.hexalith.com/v2/eventstore/manifests/7.1.0` returns
     `HTTP 401` (`Basic realm="zot-distribution"`).

## Target Release Identity (Preserved Unchanged)

| Field | Exact Value |
| --- | --- |
| Repository | `Hexalith/Hexalith.EventStore` |
| Publication owner | Jérôme Piquot (`jpiquot`) |
| Existing immutable release | `v7.1.0` (release ID `483981421`, tag `refs/tags/v7.1.0`, `immutable: true`) |
| Exact source commit | `dd6675c3b4fb612bd29273fde91205a95ca1d435` |
| Original package-only release run | `49654755024` (artifact `16938276663`, 14 NuGet packages — untouched) |
| Target project | `src/Hexalith.EventStore/Hexalith.EventStore.csproj` |
| Target OCI repository and tag | `registry.hexalith.com/eventstore:7.1.0` |
| Target platform | `linux/amd64` (`linux-x64`) |

## Smallest Reviewable Change Proposal

Keep the change minimal, split across the existing `Hexalith.Builds` /
`Hexalith.CiCd` ownership boundary, and preserve every AD-11 / AD-17 / AD-21
trust boundary (unprivileged build without secrets, protected `hexalith-release`
publisher reading only an authenticated artifact, no tag/release/NuGet writes,
pinned Skopeo copy with preflight conflict check and post-push digest/blob
verification).

### 1. `Hexalith.Builds` (released as next immutable `v6.20.x` patch)

Add one reusable workflow `.github/workflows/container-backfill.yml` plus one
thin Python entrypoint `Github/lib/container_backfill.py` reusing existing
`release_build.py` (`release_flags`, `publish_archives`), `oci_archive.py`
(`combine_archives`, `inspect_archive`), `oci_publish.py` (`Registry`,
`publish`), and `release_state.py` (`Git`, `ReleaseApi`):

- **Inputs (strictly validated):** `version` (`7.1.0`), `sha`
  (`dd6675c3b4fb612bd29273fde91205a95ca1d435`), `project`
  (`src/Hexalith.EventStore/Hexalith.EventStore.csproj`),
  `container-repository` (`eventstore`), `runtimes` (`linux-x64`).
- **Job 1 — `build` (`ubuntu-latest`, `permissions: { contents: read }`, no
  environment, no registry/NuGet secrets):**
  1. Verifies via GitHub API and Git objects that `refs/tags/v<version>` peels
     to exact `<sha>`, `<sha>` is an ancestor of `refs/heads/main`, and the
     live GitHub Release for `v<version>` is `draft: false`, `immutable: true`,
     `author.login == "github-actions[bot]"`, `target_commitish == <sha>`, and
     contains `hexalith-release-containers:` empty (refusing to backfill a
     release that already recorded container images).
  2. Checks out exact `<sha>` and initializes its pinned direct submodules
     (`submodule.recurse=false`).
  3. Evaluates the single named project (`project`) using `release_flags` plus
     `-p:ContainerProvenanceSourceSha=<sha>`,
     `-p:ContainerProvenanceReleaseVersion=<version>`,
     `-p:ContainerProvenanceCreated=<single-utc-second>`, and
     `-p:ContainerRegistry=`; verifies `EnableContainer == true`,
     `ContainerRepository == <container-repository>`, and `IsTestProject != true`.
  4. Runs audited `dotnet restore` + `dotnet build` (same `NuGetAudit=true`,
     `NuGetAuditMode=all`, `NuGetAuditLevel=low`,
     `-warnaserror:NU1900;NU1903;NU1904;NU1905`, `UseHexalithProjectReferences=false`),
     publishes only the requested RID (`linux-x64`) with `publish_archives`,
     validates the assembled OCI archive via `inspect_archive` (verifying
     `org.opencontainers.image.revision == <sha>`,
     `org.opencontainers.image.version == <version>`,
     `org.opencontainers.image.source == https://github.com/Hexalith/Hexalith.EventStore`,
     and platform `linux/amd64`), and uploads a single
     `hexalith-container-backfill` artifact with its SHA-256 digest and root/child
     OCI digests as job outputs.
- **Job 2 — `publish` (caller job in `environment: hexalith-release`,
  `permissions: { actions: read }`, no checkout, no `contents: write`, no OIDC):**
  1. Invokes a pinned composite action `Hexalith/Hexalith.Builds/Github/publish-container-backfill@v6.20.x`
     with the artifact ID/digest, `version`, `sha`, `container-repository`,
     `runtimes`, and `secrets.HEXALITH_REGISTRY_USERNAME` /
     `secrets.HEXALITH_REGISTRY_PASSWORD`.
  2. Authenticates the producing run (`head_branch == main`, `event == workflow_dispatch`,
     caller workflow `.github/workflows/container-backfill.yml`), verifies the
     artifact metadata and SHA-256 digest, and re-runs `inspect_archive` on the
     downloaded tar bytes.
  3. Runs `oci_publish.publish()`: preflights `registry.hexalith.com/v2/eventstore/manifests/7.1.0`
     (fails closed on any digest conflict), pushes via pinned Skopeo `1.22.3`
     (`--all --preserve-digests`), and runs `Registry.verify()` across the root
     index, `linux/amd64` child manifest, config, and every layer blob.
  4. Writes a `hexalith-container-backfill-outcome` artifact and Actions step
     summary containing the exact immutable image digest
     (`registry.hexalith.com/eventstore@sha256:...`), `linux/amd64` manifest
     digest, `sourceRevision: dd6675c3b4fb612bd29273fde91205a95ca1d435`, and
     zero modifications to tags, GitHub Release `483981421`, or NuGet.

### 2. `Hexalith.CiCd` (delivered caller for `Hexalith.EventStore`)

1. Bump `builds-version` to the released immutable `Hexalith.Builds` `v6.20.x`
   tag.
2. Add an opt-in `containerBackfill: true` boolean (default `false`) in the
   Builds `hexalith.ci.v1` schema and `templates/.github/workflows/container-backfill.yml.j2`
   (rendered only when `containerBackfill: true`), and enable it in
   `setup/Hexalith.EventStore.yml` (or remove the flag once the one-time
   backfill completes).
   - No `deliver.yml`, `nightly.yml`, or `tools/app-workflow-policy.json`
     changes are required because `container-backfill.yml` is a manual
     `workflow_dispatch` caller in EventStore that uses no CiCd App token.
3. Re-render `rendered/` with `tools/render.py`, run `tools/check_global.py`
   and `tools/validate.py`, merge via PR, and let `deliver.yml` deliver
   `.github/workflows/container-backfill.yml` to `Hexalith/Hexalith.EventStore`
   `main`.

### 3. Zot Registry ACL and `hexalith-release` Environment Secrets

Before dispatching the backfill workflow on `Hexalith/Hexalith.EventStore`:

1. Confirm or provision the scoped Zot push identity in `registry-distribution`
   (`distribution-registry-config` and `distribution-registry-htpasswd`) with
   `read`, `create`, `update` (no `delete`) scoped to `eventstore` (matching the
   AD-21 pattern used for `hexalith-mcpcli-publish` and other adopted modules).
2. Populate `HEXALITH_REGISTRY_USERNAME` and `HEXALITH_REGISTRY_PASSWORD` in
   `Hexalith/Hexalith.EventStore` environment `hexalith-release`.
3. Verify readback against `registry.hexalith.com/v2/eventstore/manifests/7.1.0`
   returns `HTTP 404` before dispatch.

### 4. Recommended Follow-Up (Preventing Recurrence on Future EventStore Releases)

Separate from the `7.1.0` backfill, so future `v7.1.1+` / `v7.2.0+` releases
automatically build and publish the Gateway image through normal `release.yml`:

- In `Hexalith.EventStore` `main`: add
  `<HexalithPublishContainer>true</HexalithPublishContainer>` to
  `src/Hexalith.EventStore/Hexalith.EventStore.csproj` (and set
  `ContainerRuntimeIdentifiers` if multi-arch is desired, or keep default
  `linux-x64`).
- In `Hexalith.Builds` `Github/lib/release_build.py` (or EventStore
  `Directory.Build.targets`): pass `ContainerProvenanceSourceSha` and
  `ContainerProvenanceReleaseVersion` in `release_flags` (or default them to
  `SourceRevisionId` / `PackageVersion` in EventStore) so
  `ValidateContainerProvenanceInputs` passes during standard `release_build.py`.

## Approvals Needed Before Publication

1. **Architecture & CiCd/Builds change approval (Jérôme Piquot):**
   - Approve adding the exact-source container backfill workflow/action in
     `Hexalith.Builds` (`v6.20.x`) and delivering the opt-in
     `container-backfill.yml` caller to `Hexalith.EventStore` via `Hexalith.CiCd`
     (versus cutting a new `v7.1.1` / `v7.2.0` release after enabling
     `HexalithPublishContainer`).
   - Confirm whether `registry.hexalith.com/eventstore:7.1.0` should contain
     only `linux/amd64` (as requested to unblock Folders 5.13) or dual-arch
     `linux/amd64` + `linux/arm64`.
2. **Zot & GitHub environment credential provisioning approval (Jérôme Piquot,
   interactive maintainer session):**
   - Authorize provisioning/confirming the scoped `eventstore` Zot push account
     and setting `HEXALITH_REGISTRY_USERNAME` / `HEXALITH_REGISTRY_PASSWORD` in
     `Hexalith/Hexalith.EventStore` environment `hexalith-release` (requires
     the maintainer's interactive `gh` / `kubectl` profile per AD-7 / AD-21).
3. **Dispatch & issue-posting approval (Jérôme Piquot as publication owner):**
   - Authorize dispatching `.github/workflows/container-backfill.yml` on
     `Hexalith/Hexalith.EventStore` `main` with `version=7.1.0`,
     `sha=dd6675c3b4fb612bd29273fde91205a95ca1d435`,
     `project=src/Hexalith.EventStore/Hexalith.EventStore.csproj`,
     `container-repository=eventstore`, `runtimes=linux-x64`, verifying the
     published digest and OCI `org.opencontainers.image.revision` label, and
     posting the publication run URL and immutable
     `registry.hexalith.com/eventstore@sha256:...` reference to
     `Hexalith/Hexalith.EventStore#455`.
