# DeepSeek-Coder 复核档案

## 来源与版本

- 论文：DeepSeek-Coder: When the Large Language Model Meets Programming - The Rise of Code Intelligence。
- arXiv：2401.14196；提交历史只有 v1（2024-01-25 14:17:53 UTC）与 v2（2024-01-26 09:23:11 UTC）；v2 为最新版。分类 cs.SE; cs.CL; cs.LG；abs 页无 Comments、无 journal ref。
- 许可：abs 页指向 `licenses/nonexclusive-distrib/1.0/`，不是 CC。
- 基准版本：v2，23 页，1,911,399 B，sha256 `f29f711cb4fc6f7776dd150e16370604d9a4068227b6545d08a44caad7ae6cbe`。
- v1 对照副本：23 页，1,909,074 B，sha256 `366ce88bc7d8cc77287d06bd05f2645862b385b4a8cf3468f69bc11960470798`。
- README 00239 的编号列直接指向 arXiv abs，无本地归档 PDF；本笔记按 v2 阅读。

### v1 与 v2 的差异

逐页文本比对（23 页对 23 页）差异落在 p1、p8、p12、p13、p14：

- p1：仅 arXiv 水印 `v1`→`v2`。
- p8：FIM 构造的第一个哨兵从 `<｜fim_hole｜>` 改为 `<｜fim_start｜>`。v2 与常见 PSM 记法一致；v1 这里的 token 名有误。
- p12：LeetCode 小节新增“已发布 benchmark”的脚注，LeetCode 网址脚注从 3 改为 4；对应 p13/p14 的脚注编号与页内文本随之变化。
- p14：Table 7 的 `1.70`/`51.66` 加了百分号（`1.70%`/`51.66%`），数值不变；同页还有一段文字因 p13 的脚注移动而换行位置变化。
- 两版页数、Table 1–10 的数值与图号一致；没有发现实验数字变化。

## 阅读范围与核对手段

- 已读全文 23 页（含 §1–§6、附录 A 的两个对话案例、附录 B 的训练曲线说明）；文本抽取后逐页阅读。
- 已渲染并核对以下页面（170 dpi）：p1（Figure 1）、p6（Table 1）、p7（Figure 3）、p9（Table 2）、p11（Table 3）、p12（Table 4）、p13（Table 5/6）、p14（Table 7）、p15（Table 8/9）、p16（Table 10）。
- Figure 1 使用 arXiv HTML 的独立资产 `2401.14196v2/figures/PLT.png`（3152×1500），与 p1 渲染图逐项对照一致；Figure 3 从 p7 以 400 dpi 裁剪，clip 为 `(68, 318, 528, 452)`，成品 2557×746。
- Figure 3 的 HTML 资产 `fim.svg` 经 ImageMagick 渲染后三条曲线全部丢失（只剩坐标轴与图例），因此没有使用 SVG 资产，改用 PDF 渲染页裁剪；已按“三张子图标题、坐标轴与刻度、图例、曲线”逐项检查，边界未切到图形或图注。
- 未渲染附录的 Figure 5/6/7；这三张是对话截图与训练曲线，正文没有引用它们，因此没有从中读数。
- 未运行论文代码、未训练模型、未复现实验。

## 复核记录

2026-12-12 初读并核对；无前版笔记。

### 表格与算术

- **Table 3（p11）**：14 个数据行、12 列。逐行复算八语言 Avg 与表内值一致（50.3、44.7、28.3、41.0、64.9、76.5、69.2 等，四舍五入到 0.1）。笔记只摘 7 行、保留 Model/Size/Python/Avg/MBPP 五列，省略 7 行与 7 列已在表前声明。
- **Table 4（p12）**：Avg 40.2 与七列简单平均 41.7 不一致；按 DS-1000 七库题数（Pandas 291、NumPy 220、Matplotlib 155、Scikit-learn 115、SciPy 106、TensorFlow 45、PyTorch 68，合计 1000）加权可精确复现全部 8 行 Avg（如 33B 40.22、6.7B 30.50、CodeLlama-34B 34.28）；权重取自 DS-1000 的 Table 3，不是本文给出的。
- **Table 5（p13）**：Overall 由 Easy(45)/Medium(91)/Hard(44) 加权，DeepSeek 33B 的 57.8/22.0/9.1 加权为 27.8，与表内一致；GPT-3.5 的 46.7/15.4/15.9 加权为 23.3，也一致。
- **Table 6（p13）**：Mean 列与逐语言简单平均不一致：SantaCoder 60.0 vs 69.0；CodeLlama-7B 74.0 vs 69.7；DeepSeek-7B 78.1 vs 80.7；DeepSeek-33B 78.2 vs 81.2；StarCoder、CodeLlama-13B、DeepSeek-1B 对得上。表内 Size 写 1B/7B/33B，正文写 1.3B/6.7B/33B；同一模型的不同写法，按正文的 1.3B/6.7B 理解。
- **Table 7（p14）**：EM 四项 DeepSeek 6.7B 都高于 CodeLlama-7B；ES 的 Java 为 61.77，低于 CodeLlama-7B 的 62.64 与 StarCoder 的 62.57。+Retrieval 的 Java ES 63.18 低于 64.64/64.78；C# ES 63.42 低于 StarCoder 的 65.03。因此笔记把“consistently outperforms”限定为 EM/总体，并给出反例。
- **Table 8（p15）**：七列简单平均与 Avg 一致（65.8、62.0 等），与 Table 4 的按库题数加权口径不同。
- **Table 10（p16）**：HumanEval 列的 44.7/66.1 对应 Table 3 的八语言 Avg，不是 Python 单列（49.4/78.6）；MBPP 列的 60.6/65.4 对应 Table 3 的 Python MBPP。笔记在正文明确写“HumanEval 八语言均值”。
- **Table 1（p6）**：Total 797.92 GB、603,173k 文件、100.00%；正文写 798 GB、6.03 亿文件，一致（Files 的单位是 k）。
- **Table 2（p9）**：三档的层数/宽度/头数/batch/学习率逐格核对，与正文一致。
- **Table 9（p15）**：70+10+7+7+6=100%。

### 图

- **Figure 1（p1）**：左侧雷达图数值与 Table 3 的 6.7B/33B 逐项一致；图中标为 7B，对应正文 6.7B。右侧 LeetCode 柱状图的 DeepSeek 两根柱为 21.1/28.9，对应 Table 5 的 +CoT 行；三个开源基线柱是未加 CoT 的分数，GPT-4-Turbo 虚线取 +CoT 41.8，因此不是同口径对比。笔记在图注中写明这一点。
- **Figure 3（p7）**：三张子图为 HumanEval-Pass@1、HumanFIM-Pass@1、MBPP-Pass@1；图例为 fim_0（绿）、fim_0.5（红）、fim_1.0（蓝）、msp_0.5（青）。100% FIM 在 HumanFIM 上的峰值最高，但训练末期被 50% PSM 反超；它在 HumanEval/MBPP 上最低。50% PSM 在 HumanFIM 与 MBPP 上高于 50% MSP，在 HumanEval 上两者接近并交叉。以上为趋势描述，未做像素读数。
- **Figure 7（p23）**：笔记没有引用，未渲染读点。

### 关键数字回查

- Base 33B 50.3/66.0 vs CodeLlama-34B 41.0/55.2：差值 9.3/10.8 个百分点，原文写 9%/11%。
- Codex 对比：Table 3 的 code-cushman-001（12B）在 Python/C++/Java/PHP/TS/C#/Bash 七列有值（33.5/31.9/30.6/28.9/31.3/22.1/11.7），JS 为 `-`，无 Avg/MBPP；Base 33B 在这七列都更高（56.1/58.4/51.9/44.1/52.8/51.3/32.3），这是摘要说超过 Codex 的依据。
- Instruct 33B 69.2/70.0 vs GPT-3.5 64.9/70.8：HumanEval 均值高 4.3，MBPP 低 0.8；八语言中 TypeScript 67.9 vs 69.1 是另一个反例。
- LeetCode：27.8（+CoT 28.9）vs GPT-3.5 23.3；GPT-4-Turbo 40.6（+CoT 41.8）。
- DS-1000：40.2 vs CodeLlama-34B 34.3；Pandas 25.8 为七库最低。
- FIM Mean：33B 81.2、7B 80.7、1B 70.4；StarCoder 69.7、CodeLlama-13B 75.5。
- CrossCodeEval：EM 四项均高；ES Java 反例；w/o Repo Pre-training 后 Java/TS/C# 下降，Python 基本持平。
- PAL：65.8 vs 62.0，七项均高；Table 8 的 Avg 是七项简单平均，与 Table 4 的按库题数加权不同。
- v1.5：HumanEval 44.7→43.2、MBPP 60.6→60.4；GSM8K 43.2→62.4、MATH 19.2→24.7、MMLU 36.6→49.1、BBH 44.3→55.2、HellaSwag 53.8→69.9、WinoGrande 57.1→63.8、ARC-C 32.5→47.2。

### 2026-12-12 复核（第二轮）

- 基准：重新下载 arXiv 2401.14196v2，1,911,399 B、23 页、sha256 `f29f711c…`，与首轮记录一致；abs 页仍只有 v1/v2，分类 cs.SE; cs.CL; cs.LG，许可 `nonexclusive-distrib/1.0`。
- 快照：本轮修复前 note.md（上一轮交付版）sha256 `c8a8d4fc40010b3f4d3411b7ee3a8b880a607f631366f0b566d700744b1754e1`；独立审计任务给出的快照 `ebfce16c…`，子 agent 报告实际审计的是当时的 `ab7f5959…`（269 行）；本轮修复后 `8b26fa2e…`。审计报告的行号按 `ab7f5959` 版本，按内容重定位到当前版本。
- 核对方式：A–I 全部重查；主 agent 重新渲染 p1/p6/p7/p9/p11–p16，Table 1–10 与 Figure 1/3 回渲染页；独立审计另用 p1/p7 渲染与 Figure 1/3 像素比对，表格只读文本层并做独立算术复算。DS-1000 七库题数取自 arXiv HTML 2211.11501v1 的 Table S2.T3.3.1（Pandas 291、NumPy 220、Matplotlib 155、Scikit-learn 115、SciPy 106、TensorFlow 45、PyTorch 68）。
- 修正：
  1. 作者脚注：把“按姓氏字母序”改为原文 `ordered alphabetically by the name`，不再暗示全体作者按字母序。
  2. Table 6：补上 1B 的 70.4 也高于 SantaCoder 69.0（原笔记只写“高于 StarCoder 与 CodeLlama-7B”，漏了 SantaCoder）。
  3. Table 4：用 DS-1000 七库题数加权精确复现 40.2（33B 40.22、6.7B 30.50、CodeLlama-34B 34.28），并注明 Table 8 的 65.8 是七项简单平均，两个 Avg 口径不同。
  4. FIM 示例：原后缀 `result = ...` 与中间 `result = add(1, 2)` 重叠；改为在前缀 `result = `、中间 `add(1, 2)`、后缀换行处切分，三段不重叠。
  5. FIM 构造：去掉 token 之间的空格，与原文一致；把“三个哨兵 token 额外加入词表”改为“原文只说引入，是否扩词表未明说”。
  6. Figure 3：100% FIM 只在峰值最高，训练末期被 50% PSM 反超；50% PSM 在 HumanFIM/MBPP 高于 50% MSP，在 HumanEval 上接近并交叉。正文、图注、边界三处同步。
  7. Figure 1：补注右图基线柱未加 CoT、GPT-4-Turbo 虚线取 +CoT 41.8，不是同口径对比。
  8. 声称与遗漏：补 Codex/code-cushman-001 对比；补 Instruct 只在 HumanEval/MBPP/LeetCode 三项与 GPT-3.5 对比；补“Pre-Norm/RMSNorm 见 00237”“RoPE 基频设置另列”“CoT 只对 6.7B/33B Overall 有提升”；补 DS-1000 不在去污染列表、GPT-4/GPT-4-Turbo 版本未给、v1.5 不是 FIM/长上下文模型、HumanEval-FIM 与 Single-Line Infilling 是两个基准、HumanEval/MBPP 都用 greedy。
  9. 边界：把“6.7B 追平 34B”统一为“超过 34B”；正文去掉“已在渲染页核对”的过程声明（保留在 audit）。
- 未修/无法核：Table 6 的 Mean 聚合口径、Table 4 的本文权重说明仍未给出；模型权重许可仍无法核验（Hugging Face 超时）；Figure 5/6/7 未渲染（笔记没有引用）。
- 独立审计：子 agent 报告 A–I 全部覆盖；其 B1（漏 SantaCoder）、C1（示例重叠）、F1/F3（峰值与交叉）、E1–E6（Codex、Instruct 分母、Pre-Norm、RoPE 归属、CoT、33B/34B）、G1–G4（去污染四项、GPT-4 版本、v1.5 定位、greedy）均被主 agent 回原文复核后采纳；B2 的 DS-1000 加权由主 agent 用 DS-1000 Table S2.T3.3.1 重算确认；H3（33B 无 CrossCodeEval 与 PAL 65.8 不冲突）与 H4（100% FIM 峰值最好与常规补全最弱不冲突）确认无误。子 agent 另发现 B1/C1 两处笔记自身问题，均已在上面修正；表格数值本身未发现错抄。


## 原文自身的表述张力

1. **v1.5 的继续预训练量**：§5 写“2 trillion tokens”，§6 结论写“2 billion tokens”，相差 1000 倍。两处都没有上下文能排除笔误；笔记按 §5 的 2T 叙述，并在正文标注。
2. **Instruct 规模 33B vs 34B**：§3.7 正文写“DeepSeek-Coder-Instruct 34B”，同段图注（Figure 4）与全文其他位置都是 33B；按 33B 理解，34B 是笔误。
3. **Table 6 的 Mean 与逐语言值不一致**：见上。依赖 Mean 列得出的“1.3B 超过 StarCoder/CodeLlama”在逐语言简单平均下并不成立（CodeLlama-7B 简单平均 74.0 > 70.4）；原文没有说明 Mean 的聚合口径。即使按表内 Mean，1B 的 70.4 也低于 CodeLlama-13B 的 75.5，高于 SantaCoder 的 69.0、StarCoder 与 CodeLlama-7B 的 69.7；原文 §4.2 说“outperforms ... CodeLlama”时没有限定规模。
4. **Table 6 的 Size 写法**：表内 1B/7B/33B，正文 1.3B/6.7B/33B；同一模型的两套写法。
5. **Table 7 的“consistently outperforms”**：EM 全胜，ES 的 Java 有反例；+Retrieval 的 Java/C# ES 也不是全胜。原文没有把结论限定到 EM。
6. **Table 7 的粗体**：+Retrieval 的 C# ES 63.42 被加粗，但 StarCoder 的 65.03 更高；粗体规则与“最高值”不一致（本笔记没有依赖粗体下结论）。
7. **Table 4 的 Avg**：40.2 不是七列简单平均 41.7；按 DS-1000 七库题数加权可复现 40.2（权重取自 DS-1000，不是本文给出的）。
8. **Table 10 的 HumanEval 口径**：44.7/66.1 是八语言均值，不是 Python 单列；表头只写 HumanEval，容易与 Table 3 的 Python 列混淆。
9. **“Base 33B across all benchmarks”**：33B 出现在 Table 3/4/8；Table 7（跨文件）只测 6.7B，不能支持“所有基准”的说法。
10. **Figure 1 的标签**：左图写 DeepSeek-Coder-7B，数值对应 6.7B；右图 DeepSeek 柱是 +CoT 的 21.1/28.9，不是 Table 5 的无 CoT 行。图注没有说明这两点。
11. **CoT 的非单调性**：GPT-3.5 Easy 46.7→42.2、DeepSeek 1.3B Hard 4.5→2.3，但 Overall 不变或上升；原文推荐 CoT 时没有区分子集。
12. **v1.5 的“代码基本保持”**：HumanEval −1.5、MBPP −0.2（相对最终 DeepSeek-Coder 6.7B）；原文没有给 v1.5 与初始化用的 DeepSeek-LLM-7B 的同表对比，“保持”的参照点不明确。
13. **引言的 CodeLlama-33B**：§1 写 `such as CodeLlama-33B`，但 CodeLlama 系列与 Table 3 都是 34B；本文按 34B 理解，33B 是笔误。

## 核对凭据

- v2 PDF：1,911,399 B，23 页，sha256 `f29f711cb4fc6f7776dd150e16370604d9a4068227b6545d08a44caad7ae6cbe`；`%%EOF` 存在。
- v1 PDF：1,909,074 B，23 页，sha256 `366ce88bc7d8cc77287d06bd05f2645862b385b4a8cf3468f69bc11960470798`。
- 渲染：pymupdf 170 dpi 整页 PNG（p1/p6/p7/p9/p11/p12/p13/p14/p15/p16）；Figure 3 单独 400 dpi 裁剪，clip `(68, 318, 528, 452)`，成品 2557×746。
- Figure 1 资产：`https://arxiv.org/html/2401.14196v2/figures/PLT.png`（3152×1500，700,199 B）；Figure 3 资产 `.../fim.svg`（75,896 B）仅用于确认图例/子图，未用于成品（ImageMagick 丢曲线）。
- DS-1000 七库题数：`https://arxiv.org/html/2211.11501v1` 的 Table S2.T3.3.1（Pandas 291、NumPy 220、Matplotlib 155、Scikit-learn 115、SciPy 106、TensorFlow 45、PyTorch 68，合计 1000）；DS-1000 的 PDF 副本下载不完整，未用。
- arXiv abs：`https://arxiv.org/abs/2401.14196`，提交历史只有 v1/v2；许可路径 `licenses/nonexclusive-distrib/1.0/`。
- 代码仓库：`https://github.com/deepseek-ai/DeepSeek-Coder`，API 返回 MIT、创建 2023-10-20、默认分支 HEAD `2f9fd85927c669dae3c0fbb2d607274023af243e`（2025-11-11 UTC）、约 24,425 stars（2026-12-12 查询）。仓库 `updated_at` 不是代码更新时间，这里只记 HEAD 与 pushed_at。
- Hugging Face 模型卡：本次 `curl https://huggingface.co/api/models/deepseek-ai/deepseek-coder-33b-instruct` 返回 000/无文件，未能核验模型权重许可；笔记只写“原文未点名具体协议”，没有把代码仓库 MIT 当成模型许可。

## 工程实现与外部资料

- **依赖排序的复杂度**：Algorithm 1 对每对文件调用 `HASDEPENDENCY`，单仓库是 $O(n^2)$；论文没有给仓库规模上限、超时策略或依赖解析的准确率。正则只覆盖 `import`/`using`/`include` 一类写法，动态导入与宏不处理。
- **仓库级去重**：把仓库拼接后作为一个样本做近重复去重；具体近重复算法沿用前作，原文没有给哈希/阈值。这样做的代价是“整个仓库被判定重复就整仓丢弃”，但保留了仓库结构。
- **训练框架**：HAI-LLM（High-Flyer），tensor parallelism + ZeRO data parallelism + PipeDream pipeline parallelism；A100/H800 集群，每节点 8 卡，NVLink/NVSwitch，InfiniBand。没有 GPU 数量、GPU 小时、吞吐或成本。
- **推理/补全**：论文推荐 6.7B 用于代码补全，强调它在效率与准确率之间平衡（Table 6 的 33B Mean 只高 0.5）；这是作者基于 Table 6 的建议，不是延迟/成本实测。
- **外部资料**：StarCoder 的过滤规则、FIM（Bavarian 等）、位置插值（Chen 等）、GQA、MultiPL-E、CrossCodeEval、PAL 按原文引用理解；DS-1000 的七库题数取自其 arXiv HTML Table S2.T3.3.1，用于复算 Table 4 的加权 Avg。
- **模型许可**：论文只说“permissive license that allows for both research and unrestricted commercial use”，没有点名协议；代码仓库 MIT 已核，模型权重许可未核。

## 迁移索引

- 无。本笔记为首次生成，没有从旧目录迁移的内容。
