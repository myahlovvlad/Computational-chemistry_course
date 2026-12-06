from rdkit import Chem, rdBase
from rdkit.Chem import Descriptors
MAIN=['CCO','OCC','COC','C[C@H](O)C(=O)O','C[C@@H](O)C(=O)O','CC(O)C(=O)O','[13CH3]CO','C1CC','',None]
TRANSFER=['CC(=O)O','OC(=O)C','COC=O','F/C=C/F',r'F/C=C\F','FC=CF','C1CCC']
def flawed(values):
    unique={}
    for s in values:
        try:
            m=Chem.MolFromSmiles(s)
            unique[round(Descriptors.MolWt(m),1)]=Chem.MolToSmiles(m,canonical=True,isomericSmiles=False)
        except Exception:
            pass
    return unique
def register(values):
    rows=[]
    for i,s in enumerate(values,1):
        r=dict(id=i,raw_smiles=s,status='REJECTED',reason=None,mass=None,iso=None,non=None,rdkit=rdBase.rdkitVersion)
        if not isinstance(s,str): r['reason']='INVALID_INPUT_TYPE'
        elif not s.strip(): r['reason']='EMPTY_INPUT'
        else:
            p=Chem.SmilesParserParams();p.parseName=False;p.allowCXSMILES=False
            m=Chem.MolFromSmiles(s,p)
            if m is None: r['reason']='PARSE_FAILED'
            elif not m.GetNumAtoms(): r['reason']='EMPTY_GRAPH'
            else: r.update(status='PARSED_NONEMPTY',mass=round(Descriptors.MolWt(m),1),iso=Chem.MolToSmiles(m,canonical=True,isomericSmiles=True),non=Chem.MolToSmiles(m,canonical=True,isomericSmiles=False))
        rows.append(r)
    return rows
def groups(rows,key):
    out={}
    for r in rows:
        if r['status']=='PARSED_NONEMPTY':out.setdefault(r[key],[]).append(r['id'])
    return out
