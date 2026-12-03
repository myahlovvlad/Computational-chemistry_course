import unittest
from rdkit import Chem, rdBase
from identity import parse_molecule, register

class IdentityTests(unittest.TestCase):
    def test_graphs(self):
        for s,n,b,h in [('CCO',3,2,9),('CO',2,1,6),('C=C',2,1,6),('CCl',2,1,5),('CC(=O)O',4,3,8),('CC(C)CO',5,4,15),('C1CCC1',4,4,12)]:
            with self.subTest(s=s):
                m=parse_molecule(s)
                self.assertEqual((m.GetNumAtoms(),m.GetNumBonds(),Chem.AddHs(m).GetNumAtoms()),(n,b,h))
    def test_rejections(self):
        for s,reason in [(None,'INVALID_INPUT_TYPE'),(42,'INVALID_INPUT_TYPE'),('', 'EMPTY_INPUT'),('   ','EMPTY_INPUT'),('C1CC','PARSE_FAILED'),('C(C)(C)(C)(C)C','PARSE_FAILED'),('not_a_smiles','PARSE_FAILED'),('CCO ethanol','PARSE_FAILED')]:
            with self.subTest(s=s):
                with self.assertRaisesRegex(ValueError,'^'+reason+'$'): parse_molecule(s)
    def test_empty_library(self):
        self.assertEqual(Chem.MolFromSmiles('').GetNumAtoms(),0)
    def test_atom_bond(self):
        m=parse_molecule('CCO')
        self.assertEqual([(a.GetIdx(),a.GetSymbol(),a.GetDegree(),a.GetTotalNumHs()) for a in m.GetAtoms()],[(0,'C',1,3),(1,'C',2,2),(2,'O',1,1)])
        self.assertEqual([(b.GetBeginAtomIdx(),b.GetEndAtomIdx(),str(b.GetBondType())) for b in m.GetBonds()],[(0,1,'SINGLE'),(1,2,'SINGLE')])
    def test_equivalence(self):
        for a,b in [('CCO','OCC'),('CCO','C(C)O'),('CC(C)O','OC(C)C'),('CCCO','OCCC'),('CC(=O)O','OC(=O)C')]:
            self.assertEqual(Chem.MolToSmiles(parse_molecule(a)),Chem.MolToSmiles(parse_molecule(b)))
    def test_difference(self):
        for a,b in [('CCO','COC'),('CCCO','CC(C)O'),('CC(=O)O','COC=O'),('C[C@H](O)C(=O)O','C[C@@H](O)C(=O)O')]:
            self.assertNotEqual(Chem.MolToSmiles(parse_molecule(a)),Chem.MolToSmiles(parse_molecule(b)))
    def test_practica(self):
        for values,accepted,groups in [(['CCCO','CC(C)O','C1CCC1','C1CCC','',None],3,3),(['CC#N','O=C=O','C1CC','   ',42],2,2),(['CCO','OCC','COC','C(C)O','CC(C)O','OC(C)C','C1CC'],6,3),(['CCO','OCC','COC','CCCO','OCCC','CC(C)O','OC(C)C','C1CC1','C1CC',''],8,5),(['CC(=O)O','OC(=O)C','COC=O','C1CCC1','C1CCC',None],4,3)]:
            records=[dict(id=str(i),smiles=s) for i,s in enumerate(values)]
            rows=register(records)
            self.assertEqual([r['record_id'] for r in rows],[r['id'] for r in records])
            self.assertEqual([r['raw_smiles'] for r in rows],values)
            self.assertEqual(sum(r['status']=='PARSED_NONEMPTY' for r in rows),accepted)
            self.assertEqual(len({r['group_id'] for r in rows if r['group_id'] is not None}),groups)
            self.assertTrue(all(r['num_atoms'] is None and r['reason'] for r in rows if r['status']=='REJECTED'))
if __name__=='__main__':
    print(rdBase.rdkitVersion)
    unittest.main()
