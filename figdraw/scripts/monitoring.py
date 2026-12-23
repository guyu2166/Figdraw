"""Editable schematic elevation. Run python3 -B monitoring.py DIR.

Elevations are symbolic. Drawing coordinates and floor spacing have no
physical units. The example has two aligned accelerometers per selected level.
"""
from pathlib import Path
import sys
from flow_extra import Drawing

INK = "#191D20"
GRAY = "#666D72"


def monitoring():
    p=Drawing(1350,500,"Schematic accelerometer layout in elevation")
    left,right=253,1013
    base,rise=350,61
    levels=["Base","Floor 1","Floor 2","Floor 3","Floor 4","Roof"]
    selected={0,2,4,5}

    def sensor(x,y):
        # The origin is the mounting point. Each arrow indicates positive x.
        p.nodes.append(f'<circle cx="{x}" cy="{y}" r="8" fill="{INK}"/>')
        p.arrow((x+6,y),(x+68,y),color=INK,sw=5,head=17)

    def elevation(y,j):
        sub="R" if j==5 else str(j)
        p.nodes.append(f'<text x="105" y="{y+8}" font-size="30" fill="{INK}">'
                       f'<tspan font-style="italic">z</tspan><tspan dy="7" font-size="21">{sub}</tspan>'
                       + ('<tspan dy="-7"> = 0</tspan>' if j==0 else '') + '</text>')

    # Shallow foundation section with the base elevation at its upper surface.
    p.nodes.append('<g id="foundation">')
    p.path("115 320 H231 V372 H1035 V320 H1151",GRAY,2.5)
    for start,end,y in [(115,231,320),(231,1035,372),(1035,1151,320)]:
        for x in range(start,end-8,10):
            p.path(f"{x} {y+12} l9 -11","#8D969C",1.2)
    p.box(231,350,804,22,"#DDE1E4",INK,sw=2.5)
    p.nodes.append("</g>")

    p.path(f"{left} {base} V45 H{right} V{base}",INK,3)
    for j,label in enumerate(levels):
        y=base-j*rise
        p.nodes.append(f'<g id="level-{j}">')
        if 0<j<5:
            p.path(f"{left} {y} H{right}",INK,2.4)
        # A level tick with an elevation symbol on the left of the section.
        p.path(f"161 {y} H218 M181 {y-7} l-12 14",GRAY,2)
        elevation(y,j)
        p.text(1220,y,label,30,INK)
        if j in selected:
            sensor(left+42,y)
            sensor(right-105,y)
        p.nodes.append("</g>")

    p.nodes.append('<g id="legend">')
    p.text(303,443,"Schematic elevation",30,INK)
    sensor(579,443)
    p.nodes.append('<text x="901" y="452" font-size="28" fill="#191D20">Accelerometer oriented along +<tspan font-style="italic">x</tspan></text>')
    p.nodes.append("</g>")
    return p.svg()


if __name__=="__main__":
    folder=Path(sys.argv[1])
    folder.mkdir(parents=True,exist_ok=True)
    (folder/"F08.svg").write_text(monitoring(),encoding="utf-8")
