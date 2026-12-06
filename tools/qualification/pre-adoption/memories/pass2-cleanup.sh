#!/usr/bin/env bash
# Idempotent Maintainer Pass 2 (post-adoption cleanup) for Hexalith/Hexalith.Memories.
# Run in your personal maintainer terminal ONLY AFTER App delivery adopts Hexalith.Memories
# (build(cicd): adopt Hexalith.CiCd landed on Hexalith.Memories main), and BEFORE the
# qualifying central nightly run.
set -euo pipefail

REPO="Hexalith/Hexalith.Memories"
ORG="Hexalith"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if ! command -v gh >/dev/null 2>&1 || ! command -v jq >/dev/null 2>&1; then
  echo "error: gh and jq are required on PATH" >&2
  exit 1
fi

echo "=== 0. VERIFY MAINTAINER ACCOUNT & ADOPTION STATE ==="
LOGIN="$(gh api user --jq '.login')"
REPO_ID="$(gh api "repos/$REPO" --jq '.id')"
echo "account=$LOGIN repo=$REPO id=$REPO_ID"

if ! gh api "repos/$REPO/contents/.github/hexalith-ci.json" >/dev/null 2>&1; then
  echo "ABORT: .github/hexalith-ci.json not yet present on $REPO main — wait for App delivery adoption first!" >&2
  exit 1
fi
echo "adoption_confirmed=.github/hexalith-ci.json present on main"

echo "=== 1. ENABLE IMMUTABLE RELEASES ==="
gh api -X PUT "repos/$REPO/immutable-releases" >/dev/null
IMM="$(gh api "repos/$REPO/immutable-releases" --jq '.enabled')"
echo "  immutable_releases=$IMM"

echo "=== 2. REVOKE LEGACY ORG ZOT SECRETS FROM Hexalith.Memories (id=$REPO_ID) ==="
for secret in HEXALITH_ZOT_API_KEY HEXALITH_ZOT_USERNAME; do
  if gh api --paginate "orgs/$ORG/actions/secrets/$secret/repositories" --jq '.repositories[].name' 2>/dev/null | grep -Fxq "Hexalith.Memories"; then
    gh api -X DELETE "orgs/$ORG/actions/secrets/$secret/repositories/$REPO_ID" >/dev/null
    echo "  removed Hexalith.Memories from $secret"
  else
    echo "  $secret: already excludes Hexalith.Memories"
  fi
done

echo "=== 3. MANUAL EXTERNAL CLEANUP REMINDER (AD-21 STEP 3) ==="
echo "  1) nuget.org: delete every legacy Trusted Publishing policy for Hexalith.Memories (keep ONLY release.yml + hexalith-release)."
echo "  2) nuget.org: confirm Hexalith.Memories* package IDs are removed from the legacy NUGET_API_KEY scope."
echo "  3) Zot registry: revoke the legacy Zot identity's push permission on Hexalith.Memories container repositories."

echo "=== 4. SELF-VERIFYING SANITIZED READBACK TAIL ==="
"$SCRIPT_DIR/recon-ad21.sh" "$REPO"
