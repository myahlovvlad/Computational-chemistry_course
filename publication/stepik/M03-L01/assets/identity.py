from rdkit import Chem, rdBase

def parse_molecule(smiles):
    if not isinstance(smiles, str):
        raise ValueError('INVALID_INPUT_TYPE')
    if not smiles.strip():
        raise ValueError('EMPTY_INPUT')
    params = Chem.SmilesParserParams()
    params.parseName = False
    params.allowCXSMILES = False
    mol = Chem.MolFromSmiles(smiles, params)
    if mol is None:
        raise ValueError('PARSE_FAILED')
    if mol.GetNumAtoms() == 0:
        raise ValueError('EMPTY_GRAPH')
    return mol

def register(records):
    rows = []
    for record in records:
        raw = record['smiles']
        row = dict(record_id=record['id'], raw_smiles=raw, status='REJECTED', num_atoms=None, num_bonds=None, canonical_smiles=None, group_id=None, reason=None, rdkit_version=rdBase.rdkitVersion)
        try:
            mol = parse_molecule(raw)
            c = Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True)
            row.update(status='PARSED_NONEMPTY', num_atoms=mol.GetNumAtoms(), num_bonds=mol.GetNumBonds(), canonical_smiles=c, group_id=c)
        except ValueError as error:
            row['reason'] = str(error)
        rows.append(row)
    return rows
