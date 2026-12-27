"""Offline publication checks independent of module state."""
from email.message import Message
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import frontcomposer_pages as pages

HTML = b"""<title>Unsupported field type | Hexalith FrontComposer</title>
<a href="https://hexalith.github.io/FrontComposer/diagnostics/HFC1002">HFC1002</a>
<h2 id="fix">How To Fix</h2>Use a supported projection property type or a custom renderer.
<h2>Example</h2>"""


class PublicationTests(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.site = root / "_site"
        self.output = root / "export"
        for name in ("diagnostics/HFC1002.html", "index.html", "manifest.json", "public/docfx.min.css",
                     "public/docfx.min.js", "public/docfx.min.js.map"):
            path = self.site / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(HTML)

    def test_exact_push_only(self):
        source = {"full_name": "Hexalith/Hexalith.FrontComposer"}
        run = dict(repository=source, head_repository=source, path=".github/workflows/ci.yml",
                   head_branch="main", event="push", status="completed", conclusion="success",
                   head_sha="a" * 40)
        pages.check_ci(run, "a" * 40)
        for key, value in (("head_repository", {"full_name": "fork/source"}), ("event", "pull_request"),
                           ("path", ".github/workflows/release.yml"), ("head_branch", "feature"),
                           ("status", "in_progress"), ("conclusion", "failure"), ("head_sha", "b" * 40)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                pages.check_ci({**run, key: value}, "a" * 40)
        for sha in ("a" * 7, "A" * 40, "a" * 40 + "\n"):
            with self.subTest(sha=sha), self.assertRaises(ValueError):
                pages.check_ci({**run, "head_sha": sha}, sha)

    def test_only_the_protected_project_site(self):
        target = dict(html_url="https://hexalith.github.io/FrontComposer/", build_type="legacy",
                      source={"branch": "main", "path": "/"}, public=True, https_enforced=True, cname=None)
        env = dict(can_admins_bypass=False, deployment_branch_policy={"custom_branch_policies": True},
                   protection_rules=[dict(type="required_reviewers", reviewers=[{"reviewer": {"login": "jpiquot"}}])])
        branches = dict(total_count=1, branch_policies=[dict(type="branch", name="main")])
        pages.check_target(target, env, branches)
        for site, protection, refs in ((dict(html_url="https://hexalith.github.io/Hexalith.FrontComposer/"), {}, {}),
                                       (dict(cname="elsewhere.example"), {}, {}), ({}, dict(can_admins_bypass=True), {}),
                                       ({}, dict(protection_rules=[]), {}), ({}, {}, dict(total_count=2)),
                                       ({}, {}, dict(branch_policies=[dict(type="tag", name="main")]))):
            with self.subTest(site=site, protection=protection, refs=refs), self.assertRaises(ValueError):
                pages.check_target({**target, **site}, {**env, **protection}, {**branches, **refs})

    def test_export_preserves_docfx_html_and_omits_build_metadata(self):
        pages.export_site(self.site, self.output)
        self.assertEqual((self.output / "diagnostics/HFC1002.html").read_bytes(), HTML)
        self.assertEqual({str(p.relative_to(self.output)) for p in self.output.rglob("*") if p.is_file()},
                         {".nojekyll", "index.html", "diagnostics/HFC1002.html",
                          "public/docfx.min.css", "public/docfx.min.js"})
        with self.assertRaises(FileExistsError):
            pages.export_site(self.site, self.output)

    def test_reject_shadow_routes_hidden_files_links_and_unexpected_files(self):
        for name in ("diagnostics/HFC1002", ".github", "CNAME", "public/link.js"):
            path = self.site / name
            if name.endswith(".js"):
                path.symlink_to(self.site / "index.html")
            else:
                path.touch()
            with self.subTest(name=name), self.assertRaises(ValueError):
                pages.export_site(self.site, self.output)
            path.unlink()
            self.assertFalse(self.output.exists())

    def test_missing_remedies_or_changed_link(self):
        for term in (b"Unsupported field type", b"How To Fix", b"supported projection property type",
                     b"custom renderer", b"/FrontComposer/"):
            with self.subTest(term=term), self.assertRaises(ValueError):
                pages.check_article(HTML.replace(term, b"") + term)

    def test_remedies_in_the_order_required_by_live_keyboard_checks(self):
        reversed_fix = HTML.replace(b"a supported projection property type or a custom renderer",
                                    b"a custom renderer or a supported projection property type")
        with self.assertRaises(ValueError):
            pages.check_article(reversed_fix)

    @patch.object(pages, "HTTPSConnection")
    def test_live_response_must_match_without_a_redirect(self, connect):
        conn = connect.return_value
        response = conn.getresponse.return_value
        response.headers = Message()
        response.headers["Content-Type"] = "text/html; charset=utf-8"
        response.status = 200
        response.read.return_value = HTML
        pages.verify(self.site)
        connect.assert_called_once_with("hexalith.github.io", timeout=30)
        conn.request.assert_called_once_with("GET", "/FrontComposer/diagnostics/HFC1002")
        for code, mime, body in ((301, "text/html", HTML), (404, "text/html", HTML),
                                 (200, "text/plain", HTML), (200, "text/html", HTML + b"stale")):
            response.status = code
            response.headers.replace_header("Content-Type", mime)
            response.read.return_value = body
            with self.subTest(code=code, mime=mime), self.assertRaises(ValueError):
                pages.verify(self.site)


if __name__ == "__main__":
    unittest.main()
