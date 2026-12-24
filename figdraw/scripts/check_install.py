"""Offline smoke test. Run with Python 3.10+ from any working directory."""
import argparse
import json
import sys
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def check():
    from select_style import choose, atlas
    entries = atlas()
    if len(entries) < 88 or not {"E13", "D05", "D06", "D07"} <= entries.keys():
        raise RuntimeError("Incomplete style index")
    cases = [
        ("Compare velocity histories at two excitation levels", "C12"),
        ("两档输入强度的位移时程", "C12"),
        ("Compare acceleration histories at one intensity", "C05b"),
        ("各阶频率误差逐格读取", "F07"),
        ("各阶频率误差的柱状图", "A14"),
        ("第2至9阶误差随阶次的变化", "A15"),
        ("误差随试算参数扫描的变化，用残差表示", "A15"),
        ("Depth section of relocated hypocenters", "B10"),
        ("震源深度剖面", "B10"),
        ("震源深度直方图", "E15"),
        ("混凝土梁截面配筋剖面", "A01"),
        ("输入能量与两项耗能随时间变化", "E13"),
        ("分阶段图文技术路线，附模型小图和方法", "D05"),
        ("算法流程，未收敛返回迭代", "D06"),
        ("横向展示需求、方案和改进的演进路线", "D07"),
        ("训练误差的迭代收敛曲线", "A15"),
        ("三条楼面反应谱", "C20a"),
        ("实测与仿真的磁滞回线", "E10"),
        ("两种算法的训练曲线，标记调参事件", "E11"),
        ("六只温度探头的连续记录", "E07"),
        ("三个工况的加速度时程，按多工况分面", "C12"),
        ("Flowchart for a solver with a convergence test and a return to the previous step if it fails", "D06"),
        ("Plot total energy and two components versus time", "E13"),
        ("Show dissipated energy as the shaded area enclosed by the hysteresis loop", "A25"),
        ("Plot a 100% stacked bar chart of annual electricity consumption by sector", "A27b"),
        ("按 A15 号传感器记录的波形和预测波形画对比曲线", "C05b"),
        ("按 C12 排版展示连续记录", "C12"),
        ("层状涂层材料分层剖切", "E01"),
        ("比较各工序的节能率", "A14"),
        ("绘制反应谱计算流程图", "D02"),
        ("数据构建、模型训练评估和工程应用技术路线图", "D08"),
        ("框架层数和层高的参数组合图", "B21"),
        ("100 条反应谱和均值谱", "E14"),
        ("三种指标的频数分布直方图", "E15"),
        ("标出地震时程的补零和截窗区间","F01"),
        ("多输入特征融合网络","F02"),
        ("卷积编码器下采样细节","F03"),
        ("静态特征分支的上采样","F04"),
        ("分组比较四个评价指标的箱线图","F05"),
        ("预测和真实波形、局部放大和反应谱","F06"),
        ("各楼层预测误差热图","F07"),
        ("楼层监测点与标高","F08"),
        ("PI-LSTM 网络与方程损失","F09"),
        ("质量弹簧阻尼器动力简图","F10"),
        ("隔震力学简图与局部本构","F11"),
        ("试验照片标注和箭头","F12"),
        ("模拟退火优化算法流程图，包含降温和收敛判断","D09"),
        ("多工况主应变沿高度分布并标出开裂限值","F13"),
        ("流体惯容力学机理图和等效模型","F14"),
    ]
    multi = choose("Six panels of energy time histories for two systems under different records", series=2, panels=6)
    if (multi["primary"], multi["secondary"]) != ("C12", "E13"):
        raise RuntimeError("Incorrect multi-panel layout")
    for prompt, expected in cases:
        actual = choose(prompt)["primary"]
        if actual != expected:
            raise RuntimeError(f"Selection expected {expected}, got {actual}")
    print(f"OK: {len(entries)} references, {len(cases)+1} selection checks.")


def render(folder):
    import matplotlib as mpl
    mpl.use("Agg")
    from matplotlib import font_manager as fm
    from flow_extra import algorithm, stages, evolution
    from optimization import annealing
    from inerter import inerter
    from export_check import main as read_back
    import fitz
    from PIL import Image
    if not hasattr(fitz,"open"):
        raise RuntimeError("Install PyMuPDF, not the unrelated package named fitz.")
    from figstyle import energy_demo, STYLES
    import fontTools
    print(f"OK: Matplotlib {mpl.__version__}, fontTools {fontTools.__version__}, {len(STYLES)} palettes.")
    for i, draw in enumerate((stages, algorithm, evolution), 5):
        (folder / f"D0{i}.svg").write_text(draw(), encoding="utf-8")
    energy_demo(folder)
    for name,draw in (("D09",annealing),("F14",inerter)):
        (folder/f"{name}.svg").write_text(draw(),encoding="utf-8")
    for name in ("D05", "D06", "D07", "D09", "F14", "energy-demo"):
        path = folder / (name+".svg")
        svg = ET.parse(path).getroot()
        if not svg.tag.endswith("}svg") or not svg.findall(".//{*}text"):
            raise RuntimeError("Invalid SVG: " + name)
        contents = path.read_text(encoding="utf-8")
        if "Times New Roman" not in contents or (name.startswith("D") and "SimSun" not in contents):
            raise RuntimeError("Missing font declaration: " + name)
    if read_back(["--engine","Python","--out",str(folder/"review"),"--preview","--",
                  *map(str,sorted(folder.glob("*.svg")))]):
        raise RuntimeError("Review export check failures")
    print(f"OK: 6 editable SVG previews read back in {folder}")
    found = {f.name for f in fm.fontManager.ttflist}
    missing = [s for s in ("Times New Roman","SimSun") if s not in found]
    if missing:
        print("FONT CHECK: missing " + ", ".join(missing) + ". Only use layout previews for affected text.")
    else:
        print("FONT CHECK: both families detected. Check glyphs before publication.")


if __name__ == "__main__":
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--version", action="version", version=f"Figdraw {version}")
    cli.add_argument("--output", type=Path, help="Parent directory for a new preview folder")
    cli.add_argument("--selection-only", action="store_true", help="No plotting dependencies needed")
    args=cli.parse_args()
    print(f"Figdraw {version}")
    check()
    if not args.selection_only:
        if args.output:
            args.output.mkdir(parents=True,exist_ok=True)
        folder=Path(tempfile.mkdtemp(prefix="figdraw-check-",dir=args.output))
        try:
            render(folder)
        except ImportError as err:
            sys.exit(f"{err}. Install dependencies from {ROOT / 'requirements.txt'} in this Python environment.")
