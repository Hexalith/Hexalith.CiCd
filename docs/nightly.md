# Nightly releases

`nightly.yml` runs at **02:17 UTC** and accepts manual dispatches on `main`.
The `nightly` concurrency group queues main runs without cancelling the active
run; as with any GitHub concurrency group, a newer queued run replaces an older
pending one. Skipped non-main dispatches use a separate group.
It executes `dispatch → wait → wait-continuation → publish-ready → bump →
bump-push → delivery-wait → keepalive`. Release dispatch, release wait,
publication and delivery observation
use `cicd-app`. The bump producer uses only a read-only job token. The writer and
keepalive use their own job tokens. There are no push or pull request triggers.

### Works hold in the offline controller

The candidate retains `Hexalith.Works` in the report and fails the row and
the night, even without a delivered ref or after a previous success. The
hold covers every ASCII spelling that differs only in case. Works gets no
dispatch, polling or publication token. Earlier permits cannot authorize a
write. Other modules and Builds keep their independent checks.

The [delivery workflow](../.github/workflows/deliver.yml#L220) still pins
bootstrap `03d130f8`. It can permit Works and select an older controller
when validation fails. Keep delivery and release stopped. Preserve the
original artifacts and account for in-flight work before any transition.
Never resume a Works draft, repack or roll back to automatic parity. The
operator, rollback owner and a separately verified safe target remain unbound.

### Dispatch and publication

Dispatch waits up to two hours to observe two complete idle scans of main
`deliver.yml` runs. Each polling slice starts a new idle count and waits
60 seconds between scans. An active run or a change during pagination resets
that count. The first two slices can yield around 45 minutes and resume with
a fresh Actions-read token. The final slice uses the remaining time. The wait
respects token deadlines and reserves time to select and dispatch targets. A
delivery can still arrive after the final observation. If the barrier cannot
be read or does not clear, dispatch stops. Modules come from committed `setup/*.yml`
files. The workflow has 18 fixed target slots: at most 17 modules plus Builds.
A registry above that capacity fails initialization and nothing is dispatched.
An unheld module without a `delivered/<Repo>` ref is reported as not adopted, with
verdict `skip`; a skipped module never turns the night red. With a
ref, its current anonymous main snapshot must contain a regular
`.github/hexalith-ci.json`, and both caller files must have the same bytes and
file modes as their delivered render. Immutable releases must be confirmed
enabled. Failed adoption, caller drift or an unreadable setting fails that
module without blocking healthy siblings. Dispatch also records each eligible
module's release hook allowance, `nightlyTimeoutMinutes`, as `hookMinutes`. It
reads the value only from `rendered/<Repo>/.github/hexalith-ci.json` at the
delivered commit whose callers it just byte-verified, never from live module
bytes. An omitted value records the 45-minute default. A value that is not an
integer from 1 to 360 (for example `0`, `361`, `true`, `null`, `"120"` or `120.0`), or
an unreadable render, fails that module's eligibility before any dispatch. Builds
is always a separate target,
dispatched through `builds-release.yml` without module inputs and records 45,
as does a module that is not adopted.

Every dispatch requests the API's exact created run identity. The controller
never guesses a latest run or retries an uncertain dispatch. Modules receive
their pinned `delivered-sha`; their release workflow decides its own kill
switch, green CI, security gates and release content.

A module with the `nightly` hook enabled in `setup/` can partition its
product checks when the delivered Builds release supports
`.github/actions/nightly/shards.json`. The module owns this file alongside
its product action. For EventStore, deliver the action and its complete
single-runner fallback before advancing the shared Builds pin through the
normal release and delivery process. The controller still observes a single
release run. Each shard gets the configured hook timeout, and all shards
must pass before draft creation or publication. Check runner capacity when
enabling multiple shards across modules.

Wait polls those exact repository, caller, main and workflow-dispatch
identities every 60 seconds. The first wait job starts one aggregate deadline,
which includes every polling slice and mint overhead in both wait jobs:

```text
horizon = 300 + max(0, longest dispatched hookMinutes - 45) minutes
```

Only the hook extends the wait. Without an override the horizon stays 300
minutes (five hours); ChatBot's 360-minute hook gives the maximum 615 minutes,
so the hook's extra time is added to the default wait that already covers the
later version, build, draft and outcome jobs. `releaseTimeoutMinutes` never
extends the wait: a longer build that misses the deadline fails truthfully.
Failed or skipped dispatches never extend it. Each wait job polls for at most
310 minutes from its own start. The first job therefore reaches every default
deadline. When the deadline is later, it leaves the still-open wait to
`wait-continuation` without recording a failure. The continuation authenticates
the first job's handoff, inherits its unchanged `wait.started` and
`wait.deadline`, and polls only while targets are pending and the deadline has
not passed. When the first job completes its 310-minute window (which tolerates up to one
failed mint per job), the continuation's own 310-minute window reaches the
615-minute maximum, so one continuation job suffices. Under a normal
default-horizon wait that reaches completion or the 300-minute deadline, the
continuation mints nothing and passes the state through unchanged; if the first
job ended early before the deadline with targets still pending, the continuation
may still poll until the deadline.
The continuation, or a wait job that ends at or after the deadline or is
cancelled, records `release unfinished at wait deadline or interrupted wait` once
on each unfinished target. A missing, foreign or invalid continuation handoff
produces a conservative failed state with no poll mint. Wait ignores same-name
artifacts created before the
current attempt started. Each completed attempt must supply exactly one
`hexalith-release-outcome` artifact. It must be unexpired, identify the
correlated run and head, and contain only `outcome.json`. Wait checks the run
again after reading artifacts. If a rerun started during that read, polling
continues with the newer attempt. An unreadable confirmation leaves the target
eligible for another poll within the existing deadline. Complete-mode releases
may intentionally publish a SHA older than the dispatched run's head.

For unheld targets, successful `published`, `nothing` and `disabled` outcomes pass. A successful
`ready` outcome requires the separate `hexalith-release-ready-<attempt>`
artifact from the exact successful target attempt. It contains only
`ready.json` (`hexalith.release-ready.v1`). The target writes it after
authenticating the original archive bytes and inventory, verifying all package
and container publications, and reading back the canonical package publication
asset. The existing `hexalith-release-outcome` artifact and its single
`outcome.json` member remain unchanged. If the required proof upload fails, the
target records `failed` in that outcome. Other outcomes do not require proof.

Nightly authenticates the ready ZIP in memory and correlates the proof with
the target repository, run, attempt, dispatch head and ready outcome. The
proof's source may be older than the dispatch head, but must be its ancestor.
The bot-marked draft must agree with the proof's original producer, archive ID
and digest, and package and container inventories. Nightly verifies the
producer and archive metadata through GitHub but never downloads the original
archive. It checks the canonical asset against the target-verified asset ID,
size and digest, even for an empty package inventory.

The pinned Builds finalizer performs the release update. Immediately before
one PATCH, Nightly rechecks the marked draft and body, version tag, asset
metadata, and then the successful attempt. After finalization it reads the
release anew by ID and requires the same body, an immutable release, the same
asset identity, the version tag peeled to the release SHA, and the same
successful attempt. If the tag already existed, it must retain the same root
object. The `Verified ready publication` log line records the
resulting identities without changing the Nightly handoff. A change can still
land between requests. A conflict observed before PATCH prevents the write,
and a conflict observed afterward fails the row even if an immutable release
now exists. A failed slot stays failed on re-entry. Nightly never retries an
uncertain PATCH, rolls back a release, or
rebuilds or republishes packages or images. A nonsuccess run, failed or
unreadable outcome or ready proof, unfinished run, failed eligibility, or
missing orchestration state also fails the night.

Each App job mints its own tokens through the pinned mint action. Dispatch and
publication use one explicitly scoped token per target. The delivery barrier
uses Actions read on CiCd. A dispatch token has Actions write on its one target,
plus Administration read on a module for the immutable-release check. Wait uses
Actions read on only its dispatched repositories. A publication token has
Contents write, Workflows write and Actions read on its one target. Each wait
job has nine possible slices of at most 40 minutes each that share the
aggregate deadline; eight cover a job's 310-minute window and the ninth keeps it
covered when one slice's mint fails. Each slice mints a fresh token scoped to
the targets still pending in that slice. Mint epochs are recorded before the mint action;
every authenticated operation reserves time before the 50-minute use limit.
Mint failure never falls back to an older token. `skip-token-revoke: true`
prevents the action's post-job revocation from using an aged token; unused
tokens expire after GitHub's normal one hour. These mints require the CiCd
App installation (`vars.HEXALITH_CICD_APP_CLIENT_ID` and
`secrets.HEXALITH_CICD_APP_PRIVATE_KEY`, available only to the `cicd-app`
environment) on CiCd, Builds and every adopted module, with installation
permissions covering Actions read/write, Administration read, Contents write and
Workflows write. A missing installation or permission fails only the affected
mint and its target. `cicd-app` must let `main` runs, including scheduled ones,
start without reviewer approval; otherwise the jobs wait instead of running
unattended. Job limits are 180 minutes for dispatch, 330 for each of the two
wait jobs and 55 for publication, all under GitHub's 6-hour job limit. The
dispatch, wait and publication controllers stop scheduling work after 170, 320
and 46 minutes respectively, leaving checkout, mint, finalization and
upload reserve. No cache, module checkout or
module code runs in an App job.

The token-free phase artifacts are `hexalith-nightly-dispatch-<attempt>`
(`dispatch.json`), `hexalith-nightly-wait-<attempt>` (`wait.json`),
`hexalith-nightly-wait-continuation-<attempt>` (`wait.json`) and
`hexalith-nightly-nightly-<attempt>` (`nightly.json`). They are kept for 90 days.
Each job accepts only its immediate predecessor's artifact name, so
`publish-ready` refuses the first wait job's artifact.
Upstream artifact IDs are carried through job outputs; downloads authenticate
the current nightly run, attempt, source, phase, registry and exact JSON member.
ZIPs are bounded and read in memory. Tokens and keys never enter these files.
Missing outputs or downloads produce explicit orchestration failures.
Dispatch, both wait jobs and publish-ready use their existing job token for the Builds
release and tag REST checks during initialization. Git object fetches are
credential-free and must match the verified tag and source identities.
Terminal JSON API request failures retain bounded, credential-redacted response
messages, request IDs, rate-limit/required-permission headers, attempt counts
and anonymous/scoped authentication context. Clipped fields and unreadable
response bodies are identified; response-message URLs are omitted. Artifact
download failures retain their existing diagnostics. A bare historical HTTP 403 cannot
establish a permission refusal: rate-limit and response evidence are required.
Diagnostic response reads have a two-second whole-operation limit and never
change retries, credentials or release verification.
Each job seeds a conservative failure document before checkout, outside its
cleanup directory, so unavailable controllers still leave a failed artifact
and summary. Normal initialization replaces that seed with the committed
registry and available observations.

The separate Evidence workflow checks pull requests and eligible pushes to
`main`. Nightly's pre-dispatch and post-bump checks observe Delivery.
GitHub suppresses push workflows for job-token writes. The nightly bump can
update only the Builds pin and existing rendered files, and keepalive is an
empty commit.

Open the nightly Actions summary for every target's verdict and available run
link, or download `nightly.json` for the same observations and short reasons.
Release details remain in those target runs. Upstream failure still permits
the later jobs to collect results and finalize reports. Explicit cancellation
stops new mints, dispatches and publication; finalization and upload may still
run with observations already available. A fresh manual dispatch, or re-running
all jobs, dispatches a new set of exact runs for eligible, unheld targets.
Their release workflows retain
responsibility for safely completing their original drafts. Re-running only
failed jobs is unsupported: GitHub reuses earlier attempts' job outputs, which
the attempt-bound handoff refuses, so a rerun of a failed wait, wait
continuation or publish-ready job fails closed without publishing. The dispatch job is red
whenever any target failed eligibility or dispatch; re-running failed jobs then
re-runs dispatch and its dependents, which dispatches a fresh set of exact runs
just like re-running all jobs. Unverified pre-existing publication is never
treated as proof that this nightly published a ready result.

Once nightly has run, hourly delivery's existing freshness check fails if the
last main nightly run is older than 26 hours. The bump waits for
`publish-ready` to finish, even if publication fails. Keepalive continues
after ordinary failures. A failed nightly job makes the overall night fail.
Explicit cancellation stops new work.

The duplicate scan runs independently at **03:07 UTC** or by manual
dispatch on `main`. It reports its own verdict in Actions. Successful uploads
retain `report.json` and `summary.md` for 90 days in
`hexalith-nightly-scan-<attempt>`. See the [duplicate scan runbook](duplicate-scan.md).

## Testing on demand

Dispatch `nightly.yml` on `main` to test the nightly without waiting for 02:17
UTC; it runs the same jobs and really releases, publishes and bumps. First
confirm that no `nightly.yml` run is queued or in progress. Start with an idle
Delivery queue and avoid CiCd pushes until the `dispatch` job finishes. Only the
maintainer or an interactive CiCd session dispatches. Run time depends on the
Delivery queue and target releases. Judge it with
`python3 tools/nightly_acceptance.py --run <id> --module <Repo>`.
Each selected module needs an explicit `pass` in its nightly row.

While the Works hold applies, this reader fails `Hexalith.Works` even if an
older controller reported success. It matches that target across ASCII case
variants and rejects case collisions in the registry. The report retains the original release
outcome and nightly aggregate. The reader skips Works release, CodeQL,
delivery and scan checks, so the failed receipt has no deciding Works scan
or publication proof. Other selected modules are judged independently.
A local refusal does not establish that the hosted bootstrap enforces the hold.

For each other dispatched module the reader checks eligibility, the exact
release run, CodeQL, any required post-bump delivery, and duplicate scan
coverage for the dispatch commit. For a
historical attempt with a scan job, the reader authenticates that attempt's
artifact. For an on-demand scan, start it after the current Nightly attempt
starts while the live module heads still match the dispatch SHAs; a Nightly
rerun needs a new scan. The reader checks up to 100 completed `scan.yml` runs
on `main` created at or after the current Nightly attempt started. A longer or
incomplete listing leaves coverage unproven. The current attempt of the first
qualifying run, ordered by creation time and run ID, decides coverage for each
module with an exact dispatch-commit row. A run whose attempt changes while its
report is read is skipped as unreadable. An absent or stale row leaves
coverage unproven. A failing row, a run-level error in the selected report, or
a duplicate involving the module fails acceptance even if a later scan is
clean. A failing row passes only when each of its errors is a
[reviewed coverage gap](duplicate-scan.md#reviewed-coverage-gaps) recorded for
the module. Findings confined to other modules can fail the scan run while this
module passes acceptance. Scan coverage can be pending after a successful
Nightly run. `--checkpoint pilot` also checks the bump and keepalive.
Dispatching Nightly again without a fix only reports nothing to release.

`--receipt <path>` writes the identity-only receipt, and the tool exits 0 when
every named module passes, 1 when any fails, and 2 when the run is rejected or
unreadable. Alongside the compact receipt, record each available dispatch SHA.
For each deciding scan, record the run and attempt and the artifact name, ID
and SHA-256 digest.

For the ready-proof rollout, first release Builds through its existing release
flow and confirm the immutable tag and revision. Let CiCd bump to that tag and
deliver the compatible callers. Confirm eligible callers have received the pin
before activating strict Nightly publication. Older ready attempts without
compatible proof cannot be published by the strict writer. Verify the rollout
with a new eligible, package-bearing target that actually ends `ready`. A
direct `published`, a no-op, or a historical run does not exercise the handoff.
Record the Builds pin, Nightly and target run links, target attempt and source,
ready artifact ID/digest, original archive and inventories, publication asset
ID/size/digest, central verdict, immutable release and peeled tag. Retain
identities and digests, not copies of the release payloads.

## Builds bumps and rollback

The producer fetches current CiCd `main`, independently of the scheduler SHA,
and selects the numerically newest stable `vX.Y.Z` in `builds-version`'s major.
It excludes `builds-skip`. Every acceptable release must be published, immutable,
authored by `github-actions[bot]`, agree with the remote and locally peeled tag,
and be ancestral to current Builds `main`. Incomplete release or tag evidence
fails the bump. A different major requires an explicit maintainer change.

To roll back, restore `builds-version`, add the bad newer tag to `builds-skip`,
re-render and commit the pin, policy and output together. `builds-skip` contains
one exact stable tag per line, for example:

```text
v5.2.0
v5.3.1
```

Empty lines are ignored. Whitespace-only lines, comments, ranges and malformed
tags are rejected with their line number. An absent skip file is treated as an
empty policy, so deleting it re-admits every previously skipped tag. With no
newer acceptable unskipped release, the producer
reports a successful no-change and no push, dispatch or propagation wait occurs.
No acceptable release is a verification failure.

The UTC creation date of the nightly run is its stable night key, including
reruns that cross midnight. A successful automatic bump records
`hexalith-nightly-bump: YYYY-MM-DD` in the body below the exact subject
`build(cicd): bump Builds to vX.Y.Z`. A reachable matching automatic bump on main
makes all later runs for that night no-change. A following UTC night may bump
again. Unreadable history fails this guard.

The producer renders in a disposable live-main checkout, locally commits the
candidate, and runs the shared global gate with the pin-dependent tool suites.
Only a successful candidate exposes `candidate.json` in
`hexalith-nightly-bump-<attempt>`. The separate
`hexalith-nightly-bump-report-<attempt>` (`bump.json`) records candidate, no-change
or failure observations. The isolated stdlib writer authenticates
the artifact's run, attempt, source, name and digest; reconstructs and hashes its
Git objects without executing them; and independently rechecks main, release,
tag, schema and night evidence. It allows only `builds-version` and existing
regular rendered files with the exact tag/commit substitution, plus newly
introduced CI JSON keys justified by the selected tagged schema's defaults.
It rejects unrelated edits, path additions/removals, mode changes and symlinks.
A main or eligible-release race fails the night without rebasing or retrying an
uncertain push. The push is an ordinary fast-forward of the exact validated
commit.

The default transport is the writer job's `GITHUB_TOKEN`, scoped to Contents and
Actions write. After confirmed push it explicitly dispatches `deliver.yml` on
main because token push events do not create downstream workflow runs. The
manual **qualify-bump** input runs only an isolated inert rendered-workflow
probe on main. It skips releases, production bump, delivery and keepalive.
It must record the remote SHA/tree and remove its probe refs. Hosted evidence
and the conditional App fallback are tracked in
[`nightly-bump-qualification.md`](nightly-bump-qualification.md). Fixture success
alone does not qualify the hosted transport. A definite nested-path Workflows
permission rejection selects a fresh CiCd-only Contents/Workflows write App
mint in `cicd-app`, the same verifier, and no explicit delivery dispatch; its
push trigger starts delivery. Other authorization or transport failures leave
qualification incomplete.

## Propagation and schedule keepalive

A confirmed push starts one aggregate 90-minute delivery and module-CI wait,
even when its subsequent explicit dispatch or report upload failed. The writer
job's failure remains red while observation collects available propagation links.
It polls every 60 seconds. Initialization reads the current Nightly run's
creation time using the observer job's own Actions-read token. The observer
accepts only noncancelled main
`deliver.yml` runs on the bump commit or a proven descendant whose current
attempt actually started its `deliver` job. It selects the earliest qualifying
creation time, then run ID, and authenticates the sole current-attempt
`hexalith-delivery` report before reading its actual pushed module commits,
including repair pushes after skipped advancement. The report never authorizes
a repository: authorization comes from the bumped-main registry and valid
ancestral `delivered/<Repo>` refs, capped at 17 modules and excluding Builds.

For every pushed commit in an unheld module, the first completed noncancelled main `ci.yml`
run on that commit or a proven descendant decides, ordered by completion time
then run ID. Only success passes; a later green result cannot hide a selected
red result. Delivery failure, a missing or invalid report, a skipped deliver
job, missing module CI or aggregate timeout fails the observation job. Sibling
links and diagnostics survive earlier failures in
`hexalith-nightly-delivery-wait-<attempt>` (`report.json`). Four possible App
mint/poll slices each last at most 40 minutes and share the same deadline, so a
failed mint cannot extend it or reuse an old credential. These tokens have
Actions read on CiCd and the unheld members of the independently authorized
module union. The candidate retains Works in the inventory when present,
excludes it from polling and fails propagation even on an earlier successful report.
No rendering, tests, linting or artifact code runs in this App job.

Keepalive runs even after failed or skipped ordinary prerequisites. It attempts
`nightly.yml`, `deliver.yml` and `scan.yml` enable calls independently, accepting the
API's empty HTTP 204 response. It fetches fresh main and uses its UTC committer
timestamp. Only a tip older than 50 days receives an empty
`build(cicd): keepalive` commit with that exact tip as parent; it never overwrites
a racing main. Enable and push failures remain red and are recorded in
`hexalith-nightly-keepalive-<attempt>` (`keepalive.json`). The enable API is the
primary protection against GitHub's 60-day schedule disable; the empty commit
is secondary. If Nightly stops and workflows become disabled, the maintainer
must re-enable them.

New job limits are 55 minutes for bump, 55 for bump-push, 105 for propagation and
15 for keepalive. Dispatch, release wait, wait continuation and publication use
180/330/330/55 minutes. Every App
mint belongs to its job, records its epoch before the action starts, reserves
time before the 50-minute use boundary and uses `skip-token-revoke: true`.
No token is carried through reports or artifacts. Push/qualification observations
are in `hexalith-nightly-bump-push-<attempt>` (`bump-push.json`); available links
also appear in the Actions summary. Missing producer outputs are failures or
skipped downstream jobs, never inferred to mean no-change.
