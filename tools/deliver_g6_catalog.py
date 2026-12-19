"""Closed, pre-adoption Projects corrections; no module code is executed.

The committed manifest binds the complete input/output trees and proposal bytes.
Only the network transport is replaceable by real-Git qualification fixtures.
"""
from __future__ import annotations

import argparse
import base64
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import tempfile

_SPEC = importlib.util.spec_from_file_location("_g6_delivery_runtime", Path(__file__).with_name("delivery_runtime.py"))
rt = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = rt
_SPEC.loader.exec_module(rt)

PROJECTS = "Hexalith.Projects"
MANIFEST = "docs/proposals/projects-g6-catalog.json"
PATCH = "docs/proposals/projects-g6-catalog.patch"
WORKFLOW = ".github/workflows/ci.yml"
ACTION = ".github/actions/prepare-g6-catalog/"
PATHS = (WORKFLOW, ACTION + "action.yml", ACTION + "prepare.py")
SOURCES = ("tools/deliver_g6_catalog.py", "tools/delivery_runtime.py", MANIFEST, PATCH,
           ACTION + "action.yml", ACTION + "prepare.py")

GATES_MANIFEST = "docs/proposals/projects-ci-gates.json"
GATES_PATCH = "docs/proposals/projects-ci-gates.patch"
GATES_VALIDATION = "docs/proposals/projects-ci-gates-validation.json"
GATES_CHECKS = frozenset({"focused_suites", "workflow_gates", "npm_install", "npm_signatures",
                          "commit_policy", "npm_vulnerabilities"})
GATES_WORKFLOW = ".github/workflows/deliver-projects-ci-gates.yml"
GATES_PATHS = ("tests/tools/test_render_skill.py", "tests/tools/test_release_workflow.py",
               "tests/tools/test_run_g6_candidate_gate.py", "tests/tools/test_g6_mapper_build.py",
               "package.json", "package-lock.json", "tests/tools/run-frontcomposer-inspect-gate.ps1",
               "tests/tools/run-ci-workflow-gates.ps1", "tests/tools/test_run_ci_workflow_gates.py")
GATES_SOURCES = ("tools/deliver_g6_catalog.py", "tools/delivery_runtime.py", GATES_MANIFEST,
                 GATES_PATCH, GATES_WORKFLOW, GATES_VALIDATION)

STORY_7_1_MANIFEST = "docs/proposals/projects-g6-story-7-1.json"
STORY_7_1_PATCH = "docs/proposals/projects-g6-story-7-1.patch"
STORY_7_1_RELEASE = ".github/workflows/release.yml"
STORY_7_1_BUILDS = "references/Hexalith.Builds"
STORY_7_1_PATHS = (WORKFLOW, STORY_7_1_RELEASE, STORY_7_1_BUILDS)
STORY_7_1_GITLINKS = frozenset({STORY_7_1_BUILDS})
STORY_7_1_SOURCES = ("tools/deliver_g6_catalog.py", "tools/delivery_runtime.py",
                     STORY_7_1_MANIFEST, STORY_7_1_PATCH)


SDK = "projects-g6-sdk"
SDK_REGISTRY = "5c86e7b9b6d8a73ad64b54f9ca3b17785cfac5bb"
SDK_DIR = "docs/proposals/projects-g6-sdk-887e17f4/"
SDK_MANIFEST = "docs/proposals/projects-g6-sdk.json"
SDK_VALIDATION = "docs/proposals/projects-g6-sdk-validation.json"
SDK_VERIFIER = "tools/verify_g6_sdk.py"
SDK_MESSAGE = b"build(cicd): isolate the Projects G-6 SDK\n"
SDK_CHECKS = {"tree", "sdk", "observation", "lint", "workflow", "regression", "pack", "commitlint"}
SDK_OWNER_RECORD = "ad784c774d16e3e23a5dbaffbd8b84765ec868aa5e2512500dc562bfdf57d6b7"
SDK_WORKFLOW = ".github/workflows/deliver.yml"
SDK_SOURCES = ("tools/deliver_g6_catalog.py", "tools/delivery_runtime.py", SDK_VERIFIER, SDK_WORKFLOW,
               "tools/app-workflow-policy.json", SDK_MANIFEST, SDK_VALIDATION,
               SDK_DIR + "proposal.json", SDK_DIR + "projects.patch")


def configuration(name):
    """Select one reviewed, fixed perimeter; never accept caller-supplied paths."""
    require(name in {"catalog", "ci-gates", "story-7-1", SDK}, "unknown closed Projects delivery profile")
    if name == SDK:
        return {"manifest": SDK_MANIFEST, "patch": SDK_DIR + "projects.patch", "paths": (WORKFLOW,),
                "sources": SDK_SOURCES, "existing": {WORKFLOW}, "gitlinks": frozenset(),
                "schema": "hexalith.projects-g6-sdk.v1", "plan_schema": "hexalith.projects-g6-sdk-plan.v1",
                "receipt_schema": "hexalith.projects-g6-sdk-delivery.v1", "message": SDK_MESSAGE}
    if name == "catalog":
        return {"manifest": MANIFEST, "patch": PATCH, "paths": PATHS, "sources": SOURCES,
                "existing": {WORKFLOW}, "gitlinks": frozenset(),
                "schema": "hexalith.projects-g6-catalog.v1",
                "plan_schema": "hexalith.projects-g6-catalog-plan.v1",
                "receipt_schema": "hexalith.projects-g6-catalog-delivery.v1",
                "message": b"build(cicd): acquire reviewed Projects G-6 catalog\n"}
    if name == "story-7-1":
        return {"manifest": STORY_7_1_MANIFEST, "patch": STORY_7_1_PATCH, "paths": STORY_7_1_PATHS,
                "sources": STORY_7_1_SOURCES, "existing": set(STORY_7_1_PATHS), "gitlinks": STORY_7_1_GITLINKS,
                "schema": "hexalith.projects-g6-story-7-1.v1",
                "plan_schema": "hexalith.projects-g6-story-7-1-plan.v1",
                "receipt_schema": "hexalith.projects-g6-story-7-1-delivery.v1",
                "message": b"build(cicd): pin Projects Story 7.1 G-6 workflows and Builds\n"}
    return {"manifest": GATES_MANIFEST, "patch": GATES_PATCH, "paths": GATES_PATHS,
            "sources": GATES_SOURCES, "existing": {GATES_PATHS[0], *GATES_PATHS[6:]}, "gitlinks": frozenset(),
            "schema": "hexalith.projects-ci-gates.v1", "plan_schema": "hexalith.projects-ci-gates-plan.v1",
            "receipt_schema": "hexalith.projects-ci-gates-delivery.v1",
            "message": b"build(cicd): restore reviewed Projects gate prerequisites\n"}


class Git(rt.Git):
    """Keep bounded combined push diagnostics without changing the shared runtime."""
    def run(self, *args, **options):
        if not args or args[0] != "push":
            return super().run(*args, **options)
        token = options.get("token")
        require(token, "scoped Projects App token unavailable")
        self.budget.check(token=True)
        env = self.env.copy()
        header = base64.b64encode(("x-access-token:" + token).encode()).decode()
        rt._SECRETS.extend((token, header))
        index = int(env["GIT_CONFIG_COUNT"])
        env.update({"GIT_CONFIG_COUNT": str(index + 1), f"GIT_CONFIG_KEY_{index}": "http.https://github.com/.extraheader",
                    f"GIT_CONFIG_VALUE_{index}": "AUTHORIZATION: basic " + header})
        self.push_diagnostics = {"exit_code": None, "output": "", "timed_out": False}
        timeout = self.budget.timeout()
        with tempfile.TemporaryFile() as output:
            process = subprocess.Popen(["git", "-C", str(self.root), *map(str, args)],
                                       stdout=output, stderr=subprocess.STDOUT, env=env, start_new_session=True)
            try:
                process.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                self.push_diagnostics["timed_out"] = True
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait()
            output.seek(0)
            data = output.read(rt.MAX_GIT + 1)
        self.push_diagnostics.update(exit_code=process.returncode,
                                     output=rt.clean(data[:rt.MAX_GIT].decode("utf-8", "replace")))
        require(not self.push_diagnostics["timed_out"], "Git push timed out; remote outcome is ambiguous")
        require(len(data) <= rt.MAX_GIT, "Git push diagnostics exceed 16 MiB limit; remote outcome is ambiguous")
        return process.returncode, data


def require(condition, message):
    if not condition:
        raise rt.DeliveryError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def manifest(data, profile="catalog"):
    config = configuration(profile)
    value = rt.json_read(data)
    keys = {"schema", "repository", "base_commit", "base_tree", "patch_sha256", "result_tree", "before", "after", "pre_push_gate"}
    if profile == SDK:
        keys.update({"proposal_sha256", "owner_record_sha256", "references_tree", "message_sha256"})
    if profile in ("ci-gates", SDK):
        keys.add("validation_sha256")
    require(isinstance(value, dict) and set(value) == keys, "invalid closed catalog delivery manifest")
    require(value["schema"] == config["schema"] and value["repository"] == PROJECTS,
            "catalog delivery repository/schema mismatch")
    require(value["pre_push_gate"] in {"pending-owner-decision", "reviewed-tree-owner-authorized"},
            "invalid closed pre-push owner gate")
    for key in ("base_commit", "base_tree", "result_tree"):
        rt.sha(value[key])
    require(isinstance(value["patch_sha256"], str) and re.fullmatch(r"[0-9a-f]{64}", value["patch_sha256"]),
            "invalid proposal SHA256")
    if profile in ("ci-gates", SDK):
        require(isinstance(value["validation_sha256"], str) and re.fullmatch(r"[0-9a-f]{64}", value["validation_sha256"]),
                "invalid reviewed module validation SHA256")
    for key in ("before", "after"):
        require(isinstance(value[key], dict) and set(value[key]) == set(config["paths"]), "unexpected manifest path")
        for path, item in value[key].items():
            if key == "before" and path not in config["existing"]:
                require(item is None, "catalog action must be absent at reviewed base" if profile == "catalog"
                        else "new gate-repair paths must be absent at reviewed base")
            elif path in config["gitlinks"]:
                require(isinstance(item, list) and len(item) == 3 and item[:2] == ["160000", "commit"],
                        "story-7-1 delivery requires commit gitlink for Builds")
                rt.sha(item[2])
            else:
                require(isinstance(item, list) and len(item) == 3 and item[:2] == ["100644", "blob"],
                        "catalog delivery requires regular nonexecutable blobs")
                rt.sha(item[2])
    if profile == SDK:
        require(value["owner_record_sha256"] == SDK_OWNER_RECORD and value["message_sha256"] == digest(SDK_MESSAGE)
                and value["proposal_sha256"] == sdk_verifier().PROPOSAL_SHA
                and value["references_tree"] == sdk_verifier().REFERENCES, "invalid SDK review bindings")
    return value


def module_validation(data, value):
    """Bind independently reviewed secret-free checks to this exact module result."""
    require(digest(data) == value["validation_sha256"], "reviewed module validation SHA256 mismatch")
    proof = rt.json_read(data)
    require(isinstance(proof, dict) and set(proof) == {
        "schema", "status", "base_commit", "base_tree", "result_tree", "patch_sha256", "checks"},
        "invalid closed reviewed module validation proof")
    require(proof["schema"] == "hexalith.projects-ci-gates-validation.v1" and proof["status"] == "passed",
            "reviewed module validation did not pass")
    for field in ("base_commit", "base_tree", "result_tree", "patch_sha256"):
        require(proof[field] == value[field], "reviewed module validation source/proposal mismatch: " + field)
    checks = proof["checks"]
    require(isinstance(checks, dict) and set(checks) == GATES_CHECKS,
            "reviewed module validation required checks differ")
    for name in GATES_CHECKS:
        check = checks[name]
        require(isinstance(check, dict) and set(check) == {"status", "log_sha256"} and check["status"] == "passed" and
                isinstance(check["log_sha256"], str) and re.fullmatch(r"[0-9a-f]{64}", check["log_sha256"]),
                "reviewed module validation check did not pass: " + name)
    return proof


def entries(git, revision, expected):
    actual = git.items(revision)
    for path, item in expected.items():
        require(actual.get(path) == (tuple(item) if item else None), "unexpected catalog source blob/mode: " + path)
    return actual


def proposal(owner, source, target, value, profile="catalog"):
    config = configuration(profile)
    patch = owner.blob(source, config["patch"])
    require(digest(patch) == value["patch_sha256"], "reviewed proposal SHA256 mismatch")
    base = value["base_commit"]
    require(target.resolve(base + "^{tree}") == value["base_tree"], "reviewed base tree mismatch")
    before = entries(target, base, value["before"])
    target.run("read-tree", value["base_tree"])
    target.run("apply", "--cached", "--whitespace=nowarn", data=patch)
    for path in sorted(config["gitlinks"]):
        mode, kind, sha = value["after"][path]
        require((mode, kind) == ("160000", "commit"), "expected commit gitlink entry")
        target.run("update-index", "--cacheinfo", f"{mode},{sha},{path}")
    tree = target.resolve(target.run("write-tree", "--missing-ok").decode().strip())
    require(tree == value["result_tree"], "complete proposal output tree mismatch")
    after = entries(target, tree, value["after"])
    changed = {path for path in set(before) | set(after) if before.get(path) != after.get(path)}
    require(changed == set(config["paths"]), "proposal changed paths outside the three-path correction"
            if profile == "catalog" else "proposal changed paths outside the closed Story 7.1 G-6 perimeter"
            if profile == "story-7-1" else "unexpected SDK change" if profile == SDK
            else "proposal changed paths outside the closed nine-path gate repair")
    if profile == SDK:
        sdk_check(owner, source, target, tree)
    elif profile == "catalog":
        for path in PATHS[1:]:
            require(target.blob(tree, path) == owner.blob(source, path), "catalog action differs from owner payload")
    elif profile == "story-7-1":
        for path in STORY_7_1_PATHS:
            if path not in config["gitlinks"]:
                require(target.blob(tree, path), "delivered Story 7.1 workflow payload is missing or empty")
    else:
        for path in GATES_PATHS:
            require(target.blob(tree, path), "repaired gate payload is missing or empty")
    return tree


def plan(source, value, manifest_bytes, live, profile="catalog"):
    binding = {"schema": configuration(profile)["plan_schema"], "owner_source": source,
            "manifest_sha256": digest(manifest_bytes), "patch_sha256": value["patch_sha256"],
            "pre_push_gate": value["pre_push_gate"],
            "base_commit": value["base_commit"], "base_tree": value["base_tree"],
            "result_tree": value["result_tree"], "observed_main": live}
    if profile != "catalog":
        binding["profile"] = profile
    if profile == SDK:
        binding.update({key: value[key] for key in ("proposal_sha256", "message_sha256", "references_tree",
                                                     "owner_record_sha256")})
    if profile in ("ci-gates", SDK):
        binding["module_validation_sha256"] = value["validation_sha256"]
    return binding


def parents(git, revision):
    header = git.run("cat-file", "commit", revision).split(b"\n\n", 1)[0]
    return [line[7:].decode("ascii") for line in header.splitlines() if line.startswith(b"parent ")]


def exclude_full_writer(owner, source, transport, receipt, phase):
    """Prove this unregistered target is absent from both full-writer selectors."""
    proof = {"phase": phase, "owner_source": source, "registry_absent": None, "accepted_ref_absent": None,
             "advertised_main": None, "owner_main_matches_source": None}
    receipt["full_writer_exclusion"].append(proof)
    receipt["failed_operation"] = "verify Projects registry absence during " + phase
    if receipt.get("profile") == SDK:
        require(owner.resolve(source + ":setup") == SDK_REGISTRY,
                "SDK review registry changed")
    registry = rt.registry(owner, source)
    registered = [name for name in registry if name.casefold() == PROJECTS.casefold()]
    proof.update(registry_count=len(registry), registry_sha256=digest(json.dumps(registry, separators=(",", ":")).encode()),
                 registry_absent=not registered, matching_registry_entries=registered[:32])
    require(proof["registry_absent"], "Projects is present in the exact committed full-delivery registry")
    receipt["failed_operation"] = "verify atomic owner-main/accepted-ref advertisement during " + phase
    output = owner.run("ls-remote", "--heads", transport.remote(rt.CICD), "refs/heads/main", "refs/heads/delivered/*")
    proof.update(advertisement_sha256=digest(output), advertisement_bytes=len(output))
    refs = {}
    for row in output.decode("utf-8").splitlines():
        parts = row.split("\t")
        require(len(parts) == 2, "invalid live owner/ref advertisement row")
        revision, reference = parts
        revision = rt.sha(revision)
        if reference == "refs/heads/main":
            require(proof["advertised_main"] is None, "duplicate live owner main advertisement")
            proof["advertised_main"] = revision
            continue
        require(reference.startswith("refs/heads/delivered/"), "unexpected live owner/ref advertisement")
        name = rt.name(reference.removeprefix("refs/heads/delivered/"))
        require(reference not in refs, "duplicate live accepted ref")
        refs[reference] = (name, revision)
    require(proof["advertised_main"] is not None, "missing live owner main advertisement")
    proof["owner_main_matches_source"] = proof["advertised_main"] == source
    require(proof["owner_main_matches_source"], "advertised owner main differs from reviewed source")
    matches = [reference for reference, (name, _) in refs.items() if name.casefold() == PROJECTS.casefold()]
    proof.update(accepted_ref_count=len(refs), accepted_refs_sha256=digest(json.dumps(refs, sort_keys=True).encode()),
                 accepted_ref_absent=not matches, matching_accepted_refs=matches[:32])
    require(proof["accepted_ref_absent"], "Projects has a live full-delivery accepted ref")
    if receipt.get("profile") == SDK:
        require(output.endswith(b"\n") and b"\r" not in output and
                {key.removeprefix("refs/heads/delivered/") for key in refs} == set(registry)
                and all(revision != "0" * 40 for _, revision in refs.values()),
                "accepted-ref advertisement incomplete or malformed")


def canonical_digest(value):
    return digest(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode())


def sdk_verifier():
    # Keep the older sparse-checkout profiles independent of the SDK-only source.
    spec = importlib.util.spec_from_file_location("_sdk_review", Path(__file__).with_name("verify_g6_sdk.py"))
    verifier = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(verifier)
    return verifier


def sdk_check(owner, source, target, tree):
    try:
        sdk_verifier().check(target, owner.blob(source, SDK_DIR + "proposal.json"),
                             owner.blob(source, SDK_DIR + "projects.patch"), tree)
    except ValueError as error:
        raise rt.DeliveryError("independent SDK tree check failed: " + rt.clean(error)) from None


def sdk_validation(owner, source, value, receipt):
    verifier = sdk_verifier()
    raw = owner.blob(source, SDK_DIR + "proposal.json")
    patch = owner.blob(source, SDK_DIR + "projects.patch")
    try:
        proposal_value = verifier.reviewed(raw, patch)
    except ValueError as error:
        raise rt.DeliveryError(rt.clean(error)) from None
    subject = {k: v for k, v in proposal_value.items() if k != "status"}
    subject.update(proposal_sha256=digest(raw), owner_record_sha256=SDK_OWNER_RECORD,
                   references_tree=verifier.REFERENCES, message_sha256=digest(SDK_MESSAGE))
    require(all(value[k] == v for k, v in subject.items()), "SDK manifest differs from fixed subject")
    data = owner.blob(source, SDK_VALIDATION)
    require(digest(data) == value["validation_sha256"], "SDK validation digest mismatch")
    proof = rt.json_read(data)
    require(isinstance(proof, dict) and set(proof) == {"schema", "subject", "verifier_sha256", "checks"}
            and proof["schema"] == "hexalith.projects-g6-sdk-validation.v1" and proof["subject"] == subject
            and proof["verifier_sha256"] == digest(owner.blob(source, SDK_VERIFIER)),
            "independent SDK validation subject mismatch")
    checks = proof["checks"]
    require(isinstance(checks, dict) and set(checks) == SDK_CHECKS, "SDK qualification inventory mismatch")
    for name, check in checks.items():
        require(isinstance(check, dict) and set(check) == {"status", "log_sha256", "invocation", "tool"}
                and check["status"] == "passed" and isinstance(check["log_sha256"], str)
                and re.fullmatch("[0-9a-f]{64}", check["log_sha256"]) and check["log_sha256"] != "0" * 64
                and all(isinstance(check[k], str) and check[k].strip() for k in ("invocation", "tool")),
                "SDK check missing or unsuccessful: " + name)
    receipt.update(validation=proof, validation_sha256=digest(data), gate=value["pre_push_gate"])


def sdk_context(operation, context, receipt, token):
    run = context.get("GITHUB_RUN_ID", "")
    job = "validate" if operation == "qualify" else "deliver"
    receipt.update(profile=SDK, started_at=datetime.now(timezone.utc).isoformat(), job=job,
                   event=rt.clean(str(context.get("GITHUB_EVENT_NAME", ""))), attempt=context.get("GITHUB_RUN_ATTEMPT"),
                   mint=context.get("G6_MINT", "not requested"), app_scope={PROJECTS: ["contents:write", "workflows:write"]},
                   observations=[])
    require(re.fullmatch("[1-9][0-9]{0,19}", run) and context.get("GITHUB_RUN_ATTEMPT") == "1"
            and context.get("G6_PROFILE") == SDK and context.get("GITHUB_ACTIONS") == "true"
            and context.get("GITHUB_JOB") == job and context.get("GITHUB_REF_PROTECTED") == "true"
            and context.get("GITHUB_WORKFLOW_REF") == "Hexalith/Hexalith.CiCd/" + SDK_WORKFLOW + "@refs/heads/main"
            and context.get("GITHUB_WORKFLOW_SHA") == context.get("GITHUB_SHA")
            and (operation == "deliver" or not token), "ineligible SDK workflow, source or attempt")
    receipt.update(run_id=run, run_url="https://github.com/Hexalith/Hexalith.CiCd/actions/runs/" + run)


def sdk_permission(context, receipt):
    """Require a separate run-specific protected-environment decision, even for no-op."""
    receipt["failed_operation"] = "verify SDK execution decisions"
    decision = rt.json_read(context.get("G6_SDK_EXECUTION", ""))
    roles = {"cicd_owner", "projects_owner", "app_readback", "execution"}
    require(isinstance(decision, dict) and set(decision) == roles | {"schema", "run_id", "plan_sha256"}
            and decision["schema"] == "hexalith.projects-g6-sdk-execution.v1"
            and decision["run_id"] == receipt["run_id"] and decision["plan_sha256"] == receipt["plan_sha256"]
            and all(isinstance(decision[k], str) and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._/#:-]{5,199}", decision[k])
                    for k in roles) and len({decision[k] for k in roles}) == len(roles), "SDK execution not approved")
    receipt["approval_references"] = {k: decision[k] for k in roles}


def sdk_fresh(owner, transport, target, source, live, receipt, phase):
    """Read public metadata without the write token. Fail on incomplete observations."""
    observation = {"phase": phase, "at": datetime.now(timezone.utc).isoformat(), "branches": {}}
    receipt["observations"].append(observation)
    receipt["failed_operation"] = "check protected tips during " + phase
    for repo, expected in ((rt.CICD, source), (PROJECTS, live)):
        branch = transport.api.get("/repos/Hexalith/" + repo + "/branches/main")
        require(isinstance(branch, dict) and branch.get("name") == "main" and branch.get("protected") is True
                and isinstance(branch.get("commit"), dict) and branch["commit"].get("sha") == expected,
                "protected main missing or changed: " + repo)
        observation["branches"][repo] = {"sha": expected, "protected": True}
    receipt["failed_operation"] = "exclude pending writers during " + phase
    for state in ("queued", "pending", "in_progress", "waiting", "requested"):
        runs = transport.api.get("/repos/Hexalith/Hexalith.CiCd/actions/workflows/deliver.yml/runs"
                                 "?branch=main&per_page=100&status=" + state)
        require(isinstance(runs, dict) and type(runs.get("total_count")) is int
                and isinstance(runs.get("workflow_runs"), list)
                and runs["total_count"] == len(runs["workflow_runs"]) <= 1, "ambiguous pending writer inventory")
        for run in runs["workflow_runs"]:
            require(isinstance(run, dict) and type(run.get("id")) is int and str(run["id"]) == receipt["run_id"]
                    and run.get("head_sha") == source and run.get("status") == state, "conflicting delivery run")
        observation[state] = runs["total_count"]
    exclude_full_writer(owner, source, transport, receipt, phase)
    receipt["failed_operation"] = "reread Projects after exclusion during " + phase
    require(transport.module(target, PROJECTS) == live, "Projects advanced during SDK verification")


def sdk_readback(root, owner, source, transport, expected, tree, value, receipt):
    """Verify a fresh remote object store independently of the proposed Git index."""
    receipt["failed_operation"] = "read back SDK result in independent store"
    probe = Git(root / "readback.git", owner.budget)
    probe.init()
    actual = transport.module(probe, PROJECTS)
    require(actual == expected and parents(probe, actual) == [value["base_commit"]]
            and probe.resolve(actual + "^{tree}") == tree, "wrong SDK remote result or parent")
    probe.run("fetch", "--depth=1", "--no-tags", "--no-recurse-submodules",
              transport.remote(PROJECTS), value["base_commit"])
    sdk_check(owner, source, probe, tree)
    sdk_fresh(owner, transport, probe, source, actual, receipt, "independent readback")
    receipt["readback"] = {"commit": actual, "parent": value["base_commit"], "tree": tree,
                           "workflow": value["after"][WORKFLOW], "references_tree": value["references_tree"]}


def execute(operation, context, report_path, *, transport=None, token="", scratch=None, local_root=None, profile="catalog"):
    """Qualify or deliver using private objects/index, retaining bounded failure receipts."""
    rt._SECRETS.extend([token] if token else [])
    receipt = {"schema": "hexalith.projects-g6-catalog-delivery.v1", "operation": operation,
               "repository": PROJECTS, "owner_source": None,
               "status": "failed", "failed_operation": "authorize owner invocation", "reason": None,
               "observed_main": None, "delivered_sha": None, "delivered_tree": None,
               "candidate_sha": None, "candidate_tree": None, "push_attempted": False, "plan": None,
               "full_writer_exclusion": []}
    try:
        config = configuration(profile)
        receipt["schema"] = config["receipt_schema"]
        require(operation in {"qualify", "deliver"} or (profile == SDK and operation == "authorize"), "unsupported closed delivery operation")
        require(context.get("G6_PROFILE", profile) == profile, "delivery profile differs from invocation")
        if profile == SDK:
            sdk_context(operation, context, receipt, token)
        if profile == "story-7-1":
            require(context.get("G6_PROFILE") == profile, "Story 7.1 delivery profile is required")
        if profile == "ci-gates":
            require(context.get("G6_PROFILE") == profile, "gate-repair profile is required")
            require(context.get("GITHUB_WORKFLOW_REF") ==
                    "Hexalith/Hexalith.CiCd/" + GATES_WORKFLOW + "@refs/heads/main",
                    "ineligible gate-repair owner workflow")
        receipt["failed_operation"] = "verify secret-free behavioral suites"
        behavioral_default = None if profile in {"ci-gates", "story-7-1", SDK} and operation == "qualify" else "success"
        require(context.get("G6_BEHAVIORAL_RESULT", behavioral_default) == "success",
                "secret-free behavioral qualification failed or was skipped")
        receipt["failed_operation"] = "authorize owner invocation"
        require(context.get("GITHUB_REPOSITORY") == "Hexalith/Hexalith.CiCd" and
                context.get("GITHUB_REF") == "refs/heads/main" and
                context.get("GITHUB_EVENT_NAME") == "workflow_dispatch", "ineligible narrow owner invocation")
        source = rt.sha(context.get("G6_OWNER_SOURCE"))
        receipt["owner_source"] = source
        require(source == context.get("GITHUB_SHA"), "owner source differs from dispatch source")
        if operation != "qualify":
            receipt["failed_operation"] = "verify successful secret-free qualification"
            require(context.get("G6_QUALIFICATION") == "success", "secret-free qualification did not succeed")
            receipt["failed_operation"] = "read qualified plan"
            qualified = rt.json_read(context.get("G6_PLAN", ""))
            if operation == "deliver":
                receipt["failed_operation"] = "require scoped Projects App token"
                require(token and (profile != SDK or context.get("G6_MINT") == "success"),
                        "scoped Projects App token unavailable")
        budget = rt.Budget()
        transport = transport or rt.Transport(budget)
        with tempfile.TemporaryDirectory(prefix="g6-owner-", dir=scratch) as temporary:
            root = Path(temporary)
            owner = rt.Git(root / "owner.git", budget)
            owner.init()
            receipt["failed_operation"] = "fetch exact CiCd main"
            require(transport.module(owner, rt.CICD) == source, "owner source is not current exact CiCd main")
            receipt["failed_operation"] = "verify committed owner source and manifest"
            source_root = Path(local_root) if local_root else Path(__file__).resolve().parents[1]
            for path in config["sources"]:
                require((source_root / path).is_file() and not (source_root / path).is_symlink() and
                        (source_root / path).read_bytes() == owner.blob(source, path),
                        "local owner payload differs from exact committed source: " + path)
            if profile == SDK:
                require(all(owner.items(source, path).get(path, ())[:2] == ("100644", "blob") and
                            (source_root / path).resolve() == source_root.resolve() / path
                            for path in SDK_SOURCES), "SDK owner source mode or path changed")
            raw = owner.blob(source, config["manifest"])
            value = manifest(raw, profile)
            if profile == SDK:
                receipt["failed_operation"] = "verify independent SDK evidence"
                sdk_validation(owner, source, value, receipt)
            if profile == "ci-gates":
                receipt["failed_operation"] = "verify exact reviewed module validation proof"
                module_validation(owner.blob(source, GATES_VALIDATION), value)
            receipt["failed_operation"] = "verify source-bound pre-push owner gate"
            require(value["pre_push_gate"] == "reviewed-tree-owner-authorized", "pre-push gate is pending owner decision")
            if profile != SDK:
                exclude_full_writer(owner, source, transport, receipt, "qualification" if operation == "qualify" else "delivery source verification")
            target = Git(root / "projects.git", budget, index=root / "private-index")
            target.init()
            receipt["failed_operation"] = "fetch exact Projects main"
            live = transport.module(target, PROJECTS)
            receipt["observed_main"] = live
            # The base is fetched by exact object id when main is already the
            # delivered child. No checkout, submodule or module command runs.
            if live != value["base_commit"]:
                receipt["failed_operation"] = "verify already delivered exact tree and direct parent"
                require(target.resolve(live + "^{tree}") == value["result_tree"] and
                        parents(target, live) == [value["base_commit"]], "Projects main differs from reviewed base/result")
                target.run("fetch", "--depth=1", "--no-tags", "--no-recurse-submodules",
                           transport.remote(PROJECTS), value["base_commit"])
            receipt["failed_operation"] = "construct exact reviewed proposal"
            tree = proposal(owner, source, target, value, profile)
            binding = plan(source, value, raw, live, profile)
            if profile == SDK:
                binding.update(owner_tree=owner.resolve(source + "^{tree}"),
                               source_hashes={path: digest(owner.blob(source, path)) for path in SDK_SOURCES})
                receipt["plan_sha256"] = canonical_digest(binding)
                sdk_fresh(owner, transport, target, source, live, receipt, operation)
            receipt["plan"] = binding
            if operation != "qualify":
                receipt["failed_operation"] = "verify qualified source/proposal/main binding"
                require(qualified == binding and (profile != SDK or canonical_digest(qualified) == receipt["plan_sha256"]), "qualified source/proposal/main binding mismatch")
                if profile == SDK:
                    sdk_permission(context, receipt)
            if operation == "authorize":
                receipt["status"] = "authorized"
            elif operation == "qualify":
                receipt["status"] = "qualified"
            elif live != value["base_commit"]:
                receipt["failed_operation"] = "reread exact CiCd main before unchanged confirmation"
                require(transport.module(owner, rt.CICD) == source, "CiCd main advanced before unchanged confirmation")
                receipt["failed_operation"] = "reread exact Projects main before unchanged confirmation"
                require(transport.module(target, PROJECTS) == live, "Projects main advanced before unchanged confirmation")
                if profile == SDK:
                    sdk_fresh(owner, transport, target, source, live, receipt, "unchanged")
                    sdk_readback(root, owner, source, transport, live, tree, value, receipt)
                else:
                    exclude_full_writer(owner, source, transport, receipt, "unchanged confirmation")
                    receipt["failed_operation"] = "reread exact Projects main after unchanged exclusion"
                    require(transport.module(target, PROJECTS) == live, "Projects main advanced during unchanged exclusion")
                receipt.update(status="unchanged", delivered_sha=live, delivered_tree=tree)
            else:
                receipt["failed_operation"] = "create direct child commit"
                commit = rt.sha(target.run("commit-tree", tree, "-p", live,
                    data=config["message"]).decode().strip())
                require(parents(target, commit) == [live], "delivery commit parent mismatch")
                receipt.update(candidate_sha=commit, candidate_tree=tree)
                receipt["failed_operation"] = "reread exact CiCd main before push"
                require(transport.module(owner, rt.CICD) == source, "CiCd main advanced before push")
                receipt["failed_operation"] = "reread exact Projects main before push"
                require(transport.module(target, PROJECTS) == live, "Projects main advanced before push")
                if profile == SDK:
                    sdk_fresh(owner, transport, target, source, live, receipt, "before push")
                else:
                    exclude_full_writer(owner, source, transport, receipt, "push")
                    receipt["failed_operation"] = "reread exact Projects main after push exclusion"
                    require(transport.module(target, PROJECTS) == live, "Projects main advanced during push exclusion")
                receipt["failed_operation"] = "git push " + commit + ":refs/heads/main"
                receipt["push_attempted"] = True
                try:
                    code, output = transport.push(target, PROJECTS, commit, token)
                    receipt["push_result"] = ({"exit_code": code} if profile == SDK else
                                              {"exit_code": code, "output": rt.clean(output.decode("utf-8", "replace"))})
                    require(code == 0, "non-forced Projects push failed; remote outcome may be ambiguous; no retry or reapply")
                except Exception:
                    if "push_result" not in receipt and hasattr(target, "push_diagnostics"):
                        receipt["push_result"] = {k: v for k, v in target.push_diagnostics.items() if profile != SDK or k != "output"}
                    try:
                        observed = transport.module(target, PROJECTS)
                        observed_tree = target.resolve(observed + "^{tree}")
                        receipt["observed_main"] = observed
                        receipt["reconciliation"] = {"status": "observed", "main": observed, "tree": observed_tree}
                        if observed == commit and observed_tree == tree:
                            receipt.update(delivered_sha=commit, delivered_tree=tree)
                    except Exception as error:
                        receipt["reconciliation"] = {"status": "unavailable", "reason": rt.clean(error)
                            if isinstance(error, rt.DeliveryError) else type(error).__name__}
                    raise
                receipt["failed_operation"] = "reread Projects main after push"
                observed = transport.module(target, PROJECTS)
                receipt["observed_main"] = observed
                require(observed == commit and target.resolve(observed + "^{tree}") == tree,
                        "Projects main changed after push")
                if profile == SDK:
                    sdk_readback(root, owner, source, transport, commit, tree, value, receipt)
                receipt.update(status="delivered", delivered_sha=commit, delivered_tree=tree)
            receipt["failed_operation"] = None
    except Exception as error:
        receipt["reason"] = rt.clean(error) if isinstance(error, rt.DeliveryError) else "catalog owner operation failed: " + type(error).__name__
    if profile == SDK:
        receipt["finished_at"] = datetime.now(timezone.utc).isoformat()
        if receipt["status"] == "failed" and receipt.get("observed_main") and "reconciliation" not in receipt:
            try:
                with tempfile.TemporaryDirectory(dir=scratch) as fresh:
                    probe = Git(Path(fresh) / "reconcile.git", budget)
                    probe.init()
                    head = transport.module(probe, PROJECTS)
                    receipt["reconciliation"] = {"status": "observed", "main": head, "tree": probe.resolve(head + "^{tree}")}
            except Exception:
                receipt["reconciliation"] = {"status": "unavailable"}
    rt.atomic(Path(report_path), receipt)
    return receipt


def main(argv=None, *, transport=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("qualify", "authorize", "deliver"))
    parser.add_argument("--report", required=True)
    parser.add_argument("--profile", choices=("catalog", "ci-gates", "story-7-1", SDK), default=None)
    args = parser.parse_args(argv)
    context = os.environ.copy()
    tokens = rt.sanitize()
    selected_profile = args.profile if args.profile is not None else (context.get("G6_PROFILE") or "catalog")
    result = execute(args.operation, context, args.report, transport=transport,
                     token=tokens["MODULE_TOKEN"], scratch=context.get("TMPDIR"), profile=selected_profile)
    if args.operation == "qualify" and result["status"] == "qualified" and context.get("GITHUB_OUTPUT"):
        with open(context["GITHUB_OUTPUT"], "a", encoding="utf-8") as stream:
            stream.write("plan=" + json.dumps(result["plan"], separators=(",", ":")) + "\n")
    return 0 if result["status"] in {"qualified", "authorized", "unchanged", "delivered"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
