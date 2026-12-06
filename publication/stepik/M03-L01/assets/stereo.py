from rdkit import Chem, rdBase
from identity import parse_molecule


def stereo_profile(mol):
    centers = Chem.FindMolChiralCenters(mol, includeUnassigned=True, useLegacyImplementation=False)
    double_bonds = []
    for bond in mol.GetBonds():
        if bond.GetBondType() == Chem.BondType.DOUBLE:
            double_bonds.append({'bond_index': bond.GetIdx(), 'stereo': str(bond.GetStereo())})
    return {'tetrahedral_centers': centers, 'double_bonds': double_bonds}


def register_stereo(records):
    rows = []
    for record in records:
        raw = record['smiles']
        row = dict(record_id=record['id'], raw_smiles=raw, status='REJECTED', canonical_isomeric=None, canonical_nonisomeric=None, tetrahedral_centers=None, double_bonds=None, reason=None, rdkit_version=rdBase.rdkitVersion)
        try:
            mol = parse_molecule(raw)
            row.update(status='PARSED_NONEMPTY', canonical_isomeric=Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True), canonical_nonisomeric=Chem.MolToSmiles(mol, canonical=True, isomericSmiles=False), **stereo_profile(mol))
        except ValueError as error:
            row['reason'] = str(error)
        rows.append(row)
    return rows
