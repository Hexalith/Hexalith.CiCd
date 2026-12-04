---
title: 'Spike: OCI containers and NuGet/login in the publish composite'
type: "feature"
created: '2026-11-10'
status: "done"
review_loop_iteration: 0
followup_review_recommended: false
baseline_revision: "ea119a17931d42c34dcfc0ce2957f523a78c9d7a"
implementation_repository: references/Hexalith.Builds
implementation_baseline_revision: f81486cb532e2e166f5c363fa8e9f75c1313c2a1
context: []
warnings: [oversized]
deferred:
  - summary: >-
      Retire or narrow the story 3-1 spike publishing credentials that remain live after the spike: the nuget.org policy `Hexalith.Builds CiCd`, the Zot principal `cicd-publish-spike-3-1`, and the spike push pair stored as `HEXALITH_REGISTRY_PUSH_*` in Builds `hexalith-release`.
    evidence: |-
      The temporary workflow and action were removed in Builds 82eebdbff0074f62abe5a6b9a14a6ae9bd62b469, but the confirmed nuget.org policy is still active (owner Hexalith, workflow publish-spike.yml, environment hexalith-release, glob *, push new packages/versions plus unlist/relist).
      Any future publish-spike.yml merged to Builds main could therefore push any Hexalith-owned package. That contradicts spine line 220: after adoption, a repository's only Trusted Publishing policy is for release.yml, scoped to its package-ID prefix (Builds from its rewrite, AD-19).
      Builds hexalith-release also stores the spike-only Zot pair under the production secret names, while enforcement.md expects the module's own push identity there.
      The intent required preserving these configured inputs, and removing them needs maintainer nuget.org, GitHub and Zot administration, so this follow-up review records the work rather than performing it.
    location: >-
      nuget.org Trusted Publishing policy `Hexalith.Builds CiCd`; Hexalith/Hexalith.Builds environment `hexalith-release`; Zot principal `cicd-publish-spike-3-1`
    severity: medium
ticket: 31
v6_key: "3-1"
---

## Migrated acceptance contract

Ticket requirement trace — R12. This is the v7 mapping of the original scope, not new verification evidence.

Prove that containers built once as OCI archives can be pushed from a remote publish composite and that NuGet/login works inside it, or apply the spine's Deferred fallback (NuGet/login in the caller's publish job, its key passed as a composite input), and decide whether publish adds build provenance (AD-17, spine Deferred). Record the answers so the spine and the spec are updated before 3-2 builds on them.

Original v6 acceptance and handoff (story 3-1)

Work in references/Hexalith.Builds; commit and push there.


<intent-contract>

## Intent

**Problem:** AD-17 depends on publishing previously built OCI archives and on NuGet Trusted Publishing from a remotely resolved composite. Neither boundary is proven; signed build provenance is a separate deferred decision that story 3-2 needs settled.

**Approach:** Run an isolated hosted spike, record verifiable results, and update the spine and spec companions. Prove nested NuGet/login or its prescribed caller-login/key-input fallback; decide provenance from explicit evidence. This invocation produces the plan only.

## Boundaries & Constraints

**Always:** Work in Builds on main; use new files, Python >=3.12 standard library, SDK from global.json, Release/package mode and Builds restore trust. Separate source-building from a publisher with no repository checkout; resolve trusted scripts from GITHUB_ACTION_PATH. Pin actions by full SHA and downloaded tools by version and integrity. Use a caller-owned hexalith-release job with explicit credentials and id-token: write. Preserve archive/index/child digests and retry the original artifact without rebuilding. Record full Git revisions, artifact identity and hosted run links.

**Prerequisite gate — provision first:** Before creating or deploying executable spike files on any resumed implementation, recheck maintainer-provisioned prerequisites in `Hexalith/Hexalith.Builds`: `hexalith-release` restricted to the `main` branch with no reviewer or timer; a matching `publish-spike.yml` / `hexalith-release` NuGet Trusted Publishing policy with permitted package scope and accessible `HEXALITH_NUGET_USER`; and a recorded isolated Zot destination/version-shaped tag with a scoped push credential pair available to the publish job. A checked prerequisite task from an earlier blocked attempt does not satisfy this gate. Missing or unverified prerequisites stop implementation; HTTP 403 establishes an access limitation, not absence. Another repository's environment or the existing `production` environment does not satisfy this caller's prerequisites.

**Supplied spike inputs — 2026-11-10:** Use `registry.hexalith.com/cicd-publish-spike-3-1` with tag `0.0.0-spike.20261110`. The dedicated principal `cicd-publish-spike-3-1` has `read`, `create` and `update` only on that exact repository, with no delete grant. The caller's Builds `hexalith-release` environment holds `HEXALITH_REGISTRY_PUSH_USERNAME` and `HEXALITH_REGISTRY_PUSH_PASSWORD`; pass these explicitly to the publish job. Environment variables `HEXALITH_REGISTRY_SPIKE_REPOSITORY` and `HEXALITH_REGISTRY_SPIKE_TAG` record the destination and tag. `HEXALITH_NUGET_USER` remains the existing organization variable selected for Builds. The maintainer confirmed the matching NuGet policy is configured; the environment and registry prerequisites have the provisioning evidence below. That dated evidence supplies confirmation of protected setup for preflight; an automated agent need not enumerate or expose secret values or obtain administrative credentials. Recheck externally readable environment settings and configured input references on resume; a protected-metadata HTTP 403 alone does not invalidate the recorded provisioning. Runtime authentication failure still blocks the experiment and is not a composite-failure verdict.

**NuGet prerequisite correction after hosted failure — 2026-11-10:** Run `42785806980` returned HTTP 401 for both login placements: the policies visible to the selected account expected `build-release.yml` or `builds-release.yml`, not `publish-spike.yml`. This runtime evidence supersedes the earlier NuGet policy confirmation above. The maintainer chose to repair the matching spike policy prerequisite and supplied the renewed confirmation below. Before restoring or deploying the temporary harness, use that confirmation as protected policy setup evidence and recheck externally readable environment settings and configured input references. Preserve existing release policies and the shared username variable. Confirmation permits the hosted comparison, not a successful-login claim; both placements failing remains blocked, and the fallback is proven only when caller login succeeds while nested login fails.

**Confirmed NuGet policy repair — 2026-11-10:** The maintainer supplied active policy `Hexalith.Builds CiCd`, package owner `Hexalith`, publisher `GitHubActions`, repository owner `Hexalith` (GitHub ID `80614290`), repository `Hexalith.Builds` (GitHub ID `952945989`), workflow filename `publish-spike.yml` and environment `hexalith-release`. Its package glob is `*`; its allowed operations are `Push new packages and package versions` and `Unlist or relist package versions`. The maintainer explicitly confirmed that NuGet user `jpiquot` created this policy; read-only GitHub metadata confirmed `HEXALITH_NUGET_USER=jpiquot`. This satisfies the renewed policy/account/scope confirmation prerequisite without granting the spike any package publication or modification work. Preserve these configured inputs and resume the remaining hosted experiments; no OIDC exchange was performed during this resolution.

**Resume the original build:** After the prerequisite gate passes, restore the retained temporary harness/action and reuse artifact ID `13749161812`, producing run `42785806980`, source revision `5780b026ebfb194392c93b2546126a960aa0b30a`, ZIP digest `sha256:a49aa577b8807fbdb1e42bf6bcbf12e071c6f66c9054e0aed793fd8ddc2083d1`. Supply the recorded artifact inputs to skip the build job and retain the same registry destination/tag. Revalidate authenticated artifact metadata and content; recorded expiry is `2027-02-08T08:50:41Z`. An unavailable, expired or mismatched original artifact blocks the re-drive; do not silently rebuild or substitute another artifact. OCI transport/replay, login placement and provenance acceptance remain open until their hosted proofs complete.

**Never:** Change frozen module-facing actions/workflows, the existing builds-release.yml, production release behavior, Git tags, published NuGet packages, module pins or stories.yaml orchestration fields. Do not turn missing policy/credentials or a service outage into a composite-failure verdict. Do not implement the release state machine or treat OCI labels as signed attestations. During this planning invocation, do not create executable spike files, dispatch workflows or publish anything.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
| --- | --- | --- | --- |
| OCI handoff | One build's archive and authenticated artifact identity; linux amd64 and arm64 | Clean remote publisher pushes the version tag; registry root, child manifests and blobs match the archive | Digest/platform mismatch fails the proof |
| Retry | Same original artifact and destination version | Identical content, no compile/pack, no replacement from another build | Conflicting destination digest fails |
| Invalid artifact | Wrong run/ID/digest, corrupt archive or incomplete graph | Stop before registry writes | Nonzero diagnostic; retain sanitized evidence |
| Nested login | Matching caller policy/environment and OIDC permission | SHA-pinned NuGet/login inside remote composite returns a masked nonempty temporary key | No NuGet package publication is needed |
| Fallback | Nested login fails while caller login succeeds under the same policy | Caller login first; explicit nuget-api-key input reaches the composite successfully | Both failing is environment-blocked, not fallback proof |
| Policy repair after shared HTTP 401 | Active `Hexalith.Builds CiCd` policy and `jpiquot` creator confirmed with the exact caller fields, glob `*` and recorded operations | Use the dated policy confirmation for protected preflight; recheck readable environment settings and input references, then compare both placements using the original artifact inputs without rebuilding | New runtime authentication failure blocks again; preserve release policies and shared username variable; no composite/fallback verdict from shared failure |
| Missing or unverified prerequisite | Matching Builds spike policy, scoped push identity, destination/tag, username variable or required environment is missing or unverified | Stop implementation before creating or deploying executable spike files; record the exact prerequisite and recheck on resume | Treat HTTP 403 as unverified; preserve existing policy and production environment; make no composite-failure or fallback verdict |
| Provenance | Downloaded package bytes and immutable image digests | Adopt only after verifiable subject/source identity and supported permissions; otherwise record a reasoned exclusion | Infrastructure failure alone leaves the spike blocked |

</intent-contract>

## Code Map

Builds-relative unless prefixed with CiCd. The implementation retains the isolated fixture, archive driver, publisher helper, eleven behavioral controls and sanitized evidence. The renewed gate and original-artifact checks passed before restoration. Hosted run `42791957667` passed nested/caller login, original-artifact OCI publication and fresh-job replay, with build skipped. Signed build provenance is excluded by exact upstream source/identity analysis; the temporary action/workflow are removed after evidence retention. Historical policy failures remain below.

- `.github/workflows/builds-release.yml:36,71` — production caller login and temporary-key handoff already exist; preserve bytes. Recorded nuget.org policy names this workflow and production, not the proposed spike.
- `Github/publish-containers/publish-containers.sh:189` — frozen direct build-and-push implementation, not archive reuse. `oci_registry_validator.py:212,268,299,348` supplies read-only graph-validation examples.
- `Props/ContainerProvenance.targets:4` — build-time OCI labels; `.github/workflows/domain-release.yml:1067` — frozen signed package-attestation example.
- `Github/lib/ci_pipeline.py` (`build_flags`, `restore_and_build`), `NuGet.ci.Config`, `global.json` — reuse SDK/trust/package-mode conventions without changing shared CI. Sample from 2-6 remains unchanged.
- `Tools/ci/{lint_workflows,run_python_tests,check_public_api}.py` and README — existing lint, dual-interpreter discovery of Github/lib/tests, and Git-object API checks. package.json/lock and commitlint.config.mjs pin commitlint 21.2.4.
- New `docs/cicd-3-1-publish-composite-spike-plan.md` — committed Builds execution plan, prerequisites, decision rules and primary-source links. New `docs/cicd-3-1-publish-composite-spike-results.md` — implementation's final evidence and production-interface handoff.
- CiCd spine `AD-7/9/10/11/17/20` and Deferred; `SPEC.md`, `pipeline-stages.md`, `enforcement.md`, `.memlog.md` under `_bmad-output/specs/spec-cicd/` — authoritative decision write-back. Prior stories establish the freeze, shared build flags and sample; their unrelated deferred CI/Windows issues are outside this spike.

## Tasks & Acceptance

**Execution:**

- [x] `docs/cicd-3-1-publish-composite-spike-results.md` — begin with prerequisite evidence: main-only hexalith-release, a matching publish-spike.yml nuget.org policy, HEXALITH_NUGET_USER, and an isolated Zot destination with its scoped push pair. The maintainer supplies unavailable policy/credentials; record blocked and stop if absent or unverified. Retain existing policies and legacy environment. This check precedes executable spike-file creation or deployment and must be repeated on every resume. **Blocked outcome recorded on resumed execution:** the environment was absent; remaining policy/credential prerequisites could not be verified. This checkbox records that earlier blocked outcome, not a passed prerequisite gate. **Resolution update:** the supplied inputs and dated prerequisite evidence below supersede that earlier absence; the confirmed `Hexalith.Builds CiCd` policy and `jpiquot` creator supersede the policy assumption invalidated by the hosted HTTP 401. Reconciled on this re-drive: readable preflight and original-byte verification passed before executable restoration; hosted run `42791957667` now supplies the remaining proof.
- [x] `Samples/PublishSpike/{PublishSpike.csproj,Program.cs}` and `Tools/spikes/publish_spike.py` — create an isolated SDK-container fixture and build/archive driver; emit both platforms once plus a local-only package for optional provenance. Select and integrity-pin Skopeo distribution in new `Tools/spikes/publish-tools.json`; inspect actual SDK archive compression/layout and reconcile containers/*.tar without rebuilding images.
- [x] `Github/lib/publish_spike.py`, temporary `Github/publish-spike/action.yml` and `.github/workflows/publish-spike.yml` — build in a read-only job, transfer its artifact, and publish through a full-SHA remote action reference in a separate job without checkout. Use Skopeo copy --all --preserve-digests as the candidate; verify remote graph and replay the original artifact. Resolve support scripts through GITHUB_ACTION_PATH; reserve Github/publish for the production story.
- [x] `Github/publish-spike/action.yml` and `.github/workflows/publish-spike.yml` — prove nested login and the same-context caller control; implement and exercise key-input fallback only on discriminating failure. Evaluate signed package/container provenance with truthful builder/source identity, no extra build or source execution; adopt only when both subject classes verify and added permissions remain confined to publish. Record inclusion or exclusion with rationale.
- [x] `Github/lib/tests/test_publish_spike.py` — exercise artifact, graph, retry-conflict and login-failure cases above through real helper/command effects; no workflow-text assertions. Local controls supplement hosted proof.
- [x] `docs/cicd-3-1-publish-composite-spike-results.md`; CiCd `_bmad-output/initiative-cicd/architecture-cicd-2026-11-07/architecture-cicd-2026-11-07.md` and `_bmad-output/specs/spec-cicd/{SPEC.md,pipeline-stages.md,enforcement.md,.memlog.md}` — settle tool/distribution pins, archive format/naming, login placement/input, provenance and permissions consistently before 3-2. Update only affected clauses; append the evidence event. Remove `.github/workflows/publish-spike.yml` and `Github/publish-spike/action.yml` after retaining exact-source evidence; retain the reproducible fixture/helpers/tests. No Builds release while the experimental action exists.
- [x] `docs/cicd-3-1-publish-composite-spike-plan.md`, CiCd gitlink `references/Hexalith.Builds` and this id-keyed story file — validate, commit/push implementation when resumed; review the Builds delta from implementation_baseline_revision plus CiCd delta from baseline_revision. Stage the updated Builds gitlink with this story. For this invocation, commit/push only the Builds plan, record planning checks, set ready-for-dev and halt.

**Acceptance Criteria:**

- Given any missing or unverified publishing prerequisite on resumed implementation, when preflight runs, then no executable spike files are created or deployed, the exact blocker is recorded, and no OCI/login/provenance decision or completed-spike claim is made. Implementation proceeds only after all prerequisites have recorded confirmation, including renewed confirmation of the matching spike policy's creator, package glob and operations after the shared HTTP 401. The resumed hosted run consumes the recorded original artifact without rebuilding; a failed artifact identity/availability check remains blocked.
- Given the deployed experimental action, when the hosted caller runs without a repository checkout in publish, then its registry tag resolves to the entire graph built in the separate job and replay succeeds from that job's original artifact.
- Given valid caller publishing prerequisites, when both NuGet login placements are exercised, then the results document identifies a proven placement and any required public key input, with sanitized exact-source hosted evidence.
- Given the completed spike, when story 3-2 reads the spine and spec companions, then OCI tooling/format, login placement and provenance have consistent final decisions and the OCI/login and provenance Deferred entries are resolved.
- Given this planning-only invocation, when its delivery is inspected, then Builds contains only the new plan document, this story is ready-for-dev with all implementation tasks unchecked, and no experimental run or publication is claimed.

## Spec Change Log

- 2026-11-10 — The maintainer chose provision first: retain the required Builds environment and all publishing prerequisites before implementation. Clarified mandatory preflight on every resume, the meaning of the previously checked blocked task, and unverified-access handling. Resolution remains pending provisioning: live checks found only `production` in Builds and Platform; creating Builds `hexalith-release` with the current token returned HTTP 403. No hosted proof or satisfied prerequisite is inferred from this decision.
- 2026-11-10 — Corrected authentication selection: the local Codex configuration selects the restricted CiCd-agent profile; the maintainer's existing standard GitHub CLI profile can perform the authorized administration. Using that profile, created Builds `hexalith-release` and verified exactly one allowed deployment policy (`main`, type `branch`), with no reviewer or timer. Confirmed the existing organization variable `HEXALITH_NUGET_USER` selects Builds. The matching NuGet policy and isolated Zot destination/tag/scoped push pair still require confirmation; the resolution marker remains unwritten. Recorded the profile-selection procedure in the repository README and local Codex developer instructions for future sessions.
- 2026-11-10 — The maintainer confirmed NuGet setup complete in response to the required `Hexalith/Hexalith.Builds` / `publish-spike.yml` / `hexalith-release` policy configuration. This is maintainer confirmation, not an executed OIDC exchange or login-placement proof; no unreported package-scope pattern is assumed. The remaining prerequisite is the isolated Zot destination, version-shaped tag and scoped push credential pair. A fresh owner-profile metadata check found zero secrets in Builds `hexalith-release`; resolution remains pending that setup.
- 2026-11-10 — At the maintainer's direction, used Kubernetes on `192.168.1.30` to provision the isolated Zot spike principal and exact repository rule, preserving existing configuration and password entries. Stored its new push pair and destination/tag in Builds `hexalith-release`, restarted Zot successfully, and verified authentication and scope without creating registry artifacts. Recorded all supplied inputs in the intent contract and clarified that dated provisioning evidence confirms protected setup for automated preflight. The prerequisite block is resolved; hosted OCI, login-placement and provenance proof remains implementation work for the re-drive.
- 2026-11-10 — The maintainer chose to repair the spike policy prerequisite after run `42785806980` returned HTTP 401 for both login placements. Superseded the earlier NuGet policy assumption, required renewed confirmation of the selected policy creator, exact caller fields and permitted package scope, and made original-artifact reuse explicit for the re-drive. Existing release policies and the shared username variable remain preserved. At that point policy setup confirmation and its package scope were still pending; no successful exchange or completed spike was inferred.
- 2026-11-10 — The maintainer supplied the active `Hexalith.Builds CiCd` policy with the exact spike caller fields and GitHub owner/repository IDs, package owner `Hexalith`, glob `*`, and push-new-package/version plus unlist/relist operations. Explicitly confirmed creator `jpiquot`, matching the existing organization variable read through the command-local maintainer GitHub profile. Recorded this as protected setup confirmation and clarified preflight, original-artifact reuse and the still-open hosted acceptance. No policy, shared variable, implementation or workflow status was changed in this resolution.

## Resolution prerequisite evidence — 2026-11-10

- Renewed NuGet evidence after the shared HTTP 401: the maintainer supplied active policy `Hexalith.Builds CiCd`, package owner `Hexalith`, publisher `GitHubActions`, repository owner `Hexalith` / `80614290`, repository `Hexalith.Builds` / `952945989`, workflow `publish-spike.yml`, environment `hexalith-release`, glob `*`, and operations `Push new packages and package versions` and `Unlist or relist package versions`. The maintainer separately confirmed creator `jpiquot`. Read-only organization-variable metadata confirmed `HEXALITH_NUGET_USER=jpiquot`; the restricted profile could not read that metadata (HTTP 403), while the existing maintainer profile could, using only a command-local override. No credential values were read or printed, and no hosted authentication claim follows from this confirmation.
- Builds `hexalith-release` has exactly one deployment policy, branch `main`, and no reviewer or timer. `HEXALITH_NUGET_USER` is nonempty and its organization-variable selection includes Builds. NuGet policy completion is maintainer-confirmed; no OIDC exchange was run in this resolution session.
- Zot v2.1.20, commit `3b5796d834e8661ea661a5fcc47add8d4405aebf`, runs in context `jpiquot@local`, namespace `registry-distribution`, deployment `distribution-registry`. The candidate passed the installed binary's configuration validator. Resource-version-guarded patches appended one bcrypt principal and one exact repository rule; the old configuration and password rows were verified preserved. Existing grants were copied into the exact rule so repository-pattern precedence does not remove their access. The deployment rolled out successfully with one available replica.
- The new identity returned HTTP 200 for `/v2/`; an incorrect password returned 401. An invalid-digest upload request on the isolated repository returned 400 `DIGEST_INVALID`, confirming create authorization; the same request outside it returned 403. Reading an existing production repository and deleting a nonexistent digest in the isolated repository both returned 403. The isolated repository's tag listing returned 404 `NAME_UNKNOWN`. The installed [handler rejects that malformed digest before starting an upload](https://github.com/project-zot/zot/blob/3b5796d834e8661ea661a5fcc47add8d4405aebf/pkg/api/routes.go#L1708-L1750); no upload session, manifest, blob, image tag or package was published.
- GitHub readback confirmed the two new environment-secret names and the destination/tag variables listed in the intent contract. Credential values were never printed. These are prerequisite checks; no hosted spike, archive transport/replay, NuGet placement experiment or provenance experiment has run.
- The sanitized [prerequisite evidence](../../../../.bmad-loop/runs/20261110-023240-d0a1/resolve/3-1/prerequisite-evidence.json) retains the identities, resource versions, configuration hash and HTTP outcomes. Re-drive the remaining implementation tasks against these supplied inputs; leave their experimental acceptance criteria open until executed proof exists.

## Review Triage Log

### 2026-11-10 — Review pass
- verdicts: 17 findings — high 0, medium 4, low 8, false 5, maybe-false 0
- findings (layer report order; matching descriptive observations from intent alignment are confirmations, with its three possible divergences recorded below):
  - `[medium]` `[patch]` Verification gap: artifact-storage token separation had no caller-level regression test — added a real urllib/socket transport test observing authenticated metadata/archive requests and a token-free storage request, plus metadata, corrupt-download and insecure-redirect failure controls.
  - `[medium]` `[patch]` Blind hunter: registry redirects forward Basic credentials — Registry.get now reuses NoRedirect; real transport controls reject both off-origin HTTPS and HTTP downgrade redirects without contacting their destinations.
  - `[false]` `[reject]` Blind hunter: a competing publish can overwrite the tag between check and copy — the retained executable caller at 515aaa3b0c5b668d86bdfed7065286a378052d62 serializes all spike runs with concurrency group isolated-publish-spike-3-1 and cancel-in-progress false. This spike has no concurrent publisher path; production release orchestration is not implemented here.
  - `[low]` `[reject]` Blind hunter: inventory files can omit the consumed archive — the helper accepts an incomplete inventory, but this run requires the fixed authenticated ZIP digest and independently revalidated its complete inventory before restoration. Graph/labels are independently checked before writes. Extra reconciliation guards for a different malformed producer are unlikely in everyday use of this retained spike and add branching.
  - `[low]` `[reject]` Blind hunter: inspection does not reject unsupported OCI schema/media metadata — this is additional malformed-input hardening; the fixed original SDK archive contains supported OCI metadata and its full graph was exercised by Skopeo and registry reads. New protocol-validation branches for alternate producer bytes are not warranted for this fixed-artifact experiment.
  - `[low]` `[reject]` Blind hunter: aggregate artifact expansion is unbounded — the required authenticated original ZIP is 82546086 bytes and was independently inspected before the re-drive; its known graph fits the runner. General streaming and aggregate-budget policies add substantial complexity for states this experiment does not encounter.
  - `[false]` `[reject]` Blind hunter: a later ZIP CRC error leaves extracted output exposed — direct unpack_artifact can leave partial files in its caller's directory, but its sole publishing caller uses TemporaryDirectory around download/inspection/copy. An error exits that context, removes the partial directory and prevents every registry operation. The publishing command cannot expose the reported leftover files.
  - `[medium]` `[patch]` Blind hunter: download_artifact has no transport/identity regression coverage — grouped with the verification gap; the new real transport test checks token separation, wrong metadata, corrupt download and an HTTP storage redirect, including exact request counts and an empty extraction directory on failure.
  - `[low]` `[reject]` Blind hunter: combine_archives lacks a focused transformation suite — the original hosted SDK build executed this exact transform, and independent original-artifact inspection plus hosted copy/replay verified unchanged child/config/layer digests and platforms. No incorrect transformation was demonstrated; adding a new matrix for alternate SDK inputs is more than a direct correction and unlikely to help this fixed-artifact re-drive.
  - `[false]` `[reject]` Blind hunter: the mutable base reference can silently change retry bytes — retries are required to use artifact 13749161812 and its recorded digest; no build executes on either resumed run. A new build is explicitly forbidden as a substitute, and conflicting destination content fails before copy. Base-tag movement cannot change the preserved retry artifact.
  - `[low]` `[reject]` Blind hunter: the checked final task retains planning-only wording — these are historical clauses alongside explicit renewed implementation/resume instructions. The proposed fix edits this build's spec, which step-04 explicitly rejects; the read-only intent contract is preserved.
  - `[medium]` `[patch]` Edge hunter: a registry off-origin/downgrade redirect forwards credentials — same demonstrated root cause as the blind-hunter registry finding; NoRedirect and both real transport controls applied.
  - `[low]` `[reject]` Edge hunter: an authenticated ZIP with enormous expanded members can exhaust resources — same aggregate-limit concern above. The fixed digest binds the known original bytes and graph; adding general resource-budget guards for another producer is complex and unlikely to be encountered in this spike.
  - `[low]` `[reject]` Edge hunter: stalled Docker operations delay cleanup until runner cancellation — the observed pinned version check and copy complete normally, and Actions already bounds the job. A new subprocess deadline policy adds branches and timing semantics for a rare failure; it is not a direct correction of an observed stall.
  - `[low]` `[reject]` Intent alignment: a literal historical planning-only reading differs from resumed execution — explicit repaired-prerequisite/original-artifact resume directions identify the active delivery. Resolving the retained historical wording would edit this build's spec; step-04 rejects that fix and the intent contract remains unchanged.
  - `[false]` `[reject]` Intent alignment: provenance may require a hosted signing experiment — the matrix explicitly permits a reasoned exclusion and permits adoption only after both subject classes verify. Immutable upstream identity inspection establishes why current-publisher claims cannot prove the original build; no signature or successful attestation is claimed.
  - `[false]` `[reject]` Intent alignment: Builds-only scope/remote delivery may diverge — the story explicitly requires CiCd spine/spec write-back. Implementation commits are in Builds; parent fetch/readback independently confirmed a58150c486251562b3f765e6c043105100e5ae74 on origin/main with zero divergence. The review patch and its verification evidence subsequently passed both full suites and were pushed at 66a617fec147bcba633e65b79ab7a0d46f15c907.
- Grouped patch entries: 2 medium, 0 high, 0 low. No deferred entries. Two duplicate reports in each patch group retain their own verdict rows.

### 2026-11-10 — Review pass
- verdicts: 43 findings — high 0, medium 4, low 18, false 17, maybe-false 4
- findings (follow-up pass; layer report order: blind hunter 20, edge hunter 12, verification gap 2, intent alignment 9):
  - `[medium]` `[defer]` Blind hunter: the spike nuget.org policy (glob `*`, `publish-spike.yml` / `hexalith-release`) and the spike Zot principal stay live with no retirement step — verified. Any `publish-spike.yml` that lands on Builds `main` can push any `Hexalith`-owned package, contrary to spine line 220's single prefix-scoped `release.yml` policy. The intent requires preserving these configured inputs, and retirement is a maintainer nuget.org/Zot action. Deferred, grouped with the next row.
  - `[low]` `[defer]` Blind hunter: the spike push pair occupies the production `HEXALITH_REGISTRY_PUSH_*` names in Builds `hexalith-release` — real: enforcement.md expects the module's own push identity there. Same unretired-provisioning root cause; deferred with the row above.
  - `[medium]` `[patch]` Blind hunter: AD-17 checks a conflicting image root only in step 4, after the irreversible step-3 NuGet push, while enforcement.md says conflicts fail before writes — spine step 1 now requires each container version tag to be absent or to already resolve to its archive root, failing before any NuGet or registry write. Step 4 rechecks immediately before copy. pipeline-stages step 8 and SPEC.md are aligned.
  - `[maybe-false]` `[reject]` Blind hunter: no-redirect registry reads may break blob-storage redirects, and the hardened helper never ran hosted — it is unverified whether registry.hexalith.com (Zot v2.1.20) redirects blob GETs. One authenticated blob GET with redirects disabled would settle it. If true, it is low: no workflow executes the retained helper, it fails loudly, and the hosted-proof gap is already disclosed in the results doc and review-verification.json.
  - `[low]` `[patch]` Blind hunter: the artifact metadata request still followed redirects with the GitHub bearer token — CPython 3.14.4's `redirect_request` copies request headers (checked in the stdlib source). `download_artifact` now uses the NoRedirect opener and raises a controlled `SpikeError`. A new `metadata-redirect` scenario shows that no destination request occurs, and reverting the fix fails the test.
  - `[false]` `[reject]` Blind hunter: the authfile is briefly readable by others before chmod — its only caller passes a `TemporaryDirectory` work directory (mkdtemp mode 0700), so other local users cannot open the file during the window.
  - `[low]` `[reject]` Blind hunter: archive naming/repository mapping is unsettled; combine_archives assigns platforms by position and omits the arm64 variant — positional assignment is verified by inspect_archive's config os/architecture check, and the variant is optional for linux/arm64. The fixture's names are spike-only, and the per-project archive-to-repository mapping is a 3-2 design addition, not a direct correction.
  - `[low]` `[reject]` Blind hunter: the production Skopeo pin is named at a spike path and duplicated in the Stack table — it is an integrity-pinned Builds file the composite can resolve from its action path, and the Stack table lists every pinned tool by convention. Relocating it is a 3-2 choice that needs a spine edit, not a direct correction.
  - `[low]` `[reject]` Blind hunter: the SDK workaround has no exit condition and combine_archives has no tests — the spine clause is scoped "With SDK 10.0.403", which is its re-check trigger. The combine_archives coverage part matches the first pass's rejected row (fixed artifact; transform verified by the hosted build).
  - `[low]` `[reject]` Blind hunter: the provenance exclusion goes further than its reasoning, since create-mode claims would match — same-run create-mode claims would indeed match. But the matrix permits a reasoned exclusion, and the same publisher must also serve complete/replay mode, where the mismatch holds. Evaluating create-mode-only or build-job attestation is new design analysis, not a direct correction; recorded as a residual risk.
  - `[false]` `[reject]` Blind hunter: rejected hardening is not carried forward, and validate_identity skips the artifact-name and repository-ID checks — the metadata API path is repository-scoped, and identity is bound by ID, producing run, head SHA and digest. The spine adopts no helper implementation, so the first pass's rejected low items do not transfer to production.
  - `[false]` `[reject]` Blind hunter: step conclusions in the evidence do not prove login — the results doc cites the run JSON only for job/step outcomes. The login proof is the retained log lines in successful-hosted-effects.txt (`Successfully exchanged OIDC token`, `Nested outcome: success`).
  - `[low]` `[patch]` Blind hunter: the results doc says the spike needed only `contents: read` — the removed workflow at 515aaa3b0c5b668d86bdfed7065286a378052d62 granted `contents: read`, `actions: read` and `id-token: write`. The parenthetical is corrected.
  - `[false]` `[reject]` Blind hunter: pushing with the login key was never proven — the intent's Nested-login row states that no NuGet package publication is needed, and the spine claims only login-placement proof.
  - `[medium]` `[patch]` Blind hunter: test gaps (MemoryRegistry ignores kind/missing_ok; tautological replay comparison; no tar/graph negative cases; main untested) — grouped with the verification-gap registry finding. The new real-Registry socket test covers the absent-tag 404, routing and a missing digest. The replay tautology is patched with the edge-hunter row. The tar/graph-negative and main() sub-claims are rejected as low (a spike-only helper; an additional test matrix).
  - `[low]` `[reject]` Blind hunter: status and evidence records disagree — review_loop_iteration counts only bad_spec loopbacks, and none occurred. resumed-verification.json's 9 tests predate the two review tests recorded in review-verification.json. The unreferenced blocked-attempt verification.json and the hosted-run.json name are cosmetic, and renaming hashed or linked evidence is more than a direct correction.
  - `[false]` `[reject]` Blind hunter: local paths are committed and "No maintainer profile was used" contradicts other entries — the profile path is deliberate, non-secret evidence of the restricted profile. The statement covers the resumed implementation session; maintainer-profile readbacks are recorded under the resolution session.
  - `[false]` `[reject]` Blind hunter: two modules share the `publish_spike` name, and the f-strings need Python 3.12 — the driver inserts Github/lib first, and the hosted build ran it successfully. Python >=3.12 is an intent constraint.
  - `[low]` `[reject]` Blind hunter: the results doc dropped the environment-absent gate evidence and the story link — the canonical story retains that outcome (task 1, Spec Change Log), and Git history retains the old document. The results doc keeps the policy-blocked attempt and links the plan, which carries the story path. Restoring a historical section adds content nobody needs in everyday use.
  - `[low]` `[patch]` Blind hunter: decision text is repeated, and an imperative SDK sentence sits in the descriptive pipeline-stages list — the repetition is the companion structure the task required and names no harm. The sentence is now descriptive ("it publishes ... and assembles").
  - `[low]` `[patch]` Edge hunter: a metadata API redirect resends the bearer token — same root cause as the blind-hunter metadata row; fixed there.
  - `[false]` `[reject]` Edge hunter: a /zip 302 without Location raises AttributeError — that is a loud nonzero failure before any registry write, on a response the GitHub artifact API has not been shown to produce.
  - `[false]` `[reject]` Edge hunter: a null workflow_run raises AttributeError — a loud failure before writes, and the helper is bound to an Actions-produced artifact whose metadata carries workflow_run.
  - `[false]` `[reject]` Edge hunter: null Labels escape inspect_archive — a loud failure before writes; the SDK archive carries the generated labels, as the fixed original artifact shows.
  - `[maybe-false]` `[reject]` Edge hunter: registry blob redirects make verification fail — same open question as the blind-hunter redirect row; if true, low.
  - `[maybe-false]` `[reject]` Edge hunter: a non-OCI manifest at the tag may return 404 under the OCI-only Accept header and be overwritten — this depends on Zot's Accept handling; reading a Docker-media manifest with an OCI-only Accept would settle it. If true, low: the isolated repository's only writer is the spike principal, and its tag holds the OCI index.
  - `[false]` `[reject]` Edge hunter: the PEP 701 f-string breaks Python <3.12 — the intent mandates Python >=3.12, and both suites run 3.12+.
  - `[false]` `[reject]` Edge hunter: missing environment variables after publish lose the evidence — runners always set GITHUB_SHA, GITHUB_RUN_ID and GITHUB_RUN_ATTEMPT, and the removed action always supplied SPIKE_EVIDENCE. A KeyError is caught and reported, and replay is idempotent.
  - `[false]` `[reject]` Edge hunter: the authfile umask window — same refutation as the blind-hunter authfile row (mkdtemp 0700 parent).
  - `[false]` `[reject]` Edge hunter: a /zip 200 leaks a socket — the run fails at once with SpikeError, no GitHub response has been shown to do this, and no harm results.
  - `[low]` `[patch]` Edge hunter: the replay test compares the unchanged archive with itself and fills the double from fixture bytes — the copy effect now installs blobs read from the consumed archive, and an archive-hash check replaces the tautological comparison.
  - `[low]` `[reject]` Edge hunter: the prerequisite-gate history was removed from the results doc — same as the blind-hunter results-doc row.
  - `[medium]` `[patch]` Verification gap: the real Registry's absent-tag 404 and manifest/blob routing never run (pre-verified) — added `test_publish_archive_reads_real_registry_routes_and_absent_tag` over real sockets. Dropping missing_ok, disabling the 404 branch or swapping the routing each now fails.
  - `[low]` `[patch]` Verification gap: the inventory producer and file-digest checks have no failing-path test (pre-verified) — added `inventory-producer` and `inventory-digest` download scenarios; removing either check now fails.
  - `[false]` `[reject]` Intent alignment: the hosted harness is absent from the net delta and untested locally — the task requires removing it after exact-source retention (blob hashes in exact-source.json) and forbids workflow-text assertions. The hosted runs are its specified coverage.
  - `[maybe-false]` `[reject]` Intent alignment: the hosted runs used a different helper revision than the one retained — grouped with the blind-hunter redirect row. The divergence is disclosed (results doc; review-verification.json `review_patch_exercised_hosted: false`); if true, low.
  - `[false]` `[reject]` Intent alignment: the unit tests skip NuGet/login, real Skopeo, combine_archives and the driver's main — hosted runs 42785806980 and 42791957667 exercise these, and the intent makes local controls supplementary.
  - `[false]` `[reject]` Intent alignment: the conflict and invalid-artifact rows are exercised only locally — the task specifies them through real helper effects. A hosted conflict would require mutating the isolated tag, which the principal, lacking delete permission, cannot undo.
  - `[low]` `[reject]` Intent alignment: the helper writes no failure-evidence file — sanitized stderr diagnostics land in the hosted logs, the mechanism used for both real failures (login-failures.txt, resumed-login-and-version-guard.txt). No hosted path remains after the harness removal, and writing failure evidence would add branches.
  - `[low]` `[reject]` Intent alignment: provenance has no hosted attestation and no separate create-mode analysis — the hosted-attestation part matches the first pass's false row. The create-mode part is grouped with the blind-hunter provenance row (reasoned exclusion permitted; recorded as a residual risk).
  - `[low]` `[patch]` Intent alignment: the SDK label-truncation claim has no retained evidence — confirmed in SDK 10.0.403 `Containers/build/Microsoft.NET.Build.Containers.targets` (`_ContainerLabel` forwarding at line 336, `Split(':')[1]` parsing at lines 383-384). The citation is added to the results doc.
  - `[false]` `[reject]` Intent alignment: the proof topology differs from production — a composite step uses the caller job's OIDC token whichever repository hosts the action, so the Builds-to-Builds proof transfers. The auditor itself notes that the intent placed the caller in Builds.
  - `[low]` `[reject]` Intent alignment: the checked final task still reads planning-only/ready-for-dev — carried: historical wording; the fix would edit this build's spec, which step-04 rejects (first-pass rows for the blind-hunter and intent-alignment reports).
- Grouped entries: patch — 2 medium (AD-17 conflict ordering; real-Registry coverage), 6 low (metadata redirect, permission statement, pipeline-stages wording, replay tautology, inventory scenarios, SDK citation). Defer — 1 medium (spike credential retirement). Patches applied directly; no step-03 implementation subagent existed in this follow-up run.

## Design Notes

The Builds plan is the repository-local execution companion; this id-keyed file remains the canonical workflow status and intent contract. Experimental outcomes are work to perform, not intent gaps. Prerequisite unavailability has an explicit blocked outcome; planning readiness does not attest that publish credentials or a new NuGet policy already exist. SDK archive support and Skopeo options are documentary feasibility evidence only. A successful login exchange proves authentication without publishing a package. Signed provenance from a publishing job must accurately describe its relation to the original build.

## Verification

Planning: parse frontmatter, inspect dependency order and Given/When/Then criteria, check local document links, git diff --check, verify a documentation-only Builds delta, and validate the exact commit message with installed pinned commitlint before commit/push.

Implementation, when resumed: run `python3 -m unittest discover -s Github/lib/tests -p test_publish_spike.py` on Python 3.12 and runner Python; run locked `Tools/ci/run_python_tests.py` on both, `python3 Tools/ci/lint_workflows.py`, and locked `Tools/ci/check_public_api.py` after commit. Require exact-SHA hosted experimental runs and original-artifact replay for the external proofs; local mocks and existing release successes are insufficient. Compare frozen blobs against the implementation baseline and leave existing Builds CI green.

## Resumed implementation evidence — 2026-11-10

The original artifact was revalidated before restoring executable files: ID `13749161812`, producing run `42785806980`, source `5780b026ebfb194392c93b2546126a960aa0b30a`, ZIP digest `sha256:a49aa577b8807fbdb1e42bf6bcbf12e071c6f66c9054e0aed793fd8ddc2083d1`, expiry `2027-02-08T08:50:41Z`. The renewed policy/account/scope confirmation and a fresh read-only environment check satisfied preflight; protected metadata still returned HTTP 403 without invalidating dated provisioning. No maintainer profile was used.

Run [42791562146](https://github.com/Hexalith/Hexalith.Builds/actions/runs/42791562146) at `a35cb83be57cff4e26fe593910a1f16ef6a6a873` skipped build and proved both NuGet login placements. It stopped before registry copy because official Skopeo reports `skopeo version 1.22.3 commit: 92397d5ba399784c6e2f9f229a4244b724743dba`, rather than only the semantic version. The exact upstream source commit is now pinned alongside the immutable image digest; the guard rejects changed versions, changed source and unexpected output before copying and removes its authfile.

Run [42791957667](https://github.com/Hexalith/Hexalith.Builds/actions/runs/42791957667), attempt 1, at caller `515aaa3b0c5b668d86bdfed7065286a378052d62` resolved the remote action/helper at `0705088e92d6703232e62dcbe44b3bf0a0980ee3`. Build was skipped; publish and a fresh replay job passed with no checkout, build or pack. The original archive, root, two children and all 17 manifest/config/layer digest-size pairs equal both registry observations. Publication recorded absent destination; replay recorded the same version present. Only `registry.hexalith.com/cicd-publish-spike-3-1:0.0.0-spike.20261110` was published; no NuGet package or Git tag was created or changed.

Final decisions written consistently to AD-11/17, the Stack and spec companions: uncompressed OCI `containers/*.tar`; official Skopeo 1.22.3 `copy --all --preserve-digests` at image digest `sha256:2681eccb8b02c495b013c2669cbf7f41d5c0b0b0e644e7c69bd3ea9bcb20641f` and the source commit above; nested NuGet/login v1.2.0, without a public caller-key fallback input. Signed build provenance is excluded: exact upstream source shows its default SLSA source/builder/invocation use the current publisher OIDC identity, which cannot establish the earlier build of either package bytes or image digests on completion/replay. The original read-only build has no producer-signed statement. No attestation was created or `attestations: write` granted. Both Story 3 Deferred entries are resolved.

Builds `docs/cicd-3-1-publish-composite-spike-results.md` and `evidence/cicd-3-1/` retain exact full source/blob hashes, authenticated artifact identities, original inventory, sanitized hosted effects, publish/replay graph evidence and immutable upstream provenance-source hashes. The temporary action/workflow are removed; fixture/helpers/pins/tests remain. Existing release policies, username variable, production workflows and frozen runtime stay preserved.

| Matrix row | Verification |
| --- | --- |
| OCI handoff | Original hosted build `42785806980`; hosted publish `42791957667`; archive inspection and all 17 remote graph digest-size checks; `test_remote_graph_loss_fails_verification` |
| Retry | Fresh hosted replay in `42791957667`, original artifact identity and identical full graphs; `test_archive_and_replay_preserve_all_original_bytes`; `test_conflicting_destination_stops_before_command` |
| Invalid artifact | `test_wrong_artifact_id_run_digest_source_and_expiration`; `test_artifact_hash_corruption_and_traversal_write_nothing`; `test_corrupt_archive_missing_platform_blob_and_labels` |
| Nested login | Successful masked/nonempty nested exchanges in both resumed runs and fresh replay; `test_login_failure_has_nonzero_exit_and_never_echoes_key` |
| Fallback | Not triggered: both placements succeeded. No fallback proof or production key input claimed. |
| Policy repair after shared HTTP 401 | Renewed canonical protected confirmation plus fresh external preflight, original-byte validation, two successful login placements with build skipped; release policies/shared username untouched |
| Missing/unverified prerequisite | Earlier blocked outcome preserved; renewed main-only/no-reviewer/no-timer readback and configured references checked before executable restoration; HTTP 403 treated as limited access |
| Provenance | Exact upstream default generator inspection for both inventoried subject classes; reasoned exclusion and permission delta `[]` in `provenance-evaluation.json`; no signed-build claim |

Additional tool controls: `test_skopeo_command_executes_pinned_distribution_and_removes_authfile` and `test_wrong_skopeo_version_prevents_copy_and_removes_authfile`. Focused tests pass on Python 3.12 and runner Python 3.14.4; both locked complete suites passed 20/20 groups (3.12.13 and 3.14.4). Final cleanup lint passed with 12 exact frozen findings and zero new findings; all 104 baseline runtime Git blobs match. JSON and local Builds plan/result links validate, and `git diff --check` passes. Builds cleanup revision `82eebdbff0074f62abe5a6b9a14a6ae9bd62b469` and final evidence revision `a58150c486251562b3f765e6c043105100e5ae74` both passed the committed-source API check (2494 entries, no removals versus `v4.47.0`). Builds main is clean and all implementation commits are pushed. Hosted Builds CI at evidence revision a58150c486251562b3f765e6c043105100e5ae74 passed in run `42793207062`. The reviewed HTTP-boundary patch and evidence are pushed at `66a617fec147bcba633e65b79ab7a0d46f15c907`; that committed source passed the same 2494-entry API check. Its final CI passed in `42796456241`. The updated gitlink is staged with this story; stories.yaml is unchanged.

## Auto Run Result

Status: **done**. A follow-up review pass ran on the completed spike. Its patches are verified, pushed in Builds, and passed hosted CI.

- **Summary:** four independent layers reviewed the full Builds delta since `f81486cb532e2e166f5c363fa8e9f75c1313c2a1` and the CiCd delta since `ea119a17931d42c34dcfc0ce2957f523a78c9d7a`. They reported 43 findings: high 0, medium 4, low 18, false 17, maybe-false 4. Eight grouped patch entries were applied directly and one medium entry was deferred. No intent_gap or bad_spec entry arose, so `review_loop_iteration` stays 0. The spike's hosted OCI/login proof, the provenance decision and the frozen-runtime preservation are unchanged.
- **Files changed (Builds `ec97b6be56b46795ffd454067b72dc0ff4b14b3a`):**
  - `Github/lib/publish_spike.py` — the artifact metadata request now uses the no-redirect opener, so the GitHub token never follows a redirect; it fails with a controlled diagnostic.
  - `Github/lib/tests/test_publish_spike.py` — 12 tests:
    - a new real-socket Registry test covers the absent-tag 404, manifest/blob routing and a missing digest;
    - new `metadata-redirect`, `inventory-producer` and `inventory-digest` download scenarios;
    - replay installs bytes read from the consumed archive.
  - `docs/cicd-3-1-publish-composite-spike-results.md` — cites the SDK 10.0.403 label-forwarding source (`Containers/build/Microsoft.NET.Build.Containers.targets` lines 336 and 383-384), corrects the spike job permissions, and updates the test description and count.
  - `evidence/cicd-3-1/followup-review-verification.json` — commands, log/source hashes, mutation controls and review counts.
- **Files changed (CiCd):**
  - The architecture spine, AD-17 publish step 1: each container version tag must be absent or already resolve to its archive root before any NuGet or registry write. Step 4 rechecks immediately before copy.
  - `pipeline-stages.md` and `SPEC.md` match that ordering, and the SDK sentence is descriptive.
  - This story records the triage log, the deferred entry and this result.
  - The `references/Hexalith.Builds` gitlink moves to `ec97b6be56b46795ffd454067b72dc0ff4b14b3a`. Because the patch was rebased linearly onto `origin/main`, that revision also contains the unrelated Builds story 2-11 commits `08db49e8`, `ca842264` and `52ea174c`.
- **Patches applied (entry verdicts):**
  - medium: AD-17 conflict-check ordering; real-Registry 404/routing coverage.
  - low: metadata redirect token forwarding; spike permission statement; pipeline-stages wording; tautological replay comparison; inventory mismatch scenarios; SDK truncation citation.
  - Patched counts: high 0, medium 2, low 6.
- **Deferred:** retiring or narrowing the live spike credentials (medium). This covers the `Hexalith.Builds CiCd` nuget.org policy (glob `*`, `publish-spike.yml`), the `cicd-publish-spike-3-1` Zot principal and the spike pair stored under Builds `hexalith-release` `HEXALITH_REGISTRY_PUSH_*`. This needs maintainer administration, and the intent required preserving these inputs.
- **Rejected findings (reasons recorded per row in the 2026-11-10 follow-up triage entry):**
  - **maybe-false, if true only low:**
    - no-redirect registry reads vs a registry that redirects blobs, reported by the blind hunter, edge hunter and intent alignment;
    - a non-OCI tag manifest under an OCI-only Accept header.
  - **low:**
    - archive naming, platform position and arm64 variant;
    - the Skopeo pin path and Stack duplication;
    - the SDK workaround exit condition (version-scoped);
    - create-mode provenance analysis (reported twice);
    - cosmetic evidence-record mismatches;
    - the removed environment-absent history (reported twice);
    - no failure-evidence file;
    - planning-only task wording (carried).
  - **false:**
    - the authfile window (reported twice; mkdtemp 0700 parent);
    - carry-forward of rejected hardening and the identity name/repository-ID checks;
    - step conclusions as login proof;
    - push-with-key proof (excluded by intent);
    - local paths and profile wording;
    - module-name and Python 3.12 syntax;
    - missing-Location, null workflow_run and null Labels tracebacks (loud failures on unshown inputs);
    - Python <3.12;
    - missing environment after publish;
    - a /zip 200 socket;
    - harness absence;
    - unit coverage of hosted integrations;
    - local-only error rows;
    - the cross-repository topology (the composite uses the caller job's OIDC token).
- **Follow-up review recommended: false.** This is a follow-up pass and it patched no high entry, so the work has converged.
- **Verification:**
  - Focused `test_publish_spike.py`: 12/12 on Python 3.12.13 and 3.14.4, with `-X dev -W error::ResourceWarning`.
  - Six mutations in scratch copies all fail the new tests: metadata request follows redirects, `missing_ok` dropped, 404 never treated as absent, routing swapped, each inventory check removed.
  - Locked `Tools/ci/run_python_tests.py`: 20/20 groups on both interpreters. The online zizmor group needs a read-only token; it was supplied command-locally from the default restricted CiCd-agent profile.
  - `python3 Tools/ci/lint_workflows.py`: 12 exact frozen findings, 0 new.
  - `git diff --check` passes, and no path outside the spike helper, tests, results doc or evidence changed.
  - Locked committed-source `Tools/ci/check_public_api.py` at `ec97b6be56b46795ffd454067b72dc0ff4b14b3a`: 2494 entries, no removals versus `v4.47.0`.
  - Pinned commitlint 21.2.4: passed the Builds message locally and in hosted Commitlint run `42807013478`.
  - Pushed to Builds `origin/main` and read back.
  - Hosted [CI 42807013579](https://github.com/Hexalith/Hexalith.Builds/actions/runs/42807013579): all ten jobs succeeded.
  - The CiCd message was validated with the same pinned Builds commitlint, because CiCd has no commitlint configuration of its own. The superproject commit is local only, per the workflow.
- **Residual risks:**
  - The two credential-boundary hardenings (the first pass's registry redirects and this pass's metadata redirects) are proven only through local real-socket transport. No hosted remote composite has run the retained helper revision.
  - Whether Zot redirects blob reads remains unverified (maybe-false, low).
  - The provenance exclusion rests on complete/replay identity mismatch. Create-mode-only or build-job attestation was not evaluated separately, which 3-2 or the maintainer may revisit.
  - The live `*`-glob spike policy is deferred to maintainer retirement.
