# 典型图的绘制与复核

先按任务读取下列对应项。所有编号是内部索引，用户无需指定。正式图使用本次数据、真实构造及图中文字，示例中的数值仅用于版式演示。交付统一执行[导出与验图](inspection.md)。

## 时程与频谱

- 能量随时间变化可用 [figstyle.py](../scripts/figstyle.py) 的 energy_history。黑实线标总量，蓝虚线与红点划线区分两类耗能。核对分母和量纲后才做归一化。只有曲线的相对次序和物理含义允许时才填色，避免把累计量再次堆叠。
- E14 用 [distributions.py](../scripts/distributions.py) 的 spectra_ensemble。每行一条谱，共享严格递增的正周期。默认以各周期算术均值为代表谱。需要中位谱、包络谱或目标谱时传入已核实的代表谱并修改图例。对数轴不接受零值或负值，不得任意抬高零值。
- F01 用 [signals.py](../scripts/signals.py) 的 window_history 标出绝对峰值、保留范围、补零与舍弃段。核查记录起点、采样间隔与窗口宽度，区分标注和实际重采样。
- F06 用 compare_signals 同时画全时程、局部波形及相应频谱。每个案例下方只放一个编号。可输入一、二或四组数据。默认右侧为局部窗的单边傅里叶幅值谱。用户要反应谱时传入已按指定阻尼比和时间段计算的 response_spectra，横轴为周期。不得用傅里叶幅值谱代替楼面反应谱。下例中 t 和 T 用 s，加速度用 m/s²。

```python
from signals import compare_signals
cases = {"Case 1": (t, observed, predicted, (start, stop))}
spectra = {"Case 1": (T, sa_observed, sa_predicted)}
fig, panels = compare_signals(cases, response_spectra=spectra)
```

## 统计图和沿高分布

- E15 的 histogram_grid 用相接矩形、浅填充与细斜线表示分箱。核对频数、频率或概率密度定义。相同变量作对比时给定共同分箱边界。不同指标可用不同范围，但应标清单位。
- F05、F07 用 [metrics.py](../scripts/metrics.py) 的 box_grid 或 heat_grid。箱线图须明确中位数、均值和须线规则，类别没有顺序时关闭均值连线。热图保留缺测与不存在的位置，比较同一指标时共用色限，不同量纲分别配色标。
- F13 用 [profiles.py](../scripts/profiles.py) 的 height_profiles(z, panels, threshold=limit)。panels 按子图名、系列名两级映射到与测点高度 z 一一对应的数组。颜色与点形标识记录，实虚线标识方向或加载方式。高度可以递增或递减。传入有来源的阈值，核对单位。默认标出最大有符号横坐标。若要求绝对峰值，另按绝对值确定位置并保留原符号。多工况明确设定共同坐标范围。
- 每个面板的编号在横轴标题下居中，整行共用基线。热图以矩阵为中心，色条不挤占子图编号。可调用 distributions.panel_labels，按阅读顺序给出短标题。

## 网络、流程和力学简图

- F02–F04 和 F09 见 [networks.py](../scripts/networks.py)。overview 展示各输入、编码、融合与输出，encoder 和 features 分别展开时序与静态分支。核对步长、填充、上下采样与拼接维，未知维度用符号。图例指明箭头传递的数据和操作。
- physics 用离散热平衡演示物理约束。绘制 PI-LSTM 等网络时按实际方法标明隐状态、单元状态、时间展开、共享参数、观测误差、物理残差和损失反馈。仅实际使用自动微分时才画微分模块。不要将训练时的损失输入画成推理时必需的数据。
- 研究路线、算法迭代和参数组合的选择见 [流程图](flowcharts.md)。B21 用 [flow_extra.py](../scripts/flow_extra.py) 的 combinations 表达允许的取值组合。D09 体现优化迭代与状态更新。逐条检查每个判断的出口与终止条件。
- F08 用 [monitoring.py](../scripts/monitoring.py) 作模板，以真实层高和布点为准，画结构简图、楼层线、传感器及正方向，区分基底与地面。F10、F11 见 [mechanics.py](../scripts/mechanics.py)。先列出各质量块、自由度及元件两端。主图与局部本构图保持编号及符号一致，位移明确相对参考点。示例的解析滞回环不可直接当成实测结果。
- F14 见 [inerter.py](../scripts/inerter.py)。左侧双出杆活塞和缸筒经管路连通两腔，端点 2 在活塞杆、端点 1 在缸筒支架。右侧示例把惯容、黏滞阻尼和摩擦并联在同一对端点上，两个位移都向右为正。区分惯容系数与实体质量。按实物核对密封、力传递路径和真实支路，切勿把此示例套到不同拓扑。

## 照片、装置与步骤

F12 用 [photo_labels.py](../scripts/photo_labels.py) 中的 photo_labels(folder, photos, embed=False, captions=..., notes=...) 组合一至四张真实照片。每张照片的标注在独立矢量层，按 488 × 296 画框内的实际位置重设标签、箭头和目标框。示例只提供空白占位框。默认相对链接，需同时保留图片。嵌入会保留原始字节与元数据，分享前核对授权和隐私。

复杂背景用浅色底框，保留关键部件、裂缝、测点及读数。用短引线指认部件，实拍与模型相同区域共用颜色与虚框。黄色步骤角签可留在图内，子图号放在下方。没有可靠比例或存在未校正透视时省略比例尺。看不清的细节不推断、不补绘。
