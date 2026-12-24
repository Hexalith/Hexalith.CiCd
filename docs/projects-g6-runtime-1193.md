# Projects G-6 qualification on Dapr 1.19.3

The [main audit](https://github.com/Hexalith/Hexalith.Projects/actions/runs/51681920125/job/159761501498)
failed because the November policy still required the removed EventStore
integration workflow. The [Projects patch](proposals/projects-g6-runtime-1193/projects.patch)
uses the existing PostgreSQL support test as the replacement material input.
It preserves the checks that the retired workflow is absent in both the
EventStore commit and its checkout.

## One-time delivery

| Input | Identity |
| --- | --- |
| Projects parent | `c6a8d13562e8b1c8a11fb4f741cec9764a55f0be` |
| Parent tree | `6ed4febec1fc1d93c7e5ce8cf37d51bfd3d295c1` |
| Projects commit | `282507f4410a861d45aa25502dd36cb1e45746ee` |
| Result tree | `cd1589d6391c328be3f6a31e9e26e5ee1d33c224` |
| Patch SHA-256 | `42d18097a8971923c669c3c430c61e1067f36667638adebee953d46561af40a3` |
| Policy SHA-256 | `0256d02f46ee3f83e507055b2a56305fd1ee5f8ecaf44daff95bb332af96eb98` |

On 2026-12-24 UTC the Builds and G-6 Policy Owner approved the Dapr policy
and Toolkit preview exception for the 14 unchanged gitlinks. The owner
separately replied “Authorize the reviewed tree for one-time delivery” for the
exact parent, patch and commit above, conditional on successful local checks.
The interactive maintainer profile is authorized for this single fast-forward.
Stop if either tree, the parent, commit, patch or remote tip differs.
This decision leaves the global writer and all other modules unchanged.

## Verification

The patch reproduced the result tree from the parent index. Commitlint,
whitespace checks, actionlint, the PowerShell workflow gate, 114 G-6 and
release tests and 24 workflow regression tests passed. The workflow tests
used an isolated SDK container after host PowerShell startup exceeded the
fixture timeout. The source mapper and all 11 graph restores succeeded on
the candidate. Builds audited 10,823 material files without issues. Its
fingerprint was `04faf5b55f3e62aefb785a678e143daad583720eab1a4a327d4064c5c474bceb`.

## Live prerequisites

Manual CI retains its v1 selection. A v2 selection binds push, schedule
or release to the specific event, job, protected main SHA and Builds
execution revision. Provision the matching inputs using the Projects
selection guide only after separate source-only P1R acceptance and execution
decisions. A selected run always requires live evidence. Without admission,
a material change still fails closed. Release requires successful exact-source
push CI and fresh release qualification including retained receipt checks.
No P1R acceptance, execution authority, live result or release is granted here.
