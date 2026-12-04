# Story 21 local pin-recovery qualification

The approved two-pin repair makes the inputs available from local Git
objects. It does not unblock native qualification or adoption. Nothing in
the Parties checkout or its owned perimeter was changed.

## Exact inputs

| Input | Commit | Tree |
| --- | --- | --- |
| Local Parties source | `199dcdde41617715b3175b29f9b1f7ebf8cb7a75` | `14b65c97c32a4358c56e2ce9f094c1b06ddf664d` |
| Locally recorded Parties `origin/main` | `e69377e90307d289690bd8f4db1d866d93565aff` | `229c9774e2fbe35e9278918998006c0edca423f3` |
| Proposed restored Parties Builds pin | `27599b9eddc5dbef8f7dac206e3a725aaac79a00` | `009ed97efce15c78870d506b03fd35771d18d76a` |
| Proposed restored Parties McpCli pin | `f542d349478a54daf92782463ce591369a42bcca` | `b16d289aa8df4b63e72452795d072c60cd94fefb` |
| Parties-pinned Memories | `ab6bbfa63c7c5ec4169672c0a8263af18b8bae64` | `bfbbe74ce9e230e57b5f083a440ebfb6c076d55c` |
| Selected CiCd Builds `v6.13.1` | `f484b4f1f0b0c614ceca920e11a34cc46b4f9a51` | `5e2c8f8cdf760777d4b2f6d8c671d1d5f6176ffd` |

A disposable standalone checkout sourced all direct inputs from existing Git
objects. Its private index changed exactly the two mode-`160000` gitlinks
from the [approved pin recovery proposal](../../../../../docs/proposals/parties-builds-pin-recovery-20261204.json).
Over the local Parties head, the result tree is
`d1464178428d3fcd3e54e5ea1be310c75139efaf`. This is not a delivered owner
change or a fresh main readback. The real checkout still records the original
Builds `3357264070ffe41a71d30cadec71a19edd723e40` and McpCli
`4d467f39f141ca8696ed90aff34ad136f494778f` gitlinks.

## Local results

- The repaired tree's standalone Release package build on SDK 11.0.100 with
  explicit EventStore 5.3.1 and the current Parties default Tenants 8.1.2
  refused restore with `NU1109`. Tenants' packages require EventStore
  5.7.1 or later. This result is scoped to the current Tenants cohort and
  does not invalidate the [earlier matching-cohort qualification](continuation-2026-11-27.md).
  Build log SHA-256 `c078998b612ea52dae1030a519f255cad21206bf3ca2640eb6d8e77704a57d93`.
- Commit `5f443d10b3f18f7944690293b6acc9f07ffbde57` restored two standalone
  lifecycle build exclusions. A second disposable tree,
  `98fae19ae176efbb44b9b209db82a9e9173286d2`, removed those two exclusions
  and updated their solution-test expectation on top of the restored pins.
  The audited default Release package build failed with 0 warnings and 1
  error. The pinned Memories.Server compiles against the published
  Memories.ServiceDefaults 4.1.4, which lacks `RedisClusterTopologyReader`
  (`CS0103`). The defining source commit
  `2189bf4afbd3c8f30730cdbb807c1b1d10b57891` is not in the local
  Memories `v4.1.5` tag either. Build log SHA-256
  `345ef0991fb1d4c14656147fb63276164a2ebc5a84f2495c9a643a7320ce8b77`.
  The eight focused solution graph tests passed (SHA-256
  `fa91436c0a8929ebef6a89be7c85a764f3c1bbeac6520dd392c8abee59ba6708`),
  but do not validate the full build. The exclusion change was not retained.
- On the same disposable tree, the focused audited Release package UI build
  passed with 0 warnings and 0 errors (SHA-256
  `abb5b07f514a2d31fd5b84d6ed20410d315cf1e07091981f279d34b2adc51c7a`).
  Node 26.13.1 and npm 11.20.0 installed the locked workspace offline.
  The 23 browser configuration cases and TypeScript check passed. The hook's
  Chromium command ran against the real prebuilt UI without recompile or
  restore. All 84 accessibility, portal and picker cases passed, with no
  skips (SHA-256
  `b189b31df302d97491d0b0923ec4126e539e747e73ffb5ccb5a50ffd7f9412b8`).
  The standalone solution and its graph test are the only product files
  differing from the repaired tree.
- A production call to `runner_owned_project` from the selected Builds
  `ci_pipeline.py` blob `43bb5afdd5e80674d691f5a42449f0c2947f8912`
  refused the exact Parties declaration
  `f14d6c308108a7509cad1e35c88bb8255e17dea2` with
  `shared runner-owned integration requires one native package profile with no unpaired source projects`.
  Parties declares `platform-package`, `lifecycle-package` and
  `attached-lifecycle-package`. The current shared stage and its finalizer
  support just one runner-owned integration, even though its producer can
  seal multiple profiles. Output SHA-256
  `757ed7f4c5f11e5e015e8d6bd231a311d11990b8a49475ce3b216b7f53b089b3`.
- CiCd `a43085ae85939e4e3cf92f6d1838e5fe77a03507` passed the locked
  offline renderer parity check with empty output. This checks the existing
  registry, which does not include Parties.

The pin proposal still needs separate owner delivery and exact-input
publication qualification. Keep the existing hooks dormant until the
Memories package boundary, the [EventStore owner source edges](continuation-2026-12-04.md)
and the shared multi-profile integration path can be qualified end to end.
AD-21 settings, registration and render, adoption, scoped cleanup, hosted
CI and the post-adoption nightly remain unverified. No remote Git/GitHub
operations, registration, publication or administration took place.
