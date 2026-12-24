"""Screen real vector PDFs after export. Flags are leads for review, never a quality score.
Run: python inspect_proof.py plot.pdf --width-mm 88 --json or --self-test
"""
import argparse, json, re
from pathlib import Path
import fitz

def length_inside(a,b,r):
    # A closed parametric segment with positive length in the shrunken text box.
    lo,hi=0.,1.
    for p,v,mn,mx in [(a.x,b.x-a.x,r.x0,r.x1),(a.y,b.y-a.y,r.y0,r.y1)]:
        if abs(v)<1e-8:
            if p<mn or p>mx:return 0.
        else:
            x,y=sorted(((mn-p)/v,(mx-p)/v))
            lo,hi=max(lo,x),min(hi,y)
            if lo>=hi:return 0.
    return (hi-lo)*abs(b-a)

def crosses(a,b,r):
    return length_inside(a,b,r)>.85

def inspect(page, width_mm=None, min_size=6.0):
    if width_mm is not None and width_mm <= 0: raise ValueError("Target width must be positive")
    pagebox=page.rect
    scale=width_mm*72/25.4/pagebox.width if width_mm else 1.0
    names=set(); items=[]; issues=[]; sizes=[]; skip=set()
    for b in page.get_text('dict',flags=0,clip=fitz.INFINITE_RECT())['blocks']:
        for line in b.get('lines',[]):
            for s in line['spans']:
                label=s['text'].strip()
                if not label: continue
                names.add(s['font'])
                size=s['size']*scale
                rect=fitz.Rect(s['bbox'])
                sizes.append(size)
                if not (pagebox+(-.5,-.5,.5,.5)).contains(rect):
                    issues.append(['outside-page',label])
                if size < min_size and len(label)>2:
                    issues.append(['small-print',label,round(size,2)])
                # Ignore likely superscript/subscript fragments; shrink font metrics
                # before comparing. Real glyph ink and text bounds can differ.
                if rect.width < 1 or rect.height < 1:continue
                pad_x=rect.width*(.08 if rect.width<rect.height else .015)
                pad_y=rect.height*(.14 if rect.width>=rect.height else .04)
                r=rect+(pad_x,pad_y,-pad_x,-pad_y)
                for old,text in items:
                    overlap=(r&old).get_area()/min(r.get_area(),old.get_area())
                    if overlap>.10:issues.append(['check-overlap',text,label,round(overlap,2)])
                if min(map(abs,line['dir']))>.01:skip.add(len(items))
                items.append((r,label))
    # Only straight, stroked segments are screened. A white cover, clipping,
    # a dash gap or draw order can make an apparent crossing invisible.
    flagged=set(skip)
    # Ignore lines behind opaque label backgrounds (simple closed rectangles).
    covers=[]
    for stroke in reversed(page.get_drawings()):
        if (stroke.get('fill') is not None and stroke.get('fill_opacity',1)>.98
                and len(stroke['items'])==1 and stroke['items'][0][0]=='re'):
            covers.append(stroke['rect'])
        if stroke['type'] not in ('s','fs') or not stroke.get('stroke_opacity',1):continue
        col=stroke.get('color')
        if col and min(col)>.68:continue
        bounds=stroke['rect']+(-.5,-.5,.5,.5)
        nearby=[(j,r,name) for j,(r,name) in enumerate(items) if j not in flagged and r.intersects(bounds) and not any(box.contains(r) for box in covers)]
        if not nearby:continue
        # Accumulate visible path length per text box within one stroke.
        # High-density curves may consist entirely of sub-point segments.
        lengths={}
        for segment in stroke['items']:
            if segment[0]!='l':continue
            _,p,q=segment
            for j,r,name in nearby:
                if j in flagged:continue
                lengths[j]=lengths.get(j,0.)+length_inside(p,q,r)
                if lengths[j]>.85:
                    flagged.add(j)
                    issues.append(['check-line-through-text',name,round(r.x0,1),round(r.y0,1)])
    if not names:issues.append(['no-live-text','Review outlines or image manually'])
    for n in sorted(names):
        key=re.sub('[^a-z]','',n.lower().split('+')[-1])
        if not key.startswith(('timesnewroman','simsun')):
            issues.append(['check-font',n])
    return {'page':page.number+1,'native_width_mm':round(pagebox.width*25.4/72,2),
            'scale':round(scale,3),'min_pt':round(min(sizes),2) if sizes else None,
            'fonts':sorted(names),'spans':len(items),'warnings':issues}

def test():
    with fitz.open() as d:
        p=d.new_page(width=260,height=115)
        p.insert_text((20,40),'Peak displacement',fontsize=10)
        p.insert_text((170,40),'Time (s)',fontsize=10)
        assert not any(w[0]=='check-overlap' for w in inspect(p)['warnings'])
        assert any(w[0]=='small-print' for w in inspect(p,35)['warnings'])
        p.insert_text((30,40),'Frequency',fontsize=10)
        assert any(w[0]=='check-overlap' for w in inspect(p)['warnings'])
        assert any(w[0]=='check-font' for w in inspect(p)['warnings'])
        p.draw_line((10,36),(250,36))
        assert any(w[0]=='check-line-through-text' for w in inspect(p)['warnings'])
        assert not crosses(fitz.Point(0,0),fitz.Point(1,1),fitz.Rect(2,2,3,3))
        assert any(w[0]=='no-live-text' for w in inspect(d.new_page())['warnings'])
        p=d.new_page(width=200,height=80)
        p.insert_text((15,30),'Value',fontsize=10)
        p.draw_polyline([(x/5,27) for x in range(400)],color=(.65,.24,.07),dashes='[4 2] 0')
        assert any(w[0]=='check-line-through-text' and w[1]=='Value' for w in inspect(p)['warnings'])
    print('OK: eight PDF proof checks')

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('files',nargs='*',type=Path)
    ap.add_argument('--width-mm',type=float)
    ap.add_argument('--min-pt',type=float,default=6.)
    ap.add_argument('--json',action='store_true')
    ap.add_argument('--self-test',action='store_true')
    a=ap.parse_args()
    if a.self_test:test()
    if not (a.files or a.self_test):ap.error('Supply PDFs or --self-test')
    rows=[]
    for f in a.files:
        with fitz.open(f) as d:
            for page in d:rows.append(dict(file=str(f),**inspect(page,a.width_mm,a.min_pt)))
    if a.json:print(json.dumps(rows,ensure_ascii=False,indent=2))
    else:
        for row in rows:
            print(row['file'],row['page'],'page width (mm)',row['native_width_mm'],'minimum (pt)',row['min_pt'])
            for w in row['warnings']:print('  ',*w)
