"""Offline M02-L02 manual release candidate. Never calls Stepik API."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import shutil
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
PUB = Path("publication/stepik/M02-L02")
AUDIT = Path("docs/maintenance/audit/20261130-stepik")
KEYS = AUDIT / "M02-L02-publication-answer-key.json"
KINDS = {"choice_single", "numeric", "matching", "sorting", "open"}

def need(ok, message):
    if not ok:
        raise ValueError(message)

def resolve(root, relative):
    p = (root / relative).resolve()
    p.relative_to(root.resolve())
    need(p.is_file(), "Missing: " + str(relative))
    return p

def load(root, relative):
    return json.loads(resolve(root, relative).read_text(encoding="utf-8"))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def validate(root=ROOT):
    root = root.resolve()
    source = load(root, PUB / "manifest.json")
    platform = load(root, PUB / "platform-map.json")
    keys = load(root, KEYS)["answers"]
    steps = source["steps"]
    originals = {s["id"]: s for s in steps}
    need(len(steps) == len(originals) == source["step_count"] == 154, "Source coverage")
    need([s["position"] for s in steps] == list(range(1,155)), "Source positions")
    need(len(keys) == 92 and set(keys) == {s["id"] for s in steps if s["type"] in KINDS}, "Key coverage")
    seen, counts, routes = set(), Counter(), {}
    for i, lesson in enumerate(platform["lessons"], 1):
        route = lesson["route"]
        need(route in ("core","extended"), "Route")
        need(lesson["position"] == i and 1 <= lesson["step_count"] == len(lesson["steps"]) <= 16, "Lesson limit")
        if route == "core":
            need(lesson["steps"][0]["type"] == "text", "Core starts with text")
        stat = routes.setdefault(route, dict(lessons=0,steps=0,keys=0,estimated_minutes=0))
        stat["lessons"] += 1
        stat["estimated_minutes"] += lesson["estimated_minutes"]
        for j, step in enumerate(lesson["steps"],1):
            sid = step["id"]
            o = originals[sid]
            need(sid not in seen and step["position"] == j and step["original_position"] == o["position"], "Position "+sid)
            seen.add(sid)
            stat["steps"] += 1
            counts[step["type"]] += 1
            need(step["file"] == (PUB/o["file"]).as_posix(), "File "+sid)
            need(bool(resolve(root,step["file"]).read_text(encoding="utf-8").strip()), "Empty "+sid)
            for field in ("type","title","options","left","right","items","unit","retry","shuffle","source"):
                need(step.get(field) == o.get(field), "Metadata drift "+sid+": "+field)
            need(step.get("assets",[]) == [(PUB/a).as_posix() for a in o.get("assets",[])], "Assets "+sid)
            for a in step.get("assets",[]):
                resolve(root,a)
            if o.get("source"):
                resolve(root,o["source"])
            need(step.get("assessment_key") == (sid if sid in keys else None), "Assessment "+sid)
            if sid not in keys:
                continue
            stat["keys"] += 1
            k = keys[sid]
            if o["type"] == "choice_single":
                opts = [x["id"] for x in o["options"]]
                need(len(opts) == len(set(opts)) >= 2 and len(k["correct_option_ids"]) == 1 and k["correct_option_ids"][0] in opts, "Choice "+sid)
            elif o["type"] == "numeric":
                need(all(math.isfinite(k[x]) for x in ("value","absolute_tolerance")) and k["absolute_tolerance"] >= 0 and o["unit"] == k["unit"], "Numeric "+sid)
            elif o["type"] == "matching":
                left = {x["id"] for x in o["left"]}
                right = {x["id"] for x in o["right"]}
                pairs = k["pairs"]
                need(len(pairs) == len(left) and {p["left_id"] for p in pairs} == left and len({p["right_id"] for p in pairs}) == len(left) and {p["right_id"] for p in pairs} <= right, "Matching "+sid)
            elif o["type"] == "sorting":
                ids = [x["id"] for x in o["items"]]
                need(len(ids) == len(set(ids)) and len(k["correct_order"]) == len(ids) and set(k["correct_order"]) == set(ids), "Sorting "+sid)
            else:
                need(bool(k), "Open "+sid)
    need(seen == set(originals) and len(platform["lessons"]) == platform["platform_lesson_count"], "Coverage")
    need(platform["source_step_count"] == platform["platform_step_count"] == len(seen), "Counts")
    need(dict(counts) == platform["counts"] == source["counts"], "Types")
    need(routes == platform["routes"] and routes["core"]["lessons"] == 9, "Route totals")
    core_ids = {s["id"] for l in platform["lessons"] if l["route"] == "core" for s in l["steps"]}
    need({"T08-P01","T08-P02","T08-P03","T08-P04","T08-C01","T09-P01","T09-C02"} <= core_ids, "Summative in core")
    need(keys["T08-C01"]["summative_max"] == 9 and keys["T09-C02"]["summative_max"] == 12, "Rubrics")
    for item in platform["input_files"]:
        resolve(root,item["path"])
    return platform, keys

def archive(folder,target):
    with ZipFile(target,"x",ZIP_DEFLATED) as z:
        for p in sorted(folder.rglob("*")):
            if p.is_file():
                z.write(p,p.relative_to(folder).as_posix())

def build(root,out):
    from nbconvert.filters import markdown2html
    from html import escape
    root = root.resolve()
    platform, keys = validate(root)
    out = out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    learner,teacher = out/"learner",out/"teacher"
    learner.mkdir()
    teacher.mkdir()
    rows,assessments = [],[]
    for lesson in platform["lessons"]:
        folder = learner/lesson["id"]
        folder.mkdir()
        for s in lesson["steps"]:
            stem = f'{s["position"]:02d}-{s["id"]}'
            raw = resolve(root,s["file"]).read_text(encoding="utf-8")
            (folder/(stem+".md")).write_text(raw,encoding="utf-8")
            note = s.get("route_note","")
            body = markdown2html(raw)
            if note:
                body = "<p><strong>Объём основной траектории:</strong> "+escape(note)+"</p>"+body
            assets = []
            for a in s.get("assets",[]):
                target = learner/"assets"/Path(a).name
                target.parent.mkdir(exist_ok=True)
                shutil.copyfile(resolve(root,a),target)
                assets.append("assets/"+target.name)
                body += '<p><a href="../assets/'+escape(target.name,quote=True)+'">Открыть учебный тренажёр</a></p>'
            (folder/(stem+".html")).write_text(body,encoding="utf-8")
            row = dict(lesson=lesson["id"],lesson_title=lesson["title"],route=lesson["route"],position=s["position"],global_id=s["global_id"],type=s["type"],title=s["title"],file=f'{lesson["id"]}/{stem}.html',assets=assets,route_note=note)
            rows.append(row)
            if s.get("assessment_key"):
                settings = dict(row,answer=keys[s["assessment_key"]])
                for field in ("options","left","right","items","unit","retry","shuffle"):
                    if field in s:
                        settings[field] = s[field]
                assessments.append(settings)
    write_json(learner/"steps.json",rows)
    for item in platform["input_files"]:
        rel = Path(item["path"])
        target = learner/"inputs"/rel
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(resolve(root,rel),target)
    for name in ("TRAJECTORIES.md","DEPENDENCIES.md"):
        shutil.copyfile(resolve(root,PUB/name),learner/name)
    (learner/"README.md").write_text("# M02-L02\n\nНачните с TRAJECTORIES.md. HTML — локальный текст и учебные модели; Notebook исполняйте в checkout курса с настроенным base. inputs/ содержит точные копии входов. Ключи ответов в этот архив не включены; публичный исходный репозиторий не является защищённой системой оценивания.\n",encoding="utf-8")
    write_json(teacher/"assessment-settings.json",assessments)
    shutil.copyfile(resolve(root,PUB/"PUBLISHING.md"),teacher/"PUBLISHING.md")
    shutil.copyfile(resolve(root,PUB/"platform-map.json"),teacher/"platform-map.json")
    shutil.copyfile(resolve(root,AUDIT/"M02-L02-cross-audit.md"),teacher/"cross-audit.md")
    for folder in (learner,teacher):
        write_json(folder/"files-sha256.json",{p.relative_to(folder).as_posix():sha(p) for p in sorted(folder.rglob("*")) if p.is_file()})
    archive(learner,out/"learner.zip")
    archive(teacher,out/"teacher.zip")
    report = dict(status="OFFLINE_MANUAL_RELEASE_CANDIDATE_BUILT",lessons=len(platform["lessons"]),steps=len(rows),assessment_keys=len(assessments),routes=platform["routes"],live="NOT_RUN",archive_sha256={n:sha(out/n) for n in ("learner.zip","teacher.zip")})
    write_json(out/"build-report.json",report)
    return report

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    a = p.parse_args()
    print(json.dumps(build(ROOT,a.out),ensure_ascii=False,indent=2))
