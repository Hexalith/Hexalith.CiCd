## Morphological Grid: AD-21 Preconditions Execution Space

| Parameter | Option A | Option B | Option C |
|---|---|---|---|
| **1. Admin readback timing** *(403-gated checks: `actions/variables`, `main` bypass actors, CodeQL/Dependabot/retention, stale drafts/tags, org grants)* | **Now** (before A1 starts) | **At pre-push gate** (after A1 is scan-clean) | **Skip admin reads** (`gh-cicd-agent` only — incomplete) |
| **2. Admin readback executor** | **Agent via command-local `GH_CONFIG_DIR`** *(authorized read-only GETs per `epic-cicd.md`)* | **Maintainer terminal** *(paste sanitized output)* | **GitHub Web UI** |
| **3. GitHub write timing** *(`v*` ruleset, `hexalith-release` env, Zot env secret, org grants, CodeQL/Dependabot/retention, `HEXALITH_RELEASE_PUBLISH_ENABLED`, stale cleanup)* | **Now** (all writes before A1) | **At pre-push gate** (all writes right before push/adoption) | **Split**: additive/inert writes early (`v*` ruleset, `hexalith-release` env); behavioral/destructive writes at pre-push |
| **4. GitHub write executor** | **Maintainer terminal** via agent-drafted `gh api` / `gh secret` snippet *(AD-7 compliant)* | **Maintainer in GitHub Web UI** | *(Agent via `GH_CONFIG_DIR` writes — **disallowed** by `epic-cicd.md`)* |
| **5. External manual items** *(mint Zot push credentials; add additive `Hexalith.Memories*` nuget.org policy)* | **Async during A1** *(no GitHub dependency until secret storage)* | **Batched at pre-push gate** *(same sitting as GitHub snippet)* | — |
| **6. Post-provisioning verification** *(confirming 403-gated + external items before registration)* | **Self-verifying tail** in maintainer's `gh` snippet *(prints sanitized readback; zero agent `GH_CONFIG_DIR`)* | **Authorized read-only `GH_CONFIG_DIR` GET** by agent after maintainer finishes | **`gh-cicd-agent` + `tools/validate.py` only** *(misses 403-gated items)* |

### Untried Combinations Worth a Look

1. **Read-Only Recon Now, Single Write Pass at Pre-Push (`1A + 2A + 3B + 4A + 5B + 6A/6B`):**
   Decouples discovery from mutation. Running one explicitly authorized read-only `GH_CONFIG_DIR` GET pass *now* surfaces stale CodeQL/drafts/tags, `HEXALITH_RELEASE_PUBLISH_ENABLED`, and org-secret gaps without violating Step 3's no-writes boundary or leaving half-provisioned remote state — and lets the agent draft an exact, minimal pre-push `gh` snippet instead of a speculative checklist.
2. **Zero-Agent-Token Self-Verifying Snippet (`1A/1B + 2B + 3B + 4A + 5B + 6A`):**
   Keeps maintainer credentials completely out of the agent session even for verification. The agent hands over one copy-pasteable `gh` block that applies all GitHub mutations (including `gh secret set --env hexalith-release` right after creating the environment) and ends with read-only `gh api` lines that print a sanitized verification summary for all 403-gated endpoints.
3. **Async External Prep + Synchronized GitHub Secret Injection (`1A + 2A + 3B + 4A + 5A + 6A`):**
   Splits the two genuinely dependency-free external tasks (minting Memories' Zot push identity + adding the additive `Hexalith.Memories*` nuget.org policy) so the maintainer can knock them out anytime during A1 without mutating GitHub, while keeping `gh secret set --env hexalith-release` coupled to `hexalith-release` creation in the single pre-push `gh` pass.

---

## Findings

1. **Location:** `## Option-by-Option Comparison` → Option 1 (`How it works`, line 20) and Option 2 (`How it works`, line 30)
   - **What is wrong or missing:** Both options propose agent-executed GitHub writes via command-local `GH_CONFIG_DIR` ("authorize command-local `GH_CONFIG_DIR` calls for the GitHub items"; "create the `v*` tag ruleset, `hexalith-release` environment, and org grants immediately"). That violates `epic-cicd.md`'s rule (which Option 3's own Pro on line 43 cites) restricting maintainer `gh` in agent sessions to explicitly authorized **read-only GETs**.
   - **Proposed change:** Remove agent-run maintainer writes from Options 1 and 2; scope any `GH_CONFIG_DIR` usage in agent sessions strictly to authorized read-only GETs, with all GitHub mutations run by the maintainer outside the agent session.

2. **Location:** `## Option-by-Option Comparison` (Options 1 & 2, lines 19–38) and `## Final Pragmatic Recommendation` (lines 50–54)
   - **What is wrong or missing:** Discovery (read-only GETs) is bundled with provisioning (writes), creating a false trade-off between discovering remote surprises today (Option 2) and preserving Step 3's no-writes boundary / avoiding half-provisioned state (Option 1). Read-only GETs neither mutate remote state nor leave partial provisioning.
   - **Proposed change:** Separate read-only discovery from writes — either add the "read-only audit now, single write pass after A1" option or update the Final Recommendation to run one authorized read-only GET pass up front so the pre-push snippet is exact and surprise-free.

3. **Location:** `## What AD-21 Actually Needs on Hexalith/Hexalith.Memories` → `External items`, bullet 1 (line 12)
   - **What is wrong or missing:** Bundles "Provision Memories' own Zot push credentials" with "and store them as secrets in `hexalith-release`" under "cannot be done via `gh` — always manual". Storing the secret in `hexalith-release` *is* a `gh`-scriptable GitHub API write (`gh secret set --env hexalith-release`) and is blocked until `hexalith-release` exists — a dependency that matters if external work is done in parallel with A1.
   - **Proposed change:** Keep minting the module-scoped Zot push credentials under External items (no GitHub dependency), and move storing those credentials in `hexalith-release` into the GitHub API items bucket ordered immediately after `hexalith-release` creation.

4. **Location:** `## Option-by-Option Comparison` → Option 2, Pro #3 (line 34)
   - **What is wrong or missing:** Claims early provisioning is "Safe for existing legacy pipelines because `v*` ruleset only blocks tag update/delete (not creation) and the nuget.org policy is additive," ignoring the behavioral/destructive AD-21 writes listed on line 9 (turning CodeQL default setup and Dependabot security updates OFF, deleting stale CodeQL configs / unmarked drafts / orphan release tags, and setting `HEXALITH_RELEASE_PUBLISH_ENABLED`).
   - **Proposed change:** Distinguish additive/inert items (`v*` ruleset, `hexalith-release` env, additive nuget.org policy) from state-changing/destructive ones (CodeQL/Dependabot toggles, `HEXALITH_RELEASE_PUBLISH_ENABLED`, stale artifact cleanup), noting that only the former are safe to stage ahead of adoption.

5. **Location:** `## Option-by-Option Comparison` → Option 3 (`How it works`, line 41 vs. `Cons` bullet 2, line 48) and `## Final Pragmatic Recommendation`, item 2 (line 54)
   - **What is wrong or missing:** Line 41 says verification uses `gh-cicd-agent` + `tools/validate.py`, but `gh-cicd-agent` gets HTTP 403 on `actions/variables` (`HEXALITH_RELEASE_PUBLISH_ENABLED`), `immutable-releases`, and other admin-gated settings (partially acknowledged on line 48). Item 2 of the Final Recommendation then leaves verification as an unresolved "or" between the snippet and an authorized read-only `GH_CONFIG_DIR` GET.
   - **Proposed change:** Pick one complete verification mechanism for 403-gated items — either append sanitized read-only `gh api` verification lines to the end of the maintainer's snippet (zero agent `GH_CONFIG_DIR`) or specify one authorized read-only `GH_CONFIG_DIR` verification pass after provisioning — rather than claiming `gh-cicd-agent` + `tools/validate.py` covers them.

6. **Location:** `## Option-by-Option Comparison` → Option 1, Pro #2 (line 23) vs. Option 2, Con #2 (line 37) and line 15
   - **What is wrong or missing:** Asymmetric checkpoint accounting. Option 2 is penalized for "Two human checkpoints anyway (one now to provision, one after adoption to enable immutable releases and revoke legacy credentials)," while Option 1 claims "**One context switch** for you instead of two." Because post-adoption cleanup can only run *after* App delivery succeeds (line 15), Option 1 also has two human checkpoints separated by push/CI/delivery — the real difference is wait duration (minutes vs. A1 duration), not 1 vs. 2 checkpoints.
   - **Proposed change:** Reframe Option 1's advantage accurately as tightening the gap between pre-adoption provisioning and post-adoption cleanup into a single adoption window (avoiding a separate pre-A1 pass), rather than claiming only one human checkpoint total.
