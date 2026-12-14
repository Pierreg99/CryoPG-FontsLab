"""Generate a unique, original test font, never a third-party font."""
from pathlib import Path
import sys
import uuid
from fontslab_generator import generate
out=Path(sys.argv[1])
family="Cryo QA "+uuid.uuid4().hex[:12]
generate({"family":family,"glyphs":[{"codepoint":65,"advance":600,"commands":[["M",0,0],["L",300,700],["L",600,0],["Z"]]}]},out)
print(family)
