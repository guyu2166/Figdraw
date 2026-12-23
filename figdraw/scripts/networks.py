"""Generate F02–F04 and F09: python3 -B networks.py DIR. Requires sibling flow_extra.py."""
from math import sin, pi
from pathlib import Path
from sys import argv
from flow_extra import Drawing

ENC, STATIC, FUSE, DEC = "#EEEEDB", "#F9F5EC", "#FFF5DE", "#F2F6FB"
PEACH, GRAY, PINK = "#FFDBBC", "#EEEEEE", "#F8DED8"
BLUE, GOLD, GREEN, INK, NAVY = "#0085C7", "#F5C449", "#718B33", "#515357", "#122CAA"
PURPLE, RED = "#702D88", "#B3342B"
CHANNELS=(8,16,32)
STEPS=96
HORIZON=12

def panel(p,x,y,w,h,c):
    p.box(x,y,w,h,c,"#333333",24,"16 9",2.5)

def arrow(p,x,y,X,c):
    p.arrow((x,y),(X,y),color=c,sw=12,head=17)

def slab(p,x,y,w,h,s,c,flip=False):
    d=-15 if flip else 15
    p.path(f"{x-w/2} {y-h/2+d} l{w} {-2*d} v{h} l{-w} {2*d} Z","#716966",1.5,c)
    p.nodes.append(f'<g transform="translate({x} {y}) rotate(-90)">')
    p.text(0,0,s,25)
    p.nodes.append('</g>')

def wave(p,x,y,c,flip=False,out=False):
    slab(p,x,y,66,275,"","white",flip)
    n=HORIZON if out else STEPS
    pts=[]
    for i in range(n):
        t=i/(n-1)
        z=(13*sin(2*pi*t+1.2)+6*sin(9*pi*t)) if flip else 17*sin(2*pi*t-.9)+4*sin(14*pi*t)
        if out:
            z=14*sin(3*t-.7)-6+2*sin(11*t)
        pts.append(f"{x+z:.2f} {y+112-224*t:.2f}")
    p.path(" L".join(pts),c,3.3)

def rotated(p,x,y,label):
    p.nodes.append(f'<g transform="translate({x} {y}) rotate(-90)">')
    p.text(0,0,label,26)
    p.nodes.append('</g>')

def overview():
    p=Drawing(1690,886,"Indoor temperature forecast from two time series and room features")
    panel(p,14,16,681,355,ENC)
    panel(p,995,16,681,355,ENC)
    panel(p,14,397,681,351,STATIC)
    panel(p,995,397,681,351,DEC)
    panel(p,720,16,250,732,FUSE)
    for right,caption,wavecolor in [(False,"Indoor temperature",INK),(True,"Outdoor temperature",NAVY)]:
        def X(x):
            return 1690-x if right else x
        p.text(X(276),52,caption,29,PURPLE)
        p.text(X(580),52,"Encoder",30,RED)
        wave(p,X(78),194,wavecolor,right)
        rotated(p,X(142),194,"(96, 1)")
        for j,ch in enumerate(CHANNELS):
            x=256+178*j
            arrow(p,X(175 if j==0 else x-135),198,X(x-40),BLUE)
            slab(p,X(x),198,73,209-29*j,f"({STEPS//2**(j+1)}, {ch})",PEACH)
        arrow(p,X(653),198,X(779),GREEN)
        p.text(X(347),343,"Temporal features",25,BLUE)
    p.text(845,54,"(12, 64)",28)
    p.text(845,710,"Fusion",28,BLUE)
    for y,cs in [(198,[PEACH,PEACH]),(579,[GRAY,"#BBA6CD"])]:
        for j,c in enumerate(cs):
            x=785+60*j
            p.path(f"{x} {y-56} l60 -17 v129 l-60 17 Z","#736774",1.5,c)
            if not j:
                p.nodes.append(f'<g transform="translate(0 -17)">')
            else:
                p.nodes.append('</g>')
    p.arrow((845,263),(845,307),color=INK,sw=12,head=17)
    slab(p,845,386,69,133,"(12, 32)","#BBA6CD")
    p.arrow((845,469),(845,504),color=GREEN,sw=12,head=17)
    p.text(845,669,"(12, 64)",27)
    p.text(343,432,"Room features",30,PURPLE)
    for x,s,h in [(70,"(4,)",84),(252,"(3, 8)",124),(430,"(6, 16)",161),(612,"(12, 32)",199)]:
        slab(p,x,576,63,h,s,GRAY)
    for a,b,c in [(106,218,NAVY),(287,395,GOLD),(465,576,GOLD),(649,779,GREEN),(911,1030,INK)]:
        arrow(p,a,579,b,c)
    p.text(352,707,"Area, height, window-to-wall ratio, occupancy limit",24,BLUE)
    p.text(1092,434,"Decoder",29,RED)
    p.text(1434,434,"Indoor temperature forecast",29,PURPLE)
    for x,s,h in [(1069,"(768,)",116),(1234,"(64,)",143),(1399,"(12,)",175),(1516,"(12, 1)",202)]:
        slab(p,x,574,66,h,s,PINK)
    for a,b,c in [(1106,1197,NAVY),(1271,1362,NAVY),(1436,1479,INK),(1553,1598,INK)]:
        arrow(p,a,579,b,c)
    wave(p,1634,573,"#D72B28",out=True)
    p.text(1304,707,"Flatten, project and reshape",25,BLUE)
    p.box(14,771,1662,65,"#F8F8F8","#333333",0,"16 9",2)
    for x,c,t,offset in [(32,BLUE,"Conv1D + pool",156),(329,GOLD,"Upsample + Conv1D",179),
                         (671,GREEN,"Concatenate",143),(948,INK,"Reshape or 1 × 1 conv",195),
                         (1346,NAVY,"Dense projection",175)]:
        arrow(p,x,804,x+58,c)
        p.text(x+offset,804,t,24)
    p.text(845,862,"Shapes exclude the batch dimension. Sequence axes are time and channels. The forecast spans the next 12 steps.",24)
    return p.svg()

def encoder():
    p=Drawing(1570,432,"Temporal encoder applied separately to both temperature histories")
    panel(p,15,14,1520,404,ENC)
    p.text(756,51,"Indoor and outdoor temperature histories",33,PURPLE)
    p.text(1420,51,"Encoder",32,RED)
    wave(p,97,223,INK)
    p.text(217,88,"(96, 1)",26)
    for j,ch in enumerate(CHANNELS):
        x=143+j*458
        arrow(p,x,219,x+363,BLUE)
        p.text(x+177,151,f"Conv1D, {ch} filters\nKernel 5, stride 1, same",25)
        p.text(x+177,293,"MaxPool1D, size 2, stride 2\nReLU",25)
        slab(p,x+407,219,75,260-45*j,f"({STEPS//2**(j+1)}, {ch})",PEACH)
    arrow(p,1508,219,1563,GREEN)
    p.text(770,385,"Each branch maps 96 observations to 12 time steps with 32 channels.",25,BLUE)
    return p.svg()

def features():
    p=Drawing(1570,360,"Static room features projected to match the temporal encoders")
    panel(p,15,14,1520,332,STATIC)
    p.text(156,53,"Room features",32,PURPLE)
    p.text(1234,53,"Feature extraction",30,BLUE)
    slab(p,83,188,47,99,"(4,)",GRAY)
    for j,(s,u,v) in enumerate([("(3, 8)","Dense, 24 units","ReLU\nReshape to (3, 8)"),
                                 ("(6, 16)","Upsample by 2","Conv1D, 16 filters\nKernel 3, same + ReLU"),
                                 ("(12, 32)","Upsample by 2","Conv1D, 32 filters\nKernel 3, same + ReLU")]):
        x=117+j*467
        arrow(p,x,174,x+356,NAVY if j==0 else GOLD)
        p.text(x+177,123,u,27)
        p.text(x+177,239,v,25)
        slab(p,x+401,174,71,142+28*j,s,GRAY)
    arrow(p,1492,174,1563,GREEN)
    p.text(765,311,"Static inputs are floor area, ceiling height, window-to-wall ratio and occupancy limit.",24,BLUE)
    return p.svg()


def physics():
    """One zone, passive heat transfer, constant time step and known mixing factor."""
    p=Drawing(1600,1040,"Physics-constrained recurrent model of indoor temperature")
    black="#242424"
    def line(x,y,a,b):
        p.arrow((x,y),(a,b),sw=3,head=13)
    def dot(x,y,r,c):
        p.nodes.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')
    def subtext(x,y,s,size=27,c=black):
        import re
        s=re.sub(r"_\{([^}]+)\}",r'<tspan dy="7" font-size="70%">\1</tspan><tspan dy="-7">&#8203;</tspan>',s)
        p.nodes.append(f'<text x="{x}" y="{y+size*.32:g}" font-size="{size}" fill="{c}">{s}</text>')
    for x,s in [(93,"Input"),(345,"LSTM 1"),(613,"LSTM 2"),(900,"Shared dense layers"),
                (1174,"Prediction"),(1431,"Constraint")]:
        p.text(x,44,s,30)
    p.box(751,83,298,457,"white","#ABABAB",28,sw=3)
    p.box(1098,83,152,457,"#FFC18F","none",18)
    p.box(1325,83,217,457,"#F5F8FD","#748EAB",20,"12 6",3)
    for j,(y,k) in enumerate([(147,"0"),(306,"1"),(476,"N")]):
        dot(93,y,43,black)
        subtext(93,y,"x_{"+k+"}",31,"white")
        line(142,y,263,y)
        for x in (345,613):
            p.box(x-78,y-38,156,76,"#D8DFED","none",10)
            p.text(x,y,"LSTM",29)
            if not j:
                for z,t,sign in [(x-24,"h",-1),(x+24,"c",1)]:
                    line(z,187,z,264)
                    p.text(z+sign*24,222,t,26)
        line(425,y,533,y)
        line(693,y,757,y)
        for q in (y-24,y+24):
            for v in (y-24,y+24):
                p.path(f"806 {q} L993 {v}","#545454",2)
            dot(806,q,15,"#828282")
            dot(993,q,15,"#828282")
        line(1049,y,1097,y)
        subtext(1174,y,"f_{"+k+"}",34)
    for x in [93,321,369,589,637,900,1174]:
        for y in (375,391,407):
            dot(x,y,4,black)
    line(1250,308,1323,308)
    p.text(1434,159,"First-order\nheat balance",28,"#304C67")
    subtext(1434,245,"f_{k+1} − f_{k}",29)
    line(1434,279,1434,341)
    p.text(1434,391,"Discrete\nresidual",28,"#304C67")
    subtext(1434,471,"r_{k}",36)
    p.arrow((1174,540),(1174,574),(273,574),(273,615),sw=3)
    p.arrow((1434,541),(1434,593),(1051,593),(1051,615),sw=3)
    p.box(35,617,476,126,"white","#EFAB77",16,sw=3)
    p.text(273,649,"Data and initial condition",27)
    subtext(273,703,"e_{k} = f_{k} − y_{k},    e_{0} = f_{0} − T_{0}",29)
    p.box(547,617,1016,126,"white","#8497AE",16,sw=3)
    p.text(1055,649,"Passive heat transfer over equal time steps",27)
    subtext(1055,703,"r_{k} = f_{k+1} − f_{k} − α (u_{k} − f_{k}),  0 ≤ k &lt; N",30)
    line(273,744,273,792)
    line(1055,744,1055,792)
    p.box(35,794,1087,85,"#FBE7DF","none",8)
    subtext(578,836,"Loss = mean(e_{1}², …, e_{N}²) + e_{0}² + λ mean(r_{0}², …, r_{N−1}²)",32)
    line(1123,836,1194,836)
    p.box(1196,795,367,83,"#C3DBF1","#6D879E",12)
    p.text(1379,836,"Update model weights",27)
    subtext(800,928,"x_{k} = (u_{k}, T_{0})     •     u_{k} is outdoor temperature, T_{0} is initial indoor temperature, and y_{k} is measured indoor temperature.",25)
    subtext(800,984,"The network estimates indoor temperature f_{k}. The heat transfer factor 0 &lt; α &lt; 1 is fixed, and λ &gt; 0 weights the residual loss.",25)
    return p.svg()

if __name__=="__main__":
    out=Path(argv[1])
    out.mkdir(parents=True,exist_ok=True)
    for i,fn in [(2,overview),(3,encoder),(4,features),(9,physics)]:
        (out/f"F{i:02}.svg").write_text(fn(),encoding="utf-8")
