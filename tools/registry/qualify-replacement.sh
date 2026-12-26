#!/bin/bash
set -euo pipefail
umask 022 # The job root is private. The unprivileged container needs read access to its synthetic fixtures.
cd "$(dirname "$0")"
: "${TMPDIR:?use run-with-temp}"
curl --retry 3 -fsSL https://go.dev/dl/go1.26.12.linux-amd64.tar.gz -o "$TMPDIR/go.tar.gz"
echo "625e6b3f7170876645a980a9c5813c1bba8b3182ba2d06f002b8dcbb599b9f1f  $TMPDIR/go.tar.gz" | sha256sum -c -
tar xf "$TMPDIR/go.tar.gz" -C "$TMPDIR"
export PATH="$TMPDIR/go/bin:$PATH" GOTOOLCHAIN=local
go version
kubectl -n registry-distribution get configmap distribution-registry-config -o json > "$TMPDIR/cm.json"
test ! -e "${VERIFIED_OUTPUT:?set a new output file path}"
bash verify.sh --image < "$TMPDIR/cm.json" 2> "$TMPDIR/verify.log" || { tail -20 "$TMPDIR/verify.log"; exit 1; }
