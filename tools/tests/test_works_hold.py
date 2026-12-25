#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Exercise delivery and nightly stops with inert credentials and recording transports."""
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

from delivery_support import ROOT, load
from nightly_support import Clock, Opener

sys.path.insert(0, str(ROOT / "tools"))
import deliver
import delivery_bootstrap as bootstrap
import delivery_runtime as delivery
import nightly
import nightly_delivery_wait as observer
import nightly_publish as publisher
import nightly_runtime as runtime

WORKS = "Hexalith.Works"
ALIASES = (WORKS, "HEXALITH.WORKS", "hexalith.works", "Hexalith.wOrKs")
CONTROL = "Hexalith.Alpha"
CANDIDATE = "a" * 40
ACCEPTED = "b" * 40
TOKEN = "inert-fixture"


class DeliveryHold(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.state = self.root / "state.json"
        self.report = bootstrap.report_path(self.root)
        self.output = self.root / "outputs"

    def permit(self, controller, slot):
        self.output.write_text("")
        with patch.dict(os.environ, DELIVERY_DIRECTORY=str(self.root), GITHUB_OUTPUT=str(self.output), clear=True):
            self.assertEqual(controller.main(["permit", "--slot", str(slot)]), 0)
        return self.output.read_text()

    def test_pinned_positive_permit_cannot_be_replayed(self):
        fixtures = ROOT / "tools/tests/fixtures"
        frozen = fixtures / "delivery-bootstrap"
        manifest = json.loads((fixtures / "delivery-bootstrap.json").read_bytes())
        self.assertEqual(manifest["source_sha"], "03d130f82366dec8ed70a21a14177ae55ea09ca1")
        for path, digest in manifest["files"].items():
            self.assertEqual(hashlib.sha256((frozen / path).read_bytes()).hexdigest(), digest)
        pinned = load(frozen / "tools/delivery_bootstrap.py", "_old_selector")
        for name in ALIASES:
            with self.subTest(repository=name):
                delivery.atomic(self.state, dict(ready=True, slots=[name, CONTROL], started=time.monotonic()))
                delivery.atomic(self.report, dict(modules=[bootstrap.row(name), bootstrap.row(CONTROL)], failures=[]))
                self.assertEqual(self.permit(pinned, 1), "active=true\n")
                self.assertEqual(self.permit(bootstrap, 1), "active=false\n")
                self.assertEqual(self.permit(bootstrap, 2), "active=true\n")
                with patch.object(bootstrap.subprocess, "run") as child:
                    bootstrap.invoke(self.root, "module", 1, context={"MODULE_TOKEN": TOKEN, "CICD_TOKEN": TOKEN})
                    child.assert_not_called()
                report = delivery.read_state(self.report)
                self.assertTrue(report["failed"])
                self.assertEqual(report["modules"][0]["application"], "failed")
                self.assertFalse(report["modules"][1]["processed"])

    def select(self, registry, passing, accepted):
        context = dict(GITHUB_REPOSITORY="Hexalith/Hexalith.CiCd", GITHUB_REF="refs/heads/main",
                       GITHUB_SHA=CANDIDATE, GITHUB_OUTPUT=str(self.output),
                       DELIVERY_VERDICT=json.dumps({"global": passing, "modules": registry}))
        self.output.write_text("")
        with patch.object(bootstrap.rt, "Git") as store:
            git = store.return_value
            git.resolve.side_effect = [CANDIDATE, CANDIDATE, ACCEPTED]
            git.ancestor.return_value = True
            git.run.side_effect = [f"refs/heads/delivered/{accepted} {ACCEPTED}\n".encode(),
                                   f"{CANDIDATE}\n{ACCEPTED}\n".encode()]
            git.items.return_value = {f"setup/{repo}.yml": ("100644", "blob", CANDIDATE) for repo in registry}
            self.assertEqual(bootstrap.select(self.root, context, transport=Mock()), 0)
            git.export.assert_called_once_with(CANDIDATE if passing else ACCEPTED, "tools", self.root / "selected")
        return dict(line.split("=", 1) for line in self.output.read_text().splitlines())

    def test_selection_retains_failed_row_and_independent_control_on_repair(self):
        for passing, setup in ((True, True), (False, True), (True, False), (False, False)):
            with self.subTest(passing=passing, setup=setup):
                registry = [CONTROL, WORKS] if setup else [CONTROL]
                outputs = self.select(registry, passing, WORKS)
                state = delivery.read_state(self.state)
                self.assertEqual(state["slots"], [CONTROL, WORKS])
                self.assertEqual((outputs["slot_01"], outputs["slot_02"]), (CONTROL, ""))
                self.assertEqual(outputs["check_01"], "true" if passing else "false")
                self.assertEqual(outputs["check_02"], "false")
                self.assertEqual(self.permit(bootstrap, 1), "active=true\n")
                self.assertEqual(self.permit(bootstrap, 2), "active=false\n")
                with patch.object(bootstrap.subprocess, "run") as child:
                    bootstrap.invoke(self.root, "module", 2, context={"MODULE_TOKEN": TOKEN})
                    child.assert_not_called()
                transport = Mock()
                tokens = {"CICD_TOKEN": TOKEN, "MODULE_TOKEN": TOKEN}
                deliver.operate("initialize", self.state, transport=transport, tokens=tokens)
                with (patch.object(deliver, "app_checks") as check, patch.object(deliver, "trusted_state"),
                      patch.object(deliver, "advance", return_value=("advanced", CANDIDATE)) as advance,
                      patch.object(deliver, "apply_module") as apply):
                    deliver.operate("module", self.state, slot=1, transport=transport, tokens=tokens)
                    self.assertEqual(check.call_count, int(passing))
                    self.assertEqual(advance.call_count, int(passing))
                    self.assertEqual(apply.call_args.args[1], CONTROL)
                self.assertEqual(deliver.operate("finalize", self.state, transport=transport), 1)
                control, held = delivery.read_state(self.report)["modules"]
                self.assertEqual(control["reasons"], [])
                self.assertEqual(held["accepted_sha"], ACCEPTED)
                self.assertEqual(held["application"], "failed")
                self.assertIn("withheld", " ".join(held["reasons"]))
                self.assertIsNone(held["pushed_sha"])

    def test_registered_works_without_a_ref_keeps_later_control_checks_and_permit(self):
        later = "Hexalith.WorksTools"
        for passing in (True, False):
            with self.subTest(passing=passing):
                outputs = self.select([WORKS, later], passing, later)
                self.assertEqual((outputs["slot_01"], outputs["check_01"]), ("", "false"))
                self.assertEqual((outputs["slot_02"], outputs["check_02"]), (later, "true" if passing else "false"))
                self.assertEqual(self.permit(bootstrap, 1), "active=false\n")
                self.assertEqual(self.permit(bootstrap, 2), "active=true\n")
                held, control = delivery.read_state(self.report)["modules"]
                self.assertEqual((held["accepted_sha"], held["application"]), (None, "failed"))
                self.assertEqual((control["accepted_sha"], control["processed"]), (ACCEPTED, False))

    def test_older_bootstrap_with_successor_controller_denies_live_and_repair_slots(self):
        for name in ALIASES:
            for passing in (False, True):
                with self.subTest(repository=name, passing=passing):
                    delivery.atomic(self.state, dict(root=str(self.root), started=time.monotonic(), slots=[name],
                        initialized=True, completed=[], registry=[name], passing=[name], candidate=CANDIDATE,
                        source=CANDIDATE if passing else ACCEPTED, **{"global": passing}))
                    delivery.atomic(self.report, dict(modules=[dict(bootstrap.row(name), accepted_sha=ACCEPTED)],
                                                      failures=[], failed=False))
                    transport = Mock()
                    with (patch.object(deliver, "app_checks") as check, patch.object(deliver, "advance") as advance,
                          patch.object(deliver, "apply_module") as apply):
                        deliver.operate("module", self.state, slot=1, transport=transport,
                                        tokens={"CICD_TOKEN": TOKEN, "MODULE_TOKEN": TOKEN})
                        check.assert_not_called()
                        advance.assert_not_called()
                        apply.assert_not_called()
                    self.assertEqual(deliver.operate("finalize", self.state, transport=transport), 1)
                    held, = delivery.read_state(self.report)["modules"]
                    self.assertEqual(held["application"], "failed")
                    self.assertIn("withheld", " ".join(held["reasons"]))
                    self.assertEqual(held["accepted_sha"], ACCEPTED)

    def test_rollback_or_direct_git_write_cannot_reuse_authority(self):
        for name in ALIASES:
            with self.subTest(repository=name):
                git, transport = Mock(), Mock()
                transport.accepted.return_value = None
                transport.advance.return_value = (1, b"recorded")
                for revision in (ACCEPTED, CANDIDATE):
                    with self.assertRaisesRegex(ValueError, "withheld"):
                        deliver.advance(git, name, revision, TOKEN, transport)
                    with self.assertRaisesRegex(ValueError, "withheld"):
                        deliver.apply_module(git, name, transport, TOKEN, self.root, {})
                    for write in (delivery.Transport.advance, delivery.Transport.push):
                        with self.assertRaisesRegex(ValueError, "withheld"):
                            write(transport, git, name, revision, TOKEN)
                self.assertEqual(git.mock_calls + transport.mock_calls, [])

    def test_interrupted_delivery_retains_prior_observation_but_fails_both_finalizers(self):
        state = dict(root=str(self.root), ready=True, initialized=True, slots=[WORKS], started=time.monotonic())
        delivery.atomic(self.state, state)
        for historical in (True, False):
            for result in ("pushed", "unchanged", "no-ref"):
                prior = dict(bootstrap.row(WORKS), processed=True, reasons=["earlier observation"],
                             accepted_sha=None if result == "no-ref" else ACCEPTED,
                             application=result, pushed_sha=CANDIDATE if result == "pushed" else None)
                delivery.atomic(self.report, dict(failed=False, failures=[], modules=[prior]))
                if historical:
                    with patch.object(bootstrap.subprocess, "run", return_value=Mock(returncode=0)):
                        self.assertEqual(bootstrap.invoke(self.root, "finalize", context={}), 1)
                else:
                    self.assertEqual(deliver.operate("finalize", self.state, transport=Mock()), 1)
                report = delivery.read_state(self.report)
                self.assertTrue(report["failed"])
                item, = report["modules"]
                self.assertEqual(item.pop("reasons"), ["earlier observation", delivery.WORKS_HOLD])
                self.assertEqual(item, {k: v for k, v in prior.items() if k != "reasons"})


def completed(repository, result="ready"):
    item = nightly.row(repository)
    item.update(eligibility="eligible", dispatch="dispatched", runId=21, runAttempt=1, dispatchHead=CANDIDATE,
                link=runtime.run_link(repository, 21), status="completed", conclusion="success",
                outcome={"schema": "hexalith.release-outcome.v1", "outcome": result, "sha": ACCEPTED,
                         "version": "2.3.0", "draftId": 17, "lastTag": ""})
    if result == "nothing":
        item["outcome"] = dict(schema="hexalith.release-outcome.v1", sha=CANDIDATE, outcome=result)
    return item


def builds_run():
    return dict(id=21, run_attempt=1, html_url=runtime.run_link(runtime.BUILDS, 21),
                path=".github/workflows/builds-release.yml", event="workflow_dispatch", head_branch="main",
                head_sha=CANDIDATE, status="completed", conclusion="success",
                repository={"full_name": "Hexalith/" + runtime.BUILDS})


class NightlyHold(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.transport = Mock(budget=runtime.Budget())
        self.identity = {"runId": 10, "attempt": 1, "source": CANDIDATE}

    def test_registered_target_fails_before_lookup_and_builds_stays_eligible(self):
        (self.root / "barrier-cleared").touch()
        for name in ALIASES:
            with self.subTest(repository=name):
                state = nightly.initial(self.identity, [name])
                with patch.object(nightly.rt, "Git"):
                    self.assertEqual(nightly.select(state, self.transport, self.root), {"slot_02": runtime.BUILDS})
                held, builds = state["targets"]
                self.assertEqual((held["eligibility"], held["dispatch"]), ("failed", "failed"))
                self.assertEqual(builds["eligibility"], "eligible")
                self.assertEqual(nightly.permit(state, "dispatch", 2, Mock(), None, lambda: 23)["active"], "true")
                self.assertEqual(self.transport.mock_calls, [])
                run = builds_run()
                base = "https://api.github.com/repos/Hexalith/Hexalith.Builds/actions/"
                opener = Opener([dict(workflow_run_id=21, html_url=run["html_url"], run_url=base + "runs/21"), run])
                budget = runtime.Budget(token_epoch=2, clock=Clock(2))
                transport = Mock(api=runtime.API(budget, opener=opener), budget=budget)
                self.assertTrue(nightly.dispatch_target(state, builds, transport, TOKEN))
                self.assertEqual([(req.get_method(), req.full_url) for req, _ in opener.requests],
                                 [("POST", base + "workflows/builds-release.yml/dispatches"), ("GET", base + "runs/21")])
                builds["outcome"] = completed(runtime.BUILDS, "nothing")["outcome"]
                self.assertEqual(nightly.finalize(state, "dispatch", False, None), 1)
                self.assertEqual(nightly.finalize(state, "publish-ready", False, None), 1)
                self.assertEqual((held["verdict"], builds["verdict"], state["result"]), ("fail", "pass", "fail"))

    def test_in_flight_handoff_never_requests_a_works_token_or_polls_it(self):
        state = nightly.initial(self.identity, [WORKS])
        state.update(wait={"started": 1, "deadline": 18001}, phase="wait",
                     builds={"tag": "v6.24.0", "sha": ACCEPTED})
        held, builds = state["targets"]
        for item in (held, builds):
            item.update(completed(item["repository"]), status="in_progress", conclusion="", outcome=None)
        runtime.validate_state(state, [WORKS], self.identity, "wait")
        for phase in nightly.WAIT_PHASES:
            values = nightly.permit(state, phase, None, Mock(started=1), self.root, lambda: 2)
            self.assertEqual(values["repositories"], runtime.BUILDS)
            self.assertEqual(values["active"], "true")
        clock = Clock(2)
        budget = runtime.Budget(token_epoch=2, clock=clock)
        opener = Opener([builds_run(), builds_run()])
        transport = Mock(api=runtime.API(budget, repositories=(WORKS, runtime.BUILDS), opener=opener), budget=budget)
        with patch.object(nightly, "outcome", return_value=completed(runtime.BUILDS, "nothing")["outcome"]) as read:
            self.assertEqual(nightly.poll(state, transport, TOKEN, self.root, Mock(), clock, clock.sleep), 0)
        self.assertEqual(read.call_args.args[0]["repository"], runtime.BUILDS)
        self.assertEqual([req.full_url for req, _ in opener.requests],
                         ["https://api.github.com/repos/Hexalith/Hexalith.Builds/actions/runs/21"] * 2)
        self.assertEqual(held["status"], "in_progress")
        values = nightly.permit(state, "wait", None, Mock(started=1), self.root, lambda: 2)
        self.assertEqual(values, {"active": "false", "repositories": ""})
        self.assertFalse(nightly.needs_poll(held))
        self.assertEqual(nightly.finalize(state, "publish-ready", True, None), 1)
        self.assertEqual((held["verdict"], builds["verdict"]), ("fail", "pass"))

    def test_dispatch_and_publication_recheck_stale_positive_permissions(self):
        for name in ALIASES:
            with self.subTest(repository=name):
                pending = dict(nightly.row(name), eligibility="eligible", deliveredSha=ACCEPTED)
                ready = completed(name)
                for phase, item in (("dispatch", pending), ("publish-ready", ready)):
                    self.assertEqual(nightly.permit({"targets": [item]}, phase, 1, Mock(), None, lambda: 23),
                                     {"active": "false"})
                self.assertFalse(nightly.dispatch_target({}, pending, self.transport, TOKEN))
                self.assertEqual(pending["dispatch"], "failed")
                helpers = Mock()
                helpers.outcome.validate_outcome.return_value = ready["outcome"]
                for previous in ("pending", "published", "failed"):
                    row = dict(ready, publication=previous, reason="prior observation")
                    for _ in range(2):
                        self.assertFalse(publisher.publish_target(row, helpers, self.transport, self.root, Mock(), TOKEN))
                        helpers.outcome.validate_outcome.assert_not_called()
                        self.assertEqual(row["verdict"], "fail")
                        self.assertEqual(row["publication"], "published" if previous == "published" else "failed")
                        self.assertEqual(row["reason"].count(delivery.WORKS_HOLD), 1)
                        self.assertIn("prior observation", row["reason"])
                        self.assertEqual(row["outcome"], ready["outcome"])
                self.assertEqual(self.transport.mock_calls, [])

    def test_completed_and_skipped_handoffs_cannot_turn_the_aggregate_green(self):
        for result in ("published", "nothing", "disabled", "ready", "skipped"):
            with self.subTest(result=result):
                held = dict(completed(WORKS, result), verdict="pass")
                if result == "ready":
                    held["publication"] = "published"
                if result == "skipped":
                    held = dict(nightly.row(WORKS), eligibility="not-adopted", dispatch="skipped")
                evidence = deepcopy(held)
                builds = completed(runtime.BUILDS, "nothing")
                state = {"errors": [], "targets": [held, builds]}
                self.assertEqual(nightly.finalize(state, "dispatch", False, None), 1)
                self.assertEqual(held, evidence)
                summary = self.root / result
                self.assertEqual(nightly.finalize(state, "publish-ready", False, summary), 1)
                self.assertEqual((held["verdict"], builds["verdict"], state["result"]), ("fail", "pass", "fail"))
                self.assertIn("withheld", held["reason"])
                self.assertIn("| Hexalith.Works | fail |", summary.read_text())
                self.assertIn("| Hexalith.Builds | pass |", summary.read_text())
                for key in ("runId", "runAttempt", "dispatchHead", "outcome", "publication"):
                    self.assertEqual(held[key], evidence[key])

    def test_direct_and_low_level_writes_never_reach_the_wire(self):
        document = {"tag_name": "v2.3.0", "target_commitish": ACCEPTED, "draft": False}
        for name in ALIASES:
            with self.subTest(repository=name):
                api = runtime.API(repositories=(name, CONTROL), opener=Mock())
                with patch.object(api, "_request") as send:
                    with self.assertRaisesRegex(ValueError, "withheld"):
                        api.dispatch(name, "release.yml", {"delivered-sha": ACCEPTED}, TOKEN)
                    with self.assertRaisesRegex(ValueError, "withheld"):
                        api.publish_draft(name, 17, document, TOKEN)
                    send.assert_not_called()
                for method, suffix in (("POST", "actions/workflows/release.yml/dispatches"), ("PATCH", "releases/17")):
                    with self.assertRaisesRegex(ValueError, "withheld"):
                        api._request(method, f"/repos/Hexalith/{name}/{suffix}", TOKEN, document)
                    api._path(f"/repos/Hexalith/{CONTROL}/{suffix}", method)
                self.assertEqual(api.calls, 0)
                api.opener.open.assert_not_called()
                adapter = publisher._ReleaseApi(self.transport.api, name, TOKEN, Mock(), completed(name), "2.3.0")
                with self.assertRaisesRegex(ValueError, "withheld"):
                    adapter.publish_draft(17, document)
                self.assertEqual(self.transport.mock_calls, [])

    def test_delivery_observer_preserves_inventory_without_requesting_works_access(self):
        env = dict(GITHUB_REPOSITORY="Hexalith/Hexalith.CiCd", GITHUB_REF="refs/heads/main",
                   GITHUB_EVENT_NAME="schedule", GITHUB_SHA=CANDIDATE, GITHUB_RUN_ID="10", GITHUB_RUN_ATTEMPT="1",
                   BUMP_SHA=ACCEPTED, BUMP_PUSH_RESULT="pushed", NIGHTLY_DIRECTORY=str(self.root),
                   GITHUB_OUTPUT=str(self.root / "output"), HANDOFF_TOKEN=TOKEN)
        self.transport.api.get.return_value = dict(id=10, run_attempt=1, head_sha=CANDIDATE, head_branch="main",
            path=".github/workflows/nightly.yml", event="schedule", html_url=runtime.run_link(runtime.CICD, 10),
            repository={"full_name": "Hexalith/" + runtime.CICD}, created_at="2026-01-01T00:00:00Z")
        def call(operation):
            with patch.dict(os.environ, env, clear=True):
                return observer.main([operation], transport=self.transport, clock=Clock())
        with patch.object(observer.rt, "Git") as store:
            git = store.return_value
            git.resolve.side_effect = [CANDIDATE, ACCEPTED, ACCEPTED]
            git.ancestor.return_value = True
            git.items.return_value = {f"setup/{CONTROL}.yml": ("100644", "blob", ACCEPTED)}
            git.run.return_value = f"refs/heads/delivered/{WORKS} {ACCEPTED}\n".encode()
            self.assertEqual(call("initialize"), 0)
        path = self.root / "delivery-wait/report.json"
        state = observer.validate_state(delivery.read_state(path), self.identity)
        self.assertEqual(state["repositories"], [CONTROL, WORKS])
        self.assertEqual((self.root / "output").read_text(), "active=true\nrepositories=Hexalith.CiCd,Hexalith.Alpha\n")
        self.transport.reset_mock()
        self.assertEqual(call("permit"), 0)
        self.assertEqual(self.transport.api.repositories, {runtime.CICD, CONTROL})
        with self.assertRaisesRegex(ValueError, "withheld"):
            observer.observe_module({"repository": WORKS, "runId": 0}, self.transport.api, TOKEN, "2026-01-01T00:00:00Z")
        self.assertEqual(self.transport.api.mock_calls, [])
        state["delivery"] = dict(runId=11, attempt=1, head=ACCEPTED, link=runtime.run_link(runtime.CICD, 11),
                                 event="push", report="verified", status="completed", conclusion="success")
        delivery.atomic(path, state)
        self.assertEqual(call("finalize"), 1)
        state = observer.validate_state(delivery.read_state(path), self.identity)
        self.assertEqual(state["result"], "fail")
        self.assertIn("withheld", " ".join(state["errors"]))

    def test_pre_hold_handoff_cannot_select_or_resume_a_ready_draft(self):
        state = nightly.initial(self.identity, [WORKS])
        state.update(phase="wait", wait={"started": 1, "deadline": 18001},
                     builds={"tag": "v6.24.0", "sha": ACCEPTED}, targets=[completed(WORKS), completed(runtime.BUILDS)])
        self.transport.api.get.return_value = {"id": 13, "name": "hexalith-nightly-wait-continuation-1",
                                              "expired": False, "workflow_run": {"id": 10}}
        self.transport.api.artifact_member.return_value = deepcopy(state)
        self.transport.helpers.return_value.source = ACCEPTED
        self.transport.helpers.return_value.outcome.validate_outcome.side_effect = lambda value: value
        env = dict(GITHUB_REPOSITORY="Hexalith/Hexalith.CiCd", GITHUB_REF="refs/heads/main",
                   GITHUB_EVENT_NAME="schedule", GITHUB_SHA=CANDIDATE, GITHUB_RUN_ID="10", GITHUB_RUN_ATTEMPT="1",
                   NIGHTLY_DIRECTORY=str(self.root), NIGHTLY_ARTIFACT_ID="13", HANDOFF_TOKEN=TOKEN, TARGET_TOKEN=TOKEN,
                   GITHUB_OUTPUT=str(self.root / "output"))
        def call(*args):
            with (patch.dict(os.environ, env, clear=True), patch.object(tempfile, "tempdir", str(self.root)),
                  patch.object(nightly, "committed", return_value=(Mock(), [WORKS]))):
                return nightly.main([*args, "--phase", "publish-ready"], transport=self.transport, clock=lambda: 30)
        self.assertEqual(call("initialize"), 0)
        self.assertEqual((self.root / "output").read_text(), "slot_02=Hexalith.Builds\n")
        # An interrupted job can upload the last snapshot without ever finalizing.
        def interrupted():
            saved = runtime.read_state(self.root / "nightly.json", [WORKS], self.identity, "nightly")
            item = saved["targets"][0]
            self.assertEqual((item["verdict"], saved["result"]), ("fail", "fail"))
            self.assertIn("withheld", item["reason"])
            self.assertEqual(item["outcome"], state["targets"][0]["outcome"])
            return saved
        self.assertEqual(interrupted()["targets"][1]["verdict"], "pending")
        self.transport.reset_mock()
        self.assertEqual(call("publish", "--slot", "1"), 1)
        self.assertEqual(self.transport.mock_calls, [])
        self.assertEqual(call("finalize"), 1)
        persisted = interrupted()
        held = persisted["targets"][0]
        persisted["targets"][1] = dict(completed(runtime.BUILDS, "nothing"), verdict="pass")
        for previous, diagnosis in (("published", "GitHub publication verified"), ("failed", "uncertain PATCH")):
            held.update(publication=previous, reason=diagnosis, verdict="pass" if previous == "published" else "fail")
            persisted.update(result=held["verdict"], errors=[])
            runtime.atomic(self.root / "nightly.json", persisted)
            for _ in range(2):
                self.assertEqual(call("permit", "--slot", "1"), 0)
                self.assertEqual(interrupted()["targets"][0]["publication"], previous)
                self.assertEqual(call("publish", "--slot", "1"), 1)
                self.assertEqual(interrupted()["targets"][0]["publication"], previous)
                self.assertEqual(call("finalize"), 1)
                retry = interrupted()
                item = retry["targets"][0]
                self.assertEqual((item["publication"], retry["targets"][1]["verdict"]), (previous, "pass"))
                self.assertIn(diagnosis, item["reason"])
                self.assertEqual(item["reason"].count(delivery.WORKS_HOLD), 1)
                self.assertEqual(self.transport.mock_calls, [])

    def test_later_held_works_target_does_not_reduce_earlier_target_budget(self):
        parent = runtime.Budget(started=100, job_seconds=nightly.TARGET_REPORT_RESERVE + 80, clock=lambda: 100)
        unheld_later = "Hexalith.Zeta"
        for name in ALIASES:
            for phase in ("dispatch", "publish-ready"):
                with self.subTest(repository=name, phase=phase):
                    if phase == "dispatch":
                        control = dict(nightly.row(CONTROL), eligibility="eligible", dispatch="pending")
                        held = dict(nightly.row(name), eligibility="eligible", dispatch="pending")
                        sibling = dict(nightly.row(unheld_later), eligibility="eligible", dispatch="pending")
                    else:
                        control = completed(CONTROL)
                        held = completed(name)
                        sibling = completed(unheld_later)
                    without_held = nightly.target_budget(parent, {"targets": [control]}, phase, 1)
                    with_held = nightly.target_budget(parent, {"targets": [control, held]}, phase, 1)
                    with_sibling = nightly.target_budget(parent, {"targets": [control, sibling]}, phase, 1)
                    self.assertEqual(with_held.deadline, without_held.deadline)
                    self.assertGreater(with_held.deadline, with_sibling.deadline)

    def test_unbound_held_publication_flags_without_valid_run_id_reset_to_failed(self):
        env = dict(GITHUB_REPOSITORY="Hexalith/Hexalith.CiCd", GITHUB_REF="refs/heads/main",
                   GITHUB_EVENT_NAME="schedule", GITHUB_SHA=CANDIDATE, GITHUB_RUN_ID="10", GITHUB_RUN_ATTEMPT="1",
                   NIGHTLY_DIRECTORY=str(self.root), TARGET_TOKEN=TOKEN, GITHUB_OUTPUT=str(self.root / "output"))
        runtime.atomic(self.root / "job.json", {"phase": "publish-ready", "started": 20})
        for name in ALIASES:
            for previous in ("published", "skipped"):
                with self.subTest(repository=name, previous=previous):
                    state = nightly.initial(self.identity, [name])
                    state.update(phase="nightly", wait={"started": 1, "deadline": 18001},
                                 builds={"tag": "v6.24.0", "sha": ACCEPTED})
                    state["targets"][0].update(eligibility="failed", dispatch="failed", runId=0, runAttempt=0, link="",
                                               publication=previous, reason="stale flag")
                    runtime.validate_state(state, [name], self.identity, "nightly")
                    runtime.atomic(self.root / "nightly.json", state)
                    self.transport.reset_mock()
                    with (patch.dict(os.environ, env, clear=True), patch.object(tempfile, "tempdir", str(self.root)),
                          patch.object(nightly, "committed", return_value=(Mock(), [name]))):
                        self.assertEqual(nightly.main(["publish", "--slot", "1", "--phase", "publish-ready"],
                                                      transport=self.transport, clock=lambda: 30), 1)
                    self.assertEqual(self.transport.mock_calls, [])
                    saved = runtime.read_state(self.root / "nightly.json", [name], self.identity, "nightly")
                    item = saved["targets"][0]
                    self.assertEqual((item["publication"], item["verdict"], saved["result"]), ("failed", "fail", "fail"))
                    self.assertIn(delivery.WORKS_HOLD, item["reason"])
                    self.assertIn("stale flag", item["reason"])
        for bad_run_id in (0, -1, True, None, "21"):
            for previous in ("published", "skipped", "pending"):
                with self.subTest(run_id=bad_run_id, previous=previous):
                    row = dict(nightly.row(WORKS), runId=bad_run_id, publication=previous, reason="unbound")
                    runtime.publication_failure(row, RuntimeError("withheld"))
                    self.assertEqual((row["publication"], row["verdict"]), ("failed", "fail"))
                    self.assertIn(delivery.WORKS_HOLD, row["reason"])
                    self.assertIn("unbound", row["reason"])
        bound_skipped = dict(completed(WORKS), publication="skipped", reason="already skipped")
        runtime.publication_failure(bound_skipped, RuntimeError("withheld"))
        self.assertEqual((bound_skipped["publication"], bound_skipped["verdict"]), ("skipped", "fail"))


if __name__ == "__main__":
    unittest.main()
