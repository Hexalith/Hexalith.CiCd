# Tenants route worker preparation

Proposal only. Deliver the Tenants `.github/actions/authenticated-http/action.yml` wrapper to module `main` first. It invokes `authenticated-routes`, preserving matrix selection, test exit status, TRX and the always-run uploads of support-safe browser, catalog and bootstrap evidence. Then apply [the setup patch](Hexalith.Tenants.patch) in CiCd, regenerate the caller and configuration together, validate and deliver through normal ownership checks. Revert the setup split and rerender to roll back. The module wrapper can stay dormant.

## Supported today

Both matrices depend on successful main CI. Each entry keeps its own Ubuntu runner, checkout, serialized Release build, full Dapr initialization, fresh Redis, Aspire, Node 24.10.0, npm 11.6.1, tenant-audit workspace, APT, TLS trust and 45-minute timeout. Both use `fail-fast: false`. Main CI still installs browsers. Four route workers can omit Chromium. Anonymous UI checks denial over HTTP.

| Matrix | Profile | Redis DB | Class | Minimum | Chromium |
| --- | --- | ---: | --- | ---: | --- |
| authenticated-http | rest | 1 | AuthenticatedTenantsRouteTests | 8 | No |
| authenticated-http | persisted | 2 | AspireTopologyTests | 7 | No |
| authenticated-http | anonymous-ui | 3 | TenantsUiRouteSmokeTests | 6 | No |
| authenticated-routes | authenticated-ui | 4 | AuthenticatedTenantsUiRouteTests | 3 | Yes |
| authenticated-http | catalog-owner | 5 | SourceCatalogOwnerProfileTests | 1 | No |

The ordinary integration tier keeps DB0. Only persisted and catalog-owner enable projection workers. Only persisted includes the sample. The split preserves the unit and integration test inventory, diagnostics, coverage thresholds, dependency audits and publication controls.

## Render evidence

An isolated copy of CiCd `f162484bdeda1af35e0e51e2af43bd6ce55d455b` used Builds `v6.22.0` at `b3f1e2a9c67a0c974a022697707aab8cfb7a3247`. The two locked commands and `git diff --check` passed. The generated job configuration contained each profile exactly once. Inspection of the caller confirmed the two independent matrices, `needs: ci`, action mappings, timeouts and disabled fail-fast. The only other changed file was the setup source. All 67 remaining rendered files were byte-identical, including release and perimeter outputs.

```sh
git apply --check docs/proposals/tenants-ci-duration/Hexalith.Tenants.patch
git apply docs/proposals/tenants-ci-duration/Hexalith.Tenants.patch
uv run --locked --script --python 3.12 tools/render.py
uv run --locked --script --python 3.12 tools/render.py --check
git diff --check
```

| File | SHA-256 |
| --- | --- |
| Hexalith.Tenants.patch | `1a1c8a90c81f79b945e0aeb56a17442457037c36b2678c59ac04f1b7d1dfd984` |
| setup/Hexalith.Tenants.yml | `ede95635b17ffa0ae765dbb140b32d037eec1b1b7236697785da903938c3fa7d` |
| rendered/Hexalith.Tenants/.github/hexalith-ci.json | `c904a4a4b4b7399b89edd418e7162959b0b94d7a7c06e946a6d6a66b0921957e` |
| rendered/Hexalith.Tenants/.github/workflows/ci.yml | `bafee7228ef2bfa9bbe2a417fcba6cfb9aafe9c139fd44b66545ee6d5dd4a2ee` |

### Follow-up on Builds v6.22.1

The identical setup patch applied cleanly to isolated CiCd revision `d9d45962920442ed4c2d2791b3feb60574345fce`. The updated Builds tag resolved to `7f20f3d471439d1941fdad63098abf09fac43b06` from local Tenants Builds objects. Render, `--check`, the five-profile and setup comparisons, and `git diff --check` passed again. The same two generated files changed and the other 67 remained byte-identical relative to this revision. The setup and patch digests were unchanged.

| Updated output | SHA-256 |
| --- | --- |
| rendered/Hexalith.Tenants/.github/hexalith-ci.json | `ce107054fcaf2d3288c0bb2fdfe465c6efc6250105a3425f942cac16b18a2358` |
| rendered/Hexalith.Tenants/.github/workflows/ci.yml | `f70d93d5821a8e29309e0936fb7115a4566a83a3a061384fca95b40b96194ace` |

## Later shared contract

Today `tools/render.py` waits for the full CI call, and the Linux prepare action always calls `restore_and_build`. Earlier scheduling and build reuse require a separately qualified Builds release and CiCd renderer change. The patch above leaves both behaviors in force.

1. Expose a successful unit prerequisite that includes source checks, audited restore, serialized Release package build, every unit project, report verification and the after-unit product hook. A failed, cancelled, skipped or incomplete prerequisite must block all integration work. After success, run ordinary integration and the five isolated workers concurrently. Keep every failure visible and require all results, including the original integration hook, coverage and security checks, before CI succeeds.
2. Before product tests can modify outputs, seal an allowlisted snapshot of binaries, runtime manifests, static assets and required test build metadata with per-file sizes and SHA-256 digests. Publish only within the run, with bounded retention. Exclude credentials, environment files, private topology data, Redis volumes, Dapr homes, report directories and writable caches. Keep ordinary authorized test identities and generate new private backend material on every worker.
3. Bind a versioned receipt to repository, workflow and producer job, immutable artifact ID, exact checkout SHA and direct gitlinks, Builds tag and peeled commit, run ID and attempt, OS/architecture, SDK and runtime versions, Release configuration and package mode. Bind the exact restored dependency graph and package hashes, including producer revision and AppHost runtime evidence. Convey trusted artifact and manifest digests through the successful producer's job outputs. Compare these with the current worker identity, selected source and independently verified package inputs before executing any transferred code.
4. Refuse missing, duplicate, extra or mismatched identities and files. Reject links and paths outside the private extraction root. Verify archive digest before extraction, then file hashes, relocated runtime paths and the existing Tenants shipping evidence before tests. Mixed attempts require a fresh producer run. Never fall back to unverified bytes. Keep clean per-worker restore/build as the default until this opt-in contract is qualified and as the rollback mode.

### Receipt comparison example

This offline example checks equality against independently supplied trusted values and the payload digest. It illustrates the rejection rule only. No artifact transport, origin authentication or shared preparation behavior is implemented here.

```python
from hashlib import sha256

# Synthetic, trusted job outputs and consumer context.
archive = b"synthetic release build"
expected = {
    "repository": "Hexalith/Hexalith.Tenants", "run": "101", "attempt": "2",
    "source": "a" * 40, "sdk": "11.0.100", "configuration": "Release",
    "gitlinks_sha256": "b" * 64, "package_graph_sha256": "c" * 64,
    "archive_sha256": sha256(archive).hexdigest(),
}

def matches(receipt, payload):
    return receipt == expected and sha256(payload).hexdigest() == expected["archive_sha256"]

assert matches(dict(expected), archive)
for field in expected:
    assert not matches({**expected, field: "other"}, archive), field
    assert not matches({k: v for k, v in expected.items() if k != field}, archive), field
assert not matches(expected, b"changed")
assert not matches({**expected, "unknown": "extra"}, archive)
print("1 matched, 20 refused")
```

The example returned `1 matched, 20 refused`, including separate changes and omissions for source, run and attempt. A real release of this contract also needs cross-job substitution, tampering, path relocation and negative scheduling tests in the owners' suites.

## Hosted qualification

Compare against [the 61m31s rerun](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/50425032248) after delivery. Report wall time from queue entry through the last required verdict and aggregate runner minutes separately. Break down queue, checkout, restore, build, browser setup, tests and uploads by profile. Confirm every original case, diagnostic and artifact, zero skips and all gates. Reassess the 30–35 minute target using hosted runs. Enable shorter browser cadence only after 25/25 cases pass without rate-limit failures on fresh DB4 workers in both HTTP-first and browser-first order.

### Browser trial

The local profile stopped at the shared CI job identity check after package and host verification. It could not prove a new job-bound Dapr/Redis lifetime for either order. The default `combineListViewports` therefore keeps the two waits between list viewport groups. The admission decision ignores any session-supplied qualification flag.

For owner qualification, use two disposable, independently prepared CI workers on the same candidate. In a trial copy only, pass `true` as the second argument to `combineListViewports(session)` in `validate-authenticated-live-routes.mjs`. Use a temporary xUnit orderer for the authenticated UI class to put the protected HTTP method first on one worker and the live browser method first on the other. Keep the ambiguous-tenant test, the shared fixture and all three method bodies. Record the trial diff. Build each copy in serialized Release package mode and run `python3 scripts/run-product-integration.py --profile authenticated-ui` once per worker. Use the actual Builds initialization receipt and new DB4 volume on each worker.

Confirm the order from TRX and the one-seed and two-seed paths from bounded test diagnostics. Check all three results, all 25 browser cases, absence of rate-limit failures or cancelled admission waits, and the original evidence uploads and cleanup. Retain the gap between native read tests and both earlier browser gaps. Only after both trials pass should the owner enable the default in source, update the default-cadence test and remove the temporary orderer. Missing or uncertain evidence leaves the full cadence in force.
