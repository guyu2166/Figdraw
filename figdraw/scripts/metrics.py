"""Metric comparisons. Call figstyle.configure before creating a figure."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.colors import to_rgb
from distributions import panel_labels
from figstyle import MM


def _samples(data):
    a = np.ma.asarray(data, dtype=float).filled(np.nan)
    if np.isinf(a).any():
        raise ValueError("Infinite values are invalid. Use NaN or a mask for missing values.")
    return a


def box_grid(metrics, groups, *, width=185, height=63, whis=1.5, connect=True):
    """Map each metric name (incl. unit) to one sample vector per group.

    NaNs and masked observations are excluded. Empty groups remain blank.
    Boxes show quartiles, black bars medians and red squares arithmetic means.
    Whiskers use the 1.5 IQR rule by default, with outliers retained.
    Use connect=False for unrelated groups.
    """
    groups = list(groups)
    if not groups or not metrics:
        raise ValueError("Provide metrics and group names.")
    colors = ["#F68712", "#239A44", "#825799", "#1659B8"]
    items = []
    for label, data in metrics.items():
        if len(data) != len(groups):
            raise ValueError("One vector per group is required for " + label)
        vectors = []
        for values in data:
            a = _samples(values)
            if a.ndim != 1:
                raise ValueError("Pass a 1D array for each group.")
            vectors.append(a[np.isfinite(a)])
        items.append((label, vectors))
    fig, (axs,) = plt.subplots(1, len(items), squeeze=False, layout="constrained",
                              figsize=(width*MM, height*MM))
    for i, (ax, (name, vectors)) in enumerate(zip(axs, items)):
        color = np.asarray(to_rgb(colors[i % len(colors)]))
        means = np.full(len(groups), np.nan)
        for j, (values, fade) in enumerate(zip(vectors, np.linspace(0, .80, len(groups)))):
            if not len(values):
                continue
            means[j] = np.mean(values)
            edge = {"linewidth": .55, "color": ".25"}
            ax.boxplot([values], positions=[j], widths=.46, whis=whis, patch_artist=True,
                       manage_ticks=False, medianprops=dict(color=".08", linewidth=.75),
                       boxprops=dict(facecolor=color*(1-fade)+fade, edgecolor=".25", linewidth=.55),
                       whiskerprops=edge, capprops=edge,
                       flierprops=dict(marker="o", markersize=2, markeredgewidth=.4,
                                       markeredgecolor=".24", markerfacecolor="none"))
        meanline, = ax.plot(np.arange(len(groups)), means, color="#C91617",
                            marker="s", ms=2.5, lw=.85, ls="--" if connect else "none", zorder=4)
        ax.set_xticks(np.arange(len(groups)), groups)
        ax.set(xlim=(-.5,len(groups)-.5), ylabel=name)
        ax.tick_params(top=True, right=True)
    fig.legend([Line2D([], [], color=".08", lw=.75), meanline], ["Median", "Mean"],
               loc="outside upper center", ncols=2).get_frame().set_linewidth(.45)
    panel_labels(fig, axs, list(metrics))
    return fig, axs


def heat_grid(metrics, columns, rows, *, xlabel="", ylabel="", limits=None,
              cmap="bwr", width=185, height=72):
    """Map metric names to row-by-column arrays, first row at the bottom.

    Each panel has an independent colorbar. Set limits={name: (lo, hi)} to
    specify scales. White is the scale midpoint. Gray marks missing cells.
    """
    if not metrics or not len(rows) or not len(columns):
        raise ValueError("Provide metrics, rows and columns.")
    items = []
    for name, data in metrics.items():
        a = np.ma.masked_invalid(_samples(data))
        if a.shape != (len(rows), len(columns)) or not a.count():
            raise ValueError("Check matrix dimensions and valid data for " + name)
        bounds = (limits or {}).get(name)
        lo, hi = bounds if bounds is not None else (None, None)
        if bounds is not None and not (np.isfinite([lo,hi]).all() and lo < hi
                                       and lo <= a.min() and hi >= a.max()):
            raise ValueError("Limits must increase and cover all values for " + name)
        items.append((name, a, lo, hi))
    fig, (axs,) = plt.subplots(1, len(items), squeeze=False, layout="constrained",
                              figsize=(width*MM, height*MM))
    palette = plt.get_cmap(cmap).with_extremes(bad="#E4E4E4")
    for ax, (name, a, lo, hi) in zip(axs, items):
        mesh = ax.pcolormesh(a, shading="flat", cmap=palette, vmin=lo, vmax=hi)
        ax.set_xticks(np.arange(len(columns))+.5, columns)
        ax.set_yticks(np.arange(len(rows))+.5, rows)
        ax.set(xlabel=xlabel, ylabel=ylabel)
        ax.set_title(name, fontsize=8.3, pad=3)
        cb = fig.colorbar(mesh, ax=ax, pad=.05, aspect=17)
        cb.solids.set_rasterized(False)
        cb.ax.tick_params(labelsize=7.1, length=2)
    panel_labels(fig, axs, list(metrics))
    return fig, axs


def demo(folder):
    from figstyle import configure, export
    configure(compact=True, layout_preview=True)
    rng = np.random.default_rng(316)
    data = {name: rng.beta(a,b,(3,90))*scale for name,a,b,scale in
            [("APE (%)",1.5,3,50), ("XR",12,2,1), ("NMAE",2,4,.10), ("NMSE",1.4,3,.014)]}
    data["NMAE"][1,3] = np.nan
    fig, _ = box_grid(data, ["Train", "Validation", "Test"])
    fig.supxlabel("Synthetic data for illustration only", fontsize=8)
    export(fig, Path(folder)/"box-demo", formats=("svg",))
    plt.close(fig)
    fields = {}
    for name, sample in data.items():
        a = sample[0,:55].reshape(11,5).copy()
        a[np.arange(11)[:,None] >= [3,5,7,9,11]] = np.nan
        fields[name] = a
    fig, _ = heat_grid(fields, range(1,6), range(2,13), xlabel="Structure", ylabel="Floor")
    fig.supxlabel("Synthetic data for illustration only. Gray indicates missing data.", fontsize=8)
    export(fig, Path(folder)/"heat-demo", formats=("svg",))
    plt.close(fig)


if __name__ == "__main__":
    import sys
    demo(sys.argv[1])
