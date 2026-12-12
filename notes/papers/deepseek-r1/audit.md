# 复核档案：DeepSeek-R1（v1 技术报告 + Nature 2025）

## 归档副本

| 版本 | 路径 | 页数 | 字节数 | sha256 |
| --- | --- | ---: | ---: | --- |
| 技术报告 v1（00045） | `papers/00045-DeepSeek_R1.pdf` | 22 | 2,472,870 | `d3571bb07eb86d0839481db5f76e4b881e87a21bbacc953069db07e6b23d7995` |
| Nature 2025（00095） | `papers/00095-DeepSeek_R1.pdf` | 11 | 2,735,576 | `916fdaafc3b44143a9744481d079744f773d73d06372f82b1dba1076525927f2` |

- 00045 的 PDF 元数据：iOS 18.1.1 Quartz PDFContext，CreationDate 2025-01-30；无 PDF 注释对象（高亮与绿色圈注已烘进页面内容）。
- 00095 的 PDF 元数据：Springer，CreationDate 2025-09-08，标题与 DOI 与 Nature 页面一致；无 PDF 注释对象；CC BY 4.0。

## 版本比对

| 版本 | 页数 | 字节数 | sha256 | 关键数字 |
| --- | ---: | ---: | --- | --- |
| 归档 00045（v1 重导出） | 22 | 2,472,870 | `d3571bb0…d7995` | R1-Zero AIME 71.0；cons@64 86.7 |
| arXiv v1 官方 PDF | 22 | 1,312,189 | `52d8ca3a…a4dad` | 同上 |
| GitHub `main/DeepSeek_R1.pdf`（2026-11-29 取） | 22 | 1,328,991 | `f03fc729…5269` | 同上；与 arXiv v1 的差异只有 arXiv 水印 |
| arXiv v2 官方 PDF（2026-01-04） | 86 | 5,034,998 | `b191b0a3…018f4` | R1-Zero AIME 77.9；10,400 步；8.2k 后 65,536 |
| Nature 00095 | 11 | 2,735,576 | `916fdaaf…927f2` | R1-Zero AIME 77.9；R1 79.8 |

- v1 与归档副本：逐页抽取文本、折叠空白后比较，22 页均有差异但主要是 `ﬁ`/`fi` 连字、数学字体映射和文本块顺序；关键数字 15.6/71.0/86.7 在两者中都存在。数字多重集差异包括 arXiv 页脚/水印与表格重复计数；未逐项解释全部差异。
- v2 与 Nature：抽取 Nature Table 2 与 v2 Table 3 的 “MMLU (EM)” 到 “C-SimpleQA (Correct)” 区间共 113 个数字 token，逐项相同；差异只有 `1,444`/`1444` 这类千位分隔符。
- 最终 R1 列与 v1 Table 4 的 21 行主表数字一致（逐行核对 21 行）。
- 本笔记对 v1 的 22 页和 Nature 的 11 页负责；v2 未逐节阅读。

## 渲染与核对

- 技术报告 200 dpi 渲染页：1、5、6、7、8、9、13、14。
  - p.5 Eq (1)–(3)；p.6 Table 1；p.7 Table 2 与 Fig 2；p.8 Fig 3；p.9 Table 3；p.13 Table 4（摘录 15/21 行）；p.14 Table 5（6 个蒸馏模型全转写，省略 4 个基线行）与 Table 6（3 行全转写）。
- Nature 200 dpi 渲染页：1、2、3、4、7、8、9、10、11。
  - p.2 Fig 1a/1b；p.3 Fig 2、Table 1；p.4 Table 2 全表（21 行 × 5 列）；p.7 Methods Eq (1)–(3) 与奖励；p.8 两段 RL、数据/代码可用性；p.9 Extended Data Fig 1；p.10 Extended Data Fig 2；p.11 Extended Data Table 1。
- 未做像素测量；Fig 1b/3 只作趋势描述（Fig 3 末端约 9k–10k 为目测，不作为精确读数）。

## 复核记录（2026-11-29）

- 修正格式奖励的范围：原文只把 `<think…>`/`</think…>` 与格式奖励绑定；`<answer…>` 来自训练模板，不能写成格式奖励的判据。
- 修正 15.6% 的引用归属：15.6% 在 v1 §2.2.4/Fig 2，Table 2 只有 71.0、86.7、83.3。
- 修正“首个”归属并回查 §1.1：v1 §1.1 确有 `first open research` 的优先级声明，Nature 摘要只说 Here we show…；笔记改为“v1 的作者主张”，不再误写成 Nature 的说法。
- 修正 v1 核心贡献者顺序的表述：Nature 明确按字母序；v1 的名单顺序见附录 A，不写“两版都按字母序”。
- 复核确认：Nature p8 的 `ε=10` 是原文；“R = R_reasoning + R_general + R_language”与“R_general = R_reward_model + R_format”是 Nature Eq (8)–(10)；Nature p3 的 25%/17% 原句存在，表格是 +25.5/+16.7 个百分点。
- 未改基准版本；公式与图轴未做像素测量，v1 Fig 3 的末端读数仍为目测。

## 已知文本问题

- v1 §4.1 写 “experimental results, shown in Figure 6”，但全文只有 Figure 1–3，对比实际在 Table 6；这是原文交叉引用错误。
- v1 正文说 7B 蒸馏模型 “across the board” 超过 GPT-4o，但 Table 5 的 GPQA 是 49.1 对 49.9；这是总体说法与单指标的出入。
- v1 Table 2 的 R1-Zero AIME 71.0 与 v2/Nature 的 77.9 是版本差异，不是同版矛盾。
- v1 正文没有给 R1-Zero 的总训练步数；Fig 2/3 横轴到约 8.5k。v2 才明确 10,400 步。
- v1 的评测最大生成长度是 32,768；v2/Nature 才明确 8.2k 步后训练长度 65,536。
- Nature 正文说最终 RL 让 AlpacaEval 2.0 提升 25%、Arena-Hard 提升 17%；Table 2 的 Dev3 → R1 实际是 +25.5 和 +16.7 个百分点（相对 +41.1% 和 +22.1%）。
- Nature Table 2 表注只说粗体表示统计显著（t 检验 P<0.01），没有说明比较对象。
- Nature 摘要 “surpassing its counterparts trained through conventional supervised learning” 是总体判断；R1 在 GPQA、SimpleQA、CNMO、C-SimpleQA、CLUEWSC、C-Eval 上低于 R1-Zero。

## 站点检查

- `doc_lint.py`：0 个问题；独立公式块 6 个；行内公式 0 个。
- `github_render_check.py`：math=6、mermaid=1，GitHub 识别正常。
- `check_render.mjs`：math=6/6、mermaid=1/1、toc=12、tables=7、renderError 空。
- 站点构建：40 篇文档（34 papers、5 blog、1 summaries）；39 条 README 笔记行。
- README 合并处理：00095 行指向合并笔记，00045 行是“已并入”的普通链接；因 `build.py` 禁止两条 README 行指向同一 note 路径，00045 被计入 pending，属预期，不是未读。

## 公式渲染修复（2026-12-11）

> 2026-12-11 维护性改动，不改变笔记的任何事实性内容。

站点用 MathJax 渲染 `$…$` 与 ```math 围栏，但行内代码（反引号）不会进入 MathJax。此前部分笔记把数学记号写成行内代码、或用了站点构建缺扩展的 TeX 命令，网页上会显示成等宽代码或红字。本轮统一改为行内公式；伪代码行引用、API/配置名、路径与命令仍保留行内代码。

- `q`、`π_θold`、`{o_1, …, o_G}`、`A_i`、`ε=10` 改为行内公式。

**验证**：改动后用站点自己的 `site/vendor/mathjax/tex-svg.js` 对全仓库 48 篇（7,429 条 display/行内公式）逐条排版，0 失败、0 红字；受影响页面跑 `check_render.mjs`，`mathErrors=0`、公式计数与 `data-expected-*` 一致。
