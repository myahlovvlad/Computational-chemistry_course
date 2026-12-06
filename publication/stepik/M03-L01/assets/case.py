from rdkit import Chem, rdBase
from rdkit.Chem import Descriptors, rdMolDescriptors
import math

def parse(s):
    p = Chem.SmilesParserParams()
    p.parseName = False
    p.allowCXSMILES = False
    m = Chem.MolFromSmiles(s, p)
    if m is None or m.GetNumAtoms() == 0:
        raise ValueError('PARSE_FAILED')
    return m

def describe(m):
    return dict(formula=rdMolDescriptors.CalcMolFormula(m), molecular_weight_g_mol=Descriptors.MolWt(m), heavy_atoms=m.GetNumHeavyAtoms(), atoms_with_explicit_H=Chem.AddHs(m).GetNumAtoms(), double_bond_stereo=[dict(atom_indices=[b.GetBeginAtomIdx(),b.GetEndAtomIdx()],stereo=str(b.GetStereo())) for b in m.GetBonds() if b.GetBondType()==Chem.BondType.DOUBLE and b.GetStereo()!=Chem.BondStereo.STEREONONE], rdkit=rdBase.rdkitVersion)

def build_passport(record):
    mol = parse(record['smiles'])
    before = describe(mol)
    before['cid'] = record['cid']
    iso = Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True)
    noniso = Chem.MolToSmiles(mol, canonical=True, isomericSmiles=False)
    control = describe(parse(iso))
    simplified = parse(noniso)
    after = describe(simplified)
    comparison = dict(same_formula=before['formula']==after['formula'], same_mass=math.isclose(before['molecular_weight_g_mol'],after['molecular_weight_g_mol'],rel_tol=0.0,abs_tol=1e-9), same_isomeric=Chem.MolToSmiles(simplified,canonical=True,isomericSmiles=True)==iso, control_roundtrip=Chem.MolToSmiles(parse(iso),canonical=True,isomericSmiles=True)==iso, original_unchanged=Chem.MolToSmiles(mol,canonical=True,isomericSmiles=True)==iso)
    return dict(source=record,computed=before,canonical_isomeric=iso,connectivity_only=noniso,representations=dict(canonical_isomeric=iso,canonical_nonisomeric=noniso),comparison=comparison,control_computed=control,simplified_computed=after,environment=dict(rdkit=rdBase.rdkitVersion,canonical=True,isomericSmiles=[True,False],mass_abs_tolerance=1e-9,mass_rel_tolerance=0.0,parseName=False,allowCXSMILES=False),conclusion='Масса и формула не доказывают сохранение всей стереохимии',next_check='Уточнить соответствие экспериментального образца выбранной конфигурации',sample_identity_experiment='NOT_RUN')
