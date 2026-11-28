"""Structural acceptance of the LES audit; does not validate learner outcomes."""
import hashlib
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "docs/maintenance/audit/20261128-les"
def require(ok, message):
    if not ok:
        raise AssertionError(message)
def main():
    raw = (AUDIT / "LES_2.5_Course_Error_Register.json").read_bytes()
    require(hashlib.sha256(raw).hexdigest() == "e126a4a525e38396f204333571f39832d84418d65354530963d9d579726b235a", "Baseline registry changed")
    source = json.loads(raw)
    ledger = json.loads((AUDIT / "implementation.json").read_text(encoding="utf-8"))
    require(len(source["findings"]) == 53 and len(source["inventory"]) == 353 and len(source["rubric"]) == 19, "Baseline counts")
    ids = {x["ID"] for x in source["findings"]}
    require(len(ledger["records"]) == 53 and {x["id"] for x in ledger["records"]} == ids, "Ledger coverage")
    require(all(x["author_decision"] == "APPROVED" for x in ledger["records"]), "Approval missing")
    course = json.loads((ROOT / "programm/course.json").read_text(encoding="utf-8"))
    lessons = [l for m in course["modules"] for l in m["lessons"]]
    require(len(lessons) == 28, "Lesson count")
    for l in lessons:
        theory = ROOT / l["theory"]
        problem = (theory / "01_problem.md").read_text(encoding="utf-8")
        require(problem.count("## Входная проба и ориентировочная карта") == 1, l["id"] + " entry probe")
        for marker in ("Проверка и восстановление", "Карта ориентировки:", "Перенос без подсказки"):
            require(marker in problem, l["id"] + " " + marker)
        for f in theory.glob("*.md"):
            content = f.read_text(encoding="utf-8")
            require("Какие величины являются входными, какие вычисляются, а какие остаются неизвестными?" not in content, str(f) + " generic model questions")
            require("Проверьте три разных причины расхождения: выбран другой химический объект" not in content, str(f) + " generic diagnosis")
        if l["local_id"] == "L02" and l["id"] != "M12-L02":
            article = ROOT / l["practice"] / "steps/03_article_case.md"
            require("## Разобранный пример аргумента" in article.read_text(encoding="utf-8"), l["id"] + " worked article")
    revalidation = json.loads((AUDIT / "revalidation.json").read_text(encoding="utf-8"))
    require(len(revalidation["indicators"]) == 19, "Rubric coverage")
    for stage in ("before", "after"):
        score = sum(x["weight"] * x[stage] for x in revalidation["indicators"])
        require(score == revalidation[stage], "Rubric score " + stage)
    require(sum(x["weight"] for x in revalidation["indicators"]) == 100, "Rubric weight")
    require(all(x["before"] in (0,.5,1) and x["after"] in (0,.5,1) for x in revalidation["indicators"]), "Invalid rubric level")
    print("LES audit structure PASS: 53 findings, 28 lesson probes, 13 added article examples, 19 rubric indicators")
if __name__ == "__main__":
    main()
