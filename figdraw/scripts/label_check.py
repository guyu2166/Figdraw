"""Before export: detect potential series/annotation conflicts without previewing.
Use check_labels(ax) after setting data limits, annotations and legend.
The routine examines Line2D paths with markers, not images, patches, hatches,
other axes, stroke clipping, dash gaps, shadow or PDF/SVG backend font changes.
"""
import numpy as np
from matplotlib.text import Text,Annotation

def check_labels(ax, gap_pt=1.5):
    """Report (label text, series label) conflicts in first-draw preparation."""
    fig=ax.figure
    fig.canvas.draw()
    renderer=fig.canvas.get_renderer()
    scale=renderer.points_to_pixels(1)
    boxes=[]
    for txt in ax.texts:
        if not txt.get_visible() or not txt.get_text().strip():continue
        if isinstance(txt,Annotation):txt.update_positions(renderer)
        # Text only. The arrow itself can legitimately touch its point.
        b=Text.get_window_extent(txt,renderer)
        if b.overlaps(ax.bbox):
            boxes.append((txt.get_text(),b.padded(gap_pt*scale)))
    collisions=[]
    for line in ax.lines:
        if not line.get_visible() or line.get_alpha()==0:continue
        path=line.get_transform().transform_path(line.get_path())
        with_marker=line.get_marker() not in ('','None','none',' ',None)
        with_line=line.get_linestyle() not in ('','None','none',' ',None)
        for name,box in boxes:
            if with_line and path.intersects_bbox(box.padded(.5*line.get_linewidth()*scale),filled=False):
                collisions.append((name,line.get_label()))
            elif with_marker:
                x,y=path.vertices.T
                b=box.padded(.5*(line.get_markeredgewidth()+line.get_markersize())*scale)
                if np.any((b.x0<=x)&(x<=b.x1)&(b.y0<=y)&(y<=b.y1)):
                    collisions.append((name,line.get_label()))
    return collisions

if __name__=='__main__':
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots()
    xx=np.linspace(0,1,2500)
    ax.plot(xx,xx**1.63,'--',color='#a43b12',label='fit')
    ax.plot(.5,.75,'o',label='point')
    ax.text(.8,.8**1.63,'dense',ha='center',va='center')
    ax.text(.5,.75,'marker',ha='center',va='center')
    ax.annotate('safe',(.3,.3**1.63),xytext=(.05,.72),arrowprops={'arrowstyle':'-'})
    conflicts=check_labels(ax)
    assert ('dense','fit') in conflicts
    assert ('marker','point') in conflicts
    assert not any(k=='safe' for k,_ in conflicts)
    plt.close(fig)
    print("OK: three pre-export checks")
