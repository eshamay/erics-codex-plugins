"""Exercise the checkpoint store in disposable application roots."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/run/scripts"
sys.path.insert(0, str(SCRIPTS))
import store

FEATURE = Path("bdd/features/preview-seat")
RUN = FEATURE / "runs/first"
STATE = RUN / "state.json"


class StoreTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(temp.name)
        FEATURE.mkdir(parents=True)
        (FEATURE / "spec.md").write_bytes(b"Tuesday\n")

    def create(self):
        with store.transaction(FEATURE, "first", create=True) as state:
            state.update(queue=[{"id": 1}], events=[{"sent": 1}], count=0)

    def test_read_only_and_rollback(self):
        self.assertEqual(store.runs(FEATURE), [])
        self.assertFalse((FEATURE / "runs").exists())
        self.create()
        self.assertEqual(store.runs(FEATURE), ["first"])
        before = {p: p.stat().st_ino for p in RUN.iterdir()}
        with store.transaction(FEATURE, "first") as state:
            self.assertEqual(json.loads((RUN / "queue.json").read_text()), state["queue"])
            lines = (RUN / "events.jsonl").read_text().splitlines()
            self.assertEqual([json.loads(line) for line in lines], state["events"])
        with self.assertRaises(RuntimeError), store.transaction(FEATURE, "first") as state:
            state["count"] += 1
            raise RuntimeError
        with self.assertRaises(FileExistsError), store.transaction(FEATURE, "first", create=True):
            self.fail()
        self.assertEqual(before, {p: p.stat().st_ino for p in RUN.iterdir()})
        self.assertEqual(json.loads(STATE.read_text())["count"], 0)

    def test_late_collision_preserves_external_state(self):
        with self.assertRaises(FileExistsError):
            with store.transaction(FEATURE, "first", create=True) as state:
                state["count"] = 1
                RUN.mkdir(parents=True)
                STATE.write_text('{"count": 9}')
        self.assertEqual(json.loads(STATE.read_text()), {"count": 9})
        self.assertEqual(list(RUN.iterdir()), [STATE])

    def test_interrupted_replace(self):
        self.create()
        replace = os.replace

        def interrupt(src, dst, **kwargs):
            if dst == "state.json":
                raise OSError("interrupted commit")
            return replace(src, dst, **kwargs)

        with patch.object(store.os, "replace", interrupt), self.assertRaises(OSError):
            with store.transaction(FEATURE, "first") as state:
                state["queue"].clear()
        with store.transaction(FEATURE, "first") as state:
            self.assertEqual(state["queue"], [{"id": 1}])
            state["count"] += 1
        self.assertEqual(json.loads((RUN / "queue.json").read_text()), [{"id": 1}])

    def test_literal_paths_and_collisions(self):
        spec = FEATURE / "spec.md"
        self.assertEqual(store.fingerprint(spec), hashlib.sha256(b"Tuesday\n").hexdigest())
        for invalid in (str(spec.absolute()), "./" + str(spec), "bdd/../" + str(spec),
                        "bdd//features/preview-seat/spec.md"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                store.fingerprint(invalid)
        for invalid in ("../first", "First", "first/second", "-first"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                with store.transaction(FEATURE, invalid, create=True):
                    self.fail()
        (FEATURE / "Runs").mkdir()
        with self.assertRaises((ValueError, OSError)):
            self.create()
        self.assertFalse(any((FEATURE / "Runs").iterdir()))

    def test_reject_links_before_writes(self):
        self.create()
        original = STATE.read_bytes()
        alias = RUN / "events.jsonl"
        alias.unlink()
        alias.symlink_to("missing")
        with self.assertRaises((ValueError, OSError)), store.transaction(FEATURE, "first") as state:
            state.clear()
        self.assertEqual(STATE.read_bytes(), original)
        alias.unlink()
        os.link(STATE, alias)
        with self.assertRaises((ValueError, OSError)):
            store.fingerprint(STATE)
        (FEATURE / "runs/other").symlink_to("first", target_is_directory=True)
        with self.assertRaises((ValueError, OSError)), store.transaction(FEATURE, "other"):
            self.fail()

    def test_concurrent_processes_preserve_all_updates(self):
        self.create()
        script = """
import sys, time
sys.path.insert(0, sys.argv[1])
from store import transaction
for _ in range(3):
    with transaction(sys.argv[2], 'first') as state:
        time.sleep(0.01)
        state['count'] += 1
"""
        children = [subprocess.Popen([sys.executable, "-B", "-c", script, SCRIPTS, FEATURE])
                    for _ in range(3)]
        self.assertEqual([p.wait(timeout=15) for p in children], [0, 0, 0])
        self.assertEqual(json.loads(STATE.read_text())["count"], 9)


if __name__ == "__main__":
    unittest.main()
