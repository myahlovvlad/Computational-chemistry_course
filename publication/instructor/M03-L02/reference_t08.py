"""Teacher-only scientific reference, preserving the original course sources."""
from pathlib import Path
import sys, math
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"practicuum/shared"))
from course_support import compound
from rdkit import Chem,rdBase
from rdkit.Chem import Descriptors,rdMolDescriptors
from rdkit.Chem.MolStandardize import rdMolStandardize as S
def properties(m):
    return dict(formula=rdMolDescriptors.CalcMolFormula(m),MW_g_mol=Descriptors.MolWt(m),charge=Chem.GetFormalCharge(m),canonical_smiles=Chem.MolToSmiles(m,isomericSmiles=True))
def reference():
    acid,salt,lactone=[compound(n) for n in ("atorvastatin","atorvastatin_calcium","atorvastatin_lactone")]
    sm=Chem.MolFromSmiles(salt["smiles"])
    fragments=Chem.GetMolFrags(sm,asMols=True)
    anion=next(x for x in fragments if x.GetNumHeavyAtoms()>1 and Chem.GetFormalCharge(x)==-1)
    rows=[]
    for id,rec,s,derived in [("acid",acid,acid["smiles"],False),("anion",salt,Chem.MolToSmiles(anion),True),("salt",salt,salt["smiles"],False),("lactone",lactone,lactone["smiles"],False)]:
        mol=Chem.MolFromSmiles(s); assert mol is not None
        parts=[properties(x) for x in Chem.GetMolFrags(mol,asMols=True)]
        prop=properties(mol)
        assert sum(x["charge"] for x in parts)==prop["charge"]
        assert math.isclose(sum(x["MW_g_mol"] for x in parts),prop["MW_g_mol"],rel_tol=0,abs_tol=1e-8)
        rows.append(dict(id=id,source_cid=rec["cid"],source_url=rec["source_url"],source_sha256=rec["source_sha256"],source_smiles=rec["smiles"],provenance="derived_from_salt" if derived else "source_record",smiles=s,component_count=len(parts),fragments=parts,**prop))
    a,b,c,l=rows
    parent=Chem.MolToSmiles(S.Uncharger().uncharge(S.LargestFragmentChooser().choose(sm)))
    lu=Chem.MolToSmiles(S.Uncharger().uncharge(Chem.MolFromSmiles(lactone["smiles"])))
    assert parent==a["canonical_smiles"] and lu==l["canonical_smiles"] and lu!=parent
    assert [x["charge"] for x in c["fragments"]]==[-1,-1,2]
    assert math.isclose(a["MW_g_mol"]-l["MW_g_mol"],18.015,rel_tol=0,abs_tol=1e-8)
    nu=sum(x["canonical_smiles"]==b["canonical_smiles"] for x in c["fragments"])
    n=250/c["MW_g_mol"]
    def edge(fr,to,kind,eq,comp,q,graph,evidence): return {"from":fr,"to":to,"kind":kind,"equation":eq,"composition":comp,"charge":q,"graph":graph,"evidence":evidence}
    return dict(form_registry=dict(rdkit=rdBase.rdkitVersion,forms=rows),
      normalization_decision=dict(source_id="salt",rdkit=rdBase.rdkitVersion,operations=["LargestFragmentChooser.choose","Uncharger.uncharge"],parent_smiles=parent,lactone_uncharger_smiles=lu,lost_information=["counterion","stoichiometry","original_protonation"],policy="Сохранить исходник и производную отдельно; parent для заданной группировки.",limitations="Не устанавливает физическую форму."),
      form_map=dict(nodes=["acid","anion","salt","lactone","parent"],edges=[
        edge("acid","anion","acidbase","AH ⇌ A− + H+","−H в органической форме","0 = −1 + 1","Связность тяжёлых атомов сохраняется","pH и равновесие"),
        edge("salt","anion","composition","CaA2 ≡ 2A− . Ca2+","Полный состав сохранён","0 = −1 −1 +2","Три компонента","Гидратация и состав"),
        edge("acid","lactone","reaction","AH ⇌ L + H2O","Баланс H2O","0 = 0 + 0","Меняется связность","Идентификация продуктов и условия"),
        edge("salt","parent","data","CaA2 → A− → AH","Потери противоиона и кратности","0 → −1 → 0","Выделение и изменение меток","Версия и правила алгоритма")]),
      stoichiometric_check=dict(mass_mg=250,M_salt_g_mol=c["MW_g_mol"],M_acid_g_mol=a["MW_g_mol"],organic_components=nu,n_salt_mmol=n,n_org_mmol=nu*n,acid_equivalent_mg=nu*n*a["MW_g_mol"],assumption="ideal_anhydrous",real_sample_hydration="UNKNOWN",real_sample_purity="UNKNOWN",real_sample_identity="UNKNOWN"),
      laboratory_request="Подтвердить форму и содержание воды (подходящий валидированный метод, например Karl Fischer), чистоту и основу содержания по сертификату и анализу. Раздельно определить кислоту и лактон селективным хроматографическим методом со стандартами и контролем стабильности пробоподготовки. Сравнить временные ряды при заданных условиях; альтернативный исход — отсутствие обнаруживаемого изменения; пересмотреть гипотезу при несогласии с контролями. Не считать план выполненным.",
      research_conclusion="Цифровые формы различаются. Parent пригоден для заданной группировки, не для замены соли. Идеальная стехиометрия не устанавливает состав реальной пробы.")
if __name__=="__main__":
    import json
    print(json.dumps(reference(),ensure_ascii=False,indent=2))
