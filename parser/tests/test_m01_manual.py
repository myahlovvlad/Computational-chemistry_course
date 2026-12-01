"""Integration regression: approved M01 manual publication, no live API."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "parser"))
from build_m01_manual import build, validate


class M01ManualPublicationTest(unittest.TestCase):
    def test_manifest_contract(self):
        manifest, keys = validate(ROOT)
        self.assertEqual(manifest["source_step_count"], 133)
        self.assertEqual(len(manifest["lessons"]), 14)
        self.assertEqual(manifest["platform_step_count"], 152)
        self.assertLessEqual(max(l["step_count"] for l in manifest["lessons"]), 16)
        self.assertEqual(sum(map(len, keys.values())), 115)

    def test_build_and_archives(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "m01"
            report = build(ROOT, out)
            self.assertEqual(report["status"], "OFFLINE_MANUAL_BUNDLE_BUILT")
            self.assertEqual(report["live"], "NOT_RUN")
            self.assertEqual(report["steps"], 152)
            self.assertEqual(report["assessment_keys"], 115)
            with ZipFile(out / "learner.zip") as z:
                names = z.namelist()
                self.assertIsNone(z.testzip())
                steps = json.loads(z.read("steps.json"))
                self.assertEqual(len(steps), 152)
                self.assertEqual(len({s["global_id"] for s in steps}), 152)
                for step in steps:
                    self.assertIn(step["file"], names)
                    self.assertTrue(z.read(step["file"]).strip())
                    self.assertNotIn("answer", step)
                    for asset in step["assets"]:
                        self.assertIn(asset, names)
                self.assertIn("dossier_templates/research_protocol.json", names)
                self.assertIn("dossier_templates/hypothesis_log.md", names)
                self.assertFalse(any("answer-key" in n or "assessment-settings" in n or
                                     "instructor/" in n for n in names))
            with ZipFile(out / "teacher.zip") as z:
                self.assertIsNone(z.testzip())
                settings = json.loads(z.read("assessment-settings.json"))
                self.assertEqual(len(settings), 115)
                self.assertEqual(len({s["global_id"] for s in settings}), 115)
                self.assertTrue(all("answer" in s for s in settings))
            with self.assertRaises(FileExistsError):
                build(ROOT, out)


if __name__ == "__main__":
    unittest.main()
