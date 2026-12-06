## Assumption Audit

| # | Assumption in `target.md` | Where | Confidence | Impact |
|---|---|---|---|---|
| A1 | Maintainer authorization via command-local `GH_CONFIG_DIR` lets the agent run GitHub **write** calls (rulesets, environment, org grants) in an interactive session. | Option 1 (L20), Option 2 (L30) | Very Low | High |
| A2 | Pre-A1 AD-21 provisioning is safe for legacy pipelines because `v*` only blocks tag update/delete and the nuget.org policy is additive. | Option 2 (L34), Option 3 (L41) | Low | High |
| A3 | `gh-cicd-agent` plus `tools/validate.py` ("which uses the App token on `main`") can verify maintainer-provisioned AD-21 state. | Option 3 (L41) | Low | High |
| A4 | Deferring AD-21 until after A1 reduces maintainer effort to "one context switch" / "one clean pass", whereas pre-A1 requires "two human checkpoints". | Option 1 (L23), Option 2 (L37), Rec (L54) | Low | Medium |
| A5 | Without prior readbacks of 403-gated endpoints, the agent can hand over a ready-to-run, copy-pasteable `gh` snippet in one pass right before push & adoption. | Rec (L54) | Low | Medium |
| A6 | Minting a module-scoped Zot push identity + nuget.org policy is a 5–10 min manual step with no infra lead time, and storing the Zot secret cannot use `gh`. | What AD-21 Needs (L12), Option 1 (L26), Option 2 (L33) | Medium-Low | Medium |
| A7 | "Push & adoption" is a single cutover point, and the intended value of `HEXALITH_RELEASE_PUBLISH_ENABLED` (`true` vs `false`) needs no explicit choice. | What AD-21 Needs (L9), Option 1 (L20), Rec (L54) | Medium | Medium |
| A8 | Every item under "GitHub API items" (including cleaning stale CodeQL configs) is a `gh` API call with repo-admin auth, rather than a Git edit or org-admin grant. | What AD-21 Needs (L6–10) | Medium | Low-Medium |
| A9 | Running remote provisioning before A1 violates `bmad-build` Step 3 in Option 2, yet Option 3's "in parallel with A1" does not. | Option 2 (L36) vs Option 3 (L41) | Medium | Low |

### Stress-Testing the Three Weakest Assumptions

1. **A1 — Agent-executed maintainer writes via `GH_CONFIG_DIR` (Very Low confidence, High impact)**
   - **Breakage:** Directly contradicts settled `epic-cicd.md` policy—which Option 3 itself cites at L43—restricting agent-session maintainer `gh` usage to explicitly authorized **read-only GETs**.
   - **Consequence:** If the maintainer picks Option 1's primary path or Option 2, the agent must refuse the write calls at execution time anyway. Options 1–3 currently conflate two orthogonal axes: **who writes** (already settled: maintainer terminal, never agent) and **when** readbacks vs. writes occur.

2. **A2 — Pre-A1 AD-21 changes are unconditionally safe for legacy pipelines (Low confidence, High impact)**
   - **Breakage:** L34 defends only two of the ~10 AD-21 items (`v*` ruleset and additive nuget.org policy) while ignoring the mutating items on L9–10.
   - **Consequence:** Running all AD-21 items before A1 finishes and App delivery lands (a) disables CodeQL default setup and Dependabot security updates while replacement workflows are not yet delivered, (b) exposes org `HEXALITH_*` secrets/variables to legacy workflows still on `main`, and (c) risks breaking legacy release retries if any script force-updates a `v*` tag or relies on existing drafts/tags. Only strictly isolated/additive items (`hexalith-release` env, Zot identity minting, additive nuget.org policy) are safe to pre-stage; org grants, security-scanner disablement, and cleanup are cutover-time actions.

3. **A3 — `gh-cicd-agent` + `tools/validate.py` verifies manual AD-21 provisioning (Low confidence, High impact)**
   - **Breakage:** Directly contradicted by the 2026-12-06 readbacks (`actions/variables` and `immutable-releases` return HTTP 403 under `gh-cicd-agent`), by Option 3's own Con at L48 (bypass actors and `actions/variables` are 403-gated), and by `tools/validate.py` itself (anonymous live-`main` reads of registered repos, not App-token admin inspection).
   - **Consequence:** Following L41 leaves org-secret grants, `HEXALITH_RELEASE_PUBLISH_ENABLED`, `main` bypass actors, Zot secret presence/validity, and the nuget.org policy unverified at adoption time unless maintainer terminal output or an authorized read-only `GH_CONFIG_DIR` GET is explicitly built into the handoff.

## Findings

1. **Location:** `## Option-by-Option Comparison` → `### 1.` (L20) and `### 2.` (L30)
   - **What is wrong or missing:** Both options propose agent-executed maintainer writes via command-local `GH_CONFIG_DIR`, violating settled `epic-cicd.md` policy (acknowledged in Option 3, L43) and conflating credential boundary with timing.
   - **Proposed change:** Remove agent-executed `GH_CONFIG_DIR` writes from Options 1 and 2; limit agent `GH_CONFIG_DIR` use to authorized read-only GETs only, with all GitHub mutations executed in the maintainer's own terminal. Contrast Options 1–3 cleanly on timing (post-A1 vs. pre-A1 readbacks/safe staging vs. maintainer-paced with zero agent `GH_CONFIG_DIR` use).

2. **Location:** `## Option-by-Option Comparison` → `### 2.` (Pros, L34; Cons, L36) and `### 3.` (How it works, L41)
   - **What is wrong or missing:** L34 claims pre-A1 provisioning is safe for legacy pipelines without accounting for early org `HEXALITH_*` secret exposure to legacy workflows, the CodeQL/Dependabot coverage gap before App delivery, or legacy tag/draft cleanup impact. Option 3 (L41) also permits running everything "in parallel with A1" without noting those cutover risks or the Step 3 local-only boundary cited against Option 2 (L36).
   - **Proposed change:** Distinguish **safe-to-pre-stage** items (read-only GETs, `hexalith-release` env, Zot identity + env secret, additive nuget.org policy) from **cutover-only** items (org secret/variable grants, turning CodeQL/Dependabot OFF, `v*` ruleset and tag/draft cleanup), and apply that boundary consistently to Option 2 and Option 3's parallel option.

3. **Location:** `## Option-by-Option Comparison` → `### 1.` (Pros, L23), `### 2.` (Cons, L37), and `## Final Pragmatic Recommendation` (item 2, L54)
   - **What is wrong or missing:** Option 1 claims "one context switch" and the recommendation promises "one clean pass", while penalizing Option 2 for "two human checkpoints anyway (one now..., one after adoption...)". Per L15, post-adoption cleanup always occurs after App delivery succeeds, so Option 1 still requires two maintainer passes unless the maintainer waits synchronously through merge and App delivery.
   - **Proposed change:** Fix the checkpoint comparison across L23, L37, and L54: Option 1 has **two** maintainer passes (pre-adoption cutover + post-adoption cleanup) vs. **three** in Option 2 (pre-A1 staging + adoption handoff + post-adoption cleanup).

4. **Location:** `## Option-by-Option Comparison` → `### 3.` (How it works, L41)
   - **What is wrong or missing:** Overstates what `gh-cicd-agent` and `tools/validate.py` can verify and misstates `tools/validate.py` as using the App token on `main` (it runs anonymous live-`main` reads of registered repos; `gh-cicd-agent` gets HTTP 403 on `actions/variables` and `immutable-releases` and cannot inspect org grants, env secret values, Zot, or nuget.org).
   - **Proposed change:** State accurately that `gh-cicd-agent` verifies only readable repo metadata (`v*` ruleset, `hexalith-release` env presence), `tools/validate.py` checks registered policy against anonymous live `main`, 403-gated items require maintainer output or an authorized read-only `GH_CONFIG_DIR` GET, and Zot/nuget.org require maintainer confirmation.

5. **Location:** `## What AD-21 Actually Needs on Hexalith/Hexalith.Memories` (L6–13) and `## Option-by-Option Comparison` → `### 1.` (Cons, L26)
   - **What is wrong or missing:** (a) L9 omits the target value (`true` vs. `false`) or decision rule for `HEXALITH_RELEASE_PUBLISH_ENABLED`; (b) L9 groups repo-file CodeQL config cleanup under `gh` API items (whereas stale `.github/codeql` files are Git changes) and omits org-admin scope for org grants; (c) L12 groups storing Zot secrets in `hexalith-release` under "cannot be done via `gh`", and L26 assumes Zot provisioning is a 5–10 min task with no infra/registry-admin lead time.
   - **Proposed change:** State the intended initial `HEXALITH_RELEASE_PUBLISH_ENABLED` value (`false` vs. `true`), separate API toggles from in-repo stale CodeQL file removal, separate Zot identity minting (external, with potential infra lead time noted in Option 1 Cons) from writing the secret to `hexalith-release` (local `gh secret set` or UI).

6. **Location:** `## Final Pragmatic Recommendation` (items 1–2, L52–54)
   - **What is wrong or missing:** Promising a "tight, copy-pasteable AD-21 snippet" after A1 without first running read-only discovery assumes the agent knows 403-gated state (`main` bypass actors, existing `actions/variables`, org-secret scopes, stale drafts/tags). It also collapses "push & adoption" into one boundary without specifying where AD-21 cutover sits relative to pushing the A1 branch, merging A1 to `main`, and registering `setup/Hexalith.Memories.yml`.
   - **Proposed change:** Specify a quick read-only discovery step (either upfront or immediately before generating the snippet, via maintainer terminal or one authorized read-only `GH_CONFIG_DIR` GET) and state the exact handoff sequence: local A1 green → A1 PR/merge to `main` → maintainer runs cutover AD-21 snippet + Zot/nuget.org setup → register `setup/Hexalith.Memories.yml` and adopt → post-adoption cleanup.
