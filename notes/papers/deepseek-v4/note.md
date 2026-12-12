# DeepSeek-V4: Towards Highly Efficient Million-Token Context Intelligence

## 来源信息

| 项 | 内容 |
| --- | --- |
| 标题 | DeepSeek-V4: Towards Highly Efficient Million-Token Context Intelligence |
| 作者 / 机构 | DeepSeek-AI（arXiv 元信息 319 条 = 团队名 + 318 位个人；附录 A.1 分 Research & Engineering 270 人与 Business & Compliance 48 人） |
| 来源 | [arXiv:2606.19348v1](https://arxiv.org/abs/2606.19348v1)；首次收录时来自 [HF 技术报告 PDF](https://huggingface.co/deepseek-ai/DeepSeek-V4-Pro/blob/main/DeepSeek_V4.pdf) |
| 基准版本 | 本地 HF build，58 页（2026-11-08 按用户要求删除，sha256 与两版差异见 `audit.md`）；arXiv v1 同为 58 页，抽查的关键表格数字一致 |
| 许可 | 原文未写许可，arXiv abs 页为 `nonexclusive-distrib/1.0`；权重许可未核验 |
| 阅读日期 | 2026-11-08 |

---

## 核心结论

一句话：**V4 不是「再堆一个更大的 MoE」，而是一次效率优先的重构——用 CSA（4:1 压缩 + top-k 稀疏）与 HCA（128:1 压缩 + 稠密注意力）交替替换 MLA，用前作 mHC 把残差映射约束到双随机矩阵流形上，用 Muon 替换大部分模块的 AdamW，把 1M 上下文的单 token FLOPs 压到 V3.2 的 27%、KV cache 压到 10%（Pro）；后训练则把 V3.2 的混合 RL 整个换成多教师 on-policy distillation。**

- **问题**：推理模型与长程 agent 都要把大量内容留在上下文里，而「每 token 一份 KV」的注意力在 1M 长度下同时撞上算力与存储（容量、带宽）两堵墙。
- **核心想法**：分两级压 KV——先把 $m$ 个 token 压成一个 entry（CSA $m=4$、HCA $m'=128$），再让 CSA 只在压缩 entry 上做 top-k 稀疏选择；候选数随「上下文长度 / 4」增长，不再随原始 token 数增长。
- **怎么做到**：CSA/HCA 交替 + 128 token 滑窗分支；前作 mHC 用 Sinkhorn-Knopp 把残差混合矩阵投影成双随机矩阵（谱范数 ≤1）；CSA/HCA 允许直接对 query 与 compressed KV entry 做 RMSNorm，因此 Muon 不再需要 QK-Clip。
- **关键结果**：相对 V3.2，Pro 的 1M 单 token FLOPs 为 27%、KV cache 为 10%（Flash 为 10% 与 7%）；SimpleQA-Verified 57.9 明显高于开源对手，Codeforces 3206 与 LiveCodeBench 93.5 是表内最高。
- **定位与代价**：这是一次效率优先、架构明显变复杂的重构，作者自己承认组件太多；主结果并非全面领先——GPQA 90.1 低于 K2.6 的 90.5，Apex 38.3 远低于 GPT-5.4 的 54.1。

---

## 问题

论文的出发点是一个被两头夹住的约束。

1. **测试时扩展依赖长上下文**：推理模型把更多算力花在更长的思维链上，长程 agent 又要把大量工具结果、文件与跨文档材料留在上下文里。vanilla attention 的二次复杂度让这两条路都很贵。
2. **已有的稀疏注意力只解决了「算」，没解决「存」**：V3.2 的 DSA 已经在 token 级做 top-k（2048），但每个被选中的 token 仍要保留完整 KV；上下文到 1M 时，KV cache 的容量与带宽成为新的主矛盾。
3. **只压缩也不够**：4:1 压缩只省 4 倍，1M 仍有 26 万个 entry，而且压缩本身有损、细粒度信息被平均掉；只稀疏不压缩，候选集仍随原始 token 数线性增长。
4. **万亿参数 MoE 的训练稳定性仍是经验问题**：V4 在训练中遇到 loss spike，作者把它归因到 MoE 层的 outlier 与路由的相互放大，但只给出两个「有效但机理未明」的技巧。
5. **精度也是成本**：KV 的存储精度、专家权重的存储精度、indexer 的 QK 计算精度，都是 1M 推理账单上可压缩的项，但降精度会威胁训练稳定与召回质量。
6. **后训练还要把多个专家合成一个**：每个领域单独训专家容易，但把多套奖励函数拼进同一个策略会互相牵制，权重平均又要求各专家同构。
7. **异构 KV 让现成推理栈失效**：不同层的压缩率不同，PagedAttention 假设「所有层 KV 结构一致」，缓存分配、前缀复用与 kernel 都要重写。

于是本文的取舍是：同时压缩 KV 的**长度**（CSA/HCA）与**精度**（KV 用 BF16 RoPE 维 + FP8 其余维；FP4 用在 MoE 权重与 CSA indexer 的 QK 路径），再用更强的残差约束（mHC）与优化器（Muon）把训练稳定性补回来。

前提是保留 V3 的骨架：Transformer、DeepSeekMoE、MTP 都不换，改动集中在注意力、残差与优化器三处。MoE 侧只有四个小改动：affinity 从 `Sigmoid` 换成 `Sqrt(Softplus)`；保留 auxiliary-loss-free 负载均衡，另加一个权重 `1e-4` 的 sequence-wise balance loss；去掉路由目标节点数的约束；最初几个 block 的 dense FFN 也换成 MoE，并对前 3 个 MoE 层使用按 token ID 的 Hash routing。

两件读者需要先知道的口径：这是被标为 preview version 的预览版而非最终版，§6 说为了降低风险保留了很多「初步验证过」的组件与技巧、导致架构不够优雅，未来要「蒸馏到最本质的设计」；效率数字都是相对 **DeepSeek-V3.2**（DSA）与一个 BF16 GQA8 基线给出的，换基线会得到不同倍数。

---

## 核心想法

### 直觉：把「每 token 一个 KV」拆成两级

长上下文贵的根源是两件事同时发生：每个 token 都要留一份 KV（存储），每个 query 都要看全部 KV（计算）。V4 把这两件事分开处理——先按固定块把 KV **压短**，再在压短的序列上**选少数**。压缩解决「存」，稀疏解决「算」。

### 为什么两级都要

- **只压缩**：4:1 只省 4 倍，1M 仍有 262,144 个 entry；且压缩是有损的，细节被加权平均掉。
- **只稀疏**：V3.2 已经这么做了，但被选中的 token 仍各存一份 KV，存储没省；候选集大小还随原始 token 数增长。
- **压缩后再稀疏**：候选集从「1M 个 token」变成「26 万个 entry」，top-k 的绝对数量可以保持很小（Pro 1024），压缩本身又把存储降了下来。两级叠加才同时动到算力与容量。

### 两种压缩率的分工

CSA 用 $m=4$，压得轻、保细节，再用 top-k 在全部历史里挑出相关的 1024 个 entry；HCA 用 $m'=128$，压得重、只给低分辨率的全局背景，但因为是稠密注意力，不需要 indexer。两类层交替堆叠，相当于让模型同时拥有两种分辨率：**CSA 负责「细粒度地选」，HCA 负责「粗粒度地看」**。

交替比例原文没有给（只说 "interleaved manner"），这是复现时首先要确认的参数；实现细节指向 HF 上的 inference 代码，本机不可达，未能核对。

### 一个走通的账（1M 上下文）

- V3.2 的 token 级稀疏：每层要为约 1,024K 个 token 各留一份 KV（只有被 top-k 选中的 2048 个参与计算，但存储仍在）。
- CSA：先压成约 262,144 个 entry。每个 entry 由 $2\,m$ 个原始 token 压成（相邻 entry 的窗口重叠），净压缩率仍是 1/4。核心注意力只看 top-k 个 entry 加 128 token 滑窗。
- 信息容量：Pro 的 $k=1024$、$m=4$，选中 entry 的等效压缩长度 $k\cdot m=4096$ 个 token；但每个 entry 实际由 $2m=8$ 个原始 token 压成，若选中的 entry 不相邻，原始 token 覆盖上界是 $2mk=8192$。top-k 的选择范围是**全部历史**，不是最近 4096 token。
- HCA：1M 下约 8192 个 entry，稠密注意力的成本可以接受。
- 合起来：相对 V3.2，Pro 的单 token FLOPs 是 27%、KV cache 是 10%；Flash 是 10% 与 7%。相对 BF16 GQA8（head dim 128）基线，1M 下 KV cache 约为该基线的 2%。

### 为什么残差要加双随机约束

mHC 是前作（Xie et al., 2026），V4 直接采用；这里只解释它为什么有用。残差流一扩宽（mHC 扩 4 倍），层间就多了一个可学习的混合矩阵；这个矩阵如果谱范数大于 1，信号会沿层指数放大。把矩阵投影到双随机矩阵（行、列和都为 1 且非负）后，谱范数不超过 1，残差变换是非扩张的；双随机矩阵对乘法封闭，所以叠多少层都还稳。这是一个有明确数学保证的约束，代价只是 20 步 Sinkhorn 迭代与一点工程开销（墙钟 6.7%）。

### 为什么 Muon 这次不需要 QK-Clip

MuonClip 的 QK-Clip 是针对 MLA 的补丁：MLA 推理时不物化 K，直接套 QK-Norm 不方便，于是按头缩放 Q/K 投影来压 logit（本笔记的理解）。V4 换成 CSA/HCA 后，核心注意力前可以直接对 query 与 compressed KV entry 做 RMSNorm，logit 天然不会爆，于是 Muon 可以按标准形式用，省掉了这套补丁。

### 与已有做法的区别

| 环节 | 已有做法 | V4 的做法 |
| --- | --- | --- |
| 稀疏 | 在原始 token 上 top-k（DSA） | 在压缩 entry 上 top-k，候选数少一个量级 |
| 长上下文成本 | 只压 KV 精度或只做稀疏 | 长度（CSA/HCA）+ 精度（KV 的 BF16+FP8；MoE/indexer 的 FP4）+ 落盘复用一起动 |
| 残差稳定性 | 标准残差 / HC（V3） | mHC（前作，V4 采用）：混合矩阵约束到双随机矩阵 |
| 后训练 | 混合 RL / 权重平均 | 领域专家 + 多教师 full-vocabulary OPD |

### 后训练为什么换 OPD

混合 RL 要把多个能力塞进同一个策略，奖励设计互相牵制；权重平均则要求各专家同构。OPD 把「每个领域先训一个专家」和「最后合成一个学生」解耦：学生在自己采样的轨迹上学多个教师的完整输出分布，不需要把教师的奖励函数拼在一起。代价是教师权重的存储与调度，以及 full-vocabulary KL 的显存开销。

### 代价

- **架构复杂、超参多但没有消融**：两种注意力 + 滑窗分支 + mHC + FP4 + 多教师 OPD，任何一处都要专门的 kernel 与并行策略；而交替比例、$m$/$m'$、top-k、$n_{\mathrm{win}}$、Sinkhorn 步数都没有扫参，调参只能靠经验。
- **压缩质量是新的依赖**：top-k 选的是学出来的 entry，压缩权重学不好，选得再准也没用；原文没有给压缩重建误差一类的指标。

---

## 方法

### 符号表

| 符号 | 含义 | 维度 / 取值 |
| --- | --- | --- |
| $X_l,F_l$ | 第 $l$ 层输入的扩宽残差流；该层的子层（注意力或 MoE） | $X_l$ 为 $n_{\mathrm{hc}}\times d$ |
| $n_{\mathrm{hc}},d$ | 残差流扩宽倍数；hidden size | 4；4096（Flash）/ 7168（Pro） |
| $A_l,C_l,B_l$ | 把残差压回 $d$ 维喂给子层、把子层输出写回扩宽流、残差混合三个映射 | $A_l\in\mathbb{R}^{1\times n_{\mathrm{hc}}}$；$C_l\in\mathbb{R}^{n_{\mathrm{hc}}\times1}$；$B_l\in\mathbb{R}^{n_{\mathrm{hc}}\times n_{\mathrm{hc}}}$（原文用 $n$） |
| $\tilde A_l,\tilde B_l,\tilde C_l$ | 三个映射的未约束参数（动态项与静态 bias $S$ 合并后） | — |
| $\alpha,\sigma,T_r,T_c,t_{\max}$ | 动态项的门控；Sigmoid；行/列归一化算子；Sinkhorn-Knopp 步数 | $\alpha$ 的取值原文未给；$t_{\max}=20$ |
| $h_t,H,n$ | query token 的输入隐藏态；长度为 $n$ 的输入 hidden states 矩阵；序列长度 | $h_t\in\mathbb{R}^d$，$H\in\mathbb{R}^{n\times d}$；$n$ 与 Muon 的 $n$ 同名不同物 |
| $H^I,q^I_{t,j},w^I_{t,j},k^I_s$ | 前作 DSA 的 indexer 头数、token 级 query/key/头权重（只在前置公式出现） | — |
| $u_t,e_i,E_i,E_{\mathrm{shared}},b_i,N_r,K_r$ | MoE 的 token 表示、第 $i$ 个路由专家、专家函数、共享专家、负载均衡 bias、路由专家数、每 token 激活数 | $K_r=6$；$N_r$ 见 §1 |
| $W^{a}_{KV},W^{b}_{KV},W^{a}_{Z},W^{b}_{Z}$ | CSA 两条 KV 序列与两套压缩权重的投影矩阵（原文 Eq 9–10） | $d\times c$ |
| $C^a,C^b,Z^a,Z^b,B^a,B^b$ | CSA 的两条 KV 序列、两段压缩权重、两段可学习位置 bias | 每条 $m$ 个 token 一块；$B^a,B^b\in\mathbb{R}^{m\times c}$ |
| $S^a_j,S^b_j$ | CSA 压缩时的行 softmax 权重（逐元素乘到 $C^a_j$、$C^b_j$ 上） | — |
| $m,m',k,n_{\mathrm{win}}$ | CSA / HCA 的压缩率；CSA 的 top-k；滑窗 token 数 | 4 / 128；1024（Pro）或 512（Flash）；128 |
| $C_i^{\mathrm{Comp}}$ | 第 $i$ 个 compressed entry | $\mathbb{R}^c$ |
| $S_j,C_j,Z_j,B$（HCA） | HCA 单条 KV 序列的行 softmax 权重、KV、压缩权重、位置 bias（与 CSA 同名不同物） | $B\in\mathbb{R}^{m'\times c}$ |
| $n_I,c_I,w^I_{t,h},q^I_{t,h},K_s^{\mathrm{IComp}},I_{t,s}$ | indexer 头数（原文记 $n^I_h$）；每头维度；第 $h$ 个 head 的可学习权重；query 在该 head 的投影；第 $s$ 个压缩块的 indexer key；query $t$ 对块 $s$ 的索引分 | $n_I=64$；$c_I=128$ |
| $W^{DQ},W^{IUQ},W^{w}$ | indexer query 的降维/上投影与头权重投影（原文 Eq 13–15） | $d\times d_c$；$d_c\times c_I n^I_h$；$d\times n^I_h$ |
| $c^Q_t,d_c$ | query 的压缩潜向量；其维度 | $d_c=1024$（Flash）/1536（Pro） |
| $n_h,c,g,d_g$ | 核心注意力头数、head dim、输出投影组数、组中间维 | 64/128；512；8/16；1024 |
| $q_{t,i},W^{UQ},o_{t,i},\hat o_t$ | 核心注意力第 $i$ 头的 query、上投影矩阵、输出、最终输出 | $c$；$d_c\times c n_h$；$c$；$d$ |
| $z'_h$ | 第 $h$ 个头的可学习 attention-sink logit（原文 Eq 27） | 标量 |
| $\hat X_l,W^{\mathrm{pre/res/post}}_l,S^{\mathrm{pre/res/post}}_l,\alpha^{\mathrm{pre/res/post}}_l$ | mHC 动态参数化的归一化输入、生成矩阵、静态 bias、门控（原文 Eq 3–5） | $\hat X_l\in\mathbb{R}^{1\times n_{\mathrm{hc}}d}$；$W^{\mathrm{pre/post}}\in\mathbb{R}^{n_{\mathrm{hc}}d\times n_{\mathrm{hc}}}$，$W^{\mathrm{res}}\in\mathbb{R}^{n_{\mathrm{hc}}d\times n_{\mathrm{hc}}^2}$；$S^{\mathrm{pre}}\in\mathbb{R}^{1\times n_{\mathrm{hc}}}$，$S^{\mathrm{post}}\in\mathbb{R}^{n_{\mathrm{hc}}\times1}$，$S^{\mathrm{res}}\in\mathbb{R}^{n_{\mathrm{hc}}\times n_{\mathrm{hc}}}$；$\alpha$ 为标量 |
| $\mu,G_t,M_t$ | Muon 的动量系数；第 $t$ 步梯度；动量累积 | $\mu=0.95$ |
| $O'_t,O_t,\gamma$ | Newton-Schulz 输出；重缩放后的更新；更新矩阵的 RMS 目标 | $\gamma=0.18$ |
| $\eta,\lambda$ | 学习率；decoupled weight decay | $\lambda=0.1$；$\eta$ 见 §4.2.2：峰值 2.7e-4（Flash）/2.0e-4（Pro） |
| $n,m$（Muon） | 更新矩阵的行、列数 | 与压缩率 $m,m'$ 同名不同物 |
| $\pi_\theta,\pi_{E_i},w_i,N,D_{\mathrm{KL}}$ | 学生策略；第 $i$ 个教师；教师权重；教师数；KL 散度（reverse，学生在左） | $N$ 在 10 个以上 |
| $M^{(t)},W_t$ | 第 $t$ 步 Sinkhorn 迭代矩阵（$M^{(0)}$ 为指数后的初值）；第 $t$ 步更新后的参数矩阵 | $M^{(t)}\in\mathbb{R}^{n_{\mathrm{hc}}\times n_{\mathrm{hc}}}$；$W_t$ 与参数同形；$M^{(t)}$ 与 Muon 的 $M_t$ 同名不同物 |

### 前置知识：读懂本节所需的背景

- **MLA 的低秩 KV 与解耦 RoPE（前作 V2/V3）**：MLA 不缓存每头 K/V，而缓存共享潜向量 $c_t^{KV}=W^{DKV}h_t$ 与一份走 RoPE 的共享 key $k_t^R=\mathrm{RoPE}(W^{KR}h_t)$，用时再上投影出 $k_t^C=W^{UK}c_t^{KV}$、$v_t=W^{UV}c_t^{KV}$。「每 token 一份 KV」指每层每个 token 仍要存 $c_t^{KV}$ 与 $k_t^R$；推理时 K 不物化，直接对 K 做 QK-Norm 不方便，这是理解 K2 改用 QK-Clip 的背景（本笔记对照两篇论文的理解）。本笔记补充（前置）。
- **DSA 的 token 级 top-k（前作 V3.2，原文 §2.3.1 明确说 CSA 复用它）**：lightning indexer 对每个 query 与每个历史 **token** 打分，取 top-$k$（V3.2 为 2048）送核心注意力，未被选中的 token 仍各存一份 KV。分数形式与 V4 的 Eq (16) 同构，只是被选对象是 token：
```math
I_{t,s}=\sum_{j=1}^{H^I}w^I_{t,j}\,\mathrm{ReLU}(q^I_{t,j}\cdot k^I_s),\qquad \mathcal{S}_t=\mathrm{TopK}_{s<t}(I_{t,:})
```
**逐项读法**：$H^I$ 是前作 indexer 的头数，$q^I_{t,j},k^I_s$ 是 token 级 query/key，$\mathcal{S}_t$ 是被选中的 token 集合。本笔记补充（前置）；直觉是稀疏只省算、不省存，V4 先把 $m$ 个 token 压成一个 entry，再在 entry 上做同样的 top-k。
- **mHC（前作 Xie et al., 2026；V4 直接采用）**：HC 把残差流扩成 $n_{\mathrm{hc}}\times d$，用 $X_{l+1}=B_lX_l+C_lF_l(A_lX_l)$ 混合；mHC 把 $B_l$ 用 Sinkhorn 投影到双随机矩阵（行/列和为 1、非负），V4 设 $n_{\mathrm{hc}}=4$、$t_{\max}=20$。它保证 $\|B_l\|_2\le1$、残差变换非扩张；V4 只是把它接到 CSA/HCA 与 MoE 两个子层上，细节见 §2。本笔记补充（前置）。
- **DeepSeekMoE 的共享 + 路由专家与无辅助损失均衡（前作 V3/DeepSeekMoE，原文 §2.1 只写改动）**：每层 1 个共享专家恒激活，$N_r$ 个路由专家中按 token 选 $K_r=6$ 个（$N_r$：Flash 256 / Pro 384）；V4 把 affinity 从 Sigmoid 换成 $\mathrm{Sqrt}(\mathrm{Softplus}(\cdot))$，门控只在选中专家内归一化。无辅助损失均衡给每个专家一个 bias $b_i$ 加到 affinity 上再选 top-$K_r$，按负载偏差的符号更新（V4 的 bias 更新速度为 0.001），避免把均衡项写进主损失：
```math
s_{i,t}=\mathrm{Sqrt}(\mathrm{Softplus}(u_t^\top e_i)),\quad
g_{i,t}=\frac{s_{i,t}}{\sum_{j\in\mathrm{TopK}}s_{j,t}},\quad
y_t=\sum_{i\in\mathrm{TopK}}g_{i,t}E_i(u_t)+E_{\mathrm{shared}}(u_t)
```
**逐项读法**：$u_t$ 是 token 表示，$e_i$ 是第 $i$ 个专家，$g_{i,t}$ 是选中专家内的归一化门控，$y_t$ 是共享专家与路由专家输出之和；$b_i$ 只在选 top-$K_r$ 时加到 affinity 上，不进入 $g_{i,t}$。本笔记补充（前置）；$b_i$ 的符号更新规则出自 V3，本篇只给更新速度。
- **FP8/FP4 与 per-block scaling（外部基础）**：量化把一块连续元素除以块内 scale 再取整，反量化乘回；块越小，动态范围越局部、误差越小：
```math
q=\mathrm{round}(x/s),\quad \hat x=s\,q,\quad s=\frac{\max_{j\in B}|x_j|}{q_{\max}}
```
**逐项读法**：$s$ 是块内 scale，$q$ 是量化后的整数码，$\hat x$ 是反量化值；$B$ 是一个量化块（块内取最大幅值），$q_{\max}$ 是该数值格式能表示的最大整数码。FP8 E4M3 是 4 位指数 + 3 位尾数，FP4 E2M1 只有 2 位指数 + 1 位尾数，动态范围窄得多。**V4 的 KV 不是 FP4**：RoPE 维存 BF16、其余维存 FP8；FP4 只用于 MoE 专家权重与 CSA indexer 的 QK 路径（§2.3.4、§5.2.1）。本笔记补充（前置）。
- **多教师 OPD 与 GRPO 的区别（原文 §5.1.2 有定义）**：GRPO 是 on-policy RL，对同一 prompt 采一组回答，用组内归一化 reward 当 advantage $A_i=(r_i-\bar r)/\mathrm{std}(r)$，优化的是「得分」；OPD 没有 reward model，学生在自己采样的轨迹上直接对齐多个教师的完整词表分布，最小化 $\sum_iw_iD_{\mathrm{KL}}(\pi_\theta\|\pi_{E_i})$（Eq 29），优化的是「教师在这些位置会怎么分布」。本笔记补充（前置）。
- **CSA/HCA 是本文贡献**：两者都是本篇 §2.3 新提出的注意力；CSA 只借用 DSA 的「indexer + top-k」框架，但把选择对象从 token 换成 compressed entry；HCA 不做稀疏。V4.1-Flash 的 CED/CSA2/FP4 主 KV 是后续版本，不适用于本篇。本笔记补充（前置）。

### 1. 总体架构：保留 V3 骨架，替换注意力、残差与优化器

V4 保留 Transformer、DeepSeekMoE 与 MTP，改动集中在三处：注意力（CSA/HCA 交替替代 MLA，每层另带一条 128 token 滑窗分支）、残差（mHC 把残差流扩到 $n_{\mathrm{hc}}=4$ 倍，并对块间混合矩阵加双随机约束）、优化器（除 embedding、prediction head、mHC 的静态 bias/门控与 RMSNorm 外，大部分模块用 Muon 替代 AdamW）。前向数据流是 token → embedding → 逐层 [CSA 或 HCA（+ 滑窗分支）与 MoE 两个子层，每个子层都由 mHC 的 pre/post mixing 包裹、子层之间做 residual mixing] → MTP 预测头。下表汇总原文 §4.2.1 的模型配置与 Table 1 的参数行（Table 1 本身只给 Architecture、激活/总参数与 benchmark 行，层数、hidden、注意力与专家配置取自 §4.2.1），逐项数值见 `audit.md`：

| 配置 | V4-Flash | V4-Pro |
| --- | --- | --- |
| 层数 / hidden size | 43 / 4096 | 61 / 7168 |
| 前两层注意力 | 纯 SWA | HCA |
| 共享 + 路由专家（每 token 激活） | 1 + 256（6） | 1 + 384（6） |
| 总参数 / 激活参数 | 284B / 13B | 1.6T / 49B |
| 预训练 token | 32T | 33T |

![Figure 2：DeepSeek-V4 总体架构（mHC、CSA/HCA、DeepSeekMoE 与 MTP）](assets/fig2-architecture.png)

*Figure 2（原文 p6）：总体架构，标出 mHC、CSA/HCA、DeepSeekMoE 与 MTP 的相对位置。*

### 2. mHC：把残差映射约束到双随机矩阵（前作，V4 采用）

mHC 是前作（Xie et al., 2026）提出的残差方案，V4 直接采用，超参为 $n_{\mathrm{hc}}=4$、$t_{\max}=20$；本节按原文 §2.2 的简述复述它在 V4 里的用法，动机、理论性质与消融属于前作。在 V4 里，$F_l$ 分别是 CSA/HCA 子层与 MoE 子层，pre/post mixing 与 residual mixing 按 Figure 2 套在每个子层上。Hyper-Connections（HC）先把残差流从 $d$ 维扩成 $n_{\mathrm{hc}}\times d$，用三个线性映射 $A_l$、$B_l$、$C_l$ 分别控制输入、残差变换与输出（原文 Eq 1）：

```math
X_{l+1} = B_l X_l + C_l F_l(A_l X_l)
```

**逐项读法**：$A_l$ 把扩宽后的残差压回 $d$ 维喂给第 $l$ 层，$F_l$ 是该层（MoE 或注意力），$C_l$ 把层输出写回扩宽的残差流，$B_l$ 决定旧残差如何混合到下一层。HC 与 mHC 共用这一形式，差别只在 $B_l$ 受什么约束。

HC 的问题是深层堆叠时训练会频繁出现数值不稳定（原文只说现象，没有给机理）。一个常见的解释是 $B_l$ 的谱范数可能大于 1、信号沿层指数放大——**这一步是笔记推断，原文没有给出**。mHC 把 $B_l$ 限制在 Birkhoff 多面体上，并把 $A_l,C_l$ 约束到非负有界；参数化是「动态 + 静态」两部分，$X_l$ flatten 后做 RMSNorm 得 $\hat X_l$，动态项先乘小值门控 $\alpha$ 再加静态 bias $S$（原文 Eq 2–8）：

```math
\begin{aligned}
B_l&\in\mathcal{M}=\{M\in\mathbb{R}^{n_{\mathrm{hc}}\times n_{\mathrm{hc}}}\mid M\mathbf{1}_{n_{\mathrm{hc}}}=\mathbf{1}_{n_{\mathrm{hc}}},\ \mathbf{1}_{n_{\mathrm{hc}}}^\top M=\mathbf{1}_{n_{\mathrm{hc}}}^\top,\ M\ge0\},\\
\tilde A_l&=\alpha^{\mathrm{pre}}_l(\hat X_lW^{\mathrm{pre}}_l)+S^{\mathrm{pre}}_l,\quad
\tilde B_l=\alpha^{\mathrm{res}}_l\operatorname{Mat}(\hat X_lW^{\mathrm{res}}_l)+S^{\mathrm{res}}_l,\quad
\tilde C_l=\alpha^{\mathrm{post}}_l(\hat X_lW^{\mathrm{post}}_l)^T+S^{\mathrm{post}}_l,\\
A_l&=\sigma(\tilde A_l),\qquad C_l=2\sigma(\tilde C_l),\\
M^{(0)}&=\exp(\tilde B_l),\qquad M^{(t)}=T_r(T_c(M^{(t-1)})),\qquad B_l=M^{(t_{\max})},\quad t_{\max}=20
\end{aligned}
```

**逐项读法**：第一行是 Birkhoff 多面体——$\mathbf{1}_{n_{\mathrm{hc}}}$ 为全 1 向量，$M\mathbf{1}_{n_{\mathrm{hc}}}=\mathbf{1}_{n_{\mathrm{hc}}}$ 约束行和为 1，$\mathbf{1}_{n_{\mathrm{hc}}}^\top M=\mathbf{1}_{n_{\mathrm{hc}}}^\top$ 约束列和为 1，$M\ge0$ 逐元素非负，合起来就是双随机矩阵；其谱范数不超过 1，残差变换非扩张，且双随机矩阵对乘法封闭，所以多层堆叠仍稳。第二行是动态参数化：$\hat X_l=\mathrm{RMSNorm}(\mathrm{vec}(X_l))\in\mathbb{R}^{1\times n_{\mathrm{hc}}d}$，$\operatorname{Mat}(\cdot)$ 把 $1\times n_{\mathrm{hc}}^2$ 重排成 $n_{\mathrm{hc}}\times n_{\mathrm{hc}}$；$\alpha$ 只乘动态项 $(\hat X_lW)$，不是乘在「动态项 + 静态 bias」之和上。第三行用 Sigmoid 保证 $A_l$ 非负有界，$C_l$ 乘 2 把值域加倍。第四行先取指数保证 $B_l$ 严格正，再交替做列归一化 $T_c$ 与行归一化 $T_r$（原文写法是先列后行），20 步后得到近似的双随机矩阵。工程代价是额外的激活内存与流水线通信；作者用融合 kernel、选择性重算（重算层间 hidden state 与归一化后的层输入，不重算计算密集算子）以及调整 DualPipe 1F1B 抵消，最终墙钟开销是重叠后 1F1B 阶段的 **6.7%**。

### 3. CSA：先压缩，再在压缩 entry 上做稀疏选择

![Figure 3：CSA 的核心结构（压缩 → Lightning Indexer → top-k → 共享 KV MQA，另加滑窗分支）](assets/fig3-csa.png)

*Figure 3（原文 p9）：先按 4:1 分块压缩，再由 indexer 给每个压缩块打分、选 top-k，只对被选中的 entry 做共享 KV MQA；另有一条 128 token 滑窗分支补局部细节。*

CSA 的目标是把「每个 token 一个 KV」变成「每 $m$ 个 token 一个 compressed entry」。它先由 $C^a=HW^{a}_{KV}$、$C^b=HW^{b}_{KV}$、$Z^a=HW^{a}_{Z}$、$Z^b=HW^{b}_{Z}$ 得到两条 KV 序列与两套压缩权重（原文 Eq 9–10），每个 entry 由当前块的 $m$ 个 $C^a$ 与前一块的 $m$ 个 $C^b$ 共同决定：

```math
\begin{aligned}
[S^a_{mi:m(i+1)-1}; S^b_{m(i-1):mi-1}] &= \operatorname{Softmax}_{row}([Z^a_{mi:m(i+1)-1}+B^a;\ Z^b_{m(i-1):mi-1}+B^b]),\\
C_i^{\mathrm{Comp}} &= \sum_{j=mi}^{m(i+1)-1} S^a_j \odot C^a_j + \sum_{j=m(i-1)}^{mi-1} S^b_j \odot C^b_j
\end{aligned}
```

**逐项读法**：方括号里是两段拼接的 logits——$Z^a$ 段是当前块的压缩权重加位置 bias $B^a$，$Z^b$ 段是前一块的权重加 $B^b$；在拼接后的 `2m` 个位置上做行 softmax 得到 $S^a$、$S^b$；再用它们分别对 $C^a$、$C^b$ 加权求和（$\odot$ 是逐元素乘）。于是每个 entry 实际看了 `2m` 个原始 KV，但相邻 entry 的 $C^b$ 与 $C^a$ 窗口重叠，净压缩率仍是 1/m。$i=0$ 时 $Z^b$ 段与 $C^b$ 段分别用负无穷和零填充（原文 Eq 11–12 后一句）。

压缩之后是 **Lightning Indexer**：indexer key 用与 $C^{\mathrm{Comp}}$ **相同的压缩操作**得到，维度是 $c_I=128$；query 先降维到 $c^Q_t$，再上投影成 $n^I_h$ 个 indexer head，头权重由另一条线性映射给出。分数与 top-k 选择如下（原文 Eq 13–17）：

```math
\begin{aligned}
c^Q_t&=h_tW^{DQ},\quad [q^I_{t,1};\dots;q^I_{t,n^I_h}]=c^Q_tW^{IUQ},\quad w^I_t=h_tW^{w},\\
I_{t,s}&=\sum_{h=1}^{n_I}w^I_{t,h}\operatorname{ReLU}\left(q^I_{t,h}\cdot K_s^{\mathrm{IComp}}\right),\\
C^{\mathrm{SprsComp}}_t&=\{C^{\mathrm{Comp}}_s\mid I_{t,s}\in\mathrm{TopK}(I_{t,:})\}
\end{aligned}
```

**逐项读法**：$h_t$ 是 query token 的隐藏态，$W^{DQ}$ 把 hidden 压到 $d_c$（Pro 1536 / Flash 1024），$W^{IUQ}$ 再升到 $c_In^I_h$，$W^w$ 产生 $n^I_h$ 个头权重；核心注意力的 query 也用同一个 $c^Q_t$（见 Eq 18），所以这条低秩路径是 indexer 与主注意力共享的。$I_{t,s}$ 是 query $t$ 对第 $s$ 个压缩块的「选谁」分数，不是最终注意力权重；ReLU 让分数不必归一化，top-k 只看相对大小，因此可以跑得很便宜。原文限定 $s<\lfloor t/m\rfloor$，即只能看**当前块之前**的压缩块；被选中的是 compressed entry $C^{\mathrm{Comp}}_s$，不是原始 token，$k$ 是 entry 数（Pro 1024 / Flash 512），所以 1M 下候选集约 262,144 个 entry，top-k 在其中选。这是 CSA 与 V3.2 DSA 的关键差别——DSA 的 top-k 直接作用在 token 上，未选中的 token 仍要存 KV。

选出 top-k 个 entry 后，CSA 用**共享 KV MQA** 做核心注意力：每个被选中的 entry 同时当 key 与 value，query 从同一个 $c^Q_t$ 上投影出 $n_h$ 个头（原文 Eq 18–19）；softmax 还带 attention sink（原文 Eq 27）：

```math
\begin{aligned}
[q_{t,1};\dots;q_{t,n_h}]&=q_t=c^Q_tW^{UQ},\\
o_{t,i}&=\mathrm{CoreAttn}\left(q_{t,i},\,C^{\mathrm{SprsComp}}_t,\,C^{\mathrm{SprsComp}}_t\right),\\
s_{h,i,j}&=\frac{\exp(z_{h,i,j})}{\sum_{k}\exp(z_{h,i,k})+\exp(z'_h)}
\end{aligned}
```

**逐项读法**：$W^{UQ}\in\mathbb{R}^{d_c\times cn_h}$；$o_{t,i}\in\mathbb{R}^c$ 是第 $i$ 个头的输出，$n_h$ 个头的输出拼成 $o_t\in\mathbb{R}^{cn_h}$。因为 $c\cdot n_h$ 很大（Pro 为 $512\times128$），输出不做一次性投影，而是先分成 $g$ 组投到 $d_g$ 维（$d_g<c n_h/g$），再拼起来投回 $d$（grouped output projection）；$d_g=1024$，$g$ 为 8（Flash）/16（Pro）。$z_{h,i,j}$ 是第 $h$ 头、第 $i$ 个 query 对第 $j$ 个位置（原始 token 或 compressed block）的 logit；分母多出的 $\exp(z'_h)$ 没有对应的分子项，所以该头的注意力总和可以小于 1、甚至接近 0，$z'_h$ 是每个头一个可学习标量，相当于给「什么都不看」留一个出口。

四个容易漏的细节：

- **滑窗分支**：每个 query 额外保留最近 $n_{\mathrm{win}}=128$ 个未压缩 KV，和选中的 entry 一起做核心注意力。原因是因果性要求 query 只能看「之前的完整压缩块」，它看不到自己所在块内的其他 token。
- **部分 RoPE**：只对 query、KV entry 与核心注意力输出的最后 64 维加 RoPE；因为 KV entry 同时当 key 与 value，输出会带上绝对位置，所以再对输出加位置 `-i` 的 RoPE，把绝对位置抵消成相对位置。
- **QK RMSNorm**：核心注意力之前对每个 query head 与 compressed KV entry 做 RMSNorm，防止 logit 爆炸；这也是后面 Muon 不需要 QK-Clip 的原因。
- **选择范围**：top-k 选的是 compressed entry，不是原始 token，且范围是当前块之前的全部压缩块。Pro 的 $k=1024$、$m=4$ 对应约 4096 token 的等效压缩长度；1M 下 compressed entry 总数约 262,144，top-k 是在这全部 entry 里选。

### 4. HCA：128:1 压缩，但不做稀疏

HCA 的压缩方式与 CSA 类似，但只用一条 KV 序列、不做重叠压缩，压缩率 $m'=128$（远大于 CSA 的 4），压缩后直接做稠密注意力，不经过 indexer 与 top-k。它先算 $C=HW_{KV}$、$Z=HW_Z$（原文 Eq 20–21），再把每 $m'$ 个 token 压成一个 entry（原文 Eq 22–23）：

```math
S_{m'i:m'(i+1)-1} = \operatorname{Softmax}_{row}(Z_{m'i:m'(i+1)-1}+B), \qquad
C_i^{\mathrm{Comp}} = \sum_{j=m'i}^{m'(i+1)-1} S_j \odot C_j
```

**逐项读法**：每 128 个 token 的 KV 被加权求和成一个 entry；一个 HCA 层在 1M 上下文下只有约 8192 个 entry，稠密注意力的成本可以接受。query 同样先降维再上投影（原文 Eq 24–25），核心注意力是 $o_{t,i}=\mathrm{CoreAttn}(q_{t,i},C^{\mathrm{Comp}},C^{\mathrm{Comp}})$（原文 Eq 26）；注意力的 key/value 由两部分拼成：当前 query 之前的全部 $C^{\mathrm{Comp}}$（全局、128:1 的低分辨率分支）与最近 $n_{\mathrm{win}}$ 个未压缩 KV（局部、1:1 分支）。HCA 沿用 CSA 的共享 KV MQA 与 grouped output projection 策略，只是没有 indexer。分工可以这样理解（本笔记的解读）：**CSA 负责「细粒度地选」——4:1 压缩后仍有 top-k，能在长历史里挑出相关片段；HCA 负责「粗粒度地看」——128:1 压缩后稠密扫全历史，提供低分辨率的全局背景。** 交替堆叠相当于让模型同时拥有这两种分辨率。

### 5. 效率从哪来：四个叠加项

压缩（CSA 1/4、HCA 1/128）、稀疏（只对 top-k 个 entry 做核心注意力）、低精度存储、低精度计算四项叠加。**KV 的存储不是 FP4**：RoPE 维用 BF16、其余维用 FP8，整体约为纯 BF16 的一半（原文只说 "nearly half"，没有给 KV 的 block size 或 scale 规则）。FP4 用在两处：MoE 专家权重与 CSA indexer 的 QK 路径——后者的 Q/K 激活以 MXFP4 缓存、加载、相乘，index score 还从 FP32 降到 BF16，top-k selector 约 2× 加速、KV entry 召回率 99.7%（§5.2.1）。QAT 的路径（以 MoE 权重为例）是 FP32 master 权重 → FP4 → 反量化到 FP8 参与计算：

```math
w_{\mathrm{FP4}}=\mathrm{quant}_{E2M1}\!\left(\frac{w_{\mathrm{FP32}}}{s_{1\times32}}\right),\qquad
\hat w_{\mathrm{FP8}}=s_{1\times32}\cdot w_{\mathrm{FP4}}
```

**逐项读法**（原文 §5.2.1）：MXFP4 以 $1\times32$ 的 tile 为单位取 scale，反量化乘回后得到的 $\hat w$ 是 FP8 可精确表示的数。原文说这一步**无损**，理由是 FP8(E4M3) 比 FP4(E2M1) 多 2 个指数位；只要每个 FP8 量化块（$128\times128$）内 FP4 子块的 scale 最大值/最小值之比不超过某阈值，细粒度 scale 就能被 FP8 的动态范围吸收。反向对前向的 FP8 权重求梯度、直接回传 FP32 master，相当于 STE。

汇总口径是：以 BF16 GQA8（head dim 128）为基线，V4 在 1M 下的 KV cache 约为该基线的 **2%**（原文写作 "approximately 2% times of that baseline"，措辞拗口，应读作「约为基线的 2%」）；相对 V3.2，Pro 的 KV 是 10%、Flash 是 7%，单 token FLOPs 分别是 27% 与 10%。KV 布局也因此变异构：`state cache` 放滑窗的最近 $n_{\mathrm{win}}$ 个 KV 与「还没凑够一个压缩块」的尾部状态；`classical KV cache` 放 compressed entry，每个 block 覆盖 $\operatorname{lcm}(m,m')$ 个原始 token（按 $m=4$、$m'=128$ 即每块 32 个 CSA entry + 1 个 HCA entry，本笔记复算）；compressed entry 还能全部落盘做共享前缀复用。

### 6. Muon：不需要 QK-Clip 的版本

与 K2 的 MuonClip 最大的区别是**不做 QK-Clip**：V4 原文只说自己的架构允许在核心注意力前直接对 query 与 compressed KV entry 做 RMSNorm，logit 不会爆，因此不用 QK-Clip，没有展开 K2 的动机；对照 K2 的 MLA，推理时不物化 K，直接套 QK-Norm 不方便，所以它改用按头缩放 Q/K 投影的 QK-Clip（这一句是笔记的对照理解）。

算法主体是标准 Muon + Nesterov + weight decay + RMS 重缩放：

```math
\begin{aligned}
M_t &= \mu M_{t-1} + G_t,\\
O'_t &= \operatorname{HybridNewtonSchulz}(\mu M_t + G_t),\\
O_t &= O'_t \cdot \sqrt{\max(n,m)} \cdot \gamma,\\
W_t &= W_{t-1}(1-\eta\lambda) - \eta O_t
\end{aligned}
```

**逐项读法**：先累积动量 $M_t$，再用 Nesterov 组合 $\mu M_t+G_t$；`HybridNewtonSchulz` 把矩阵近似正交化成 $UV^{T}$；随后乘 $\sqrt{\max(n,m)}\cdot\gamma$ 把更新矩阵的 RMS 缩放到 $\gamma$，以便复用 AdamW 的学习率；最后做 decoupled weight decay 并更新。原文 Algorithm 1 第 6 行只有这个乘法、没有除以 $\|O'_t\|_{\mathrm{RMS}}$：NS 输出近似正交，其 RMS 约为 $1/\sqrt{\max(n,m)}$，乘上 $\sqrt{\max(n,m)}$ 后 RMS 约为 1，再乘 $\gamma$ 即达到目标。

混合 Newton-Schulz 共 10 步。单步迭代是（原文 Eq 28）：

```math
M_k=aM_{k-1}+b(M_{k-1}M_{k-1}^T)M_{k-1}+c(M_{k-1}M_{k-1}^T)^2M_{k-1}
```

**逐项读法**：先把输入按 $M_0=M/\|M\|_F$ 归一化，保证最大奇异值不超过 1；每一步用 $M_{k-1}M_{k-1}^T$ 的高次项把奇异值往 1 推。前 8 步用 $(a,b,c)=(3.4445,-4.7750,2.0315)$ 快速收敛，后 2 步换成 $(2,-1.5,0.5)$ 精确稳定在 1。超参是 momentum `0.95`、weight decay `0.1`、RMS 目标 `0.18`；embedding、prediction head、mHC 的静态参数与门控、RMSNorm 仍用 AdamW。工程上，Muon 需要完整梯度矩阵，所以稠密参数用 knapsack 分片（每 rank 最多 5 个矩阵，padding 开销 <10%），MoE 梯度在同步前用随机舍入降到 BF16 以减半通信（细节见 `audit.md`）。

### 7. 后训练：GRM 与多教师 on-policy distillation

每个领域（数学、代码、agent、指令跟随等）先做 SFT + GRPO 训出专家；难验证任务不再训标量 reward model，而是用 rubric 指导的 RL 数据让 actor 自己当 **Generative Reward Model（GRM）**——同一个网络既生成回答又评估回答；最后用 10 个以上教师做 on-policy distillation，而不是混合 RL 或权重平均：

```math
\mathcal{L}_{\mathrm{OPD}}(\theta) = \sum_{i=1}^{N} w_i \cdot D_{\mathrm{KL}}\left(\pi_\theta \,\|\, \pi_{E_i}\right)
```

**逐项读法**（原文 Eq 29）：对每个教师算 reverse KL（学生在前、教师在后），按教师权重 $w_i$ 加权求和；轨迹由学生自己采样，所以是 on-policy。这里**没有 reward 或 advantage 项**——$w_i$ 是教师权重，不是奖励；它与 GRPO 的区别正在于此：GRPO 用组内归一化奖励更新策略，OPD 直接匹配教师的输出分布。原文强调 **full-vocabulary logit distillation**：保留完整 logit 分布算 KL，而不是只取每个 token 位置的标量估计（把 $sg[\log(\pi_{E_i}/\pi_\theta)]$ 当 per-token advantage 塞进策略损失）；后者省资源但梯度方差大、训练不稳。三种推理模式（Non-think / Think High / Think Max）通过不同的长度惩罚与上下文窗口训出来；Think Max 用一段要求「绝对最大推理努力、不许走捷径、完整写出 deliberation、逐项压力测试」的 system prompt，适合离线高价值任务。

### 8. 与 V3/V3.2 的结构差异

注意力从 MLA + token 级 DSA 换成 CSA（4:1 压缩 + entry 级 top-k）与 HCA（128:1 稠密）交替，外加 128 token 滑窗；残差从标准残差换成前作 mHC（流宽 ×4、混合矩阵投影到双随机矩阵）；优化器从 AdamW 换成 Muon 为主（少数模块保留 AdamW，且不需要 QK-Clip）；后训练从混合 RL 换成「领域专家 SFT+GRPO → GRM → 多教师 OPD」；KV 从每 token 一份换成 compressed entry（BF16 RoPE 维 + FP8 其余）加落盘复用。结构上的净效果是：稀疏从「token 粒度」上移到「压缩块粒度」，于是 top-k 的数量不再随原始上下文线性增长。

### 延伸阅读

- DSA 与 MLA 的完整推导见 [DeepSeek-V3.2 笔记](../2512.02556-v1-deepseek-v3.2/note.md)；本文只用到它的「lightning indexer + token 级 top-k」框架。
- mHC 的动机、理论性质与消融见 [前作笔记](../2512.24880-v2-mhc/note.md)；本文只用到它在 V4 里的接法。
- V4.1-Flash 的 [CED、CSA2 与 FP4 主 KV](../deepseek-v4.1-flash/note.md) 是后继版本的改动，不是本篇的 CSA/HCA；读 V4.1 时不要把三者混成同一套机制。

---

## 主要结果

评测设置（完整口径见 `audit.md`）：知识与推理任务温度 1.0，Non-think / High / Max 的上下文窗口分别为 8K / 128K / 384K；代码 agent 用内部框架（bash + file-edit，最多 500 步、512K 上下文）；Codeforces 取 14 场 Div.1、每题 32 个候选抽 10 个排序；MRCR 与 CorpusQA 上 Opus 4.6、Gemini 3.1 Pro 的数字是作者按统一配置重测，不是官方成绩。原文没有给硬件型号、GPU 数或训练时长。

1. **长上下文的成本确实压下来了**：1M 下单 token FLOPs 与 KV cache 相对 V3.2 分别降到 27% / 10%（Pro）与 10% / 7%（Flash）；相对 BF16 GQA8 基线，KV 约为 2%。这是全文最硬的一组数字。
2. **知识是「超开源、追不上闭源」**：SimpleQA-Verified 57.9，比 K2.6（36.9）与 GLM-5.1（38.1）高约 20 个百分点，但 Gemini-3.1-Pro 是 75.6；GPQA Diamond 90.1 **低于 K2.6 的 90.5**；HLE 37.7 低于三家闭源。
3. **代码与竞赛数学是强项，开放式长探索是短板**：LiveCodeBench 93.5 与 Codeforces 3206 是表内最高，HMMT 95.2、IMOAnswerBench 89.8 略低于 GPT-5.4（97.7 / 91.4）；但 Apex 只有 38.3，远低于 GPT-5.4 的 54.1 与 Gemini 的 60.9，而 Apex Shortlist 90.2 又是表内最高——差距集中在需要开放式长探索的题。
4. **长上下文强于 Gemini、弱于 Opus**：MRCR 1M 83.5（Opus 92.9、Gemini 76.3）、CorpusQA 1M 62.0（Opus 71.7、Gemini 53.8）。注意 Table 6 的 83.5 与 Figure 9 在 1024k 的读数（约 59%）对不上，差 24.5 个百分点，原文没有解释口径（见 `audit.md`）。
5. **尺寸的收益主要在知识，推理靠后训练与预算**：Flash-Max → Pro-Max 的 SimpleQA 从 34.1 升到 57.9，但 HMMT 只从 94.8 到 95.2；agent 任务仍吃规模（Terminal Bench 56.9 → 67.9、BrowseComp 73.2 → 83.4）。Max 模式的代价是 token——HLE 上 Pro 从约 0.6k token 的 7.8 涨到约 53k token 的 37.9，边际收益递减。

原文 Table 6 共 22 个 benchmark 行，下表摘录 11 行（略去 Chinese-SimpleQA、HMMT 2026 Feb、IMOAnswerBench、Apex Shortlist、CorpusQA 1M、SWE Verified、SWE Multilingual、BrowseComp、GDPval-AA、MCPAtlas Public、Toolathlon）；粗体是行内最高，原文的下划线第二名在此省略，`-` 为原文空格：

| Benchmark | Opus-4.6 | GPT-5.4 | Gemini-3.1-Pro | K2.6 | GLM-5.1 | V4-Pro-Max |
| --- | --- | --- | --- | --- | --- | --- |
| MMLU-Pro (EM) | 89.1 | 87.5 | **91.0** | 87.1 | 86.0 | 87.5 |
| SimpleQA-Verified (Pass@1) | 46.2 | 45.3 | **75.6** | 36.9 | 38.1 | 57.9 |
| GPQA Diamond (Pass@1) | 91.3 | 93.0 | **94.3** | 90.5 | 86.2 | 90.1 |
| HLE (Pass@1) | 40.0 | 39.8 | **44.4** | 36.4 | 34.7 | 37.7 |
| LiveCodeBench (Pass@1) | 88.8 | - | 91.7 | 89.6 | - | **93.5** |
| Codeforces (Rating) | - | 3168 | 3052 | - | - | **3206** |
| Apex (Pass@1) | 34.5 | 54.1 | **60.9** | 24.0 | 11.5 | 38.3 |
| MRCR 1M (MMR) | **92.9** | - | 76.3 | - | - | 83.5 |
| Terminal Bench 2.0 (Acc) | 65.4 | **75.1** | 68.5 | 66.7 | 63.5 | 67.9 |
| SWE Pro (Resolved) | 57.3 | 57.7 | 54.2 | **58.6** | 58.4 | 55.4 |
| HLE w/ tools (Pass@1) | 53.1 | 52.0 | 51.6 | **54.0** | 50.4 | 48.2 |

几点必须一起读的口径：**GPT-5.4 的空格不是零分**（空格是 LiveCodeBench、SWE 系列、MRCR、CorpusQA 未测，Codeforces 有值 3168；原文只在 1M 长上下文一节说明 GPT-5.4 的 API 大面积失败，LiveCodeBench 与 SWE 两列未说明原因）；**Agent 数字依赖内部 harness**（SWE/Terminal 用内部 bash + file-edit 框架，BrowseComp 与 HLE w/ tools 用 websearch + Python harness，与公开 leaderboard 的 scaffold 不同，跨模型比较要打折扣；Terminal-Bench 2.0 还有环境问题，作者承认后仍按原始数据集报告）。

---

## 边界与局限

**作者明确承认的**：

- **架构复杂，且本版没有多模态**：为了降低风险保留了很多「初步验证过」的组件与技巧，导致架构不够优雅，未来要做「蒸馏到最本质的设计」；多模态只在未来方向里提到。
- **稳定性技巧的机理不清**：Anticipatory Routing 与 SwiGLU Clamping 有效，但 §4.2.3 说它们的机理「a comprehensive theoretical understanding … remains an open question」，§6 又说「their underlying principles remain insufficiently understood」。

**读者根据证据提出的**：

- **几乎没有消融，也没有方差**：CSA/HCA 交替比例、$m$/$m'$、top-k、$n_{\mathrm{win}}$、indexer 头数、mHC 的 $n_{\mathrm{hc}}$ 与 $t_{\max}$、FP4 对质量的影响，都没有扫参（Table 7 的「尺寸 × 模式」是不同模型，不是同模型改一个变量）；原文也未给方差、误差棒或随机种子，未说明是否多次运行取平均。
- **主结果要打折**：GPQA 低于 K2.6，Apex 远低于闭源，SWE Pro 与 HLE w/ tools 落后，Table 6 也没有 V3.2-Think 的后训练对照；MRCR 更有一处口径冲突——表格 83.5 与 Figure 9 在 1024k 约 59 差 24.5 个百分点，原文没有解释，这不影响「128K 内稳定、之后退化」的定性结论，但影响「1M 还能保留多少」的定量判断。
- **自评 GRM 的偏差未讨论**：actor 同时当 judge，可能奖励「自己偏好的推理风格」，原文只给了「少量人工标注 + 泛化好」的正面说法。

---

## 与其他工作的关系

- **DeepSeek-V3.2**（00133，[笔记](../2512.02556-v1-deepseek-v3.2/note.md)）：V4 的直接前代。DSA 是 token 级 top-k（2048）、KV 每 token 一份；V4 改成「先压缩再 top-k」，top-k 作用在 compressed entry 上。后训练上，V3.2 用混合 RL，V4 整个换成多教师 OPD。
- **DeepSeek-V4.1-Flash**（00191，[笔记](../deepseek-v4.1-flash/note.md)）：V4 的后继。CED、CSA2 与 FP4 主 KV 都是在 V4 的「全局 + SWA 分支」与异构 KV 布局上做替换或再压缩，不是另起一套架构。
- **Kimi K2**（00083，[笔记](../2507.20534-v2-kimi-k2/note.md)）：同为 61 层的万亿 MoE，但路线相反——K2 用 MLA + MuonClip（QK-Clip），V4 用 CSA/HCA + Muon（靠 QK RMSNorm）；K2 每 token 激活 8 个专家 + 1 个共享，V4 是 6 个路由 + 1 个共享。
- **mHC**（00148）：V4 的残差模块来自这篇独立论文；本笔记只覆盖 V4 里的用法与工程实现，动机、理论性质与消融要看原文。

<!-- 维护档案见同目录 audit.md（不随站点发布） -->
