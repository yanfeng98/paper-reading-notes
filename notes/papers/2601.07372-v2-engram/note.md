# Engram: Conditional Memory via Scalable Lookup

## 来源信息

| 项 | 内容 |
| --- | --- |
| 标题 | Conditional Memory via Scalable Lookup: A New Axis of Sparsity for Large Language Models |
| 作者 | Xin Cheng\*、Rui Tian\*、Wangding Zeng、Damai Dai、Qinyu Chen、Bingxuan Wang、Zhenda Xie、Kezhao Huang、Xingkai Yu、Chengqi Deng、Shangyan Zhou、Chenggang Zhao、Zhewen Hao、Yukun Li、Han Zhang、Zhengyan Zhang、Yixuan Wei、M.Y Xu、Huishuai Zhang、Dongyan Zhao、Wenfeng Liang（21 人；\* 同等贡献） |
| 机构 | ¹Peking University；²DeepSeek-AI（多数作者署 ²，第一作者 Xin Cheng 署 ¹,²） |
| 来源 | [arXiv:2601.07372v2](https://arxiv.org/abs/2601.07372v2)（[PDF](https://arxiv.org/pdf/2601.07372v2)，35 页）；v1 为 2026-01-12（33 页） |
| 版本 | 本笔记基于 v2（2026-07-12，35 页）；README/上游归档 00150 为 v1（33 页）；v1/v2 未逐页 diff |
| 许可 | CC BY 4.0（arXiv abs 页） |
| 代码 | [deepseek-ai/Engram](https://github.com/deepseek-ai/Engram)（Apache-2.0；提供 demo，不是完整训练代码） |
| 阅读日期 | 2026-12-12 |

---

## 核心结论

一句话：**Engram 把经典 N-gram embedding 现代化成一个 $O(1)$ 查表的「条件记忆」模块，在固定总参数与激活参数下，用约 20%–25% 的稀疏参数预算换掉部分 MoE 专家，同时提升知识、推理、代码和长上下文；真正有价值的不是「加一张大表」，而是给出了 MoE 与记忆之间的分配律，以及「确定性寻址 → 预取/卸载」的系统路径。**

- **解决什么问题**：标准 Transformer 没有原生的查表原语，命名实体、固定搭配等静态知识只能靠早期 attention/FFN 逐层重建；MoE 只扩展条件计算，不提供记忆。
- **核心想法**：把局部 N-gram 当作离散 key，哈希到巨大的 embedding 表，取回静态向量，再用当前 hidden state 做门控后注入中间层；它与 MoE 是两条互补的稀疏轴。
- **怎么做到**：tokenizer 压缩、多头哈希、上下文门控、depthwise 因果卷积、多分支参数共享；只放在第 2、15 层，而不是每层都加。
- **关键结果**：27B 总参数 / 3.8B 激活 / 262B token 下，Engram-27B 对同参数同 FLOPs 的 MoE-27B 在 MMLU 上 +3.0、CMMLU +4.0、BBH +5.0、ARC-Challenge +3.7、HumanEval +3.0、MATH +2.4；长上下文 Multi-Query NIAH 从 84.2 升到 97.0。
- **定位**：不是替代 MoE，而是与条件计算并列的第二条稀疏轴；收益来自「静态局部模式多、主机内存/存储便宜」的场景，代价是表存储、门控/卷积开销和放置调优。

---

## 问题

语言建模并不是同质任务。原文把它拆成两类：**组合推理**需要深层、动态的计算；而**知识检索**面对的大量文本是局部的、静态的、高度模板化的，例如命名实体、固定搭配和公式化表达。经典 N-gram 模型之所以在这些模式上有效，是因为它们可以把局部上下文直接映射成一次查表，而不必“算”出来。

标准 Transformer 缺少这种查表原语。原文用 Table 3（转引自 Ghandeharioun et al. 2024 的 PatchScope 例子）说明代价：要表示实体 “Diana, Princess of Wales”，模型在第 1–2 层只识别出 Wales，第 3 层仍是 Wales，第 4–5 层才到 Princess of Wales，第 6 层才形成完整实体。这个例子不是 Engram 的实验结果，而是用来说明：一个本可以写进静态查找表的关联，被拆成了多层 attention/FFN 的运行时重建，占用了本可以留给高层推理的深度。

MoE 解决的是另一个问题。它通过条件计算稀疏激活专家，在不按比例增加 FLOPs 的情况下扩大容量；但所有稀疏预算仍然分配给“计算”，模型没有专门的参数区域来存放静态模式。于是出现一个结构性错配：**MoE 越强，模型越擅长动态计算；但静态检索仍然要靠计算模拟。**

已有的 N-gram embedding 工作已经接近这个想法，但大多把 N-gram 表当作外部增强：N-Grammer 从离散潜在表示构造 N-gram，OverEncoding 在输入层把 N-gram embedding 与词嵌入平均，SCONE 依赖辅助 f-gram 模型并引入额外训练 FLOPs，BLT 在字节级做哈希 N-gram。原文认为它们缺少两件事：一是在严格 iso-parameter、iso-FLOPs 协议下与 MoE 正面对比；二是把记忆访问当作系统设计的一等公民，而不是输入层的一次性拼接。OverEncoding 在稀疏 MoE backbone 上甚至没有带来有意义的提升。

本文的设定因此很明确：固定总参数 $P_{\mathrm{tot}}$ 和每 token 激活参数 $P_{\mathrm{act}}$，只把非激活参数 $P_{\mathrm{sparse}}$ 在 MoE 专家与 Engram 表之间重新分配；backbone 仍是 MLA + MoE + mHC，不改层内主体算子。要回答的是：在同样的参数和算力下，应该给“计算”多少、给“记忆”多少。

---

## 核心想法

### 条件记忆：第二条稀疏轴

MoE 的稀疏性是**条件计算**：根据 hidden state 动态选择专家，选中的专家做矩阵乘。Engram 的稀疏性是**条件记忆**：根据输入 token 的局部上下文确定性地选择记忆槽位，取回静态向量。两者都让总参数远大于每 token 实际使用的参数，但一个是“算”，一个是“查”。

这个区分很重要，因为它决定了系统行为。MoE 的路由依赖运行时 hidden state，索引在 forward 之前不可知；Engram 的索引只依赖 token ID，序列一旦确定，所有查表地址都可以提前算出来。这正是后面能把 100B 参数表放到主机内存、用 PCIe 预取而不显著掉吞吐的前提。

### 为什么是 N-gram 查表

N-gram 是语言里最自然的离散 key：位置 $t$ 的 2-gram 覆盖“当前词 + 前一个词”，3-gram 覆盖“当前词 + 前两个词”。自然语言 N-gram 又服从 Zipf 分布，少数高频模式覆盖绝大多数访问，因此可以用多级缓存把高频表项放在 HBM/DRAM，把长尾放在更大的慢速存储里。

直接把所有 N-gram 参数化是不可能的：词表 128k 时，3-gram 的组合空间是 $128000^3$ 量级。Engram 用哈希把任意 N-gram 映射到固定大小的表，并用多个哈希头降低碰撞影响。查表成本与表大小无关，所以表可以从几亿参数扩展到几十亿甚至上百亿，而不增加每 token 的专家计算。

### 五个现代化改造

经典 N-gram embedding 直接拿来用并不够。原文的 Engram 做了五处改造：

1. **tokenizer 压缩**：标准 subword tokenizer 为了无损重建，会给 `Apple` 与 `␣apple` 分配不同 ID；Engram 先用 NFKC、小写化等归一化把语义等价的 token 折叠成 canonical ID，使有效词表缩小 23.43%（128k tokenizer，Appendix C），提高相同参数下的语义密度。
2. **多头哈希**：每个 N-gram 阶用 $K$ 个哈希头，分别映射到质数大小的表；单个头的碰撞由其他头补足，拼接后得到更稳的记忆向量。
3. **上下文门控**：取回的向量是上下文无关的先验，可能因碰撞或多义性而噪声很大；Engram 用当前 hidden state 作为 query、记忆向量投影出的 key/value 做标量 gate，让“记忆与当前上下文是否一致”决定注入强度。
4. **短卷积**：门控后的 value 序列再过一层 depthwise 因果卷积，扩大局部感受野并增加非线性；卷积核为 4，膨胀率设为最大 N-gram 阶数。
5. **多分支共享**：backbone 使用 mHC 的多分支残差流；Engram 在所有分支间共享一张表和 $W_V$，但每个分支有自己的 $W_K$，从而在保持参数效率的同时允许分支特异的选择行为。

### 分配律：U 形而不是“越多越好”

在固定 $P_{\mathrm{tot}}$ 与 $P_{\mathrm{act}}$ 时，定义 $P_{\mathrm{sparse}}=P_{\mathrm{tot}}-P_{\mathrm{act}}$，再把其中比例 $\rho$ 分给 MoE 专家、$1-\rho$ 分给 Engram 表。$\rho=1$ 是纯 MoE；$\rho<1$ 减少 routed experts，把释放的参数换成记忆槽位。

原文在两个算力档（$2\times10^{20}$ 与 $6\times10^{20}$ FLOPs）都看到 U 形：$\rho\to1$ 时模型没有专门记忆，静态模式仍要靠深度重建；$\rho\to0$ 时模型失去条件计算，动态推理变差，记忆无法替代计算。最优点在 $\rho\approx75\%$–$80\%$，也就是把约 20%–25% 的稀疏预算给 Engram。10B 档（$6\times10^{20}$）验证损失从 $\rho=100\%$ 的 1.7248 降到最优点附近的 1.7109（$\Delta=0.0139$）；即使把 MoE 分配压到 $\rho\approx40\%$，性能仍与纯 MoE 基线相当。

这不是说 20% 是普适常数。原文在 5.7B/9.9B 两个档位、固定稀疏比 $P_{\mathrm{tot}}/P_{\mathrm{act}}\approx10$ 下验证了最优点稳定（$\rho\approx75\%$–$80\%$）；换稀疏比或更大规模是否仍成立，原文没有验证。

### 一个走通的例子

以原文 §6.5/Figure 7 的句子 “Only Alexander the Great could tame the horse Bucephalus.” 为例。位置 `Great` 的后缀 3-gram 是 `(Alexander, the, Great)`；原文的可视化显示这里的 gate 强烈激活，属于它所说的“多 token 命名实体”模式。原文只报告 $\alpha_t$，没有验证取回表项的语义；本笔记把它理解为“key 负责局部模式、gate 负责上下文消歧”，若 `Great` 出现在 “a great idea” 里，key 不同，gate 也可能因不匹配而关小。这个语义解释是笔者的补充，不是原文的实验结论。

### 代价

- **存储与计算**：27B 配置的 Engram 表约 5.7B 参数，40B 配置约 18.5B；这些参数不参与每 token 的专家计算，但需要显存或主机内存。查表本身是 $O(1)$（相对表大小），但 key/value 投影、门控点积和短卷积仍有 dense 计算，所以“$O(1)$ 检索”不等于“模块总算术为零”。
- **碰撞与多义**：哈希碰撞无法完全消除，多头只是缓解；原文没有报告碰撞率或碰撞对下游的影响。
- **放置**：放得太深，建模收益下降；放得太浅，门控拿不到足够上下文。原文的折中是第 2、15 层，并用系统预取窗口来掩盖访存。

---

## 方法

### 符号表

| 符号 | 含义 | 维度 / 取值 |
| --- | --- | --- |
| $X=(x_1,\ldots,x_T)$ | 输入 token 序列 | $T$ 为序列长度 |
| $x_t,x'_t$ | 原始 / 压缩后的 token ID | $x'_t=\mathcal{P}(x_t)$ |
| $\mathcal{P}:V\to V'$ | tokenizer 压缩映射 | 满射；NFKC、小写化等 |
| $g_{t,n}$ | 位置 $t$ 的后缀 $n$-gram | $(x'_{t-n+1},\ldots,x'_t)$ |
| $n,N$ | N-gram 阶数 / 最大阶 | $n=2,\ldots,N$；$N=3$ |
| $K,k$ | 哈希头数 / 头索引 | $K=8$；$k=1,\ldots,K$ |
| $M_{n,k}$ | 第 $(n,k)$ 张表的槽位数 | 原文称取质数 |
| $\varphi_{n,k}$ | 确定性哈希函数 | multiplicative-XOR |
| $z_{t,n,k}$ | 哈希索引 | $[0,M_{n,k})$ |
| $\mathbf{E}_{n,k}$ | 第 $(n,k)$ 张 embedding 表 | $M_{n,k}\times(d_{\mathrm{mem}}/K)$（按 demo/上下文） |
| $\mathbf{e}_{t,n,k}$ | 取回的头向量 | $\mathbb{R}^{d_{\mathrm{mem}}/K}$ |
| $\mathbf{e}_t$ | 拼接后的记忆向量 | $\mathbb{R}^{(N-1)d_{\mathrm{mem}}}=\mathbb{R}^{2560}$（按 demo 读法） |
| $d_{\mathrm{mem}}$ | 每个 N-gram 阶的拼接维度 | 1280（按 demo 结构理解为每阶；总维 2560） |
| $\mathbf{H}^{(\ell)},\mathbf{h}_t$ | 第 $\ell$ 层 hidden / 位置 $t$ 的 hidden | $\mathbb{R}^{T\times d}$ / $\mathbb{R}^{d}$ |
| $d$ | 隐藏维度（Eq (4) 的点积维度） | 2560；§2.1 以 $\mathbb{R}^{T\times d}$ 定义，§4.1 给出 2560 |
| $\mathbf{W}_K,\mathbf{W}_V$ | Key / Value 投影 | $\mathbb{R}^{d\times (N-1)d_{\mathrm{mem}}}$（推断） |
| $\mathbf{k}_t,\mathbf{v}_t$ | 投影后的 key / value | $\mathbb{R}^{d}$ |
| $\alpha_t$ | 标量门控；$\sigma$ 为 sigmoid | $(0,1)$ |
| $\tilde{\mathbf{V}}$ | 序列级门控 value | $\mathbb{R}^{T\times d}$ |
| $w,\delta$ | 卷积核 / 膨胀率 | $w=4$；$\delta=N=3$ |
| $\mathbf{Y}$ | Engram 输出 | $\mathbb{R}^{T\times d}$ |
| $M,m$ | 分支数 / 分支索引 | $M=4$；$m=1,\ldots,M$ |
| $\mathbf{h}_t^{(m)}$ | 第 $m$ 分支 hidden | $\mathbb{R}^{d}$ |
| $\mathbf{W}_K^{(m)}$ | 分支专属 Key 投影 | $\mathbb{R}^{d\times (N-1)d_{\mathrm{mem}}}$（推断） |
| $\alpha_t^{(m)}$ | 分支门控 | $(0,1)$ |
| $\mathbf{u}_t^{(m)}$ | 分支输出 | $\alpha_t^{(m)}\mathbf{W}_V\mathbf{e}_t$ |
| $P_{\mathrm{tot}},P_{\mathrm{act}},P_{\mathrm{sparse}}$ | 总 / 激活 / 非激活参数 | $P_{\mathrm{sparse}}=P_{\mathrm{tot}}-P_{\mathrm{act}}$ |
| $\rho$ | 给 MoE 的稀疏预算比例 | $[0,1]$ |

注意原文有两个不同的 $M$：$M_{n,k}$ 是表槽位数，$M$ 是分支数；本笔记按上下文区分。

### 前置知识：读懂本节所需的背景

**MoE 与 DeepSeekMoE**。MoE 把 FFN 换成多个专家，每个 token 只激活 top-$k$ 个 routed experts，另加始终激活的 shared experts。总参数 $P_{\mathrm{tot}}$ 包含所有专家，激活参数 $P_{\mathrm{act}}$ 只包含 shared 与被选中的 routed experts；因此 $P_{\mathrm{sparse}}=P_{\mathrm{tot}}-P_{\mathrm{act}}$ 是“不增加每 token FLOPs 的免费容量”。本文的 Engram-27B 把 routed experts 从 72 降到 55，把释放的约 5.7B 参数换成 Engram 表，保持 $P_{\mathrm{tot}}$ 与 $P_{\mathrm{act}}$ 不变。

**mHC 多分支残差**。mHC（Manifold-Constrained Hyper-Connections）把残差流扩展成 $M$ 条并行分支，用可学习的连接权重在分支间混合；本文默认 $M=4$。Engram 与分支结构正交，但为了效率做了参数共享：所有分支共用一张 embedding 表和 $W_V$，每个分支只保留自己的 $W_K^{(m)}$。这样 $M$ 个门控可以并行算，且线性投影能融合成一次 FP8 矩阵乘。

**N-gram 哈希**。经典 N-gram 用局部窗口预测下一个 token；fastText 把 subword 信息加进词向量；OverEncoding 把哈希 N-gram embedding 与词嵌入平均。Engram 沿用“哈希查表”的骨架，但把表放在中间层、用门控注入，并把表容量纳入与 MoE 的联合分配。

**LogitLens 与 CKA**。LogitLens 把中间层 hidden state 直接投影到词表，比较它与最终输出分布的 KL 散度，用来衡量“这一层离可预测有多远”。CKA 用两组表示的 Gram 矩阵计算相似度，用来比较不同模型/不同层的表示结构；本文用它判断 Engram 的浅层是否在功能上对应 MoE 的更深层。

### 数据流

一句话：tokenizer 压缩 → 后缀 N-gram → 多头哈希查表 → 拼接成 $\mathbf{e}_t$ → $W_K/W_V$ 投影 → 用当前 hidden 做门控 → 短卷积与残差 → 写回 $\mathbf{H}^{(\ell)}$。

### 检索：压缩词表与多头哈希

Engram 先做 tokenizer 压缩。对位置 $t$ 的原始 token $x_t$，用预计算的满射 $\mathcal{P}$ 映射到 canonical ID $x'_t$，再构造后缀 $g_{t,n}=(x'_{t-n+1},\ldots,x'_t)$（$n=2,\ldots,N$）。这一步把 `Apple`、`␣apple` 这类语义等价但 ID 不同的 token 折叠到一起，使 128k 词表缩小 23.43%。压缩后的 N-gram 才是记忆表的 key。

对每个阶 $n$ 和每个哈希头 $k$，用确定性函数 $\varphi_{n,k}$ 把 N-gram 映射到表索引，再取回向量（原文 Eq (1)）：

```math
z_{t,n,k}\triangleq\varphi_{n,k}(g_{t,n}),\qquad
\mathbf{e}_{t,n,k}=\mathbf{E}_{n,k}[z_{t,n,k}]
```

逐项读法：$z_{t,n,k}$ 是第 $(n,k)$ 张表里的槽位编号；$\varphi_{n,k}$ 在原文实现为轻量的 multiplicative-XOR 哈希；$\mathbf{E}_{n,k}$ 是质数大小的 embedding 表，$\mathbf{e}_{t,n,k}$ 是取回的行。表大小与每 token 的查表次数无关，所以这是“用存储换容量”的稀疏轴。

所有阶、所有头的向量拼成最终记忆向量（原文 Eq (2)）：

```math
\mathbf{e}_t\triangleq
\mathop{\Vert}_{n=2}^{N}\mathop{\Vert}_{k=1}^{K}\mathbf{e}_{t,n,k}
```

逐项读法：$\Vert$ 表示拼接；$n$ 从 2 到 $N=3$，$k$ 从 1 到 $K=8$，所以每个位置最多取回 $(N-1)K=16$ 个头向量，再拼成 $(N-1)d_{\mathrm{mem}}=2560$ 维。原文 Eq (2) 把拼接后的总维也记作 $d_{\mathrm{mem}}$，而 Appendix A 的 Engram Dim=1280 按 demo 结构与 5.7B 表参数更吻合地读作每阶维度（原文没有唯一说明）；本笔记按 1280/阶、总维 2560 写。多头的作用是让不同哈希函数覆盖同一 N-gram，单个头碰撞时其他头仍能提供信息；每个头各自有一张表，而不是把一套槽位分给 $K$ 个头。

### 融合：上下文门控与短卷积

取回的 $\mathbf{e}_t$ 是上下文无关的先验。Engram 用当前 hidden state $\mathbf{h}_t$ 作为 query，把记忆向量投影成 key/value（原文 Eq (3)）：

```math
\mathbf{k}_t=\mathbf{W}_K\mathbf{e}_t,\qquad
\mathbf{v}_t=\mathbf{W}_V\mathbf{e}_t
```

然后对 query 和 key 分别做 RMSNorm，算标量 gate（原文 Eq (4)）：

```math
\alpha_t=\sigma\!\left(
\frac{\operatorname{RMSNorm}(\mathbf{h}_t)^\top
\operatorname{RMSNorm}(\mathbf{k}_t)}{\sqrt{d}}
\right)
```

逐项读法：$\sigma$ 是 sigmoid，所以 $\alpha_t\in(0,1)$；分子是两个归一化向量的点积，衡量“当前上下文”和“取回记忆”的语义对齐；分母 $\sqrt{d}$ 防止维度增大时点积过大。若记忆与上下文矛盾（碰撞、多义、或者这个 N-gram 只是碰巧出现），$\alpha_t$ 会趋近 0，记忆被抑制；若一致，则增强注入。

门控后的 value 为 $\tilde{\mathbf{v}}_t=\alpha_t\mathbf{v}_t$。序列级记为 $\tilde{\mathbf{V}}\in\mathbb{R}^{T\times d}$。再过一层短卷积（原文 Eq (5)）：

```math
\mathbf{Y}=\operatorname{SiLU}\!\left(
\operatorname{Conv1D}\!\left(\operatorname{RMSNorm}(\tilde{\mathbf{V}})\right)
\right)+\tilde{\mathbf{V}}
```

逐项读法：`Conv1D` 是 depthwise 因果卷积，核大小 $w=4$，膨胀率 $\delta$ 设为最大 N-gram 阶数（3）；SiLU 增加非线性；右边的 $\tilde{\mathbf{V}}$ 是残差，保证卷积子块从 identity 开始（$\mathbf{Y}=\tilde{\mathbf{V}}$），整个 Engram 注入仍是 $\alpha_t\mathbf{v}_t$。原文在 §4.1 明确把卷积参数初始化为零，以严格保持训练起点的 identity mapping。这里的 $d$ 是隐藏维度（§2.1 以 $\mathbb{R}^{T\times d}$ 定义，§4.1 给出 2560）。

最后通过残差写回 backbone：$\mathbf{H}^{(\ell)}\leftarrow\mathbf{H}^{(\ell)}+\mathbf{Y}$，再进入该层的 Attention 与 MoE。注意顺序：Engram 在 attention 之前注入，所以按论文的层号记法，第 2 层的 Engram 只能看到第 1 层 attention 之后的上下文；原文说，一层 attention 已足够提供有意义的 contextualized $h_t$，这正是第 2 层优于第 1 层的原因。

### 多分支与放置

在 mHC 的 $M=4$ 条分支中，所有分支共享 embedding 表和 $W_V$，但每个分支有独立的 $W_K^{(m)}$。第 $m$ 条分支的门控为（原文 Eq (6)）：

```math
\alpha_t^{(m)}=\sigma\!\left(
\frac{\operatorname{RMSNorm}(\mathbf{h}_t^{(m)})^\top
\operatorname{RMSNorm}(\mathbf{W}_K^{(m)}\mathbf{e}_t)}{\sqrt{d}}
\right)
```

逐项读法：$\mathbf{h}_t^{(m)}$ 是第 $m$ 条残差流的 hidden state；$\mathbf{W}_K^{(m)}$ 让不同分支用不同的方式“问”同一份记忆；共享的 $W_V$ 保证 value 只有一份，$M$ 个门控可以融合进一次 dense FP8 矩阵乘。分支输出为 $\mathbf{u}_t^{(m)}=\alpha_t^{(m)}\mathbf{W}_V\mathbf{e}_t$，再按 mHC 的连接方式写回各分支（原文没有展开写回公式）。

放置是一个双向约束。建模上，越早注入越能在 backbone 消耗深度之前卸掉局部模式重建；但太早时 hidden state 还没有足够全局上下文，门控精度差，分支之间也还没有足够的表示分化。系统上，越深放置，前面层的计算时间越长，越能掩盖主机内存预取延迟。原文的折中是第 2 层和第 15 层（30 层模型）；3B/12 层的消融显示单模块放在第 2 层最好（验证损失 1.770），第 1 层更差，总体越深越差；把同样的 1.6B 预算拆成两个模块放在第 2、6 层（1.768）又优于单模块。

### 分配律

定义三个参数口径：$P_{\mathrm{tot}}$ 是总可训练参数（不含词嵌入与 LM head），$P_{\mathrm{act}}$ 是每 token 激活参数，$P_{\mathrm{sparse}}=P_{\mathrm{tot}}-P_{\mathrm{act}}$ 是不增加每 token FLOPs 的“免费”容量。把 $P_{\mathrm{sparse}}$ 按比例 $\rho$ 分给 MoE、$1-\rho$ 分给 Engram（原文 Eq (7)）：

```math
P_{\mathrm{MoE}}^{(\mathrm{sparse})}=\rho P_{\mathrm{sparse}},
\qquad
P_{\mathrm{Engram}}=(1-\rho)P_{\mathrm{sparse}}
```

逐项读法：$\rho=1$ 时所有稀疏预算给 routed experts，退化为纯 MoE；$\rho<1$ 时减少 routed experts，把释放的参数换成 Engram 槽位。因为每个 token 只取固定数量的槽位，增加槽位只增加 $P_{\mathrm{tot}}$，不增加每 token 的专家 FLOPs。实验固定 $P_{\mathrm{tot}}$ 与 $P_{\mathrm{act}}$，并保持 $P_{\mathrm{tot}}/P_{\mathrm{act}}\approx10$；$2\times10^{20}$ 档为 $P_{\mathrm{tot}}\approx5.7$B、$P_{\mathrm{act}}=568$M，$6\times10^{20}$ 档为 $P_{\mathrm{tot}}\approx9.9$B、$P_{\mathrm{act}}=993$M。

这里要区分“表大小不增加 FLOPs”和“整个模块不增加 FLOPs”。key/value 投影、门控点积和短卷积仍是 dense 计算；原文的 iso-FLOPs 论证主要建立在激活参数匹配上，没有把 Engram 的这部分开销单独计入。这个口径问题在「边界与局限」里展开。

### 系统实现

训练时，巨大的 embedding 表按模型并行切分到多张 GPU；forward 用 All-to-All 收集当前 token 命中的行，backward 再把梯度分发回去，因此表容量可以随加速器数量线性扩展。推理时，表可以整体放在主机 DRAM；由于索引只依赖 token ID，系统在对应层执行之前就能算出所有地址，异步预取并把 PCIe 传输与前面 block 的计算重叠。放置越深，可掩盖延迟的窗口越长，但建模上又希望早注入，所以需要硬件—算法协同设计；Zipf 分布进一步允许多级缓存（高频放 HBM/DRAM、长尾放 NVMe）。

原文用 nano-vLLM 做了一个保守的推理实验：把 100B 参数的 Engram 层插到第二个 block，整张表放在主机 DRAM，所有检索都走 PCIe，不做 Zipf 缓存。H800 上 512 条序列、长度 Uniform(100,1024)，4B dense 的吞吐从 9,031.62 降到 8,858.28 tok/s（−1.92%），8B dense 从 6,315.52 降到 6,140.02 tok/s（−2.78%）。这是“没有缓存”的上界式测量，不是完整 27B 模型的端到端结果。

---

## 主要结果

### 预训练设置

四个模型都是 30 层、hidden 2560、MLA 32 头、mHC 扩展率 4、Muon 优化器、128k 词表、4096 序列长度、batch 1280、50k 步、262B token，并使用相同的数据课程（§4.1/Appendix A）。Dense-4B 是 4.1B 总参数 / 3.8B 激活（不含 token embedding）；MoE-27B 是 26.7B / 3.8B，2 个 shared + 72 个 routed experts（top-6）；Engram-27B 把 routed experts 降到 55（$\rho=74.3\%$），加入 5.7B 的 Engram 表，总参数仍 26.7B；Engram-40B 保持 2+55 专家，把 Engram 表扩大到 18.5B，总参数 39.5B，激活仍 3.8B。Engram 配置为 $N=3$、$K=8$、$d_{\mathrm{mem}}=1280$、层 [2,15]。

### Table 1 节选

原文 Table 1 共 29 个 benchmark 数据行；下表选 11 行，省略 18 行：MMLU-Redux、C-Eval、AGIEval、ARC-Easy、TriviaQA、TriviaQA-ZH、PopQA、CCPM、HellaSwag、PIQA、WinoGrande、RACE-Middle、RACE-High、C3、MBPP、CruxEval-i、CruxEval-o、MGSM。数值照原文转写；本表不复制原文的加粗强调（原文 Table 1 的表题未说明加粗含义）；原文的 5 个模型元数据行在上文用文字列出。

| 基准（指标） | #Shots | Dense-4B | MoE-27B | Engram-27B | Engram-40B |
| --- | :-: | :-: | :-: | :-: | :-: |
| Pile (loss) | – | 2.091 | 1.960 | 1.950 | 1.942 |
| Validation (loss) | – | 1.768 | 1.634 | 1.622 | 1.610 |
| MMLU (Acc.) | 5 | 48.6 | 57.4 | 60.4 | 60.6 |
| MMLU-Pro (Acc.) | 5 | 21.1 | 28.3 | 30.1 | 31.3 |
| CMMLU (Acc.) | 5 | 47.9 | 57.9 | 61.9 | 63.4 |
| BBH (EM) | 3 | 42.8 | 50.9 | 55.9 | 57.5 |
| ARC-Challenge (Acc.) | 25 | 59.3 | 70.1 | 73.8 | 76.4 |
| DROP (F1) | 1 | 41.6 | 55.7 | 59.0 | 60.7 |
| HumanEval (Pass@1) | 0 | 26.8 | 37.8 | 40.8 | 38.4 |
| GSM8K (EM) | 8 | 35.5 | 58.4 | 60.6 | 62.6 |
| MATH (EM) | 4 | 15.2 | 28.3 | 30.7 | 30.6 |

### 结果说明了什么

- **Engram-27B 在全部 29 个 benchmark 行上都优于同参数、同激活参数的 MoE-27B**（Table 1, p9）。除了知识类（MMLU +3.0，摘要/§1 写 +3.4、表值为 +3.0；MMLU-Pro +1.8、CMMLU +4.0），推理类（BBH +5.0、ARC-Challenge +3.7、DROP +3.3）和代码/数学（HumanEval +3.0、MBPP +1.6、GSM8K +2.2、MATH +2.4）也有提升，说明收益不只是“多记了一些事实”。
- **分配律的 U 形在实验上成立**。10B 档最优点在 $\rho\approx80\%$，验证损失 1.7248 → 1.7109；$\rho\approx40\%$ 仍与纯 MoE 相当，说明 MoE 与 Engram 互补。无限记忆区间也呈 log-linear：3B MoE backbone（$P_{\mathrm{act}}=568$M、100B token）上槽位从 $2.58\times10^5$ 扫到 $10^7$（原文称最多约 13B 参数），验证损失随槽位数在 log 空间近似线性下降，同样内存预算下 Engram 的损失更低、能扩展到更大的表。
- **Engram-40B 继续降低预训练损失，但没有在每个任务上严格超过 27B**：HumanEval 38.4 vs 40.8、MBPP 46.2 vs 48.2、MATH 30.6 vs 30.7、C3 61.8 vs 63.6 都更低；原文推测这是欠训练造成的，并指出 40B 与基线的损失差在训练末期仍在扩大。
- **组件消融**：3B MoE + 1.6B Engram（12 层、100B token）的参考配置（第 2、6 层）验证损失 1.768（基线 1.808）；单模块放在第 2 层最好（1.770），把同样预算拆成两个模块放第 2、6 层（即参考配置）又优于单模块。去掉多分支融合、上下文门控、tokenizer 压缩的回归最大；去掉短卷积只轻微变差；固定 1.6B 预算下 4-gram 略差（§6.2/Figure 5, p15–16）。
- **长上下文**：扩展训练用 YaRN、32k 上下文、5,000 步（30B token），比较 41k/46k/50k checkpoint。iso-loss（Engram-27B 46k vs MoE-27B 50k，预训练损失同为 1.63）下 LongPPL 的 Book/Paper/Code/L-CoT 为 4.19/2.84/2.45/13.59，基线 4.38/2.91/2.49/14.16；Multi-Query NIAH 97.0 vs 84.2，Variable Tracking 87.2 vs 77.0，FWE 98.6 vs 73.0（其余 MK/MV/QA 见 Table 2）。iso-FLOPs（50k）进一步到 4.14/2.82/2.44/13.41、MQ 97.0、VT 89.0；82% 预训练 FLOPs 的 41k 模型也能在 LongPPL 上与基线持平，RULER 多数指标更高（VT 83.2 vs 77.0、FWE 99.6 vs 73.0）。但并非所有指标都赢：Single NIAH 在 50k/46k/41k 分别为 99.3/97.6/99.6，均低于基线 100.0；CWE 在 46k/41k 为 4.3/3.8，低于基线 4.5，而 50k 的 5.9 高于 4.5（该指标越高越好），不是例外。原文 Table 2 的表题说“across all metrics”，与表值不完全一致；本笔记按表值写成“多数指标更高，S 全部低于基线，CWE 仅 46k/41k 低于基线”（§5.1–5.2/Table 2, p11–12）。
- **机制证据**：LogitLens 的逐层 KL 在 Engram 上更小，尤其是早期层；在 Few-NERD 命名实体末 token 上，CKA 显示 Engram-27B 第 5 层的表示最接近 MoE 第 12 层，原文据此认为浅层承担的功能更像“更深”的层。原文 §6.5/Figure 7（p19）还定性显示 gate 在多 token 命名实体、固定短语和中文成语/历史人名上激活（如 “Alexander the Great”“the Milky Way”“四大发明”“张仲景”）。把 Engram 输出在推理时完全抑制后，事实知识类只保留 29%–44%（TriviaQA 29%），阅读理解保留 81%–93%（C3 93%），支持“Engram 是参数化知识的主要仓库、backbone 负责上下文”的分工（§6.1/Figure 4, p13–14；§6.3/Figure 6, p17）。
- **系统**：100B 参数表全部放主机 DRAM、所有检索走 PCIe 时，4B/8B dense 的吞吐只下降 1.92%/2.78%；这是无缓存的上界测量，说明确定性寻址的预取能把检索开销压到很小（§6.4/Table 4, p18）。

![图 1：Engram 架构](assets/fig1-engram-architecture.png)

*Figure 1（原文 p3）：输入 token 先经词表嵌入与 Transformer block；Engram 用 2-gram/3-gram 哈希查表，取回向量后与 hidden state 做门控，再经过短卷积和残差写回。图中两条路径分别对应 $n=2$ 与 $n=3$（即 $N=3$）；8 个哈希头以叠层示意，未逐头展开。*

![图 3：稀疏容量分配与 Engram 扩展](assets/fig3-sparsity-allocation.png)

*Figure 3（原文 p7）：左图是 $\rho$ 的 U 形曲线（2e20 与 6e20 两个算力档，使用不同纵轴刻度）；右图是无限记忆区间，槽位数从约 $2.6\times10^5$ 到 $10^7$，验证损失在 log 空间近似线性下降，同样内存预算下 Engram 的损失低于 OverEncoding，且能扩展到更大的表。*

---

## 边界与局限

**作者承认的局限**：

- 原文认为 Engram-40B 可能仍处于欠训练状态：它没有在每个任务上严格超过 Engram-27B，且损失差在训练末期仍在扩大，因此 40B 的结论是“尚未饱和”，不是“更大一定更好”。
- 4-gram 在固定 1.6B 预算下略差于 2/3-gram，原文推测是容量被从更频繁的 2/3-gram 模式稀释；更高阶 N-gram 在更大表容量下是否有益，原文没有验证。
- 系统实验是保守基线：所有检索都走 PCIe、没有 Zipf 缓存，因此 2.8% 是开销上界，不是优化后的实际值；多级缓存只给机制，没有命中率/延迟数据。

**读者判断的局限**：

- 主实验规模是 27B 总参数（另有 39.5B 的 Engram-40B）/ 3.8B 激活 / 262B token，且评测以多选题和 EM/F1 为主；没有指令微调、开放生成/对话或 agent 评测，代码/数学虽有 Pass@1/EM，但都是短答案生成，不能直接外推到前沿模型。
- “iso-FLOPs”主要按激活参数匹配，key/value 投影、门控和卷积的 FLOPs 没有单独计入；$O(1)$ 指的是检索槽位数不随表大小增长，不是模块总算术为零。
- 27B 规模只对比了内部 MoE/Dense 基线，没有外部记忆方法；OverEncoding 只在 3B 无限记忆扫描中作为基线，SCONE 只作定性讨论（原文说它引入额外训练 FLOPs，未纳入严格 iso-compute）。除 Engram-40B 的表规模扩展（5.7B→18.5B）外，27B 上没有表大小的 iso-param 消融；哈希头数、碰撞率、27B 上的放置层数也没有（放置只在 3B/12 层上扫过）。
- LogitLens/CKA 是相关性证据，不是因果证明；敏感性实验在推理时直接抑制 Engram 输出，造成训练—推理不一致，事实知识的骤降不能完全归因于“知识只存在 Engram 里”。基准污染、prompt 细节和多次运行方差也没有报告。

---

## 与其他工作的关系

- **MoE / DeepSeekMoE / mHC / MLA**：MoE 是条件计算，Engram 是条件记忆；两者共享 $P_{\mathrm{sparse}}$ 预算，本文的核心贡献之一就是把这条预算的分配变成可测量的 U 形规律。backbone 直接复用 DeepSeek 系列的 MLA、DeepSeekMoE 与 mHC；Engram 与这些算子正交，改的是“容量从哪里来”，不是层内 attention/FFN 的形式。
- **OverEncoding / SCONE / N-Grammer / BLT**：都利用 N-gram 或哈希 embedding 扩展容量；Engram 的差异在于中间层注入、上下文门控、与 MoE 的联合分配，以及确定性寻址带来的预取/卸载。
- **PKM / PEER / RETRO / REALM**：PKM/PEER 是参数化 key-value 记忆，RETRO/REALM 是非参数化外部检索；Engram 既不是外部语料索引，也不是 learned router，而是用输入 N-gram 直接寻址的端到端参数表。
