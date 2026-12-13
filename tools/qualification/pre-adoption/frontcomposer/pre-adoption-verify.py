#!/usr/bin/env python3
"""Bounded FrontComposer-only preparation verifier (Story 24).

Run under run-with-temp on exact committed preparation inputs. Never pushes,
edits a source checkout, initializes nested submodules, or adds a mode to
check.py. The exception expires as soon as accepted adoption exists.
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
MODULE = "Hexalith.FrontComposer"
CI_PROFILE = "/home/administrator/.config/gh-cicd-agent"
MODULE_TOKEN_FILE = Path("/home/administrator/.config/gh-module-agent/token")
PREPARATION_PATHS = frozenset({
    ".config/dotnet-tools.json",
    ".github/actions/after-integration-tests/action.yml",
    ".github/actions/after-unit-tests/action.yml",
    ".github/actions/browser-regressions/action.yml",
    ".github/actions/epic9-live-acceptance/action.yml",
    ".github/actions/lifecycle-properties/action.yml",
    ".github/actions/mutation-aggregate/action.yml",
    ".github/actions/mutation-segments/action.yml",
    ".github/actions/nightly/action.yml",
    ".github/actions/test-source-router/action.yml",
    "Directory.Build.props",
    "Directory.Build.targets",
    "Directory.Packages.props",
    "Hexalith.FrontComposer.CI.slnx",
    "Hexalith.FrontComposer.slnx",
    ("_bmad-" + "output/contracts/analyzer-policy-exception-ledger-v1.json"),  # FrontComposer repo contract path
    "docs/ci.md",
    "docs/validation/api-summary-baseline.txt",
    "eng/Hexalith.FrontComposer.CI.slnx",
    "eng/tests/test_validate_story_artifacts.py",
    "scripts/ci-product-checks.py",
    "scripts/pack-release-packages.py",
    "scripts/validate-consumer-package-references.py",
    "scripts/validate-nuget-packages.py",
    "src/Hexalith.FrontComposer.SourceTools/Diagnostics/CustomizationAccessibilityAnalyzer.cs",
    "src/Hexalith.FrontComposer.SourceTools/Diagnostics/ProductionDevModeReferenceAnalyzer.cs",
    "src/Hexalith.FrontComposer.SourceTools/Diagnostics/ProjectionViewOverrideRegistrationAnalyzer.cs",
    "src/Hexalith.FrontComposer.SourceTools/Emitters/CommandFluxorActionsEmitter.cs",
    "src/Hexalith.FrontComposer.SourceTools/Emitters/CommandFluxorFeatureEmitter.cs",
    "src/Hexalith.FrontComposer.SourceTools/Emitters/CommandFormEmitter.cs",
    "src/Hexalith.FrontComposer.SourceTools/Emitters/CommandLifecycleBridgeEmitter.cs",
    "src/Hexalith.FrontComposer.SourceTools/Emitters/FluxorActionsEmitter.cs",
    "src/Hexalith.FrontComposer.SourceTools/Emitters/FluxorFeatureEmitter.cs",
    "src/Hexalith.FrontComposer.SourceTools/Emitters/ProjectionRoleBodyEmitter.cs",
    "src/Hexalith.FrontComposer.SourceTools/Emitters/RegistrationEmitter.cs",
    "src/Hexalith.FrontComposer.SourceTools/Parsing/AttributeParser.cs",
    "src/Hexalith.FrontComposer.SourceTools/Parsing/CommandParser.cs",
    "src/Hexalith.FrontComposer.SourceTools/Parsing/FieldTypeMapper.cs",
    "src/Hexalith.FrontComposer.SourceTools/Transforms/CommandFluxorTransform.cs",
    "src/Hexalith.FrontComposer.SourceTools/Transforms/CommandFormTransform.cs",
    "src/Hexalith.FrontComposer.SourceTools/Transforms/FluxorModelTransform.cs",
    "src/Hexalith.FrontComposer.SourceTools/Transforms/McpManifestTransform.cs",
    "src/Hexalith.FrontComposer.SourceTools/Transforms/RazorModelTransform.cs",
    "src/Hexalith.FrontComposer.SourceTools/Transforms/RegistrationModelTransform.cs",
    "src/Hexalith.FrontComposer.SourceTools/Transforms/SchemaFingerprintTransform.cs",
    "tests/Hexalith.FrontComposer.Shell.Tests/Architecture/AuthBoundaryTests.cs",
    "tests/Hexalith.FrontComposer.Shell.Tests/Components/Lifecycle/LifecycleUiStateTests.cs",
    "tests/Hexalith.FrontComposer.Shell.Tests/Generated/CounterStoryVerificationTests.cs",
    "tests/Hexalith.FrontComposer.Shell.Tests/Governance/AnalyzerIdentifierInventoryDeltaTests.cs",
    "tests/Hexalith.FrontComposer.Shell.Tests/Governance/AnalyzerPolicyGovernanceTests.cs",
    "tests/Hexalith.FrontComposer.Shell.Tests/Governance/AppHostNuGetAuditPolicyTests.cs",
    "tests/Hexalith.FrontComposer.Shell.Tests/Governance/CiGovernanceTests.cs",
    "tests/Hexalith.FrontComposer.Shell.Tests/Governance/DiagnosticIdentifierGovernanceTests.cs",
    "tests/Hexalith.FrontComposer.Shell.Tests/Governance/FluentConformanceTests.cs",
    "tests/Hexalith.FrontComposer.Shell.Tests/Governance/InfrastructureGovernanceTests.cs",
    "tests/Hexalith.FrontComposer.Shell.Tests/Governance/ProductBuildContractTests.cs",
    "tests/Hexalith.FrontComposer.Shell.Tests/Governance/ReleaseModelGovernanceTests.cs",
    "tests/Hexalith.FrontComposer.Shell.Tests/Governance/Story124RedPhaseDefTests.cs",
    "tests/Hexalith.FrontComposer.Shell.Tests/Governance/TestRepository.cs",
    "tests/Hexalith.FrontComposer.Shell.Tests/Governance/WorkflowContinueOnErrorMatcher.cs",
    "tests/Hexalith.FrontComposer.Shell.Tests/Governance/WorkflowContinueOnErrorMatcherTests.cs",
    "tests/Hexalith.FrontComposer.Shell.Tests/Governance/WorkflowYamlDocument.cs",
    "tests/Hexalith.FrontComposer.Shell.Tests/Governance/WorkflowYamlDocumentTests.cs",
    "tests/Hexalith.FrontComposer.Shell.Tests/Governance/WorkflowYamlNode.cs",
    "tests/Hexalith.FrontComposer.Shell.Tests/Governance/WorkflowYamlNodeKind.cs",
    "tests/Hexalith.FrontComposer.Shell.Tests/Governance/WorkflowYamlParser.cs",
    "tests/e2e/scripts/verify-apphost-invalid-bearer.test.mjs",
    "tests/e2e/specs/fc-nip-command-target-identity-contract.spec.ts",
    "tests/eng/test_adopter_proof.py",
    "tests/eng/test_bmad_cleanup_legacy.py",
    "tests/eng/test_bmad_init_sanctum.py",
    "tests/eng/test_bmad_prepass.py",
    "tests/eng/test_bmad_process_template.py",
    "tests/eng/test_bmad_story_commit_guidance.py",
    "tests/eng/test_bmad_wake.py",
    "tests/eng/test_builds_readiness_evidence.py",
    "tests/eng/test_check_committed_files.py",
    "tests/eng/test_ci_governance.py",
    "tests/eng/test_dependency_graph.py",
    "tests/eng/test_dependency_handoff.py",
    "tests/eng/test_module_builder_validator_gate.py",
    "tests/eng/test_mutation_artifact_publication.py",
    "tests/eng/test_mutation_triage.py",
    "tests/eng/test_pack_release_packages.py",
    "tests/eng/test_publication_candidate.py",
    "tests/eng/test_release_attempt_ledger.py",
    "tests/eng/test_release_contract.py",
    "tests/eng/test_release_disposition.py",
    "tests/eng/test_release_evidence_v2.py",
    "tests/eng/test_release_handoff_v3.py",
    "tests/eng/test_release_prepublish.py",
    "tests/eng/test_workflow_source_closure.py",
})
SHA = re.compile(r"[0-9a-f]{40}")
EXPECTED_CI_ACCOUNT = {"login": "jpiquot"}
MAIN_FETCH_REFSPEC = "+refs/heads/main:refs/remotes/origin/main"
REQUIRED_ADDITIONAL_RUNTIMES = {"Microsoft.AspNetCore.App", "Microsoft.NETCore.App"}


def require_preparation_toolchain(command, module, required_sdk):
    observed = command(["dotnet", "--list-sdks"], module).stdout
    installed = sorted({
        match.group(1)
        for line in observed.splitlines()
        if (match := re.fullmatch(r"([^\s]+)\s+\[[^\r\n]+\]\s*", line))
    })
    if required_sdk not in installed:
        raise ValueError("Required additional .NET SDK is not installed: " + required_sdk)
    runtimes = {}
    runtime_output = command(["dotnet", "--list-runtimes"], module).stdout
    for line in runtime_output.splitlines():
        match = re.fullmatch(r"(\S+)\s+(10\.0\.[0-9]+)\s+\[[^\r\n]+\]\s*", line)
        if match and match[1] in REQUIRED_ADDITIONAL_RUNTIMES:
            runtimes.setdefault(match[1], set()).add(match[2])
    missing = REQUIRED_ADDITIONAL_RUNTIMES - runtimes.keys()
    if missing:
        raise ValueError("Required stable .NET 10 runtimes are not installed: " + ", ".join(sorted(missing)))
    return {
        "required": required_sdk,
        "installed_versions": installed,
        "historical_runtimes": {name: sorted(versions) for name, versions in sorted(runtimes.items())},
        "command": ["dotnet", "--list-sdks"],
    }


def preparation_stage_configuration(plan, builds_tag, command, module):
    """Project FrontComposer preparation onto the released stages 1-3 contract."""
    configuration = deepcopy(plan)
    required_sdk = configuration.get("additionalSdkVersion")
    if not isinstance(required_sdk, str) or re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", required_sdk) is None:
        raise ValueError("Preparation requires an exact configured additional SDK version")
    sdk_check = require_preparation_toolchain(command, module, required_sdk)
    configuration.update(schema="hexalith.ci.v1", buildsTag=builds_tag)
    return configuration, {
        "scope": "FrontComposer-only pre-adoption local stages 1-3; not an adoption configuration",
        "additional_sdk_check": sdk_check,
    }


def git_read(command, repository, *arguments, **authentication):
    # Never strip path whitespace from NUL-delimited history output.
    return command(["git", "-c", "submodule.recurse=false", *arguments], repository,
                   **authentication).stdout.rstrip("\n")


def require_preparation_paths(paths):
    protected = sorted(set(paths) - PREPARATION_PATHS)
    if protected:
        raise ValueError("Preparation changed protected paths: " + ", ".join(protected))


def verify_preparation_history(git, repository, base, head):
    edges = []
    for row in git(repository, "rev-list", "--reverse", "--parents", base + ".." + head).splitlines():
        commit, *parents = row.split()
        if not parents:
            raise ValueError("Preparation history contains a parentless introduced commit")
        for parent in parents:
            changed = [name for name in git(repository, "diff", "--name-only", "-z", parent, commit).split("\0") if name]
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
    if known.get("ref") != "refs/heads/main" or known.get("object", {}).get("type") != "commit" or not SHA.fullmatch(known.get("object", {}).get("sha", "")):
        raise ValueError("Known CiCd main access is unverified")
    result = command(["gh", "api", "repos/Hexalith/Hexalith.CiCd/git/ref/heads/delivered/" + MODULE], profile=CI_PROFILE, check=False)
    if result.returncode == 0:
        raise ValueError("Accepted adoption exists; this exception has expired. Run the normal module check.py")
    try:
        missing = json.loads(result.stdout)
    except ValueError:
        missing = {}
    if (missing.get("message") != "Not Found" or missing.get("status") != "404"
            or missing.get("documentation_url") != "https://docs.github.com/rest/git/refs#get-a-reference"
            or result.stderr.strip() != "gh: Not Found (HTTP 404)"):
        raise ValueError("Adoption absence is unverified; authentication and other failures never establish absence")


def run_preparation_unit_projects(ci_pipeline, prepared, results):
    """Complete the released unit projects, then preserve every failure."""
    classified = ci_pipeline.classified_projects(prepared, repository="Hexalith/" + MODULE)
    runner = ci_pipeline.test_runner(prepared.root)
    tests = prepared.document["tests"]
    policy = {}
    if tests.get("minimumExpectedTests"):
        policy["minimum_expected_tests"] = tests["minimumExpectedTests"]
    if tests.get("failSkips"):
        policy["fail_skips"] = tests["failSkips"]
    if "reports" in tests:
        raise ValueError("Preparation cannot honor partitioned test reports")
    failures = []
    for project in classified.unit:
        try:
            ci_pipeline.execute_unit_projects(prepared.root, (project,), runner=runner, **policy)
        except ci_pipeline.PipelineError as error:
            result = {"project": project, "result": "failed", "exit": error.returncode, "error": str(error)}
            failures.append(result)
        else:
            result = {"project": project, "result": "passed"}
        results.append(result)
    if failures:
        raise ci_pipeline.PipelineError(
            "Unit project failures after completing all classified projects: "
            + "; ".join(value["project"] + ": " + value["error"] for value in failures),
            returncode=failures[0]["exit"])
    return classified


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base")
    parser.add_argument("head")
    parser.add_argument("builds_tag")
    parser.add_argument("builds_sha")
    parser.add_argument("--module", type=Path, default=ROOT / "references" / MODULE)
    parser.add_argument("--report", type=Path, required=True, help="Durable result path outside TMPDIR.")
    args = parser.parse_args()
    report = {
        "approval": "Story 24 FrontComposer pre-adoption verification substitute",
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

    def save():
        args.report.write_text(json.dumps(report, indent=2) + "\n")

    def command(arguments, cwd=ROOT, *, profile=None, module_auth=False, check=True):
        environment = os.environ.copy()
        token = ""
        if profile:
            environment["GH_CONFIG_DIR"] = profile
        if module_auth:
            token = MODULE_TOKEN_FILE.read_text().strip()
            if not token:
                raise ValueError("The established module-agent token is unavailable")
            for key in ("GITHUB_TOKEN", "GH_DEBUG", "GIT_CURL_VERBOSE", "GIT_TRACE", "GIT_TRACE_CURL", "GIT_TRACE_PACKET"):
                environment.pop(key, None)
            environment["GH_TOKEN"] = token
        result = subprocess.run(list(map(str, arguments)), cwd=cwd, env=environment,
                                text=True, capture_output=True, timeout=180)
        if token:
            result.stdout = result.stdout.replace(token, "<redacted-module-token>")
            result.stderr = result.stderr.replace(token, "<redacted-module-token>")
        report["operations"].append({
            "command": list(map(str, arguments)),
            "cwd": str(cwd),
            "profile": profile,
            "module_agent_process_token": module_auth,
            "exit": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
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
        require(refresh_module_main(git, args.module) == args.base, "FrontComposer main advanced; rebase product changes from fresh main")
        require(git(args.module, "rev-parse", "HEAD") == args.head, "FrontComposer HEAD changed")
        require(not git(args.module, "status", "--porcelain", "--ignore-submodules=all"), "Commit every preparation input before verifying")

    def export(repository, revision, destination):
        destination.mkdir(parents=True)
        archive = destination.parent / (destination.name + ".tar")
        with archive.open("wb") as output:
            subprocess.run(["git", "-c", "submodule.recurse=false", "archive", revision], cwd=repository, stdout=output, check=True)
        with tarfile.open(archive) as payload:
            payload.extractall(destination, filter="data")
        archive.unlink()

    try:
        require(all(SHA.fullmatch(value) for value in (args.base, args.head, args.builds_sha)), "Exact lowercase commit identities are required")
        require(re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", args.builds_tag), "An exact stable Builds release tag is required")
        require(not any(key in os.environ for key in ("GH_TOKEN", "GITHUB_TOKEN")), "Remove inherited token overrides; use the designated profiles")
        scratch = Path(os.environ["TMPDIR"]).resolve()
        require(not args.report.is_relative_to(scratch), "Save the report outside disposable TMPDIR")
        args.module = args.module.resolve()
        require(git(args.module, "rev-parse", "HEAD") == args.head, "FrontComposer HEAD differs from candidate")
        require(not git(args.module, "status", "--porcelain", "--ignore-submodules=all"), "Commit every preparation input before verifying")
        require(git(args.module, "rev-parse", "--is-shallow-repository") == "false", "Full module history is required")
        require(git(args.module, "config", "--get", "remote.origin.url").removesuffix(".git") in
                ("https://github.com/Hexalith/Hexalith.FrontComposer", "git@github.com:Hexalith/Hexalith.FrontComposer"), "Wrong module origin")
        git(args.module, "merge-base", "--is-ancestor", args.base, args.head)
        fresh()
        builds = ROOT / "references/Hexalith.Builds"
        release = json.loads(command(["gh", "api", "repos/Hexalith/Hexalith.Builds/releases/tags/" + args.builds_tag], profile=CI_PROFILE).stdout)
        require(release.get("tag_name") == args.builds_tag and release.get("draft") is False and release.get("immutable") is True
                and release.get("prerelease") is False and release.get("author", {}).get("login") == "github-actions[bot]",
                "Builds release must be published, immutable, stable and authored by github-actions[bot]")
        git(builds, "fetch", "--no-recurse-submodules", "origin", "tag", args.builds_tag, profile=CI_PROFILE)
        require(git(builds, "rev-parse", args.builds_tag + "^{commit}") == args.builds_sha, "Builds tag/source identity mismatch")
        git(builds, "fetch", "--no-recurse-submodules", "origin", MAIN_FETCH_REFSPEC, profile=CI_PROFILE)
        git(builds, "merge-base", "--is-ancestor", args.builds_sha, "origin/main")
        workspace = scratch / "frontcomposer-preparation"
        workspace.mkdir()
        trusted = workspace / "shared-builds"
        export(builds, args.builds_sha, trusted)
        sys.path.insert(0, str(trusted / "Github/lib"))
        import audit_lint
        import ci_pipeline
        import expected_state
        import guard_actions
        import guard_commitlint
        from guard_tools import Tools
        source = expected_state.Git(args.module)
        before, candidate = (expected_state.tree_snapshot(source, sha) for sha in (args.base, args.head))
        require(".github/hexalith-ci.json" not in before.items and ".github/hexalith-ci.json" not in candidate.items,
                "An adopted CI configuration is present; use normal check.py")
        changed = sorted(path for path in before.items.keys() | candidate.items.keys() if before.items.get(path) != candidate.items.get(path))
        require(bool(changed), "The preparation candidate has no product changes")
        require_preparation_paths(changed)
        report["preparation_history_edges"] = verify_preparation_history(git, args.module, args.base, args.head)
        unchanged = []
        for path in sorted((before.items.keys() | candidate.items.keys()) - set(changed)):
            old, new = before.items.get(path), candidate.items.get(path)
            require(old == new and old is not None, "Unchanged tree identity differs: " + path)
            record = {"path": path, "mode": old.mode, "oid": old.oid}
            if old.mode != "160000":
                require(before.read(path) == candidate.read(path), "Unchanged bytes differ: " + path)
                record["sha256"] = hashlib.sha256(before.read(path)).hexdigest()
            unchanged.append(record)
        report.update(changed_paths=changed, complete_unchanged_byte_mode_gitlink_records=unchanged)
        audit_lint.lint(candidate)
        tool_directory = workspace / "policy-tools"
        tool_directory.mkdir()
        tools = Tools(tool_directory)
        guard_actions.lint(candidate, tools)
        guard_commitlint.lint(source, tools, event_name="push", event={}, frozen_head=args.head, commit_range=(args.base, args.head))
        lock = json.loads(before.read("package-lock.json"))
        for package in ("@commitlint/cli", "@commitlint/config-conventional"):
            require(lock["packages"]["node_modules/" + package]["version"] == "21.2.4",
                    "The owning legacy commitlint version differs from the shared integrity-locked CLI")
        owning_policy = tool_directory / "frontcomposer.commitlint.config.mjs"
        owning_policy.write_bytes(before.read("commitlint.config.mjs"))
        for sha in git(args.module, "rev-list", "--reverse", args.base + ".." + args.head).splitlines():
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
        command(["git", "-c", "submodule.recurse=false", "clone", "--shared", "--no-checkout", "--no-recurse-submodules", args.module, module])
        git(module, "checkout", "--detach", args.head)
        git(module, "remote", "set-url", "origin", git(args.module, "config", "--get", "remote.origin.url"))
        plan = json.loads((HERE / "fixtures/planned-configuration.json").read_text())
        configuration, projection = preparation_stage_configuration(plan, args.builds_tag, command, module)
        ci_pipeline.validate_config(configuration, repository="Hexalith/" + MODULE)
        stage_configuration = workspace / "frontcomposer-preparation-stages-1-3.json"
        stage_configuration.write_text(json.dumps(configuration, indent=2) + "\n")
        report["preparation_stage_projection"] = {
            **projection,
            "configuration_path": str(stage_configuration),
            "configuration": configuration,
            "trusted_builds_tag": args.builds_tag,
            "trusted_builds_sha": args.builds_sha,
        }
        save()
        for name in (
            "Hexalith.AI.Tools",
            "Hexalith.Builds",
            "Hexalith.CiCd",
            "Hexalith.Commons",
            "Hexalith.EventStore",
            "Hexalith.Memories",
            "Hexalith.Parties",
            "Hexalith.Platform",
            "Hexalith.PolymorphicSerializations",
            "Hexalith.Tenants",
        ):
            path = "references/" + name
            require(path in candidate.items and candidate.items[path].mode == "160000", "Required direct product dependency is absent: " + name)
            repository = ROOT if name == "Hexalith.CiCd" else ROOT / "references" / name
            require(git(repository, "rev-parse", "--show-toplevel") == str(repository), "Required direct repository is uninitialized: " + name)
            origin = git(repository, "config", "--get", "remote.origin.url")
            require(origin.removesuffix(".git") in ("https://github.com/Hexalith/" + name, "git@github.com:Hexalith/" + name),
                    "Required direct repository origin differs: " + name)
            actual_gitlink = candidate.items[path].oid
            revision = args.builds_sha if name == "Hexalith.Builds" else actual_gitlink
            if name == "Hexalith.Builds":
                report["builds_product_preview"] = {
                    "source_candidate_gitlink": actual_gitlink,
                    "selected_release_tag": args.builds_tag,
                    "selected_release_sha": args.builds_sha,
                    "disposable_export_revision": revision,
                    "source_gitlink_unchanged": True,
                    "scope": "Disposable product build preview uses the selected trusted release; no module-owned source gitlink is edited",
                }
                save()
            git(repository, "cat-file", "-e", revision + "^{commit}")
            destination = module / path
            if destination.is_dir():
                destination.rmdir()
            command(["git", "-c", "submodule.recurse=false", "clone", "--shared", "--no-checkout", "--no-recurse-submodules",
                     repository, destination])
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
        if configuration.get("dotnetTools"):
            command(["dotnet", "tool", "restore"], cwd=module)
        prepared = ci_pipeline.PreparedConfig(module, module, configuration, configuration["solution"], "global.json", ())
        ci_pipeline.restore_and_build(prepared)
        report["unit_project_results"] = []
        try:
            classified = run_preparation_unit_projects(ci_pipeline, prepared, report["unit_project_results"])
        finally:
            save()
        report["unit_projects"] = list(classified.unit)
        product_checks = module / "scripts/ci-product-checks.py"
        if product_checks.is_file():
            subprocess.run([sys.executable, "-B", "scripts/ci-product-checks.py", "offline"], cwd=module, check=True)
        report["ordinary_build_unit_package_consumer_checks"] = "passed"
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
        print("FrontComposer preparation verification failed: " + str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
