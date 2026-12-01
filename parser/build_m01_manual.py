"""Offline M01 manual Stepik bundle. No API requests; separate learner/teacher archives."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import shutil
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
PUB = Path("publication/stepik")
AUDIT = Path("docs/maintenance/audit/20261130-stepik")
MAP = PUB / "M01/manifest.json"

def read(root, relative):
    path = (root / relative).resolve()
    path.relative_to(root.resolve())
    return path.read_text(encoding="utf-8")

def load(root, relative):
    return json.loads(read(root, relative))

def validate(root):
    root = root.resolve()
    manifest = load(root, MAP)
    originals, keys = {}, {}
    for lid in ("M01-L01", "M01-L02"):
        source = load(root, PUB / lid / "manifest.json")
        keys[lid] = load(root, AUDIT / (lid + "-publication-answer-key.json"))["answers"]
        for step in source["steps"]:
            key = lid + ":" + step["id"]
            if key in originals:
                raise ValueError("Duplicate source " + key)
            originals[key] = (PUB / lid / step["file"], step)
    seen, grouped, types = set(), defaultdict(list), Counter()
    for i, lesson in enumerate(manifest["lessons"], 1):
        steps = lesson["steps"]
        if lesson["position"] != i or len(steps) != lesson["step_count"] or not 1 <= len(steps) <= 16:
            raise ValueError("Invalid lesson " + lesson["id"])
        for j, step in enumerate(steps, 1):
            gid = step["global_id"]
            if gid in seen or step["position"] != j:
                raise ValueError("Duplicate/invalid position " + gid)
            seen.add(gid)
            source_id = step["source_lesson"] + ":" + step["source_id"]
            source_path, original = originals[source_id]
            if Path(step["source_file"]) != source_path:
                raise ValueError("Source mismatch " + gid)
            body = read(root, step["file"])
            if not body.strip():
                raise ValueError("Empty step " + gid)
            grouped[source_id].append((step.get("part", 1), body))
            types[step["type"]] += 1
            for asset in step.get("assets", []):
                read(root, asset)
            if step["type"] not in ("text", "practice_text"):
                key = keys[step["source_lesson"]][step["assessment_key"]]
                if step["type"].startswith("choice"):
                    options = [o["id"] for o in step["options"]]
                    correct = key["correct_option_ids"]
                    if len(set(options)) != len(options) or not set(correct) <= set(options):
                        raise ValueError("Invalid options " + gid)
                    if step["type"] == "choice_single" and len(correct) != 1:
                        raise ValueError("Single-choice cardinality " + gid)
                    if step["type"] == "choice_multiple" and not 2 <= len(correct) < len(options):
                        raise ValueError("Multiple-choice cardinality " + gid)
                if step["type"] == "matching" and not key.get("pairs"):
                    raise ValueError("Missing pairs " + gid)
                if step["type"] == "numeric":
                    import math
                    if not all(math.isfinite(key[k]) for k in ("value", "absolute_tolerance")) or key["absolute_tolerance"] < 0:
                        raise ValueError("Numeric key " + gid)
    if set(grouped) != set(originals) or len(seen) != manifest["platform_step_count"]:
        raise ValueError("Coverage mismatch")
    for sid, parts in grouped.items():
        if [n for n, _ in sorted(parts)] != list(range(1, len(parts) + 1)):
            raise ValueError("Fragment order " + sid)
        if "".join(text for _, text in sorted(parts)) != read(root, originals[sid][0]):
            raise ValueError("Source fragment drift " + sid)
    if dict(types) != manifest["counts"]:
        raise ValueError("Type counts")
    return manifest, keys

def archive(folder, target):
    with ZipFile(target, "x", ZIP_DEFLATED) as z:
        for path in sorted(folder.rglob("*")):
            if path.is_file():
                z.write(path, path.relative_to(folder).as_posix())

def build(root, out):
    from nbconvert.filters import markdown2html
    manifest, keys = validate(root)
    out = out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    learner, teacher = out / "learner", out / "teacher"
    learner.mkdir(); teacher.mkdir()
    teacher_rows = []
    learner_map = []
    for lesson in manifest["lessons"]:
        folder = learner / lesson["id"]
        folder.mkdir()
        for step in lesson["steps"]:
            base = f'{step["position"]:02d}-{step["id"]}'
            text = read(root, step["file"])
            (folder / (base + ".md")).write_text(text, encoding="utf-8")
            (folder / (base + ".html")).write_text(markdown2html(text), encoding="utf-8")
            entry = {"lesson": lesson["id"], "position": step["position"], "global_id": step["global_id"],
                     "type": step["type"], "title": step["title"], "file": f'{lesson["id"]}/{base}.html',
                     "assets": []}
            for asset in step.get("assets", []):
                target = learner / "assets" / Path(asset).name
                target.parent.mkdir(exist_ok=True)
                shutil.copyfile(root / asset, target)
                entry["assets"].append("assets/" + target.name)
            learner_map.append(entry)
            if step["assessment_key"]:
                row = dict(entry)
                row["answer"] = keys[step["source_lesson"]][step["assessment_key"]]
                if "options" in step:
                    row["options"] = step["options"]
                    row["shuffle"] = step.get("shuffle", True)
                    row["retry"] = step.get("retry", True)
                teacher_rows.append(row)
    (learner / "steps.json").write_text(json.dumps(learner_map, ensure_ascii=False, indent=2), encoding="utf-8")
    shutil.copytree(root / PUB / "M01/dossier_templates", learner / "dossier_templates")
    (teacher / "assessment-settings.json").write_text(json.dumps(teacher_rows, ensure_ascii=False, indent=2), encoding="utf-8")
    shutil.copyfile(root / PUB / "M01/PUBLISHING.md", teacher / "PUBLISHING.md")
    archive(learner, out / "learner.zip")
    archive(teacher, out / "teacher.zip")
    result = {"status": "OFFLINE_MANUAL_BUNDLE_BUILT", "lessons": len(manifest["lessons"]), "steps": len(learner_map),
              "assessment_keys": len(teacher_rows), "live": "NOT_RUN", "notes": "HTML contains complete question text including options; transfer choices into native Stepik fields. No Notebook bundle or live assets."}
    (out / "build-report.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    print(json.dumps(build(ROOT, args.out), ensure_ascii=False, indent=2))
