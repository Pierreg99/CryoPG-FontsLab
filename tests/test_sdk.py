from pathlib import Path
import tempfile
import unittest
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontslab_sdk import metadata, convert, inventory

def fixture(path):
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder([".notdef","A"])
    fb.setupCharacterMap({65:"A"})
    glyphs = {}
    for name in (".notdef","A"):
        pen = TTGlyphPen(None)
        glyphs[name] = pen.glyph()
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics({".notdef":(500,0),"A":(500,0)})
    fb.setupHorizontalHeader(ascent=800,descent=-200)
    fb.setupNameTable({"familyName":"Cryo Fixture","styleName":"Regular","uniqueFontIdentifier":"CryoFixture-Regular","fullName":"Cryo Fixture Regular","psName":"CryoFixture-Regular"})
    fb.setupOS2(sTypoAscender=800,sTypoDescender=-200,usWinAscent=800,usWinDescent=200)
    fb.setupPost()
    fb.save(path)

class SDKTests(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            font = root/"sample.ttf"
            fixture(font)
            expected = metadata(font)
            self.assertEqual(expected["family"],"Cryo Fixture")
            self.assertEqual(expected["unicode_count"],1)
            for ext in (".woff",".woff2"):
                dest = root/("out"+ext)
                convert(font,dest)
                self.assertEqual(metadata(dest),expected)
                with self.assertRaises(FileExistsError):
                    convert(font,dest)
            self.assertEqual(len(inventory(root)),3)
            with self.assertRaises(ValueError):
                convert(font,root/"bad.otf")
