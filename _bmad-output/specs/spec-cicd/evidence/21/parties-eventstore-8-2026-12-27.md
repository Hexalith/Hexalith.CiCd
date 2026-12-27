# Parties EventStore 8 qualification, 27 December 2026

**Parties passed CAP-13 and CAP-16 on v4.2.1.** The [acceptance result](#acceptance-result) covers the [migration gates](../../../../initiative-cicd/tickets/epic-cicd/epic-cicd.md#remaining-parties-acceptance-gates) on Builds v6.25.0 and approved Platform v2.33.0. This follows the [earlier requalification](parties-requalification-2026-12-27.md).

## Central delivery

[PR 48](https://github.com/Hexalith/Hexalith.CiCd/pull/48) passed [hosted validation](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52105683438) and merged as `8239e85d15e46583b5553cf35640c634f283b72c`. [Delivery 52107944345 · 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52107944345) advanced all 13 modules. [Delivery artifact 17976367584](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52107944345/artifacts/17976367584) has ZIP SHA-256 `2ebc39a0719af7c01ba3178785ec8f475360864c78e8d45fa045509cf6f6427c`.

Parties `7026ba7e3d5f3a5e519e63d6c0b497c406b8baac` matches the CI and release callers, configuration and Dependabot blobs in rendered tree `a9c4f9637e7ddb25d81bc09fb7a4541f4d8328bb`. Its gitlink, CLI 6.25.0 producer and Platform v2.33.0 select [Builds v6.25.0](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.25.0) at `4abb324547789db4f304f0a56fda67b3f90f1866`. The catalog defaults to EventStore 8.0.0. [CI 52110670165 · 1](https://github.com/Hexalith/Hexalith.Parties/actions/runs/52110670165/job/161132687943) compiled and failed Stage 2 native preparation with HXW013 on Platform v2.32.0. Log SHA-256 `9a5cc512128c6e36bc0413cdcec1b862c6c869efdc3580723597e0c4b4b458e5`.

## Platform source qualification

[Release v2.33.0](https://github.com/Hexalith/Hexalith.Platform/releases/tag/v2.33.0) (499574268) was published at 13:19:21 UTC. The remote tag, fetched tag, workflow checkout and source receipt agree on `504e7ebf429db1c8c3ef6599db01f528dcb1c13d`, tree `aaf0dd00ff3c8ae0bc038d450e86cd2266f147d5`. GitHub reports the release as mutable. The earlier [f3112902 publication](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52111085943) refused with `main-advanced`.

| Run and attempt | Verified artifact | ZIP SHA-256 |
| --- | --- | --- |
| [Tuple 52107722644 · 1](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52107722644) | [17977773092](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52107722644/artifacts/17977773092) | `3c4f0dc0ec7e238ec780973c7672ec2b845bd625e735f568f9ccc574e2654abd` |
| Host evidence, same run | [17975258592](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52107722644/artifacts/17975258592) | `5814c79d0de9e9b63c46458664b1c453c66bff92a82f2304a18f8dfaac376138` |
| [Binding 52107722656 · 1](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52107722656) | [17976370019](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52107722656/artifacts/17976370019) | `be8852373e06d3abcd851e783dbfd61fbf5aa1463884fc749861b3d48db7f4b5` |
| [Publication 52114365252 · 1](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52114365252) | [17978430696](https://github.com/Hexalith/Hexalith.Platform/actions/runs/52114365252/artifacts/17978430696) | `ab49baec5616bc5853960ffa1d294dff4c6ad220a90ad66aa5b99730477e630c` |

Both qualifying attempts match the publication receipt. Current, base and extension suites selected EventStore 8.0.0 and passed 488, 29 and 27 tests respectively with zero skips, errors or unexecuted tests. Source publication explicitly leaves native, candidate and story acceptance open.

All four Platform owner gitlinks matched the tuple binding (SHA-256 `8de6274c3a76d590d98326eab152fa416fbb5dda41aa401f9184bdc9df439340`). The declaration provenance digest matched. The owner lock (SHA-256 `11d50edf0829c9edfa2c0c7e6774a694fa014128d5d53490a7eedb7f9c4819f0`) matched the versions and archive SHA-512 hashes for EventStore Client, Contracts, DomainService and ServiceDefaults 8.0.0, Tenants Client and Contracts 8.2.6, Memories Client.Rest and Contracts 4.3.0 and McpCli.Abstractions 6.0.4. NuGet signature verification passed for all nine and the CLI. The CLI validated the existing direct declarations. Parties still uses the older EventStore development source. The hosted checks below cover native owners, loaded assemblies and images.

## Initial preflight

All five prior CodeQL alerts were fixed. Seven SemVer cases per parser copy, 16 Redis fixture tests and five HTTPS cases passed at `32dd60f9`. Their source inputs were unchanged through `6ab8ae75`.

The unchanged local scanner at `8239e85d` passed Parties at `7026ba7e`. All 40 files matched Git, including all 37 [baseline paths](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/49342803697/artifacts/16786420972). Six observations, zero Parties discovery errors or matches, zero run errors. Eight findings among peers and peer discovery errors failed the overall scan. Report SHA-256 `207e2e95d8da7b1ea0962f1d0833af4d9a81b145a4ecb243bc40b215db3f496f`.

## Approved intake and hosted CI

On December 27 the Parties maintainer explicitly approved [v2.33.0 at 504e7ebf](https://github.com/Hexalith/Hexalith.Platform/commit/504e7ebf429db1c8c3ef6599db01f528dcb1c13d) under [R16](../../../../initiative-cicd/tickets/epic-cicd/tickets/story-qualify-platform-source-with-the-released-tenants-packages.md). The remote tag still matched at intake. [Parties 78b382f6](https://github.com/Hexalith/Hexalith.Parties/commit/78b382f6dfbfa99644fa126d4fb0c5a1afa47169), tree `124d6fbe75d9ace47d332e6bf565e712aa7108e4`, recorded the jpiquot sign-off and gitlink. [CI 52118291775 · 1](https://github.com/Hexalith/Hexalith.Parties/actions/runs/52118291775/job/161156955680) cleared HXW013. Five integration failures exposed the Tenants executable registering EventStore 8 validation through MediatR. Log SHA-256 `6730aca6ab035351e83f99df0fa244d13921744856f961401938b32cd8c0d3c4`.

[Tenants bb8d3fec](https://github.com/Hexalith/Hexalith.Tenants/commit/bb8d3feccfb4086af5202a77cd744b0f7edb2065), tree `3a71c65c3199615ed6b32c369d8d5cdf8cf37222`, selects the EventStore 8 request pipeline, preserves validation and authorization order and rejects run-creator claims the 8.2.6 contract cannot attest. The published-SDK host smoke check, module checker and 89 projection tests passed. Log SHA-256 `cd047761bbe40da3aa0553d1c443cd3754fb36dd42bad88b150e92952848b271`. Tenants' [own CI](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/52127889892/job/161187609400) failed in the ordinary integration hook. [Earlier CI](https://github.com/Hexalith/Hexalith.Tenants/actions/runs/52122637751) failed in that step too. The underlying cause remains unverified.

[Parties 6ab8ae75](https://github.com/Hexalith/Hexalith.Parties/commit/6ab8ae75d79afec3f6d4c4c3f2d8c84813748c79), tree `0708a2ef029421191a4952d9c8e9ef07744968f8`, advanced only the Tenants source gitlink to that untagged commit with a separate codex-agent entry in sign-off blob `d4ebd9f88e300e6daa0138dd87389e4ac6009987`. Published Tenants packages stay at 8.2.6. EventStore development source stays at `1885c4e842523c390e8601175673470e316ffc6f`. Both Parties commits passed the released checker before push with 7,003 passes and one existing skip each. Log SHA-256 values were `e6954625d434f6fde079ed4ecf74ecc7eee65e88f18fd37e5598ce6a14df1fbf` and `51d83affcf3d616f1bbdf7ec7f64ebe3f6b22f89af82c0f0977ce6f6fa38ac62` respectively.

[Hosted push CI 52128851849 · 1](https://github.com/Hexalith/Hexalith.Parties/actions/runs/52128851849/job/161190681778) passed on `6ab8ae75`. Job log SHA-256 `bbc3b0f5282a6b1b4a7426ea41c24a23a0b0677f8d1844ba3f774d5d023f6253`. All native profiles reused Stage 2 receipt `f946c952526ccc5edd9db61d9487959fee1bfe7abc04b22c09c351c681ef4f70` without Stage 4 restore or compilation. Integration and runtime suites passed 408 and 93 with 48 and 18 existing skips respectively.

- [hexalith-ci-results · 17985292479](https://github.com/Hexalith/Hexalith.Parties/actions/runs/52128851849/artifacts/17985292479), ZIP SHA-256 `db4745cca8e8905dda2a66df4a59c33431cde4e7254c49fd6c15598e6ef040ea`. Raw TRX counts for platform, lifecycle and attached lifecycle were 46/46, 3/3 and 1/1 with zero skips. Both owner observations matched all nine package versions, archive SHA-512 and loaded DLL SHA-256 values. All six expected image references and manifest digests matched. Both cleanup slots were empty.
- [ui-a11y-results · 17985396043](https://github.com/Hexalith/Hexalith.Parties/actions/runs/52128851849/artifacts/17985396043), ZIP SHA-256 `84a32cddafa4509d5bb7f534367b38d97e26c4376de1873d8c196bfb74794f48`. All 86 browser checks passed with zero axe violations.

## Fresh Nightly and independent scan

[Delivery 52119522915](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52119522915/artifacts/17980331473) accepted `9d974a1dea48a1562272035678204c3775a1e857` with the same Parties render. ZIP SHA-256 `29812bc2fdb2bc2219e5416cb0356c37309c13c3ed686993a1a1f255003ee918`. Local scan on CiCd `8f1c46e4ffe3f7ebdaeb866abf5fd5bd80d85220` and Parties `6ab8ae75d79afec3f6d4c4c3f2d8c84813748c79` passed Parties with all 40 paths. Report SHA-256 `f9e3816ed459de3fd9ba882f74dcfa8f230e5a305dbe6278064aefdd12115b08`.

With green hosted CI on that exact head, immutable releases and publishing enabled, and both main queues idle, the authorized [Nightly 52134901635 · 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52134901635/attempts/1) started at 16:05:58 UTC on that CiCd revision with `qualify-bump=false`. [hexalith-nightly-dispatch-1 · 17985299890](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52134901635/artifacts/17985299890), ZIP SHA-256 `6867e4b8deb805985b093a4f080f2fba492745be2d6d1165c01e4d0bfff582b5`, selected eligible Parties `6ab8ae75` with delivery `9d974a1d` for [Release 52135222223 · 1](https://github.com/Hexalith/Hexalith.Parties/actions/runs/52135222223/attempts/1).

The first qualifying independent [scan 52135348350 · 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52135348350/attempts/1) started at 16:09:36 UTC on the same controller. [hexalith-nightly-scan-1 · 17986938539](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52135348350/artifacts/17986938539) has ZIP SHA-256 `3079513f5c62252da31c51c8d2f7ea5790e9036278485287a2eae8afd44ed56a` and report SHA-256 `b877eb8942d073a8fcd54c089d8d4129440da0ebf3ff92b617b2e04a52932bd6`. Signed jscpd 5.4.3 used the unchanged 10-line/50-token policy `abd8c8ad7ad31d1b315f6fe73742e410b245016f0b63c6ceabecc8615c41ffd8`. The Parties row matched preflight exactly. All 40 paths matched Git, all 37 baseline paths remained, six observations, zero gaps, discovery errors, matches involving Parties or run errors. Eight findings among peers and peer discovery errors failed the overall scan.

[Python](https://github.com/Hexalith/Hexalith.Parties/actions/runs/52135222223/job/161211770688) and [C#](https://github.com/Hexalith/Hexalith.Parties/actions/runs/52135222223/job/161211770758) both uploaded CodeQL, waited for processing and passed the processed-alert check. Analyses `2495079510` and `2495092303` on the dispatch commit returned zero results and no errors. No open alerts remained on main.

## Published Parties v4.2.1

The [publisher](https://github.com/Hexalith/Hexalith.Parties/actions/runs/52135222223/job/161220809378) succeeded. [Outcome 17988457339](https://github.com/Hexalith/Hexalith.Parties/actions/runs/52135222223/artifacts/17988457339), ZIP SHA-256 `7d46af221b1dcc1dc0c0018415e94648f35b24d413216fe3419b63ad6f1747ea`, reported `published` from v4.2.0. [Immutable release 499760203](https://github.com/Hexalith/Hexalith.Parties/releases/tag/v4.2.1) was published at 16:48:29 UTC. The remote v4.2.1 tag, release, manifest and outcome all point to `6ab8ae75d79afec3f6d4c4c3f2d8c84813748c79`.

- Rehashed [release archive 17987645131](https://github.com/Hexalith/Hexalith.Parties/actions/runs/52135222223/artifacts/17987645131), ZIP SHA-256 `4f309d86ffb5e69fddb40c3d9a4ff179066dfbc9d39335303cbdbed6fb2bbead`, manifest SHA-256 `c982894aca01638961e5f2e0d6f3b90abd2095994cdbca73d67090b974c12d52`. The 11 package identities, repository URLs, commits and versions matched.
- [Package publication asset 953323658](https://github.com/Hexalith/Hexalith.Parties/releases/download/v4.2.1/hexalith-package-publication.v1.json) was 10,888 bytes with SHA-256 `5d2d503092888b5d3847616cd9092a76cc1dbd0ca5411072658319a8345d9212`. All 11 NuGet downloads passed signature verification and matched the published archive hashes. Every package body inventory matched both this asset and the original payload.
- Rechecked the OCI graphs with the pinned Builds verifier. All six Linux amd64 and arm64 manifests carried the same Parties source, commit, version 4.2.1 and publisher timestamp `2026-12-27T16:18:08Z`. The publisher verified registry content. Job log SHA-256 `5120c0f9bcb4d25e9508c29365cd2052d72bf423bfb42be304b4fa103adc2524`.

| Image | Index SHA-256 |
| --- | --- |
| parties | `5a38dbb615004956b42b21cd37283fe92916cdb3cb1e964747535acc5c67b99e` |
| parties-mcp | `d45c6dd3d8ca2ddee767c87f885e3a796787b2c326c0befd53e1404a733b65c1` |
| parties-ui | `b3c42b284dd017ed9fe0ffd27f6b47925252ea3c788e1810858c366f5b3b3243` |

## Acceptance result

**Pass for Hexalith.Parties.** The [Nightly report 17990858113](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52134901635/artifacts/17990858113) recorded a passing Parties row. ZIP SHA-256 `565372a85583de0cb094d630970244bb2e4e4fd11e1913d50b9bd6a8fd7d6f17`. The [bump report 17989674302](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52134901635/artifacts/17989674302) returned `no-change` at base `e35be0d4a455a0e338b759aa7295623d631954ce`. ZIP SHA-256 `22c157e8cded6482feaea05db1c2722f4e62547133a0e94a516ac481e36d0ce6`. No post-bump Delivery or CI was required. Release failures in Conversations, EventStore, Folders, McpCli, Tenants and Works failed Nightly overall.

The [module acceptance reader](../../../../../tools/nightly_acceptance.py) at blob `3f060d036029c112207da6e474fe05140a4c3468` exited 0 for run `52134901635` and module `Hexalith.Parties` with no failure reasons. [CAP-13 and CAP-16 receipt](parties-nightly-52134901635.json) SHA-256 `efdc95e2f5214427352c26a122337c4d30689112fa21f4d325cabdb23841a69d`. This supplies the technical evidence for Sofia's review of 1.313, 1.314 and 1.21.
