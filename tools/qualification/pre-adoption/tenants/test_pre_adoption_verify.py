#!/usr/bin/env python3
"""Unit tests for the bounded Tenants pre-adoption verifier (Story 23)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("tenants_pre_adoption_verify", HERE / "pre-adoption-verify.py")
MOD = importlib.util.module_from_spec(SPEC)
assert SPEC is not None and SPEC.loader is not None
SPEC.loader.exec_module(MOD)


class FakeResult:
    def __init__(self, returncode=0, stdout="", stderr=""):
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


class TenantsPreAdoptionVerifyTests(unittest.TestCase):
    def test_rejects_protected_owned_paths_and_unrelated_paths(self):
        for forbidden in (
            ".github/workflows/ci.yml",
            ".github/workflows/story-guards.yml",
            ".github/hexalith-ci.json",
            ".github/dependabot.yml",
            "references/Hexalith.Builds",
            ".gitmodules",
            ".claude/settings.json",
            "AGENTS.md",
            "CLAUDE.md",
            ".github/copilot-instructions.md",
            ".releaserc.json",
            "commitlint.config.mjs",
            "Directory.Build.props",
        ):
            with self.subTest(path=forbidden):
                with self.assertRaisesRegex(ValueError, "protected"):
                    MOD.require_preparation_paths([forbidden])

    def test_accepts_allowed_preparation_paths(self):
        MOD.require_preparation_paths([
            ".github/actions/after-integration-tests/action.yml",
            ".github/actions/authenticated-routes/action.yml",
            "references/Hexalith.EventStore",
            "package.json",
            "package-lock.json",
            "scripts/validate-story-gitlinks.py",
            "scripts/run-product-integration.py",
            "src/Hexalith.Tenants.Server/Aggregates/TenantAggregate.cs",
            "src/Hexalith.Tenants.Server/Aggregates/TenantFoldedSnapshotQualification.cs",
        ])

    def test_verify_preparation_history_catches_edit_and_revert_of_owned_file(self):
        with tempfile.TemporaryDirectory(prefix="tenants-pre-adopt-test-") as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            env = {
                "GIT_AUTHOR_NAME": "t",
                "GIT_AUTHOR_EMAIL": "t@example.com",
                "GIT_COMMITTER_NAME": "t",
                "GIT_COMMITTER_EMAIL": "t@example.com",
            }

            def run(*args):
                return subprocess.run(list(args), cwd=repo, env=env, text=True, capture_output=True, check=True)

            run("git", "init", "-b", "main")
            (repo / ".github/workflows").mkdir(parents=True)
            (repo / ".github/workflows/ci.yml").write_text("v1\n", encoding="utf-8")
            (repo / "docs").mkdir()
            (repo / "docs/deployment-readiness.md").write_text("v1\n", encoding="utf-8")
            run("git", "add", ".")
            run("git", "commit", "-m", "chore: base")
            base = run("git", "rev-parse", "HEAD").stdout.strip()

            (repo / ".github/workflows/ci.yml").write_text("tampered\n", encoding="utf-8")
            run("git", "commit", "-am", "chore: tamper owned workflow")
            (repo / ".github/workflows/ci.yml").write_text("v1\n", encoding="utf-8")
            (repo / "docs/deployment-readiness.md").write_text("v2\n", encoding="utf-8")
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

    def test_require_unadopted_fails_closed_on_auth_refusal_403_and_existing_adoption(self):
        def base_ok(args):
            if args == ["gh", "api", "user"]:
                return FakeResult(0, json.dumps({"login": "jpiquot"}))
            if args == ["gh", "api", "repos/Hexalith/Hexalith.CiCd"]:
                return FakeResult(0, json.dumps({"full_name": "Hexalith/Hexalith.CiCd", "default_branch": "main"}))
            if args == ["gh", "api", "repos/Hexalith/Hexalith.CiCd/git/ref/heads/main"]:
                return FakeResult(0, json.dumps({"ref": "refs/heads/main", "object": {"type": "commit", "sha": "a" * 40}}))
            return None

        def forbidden_command(args, **_kwargs):
            return base_ok(args) or FakeResult(
                1,
                json.dumps({"message": "Resource not accessible by integration", "status": "403"}),
                "gh: Resource not accessible by integration (HTTP 403)",
            )

        with self.assertRaisesRegex(ValueError, "Adoption absence is unverified"):
            MOD.require_unadopted(forbidden_command)

        def unauthorized_command(args, **_kwargs):
            return base_ok(args) or FakeResult(
                1,
                json.dumps({"message": "Bad credentials", "status": "401"}),
                "gh: Bad credentials (HTTP 401)",
            )

        with self.assertRaisesRegex(ValueError, "Adoption absence is unverified"):
            MOD.require_unadopted(unauthorized_command)

        def adopted_command(args, **_kwargs):
            if args[-1].endswith("/delivered/Hexalith.Tenants"):
                return FakeResult(0, json.dumps({"ref": "refs/heads/delivered/Hexalith.Tenants"}))
            return base_ok(args)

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

    def test_backend_receipt_retained_or_symlinked_refuses_provisioning(self):
        with tempfile.TemporaryDirectory(prefix="tenants-receipt-test-") as tmp:
            workspace = Path(tmp)
            MOD.verify_backend_receipt_absent(workspace)

            receipt = workspace / "tenants-catalog-active.json"
            receipt.write_text("{malformed", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Backend receipt retained"):
                MOD.verify_backend_receipt_absent(workspace)

            receipt.unlink()
            receipt.symlink_to(workspace / "missing-target")
            with self.assertRaisesRegex(ValueError, "Backend receipt retained"):
                MOD.verify_backend_receipt_absent(workspace)

    def test_main_rejects_bad_shas_bad_tag_and_report_inside_tmpdir(self):
        with tempfile.TemporaryDirectory(prefix="tenants-cli-test-") as tmp:
            tmp_path = Path(tmp)
            outside = tmp_path / "outside-report.json"
            inside = tmp_path / "scratch/inside-report.json"
            (tmp_path / "scratch").mkdir()

            exit_bad_sha = MOD.main([
                "--repo", str(tmp_path),
                "--base", "not-a-sha",
                "--head", "a" * 40,
                "--builds-tag", "v6.18.0",
                "--report", str(outside),
            ])
            self.assertEqual(exit_bad_sha, 1)
            self.assertIn("Exact lowercase 40-hex", json.loads(outside.read_text(encoding="utf-8"))["failure"])

            exit_bad_tag = MOD.main([
                "--repo", str(tmp_path),
                "--base", "a" * 40,
                "--head", "b" * 40,
                "--builds-tag", "v6.18.0-preview.1",
                "--report", str(outside),
            ])
            self.assertEqual(exit_bad_tag, 1)
            self.assertIn("exact stable Builds release tag", json.loads(outside.read_text(encoding="utf-8"))["failure"])

    def test_planned_configuration_fixture_preserves_tenants_contract(self):
        plan = json.loads((HERE / "fixtures/planned-configuration.json").read_text(encoding="utf-8"))
        self.assertEqual(plan["solution"], "Hexalith.Tenants.slnx")
        self.assertTrue(plan["dapr"])
        self.assertTrue(plan["aspire"])
        self.assertTrue(plan["browsers"])
        self.assertTrue(plan["prerequisites"]["tlsTrust"])
        self.assertTrue(plan["prerequisites"]["apt"])
        self.assertEqual(plan["npmWorkspaces"], ["tests/performance/tenant-audit"])
        self.assertEqual(
            plan["tests"]["integration"],
            [
                "tests/Hexalith.Tenants.AppHost.Tests/Hexalith.Tenants.AppHost.Tests.csproj",
                "tests/Hexalith.Tenants.Server.Tests/Hexalith.Tenants.Server.Tests.csproj",
            ],
        )
        self.assertEqual(
            plan["tests"]["exclude"]["tests/Hexalith.Tenants.IntegrationTests/Hexalith.Tenants.IntegrationTests.csproj"],
            "after-integration-tests",
        )
        coverage = plan["tests"]["reports"]["coverage"]
        self.assertEqual(coverage["minimumLine"], 80)
        self.assertEqual(coverage["lineComparison"], "greater-than")
        self.assertEqual(coverage["minimumBranch"], 100)
        self.assertEqual(len(coverage["lineScope"]), 4)
        self.assertEqual(len(coverage["branchTargets"]), 3)
        matrix_ids = [item["id"] for item in plan["jobs"]["authenticated-routes"]["matrix"]["include"]]
        self.assertEqual(matrix_ids, ["rest", "persisted", "anonymous-ui", "authenticated-ui", "catalog-owner"])


if __name__ == "__main__":
    unittest.main()
