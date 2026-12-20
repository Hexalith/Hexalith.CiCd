# Hexalith.Tenants `v8.2.0` & `v8.2.1` Release and Nightly Verification Evidence (Stories 1.315 & 1.317)

**Status:** **CLOSED / READY FOR STORY 1.318 (`v8.2.1`)** per maintainer Decisions **1A & 2A** (`2026-12-20`). Both immutable `Hexalith.Tenants` `v8.2.0` (`id: 489324127`, `8e5b12d4`) and immutable `v8.2.1` (`id: 489440340`, `64ce0b4e`, Story 1.318 Builds catalog target) are independently verified end-to-end (peeled tags, stream-proof `87146c86` ancestry, green 6/6 hosted push CI, 3/3 CodeQL categories with 0 open high/critical alerts, folded-snapshot nightly hook, all 5 NuGet packages matching live signed NuGet.org archives, and OCI container digests). Central Nightly [`50537355861`](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/50537355861) passed Tenants release row [`50537577194`](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50537577194) (`nothing` on `64ce0b4e` / `v8.2.1`), and the scan-discovery (207 errors) + 7 cross-module duplicate findings from [`50537432650`](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/50537432650) are split into `_bmad-output/initiative-cicd/deferred-work.md` feeding Story 1.23 (Decision 1A). Story 1.315 is closed (`BUG-06` notes blob `077a9f46...` merged and verified on both `8e5b12d4` and `64ce0b4e`).

## 1. Immutable Release & Source Identity (R12)

- **Repository:** `Hexalith/Hexalith.Tenants`
- **Immutable GitHub Release:** [`v8.2.0`](https://github.com/Hexalith/Hexalith.Tenants/releases/tag/v8.2.0) (`id: 489324127`, `draft: false`, `prerelease: false`, `immutable: true`, `author: github-actions[bot]`, `published_at: 2026-12-19T18:16:59Z`)
- **Peeled `refs/tags/v8.2.0`:** `8e5b12d4081e4c1ce9695d299fd028054745fcda` (`type: commit`, tree `1c8c8bae69d4c9fb3e8ee05625ce892f7e7481f4`, parent `ffdac54484c3dd864c574db3f9dc203392449a6a`, subject `build(deps): match the EventStore host to the published 7.2.0 package source`)
- **Stream-proof fix ancestry:** `87146c86d9dd2703d0bbda51d4d65639f0498558` (tree `137e1be47b651fa4c71c8e7ea23f4010422184ec`, `fix(tenants): issue native source proofs through EventStore`) is a proven ancestor of `8e5b12d4` (`status: ahead`, `ahead_by: 62`, `behind_by: 0`, `merge_base: 87146c86d9dd2703d0bbda51d4d65639f0498558`)
- **Pinned submodules at `8e5b12d4`:**
  - `references/Hexalith.EventStore`: `946688d8e2aa177e9117d54c9eef52fb5dbe836a` (`Hexalith.EventStore` `7.2.0`)
  - `references/Hexalith.Builds`: `7f20f3d471439d1941fdad63098abf09fac43b06` (`v6.22.1`)
- **Owned CI/CD parity at `8e5b12d4` (matches delivered CiCd `fe6187f85361b703eba7962c66f0c0a3ba5974e0`):**
  - `.github/hexalith-ci.json`: `9dae0a988e3aab44881d4b851c9c632cd49fc490`
  - `.github/workflows/ci.yml`: `98e9029fb4234693bd7ca011282d9e27fe2eb7ca`
  - `.github/workflows/release.yml`: `e74cf98c1c0ec084b6e35c8ef1146e31bd2dbde9`
- **Story 1.315 `BUG-06` notes on `8e5b12d4`:**
  - `_bmad-output/backlog/bug-duplicate-administrator-grant-intermittently-returns-500.md`: blob `077a9f46b9da155cf4f137dd1c25d6190c0e9ea9` (12,904 bytes)
  - `_bmad-output/backlog/bug-duplicate-administrator-grant-intermittently-returns-500-plan.md`: blob `63f31728cedb6747d8a2adddfa3f8201cd514e45` (25,352 bytes)

## 2. Hosted Push CI on `8e5b12d4` (R12, Story 1.315 Closure)

- **Run:** [50507449675 attempt 1](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50507449675) (`event: push`, `head_branch: main`, `head_sha: 8e5b12d4081e4c1ce9695d299fd028054745fcda`, `conclusion: success`, `2026-12-19T15:52:36Z`–`16:34:47Z`)
- **Summary:** 6/6 required jobs green (`Restore owned CI/CD content` skipped), zero skipped tests: **9,396/9,396** unit (8,151 + 199 + 124 + 45 + 877), **2,102/2,102** Stage 4 integration (88 AppHost + 2,014 Server), **98.35%** line coverage (`1905/1937`) and **100.00%** 4-file isolation/auth branch coverage (`196/196`: `TenantAggregate.cs`, `GlobalAdministratorsAggregate.cs`, `ChangeUserRoleValidator.cs`, `TenantAuditOwnership.cs`), **798/798** ordinary integration (`aspire-results.trx`, including duplicate grant 409, unauthorized 403 denial before dispatch, and removal 422/404), Dapr HTTPS no-retry/mutation (`backendCalls: 4`), Chrome `159.0.8154.6` focus/browser checks, 5 NuGet packages + package-only consumer at `0.0.0-ci.50507449675`, and **26/26** authenticated cold route checks across 5 profiles (all bound to `sdkSource=946688d8e2aa177e9117d54c9eef52fb5dbe836a`, `buildsSource=7f20f3d471439d1941fdad63098abf09fac43b06`; `catalog-owner` `RootDigest` `19eb5034db7aa25cfc376de6d59a26d2c209917ae1ad7378753584e579414cf3`, `activationBindingDigest` `23a5c585eb633fe4aceac45a1d294fda9ef825aaf28eb19f26854537c58a0207`, `outstandingLeases: 0`).

| Job / Artifact | Result | Verified SHA-256 |
| --- | --- | --- |
| [ci / Build and tests (`155844059780`)](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50507449675/job/155844059780) | Success | `b6ff7a8b826b01644dea5ee3604f79b539a2391de24f10c7e2649a857e2d3657` |
| [custom-authenticated-http (rest) (`155853750363`)](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50507449675/job/155853750363) / [art `17319017873`](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50507449675/artifacts/17319017873) | Success (9/9, DB 1) | log `89f8a6066f7d8374364f10667d79883d599434ed245d778cc833f74184202e29`; zip `18f7a4d946bbf5d8085b6b4f715d87f43d10d2aded0ec24f3f9bb78943a93ab8` |
| [custom-authenticated-http (persisted) (`155853750398`)](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50507449675/job/155853750398) / [art `17318489479`](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50507449675/artifacts/17318489479) | Success (7/7, DB 2) | log `76a8252711484682cef9feb1ec24b75568972c0117e8f537f4073b1e1c61f786`; zip `1b0067cef3f68978a5562387da56ff18f56104399e5a09f91419b5a7d9c3ebe2` |
| [custom-authenticated-http (anonymous-ui) (`155853750365`)](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50507449675/job/155853750365) / [art `17319102609`](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50507449675/artifacts/17319102609) | Success (6/6, DB 3) | log `a9897480f655d1787d550c53610adf87b816487c150a60fde4f0d45f0019f5c8`; zip `b6c14dc6a1bf172464ffc33826e5bed87614c202e3fdd62184a843522fcc1598` |
| [custom-authenticated-routes (authenticated-ui) (`155853750330`)](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50507449675/job/155853750330) / [art `17319013983`](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50507449675/artifacts/17319013983) | Success (3/3, DB 4, 2 browser receipts) | log `07a64f469923672d7688a1e455ad0f3e0fdd4ea3f6ba488c01a935ee150acf57`; zip `9dc065769c46efc7d2547a4b7c261e144dcb22f7482500af8c98e5cfa7465c2b` |
| [custom-authenticated-http (catalog-owner) (`155853750420`)](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50507449675/job/155853750420) / [art `17318398693`](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50507449675/artifacts/17318398693) | Success (1/1, DB 5, 0 leases) | log `1df94d19f77cea352c5ee23d2961c529da3eea1583c66fb6eef54a6824b2b8c2`; zip `a2e5160f8d22e6e84742f1f2b08fac9e2bffee84f1d83592ca0a1a2918c3de22` |
| [hexalith-ci-results (`17318344380`)](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50507449675/artifacts/17318344380) | Verified (9,396 unit + 2,102 Stage 4) | `ed20bc904dc2ecf9cd9a6a0c9f6daf90aea5e8d076d542787a477faf8d4e6fe7` |
| [tenants-product-integration (`17318897072`)](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50507449675/artifacts/17318897072) | Verified (798 ordinary, SDK 7.2.0) | `0840007b92bb68969323f0ef0020ef50d636e398201dca7e45e74649570821a0` |

## 3. Release `50511871804` Security, Nightly Hook, Packages & Container Digests (R12, R14)

- **Run:** [50511871804 attempt 1](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50511871804) (`event: workflow_dispatch`, `head_branch: main`, `head_sha: 8e5b12d4081e4c1ce9695d299fd028054745fcda`, `conclusion: success`, `2026-12-19T16:35:14Z`–`18:17:02Z`, Builds `v6.22.1` `7f20f3d471439d1941fdad63098abf09fac43b06`, `lastTag: v8.1.3` -> `version: 8.2.0`)
- **CodeQL (R14):** All three categories ran `github/codeql-action@536ab0cf61cdc964bbc218ac93b5274e7c297b2c` with `build-mode: none`, `skip-queries: false`, default query scope, and unchanged high/critical blocking thresholds; all three logged `release CodeQL security gate passed; checked 1 alerts after SARIF processing` (0 open high/critical alerts).
- **Folded-snapshot nightly hook (R14):** `ColdStartRehydration_CompletesWithin30Seconds_With500KEvents` passed (`1/1`, 0 failed, 0 skipped; `commandsAccepted: 500000`, `tenantsSeeded: 1000`, `effectiveSnapshotInterval: 100`, `rehydrationSeconds: 0.0567385` vs 30s limit, `benchmarkPassed: true`, `fixtureDisposed: true`).
- **Artifacts:**
  - `release` ([`17319498101`](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50511871804/artifacts/17319498101), 68,512,446 bytes): `sha256:1bf8f831f48da9ae18edffc4c00f61b04ab3366907917de6361686172a02e6e2`
  - `hexalith-release-outcome` ([`17323826305`](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50511871804/artifacts/17323826305), 280 bytes): `sha256:84442ab6682a07d8773fcb92b298134761c7c5a29f3c1af23761c8103ef5e457` (`outcome: published`, `draftId: 489324127`, `lastTag: v8.1.3`, `version: 8.2.0`, `sha: 8e5b12d4081e4c1ce9695d299fd028054745fcda`)
  - Release asset `hexalith-package-publication.v1.json` (`id: 907138478`, 3,860 bytes): `sha256:bda8190cd90e1624e8e1889e48f9a7b8a5cbd6840ce4396c512295cbbef9bffb`
  - `tenants-daily-performance` ([`17323465821`](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50511871804/artifacts/17323465821), 1,039 bytes): `sha256:3fb6c9de5ba53c876648001c3f66b75d314155d429a2aece848cce9a3ae343cd`
  - `tenants-daily-performance-progress` ([`17322528861`](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50511871804/artifacts/17322528861), 729 bytes): `sha256:6425f3558ae3355633c62f1d8d4c0d8e074af5977223d605d4df979ac9f4694a`

| Release `50511871804` Job | Result | Verified Log SHA-256 |
| --- | --- | --- |
| [Resolve release identity (`155857740601`)](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50511871804/job/155857740601) | Success | `b59a06315ac7b8d622711d9ba8a04d4a08bd1c21cbcb6c72571269489a906a87` |
| [Compute release version (`155857844164`)](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50511871804/job/155857844164) | Success (`8.2.0`) | `fc6792aa48728c0bbe366035e2e8a022a64a4b9274b0741dcaac5ae403a1057c` |
| [Release CodeQL (`python`) (`155857844178`)](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50511871804/job/155857844178) | Success (0 high/critical) | `63ccfa02c721017b40a77b9b66201f93e74acee0306e75a031b7fdcff96197ec` |
| [Release CodeQL (`javascript-typescript`) (`155857844208`)](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50511871804/job/155857844208) | Success (0 high/critical) | `d5708681545734c0359b3395c9941e8902751cf22d8e501be00c39243c8729c8` |
| [Release CodeQL (`csharp`) (`155857844242`)](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50511871804/job/155857844242) | Success (0 high/critical) | `039db51982aea8c098706aeca2fa9b9e0427141def2060f97930efb5fa9671de` |
| [Prepare and run nightly hook (`155857844181`)](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50511871804/job/155857844181) | Success (verified via perf TRX/progress artifacts `17323465821`/`17322528861`; raw job log download timed out >60s) | n/a (artifact-verified) |
| [Build audited release payload (`155857944480`)](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50511871804/job/155857944480) | Success (`17319498101`) | `a2a2569ea165d64a4705ef3026a343c2a14f750c9430800ef5cdc9249f42a97d` |
| [Authenticate original artifact and process marked draft (`155888100383`)](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50511871804/job/155888100383) | Success (draft `489324127`) | `585e73af7bfb867520e0d65e587ce5bc7a7d916fad0aee7c2298a46782548798` |
| [publish (`155888377148`)](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50511871804/job/155888377148) | Success (NuGet OIDC + Zot + immutable release) | `69bd1ff692ee7dfd904fade5aa60affa5076ef5fb281c5709ce541bbe3471887` |
| [Report release outcome (`155888206616`)](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50511871804/job/155888206616) | Success (`publisher handoff`) | `507936e4e4e182c7e98bcc64dd4bc205c2198423af316f04c1b2acd2c0b6503a` |

### Verified NuGet Package Digests (`8.2.0`, commit `8e5b12d4081e4c1ce9695d299fd028054745fcda`)

All five packages were verified in `run-with-temp`: every `.nuspec` carries `version=8.2.0` and `repository/@commit=8e5b12d4081e4c1ce9695d299fd028054745fcda`; every non-signature archive member hash matches `hexalith-package-publication.v1.json` (`907138478`) across both the unsigned `release` artifact (`17319498101`) and the live repository-signed `.nupkg` downloaded from `api.nuget.org`; and every live signed NuGet.org `.nupkg` SHA-256 matches `archiveSha256`.

| Package ID (`8.2.0`) | Signed NuGet.org `archiveSha256` (`907138478`) | Unsigned Build `.nupkg` SHA-256 (`17319498101`) |
| --- | --- | --- |
| `Hexalith.Tenants.Aspire` | `3b6c573a24129439586841471a995a72aa17d96edbda9746cd97bbdcb379e02f` | `8b3820362526a0f60ea28a30fc5440063bf3a1712bfa41fc56b0ecb042207fad` |
| `Hexalith.Tenants.Client` | `a81bc7b5e4386b1a03cf65abd1ef9ef36a214f6fad5f0a8da139afd260cc46b0` | `5aa467bcaf45258e54a2a327f4edb8266e48c0ca16d0dcae0a8c0099f0a934cd` |
| `Hexalith.Tenants.Contracts` | `11f7f79b4caca09a65f98b7a305fb399f53a07d934ca9f8f846f227354276a69` | `c4cb8f8ffedcdb1e1b3d8421165c5c4a2ec1ab7195e4c001ecc6ba3f597ee75f` |
| `Hexalith.Tenants.Server` | `a4874c1064ac9efb19303eaf515583d223ddff817688c6c802f93374017d791a` | `ee3fc9f2f66f3ac811286559fb488f4d9e88a005a4e141d0bcdd74491a4dad15` |
| `Hexalith.Tenants.Testing` | `9f5a25ed91eff70ef7fff98dcec34cc2d55537a46257296a41d6cb58e85e6788` | `7da8e5cc3a4d3de1b973520614068cc72f73ad9e48141ecad9e7bc311a90843b` |

### Verified Container Image Digest (`tenants:8.2.0`)

Extracted from `containers/container-10.tar` (68,372,480 bytes, SHA-256 `9f4fb19dc23050b8bd4e0027ccb032e819644cc91a77a5bc9454cc439e33faf9`) inside `release` artifact `17319498101`:

- **Ref name:** `tenants:8.2.0`
- **OCI Image Index (`application/vnd.oci.image.index.v1+json`):** `sha256:746dccadbb1897798b7b51f8e899827bceed1b455a35c4f7418dbc304941a182`
- **Child manifest (`linux/amd64`):** `sha256:7e1255eb85cdd245079928a03683fce7acf3f302f36be6e57a8533d85e356a4a`
- **Config digest:** `sha256:6daeafc1575367280a3d86621d6bdebd59fe4fa5fb44dcb1c312b1e609d05074`
- **Base image:** `mcr.microsoft.com/dotnet/aspnet:11.0-alpine` (`sha256:f7c26a053cfd40bc7e108a68b22e0aaa61e03d4b58012af4f1976012959fc04d`, SDK `11.0.101`)
- **OCI provenance labels:** `org.opencontainers.image.revision=8e5b12d4081e4c1ce9695d299fd028054745fcda`, `org.opencontainers.image.version=8.2.0`, `org.opencontainers.image.created=2026-12-19T16:36:14Z`, `org.opencontainers.artifact.created=2026-12-19T16:36:14Z`

## 4. AD-21 Pass-2 Maintainer Receipt & R13 Waiver (2026-12-19 / 2026-12-20)

Per the maintainer's dated confirmations (`2026-12-19` Q3 Option A and `2026-12-20` Decision 2A) recorded in Story 1.317's approved plan:

- Immutable releases are enabled on `Hexalith/Hexalith.Tenants` (independently confirmed by `immutable: true` on both Release `v8.2.0` `489324127` and Release `v8.2.1` `489440340`).
- Environment `hexalith-release` is `main`-only with Tenants' scoped Zot push identity.
- Legacy NuGet policies `18796` and `18797` are deleted, leaving sole policy `27252` (independently exercised via OIDC Trusted Publishing in `v8.2.0` `publish` job `155888377148` and `v8.2.1` `publish` job `155940509315`).
- `Hexalith.Tenants` is removed from org `HEXALITH_ZOT_USERNAME`/`HEXALITH_ZOT_API_KEY`.
- `tenants`/`tenants-api` (`+ /**`) write grants are stripped from `hexalith-legacy-publish`, preserving unrelated live consumers.
- Direct immutable `v8.2.0` (`50511871804`) and `v8.2.1` (`50532198683`, selected for Story 1.318 under Decision 2A) plus central `nightly.yml` (`50537355861`, `qualify-bump=false`) and independent `scan.yml` (`50537432650`, split per Decision 1A) satisfy Story 1.317's R13 sequence.

## 5. Central Nightly + Scan Verification (R13) — Nightly PASSED, Scan Split per Decision 1A

- **Builds `v6.22.2` delivery & Tenants unblock:**
  - Delivery [`50525567788`](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/50525567788) (`521297ea0e7869803f3c1c9707484cb9983c01b0`, `build(cicd): bump Builds to v6.22.2`) completed `success` at `2026-12-19T19:09:58Z`, advancing `delivered/Hexalith.Tenants` to `521297ea` and pushing `a8cd537ab72d9b745a9f14dcba698aca1815c787` to `Hexalith.Tenants` `main`. Push CI [`50527915238`](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50527915238) (`155907639822`, log SHA-256 `f91e1f4a15e1557db96aa276a15dc45fe08b1383f61c2b035a877a54f4b48109`) failed solely in Step 16 (`run-product-integration.py --ordinary-only`) because `references/Hexalith.EventStore` (`946688d8...`, `7.2.0`) lagged Builds `v6.22.2`'s `HexalithEventStoreVersion` (`7.4.0` `713f7c77071133f39b4246d3fc15b7ec63d9880f`).
  - Before any local push was required, the Tenants owner pushed `64ce0b4e19e4f89099aad36d5600b0d7fe25bdc9` (`build(deps): align the EventStore host with the 7.4.0 package producer`, tree `135790a3cb2fa242a20fdfe1f936a00f9e32ea4d`, `references/Hexalith.EventStore` = `713f7c77071133f39b4246d3fc15b7ec63d9880f`, descendant of `8e5b12d4` by 5 commits including `bf2ff9392324154ba14836f32cb1315bcc7d8563` `perf(tenants): batch nightly benchmark seeding`).
  - Hosted push CI [`50532174776`](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50532174776) on `64ce0b4e19e4f89099aad36d5600b0d7fe25bdc9` passed all **6/6** required jobs (`ci / Build and tests`, `rest`, `persisted`, `anonymous-ui`, `authenticated-ui`, `catalog-owner`; `Restore owned CI/CD content` skipped) at `2026-12-19T20:41:46Z`.
  - Concurrently, Tenants release [`50532198683`](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50532198683) (`10/10` jobs green) published immutable [`v8.2.1`](https://github.com/Hexalith/Hexalith.Tenants/releases/tag/v8.2.1) (`id: 489440340`, fully verified in Section 6 below).
- **Central Nightly run [`50537355861`](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/50537355861) (`qualify-bump=false`, attempt 1):**
  - `head_sha: 521297ea0e7869803f3c1c9707484cb9983c01b0`, `created_at / run_started_at: 2026-12-19T20:42:25Z`, `updated_at: 2026-12-19T21:44:15Z`, `dispatch` / `wait` / `wait-continuation` / `bump` (no-change) / `keepalive` succeeded; `publish-ready` failed only on unrelated sibling modules.
  - Artifact `hexalith-nightly-dispatch-1` (`id: 17329846668`): `sha256:6729e6b539f67b5c20ccbcab62cbe42c274916bebec2a52d5fafb05108f2eb8e`
  - Artifact `hexalith-nightly-nightly-1` (`id: 17332141012`): `sha256:8b76042eb8c135ec6c6352723afeec910e5e731b6fd14d046f5f82f35106bd81`
  - **Tenants Nightly release run [`50537577194`](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50537577194) (attempt 1, `dispatchHead: 64ce0b4e19e4f89099aad36d5600b0d7fe25bdc9`) — PASSED:**
    - Eligible (`deliveredSha: 521297ea0e7869803f3c1c9707484cb9983c01b0`), `conclusion: success`, `outcome: nothing` (`hexalith-release-outcome` `17330258969`, `sha256:d891213f8d262fa7bd4073691302cc627cad05f3203525a602968e790ae20e6e`).
    - All 3 CodeQL categories ran `build-mode: none`, `skip-queries: false`, and passed (`release CodeQL security gate passed; checked 1 alerts after SARIF processing`):
      - `python` (`155943229194`): log `sha256:344941ea2cfae41f3e9c0067331f66d30d2b48dfff8e0c42d8414355647cc796`
      - `javascript-typescript` (`155943229207`): log `sha256:e6d191c74fc5ef8e97fef5313c4676182b48cd20712965d3b03d7774924c4e39`
      - `csharp` (`155943229205`): log `sha256:47c374cc543296d6e448ec185e1cf33ff2bdb73dbfc9d01e8561e8586258c333`
    - Folded-snapshot `nightly-hook` (`155943229115`) passed in `36.54s` (`eventsSeeded: 500000`, `tenantsSeeded: 1000`, `snapshotsSeeded: 1000`, `coldCommandSeconds: 0.4863637`, `benchmarkPassed: true`, `fixtureDisposed: true`; artifacts `17331010307` `sha256:91f26b36b7340f713ba70cc9a9761c1c060b3437b65436fbdd8196f727ab3298` and `17329894335` `sha256:1c37b322b4b437576f934654fd68225300718edb8709d75c9fd83b24aae551c1`).
- **Independent Duplicate Scan [`50537432650`](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/50537432650) (`workflow_dispatch`, attempt 1) — Split into Story 1.23 Follow-Up (Decision 1A):**
  - `head_sha: 521297ea0e7869803f3c1c9707484cb9983c01b0`, `created_at: 2026-12-19T20:43:13Z` (>= Nightly `2026-12-19T20:42:25Z`), `updated_at: 2026-12-19T20:48:18Z`.
  - Artifact `hexalith-nightly-scan-1` (`id: 17330176310`, 120,632 bytes): `sha256:95798c5bdf1290fffe9a57dc7fd0b1f922de65c665759572a478e7342190085b`.
  - Deciding `Hexalith.Tenants` row matched exact dispatch SHA `64ce0b4e19e4f89099aad36d5600b0d7fe25bdc9`, `run_errors: 0`, `observations: 0`, `errors: 207` (1 `references/Hexalith.Builds` pinned-source probe error + 206 local-script discovery errors across 17 files), and **7 cross-module duplicate findings** involving `Hexalith.Tenants` (all deferred into `_bmad-output/initiative-cicd/deferred-work.md` feeding Story 1.23 per maintainer Decision 1A, `2026-12-20`):
    1. `Hexalith.FrontComposer:scripts/validate-consumer-package-references.py:88-101` <-> `Hexalith.Tenants:scripts/validate-consumer-package-references.py:97-110` (14 lines, 72 tokens)
    2. `Hexalith.FrontComposer:scripts/validate-nuget-packages.py:81-110` <-> `Hexalith.Tenants:scripts/validate-nuget-packages.py:360-387` (30 lines, 254 tokens)
    3. `Hexalith.FrontComposer:scripts/validate-consumer-package-references.py:118-129` <-> `Hexalith.Tenants:scripts/validate-consumer-package-references.py:107-118` (12 lines, 60 tokens)
    4. `Hexalith.FrontComposer:scripts/validate-consumer-package-references.py:285-297` <-> `Hexalith.Tenants:scripts/validate-consumer-package-references.py:286-298` (13 lines, 64 tokens)
    5. `Hexalith.Conversations:scripts/release_contract.py:55-65` <-> `Hexalith.Tenants:scripts/validate-nuget-packages.py:125-135` (11 lines, 65 tokens)
    6. `Hexalith.FrontComposer:scripts/validate-consumer-package-references.py:53-76` <-> `Hexalith.Tenants:scripts/validate-consumer-package-references.py:53-76` (24 lines, 255 tokens)
    7. `Hexalith.FrontComposer:scripts/validate-consumer-package-references.py:78-88` <-> `Hexalith.Tenants:scripts/validate-consumer-package-references.py:78-88` (11 lines, 61 tokens)
- **`tools/nightly_acceptance.py` result (`exit 1`, split per Decision 1A):**
  - Receipt written to [tenants-v8-2-0-nightly-acceptance-receipt.json](tenants-v8-2-0-nightly-acceptance-receipt.json): `verdict: fail` solely on the two deferred scan items (`own scan row failed: references/Hexalith.Builds: pinned-source probe failed: invalid module repository identity` and `7 cross-module duplicate findings involve the module`), while the Nightly release row, all 3 CodeQL jobs, and the folded-snapshot nightly hook passed.

## 6. Verified Immutable `v8.2.1` Release — Story 1.318 Target (Decision 2A, R12, R14)

Per maintainer Decision **2A** (`2026-12-20`), Story 1.318 Builds catalog intake selects immutable `Hexalith.Tenants` **`v8.2.1`** (Builds `v6.22.2` / EventStore `7.4.0` / McpCli `6.0.1` cohort, direct descendant of `v8.2.0` `8e5b12d4` and stream-proof fix `87146c86`):

- **Immutable GitHub Release:** [`v8.2.1`](https://github.com/Hexalith/Hexalith.Tenants/releases/tag/v8.2.1) (`id: 489440340`, `draft: false`, `prerelease: false`, `immutable: true`, `author: github-actions[bot]`, `published_at: 2026-12-19T21:01:41Z`)
- **Peeled `refs/tags/v8.2.1`:** `64ce0b4e19e4f89099aad36d5600b0d7fe25bdc9` (`type: commit`, tree `135790a3cb2fa242a20fdfe1f936a00f9e32ea4d`, parent `bf2ff9392324154ba14836f32cb1315bcc7d8563`, subject `build(deps): align the EventStore host with the 7.4.0 package producer`)
- **Stream-proof fix ancestry:** `87146c86d9dd2703d0bbda51d4d65639f0498558` is a proven ancestor (`status: ahead`, `ahead_by: 67`, `behind_by: 0`, `merge_base: 87146c86d9dd2703d0bbda51d4d65639f0498558`).
- **Pinned submodules & Story 1.315 `BUG-06` preservation at `64ce0b4e`:**
  - `references/Hexalith.EventStore`: `713f7c77071133f39b4246d3fc15b7ec63d9880f` (`Hexalith.EventStore` `v7.4.0`)
  - `references/Hexalith.Builds`: `13b0e048675ee8e3aa2a97eaa9e322d87bad680c` (`v6.22.2`)
  - Owned CI/CD parity (matches delivered CiCd `521297ea0e7869803f3c1c9707484cb9983c01b0`): `.github/hexalith-ci.json` `39e72ebb605aa73ffad9fcef2723cd2ad66c8045`, `.github/workflows/ci.yml` `42faf4d168b3ff6937cbb013405387d7eb426105`, `.github/workflows/release.yml` `5a835e6905de2d0f188eadc8076ad86003c63afe`.
  - `_bmad-output/backlog/bug-duplicate-administrator-grant-intermittently-returns-500.md` blob `077a9f46b9da155cf4f137dd1c25d6190c0e9ea9` and `-plan.md` blob `63f31728cedb6747d8a2adddfa3f8201cd514e45` preserved unchanged.
- **Hosted Push CI [`50532174776`](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50532174776) (attempt 1, `event: push`, `head_branch: main`, `head_sha: 64ce0b4e19e4f89099aad36d5600b0d7fe25bdc9`, `conclusion: success`, `2026-12-19T19:51:18Z`–`20:41:46Z`):** 6/6 required jobs green (`Restore owned CI/CD content` skipped), zero skipped tests — `guard policy passed.`, **9,396/9,396** unit (8,151 + 199 + 124 + 45 + 877), **2,102/2,102** Stage 4 integration (88 AppHost + 2,014 Server), **98.35%** line (`1905/1937`) and **100.00%** 4-file isolation/auth branch coverage (`196/196`), **801/801** ordinary integration (`aspire-results.trx`, including duplicate grant 409, unauthorized 403 denial, and removal 422/404), Dapr no-retry/mutation (`backendCalls: 4`), Google Chrome for Testing `159.0.8154.6`, 5 validated NuGet packages + package-only consumer restore/build at `0.0.0-ci.50532174776`, and **26/26** authenticated cold route checks across 5 profiles (all bound to EventStore `7.4.0` `sdkSource=713f7c77071133f39b4246d3fc15b7ec63d9880f`, `buildsSource=13b0e048675ee8e3aa2a97eaa9e322d87bad680c`; `catalog-owner` `RootDigest` `19eb5034db7aa25cfc376de6d59a26d2c209917ae1ad7378753584e579414cf3`, `activationBindingDigest` `dedac5026680de666d0ff473c37ba9a997f5d485f682123e3e3362d4327c1fb8`, `outstandingLeases: 0`):
  - `ci / Build and tests` (`155920927059`, Success — guard, 9,396 unit, 2,102 Stage 4, 801 ordinary, 98.35% line / 100.00% 4-file branch, 5 pkgs + consumer, Dapr, Chrome `159.0.8154.6`): log `sha256:91028b272c01e87e9edeacdf937b94c4b6b896ab84b1de111f3df5710c0f9d4a`; `hexalith-ci-results` (`17329051425`, 9,396 unit + 2,102 Stage 4, 0 skipped) `sha256:71efaeb975f078c9381f51bb83103c4521f798bbcd5776e0b03002fa0395e717`; `tenants-product-integration` (`17329280140`, 801 ordinary, 0 skipped, SDK `7.4.0`) `sha256:2d27b83c6e3d2bfccb0284f1c46b75a75a83f0c2801846e25955c38271f75d91`
  - `rest` (`155932287541` / `17328824464`, Success — 9/9, 0 skipped, DB 1, SDK `7.4.0`): log `sha256:a065d5bdcae20ca51189782d2eab6a327d4995d4dc83d23707c1c3d8e648c526`; zip `sha256:9f83d7c93dec927d7ab4b27a0d421e112ed18e895d0ac1932ba63ea41af2ac58`
  - `persisted` (`155932287567` / `17329181442`, Success — 7/7, 0 skipped, DB 2, SDK `7.4.0`): log `sha256:e8223f1a072f57bbf9a2681987e235aeaac2a6abafd11359b970425a70634d48`; zip `sha256:f44127364eaebafd99a02bd6dd0ee65468d95d7e93de64e78d65ba878401d56a`
  - `anonymous-ui` (`155932287535` / `17328872407`, Success — 6/6, 0 skipped, DB 3, SDK `7.4.0`): log `sha256:71019785e8f7ff90b855c771acb13fa16bc9338d5ed4e8f5b63dcee12b0a64ff`; zip `sha256:897d65d7745a6b64783cc09772fd942ebd4cece4e8434889c4b03d02894a3a4a`
  - `authenticated-ui` (`155932287426` / `17329940854`, Success — 3/3, 0 skipped, DB 4, 2/2 passing browser receipts, SDK `7.4.0`): log `sha256:c20adddae440873f8695848478291b1b04d56fabf8e431ece55296488af69ea1`; zip `sha256:39433336f33a19054625c67f936dfcbf733c2f8d90ceaf8c173cceb0dc64842b`
  - `catalog-owner` (`155932287599` / `17330010242`, Success — 1/1, 0 skipped, DB 5, 0 leases, SDK `7.4.0`): log `sha256:88ed4bd05b1f29a83d289b121c6608bfb8bd18ae44fea81dccc880ebfe74e576`; zip `sha256:55f8cd27c1aafee08f7c85d926be6e92b4c357fc0442ab99fe05820429e89aba`
- **Release [`50532198683`](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50532198683) (attempt 1, `event: workflow_dispatch`, `head_branch: main`, `head_sha: 64ce0b4e19e4f89099aad36d5600b0d7fe25bdc9`, `conclusion: success`, `actor: jpiquot`, Builds `v6.22.2` `13b0e048675ee8e3aa2a97eaa9e322d87bad680c`, `lastTag: v8.2.0` -> `version: 8.2.1`, `2026-12-19T19:51:32Z`–`21:01:44Z`, 10/10 jobs green):**
  - All 3 CodeQL categories (`python` `155937061362` `sha256:2d86463f469bdb927e056be2fa96e9476f966da61875e6683f13903b52cd6de8`, `javascript-typescript` `155937061406` `sha256:1ed3b544738bb4d91c8ec740ffc23032eb1b4db0610096a3d9e4b81b5f6ff3a3`, `csharp` `155937061371` `sha256:b9a4b98feae334bfd7079bceae99c6a6074b45dfad66a8583db407c23648159a`) ran `build-mode: none`, `skip-queries: false`, and passed (`release CodeQL security gate passed; checked 1 alerts after SARIF processing`, 0 open high/critical alerts).
  - Folded-snapshot `nightly-hook` (`155937061344`, log `sha256:8076b5526974d23819bdfad12910f39ea8325af058b0686abd24df722c962e45`) passed in `37.08s` (`eventsSeeded: 500000`, `tenantsSeeded: 1000`, `snapshotsSeeded: 1000`, `coldCommandSeconds: 0.4870419`, `benchmarkPassed: true`, `fixtureDisposed: true`; artifacts `17330330179` `sha256:e335665073378721038ba5291529f08116d93fcf429917f58f10748dd01e2df7` and `17330305447` `sha256:8bef9d794bf6ba2580d526392a5b873dea8c1965e344f7677a25375da2cdf063`).
  - Remaining jobs: `resolve` (`155921008392`, `sha256:126c00f465ac21a64d8b9e66b66d97ec52e0a931dd9fc98ad548807543138952`), `version` (`155937061332`, `sha256:f588077efe371a61a615e670e78f428cc92101f27d486f0e191c7bd8493000b3`), `build` (`155937151656`, `sha256:e101ffc0693188195b2230c43f531a08fc4ed1d4fdcadada31ed6680c8dfa939`), `draft` (`155939472560`, `sha256:78cd4df60e30f96d4fc3f99389f52cba0835131cc9a3fc4e20309635079e6ffb`), `publish` (`155940509315`, `sha256:5f80f78e159f9d75aa4c8ca610fffcd173840f2db6ad58421751009a3b8dc05c`), `outcome` (`155940378779`, `sha256:5e7c52c3ed3b5929475a30985a63964d801e9fc6305b3742df6b5148a7c26bed`).
  - Release artifacts & assets:
    - `release` ([`17329931332`](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50532198683/artifacts/17329931332), 68,563,655 bytes): `sha256:9490a0236bedead040028122f27d07e6e742d8c785feb929c6afc34873cd2808`
    - `hexalith-release-outcome` ([`17330197270`](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50532198683/artifacts/17330197270), 280 bytes): `sha256:134fbdd7300a29a05e6cc4c67249410caab480777e70b44f91cb048568a718f4` (`outcome: published`, `draftId: 489440340`, `lastTag: v8.2.0`, `version: 8.2.1`, `sha: 64ce0b4e19e4f89099aad36d5600b0d7fe25bdc9`)
    - Release asset `hexalith-package-publication.v1.json` (`id: 907696511`, 3,860 bytes): `sha256:37a1c3abe293917a860b5f2e480d55b6c212c9bad98ee5d7487aed3044e6a810`

### Verified NuGet Package Digests (`8.2.1`, commit `64ce0b4e19e4f89099aad36d5600b0d7fe25bdc9`)

All five packages verified in `run-with-temp`: every `.nuspec` carries `version=8.2.1` and `repository/@commit=64ce0b4e19e4f89099aad36d5600b0d7fe25bdc9`; every non-signature member hash matches `hexalith-package-publication.v1.json` (`907696511`) across both unsigned `release` artifact `17329931332` and live repository-signed `.nupkg` archives on `api.nuget.org`; and all five live signed NuGet.org `.nupkg` SHA-256 digests match `archiveSha256`.

| Package ID (`8.2.1`) | Signed NuGet.org `archiveSha256` (`907696511`) | Unsigned Build `.nupkg` SHA-256 (`17329931332`) |
| --- | --- | --- |
| `Hexalith.Tenants.Aspire` | `3f77ecd2e384a4c4b4d41598d5de3d5347e5bba586c3950fb1530315c805a91d` | `335abcb5e0651416f67cdbafe2f39212c098e83a6c16d53c02618ac1527e95aa` |
| `Hexalith.Tenants.Client` | `c8f5cbf305ac6feaaf0d1e4ad81b1055350c9553e9a7039da2e2f982d79f358b` | `13df0d0d38987925ed004058ee6e16135fd238ade21c570c09dc596d3e36950c` |
| `Hexalith.Tenants.Contracts` | `52f9368f0cb0960567c5b63e695b2f30591d33023e00105e6b83d31d9dc0cf99` | `d2378cee1d72b3b37180239d31e362e6882f5bb1f6ef805296016ad9ddf4593e` |
| `Hexalith.Tenants.Server` | `3c2b784125a063952591af25f4927027561bb14f950d76e5bceb0ec611cdfb79` | `32c007d43abcd3a785908fb9f2b6a3c678dc3a04595ff790b76781acca59a3d6` |
| `Hexalith.Tenants.Testing` | `8bf4cba9e46b2db8c143c38c30667c63362cf73b3159b08a7a1e14ff3470cfda` | `90734a60633dbef240dd9386ad291bc23659796eb7ed4eb69d31c5ea27465a2b` |

### Verified Container Image Digest (`tenants:8.2.1`)

Extracted from `containers/container-10.tar` (68,423,680 bytes, SHA-256 `e8e1a6f6b82252b9fa85dfbc8c8e07e2a039eb0b8c38a38c150fb95364bff568`) inside `release` artifact `17329931332`:

- **Ref name:** `tenants:8.2.1`
- **OCI Image Index (`application/vnd.oci.image.index.v1+json`):** `sha256:5e97648241406d7ff53568672a057a06499fc251a05c2da2a44c29bb5678520f`
- **Child manifest (`linux/amd64`):** `sha256:fb884f7bdef941b80c420e60456c54aaef954b60fec76d6c5fa7388755fd5341`
- **Config digest:** `sha256:1365174209bf12940c4f348e4198136cce93c36967c8d3d3d68f211ba2fa6265`
- **Base image:** `mcr.microsoft.com/dotnet/aspnet:11.0-alpine` (`sha256:f7c26a053cfd40bc7e108a68b22e0aaa61e03d4b58012af4f1976012959fc04d`, SDK `11.0.101`)
- **OCI provenance labels:** `org.opencontainers.image.revision=64ce0b4e19e4f89099aad36d5600b0d7fe25bdc9`, `org.opencontainers.image.version=8.2.1`, `org.opencontainers.image.created=2026-12-19T20:42:44Z`, `org.opencontainers.artifact.created=2026-12-19T20:42:44Z`

## 7. Story 1.318 Builds Catalog Handoff (`v8.2.1`)

- **Selected immutable release:** `Hexalith/Hexalith.Tenants` `v8.2.1` (`id: 489440340`, peeled commit `64ce0b4e19e4f89099aad36d5600b0d7fe25bdc9`, descendant of stream-proof fix `87146c86d9dd2703d0bbda51d4d65639f0498558`).
- **5 NuGet packages (`8.2.1`):** `Hexalith.Tenants.{Aspire,Client,Contracts,Server,Testing}` (verified live signed NuGet.org archives matching release asset `907696511` `sha256:37a1c3abe293917a860b5f2e480d55b6c212c9bad98ee5d7487aed3044e6a810`).
- **Container image (`tenants:8.2.1`):** OCI Image Index `sha256:5e97648241406d7ff53568672a057a06499fc251a05c2da2a44c29bb5678520f` (`linux/amd64` `sha256:fb884f7bdef941b80c420e60456c54aaef954b60fec76d6c5fa7388755fd5341`).
- **Central Nightly proof:** Nightly [`50537355861`](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/50537355861) / Tenants [`50537577194`](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50537577194) passed (`nothing` on `64ce0b4e`, 3/3 CodeQL categories, 36.54s folded-snapshot hook); receipt in [tenants-v8-2-0-nightly-acceptance-receipt.json](tenants-v8-2-0-nightly-acceptance-receipt.json); scan cleanup split to `_bmad-output/initiative-cicd/deferred-work.md` feeding Story 1.23 (Decision 1A).
