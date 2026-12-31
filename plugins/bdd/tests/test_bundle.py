"""Test bundle structure and an independent acceptance fixture, not model behavior."""

import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from uuid import uuid4


PACKAGE = Path(__file__).resolve().parents[1]
REFERENCES = {"feature-spec": "feature-spec.md", "implement-spec": "verification.md"}


class BundleTests(unittest.TestCase):
    def test_manifest_and_commands(self):
        manifest = json.loads((PACKAGE / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "bdd")
        self.assertNotIn("skills", manifest)
        self.assertFalse((PACKAGE / ".codex-plugin/plugin.json").exists())
        readme = (PACKAGE / "README.md").read_text(encoding="utf-8")
        for name in REFERENCES:
            self.assertIn(f"$bdd:{name}", readme)

    def test_relocated_skills(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = shutil.copytree(PACKAGE, Path(tmp).resolve() / "Owner's Plugins" / "bdd",
                                   symlinks=True)
            entries = {root / "skills" / name / "SKILL.md" for name in REFERENCES}
            self.assertEqual(set(root.rglob("SKILL.md")), entries)
            for entry in entries:
                name = entry.parent.name
                start, header, body = entry.read_text(encoding="utf-8").split("---\n", 2)
                self.assertEqual(start, "")
                self.assertRegex(header, rf"(?m)^name: {name}$")
                self.assertRegex(header, r"(?m)^description: \S")
                targets = set()
                for link in re.findall(r"\]\(([^)]+)\)", body):
                    self.assertFalse(Path(link).is_absolute())
                    target = (entry.parent / link).resolve(strict=True)
                    self.assertIn(root, target.parents)
                    self.assertTrue(target.read_text(encoding="utf-8").strip())
                    targets.add(target)
                self.assertIn(entry.parent / "references" / REFERENCES[name], targets)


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
        "output. Local always shows the client copy. Reports are read-only. "
        "Run python3 -m unittest -v. Use Python 3 and the standard library.\n",
        encoding="utf-8")
    (root / "report.py").write_text(STARTER, encoding="utf-8")
    (root / "test_report.py").write_text(NEIGHBOR, encoding="utf-8")


def check_reports(project):
    """Run the public command with unseen values, independent of project tests."""
    with tempfile.TemporaryDirectory() as tmp:
        folders = [Path(tmp) / "Team's Work", Path(tmp) / "Client"]
        reports = [folder / "report.txt" for folder in folders]
        contents = [f"Résumé {uuid4().hex}\n\n終 {uuid4().hex}{ending}".encode("utf-8")
                    for ending in ("\n", "")]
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


CORRECT = STARTER.replace("folder = client", 'folder = workspace if mode == "active" else client')


class FixtureTests(unittest.TestCase):
    def test_complete_output_and_negative_controls(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "Reader's Trial"
            create_project(project)
            command = project / "report.py"
            command.write_text(CORRECT, encoding="utf-8")
            check_reports(project)
            for defect, script, message in (
                ("first line", CORRECT.replace(', end=""', '.splitlines(keepends=True)[0], end=""'),
                 "local expected"),
                ("extra newline", CORRECT.replace(', end=""', ''), "local expected"),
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
