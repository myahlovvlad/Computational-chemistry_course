"""Scientific regression for T04 and generated V03."""
import json
import math
import re
import unittest
from pathlib import Path
from rdkit import Chem
from rdkit.Chem import Descriptors
from generate_v03 import generate

ROOT=Path(__file__).resolve().parents[3]
class T04(unittest.TestCase):
    def test_acetate(self):
        m=Chem.MolFromSmiles("CC(=O)[O-].CC(=O)[O-].[Ca+2]")
        before=Chem.MolToSmiles(m)
        self.assertEqual(Chem.GetMolFrags(m),((0,1,2,3),(4,5,6,7),(8,)))
        fr=Chem.GetMolFrags(m,asMols=True)
        self.assertEqual([Chem.GetFormalCharge(x) for x in fr],[-1,-1,2])
        self.assertAlmostEqual(sum(Descriptors.MolWt(x) for x in fr),158.166,places=8)
        self.assertEqual(Chem.MolToSmiles(m),before)
    def test_v03(self):
        data=generate(json.loads((ROOT/'practicuum/shared/data/compounds.json').read_text(encoding='utf-8')))
        html=(ROOT/'publication/stepik/M03-L02/assets/V03.html').read_text(encoding='utf-8')
        embedded=json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',html,re.S).group(1))
        self.assertEqual(embedded,data)
        salt=data['forms'][2]
        self.assertEqual(salt['ids'],['anion','anion','ca'])
        self.assertEqual(salt['mass'],1155.362)
        c=data['components']
        self.assertEqual(c['anion']['q']+c['ca']['q'],1)
        self.assertTrue(math.isclose(c['anion']['mass']+c['ca']['mass'],597.72,abs_tol=1e-8))
if __name__=='__main__': unittest.main()
