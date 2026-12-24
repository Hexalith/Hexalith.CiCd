#!/usr/bin/env bash
# Local qualification only. Feed the reviewed ConfigMap on stdin.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d "${TMPDIR:?use run-with-temp}/zot-check.XXXXXXXX")
cd "$work"
export GOFLAGS=-modcacherw GOPATH="$TMPDIR/gopath" GOCACHE="$TMPDIR/cache" CGO_ENABLED=0 GOEXPERIMENT=jsonv2
image=ghcr.io/project-zot/zot-linux-amd64@sha256:95a837a0afacf5b7edc0c92493f04beee6891989b8d2fd50a00cf65a1e6d4fd5
revision=3b5796d834e8661ea661a5fcc47add8d4405aebf

# Keep the ConfigMap pipe for qualify.py. Never start the production container.
(
    cid=$(docker create --network none "$image")
    trap 'docker rm -v "$cid" >/dev/null' EXIT
    docker cp "$cid:/usr/local/bin/zot-linux-amd64" stock
    curl -fsSL "https://codeload.github.com/project-zot/zot/tar.gz/$revision" -o source.tar.gz
    echo 'c750fc9ea3541533827f7a380e44d4461ce3d3ad35f93a517d6eb1d6e8eee707  source.tar.gz' | sha256sum -c -
    tar xf source.tar.gz --strip-components=1
    patch --batch --fuzz=0 -p1 < "$here/zot-v2.1.20.patch"
    sha256sum -c - <<'SUMS'
84dec9eb51d56697a9312d8000d1d19d470da76cc9231620c20f859fd81b9b50  pkg/api/routes.go
afe78367cc754b67bf7e6325f09aec45b979667da1bfa36f9f14478aa7e0988d  pkg/storage/imagestore/imagestore.go
SUMS
    curl -fsSL https://github.com/project-zot/zui/releases/download/commit-fbbd359/zui.tgz -o ui.tgz
    echo 'ebb9d428288480e357a69f8c3e32cdd36219700b9d325143a7e2813070f890c3  ui.tgz' | sha256sum -c -
    tar xf ui.tgz -C pkg/extensions
    tags=events,imagetrust,lint,metrics,mgmt,profile,scrub,search,sync,ui,userprefs
    pkg=zotregistry.dev/zot/v2/pkg/buildinfo
    flags="-X $pkg.ReleaseTag=v2.1.20 -X $pkg.Commit=$revision-hexalith.cbb58323"
    flags+=" -X $pkg.BinaryType=-${tags//,/-} -X $pkg.GoVersion=$(go env GOVERSION) -s -w"
    go build -buildmode=pie -trimpath -tags "$tags" -mod=readonly -ldflags "$flags" -o candidate ./cmd/zot
    echo '0c9d308910860b7f5dfb01681c21d8e5c03e8a8f6c005158eccd4b8e84251640  candidate' | sha256sum -c -
    sha256sum stock candidate
    go test -mod=readonly -trimpath -tags "$tags" ./pkg/api -count=1 \
        -run '^Test(PolicyCondition|AdminPolicyConditions|AuthorizeManifestWrite|ManifestWriteAuthzChecks|ClassifyDigestQueryTags|RepoTagsForManifestWriteAuthz)'
    mkdir image
    cp "$here/Dockerfile" image/
    cp candidate image/zot
    docker buildx build --network none --platform linux/amd64 --build-arg SOURCE_DATE_EPOCH=1798070400 \
        --output "type=oci,dest=$work/registry.oci.tar,rewrite-timestamp=true" image
) </dev/null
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
