# Figdraw

Figdraw 是面向不同学科的科研绘图技能，采用传统科技论文常用的线型、配色和版式。可用于绘制曲线、散点与拟合图、分组柱图、剖面与装配示意图，也可用于编排多幅子图和研究技术路线。

[风格索引](figdraw/references/atlas.tsv)收录 **13 类、65 份**绘图参考，按编号列出图型、代表色、标注方法和跨学科用法。[样式参数](figdraw/assets/styles.json)提供 **18 套**配色、线型、点形与填充设置。仓库不发布参考原图。以下示例均由仓库脚本自行绘制，数据仅供演示。

所有图型的英文与数字使用 Times New Roman，中文使用宋体 SimSun，按要求加粗。字号比例、图例间距、虚实和图像标定见[排版与比例尺](figdraw/references/geometry.md)。正式输出前须在本机安装所需字体。仓库不分发字体文件。演示 SVG 声明目标字体，缺字时浏览器可能替换显示。

## 示例

**收敛曲线与温度时程**　离散数据用点形和颜色区分，连续信号用线型和颜色区分。

![三种方法的归一化误差随迭代次数的变化，以及两种模型的温度时程](examples/transfer-demo.svg)

**传热剖面与局部放大**　主图标示传热方向，局部图展开界面构造。

![多层板的传热方向与界面构造](examples/section-demo.svg)

**双图例与分数坐标**　左图分别标注模型与事件，右图按比值定位横轴刻度。两图的虚线均表示示例中的参考值。

![模型对比、特征点与分数横轴](examples/threshold-demo.svg)

更多示例有[多联时程](examples/history-demo.svg)、[分组柱图](examples/bars-demo.svg)、[信号分析流程](examples/flow-demo.svg)和[四种曲线](examples/style-demo.svg)。

### 四种流程图版式

以下四图采用同一项温度传感器标定任务。点击编号可查看 示例 SVG。

| 编号 | 版式 | 适用场景 |
| --- | --- | --- |
| [D01](examples/D01.svg) | 专业版 · 分阶段矩阵 | 按阶段对照研究任务、方法依据和预期产出 |
| [D02](examples/D02.svg) | 简洁版 · 黑白分支 | 在正文中交代主流程、并行输入与分支结果，适合黑白印刷 |
| [D03](examples/D03.svg) | 普通版 · 青紫分组 | 沿主线展开多组方法、参数或指标 |
| [D04](examples/D04.svg) | 普通版 · 蓝色双栏 | 竖版展示研究阶段及各阶段的子任务 |

| D01 | D02 | D03 | D04 |
| --- | --- | --- | --- |
| [![分阶段矩阵](examples/D01.svg)](examples/D01.svg) | [![黑白分支](examples/D02.svg)](examples/D02.svg) | [![青紫分组](examples/D03.svg)](examples/D03.svg) | [![蓝色双栏](examples/D04.svg)](examples/D04.svg) |

## 作为技能使用

将整个 `figdraw/` 目录复制到所用工具的技能目录，保留 [SKILL.md](figdraw/SKILL.md)、`references/`、`scripts/` 和 `assets/` 的相对位置。可直接说明图中要比较的对象，也可指定参考编号。

> 用 figdraw 绘制附件中的三组温度时程。按 C12 排列子图，沿用 A15 的灰、红、蓝配色。三组共用时间轴，保留缺测区间，导出 SVG 和 PDF。

> 用 figdraw 将提纲整理成 D02 黑白流程图。将两种测量方法并列，汇合后与参考值比较，保留可编辑文字。

具体选图与排版方法见[设计细则](figdraw/references/design.md)和[流程图说明](figdraw/references/flowcharts.md)。

## 独立运行 Python 脚本

在仓库根目录执行以下命令，建议使用独立的 Python 虚拟环境。

```sh
python -m pip install -r requirements.txt
python figdraw/scripts/figstyle.py --demo output
python figdraw/scripts/schematic.py --demo output
python figdraw/scripts/flowplates.py output
```

三个脚本分别生成数据图、剖面与信号分析示意图，以及 D01 至 D04 四份可编辑的 SVG 流程图。演示仅输出可编辑 SVG，结果保存在 `output/`。

### 最小曲线示例

在仓库根目录运行以下代码，绘制两组示例数据并导出 `output/decay.pdf`、`output/decay.svg` 和 600 dpi 的 `output/decay.png`。

```python
import sys
import numpy as np
import matplotlib.pyplot as plt

sys.path.insert(0, "figdraw/scripts")
from figstyle import MM, configure, compare, export

configure()
t = np.arange(11)
curves = {"A": (t, np.exp(-t / 3)), "B": (t, np.exp(-t / 5))}
fig, ax = plt.subplots(figsize=(89 * MM, 69 * MM), layout="constrained")
compare(ax, curves, "Time / s", "Normalized response")
export(fig, "output/decay")
plt.close(fig)
```

替换 `curves` 中各组的横纵坐标即可绘制自己的数据。各组可使用不同的采样点。中文标注用 `configure(cjk=True)`，并确认本机有宋体 SimSun 和 Times New Roman。更多用法见[绘制方法](figdraw/references/drawing.md)。
