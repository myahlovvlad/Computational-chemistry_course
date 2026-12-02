"""Regression tests for the revised manual publication and real T07→T08 control."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "parser"))
from build_m02_l01_manual import build, validate

class Publication(unittest.TestCase):
    def test_map(self):
        manifest, keys = validate(ROOT)
        self.assertEqual(len(keys), 85)
        self.assertEqual([x["step_count"] for x in manifest["lessons"]], [12,11,14,13,14,14,14,6,11])
    def test_archives(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "bundle"
            report = build(ROOT, out)
            self.assertEqual(report["steps"], 109)
            with ZipFile(out / "learner.zip") as z:
                self.assertIsNone(z.testzip())
                self.assertNotIn("assessment-settings.json", z.namelist())
                self.assertEqual(len(json.loads(z.read("steps.json"))), 109)
            with ZipFile(out / "teacher.zip") as z:
                self.assertIsNone(z.testzip())
                self.assertEqual(len(json.loads(z.read("assessment-settings.json"))), 85)

class Handoff(unittest.TestCase):
    def test_t07_t08(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "checkout"
            for rel in ("practicuum/shared/course_support.py", "practicuum/shared/dossier_records.py",
                        "practicuum/shared/data/compounds.json", "scripts/environment/uv.lock",
                        "scripts/build_m02_handoff.py", "practicuum/modules/M02/lessons/L01/lesson.json",
                        "publication/stepik/M02-L01/handoff/reproduce.py",
                        "publication/stepik/M02-L01/handoff/verify.py",
                        "publication/stepik/M02-L01/handoff/README.md"):
                target = root / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / rel, target)
            initial = (root / "practicuum/shared/data/compounds.json").read_bytes()
            # Execute exactly the Python blocks shown in T07-D01/D02, in order.
            snippets = []
            for name in ("01l_input_manifest.md", "01m_environment_evidence.md"):
                text = (ROOT / "theory/modules/M02/lessons/L01" / name).read_text(encoding="utf-8")
                snippets.extend(re.findall(r"~~~python\n(.*?)\n~~~", text, re.S))
            self.assertEqual(len(snippets), 8)
            runner = root / "run_control.py"
            runner.write_text("\n\n".join(snippets) + """
sys.path.insert(0, str(ROOT / "scripts"))
from build_m02_handoff import build
package = build(OUT, receipt, work)
print("PACKAGE=" + str(package))
""", encoding="utf-8")
            env = dict(os.environ, PYTHONUTF8="1")
            p = subprocess.run([sys.executable, str(runner)], cwd=root, env=env,
                               capture_output=True, text=True, encoding="utf-8", check=True, timeout=90)
            package = Path(next(line[8:] for line in p.stdout.splitlines() if line.startswith("PACKAGE=")))
            def review(*args):
                p = subprocess.run([sys.executable, str(package / "code/verify.py"), *args],
                                   cwd=package, env=env, capture_output=True, text=True,
                                   encoding="utf-8", check=True, timeout=60)
                return json.loads(p.stdout)
            self.assertEqual(review()["package_integrity"], "PASS")
            good = review("--run")
            self.assertEqual(good["result_comparison"], "PASS")
            self.assertEqual(good["scientific_review"], "NOT_RUN")
            self.assertEqual((root / "practicuum/shared/data/compounds.json").read_bytes(), initial)
            data = package / "data/compounds.json"
            raw = data.read_bytes()
            data.write_bytes(raw + b" ")
            self.assertEqual(review("--run")["package_integrity"], "FAIL")
            data.write_bytes(raw)
            (package / "unexpected.txt").write_text("extra", encoding="utf-8")
            self.assertEqual(review()["package_integrity"], "FAIL")
            (package / "unexpected.txt").unlink()
            data.unlink()
            self.assertEqual(review()["package_integrity"], "FAIL")
