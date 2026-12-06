### Conflicting Claim Pairs

1. **Execution surfaces ("two" vs. three) and the orphaned Git cutover step**
   - **Claim A (L7):** Preconditions split into "two timing tiers and **two execution surfaces**."
   - **Claim B (L10–17):** Lists **three** execution surfaces — *External (manual outside `gh`)*, *GitHub API*, and *Git (normal product commit)* — and puts Git removal of stale repo-tracked CodeQL config files under **Cutover-only**, yet the Recommendation's cutover sequence (L67–69) jumps from A1 handoff push straight to a `gh` API snippet (Pass 1) and CiCd registration with no Git step for CodeQL config removal.
   - **Keep:** **Three execution surfaces** (External, GitHub API, Git), because repo-tracked CodeQL files are changed via Git, not the admin API — and give that Git check/removal an explicit slot in the sequence (inside A1 before handoff, or as a product commit right after Pass 1 disables CodeQL).

2. **Where `hexalith-release` + Zot secret run (pre-stage vs. Pass 1) and write-pass count (two vs. three)**
   - **Claim A (L11, L42, L63):** Places `create hexalith-release` + `gh secret set --env hexalith-release` in the early **safe-to-pre-stage** tier (and L63 says the recommendation adopts Option 2's safe/cutover split).
   - **Claim B (L52, L65, L66, L68):** Option 3 (L52) and Recommendation Step 2 (L65) narrow early pre-staging to **external Zot + nuget.org only**, and Recommendation Step 3 (L66, L68) claims **two maintainer write passes** while placing `create hexalith-release → gh secret set --env hexalith-release` unconditionally inside Maintainer Pass 1.
   - **Keep:** **Claim B as the default** (keep GitHub API writes in Pass 1 so the flow truly has **two** GitHub write passes and no idle environment during A1). If early `hexalith-release` pre-staging remains an option per L11/L42, mark it as an optional third write pass and make the Pass 1 `hexalith-release` step conditional.

3. **Maintainer touchpoint counts in Option 1 ("2") and Option 2 ("2–3")**
   - **Claim A (L32, L35, L48):** Option 1 has "one pre-adoption readback + provisioning pass" + post-adoption cleanup = "**2 in Option 1**"; Option 2 has "**2–3 maintainer touchpoints total** if you also pre-stage Zot/NuGet early."
   - **Claim B (L39, L42, L66):** Option 1 "still requires a quick read-only recon pass at handoff first" to generate an exact mutation snippet (= **3** touchpoints: handoff recon + cutover write + cleanup write). Option 2's upfront recon pass + two mandatory write passes is already **3** touchpoints *without* early pre-staging (**3–4** if pre-staging happens separately from recon), never 2.
   - **Keep:** **Claim B's mechanics**, and fix the arithmetic: Option 1 is **2** touchpoints only with a speculative/un-tailored cutover run (or **3** with handoff recon first); Option 2 is **3** touchpoints (upfront recon + cutover + cleanup, or **3–4** if early pre-staging is separate).

4. **"Verification split (no blind spots)" & Pass 1 vs. Section 1's cutover inventory**
   - **Claim A (L14–16, L21):** Requires confirming/setting **90-day retention**, **CodeQL default setup OFF**, **Dependabot security updates OFF**, and **`main` ruleset bypass actors** at cutover, and labels L21 "**Verification split (no blind spots)**."
   - **Claim B (L22–25, L42, L65, L68):** Omits **90-day retention**, **CodeQL default setup OFF**, and **Dependabot security updates OFF** from the Verification Split (L22–25), recon lists (L42, L65), and Recommendation Pass 1 (L68); L68 also omits **`main` ruleset bypass actors**, and L42/L65 omit **`immutable-releases`** (listed as 403-gated on L24) and L42 narrows "org secrets/variables" (L16) to "org-secret grants."
   - **Keep:** **Claim A's full AD-21 inventory** (L14–16), and carry every cutover item consistently into the verification split, recon snippet, and Pass 1.

5. **Final Recommendation leaves both decision axes (timing and readback method) undecided**
   - **Claim A (L29, L41–42, L51–54, L63):** L29 frames the decision as **timing** and **readback method**, and L63 selects **Option 2** (recon **now** + safe/cutover split) + **Option 3** (**zero-agent-`GH_CONFIG_DIR`**, maintainer-terminal-only even for read-only GETs).
   - **Claim B (L65):** Says "**either now ... or right as A1 finishes**, run one read-only recon pass" — collapsing timing back into Option 1's handoff recon and never stating whether recon uses Option 3's maintainer terminal or Option 2's authorized `GH_CONFIG_DIR` GET.
   - **Keep:** **Claim A's decision** — commit Step 2 to running recon **now** (before/at start of A1) via the **maintainer's terminal snippet** (strict zero-`GH_CONFIG_DIR`), noting handoff recon only as a fallback.

6. **Scope of `bmad-build` Step 3 restriction (no remote reads/mutations vs. no-writes only)**
   - **Claim A (L36, Option 1 Pros):** Defines the Step 3 boundary as "**zero remote reads or mutations** until local implementation is done."
   - **Claim B (L44, Option 2 Pros):** Calls it "**Step 3's no-writes rule**" to argue an immediate recon pass (which L42 allows via an agent `GH_CONFIG_DIR` GET) stays within Step 3.
   - **Keep:** **Claim A for agent-run operations** (settled: Step 3 forbids agent pushes and remote ops during local implementation, not only writes). An agent-run `GH_CONFIG_DIR` GET during Step 3 conflicts with Step 3; recon stays compliant only when run in the maintainer's own terminal or completed before Step 3 starts.

---

## Findings

1. **Location:** `## What AD-21 Actually Needs` (L7, L10–17) and `## Final Pragmatic Recommendation` step 3 (L67–69)
   - **What is wrong or missing:** Announces "two execution surfaces" then lists three (*External*, *GitHub API*, *Git*), and drops the *Git* removal of stale repo-tracked CodeQL config files from the cutover sequence.
   - **Proposed change:** Change L7 to "three execution surfaces" (External, GitHub API, Git) and explicitly place the stale CodeQL config check/removal in A1 (L64/L67) or in a pre-registration product commit right after Pass 1 turns CodeQL OFF.

2. **Location:** `## What AD-21 Actually Needs` (L11), `### 2.` (L42), `### 3.` (L52), and `## Final Pragmatic Recommendation` steps 2–3 (L65–68)
   - **What is wrong or missing:** L11 and L42 put `hexalith-release` creation + `gh secret set` in early pre-staging, while L52, L65, and L68 silently restrict early pre-staging to Zot + nuget.org and run `hexalith-release` + Zot secret inside Pass 1 to keep "two maintainer write passes."
   - **Proposed change:** Align all four places: either keep `hexalith-release` + Zot secret in Pass 1 by default (noting on L11/L42 that pre-staging it early is optional and adds a third GitHub write pass, making that Pass 1 step conditional) or update L52/L65/L66/L68 accordingly.

3. **Location:** `### 1.` (L32, L35, L39) and `### 2.` Cons (L48)
   - **What is wrong or missing:** Touchpoint math contradicts itself: L48 cites "2 in Option 1" (ignoring L39's handoff recon pass) and "2–3" in Option 2 (impossible when recon + cutover + cleanup is already 3).
   - **Proposed change:** Correct L48 and L32/L39 to state exact touchpoints: Option 1 = **2** passes only if running an un-tailored cutover checklist (or **3** with handoff recon first); Option 2 = **3** touchpoints (recon + cutover + cleanup, or **3–4** if early pre-staging is separate from recon).

4. **Location:** `**Verification split (no blind spots):**` (L21–25), `### 2.` (L42), and `## Final Pragmatic Recommendation` steps 2–3 (L65, L68)
   - **What is wrong or missing:** Three required cutover items from L15 (90-day retention, CodeQL default setup OFF, Dependabot security updates OFF) disappear from the "no blind spots" verification split, recon lists, and Pass 1; Pass 1 also drops `main` ruleset bypass actors, L42/L65 drop `immutable-releases`, and L42 says "org-secret grants" instead of "org secret/variable grants."
   - **Proposed change:** Add 90-day retention, CodeQL OFF, and Dependabot OFF to L22–25 (assigning each to `gh-cicd-agent` or the 403-gated readback), include them plus `immutable-releases` and org secret/variable grants in recon (L42, L65), and include them plus `main` bypass actors in Pass 1 (L68).

5. **Location:** `## Final Pragmatic Recommendation` (L63, L65)
   - **What is wrong or missing:** L63 claims to combine Option 2 + Option 3, but L65 leaves both axes from L29 unresolved ("either now ... or right as A1 finishes", and no stated readback method for recon).
   - **Proposed change:** Rewrite Step 2 (L65) to commit to both chosen axes: run the read-only recon pass **now** in the **maintainer's terminal** (zero agent `GH_CONFIG_DIR`, matching Option 3), noting "or right as A1 finishes" only if the maintainer opts into Option 1's handoff timing.

6. **Location:** `### 1.` Pros (L36) and `### 2.` Pros (L44)
   - **What is wrong or missing:** L36 describes Step 3 as forbidding remote reads and mutations, whereas L44 narrows it to "Step 3's no-writes rule" while L42 permits an agent-run `GH_CONFIG_DIR` GET during A1.
   - **Proposed change:** State consistently in L36 and L42/L44 that Step 3 forbids **agent** remote ops (reads and writes) during local implementation — so any recon run while A1 is in flight must run in the maintainer's own terminal (or run via authorized `GH_CONFIG_DIR` GET strictly *before* starting Step 3).
