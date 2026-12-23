"""Editable fluid inerter schematic. Run python3 -B inerter.py DIR.

Terminal 2 moves with the piston rod. Terminal 1 moves with the barrel.
Both end displacements are positive to the right. The right-hand rod is
free to slide within the housing bracket. Its end never touches terminal 1.
"""
from math import pi, sin, cos
from pathlib import Path
import sys
from flow_extra import Drawing
from mechanics import element, mathlabel

INK, RED, WATER, STEEL = "#192630", "#B42B25", "#C4E7F7", "#D9E1E6"


def node(d, x, y, r=6, color="#126782"):
    d.nodes.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')


def callout(d, x, y, text, point, elbow):
    d.text(x, y, text, 28, INK)
    x0,y0 = point
    x1,y1 = elbow
    d.path(f"{x0} {y0} L{x1} {y1} H{x}", INK, 1.9)
    node(d,x0,y0,3.1,INK)


def pipe(d):
    """One continuous conduit between two open ports. Its crossings are projections."""
    # The lead-ins end on the chamber interiors. Overpaint the two short
    # sections of cylinder wall at the ports, keeping the bore open there.
    def stroke(path):
        d.path(path,INK,20)
        d.nodes.append('<g stroke-linecap="round">')
        d.path(path,WATER,15)
        d.nodes.append("</g>")
    def turn(t):
        return 230+92*t/(2*pi)+34*sin(t), 122+49*cos(t)
    # Occlude the back of each coil at the apparent crossing; two overlapping
    # strokes meet at the bottom of each turn with a common tangent.
    stroke("184 219 V185 Q184 171 198 171 H230")
    for i in range(4):
        points = [turn((i+k/180)*2*pi) for k in range(181)]
        stroke(" L".join(f"{x:.2f} {y:.2f}" for x,y in points))
        # The front leg passes over the rear leg of the same coil.
        stroke(" L".join(f"{x:.2f} {y:.2f}" for x,y in points[91:177]))
    stroke("598 171 H630 Q644 171 644 185 V219")


def terminals(d, left, right, y, offset):
    for x,n in ((left,2),(right,1)):
        d.path(f"{x} {y} v-{offset}", RED, 1.7)
        d.arrow((x,y-offset),(x+67,y-offset),color=RED,sw=2.8,head=12)
        mathlabel(d,x+29,y-offset-26,"x_"+str(n),31,RED)
        node(d,x,y)
        d.text(x,y+38,"Terminal "+str(n),25,INK)


def hardware(d):
    d.nodes.append('<g id="fluid-inerter-section">')
    # The bracket attaches to the two outer corners of the right end cap.
    d.path("673 210 H741 V334 H673 M741 272 H838",INK,5)
    d.box(145,200,534,144,STEEL,INK,sw=2.8)
    d.box(157,212,510,120,WATER,INK,sw=2.4)
    pipe(d)
    # Symmetric through-rod piston with equal effective areas.
    d.box(117,261,585,22,"#FAFAFA",INK,sw=2.6)
    d.box(373,212,54,120,"#76AED4",INK,sw=3)
    d.path("66 272 H117",INK,3.3)
    terminals(d,66,838,272,72)
    callout(d,253,23,"Helical conduit",(354,94),(305,43))
    callout(d,642,116,"Cylinder",(672,205),(702,136))
    callout(d,207,409,"Piston rod",(258,272),(219,384))
    callout(d,391,409,"Piston",(401,307),(437,384))
    callout(d,580,409,"Fluid",(501,307),(538,384))
    d.nodes.append("</g>")


def friction(d, left, right, y):
    """Left fork grips a slider that attaches only to the right terminal."""
    x=(left+right)/2
    d.path(f"{left} {y} H{x-76} V{y-17} H{x-44} M{x-76} {y} V{y+17} H{x-44}",INK,2.8)
    for yy in (y-22,y+12):
        d.box(x-44,yy,88,10,"#8FABC0",INK,sw=2.3)
    d.box(x-32,y-12,96,24,"#E8EDF1",INK,sw=2.5)
    d.path(f"{x+64} {y} H{right}",INK,2.8)


def model(d):
    d.nodes.append('<g id="parallel-two-terminal-model" transform="translate(100 0)">')
    d.box(850,14,755,418,"white",INK,19,"9 6",2.2)
    left,right=1038,1414
    upper,y,lower=103,224,354
    d.path(f"{left} {upper} V{lower} M{right} {upper} V{lower} M930 {y} H{left} M{right} {y} H1515",INK,2.8)
    element(d,"inerter",left,right,upper)
    element(d,"damper",left,right,y)
    friction(d,left,right,lower)
    for x in [left,right]:
        node(d,x,y,4.8,INK)
    terminals(d,930,1515,y,65)
    for x,yy,title,var in [(1210,54,"Inertance","b"),(1212,177,"Viscous damping","c"),
                           (1201,303,"Coulomb friction","F_f")]:
        d.text(x,yy,title,28,INK)
        mathlabel(d,x+(82 if var=="b" else 125),yy,var,29,INK)
    d.nodes.append("</g>")


def inerter():
    d=Drawing(1720,448,"Fluid inerter and equivalent two-terminal model")
    hardware(d)
    model(d)
    return d.svg()


if __name__=="__main__":
    out=Path(sys.argv[1])
    out.mkdir(parents=True,exist_ok=True)
    (out/"F14.svg").write_text(inerter(),encoding="utf-8")
