# 复核档案：DeepSeek-Coder-V2（00242）

## 来源与版本
- 条目：arXiv:2406.11931v1，*DeepSeek-Coder-V2: Breaking the Barrier of Closed-Source Models in Code Intelligence*，DeepSeek-AI，2024-06-17。
- 提交历史（abs 页）只有 `[v1]`；arXiv API 的 entry `updated` 与 `published` 均为 2024-06-17T13:51:35Z。
- 本次阅读的 PDF：`https://arxiv.org/pdf/2406.11931v1`，396,316 B（与 `Content-Length` 一致），19 页，文件尾 `%%EOF`。
- SHA-256：`de4e77c86e6320ff0974aac3825133540fa7ddc31da79e0d8a353dc6264549a3`。
- 许可：abs 页 view license 指向 `licenses/by/4.0/`。
- 抓取与阅读日期：2026-12-13。arXiv 论文不归档 PDF，临时文件在 `~/tmp/deepseek-coder-v2/`。

## 阅读范围与核对手段
- 全文 p.1–19 已读：正文 §1–§5（p.2–15）、参考文献（p.15–18）、附录 A 语言列表（p.19）。
- 表格：Table 1（p.4）、Table 2（p.5）、Table 3（p.8）、Table 4（p.9）、Table 5（p.10）、Table 6（p.11）、Table 7（p.12）、Table 8（p.13）、Table 9（p.13）、Table 10（p.14）逐张对照 PDF 文本层与渲染页。
- 图：Figure 1（p.1）、Figure 2（p.6）、Figure 3（p.7）。Figure 1 的柱顶标签用 `page.get_text('words')` 的 bbox 复核（SWE-Bench 组标签 x≈455.6–488.0、y≈671–705）；Figure 3 裁剪见「核对凭据」。
- 未做：未运行代码、未复现训练或评测；未核验 GitHub 仓库 `https://github.com/deepseek-ai/DeepSeek-Coder-V2` 的当前状态（论文只把它作为资源入口）。
- 未从图中读取像素级端点数值：Figure 3 用 PDF 矢量折线的顶点核对（蓝/橙各 11 个采样点，右图第 200 步两点 y 同为 286.6，其余 23 点橙色更高），正文据此写「除该点重合外其余更高」；Figure 2 用热图像素颜色确认各格为色标顶端（10）。

## 复核记录
- **第 1 轮（2026-12-13，生成）**：首次生成笔记。核对了全部 10 张表与 3 张图的位置、表值与正文引用；复算了 Table 3 的 Average 列、代码 token 总量与重复轮数。**本轮对 Table 1 的 8 语言均值复算写错**（写成「与表值一致」），已在第 2 轮修正。
- **第 2 轮（2026-12-13，独立审计 + 修复）**：基准 arXiv:2406.11931v1（sha256 `de4e77c86e6320ff0974aac3825133540fa7ddc31da79e0d8a353dc6264549a3`）；修复前 `note.md` sha256 `547c6456d9496b74cf7e9a687dd045355f650d5502284a4355042b39039eee02`，修复后 `07f7abe0c8059c4b1631bec2d4725e0891525bf4efe8d12558cca40518820594`。独立审计按 A–I 逐项核对，主 agent 逐条复验后修复 19 项并加注 1 处（DeepSeek-Coder 语言数）：
  1. `whole format` 不再单独归给 SWE-bench，改为「Table 7 前只写 whole format，覆盖范围未定义、未说明是否 agent」；
  2. 主表补 Defects4J 行；结果节补 Defects4J 与 CRUXEval；
  3. 「本文没有独立消融」改为「236B 没有架构/组件消融，1B 只有新代码语料消融（Table 1）」；
  4. 「所有架构/训练结论来自 V2」改为「架构与主要配方沿用 V2，本篇有 §3.2 的稳定性观察」；
  5. Table 1 的 Avg 加注：表值 31.2，按 8 语言复算 30.8，二者不一致；
  6. 知识型指标归因收窄到 16B 的 TriviaQA（原文用 `amount of web data`），并补 MMLU/C-Eval 上升、16B 开放生成三项上升、AGIEval/CLUEWSC 回落；
  7. MLA 补 query 压缩路径（Eq 12–14）、q/k 拼接符号、`n_h/l`、每层 `512+64=576` 缓存；修正「推理只缓存 c^KV」；
  8. 「评测都是单次 greedy」改为按基准限定（HumanEval/MBPP、RepoBench、数学写明 greedy，其余未说明）；
  9. 辅助平衡损失标明「按 V2 架构，本篇未重述」；
  10. 「并行系统、训练成本外推给 V2」改为「本篇未报告」；
  11. Table 10 的对比对象改为 DeepSeek-V2 / V2-Lite Chat（原文两列都有）；
  12. 「原文未说明为何选 4.2T」改为「原文只说为保持通用语言能力，未解释切点」；
  13. FIM 与 16B 单行 infilling 的因果改为「作者称 FIM 有利；原文未把这归因于 FIM」；
  14. 数学 10% 的动机改为「原文未单独解释」；
  15. 「训练时照常算完整多头注意力」改为「仍按完整多头注意力计算（K/V 由 c^KV 展开）」；
  16. 「128K 内稳定」改为「表现良好」（原文 `performs well`）；
  17. 补 YaRN 一句话定义，并把符号改为 $s_{\mathrm{YaRN}}$ 等，避免与 MoE 的 $s_{i,t}$ 冲突；
  18. 主表说明改为「表值为原文报告值，只有 Average 做口径复算」；
  19. 局限的反例句补 Claude/Gemini 并标明出自 §1.1，避免只对 GPT-4-Turbo 成立。
- **未修项**：DeepSeek-Coder 的语言数，本文 p.2 写 86，DeepSeek-Coder 原文（2401.14196v2 p.2）写 87；已在 note 加注为计数差异，未改任何一方数字。未核验 GitHub 仓库状态，未复现训练/评测。
- **未采纳的审计建议**：审计建议补 Eq (12)–(14) 的公式块；主 agent 改为在正文用一句话说明 query 压缩与 $q^R$ 的来历，避免背景节过长。其余建议均采纳。
- 历史快照：第 1 轮 `547c6456…`，第 2 轮修复后 `07f7abe0…`。

## 原文自身的表述张力
1. **「seven additional languages」实际列了 13 种**（p.8）：C++、Java、PHP、TypeScript、C#、Bash、JavaScript、Swift、R、Julia、D、Rust、Racket。Table 3 也确实给出这 13 种 + Python 共 14 列。
2. **贡献 bullet 称「outperforms GPT4-Turbo, Claude 3 Opus, and Gemini 1.5 Pro in both coding and mathematics tasks」**（p.2 §1.1），但存在反例：SWE-bench 12.7 vs GPT-4-Turbo 18.3 / Gemini 19.3；LiveCodeBench 43.4 vs 45.7；USACO 12.1 vs 12.3；CRUXEval-I 70.0 vs 75.7；CRUXEval-O 75.1 vs 82.0。摘要的措辞是「comparable to GPT4-Turbo」，与 bullet 的「outperforms」强度不同。
3. **摘要称相对 DeepSeek-Coder-33B 在「reasoning and general capabilities」上显著提升**（p.1），但正文的通用能力对比（Table 10，p.14）只有 DeepSeek-V2 / V2-Lite Chat，没有 DeepSeek-Coder-33B 的通用指标；与 33B 的对比只出现在代码类表（Table 3/5/6/7/8）。
4. **「highest scores in Java and PHP」（p.8）是并列最高**：Java 82.3% 与 GPT-4-1106 的 82.3% 相同；PHP 79.5% 与 GPT-4o 的 79.5% 相同。
5. **Figure 1 与 Table 7 的 Gemini SWE-bench 不一致**：图内标签 18.7（p.1），表值 19.3（p.12）。
6. **Table 7 的正文把方法名写成「DeepSeek-Coder-Instruct」**（p.12），但引用的 21.0 / 12.7 / 73.7 三个数字都属于 DeepSeek-Coder-V2-Instruct。
7. **Table 6 的「StarCoder⁶」没有对应脚注文本**：p.11 只出现脚注 5、7、8，脚注 6 的正文缺失（PDF 文本层与渲染页均如此）。
8. **SFT 数据量自相矛盾**（p.6）：先写指令集为 `300M tokens`，紧接着写「a batch size of 1M tokens and 1B tokens in total」。若按 1B 总量理解，则 300M 数据集要过 3 轮以上，但原文未说明。
9. **§1 的「improvements of 6.7% and 9.4%」是百分点**：HumanEval 30.5→37.2（+6.7 pp）、MBPP 44.6→54.0（+9.4 pp），不是相对提升。
10. **Table 4 正文称「places it second overall」**（p.9），但 43.4% 与 GPT-4o 并列，严格说是并列第二、仅次于 GPT-4-Turbo 的 45.7%。
11. **Average 列的聚合口径未说明**：按表内 14 个 HumanEval 语言列 + MBPP+ 共 15 项等权复算，GPT-4o 76.4、Claude 70.8、Gemini 68.9、Codestral 63.2、DS-Coder-V2 75.3 均可复现；GPT-4-Turbo 复算 72.5，表值 72.3，差 0.2 pp。
12. **Table 2 两行都写 `4.2T+6T`**，而 Table 10 给出 V2 Chat 8.1T、V2-Lite Chat 5.7T：说明两个代码模型都从各自底座的 4.2T 中间 checkpoint 分叉，而不是从已发布终版继续；原文未解释为何选 4.2T，也未说明 16B 的 4.2T checkpoint 与 V2-Lite 5.7T 训练计划的关系。
13. **「first open-source model that surpasses 10% on SWE-bench」**（p.2）无法在本文范围内核验（没有同期开源模型清单与协议对照）；且 Table 7 前只写 `whole format`，没有定义它覆盖哪些修复基准、也没有说明是否使用 agent/scaffold，与后来的 agent 式结果比较时口径不同（读者判断）。
14. **代码语料量与 token 预算相容但意味着多轮重复**：6T × 60% ≈ 3.6T 代码 token，语料 1,170B，约 3.1 轮；§2 未说明采样/重复策略（本笔记推算）。
15. **Figure 1 使用双纵轴**：左轴 50–100 对应 HumanEval/MBPP+/MATH/GSM8K，右轴 0–80 对应 Aider/LiveCodeBench/SWE-Bench；跨组比较柱高会误读。
16. **Table 1 的 Avg 与 8 语言均值不一致**：(36.0+34.8+31.7+27.3+37.7+34.2+6.3+38.5)/8 = 30.8125，表值 31.2；baseline 26.7 与 2T 的 32.06→32.0 可复现，只有 1T 行对不上，原文未说明 Avg 的口径。
17. **DeepSeek-Coder 的语言数在两篇论文间差 1**：本文 p.2 写 `from 86 to 338`；DeepSeek-Coder 原文（2401.14196v2, p.2）写 `sourced from 87 programming languages`。原因未说明，笔记按本文写 86 并加注。
18. **`whole format` 的作用范围未定义**：p12 Table 7 前只有一句 `For DeepSeek-Coder-V2 models, we use whole format to evaluate.`，没有说明它覆盖 Defects4J、SWE-bench、Aider 中的哪些，也没有 agent/scaffold 说明；不要把它单独归给 SWE-bench。

## 核对凭据
- 渲染：`pymupdf`（conda 环境）`get_pixmap(dpi=170/200)` 输出整页；Figure 1 局部 600 dpi 读标签；Figure 3 局部 400 dpi。
- Figure 3 裁剪：PDF 文件页 7（1-based），`clip = Rect(80, 216, 520, 370)`，dpi 400 → 2445×856；成品 `assets/fig3-rl-signal.png`。已检查：无相邻段落文字混入（首次裁剪 `y0=200` 带入上一段尾行，已改为 216）；两个面板标题、图例、纵轴 `Pass@1`、横轴 `Steps` 均在框内；底边留有空白，未切到 `Steps`。
- Figure 1 标签核对：`get_text('words')` 中 SWE-Bench 组的五个数字为 12.7、18.3、18.7、11.7、2.7（x≈455.6、463.5、471.3、479.3、488.0），与 Table 7 的 12.7、18.3、19.3、11.7、2.7 只差 Gemini 一项。
- Figure 3 矢量核对：`page.get_drawings()` 取 p.7 折线的 `'l'` 顶点（蓝 compiler、橙 reward 各 11 个采样点）。右图 x=373.9 处两条线 y 均为 286.6；其余 23 点橙色 y 更小（值更高）。SFT 绿线左图 y=319.0、右图 y=323.3；compiler 首点 325.3/339.1（低于 SFT），reward 首点 277.2/304.1（高于 SFT）。
- Table 1 平均分复算（8 语言等权）：baseline 213.8/8 = 26.7（与表值一致）；1T 246.5/8 = 30.8，表值 31.2（不一致）；2T 256.5/8 = 32.06 → 32.0（一致）。
- Table 3 Average 复算：见上文第 11 条。
- 语料加总：821B（代码）+ 185B（代码相关文本）+ 70B（网页代码）+ 94B（GitHub 源码）= 1,170B，与 §2 一致。
- 否定性检索：`exponential normalization` 在全文只出现 1 次（p.5 §3.2），无定义；`seven additional` 在 p.8 只出现 1 次；`1B tokens` 在 p.6 只出现 1 次。
- 页码索引：Table 1 p.4；Table 2 p.5；Figure 2 p.6；Figure 3 p.7；Table 3 p.8；Table 4 p.9；Table 5 p.10；Table 6 p.11；Table 7 p.12；Table 8/9 p.13；Table 10 p.14；References p.15–18；Appendix A p.19。
- 交叉 PDF：DeepSeek-V2 v5（52 页，sha256 `f149f9c09aa8b46ce6a740a255a99b7cc2317ac5b065989339919b7e6c329c9b`）用于 Eq (9)–(11)/(14)–(17)/(20)–(22) 与维度；DeepSeek-Coder v2（23 页，sha256 `f29f711cb4fc6f7776dd150e16370604d9a4068227b6545d08a44caad7ae6cbe`，经 alphaXiv 镜像获取）用于 87 语言核对。

## 工程实现与外部资料
- 模型：16B 总参 / 2.4B 激活（对应 V2-Lite），236B / 21B（对应 V2）；均为 MoE。
- 训练：4.2T 续训 6T，共 10.2T；AdamW（β₁ 0.9、β₂ 0.95、wd 0.1），cosine，2,000 步 warmup，降至初始 LR 的 10%。
- 长上下文：YaRN `s=40, α=1, β=32`；32K/1,152×1,000 步 → 128K/288×1,000 步；长上下文数据上采样比例未给。
- 对齐：SFT 300M token 数据集、1M token batch、LR 5e-6、100 步 warmup；RL 约 40k prompt；奖励模型在编译器数据上训练；GRPO 无 critic。
- 未报告：训练成本（GPU 小时/美元）、吞吐、显存、并行策略（16 路 pipeline / 8 路 expert parallel 等细节只在 V2 中）。
- 外推注意：Coder-V2-16B 的分层配置、专家数等未在本篇给出；笔记只写「对应 V2-Lite」，不把 V2 的 60 层/160 专家数字套到 16B 上。

## 迁移索引
- 新建笔记，无迁移。
- README 行：00242，回写笔记单元格为 `[笔记](./notes/papers/2406.11931-v1-deepseek-coder-v2/note.md)`。
- 站点构建：笔记目录含 `assets/fig3-rl-signal.png`（1 张图），无表格外的原始 `<img>`。
