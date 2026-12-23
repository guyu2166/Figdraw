"""Call figstyle.configure(cjk=True) before creating axes to inherit both fonts."""
from fractions import Fraction
from math import copysign, isfinite
from matplotlib.legend import Legend
from matplotlib.lines import Line2D
from matplotlib.ticker import NullLocator
from matplotlib.transforms import ScaledTranslation


def scale_bar(ax, length, unit, *, units_per_x, uniform_scale=False,
              xy=(.06, .07), color="white", lw=2.0):
    """Draw after setting limits. xy is the left endpoint in axes fractions.

    Confirm uniform horizontal scale on a calibrated or rectified image.
    units_per_x is physical length per x data unit, i.e. per image pixel for
    default imshow extent. For custom extent multiply the pixel calibration
    by image width in pixels / absolute extent width. Return (line, label).
    """
    if uniform_scale is not True:
        raise ValueError("Confirm uniform scale first. Rectify perspective images before use.")
    if ax.name != "rectilinear" or not ax.transData.is_affine:
        raise ValueError("A linear Cartesian image plane is required.")
    length, scale = float(length), float(units_per_x)
    if not all(isfinite(v) and v > 0 for v in (length, scale, lw)):
        raise ValueError("Length, calibration and line width must be positive and finite.")
    if not isinstance(unit, str) or not unit.strip():
        raise ValueError("Specify a physical unit.")
    x, y = xy
    left, right = ax.get_xlim()
    bottom, top = ax.get_ylim()
    dx = length / scale
    if not (0 <= x < 1 and 0 <= y < 1 and 0 < dx <= (1-x)*abs(right-left)):
        raise ValueError("The scale bar must fit inside the axes.")
    a, b = left + x*(right-left), bottom + y*(top-bottom)
    end = a + copysign(dx, right-left)
    if end == a:
        raise ValueError("Scale bar below coordinate precision.")
    line = Line2D([a, end], [b, b], color=color, lw=lw, linestyle="-",
                  solid_capstyle="butt", zorder=5, transform=ax.transData)
    ax.add_artist(line)  # Keep the bar out of autoscaling.
    number = str(length).removesuffix(".0")
    label = ax.annotate(f"{number} {unit.strip()}", ((a+end)/2, b),
                        xytext=(0, 2+lw/2), textcoords="offset points",
                        ha="center", va="bottom", color=color, zorder=5)
    return line, label


def threshold(ax, y, label=None, *, color=".35", ls="--", lw=.8, **kwargs):
    """Draw one supplied threshold. Pass the returned handle to a legend."""
    y = float(y)
    if not isfinite(y) or (ax.get_yscale() == "log" and y <= 0):
        raise ValueError("Invalid threshold for the y scale.")
    return ax.axhline(y, label=label, color=color, ls=ls, lw=lw, **kwargs)


def dual_legend(ax, curves, events, *, xy=(.025, .975), gap=4, **kwargs):
    """Stack two labeled handle groups at xy. gap is measured in points."""
    if not isfinite(gap) or gap < 0:
        raise ValueError("Use a nonnegative finite gap.")
    opts = dict(frameon=False)
    opts.update(kwargs)
    opts.update(loc="upper left", borderaxespad=0, bbox_to_anchor=xy)

    def group(handles, transform):
        handles = list(handles)
        names = [h.get_label() for h in handles]
        if not names or any(not s or s.startswith("_") for s in names):
            raise ValueError("Both groups require explicitly labeled handles.")
        return Legend(ax, handles, names, bbox_transform=transform, **opts)

    first = group(curves, ax.transAxes)
    fig = ax.figure
    offset = first.get_window_extent().height / fig.dpi + gap/72
    shift = ScaledTranslation(0, -offset, fig.dpi_scale_trans)
    second = group(events, ax.transAxes + shift)
    return ax.add_artist(first), ax.add_artist(second)


def fraction_ticks(ax, labels):
    """Use exact fraction strings as labels and their numeric values as x."""
    if isinstance(labels, str) or ax.get_xscale() != "linear":
        raise ValueError("Provide a sequence of labels on a linear x axis.")
    names = [str(s).strip() for s in labels]
    try:
        values = [float(Fraction(s)) for s in names]
    except (ZeroDivisionError, ValueError, OverflowError) as exc:
        raise ValueError("Invalid fraction or number.") from exc
    if not values or len(set(values)) != len(values):
        raise ValueError("Tick values must be nonempty and distinct.")
    ax.set_xticks(values, labels=names)
    ax.xaxis.set_minor_locator(NullLocator())
    return values
