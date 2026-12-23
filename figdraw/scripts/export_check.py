"""Local post-export checks. No upload or external rendering applications.
python -B export_check.py FIGURE ... --engine Python --out review [--preview]
Exit 1 on detected failures. Every output still requires visual inspection.
"""
import argparse
import json
import math
from pathlib import Path
import re
from xml.etree import ElementTree as ET


def font_kind(name):
    key=re.sub(r"[^a-z0-9]", "", re.sub(r"^[A-Z]{6}\+", "", name).lower())
    if re.fullmatch(r"timesnewroman(?:ps)?(?:bold)?(?:italic)?(?:mt)?",key):
        return "Times New Roman"
    if key in ("simsun","simsunregular") or name=="宋体":
        return "SimSun"
    return None


def warn_font(r,args,msg):
    r["warnings" if args.preview else "errors"].append(msg)


def width_check(page,mm,args,r):
    page["width_mm"]=mm
    if mm is None:
        r["errors" if args.width_mm else "warnings"].append("Width cannot be determined. Verify the final placement size.")
    elif not math.isfinite(mm) or mm<=0:
        r["errors"].append("Invalid physical width.")
    elif args.width_mm and abs(mm-args.width_mm)>.2:
        r["errors"].append(f"Width {mm:.3f} mm differs from target by more than 0.2 mm.")


def svg_mm(s):
    m=re.fullmatch(r"\s*([+\-.0-9eE]+)\s*(mm|cm|in|pt|pc|px|)\s*",s or "")
    if not m:
        return None
    number=float(m[1])
    if not math.isfinite(number) or number<=0:
        raise ValueError("Nonpositive or invalid SVG dimension.")
    return number*{"mm":1,"cm":10,"in":25.4,"pt":25.4/72,"pc":25.4/6,
                   "px":25.4/96,"":25.4/96}[m[2]]


def svg(path,args,r):
    from matplotlib import font_manager as fm
    root=ET.parse(path).getroot()
    tag=lambda e:e.tag.rsplit("}",1)[-1]
    if tag(root)!="svg":
        raise ValueError("Expected an SVG root.")
    r.update(format="SVG",viewBox=root.get("viewBox"),width=root.get("width"),height=root.get("height"))
    if r["viewBox"]:
        vals=list(map(float,re.split(r"[,\s]+",r["viewBox"].strip())))
        if len(vals)!=4 or not all(map(math.isfinite,vals)) or min(vals[2:])<=0:
            raise ValueError("Invalid SVG viewBox.")
    width_check(r,svg_mm(r["width"]),args,r)
    r["height_mm"]=svg_mm(r["height"])
    families=set()
    counts=dict(shapes=0,text_runs=0,unknown_fonts=0,linked_images=0)
    def walk(e,font=""):
        kind=tag(e)
        if kind in ("defs","metadata","clipPath","mask","symbol","pattern","title","desc"):
            return
        style=dict(p.strip().split(":",1) for p in e.get("style","").split(";") if ":" in p)
        style={k.strip().lower():v.strip() for k,v in style.items()}
        if style.get("display",e.get("display"))=="none" or style.get("opacity",e.get("opacity"))=="0":
            return
        font=style.get("font-family",e.get("font-family",font))
        if "font" in style:
            m=re.search(r"\d(?:px|pt|em|%)\s+(.+)",style["font"])
            font=m[1] if m else ""
        if kind in ("text","tspan","textPath"):
            text=(e.text or "")+"".join(c.tail or "" for c in e)
            if text.strip():
                counts["text_runs"]+=1
                names=[s.strip(" '\"") for s in font.split(",") if s.strip()]
                families.update(names)
                required=set()
                if re.search(r"[\u3000-\u30ff\u3400-\u9fff\uff01-\uffef]",text):
                    required.add("SimSun")
                if re.search(r"[A-Za-z0-9]",text):
                    required.add("Times New Roman")
                if not names or not required.issubset(map(font_kind,names)):
                    counts["unknown_fonts"]+=1
        if kind in ("path","line","polygon","polyline","circle","ellipse","rect","image","use"):
            fill=style.get("fill",e.get("fill","")).lower()
            stroke=style.get("stroke",e.get("stroke","none")).lower()
            if not (kind=="rect" and fill in ("white","#fff","#ffffff","none") and stroke=="none"):
                counts["shapes"]+=1
        if kind=="image" and not e.get("href",e.get("{http://www.w3.org/1999/xlink}href","")).startswith("data:"):
            counts["linked_images"]+=1
        for child in e: walk(child,font)
    walk(root)
    r.update(counts)
    if not counts["shapes"] and not counts["text_runs"]:
        r["errors"].append("No apparent visible content in SVG.")
    if not counts["text_runs"]:
        r["warnings"].append("No live SVG text. Verify any outlined text at source.")
    installed={f.name for f in fm.fontManager.ttflist if Path(f.fname).is_file()}
    r["fonts"]={name:{"family":font_kind(name),"installed":font_kind(name) in installed}
                for name in sorted(families)}
    if counts["unknown_fonts"] or any(not info["family"] for info in r["fonts"].values()):
        warn_font(r,args,"Unresolved or unexpected SVG font declaration. Inspect source styles.")
    if any(f["family"] and not f["installed"] for f in r["fonts"].values()):
        warn_font(r,args,"Declared font family missing from the local Matplotlib font list.")
    r["warnings"].append("XML inspection only. Open SVG to check blank areas, clipping, links and actual fonts.")


def preview(im,page,out,r):
    from PIL import Image
    rgb=Image.new("RGB",im.size,"white")
    rgba=im.convert("RGBA")
    rgb.paste(rgba,mask=rgba.getchannel("A"))
    extrema=rgb.getextrema()
    page["uniform_render"]=all(a==b for a,b in extrema)
    if page["uniform_render"]:
        r["errors"].append(f"Page {page['page']} renders as a uniform field.")
    rgb.thumbnail((2200,2200),getattr(Image,"Resampling",Image).LANCZOS)
    if out.is_symlink():
        raise ValueError("Preview file must not be a symlink.")
    rgb.save(out)
    page["preview"]=out.name


def bitmap(path,args,r,stem):
    from PIL import Image
    with Image.open(path) as image:
        if image.format!=r["format"]:
            raise ValueError("Bitmap content does not match the extension.")
        for i in range(image.n_frames):
            image.seek(i)
            image.load()
            p=dict(page=i+1,pixels=image.size)
            r["pages"].append(p)
            dpi=image.info.get("dpi")
            if image.format=="TIFF" and (282 not in image.tag_v2 or image.tag_v2.get(296,2)==1):
                dpi=None
            if dpi and all(math.isfinite(d) and d>0 for d in dpi):
                p["dpi"]=list(map(float,dpi))
                width_check(p,image.width*25.4/dpi[0],args,r)
                if args.dpi and min(dpi)<args.dpi-.5:
                    r["errors"].append(f"Page {i+1} is below the requested minimum DPI.")
            else:
                width_check(p,None,args,r)
                if args.dpi:
                    r["errors"].append("Cannot verify requested DPI without resolution metadata.")
            if args.width_mm:
                p["effective_dpi_at_target_width"]=image.width*25.4/args.width_mm
            preview(image,p,stem.parent/f"{stem.name}-{i+1}.png",r)
    r["warnings"].append("Raster fonts cannot be identified from pixels. Check source file and original resolution.")


def pdf(path,args,r,stem):
    import fitz
    from PIL import Image
    with fitz.open(path) as doc:
        if not doc.is_pdf or not len(doc) or doc.needs_pass:
            raise ValueError("Cannot inspect an empty, encrypted or invalid PDF.")
        if doc.is_repaired:
            r["warnings"].append("PDF required automatic repair. Re-export and recheck.")
        for page in doc:
            n=page.number+1
            rect=page.rect
            p=dict(page=n,height_mm=rect.height*25.4/72,fonts=[])
            r["pages"].append(p)
            width_check(p,rect.width*25.4/72,args,r)
            for xref,ext,kind,name,*_ in page.get_fonts():
                embedded=bool(xref and doc.extract_font(xref)[3])
                p["fonts"].append(dict(name=name,type=kind,embedded=embedded))
                if not embedded or not font_kind(name):
                    warn_font(r,args,f"Page {n}: unverified embedding or unexpected font {name}.")
            if not p["fonts"] or not page.get_text().strip():
                r["warnings"].append(f"Page {n}: no verifiable live text. Check source fonts.")
            pix=page.get_pixmap(matrix=fitz.Matrix(2200/max(rect.width,rect.height),2200/max(rect.width,rect.height)),
                                colorspace=fitz.csRGB,alpha=False)
            preview(Image.frombytes("RGB",(pix.width,pix.height),pix.samples),p,
                    stem.parent/f"{stem.name}-{n}.png",r)


def inspect(path,args,index):
    r=dict(file=str(path),errors=[],warnings=[],pages=[])
    try:
        r["bytes"]=path.stat().st_size
        if not r["bytes"] or not path.is_file(): raise ValueError("Missing or empty regular file.")
        fmt=path.suffix[1:].upper()
        r["format"]=fmt="TIFF" if fmt=="TIF" else fmt
        stem=args.out/f"render-{index:03}"
        if fmt=="SVG": svg(path,args,r)
        elif fmt=="PDF": pdf(path,args,r,stem)
        elif fmt in ("TIFF","PNG"): bitmap(path,args,r,stem)
        else: raise ValueError("Expected SVG, PNG, TIFF or PDF.")
        if args.dpi and fmt in ("SVG","PDF"):
            r["warnings"].append("Overall DPI check does not apply to vectors. Check embedded rasters separately.")
    except Exception as exc:
        r["errors"].append(f"{type(exc).__name__}: {exc}")
    r["status"]="failed" if r["errors"] else ("layout_only" if args.preview else "manual_review_required")
    return r


def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("files",nargs="+",type=Path)
    ap.add_argument("--engine",required=True,choices=["Python","Origin"])
    ap.add_argument("--out",required=True,type=Path)
    ap.add_argument("--width-mm",type=float,help="Target physical width, tolerance 0.2 mm")
    ap.add_argument("--dpi",type=float,help="Minimum bitmap DPI, tolerance 0.5 DPI")
    ap.add_argument("--preview",action="store_true",help="Layout only. Flag font issues as warnings.")
    args=ap.parse_args(argv)
    if any(x is not None and (not math.isfinite(x) or x<=0) for x in [args.width_mm,args.dpi]):
        ap.error("Width and DPI must be positive finite values.")
    for path in args.files:
        if (path.resolve().parent == args.out.resolve()
                and re.fullmatch(r"report[.]json|render-\d+-\d+[.]png",path.name,re.I)):
            ap.error("Choose an output directory separate from the input reports or previews.")
    args.out.mkdir(exist_ok=True,parents=True)
    checks=[inspect(path,args,i+1) for i,path in enumerate(args.files)]
    report=dict(engine_declared=args.engine,engine_verified=False,layout_only=args.preview,
                target_width_mm=args.width_mm,minimum_bitmap_dpi=args.dpi,files=checks,
                manual_review=["Verify the declared export engine from the source project or script.",
                  "Open every original at final size. Check missing content, clipping, overlaps, fonts, units and scale.",
                  "Compare plotted values, labels, panels and thresholds against the original data.",
                  "Check for watermarks, substituted assets, incorrect arrows and obscured curves.",
                  "Layout previews require a fresh final export and inspection."])
    out=args.out/"report.json"
    if out.is_symlink(): ap.error("Report must not be a symlink.")
    out.write_text(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False),encoding="utf-8")
    print(out)
    return int(any(r["errors"] for r in checks))


if __name__=="__main__":
    raise SystemExit(main())
