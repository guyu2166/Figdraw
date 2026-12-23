"""Generate D05–D08 and B21 with Python 3: python3 -B flow_extra.py DIR."""
from html import escape
from pathlib import Path
from sys import argv

NAVY, BLUE, PALE = "#073B79", "#09549E", "#DDEBFA"
FONT = "'Times New Roman',SimSun"


class Drawing:
    def __init__(self, w, h, title):
        self.nodes = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
                      f'<title>{escape(title)}</title>',
                      f'<g font-family="{FONT}" font-weight="400" text-anchor="middle" stroke-linejoin="round">']
        self.box(0, 0, w, h, edge="none")

    def box(self, x, y, w, h, fill="white", edge="black", r=0, dash="none", sw=2):
        self.nodes.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{edge}" stroke-width="{sw}" stroke-dasharray="{dash}"/>')

    def text(self, x, y, s, size=25, color="black", spacing=1.3):
        lines = s.split("\n")
        for k, t in enumerate(lines):
            base = y + size * (.345 + (k - (len(lines)-1)/2) * spacing)
            self.nodes.append(f'<text x="{x}" y="{base:g}" font-size="{size}" fill="{color}">{escape(t)}</text>')

    def path(self, d, color="black", sw=2, fill="none"):
        self.nodes.append(f'<path d="M{d}" stroke="{color}" stroke-width="{sw}" fill="{fill}"/>')

    def circle(self, x, y, r, fill="white"):
        self.nodes.append(f'<circle cx="{x}" cy="{y}" r="{r}" stroke="{NAVY}" stroke-width="3" fill="{fill}"/>')

    def arrow(self, *pts, color="black", sw=2, head=13):
        (x, y), (a, b) = pts[-2:]
        assert (a == x) ^ (b == y)
        dx, dy = (a>x)-(a<x), (b>y)-(b<y)
        u, v, t = a-head*dx, b-head*dy, head*.57
        self.path(" L".join(f"{X} {Y}" for X,Y in (*pts[:-1], (u,v))), color, sw)
        self.path(f"{a} {b} L{u+t*dy} {v-t*dx} L{u-t*dy} {v+t*dx} Z",color,1,color)

    def svg(self):
        return "\n".join(self.nodes + ["</g></svg>\n"])


def symbol(p, name, x, y, scale=1):
    """Small schematic symbols drawn about their centre."""
    p.nodes.append(f'<g transform="translate({x} {y}) scale({scale})">')
    def line(d, w=3, fill="none"):
        p.path(d, NAVY, w, fill)
    if name == "bath":
        line("-53 -9 V38 H53 V-9", 3, PALE)
        line("-53 -9 h106 M-42 5 h84 M-42 20 h84", 2)
        for x in (-23,23):
            p.box(x-7,-41,14,69,"white",NAVY,6,sw=3)
            line(f"{x} -30 V20",4)
    elif name == "points":
        line("-57 0 H57 M-57 -8 v16 M57 -8 v16")
        for j in range(7):
            p.circle(-45+j*15,0,5,NAVY if j%2==0 else "white")
        line("-45 -21 H45 M-45 21 H45",2)
    elif name == "table":
        p.box(-55,-37,110,74,PALE,NAVY,4,sw=3)
        p.box(-54,-36,108,17,BLUE,"none")
        line("-21 -37 V37 M20 -37 V37 M-55 -19 H55 M-55 0 H55 M-55 19 H55",2)
    elif name in ("fit","residual","test"):
        line("-56 -39 V35 H57")
        if name=="fit":
            line("-52 30 L52 -35",3)
            coords=[(-44,19),(-21,15),(5,-13),(22,-13),(44,-30)]
        elif name=="residual":
            line("-56 -2 H55",2)
            coords=[(-44,7),(-21,-13),(5,11),(22,-15),(44,-6)]
        else:
            line("-56 -28 H55 M-56 23 H55",2)
            coords=[(-44,11),(-21,-7),(5,6),(22,-17),(44,-6)]
        for x,y in coords:
            p.circle(x,y,4,PALE)
    elif name=="formula":
        p.box(-60,-30,120,60,PALE,NAVY,5)
        p.text(0,0,"T = aU + b",23,NAVY)
    elif name=="target":
        for r in [35,23,10]:
            p.circle(0,0,r,NAVY if r==10 else "white")
        line("-46 0 H-16 M16 0 H46 M0 -46 V-16 M0 16 V46")
    elif name=="compare":
        line("-50 34 H50")
        for j,h in enumerate((43,65,27,50)):
            p.box(-42+23*j,34-h,15,h,BLUE if j%2==0 else PALE,NAVY)
    elif name=="report":
        p.box(-35,-40,70,80,PALE,NAVY,4)
        line("-23 -22 H23 M-23 -7 H23 M-18 12 L-6 24 L18 3",4)
    p.nodes.append("</g>")


def stages():
    title = "温度传感器标定与性能验证"
    p = Drawing(1520,1040,title)
    p.box(14,15,99,1008,NAVY,"none",15)
    p.text(63,519,"\n".join(title),42,"white",1.56)
    for y,h,s in [(15,392,"试验与数据采集"),(423,292,"模型标定"),(731,292,"独立验证")]:
        p.box(130,y,80,h,BLUE,"none",12)
        p.text(170,y+h/2,"\n".join(s),33,"white",1.4)
        p.box(228,y,1103,h,"white",BLUE,14,"12 7",2.6)
    def card(x,y,w,h,title,icon,desc):
        p.box(x,y,w,h,"white",NAVY,9)
        p.box(x+19,y+13,w-38,46,NAVY,"none",9)
        p.text(x+w/2,y+36,title,29,"white")
        if h < 200:
            symbol(p,icon,x+87,y+(h+58)/2,.80 if icon=="table" else .90)
            p.text(x+w/2+70,y+(h+58)/2,desc,23)
        else:
            symbol(p,icon,x+w/2,y+114)
            p.text(x+w/2,y+201,desc,23)
    card(254,40,509,154,"划分试验温度点","points","按工作温区选取标定点\n另设独立验证点")
    card(795,40,510,154,"布置测温设备","bath","将传感器与标准温度计\n置于同一恒温槽内")
    card(403,244,752,140,"同步采集数据","table","温度稳定后记录参考温度与输出电压\n各温度点重复采集并分组保存")
    for x,a in [(508,738),(1050,820)]:
        p.arrow((x,194),(x,217),(a,217),(a,244),color=BLUE,sw=7,head=18)
    rows = [
        [("拟合标定曲线","fit","用标定点数据\n拟合温度与电压的关系"),
         ("检查拟合残差","residual","检查不同温度下\n残差的大小和分布"),
         ("确定换算公式","formula","以电压 U 换算温度 T\n保存系数 a 和 b")],
        [("换算验证点温度","target","将验证点输出电压\n代入换算公式"),
         ("计算测温误差","compare","逐次计算换算温度\n与参考温度之差"),
         ("评定测温性能","test","比较最大绝对误差\n与允许误差限值")]]
    for i,row in enumerate(rows):
        y=445+i*308
        for j,item in enumerate(row):
            x=251+366*j
            card(x,y,325,248,*item)
            if j<2:
                p.arrow((x+325,y+124),(x+366,y+124),color=BLUE,sw=13,head=22)
    p.box(1380,15,125,1008,"white",NAVY,15)
    p.arrow((1331,519),(1380,519),color=BLUE,sw=18,head=27)
    for j,(icon,s) in enumerate([("target","试验数据"),("compare","标定模型"),("report","验证报告")]):
        y=15+336*j
        symbol(p,icon,1442,y+66,.85)
        p.text(1442,y+209,"\n".join(s),36,NAVY,1.32)
        if j<2:
            p.path(f"1404 {y+336} h77",NAVY,3)
    return p.svg()


def algorithm():
    p=Drawing(1050,1240,"温度传感器标定与逐点验证算法")
    def block(x,y,w,s,r=0):
        p.box(x-w/2,y-32,w,64,r=r)
        p.text(x,y,s,25)
    def branch(x,y,s):
        p.path(f"{x} {y-61} l175 61 -175 61 -175 -61 Z")
        p.text(x,y,s,24)
    def down(x,y,end,label=""):
        p.arrow((x,y),(x,end))
        if label:
            p.text(x-25,(y+end)/2,label,23)
    a,b=199,610
    block(a,48,192,"开始",32)
    down(a,80,116)
    block(a,148,346,"读取标定点数据")
    down(a,180,216)
    block(a,248,346,"拟合并保存换算公式")
    down(a,280,327)
    branch(a,388,"需要验证？")
    p.arrow((a+175,388),(b-161,388))
    p.text(410,365,"是",23)
    down(a,449,1152)
    p.text(a-25,480,"否",23)
    block(b,388,322,"读取首个验证点的数据")
    down(b,420,465)
    block(b,497,300,"选取该点首条记录")
    down(b,529,574)
    block(b,606,340,"换算温度并计算测温误差")
    down(b,638,679)
    branch(b,740,"有未处理记录？")
    down(b,801,848,"否")
    block(b,880,366,"记录该点的最大绝对误差")
    down(b,912,953)
    branch(b,1014,"还有验证点？")
    down(b,1075,1128,"否")
    p.box(414,1128,392,96)
    p.text(b,1176,"比较各点最大绝对误差与限值\n保存验证结果",25)
    p.arrow((414,1184),(a+96,1184))
    block(a,1184,192,"结束",32)
    p.arrow((785,740),(859,740),(859,666))
    p.text(818,717,"是",23)
    p.box(806,552,106,114)
    p.text(859,609,"选取\n下一条\n记录",22)
    p.arrow((806,606),(780,606))
    p.arrow((785,1014),(975,1014),(975,912))
    p.text(820,991,"是",23)
    p.box(925,754,100,158)
    p.text(975,833,"读取\n下一个\n验证点\n的数据",22)
    p.arrow((975,754),(975,497),(760,497))
    return p.svg()


def evolution():
    p=Drawing(1740,424,"传感器温度换算方案对比")
    navy, green, edge="#10377F","#537F32","#316A9C"
    def node(x,y,w,h,s,color=navy):
        p.box(x,y,w,h,color,edge,17)
        p.text(x+w/2,y+h/2,s,31,"white")
    for x,y,w,h in [(268,46,256,332),(604,46,268,332),(952,46,282,332),(1314,16,410,392)]:
        p.box(x,y,w,h,"white",edge,15,"9 5",3)
    node(10,150,211,124,"温度传感器\n标定需求")
    for j,t in enumerate(["工作温区","允许误差","重复次数"]):
        node(284,62+106*j,224,88,t)
    for x,w,t,u,n in [(620,236,"线性拟合","残差分析","检查残差随温度\n变化的趋势"),
                      (968,250,"全温区拟合","分段线性拟合","对同一组标定数据\n分别拟合两种模型")]:
        node(x,62,w,88,t)
        node(x,168,w,88,u)
        p.text(x+w/2,316,n,26)
    for j,(a,b) in enumerate([("独立\n验证","同组\n验证点"),("误差\n评定","最大绝对\n误差"),("方案\n选择","误差限值\n与复杂度")]):
        node(1332,34+j*124,172,108,a)
        node(1520,34+j*124,186,108,b,navy if j==0 else green)
    for a,b in [(221,278),(529,615),(877,963),(1239,1325)]:
        p.arrow((a,212),(b,212),color=navy,sw=22,head=33)
    return p.svg()


def modules():
    """Sensor calibration. Read across, down, back across, and down again."""
    p=Drawing(1250,1200,"温度传感器标定模型的训练、评估与应用")
    def panel(x,y,w,h,title,bg):
        p.box(x,y,w,h,bg,"#252525",21,"8 5",1.8)
        p.text(x+w/2,y+34,title,29)
    def icon(x,y,name,label):
        symbol(p,name,x,y,1.12)
        p.text(x,y+78,label,24)
    def link(a,b):
        p.arrow(a,b,sw=5,head=15)
    def step(x,y,rotation,c):
        p.nodes.append(f'<g transform="translate({x} {y}) rotate({rotation})">')
        p.path("-47 -20 H17 V-39 L53 0 L17 39 V20 H-47 Z","#272727",2,c)
        p.nodes.append("</g>")
    for y,h,c,s in [(14,415,"#00728D","步骤一  构建标定与验证数据集"),
                    (455,395,"#758333","步骤二  训练与评估测温模型")]:
        p.box(14,y,1222,h,"white",c,2,"23 12",3)
        p.text(625,y+30,s,33)
    panel(27,71,580,344,"同步采集温度与电压","#EEEFDB")
    panel(643,71,580,344,"数据预处理与分组","#EFEFEF")
    for y,first,t,cap in [(172,"bath","恒温槽","标准温度计"),(317,"points","温度点","待标定传感器")]:
        symbol(p,first,115,y,.90)
        p.text(115,y+60,t,22)
        p.text(199,y,"+",48,"#8371A0")
        p.box(234,y-41,166,82,"#F9F9F9")
        p.text(317,y,cap,22)
        link((404,y),(452,y))
        p.text(515,y,"参考\n温度" if first=="bath" else "输出\n电压",24)
    for x,txt,pic,desc in [(809,"按时间配对","table","剔除缺失记录"),(1076,"按温度点分组","points","划分训练集与验证集")]:
        p.box(x-116,145,232,59,"#EEEFDB")
        p.text(x,174,txt)
        link((x,205),(x,236))
        icon(x,288,pic,desc)
    panel(27,516,580,320,"独立验证与误差评估","#EEE7F2")
    panel(643,516,580,320,"训练温度换算模型","#FFF1CD")
    icon(165,661,"test","验证点测温误差")
    icon(434,661,"compare","最大绝对误差")
    link((257,661),(342,661))
    p.text(317,790,"将最大绝对误差与允许误差限值比较",23)
    for x,pic,desc in [(763,"table","训练集"),(937,"fit","线性拟合"),(1111,"formula","换算公式")]:
        icon(x,661,pic,desc)
    link((835,661),(860,661))
    link((1009,661),(1037,661))
    p.text(933,790,"由电压 U 和参考温度 T 确定系数 a 和 b",23)
    panel(14,877,1222,307,"步骤三  将通过验证的模型用于现场测温","#FDEBDC")
    for i,(pic,s) in enumerate([("bath","布置传感器"),("table","采集现场电压"),
                                ("formula","换算温度"),("report","保存温度记录")]):
        x=172+i*302
        icon(x,1038,pic,s)
        if i<3:
            link((x+92,1038),(x+210,1038))
    step(625,260,0,"#DFE0B9")
    step(1095,462,90,"#FBE0A0")
    step(625,663,180,"#EDDFE6")
    step(166,884,90,"#F3DCCF")
    return p.svg()


def combinations():
    """All values in adjacent rows are connected, without arrowheads."""
    p=Drawing(1120,744,"温度传感器试验参数组合")
    rows=[
        ("",["温度传感器试验"]),
        ("传感器编号",["A","B","C"]),
        ("恒温槽设定值",["10 °C","20 °C","30 °C","40 °C"]),
        ("采样频率",["5 Hz","10 Hz"]),
        ("记录时长",["60 s","120 s"]),
        ("滤波窗口时长",["1 s","2 s"]),
        ("重复次数",["3","5"])]
    previous=[]
    for j,(label,values) in enumerate(rows):
        y=49+107*j
        centers=[445+227*(i-(len(values)-1)/2) for i in range(len(values))]
        for a in previous:
            for b in centers:
                p.path(f"{a} {y-76} L{b} {y-31}","#787878",1.15)
        for x,s in zip(centers,values):
            w=270 if j==0 else 158
            p.box(x-w/2,y-31,w,62,"white","#818181",sw=1.25)
            p.text(x,y,s,29)
        if label:
            p.box(890,y-36,211,72,"#D9D9D9","#777777",sw=1.4)
            p.text(995.5,y,label,26)
        previous=centers
    return p.svg()


if __name__=="__main__":
    out=Path(argv[1])
    out.mkdir(parents=True,exist_ok=True)
    for n,fn in enumerate((stages,algorithm,evolution,modules),5):
        (out/f"D{n:02}.svg").write_text(fn(),encoding="utf-8")
    (out/"B21.svg").write_text(combinations(),encoding="utf-8")
