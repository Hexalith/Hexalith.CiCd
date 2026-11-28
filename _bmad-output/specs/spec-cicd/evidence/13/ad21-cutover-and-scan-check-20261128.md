# Story 13 AD-21 Legacy Zot Cutover, Hosted CI and Scan Check, 2026-11-28

## 1. AD-21 legacy Zot cleanup and authenticated readback

All Kubernetes and GitHub administrative reads and updates executed under the
command-local maintainer profile (`jpiquot`, GitHub ID `6775094`, `GH_TOKEN`
and `GITHUB_TOKEN` unset) and cluster context `jpiquot@local`, namespace
`registry-distribution`. No secret values were printed or persisted locally.

### Confirmed remaining legacy Zot consumers

Live workflow and manifest readbacks confirmed all four repositories selected on
organization Actions secrets `HEXALITH_ZOT_USERNAME` and `HEXALITH_ZOT_API_KEY`
still depend on the pair for container publishing, with zero active `release.yml`
or `recover-partial-release.yml` runs during cutover:

| Consumer | Live `main` | Declared Zot repositories |
| --- | --- | --- |
| `Hexalith.EventStore` | `821b779d69149123a01ecc5032f6eb53a066f2c2` | `eventstore` |
| `Hexalith.Memories` | `860a9622559a7fdaac2838250cc504b9cc39303c` | `memories`, `memories-mcp`, `memories-access-telemetry`, `memories-access-telemetry-clock`, `memories-domain-service` |
| `Hexalith.Parties` | `11f8a6cba608ef79a5c8fe96c789c3fe6ab66b05` | `parties`, `parties-mcp`, `parties-ui` |
| `Hexalith.Tenants` | `b5cce6f814e692f41c7c91ff6adbe6626d19fb38` | `tenants`, `tenants-api` |

### Scoped replacement qualification and rollout

Added non-administrator htpasswd identity `hexalith-legacy-publish` (bcrypt cost
12, generated in memory) to `Secret/distribution-registry-htpasswd` (all 14
prior rows preserved byte-for-byte; RV `51624338` -> `52580666`) and updated
`ConfigMap/distribution-registry-config` (RV `51624342` -> `52580667`):

- `hexalith-legacy-publish` granted `["read"]` on `**` and
  `["read", "create", "update"]` exclusively on the 11 consumer repositories and
  their `/**` patterns (22 patterns total).
- `adminPolicy` remains `["jpiquot", "jpiquot@itaneo.com"]` only.
- `works` and `works/**` remain unchanged: `hexalith-works-publish` retains
  `["read", "create", "update"]` (non-admin), and `hexalith-legacy-publish` has
  no grant on `works` or `works/**`.
- `Deployment/distribution-registry` rolled out cleanly to RV `52580782`,
  generation `28`, `readyReplicas: 1`.
- Post-cutover `config.json` SHA-256:
  `c3ae1f4da8fbe2f956f0217aa7cf950a81b30674a54fd3a1f7cbf6a8af9534c8`.
- Post-cutover canonical `accessControl` SHA-256:
  `36efc76666756ab917ac87812a11ea39cd3709733dd00f25896248c923812ac5`.

Live registry qualification probes for `hexalith-legacy-publish` before secret
rotation (10/10 passed):

| Method | Endpoint | HTTP status | Expected |
| --- | --- | ---: | ---: |
| `GET` | `/v2/` | `200` | `200` |
| `GET` | `/v2/eventstore/tags/list` | `200` | `200` |
| `GET` | `/v2/memories/tags/list` | `200` | `200` |
| `GET` | `/v2/parties/tags/list` | `200` | `200` |
| `GET` | `/v2/tenants/tags/list` | `200` | `200` |
| `GET` | `/v2/tenants-api/tags/list` | `200` | `200` |
| `POST` | `/v2/works/blobs/uploads/` | `403` | `403` |
| `POST` | `/v2/works/sub/blobs/uploads/` | `403` | `403` |
| `POST` | `/v2/commons/blobs/uploads/` | `403` | `403` |
| `POST` | `/v2/story-13-unrelated/blobs/uploads/` | `403` | `403` |

### Organization secret rotation and legacy Zot API key retirement

- Updated organization Actions secrets `HEXALITH_ZOT_USERNAME`
  (`updated_at: 2026-11-28T14:34:44Z`) and `HEXALITH_ZOT_API_KEY`
  (`updated_at: 2026-11-28T14:34:45Z`) to `hexalith-legacy-publish`, preserving
  exact `visibility: selected` membership
  `['Hexalith.EventStore', 'Hexalith.Memories', 'Hexalith.Parties', 'Hexalith.Tenants']`.
- Retired shared legacy Zot API key `099585e7-fd9e-4aac-9042-56426c1add7b`
  (`Github Actions Hexalith`):
  - `DELETE https://registry.hexalith.com/zot/auth/apikey?id=099585e7-fd9e-4aac-9042-56426c1add7b`
    -> HTTP `200`.
  - Post-delete authenticated `GET https://registry.hexalith.com/zot/auth/apikey`
    -> HTTP `200`, response SHA-256
    `27629e89b610343e5e927cb1b689d12d5800b7320d550abfce867dc60b93f805`: confirms
    `099585e7-fd9e-4aac-9042-56426c1add7b` is absent and preserves both
    `9eba6461-9d15-40d1-addf-2be14bc76ad8` (`JPIQ PC`) and
    `d122a9d6-90c8-4f5f-afa5-cf8866cb6391` (`GITHUB`).

### Works AD-21 settings and NuGet readback

Authenticated post-cutover GitHub readback for `Hexalith/Hexalith.Works` (ID
`1264171182`), canonical projection SHA-256
`dcddb275ff57e10ffc2d0ed6037bb0e84216325f07dad13bd61c3ae22d1a8600`:

- **Legacy org secrets:** Works is absent from all eight legacy Actions secret
  selections (`AZURE_APPLICATIONID`, `AZURE_APPLICATIONSECRET`,
  `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID`, `HEXALITH_ZOT_API_KEY`,
  `HEXALITH_ZOT_USERNAME`, `NUGET_API_KEY`, `SONAR_TOKEN`). Works retains the
  shared pull pair in Actions and Dependabot and `HEXALITH_NUGET_USER=jpiquot`.
- **Works repository:** Immutable releases enabled (`enabled: true`); rulesets
  `27474176` (`Protect main`) and `27474178` (`v tags`) active;
  `hexalith-release` environment allows only branch `main` and holds
  `HEXALITH_REGISTRY_USERNAME` and `HEXALITH_REGISTRY_PASSWORD`; repository
  Actions and Dependabot secret inventories are empty;
  `HEXALITH_RELEASE_PUBLISH_ENABLED=true`.
- **NuGet Trusted Publishing:** Scoped policy `27451` (`Hexalith.Works*`,
  `release.yml`, `hexalith-release`, legacy `20087` absent; [provisioning](nuget-policy-verification.json)
  · [cleanup](nuget-cleanup-verify-cleanup.json) · [2026-11-25 native readback](ad21-and-hosted-readback-20261125.md#adoption-and-publishing))
  is further corroborated by immutable release `v2.0.1` (ID `461578647`,
  `target_commitish: 9c79f9917a674b19f81f3ff0349dca8aa4365fc2`, published
  `2026-11-28T13:32:59Z`) from Works release run `46149121233` (both CodeQL
  jobs `csharp`/`python` and `publish` succeeded; outcome artifact
  `15265825873`, digest `sha256:cb21a9648cfcae03f58edc5d8409a44b1ac729f2538b5ebbcac52d7598265da1`).

## 2. Hosted Works CI, hosted `scan.yml`, and remaining Platform blocker

- **Exact Works `main`:** `9c79f9917a674b19f81f3ff0349dca8aa4365fc2` (PR #28
  merged `fix(scripts): read .gitmodules with configparser in verify-source-debug`),
  delivered immutable Builds `v6.9.2` (`bb38c3e42f48f37de76c77983e4de83d99f619b7`),
  pinned Platform `a670a4c51d76f63f3142e38f02542a246e1926fb`.
- **Hosted Works CI:** [Run 46142944880](https://github.com/Hexalith/Hexalith.Works/actions/runs/46142944880)
  (attempt 1, `push` on `9c79f9917a674b19f81f3ff0349dca8aa4365fc2`):
  - `ci / Build and tests` (job `140972698776`): `success`.
  - `custom-platform-parity` (job `140974247308`): `success`.
- **Hosted `scan.yml` on CiCd `main`:** Dispatched
  [run 46155062073](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/46155062073)
  at CiCd `9779f47062ed43443d11989667aec9f6021173da` (artifact `15266853315`,
  ZIP digest `sha256:719a220f5e85096a79f5ea735cd397983c5016f903fecf91e94d9280ad3ceae4`,
  `report.json` SHA-256 `f6ceb66cd708f5bd4724ae33c061c0cfed63e7d03964b4a50f2cb3d6b7ab831e`):
  - **0 run-level errors**, **0 duplicates**, **0 Works-owned errors** (confirming
    PR #28 cleared `scripts/verify-source-debug.py`).
  - **8 Platform discovery errors** remain at pinned Platform
    `a670a4c51d76f63f3142e38f02542a246e1926fb`, so the `Hexalith.Works` scan row
    failed and acceptance Nightly (`tools/nightly_acceptance.py --module Hexalith.Works`)
    cannot exit 0 yet.

### Local check of Platform `main` after PR #60 (`5b2102ec`)

Platform PR #60 (`5b2102ec4cb11b008ab904cb26c8deb550f5c62c`, merged
`2026-11-28T14:21:01Z`, `fix(eng): make Works parity commands explicit for discovery`)
is not yet pinned by Works `main`. A disposable local `Discovery` run on Works
`9c79f991` with Platform swapped to `5b2102ec` selected 21 files and cleared 5
of the 8 handed-off files (`builds_tuple.py`, `prepare_builds_artifacts.py`,
`retained_works_host.py`, `verify_works_host.py`, `works_toolchain.py`), leaving
**5 diagnostics across 3 Platform files**:

| Platform site (`5b2102ec`) | Exact diagnostic |
| --- | --- |
| `eng/bound_builds.py:81` | `unsupported Git mode or unresolved Git options` (`git clone ... -- str(source) str(output)` — computed source path rejected by `git_data_argv` literal-path regex) |
| `eng/bound_builds.py:93` | `unsupported Git mode or unresolved Git options` (`git -C ... fetch ... -- origin revision` — computed remote rejected by `git_data_argv` literal-path regex) |
| `eng/bound_builds.py:103` | `unsupported Git mode or unresolved Git options` (`git -C ... checkout ... revision --` — computed `revision` before `--` rejected by `None in before` check) |
| `eng/isolated_daprd.py:50` | `unsupported reflective use of a process/import API: os.execv` (unchanged in PR #60) |
| `eng/works_verifier_command.py:87` | `unresolved forwarded wrapper argv: the wrapper changes or passes on its parameter` (unchanged in PR #60) |

Central `nightly.yml` was not dispatched because `tools/nightly_acceptance.py`
would exit 1 until the remaining Platform scan diagnostics are resolved on
exact Works `main` (or explicitly approved as reviewed coverage gaps in
`tools/scan-coverage-gaps.json` via a human Spec Change Log decision). Story 13
therefore remains `blocked` solely on this Platform discovery / Works pin
closeout step.
