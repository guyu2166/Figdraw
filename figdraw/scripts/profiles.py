"""Height profiles. Call figstyle.configure first. Run profiles.py DIR to render F13.svg."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from distributions import panel_labels
from figstyle import MM, axes, configure, export

COLORS = ("#171717", "#153EC7", "#DC2028")
MARKERS = ("o", "p", "D")


def height_profiles(z, panels, *, xlabel="Strain (με)", ylabel="Height (m)",
                    threshold=None, threshold_name="Threshold", show_peak=True,
                    peak_format=".2f", xlim=None, ylim=None, styles=None,
                    legend_anchor=(.865,.795), width=184, height=128):
    """Map panel titles to {curve label: x values at z}. Return fig and 2D axes.

    Up to six common style slots are assigned by first appearance. For different
    labels across cases pass styles={label: slot}, slots 0–2 solid, 3–5 dashed.
    The callout marks the largest finite signed x per panel, with no interpolation.
    Provide the vertical threshold in x units only when applicable.
    """
    z = np.ma.asarray(z, dtype=float).filled(np.nan)
    if (z.ndim!=1 or len(z)<2 or not np.isfinite(z).all()
            or not (np.all(np.diff(z)>0) or np.all(np.diff(z)<0))):
        raise ValueError("Provide finite, strictly monotonic height coordinates.")
    if len(panels) not in (1,2,4):
        raise ValueError("Supply one, two or four panels.")
    if threshold is not None and not np.isfinite(threshold):
        raise ValueError("Threshold must be finite.")
    if styles is None:
        labels = dict.fromkeys(name for series in panels.values() for name in series)
        styles = {name:i for i,name in enumerate(labels)}
    groups=[]
    for series in panels.values():
        if not 1<=len(series)<=6 or len(set(styles[name] for name in series))!=len(series):
            raise ValueError("Assign distinct styles to one to six curves per panel.")
        curves=[]
        for name, values in series.items():
            x = np.ma.asarray(values,dtype=float).filled(np.nan)
            if x.shape!=z.shape or np.isinf(x).any() or not np.isfinite(x).any():
                raise ValueError(f"Bad height profile for {name}. Use NaN for gaps.")
            slot=styles[name]
            if not isinstance(slot,(int,np.integer)) or slot not in range(6):
                raise ValueError("Style slots are integers from 0 to 5.")
            curves.append((name,x,slot))
        groups.append(curves)
    n=len(panels)
    rows,cols=(2 if n==4 else 1), min(n,2)
    fig,axs=plt.subplots(rows,cols,squeeze=False,figsize=(width*MM,height*rows/2*MM),
                         layout="constrained")
    fig.get_layout_engine().set(w_pad=.065,h_pad=.045,wspace=.025,hspace=.05)
    for ax,curves in zip(axs.flat,groups):
        axes(ax,"plain")
        for name,x,slot in curves:
            ax.plot(x,z,color=COLORS[slot%3],marker=MARKERS[slot%3],
                    ls="-" if slot<3 else (0,(2.3,2.3)),ms=3.45,lw=.92,
                    mew=.5,label=name)
        ax.set(xlabel=xlabel,ylabel=ylabel)
        ax.xaxis.set_major_locator(MaxNLocator(6))
        ax.yaxis.set_major_locator(MaxNLocator(6))
        if threshold is not None:
            ax.axvline(threshold,color="#B723A9",ls=(0,(3,2)),lw=.82,zorder=1)
        ax.margins(x=.09,y=.14)
        if xlim is not None: ax.set_xlim(xlim)
        if ylim is not None: ax.set_ylim(ylim)
        lo,hi=ax.get_xlim()
        if threshold is not None:
            if not min(lo,hi)<=threshold<=max(lo,hi):
                raise ValueError("The threshold falls outside the selected x limits.")
            right=(threshold-lo)/(hi-lo)>.5
            ax.annotate(f"{threshold_name} ({threshold:g})",xy=(threshold,.922),
                        xycoords=ax.get_xaxis_transform(),xytext=(-15 if right else 15,0),
                        textcoords="offset points",ha="right" if right else "left",
                        va="center",color=COLORS[1],fontsize=7.7,
                        arrowprops=dict(arrowstyle="-|>",lw=.55,color=".12",shrinkB=0))
        if show_peak:
            _,x,_=max(curves,key=lambda item:np.nanmax(item[1]))
            k=int(np.nanargmax(x))
            right=(x[k]-lo)/(hi-lo)<.76
            ax.annotate(format(x[k],peak_format),xy=(x[k],z[k]),
                        xytext=(13 if right else -13,-7),textcoords="offset points",
                        ha="left" if right else "right",va="center",fontsize=7.8,
                        color=COLORS[1],arrowprops=dict(arrowstyle="-",lw=.58,color=".13"))
        if legend_anchor is not None:
            leg=ax.legend(loc="upper right",bbox_to_anchor=legend_anchor,
                          borderaxespad=0,fontsize=6.9,labelspacing=.14,
                          handlelength=2.55,handletextpad=.38,frameon=True)
            leg.get_frame().set_linewidth(.52)
    fig.canvas.draw()  # Establish the x-label bounds before aligning each row.
    panel_labels(fig,axs,list(panels),gap=2.1,fontsize=8.9)
    return fig,axs


def demo(folder):
    configure(compact=True,layout_preview=True)
    z=np.array([.68,1.48,2.6,3.85,5.05])
    base=np.array([[46,31,21,11,15],[31,19,9,6,10],[39,25,15,16,5],
                   [60,45,34,21,25],[78,54,41,26,30],[53,38,27,31,20]],float)
    rng=np.random.default_rng(352)
    panels={}
    names=["A1","A2","A3","B1","B2","B3"]
    for i,scale in enumerate((.97,1.47,1.22,1.58)):
        title=("Uniaxial" if i<2 else "Triaxial")+" loading, level "+str(1+i%2)
        panels[title]={name:row*scale+rng.uniform(-.48,.48,len(z)) for name,row in zip(names,base)}
    fig,_=height_profiles(z,panels,threshold=165,threshold_name="Illustrative limit",
                          xlim=(0,180),ylim=(0,5.9))
    fig.supxlabel("Synthetic profiles and illustrative limit only",fontsize=8)
    export(fig,Path(folder)/"F13",formats=("svg",))
    plt.close(fig)


if __name__=="__main__":
    import sys
    demo(sys.argv[1])
