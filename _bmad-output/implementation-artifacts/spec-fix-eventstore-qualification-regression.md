---
title: 'Restore EventStore qualification regression checks'
type: 'bugfix'
created: '2026-12-03'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent">

## Intent

**Problem.** CiCd Delivery at `2d0f202014e7d98be8aac1ed7deac22830c996cf` fails its frozen-fixture integrity and offline relocation suites after the EventStore plan was split into historical and current inputs.

**Approach.** Keep the frozen byte identity on the historical snapshot and exercise the current preparation verifier with its matching released toolchain inputs. Preserve release, commit, test and audit checks and leave EventStore sources and publication policy unchanged.

</frozen-after-approval>

## Implementation Notes

- The historical plan is byte-identical to the former plan in the parent of the failing commit. Its SHA-256 remains `b7a6538611813290c1d10286863a47bfee8039d0a6f33028d342e87adce977b0`.
- The offline exercise models the current plan with immutable Builds `v6.13.0` (`46ccf74424acb17366f556aec3222ad2b6c8d99f`). It proves .NET 10 patch and runtime checks and verifies that the released Builds override affects only the disposable checkout.
- Frozen identity, relocation and EventStore preparation suites passed all 25 tests. The two relocation tests also passed with optimization enabled. The exact commit message passed released commitlint and locked npm signature verification (message SHA-256 `bdc8667c3d592edd740cf7ca7af2722d472739776af8f7c0c70142e7280c037f`).

## Review Triage Log

- Addressed all five findings. Separate source pins and explicit checkout, release and policy checks protect the disposable boundary. EventStore checks remain active under optimization. The tool guide and these notes distinguish current and historical inputs and record verification.
