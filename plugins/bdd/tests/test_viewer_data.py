"""Offline viewer journeys using synthetic state.json records in disposable projects."""
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/run/scripts"))
from viewer_data import Reader, ViewerError, label


HOME = Path("bdd/features/setup")
SPEC = str(HOME / "spec.md")
REPORT = str(HOME / "verification/finding.md")
A = "a" * 64
B = "b" * 64


def flatten(rows):
    for row in rows:
        yield row
        yield from flatten(row.children)


class ViewerDataTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name).resolve()
        self.app = self.root / "workflow"
        self.home = self.app / HOME
        self.home.mkdir(parents=True)
        (self.app / SPEC).write_text("agreement")
        self.reader = Reader()

    def checkpoint(self, name="amber", **data):
        path = self.home / "runs" / name / "state.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        state = dict(spec=SPEC, owner="private-marker", inputs={SPEC: A}, phase="verify",
                     wave=3, queue=[dict(id="3", status="queued")], events=[],
                     pause=None, ready=False, target=None, receipts={})
        path.write_text(json.dumps({**state, **data}))
        return path

    def test_picker_scope_and_plan(self):
        other = self.root / "nested/learning" / HOME
        other.mkdir(parents=True)
        (self.root / "skip").symlink_to(self.app, target_is_directory=True)
        result = self.reader.resolve(self.root, "setup")
        self.assertIsNone(result.feature)
        self.assertEqual(result.features, (other, self.home))
        self.assertEqual(label(result.root, other), "nested/learning / setup")
        self.assertEqual(self.reader.resolve(self.root, "./workflow").features, (self.home,))
        self.assertEqual(self.reader.resolve(self.app / "bdd/features", "setup").feature, self.home)
        self.assertEqual(self.reader.resolve(self.app, str(other)).root, other.parents[2])
        self.assertEqual(self.reader.resolve(self.root, "workflow/" + SPEC).feature, self.home)
        with self.assertRaises(ViewerError):
            self.reader.snapshot(other)
        plan = self.reader.snapshot(self.home)
        self.assertEqual([(r.label, r.state) for r in plan.rows[:-1]],
                         [(p, "expected") for p in ("Review", "Implement", "Verify", "Deliver")])
        self.assertEqual(plan.rows[-1].children[0].label, "spec.md")
        self.assertFalse((self.home / "runs").exists())

    def test_partial_and_denial_survive_navigation(self):
        original = os.lstat
        (self.root / "unreadable-branch").mkdir()
        probes = []

        def denied(name, *args, **kwargs):
            if name == "unreadable-branch":
                probes.append(name)
                raise PermissionError
            return original(name, *args, **kwargs)

        with patch("os.lstat", side_effect=denied):
            for reader in (self.reader, Reader()):
                reader.excluded.update(self.reader.excluded)
                partial = reader.resolve(self.root, "setup")
                self.assertIsNone(partial.feature)
                self.assertEqual(partial.features, (self.home,))
                self.assertIn("Partial", partial.notice)
        self.assertEqual(probes, ["unreadable-branch"])

    def test_authoritative_history_and_exact_document(self):
        path = self.app / REPORT
        path.parent.mkdir()
        path.write_bytes(b"original")
        digest = sha256(b"original").hexdigest()
        failed = dict(outcome="defect", report=REPORT, digest=digest)
        events = [dict(event="scheduled", phase="verify", wave=3, after=2),
                  dict(event="completed", phase="verify", task="3.1", **failed)]
        state = self.checkpoint(events=events, queue=[dict(id="3.1", status="done", **failed),
                                                      dict(id="3.2", status="running")])
        (state.parent / "queue.json").write_text('[{"status":"done","outcome":"pass"}]')
        snapshot = self.reader.snapshot(self.home, "amber")
        self.assertEqual(snapshot.rows[2].state, "1 running 1 issue")
        self.assertNotIn("private-marker", repr(snapshot))
        self.assertEqual([r.document.path for r in flatten(snapshot.rows)
                          if r.document and r.document.recorded], [path])
        document = snapshot.rows[2].children[0].children[0].document
        self.assertEqual(self.reader.check(self.home, "amber", document), (path, ""))
        path.write_bytes(b"current")
        self.assertIn("Changed", self.reader.check(self.home, "amber", document)[1])
        with self.assertRaises(ViewerError):
            self.reader.check(self.home, "blue", document)
        state.write_text("{")
        with self.assertRaises(ViewerError):
            self.reader.snapshot(self.home, "amber")
        events.extend([dict(event="scheduled", phase="implement", wave=4, after=3),
                       dict(event="scheduled", phase="verify", wave=5, after=4)])
        self.checkpoint(events=events, wave=5, queue=[dict(id="5", status="done", outcome="pass")])
        verify = self.reader.snapshot(self.home, "amber").rows[2]
        self.assertEqual(verify.state, "done pass")
        self.assertEqual([row.label for row in verify.children], ["Wave 3 after 2", "Wave 5 after 4"])
        self.assertEqual(verify.children[0].children[0].children[0].document, document)
        path.unlink()
        path.symlink_to(self.app / SPEC)
        with self.assertRaises(ViewerError):
            self.reader.check(self.home, "amber", document)

    def test_interrupted_and_replaced_attempts(self):
        events = [dict(event="scheduled", phase="verify", wave=3),
                  dict(event="completed", phase="verify", task="3.1", outcome="pass"),
                  dict(event="interrupted", task="3.2"),
                  dict(event="superseded", task="3.1", replacement="next"),
                  dict(event="resolved", task="3.2", basis="reconciled-safe")]
        self.checkpoint(events=events, queue=[dict(id="next", status="queued"),
                                             dict(id="3.2", status="running")])
        verify = self.reader.snapshot(self.home, "amber").rows[2]
        self.assertEqual(verify.state, "1 running")
        self.assertEqual([r.state for r in verify.children],
                         ["superseded done pass", "superseded interrupted", "running", "queued"])

    def test_new_run_holds_agreement_before_preview_refresh(self):
        document = self.reader.snapshot(self.home).rows[-1].children[0].document
        self.checkpoint(guards=[dict(scope=SPEC, status="denied")])
        with patch("os.lstat", wraps=os.lstat) as looked:
            self.assertIn("Run available", self.reader.snapshot(self.home).notice)
            with self.assertRaises(ViewerError):
                self.reader.check(self.home, None, document)
            with self.assertRaises(ViewerError):
                Reader().resolve(self.app, SPEC)
            self.assertNotIn("spec.md", [call.args[0] for call in looked.call_args_list])

    def test_held_parent_and_unlocked_access(self):
        path = self.app / REPORT
        path.parent.mkdir()
        path.write_bytes(b"report")
        queue = [dict(id="3", status="done", report=REPORT, outcome="pass")]
        self.checkpoint(queue=queue)
        doc = self.reader.snapshot(self.home, "amber").rows[2].children[0].children[0].document
        self.assertIn("Unverified", self.reader.check(self.home, "amber", doc)[1])
        self.checkpoint(queue=queue, guards=[dict(scope=str(HOME / "verification"), status="denied")])
        with patch("os.open", wraps=os.open) as opened, patch("os.lstat", wraps=os.lstat) as looked, \
                patch("fcntl.flock") as locked, patch("run.execute") as executed:
            self.assertEqual(self.reader.runs(self.home)[0].status, "Restricted")
            self.assertTrue(self.reader.snapshot(self.home, "amber").notice)
            with self.assertRaises(ViewerError):
                self.reader.check(self.home, "amber", doc)
            self.reader.resolve(self.root)
            locked.assert_not_called()
            executed.assert_not_called()
            for call in (*opened.call_args_list, *looked.call_args_list):
                self.assertNotIn(call.args[0], ("verification", "finding.md"))
            for call in opened.call_args_list:
                self.assertFalse(call.args[1] & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC))

    def test_history_respects_other_run_holds_on_entry_refresh_and_open(self):
        report = self.home / "delivery/ready.md"
        report.parent.mkdir()
        report.write_bytes(b"ready")
        path = str(report.relative_to(self.app))
        digest = sha256(b"ready").hexdigest()
        task = dict(id="3", status="done", outcome="ready", candidate=B, report=path, digest=digest)
        self.checkpoint(phase="deliver", ready=True, owner=None, candidate=B,
                        inputs={SPEC: A, path: digest}, queue=[task])
        hold = dict(guards=[dict(task="3", scope=str(HOME / "delivery"), status="denied")],
                    queue=[dict(id="3", status="denied", paths=[path])])
        self.checkpoint("blue", **hold)
        for route in ("direct", "chooser", "refresh", "open"):
            with self.subTest(route=route):
                reader = Reader()
                if route == "chooser":
                    self.assertEqual([r.status for r in reader.runs(self.home)],
                                     ["Locally ready", "Restricted"])
                if route in ("refresh", "open"):
                    self.checkpoint("blue")
                    snapshot = reader.snapshot(self.home, "amber")
                    self.checkpoint("blue", **hold)

                with patch("os.open", wraps=os.open) as opened, patch("os.lstat", wraps=os.lstat) as looked:
                    if route != "open":
                        snapshot = reader.snapshot(self.home, "amber")
                    self.assertEqual(snapshot.status, "Locally ready")
                    documents = {r.document.path: r.document for r in flatten(snapshot.rows) if r.document}
                    self.assertEqual(set(documents), {report, self.app / SPEC})
                    with self.assertRaisesRegex(ViewerError, "Restricted location"):
                        reader.check(self.home, "amber", documents[report])
                    self.assertEqual(reader.check(self.home, "amber", documents[self.app / SPEC]),
                                     (self.app / SPEC, ""))
                    for call in (*opened.call_args_list, *looked.call_args_list):
                        self.assertNotIn(call.args[0], ("delivery", "ready.md"))

    def test_chooser_requires_positive_completion(self):
        self.checkpoint("amber", phase="review", owner=None, pause="locally-ready")
        report = str(HOME / "delivery/ready.md")
        ready = dict(outcome="ready", candidate=B, report=report, digest=A)
        final = dict(ready=True, owner=None, candidate=B, inputs={SPEC: A, report: A})
        self.checkpoint("blue", phase="deliver", queue=[dict(id="3", status="done", **ready)],
                        **final)
        commit = "c" * 40
        audit = dict(base_tip="a" * 40, branch_tip="absent")
        pr = dict(outcome="opened", commit=commit, url="https://example.invalid/sample/pull/1")
        records = [("deliver", ready), ("commit", dict(outcome="committed", candidate=B, commit=commit)),
                   ("audit", dict(outcome="checked", commit=commit, **audit)),
                   ("push", dict(outcome="pushed", commit=commit)), ("pr", pr)]
        events = [dict(event="completed", task=str(i), phase=phase, **details)
                  for i, (phase, details) in enumerate(records, 1)]
        receipts = dict(commit=commit, audit=commit, push=commit, pr=commit, url=pr["url"], **audit)
        published = dict(phase="pr", wave=5, queue=[dict(id="5", status="done", **pr)],
                         target=dict(repo="sample/workshop", base="main", branch="preview"),
                         events=events, receipts=receipts, **final)
        self.checkpoint("copper", **published)
        receipts.pop("pr")
        self.checkpoint("dusk", **published)
        self.assertEqual([(r.id, r.status) for r in self.reader.runs(self.home)],
                         [("amber", "Paused"), ("blue", "Locally ready"),
                          ("copper", "Delivered"), ("dusk", "Unavailable")])
        with self.assertRaises(ViewerError):
            self.reader.snapshot(self.home, "unknown")
