import unittest
from rdkit import Chem, rdBase
from identity import parse_molecule
from stereo import stereo_profile, register_stereo

class StereoTests(unittest.TestCase):
    def test_centers(self):
        for s, expected in [('C[C@H](O)C(=O)O',[(1,'S')]),('C[C@@H](O)C(=O)O',[(1,'R')]),('CC(O)C(=O)O',[(1,'?')]),('O[C@H](C)C(=O)O',[(1,'R')]),('C[C@H](O)C',[]),('CCO',[]),('C[C@H](Cl)Br',[(1,'R')]),('C[C@@H](Cl)Br',[(1,'S')]),('CC(Cl)Br',[(1,'?')])]:
            self.assertEqual(stereo_profile(parse_molecule(s))['tetrahedral_centers'],expected)
    def test_bonds(self):
        for s, expected in [('F/C=C/F','STEREOTRANS'),(r'F/C=C\F','STEREOCIS'),('FC=CF','STEREONONE'),('C=C','STEREONONE')]:
            self.assertEqual(stereo_profile(parse_molecule(s))['double_bonds'],[{'bond_index':1 if s!='C=C' else 0,'stereo':expected}])
    def test_isotope(self):
        m=parse_molecule('[13CH3]CO')
        self.assertEqual(Chem.MolToSmiles(m,isomericSmiles=False),'CCO')
        self.assertEqual(Chem.MolToSmiles(m,isomericSmiles=True),'[13CH3]CO')
        self.assertEqual(m.GetAtomWithIdx(0).GetIsotope(),13)
    def test_nonmutation(self):
        m=parse_molecule('C[C@H](O)C(=O)O')
        before=Chem.MolToSmiles(m,isomericSmiles=True)
        self.assertEqual(Chem.MolToSmiles(m,isomericSmiles=False),'CC(O)C(=O)O')
        self.assertEqual(Chem.MolToSmiles(m,isomericSmiles=True),before)
    def test_groups(self):
        for values,expected in [(['C[C@H](O)C(=O)O','C[C@@H](O)C(=O)O','CC(O)C(=O)O','O[C@H](C)C(=O)O','CCO'],(5,4,2,1)),(['C[C@H](O)C(=O)O','C[C@@H](O)C(=O)O','CC(O)C(=O)O','O[C@H](C)C(=O)O','F/C=C/F',r'F/C=C\F','FC=CF','CC(C)O','C1CC'],(8,7,3,1)),(['C[C@H](Cl)Br','C[C@@H](Cl)Br','CC(Cl)Br','[13CH3]CO','CCO','C1CC'],(5,5,2,1))]:
            records=[dict(id=str(i),smiles=s) for i,s in enumerate(values)]
            rows=register_stereo(records)
            self.assertEqual([r['record_id'] for r in rows],[r['id'] for r in records])
            self.assertEqual([r['raw_smiles'] for r in rows],values)
            accepted=[r for r in rows if r['status']=='PARSED_NONEMPTY']
            self.assertEqual((len(accepted),len({r['canonical_isomeric'] for r in accepted}),len({r['canonical_nonisomeric'] for r in accepted}),sum(any(c[1]=='?' for c in r['tetrahedral_centers']) for r in accepted)),expected)
            for r in rows:
                self.assertEqual(r['rdkit_version'],rdBase.rdkitVersion)
                if r['status']=='REJECTED':
                    self.assertEqual(r['reason'],'PARSE_FAILED')
                    self.assertTrue(all(r[k] is None for k in ['canonical_isomeric','canonical_nonisomeric','tetrahedral_centers','double_bonds']))
    def test_rejected_inputs(self):
        rows=register_stereo([dict(id=str(i),smiles=s) for i,s in enumerate([None,42,'','   ','C1CC'])])
        self.assertEqual([r['reason'] for r in rows],['INVALID_INPUT_TYPE','INVALID_INPUT_TYPE','EMPTY_INPUT','EMPTY_INPUT','PARSE_FAILED'])

if __name__=='__main__':
    print(rdBase.rdkitVersion)
    unittest.main()
