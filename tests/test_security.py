from pathlib import Path
import tempfile
import unittest
from test_sdk import fixture
from fontslab_security import inspect_worker, subset_font
from fontslab_sdk import metadata

class SecurityTests(unittest.TestCase):
    def test_subset_and_worker(self):
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/"source.ttf"
            dst=Path(tmp)/"subset.ttf"
            fixture(src)
            self.assertEqual(inspect_worker(src)["family"],"Cryo Fixture")
            subset_font(src,dst,"A")
            self.assertEqual(metadata(dst)["unicode_count"],1)
            with self.assertRaises(FileExistsError):
                subset_font(src,dst,"A")
            with self.assertRaises(ValueError):
                inspect_worker(src,0)
