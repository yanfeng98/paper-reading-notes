# 复核档案：Engram（arXiv:2601.07372v2）

## 来源与版本

- 论文：Conditional Memory via Scalable Lookup: A New Axis of Sparsity for Large Language Models
- arXiv：[2601.07372v2](https://arxiv.org/abs/2601.07372v2)，[PDF](https://arxiv.org/pdf/2601.07372v2)
- 阅读日期：2026-12-12
- 本次 PDF：35 页，772,599 字节，sha256 `8eab2dd35e4557d4142e5959697836f6cf926d0fbc29016257f1eea5be73df5d`
- arXiv 提交记录：v1 2026-01-12 09:54:49 UTC（394 KB）；v2 2026-07-12 07:41:31 UTC（395 KB）
- 许可：CC BY 4.0（abs 页 `licenses/by/4.0/`）
- Subjects：Computation and Language (cs.CL); Artificial Intelligence (cs.AI)
- 机构：¹Peking University、²DeepSeek-AI；第一作者 Xin Cheng 署 ¹,²，其余多数署 ²。README 将该条归入 DeepSeek-AI 分组，`论文单位` 列写 DeepSeek-AI；按原文首页第一机构应为 Peking University。该冲突已在交付报告中说明，本轮未改 README 的 `论文单位` 列。
- 作者：v2 共 21 人，Xin Cheng 与 Rui Tian 标注同等贡献（p1 脚注 “Equal contribution.”）。p1 只给联系邮箱，没有单列 `Correspondence` / `Corresponding author` 行；本笔记不把邮箱行写成“通讯作者”。第 18 位作者在 PDF 渲染页为 **Yixuan Wei**，而 arXiv abs/PDF 元数据写 “Yixu Wei”；笔记采用渲染页的 Yixuan Wei。
- v1：33 页，1,409,701 字节，sha256 `90bf37b36cf5b507705c53d54f6e8142870fba23955f82a6a3b0aa1a983193a3`；作者 14 人。v2 页数与作者数均增加（新增 Rui Tian 等 7 人）。本轮只比较了页数、作者数与摘要/表值的一处，未逐页 diff；版本差异不进入正文结论。
- 上游归档 `00150-Engram.pdf`：下载后 33 页、1,409,701 字节、sha256 与 v1 完全相同，即 README 编号列指向 v1；本笔记的基准是 v2（35 页）。来源信息已注明这一关系。
- 代码仓库：[deepseek-ai/Engram](https://github.com/deepseek-ai/Engram)，Apache-2.0，默认分支 `main`，HEAD `fb7f84a21f91223715394a33a1dc24bbfb7f788e`（2026-01-14）。仓库内容为 `Engram_paper.pdf`、`README.md`、`engram_demo_v1.py`、`drawio/`、`figures/`、`LICENSE`；README 明确说 demo 会 mock attention/MoE/mHC，只演示 Engram 数据流，不是完整训练代码或可复现实验配置。

## 阅读范围与核对手段

**已读范围**：

- 正文 p1–p21（§1–§8）。
- 附录 p33–p35：Appendix A（模型配置与超参，Table 5）、Appendix B（完整 benchmark 曲线，Figure 8 起）、Appendix C（tokenizer 压缩案例，Table 6）。
- 参考文献 p21–p35 只做 Related Work 对照，未逐条阅读。

**核对手段**：

- 文本：`pymupdf` 抽取全文；剔除控制字符后保存为 `paper.txt`（约 100,951 字符）。
- 渲染：p3、p4、p5、p7、p9、p11、p15、p17、p33、p35 以 200 dpi 渲染；Figure 1 与 Figure 3 以 300 dpi 从 PDF 裁剪（不用 HTML SVG）。
- 表格：Table 1 对照 p9 渲染页；Table 2 对照 p11 渲染页；Table 5/6 对照 p33/p35。
- 公式：Eq (1)–(7) 对照 p4–p5 渲染页；Eq (8)–(9) 对照 p14–p15 渲染页。
- 未做像素测量：Figure 3 的 U 形数值以正文 §3.1 的 1.7248 → 1.7109 为准，图上只用于展示形状；本笔记没有声明逐点读数。
- 未运行代码、未训练、未复现实验；仓库只提供 demo，不构成运行时验证。

## 复核记录

### Table 1

- 对照 p9 渲染页逐行检查 29 个 benchmark 数据行：Engram-27B 在全部 29 行上都优于 MoE-27B（loss 行更低，指标行更高），与 §4.2 的 “consistently improves” 一致。
- 笔记只转写 11 行，省略 18 行并在表前逐项列出；没有把节选写成全表。
- 原文 Table 1 的加粗未复制；Table 1 的表题没有说明加粗含义（PDF 文本检索 `bold` 只命中 Table 2 的表题）。笔记在表前说明“数值照原文转写；本表不复制原文的加粗强调”，避免把本笔记的排版当成原文强调。
- Pile 行的 `–` 是 `#Shots` 为空，不是缺值：Dense-4B 的 Pile loss 为 2.091，Validation 为 1.768。初读文本抽取时曾把 `–` 与 Dense 列错位，回渲染页后纠正。

### Table 2

- 对照 p11 渲染页逐项检查 LongPPL 的 Book/Paper/Code/L-CoT、RULER 的 S/MK/MV/MQ/VT/CWE/FWE/QA。
- Table 2 的表题说 iso-loss 与 iso-FLOPs 下 “substantially outperforms the baseline across all metrics”；表值显示 Single NIAH 为 99.3/97.6/99.6 vs 100.0（50k/46k/41k），均低于基线；CWE 为 5.9/4.3/3.8 vs 4.5，50k 的 5.9 **高于**基线（CWE 越高越好），46k/41k 才低于基线。笔记改为“多数指标更高，S 全部低于基线，CWE 仅 46k/41k 低于基线”，并在「原文自身的表述张力」记录。
- 82% FLOPs 的 41k 行：LongPPL 4.37/2.92/2.50/14.26 对基线 4.38/2.91/2.49/14.16，Book 更低、其余三项略高；RULER 的 VT 83.2 vs 77.0、FWE 99.6 vs 73.0，但 S 99.6 vs 100.0、CWE 3.8 vs 4.5 更低。笔记写“LongPPL 持平、RULER 多数指标更高，并注明 S/CWE 例外”，没有写成全面超过。

### 公式

- Eq (1)：`z_{t,n,k} ≜ φ_{n,k}(g_{t,n})`，`e_{t,n,k} = E_{n,k}[z_{t,n,k}]`；p4 渲染页核对。
- Eq (2)：跨 $n=2..N$、$k=1..K$ 的拼接；p4 核对。Eq (1) 的每个头有独立表；demo 的 `MultiHeadEmbedding` 用 per-head offsets。若把 `Engram Vocab Size=2,262,400` 读作每个头的槽位数，则 $2\times8\times2{,}262{,}400\times160\approx5.79$B；若读作每阶总槽位数，则 $2\times2{,}262{,}400\times1280\approx5.79$B。两种读法给出的参数总量相同，但 per-head 表与总表的口径不同，原文未说明。笔记已改为“每个头各自一张表”，不再写“槽位在多头之间分配”；参数量与表槽位、维度及 `Engram Vocab Size` 的口径有关，原文未逐项展开，笔记不额外断言随 K 线性增长。
- Eq (3)：`k_t = W_K e_t`、`v_t = W_V e_t`；p4 核对。
- Eq (4)：`α_t = σ(RMSNorm(h_t)^T RMSNorm(k_t) / sqrt(d))`；p4 核对。$d$ 是隐藏维度：§2.1 以 $\mathbb{R}^{T\times d}$ 定义，§4.1 给出 2560；笔记符号表按此写。
- Eq (5)：`Y = SiLU(Conv1D(RMSNorm(Ṽ))) + Ṽ`；p4 核对。`Conv1D` 为 depthwise causal，$w=4$，$\delta$ 为最大 N-gram 阶数；p4 文字核对。
- Eq (6)：分支门控 `α_t^(m) = σ(RMSNorm(h_t^(m))^T RMSNorm(W_K^(m) e_t) / sqrt(d))`；p5 核对。
- Eq (7)：`P_MoE^(sparse) = ρ P_sparse`、`P_Engram = (1−ρ)P_sparse`；p7 核对。
- Eq (8)：CKA 的 HSIC 形式；p14 核对。
- Eq (9)：软对齐深度 `a_j` 与 `I_j = argtopk_i(S_i,j)`；p15 核对。

### 图

- Figure 1：PDF p3，裁剪框 `(75,131,520,401)`，300 dpi，输出 1855×1126；已按元素清单检查（左侧 backbone、右侧 Engram 展开、2-gram/3-gram 路径、Hash、Concat、Linear、Scaled Dot Product、Conv、hidden 连线、底部 token 序列），无黑边、无截断。
- Figure 3：PDF p7，裁剪框 `(75,78,520,247)`，300 dpi，输出 1855×705；已检查左右两面板、双纵轴、图例、横轴标题、`Pure MoE` 标注。未逐点测像素；正文数值来自 §3.1。
- HTML 版 `engram_arch.svg` 与 PDF Figure 1 的箭头样式不同（SVG 用普通箭头，PDF 用带圆点的连接符）；为避免把渲染差异当成原文，未使用 SVG，改用 PDF 裁剪。
- Figure 5/6/7 的文字/图注已核对；Figure 6 的 29–44% 与 81–93% 对照 p17 图内标签确认；Figure 7 的 “Only Alexander the Great…” 句子与 gate 激活用于 §6.5 说明，但原文只可视化 α_t，没有验证取回表项的语义，笔记把语义解释标为“笔者的补充”。

### 2026-12-12 复核（check-paper-note）

- 基准：arXiv:2601.07372v2，35 页，772,599 B，sha256 `8eab2dd35e4557d4142e5959697836f6cf926d0fbc29016257f1eea5be73df5d`。本轮重新从 arXiv 下载，sha 与既有副本一致；abs 页确认仍为 v2（无 v3）。
- 快照：复核前 `note.md` 30,444 B / sha256 `d389e3f2e8dfadaea4344a4d6c80f1e4d2aa0dd82eb1b12299c46b332d7a36b7`；复核后 31,888 B / sha256 `6ece3576964c6b383884bfb231f8b30821ebebca86419bce4d09d1c0b5840f50`。
- 方式：A–I 全查；p1–p21 + Appendix A–C；Table 1 p9、Table 2 p11、Table 5 p33、Table 6 p35 逐项对照渲染页；Eq (1)–(7) p4–p7、Eq (8)–(9) p14–p15；Figure 1 p3 / Figure 3 p7 用 300 dpi 裁剪；Figure 5/6/7 核文字与图注；abs 页、GitHub API/README、demo 交叉核；未运行训练/推理。
- 主要修正：
  1. **CWE 方向**：50k 的 CWE 5.9 > 基线 4.5，是胜而非负（`Other Tasks (↑)`）；46k/41k 的 4.3/3.8 才低于基线。笔记与 audit 全部改为“S 全部低于基线；CWE 仅 46k/41k 低于基线”。
  2. **41k RULER**：表题说 41k “significantly higher accuracy on RULER”，但 S 99.6 vs 100.0、CWE 3.8 vs 4.5 更低；笔记改为“RULER 多数指标更高”。
  3. **`d` 的定义**：`d` 并非“原文未定义”；§2.1 以 $\mathbb{R}^{T\times d}$ 定义，§4.1 给出 hidden size 2560。符号表与 Eq (4) 说明已改。
  4. **Alexander 例子**：句子与 gate 可视化来自原文 §6.5/Figure 7，不是笔者的构造；只有“表项语义/上下文消歧”的解释是补充。笔记已改为这一区分，并在机制证据补 Figure 7。
  5. **“生成式任务”**：HumanEval/MBPP/GSM8K/MATH 是短答案生成；改为“没有指令微调、开放生成/对话或 agent 评测”。
  6. **多头表**：每个头各自一张表，不是“把一套槽位分给 K 个头”；去掉“参数量随 K 线性增长”的未验证断言（每头维度若为 $d_{\mathrm{mem}}/K$，总参数不一定随 K 线性增长）。
  7. **模型规模**：原文在 5.7B/9.9B 两个档位验证最优点稳定；改为“换稀疏比或更大规模未验证”。
  8. **作者名**：PDF 渲染页为 Yixuan Wei，arXiv abs/PDF 元数据写 Yixu Wei；笔记采用渲染页，并在 audit 记录元数据冲突。
  9. **depthwise**：改为 depthwise 因果卷积；原文不是 depthwise separable（demo 也没有 pointwise）。
  10. **范围措辞**：主实验 27B 另有 39.5B Engram-40B；表大小有 Engram-40B 的扩展但无 iso-param 消融；27B 无外部记忆方法对比。
  11. **小修**：2-gram/3-gram 的覆盖范围、卷积零初始化只保证卷积子块 identity、Figure 5 非严格单调（“总体越深越差”）、3B 无限记忆扫描补 $P_{\mathrm{act}}=568$M/100B token、Table 2 只列部分指标时注明其余见原表、MMLU +3.4 同时出现在摘要与 §1、Table 1 加粗含义未在表题说明、上游 00150 为 v1。
- 未修 / 保留：
  - `d_mem` 的“每阶 1280 / 总维 2560”是按 demo 结构与 5.7B 表参数做的推断；Table 5 的 $d_{\mathrm{mem}}=1280$ 与 §3.2 的 $10^7$ 槽≈13B 也可读成总维 1280。原文没有唯一说明，笔记与 audit 都保留两种读法。
  - v1/v2 未逐页 diff；只比较页数、作者数、摘要 MMLU 值与上游 PDF sha。
  - Figure 3 未做像素测量；U 形/数值以正文 §3.1 与图注为准。
  - README 的 `论文单位` 仍写 DeepSeek-AI，而原文第一机构是 PKU；按修改边界只报告，未改列。
- 独立审计：子 agent 基于 30,444 B 快照复核，报告 F1–F16；其 F1–F5、F7–F15 经本轮回原文确认后采纳。F6 的“参数量随 K 线性增长”未采纳：若每个头维度为 $d_{\mathrm{mem}}/K$，总参数不一定随 K 线性增长；只采纳“每个头各自一张表”的部分。F16（README 单位）只报告。子 agent 也指出快照在审计期间变化，故行号未直接采用，按内容重定位。
- 分离自检：`note.md` 无「复核记录 / 核对凭据 / audit.md」等指针；复核细节只在本文件。

## 原文自身的表述张力

1. **MMLU 提升数字不一致**：摘要与 §1 写 MMLU +3.4，Table 1 为 57.4 → 60.4（+3.0），§4.2 也写 +3.0。v1 摘要同样写 +3.4，因此不是 v2 新引入的笔误；本笔记采用表值与 §4.2 的 +3.0，并在正文注明。
2. **“across all metrics” 与 Table 2 冲突**：Table 2 的表题写 “Under both iso-pretraining-loss (46k) and iso-pretraining-FLOPs (50k) settings, Engram-27B substantially outperforms the baseline across all metrics”，但 Single NIAH 在所有档位低于基线（99.3/97.6/99.6 vs 100.0），CWE 在 46k/41k 低于基线（4.3/3.8 vs 4.5）；50k 的 CWE 5.9 高于 4.5，不是例外。§5.2 的 iso-FLOPs 段另说 “establishing the highest performance across the board”，不是逐指标断言。本笔记按表值限定为“多数指标”。
3. **iso-FLOPs 的口径**：原文固定 $P_{\mathrm{tot}}$ 与 $P_{\mathrm{act}}$，并把 $P_{\mathrm{act}}$ 当作 FLOPs 的代表；Engram 的 key/value 投影、门控点积、短卷积仍是 dense 计算，没有在参数口径中单独扣除或计入。严格说这是“iso-activated-parameter”，不是逐算子 FLOPs 对齐；笔记在方法节与局限节都标出。
4. **“infinite memory regime” 是有限扫描**：实验只扫到 $10^7$ 槽（原文称约 13B 参数），不是无限；笔记按“无限记忆区间（有限扫描）”理解，没有把外推写成已验证。
5. **$10^7$ 槽与约 13B 参数的换算口径**：$10^7\times1280\approx12.8$B（单表）；而 27B 配置 2 个 N-gram 阶 × 2,262,400 槽 × 1280 ≈ 5.79B、40B 配置 2 × 7,239,680 × 1280 ≈ 18.53B（本笔记复算）。这说明扫描里的“槽位数”与 27B 配置的“Engram Vocab Size”可能不是同一口径（单表 vs 双阶合计），原文没有说明。笔记只引用“原文称约 13B”，不自行换算。
6. **$O(1)$ 的边界**：查表槽位数不随表大小增长，但门控/投影/卷积的计算随 hidden 维度和序列长度增长；笔记把“$O(1)$ 检索”与“模块总算术”分开写。
7. **Table 3 是转引例子**：实体解析表转引自 Ghandeharioun et al. 2024，不是 Engram 的实验；笔记只把它用作“静态查表被运行时重建”的动机说明。
8. **Engram-40B “most benchmarks”**：Table 1 中 HumanEval、MBPP、MATH、C3 四项低于 Engram-27B；笔记列出这些反例，没有写成全面超过。原文对 40B 的原因用 `likely an artifact of under-training`，笔记保留为“推测欠训练”，没有写成确定结论。
9. **“27B / 40B” 是四舍五入标签**：Table 1 的总参数为 26.7B / 39.5B，激活均为 3.8B；笔记沿用论文标签，但在设置段给出精确值。
10. **“1.6B Engram” 的消融与 27B 的 5.7B 表不是同一配置**：§6.2 的消融是 12 层 3B MoE + 1.6B Engram、100B token；不能把消融结论直接外推到 27B/30 层。笔记在方法/结果中区分了这两个设置。
11. **$d_{\mathrm{mem}}$ 的维度记号不一致**：Eq (2) 把拼接后的总维记作 $d_{\mathrm{mem}}$，而 Appendix A 的 Engram Dim=1280；但隐藏维是 2560、N-gram 为 [2,3]。仓库 demo 的 `engram_hidden_size=(max_ngram_size-1)*n_embed_per_ngram`（`n_embed_per_ngram=512`、`n_head_per_ngram=8`、`D=n_embed_per_ngram//n_head_per_ngram`）表明“每阶维度”与“拼接总维”是两回事。笔记按每阶 1280、总维 $2\times1280=2560$ 写，并在符号表注明 Eq (2) 的记号不严谨；若按 Table 5 的字面 $d_{\mathrm{mem}}=1280$ 理解为总维，则总维为 1280、每个头向量为 80。原文没有给出唯一读法，两种读法不影响门控/卷积机制，但影响 $W_K/W_V$ 的输入维。
12. **demo 的 gate 与 Eq (4) 不完全一致**：`engram_demo_v1.py` 在 sigmoid 前还有 `gate.abs().clamp_min(1e-6).sqrt() * gate.sign()`，论文 Eq (4) 没有这一步；demo 还 mock 了 backbone。笔记按论文公式写，demo 只用于核对数据流与维度关系，不当作论文实现的逐行复现。
13. **41k 的 RULER 声明也偏宽**：Table 2 表题说 41k “significantly higher accuracy on RULER”，但 41k 的 S 99.6 vs 100.0、CWE 3.8 vs 4.5 低于基线；笔记限定为“RULER 多数指标更高，S/CWE 例外”。

## 核对凭据

- PDF：`paper.pdf`，35 页，772,599 B，sha256 `8eab2dd3…df5d`；`paper-v1.pdf`，33 页，1,409,701 B，sha256 `90bf37b3…93a3`。
- 表格页：Table 1 p9；Table 2 p11；Table 5 p33；Table 6 p35。
- 公式页：Eq (1)–(5) p4；Eq (6) p5；Eq (7) p7；Eq (8) p14；Eq (9) p15。
- 图页：Figure 1 p3；Figure 3 p7；Figure 5 p15；Figure 6 p17；Figure 7 p19。
- 裁剪：Figure 1 `(75,131,520,401)`；Figure 3 `(75,78,520,247)`；300 dpi；最终资产 1855×1126 / 1855×705。
- 否定性检索：`collision` 只出现在“用多头缓解碰撞”和 Related Work，未给碰撞率；`contamination`、`variance`、`seed`、`multiple runs`、`error bar` 在正文中无命中；`prompt` 只出现 “standard prompting protocols”，没有给出逐 benchmark 模板。因此笔记把“碰撞率、污染检查、多次运行方差、prompt 细节”写成“未报告”，不写成“没有做”。
- 代码仓库核对：GitHub API 查到 `deepseek-ai/Engram`、Apache-2.0、created 2026-01-12、pushed 2026-01-14、HEAD `fb7f84a…`；README 的 Quick Start 只运行 `engram_demo_v1.py`，并注明 demo mock 了 attention/MoE/mHC。

## 工程实现与外部资料

- 关键超参（Appendix A/Table 5）：30 层、hidden 2560、MLA 32 头、mHC 扩展率 4；routed experts 72→55，shared 2，top-6；Muon + Adam（Engram embedding LR ×5、weight decay 0）；batch 1280、序列 4096、50k steps、262B token；Engram Dim 1280、8 heads、层 [2,15]、N-gram [2,3]、vocab 2,262,400/7,239,680。
- 训练：embedding 表按模型并行切分；forward 用 All-to-All 收集 active rows，backward 分发梯度。原文没有给 All-to-All 的通信量、表分片粒度或负载均衡策略。
- 推理：表放主机 DRAM；token 序列确定后地址可提前算出；nano-vLLM harness 在第二个 block 插入 100B Engram 层，异步预取并与第一个 block 的计算重叠。实验是 4B/8B dense backbone，不是 27B MoE/Engram 模型；因此吞吐数字是系统机制的代理，不是端到端产品指标。
- 吞吐：4B dense 9,031.62 → 8,858.28 tok/s（−1.92%）；8B dense 6,315.52 → 6,140.02 tok/s（−2.78%）；H800、512 序列、长度 Uniform(100,1024)。本笔记按原文数字复算百分比。
- 多级缓存：原文只给机制描述（高频放 HBM/DRAM、长尾放 NVMe），没有给缓存命中率、分层容量或实际延迟；不能把“Zipf 局部性”当成已测收益。
- 代码仓库：只有 demo，没有训练脚本、数据管线、并行配置或 checkpoint；不能据此复现 Table 1/2。仓库 README 自称 “official implementation”，但正文/README 同时说明 demo 性质，二者要分开写。

## 迁移索引

- 笔记：`notes/papers/2601.07372-v2-engram/note.md`
- 复核档案：`notes/papers/2601.07372-v2-engram/audit.md`
- 配图：`assets/fig1-engram-architecture.png`、`assets/fig3-sparsity-allocation.png`
- README：00150 行，笔记地址已回写为 `./notes/papers/2601.07372-v2-engram/note.md`
- 来源类型：arXiv，不归档 PDF；本地 `~/tmp/engram/` 只作本次阅读临时目录。
