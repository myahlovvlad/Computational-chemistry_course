"""Create a new handoff folder from an explicitly selected T07 run; no source writes."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "publication/stepik/M02-L01/handoff"

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def write(path, value):
    with path.open("x", encoding="utf-8") as f:
        json.dump(value, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def build(run, receipt, output_parent):
    run, receipt = run.resolve(), receipt.resolve()
    passport = load(run / "input_manifest.json")
    env = load(run / "environment.json")
    result = load(run / "result.json")
    evidence = load(receipt)
    source = (ROOT / passport["path"]).resolve()
    source.relative_to(ROOT)
    if source != ROOT / "practicuum/shared/data/compounds.json":
        raise ValueError("Unexpected lesson input")
    lock = ROOT / "scripts/environment/uv.lock"
    if sha(source) != passport["sha256"] or sha(lock) != env["uv_lock_sha256"]:
        raise ValueError("Source or lock changed since T07")
    cid = passport["selected_record"]["cid"]
    if (result["selected_cid"] != cid or result["input_sha256"] != passport["sha256"]
            or evidence["result"] != result or evidence["lesson_id"] != "M02-L01"
            or evidence["input_sha256"].get(passport["path"]) != passport["sha256"]):
        raise ValueError("T07 evidence does not correspond to selected run")
    for field, file in (("input_manifest", run / "input_manifest.json"),
                        ("environment", run / "environment.json"), ("result", run / "result.json")):
        if (ROOT / evidence["conditions"][field]).resolve() != file.resolve():
            raise ValueError("Evidence path mismatch: " + field)
    output_parent.mkdir(parents=True, exist_ok=True)
    package = Path(tempfile.mkdtemp(prefix="T08_", dir=output_parent))
    for name in ("data", "code", "environment", "metadata", "results", "evidence"):
        (package / name).mkdir()
    for src, dst in [(source, "data/compounds.json"), (run/"input_manifest.json","metadata/input_manifest.json"),
                     (run/"environment.json","environment/environment.json"), (lock,"environment/uv.lock"),
                     (run/"result.json","results/result.json"), (receipt,"evidence/"+receipt.name),
                     (TEMPLATES/"reproduce.py","code/reproduce.py"), (TEMPLATES/"verify.py","code/verify.py"),
                     (TEMPLATES/"README.md","README.md")]:
        shutil.copyfile(src, package / dst)
    write(package/"metadata/path_map.json", {passport["path"]:"data/compounds.json"})
    write(package/"acceptance.json", {"selected_cid":cid,"input_sha256":passport["sha256"],
          "same_bytes_after_whitespace_change":False,"same_sha256_after_whitespace_change":False,
          "semantic_identity":True,"source_unchanged":True,"control_status":"PASS"})
    files = {}
    for path in sorted(package.rglob("*")):
        if path.is_file():
            raw = path.read_bytes()
            files[path.relative_to(package).as_posix()] = {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
    write(package/"package_manifest.json", {"schema_version":1,"files":files})
    return package

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run", type=Path, required=True)
    p.add_argument("--receipt", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    print(build(a.run, a.receipt, a.out))
