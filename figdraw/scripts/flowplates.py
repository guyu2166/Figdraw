"""Run python3 -B flowplates.py DIR to export four standalone, editable SVGs."""
from html import escape
from pathlib import Path
from sys import argv

TITLE = "温度传感器标定与性能验证"
BOTTOM = "判定测温误差是否满足要求"
# 阶段、任务、方法或依据（两项）、阶段产出
ROWS = [
    ("试验设计", "选取标定点和验证点", "工作温区", "允许误差", "试验方案"),
    ("数据采集", "待温度稳定后同步读数", "标准温度计", "电压采集仪", "温度与电压记录"),
    ("传感器标定", "拟合温度与电压的关系", "标定点数据", "最小二乘法", "温度换算公式"),
    ("独立验证", "在验证点重复测温", "换算温度", "参考温度", "各次测温误差"),
    ("结果评定", "比较最大绝对误差与限值", "验证误差", "允许误差", "是否满足要求"),
]
SANS = "'Times New Roman',SimSun"
SONG = SANS
BOLD = False


class Plate:
    def __init__(self, w, h, font=SANS, ink="#182329"):
        self.ink = ink
        self.items = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
                      f'<title>{escape(TITLE)}</title>', f'<g font-family="{font}" text-anchor="middle">']
        self.box(0, 0, w, h)

    def text(self, x, y, label, size=24, color=None, bold=False):
        lines = label.split("\n")
        for i, line in enumerate(lines):
            base = y + (i - (len(lines)-1)/2)*size*1.36 + size*.35
            self.items.append(f'<text x="{x}" y="{base:g}" font-size="{size}" font-weight="{700 if BOLD and bold else 400}" fill="{color or self.ink}">{escape(line)}</text>')

    def box(self, x, y, w, h, label="", fill="white", stroke="none", r=0,
            size=24, color=None, bold=False, dash="none", sw=1.6):
        self.items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-dasharray="{dash}"/>')
        if label:
            self.text(x+w/2, y+h/2, label, size, color, bold)

    def line(self, path, color=None, sw=1.6):
        self.items.append(f'<path d="M{path}" fill="none" stroke="{color or self.ink}" stroke-width="{sw}"/>')

    def arrow(self, x, y, X, Y, color=None, sw=2, head=11):
        """Horizontal or vertical connector. Arrowhead remains editable as a polygon."""
        assert (X == x) != (Y == y)
        a, b = (X-x)/max(abs(X-x),1), (Y-y)/max(abs(Y-y),1)
        u, v = X-head*a, Y-head*b
        self.line(f"{x} {y} L{u} {v}", color, sw)
        d = head*.56
        self.items.append(f'<polygon points="{X},{Y} {u+b*d},{v-a*d} {u-b*d},{v+a*d}" fill="{color or self.ink}"/>')

    def svg(self):
        return "\n".join(self.items + ["</g></svg>\n"])


def matrix():
    p = Plate(1120, 1100)
    gray = "#858B8E"
    for x,w,t in [(18,125,"研究阶段"), (161,490,TITLE), (670,223,"阶段产出"), (912,190,"方法与依据")]:
        p.box(x,16,w,68,t,"#CCE8F0","#ACBEC1",size=25,bold=True)
    for i, (stage, task, a, b, result) in enumerate(ROWS):
        c = ["#E2EFD9","#E3DEEB","#FAD7BC","#FEF5D6","#FFD9DA"][i]
        y = 102+198*i
        p.box(18,y,125,178, f"第{'一二三四五'[i]}阶段",c,"#BBBBBB",size=21,bold=True)
        for x,w in [(161,490),(670,223),(912,190)]:
            p.box(x,y,w,178,stroke=gray,dash="6 4")
        p.box(176,y+16,460,146,stroke="#BAC0BD",r=8)
        p.box(176,y+16,460,48,stage,c,"#BAC0BD",r=7,size=23,bold=True)
        p.text(406,y+111,task,26)
        p.box(684,y+35,195,108,result,c,"#BAC0BD",size=22,bold=True)
        for j, s in enumerate((a,b)):
            p.box(928,y+20+j*80,158,58,s,"#F9FAFA","#B5BABC",size=21)
        p.arrow(636,y+89,684,y+89,"#707C83",4,16)
        p.line(f"928 {y+49} h-25 v80 h25",gray,2)
        p.arrow(903,y+89,879,y+89,gray,2,10)
        if i < 4:
            p.arrow(406,y+162,406,y+198,"#657279",2.5,13)
    return p.svg()


def mono():
    p = Plate(1120, 930, SONG, "black")
    def node(x,y,w,t):
        p.box(x,y,w,64,t,stroke="black",size=26,sw=2)
    node(335,20,450,TITLE)
    p.arrow(560,84,560,132)
    for i, (_,task,a,b,result) in enumerate(ROWS):
        y = 132+i*158
        node(365,y,390,task)
        node(819,y,282,result)
        p.arrow(755,y+32,819,y+32)
        p.box(19,y-31,280,126,stroke="black",dash="6 4")
        for k,s in enumerate((a,b)):
            p.box(34,y-20+56*k,250,48,s,stroke="black",size=23)
        p.line(f"284 {y+4} H331 v56 H284")
        p.arrow(331,y+32,365,y+32)
        if i<4:
            p.arrow(560,y+64,560,y+158)
    return p.svg()


def groups():
    p = Plate(1140, 898, SONG, "#091621")
    pale,teal,violet = "#BAE0E3","#73BFC5","#A4A3E0"
    navy = "#24235B"
    def panel(x,y,w,h,s,main=False):
        p.box(x,y,w,h,stroke="#9896CC",dash="8 5",sw=3)
        p.box(x+9,y+9,w-18,h-18,s,pale if main else "#D9EEEF",size=25,bold=True)
    p.box(301,14,538,63,TITLE,pale,teal,size=29,bold=True)
    p.arrow(570,77,570,108,navy,6,17)
    for i, y in [(0,108),(3,564),(4,700)]:
        _,task,a,b,result=ROWS[i]
        panel(301,y,538,94,task,True)
        panel(20,y,218,94,a)
        panel(902,y,218,94,b)
        p.arrow(238,y+47,301,y+47,"#397D82",6,19)
        p.arrow(902,y+47,839,y+47,"#397D82",6,19)
        p.arrow(570,y+94,570,y+136,navy,6,17)
    p.box(11,244,1118,279,stroke=navy,dash="11 5",sw=3)
    p.box(24,378,1092,130,fill=teal)
    for i, cx in [(1,297),(2,843)]:
        _,task,a,b,result=ROWS[i]
        p.box(cx-237,264,474,72,task,pale,teal,size=26,bold=True)
        p.line(f"{cx-130} 359 h260","black",5)
        p.arrow(cx,359,cx,336,"black",5,13)
        for x,t in [(cx-130,a),(cx+130,b)]:
            p.box(x-119,392,238,102,t,violet,size=25,bold=True)
            p.line(f"{x} 392 V359","black",4)
    p.arrow(534,300,606,300,navy,5,17)
    p.arrow(570,523,570,564,navy,6,17)
    p.box(301,836,538,44,ROWS[-1][-1],pale,teal,size=24,bold=True)
    return p.svg()


def blue():
    p = Plate(860, 1220)
    c = "#4772C5"
    def pill(x,y,w,h,s,r=24,size=24):
        p.box(x,y,w,h,s,c,"#A5ACBA",r,size,"white")
    pill(24,20,812,68,TITLE,34,28)
    p.arrow(160,88,160,143,c,2,14)
    for i,(stage,task,a,b,result) in enumerate(ROWS):
        y = 118+204*i
        pill(24,y+25,272,110,stage,24,27)
        p.box(379,y,457,160,stroke=c,r=36,dash="13 7",sw=3)
        pill(395,y+16,425,57,task)
        pill(395,y+87,207,57,a)
        pill(612,y+87,208,57,b)
        p.arrow(379,y+80,296,y+80,c,2,14)
        p.arrow(160,y+135,160,y+(229 if i<4 else 202),c,2,14)
        if i<4:
            p.box(29,y+161,262,40,result,size=22,color="#234C94")
    pill(24,1136,812,64,BOTTOM,23,26)
    return p.svg()


if __name__=="__main__":
    folder = Path(argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    for n, draw in enumerate((matrix, mono, groups, blue), 1):
        (folder / f"D{n:02}.svg").write_text(draw(), encoding="utf-8")
