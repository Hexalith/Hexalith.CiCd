#!/usr/bin/env bash
# Compact read-only AD-21 preconditions recon for Hexalith/Hexalith.Memories.
# Runs strictly GET requests via your active `gh` login and never prints secret values.
set -euo pipefail

REPO="${1:-Hexalith/Hexalith.Memories}"
ORG="${REPO%%/*}"
REPO_NAME="${REPO#*/}"

if ! command -v gh >/dev/null 2>&1; then
  echo "error: gh CLI not found on PATH" >&2
  exit 1
fi

echo "=== ACCOUNT & REPO ==="
gh api user --jq '"account=\(.login) (\(.type))"'
gh api "repos/$REPO" --jq '"repo=\(.full_name) id=\(.id) default=\(.default_branch) private=\(.private)"'
printf 'retention='; gh api "repos/$REPO/actions/permissions/artifact-and-log-retention" --jq '.days' 2>&1 || true
printf 'codeql_default_setup='; gh api "repos/$REPO/code-scanning/default-setup" --jq '"\(.state) (\(.query_suite // "-"))"' 2>&1 || true
printf 'automated_security_fixes='; gh api "repos/$REPO/automated-security-fixes" --jq '.enabled' 2>&1 || true
printf 'immutable_releases='; gh api "repos/$REPO/immutable-releases" --jq '.enabled' 2>&1 || true

echo "=== RULESETS ==="
mapfile -t RULESET_IDS < <(gh api --paginate "repos/$REPO/rulesets?includes_parents=true" --jq '.[].id' 2>/dev/null || true)
if [ "${#RULESET_IDS[@]}" -eq 0 ]; then
  echo "(none)"
else
  for id in "${RULESET_IDS[@]}"; do
    gh api "repos/$REPO/rulesets/$id" | jq -c '{id, name, target, enforcement, include: .conditions.ref_name.include, rules: [.rules[].type], bypass: [.bypass_actors[]? | {type: .actor_type, id: .actor_id, mode: .bypass_mode}]}'
  done
fi

echo "=== ENVIRONMENTS ==="
gh api "repos/$REPO/environments" | jq -c '[.environments[] | {name, policy: .deployment_branch_policy}]'
if gh api "repos/$REPO/environments/hexalith-release" >/dev/null 2>&1; then
  printf 'hexalith-release secrets='
  gh api "repos/$REPO/environments/hexalith-release/secrets" | jq -c '[.secrets[].name]'
  printf 'hexalith-release policies='
  gh api "repos/$REPO/environments/hexalith-release/deployment-branch-policies" | jq -c '.branch_policies'
fi

echo "=== REPO VARIABLES ==="
gh api --paginate "repos/$REPO/actions/variables" --jq '.variables[] | "\(.name)=\(.value)"' | sed 's/^/  /' || true

echo "=== RELEASES & TAGS (SUMMARY) ==="
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT
gh api --paginate "repos/$REPO/releases" | jq -s 'add // []' > "$TMP_DIR/rel.json"
gh api --paginate "repos/$REPO/tags" | jq -s 'add // []' > "$TMP_DIR/tag.json"
jq -nc --slurpfile rel "$TMP_DIR/rel.json" --slurpfile tag "$TMP_DIR/tag.json" '
  ($rel[0]) as $r | ($tag[0]) as $t |
  ($r | map(.tag_name) | map(select(. != null))) as $rtags |
  ($t | map(.name)) as $tnames |
  ($tnames - $rtags) as $orphans |
  {
    releases_total: ($r | length),
    drafts: [$r[] | select(.draft) | {id, tag: .tag_name, name, created_at}],
    prereleases_count: ([$r[] | select(.prerelease)] | length),
    latest_releases: [$r[0:5][] | .tag_name],
    tags_total: ($tnames | length),
    orphan_tags_count: ($orphans | length),
    orphan_tags_sample: $orphans[0:20]
  }'

echo "=== CODEQL ANALYSES (DISTINCT CONFIGS, LAST 100) ==="
gh api "repos/$REPO/code-scanning/analyses?per_page=100" 2>/dev/null \
  | jq -r '[.[] | "\(.tool.name) | \(.category // "-") | \(.ref)"] | unique[]' \
  | sed 's/^/  /' || echo "  (none or unavailable)"

echo "=== ORG APPS ==="
gh api --paginate "orgs/$ORG/installations" --jq '.installations[] | "  \(.app_slug) (id=\(.id), selection=\(.repository_selection))"'

echo "=== ORG SECRETS & VARIABLES ($REPO_NAME MEMBERSHIP; NO VALUES) ==="
for kind in "actions/secrets:secrets" "dependabot/secrets:secrets" "actions/variables:variables"; do
  path="${kind%%:*}"
  key="${kind##*:}"
  echo "--- $path ---"
  while IFS='|' read -r name vis; do
    [ -z "$name" ] && continue
    if [ "$vis" = "selected" ]; then
      if gh api --paginate "orgs/$ORG/$path/$name/repositories" --jq '.repositories[].name' 2>/dev/null | grep -Fxq "$REPO_NAME"; then
        has="true"
      else
        has="false"
      fi
      echo "  $name: $vis ($REPO_NAME=$has)"
    else
      echo "  $name: $vis"
    fi
  done < <(gh api --paginate "orgs/$ORG/$path" --jq ".${key}[] | \"\(.name)|\(.visibility)\"" | sort -u)
done
