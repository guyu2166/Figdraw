"""Editable SVG photo overlay. Run python3 -B photo_labels.py DIR for blank frames.

photo_labels("out", ["one.jpg", "two.png"], embed=True) copies the exact
source bytes, including metadata. Default linked images use relative URLs.
Replace all example labels and target coordinates before using real photos.
"""
from base64 import b64encode
from pathlib import Path
from os.path import relpath
from urllib.parse import quote
from xml.etree.ElementTree import Element, SubElement, ElementTree
from math import hypot

RED, BLACK = "#CE181D", "#151515"
W, H = 488, 296
CAPTIONS = ("Positioning", "Connection", "Grouting", "Test setup")
# One list per panel. Text, label center (x,y), target rectangle (x,y,w,h), color.
NOTES = [
    [("Joint", (375, 62), (120, 187, 108, 58), BLACK)],
    [("Connector", (114, 212), (292, 68, 110, 65), RED)],
    [("Grout inlet", (355, 61), (105, 189, 82, 61), RED)],
    [("Moving platform", (115, 93), (67, 198, 114, 58), BLACK),
     ("Fixed platform", (370, 66), (315, 171, 112, 58), RED)]
]


def _node(group, tag, **attrs):
    return SubElement(group, tag, {k.replace("_","-"):str(v) for k,v in attrs.items()})


def _text(group, x, y, text, size=23, color=BLACK):
    _node(group, "text", x=x, y=y, font_size=size, fill=color).text=str(text)


def _source(path, folder, embed):
    p=Path(path).resolve(strict=True)
    mime={".png":"image/png", ".jpg":"image/jpeg", ".jpeg":"image/jpeg",
          ".webp":"image/webp"}.get(p.suffix.lower())
    if not mime or not p.is_file():
        raise ValueError("Choose a local PNG, JPEG or WebP file.")
    if embed:
        return f"data:{mime};base64,"+b64encode(p.read_bytes()).decode("ascii")
    return quote(Path(relpath(p, folder.resolve())).as_posix(), safe="/")


def _callout(parent, index, note):
    text,(cx,cy),(x,y,w,h),color=note
    g=_node(parent,"g",id=index)
    _node(g,"rect",x=x,y=y,width=w,height=h,fill="none",stroke=color,
          stroke_width=2,stroke_dasharray="9 5")
    # Intersect the leader with the boundary of the marked rectangle.
    dx,dy=x+w/2-cx,y+h/2-cy
    ratio=max(abs(2*dx/w),abs(2*dy/h))
    if ratio<=1:
        raise ValueError("Move the label outside its target rectangle.")
    tipx,tipy=cx+dx*(1-1/ratio),cy+dy*(1-1/ratio)
    ux,uy=dx/hypot(dx,dy),dy/hypot(dx,dy)
    bx,by=tipx-12*ux,tipy-12*uy
    _node(g,"line",x1=cx,y1=cy,x2=bx,y2=by,stroke=RED,stroke_width=2.4)
    _node(g,"polygon",fill=RED,points=f"{tipx},{tipy} {bx-5*uy},{by+5*ux} {bx+5*uy},{by-5*ux}")
    width=20+sum(22 if ord(c)>255 else 11.7 for c in text)
    _node(g,"rect",x=cx-width/2,y=cy-17,width=width,height=34,fill="#FFFDF4",
          fill_opacity=".97",stroke="#C0BDB5",stroke_width=".8")
    _text(g,cx,cy+7,text,22)


def photo_labels(folder, photos=None, *, embed=False, captions=None, notes=None):
    """Use 1–4 photos. Coordinates in notes refer to each 488 × 296 frame."""
    folder=Path(folder)
    photos=[None]*4 if photos is None else list(photos)
    n=len(photos)
    captions=CAPTIONS[:n] if captions is None else captions
    notes=NOTES[:n] if notes is None else notes
    if not 1<=n<=4 or len(captions)!=n or len(notes)!=n:
        raise ValueError("Supply one caption and one note list per frame, at most four.")
    cols=min(n,2)
    width=24+cols*(W+24)
    height=18+((n+1)//2)*(H+68)
    root=Element("svg",{"xmlns":"http://www.w3.org/2000/svg",
                        "xmlns:xlink":"http://www.w3.org/1999/xlink",
                        "viewBox":f"0 0 {width} {height}","width":str(width),
                        "height":str(height),"font-family":"'Times New Roman',SimSun",
                        "font-weight":"400","text-anchor":"middle"})
    _node(root,"title").text="Photo annotation template"
    _node(root,"rect",width=width,height=height,fill="white")
    for i,(file,caption,items) in enumerate(zip(photos,captions,notes)):
        tx=24+(i%2)*(W+24)
        ty=18+(i//2)*(H+68)
        panel=_node(root,"g",id=f"panel-{i+1}",transform=f"translate({tx} {ty})")
        source=_node(panel,"g",id=f"source-{i+1}")
        _node(source,"rect",width=W,height=H,fill="#F1F3F5" if file is None else "white")
        if file is None:
            _text(source,W-86,H-13,"Photo placeholder",18,"#828890")
        else:
            _node(source,"image",width=W,height=H,preserveAspectRatio="xMidYMid meet",
                  **{"xlink:href":_source(file,folder,embed)})
        overlay=_node(panel,"g",id=f"labels-{i+1}")
        _node(overlay,"rect",width=W,height=H,stroke="#697485",fill="none",stroke_width=1.3)
        _node(overlay,"rect",width=89,height=35,fill="#FFDC54")
        _text(overlay,44.5,25,f"Step {i+1}",23)
        for j,note in enumerate(items):
            _callout(overlay,f"target-{i+1}-{j+1}",note)
        _text(panel,W/2,H+36,f"({chr(97+i)}) {caption}",25)
    folder.mkdir(exist_ok=True,parents=True)
    output=folder/"F12.svg"
    ElementTree(root).write(output,encoding="utf-8",xml_declaration=True)
    return output


if __name__=="__main__":
    import sys
    photo_labels(sys.argv[1])
