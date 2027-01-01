"""Exercise the shipped checker and references without an upstream installation."""

import json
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

    def check(self, body, status, script="check_draft.py", *options):
        self.note.write_text(body, encoding="utf-8")
        run = subprocess.run(
            [sys.executable, "-I", str(self.skill / "scripts" / script),
             *(["--voice", "engineering"] if script == "check_draft.py" else []),
             *options, str(self.note)],
            cwd=self.note.parent, capture_output=True, text=True,
        )
        self.assertEqual(run.returncode, status, run.stdout + run.stderr)
        self.assertEqual(self.note.read_text(encoding="utf-8"), body)
        return run.stdout + run.stderr

    def local_links(self, path):
        # Fenced examples show links in learner documents, outside this package.
        prose = re.sub(r"^(```|~~~)[^\n]*\n.*?^\1[ \t]*$", "",
                       path.read_text(encoding="utf-8"), flags=re.M | re.S)
        for link in re.findall(r"\]\(([^)]+)\)", prose):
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

    def test_learning_identity(self):
        manifest = json.loads((SKILLS.parent / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "learning")
        for name in ("ramp-up", "challenge"):
            entry = (self.skills / name / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn(f"\nname: {name}\n", entry)
        for path in self.skills.rglob("*.md"):
            self.assertNotIn("$ramp-up:", path.read_text(encoding="utf-8"), path)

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
                         "scripts/check_tutorial.py", "scripts/check_introduction.py"):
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

    def test_tutorial_heading_exception_and_local_figures(self):
        body = HEADER + (
            "## Introduction\n\nA counter records events.\n\n"
            "## System Architecture\n\n"
            "![The worker updates the counter.](counter-figures/count.svg)\n"
            "[Edit the diagram](counter-figures/count.excalidraw)\n\n"
            "## Pros & Cons\n\nA counter saves space but loses detail.\n\n"
            "## Gotchas\n\nA restart can clear the count.\n\n"
            "## When to Use It and When to Avoid It\n\n"
            "Use a counter for totals. Keep individual records when timing matters.\n"
        )
        self.check(body, 0, "check_tutorial.py")
        self.assertIn("h2-length:", self.check(body, 1))
        for extra, label in (
            ("## Other Choices and When to Use Them", "h2-length:"),
            ("## More: When to Use It and When to Avoid It", "h2-length:"),
            ("Leverage a robust gate.", "tier1:"),
            ("A robust gate.", "tier2:"),
            ("See [[Counter - Knowledge Base]].", "wikilink:"),
        ):
            with self.subTest(extra=extra):
                findings = self.check(body + "\n" + extra + "\n", 1, "check_tutorial.py")
                self.assertIn(label, findings)

    def test_reject_local_notes_beside_a_diagram(self):
        (self.note.parent / "research.md").write_text("Source notes.", encoding="utf-8")
        body = HEADER + (
            "![Queue](queue%20figures/flow.svg)\n"
            "[Edit](queue%20figures/flow.excalidraw)\n"
            "[Source](https://example.org/notes.md)\n"
            "Use `[example](sample.md)` to illustrate the syntax.\n"
        )
        self.check(body, 0, "check_tutorial.py")
        for link in ("[Notes](research.md)", "[Notes](<research.md>)",
                     "[Notes][n]\n\n[n]: research.md", "[Data](queue/flow.spec.json)",
                     "[Edit](%2e%2e/flow.excalidraw)"):
            with self.subTest(link=link):
                result = self.check(body + link + "\n", 1, "check_tutorial.py")
                self.assertIn("local-link:", result)

    def test_wrapped_links_and_unrelated_svgs(self):
        figures = self.note.parent / "Flow diagrams"
        figures.mkdir()
        (figures / "store.svg").write_text("<svg/>", encoding="utf-8")
        (figures / "store.excalidraw").write_text("{}", encoding="utf-8")
        (figures / "store.spec.json").write_text("{}", encoding="utf-8")
        (self.note.parent / "notes.md").write_text("Delivery notes.", encoding="utf-8")
        (self.note.parent / "unrelated.svg").write_text("<svg/>", encoding="utf-8")
        extras = self.note.parent / "extras"
        extras.mkdir()
        (extras / "unrelated.svg").write_text("<svg/>", encoding="utf-8")
        image = "![Store](Flow%20diagrams/store.svg)\n"
        body = HEADER + image + "[Edit the\nscene](Flow%20diagrams/store.excalidraw)\n\n"
        line = len(body.splitlines()) + 1
        for kind in ("tutorial", "knowledge-base", "challenge"):
            args = ("check_tutorial.py", "--kind", kind)
            with self.subTest(kind=kind, valid=True):
                self.check(body, 0, *args)
                self.check(HEADER + image + "SVG fallback.\n", 0, *args)
            for link in ("[Delivery\nnotes](notes.md)", "[Field [log]](notes.md)",
                         "[Field log][r]\n\n[r]:\n  notes.md", "[Calendar](unrelated.svg)",
                         "![Calendar](extras/unrelated.svg)"):
                with self.subTest(kind=kind, link=link):
                    result = self.check(body + link + "\n", 1, *args)
                    self.assertIn(f":{line}: local-link:", result)

    def test_nested_reference_image_beside_local_notes(self):
        (self.note.parent / "notes.md").write_text("Pickup times.", encoding="utf-8")
        pair = HEADER + (
            "![Pickup [Île 47]][plan]\n\n"
            "[Edit [dock [47]]](Port%208/send.excalidraw)\n\n"
            "[plan]:\n  Port%208/send.svg\n\n"
        )
        notes = "[Receipt][Dock]\n\n[dock]:\n  <notes.md>\n\n[Receipt [Île [47]]](notes.md)\n"
        first = len(pair.splitlines()) + 1
        for kind in ("tutorial", "knowledge-base", "challenge"):
            args = ("check_tutorial.py", "--kind", kind)
            with self.subTest(kind=kind, notes=False):
                self.assertEqual(self.check(pair, 0, *args), "")
            with self.subTest(kind=kind, notes=True):
                findings = self.check(pair + notes, 1, *args)
                self.assertEqual(re.findall(r":(\d+): local-link:", findings),
                                 [str(first), str(first + 5)])

    def test_blockquoted_reference_definition_beside_diagram(self):
        (self.note.parent / "Parcel Notes.md").write_text("Dispatch log.", encoding="utf-8")
        pair = HEADER + (
            "![Dispatch](Parcel%20Art/dispatch.svg)\n\n"
            "[Edit](Parcel%20Art/dispatch.excalidraw)\n\n"
        )
        line = len(pair.splitlines()) + 1
        for kind in ("tutorial", "knowledge-base", "challenge"):
            for use in ("> [Read the report][source].\n>\n", "[Read the report][source].\n\n"):
                with self.subTest(kind=kind, use=use):
                    body = pair + use + "> [source]: Parcel%20Notes.md\n"
                    findings = self.check(body, 1, "check_tutorial.py", "--kind", kind)
                    self.assertEqual(re.findall(r":(\d+): local-link:", findings), [str(line)])
            with self.subTest(kind=kind, quoted_code=True):
                # Ending the quote also ends its code fence.
                body = pair + (
                    "> ```markdown\n> [Example](Parcel%20Notes.md)\n\n"
                    "[Read the report](Parcel%20Notes.md).\n"
                )
                findings = self.check(body, 1, "check_tutorial.py", "--kind", kind)
                self.assertEqual(re.findall(r":(\d+): local-link:", findings), [str(line + 3)])

    def test_list_reference_definitions_beside_diagram(self):
        (self.note.parent / "Pier Notes.md").write_text("Ferry 57.", encoding="utf-8")
        pair = HEADER + (
            "![Ferry](Pier%20Art/ferry.svg)\n\n"
            "[Edit](Pier%20Art/ferry.excalidraw)\n\n"
        )
        first = len(pair.splitlines()) + 1
        reference = "[Read the tally][bay].\n\n"
        definition = "[bay]: Pier%20Notes.md\n"
        for kind in ("tutorial", "knowledge-base", "challenge"):
            for body, lines in (
                (reference + "- " + definition, [first]),
                ("> [Read the tally][bay].\n>\n> - " + definition, [first]),
                ("[Open](Pier%20Notes.md).\n\n" + reference + "- " + definition, [first, first + 2]),
                (reference + "1) > " + definition, [first]),
                (reference + "-" + definition, []),
            ):
                with self.subTest(kind=kind, body=body):
                    findings = self.check(pair + body, int(bool(lines)),
                                          "check_tutorial.py", "--kind", kind)
                    self.assertEqual(re.findall(r":(\d+): local-link:", findings),
                                     [str(line) for line in lines])

    def test_expanded_svg_fallback_caption(self):
        image = "![A queue sends a job to a worker.](fig/jobs.svg)\n\n"
        caption = (
            "This Scalable Vector Graphics (SVG) fallback replaces the queue diagram "
            "because the drawing tool, Excalidraw, could not load a required library.\n"
        )
        for kind in ("tutorial", "knowledge-base", "challenge"):
            args = ("check_tutorial.py", "--kind", kind)
            with self.subTest(kind=kind, fallback=True):
                self.check(HEADER + image + caption, 0, *args)
            with self.subTest(kind=kind, fallback=False):
                unrelated = "![Calendar](extras/calendar.svg)\n\n"
                result = self.check(HEADER + unrelated + image + caption, 1, *args)
                self.assertIn(f":{len(HEADER.splitlines()) + 1}: local-link:", result)

    def test_swapped_scenes_and_svg_fallback(self):
        first = "![First](fig/a.svg)\n"
        second = "![Second](fig/b.svg)\n"
        edit_a = "[Edit](fig/a.excalidraw)\n"
        edit_b = "[Edit](fig/b.excalidraw)\n"
        self.check(HEADER + first + edit_a + second + edit_b, 0, "check_tutorial.py")
        self.check(HEADER + first + "SVG fallback.\n", 0, "check_tutorial.py")
        result = self.check(HEADER + first + edit_b + second + edit_a, 1, "check_tutorial.py")
        self.assertIn("local-link:", result)

    def test_other_documents_share_links_but_keep_heading_limit(self):
        body = HEADER + (
            "![Queue](fig/flow.svg)\n[Edit](fig/flow.excalidraw)\n"
            "A queue holds work.[^1]\n\n[^1]: Queue guide, section 2.\n"
        )
        for kind in ("knowledge-base", "challenge"):
            with self.subTest(kind=kind):
                args = ("check_tutorial.py", "--kind", kind)
                self.check(body, 0, *args)
                result = self.check(body + "[Notes](research.md)\n", 1, *args)
                self.assertIn("local-link:", result)
                heading = "## When to Use It and When to Avoid It\n"
                self.assertIn("h2-length:", self.check(body + heading, 1, *args))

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
        for script in ("check_draft.py", "check_tutorial.py"):
            self.check(HEADER + "The blue token adds two.\n", 2, script)


if __name__ == "__main__":
    unittest.main()
