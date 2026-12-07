"""Structural regression for approved M03-L02 steps; standard library only."""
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

    def test_t02(self):
        import re
        m = json.loads((P / "manifest.json").read_text(encoding="utf-8"))
        k = json.loads(K.read_text(encoding="utf-8"))["T02"]
        self.assertEqual(k["T02-S03"]["correct_option_id"], "B")
        self.assertEqual(k["T02-S04"]["max_score"], 4)
        self.assertEqual(len(m["steps"][5]["options"]), 4)
        html = (P / "assets/V01.html").read_text(encoding="utf-8")
        data = json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', html, re.S).group(1))
        a, b = data["rows"]
        self.assertEqual(a["formula"], b["formula"])
        self.assertAlmostEqual(a["mw"], b["mw"], places=8)
        self.assertNotEqual(a["canonical"], b["canonical"])
        self.assertEqual([a["sites"], b["sites"]], [[1, 3], [3, 7]])
        self.assertEqual([a["heavy"], b["heavy"]], [13, 13])
        self.assertEqual((P / m["steps"][6]["file"]).read_text(encoding="utf-8").count("<details>"), 3)

    def test_t03(self):
        import re
        m = json.loads((P / "manifest.json").read_text(encoding="utf-8"))
        k = json.loads(K.read_text(encoding="utf-8"))["T03"]
        self.assertEqual(k["block_rubric"]["max_score"], 6)
        self.assertEqual(len(k["block_rubric"]["criteria"]), 6)
        self.assertEqual(k["T03-S04"]["correct_value"], -1)
        self.assertEqual(k["T03-S04"]["tolerance"], 0)
        html = (P / "assets/V02.html").read_text(encoding="utf-8")
        experiments = json.loads(re.search(r'<script id="experiments" type="application/json">(.*?)</script>', html, re.S).group(1))
        self.assertEqual([-e["a"]+e["z"]*e["c"] for e in experiments], k["T03-S03"]["expected"])
        self.assertEqual((P / m["steps"][10]["file"]).read_text(encoding="utf-8").count("<details>"), 3)
        self.assertNotIn("fetch(", html)
        self.assertIn("assets/V02.html", m["steps"][9]["assets"])

    def test_t04(self):
        import re
        m=json.loads((P/"manifest.json").read_text(encoding="utf-8"))
        k=json.loads(K.read_text(encoding="utf-8"))["T04"]
        self.assertEqual(k["block_rubric"]["max_score"],8)
        self.assertEqual(k["T04-S04"]["correct_value"],2)
        html=(P/"assets/V03.html").read_text(encoding="utf-8")
        d=json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',html,re.S).group(1))
        self.assertEqual([[len(f["ids"]),len(set(f["ids"])),sum(d["components"][i]["q"] for i in f["ids"])] for f in d["forms"]],k["T04-S03"]["expected"])
        self.assertEqual((P/m["steps"][14]["file"]).read_text(encoding="utf-8").count("<details>"),3)
        self.assertIn("assets/V03.html",m["steps"][13]["assets"])

    def test_t05(self):
        import re
        m=json.loads((P/"manifest.json").read_text(encoding="utf-8"))
        k=json.loads(K.read_text(encoding="utf-8"))["T05"]
        self.assertEqual(k["T05-S03"]["correct_option_id"],"C")
        self.assertEqual(k["T05-S04"]["max_score"],8)
        self.assertEqual(len(k["T05-S04"]["criteria"]),8)
        self.assertEqual((P/m["steps"][18]["file"]).read_text(encoding="utf-8").count("<details>"),3)
        html=(P/"assets/V04.html").read_text(encoding="utf-8")
        d=json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',html,re.S).group(1))
        self.assertEqual([x["q"] for x in d["entries"]],[0,-1,0])
        self.assertEqual([len(x["ids"]) for x in d["entries"]],[3,1,1])
        self.assertEqual(d["entries"][2]["canonical"],d["acid_canonical"])
        self.assertIn("assets/V04.html",m["steps"][16]["assets"])

    def test_t06(self):
        import re
        m=json.loads((P/"manifest.json").read_text(encoding="utf-8"))
        k=json.loads(K.read_text(encoding="utf-8"))["T06"]
        self.assertEqual(k["block_rubric"]["max_score"],8)
        self.assertEqual(k["T06-S02"]["correct_value"],18.015)
        self.assertEqual((P/m["steps"][20]["file"]).read_text(encoding="utf-8").count("<details>"),3)
        html=(P/"assets/T06-form-map.html").read_text(encoding="utf-8")
        d=json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',html,re.S).group(1))
        self.assertEqual(len(d["transitions"]),4)
        self.assertEqual([x[1] for x in d["cases"]],k["T06-S03"]["classification"])
        self.assertEqual(d["counts"]["acid"],[x+y for x,y in zip(d["counts"]["lactone"],d["counts"]["water"])])
        self.assertIn("assets/T06-form-map.html",m["steps"][21]["assets"])

    def test_t07(self):
        m=json.loads((P/"manifest.json").read_text(encoding="utf-8"))
        k=json.loads(K.read_text(encoding="utf-8"))["T07"]
        self.assertEqual(k["block_rubric"]["max_score"],10)
        self.assertEqual(len(k["block_rubric"]["criteria"]),10)
        self.assertEqual((P/m["steps"][25]["file"]).read_text(encoding="utf-8").count("<details>"),3)
        nb=json.loads((P/"assets/T07-case-A.ipynb").read_text(encoding="utf-8"))
        self.assertEqual(len([c for c in nb["cells"] if c["cell_type"]=="code"]),4)
        self.assertEqual(m["steps"][24]["output"],"isomer_comparison.json")
        ref=json.loads((K.parent/"T07-isomer_comparison.reference.json").read_text(encoding="utf-8"))
        self.assertEqual(ref["comparison"],k["T07-S04"]["comparison"])

    def test_t08(self):
        m=json.loads((P/"manifest.json").read_text(encoding="utf-8"))
        k=json.loads(K.read_text(encoding="utf-8"))["T08"]
        self.assertEqual(k["rubric"]["max_score"],18)
        self.assertEqual(len(k["rubric"]["criteria"]),9)
        self.assertEqual(len(k["rubric"]["critical"]),5)
        self.assertEqual(len(m["steps"][31]["outputs"]),6)
        self.assertIn("assets/V05.html",m["steps"][30]["assets"])
        nb=json.loads((P/"assets/T08-lab-B.ipynb").read_text(encoding="utf-8"))
        self.assertIn("form_registry = None",str(nb))
        self.assertEqual((P/m["steps"][27]["file"]).read_text(encoding="utf-8").count("<details>"),3)

    def test_t09_and_extended(self):
        m=json.loads((P/"manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(m["ready_step_count"],36)
        self.assertEqual(m["extended_ready_count"],8)
        self.assertEqual(sum(e["minutes"] for e in m["extended"]),45)
        for e in m["extended"]:
            self.assertTrue((P/e["file"]).is_file())
        self.assertEqual(json.loads(K.read_text(encoding="utf-8"))["T09"]["rubric"]["max_score"],12)
        self.assertEqual((P/m["steps"][34]["file"]).read_text(encoding="utf-8").count("<details>"),3)

if __name__ == "__main__":
    unittest.main()
