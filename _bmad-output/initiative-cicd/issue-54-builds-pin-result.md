---
title: "Authenticate Builds catalog probes in cross-module discovery"
ticket: "Hexalith/Hexalith.CiCd#54"
source: "https://github.com/Hexalith/Hexalith.CiCd/issues/54"
status: built
interactive: true
review: medium
baseline_revision: "1307e8be501b62a93abf98da11f5cecf8d4ce603"
---

## Owner disposition

CiCd owns the discovery defect in [issue 54](https://github.com/Hexalith/Hexalith.CiCd/issues/54).
The [Tenants caller](https://github.com/Hexalith/Hexalith.Tenants/blob/d1bb61803ca8d22bf77085546307c7121498c6f1/scripts/tests/test_platform_source_root.py#L28)
builds a candidate directory with `REPOSITORY / "references/Hexalith.Builds"`.
The speculative Python path check reached `resolve`, then generic `acquire` and
`PinnedSources.__call__`. The module identity check correctly rejected Builds.
The scanner cached the resulting probe error and failed the row.

Controller `529ffbd87420bdca4d73b02cb452f59f638b897d` routes that lookup to
`PinnedSources.builds`. Only the root and the package catalog path, including
its intermediate directory, qualify as data probes. This scope covers the
catalog lookup without authorizing other Builds paths. Unsupported paths can
still fail the row. Only a supported JS/TS import indexes the shared Tools tree.

## Verification & AC Proof

| Requirement | Implementation | Executed test or command | Observed result |
| --- | --- | --- | --- |
| Tenants row | `tools/scan.py:442` | Read [scan 52972359284](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52972359284) [artifact 18333650524](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52972359284/artifacts/18333650524) | Verified SHA-256 `4ed661c7471c962409fbb556d0bc4516d2ebd7d1b96804f74cc4adda6c6b7e5e`. Controller `33d284fc629d55a2d4e1b0f397afad559a03a40d` selected 32 files and reported 209 diagnostics. |
| Handoff | `tools/nightly_acceptance.py:888` | `python3 tools/nightly_acceptance.py --run 52972294344 --module Hexalith.Tenants` | Exit 1 for the probe and seven duplicates. The [previous scan](https://github.com/Hexalith/Hexalith.CiCd/actions/runs/52948714317) also recorded the probe. |
| Exact authenticated pin | `tools/scan_discovery.py:1085,3772` | Evaluated the line 28 expression through `ScanTransport` against GitHub | Tenants `d1bb61803ca8d22bf77085546307c7121498c6f1`, declaration blob `47f306a4715799b30a4722646137e53d9270fa5f`. Gitlink, FETCH_HEAD and v6.27.1 agreed at `2d3665a65ca6647b57537dffa4351f0e4e8e659d`. No pin errors. |
| Wrong origins | `tools/scan.py:390` | `tools/tests/test_scan.py:4616,4778` | Foreign URLs fail before fetch. |
| Ambiguous declarations | `tools/scan.py:390` | `tools/tests/test_scan.py:4616` | Absent and duplicate declarations, missing gitlink and directory substitution fail. |
| Wrong revisions | `tools/scan.py:410` | `tools/tests/test_scan.py:4616` | Advanced dependency head cannot replace the gitlink commit. |
| Unauthorized traversal | `tools/scan_discovery.py:1241,4042,4092` | `tools/tests/test_scan.py:4664,4700,4778` | Parent escapes, unsupported scripts and execution fail. Valid Tools import still selects the shared source. |
| Builds registration | `tools/delivery_runtime.py:56,624` | `tools/tests/test_scan.py:4418` | Registry rejects Builds. |
| Failure reporting | `tools/scan_discovery.py:1275` | `tools/tests/test_scan.py:4700,4778` | Probe-only failures preserve other locations. Acquisition failures invalidate locations. |
| Coverage | `tools/scan.py:442` | Replayed all 13 original module commits with the verified detector | All 410 selected files and eight findings matched, including all 32 Tenants files and seven Tenants findings. |

The local replay used `scan.scan` with the original revisions supplied through
the transport, reading local Git objects and fetching missing commits from
GitHub. The full JSON comparison confirmed only these changes besides controller
identity. Tenants and Conversations lost the false probe and its null location.
Both rows and Memories gained the authenticated Builds pin. Memories still
probes `Github/lib/product_validation.py` and `NuGet.ci.Config` outside the
supported scope in `tests/tooling/release_packages/test_consumer_validation.py`
at lines 24–25. The report still fails. Tenants retains 208 diagnostics and
their original source metadata. Its release handoff remains blocked.

The replay used signature-verified jscpd 5.4.3 with unchanged policy. SHA-256
for `report.json` is `efcba02a68dc69520c93a87161036ef38a5f9c2802d340100f8e4f996e7958f1`.
SHA-256 for `summary.md` is `0de330355bb87ef976a1c8a046c4e2fdee606983ac40eb49c1e612f50248bb74`.

## Review

An independent reviewer completed both medium review passes on discovery,
its callers, tests and guide. Regression tests reproduced all three findings.
The fixes preserve probe failures through `.resolve()` and `.parent` and
require a gitlink even when the path is missing or replaced by a directory.

All 264 tests in `tools/tests/test_scan.py` and 73 tests in
`tools/tests/test_nightly_acceptance.py` passed under locked Python 3.12
scripts. The scan ran with Node 24 and PowerShell 7.6.2 in a private mount
namespace after host mount enumeration caused parser timeouts. All 41 tests
in `tools/tests/test_repository_inputs.py` passed on the clean committed tree.
The shared checkout failed `test_tracked_active_repository_inputs_have_no_evidence_dependency`
on a pre-existing edit to `.agents/skills/bmad/scripts/setup.py:2998`.

Hosted nightly and delivery runs remain NOT VERIFIED. No push or workflow
dispatch occurred.
