"""Prepare and verify the static site for Hexalith/FrontComposer. Never push or approve."""
import argparse
from hashlib import sha256
from http.client import HTTPSConnection
import json
from pathlib import Path
import re
import shutil
import subprocess

SOURCE = "Hexalith/Hexalith.FrontComposer"
TARGET = "Hexalith/FrontComposer"
BASE = "https://hexalith.github.io/FrontComposer/"
SLUG = "diagnostics/HFC1002"
ARTICLE = SLUG + ".html"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def api(path):
    return json.loads(subprocess.check_output(["gh", "api", "repos/" + path]))


def check_target(pages, environment, branches):
    require(pages.get("html_url") == BASE and pages.get("build_type") == "legacy"
            and pages.get("source") == {"branch": "main", "path": "/"}
            and pages.get("public") is True and pages.get("https_enforced") is True
            and pages["cname"] is None, "Unexpected Pages origin or publishing source")
    reviewers = [item["reviewer"]["login"] for rule in environment["protection_rules"]
                 if rule["type"] == "required_reviewers" for item in rule["reviewers"]]
    require(environment["can_admins_bypass"] is False and reviewers == ["jpiquot"]
            and environment["deployment_branch_policy"]["custom_branch_policies"] is True
            and branches["total_count"] == 1
            and [(b["type"], b["name"]) for b in branches["branch_policies"]] == [("branch", "main")],
            "Expected main-only github-pages with mandatory owner review")


def check_ci(run, revision):
    require(re.fullmatch("[0-9a-f]{40}", revision)
            and run["head_sha"] == revision and run["head_branch"] == "main"
            and run["repository"]["full_name"] == run["head_repository"]["full_name"] == SOURCE
            and run["path"] == ".github/workflows/ci.yml" and run["event"] == "push"
            and run["status"] == "completed" and run["conclusion"] == "success",
            "Expected successful FrontComposer main push CI for the exact checkout")


def check_article(data):
    html = data.decode("utf-8")
    require("<title>Unsupported field type" in html
            and f'href="{BASE}{SLUG}">HFC1002</a>' in html, "Wrong title or canonical link")
    fix = html.partition(">How To Fix</h2>")[2].partition("<h2")[0]
    require("custom renderer" in fix.partition("supported projection property type")[2],
            "Missing or out-of-order HFC1002 remedies")
    return sha256(data).hexdigest()


def export_site(site, output):
    require(not site.is_symlink() and not (site / SLUG).exists(), "Ambiguous extensionless route")
    files = []
    for path in site.rglob("*"):
        require(not path.is_symlink() and not path.name.startswith("."), f"Unsafe entry {path}")
        if path.is_dir() or path.name == "manifest.json" or path.suffix == ".map":
            continue
        require(path.is_file() and path.suffix in {
            ".html", ".json", ".yml", ".css", ".js", ".svg", ".ico", ".woff", ".woff2"
        }, f"Unexpected DocFX output {path}")
        files.append(path)
    for name in ("index.html", ARTICLE, "public/docfx.min.css", "public/docfx.min.js"):
        require(site / name in files, f"Missing {name}")
    digest = check_article((site / ARTICLE).read_bytes())
    output.mkdir()
    for path in files:
        dest = output / path.relative_to(site)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, dest)
    (output / ".nojekyll").touch()
    return digest


def prepare(root, run_id, output):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=root, text=True).strip()

    revision = git("rev-parse", "HEAD")
    run = api(f"{SOURCE}/actions/runs/{run_id}")
    check_ci(run, revision)
    env = TARGET + "/environments/github-pages"
    check_target(api(TARGET + "/pages"), api(env), api(env + "/deployment-branch-policies"))
    require(not git("status", "--porcelain", "--ignored", "--ignore-submodules=none"),
            "Build from a fresh checkout")
    builds = git("rev-parse", "HEAD:references/Hexalith.Builds")
    require(git("-C", "references/Hexalith.Builds", "rev-parse", "HEAD") == builds,
            "Initialize the pinned Builds submodule")
    subprocess.run(["pwsh", "-NoProfile", "./eng/validate-docs.ps1"], cwd=root, check=True)
    require(git("rev-parse", "HEAD") == revision and not git("status", "--porcelain"),
            "Source changed during validation")
    digest = export_site(root / "docs/_site", output)
    print(f"Source {revision}, Builds {builds}, CI {run['html_url']}/attempts/{run['run_attempt']}")
    print(f"HFC1002 SHA-256 {digest}")


def verify(site):
    expected = check_article((site / ARTICLE).read_bytes())
    conn = HTTPSConnection("hexalith.github.io", timeout=30)
    try:
        conn.request("GET", "/FrontComposer/" + SLUG)
        response = conn.getresponse()
        require(response.status == 200 and response.headers.get_content_type() == "text/html",
                f"Expected direct HTML 200, got {response.status} {response.getheader('Content-Type')}")
        require(check_article(response.read()) == expected, "Live article differs from the artifact")
        print(f"GET {BASE}{SLUG} HTTP 200 text/html SHA-256 {expected}")
    finally:
        conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("prepare")
    build.add_argument("checkout", type=Path)
    build.add_argument("run_id", type=int)
    build.add_argument("output", type=Path)
    commands.add_parser("verify").add_argument("site", type=Path)
    args = parser.parse_args()
    if args.command == "prepare":
        prepare(args.checkout, args.run_id, args.output)
    else:
        verify(args.site)
