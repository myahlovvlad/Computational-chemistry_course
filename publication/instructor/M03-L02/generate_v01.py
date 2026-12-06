"""Regenerate embedded RDKit drawing data in V01.html from the course dataset."""
import json
import re
from pathlib import Path
from collections import defaultdict
from xml.etree import ElementTree as ET
from rdkit import Chem, rdBase
from rdkit.Chem import Draw, rdDepictor, Descriptors, rdMolDescriptors

NAMES = ('theophylline','theobromine')
MAPS = ({1:6,3:1,7:10,9:12},{1:8,3:11,7:1,9:3})
SMILES = ('CN1C2=C(C(=O)N(C1=O)C)NC=N2','CN1C=NC2=C1C(=O)NC(=O)N2C')
def generate(records):
    ms=[]; rows=[]
    for i,name in enumerate(NAMES):
        rec=next(r for r in records if r['name']==name)
        assert rec['smiles']==SMILES[i], 'Source changed; revalidate atom numbering'
        m=Chem.MolFromSmiles(rec['smiles']); assert m is not None
        ms.append(m)
    rdDepictor.Compute2DCoords(ms[0])
    rdDepictor.GenerateDepictionMatching2DStructure(ms[1],ms[0],[(a,b) for a,b in zip([6,7,8,1,2,3,4,5,10,11,12],[8,9,10,11,4,5,6,7,1,2,3])])
    for i,m in enumerate(ms):
        rec=next(r for r in records if r['name']==NAMES[i]); mp=MAPS[i]
        assert all(m.GetAtomWithIdx(a).GetAtomicNum()==7 for a in mp.values())
        methyl=[a.GetIdx() for a in m.GetAtoms() if a.GetAtomicNum()==6 and a.GetTotalNumHs()==3 and any(n.GetAtomicNum()==7 for n in a.GetNeighbors())]
        sites=[p for p,a in mp.items() if any(n.GetIdx() in methyl for n in m.GetAtomWithIdx(a).GetNeighbors())]
        assert sites==([1,3] if i==0 else [3,7])
        d=Draw.MolDraw2DSVG(320,220,-1,-1,True); o=d.drawOptions(); o.clearBackground=False; o.fixedBondLength=40; d.DrawMolecule(m); d.FinishDrawing()
        root=ET.fromstring(d.GetDrawingText()); paths=defaultdict(list); labels=[]
        for e in root:
            tag=e.tag.split('}')[-1]; st=dict(p.split(':',1) for p in e.get('style','').split(';') if ':' in p)
            if tag=='path': paths[st['stroke']].append(e.get('d').strip())
            elif tag=='text': labels.append([float(e.get('x')),float(e.get('y')),int(st['font-size'].replace('px','')),st['fill'],e.text])
            else: raise AssertionError(tag)
        xy=lambda a:[round(d.GetDrawCoords(a).x,1),round(d.GetDrawCoords(a).y,1)]
        rows.append(dict(name=NAMES[i],cid=rec['cid'],smiles=rec['smiles'],canonical=Chem.MolToSmiles(m),formula=rdMolDescriptors.CalcMolFormula(m),mw=round(Descriptors.MolWt(m),6),heavy=m.GetNumHeavyAtoms(),sites=sites,paths={k:' '.join(v) for k,v in paths.items()},labels=labels,methyl=[xy(a) for a in methyl],nitrogens=[[p,*xy(a)] for p,a in mp.items()]))
    assert rows[0]['formula']==rows[1]['formula']=='C7H8N4O2'
    assert abs(rows[0]['mw']-rows[1]['mw'])<1e-9 and rows[0]['canonical']!=rows[1]['canonical']
    return {'rdkit':rdBase.rdkitVersion,'rows':rows}

if __name__=='__main__':
    import argparse
    root=Path(__file__).resolve().parents[3]
    p=argparse.ArgumentParser()
    p.add_argument('--dataset',type=Path,default=root/'practicuum/shared/data/compounds.json')
    p.add_argument('--html',type=Path,default=root/'publication/stepik/M03-L02/assets/V01.html')
    p.add_argument('--check',action='store_true')
    a=p.parse_args()
    records=json.loads(a.dataset.read_text(encoding='utf-8'))
    data=generate(records)
    html=a.html.read_text(encoding='utf-8')
    pattern=r'(<script id="data" type="application/json">)(.*?)(</script>)'
    matches=list(re.finditer(pattern,html,re.S)); assert len(matches)==1
    if a.check:
        assert json.loads(matches[0].group(2))==data, 'Embedded drawing differs; use pinned RDKit 2025.09.4'
    else:
        a.html.write_text(re.sub(pattern,lambda m:m.group(1)+json.dumps(data,ensure_ascii=False,separators=(',',':'))+m.group(3),html,flags=re.S),encoding='utf-8')
    print('V01: RDKit graph and drawing checks PASS',rdBase.rdkitVersion)
