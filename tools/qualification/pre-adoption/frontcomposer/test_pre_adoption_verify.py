#!/usr/bin/env python3
"""Unit tests for the bounded FrontComposer pre-adoption verifier."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("frontcomposer_pre_adoption_verify", HERE / "pre-adoption-verify.py")
MOD = importlib.util.module_from_spec(SPEC)
assert SPEC is not None and SPEC.loader is not None
SPEC.loader.exec_module(MOD)


class FakeResult:
    def __init__(self, returncode=0, stdout="", stderr=""):
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


class FrontComposerPreAdoptionVerifyTests(unittest.TestCase):
    def test_rejects_protected_owned_paths(self):
        with self.assertRaisesRegex(ValueError, "protected paths"):
            MOD.require_preparation_paths([".github/workflows/ci.yml"])
        with self.assertRaisesRegex(ValueError, "protected paths"):
            MOD.require_preparation_paths([".github/hexalith-ci.json"])
        with self.assertRaisesRegex(ValueError, "protected paths"):
            MOD.require_preparation_paths(["references/Hexalith.Builds"])
        with self.assertRaisesRegex(ValueError, "protected paths"):
            MOD.require_preparation_paths(["package.json"])

    def test_accepts_allowed_preparation_paths(self):
        MOD.require_preparation_paths([
            ".github/actions/after-unit-tests/action.yml",
            "scripts/ci-product-checks.py",
            "tests/Hexalith.FrontComposer.Shell.Tests/Governance/CiGovernanceTests.cs",
        ])

    def test_verify_preparation_history_catches_edit_and_revert_of_protected_file(self):
        with tempfile.TemporaryDirectory(prefix="fc-pre-adopt-test-") as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
                   "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}

            def run(*args):
                return subprocess.run(list(args), cwd=repo, env=env, text=True, capture_output=True, check=True)

            run("git", "init", "-b", "main")
            (repo / ".github/workflows").mkdir(parents=True)
            (repo / ".github/workflows/ci.yml").write_text("v1\n", encoding="utf-8")
            (repo / "docs").mkdir()
            (repo / "docs/ci.md").write_text("v1\n", encoding="utf-8")
            run("git", "add", ".")
            run("git", "commit", "-m", "chore: base")
            base = run("git", "rev-parse", "HEAD").stdout.strip()

            (repo / ".github/workflows/ci.yml").write_text("tampered\n", encoding="utf-8")
            run("git", "commit", "-am", "chore: tamper owned workflow")
            (repo / ".github/workflows/ci.yml").write_text("v1\n", encoding="utf-8")
            (repo / "docs/ci.md").write_text("v2\n", encoding="utf-8")
            run("git", "commit", "-am", "docs: revert owned workflow")
            head = run("git", "rev-parse", "HEAD").stdout.strip()

            def git_helper(repository, *arguments, **_kwargs):
                return MOD.git_read(
                    lambda cmd, cwd, **_kw: subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, check=True),
                    repository,
                    *arguments,
                )

            with self.assertRaisesRegex(ValueError, r"\.github/workflows/ci\.yml"):
                MOD.verify_preparation_history(git_helper, repo, base, head)

    def test_require_unadopted_fails_closed_on_auth_error_or_existing_adoption(self):
        def auth_error_command(args, **_kwargs):
            if args == ["gh", "api", "user"]:
                return FakeResult(0, json.dumps({"login": "jpiquot"}))
            if args == ["gh", "api", "repos/Hexalith/Hexalith.CiCd"]:
                return FakeResult(0, json.dumps({"full_name": "Hexalith/Hexalith.CiCd", "default_branch": "main"}))
            if args == ["gh", "api", "repos/Hexalith/Hexalith.CiCd/git/ref/heads/main"]:
                return FakeResult(0, json.dumps({"ref": "refs/heads/main", "object": {"type": "commit", "sha": "a" * 40}}))
            return FakeResult(1, json.dumps({"message": "Bad credentials", "status": "401"}), "gh: Bad credentials (HTTP 401)")

        with self.assertRaisesRegex(ValueError, "Adoption absence is unverified"):
            MOD.require_unadopted(auth_error_command)

        def adopted_command(args, **_kwargs):
            if args[-1].endswith("/delivered/Hexalith.FrontComposer"):
                return FakeResult(0, json.dumps({"ref": "refs/heads/delivered/Hexalith.FrontComposer"}))
            return auth_error_command(args)

        with self.assertRaisesRegex(ValueError, "Accepted adoption exists"):
            MOD.require_unadopted(adopted_command)

    def test_require_unadopted_accepts_verified_404(self):
        def unadopted_command(args, **_kwargs):
            if args == ["gh", "api", "user"]:
                return FakeResult(0, json.dumps({"login": "jpiquot"}))
            if args == ["gh", "api", "repos/Hexalith/Hexalith.CiCd"]:
                return FakeResult(0, json.dumps({"full_name": "Hexalith/Hexalith.CiCd", "default_branch": "main"}))
            if args == ["gh", "api", "repos/Hexalith/Hexalith.CiCd/git/ref/heads/main"]:
                return FakeResult(0, json.dumps({"ref": "refs/heads/main", "object": {"type": "commit", "sha": "b" * 40}}))
            return FakeResult(
                1,
                json.dumps({
                    "message": "Not Found",
                    "status": "404",
                    "documentation_url": "https://docs.github.com/rest/git/refs#get-a-reference",
                }),
                "gh: Not Found (HTTP 404)",
            )

        MOD.require_unadopted(unadopted_command)

    def test_planned_configuration_fixture_has_valid_structure(self):
        plan = json.loads((HERE / "fixtures/planned-configuration.json").read_text(encoding="utf-8"))
        self.assertEqual(plan["solution"], "eng/Hexalith.FrontComposer.CI.slnx")
        self.assertEqual(plan["additionalSdkVersion"], "10.0.404")
        self.assertTrue(plan["dapr"])
        self.assertTrue(plan["aspire"])
        self.assertTrue(plan["dotnetTools"])
        self.assertEqual(plan["npmWorkspaces"], ["tests/e2e"])
        self.assertFalse(plan["registry"])
        self.assertIn("references/Hexalith.EventStore", plan["submodules"])
        self.assertIn("references/Hexalith.Tenants", plan["submodules"])
        self.assertEqual(
            plan["tests"]["exclude"]["tests/Hexalith.FrontComposer.Shell.Tests.Bench/Hexalith.FrontComposer.Shell.Tests.Bench.csproj"],
            "nightly",
        )


if __name__ == "__main__":
    unittest.main()
