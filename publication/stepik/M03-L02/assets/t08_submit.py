"""Technical submission only; no automatic scientific grade."""
import json
from pathlib import Path
from jsonschema import Draft202012Validator

FILES = {"form_registry":"form_registry.json","normalization_decision":"normalization_decision.json","form_map":"form_map.json","stoichiometric_check":"stoichiometric_check.json","laboratory_request":"laboratory_request.md","research_conclusion":"research_conclusion.md"}
def submit(bundle, out, dossier, schema_path):
    if not isinstance(bundle,dict) or any(bundle.get(key) is None for key in FILES):
        return {"status":"NOT_RUN","reason":"Incomplete learner work"}
    schema=json.loads(Path(schema_path).read_text(encoding="utf-8"))
    validator=Draft202012Validator(schema)
    errors=list(validator.iter_errors(bundle))
    if errors:
        return {"status":"REVIEW_REQUIRED","technical_complete":False,"errors":[e.message for e in errors]}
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
