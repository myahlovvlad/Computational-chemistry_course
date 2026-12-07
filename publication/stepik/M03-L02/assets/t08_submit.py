"""Technical submission only; no automatic scientific grade."""
import json
from pathlib import Path
from jsonschema import Draft202012Validator

FILES = {"form_registry":"form_registry.json","normalization_decision":"normalization_decision.json","form_map":"form_map.json","stoichiometric_check":"stoichiometric_check.json","laboratory_request":"laboratory_request.md","research_conclusion":"research_conclusion.md"}
def consistency(bundle):
    """Check objective source/graph/quantity consistency, never score scientific reasoning."""
    import math
    from collections import Counter
    from rdkit import Chem
    from rdkit.Chem import Descriptors, rdMolDescriptors
    from rdkit.Chem.MolStandardize import rdMolStandardize as S
    root=Path(__file__).resolve().parents[4]
    records={r["name"]:r for r in json.loads((root/"practicuum/shared/data/compounds.json").read_text(encoding="utf-8"))}
    source_names={"acid":"atorvastatin","anion":"atorvastatin_calcium","salt":"atorvastatin_calcium","lactone":"atorvastatin_lactone"}
    def require(ok,label):
        if not ok: raise ValueError(label)
    def near(a,b,tol=0.001):
        return math.isfinite(a) and math.isfinite(b) and math.isclose(a,b,rel_tol=0,abs_tol=tol)
    def mol(smiles):
        value=Chem.MolFromSmiles(smiles)
        require(value is not None,"invalid molecular graph")
        return value
    def canon(m):
        return Chem.MolToSmiles(m,isomericSmiles=True)
    def properties(row,m):
        require(row["canonical_smiles"]==canon(m),"canonical graph")
        require(row["formula"]==rdMolDescriptors.CalcMolFormula(m),"formula")
        require(row["charge"]==Chem.GetFormalCharge(m),"formal charge")
        require(near(row["MW_g_mol"],Descriptors.MolWt(m)),"molecular mass")
    rows=bundle["form_registry"]["forms"]
    require(Counter(row["id"] for row in rows)==Counter(source_names.keys()),"four distinct forms")
    forms={row["id"]:row for row in rows}
    for id,row in forms.items():
        rec=records[source_names[id]]
        require(all(row[key]==rec[src] for key,src in [("source_cid","cid"),("source_url","source_url"),("source_sha256","source_sha256"),("source_smiles","smiles")]),"source provenance")
        require(row["provenance"]==("derived_from_salt" if id=="anion" else "source_record"),"source derivation")
        source=mol(rec["smiles"]); current=mol(row["smiles"])
        if id=="anion":
            parts=Chem.GetMolFrags(source,asMols=True)
            require(any(canon(current)==canon(x) and Chem.GetFormalCharge(x)==-1 and x.GetNumHeavyAtoms()>1 for x in parts),"anion derivation")
        else: require(canon(source)==canon(current),"source graph")
        properties(row,current)
        fragments=Chem.GetMolFrags(current,asMols=True)
        require(row["component_count"]==len(fragments)==len(row["fragments"]),"component count")
        require(Counter(x["canonical_smiles"] for x in row["fragments"])==Counter(canon(x) for x in fragments),"fragment multiplicity")
        for frag in row["fragments"]: properties(frag,mol(frag["canonical_smiles"]))
        require(sum(x["charge"] for x in row["fragments"])==row["charge"],"fragment charge balance")
    norm=bundle["normalization_decision"]
    require(norm["rdkit"]==bundle["form_registry"]["rdkit"],"version mismatch")
    expected_parent=S.Uncharger().uncharge(S.LargestFragmentChooser().choose(mol(forms["salt"]["smiles"])))
    expected_lactone=S.Uncharger().uncharge(mol(forms["lactone"]["smiles"]))
    require(canon(mol(norm["parent_smiles"]))==canon(expected_parent) and canon(mol(norm["lactone_uncharger_smiles"]))==canon(expected_lactone) and canon(expected_parent)!=canon(expected_lactone),"normalization graph")
    edges=bundle["form_map"]["edges"]
    observed=Counter((e["kind"],frozenset((e["from"],e["to"]))) for e in edges if e["kind"]!="data")
    expected=Counter([("acidbase",frozenset(("acid","anion"))),("composition",frozenset(("salt","anion"))),("reaction",frozenset(("acid","lactone")))])
    require(observed==expected and [(e["from"],e["to"]) for e in edges if e["kind"]=="data"]==[("salt","parent")],"form map relationships")
    st=bundle["stoichiometric_check"]
    salt_mass=Descriptors.MolWt(mol(forms["salt"]["smiles"]));acid_mass=Descriptors.MolWt(mol(forms["acid"]["smiles"]))
    nu=sum(x["canonical_smiles"]==forms["anion"]["canonical_smiles"] for x in forms["salt"]["fragments"])
    n=st["mass_mg"]/salt_mass
    require(st["organic_components"]==nu and near(st["M_salt_g_mol"],salt_mass) and near(st["M_acid_g_mol"],acid_mass),"stoichiometric basis")
    require(near(st["n_salt_mmol"],n,0.000001) and near(st["n_org_mmol"],nu*n,0.000001) and near(st["acid_equivalent_mg"],nu*n*acid_mass,0.001),"stoichiometric calculation")

def submit(bundle, out, dossier, schema_path):
    if not isinstance(bundle,dict) or any(bundle.get(key) is None for key in FILES):
        return {"status":"NOT_RUN","reason":"Incomplete learner work"}
    schema=json.loads(Path(schema_path).read_text(encoding="utf-8"))
    validator=Draft202012Validator(schema)
    errors=list(validator.iter_errors(bundle))
    if errors:
        return {"status":"REVIEW_REQUIRED","technical_complete":False,"errors":[e.message for e in errors]}
    try:
        consistency(bundle)
    except (ValueError,TypeError,OverflowError) as error:
        return {"status":"REVIEW_REQUIRED","technical_complete":False,"reason":str(error)}
    out,dossier=Path(out),Path(dossier)
    payloads={out/name:(json.dumps(bundle[key],ensure_ascii=False,indent=2)+"\n" if name.endswith(".json") else bundle[key].strip()+"\n") for key,name in FILES.items()}
    conflicts=[str(path) for path,value in payloads.items() if path.exists() and path.read_text(encoding="utf-8")!=value]
    if conflicts:
        return {"status":"REVIEW_REQUIRED","technical_complete":False,"conflicts":conflicts}
    additions={
      dossier/"02_forms_and_descriptors.md":"\n\n## M03-L02 T08 — реестр и политика\n"+json.dumps({key:bundle[key] for key in ("form_registry","normalization_decision","form_map","stoichiometric_check")},ensure_ascii=False,indent=2)+"\n",
      dossier/"09_laboratory_verification.md":"\n\n## M03-L02 T08 — запрос проверки\n"+bundle["laboratory_request"].strip()+"\n"}
    for path,value in payloads.items():
        path.parent.mkdir(parents=True,exist_ok=True)
        if not path.exists(): path.write_text(value,encoding="utf-8")
    for path,addition in additions.items():
        path.parent.mkdir(parents=True,exist_ok=True)
        old=path.read_text(encoding="utf-8") if path.exists() else ""
        if addition not in old:
            with path.open("a",encoding="utf-8") as stream: stream.write(addition)
    return {"status":"REVIEW_REQUIRED","technical_complete":True,"scientific_review":"NOT_RUN","files":list(FILES.values())}
