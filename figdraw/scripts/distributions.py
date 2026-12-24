"""Spectral ensembles and sample counts. Call figstyle.configure before use."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.transforms import Bbox


def panel_labels(fig, axs, titles, *, gap=3, fontsize=9):
    """Use a 2D array for multiple rows and pass titles in reading order."""
    axs = np.atleast_2d(axs)
    names = np.asarray(titles, dtype=object).ravel()
    if axs.size != len(names) or axs.size > 26:
        raise ValueError("Provide one title per axis, up to 26.")
    captions = []
    for row in axs:
        fig.align_xlabels(row)
        def xlabel_box(renderer, row=row):
            # A sibling drawn later may still have its label position in the
            # previous backend's display units. Measure each XAxis afresh.
            return Bbox.union([ax.xaxis.get_tightbbox(renderer) or ax.bbox for ax in row])
        for ax in row:
            i = len(captions)
            captions.append(ax.annotate(f"({chr(97+i)}) {names[i]}", xy=(.5, 0),
                xycoords=(ax.transAxes, xlabel_box), xytext=(0, -gap-fontsize),
                textcoords="offset points", ha="center", va="baseline",
                annotation_clip=False, fontsize=fontsize))
    return captions


def _finite(values):
    a = np.ma.asarray(values, dtype=float).filled(np.nan)
    if not a.size or not np.isfinite(a).all():
        raise ValueError("Provide finite, nonempty samples without gaps.")
    return a


def spectra_ensemble(ax, periods, records, *, representative=None, label=None,
                     xlabel="Period (s)", ylabel="Spectral acceleration (m/s²)",
                     loc="lower left"):
    """Use one row per spectrum. The default is the arithmetic mean at each period."""
    from figstyle import legend
    t, y = _finite(periods), _finite(records)
    if t.ndim != 1 or len(t) < 2 or (t <= 0).any() or (np.diff(t) <= 0).any():
        raise ValueError("Periods must be strictly increasing and positive.")
    if y.ndim != 2 or y.shape[1] != t.size or (y <= 0).any():
        raise ValueError("Provide a positive records-by-periods matrix.")
    curve = y.mean(axis=0) if representative is None else _finite(representative)
    if curve.shape != t.shape or not np.isfinite(curve).all() or (curve <= 0).any():
        raise ValueError("Provide one positive representative ordinate per period.")
    name = label or ("Arithmetic mean" if representative is None else "Representative spectrum")
    ax.set(xscale="log", yscale="log", xlabel=xlabel, ylabel=ylabel)
    ax.grid(False, which="both")
    ax.tick_params(which="both", direction="in", top=True, right=True)
    individuals = ax.plot(t, y.T, lw=.45, color="#BDBDBD")
    main, = ax.plot(t, curve, lw=1.14, color="#CC1919", label=name)
    ax.set_xlim(t[0], t[-1])
    if loc is not None:
        legend(ax, loc, handles=[main, individuals[0]], labels=[name, "Response spectra"])
    return ax


def histogram_grid(series, *, bins=20, width=180, height=58, ylabel="Count"):
    """Map panel titles to (x-axis label with unit, raw samples). Count each sample once."""
    from figstyle import MM, axes
    if not 1 <= len(series) <= 3:
        raise ValueError("Provide one to three groups.")
    colors = ["#D4EAD6", "#E6DEEB", "#FBE0C4"]
    groups = []
    for xlabel, values in series.values():
        x = _finite(values)
        if x.ndim != 1:
            raise ValueError("Pass a 1D sample vector for each histogram.")
        counts, edges = np.histogram(x, bins=bins)
        if counts.sum() != len(x) or not np.all(np.diff(edges) > 0):
            raise ValueError("Bin edges must increase and include every sample.")
        groups.append((xlabel, counts, edges))
    fig, axs = plt.subplots(1, len(groups), figsize=(width*MM, height*MM),
                            squeeze=False, layout="constrained")
    for ax, (xlabel, counts, edges), color in zip(axs[0], groups, colors):
        axes(ax, "plain")
        ax.bar(edges[:-1], counts, width=np.diff(edges), align="edge",
               facecolor=color, edgecolor=".23", lw=.43, hatch="//")
        ax.set(xlabel=xlabel, ylabel=ylabel, xlim=(edges[0], edges[-1]))
        ax.set_ylim(bottom=0)
        ax.ticklabel_format(axis="y", style="sci", scilimits=(4,4) if counts.max()>=10000 else (-4,4),
                            useMathText=True)
    panel_labels(fig, axs, list(series))
    return fig, axs[0]


def demo(folder):
    from figstyle import configure, export, MM
    configure(layout_preview=True)
    rng = np.random.default_rng(158)
    t = np.geomspace(.01, 10, 241)
    y = []
    for _ in range(50):
        p = rng.uniform(.18,.85)
        z = np.interp(np.log(t), np.log(t[::5]), rng.normal(0,.1,49))
        y.append(np.exp(rng.normal(.2,.48)+z)*(1+2*np.exp(-(np.log(t/p)/.85)**2)) /
                 (1+(t/(p*2))**rng.uniform(1.3,2.6)))
    fig, ax = plt.subplots(figsize=(98*MM,80*MM), layout="constrained")
    spectra_ensemble(ax, t, y)
    fig.supxlabel("Synthetic data for illustration only", fontsize=8)
    export(fig, Path(folder)/"ensemble-demo", formats=("svg",))
    plt.close(fig)
    labels = ["PFA", r"$S_a(T=0.1\,\mathrm{s})$", r"$S_a(T=0.5\,\mathrm{s})$"]
    data = {name: (name+" (m/s²)", rng.gamma(a, b, 160000))
            for name, (a,b) in zip(labels, [(3.5,1), (2.7,2), (1.3,3)])}
    fig, axs = histogram_grid(data, height=65)
    fig.supxlabel("Synthetic data for illustration only", fontsize=8)
    export(fig, Path(folder)/"hist-demo", formats=("svg",))
    plt.close(fig)


if __name__ == "__main__":
    import sys
    demo(sys.argv[1])
