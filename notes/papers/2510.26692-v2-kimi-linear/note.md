# Kimi Linear: An Expressive, Efficient Attention Architecture

## 来源信息

| 项 | 内容 |
| --- | --- |
| 标题 | Kimi Linear: An Expressive, Efficient Attention Architecture（PDF 首页全大写） |
| 作者 | Kimi Team（59 位个人作者；`∗` 表示已离开团队，`#` 表示外部合作者；未标通讯作者） |
| 机构 | Kimi Team（Moonshot AI）；附录 A 另列 Soochow University、HKUST (Guangzhou)、MIT、Hangzhou Institute of Medicine, CAS 四个单位 |
| 来源 | [arXiv:2510.26692v2](https://arxiv.org/abs/2510.26692v2)（cs.CL; cs.LG），v2 日期 2025-11-01；许可 CC BY-NC-ND 4.0；v1 2025-10-30 → v2，本笔记基于 v2（28 页），未下载 v1 比对 |
| 阅读日期 | 2026-11-07 |
| 归档说明 | arXiv 来源，按仓库策略不归档 PDF；仓库清单编号 00132 |

---

## 核心结论

一句话：**Kimi Linear 把 Gated DeltaNet 的标量遗忘门换成逐通道门（KDA），用受限 DPLR（把 $a$、$b$ 都绑到 $k$ 上）加 UT 变换把它做成可分块并行的核；再按 3:1 交错 KDA 与 NoPE 的 MLA，在同配方、同 1.4T token 的对照里多数基准超过全注意力基线（作者称「首次」），并把 1M 上下文相对 full-MLA 的 KV cache 按层数比例降到约四分之一、解码吞吐在更大 batch 下最高提到 6.3×。**

- **改了什么**：在 delta rule 的 rank-1 修正前加逐通道对角门 $\operatorname{Diag}(\alpha_t)$，$\alpha$ 有 $d_k$ 个分量而不是一个标量；作者把它解释为「更细粒度的权重衰减」。
- **怎么做到可分块**：把递推展开成块内/块间两部分，用 WY 表示与 UT 变换把 rank-1 更新压成矩阵乘；转移矩阵写成受限 DPLR，使二级分块矩阵计算从 4 个减到 2 个、再省约 3 个矩阵乘，算子效率约提升 100%。
- **架构**：骨干沿用 Moonlight，48B 总参 / 3B 激活，256 专家中激活 8 个（原文写「含 1 个共享专家」），首层 dense；每 3 层 KDA 接 1 层 MLA，所有 MLA 用 NoPE，位置与近因交给 KDA；输出门为低秩 Sigmoid，保留短卷积。
- **关键结果**：预训练 14 项里 12 项单独最优（MATH 并列、EvalPlus 落后 GDN-H 60.2 vs 63.1）；SFT 后 12 项里 9 项最优；长上下文平均 54.5，高于 MLA 52.2、GDN-H 51.2、Kimi Linear (RoPE) 51.8。
- **效率**：预填充在 512K / 1M 为 2.3× / 2.9×；batch=1 的 TPOT 为 1.8× / 2.2×；6.3× 是 Figure 1b 更大 batch 下的系统数字（1.84 ms vs 11.48 ms），不是单序列 TPOT；KV cache 约为 full-MLA 基线的 25%。
- **适合谁**：要在 1M 上下文、解码密集的 agent/RL 场景里换掉全注意力、又不想放弃全局检索的团队。不宜把「全面超过全注意力」当结论直接引用——论文自己的表格有明确反例，主结果也只在 3B 激活规模、1.4T token 上成立。

---

## 问题

### 线性注意力的两个老瓶颈

softmax 注意力的成本随序列长度二次增长，KV cache 线性增长；在长程 agent、工具调用、RL rollout 这些解码密集的场景里，这两项直接压住吞吐与上下文长度。线性注意力把状态压成固定大小的矩阵，推理变成常数时间与常数内存，代价是**有限状态容量**：精确复制、长距离检索、细粒度选择都弱于全注意力。

过去几年缩小差距主要靠两条线：

- **门控/衰减**：从数据无关的标量衰减（RetNet）到数据相关的标量门（Mamba2），再到逐通道对角门（GLA）。门控决定「旧记忆以多快速度被忘掉」，是线性注意力表达力的核心旋钮。
- **delta rule**：DeltaNet 把状态更新解释成对重构损失 $\lVert S^\top k - v\rVert^2$ 的在线梯度下降，因而有 rank-1 的「写错就改」修正；GDN 在此基础上加标量遗忘门，相当于对 fast weight 做权重衰减。

Kimi Linear 的出发点很直接：**GDN 的门是每个 head 一个标量，粒度太粗；GLA 有逐通道门但没有 delta rule**。把两者合起来，就是 KDA。

### 为什么还要混合，而不是纯线性

纯线性注意力的固定状态再大，精确复制与长距离检索仍然吃紧。已有做法是混合：大部分层用线性注意力，少数层保留全注意力，负责全局内容交互。混合有两种切法：

- **层内混合**（intra-layer）：同一层里混不同 head 或不同机制。表达灵活，但异构计算路径让分布式并行、KV 管理、核融合都更复杂。
- **层间混合**（inter-layer）：按固定比例堆叠不同层。基础设施简单，KV cache 只存在于全注意力层，适合工程落地。

本文选层间混合，比例做消融后取 **3:1**（3 层 KDA 对 1 层 MLA）。作者称这是质量—吞吐的最佳折中，且规则重复的结构便于 KV 管理与并行优化。

### 位置编码也要重排

RoPE 是当前全注意力的事实标准，但它对 base frequency 敏感，扩上下文时常要调频率或上 YaRN。本文让**所有 MLA 层用 NoPE**，位置与近因信息完全交给 KDA 的衰减门；§6.1 的理由是门控 delta rule 的转移矩阵数据相关、可学习，可看成比 RoPE 正交旋转更一般的「乘性位置编码」，逐通道 $\alpha$ 又提供了类似 RoPE 逐维频率的细粒度。NoPE 还带来一个工程好处：MLA 在推理时可以转成纯 MQA。

### 本文的设定与前提

对照必须同骨干、同参数量、同配方、同 1.4T token——否则「混合线性追平全注意力」的结论会被参数量或数据差异污染。这条前提也决定了主结果只在 48B 总参 / 3B 激活这一档成立；更早的对照（纯 MLA、混合 GDN）则分别代表「保检索但费 KV」与「省 KV 但门控粗」两个极端。

---

## 核心想法

### 一句话

线性注意力的表达力来自「状态怎么被改写」，而不是状态有多大：给每个通道一个独立的遗忘速度，同时保留 delta rule 的写入修正，就能在不放弃分块并行的前提下把检索能力补回来。

### 直觉

把状态矩阵 $S_t$ 想成一张「key 维度 × value 维度」的记忆表。每次读入 $(k_t, v_t)$，delta rule 做两件事：先沿当前 key 方向擦掉旧内容（$\mathbf{I}-\beta_t k_t k_t^\top$），再写入 $v_t$。GDN 在擦除前整体乘一个标量 $\alpha_t$，所有通道同速变旧；KDA 换成 $\operatorname{Diag}(\alpha_t)$，第 $j$ 个 key 通道有自己的 $\alpha_t^{(j)}$，于是「这一维还记得、那一维已经该忘」可以同时发生。

### 一个具体读法

以「记住上一个 token 的位置」为例：若某个通道的 $k$ 分量在这个 token 上很强，delta rule 会把近期内容写进对应行；$\alpha_t^{(j)}$ 大表示这一维还没到该忘的时候，小则下一批 token 就会把它冲掉。位置信息不必依赖 RoPE 那种固定旋转频率，而是由「这一维衰减得多慢」隐式编码——这正是 §6.1 把 KDA 称为「乘性位置编码」的意思。

### 为什么这样能成立

- **逐通道门把「遗忘」变成可分辨的操作**：标量门只能整体衰减，模型无法同时做到「保留位置信息」和「丢弃过时内容」；逐通道后这两件事可以分配给不同维度。
- **delta rule 保住了「写错就改」**：纯门控（GLA）只有衰减没有 rank-1 修正，写错的记忆要等衰减掉；KDA 二者都有。
- **受限 DPLR 让分块可行**：分块并行要求转移矩阵能写成 $D - a b^\top$ 并在块内求逆。KDA 把 $a,b$ 都绑到 $k$ 上，形式仍是 DPLR，但 $1/\Gamma$ 的数值敏感与二级分块开销都可控。
- **3:1 混合补最后一块短板**：固定状态再精细也做不了精确复制；每 4 层留 1 层全注意力，把这部分能力交回 MLA。

### 与已有做法的区别

| 机制 | 遗忘 | 写入修正 | 本笔记中的定位 |
| --- | --- | --- | --- |
| GLA | 逐通道对角门 | 无 | 门够细，但没有 delta rule |
| GDN | 每个 head 一个标量门 | rank-1 | 有修正，但门粒度粗 |
| 一般 DPLR | 对角 $D$ + 两个自由 rank-1 向量 | rank-1 | 表达力最全，但二级分块要构造 4 个 $C\times C$ 矩阵、对 $1/\Gamma$ 敏感 |
| **KDA** | 逐通道对角门 | rank-1 | 二级分块只需 2 个（$A_{kk},A_{qk}$），再省约 3 个矩阵乘 |

### 一个走通的账（本笔记复算）

只看单 head 的注意力部分，令 $d_k=d_v=d_h=128$、块长 $C=64$，KDA 的每序列成本（单 head、序列长 $T$）约为 $6Td_h^2+3TCd_h+TC^2$，全注意力同为每序列 $2T^2d_h$，两者在 $T\approx 496$ token 处相当。也就是说 496 token 之后线性成本低于二次成本——这是「二级分块 4→2」值得做的量级来源。实际 crossover 还受投影、kernel 效率与并行度影响，不能直接当成端到端结论。

### 代价

- **工程复杂度**：块内要对下三角矩阵做前向替换求逆，这是逐行的非矩阵乘，无法完全交给 Tensor Core；预填充与解码要维护两套 kernel（分块核与循环核）。
- **NoPE 依赖门控学得好**：位置信息全部押在 $\alpha$ 上；Table 5 的 RoPE 对照说明在这套架构与数据里 NoPE 是加分的，但这是本架构内的结论。
- **推理收益不平均**：KDA 层是常数状态，但 MLA 层仍要读随序列增长的 KV cache，长序列解码成本由这 1/4 的层主导。
- **规模未验证**：主结果只有 3B 激活；5.7T 发布版只与 16B 的 Moonlight 比，不是等参数对照。

---

## 方法

### 符号表

| 符号 | 含义 | 维度 / 取值 |
| --- | --- | --- |
| $t$、$[t]$ | token 下标；$[t]$ 表示第 $t$ 个块的块下标 | — |
| $r$、$i$、$j$ | 块内位置下标 | $1\le i,j,r\le C$ |
| $T$、$L$ | 序列长度；原文 §2.1 用 $L$（块数 $L/C$），本笔记正文用 $T$ | — |
| $C$ | 分块并行的块长 | 64 |
| $\mathbf{S}_t$、$\mathbf{S}_{[t]}$、$\mathbf{S}^r_{[t]}$ | KDA 状态矩阵：逐 token / 块首（即 $\mathbf{S}^0_{[t]}$，也等于上一块的块末状态）/ 块内第 $r$ 个位置 | $d_k\times d_v$ |
| $\mathbf{k}_t,\mathbf{v}_t,\mathbf{q}_t$ | 单 head 的 key / value / query | $d_k$ / $d_v$ / $d_k$ |
| $\mathbf{o}_t$ | 单 head 输出 | $d_v$ |
| $\alpha_t$ | 逐通道遗忘门，第 $j$ 个分量为 $\alpha_t^{(j)}$ | $d_k$ 维，取值 $[0,1]$ |
| $\beta_t$ | delta rule 的写入强度 | 标量，由 Sigmoid 给出 |
| $\mathbf{I}$、$\operatorname{Diag}(\cdot)$ | 单位阵、对角矩阵算子 | $d_k\times d_k$ |
| $\operatorname{Tril}(\cdot)$、$\operatorname{StrictTril}(\cdot)$ | 下三角（含对角）/ 严格下三角（不含对角）掩码 | $C\times C$ |
| $d_k,d_v,d_h$ | key / value 每头维度；原文也用 $d_h$ 记 head 维 | 均 128 |
| $d$ | 模型隐藏维（$\mathbf{x}_t\in\mathbb{R}^d$） | 原文未给数值 |
| $\gamma^r_{[t]}$ | 块首到位置 $r$ 的累计衰减 $\prod_{k=1}^{r}\alpha^k_{[t]}$ | $d_k$ 维 |
| $\gamma^{i\to j}_{[t]}$ | 位置 $i$ 到 $j$ 之间的累计衰减（下标约定见「分块并行 I」末尾） | $d_k$ 维 |
| $\Gamma^{i\to j}_{[t]}$ | 把 $\gamma^i_{[t]},\dots,\gamma^j_{[t]}$ 按行堆叠 | $C\times d_k$ |
| $\mathbf{A}_{[t]}$ | 元素为 $\gamma^i/\gamma^j$ 的衰减比矩阵（原文 §2.1） | $C\times C$ |
| $\mathbf{Q}_{[t]},\mathbf{K}_{[t]},\mathbf{V}_{[t]},\mathbf{O}_{[t]}$ | 第 $t$ 块堆叠的 $q$ / $k$ / $v$ / 输出 | $C\times d_k$ 或 $C\times d_v$ |
| $\mathbf{U}_{[t]},\mathbf{W}_{[t]}$ | 「伪 value」与 UT 修正项（原文 Eq (7)） | $C\times d_v$ / $C\times d_k$ |
| $\mathbf{u}^i_{[t]},\mathbf{w}^i_{[t]}$ | 式 (4)(5) 的辅助向量，即 $\mathbf{U},\mathbf{W}$ 的第 $i$ 行 | $d_v$ / $d_k$ |
| $\mathbf{P}^r_{[t]},\mathbf{H}^r_{[t]}$ | 块内前 $r$ 步的累计转移矩阵与累计写入（原文 Eq (2)(3)） | $d_k\times d_k$ / $d_k\times d_v$ |
| $\mathbf{M}_{[t]}$ | 单位下三角矩阵之逆再右乘 $\operatorname{Diag}(\beta)$（原文 Eq (6)） | $C\times C$ |
| $\mathbf{D},\mathbf{a}_t,\mathbf{b}_t$ | DPLR 转移矩阵的对角项与两个 rank-1 向量；KDA 中 $\mathbf{D}=\operatorname{Diag}(\alpha_t)$ | 对角 $d_k\times d_k$；向量 $d_k$ 维 |
| $\odot$ | 逐元素乘 | — |
| $\mathbf{x}_t$ | 层输入 | $d$ 维 |
| $\mathbf{W}^h_{q/k},\mathbf{W}^h_v,\mathbf{W}^h_\beta$ | $q/k$、$v$、$\beta$ 的输入投影 | 原文未给维度；按上下文为 $d_k\times d$、$d_v\times d$、$1\times d$ |
| $\mathbf{W}^{\uparrow}_g,\mathbf{W}^{\downarrow}_g$、$\mathbf{W}^{\uparrow}_\alpha,\mathbf{W}^{\downarrow}_\alpha$ | 输出门 / 遗忘门的低秩上下投影 | 门秩原文未给数值；$\alpha$ 支路的秩等于 head 维 |
| $\mathbf{W}_o$ | 输出投影 | $d\times d$ |
| $f(\cdot)$ | 把低秩投影输出映射到 $[0,1]^{d_k}$ 的衰减函数 | 原文只写「与 GDN、Mamba 类似」 |
| $\operatorname{RMSNorm}$、$\operatorname{Sigmoid}$、$\operatorname{KDA}(\cdot)$ | head-wise 归一化、Sigmoid 门算子；整个 KDA 层 | — |
| $N$、$N_s,N_r$ | 每个 KDA 段的层数；共享专家数、路由专家数 | $N=3$；$N_s=1$；$N_r=256$（每 token 激活 8 个专家，含 1 个共享，故路由激活 7 个） |
| $\mathbf{R}_j$、$\mathbf{A}_j$ | RoPE 的旋转矩阵；KDA 的位置转移矩阵（§6.1，与上一行的 $\mathbf{A}_{[t]}$ 同字母不同物） | $d_k\times d_k$；KDA 中 $\mathbf{A}_j=\operatorname{Diag}(\alpha_j)$ |

### 前置知识：读懂本节所需的背景

本节公式直接调用下面几条机制，本篇没有从头定义——以下为**本笔记补充（前置）**。每条给「定义 + 一句话直觉 + 出处」：标「原文 §x」的在本篇有简述（以原文为准），标「前作」的只需读到这里给出的形式，不必另找原文。

- **① 线性注意力（LA）**：$\mathbf{S}_t=\mathbf{S}_{t-1}+\mathbf{k}_t\mathbf{v}_t^\top$，$\mathbf{o}_t=\mathbf{S}_t^\top\mathbf{q}_t$。直觉：一张固定大小的 key→value 累加表，只写不擦，长序列里旧条目互相干扰。（原文 §2.2，p3）
- **② DeltaNet 的 delta rule**：把状态当在线学习的 fast weight，对重构损失 $\mathcal{L}_t(\mathbf{S})=\tfrac{1}{2}\lVert\mathbf{S}^\top\mathbf{k}_t-\mathbf{v}_t\rVert^2$ 走一步梯度（步长 $\beta_t$），得 $\mathbf{S}_t=(\mathbf{I}-\beta_t\mathbf{k}_t\mathbf{k}_t^\top)\mathbf{S}_{t-1}+\beta_t\mathbf{k}_t\mathbf{v}_t^\top$。直觉：$\mathbf{I}-\beta_t\mathbf{k}_t\mathbf{k}_t^\top$ 沿当前 key 方向擦掉旧内容、$+\beta_t\mathbf{k}_t\mathbf{v}_t^\top$ 再写入新值，写错能改；这一步等价于一个广义 Householder 变换。（原文 §2.2，p3；机制出自前作 DeltaNet [84]/[112]）
- **③ GDN 的标量遗忘门**：$\mathbf{S}_t=\alpha_t(\mathbf{I}-\beta_t\mathbf{k}_t\mathbf{k}_t^\top)\mathbf{S}_{t-1}+\beta_t\mathbf{k}_t\mathbf{v}_t^\top$，一个 head 一个 $\alpha_t\in[0,1]$。直觉：fast weight 的权重衰减。相对 KDA 缺的是「逐通道」——整张状态同速变旧。（原文 §2.2，p3；GDN 本体是前作 [111]）
- **④ GLA 的逐通道门**：$\mathbf{S}_t=\operatorname{Diag}(\alpha_t)\mathbf{S}_{t-1}+\mathbf{k}_t\mathbf{v}_t^\top$，$\alpha_t\in[0,1]^{d_k}$。直觉：每个 key 通道有自己的衰减率，即逐维「频率」；但没有 rank-1 修正，写错的记忆只能等衰减。（前作 GLA [114]；原文只在 Table 6/7 列公式，p14/p16）
- **⑤ DPLR 转移矩阵**：$\mathbf{S}_t=(\mathbf{D}-\mathbf{a}_t\mathbf{b}_t^\top)\mathbf{S}_{t-1}+\mathbf{k}_t\mathbf{v}_t^\top$，$\mathbf{D}$ 对角、$\mathbf{a}_t,\mathbf{b}_t$ 是两个**自由**的 $d_k$ 向量。直觉：对角衰减 + 一个自由 rank-1 修正，单步可表达的转移矩阵比 ③④ 更一般；代价是块内要处理 $1/\Gamma$ 与更多矩阵。（原文 §6.2，p14；原文举的先例是 S4 [30] 的静态 DPLR）
- **⑥ WY 表示与 UT 变换**：一串 Householder 型 rank-1 更新可以打包成「对角项 $-\sum_i\mathbf{k}^i\mathbf{w}^{i\top}$」的紧凑形式（WY [11]），块内的 $\mathbf{W},\mathbf{U}$ 由一次单位下三角求逆得到；UT 变换 [46] 把这次求逆写成可逐行前向替换的算法，减少非矩阵乘 FLOPs。直觉：把「逐 token 改状态」变成「整块两次矩阵乘 + 一次小求逆」。（原文 §3.1，p4）
- **⑦ MLA 与 NoPE**：MLA 把每层的 K/V 下投影成一个低秩 latent，再上投影回每 head 的 K/V；它是全注意力层，不是线性注意力。严格说，带 RoPE 的 MLA 在推理时要缓存「低秩 latent + 解耦 RoPE key」两份（MLA 出自 DeepSeek-V2；本篇引 [19] 的 V3 报告），本稿的 MLA 层是 NoPE，才只剩 latent 一份。NoPE 指这些层不加显式位置编码。直觉：位置与近因交给 KDA 的衰减，MLA 只做内容检索；原文用「乘性位置编码」论证这一步（§6.1，Eq (11)(12) 见下文「位置信息」一节）。（MLA 内部结构本篇未定义）

### 一层的数据流（原文 §4，p5–6）

$\mathbf{x}_t\in\mathbb{R}^d$ 进层后分四路（$h$ 为 head 下标）：$\mathbf{q}^h_t,\mathbf{k}^h_t=\operatorname{L2Norm}(\operatorname{Swish}(\operatorname{ShortConv}(\mathbf{W}^h_{q/k}\mathbf{x}_t)))$；$\mathbf{v}^h_t=\operatorname{Swish}(\operatorname{ShortConv}(\mathbf{W}^h_v\mathbf{x}_t))$；$\alpha^h_t=f(\mathbf{W}^{\uparrow}_\alpha\mathbf{W}^{\downarrow}_\alpha\mathbf{x}_t)\in[0,1]^{d_k}$；$\beta^h_t=\operatorname{Sigmoid}(\mathbf{W}^h_\beta\mathbf{x}_t)\in[0,1]$。ShortConv + Swish 沿用 GDN 的做法（ShortConv 是 GDN 式的 depthwise 短卷积，核宽原文未给），$q,k$ 再做 L2Norm 是为了特征值稳定；$f(\cdot)$ 的具体形式原文只说「与 GDN、Mamba 用的衰减函数类似」，没有展开。KDA 核输出先做 head-wise RMSNorm，再乘低秩 Sigmoid 门，最后过 $\mathbf{W}_o$。**预填充走分块并行核（块长 64）、解码走循环核**；层间按 3 层 KDA + 1 层 MLA 重复，MLA 全部 NoPE。

### KDA 的递推（原文 Eq (1)，p4）

相对 GDN 只改一处：把标量门换成对角矩阵，位置在 Householder 修正之前。

```math
\mathbf{S}_t = \left(\mathbf{I} - \beta_t \mathbf{k}_t \mathbf{k}_t^\top\right)\operatorname{Diag}(\alpha_t)\mathbf{S}_{t-1} + \beta_t \mathbf{k}_t \mathbf{v}_t^\top \in\mathbb{R}^{d_k\times d_v},
\qquad
\mathbf{o}_t = \mathbf{S}_t^\top \mathbf{q}_t \in\mathbb{R}^{d_v}
```

**逐项读法**：$\operatorname{Diag}(\alpha_t)\mathbf{S}_{t-1}$ 先按 key 通道各自衰减（每个通道一个遗忘系数，原文的 fine-grained decay）；$\mathbf{I}-\beta_t\mathbf{k}_t\mathbf{k}_t^\top$ 是沿当前 key 方向的投影擦除，$\beta_t$ 决定擦多深；$+\beta_t\mathbf{k}_t\mathbf{v}_t^\top$ 写入新值；输出是状态对 query 的投影。$\alpha_t$ 是 $d_k$ 维、$\beta_t$ 是标量，这是 KDA 与 GDN 的唯一形式差异。$\operatorname{Diag}(\alpha_t)$ 紧贴在 $\mathbf{S}_{t-1}$ 左侧，是后面能把 $\gamma$ 因子整体提出来的前提（见「受限 DPLR」）。

### 分块并行 I：块内展开与 WY 表示（原文 Eq (2)–(5)，p4）

把 Eq (1) 从块首 $\mathbf{S}_{[t]}=\mathbf{S}^0_{[t]}$ 展开到块内第 $r$ 个位置，得到「累计转移 × 块首状态 + 累计写入」两项（原文 Eq (2)）：

```math
\mathbf{S}^r_{[t]} = \underbrace{\left(\prod_{i=1}^{r}\left(\mathbf{I}-\beta^i_{[t]}\mathbf{k}^i_{[t]}\mathbf{k}^{i\top}_{[t]}\right)\operatorname{Diag}\left(\alpha^i_{[t]}\right)\right)}_{:=\mathbf{P}^r_{[t]}}\mathbf{S}^0_{[t]}
+ \underbrace{\sum_{i=1}^{r}\left(\prod_{j=i+1}^{r}\left(\mathbf{I}-\beta^j_{[t]}\mathbf{k}^j_{[t]}\mathbf{k}^{j\top}_{[t]}\right)\operatorname{Diag}\left(\alpha^j_{[t]}\right)\right)\beta^i_{[t]}\mathbf{k}^i_{[t]}\mathbf{v}^{i\top}_{[t]}}_{:=\mathbf{H}^r_{[t]}}
```

**逐项读法**：$\mathbf{P}^r_{[t]}$ 是块首到位置 $r$ 的累计转移：每一步先 $\operatorname{Diag}(\alpha^i)$ 逐通道衰减、再用 $(\mathbf{I}-\beta^i\mathbf{k}^i\mathbf{k}^{i\top})$ 擦写，乘积按 $i=1$（最左）到 $r$（最右）作用，顺序与 Eq (1) 一致。$\mathbf{H}^r_{[t]}$ 是块内每个位置的写入 $\beta^i\mathbf{k}^i\mathbf{v}^{i\top}$，再被它之后的转移（$j=i+1,\dots,r$）推到位置 $r$。按定义直接算，每个 $r$ 都要重乘 $r$ 个 $d_k\times d_k$ 矩阵，块内仍是串行——后面两步就是消掉这个串行。

WY 表示把 $\mathbf{P}^r$ 的残差项都投影到 $\{\mathbf{k}^i\}$ 上，每个位置只留两个辅助向量（原文 Eq (3)；$\mathbf{P}$ 的写法沿用 Comba 的 $P$，[40]）：

```math
\mathbf{P}^r_{[t]} = \operatorname{Diag}\left(\gamma^r_{[t]}\right) - \sum_{i=1}^{r}\operatorname{Diag}\left(\gamma^{i\to r}_{[t]}\right)\mathbf{k}^i_{[t]}\mathbf{w}^{i\top}_{[t]},
\qquad
\mathbf{H}^r_{[t]} = \sum_{i=1}^{r}\operatorname{Diag}\left(\gamma^{i\to r}_{[t]}\right)\mathbf{k}^i_{[t]}\mathbf{u}^{i\top}_{[t]}
```

**逐项读法**：$\operatorname{Diag}(\gamma^r_{[t]})$ 是「一个位置都不写」时的纯衰减项。减号后的和把 $r$ 个 rank-1 修正合成一个和：$\gamma^{i\to r}_{[t]}$ 是位置 $i$ 到 $r$ 的剩余衰减，$\mathbf{w}^i\in\mathbb{R}^{d_k}$ 表示「位置 $i$ 擦掉了多少」，$\mathbf{u}^i\in\mathbb{R}^{d_v}$ 表示「位置 $i$ 写入后还剩多少」。所有修正都沿 $\mathbf{k}^i$，所以只需存 $r$ 组 $d_k$/$d_v$ 向量，不必存 $r$ 个 $d_k\times d_k$ 矩阵。原文这里 $\mathbf{H}^r$ 的求和上限排版成 $t$，按 $\mathbf{H}^r$ 的定义应为 $r$（本笔记按 $r$ 写）。

两个辅助向量自身的递推是（原文 Eq (4)(5)）：

```math
\mathbf{w}^r_{[t]} = \beta^r_{[t]}\left(\operatorname{Diag}\left(\gamma^r_{[t]}\right)\mathbf{k}^r_{[t]} - \sum_{i=1}^{r-1}\mathbf{w}^i_{[t]}\left(\mathbf{k}^{i\top}_{[t]}\operatorname{Diag}\left(\gamma^{i\to r}_{[t]}\right)\mathbf{k}^r_{[t]}\right)\right)
```

```math
\mathbf{u}^r_{[t]} = \beta^r_{[t]}\left(\mathbf{v}^r_{[t]} - \sum_{i=1}^{r-1}\mathbf{u}^i_{[t]}\left(\mathbf{k}^{i\top}_{[t]}\operatorname{Diag}\left(\gamma^{i\to r}_{[t]}\right)\mathbf{k}^r_{[t]}\right)\right)
```

**逐项读法**：$\mathbf{w}^r$ 的递推不含 $\mathbf{v}$，只由 $\mathbf{k},\beta,\gamma$ 决定；括号里是「本位置要写多少」减去「前面各位置已经擦掉的量」，系数是标量 $\mathbf{k}^{i\top}\operatorname{Diag}(\gamma^{i\to r})\mathbf{k}^r$。$\mathbf{u}^r$ 用同一个系数，只把「擦除量」换成「写入量」$\mathbf{v}^r$。逐位置算仍是 $O(C)$ 次内积，但把递推写成矩阵方程后可整块一次解出（下一步的 UT 变换）。

**下标约定（本笔记核对时发现的不一致）**：原文 §2.1 把 $\gamma^{i\to j}_{[t]}$ 定义为 $\prod_{k=i}^{j}\alpha^k_{[t]}$；按这个定义 $\gamma^{i\to i}=\alpha^i\ne1$，与 Eq (3) 的 $r=1$ 情形（$\mathbf{P}^1=(\mathbf{I}-\beta^1\mathbf{k}^1\mathbf{k}^{1\top})\operatorname{Diag}(\alpha^1)$）以及式 (6) 的 $\mathbf{K}/\Gamma$ 对不上。本笔记按 $\gamma^{i\to j}=\prod_{k=i+1}^{j}\alpha^k$（空积为 1，等价于 $\gamma^j/\gamma^i$）理解；Listing 8b 第 12 行 `s1_i=(g_i-gc).exp()` 给出的也是 $\gamma^i/\gamma^j$ 这个比值。

### 分块并行 II：UT 变换与块间/块内（原文 Eq (6)–(9)，p4–5）

把 Eq (4)(5) 写成矩阵方程，整块一次解出 $\mathbf{W},\mathbf{U}$（原文 Eq (6)(7)）：

```math
\mathbf{M}_{[t]} = \left(\mathbf{I} + \operatorname{StrictTril}\left(\operatorname{Diag}\left(\beta_{[t]}\right)\left(\Gamma^{1\to C}_{[t]}\odot\mathbf{K}_{[t]}\right)\left(\frac{\mathbf{K}_{[t]}}{\Gamma^{1\to C}_{[t]}}\right)^\top\right)\right)^{-1}\operatorname{Diag}\left(\beta_{[t]}\right)
```

```math
\mathbf{W}_{[t]} = \mathbf{M}_{[t]}\left(\Gamma^{1\to C}_{[t]}\odot\mathbf{K}_{[t]}\right),
\qquad
\mathbf{U}_{[t]} = \mathbf{M}_{[t]}\mathbf{V}_{[t]}
```

**逐项读法**：括号内是单位下三角矩阵 $\mathbf{I}+\mathbf{L}$，$\mathbf{L}$ 的严格下三角元素为 $\beta^r\,\mathbf{k}^{r\top}\operatorname{Diag}(\gamma^{i\to r})\mathbf{k}^i$（逐通道的 $\gamma^r/\gamma^i$ 加权，不是标量 $\gamma^r/\gamma^i$ 乘点积）——位置 $i$、$r$ 的 key 相似度按两者之间的逐通道衰减加权；$\operatorname{StrictTril}$ 只留 $i<r$，所以对角线为 1。$\Gamma^{1\to C}\odot\mathbf{K}$ 的第 $r$ 行是 $\gamma^r\mathbf{k}^r$，$\mathbf{K}/\Gamma^{1\to C}$ 的第 $i$ 行是 $\mathbf{k}^i/\gamma^i$，两者相乘正是上面的 $\gamma^r/\gamma^i$（§3.2 说的 $1/\Gamma$ 就从这里来）。$(\cdot)^{-1}\operatorname{Diag}(\beta)$ 是「先对单位下三角求逆、再右乘 $\beta$」；求逆用高斯消元的前向替换逐行做，每块 $O(C^3)$（整段序列即 Eq (13) 的 $TC^2$ 项），是整块唯一的非矩阵乘。展开 $(\mathbf{I}+\mathbf{L})\mathbf{W}=\operatorname{Diag}(\beta)(\Gamma^{1\to C}\odot\mathbf{K})$ 可逐行对上 Eq (4) 的 $\mathbf{w}^r$，$\mathbf{U}=\mathbf{M}\mathbf{V}$ 同理对上 Eq (5) 的 $\mathbf{u}^r$；这就是「先构造 $\mathbf{M}$，再令 $\mathbf{W}=\mathbf{M}(\Gamma\odot\mathbf{K})$、$\mathbf{U}=\mathbf{M}\mathbf{V}$」的完整含义。

块末状态与块内输出（原文 Eq (8)(9)）：

```math
\mathbf{S}_{[t+1]} = \operatorname{Diag}\left(\gamma^C_{[t]}\right)\mathbf{S}_{[t]} + \left(\Gamma^{i\to C}_{[t]}\odot \mathbf{K}_{[t]}\right)^\top\left(\mathbf{U}_{[t]} - \mathbf{W}_{[t]}\mathbf{S}_{[t]}\right) \in \mathbb{R}^{d_k\times d_v}
```

**逐项读法**：第一项把整块状态按块末累计衰减 $\gamma^C_{[t]}$ 传给下一块。第二项里 $(\Gamma^{i\to C}\odot\mathbf{K})^\top$ 的第 $i$ 列是 $\gamma^{i\to C}\mathbf{k}^i$（位置 $i$ 到块末的剩余衰减）；$\mathbf{U}-\mathbf{WS}_{[t]}$ 是「伪 value」残差：$\mathbf{U}$ 是本块累计写入，$\mathbf{WS}_{[t]}$ 扣掉块首状态已经贡献的部分（delta rule 的擦除）。合起来就是 $\sum_i\gamma^{i\to C}\mathbf{k}^i(\mathbf{u}^i-\mathbf{w}^{i\top}\mathbf{S}_{[t]})$。块间只传一个 $d_k\times d_v$ 状态，与序列长度无关。

```math
\mathbf{O}_{[t]} = \underbrace{\left(\Gamma^{1\to C}_{[t]}\odot \mathbf{Q}_{[t]}\right)\mathbf{S}_{[t]}}_{\text{inter-chunk}}
+ \underbrace{\operatorname{Tril}\left(\left(\Gamma^{1\to C}_{[t]}\odot \mathbf{Q}_{[t]}\right)\left(\mathbf{K}_{[t]}/\Gamma^{1\to C}_{[t]}\right)^\top\right)\left(\mathbf{U}_{[t]} - \mathbf{W}_{[t]}\mathbf{S}_{[t]}\right)}_{\text{intra-chunk}}
```

**逐项读法**：第一项是块间项，行 $r$ 为 $\gamma^r\mathbf{q}^{r\top}\mathbf{S}_{[t]}$，即 query 乘上「从块首衰减到位置 $r$ 的状态」。第二项是块内项：打分矩阵 $(\Gamma^{1\to C}\odot\mathbf{Q})(\mathbf{K}/\Gamma^{1\to C})^\top$ 的元素 $(r,i)=\mathbf{q}^{r\top}\operatorname{Diag}(\gamma^{i\to r})\mathbf{k}^i$，即带衰减的 $QK^\top$；$\operatorname{Tril}$（含对角）保留 $i\le r$，就是块内因果掩码，对角项 $\mathbf{q}^{r\top}\mathbf{k}^r$ 的衰减因子自动抵消为 1。最后统一乘 $\mathbf{U}-\mathbf{WS}_{[t]}$，把 delta rule 的修正也吸收进矩阵乘，不必逐 token 展开。数值上 $\mathbf{K}/\Gamma$ 会放大 $1/\gamma^i$，这是 §3.2 提到的精度问题来源；GLA 一类做法靠对数域 + 二级分块规避，代价是放弃半精度矩阵乘。

**计算量省在哪（原文 §3.2 p5、§6.2 p14–15）**：一般 DPLR 的块内要构造 $A_{ab},A_{ak},A_{qb},A_{qk}$ 四个 $C\times C$ 矩阵（Listing 8a 第 13–16 行）；KDA 的 $\mathbf{a}_t,\mathbf{b}_t$ 都只是 $\mathbf{k}_t$ 的（逐通道）缩放，只剩 $A_{kk},A_{qk}$ 两个（Listing 8b 第 14–15 行）。原文的「从四个减到两个」指的是这组二级分块的矩阵计算，不是端到端矩阵乘总数；它同时省掉两步为 $1/\Gamma$ 做的二级分块（p15）。此外 8a 的输出要算 $o_1,o_2,o_3$ 三条、状态更新要算 $\mathbf{k}^\top\mathbf{v}$ 与 $\mathbf{b}^\top(\mathbf{u}+\mathbf{W}\mathbf{S})$ 两条，8b 并成一条输出式与一条状态更新，原文计为「再省约三个矩阵乘」。作者据此称算子效率约提升 100%（p5），Figure 2 的核实测在 64K 以内接近 DPLR 的 2×（p5、p15）。

### 受限 DPLR：把 $\mathbf{a}$、$\mathbf{b}$ 都绑到 $\mathbf{k}$ 上（原文 §3.2 p5、§6.2 p14）

一般 DPLR 的转移矩阵是 $\mathbf{D}-\mathbf{a}_t\mathbf{b}_t^\top$，其中 $\mathbf{a}_t,\mathbf{b}_t$ 是两个自由向量（形式本身是前作，S4 用的是静态 DPLR）。KDA 不改形式，只把两个向量都限制到 $\mathbf{k}_t$ 上：

```math
\mathbf{S}_t = \left(\mathbf{D} - \mathbf{a}_t\mathbf{b}_t^\top\right)\mathbf{S}_{t-1} + \mathbf{k}_t\mathbf{v}_t^\top,
\qquad
\mathbf{D}=\operatorname{Diag}(\alpha_t),\quad \mathbf{a}_t=\beta_t\mathbf{k}_t,\quad \mathbf{b}_t=\mathbf{k}_t\odot\alpha_t
```

§6.2 把 Eq (1) 改写成同一形式的受限版本，作为对照：

```math
\mathbf{S}_t = \left(\operatorname{Diag}(\alpha_t) - \beta_t\mathbf{k}_t\mathbf{k}_t^\top\operatorname{Diag}(\alpha_t)\right)\mathbf{S}_{t-1} + \beta_t\mathbf{k}_t\mathbf{v}_t^\top
```

**逐项读法**：两式的**转移矩阵**等价——$(\mathbf{I}-\beta_t\mathbf{k}_t\mathbf{k}_t^\top)\operatorname{Diag}(\alpha_t)=\operatorname{Diag}(\alpha_t)-\beta_t\mathbf{k}_t\mathbf{k}_t^\top\operatorname{Diag}(\alpha_t)$，而 $\mathbf{k}_t(\mathbf{k}_t\odot\alpha_t)^\top=\mathbf{k}_t\mathbf{k}_t^\top\operatorname{Diag}(\alpha_t)$，所以 $\mathbf{a}_t\mathbf{b}_t^\top$ 恰好是 $\beta_t\mathbf{k}_t\mathbf{k}_t^\top\operatorname{Diag}(\alpha_t)$。**写入项要注意系数**：原文的 DPLR 模板写作 $+\mathbf{k}_t\mathbf{v}_t^\top$，而 Eq (1) 与 §6.2 的改写式都是 $+\beta_t\mathbf{k}_t\mathbf{v}_t^\top$（原文这处对应关系省了 $\beta_t$）；按 Eq (1)，写入项应保留 $\beta_t$，否则两式并不逐项相等，只差在这个系数上。$\mathbf{D}$ 承担逐通道衰减，$\mathbf{a}_t\mathbf{b}_t^\top$ 承担 delta rule 的 rank-1 修正。Eq (1) 把 $\operatorname{Diag}(\alpha_t)$ 提到最外层，分块时 $\gamma$ 因子才能整体提出来（Eq (3) 的 $\operatorname{Diag}(\gamma^{i\to r})$）；§6.2 的写法只是为了和 DPLR 逐项对上。

**这是约束，不是等价**：$\mathbf{a}_t,\mathbf{b}_t$ 都只是 $\mathbf{k}_t$ 的（逐通道）缩放，单步可达的转移矩阵是一般 DPLR 的子集；§6.2 自称 constrained variant。§3.2 的「aligns with the generalized DPLR formulation」只指「同样有细粒度衰减」（p5），谈表达力时以 §6.2 为准。收益是上一节末算过的：块内只需两种 key 相关矩阵（4→2），并省掉两步 $1/\Gamma$ 二级分块。

### 位置信息为什么可以交给 KDA（原文 §6.1，Eq (11)(12)，p13）

§6.1 把位置编码写成累积矩阵乘积的统一形式：RoPE 是其中一种，门控 delta rule 是另一种。

```math
s_{t,i} = \mathbf{q}_t^\top\left(\prod_{j=i+1}^{t}\mathbf{R}_j\right)\mathbf{k}_i,
\qquad
\mathbf{o}_t = \sum_{i=1}^{t}\left(\mathbf{q}_t^\top\left(\prod_{j=i+1}^{t}\left(\mathbf{I}-\beta_j\mathbf{k}_j\mathbf{k}_j^\top\right)\mathbf{A}_j\right)\mathbf{k}_i\right)\mathbf{v}_i
```

**逐项读法**：Eq (11) 是乘性位置编码的一般式：$\mathbf{R}_j$ 由 $d_k/2$ 个 2D 旋转块组成，$\mathbf{R}_j$ 正交，所以累积积只依赖 $t-i$，绝对位置可以分别作用在 $q,k$ 上、在打分时化成相对位置；每个 2D 对有自己的角频率 $\theta_k$，这是 RoPE 的逐维频率。Eq (12) 把同一个累积积换成 $(\mathbf{I}-\beta_j\mathbf{k}_j\mathbf{k}_j^\top)\mathbf{A}_j$（KDA 的 $\mathbf{A}_j=\operatorname{Diag}(\alpha_j)$，GDN 是标量 $\alpha_j$；乘积按 $j=i+1$ 到 $t$ 的时间顺序作用，与 Eq (2) 的左到右写法一致）：数据相关、非正交，因此是比 RoPE 更一般的乘性位置编码（原文措辞：relaxing the orthogonality constraint）。逐通道 $\alpha$ 提供类似 RoPE 逐维频率的粒度，这正是 KDA 相对 GDN 标量门的动机（§6.1 末段）。

**原文 Eq (12) 的排版问题（原文排版如此，本笔记按 Eq (1) 的定义理解）**：① 原文因子顺序是 $\mathbf{A}_j(\mathbf{I}-\beta_j\mathbf{k}_j\mathbf{k}_j^\top)$，但 Eq (1) 的转移是 $(\mathbf{I}-\beta_j\mathbf{k}_j\mathbf{k}_j^\top)\operatorname{Diag}(\alpha_j)$；标量门时两者可交换，换成逐通道门后不可交换，按 Eq (1) 应把 $\mathbf{A}_j$ 放在 Householder 之后。② 原文求和项末尾写作 $\mathbf{v}_j$，但外层求和下标是 $i$、乘积与 $\mathbf{k}_i$ 都按 $i$ 索引，按 Eq (1) 的递推应为 $\mathbf{v}_i$。③ 写入项省略了 $\beta_i$（Table 6 表注明确说该表省略归一化项与 $\beta_t$），因此上式是位置编码层面的示意式，不是逐项精确的 KDA 输出。Table 6 的 KDA 行同样把 $\operatorname{Diag}(\alpha_s)$ 写在 $(\mathbf{I}-\mathbf{k}_s\mathbf{k}_s^\top)$ 左侧；引用该表时按这里的顺序读。

**推论**：位置与近因由 KDA 层承担，MLA 层可以全部 NoPE；NoPE 的 MLA 在推理时可转成纯 MQA，扩上下文也不必调 RoPE base 或加 YaRN（§4，p6–7；原文只给结论，未展开转换的推导）。Table 6（p14）把 KDA 的并行形式与 GLA、GDN、Comba 等并列，可用来交叉验证符号；注意表里的 $\mathbf{M}$、$\mathbf{M}^-$ 是含/不含对角的下三角掩码，不是逆。

### 架构与参数化

![Figure 3：Kimi Linear 架构](assets/fig3-architecture.png)

*图 3（原文 p6）：下方 $N\times$ 块为 KDA + MoE、上方 $1\times$ 块为 MLA + MoE，本文 $N=3$；右侧上为 MoE（$N_s$ 个共享专家 + $N_r$ 个路由专家，$N_s=1$），右侧下为 KDA 的参数化。*

模型配置（§5.4）：48B 总参 / 3B 激活；256 专家中激活 8 个（原文写「含 1 个共享专家」，按路由专家算是 7 个）；首层 dense、无 MoE；每 3 层 KDA 接 1 层 MLA（$N=3$）；MLA 全部 NoPE；head 维固定 128。混合方式取**层间**（整层交替）而不是层内（同层混 head），原文给的理由是基础设施更简单、训练更稳；3:1 是消融后质量—吞吐的折中（§4 p6，数值见 `audit.md`）。MLA 本身是前作（DeepSeek-V2/V3 [19]），本篇只把它当全注意力层用。预训练用 4,096 上下文、MuonClip、WSD、lr $1.1\times10^{-3}$、全局 batch 32M token、K2 语料，并沿用 K2 的 annealing 与 long-context activation；对照实验 1.4T token，发布 checkpoint 扩到 5.7T token、支持 1M 上下文。3:1 的消融在 16 层 / 16 heads 的第一档 scaling 模型上做：3:1 的验证 PPL 5.65 最低，纯 MLA 5.77、1:1 5.66、7:1 5.70、15:1 5.82；去掉输出门 5.67、换 Swish 门 5.81、去掉卷积 5.70——三项保留都有方向一致的证据（数值见 `audit.md`）。

### 输出门（原文 Eq (10)，p6）

```math
\mathbf{o}_t = \mathbf{W}_o\left(\operatorname{Sigmoid}\left(\mathbf{W}^{\uparrow}_{g} \mathbf{W}^{\downarrow}_{g}\mathbf{x}_t\right)\odot \operatorname{RMSNorm}\left(\operatorname{KDA}(\mathbf{q}_t,\mathbf{k}_t,\mathbf{v}_t,\alpha_t,\beta_t)\right)\right)
```

**逐项读法**：$\operatorname{KDA}(\cdot)$ 是上面那条递推的全部计算；$\operatorname{RMSNorm}$ 按 head 归一化，防止状态尺度漂移；$\mathbf{W}^{\uparrow}_g \mathbf{W}^{\downarrow}_g$ 是一条低秩支路，从同一个输入算出逐通道门，Sigmoid 后逐元素乘到注意力输出上；最后 $\mathbf{W}_o$ 投影回模型维度。低秩参数化与遗忘门同构，是为了做公平的参数量对比；作者称它与全秩门性能相当，并能缓解 Attention Sink。

### 与已有方法的结构差异

- **vs GLA / GDN**：不是再换一种门，而是把「逐通道门」与「delta rule 修正」叠在同一递推里，并把结果整理成受限 DPLR，使分块算法成立（Eq (1)–(9)）。
- **vs 一般 DPLR**：用 $\mathbf{a}=\beta\mathbf{k}$、$\mathbf{b}=\mathbf{k}\odot\alpha$ 牺牲一部分单步表达力，换二级分块矩阵计算 4→2 与更好的数值行为；这是效率换表达力的显式取舍。
- **vs 纯 MLA / 层内混合**：层间 3:1 让 KV cache 只存在于 1/4 的层，基础设施按普通多头结构堆叠，不需要为异构 head 单独设计并行。

### 延伸阅读

- DeltaNet 的分块并行与 WY/UT 的原始推导：Yang & Wang, *Parallelizing Linear Transformers with the Delta Rule over Sequence Length*（原文 [112]）；WY 表示本身见 [11]，UT 变换见 [46]。
- GLA 的逐通道门与二级分块/对数域技巧（原文 [114]）；Comba 的 $P$ 写法（原文 [40]）。
- 本仓库 [Kimi K2 笔记](../2507.20534-v2-kimi-k2/note.md)：MLA 的结构与推理期的投影吸收，读完本文 §4/§6.1 后可对照。
- 本仓库 Kimi K3（00225）：KDA 的后续工程化（FlashKDA、KCP），其公式仍出自本文 Eq (1)–(9) 与 §6.2。

---

## 主要结果

**设置**（§5.4）：主对照为 MLA（全注意力）、GDN-H（混合 Gated DeltaNet）、Kimi Linear 三组，同骨干、同参数量、同训练配方、均 1.4T token。温度 1.0，高方差基准报 Avg@k；base 的 MMLU、MMLU-Redux、GPQA-Diamond、C-Eval 用 perplexity，其余生成式；GPQA-Diamond 报 8 次独立运行均值；全部走内部 LM-Harness-Evaluation 框架。

1. **短上下文：多数领先，但不是每一项**。预训练 base（Table 3）14 项里 12 项单独最优，MATH 与 MLA 并列 54.7，EvalPlus 落后 GDN-H（60.2 vs 63.1）；SFT 后 instruct（Table 4）12 项里 9 项最优，LiveBench 45.2、MATH500 81.2、EvalPlus 61.0 分别落后 GDN-H 46.4、GDN-H 83.0、MLA 62.6。这组数字证明的是「同配方下 3:1 混合能整体追平并多数略超全注意力」，不是全面超越。
2. **长上下文：增益集中在检索型任务**（Table 5，主表）。平均 54.5，高于 MLA 52.2、GDN-H 51.2、Kimi Linear (RoPE) 51.8；RULER 84.3（+3.0）、MRCR 29.6（+7.0）领先最多，LongBench V2、Frames、Long Code Arena Commit 则低于 MLA。NoPE 版比 RoPE 版高 2.7，说明这套架构里「位置交给 KDA」是加分的。
3. **合成任务：机制层面成立**。2 层 / 2 heads 的小模型上，256 token 时三者并列 100；512–2048 token 区间 KDA 在 palindrome、MQAR、stack 上保持最高或与 GDN 并列，且收敛更快；Mamba2 在 Palindrome/MQAR 从 512、Stack 从 1024 起降到 0（作者归因于只有乘法衰减、没有 delta rule）。这能证明机制可行，不能证明大规模下同样有效。
4. **效率随序列长度增长**。核速度（Figure 2，batch=1、16 heads）16K–32K 约 2×、64K 约 1.6×（原文措辞 nearly 2× up to 64k）；预填充 512K / 1M 为 2.3× / 2.9×；batch=1 的 TPOT 为 1.8× / 2.2×；6.3× 来自 Figure 1b 的更大 batch。内存侧 KDA 每 head 状态固定 $128\times128$，混合模型只有 1/4 层需要 KV cache，按层数比例约为 full-MLA 的 25%（理论值，未给实测显存）。
5. **scaling law 给出固定水平差距**。5 个 Moonlight 式 MoE（激活 653M–1.7B）拟合出约 1.16× 计算效率；两条曲线的指数几乎相同（0.0536 vs 0.0527），即曲线基本平行，1.16× 是水平方向的固定差距。作者承认 KDA 未做超参调优，所以这更像下限。
6. **5.7T 发布版只与 16B 的 Moonlight 比**（Appendix D）：激活参数同为 3B，但总参 48B vs 16B，MMLU-Pro 54.8 vs 42.4、MATH 58.5 vs 45.3、LiveCodeBench v6 20.0 vs 14.3 的领先同时来自「更多总参数 + 3:1 混合 + KDA」，不能全部归因于注意力结构；1M 上下文也只有 RULER 94.8 一个数字。

**主表**（Table 5，p12；8 个基准行，Long Code Arena 的 Lib/Commit 各算一项；末行是原文的平均列，本笔记转置为一行）：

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

8 个基准中 Kimi Linear 5 个最优（平均也最高）；平均分领先 MLA 2.3，主要来自 RULER 与 MRCR 两个检索型基准。

---

## 边界与局限

**作者明确承认的**：

- **scaling law 未调超参**：KDA 侧严格沿用 MLA 配置，作者说调优后可能更好，因此 1.16× 是下限。
- **DPLR 是受限形式**：§6.2 自称 constrained variant，不是一般 DPLR 的完整表达力。

**读者根据证据判断的**：

- **规模与对照**：主结果 48B 总参 / 3B 激活，没有在更大激活规模上验证 KDA 与 3:1 是否仍最优；5.7T 版只与 16B 的 Moonlight 比，缺同规模的 MLA / GDN-H 对照，「发布版仍优于全注意力」没有直接证据。
- **长上下文与内存的证据都薄**：Table 5 在 128k；1M 只有 Appendix D 的 RULER 94.8，没有 MRCR / RepoQA / LongBench；KV cache 75% 减少按 3:1 层数比例推算，没有实测显存或随 batch 的吞吐曲线。
- **统计与复现**：没有随机种子、误差棒、重复次数，有些差距只有 0.1–0.5 分；正文也没给 48B 的层数、头数、总训练算力与硬件。
- **「首次」是作者声明**：本文没有独立复核此前所有混合线性注意力工作，不能当成已证实的历史结论。

---

## 与其他工作的关系

- **Kimi K3**（00225）：直接后继。K3 采用 69 层 KDA + 24 层 MLA 的 3:1 块、全部 MLA NoPE、KDA 的全秩输出门与 FP32 注意力输出，规模推到 2.78T / 104.2B 激活；本文的 Eq (1)–(9) 与 §6.2 是它的公式与分块算法出处。
- **Kimi K2**（00083，[笔记](../2507.20534-v2-kimi-k2/note.md)）：本文的 1.4T 语料、MuonClip、WSD、SFT/RL 配方都沿用 K2，MLA 也是 K2 用的注意力。
- **DeepSeek-V3.2**（00133）：本文 §7.1 引的是 V3.2-Exp（DSA，token-level sparse attention），与正式报告同族但不同一份。本文的对照论点是：稀疏注意力检索更细但要存全量 KV cache，线性注意力状态固定更省内存，二者不互斥。
- **Moonlight**：Appendix D 的基线（16B 总参 / 3B 激活），也是本文 scaling law 的架构来源；不在本仓库清单中。

<!-- 维护档案见同目录 audit.md（不随站点发布） -->
