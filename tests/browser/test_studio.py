import json
import os
from pathlib import Path
import tempfile
from playwright.sync_api import sync_playwright,expect
from fontslab_generator import generate
ROOT=Path(__file__).resolve().parents[2]
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as p:
    path=Path(tmp)/"original.ttf"
    generate({"family":"Cryo Browser","glyphs":[{"codepoint":65,"advance":600,"commands":[["M",0,0],["L",300,700],["L",600,0],["Z"]]}]},path)
    browser=p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None)
    page=browser.new_page()
    page.goto((ROOT/"studio/index.html").as_uri())
    page.locator("#file").set_input_files(path);page.locator("#fileB").set_input_files(path)
    expect(page.locator("#status")).to_contain_text("loaded locally");expect(page.locator("#statusB")).to_contain_text("loaded locally")
    page.locator("#sample").fill("AAA")
    expect(page.locator("#preview")).to_have_text("AAA");expect(page.locator("#previewB")).to_have_text("AAA")
    assert page.locator("#preview").evaluate("e=>getComputedStyle(e).fontFamily")!=page.locator("#previewB").evaluate("e=>getComputedStyle(e).fontFamily")
    page.goto((ROOT/"studio/vector.html").as_uri())
    initial=json.loads(page.locator("#commands").input_value())
    page.locator("#new").click();assert json.loads(page.locator("#commands").input_value())==[]
    page.locator("#undo").click();assert json.loads(page.locator("#commands").input_value())==initial
    page.locator("#redo").click();assert json.loads(page.locator("#commands").input_value())==[]
    page.locator("#undo").click();page.locator("#save").click();page.locator("#saveLocal").click()
    expect(page.locator("#status")).to_have_text("OK")
    page.reload();page.locator("#restoreLocal").click()
    expect(page.locator("#glyphs option")).to_have_count(1)
    page.locator("#clearLocal").click()
    browser.close()
print("Browser comparison, undo/redo and local project restore passed")
