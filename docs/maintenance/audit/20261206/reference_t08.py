from rdkit import Chem, rdBase
from rdkit.Chem import Descriptors, rdMolDescriptors
from itertools import combinations
import math

def describe(smiles):
    mol=Chem.MolFromSmiles(smiles)
    if mol is None or not mol.GetNumAtoms(): raise ValueError('PARSE_FAILED')
    return dict(formula=rdMolDescriptors.CalcMolFormula(mol),mass=Descriptors.MolWt(mol),heavy=mol.GetNumHeavyAtoms(),atoms=Chem.AddHs(mol).GetNumAtoms(),centers=[list(c) for c in Chem.FindMolChiralCenters(mol,includeUnassigned=True,useLegacyImplementation=False)],iso=Chem.MolToSmiles(mol,canonical=True,isomericSmiles=True),noniso=Chem.MolToSmiles(mol,canonical=True,isomericSmiles=False))

def reference(record):
    raw=describe(record['smiles']); control=describe(raw['iso']); simplified=describe(raw['noniso'])
    return dict(source=record,rdkit=rdBase.rdkitVersion,original=raw,control=control,simplified=simplified,same_formula=control['formula']==simplified['formula'],same_mass=math.isclose(control['mass'],simplified['mass'],rel_tol=0,abs_tol=1e-9),same_connectivity=control['noniso']==simplified['noniso'],same_isomeric=control['iso']==simplified['iso'],sample_identity_experiment='NOT_RUN',explanation_review='NOT_RUN')

def transfer():
    records=['C[C@H](O)F','F[C@@H](O)C','F[C@H](O)C','CC(O)F']
    rows=[describe(s) for s in records]
    return rows,[dict(pair=[i+1,j+1],same_mass=math.isclose(rows[i]['mass'],rows[j]['mass'],rel_tol=0,abs_tol=1e-9),same_connectivity=rows[i]['noniso']==rows[j]['noniso'],same_isomeric=rows[i]['iso']==rows[j]['iso']) for i,j in combinations(range(4),2)]
