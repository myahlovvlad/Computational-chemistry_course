import math,unittest
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors,rdPartialCharges
from rdkit.Chem.MolStandardize import rdMolStandardize as S
class Extended(unittest.TestCase):
    def test_e01(self):
        a,b=map(Chem.MolFromSmiles,["CCCO","CC(O)C"])
        self.assertEqual(rdMolDescriptors.CalcMolFormula(a),rdMolDescriptors.CalcMolFormula(b))
        self.assertNotEqual(Chem.MolToSmiles(a),Chem.MolToSmiles(b))
    def test_e02(self):
        m=Chem.AddHs(Chem.MolFromSmiles("CO"));rdPartialCharges.ComputeGasteigerCharges(m)
        self.assertAlmostEqual(sum(float(a.GetProp("_GasteigerCharge")) for a in m.GetAtoms()),0,places=8)
    def test_e03(self):
        self.assertAlmostEqual(1/(1+10**(4.5-4.5)),0.5)
    def test_e04(self):
        a,b=map(Chem.MolFromSmiles,["CC(=O)[O-].[Na+]","CC(=O)[O-].[Na+].O"])
        self.assertEqual([len(Chem.GetMolFrags(x)) for x in (a,b)],[2,3])
        self.assertEqual([Chem.GetFormalCharge(x) for x in (a,b)],[0,0])
    def test_e05(self):
        for s,q in [("CC(=O)[O-].[Na+]",0),("C[N+](C)(C)C",1)]:
            m=Chem.MolFromSmiles(s);before=Chem.MolToSmiles(m)
            self.assertEqual(Chem.GetFormalCharge(S.Uncharger().uncharge(S.FragmentParent(S.Cleanup(m)))),q)
            self.assertEqual(Chem.MolToSmiles(m),before)
    def test_e06(self):
        self.assertAlmostEqual(250*2*558.650/(1155.362+3*18.015),230.96029707120925)
    def test_e07(self):
        m=Chem.MolFromSmiles("O=C1CCCCO1");rw=Chem.RWMol(m)
        rw.RemoveBond(1,6);o=rw.AddAtom(Chem.Atom("O"));rw.AddBond(1,o,Chem.BondType.SINGLE)
        product=rw.GetMol();Chem.SanitizeMol(product)
        self.assertEqual(Chem.MolToSmiles(product),"O=C(O)CCCCO")
        self.assertEqual(rdMolDescriptors.CalcMolFormula(product),"C5H10O3")
        self.assertEqual(Chem.MolToSmiles(m),"O=C1CCCCO1")
    def test_e08(self):
        self.assertAlmostEqual(.1/.12*(1-math.exp(-.12*10)),.5823381567398317)
if __name__=="__main__": unittest.main()
