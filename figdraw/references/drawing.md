# 可复现绘制

## 选工具

所有成图均从 Python 或 Origin 直接导出，不使用生成式图片或水印素材。曲线从实际数据绘制，二维机理和构造图以 Python 矢量图为主，三维装配与计算场读取真实几何、相机参数和求解器数据。照片仅从实际素材取图。图中文字和箭头另作矢量层。每次输出后执行[回读和验图](inspection.md)。

## Python

依赖 NumPy、Matplotlib、fontTools、Pillow 和 PyMuPDF，建议使用支持 `layout="constrained"` 及 `get_layout_engine` 的版本。定位本技能的 SKILL.md 所在目录，将其 scripts 目录加入 sys.path，或在工作副本中保留 scripts 与 assets 同级。不要依赖目录名，输出另放用户工作目录。仅运行样式演示可在技能根目录执行下列命令，把 OUTPUT 替换为绝对输出目录。

```sh
python -B scripts/figstyle.py --demo OUTPUT
python -B scripts/schematic.py --demo OUTPUT
```

第一条输出曲线对照、时程分面、分区柱、双图例与分数坐标、跨主题示例。第二条输出传热剖面及信号分析流程。演示命令仅输出可编辑 SVG。如果本机缺字体，预览模式允许用替代字度估算布局，文件仍指定 Times New Roman 和中文所需的 SimSun。正式成图必须用安装指定字体的设备检查。正式图另写读取真实资料的代码，不沿用演示的数值、模型名或示例字样。

### 通用曲线

以下函数接收现成的曲线字典，无须任何特定领域的列名。

```python
import matplotlib.pyplot as plt
from figstyle import MM, configure, compare, export

def draw(curves, labels, stem):
    # curves = {名称: (x 数组, y 数组)}，允许不同的采样点
    configure()
    fig, ax = plt.subplots(figsize=(89*MM, 69*MM), layout="constrained")
    compare(ax, curves, *labels, palette="series", kind="series",
            mapping={name: i for i, name in enumerate(curves)}, loc="best")
    export(fig, stem)
    plt.close(fig)
```

- 颜色和轴分开指定。palette 选色表及符号，kind 控制网格与坐标。常规 `series`，淡网格 `damage`，连续信号 `history` 或 `validation`，灰底红骨架 `envelope`，无网格 `plain`，频率对数轴 `spectrum`，横轴线性 `linear-frf`。只借 C20a 三色时用 `palette="spectrum", kind="plain"`，不要把零值坐标改成小正数。
- 单图用有序索引。批量任务先固定全稿映射，随后每张图复用同一字典。映射值是色表键名或从 0 起的整数。数字字符串 "1" 代表键名，整数 1 代表第二个样式。带语义的色表用其实际键或显式映射，如 `mapping={"Predicted":0, "Measured":1}` 配 `validation`。支持用任意对象名。
- 低层调用 `axes(ax, kind)` 后逐项 `line(ax, x, y, palette, key, label=name)`。密集曲线传 `dense=True` 去掉符号，或用 `markevery` 只减少标记。用 `legend(ax, loc, box=False, cols=2)` 调整图例。无对应样式时明确新增映射，不循环复用相同编码。
- `configure(compact=True, cjk=True)` 适合中文多联图。仅英文调用 configure()。缺所需字体会报错。可用 matplotlib.font_manager.fontManager.addfont 注册有使用权的字体文件，之后重新调用 configure。只在要求整体加粗时用 bold=True，局部加粗单独设置对应对象的 fontweight。导出前检查缺字提示并复看成图。
- `export(fig, stem)` 保存 PDF、SVG 和 600 dpi PNG，stem 不带扩展名。当中文使用 CFF 字体时，为兼容部分 PDF 阅读器，PDF 中含中文的标签会转为轮廓。SVG 保留文字，跨设备打开应有相应字体。超出边界会提示调整布局。位置重叠和图例遮挡仍要人工复看。提交重跑脚本时连同依赖的样式和数据说明一并交付，清除临时绝对路径。

### 组合模板

| 形式 | 用法 |
|---|---|
| 多行多列时程 | 先 `configure(compact=True)`。调用 `fig, axs = history_grid(cols, rows, data, baseline="Reference", ylabel="Temperature / °C", symmetric=False)`。每格为 `data[row, col] = {"Reference": (t1,y1), row: (t2,y2)}`。默认同一列共享轴域，允许每条曲线使用独立的递增横坐标，按需改 xlabel。两条线按基准、对照分色。多于两条线用 subplots 和 compare |
| 频率谱 | `spectrum(ax, f, series, ylabel="Spectral acceleration / g")` 接受 Hz 严格递增的正频率和以构型名为键的字典。构型为 BIS、BIS-TMDI、BIS-GTID 的任意子集。该函数不做量纲换算。自定义系列用 compare，使用对数轴前先核对范围 |
| 分组柱 | `grouped(ax, labels, values, palette="bars", split=("Group A","Group B"), names=names)`。values 的键为样式键或整数，names 映射为实际名称。split 需要两组等长的横轴分类，无分区则省略。digits 控制显示精度，None 关闭标值。另设纵轴名与图例 |
| 整篇统一 | 三种核岛构型在 spectrum、history_grid 中用 `style="paper"`，柱图用 `palette="paper"`。其他领域可使用固定名称到 series 索引的字典，或从 styles.json 取颜色绘制不同图型 |
| 分支、特征点、嵌图 | 分支各自调用 line。关键点用 scatter 单独绘制。局部可用 inset_axes 或另列分面。阈值、拟合、参数表、误差和标值由当前数据与任务定义生成 |
| 分区、堆积和三维 | 参照设计细则与索引取色，自行用 fill_between、多边形、bar 的 bottom 或三维坐标绘制。往返路径按已知边界组成多边形，避免将非单值曲线误当作单值函数 |

### 矢量示意图

`schematic.py` 的 page、box、leader、arrow、detail、dimension 以毫米为画布坐标，原点在左下角。先按连接关系和图幅确定位置，再补引线。下面示意三层板的线稿写法，尺寸由当前资料决定。

```python
from figstyle import configure, export
from schematic import page, box, leader, dimension
configure()
fig, ax = page(90, 47)
box(ax, 8, 29, 44, 4, fill="#C8C9CB")
box(ax, 8, 17, 44, 12, fill="#FFF1BB", hatch="//")
box(ax, 8, 13, 44, 4, fill="#C8C9CB")
leader(ax, "Face sheet", (48,31), (63,36))
leader(ax, "Core", (48,23), (63,23))
dimension(ax, (8,13), (52,13), -6, r"$L$")
export(fig, "output/section")
```

## Origin 原生导出

先把数据列、对象、单位、组列顺序和符号列成对应表。曲线用 XY 线图或线加符号，保持原采样顺序。柱图按分组或百分比堆积，必要时增加双层分类标签。按最终图宽设定图页、图层尺寸、轴刻度、线型和图例，再把样式保存为模板。多面板统一外框、间距和轴域。RGB 取 styles.json 的十六进制色，每两位依次为红、绿、蓝通道。Origin 的符号大小按实际印刷直径与线宽比微调，不直接照搬其他软件的数值。

支持原生环境时交付所要求的工程文件。无原生环境时提供数据表、对象与样式对应表、可复现绘图文件及简短迁移步骤，不把位图改后缀冒充可编辑工程。CAD 与仿真软件可提供输入资料，最终图页由 Origin 或 Python 输出。

## 标定和双图例

在完成字体设置后调用 `from calibrated import scale_bar, threshold, dual_legend, fraction_ticks`。具体用法如下。

- `x = fraction_ticks(ax, ["1/240", "1/120", "1/60"])` 返回横坐标。把 x 传给画线函数，切勿把字符串当成等间距坐标。真实数据的采样点可比标示刻度多。
- `threshold(ax, limit, lw=.7, zorder=1)` 传入原资料规定的限值。先给曲线、事件分别设置 label，传入对应句柄列表 `dual_legend(ax, curves, events, gap=4, frameon=True)`。不要重复添加常规图例。示例参见 figstyle.py 的 threshold-demo 部分。
- 用 imshow 默认坐标完成图像定位，确认等比例后调用 `scale_bar(ax, 10, "mm", units_per_x=0.2, uniform_scale=True, color="black")`。示例标尺占 50 像素。实际图片需提供自身标定值，修改 extent 后换算为每个横坐标单位的物理长度。

## 多条能量时程

从 figstyle 导入 energy_history。传入共享时间向量和按从上到下预期顺序排列的有名曲线，最多三条。每条代表原始纵坐标，脚本不归一化也不求累计值。若输入单位为焦耳，调用示例如下。

```python
from figstyle import energy_history
energy_history(ax, t, {"Input energy": input_j, "Structural dissipation": structure_j,
                       "Inerter dissipation": inerter_j}, ylabel="Energy / J")
```

若未确认可比性，用 `fill=False`。独立分母需另行说明。自动模式检测负值、顺序交叉和 NaN。原图为归一化能量，只有已完成并核实归一化的数据才沿用默认纵轴名。演示命令额外输出 energy-demo.svg。
