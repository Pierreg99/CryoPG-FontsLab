import tempfile
from pathlib import Path
import unittest
from fontTools.ttLib import TTFont
from fontslab_generator import generate

class KerningTests(unittest.TestCase):
    def test_pair_positioning_and_rejections(self):
        glyph=lambda code: {"codepoint":code,"advance":600,"commands":[["M",0,0],["L",300,700],["L",600,0],["Z"]]}
        project={"family":"Cryo Original","glyphs":[glyph(65),glyph(86)],"kerning":[{"left":65,"right":86,"value":-80}]}
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"kern.ttf"
            generate(project,out)
            with TTFont(out) as font:
                self.assertIn("GPOS",font)
                self.assertIn("kern",[f.FeatureTag for f in font["GPOS"].table.FeatureList.FeatureRecord])
                lookup=font["GPOS"].table.LookupList.Lookup[0].SubTable[0]
                self.assertEqual(lookup.Coverage.glyphs,["uni0041"])
                pair=lookup.PairSet[0].PairValueRecord[0]
                self.assertEqual(pair.SecondGlyph,"uni0056")
                self.assertEqual(pair.Value1.XAdvance,-80)
            for bad in ([{"left":65,"right":99,"value":-80}],[{"left":65,"right":86,"value":3000}],[{"left":65,"right":86,"value":-80}]*2):
                project["kerning"]=bad
                rejected=Path(tmp)/"rejected.ttf"
                with self.assertRaises(ValueError):generate(project,rejected)
                self.assertFalse(rejected.exists())
