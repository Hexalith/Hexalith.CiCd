# Story 13 Final Acceptance Receipt — Hexalith.Works, 2026-11-28

**Decision:** `pass` — Story 13 (`13-migrate-works`) is closed (`status: done`).

## 1. Exact source revisions

| Component | Commit / Tag | Notes |
| --- | --- | --- |
| CiCd controller (`main`) | `307c641e7e5d3b9ebe775d57b3c507fdbab589f9` | `deliver.yml` [46158742654](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/46158742654) `success`; `tools/scan-coverage-gaps.json` blob `2ce6441771d716d663b0b065cd2e7b418a70bbb3` |
| Works `main` | `9c79f9917a674b19f81f3ff0349dca8aa4365fc2` | Adopted immutable release `v2.0.1` (`461578647`); PR #28 cleared Works-owned discovery diagnostic |
| Delivered Builds pin | `v6.9.2` (`bb38c3e42f48f37de76c77983e4de83d99f619b7`) | Immutable tag; delivered across `ci.yml`, `release.yml`, `hexalith-ci.json`, and Builds gitlink |
| Pinned Platform gitlink | `a670a4c51d76f63f3142e38f02542a246e1926fb` | Export blob `52dfe0ea4b6357a3ed04a330211ff4f162885925`; pinning `5b2102ec` requires Builds `v6.10.0` (`PreparedNativeBuild`) |

## 2. AD-21 legacy Zot cleanup & publishing controls

Full authenticated readback and probe table are recorded in
[ad21-cutover-and-scan-check-20261128.md](ad21-cutover-and-scan-check-20261128.md):

- Confirmed all four remaining legacy Zot consumers (`Hexalith.EventStore`,
  `Hexalith.Memories`, `Hexalith.Parties`, `Hexalith.Tenants`; 11 container
  repositories).
- Provisioned and rolled out non-admin `hexalith-legacy-publish` (`Secret/distribution-registry-htpasswd`
  RV `52580666`, `ConfigMap/distribution-registry-config` RV `52580667`,
  `config.json` SHA-256 `c3ae1f4da8fbe2f956f0217aa7cf950a81b30674a54fd3a1f7cbf6a8af9534c8`,
  canonical ACL SHA-256 `36efc76666756ab917ac87812a11ea39cd3709733dd00f25896248c923812ac5`,
  `Deployment/distribution-registry` gen `28`, `1/1` ready).
- Qualified 10/10 live probes on `https://registry.hexalith.com` (HTTP `200` on
  `/v2/` and consumer reads; HTTP `403` on `POST /v2/works/blobs/uploads/`,
  `POST /v2/works/sub/blobs/uploads/`, `POST /v2/commons/blobs/uploads/`, and
  `POST /v2/story-13-unrelated/blobs/uploads/`).
- Rotated org secrets `HEXALITH_ZOT_USERNAME` / `HEXALITH_ZOT_API_KEY` preserving
  exact 4-repo selection; retired shared legacy Zot API key
  `099585e7-fd9e-4aac-9042-56426c1add7b` (`DELETE /zot/auth/apikey` HTTP `200`;
  post-delete `GET /zot/auth/apikey` SHA-256
  `27629e89b610343e5e927cb1b689d12d5800b7320d550abfce867dc60b93f805`, preserving
  `9eba6461-9d15-40d1-addf-2be14bc76ad8` and `d122a9d6-90c8-4f5f-afa5-cf8866cb6391`).
- Authenticated GitHub readback (SHA-256
  `dcddb275ff57e10ffc2d0ed6037bb0e84216325f07dad13bd61c3ae22d1a8600`) confirmed
  Works (`1264171182`) is excluded from all 8 legacy org secrets (including
  `NUGET_API_KEY`), retains immutable releases, active rulesets `27474176` /
  `27474178`, `hexalith-release` (`main` only), `hexalith-works-publish` on
  `works`/`works/**`, and scoped NuGet Trusted Publishing policy `27451`.

## 3. Exact-source hosted Works CI

- [Works CI run 46142944880](https://github.com/Hexalith/Hexalith.Works/actions/runs/46142944880)
  (attempt 1, `push` on `9c79f9917a674b19f81f3ff0349dca8aa4365fc2`, Builds `v6.9.2`):
  - `ci / Build and tests` (job `140972698776`): `success`.
  - `custom-platform-parity` (job `140974247308`): `success`.

## 4. Hosted duplicate scan & central Nightly acceptance

- **Central Nightly run:** [46162526366](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/46162526366)
  (`workflow_dispatch`, `qualify-bump=false`, attempt `1`, CiCd `main`
  `307c641e7e5d3b9ebe775d57b3c507fdbab589f9`, created `2026-11-28T15:57:00Z`;
  artifact `hexalith-nightly-nightly-1` ID `15276737652`,
  `sha256:9b1f229a2ad49fc283f5ccfd3dfcd57692322543f9708ce8fd24f476d24f5bc4`).
- **Works release run:** [46163036242](https://github.com/Hexalith/Hexalith.Works/actions/runs/46163036242)
  (attempt `1`, `dispatchHead: 9c79f9917a674b19f81f3ff0349dca8aa4365fc2`,
  `conclusion: success`, `outcome: nothing`):
  - `release / Release CodeQL (csharp)`: `success`.
  - `release / Release CodeQL (python)`: `success`.
- **Deciding hosted scan run:** [46162543567](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/46162543567)
  (`workflow_dispatch`, CiCd `main` `307c641e7e5d3b9ebe775d57b3c507fdbab589f9`,
  created `2026-11-28T15:57:13Z`; artifact `hexalith-nightly-scan-1` ID
  `15270304536`, `sha256:c0211878221c7d85cf022a083a49cd4855a61fb9cf7c4ed36a7612d5f58cc97d`):
  - **0 run-level errors**, **0 cross-module duplicates**, **0 Works-owned errors**,
    and **8/8** statement-pinned Platform parity harness gaps matched against
    `tools/scan-coverage-gaps.json` (blob `2ce6441771d716d663b0b065cd2e7b418a70bbb3`,
    `unused: 0`) per the 2026-11-28 human Spec Change Log decision.
- **Bump / delivery-wait:** `push.state: not-run` (no bump pushed during run).
- **Acceptance reader verification:**
  `GH_CONFIG_DIR=/home/administrator/.config/gh-cicd-agent python3 tools/nightly_acceptance.py --run 46162526366 --module Hexalith.Works --receipt _bmad-output/specs/spec-cicd/evidence/13/nightly-acceptance-46162526366.json`
  exited **`0`** (`verdict: "pass"`).
  - Identity-only receipt: [nightly-acceptance-46162526366.json](nightly-acceptance-46162526366.json)
    (SHA-256 `168177293b861abfad10ee13e5d3809284a5171b363c2daf3ca7178e7a18bcbb`).
