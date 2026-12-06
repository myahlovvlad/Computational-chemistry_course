import unittest,json
from review_t09 import *
class ReviewTests(unittest.TestCase):
    def test_flawed(self): self.assertEqual(flawed(MAIN),{46.1:'COC',90.1:'CC(O)C(=O)O',47.1:'CCO',0.0:''})
    def test_preserve(self): self.assertEqual([r['raw_smiles'] for r in register(MAIN)],MAIN)
    def test_reject(self): self.assertEqual([r['reason'] for r in register(MAIN)[7:]],['PARSE_FAILED','EMPTY_INPUT','INVALID_INPUT_TYPE'])
    def test_groups(self):
        r=register(MAIN);self.assertEqual([len(groups(r,k)) for k in ['mass','non','iso']],[3,3,6]);self.assertNotEqual(list(groups(r,'mass').values()),list(groups(r,'non').values()))
    def test_transfer(self):
        r=register(TRANSFER);self.assertEqual([len(groups(r,k)) for k in ['mass','non','iso']],[2,3,5]);self.assertEqual(r[-1]['reason'],'PARSE_FAILED')
    def test_json(self): self.assertEqual(json.loads(json.dumps(register(MAIN))),register(MAIN))
if __name__=='__main__':unittest.main()
