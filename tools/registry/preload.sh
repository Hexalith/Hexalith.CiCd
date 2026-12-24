#!/usr/bin/env bash
# Interactive operator step. The node's own sudo reads from its terminal.
set -euo pipefail
cd "$(dirname "$0")/../.."
node=hexalith-node1-jpiquot
remote='.local/share/hexalith/registry-recovery/20261224-a74b2264'
archive=zot-v2.1.20-hexalith-a74b2264.oci.tar
stock=zot-v2.1.20-upstream-95a837a0.oci.tar
ssh_args=(-o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=yes)
read -r digest archive_sha stock_sha < <(python3 -B -c '
import sys
sys.path.insert(0,"tools/registry")
import verify_node as v
v.cluster()
print(v.DIGEST,v.ARCHIVE,v.STOCK_ARCHIVE)')
[[ $digest =~ ^sha256:[0-9a-f]{64}$ && $archive_sha =~ ^[0-9a-f]{64}$ && $stock_sha =~ ^[0-9a-f]{64}$ ]]
check="set -eu
test \"\$(hostname -s)\" = node1
test \"\$(id -un)\" = jpiquot
test \"\$(uname -m)\" = x86_64
umask 077"
verify="cd \"\$HOME/$remote\"
echo '$archive_sha  $archive' | sha256sum --check -
echo '$stock_sha  $stock' | sha256sum --check -"
case ${1:-} in
  --stage)
    for file in "$archive" "$stock"; do
        flags=()
        if [[ $file == "$stock" ]]; then flags+=(--stock); fi
        python3 -I tools/registry/verify_node.py "${flags[@]}" --archive "${2:?provide archive directory}/$file"
    done
    ssh "${ssh_args[@]}" "$node" "$check
      mkdir -p \"\$HOME/${remote%/*}\"
      mkdir -m 700 \"\$HOME/$remote\""
    for file in "$archive" "$stock"; do
        ssh "${ssh_args[@]}" "$node" "$check
          cd \"\$HOME/$remote\"
          set -C
          cat > $file" < "$2/$file"
    done
    ssh "${ssh_args[@]}" "$node" "$check
      $verify"
    ;;
  --import)
    test -t 0 && test -t 1 || { echo "Use an interactive operator terminal." >&2; exit 1; }
    echo "Importing only the corrected Zot server on node1 at $digest"
    ssh -tt "${ssh_args[@]}" "$node" "$check
      $verify
      sudo /usr/local/bin/ctr -n k8s.io images import --local --digests --base-name registry.hexalith.com/infrastructure/zot \"\$PWD/$archive\"
      sudo -n /usr/local/bin/ctr -n k8s.io images list -q | grep -Fx registry.hexalith.com/infrastructure/zot@$digest"
    python3 -I tools/registry/verify_node.py --stock
    python3 -I tools/registry/verify_node.py
    ;;
  *) echo "Use --stage ARCHIVE_DIRECTORY or --import" >&2; exit 2 ;;
esac
