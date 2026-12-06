import unittest,json
from pathlib import Path
from case import build_passport
from rdkit import Chem
from rdkit.Chem import Descriptors
ROOT=next(p for p in Path(__file__).resolve().parents if (p/'programm/course.json').is_file())
record=next(r for r in json.loads((ROOT/'practicuum/shared/data/compounds.json').read_text(encoding='utf-8')) if r['name']=='istradefylline')
class CaseTests(unittest.TestCase):
    def test_legacy(self):
        p=build_passport(record)
        self.assertTrue({'source','computed','canonical_isomeric','connectivity_only','conclusion','next_check'} <= p.keys())
        self.assertEqual(p['source'],record)
        self.assertEqual(p['computed']['cid'],5311037)
        self.assertEqual(p['canonical_isomeric'],p['representations']['canonical_isomeric'])
        self.assertEqual(p['connectivity_only'],p['representations']['canonical_nonisomeric'])
    def test_composition(self):
        p=build_passport(record)['computed']
        self.assertEqual((p['formula'],p['heavy_atoms'],p['atoms_with_explicit_H']),('C20H24N4O4',28,52))
        self.assertAlmostEqual(p['molecular_weight_g_mol'],384.436,places=6)
    def test_roundtrip(self):
        p=build_passport(record)
        self.assertEqual(p['comparison'],dict(same_formula=True,same_mass=True,same_isomeric=False,control_roundtrip=True,original_unchanged=True))
        self.assertEqual(len(p['computed']['double_bond_stereo']),1)
        self.assertEqual(len(p['control_computed']['double_bond_stereo']),1)
        self.assertEqual(p['simplified_computed']['double_bond_stereo'],[])
    def test_json(self):
        p=build_passport(record)
        self.assertEqual(json.loads(json.dumps(p)),p)
    def test_isotope(self):
        m=Chem.MolFromSmiles('[13CH3]CO')
        n=Chem.MolFromSmiles(Chem.MolToSmiles(m,isomericSmiles=False))
        self.assertGreater(Descriptors.MolWt(m),Descriptors.MolWt(n))
if __name__=='__main__': unittest.main()
