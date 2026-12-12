# DeepSeek-GRM — 复核档案

本文件不属于读者版笔记，不参与站点构建；记录版本、核对凭据与原文自身的问题，供下次复核复用。

## 1. 来源与版本

- **论文**：Inference-Time Scaling for Generalist Reward Modeling
- **arXiv**：2504.02495；abs 页 Subjects 为 `cs.CL; cs.AI; cs.LG`。
- **提交历史**：`[v1] 2025-04-03`、`[v2] 2025-04-05`、`[v3] 2025-09-25`；2026-11-30 核验时 v3 为最新版。
- **abs 页 Comments**：Preprint, under review, 44 pages；与官方 v3 PDF 页数一致。
- **本笔记基准**：v3 官方 PDF。
  - URL：https://arxiv.org/pdf/2504.02495v3
  - 字节数：1,662,951 B
  - sha256：`7a74c7e0f98270d217a2c43b7033ff2d870ff40eb609327adfea2b6a0104b16b`
  - 页数：44（pymupdf）
  - 文件尾：`%%EOF` 存在
  - metadata：`producer=pikepdf 8.15.1`，`creator=arXiv GenPDF (tex2pdf:)`，creation/modDate 为空
- **同版 HTML**：https://arxiv.org/html/2504.02495v3
  - 实际字节数：535,460 B
  - 用途：读取 117 个 `<math alttext>`、章节标题、图注与表格文本；公式定稿仍回 PDF 渲染页。
- **README 00056 指向的上游归档**：
  - URL：https://raw.githubusercontent.com/yanfeng98/paper-is-all-you-need/main/papers/00056-DeepSeek-GRM.pdf
  - 字节数：1,682,742 B
  - sha256：`69428af5e0691ff7d5b5b884368d811ea98ff303382c109496d3befcd14453e0`
  - 页数：42
  - 第 1 页水印：`arXiv:2504.02495v1 [cs.CL] 3 Apr 2025`
  - metadata：`producer=pdfTeX-1.40.25`，`creationDate=D:20250404004238Z`
  - 结论：上游是 **v1**，不是本笔记所用 v3；未逐版 diff v1/v2/v3，所有结论均以 v3 为准。
- **许可**：arXiv abs 页 `licenses/by-sa/4.0/`，即 CC BY-SA 4.0。
- **模型入口**：abs 页给出 Hugging Face `BBQGOD/deepseek-grm-...` collection 与 ModelScope `DeepSeek-GRM-...` collection。本轮 Hugging Face 页面/API 超时，ModelScope 页面未返回可读正文；未独立核验模型许可、权重完整性或运行行为。

## 2. 阅读与核对范围

- 44 页全文逐页抽取文本并通读：§1–§7、Ethics Statement、References、Appendix A–G。
- 144 dpi 整页渲染并查看：p1、p3–p10、p23–p31、p38、p40–p41。
- 300–400 dpi 局部核对：
  - Eq (10) p6、Eq (11)/(14) p7、Eq (15) p24；
  - Figure 3 p6、Figure 4 p10、Figure 5 p23、Figure 7 p30、Figure 8 p41；
  - Table 2 p8、Table 3/4 p9、Table 6 p26、Table 7 p27、Table 11–13 p29、Table 14–15 p30。
- Eq (8)/(9) 以同版 HTML `alttext` 与 PDF 文本交叉核对；Eq (12)/(13) 阅读但未在读者版复现。
- Table 1、5、8–10、17、18 通过全文文本与 144 dpi 页面核对；Table 16 只核对全文文本，未做高分辨率逐格查看。上述表格均未逐格转写进读者版。
- 未做曲线像素测量；Figure 4 的点值用 Table 8/Table 3 交叉核对，Figure 7 只读取柱顶标注。
- 未运行模型、训练代码或复现实验；论文未给出可直接运行的 SPCT 训练仓库。

## 3. 图表与公式定位

- Figure 1 p1；Figure 2 p3；Figure 3 p6；Figure 4 p10；Figure 5 p23；Figure 6 p26；Figure 7 p30；Figure 8 p41。
- Table 1 p5；Table 2 p8；Table 3/4 p9；Table 5 p25；Table 6 p26；Table 7 p27；Table 8 p27；Table 9/10 p28；Table 11/12/13 p29；Table 14/15 p30；Table 16 p34；Table 17 p38；Table 18 p40。
- Eq (1)–(7) p4；Eq (8)/(9) p5；Eq (10) p6；Eq (11)–(14) p7；Eq (15) p24。

## 4. 表格核对

### Table 2（p8）

- 共 **17 个模型行**：公开报告 9、复现基线 4、本文 greedy 2、推理扩展 2。
- 读者版摘录 8 行：Nemotron、GPT-4o、BTRM、PairRM、GRM-RFT、GRM greedy、Voting@32、MetaRM@32。
- 省略 9 行：其余 7 个公开模型，以及 LLM-as-a-Judge、CLoud-Gemma-2-27B。
- `Overall` 与四项表内分数一致：例如 MetaRM@32 的 `(90.4+67.2+63.2+70.3)/4=72.775`，表中取 72.8。
- 原表下划线表示全表最佳、粗体表示 baseline+ours 最佳；读者版不复刻字体强调，只保留数值，避免把「全表最佳」与「复现方法最佳」混淆。
- Reward Bench 的 Overall 不含 Prior Sets（Appendix D.2）。

### Table 3/4（p9）

- Table 3 的 `+x.x` 都相对 **Voting@1**：GRM 67.9、Voting@8 70.6（+2.7）、MetaRM@8 72.0（+4.1）、Voting@32 71.0（+3.1）、MetaRM@32 72.8（+4.9）。
- greedy 为 69.9；因此不能把 `+4.9` 写成相对 greedy 的提升。相对 greedy 到 MetaRM@32 是 2.9 个点。
- Table 4 的 `w/o Rejective Sampling` 在 GRM 行是 68.7，在 RFT 行是 66.1；前者仍包含在线 RL。

### Table 6/7（p26–p27）

- PDF 中 Table 6 caption 写的是 “Detailed results ... (Table 3)”；同版 HTML 的 caption 错写成 “Table 4”。读者版按 PDF 的 Table 3 理解。
- Table 7 给出 Table 4 的逐基准消融；读者版只摘 Overall。

### Table 11–15（p29–p30）

- Table 11：RMB BoN 的 pair/list 输入差异为 Helpfulness 0.2、Harmlessness 0.5 个点。
- Table 12：`w/ Meta RM (k_meta=8)` 的 64.7 与 Table 7 中 k=32、k_meta=8 的 PPE Correctness 64.7 一致；据此推断为 k=32 保留 8 条。Table 12 本身未明写 k，不能仅凭该表确认。
- Table 13：ReaLMistake 是 ROC-AUC，不是准确率。
- Table 14：DeepSeek-GRM 原则迁移到 GPT-4o 为 78.1/58.3；GPT-4o 生成并经正确性筛选的原则为 77.8/57.5。
- Table 15：去掉 MATH RM 数据后 Chat Hard 78.3→70.4、Reward Bench 86.0→83.0，但 Chat 94.1→96.1。

## 5. 读图与裁剪凭据

- 渲染工具：pymupdf 1.28.2（Miniconda Python）；整页 144 dpi，公式/表格 300 dpi，最终资产 400 dpi。
- 最终资产：
  - `assets/fig3-spct.png`：PDF p6，crop `(103,43,510,347)` pt，成品 2262×1690 px，sha256 `1ff3fc077262b4cdd32f1ff9d70b99ff787d5ec66429a074962483bb1330eb04`。包含 RFT、RL、Inference 三段，以及原则、批评、奖励、Voting、Meta RM 全部标签；不含图注与正文。
  - `assets/fig4-scaling.png`：PDF p10，crop `(103,43,510,252)` pt，成品 2262×1162 px，sha256 `53fb641ad056c30851761465ed042188acd6f4875e72f7e5d0956bd5a1145efa`。包含左右两图、坐标轴、图例、面板说明；不含图注与正文。
- 两张资产均回看成品：四边无黑边、无切字，Figure 3 顶部 RFT/RL/Inference 与底部 Principles/Critiques/Rewards 完整，Figure 4 左右面板标题与轴标签完整。
- Figure 7（p30）柱顶标注核对：
  - RFT：Chat 241、Chat Hard 259、Safety 245、Reasoning 260；
  - GRM：Chat 265、Chat Hard 259、Safety 218、Reasoning 376；
  - R1：Chat 1690、Chat Hard 4405、Safety 4210、Reasoning 5224。
  - 文本抽取顺序按 y 坐标排列，容易把 R1 的长输出误配给 GRM；已按柱组 x 位置重核。GRM 与 R1 使用各自 tokenizer，柱高不是严格同 token 口径。
- Figure 8（p41）四类计数：
  - Reward Bench：Incorrect Critiques 4、Imbalanced Weights 4、Improper Principles 1、Annotation Contradicting 1；
  - PPE Correctness：7、3、0、0；
  - PPE Preference：5、4、1、0；
  - RMB：5、2、3、0。
  - 每个基准合计 10，与正文「随机抽 10 个错误样本」一致。

## 6. 公式核对

- Eq (9)：原则由 `p_θ` 生成，奖励/批评由 `r_θ` 生成；两者共享 θ 与语言头。
- Eq (10)：多响应要求真实唯一最佳 `j` 的预测分数严格大于所有其他响应；单响应要求精确等于 0/1 标签。
- Eq (11)：最终排序/单响应判对得 1，否则 −1；没有格式奖励。
- Eq (14)：pointwise 投票是分数求和，不是 pairwise 多数投票，也不是 semi-scalar 的平均。
- Eq (15)：按 PDF 渲染复现 GRPO 目标；advantage 为组内 `(r̂_i−mean)/std`。KL 项位于原文的大括号内，读者版未擅自移动。
- 读者版明确说明 Eq (1)–(8)、(12)、(13) 的省略原因：分类铺垫或非本文核心投票形式。

## 7. 定性案例复核

### Table 16（p34）

- 行为神经科学复习题中，BTRM 给响应 1/2 的标量为 0.4665/0.3209，会选择响应 1；GRM 给出 8/9，与真实标签「响应 2 更好」一致。
- 该例只说明 scalar 分数可能被表面特征影响，不能据此估计全体域偏置。

### Table 17（p36–p38）

- Tribonacci 题中，响应 2 的奇数分支实现正确，响应 1 多加了 `1+i`。
- Result 1 给 `[8,8]`，没有区分两者，Meta RM 分数 −15.7781。
- Result 2/3 的输入顺序反转，分别给 `[9,5]`、`[10,7]`；换回原顺序后都是响应 2 更高，Meta RM 分数 1.3126/1.6739。
- 三次原序求和为响应 1=20、响应 2=27，与真实标签一致。该例同时展示了「错误轨迹也会生成看似合理的文本」与 Meta RM 的过滤作用。

### Table 18（p40）

- 实时加密货币价格案例中，GRM 给响应 1/2 为 7/5，倾向承认无法获取实时数据的响应 1；真实标签却选响应 2。
- 论文把它归为无法按原则核验实时事实的失败例。读者版据此提醒：生成原则不等于具备执行该原则的能力。

## 8. 原文自身的表述张力

1. **推理扩展的增益基准容易误读**：Table 3 的 `+4.9` 相对 Voting@1=67.9，不是 greedy=69.9。
2. **「域偏置更少」不是「全面更强」**：Table 2 中 BTRM 的 PPE Correctness 66.7 高于 GRM greedy 的 59.8；GRM 的优势是跨域更均衡。
3. **训练规模扩展不是同配方**：Appendix C.1 明确大于 27B 的模型不做 rule-based RL，只用 50K 拒绝采样数据；Figure 4(b) 不能解释为纯粹的模型参数缩放。
4. **R1 的分母不同**：Appendix D.2 明确 R1 只在 Reward Bench 300 条子集测试；Table 8 的 84.9 不能与完整集合的 86.0 直接配对。
5. **公开模型与复现基线证据层级不同**：Table 2 上半部分以各 benchmark 发布值为主，但 GPT-4o 的 PPE Correctness 用 AlpacaEval prompt 复现，且 RB/PPE 与 RMB 使用不同快照；下半部分复现基线也只共享兼容而非完全相同的数据/设置。
6. **参考条件是强干预**：Table 12 的 91.6 使用了 ground-truth reference，不能与无参考 59.8 当作普通超参消融。
7. **效率声明缺实测**：Appendix B 称 8 次并行不会显著增加延迟，但全文没有端到端延迟、吞吐、token 或成本表。
8. **Meta RM 成本未计入**：推理需要 GRM 采样 k 次，再由 Meta RM 打分 k 次；论文主结果没有把两部分成本与 scalar RM 对照。
9. **同版 HTML caption 有错**：Table 6 的 HTML caption 指向 Table 4，PDF 实际指向 Table 3；读者版按 PDF。
10. **上游归档版本落后**：README 00056 的上游 PDF 是 v1，本笔记基准是 v3；仅看上游会得到 42 页旧版。
11. **Figure 4(b) 图例与训练配方有张力**：最大点标注为 `DeepSeek-V3 (Greedy)` 并接在 `RL` 曲线上，但 Appendix C.1 明确称大于 27B 的模型不做 rule-based RL；Table 8 给出 `DeepSeek-GRM-671B` 88.4。读者版按 Table 8/C.1 理解为 RFT 结果，并保留图示张力。

## 9. 工程实现与外部资料

- 训练流水线：pretrained LLM → 通用指令 + 拒绝采样 RFT → rule-based GRPO → Meta RM 二分类器 → 并行采样与 top-k 投票。
- 27B 训练：128×A100，RFT 19.2h、RL 15.6h；两阶段均 900 步。大于 27B 的模型跳过 RL。
- 数据：1.256M RFT（1.070M general + 0.186M rejective）、237K RL；单响应只使用可验证问题。
- 论文没有给出训练代码仓库；模型链接属于权重发布，不等同于训练/评测可复现。
- 默认多响应 prompt 内置四项通用准则与分档示例，模型生成查询相关的补充原则，并按 `Specific Criteria / Analysis / Scores` 三行输出；单响应训练另用 0/1 模板（Appendix G）。
- 复现基线并非完全相同：LLM-as-a-Judge 的 RL 只用 pairwise 数据；CLoud 不做拒绝采样；CLoud/BTRM/PairRM 的 value head 训练排除单响应数据（Appendix C.2）。
- 评测阶段若预测分数同分，会再次打乱响应后取 `argmax`；这与采样前为去偏而打乱的顺序是两条规则（§5.1）。
- 本轮未运行任何模型或仓库代码，未核验 Hugging Face/ModelScope 权重，未复现基准。

## 10. 迁移索引

- README：`### DeepSeek-AI` 下编号 00056，标题为 Inference-Time Scaling for Generalist Reward Modeling。
- 读者版：`notes/papers/2504.02495-v3-deepseek-grm/note.md`
- 复核档案：`notes/papers/2504.02495-v3-deepseek-grm/audit.md`
- 资产：`assets/fig3-spct.png`、`assets/fig4-scaling.png`
- 原文策略：arXiv 来源，不归档 PDF 到 `papers/`；上游 v1 保留原样，不删除、不覆盖。

## 11. 交付前检查

- `doc_lint.py`：通过；6 个独立公式块，0 个行内公式。
- `github_render_check.py`：通过；GitHub 渲染公式 6/6，无 `language-math`/`language-mermaid` 残留。
- `site/build.py --out _site`：通过；全站 44 篇文档，README 双向校验通过。
- 首页卡片日期：43 张卡片均非空。
- `check_render.mjs`：`renderError=""`、math 6/6、mathErrors 0、images 2、brokenImages 0、toc 8、tables 5、literalStars 0。
- 无头 Chromium `--dump-dom`：未发现 `render-error`；公式与配图以 `check_render.mjs` 的真实加载结果为准。
- 跨条目检索：`notes/` 内没有其他条目把 00056 标为「待生成」。

## 12. 独立复核与修正（第一轮，2026-11-30）

- 独立复核未发现颠覆核心方法或主结论的错误；修正以下事实/口径：
  1. 求和投票下界由 1 改为 k：k=4 为 4–40，k=32 为 32–320。
  2. Table 15 的 86.0→83.0 归属从「Overall」改为「Reward Bench（表内子集汇总）」。
  3. Eq (12) 的 RM 类型从 scalar 改为 semi-scalar。
  4. RFT 数据来源限定为「拒绝采样轨迹由 DeepSeek-V2.5-0905 生成；通用指令数据来自内部数据集」。
  5. Meta RM 成本从「额外前向一次」改为「对 k 条轨迹额外打分，未说明是否批处理」。
  6. 补 GPT-4o 在 RB/PPE、PPE Correctness、RMB 上的快照/prompt 差异。
  7. 将 Meta RM「避免」错误多数、提示采样「更容易得到正例」改为作者目标/期望，避免写成已验证效果。
  8. Figure 4 补充横轴为参数量，不是训练 FLOPs 或成本。
- 修正后重新通过 `doc_lint.py`、`github_render_check.py`、`site/build.py` 与 `check_render.mjs`。
- 第一轮修复后 `note.md`：281 行，sha256 `6b6f36aa9321382b850a18f377288668d9c249a6ae5aa508493a8b2361ef6475`，md5 `8d2c6da0713e4c50834d4efddaa51d48`。

## 13. 完整复核（第二轮，2026-11-30）

- **基准**：重新下载 arXiv:2504.02495v3 官方 PDF，44 页、1,662,951 B、sha256 `7a74c7e0f98270d217a2c43b7033ff2d870ff40eb609327adfea2b6a0104b16b`，与第一轮完全一致；同版 HTML 535,460 B、117 个 `math alttext`。abs 页仍显示 v3 为最新版。
- **上游**：GitHub contents API 返回 size 1,682,742 B、git blob `d41c9fc251c4346e9e1435c6b76c5390d8e86cab`；raw PDF 再次下载为 42 页、sha256 `69428af5e0691ff7d5b5b884368d811ea98ff303382c109496d3befcd14453e0`，水印为 v1。
- **方式**：全文文本检索 + p1、Eq (9)–(15)、Table 2/3/4/11–15、Figure 3/4 的 300 dpi 渲染核对；两张资产从官方 PDF 同坐标 400 dpi 重裁，尺寸与像素差均为 0；另派独立子 agent 按 A–I 复核，主 agent 逐条回原文验证后修复。
- **A 元数据**：符合。标题、8 位作者、单位顺序、`*`/`†`、未标通讯作者、版本历史、Subjects、CC BY-SA 4.0、README 分组/单位/笔记路径均正确；PDF 无额外版权页脚冲突。
- **B 数字**：Table 1–15 数值与复算无误；修正 Table 14 筛选主体为「GPT-4o 生成并经正确性筛选」，不是 GPT-4o 自己筛选。
- **C 公式**：Eq (9)–(15) 的条件、严格大于、±1、求和投票、KL 位置均正确；补齐 Eq (11) 与 advantage 的原文定位，补全符号表与 `i/j` 跨公式复用说明。
- **D 引用**：Table/Figure/Eq/Appendix 引用均可定位；补充 Figure 4(b) 图例与 Appendix C.1 训练配方的原文张力。
- **E 声称与证据**：删除「求和投票平均随机误差」的未验证推断；补充默认 prompt 已预置通用准则，模型生成的是查询相关补充原则。
- **F 读图**：两张配图逐像素一致；Figure 7 的 RFT/GRM/R1 柱顶读数按 x 分组复核，GRM 与 R1 tokenizer 不同。
- **G 遗漏**：补入 Figure 7 输出长度分析、复现基线训练差异、评测同分打乱规则、prompt 预置准则与输出格式。
- **H 一致性**：统一 pairwise 定义；同步 note/audit 的 Table 14 筛选主体、Eq (12) 的 semi-scalar 类型、公开模型报告/复现口径；第一轮哈希改为历史快照。
- **I 方法自足**：补齐 `m_j`、`p_{i,j}`、`o_{i,<t}`、`|o_i|`、`P(Q)`、`O`、`N_RFT`、`D_KL`、`S_i^*` 等记号，并逐式说明 Eq (9)–(15) 的 `i/j/l/t` 复用。
- **本轮修复摘要**：筛选主体；prompt 通用准则/输出格式；随机误差推断；Figure 7；基线训练差异；评测同分规则；Figure 4(b) 张力；pairwise 定义；符号表与记号复用；另补复算标注、Eq (11) 定位、版本元数据与 note/audit 一致性。
- **未修/未核**：Hugging Face 连接超时；ModelScope 返回 200 但只有 5,678 B 页面壳，未获得可读模型卡片；未核验权重、许可或可复现性。未运行模型、训练或评测，未逐版 diff v1/v2/v3。
- **改动点复审**：独立子 agent 只查补丁，指出 `i/j` 复用说明遗漏 Eq (9)/(11)/(12)/(13)；已改为 Eq (9)–(15) 逐式映射，其余修复点全部通过。
- **最终检查**：`doc_lint.py` 通过；`github_render_check.py` 公式 6/6；`site/build.py` 通过；`check_render.mjs` 为 `renderError=""`、math 6/6、mathErrors 0、images 2、brokenImages 0、toc 8、tables 5、literalStars 0；43 张首页卡片日期均非空。
- **最终 `note.md`**：299 行，sha256 `6a0f409e51f1048d2c8a73fc2867294c3df266580f1ce5db33109b8587340fc4`，md5 `220560c62737ebfd18497f187f8fe785`。

## 公式渲染修复（2026-12-11）

> 2026-12-11 维护性改动，不改变笔记的任何事实性内容。

站点用 MathJax 渲染 `$…$` 与 ```math 围栏，但行内代码（反引号）不会进入 MathJax。此前部分笔记把数学记号写成行内代码、或用了站点构建缺扩展的 TeX 命令，网页上会显示成等宽代码或红字。本轮统一改为行内公式；伪代码行引用、API/配置名、路径与命令仍保留行内代码。

- 符号表整表（30 行）由行内代码改为行内公式：`π_θ`→$\pi_\theta$、`N_RFT`→$N_{\mathrm{RFT}}$、`k_meta`→$k_{\mathrm{meta}}$、`\mathcal J_GRPO`→$\mathcal{J}_{\mathrm{GRPO}}$ 等。
- `\bm{C}` / `\bm C_j` 改为 `\mathbf{C}` / `\mathbf C_j`：站点 MathJax 是自定义构建，缺 `boldsymbol` 扩展——`\bm` 会被排成红字错误且不写 `data-mjx-error`，`\boldsymbol` 则抛错并让**整页**公式全部不渲染。
- 符号写法按原文 HTML（arXiv:2504.02495v3）的 `alttext` 复核：`\mathbb{I}(\cdot)`、`N_{\mathrm{RFT}}`、`k_{\mathrm{meta}}=\frac{1}{2}k`、`\mathcal{J}_{\mathrm{GRPO}}`、`\hat{A}_{i,t}=\frac{\hat r_i-{\rm mean}(\hat{\mathbf r})}{{\rm std}(\hat{\mathbf r})}` 均一致。
- 正文零散记号（`argmax`、`G=4`、`β`、`k_meta` 等）改为行内公式。

**验证**：改动后用站点自己的 `site/vendor/mathjax/tex-svg.js` 对全仓库 48 篇（7,429 条 display/行内公式）逐条排版，0 失败、0 红字；受影响页面跑 `check_render.mjs`，`mathErrors=0`、公式计数与 `data-expected-*` 一致。

## 符号写法对齐（2026-12-12）

> 与上一节同一批改动的收尾：表与公式对不上，属符号记法不一致，不改变任何事实。

- 符号表的批评符号由 `$C$`/`$C_j$` 改为 `$\mathbf{C}$`/`$\mathbf{C}_j$`，与 Eq (9)/(14) 的粗体一致；原文 arXiv:2504.02495v3 的 alttext 是 `\mathcal{R}=\bm{C}`、`\mathcal{R}_{j}=\bm{C}_{j}`。
- 逐式核对 Eq (9)(10)(11)(14)、advantage 与 GRPO 目标块，与原文 alttext 一致；Eq (10)(11) 的 `\argmax_l\{r_l\}_{l=1}^{n}`、分支顺序、`otherwise` 均未改动。
