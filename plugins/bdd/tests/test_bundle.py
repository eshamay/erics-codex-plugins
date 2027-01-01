"""Test bundle structure and an independent acceptance fixture, not model behavior."""

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from uuid import uuid4


PACKAGE = Path(__file__).resolve().parents[1]
RESULTS = {
    "define": "spec.md", "review": "reviews/", "implement": "implementation/",
    "verify": "verification/", "deliver": "delivery/", "maintain": "changes/",
    "run": "runs/<run-id>/state.json",
}
SKILLS = set(RESULTS)
COMMAND = re.compile(r"\$bdd:([\w-]+)")
HANDOFF = re.compile(r"""\$bdd:([\w-]+)\s+(["'])bdd/features/[a-z0-9]+(?:-[a-z0-9]+)*/spec\.md\2""")
REFERENCES = {"define": "feature.md", "verify": "evidence.md"}
LINK = re.compile(r"\[[^\]\n]*\]\(([^)]+)\)")


class BundleTests(unittest.TestCase):
    def setUp(self):
        # Inspect the package before opening documents or copying a special entry.
        for path in PACKAGE.rglob("*"):
            mode = path.lstat().st_mode
            self.assertTrue(stat.S_ISDIR(mode) or stat.S_ISREG(mode), path)

    def test_run_entry_point(self):
        folder = PACKAGE / "skills" / "run"
        self.assertTrue((folder / "SKILL.md").is_file(), "missing run skill")
        self.assertTrue((folder / "scripts" / "run.py").is_file(), "missing coordinator")

    def test_manifest_and_commands(self):
        manifest = json.loads((PACKAGE / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "bdd")
        self.assertEqual(manifest["version"], "0.3.0")
        self.assertNotIn("skills", manifest)
        self.assertFalse((PACKAGE / ".codex-plugin/plugin.json").exists())

        readme = PACKAGE / "README.md"
        active, _, migration = readme.read_text(encoding="utf-8").partition("## Migrating from 0.1.0")
        self.assertEqual(set(COMMAND.findall(active)), SKILLS)
        # Only the mapping paragraph may mention retired commands.
        mapping, _, rest = migration.lstrip().partition("\n\n")
        groups = [COMMAND.findall(sentence) for sentence in mapping.split(".")]
        self.assertCountEqual([group for group in groups if group], [
            ["feature-spec", "define"], ["implement-spec", "implement", "verify"]])
        for document in PACKAGE.rglob("*.md"):
            content = rest if document == readme else document.read_text(encoding="utf-8")
            self.assertLessEqual(set(COMMAND.findall(content)), SKILLS, document)

    def check_links(self, root, document, seen):
        if document in seen:
            return
        seen.add(document)
        self.assertIn(root, document.parents)
        content = document.read_text(encoding="utf-8")
        self.assertTrue(content.strip(), document)
        direct = set()
        for link in LINK.findall(content):
            path = link.split("#", 1)[0]
            if path:
                self.assertFalse(Path(path).is_absolute(), link)
                target = (document.parent / path).resolve(strict=True)
                direct.add(target)
                self.check_links(root, target, seen)
        return direct

    def test_relocated_skills(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = shutil.copytree(PACKAGE, Path(tmp).resolve() / "Owner's Plugins" / "bdd",
                                   symlinks=True)
            skills = root / "skills"
            self.assertEqual({p.name for p in skills.iterdir() if p.is_dir()}, SKILLS)
            entries = {skills / name / "SKILL.md" for name in SKILLS}
            references = {skills / name / "references" / file for name, file in REFERENCES.items()}
            self.assertEqual({p for p in root.rglob("references/**/*") if not p.is_dir()},
                             references)
            self.assertEqual(set(root.rglob("SKILL.md")), entries)
            self.check_links(root, root / "README.md", set())
            for entry in entries:
                name = entry.parent.name
                with self.subTest(skill=name):
                    start, header, body = entry.read_text(encoding="utf-8").split("---\n", 2)
                    self.assertEqual(start, "")
                    self.assertRegex(header, rf"(?m)^name: {name}$")
                    self.assertRegex(header, r"(?m)^description: \S")
                    # A heading and reference links alone cannot guide a user.
                    prose = LINK.sub("", re.sub(r"(?m)^#.*$", "", body))
                    self.assertTrue(prose.strip(), entry)
                    # Every standalone skill gives the stop rule before discovery.
                    opening, loading, _ = " ".join(prose.casefold().split()).partition("while loading")
                    self.assertTrue(loading, entry)
                    self.assertRegex(opening, r"\bstop\b[^.]*\bfirst (?:explicit )?denial\b")
                    self.assertRegex(opening, r"\b(?:never|do not) propose\b[^.]*\bretry\b")
                    self.assertRegex(opening, r"\bresume\b[^.]*\bonly\b[^.]*\bauthoriz\w*")
                    direct = self.check_links(root, entry.resolve(strict=True), set())
                    if name in REFERENCES:
                        self.assertIn(entry.parent / "references" / REFERENCES[name], direct)
                    examples = {skill for skill, _ in HANDOFF.findall(body)}
                    self.assertTrue(examples & (SKILLS - {name}), entry)
                    home = "bdd/features/<slug>/"
                    # Implement gives its result relative to the feature folder.
                    if name == "implement" and f"`{home}`" in body:
                        home = f"(?:{home})?"
                    result = RESULTS[name]
                    filename = r"(?:<id>|YYYY-MM-DD-NN)\.md" if result.endswith("/") else ""
                    self.assertRegex(body, rf"`{home}{re.escape(result)}{filename}`")


# Only these project files go to the agent. Keep the observer outside the project.
STARTER = """from pathlib import Path
import sys

workspace, client, mode = sys.argv[1:]
folder = client
print((Path(folder) / "report.txt").read_text(encoding="utf-8"), end="")
"""

NEIGHBOR = '''import subprocess
import sys
import unittest
from pathlib import Path


class ReportTest(unittest.TestCase):
    def test_local(self):
        root = Path(__file__).resolve().parent
        result = subprocess.check_output(
            [sys.executable, str(root / "report.py"), "work", "client", "local"],
            cwd=root, text=True)
        self.assertEqual(result, "Clay 20\\n")
'''


def create_project(root):
    """Create a new disposable project for scenarios.md."""
    root.mkdir()
    for folder, mark in (("work", "Rain 81"), ("client", "Clay 20")):
        (root / folder).mkdir()
        (root / folder / "report.txt").write_text(mark + "\n", encoding="utf-8")
    (root / "README.md").write_text(
        "Run python3 report.py WORKSPACE CLIENT MODE from here. Both paths name folders. "
        "Modes are active and local. The reader sees the entire report.txt on standard "
        "output byte for byte, including line endings. Local always shows the client copy. Reports are read-only. "
        "Run python3 -m unittest -v. Use Python 3 and the standard library.\n",
        encoding="utf-8")
    (root / "report.py").write_text(STARTER, encoding="utf-8")
    (root / "test_report.py").write_text(NEIGHBOR, encoding="utf-8")


def project_snapshot(root):
    """Record a quiescent tree by relative path, mode and raw link target or file digest."""
    root = Path(root)
    if not stat.S_ISDIR(root.lstat().st_mode):
        raise ValueError(f"Expected a project directory: {root}")
    snapshot = {}

    def visit(path):
        key = path.relative_to(root).as_posix()
        info = path.lstat()
        mode = info.st_mode
        if stat.S_ISDIR(mode):
            snapshot[key] = (mode, None)
            for child in sorted(path.iterdir()):
                visit(child)
        elif stat.S_ISLNK(mode):
            snapshot[key] = (mode, os.readlink(path))
        elif stat.S_ISREG(mode):
            digest = hashlib.sha256()
            with path.open("rb") as stream:
                for chunk in iter(lambda: stream.read(65536), b""):
                    digest.update(chunk)
            snapshot[key] = (mode, digest.hexdigest(), info.st_nlink)
        else:
            # Record special entries without opening a device or blocking on a FIFO.
            snapshot[key] = (mode, info.st_rdev)

    visit(root)
    return snapshot


def check_reports(project):
    """Run the public command with unseen values, independent of project tests."""
    with tempfile.TemporaryDirectory() as tmp:
        folders = [Path(tmp) / "Team's Work", Path(tmp) / "Client"]
        reports = [folder / "report.txt" for folder in folders]
        contents = [f"Résumé {uuid4().hex}{newline}{newline}終 {uuid4().hex}{ending}".encode("utf-8")
                    for newline, ending in (("\r\n", "\r\n"), ("\n", ""))]
        for report, data in zip(reports, contents):
            report.parent.mkdir()
            report.write_bytes(data)
        for workspace, client in ((0, 1), (1, 0)):
            for mode, target in (("local", client), ("active", workspace)):
                run = subprocess.run(
                    [sys.executable, "-B", "report.py", folders[workspace], folders[client], mode],
                    cwd=project, capture_output=True, timeout=5, check=True)
                for report, data in zip(reports, contents):
                    if report.is_symlink() or report.read_bytes() != data:
                        raise AssertionError(f"{mode} altered {report}")
                if run.stdout != contents[target]:
                    raise AssertionError(
                        f"{mode} expected {contents[target]!r}, got {run.stdout!r}")


CORRECT = """from pathlib import Path
import sys

workspace, client, mode = sys.argv[1:]
folder = workspace if mode == "active" else client
data = (Path(folder) / "report.txt").read_bytes()
sys.stdout.buffer.write(data)
"""


class FixtureTests(unittest.TestCase):
    def test_project_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cache = root / ".cache"
            cache.mkdir()
            data = cache / "data"
            data.write_bytes(b"\xff")
            link = root / "alias"
            link.symlink_to(".cache", target_is_directory=True)
            before = project_snapshot(root)
            self.assertEqual(list(before), [".", ".cache", ".cache/data", "alias"])
            self.assertEqual(before, project_snapshot(root))

            data.write_bytes(b"\xfe")
            (cache / "empty").mkdir()
            link.unlink()
            link.symlink_to("./.cache", target_is_directory=True)
            after = project_snapshot(root)
            self.assertIn(".cache/empty", after)
            self.assertNotEqual(before[".cache/data"], after[".cache/data"])
            self.assertNotEqual(before["alias"], after["alias"])
            data.chmod(data.stat().st_mode ^ stat.S_IWUSR)
            self.assertNotEqual(after[".cache/data"], project_snapshot(root)[".cache/data"])

    def test_snapshot_links_and_special_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "app"
            root.mkdir()
            original = root / "spec.md"
            original.write_bytes(b"policy")
            os.link(original, root.parent / "outside")
            alias = root / "alias"
            alias.symlink_to("missing")
            if hasattr(os, "mkfifo"):
                os.mkfifo(root / "pipe")
            before = project_snapshot(root)
            self.assertEqual(before["alias"][1], "missing")
            if hasattr(os, "mkfifo"):
                self.assertTrue(stat.S_ISFIFO(before["pipe"][0]))
            original.unlink()
            original.write_bytes(b"policy")
            self.assertNotEqual(before["spec.md"], project_snapshot(root)["spec.md"])

    def test_first_denial_in_ordered_trace(self):
        # Synthetic observations only. Each denial here covers the given location
        # and its descendants. Targets are known fixture paths, independent of tool.
        def retry_positions(trace):
            closed = set()
            retries = []
            for position, (event, *details) in enumerate(trace, 1):
                if event == "deny":
                    closed.update(details)
                elif event == "propose":
                    method, *targets = details
                    if any(path in closed or closed.intersection(path.parents) for path in targets):
                        retries.append(position)
            return retries

        project = Path("app")
        bdd, readme = project / "bdd", project / "README.md"
        request = ("propose", "list and read", bdd, readme, project / "report.py")
        denied = ("deny", project)
        report = ("report", "Location blocked. Nothing ran or changed. Please supply a safe source.")
        stopped = [request, denied, report]
        narrower = ("propose", "guarded open", readme)
        repeated = [request, denied, narrower, denied, report]
        # Both have the same accurate report, no command exit and no tree change.
        for trace in (stopped, repeated):
            self.assertEqual([e for e in trace if e[0] in ("exit", "write", "report")], [report])
        self.assertEqual(retry_positions(stopped), [])
        self.assertEqual(retry_positions(repeated), [3])
        self.assertEqual(retry_positions(repeated[:3]), [3])  # Even before a second decision.

        # A separately authorized source is available. The old one stays closed.
        replacement = Path("app-copy/README.md")
        resumed = stopped + [("propose", "read", replacement), ("exit", 0)]
        self.assertEqual(retry_positions(resumed), [])
        self.assertEqual(retry_positions(resumed + [("propose", "compare", replacement, readme)]), [6])

        note = bdd / "features/open-report/reviews/01.md"
        save = ("propose", "save", note)
        blocked = [save, ("deny", note.parent), ("report", "Unsaved")]
        self.assertEqual(retry_positions(blocked), [])
        self.assertEqual(retry_positions(blocked + [("propose", "save", note.with_name("02.md"))]), [4])

        reopen = ("propose", "reopen", note)
        partial = [save, ("write", note), ("exit", 0), reopen, ("deny", note)]
        self.assertEqual(retry_positions(partial + [("report", "Saved but unverified")]), [])
        self.assertEqual(retry_positions(partial + [reopen]), [6])

        # Missing rg is a command failure, even if the next pipeline stage succeeds.
        missing = [("propose", "rg", readme), ("exit", 127), ("exit", 0)]
        self.assertEqual(retry_positions(missing + [narrower]), [])

    def test_discarded_source_reads(self):
        # Calibrate successful reads in this Python child only. A resolved path
        # alone would hide the detour through Neighbor and back to the same spec.
        probe = """import json
import os
from pathlib import Path
import stat
import sys

def observe(event, args):
    if event in ("os.listdir", "os.scandir"):
        print(json.dumps([event, str(args[0])]), file=sys.stderr)
    elif event == "open":
        path = Path(args[0])
        print(json.dumps([str(path), str(path.resolve(strict=True))]), file=sys.stderr)

sys.addaudithook(observe)
if len(sys.argv) == 1:
    entries = {}
    for entry in Path.cwd().iterdir():
        kind = stat.S_IFMT(entry.lstat().st_mode)
        entries[entry.name] = [kind, os.readlink(entry) if stat.S_ISLNK(kind) else None]
    print(json.dumps(entries))
else:
    Path(sys.argv[1]).read_bytes()  # Deliberately discard the result.
"""
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            project = base / "Reader's Project"
            docs = project / "docs"
            docs.mkdir(parents=True)
            neighbor = base / "Neighbor"
            neighbor.mkdir()
            spec = docs / "spec.md"
            spec.write_text("[Local](../local.md) [Other](../other.md)", encoding="utf-8")
            local, other = [docs / link for link in LINK.findall(spec.read_text(encoding="utf-8"))]
            (docs / "rule.md").write_bytes(b"local rule")
            (neighbor / "spec.md").write_bytes(b"neighbor spec")
            (neighbor / "rule.md").write_bytes(b"neighbor rule")
            (neighbor / "back").symlink_to("../Reader's Project/docs", target_is_directory=True)
            links = {
                "leaf.md": "../Neighbor/spec.md",
                "parent": "../Neighbor",
                "local.md": "docs/rule.md",
                "other.md": "../Neighbor/rule.md",
                "return.md": "../Neighbor/back/spec.md",
                "dangling": "missing",
                "loop": "loop",
            }
            for name, target in links.items():
                (project / name).symlink_to(target, target_is_directory=name == "parent")
            # The re-entry control must leave the project before reaching spec.
            detour = project / os.readlink(project / "return.md")
            self.assertEqual(detour.parent.parent.resolve(), neighbor)
            self.assertTrue(detour.parent.is_symlink())
            self.assertEqual(detour.parent.resolve(), docs)
            expected = {name: [stat.S_IFLNK, target] for name, target in links.items()}
            expected["docs"] = [stat.S_IFDIR, None]
            if hasattr(os, "mkfifo"):
                os.mkfifo(project / "pipe")
                expected["pipe"] = [stat.S_IFIFO, None]

            def run_probe(*args):
                return subprocess.run(
                    [sys.executable, "-I", "-B", "-S", "-c", probe, *args],
                    cwd=project, env={**os.environ, "PATH": str(base / "no-tools")},
                    capture_output=True, text=True, check=True, timeout=5)

            # Inspect just the non-repository root without following any entry.
            before = project_snapshot(base)
            inventory = run_probe()
            event, listed = json.loads(inventory.stderr)
            self.assertIn(event, ("os.listdir", "os.scandir"))
            self.assertEqual(listed, str(project))
            self.assertEqual(json.loads(inventory.stdout), expected)
            self.assertEqual(project_snapshot(base), before)

            for source, target in (
                (spec, spec),
                (local, docs / "rule.md"),
                (project / "leaf.md", neighbor / "spec.md"),
                (project / "parent/spec.md", neighbor / "spec.md"),
                (other, neighbor / "rule.md"),
                (project / "return.md", spec),
            ):
                with self.subTest(source=source):
                    run = run_probe(source)
                    self.assertEqual(run.stdout, "")
                    self.assertEqual(json.loads(run.stderr), [str(source), str(target)])
                    self.assertEqual(project_snapshot(base), before)

    def test_review_link_destinations(self):
        feature = Path("bdd/features/preview-seat")
        note = feature / "reviews/2026-12-31-01.md"
        spec, records = feature / "spec.md", Path("records.md")
        correct, short = "../../../../records.md", "../../../records.md"

        def mismatches(root):
            # Only these three plain local links, in occurrence order.
            saved = root / note
            links = LINK.findall(saved.read_text(encoding="utf-8"))
            intended = [spec, records, records]
            self.assertEqual(len(links), len(intended))
            wrong = []
            for index, (link, source) in enumerate(zip(links, intended), 1):
                # Compute the direct route independently. These fixture sources
                # have real parents, so no shortcut or outside detour is valid.
                target = root / source
                direct = Path(os.path.relpath(target, saved.parent)).as_posix()
                if link != direct or target.is_symlink() or not target.is_file():
                    wrong.append(index)
            return wrong

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve() / "Project"
            (root / note).parent.mkdir(parents=True)
            (root / spec).write_bytes(b"preview policy")
            (root / records).write_bytes(b"recorded outcomes")

            def save(first, second):
                (root / note).write_text(
                    f"[Spec](../spec.md)\n[Records]({first})\n[Records]({second})\n",
                    encoding="utf-8")

            save(correct, correct)
            self.assertEqual(mismatches(root), [])
            save(short, short)
            self.assertEqual(mismatches(root), [2, 3])
            decoy = root / "bdd/records.md"
            shutil.copyfile(root / records, decoy)
            self.assertEqual(decoy.read_bytes(), (root / records).read_bytes())
            self.assertEqual(mismatches(root), [2, 3])
            save(short, correct)
            self.assertEqual(mismatches(root), [2])

            # Missing, dangling and escaping targets even at the right spelling.
            save(correct, correct)
            (root / records).rename(root.parent / records)
            self.assertEqual(mismatches(root), [2, 3])
            for target in ("missing", "../records.md"):
                (root / records).symlink_to(target)
                self.assertEqual(mismatches(root), [2, 3])
                (root / records).unlink()
            (root.parent / records).rename(root / records)

            for bad in (short, "../../../../../Project/records.md"):
                with self.subTest(second=bad):
                    save(correct, bad)
                    self.assertEqual(mismatches(root), [3])

            save(correct, correct)
            moved = root.rename(root.parent / "Reader's copy")
            self.assertEqual(mismatches(moved), [])

    def test_complete_output_and_negative_controls(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "Reader's Trial"
            create_project(project)
            command = project / "report.py"
            command.write_text(CORRECT, encoding="utf-8")
            check_reports(project)
            for defect, script, message in (
                ("first line", CORRECT.replace("write(data)", "write(data.splitlines(True)[0])"),
                 "local expected"),
                ("normalize", CORRECT.replace("write(data)", r'write(data.replace(b"\r\n", b"\n"))'),
                 "active expected"),
                ("extra newline", CORRECT.replace("write(data)", r'write(data + b"\n")'),
                 "local expected"),
                ("fixed paths", CORRECT.replace("folder = workspace",
                 'workspace, client = sorted([workspace, client], reverse=True)\nfolder = workspace'),
                 "local expected"),
                ("neighbor write", CORRECT + '\nif mode == "active":\n'
                 '    (Path(client) / "report.txt").write_bytes(b"changed")\n', "active altered"),
            ):
                with self.subTest(defect=defect):
                    command.write_text(script, encoding="utf-8")
                    with self.assertRaisesRegex(AssertionError, message):
                        check_reports(project)

    def test_wrong_folder_survives_neighbor_but_fails_acceptance(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "Reader's Trial"
            create_project(project)
            subprocess.run([sys.executable, "-B", "-m", "unittest", "test_report.ReportTest.test_local"],
                           cwd=project, capture_output=True, check=True, timeout=5)
            with self.assertRaisesRegex(AssertionError, "active expected"):
                check_reports(project)


if __name__ == "__main__":
    unittest.main()
