"""Execute saved lesson regressions and syntax checks, then build offline package."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
from build_m02_l02_manual import ROOT, PUB, AUDIT, validate, build

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    out=args.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    report={"scope":"saved source checks; not learner/browser/live acceptance","checks":[]}
    def record(name,fn):
        try:
            result=fn()
            report["checks"].append({"name":name,"status":"PASS","detail":result})
        except Exception as e:
            report["checks"].append({"name":name,"status":"FAIL","detail":str(e)})
    record("registry",lambda: len(validate(ROOT)[0]["lessons"]))
    def syntax():
        m=json.loads((ROOT/PUB/"manifest.json").read_text(encoding="utf-8"))
        total=0
        for s in m["steps"]:
            path=ROOT/PUB/s["file"]
            text=path.read_text(encoding="utf-8")
            for i,match in enumerate(re.finditer(r"(?ms)^(\x60{3}|~{3})python[ \t]*\n(.*?)^\1[ \t]*$",text),1):
                compile(match.group(2),f"{s['id']}:{i}","exec")
                total+=1
        return total
    record("Python fenced block syntax",syntax)
    def js_syntax():
        total=0
        for path in sorted((ROOT/PUB/"assets").glob("*.html")):
            text=path.read_text(encoding="utf-8")
            for i,script in enumerate(re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",text,re.S|re.I)):
                target=out/f"{path.stem}-{i}.js"
                target.write_text(script,encoding="utf-8")
                subprocess.run(["node","--check",str(target)],check=True,capture_output=True,text=True)
                total+=1
        if total!=9:
            raise ValueError("Expected 9 scripts, got "+str(total))
        return total
    record("JavaScript syntax (not browser)",js_syntax)
    for n in (4,5,6,7,9):
        def run(n=n):
            path=ROOT/AUDIT/f"M02-L02-T0{n}-regression.py"
            r=subprocess.run([sys.executable,str(path)],cwd=ROOT,capture_output=True,text=True)
            (out/f"T0{n}.log").write_text(r.stdout+"\n"+r.stderr,encoding="utf-8")
            if r.returncode:
                raise RuntimeError(f"exit {r.returncode}; T0{n}.log")
            return r.stdout.strip().splitlines()[-1]
        record(f"T0{n} saved regression",run)
    record("publication archive",lambda:build(ROOT,out/"publication"))
    report["status"]="PASS" if all(c["status"]=="PASS" for c in report["checks"]) else "FAIL"
    (out/"checks.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
    if report["status"]!="PASS":
        raise SystemExit(1)

if __name__=="__main__":
    main()
