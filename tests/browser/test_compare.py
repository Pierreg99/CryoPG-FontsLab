"""Browser comparison, variable axis and project persistence acceptance."""
import json
from pathlib import Path
import tempfile
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[2]

def fixture(path,family,variable=False):
    fb=FontBuilder(1000,isTTF=True)
    fb.setupGlyphOrder([".notdef","A"])
    fb.setupCharacterMap({65:"A"})
    pen=TTGlyphPen(None);pen.moveTo((0,0));pen.lineTo((300,700));pen.lineTo((600,0));pen.closePath()
    fb.setupGlyf({".notdef":TTGlyphPen(None).glyph(),"A":pen.glyph()})
    fb.setupHorizontalMetrics({".notdef":(600,0),"A":(600,0)})
    fb.setupHorizontalHeader(ascent=800,descent=-200)
    fb.setupNameTable({"familyName":family,"styleName":"Regular","uniqueFontIdentifier":family+"-Regular","fullName":family+" Regular","psName":family+"-Regular"})
    fb.setupOS2();fb.setupPost()
    if variable:
        fb.setupFvar([("wght",100,400,900,"Weight")],[])
        fb.setupGvar({})
    fb.save(path)

with tempfile.TemporaryDirectory() as tmp,sync_playwright() as p:
    root=Path(tmp);a=root/"a.ttf";b=root/"b.ttf";fixture(a,"CryoA",True);fixture(b,"CryoB")
    browser=p.chromium.launch()
    page=browser.new_page()
    errors=[];page.on("pageerror",lambda e: errors.append(str(e)))
    page.goto((ROOT/"studio/index.html").as_uri())
    page.locator("#file").set_input_files(a);page.locator("#fileB").set_input_files(b)
    expect(page.locator("#status")).to_contain_text("loaded locally")
    expect(page.locator("#statusB")).to_contain_text("loaded locally")
    expect(page.locator("#axesA [data-axis=wght]")).to_have_count(1)
    page.locator("#axesA [data-axis=wght]").evaluate("(el)=>{el.value=650;el.dispatchEvent(new Event('input'))}")
    assert "650" in page.locator("#preview").evaluate("el=>el.style.fontVariationSettings")
    assert page.locator("#preview").evaluate("el=>el.style.fontFamily")!=page.locator("#previewB").evaluate("el=>el.style.fontFamily")
    page.locator("#sample").fill("AV")
    expect(page.locator("#previewB")).to_have_text("AV")
    page.goto((ROOT/"studio/vector.html").as_uri())
    original=json.loads(page.locator("#commands").input_value())
    page.locator("#new").click();page.locator("#undo").click()
    assert json.loads(page.locator("#commands").input_value())==original
    page.locator("#redo").click();assert json.loads(page.locator("#commands").input_value())==[]
    page.locator("#undo").click();page.locator("#save").click();page.locator("#persist").click()
    expect(page.locator("#status")).to_have_text("OK")
    page.reload();page.locator("#restore").click()
    expect(page.locator("#glyphs option")).to_have_count(1)
    page.locator("#forget").click()
    assert not errors,errors
    browser.close()
print("Chromium font comparison, fvar axis, path history and local project persistence passed")
