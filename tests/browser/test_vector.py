"""Run with python tests/browser/test_vector.py after installing Playwright + Chromium."""
import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[2]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
    page=browser.new_page(accept_downloads=True,viewport={"width":1200,"height":1200})
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.goto((ROOT/"studio/vector.html").as_uri())
    page.locator("#canvas").scroll_into_view_if_needed()
    handle=page.locator('#handles [data-command="2"][data-point="1"]')
    b=handle.bounding_box()
    assert b
    x=b["x"]+b["width"]/2;y=b["y"]+b["height"]/2
    before=json.loads(page.locator("#commands").input_value())
    page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+18,y+12,steps=6);page.mouse.up()
    after=json.loads(page.locator("#commands").input_value())
    assert after[2][1:3]!=before[2][1:3]
    page.locator("#undo").click()
    assert json.loads(page.locator("#commands").input_value())==before
    page.locator("#redo").click()
    assert json.loads(page.locator("#commands").input_value())==after
    page.locator("#save").click()
    page.locator("#code").fill("86");page.locator("#save").click()
    page.locator("#kern").fill("-80");page.locator("#kernSave").click()
    page.locator("#undo").click()
    expect(page.locator("#pairs")).to_have_text("")
    page.locator("#redo").click()
    expect(page.locator("#pairs")).to_contain_text("-80")
    with page.expect_download() as downloaded:page.locator("#export").click()
    data=json.loads(Path(downloaded.value.path()).read_text())
    assert len(data["glyphs"])==2 and data["kerning"]==[{"left":65,"right":86,"value":-80}]
    page.locator("#import").set_input_files({"name":"project.json","mimeType":"application/json","buffer":json.dumps(data).encode()})
    expect(page.locator("#status")).to_have_text("Project imported")
    expect(page.locator("#glyphs option")).to_have_count(2)
    page.locator("#localSave").click()
    page.reload()
    page.locator("#localLoad").click()
    expect(page.locator("#glyphs option")).to_have_count(2)
    bad={**data,"glyphs":[data["glyphs"][0]]*2}
    page.locator("#import").set_input_files({"name":"bad.json","mimeType":"application/json","buffer":json.dumps(bad).encode()})
    expect(page.locator("#status")).to_have_text("Duplicate glyph")
    expect(page.locator("#glyphs option")).to_have_count(2)
    page.locator("#glyphs").select_option("86");page.locator("#delete").click()
    expect(page.locator("#glyphs option")).to_have_count(1)
    expect(page.locator("#pairs")).to_have_text("")
    page.locator("#undo").click()
    expect(page.locator("#glyphs option")).to_have_count(2)
    expect(page.locator("#pairs")).to_contain_text("-80")
    page.locator("#redo").click()
    expect(page.locator("#glyphs option")).to_have_count(1)
    assert not errors,errors
    browser.close()
print("Chromium vector drag, library, import/export, kerning and rejection passed")
