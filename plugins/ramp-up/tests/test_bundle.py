"""Exercise the shipped checker and references without an upstream installation."""

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.parse import urlsplit


SKILLS = Path(__file__).resolve().parents[1] / "skills"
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
        self.skills = shutil.copytree(
            SKILLS, self.root / "Reader's plugin" / "skills", symlinks=True
        )
        self.skill = self.skills / "ramp-up"
        self.note = self.root / "Learner's Notes" / "Counter - Ramp-Up.md"
        self.note.parent.mkdir()

    def check(self, body, status, script="check_draft.py"):
        self.note.write_text(body, encoding="utf-8")
        run = subprocess.run(
            [sys.executable, "-I", str(self.skill / "scripts" / script),
             *(["--voice", "engineering"] if script == "check_draft.py" else []),
             str(self.note)],
            cwd=self.note.parent, capture_output=True, text=True,
        )
        self.assertEqual(run.returncode, status, run.stdout + run.stderr)
        self.assertEqual(self.note.read_text(encoding="utf-8"), body)
        return run.stdout + run.stderr

    def local_links(self, path):
        for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            target = urlsplit(link)
            if target.scheme in ("http", "https") or link.startswith("#"):
                continue
            self.assertFalse(target.scheme or target.netloc or Path(target.path).is_absolute(), link)
            yield (path.parent / target.path).resolve()

    def references(self, entry):
        pending = [entry.resolve()]
        seen = set()
        while pending:
            path = pending.pop()
            if path in seen:
                continue
            seen.add(path)
            self.assertIn(self.skills, path.parents, path)
            self.assertTrue(path.is_file(), path)
            if path.parent.name == "rules" or path.suffix != ".md":
                continue
            pending.extend(self.local_links(path))
        return seen

    def test_installed_references(self):
        guide = self.skill / "references/prose.md"
        for name in ("ramp-up", "challenge"):
            with self.subTest(skill=name):
                entry = self.skills / name / "SKILL.md"
                self.references(entry)
                self.assertIn(guide, set(self.local_links(entry)))

    def test_single_shared_bundle(self):
        references = self.references(self.skill / "references/prose.md")
        for resource in ("rules/banned-phrases.md", "rules/output-core.md",
                         "rules/engineering-voice.md", "scripts/check_draft.py",
                         "scripts/check_introduction.py"):
            with self.subTest(resource=resource):
                expected = self.skill / resource
                self.assertIn(expected, references)
                self.assertEqual(list(self.skills.rglob(expected.name)), [expected])

    def test_tutorial_opening(self):
        intro = "## Introduction\n\n"
        body = "A counter records how often an event occurs.\n"
        example = "## A missed event\n\nThe counter stayed at zero.\n"
        self.check(HEADER + intro + body + example, 0, "check_introduction.py")
        for opening in ("", example, example + intro + body, body + intro + body,
                        intro, intro + example, intro + "```python\nx = 0\n```",
                        intro + "- First topic", "### Introduction\n" + body):
            with self.subTest(opening=opening):
                findings = self.check(HEADER + opening, 1, "check_introduction.py")
                self.assertIn("introduction:", findings)

    def test_illustrative_code_is_preserved(self):
        for kind in ("Ramp-Up", "Challenge"):
            with self.subTest(document=kind):
                self.note = self.note.with_name(f"Counter - {kind}.md")
                self.check(HEADER + "The counter starts at two and doubles to four.\n\n"
                           "```python\ncount = 2\ncount *= 2\n```\n\n"
                           "The display reads `4`.\n", 0)

    def test_only_code_is_exempt_from_phrase_checks(self):
        example = HEADER + "~~~text\nleverage a robust gate\n~~~\n"
        self.check(example, 0)
        findings = self.check(example + "Leverage a robust gate.\n", 1)
        self.assertIn("tier1:", findings)
        self.assertIn("tier2:", findings)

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
