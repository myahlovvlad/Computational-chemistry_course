"""Run exact-file regression on the saved repository, not reconstructed fixtures."""
import argparse, hashlib, json, os, re, subprocess, sys, tempfile
from pathlib import Path
from build_m03_l02_manual import ROOT,PUB,INST,validate,build
from rdkit import rdBase
def main():
    parser=argparse.ArgumentParser();parser.add_argument("--out",type=Path,required=True);a=parser.parse_args()
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
    report=[]
    def record(name,fn):
        try: report.append(dict(name=name,status="PASS",detail=fn()))
        except Exception as e: report.append(dict(name=name,status="FAIL",detail=repr(e)))
    def run(name,args):
        r=subprocess.run(args,cwd=ROOT,capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=240)
        (out/(name+".log")).write_text(r.stdout+"\n"+r.stderr,encoding="utf-8")
        if r.returncode: raise RuntimeError("exit "+str(r.returncode))
        return name+".log"
    record("RDKit version",lambda:rdBase.rdkitVersion if rdBase.rdkitVersion=="2025.09.4" else (_ for _ in ()).throw(ValueError(rdBase.rdkitVersion)))
    record("platform map",lambda:len(validate(ROOT)[1]["lessons"]))
    def fenced():
        m,p,_=validate(ROOT);total=0
        for s in m["steps"]+m["extended"]:
            raw=(ROOT/PUB/s["file"]).read_text(encoding="utf-8")
            for i,x in enumerate(re.finditer(r"(?ms)^\x60{3}python\s*\n(.*?)^\x60{3}\s*$",raw)):
                compile(x.group(1),s["id"]+":"+str(i),"exec");total+=1
        return total
    record("Python fenced blocks syntax",fenced)
    def js():
        n=0
        for path in sorted((ROOT/PUB/"assets").glob("*.html")):
            raw=path.read_text(encoding="utf-8")
            for i,match in enumerate(re.finditer(r"<script([^>]*)>(.*?)</script>",raw,re.S)):
                if "application/json" in match.group(1): json.loads(match.group(2));continue
                target=out/(path.stem+"-"+str(i)+".js");target.write_text(match.group(2),encoding="utf-8")
                subprocess.run(["node","--check",str(target)],check=True,capture_output=True);n+=1
        if n!=7:raise ValueError("expected 7 scripts, got "+str(n))
        return n
    record("JS syntax and embedded JSON",js)
    def hashes():
        d=ROOT/"practicuum/shared/data";rows=json.loads((d/"compounds.json").read_text(encoding="utf-8"));n=0
        for row in rows:
            if row["name"] not in ("theophylline","theobromine","atorvastatin","atorvastatin_calcium","atorvastatin_lactone"):continue
            p=d/"source-responses"/("pubchem_"+row["name"]+".json")
            if hashlib.sha256(p.read_bytes()).hexdigest()!=row["source_sha256"]:raise ValueError(row["name"])
            n+=1
        assert n==5;return n
    record("PubChem input SHA256",hashes)
    for name in ("generate_v01","generate_v03","generate_v04","generate_t06"):
        record(name,lambda name=name:run(name,[sys.executable,str(ROOT/INST/(name+".py")),"--check"]))
    record("XML extraction",lambda:run("xml",[sys.executable,str(ROOT/PUB/"assets/extract_statin_table.py"),"--check"]))
    record("unittest exact suite",lambda:run("unittest",[sys.executable,"-m","unittest","discover","-s",str(ROOT/INST),"-p","test_*.py","-v"]))
    record("blank Notebook and dossier handoff",lambda:run("handoff",[sys.executable,str(ROOT/INST/"check_handoff.py")]))
    record("browser E2E seven offline tools",lambda:run("browser",[sys.executable,str(ROOT/INST/"check_browser.py")]))
    record("offline packages",lambda:build(ROOT,out/"publication"))
    final=dict(scope="exact repository files",checks=report,status="PASS" if all(x["status"]=="PASS" for x in report) else "FAIL",live_stepik="NOT_RUN",pilot="NOT_RUN")
    (out/"checks.json").write_text(json.dumps(final,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");print(json.dumps(final,ensure_ascii=False,indent=2))
    if final["status"]!="PASS":raise SystemExit(1)
if __name__=="__main__":main()
