import unittest,json
from reference_t08 import reference,transfer,describe
RECORD={'cid':60823,'name':'atorvastatin','smiles':'CC(C)C1=C(C(=C(N1CC[C@H](C[C@H](CC(=O)O)O)O)C2=CC=C(C=C2)F)C3=CC=CC=C3)C(=O)NC4=CC=CC=C4'}
class TestT08(unittest.TestCase):
    def test_composition(self):
        r=reference(RECORD)['original']; self.assertEqual((r['formula'],r['heavy'],r['atoms']),('C33H35FN2O5',41,76)); self.assertAlmostEqual(r['mass'],558.65,places=6)
    def test_centers(self):
        r=reference(RECORD); self.assertEqual([c[1] for c in r['original']['centers']],['R','R']); self.assertEqual([c[1] for c in r['control']['centers']],['R','R']); self.assertEqual([c[1] for c in r['simplified']['centers']],['?','?'])
    def test_roundtrip(self):
        r=reference(RECORD); self.assertTrue(r['same_formula'] and r['same_mass'] and r['same_connectivity']); self.assertFalse(r['same_isomeric']); self.assertEqual(r['original']['iso'],r['control']['iso'])
    def test_transfer(self):
        rows,pairs=transfer(); self.assertEqual([r['centers'][0][1] for r in rows],['R','R','S','?']); self.assertEqual([p['pair'] for p in pairs if p['same_isomeric']],[[1,2]]); self.assertTrue(all(p['same_mass'] and p['same_connectivity'] for p in pairs))
    def test_json(self):
        r=reference(RECORD); self.assertEqual(json.loads(json.dumps(r)),r); self.assertEqual(r['source'],RECORD); self.assertEqual(r['sample_identity_experiment'],'NOT_RUN')
    def test_reject(self):
        for s in ['', 'C1CC']:
            with self.assertRaises(ValueError): describe(s)
if __name__=='__main__':unittest.main()
