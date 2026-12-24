"""Optional, offline candidate selection from a short brief. No network or plotting dependencies."""
import argparse
import csv
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def atlas():
    with (ROOT / "references" / "atlas.tsv").open(encoding="utf-8-sig", newline="") as f:
        return {row["编号"]: row for row in csv.DictReader(f, delimiter="\t")}


def choose(task, *, series=None, panels=None, dense=None):
    """Return a candidate and its rationale. Inspect actual data before using it.
    series counts traces per panel. panels counts comparable plots.
    """
    if not isinstance(task, str) or not task.strip():
        raise ValueError("Describe the figure or relationship.")
    if any(n is not None and (type(n) is not int or n < 1) for n in (series, panels)):
        raise ValueError("series and panels must be positive integers")
    idx = atlas()
    s = task.casefold()
    has = lambda expr: re.search(expr, s) is not None

    def result(key, why, secondary=None):
        row = idx[key]
        return dict(primary=key, title=row["主题"], reason=why,
                    apply=row["跨主题复用方法"], colors=row["代表色"].split(),
                    secondary=secondary, source=row["图型"])

    # Only accept an ID in a style instruction. Sensor names also look like IDs.
    for name in re.findall(r"(?:参考|照着|沿用|参照|按|样图|style|reference)\s*([a-f]\d{2}[a-z]?)\b(?!\s*(?:号\s*)?(?:测点|探头|传感器|通道|试件|构件|传感元件|sensor|channel|specimen))", s, re.ASCII):
        key = name[:1].upper()+name[1:]
        if key in idx:
            return result(key, "采用明确指定的样式。")

    multi = (panels or 1) > 1 or has(r"多工况|分面|多条件|多联|(?:[两三四五六多]|[2-9])\s*(?:条地震|种工况|个工况)|多条记录|分行|多个面板|panels|subplots")
    multi = multi or has(r"(?:two|three|four|multiple|several|different|\d+)\s+(?:peak ground accelerations?|pga levels?|excitation levels?|loading cases?|ground motions?)|(?:两|三|多|\d+)(?:种|组|个|档)?(?:激励水平|输入强度|地震动强度)")
    timed = has(r"(?:displacement|acceleration|force|velocity|response|stress|strain)\s+histor(?:y|ies)\b|时程|时间历程|随时间|连续记录|连续响应|波形|时序|信号|time[ -]histor(?:y|ies)|waveform|time series|versus time|vs\.? time|as a function of time|over time")
    flow = has(r"流程|路线|研究框架|技术框架|研究阶段|论文架构|方案演进|需求.*(?:局限|改进)|flow\s*chart|roadmap|workflow")
    loop = has(r"未收敛.*(?:返回|继续|重算)|返回.*迭代|重复直到|直至收敛|收敛判断|是否收敛|回到上一步|repeat until|until convergence")
    if (flow or loop) and has(r"模拟退火|降温|概率接受|最优解|优化算法|annealing|optimization algorithm") and not has(r"黑白|monochrome"):
        return result("D09", "区分当前解和历史最优解，逐一核对循环入口和停止条件。")
    if not flow and has(r"惯容|inerter") and has(r"等效|机理图|构造图|剖面|工作原理|装置原理|mechanism|equivalent|schematic of (?:an? |the )?(?:fluid )?inerter"):
        return result("F14", "将装置构造和两端力学模型对应，核对相对运动和元件连接。")
    # Preserve explicit chart choices. A cross-section can also mean a geometric drawing.
    if not flow and not has(r"热力?图|箱线|直方|柱状|柱图|heat.?map|box.?plot|histogram|bar chart|photo|实拍|照片"):
        if has(r"震源|震中投影|地震定位|hypocent(?:re|er)|seismicity") and has(r"深度|剖面|depth|cross.section"):
            return result("B10", "距离与深度用散点，核对深度正向和纵横比例。参考面单独成线，重合点不抖动。", "F13")
    if not flow and has(r"(?:高度|沿高|沿楼层|沿深度).*(?:分布|应变|剖面|变化)|应变.*高度|(?:height|strain) profile|strain (?:versus|vs\.?) height") and not has(r"热力?图|箱线|直方|heat.?map"):
        return result("F13", "按测点高度连线，注明有依据的限值和实测极值。")
    if has(r"试验照片标注|试验图.*标|照片.*箭头|现场.*(?:步骤|引线)|实拍.*(?:标注|拼接)|photo annotation|annotate.*photo"):
        return result("F12", "复杂背景用浅底标签，原图保留，步骤与子图号分开。")
    if has(r"局部放大|放大窗|局部波形|zoom") and has(r"谱|频域|spectr") and timed:
        return result("F06", "波形、放大与谱组成一个案例，组下方只编号一次。")
    if has(r"箱线|箱型|箱形|box.?plot"):
        return result("F05", "分位数和均值分别呈现，保留样本与组别。")
    if has(r"热[力]?图|热力矩阵|heat.?map"):
        return result("F07", "二维指标分别配色标，保留缺测区域。")
    if not flow and not has(r"误差曲线|预测曲线|时程对比|训练曲线|损失曲线"):
        if has(r"物理约束.*网络|物理驱动.*网络|物理信息.*网络|pi[- ]?lstm|pinn|physics.informed"):
            return result("F09", "区分前向计算、方程约束和损失来源。")
        if has(r"多输入|特征融合|多路.*网络|多分支.*网络|feature fusion|multi.input"):
            return result("F02", "并行输入分别编码，融合后进入输出。")
        if has(r"上采样|静态特征分支|upsampl"):
            return result("F04", "展开投影、重排和上采样操作。")
        if has(r"卷积.*编码|编码器细节|下采样|conv1d|pooling|convolutional encoder"):
            return result("F03", "标注卷积、池化和特征维度。")
        if has(r"网络结构|神经网络|neural network"):
            return result("F02", "按实际网络保留分支、形状和依赖。")
        if has(r"楼层.*测点|楼层.*传感器|传感器.*楼层|监测系统简图"):
            return result("F08", "楼层、测点、测向和标高对应。")
        if has(r"动力简图|力学简图|力学模型|动力学模型|质量.*弹簧|集中质量|自由度.*(?:图|模型)|隔震.*简图|mass.spring|力学示意"):
            return result("F11" if has(r"局部|本构|元件详图|放大|滞回") else "F10", "核对元件两端及自由度，局部模型与主图对应。")
        if has(r"补零|截窗|截断.*信号|zero.padding|windowing"):
            return result("F01", "分别标出保留、扩展和舍弃区段。")
    if loop or (flow and has(r"循环|条件分支|判定|判断|回路|重试|增量步|迭代求解|收敛|decision|loop|retry|convergence (test|check)|return to (the )?previous")):
        return result("D06", "有条件出口或返回路径，需保留判断与终止条件。")
    if has(r"参数组合图|全组合|参数取值.*组合|参数空间.*层|组合关系|factorial design|parameter combinations") and not flow:
        return result("B21", "按变量分层排列取值，边只表示允许的组合。")
    if flow:
        if has(r"数据.*训练.*应用|建库.*评估.*部署|训练.*评估.*应用|建库.*训练|预处理.*训练|training.*application|dataset.*training"):
            return result("D08", "以数据、训练评估和实际应用串联阶段，并嵌入方法与结果图。")
        if has(r"横向|横版|从左到右|演进|现状.*改进|需求.*方案|horizontal|left.to.right"):
            return result("D07", "方案或需求按横向顺序分组推进。")
        if has(r"图文|图标|小图|图示|插图|配图|示意小图|图解|公式|illustrated|pictogram"):
            return result("D05", "阶段内要并排解释图证、方法或公式。")
        if has(r"竖版|纵向双栏|蓝色双栏|各阶段.*(?:细项|子任务)|vertical"):
            return result("D04", "左侧主线与右侧子任务一一对应。")
        if has(r"并行.*指标|青紫|多组指标|方法分组|普通版|多项指标"):
            return result("D03", "并行子任务需要分组与汇合。")
        if has(r"简洁|黑白|简短|简单|monochrome"):
            return result("D02", "用少量黑白节点交代主线。")
        if has(r"论文架构|总体|课题|阶段|成果|专业版|研究框架|研究内容|申报|技术路线|roadmap"):
            return result("D01", "按阶段组织任务、依据和产出。")
        return result("D02", "按顺序呈现步骤与分支。")

    if has(r"实拍|照片|实物|photo|photograph"):
        if has(r"云图|仿真|数值场|模拟|有限元|contour"):
            return result("A24", "现场证据与对应计算场同向对照。")
        if has(r"裂缝|损伤|描迹|crack"):
            return result("E05", "在照片原位置分色标记观测痕迹。")
        if has(r"装置|装配|试验架|模型示意"):
            return result("E03", "并列总体与局部实拍。")
        return result("C10", "实物按同一基线等高比较。")
    if has(r"(测点|传感器).*(布置|位置|编号|尺寸|间距|坐标)|sensor layout"):
        return result("E04", "测点、构件和尺寸分别编码。")
    if has(r"分层剖|材料分层|层状|涂层|层次剖|材料.*剖面|laminat|coating"):
        return result("E01", "保持材料叠层顺序，引线分组。")
    if has(r"爆炸图|分解图|装配|拆装|装配接口|exploded|assembly"):
        return result("E08" if has("网格|有限元|fem") else "C08a", "分离可拆部件，保持装配方向和接口。")
    if has(r"剖面|截面|立面|剖切|构造图|sectional view") and not timed:
        return result("C02" if has(r"多方案|并列|多构型") else "A01", "统一基线、比例和视图方向。")
    if has(r"分类树|层级关系|树状|taxonomy"):
        return result("B07", "从父类分流到子类。")
    if has(r"耦合关系|相互作用示意|双向影响"):
        return result("B09", "从给出的真实关系确定连接方向。")
    if has(r"加载边界|受力示意|支承条件|边界条件"):
        return result("A16c", "分清作用方向、边界与支承。")

    if has(r"直方图|频数分布|分箱统计|histograms?"):
        return result("E15", "连续量按区间计数。每个面板在轴名正下方居中编号。")
    if has(r"均值谱|平均谱|谱线群|谱群|反应谱.*(均值|平均|多条灰)|群体谱|mean spectr|spectral ensemble|individual spectr"):
        return result("E14", "保留各条谱线，突出已有或能按定义计算的代表谱。")
    energy = has(r"能量|耗能|耗散|energy|dissipation")
    if has(r"百分比堆|100\s*%.*堆|各.*占.*总|成分占比|占比构成|100\s*%\s*stacked|percent(?:age)?[- ]stack"):
        return result("A27b", "同一整体的互斥组分，作图前核对共同分母。")
    if has(r"柱形|柱状|分组柱|柱图|节能率|各组峰值|bar chart|grouped bar"):
        return result("C14" if has("分区|双层|主子结构|两大类") else "A14", "按类别并列比较量值。")
    if has(r"滞回|磁滞|回线|往返路径|hystere"):
        if energy and has(r"面积|闭合|积分|分区|area|enclos|integral"):
            return result("A25", "沿加载路径闭合积分域。")
        if has(r"骨架|包络|backbone"):
            return result("B06", "保留采样顺序并叠加给定特征线。")
        return result("E10" if series==2 or has("模拟|仿真|对比|有限元|数值|fem") else "E06",
                      "该路径有方向，不按横坐标重新排序。")
    if energy and (timed or has(r"耗散|累计|累积|时间|histor(?:y|ies)|dissipation")):
        if multi:
            return result("C12", "先按工况分面，每个面板使用适合其曲线数的时程编码。", "E13" if (series or 1)<=3 else "E07")
        return result("E13" if series is None or series <= 3 else "E07",
                      "独立时程保持原值。仅同尺度、非负且有序的少量曲线可填色。")
    if has(r"本构示意|本构关系|应变分解"):
        return result("A17b", "按定义绘出斜率、投影及符号。")
    if not timed and has(r"阶次|模态序号|各阶|第.{1,8}阶|\b(?:vibration |modal )?modes?\s+(?:order|\d)|mode number"):
        if has(r"误差|残差|偏差|\berrors?\b|\bresiduals?\b"):
            if has(r"逐格|逐项读数|精确读数|查表|each cell|exact values|look.?up table"):
                return result("F07", "按方法分块，共用色阶，单元格显示数值和原始精度。")
            return result("A15", "逐阶比较先匹配振型。可比才连线，各组共用纵轴，缺阶断线。", "F07")
    if not timed and has(r"残差|失配|均方根误差|目标函数|misfit|residual|objective function") and has(r"扫描|试算|参数遍历|阈值|参考线|trial |sweep|reference (speed|value|line)"):
        return result("A15", "实测或计算的离散点优先，参考值用独立线型，区分样本最小值与推断区间。", "E11")
    if has(r"频响|频谱|反应谱|功率谱|frs(?![a-z])|spectrum|frequency response"):
        return result("C20a", "频谱先核对单位与频带。线性频率保留线性轴。")
    if has(r"拟合|回归|拟合参数|散点|regression|scatter"):
        return result("B10", "区分观测点与已有拟合，不凭空回归。")
    if has(r"迭代.*(?:误差|收敛).*曲线|收敛曲线|convergence curve") and not has(r"事件|标记|特征点|event"):
        return result("A15", "按迭代次序呈现数值趋势，密集时减少符号。")
    if has(r"事件|特征点|屈服点|开裂点|调参.*标|双图例|event markers"):
        return result("E11", "曲线标对象、点符号标事件，分别列图例。")
    if has(r"分数刻度|位移角|drift ratio") and not timed:
        return result("E12", "按比值落点，保留分数标值。")
    if has(r"三维曲线|三维参数|3d curves"):
        return result("A19", "第三变量由平行曲线的位置表达。")
    if has(r"加载制度|加载程序|loading protocol"):
        return result("A04", "分段标出加载过程。")
    if timed or dense:
        if multi:
            return result("C12", "不同工况分面，共用可比范围。")
        if (series or 0)>2 or has(r"多通道|多测点|多组|[三四五六七八几]\s*[个条只组]"):
            return result("E07", "同轴的多通道连续信号用细线，去掉逐点符号。")
        return result("C05b", "连续信号用无标记细线，双线可用虚实区分。")
    if has(r"示意图|机理图|示意|schematic"):
        return result("C01", "借用主体与外置引线，按实际内容确定几何。")
    return result("A15", "普通趋势图的起点。若内容不适合折线，按真实关系另选画法。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task")
    parser.add_argument("--series", type=int)
    parser.add_argument("--panels", type=int)
    parser.add_argument("--dense", action="store_true", default=None)
    args = parser.parse_args()
    print(json.dumps(choose(**vars(args)), ensure_ascii=False, indent=2))
