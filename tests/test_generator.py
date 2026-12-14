import tempfile
from pathlib import Path
import unittest
from fontTools.ttLib import TTFont
from fontslab_generator import generate
class GeneratorTests(unittest.TestCase):
    def test_cubic_to_ttf(self):
        project={"family":"Cryo Original","glyphs":[{"codepoint":65,"advance":800,"commands":[["M",100,0],["C",200,700,400,700,500,0],["L",100,0],["Z"]]}]}
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"original.ttf"
            generate(project,path)
            with TTFont(path) as font:
                self.assertIn(65,font.getBestCmap())
                self.assertGreater(font["glyf"]["uni0041"].numberOfContours,0)
                self.assertEqual(font["hmtx"]["uni0041"][0],800)
            with self.assertRaises(FileExistsError):generate(project,path)
            project["glyphs"][0]["commands"]=[["L",10,10]]
            with self.assertRaises(ValueError):generate(project,Path(tmp)/"invalid.ttf")
