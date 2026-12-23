"""Two editable lumped-parameter diagrams. Run python3 -B mechanics.py DIR."""
from html import escape
from pathlib import Path
import math
import re
import sys
from flow_extra import Drawing

BLUE, RED, INK = "#246A9F", "#C22330", "#181818"


def mathlabel(p, x, y, s, size=30, color=INK):
    """Single-letter variables, one-character subscripts, and upright digits."""
    chunks = []
    for a in re.findall(r"_.|sin|.",s):
        if a[0] == "_":
            n = a[1]
            chunks.append(f'<tspan dy="{size*.22:g}" font-style="{"italic" if n.isalpha() else "normal"}" font-size="{size*.72:g}">{escape(n)}</tspan><tspan dy="{-size*.22:g}">&#8203;</tspan>')
        else:
            it = "italic" if a.isalpha() and a not in ("d","sin") else "normal"
            a = " " if a == " " else a
            chunks.append(f'<tspan font-style="{it}">{escape(a)}</tspan>')
    p.nodes.append(f'<text x="{x}" y="{y+size*.30:g}" fill="{color}" font-size="{size}">'+''.join(chunks)+'</text>')


def element(p, kind, x1, x2, y):
    """Two-terminal element on a horizontal axis, including both end rods."""
    x = (x1+x2)/2
    assert x2-x1 >= 106
    if kind == "spring":
        points = " ".join(f"L{x-44+8*i} {y+(-16 if i%2==0 else 16)}" for i in range(12))
        p.path(f"{x1} {y} H{x-50} {points} L{x+50} {y} H{x2}",INK,2.8)
    elif kind == "damper":
        p.path(f"{x1} {y} H{x-33} M{x+29} {y-16} H{x-33} V{y+16} H{x+29}", INK,2.8)
        p.path(f"{x-4} {y-13} v26 M{x-4} {y} H{x2}",INK,3.5)
    elif kind == "inerter":
        p.path(f"{x1} {y} H{x-37} M{x+37} {y} H{x2}",INK,2.8)
        p.box(x-37,y-20,74,40,"#E5EDF3",INK,sw=2.6)
        for j in range(-30,31,15):
            for sign in (-1,1):
                p.path(f"{x+j-6} {y-15*sign} l12 {30*sign}",INK,1.4)
    else:
        raise ValueError(kind)


def pair(p, x1, x2, y, sub, *, labelsize=27):
    """Spring and damper have identical terminal nodes on the two side rails."""
    p.path(f"{x1} {y-30} v60 M{x2} {y-30} v60",INK,2.8)
    for kind,dy,var in [("spring",-30,"k"),("damper",30,"c")]:
        element(p,kind,x1,x2,y+dy)
        mathlabel(p,x1+36,y+dy-19,var+"_"+sub,labelsize)


def block(p,x,y,w,h,sub,shade="#DADADA"):
    p.box(x,y,w,h,shade,INK,sw=3)
    mathlabel(p,x+w/2,y+h/2-2,"m_"+sub,35)


def storey(p,left,right,top,bottom,sub):
    """Upper right rod anchors at upper mass, lower left rod at lower mass."""
    y = (top+bottom)/2
    p.path(f"{left} {bottom} V{y+30} M{right} {top} V{y-30}",INK,3)
    pair(p,left,right,y,sub)


def coord(p,x,y,s,color=BLUE):
    p.arrow((x,y),(x+92,y),color=color,sw=3.1,head=14)
    mathlabel(p,x+46,y-26,s,30,color)


def isolated():
    p=Drawing(1200,578,"Single-story base-isolated structure with a parallel inerter")
    for x,y,w,h,s in [(365,20,470,395,"Superstructure and base slab"),
                       (60,236,286,198,"Isolation layer"),(854,236,286,198,"Inerter")]:
        p.box(x,y,w,h,"none",BLUE,dash="11 7",sw=2.2)
        p.text(x+w/2,y+28,s,28,BLUE)
    block(p,398,84,404,69,"s")
    block(p,398,331,404,70,"b","#C6C6C6")
    storey(p,457,743,153,331,"s")
    coord(p,850,120,"u_s")
    coord(p,642,315,"u_b")
    p.path("35 277 V451 H1165 V277",INK,4)
    for x in [470,730]:
        p.nodes.append(f'<circle cx="{x}" cy="426" r="25" fill="white" stroke="{INK}" stroke-width="3"/>')
    pair(p,92,314,354,"b")
    p.path("35 354 H92 M314 354 H398",INK,3)
    element(p,"inerter",802,1165,354)
    mathlabel(p,984,306,"b",32)
    p.text(600,477,"Moving ground",26)
    coord(p,887,504,"x_g")
    p.text(253,540,"Absolute displacement",26)
    mathlabel(p,440,540,"x_i",30)
    p.text(710,540,"Relative to ground",26)
    mathlabel(p,989,540,"u_i = x_i − x_g",30)
    return p.svg()


def multistory():
    p=Drawing(1130,850,"Two-story structure and ideal linear viscoelastic isolation law")
    for sub,y,shade in [("2",47,"#DDD"),("1",268,"#D1D1D1"),("b",489,"#BCBCBC")]:
        block(p,49,y,349,63,sub,shade)
        coord(p,399,y+33,"u_"+sub,RED)
    for sub,y in [("2",110),("1",331),("b",552)]:
        storey(p,96,351,y,y+158,sub)
    p.box(24,710,411,11,"#888",INK,sw=2)
    for x in range(40,436,18):
        p.path(f"{x} 722 l-13 14",INK,1.6)
    p.text(179,762,"Moving ground",26)
    coord(p,335,778,"x_g",RED)
    for y,h in [(29,330),(384,381)]:
        p.box(538,y,560,h,"none",RED,17,"9 6",2.2)
    p.text(818,66,"Linear viscoelastic isolator",30,BLUE)
    pair(p,700,936,166,"b")
    p.path("649 166 H700 M936 166 H987",INK,3)
    for x,s in [(649,"x_g"),(987,"x_b")]:
        p.nodes.append(f'<circle cx="{x}" cy="166" r="6" fill="{INK}"/>')
        mathlabel(p,x,137,s,29)
    mathlabel(p,818,259,"u_b = x_b − x_g",31)
    mathlabel(p,818,313,"F_b = k_b u_b + c_b du_b/dt",31)
    p.text(818,423,"Harmonic response",30,BLUE)
    # u = U sin(theta), F = k U sin(theta) + c omega U cos(theta).
    # Axis scaling is schematic. Positive F denotes the resisting term on the LHS.
    def pt(t):
        return 818+169*math.sin(t), 578-82*math.sin(t)-62*math.cos(t)
    p.arrow((610,578),(1023,578),sw=1.9,head=10)
    p.arrow((818,698),(818,456),sw=1.9,head=10)
    mathlabel(p,1052,580,"u_b",27)
    mathlabel(p,791,459,"F_b",27)
    p.nodes.append('<path d="M649 660 L987 496" stroke="#777" stroke-width="1.9" stroke-dasharray="7 5"/>')
    coords = [pt(j*math.pi/120) for j in range(240)]
    p.path(" L".join(f"{x:.3f} {y:.3f}" for x,y in coords)+" Z",BLUE,3.2)
    for t in (.53,math.pi+.53):
        x,y = pt(t)
        dx,dy = 169*math.cos(t), -82*math.cos(t)+62*math.sin(t)
        deg = math.degrees(math.atan2(dy,dx))
        p.nodes.append(f'<path d="M8 0 L-8 -5 L-8 5 Z" transform="translate({x} {y}) rotate({deg})" fill="{BLUE}"/>')
    mathlabel(p,818,725,"u_b = U sin(ωt)",29)
    p.text(228,817,"Absolute displacement",26)
    mathlabel(p,403,817,"x_i",29)
    p.text(654,817,"Relative to ground",26)
    mathlabel(p,923,817,"u_i = x_i − x_g",29)
    return p.svg()


if __name__=="__main__":
    out=Path(sys.argv[1])
    out.mkdir(parents=True,exist_ok=True)
    for name,fn in [("F10",isolated),("F11",multistory)]:
        (out/(name+".svg")).write_text(fn(),encoding="utf-8")
