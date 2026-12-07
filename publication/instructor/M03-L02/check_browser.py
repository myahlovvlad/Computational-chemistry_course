"""Offline Chromium E2E; exercise real DOM events, feedback, reset and V04 download."""
import json,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[3]
ASSETS=ROOT/"publication/stepik/M03-L02/assets"
def main():
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        context=browser.new_context(accept_downloads=True,offline=True,viewport={"width":390,"height":844})
        page=context.new_page();errors=[]
        page.on("pageerror",lambda error:errors.append(str(error)))
        def open_tool(name):
            page.goto((ASSETS/name).as_uri());assert not errors,(name,errors)
        def text(selector):return page.locator(selector).inner_text()
        def select(id,value):page.locator("#"+id).select_option(str(value))
        def click(id):page.locator("#"+id).click()
        open_tool("V01.html");select("molecule",1)
        assert "N3" in text("#properties") and "N7" in text("#properties")
        page.locator("input[name=obs][value=sites]").check();page.locator("input[name=obs][value=graph]").check()
        click("check");assert "Верно" in text("#feedback")
        click("reset");assert page.locator("#molecule").input_value()=="0"
        print("V01 PASS")
        open_tool("V02.html");click("reveal");assert "Q =" in text("#result")
        for field,value in zip(page.locator("#journal input").all(),["0","-1","0","1","0"]):field.fill(value)
        click("check");assert "5 из 5" in text("#feedback");click("reset")
        assert page.locator("#journal input").first.input_value()==""
        print("V02 PASS")
        open_tool("V03.html");select("form",2);click("balance");assert "Баланс совпадает" in text("#result")
        page.locator("#remove").check();assert "+1" in text("#copyStats")
        click("reset");assert not page.locator("#remove").is_checked()
        print("V03 PASS")
        open_tool("V04.html");select("policy",2)
        assert "original_protonation" in text("#provenance")
        with page.expect_download() as info:click("export")
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp)/"export.json";info.value.save_as(target);d=json.loads(target.read_text(encoding="utf-8"))
            assert d["source"]["cid"]==60822 and d["result"]["formal_charge"]==0 and "original_protonation" in d["lost_information"]
        for i,v in enumerate([0,2,1]):select("task"+str(i),v)
        click("check");assert "3 из 3" in text("#feedback");click("reset")
        print("V04 PASS")
        open_tool("T06-form-map.html");select("transition",2);assert "H₂O" in text("#equation")
        page.locator("#water").check();assert "Баланс состава соблюдён" in text("#mass")
        for i,v in enumerate(["data","proton","reaction","data"]):select("case"+str(i),v)
        click("check");assert "4 из 4" in text("#feedback");click("reset")
        print("T06 map PASS")
        open_tool("V05.html");page.locator("#mass").fill("250");select("nu",1);page.locator("#prediction").fill("241,764")
        click("check");assert "не соответствует" in text("#result")
        select("nu",2);click("check");assert "241,764" in text("#result") and "согласуется" in text("#result")
        click("reset");assert page.locator("#prediction").input_value()==""
        print("V05 PASS")
        open_tool("T09-article-inspector.html");click("calculate");assert "10.000" in text("#result")
        select("ph","9.5");click("calculate");assert "не определено" in text("#result")
        select("answer","B");click("check");assert "Верно" in text("#feedback")
        print("T09 PASS")
        assert not errors,errors
        context.close();browser.close()
if __name__=="__main__":main()
