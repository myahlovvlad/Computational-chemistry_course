"""Scientific and technical integration checks in isolated workspaces."""
import copy,json,math,tempfile,unittest,sys
from pathlib import Path
from jsonschema import Draft202012Validator
from reference_t08 import reference,ROOT
ASSETS=ROOT/"publication/stepik/M03-L02/assets"
sys.path.insert(0,str(ASSETS))
from t08_submit import submit
class T08(unittest.TestCase):
    def test_reference(self):
        d=reference()
        schema=json.loads((ASSETS/"T08-dossier.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema).validate(d)
        rows=d["form_registry"]["forms"]
        self.assertEqual([x["charge"] for x in rows],[0,-1,0,0])
        self.assertEqual([x["component_count"] for x in rows],[1,1,3,1])
        self.assertEqual(rows[1]["source_cid"],60822)
        self.assertEqual(rows[1]["provenance"],"derived_from_salt")
        s=d["stoichiometric_check"]
        self.assertEqual(s["organic_components"],2)
        self.assertTrue(math.isclose(s["acid_equivalent_mg"],241.764053171214,abs_tol=1e-8))
        self.assertNotEqual(d["normalization_decision"]["parent_smiles"],d["normalization_decision"]["lactone_uncharger_smiles"])
    def test_submission(self):
        d=reference(); schema=ASSETS/"T08-dossier.schema.json"
        with tempfile.TemporaryDirectory() as t:
            out=Path(t)/"lab"; dossier=Path(t)/"my_research"; dossier.mkdir()
            target=dossier/"02_forms_and_descriptors.md"; target.write_text("earlier lesson\n",encoding="utf-8")
            self.assertEqual(submit({},out,dossier,schema)["status"],"NOT_RUN")
            self.assertFalse(out.exists())
            for key,mutation in [("form_registry",{}),("stoichiometric_check",{**d["stoichiometric_check"],"real_sample_hydration":"3H2O"}),("laboratory_request","   ")]:
                bad={**d,key:mutation}
                self.assertFalse(submit(bad,out,dossier,schema)["technical_complete"])
            for mutation in ("duplicate","mass","stoichiometry","source","edge"):
                bad=copy.deepcopy(d)
                if mutation=="duplicate": bad["form_registry"]["forms"][1]=copy.deepcopy(bad["form_registry"]["forms"][0])
                elif mutation=="mass": bad["form_registry"]["forms"][0]["MW_g_mol"]=1
                elif mutation=="stoichiometry": bad["stoichiometric_check"]["organic_components"]=1
                elif mutation=="source": bad["form_registry"]["forms"][0]["source_sha256"]="0"*64
                else: bad["form_map"]["edges"][0]=copy.deepcopy(bad["form_map"]["edges"][1])
                self.assertFalse(submit(bad,out,dossier,schema)["technical_complete"],mutation)
            self.assertFalse(out.exists())
            result=submit(d,out,dossier,schema)
            self.assertEqual(result["status"],"REVIEW_REQUIRED")
            self.assertTrue(result["technical_complete"])
            self.assertEqual(len(list(out.iterdir())),6)
            first=target.read_bytes(); self.assertTrue(first.startswith(b"earlier lesson"))
            self.assertTrue(submit(d,out,dossier,schema)["technical_complete"])
            self.assertEqual(first,target.read_bytes())
            changed={**d,"research_conclusion":"changed"}
            self.assertFalse(submit(changed,out,dossier,schema)["technical_complete"])
            self.assertEqual(first,target.read_bytes())
    def test_notebook(self):
        import nbformat
        nb=nbformat.read(ASSETS/"T08-lab-B.ipynb",as_version=4)
        nbformat.validate(nb)
        self.assertTrue(all(c.execution_count is None and not c.outputs for c in nb.cells if c.cell_type=="code"))
if __name__=="__main__": unittest.main()
