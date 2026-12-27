#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["Jinja2==3.1.6", "PyYAML==6.0.3", "jsonschema==4.26.0"]
# ///
"""Offline renderer CLI qualification; --lint adds explicit-path online audits."""

from __future__ import annotations

import argparse
from contextlib import contextmanager
import importlib.util
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[2]
FIXTURES = Path(__file__).resolve().parent / "fixtures/render"
LEGACY_TAG = "v6.0.6"
CURRENT_TAG = (ROOT / "builds-version").read_text().strip()
PREPARED_INPUTS_CANDIDATE = None
CURRENT_TEST_DEFAULTS = {"minimumExpectedTests": {}, "failSkips": False}
_CORE_SCHEMA_DEFAULTS = {"solution", "dapr", "browsers", "registry", "hooks", "jobs", "submodules", "tests"}
MANUAL_JOB = {
    "trigger": "manual", "runner": {"group": "private-ephemeral", "labels": ["self-hosted", "linux", "x64"]},
    "environment": "owner-approval", "secrets": ["AUTHORITY_JSON", "CUSTODY_JSON"],
    "preparation": "build-only", "timeoutMinutes": 45,
}
sys.dont_write_bytecode = True


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


renderer = load_module("_cicd_renderer", ROOT / "tools/render.py")
# Rendering and global qualification share the effective permission-union rule.
global_checks = load_module("_cicd_render_global_checks", ROOT / "tools/check_global.py")


def run(arguments, *, cwd=None, input=None, env=None, check=True):
    environment = os.environ.copy()
    environment.update({
        "GIT_AUTHOR_NAME": "Renderer fixture", "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
        "GIT_COMMITTER_NAME": "Renderer fixture", "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
        "GIT_CONFIG_NOSYSTEM": "1", "PYTHONDONTWRITEBYTECODE": "1",
    })
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE", "GIT_PREFIX"):
        environment.pop(key, None)
    if env:
        environment.update(env)
    result = subprocess.run(list(map(str, arguments)), cwd=cwd, input=input,
                            capture_output=True, env=environment, check=False)
    if check and result.returncode:
        raise AssertionError(f"{arguments[0]} failed ({result.returncode}):\n"
                             f"{result.stdout.decode(errors='replace')}\n{result.stderr.decode(errors='replace')}")
    return result


def git(root, *arguments, **kwargs):
    return run(["git", "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false",
                "-C", root, *arguments], **kwargs).stdout


def additive_schema_defaults(tag: str) -> dict:
    schema = json.loads(git(ROOT / "references/Hexalith.Builds", "show",
                            f"{tag}:schemas/hexalith.ci.v1.json"))
    return {name: spec["default"] for name, spec in schema["properties"].items()
            if "default" in spec and name not in _CORE_SCHEMA_DEFAULTS}


MANAGED_DOCS_DEFAULTS = {"docs": "warn", "readmeSamples": False, "docsSuppressions": []}
CURRENT_DEFAULTS = additive_schema_defaults(CURRENT_TAG) | MANAGED_DOCS_DEFAULTS


def file_bytes(root: Path) -> dict[str, bytes]:
    return {path.relative_to(root).as_posix(): path.read_bytes()
            for path in root.rglob("*") if path.is_file() and ".git" not in path.relative_to(root).parts}


class Workspace:
    def __init__(self, root: Path, *, tag: str = CURRENT_TAG):
        self.root = root
        self.builds = root / "references/Hexalith.Builds"
        self.tag = tag
        self.builds.parent.mkdir(parents=True)
        run(["git", "clone", "--quiet", "--shared", "--no-checkout",
             ROOT / "references/Hexalith.Builds", self.builds])
        shutil.copytree(ROOT / "templates", root / "templates")
        (root / "setup").mkdir()
        (root / "setup/README.md").write_text("Fixture registry only.\n")
        (root / "builds-version").write_text(self.tag + "\n")
        (root / "rendered").mkdir()
        (root / "rendered/.gitkeep").write_bytes(b"")

    def setup(self, fixture="minimal", name="Hexalith.Fixture"):
        path = self.root / f"setup/{name}.yml"
        shutil.copyfile(FIXTURES / f"{fixture}.yml", path)
        return path

    def document(self, document, name="Hexalith.Fixture"):
        path = self.root / f"setup/{name}.yml"
        path.write_text(json.dumps(document, ensure_ascii=True) + "\n", encoding="utf-8")
        return path

    def cli(self, *arguments, check=True, cwd=None, env=None, script=None):
        return run([sys.executable, "-I", script or ROOT / "tools/render.py",
                    "--project-root", self.root, *arguments], cwd=cwd, env=env, check=check)

    def output(self, relative, name="Hexalith.Fixture"):
        return self.root / "rendered" / name / relative

    def json(self, relative=".github/hexalith-ci.json", name="Hexalith.Fixture"):
        return json.loads(self.output(relative, name).read_bytes())

    def yaml(self, relative, name="Hexalith.Fixture"):
        return renderer.yaml_document(self.output(relative, name).read_bytes(), relative)

    def select_tag(self, tag):
        """Select a real local release object without synthesizing its reader."""
        self.tag = tag
        (self.root / "builds-version").write_text(tag + "\n")

    def change_tag(self, changes: dict[str, bytes | None], *, move_tag=True):
        """Create local Git-object fixtures without reading or changing a checkout."""
        with tempfile.TemporaryDirectory(prefix="render-index-") as directory:
            index = Path(directory) / "index"
            environment = {"GIT_INDEX_FILE": str(index)}
            git(self.builds, "read-tree", self.tag, env=environment)
            for path, data in changes.items():
                if data is None:
                    git(self.builds, "update-index", "--force-remove", "--", path, env=environment)
                else:
                    oid = git(self.builds, "hash-object", "-w", "--stdin", input=data).decode().strip()
                    git(self.builds, "update-index", "--add", "--cacheinfo", "100644", oid, path, env=environment)
            tree = git(self.builds, "write-tree", env=environment).decode().strip()
            commit = git(self.builds, "commit-tree", tree, "-p", self.tag,
                         input=b"Synthetic contract fixture\n").decode().strip()
            git(self.builds, "update-ref", "refs/heads/fixture", commit)
            git(self.builds, "symbolic-ref", "HEAD", "refs/heads/fixture")
            if move_tag:
                git(self.builds, "update-ref", f"refs/tags/{self.tag}", commit)
            return commit


@contextmanager
def workspace(*, tag: str = CURRENT_TAG):
    with tempfile.TemporaryDirectory(prefix="hexalith-render-fixture-") as directory:
        yield Workspace(Path(directory), tag=tag)


class RenderTests(unittest.TestCase):
    def test_candidate_caller_requires_independent_opt_in(self):
        with workspace() as fixture:
            fixture.setup()
            fixture.cli()
            ordinary = file_bytes(fixture.output(""))
            option = {"module": "orders"}
            fixture.document({"candidate": option})
            self.assertNotEqual(fixture.cli(check=False).returncode, 0)
            privileged = {"permissions": renderer.CANDIDATE_PERMISSIONS, "runs-on": "ubuntu-latest"}
            api = {"on": {"workflow_call": {"inputs": {"candidate-module": {"type": "string", "required": True}}}},
                   "permissions": {}, "jobs": {"issue": privileged | {"environment": "candidate-policy"}}}
            isolated = {"permissions": {"contents": "read"}, "runs-on": "ubuntu-latest"}
            consumer = {"on": {"workflow_call": {}}, "permissions": {},
                        "jobs": {"isolated": isolated, "integration": privileged | {"needs": "isolated"}}}
            entry = {"ModuleId": "orders", "PullRequests": False, "ReleaseActorId": 2, "ReviewerId": 1,
                     "IsolatedProjects": ["tests/Orders.csproj"], "ToolVersion": "7.0.0", "Artifacts": [{"Id": "Orders"}]}
            def enrollment(value):
                return json.dumps({"Hexalith/Hexalith.Fixture": value}).encode()
            inputs = {
                renderer.CANDIDATE_API[0]: json.dumps(api).encode(),
                renderer.CANDIDATE_API[1]: json.dumps(consumer).encode(),
                renderer.CANDIDATE_ROOT + "candidate-caller.yml.in": (fixture.root / "templates" / renderer.CANDIDATE).read_bytes(),
                renderer.CANDIDATE_ROOT + "candidate-enrollment.json": enrollment(entry),
            }
            fixture.change_tag(inputs)
            fixture.document({"candidate": option})
            fixture.cli()
            with renderer.pinned_contract(fixture.root) as contract:
                global_checks.check_documents(fixture.root, renderer.registry(fixture.root), contract)
            files = file_bytes(fixture.output(""))
            data = files.pop(".github/workflows/candidate.yml")
            self.assertEqual(files, ordinary)
            self.assertNotIn(b"pull_request:", data)
            self.assertEqual(data.count(b"id-token: write"), 2)
            self.assertNotIn(b"secrets:", data)
            for change in (None, True, {}, option | {"module": "another"}, option | {"release": "main"},
                           option | {"commit": "f" * 40}, option | {"extra": True}):
                fixture.document({"candidate": change})
                self.assertNotEqual(fixture.cli(check=False).returncode, 0)
            fixture.document({"candidate": option})
            enroll = renderer.CANDIDATE_ROOT + "candidate-enrollment.json"
            inputs[enroll] = enrollment(entry | {"PullRequests": True})
            fixture.change_tag(inputs)
            fixture.document({"candidate": option})
            fixture.cli()
            self.assertIn("pull_request", fixture.yaml(".github/workflows/candidate.yml")["on"])
            for job in (isolated | {"permissions": renderer.CANDIDATE_PERMISSIONS},
                        isolated | {"strategy": {"matrix": {"version": [1, 2]}}}):
                consumer["jobs"]["isolated"] = job
                fixture.change_tag({renderer.CANDIDATE_API[1]: json.dumps(consumer).encode()})
                fixture.document({"candidate": option})
                self.assertNotEqual(fixture.cli(check=False).returncode, 0)
            for invalid in ({"ReviewerId": True}, {"ToolVersion": "latest"}, {"Artifacts": []}):
                fixture.change_tag(inputs | {enroll: enrollment(entry | invalid)})
                fixture.document({"candidate": option})
                self.assertNotEqual(fixture.cli(check=False).returncode, 0)
            fixture.change_tag(inputs)
            fixture.document({"candidate": option})
            path = fixture.root / "templates" / renderer.CANDIDATE
            path.write_bytes(path.read_bytes() + b"# drift\n")
            self.assertNotEqual(fixture.cli(check=False).returncode, 0)
            fixture.setup()
            fixture.cli()
            self.assertEqual(file_bytes(fixture.output("")), ordinary)


    def test_reader_backfill_requires_support_and_separates_build_from_publication(self):
        module = "Hexalith.Tenants"
        policy = "Github/lib/tenants-api-backfill.json"
        reader = {"repository": "Hexalith/Hexalith.Tenants", "version": "8.2.0",
                  "sha": "8e5b12d4081e4c1ce9695d299fd028054745fcda",
                  "project": "src/Hexalith.Tenants.Api/Hexalith.Tenants.Api.csproj",
                  "container": "tenants-api", "runtimes": "linux-x64"}
        with workspace() as fixture:
            fixture.document({"solution": "Hexalith.Tenants.slnx", "containerBackfill": True}, module)
            fixture.change_tag({policy: None})
            self.assertIn(b"reviewed API backfill support", fixture.cli(check=False).stderr)
            fixture.change_tag({policy: json.dumps({**reader, "container": "tenants"}).encode()})
            self.assertIn(b"unexpected Tenants API backfill target", fixture.cli(check=False).stderr)
            commit = fixture.change_tag({policy: json.dumps(reader).encode()})
            fixture.cli()
            with renderer.pinned_contract(fixture.root) as contract:
                global_checks.check_interfaces(fixture.root, module, contract)
            document = fixture.yaml(".github/workflows/container-backfill.yml", module)
            inputs = document["on"]["workflow_dispatch"]["inputs"]
            self.assertEqual(set(inputs), {"phase", "artifact-id", "artifact-digest", "artifact-run"})
            self.assertEqual(inputs["phase"]["options"], ["build", "publish"])
            self.assertEqual(set(document["on"]), {"workflow_dispatch"})
            self.assertEqual(set(document["jobs"]), {"backfill", "publish"})
            build, publish = document["jobs"]["backfill"], document["jobs"]["publish"]
            self.assertEqual(build["permissions"], {"contents": "read"})
            self.assertNotIn("secrets", build)
            self.assertNotIn("environment", build)
            self.assertNotIn("needs", publish)
            self.assertEqual(publish["environment"], "hexalith-release")
            self.assertEqual(publish["permissions"], {"contents": "read", "actions": "read"})
            for phase, job in (("build", build), ("publish", publish)):
                self.assertIn("github.ref == 'refs/heads/main'", job["if"])
                self.assertIn("github.ref_protected", job["if"])
                self.assertIn("github.run_attempt == '1'", job["if"])
                self.assertIn(f"inputs.phase == '{phase}'", job["if"])
            action, = publish["steps"]
            self.assertNotIn("secrets.", json.dumps(build))
            self.assertNotIn("secrets.HEXALITH_REGISTRY_", json.dumps(document))
            self.assertEqual(json.dumps(document).count("secrets."), 1)
            self.assertEqual(action["with"]["registry-username"], "hexalith-tenants-api-backfill")
            self.assertEqual(action["with"]["registry-password"],
                             "${{ secrets.HEXALITH_TENANTS_API_BACKFILL_PASSWORD }}")
            release = fixture.yaml(".github/workflows/release.yml", module)
            self.assertNotIn("BACKFILL", json.dumps(release))
            self.assertEqual(release["jobs"]["publish"]["environment"], "hexalith-release")
            for field in ("username", "password"):
                self.assertEqual(release["jobs"]["publish"]["steps"][-1]["with"]["registry-" + field],
                                 "${{ secrets.HEXALITH_REGISTRY_" + field.upper() + " }}")
            self.assertEqual(build["with"]["project"], reader["project"])
            for step in (build, action):
                self.assertTrue(step["uses"].endswith("@" + commit))
                self.assertEqual(step["with"]["container-repository"], reader["container"])
                for key in ("sha", "version", "runtimes"):
                    self.assertEqual(step["with"][key], reader[key])
            for key in ("artifact-id", "artifact-digest", "artifact-run"):
                self.assertEqual(action["with"][key], "${{ inputs." + key + " }}")
                self.assertIn(f"inputs.{key} != ''", publish["if"])
                self.assertIn(f"inputs.{key} == ''", build["if"])

    def test_bump_writer_matches_v610_defaults_for_historical_registry(self):
        writer = load_module("_render_bump_runtime", ROOT / "tools/bump_runtime.py")
        # Exact setup/*.yml contents at CiCd 87de2b565d5896d7a24d31d065e02f033e5a4adf.
        setups = {
            "Hexalith.AI.Tools": ("948f5fe8202ca7f2298a1c8a58313ebe0bf214a6", b"solution: none\n"),
            "Hexalith.Commons": ("e88d5d75586650dad2aa96e8fb1badb06e4d9e41",
                                 b"solution: Hexalith.Commons.slnx\nhooks: [after-unit-tests]\n"),
            "Hexalith.PolymorphicSerializations": ("4e64c1c3d39427358fef5d923b54a519eeefb857",
                                                   b"solution: Hexalith.PolymorphicSerializations.slnx\n"),
        }
        releases = json.loads((FIXTURES.parent / "builds-releases.json").read_bytes())
        old_release, new_release = releases["renderer"], releases["bumpDefaults"]
        new_tag = new_release["tag"]
        additions = {"ciTimeoutMinutes": 30, "npmWorkspaces": [], "dotnetTools": False,
                     "moduleManifest": None, "windowsCheckout": None, "publishedBuilds": None, "buildProjects": []}
        test_additions = {"minimumExpectedTests": {}, "failSkips": False}
        with workspace(tag=old_release["tag"]) as fixture:
            for release in (old_release, new_release):
                commit = git(fixture.builds, "rev-parse", release["tag"] + "^{commit}").decode().strip()
                self.assertEqual(release["commit"], commit)
            for name, (blob_id, contents) in setups.items():
                self.assertEqual(blob_id, git(fixture.builds, "hash-object", "--stdin", input=contents).decode().strip(), name)
                (fixture.root / "setup" / (name + ".yml")).write_bytes(contents)
            fixture.cli()
            before = {name: fixture.json(name=name) for name in setups}
            fixture.select_tag(new_tag)
            fixture.cli()
            schema = json.loads(git(fixture.builds, "show", f"{new_tag}:schemas/hexalith.ci.v1.json"))
            for name, original in before.items():
                with self.subTest(module=name):
                    actual = fixture.json(name=name)
                    self.assertEqual(actual.keys() - original.keys(), set(additions))
                    self.assertEqual(actual["tests"].keys() - original["tests"].keys(), set(test_additions))
                    original["buildsTag"] = new_tag
                    expected = original | additions | {"tests": original["tests"] | test_additions}
                    # JSON text comparisons distinguish false, 0, and 0.0 at any depth.
                    self.assertEqual(json.dumps(actual, sort_keys=True), json.dumps(expected, sort_keys=True))
                    independent = writer.add_defaults(original, schema, schema)
                    self.assertEqual(json.dumps(actual, sort_keys=True), json.dumps(independent, sort_keys=True))

    def execution_config(self, jobs):
        return {"jobs": jobs, "buildsTag": "v9.8.7", "solution": "Fixture.slnx", "registry": False,
                "submodules": [], "tests": {}}

    def test_tagged_platform_prerequisite_schema_reader_and_defaults_round_trip(self):
        with workspace() as fixture:
            fixture.document({"solution": "Fixture.slnx"})
            fixture.cli()
            self.assertIsNone(fixture.json()["publishedBuilds"])
            self.assertEqual([], fixture.json()["buildProjects"])
            declaration = {"id": "sdk-420", "project": "compat/Consumer.csproj",
                "versions": {"HexalithEventStoreVersion": "4.2.0"}}
            fixture.document({"solution": "Fixture.slnx", "publishedBuilds": "eng/tuple.json", "buildProjects": [declaration]})
            fixture.cli()
            self.assertEqual([declaration], fixture.json()["buildProjects"])
            self.assertEqual("eng/tuple.json", fixture.json()["publishedBuilds"])
            before = fixture.output(".github/hexalith-ci.json").read_bytes()
            fixture.document({"solution": "Fixture.slnx", "publishedBuilds": "eng/tuple.json", "buildProjects": [
                dict(declaration, versions={"NuGetAudit": "false"})]})
            self.assertNotEqual(0, fixture.cli(check=False).returncode)
            self.assertEqual(before, fixture.output(".github/hexalith-ci.json").read_bytes())

    def test_tagged_prepared_inputs_round_trip_and_old_tag_rejection(self):
        def image(name, char):
            return f"docker.io/library/{name}@sha256:{char * 64}"
        project = "test/Product.Tests.csproj"
        options = {
            "tests": {
                "debugSource": {"testProject": project, "submodules": ["references/Source"]},
                "reports": {"coverage": {"projects": [project], "collector": "coverlet-mtp",
                                         "filters": {"excludeByFile": ["**/obj/**"], "skipAutoProps": True}}},
            },
            "prerequisites": {"rollout": {"nodeImage": image("node", "a"), "sqlImage": image("sql", "b"),
                                          "runtimeImages": [image("runtime", "c")]}},
            "preparedOci": [{"id": "sample", "project": "src/Server.csproj", "dockerAmd64": True}],
        }
        default = {"solution": "Fixture.slnx"}
        old_reject_cases = {
            "tests.debugSource": {"tests": {"debugSource": options["tests"]["debugSource"]}},
            "tests.reports.coverage.collector": {"tests": {"reports": {"coverage": {
                "projects": [project], "collector": "coverlet-mtp"}}}},
            "tests.reports.coverage.filters": {"tests": {"reports": {"coverage": {
                "projects": [project], "filters": options["tests"]["reports"]["coverage"]["filters"]}}}},
            "prerequisites.rollout": {"prerequisites": options["prerequisites"]},
            "preparedOci": {"preparedOci": options["preparedOci"]},
        }
        with workspace(tag="v6.13.0") as fixture:
            fixture.document(default)
            fixture.cli()
            old_config = fixture.json()
            before = file_bytes(fixture.root / "rendered")
            for label, override in old_reject_cases.items():
                with self.subTest(old_rejects=label):
                    fixture.document(default | override)
                    self.assertNotEqual(0, fixture.cli(check=False).returncode)
                    self.assertEqual(before, file_bytes(fixture.root / "rendered"))
            if PREPARED_INPUTS_CANDIDATE is not None:
                candidate_repository, candidate_tag = PREPARED_INPUTS_CANDIDATE
                # Only test from a disposable repository's explicitly selected
                # Git tag. Never use a candidate's mutable working files.
                git(fixture.builds, "fetch", "--no-tags", str(Path(candidate_repository).resolve()),
                    f"refs/tags/{candidate_tag}:refs/tags/{candidate_tag}")
                fixture.select_tag(candidate_tag)
            else:
                fixture.select_tag(CURRENT_TAG)
                schema = json.loads(git(fixture.builds, "show", f"{CURRENT_TAG}:schemas/hexalith.ci.v1.json"))
                if "preparedOci" not in schema["properties"]:
                    return  # Until the released pin exists, CI exercises the old-tag refutation.
            fixture.document(default)
            fixture.cli()
            properties = json.loads(git(fixture.builds, "show", f"{fixture.tag}:schemas/hexalith.ci.v1.json"))["properties"]
            additions = {k: v for k, v in MANAGED_DOCS_DEFAULTS.items() if k in properties}
            self.assertEqual(old_config | additions | {"buildsTag": fixture.tag}, fixture.json())
            caller_path = ".github/workflows/ci.yml"
            default_caller = fixture.output(caller_path).read_bytes()
            fixture.document(default | options)
            fixture.cli()
            output = fixture.json()
            self.assertEqual(options["tests"]["debugSource"], output["tests"]["debugSource"])
            self.assertEqual(options["tests"]["reports"], output["tests"]["reports"])
            self.assertEqual(options["prerequisites"], output["prerequisites"])
            self.assertEqual(options["preparedOci"], output["preparedOci"])
            self.assertEqual(default_caller, fixture.output(caller_path).read_bytes())
            fixture.cli("--check")

    def test_native_build_reuse_defaults_false_and_requires_a_module_manifest(self):
        with workspace() as fixture:
            fixture.setup()
            fixture.cli()
            schema = json.loads(git(fixture.builds, "show", f"{fixture.tag}:schemas/hexalith.ci.v1.json"))
            if "nativeBuildReuse" not in schema["properties"]:
                self.assertNotIn("nativeBuildReuse", fixture.json())
                fixture.document({"nativeBuildReuse": True})
                self.assert_failure_unchanged(fixture, contains="nativeBuildReuse")
                return
            self.assertFalse(fixture.json()["nativeBuildReuse"])
            fixture.document({"nativeBuildReuse": True})
            self.assert_failure_unchanged(fixture, contains="moduleManifest")
            fixture.document({"solution": "Fixture.slnx", "moduleManifest": "module.json",
                              "nativeBuildReuse": True})
            fixture.cli()
            self.assertTrue(fixture.json()["nativeBuildReuse"])
            self.assertEqual("module.json", fixture.json()["moduleManifest"])

    def test_linux_matrix_is_fresh_jobs_with_independent_setup_and_json_parameters(self):
        config = self.execution_config({"routes": {"runner": "ubuntu-latest", "timeoutMinutes": 90,
            "matrix": {"include": [{"id": "route-a"}, {"id": "route-b", "engine": "firefox"}]}, "maxParallel": 2}})
        legacy, jobs, qualification = renderer.execution_jobs(config, {})
        self.assertEqual({}, legacy)
        self.assertEqual({}, qualification)
        job = jobs["custom-routes"]
        self.assertEqual(["ci"], job["needs"])
        self.assertEqual(90, job["timeout-minutes"])
        self.assertEqual("ubuntu-latest", job["runs-on"])
        self.assertFalse(job["strategy"]["fail-fast"])
        self.assertEqual(2, job["strategy"]["max-parallel"])
        self.assertEqual({"job-name": "routes"}, job["steps"][0]["with"])
        self.assertEqual("${{ toJSON(matrix) }}", job["steps"][1]["env"]["HEXALITH_JOB_PARAMETERS"])
        self.assertEqual({"contents": "read"}, job["permissions"])

    def test_linux_published_builds_custom_job_binds_tooling_before_prepare(self):
        config = self.execution_config({"platform-parity": {"runner": "ubuntu-latest", "timeoutMinutes": 180,
            "setup": {"dapr": True}}})
        config["publishedBuilds"] = "eng/published-builds.json"
        pin = "actions/checkout@" + "a" * 40
        _, jobs, _ = renderer.execution_jobs(config, {}, published_builds_checkout=pin)
        steps = jobs["custom-platform-parity"]["steps"]
        self.assertEqual(pin, steps[0]["uses"])
        self.assertEqual({"submodules": False, "persist-credentials": False}, steps[0]["with"])
        self.assertIn("published_builds.prepare", steps[1]["run"])
        self.assertIn("HexalithBuildsPublishedToolRoot", steps[1]["run"])
        self.assertNotIn("Configuration", steps[1]["run"])
        self.assertNotIn("${{", steps[1]["run"])
        self.assertEqual("Hexalith/Hexalith.Builds/Github/prepare@v9.8.7", steps[2]["uses"])
        self.assertEqual("./.github/actions/platform-parity", steps[3]["uses"])
        _, jobs, _ = renderer.execution_jobs(config, {})
        self.assertEqual(["uses", "with"], list(jobs["custom-platform-parity"]["steps"][0]))
        self.assertEqual(2, len(jobs["custom-platform-parity"]["steps"]))
        config["publishedBuilds"] = None
        _, jobs, _ = renderer.execution_jobs(config, {}, published_builds_checkout=pin)
        self.assertEqual(2, len(jobs["custom-platform-parity"]["steps"]))
        windows = self.execution_config({"parity": {"runner": "windows-latest"}})
        windows["publishedBuilds"] = "eng/published-builds.json"
        legacy, jobs, _ = renderer.execution_jobs(windows, {}, published_builds_checkout=pin)
        self.assertEqual({}, jobs)
        self.assertEqual({"runner": "windows-latest"}, legacy["parity"])

    def test_works_parity_isolates_only_the_ci_proof_after_shared_prepare(self):
        config = self.execution_config({"platform-parity": {"runner": "ubuntu-latest"},
                                        "other": {"runner": "ubuntu-latest"}})
        pin = "actions/setup-dotnet@" + "a" * 40
        prepare = {"runs": {"steps": [{"uses": pin}, {"uses": pin}]}}
        _, baseline, _ = renderer.execution_jobs(config, {})
        _, jobs, _ = renderer.execution_jobs(config, {}, works_prepare=prepare)
        self.assertEqual(baseline["custom-other"], jobs["custom-other"])
        shared, install, verify, action = jobs["custom-platform-parity"]["steps"]
        self.assertEqual(baseline["custom-platform-parity"]["steps"][0], shared)
        self.assertEqual(pin, install["uses"])
        self.assertEqual({"dotnet-version": "11.0.101", "skip-lts-prepass": True}, install["with"])
        self.assertEqual(install["with"]["dotnet-version"], verify["env"]["EXPECTED_SDK"])
        self.assertEqual(install["env"]["DOTNET_INSTALL_DIR"], action["env"]["DOTNET_ROOT_X64"])
        self.assertEqual("./.github/actions/platform-parity", action["uses"])
        config["jobs"]["platform-parity"]["trigger"] = "nightly"
        self.assertEqual(renderer.execution_jobs(config, {}),
                         renderer.execution_jobs(config, {}, works_prepare=prepare))

    def test_works_parity_refuses_missing_mutable_or_conflicting_setup_pins(self):
        for revisions in ([], ["v6"], ["a" * 40, "b" * 40]):
            steps = [{"uses": "actions/setup-dotnet@" + ref} for ref in revisions]
            with self.subTest(revisions=revisions), self.assertRaisesRegex(renderer.RenderError, "setup-dotnet"):
                renderer.works_parity_sdk_steps({"runs": {"steps": steps}})

    def test_works_parity_verifies_sdk_selection_outside_the_checkout(self):
        pin = "actions/setup-dotnet@" + "a" * 40
        _, verify = renderer.works_parity_sdk_steps({"runs": {"steps": [{"uses": pin}]}})
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            checkout, sdk = root / "checkout", root / "works-parity-dotnet"
            checkout.mkdir()
            sdk.mkdir()
            (checkout / "global.json").write_text(json.dumps({"sdk": {"version": "11.0.100", "rollForward": "latestPatch"}}))
            executable = sdk / "dotnet"
            executable.write_text('#!/bin/bash\nif [[ "$PWD" == "$RUNNER_TEMP" ]]; then echo "$SCRATCH"; '
                                  'else echo 11.0.101; fi\n')
            executable.chmod(0o755)
            env = {**verify["env"], "RUNNER_TEMP": str(root), "DOTNET_ROOT": str(sdk),
                   "PATH": str(sdk) + os.pathsep + os.environ["PATH"], "SCRATCH": "11.0.101"}
            command = ["bash", "-c", verify["run"]]
            run(command, cwd=checkout, env=env)
            for mismatch in ({"SCRATCH": "11.0.100"}, {"DOTNET_ROOT": str(root)}):
                result = run(command, cwd=checkout, env=env | mismatch, check=False)
                self.assertNotEqual(0, result.returncode)
            for version, roll in (("11.0.100", "disable"), ("11.0.200", "latestPatch")):
                (checkout / "global.json").write_text(json.dumps({"sdk": {"version": version, "rollForward": roll}}))
                self.assertNotEqual(0, run(command, cwd=checkout, env=env, check=False).returncode)

    def test_current_contract_binds_published_builds_before_linux_custom_prepare(self):
        with workspace() as fixture, renderer.pinned_contract(fixture.root) as contract:
            fixture.document({"solution": "Fixture.slnx", "publishedBuilds": "eng/tuple.json",
                              "jobs": {"platform-parity": {"runner": "ubuntu-latest",
                                                           "timeoutMinutes": 180, "setup": {"dapr": True}}}})
            fixture.cli()
            self.assertIn("Github/prepare/prepare_linux.py", renderer.EXPORT_PATHS)
            steps = fixture.yaml(".github/workflows/ci.yml")["jobs"]["custom-platform-parity"]["steps"]
            if renderer.linux_prepare_binds_published_builds(contract.root):
                self.assertEqual(2, len(steps))
                self.assertTrue(steps[0]["uses"].endswith("/Github/prepare@" + contract.tag))
            else:
                self.assertEqual(4, len(steps))
                self.assertEqual(renderer.prepare_checkout_pin(contract.root), steps[0]["uses"])
                self.assertIn("published_builds.prepare", steps[1]["run"])
                self.assertTrue(steps[2]["uses"].endswith("/Github/prepare@" + contract.tag))
                self.assertEqual("./.github/actions/platform-parity", steps[3]["uses"])

    def test_mutation_uses_the_selected_contract_resource_bytes_and_dependency_results(self):
        config = self.execution_config({
            "workers": {"runner": "ubuntu-24.04", "trigger": "nightly", "timeoutMinutes": 360,
                        "resourceProfile": "mutation", "matrix": {"include": [{"id": "happy"}, {"id": "error"}]}},
            "aggregate": {"runner": "ubuntu-24.04", "trigger": "nightly", "needs": ["workers"],
                          "runAfterFailure": True}})
        profile = {"container": {"image": "ghcr.io/example/sdk@sha256:" + "a" * 64,
                                 "options": "--cpus=4 --memory=10g --memory-swap=10g"}, "env": {"DOTNET_PROCESSOR_COUNT": "2"}}
        _, ci, jobs = renderer.execution_jobs(config, {"x-resource-profiles": {"mutation": profile}})
        self.assertEqual({}, ci)
        self.assertEqual(profile["container"], jobs["custom-workers"]["container"])
        self.assertEqual(profile["env"], jobs["custom-workers"]["env"])
        self.assertEqual(360, jobs["custom-workers"]["timeout-minutes"])
        self.assertEqual({"contents": "read"}, jobs["custom-workers"]["permissions"])
        self.assertEqual({"contents": "read"}, jobs["custom-aggregate"]["permissions"])
        self.assertEqual(["custom-workers"], jobs["custom-aggregate"]["needs"])
        self.assertIn("!cancelled()", jobs["custom-aggregate"]["if"])
        self.assertEqual("${{ toJSON(needs) }}", jobs["custom-aggregate"]["steps"][1]["env"]["HEXALITH_JOB_NEEDS"])
        mutation_aggregate = self.execution_config({
            "workers": {"runner": "ubuntu-24.04", "trigger": "nightly", "timeoutMinutes": 360,
                        "resourceProfile": "mutation", "matrix": {"include": [{"id": "happy"}]}},
            "aggregate": {"runner": "ubuntu-24.04", "trigger": "nightly", "needs": ["workers"],
                          "resourceProfile": "mutation", "runAfterFailure": True}})
        _, _, agg_jobs = renderer.execution_jobs(mutation_aggregate, {"x-resource-profiles": {"mutation": profile}})
        self.assertEqual({"contents": "read"}, agg_jobs["custom-workers"]["permissions"])
        self.assertEqual({"contents": "read", "actions": "read"}, agg_jobs["custom-aggregate"]["permissions"])
        with self.assertRaisesRegex(renderer.RenderError, "resource profile"):
            renderer.execution_jobs(config, {})

    def test_private_qualification_is_main_manual_only_with_action_step_secrets(self):
        runner = {"group": "azure-private", "labels": ["self-hosted", "linux", "x64"]}
        config = self.execution_config({"azure": {"runner": runner, "trigger": "manual", "environment": "azure-conformance",
            "secrets": {"AUTHORITY_JSON": "PAYLOAD_AZURE_AUTHORITY_JSON"}}})
        _, ci, jobs = renderer.execution_jobs(config, {})
        self.assertFalse(ci)
        job = jobs["custom-azure"]
        self.assertEqual(["qualification-ci"], job["needs"])
        self.assertIn("needs.qualification-ci.result == 'success'", job["if"])
        self.assertEqual("Hexalith/Hexalith.Builds/.github/workflows/ci.yml@v9.8.7", jobs["qualification-ci"]["uses"])
        self.assertEqual(runner, job["runs-on"])
        self.assertEqual("azure-conformance", job["environment"])
        self.assertIn("github.ref == 'refs/heads/main'", job["if"])
        self.assertIn("github.event_name == 'workflow_dispatch'", job["if"])
        self.assertIn("inputs.authority-sha256 != ''", jobs["qualification-ci"]["if"])
        self.assertIn("inputs.authority-sha256 != ''", job["if"])
        self.assertNotIn("env", job)
        self.assertNotIn("env", job["steps"][0])
        self.assertEqual({"environment": "preserve", "authority-sha256": "${{ inputs.authority-sha256 }}",
                          "source-sha": "${{ needs.qualification-ci.outputs.source-sha }}"}, job["steps"][0]["with"])
        self.assertEqual("${{ secrets.PAYLOAD_AZURE_AUTHORITY_JSON }}", job["steps"][1]["env"]["AUTHORITY_JSON"])

    def test_legacy_private_array_form_keeps_the_same_green_source_and_preserved_fixture(self):
        config = self.execution_config({"azure": {"runner": {"group": "private-ephemeral", "labels": ["self-hosted", "linux", "x64"]},
            "trigger": "manual", "environment": "owner-approval", "preparation": "build-only", "timeoutMinutes": 180,
            "secrets": ["AUTHORITY_JSON", "CUSTODY_JSON"]}})
        _, ci, jobs = renderer.execution_jobs(config, {})
        self.assertFalse(ci)
        job = jobs["custom-azure"]
        self.assertEqual(180, job["timeout-minutes"])
        self.assertEqual(["qualification-ci"], job["needs"])
        self.assertEqual("preserve", job["steps"][0]["with"]["environment"])
        for name in ("AUTHORITY_JSON", "CUSTODY_JSON"):
            self.assertEqual("${{ secrets." + name + " }}", job["steps"][1]["env"][name])
        self.assertNotIn("env", job["steps"][0])
        self.assertIn('"azure"', jobs["qualification-ci"]["if"])

    def eval_qualification_if(self, expression: str, *, ref: str = "refs/heads/main",
                              event_name: str = "workflow_dispatch", job: str = "",
                              authority_sha256: str = "", ci_result: str = "success",
                              cancelled: bool = False) -> bool:
        """Evaluate the closed subset of GitHub Actions expressions used by qualification jobs."""
        text = expression.strip()
        self.assertTrue(text.startswith("${{") and text.endswith("}}"), f"unexpected expression: {expression}")
        body = text[3:-2].strip()
        token_pattern = r"&&|\|\||==|!=|!|\(|\)|,|'[^']*'|contains|fromJSON|cancelled|[A-Za-z0-9_.-]+"
        tokens = re.findall(token_pattern, body)
        self.assertEqual(body, "".join(re.findall(r"\s+|" + token_pattern, body)),
                         f"unparsed expression tokens: {expression}")
        position = 0
        values = {
            "github.ref": ref,
            "github.event_name": event_name,
            "inputs.job": job,
            "inputs.authority-sha256": authority_sha256,
            "needs.qualification-ci.result": ci_result,
        }

        def parse_or():
            nonlocal position
            left = parse_and()
            while position < len(tokens) and tokens[position] == "||":
                position += 1
                right = parse_and()
                left = bool(left or right)
            return left

        def parse_and():
            nonlocal position
            left = parse_not()
            while position < len(tokens) and tokens[position] == "&&":
                position += 1
                right = parse_not()
                left = bool(left and right)
            return left

        def parse_not():
            nonlocal position
            if tokens[position] == "!":
                position += 1
                return not parse_not()
            return parse_comparison()

        def parse_comparison():
            nonlocal position
            left = parse_primary()
            if position < len(tokens) and tokens[position] in ("==", "!="):
                op = tokens[position]
                position += 1
                right = parse_primary()
                return (left == right) if op == "==" else (left != right)
            return left

        def parse_primary():
            nonlocal position
            token = tokens[position]
            if token == "(":
                position += 1
                value = parse_or()
                self.assertEqual(")", tokens[position])
                position += 1
                return value
            if token == "cancelled":
                self.assertEqual(["cancelled", "(", ")"], tokens[position:position + 3])
                position += 3
                return cancelled
            if token == "contains":
                self.assertEqual("(", tokens[position + 1])
                position += 2
                haystack = parse_primary()
                self.assertEqual(",", tokens[position])
                position += 1
                needle = parse_primary()
                self.assertEqual(")", tokens[position])
                position += 1
                return needle in haystack
            if token == "fromJSON":
                self.assertEqual("(", tokens[position + 1])
                position += 2
                raw = parse_primary()
                self.assertEqual(")", tokens[position])
                position += 1
                return json.loads(raw)
            if token.startswith("'") and token.endswith("'"):
                position += 1
                return token[1:-1]
            self.assertIn(token, values, f"unexpected identifier {token!r} in {expression}")
            position += 1
            return values[token]

        result = bool(parse_or())
        self.assertEqual(len(tokens), position, f"trailing tokens in {expression}")
        return result

    def test_private_manual_aggregate_closure_runs_green_ci_before_private_workers(self):
        config = self.execution_config({"private": {"runner": {"group": "private", "labels": ["self-hosted", "linux", "x64"]},
            "trigger": "manual", "environment": "approval"}, "aggregate": {"runner": "ubuntu-latest", "trigger": "manual",
            "needs": ["private"], "runAfterFailure": True}})
        _, _, jobs = renderer.execution_jobs(config, {})
        self.assertIn('"aggregate"', jobs["qualification-ci"]["if"])
        self.assertIn("inputs.authority-sha256 != ''", jobs["qualification-ci"]["if"])
        self.assertIn('"aggregate"', jobs["custom-private"]["if"])
        self.assertIn("inputs.authority-sha256 != ''", jobs["custom-aggregate"]["if"])
        self.assertEqual(["custom-private"], jobs["custom-aggregate"]["needs"])
        # Empty authority-sha256 skips qualification-ci, custom-private, and even runAfterFailure custom-aggregate.
        for target in ("private", "aggregate"):
            self.assertFalse(self.eval_qualification_if(jobs["qualification-ci"]["if"], job=target, authority_sha256=""))
            self.assertFalse(self.eval_qualification_if(jobs["custom-private"]["if"], job=target, authority_sha256="", ci_result="skipped"))
            self.assertFalse(self.eval_qualification_if(jobs["custom-aggregate"]["if"], job=target, authority_sha256="", ci_result="skipped"))
        # Non-empty authority-sha256 allows the closure to run, including custom-aggregate after worker failure.
        digest = "a" * 64
        self.assertTrue(self.eval_qualification_if(jobs["qualification-ci"]["if"], job="aggregate", authority_sha256=digest))
        self.assertTrue(self.eval_qualification_if(jobs["custom-private"]["if"], job="aggregate", authority_sha256=digest, ci_result="success"))
        self.assertTrue(self.eval_qualification_if(jobs["custom-aggregate"]["if"], job="aggregate", authority_sha256=digest))
        self.assertFalse(self.eval_qualification_if(jobs["custom-aggregate"]["if"], job="aggregate", authority_sha256=digest, cancelled=True))

    def test_qualification_ci_authority_digest_guard_splits_private_from_platform_and_nightly(self):
        private_runner = {"group": "private", "labels": ["self-hosted", "linux", "x64"]}
        config = self.execution_config({
            "helper": {"runner": "ubuntu-latest", "trigger": "manual"},
            "azure": {"runner": private_runner, "trigger": "manual", "environment": "approval", "needs": ["helper"]},
            "win-manual": {"runner": "windows-latest", "trigger": "manual"},
            "mixed-aggregate": {"runner": "ubuntu-latest", "trigger": "manual",
                                "needs": ["azure", "win-manual"], "runAfterFailure": True},
            "win-nightly": {"runner": "windows-latest", "trigger": "nightly"},
        })
        config["moduleManifest"] = "module.json"
        _, _, jobs = renderer.execution_jobs(config, {})
        green_if = jobs["qualification-ci"]["if"]
        # Private manual targets (and mixed aggregates containing a private job) require non-empty authority-sha256.
        for target in ("azure", "mixed-aggregate"):
            self.assertFalse(self.eval_qualification_if(green_if, job=target, authority_sha256=""))
            self.assertTrue(self.eval_qualification_if(green_if, job=target, authority_sha256="f" * 64))
            self.assertFalse(self.eval_qualification_if(jobs["custom-azure"]["if"], job=target, authority_sha256="", ci_result="skipped"))
            self.assertFalse(self.eval_qualification_if(jobs["custom-helper"]["if"], job=target, authority_sha256=""))
            self.assertFalse(self.eval_qualification_if(jobs["windows-win-manual"]["if"], job=target, authority_sha256="", ci_result="skipped"))
            self.assertFalse(self.eval_qualification_if(jobs["custom-mixed-aggregate"]["if"], job=target, authority_sha256=""))
        # Non-private manual helper runs without authority-sha256 and without qualification-ci.
        self.assertFalse(self.eval_qualification_if(green_if, job="helper", authority_sha256=""))
        self.assertTrue(self.eval_qualification_if(jobs["custom-helper"]["if"], job="helper", authority_sha256=""))
        # Non-private platform-authority manual target remains eligible with empty authority-sha256.
        self.assertTrue(self.eval_qualification_if(green_if, job="win-manual", authority_sha256=""))
        self.assertTrue(self.eval_qualification_if(jobs["windows-win-manual"]["if"], job="win-manual", authority_sha256="", ci_result="success"))
        self.assertFalse(self.eval_qualification_if(jobs["custom-azure"]["if"], job="win-manual", authority_sha256="", ci_result="success"))
        self.assertFalse(self.eval_qualification_if(jobs["custom-mixed-aggregate"]["if"], job="win-manual", authority_sha256=""))
        # Non-private platform-authority nightly target remains eligible on schedule and nightly dispatch with empty authority-sha256.
        self.assertTrue(self.eval_qualification_if(green_if, event_name="schedule", job="", authority_sha256=""))
        self.assertTrue(self.eval_qualification_if(green_if, event_name="workflow_dispatch", job="nightly", authority_sha256=""))
        self.assertTrue(self.eval_qualification_if(jobs["windows-win-nightly"]["if"], event_name="schedule", job="", authority_sha256="", ci_result="success"))
        self.assertTrue(self.eval_qualification_if(jobs["windows-win-nightly"]["if"], event_name="workflow_dispatch", job="nightly", authority_sha256="", ci_result="success"))
        # Mixed aggregate runs all jobs when non-empty authority-sha256 is supplied.
        digest = "b" * 64
        self.assertTrue(self.eval_qualification_if(jobs["custom-helper"]["if"], job="mixed-aggregate", authority_sha256=digest))
        self.assertTrue(self.eval_qualification_if(jobs["custom-azure"]["if"], job="mixed-aggregate", authority_sha256=digest, ci_result="success"))
        self.assertTrue(self.eval_qualification_if(jobs["windows-win-manual"]["if"], job="mixed-aggregate", authority_sha256=digest, ci_result="success"))
        self.assertTrue(self.eval_qualification_if(jobs["custom-mixed-aggregate"]["if"], job="mixed-aggregate", authority_sha256=digest))
        # Non-main refs never satisfy qualification-ci.
        self.assertFalse(self.eval_qualification_if(green_if, ref="refs/heads/feature", job="win-manual", authority_sha256=digest))

        # Pure non-private platform-authority config (windowsCheckout + manual + nightly) never mentions authority-sha256.
        platform_only = self.execution_config({
            "win-manual": {"runner": "windows-latest", "trigger": "manual"},
            "win-nightly": {"runner": "windows-latest", "trigger": "nightly"},
        })
        platform_only["windowsCheckout"] = {"exclude": []}
        _, _, platform_jobs = renderer.execution_jobs(platform_only, {})
        self.assertNotIn("authority-sha256", platform_jobs["qualification-ci"]["if"])
        self.assertTrue(self.eval_qualification_if(platform_jobs["qualification-ci"]["if"], job="win-manual", authority_sha256=""))
        self.assertTrue(self.eval_qualification_if(platform_jobs["qualification-ci"]["if"], event_name="schedule", job="", authority_sha256=""))
        self.assertTrue(self.eval_qualification_if(platform_jobs["qualification-ci"]["if"], event_name="workflow_dispatch", job="nightly", authority_sha256=""))

    def test_platform_authority_and_additional_sdk_use_only_the_selected_complete_interface(self):
        names = ("solution", "submodules", "global-json", "module-manifest", "windows-checkout", "source-revision", "module-authority")
        config = self.execution_config({"windows": {"runner": "windows-latest"}})
        config.update(moduleManifest="module.json", windowsCheckout={"exclude": []}, additionalSdkVersion="11.0.100")
        config["tests"]["additional"] = ["test/Outside.csproj"]
        interfaces = {"ci_outputs": {name: {} for name in (*names, "additional-test-projects")},
                      "prepare_inputs": {name: {} for name in (*names, "additional-test-projects", "additional-sdk-version")},
                      "ci_inputs": {"additional-sdk-version": {"type": "string"}}, "ci_permissions": {"contents": "read"}}
        legacy, jobs, _ = renderer.execution_jobs(config, {}, interfaces)
        self.assertFalse(legacy)
        prepare = jobs["windows-windows"]["steps"][0]["with"]
        for name in names:
            self.assertEqual("${{ needs.ci.outputs." + name + " }}", prepare[name])
        self.assertEqual("11.0.100", prepare["additional-sdk-version"])
        self.assertEqual("${{ needs.ci.outputs.additional-test-projects }}", prepare["additional-test-projects"])
        self.assertEqual({"additional-sdk-version": "11.0.100"}, renderer.shared_ci_call(config, interfaces)["with"])
        config_net10 = dict(config, additionalSdkVersion="10.0.404")
        self.assertEqual({"additional-sdk-version": "10.0.404"}, renderer.shared_ci_call(config_net10, interfaces)["with"])
        del interfaces["prepare_inputs"]["module-authority"]
        with self.assertRaisesRegex(renderer.RenderError, "platform authority"):
            renderer.execution_jobs(config, {}, interfaces)

    def test_qualification_template_has_no_publication_and_keeps_manual_dependencies(self):
        config = self.execution_config({"worker": {"runner": "ubuntu-latest", "trigger": "manual"},
            "aggregate": {"runner": "ubuntu-latest", "trigger": "manual", "needs": ["worker"], "runAfterFailure": True}})
        _, _, jobs = renderer.execution_jobs(config, {})
        self.assertIn('"aggregate"', jobs["custom-worker"]["if"])
        has_nightly, choices = renderer.qualification_dispatch(config)
        self.assertFalse(has_nightly)
        self.assertEqual(["aggregate", "worker"], choices)
        data = renderer.rendered_bytes(renderer.templates(ROOT), renderer.QUALIFICATION,
                                       {"qualification_jobs": jobs, "qualification_choices": choices,
                                        "qualification_has_nightly": has_nightly})
        workflow = renderer.yaml_document(data, "qualification.yml")
        self.assertEqual({"custom-worker", "custom-aggregate"}, set(workflow["jobs"]))
        self.assertEqual(["workflow_dispatch"], list(workflow["on"]))
        self.assertNotIn("schedule", workflow["on"])
        dispatch_job = workflow["on"]["workflow_dispatch"]["inputs"]["job"]
        self.assertEqual(["aggregate", "worker"], dispatch_job["options"])
        self.assertEqual("aggregate", dispatch_job["default"])
        self.assertEqual("qualification-${{ inputs.job || 'aggregate' }}", workflow["concurrency"]["group"])
        self.assertFalse(workflow["permissions"])
        self.assertNotIn("publish", data.decode())
        self.assertNotIn("nightly", data.decode())
        self.assertNotIn(r"\u0027", data.decode())
        self.assertNotIn(r"\u0026", data.decode())
        self.assertEqual("${{ inputs.parameters || '{}' }}",
                         workflow["jobs"]["custom-worker"]["steps"][1]["env"]["HEXALITH_QUALIFICATION_PARAMETERS"])

    def test_qualification_schedule_and_choices_follow_nightly_and_manual_triggers(self):
        with workspace() as fixture:
            # Manual-only jobs (even with hooks: ["nightly"]) omit on.schedule and "nightly".
            fixture.document({
                "solution": "Fixture.slnx",
                "hooks": ["nightly"],
                "jobs": {
                    "zeta": {"runner": "ubuntu-latest", "trigger": "manual"},
                    "alpha": {"runner": "ubuntu-latest", "trigger": "manual"},
                },
            })
            fixture.cli()
            workflow = fixture.yaml(".github/workflows/qualification.yml")
            self.assertEqual(["workflow_dispatch"], list(workflow["on"]))
            self.assertNotIn("schedule", workflow["on"])
            dispatch_job = workflow["on"]["workflow_dispatch"]["inputs"]["job"]
            self.assertEqual(["alpha", "zeta"], dispatch_job["options"])
            self.assertEqual("alpha", dispatch_job["default"])
            self.assertEqual("qualification-${{ inputs.job || 'alpha' }}", workflow["concurrency"]["group"])
            self.assertNotIn("nightly", fixture.output(".github/workflows/qualification.yml").read_text())

            # Nightly + manual jobs keep on.schedule and put "nightly" first as default.
            fixture.document({
                "solution": "Fixture.slnx",
                "jobs": {
                    "segments": {"runner": "ubuntu-24.04", "trigger": "nightly"},
                    "zeta": {"runner": "ubuntu-latest", "trigger": "manual"},
                    "alpha": {"runner": "ubuntu-latest", "trigger": "manual"},
                },
            })
            fixture.cli()
            workflow = fixture.yaml(".github/workflows/qualification.yml")
            self.assertEqual(["schedule", "workflow_dispatch"], list(workflow["on"]))
            self.assertEqual([{"cron": "37 2 * * *"}], workflow["on"]["schedule"])
            dispatch_job = workflow["on"]["workflow_dispatch"]["inputs"]["job"]
            self.assertEqual(["nightly", "alpha", "zeta"], dispatch_job["options"])
            self.assertEqual("nightly", dispatch_job["default"])
            self.assertEqual("qualification-${{ inputs.job || 'nightly' }}", workflow["concurrency"]["group"])

            # Nightly-only jobs keep on.schedule with only ["nightly"].
            fixture.document({
                "solution": "Fixture.slnx",
                "jobs": {"segments": {"runner": "ubuntu-24.04", "trigger": "nightly"}},
            })
            fixture.cli()
            workflow = fixture.yaml(".github/workflows/qualification.yml")
            self.assertEqual(["schedule", "workflow_dispatch"], list(workflow["on"]))
            dispatch_job = workflow["on"]["workflow_dispatch"]["inputs"]["job"]
            self.assertEqual(["nightly"], dispatch_job["options"])
            self.assertEqual("nightly", dispatch_job["default"])
            self.assertEqual("qualification-${{ inputs.job || 'nightly' }}", workflow["concurrency"]["group"])
            fixture.cli("--check")

    def test_manual_qualification_preserves_secrets_runner_and_green_source(self):
        with workspace() as fixture:
            fixture.document({"solution": "Fixture.slnx", "additionalSdkVersion": "11.0.100", "ciTimeoutMinutes": 180,
                              "jobs": {"azure": MANUAL_JOB,
                                       "windows-tests": {"runner": "windows-latest"}}})
            fixture.cli()
            ci = fixture.yaml(".github/workflows/ci.yml")
            workflow = fixture.yaml(".github/workflows/qualification.yml")
            expected_arguments = {"additional-sdk-version": "11.0.100", "job-timeout-minutes": 180}
            self.assertEqual(expected_arguments, ci["jobs"]["ci"]["with"])
            self.assertIsNone(ci["on"]["workflow_dispatch"])
            self.assertNotIn("custom-azure", ci["jobs"])
            self.assertEqual(["workflow_dispatch"], list(workflow["on"]))
            self.assertNotIn("schedule", workflow["on"])
            dispatch = workflow["on"]["workflow_dispatch"]["inputs"]
            self.assertEqual(["azure"], dispatch["job"]["options"])
            self.assertEqual("azure", dispatch["job"]["default"])
            self.assertEqual("qualification-${{ inputs.job || 'azure' }}", workflow["concurrency"]["group"])
            self.assertEqual("", dispatch["authority-sha256"]["default"])
            green = workflow["jobs"]["qualification-ci"]
            self.assertEqual(expected_arguments, green["with"])
            self.assertIn("inputs.authority-sha256 != ''", green["if"])
            self.assertFalse(self.eval_qualification_if(green["if"], job="azure", authority_sha256=""))
            self.assertTrue(self.eval_qualification_if(green["if"], job="azure", authority_sha256="a" * 64))
            job = workflow["jobs"]["custom-azure"]
            self.assertEqual(["qualification-ci"], job["needs"])
            self.assertIn("github.ref == 'refs/heads/main'", job["if"])
            self.assertIn("needs.qualification-ci.result == 'success'", job["if"])
            self.assertIn("github.event_name == 'workflow_dispatch'", job["if"])
            self.assertIn("inputs.authority-sha256 != ''", job["if"])
            self.assertIn("contains(fromJSON(", job["if"])
            self.assertIn('"azure"', job["if"])
            self.assertIn("inputs.job", job["if"])
            self.assertEqual(MANUAL_JOB["runner"], job["runs-on"])
            self.assertEqual("owner-approval", job["environment"])
            self.assertEqual("preserve", job["steps"][0]["with"]["environment"])
            self.assertEqual("${{ inputs.authority-sha256 }}", job["steps"][0]["with"]["authority-sha256"])
            self.assertEqual("${{ needs.qualification-ci.outputs.source-sha }}", job["steps"][0]["with"]["source-sha"])
            environment = job["steps"][1]["env"]
            for name in MANUAL_JOB["secrets"]:
                self.assertEqual("${{ secrets." + name + " }}", environment[name])
            self.assertEqual("${{ inputs.authority-sha256 }}", environment["HEXALITH_AUTHORITY_SHA256"])
            self.assertEqual("${{ needs.qualification-ci.outputs.source-sha }}", environment["HEXALITH_SOURCE_SHA"])
            self.assertNotIn("with", job["steps"][1])
            self.assertNotIn("env", job)
            self.assertNotIn("env", job["steps"][0])
            for caller in (ci["jobs"]["ci"], green):
                self.assertEqual({"registry-pull-username", "registry-pull-password"}, set(caller["secrets"]))
            with renderer.pinned_contract(fixture.root) as contract:
                global_checks.check_interfaces(fixture.root, "Hexalith.Fixture", contract)
            fixture.cli("--check")

    def test_old_release_rejects_manual_shape_without_replacing_accepted_render(self):
        with workspace(tag=LEGACY_TAG) as fixture:
            fixture.setup()
            fixture.cli()
            fixture.document({"solution": "Fixture.slnx", "jobs": {"azure": MANUAL_JOB}})
            self.assert_failure_unchanged(fixture)
            fixture.document({"solution": "Fixture.slnx", "jobs": {"linux": {"runner": "ubuntu-latest"}}})
            self.assert_failure_unchanged(fixture, contains="runner")

    def assert_arguments_supplied(self, supplied, declarations):
        self.assertLessEqual(set(supplied), set(declarations))
        required = {name for name, options in declarations.items() if options.get("required") is True}
        missing = required - set(supplied)
        self.assertFalse(missing, f"missing required arguments: {', '.join(sorted(missing))}")

    def assert_failure_unchanged(self, fixture, *arguments, contains=None):
        before = file_bytes(fixture.root / "rendered")
        result = fixture.cli(*arguments, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(file_bytes(fixture.root / "rendered"), before)
        if contains:
            self.assertIn(contains, result.stderr.decode())
        self.assertNotIn("Traceback", result.stderr.decode())
        return result

    def test_empty_registry_and_exact_yml_enumeration(self):
        with workspace() as fixture:
            (fixture.root / "setup/NotRegistered.yaml").write_text("invalid yaml : [")
            fixture.cli()
            fixture.cli("--check")
            self.assertEqual(file_bytes(fixture.root / "rendered"), {".gitkeep": b""})

    def test_minimal_complete_defaults_and_exact_output_tree(self):
        with workspace() as fixture:
            fixture.setup()
            fixture.cli()
            self.assertEqual(fixture.json(), {
                "schema": "hexalith.ci.v1", "buildsTag": fixture.tag, "solution": "none",
                "dapr": False, "browsers": False, "registry": False, "codeql": [],
                "tests": {"integration": [], "exclude": {}, **CURRENT_TEST_DEFAULTS},
                "hooks": [], "jobs": {}, "submodules": [], **CURRENT_DEFAULTS,
            })
            expected = {f"Hexalith.Fixture/{path}" for path in renderer.TEMPLATES}
            expected |= {".gitkeep", "Hexalith.Fixture.perimeter.json"}
            self.assertEqual(set(file_bytes(fixture.root / "rendered")), expected)
            fixture.cli("--check")
            for name, data in file_bytes(fixture.root / "rendered").items():
                if name == ".gitkeep":
                    continue
                self.assertFalse(data.startswith(b"\xef\xbb\xbf"))
                self.assertNotIn(b"\r", data)
                self.assertTrue(data.endswith(b"\n"))
                self.assertFalse(data.endswith(b"\n\n"))

    def test_documentation_settings_survive_repeated_renders_and_strict_loading(self):
        pin = {"file": "docs/build.md", "rule": "D-PLANNING", "match": "ab" * 20,
               "reason": "Identify the reviewed checkout action."}
        with workspace() as fixture:
            for mode in ("off", "warn", "fail"):
                settings = {"docs": mode, "readmeSamples": True, "docsSuppressions": [pin]}
                fixture.document({"solution": "Fixture.slnx", **settings})
                fixture.cli()
                self.assertEqual(settings, {key: fixture.json()[key] for key in settings})
                before = file_bytes(fixture.root / "rendered")
                fixture.cli()
                self.assertEqual(before, file_bytes(fixture.root / "rendered"))
                fixture.cli("--check")

    def test_rendered_exceptions_and_modes_reach_the_tagged_checker(self):
        sha = "ab" * 20
        pin = {"file": "README.md", "rule": "D-PLANNING", "match": sha, "reason": "Checkout action"}
        with workspace() as fixture, renderer.pinned_contract(fixture.root) as contract:
            module = fixture.root / "module"
            git(fixture.root, "init", "-q", module)
            workflow = module / ".github/workflows/ci.yml"
            workflow.parent.mkdir(parents=True)
            workflow.write_text(f"jobs:\n  build:\n    steps:\n      - uses: actions/checkout@{sha}\n")
            (module / "README.md").write_text(
                "![CI](https://github.com/Hexalith/Hexalith.Fixture/actions/workflows/old.yml/badge.svg)\n" + sha)
            for mode, exception, status in (
                ("off", pin, 0), ("warn", pin, 0), ("fail", pin, 1),
                ("warn", pin | {"file": "other.md"}, 0), ("warn", pin | {"match": "bc" * 20}, 0),
            ):
                with self.subTest(mode=mode, exception=exception):
                    fixture.document({"docs": mode, "docsSuppressions": [exception]})
                    fixture.cli()
                    shutil.copyfile(fixture.output(".github/hexalith-ci.json"), module / ".github/hexalith-ci.json")
                    git(module, "add", ".")
                    git(module, "commit", "-qm", "test: exercise committed documentation settings")
                    summary = fixture.root / "summary"
                    summary.unlink(missing_ok=True)
                    result = run([sys.executable, "-I", contract.root / "Github/lib/docs_check.py",
                                  "--root", module, "--repository", "Hexalith/Hexalith.Fixture",
                                  "--summary", summary], check=False)
                    self.assertEqual(status, result.returncode, result.stderr)
                    rules = [json.loads(row)["rule"] for row in result.stdout.splitlines()]
                    if mode == "off":
                        self.assertEqual([], rules)
                        continue
                    self.assertIn("D-BADGE", rules)
                    self.assertEqual(exception != pin, "D-PLANNING" in rules)
                    self.assertEqual(exception != pin, "D-ENFORCEMENT" in rules)
                    self.assertIn("1 suppressed" if exception == pin else "0 suppressed", summary.read_text())

    def test_invalid_documentation_settings_keep_previous_render(self):
        pin = {"file": "README.md", "rule": "D-PLANNING", "match": "ab" * 20, "reason": "Action pin"}
        invalid = [{"docs": "error"}, {"docs": None}, {"readmeSamples": True},
                   {"solution": "Fixture.slnx", "readmeSamples": "true"},
                   {"readmeSamples": 0}, {"readmeSamples": None}, {"docsSuppressions": None},
                   {"docsSuppressions": [pin, pin]}, {"docsSuppression": []}]
        invalid.extend({"docsSuppressions": [pin | change]} for change in (
            {"rule": "D-BADGE"}, {"file": "../README.md"}, {"reason": "  "},
            {"match": "a" * 39}, {"match": "A" * 40}, {"extra": True}))
        with workspace() as fixture:
            fixture.setup()
            fixture.cli()
            for settings in invalid:
                with self.subTest(settings=settings):
                    fixture.document(settings)
                    self.assert_failure_unchanged(fixture)

    def test_legacy_complete_defaults_and_caller_remain_unchanged(self):
        with workspace(tag=LEGACY_TAG) as fixture:
            fixture.setup()
            fixture.cli()
            self.assertEqual(fixture.json(), {
                "schema": "hexalith.ci.v1", "buildsTag": LEGACY_TAG, "solution": "none",
                "dapr": False, "browsers": False, "registry": False, "codeql": [],
                "tests": {"integration": [], "exclude": {}}, "hooks": [], "jobs": {}, "submodules": [],
            })
            self.assertEqual(fixture.yaml(".github/workflows/ci.yml")["jobs"]["ci"], {
                "uses": f"Hexalith/Hexalith.Builds/.github/workflows/ci.yml@{LEGACY_TAG}",
                "permissions": {"contents": "write", "actions": "write"},
                "secrets": {"registry-pull-username": "${{ secrets.HEXALITH_REGISTRY_PULL_USERNAME }}",
                            "registry-pull-password": "${{ secrets.HEXALITH_REGISTRY_PULL_PASSWORD }}"},
            })
            fixture.cli("--check")

    def test_nested_defaults_and_explicit_values_survive(self):
        with workspace() as fixture:
            fixture.setup("partial")
            fixture.cli()
            document = fixture.json()
            self.assertEqual(document["codeql"], ["csharp"])
            self.assertEqual(document["tests"], {
                "integration": ["test/Fixture.IntegrationTests.csproj"], "exclude": {},
                **CURRENT_TEST_DEFAULTS,
            })
            fixture.document({"solution": "Fixture.slnx", "tests": {"exclude": {}},
                              "dapr": False, "registry": False, "codeql": [], "hooks": [], "jobs": {},
                              "submodules": []})
            fixture.cli()
            self.assertEqual(fixture.json()["tests"], {"integration": [], "exclude": {}, **CURRENT_TEST_DEFAULTS})
            self.assertEqual(fixture.json()["codeql"], [])
            self.assertFalse(fixture.json()["dapr"])

    def test_timeout_materializes_and_forwards_only_from_the_selected_complete_contract(self):
        with workspace(tag=LEGACY_TAG) as fixture:
            fixture.setup()
            fixture.cli()
            self.assertNotIn("ciTimeoutMinutes", fixture.json())
            self.assertNotIn("with", fixture.yaml(".github/workflows/ci.yml")["jobs"]["ci"])
            fixture.document({"ciTimeoutMinutes": 120})
            self.assert_failure_unchanged(fixture, contains="ciTimeoutMinutes")
            fixture.select_tag(CURRENT_TAG)
            fixture.document({})
            fixture.cli()
            self.assertEqual(30, fixture.json()["ciTimeoutMinutes"])
            self.assertEqual({"job-timeout-minutes": 30},
                             fixture.yaml(".github/workflows/ci.yml")["jobs"]["ci"]["with"])
            for allowance in (1, 120, 360):
                fixture.document({"ciTimeoutMinutes": allowance})
                fixture.cli()
                self.assertEqual(allowance, fixture.json()["ciTimeoutMinutes"])
                self.assertEqual({"job-timeout-minutes": allowance},
                                 fixture.yaml(".github/workflows/ci.yml")["jobs"]["ci"]["with"])
                fixture.cli("--check")
            for invalid in (0, -1, 361, True, "60", 30.5, None):
                with self.subTest(invalid=invalid):
                    fixture.document({"ciTimeoutMinutes": invalid})
                    self.assert_failure_unchanged(fixture, contains="ciTimeoutMinutes")

    def test_timeout_requires_the_pinned_numeric_workflow_input(self):
        with workspace() as fixture:
            fixture.setup()
            workflow_path = ".github/workflows/ci.yml"
            workflow = git(fixture.builds, "show", f"{fixture.tag}:{workflow_path}")
            declaration = renderer.yaml_document(workflow, workflow_path)
            declaration["on"]["workflow_call"]["inputs"]["job-timeout-minutes"]["type"] = "string"
            fixture.change_tag({workflow_path: json.dumps(declaration).encode()})
            self.assert_failure_unchanged(fixture, contains="numeric job-timeout-minutes input")

    def test_explicit_native_timeout_override_keeps_precedence(self):
        with workspace() as fixture:
            fixture.setup()
            fixture.document({"ciTimeoutMinutes": 120, "job-timeout-minutes": 90})
            fixture.cli()
            self.assertEqual(120, fixture.json()["ciTimeoutMinutes"])
            self.assertEqual(90, fixture.yaml(".github/workflows/ci.yml")["jobs"]["ci"]["with"]["job-timeout-minutes"])
            for invalid in (0, 361, True, "90"):
                with self.subTest(invalid=invalid):
                    fixture.document({"job-timeout-minutes": invalid})
                    self.assert_failure_unchanged(fixture, contains="job-timeout-minutes")

    def test_mcpcli_split_lanes_release_wait_and_platform_dependencies(self):
        repository = "Hexalith.McpCli"
        integration = "tests/Hexalith.McpCli.Integration.Tests/Hexalith.McpCli.Integration.Tests.csproj"
        roots = [f"references/Hexalith.{name}" for name in ("EventStore", "Tenants", "Parties", "Platform")]
        linux = {"linux-packages": 20, "linux-conformance": 90, "linux-live": 300}
        platforms = {"windows-product": "windows-latest", "macos-product": "macos-latest"}
        linux_setup = {"dapr": True, "aspire": True}
        with workspace() as fixture:
            fixture.document({
                "solution": "Hexalith.McpCli.slnx", "dapr": False, "aspire": False, "hooks": [],
                "ciTimeoutMinutes": 360, "job-timeout-minutes": 30, "submodules": roots,
                "tests": {"exclude": {integration: "linux-live"}},
                "jobs": {name: {"runner": "ubuntu-latest", "timeoutMinutes": minutes, "setup": linux_setup}
                         for name, minutes in linux.items()} | {
                    name: {"runner": runner, "timeoutMinutes": 60, "needs": ["linux-packages"]}
                    for name, runner in platforms.items()},
            }, name=repository)
            fixture.cli()
            fixture.cli("--check")
            config = fixture.json(name=repository)
            self.assertEqual((False, False, [], roots, {integration: "linux-live"}),
                             (config["dapr"], config["aspire"], config["hooks"], config["submodules"],
                              config["tests"]["exclude"]))
            self.assertEqual(360, config["ciTimeoutMinutes"])
            jobs = fixture.yaml(".github/workflows/ci.yml", repository)["jobs"]
            self.assertEqual({"ci", *(f"custom-{role}" for role in linux), *(f"windows-{role}" for role in platforms)},
                             set(jobs))
            self.assertEqual({"job-timeout-minutes": 30}, jobs["ci"]["with"])
            self.assertEqual(f"Hexalith/Hexalith.Builds/.github/workflows/ci.yml@{fixture.tag}", jobs["ci"]["uses"])
            self.assertNotIn("needs", jobs["ci"])
            for role, (job_id, runner, minutes, needs) in ({
                name: (f"custom-{name}", "ubuntu-latest", timeout, ["ci"]) for name, timeout in linux.items()
            } | {
                name: (f"windows-{name}", platform, 60, ["ci", "custom-linux-packages"])
                for name, platform in platforms.items()
            }).items():
                with self.subTest(role=role):
                    job = jobs[job_id]
                    self.assertEqual((runner, minutes, needs), (job["runs-on"], job["timeout-minutes"], job["needs"]))
                    self.assertNotIn("if", job)
                    self.assertNotIn("continue-on-error", job)
                    prepare, action = job["steps"]
                    self.assertEqual(f"Hexalith/Hexalith.Builds/Github/prepare@{fixture.tag}", prepare["uses"])
                    self.assertEqual(f"./.github/actions/{role}", action["uses"])
                    self.assertEqual(role, action["env"]["HEXALITH_JOB_NAME"])
                    if role in linux:
                        self.assertEqual({"job-name": role}, prepare["with"])
                        self.assertEqual(linux_setup, config["jobs"][role]["setup"])
                    else:
                        self.assertEqual("${{ needs.ci.outputs.submodules }}", prepare["with"]["submodules"])
            with renderer.pinned_contract(fixture.root) as contract:
                # The caller timeout above is deliberately independent of the
                # selected release resolver's whole-workflow wait.
                output = run([sys.executable, "-IB", "-c", """
import json
from pathlib import Path
import sys
from types import SimpleNamespace
sys.path.insert(0, sys.argv[1])
from release_state import dispatch_settings
data = Path(sys.argv[2]).read_bytes()
git = SimpleNamespace(blob=lambda *args: data)
print(json.dumps(dispatch_settings(git, "a" * 40, "Hexalith/Hexalith.McpCli")))
""", contract.root / "Github/lib", fixture.output(".github/hexalith-ci.json", repository)]).stdout
            self.assertEqual(350, json.loads(output)["ci-wait-minutes"])

    def test_current_contract_renders_macos_jobs_and_aspire_budget(self):
        config = self.execution_config({
            "platform": {"runner": "macos-latest"},
            "windows": {"runner": "windows-latest"},
        })
        legacy, jobs, qualification = renderer.execution_jobs(config, {})
        self.assertEqual({}, jobs)
        self.assertEqual({}, qualification)
        self.assertEqual("macos-latest", legacy["platform"]["runner"])
        self.assertEqual("windows-latest", legacy["windows"]["runner"])
        with workspace() as fixture:
            fixture.document({"solution": "Fixture.slnx", "dapr": True, "aspire": True,
                              "job-timeout-minutes": 360,
                              "jobs": {"platform": {"runner": "macos-latest"},
                                       "windows": {"runner": "windows-latest"}}})
            fixture.cli()
            document = fixture.json()
            self.assertTrue(document["aspire"])
            self.assertEqual(360, document["job-timeout-minutes"])
            rendered = fixture.yaml(".github/workflows/ci.yml")["jobs"]
            self.assertEqual({"job-timeout-minutes": 360}, rendered["ci"]["with"])
            self.assertEqual("macos-latest", rendered["windows-platform"]["runs-on"])
            self.assertEqual("windows-latest", rendered["windows-windows"]["runs-on"])
            self.assertEqual(["ci"], rendered["windows-platform"]["needs"])
            self.assertEqual("./.github/actions/platform", rendered["windows-platform"]["steps"][1]["uses"])
            fixture.cli("--check")

    def test_current_contract_rejects_invalid_budget_and_aspire_without_dapr(self):
        with workspace() as fixture:
            fixture.setup()
            fixture.cli()
            for changes in ({"job-timeout-minutes": 361}, {"job-timeout-minutes": True},
                            {"aspire": True}):
                with self.subTest(changes=changes):
                    fixture.document({"solution": "Fixture.slnx", **changes})
                    self.assert_failure_unchanged(fixture)

    def test_valid_quotes_spaces_unicode_are_data(self):
        with workspace() as fixture:
            setup = fixture.setup("quoted")
            expected = renderer.yaml_document(setup.read_bytes(), str(setup))
            expected["tests"] = {**CURRENT_TEST_DEFAULTS, **expected["tests"]}
            fixture.cli()
            for field in ("solution", "submodules", "codeql", "hooks", "tests"):
                self.assertEqual(fixture.json()[field], expected[field])
            workflow = fixture.yaml(".github/workflows/ci.yml")
            self.assertEqual(set(workflow["jobs"]), {"ci"})
            self.assertNotIn(expected["solution"], fixture.output(".github/workflows/ci.yml").read_text())

    def test_invalid_setup_matrix_does_not_mutate_output(self):
        documents = [
            ("root-null", None), ("root-array", []), ("root-string", "no"),
            ("schema", {"schema": "hexalith.ci.v1"}), ("buildsTag", {"buildsTag": "v5.1.0"}),
            ("unknown", {"unknown": True}), ("dapr-type", {"dapr": "false"}),
            ("none-dapr", {"dapr": True}), ("none-browsers", {"browsers": True}),
            ("none-hooks", {"hooks": ["nightly"]}),
            ("none-tests", {"tests": {"integration": ["test/A.csproj"]}}),
            ("none-jobs", {"jobs": {"windows": {"runner": "windows-latest"}}}),
            ("solution-extension", {"solution": "Fixture.sln"}),
            ("reserved-job", {"solution": "Fixture.slnx", "jobs": {"ci": {"runner": "windows-latest"}}}),
            ("reserved-hook-job", {"solution": "Fixture.slnx", "jobs": {"nightly": {"runner": "windows-latest"}}}),
            ("unsafe-job", {"solution": "Fixture.slnx", "jobs": {"x\njob": {"runner": "windows-latest"}}}),
            ("runner", {"solution": "Fixture.slnx", "jobs": {"windows": {"runner": "unsupported"}}}),
            ("runner-missing", {"solution": "Fixture.slnx", "jobs": {"windows": {}}}),
            ("job-extra", {"solution": "Fixture.slnx", "jobs": {"windows": {"runner": "windows-latest", "steps": []}}}),
            ("target", {"solution": "Fixture.slnx", "tests": {"exclude": {"test/A.csproj": "missing"}}}),
            ("language", {"codeql": ["actions"]}), ("duplicate", {"submodules": ["a", "a"]}),
            ("test-unknown", {"tests": {"unknown": []}}),
        ]
        documents += [(f"null-{key}", {key: None}) for key in
                      ("solution", "dapr", "browsers", "registry", "codeql", "tests", "hooks", "jobs", "submodules")]
        documents += [(f"null-tests-{key}", {"tests": {key: None}}) for key in ("integration", "exclude")]
        documents += [(f"unsafe-path-{index}", {"solution": value}) for index, value in enumerate([
            "/Fixture.slnx", "../Fixture.slnx", "a/../Fixture.slnx", "C:Fixture.slnx", "a\\Fixture.slnx",
            "a//Fixture.slnx", "a/./Fixture.slnx", "Fixture.slnx/", "a\nFixture.slnx", "a\x7fFixture.slnx",
            "${{ secrets.TOKEN }}.slnx",
        ])]
        with workspace() as fixture:
            fixture.setup(name="Hexalith.Valid")
            fixture.cli()
            for label, document in documents:
                with self.subTest(label=label):
                    fixture.document(document, "Hexalith.Invalid")
                    self.assert_failure_unchanged(fixture, contains="Hexalith.Invalid.yml")

    def test_strict_yaml_keys_and_values(self):
        invalid = [
            "solution: none\nsolution: none\n", "tests:\n  exclude: {}\n  exclude: {}\n",
            "false: value\n", "1: value\n", "? [a, b]\n: value\n",
            "tests:\n  exclude:\n    1: nightly\n", "dapr: yes\n", "browsers: TRUE\n",
            "solution: 2026-11-13\n", "registry: .nan\n", "registry: .inf\n",
            "hooks: !!set {a: null}\n", "hooks: &a [*a]\n", "<<: {solution: none}\n",
            "hooks: !custom []\n", 'solution: "\\ud800"\n', "{}\n---\n{}\n",
        ]
        with workspace() as fixture:
            path = fixture.setup()
            fixture.cli()
            for document in invalid:
                with self.subTest(document=document):
                    path.write_text(document)
                    self.assert_failure_unchanged(fixture, contains="Hexalith.Fixture.yml")

    def test_names_collisions_and_symlinks_fail_before_writes(self):
        with workspace() as fixture:
            fixture.setup()
            fixture.cli()
            for name in ("", "Hexalith.Builds", "hexalith.builds", ".", "..", "bad name", "bad\n::error::name"):
                with self.subTest(name=name):
                    path = fixture.document({}, name)
                    result = self.assert_failure_unchanged(fixture)
                    self.assertEqual(result.stderr.count(b"\n"), 1)
                    path.unlink()
            for name in ("hexalith.fixture", ".gitkeep", "Hexalith.Fixture.perimeter.json"):
                with self.subTest(collision=name):
                    path = fixture.document({}, name)
                    self.assert_failure_unchanged(fixture, contains="collision")
                    path.unlink()
            path = fixture.root / "setup/Linked.yml"
            path.symlink_to(fixture.root / "setup/Hexalith.Fixture.yml")
            self.assert_failure_unchanged(fixture, contains="symlink")

    def test_repository_name_length_boundaries(self):
        with workspace() as fixture:
            fixture.document({}, "A" * 100)
            fixture.cli()
            self.assertTrue((fixture.root / "rendered" / ("A" * 100)).is_dir())
            fixture.document({}, "B" * 101)
            self.assert_failure_unchanged(fixture, contains="invalid or reserved repository name")

    def test_output_and_template_symlinks_cannot_escape(self):
        with workspace() as fixture, tempfile.TemporaryDirectory(prefix="render-foreign-") as directory:
            foreign = Path(directory)
            (foreign / "keep").write_bytes(b"foreign bytes\n")
            fixture.setup()
            fixture.cli()
            link = fixture.root / "rendered/obsolete"
            link.symlink_to(foreign, target_is_directory=True)
            result = fixture.cli(check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("symlink", result.stderr.decode())
            self.assertEqual((foreign / "keep").read_bytes(), b"foreign bytes\n")
            self.assertTrue(link.is_symlink())
            link.unlink()
            template = fixture.root / "templates/.github/workflows/ci.yml.j2"
            template.unlink()
            template.symlink_to(foreign / "keep")
            self.assert_failure_unchanged(fixture, contains="symlink")
            template.unlink()
            output = fixture.root / "rendered"
            shutil.rmtree(output)
            output.symlink_to(foreign, target_is_directory=True)
            result = fixture.cli(check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(file_bytes(foreign), {"keep": b"foreign bytes\n"})

    def test_template_errors_are_atomic_and_contextual(self):
        with workspace() as fixture:
            fixture.setup("full")
            fixture.cli()
            perimeter = "Hexalith.Fixture.yml -> perimeter.json"
            replacements = {
                ".github/hexalith-ci.json.j2": [
                    ('{"solution":', ".github/hexalith-ci.json"),
                    ('{"schema": "a", "schema": "b"}', ".github/hexalith-ci.json"),
                    ('[[ missing_value | tojson ]]', ".github/hexalith-ci.json.j2: 'missing_value' is undefined"),
                ],
                ".github/workflows/ci.yml.j2": [
                    (content, ".github/workflows/ci.yml")
                    for content in ('name: A\nname: B\n', 'name: [\n', 'false: a\n', '\ufeffname: A\n')
                ],
                "partials/deny-entries.json.j2": [('["a", "a"]\n', perimeter), ('{}\n', perimeter)],
                "perimeter.json.j2": [('{"schema": "unknown", "entries": []}\n', perimeter)],
            }
            for name, bad_templates in replacements.items():
                path = fixture.root / "templates" / name
                original = path.read_bytes()
                for content, contains in bad_templates:
                    with self.subTest(template=name, content=content):
                        path.write_text(content, encoding="utf-8")
                        self.assert_failure_unchanged(fixture, contains=contains)
                path.write_bytes(original)
            missing = fixture.root / "templates/.github/dependabot.yml.j2"
            missing.unlink()
            self.assert_failure_unchanged(fixture, contains="dependabot.yml.j2")

    def test_bad_module_keeps_all_previous_modules_unchanged(self):
        with workspace() as fixture:
            fixture.setup("full", "A.Valid")
            fixture.setup("partial", "Z.Invalid")
            fixture.cli()
            fixture.document({"solution": "Changed.slnx"}, "A.Valid")
            fixture.document({"registry": None}, "Z.Invalid")
            self.assert_failure_unchanged(fixture, contains="Z.Invalid.yml")

    def test_check_mode_sorted_paths_and_stale_tree_replacement(self):
        with workspace() as fixture:
            setup = fixture.setup("full")
            fixture.cli()
            fixture.output(".github/workflows/ci.yml").write_bytes(b"changed\n")
            fixture.output(".github/hexalith-ci.json").unlink()
            obsolete = fixture.root / "rendered/Z.Obsolete/file"
            obsolete.parent.mkdir()
            obsolete.write_bytes(b"obsolete\n")
            (fixture.root / "rendered/empty-obsolete").mkdir()
            (fixture.root / "rendered/stale\n::error::injected").write_bytes(b"stale\n")
            before = file_bytes(fixture.root / "rendered")
            result = fixture.cli("--check", check=False)
            paths = result.stdout.decode().splitlines()
            self.assertEqual(result.returncode, 1)
            self.assertEqual(paths, sorted(paths))
            self.assertIn("rendered/stale\\u000a::error::injected", paths)
            self.assertFalse([line for line in paths if line.startswith("::")])
            self.assertIn("rendered/Hexalith.Fixture/.github/hexalith-ci.json", paths)
            self.assertIn("rendered/Hexalith.Fixture/.github/workflows/ci.yml", paths)
            self.assertIn("rendered/Z.Obsolete/file", paths)
            self.assertIn("rendered/empty-obsolete", paths)
            self.assertEqual(file_bytes(fixture.root / "rendered"), before)
            fixture.document({"solution": "Fixture.slnx"})
            fixture.cli()
            self.assertEqual(set(fixture.yaml(".github/workflows/ci.yml")["jobs"]), {"ci"})
            self.assertFalse(obsolete.parent.exists())
            fixture.cli("--check")
            setup.rename(setup.with_name("Renamed.yml"))
            fixture.cli()
            self.assertFalse((fixture.root / "rendered/Hexalith.Fixture").exists())
            self.assertTrue((fixture.root / "rendered/Renamed.perimeter.json").is_file())
            (fixture.root / "setup/Renamed.yml").unlink()
            fixture.cli()
            self.assertEqual(file_bytes(fixture.root / "rendered"), {".gitkeep": b""})

    def test_missing_root_and_keep_check_do_not_write(self):
        with workspace() as fixture:
            shutil.rmtree(fixture.root / "rendered")
            result = fixture.cli("--check", check=False)
            self.assertEqual(result.returncode, 1)
            self.assertFalse((fixture.root / "rendered").exists())
            self.assertIn("rendered/.gitkeep", result.stdout.decode())
            fixture.cli()
            fixture.cli("--check")
            (fixture.root / "rendered/.gitkeep").write_bytes(b"reserved bytes\n")
            fixture.setup()
            fixture.cli()
            self.assertEqual((fixture.root / "rendered/.gitkeep").read_bytes(), b"reserved bytes\n")

    def test_publication_install_oserror_restores_complete_previous_tree(self):
        with tempfile.TemporaryDirectory(prefix="render-rollback-") as directory:
            root = Path(directory)
            output = root / "rendered"
            (output / "module/empty").mkdir(parents=True)
            (output / "module/owned.json").write_bytes(b"previous owned bytes\n")
            (output / ".gitkeep").write_bytes(b"reserved bytes\n")
            before = file_bytes(output)
            directories = {path.relative_to(output) for path in output.rglob("*") if path.is_dir()}
            rename = Path.rename
            failed = False

            def fail_install(path, target):
                nonlocal failed
                if path.name == "new" and Path(target) == output:
                    self.assertFalse(output.exists())
                    self.assertTrue((path.parent / "old").is_dir())
                    failed = True
                    raise OSError("injected staged-tree installation failure")
                return rename(path, target)

            with mock.patch.object(Path, "rename", fail_install):
                with self.assertRaisesRegex(OSError, "staged-tree installation"):
                    renderer.publish(output, {"module/new.json": b"replacement bytes\n"})
            self.assertTrue(failed)
            self.assertEqual(file_bytes(output), before)
            self.assertEqual({path.relative_to(output) for path in output.rglob("*") if path.is_dir()}, directories)
            self.assertEqual(list(root.iterdir()), [output])

    def test_publication_interrupts_at_rename_boundaries_restore_previous_tree(self):
        for boundary in ("before-backup", "after-backup", "before-install", "after-install"):
            with self.subTest(boundary=boundary), tempfile.TemporaryDirectory(prefix="render-interrupt-") as directory:
                root = Path(directory)
                output = root / "rendered"
                (output / "module/empty").mkdir(parents=True)
                (output / "module/owned.json").write_bytes(b"previous bytes\n")
                (output / ".gitkeep").write_bytes(b"reserved bytes\n")
                before = file_bytes(output)
                directories = {path.relative_to(output) for path in output.rglob("*") if path.is_dir()}
                rename = Path.rename
                interrupted = False

                def interrupt(path, target):
                    nonlocal interrupted
                    operation = "backup" if path == output and Path(target).name == "old" else (
                        "install" if path.name == "new" and Path(target) == output else "rollback")
                    if not interrupted and boundary == f"before-{operation}":
                        interrupted = True
                        raise KeyboardInterrupt
                    result = rename(path, target)
                    if not interrupted and boundary == f"after-{operation}":
                        interrupted = True
                        raise KeyboardInterrupt
                    return result

                with mock.patch.object(Path, "rename", interrupt):
                    with self.assertRaises(KeyboardInterrupt):
                        renderer.publish(output, {"module/new.json": b"replacement bytes\n"})
                self.assertTrue(interrupted)
                self.assertEqual(file_bytes(output), before)
                self.assertEqual({path.relative_to(output) for path in output.rglob("*") if path.is_dir()}, directories)
                self.assertEqual(list(root.iterdir()), [output])

    def test_interrupted_first_publication_leaves_no_output(self):
        for boundary in ("before-install", "after-install"):
            with self.subTest(boundary=boundary), tempfile.TemporaryDirectory(prefix="render-first-") as directory:
                root = Path(directory)
                output = root / "rendered"
                rename = Path.rename
                interrupted = False

                def interrupt(path, target):
                    nonlocal interrupted
                    install = path.name == "new" and Path(target) == output
                    if install and not interrupted and boundary == "before-install":
                        interrupted = True
                        raise KeyboardInterrupt
                    result = rename(path, target)
                    if install and not interrupted and boundary == "after-install":
                        interrupted = True
                        raise KeyboardInterrupt
                    return result

                with mock.patch.object(Path, "rename", interrupt):
                    with self.assertRaises(KeyboardInterrupt):
                        renderer.publish(output, {"module/new.json": b"replacement bytes\n"})
                self.assertTrue(interrupted)
                self.assertFalse(output.exists())
                self.assertEqual(list(root.iterdir()), [])

    def test_determinism_cwd_time_and_module_state(self):
        with workspace() as fixture:
            fixture.setup("full")
            fixture.cli()
            before = file_bytes(fixture.root / "rendered")
            foreign = fixture.root / "references/Unregistered/.github"
            foreign.mkdir(parents=True)
            (foreign / "hexalith-ci.json").write_text("invalid\n")
            fixture.cli(cwd="/", env={"TZ": "Pacific/Auckland", "SOURCE_DATE_EPOCH": "1"})
            self.assertEqual(file_bytes(fixture.root / "rendered"), before)
            fixture.cli("--check", cwd="/tmp")
            script = fixture.root / "tools/render.py"
            script.parent.mkdir()
            shutil.copyfile(ROOT / "tools/render.py", script)
            run([sys.executable, "-I", script, "--check"], cwd="/")
            # Inherited Git discovery variables, as in a superproject hook, are ignored.
            unrelated = fixture.root / "unrelated"
            run(["git", "init", "--quiet", unrelated])
            fixture.cli("--check", env={"GIT_DIR": str(unrelated / ".git"), "GIT_WORK_TREE": str(unrelated)})

    def test_uninitialized_builds_never_resolves_to_superproject(self):
        with workspace() as fixture:
            fixture.setup()
            fixture.cli()
            shutil.rmtree(fixture.builds)
            fixture.builds.mkdir()
            git(fixture.root, "init", "--quiet")
            git(fixture.root, "commit", "--quiet", "--allow-empty", "-m", "Superproject fixture")
            git(fixture.root, "tag", fixture.tag)
            self.assert_failure_unchanged(fixture, contains="not a git repository")

    def test_tag_objects_win_over_head_and_worktree(self):
        with workspace() as fixture:
            fixture.setup("full")
            fixture.cli()
            before = file_bytes(fixture.root / "rendered")
            schema_path = "schemas/hexalith.ci.v1.json"
            fixture.change_tag({schema_path: b"invalid HEAD schema\n"}, move_tag=False)
            (fixture.builds / "schemas").mkdir()
            (fixture.builds / schema_path).write_text("invalid working schema\n")
            (fixture.builds / "Github/lib").mkdir(parents=True)
            (fixture.builds / "Github/lib/ci_config.py").write_text("raise RuntimeError('mutable loader')\n")
            attributes = fixture.builds / ".git/info/attributes"
            attributes.write_text("schemas/** export-ignore\nGithub/** export-ignore\n")
            # Local replace refs must not substitute the tagged schema blob.
            tagged = git(fixture.builds, "rev-parse", f"{fixture.tag}:{schema_path}").decode().strip()
            replacement = git(fixture.builds, "hash-object", "-w", "--stdin",
                              input=b"invalid replaced schema\n").decode().strip()
            git(fixture.builds, "replace", tagged, replacement)
            fixture.cli("--check")
            fixture.cli()
            self.assertEqual(file_bytes(fixture.root / "rendered"), before)

    def test_missing_tag_and_schemas_fail_without_writes(self):
        with workspace() as fixture:
            fixture.setup()
            fixture.cli()
            pin = fixture.root / "builds-version"
            for value in ("main\n", "v05.1.0\n", "v5.1.0-rc.1\n", "v5.1.0\n\n", "v999.0.0\n"):
                with self.subTest(pin=value):
                    pin.write_text(value)
                    self.assert_failure_unchanged(fixture)
        for kind in ("ci", "perimeter"):
            for mode in ("missing", "ambiguous"):
                with workspace() as fixture, self.subTest(kind=kind, mode=mode):
                    fixture.setup()
                    fixture.cli()
                    name = f"schemas/hexalith.{kind}.v1.json"
                    data = git(fixture.builds, "show", f"{fixture.tag}:{name}")
                    fixture.change_tag({name: None} if mode == "missing" else
                                       {f"schemas/hexalith.{kind}.v2.json": data})
                    self.assert_failure_unchanged(fixture, contains=f"exactly one {kind} schema")

    def test_defaults_come_from_pinned_schema_and_missing_required_fails(self):
        with workspace() as fixture:
            fixture.document({"solution": "Fixture.slnx"})
            schema_path = "schemas/hexalith.ci.v1.json"
            schema = json.loads(git(fixture.builds, "show", f"{fixture.tag}:{schema_path}"))
            schema["properties"]["submodules"]["default"] = ["references/DefaultSibling"]
            schema["properties"]["tests"]["properties"]["integration"]["default"] = ["test/Default.csproj"]
            # An explicitly supplied empty object still receives nested defaults.
            fixture.document({"solution": "Fixture.slnx", "tests": {}})
            fixture.change_tag({schema_path: json.dumps(schema).encode()})
            fixture.cli()
            self.assertEqual(fixture.json()["submodules"], ["references/DefaultSibling"])
            self.assertEqual(fixture.json()["tests"]["integration"], ["test/Default.csproj"])
            del schema["properties"]["solution"]["default"]
            fixture.change_tag({schema_path: json.dumps(schema).encode()})
            fixture.document({})
            self.assert_failure_unchanged(fixture, contains="solution")

    def test_referenced_defaults_follow_tagged_schema_and_preserve_explicit_values(self):
        with workspace() as fixture:
            fixture.setup()
            schema_path = "schemas/hexalith.ci.v1.json"
            schema = json.loads(git(fixture.builds, "show", f"{fixture.tag}:{schema_path}"))
            source = schema["properties"]["submodules"]
            source["default"] = ["references/ReferencedDefault"]
            schema["$defs"]["submoduleKnob"] = source
            schema["properties"]["submodules"] = {"$ref": "#/$defs/submoduleKnob"}
            fixture.change_tag({schema_path: json.dumps(schema).encode()})
            fixture.cli()
            self.assertEqual(fixture.json()["submodules"], ["references/ReferencedDefault"])
            fixture.document({"submodules": []})
            fixture.cli()
            self.assertEqual(fixture.json()["submodules"], [])
            fixture.document({"submodules": ["references/Explicit"]})
            fixture.cli()
            self.assertEqual(fixture.json()["submodules"], ["references/Explicit"])
            fixture.document({"submodules": None})
            self.assert_failure_unchanged(fixture, contains="submodules")

    def test_schema_validation_and_strict_loader_both_run(self):
        with workspace() as fixture:
            fixture.setup("partial")
            fixture.cli()
            schema_path = "schemas/hexalith.ci.v1.json"
            schema = json.loads(git(fixture.builds, "show", f"{fixture.tag}:{schema_path}"))
            schema["properties"]["registry"]["const"] = True
            fixture.change_tag({schema_path: json.dumps(schema).encode()})
            self.assert_failure_unchanged(fixture, contains="True was expected")
        with workspace() as fixture:
            fixture.setup("partial")
            fixture.cli()
            loader = "Github/lib/ci_config.py"
            data = git(fixture.builds, "show", f"{fixture.tag}:{loader}")
            data = data.replace(b'    return document\n', b'    raise ConfigError("pinned reader qualification")\n')
            fixture.change_tag({loader: data})
            self.assert_failure_unchanged(fixture, contains="pinned reader qualification")
        with workspace() as fixture:
            fixture.setup()
            fixture.cli()
            loader = "Github/lib/perimeter_config.py"
            data = git(fixture.builds, "show", f"{fixture.tag}:{loader}")
            data = data.replace(b'    return document\n', b'    raise ConfigError("pinned perimeter qualification")\n')
            fixture.change_tag({loader: data})
            self.assert_failure_unchanged(fixture, contains="pinned perimeter qualification")

    def test_remote_schema_refs_are_rejected_offline(self):
        for keyword in ("$ref", "$dynamicRef"):
            with self.subTest(keyword=keyword), workspace() as fixture:
                fixture.setup()
                fixture.cli()
                path = "schemas/hexalith.ci.v1.json"
                external = fixture.root / "external-schema.json"
                document = json.loads(git(fixture.builds, "show", f"{fixture.tag}:{path}"))
                document["properties"]["solution"] = {keyword: external.as_uri()}
                fixture.change_tag({path: json.dumps(document).encode()})
                for content in ('{"const": "none"}', '{"not": {}}', None):
                    if content is None:
                        external.unlink()
                    else:
                        external.write_text(content)
                    result = self.assert_failure_unchanged(fixture, contains=f"nonlocal schema reference {keyword}")
                    self.assertIn("hexalith.ci.v1.json", result.stderr.decode())
                document["properties"]["solution"] = {keyword: "https://example.invalid/schema"}
                fixture.change_tag({path: json.dumps(document).encode()})
                self.assert_failure_unchanged(fixture, contains=f"nonlocal schema reference {keyword}")

    def test_validator_itself_prohibits_external_retrieval(self):
        with tempfile.TemporaryDirectory(prefix="render-schema-retrieval-") as directory:
            root = Path(directory)
            external = root / "external.json"
            external.write_text("{}\n")
            for keyword in ("$ref", "$dynamicRef"):
                with self.subTest(keyword=keyword), mock.patch.object(
                    renderer, "deny_schema_retrieval", wraps=renderer.deny_schema_retrieval,
                ) as denied:
                    contract = renderer.Contract(root, "v1.0.0", "unused", {"ci": {keyword: external.as_uri()}})
                    with self.assertRaisesRegex(renderer.RenderError, "fixture.json: schema reference resolution failed"):
                        contract.validate("ci", b"{}", "fixture.json", "Hexalith.Fixture")
                    denied.assert_called_once_with(external.as_uri())

    def test_missing_promisor_blob_does_not_invoke_remote_helper(self):
        with workspace() as fixture:
            fixture.setup()
            fixture.cli()
            data = f"# unique missing fixture blob {fixture.root}\n".encode()
            fixture.change_tag({"Github/lib/missing_fixture.py": data})
            oid = git(fixture.builds, "hash-object", "--stdin", input=data).decode().strip()
            (fixture.builds / ".git/objects" / oid[:2] / oid[2:]).unlink()
            git(fixture.builds, "config", "extensions.partialClone", "origin")
            git(fixture.builds, "config", "remote.origin.promisor", "true")
            git(fixture.builds, "config", "remote.origin.partialclonefilter", "blob:none")
            git(fixture.builds, "remote", "set-url", "origin", "fixture-missing::unavailable")
            helpers = fixture.root / "helpers"
            helpers.mkdir()
            helper = helpers / "git-remote-fixture-missing"
            helper.write_text('#!/bin/sh\nprintf attempted >> "$RENDER_REMOTE_PROBE"\nexit 1\n')
            helper.chmod(0o755)
            marker = fixture.root / "remote-invoked"
            environment = {"PATH": str(helpers) + os.pathsep + os.environ["PATH"],
                           "RENDER_REMOTE_PROBE": str(marker), "GIT_NO_LAZY_FETCH": "0"}
            before = file_bytes(fixture.root / "rendered")
            result = fixture.cli(check=False, env=environment)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("missing local Git blob", result.stderr.decode())
            self.assertNotIn("Traceback", result.stderr.decode())
            self.assertEqual(file_bytes(fixture.root / "rendered"), before)
            self.assertFalse(marker.exists())
            # A control read proves this promisor fixture really would fetch.
            git(fixture.builds, "cat-file", "--batch", input=(oid + "\n").encode(), env=environment, check=False)
            self.assertTrue(marker.exists())

    def test_dependabot_exact_solution_policy(self):
        with workspace() as fixture:
            fixture.setup()
            fixture.cli()
            self.assertEqual(fixture.yaml(".github/dependabot.yml"), {"version": 2, "updates": []})
            setup = fixture.setup("full")
            fixture.cli()
            # The legacy full fixture predates the additive release defaults;
            # assert the entire current document, including every new field.
            supplied = renderer.yaml_document(setup.read_bytes(), str(setup))
            self.assertEqual(fixture.json(), {
                "schema": "hexalith.ci.v1", "buildsTag": fixture.tag,
                **CURRENT_DEFAULTS, **supplied,
                "tests": {**CURRENT_TEST_DEFAULTS, **supplied["tests"]},
            })
            self.assertEqual(fixture.yaml(".github/dependabot.yml"), {
                "version": 2, "updates": [{
                    "package-ecosystem": "nuget", "directory": "/", "exclude-paths": ["references/**"],
                    "schedule": {"interval": "weekly", "day": "monday", "time": "06:00", "timezone": "Etc/UTC"},
                    "open-pull-requests-limit": 5, "commit-message": {"prefix": "build(deps)"},
                }],
            })
            self.assertEqual(set(fixture.yaml(".github/workflows/ci.yml")["jobs"]),
                             {"ci", "windows-123-job", "windows-alpha-windows", "windows-windows-123-job", "windows-windows-tests"})
            self.assertEqual(set(fixture.yaml(".github/workflows/release.yml")["jobs"]), {"release", "publish"})

    def test_perimeter_all_nine_kinds_and_final_policy(self):
        with workspace() as fixture:
            fixture.setup()
            fixture.cli()
            perimeter = json.loads((fixture.root / "rendered/Hexalith.Fixture.perimeter.json").read_bytes())
            entries = perimeter["entries"]
            self.assertEqual({entry["kind"] for entry in entries}, {
                "whole", "whole-dir", "gitlink", "gitmodules-section", "json-superset",
                "marker-block", "absent-glob", "absent-json", "absent-line",
            })
            self.assertEqual(len(entries), 17)
            blocks = [entry for entry in entries if entry["kind"] == "marker-block"]
            self.assertEqual({entry["path"] for entry in blocks},
                             {"AGENTS.md", "CLAUDE.md", ".github/copilot-instructions.md"})
            body = (ROOT / "templates/partials/ownership-block.txt.j2").read_text()
            self.assertTrue(body.strip())
            self.assertTrue(all(entry["text"] == body for entry in blocks))
            self.assertIn("top-level `release` and `commitlint` keys", body)
            for name in (".releaserc*", "release.config.*", "commitlint.config.*", ".commitlintrc*",
                         "package.json", "semantic-release", "@semantic-release/*", "@commitlint/*",
                         "dependencies", "devDependencies", "optionalDependencies", "peerDependencies",
                         ".husky/commit-msg", "**/Directory.Build.rsp", "**/bmad-testarch-ci/**"):
                with self.subTest(documented_perimeter_entry=name):
                    self.assertIn(f"`{name}`", body)
            self.assertNotIn("<!-- hexalith-cicd:begin -->", body)
            self.assertNotIn("<!-- hexalith-cicd:end -->", body)
            for entry in blocks:
                with self.subTest(instruction_file=entry["path"]):
                    policy = " ".join(entry["text"].split())
                    self.assertIn("GitHub permits PR Update branch with the restricted module credential even when it imports changed workflows.", policy)
                    self.assertIn("Do not use it to import owned CI/CD changes.", policy)
                    self.assertIn("Fetch current `main`, create a new product branch, and reapply only product changes instead.", policy)
                    self.assertNotIn("permission behavior remains unverified", policy)
            deny = next(entry for entry in entries if entry["kind"] == "json-superset")
            self.assertEqual(deny, {"kind": "json-superset", "path": ".claude/settings.json",
                                    "pointer": "/permissions/deny", "values": [
                                        "Edit(/.github/workflows/**)",
                                        "Edit(/.github/hexalith-ci.json)",
                                        "Edit(/.github/dependabot.yml)",
                                        "Edit(/references/Hexalith.Builds/**)",
                                    ]})
            self.assertEqual(len(deny["values"]), len(set(deny["values"])))
            self.assertEqual(next(entry for entry in entries if entry["kind"] == "gitlink")["buildsTag"], fixture.tag)
            self.assertEqual({entry["pattern"] for entry in entries if entry["kind"] == "absent-glob"}, {
                ".releaserc*", "release.config.*", "commitlint.config.*", ".commitlintrc*",
                "**/Directory.Build.rsp", "**/bmad-testarch-ci/**",
            })
            selectors = next(entry for entry in entries if entry["kind"] == "absent-json")["selectors"]
            self.assertEqual(selectors, [["release"], ["commitlint"]] + [
                [group, package] for group in ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies")
                for package in ("semantic-release", "@semantic-release/*", "@commitlint/*")])
            self.assertEqual(next(entry for entry in entries if entry["kind"] == "absent-line"),
                             {"kind": "absent-line", "path": ".husky/commit-msg", "pattern": r"\bcommitlint\b"})

    def test_additive_windows_outputs_require_a_contract_that_defines_the_fields(self):
        names = ("solution", "submodules", "global-json", "module-manifest", "windows-checkout", "source-revision", "module-authority")
        with workspace(tag=LEGACY_TAG) as fixture:
            fixture.document({"solution": "Fixture.slnx", "jobs": {"product-tests": {"runner": "windows-latest"}}})
            fixture.cli()
            legacy = fixture.yaml(".github/workflows/ci.yml")
            self.assertEqual(set(names[:3]), set(legacy["jobs"]["windows-product-tests"]["steps"][0]["with"]))
            workflow_path = ".github/workflows/ci.yml"
            action_path = "Github/prepare/action.yml"
            producer = renderer.yaml_document(git(fixture.builds, "show", f"{fixture.tag}:{workflow_path}"), "tagged producer")
            prepare = renderer.yaml_document(git(fixture.builds, "show", f"{fixture.tag}:{action_path}"), "tagged prepare")
            for name in names[3:]:
                producer["on"]["workflow_call"]["outputs"][name] = {
                    "description": "Synthetic additive interface fixture.",
                    "value": "${{ jobs.ci.outputs." + name + " }}"}
                prepare["inputs"][name] = {"description": "Synthetic additive interface fixture.", "default": ""}
            fixture.change_tag({workflow_path: json.dumps(producer).encode(), action_path: json.dumps(prepare).encode()})
            fixture.cli()
            forwarded = fixture.yaml(".github/workflows/ci.yml")["jobs"]["windows-product-tests"]["steps"][0]["with"]
            self.assertEqual({name: "${{ needs.ci.outputs." + name + " }}" for name in names}, forwarded)
            with renderer.pinned_contract(fixture.root) as contract:
                global_checks.check_interfaces(fixture.root, "Hexalith.Fixture", contract)

    def test_callers_match_pinned_workflow_and_composite_interfaces(self):
        with workspace() as fixture, renderer.pinned_contract(fixture.root) as contract:
            fixture.setup("full")
            fixture.cli()
            ci = fixture.yaml(".github/workflows/ci.yml")
            release = fixture.yaml(".github/workflows/release.yml")
            def tagged(path):
                return renderer.yaml_document((contract.root / path).read_bytes(), path)
            ci_declaration = tagged(".github/workflows/ci.yml")
            ci_api = ci_declaration["on"]["workflow_call"]
            release_declaration = tagged(".github/workflows/release.yml")
            release_api = release_declaration["on"]["workflow_call"]
            prepare_api = tagged("Github/prepare/action.yml")["inputs"]
            publish_api = tagged("Github/publish/action.yml")["inputs"]
            pull_secrets = {
                "registry-pull-username": "${{ secrets.HEXALITH_REGISTRY_PULL_USERNAME }}",
                "registry-pull-password": "${{ secrets.HEXALITH_REGISTRY_PULL_PASSWORD }}",
            }
            self.assertEqual(ci["name"], "CI")
            self.assertEqual(ci["on"], {"push": {"branches": ["main"]},
                                       "pull_request": {"branches": ["main"],
                                                        "types": ["opened", "synchronize", "reopened", "edited"]},
                                       "workflow_dispatch": None})
            self.assertEqual(ci["permissions"], {})
            self.assertEqual(ci["concurrency"], {
                "group": "ci-${{ github.event_name }}-${{ github.event_name == 'pull_request' && github.ref || github.sha }}",
                "cancel-in-progress": "${{ github.event_name == 'pull_request' }}",
            })
            names = ("123-job", "alpha-windows", "windows-123-job", "windows-tests")
            self.assertEqual(list(ci["jobs"]), ["ci", *("windows-" + name for name in names)])
            # Qualify the real selected contract, including released restore
            # support, without deriving the expected union through the renderer.
            self.assertEqual(ci_declaration["jobs"]["ci"]["permissions"], {"contents": "read"})
            expected_ci_permissions = {"contents": "read"}
            if "restore" in ci_declaration["jobs"]:
                self.assertEqual(ci_declaration["jobs"]["restore"]["permissions"],
                                 {"contents": "write", "actions": "write"})
                expected_ci_permissions = {"contents": "write", "actions": "write"}
            self.assertEqual(ci["jobs"]["ci"], {
                "uses": f"Hexalith/Hexalith.Builds/.github/workflows/ci.yml@{fixture.tag}",
                "with": {"job-timeout-minutes": 30},
                "permissions": expected_ci_permissions, "secrets": pull_secrets,
            })
            self.assertEqual(ci["jobs"]["ci"]["permissions"], global_checks.permission_union(ci_declaration))
            self.assert_arguments_supplied(ci["jobs"]["ci"].get("with", {}), ci_api["inputs"])
            self.assert_arguments_supplied(pull_secrets, ci_api["secrets"])
            for name in names:
                job = ci["jobs"]["windows-" + name]
                self.assertEqual(job, {
                    "needs": ["ci"], "runs-on": "windows-latest", "permissions": {"contents": "read"},
                    "timeout-minutes": 30,
                    "steps": [{
                        "uses": f"Hexalith/Hexalith.Builds/Github/prepare@{fixture.tag}",
                        "with": {key: "${{ needs.ci.outputs." + key + " }}"
                                 for key in ("solution", "submodules", "global-json", "module-manifest",
                                             "windows-checkout", "source-revision", "module-authority")},
                    }, {"uses": f"./.github/actions/{name}", "env": {
                        "HEXALITH_JOB_NAME": name, "HEXALITH_JOB_PARAMETERS": "{}",
                        "HEXALITH_JOB_NEEDS": "${{ toJSON(needs) }}", "HEXALITH_QUALIFICATION_PARAMETERS": "{}",
                    }}],
                })
                self.assert_arguments_supplied(job["steps"][0]["with"], prepare_api)
                self.assertTrue(set(job["steps"][0]["with"]) <= ci_api["outputs"].keys())
            self.assertEqual(release["name"], "Release")
            self.assertEqual(release["on"], {"workflow_dispatch": {"inputs": {"delivered-sha": {
                "description": "Validated delivered-state commit", "type": "string", "required": False, "default": "",
            }}}})
            self.assertEqual(release["permissions"], {})
            self.assertEqual(release["cache-mode"], "none")
            self.assertEqual(release["concurrency"], {"group": "release", "cancel-in-progress": False})
            self.assertEqual(set(release["jobs"]), {"release", "publish"})
            job = release["jobs"]["release"]
            self.assertEqual(job, {
                "uses": f"Hexalith/Hexalith.Builds/.github/workflows/release.yml@{fixture.tag}",
                "with": {"delivered-sha": "${{ inputs.delivered-sha }}"}, "secrets": pull_secrets,
                "permissions": {"contents": "write", "actions": "read", "security-events": "write"},
            })
            self.assert_arguments_supplied(job["with"], release_api["inputs"])
            self.assert_arguments_supplied(pull_secrets, release_api["secrets"])
            self.assertEqual(job["permissions"], global_checks.permission_union(release_declaration))
            handoff = ("publish", "version", "sha", "last-tag", "draft-id", "artifact-id", "artifact-digest", "artifact-run")
            values = {key: "${{ needs.release.outputs." + key + " }}" for key in handoff}
            values.update({"nuget-user": "${{ vars.HEXALITH_NUGET_USER }}",
                           "registry-username": "${{ secrets.HEXALITH_REGISTRY_USERNAME }}",
                           "registry-password": "${{ secrets.HEXALITH_REGISTRY_PASSWORD }}"})
            self.assertEqual(release["jobs"]["publish"], {
                "needs": "release", "if": "needs.release.outputs.publish == 'true'", "runs-on": "ubuntu-latest",
                "environment": "hexalith-release", "permissions": {"contents": "write", "actions": "read", "id-token": "write"},
                "steps": [{"uses": f"Hexalith/Hexalith.Builds/Github/publish@{fixture.tag}", "with": values}],
            })
            self.assertEqual(set(values), {key for key, item in publish_api.items() if item.get("required", False)})
            self.assert_arguments_supplied(values, publish_api)
            self.assertTrue(set(handoff) <= release_api["outputs"].keys())
            self.assertTrue(all(publish_api[key]["required"] for key in values))

    def test_ci_caller_permissions_follow_selected_tag_and_ignore_newer_head_or_worktree(self):
        with workspace() as fixture:
            fixture.setup("full")
            path = ".github/workflows/ci.yml"
            original = renderer.yaml_document(git(fixture.builds, "show", f"{fixture.tag}:{path}"), "old tagged CI")
            # This transition needs an explicit pre-restore baseline even when
            # the production pin already contains the released restore job.
            original["jobs"] = {"ci": original["jobs"]["ci"]}
            self.assertEqual(original["jobs"]["ci"]["permissions"], {"contents": "read"})
            fixture.change_tag({path: json.dumps(original).encode()})
            updated = renderer.yaml_document(json.dumps(original).encode(), "new tagged CI")
            updated["jobs"]["restore"] = {
                "runs-on": "ubuntu-latest", "permissions": {"contents": "write", "actions": "write"},
                "steps": [{"uses": "$/Github/restore"}],
            }
            revision = fixture.change_tag({path: json.dumps(updated).encode()}, move_tag=False)
            # A newer checkout/HEAD cannot raise permissions for the old pin.
            worktree = fixture.builds / path
            worktree.parent.mkdir(parents=True, exist_ok=True)
            worktree.write_text(json.dumps(updated))
            fixture.cli()
            self.assertEqual({"contents": "read"}, fixture.yaml(path)["jobs"]["ci"]["permissions"])
            with renderer.pinned_contract(fixture.root) as contract:
                global_checks.check_interfaces(fixture.root, "Hexalith.Fixture", contract)
            # Selecting the restore-enabled release grants exactly its union.
            fixture.tag = "v5.2.0"
            git(fixture.builds, "update-ref", f"refs/tags/{fixture.tag}", revision)
            (fixture.root / "builds-version").write_text(fixture.tag + "\n")
            fixture.cli()
            fixture.cli("--check")
            workflow = fixture.yaml(path)
            self.assertEqual({"contents": "write", "actions": "write"}, workflow["jobs"]["ci"]["permissions"])
            self.assertEqual(f"Hexalith/Hexalith.Builds/{path}@{fixture.tag}", workflow["jobs"]["ci"]["uses"])
            for name, job in workflow["jobs"].items():
                if name != "ci":
                    self.assertEqual({"contents": "read"}, job["permissions"])
            with renderer.pinned_contract(fixture.root) as contract:
                global_checks.check_interfaces(fixture.root, "Hexalith.Fixture", contract)

    def test_new_required_callable_arguments_are_detected(self):
        with workspace() as fixture, renderer.pinned_contract(fixture.root) as contract:
            fixture.setup("full")
            fixture.cli()
            ci = fixture.yaml(".github/workflows/ci.yml")["jobs"]
            release = fixture.yaml(".github/workflows/release.yml")["jobs"]
            def tagged(path):
                return renderer.yaml_document((contract.root / path).read_bytes(), path)
            ci_api = tagged(".github/workflows/ci.yml")["on"]["workflow_call"]
            release_api = tagged(".github/workflows/release.yml")["on"]["workflow_call"]
            cases = [
                ("ci-inputs", ci["ci"].get("with", {}), ci_api["inputs"]),
                ("ci-secrets", ci["ci"]["secrets"], ci_api["secrets"]),
                ("release-inputs", release["release"]["with"], release_api["inputs"]),
                ("release-secrets", release["release"]["secrets"], release_api["secrets"]),
                ("prepare-inputs", ci["windows-123-job"]["steps"][0]["with"], tagged("Github/prepare/action.yml")["inputs"]),
                ("publish-inputs", release["publish"]["steps"][0]["with"], tagged("Github/publish/action.yml")["inputs"]),
            ]
            for name, supplied, declarations in cases:
                with self.subTest(callable=name):
                    declarations = dict(declarations)
                    declarations["new-required-argument"] = {"required": True}
                    with self.assertRaisesRegex(AssertionError, "new-required-argument"):
                        self.assert_arguments_supplied(supplied, declarations)

    def test_tagged_perimeter_applies_only_index_and_preserves_foreign_content(self):
        with workspace() as fixture, renderer.pinned_contract(fixture.root) as contract:
            fixture.setup("full")
            fixture.cli()
            git(fixture.root, "init", "--quiet")
            git(fixture.root, "add", "rendered")
            git(fixture.root, "commit", "--quiet", "-m", "Fixture expected render")
            module = fixture.root / "module"
            module.mkdir()
            git(module, "init", "--quiet")
            files = {
                ".github/workflows/obsolete.yml": b"foreign obsolete workflow\n",
                ".github/hexalith-ci.json": b"malformed owned json\n",
                ".github/dependabot.yml": b"malformed owned yaml\n",
                ".github/actions/windows-tests/action.yml": b"module-owned product action\n",
                ".gitmodules": b'[submodule "other"]\n\tpath = references/Other\n\turl = https://example.invalid/Other.git\n',
                ".claude/settings.json": b'{"permissions":{"allow":["Read(**)"],"deny":["foreign-deny","Edit(/.github/workflows/**)"],"defaultMode":"default"},"other":{"enabled":true}}\n',
                "AGENTS.md": b"Foreign instructions before.\n<!-- hexalith-cicd:begin -->\nold\n<!-- hexalith-cicd:end -->\nForeign after.\n",
                "CLAUDE.md": b"Foreign Claude instructions.\n",
                ".github/copilot-instructions.md": b"Foreign Copilot instructions.\n",
                ".releaserc.json": b"{}\n", "release.config.cjs": b"obsolete\n",
                "commitlint.config.js": b"obsolete\n", ".commitlintrc.yml": b"obsolete\n",
                "Directory.Build.rsp": b"obsolete\n", "nested/Directory.Build.rsp": b"obsolete\n",
                ".agents/skills/bmad-testarch-ci/SKILL.md": b"obsolete\n",
                ".husky/commit-msg": b"#!/bin/sh\nnpx commitlint --edit\necho foreign\n",
                "product.txt": b"foreign product bytes\n",
            }
            package = {"name": "foreign-package", "release": {}, "commitlint": {},
                       "scripts": {"release": "foreign product script"}}
            for group in ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies"):
                package[group] = {"semantic-release": "1", "@semantic-release/git": "1",
                                  "@commitlint/cli": "1", "foreign-product": "2"}
            files["package.json"] = (json.dumps(package) + "\n").encode()
            for relative, data in files.items():
                path = module / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
            git(module, "add", ".")
            git(module, "commit", "--quiet", "-m", "Fixture owned drift and foreign content")
            before = file_bytes(module)
            library = load_module("_qualified_perimeter", contract.root / "Github/lib/perimeter.py")
            document = library.config.load_config(fixture.root / "rendered/Hexalith.Fixture.perimeter.json")
            repository = library.Git(module)
            expected = library.Git(fixture.root).snapshot()
            builds = library.Git(fixture.builds)
            options = {"expected": expected, "rendered_root": "rendered/Hexalith.Fixture", "builds": builds}
            self.assertTrue(library.compare(document, repository.snapshot(), **options))
            self.assertTrue(library.apply(document, repository, **options))
            actual = repository.snapshot("index")
            self.assertEqual(library.compare(document, actual, **options), [])
            self.assertEqual(file_bytes(module), before)
            self.assertEqual(actual.read("product.txt"), files["product.txt"])
            self.assertEqual(actual.read(".github/actions/windows-tests/action.yml"), files[".github/actions/windows-tests/action.yml"])
            required_denies = next(entry["values"] for entry in document["entries"]
                                   if entry["kind"] == "json-superset")
            settings = json.loads(files[".claude/settings.json"])
            settings["permissions"]["deny"] += [value for value in required_denies
                                                if value not in settings["permissions"]["deny"]]
            self.assertEqual(json.loads(actual.read(".claude/settings.json")), settings)
            body = next(entry["text"].encode() for entry in document["entries"]
                        if entry["kind"] == "marker-block")
            for name, foreign in (("AGENTS.md", b"Foreign instructions before."), ("CLAUDE.md", b"Foreign Claude instructions."),
                                  (".github/copilot-instructions.md", b"Foreign Copilot instructions.")):
                self.assertIn(foreign, actual.read(name))
                self.assertIn(body, actual.read(name))
                self.assertEqual(actual.read(name).count(b"<!-- hexalith-cicd:begin -->"), 1)
                self.assertEqual(actual.read(name).count(b"<!-- hexalith-cicd:end -->"), 1)
            self.assertIn(b"Foreign after.", actual.read("AGENTS.md"))
            self.assertIn(b"references/Other", actual.read(".gitmodules"))
            self.assertIn(b"https://github.com/Hexalith/Hexalith.Builds.git", actual.read(".gitmodules"))
            self.assertEqual(actual.items["references/Hexalith.Builds"].mode, "160000")
            self.assertEqual(actual.items["references/Hexalith.Builds"].oid, contract.revision)
            repaired = json.loads(actual.read("package.json"))
            self.assertNotIn("release", repaired)
            self.assertNotIn("commitlint", repaired)
            self.assertEqual(repaired["scripts"], package["scripts"])
            for group in ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies"):
                self.assertEqual(repaired[group], {"foreign-product": "2"})
            self.assertEqual(actual.read(".husky/commit-msg"), b"#!/bin/sh\necho foreign\n")
            for relative in (".github/workflows/obsolete.yml", ".releaserc.json", "release.config.cjs", "commitlint.config.js",
                             ".commitlintrc.yml", "Directory.Build.rsp", "nested/Directory.Build.rsp",
                             ".agents/skills/bmad-testarch-ci/SKILL.md"):
                self.assertNotIn(relative, actual.items)
            for relative in renderer.TEMPLATES:
                self.assertEqual(actual.read(relative), fixture.output(relative).read_bytes())
            index = repository.index_path().read_bytes()
            self.assertEqual(library.apply(document, repository, **options), [])
            self.assertEqual(repository.index_path().read_bytes(), index)
            self.assertEqual(file_bytes(module), before)

            # Lose an entire owned block, change another body and remove one
            # required deny. Repair must restore each without losing foreign data.
            damaged = json.loads(actual.read(".claude/settings.json"))
            damaged["permissions"]["deny"].remove(required_denies[-1])
            drift = {
                "AGENTS.md": files["AGENTS.md"].split(b"<!-- hexalith-cicd:begin -->")[0]
                             + b"Foreign after.\n",
                "CLAUDE.md": actual.read("CLAUDE.md").replace(body, b"Drifted owned policy.\n"),
                ".claude/settings.json": (json.dumps(damaged) + "\n").encode(),
            }
            for relative, data in drift.items():
                oid = git(module, "hash-object", "-w", "--stdin", input=data).decode().strip()
                git(module, "update-index", "--cacheinfo", "100644", oid, relative)
            differences = library.compare(document, repository.snapshot("index"), **options)
            self.assertTrue(differences)
            for relative in drift:
                with self.subTest(drift=relative):
                    self.assertTrue(any(relative in str(difference) for difference in differences))
            self.assertTrue(library.apply(document, repository, **options))
            repaired = repository.snapshot("index")
            self.assertEqual(library.compare(document, repaired, **options), [])
            self.assertIn(b"Foreign instructions before.\nForeign after.\n", repaired.read("AGENTS.md"))
            self.assertIn(body, repaired.read("AGENTS.md"))
            for relative in ("CLAUDE.md", ".claude/settings.json"):
                self.assertEqual(repaired.read(relative), actual.read(relative))
            index = repository.index_path().read_bytes()
            self.assertEqual(library.apply(document, repository, **options), [])
            self.assertEqual(repository.index_path().read_bytes(), index)
            self.assertEqual(file_bytes(module), before)


def lint_fixtures() -> None:
    """Use tagged pins/installer, but enumerate only our explicit fixture paths."""
    if platform.system() != "Linux" or platform.machine() not in ("x86_64", "AMD64"):
        raise ValueError("Pinned linter archives target Linux x86_64")
    if any(os.environ.get(key) for key in ("ZIZMOR_OFFLINE", "ZIZMOR_NO_ONLINE_AUDITS")):
        raise ValueError("Online zizmor audits are required; remove offline overrides")
    if not any(os.environ.get(key) for key in ("GH_TOKEN", "GITHUB_TOKEN", "ZIZMOR_GITHUB_TOKEN")):
        raise ValueError("Online audits require a read-only GH_TOKEN, GITHUB_TOKEN or ZIZMOR_GITHUB_TOKEN")
    with (workspace() as fixture, renderer.pinned_contract(fixture.root) as contract,
          tempfile.TemporaryDirectory(prefix="hexalith-lint-tools-") as tools_directory):
        for name in ("minimal", "partial", "full", "quoted"):
            fixture.setup(name, f"Hexalith.Fixture-{name}")
        fixture.cli()
        paths = sorted(path.relative_to(fixture.root).as_posix()
                       for path in (fixture.root / "rendered").glob("*/.github/workflows/*.yml"))
        if len(paths) != 8:
            raise ValueError("Expected eight nonempty representative caller paths")
        # Syntax/security fixture for the future execution API. This does not
        # assert that the currently published tag implements that API.
        ci_permissions = renderer.permission_union(renderer.yaml_document(
            (contract.root / ".github/workflows/ci.yml").read_bytes(), "selected CI"))
        for fixture_name, fixture_jobs, extra_config in (
            ("Hexalith.Fixture-execution", {
                "segments": {"runner": "ubuntu-24.04", "trigger": "nightly", "timeoutMinutes": 360,
                             "matrix": {"include": [{"id": "happy-path"}, {"id": "error-handling"}]}},
                "azure-map": {"runner": {"group": "private-ephemeral", "labels": ["self-hosted", "linux", "x64"]},
                              "trigger": "manual", "environment": "approval",
                              "secrets": {"AUTHORITY_JSON": "PAYLOAD_AZURE_AUTHORITY_JSON"}},
                "azure-array": {"runner": {"group": "private-ephemeral", "labels": ["self-hosted", "linux", "x64"]},
                                "trigger": "manual", "environment": "approval", "preparation": "build-only",
                                "timeoutMinutes": 180, "secrets": ["AUTHORITY_JSON"]}}, {}),
            ("Hexalith.Fixture-manual-execution", {
                "azure-map": {"runner": {"group": "private-ephemeral", "labels": ["self-hosted", "linux", "x64"]},
                              "trigger": "manual", "environment": "approval",
                              "secrets": {"AUTHORITY_JSON": "PAYLOAD_AZURE_AUTHORITY_JSON"}},
                "azure-array": {"runner": {"group": "private-ephemeral", "labels": ["self-hosted", "linux", "x64"]},
                                "trigger": "manual", "environment": "approval", "preparation": "build-only",
                                "timeoutMinutes": 180, "secrets": ["AUTHORITY_JSON"]}}, {}),
            ("Hexalith.Fixture-mixed-authority-execution", {
                "win-nightly": {"runner": "windows-latest", "trigger": "nightly"},
                "win-manual": {"runner": "windows-latest", "trigger": "manual"},
                "azure-map": {"runner": {"group": "private-ephemeral", "labels": ["self-hosted", "linux", "x64"]},
                              "trigger": "manual", "environment": "approval",
                              "secrets": {"AUTHORITY_JSON": "PAYLOAD_AZURE_AUTHORITY_JSON"}},
                "aggregate": {"runner": "ubuntu-latest", "trigger": "manual",
                              "needs": ["azure-map", "win-manual"], "runAfterFailure": True}},
             {"moduleManifest": "module.json"}),
        ):
            execution = RenderTests().execution_config(fixture_jobs)
            execution.update(extra_config)
            execution["buildsTag"] = contract.tag
            _, _, jobs = renderer.execution_jobs(execution, {})
            jobs["qualification-ci"]["permissions"] = ci_permissions
            has_nightly, choices = renderer.qualification_dispatch(execution)
            relative = f"rendered/{fixture_name}/.github/workflows/qualification.yml"
            destination = fixture.root / relative
            destination.parent.mkdir(parents=True)
            destination.write_bytes(renderer.rendered_bytes(renderer.templates(ROOT), renderer.QUALIFICATION, {
                "qualification_jobs": jobs, "qualification_choices": choices,
                "qualification_has_nightly": has_nightly}))
            paths.append(relative)
        installer = load_module("_tagged_linter_installer", contract.root / "Tools/ci/lint_workflows.py")
        pins = json.loads((contract.root / "Tools/ci/tools.json").read_bytes())
        # A private per-run cache: no other local user can swap a binary that
        # receives the audit token.
        cache = Path(tools_directory)
        binaries = {name: installer.install_tool(name, pins[name], cache) for name in ("actionlint", "zizmor")}
        result = run([binaries["actionlint"], "-shellcheck=", "-pyflakes=", "-config-file",
                      ROOT / "tools/actionlint.yaml", *paths], cwd=fixture.root, check=False)
        if result.returncode:
            raise ValueError(f"actionlint failed ({result.returncode}): "
                             f"{result.stdout.decode()}{result.stderr.decode()}")
        print(f"actionlint {pins['actionlint']['version']}: {len(paths)} explicit fixture workflows passed", flush=True)
        result = run([binaries["zizmor"], "--strict-collection", "--no-progress", "--format=json",
                      "--config", ROOT / "tools/zizmor.yml", *paths], cwd=fixture.root, check=False)
        print(result.stderr.decode(), end="", file=sys.stderr)
        if result.returncode not in (0, 11, 12, 13, 14):
            raise ValueError(f"zizmor failed/incomplete scan (exit {result.returncode})")
        findings = json.loads(result.stdout)
        if not isinstance(findings, list):
            raise ValueError("zizmor did not return a complete JSON finding list")
        failures = [finding for finding in findings if not finding["ignored"]]
        if failures:
            for finding in failures:
                print(f"zizmor {finding['ident']}: {finding['desc']}", file=sys.stderr)
            raise ValueError(f"zizmor reported {len(failures)} findings")
        if result.returncode:
            raise ValueError(f"zizmor nonzero exit {result.returncode}, even though no findings were returned")
        print(f"zizmor {pins['zizmor']['version']}: {len(paths)} explicit fixture workflows passed online audits", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lint", action="store_true", help="Also install pinned linters and run online fixture audits")
    parser.add_argument("--prepared-inputs-contract", nargs=2, metavar=("REPOSITORY", "TAG"),
                        help="Exercise a local disposable Builds contract tag before an official release exists")
    args, remaining = parser.parse_known_args()
    global PREPARED_INPUTS_CANDIDATE
    PREPARED_INPUTS_CANDIDATE = args.prepared_inputs_contract
    result = unittest.main(argv=[sys.argv[0], *remaining], exit=False).result
    if not result.wasSuccessful():
        return 1
    if args.lint:
        try:
            lint_fixtures()
        except (OSError, ValueError, RuntimeError, KeyError, AssertionError) as error:
            print(f"Fixture lint failed: {renderer.diagnostic(error)}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
