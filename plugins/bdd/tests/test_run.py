"""Offline workflow transitions with synthetic worker reports and publication receipts."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/run/scripts"
sys.path.insert(0, str(SCRIPTS))
from run import execute

HOME = Path("bdd/features/preview-seat")
SPEC = str(HOME / "spec.md")
A, B = "a" * 64, "b" * 64
TARGET = {"repo": "sample/workshop", "base": "main", "branch": "preview"}
COMMIT = "c" * 40
PR = "https://example.invalid/sample/workshop/pull/1"
REPORT = {"review": "reviews", "implement": "implementation", "verify": "verification",
          "deliver": "delivery", "maintain": "changes"}


LUNA = {"model": "gpt-6-luna", "reasoning_effort": "high"}
SOL = {"model": "gpt-6.2-sol", "reasoning_effort": "medium"}
ASTRA = {"model": "gpt-6.3-astra", "reasoning_effort": "high"}


class RecordingHost:
    """Observe native arguments before acceptance, including rejected attempts."""
    def __init__(self, *catalog):
        self.catalog = catalog
        self.attempts = []
        self.starts = []

    def spawn_agent(self, *, message, **arguments):
        self.attempts.append(dict(message=message, **arguments))
        settings = {k: v for k, v in arguments.items() if k in ("model", "reasoning_effort")}
        if settings and settings not in self.catalog:
            raise ValueError("unsupported settings")
        self.starts.append(arguments["task_name"])
        return {"requested": settings, "confirmed": {"model": settings["model"]} if settings else {}}


class RunTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(temp.name)
        HOME.mkdir(parents=True)
        Path(SPEC).write_bytes(b"Preview sends no request.\n")

    def start(self, name="first", **options):
        self.state = execute(SPEC, "start", {"run": name, **options})

    def send(self, action, **data):
        payload = dict(run=self.state["run"], owner=self.state.get("owner"), **data)
        self.state = execute(SPEC, action, payload)

    def claims(self):
        path = HOME / "runs" / self.state["run"] / "events.jsonl"
        events = map(json.loads, path.read_text().splitlines())
        return [e["phase"] for e in events if e["event"] == "claimed"]

    def claim(self, index=0):
        self.send("claim", task=self.state["queue"][index]["id"], authorized=self.state["phase"],
                  candidate=self.state["candidate"], target=self.state["target"])

    def finish(self, outcome, index=0, candidate=A, **data):
        phase = self.state["phase"]
        task = self.state["queue"][index]["id"]
        if phase in REPORT and outcome not in ("denied", "unknown", "blocked"):
            report = HOME / REPORT[phase] / f"{self.state['run']}-{task}.md"
            report.parent.mkdir(exist_ok=True)
            report.write_text(outcome + "\n", encoding="utf-8")
            data["report"] = str(report)
        self.send("finish", task=task, outcome=outcome, candidate=candidate, **data)

    def step(self, outcome, **data):
        self.claim()
        self.finish(outcome, **data)

    def build(self, *args, **options):
        self.start(*args, **options)
        self.step("clear")
        self.step("built")

    def test_early_dispatch_and_resumed_fallback(self):
        host = RecordingHost(LUNA)
        choice = dict(worker="inventory", preferred=LUNA, available=host.catalog, reason="bounded")
        command = [sys.executable, "-B", str(SCRIPTS / "run.py"), "prepare", json.dumps(choice)]
        early = json.loads(subprocess.check_output(command))
        receipt = host.spawn_agent(message="TRACE-37", **early["spawn_agent"])
        self.assertEqual(host.attempts, [dict(task_name="inventory", fork_turns="none",
                                              message="TRACE-37", **LUNA)])
        self.start(early=[dict(phase="investigate", selection=choice, **receipt)])
        self.step("clear")
        self.send("pause", reason="offline")
        self.send("resume")
        other = RecordingHost(ASTRA)
        choice = dict(worker="edit", preferred=SOL, available=other.catalog, reason="routine")
        self.send("claim", task="2", authorized="implement", selection=choice)
        receipt = other.spawn_agent(message="TRACE-37", **self.state["spawn_agent"])
        self.assertEqual(other.attempts, [dict(task_name="edit", fork_turns="none",
                                               message="TRACE-37", **ASTRA)])
        self.send("observe", task="2", worker="edit", **receipt)
        self.finish("built")
        records = execute(SPEC, "status", {})["selections"]
        self.assertEqual([(r["phase"], r["task"], r["requested"]) for r in records],
                         [("investigate", "inventory", LUNA), ("implement", "2", ASTRA)])
        self.assertEqual(records[1]["preferred"], SOL)
        self.assertEqual(records[1]["fallback"], "unavailable")
        self.assertEqual(records[1]["confirmed"], {"model": ASTRA["model"]})
        for file in (HOME / "runs/first").iterdir():
            self.assertNotIn("TRACE-37", file.read_text())

    def test_required_override_blocks_before_correction_claim(self):
        self.build(limit=1)
        self.step("defect", finding="race")
        host = RecordingHost()
        choice = dict(worker="repair", preferred=ASTRA, available=host.catalog,
                      reason="complex", exact=["reasoning_effort"])
        self.send("claim", task="4", authorized="implement", selection=choice)
        if "spawn_agent" in self.state:
            host.spawn_agent(message="repair", **self.state["spawn_agent"])
        self.assertEqual(host.attempts, [])
        self.assertEqual(self.state["hold"], "blocked")
        self.assertEqual(self.state["remaining"], 1)
        self.assertEqual(self.claims().count("implement"), 1)
        self.send("resume", candidate=A, resolved={"4": "resolved"})
        choice.update(worker="repair2", exact=[])
        self.send("claim", task="4", authorized="implement", selection=choice)
        receipt = host.spawn_agent(message="repair", **self.state["spawn_agent"])
        self.assertEqual(host.attempts, [dict(message="repair", task_name="repair2", fork_turns="none")])
        self.assertEqual(host.starts, ["repair2"])
        self.send("observe", task="4", worker="repair2", **receipt)
        self.assertEqual(self.state["remaining"], 0)
        held, started = execute(SPEC, "status", {})["selections"]
        self.assertIsNone(held["requested"])
        self.assertEqual(started["requested"], {})
        self.assertEqual(started["fallback"], "unavailable")

    def test_prompt_only_control_and_reconciled_handoff(self):
        self.build(limit=1)
        self.step("defect", finding="race")
        host = RecordingHost(LUNA, ASTRA)
        prompt = "Luna High TRACE-37"
        for worker, setting in [("locate", LUNA), ("diagnose", ASTRA)]:
            choice = dict(worker=worker, preferred=setting, available=host.catalog,
                          reason="bounded" if worker == "locate" else "complex",
                          escalated=worker == "diagnose")
            self.send("claim", task="4", authorized="implement", selection=choice)
            arguments = self.state["spawn_agent"]
            self.assertEqual(arguments, dict(task_name=worker, fork_turns="none", **setting))
            if worker == "locate":
                # A successful worker, same prompt, both overrides lost in transit.
                arguments.pop("model")
                arguments.pop("reasoning_effort")
            receipt = host.spawn_agent(message=prompt, **arguments)
            self.send("observe", task="4", worker=worker, **receipt)
            if worker == "locate":
                self.finish("blocked", reason="reconcile")
                self.send("resume", candidate=A, resolved={"4": "resolved"})
        self.assertEqual(host.starts, ["locate", "diagnose"])
        self.assertEqual(self.state["remaining"], 0)
        first, second = execute(SPEC, "status", {})["selections"]
        self.assertTrue(first["mismatch"])
        self.assertEqual(first["requested"], {})
        self.assertTrue(second["escalated"])
        self.assertFalse(second["mismatch"])
        self.assertEqual(second["requested"], ASTRA)

    def test_local_correction_and_independent_retest(self):
        self.build()
        self.step("defect", finding="reserve")
        self.step("built", candidate=B)
        self.claim()
        with self.assertRaisesRegex(ValueError, "stale"):
            self.finish("pass", candidate=A)
        self.finish("pass", candidate=B)
        self.step("ready", candidate=B)
        self.assertEqual(self.claims(), ["review", "implement", "verify", "implement",
                                         "verify", "deliver"])
        self.assertEqual(self.state["hold"], "locally-ready")
        self.assertTrue(self.state["ready"])
        self.assertFalse(self.state["receipts"])

    def test_limits_survive_resume_and_exclude_evidence(self):
        for limit, options in [(5, {}), (2, {"limit": 2})]:
            with self.subTest(limit=limit):
                self.build(f"limit-{limit}", **options)
                self.step("gap", method="screen")
                for i in range(limit):
                    self.step("defect", finding=f"issue-{i}")
                    self.assertEqual(self.state["remaining"], limit - i)
                    self.step("built")
                    if i == 0:
                        self.send("pause", reason="unavailable")
                        self.send("resume", candidate=A)
                self.step("defect", finding="other")
                self.assertEqual(self.state["hold"], "limit")
                self.assertEqual(self.claims().count("implement"), 1 + limit)

    def test_no_progress_stops_early(self):
        self.build()
        self.step("defect", finding="reserve")
        self.step("built")
        self.step("defect", finding="reserve")
        self.assertEqual(self.state["hold"], "stalled")
        self.assertEqual(self.state["remaining"], 4)

    def test_delivery_gap_requires_new_evidence(self):
        self.build()
        self.step("pass")
        self.step("gap", method="screen")
        self.assertEqual(self.state["phase"], "verify")
        self.step("gap", method="screen")
        self.assertEqual(self.state["hold"], "no-new-evidence")
        with self.assertRaisesRegex(ValueError, "new method"):
            self.send("resume", candidate=A, new_evidence="screen")
        self.send("resume", candidate=A, new_evidence="sender")
        self.step("pass")
        self.step("ready")
        self.assertEqual(self.claims().count("implement"), 1)

    def test_pause_for_capacity_and_approved_maintenance(self):
        self.start()
        self.send("pause", reason="unavailable")
        self.assertEqual(self.claims(), [])
        self.send("resume")
        self.step("clear")
        self.send("hold")
        self.send("resume", change=True)
        self.assertEqual(self.state["phase"], "maintain")
        self.claim()
        Path(SPEC).write_bytes(b"Preview sends no request even if rejected.\n")
        self.finish("applied")
        self.step("clear")
        self.assertEqual(self.claims(), ["review", "maintain", "review"])

    def test_interrupted_access_holds_affected_scope(self):
        self.build()
        self.send("split", parts=[["tuesday"], ["wednesday"]])
        self.claim()
        task = self.state["queue"][0]["id"]
        self.send("resume", takeover=self.state["owner"], inactive=True, candidate=A)
        self.assertEqual(self.state["queue"][0]["status"], "unknown")
        with self.assertRaises(ValueError):
            self.claim()
        self.claim(1)
        self.finish("pass", 1)
        self.assertEqual(self.state["hold"], "blocked")
        self.send("resume", candidate=A, resolved={task: "never-dispatched"})
        self.claim()
        self.finish("denied", reason="trace")
        self.send("resume", candidate=A)
        self.assertEqual(self.state["hold"], "blocked")
        with self.assertRaises(ValueError):
            self.send("resume", candidate=A, resolved={task: "never-dispatched"})
        self.send("resume", candidate=A, resolved={task: "restriction-removed"})
        self.step("pass")
        self.assertEqual(self.state["phase"], "deliver")

    def test_disjoint_edits_only_then_verify_integrated_candidate(self):
        self.start()
        self.step("clear")
        self.send("split", parts=[["app/ui"], ["handler.py"], ["app/ui/seat.py"]])
        self.claim()
        self.claim(1)
        with self.assertRaisesRegex(ValueError, "scope"):
            self.claim(2)
        self.finish("built")
        self.claim(2)
        self.finish("built", 2)
        self.assertEqual(self.state["phase"], "implement")
        self.finish("built", 1)
        self.step("pass", candidate=B)
        self.assertEqual(self.state["candidate"], B)

    def publish_to_pr(self):
        self.build(target=TARGET)
        self.step("pass")
        self.step("ready")
        self.step("committed", commit=COMMIT, candidate=B)
        self.assertFalse(self.state["ready"])
        self.step("pass", candidate=B)
        self.step("ready", candidate=B)
        self.step("checked", commit=COMMIT, base_tip="a" * 40, branch_tip="absent")
        self.step("pushed", commit=COMMIT)

    def test_simultaneous_resumes_one_pr_dispatch(self):
        self.publish_to_pr()
        self.send("pause", reason="offline")
        barrier = threading.Barrier(2, timeout=10)

        def resume(_):
            barrier.wait()
            response = execute(SPEC, "resume", {"run": "first", "candidate": B})
            if "owner" in response:
                self.state = response
                self.claim()
            return response

        with ThreadPoolExecutor(2) as pool:
            responses = list(pool.map(resume, range(2)))
        self.assertIn({"run": "first", "active": True, "phase": "pr"}, responses)
        self.assertEqual(self.claims().count("pr"), 1)
        self.finish("opened", commit=COMMIT, url=PR)
        self.assertEqual(self.state["hold"], "delivered")

    def test_reuse_pr_receipt_after_interruption(self):
        self.publish_to_pr()
        task = self.state["queue"][0]["id"]
        with self.assertRaisesRegex(ValueError, "authority"):
            self.send("claim", task=task, target=TARGET, candidate=B)
        self.claim()
        receipt = {"outcome": "opened", "commit": COMMIT, "url": PR}
        self.send("resume", takeover=self.state["owner"], inactive=True,
                  candidate=B, resolved={task: receipt})
        self.assertEqual(self.state["receipts"]["url"], PR)
        self.assertEqual(self.state["hold"], "delivered")
        self.assertEqual(self.claims().count("pr"), 1)

    def test_resume_approved_change_before_reverification(self):
        for name, candidate, approved in [("build-only", B, False), ("same", A, True),
                                          ("both", B, True)]:
            with self.subTest(name=name):
                self.build(name)
                self.step("pass")
                self.send("pause", reason="approved-change")
                self.send("resume", candidate=candidate, change=approved)
                if approved:
                    self.assertEqual(self.state["phase"], "maintain")
                    self.claim()
                    Path(SPEC).write_text(f"Updated preview rule for {name}\n")
                    self.finish("applied")
                    self.assertEqual(self.state["phase"], "review")
                    self.step("clear")
                    self.step("built", candidate=candidate)
                self.assertEqual(self.state["phase"], "verify")
                self.step("pass", candidate=candidate)
                self.step("ready", candidate=candidate)
                self.assertEqual(self.state["hold"], "locally-ready")

    def test_resume_drained_implementation_uses_current_build(self):
        for corrective in (False, True):
            for changed in (False, True):
                with self.subTest(corrective=corrective, changed=changed):
                    self.start(f"drain-{int(corrective)}-{int(changed)}")
                    self.step("clear")
                    if corrective:
                        self.step("built")
                        self.step("defect", finding="reserve")
                    built = B if corrective else A
                    current = "c" * 64 if changed else built
                    self.claim()
                    self.send("pause", reason="delegation-unavailable")
                    self.finish("built", candidate=built)
                    self.send("resume", candidate=current)
                    self.assertEqual(self.state["phase"], "verify")
                    self.assertEqual(self.state["candidate"], current)
                    self.claim()
                    if changed:
                        with self.assertRaisesRegex(ValueError, "stale"):
                            self.finish("pass", candidate=built)
                    self.finish("pass", candidate=current)
                    self.assertEqual(self.state["phase"], "deliver")

    def test_resume_interrupted_split_keeps_independent_work_current(self):
        for name, current in [("same", A), ("changed", B)]:
            with self.subTest(name=name):
                self.build(name)
                self.send("split", parts=[["trace/tuesday"], ["trace/wednesday"]])
                self.claim()
                tuesday = self.state["queue"][0]["id"]
                self.send("resume", takeover=self.state["owner"], inactive=True, candidate=current)
                self.assertEqual(self.state["queue"][0]["status"], "unknown")
                with self.assertRaises(ValueError):
                    self.claim()
                self.claim(1)
                self.finish("pass", 1, candidate=current)
                self.assertEqual(self.state["hold"], "blocked")
                self.assertEqual(self.claims().count("verify"), 2)
                self.send("resume", candidate=current, resolved={tuesday: "never-dispatched"})
                self.step("pass", candidate=current)
                self.assertEqual(self.claims().count("verify"), 3)
                self.assertEqual(self.state["phase"], "deliver")

    def test_resume_interrupted_split_discards_prior_build_pass(self):
        self.build()
        self.send("split", parts=[["trace/tuesday"], ["trace/wednesday"], ["screen"]])
        self.claim(2)
        self.finish("pass", 2, candidate=A)
        self.claim()
        self.send("resume", takeover=self.state["owner"], inactive=True, candidate=B)
        self.assertFalse(any(t["status"] == "done" and t.get("outcome") == "pass"
                             for t in self.state["queue"]))
        self.assertFalse(self.state["ready"])
        self.assertNotIn("deliver", self.claims())
        self.assertEqual(self.state["queue"][2]["status"], "queued")
        self.assertEqual(self.state["queue"][2]["paths"], ["screen"])
        self.assertNotEqual(self.state["queue"][2]["id"], "3.3")
        for i in (1, 2):
            self.claim(i)
            self.finish("pass", i, candidate=B)
        self.assertEqual(self.state["hold"], "blocked")
        self.assertEqual(self.state["queue"][0]["status"], "unknown")
        self.assertTrue((HOME / "verification/first-3.3.md").is_file())

    def test_resume_keeps_approved_change_until_interrupted_work_is_resolved(self):
        self.build()
        self.claim()
        task = self.state["queue"][0]["id"]
        self.send("resume", takeover=self.state["owner"], inactive=True, change=True, candidate=B)
        self.assertEqual(self.state["hold"], "blocked")
        self.send("resume", candidate=B, resolved={task: "never-dispatched"})
        self.assertEqual(self.state["phase"], "maintain")
        self.assertEqual(self.claims().count("verify"), 1)

    def test_resume_reuses_only_current_verification(self):
        self.build()
        self.step("pass")
        self.send("pause", reason="interrupted")
        self.send("resume", candidate=A)
        self.assertEqual(self.state["phase"], "deliver")
        self.send("pause", reason="interrupted")
        self.send("resume", candidate=B)
        self.assertEqual(self.state["phase"], "verify")
        self.step("pass", candidate=B)
        self.step("ready", candidate=B)
        self.assertEqual(self.claims().count("verify"), 2)

    def test_permission_withdrawn_after_push(self):
        self.publish_to_pr()
        for target, action in [(TARGET, "push"), ({**TARGET, "base": "other"}, "pr")]:
            with self.assertRaisesRegex(ValueError, "authority"):
                self.send("claim", task=self.state["queue"][0]["id"], authorized=action,
                          target=target, candidate=B)
        self.send("pause", reason="permission-withdrawn")
        self.assertNotIn("pr", self.claims())
        self.assertEqual(self.state["receipts"]["push"], COMMIT)
        self.assertTrue(self.state["ready"])

    def test_busy_and_blocked_workers(self):
        self.build()
        self.send("split", parts=[["screen"], ["book"], ["waitlist"]])
        self.claim()
        with self.assertRaises(ValueError):
            self.claim()
        self.finish("blocked", reason="display")
        self.claim(1)
        self.finish("pass", 1)
        self.claim(2)
        self.finish("blocked", 2, reason="policy")
        self.assertEqual(self.state["hold"], "blocked")
        self.assertEqual([t.get("reason") for t in self.state["queue"]], ["display", None, "policy"])
        self.assertEqual(self.claims().count("verify"), 3)

    def test_altered_report_blocks_resume(self):
        self.build()
        self.step("pass")
        self.send("hold")
        report = next((HOME / "verification").glob("*.md"))
        report.write_text("different result")
        with self.assertRaisesRegex(ValueError, "stale"):
            self.send("resume", candidate=A)
        self.assertNotIn("deliver", self.claims())

    def test_reconcile_approved_rule_change_after_lost_reply(self):
        self.start()
        self.send("pause", reason="approved-change")
        self.send("resume", change=True)
        self.claim()
        Path(SPEC).write_bytes(b"Updated agreement")
        change = HOME / "changes/01.md"
        change.parent.mkdir()
        change.write_bytes(b"Approved revision, old rule retained")
        receipt = {"outcome": "applied", "report": str(change)}
        self.send("resume", takeover=self.state["owner"], inactive=True,
                  resolved={self.state["queue"][0]["id"]: receipt})
        self.assertEqual(self.state["phase"], "review")
        self.step("clear")
        self.assertEqual(self.claims().count("maintain"), 1)

    def test_authority_required_before_implementation(self):
        self.start()
        self.step("clear")
        with self.assertRaisesRegex(ValueError, "authorize"):
            self.send("claim", task=self.state["queue"][0]["id"])
        self.assertEqual(self.claims(), ["review"])

    def test_audit_must_bind_the_checked_destination(self):
        self.build(target=TARGET)
        self.step("pass")
        self.step("ready")
        self.step("committed", commit=COMMIT)
        self.claim()
        with self.assertRaisesRegex(ValueError, "destination"):
            self.finish("checked", commit=COMMIT)
        self.finish("checked", commit=COMMIT, base_tip="a" * 40, branch_tip="absent")
        self.send("pause", reason="offline")
        self.send("resume", candidate=A)
        self.assertEqual(self.state["receipts"]["base_tip"], "a" * 40)
        self.assertEqual(self.state["receipts"]["branch_tip"], "absent")
        self.assertNotIn("push", self.claims())

    def test_no_reuse_of_unverified_publication_claim(self):
        self.build(target=TARGET)
        self.step("pass")
        self.step("ready")
        self.claim()
        self.finish("unknown", reason="lost-reply")
        interrupted = self.state["queue"][0]["id"]
        with self.assertRaisesRegex(ValueError, "resolution"):
            self.send("resume", candidate=A, resolved={interrupted: "resolved"})
        self.assertEqual(self.claims().count("commit"), 1)
        self.assertTrue(self.state["ready"])

    def test_relocated_cli_to_local_ready(self):
        # Exercise the public checkpoint interface in a fresh process for every decision.
        folder = Path("Installed skills") / "run" / "scripts"
        folder.mkdir(parents=True)
        for name in ("run.py", "store.py", "dispatch.py"):
            (folder / name).write_bytes((SCRIPTS / name).read_bytes())
        command = [sys.executable, "-B", str(folder / "run.py"), SPEC]
        state = {}

        def invoke(action, **values):
            ids = {k: state[k] for k in ("run", "owner") if k in state}
            if action in ("claim", "finish"):
                values["task"] = state["queue"][0]["id"]
            reply = subprocess.check_output(command + [action, json.dumps({**ids, **values})])
            self.assertNotIn(b"TRACE-37", reply)
            state.clear()
            state.update(json.loads(reply))

        invoke("start")
        for phase, outcome in [("review", "clear"), ("implement", "built"),
                               ("verify", "pass"), ("deliver", "ready")]:
            self.assertEqual(state["phase"], phase)
            invoke("claim", authorized=phase)
            report = HOME / REPORT[phase] / "01.md"
            report.parent.mkdir()
            report.write_text(outcome + "\n" + "TRACE-37" * 1024)
            invoke("finish", outcome=outcome, report=str(report), candidate=A)

        self.assertEqual(state["hold"], "locally-ready")
        self.assertNotIn("owner", state)
        checkpoint = HOME / "runs" / state["run"]
        for name in ("state.json", "events.jsonl", "queue.json"):
            self.assertNotIn("TRACE-37", (checkpoint / name).read_text())

    def test_cli_start_and_status(self):
        command = [sys.executable, "-B", str(SCRIPTS / "run.py"), SPEC]
        started = json.loads(subprocess.check_output(command + ["start"]))
        status = json.loads(subprocess.check_output(command + ["status"]))
        self.assertEqual(status["run"], started["run"])
        self.assertEqual(status["phase"], "review")
        self.assertNotIn("owner", status)
