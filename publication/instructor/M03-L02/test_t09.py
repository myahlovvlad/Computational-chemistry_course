import sys,json,re,csv,tempfile,unittest
from pathlib import Path
from decimal import Decimal
ROOT=Path(__file__).resolve().parents[3]
ASSETS=ROOT/"publication/stepik/M03-L02/assets"
sys.path.insert(0,str(ASSETS))
from extract_statin_table import extract,source_sha
from t09_submit import submit
class T09(unittest.TestCase):
    def test_source(self):
        rows=extract();lookup={r["id"]:r for r in rows}
        self.assertEqual(len(rows),16)
        self.assertEqual(sum(x["value"] is None for x in rows),6)
        self.assertEqual(Decimal(lookup["r2c8"]["value"])/Decimal(lookup["r1c8"]["value"]),Decimal("10"))
        self.assertEqual(Decimal(lookup["r3c7"]["value"])/Decimal(lookup["r3c8"]["value"]),Decimal("59.5"))
        html=(ASSETS/"T09-article-inspector.html").read_text(encoding="utf-8")
        self.assertEqual(json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',html,re.S).group(1)),rows)
        with (ASSETS/"statin_kinetics.csv").open(encoding="utf-8",newline="") as f:
            self.assertEqual(list(csv.DictReader(f)),[{k:"" if v is None else str(v) for k,v in r.items()} for r in rows])
    def test_submission(self):
        schema=ASSETS/"article_review.schema.json"
        review={key:"Technical fixture, not a scientific conclusion" for key in json.loads(schema.read_text(encoding="utf-8"))["properties"]}
        review.update(doi="10.3390/pharmaceutics17070808",source_sha256=source_sha(),evidence=[{"id":"r3c7","value":"0.119"},{"id":"r3c8","value":"0.002"},{"id":"r3c9","value":None}])
        with tempfile.TemporaryDirectory() as tmp:
            dossier=Path(tmp);target=dossier/"02_forms_and_descriptors.md";target.write_text("earlier work\n",encoding="utf-8")
            self.assertEqual(submit(None,None,dossier,schema)["status"],"NOT_RUN")
            for bad in [[{"id":"r3c7","value":"0.999"},{"id":"r3c9","value":None}],[{"id":"r3c7","value":"0.119"},{"id":"r3c9","value":"0.0"}]]:
                self.assertFalse(submit({**review,"evidence":bad},"print(1)",dossier,schema)["technical_complete"])
            self.assertFalse(submit({**review,"evidence":[{"id":"r3c7","value":"0.119"},{"id":"r3c7","value":"0.119"}]},"print(1)",dossier,schema)["technical_complete"])
            self.assertFalse(submit({**review,"source_sha256":"0"*64},"print(1)",dossier,schema)["technical_complete"])
            self.assertFalse(submit({**review,"evidence":[{"id":"r3c7","value":"0.119"},{"id":"r3c9","value":None}]},"print(1)",dossier,schema)["technical_complete"])
            self.assertFalse(submit({**review,"evidence":[{"id":"r3c7","value":"0.119"},{"id":"r4c8","value":"0.004"}]},"print(1)",dossier,schema)["technical_complete"])
            self.assertFalse((dossier/"article_reviews").exists())
            self.assertTrue(submit(review,"print(1)",dossier,schema)["technical_complete"])
            self.assertEqual(len(list((dossier/"article_reviews").iterdir())),3)
            before=target.read_bytes();self.assertTrue(before.startswith(b"earlier work"))
            self.assertTrue(submit(review,"print(1)",dossier,schema)["technical_complete"])
            self.assertEqual(target.read_bytes(),before)
            self.assertFalse(submit(review,"print(2)",dossier,schema)["technical_complete"])
    def test_notebook(self):
        import nbformat
        nb=nbformat.read(ASSETS/"T09-review.ipynb",as_version=4);nbformat.validate(nb)
        self.assertTrue(any("review = None" in c.source for c in nb.cells))
if __name__=="__main__": unittest.main()
