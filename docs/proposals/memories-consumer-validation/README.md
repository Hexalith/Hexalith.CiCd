# Memories package consumer validation

DW-718 proposes enabling the existing `Validate package consumer references`
step in Memories' legacy `shared-ci / build-and-test` job. This is not governed
CI adoption, a product release, or a change to the required checks. Keep the
existing package-only lane, coverage, MTP selections, permissions and timeouts.

## Paired owner change

Memories supplies the three commands already invoked by the reusable workflow
and reuses its canonical pack/topology tooling. The direct Builds checkout must
provide `Github/lib/product_validation.py` with the
`hexalith.product-validation.existing-feed.v1` contract. The runner validates
ten archives and tests nine library consumers. The CLI remains a
`DotnetTool` and is authenticated as an archive, without a library reference.

Select one **released, authenticated Builds commit** that contains the
existing-feed runner and the same three-command step. Use its full 40-character
SHA for the `shared-ci` reusable workflow reference, its
`builds-execution-sha`, and the direct `references/Hexalith.Builds` gitlink.
Set only `shared-ci.with.run-consumer-validation` from `false` to `true`.
The shared workflow's legacy initialization checks out the direct gitlink,
which is where the third command finds the runner. Merely updating the reusable
workflow ref does not update that checkout.

The direct gitlink also binds Memories' approved production release profile.
The blocking `release_dispatch` fixture requires it to match
`tools/builds-publication-qualification.json` and the approved source and
destination proof revision. Before delivery, the release owner must separately
qualify and approve the selected Builds SHA for that binding and deliver all
necessary coordinated release pins and proofs. Retain the package and container
inventories, destination/source gates and historical recovery approvals.
Do not edit the fixture to tolerate a mismatched release pin. This proposal
does not authorize changing or qualifying any release workflow or performing
a release.

The current coupled pins are in `.github/workflows/release.yml`,
`.github/workflows/recover-partial-release.yml`,
`tools/builds-publication-qualification.json`, `tools/release-containers.json`,
`tools/check-release-source.py`, `tools/check-release-destinations.py` and
`tools/container-publication-contract.py`. Check the release dispatch and
Builds publication qualification fixtures against the exact owner candidate.
In particular, `release_dispatch_test.py` verifies the gitlink using
`git rev-parse HEAD:references/Hexalith.Builds`. For owner verification run it
with the proposed gitlink committed at the disposable checkout's `HEAD`.
Changing only the cloned submodule checkout or its index entry cannot verify
that assertion.

## Local caller qualification

Prepare a disposable standalone checkout with the baseline's local actions
available. Its owner caller baseline currently uses Builds
`28c6d245bcb1584efbb6e8e1cbbcb12b7feeb250`. Set `MEMORIES` to the absolute
local Memories repository path, `MEMORIES_BASE` to the exact candidate's owner
baseline commit, and `BUILDS_RELEASE_SHA` to the proposed release commit.
The following only edits the disposable caller. It neither qualifies the
Builds release nor advances the gitlink.

```bash
export MEMORIES MEMORIES_BASE BUILDS_RELEASE_SHA
run-with-temp bash -eu -o pipefail -c '
  git clone --quiet --shared --no-checkout "$MEMORIES" "$TMPDIR/memories"
  cd "$TMPDIR/memories"
  git checkout --quiet --detach "$MEMORIES_BASE"
  python3 - "$BUILDS_RELEASE_SHA" <<'"'"'PY'"'"'
import re
import sys
from pathlib import Path

release = sys.argv[1]
assert re.fullmatch(r"[a-f0-9]{40}", release), "use a full Builds commit SHA"
old = "28c6d245bcb1584efbb6e8e1cbbcb12b7feeb250"
assert release != old, "the baseline pin lacks existing-feed validation"
path = Path(".github/workflows/ci.yml")
before = path.read_text(encoding="utf-8")
prefix, marker, shared = before.partition("\n  shared-ci:\n")
assert marker, "shared-ci baseline job missing"
job, separator, after = shared.partition("\n  source-debug:\n")
assert separator, "source-debug baseline job missing"
changes = {
    f".github/workflows/domain-ci.yml@{old}": f".github/workflows/domain-ci.yml@{release}",
    f"      builds-execution-sha: {old}\n": f"      builds-execution-sha: {release}\n",
    "      run-consumer-validation: false\n": "      run-consumer-validation: true\n",
}
for source, target in changes.items():
    assert job.count(source) == 1, f"unexpected shared-ci baseline: {source}"
    job = job.replace(source, target)
path.write_text(prefix + marker + job + separator + after, encoding="utf-8")
PY
  actionlint .github/workflows/ci.yml
  git diff --check
  test "$(git diff --name-only)" = ".github/workflows/ci.yml"
  git diff -- .github/workflows/ci.yml
'
```

The comparison must show only the two shared job pins and the consumer flag.
The unchanged `.github/workflows/domain-ci.yml` at the selected Builds SHA
must still run these commands from the Memories checkout in order:

```bash
python3 scripts/pack-release-packages.py ./nupkgs 0.0.0-ci-test
python3 scripts/validate-nuget-packages.py ./nupkgs
python3 scripts/validate-consumer-package-references.py ./nupkgs
```

The local caller rehearsal used Memories
`33cca5e4191b180c97a31fcaea81696d293f5c1c` and Builds
`c391e11523e6ca0171897937386f20dbb75695ef` as a lint-only ref. Actionlint
1.7.12 passed. The caller comparison changed only the three stated lines
(baseline blob `75d657699318c7de9de50fb80ce056feeb12b8c3`, rehearsal
blob `89c65bf318eaa2f7489fe0137da8ac9560db3161`). Builds' reusable workflow blob
`add6a6b821f79fa8ee30aa9288945d5ffc346d44` was identical at both refs.
This rehearsal does not select a release or qualify an owner candidate.

## Delivery order

1. Build, release and authenticate the Builds prerequisite independently.
   Record the exact tag and commit, the runner and workflow blobs, and the
   matching retained v1 and existing-feed results. No release is selected here.
2. Qualify the exact standalone Memories product and owner candidate with that
   released Builds input. Run the existing package and publication fixtures
   and all three shared commands at `0.0.0-ci-test`, starting from prepared
   .NET 11 Release outputs. Verify that missing candidates cannot fall back
   to a published version.
3. Use a separately authorized Memories delivery. Follow
   [pre-adoption publication](../../pre-adoption-publication.md); no current
   substitute in that procedure approves Memories preparation publication.
   CiCd delivers the paired owner changes only after the release owner
   prerequisite passes. Preserve unrelated workflows and branch protection.
4. On the exact delivered Memories commit, require a successful
   `shared-ci / build-and-test` and a successful, non-skipped
   `Validate package consumer references` step. Record the Actions run, job,
   step and exact Builds commit. Only that evidence qualifies this DW-718
   slice for closure.
