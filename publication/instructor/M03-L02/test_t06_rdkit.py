"""Scientific regression for lactonization and transfer."""
import json,math,unittest
from pathlib import Path
from rdkit import Chem
from rdkit.Chem import Descriptors,rdMolDescriptors
from rdkit.Chem.MolStandardize import rdMolStandardize as S
from collections import Counter
from generate_t06 import regenerate
ROOT=Path(__file__).resolve().parents[3]
def mol(s):
    m=Chem.MolFromSmiles(s); assert m is not None; return m
def counts(m):
    return Counter(a.GetSymbol() for a in Chem.AddHs(m).GetAtoms())
class T06(unittest.TestCase):
    def test_source(self):
        d={r["name"]:r for r in json.loads((ROOT/"practicuum/shared/data/compounds.json").read_text(encoding="utf-8"))}
        a,l,w=[mol(s) for s in (d["atorvastatin"]["smiles"],d["atorvastatin_lactone"]["smiles"],"O")]
        self.assertEqual([rdMolDescriptors.CalcMolFormula(x) for x in (a,l,w)],["C33H35FN2O5","C33H33FN2O4","H2O"])
        self.assertEqual([x.GetRingInfo().NumRings() for x in (a,l)],[4,5])
        self.assertEqual([x.GetNumHeavyAtoms() for x in (a,l)],[41,40])
        self.assertEqual(counts(a),counts(l)+counts(w))
        self.assertTrue(math.isclose(Descriptors.MolWt(a),Descriptors.MolWt(l)+Descriptors.MolWt(w),rel_tol=0,abs_tol=1e-8))
        u=S.Uncharger().uncharge(l)
        self.assertEqual(Chem.MolToSmiles(u),Chem.MolToSmiles(l))
        self.assertNotEqual(Chem.MolToSmiles(u),Chem.MolToSmiles(a))
        self.assertTrue(any(len(r)==6 and sum(l.GetAtomWithIdx(i).GetSymbol()=="O" for i in r)==1 for r in l.GetRingInfo().AtomRings()))
    def test_transfer(self):
        for a,l in [("O=C(O)CCCCO","O=C1CCCCO1"),("O=C(O)CCCO","O=C1CCCO1")]:
            self.assertEqual(counts(mol(a)),counts(mol(l))+counts(mol("O")))
            self.assertAlmostEqual(Descriptors.MolWt(mol(a))-Descriptors.MolWt(mol(l)),18.015,places=8)
    def test_embedded(self):
        _,_,_,fresh,old=regenerate()
        self.assertEqual(fresh,old)
if __name__=="__main__": unittest.main()
