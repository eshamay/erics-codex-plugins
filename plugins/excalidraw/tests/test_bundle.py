"""Exercise generation and integrity checks without npm or a graphical session."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills/excalidraw-diagrams"


class DiagramTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory(prefix="diagram test ")
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name)
        self.spec = json.loads((SKILL / "references/delivery.spec.json").read_text())
        self.scene = self.out / "delivery.excalidraw"

    def run_script(self, name, *args):
        return subprocess.run([sys.executable, "-I", SKILL / "scripts" / name, *args],
                              cwd=self.out, capture_output=True, text=True)

    def generate(self, *args):
        spec = self.out / "delivery.spec.json"
        spec.write_text(json.dumps(self.spec))
        return self.run_script("figure_gen.py", spec, *args)

    def test_example(self):
        result = self.generate("--check-only")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertFalse(self.scene.exists())
        result = self.generate()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        doc = json.loads(self.scene.read_text())
        self.assertEqual(doc["type"], "excalidraw")
        self.assertEqual(doc["appState"]["alt"], self.spec["alt"])
        elements = doc["elements"]
        blocked, = [e for e in elements if e.get("startArrowhead") == "bar"]
        self.assertEqual(blocked["endArrowhead"], "bar")
        self.assertEqual(blocked["strokeStyle"], "dashed")
        fonts = {e["text"]: e["fontFamily"] for e in elements if e["type"] == "text"}
        self.assertEqual(fonts["Orders API"], 2)
        self.assertEqual(fonts["event"], 1)
        self.assertEqual(fonts["P1"], 1)

    def test_unknown_endpoint_stops_generation(self):
        self.spec["elements"].append({"type": "arrow", "from": "api", "to": "missing"})
        result = self.generate()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unknown endpoint", result.stdout)
        self.assertFalse(self.scene.exists())

    def test_warning_stops_generation(self):
        self.spec["elements"].append({"type": "text", "x": 60, "y": 165, "text": "overlap"})
        result = self.generate()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("WARN", result.stdout)
        self.assertFalse(self.scene.exists())

    def test_broken_binding_stops_render_before_npm(self):
        self.assertEqual(self.generate().returncode, 0)
        doc = json.loads(self.scene.read_text())
        arrow = next(e for e in doc["elements"] if e["type"] == "arrow")
        arrow["endBinding"]["elementId"] = "missing"
        self.scene.write_text(json.dumps(doc))
        result = self.run_script("render.py", self.scene)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(json.loads(result.stdout)["refs_resolve"])
        self.assertFalse(self.scene.with_suffix(".svg").exists())


if __name__ == "__main__":
    unittest.main()
