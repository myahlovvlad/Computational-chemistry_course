"""Extract the atorvastatin cells directly from Table 1."""
import csv,json,re,hashlib
from pathlib import Path
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parents[4]
SOURCE=ROOT/"practicuum/shared/data/source-responses/statin_stability_verified.xml"
ASSETS=Path(__file__).resolve().parent
TABLE_ID="pharmaceutics-17-00808-t001"
DOI="10.3390/pharmaceutics17070808"
def clean(node):
    return " ".join("".join(node.itertext()).split())
def extract(path=SOURCE):
    table=ET.parse(path).find(".//table-wrap[@id='"+TABLE_ID+"']/table")
    if table is None: raise ValueError("Table 1 absent")
    head=[[clean(c) for c in tr.findall("th")] for tr in table.findall("./thead/tr")]
    if head[0][3]!="Atorvastatin" or head[1][6:]!=["pH 2","pH 4.5","pH 7","pH 9.5"]: raise ValueError("Header changed")
    result=[]
    for i,tr in enumerate(table.findall("./tbody/tr"),1):
        cells=[clean(c) for c in tr.findall("td")]
        if len(cells)!=10: raise ValueError("Row width")
        for j,ph in enumerate(head[1][6:],7):
            raw=cells[j-1]
            if raw!="-" and not re.fullmatch(r"[0-9]+\.[0-9]+",raw): raise ValueError(raw)
            result.append(dict(id=f"r{i}c{j}",drug="Atorvastatin",start_form=cells[0],parameter=cells[1],pH=ph[3:],value=None if raw=="-" else raw,unit="h^-1",raw=raw,doi=DOI,table_id=TABLE_ID,row=i,column=j))
    if len(result)!=16: raise ValueError("Row count")
    return result
def source_sha(path=SOURCE):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--check",action="store_true");a=p.parse_args()
    rows=extract();target=ASSETS/"statin_kinetics.csv";html=ASSETS/"T09-article-inspector.html"
    pattern=r'(<script id="data" type="application/json">)(.*?)(</script>)'
    s=html.read_text(encoding="utf-8")
    if a.check:
        with target.open(encoding="utf-8",newline="") as stream:
            assert list(csv.DictReader(stream))==[{k:"" if v is None else str(v) for k,v in row.items()} for row in rows]
        assert json.loads(re.search(pattern,s,re.S).group(2))==rows
    else:
        with target.open("w",encoding="utf-8",newline="") as stream:
            writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator="\n");writer.writeheader();writer.writerows(rows)
        html.write_text(re.sub(pattern,lambda m:m.group(1)+json.dumps(rows,ensure_ascii=False,separators=(",",":"))+m.group(3),s,flags=re.S),encoding="utf-8")
    print("SHA256",source_sha(),"; cells",len(rows))
