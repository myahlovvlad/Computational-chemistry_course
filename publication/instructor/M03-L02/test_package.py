"""Structural regression for approved M03-L02 T01; standard library only."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[3]
P = ROOT / "publication/stepik/M03-L02"
K = Path(__file__).with_name("keys.json")

class Package(unittest.TestCase):
    def test_contract(self):
        m = json.loads((P / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(len(m["steps"]), 36)
        self.assertEqual(len(m["extended"]), 8)
        self.assertEqual(sum(b["minutes"] for b in m["blocks"]), 180)
        self.assertEqual([s["position"] for s in m["steps"]], list(range(1,37)))
        self.assertEqual(len({s["id"] for s in m["steps"]}), 36)
        ready = [s for s in m["steps"] if s["status"] == "AUTHOR_APPROVED_SOURCE"]
        self.assertEqual(len(ready), m["ready_step_count"])
        for s in ready:
            self.assertTrue((P / s["file"]).is_file())
        self.assertEqual(len(list((P / "core").glob("*.md"))), len(ready))
    def test_t01(self):
        m = json.loads((P / "manifest.json").read_text(encoding="utf-8"))
        k = json.loads(K.read_text(encoding="utf-8"))["T01"]
        self.assertEqual(k["T01-S01"]["max_score"], 4)
        self.assertEqual(k["T01-S03"]["correct_option_id"], "B")
        self.assertEqual(sum([-1,-1,2]),0)
        self.assertEqual(len(m["steps"][2]["options"]),4)
        self.assertIn("C[C@H](O)C(=O)O",(P / m["steps"][0]["file"]).read_text(encoding="utf-8"))

if __name__ == "__main__":
    unittest.main()
