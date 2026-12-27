# Parties EventStore 8 qualification, 27 December 2026

**Builds delivered. Platform source qualified. Parties intake pending.** Keep the [migration gates](../../../../initiative-cicd/tickets/epic-cicd/epic-cicd.md#remaining-parties-acceptance-gates) open. This follows the [earlier requalification](parties-requalification-2026-12-27.md).

## Central delivery

[PR 48](https://github.com/Hexalith/Hexalith.CiCd/pull/48) passed [hosted validation](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52105683438) and merged as `8239e85d15e46583b5553cf35640c634f283b72c`. [Delivery 52107944345 · 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52107944345) advanced all 13 modules. [Delivery artifact 17976367584](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52107944345/artifacts/17976367584) has ZIP SHA-256 `2ebc39a0719af7c01ba3178785ec8f475360864c78e8d45fa045509cf6f6427c`.

Parties `7026ba7e3d5f3a5e519e63d6c0b497c406b8baac` matches the CI and release callers, configuration and Dependabot blobs in rendered tree `a9c4f9637e7ddb25d81bc09fb7a4541f4d8328bb`. Its gitlink, CLI 6.25.0 producer and Platform v2.33.0 select [Builds v6.25.0](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.25.0) at `4abb324547789db4f304f0a56fda67b3f90f1866`. The catalog defaults to EventStore 8.0.0. [CI 52110670165 · 1](https://github.com/Hexalith/Hexalith.Parties/actions/runs/52110670165/job/161132687943) compiled and failed Stage 2 native preparation with HXW013 on Platform v2.32.0. Log SHA-256 `9a5cc512128c6e36bc0413cdcec1b862c6c869efdc3580723597e0c4b4b458e5`.

## Platform source qualification

[Release v2.33.0](https://github.com/Hexalith/Hexalith.Platform/releases/tag/v2.33.0) (499574268) was published at 13:19:21 UTC. The remote tag, fetched tag, workflow checkout and source receipt agree on `504e7ebf429db1c8c3ef6599db01f528dcb1c13d`, tree `aaf0dd00ff3c8ae0bc038d450e86cd2266f147d5`. GitHub reports the release as mutable. Recheck the tag against this commit at intake. The earlier [f3112902 publication](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52111085943) refused with `main-advanced`.

| Run and attempt | Verified artifact | ZIP SHA-256 |
| --- | --- | --- |
| [Tuple 52107722644 · 1](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52107722644) | [17977773092](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52107722644/artifacts/17977773092) | `3c4f0dc0ec7e238ec780973c7672ec2b845bd625e735f568f9ccc574e2654abd` |
| Host evidence, same run | [17975258592](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52107722644/artifacts/17975258592) | `5814c79d0de9e9b63c46458664b1c453c66bff92a82f2304a18f8dfaac376138` |
| [Binding 52107722656 · 1](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52107722656) | [17976370019](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52107722656/artifacts/17976370019) | `be8852373e06d3abcd851e783dbfd61fbf5aa1463884fc749861b3d48db7f4b5` |
| [Publication 52114365252 · 1](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52114365252) | [17978430696](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52114365252/artifacts/17978430696) | `ab49baec5616bc5853960ffa1d294dff4c6ad220a90ad66aa5b99730477e630c` |

Both qualifying attempts match the publication receipt. Current, base and extension suites selected EventStore 8.0.0 and passed 488, 29 and 27 tests respectively with zero skips, errors or unexecuted tests. Source publication explicitly leaves native, candidate and story acceptance open.

All four Platform owner gitlinks matched the tuple binding (SHA-256 `8de6274c3a76d590d98326eab152fa416fbb5dda41aa401f9184bdc9df439340`). The declaration provenance digest matched. The owner lock (SHA-256 `11d50edf0829c9edfa2c0c7e6774a694fa014128d5d53490a7eedb7f9c4819f0`) matched the versions and archive SHA-512 hashes for EventStore Client, Contracts, DomainService and ServiceDefaults 8.0.0, Tenants Client and Contracts 8.2.6, Memories Client.Rest and Contracts 4.3.0 and McpCli.Abstractions 6.0.4. NuGet signature verification passed for all nine and the CLI. The CLI validated the existing direct declarations. Parties still uses the older EventStore development source. Verify native owners, loaded assemblies and images on the intake commit.

## Preflight and decision

All five prior CodeQL alerts were fixed. Seven SemVer cases per parser copy, 16 Redis fixture tests and five HTTPS cases passed at `32dd60f9`. Their source inputs were unchanged at `7026ba7e`. Fresh release analysis remains required.

The unchanged local scanner at `8239e85d` passed Parties at `7026ba7e`. All 40 files matched Git, including all 37 [baseline paths](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/49342803697/artifacts/16786420972). Six observations, zero Parties discovery errors or matches, zero run errors. Eight findings among peers and peer discovery errors failed the overall scan. Report SHA-256 `207e2e95d8da7b1ea0962f1d0833af4d9a81b145a4ecb243bc40b215db3f496f`.

The [R16 handoff](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-qualify-platform-source-with-the-released-tenants-packages.md) requires explicit Parties approval of the published tag and commit before the gitlink and sign-off change. No green Parties push run or fresh Nightly and deciding scan yet. Stories 1.313 and 1.314 remain in review and 1.21 remains in progress.
