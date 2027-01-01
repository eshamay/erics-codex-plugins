"""Offline outgoing history checks. No remotes or host Git configuration."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


HELPER = Path(__file__).absolute().parents[1] / "skills/run/scripts/history.py"


class HistoryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        self.env = dict(PATH=os.environ["PATH"], HOME=temp.name, GIT_CONFIG_NOSYSTEM="1",
                        GIT_CONFIG_GLOBAL=os.devnull, GIT_ALLOW_PROTOCOL="")
        self.git("init", "-q", "--template=", "-b", "preview")
        self.base = self.commit("seat.txt", "original")

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-c", "user.name=Example", "-c", "user.email=test@example.invalid", *args],
            cwd=self.repo, env=self.env, text=True).strip()

    def commit(self, name, data):
        (self.repo / name).write_text(data, encoding="utf-8")
        self.git("add", "--", name)
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def audit(self, head, approved, expected, *paths):
        args = [sys.executable, "-B", str(HELPER), self.base, head]
        for oid in approved:
            args.extend(["--approved", oid])
        result = subprocess.run([*args, "--", *paths], cwd=self.repo, env=self.env,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, expected, result.stderr)
        self.assertIn("hold" if expected else "checked", result.stdout)

    def test_clean_candidate_and_hidden_history_have_the_same_tree(self):
        clean = self.commit("seat.txt", "preview")
        self.audit(clean, [clean], 0, "seat.txt")
        extra = self.commit("private-note.txt", "out of scope")
        self.git("rm", "-q", "private-note.txt")
        self.git("commit", "-qm", "remove")
        tip = self.git("rev-parse", "HEAD")
        self.assertEqual(self.git("rev-parse", clean + "^{tree}"),
                         self.git("rev-parse", tip + "^{tree}"))
        self.audit(tip, [clean, extra, tip], 1, "seat.txt")
        self.assertEqual(self.git("rev-parse", "preview"), tip)
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_unapproved_version_of_permitted_path(self):
        self.commit("seat.txt", "out of scope")
        tip = self.commit("seat.txt", "preview")
        self.audit(tip, [tip], 1, "seat.txt")

    def test_incomplete_or_unknown_history(self):
        tip = self.commit("seat.txt", "preview")
        self.audit("0" * len(tip), [tip], 1, "seat.txt")
        (self.repo / ".git/shallow").write_text(tip + "\n", encoding="ascii")
        self.audit(tip, [tip], 1, "seat.txt")

    def test_checkpoint_cannot_be_published(self):
        name = "bdd/features/seat/runs/one/state.json"
        (self.repo / name).parent.mkdir(parents=True)
        tip = self.commit(name, "{}")
        self.audit(tip, [tip], 1, name)


if __name__ == "__main__":
    unittest.main()
