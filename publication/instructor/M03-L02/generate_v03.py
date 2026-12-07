"""Reproduce V03 molecular depictions and properties from the course dataset."""
import json
import re
import math
from collections import defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET
from rdkit import Chem, rdBase
from rdkit.Chem import Draw, Descriptors, rdMolDescriptors

A = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
ROOT = Path(__file__).resolve().parents[3]
def xy(x,y):
    n=round(float(x))*256+round(float(y))
    assert 0 <= n < 262144
    return A[n>>12]+A[(n>>6)&63]+A[n&63]

def depiction(m):
    d=Draw.MolDraw2DSVG(360,220,-1,-1,True)
    d.drawOptions().clearBackground=False
    d.DrawMolecule(m); d.FinishDrawing()
    groups=defaultdict(list); labels=[]
    for el in ET.fromstring(d.GetDrawingText()):
        tag=el.tag.split('}')[-1]
        st=dict(x.split(':',1) for x in el.get('style','').split(';') if ':' in x)
        if tag=='path':
            p=el.get('d').strip()
            assert re.fullmatch(r'M\s+[-\d.]+,[-\d.]+(?:\s+L\s+[-\d.]+,[-\d.]+)+(?:\s+Z)?',p),p
            pts=re.findall(r'([-\d.]+),([-\d.]+)',p)
            groups[(st['stroke'],st['fill'],st['stroke-width'])].append(''.join(xy(*p) for p in pts)+('!' if p.endswith('Z') else ''))
        elif tag=='text':
            labels.append([round(float(el.get('x'))),round(float(el.get('y'))),int(st['font-size'].replace('px','')),st['fill'],el.text])
        else: raise ValueError(tag)
    return dict(p=[[*k,'|'.join(v)] for k,v in groups.items()],t=labels)

def generate(records):
    rec={r['name']:r for r in records}
    acid=rec['atorvastatin']['smiles']
    salt=rec['atorvastatin_calcium']['smiles']
    lactone=rec['atorvastatin_lactone']['smiles']
    a,b,ca=salt.split('.')
    assert Chem.MolToSmiles(Chem.MolFromSmiles(a))==Chem.MolToSmiles(Chem.MolFromSmiles(b))
    component_specs=[('acid','Свободная кислота',acid,True),('anion','Анион',a,True),('ca','Кальций',ca,False),('lactone','Лактон',lactone,True)]
    components={}; drawings={}; canonical={}
    for id,name,smiles,organic in component_specs:
        m=Chem.MolFromSmiles(smiles); assert m is not None
        components[id]=dict(name=name,smiles=smiles,formula=rdMolDescriptors.CalcMolFormula(m),mass=round(Descriptors.MolWt(m),3),q=Chem.GetFormalCharge(m),heavy=m.GetNumHeavyAtoms(),organic=organic)
        drawings[id]=depiction(m); canonical[id]=Chem.MolToSmiles(m)
    forms=[]
    for name,source,smiles,ids in [('Свободная кислота','CID 60823',acid,['acid']),('Анион','Производная из CID 60822',a,['anion']),('Кальциевая соль','CID 60822',salt,['anion','anion','ca']),('Лактон','CID 6483036',lactone,['lactone'])]:
        m=Chem.MolFromSmiles(smiles); assert m is not None
        fr=Chem.GetMolFrags(m,asMols=True)
        assert sorted(Chem.MolToSmiles(x) for x in fr)==sorted(canonical[id] for id in ids)
        assert sum(Chem.GetFormalCharge(x) for x in fr)==Chem.GetFormalCharge(m)
        assert math.isclose(sum(Descriptors.MolWt(x) for x in fr),Descriptors.MolWt(m),rel_tol=0,abs_tol=1e-8)
        assert sum(x.GetNumHeavyAtoms() for x in fr)==m.GetNumHeavyAtoms()
        forms.append(dict(name=name,source=source,smiles=smiles,formula=rdMolDescriptors.CalcMolFormula(m),mass=round(Descriptors.MolWt(m),3),q=Chem.GetFormalCharge(m),heavy=m.GetNumHeavyAtoms(),ids=ids))
    return dict(rdkit=rdBase.rdkitVersion,components=components,forms=forms,drawings=drawings)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('--dataset',type=Path,default=ROOT/'practicuum/shared/data/compounds.json')
    p.add_argument('--html',type=Path,default=ROOT/'publication/stepik/M03-L02/assets/V03.html')
    p.add_argument('--check',action='store_true')
    a=p.parse_args()
    result=generate(json.loads(a.dataset.read_text(encoding='utf-8')))
    html=a.html.read_text(encoding='utf-8')
    pattern=r'(<script id="data" type="application/json">)(.*?)(</script>)'
    matches=list(re.finditer(pattern,html,re.S)); assert len(matches)==1
    if a.check:
        assert json.loads(matches[0].group(2))==result, 'V03 embedded data differ'
    else:
        a.html.write_text(re.sub(pattern,lambda m:m.group(1)+json.dumps(result,ensure_ascii=False,separators=(',',':'))+m.group(3),html,flags=re.S),encoding='utf-8')
    print('V03 scientific and depiction checks PASS',rdBase.rdkitVersion)
