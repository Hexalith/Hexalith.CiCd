# Projects G-6 SDK delivery review

**Review only. Delivery is blocked.** The [manifest](proposals/projects-g6-sdk.json)
keeps the gate at `pending-owner-decision`. The two initial owner decisions
authorize preparation of this one-use exception for unadopted Projects. They
leave publication, activation, App access and execution for separate decisions.

## Review subject

The [frozen proposal](proposals/projects-g6-sdk-887e17f4/proposal.json) permits
one regular file, `.github/workflows/ci.yml`, at Projects
`887e17f4e5f5f7250c9a469c6a713fec47d04c21`. The [patch](proposals/projects-g6-sdk-887e17f4/projects.patch)
isolates SDK 11.0.100 and checks its selection in the five G-6 working directories.
The complete result tree is `33c2328502b4be9defd50ddcd2e4b1775ac778ff`.
All 14 root gitlinks, the December 18 Dapr 1.19.3 selection and policy, the
default push path, later SDK observation, cleanup and product gates stay fixed.

With a local Projects checkout at that exact parent, run
`run-with-temp python3 -I tools/verify_g6_sdk.py ../projects` from CiCd.
The [verifier](../tools/verify_g6_sdk.py) reads Git objects, rebuilds ancestor
trees in private storage and compares all entries and the canonical binary diff.
It never uses the writer's index. The [validation record](proposals/projects-g6-sdk-validation.json)
binds the subject, verifier and eight local check logs. Compare their SHA-256
values with the independently retained logs. Local simulations do not establish
hosted qualification, owner identity or current App grants.

## Review and approval boundaries

1. Review the exact CiCd diff and App policy against the recorded review base
   `5107346211979715b81931f6533a0dddebf3dba5`. The policy's revision identifies
   that base. Refresh it against the actual reviewed source commit before
   publication. Review the workflow, trusted imports, validation job, selector,
   token mapping and receipt handling together. Require separate authority for
   the exact CiCd commit range, tree and publication route. Check the commit
   messages, evidence, renderer, inventory, global checks and full validation.
   A main push can start ordinary module delivery.
2. Keep the pending manifest until both owners approve the exact gate change.
   Require both owners' final decisions on the resulting protected CiCd main,
   source hashes, plan and Projects subject. Check installation scope, client
   identity, suspension, effective grants and the main-only environment via
   [independent readback](cicd-app-inventory.md). A separate execution decision
   must cover one initial manual run. Adoption or drift ends this exception.
3. Only the fixed `projects-g6-sdk` choice of `deliver.yml` can select this path.
   Validation runs without write credentials. The non-cancelling workflow group
   is `deliver-projects-g6-sdk`. The writer shares `deliver-owned-writes` and
   the protected `cicd-app` environment. The controller reconstructs the plan
   under that mutex before mint and again on writer entry.
4. Execution authority is deliberately absent. The protected environment would
   have to supply `PROJECTS_G6_SDK_EXECUTION` with schema
   `hexalith.projects-g6-sdk-execution.v1`, the exact string `run_id`,
   `plan_sha256` and four distinct durable references named `cicd_owner`,
   `projects_owner`, `app_readback` and `execution`. These references require
   human verification. Scope and audit their administration separately.
   No dispatch field accepts approval data, file paths, URLs or commands.
5. The existing App action targets only Hexalith.Projects with Contents and
   Workflows write. The job token has Contents read. The writer checks protected
   tips, competing runs, the committed registry, live accepted refs and absence
   of adoption. It rereads Projects after the combined CiCd advertisement.
   Only a single non-forced child or the exact sole-parent result is eligible.
   A new bare store verifies the remote result. Cross-repository checks cannot
   be atomic. Any denial, ambiguity or drift stops the attempt for read-only
   reconciliation. Never retry or reapply automatically.

Retain the qualification, authorization and delivery receipts separately for
90 days, including failures. Preserve run and artifact IDs, URLs and archive
digests in a durable index outside the writer. Record ordinary push CI separately.
Any new Projects revision still needs fresh source-bound P1R and governed G-6
decisions. Delivery grants no Story 7.1 entry or production acceptance.
