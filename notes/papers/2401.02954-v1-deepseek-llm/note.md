# DeepSeek LLM: Scaling Open-Source Language Models with Longtermism

## 来源信息

| 项 | 内容 |
| --- | --- |
| 标题 | DeepSeek LLM: Scaling Open-Source Language Models with Longtermism |
| 作者 | 86 人（按姓氏字母序；署名单位为 DeepSeek-AI；原文只注 `*Authors are ordered alphabetically by the last name.`，未标通讯作者） |
| 机构 | DeepSeek-AI |
| 仓库编号 | 00237 |
| 来源 | [arXiv:2401.02954v1](https://arxiv.org/abs/2401.02954v1)（2024-01-05；cs.CL; cs.AI; cs.LG；arXiv 默认 nonexclusive-distrib/1.0，非 CC） |
| 版本 | v1，48 页；提交历史目前只有 v1。README 编号列直接指向 arXiv，无本地归档 PDF |
| 阅读日期 | 2026-11-30 |

---

## 核心结论

一句话：**DeepSeek LLM 用 2T 中英 token 从零训练 7B/67B 模型，把 scaling law 的模型规模从参数量改成 non-embedding FLOPs/token $M$，给出可预测最优 batch size、学习率与模型/数据分配的幂律；67B Base 在数学、代码、推理和中文上明显超过 LLaMA2 70B，但英文常识/阅读理解多为持平或略低。**

- **解决什么问题**：开源模型多在固定规模上刷榜，早期 scaling law 对模型/数据分配结论不一致，且超参数是否最优、数据质量的影响没有讲清。
- **核心想法**：用 $M$ 替代 $N$，令 $C=MD$；先拟合 $\eta_{\mathrm{opt}},B_{\mathrm{opt}}$ 与 $C$ 的幂律，再用 IsoFLOP 曲线拟合 $M_{\mathrm{opt}},D_{\mathrm{opt}}$。
- **怎么做到**：2T 中英语料（去重、过滤、重混）+ LLaMA 式架构（Pre-Norm/RMSNorm/SwiGLU/RoPE，67B 用 GQA）+ multi-step 学习率；SFT 约 150 万条指令，再 DPO。
- **关键结果**：67B Base 的 MATH 18.7、GSM8K 63.4、HumanEval 42.7、MBPP 57.4、BBH 68.7、C-Eval 66.1、CMMLU 70.8，均高于 LLaMA2 70B；67B Chat 的 GSM8K 84.1、MATH 32.6、HumanEval 73.8。
- **定位**：这是一份“从 scaling law 到真实模型”的全流程技术报告，重点在可复用的拟合方法与训练配方；不是新架构论文，也没有给出 7B/67B 实际训练的 GPU 小时/成本。

---

## 问题

### 固定规模刷榜，scaling law 却没对齐

LLaMA 系列把 7B–70B 的架构与训练配方做成了开源事实标准，社区随后主要在固定尺寸上追质量，较少系统研究“给定总算力，模型和数据各占多少”。但开源模型仍处在 scaling 的早期，若分配错了，同样的算力会得到更差的损失；这不是一次实验的细节，而是后续每一代模型都要复用的决策。

早期 scaling law 的结论并不一致：Kaplan 等与 Hoffmann 等（Chinchilla）给出的模型/数据指数不同，读者很难判断哪组适用于自己的数据。论文提到两点不确定：一是这些工作的结论本身不一致，二是很多工作没有完整报告 batch size 与学习率，无法确认比较是否发生在各自最优点；本文进一步改用 $M$ 来度量模型规模。

### 三个具体的不确定

1. **模型规模怎么度量**：常用的 $6N_1$ 不含 attention 的 $O(l_{\mathrm{seq}})$ 开销，$6N_2$ 又把词表计算算进去；Table 3 显示，8 层/512 宽时 $6N_1$ 只有 $M$ 的 43%、$6N_2$ 是 $M$ 的 1.32 倍。用参数量做横轴，会把不同序列长度、不同词表的模型放到不可比的位置。
2. **超参数是否最优**：如果每个算力点都用未调好的学习率或 batch size，IsoFLOP 曲线的最低点会偏移，拟合出的指数就被系统偏差污染。
3. **数据质量**：同一套算法换数据，最优模型/数据分配可能改变。早期工作很少把数据质量当作变量，因而容易把“数据不同”误读成“方法不同”。

### 本文的设定

- 从零训练 7B/67B，语料约 2T token，以中英为主；不是继续训练 LLaMA。
- 先在 $10^{17}$–$2\times10^{19}$ 上扫超参，再用 $10^{17}$–$3\times10^{20}$ 的 8 个预算做 IsoFLOP；每个预算约 10 组模型/数据分配，验证集 100M token。
- 只把 compute budget $C$ 当作自变量；架构、优化器与数据配比在拟合中基本固定。作者在 §3.1 末尾也承认，超出 $C$ 的因素尚未纳入。
- 评测用内部框架：base 按任务用 0/1/3/4/5/8-shot 不等（Table 5 表头），chat 多为 0-shot；这些数字不能直接与所有公开榜单逐项对齐。

---

## 核心想法

### 把“模型有多大”换成“每个 token 要花多少 FLOPs”

直觉：两个都叫 7B 的模型，如果序列长度或词表不同，前向/反向的实际计算量并不相同。参数量只数了权重，没数 attention 随序列长度增长的部分。$M$ 直接量“处理一个 token 的 non-embedding FLOPs”，于是总算力可以写成 $C=MD$，与“模型 × 数据”的分解一一对应。

代价是：$M$ 是架构与序列长度的函数，不是纯粹的“容量”。换架构或换上下文长度后，同一个 $M$ 不代表同样的能力；论文的拟合实验都在 LLaMA 式架构、4096 序列长度下完成（Table 2），但没有讨论该范围外的适用性。它解决的是“算力账本”的可比性，不是“能力”的可比性。

### 先调超参，再拟合分配

如果每个算力点都用未调好的学习率/batch size，IsoFLOP 曲线的最低点会偏移，拟合出的 $a,b$ 就不可信。作者因此把流程拆成三步：

1. 在 $10^{17}$ 预算上网格搜索 $\eta,B$，发现最优点附近是一个较宽的稳定区。
2. 用 multi-step 学习率复用第一阶段，把 $10^{17}$–$2\times10^{19}$ 的模型扫出来，把泛化误差不超过最小值 0.25% 的点视为 near-optimal，再拟合 Eq (1)。
3. 再用 Eq (1) 给每个预算定超参，做 $10^{17}$–$3\times10^{20}$ 的 IsoFLOP，拟合 Eq (4)。

multi-step 在这里不只是“性能差不多”的替代品：它的前 80% 阶段可以原样复用，扩训练时不用像 cosine 那样从头再衰减，所以扫参和后续加训都更便宜。论文用 1.6B 模型、100B token 的对照实验说明，multi-step 与 cosine 的末端损失很接近（Figure 1）。

### IsoFLOP 的读法

固定 $C$，改变 $M$（从而 $D=C/M$），验证损失先降后升：模型太小，容量不够；模型太大，数据不够。每个 $C$ 的最低点给出一个 $(M_{\mathrm{opt}},D_{\mathrm{opt}})$；把这些点在对数坐标上拟合，就得到 Eq (4)。Figure 4(a) 是这条 U 形曲线族，4(b)/4(c) 是把最优点分别投影到 $M$–$C$ 与 $D$–$C$ 平面。

### 数据质量改变指数，而不是只改变截距

这是本文最有解释力的观察：作者的解释是高质量数据逻辑更清晰、充分训练后预测难度更低，所以新增算力应更多给模型。Table 4 的三组内部/公开数据给出单调趋势：early data $a=0.450$、$b=0.550$ → current data $a=0.524$、$b=0.476$ → OpenWebText2 $a=0.578$、$b=0.422$。作者猜测这可能部分解释 Kaplan 与 Chinchilla 的指数差异（原文用 might also explain）；但同一 OpenWebText2 上本文 0.578 与 OpenAI 0.73 仍不同，提示数据分布不是唯一因素。

### 一个走通的例子

按 Eq (4)，把预算从 $10^{20}$ 提高到 $10^{24}$（×10,000），$M_{\mathrm{opt}}$ 从 $5.25\times10^{9}$ 增到 $6.57\times10^{11}$（约 ×125），$D_{\mathrm{opt}}$ 从 $1.90\times10^{10}$ 增到 $1.52\times10^{12}$（约 ×80）。因为 $a+b=1$，两者乘积仍约等于 $C$；模型分到的增量更大，这正是“高质量数据下更多算力给模型”的定量版本（本笔记复算）。

### 代价与边界

- 拟合需要几十上百次训练；multi-step 复用降低了扫参成本，但仍是大规模实验。
- 指数只在 $10^{17}$–$3\times10^{20}$ 拟合；外推到 $10^{24}$ 是幂律假设，不是实测。
- 数据质量的排序来自内部评估，换数据分布后指数会变；不能把 $a=0.524,b=0.476$ 当成所有数据的常数。

---

## 方法

### 符号表

| 符号 | 含义 | 维度/取值 |
| --- | --- | --- |
| $C$ | 训练算力预算（FLOPs） | 拟合范围 $10^{17}$–$3\times10^{20}$ |
| $N$ | 模型参数量（泛称） | 原文 Eq (3) 仍用 $N$ 表示模型规模 |
| $N_1$ | non-embedding 参数量 | Table 3 |
| $N_2$ | 完整参数量（含词表） | Table 3 |
| $M$ | non-embedding FLOPs/token | 模型规模的新度量 |
| $D$ | 训练 token 数 | 7B/67B 均为 2T |
| $L(N,D)$ | 验证集泛化误差（bits-per-byte） | 越低越好 |
| $\eta$ | 学习率 | $\eta_{\mathrm{opt}}$ 由 Eq (1) 给出 |
| $B$ | batch size（token 数） | $B_{\mathrm{opt}}$ 由 Eq (1) 给出 |
| $n_{\mathrm{layer}}$ | 层数 | 7B 30；67B 95 |
| $d_{\mathrm{model}}$ | 模型宽度 | 7B 4096；67B 8192 |
| $n_{\mathrm{vocab}}$ | 词表大小 | 训练配置 102400 |
| $l_{\mathrm{seq}}$ | 序列长度 | 4096 |
| $a,b$ | 模型/数据 scaling 指数 | Eq (4)；Table 4 随数据变 |
| $M_{\mathrm{base}},D_{\mathrm{base}}$ | Eq (4) 的系数 | 0.1715；5.8316 |
| $M_{\mathrm{opt}},D_{\mathrm{opt}}$ | 给定 $C$ 的最优模型/数据 | Eq (4) |
| $n_{\mathrm{heads}},n_{\mathrm{kv\_heads}}$ | query / key-value 头数 | 7B 32/32；67B 64/8 |

原文 Eq (3) 写 $L(N,D)$，但优化变量是 $M,D$；这里的 $N$ 是“模型规模”的泛称，实际拟合用 $M$。这是原文的记号不统一，不影响数值。

### 前置知识：读懂本节所需的背景

1. **Scaling law 与 IsoFLOP**（本笔记补充）。Scaling law 假设损失随模型、数据、算力按幂律可预测；IsoFLOP 是在固定总算力 $C$ 下，改变模型/数据分配，画出一条 U 形损失曲线，取最低点作为该预算的“最优分配”。Chinchilla 用这套方法得到“模型与数据大致同比例增长”的结论；本文沿用方法，但换了模型规模的度量。
2. **$C\approx6ND$ 的来源**（本笔记补充）。对 decoder-only Transformer，前向+反向大约每个参数每个 token 需要 6 次浮点运算；每层非 embedding 参数约 $12d_{\mathrm{model}}^2$，所以 $6N_1\approx72n_{\mathrm{layer}}d_{\mathrm{model}}^2$。这个近似漏掉了 attention 的 $O(l_{\mathrm{seq}})$ 项，也把词表投影排除在外；$M$ 的第三项 $12n_{\mathrm{layer}}d_{\mathrm{model}}l_{\mathrm{seq}}$ 就是补上的 attention 开销（每层每 token 前向约 $4d_{\mathrm{model}}l_{\mathrm{seq}}$，乘 3 约得 12）。
3. **Multi-step 学习率**（本笔记补充）。训练前 80% token 保持最大学习率，80%–90% 降到最大值的 31.6%，最后 10% 降到 10%。与 cosine 相比，它在 80% 处有一个平台，扩训练时可以直接复用前 80% 的 checkpoint；cosine 已经衰减过的部分不能直接接上。
4. **LLaMA 式组件**（本笔记补充）。Pre-Norm 把归一化放在子层输入侧；RMSNorm 只用均方根归一化；SwiGLU 是带门控的 FFN 激活；RoPE 把位置信息编码进 query/key 的旋转；GQA 让多个 query 头共享一组 key/value 头，减少 KV cache 与推理显存。67B 的 64 个 query 头共享 8 组 KV 头，即每组 8 个 query 头。
5. **SFT 与 DPO**（本笔记补充）。SFT 用“指令–回答”对做监督学习；DPO 用“偏好对（chosen/rejected）”直接优化策略，不需要单独训练 reward model。DPO 主要改善开放式生成，不保证标准 benchmark 上涨。

### 数据流

```text
Common Crawl / 网页 / 代码 / 数学 / 中文语料
  → 跨 dump 去重 → 语言/语义质量过滤 → 重混长尾
  → BBPE 分词（100,015）→ 约 2T token
  → 7B/67B decoder-only Transformer
  → 预训练（multi-step LR）→ SFT → DPO → 评测
```

### 数据：先去重，再过滤，最后重混

- **去重**：Table 1 的 8 个数据点显示，单 dump 去重率 22.2%，跨 91 个 dump 达到 89.8%。跨 dump 去重比单 dump 多删约 4 倍文档；这是“aggressive deduplication”的主要收益。
- **过滤**：同时看语言与语义质量，目标是提高信息密度，而不是单纯删短文档。
- **重混**：提高低代表领域的比例，避免语料被少数来源主导。
- **Tokenizer**：Byte-level BPE（BBPE），预分词时禁止跨换行、标点、CJK 等字符类别合并，数字拆成单个 digit；常规词表 100,000，加 15 个 special token 为 100,015，训练时把词表 pad 到 102,400。分词器在约 24GB 多语料上训练。原文没有给中英 token 比例。

### 架构与超参

| 模型 | $n_{\mathrm{layer}}$ | $d_{\mathrm{model}}$ | $n_{\mathrm{heads}}$ | $n_{\mathrm{kv\_heads}}$ | 序列长度 | batch（序列数） | 学习率 | token |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 7B | 30 | 4096 | 32 | 32 | 4096 | 2304 | 4.2e-4 | 2.0T |
| 67B | 95 | 8192 | 64 | 8 | 4096 | 4608 | 3.2e-4 | 2.0T |

Table 2 的列名是 Sequence Batch Size（序列数）：2304/4608 × 4096 = 9.44M/18.87M token，与 Figure 3 蓝星旁标注的 9.2M/19.7M 接近但不完全相等。本笔记只照录原表，不把 2304/4608 直接当作 token 数。

架构“micro design”大体沿用 LLaMA：Pre-Norm + RMSNorm，SwiGLU FFN（中间维 $8/3\,d_{\mathrm{model}}$），RoPE 位置编码；7B 用 MHA，67B 用 GQA。宏观上 7B 是 30 层、67B 是 95 层；作者说这些层数在保持参数量的同时便于 pipeline 切分。与常见做法不同，67B 的参数主要加在深度而不是 FFN 中间维，作者认为这样性能更好，但原文没有给这项设计的单独消融。

初始化标准差 0.006；AdamW（$\beta_1=0.9$、$\beta_2=0.95$、weight decay 0.1）；梯度裁剪 1.0；2000 步 warmup；multi-step 学习率在 80% token 时降到 31.6%，90% 时降到 10%；三阶段比例为 80%/10%/10%。训练用 bf16 计算、fp32 累积梯度；cross-entropy 在 CUDA kernel 内把 logits 转 fp32 并原地写回梯度，以减少显存。权重与优化器状态每 5 分钟异步保存一次，最多丢 5 分钟训练；框架为 HAI-LLM，使用数据/张量/序列/1F1B 流水并行、ZeRO-1 与 FlashAttention，生成评测用 vLLM。

### 超参数 scaling law（原文 Eq (1)）

原文 Eq (1)：

```math
\eta_{\mathrm{opt}} = 0.3118\cdot C^{-0.1250},
\qquad
B_{\mathrm{opt}} = 0.2920\cdot C^{0.3271}.
```

逐项读法：$C$ 是总算力（FLOPs），$\eta$ 是无量纲学习率，$B$ 是 token 计的 batch size。指数一负一正：算力每涨 10,000 倍，$\eta$ 约降 $10^{0.5}\approx3.16$ 倍，$B$ 约涨 $10^{1.308}\approx20$ 倍。代入两个端点可做 sanity check：$C=10^{20}$ 时 $\eta\approx9.9\times10^{-4}$、$B\approx1.02\times10^{6}$ token；$C=10^{24}$ 时 $\eta\approx3.1\times10^{-4}$、$B\approx2.07\times10^{7}$ token（本笔记复算）。这组趋势与“模型越大，学习率越小、batch 越大”的经验一致。

拟合细节：网格搜索在 $10^{17}$ 预算、177M FLOPs/token 的模型上做（Figure 2(a)）；随后在 $10^{17}$–$2\times10^{19}$ 上训练不同 $\eta,B$ 的模型，把泛化误差不超过最小值 0.25% 的点视为 near-optimal，再拟合幂律（Figure 3）。作者在 $10^{20}$、2.94B FLOPs/token 的模型上验证，拟合参数落在最优点附近（Figure 2(b)）。Figure 3 的蓝星是 7B/67B，位置接近拟合带，说明外推到这两个规模没有明显跑偏。

### 模型/数据分配：从 $6N_1$ 到 $M$（原文 Eq (2)–(4)）

原文 Eq (2)：

```math
\begin{aligned}
6N_1 &= 72\,n_{\mathrm{layer}}d_{\mathrm{model}}^2,\\
6N_2 &= 72\,n_{\mathrm{layer}}d_{\mathrm{model}}^2 + 6\,n_{\mathrm{vocab}}d_{\mathrm{model}},\\
M &= 72\,n_{\mathrm{layer}}d_{\mathrm{model}}^2 + 12\,n_{\mathrm{layer}}d_{\mathrm{model}}l_{\mathrm{seq}}.
\end{aligned}
```

逐项读法：第一行是“6× 非 embedding 参数”；第二行加上词表投影的 6× 开销；第三行把 attention 的每 token 开销补进来。$72n_{\mathrm{layer}}d_{\mathrm{model}}^2$ 来自每层约 $12d_{\mathrm{model}}^2$ 个非 embedding 参数再乘 6；$12n_{\mathrm{layer}}d_{\mathrm{model}}l_{\mathrm{seq}}$ 来自 attention 的 $4d_{\mathrm{model}}l_{\mathrm{seq}}$ 前向开销乘 3（前向+反向）。$M$ 不含词表计算，因为作者认为词表对“容量”的贡献小。Table 3 的例子：8 层/512 宽时 $6N_1/M=0.43$、$6N_2/M=1.32$；80 层/8192 宽时分别为 0.92、0.94。小模型上近似误差最大，这正是作者要换度量的原因。

原文 Eq (3)：

```math
M_{\mathrm{opt}}(C),\,D_{\mathrm{opt}}(C)
= \arg\min_{M,D\ \text{s.t.}\ C=MD} L(N,D).
```

逐项读法：在 $MD=C$ 这条双曲线上选 $(M,D)$，使验证损失最小。原文写 $L(N,D)$ 而不是 $L(M,D)$，是记号上的不统一；按上下文，$N$ 就是模型规模的泛称，实际用 $M$ 计算。

原文 Eq (4)：

```math
M_{\mathrm{opt}} = 0.1715\cdot C^{0.5243},
\qquad
D_{\mathrm{opt}} = 5.8316\cdot C^{0.4757}.
```

逐项读法：$M_{\mathrm{opt}}$ 是给定算力下最优的 non-embedding FLOPs/token，$D_{\mathrm{opt}}$ 是对应 token 数。两个指数相加正好为 1，两个系数相乘约 1.0001，所以 $M_{\mathrm{opt}}D_{\mathrm{opt}}\approx C$，与 Eq (3) 的约束自洽（本笔记复算）。代入 $C=10^{20}$ 得 $M_{\mathrm{opt}}\approx5.25\times10^{9}$、$D_{\mathrm{opt}}\approx1.90\times10^{10}$；代入 $C=10^{24}$ 得 $6.57\times10^{11}$ 与 $1.52\times10^{12}$。指数 $a\approx0.524$ 大于 $b\approx0.476$，说明算力增加时模型分到的比例略高于数据。

![图 4：IsoFLOP 曲线与最优模型/数据分配](assets/figure4.png)

*Figure 4（原文 p11）：(a) 固定算力下的 U 形 IsoFLOP 曲线，纵轴是验证集 bits-per-byte；(b)(c) 最优点在 $M$–$C$ 与 $D$–$C$ 平面上的幂律拟合。图中蓝色标注为 67B，标出 4.3e11 FLOPs/token、1.04e12 tokens、4.5e23；按 Eq (4) 复算，这组数与拟合线在 4.5e23 处的点一致，但不是 Table 2 的 2T 实际训练量。图片取自 arXiv v1。*

Figure 5 用同一套拟合预测 7B/67B 的损失：横轴是实际 $C=MD$，两颗蓝星靠近虚线，作者称其“well-predicted”。这检验的是验证集 bits-per-byte，不是下游 benchmark；它说明损失主要由总算力决定，至少在这两个点上如此。

### 数据质量：指数会变（原文 Table 4）

Table 4 的 5 个数据行（全表）：

| 方法/数据 | $a$（$M_{\mathrm{opt}}\propto C^a$） | $b$（$D_{\mathrm{opt}}\propto C^b$） |
| --- | ---: | ---: |
| OpenAI（OpenWebText2，即 Kaplan et al.） | 0.73 | 0.27 |
| Chinchilla（MassiveText，即 Hoffmann et al.） | 0.49 | 0.51 |
| Ours（Early Data） | 0.450 | 0.550 |
| Ours（Current Data） | 0.524 | 0.476 |
| Ours（OpenWebText2） | 0.578 | 0.422 |

读法：数据质量从 early → current → OpenWebText2 提高，$a$ 单调上升、$b$ 单调下降。作者的解释是高质量数据逻辑更清晰、充分训练后预测难度更低，所以新增算力应更多给模型。这是“解释/推测”，不是因果实验；但三组数据的单调性至少说明指数不是普适常数。Table 4 也把本文与 Kaplan/Chinchilla 的差异摆在同一张表里：同样是 OpenWebText2，本文的 $a=0.578$ 与 OpenAI 的 0.73 仍不同，提示数据处理与训练配方也可能影响拟合。

### 预训练配方与 multi-step 学习率

![图 1：multi-step 与 cosine 学习率](assets/figure1.png)

*Figure 1（原文 p6）：1.6B 模型、100B token 的训练损失；(a) multi-step（80/10/10）与 cosine 的末端损失接近；(b) 不同阶段比例的对比，70/15/15 与 60/20/20 的末端损失略低。作者只说为了平衡继续训练的复用比例与性能而选 80/10/10；“更早降学习率会减少可复用比例”是本笔记的解读。图片取自 arXiv v1。*

读图时注意：两条曲线的差距在训练末段很小，作者的原话是“essentially consistent”，不是“multi-step 更好”；Figure 1(b) 的 60/20/20 略低，但作者没有把它当作默认，而是为了平衡继续训练的复用比例与性能。这个取舍是工程性的，不是纯 loss 最优。

训练稳定性方面：bf16 计算 + fp32 梯度累积；in-place cross-entropy 在 kernel 内把 bf16 logits 转 fp32，计算 bf16 梯度并覆盖原 logits；每 5 分钟异步 checkpoint；支持从不同 3D 并行配置恢复。这些细节原文放在 §2.4，主要是工程经验，不影响 scaling law 的结论。

### 对齐：SFT、两阶段 SFT 与 DPO

- **SFT 数据**：约 150 万条中英指令；helpful 1.2M（31.2% 通用语言、46.6% 数学、22.2% 代码），safety 300K。7B 训 4 epoch，67B 训 2 epoch（67B 过拟合更严重）；学习率分别为 1e-5、5e-6。
- **重复率监控**：作者用 3868 条中英 prompt 统计“不终止、反复重复一段文本”的比例；数学 SFT 数据越多，重复率越高，原因是数学推理里有相似模式，弱模型容易学成复读。两阶段 SFT 与 DPO 都能在基本保持 benchmark 的同时降低重复率。
- **两阶段 SFT**：7B 先全量数据，再用纯对话数据做第二阶段；重复率 2.0%→1.4%，GSM8K 63.9→63.0、HumanEval 48.2→48.2、IFEval 38.0→41.2（Table 12）。67B 第一阶段后重复率已低于 1%，第二阶段反而伤分，所以只做一阶段。
- **DPO**：1 epoch、学习率 5e-6、batch 512、warmup + cosine；偏好数据覆盖 helpfulness 与 harmlessness，候选回答由 DeepSeek Chat 生成。DPO 主要改善开放式生成；Table 17 显示标准 benchmark 有小幅波动（MATH 32.6→30.2、HumanEval 73.8→71.3、GSM8K 84.1→85.2），所以“不影响基础能力”应理解为没有系统性大幅下降，不是每项都不降。
- **选择题数据**：作者在对齐阶段试过加 2000 万条中文选择题，MMLU 49.4→60.9、C-Eval 47.0→71.3、CMMLU 49.7→73.8，但 TriviaQA 57.9→57.9、内部 ChineseQA 75.0→74.4，生成式能力没有同步提升；最终不采用，以避免对选择题 benchmark 过拟合（Table 13）。这说明本文的 benchmark 分数对数据配方敏感，读者不应把某一项分数当成“通用智能”的直接度量。

---

## 主要结果

以下数字取自 Table 5–12、Table 17；除注明外均为原文数值，本笔记没有复跑实验。Table 5 共 26 个数据行，下面只摘 8 行；差值是本笔记按原始分数算的百分点。

### 1. Base：数学/代码/推理/中文领先，英文常识并非全面领先

| Benchmark（shots） | LLaMA2 70B | DeepSeek 67B Base | 差值 |
| --- | ---: | ---: | ---: |
| MMLU（5） | 69.0 | 71.3 | +2.3 |
| MATH（4） | 13.5 | 18.7 | +5.2 |
| GSM8K（8） | 58.4 | 63.4 | +5.0 |
| HumanEval（0） | 28.7 | 42.7 | +14.0 |
| MBPP（3） | 45.6 | 57.4 | +11.8 |
| BBH（3） | 62.9 | 68.7 | +5.8 |
| C-Eval（5） | 51.4 | 66.1 | +14.7 |
| CMMLU（5） | 53.1 | 70.8 | +17.7 |

省略的 18 行为 HellaSwag、PIQA、WinoGrande、RACE-Middle、RACE-High、TriviaQA、NaturalQuestions、ARC-Easy、ARC-Challenge、OpenBookQA、DROP、AGIEval、Pile-test、CLUEWSC、CHID、CMath、C3、CCPM。其中 HellaSwag 84.0 vs 84.0 持平，WinoGrande 79.8 vs 80.4、RACE-Middle 69.9 vs 70.1、RACE-High 50.7 vs 54.3、TriviaQA 78.9 vs 79.5、ARC-Challenge 59.0 vs 59.5、OpenBookQA 60.2 vs 60.4、DROP 67.9 vs 69.2 都略低（以下对比均为 DeepSeek 67B 在前、LLaMA2 70B 在后）；PIQA 83.6 vs 82.0、ARC-Easy 76.9 vs 76.5 则略高；Pile-test 的 BPB 0.642 vs 0.649 略好（越低越好）。所以原文的限定是 MATH、GSM8K、HumanEval、MBPP、BBH 和中文基准，而不是所有任务都赢。

7B 对 LLaMA2 7B 的优势小于 67B 对 70B 的优势。作者把原因归为“中英语言冲突对小模型影响更大”：7B 在 HellaSwag、TriviaQA、NaturalQuestions、ARC-Easy/Challenge、OpenBookQA 等英文任务上略低，但在 MMLU、MATH、GSM8K、HumanEval、MBPP、BBH、PIQA、WinoGrande、RACE、DROP、AGIEval 和全部中文基准上都更高（Pile-test BPB 也更低）。这是作者的解释，不是控制实验证明的因果关系。

### 2. Chat：数学/代码大涨，知识题有波动

67B Chat 相对 67B Base：GSM8K 63.4→84.1、MATH 18.7→32.6、HumanEval 42.7→73.8、MBPP 57.4→61.4、BBH 68.7→71.7；7B Chat 的 GSM8K 也从 17.4 升到 63.0。作者认为 base 在数学/代码上“欠拟合”，SFT 补上了大量代码与数学知识；但本笔记判断，分数提升很大程度来自 SFT 数据分布，而不是预训练自然涌现。

知识类题目并非都涨：67B 的 MMLU 71.3→71.1、C-Eval 66.1→65.2、CMMLU 70.8→67.8；TriviaQA 78.9→81.5、NaturalQuestions 36.6→47.0 上升；HellaSwag 84.0→75.7 明显下降（cloze/句子完成任务，纯语言模型更擅长）。作者说 SFT 学的是“推理格式”而不是推理能力，并认为知识题的波动不代表知识获得/丢失；这是合理的解释，但论文没有做因果分离实验。

### 3. 开放式生成：中文强，英文在 DPO 后超过 GPT-3.5

AlignBench（中文，GPT-4-0613 评分，Table 7）：67B Chat 6.43，DPO 6.69；GPT-4-1106-preview 8.01、GPT-4-0613 7.53、GPT-3.5-turbo-0613 6.08。DPO 模型在总分上仅次于两个 GPT-4 版本，高于 ChatGPT 与其他中文模型；但 6.69 与 7.53 仍有明显差距，不能写成“接近 GPT-4”。

MT-Bench（英文，多轮，Table 8）：67B Chat 8.35，DPO 8.76；GPT-3.5-turbo-0613 8.39、GPT-4-1106-preview 9.26。SFT-only 的 8.35 比 GPT-3.5 低 0.04，DPO 后才到 8.76；所以摘要里说 DeepSeek 67B Chat 在中文和英文开放式评测上超过 GPT-3.5，整体结论确实依赖 SFT+DPO；但中文 AlignBench 的 SFT-only 6.43 已高于 GPT-3.5 的 6.08，英文 MT-Bench 才是 DPO 后才超过（8.35→8.76 vs 8.39）。这个区别在引用时不能省。

### 4. Held-out：公开 benchmark 高分不等于新题高分

Table 9：67B Chat 在 LeetCode 17.5、匈牙利高中考试 58、IFEval 55.5；GPT-4 为 48.4、68、79.3；Qwen 72B Chat 为 12.7、52、50.8；Yi-34B Chat 为 7.9、39、48.4；ChatGLM3 6B 为 2.4、32、29.7。ChatGLM3 6B 的 MBPP 52.4 接近 DeepSeek 67B Base 的 57.4，GSM8K 72.3 也高于 67B Base 的 63.4，但在 LeetCode、匈牙利考试和 IFEval 上明显落后——这是作者用 held-out 数据反对“benchmark 刷分”的核心证据。匈牙利考试只有 33 题、人工评分；LeetCode 是 126 题、按全部测试用例通过算 pass@1；IFEval 是 prompt-level loose accuracy。样本不大，不能把几分之差当成稳定排序。另外，论文 v1 的匈牙利考试为 58；官方仓库 README 后来把该考试修订为 65（省略第 16–18 题及一张图片的最低分），两者不是同一评分口径。

### 5. 安全：高分但优势很小，且含拒答

Table 10 的 5 类安全测试合计 2400 题：486/500、473/500、281/300、290/300、767/800，合计 2297/2400≈95.7% 为安全回答（本笔记按表内数字求和；原文没有给总比例，且把“安全回答”和“模型拒答”都算作安全）。Do-Not-Answer 得分 97.8，高于 ChatGPT 97.7、GPT-4 96.5，但低于 LLaMA-2-7B-Chat 99.4、Claude 98.3（Table 11）。97.8 与 97.7 只差 0.1，不能据此宣称安全上全面领先；高拒答率也不等于高有用性。

### 6. Scaling law 的预测力

Figure 5 用 $10^{17}$–$3\times10^{20}$ 的拟合曲线预测 7B/67B 的验证损失，两颗蓝星靠近虚线；作者据此说可以预测“1000× compute budget”的模型。更准确的说法是：预测的是验证集 bits-per-byte，两个大模型点提供了外推检验，但不是独立复现；下游 benchmark 的排名不能由这条曲线直接推出。

---

## 边界与局限

**作者承认的**

- 预训练后知识不持续更新；模型会生成不实信息、错误建议或幻觉。
- 初版中文数据不充分，某些中文特定话题可能欠佳；语料以中英为主，其他语言能力较弱、需谨慎使用。
- Scaling law 只考虑 compute budget $C$（原文 §3.1）；最优超参数可能随模型/数据分配轻微变化，超出 $C$ 的因素留待未来工作。

**读者判断的**

- 拟合范围是 $10^{17}$–$3\times10^{20}$、100M token 验证集；外推到 $10^{24}$ 依赖幂律假设，只有 7B/67B 两个大模型点作检验，没有独立复现。
- 7B/67B 都训 2T token；按 Eq (4) 在各自总算力上并不是最优点（本笔记复算：按 Eq (2) 得 7B/67B 的 $M\approx4.228\times10^{10}$ 与 $4.973\times10^{11}$，$C=MD\approx8.46\times10^{22}$ 与 $9.95\times10^{23}$，再代入 Eq (4) 得 $D_{\mathrm{opt}}\approx0.47$T 与 1.52T）。这说明“用 scaling law 指导”不等于“发布模型是 compute-optimal”；论文没有解释这一选择，读者不应把 2T 当成 Eq (4) 的输出。
- Figure 4 的 67B 蓝色标注为 1.04T token，与 Table 2 的 2T 不是同一口径；不能把 1.04T 当作实际训练量。
- 评测用内部框架，base 按任务用 0–8 shot、chat 多为 0-shot；没有独立复跑；安全分数由作者团队人工标注，2400 题中 2297 题安全（含拒答）。
- 没有给 GPU 小时、成本或集群规模；67B 的 GQA、加深而非加宽等架构改动没有单独消融，不能把性能差异全部归因于这些设计。
- “超过 LLaMA2 70B”是分任务的：数学、代码、推理、中文明显，英文常识/阅读理解多项持平或略低；英文 HellaSwag 只是打平。

---

## 与其他工作的关系

- **Chinchilla / Kaplan**：本文沿用 IsoFLOP 方法，但把模型规模从 $N$ 换成 $M$，并把数据质量作为指数变化的解释变量；Table 4 把本文三组数据与 OpenAI/Chinchilla 的指数放在同一张表，说明“同一方法、不同数据”也会得到不同结论。
- **LLaMA / LLaMA2**：架构沿用 LLaMA 系列；LLaMA2 也是 2T token 训练、但以英文为主，本文用 2T 中英语料作对照。DeepSeek 的差异是中英双语、multi-step 学习率、67B 的 GQA 与加深设计。
- **DeepSeek 系列后续**：§6 预告了代码智能与 MoE 的技术报告（即后来的 DeepSeek-Coder 与 DeepSeekMoE）；本文是这一系列的基础模型报告，不是 MoE 或代码专模型。
- **对读者的用法**：如果你要在自己的数据上复用这套方法，先检查 $M$ 的定义、序列长度与词表是否一致；再用自己的数据重新拟合 $a,b$，不要直接套 0.524/0.476。
