"""Scientific regression for V04 and transfer cases."""
import json,re,unittest
from pathlib import Path
from rdkit import Chem
from rdkit.Chem.MolStandardize import rdMolStandardize as S
from generate_v04 import generate
ROOT=Path(__file__).resolve().parents[3]
class T05(unittest.TestCase):
    def test_reference(self):
        d=generate(json.loads((ROOT/"practicuum/shared/data/compounds.json").read_text(encoding="utf-8")))
        html=(ROOT/"publication/stepik/M03-L02/assets/V04.html").read_text(encoding="utf-8")
        self.assertEqual(d,json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',html,re.S).group(1)))
        self.assertEqual([x["mass"] for x in d["entries"]],[1155.362,557.642,558.65])
    def test_transfer(self):
        for s,expected,q in [("CC(=O)O","CC(=O)O",0),("CC(=O)[O-]","CC(=O)O",0),("CC(=O)[O-].[Na+]","CC(=O)O",0),("O=C(O)c1ccccc1","O=C(O)c1ccccc1",0),("O=C([O-])c1ccccc1.[Na+]","O=C(O)c1ccccc1",0),("C[N+](C)(C)C","C[N+](C)(C)C",1)]:
            with self.subTest(smiles=s):
                m=S.Uncharger().uncharge(S.LargestFragmentChooser().choose(Chem.MolFromSmiles(s)))
                self.assertEqual(Chem.MolToSmiles(m),expected)
                self.assertEqual(Chem.GetFormalCharge(m),q)
if __name__=="__main__": unittest.main()
