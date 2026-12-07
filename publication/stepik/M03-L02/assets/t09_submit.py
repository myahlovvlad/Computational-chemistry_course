"""Technical review submission, not automatic scientific acceptance."""
import json,csv,io
from pathlib import Path
from jsonschema import Draft202012Validator
from extract_statin_table import extract,source_sha,SOURCE
def submit(review,calculation,dossier,schema_path,source=SOURCE):
    if review is None or not isinstance(calculation,str) or not calculation.strip(): return {"status":"NOT_RUN"}
    if not Draft202012Validator(json.loads(Path(schema_path).read_text(encoding="utf-8"))).is_valid(review): return {"status":"REVIEW_REQUIRED","technical_complete":False,"reason":"schema"}
    if review["source_sha256"]!=source_sha(source): return {"status":"REVIEW_REQUIRED","technical_complete":False,"reason":"hash"}
    lookup={r["id"]:r for r in extract(source)}
    ids=[e["id"] for e in review["evidence"]]
    if len(set(ids))!=len(ids) or any(e["id"] not in lookup or e["value"]!=lookup[e["id"]]["value"] for e in review["evidence"]): return {"status":"REVIEW_REQUIRED","technical_complete":False,"reason":"source mismatch"}
    if not {"2","4.5"}.issubset({lookup[i]["pH"] for i in ids if lookup[i]["start_form"]=="Ring-opened" and lookup[i]["value"] is not None}): return {"status":"REVIEW_REQUIRED","technical_complete":False,"reason":"independent case missing"}
    endpoint_sets=[{lookup[i]["parameter"] for i in ids if lookup[i]["start_form"]=="Ring-opened" and lookup[i]["pH"]==ph and lookup[i]["value"] is not None} for ph in ("2","4.5")]
    if not endpoint_sets[0].intersection(endpoint_sets[1]): return {"status":"REVIEW_REQUIRED","technical_complete":False,"reason":"no comparable endpoint"}
    folder=Path(dossier)/"article_reviews"
    stream=io.StringIO();selected=[lookup[i] for i in ids]
    writer=csv.DictWriter(stream,fieldnames=list(selected[0]),lineterminator="\n");writer.writeheader();writer.writerows(selected)
    report="# M03 — мини-рецензия\n\n"+"\n\n".join("## "+key+"\n"+str(value) for key,value in review.items())+"\n"
    files={folder/"M03.md":report,folder/"M03_evidence.csv":stream.getvalue(),folder/"M03_calculation.py":calculation.rstrip()+"\n"}
    if any(p.exists() and p.read_text(encoding="utf-8")!=v for p,v in files.items()): return {"status":"REVIEW_REQUIRED","technical_complete":False,"reason":"version conflict"}
    folder.mkdir(parents=True,exist_ok=True)
    for p,v in files.items():
        if not p.exists(): p.write_text(v,encoding="utf-8")
    target=Path(dossier)/"02_forms_and_descriptors.md"
    addition="\n\n## M03-L02 T09 — изменение решения\n"+review["dossier_change"]+"\nИсточник: "+review["doi"]+"; article_reviews/M03.md\n"
    old=target.read_text(encoding="utf-8") if target.exists() else ""
    if addition not in old:
        with target.open("a",encoding="utf-8") as stream: stream.write(addition)
    return {"status":"REVIEW_REQUIRED","technical_complete":True,"scientific_review":"NOT_RUN"}
