"""Offline workflow transitions with synthetic worker reports and publication receipts."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, contextmanager
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
from unittest.mock import patch
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/run/scripts"
sys.path.insert(0, str(SCRIPTS))
from dispatch import prepare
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
    @contextmanager
    def isolated_feature(self):
        """Independent examples have independent unfinished queues."""
        previous = os.getcwd()
        with tempfile.TemporaryDirectory() as directory:
            try:
                os.chdir(directory)
                HOME.mkdir(parents=True)
                Path(SPEC).write_bytes(b"Preview sends no request.\n")
                yield
            finally:
                os.chdir(previous)

    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(self.isolated_feature())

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

    def test_direct_routing(self):
        # A developer needs the actual first actor to honor both fields once.
        # Run the packaged entry helper, then a synthetic stage in its selected worker.
        def enter(**data):
            command = [sys.executable, "-B", SCRIPTS / "run.py", "prepare", json.dumps(data)]
            return json.loads(subprocess.check_output(command))

        low = dict(SOL, reasoning_effort="low")
        review = dict(ASTRA, reasoning_effort="medium")
        high = dict(SOL, reasoning_effort="high")
        cases = [("define", {}, SOL), ("review", {}, review), ("review", low, low),
                 ("review", {"reasoning_effort": "low"}, dict(review, reasoning_effort="low")),
                 ("review", {"model": SOL["model"]}, SOL), ("review", {}, review),
                 ("implement", {}, SOL), ("verify", {}, high), ("deliver", {}, SOL),
                 ("maintain", {}, high)]
        catalog = [low, SOL, high, review, dict(review, reasoning_effort="low")]
        host = RecordingHost(*catalog)
        results = []
        for index, (phase, pin, expect) in enumerate(cases):
            with self.subTest(phase=phase, pin=pin):
                worker = "stage_" + str(index)
                entry = enter(phase=phase, worker=worker, pins={phase: pin}, available=catalog)
                receipt = host.spawn_agent(message=phase, **entry["spawn_agent"])
                self.assertEqual(receipt["requested"], expect)
                self.assertEqual(host.attempts[-1], dict(task_name=worker, fork_turns="none",
                                                         message=phase, **expect))
                assigned = enter(phase=phase, worker=worker,
                                 selected={"worker": worker, "phase": phase})
                self.assertEqual(assigned, {"execute": phase})
                results.append((host.starts[-1], assigned["execute"]))
        self.assertEqual(results, [("stage_" + str(i), row[0]) for i, row in enumerate(cases)])
        self.assertEqual(len(host.attempts), len(cases))
        self.assertEqual(list(HOME.iterdir()), [Path(SPEC)])
        self.assertEqual(Path(SPEC).read_bytes(), b"Preview sends no request.\n")

    def test_fixed_and_selectable_contexts(self):
        high = dict(SOL, reasoning_effort="high")
        coordinator = dict(phase="run", worker="control", context="stage", available=[high])
        self.assertEqual(prepare(coordinator)["stage"], high)
        fixed = prepare(dict(coordinator, context="fixed", available=[]))
        self.assertEqual(fixed["selection"]["fallback"], "fixed")
        self.assertNotIn("spawn_agent", fixed)
        fixed_choice = dict(coordinator, context="fixed", available=[], guaranteed=["model"])
        pins = {"run": {"model": SOL["model"]}}
        with self.assertRaisesRegex(ValueError, "coordinator settings mismatch"):
            self.start(pins=pins, coordination=dict(selection=fixed_choice, inherited=["model"],
                                                    confirmed=LUNA))
        self.start(pins=pins, coordination=dict(selection=fixed_choice, inherited=["model"],
                                                confirmed=SOL))
        ordinary = dict(ASTRA, reasoning_effort="medium")
        self.send("claim", task="1", selection=dict(worker="fresh", available=[high, ordinary]))
        self.assertEqual(self.state["spawn_agent"], dict(task_name="fresh", fork_turns="none",
                                                        **ordinary))
        control, worker = execute(SPEC, "status", {})["selections"]
        self.assertEqual((control["phase"], control["fallback"]), ("run", "fixed"))
        self.assertIsNone(control["requested"])
        self.assertEqual(control["confirmed"], SOL)
        self.assertEqual(worker["recommended"], ordinary)
        review = dict(worker="reader", phase="review", available=[])
        self.assertEqual(prepare(dict(review, context="fixed"))["selection"]["fallback"], "fixed")
        limited = prepare(dict(review, fallback="no-override-authority"))
        self.assertEqual(limited["spawn_agent"], dict(task_name="reader", fork_turns="none"))
        self.assertEqual(limited["selection"]["fallback"], "no-override-authority")
        required = dict(review, pins={"review": SOL}, context="fixed")
        self.assertEqual(prepare(required)["hold"], "required-setting")

    def test_scoped_pins_survive_resume(self):
        low = dict(SOL, reasoning_effort="low")
        review = dict(ASTRA, reasoning_effort="medium")
        host = RecordingHost(low, review, SOL)
        self.start(pins={"review": low})
        self.send("pause", reason="offline")
        self.send("resume")
        for task, outcome, expected in [("1", "clear", low), ("2", "built", SOL)]:
            worker = "a" + task
            self.send("claim", task=task, authorized=self.state["phase"],
                      selection=dict(worker=worker, available=host.catalog))
            receipt = host.spawn_agent(message="scope", **self.state["spawn_agent"])
            self.assertEqual(receipt["requested"], expected)
            self.send("observe", task=task, worker=worker, **receipt)
            self.finish(outcome)
        self.assertEqual(self.claims(), ["review", "implement"])
        records = execute(SPEC, "status", {})["selections"]
        self.assertEqual(records[0]["recommended"], review)
        self.assertEqual(records[0]["pins"], {"review": low})
        self.assertEqual(records[1]["pins"], {})

    def test_original_caller_guarantee_on_resume(self):
        # A different parent cannot stand in for an unknown original caller.
        host = RecordingHost()
        fields = ["model", "reasoning_effort"]
        pins = {"all": dict.fromkeys(fields)}
        self.start(pins=pins)
        self.send("pause", reason="offline")
        self.send("resume")
        self.send("claim", task="1", selection=dict(worker="wrong_parent", available=[]))
        if "spawn_agent" in self.state:
            host.spawn_agent(message="review", **self.state["spawn_agent"])
        self.assertEqual(host.attempts, [])
        self.assertEqual(self.claims(), [])
        self.assertEqual(self.state["hold"], "blocked")
        self.send("resume", resolved={"1": "resolved"})
        self.send("claim", task="1", selection=dict(worker="original", available=[],
                                                     guaranteed=fields))
        receipt = host.spawn_agent(message="review", **self.state["spawn_agent"])
        self.send("observe", task="1", worker="original", inherited=fields, **receipt)
        self.finish("clear")
        self.assertEqual(host.starts, ["original"])
        self.send("pause", reason="offline")
        self.send("resume", pins={})
        self.send("claim", task="2", authorized="implement",
                  selection=dict(worker="edit", available=[SOL]))
        self.assertEqual(self.state["spawn_agent"], dict(task_name="edit", fork_turns="none", **SOL))
        held, kept, changed = execute(SPEC, "status", {})["selections"]
        self.assertIsNone(held["planned"])
        self.assertEqual(kept["pins"], pins)
        self.assertEqual(kept["confirmed"], {})
        self.assertNotIn("fallback", kept)
        self.assertEqual(changed["pins"], {})

    def test_guarantee_needs_its_own_observation(self):
        for inherited, confirmed in [([], {}), (["model", "reasoning_effort"], LUNA)]:
            with self.subTest(inherited=inherited), self.isolated_feature():
                self.start(pins={"all": SOL})
                self.send("claim", task="1", selection=dict(worker="reviewer", available=[],
                                                           guaranteed=list(SOL)))
                self.send("observe", task="1", worker="reviewer", requested={},
                          inherited=inherited, confirmed=confirmed)
                self.finish("clear")
                self.assertEqual(self.state["queue"][0]["dispatch_hold"], "mismatch")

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

    def launch(self, host, worker, index=0, defaults=False):
        task = self.state["queue"][index]["id"]
        choice = dict(worker=worker, preferred=SOL, available=[] if defaults else host.catalog,
                      reason="routine")
        self.send("claim", task=task, selection=choice, authorized=self.state["phase"],
                  candidate=self.state["candidate"], target=self.state["target"])
        return host.spawn_agent(message="work", **self.state["spawn_agent"])

    def checkpoint(self):
        return json.loads((HOME / "runs" / self.state["run"] / "state.json").read_text())

    def test_review_dispatch_receipts(self):
        for route in ("finish", "resume"):
            for case in ("missing", "wrong", "conflict", "match", "default", "absent-default"):
                with self.subTest(route=route, case=case), self.isolated_feature():
                    self.start(f"{route}-{case}")
                    host = RecordingHost(SOL)
                    defaults = case.endswith("default")
                    receipt = self.launch(host, "alpha", defaults=defaults)
                    self.assertEqual(receipt["requested"], {} if defaults else SOL)
                    self.assertEqual(host.starts, ["alpha"])
                    if case not in ("missing", "absent-default"):
                        self.send("observe", task="1", worker="alpha",
                                  requested={} if case == "wrong" else receipt["requested"],
                                  confirmed={"model": LUNA["model"]} if case == "conflict" else {})
                    report = HOME / "reviews" / (self.state["run"] + ".md")
                    report.parent.mkdir(exist_ok=True)
                    report.write_text("clear")
                    result = dict(outcome="clear", report=str(report))
                    if route == "finish":
                        self.send("finish", task="1", **result)
                    else:
                        self.send("resume", takeover=self.state["owner"], inactive=True,
                                  resolved={"1": result})
                    saved = self.checkpoint()
                    accepted = case in ("match", "default")
                    self.assertEqual(saved["phase"], "implement" if accepted else "review")
                    self.assertEqual(sum(e["event"] == "completed" for e in saved["events"]),
                                     int(accepted))
                    self.assertEqual(str(report) in saved["inputs"], accepted)
                    self.assertEqual(report.read_text(), "clear")
                    if accepted:
                        self.assertEqual(saved["selections"][0]["confirmed"], {})
                    else:
                        self.assertEqual(saved["queue"][0]["worker"], "alpha")
                        self.assertIn("dispatch_hold", saved["queue"][0])

    def test_current_worker_only(self):
        for route in ("finish", "resume"):
            for sibling in (True, False):
                with self.subTest(route=route, sibling=sibling), self.isolated_feature():
                    self.build(f"{route}-{int(sibling)}")
                    host = RecordingHost(SOL)
                    if sibling:
                        self.send("split", parts=[["screen"], ["sender"]])
                    first = self.state["queue"][0]["id"]
                    old = self.launch(host, "alpha")
                    self.send("observe", task=first, worker="alpha", **old)
                    if sibling:
                        self.finish("pass")
                    else:
                        self.finish("blocked", reason="handoff")
                        self.send("resume", candidate=A, resolved={first: "resolved"})
                    task = self.state["queue"][-1]["id"]
                    new = self.launch(host, "beta", -1)
                    stale = dict(worker="alpha", **old)
                    report = HOME / "verification" / (self.state["run"] + ".md")
                    report.parent.mkdir(exist_ok=True)
                    report.write_text("pass")
                    result = dict(outcome="pass", report=str(report), candidate=A)
                    takeover = dict(candidate=A, takeover=self.state["owner"], inactive=True,
                                    resolved={task: result})
                    with self.assertRaisesRegex(ValueError, "wrong worker"):
                        if route == "finish":
                            self.send("observe", task=task, **stale)
                        else:
                            self.send("resume", observations={task: stale}, **takeover)
                    if route == "finish":
                        self.send("finish", task=task, **result)
                    else:
                        self.send("resume", **takeover)
                    saved = self.checkpoint()
                    self.assertEqual(saved["phase"], "verify")
                    self.assertIsNone(saved["selections"][-1]["requested"])
                    self.assertEqual(saved["selections"][0]["requested"], SOL)
                    if route == "finish":
                        self.send("observe", task=task, worker="beta", **new)
                        self.send("finish", task=task, **result)
                    else:
                        self.send("resume", observations={task: dict(worker="beta", **new)},
                                  candidate=A, resolved={task: result})
                    self.assertEqual(self.state["phase"], "deliver")
                    self.assertEqual(host.starts, ["alpha", "beta"])

    def test_recover_selected_correction_once(self):
        self.build(limit=1)
        self.step("defect", finding="reserve")
        host = RecordingHost(SOL)
        receipt = self.launch(host, "repair")
        report = HOME / "implementation/repair.md"
        report.write_text("built")
        result = {"4": dict(outcome="built", report=str(report), candidate=B)}
        self.send("resume", takeover=self.state["owner"], inactive=True, candidate=B,
                  resolved=result)
        self.assertEqual(self.state["hold"], "blocked")
        self.assertEqual(self.state["remaining"], 0)
        self.send("resume", candidate=B, resolved=result,
                  observations={"4": dict(worker="repair", **receipt)})
        self.assertEqual(self.state["phase"], "verify")
        self.assertEqual(self.state["candidate"], B)
        self.assertEqual(self.state["remaining"], 0)
        self.assertEqual(host.starts, ["repair"])
        self.assertEqual([e["event"] for e in self.checkpoint()["events"]
                          if e.get("task") == "4" and e["event"] in ("claimed", "completed")],
                         ["claimed", "completed"])

    def test_dispatch_never_clears_restrictions(self):
        for status in ("denied", "unknown", "blocked"):
            with self.subTest(status=status), self.isolated_feature():
                self.start(status)
                receipt = self.launch(RecordingHost(SOL), "alpha")
                guard = dict(code="inaccessible", role="leaf", scope=SPEC, input=SPEC)
                self.finish(status, reason="guard", **({"guard": guard} if status == "denied" else {}))
                observation = {"1": dict(worker="alpha", **receipt)}
                if status == "unknown":
                    self.send("resume", observations=observation)
                else:
                    with self.assertRaises(ValueError):
                        self.send("resume", observations=observation)
                    self.send("resume")
                self.assertEqual(self.state["queue"][0]["status"], status)
                self.assertEqual(self.state["hold"], "blocked")
                if status == "denied":
                    self.assertEqual(self.state["guards"][0]["input"], SPEC)

    def test_unobserved_findings_cannot_route_or_charge(self):
        for outcome in ("defect", "gap"):
            with self.subTest(outcome=outcome), self.isolated_feature():
                self.build(outcome, limit=1)
                self.launch(RecordingHost(SOL), "alpha")
                self.finish(outcome, finding="reserve", method="sender")
                saved = self.checkpoint()
                self.assertEqual(saved["queue"][0]["dispatch_hold"], "missing")
                self.assertEqual(saved["wave"], 3)
                self.assertIsNone(saved["finding"])
                self.assertEqual(saved["methods"], [])
                self.assertEqual(saved["remaining"], 1)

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
            with self.subTest(limit=limit), self.isolated_feature():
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

    def test_denied_pinned_parent(self):
        import run
        self.build()
        folder = str(HOME / "reviews")
        report = folder + "/first-1.md"
        initial = Path(report).read_bytes()
        self.send("split", parts=[[report], ["wednesday"], [folder + "/other"]])
        self.claim()
        self.finish("denied", reason="guard", guard={
            "code": "inaccessible", "role": "parent", "scope": folder, "input": report})
        with patch.object(run, "fingerprint", wraps=run.fingerprint) as calls:
            with self.assertRaisesRegex(ValueError, "scope unavailable"):
                self.claim(2)
            self.claim(1)
            self.finish("pass", 1)
            self.send("resume", candidate=A)
            with self.assertRaises(ValueError):
                self.send("resume", candidate=A, resolved={"3.1": "restriction-removed"})
            observed = [c.args[0] for c in calls.call_args_list]
            self.assertIn(SPEC, observed)
            self.assertNotIn(report, observed)
        self.assertEqual(self.state["hold"], "blocked")
        original = self.state["guards"][0]
        key = original["failure"]
        validation = {key: dict(basis="restriction-removed", evidence="host-lift-1")}
        Path(report).write_text("stale")
        with self.assertRaisesRegex(ValueError, "stale"):
            self.send("resume", candidate=A, validation=validation)
        self.assertEqual(execute(SPEC, "status", {"run": "first"})["guards"], [original])
        Path(report).write_bytes(initial)
        self.send("resume", candidate=A, validation=validation)
        self.assertEqual(self.state["remaining"], 5)
        self.assertEqual(self.state["queue"][0]["status"], "queued")
        history = json.loads((HOME / "runs/first/state.json").read_text())["events"]
        self.assertEqual(history[int(key)], dict(event="guard-failed", **original))
        self.assertEqual([e["basis"] for e in history if e.get("failure") == key and "basis" in e],
                         ["restriction-removed", "fresh-validation"])

    def test_interrupted_pinned_parent(self):
        import store
        tuesday, friday, other = "reports/tuesday.md", "reports/friday.md", "elsewhere.md"
        real_lstat = os.lstat

        def deny_parent(name, **options):
            if name == "reports":
                raise PermissionError
            return real_lstat(name, **options)

        for name in ("reported", "interrupted"):
            with self.subTest(name=name), self.isolated_feature():
                Path("reports").mkdir()
                for path in (tuesday, friday, other):
                    Path(path).write_text(path)
                self.start(name)
                self.step("clear", inputs=[tuesday, friday, other])
                self.step("built")
                self.send("split", parts=[[tuesday], [other], [friday]])
                self.claim()
                task = self.state["queue"][0]["id"]
                with patch.object(os, "lstat", side_effect=deny_parent):
                    with self.assertRaises(store.GuardError) as error:
                        store.read_input(tuesday)
                guard = error.exception.guard
                self.assertEqual(guard, dict(code="inaccessible", role="parent",
                                             scope="reports", input=tuesday))
                with patch.object(os, "lstat", wraps=real_lstat) as calls:
                    if name == "reported":
                        self.finish("denied", reason="guard", guard=guard)
                    self.send("resume", takeover=self.state["owner"], inactive=True, candidate=A)
                    self.claim(1)
                    with self.assertRaisesRegex(ValueError, "scope unavailable"):
                        self.claim(2)
                    self.finish("pass", 1)
                    seen = [c.args[0] for c in calls.call_args_list]
                    self.assertEqual(seen.count(other), 3)
                    self.assertEqual([p for p in seen if p in ("reports", "tuesday.md", "friday.md")], [])
                    self.assertEqual(self.state["hold"], "blocked")
                    with self.assertRaises(ValueError):
                        self.send("resume", candidate=A, resolved={task: "reconciled-safe"})
                    self.assertFalse(any(c.args[0] == "reports" for c in calls.call_args_list))

                state = HOME / "runs" / name / "state.json"
                before = json.loads(state.read_text())
                self.assertEqual(before["queue"][1]["status"], "done")
                if name == "reported":
                    key = before["guards"][0]["failure"]
                    proof = dict(validation={key: dict(basis="restriction-removed", evidence="lift")})
                else:
                    self.assertEqual(before.get("guards", []), [])
                    self.assertIn(dict(event="interrupted", task=task), before["events"])
                    proof = dict(resolved={task: "reconciled-safe"}, evidence={task: "host-check"})
                with patch.object(os, "lstat", wraps=real_lstat) as calls:
                    self.send("resume", candidate=A, **proof)
                    seen = [c.args[0] for c in calls.call_args_list]
                    self.assertIn("tuesday.md", seen)
                    self.assertIn("friday.md", seen)
                after = json.loads(state.read_text())
                self.assertEqual(after["events"][:len(before["events"])], before["events"])
                self.assertEqual(after["remaining"], 5)
                self.assertEqual(after["queue"][0]["status"], "queued")
                if name == "interrupted":
                    self.assertIn(dict(event="validation-authorized", task=task,
                                       basis="reconciled-safe", evidence="host-check"), after["events"])
                    self.assertIn(dict(event="resolved", task=task, basis="fresh-validation"),
                                  after["events"])

    def test_automatic_guard_and_fresh_validation(self):
        import run
        for code, basis in [("missing", "authorized-recheck"),
                            ("inaccessible", "restriction-removed"),
                            ("indeterminate", "reconciled-safe")]:
            with self.subTest(code=code), self.isolated_feature():
                self.start(name=code)
                error = run.GuardError(code, "leaf", SPEC, SPEC)
                with patch.object(run, "fingerprint", side_effect=error) as probe:
                    self.claim()
                    self.assertEqual(self.state["queue"][0]["status"], "queued")
                    self.send("resume")
                    failure = self.state["guards"][0]
                    self.assertEqual(failure["code"], code)
                    key = failure["failure"]
                    with self.assertRaises(ValueError):
                        self.send("resume", validation={key: basis})
                    probe.assert_called_once_with(SPEC)
                proof = {key: dict(basis=basis, evidence="host-1")}
                with patch.object(run, "fingerprint", wraps=run.fingerprint) as probe:
                    self.send("resume", validation=proof)
                    probe.assert_called_once_with(SPEC)
                self.assertEqual(self.state["guards"], [])
                self.assertEqual(self.state["remaining"], 5)
                self.claim()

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
        with self.assertRaises(ValueError):
            self.send("resume", candidate=A, resolved={task: "restriction-removed"})
        self.send("resume", candidate=A, resolved={task: "restriction-removed"},
                  evidence={task: "host-confirmation"})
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
        results = execute(SPEC, "status", {})["reports"]
        self.assertEqual([(r["task"], r["candidate"]) for r in results if r["phase"] == "implement"],
                         [("2.1", A), ("2.3", A), ("2.2", A)])
        self.step("pass", candidate=B)
        self.assertEqual(self.state["candidate"], B)

    def publish_to_pr(self, name="first"):
        self.build(name, target=TARGET)
        self.step("pass")
        self.step("ready")
        self.step("committed", commit=COMMIT, candidate=B)
        self.assertFalse(self.state["ready"])
        self.step("pass", candidate=B)
        self.step("ready", candidate=B)
        self.step("checked", commit=COMMIT, base_tip="a" * 40, branch_tip="absent")
        self.step("pushed", commit=COMMIT)

    def test_competing_starts(self):
        # Bound even a lock accidentally acquired twice in the same process.
        script = """
from concurrent.futures import ThreadPoolExecutor
import json, sys, threading
sys.path.insert(0, sys.argv[1])
from run import execute
barrier = threading.Barrier(2, timeout=5)
def start(name):
    barrier.wait()
    return execute(sys.argv[2], 'start', {'run': name})
with ThreadPoolExecutor(2) as pool:
    print(json.dumps(list(pool.map(start, ['amber', 'blue']))))
"""
        replies = json.loads(subprocess.check_output(
            [sys.executable, "-B", "-c", script, SCRIPTS, SPEC], timeout=12))
        winners = [r for r in replies if "owner" in r]
        self.assertEqual(len(winners), 1)
        self.state = winners[0]
        winner = self.state["run"]
        loser, = [r for r in replies if "owner" not in r]
        self.assertEqual(loser["blockers"], {winner: "active"})
        self.assertNotIn("spawn_agent", loser)
        self.assertEqual([p.name for p in (HOME / "runs").iterdir()], [winner])
        saved = self.checkpoint()
        self.assertEqual(saved["owner"], self.state["owner"])
        self.assertEqual(saved["phase"], "review")
        self.assertEqual(saved["queue"], [dict(id="1", paths=[], status="queued")])

    def test_misleading_pause(self):
        self.start("amber")
        self.send("pause", reason="locally-ready")
        before = self.checkpoint()
        conflict = execute(SPEC, "start", dict(run="blue"))
        self.assertEqual(conflict["blockers"], {"amber": "unfinished"})
        self.assertEqual(conflict["resume"], f'$bdd:run resume "{SPEC}" run ID amber')
        self.assertEqual(self.checkpoint(), before)
        self.assertFalse((HOME / "runs/blue").exists())
        self.send("resume")
        self.claim()
        self.assertEqual(self.claims(), ["review"])

    def test_reopen_completed_legacy_run(self):
        for change, phase in ((False, "verify"), (True, "maintain")):
            for sibling in (False, True):
                with self.subTest(change=change, sibling=sibling), self.isolated_feature():
                    self.build("amber")
                    self.step("pass")
                    self.step("ready")
                    before = self.checkpoint()
                    (HOME / "runs/amber/queue.json").write_text('[{"status":"queued"}]')
                    if sibling:
                        blue = execute(SPEC, "start", dict(run="blue"))
                        self.assertIn("owner", blue)
                        active = (HOME / "runs/blue/state.json").read_bytes()
                    result = execute(SPEC, "resume", dict(run="amber", change=change,
                                                          candidate=A if change else B))
                    if sibling:
                        self.assertEqual(result["blockers"], {"blue": "active"})
                        self.assertEqual(result["hold"], "feature conflict")
                        self.assertEqual(execute(SPEC, "status", {}), {"select_run": ["amber", "blue"]})
                        status = execute(SPEC, "status", dict(run="amber", candidate=B))
                        self.assertEqual(status["comparison"], "changed")
                        self.assertNotIn("owner", result)
                        self.assertEqual(self.checkpoint(), before)
                        self.assertEqual((HOME / "runs/blue/state.json").read_bytes(), active)
                    else:
                        self.assertEqual(self.checkpoint()["phase"], phase)
                        self.assertEqual(self.checkpoint()["owner"], result["owner"])

    def test_publication_history(self):
        self.publish_to_pr("amber")
        self.send("pause", reason="locally-ready")
        self.assertIn("amber", execute(SPEC, "start", dict(run="blue"))["blockers"])
        self.send("resume", candidate=B)
        self.step("opened", commit=COMMIT, url=PR)
        path = HOME / "runs/amber/state.json"
        original = path.read_bytes()
        for key in ("commit", "audit", "base_tip", "branch_tip", "push", "pr", "url"):
            with self.subTest(missing=key):
                state = json.loads(original)
                del state["receipts"][key]
                path.write_text(json.dumps(state))
                self.assertIn("amber", execute(SPEC, "start", dict(run="blue"))["blockers"])
                self.assertEqual(self.checkpoint(), state)
        path.write_bytes(original)
        self.assertIn("owner", execute(SPEC, "start", dict(run="blue")))
        self.assertEqual(path.read_bytes(), original)

    def test_inconsistent_publication(self):
        for key, value in (("candidate", A), ("target", dict(TARGET, branch="other"))):
            with self.subTest(inconsistent=key), self.isolated_feature():
                self.publish_to_pr("amber")
                self.step("opened", commit=COMMIT, url=PR)
                state = self.checkpoint()
                state[key] = value
                (HOME / "runs/amber/state.json").write_text(json.dumps(state))
                reply = execute(SPEC, "start", dict(run="blue"))
                self.assertIn("amber", reply.get("blockers", {}))
                self.assertEqual(self.checkpoint(), state)
                self.assertFalse((HOME / "runs/blue").exists())

    def test_publication_completion_evidence(self):
        for source, key, value in (("receipts", "base_tip", "b" * 40),
                                   ("receipts", "branch_tip", COMMIT),
                                   ("commit", "candidate", A),
                                   ("audit", "commit", "d" * 40),
                                   ("push", "commit", "d" * 40),
                                   ("pr", "url", PR + "2")):
            with self.subTest(source=source, key=key), self.isolated_feature():
                self.publish_to_pr("amber")
                self.step("opened", commit=COMMIT, url=PR)
                state = self.checkpoint()
                completed = {e["phase"]: e for e in state["events"] if e["event"] == "completed"}
                record = state["receipts"] if source == "receipts" else completed[source]
                record[key] = value
                (HOME / "runs/amber/state.json").write_text(json.dumps(state))
                reply = execute(SPEC, "start", dict(run="blue"))
                self.assertIn("amber", reply.get("blockers", {}))
                self.assertNotIn("owner", reply)
                self.assertNotIn("spawn_agent", reply)
                self.assertFalse((HOME / "runs/blue").exists())
                self.assertEqual(self.checkpoint(), state)

        # Historical unselected PR tasks used the fixed run target.
        self.publish_to_pr("amber")
        self.step("opened", commit=COMMIT, url=PR)
        state = self.checkpoint()
        del state["queue"][0]["target"]
        (HOME / "runs/amber/state.json").write_text(json.dumps(state))
        self.assertIn("owner", execute(SPEC, "start", dict(run="blue")))
        self.assertEqual(self.checkpoint(), state)

    def test_legacy_conflict_preserves_prior_effect_only(self):
        from store import transaction
        # Seed two independently created legacy queues under the same agreement.
        with self.isolated_feature():
            self.start("blue")
            blue = self.checkpoint()
        self.publish_to_pr("amber")
        host = RecordingHost(SOL)
        request = dict(worker="publish", **self.launch(host, "publish"))
        amber = self.checkpoint()
        task = amber["queue"][0]["id"]
        with transaction(HOME, "blue", create=True) as state:
            state.update(blue)
        both = execute(SPEC, "start", dict(run="green"))
        self.assertEqual(both["blockers"], {"amber": "active", "blue": "active"})
        self.assertFalse((HOME / "runs/green").exists())
        claim = execute(SPEC, "claim", dict(run="blue", owner=blue["owner"], task="1"))
        self.assertIn("amber", claim["blockers"])
        self.assertNotIn("spawn_agent", claim)
        effect = dict(outcome="opened", commit=COMMIT, url=PR)
        takeover = dict(run="amber", takeover=amber["owner"], inactive=True)
        proof = dict(candidate=B, resolved={task: effect}, observations={task: request})
        blocked = execute(SPEC, "resume", {**takeover, **proof})
        self.assertEqual(blocked["blockers"], {"blue": "active"})
        self.assertTrue(execute(SPEC, "status", dict(run="amber"))["active"])
        self.assertEqual(self.checkpoint(), amber)
        journal = dict(**takeover, task=task, worker="publish", target=TARGET, **effect)
        with self.assertRaisesRegex(ValueError, "active coordinator"):
            execute(SPEC, "reconcile", dict(journal, inactive=False))
        with self.assertRaisesRegex(ValueError, "target"):
            execute(SPEC, "reconcile", dict(journal, target=dict(TARGET, branch="other")))
        for _ in range(2):
            result = execute(SPEC, "reconcile", journal)
            self.assertNotIn("owner", result)
            self.assertFalse(result["active"])
            self.assertEqual(result["hold"], "blocked")
        self.assertIn("blue", execute(SPEC, "resume", dict(run="amber", **proof))["blockers"])
        after = self.checkpoint()
        self.assertEqual(after["queue"][0]["effect"], effect)
        self.assertEqual(after["queue"][0]["status"], "unknown")
        self.assertEqual(after["receipts"], amber["receipts"])
        self.assertEqual(after["remaining"], amber["remaining"])
        self.assertEqual([e["event"] for e in after["events"][len(amber["events"]):]],
                         ["effect-observed", "stopped"])
        self.assertEqual(self.claims().count("pr"), 1)
        self.assertEqual(host.starts, ["publish"])
        self.assertEqual(json.loads((HOME / "runs/blue/state.json").read_text()), blue)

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
        before = self.checkpoint()
        self.assertIn("first", execute(SPEC, "start", dict(run="blue"))["blockers"])
        self.assertTrue(execute(SPEC, "status", dict(run="first"))["active"])
        self.assertEqual(self.checkpoint(), before)
        receipt = {"outcome": "opened", "commit": COMMIT, "url": PR}
        self.send("resume", takeover=self.state["owner"], inactive=True,
                  candidate=B, resolved={task: receipt})
        self.assertEqual(self.state["receipts"]["url"], PR)
        self.assertEqual(self.state["hold"], "delivered")
        self.assertEqual(self.claims().count("pr"), 1)

    def test_hold_and_reuse_confirmed_pr(self):
        for case in ("missing", "mismatch", "conflict", "finish"):
            with self.subTest(case=case), self.isolated_feature():
                self.publish_to_pr(case)
                task = self.state["queue"][0]["id"]
                host = RecordingHost(SOL)
                writes = []

                def send_pr():
                    request = self.launch(host, "publish")
                    writes.append((self.state["target"], COMMIT))
                    if len(writes) > 1:
                        self.fail("duplicate creation attempt")
                    return request

                observation = dict(worker="publish", **send_pr())
                effect = dict(outcome="opened", commit="d" * 40 if case == "conflict" else COMMIT,
                              url=PR)
                if case == "finish":
                    self.send("finish", task=task, **effect)
                else:
                    data = {}
                    if case == "mismatch":
                        data["observations"] = {task: dict(worker="publish", requested={})}
                    self.send("resume", takeover=self.state["owner"], inactive=True, candidate=B,
                              resolved={task: effect}, **data)
                self.send("resume", candidate=B)
                for label in ("reconciled-safe", "never-dispatched"):
                    with self.assertRaisesRegex(ValueError, "effect"):
                        self.send("resume", candidate=B, resolved={task: label})
                status = execute(SPEC, "status", {"run": case})
                item = status["queue"][0]
                if item["status"] == "queued":
                    send_pr()
                self.assertEqual(status["hold"], "blocked")
                self.assertTrue(status["ready"])
                self.assertNotIn("pr", status["receipts"])
                self.assertEqual(item["effect"], effect)
                history = self.checkpoint()["events"]
                self.assertIn(dict(event="effect-observed", task=task, phase="pr",
                                   worker="publish", target=TARGET, **effect), history)
                recovery = dict(candidate=B, observations={task: observation}, resolved={task: effect})
                if case == "mismatch":
                    with self.assertRaisesRegex(ValueError, "replace"):
                        self.send("resume", **recovery)
                    self.assertTrue(self.checkpoint()["selections"][-1]["mismatch"])
                elif case == "conflict":
                    self.send("resume", **recovery)
                    self.assertEqual(self.state["queue"][0]["reason"], "different-commit")
                    self.assertEqual(self.state["hold"], "blocked")
                    self.assertNotIn("pr", self.state["receipts"])
                else:
                    self.send("resume", **recovery)
                    self.assertEqual(self.state["hold"], "delivered")
                    self.assertEqual(self.state["receipts"]["url"], PR)
                self.assertEqual(self.claims().count("pr"), 1)
                self.assertEqual(host.starts, ["publish"])
                self.assertEqual(writes, [(TARGET, COMMIT)])

    def test_resume_approved_change_before_reverification(self):
        for name, candidate, approved in [("build-only", B, False), ("same", A, True),
                                          ("both", B, True)]:
            with self.subTest(name=name), self.isolated_feature():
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
                with self.subTest(corrective=corrective, changed=changed), self.isolated_feature():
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
            with self.subTest(name=name), self.isolated_feature():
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

    def test_recorded_status(self):
        artifact = Path("app.bin")
        artifact.write_bytes(b"original")
        original = hashlib.sha256(artifact.read_bytes()).hexdigest()
        self.start("amber")
        self.step("clear")
        self.step("built", candidate=original)
        self.step("pass", candidate=original)
        self.step("ready", candidate=original)

        def snapshot():
            return {p: (p.stat().st_ino, p.stat().st_mtime_ns, p.read_bytes() if p.is_file() else None)
                    for p in Path(".").rglob("*")}

        for expected in ("unchecked", "matching", "changed"):
            if expected == "changed":
                artifact.write_bytes(b"edited")
            before = snapshot()
            data = {"run": "amber"}
            if expected != "unchecked":
                data["candidate"] = hashlib.sha256(artifact.read_bytes()).hexdigest()
            with patch("os.open", wraps=os.open) as opened, patch("store._replace") as written:
                status = execute(SPEC, "status", data)
            written.assert_not_called()
            # Only open the exact checkpoint chain. The store checks case at each hop.
            self.assertEqual([call.args[0] for call in opened.call_args_list],
                             [".", "bdd", "features", "preview-seat", "runs", "amber", "state.json"])
            for call in opened.call_args_list:
                self.assertFalse(call.args[1] & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC))
            self.assertEqual(snapshot(), before)
            self.assertEqual(status["comparison"], expected)
            self.assertTrue(status["ready"])
            self.assertEqual(status["candidate"], original)
            self.assertEqual(status["recorded"], {"candidate": original, "ready": True})
            self.assertNotIn("owner", status)
        for bad in (None, 42, "A" * 64, "a" * 63, "z" * 64):
            with self.assertRaisesRegex(ValueError, "invalid candidate"):
                execute(SPEC, "status", dict(run="amber", candidate=bad))
        self.assertEqual(snapshot(), before)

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
        self.claim()
        report = HOME / "verification/checked.md"
        report.parent.mkdir()
        original = b"preview " * 128 + b"pass"
        report.write_bytes(original)
        self.send("finish", task=self.state["queue"][0]["id"], outcome="pass",
                  report=str(report), candidate=A)
        self.send("hold")
        report.with_name("neighbor.md").write_bytes(original)
        report.write_bytes(original[:-1] + b"!")
        status = execute(SPEC, "status", dict(candidate=A))
        self.assertEqual(status["comparison"], "matching")
        last = status["reports"][-1]
        self.assertEqual(last["report"], str(report))
        self.assertEqual(last["digest"], hashlib.sha256(original).hexdigest())
        self.assertNotEqual(last["digest"], hashlib.sha256(report.read_bytes()).hexdigest())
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
            self.assertEqual((folder / name).read_bytes(), (SCRIPTS / name).read_bytes())
        # An installed helper must diagnose before it can read a bad input, even under -O.
        script = """import sys
sys.path.insert(0, sys.argv[1])
import store
try:
    store.read_input(sys.argv[2])
except store.GuardError as exc:
    print(exc.code, exc.guard["role"])
"""
        os.link(SPEC, "alias")
        probe = [sys.executable, "-I", "-B", "-O", "-c", script, folder, SPEC]
        self.assertEqual(subprocess.check_output(probe), b"multiple-links leaf\n")
        Path("alias").unlink()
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

        def lookup(current):
            values = dict(run=state["run"], candidate=current)
            return json.loads(subprocess.check_output(command + ["status", json.dumps(values)]))

        # Legacy source recipe in fixed order. No manifest fields in the run.
        def identity():
            return hashlib.sha256(Path("app").read_bytes() + Path("config").read_bytes()).hexdigest()

        Path("app").write_bytes(b"ab")
        Path("config").write_bytes(b"c")
        original = identity()
        invoke("start")
        self.assertEqual(lookup(original)["reports"], [])
        for phase, outcome in [("review", "clear"), ("implement", "built"),
                               ("verify", "pass"), ("deliver", "ready")]:
            self.assertEqual(state["phase"], phase)
            invoke("claim", authorized=phase)
            report = HOME / REPORT[phase] / "01.md"
            report.parent.mkdir()
            report.write_text(outcome + "\n" + "TRACE-37" * 1024)
            task = state["queue"][0]["id"]
            invoke("finish", outcome=outcome, report=str(report), candidate=original)
            if phase == "review":
                status = lookup(original)
                self.assertEqual(status["comparison"], "unchecked")
                self.assertEqual(status["reports"], [dict(
                    phase=phase, task=task, report=str(report),
                    digest=hashlib.sha256(report.read_bytes()).hexdigest())])

        self.assertEqual(state["hold"], "locally-ready")
        self.assertNotIn("owner", state)
        checkpoint = HOME / "runs" / state["run"]
        for name in ("state.json", "events.jsonl", "queue.json"):
            self.assertNotIn("TRACE-37", (checkpoint / name).read_text())

        saved = checkpoint / "state.json"
        before = saved.read_bytes()
        self.assertEqual(lookup(identity())["comparison"], "matching")
        Path("config").write_bytes(b"d")
        current = identity()
        self.assertEqual(lookup(current)["comparison"], "changed")
        self.assertEqual(saved.read_bytes(), before)
        invoke("resume", candidate=current)
        self.assertEqual(state["phase"], "verify")
        self.assertFalse(state["ready"])
        status = lookup(current)
        self.assertEqual(status["candidate"], current)
        self.assertFalse(status["recorded"]["ready"])
        self.assertEqual(status["reports"][-1], dict(
            phase="deliver", task=task, report=str(report), candidate=original,
            digest=hashlib.sha256(report.read_bytes()).hexdigest()))
        for phase, outcome in [("verify", "pass"), ("deliver", "ready")]:
            self.assertEqual(state["phase"], phase)
            self.assertFalse(state["ready"])
            invoke("claim", authorized=phase)
            report = HOME / REPORT[phase] / "02.md"
            report.write_text(outcome)
            invoke("finish", outcome=outcome, report=str(report), candidate=current)
        self.assertTrue(lookup(current)["ready"])
        events = json.loads(saved.read_bytes())["events"]
        prior = json.loads(before)["events"]
        self.assertEqual(events[:len(prior)], prior)
        self.assertEqual([e["phase"] for e in events[len(prior):] if e["event"] == "claimed"],
                         ["verify", "deliver"])

    def test_cli_start_and_status(self):
        command = [sys.executable, "-B", str(SCRIPTS / "run.py"), SPEC]
        started = json.loads(subprocess.check_output(command + ["start"]))
        status = json.loads(subprocess.check_output(command + ["status"]))
        self.assertEqual(status["run"], started["run"])
        self.assertEqual(status["phase"], "review")
        self.assertNotIn("owner", status)
