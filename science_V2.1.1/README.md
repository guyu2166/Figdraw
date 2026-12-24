# science_V2.1.1 · R6 试验版

以 R5 为基础。新加 [图析取舍](science-v2-1-1/references/focus-result.md) 与 [原作重点及阅读清晰度评分](science-v2-1-1/references/readout.md)。本版重点为逐段图析。摘要、引言、理论、方法及结论沿用上一版规则。

[六部分验收说明](science-v2-1-1/references/acceptance.md) · [离线验收页](science-v2-1-1/acceptance.html)

本次编写参考了 [K-Dense 的证据管理流程](https://github.com/K-Dense-AI/scientific-agent-skills/tree/e4e38c16181e688f379e7fbe287a9fae882b447d/skills/scientific-writing) 和 [Nature Skills 的分节写作方法](https://github.com/Yuan1z0825/nature-skills/tree/14e087af4d798b2b096c7bd1f4d6d31e3ac928f5/skills/nature-writing)。新增中文规则由本项目独立编写，未附第三方项目文件、测试稿或论文。

结构动力学、结构工程和核电站减隔震方向的中英文写作工具。可根据已知材料写摘要、解读图表、选用文献和组织引言、检查推导，以及撰写振动台试验、构件试验和数值方法。适合按章节调用，无须一次提交全文。

**显示名称**为 `science_V2.1.1 · R6 试验版`，**调用名称**为 `$science-v2-1-1`。版本号体现在目录、显示名称和调用标识中。独立使用，无须安装 Figdraw、Python、MATLAB 或第三方写作工具。

## 安装

将 [science-v2-1-1](science-v2-1-1/) 文件夹整体放到当前用户的 `~/.agents/skills/` 下，或仅在一个项目使用时放到该项目的 `.agents/skills/`。确认安装后的直接路径为 `~/.agents/skills/science-v2-1-1/SKILL.md`。只选一种安装范围，避免重复加载。

## 开始使用

- `$science-v2-1-1 根据图前方法和图中数据写结果段，先判断基准与例外。只给我适合投稿的英文正文。`
- `$science-v2-1-1 用这批文献组织引言。先给我一句话研究问题，再给引文分组、每段承接关系和待核的原作。`
- `$science-v2-1-1 检查这段惯容器动力推导。说明哪些式子保留，哪些可删，复算矩阵的端点与退化工况。`
- `$science-v2-1-1 按振动台试验章节评分，并核对实际台面输入、频率换算与楼面谱定义。`
- `$science-v2-1-1 遮住原摘要，从引言、图表和结论写英文摘要。完成后再给出对照，冲突单列。`

## 单段图表分析

给出图前的研究问题、实测或计算条件和原图。盲写时先遮住作者解读。保存首稿，解盲后提炼读者应能回答的四个问题。若用于正式对照，应由另一位出题人预先提炼并单独保管，不让写作者接触。再用 [图析核算页](science-v2-1-1/figure-check.html) 录入两份独立评阅。页面本地运行，可导出 JSON。单段评分不代替整篇评分。

示例　`$science-v2-1-1 只根据图前背景和图表，写一段结构动力学期刊风格的中英文分析，按图中分组给出可直接读懂的主要发现。`

## 对照原文

先读[原文内容评分](science-v2-1-1/references/comparison.md)，再打开[双人评分页](science-v2-1-1/compare.html)。先定原文要点及位置，再录入两份彼此独立的评阅。离线核算，临关页前导出。可运行 `node science_V2.1.1/verify-compare.mjs` 测试计分边界。

示例：`$science-v2-1-1 请依据本次材料盲写六节，另存首稿。解盲后按原文内容评分，列出每节遗漏和两段双语对照。`

## 常规自查评分

下载 [score.html](science-v2-1-1/score.html) 后用浏览器本地打开，可分节选档、填写图号和扣分依据、打印或导出纯文本。片段评分请勾选“只评片段”。缺依据、缺不适用理由或缺实质错误说明时，汇总和导出会标为暂评。页面不联网、不读取附件、不自动保存。只负责核算人工或模型已给出的分项成绩。6 分及格，8 分较好，9 分优秀。[逐项标准](science-v2-1-1/references/rubric.md)解释各分值和严重错误上限。

## 用法边界

试验事实、推导和参考文献均以本次提供的证据为准。没有独立资料时不要声称验证了因果关系。只给题目和结论无法复原原始试验过程。未看原文的图表分析需要隔离摘要、译文与分析段，详见[复测流程](science-v2-1-1/references/validation.md)。本项目是写作和复核规则，不改变模型权重，不承诺期刊录用或任何检测结果。

## 如何核验结果

请先读[分节验收方法](science-v2-1-1/references/validation.md)。原图、重绘和数表材料分别统计。逐篇保留首次稿、扣分依据与复核稿。需要判断能否用于新论文时，留出未参与制定规则的完整论文。评分页仅用于核算，并不评估文字事实。

在项目根目录可用 `node science_V2.1.1/verify.mjs` 复算评分逻辑和五个示例，并用同目录下的 verify-audit.mjs 测试验收页。脚本只读取随附的评分页，使用 Node.js 的内置模块。正常用法无须 Node.js。该检查不覆盖浏览器呈现或稿件质量。

## 方法参考

以下公开项目用于对照写作思路，运行本工具无须下载它们。本目录未附论文 PDF、原图、未公开手稿或第三方安装脚本。

- [Nature 引言中的问题与证据](https://github.com/Yuan1z0825/nature-skills/blob/main/skills/nature-shared/core/nature-introduction.md)
- [研究论文引言组织](https://github.com/Master-cai/Research-Paper-Writing-Skills/blob/main/research-paper-writing/references/introduction.md)与[方法取舍](https://github.com/Master-cai/Research-Paper-Writing-Skills/blob/main/research-paper-writing/references/method.md)
- [图表证据与检查](https://github.com/K-Dense-AI/scientific-agent-skills/blob/main/skills/scientific-writing/references/figures_tables.md)
- [作者语气与证据强度](https://github.com/AIScientists-Dev/academic-humanizer/blob/main/SKILL.md)
