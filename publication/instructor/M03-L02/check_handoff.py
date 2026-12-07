"""Exercise empty learner notebooks and T08 → T09 dossier handoff in a temp workspace."""
import os,sys,json,tempfile
from pathlib import Path
import nbformat
from nbclient import NotebookClient
ROOT=Path(__file__).resolve().parents[3]
ASSETS=ROOT/"publication/stepik/M03-L02/assets"
sys.path.insert(0,str(ASSETS))
from reference_t08 import reference
from t08_submit import submit as submit8
from t09_submit import submit as submit9
from extract_statin_table import source_sha
def main():
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["COURSE_WORK_DIR"]=tmp
        d=Path(tmp)/"my_research"
        for name in ("T08-lab-B.ipynb","T09-review.ipynb"):
            nb=nbformat.read(ASSETS/name,as_version=4)
            NotebookClient(nb,timeout=90,kernel_name="python3",resources={"metadata":{"path":str(ROOT)}}).execute()
            outputs=str(nb.cells[-1].outputs);assert "NOT_RUN" in outputs,name
        out=Path(tmp)/"M03-L02/lab";assert not any(out.glob("*.json"))
        assert not (d/"article_reviews").exists()
        sections=[d/"02_forms_and_descriptors.md",d/"09_laboratory_verification.md"]
        for file in sections:
            file.write_text("prior work "+file.name+"\n",encoding="utf-8")
        assert submit8(reference(),out,d,ASSETS/"T08-dossier.schema.json")["technical_complete"]
        saved=[file.read_bytes() for file in sections]
        schema=ASSETS/"article_review.schema.json"
        review={key:"Technical fixture only" for key in json.loads(schema.read_text(encoding="utf-8"))["properties"]}
        review.update(doi="10.3390/pharmaceutics17070808",source_sha256=source_sha(),evidence=[dict(id="r3c7",value="0.119"),dict(id="r3c8",value="0.002")])
        assert submit9(review,"from decimal import Decimal\nprint(Decimal('0.119')/Decimal('0.002'))",d,schema)["technical_complete"]
        assert sections[0].read_bytes().startswith(saved[0]) and sections[1].read_bytes()==saved[1]
        assert len(list(out.iterdir()))==6 and len(list((d/"article_reviews").iterdir()))==3
        print("PASS: 2 blank notebooks, no false submission; T08/T09 handoff preserves both sections and 9 artifacts")
if __name__=="__main__":main()
