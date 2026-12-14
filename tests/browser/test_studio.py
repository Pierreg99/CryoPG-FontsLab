"""Local Chromium specimen comparison and variable-axis integration."""
import os
from pathlib import Path
import tempfile
from fontTools.designspaceLib import DesignSpaceDocument, AxisDescriptor, SourceDescriptor
from fontTools.varLib import build
from playwright.sync_api import sync_playwright, expect
from fontslab_generator import generate
from fontslab_sdk import axis_manifest,convert
ROOT=Path(__file__).resolve().parents[2]
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp);doc=DesignSpaceDocument()
    axis=AxisDescriptor();axis.name="Weight";axis.tag="wght";axis.minimum=100;axis.default=100;axis.maximum=900;doc.addAxis(axis)
    for value,advance in [(100,600),(900,800)]:
        path=root/f"{value}.ttf"
        generate({"family":"Cryo Variable QA","glyphs":[{"codepoint":65,"advance":advance,"commands":[["M",0,0],["L",advance//2,700],["L",advance,0],["Z"]]}]},path)
        source=SourceDescriptor();source.path=str(path);source.name=str(value);source.location={"Weight":value}
        if value==100:source.copyInfo=source.copyLib=source.copyFeatures=True
        doc.addSource(source)
    font,_,_=build(doc);variable=root/"variable.ttf";font.save(variable)
    wrapped=root/"variable.woff2";manifest=root/"axes.json";convert(variable,wrapped);axis_manifest(wrapped,manifest)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
        page=browser.new_page();errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto((ROOT/"studio/index.html").as_uri())
        page.locator("#file").set_input_files(variable)
        expect(page.locator("#status")).to_contain_text("1 SFNT axes")
        page.locator("#fileB").set_input_files(root/"100.ttf")
        expect(page.locator("#statusB")).to_contain_text("0 SFNT axes")
        slider=page.locator('#axesA [data-axis="wght"]')
        slider.fill("800")
        assert "800" in page.locator("#preview").evaluate("(e)=>e.style.fontVariationSettings")
        assert page.locator("#preview").evaluate("(e)=>e.style.fontFamily")!=page.locator("#previewB").evaluate("(e)=>e.style.fontFamily")
        page.locator("#sample").fill("AAA")
        expect(page.locator("#preview")).to_have_text("AAA");expect(page.locator("#previewB")).to_have_text("AAA")
        page.locator("#fileB").set_input_files(wrapped)
        expect(page.locator("#statusB")).to_contain_text("0 SFNT axes")
        page.locator("#manifestB").set_input_files(manifest)
        expect(page.locator("#statusB")).to_contain_text("1 hash-matched manifest axes")
        page.locator('#axesB [data-axis="wght"]').fill("700")
        assert "700" in page.locator("#previewB").evaluate("(e)=>e.style.fontVariationSettings")
        page.locator("#file").set_input_files(root/"100.ttf")
        expect(page.locator("#status")).to_contain_text("0 SFNT axes")
        page.locator("#manifestA").set_input_files(manifest)
        expect(page.locator("#status")).to_have_text("Manifest hash does not match font")
        page.locator("#reset").click();expect(page.locator("#axesA input")).to_have_count(0)
        assert not errors,errors
        browser.close()
print("Variable SFNT axis, WOFF2 hash-bound manifest and two-font comparison passed")
