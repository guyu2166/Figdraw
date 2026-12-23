"""Conservative display-coordinate checks for Matplotlib 3.8+ figures."""
import re
import numpy as np
from matplotlib.colors import to_rgba
from matplotlib.legend import Legend
from matplotlib.text import Annotation, Text
from matplotlib.transforms import Bbox


def inspect_layout(fig) -> list[str]:
    """Render, then report likely layout issues without editing any artists.

    Checks rectangular Cartesian axes. Rotated tick collisions, unassigned
    figure-level captions and shared panel captions are not inferred. A clean
    report does not replace inspecting exported files at publication size.
    """
    issues = []
    # Some canvases have no get_renderer(). The draw event also provides
    # the correct units for vector backends that temporarily change the DPI.
    def check(event):
        issues[:] = _inspect(fig, event.renderer)
    # Let constrained layout resolve shared labels before measuring final positions.
    if fig.get_layout_engine() is not None:
        fig.canvas.draw()
    cid = fig.canvas.mpl_connect("draw_event", check)
    try:
        fig.canvas.draw()
    finally:
        fig.canvas.mpl_disconnect(cid)
    return issues


def _inspect(fig, renderer):
    issues, captions = [], []
    pt = renderer.points_to_pixels(1.)
    canvas = fig.bbox.padded(.65*pt)

    def visible(a):
        return a is not None and a.get_visible() and a.get_alpha()!=0

    def bounds(text, label):
        if not visible(text) or not text.get_text().strip() or not to_rgba(text.get_color())[3]:
            return None
        if isinstance(text, Annotation):
            if not text._check_xy(renderer):
                return None
            # Resolve callable coordinates after the entire row has drawn.
            text.get_window_extent(renderer)
        # A visible annotation's arrow is not part of its text rectangle.
        box = Text.get_window_extent(text, renderer)
        if not np.isfinite(box.extents).all() or box.width<.01 or box.height<.01:
            return None
        if text.get_clip_on() and text.get_clip_box() is not None:
            box = Bbox.intersection(box, text.get_clip_box())
            if box is None:
                return None
        if not (canvas.contains(box.x0,box.y0) and canvas.contains(box.x1,box.y1)):
            issues.append(f"{label} text outside canvas: {text.get_text()[:50]!r}")
        return box

    def scale(axis, label):
        if not visible(axis):
            return None
        bounds(axis.get_offset_text(),label)
        lo,hi=sorted(axis.get_view_interval())
        sides=[[],[]]
        for tick in axis.get_major_ticks()+axis.get_minor_ticks():
            if not visible(tick) or not lo<=tick.get_loc()<=hi:
                continue
            for side,text in zip(sides,(tick.label1,tick.label2)):
                box=bounds(text,label)
                if box is not None and text.get_rotation()%90==0:
                    side.append((box,text.get_text()))
        dim=0 if axis.axis_name=="x" else 1
        for side in sides:
            side.sort(key=lambda t:t[0].min[dim]+t[0].max[dim])
            for (b,s),(c,t) in zip(side,side[1:]):
                overlap=Bbox.intersection(b,c)
                if overlap is not None and min(overlap.size)>pt:
                    issues.append(f"{label} overlapping tick labels: {s!r}, {t!r}")
                    break
        return bounds(axis.label,label)

    def obscures(ax,legend):
        frame=legend.get_frame()
        if legend.get_frame_on() and visible(frame) and frame.get_facecolor()[3]>.35:
            regions=[legend.get_window_extent(renderer)]
        else:
            regions=[t.get_window_extent(renderer) for t in legend.get_texts() if visible(t)]
        for region in regions:
            inner=Bbox.intersection(region.padded(-min(2.5*pt,min(region.size)*.20)),ax.bbox)
            if inner is None or min(inner.size)<2*pt:
                continue
            for line in ax.lines:
                if (not visible(line) or line.get_linestyle() in ("None","none",""," ")
                        or line.get_linewidth()<=0 or line.get_transform()!=ax.transData
                        or not to_rgba(line.get_color())[3]
                        or (legend.axes is ax and line.get_zorder()>legend.get_zorder())):
                    continue
                path=ax.transData.transform_path(line.get_path())
                if path.intersects_bbox(inner,filled=False):
                    return True
        return False

    for t in fig.texts:
        bounds(t,"Figure")
    axes=[a for a in fig.axes if visible(a) and a.name=="rectilinear"
          and a.get_label()!="<colorbar>" and getattr(a,"_colorbar",None) is None]
    for i,ax in enumerate(axes,1):
        tag=f"Axes {i}"
        xlabel=None
        if ax.axison:
            xlabel=scale(ax.xaxis,tag+" x")
            scale(ax.yaxis,tag+" y")
        for title in [ax.title,ax._left_title,ax._right_title]:
            bounds(title,tag)
        for t in ax.texts:
            b=bounds(t,tag)
            key=re.match(r"^\s*(\([a-zA-Z]\))",t.get_text())
            if b is None or not key or t.get_rotation()%360:
                continue
            cx=(b.x0+b.x1)/2
            # A shared label on F06 is attached to the rightmost axis, with
            # its anchor outside it, between neighboring plots.
            if not ax.bbox.x0<=cx<=ax.bbox.x1 and len(axes)>1:
                continue
            label=tag+" "+key[1]
            if abs(cx-(ax.bbox.x0+ax.bbox.x1)/2)>2*pt:
                issues.append(f"{label} panel caption not centered")
            if b.y1>(xlabel.y0 if xlabel is not None else ax.bbox.y0)+.5*pt:
                issues.append(f"{label} panel caption not below x-axis label")
            captions.append((ax.bbox.y0,b.y0,label))
        for lg in ax.get_children():
            if isinstance(lg,Legend) and visible(lg):
                for t in [lg.get_title(),*lg.get_texts()]:
                    bounds(t,tag+" legend")
                if obscures(ax,lg):
                    issues.append(f"{tag} legend covers a data curve")
    for lg in fig.legends:
        if visible(lg):
            for t in [lg.get_title(),*lg.get_texts()]:
                bounds(t,"Figure legend")
            if any(obscures(a,lg) for a in axes):
                issues.append("Figure legend covers a data curve")
    for j,(row,base,label) in enumerate(captions):
        for y0,b0,name in captions[:j]:
            if abs(y0-row)<2*pt and abs(b0-base)>2*pt:
                issues.append(f"{label} and {name} panel captions misaligned in row")
                break
    return issues
