# Advanced Elicitation Report — Story 1.22 AD-21 Preconditions

Target: [target.md](target.md)

## Round 1

### Push Files
- [round-1-push-1-pre-mortem-analysis.md](round-1-push-1-pre-mortem-analysis.md)
- [round-1-push-2-assumption-audit.md](round-1-push-2-assumption-audit.md)
- [round-1-push-3-morphological-analysis.md](round-1-push-3-morphological-analysis.md)

### Proposed Revision

```markdown
# Story 1.22 (Migrate Memories) — AD-21 Preconditions Comparison & Recommendation

## What AD-21 Actually Needs on `Hexalith/Hexalith.Memories`

**Settled AD-7 boundary:** Per `epic-cicd.md`, all GitHub administrative **writes** run in the maintainer's own terminal (never inside an agent session). Agent sessions may use a command-local `GH_CONFIG_DIR` override **only** for explicitly authorized **read-only GETs**.

The preconditions split into **two timing tiers** and **two execution surfaces**:

- **Safe to pre-stage early (additive / isolated from legacy workflows):**
  - *External (manual outside `gh`):* Mint Memories' own Zot push credentials (account for any registry/infra lead time) and add the additive `Hexalith.Memories*` Trusted Publishing policy on **nuget.org** naming `release.yml` + `hexalith-release` (kept beside existing policies until post-adoption cleanup).
  - *GitHub API (maintainer terminal):* Create the main-only `hexalith-release` environment, then store the minted Zot push credentials inside it (`gh secret set --env hexalith-release`, strictly after environment creation).
- **Cutover-only (run right before registration/adoption so legacy workflows are neither exposed nor degraded):**
  - *GitHub API (maintainer terminal, repo-admin + org-admin):*
    - Create the missing `v*` tag ruleset (block update/deletion) and confirm `main` ruleset bypass actors.
    - Confirm/set `HEXALITH_RELEASE_PUBLISH_ENABLED` to the maintainer's chosen initial value (`false` or `true`), confirm 90-day retention, confirm CodeQL default setup OFF and Dependabot security updates OFF, and remove stale unmarked drafts / orphan legacy release tags.
    - Grant `Hexalith.Memories` access to org `HEXALITH_*` secrets/variables using **additive per-repository** endpoints (never list-replacing updates that could clobber other modules).
  - *Git (if any stale repo-tracked CodeQL config files exist):* remove via normal product commit rather than API.

*(Post-adoption cleanup — turning immutable releases ON, deleting legacy NuGet policies/key scope, and revoking legacy org secrets and legacy Zot push — happens only **after** App delivery succeeds.)*

**Verification split (no blind spots):**
- `gh-cicd-agent` verifies readable repo metadata (`v*` ruleset, `hexalith-release` environment existence).
- `tools/validate.py` verifies global checks plus anonymous live-`main` reads of registered modules (it does **not** use the App token or audit admin settings; `deliver.yml` runs App-token checks on `main`).
- 403-gated items (`actions/variables`, `main` bypass actors, org grants, `immutable-releases`, stale drafts/tags) require either a **self-verifying read-only tail** in the maintainer's `gh` snippet or one explicitly authorized read-only `GH_CONFIG_DIR` GET.
- Zot secret storage and the nuget.org policy require maintainer confirmation.

## Option-by-Option Comparison

*(Because maintainer writes always stay outside the agent session per AD-7, the real choices are **timing** and **readback method**.)*

### 1. Wait until A1 is locally scan-clean, then run the cutover pass
- **How it works:** Finish A1 locally first (`memories-story-22` passes `tools/scan_discovery.py` + `tools/scan_gap_candidates.py` with zero non-acceptable errors, plus fast `IntegrationTests` and the approved pre-adoption verification substitute). Push A1 to `Hexalith.Memories` `main`, then do one pre-adoption readback + provisioning pass in your terminal (with a self-verifying readback tail) alongside Zot/nuget.org confirmation, register `setup/Hexalith.Memories.yml` + submodule + `rendered/` on `Hexalith.CiCd` `main` to trigger App delivery, and finish with the post-adoption cleanup pass.
- **Pros:**
  - **No half-provisioned remote state** while A1 ports retained rollout/telemetry scripts to Python and re-qualifies kind/Dapr/SQL locally.
  - **Tighter adoption window:** both mandatory maintainer passes (pre-adoption cutover + post-adoption cleanup) happen back-to-back around adoption rather than split across an earlier pre-A1 pass.
  - **Cleanest Step 3 boundary:** zero remote reads or mutations until local implementation is done.
- **Cons:**
  - Any surprise in 403-gated state (stale drafts/tags, `HEXALITH_RELEASE_PUBLISH_ENABLED`, org grants) or Zot credential lead time is discovered at handoff rather than today.
  - Generating an exact, minimal mutation snippet still requires a quick read-only recon pass at handoff first.

### 2. Read-only recon now + optional safe pre-staging, cutover writes after A1
- **How it works:** Decouple discovery from cutover. Right now, run one read-only recon pass (either one explicitly authorized read-only `GH_CONFIG_DIR` GET or a short read-only `gh` command in your terminal) to inspect `actions/variables`, `main` bypass actors, org-secret grants, and stale drafts/tags — and optionally pre-stage only the **safe additive** items (mint Zot credentials, add additive `Hexalith.Memories*` nuget.org policy, create `hexalith-release` + set Zot secret) asynchronously while A1 runs. Defer all **cutover-only** writes (org grants, CodeQL/Dependabot toggles, `v*` ruleset, stale cleanup) until A1 lands on `Hexalith.Memories` `main`.
- **Pros:**
  - **Surfaces remote surprises immediately** without violating AD-7 or Step 3's no-writes rule and without exposing org secrets or degrading legacy CodeQL/Dependabot during A1.
  - **Exact cutover snippet:** knowing live 403-gated state upfront lets the agent draft a minimal, exact copy-pasteable `gh` block for cutover instead of a speculative checklist.
  - **Parallelizes slow external steps** (Zot credential minting, nuget.org policy) while A1 runs.
- **Cons:**
  - Adds a lightweight upfront recon/pre-stage touchpoint (2–3 maintainer touchpoints total if you also pre-stage Zot/NuGet early, vs. 2 in Option 1).
  - Pre-staged `hexalith-release` sits idle until A1 finishes.

### 3. Zero-agent-`GH_CONFIG_DIR`, maintainer-paced self-verifying snippet
- **How it works:** Agent stays strictly on `gh-cicd-agent` even for read-only GETs (zero `GH_CONFIG_DIR` overrides in the session). The agent gives you a copy-pasteable read-only recon snippet (now or after A1) followed by a self-verifying cutover `gh` snippet that applies only the required GitHub mutations (using additive per-repo org grants) and prints sanitized readbacks for all 403-gated endpoints at the end. Keep cutover-only writes gated until A1 is ready, while safe additive items (Zot + nuget.org) can run whenever convenient.
- **Pros:**
  - **Zero maintainer credentials in the agent session**, even read-only.
  - **Self-verifying audit trail:** the snippet's readback tail captures sanitized evidence for every 403-gated item in one terminal run.
  - You already open Zot and nuget.org manually, so running the `gh` block locally adds minimal friction.
- **Cons:**
  - Requires pasting sanitized terminal output back into the session for `evidence/22/` instead of letting an authorized read-only GET record it directly.
  - Slightly more copy-paste for the ruleset JSON, `hexalith-release`, and additive org-grant calls.

## Final Pragmatic Recommendation

Combine **Option 2 (read-only recon + safe/cutover split) + Option 3 (maintainer-run self-verifying snippet)**:
1. **Start A1 locally right now** (retire legacy release `.ps1`/tests, port retained rollout/telemetry `.ps1`/`.sh` to Python 3.12 stdlib, make `playwright.config.ts` static, fix `after-unit-tests` test boundaries, re-run `scan_discovery.py` + `IntegrationTests` + rollout qualification).
2. **Decouple recon from cutover:** either now (to eliminate handoff surprises) or right as A1 finishes, run **one read-only recon pass** to capture 403-gated state (`actions/variables`, `main` bypass actors, org grants, stale drafts/tags) and confirm your intended `HEXALITH_RELEASE_PUBLISH_ENABLED` value (`false` vs `true`). Optionally mint Zot credentials and add the additive `Hexalith.Memories*` nuget.org policy anytime during A1.
3. **Follow the exact cutover & post-adoption sequence (two maintainer write passes):**
   - **Handoff:** local A1 green + approved Memories pre-adoption verification substitute → push A1 to `Hexalith.Memories` `main`.
   - **Maintainer Pass 1 (pre-adoption cutover):** run the exact, self-verifying `gh` snippet (create `hexalith-release` → `gh secret set --env hexalith-release` → `v*` ruleset → additive per-repo org grants → `HEXALITH_RELEASE_PUBLISH_ENABLED` / stale cleanup → sanitized readback tail) + confirm nuget.org policy.
   - **Registration & adoption:** commit & push `setup/Hexalith.Memories.yml` + submodule + `rendered/` on `Hexalith.CiCd` `main` → App delivery adopts `Hexalith.Memories`.
   - **Maintainer Pass 2 (post-adoption cleanup):** immediately after App delivery succeeds, turn immutable releases ON, delete legacy nuget.org policies / `NUGET_API_KEY` scope, and revoke legacy org secrets and legacy Zot push → verify green hosted CI and CAP-13/CAP-16 nightly outcome.
```

### Set-Aside Findings
- **Push 1, Finding 5 (sub-claim ordering nuget.org Trusted Publishing strictly after `hexalith-release` creation):** Set aside because nuget.org Trusted Publishing stores the environment name string (`hexalith-release`) without validating live GitHub environment existence at policy-creation time; only `gh secret set --env hexalith-release` strictly depends on creating `hexalith-release` first.

### Change Outcomes
- Change 1 (AD-7 read-only GET boundary across Options 1–3): **applied**
- Change 2 (External vs. GitHub API buckets, `gh secret set` ordering, additive per-repo org grants, `HEXALITH_RELEASE_PUBLISH_ENABLED` explicit choice): **applied**
- Change 3 (Safe-to-pre-stage vs. cutover-only split): **applied**
- Change 4 (Decouple read-only recon from cutover writes): **applied**
- Change 5 (Exact verification split & default self-verifying snippet tail): **applied**
- Change 6 (Consistent two-pass checkpoint accounting & explicit post-adoption cleanup): **applied**
- Change 7 (Explicit 5-step handoff sequence): **applied**


## Round 2

### Push Files
- [round-2-push-1-subtraction.md](round-2-push-1-subtraction.md)
- [round-2-push-2-consistency-check.md](round-2-push-2-consistency-check.md)
- [round-2-push-3-devils-advocate.md](round-2-push-3-devils-advocate.md)

### Proposed Revision

```markdown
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
```

### Set-Aside Findings
- **Push 3, Finding 6 (deferring immutable releases ON and legacy revocation until after the first nightly run):** Set aside because `epic-cicd.md` R13 fails the nightly run red if immutable releases are OFF and AD-21 step 3 mandates immediate revocation right after App delivery succeeds (so no legacy fallback path remains during the first nightly run). Added explicit rationale in Pass 2 instead.

### Change Outcomes
- Change 1 (Collapse to 2-way timing choice + 1-line readback method, crisp Recommendation default): **applied**
- Change 2 (Remove broken surface-count label, place stale repo-tracked CodeQL config removal in A1): **applied**
- Change 3 (Single canonical Section 1 checklist, tight Verification gap, idempotent Pass 1, Step 4 pre-registration gate): **applied**
- Change 4 (Consistent Step 3 agent remote-ops boundary & corrected touchpoint arithmetic): **applied**
- Change 5 (Keep `hexalith-release` + Zot secret in Pass 1 by default unless Zot creds minted early): **applied**
- Change 6 (Trim settled A1 recaps, clarify `HEXALITH_RELEASE_PUBLISH_ENABLED` effect & Pass 2 ordering, plain-English nightly gate): **applied**
