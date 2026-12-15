"""Container-only metadata worker; exit 2 denotes expected invalid input."""
import json
import struct
import sys
from fontTools.ttLib import TTLibError
from fontslab_sdk import metadata

if __name__=="__main__":
    if len(sys.argv)!=2:sys.exit(2)
    try:
        result=metadata(sys.argv[1])
    except (OSError,ValueError,TTLibError,KeyError,IndexError,struct.error):
        print("Font rejected",file=sys.stderr)
        sys.exit(2)
    print(json.dumps(result,ensure_ascii=True))
