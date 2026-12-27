# Publish FrontComposer documentation

FrontComposer Documentation owns the article and the QA handoff. Hexalith.CiCd
owns this procedure. The Hexalith Pages administrator controls the
[static site repository](https://github.com/Hexalith/FrontComposer) and reviews
each deployment. The repository name supplies the exact project prefix.
Keep the organization root and the product repository's Pages settings unchanged.

## Check the destination

Use GitHub's built-in **Deploy from a branch** on `main`, root folder, with
HTTPS and no custom domain. The Pages API calls this build type `legacy`.
Require `jpiquot` review on the `github-pages` environment, with administrator
bypass disabled and only branch `main` allowed. Stop on any mismatch. Never
approve on behalf of the reviewer. No custom workflow or release credentials
are needed. See [GitHub's publishing source guide](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).

## Prepare a candidate

1. Obtain approval for the exact FrontComposer source commit and publication
   scope. Identify its successful CI push run on main. Use Python 3.12,
   PowerShell 7, Git, the SDK from the source's global.json and the authorized
   GitHub CLI profile. Run the following in a single `run-with-temp bash`
   session from CiCd. Set `SOURCE_SHA` to the approved full lowercase revision
   and `CI_RUN` to its numeric run ID. Keep the candidate until verification.
2. Use a fresh checkout with only the direct Builds dependency. Check the
   GitHub identity before authenticated work. Stop on a refusal.

```bash
set -euo pipefail
unset GH_TOKEN GITHUB_TOKEN
export GH_CONFIG_DIR="$HOME/.config/gh"
test "$(gh api user --jq .login)" = jpiquot
git_hexalith_pages() {
  git -c credential.helper= -c 'credential.helper=!gh auth git-credential' -c submodule.recurse=false "$@"
}
git_hexalith_pages clone --no-checkout --no-recurse-submodules \
  https://github.com/Hexalith/Hexalith.FrontComposer.git "$TMPDIR/source"
git_hexalith_pages -C "$TMPDIR/source" switch --detach "$SOURCE_SHA"
git_hexalith_pages -C "$TMPDIR/source" submodule update --init --checkout -- references/Hexalith.Builds
python3 -I tools/frontcomposer_pages.py prepare "$TMPDIR/source" "$CI_RUN" "$TMPDIR/site"
```

3. Review the printed source and Builds SHAs, run attempt and article digest.
   The tool runs the complete DocFX validator. It exports the site with
   `.nojekyll`, excluding source maps and the machine-specific DocFX manifest.
   Preserve `diagnostics/HFC1002.html` as generated. Pages serves it at the
   [extensionless URL](https://hexalith.github.io/FrontComposer/diagnostics/HFC1002).
   A same-name directory would change routing.

## Deliver and verify

1. In a separate fresh clone of the static site, compare current main with
   the complete export. Stop on foreign files or changes to the remote base.
   Replace only the previous generated files. Review additions and removals,
   verify the staged bytes against the export and check for local paths.
2. Record the full source commit URL and successful CI attempt URL in the
   site commit body. Validate the full message with the released Builds
   guard commitlint CLI before committing. Push only the reviewed site
   to `Hexalith/FrontComposer` main, using the same Git helper without force.
   Never push the product checkout, tool, workflows, logs or credentials.
3. Confirm the [Pages run](https://github.com/Hexalith/FrontComposer/actions)
   selects the site commit. If enabling branch publication after the first
   push left no build, request one with
   `gh api -X POST repos/Hexalith/FrontComposer/pages/builds`. Send the run
   link to the reviewer. Wait for a successful deployment of that exact SHA.
4. Run `python3 -I tools/frontcomposer_pages.py verify "$TMPDIR/site"`.
   Require HTTP 200 HTML with no redirect, the expected title, canonical
   link, both remedies and matching article bytes. Follow
   [FrontComposer #141](https://github.com/Hexalith/Hexalith.FrontComposer/issues/141)
   for the live Firefox checks at 320×225 and 1280×900. Report the run URL,
   UTC completion time, both SHAs and results. To roll back, requalify a
   previously approved source and repeat the same review with a new commit.
