"""Guard toolkit version metadata; generated single-font packages are independent."""
from pathlib import Path
import re
import unittest
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
class VersionAlignmentTests(unittest.TestCase):
    def test_toolkit_versions(self):
        def read(p):return (ROOT/p).read_text(encoding="utf-8")
        version=re.search(r'^version = "([^"]+)"',read("pyproject.toml"),re.M).group(1)
        for path in ("installers/arch/PKGBUILD","installers/alpine/APKBUILD"):
            self.assertEqual(re.search(r'^pkgver=(.+)$',read(path),re.M).group(1),version)
        self.assertEqual(re.search(r'version = "([^"]+)"',read("installers/nix/default.nix")).group(1),version)
        package=ET.fromstring(read("installers/windows/FontsLab.wxs")).find("{*}Package")
        self.assertEqual(package.attrib["Version"],version)
        self.assertEqual(re.search(r"versionName '([^']+)'",read("android/app/build.gradle")).group(1),version)
