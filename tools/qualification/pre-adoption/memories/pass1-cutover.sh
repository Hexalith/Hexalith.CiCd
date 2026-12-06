#!/usr/bin/env bash
# Idempotent Maintainer Pass 1 (pre-adoption cutover) for Hexalith/Hexalith.Memories.
# Run in your personal maintainer terminal (never inside an agent session per AD-7).
# Secret values are never printed. Ends with a sanitized readback tail for evidence/22/.
set -euo pipefail

REPO="Hexalith/Hexalith.Memories"
ORG="Hexalith"
REPO_NAME="Hexalith.Memories"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROTATE_ZOT=false

if [ "${1:-}" = "--rotate-zot" ]; then
  ROTATE_ZOT=true
fi

if ! command -v gh >/dev/null 2>&1 || ! command -v jq >/dev/null 2>&1; then
  echo "error: gh and jq are required on PATH" >&2
  exit 1
fi

echo "=== 0. VERIFY MAINTAINER ACCOUNT & REPO ID ==="
LOGIN="$(gh api user --jq '.login')"
REPO_ID="$(gh api "repos/$REPO" --jq '.id')"
echo "account=$LOGIN repo=$REPO id=$REPO_ID"

echo "=== 1. CHECK CURSOR ORG APP EXCLUSION (AD-7) ==="
if gh api --paginate "user/installations/182926560/repositories" --jq '.repositories[].name' 2>/dev/null | grep -Fxq "$REPO_NAME"; then
  echo "ACTION REQUIRED: cursor App (id=182926560) currently INCLUDES $REPO_NAME."
  echo "  Remove $REPO_NAME at: https://github.com/organizations/$ORG/settings/installations/182926560"
else
  echo "cursor_includes_memories=false (OK)"
fi

echo "=== 2. DELETE 13 HISTORICAL ORPHAN TAGS BEFORE CREATING v* RULESET ==="
ORPHAN_TAGS=(
  v3.0.22 v3.0.21 v3.0.20 v3.0.19
  v2.29.1 v2.29.0 v2.28.1 v2.28.0
  v2.6.12 v2.6.11 v2.6.10 v2.6.9 v2.6.8
)
for tag in "${ORPHAN_TAGS[@]}"; do
  if ! gh api "repos/$REPO/git/ref/tags/$tag" >/dev/null 2>&1; then
    echo "  $tag: already absent"
    continue
  fi
  if gh api "repos/$REPO/releases/tags/$tag" >/dev/null 2>&1; then
    echo "  $tag: SKIPPED (has a release!)"
    continue
  fi
  gh api -X DELETE "repos/$REPO/git/refs/tags/$tag" >/dev/null
  echo "  $tag: deleted"
done

echo "=== 3. CREATE v* TAG RULESET (CHECK-BEFORE-CREATE) ==="
HAS_V_TAGS=false
for id in $(gh api --paginate "repos/$REPO/rulesets?includes_parents=true" --jq '.[].id' 2>/dev/null || true); do
  if gh api "repos/$REPO/rulesets/$id" | jq -e '
      .target == "tag"
      and .enforcement == "active"
      and ((.conditions.ref_name.include // []) | sort == ["refs/tags/v*"])
      and ((.conditions.ref_name.exclude // []) == [])
      and (([.rules[].type] | sort) == ["deletion", "update"])
    ' >/dev/null 2>&1; then
    HAS_V_TAGS=true
    echo "  v* tag ruleset already present (id=$id)"
    break
  fi
done
if [ "$HAS_V_TAGS" = false ]; then
  CREATED_ID="$(gh api -X POST "repos/$REPO/rulesets" --input - --jq '.id' <<'JSON'
{
  "name": "v tags",
  "target": "tag",
  "enforcement": "active",
  "bypass_actors": [],
  "conditions": {
    "ref_name": {
      "include": ["refs/tags/v*"],
      "exclude": []
    }
  },
  "rules": [
    { "type": "deletion" },
    { "type": "update" }
  ]
}
JSON
)"
  echo "  created v* tag ruleset (id=$CREATED_ID)"
fi

echo "=== 4. CREATE MAIN-ONLY hexalith-release ENVIRONMENT ==="
gh api -X PUT "repos/$REPO/environments/hexalith-release" --input - >/dev/null <<'JSON'
{
  "deployment_branch_policy": {
    "protected_branches": false,
    "custom_branch_policies": true
  }
}
JSON
if gh api "repos/$REPO/environments/hexalith-release/deployment-branch-policies" \
    | jq -e '.branch_policies[] | select(.name == "main" and .type == "branch")' >/dev/null 2>&1; then
  echo "  branch policy 'main' already present"
else
  gh api -X POST "repos/$REPO/environments/hexalith-release/deployment-branch-policies" --input - >/dev/null <<'JSON'
{
  "name": "main",
  "type": "branch"
}
JSON
  echo "  added branch policy 'main'"
fi

echo "=== 5. SET ISOLATED ZOT PUSH CREDENTIALS IN hexalith-release ==="
EXISTING_SECRETS="$(gh api "repos/$REPO/environments/hexalith-release/secrets" --jq '[.secrets[].name] | join(",")')"
if [ "$ROTATE_ZOT" = true ] || [[ ",$EXISTING_SECRETS," != *",HEXALITH_REGISTRY_USERNAME,"* ]] || [[ ",$EXISTING_SECRETS," != *",HEXALITH_REGISTRY_PASSWORD,"* ]]; then
  ZOT_USER="${MEMORIES_ZOT_USERNAME:-}"
  ZOT_PASS="${MEMORIES_ZOT_PASSWORD:-}"
  if [ -z "$ZOT_USER" ]; then
    read -rp "  Enter isolated Memories Zot username (leave blank to skip for now): " ZOT_USER
  fi
  if [ -n "$ZOT_USER" ]; then
    if [ -z "$ZOT_PASS" ]; then
      read -rsp "  Enter isolated Memories Zot password/token (hidden): " ZOT_PASS
      echo
    fi
    if [ -n "$ZOT_PASS" ]; then
      printf '%s' "$ZOT_USER" | gh secret set HEXALITH_REGISTRY_USERNAME --repo "$REPO" --env hexalith-release
      printf '%s' "$ZOT_PASS" | gh secret set HEXALITH_REGISTRY_PASSWORD --repo "$REPO" --env hexalith-release
      unset ZOT_PASS
      echo "  stored HEXALITH_REGISTRY_USERNAME and HEXALITH_REGISTRY_PASSWORD in hexalith-release"
    else
      echo "  SKIPPED: empty password; re-run script once Zot credentials are ready"
    fi
  else
    echo "  SKIPPED: Zot secrets not set yet; re-run script once Zot credentials are ready"
  fi
else
  echo "  HEXALITH_REGISTRY_USERNAME and HEXALITH_REGISTRY_PASSWORD already present (pass --rotate-zot to replace)"
fi

echo "=== 6. ADDITIVE ORG SECRET & VARIABLE GRANTS (id=$REPO_ID) ==="
for endpoint in \
  "orgs/$ORG/actions/secrets/HEXALITH_REGISTRY_PULL_USERNAME/repositories/$REPO_ID" \
  "orgs/$ORG/actions/secrets/HEXALITH_REGISTRY_PULL_PASSWORD/repositories/$REPO_ID" \
  "orgs/$ORG/dependabot/secrets/HEXALITH_REGISTRY_PULL_USERNAME/repositories/$REPO_ID" \
  "orgs/$ORG/dependabot/secrets/HEXALITH_REGISTRY_PULL_PASSWORD/repositories/$REPO_ID" \
  "orgs/$ORG/actions/variables/HEXALITH_NUGET_USER/repositories/$REPO_ID"
do
  gh api -X PUT "$endpoint" >/dev/null
  echo "  granted: $endpoint"
done

echo "=== 7. CONFIRM HEXALITH_RELEASE_PUBLISH_ENABLED ==="
PUB_VAL="$(gh api "repos/$REPO/actions/variables/HEXALITH_RELEASE_PUBLISH_ENABLED" --jq '.value')"
echo "  HEXALITH_RELEASE_PUBLISH_ENABLED=$PUB_VAL"
if [ "$PUB_VAL" != "true" ]; then
  echo "  WARNING: expected true, got '$PUB_VAL'" >&2
fi

echo "=== 8. REMINDER: MANUAL EXTERNAL CHECK ==="
echo "  Confirm additive nuget.org Trusted Publishing policy for Hexalith.Memories* -> release.yml / hexalith-release."

echo "=== 9. SELF-VERIFYING SANITIZED READBACK TAIL ==="
"$SCRIPT_DIR/recon-ad21.sh" "$REPO"
