"""Measured, editable schematic primitives. Page units in mm. Origin at the lower left."""
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
from figstyle import MM, configure, export

INK="#202020"
BLUE="#4472C4"
GREEN="#70AD47"
RED="#E42626"

def page(w=178,h=78):
    fig=plt.figure(figsize=(w*MM,h*MM),layout="none")
    ax=fig.add_axes([0,0,1,1],xlim=(0,w),ylim=(0,h),aspect="equal")
    ax.set_axis_off()
    return fig,ax

def box(ax,x,y,w,h,fill="none",edge=INK,lw=.65,ls="-",hatch=None,text=None,
        color=INK,size=8.5,weight="normal"):
    patch=Rectangle((x,y),w,h,facecolor=fill,edgecolor=edge,lw=lw,ls=ls,hatch=hatch)
    ax.add_patch(patch)
    if text:
        ax.text(x+w/2,y+h/2,text,ha="center",va="center",color=color,
                fontsize=size,fontweight=weight)
    return patch

def arrow(ax,p,q,color=INK,lw=.65,head=7,style="-|>",bend=0):
    a=FancyArrowPatch(p,q,arrowstyle=style,mutation_scale=head,color=color,lw=lw,
                      connectionstyle=f"arc3,rad={bend}",shrinkA=0,shrinkB=0,zorder=3)
    ax.add_patch(a)
    return a

def leader(ax,label,tip,at,align="left",color=INK,size=8.5,weight="normal",bend=0):
    return ax.annotate(label,xy=tip,xytext=at,ha=align,va="center",fontsize=size,
                       fontweight=weight,annotation_clip=False,
                       arrowprops=dict(arrowstyle="-|>",color=color,mutation_scale=7,
                       lw=.62,shrinkA=2,shrinkB=.4,connectionstyle=f"arc3,rad={bend}"))

def dimension(ax,start,end,offset,label,vertical=False,size=8):
    """Draw a dimension parallel to x or y, with given label and signed gap in mm."""
    i=1 if vertical else 0
    j=1-i
    if not offset or start[i]==end[i] or start[j]!=end[j]:
        raise ValueError("Use distinct aligned endpoints and a nonzero extension.")
    sign=1 if offset>0 else -1
    points=[]
    for p in (start,end):
        q=list(p)
        q[j]+=offset
        points.append(q)
        ax.plot([p[0],q[0]+(sign*1.2 if vertical else 0)],
                [p[1],q[1]+(0 if vertical else sign*1.2)],lw=.43,color=INK)
        ax.plot([q[0]-.65,q[0]+.65],[q[1]-.65,q[1]+.65],color=INK,lw=.9)
    ax.plot(*zip(*points),lw=.5,color=INK)
    center=[sum(vals)/2 for vals in zip(*points)]
    center[j]+=sign*2.35
    ax.text(*center,label,rotation=90 if vertical else 0,ha="center",va="center",fontsize=size)

def detail(ax,x,y,w,h,color="#555555",lw=.9):
    return box(ax,x,y,w,h,edge=color,lw=lw,ls=(0,(4,2)))

def section_demo(folder):
    configure(layout_preview=True)
    fig,ax=page(178,72)
    # Illustrative laminate under through-thickness heat flow. No experimental values.
    colors=["#B3B8BB","#E9EEF0","#FFF1BB","#E9EEF0","#B3B8BB"]
    h=[5,3,15,3,5]
    y=20
    for c,H in zip(colors,h):
        box(ax,40,y,63,H,fill=c,hatch="//" if H==15 else None)
        y+=H
    for x in (47,59,71,83,95):
        arrow(ax,(x,60),(x,51.4),color=RED,lw=1.04,head=8.3)
        arrow(ax,(x,19.6),(x,11),color=BLUE,lw=1.04,head=8.3)
    ax.text(71.5,64,"Heat input",ha="center",va="center",fontsize=9.5)
    ax.text(71.5,7,"Heat removal",ha="center",va="center",fontsize=9.5)
    leader(ax,"Heated plate",(46,48.5),(4,54.5))
    leader(ax,"Core",(46,35.5),(4,35.5))
    leader(ax,"Cooled plate",(46,22.5),(4,16.5))
    detail(ax,88,40,11,9,RED,1.05)
    arrow(ax,(99.1,44.5),(119.7,44.5),color=RED,lw=.92,head=8.6)
    detail(ax,120,12,55,47)
    box(ax,124,43,47,7,fill=colors[0],text="Plate")
    box(ax,124,35,47,8,fill=colors[1],text="Face sheet")
    box(ax,124,24,47,11,fill=colors[2],hatch="//")
    ax.text(147.5,29.5,"Core",ha="center",va="center",fontsize=8.5,
            bbox=dict(facecolor=colors[2],edgecolor="none",pad=1.2))
    ax.text(147.5,18,"Interface detail",fontsize=9.2,ha="center",va="center")
    export(fig,Path(folder)/"section-demo",formats=("svg","png"),dpi=220)
    plt.close(fig)

def flow_demo(folder):
    configure(layout_preview=True)
    fig,ax=page(177,47)
    box(ax,2,18,29,11,fill="#F4F4F4",text="Input signal")
    box(ax,47,31,33,11,fill=BLUE,edge=BLUE,text="Time domain",color="white")
    box(ax,47,5,33,11,fill=GREEN,edge=GREEN,text="Frequency domain",color="white")
    box(ax,94,31,34,11,fill="white",text="Peak amplitude")
    box(ax,94,5,34,11,fill="white",text="Spectrum")
    box(ax,144,18,31,11,fill="#F4F4F4",text="Comparison")
    ax.plot([31,39,39,39],[23.5,23.5,10.5,36.5],color=INK,lw=.7)
    for y in (10.5,36.5):
        arrow(ax,(39,y),(46.9,y))
        arrow(ax,(80,y),(93.9,y))
        ax.plot([128,136,136],[y,y,23.5],color=INK,lw=.7)
    arrow(ax,(136,23.5),(143.9,23.5))
    export(fig,Path(folder)/"flow-demo",formats=("svg","png"),dpi=220)
    plt.close(fig)

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo",type=Path,required=True,help="Output folder for two concept diagrams")
    out=parser.parse_args().demo
    section_demo(out)
    flow_demo(out)
