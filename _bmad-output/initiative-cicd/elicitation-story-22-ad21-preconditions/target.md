# Story 1.22 (Migrate Memories) — AD-21 Preconditions Comparison & Recommendation

## What AD-21 Actually Needs on `Hexalith/Hexalith.Memories`

**AD-7 & Step 3 boundary:** All GitHub administrative **writes** run in the maintainer's own terminal. Agent sessions stay on `gh-cicd-agent` unless explicitly authorized for a command-local `GH_CONFIG_DIR` **read-only GET**—and `bmad-build` Step 3 forbids **agent** remote ops (reads and writes) once local implementation is underway, so any readback during A1 runs in the maintainer's terminal (or before Step 3 starts).

Preconditions split into **two timing tiers** before adoption, plus **post-adoption cleanup**:

- **Safe to pre-stage early (isolated from legacy workflows):**
  - *External:* Mint Memories' Zot push credentials and add the additive `Hexalith.Memories*` Trusted Publishing policy on **nuget.org** (`release.yml` + `hexalith-release`, kept alongside existing policies until cleanup).
  - *GitHub API (maintainer terminal, optional early only if Zot creds are already minted):* Create the main-only `hexalith-release` environment, then store the minted Zot credentials (`gh secret set --env hexalith-release`, strictly after environment creation).
- **Cutover-only (right before registration so legacy workflows stay intact during A1):**
  - Create the missing `v*` tag ruleset (block update/deletion) and confirm/fix `main` ruleset bypass actors.
  - Set `HEXALITH_RELEASE_PUBLISH_ENABLED`: `false` verifies adoption with publishing disabled (deferring live Zot/nuget.org publish validation to a later flip), while `true` exercises live publishing end-to-end on the first qualifying nightly run.
  - Confirm 90-day retention, CodeQL default setup OFF (removing any stale repo-tracked CodeQL config files via A1's Git commit), Dependabot security updates OFF, current `immutable-releases` state, and remove stale unmarked drafts / orphan legacy release tags.
  - Grant `Hexalith.Memories` access to org `HEXALITH_*` secrets/variables via **additive per-repository** endpoints (never list-replacing updates).
- **Post-adoption cleanup (immediately after App delivery succeeds, before the qualifying nightly run):** Turn immutable releases ON (required so the nightly run does not fail red on disabled immutable releases), delete legacy nuget.org policies / `NUGET_API_KEY` scope, and revoke legacy org secrets and legacy Zot push. This makes **two maintainer write passes** mandatory (Pass 1 cutover + Pass 2 cleanup).

**Verification gap:** `tools/validate.py` (global checks + anonymous live-`main` reads), `deliver.yml` (App-token checks on `main`), and `gh-cicd-agent` (readable repo metadata only) do **not** audit 403-gated settings (`actions/variables`, `main` bypass actors, org secret/variable grants, 90-day retention, CodeQL/Dependabot toggles, `immutable-releases`, stale drafts/tags) or external Zot/nuget.org state. Close that gap with a sanitized read-only tail in the maintainer's `gh` snippet (pasted back for `evidence/22/`)—or one explicitly authorized read-only `GH_CONFIG_DIR` GET outside Step 3—plus manual confirmation of Zot secret storage and nuget.org.

## Option-by-Option Comparison

*(Because maintainer writes always run in your terminal, there are two independent choices: **timing** below, plus **403-gated readback method**—maintainer terminal snippet vs. one authorized read-only `GH_CONFIG_DIR` GET outside Step 3.)*

### 1. Defer all remote work until A1 lands, then run recon + cutover together
- **How it works:** Finish A1 locally (zero agent remote ops during Step 3), push A1 to `Hexalith.Memories` `main`, then run recon + idempotent Pass 1 cutover in your terminal alongside Zot/nuget.org setup, gate with `gh-cicd-agent` + `tools/validate.py`, register on `Hexalith.CiCd` `main`, and run Pass 2 cleanup.
- **Pros:**
  - Zero idle or half-provisioned remote state during A1.
  - Tightest adoption window: **2** back-to-back maintainer passes if running a self-checking cutover script (or **3** touchpoints if recon runs as a separate handoff step first).
- **Cons:**
  - 403-gated surprises and any Zot credential lead time surface at handoff rather than today.
  - Drafting an exact, minimal Pass 1 snippet still needs a handoff recon pass first.

### 2. Read-only recon now (+ optional safe pre-staging), cutover writes after A1
- **How it works:** Run one read-only recon command now (in your terminal, or via one authorized read-only `GH_CONFIG_DIR` GET *before* Step 3 starts) to capture all 403-gated Section 1 items. Optionally start external safe-tier prep (Zot minting, additive nuget.org policy) during A1—and pre-stage `hexalith-release` + Zot secret early *only* if minted Zot credentials need immediate storage. Defer all cutover-only writes until A1 lands on `Hexalith.Memories` `main`.
- **Pros:**
  - Surfaces 403-gated state and Zot lead time upfront so the agent drafts an exact, idempotent Pass 1 snippet without touching cutover-only settings.
  - Parallelizes slow external prep with A1 without violating Step 3's ban on agent remote ops.
- **Cons:**
  - **3** maintainer touchpoints total (upfront recon + Pass 1 + Pass 2), or **4** if early pre-staging runs separately from recon, plus an idle `hexalith-release` environment if pre-staged early.

## Final Pragmatic Recommendation

Choose **Option 2 with maintainer-terminal readbacks** (keeps all maintainer commands in one terminal, avoids Step 3 remote-ops friction, and needs zero `GH_CONFIG_DIR` in the agent session):

1. **Now (recon + optional external prep):** Run one read-only `gh` recon command in your terminal covering every 403-gated Section 1 item, paste the sanitized output for `evidence/22/`, and pick your initial `HEXALITH_RELEASE_PUBLISH_ENABLED` value (`false` vs `true`). Start Zot minting and the additive `Hexalith.Memories*` nuget.org policy during A1 *only* if they carry lead time; keep `hexalith-release` + `gh secret set` in Pass 1 unless early-minted Zot credentials need immediate storage (which avoids a third GitHub write pass).
2. **A1 handoff:** Complete A1 locally (including removing any stale repo-tracked CodeQL config files) with the approved Memories pre-adoption verification substitute, then push A1 to `Hexalith.Memories` `main`.
3. **Maintainer Pass 1 (pre-adoption cutover):** Run the exact, idempotent (check-before-create) `gh` snippet covering every remaining Section 1 Safe + Cutover item, paste its sanitized readback tail for `evidence/22/`, and confirm Zot + nuget.org are ready.
4. **Pre-registration gate & adoption:** Verify readable state via `gh-cicd-agent` and local `tools/validate.py`, then commit and push `setup/Hexalith.Memories.yml`, submodule update, and `rendered/` on `Hexalith.CiCd` `main` so App delivery adopts `Hexalith.Memories`.
5. **Maintainer Pass 2 (post-adoption cleanup & verification):** Immediately after App delivery succeeds, run the Section 1 post-adoption cleanup items (immutable releases ON, legacy NuGet/org/Zot revocation), then verify green hosted CI and a passing qualifying central nightly run (CodeQL + release, nothing-to-release, or publishing-disabled per your chosen flag).
