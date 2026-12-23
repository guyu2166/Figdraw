"""Signal processing figures. Times in s, ground accelerations in m/s²."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.ticker import MaxNLocator
from figstyle import configure, axes, export, MM
from distributions import panel_labels

RED = "#CC2323"


def _check(t, *records):
    arrays = [np.ma.asarray(a, dtype=float).filled(np.nan) for a in (t, *records)]
    t = arrays[0]
    if t.ndim != 1 or len(t)<3 or any(a.shape!=t.shape or not np.isfinite(a).all() for a in arrays):
        raise ValueError("Provide aligned, gap-free 1D samples.")
    dt = (t[-1]-t[0])/(len(t)-1)
    if dt<=0 or not np.allclose(np.diff(t), dt, rtol=1e-7, atol=1e-12):
        raise ValueError("Uniform, increasing sample times are required.")
    return dt, *arrays


def window_history(ax, t, acceleration, *, before, after):
    """Return (times, acceleration) for [PGA-before, PGA+after), zero outside data."""
    dt, t, y = _check(t, acceleration)
    k = int(np.argmax(np.abs(y)))
    n = np.asarray([before, after], float)/dt
    if not np.isfinite(n).all() or (n<1).any() or not np.allclose(n,np.rint(n),rtol=0,atol=1e-6):
        raise ValueError("Both durations must be positive whole sample intervals.")
    a, b = np.rint(n).astype(int)
    idx = np.arange(k-a, k+b)
    times = t[k]+(idx-k)*dt
    use = (idx>=0) & (idx<len(y))
    out = np.zeros(idx.size)
    out[use] = y[idx[use]]
    start, peak, stop = t[k]-before, t[k], t[k]+after
    left, right = min(t[0],start), max(t[-1],stop)
    span = right-left
    amp = max(abs(y[k]), 1e-9)
    axes(ax,"plain")
    ax.set(xlabel="Time (s)", ylabel="Acceleration (m/s²)",
           xlim=(left-.055*span,right+.055*span), ylim=(-1.48*amp,1.48*amp))
    ax.plot(t, y, color=".72", lw=.48)
    ax.plot(times[use],out[use],color=".08",lw=.57)
    for lo, hi, pad in [(start,t[0],True),(t[-1]+dt,stop,True),
                        (t[0],start,False),(stop,t[-1],False)]:
        if hi<=lo+dt*1e-6:
            continue
        if pad:
            ax.plot([lo,hi],[0,0],color="#245BBB",lw=1,solid_capstyle="butt")
        x=(lo+hi)/2
        tx=np.clip(x,left+.115*span,right-.115*span)
        ax.annotate("Zero-padding" if pad else "Discard", (x,0), (tx,1.18*amp),
                    ha="center", color=RED, fontsize=8.7,
                    arrowprops=dict(arrowstyle="-|>",lw=.55,color=RED))
    ax.vlines([start,stop],-1.32*amp,0,ls="--",color=RED,lw=.5)
    ax.vlines(peak,-1.32*amp,y[k],ls=":",color=RED,lw=.6)
    for x1,x2,d in [(start,peak,before),(peak,stop,after)]:
        ax.annotate("",(x1,-1.31*amp),(x2,-1.31*amp),
                    arrowprops=dict(arrowstyle="<|-|>",lw=.6,color=RED,shrinkA=0,shrinkB=0))
        ax.text((x1+x2)/2,-1.27*amp,f"{d:g} s",ha="center",va="bottom",fontsize=8,color=RED)
    ax.plot(peak,y[k],"o",ms=4,mfc="none",mec=RED,mew=.65)
    ax.annotate("PGA",(peak,y[k]),xytext=(5,4 if y[k]>=0 else -1),
                textcoords="offset points",color=RED,fontsize=8.5)
    return times,out


def amplitude_spectrum(y, dt):
    """One-sided rectangular-window FFT. Preserve DC and even-length Nyquist."""
    y = np.ma.asarray(y, dtype=float).filled(np.nan)
    if y.ndim!=1 or y.size<2 or not np.isfinite(y).all() or not np.isfinite(dt) or dt<=0:
        raise ValueError("Provide a finite signal and a positive sampling interval.")
    n=len(y)
    amplitude=np.abs(np.fft.rfft(y))/n
    amplitude[1:(n+1)//2] *= 2
    return np.fft.rfftfreq(n,dt),amplitude


def compare_signals(examples, *, labels=("Reference","Prediction"), fmax=None,
                    response_spectra=None):
    """Map each title to (seconds, reference, prediction, (start, stop)).

    Default: FFT of the zoom [start, stop). For response spectra, provide a
    second mapping with identical titles and (period, Sa_ref, Sa_pred) tuples.
    Supply precomputed spectra with common damping, period in s, Sa in m/s².
    """
    if len(examples) not in (1,2,4) or len(labels)!=2:
        raise ValueError("Provide one, two or four cases and two signal labels.")
    if fmax is not None and (not np.isfinite(fmax) or fmax<=0):
        raise ValueError("fmax must be finite and positive.")
    if response_spectra is not None:
        if fmax is not None or set(response_spectra)!=set(examples):
            raise ValueError("Supply response spectra for each case and omit fmax.")
    m=min(2,len(examples))
    rows=len(examples)//m
    fig=plt.figure(figsize=(94*m*MM,77*rows*MM))
    panels=[]
    for k,(title,(t,r,p,(u,v))) in enumerate(examples.items()):
        j=k%m
        bottom=rows-1-k//m
        if response_spectra is not None:
            periods,sa1,sa2=(np.ma.asarray(arr,dtype=float).filled(np.nan)
                             for arr in response_spectra[title])
            if (periods.ndim!=1 or periods.size<2 or (np.diff(periods)<=0).any()
                or any(a.shape!=periods.shape or (a<0).any() or not np.isfinite(a).all()
                       for a in (periods,sa1,sa2))):
                raise ValueError("Require increasing periods and finite nonnegative spectra of equal length.")
        dt,t,r,p=_check(t,r,p)
        section=(t>=u)&(t<v)
        if u<t[0] or v>t[-1]+dt+dt*1e-7 or section.sum()<3:
            raise ValueError("The zoom must include at least three recorded samples.")
        def cell(x,y,w,h):
            return axes(fig.add_axes([(j+x)/m,(bottom+y)/rows,w/m,h/rows]),"history")
        full,zoom,spec=cell(.123,.677,.353,.272),cell(.123,.304,.353,.272),cell(.624,.304,.35,.645)
        panels.append((full,zoom,spec))
        for i,signal in enumerate((r,p)):
            style=dict(color=(".08",RED)[i],ls=("-","--")[i])
            full.plot(t,signal,lw=.55,**style)
            zoom.plot(t[section],signal[section],lw=.7,**style)
            if response_spectra is None:
                f,amp=amplitude_spectrum(signal[section],dt)
            else:
                f,amp=periods,(sa1,sa2)[i]
            spec.plot(f,amp,label=labels[i],lw=.94,**style)
        for ax in (full,zoom,spec):
            ax.tick_params(labelsize=7)
            ax.xaxis.set_major_locator(MaxNLocator(3))
            ax.yaxis.set_major_locator(MaxNLocator(4))
        full.set_xlim(t[0],t[-1])
        zoom.set_xlim(u,v)
        full.add_patch(Rectangle((u,.015),v-u,.97,transform=full.get_xaxis_transform(),
                                 fc="none",ec="#214DB4",lw=.75,zorder=4))
        zoom.set_xlabel("Time (s)",fontsize=8.2)
        fig.text((j+.023)/m,(bottom+.625)/rows,"Acceleration (m/s²)",rotation=90,ha="center",va="center",fontsize=8)
        if response_spectra is None:
            spec.set_xlabel("Frequency (Hz)",fontsize=8.2)
            spec.set_ylabel("Amplitude (m/s²)",fontsize=8,labelpad=1.3)
            spec.set_xlim(0,min(f[-1],fmax or f[-1]))
        else:
            spec.set_xlabel("Period (s)",fontsize=8.2)
            spec.set_ylabel("Spectral acceleration (m/s²)",fontsize=8,labelpad=1.3)
            spec.set_xlim(periods[0],periods[-1])
        spec.set_ylim(0,spec.get_ylim()[1]*1.33)
        spec.legend(loc="upper right",fontsize=6.9,handlelength=2.2)
    titles=panel_labels(fig,np.array([p[2] for p in panels]).reshape(rows,m),list(examples),gap=6,fontsize=9)
    for caption,(full,_,spec) in zip(titles,panels):
        box=spec.get_position()
        center=(full.get_position().x0+box.x1)/2
        caption.xy=((center-box.x0)/box.width,0)
    return fig,panels


def demo(folder):
    configure(layout_preview=True)
    t=np.arange(0,54,.01)
    packet=lambda c,w: np.exp(-((t-c)/w)**2)
    y=(1.7*packet(14,2.3)+.44*packet(24,8)+.23*packet(44,4))*(
        np.sin(17*t)+.44*np.sin(37*t)+.19*np.sin(61*t))
    fig,ax=plt.subplots(figsize=(104*MM,60*MM),layout="constrained")
    window_history(ax,t,y,before=20,after=20)
    fig.supxlabel("Synthetic data for illustration only",fontsize=8)
    export(fig,Path(folder)/"window-demo",formats=("svg",))
    plt.close(fig)
    cases={}
    for j,c in enumerate((19,32)):
        def wave(delta):
            return (packet(c,6+j)+.19*packet(c+10,4))*(
                np.sin(2*np.pi*(1.2+j*.45)*t+delta)+
                (.42+delta)*np.sin(2*np.pi*3.1*t-.2)+.2*np.sin(8*np.pi*t))
        cases[f"Example {j+1}"]=(t,wave(0),wave(.1),(c-5,c+5))
    fig,_=compare_signals(cases,fmax=6)
    fig.supxlabel("Synthetic data only. Amplitude spectra use the enlarged intervals.",fontsize=8,y=.016)
    export(fig,Path(folder)/"compare-demo",formats=("svg",))
    plt.close(fig)


if __name__=="__main__":
    import sys
    demo(sys.argv[1])
