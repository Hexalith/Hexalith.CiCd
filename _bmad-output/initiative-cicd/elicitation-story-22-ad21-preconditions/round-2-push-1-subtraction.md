### What to remove

- **Option 3 (`### 3. Zero-agent-GH_CONFIG_DIR...`, lines 51–59):** Loses a dedicated card for the readback-method sub-choice; gains a clean two-way timing comparison instead of duplicating Option 1's self-verifying snippet and Option 2's flexible timing.
- **Repeated AD-21 and 403-gated checklists in Options 1–2 and Recommendation (lines 38, 42, 65, 68, 70):** Loses standalone repetition inside later bullets; gains one canonical checklist in Section 1 and fixes Pass 1 silently dropping 90-day retention and CodeQL/Dependabot OFF.
- **Settled A1 task recaps and undefined `CAP-13/CAP-16` label (lines 32, 34, 64, 70):** Loses inline reminders of already-settled A1 work (`playwright.config.ts`, `after-unit-tests`, `kind/Dapr/SQL`, `scan_gap_candidates.py`) and post-story nightly IDs; gains focus strictly on the AD-21 precondition decision.
- **"Two execution surfaces" count and separate `Git` surface sub-bullet (lines 7, 17):** Loses the surface-count label; gains factual accuracy (the draft claimed two surfaces but listed three) by folding repo-tracked CodeQL config removal into the CodeQL bullet as an A1 commit.
- **Four-bullet verification taxonomy and repeated AD-7 restatements (lines 21–25, 29, 44, 54):** Loses a separate bullet for `gh-cicd-agent` re-reading `v*` ruleset and `hexalith-release`; gains a concise gap statement centered on the items automated checks cannot audit (403-gated GitHub settings + external Zot/nuget.org).
- **"Either now or right as A1 finishes" hedge and contradictory `hexalith-release` pre-staging (lines 42, 65, 68):** Loses non-committal fallback phrasing; gains a clear default (recon now, keep GitHub writes in two passes unless Zot credentials are minted early and need immediate secret storage).

---

### Leaner draft

# Story 1.22 (Migrate Memories) — AD-21 Preconditions Comparison & Recommendation

## What AD-21 Actually Needs on `Hexalith/Hexalith.Memories`

**AD-7 boundary:** All GitHub administrative **writes** run in the maintainer's own terminal. Agent sessions stay on `gh-cicd-agent` unless explicitly authorized for a command-local `GH_CONFIG_DIR` **read-only GET**.

Preconditions split into **two timing tiers** before adoption, plus **post-adoption cleanup**:

- **Safe to pre-stage early (isolated from legacy workflows):**
  - *External:* Mint Memories' Zot push credentials and add the additive `Hexalith.Memories*` Trusted Publishing policy on **nuget.org** (`release.yml` + `hexalith-release`, kept alongside existing policies until cleanup).
  - *GitHub API (maintainer terminal):* Create the main-only `hexalith-release` environment, then store the minted Zot credentials (`gh secret set --env hexalith-release`, strictly after environment creation).
- **Cutover-only (right before registration so legacy workflows stay intact during A1):**
  - Create the missing `v*` tag ruleset (block update/deletion) and confirm `main` ruleset bypass actors.
  - Confirm/set `HEXALITH_RELEASE_PUBLISH_ENABLED` (`false` or `true`), confirm 90-day retention, confirm CodeQL default setup OFF (removing any stale repo-tracked CodeQL config files via A1's Git commit) and Dependabot security updates OFF, and remove stale unmarked drafts / orphan legacy release tags.
  - Grant `Hexalith.Memories` access to org `HEXALITH_*` secrets/variables via **additive per-repository** endpoints (never list-replacing updates).
- **Post-adoption cleanup (only after App delivery succeeds):** Turn immutable releases ON, delete legacy nuget.org policies / `NUGET_API_KEY` scope, and revoke legacy org secrets and legacy Zot push. This makes **two maintainer write passes** mandatory (pre-adoption cutover + post-adoption cleanup).

**Verification gap:** `tools/validate.py` (global checks + anonymous live-`main` reads), `deliver.yml` (App-token checks on `main`), and `gh-cicd-agent` (readable repo metadata only) do **not** audit 403-gated settings (`actions/variables`, `main` bypass actors, org grants, `immutable-releases`, stale drafts/tags) or external Zot/nuget.org state. Verify 403-gated GitHub items with a sanitized read-only tail in the maintainer's `gh` snippet (or one explicitly authorized read-only `GH_CONFIG_DIR` GET), and confirm Zot secret storage and nuget.org manually.

## Option-by-Option Comparison

### 1. Defer all remote work until A1 lands, then run recon + cutover together
- **How it works:** Finish and qualify A1 locally (zero remote ops during Step 3), push A1 to `Hexalith.Memories` `main`, then run one read-only recon + self-verifying Pass 1 cutover snippet in your terminal alongside Zot/nuget.org setup, register `Hexalith.Memories` on `Hexalith.CiCd` `main`, and finish with Pass 2 cleanup.
- **Pros:**
  - Zero idle or half-provisioned remote state during A1.
  - Strictly two back-to-back maintainer terminal touchpoints around adoption, with zero `GH_CONFIG_DIR` use.
- **Cons:**
  - 403-gated surprises and any Zot credential minting lead time surface at handoff rather than upfront.
  - Drafting an exact Pass 1 snippet still requires a quick recon readback at handoff.

### 2. Read-only recon now (+ optional safe pre-staging), cutover writes after A1
- **How it works:** Run one read-only recon command now (in your terminal with zero `GH_CONFIG_DIR`, or via one authorized read-only `GH_CONFIG_DIR` GET) to inspect 403-gated state. Optionally complete external safe-tier prep (Zot minting, additive nuget.org policy) while A1 runs—and pre-stage `hexalith-release` + Zot secret early *only* if Zot credentials are already minted. Defer all cutover-only writes until A1 lands on `Hexalith.Memories` `main`.
- **Pros:**
  - Surfaces 403-gated state and Zot lead time upfront so the agent can generate an exact Pass 1 snippet without touching cutover-only settings.
  - Parallelizes slow external prep with A1 while respecting AD-7 and Step 3's no-writes boundary.
- **Cons:**
  - Adds one lightweight upfront recon touchpoint (and an extra GitHub touchpoint / idle `hexalith-release` environment if you pre-stage Zot credentials early).

## Final Pragmatic Recommendation

Choose **Option 2 with maintainer-terminal readbacks (zero `GH_CONFIG_DIR` in the agent session)**:
1. **Now (recon + optional external lead-time prep):** Run one read-only `gh` recon command in your terminal and decide your initial `HEXALITH_RELEASE_PUBLISH_ENABLED` value (`false` vs `true`) so the agent can draft an exact Pass 1 snippet. Start Zot credential minting and the additive `Hexalith.Memories*` nuget.org policy during A1 only if they carry lead time; skip pre-staging `hexalith-release` unless minted Zot credentials need immediate storage (avoids holding raw secrets or adding a third GitHub write pass).
2. **A1 handoff:** Once A1 passes local qualification and the approved pre-adoption verification substitute, push A1 to `Hexalith.Memories` `main`.
3. **Maintainer Pass 1 (pre-adoption cutover):** Run the exact, self-verifying `gh` snippet covering every remaining Safe + Cutover item listed in Section 1 (ending with a sanitized readback tail for 403-gated endpoints) and confirm Zot + nuget.org are ready.
4. **Registration & adoption:** Commit and push `setup/Hexalith.Memories.yml`, submodule update, and `rendered/` on `Hexalith.CiCd` `main` so App delivery adopts `Hexalith.Memories`.
5. **Maintainer Pass 2 (post-adoption cleanup):** Immediately after App delivery succeeds, execute the Section 1 post-adoption cleanup items and confirm hosted CI is green.

---

## Findings

1. **Location:** `## Option-by-Option Comparison` → `### 3. Zero-agent-GH_CONFIG_DIR, maintainer-paced self-verifying snippet` (lines 51–59)
   - **What is wrong or missing:** Option 3 is not a distinct option—Option 1 already uses zero `GH_CONFIG_DIR` with a maintainer self-verifying tail, and Option 2 already allows terminal recon. Its timing wording ("now or after A1") collapses Options 1 and 2, forcing an awkward "Combine Option 2 + Option 3" recommendation.
   - **Proposed change:** Remove Option 3; keep Options 1 and 2 as a two-way timing choice and note the `GH_CONFIG_DIR` read-only GET alternative in one clause under Option 2.

2. **Location:** `## Final Pragmatic Recommendation` → item 3, `Maintainer Pass 1` (line 68) vs. `## What AD-21 Actually Needs` (line 15)
   - **What is wrong or missing:** Re-enumerating Pass 1 inline accidentally drops two required cutover items from line 15: confirming 90-day retention and confirming CodeQL default setup OFF / Dependabot security updates OFF.
   - **Proposed change:** Replace the inline item list in Pass 1 (and Pass 2) with a direct reference to Section 1's Safe, Cutover, and Post-adoption checklists.

3. **Location:** `## Final Pragmatic Recommendation` → items 2 & 3 (lines 65, 68) vs. `## What AD-21 Actually Needs` (line 11)
   - **What is wrong or missing:** Line 65 hedges ("either now ... or right as A1 finishes") instead of picking a default, and suggests minting Zot credentials during A1 while silently deferring `hexalith-release` + `gh secret set` to Pass 1 (line 68)—leaving early-minted credentials unstored, whereas pre-staging `hexalith-release` adds a third GitHub write pass.
   - **Proposed change:** Recommend running the one-command recon now, and state that `hexalith-release` + `gh secret set` should be pre-staged early *only* if Zot credentials are minted early; otherwise keep all GitHub writes inside Pass 1 and Pass 2.

4. **Location:** `## What AD-21 Actually Needs on Hexalith/Hexalith.Memories` (lines 7–17)
   - **What is wrong or missing:** Line 7 claims "two execution surfaces," but the bullets beneath it list three (`External`, `GitHub API`, and `Git`).
   - **Proposed change:** Remove the "two execution surfaces" count from line 7 and fold repo-tracked CodeQL config removal into the CodeQL cutover bullet as part of A1's Git commit.

5. **Location:** `## Option-by-Option Comparison` → `### 1.` (lines 32, 34) and `## Final Pragmatic Recommendation` → items 1 & 3 (lines 64, 70)
   - **What is wrong or missing:** Recaps already-settled A1 implementation tasks (`playwright.config.ts`, `after-unit-tests` test boundaries, `kind/Dapr/SQL`, `scan_gap_candidates.py`) that do not inform the AD-21 timing choice, and appends an undefined `CAP-13/CAP-16 nightly outcome` reference.
   - **Proposed change:** Replace the A1 task recaps with the handoff gate ("A1 locally green + approved pre-adoption verification substitute pushed to `Hexalith.Memories` `main`") and remove the undefined `CAP-13/CAP-16` label.

6. **Location:** `## What AD-21 Actually Needs` → `Verification split` (lines 21–25)
   - **What is wrong or missing:** Treats `gh-cicd-agent` reading `v*` ruleset and `hexalith-release` as a separate verification channel even though the maintainer's self-verifying terminal tail already reads all GitHub endpoints in one run.
   - **Proposed change:** Collapse the 4-bullet split into a two-sentence verification gap note stating what `tools/validate.py`, `deliver.yml`, and `gh-cicd-agent` do *not* audit (403-gated admin settings + external Zot/nuget.org) and how the snippet readback tail plus manual confirmation close it.
