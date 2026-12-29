"""Exercise the shipped checker and references without an upstream installation."""

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1] / "skills" / "ramp-up"
HEADER = """# Reading a counter

**Author:** Codex<br>
**Created:** 2026-12-29<br>
**As of:** 2026-12-29<br>
**Audience:** New operators

"""


class BundleTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.skill = shutil.copytree(SKILL, self.root / "Local skill")
        self.note = self.root / "Learner's Notes" / "Counter - Ramp-Up.md"
        self.note.parent.mkdir()

    def check(self, body, status):
        self.note.write_text(body, encoding="utf-8")
        run = subprocess.run(
            [sys.executable, "-I", str(self.skill / "scripts/check_draft.py"),
             "--voice", "engineering", str(self.note)],
            cwd=self.note.parent, capture_output=True, text=True,
        )
        self.assertEqual(run.returncode, status, run.stdout + run.stderr)
        self.assertEqual(self.note.read_text(encoding="utf-8"), body)
        return run.stdout + run.stderr

    def test_installed_references(self):
        pending = [self.skill / "SKILL.md"]
        seen = set()
        while pending:
            path = pending.pop()
            if path in seen:
                continue
            seen.add(path)
            self.assertTrue(path.is_file(), path)
            self.assertIn(self.skill, path.parents)
            if path.parent.name == "rules" or path.suffix != ".md":
                continue
            for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                pending.append((path.parent / link).resolve())
        for name in ("banned-phrases", "output-core", "engineering-voice"):
            self.assertIn(self.skill / "rules" / (name + ".md"), seen)
        self.assertIn(self.skill / "scripts/check_draft.py", seen)

    def test_example_and_code_are_preserved(self):
        self.check(HEADER + "The green token doubles the count.\n\n"
                   "~~~text\nleverage a robust gate\n~~~\n", 0)

    def test_prose_and_metadata_findings(self):
        findings = self.check("# Counter\n\nLeverage a robust gate.\n", 1)
        for label in ("tier1:", "tier2:", "header:"):
            self.assertIn(label, findings)

    def test_reports_destination_conflict(self):
        findings = self.check(HEADER + "See [[Counter - Knowledge Base]].\n", 1)
        self.assertIn("wikilink:", findings)

    def test_missing_rules_cannot_pass(self):
        rules = self.skill / "rules"
        rules.rename(self.skill / "absent")
        self.check(HEADER + "The blue token adds two.\n", 2)


if __name__ == "__main__":
    unittest.main()
