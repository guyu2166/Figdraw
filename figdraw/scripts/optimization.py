"""Run python3 -B optimization.py DIR with flow_extra.py in this directory."""
from pathlib import Path
from sys import argv
from flow_extra import Drawing

TERMINAL = "#FFF2CC"
PROCESS = "#E7E6E6"
DECISION = "#FCE4D6"
OUTPUT = "#D6E0F0"
BRANCH = "#AE1010"


def annealing():
    """Minimize f with a fixed number of proposals at each temperature."""
    p = Drawing(1050, 1530, "Simulated annealing for minimization")
    c = 480

    def box(x,y,w,h,caption,color=PROCESS,r=0):
        p.box(x-w/2,y-h/2,w,h,color,"black",r,sw=2.2)
        p.text(x,y,caption,29)

    def test(y,halfwidth,halfheight,caption):
        p.path(f"{c-halfwidth} {y} L{c} {y-halfheight} L{c+halfwidth} {y} L{c} {y+halfheight} Z",
               "black",2.3,DECISION)
        p.text(c,y,caption,29)

    def arrow(*points):
        p.arrow(*points,sw=2.4,head=14)

    def down(y,Y):
        arrow((c,y),(c,Y))

    def answer(x,y,s):
        p.nodes.append('<g font-style="italic">')
        p.text(x,y,s,30,BRANCH)
        p.nodes.append('</g>')

    box(c,46,192,62,"Start",TERMINAL,25)
    down(77,105)
    box(c,166,706,122,"Minimize f. Choose feasible x and set best b ← x.\nSet T > τ > 0 and a cooling factor 0 < α < 1.\nChoose an integer chain length M ≥ 1.")
    down(227,256)
    box(c,287,440,62,"Reset the trial count k ← 0")
    down(318,350)
    box(c,401,730,102,"Propose a feasible neighbor y of x at temperature T.\nCompute Δ = f(y) − f(x) and draw u uniformly on [0, 1).")
    down(452,480)
    test(557,342,77,"Accept y?\nΔ ≤ 0 or u < exp(−Δ/T)")
    arrow((138,557),(138,672))
    arrow((822,557),(822,672))
    answer(99,618,"Yes")
    answer(863,618,"No")
    box(264,718,396,92,"Set x ← y.\nIf f(x) < f(b), set b ← x.")
    box(745,718,399,92,"Keep the current solution x\nand the best solution b.")
    p.path("264 764 V796 H745 V764",sw=2.4)
    down(796,822)
    box(c,853,320,62,"Set k ← k + 1")
    down(884,916)
    test(975,365,59,"Is k = M?")
    arrow((115,975),(27,975),(27,401),(115,401))
    answer(69,951,"No")
    down(1034,1076)
    answer(439,1054,"Yes")
    test(1135,365,59,"Is αT ≤ τ?")
    arrow((115,1135),(27,1135),(27,1315),(c,1315),(c,1342))
    answer(71,1162,"Yes")
    down(1194,1237)
    answer(442,1216,"No")
    box(c,1268,440,62,"Cool the system. Set T ← αT.")
    arrow((700,1268),(1020,1268),(1020,287),(700,287))
    p.path("283 1342 H711 L677 1418 H249 Z","black",2.2,OUTPUT)
    p.text(c,1380,"Return b and f(b)",30)
    down(1418,1451)
    box(c,1482,192,62,"End",TERMINAL,25)
    return p.svg()


if __name__ == "__main__":
    out=Path(argv[1])
    out.mkdir(parents=True,exist_ok=True)
    (out/"D09.svg").write_text(annealing(),encoding="utf-8")
