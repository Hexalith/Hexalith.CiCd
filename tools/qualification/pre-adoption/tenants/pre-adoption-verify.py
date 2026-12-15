#!/usr/bin/env python3
"""Bounded Tenants-only pre-adoption preparation verifier (Story 23).

Run under run-with-temp on exact committed preparation inputs. Never pushes,
edits a source checkout, initializes nested submodules, or adds a mode to
check.py. The exception expires immediately at adoption.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
MODULE = "Hexalith.Tenants"
CI_PROFILE = "/home/administrator/.config/gh-cicd-agent"
MODULE_TOKEN_FILE = Path("/home/administrator/.config/gh-module-agent/token")
PREPARATION_PATHS = frozenset({
    ".github/actions/after-integration-tests/action.yml",
    ".github/actions/after-unit-tests/action.yml",
    ".github/actions/authenticated-routes/action.yml",
    ".github/actions/nightly/action.yml",
    "docs/deployment-readiness.md",
    "references/Hexalith.EventStore",
    "scripts/run-dapr-retry-qualification.py",
    "scripts/run-product-integration.py",
    "scripts/tests/test_product_integration.py",
    "src/Hexalith.Tenants.AppHost/Program.cs",
    "src/Hexalith.Tenants.Server/Aggregates/TenantAggregate.cs",
    "src/Hexalith.Tenants.Server/Aggregates/TenantFoldedSnapshotQualification.cs",
    "src/Hexalith.Tenants.Server/Aggregates/TenantState.cs",
    "src/Hexalith.Tenants.Server/Hexalith.Tenants.Server.csproj",
    "src/Hexalith.Tenants/Configuration/TenantFoldedSnapshotServiceCollectionExtensions.cs",
    "src/Hexalith.Tenants/Program.cs",
    "tests/Hexalith.Tenants.AppHost.Tests/FoldedSnapshotEnrollmentTests.cs",
    "tests/Hexalith.Tenants.IntegrationTests/Fixtures/SnapshotPerformanceProgress.cs",
    "tests/Hexalith.Tenants.IntegrationTests/Fixtures/TenantsDaprTestFixture.cs",
    "tests/Hexalith.Tenants.IntegrationTests/SnapshotPerformanceTests.cs",
    "tests/Hexalith.Tenants.Server.Tests/Aggregates/TenantFoldedSnapshotQualificationTests.cs",
})
# Restore only the five legacy inputs deleted by the premature publication.
# The recovery must reproduce the complete independently reviewed product tree.
PREMATURE_TENANTS_MAIN = "e5af8467069640b47e55295145453be38c8e55fb"
REVIEWED_TENANTS_HEAD = "7d5d5e9f04f2dd5f9323e654de2e94d5a0522d81"
LEGACY_RESTORE_PATHS = frozenset({
    "package.json",
    "package-lock.json",
    "scripts/validate-story-gitlinks.py",
    "scripts/validate-changed-story-gitlinks.py",
    "tests/scripts/test_validate_changed_story_gitlinks.py",
})


def verified_legacy_restorations(git, repository, base, head):
    if base != PREMATURE_TENANTS_MAIN:
        return frozenset()
    if git(repository, "show", "-s", "--format=%P", head) != base:
        return frozenset()
    if git(repository, "rev-parse", head + "^{tree}") != git(
        repository, "rev-parse", REVIEWED_TENANTS_HEAD + "^{tree}",
    ):
        return frozenset()
    original_base = git(repository, "rev-parse", REVIEWED_TENANTS_HEAD + "^")
    git(repository, "merge-base", "--is-ancestor", original_base, base)
    for name in sorted(LEGACY_RESTORE_PATHS):
        original = git(repository, "ls-tree", original_base, "--", name)
        if (not original or git(repository, "ls-tree", base, "--", name)
                or git(repository, "ls-tree", head, "--", name) != original):
            raise ValueError("Legacy recovery path is not a byte-for-byte restoration: " + name)
    return LEGACY_RESTORE_PATHS


OWNED_PROTECTED_PREFIXES = (
    ".github/workflows/",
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
)
PRODUCT_SCRIPT_TEST_SUITES = (
    "tests/scripts/test_bootstrap_handoff.py",
    "tests/scripts/test_catalog_artifact_guards.py",
    "tests/scripts/test_catalog_package_consumer.py",
    "tests/scripts/test_create_synthetic_tenant.py",
    "tests/scripts/test_dapr_read_policy_evidence.py",
    "tests/scripts/test_eventstore_cohort_compilation.py",
    "tests/scripts/test_hosted_package_profile.py",
    "tests/scripts/test_release_validation_context.py",
    "tests/scripts/test_tenant_audit_source_provenance.py",
)
FOUR_ISOLATION_AUTH_TARGETS = (
    "src/Hexalith.Tenants.Server/Aggregates/TenantAggregate.cs",
    "src/Hexalith.Tenants.Server/Aggregates/GlobalAdministratorsAggregate.cs",
    "src/Hexalith.Tenants.Server/Validators/ChangeUserRoleValidator.cs",
    "src/Hexalith.Tenants.Server/Projections/TenantAuditOwnership.cs",
)
PACK_PACKAGES = ("Contracts", "Client", "Server", "Testing", "Aspire")
SHA = re.compile(r"[0-9a-f]{40}")
EXPECTED_CI_ACCOUNT = {"login": "jpiquot"}
MAIN_FETCH_REFSPEC = "+refs/heads/main:refs/remotes/origin/main"
DIRECT_DEPENDENCIES = (
    "Hexalith.AI.Tools",
    "Hexalith.Builds",
    "Hexalith.CiCd",
    "Hexalith.Commons",
    "Hexalith.EventStore",
    "Hexalith.FrontComposer",
    "Hexalith.McpCli",
    "Hexalith.Memories",
    "Hexalith.Platform",
    "Hexalith.PolymorphicSerializations",
)


def git_read(command, repository, *arguments, **authentication):
    # Never strip path whitespace from NUL-delimited history output.
    return command(
        ["git", "-c", "submodule.recurse=false", *arguments],
        repository,
        **authentication,
    ).stdout.rstrip("\n")


def require_preparation_paths(paths):
    for name in paths:
        for protected_prefix in OWNED_PROTECTED_PREFIXES:
            if name == protected_prefix or (protected_prefix.endswith("/") and name.startswith(protected_prefix)):
                raise ValueError("Preparation changed protected owned path: " + name)
    protected = sorted(set(paths) - PREPARATION_PATHS)
    if protected:
        raise ValueError("Preparation changed protected paths: " + ", ".join(protected))


def verify_preparation_history(git, repository, base, head, *, restorations=frozenset()):
    edges = []
    for row in git(repository, "rev-list", "--reverse", "--parents", base + ".." + head).splitlines():
        commit, *parents = row.split()
        if not parents:
            raise ValueError("Preparation history contains a parentless introduced commit")
        for parent in parents:
            changed = [name for name in git(repository, "diff", "--name-only", "-z", parent, commit).split("\0") if name]
            if parent == base and commit == head:
                require_preparation_paths(set(changed) - restorations)
            else:
                require_preparation_paths(changed)
            edges.append({"parent": parent, "commit": commit, "changed_paths": changed})
    return edges


def refresh_module_main(git, repository):
    git(repository, "fetch", "--no-recurse-submodules", "origin", MAIN_FETCH_REFSPEC, module_auth=True)
    return git(repository, "rev-parse", "origin/main")


def require_unadopted(command):
    account = json.loads(command(["gh", "api", "user"], profile=CI_PROFILE).stdout)
    if {key: account.get(key) for key in EXPECTED_CI_ACCOUNT} != EXPECTED_CI_ACCOUNT:
        raise ValueError("Intended CiCd-agent account is unverified")
    repository = json.loads(command(["gh", "api", "repos/Hexalith/Hexalith.CiCd"], profile=CI_PROFILE).stdout)
    if repository.get("full_name") != "Hexalith/Hexalith.CiCd" or repository.get("default_branch") != "main":
        raise ValueError("Known CiCd repository access is unverified")
    known = json.loads(command(["gh", "api", "repos/Hexalith/Hexalith.CiCd/git/ref/heads/main"], profile=CI_PROFILE).stdout)
    if (known.get("ref") != "refs/heads/main"
            or known.get("object", {}).get("type") != "commit"
            or not SHA.fullmatch(known.get("object", {}).get("sha", ""))):
        raise ValueError("Known CiCd main access is unverified")
    result = command(
        ["gh", "api", "repos/Hexalith/Hexalith.CiCd/git/ref/heads/delivered/" + MODULE],
        profile=CI_PROFILE,
        check=False,
    )
    if result.returncode == 0:
        raise ValueError("Accepted adoption exists; this exception has expired. Run the normal module check.py")
    try:
        missing = json.loads(result.stdout)
    except ValueError:
        missing = {}
    if (missing.get("message") != "Not Found"
            or missing.get("status") != "404"
            or missing.get("documentation_url") != "https://docs.github.com/rest/git/refs#get-a-reference"
            or result.stderr.strip() != "gh: Not Found (HTTP 404)"):
        raise ValueError("Adoption absence is unverified; authentication and other failures never establish absence")


def verify_backend_receipt_absent(*roots: Path) -> None:
    """Refuse private material provisioning if a stale, malformed, or symlinked receipt exists."""
    seen: set[Path] = set()
    for root in roots:
        resolved = root.resolve()
        if resolved in seen:
            continue
        seen.add(resolved)
        receipt = resolved / "tenants-catalog-active.json"
        if receipt.exists() or receipt.is_symlink():
            raise ValueError(f"Backend receipt retained in {resolved}; refusing private material provisioning")


def preparation_stage_configuration(plan, builds_tag):
    configuration = deepcopy(plan)
    configuration.update(schema="hexalith.ci.v1", buildsTag=builds_tag)
    return configuration, {
        "scope": "Tenants-only pre-adoption local verification; not an adoption configuration",
    }


def resolve_reference_repository(name: str, references_root: Path, builds_repo: Path) -> Path:
    if name == "Hexalith.Builds":
        return builds_repo
    if name == "Hexalith.CiCd":
        return ROOT
    return references_root / name


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True, help="Path to clean committed Tenants worktree.")
    parser.add_argument("--base", required=True, help="Exact 40-hex base commit on Tenants origin/main.")
    parser.add_argument("--head", required=True, help="Exact 40-hex candidate commit in --repo.")
    parser.add_argument("--builds-repo", type=Path, default=ROOT / "references/Hexalith.Builds",
                        help="Path to local Hexalith.Builds repository containing --builds-tag.")
    parser.add_argument("--builds-tag", required=True, help="Exact stable released Builds tag (e.g. v6.18.1).")
    parser.add_argument("--builds-sha", default=None, help="Optional exact 40-hex Builds commit to assert against --builds-tag.")
    parser.add_argument("--references-root", type=Path, default=None,
                        help="Directory containing initialized direct Hexalith.* repositories (defaults to --builds-repo parent).")
    parser.add_argument("--report", type=Path, required=True, help="Durable compact receipt path outside TMPDIR.")
    args = parser.parse_args(argv)

    report = {
        "approval": "Story 23 Tenants pre-adoption verification substitute (human decision 2026-11-16)",
        "module": MODULE,
        "base": args.base,
        "head": args.head,
        "builds_tag": args.builds_tag,
        "builds_sha": args.builds_sha,
        "result": "failed",
        "started_at": datetime.now(timezone.utc).isoformat(),
        "push_performed": False,
        "nested_submodule_initialization": False,
        "operations": [],
    }
    args.report = args.report.resolve()
    report_writable = False

    def save():
        if not report_writable:
            return
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    def command(arguments, cwd=ROOT, *, profile=None, module_auth=False, check=True, timeout=180):
        environment = os.environ.copy()
        token = ""
        if profile:
            environment["GH_CONFIG_DIR"] = profile
        if module_auth:
            token = MODULE_TOKEN_FILE.read_text(encoding="utf-8").strip()
            if not token:
                raise ValueError("The established module-agent token is unavailable")
            for key in ("GITHUB_TOKEN", "GH_DEBUG", "GIT_CURL_VERBOSE", "GIT_TRACE", "GIT_TRACE_CURL", "GIT_TRACE_PACKET"):
                environment.pop(key, None)
            environment["GH_TOKEN"] = token
        result = subprocess.run(
            list(map(str, arguments)),
            cwd=cwd,
            env=environment,
            text=True,
            capture_output=True,
            timeout=timeout,
        )
        if token:
            result.stdout = result.stdout.replace(token, "<redacted-module-token>")
            result.stderr = result.stderr.replace(token, "<redacted-module-token>")
        report["operations"].append({
            "command": list(map(str, arguments)),
            "cwd": str(cwd),
            "profile": profile,
            "module_agent_process_token": module_auth,
            "exit": result.returncode,
            "stdout_sha256": hashlib.sha256(result.stdout.encode("utf-8")).hexdigest(),
            "stderr_sha256": hashlib.sha256(result.stderr.encode("utf-8")).hexdigest(),
            "stderr_tail": result.stderr.strip().splitlines()[-1] if result.stderr.strip() else "",
        })
        save()
        if check and result.returncode:
            raise RuntimeError(f"{arguments[0]} exited {result.returncode}: {result.stderr.strip()}")
        return result

    def git(repository, *arguments, profile=None, module_auth=False):
        return git_read(command, repository, *arguments, profile=profile, module_auth=module_auth)

    def require(value, message):
        if not value:
            raise ValueError(message)

    def fresh():
        require_unadopted(command)
        require(refresh_module_main(git, args.repo) == args.base,
                "Tenants origin/main advanced; rebase product changes from fresh main")
        require(git(args.repo, "rev-parse", "HEAD") == args.head, "Tenants HEAD changed")
        require(not git(args.repo, "status", "--porcelain", "--ignore-submodules=all"),
                "Commit every preparation input before verifying")

    def export(repository, revision, destination):
        destination.mkdir(parents=True)
        archive = destination.parent / (destination.name + ".tar")
        with archive.open("wb") as output:
            subprocess.run(
                ["git", "-c", "submodule.recurse=false", "archive", revision],
                cwd=repository,
                stdout=output,
                check=True,
            )
        with tarfile.open(archive) as payload:
            payload.extractall(destination, filter="data")
        archive.unlink()

    try:
        # Validate TMPDIR and report location BEFORE creating directories or writing any report.
        require("TMPDIR" in os.environ and bool(os.environ["TMPDIR"]),
                "Run under run-with-temp so private TMPDIR is supplied")
        scratch = Path(os.environ["TMPDIR"]).resolve()
        require(not args.report.is_relative_to(scratch), "Save the report outside disposable TMPDIR")
        report_writable = True

        require(SHA.fullmatch(args.base) is not None and SHA.fullmatch(args.head) is not None,
                "Exact lowercase 40-hex base and head commit identities are required")
        if args.builds_sha is not None:
            require(SHA.fullmatch(args.builds_sha) is not None, "Exact lowercase 40-hex builds_sha is required")
        require(re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", args.builds_tag) is not None,
                "An exact stable Builds release tag is required")
        require(not any(key in os.environ for key in ("GH_TOKEN", "GITHUB_TOKEN")),
                "Remove inherited token overrides; use the designated profiles")

        args.repo = args.repo.resolve()
        args.builds_repo = args.builds_repo.resolve()
        references_root = (args.references_root or args.builds_repo.parent).resolve()

        # Refuse provisioning before workspace creation if a stale/symlinked backend receipt exists.
        receipt_roots = [scratch, args.repo]
        runner_temp = os.environ.get("RUNNER_TEMP", "").strip()
        if runner_temp:
            receipt_roots.append(Path(runner_temp).resolve())
        verify_backend_receipt_absent(*receipt_roots)

        require(git(args.repo, "rev-parse", "HEAD") == args.head, "Tenants HEAD differs from candidate")
        require(not git(args.repo, "status", "--porcelain", "--ignore-submodules=all"),
                "Commit every preparation input before verifying")
        require(git(args.repo, "rev-parse", "--is-shallow-repository") == "false",
                "Full module history is required")
        require(
            git(args.repo, "config", "--get", "remote.origin.url").removesuffix(".git")
            in ("https://github.com/Hexalith/Hexalith.Tenants", "git@github.com:Hexalith/Hexalith.Tenants"),
            "Wrong module origin",
        )
        git(args.repo, "merge-base", "--is-ancestor", args.base, args.head)
        fresh()

        release = json.loads(
            command(["gh", "api", "repos/Hexalith/Hexalith.Builds/releases/tags/" + args.builds_tag], profile=CI_PROFILE).stdout
        )
        require(
            release.get("tag_name") == args.builds_tag
            and release.get("draft") is False
            and release.get("immutable") is True
            and release.get("prerelease") is False
            and release.get("author", {}).get("login") == "github-actions[bot]",
            "Builds release must be published, immutable, stable and authored by github-actions[bot]",
        )
        git(args.builds_repo, "fetch", "--no-recurse-submodules", "origin", "tag", args.builds_tag, profile=CI_PROFILE)
        peeled_builds_sha = git(args.builds_repo, "rev-parse", args.builds_tag + "^{commit}")
        if args.builds_sha is not None:
            require(peeled_builds_sha == args.builds_sha, "Builds tag/source identity mismatch")
        builds_sha = peeled_builds_sha
        report["builds_sha"] = builds_sha
        git(args.builds_repo, "fetch", "--no-recurse-submodules", "origin", MAIN_FETCH_REFSPEC, profile=CI_PROFILE)
        git(args.builds_repo, "merge-base", "--is-ancestor", builds_sha, "origin/main")

        workspace = scratch / "tenants-preparation"
        workspace.mkdir()
        trusted = workspace / "shared-builds"
        export(args.builds_repo, builds_sha, trusted)

        sys.path.insert(0, str(trusted / "Github/lib"))
        import audit_lint
        import ci_pipeline
        import ci_reports
        import expected_state
        import guard_actions
        import guard_commitlint
        from guard_tools import Tools

        source = expected_state.Git(args.repo)
        before, candidate = (expected_state.tree_snapshot(source, sha) for sha in (args.base, args.head))
        report["base_tree"] = git(args.repo, "rev-parse", args.base + "^{tree}")
        report["head_tree"] = git(args.repo, "rev-parse", args.head + "^{tree}")
        require(".github/hexalith-ci.json" not in before.items and ".github/hexalith-ci.json" not in candidate.items,
                "An adopted CI configuration is present; use normal check.py")
        changed = sorted(path for path in before.items.keys() | candidate.items.keys()
                         if before.items.get(path) != candidate.items.get(path))
        require(bool(changed), "The preparation candidate has no product changes")
        restorations = verified_legacy_restorations(git, args.repo, args.base, args.head)
        require_preparation_paths(set(changed) - restorations)
        report["preparation_history_edges"] = verify_preparation_history(
            git, args.repo, args.base, args.head, restorations=restorations,
        )
        if restorations:
            report["verified_legacy_restorations"] = sorted(restorations)
            report["reviewed_recovery_tree_source"] = REVIEWED_TENANTS_HEAD

        unchanged_hasher = hashlib.sha256()
        unchanged_count = 0
        owned_records = []
        gitlinks = {}
        for path in sorted((before.items.keys() | candidate.items.keys()) - set(changed)):
            old, new = before.items.get(path), candidate.items.get(path)
            require(old == new and old is not None, "Unchanged tree identity differs: " + path)
            entry_sha = ""
            if old.mode != "160000":
                old_bytes = before.read(path)
                new_bytes = candidate.read(path)
                require(old_bytes == new_bytes, "Unchanged bytes differ: " + path)
                entry_sha = hashlib.sha256(old_bytes).hexdigest()
            else:
                gitlinks[path] = old.oid
            unchanged_hasher.update(f"{path}\0{old.mode}\0{old.oid}\0{entry_sha}\n".encode("utf-8"))
            unchanged_count += 1
            if any(path == p or (p.endswith("/") and path.startswith(p)) for p in OWNED_PROTECTED_PREFIXES):
                owned_records.append({"path": path, "mode": old.mode, "oid": old.oid, "sha256": entry_sha})
        for path in changed:
            item = candidate.items.get(path)
            if item is not None and item.mode == "160000":
                gitlinks[path] = item.oid
        report.update(
            changed_paths=changed,
            unchanged_entry_count=unchanged_count,
            unchanged_inventory_sha256=unchanged_hasher.hexdigest(),
            owned_preserved_records=owned_records,
            candidate_gitlinks=dict(sorted(gitlinks.items())),
        )
        save()

        audit_lint.lint(candidate)
        tool_directory = workspace / "policy-tools"
        tool_directory.mkdir()
        tools = Tools(tool_directory)
        guard_actions.lint(candidate, tools)
        guard_commitlint.lint(
            source,
            tools,
            event_name="push",
            event={},
            frozen_head=args.head,
            commit_range=(args.base, args.head),
        )
        lock_source = candidate if "package-lock.json" in restorations else before
        lock = json.loads(lock_source.read("package-lock.json"))
        for package in ("@commitlint/cli", "@commitlint/config-conventional"):
            require(
                lock["packages"]["node_modules/" + package]["version"] == "21.2.4",
                "The owning legacy commitlint version differs from the shared integrity-locked CLI",
            )
        owning_policy = tool_directory / "tenants.commitlint.config.mjs"
        owning_policy.write_bytes(before.read("commitlint.config.mjs"))
        for sha in git(args.repo, "rev-list", "--reverse", args.base + ".." + args.head).splitlines():
            checked = subprocess.run(
                ["node", str(tool_directory / "node_modules/@commitlint/cli/cli.js"),
                 "--config", str(owning_policy), "--color=false"],
                cwd=tool_directory,
                env=tools.environment,
                input=guard_commitlint.message(source, sha),
                text=True,
                capture_output=True,
                timeout=120,
            )
            require(checked.returncode == 0, "Owning commitlint policy failed: " + checked.stdout + checked.stderr)
        report["policy_and_commit_validation"] = "passed"
        save()

        module = workspace / MODULE
        command(["git", "-c", "submodule.recurse=false", "clone", "--shared", "--no-checkout",
                 "--no-recurse-submodules", args.repo, module])
        git(module, "checkout", "--detach", args.head)
        git(module, "remote", "set-url", "origin", git(args.repo, "config", "--get", "remote.origin.url"))

        plan = json.loads((HERE / "fixtures/planned-configuration.json").read_text(encoding="utf-8"))
        configuration, projection = preparation_stage_configuration(plan, args.builds_tag)
        ci_pipeline.validate_config(configuration, repository="Hexalith/" + MODULE)
        report["preparation_stage_projection"] = {
            **projection,
            "trusted_builds_tag": args.builds_tag,
            "trusted_builds_sha": builds_sha,
            "solution": configuration["solution"],
        }
        save()

        for name in DIRECT_DEPENDENCIES:
            path = "references/" + name
            require(path in candidate.items and candidate.items[path].mode == "160000",
                    "Required direct product dependency is absent: " + name)
            repository = resolve_reference_repository(name, references_root, args.builds_repo)
            require(git(repository, "rev-parse", "--show-toplevel") == str(repository),
                    "Required direct repository is uninitialized: " + name)
            origin = git(repository, "config", "--get", "remote.origin.url")
            require(
                origin.removesuffix(".git") in ("https://github.com/Hexalith/" + name, "git@github.com:Hexalith/" + name),
                "Required direct repository origin differs: " + name,
            )
            actual_gitlink = candidate.items[path].oid
            revision = builds_sha if name == "Hexalith.Builds" else actual_gitlink
            if name == "Hexalith.Builds":
                report["builds_product_preview"] = {
                    "source_candidate_gitlink": actual_gitlink,
                    "selected_release_tag": args.builds_tag,
                    "selected_release_sha": builds_sha,
                    "disposable_export_revision": revision,
                    "source_gitlink_unchanged": True,
                }
                save()
            git(repository, "cat-file", "-e", revision + "^{commit}")
            destination = module / path
            if destination.is_dir():
                destination.rmdir()
            command(["git", "-c", "submodule.recurse=false", "clone", "--shared", "--no-checkout",
                     "--no-recurse-submodules", repository, destination])
            git(destination, "checkout", "--detach", revision)
            git(destination, "remote", "set-url", "origin", origin)
            require(not git(destination, "status", "--porcelain=v1", "--untracked-files=all"),
                    "Disposable direct repository is dirty: " + name)

        os.environ.update(
            DOTNET_CLI_HOME=str(workspace / "dotnet-cli-home"),
            NUGET_PACKAGES=str(workspace / "nuget-packages"),
            NUGET_HTTP_CACHE_PATH=str(workspace / "nuget-http-cache"),
            NUGET_PLUGINS_CACHE_PATH=str(workspace / "nuget-plugins-cache"),
            DiffEngine_Disabled="true",
        )
        report["private_nuget_caches"] = True
        save()

        prepared = ci_pipeline.PreparedConfig(module, module, configuration, configuration["solution"], "global.json", ())
        ci_pipeline.restore_and_build(prepared)
        classified = ci_pipeline.run_unit_tests(prepared, repository="Hexalith/" + MODULE)
        report["unit_projects"] = list(classified.unit)
        report["integration_projects"] = list(classified.integration)
        report["excluded_projects"] = list(classified.excluded)
        save()

        # Execute the classified Integration stage (AppHost.Tests + Server.Tests, including folded-snapshot
        # qualification and cohosted DI resolution tests) and enforce BOTH native Builds coverage AND the
        # four-file validate-coverage.py gate (preserving ChangeUserRoleValidator.cs).
        runner = ci_pipeline.test_runner(prepared.root)
        ci_pipeline.execute_test_projects(
            prepared.root,
            classified.integration,
            runner=runner,
            stage="Integration",
            minimum_expected_tests=configuration["tests"]["minimumExpectedTests"],
            fail_skips=configuration["tests"]["failSkips"],
            reports=configuration["tests"]["reports"],
        )
        coverage = ci_reports.aggregate_reports(
            prepared.root,
            configuration["tests"]["reports"],
            ("Unit", "Integration"),
            enforce=True,
        )
        report["coverage_gate"] = coverage

        coverage_args = [
            sys.executable,
            "scripts/validate-coverage.py",
            "--coverage-root",
            "TestResults/shared-ci",
            "--minimum-line-coverage",
            "80",
            "--required-branch-coverage",
            "100",
            "--line-scope",
            "src/Hexalith.Tenants.Contracts/",
            "--line-scope",
            "src/Hexalith.Tenants.Client/",
            "--line-scope",
            "src/Hexalith.Tenants.Server/",
            "--line-scope",
            "src/Hexalith.Tenants.Testing/",
            "--summary-file",
            str(workspace / "four-file-coverage-summary.md"),
        ]
        for target in FOUR_ISOLATION_AUTH_TARGETS:
            coverage_args.extend(["--isolation-auth-target", target])
        command(coverage_args, cwd=module, timeout=180)
        report["four_file_coverage_gate"] = "passed"
        save()

        # Run ALL 9 product tests/scripts/ suites, scripts/tests, and all 4 Node browser-unit suites.
        for suite in PRODUCT_SCRIPT_TEST_SUITES:
            command([sys.executable, "-B", suite], cwd=module, timeout=1200)
        report["product_script_test_suites"] = list(PRODUCT_SCRIPT_TEST_SUITES)
        command([sys.executable, "-B", "-m", "unittest", "discover", "-s", "scripts/tests", "-p", "test_*.py", "-v"],
                cwd=module, timeout=300)
        os.environ["npm_config_cache"] = str(workspace / "npm-cache")
        command(["npm", "ci", "--ignore-scripts"], cwd=module / "tests/performance/tenant-audit", timeout=300)
        command([
            "node", "--test",
            "tests/Hexalith.Tenants.UI.Tests/Browser/authenticated-live-route-waits.test.mjs",
            "tests/Hexalith.Tenants.UI.Tests/Browser/authenticated-live-route-evidence.test.mjs",
            "tests/Hexalith.Tenants.UI.Tests/Browser/published-frontcomposer-evidence.test.mjs",
            "tests/Hexalith.Tenants.UI.Tests/Browser/workspace-focus-host-identity.test.mjs",
        ], cwd=module, timeout=180)

        # Pack all 5 Release NuGet packages and run NuGet, catalog-consumer, and consumer-reference validators.
        package_directory = workspace / "tenants-product-packages"
        package_directory.mkdir()
        for package in PACK_PACKAGES:
            command(
                [
                    "dotnet",
                    "pack",
                    f"src/Hexalith.Tenants.{package}/Hexalith.Tenants.{package}.csproj",
                    "--configuration",
                    "Release",
                    "--no-build",
                    "--no-restore",
                    "--output",
                    str(package_directory),
                    "-p:Version=0.0.0-ci.0",
                    f"-p:RepositoryCommit={args.head}",
                    "-p:UseHexalithProjectReferences=false",
                    "-p:UseNuGetDeps=true",
                ],
                cwd=module,
                timeout=300,
            )
        command([sys.executable, "scripts/validate-nuget-packages.py", str(package_directory)], cwd=module, timeout=300)
        command(
            [
                sys.executable,
                "scripts/verify-catalog-package-consumer.py",
                str(package_directory),
                "--expected-source-sha",
                args.head,
                "--output",
                str(workspace / "tenants-product-catalog-consumer.json"),
            ],
            cwd=module,
            timeout=600,
        )
        command(
            [
                sys.executable,
                "scripts/validate-consumer-package-references.py",
                str(package_directory),
                "--work-directory",
                str(workspace / "tenants-product-package-consumers"),
            ],
            cwd=module,
            timeout=600,
        )
        report["package_and_consumer_validation"] = "passed"
        report["ordinary_build_unit_integration_coverage_checks"] = "passed"

        fresh()
        report.update(
            result="passed",
            completed_at=datetime.now(timezone.utc).isoformat(),
            push_condition="Repeat fresh base/head/adoption checks immediately before the separately authorized module-agent push",
        )
        save()
        return 0
    except Exception as error:
        report["failure"] = str(error)
        save()
        print("Tenants preparation verification failed: " + str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
