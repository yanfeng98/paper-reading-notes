# DeepSeek-Coder-V2：在通用 MoE 上继续预训练，把开源代码模型推到闭源水平

## 来源信息
| 项目 | 信息 |
| --- | --- |
| 标题 | DeepSeek-Coder-V2: Breaking the Barrier of Closed-Source Models in Code Intelligence |
| 作者与机构 | DeepSeek-AI 团队署名；Qihao Zhu、Daya Guo、Zhihong Shao、Dejian Yang 标 `*`，首页脚注写 `*Core contributors`（核心贡献者，原文未写共同一作） |
| 来源与版本 | [arXiv:2406.11931v1](https://arxiv.org/abs/2406.11931v1)，2024-06-17 提交；提交历史只有 v1；分类 `cs.SE; cs.AI; cs.LG` |
| 许可 | arXiv abs 页 view license 指向 CC BY 4.0 |
| 仓库编号 | 00242 |
| 阅读日期 | 2026-12-13 |

## 核心结论
一句话：DeepSeek-Coder-V2 没有改架构，而是从 DeepSeek-V2 的中间 checkpoint 继续预训练 6T token（代码 60%、数学 10%、自然语言 30%），把 236B/21B 激活的通用 MoE 推到代码与数学基准的第一梯队。

- **问题**：开源代码模型（StarCoder、CodeLlama、DeepSeek-Coder、Codestral）正在逼近闭源，但在代码生成、竞赛题、真实仓库修复上仍有可见差距。
- **做法**：换起点——不从零训代码模型，而是在已有强通用能力的 DeepSeek-V2 上继续预训练；换配比——代码语料从 86 种语言扩到 338 种、共 1,170B token，数学语料 221B，同时保留 30% 自然语言以维持通用能力。
- **关键结果**：HumanEval 90.2%、MBPP+ 76.2%、Average 列 75.3%（仅次于 GPT-4o 的 76.4%）；LiveCodeBench 43.4% 与 GPT-4o 并列；Aider 73.7% 为全表最高；SWE-bench 12.7%，是原文所称首个超过 10% 的开源模型。
- **取舍**：推理类基准（BBH、Arena-Hard）明显上升，MMLU 与 C-Eval 也略升；但 236B 的 TriviaQA、NaturalQuestions 等闭卷 QA 下降（原文只对 16B 的 TriviaQA 归因于网页数据更少，未解释 236B），MT-Bench、AlpacaEval、AlignBench 也略低（作者归因于 V2 Chat 另有通用对齐阶段）。
- **定位**：这是一篇「数据 + 继续预训练 + 对齐配方」的技术报告，不是新注意力或新路由机制；架构、MLA、DeepSeekMoE 与 GRPO 全部沿用前作。

## 问题
### 1. 开源代码模型与闭源的差距
DeepSeek-Coder（00239）是从零训练的 dense 代码模型，1B–33B、2T token、87% 代码 + 13% 自然语言、16K 上下文，支持 86 种语言（DeepSeek-Coder 原文与 00239 笔记写 87，本文写 86，存在一处计数差异）。它把开源代码模型推到接近闭源的位置，但在 HumanEval、MBPP、LiveCodeBench、SWE-bench 等基准上仍落后于 GPT-4-Turbo、Claude 3 Opus、Gemini 1.5 Pro。

### 2. 配比与 DeepSeek-Coder 不同
DeepSeek-Coder 是 87% 代码 + 13% 自然语言；Coder-V2 是 60% 代码 + 10% 数学 + 30% 自然语言。原文只给比例，并说明保留自然语言是为了维持通用语言理解（§3.3）；10% 数学的动机原文没有单独解释，从结果看它对应 MATH、GSM8K、AIME 的提升。

### 3. 本文的设定与前提
- **起点不是随机初始化**：两个规模都从 DeepSeek-V2 / V2-Lite 的 **4.2T 中间 checkpoint** 继续（Table 2 写 `4.2T+6T`），而不是从已发布的 8.1T（V2 Chat）或 5.7T（V2-Lite Chat）终版继续；原文只说为了保持通用语言能力而从中间 checkpoint 继续，未解释为什么切在 4.2T。
- **架构完全复用**：16B 对应 DeepSeek-V2-Lite、236B 对应 DeepSeek-V2，MLA 与 DeepSeekMoE 的超参不变。
- **比较对象是同期模型**：闭源基线为 GPT-4-1106、GPT-4-Turbo-0409、GPT-4o-0513、Claude-3-Opus、Gemini-1.5-Pro；开源基线为 CodeLlama、StarCoder/StarCoder2、DeepSeek-Coder、Codestral、Llama3-70B。HumanEval 与 MBPP 的基线用相同脚本与环境重跑（§4.1），其余基准未说明是否本地复跑。
- **解码设置按基准而异**：HumanEval/MBPP、RepoBench 与数学基准明确用 greedy（数学为 zero-shot CoT）；LCB、USACO、Defects4J、Aider、SWE-bench 与 CRUXEval 未说明解码设置。除 AIME 另注 `maj@64` 外，全文未报重复次数或方差。

## 核心想法
### 换起点：不从零训代码模型
DeepSeek-Coder 的路线是「拿代码语料从零训一个代码模型」。代价是通用能力要靠 13% 自然语言语料硬撑，而且模型规模受限于 dense 架构。DeepSeek-Coder-V2 反过来做：先有一个 236B/21B 激活、已经在 4.2T 通用语料上训过的 MoE，再用 6T 新 token 把它「改造成代码模型」。

这样做的好处是边际成本低：新增的 6T token 里只有 60% 是代码、10% 是数学，其余仍是自然语言，等于在保留通用能力的同时定向补代码与数学。代价是模型的「血统」不可分割：架构与主要训练配方沿用 V2，本篇自己的训练层面观察只有 §3.2 的稳定性问题（未给数值与复现条件）。

### 换配比：60/10/30
DeepSeek-Coder 是 87% 代码 + 13% 自然语言；Coder-V2 改成 60% 代码、10% 数学、30% 自然语言。这个比例是本文最核心的超参：

- 代码占比下降，但语料本身更大、语言更多（338 种）；按 6T × 60% 计，绝对代码 token 仍然增加；
- 10% 数学是新增项，对应 MATH、GSM8K、AIME 的提升；
- 30% 自然语言用于维持通用能力（§3.3），对应 MMLU、BBH、C-Eval 基本持平或上升。

### 用奖励模型替代编译器 0-1 信号
代码 RL 最直接的奖励是「是否通过全部测试用例」。但测试用例覆盖不全时，0-1 信号噪声大。本文改为在编译器提供的数据上训练一个奖励模型（reward model），用它的分数做 RL 信号。Figure 3 的内部测试集（LeetCode、LeetCode-zh）显示：除右侧 LeetCode-zh 第 200 步两条曲线重合外，其余采样点奖励模型信号都高于编译器信号；后续实验全部改用奖励模型信号。

### 代价
- 模型更大、训练更长：236B/21B 激活 + 10.2T 累计 token，普通团队无法复现；
- 16B 与 236B 能力分工不同：只有 16B 开 FIM（用于 IDE 补全），236B 只做 next-token prediction；
- 通用知识类指标有可见回落（见「主要结果」）。

## 方法
### 符号表
| 符号 | 含义 | 维度/取值 |
| --- | --- | --- |
| $D_0,D_{\text{new}},D$ | 起点 checkpoint 已训 token、新增 token、累计 token | `4.2T, 6T, 10.2T` |
| $T$ | 训练序列长度 | 长上下文扩展阶段 32K → 128K |
| $\mathbf{h}_t,\mathbf{u}_t,\mathbf{h}'_t$ | 第 $t$ 个 token 的 hidden 输入、FFN/MoE 输入、MoE 输出 | $\mathbb{R}^{5120}$（236B，沿用 V2） |
| $\mathbf{c}_t^{KV}$ | MLA 的 KV 压缩潜变量；推理缓存它（另需缓存共享 $\mathbf{k}_t^R$） | $\mathbb{R}^{512}$ |
| $\mathbf{c}_t^Q$ | query 压缩潜变量 | $\mathbb{R}^{1536}$ |
| $W^{DQ},W^{UQ},W^{QR}$ | query 降/升投影与 RoPE query 投影 | $1536\times5120$、$16384\times1536$、$8192\times1536$ |
| $W^{DKV},W^{UK},W^{UV}$ | KV 压缩与 K/V 升投影 | $512\times5120$、$16384\times512$、$16384\times512$ |
| $\mathbf{k}_t^C,\mathbf{v}_t^C$ | 由潜变量展开的内容 key/value | $\mathbb{R}^{16384}$ |
| $\mathbf{q}_{t,i}^C,\mathbf{q}_{t,i}^R$ | 第 $i$ 头的内容 query、RoPE query | $\mathbb{R}^{128},\mathbb{R}^{64}$ |
| $\mathbf{q}_{t,i},\mathbf{k}_{t,i}$ | 拼接后的 query/key | $\mathbb{R}^{192}$ |
| $\mathbf{k}_t^R,W^{KR}$ | 跨头共享的 RoPE key 及其投影 | $\mathbb{R}^{64}$；$64\times5120$ |
| $d_c,d_h,d_h^R,n_h,l$ | 潜变量维、每头维、RoPE 每头维、头数、层数 | `512, 128, 64, 128, 60`（236B） |
| $N_s,N_r,K_r$ | 共享专家数、路由专家数、每 token 选中的路由专家数 | `2, 160, 6`（236B） |
| $\mathbf{e}_i,s_{i,t},g_{i,t}$ | 专家中心、token–专家亲和度、有效门控 | $\mathbf{e}_i$ 与 $\mathbf{u}_t$ 同维；$s,g$ 为标量 |
| $\operatorname{FFN}^{(s)}_i,\operatorname{FFN}^{(r)}_i$ | 第 $i$ 个共享/路由专家的 FFN | 输入输出 5120 |
| $p,f_{\text{pre}},f_{\text{suf}},f_{\text{mid}}$ | FIM 比例、前缀、后缀、被挖空的中段 | `p=0.5`；三者拼接后为原文档 |
| RoPE、TopK、Softmax | 旋转位置编码、取分数最高的 K 个、归一化 | 算子 |
| $G,r_i,\hat A_i$ | GRPO 的组大小、第 $i$ 个回答的奖励与组内归一化优势 | $G$ 原文未给；$r,\hat A$ 为标量 |
| $s_{\mathrm{YaRN}},\alpha_{\mathrm{YaRN}},\beta_{\mathrm{YaRN}}$ | YaRN 的 scale 与两个修正参数（与 MoE 的 $s_{i,t}$ 无关） | `40, 1, 32` |

### 前置知识：读懂本节所需的背景
以下机制都不是本文的贡献，而是理解 3.2–3.5 节所必需的既有做法；公式按被引论文的编号标注，属于本笔记补充。

**MLA（来自 DeepSeek-V2）**：把 K/V 联合压成低秩潜变量，推理时只缓存潜变量与一条共享 RoPE key，而不是每个头的完整 K/V。

DeepSeek-V2 原文 Eq (9)–(11)：
```math
\mathbf{c}_t^{KV}=W^{DKV}\mathbf{h}_t,\qquad
\mathbf{k}_t^C=W^{UK}\mathbf{c}_t^{KV},\qquad
\mathbf{v}_t^C=W^{UV}\mathbf{c}_t^{KV}.
```
逐项读法：$W^{DKV}$ 把 5120 维 hidden 压成 512 维；内容 K/V 由两个升投影从同一潜变量展开。训练时仍按完整多头注意力计算（K/V 由 $\mathbf{c}_t^{KV}$ 展开），推理时缓存 $\mathbf{c}_t^{KV}$ 与共享 RoPE key $\mathbf{k}_t^R$（每层每 token 共 $512+64=576$ 个元素），再用矩阵吸收把升投影折进 query/output 路径。

DeepSeek-V2 原文 Eq (14)–(17)（节选）：
```math
\mathbf{k}_t^R=\operatorname{RoPE}(W^{KR}\mathbf{h}_t),\qquad
\mathbf{q}_{t,i}=\big[\mathbf{q}_{t,i}^C;\mathbf{q}_{t,i}^R\big],\qquad
\mathbf{k}_{t,i}=\big[\mathbf{k}_{t,i}^C;\mathbf{k}_t^R\big].
```
query 侧同样先压到 1536 维潜变量再展开（原文 Eq (12)–(13)）；RoPE query 由 $\mathbf{q}_t^R=\operatorname{RoPE}(W^{QR}\mathbf{c}_t^Q)$ 得到（Eq (14)）。逐项读法：位置信息单独走 64 维 RoPE 通道，且这条 key 由所有头共享；内容通道不带位置旋转，因此可以在推理时被吸收。拼接后的 Q/K 维度是 $128+64=192$。

**DeepSeekMoE（来自 DeepSeek-V2）**：共享专家承担通用知识，路由专家做细粒度分工，每 token 只激活 Top-6 路由专家。

DeepSeek-V2 原文 Eq (20)–(22)：
```math
\begin{aligned}
\mathbf{h}'_t&=\mathbf{u}_t+\sum_{i=1}^{N_s}\operatorname{FFN}^{(s)}_i(\mathbf{u}_t)
+\sum_{i=1}^{N_r}g_{i,t}\operatorname{FFN}^{(r)}_i(\mathbf{u}_t),\\
g_{i,t}&=\begin{cases}s_{i,t},& s_{i,t}\in\operatorname{TopK}\big(\{s_{j,t}\}_{j=1}^{N_r},K_r\big),\\0,&\text{otherwise},\end{cases}\\
s_{i,t}&=\operatorname{Softmax}_i\big(\mathbf{u}_t^{\top}\mathbf{e}_i\big).
\end{aligned}
```
逐项读法：残差直通；2 个共享专家无条件相加；以 236B 为例，160 个路由专家只保留分数最高的 6 个，其余门控为 0，且选中专家内不再重新归一化。本文只沿用这套结构，没有改路由。

**FIM**（Fill-In-the-Middle）：把文档重排成 `prefix → suffix → middle`，让模型学会用前后文补中段；`p=0.5` 表示一半训练文档做这种重排。**GRPO**（Group Relative Policy Optimization）：对同一问题采样 $G$ 个回答，用组内均值与标准差归一化奖励，因而不需要与 policy 等大的 critic：
```math
\hat A_i=\frac{r_i-\operatorname{mean}(\{r_1,\dots,r_G\})}{\operatorname{std}(\{r_1,\dots,r_G\})}.
```
这两项同样来自前作（FIM 见 DeepSeek-Coder，GRPO 见 DeepSeekMath / DeepSeek-V2），本文只给使用方式，未给实现细节。

### 1. 数据：代码 1,170B、数学 221B
**代码语料**。GitHub 上取 2023 年 11 月前创建的公开仓库，沿用 DeepSeek-Coder 的过滤规则与近重复删除：

- 平均行长 > 100 字符、最大行 > 1000 字符的文件删除；
- 字母字符占比 < 25% 的删除；
- 除 XSLT 外，前 100 字符出现 `<?xml version=` 的删除；
- HTML 要求可见文本 ≥ 代码的 20% 且不少于 100 字符；
- JSON/YAML 只保留 50–5000 字符的文件。

过滤后得到 821B 代码（338 种语言）与 185B 代码相关文本（markdown、issue 等）。网页侧沿用 DeepSeekMath 的管线：以 StackOverflow、PyTorch 文档、math.stackexchange 为种子训 fastText，迭代三轮；某域名首轮命中率 > 10% 就判为代码/数学相关域，再把该域中未召回的 URL 加回种子。三轮后从网页得到 70B 代码相关 token 与 221B 数学 token；在 GitHub 上再做两轮，得到 94B 源码。四项合计正好 1,170B。

**数学语料** 221B，约为 DeepSeekMath 所用 120B 的 1.8 倍。**自然语言**直接采自 DeepSeek-V2 的训练语料。

**一个推算式观察**：6T 新增 token 中 60% 是代码，即约 3.6T 代码 token，而代码语料只有 1,170B，意味着代码被重复使用约 3 轮；原文没有说明各来源的采样与重复策略（本笔记按 §1 与 §2 的数字推算）。

### 2. 继续预训练
从 4.2T checkpoint 起再训 6T，累计 10.2T。优化器沿用 V2：AdamW，$\beta_1=0.9$、$\beta_2=0.95$、weight decay 0.1；cosine 衰减，2,000 步 warmup，最终降到初始学习率的 10%；batch 与学习率按 V2 规格调整（原文未在本篇重列具体数值）。

### 3. 训练稳定性：放弃指数归一化
原文称训练中出现不稳定与梯度尖峰，归因于「exponential normalization」技术，改回常规归一化后解决（§3.2）。原文没有定义这里的指数归一化具体作用在哪一层，也没有给尖峰的数值或复现条件；这是全篇唯一一处关于训练不稳定性的说明，无法据此判断它是否与 MoE 路由、MLA 潜变量缩放或其他因素相关。

### 4. FIM 只给 16B
只有 DeepSeek-Coder-V2-16B 同时用 next-token prediction 与 FIM；236B 只用 next-token prediction（Table 2）。FIM（Fill-In-the-Middle）采用 PSM（Prefix-Suffix-Middle）模式，在文档级、pre-packing 阶段重排（pre-packing 指把多篇文档拼进同一条训练序列后再做重排）：

```text
<｜fim_begin｜> f_pre <｜fim_hole｜> f_suf <｜fim_end｜> f_middle <|eos_token|>
```

逐项读法：模型先读前缀，再读后缀，最后生成被挖掉的中段；`f_middle` 放在最后，所以生成时能看到两侧上下文。FIM 比例为 0.5，即一半文档被这样重排。作者称这一能力对代码补全工具有利；Table 6 中 16B 的单行 infilling 均值 86.4% 为表内最高，但原文没有把这归因于 FIM。

### 5. 长上下文：YaRN + 两阶段继续训练
沿用 DeepSeek-V2 的 YaRN（RoPE 外推方法：缩放位置坐标并对注意力 logits 做温度修正，使模型能处理超过训练长度的距离；本笔记补充），参数 $s_{\mathrm{YaRN}}=40$、$\alpha_{\mathrm{YaRN}}=1$、$\beta_{\mathrm{YaRN}}=32$，把最大上下文扩到 128K（相对 DeepSeek-Coder 的 16K）。扩展分两阶段：

1. 32K 序列、batch 1,152，训 1,000 步；
2. 128K 序列、batch 288，再训 1,000 步。

长上下文数据在扩展阶段被上采样（原文未给上采样比例）。Figure 2 的 NIAH（Needle In A Haystack）热图在 1K–128K、0–100% 文档深度上基本全为满分（色标 1–10），作者据此称模型在 128K 内表现良好。

### 6. 对齐：SFT 与带奖励模型的 RL
**SFT**：20k 条代码指令 + 30k 条数学指令（分别来自 DeepSeek-Coder 与 DeepSeek-Math），再采一部分 DeepSeek-V2 的通用指令，组成 300M token 的指令集；cosine 调度、100 步 warmup、初始学习率 $5\times10^{-6}$，batch 1M token。原文紧接着写「1B tokens in total」，与 300M token 的数据集不一致（可能指多轮训练的总量，原文未解释）。

**RL**：约 40k 条代码/数学 prompt，每条代码 prompt 带测试用例。数学偏好数据直接由标准答案构造；代码偏好数据由编译器判定结果构造，但作者认为测试覆盖不全时 0-1 信号太噪，所以在这些数据上另训一个奖励模型，用奖励模型分数做 RL 信号。算法是 GRPO，与 DeepSeek-V2 相同，省掉 critic 模型。

## 主要结果
![Figure 3：奖励模型信号与编译器 0-1 信号的对比（原文 p.7；左侧 LeetCode、右侧 LeetCode-zh；绿线为 SFT 模型基线）](assets/fig3-rl-signal.png)

**主表**：下表由原文 Table 3（HumanEval）、Table 4（LCB/USACO）、Table 7（Aider/SWE-bench/Defects4J）、Table 9（MATH/GSM8K）的对应单元格拼合，只保留 5 个模型；表值为原文报告值，只有 Average 做了口径复算（见本段末）；`—` 表示该表没有这一项。MBPP+ 是 EvalPlus 对 MBPP 的加强版。原文 Average 列未说明聚合口径，按表内 14 个 HumanEval 语言列 + MBPP+ 共 15 项等权复算，多数行吻合（GPT-4o、Claude、Gemini、Codestral 可复现；GPT-4-Turbo 复算 72.5，表值 72.3）。

| 基准 | Coder-V2-236B | GPT-4-Turbo | GPT-4o | Claude-3-Opus | Codestral-22B |
| --- | --- | --- | --- | --- | --- |
| HumanEval (Python) | **90.2** | 88.2 | 91.0 | 84.2 | 78.1 |
| Average（14 语言 + MBPP+） | 75.3 | 72.3 | **76.4** | 70.8 | 63.2 |
| MBPP+ | **76.2** | 72.2 | 73.5 | 72.0 | 68.2 |
| LiveCodeBench (226) | 43.4 | **45.7** | 43.4 | 34.6 | 31.0 |
| USACO | 12.1 | 12.3 | **18.8** | 7.8 | 4.6 |
| Aider | **73.7** | 63.9 | 72.9 | 68.4 | 51.1 |
| SWE-bench | 12.7 | 18.3 | **26.7** | 11.7 | 2.7 |
| Defects4J | 21.0 | 24.3 | **26.1** | 25.5 | 17.8 |
| MATH | 75.7 | 73.4 | **76.6** | 60.1 | — |
| GSM8K | 94.9 | 93.7 | **95.8** | 95.0 | — |

加粗为每行最大值（本笔记按表内数字标注，与原文加粗无关）。表头版本：Coder-V2-236B 为 DeepSeek-Coder-V2-Instruct（236B 总参 / 21B 激活），GPT-4-Turbo 为 0409，GPT-4o 为 0513，Codestral 为 22B。

- **代码生成进入第一梯队**：HumanEval 90.2% 高于 GPT-4-Turbo 与 Claude，仅低于 GPT-4o 的 91.0%；Average 列 75.3% 排第二；MBPP+ 76.2% 是表内最高。原文称 75.3% 是「second-highest」，且 Java 与 PHP 上为最高——实际是与 GPT-4-1106 的 Java 82.3%、GPT-4o 的 PHP 79.5% **并列**最高。
- **竞赛题与代码理解没有全面领先**：LiveCodeBench 43.4% 与 GPT-4o 并列，但低于 GPT-4-Turbo 的 45.7%；USACO 12.1% 略低于 GPT-4-Turbo 的 12.3%，远低于 GPT-4o 的 18.8%；CRUXEval-I/O 70.0/75.1 为开源最高，但 I 只高于 Gemini 的 67.0、低于其余闭源，O 低于全部闭源（GPT-4o 88.7、Claude 82.0、Gemini 77.5）。
- **代码修复：Aider 第一，SWE-bench 与 Defects4J 仍落后**：Aider 73.7% 高于表内所有模型（含闭源）；SWE-bench 12.7% 虽为原文所称首个破 10% 的开源模型，但仍低于 GPT-4o（26.7%）、GPT-4-1106（22.7%）、Gemini-1.5-Pro（19.3%）与 GPT-4-Turbo（18.3%）；Defects4J（238 个只需改一个方法的 bug）21.0%，低于 GPT-4o 26.1%、Claude 25.5%、GPT-4-Turbo 24.3% 与 GPT-4-1106 22.8%，高于 Gemini 18.6%、Codestral 17.8% 与 DeepSeek-Coder-33B 11.3%。
- **数学接近闭源**：MATH 75.7% 距 GPT-4o 的 76.6% 只差 0.9 个百分点；AIME 2024 解出 4/30，高于表内所有闭源模型（最高 3/30），`maj@64` 下为 5/30；MathOdyssey 53.7% 也略高于 GPT-4o 的 53.2%。
- **通用能力：推理升，部分知识类降**：236B 相对 DeepSeek-V2 Chat，BBH 79.7→83.9、Arena-Hard 41.6→65.0、ARC-Challenge 92.3→92.8、MMLU 78.1→79.2、C-Eval 78.0→79.4；但 TriviaQA 86.7→82.3、NaturalQuestions 53.4→47.5、AGIEval 61.4→60.0、MT-Bench 8.97→8.77、AlignBench 7.91→7.84、AlpacaEval 2.0 38.90→36.92。16B 的开放生成三项反而都升（MT-Bench 7.37→7.81、AlpacaEval 16.85→17.74、AlignBench 6.02→6.83）。
- **16B 在代码上划算，通用知识回落**：2.4B 激活的 Lite 在 HumanEval Average 列 65.6%，高于 DeepSeek-Coder-33B 的 61.9%；RepoBench 仓库级补全的 Python 均值 38.9% 与 33B 的 39.1% 相当、Java 43.3% 与 7B 的 43.3% 持平；单行 FIM 均值 86.4%，与 DeepSeek-Coder-33B 并列表内最高（FIM 分数取首个生成行，原文脚注 5 说明与 DeepSeek-Coder 的整块口径略有差异）。但通用/中文知识回落明显：AGIEval 42.8→28.7、CLUEWSC 80.0→76.5、TriviaQA 65.2→59.5、NaturalQuestions 35.5→30.8。

**新代码语料本身的消融**（Table 1，1B 模型）：同一 1B 模型，新语料训 1T 时 HumanEval 30.5→36.0%、MBPP 44.6→49.0%；训到 2T 时升到 37.2% 与 54.0%。但分语言并不单调：Bash 从 9.5% 先降到 6.3% 再回到 12.0%，TypeScript 与 JavaScript 在 2T 时反而低于 1T（37.7→34.6、38.5→32.9）。平均分三档为 26.7→31.2→32.0；其中 1T 行的 31.2 与按 8 个语言列等权复算的 30.8 不一致，原文未说明 Avg 的口径。

## 边界与局限
**作者明确承认**
- 指令遵循能力仍显著落后 GPT-4 Turbo，导致 SWE-bench 这类复杂真实任务表现不佳；作者把「提升指令遵循」列为后续重点（§5）。

**读者根据证据补充**
- 236B 不启用 FIM，代码补全能力只在 16B 上验证；作者没有把它列为局限。
- 236B 没有架构或组件级消融：架构细节见 V2，本篇未报告并行系统与训练成本；1B 上只有新代码语料的消融（Table 1），不能外推到 236B。因此无法判断 236B 的成绩里有多少来自新数据、多少来自更大的底座。
- 代码语料只按「仓库创建时间早于 2023 年 11 月」过滤，未说明是否按文件提交时间过滤；RepoBench 用 2023-12 子集、LiveCodeBench 用 cutoff 之后的 2023-12–2024-06 子集规避泄漏，但 HumanEval 与 MBPP 的污染检查没有描述。
- 明确写出的解码设置只有 HumanEval/MBPP、RepoBench 与数学的 greedy（数学另有 zero-shot CoT）；其余基准未说明。AIME 只有 30 题（4/30），置信区间很宽，`maj@64` 的 5/30 也不足以支撑强结论。
- 修复类评测在 Table 7 前只写 `whole format`，没有定义它覆盖哪些基准，也没有说明是否使用 agent/scaffold；因此 SWE-bench 的 12.7% 不宜与后来的 agent 式结果直接比较（读者判断）。原文称它是首个开源破 10% 的模型，这一说法未做历史核对。
- 论文称相对 DeepSeek-Coder-33B 在推理与通用能力上「显著提升」，但正文的通用能力表（Table 10）只对比 DeepSeek-V2 与 V2-Lite Chat，没有给出 DeepSeek-Coder-33B 的通用指标。
- 原文 §1.1 称 236B 在 coding 与 mathematics 任务上超过 GPT4-Turbo、Claude 3 Opus 与 Gemini 1.5 Pro，但存在反例：SWE-bench 低于 GPT-4-Turbo 18.3 与 Gemini 19.3；LiveCodeBench 低于 GPT-4-Turbo 45.7；USACO 低于 GPT-4-Turbo 12.3；CRUXEval-O 低于 GPT-4-Turbo/Claude 82.0 与 Gemini 77.5；GSM8K 低于 Claude 95.0。

## 与其他工作的关系
- **DeepSeek-Coder（00239）**：本文的直接前代，提供 FIM（PSM、rate 0.5）、过滤规则与 SFT 数据；本文把「从零训 dense 代码模型」换成「在通用 MoE 上继续预训练」。
- **DeepSeek-V2（00236）**：MLA、DeepSeekMoE、YaRN 超参与 GRPO 都来自这里；16B/236B 分别对应 V2-Lite 与 V2。
- **DeepSeekMath（00057）**：网页数学语料的 fastText 迭代管线，以及 GRPO；本文把数学语料从 120B 扩到 221B。
- 按 V2 架构，本文仍使用辅助平衡损失与 Top-6 软门控路由（本篇未重述这些细节）；这些是 V2 的设计，不是本文的贡献。
