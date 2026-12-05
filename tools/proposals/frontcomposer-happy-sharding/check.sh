#!/usr/bin/env bash
# Run via run-with-temp, passing the FrontComposer repo, exact module commit and patch directory.
set -euo pipefail
module=${1:?module}
revision=${2:?exact revision}
patches=${3:?patch directory}
pin_expectation=${4:-mismatch}
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
checkout="$TMPDIR/delivery-check"
workflow=.github/workflows/mutation-property-nightly.yml
git -c submodule.recurse=false -c core.autocrlf=false clone --quiet --shared --no-checkout "$module" "$checkout"
git -C "$checkout" -c submodule.recurse=false -c core.autocrlf=false checkout --quiet --detach "$revision"
cd "$checkout"
git apply --index --check "$patches/cicd-owned-delivery.patch" "$patches/frontcomposer-strict-bridge.patch"
git apply --index "$patches/cicd-owned-delivery.patch" "$patches/frontcomposer-strict-bridge.patch"
git diff --cached --check
git diff --cached --name-only
printf 'Combined review tree %s\n' "$(git write-tree)"
actionlint "$workflow"
python3 -B .github/happy-sharding/happy_sharding.py scope
python3 -B - <<'PY'
import subprocess
w = '.github/workflows/mutation-property-nightly.yml'
before = subprocess.check_output(['git', 'show', 'HEAD:' + w])
after = subprocess.check_output(['git', 'show', ':' + w])
part = b'\n  lifecycle-properties:\n'
assert before.split(part)[1] == after.split(part)[1], 'Lifecycle job changed'
assert not subprocess.check_output(['git', 'diff', '--cached', '--name-only', '--', 'tests', 'eng/check-mutation-triage.py',
                                    'eng/stryker_compat.py', 'eng/prepare-mutation-artifacts.ps1'])
print('Lifecycle byte-identical; Error config and compatibility, publication and finite implementations untouched')
PY
pwsh -NoProfile -Command '
$errorList = $null
[void][System.Management.Automation.Language.Parser]::ParseFile(
  (Resolve-Path eng/validate-stryker-reports.ps1).Path, [ref]$null, [ref]$errorList)
if ($errorList) { $errorList | Write-Error; exit 1 }
'
case "$pin_expectation" in
  mismatch)
    if python3 -B eng/stryker_compat.py prepare >"$TMPDIR/pin-refusal.txt" 2>&1; then
      echo 'Expected mismatch control on the current draft base to fail' >&2
      exit 1
    fi
    grep -Fx 'Private Stryker compatibility refused: Official base pin drift' "$TMPDIR/pin-refusal.txt"
    ;;
  compatible)
    PYTHONPATH=eng python3 -B -c 'from pathlib import Path; import stryker_compat; stryker_compat.load_definition(Path.cwd())'
    echo 'Original compatibility definition accepts the candidate tool pins'
    ;;
  *) exit 2 ;;
esac
if pwsh -NoProfile -File eng/validate-stryker-reports.ps1 -UseShardedHappyPath >"$TMPDIR/bridge-refusal.txt" 2>&1; then
  echo 'Expected derived evidence without private provenance to fail' >&2
  exit 1
fi
grep -q -F 'Derived Happy-path evidence requires exact private-tool provenance.' "$TMPDIR/bridge-refusal.txt"
echo 'Derived validation without required private-tool provenance refused'
cd "$here"
FC_REPLAY="$module" python3 -B test_delivery.py -v
