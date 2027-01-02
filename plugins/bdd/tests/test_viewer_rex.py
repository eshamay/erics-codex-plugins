"""Observe Rex requests at the process boundary, without touching live panes."""
from contextlib import ExitStack
import io
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/run/scripts"))
import run
import viewer_rex as rex


SPEC = "bdd/features/setup/spec.md"
WORK = rex.Anchor("session", "tab", "work")


class PaneTests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.launch = Path(stack.enter_context(tempfile.TemporaryDirectory())).resolve()
        self.app = self.launch / "my project"
        self.feature = self.app / Path(SPEC).parent
        self.feature.mkdir(parents=True)
        stack.callback(os.chdir, Path.cwd())
        os.chdir(self.app)
        Path(SPEC).write_text("Example")
        # Simulate the separately provisioned viewer beside the installed helper.
        for name in ("bdd-view", "viewer_ui.py"):
            (self.launch / name).touch()
        self.context = dict(vars(WORK), launch=str(self.launch))
        self.effects = []
        self.panes = ["work", "other"]
        stack.enter_context(patch.object(rex, "__file__", str(self.launch / "viewer_rex.py")))
        stack.enter_context(patch.object(rex.shutil, "which", lambda name: "/bin/" + name))
        stack.enter_context(patch.object(rex, "_command", self.command))
        stack.enter_context(patch.object(rex, "_endpoint", lambda block, **kw: self.launch / block))
        stack.enter_context(patch.dict(os.environ, REX_BLOCK="other", BDD_VIEW_PYTHON="/env/python"))

    def command(self, argv, deadline):
        if argv[0] == "/env/python":
            return ""
        args = argv[2:]
        if args[:2] == ["session", "inspect"]:
            return '{"session_id":"session","windows":[{"window_id":"tab"}]}'
        if args[:2] == ["block", "inspect"]:
            return '{"block":{"window_id":"tab"}}'
        if args[:2] == ["block", "ls"]:
            return "\n".join(self.panes)
        self.effects.append(args)
        return '{"block_ids":["new","work"]}'

    def test_committed_launch_only(self):
        def invoke(action, **values):
            return run.execute(SPEC, action, dict(run="amber", viewer=self.context, **values))

        started = invoke("start")
        self.assertEqual(len(self.effects), 1, started.get("viewer_notice"))
        split, = self.effects
        self.assertEqual(split[:split.index("--")], [
            "split", "-s", "session", "-w", "tab", "-b", "work", "--split=right",
            "--ratio", "50", "--focus=true", "--shell=none", "-c", str(self.launch), "--json"])
        self.assertEqual(split[split.index("--")+1:], [
            "/env/python", "-B", str(self.launch / "bdd-view"), "--inside", "tab",
            "--launch", str(self.launch), "--session", "session", "--block", "work",
            "--run", "amber", "--follow", "--", str(self.feature)])
        saved = self.feature / "runs/amber/state.json"
        self.assertNotIn(str(self.launch), saved.read_text())
        self.assertEqual(invoke("start")["hold"], "feature conflict")
        self.assertTrue(invoke("resume")["active"])
        invoke("pause", owner=started["owner"], reason="blocked")
        error = run.GuardError("missing", "leaf", SPEC, SPEC)
        with patch.object(run, "fingerprint", side_effect=error):
            self.assertEqual(invoke("resume")["failed_action"], "resume")
        self.assertEqual(len(self.effects), 1)
        waiting = invoke("resume")
        self.assertFalse(waiting["active"])
        self.assertEqual(self.effects, [split, split])

    def test_unavailable_viewer_does_not_block_work(self):
        for context in (None, self.context):
            with self.subTest(origin=bool(context)):
                if context:
                    self.panes.remove("work")
                run_id = "first" if not context else "second"
                result = run.execute(SPEC, "start", dict(viewer=context, run=run_id))
                self.assertIn("viewer_notice", result)
                claimed = run.execute(SPEC, "claim", dict(owner=result["owner"], run=run_id,
                                                         task="1", authorized="review"))
                self.assertEqual(claimed["queue"][0]["status"], "running")
                self.assertNotIn("viewer_notice", claimed)
                self.assertEqual(self.effects, [])
                if not context:
                    os.chdir(self.launch)
                    Path(SPEC).parent.mkdir(parents=True)
                    Path(SPEC).write_text("Second project")

    def test_lost_split_receipt(self):
        def lost_receipt(argv, deadline):
            response = self.command(argv, deadline)
            return "untrusted reply" if "split" in argv else response

        with patch.object(rex, "_command", lost_receipt):
            started = run.execute(SPEC, "start", dict(viewer=self.context))
            self.assertNotIn("untrusted", started["viewer_notice"])
            claimed = run.execute(SPEC, "claim", dict(run=started["run"], owner=started["owner"],
                                                      task="1", authorized="review"))
            self.assertEqual(claimed["queue"][0]["status"], "running")
            self.assertEqual([a[0] for a in self.effects], ["split"])

    def test_reuse_follows_current_selection(self):
        # Exercise both ends of the request without binding a network listener.
        server, sender, peer = MagicMock(), MagicMock(), MagicMock()
        server.accept.return_value = (peer, None)
        peer.__enter__.return_value = peer
        sender.__enter__.return_value = sender
        peer.sendall.side_effect = lambda reply: setattr(sender.recv, "return_value", reply)
        with patch.object(rex.socket, "socket", side_effect=[server, sender, sender, sender]):
            listener = rex.Listener(WORK)
            for feature, run_id in [(self.feature, "blue"), (self.launch / "other", "amber"),
                                    (self.feature, "amber")]:
                responses = []

                def deliver(request):
                    peer.makefile.return_value = io.BytesIO(request)
                    responses.append(listener.poll(feature, run_id))

                sender.sendall.side_effect = deliver
                rex.automatic(self.context, self.feature, "amber")
                if feature == self.feature and run_id == "amber":
                    self.assertEqual(responses, [(self.launch, WORK)])
                else:
                    self.assertEqual(responses, [None])
            listener.close()
        self.assertEqual([a[0] for a in self.effects], ["split", "split", "focus"])
        self.assertEqual(self.effects[-1], ["focus", "-s", "session", "-w", "tab", "other"])
        self.panes.remove("other")
        rex.automatic(self.context, self.feature, "amber")
        self.assertEqual(self.effects[-1][0], "split")

    def test_manual_and_reader(self):
        self.assertEqual(rex.manual(self.launch, "setup", "blue", "session", "work"), "new")
        split, = self.effects
        self.assertIn("--focus=false", split)
        self.assertIn("--split=right", split)
        self.assertEqual(split[split.index("--ratio")+1], "30")
        self.assertNotIn("--follow", split)
        doc = self.feature / "research/notes $1.md"
        doc.parent.mkdir()
        doc.write_text("Selected feature")
        rex.reader(WORK, self.app, doc)
        self.assertEqual(self.effects[-1], [
            "split", "-s", "session", "-w", "tab", "-b", "work", "--split=below",
            "--ratio", "50", "--focus=true", "--shell=none", "-c", str(self.app),
            "--json", "--", "/bin/rexidian", str(doc)])
        self.panes.remove("work")
        with self.assertRaises(rex.ViewerError):
            rex.reader(WORK, self.app, doc)
        with self.assertRaises(rex.ViewerError):
            rex.manual(self.launch, "setup", "blue", "session", "work")
        with patch.object(rex.shutil, "which", return_value=None):
            with self.assertRaisesRegex(rex.ViewerError, "Rexidian"):
                rex.reader(WORK, self.app, doc)
        self.assertEqual(len(self.effects), 2)
