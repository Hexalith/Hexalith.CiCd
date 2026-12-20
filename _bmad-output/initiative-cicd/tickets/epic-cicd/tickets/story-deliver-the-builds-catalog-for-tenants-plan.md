---
title: 'Deliver the Builds catalog for Tenants'
type: chore
ticket: 318
created: '2026-12-20'
status: built
baseline_revision: '64c4bc0573fca4495efe30f2bb7f2ff1cdff6621'
route: oneshot
route_source: auto
risk: high
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - _bmad-output/initiative-cicd/tickets/epic-cicd/tickets/story-resolve-parties-release-codeql-alerts-plan.md
  - docs/nightly.md
  - builds-version
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** R4, R6, R12

**Problem:** Parties needs a delivered Builds catalog for the [verified Tenants 8.2.1 packages and image](../../../../specs/spec-cicd/evidence/23/tenants-v8-2-0-release-evidence.md). The accepted Builds v6.22.3 selects 8.2.0.

**Approach:** Verify the merged catalog and green Builds CI, release it through the Builds Nightly workflow, then verify an acceptable immutable tag before normal CiCd rendering and delivery. Withhold the [Platform handoff](story-qualify-platform-source-with-the-released-tenants-packages.md) on any catalog, release, delivery or live pin mismatch. Keep Parties product CI separate.

</frozen-after-approval>

## Implementation Notes

The [package update](https://github.com/Hexalith/Hexalith.Builds/pull/301) is merged. The remaining work is release qualification, a possible correction to merge guidance and a mechanical pin change. Shared delivery affects every adopted module.

### December 20 catalog qualification

[Builds CI on the merge](https://github.com/Hexalith/Hexalith.Builds/actions/runs/50636792406/job/156247721935) rejected the default merge subject on `a45be67246473b16d05c42dc616a1a23b6c3e10b`. [The successor](https://github.com/Hexalith/Hexalith.Builds/actions/runs/50637121089) arrived independently at `27a6f6b1123fdc961388b149a0145ffa406a9f97` with the same tree `044ea0ad7a65c57e99a31ce99e988c9dbfda15ab`. No additional Builds change required. The user authorized scoped pushes, Builds release and normal CiCd delivery. The December 20 automated bump already selected v6.22.3, so use the Builds release workflow and a separately verified manual pin if required.

The [Tenants publication](https://github.com/Hexalith/Hexalith.Tenants/releases/tag/v8.2.1) asset `907696511` matched the [release evidence](../../../../specs/spec-cicd/evidence/23/tenants-v8-2-0-release-evidence.md#6-verified-immutable-v821-release--story-1318-target-decision-2a-r12-r14). Its five IDs, version and source agree with the catalog, declarations and audit. The manifest at `64ce0b4e19e4f89099aad36d5600b0d7fe25bdc9` matched its declared SHA-256. The tag contains stream-proof fix `87146c86d9dd2703d0bbda51d4d65639f0498558`.

MSBuild evaluation of Parties wrapper blob `b291b0a90b4cde16a5c47da358c555314efaf211` with `HexalithSourceMappingMode=package` and comparison of audit blob `dbbe95a9ca1e40f420757f140a00d397393b2434` against v6.22.3 agreed. Only Tenants Aspire, Client, Contracts, Server and Testing changed from 8.2.0 to 8.2.1 among 338 selections. Outside package mode the standalone default remains 8.1.3. [Prior accepted delivery](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/50626908302) matched Parties `ab401ee0aef2f4c740007a2cf8775c0f0f978abc`, where [Stage 2 already failed](https://github.com/Hexalith/Hexalith.Parties/actions/runs/50618116285/job/156189391535).

All nine required [Builds CI jobs](https://github.com/Hexalith/Hexalith.Builds/actions/runs/50637121089/attempts/1) passed. The [central Nightly dispatch](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/50639062611/attempts/1) started independently at the plan baseline. Verified [artifact 17371222636](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/50639062611/artifacts/17371222636) SHA-256 `880d5f777a0b41b08a7583e39044e7583083955e399e6b5d98f3582d452d0a56` against its archive and confirmed the eligible Builds row dispatched [Builds Release](https://github.com/Hexalith/Hexalith.Builds/actions/runs/50639300591/attempts/1) on the green successor. No duplicate dispatch.

### Published Builds catalog

[Builds v6.22.4](https://github.com/Hexalith/Hexalith.Builds/releases/tag/v6.22.4) (release `490117850`) was published at 15:04:55 UTC by `github-actions[bot]`, immutable, stable and out of draft. Local and remote tag, release marker and Builds main agreed on `27a6f6b1123fdc961388b149a0145ffa406a9f97`. [Catalog blob](https://github.com/Hexalith/Hexalith.Builds/blob/27a6f6b1123fdc961388b149a0145ffa406a9f97/Props/Directory.Packages.props#L35) `31767ad588239bcd7588aa992f00bb72a61f0062` has SHA-256 `4904c36caac828562138ad12988b5345a181e608da1da618ec67f415ddd9c1be`. Audit source `a19b7b6949f16eb5ea3d4adee99c970091189b1e` is an ancestor with the identical catalog.

Both CodeQL jobs and publication passed. Verified [outcome 17372680226](https://github.com/Hexalith/Hexalith.Builds/actions/runs/50639300591/artifacts/17372680226) SHA-256 `c03949539a03b5619600ea5cdc22475701b9de0aeb9f09d59e2856821eca1e52` reports published from v6.22.3. Verified [publication asset](https://github.com/Hexalith/Hexalith.Builds/releases/download/v6.22.4/hexalith-package-publication.v1.json) `911179974`, SHA-256 `36ef2dce41161cee10238720633218e31a3c3e586ef200f1f89d5ab5179c2add`, binds both CLI packages to [artifact 17371039657](https://github.com/Hexalith/Hexalith.Builds/actions/runs/50639300591/artifacts/17371039657), SHA-256 `ef495913af503fa209bf35e2cf8856d4e995f9e7ba8780e489716aec40cf9f81`. This verifies the Builds target independently of unrelated Nightly rows.

### CiCd pin verification

[CiCd pin commit](https://github.com/Hexalith/Hexalith.CiCd/commit/a9891eed066c438f19092e9ca9178071fc0f1247) `a9891eed066c438f19092e9ca9178071fc0f1247` (tree `854bcc78b97a581553582fe989c14aad28573732`) changes only `builds-version` and 55 generated files for 13 modules. All 70 tracked files under those paths matched the expected substitutions with no mode changes. Render parity and all five pin suites passed on this commit (208 tests, 39 workflows audited online, uv 0.13.7, Python 3.12, log SHA-256 `0d9f31064ffd047a9aa3c72a85cd781ac807b101414c8311804dff465be1296e`). Limiting local worker threads resolved a baseline process limit without changing any checks. [Hosted evidence](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/50642012317) passed.

### Delivery and Platform handoff

[Delivery attempt 1](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/50642012385/attempts/1) passed validation and pushed all 13 modules. The delivery observer authenticated [artifact 17372882859](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/50642012385/artifacts/17372882859) SHA-256 `cf8e4b0778be03c74778ec2906e2c3c8e31a9e072490d6b71c6f4597a6611e36`. Parties advanced to the pin commit and [received one delivery commit](https://github.com/Hexalith/Hexalith.Parties/commit/d0d80b87bafb654d7bed91d93ceef2cfbbf212a8) `d0d80b87bafb654d7bed91d93ceef2cfbbf212a8`, tree `e99a7c7cfc1329a0f4ff08be9e2ad8dedf30b270`. Live main and that commit matched the accepted CI and release callers, config and Dependabot blobs and modes. The mode 160000 Builds gitlink resolved to the peeled tag. Only both callers, config and gitlink changed.

**[Platform source qualification](story-qualify-platform-source-with-the-released-tenants-packages.md) can use Builds v6.22.4** at `27a6f6b1123fdc961388b149a0145ffa406a9f97` with catalog blob `31767ad588239bcd7588aa992f00bb72a61f0062`. The selection matches the [five packages and tenants:8.2.1 image](../../../../specs/spec-cicd/evidence/23/tenants-v8-2-0-release-evidence.md#7-story-1318-builds-catalog-handoff-v821), OCI index `sha256:5e97648241406d7ff53568672a057a06499fc251a05c2da2a44c29bb5678520f`. Platform still requires maintainer confirmation for its owned pin. The ticket tool declined a note because story 1.319 is already in progress. This record supplies the handoff and leaves its plan untouched.

### Separate Parties product result

[Parties push CI attempt 1](https://github.com/Hexalith/Hexalith.Parties/actions/runs/50644224324/job/156271058573) passed the guard and compiled with zero errors, then failed Stage 2 native preparation with HXW009. The [product tool manifest](https://github.com/Hexalith/Hexalith.Parties/blob/d0d80b87bafb654d7bed91d93ceef2cfbbf212a8/.config/dotnet-tools.json) blob `547b2f28e88924de561fdc352daa802bcbd34c7d` still selects CLI 6.22.3 against the delivered 6.22.4 producer. Job log SHA-256 `ed3488da1bc81607a7c1191169572c012d2075f28a3f058d2edeed5dcb486258`. Added the mismatch to [story 1.320](story-restore-parties-native-ci-with-the-qualified-platform-source.md#notes). Parties migration acceptance remains open.

## Plan Change Log

## Review Triage Log

Quick review on 2026-12-20 found no issues against R4, R6 or R12. Zero findings in every category and no review deferrals.

## Verification

- Compare the catalog, declarations and package audit against v6.22.3 and the Tenants handoff. Require the exact released commit to pass Builds CI and its own release. Verify publication, bot author, immutability, tag ancestry, catalog blob and all five package versions. Reject unrelated changes to package selections.
- Run `run-with-temp uv run --locked --script --python 3.12 tools/render.py --check` and `run-with-temp env UV_NO_CACHE=1 uv run --locked --script --python 3.12 tools/check_global.py --suites pin` for the committed candidate.
- Authenticate the Delivery artifact and Parties row. Compare accepted and live workflow and configuration blobs, modes and Builds gitlink. Record the subsequent Parties product result separately. Supply the verified version, commit and catalog identity to Platform only on agreement.
