# science_V2.6.8

用于结构动力学、结构工程、核电站减隔震及地震研究的中英文写作与审阅。新版本在首稿前确定主问题、直接对照和物理量的含义，再选择能支持结论的关键证据。给同一项结果保留相同的中英文适用范围。

**调用名** `$science-v2-6-8`　·　[写作入口](science-v2-6-8/SKILL.md)　·　[首稿准备](science-v2-6-8/references/first-draft.md)　·　[首次评阅](science-v2-6-8/references/first-review.md)　·　[离线检查页](science-v2-6-8/first-draft.html)

### 建议直接这样使用

`$science-v2-6-8 根据题名、正文和图表写中英文摘要。先判断主要贡献，概括最重要的发现，并给出能说明实际幅度或判别机制的证据。省略常规优化过程。只给成稿。`

`$science-v2-6-8 根据图前材料和原图写分析与结论，分析直接解释主要差异，结论说明这项差异对设计选择有什么影响。核查两种基准和中英文适用范围。`

## 升级

从分支 `science_V2.6.8` 的本目录取得 `science-v2-6-8` 文件夹，连同其子目录完整复制。目录名、调用名和显示名都已更新。保留旧版备份。若安装过同用途旧版，使用新调用名明确指定版本，或将旧目录移出自动发现范围。无需改动其他项目。

- 以同一输入下的配对响应区分整个系统的效果与一项改动的作用。只凭未控制的对照不作单因素归因。
- 把不同机制下的事件、参照时刻、测量或反演结果逐一对应。只用两种情景中都定义的量作直接比较。
- 英文核对范围、条件和因果强度。单一工况的数值不能写成整个研究的极值。
- 核对页可以分别计算两种基准，记录主审发现的实质问题，导出原始分与裁决分。供手动或模型评阅后核算，不会自动理解文章。打开已下载的 HTML 即可离线使用。

## 安装

将 [science-v2-6-8](science-v2-6-8/) 文件夹整体放到当前用户的 `~/.agents/skills/` 下，或仅在一个项目使用时放到该项目的 `.agents/skills/`。确认安装后的直接路径为 `~/.agents/skills/science-v2-6-8/SKILL.md`。只选一种安装范围，避免重复加载。

## 开始使用

- `$science-v2-6-8 根据图前方法和图中数据写结果段，先判断基准与例外。只给我适合投稿的英文正文。`
- `$science-v2-6-8 用这批文献组织引言。先给我一句话研究问题，再给引文分组、每段承接关系和待核的原作。`
- `$science-v2-6-8 检查这段惯容器动力推导。说明哪些式子保留，哪些可删，复算矩阵的端点与退化工况。`
- `$science-v2-6-8 按振动台试验章节评分，并核对实际台面输入、频率换算与楼面谱定义。`
- `$science-v2-6-8 遮住原摘要，从引言、图表和结论写英文摘要。完成后再给出对照，冲突单列。`

## 单独评阅摘要或图析

摘要提供原题名和研究材料，盲写时遮住摘要、译文与亮点。图析只给本节目的、图前条件和原图。先保存写作人的首稿，再由两位评阅者对照事前另存的中心问题和证据，分别评阅。主旨和核心答案共 6 分，取舍 2 分，读者理解与事实各 1 分。关键关系没说清或细节淹没结论时，其他分项不能把稿件推到 8 分。核算页在本地处理数据，导出文件供复核。单项评阅与整篇验收分开报告。

## 对照原文

先读[原文内容评分](science-v2-6-8/references/comparison.md)，再打开[双人评分页](science-v2-6-8/compare.html)。先定原文要点及位置，再录入两份彼此独立的评阅。离线核算，临关页前导出。可运行 `node science_V2.6.8/verify-compare.mjs` 测试计分边界。

调用示例　`$science-v2-6-8 请依据本次材料盲写六节，另存首稿。解盲后按原文内容评分，列出每节遗漏和两段双语对照。`

## 常规自查评分

下载 [score.html](science-v2-6-8/score.html) 后用浏览器本地打开，可分节选档、填写图号和扣分依据、打印或导出纯文本。片段评分请勾选“只评片段”。缺依据、缺不适用理由或缺实质错误说明时，汇总和导出会标为暂评。页面不联网、不读取附件、不自动保存。只负责核算人工或模型已给出的分项成绩。6 分及格，8 分较好，9 分优秀。[逐项标准](science-v2-6-8/references/rubric.md)解释各分值和严重错误上限。

## 用法边界

试验事实、推导和参考文献均以本次提供的证据为准。没有独立资料时不要声称验证了因果关系。只给题目和结论无法复原原始试验过程。未看原文的图表分析需要隔离摘要、译文与分析段，详见[复测流程](science-v2-6-8/references/validation.md)。本项目是写作和复核规则，不改变模型权重，不承诺期刊录用或任何检测结果。

## 如何核验结果

请先读[分节验收方法](science-v2-6-8/references/validation.md)。原图、重绘和数表材料分别统计。逐篇保留首次稿、扣分依据与复核稿。需要判断能否用于新论文时，留出未参与制定规则的完整论文。评分页仅用于核算，并不评估文字事实。

在项目根目录可用 `node science_V2.6.8/verify.mjs` 复算评分逻辑和五个示例，并用同目录下的 verify-audit.mjs 测试验收页。脚本只读取随附的评分页，使用 Node.js 的内置模块。运行同目录的 verify-first.mjs 可测试多重基准和首稿分数的边界。正常用法无须 Node.js。该检查不覆盖浏览器呈现或稿件质量。

## 方法参考

以下公开项目用于对照写作思路，运行本工具无须下载它们。本目录未附论文 PDF、原图、未公开手稿或第三方安装脚本。

- [Nature 引言中的问题与证据](https://github.com/Yuan1z0825/nature-skills/blob/main/skills/nature-shared/core/nature-introduction.md)
- [研究论文引言组织](https://github.com/Master-cai/Research-Paper-Writing-Skills/blob/main/research-paper-writing/references/introduction.md)与[方法取舍](https://github.com/Master-cai/Research-Paper-Writing-Skills/blob/main/research-paper-writing/references/method.md)
- [图表证据与检查](https://github.com/K-Dense-AI/scientific-agent-skills/blob/main/skills/scientific-writing/references/figures_tables.md)
- [作者语气与证据强度](https://github.com/AIScientists-Dev/academic-humanizer/blob/main/SKILL.md)

另参考以下固定版本。

[K-Dense 的证据管理流程](https://github.com/K-Dense-AI/scientific-agent-skills/tree/e4e38c16181e688f379e7fbe287a9fae882b447d/skills/scientific-writing) 和 [Nature Skills 的分节写作方法](https://github.com/Yuan1z0825/nature-skills/tree/14e087af4d798b2b096c7bd1f4d6d31e3ac928f5/skills/nature-writing)。本项目独立编写中文规则，未附第三方项目文件、测试稿或论文。
