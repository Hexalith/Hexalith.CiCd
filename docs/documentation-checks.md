# Verify documentation checks

CiCd checks its own pages with the released Builds checker in
[Documentation](../.github/workflows/documentation.yml). Its
[committed settings](../.github/hexalith-docs.json) select the module profile,
warning mode and no exceptions. Managed modules instead use
[their setup settings](../setup/README.md#readme-checks-and-the-package-pilots).

## Reproduce the CiCd job

Use a clean checkout with Python 3.12 or later and the local Builds tag objects
from the [maintainer quickstart](../README.md#linux-maintainer-quickstart).
From the CiCd root, export the same release as the workflow into private scratch.

```bash
run-with-temp bash <<'CHECK'
set -euo pipefail
git -C references/Hexalith.Builds archive refs/tags/v6.23.4 Github/lib schemas |
  tar -x -C "$TMPDIR"
python3 -I "$TMPDIR/Github/lib/docs_check.py" --root . --repository Hexalith/Hexalith.CiCd
CHECK
```

Compare the JSON findings, severity totals, suppressed count and exit code
at the same source revision. Record elapsed time separately. When changing
the checker, update the workflow pin and the local command together.

## Approve a protected change

The approval rule needs a Builds release that implements it. Keep delivery
on hold until the candidate passes the guard, restore and delivery checks.

1. Review the exact module commit that adds, edits, renames or deletes
   `AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md`,
   `.devcontainer.json` or content under `.devcontainer/`. Include changes
   outside CiCd markers. Only maintainers may make these changes.
2. A CiCd maintainer verifies the approving maintainer's identity and
   authority for that repository and revision. Record each approved commit
   in `policies/maintainer-approvals/<Repo>.json` in CiCd. Use a JSON object
   with exactly two fields. Set `repository` to the full `Hexalith/<Repo>`
   name. Map each full lowercase commit SHA in `approvals` to the approving
   maintainer's GitHub login. Keep approvals out of module files and settings.
3. Validate and deliver the CiCd policy. The guard reads approvals from the
   same accepted `delivered/<Repo>` commit as the perimeter. A module claim,
   another repository, a different commit or a record only on CiCd main
   grants no approval. Review rewritten commits again.
4. Run the module's local check and inspect the hosted guard. Each changed
   commit needs its own approval. Approval cannot waive an ownership,
   commit format or product check. A missing approval alone stops the run
   without authorizing automatic repair.
5. If delivery or restore changes an entry-point marker, review the new
   module commit before accepting it. Deliver its approval in a second
   CiCd revision with unchanged managed content, then rerun the guard for
   that module commit. An automated commit receives no exemption.

## Review a package README release

Use ordinary documentation commits for routine edits. After owner review,
only the exact `docs(readme)` type and scope request a module patch for a
package README. Review all other changes since the last release. Feature
and breaking changes take precedence. Builds excludes documentation, test
and style changes from its own release selection. Keep the existing
[release checks](nightly.md) and obtain separate publication authorization.
