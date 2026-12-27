---
title: Read-only hosted verification for Tenants 8.3.0 and EventStore 8.1.0
source: User request in Hexalith.CiCd (2026-12-27); decisions 1A + 2A + 3A + 4A approved
references:
  - .github/workflows/verify-option-b1.yml
  - tools/verify_option_b1.py
  - tools/tests/test_verify_option_b1.py
  - docs/verify-option-b1.md
  - tools/check_app_inventory.py
  - tools/check_global.py
---

## Intent & Invariants

Add a manual, read-only GitHub-hosted verification workflow (`verify-tenants-8-3-0-eventstore-8-1-0.yml`), Python verifier (`tools/verify_tenants_8_3_0_eventstore_8_1_0.py`), offline unit test suite, and operator runbook for the fixed combination **Hexalith.Tenants 8.3.0** (`af1710e947f07d5ce9246f918215cc526302d271`) and **Hexalith.EventStore 8.1.0** (`9a7bdde3d0a35aca1f08101754628cdf54eaeacf`). The workflow verifies public immutable GitHub releases and build/publish provenance, clean NuGet.org package restoration on `.NET SDK 11.0.101`, and OCI image pulls from `registry.hexalith.com`, emitting only a redacted JSON receipt with automated clearance withheld pending independent human review.

- **INV-1 (Read-only, non-App trust boundary):** The workflow shall operate with `permissions: {}` at workflow scope, `permissions: { contents: read }` at job scope, `cache-mode: none`, and zero references to `environment: cicd-app` or `HEXALITH_CICD_APP_PRIVATE_KEY`.
- **INV-2 (No automated clearance):** Every receipt written by the workflow or verifier shall set `clearance` to `"withheld"` and `reviewer` to `"pending independent review"`, regardless of whether `automated_result` is `"passed"` or `"incomplete or failed"`.
- **INV-3 (Redacted telemetry and receipt):** The verifier shall never write credentials, `Authorization` headers, tokens, personal identifiers, raw HTTP response bodies, or raw subprocess/transport exception messages to the JSON receipt, stdout, or `GITHUB_STEP_SUMMARY`.
- **INV-4 (Strict registry transport):** Every registry request shall use HTTPS GET directly to `registry.hexalith.com` with Basic authentication, never follow HTTP redirects, never retry failed responses, never use a local container daemon or image store, and validate streamed SHA-256 digests and sizes against `Docker-Content-Digest` and manifest descriptors.
- **INV-5 (Strict GitHub token scoping):** When `GITHUB_TOKEN` is present for public GitHub API rate-limit headroom, the verifier shall send it only to `https://api.github.com` and shall never forward it across HTTP redirects or to non-API hosts (such as release asset download URLs).
- **INV-6 (No unintended mutation):** `.github/workflows/verify-option-b1.yml`, `tools/verify_option_b1.py`, `tools/tests/test_verify_option_b1.py`, `docs/verify-option-b1.md`, `tools/app-workflow-policy.json`, and all 7 pre-existing uncommitted working-tree edits shall remain untouched.

### Out of scope
- Confirming or modifying Registry Operations ACLs or organization secrets (`HEXALITH_REGISTRY_PULL_USERNAME`, `HEXALITH_REGISTRY_PULL_PASSWORD`) — remains a human pre-dispatch check documented in the runbook.
- Downloading private-access cross-repository Actions artifact ZIPs (`17996026881` / `17981629945`) via `cicd-app` tokens.
- Deploying, bootstrapping, or starting any Tenants or EventStore runtime containers.
- Delivering module changes or modifying `setup/`, `templates/`, `rendered/`, or `builds-version`.

### Must not change
- `.github/workflows/verify-option-b1.yml` and all other existing Option B1 files.
- `tools/app-workflow-policy.json` (the new workflow must not become an App consumer).
- Any existing `rendered/`, `setup/`, or `templates/` files.

## Requirements

- **REQ-01 (Hosted dispatch boundary):** WHEN the workflow is dispatched, the workflow job and verifier shall accept execution only on `Hexalith/Hexalith.CiCd`, `refs/heads/main`, `workflow_dispatch`, `github-hosted`, `Linux`, and `X64`, and shall refuse any other repository, ref, event, or runner environment before making network calls.
- **REQ-02 (Pre-checkout withheld receipt and attempt binding):** WHEN the job starts, the workflow shall seed a withheld receipt at `$RUNNER_TEMP/tenants-8-3-0-eventstore-8-1-0.json` before checkout, bind the receipt during `init` to exact `run_url` (including attempt) and `workflow_sha`, reject reuse across different runs or attempts, and upload only that single JSON file as artifact `tenants-8-3-0-eventstore-8-1-0-<run_id>-<attempt>` with `retention-days: 30` and `if-no-files-found: error`.
- **REQ-03 (Pinned actions and sparse checkout):** The workflow shall pin every third-party action to a full 40-character commit SHA matching repository standards (`actions/checkout`, `actions/setup-dotnet`, `actions/upload-artifact`), check out only `/tools/verify_tenants_8_3_0_eventstore_8_1_0.py` at `${{ github.sha }}` with `persist-credentials: false` and `submodules: false`, and execute the verifier with `python3 -I`.
- **REQ-04 (GitHub immutable releases and provenance — Tenants 8.3.0 & EventStore 8.1.0):** WHEN the `release` stage runs, the verifier shall verify both modules independently against the public GitHub API:
  - `Hexalith/Hexalith.Tenants` tag `v8.3.0`, peeled commit `af1710e947f07d5ce9246f918215cc526302d271`, CI run `52153999707` (`.github/workflows/ci.yml`, `push`, `completed`/`success`), Release run `52159776151` (`.github/workflows/release.yml`, `workflow_dispatch`, `completed`/`success`), publish job `161293150669` (`run_id == 52159776151`, `name == "publish"`, exact `head_sha`, `completed`/`success`), and audited payload metadata `17996026881` (`name == "release"`, `digest == "sha256:aac4641ff2251e45c2348a5ac6663b21e328683f64e5c0a5647506974e946b24"`, `expired == false`, `workflow_run.id == 52159776151`, `workflow_run.head_sha == af1710e947f07d5ce9246f918215cc526302d271`).
  - `Hexalith/Hexalith.EventStore` tag `v8.1.0`, peeled commit `9a7bdde3d0a35aca1f08101754628cdf54eaeacf`, CI run `52120616177`, Release run `52123890191`, publish job `161181959744`, and audited payload metadata `17981629945` (`name == "release"`, `digest == "sha256:206cf261c5133ef49d4a5c0647fb14489073e407a227ed252f2d811e281cf56b"`, `expired == false`, `workflow_run.id == 52123890191`, `workflow_run.head_sha == 9a7bdde3d0a35aca1f08101754628cdf54eaeacf`).
  - For each release, require `tag_name`, `draft is False`, `prerelease is False`, `immutable is True`, `author.login == "github-actions[bot]"`, non-empty `published_at`, release body markers (`hexalith-release`, `hexalith-release-run`, `hexalith-release-artifact`, and `hexalith-release-containers` listing `tenants,tenants-api` for Tenants and `eventstore` for EventStore), and public release asset `hexalith-package-publication.v1.json` (bounded read, verified against asset digest when present, matching `schema`, `repository`, `sha`, `version`, `artifactId`, `artifactDigest`, `artifactRun`, and for Tenants the pinned `Contracts` and `Server` archive SHA-256 values).
- **REQ-05 (Clean NuGet.org restore on .NET SDK 11.0.101):** WHEN the `packages` stage runs, the workflow shall provision `.NET SDK 11.0.101` (`cache: false`), and the verifier shall restore `Hexalith.Tenants.Contracts` `[8.3.0]` and `Hexalith.Tenants.Server` `[8.3.0]` targeting `net11.0` with `global.json` (`11.0.101`, `rollForward: "disable"`), a temporary `NuGet.Config` containing only `https://api.nuget.org/v3/index.json` and cleared `fallbackPackageFolders`, empty per-run package/HTTP/scratch/plugin/CLI cache paths, and `--no-http-cache --force --disable-parallel`.
- **REQ-06 (Restored package archive & dependency verification):** WHEN `dotnet restore` succeeds, the verifier shall confirm `obj/project.assets.json` used only `https://api.nuget.org/v3/index.json` and the single temporary package folder, resolved both Tenants `8.3.0` packages, and resolved all five `Hexalith.EventStore.*` dependencies (`Client`, `Contracts`, `DomainService`, `Server`, `ServiceDefaults`) strictly at `8.1.0`; and shall verify the restored `.nupkg` archives for:
  - `Hexalith.Tenants.Contracts` `8.3.0`: exact SHA-256 `8a62d33af4da1462619fcbbebe77d66335c697cae28e0d791ca3710f3e4eed2e`, nuspec id/version, repository URL `https://github.com/Hexalith/Hexalith.Tenants`, commit `af1710e947f07d5ce9246f918215cc526302d271`, and direct EventStore dependency `Hexalith.EventStore.Contracts` `8.1.0`.
  - `Hexalith.Tenants.Server` `8.3.0`: exact SHA-256 `dde3ec8f821dc4e0edd4eb2e3f6f3d6c3e2f421c2294749cb0bf168fb8bb1592`, nuspec id/version, repository URL `https://github.com/Hexalith/Hexalith.Tenants`, commit `af1710e947f07d5ce9246f918215cc526302d271`, and all five direct EventStore dependencies at `8.1.0`.
- **REQ-07 (Tag-to-index resolution and linux/amd64 child pull):** WHEN the `images` stage runs, the verifier shall fail before network calls if `REGISTRY_PULL_USERNAME` or `REGISTRY_PULL_PASSWORD` is missing/blank or username contains `:`, and for each of `tenants:8.3.0`, `tenants-api:8.3.0`, and `eventstore:8.1.0` shall:
  - Fetch `/v2/<repo>/manifests/<tag>` accepting OCI Image Index / Docker Manifest List media types, require an index/manifest-list response (`schemaVersion == 2`, non-empty `manifests` array), and verify the streamed SHA-256 digest against `Docker-Content-Digest`.
  - Select the unique `linux/amd64` non-attestation child descriptor (ignoring `unknown/unknown` or `vnd.docker.reference.type == "attestation-manifest"` entries; failing if zero or more than one `linux/amd64` image descriptor exists).
  - Pull `/v2/<repo>/manifests/<child_digest>` by full `sha256:...` digest, require a v2 child image manifest with non-empty `layers`, verify the config blob (`os == "linux"`, `architecture == "amd64"`) and every layer blob (streamed SHA-256 and exact byte size), verify OCI labels `org.opencontainers.image.source`, `version`, and `revision` (`Hexalith.Tenants` / `8.3.0` / `af1710e9...` for `tenants` and `tenants-api`; `Hexalith.EventStore` / `8.1.0` / `9a7bdde3...` for `eventstore`), and record `parent_index` and `child` digests separately in the receipt.
- **REQ-08 (Distinct `tenants-api` host identity):** WHEN both `tenants:8.3.0` and `tenants-api:8.3.0` image checks succeed, the verifier shall require `tenants-api:8.3.0`'s `linux/amd64` child digest to differ from `tenants:8.3.0`'s `linux/amd64` child digest, shall verify `tenants-api:8.3.0`'s OCI config `Entrypoint`/`Cmd` references `Hexalith.Tenants.Api.dll` (and `tenants:8.3.0`'s `Entrypoint`/`Cmd` references `Hexalith.Tenants.dll` and does not reference `Hexalith.Tenants.Api.dll`), and shall record this distinctness and host check result in the receipt.
- **REQ-09 (Audited payload container digest comparison when present):** WHEN comparing resolved image digests against the audited public publication payloads (`17996026881` / `17981629945`), IF container digest entries are present in the public publication payload for a repository, THEN the verifier shall require exact match for every supplied parent/child digest and fail on mismatch; OTHERWISE the verifier shall record `payload_digest_comparison: "not_present_in_public_payload"` explicitly in the receipt without fabricating a match.
- **REQ-10 (Fail-closed completion and summary):** WHEN the `finish` stage runs (`if: always()`), the verifier shall mark `automated_result` as `"passed"` only if `PRIOR_STATUS == "success"`, every expected check key (`release_tenants`, `release_eventstore`, `restore`, `Hexalith.Tenants.Contracts`, `Hexalith.Tenants.Server`, `tenants`, `tenants-api`, `eventstore`, `tenants_api_distinct`) passed with valid structured proof fields, and `tenants-api` child digest differs from `tenants` child digest; otherwise it shall mark `"incomplete or failed"`, exit non-zero, and still write the redacted receipt and `GITHUB_STEP_SUMMARY` with clearance withheld.

### Key edge & failure cases

| Case | Expected behavior |
| --- | --- |
| Missing/blank pull secret or `:` in username | Fail all image checks before any HTTPS connection; never leak values. |
| Registry HTTP 301/302/307/401/403/404 or transport `OSError` | Stop immediately without redirect or retry; record fixed reason (`Registry <kind> HTTP <code>` or exception type name); zero secret/body leakage. |
| Tag returns a single-arch manifest instead of an OCI index, or 0 / >1 `linux/amd64` descriptors | Fail that image check with fixed `Mismatch` reason. |
| `tenants-api:8.3.0` child digest equals `tenants:8.3.0` child digest, or `Entrypoint`/`Cmd` lacks `Hexalith.Tenants.Api.dll` | Fail host/distinctness check and keep `finish` non-zero. |
| Public publication payload includes a `containers` digest that differs from registry | Fail comparison check (`payload_digest_comparison` mismatch). |
| Public release has `immutable: false`, wrong author, wrong artifact digest, or failed CI/publish job | Fail corresponding `release_*` check. |
| `dotnet restore` fails | Record `restore` failure, leave NuGet package archive checks `unrun` (not falsely passed), and fail `finish`. |
| Step failure or interruption mid-run | Preserve partial receipt with remaining checks `unrun`, run `finish` + `upload-artifact` under `if: always()`, keep `clearance: "withheld"`. |

## Verification

1. **Offline behavior tests** (`tools/tests/test_verify_tenants_8_3_0_eventstore_8_1_0.py`, modeled on `tools/tests/test_verify_option_b1.py`, run via `python3 -B tools/tests/test_verify_tenants_8_3_0_eventstore_8_1_0.py -v`):
   - Dispatch boundary & cross-attempt receipt rejection (`REQ-01`, `REQ-02`).
   - Missing secrets, HTTP 307/401/403, transport errors, and zero credential/token/body leakage (`INV-3`, `INV-4`, `REQ-07`).
   - Full tag -> parent OCI index -> `linux/amd64` child manifest -> config -> layer pull flow, including attestation-descriptor skipping, single-arch/zero-match/multi-match index rejection, digest/size/platform/label/layer-byte mismatches, and separate parent/child recording (`REQ-07`).
   - `tenants-api` vs `tenants` child digest distinctness and `Entrypoint`/`Cmd` (`Hexalith.Tenants.Api.dll` vs `Hexalith.Tenants.dll`) validation (`REQ-08`).
   - Both Tenants `v8.3.0` and EventStore `v8.1.0` immutable release, tag peeling, CI/Release runs, publish job, artifact metadata, body markers, and `hexalith-package-publication.v1.json` checks, plus strict non-forwarding of `GITHUB_TOKEN` to non-API URLs (`INV-5`, `REQ-04`).
   - Audited payload container digest comparison: both absent (`not_present_in_public_payload`) and present (matching passes, mismatched fails) (`REQ-09`).
   - Clean restore `project.assets.json` validation (feed, single cache folder, Tenants `8.3.0`, all 5 EventStore `8.1.0` packages) and `.nupkg` SHA-256 + nuspec validation, plus restore-failure handling (`REQ-05`, `REQ-06`).
   - `finish` fail-closed enforcement, `PRIOR_STATUS` gating, and invariant `clearance == "withheld"` (`INV-2`, `REQ-10`).
2. **Repository checks** (run locally after implementation on the feature branch):
   - `uv run --locked --script --python 3.12 tools/check_app_inventory.py` (`INV-1`, `INV-6`).
   - `python3 -B tools/tests/test_repository_inputs.py -v` and `python3 -B tools/tests/test_verify_option_b1.py -v` (`INV-6`).
   - `actionlint` and online `zizmor` against `.github/workflows/verify-tenants-8-3-0-eventstore-8-1-0.yml` (`REQ-03`, `INV-1`).
   - `git diff -- .github/workflows/verify-option-b1.yml tools/verify_option_b1.py tools/app-workflow-policy.json` empty (`INV-6`).
3. **Live read-only checks (non-mutating):**
   - Run the verifier's `release` checks directly against live public GitHub API (`Hexalith.Tenants v8.3.0` and `Hexalith.EventStore v8.1.0`) to confirm real-world response parsing succeeds end-to-end.
   - Hosted registry pull (`images`) and hosted `.NET 11.0.101` workflow dispatch cannot execute locally without registry credentials / `main` merge and will be recorded as `NOT VERIFIED` locally pending hosted dispatch after Registry Operations confirms pull-only ACL coverage.
