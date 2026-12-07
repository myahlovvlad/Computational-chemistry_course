"""Build separate offline Stepik learner/teacher packages without calling the API."""
import argparse, hashlib, json, math, re, shutil
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from nbconvert.filters import markdown2html
ROOT=Path(__file__).resolve().parents[1]
PUB=Path("publication/stepik/M03-L02")
INST=Path("publication/instructor/M03-L02")
def need(ok,label):
    if not ok: raise ValueError(label)
def resolve(root,path):
    p=(root/path).resolve();p.relative_to(root.resolve())
    need(p.is_file(),"missing "+str(path))
    return p
def load(root,path): return json.loads(resolve(root,path).read_text(encoding="utf-8"))
def dump(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def validate(root=ROOT):
    m=load(root,PUB/"manifest.json");p=load(root,PUB/"platform-map.json");keys=load(root,INST/"keys.json")
    all_steps=m["steps"]+m["extended"];by_id={s["id"]:s for s in all_steps}
    need(len(all_steps)==len(by_id)==44,"source count")
    need([s["position"] for s in m["steps"]]==list(range(1,37)),"main order")
    need(sum(s["minutes"] for s in m["steps"])==180 and sum(s["minutes"] for s in m["extended"])==45,"time")
    seen=[];settings=[]
    for l in p["lessons"]:
        need(1<=len(l["steps"])==l["step_count"]<=16,"Stepik limit")
        need(l["estimated_minutes"]==sum(s["minutes"] for s in l["steps"]),"lesson duration")
        for j,s in enumerate(l["steps"],1):
            sid=s["id"];orig=by_id[sid];seen.append(sid)
            need(s["position"]==j and s["file"]==(PUB/orig["file"]).as_posix(),"position/file "+sid)
            need(s["route"]==orig["route"]==l["route"],"route "+sid)
            need(s["type"]==orig["type"] and s["title"]==orig["title"],"type/title "+sid)
            need(s.get("assets",[])==[(PUB/a).as_posix() for a in orig.get("assets",[])],"assets "+sid)
            raw=resolve(root,Path(s["file"])).read_text(encoding="utf-8")
            need(bool(raw.strip()),"empty "+sid)
            for asset in s.get("assets",[]): resolve(root,Path(asset))
            if s["type"]=="choice_single":
                k=keys[sid.split("-")[0]][sid]
                need(k["correct_option_id"] in [x["id"] for x in s["options"]],"choice key "+sid)
                settings.append(dict(id=sid,kind="choice_single",options=s["options"],shuffle=s.get("shuffle",False),retry=s.get("retry",False),answer=k,role="diagnostic" if s.get("diagnostic") else "formative"))
            elif s["type"]=="numeric":
                k=keys[sid.split("-")[0]][sid]
                need(math.isfinite(k["correct_value"]) and math.isfinite(k["tolerance"]) and k["tolerance"]>=0,"numeric "+sid)
                settings.append(dict(id=sid,kind="numeric",retry=s.get("retry",False),answer=k,role="formative"))
            elif s["type"]=="open":
                block=keys[sid.split("-")[0]]
                role="diagnostic" if sid=="T01-S01" else "summative" if sid in ("T08-S06","T09-S03") else "formative"
                rubric=block["rubric"] if role=="summative" else block.get(sid,block.get("block_rubric",{}))
                settings.append(dict(id=sid,kind="manual",role=role,rubric=rubric,teacher_guide=(INST/(sid.split("-")[0]+".md")).as_posix()))
    need(seen==[s["id"] for s in all_steps],"44 ordered steps")
    need([l["step_count"] for l in p["lessons"]]==[11,11,14,8],"platform split")
    need(keys["T08"]["rubric"]["max_score"]==18 and keys["T09"]["rubric"]["max_score"]==12,"summative")
    for path in p["input_files"]: resolve(root,Path(path))
    return m,p,settings
def copy(root,folder,path):
    path=Path(path);target=folder/path;target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(resolve(root,path),target)
def archive(folder,path):
    with ZipFile(path,"x",ZIP_DEFLATED) as z:
        for file in sorted(folder.rglob("*")):
            if file.is_file(): z.write(file,file.relative_to(folder).as_posix())
def build(root,out):
    root=root.resolve();m,p,settings=validate(root)
    out=out.resolve();out.mkdir(parents=True,exist_ok=False)
    learner,teacher=out/"learner",out/"teacher";learner.mkdir();teacher.mkdir()
    rows=[]
    for l in p["lessons"]:
        for s in l["steps"]:
            rel=Path(s["file"]);copy(root,learner,rel)
            raw=resolve(root,rel).read_text(encoding="utf-8")
            # Native choice options are configured separately in Stepik. Keep original Markdown for offline use.
            if s["type"]=="choice_single": raw=re.sub(r"(?m)^- [A-D]\. .*\n?","",raw)
            rendered=learner/rel.with_suffix(".html")
            rendered.write_text(markdown2html(raw),encoding="utf-8")
            rows.append(dict(lesson=l["id"],route=l["route"],position=s["position"],id=s["id"],title=s["title"],kind=s["type"],file=rel.with_suffix(".html").as_posix(),assets=s.get("assets",[])))
    for file in sorted((root/PUB/"assets").iterdir()):
        if file.is_file(): copy(root,learner,file.relative_to(root))
    for name in ("TRAJECTORIES.md","DEPENDENCIES.md","SOURCE-LEDGER.md","orientation.md","requirements-publication.txt","competency-map.json","manifest.json"):
        copy(root,learner,PUB/name)
    for path in p["input_files"]: copy(root,learner,path)
    dump(learner/"steps.json",rows)
    (learner/"README.md").write_text("# M03-L02\nНачните с publication/stepik/M03-L02/TRAJECTORIES.md и DEPENDENCIES.md. Notebook запускайте из корня архива с отдельным окружением. HTML — локальные материалы. Для предыдущего identity_passport используйте свой файл M03-L01; он не включён.\n",encoding="utf-8")
    for file in sorted((root/INST).iterdir()):
        if file.is_file():copy(root,teacher,file.relative_to(root))
    for name in ("PUBLISHING.md","platform-map.json","audit.md"):
        copy(root,teacher,PUB/name)
    copy(root,teacher,Path("programm/ARTICLE_REVIEW_RUBRIC.md"))
    copy(root,teacher,Path("practicuum/modules/M03/lessons/L02/instructor/RUBRIC.md"))
    dump(teacher/"assessment-settings.json",settings)
    need(not any((learner/p).exists() for p in [INST/"keys.json",INST/"reference_t08.py",INST/"T07-isomer_comparison.reference.json"]),"answer leak")
    for folder in (learner,teacher):
        dump(folder/"files-sha256.json",{x.relative_to(folder).as_posix():sha(x) for x in sorted(folder.rglob("*")) if x.is_file()})
    archive(learner,out/"learner.zip");archive(teacher,out/"teacher.zip")
    report=dict(status="OFFLINE_MANUAL_RELEASE_CANDIDATE_BUILT",steps=len(rows),lessons=len(p["lessons"]),assessment_settings=len(settings),live="NOT_RUN",archive_sha256={n:sha(out/n) for n in ("learner.zip","teacher.zip")})
    dump(out/"build-report.json",report);return report
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,required=True);args=a.parse_args()
    print(json.dumps(build(ROOT,args.out),ensure_ascii=False,indent=2))
