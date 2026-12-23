"""Paper figures. Use configure before creating the axes. No fitting or signal processing."""
from pathlib import Path
import json
import warnings
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.ticker import AutoMinorLocator

ASSETS = Path(__file__).resolve().parents[1] / "assets"
STYLES = json.loads((ASSETS / "styles.json").read_text(encoding="utf8"))
MM = 1 / 25.4

_layout_preview = None
_CJK = r"[\u3000-\u30ff\u3400-\u9fff\uf900-\ufaff\uff01-\uffef]"

def configure(compact=False, cjk=False, *, bold=False, layout_preview=False):
    """Select exact font families. Layout previews can only produce editable SVG."""
    global _layout_preview
    _layout_preview = None
    plt.style.use(str(ASSETS / "structure.mplstyle"))
    installed = {f.name for f in fm.fontManager.ttflist}
    requested = ["Times New Roman"] + (["SimSun"] if cjk else [])
    missing = [f for f in requested if f not in installed]
    if missing and not layout_preview:
        raise RuntimeError("Missing required fonts: " + ", ".join(missing) +
                           ". Install licensed fonts or register them with font_manager.fontManager.addfont before configure().")
    faces = requested.copy()
    if layout_preview:
        warnings.warn("Editable SVG layout only. Check Times New Roman and SimSun on the target device.")
        if faces[0] not in installed:
            faces[0] = "Liberation Serif" if "Liberation Serif" in installed else "DejaVu Serif"
        if cjk and faces[1] not in installed:
            faces[1] = next((f for f in ("Noto Serif CJK SC", "Noto Serif CJK JP",
                              "Noto Sans CJK SC", "Noto Sans CJK JP") if f in installed), None)
            if not faces[1]:
                raise RuntimeError("No CJK font for layout. Install SimSun.")
    wt = "bold" if bold else "normal"
    mpl.rcParams.update({"font.family":faces, "font.serif":[faces[0]], "font.weight":wt,
                         "axes.titleweight":wt, "axes.labelweight":wt, "figure.titleweight":wt,
                         "text.usetex":False, "mathtext.fontset":"custom", "mathtext.fallback":None})
    for token, spec in {"rm":"", "it":":italic", "bf":":bold", "bfit":":bold:italic",
                        "sf":"", "tt":"", "cal":""}.items():
        if "mathtext."+token in mpl.rcParams:
            mpl.rcParams["mathtext."+token] = faces[0]+spec
    _layout_preview = layout_preview

    if compact:
        mpl.rcParams.update({"axes.labelsize":8.3,"axes.linewidth":.56,"xtick.labelsize":7.4,
                             "ytick.labelsize":7.4,"legend.fontsize":7.3,"xtick.major.size":2.4,
                             "ytick.major.size":2.4,"xtick.major.pad":2,"ytick.major.pad":2})
    return faces

def get(palette, key):
    """Match a semantic key or a zero-based integer. Never assign an unknown series silently."""
    items = STYLES[palette]
    if isinstance(key,int):
        if 0 <= key < len(items):
            return items[key]
        raise IndexError((palette,key))
    norm = lambda s: str(s).strip().replace("–","-").replace("−","-").upper()
    for item in items:
        if norm(item["key"]) == norm(key):
            return item
    raise KeyError((palette,key,[it["key"] for it in items]))

def axes(ax, kind="series"):
    """Style axes. Pass spectrum for positive log frequency, linear-frf for linear frequency."""
    if kind not in {"series","damage","history","validation","spectrum","linear-frf",
                    "loading","bars","stack","loop","envelope","fit","plain"}:
        raise ValueError(kind)
    ax.grid(False, which="both")
    ax.set_axisbelow(True)
    if kind == "spectrum":
        ax.set_xscale("log")
        ax.grid(True, which="major", ls="-", lw=.38, color=".76")
        ax.grid(True, which="minor", axis="x", ls=(0,(2,2)), lw=.29, color=".83")
    elif kind in {"history","validation","envelope","fit","plain","stack"}:
        pass
    elif kind in {"loading","bars"}:
        ax.grid(True,axis="y",ls="-" if kind=="bars" else (0,(4,4)),lw=.38,color=".83" if kind=="bars" else ".54")
    else:
        soft = kind=="damage"
        ax.grid(True,ls=(0,(2,2)) if soft else (0,(4,4)),lw=.34 if soft else .42,
                color=".82" if soft else ".56")
    if kind not in {"spectrum","bars","stack","loading"} and ax.get_xscale()=="linear":
        ax.xaxis.set_minor_locator(AutoMinorLocator(2))
    if ax.get_yscale()=="linear":
        ax.yaxis.set_minor_locator(AutoMinorLocator(2))
    if kind in {"history","validation","spectrum","fit"}:
        for s in ax.spines.values():
            s.set_linewidth(.55)
        ax.tick_params(which="major",width=.55,length=2.5)
    return ax

def line(ax,x,y,palette,key,label=None,dense=None,**kw):
    """Preserve input order and NaN gaps. For dense records specify dense=True."""
    p=get(palette,key)
    x,y=np.asarray(x,float),np.asarray(y,float)
    if x.ndim!=1 or y.shape!=x.shape or not len(x) or not np.any(np.isfinite(x)&np.isfinite(y)):
        raise ValueError("Need equal nonempty 1D signals, with at least one finite pair")
    if np.isinf(x).any() or np.isinf(y).any():
        raise ValueError("Infinite value in signal")
    if ax.get_xscale()=="log" and (x<=0).any():
        raise ValueError("A logarithmic axis needs positive values")
    if dense is None:
        dense=palette in {"history","validation","spectrum","loading","hysteresis"}
    width={"history":.62,"validation":1.0,"spectrum":1.36,"hysteresis":.83,
           "loading":1.0,"overlay":.58,"envelope":.55 if not p["marker"] else 1.12}.get(palette,1.33)
    opts=dict(label=p["key"] if label is None else label,color=p["color"],
              ls=p["ls"],marker="" if dense else p["marker"],lw=width)
    opts.update(kw)
    return ax.plot(x,y,**opts)[0]

def compare(ax, curves, xlabel, ylabel, palette="series", kind="series", mapping=None,
            dense=None, box=True, loc="best", cols=1, **kw):
    """Plot any subject. curves is {label: (x,y)}, mapping is {label: style_key}.
    For a named preset, map arbitrary labels to corresponding style keys or indices.
    """
    if not curves:
        raise ValueError("At least one curve is required")
    axes(ax,kind)
    for i,(name,(x,y)) in enumerate(curves.items()):
        if mapping is None and palette in {"paper","spectrum","history","bars","overlay","validation","envelope","fit"}:
            try:
                slot=get(palette,name)["key"]
            except KeyError:
                raise ValueError("Supply an explicit mapping for renamed series") from None
        else:
            slot=i if mapping is None else mapping[name]
        line(ax,x,y,palette,slot,label=name,dense=dense,**kw)
    ax.set(xlabel=xlabel, ylabel=ylabel)
    if loc is not None:
        legend(ax,loc,box=box,cols=cols)
    return ax

def legend(ax, loc="best", box=True, cols=1, **kw):
    leg=ax.legend(loc=loc, frameon=box, ncol=cols, **kw)
    leg.get_frame().set_linewidth(.5)
    return leg

def grouped(ax, labels, values, palette="bars", digits=2, split=None, names=None):
    """Draw ordered groups. For C14 use split=('Main structure','Substructure')."""
    if not len(labels) or not values:
        raise ValueError("Need group labels and series")
    n,k=len(labels),len(values)
    if split and (len(split)!=2 or n%2):
        raise ValueError("Two equal blocks required")
    x=np.arange(n,dtype=float)
    if split:
        x[n//2:]+=.34
    step=.75/k
    axes(ax,"bars")
    for i,(key,y) in enumerate(values.items()):
        p=get(palette,key)
        y=np.asarray(y,float)
        if y.shape!=(n,) or not np.isfinite(y).all():
            raise ValueError("Each group needs a finite value per series")
        column=ax.bar(x+(i-(k-1)/2)*step,y,width=step*.95,color=p["color"],
                      edgecolor=".15" if palette=="rgb" else ".42",lw=.46,hatch=p["hatch"],
                      label=(names or {}).get(key,p["key"]))
        if digits is not None:
            ax.bar_label(column, fmt="%."+str(digits)+"f",padding=1.7,fontsize=7.2,
                         rotation=45 if palette=="rgb" else 0)
    ax.set_xticks(x,labels)
    ax.margins(y=.18,x=.03)
    if split:
        ax.axvline((x[n//2-1]+x[n//2])/2,lw=.55,color=".50")
        for i,title in enumerate(split):
            ax.text(.25+.50*i,1.02,title,ha="center",va="bottom",
                    transform=ax.transAxes,fontsize=9)
    return ax

def export(fig,stem,formats=("pdf","svg","png"),dpi=600):
    """Retain physical canvas size. Supply a new file stem, without extension."""
    stem=Path(stem)
    stem.parent.mkdir(parents=True,exist_ok=True)
    import re
    from matplotlib.text import Text
    if _layout_preview is None:
        raise RuntimeError("Call configure() before making the figure.")
    if _layout_preview:
        formats=("svg",)
    fig.canvas.draw()
    if not _layout_preview:
        for obj in fig.findobj(Text):
            if not obj.get_visible() or not obj.get_text().strip():
                continue
            families = obj.get_fontfamily()
            chinese = re.search(_CJK, obj.get_text())
            if families not in (["Times New Roman"], ["Times New Roman","SimSun"]) or (
                    chinese and "SimSun" not in families):
                raise RuntimeError("Use configure(cjk=True) for mixed text. Only Times New Roman and SimSun are allowed.")
            for family in families:
                fm.findfont(fm.FontProperties(family=[family]),fallback_to_default=False)
    tight=fig.get_tightbbox(fig.canvas.get_renderer()).extents if hasattr(fig.canvas,"get_renderer") else None
    if tight is not None:
        w,h=fig.get_size_inches()
        if tight[0]<-.005 or tight[1]<-.005 or tight[2]>w+.005 or tight[3]>h+.005:
            raise ValueError("Artists outside final canvas. Adjust margins before export.")
    for ext in formats:
        saved=[]
        try:
            if ext.lower()=="pdf" and mpl.rcParams["pdf.fonttype"]==42:
                # Some PDF readers lose CJK glyphs from embedded CFF-based collections.
                import re
                from matplotlib import patheffects
                from matplotlib.text import Text
                from fontTools.ttLib import TTFont
                checked={}
                for obj in fig.findobj(Text):
                    if not re.search(r"[\u3000-\u30ff\u3400-\u9fff\uf900-\ufaff\uff01-\uffef]",obj.get_text()):
                        continue
                    for name in obj.get_fontfamily():
                        path=fm.findfont(fm.FontProperties(family=[name],weight=obj.get_weight()))
                        if path not in checked:
                            with TTFont(path,fontNumber=0,lazy=True) as face:
                                checked[path]=("CFF " in face or "CFF2" in face)
                        if checked[path] and not obj.get_path_effects():
                            saved.append((obj,obj.get_path_effects()))
                            obj.set_path_effects([patheffects.Normal()])
                            break
                if saved:
                    warnings.warn("CJK labels outlined for CFF PDF compatibility. SVG retains text.")
            out=Path(str(stem)+"."+ext)
            with warnings.catch_warnings():
                warnings.filterwarnings("error", message=r"Glyph .* missing from font.*")
                fig.savefig(out,dpi=dpi,facecolor="white",bbox_inches=None)
            if _layout_preview:
                svg=out.read_text(encoding="utf-8")
                for fam in mpl.rcParams["font.family"]:
                    svg=svg.replace(fam, "Times New Roman" if fam==mpl.rcParams["font.family"][0] else "SimSun")
                out.write_text(svg,encoding="utf-8")
        finally:
            for obj,previous in saved:
                obj.set_path_effects(previous)

def spectrum(ax,f,series,style="spectrum",ylabel="Spectral acceleration / (m/s²)"):
    """Use only with a frequency axis in Hz and the provided y unit."""
    f=np.asarray(f,float)
    if (f.ndim!=1 or len(f)<2 or not np.isfinite(f).all()
            or np.any(f<=0) or np.any(np.diff(f)<=0)):
        raise ValueError("Provide positive, strictly increasing frequency values in Hz")
    if not series:
        raise ValueError("Provide a response series")
    axes(ax,"spectrum")
    for key,y in series.items():
        line(ax,f,y,style,key,label=key,dense=True)
    ax.set(xlabel="Frequency / Hz",ylabel=ylabel)
    ax.set_xlim(f[0],f[-1])
    if ax.dataLim.ymin>=0:
        ax.set_ylim(bottom=0)
    legend(ax,"upper left",box=False)
    return ax

def history_grid(columns, rows, data, baseline="BIS", style="history", ylabel="Acceleration / (m/s²)",width=180,
                 xlabel="Time / s",symmetric=True,loc=None):
    """data[(row, col)] = {series: (t, y)}. Baseline & control may use different sample times."""
    if not len(columns) or not len(rows) or len(rows)*len(columns)>26:
        raise ValueError("Supply explicit nonempty rows and columns for up to 26 panels")
    if style not in ("history","paper"):
        raise ValueError("Select history or paper")
    if baseline in rows:
        raise ValueError("A comparison row must differ from the baseline")
    fig,axs=plt.subplots(len(rows),len(columns),squeeze=False,sharex="col",sharey="col",
                         figsize=(width*MM,len(rows)*(width/len(columns)*.52+14)*MM),
                         layout="constrained")
    from matplotlib.ticker import MaxNLocator
    for i,row in enumerate(rows):
        for j,col in enumerate(columns):
            ax=axes(axs[i,j],"history")
            cell=data[row,col]
            for m,name in enumerate((baseline,row)):
                t,y=cell[name]
                if not np.isfinite(t).all() or np.any(np.diff(np.asarray(t,float))<=0):
                    raise ValueError("Provide strictly increasing x values for each trace")
                key=name if style=="paper" else ("Control" if m else "BIS")
                line(ax,t,y,style,key,label=name,dense=True,lw=.56 if m else .76)
            ax.tick_params(labelbottom=True,labelleft=True)
            ax.set(xlabel=xlabel, ylabel=ylabel)
            ax.margins(x=0)
            ax.xaxis.set_major_locator(MaxNLocator(4))
            ax.yaxis.set_major_locator(MaxNLocator(4,symmetric=symmetric))
            cap_pad=mpl.rcParams["xtick.major.pad"]+mpl.rcParams["axes.labelpad"]+5
            cap_pad+=1.22*(ax.xaxis.label.get_fontsize()+ax.get_xticklabels()[0].get_fontsize())
            ax.annotate(f"({chr(97+i*len(columns)+j)}) {col}",xy=(.5,0),
                        xycoords="axes fraction",xytext=(0,-cap_pad),textcoords="offset points",
                        ha="center",va="top",fontsize=8.8,annotation_clip=False)
            legend(ax,loc or ("upper right" if symmetric else "best"),box=False,fontsize=6.9,borderaxespad=.18,
                   borderpad=.04,handlelength=2.5)
    if not symmetric:
        return fig,axs
    for j in range(len(columns)):
        ax=axs[0,j]
        low,high=ax.get_ylim()
        bound=max(abs(low),abs(high))
        ax.set_ylim(-bound,bound)
    return fig,axs

def demo(folder):
    """Illustrate appearance with explicitly synthetic traces and ordinates only."""
    folder=Path(folder)
    configure(layout_preview=True)
    fig,axs=plt.subplots(2,2,figsize=(180*MM,126*MM),layout="constrained")
    fig.get_layout_engine().set(w_pad=.075,h_pad=.05,wspace=.03,hspace=.06)
    x=np.arange(1,14)
    ax=axes(axs[0,0])
    for i in range(3):
        line(ax,x,24/(1+x*(.25+i*.095))+i*.11,"series",i,label=f"PT-{i+1}")
    ax.set(xlabel="Displacement / mm",ylabel="Stiffness / (kN/mm)",ylim=(0,23))
    legend(ax,"upper right")
    t=np.linspace(0,12*np.pi,1600)
    ax=axes(axs[0,1],"envelope")
    u=(.1+.9*t/t[-1])*np.sin(t)
    v=(1.2*u-.37*u**3+.12*(.1+.9*t/t[-1])*np.cos(t))
    line(ax,u,v,"envelope","Loop",label="Cycles")
    pos=np.where(np.diff(np.sign(np.diff(u)))<0)[0]+1
    neg=np.where(np.diff(np.sign(np.diff(u)))>0)[0]+1
    ix=np.r_[neg[::-1],pos]
    line(ax,u[ix],v[ix],"envelope","Backbone",label="Turning points",ms=3.2)
    ax.axvline(0,color=".4",lw=.38,zorder=1)
    ax.axhline(0,color=".4",lw=.38,zorder=1)
    ax.set(xlabel="Normalized displacement",ylabel="Normalized force",xlim=(-1,1),ylim=(-1,1))
    ax.set(xticks=np.linspace(-1,1,5),yticks=np.linspace(-1,1,5))
    legend(ax,"lower right",fontsize=7.2)
    f=np.geomspace(.1,100,801)
    base=1/(1+(.8/f)**2)
    response={}
    for i,(key,peak,gain) in enumerate([("BIS",5,1),("BIS-GTID",7,.52),("BIS-TMDI",9,.65)]):
        response[key]=base*gain*(1+.7*np.exp(-(np.log(f/2.5)/.52)**2)+
                                   2.8*np.exp(-(np.log(f/peak)/.31)**2))
    ax=spectrum(axs[1,0],f,response,ylabel="Normalized response")
    ax.set_ylim(0,4.5)
    ax=axs[1,1]
    t=np.linspace(0,5,1200)
    for i,key in enumerate(("Theoretical","Test")):
        y=(1-.1*i)*np.sin(t*2*np.pi+.19*i)
        if i:y+=.028*np.sin(67*t)
        line(ax,t,y,"validation",key)
    axes(ax,"validation")
    ax.set(xlabel="Time / s",ylabel="Normalized force",xlim=(0,5),ylim=(-1.45,1.8))
    legend(ax,"upper right",box=False,cols=2)
    fig.supxlabel("Illustrative data only",fontsize=8)
    export(fig,folder/"style-demo",dpi=300)
    plt.close(fig)
    fig,ax=plt.subplots(figsize=(178*MM,78*MM),layout="constrained")
    grouped(ax,["A","B","C"]*2,{"BIS":[1.3,1.1,1.2,2.1,1.9,1.6],
               "BIS-TMDI":[1,.8,.9,1.7,1.5,1.45],"BIS-GTID":[.9,.73,.81,1.6,1.3,1.12]},
            split=("Main structure","Substructure"))
    ax.set_ylabel("Normalized response")
    legend(ax,"upper left",box=False,cols=3)
    ax.set_ylim(0,2.8)
    fig.supxlabel("Illustrative data only",fontsize=8)
    export(fig,folder/"bars-demo",formats=("png",),dpi=200)
    plt.close(fig)
    fig,axs=plt.subplots(1,2,figsize=(178*MM,72*MM),layout="constrained")
    fig.get_layout_engine().set(w_pad=.065,h_pad=.045,wspace=.03,hspace=.05)
    n=np.arange(0,121,10)
    convergence={name:(n, .72*np.exp(-n/tau)+off) for name,tau,off in
                 [("Method A",41,.14),("Method B",32,.095),("Method C",20,.065)]}
    compare(axs[0],convergence,"Iteration","Normalized error",loc="upper right")
    axs[0].set(ylim=(0,1),xlim=(-4,124))
    x=np.linspace(0,120,480)
    temp=22+43*(1-np.exp(-x/37))
    compare(axs[1],{"Model A":(x,temp),"Model B":(x,22+40*(1-np.exp(-x/46)))},
            "Time / s","Temperature / °C",palette="validation",kind="validation",
            mapping={"Model A":0,"Model B":1},loc="lower right",box=False)
    axs[1].set(xlim=(0,120),ylim=(20,70))
    fig.supxlabel("Illustrative data only",fontsize=8)
    export(fig,folder/"transfer-demo",formats=("svg","png"),dpi=220)
    plt.close(fig)
    from calibrated import threshold, dual_legend, fraction_ticks
    fig,axs=plt.subplots(1,2,figsize=(178*MM,76*MM),layout="constrained")
    left,right=axs
    axes(left,"damage")
    n=np.array([0,12,19,33,45,55,65])
    curves=[]
    events=[]
    for i,coef in enumerate((1.36,.9)):
        y=coef*(n/65)**1.8
        curves.append(line(left,n,y,"models",i,label="Model "+("A","B")[i],lw=.9))
        for j,k in enumerate((1,2,4,6)):
            tag="Stage "+str(j+1) if i==0 else "_nolegend_"
            dot=line(left,[n[k]],[y[k]],"events",j,label=tag,ms=3.6,zorder=4)
            if i==0: events.append(dot)
    dual_legend(left,curves,events,frameon=True,fontsize=7,gap=3)
    left.set(xlabel="Step",ylabel="Response index",ylim=(0,1.5),xlim=(0,70))
    axes(right,"plain")
    x=np.array(fraction_ticks(right,["1/240","1/120","1/80","1/60","1/48","1/40"]))
    for j in range(3):
        line(right,x,(x/x[-1])**(1.25-.15*j),"series",j+3,label="Group "+str(j+1),ms=4,lw=.94)
    right.set(xlabel="Input ratio",ylabel="Response index",ylim=(0,1.2),xlim=(0,.027))
    right.tick_params(axis="x",labelsize=7.3)
    for a in axs:
        threshold(a,1.,lw=.72,zorder=1)
    legend(right,"lower right")
    fig.supxlabel("Illustrative data only",fontsize=8)
    export(fig,folder/"threshold-demo")
    plt.close(fig)
    configure(compact=True,layout_preview=True)
    cols=["Record A","Record B","Record C"]
    rows=["BIS-GTID","BIS-TMDI"]
    data={}
    for j,col in enumerate(cols):
        t=np.linspace(0,20-4*j,2200)
        a=(np.sin(15*t)+.57*np.sin(33*t+j)+.25*np.sin(63*t))*np.exp(-((t-6+j)/2.5)**2)
        for i,name in enumerate(rows):
            data[name,col]={"BIS":(t,a),name:(t,a*(.62+.10*i)+.12*np.gradient(a))}
    fig,_=history_grid(cols,rows,data,ylabel="Normalized signal")
    fig.supxlabel("Illustrative data only",fontsize=8)
    export(fig,folder/"history-demo",formats=("png",),dpi=200)
    plt.close(fig)

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo",type=Path,required=True,help="Output folder for synthetic examples")
    demo(parser.parse_args().demo)
