"""Verify a single-page vector PDF against explicit visual requirements.

Use after recording reference regions independently of the drawing code.
Coordinates are fractions from the top left of the page. This checks the
specified properties only. It never guesses scientific annotations from data.
"""
import argparse
import json
import math
import re
from pathlib import Path
import fitz


def fraction_box(values):
    x0,y0,x1,y1 = map(float,values)
    if not (0 <= x0 <= x1 <= 1 and 0 <= y0 <= y1 <= 1):
        raise ValueError("Expected a normalized box [left, top, right, bottom]")
    return x0,y0,x1,y1


def vector_matches(path, rule, width, height):
    if "bbox" in rule:
        expected = fraction_box(rule["bbox"])
        tol = float(rule.get("tolerance",.01))
        if not 0 <= tol < 1:
            raise ValueError("Invalid normalized coordinate tolerance")
        observed = (v/size for v,size in zip(path["rect"], (width,height,width,height)))
        if any(abs(a-b)>tol for a,b in zip(observed,expected)):
            return False
    if "width_pt" in rule:
        if path["width"] is None or not math.isclose(path["width"],float(rule["width_pt"]),abs_tol=.015):
            return False
    for attr in ("fill","color"):
        if attr not in rule:
            continue
        rgb = rule[attr]
        if not re.fullmatch("#[0-9a-fA-F]{6}",rgb):
            raise ValueError("Colours must be #RRGGBB")
        triple = tuple(int(rgb[i:i+2],16) for i in (1,3,5))
        actual = path[attr]
        if not actual or len(actual)!=3 or any(abs(e-255*c)>3 for e,c in zip(triple,actual)):
            return False
    if "dashed" in rule:
        if not isinstance(rule["dashed"],bool):
            raise ValueError("dashed must be a boolean")
        if path["color"] is None or bool(re.search(r"\[\s*[.0-9]",path["dashes"] or ""))!=rule["dashed"]:
            return False
    return True


def inspect(pdf, rules):
    if not isinstance(rules,list) or not rules:
        raise ValueError("Provide at least one rule.")
    problems=[]
    with fitz.open(pdf) as doc:
        if len(doc)!=1 or doc[0].rotation:
            raise ValueError("Use a single unrotated PDF page.")
        page=doc[0]
        w,h=page.rect.width,page.rect.height
        vec=page.get_drawings()
        words=page.get_text("words")
        for i,rule in enumerate(rules,1):
            name=rule.get("name",str(i))
            n=rule.get("count",1)
            if type(n) is not int or n<0:
                raise ValueError("count must be a nonnegative integer")
            if "word" in rule:
                if set(rule)-{"name","word","region","count"} or not rule["word"] or len(rule["word"].split())!=1:
                    raise ValueError("Use a single PDF word and an optional region")
                x,y,X,Y=fraction_box(rule.get("region",[0,0,1,1]))
                found=sum(text==rule["word"] and x<=(a+c)/(2*w)<=X and y<=(b+d)/(2*h)<=Y
                          for a,b,c,d,text,*_ in words)
            else:
                allowed={"bbox","color","fill","width_pt","dashed"}
                if not allowed.intersection(rule) or set(rule)-allowed-{"name","count","tolerance"}:
                    raise ValueError("Unrecognized vector requirement")
                found=sum(vector_matches(path,rule,w,h) for path in vec)
            if n!=found:
                problems.append(f"{name} expected {n}, found {found}")
    return problems


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf",type=Path)
    p.add_argument("rules",type=Path)
    args=p.parse_args()
    req=json.loads(args.rules.read_text(encoding="utf-8-sig"))
    failures=inspect(args.pdf,req)
    for failure in failures:
        print(failure)
    print(f"{len(req)-len(failures)}/{len(req)} requirements met")
    raise SystemExit(1 if failures else 0)
