import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("build_m02_l02", ROOT/"parser/build_m02_l02_manual.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)

class PublicationTest(unittest.TestCase):
    def test_registry(self):
        platform, keys = builder.validate(ROOT)
        self.assertEqual(platform["source_step_count"],154)
        self.assertEqual(len(keys),92)
        self.assertEqual(sum(v["steps"] for v in platform["routes"].values()),154)
        self.assertTrue(all(l["step_count"]<=16 for l in platform["lessons"]))

    def test_archives(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"build"
            report=builder.build(ROOT,out)
            self.assertEqual(report["steps"],154)
            self.assertEqual(report["assessment_keys"],92)
            with ZipFile(out/"learner.zip") as z:
                names=z.namelist()
                self.assertNotIn("assessment-settings.json",names)
                self.assertFalse(any("answer-key" in n or "instructor/reference" in n for n in names))
                self.assertEqual(sum(n.startswith("assets/") and n.endswith(".html") for n in names),9)
                rows=json.loads(z.read("steps.json"))
                self.assertEqual(len(rows),154)
                self.assertTrue(all(r["file"] in names for r in rows))
                self.assertTrue(all(a in names for r in rows for a in r["assets"]))
                for name, digest in json.loads(z.read("files-sha256.json")).items():
                    import hashlib
                    self.assertEqual(hashlib.sha256(z.read(name)).hexdigest(),digest)
            with ZipFile(out/"teacher.zip") as z:
                settings=json.loads(z.read("assessment-settings.json"))
                self.assertEqual(len(settings),92)

if __name__=="__main__":
    unittest.main()
