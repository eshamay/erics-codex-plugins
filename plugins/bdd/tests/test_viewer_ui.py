"""Headless keyboard journeys for the optional phase tree."""

import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/run/scripts"
if importlib.util.find_spec("textual") is None:
    raise unittest.SkipTest("Install requirements-viewer.txt to exercise the Textual viewer")
with patch.object(sys, "path", [str(SCRIPTS), *sys.path]):
    import viewer_ui as ui


def screen(app):
    return "\n".join(strip.text for strip in app.screen._compositor.render_strips())


class ViewerTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.reader = ui.Reader()
        self.features = []
        for plugin in ("learning", "workflow"):
            feature = self.root / plugin / "bdd/features/setup"
            self.features.append(feature)
            (feature / "reviews").mkdir(parents=True)
            (feature / "spec.md").write_text("plan")
            (feature / "reviews/quiz.md").write_text(plugin)

    def checkpoint(self, feature, run="amber", **updates):
        path = feature / "runs" / run / "state.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        document = feature / "reviews/quiz.md"
        events = [
            dict(event="scheduled", phase="review", wave=1),
            dict(event="completed", task="1", outcome="clear",
                 report="bdd/features/setup/reviews/quiz.md",
                 digest=hashlib.sha256(document.read_bytes()).hexdigest()),
            dict(event="scheduled", phase="verify", wave=3),
        ]
        state = dict(spec="bdd/features/setup/spec.md", phase="verify", wave=3,
                     owner="PRIVATE_MARKER", events=events, pause=None, ready=False,
                     queue=[dict(id="3.1", status="done", outcome="defect"),
                            dict(id="3.2", status="running")])
        state.update(updates)
        path.write_text(json.dumps(state))
        return path

    async def settle(self, app, pilot):
        await app.workers.wait_for_complete()
        await pilot.pause()

    async def test_browse_follow_refresh_and_switch(self):
        learning, workflow = self.features
        self.checkpoint(learning)
        state = self.checkpoint(workflow)
        app = ui.Viewer(self.reader, self.reader.resolve(self.root, workflow), "amber", True)
        with patch.object(ui.rex, "reader") as reader:
            async with app.run_test(size=(60, 16)) as pilot:
                await self.settle(app, pilot)
                initial = screen(app)
                self.assertIn("workflow / setup / amber", initial)
                self.assertIn("FOLLOW", initial)
                self.assertIn("3.2", initial)
                await pilot.press("z", "M", "/", *"quiz", "enter")
                await pilot.resize_terminal(40, 16)
                await pilot.pause()
                compact = screen(app)
                self.assertIn("▎", compact)
                self.assertIn("reviews/quiz.md", compact)
                self.assertIn("1 running 1 issue", compact)
                self.assertIn("BROWSE", compact)
                self.assertNotIn("PRIVATE_MARKER", compact)
                state.write_text("{")
                app.refresh_snapshot()
                await self.settle(app, pilot)
                self.assertIn("STALE", screen(app))
                await pilot.press("enter")
                reader.assert_not_called()
                self.checkpoint(workflow, queue=[dict(id="3.2", status="running")],
                                selections=[{"phase": "define"}])
                app.refresh_snapshot()
                await self.settle(app, pilot)
                self.assertNotIn("STALE", screen(app))
                self.assertIn("quiz.md", screen(app))
                (workflow / "reviews/quiz.md").write_text("changed")
                await pilot.press("enter")
                self.assertIn("Changed", screen(app))
                reader.assert_not_called()
                await pilot.press("y")
                reader.assert_called_once_with(None, workflow.parents[2], workflow / "reviews/quiz.md")
                await pilot.press("escape", "f")
                self.assertIn("FOLLOW", screen(app))
                await pilot.press("backspace")
                await self.settle(app, pilot)
                self.assertIn("▎ workflow", screen(app))
                await pilot.press("k", "enter")
                await self.settle(app, pilot)
                self.assertIn("learning / setup / amber", screen(app))
                await pilot.press("/", *"quiz", "enter", "enter")
                reader.assert_called_with(None, learning.parents[2], learning / "reviews/quiz.md")
                await pilot.press("q")

    async def test_compact_history_keeps_owner_and_reveals_full_location(self):
        shared = self.root / "long-shared-prefix" / "projects-in-progress"
        shared.mkdir(parents=True)
        for feature in self.features:
            owner = feature.parents[2].name
            feature.parents[2].rename(shared / owner)
            target = shared / owner / "bdd/features/setup"
            self.checkpoint(target)
            app = ui.Viewer(self.reader, self.reader.resolve(self.root, target), "amber")
            async with app.run_test(size=(40, 16)) as pilot:
                await self.settle(app, pilot)
                header = screen(app).splitlines()
                self.assertIn(owner + " / setup", header[0])
                self.assertIn("amber", " ".join(header[:2]))
                await pilot.press("i")
                details = screen(app)
                self.assertIn(str(target.relative_to(self.root)), "".join(details.split()))
                self.assertIn("Verify", details)
                self.assertNotIn("PRIVATE_MARKER", details)

    async def test_plan_and_explicit_run_selection(self):
        learning, _ = self.features
        app = ui.Viewer(self.reader, self.reader.resolve(self.root, "setup"))
        async with app.run_test(size=(40, 16)) as pilot:
            await pilot.press("enter")
            await self.settle(app, pilot)
            self.assertIn("Expected", screen(app))
            self.assertFalse((learning / "runs").exists())
            self.checkpoint(learning)
            self.checkpoint(learning, "blue", pause="locally-ready", owner=None,
                            queue=[dict(id="3", status="queued")])
            app.refresh_snapshot()
            await self.settle(app, pilot)
            self.assertIn("Run available", screen(app))
            await pilot.press("r")
            await self.settle(app, pilot)
            self.assertIn("Running", screen(app))
            self.assertIn("Paused", screen(app))
            await pilot.press("j", "enter")
            await self.settle(app, pilot)
            self.assertIn("learning / setup / blue", screen(app))
            await pilot.press("r", "backspace")
            await self.settle(app, pilot)
            self.assertIn("workflow / setup", screen(app))

        exact = ui.Viewer(self.reader, self.reader.resolve(self.root, learning), "missing")
        async with exact.run_test(size=(40, 16)) as pilot:
            await self.settle(exact, pilot)
            self.assertIn("missing", screen(exact))
            self.assertIn("Unavailable", screen(exact))
            self.assertNotIn("amber", screen(exact))

    def test_automatic_return_scope_and_manual_target(self):
        learning, workflow = self.features
        root = learning.parents[2]
        with patch.object(ui, "Viewer") as viewer:
            self.assertEqual(ui.main(["--inside", "window", "--launch", str(root), "--session",
                                      "session", "--block", "block", "--follow", "--run", "amber",
                                      "--", str(workflow)]), 0)
            args = viewer.call_args.args
            self.assertEqual((args[1].root, args[1].feature, args[2], args[3]),
                             (root, workflow, "amber", True))
        with patch.object(ui.rex, "manual") as manual, patch.object(Path, "cwd", return_value=self.root):
            self.assertEqual(ui.main(["learning/bdd/features/setup", "--run", "amber"]), 0)
            manual.assert_called_once_with(self.root, str(learning), "amber", None, None, [])
