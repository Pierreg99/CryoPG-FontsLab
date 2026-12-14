from pathlib import Path
import tempfile
import unittest
from fontTools.ttLib import TTCollection, TTFont, TTLibError
from fontslab_generator import generate
from fontslab_sdk import metadata, convert

class CollectionTests(unittest.TestCase):
    def test_indexed_faces_and_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);paths=[]
            for n,cp in enumerate((65,66)):
                path=root/f"face{n}.ttf"
                generate({"family":f"Cryo Collection {n}","glyphs":[{"codepoint":cp,"advance":600,"commands":[["M",0,0],["L",300,700],["L",600,0],["Z"]]}]},path)
                paths.append(path)
            coll=TTCollection()
            coll.fonts=[TTFont(p) for p in paths]
            collection=root/"faces.ttc"
            try:coll.save(collection)
            finally:coll.close()
            for n in (0,1):
                expected=metadata(paths[n])
                self.assertEqual(metadata(collection,n),expected)
                out=root/f"out{n}.woff2"
                convert(collection,out,n)
                self.assertEqual(metadata(out),expected)
            for index in (-1,2):
                with self.assertRaises((TTLibError,IndexError)):
                    metadata(collection,index)
