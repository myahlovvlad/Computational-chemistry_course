"""Execute the learner notebook and reference in isolated workspaces."""
import json, math, os, subprocess, sys, tempfile, unittest
from pathlib import Path
import nbformat
from nbclient import NotebookClient
from jsonschema import Draft202012Validator
from rdkit import Chem
from rdkit.Chem import Descriptors, rdMolDescriptors

ROOT = Path(__file__).resolve().parents[3]
ASSETS = ROOT / "publication/stepik/M03-L02/assets"
HERE = Path(__file__).parent
class T07(unittest.TestCase):
    def test_execution(self):
        schema = json.loads((ASSETS/"isomer_comparison.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        reference = json.loads((HERE/"T07-isomer_comparison.reference.json").read_text(encoding="utf-8"))
        nb = nbformat.read(ASSETS/"T07-case-A.ipynb", as_version=4)
        nbformat.validate(nb)
        self.assertEqual(len([c for c in nb.cells if c.cell_type=="code"]),4)
        with tempfile.TemporaryDirectory() as tmp:
            old = os.environ.get("COURSE_WORK_DIR")
            try:
                os.environ["COURSE_WORK_DIR"] = str(Path(tmp)/"notebook")
                NotebookClient(nb,timeout=90,kernel_name="python3",resources={"metadata":{"path":str(ROOT)}}).execute()
                d = json.loads((Path(tmp)/"notebook/M03-L02/case/isomer_comparison.json").read_text(encoding="utf-8"))
                validator.validate(d)
                self.assertEqual(d["comparison"],reference["comparison"])
                for a,b in zip(d["rows"],reference["rows"]):
                    self.assertTrue(math.isclose(a["MW_g_mol"],b["MW_g_mol"],rel_tol=0,abs_tol=1e-9))
                    self.assertEqual({k:v for k,v in a.items() if k!="MW_g_mol"},{k:v for k,v in b.items() if k!="MW_g_mol"})
                self.assertEqual({k:v for k,v in d.items() if k!="rows"},{k:v for k,v in reference.items() if k!="rows"})
                self.assertFalse(validator.is_valid({**d,"rows":[]}))
                self.assertFalse(validator.is_valid({**d,"comparison":{}}))
                os.environ["COURSE_WORK_DIR"] = str(Path(tmp)/"reference")
                subprocess.run([sys.executable,str(HERE/"reference_t07.py")],cwd=ROOT,check=True,timeout=90)
                d2=json.loads((Path(tmp)/"reference/M03-L02/case/isomer_comparison.json").read_text(encoding="utf-8"))
                self.assertEqual(d,d2)
            finally:
                if old is None: os.environ.pop("COURSE_WORK_DIR",None)
                else: os.environ["COURSE_WORK_DIR"]=old
    def test_controls(self):
        for s,t,same in [("CCO","COC",False),("CCO","OCC",True)]:
            a,b=map(Chem.MolFromSmiles,[s,t])
            self.assertEqual(rdMolDescriptors.CalcMolFormula(a),rdMolDescriptors.CalcMolFormula(b))
            self.assertTrue(math.isclose(Descriptors.MolWt(a),Descriptors.MolWt(b),rel_tol=0,abs_tol=1e-9))
            self.assertEqual(Chem.MolToSmiles(a)==Chem.MolToSmiles(b),same)
if __name__=="__main__": unittest.main()
