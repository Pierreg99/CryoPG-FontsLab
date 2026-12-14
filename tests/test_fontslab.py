import json
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch
import fontslab

def structural_fixture():
    tags = [b"head", b"name", b"cmap", b"maxp"]
    start = 12 + 16 * len(tags)
    return struct.pack(">4sHHHH", b"\x00\x01\x00\x00", len(tags), 0, 0, 0) + b"".join(
        struct.pack(">4sIII", tag, 0, start+i*4, 4) for i, tag in enumerate(tags)
    ) + b"\x00" * 16

class FontsLabTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.font = self.root / "sample.ttf"
        self.font.write_bytes(structural_fixture())
        self.license = self.root / "license.txt"
        self.license.write_text("Test fixture, not a renderable font")

    def test_inspect(self):
        data, info = fontslab.inspect_font(self.font)
        self.assertEqual(info["tables"], 4)
        self.assertEqual(info["bytes"], len(data))

    def test_invalid(self):
        self.font.write_bytes(b"bad")
        with self.assertRaises(ValueError):
            fontslab.inspect_font(self.font)

    def test_export_all_targets(self):
        for target in fontslab.TARGETS:
            out = self.root / target
            fontslab.export(target, self.font, out, self.license)
            manifest = json.loads((out / "manifest.json").read_text())
            self.assertTrue((out / manifest["resource"]).is_file())
            self.assertTrue((out / "FONT-LICENSE.txt").is_file())
            with self.assertRaises(FileExistsError):
                fontslab.export(target, self.font, out, self.license)

    def test_install_remove_no_overwrite(self):
        fonts = self.root / "fonts"
        with patch("fontslab.platform.system", return_value="Linux"), patch("fontslab.font_directory", return_value=fonts), patch("fontslab.refresh"):
            fontslab.install(self.font)
            with self.assertRaises(FileExistsError):
                fontslab.install(self.font)
            target = next(fonts.iterdir())
            target.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                fontslab.remove(self.font)
            target.write_bytes(self.font.read_bytes())
            fontslab.remove(self.font)
            self.assertFalse(target.exists())

if __name__ == "__main__":
    unittest.main()
