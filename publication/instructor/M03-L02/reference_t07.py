# -*- coding: utf-8 -*-
# Run from repository root; COURSE_WORK_DIR may isolate outputs.
from pathlib import Path
import sys, math, json
from rdkit import Chem, rdBase
from rdkit.Chem import Descriptors, rdMolDescriptors, Draw
from IPython.display import display
ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / 'programm/course.json').is_file())
sys.path.insert(0, str(ROOT / 'practicuum/shared'))
from course_support import compound, workspace, write_json
OUT = workspace('M03-L02', 'case')

rows = []
molecules = []
for name in ['theophylline', 'theobromine']:
    record = compound(name)
    molecule = Chem.MolFromSmiles(record['smiles'])
    if molecule is None:
        raise ValueError('Не удалось разобрать: ' + name)
    molecules.append(molecule)
    rows.append({'name': name, 'cid': record['cid'], 'source': record['source_url'], 'source_sha256': record['source_sha256'], 'source_smiles': record['smiles'], 'formula': rdMolDescriptors.CalcMolFormula(molecule), 'MW_g_mol': Descriptors.MolWt(molecule), 'canonical_smiles': Chem.MolToSmiles(molecule, isomericSmiles=True)})
display(rows)

comparison = {'same_formula': rows[0]['formula'] == rows[1]['formula'], 'same_mass': math.isclose(rows[0]['MW_g_mol'], rows[1]['MW_g_mol'], rel_tol=0, abs_tol=1e-9), 'same_canonical_graph': rows[0]['canonical_smiles'] == rows[1]['canonical_smiles']}
display(comparison)
display(Draw.MolsToGridImage(molecules, legends=[row['name'] for row in rows], subImgSize=(330, 250)))
assert comparison == {'same_formula': True, 'same_mass': True, 'same_canonical_graph': False}

passport = {'lesson_id': 'M03-L02', 'experiment_id': 'A', 'rows': rows, 'comparison': comparison, 'rdkit': rdBase.rdkitVersion, 'comparison_parameters': {'isomericSmiles': True, 'mass_rel_tol': 0, 'mass_abs_tol_g_mol': 1e-9}, 'decision': 'Не объединять конституционные изомеры по формуле или массе.', 'next_check': 'Выбрать аналитический метод, способный различать изомеры, и сравнить образец со стандартами.'}
path = OUT / 'isomer_comparison.json'
write_json(path, passport)
with path.open(encoding='utf-8') as file:
    restored = json.load(file)
assert restored == passport
print(path)
