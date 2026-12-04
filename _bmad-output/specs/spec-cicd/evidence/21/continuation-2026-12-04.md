# Story 21 local preparation, 2026-12-04

## Decision

Keep the migration in progress. The dormant after-unit hook now runs the
cross-owner Platform declaration, the product observation contract tests and
the previously prepared browser suite. No shared workflow enabled it in this
session. The existing legacy workflow callers retain their files until App
delivery replaces them. Removing those files now would break the current CI
and release jobs, not just remove obsolete gates.

The legacy release publisher explicitly requested `linux-musl-x64` and
`linux-musl-arm64`. Those defaults were absent from the projects consumed by
central release discovery. Declare both RIDs for the three publishable hosts in
product-owned metadata without overriding caller RID choices. The SDK test
evaluates `ComputeContainerConfig` on each actual product project and asserts
the repository and both RIDs. Existing source, version and created-time
validation is unchanged.

## Inputs

| Input | Commit | Tree |
| --- | --- | --- |
| CiCd checkout | `b093e89471ce4a2edca3ca160e17620cdab376e3` | `f0c22b05b1c128741bce06fa149e09bde740fe2f` |
| Parties local `main` and `origin/main` tracking ref | `e69377e90307d289690bd8f4db1d866d93565aff` | `229c9774e2fbe35e9278918998006c0edca423f3` |
| Selected Builds `v6.13.0` | `46ccf74424acb17366f556aec3222ad2b6c8d99f` | `5945a55fa2e572228d6ab8dd0f3cfbe793d444c8` |
| Parties-pinned Platform | `5e513e0f8802f371b9e91489afad5a33c1304e31` | `7acd6e4ffd3b6f2d0d1727933d70c1bdf45bda36` |
| Parties-pinned EventStore | `e8be0f942e387b59485b41d71259cf72a5fb7d8d` | `3e9f5fdef1bf1f9441c43fc9eda91c4fa5d9b0f6` |

The uncommitted Parties candidate tree is
`cbf201aac5086e9cd5973894ce0d2c009ef5ba32`. The disposable index's full-index
patch SHA-256 is `5a004cb78e3a5a4c34cdbd26d59497ab3e0aee06cdff56b305547a89b052af73`.
Only the product hook, project metadata, product scripts/tests and active
documentation differ. The owned workflow, config, instruction and gitlink
bytes and modes are unchanged.

The pinned tool `Hexalith.Builds.Module.Cli` `6.12.4` reports
`prepare-native-build` in its actual help. Local package SHA-256
`ecbd9e355b6bb48ddeace251d245ba5db1aa9508474097e9ee9baa58daf6940d`.
The selected Builds CI pipeline blob `46fab67cf99de40e832c9dac777f9386b423a616`
exports the receipt and independent digest. Pinned Platform model blob
`952388b12b52abaaa4fb77775ed9f964e01c61f1` includes `ComposePreparedRun`. This
supersedes the November observation that the tooling does not have a prepared
entry point. It does not establish a successful prepared package run.

## Qualification

- CLI `validate` passed for the exact Parties declaration and its committed
  EventStore, Tenants and Memories declarations in a disposable standalone
  checkout. The four retained Python suites passed 66 cases (log SHA-256
  `b26a656060a17fde6300429a903ff0f0824796bcae9ac0ad68265c05de373c0b`),
  including strict declaration rendering and synthetic product observation
  controls. They do not execute live native cases. The legacy integration
  discovery pattern independently passed 94 cases (log SHA-256
  `c848150d7867445c3fca1dbcb9a2b6521bcd0c91756187b1bd2ed84696ea7e67`).
  Actionlint passed on a disposable caller of the updated composite. The
  selected Builds audit and custom-action lint passed on the exact candidate
  tree, including locked npm installation and signature verification.
- The Release package build of `Hexalith.Parties.Ci.Tests` completed with zero
  warnings or errors and audit on (log SHA-256
  `d7ec4fc65439f29838814a1285afaaeffcc2c5aeb854df4fa388a89915ca1493`).
  The complete `ContainerProductTests` class passed 25 cases with no skips
  (log SHA-256 `f66621bdc362ed2c939007fc65b6661a015af1b45fc420127842ee938310944e`).
- The locked offline CiCd renderer parity check exited 0 with empty output.
- CiCd local action discovery selected ten candidate sources instead of two
  and introduced no new errors after the declaration and observation loaders
  switched to static imports. Six existing diagnostics remain. Three concern
  the browser hook's npm calls with a tracked `.npmrc`, and three concern
  subprocess working-directory or option resolution in the browser asset
  verifier. This is a differential discovery result, not a passing full
  cross-module duplicate scan. The browser check and its package lock remain
  unchanged.

The local container probe used committed Parties source plus the candidate RID
metadata and the selected Builds flags and Props. It performed audited package
restores, generated both SDK OCI payloads per host, and combined and inspected
them with the selected Builds release parser. Each passed identity, platform,
source `e69377e90307d289690bd8f4db1d866d93565aff`, version `4.1.0`, and publisher
time `2026-12-04T12:00:00Z` checks. That time is a controlled publisher input,
not an observed release time. Nothing was pushed to a registry.

| Verified combined OCI archive | SHA-256 |
| --- | --- |
| `parties` | `c4b8e77afe785736dc8b7bc452992293e4e2457302f2a221a02b4085b2ed7fc3` |
| `parties-mcp` | `3a495927a471efc99898e7a5e8904d3670ff7c4219e0449aab48e09c04672600` |
| `parties-ui` | `84214e0a519dd06e73219b1353faf8be2f5b656939f9c10c7867c9e943c661ba` |

## Remaining cutover work

- The exact current legacy owner emission graph still pulls ordinary source
  libraries in Release package mode with the published-host selector and
  EventStore 5.8.0. AppHost references Aspire (normalized evaluation SHA-256
  `8592825e95190553edd49d474042291746391a503fb898c98bdd52de7eaa3362`),
  Aspire references Contracts, Client and ServiceDefaults
  (`6eb725ad199a7fd8d5c98f382d8938bacfc7403d8a0322cbd1341f9ab5b3b877`),
  and the executable references Gateway
  (`e4e788c7d9adf64aaec7dcef88628b66804bca7d3c2b20d4dcef126825dc9719`).
  Do not use this route in the package hook. Qualify the prepared package
  closure and all three native profiles, including real attachment and cleanup.
- The recorded direct Builds `3357264070ffe41a71d30cadec71a19edd723e40`
  and McpCli `4d467f39f141ca8696ed90aff34ad136f494778f` were not available
  from the local object stores checked for exact-input standalone qualification.
  This is a local availability result, not a finding about the remotes.
- No fresh remote-main or maintainer settings readback occurred in this local
  execution. Installation selection, exact AD-21 settings and order,
  registration/render, hosted CI, immutable-release and legacy-grant changes,
  the adopted checker, and the next authenticated module nightly result remain
  unverified. No publication or owned-perimeter edit was attempted.
