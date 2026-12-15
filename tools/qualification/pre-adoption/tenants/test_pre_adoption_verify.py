#!/usr/bin/env python3
"""Unit tests for the bounded Tenants pre-adoption verifier (Story 23)."""

from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock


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
    def test_rejects_protected_owned_paths_legacy_deferred_paths_and_unrelated_paths(self):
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
            "package.json",
            "package-lock.json",
            "scripts/validate-story-gitlinks.py",
            "scripts/validate-changed-story-gitlinks.py",
            "tests/scripts/test_validate_changed_story_gitlinks.py",
        ):
            with self.subTest(path=forbidden):
                with self.assertRaisesRegex(ValueError, "protected"):
                    MOD.require_preparation_paths([forbidden])

    def test_accepts_allowed_preparation_paths(self):
        MOD.require_preparation_paths([
            ".github/actions/after-integration-tests/action.yml",
            ".github/actions/authenticated-routes/action.yml",
            "references/Hexalith.EventStore",
            "scripts/run-product-integration.py",
            "scripts/run-dapr-retry-qualification.py",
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

    def test_legacy_recovery_requires_reviewed_tree_and_unchanged_legacy_blobs(self):
        repository = Path("tenants")
        base = MOD.PREMATURE_TENANTS_MAIN
        head = "a" * 40
        reviewed_tree = "b" * 40
        reviewed_base = "c" * 40
        legacy_entries = {name: f"100644 blob {'d' * 40}\t{name}" for name in MOD.LEGACY_RESTORE_PATHS}
        calls = {
            ("show", "-s", "--format=%P", head): base,
            ("rev-parse", head + "^{tree}"): reviewed_tree,
            ("rev-parse", MOD.REVIEWED_TENANTS_HEAD + "^{tree}"): reviewed_tree,
            ("rev-parse", MOD.REVIEWED_TENANTS_HEAD + "^"): reviewed_base,
            ("merge-base", "--is-ancestor", reviewed_base, base): "",
        }
        for name, entry in legacy_entries.items():
            calls["ls-tree", reviewed_base, "--", name] = entry
            calls["ls-tree", base, "--", name] = ""
            calls["ls-tree", head, "--", name] = entry

        def git(_, *arguments):
            return calls[arguments]

        self.assertEqual(MOD.verified_legacy_restorations(git, repository, base, head), MOD.LEGACY_RESTORE_PATHS)
        self.assertFalse(MOD.verified_legacy_restorations(git, repository, "e" * 40, head))
        calls["rev-parse", head + "^{tree}"] = "f" * 40
        self.assertFalse(MOD.verified_legacy_restorations(git, repository, base, head))
        calls["rev-parse", head + "^{tree}"] = reviewed_tree
        calls["ls-tree", head, "--", "package-lock.json"] = "different entry"
        with self.assertRaisesRegex(ValueError, "byte-for-byte restoration"):
            MOD.verified_legacy_restorations(git, repository, base, head)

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

    def test_backend_receipt_retained_or_symlinked_refuses_provisioning_across_all_roots(self):
        with tempfile.TemporaryDirectory(prefix="tenants-receipt-test-") as tmp:
            root = Path(tmp)
            scratch = root / "scratch"
            runner_temp = root / "runner-temp"
            repo = root / "repo"
            for directory in (scratch, runner_temp, repo):
                directory.mkdir()

            MOD.verify_backend_receipt_absent(scratch, runner_temp, repo)

            for target_dir in (scratch, runner_temp, repo):
                receipt = target_dir / "tenants-catalog-active.json"
                receipt.write_text("{malformed", encoding="utf-8")
                with self.subTest(kind="file", root=target_dir.name):
                    with self.assertRaisesRegex(ValueError, "Backend receipt retained"):
                        MOD.verify_backend_receipt_absent(scratch, runner_temp, repo)
                receipt.unlink()

                receipt.symlink_to(target_dir / "missing-target")
                with self.subTest(kind="symlink", root=target_dir.name):
                    with self.assertRaisesRegex(ValueError, "Backend receipt retained"):
                        MOD.verify_backend_receipt_absent(scratch, runner_temp, repo)
                receipt.unlink()

    def test_main_rejects_bad_shas_bad_tag_and_report_inside_tmpdir_without_writing(self):
        with tempfile.TemporaryDirectory(prefix="tenants-cli-test-") as tmp:
            tmp_path = Path(tmp)
            scratch = tmp_path / "scratch"
            scratch.mkdir()
            outside = tmp_path / "outside-report.json"
            inside = scratch / "nested" / "inside-report.json"

            clean_env = {k: v for k, v in os.environ.items() if k not in ("GH_TOKEN", "GITHUB_TOKEN", "RUNNER_TEMP")}
            clean_env["TMPDIR"] = str(scratch)
            with mock.patch.dict(os.environ, clean_env, clear=True):
                exit_inside = MOD.main([
                    "--repo", str(tmp_path),
                    "--base", "a" * 40,
                    "--head", "b" * 40,
                    "--builds-tag", "v6.18.1",
                    "--report", str(inside),
                ])
                self.assertEqual(exit_inside, 1)
                self.assertFalse(inside.exists())
                self.assertFalse(inside.parent.exists())

                exit_bad_sha = MOD.main([
                    "--repo", str(tmp_path),
                    "--base", "not-a-sha",
                    "--head", "a" * 40,
                    "--builds-tag", "v6.18.1",
                    "--report", str(outside),
                ])
                self.assertEqual(exit_bad_sha, 1)
                self.assertIn("Exact lowercase 40-hex", json.loads(outside.read_text(encoding="utf-8"))["failure"])

                exit_bad_tag = MOD.main([
                    "--repo", str(tmp_path),
                    "--base", "a" * 40,
                    "--head", "b" * 40,
                    "--builds-tag", "v6.18.1-preview.1",
                    "--report", str(outside),
                ])
                self.assertEqual(exit_bad_tag, 1)
                self.assertIn("exact stable Builds release tag", json.loads(outside.read_text(encoding="utf-8"))["failure"])

                # Retained receipt in TMPDIR refuses before any git/GitHub provisioning runs.
                (scratch / "tenants-catalog-active.json").write_text("{stale", encoding="utf-8")
                exit_receipt = MOD.main([
                    "--repo", str(tmp_path),
                    "--base", "a" * 40,
                    "--head", "b" * 40,
                    "--builds-tag", "v6.18.1",
                    "--report", str(outside),
                ])
                self.assertEqual(exit_receipt, 1)
                self.assertIn("Backend receipt retained", json.loads(outside.read_text(encoding="utf-8"))["failure"])

    def test_verifier_inventories_nine_product_script_suites_four_branch_targets_and_five_packages(self):
        self.assertEqual(len(MOD.PRODUCT_SCRIPT_TEST_SUITES), 9)
        self.assertEqual(len(MOD.FOUR_ISOLATION_AUTH_TARGETS), 4)
        self.assertIn("src/Hexalith.Tenants.Server/Validators/ChangeUserRoleValidator.cs", MOD.FOUR_ISOLATION_AUTH_TARGETS)
        self.assertEqual(MOD.PACK_PACKAGES, ("Contracts", "Client", "Server", "Testing", "Aspire"))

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
