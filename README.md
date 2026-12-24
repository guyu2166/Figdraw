# Figdraw 2.6.8

用一句话说明要比较的对象、要呈现的关系或要标注的部件。Figdraw 会读取数据、草图和交付要求，自动选择画法与版式。也可以指定样图编号，或只指定线型、颜色、版式中的一项。

[风格索引](figdraw/references/atlas.tsv)收录 **16 类、88 份参考**。[样式参数](figdraw/assets/styles.json)包含 **19 套配色与线型**。仓库提供 **9 种流程图版式、34 幅可编辑 SVG 示例**。示例由 Python 绘制，数据和参数仅作演示。参考原图、试验照片与商业字体未随仓库发布。

## 2.6.8 更新内容

- 首绘前先从数据中找出主要差异、比较条件和例外，再决定标注内容和图例位置。见[首绘前的判断](figdraw/references/purpose.md)。
- 导出前检查曲线和标注的冲突。导出后复核 PDF 内密集短线段穿字、字号与字体。
- 盲测只评价首个成功导出的版本。读者先独立概括发现，再回答预设问题。见[独立读图评分](figdraw/references/first-read.md)。

## Windows 和 macOS 安装或更新

把下段文字发给本机 Codex。再次执行可检查更新。用户级目录及加载方式见 [Codex 官方说明](https://developers.openai.com/codex/skills/)。

```text
请为当前用户安装或更新 Figdraw，来源为 https://github.com/guyu2166/Figdraw/tree/main/figdraw 。自动识别 Windows 或 macOS，读取 main 最新版本并记录提交号及 figdraw/VERSION 中的版本号。先查同名技能，已有版本先备份到技能扫描目录外，保留本地修改，避免重复安装。将仓库的 figdraw 子目录整体安装到用户级 ~/.agents/skills/figdraw，~ 按当前用户主目录解析，确认 SKILL.md 在该目录根层。使用独立的 Python 3.10+ 虚拟环境，按安装目录内的 requirements.txt 安装依赖。在临时目录运行安装目录下的 scripts/check_install.py，打开生成的示例和验图报告，核对自动选图、Times New Roman 和宋体 SimSun。若缺字体，只报告缺项并保留排版预览。告诉我安装路径、Python 路径、安装版本、提交号和检查结果。
```

如果安装后没有显示，可重启 Codex。安装目录内的脚本可跨平台运行。正式出图前在本机核对 Times New Roman 和宋体 SimSun。若只需英文图，需核对 Times New Roman。没有可用的 Origin 时使用 Python。

## 使用示例

> $figdraw 用附件比较三个工况的实测与预测时程，标出局部放大区间，右侧放给定的反应谱。导出双栏 PDF 和可编辑图。

> $figdraw 画出流体惯容器的构造和两端等效模型，依据我给出的连接关系标注位移正方向。

> $figdraw 把下面的优化方法画成流程图。核对接受判据、降温回路和终止条件。

> $figdraw 在这四张原始照片上标出装配过程。避开测点和读数，标清台面与连接件。

[自动选图](figdraw/references/selection.md)先判断表达目的，再根据数据、物理连接和版面确定样式。[选图脚本](figdraw/scripts/select_style.py)可离线生成候选。它只读任务描述和传入参数。使用时还需核对原始资料。

## 出图与复核

- 仅用 Python 或 Origin 直接导出。保留 Python 源文件或 Origin 工程。所有图型，包括流程图、神经网络、力学示意和照片标注，均不采用 AI 生图、补绘或带水印的截图。
- 英文和数字用 Times New Roman，中文用宋体 SimSun，默认常规字重，按要求加粗。每组子图号及短标题置于对应图的正下方，排在横轴标题之后，同排基线对齐。见[字体、图例与比例尺](figdraw/references/geometry.md)。
- 导出前查画布，导出后回读实际文件并逐幅打开。对照数据、参考和最终版面检查单位、峰值、颜色、线型、标注、遮挡、字体与水印。常规交付修正后重新导出并验图。首绘盲测只记录发现的问题，保留首次输出。详见[验图步骤](figdraw/references/inspection.md)。
- [画布检查](figdraw/scripts/layout_check.py)提供几何警告。[文件检查](figdraw/scripts/export_check.py)支持 SVG、PDF、PNG 与 TIFF。报告记录声明的导出软件，无法仅凭图像证明来源或识别所有水印。位图字体须回查源图。示例 SVG 可用于检查布局，屏幕显示取决于本机字体。

## 图例

**沿高度分布与限值**　相同的记录始终使用相同颜色和点形，实虚线区分方向。四个子图标题分别位于横轴正下方。

![沿高度分布](examples/F13.svg)

**装置与等效模型**　左右两图中的端点编号、位移正方向一致。该例的惯容、黏滞阻尼和摩擦共用一对端点。

![流体惯容器](examples/F14.svg)

**能量时程**　核对共同分母和曲线顺序后使用曲线间填色。纵坐标仍为各条曲线自身的值。

![能量时程](examples/energy-demo.svg)

**分阶段研究路线**　按数据准备、方法和验证三行展开。

![分阶段研究路线](examples/D05.svg)

### 流程图与技术路线

| 编号 | 版式 | 适用场景 |
| --- | --- | --- |
| [D01](examples/D01.svg) | 专业版 · 分阶段矩阵 | 按阶段对照研究任务、方法依据和预期产出 |
| [D02](examples/D02.svg) | 简洁版 · 黑白分支 | 在正文中交代主流程、并行输入与分支结果，适合黑白印刷 |
| [D03](examples/D03.svg) | 普通版 · 青紫分组 | 沿主线展开多组方法、参数或指标 |
| [D04](examples/D04.svg) | 普通版 · 蓝色双栏 | 竖版展示研究阶段及各阶段的子任务 |
| [D05](examples/D05.svg) | 分阶段图文技术路线 | 阶段多且要同时解释模型、方法、验证和目标时，按阶段分行，卡片内图文对应。左侧标阶段，右侧汇总有依据的目标，只有真实依赖才连箭头。 |
| [D06](examples/D06.svg) | 双列判断与迭代回路 | 含条件、重试、收敛或逐级更新的算法先列有向边。分清内外循环的返回点及退出条件。以白底保证黑线可读。步骤、分支和终止逻辑按当前算法确定。 |
| [D07](examples/D07.svg) | 横向蓝绿方案演进图 | 适合从需求、指标、已有方案到改进方案和成果的推演。一个虚框代表一阶段，组间才画粗箭头，绿色只强调选定要点。窄版分行，保留逻辑顺序。 |
| [D08](examples/D08.svg) | 分步骤的数据、训练与应用图 | 按真实数据流串联建库、训练、验证和应用。跨行箭头标方向，按可读性决定是否折返。 |
| [D09](examples/D09.svg) | 彩色判断与双层优化回路 | 沿主线排布判断。内循环回到候选生成，外循环在更新控制变量后进入下一轮。按实际算法区分当前解、候选解与历史最优解。 |

### 其他新增示例

| 编号 | 主题与示例 | 选用依据 |
| --- | --- | --- |
| B21 | [参数分层与组合关系](examples/B21.svg) | 有约束时只画允许连接，多因素联合限制用组合表补充。无依据时不得假设所有排列均有效。 |
| E13 | [能量时程与曲线间分层填色](examples/energy-demo.svg) | 比较总量和分量随时间的变化。按真实纵坐标画各线，只有同标度、非负且上下界有序时才在曲线间填色。交叉时改为纯折线，缺测处留空，不能从色带宽度推断分量值。 |
| E14 | [多记录反应谱和均值谱](examples/ensemble-demo.svg) | 先统一横轴和单位，明确代表曲线统计定义。只在数据严格为正时使用双对数。 |
| E15 | [多联频数直方图](examples/hist-demo.svg) | 频数与密度须区分，分箱范围覆盖全部样本。同一变量跨组尽量共用箱边界，数量级就近标注。 |
| F01 | [以峰值为中心的信号截窗](examples/window-demo.svg) | 只有明确处理参数时才截窗补零，说明峰值定义和时间起点。样图时长不可直接当作新数据的处理参数。 |
| F02 | [多输入网络与特征融合](examples/F02.svg) | 先画计算图，再排多分支。用箭头编码操作，核对融合轴、维数和输入输出采样长度。 |
| F03 | [卷积编码器局部展开](examples/F03.svg) | 只标真实操作、核宽、步长和填充。按约定标明长度与通道顺序。 |
| F04 | [静态特征与上采样分支](examples/F04.svg) | 重排前后核对元素总数。按真实定义标上采样率及卷积输出尺寸。 |
| F05 | [多指标箱线图与均值](examples/box-demo.svg) | 原始样本计算分位数，说明箱须和异常值规则。组别无序时可取消均值连线。编号在各面板下方。 |
| F06 | [时程、局部放大与傅里叶幅值谱](examples/compare-demo.svg) | 每案例三块共用一个下置组号。说明所示谱的种类和计算区间，频谱与反应谱不能混用。 |
| F07 | [多指标不规则矩阵热图](examples/heat-demo.svg) | 同一指标比较时统一色域。不同量纲分别设色条。遮罩不适用区域，不将缺测补为零。 |
| F08 | [楼层与传感器位置简图](examples/F08.svg) | 按实际量程和标高对齐楼板与文字。传感器点和测量方向分别编码，不猜测未提供的测点。 |
| F09 | [物理约束时序网络与损失反馈](examples/F09.svg) | 逐条核对状态递推、导数对象和损失来源，区分自动微分与离散差分。不要擅加方程、边界或权重。 |
| F10 | [集中质量与动力子系统](examples/F10.svg) | 先列元件两端及自由度，分别检查支承、并串联和方向。明确绝对量或相对量。分区标签区别于下置子图编号。 |
| F11 | [动力模型与局部元件关系](examples/F11.svg) | 主图保留拓扑，局部放大与主图元件一一对应。仅有真实本构定义时画响应关系。 |
| F12 | [试验步骤拼图与实拍标注（占位示例）](examples/F12.svg) | 先找无遮挡区，复杂背景用浅底标注，提高对比。箭头尖端落在可辨部件，实拍和示意统一标记。步骤角签和下置子图号分开。 |
| F13 | [多工况沿高分布与限值](examples/F13.svg) | 沿真实高度连点，对照面板统一量程、编码与图例。限值须有依据并与横轴同单位，峰值从数据提取。子图号与工况置于各自横轴下方。 |
| F14 | [流体惯容器构造与等效力学模型](examples/F14.svg) | 先核对端点与正方向，再按给定模型连接元件。该例把惯容、黏滞阻尼和摩擦并联，三者承受相同的端间运动。其他装置以实际拓扑为准。 |

另见[时程组图](examples/history-demo.svg)、[分区柱图](examples/bars-demo.svg)、[双图例与分数坐标](examples/threshold-demo.svg)、[收敛与温度](examples/transfer-demo.svg)、[传热剖面](examples/section-demo.svg)、[信号分析流程](examples/flow-demo.svg)及[四类曲线](examples/style-demo.svg)。绘图方法见[设计细则](figdraw/references/design.md)、[流程图](figdraw/references/flowcharts.md)与[专题绘制](figdraw/references/specialized.md)。

## 独立运行 Python 脚本

在仓库根目录使用 Python 3.10 或更高版本的独立虚拟环境。单独复制技能时可改在 figdraw 目录下运行，命令中省略脚本前的 figdraw/。

```sh
python -m pip install -r requirements.txt
python -B figdraw/scripts/check_install.py --version
python -B figdraw/scripts/check_install.py --output output
python -B figdraw/scripts/select_style.py "实测和预测波形、局部放大与反应谱"
python -B figdraw/scripts/profiles.py output
python -B figdraw/scripts/export_check.py output/F13.svg --engine Python --out review --preview
```

安装自检包含 50 项选择测试、字体检测、6 幅 SVG 的生成和回读。仅测选图可使用 `--selection-only`。演示排版模式不作为正式出图。正式运行 figstyle.export 会检查 Matplotlib 画布，并将支持格式的检查报告写入图名加 `-review` 的同级文件夹。Origin 导出后单独运行 export_check.py，去掉 `--preview` 并将来源改成 `--engine Origin`。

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
