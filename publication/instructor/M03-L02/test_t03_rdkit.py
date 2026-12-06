"""Scientific regression for T03 using the original compound dataset."""
import json
import unittest
from pathlib import Path
from rdkit import Chem, rdBase
from rdkit.Chem import rdMolDescriptors

ROOT = Path(__file__).resolve().parents[3]

def mol(s):
    result = Chem.MolFromSmiles(s)
    if result is None:
        raise ValueError(s)
    return result

class T03(unittest.TestCase):
    def test_small_molecules(self):
        for s, expected in [
            ("CC(=O)O", 0), ("CC(=O)[O-]", -1), ("[OH3+]", 1),
            ("CC(=O)[O-].CC(=O)[O-].[Na+]", -1),
            ("CC(=O)[O-].[Ca+2]", 1),
        ]:
            with self.subTest(s=s):
                m = mol(s)
                self.assertEqual(Chem.GetFormalCharge(m), expected)
                self.assertEqual(sum(a.GetFormalCharge() for a in m.GetAtoms()), expected)
        self.assertEqual([a.GetFormalCharge() for a in mol("CC(=O)[O-]").GetAtoms()], [0,0,0,-1])

    def test_source_forms(self):
        records = {r["name"]: r for r in json.loads((ROOT/"practicuum/shared/data/compounds.json").read_text(encoding="utf-8"))}
        acid = mol(records["atorvastatin"]["smiles"])
        salt = mol(records["atorvastatin_calcium"]["smiles"])
        anion = mol(records["atorvastatin_calcium"]["smiles"].split(".")[0])
        self.assertEqual([Chem.GetFormalCharge(m) for m in (acid,anion,salt)], [0,-1,0])
        self.assertEqual([rdMolDescriptors.CalcMolFormula(m) for m in (acid,anion,salt)], ["C33H35FN2O5","C33H34FN2O5-","C66H68CaF2N4O10"])
        self.assertEqual([m.GetNumHeavyAtoms() for m in (acid,anion,salt)], [41,41,83])
        self.assertEqual([(a.GetIdx(),a.GetSymbol(),a.GetFormalCharge()) for a in anion.GetAtoms() if a.GetFormalCharge()], [(16,"O",-1)])
        self.assertEqual(len(Chem.GetMolFrags(salt)), 3)

if __name__ == "__main__":
    print("RDKit",rdBase.rdkitVersion)
    unittest.main()
