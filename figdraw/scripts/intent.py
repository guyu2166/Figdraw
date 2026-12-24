"""Evidence and legend helpers. No automatic selection of a scientific claim."""
import numpy as np

def first_crossing(x, y, level, rising=True):
    """Return first bracket and linear estimate. NaNs break the trace."""
    x, y = np.asarray(x,float), np.asarray(y,float)
    if x.ndim != 1 or x.shape != y.shape or not np.isfinite(x).all() or np.any(np.diff(x)<=0) or not np.isfinite(level):
        raise ValueError('Expected aligned samples on a strictly increasing finite axis and a finite level.')
    z = (y-level)*(1 if rising else -1)
    if len(z) and z[0] == 0:
        return (0,0,float(x[0]))
    for i,(a,b) in enumerate(zip(z,z[1:])):
        if np.isfinite([a,b]).all() and a < 0 <= b:
            return (i,i+1,float(x[i]+(x[i+1]-x[i])*(-a)/(b-a)))
    return None

def place_legend(ax, *, protected=(), locations=None, gap_pt=3, **kwargs):
    """Try clean in-panel positions only. Return (legend,location) or (None,None).
    Call after setting extents, labels and annotations. protected: iterable of
    data-coordinate rectangles (xmin,ymin,xmax,ymax). Use handles= explicitly
    if needed. Does not reserve artists on secondary axes or inset axes.
    Never silently cover evidence. On failure regroup/direct-label or reflow.
    """
    from matplotlib.transforms import Bbox
    from matplotlib.collections import PathCollection,LineCollection,PolyCollection
    if ax.get_legend() is not None:
        raise ValueError('Call before placing a legend.')
    if any(k in kwargs for k in ('loc','bbox_to_anchor','bbox_transform','mode')):
        raise ValueError('Use locations= to control candidate in-panel positions.')
    if not len(kwargs.get('handles',ax.get_legend_handles_labels()[0])):
        raise ValueError('No legend entries')
    fig=ax.figure
    fig.canvas.draw()
    r=fig.canvas.get_renderer()
    pt=r.points_to_pixels(1.)
    bounds=ax.get_window_extent(r)
    occlude=[t.get_window_extent(r) for t in ax.texts if t.get_visible()]
    for rect in protected:
        p=ax.transData.transform(np.array(rect,float).reshape((2,2)))
        occlude.append(Bbox.from_extents(*p.min(axis=0),*p.max(axis=0)))
    paths=[]
    for line in ax.lines:
        if not line.get_visible():continue
        if line.get_linestyle() not in ('None','','none',' '):
            paths.append((line.get_transform().transform_path(line.get_path()),line.get_linewidth()*pt/2,False))
        if line.get_marker() not in (None,'None','','none',' '):
            xy=line.get_transform().transform(line.get_xydata())
            d=(line.get_markersize()+line.get_markeredgewidth())*pt/2
            occlude += [Bbox.from_bounds(x-d,y-d,2*d,2*d) for x,y in xy if np.isfinite([x,y]).all()]
    for a in ax.patches:
        if a.get_visible():
            paths.append((a.get_transform().transform_path(a.get_path()),a.get_linewidth()*pt/2,a.get_fill()))
    for c in ax.collections:
        if not c.get_visible():continue
        if isinstance(c,PathCollection):
            offsets=c.get_offset_transform().transform(c.get_offsets())
            d=(np.sqrt(max(c.get_sizes(),default=36))+max(c.get_linewidths(),default=0))*pt*.72
            occlude += [Bbox.from_bounds(x-d,y-d,2*d,2*d) for x,y in offsets if np.isfinite([x,y]).all()]
        elif isinstance(c,(LineCollection,PolyCollection)):
            for p in c.get_paths():
                paths.append((c.get_transform().transform_path(p),max(c.get_linewidths(),default=1)*pt/2,isinstance(c,PolyCollection)))
        else:
            return None,None
    if ax.images or ax.child_axes or ax.tables:
        return None,None
    for loc in (locations or ('upper right','upper left','lower right','lower left','upper center','lower center','center right','center left')):
        leg=ax.legend(loc=loc,**kwargs)
        b=leg.get_window_extent(r)
        ok=(bounds.contains(*b.min) and bounds.contains(*b.max))
        b=b.padded(gap_pt*pt)
        if ok and not any(b.overlaps(t) for t in occlude) and not any(p.intersects_bbox(b.padded(d),filled=f) for p,d,f in paths):
            return leg,loc
        leg.remove()
    return None,None
