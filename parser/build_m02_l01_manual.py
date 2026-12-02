"""Offline M02-L01 manual Stepik bundle; never calls Stepik API."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import shutil
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
PUB = Path("publication/stepik/M02-L01")
AUDIT = Path("docs/maintenance/audit/20261130-stepik/M02-L01-publication-answer-key.json")
KINDS = {"choice_single", "numeric", "matching", "sorting", "open", "reflection"}

def resolve(root, relative):
    p = (root / relative).resolve()
    p.relative_to(root.resolve())
    if not p.is_file():
        raise ValueError("Missing: " + str(relative))
    return p

def read(root, relative):
    return resolve(root, relative).read_text(encoding="utf-8")

def load(root, relative):
    return json.loads(read(root, relative))

def need(ok, message):
    if not ok:
        raise ValueError(message)

def git_blob(path):
    raw = path.read_bytes()
    # Git normalizes Markdown line endings according to attributes.
    # This map records blob IDs, but runtime portability validates logical source paths,
    # nonempty text and exact source metadata; archive SHA-256 records actual bytes.
    return hashlib.sha256(raw).hexdigest()

def validate(root=ROOT):
    root = root.resolve()
    source = load(root, PUB / "manifest.json")
    platform = load(root, PUB / "platform-map.json")
    keys = load(root, AUDIT)["answers"]
    steps = source["steps"]
    originals = {s["id"]: s for s in steps}
    need(len(steps) == len(originals) == source["step_count"] == 109, "Source coverage")
    need([s["position"] for s in steps] == list(range(1, 110)), "Source positions")
    need(set(keys) == {s["id"] for s in steps if s["type"] in KINDS}, "Key coverage")
    need(len(keys) == 85, "Key count")
    seen = set()
    counts = Counter()
    for i, lesson in enumerate(platform["lessons"], 1):
        need(lesson["position"] == i and 1 <= lesson["step_count"] == len(lesson["steps"]) <= 16,
             "Physical lesson limit")
        need(lesson["steps"][0]["type"] == "text", "Lesson must start with text")
        for j, step in enumerate(lesson["steps"], 1):
            sid = step["id"]
            original = originals[sid]
            need(sid not in seen and step["position"] == j and step["original_position"] == original["position"], "Position " + sid)
            seen.add(sid)
            counts[step["type"]] += 1
            need(step["file"] == (PUB / original["file"]).as_posix(), "Source path " + sid)
            for field in ("type", "title", "options", "left", "right", "items", "unit", "retry", "shuffle"):
                need(step.get(field) == original.get(field), "Metadata drift " + sid + ": " + field)
            need(bool(read(root, step["file"]).strip()), "Empty step " + sid)
            need(step.get("assets", []) == [(PUB / a).as_posix() for a in original.get("assets", [])], "Asset map " + sid)
            for a in step.get("assets", []):
                resolve(root, a)
            if original.get("source"):
                resolve(root, original["source"])
            need(step.get("assessment_key") == (sid if sid in keys else None), "Assessment map " + sid)
            if sid not in keys:
                continue
            key = keys[sid]
            kind = step["type"]
            if kind == "choice_single":
                opts = [o["id"] for o in step["options"]]
                need(len(opts) == len(set(opts)) >= 2 and len(key["correct_option_ids"]) == 1
                     and key["correct_option_ids"][0] in opts, "Choice " + sid)
            elif kind == "numeric":
                need(all(math.isfinite(key[x]) for x in ("value", "absolute_tolerance"))
                     and key["absolute_tolerance"] >= 0, "Numeric " + sid)
            elif kind == "matching":
                left = {x["id"] for x in step["left"]}
                right = {x["id"] for x in step["right"]}
                pairs = key["pairs"]
                need(len(pairs) == len(left) and {p["left_id"] for p in pairs} == left
                     and len({p["right_id"] for p in pairs}) == len(left)
                     and {p["right_id"] for p in pairs} <= right, "Matching " + sid)
            elif kind == "sorting":
                items = [x["id"] for x in step["items"]]
                need(len(items) == len(set(items)) and len(key["correct_order"]) == len(items)
                     and set(key["correct_order"]) == set(items), "Sorting " + sid)
            else:
                need(bool(key), "Missing manual key " + sid)
    need(seen == set(originals) and len(platform["lessons"]) == platform["platform_lesson_count"] == 9, "Map coverage")
    need(platform["source_step_count"] == platform["platform_step_count"] == len(seen), "Map counts")
    need(dict(counts) == platform["counts"] == source["counts"], "Type counts")
    return platform, keys

def archive(folder, target):
    with ZipFile(target, "x", ZIP_DEFLATED) as z:
        for path in sorted(folder.rglob("*")):
            if path.is_file():
                z.write(path, path.relative_to(folder).as_posix())

def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def build(root, out):
    from nbconvert.filters import markdown2html
    root = root.resolve()
    manifest, keys = validate(root)
    out = out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    learner, teacher = out / "learner", out / "teacher"
    learner.mkdir()
    teacher.mkdir()
    rows, assessments = [], []
    for lesson in manifest["lessons"]:
        folder = learner / lesson["id"]
        folder.mkdir()
        for step in lesson["steps"]:
            stem = f'{step["position"]:02d}-{step["id"]}'
            text = read(root, step["file"])
            (folder / (stem + ".md")).write_text(text, encoding="utf-8")
            (folder / (stem + ".html")).write_text(markdown2html(text), encoding="utf-8")
            row = {"lesson": lesson["id"], "lesson_title": lesson["title"],
                   "position": step["position"], "global_id": step["global_id"],
                   "type": step["type"], "title": step["title"],
                   "file": f'{lesson["id"]}/{stem}.html', "assets": []}
            for asset in step.get("assets", []):
                target = learner / "assets" / Path(asset).name
                target.parent.mkdir(exist_ok=True)
                shutil.copyfile(resolve(root, asset), target)
                row["assets"].append("assets/" + target.name)
            rows.append(row)
            if step.get("assessment_key"):
                assessment = dict(row, answer=keys[step["assessment_key"]])
                for field in ("options", "left", "right", "items", "unit", "retry", "shuffle"):
                    if field in step:
                        assessment[field] = step[field]
                assessments.append(assessment)
    write_json(learner / "steps.json", rows)
    shutil.copytree(root / PUB / "handoff", learner / "handoff")
    (learner / "README.md").write_text(
        "# M02-L01\n\nРаботайте с актуальным checkout курса. Интерактивы в assets/ — симуляции. "
        "Порядок и ссылки: steps.json. Шаблоны handoff иллюстрируют контрольный опыт. "
        "Данные и среда доступны в исходном репозитории.\n", encoding="utf-8")
    write_json(teacher / "assessment-settings.json", assessments)
    shutil.copyfile(root / PUB / "PUBLISHING.md", teacher / "PUBLISHING.md")
    shutil.copyfile(root / AUDIT.parent / "M02-L01-cross-audit.md", teacher / "cross-audit.md")
    shutil.copyfile(root / "practicuum/modules/M02/lessons/L01/instructor/rubric.md", teacher / "rubric.md")
    for folder in (learner, teacher):
        write_json(folder / "files-sha256.json",
                   {p.relative_to(folder).as_posix(): git_blob(p)
                    for p in sorted(folder.rglob("*")) if p.is_file()})
    archive(learner, out / "learner.zip")
    archive(teacher, out / "teacher.zip")
    report = {"status": "OFFLINE_MANUAL_BUNDLE_BUILT", "lessons": len(manifest["lessons"]),
              "steps": len(rows), "assessment_keys": len(assessments), "live": "NOT_RUN",
              "archive_sha256": {name: git_blob(out / name) for name in ("learner.zip", "teacher.zip")}}
    write_json(out / "build-report.json", report)
    return report

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    print(json.dumps(build(ROOT, a.out), ensure_ascii=False, indent=2))
