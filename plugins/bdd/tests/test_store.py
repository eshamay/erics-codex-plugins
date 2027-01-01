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


def pilot_identity(version, paths):
    """Test-only prototype for a fixture with a complete, explicit input list."""
    if version != "source-v1":
        raise ValueError("unknown recipe")
    entries = []
    for path in sorted(paths):
        content = store.read_input(path)
        entries.append([path, len(content), hashlib.sha256(content).hexdigest()])
    encoded = json.dumps([version, entries], ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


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

    def test_parent_and_leaf_replaced_before_open(self):
        for name in ("preview-seat", "spec.md"):
            with self.subTest(component=name):
                entry = FEATURE if name == "preview-seat" else FEATURE / name
                real_open = os.open
                opens = []

                def swap(path, *args, **kwargs):
                    opens.append(path)
                    if path == name:
                        entry.rename(entry.with_suffix(".old"))
                        FEATURE.mkdir(exist_ok=True)
                        (FEATURE / "spec.md").write_bytes(b"Tuesday\n")
                    return real_open(path, *args, **kwargs)

                with patch.object(os, "open", swap), patch.object(os, "fdopen") as stream, \
                        self.assertRaises(store.GuardError) as failure:
                    store.fingerprint(FEATURE / "spec.md")
                stream.assert_not_called()
                self.assertEqual(opens[-1], name)
                self.assertEqual(failure.exception.guard["scope"], str(entry))
                self.assertEqual(failure.exception.code, "changed-identity")

    def test_first_observation(self):
        spec = FEATURE / "spec.md"
        self.assertEqual(store.read_input(spec), b"Tuesday\n")
        os.link(spec, "alias")
        for path, expected in [(FEATURE / "absent", "missing"), (FEATURE, "wrong-type"),
                               (spec, "multiple-links")]:
            with self.subTest(path=path), patch.object(os, "fdopen") as stream, \
                    self.assertRaises(store.GuardError) as failure:
                store.read_input(path)
            stream.assert_not_called()
            self.assertEqual(failure.exception.guard, dict(
                input=str(path), scope=str(path), role="leaf", code=expected))
        Path("alias").unlink()

        real_lstat = os.lstat
        for entry, fault, expected in [
                ("spec.md", PermissionError(), "inaccessible"),
                ("features", PermissionError(), "inaccessible"),
                ("spec.md", RuntimeError("private"), "checker-error"),
                ("spec.md", AssertionError("opaque"), "indeterminate")]:
            seen = []

            def simulate(name, **kwargs):
                seen.append(name)
                if name == entry:
                    raise fault
                return real_lstat(name, **kwargs)

            with self.subTest(entry=entry, expected=expected), patch.object(os, "lstat", simulate), \
                    patch.object(os, "fdopen") as stream, self.assertRaises(store.GuardError) as failure:
                store.read_input(spec)
            stream.assert_not_called()
            self.assertEqual(seen[-1], entry)
            self.assertEqual(str(failure.exception), expected)
            self.assertEqual(failure.exception.guard, dict(
                input=str(spec), scope=str(spec) if entry == "spec.md" else "bdd/features",
                role="leaf" if entry == "spec.md" else "parent", code=expected))

    def test_declared_source_pilot(self):
        # Only these two files define the synthetic build. No discovery.
        recipe = {"version": "source-v1", "paths": ["config", "app"]}
        Path("app").write_bytes(b"ab")
        Path("config").write_bytes(b"c")
        expected = (b'["source-v1",[["app",2,"' + hashlib.sha256(b"ab").hexdigest().encode()
                    + b'"],["config",1,"' + hashlib.sha256(b"c").hexdigest().encode() + b'"]]]')
        original = hashlib.sha256(expected).hexdigest()
        self.assertEqual(pilot_identity(**recipe), original)
        self.assertEqual(pilot_identity("source-v1", ["app", "config"]), original)
        self.create()
        (FEATURE / "delivery").mkdir()
        (FEATURE / "delivery/01.md").write_text("result")
        script = """
import json, sys
sys.path.insert(0, sys.argv[1])
from test_store import pilot_identity
print(pilot_identity(**json.loads(sys.argv[2])))
"""
        fresh = subprocess.check_output([sys.executable, "-I", "-B", "-c", script,
                                         Path(__file__).parent, json.dumps(recipe)], text=True)
        self.assertEqual(fresh.strip(), original)
        Path("app").rename("main")
        self.assertNotEqual(pilot_identity("source-v1", ["main", "config"]), original)
        Path("main").rename("app")
        Path("app").write_bytes(b"a")
        Path("config").write_bytes(b"bc")
        self.assertNotEqual(pilot_identity(**recipe), original)
        Path("app").write_bytes(b"ab")
        Path("config").write_bytes(b"d")
        self.assertNotEqual(pilot_identity(**recipe), original)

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

    def test_incomplete_and_denied_siblings_hold_admission(self):
        from run import execute
        spec = str(FEATURE / "spec.md")
        execute(spec, "start", dict(run="first"))
        (RUN / "queue.json").write_text("[]")
        self.assertEqual(execute(spec, "start", dict(run="new"))["blockers"],
                         {"first": "active"})
        STATE.rename(RUN / "uncommitted")
        self.assertIn("first", execute(spec, "start", dict(run="new"))["blockers"])
        (RUN / "uncommitted").rename(STATE)
        original = STATE.read_bytes()
        (FEATURE / "runs/later").mkdir()
        real_lstat = os.lstat
        calls = []

        def deny(name, **kwargs):
            calls.append(name)
            if name == "state.json":
                raise PermissionError
            return real_lstat(name, **kwargs)

        with patch.object(os, "lstat", deny):
            conflict = execute(spec, "start", dict(run="new"))
        self.assertEqual(conflict["blockers"], {"first": "inaccessible"})
        self.assertEqual(calls[-1], "state.json")
        self.assertEqual(calls.count("state.json"), 1)
        self.assertNotIn("later", calls)
        self.assertEqual(STATE.read_bytes(), original)
        self.assertEqual((RUN / "queue.json").read_text(), "[]")
        self.assertFalse((FEATURE / "runs/new").exists())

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
