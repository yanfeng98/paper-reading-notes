# Native Sparse Attention: Hardware-Aligned and Natively Trainable Sparse Attention

## 来源信息

| 项 | 内容 |
| --- | --- |
| 标题 | Native Sparse Attention: Hardware-Aligned and Natively Trainable Sparse Attention |
| 作者 | Jingyang Yuan\*、Huazuo Gao、Damai Dai、Junyu Luo、Liang Zhao、Zhengyan Zhang、Zhenda Xie、Y. X. Wei、Lean Wang、Zhiping Xiao、Yuqing Wang、Chong Ruan、Ming Zhang、Wenfeng Liang、Wangding Zeng（15 人；\* 注：Yuan 在 DeepSeek-AI 实习期间完成工作；原文未标通讯作者，只列了 `{yuanjy, mzhang_cs}@pku.edu.cn` 与 `{zengwangding, wenfeng.liang}@deepseek.com` 两个联系邮箱） |
| 机构 | ¹DeepSeek-AI、²北京大学计算机学院多媒体信息处理实验室（Key Laboratory for Multimedia Information Processing；PKU-Anker LLM Lab）、³University of Washington；Yuan 兼署 ¹²，Luo 与 Ming Zhang 只署 ²，Zhiping Xiao 只署 ³，其余 11 人只署 ¹ |
| 来源 | [arXiv:2502.11089v2](https://arxiv.org/abs/2502.11089v2)（2025-02-27）；v1 为 2025-02-16；Subjects：cs.CL; cs.AI; cs.LG |
| 版本 | 本笔记基于 v2（25 页）；v1 为 24 页。v2 相对 v1 主要扩写 §7 Related Work（补 MoA、Longformer、DuoAttention、BUZZ、SepLLM、FastGen/HeadKV、TokenSelect、SeerAttention、MInference 等讨论；SnapKV 在 v1 已有，v2 反而删去 voting/prefill 细节）、扩写 §6.1 辅助损失选块描述、把 Eq (7) 的起始下标从 $1\le i$ 改为 $0\le i$、Eq (8) 维度补成 $\lfloor(t-l)/d\rfloor+1$、Eq (9) 聚合下标从 $(l'/d)j+m+n$ 改为 $(l'/d)j-m-n$ 并新增 $l\le l'$ 前提，并补部分引用、改少量措辞与机构名；实验表格与数字未变。Eq (9) 的方向改动原文未解释（待确认是修正还是笔误）。详见 `audit.md` |
| 仓库编号 | 00248；README 该行编号列指向 arXiv 官方页（arXiv 论文不归档 PDF） |
| 许可 | arXiv 页面为 `nonexclusive-distrib/1.0`，不是 CC 许可 |
| 阅读日期 | 2026-12-01 |

---

## 核心结论

一句话：**NSA 把「稀疏注意力」从推理期的后处理变成预训练期的一等公民——用压缩、选块、滑窗三条并行分支分别覆盖粗粒度全局、细粒度关键块和局部上下文，再用 GQA 分组共享的块级选择内核把理论稀疏度换成真实时延；27B/3B 激活的模型在通用、长文与推理基准上平均不输全注意力，64k 上前向/反向内核分别快 9.0×/6.0×，解码按访存量估算快 11.6×。**

- **解决什么问题**：长上下文下 softmax 注意力的二次成本是训练与推理的共同瓶颈；已有稀疏方法要么只在 prefill 或 decode 单阶段生效，要么与 GQA/MQA 的共享 KV 结构冲突，且大多无法端到端训练。
- **核心想法**：不训练一个额外的「选路器」，而是让压缩分支的注意力分数顺带决定选哪些细粒度块；三条分支各用独立 KV、独立注意力、再用可学习门合并，避免局部模式把长程分支「短路」。
- **怎么做到**：压缩块 $l=32$、步长 $d=16$，选块 $l'=64$、选 $n=16$ 块，滑窗 $w=512$；选择分支的 kernel 按 GQA 组加载同一位置的 $H$ 个 query head，共享同一组 KV 块，保证连续访存与 Tensor Core 利用率。
- **关键结果**：通用基准平均 0.456 对 0.443（9 项中 7 项更高）；LongBench 平均 0.469 对 0.437，比 Exact-Top 高 0.046；64k NIAH 全绿；AIME 24 在 R1 蒸馏 SFT 后 8k/16k 生成上限分别为 0.121/0.146，对 Full Attention-R 的 0.046/0.092。
- **定位**：一篇「结构 + 系统」论文，不是新模型规模或新训练目标；它证明了块级、原生训练的稀疏注意力可以在 27B 量级平均不损质量，并把训练/预填充的真实 kernel 时延打下来；解码的 11.6× 是访存量估算，不是端到端服务吞吐。

---

## 问题

长上下文建模的成本主要落在注意力上。标准因果注意力每层需要 $O(t^2d)$ 的计算与 $O(td)$ 的 KV cache；解码时每生成一个 token 还要把整条 KV cache 从 HBM 读一遍。原文称，解码 64k 上下文时 softmax 注意力可占总时延的 70–80%（这是一句没有给引用的工程估计，不应当成测量值）。

已有的稀疏注意力大致有三类：KV cache 驱逐（H2O、SnapKV）、块级 KV 选择（Quest、InfLLM）、采样/聚类/哈希选择（MagicPIG、ClusterKV、HashAttention）。它们各自能省计算或省显存，但在真实部署里有三个具体问题。

**第一，稀疏只覆盖一个阶段**。H2O 在自回归解码时稀疏，但预填充仍要做密集的注意力图计算与索引构建；MInference 只优化预填充。对「书摘要、代码补全」这类预填充为主的工作负载，或「长思维链」这类解码为主的工作负载，总有一端退化为 Full Attention。

**第二，与 GQA/MQA 的共享 KV 结构冲突**。GQA 让一个 KV head 服务一组 query head，解码时一组只读一份 KV，访存已经被压得很低。如果像 Quest 那样每个 query head 独立选自己的 KV 子集，那么这一组实际要读的 KV 是各头选择的并集：头数越多、选择越分散，省下的计算越多、省下的访存越少，正好抵消 GQA 的收益。这不是实现细节，而是「按头独立选择」与「按组共享 KV」的结构性矛盾。

**第三，多数方法不能端到端训练**。事后套稀疏会迫使模型偏离预训练轨迹：原文引 Chen et al. (2024b) 的观察，top 20% 注意力只覆盖 70% 的总注意力分数，检索头等结构容易被剪掉。把已有方法改造成可训练版本又会遇到两类问题：ClusterKV 的 k-means、MagicPIG 的 SimHash 是离散操作，计算图在这里断开；HashAttention 的 token 级选择要逐 token 从 KV cache 取数，访存不连续，FlashAttention 式的块级流水线用不上，训练吞吐反而下降。

**本文的设定**：骨干是 27B 总参数、3B 激活参数的 GQA + DeepSeekMoE（30 层，hidden 2560，4 个 GQA 组共 64 个 query head，$d_q=d_k=192$、$d_v=128$；72 个路由专家 + 2 个共享专家，top-6，第一层用 SwiGLU MLP 替代 MoE）。先在 8k 长度文本上预训练 270B token（引言写 260B，与 §4.1 不一致），再用 YaRN 在 32k 上继续训练并做 SFT。NSA 要求把每个 query 实际读写的 KV 数 $N_t$ 压到远小于 $t$，同时满足两条硬要求：硬件对齐（预填充与解码都要真加速，而不只是减少理论 FLOPs）和训练友好（算子能进入端到端计算图，而不是推理期插件）。

---

## 核心想法

### 三条分支各管一段

NSA 把「一个 query 该看哪些历史 KV」拆成三个互补的视角：

- **压缩（compression）**：把连续 $l=32$ 个 token 压成一个块表示，步长 $d=16$，块之间重叠 50%。它用 $O(t/d)$ 个压缩 token 保留全局轮廓，回答「大范围里哪一段值得看」。
- **选择（selection）**：在压缩分数的基础上，挑出 $n=16$ 个 $l'=64$ 的连续块，保留细粒度 token。它回答「具体哪几个块里有答案」。
- **滑窗（sliding）**：固定保留最近 $w=512$ 个 token，回答「局部语法与指代」。

三条分支不是简单相加，而是各自做一遍注意力，再用门合并。原因在于**局部模式学得更快**：如果让一个注意力头同时学局部与长程，局部 pattern 会先收敛并主导梯度，压缩/选择分支学不到东西。把三者隔离，并给每条分支独立的 K/V 投影，可以避免梯度干扰与「局部捷径」；代价是 KV 投影参数变成三份。

门 $g_t^c$ 由输入特征经 MLP + sigmoid 得到。原文只给每条分支一个 $g_t^c\in[0,1]$ 的 sigmoid 门，没有提跨分支归一化；按 Eq (5) 看是加权求和而非凸组合（本笔记推断）。

### 选块不需要另训打分器

这是 NSA 与 Quest/InfLLM/SeerAttention 最关键的差别。后三者要么用 query 与块内 key 的坐标 min-max 做启发式打分，要么额外训练一个打分网络并用辅助损失监督；NSA 直接把压缩分支算出的注意力分数 $\mathbf{p}_t^{\mathrm{cmp}}$ 当作块重要性。

当压缩块与选择块对齐（$l'=l=d$）时，选择分数就是压缩分数；不对齐时，按空间重叠关系把压缩分数聚合到选择块上（Eq (9)）。这样做的直接好处是：**没有额外的打分器、没有辅助损失、没有多余的前向**，压缩分支本来就要算，分数是顺带的。

在 GQA/MQA 下，同一组内的 query head 共享 KV。NSA 把组内 $H$ 个头的选择分数相加（Eq (10)），让整组选同一组块。这会牺牲「每个头选不同块」的自由度，但换来的是解码时只读一份连续 KV——这正是 §2.1 指出的、按头独立选择会丢掉的东西。

### 「端到端可训练」具体指什么

需要把话说准。NSA 里真正可微的是：query、压缩 MLP $\varphi$ 产生的压缩 K/V、被选中块的 K/V、注意力权重、门控。不可微的是 top-$n$ 的排序与硬掩码：在**选择分支**里，没被选中的 token 不会得到梯度（它们仍可能通过压缩分支或滑窗分支获得梯度），也没有 straight-through 估计。

所以「natively trainable」的含义是「选择分数来自一条可微的注意力分支，而不是 k-means、SimHash 这类断开计算图的离散模块，也不需要辅助损失」；它不等于「选择操作本身可微」。与 ClusterKV/MagicPIG 相比，NSA 的分数路径是通的；Exact-Top 用真实全注意力分数直接选（oracle），NSA 的选择分数只能靠语言建模损失间接学。

### 硬件对齐：先分清 compute-bound 与 memory-bound

训练与预填充是计算密集的：矩阵乘的算术强度高，瓶颈在 FLOPs，优化目标是少算。解码是访存密集的：每步只生成一个 token，却要读整条 KV cache，算术强度低，优化目标是少读。NSA 的算法对两者分别成立：压缩/选择减少的是每 query 的 K/V 数，因此在训练、预填充、解码三个阶段都减少工作量或访存量。

块级选择是硬件对齐的前提。GPU 对连续块访问的吞吐远高于随机索引读，Tensor Core 也需要连续块；token 级选择（HashAttention）会把 FlashAttention 的块流水线打碎。NSA 的选块是 $l'=64$ 的连续块，压缩块也是连续块，因此可以复用 FlashAttention-2 的压缩/滑窗 kernel，只为选择分支写专用 kernel。除硬件外，§3.3.2 还引 §6.2/Figure 8 的观察：27B Full Attention 模型的注意力分数呈块状聚集，相邻 key 的重要性相近，这是块级选择在分布上的经验依据。

选择分支的专用 kernel 解决的是「同一 query block 内的不同 query 选了不同 KV 块」的问题。FlashAttention 习惯把时间上连续的一批 query 放进 SRAM，但 NSA 的这些 query 可能需要不相交的 KV 块，按 query block 加载会放大访存。NSA 改成：**按 query 位置加载该 GQA 组内全部 $H$ 个 head 的 query（它们共享同一组选块），再顺序加载这组块**。这样 K/V 只读一遍，被 $H$ 个头复用，算术强度接近最优；query/output 的循环放进 Triton 的 grid，因为内层长度（正比于选块数 $n$）在不同 query 间几乎一致。

### 一个算例

取原文配置 $l=32,d=16,l'=64,n=16,w=512$。在 32k 上下文、最后一个 query 上：

- 压缩 token：按 Table 4 的口径约 $s/d=2048$ 个；
- 选择 token：$n l'=1024$ 个；
- 滑窗 token：512 个；
- 合计约 3584 个，对 32768 个全量 KV 是 9.1× 的访存缩减。

Table 4 的 3584 与 5632 按 $s/d+n l'+w$ 计（$s/d$ 在这个配置下是 512 的倍数）。原文 §5.2 写的是 $\lfloor(s-l)/d\rfloor$ 个压缩 token；再加 $n l'=1024$ 与 $w=512$，8k/16k/32k/64k 为 2046/2558/3582/5630，比 Table 4 的 2048/2560/3584/5632 少 2。Table 4 的压缩项实际隐含 $s/d$（512/1024/2048/4096）；按 Eq (7) 的 $+1$ 则是 511/1023/2047/4095，加同样的 1536 后比 Table 4 少 1。三处口径不一致，但不影响 4×/6.4×/9.1×/11.6× 的取整。如果对所有 query 位置取平均，压缩项的平均值是 $s/(2d)=1024$，加上 1024 + 512 正好是 2560——这解释了 LongBench 对比里给基线设置的 2560 token 预算（本笔记复算，原文只说「对应 NSA 在 32k 时的平均激活 token 数」）。在 64k 上同理：$4096+1024+512=5632$，对应 11.6×。

### 代价

- 三条分支各有一套 K/V 投影，参数量与投影 FLOPs 增加；压缩 MLP $\varphi$ 与门控 MLP 也有开销。
- KV cache 本身不缩小：NSA 省的是「每个 query 读多少」，不是「缓存占多少显存」，不能替代 MLA、量化或驱逐。
- 选择 kernel 比标准 FlashAttention 复杂（组内共享、块索引、$B_k\mid l'$ 的分块），且只在 Triton + A100 上验证。
- 27B/3B 激活、270B token 的规模仍是中等规模；更大的模型、MLA 骨干、不同 $H$ 都没有实验。

---

## 方法

### 符号表

| 符号 | 含义 | 维度/取值 |
| --- | --- | --- |
| $\mathbf{q}_t,\mathbf{k}_t,\mathbf{v}_t$ | 位置 $t$ 的 query/key/value | $\mathbb{R}^{d_k},\mathbb{R}^{d_k},\mathbb{R}^{d_v}$ |
| $\mathbf{k}_{:t},\mathbf{v}_{:t}$ | 到位置 $t$ 为止的 key/value 前缀 | $t\times d_k$、$t\times d_v$ |
| $t$ | 当前 query 位置（也是前缀长度） | 变量；$i$ 在 Eq (2) 为 key 下标、在 Eq (7)/(11) 为块下标；$j$ 在 Eq (2) 为归一化求和下标、在 Eq (9) 为选择块下标；$m,n$ 为 Eq (9) 的聚合偏移 |
| $h$ | GQA 组内的 query head 下标 | $1,\dots,H$ |
| $\alpha_{t,i}$ | query $t$ 对 key $i$ 的未归一化注意力权重 | 标量 |
| $d_k,d_v$ | key/query 与 value 的特征维度 | 实验中 192、128 |
| $\tilde{K}_t,\tilde{V}_t$ | 按当前 query 重映射后的 KV 集合 | $N_t\times d_k$、$N_t\times d_v$ |
| $f_K,f_V$ | 重映射函数，输入含 $\mathbf{q}_t$ 与整个前缀 | 由三条分支组成 |
| $c$ | 分支下标，$\mathcal{C}=\{\mathrm{cmp},\mathrm{slc},\mathrm{win}\}$ | 三种取值 |
| $g_t^c$ | 分支 $c$ 的门控分数 | $[0,1]$ |
| $N_t$ | 当前 query 实际保留的 KV 数 | $\sum_c \operatorname{size}[\tilde{K}_t^c]$ |
| $l,d$ | 压缩块长度、相邻块步长 | 32、16 |
| $\varphi$ | 带块内位置编码的可学习 MLP，把 $l$ 个 key 压成一个 | $\mathbb{R}^{l\times d_k}\to\mathbb{R}^{d_k}$ |
| $l'$ | 选择块长度 | 64 |
| $n$ | 选择的块数 | 16（含 1 个初始块、2 个局部块） |
| $w$ | 滑窗长度 | 512 |
| $\mathbf{p}_t^{\mathrm{cmp}}$ | query 对压缩 key 的注意力分数 | $\lfloor(t-l)/d\rfloor+1$ |
| $\mathbf{p}_t^{\mathrm{slc}}$ | 选择块的重要性分数 | 选择块数 |
| $\mathbf{p}_t^{\mathrm{slc}\prime}$ | GQA 组内按头求和后的选择分数 | 选择块数 |
| $H$ | 每个 GQA 组的 query head 数 | 16（64 头 / 4 组） |
| $\mathcal{I}_t$ | 被选中的块下标集合 | $\lvert\mathcal{I}_t\rvert=n$ |
| $\mathbf{o}_t^*$ | 三条分支合并后的注意力输出 | $\mathbb{R}^{d_v}$ |
| $s$ | 解码时已缓存的序列长度 | 变量 |
| $B_k$ | 选择 kernel 的 KV 分块大小 | 满足 $B_k\mid l'$ |

### 前置知识：读懂本节所需的背景

**因果注意力与 KV cache**。标准注意力对位置 $t$ 的输出是所有前缀 value 的加权和，权重由 query 与 key 的点积经 softmax 得到。训练时一次算完整个 $t\times t$ 矩阵；解码时每步只算一行，但要把全部历史 K/V 读进来，所以解码的瓶颈是带宽而不是 FLOPs。

**MQA/GQA**。MHA 每个 query head 有独立的 K/V；MQA 所有 query head 共享一份 K/V；GQA 介于两者之间，把 query head 分成若干组，每组共享一份 K/V。共享的直接效果是 KV cache 变成 $H^{-1}$，解码每步的 KV 读取也变成 $H^{-1}$。NSA 的实验是 4 组、每组 16 个 query head。

**算术强度**。算术强度是「计算操作数 / 访存字节数」。GPU 有一个临界值（峰值算力 / 峰值带宽）：高于它 compute-bound，低于它 memory-bound。训练/预填充的矩阵乘在临界值以上，解码在临界值以下；这决定了 NSA 在训练时省 FLOPs、在解码时省字节。

**FlashAttention**。它把 Q/K/V 切成块，逐块读入 SRAM，用在线 softmax 累积结果，避免把 $t\times t$ 注意力矩阵写回 HBM。它的高性能依赖连续块访问与块内矩阵乘；NSA 的压缩/滑窗分支可直接复用这套 kernel，选择分支则需要按「GQA 组 + 选块索引」重新组织加载顺序。

### 数据流

数据流可以概括为：输入先切成连续块；压缩分支产出块级表示，选择分支用压缩分数挑块，滑窗保留最近 $w$ 个 token；三条分支各自做注意力，最后由门控合并（原文 Figure 2）。

![图 1：NSA 的三分支结构（原文 Figure 2）](assets/fig2-architecture.png)

*图 1（原文 Figure 2）：压缩、选择、滑窗三条并行分支，以及各自产生的注意力 mask。绿色表示需要计算的位置，白色表示可跳过。*

### 标准注意力与重映射框架（原文 Eq (1)–(6)）

原文 Eq (1) 定义 $\mathbf{o}_t=\operatorname{Attn}(\mathbf{q}_t,\mathbf{k}_{:t},\mathbf{v}_{:t})$；Eq (2) 给出具体的 softmax 形式：

```math
\operatorname{Attn}\left(\mathbf{q}_t,\mathbf{k}_{:t},\mathbf{v}_{:t}\right)
=\sum_{i=1}^{t}\frac{\alpha_{t,i}\mathbf{v}_i}{\sum_{j=1}^{t}\alpha_{t,j}},
\qquad
\alpha_{t,i}=\exp\left(\frac{\mathbf{q}_t^\top\mathbf{k}_i}{\sqrt{d_k}}\right)
```

逐项读法：$\mathbf{q}_t$ 是当前 query，$\mathbf{k}_i,\mathbf{v}_i$ 是第 $i$ 个位置的 key/value；$\alpha_{t,i}$ 是未归一化的指数分数，分母对所有 $j\le t$ 归一化；$d_k$ 是 key 维度，用来控制点积随维度增长的方差。因果性体现在求和上限 $t$：位置 $t$ 看不到未来。

原文 Eq (3)：NSA 不改变输出形式，只把参加注意力的 KV 集合换成一个更小的重映射集合。

```math
\tilde{K}_t=f_K(\mathbf{q}_t,\mathbf{k}_{:t},\mathbf{v}_{:t}),\qquad
\tilde{V}_t=f_V(\mathbf{q}_t,\mathbf{k}_{:t},\mathbf{v}_{:t})
```

原文 Eq (4)：

```math
\mathbf{o}_t^*=\operatorname{Attn}\left(\mathbf{q}_t,\tilde{K}_t,\tilde{V}_t\right)
```

逐项读法：$\tilde{K}_t,\tilde{V}_t$ 是依赖当前 query 动态构造的「表示 KV」，$f_K,f_V$ 可以按不同策略拆成多个子映射。注意 $f_K$ 的输入同时含 $\mathbf{q}_t$、前缀 key 和前缀 value：选块由 query 与 key 的分数决定，但选中的位置要同时取出对应的 key 与 value。

原文 Eq (5)：三条子映射的合并方式是加权求和。

```math
\mathbf{o}_t^*=\sum_{c\in\mathcal{C}}g_t^{c}\cdot
\operatorname{Attn}\left(\mathbf{q}_t,\tilde{K}_t^{c},\tilde{V}_t^{c}\right),
\qquad
\mathcal{C}=\{\mathrm{cmp},\mathrm{slc},\mathrm{win}\}
```

逐项读法：$c$ 取压缩、选择、滑窗三种；$g_t^c\in[0,1]$ 是门控分数，由输入特征经 MLP + sigmoid 得到（原文没有说明具体取哪一层特征）；原文只给每条分支一个 sigmoid 门，未提跨分支归一化，按 Eq (5) 看是加权求和而非凸组合（本笔记推断）。每条分支有自己的 $\tilde{K}_t^c,\tilde{V}_t^c$，不是在同一组 KV 上改 mask。

原文 Eq (6)：保留的 KV 总数如下。

```math
N_t=\sum_{c\in\mathcal{C}}\operatorname{size}\left[\tilde{K}_t^{c}\right]
```

逐项读法：$N_t$ 是当前 query 实际参与注意力的 KV 数；NSA 要求 $N_t\ll t$，这就是「稀疏」的定量含义。实验中 32k 时 $N_t\approx 3584$，约为 $t/9$；64k 时约 $t/11.6$。

### 压缩分支（原文 Eq (7)）

```math
\tilde{K}_t^{\mathrm{cmp}}=f_K^{\mathrm{cmp}}(\mathbf{k}_{:t})
=\left\{\varphi\left(\mathbf{k}_{id+1:id+l}\right)\mid
0\le i\le\left\lfloor\frac{t-l}{d}\right\rfloor\right\}
```

逐项读法：$i$ 是压缩块下标，块 $i$ 覆盖位置 $id+1$ 到 $id+l$；$d$ 是相邻块的步长，$d<l$ 使块间重叠，原文说这样能缓解信息碎片化；$\varphi$ 是一个带块内位置编码的可学习 MLP，把这 $l$ 个 key 映射成一个压缩 key。压缩块的数量是 $\lfloor(t-l)/d\rfloor+1$；原文紧随的维度写作 $\lfloor(t-l)/d\rfloor$，少 1（v2 的不一致，见 `audit.md`），这里按集合定义与 Eq (8) 的 $+1$ 理解。因为 $f_K^{\mathrm{cmp}}$ 的输入是 $k_{:t}$，压缩块与后续选择都只覆盖前缀，不会选到未来 token（按 Eq (7) 的 $k_{:t}$ 理解）。value 侧用同样的方式得到 $\tilde{V}_t^{\mathrm{cmp}}$。

直觉：压缩 token 不是「池化后的平均」，而是让模型自己学一个块级摘要；位置编码让 $\varphi$ 知道每个 token 在块内的相对位置，避免块内顺序被完全抹掉。代价是每个压缩 token 仍要过一遍 MLP，且块重叠使计算量约为 $t/d$ 个块 × $l$ 个 key。

### 选择分支（原文 Eq (8)–(12)）

原文 Eq (8)：压缩分支算出的注意力分数可以直接复用为块重要性。

```math
\mathbf{p}_t^{\mathrm{cmp}}
=\operatorname{Softmax}\left(\mathbf{q}_t^\top\tilde{K}_t^{\mathrm{cmp}}\right)
```

逐项读法：$\mathbf{p}_t^{\mathrm{cmp}}$ 是 query 对每个压缩 key 的归一化分数，长度为压缩块数；每个 query head 各算一份，Eq (10) 再在 GQA 组内按头求和。它本来就要在压缩注意力里算，所以拿来做选块分数不增加一次前向。原文此式没有写 Eq (2) 里的 $1/\sqrt{d_k}$ 缩放，本笔记照原文抄，未自行补上。

原文 Eq (9)：当压缩块与选择块的对齐方式不同时，按空间重叠把压缩分数聚合到选择块 $j$。

```math
\mathbf{p}_t^{\mathrm{slc}}[j]
=\sum_{m=0}^{l'/d-1}\sum_{n=0}^{l/d-1}
\mathbf{p}_t^{\mathrm{cmp}}\left[\frac{l'}{d}j-m-n\right]
```

逐项读法：$j$ 是选择块下标；$m,n$ 是哑元下标，按原文的空间关系枚举压缩块偏移；$[\cdot]$ 是向量取元素。原文的前提是 $l\le l'$、$d\mid l$、$d\mid l'$，实验配置 $l=32,l'=64,d=16$ 满足。原文没有展开 $m,n$ 的推导，按空间重叠理解即可。注意 Eq (9) 内层的 $n$ 是哑元下标，与 Eq (11) 的选块数 $n=16$ 同名但无关（原文未区分）。

原文 Eq (10)：GQA/MQA 下，同一组内的 query head 共享 KV，因此要让它们选同一组块；做法是把组内 $H$ 个头的选择分数相加。

```math
\mathbf{p}_t^{\mathrm{slc}\prime}=\sum_{h=1}^{H}\mathbf{p}_t^{\mathrm{slc},(h)}
```

逐项读法：$(h)$ 是组内第 $h$ 个 query head 的分数，$H$ 是组内 query head 数（实验为 16）。求和而不是平均不会改变排序，因此对 top-$n$ 没有影响；它的作用是让整组得到同一个块集合，解码时只读一份 KV。代价是每个头不能独立选择自己最需要的块。

有了块分数，选 top-$n$ 个块并拼接（原文 Eq (11)–(12)）：

```math
\mathcal{I}_t=\left\{i\mid \operatorname{rank}\left(\mathbf{p}_t^{\mathrm{slc}\prime}[i]\right)\le n\right\}
```

```math
\tilde{K}_t^{\mathrm{slc}}
=\operatorname{Cat}\left[\left\{\mathbf{k}_{il'+1:(i+1)l'}\mid i\in\mathcal{I}_t\right\}\right]
```

逐项读法：$\operatorname{rank}(\cdot)$ 按分数降序排名，rank=1 最高；$\mathcal{I}_t$ 是选中的块下标集合，大小 $n$；$\operatorname{Cat}$ 把各块的 key 按原顺序拼起来，得到 $n l'$ 个 token。实验里 $n=16$ 含固定的 1 个初始块与 2 个局部块，剩下 13 个由分数选出；本笔记理解固定块是为了保留 attention sink 与局部连续性（原文只给了这个配置，没有解释原因）。选择块本身不重叠（与压缩块不同），所以拼接后恰好是 $n l'$ 个 token；value 侧同样处理。

### 滑窗分支

滑窗分支保留最近 $w$ 个 token：$\tilde{K}_t^{\mathrm{win}}=\mathbf{k}_{t-w:t}$、$\tilde{V}_t^{\mathrm{win}}=\mathbf{v}_{t-w:t}$。它没有可学习的选块，作用是显式承担局部模式，让压缩/选择分支不必再分心学局部。原文强调三条分支使用**独立的 K/V**，这是为了避免梯度干扰与跨分支的 shortcut；额外开销只是三份投影，相对于注意力主体很小。

### 内核设计

压缩与滑窗可以直接套 FlashAttention-2；选择分支需要定制 kernel，原因是「同一 query block 内的不同 query 可能选不同的 KV 块」。如果按 FlashAttention 的习惯把时间上连续的 query 放在一起，内层循环就要为每个 query 分别加载不相交的 KV，访存被放大。

NSA 的改法是按 **GQA 组**组织：

1. **Group-Centric Data Loading**：对每个 query 位置 $t$，把该组内全部 $H$ 个 query head 的 $Q\in\mathbb{R}^{[H,d_k]}$ 一次载入 SRAM，同时载入它们共享的块索引 $\mathcal{I}_t$。
2. **Shared KV Fetching**：内层循环按 $\mathcal{I}_t$ 顺序加载连续 KV 块 $K\in\mathbb{R}^{[B_k,d_k]}$、$V\in\mathbb{R}^{[B_k,d_v]}$，其中 $B_k$ 是 kernel 分块大小，满足 $B_k\mid l'$。同一份 K/V 被 $H$ 个头复用。
3. **Outer Loop on Grid**：内层长度正比于选块数 $n$，在不同 query 之间几乎一致，因此把 query/output 循环交给 Triton 的 grid scheduler，简化 kernel 并平衡各 SM 的负载。

这套设计同时解决两件事：消除组内重复的 KV 传输（算术强度接近最优），以及把计算均匀分到各 SM。原文 Figure 3 画出了 Grid Loop（按组加载 Q）与 Inner Loop（按索引加载 K/V）的关系；绿色块在 SRAM，蓝色块在 HBM。

### 与已有方法的结构差异

- **相对 Quest/InfLLM**：它们用 query 与块内 key 的启发式统计量（坐标 min-max、代表 key）打分，NSA 用压缩分支的注意力分数；前者不需要训练但召回率低，后者随模型一起学。
- **相对 H2O/SnapKV、ClusterKV/MagicPIG、HashAttention**：驱逐类方法缩小 cache、NSA 不驱逐；聚类/哈希方法计算图断开、NSA 的分数可回传；HashAttention 是 token 级、访存不连续，NSA 是 $l'=64$ 的块级选择，能利用 Tensor Core。
- **相对 Full Attention**：NSA 的输出形式完全一样，只是每个 query 的 KV 集合不同；结构上只替换注意力层、不改 MLP/MoE，但三条分支的独立 K/V 与门控是新参数，仍需按 NSA 方式预训练，不能直接把已有 Full Attention 权重换过来。

---

## 主要结果

**通用基准不降反升，但幅度很小**。Table 1 的 9 项里 NSA 有 7 项高于 Full Attention，平均 0.456 对 0.443（+0.013）；两项更低：MMLU 0.565 对 0.567（−0.002）、MBPP 0.466 对 0.482（−0.016）。提升主要在推理类：DROP +0.042、GSM8K +0.034、BBH +0.024；MATH 只高 0.001。原文把这解释为稀疏预训练迫使模型关注重要信息，但这只是相关性，没有消融证明。

| 指标（shot） | Full Attn | NSA |
| --- | --- | --- |
| MMLU（5-shot Acc.） | 0.567 | 0.565 |
| MMLU-PRO（5-shot Acc.） | 0.279 | 0.286 |
| CMMLU（5-shot Acc.） | 0.576 | 0.587 |
| BBH（3-shot Acc.） | 0.497 | 0.521 |
| GSM8K（8-shot Acc.） | 0.486 | 0.520 |
| MATH（4-shot Acc.） | 0.263 | 0.264 |
| DROP（1-shot F1） | 0.503 | 0.545 |
| MBPP（3-shot Pass@1） | 0.482 | 0.466 |
| HumanEval（0-shot Pass@1） | 0.335 | 0.348 |
| 平均 | 0.443 | 0.456 |

*表 1（原文 Table 1）：为适配页面宽度，把原文的 2 行 × 10 列（9 个指标 + 平均）按指标转置为 10 行 × 2 列（模型作列）；数值与 shot 设置逐项对应原文，未做取舍。*

通用基准的样本大多落在稀疏基线的局部窗口内，§4.2 说这些方法此时等价于 Full Attention，因此 Table 1 只列 Full Attention 对照。

Figure 4 的预训练 loss 曲线显示 NSA 稳定收敛且略低；原文称 consistently outperforming，但两条曲线大部分区间几乎重合，不能读成显著更低。

**LongBench 的优势更明显，但基线是推理期方法**。NSA 平均 0.469，比 Full Attention 高 0.032、比 Exact-Top 高 0.046。Table 2 只含作者保留的 10 个子集；原文 p12 明确排除了部分低分子集，0.469 不能直接当作官方全量 LongBench 平均。分项上，多跳 QA（HPQ +0.087、2Wiki +0.051）、代码理解（LCC +0.069）、段落检索（PassR-en +0.075）提升最大；三项低于 Full Attention：MFQA-en −0.009、GovRpt −0.017、PassR-zh −0.010。所有稀疏基线被设成每 query 2560 token，与 NSA 在 32k 的平均激活数对齐（见核心想法的算例）；该 2560 预算按 StreamLLM 口径含 128 leading + 512 local，NSA 的 2560 是压缩/选择/滑窗的平均激活数，二者组成不完全同构（本笔记判断）；NSA 的预算还随位置变化，越靠后的 query 读得越多，因此「同等稀疏度」只是平均值意义上的对齐。更重要的是，这些基线是 inference-stage 方法，原文没有说明它们与 NSA 共享同一条预训练轨迹；本笔记判断，Table 2 的差距混合了「原生训练」与「结构」两个因素，原文也明确说稀疏基线不支持训练（§4.2）。

**64k NIAH 全绿，但只证明了「不退化」**。Figure 5 在 64k 上下文的各个深度、各个位置都是 1.0；原文归因于压缩负责全局扫描、选择负责精确定位。图里没有 Full Attention 的对照热图，因此这只能说明 NSA 在 64k 检索上没有掉点，不能说明它比 Full Attention 更强。

**R1 蒸馏后的 AIME 提升很大，但条件很特定**。原文说小模型上 RL 效果有限，所以改用 DeepSeek-R1 蒸馏的 10B token、32k 数学推理轨迹做 SFT，得到 Full Attention-R 与 NSA-R；AIME 24 上每题采样 16 条（温度 0.7、top-p 0.95）取平均。8k 生成上限：0.121 对 0.046（+0.075）；16k：0.146 对 0.092（+0.054）。这是单一基准、单一后训练配方、27B 级模型的结果；不能外推到 RL 或更大模型。

**效率：训练/预填充是真实 kernel 时延，解码是访存估算**。Figure 6 在 8 张 A100 上比较 Triton 版 NSA kernel 与 Triton 版 FlashAttention-2：64k 时前向 9.0×、反向 6.0×；前向在 8k/16k/32k 分别是 2.1×/3.8×/6.3×，反向是 1.1×/2.0×/3.4×。解码的 11.6× 来自 Table 4 的「等价 token 访存量」：64k 时 NSA 每步约 5632 个 token，Full Attention 是 65536，二者之比 11.6；Table 4 自己写的是「Expected Speedup」，不是实测解码时延。Figure 1 右侧把 11.6× 与 9.0×/6.0× 并排，读者容易把三者都当成端到端实测，这是需要区分的地方。

![图 2：Triton kernel 的前向/反向时延与加速比（原文 Figure 6）](assets/fig6-speed.png)

*图 2（原文 Figure 6）：左前向、右反向；蓝色是 FlashAttention-2，橙色是稀疏选择 kernel，绿色是压缩/滑窗 kernel，红色箭头标加速比。64k 处前向 9.0×、反向 6.0×。*

---

## 边界与局限

**作者承认的**：

- 短序列上 NSA 未必能发挥效率优势；原文在通用评测里也承认「may not fully leverage its efficiency advantages on shorter sequences」。
- 稀疏基线不支持训练，所以思维链推理只比较了 Full Attention-R，没有与 Quest/InfLLM 等原生训练版本对比。

**读者判断的**：

- **实验覆盖有限**。只覆盖 27B/3B 激活、270B token 的 8k 预训练 + 32k 继续训练；没有更大模型或更多 token 的结果（原文未讨论该局限）。
- **KV cache 没有变小**。NSA 省的是每 query 的读取量，不是缓存占用；在显存受限的部署里，它不能替代 MLA、量化或驱逐。原文没有声称省显存，但「稀疏」一词容易被误读。
- **解码 11.6× 是估算**。Table 4 只给等价 token 数与「Expected Speedup」，没有解码 kernel 的实测时延、吞吐或批次条件；Figure 1 把三者并列，削弱了这个区别。
- **只测了 GQA + Triton + A100**。没有 MHA、MLA、H100/Blackwell、CUDA 原生 kernel 的对照；9.0×/6.0× 是相对 Triton FlashAttention-2，不是相对 CUDA FA2/FA3 的最强实现。
- **组内共享选块牺牲了按头选择的自由度**。$H=16$ 时，一个头需要的块可能被同组其他头的分数淹没；原文没有报告按头选择的消融，也没有报告选块召回率；与 Exact-Top 的差距只有 Table 2 的端到端分数（+0.046），没有召回率层面的分析。
- **没有结构消融**。三条分支缺一不可、$l/d/l'/n/w$ 的取值、门控是否必要，都没有逐项实验；Figure 7 只在 3B 模型上比较了 Full Attention、两种替代选择策略与 NSA 的 loss，不是完整的组件消融。
- **「端到端可训练」有边界**。top-$n$ 排序与硬掩码仍不可微，选择分支里未选中的 token 没有梯度（压缩/滑窗分支仍可回传）；NSA 的贡献是分数路径可微、无需辅助损失，不是让离散选择本身可微。
- **Table 2 的优势有混淆**。基线是推理期稀疏方法，NSA 是原生稀疏预训练；两者不在同一条训练轨迹上，不能把 +0.032 全部归给「块级结构」。
- **原文自身的数字/引用小问题**：引言写 260B token、§4.1 写 270B；Eq (7) 的集合有 $\lfloor(t-l)/d\rfloor+1$ 个元素，紧随的维度却写 $\lfloor(t-l)/d\rfloor$；§5.2 的 $\lfloor(s-l)/d\rfloor$ 与 Table 4 的 $s/d$ 相差 2（Eq (7) 的 $+1$ 相差 1）；70–80% 时延占比没有引用；Figure 1 的推理柱与 Table 3 的哪一档（8k 还是 16k）没有说明。详见 `audit.md`。

---

## 与其他工作的关系

- **与 MLA（DeepSeek-V2/V3）**：MLA 压的是 KV cache 的表示，NSA 省的是每 query 的读取量，二者正交；NSA 的实验用 GQA 而非 MLA，能否在 MLA 上保持收益没有验证（本笔记判断，不是原文结论）。
- **与 DSA（DeepSeek-V3.2）**：同一机构 DeepSeek-AI 的后续工作 DSA 把选路交给一个独立的 lightning indexer，按 token 选 top-2048 KV entry，并用 dense 注意力的分布做 KL 监督；NSA 是按块选、分数来自压缩分支、没有独立 indexer 与辅助损失。两者都让稀疏选择进入训练流程，但选择粒度与监督方式不同。
- **与推理期稀疏方法（Quest/InfLLM、H2O/SnapKV、ClusterKV/MagicPIG/HashAttention）**：它们多在推理期做启发式选块、驱逐或聚类/哈希；NSA 的块重要性来自可微的压缩注意力，且与 GQA 分组共享绑定。驱逐/量化可以与 NSA 叠加，但论文没有做组合实验。
