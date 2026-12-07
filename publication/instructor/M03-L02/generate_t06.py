"""Generate T06-form-map molecular images using original dataset and RDKit."""
import json,re,argparse
from pathlib import Path
from generate_v03 import generate
ROOT=Path(__file__).resolve().parents[3]
def regenerate():
    path=ROOT/"publication/stepik/M03-L02/assets/T06-form-map.html"
    html=path.read_text(encoding="utf-8")
    pattern=r'(<script id="data" type="application/json">)(.*?)(</script>)'
    match=re.search(pattern,html,re.S)
    assert match
    data=json.loads(match.group(2))
    fresh=generate(json.loads((ROOT/"practicuum/shared/data/compounds.json").read_text(encoding="utf-8")))
    for key in ("rdkit","components","forms","drawings"):
        data[key]=fresh[key]
    return path,html,pattern,data,json.loads(match.group(2))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--check",action="store_true");a=p.parse_args()
    path,html,pattern,data,old=regenerate()
    if a.check: assert old==data,"Embedded data differ"
    else: path.write_text(re.sub(pattern,lambda m:m.group(1)+json.dumps(data,ensure_ascii=False,separators=(",",":"))+m.group(3),html,flags=re.S),encoding="utf-8")
    print("T06 generation PASS",data["rdkit"])
