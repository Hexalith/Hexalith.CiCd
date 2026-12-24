#!/usr/bin/env bash
# Local qualification. --binary-only uses a synthetic ACL and no containers.
# --image requires separate approval and the reviewed ConfigMap on stdin.
set -euo pipefail
if [[ ${1:-} == --binary-only && $# == 2 ]]; then
    archive=$(realpath -e "$2")
elif [[ ${1:-} != --image || $# != 1 ]]; then
    echo "Select --binary-only ARCHIVE or --image" >&2
    exit 2
fi
here=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d "${TMPDIR:?use run-with-temp}/zot-check.XXXXXXXX")
cd "$work"
export GOFLAGS=-modcacherw GOPATH="$TMPDIR/gopath" GOCACHE="$TMPDIR/cache" CGO_ENABLED=0 GOEXPERIMENT=jsonv2
image=ghcr.io/project-zot/zot-linux-amd64@sha256:95a837a0afacf5b7edc0c92493f04beee6891989b8d2fd50a00cf65a1e6d4fd5
revision=3b5796d834e8661ea661a5fcc47add8d4405aebf

# Keep the ConfigMap pipe for qualify.py. Never start the production container.
(
    cat "$here/zot-v2.1.20.patch" "$here/create-only.patch" | sha256sum | \
        grep -Fx 'a74b2264ac06872d70c49e1b3a2339e8d148821c3a9feb47c2be8513d995c743  -'
    curl -fsSL "https://codeload.github.com/project-zot/zot/tar.gz/$revision" -o source.tar.gz
    echo 'c750fc9ea3541533827f7a380e44d4461ce3d3ad35f93a517d6eb1d6e8eee707  source.tar.gz' | sha256sum -c -
    tar xf source.tar.gz --strip-components=1
    patch --batch --fuzz=0 -p1 < "$here/zot-v2.1.20.patch"
    patch --batch --fuzz=0 -p1 < "$here/create-only.patch"
    sha256sum -c - <<'SUMS'
84dec9eb51d56697a9312d8000d1d19d470da76cc9231620c20f859fd81b9b50  pkg/api/routes.go
7265e0c18d197265222ddfcb8225fb92de4a9e8ec710972b9ee18af42a0b7006  pkg/storage/imagestore/imagestore.go
SUMS
    curl -fsSL https://github.com/project-zot/zui/releases/download/commit-fbbd359/zui.tgz -o ui.tgz
    echo 'ebb9d428288480e357a69f8c3e32cdd36219700b9d325143a7e2813070f890c3  ui.tgz' | sha256sum -c -
    tar xf ui.tgz -C pkg/extensions
    tags=events,imagetrust,lint,metrics,mgmt,profile,scrub,search,sync,ui,userprefs
    pkg=zotregistry.dev/zot/v2/pkg/buildinfo
    flags="-X $pkg.ReleaseTag=v2.1.20 -X $pkg.Commit=$revision-hexalith.a74b2264"
    flags+=" -X $pkg.BinaryType=-${tags//,/-} -X $pkg.GoVersion=$(go env GOVERSION) -s -w"
    go build -buildvcs=false -buildmode=pie -trimpath -tags "$tags" -mod=readonly -ldflags "$flags" -o candidate ./cmd/zot
    sha256sum candidate
    go test -buildvcs=false -mod=readonly -trimpath -tags "$tags" ./pkg/api -count=1 \
        -run '^Test(PolicyCondition|AdminPolicyConditions|AuthorizeManifestWrite|ManifestWriteAuthzChecks|ClassifyDigestQueryTags|RepoTagsForManifestWriteAuthz)'
    if [[ $1 == --binary-only ]]; then
        python3 -B "$here/verify_archive.py" "$archive" --fixture "$work/candidate"
        exit 0
    fi
    cid=$(docker create --network none "$image")
    trap 'docker rm -v "$cid" >/dev/null' EXIT
    docker cp "$cid:/usr/local/bin/zot-linux-amd64" stock
    mkdir image
    cp "$here/Dockerfile" image/
    cp candidate image/zot
    docker buildx build --provenance=false --network none --platform linux/amd64 --build-arg SOURCE_DATE_EPOCH=1798070400 \
        --output "type=oci,dest=$work/registry.oci.tar,rewrite-timestamp=true" image
) </dev/null
if [[ $1 == --binary-only ]]; then
    exit 0
fi
cat > configmap.json
python3 -I "$here/qualify.py" stock candidate < configmap.json
digest=$(tar -xOf registry.oci.tar index.json | python3 -c 'import json,sys; item, = json.load(sys.stdin)["manifests"]; print(item["digest"])')
echo "Testing $digest"
if ! docker image inspect "$digest" >/dev/null 2>&1; then
    docker load -i registry.oci.tar
    trap 'docker image rm "$digest" >/dev/null' EXIT
fi
python3 -B "$here/qualify_image.py" "$digest" < configmap.json
sha256sum registry.oci.tar
if [[ -n ${VERIFIED_OUTPUT:-} ]]; then install -m 600 -T registry.oci.tar "$VERIFIED_OUTPUT"; fi
