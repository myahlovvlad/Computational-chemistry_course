"""Regenerate V04 data with the source dataset and pinned RDKit."""
import json, re, argparse
from pathlib import Path
from rdkit import Chem, rdBase
from rdkit.Chem import Descriptors, rdMolDescriptors
from rdkit.Chem.MolStandardize import rdMolStandardize as S
from generate_v03 import depiction
ROOT=Path(__file__).resolve().parents[3]
SOURCE_COMMIT="ef74e45f197d4acfe0aa03b071f5da7fa652686e"
def generate(records):
    rec={r["name"]:r for r in records}
    smiles=rec["atorvastatin_calcium"]["smiles"]
    salt=Chem.MolFromSmiles(smiles)
    acid=Chem.MolFromSmiles(rec["atorvastatin"]["smiles"])
    before=Chem.MolToSmiles(salt)
    fragment=S.LargestFragmentChooser().choose(salt)
    parent=S.Uncharger().uncharge(fragment)
    assert Chem.MolToSmiles(salt)==before
    assert Chem.MolToSmiles(parent)==Chem.MolToSmiles(acid)
    lost=["counterion","salt_stoichiometry","second_organic_component"]
    specs=[
      ("preserve_v1","Сохранить исходную соль",salt,["anion","anion","ca"],[],[]),
      ("largest_fragment_v1","Выбрать крупнейший фрагмент",fragment,["anion"],["LargestFragmentChooser.choose"],lost),
      ("organic_neutral_parent_v1","Выбрать фрагмент и нейтрализовать",parent,["acid"],["LargestFragmentChooser.choose","Uncharger.uncharge"],lost+["original_protonation"])]
    entries=[]
    for id,name,m,ids,ops,loss in specs:
        entries.append(dict(id=id,name=name,formula=rdMolDescriptors.CalcMolFormula(m),mass=round(Descriptors.MolWt(m),3),q=Chem.GetFormalCharge(m),ids=ids,canonical=Chem.MolToSmiles(m),operations=ops,lost=loss))
    assert [e["q"] for e in entries]==[0,-1,0]
    assert [len(Chem.GetMolFrags(x)) for x in (salt,fragment,parent)]==[3,1,1]
    drawings={id:depiction(m) for id,m in [("anion",fragment),("acid",parent),("ca",Chem.MolFromSmiles("[Ca+2]"))]}
    return dict(rdkit=rdBase.rdkitVersion,source_cid=60822,source_smiles=smiles,source_locator="practicuum/shared/data/compounds.json",source_commit=SOURCE_COMMIT,entries=entries,drawings=drawings,acid_canonical=Chem.MolToSmiles(acid))
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--check",action="store_true")
    a=p.parse_args()
    result=generate(json.loads((ROOT/"practicuum/shared/data/compounds.json").read_text(encoding="utf-8")))
    path=ROOT/"publication/stepik/M03-L02/assets/V04.html"
    html=path.read_text(encoding="utf-8")
    pattern=r'(<script id="data" type="application/json">)(.*?)(</script>)'
    match=re.search(pattern,html,re.S); assert match
    if a.check:
        assert json.loads(match.group(2))==result,"V04 embedded reference differs"
    else:
        path.write_text(re.sub(pattern,lambda m:m.group(1)+json.dumps(result,ensure_ascii=False,separators=(",",":"))+m.group(3),html,flags=re.S),encoding="utf-8")
    print("V04 RDKit PASS",rdBase.rdkitVersion)
