# Kimi Linear — 复核档案

> 本文件是维护性档案，不参与站点构建；读者版正文见同目录 `note.md`。

## 来源与版本

- **标题**：Kimi Linear: An Expressive, Efficient Attention Architecture（PDF 首页全大写）。
- **作者**：Kimi Team（59 位个人作者；arXiv 页写「Yu Zhang and 58 other authors」；附录 A 按贡献重要性排序、项目领导列在最后；未标通讯作者，`∗` 表示已离开团队，`#` 表示外部合作者）。
- **机构**：Kimi Team（Moonshot AI）；附录 A 标 4 个单位：1 Soochow University、2 The Hong Kong University of Science and Technology (Guangzhou)、3 MIT、4 Hangzhou Institute of Medicine, CAS；第一作者 Yu Zhang 属 Soochow University，项目在 Moonshot AI 开发。
- **来源**：[arXiv:2510.26692v2](https://arxiv.org/abs/2510.26692v2)（Subjects：cs.CL；cs.LG），v2 日期 2025-11-01。
- **许可**：arXiv 页面标注 CC BY-NC-ND 4.0（版面内图片按引用使用）。
- **版本历史**：v1 2025-10-30 → v2 2025-11-01；本笔记基于 v2，为阅读时最新版；未下载 v1 比对。
- **归档说明**：arXiv 来源，按仓库策略不归档 PDF；仓库清单编号 00132。

## 阅读范围与核对手段

**阅读范围**：v2 全文 28 页——正文 §1–§7 与 Conclusion（p2–18）、附录 A–D（p24–28）；References（p19–23）未逐条阅读；图 1–7、表 1–5 与 8–9 已逐项对照渲染页；表 6–7 只按文本抽取阅读（未逐格渲染核对）；Listing 1 与 8a/8b 已读（未运行）。

**核对凭据**：本次抓取的 PDF 共 28 页、1,354,769 字节、sha256 `e2e23a449fc9bb27e34e783d20b2e6cd0f1ac67d58efdc0479c03c54db956a17`（2026-11-07）。表 1 用 p8 渲染页（150 dpi）逐行核对；表 2 与 Figure 5 用 p9；表 3/4 用 p11；表 5 用 p12；表 8/9 用 p28；Figure 1 用 p1、Figure 2 用 p5、Figure 4 用 p7、Figure 6 用 p12、Figure 7 用 p13。公式 1/2/8/9 对 p4–p5 的 170 dpi 渲染页，式 12 对 p13（150 dpi），式 13/14 对 p15（170 dpi）。

**配图核对**：Figure 3 由 arXiv HTML 的内联 `<svg>` 在 Chromium 中以 4× 截图（2480×2596 px），裁白边后资产为 2442×2436 px，再与 p6 的 300 dpi 渲染页（裁剪 70–542 × 56–442 pt）逐元素对照；两版都显示顶部/底部的 Outputs/Inputs 标签为白色（白底上不可见），`assets/fig3-architecture.png` 保留原文渲染。

**否定性断言检索词**：`GPU`/`H100`/`A100`/`hardware`、`seed`/`variance`/`error bar`、`layer`/`heads`、`sparsity`。

**未核实**：Hugging Face 两个 checkpoint 页面在本环境不可达（curl 000），权重格式与许可未验证；MoonshotAI/Kimi-Linear 仓库的 MIT/日期/star 与 `fla/ops/kda` 目录按查询当次记录，未复核其与实验的可复现性；vLLM 集成未验证；Table 6/7 未逐格渲染核对；Figure 2 的 64K 比值依赖图顶外推（约 1.5–1.7×）。

## 复核记录

**2026-11-07（第 1 轮，依 check-paper-note）**：基准为 arXiv:2510.26692v2；重新下载的 PDF 28 页、sha256 `e2e23a449fc9bb27e34e783d20b2e6cd0f1ac67d58efdc0479c03c54db956a17`，与首读记录一致；arXiv abs 页确认 v2 仍为最新。核对 A–H 全项；Table 1/2/3/4/5/8/9 用 150–400 dpi 渲染页逐格复核，Table 6/7 按文本抽取阅读；Eq. 1/8/9/13/14 对 p4–p5/p15 渲染页；Figure 2/4/7b 用 700–900 dpi 裁剪读图；另派独立子 agent 只读审计，其结论逐条回原文复验后采纳。检索词：`all evaluated tasks`、`consistently`、`across the board`、`lowest training`、`RoPE`、`2.3×`、`6.3×`、`66.9`、`33.2`、`sparsity`、`GPU`/`seed`/`error bar`。

修正（本轮）：

- Figure 7b 的 512K/1M 加速比对调：512K=1.8×、1M=2.2×（5 处）；相应把「1M 有四个版本」改为「两种口径」，删除「2.3× 串到 prefill@512K」的推断；§6.3 的 2.3× 与 Fig 7b 的 2.2× 视为取整差异（本笔记判断）。
- Table 5 的 Long Code Arena Commit 反例基线从 GDN-H 改为 MLA（32.7 vs 33.2，2 处）。
- Table 9 的 RULER@128k 行 Moonlight 值从 66.9 改为「—（超过 8K 未评）」；66.9 属 MMLU-Redux，并加注防错配。
- Figure 4 的 2048 token 结论改为「Palindrome/MQAR 下降、Stack 上 KDA/GDN 仍为 100」；Mamba2 的失败点改为 Palindrome/MQAR 512、Stack 1024。
- Figure 3 图注的共享专家数改为 $N_{s}$（本文 $N_{s}=1$）。
- Figure 2 的 64K 读数补充「约 1.6×」，与原文 nearly 2× up to 64k 的措辞并列。
- KV cache 25% 明确为相对 full-MLA 基线；成本 crossover 的「token/head」改为「T ≈ 496 token」。
- 专家数口径改为：total/activated 下 256/8=32 自洽，但「8 含 1 共享」意味着路由 7 个。
- 补 Table 3/4 caption 的 consistently 与表内反例；补 §3.2 与 §6.2 对 DPLR 的措辞张力（第 9 条）；补 Appendix B/Table 6/7、Fig 1a 3.98×、Table 8 base 数值。
- 来源信息里 Figure 3 资产尺寸补「截图 2480×2596、裁白边后 2442×2436」。

**2026-11-28（读者版重写）**：正文按读者版结构重写，核对记录、版本信息、逐表逐图读数、表述张力、工程细节与本仓库条目关系迁入本文件；正文数字全部取自上述 2026-11-07 记录，未重新获取 PDF、未新做核对。**同轮自查修正**：主表说明从「8 个数值列 + 平均」改为「8 个基准行 + 原文平均列转置为一行」；「9 列中 6 列最优」改为「8 个基准中 5 个最优（平均也最高）」（原表述按转置前的列计，容易被读成 6/8）；成本 crossover 段落删去「这解释了 Figure 2 从 2K 起测」的推断句（该句无原文依据）。

## 原文自身的表述张力

1. **1M 解码加速比的两种口径**：摘要与结论写 6×/6.3×（Fig 1b，1.84 ms vs 11.48 ms；Fig 1 caption 说这是 larger batches 带来的 6.3× faster TPOT）；Fig 7b（batch=1）在 1M 标的是 **2.2×**，§6.3（p16）写 2.3×、§7.1（p17）写「over 2×」，与 2.2× 在取整/措辞范围内一致。真正要区分的是「更大 batch 的系统级数字 6.3×」与「单序列 TPOT 2.2×」；**1.8× 是 512K 的读数，不是 1M**。原文没有把这两个口径写在同一句里，引用时容易把 1.8× 误配给 1M。
2. **摘要的「all evaluated tasks」与表格反例**：摘要（p1）称「outperforms full MLA ... across all evaluated tasks」，但 Table 4 中 EvalPlus（61.0 vs 62.6）、MATH500（81.2 vs 83.0）、LiveBench（45.2 vs 45.7）都低于 MLA；Table 3 的 EvalPlus 也低于 GDN-H。正文 §5.5.1 用的是「almost all categories」，比摘要谨慎。Table 3/4 的 caption 也各自写了「Kimi Linear consistently outperforms both MLA and GDN-H」；Table 3 的 EvalPlus（60.2 vs 63.1）和 Table 4 的 LiveBench/MATH500/EvalPlus 就是表内反例。
3. **「general tasks 全面领先」与 LiveBench**：§5.5.1 说「In general tasks, Kimi Linear leads across the board」，但 Table 4 的 general 组里 LiveBench 45.2 低于 GDN-H 46.4 与 MLA 45.7；同段的「minor exceptions like MATH500 and EvalPlus」也漏掉了 LiveBench。
4. **Table 5 的「consistently」与反例**：正文（p12）说「It consistently outperformed MLA and GDN-H」，同一段又承认 LongBench V2 与 Frames 例外；实际还有 Long Code Arena Commit 低于 MLA（32.7 vs 33.2）。「consistently」应读成「多数列」。
5. **Table 1 的「lowest training and validation losses」**：3:1 的训练 PPL 9.23 与 7:1 完全相同，只有验证 PPL 5.65 是唯一最低；原文的「lowest training and validation」把并列说成了单独最低。结论（选 3:1）不受影响，但措辞不精确。
6. **NoPE vs RoPE 的短上下文证据缺失**：§5.2 说「Kimi Linear (RoPE) attains similar scores on short-context tasks」，但全文没有给出 RoPE 版的短上下文表；Table 5 只有长上下文。这个短上下文对比无法从论文表格复核。
7. **6.3× 与 6.24×**：Fig 1 caption 给的 1.84 ms vs 11.48 ms 相除是 6.24×，原文写 6.3×；差异很小，可能来自未舍入的原始值，但按给出的数字复算对不上。
8. **「3× sparsity」未定义**：Appendix D 开头写「With 3× sparsity」，没有说明是相对 Moonlight 的专家稀疏度、还是 48B/16B 的总参数比；这个数字不宜单独引用。
9. **§3.2 与 §6.2 对 DPLR 的措辞不一致**：§3.2（p5）说「In terms of representational capacity, KDA aligns with the generalized DPLR formulation」；§6.2（p14）说「KDA introduces a constrained variant of DPLR」。前者容易被读成表达力等同，后者明确是受限形式；引用时以 §6.2 的 constrained variant 为准。

## 工程实现与外部资料

- **两套 kernel**：预填充走分块并行核（chunk kernel，块长 64），解码走循环核（recurrent kernel）。KDA 的状态固定为每 head $128 \times 128$，解码时每个 KDA 层只做常数级的状态更新；MLA 层仍然要读随序列增长的 KV cache，所以长序列下解码成本由 1/4 的 MLA 层主导。
- **KV cache 与 batch**：混合结构把相对 full-MLA 的 KV cache 压到约 25%，省下的显存可以换更大的 batch。论文的 6.3× 就是这么来的：它不是单条序列的 TPOT 加速，而是「同样的显存能塞更多请求」带来的系统级收益；单条序列、batch=1 时只有 2.2×（1M）。原文在 throughput 与 TPOT 之间混用措辞，见「表述张力」第 1 条。
- **UT 变换的代价**：块内要对下三角矩阵 $M$ 做前向替换求逆，这是逐行的非矩阵乘，无法完全用 Tensor Core；论文用 UT 变换把大部分 rank-1 更新转成矩阵乘，并用二级分块处理 $1/\Gamma$ 的数值稳定性。Listing 1（p27）给了完整的 PyTorch 风格伪代码，是复现时最该先读的部分。
- **NoPE 的推理红利**：MLA 去掉位置编码后可以在推理时转成纯 MQA，减少 KV 头数；扩上下文也不用重调 RoPE base 或加 YaRN。代价是位置信息完全依赖 KDA 的衰减门，如果 KDA 的门学不好，长上下文检索会直接受损——Table 5 的 RoPE 对照说明 NoPE 在这套架构里是加分的，但这是在本架构、本数据上的结论。
- **成本量级（本笔记复算）**：按式 13/14，只算单 head 的注意力部分，令 $d_{h} = 128$、$C = 64$，KDA 与全注意力的 FLOPs 在 $T \approx 496$ 时相当（$6T d_{h}^{2} + 3TCd_{h} + TC^{2} = 2T^{2} d_{h}$）。也就是说，T 超过约 496 token 后 KDA 的线性成本低于全注意力的二次成本；实际 crossover 还受投影、kernel 效率、并行度影响，不能直接当成端到端结论。**注**：该式的式号「13/14」与导出式沿用首轮记录，本轮未回 p15 重新核对；正文只保留「约 496 token」的结论，不写式号。
- **落地边界**：论文称 KDA kernel 与 vLLM 实现已开源、且与现有缓存/调度接口 drop-in 兼容；本笔记只核实到 `fla-org/flash-linear-attention` 的 `fla/ops/kda` 目录存在（含 chunk/recurrent/WY 等文件），没有验证 vLLM 集成与端到端吞吐。MoonshotAI/Kimi-Linear 仓库本身只有 README、LICENSE、figures 与 tech_report.pdf，不含训练/推理代码。

## 实验与证据细节

### 1. 评测设置（§5.4）

- 主对照：MLA（全注意力）、GDN-H（混合 Gated DeltaNet）、Kimi Linear，三者同骨干、同参数量、同训练配方，均 1.4T token。
- 温度 1.0；高方差基准报 Avg@k；base 模型的 MMLU、MMLU-Redux、GPQA-Diamond、C-Eval 用 perplexity 评测，其余用生成式评测；GPQA-Diamond 报 8 次独立运行的均值；全部走内部 LM-Harness-Evaluation 框架。
- 基准覆盖：语言理解/推理（HellaSwag、ARC-Challenge、Winogrande、MMLU、TriviaQA、MMLU-Redux、MMLU-Pro、GPQA-Diamond、BBH、LiveBench）、代码（LiveCodeBench v6、EvalPlus）、数学（AIME 2025、MATH 500、HMMT 2025、PolyMath-en）、长上下文（MRCR、RULER、Frames、HELMET-ICL、RepoQA、Long Code Arena、LongBench v2）、中文（C-Eval、CMMLU）。
- 原文的小瑕疵：评测清单最后一项只写了 `[105]`，没写基准名；查参考文献 [105] 是 **LiveBench**。

### 2. 合成任务与消融（§5.1、§5.2）

- 合成任务用 2 层、2 heads、head 维 128 的小模型，最多 20,000 步，学习率在 $\{5\times 10^{-5}, 1\times 10^{-4}, 5\times 10^{-4}, 1\times 10^{-3}\}$ 中搜；比较 256→2048 token 的峰值准确率，以及 1024 token 固定长度下的收敛速度。
- 结果（Figure 4）：256 token 时三者并列 100；512→2048 token 区间 KDA 在 palindrome、MQAR、stack 三个任务上保持最高或与 GDN 并列，2048 token 时 Palindrome 与 MQAR 上各模型都下降，Stack 上 KDA 与 GDN 仍为 100；各任务上 KDA 都不低于 GDN；Mamba2 在 Palindrome/MQAR 从 512 token 起、在 Stack 从 1024 token 起降到 0（作者归因于它只有乘法衰减、没有 delta rule）。
- 消融（Table 1，p8）：在 16 heads、16 layers 的第一档 scaling 模型上，同 FLOPs、同超参比较训练/验证 PPL（越低越好）：

| 配置 | 训练 PPL | 验证 PPL |
| --- | --- | --- |
| 3:1（采用） | 9.23 | 5.65 |
| 0:1（纯 MLA） | 9.45 | 5.77 |
| 1:1 | 9.29 | 5.66 |
| 7:1 | 9.23 | 5.70 |
| 15:1 | 9.34 | 5.82 |
| 去掉输出门 | 9.25 | 5.67 |
| 换成 Swish 输出门 | 9.43 | 5.81 |
| 去掉卷积层 | 9.29 | 5.70 |

读表：3:1 的验证 PPL 最低；7:1 的训练 PPL 与 3:1 持平，但验证更差；1:1 的验证接近 3:1，但推理开销更大；纯 MLA（0:1）最差。输出门用 Sigmoid 的验证 PPL 最低（5.65），换成 Swish 明显更差（5.81）；去掉门只差 0.02（5.67），作者仍保留 Sigmoid。卷积层去掉也会变差（5.70），作者据此保留短卷积。

- **证据强度**：合成任务只有 2 层/2 heads，且只报最佳学习率下的曲线，能证明「机制可行」，不能证明「大规模下同样有效」；消融也只有 16 层/16 heads 一档。

### 3. 短上下文主结果（Table 3、Table 4，p11）

Table 3 是 1.4T 预训练后的 base 模型对照。原文 14 行，这里保留 9 行，省略 ARC-Challenge、Winogrande、TriviaQA、CRUXEval-I-cot、CEval 五行：

| Type | 基准 | MLA | GDN-H | Kimi Linear |
| --- | --- | --- | --- | --- |
| General | HellaSwag | 81.7 | 82.2 | 82.9 |
| General | MMLU | 71.6 | 72.2 | 73.8 |
| General | MMLU-Pro | 47.2 | 47.9 | 51.0 |
| General | BBH | 71.6 | 70.6 | 72.9 |
| Math & Code | GSM8K | 83.7 | 81.7 | 83.9 |
| Math & Code | MATH | 54.7 | 54.1 | 54.7 |
| Math & Code | EvalPlus | 59.5 | 63.1 | 60.2 |
| Math & Code | CRUXEval-O-cot | 61.5 | 58.1 | 62.0 |
| Chinese | CMMLU | 79.5 | 80.7 | 80.8 |

按全表 14 项数（本笔记复算）：Kimi Linear 单独最优 12 项，MATH 与 MLA 并列 54.7，EvalPlus 落后 GDN-H（60.2 vs 63.1）。

Table 4 是同配方 SFT 后的 instruct 模型。原文 12 行，这里保留 9 行，省略 MMLU-Redux、HMMT 2025、PolyMath-en 三行：

| Type | 基准 | MLA | GDN-H | Kimi Linear |
| --- | --- | --- | --- | --- |
| General | BBH | 68.2 | 68.5 | 69.4 |
| General | MMLU | 75.7 | 75.6 | 77.0 |
| General | MMLU-Pro | 65.7 | 64.8 | 67.4 |
| General | GPQA-Diamond (Avg@8) | 57.1 | 58.6 | 62.1 |
| General | LiveBench (Pass@1) | 45.7 | 46.4 | 45.2 |
| Math & Code | AIME 2025 (Avg@64) | 20.6 | 21.1 | 21.3 |
| Math & Code | MATH500 (Acc.) | 80.8 | 83.0 | 81.2 |
| Math & Code | LiveCodeBench v6 (Pass@1) | 25.1 | 25.4 | 26.0 |
| Math & Code | EvalPlus | 62.6 | 62.5 | 61.0 |

按全表 12 项数（本笔记复算）：Kimi Linear 最优 9 项；LiveBench 45.2 低于 GDN-H 46.4 与 MLA 45.7，MATH500 81.2 低于 GDN-H 83.0，EvalPlus 61.0 低于 MLA 62.6。

### 4. 长上下文（Table 5，p12）

所有模型 1.4T token，评测在 128k 上下文。原文为 8 个数值列（Long Code Arena 的 Lib/Commit 各算一项）加一个平均列；下表把平均转置为行：

| 基准 | MLA | GDN-H | Kimi Linear (RoPE) | Kimi Linear |
| --- | --- | --- | --- | --- |
| RULER | 81.3 | 80.5 | 78.8 | **84.3** |
| MRCR | 22.6 | 23.9 | 22.0 | **29.6** |
| HELMET-ICL | 88.0 | 85.5 | 88.0 | **90.0** |
| LongBench V2 | **36.1** | 32.6 | 35.4 | 35.0 |
| Frames | **60.5** | 58.7 | 59.9 | 58.8 |
| RepoQA | 63.0 | 63.0 | 66.5 | **68.5** |
| Long Code Arena Lib | 32.8 | 34.7 | 31.3 | **37.1** |
| Long Code Arena Commit | **33.2** | 30.5 | 32.5 | 32.7 |
| **平均** | 52.2 | 51.2 | 51.8 | **54.5** |

读表：Kimi Linear 在 9 行中 6 行最优（含平均）；LongBench V2、Frames、Long Code Arena Commit 低于 MLA（Commit 32.7 vs 33.2）。RULER 的 84.3 比 MLA 81.3 高 3 点，MRCR 的 29.6 比 MLA 22.6 高 7 点，这两个检索型基准的差距最明显；这也符合作者的叙事——KDA 的通道门补上了纯线性注意力最弱的检索环节。Table 5 的长上下文上 NoPE 版明显更好：Kimi Linear (RoPE) 平均只有 51.8，低于 NoPE 版的 54.5；短上下文没有对应表格，见「表述张力」第 6 条。

### 5. RL（Figure 6，p12）

同一 RLVR 数学训练集、同一算法与超参，比较 Kimi Linear@1.4T 与 MLA@1.4T；三个面板分别是训练集、MATH 500 test、AIME 2025，横轴 20–100 步。曲线显示 Kimi Linear 从相近起点出发，训练集准确率上升更快、差距逐渐拉大；两个测试集也是更快更高。作者据此称「reasoning-intensive long-form generation 下显著更好」。**证据强度**：只有曲线，没有给最终数值、重复次数、方差或显著性；这是单次训练对比，不能排除种子/数据顺序的影响。RL 部分也没有报告训练成本或吞吐。

### 6. 效率（Figure 2、Figure 7，p5/p13）

- **核速度（Figure 2）**：batch=1、16 heads，输入 2K–64K；16K–32K 约 2×，64K 约 1.6×（原文称 nearly 2× up to 64k）。作者在 §3.2 解释为「二级分块矩阵 4→2、再省 3 个矩阵乘」带来的算子效率约 100% 提升。
- **预填充（Figure 7a）**：4K–16K 与 MLA 相当，从 128K 起明显更快；512K 为 2.3×，1M 为 2.9×。
- **图注数字（Figure 1a）**：图注称 RULER@128k 有 3.98× 加速，正文没有解释这个数字的口径；它与 Fig 7 的 prefill 2.3×/2.9× 不是同一张图。
- **解码（Figure 7b，batch=1）**：512K 为 1.8×，1M 为 2.2×；TPOT 曲线在长序列上明显低于 MLA。
- **更大 batch（Figure 1b）**：1M 上下文、更大 batch 下，作者称 6.3× 更快 TPOT（1.84 ms vs 11.48 ms）。按两值相除为 6.24×（本笔记复算），原文写 6.3×。
- **内存**：KDA 每 head 的状态固定为 $d_{k} \times d_{v} = 128 \times 128$，不随序列增长；混合模型只有 1/4 层是 MLA、需要 KV cache，因此按层数比例 KV cache 约为 full-MLA 基线的 25%，即最高减少 75%。这是架构比例的理论值，论文没有给实测显存。

### 7. 5.7T 发布版（Appendix D，Table 8/9，p28）

发布的 5.7T checkpoint 与 Moonlight（16B 总参 / 3B 激活）比较。Table 9（instruct）节选 4 行，原文 13 行：

| 基准 | Kimi-Linear-Instruct (48B) | Moonlight-Instruct (16B) |
| --- | --- | --- |
| RULER@128k | 95.4 | —（超过 8K 未评） |
| RULER@1M | 94.8 | —（超过 8K 未评） |
| MATH500 (Acc.) | 94.6 | 58.0 |
| LiveCodeBench v6 (Pass@1) | 45.7 | 11.9 |

Moonlight-Instruct 超过 8K 的任务未评，所以 RULER@128k 与 @1M 两行没有对照；66.9 是 MMLU-Redux 的值，不要错配到 RULER。

读表要小心：**这不是等参数对照**。两者激活参数都是 3B，但总参数 48B vs 16B；Kimi Linear 的领先同时来自「更多总参数 + 3:1 混合 + KDA」，不能全部归因于注意力结构。Table 8（base）的差距同样明显：MMLU-Pro 54.8 vs 42.4、MATH 58.5 vs 45.3、LiveCodeBench v6 20.0 vs 14.3；同样不是等参数对照。作者在 Appendix D 开头写「3× sparsity」，但没有给这个口径的定义，不宜直接引用。

### 8. 证据强度小结

**较硬的部分**：1.4T token、同骨干同参数量的三组对照，Table 3/4/5 的数值完整；KDA 的分块算法有推导、伪代码和核速度；3:1、输出门、卷积三项消融方向一致；长上下文平均分与 RULER/MRCR 的提升幅度较大。

**较软的部分**：主结果只在 3B 激活规模；5.7T 只与 16B 的 Moonlight 比，没有与 MLA/GDN-H 的同规模对照；1M 上下文只有 Appendix D 的一个 RULER 数字（94.8），没有完整的 1M 长上下文套件；scaling law 只有 5 个 0.65B–1.7B 激活的小模型，且 KDA 未调超参；没有随机种子、误差棒、训练硬件与总算力；RL 只有三条曲线。

## 局限与待确认（完整版）

1. **规模**：主结果 48B 总参数 / 3B 激活，属于中等规模；论文没有在更大激活规模上验证 KDA 与 3:1 是否仍最优。K3 后来把它推到 2.78T/104.2B，但那是另一篇报告，不能反过来证明本文的 scaling 结论。
2. **5.7T 对照不公平**：Appendix D 只与 Moonlight（16B）比，总参数差 3×；没有 5.7T 的 MLA/GDN-H 同规模对照，因此「发布版仍优于全注意力」缺少直接证据。
3. **1M 证据薄**：Table 5 的长上下文评测在 128k；1M 只有 RULER 94.8 一个数字（Appendix D），没有 1M 的 MRCR/RepoQA/LongBench 等。
4. **scaling law 的适用范围**：5 个模型、0.65B–1.7B 激活、38.8B–128B token；KDA 未调超参；1.16× 是固定水平差距，不能外推到 3B 以上。
5. **统计强度**：没有随机种子、误差棒、重复次数；Table 3/4 的差异有的只有 0.1–0.5 分（如 CMMLU 80.8 vs 80.7），在没有方差信息时不宜过度解读。基准侧对 GPQA 做了 8 次平均、对高方差基准用了 Avg@k，但训练侧没有重复。
6. **复现信息缺失**：正文没有给 48B 模型的层数、头数、总训练算力与硬件；Table 2 只覆盖 scaling 小模型。效率数字没有说明 GPU 型号、显存、batch 配置（Fig 2 与 Fig 7b 给了 batch=1；Fig 1b/7a 的 batch 未给），6.3× 的具体 batch 大小也未给。
7. **KV cache 75% 是理论值**：按 3:1 的层数比例推算，论文没有给实测显存或吞吐随 batch 的曲线。
8. **开源状态**：MoonshotAI/Kimi-Linear 仓库核实为 MIT（2025-10-29 创建，2025-11-17 最后 push，本次查询 1,631 stars），但只有 README/LICENSE/figures/tech_report.pdf；KDA kernel 在 `fla-org/flash-linear-attention` 的 `fla/ops/kda` 下存在；vLLM 集成未验证。Hugging Face 的两个 checkpoint 页面在本环境不可达（curl 000），权重格式、许可与实际可用性未验证。
9. **专家数口径**：原文写「activates 8 out of 256 experts, including one shared expert」，同一段又说「MoE sparsity is increased to 32」。按 total/activated 的定义，256/8=32 正好自洽；但「8 个含 1 个共享」意味着路由专家只有 7 个，若按路由专家数算稀疏度则是 256/7。原文没有说明 sparsity 用的是哪个口径，跨文比较「激活专家数」时要注意。
10. **「首次」是作者声明**：论文称「for the first time, outperforms full attention under fair comparisons」，本文没有独立复核此前所有混合线性注意力工作，不能把「首次」当成已证实的历史结论。

## 与本仓库其他条目的关系

- **Kimi K3（00225，arXiv:2607.24653v2）**：直接后继。K3 采用 69 层 KDA + 24 层 MLA 的 3:1 块、全部 MLA NoPE、KDA 的全秩输出门与 FP32 注意力输出，并把规模推到 2.78T 总参数 / 104.2B 激活；K3 的 FlashKDA 与 KCP（KDA Context Parallelism）直接延续这条 KDA 工程线；MoonEP 则是另一条 MoE 通信线。读 K3 笔记的 §2.1 时，本文的 Eq. 1–9 与 §6.2 是公式和分块算法的出处。
- **Kimi K2（00083，arXiv:2507.20534，[笔记](../2507.20534-v2-kimi-k2/note.md)）**：本文的 1.4T 预训练语料、MuonClip、WSD、SFT/RL 配方都沿用 K2；MLA 也是 K2 使用的注意力。K2 的 MuonClip、架构取舍与后训练细节见该笔记。
- **Kimi K2.5（00156，arXiv:2602.02276v2）**：同门后续（视觉 agentic），本文没有直接引用；如果关心 KDA 在多模态/agent 场景的延续，可在读完本文后接 K2.5 与 K3。
- **DeepSeek-V3.2（00133，arXiv:2512.02556v1）**：本文 §7.1 引的是 **DeepSeek-V3.2-Exp**（参考文献 [18]，DSA，token-level sparse attention），与仓库已读的 DeepSeek-V3.2 正式报告同族但不是同一份；后者可作为「稀疏注意力」这条对照的另一端。本文的核心论点是：稀疏注意力检索更细，但要存全量 KV cache；线性注意力状态固定、更省内存，二者不互斥，未来可以混合。
- **Moonlight**：Appendix D 的基线（16B 总参数 / 3B 激活），不在本仓库清单中；它也是本文 scaling law 的架构来源（参考文献 [62] 是 Muon 论文，Moonlight 是该论文的模型）。

## 一句话取舍

如果只记一件事：**KDA 的价值不在「又一个线性注意力变体」，而在「逐通道门 + delta rule + 受限 DPLR」这三件事同时成立，使 3:1 混合在同配方、同 1.4T token 的对照里把全注意力的质量追平/超过（作者称「首次」），同时把长上下文相对 full-MLA 的 KV cache 压到约 25%。** 但「6.3×」「1M」「全面超过」这些标题数字要按口径拆开看：6.3× 是更大 batch 下的系统数字（原文在 throughput 与 TPOT 之间混用），1M 的 batch=1 TPOT 只有 2.2×，主结果也只在 3B 激活规模上成立。

## 迁移索引

2026-11-28 读者版重写时，以下内容从 `note.md` 移入本文件：

- 来源信息表中的许可细节、版本历史、阅读范围、核对凭据、归档说明；
- 原「复核记录」整节（含 2026-11-07 的修正 12 条），并新增 2026-11-28 重写轮的说明；
- 原「实验与证据」整节：评测设置、合成任务与 Table 1 消融全表、Table 3/4 节选表与省略说明、Table 5 读表、RL 曲线、效率逐图读数、Appendix D 的 Table 8/9、证据强度小结；
- 原「工程视角」整节（两套 kernel、KV cache 与 batch、UT 变换代价、NoPE 推理红利、成本量级、落地边界）；
- 原「原文自身的表述张力」整节（9 条）；
- 原「局限与待确认」完整版（10 条）；
- 原「与本仓库其他条目的关系」完整版（5 条）；
- 原「一句话取舍」；
- 正文鲁棒性核对：Figure 3 的资产尺寸与白字标签说明保留在「阅读范围与核对手段」。

正文保留的内容：来源信息（6 行表）、核心结论（一句话 + 6 条）、问题、核心想法（含机制对比表与成本账）、方法（符号表 + 数据流 + 4 个公式块 + 架构 + 输出门 + 结构差异）、主要结果（6 条结论 + Table 5 一张主表）、边界与局限（2 + 4 条）、与其他工作的关系（4 条）。


## 旧版细节补遗（2026-11-28 验收）

> 读者版压缩时删掉了以下表格/数字；按旧版原样保留在档案中，正文不重复。

### 旧版「训练配方与 scaling law」

### 4. 训练配方与 scaling law（§5.3、§5.4）

**预训练（§5.4.1）**：1.4T token 的对照实验用 4,096 上下文、MuonClip、WSD、lr $1.1 \times 10^{-3}$、全局 batch 32M token，数据来自 K2 预训练语料，并沿用 K2 的 annealing 与 long-context activation。发布的 checkpoint 扩到 5.7T token（与 Moonlight 对齐），支持 1M 上下文。

**Scaling law（§5.3）**：5 个 Moonlight 式 MoE 模型，激活参数 653M–1.7B，8/64 专家，Muon，4,096 上下文，训练 token 38.8B–128B（Table 2）。MLA 侧按 Chinchilla 方法对每个规模做超参网格搜索；KDA 侧固定 3:1，其余「严格沿用 MLA 配置，不做修改」。拟合曲线为：

```text
MLA:          loss = 2.3092 × C^(−0.0536)
Kimi Linear:  loss = 2.2879 × C^(−0.0527)
```

作者据此称约 **1.16×** 计算效率。注意两个指数几乎相同（0.0536 vs 0.0527），曲线基本平行，1.16× 是水平方向的固定差距；作者也承认 KDA 没做超参调优，调优后可能更好——换句话说，1.16× 更像下限而非上限。

**后训练（§5.4.2）**：SFT 在 K2 SFT 数据上加入更多推理任务，多阶段训练（先广泛指令跟随，再推理密集数据）。RL 的 prompt 集来自数学、代码、STEM，先按中等难度筛选；用 K1.5 的算法，加三项稳定化：① 截断重要性采样（缓解训练/推理引擎精度不一致导致的 policy mismatch）；② 动态 KL 惩罚；③ 动态 mini-batch（每次迭代的更新数），避免熵塌缩。RL 期间同时加 PTX loss，在高质、分布多样数据上做并发 SFT，防止通用能力退化。

---

## 2026-11-28 方法自足与公式复核

**凭据**：`/tmp/opencode/pdfs/2510.26692-v2-kimi-linear.pdf`，28 页，1,354,769 字节，sha256 `e2e23a449fc9bb27e34e783d20b2e6cd0f1ac67d58efdc0479c03c54db956a17`（与 2026-11-07 记录一致）。本轮只改 `note.md` 的「方法」节（并在「核心想法」的机制表改了两格口径），「主要结果」「边界与局限」未动。

**逐条核对（渲染页 + 文本抽取）**：

| 原文 | 页 | 核对内容 | 结果 |
| --- | --- | --- | --- |
| §2.1 Notation / Decay | p3 | $\gamma^{i\to j}$、$\gamma^r$、$\Gamma^{i\to j}$、$A_{[t]}=\gamma^i/\gamma^j$、Tril/StrictTril 定义 | 与笔记一致；**但 $\gamma^{i\to j}:=\prod_{k=i}^{j}$ 与 Eq (3)(4) 不符**（见下「修正 3」） |
| §2.2 | p3 | LA / DeltaNet / GDN 三条递推、重构损失 $\tfrac12\lVert S^\top k-v\rVert^2$ | 一致（笔记前置 ①②③） |
| Eq (1) | p4 | $(\mathbf{I}-\beta kk^\top)\mathrm{Diag}(\alpha)S_{t-1}+\beta kv^\top$，$o_t=S_t^\top q_t$ | 一致 |
| Eq (2) | p4 | $P^r$、$H^r$ 的乘积/求和范围（$i=1..r$，$j=i+1..r$） | 一致（600–700 dpi 裁剪读图） |
| Eq (3) | p4 | $P^r=\mathrm{Diag}(\gamma^r)-\sum\mathrm{Diag}(\gamma^{i\to r})k^iw^{i\top}$；$H^r=\sum\mathrm{Diag}(\gamma^{i\to r})k^iu^{i\top}$ | 一致；**$H^r$ 求和上限原文排版为 $t$**（见修正 2） |
| Eq (4)(5) | p4 | $w^r$、$u^r$ 递推，标量系数 $k^{i\top}\mathrm{Diag}(\gamma^{i\to r})k^r$ | 一致 |
| Eq (6)(7) | p4 | $M=(\mathbf{I}+\mathrm{StrictTril}(\mathrm{Diag}(\beta)(\Gamma^{1\to C}\odot K)(K/\Gamma^{1\to C})^\top))^{-1}\mathrm{Diag}(\beta)$；$W=M(\Gamma\odot K)$、$U=MV$ | 一致；笔记补了 $L$ 元素 $\beta^r(\gamma^r/\gamma^i)k^{r\top}k^i$ 的展开，与 Eq (4) 逐行对上（本笔记复算） |
| Eq (8)(9) | p4–5 | $\Gamma^{i\to C}$、$\gamma^C$、inter/intra-chunk、Tril 含对角、$K/\Gamma$ | 一致 |
| §3.2 | p5 | 「second-level chunk matrix computations from four to two」「further eliminating three additional matrix multiplications」「operator efficiency roughly 100%」 | 一致；笔记改写口径（见修正 1） |
| §6.2 | p14 | 受限 DPLR：$S_t=(\mathrm{Diag}(\alpha_t)-\beta_tk_tk_t^\top\mathrm{Diag}(\alpha_t))S_{t-1}+\beta_tk_tv_t^\top$；$D,a,b$ 对应关系 | 一致；两种写法代数等价（本笔记复算） |
| Listing 8a / 8b | p15 | 行号 13–16 / 14–15、25–27 / 26、31–32 / 29；`s1_i`、`s2_i`、`Aab/Aak/Aqb/Aqk` | 一致，笔记引用行号已按渲染页确认 |
| Eq (11)(12) | p13 | RoPE 累积积、KDA 的 $\prod A_j(\mathbf{I}-\beta_jk_jk_j^\top)$ | **原文排版与 Eq (1) 不一致**：Eq (12) 把 $\mathbf{A}_j$ 写在 Householder 左侧、末项写 $\mathbf{v}_j$、且省略写入强度 $\beta_i$（Table 6 表注说明省略 $\beta_t$）；笔记按 Eq (1) 改为 $(\mathbf{I}-\beta_jk_jk_j^\top)\mathbf{A}_j$ 与 $\mathbf{v}_i$，并逐条注明（见修正 2） |
| Eq (13)(14) | p15 | FLOPs 式 | 未改，仅核对与「核心想法」的成本账一致 |

**修正**：

1. **「4→2、再省 3 个」的口径**：原方法节写「矩阵乘从 4 个减到 2 个，再省约 3 个」，容易被读成端到端矩阵乘总数。按 §3.2（p5）与 §6.2（p15）改为：二级分块要构造的 $C\times C$ 矩阵从 4 个（$A_{ab},A_{ak},A_{qb},A_{qk}$，Listing 8a 13–16 行）减到 2 个（$A_{kk},A_{qk}$，8b 14–15 行），同时省掉两步为 $1/\Gamma$ 做的二级分块；「再省约三个矩阵乘」指 8a 的 $o_1/o_2/o_3$ 与两条状态更新在 8b 里并成一条输出式与一条状态更新（8a 25–27、31–32 vs 8b 26、29）。「算子效率约提升 100%」出自 p5，「接近 2×」出自 Fig. 2 / p15。同步改了「核心想法」机制表两格（原「二级分块要 4 个矩阵乘」→「构造 4 个 $C\times C$ 矩阵」）。
2. **Eq (3) 的 $H^r$ 求和上限**：原文排版为 $\sum_{i=1}^{t}$（700 dpi 裁剪确认字形是 $t$），按 $H^r$ 的定义（块内前 $r$ 步）应为 $r$；笔记按 $r$ 写并注明。
3. **$\gamma^{i\to j}$ 的下标**：原文 §2.1 写作 $\prod_{k=i}^{j}\alpha^k$，但 $i=j$ 时得到 $\alpha^i\ne1$，与 Eq (3) 的 $r=1$ 情形（$P^1=(\mathbf{I}-\beta^1k^1k^{1\top})\mathrm{Diag}(\alpha^1)$）和 Eq (6) 的 $K/\Gamma$ 都对不上；按 $\prod_{k=i+1}^{j}$（空积为 1，即 $\gamma^j/\gamma^i$）才自洽，Listing 8b 第 12 行 `s1_i=(g_i-gc).exp()` 给的也是 $\gamma^i/\gamma^j$。判为原文笔误，笔记新增「下标约定」一段说明。
4. **$M$ 的定义缺失**：原文方法节只写「先构造下三角矩阵 $M$，前向替换求逆」，现补 Eq (6) 全式与「求逆对象是 $\mathbf{I}+\mathrm{StrictTril}(\cdot)$、再右乘 $\mathrm{Diag}(\beta)$」。
5. **DPLR 段**：原来用 `text` 块手写、且没有 §6.2 的受限形式。改为两个 `math` 块（一般 DPLR + 对应关系；§6.2 改写式），并补「这是约束不是等价」与 §3.2/§6.2 措辞张力的处理（以 §6.2 为准，与「表述张力」第 9 条一致）。
6. **符号统一**：$W_o$、$W^\uparrow_g$ 等改为 $\mathbf{W}_o$、$\mathbf{W}^\uparrow_g$（与符号表一致）；$P,H$ 改为带上标的 $\mathbf{P}^r_{[t]},\mathbf{H}^r_{[t]}$；补 $r,i,j$、$L$、$d$、$f(\cdot)$、$\mathbf{u}^i,\mathbf{w}^i$、$\mathbf{M}$、$\mathbf{A}_{[t]}$、$\mathbf{R}_j,\mathbf{A}_j$ 等缺失符号。
7. **结构改动**：原「分块并行：块间项 + 块内项」拆成「分块并行 I（Eq (2)–(5)）」与「分块并行 II（Eq (6)–(9)）」，补 Eq (2)(3)(4)(5)(6)(7) 与逐项读法；新增「位置信息为什么可以交给 KDA」（Eq (11)(12)）；新增「延伸阅读」。

**新增的前置知识（本笔记补充，非原文）**：① LA 递推；② DeltaNet delta rule（原文 §2.2 有简述）；③ GDN 标量门（原文 §2.2 有简述）；④ GLA 逐通道门（原文只在 Table 6/7 列公式，机制属前作 [114]）；⑤ DPLR（原文 §6.2 有简述，先例 S4 [30]）；⑥ WY/UT（原文 §3.1 有简述，WY [11]、UT [46] 为前作）；⑦ MLA 低秩 KV 压缩（**纯前作**，原文未定义，按 DeepSeek-V2/V3 [19] 概括；NoPE 论证见原文 §6.1）。共 18 行。

**补充背景而非原文**：前置 ④ 的「GLA 没有 rank-1 修正」是对 GLA 更新式的概括；前置 ⑦ 的 MLA 结构描述、以及「NoPE 的 MLA 可转纯 MQA」的机制解释（笔记只保留原文结论并注明未展开）；符号表里 $W_q/W_k/W_v/W_\beta$ 的维度是「按上下文」推的，原文未给；Table 6 的 $\mathbf{M},\mathbf{M}^-$ 为掩码而非逆，按 §2.1 定义补注。

**仍无法确认**：(a) $f(\cdot)$ 的具体形式，原文只说与 GDN、Mamba 类似；(b) 「二级分块 4→2」的精确所指，原文只给数字与伪代码，本笔记按 8a/8b 的 $A_{ab},A_{ak},A_{qb},A_{qk}\to A_{kk},A_{qk}$ 解释；(c) 原文没有说明 KDA 的 $K/\Gamma$ 在长块下的数值上界（$1/\Gamma$ 并未完全消失），笔记不写成「消除」。

## 2026-11-28 独立复核（第二轮，公式与前置知识）

**范围**：方法节符号表、前置知识 ①–⑦、Eq (1)–(12) 的全部 `math` 块，以及「主要结果/边界」的越界改动。Eq (1)–(9) 对 p4–p5 文本层与 4× 渲染页逐项核对，Eq (11)(12) 对 p13 4× 渲染页核对。

**确认无误**：Eq (1) 的 $(\mathbf{I}-\beta_t\mathbf{k}_t\mathbf{k}_t^\top)\operatorname{Diag}(\alpha_t)$ 顺序、Eq (2) 的 $P^r/H^r$ 乘积与求和范围、Eq (3) 的 WY 形式（含原文 $\sum_{i=1}^{t}$ 排版）、Eq (4)(5) 的标量系数、Eq (6)(7) 的 $\mathbf{M}/\mathbf{W}/\mathbf{U}$、Eq (8)(9) 的 $\Gamma^{i\to C}$ 与 Tril 均与原文一致；「$\gamma^{i\to j}$ 的下标约定」一段（原文 §2.1 定义与 Eq (3)(6) 不自洽，按 $\prod_{k=i+1}^{j}$ 理解）复核成立。

**修正**：

1. **Eq (6) 读法里的 $\mathbf{L}$ 元素写成了标量乘点积**。原写 $\beta^r(\gamma^r/\gamma^i)\mathbf{k}^{r\top}\mathbf{k}^i$，但 $\gamma^r/\gamma^i$ 是 $d_k$ 维逐通道向量，正确元素是 $\beta^r\,\mathbf{k}^{r\top}\operatorname{Diag}(\gamma^{i\to r})\mathbf{k}^i$（即 $\beta^r\sum_j(\gamma^r_j/\gamma^i_j)k^r_jk^i_j$）。已按 Eq (6) 的矩阵乘展开改正；Eq (4) 的系数本来就是 $k^{i\top}\operatorname{Diag}(\gamma^{i\to r})k^r$，改正后逐行对得上。
2. **Eq (12) 与 Eq (1) 的顺序/下标不一致**（原文排版如此，非本笔记引入）。p13 渲染页确认原文为 $\prod_{j=i+1}^{t}\mathbf{A}_j(\mathbf{I}-\beta_j\mathbf{k}_j\mathbf{k}_j^\top)$，末项为 $\mathbf{v}_j$；但 Eq (1) 的转移是 $(\mathbf{I}-\beta_j\mathbf{k}_j\mathbf{k}_j^\top)\operatorname{Diag}(\alpha_j)$，且外层求和下标是 $i$、$\mathbf{k}_i$ 按 $i$ 索引。标量门时 $\alpha$ 与 Householder 可交换，逐通道门后不可交换；按 Eq (1) 应写 $(\mathbf{I}-\beta_j\mathbf{k}_j\mathbf{k}_j^\top)\mathbf{A}_j$ 与 $\mathbf{v}_i$。Table 6 的 KDA 行同样把 $\operatorname{Diag}(\alpha_s)$ 放在 Householder 左侧，且表注明说省略归一化项与 $\beta_t$。笔记已改为 Eq (1) 的顺序，并加一段逐条说明原文排版；写入强度 $\beta_i$ 的省略也一并注明，避免把 Eq (12) 当成逐项精确的 KDA 输出。
3. **前置知识 ⑦ 的 MLA cache 说法过窄**：带 RoPE 的 MLA 推理时缓存「低秩 latent + 解耦 RoPE key」两份，只有 NoPE 的 MLA（本篇）才只剩 latent；已补这一限定，避免把「MLA 只缓存 latent」当成通用事实。
4. **UT 求逆的复杂度**：原文 Eq (13) 的第三项是 $TC^2$；按块数 $T/C$ 反推，每块的求逆是 $O(C^3)$，不是笔记原写的 $O(C^2)$。已改为「每块 $O(C^3)$（整段 $TC^2$）」，与 Eq (13) 一致。
5. **MoE 激活数**：原文 §5.4 p9 写 "activates 8 out of 256 experts, including one shared expert"，即 8 个含 1 个共享、路由激活 7 个；符号表原写「$N_r=256$（激活 8）」容易被读成 8 个路由，已改为「激活 8 个专家，含 1 个共享，故路由激活 7 个」。
6. **符号表补漏**：数据流里的 $\operatorname{ShortConv}$ 原未定义，已注明是 GDN 式 depthwise 短卷积（核宽原文未给）；Eq (9) 读法里把打分矩阵临时记作 $\mathbf{A}$，与符号表的 $\mathbf{A}_{[t]}$、$\mathbf{A}_j$ 冲突，已改为直接写 $(\Gamma\odot\mathbf{Q})(\mathbf{K}/\Gamma)^\top$。

**仍无法确认**：Eq (12) 的示意图性质（是否还有其它省略项）原文未逐项声明；Table 6/7 未逐格渲染核对（沿用前轮）。

## 2026-11-29 第三轮独立审计

**基准**：arXiv:2510.26692v2（28 页），PDF sha256 `e2e23a449fc9bb27e34e783d20b2e6cd0f1ac67d58efdc0479c03c54db956a17`。重新打开 PDF，不复用前两轮结论。

**范围**：Eq (1)–(12) 全部 `math` 块与关键行内公式、符号表、前置知识 ①–⑦、Table 1 / 3 / 4 / 5 与 §6.3 的数值。

**逐项核对**：

- Eq (1) p4：$(\mathbf{I}-\beta_t\mathbf{k}_t\mathbf{k}_t^\top)\operatorname{Diag}(\alpha_t)\mathbf{S}_{t-1}+\beta_t\mathbf{k}_t\mathbf{v}_t^\top$、$\mathbf{o}_t=\mathbf{S}_t^\top\mathbf{q}_t$。
- Eq (2)：$\mathbf{P}^r$ 的 $\prod_{i=1}^{r}$、$\mathbf{H}^r$ 的 $\sum_{i=1}^{r}$ 与内层 $\prod_{j=i+1}^{r}$。
- Eq (3)：$\mathbf{P}=\operatorname{Diag}(\gamma^r)-\sum_{i=1}^{r}\operatorname{Diag}(\gamma^{i\to r})\mathbf{k}^i\mathbf{w}^{i\top}$、$\mathbf{H}=\sum_{i=1}^{t}$（原文排版为 $t$，笔记按 $r$）。
- Eq (4)(5)：$\mathbf{w}^r$、$\mathbf{u}^r$ 的标量系数 $\mathbf{k}^{i\top}\operatorname{Diag}(\gamma^{i\to r})\mathbf{k}^r$。
- Eq (6)(7)：$\mathbf{M}$、$\mathbf{W}$、$\mathbf{U}$。
- Eq (8)(9)：块末状态、inter / intra-chunk、$\operatorname{Tril}$ 含对角、$K/\Gamma$。
- Eq (10)：输出门。
- Eq (11)(12)：RoPE 累积积与 KDA 的 $(\mathbf{I}-\beta_j\mathbf{k}_j\mathbf{k}_j^\top)\mathbf{A}_j$ 顺序、$\mathbf{v}_i$；原文的 $\mathbf{A}_j(\cdots)$ 与 $\mathbf{v}_j$ 已在笔记中逐条标注。
- Eq (13)(14)：$6Td_h^2+3TCd_h+TC^2$、$2T^2d_h$、$T\approx496$。
- Table 1 / 3 / 4 / 5：3:1 消融 5.65 / 5.77 / 5.66 / 5.70 / 5.82、5.67 / 5.81 / 5.70；base 14 项 12 最优、MATH 并列、EvalPlus 60.2 vs 63.1；SFT 12 项 9 最优；Table 5 的 54.5 / 52.2 / 51.2 / 51.8。
- §6.3：1.16×、0.0536 vs 0.0527。

**修正**：

1. **Eq (1) 读法方向**：原文是 $(\mathbf{I}-\beta_t\mathbf{k}_t\mathbf{k}_t^\top)\operatorname{Diag}(\alpha_t)\mathbf{S}_{t-1}$，$\operatorname{Diag}(\alpha_t)$ 在 $\mathbf{S}_{t-1}$ 左侧；原写「紧贴在 $\mathbf{S}_{t-1}$ 右侧」，已改为「左侧」。
2. **§6.2 的 DPLR 对应**：原文的 DPLR 模板写 $+\mathbf{k}_t\mathbf{v}_t^\top$，而 Eq (1) 与 §6.2 的改写式写 $+\beta_t\mathbf{k}_t\mathbf{v}_t^\top$；原写「两式代数等价」，已改为「两式的**转移矩阵**等价」，并注明写入项差 $\beta_t$、按 Eq (1) 应保留 $\beta_t$。这是原文对应关系自身的省略，笔记此前把「转移矩阵等价」扩大成了「整式等价」。
3. **成本账量纲**：Eq (13) 是「长度 $T$ 的序列（单 head）」的 FLOPs，不是每 token；原写「每 token 成本 $6Td_h^2+3TCd_h+TC^2$」，与 $2T^2d_h$ 的比较口径不一致，已改为「每序列成本（单 head、序列长 $T$）」。

**仍无法确认**：Eq (12) 的示意图性质（是否还有其它省略项）；$\Gamma^{i\to C}$ 在 Eq (8) 的行 / 列语义——原文 §2.1 的「按行堆叠 $\gamma^i,\dots,\gamma^j$」与 Listing 8b 第 27–29 行实际使用的 $\gamma^{i\to C}$ 不完全一致；本轮只确认笔记 Eq (8) 的读法与 Listing 8b 相符，未改符号表。
