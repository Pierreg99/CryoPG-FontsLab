"""Generate a new TrueType font from original vector glyph JSON, not from existing fonts."""
import argparse
import io
import json
from pathlib import Path
from fontTools.fontBuilder import FontBuilder
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontslab import write_new

ARITY={"M":2,"L":2,"Q":4,"C":6,"Z":0}

def coordinate(v):
    if type(v) is not int or not -2048<=v<=2048:
        raise ValueError("Coordinates must be integers between -2048 and 2048")
    return v

def outline(commands):
    if not isinstance(commands,list) or len(commands)>1024:
        raise ValueError("Invalid command list")
    pen=TTGlyphPen(None)
    curve=Cu2QuPen(pen,max_err=1.0,reverse_direction=False)
    opened=False
    segments=0
    for cmd in commands:
        if not isinstance(cmd,list) or not cmd or not isinstance(cmd[0],str) or cmd[0] not in ARITY or len(cmd)!=ARITY[cmd[0]]+1:
            raise ValueError("Invalid path command")
        op=cmd[0]
        vals=[coordinate(v) for v in cmd[1:]]
        points=list(zip(vals[::2],vals[1::2]))
        if op=="M":
            if opened: raise ValueError("Close the current contour first")
            curve.moveTo(points[0]); opened=True; segments=0
        elif not opened:
            raise ValueError("Contour must begin with M")
        elif op=="Z":
            if segments<2: raise ValueError("Contour requires at least two segments")
            curve.closePath(); opened=False
        elif op=="L":
            curve.lineTo(points[0]); segments+=1
        elif op=="Q":
            curve.qCurveTo(*points); segments+=1
        else:
            curve.curveTo(*points); segments+=1
    if opened: raise ValueError("Unclosed contour")
    return pen.glyph()

def generate(project,output):
    if not isinstance(project,dict): raise ValueError("Project object required")
    family=project.get("family")
    if not isinstance(family,str) or not 1<=len(family)<=48 or not all(c.isascii() and (c.isalnum() or c in " -") for c in family) or not family.strip():
        raise ValueError("Family: 1–48 ASCII letters, numbers, spaces or hyphens")
    records=project.get("glyphs")
    if not isinstance(records,list) or not 1<=len(records)<=256:
        raise ValueError("Provide 1–256 glyphs")
    output=Path(output)
    if output.suffix.lower()!=".ttf": raise ValueError("Output must be .ttf")
    glyphs={".notdef":TTGlyphPen(None).glyph()}
    metrics={".notdef":(600,0)}
    cmap={}
    for record in records:
        if not isinstance(record,dict): raise ValueError("Glyph object required")
        code=record.get("codepoint"); advance=record.get("advance")
        if type(code) is not int or not 32<=code<=0x10FFFF or 0xD800<=code<=0xDFFF or code in cmap:
            raise ValueError("Invalid or duplicate Unicode scalar")
        if type(advance) is not int or not 1<=advance<=2048: raise ValueError("Invalid advance")
        name="uni%04X"%code
        glyph=outline(record.get("commands"))
        glyph.recalcBounds(None)
        glyphs[name]=glyph
        metrics[name]=(advance,getattr(glyph,"xMin",0))
        cmap[code]=name
    fb=FontBuilder(1000,isTTF=True)
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=800,descent=-200)
    ps="".join(c for c in family if c.isalnum())+"-Regular"
    if ps=="-Regular": raise ValueError("Family needs a letter or digit")
    fb.setupNameTable({"familyName":family,"styleName":"Regular","uniqueFontIdentifier":ps,
                       "fullName":family+" Regular","psName":ps})
    fb.setupOS2(sTypoAscender=800,sTypoDescender=-200,usWinAscent=2048,usWinDescent=2048)
    fb.setupPost()
    pairs=project.get("kerning",[])
    if not isinstance(pairs,list) or len(pairs)>4096: raise ValueError("Invalid kerning list")
    seen=set(); positions=[]
    for pair in pairs:
        if not isinstance(pair,dict): raise ValueError("Kerning pair object required")
        left=pair.get("left"); right=pair.get("right"); value=pair.get("value")
        if type(left) is not int or type(right) is not int or left not in cmap or right not in cmap or type(value) is not int or not -2048<=value<=2048 or (left,right) in seen:
            raise ValueError("Invalid or duplicate kerning pair")
        seen.add((left,right))
        positions.append("pos %s %s %d;"%(cmap[left],cmap[right],value))
    if positions:
        addOpenTypeFeaturesFromString(fb.font,"languagesystem DFLT dflt; languagesystem latn dflt; feature kern { "+" ".join(positions)+" } kern;")
    buf=io.BytesIO()
    fb.save(buf)
    write_new(output,buf.getvalue())

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("project",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--confirm-original",required=True,action="store_true")
    args=p.parse_args()
    try:
        with args.project.open("rb") as f: data=f.read(4*1024*1024+1)
        if len(data)>4*1024*1024: raise ValueError("Project exceeds 4 MiB")
        generate(json.loads(data),args.output)
    except (ValueError,OSError) as exc: p.exit(1,str(exc)+"\n")
if __name__=="__main__":main()
