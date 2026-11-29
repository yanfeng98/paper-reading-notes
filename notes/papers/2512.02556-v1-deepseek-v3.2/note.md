# DeepSeek-V3.2: Pushing the Frontier of Open Large Language Models

## 来源信息

| 项 | 内容 |
| --- | --- |
| 标题 | DeepSeek-V3.2: Pushing the Frontier of Open Large Language Models |
| 作者 | DeepSeek-AI（arXiv 元信息记 "DeepSeek-AI and 263 other authors"；未标通讯作者） |
| 机构 | DeepSeek-AI |
| 来源 | [arXiv:2512.02556v1](https://arxiv.org/abs/2512.02556)（[PDF](https://arxiv.org/pdf/2512.02556v1)） |
| 版本 | v1（2025-12-02 提交，23 页）；仓库 00133 是同一稿的 HF 副本，差异见 `audit.md` |
| 阅读日期 | 2026-11-05 |

---

## 核心结论

一句话：**V3.2 不是重新预训练一个模型，而是在 V3.1-Terminus 上通过继续预训练植入 DSA（稀疏注意力），再用超过预训练成本 10% 的后训练算力、约 8.5 万条 agent 任务做 RL，把开源模型在 reasoning 上推到 GPT-5 附近、在 agentic 任务上明显拉近，同时把 128K 上下文的服务成本压到 V3.1-Terminus 的约 1/3.5（prefill）与 1/8.5（decode）。**

- **问题**：作者认为闭源模型在复杂任务上的领先仍在扩大，原因有三——vanilla attention 的长序列成本、后训练算力不足、agent 环境与指令遵循落后。
- **核心想法**：主注意力只对每个 query 的 top-2048 个历史 KV entry 计算，选谁由一个小而便宜的 lightning indexer 打分；其余部分沿用 V3.1-Terminus，所以能从它继续训练。
- **怎么做到**：先冻结主模型、用 2.1B token 只训 indexer，再放开全模型用 943.7B token 做稀疏训练；后训练把 reasoning、agent、alignment 合成一个 GRPO 阶段，配四个针对训练/推理不一致的稳定化手段。
- **关键结果**：Table 2 的 19 个基准里 15 个是开源模型最高（本笔记按表复算）；Speciale 在 8 项推理/代码基准上对 GPT-5 七胜一平，IMO/CMO/IOI/ICPC 均达金牌线。
- **定位**：不是完整架构报告（不披露参数量、层数、预训练数据）；适合做长上下文推理、稀疏注意力、MoE RL 稳定性、agent 数据与测试时上下文管理的工程读者，价值在把「效率、RL 稳定性、agent 数据」三条线接起来。

---

## 问题

**开源与闭源的分叉（§1）**。作者的判断是：reasoning model 之后开源社区仍在进步，但闭源模型的性能轨迹上升更快，差距在复杂任务上扩大而不是收敛。他们把这归因于三个具体缺陷：

1. **架构效率**：主流仍是 vanilla attention，长序列的训练与部署成本都受限，也拖累了后训练的规模化。
2. **后训练算力**：开源模型在 post-training 上的投入不足，硬任务上打不过闭源。
3. **Agent 泛化与指令遵循**：开源模型在真实工具环境中明显落后，影响部署。

**这三个缺陷对应的具体卡点**：

- **长上下文的成本结构**：$O(L^{2})$ 的注意力让 128K 下的 prefill 与 decode 都变贵；decode 每步都要重读 KV，序列越长，单位 token 的成本越高。
- **换架构的代价**：直接换一套新注意力通常要从头预训练，等于放弃 V3.1-Terminus 已经花掉的算力。论文要的是「保持长上下文质量、只降计算」且能续训的方案。
- **RL 的规模与稳定性**：多阶段 RL（reasoning → agent → alignment）会带来灾难性遗忘；训练框架与推理框架在 MoE 路由、top-p/top-k 截断上的不一致，会让重要性采样的假设失效。
- **Agent 数据的供给**：真实工具（搜索 API、代码执行、Jupyter）覆盖的领域有限，难以大规模构造「难而可验证」的任务；合成环境可以批量生成 `<environment, tools, task, verifier>` 四元组。

**本文的设定与前提**：

- 起点是 V3.1-Terminus（128K），只做继续预训练，不换 base、不重训。
- DSA 建在 MLA 的 MQA 模式上：一个 KV entry 服务该 query 的所有 query head。前提是 kernel 能从一个共享 entry 批量取数；否则 top-k 之后的访存碎片化会吃掉收益。
- top-k 在训练设置里固定为 2048，不随序列长度变。
- 「超过预训练成本 10%」是相对比例：原文没有给绝对 FLOPs，也没有说明是否含 rollout 采样。
- 作者观察到，随着 RL 训练预算增加，性能持续提升，且当前预算已超过预训练成本的 10%；原文没有说这个门槛是由该观察直接推导出来的（本笔记对 §1–2 取舍的归纳）。

---

## 核心想法

### 一句话

把「看全部历史」改成「先花很小的代价挑 2048 个，再认真看这 2048 个」。

### 直觉

- 128K 上下文里，真正决定下一个 token 的历史位置是少数；full attention 把 $O(L^{2})$ 花在「全都看一遍」上。
- 挑的工作交给 indexer：$H^{I}$ 个头、ReLU 点积、可跑 FP8。它自身仍是 $O(L^{2})$，但头数少、没有 softmax，实际开销远小于被替换掉的主注意力。
- 被选中的 entry 送进主注意力，主注意力只做 $O(Lk)$；$k=2048$ 在 128K 下只占 1.6%（本笔记复算 `2048/131072`）。
- 这套做法是否成立，取决于「选得准不准」；indexer 不是启发式，它被主注意力的分布监督着训练（见方法）。

### 为什么成立

- **可续训**：DSA 只改注意力的取数范围，参数形状不变，所以能在 V3.1-Terminus 上继续训练，不用重训。
- **可监督**：dense 阶段主注意力看全部历史，可以把它的分数跨头求和后沿序列 L1 归一化，当作 indexer 的目标分布；稀疏阶段只在被选中的集合上算同样的 KL。
- **解耦**：indexer 的输入 detach，梯度只从 KL 损失来；主模型只从语言建模损失来。两套目标分开调 lr（`1e-3` / `7.3e-6`），避免主损失把选路器拉向与检索质量无关的方向。
- **kernel 友好**：MLA 的 MQA 模式让一个 KV entry 服务多个 query head，top-k 选出的 entry 才能被批量取用；这正是选 MQA 而不是 MHA 的原因。

### 与已有做法的区别

- **vs 换一套新注意力**：不改变「内容寻址」的语义，只缩小寻址范围；不必从头预训练，目标是保持原有长上下文质量。
- **vs 继续堆 SFT 数据**：作者观察到 RL 预算增加时性能持续提升；蒸馏只用来给 RL 一个好起点。
- **vs 多阶段 RL**：合成一个 GRPO 阶段，避免阶段性遗忘；四个稳定化手段处理的都是「训练/推理不一致」，不是新的 RL 目标。
- **vs 只靠真实环境**：合成 `<environment, tools, task, verifier>` 四元组，可以批量造「难而可验证」的任务。

### 一个走通的账

- **训练**：2.1B（warm-up）+ 943.7B（稀疏）token；后训练算力超过预训练成本的 10%。
- **服务成本**：128K 下 prefill 约 0.19 对 0.66 美元/百万 token（约 1/3.5），decode 约 0.25 对 2.14–2.16（约 1/8.5）（Figure 3 读数）。
- **数据**：Table 1 四类任务合计 85,267 条（本笔记按表求和），与引言「85,000 complex prompts」一致；general agent 经 pass@100 过滤后是 1,827 个环境 / 4,417 条任务。
- **收益的方向**：decode 省得比 prefill 多，因为 decode 每步都要重读 KV，长上下文下 KV 读取是主成本。

### 代价

- indexer 自身仍是 $O(L^{2})$，只是常数小；序列越长，它的绝对开销也在涨。
- $k$ 固定 2048：128K 下只看到 1.6% 的历史，更长上下文时这个比例继续下降；论文没有给 $k$ 的消融。
- 两套 lr、detach 的计算图、MQA 模式都是实现约束；短 prefill 还要用 masked MHA 模拟 DSA 才有收益。
- RL 的四个手段都依赖推理框架把路由与采样 mask 交回训练框架；换框架要重新对齐。
- 上下文管理是模型侧规则，依赖工具输出放在 `tool` 角色；把工具交互模拟成 user message 的框架吃不到这个收益。

---

## 方法

### 符号表

| 符号 | 含义 | 维度 / 取值 |
| --- | --- | --- |
| $t,s$ | token 位置下标；$s$ 是历史 token 的位置 | — |
| $j$ | indexer 头下标 | $1,\dots,H^{I}$ |
| $I_{t,s}$ | indexer 给「query $t$ 看历史 $s$」打的标量分数 | — |
| $H^{I}$ | indexer 的头数 | — |
| $w^{I}_{t,j}$ | 第 $j$ 个 indexer 头在位置 $t$ 的权重（原文未给定义式；按公式读作加权系数） | — |
| $q^{I}_{t,j},k^{I}_{s}$ | indexer 第 $j$ 头的 query 向量、历史 $s$ 的 key 向量（原文未给投影式；按公式读作点积的两侧） | $\mathbb{R}^{d^{I}}$ |
| $k$ | 主注意力保留的 KV entry 数（top-k） | 2048 |
| $L$ | 序列长度（上下文长度） | 训练 128K |
| $\mathbf{h}_{t},\mathbf{h}_{s}$ | 位置 $t$ / 历史 $s$ 的注意力输入隐藏态 | $\mathbb{R}^{d}$ |
| $d,d_h,d_h^{R},d_c$ | hidden 维度、每头 content 维度、解耦 RoPE 维度、MLA 的 KV latent 维度 | V3 取 7,168 / 128 / 64 / 512（前作，本篇未重述） |
| $d^{I}$ | indexer 每头的 query/key 维度 | — |
| $n_h$ | 主注意力的 query 头数 | — |
| $W^{DKV},W^{UK}_i,W^{UV}_i,W^{KR}$ | MLA 的 KV 下投影、第 $i$ 头的 key 上投影、value 上投影、RoPE key 投影矩阵 | — |
| $\mathbf{k}_{t,i},\mathbf{v}_{t,i}$ | MLA 第 $i$ 头的 key（content + RoPE 拼接）与 value | — |
| $N_s,N_r,K_r$ | MoE 的共享专家数、路由专家数、每 token 激活的路由专家数 | V3 取 1 / 256 / 8 |
| $s_{i,t},e_i$ | MoE 中 token 与专家的 affinity、第 $i$ 个专家的 centroid | — |
| $\mathbf{c}_{s},\mathbf{c}_{t}^{\mathrm{KV}},k_{t}^{R}$ | MLA 的 KV entry（压缩 latent）；位置 $t$ 的 KV latent 与共享 RoPE key（Figure 2 记法） | — |
| $\mathbf{u}_{t}$ | 主注意力的输出 | — |
| $\mathrm{Attn},\mathrm{Top}$-k,$\mathrm{ReLU},\mathrm{Softmax},\min,\mathrm{clip},\log,\mathcal{O}(\cdot)$ | 注意力、取分数最高的 $k$ 个、激活、归一化、取最小、裁剪、对数、复杂度量级 | — |
| $\mathcal{L}^{I}$ | indexer 的 KL 损失（warm-up 与稀疏阶段各一条，共用记号） | — |
| $D_{\mathrm{KL}}$ | KL 散度 | — |
| $p_{t,:},p_{t,\mathcal{S}_{t}}$ | 主注意力分数先跨头求和、再沿序列 L1 归一化得到的目标分布；限制在被选集合上的版本 | $\mathbb{R}^{t}$ |
| $I_{t,:},I_{t,\mathcal{S}_{t}}$ | indexer 对全部历史 / 被选集合的分数 | — |
| $\mathcal{S}_{t}$ | 位置 $t$ 选中的 KV entry 集合 | $\lvert\mathcal{S}_{t}\rvert=k$ |
| $\theta,\mathcal{J}_{\mathrm{GRPO}}(\theta)$ | 策略参数、GRPO 的训练目标 | — |
| $q,P(Q)$ | 训练问题、问题分布 | — |
| $o_{i},o_{i,<t},o_{i,t}$ | 第 $i$ 条回答、其前 $t-1$ 个 token、第 $t$ 个 token | — |
| $G$ | 同一问题的回答数（组大小） | — |
| $\pi_{\theta},\pi_{\mathrm{old}},\pi_{\mathrm{ref}}$ | 当前策略、采样时的旧策略、参考策略 | — |
| $r_{i,t}(\theta)$ | 重要性采样比 | — |
| $\hat{A}_{i,t}$ | 第 $i$ 条回答在第 $t$ 个 token 上的优势 | — |
| $R_{i},\mathbf{R},\mathrm{mean}(\mathbf{R})$ | 第 $i$ 条回答的奖励、一组的奖励向量、组内奖励均值 | — |
| $\varepsilon,\beta$ | PPO 式裁剪范围、KL 惩罚系数 | — |
| $M_{i,t}$ | off-policy 序列 mask（整条序列共享一个 0/1） | $\{0,1\}$ |
| $\delta$ | 判为「过度 off-policy」的 KL 阈值 | — |
| $\lvert o_{i}\rvert$ | 第 $i$ 条回答的 token 数 | — |

表中标「—」的是原文与本笔记都没给出的维度或取值；V3 那一列的数值来自前作，不能当作本篇的设置。

### 前置知识：读懂本节所需的背景

以下机制是方法节直接调用、但本篇没有从头定义的前作内容。标「本笔记补充（前置）」的按前作补齐，不需要另读其他笔记；原文有简述的地方以原文为准。

- **MLA 的 KV 压缩**（MLA 出自 DeepSeek-V2，本篇按 DeepSeek-V3 §2.1 的记法；原文 §2.1 只说「instantiate DSA based on MLA」）。MLA 不缓存每头的 key/value，而是缓存一个 KV latent $\mathbf{c}_t^{KV}=W^{DKV}\mathbf{h}_t$，位置信息放在单独走 RoPE、跨头共享的解耦 key $\mathbf{k}_t^{R}=\mathrm{RoPE}(W^{KR}\mathbf{h}_t)$ 里；第 $i$ 头的 key 是 content 部分与这份共享 RoPE key 的拼接，value 由同一 latent 上投影：

```math
\mathbf{c}_t^{KV}=W^{DKV}\mathbf{h}_t,\qquad
\mathbf{k}_{t,i}=\big[\,W^{UK}_i\mathbf{c}_t^{KV};\ \mathbf{k}_t^{R}\,\big],\qquad
\mathbf{v}_{t,i}=W^{UV}_i\mathbf{c}_t^{KV}.
```

**逐项读法**：$\mathbf{c}_t^{KV}$ 是下投影得到的 KV latent；$\mathbf{k}_{t,i}$ 的 content 部分由 $W^{UK}_i$ 从 latent 上投影、RoPE 部分跨头共享；$\mathbf{v}_{t,i}$ 由 $W^{UV}_i$ 上投影。直觉上 KV cache 从「每层每头各一份」压成「每层一份 latent + 一份 RoPE key」，推理时按头上投影恢复；上式记法与 V3 取值 $d_c=512$、$d_h=128$、$d_h^{R}=64$ 是**本笔记补充（前置）**，本篇未重述。

- **MLA 的 MHA 模式与 MQA 模式**（原文附录 A / Figure 7，p20）：MHA 模式下每个 query 头有独立的 content key/value，注意力按头分别算；MQA 模式下所有 query 头共享同一份 latent 与 RoPE key，value 的上投影画在注意力输出之后。V3.1-Terminus 训练与预填用 MHA、解码用 MQA，两者可互相转换；DSA 直接把选路建在 MQA 模式上（p3）。
- **DeepSeekMoE 的 Top-k 路由**（前作 DeepSeek-V3；原文 §3.1 的 Keep Routing 依赖它）：FFN 由 $N_s$ 个共享专家与 $N_r$ 个路由专家组成，token 用 affinity $s_{i,t}=\mathrm{Sigmoid}(\mathbf{u}_t^{\top}e_i)$ 打分，只激活分数最高的 $K_r$ 个路由专家并在其中归一化 gating，V3 取 $N_s=1$、$N_r=256$、$K_r=8$。直觉：同一个 token 走哪些专家由输入数值决定，训练/推理框架的微小数值差就可能换一批专家。
- **dense 与 token-level 稀疏的成本账**（原文 §2.3）：全注意力对每个 query 与全部 $L$ 个历史算分，主注意力约 $\mathcal{O}(L^{2}n_hd_h)$；每个 query 只看 $k$ 个 entry 后约 $\mathcal{O}(Lkn_hd_h)$。但「选谁」本身仍要对 $L\times L$ 个 pair 打分，indexer 是 $\mathcal{O}(L^{2}H^{I}d^{I})$——省的是主注意力的宽头与 softmax，$L^{2}$ 没有被消掉。原文只写 $O(L^{2})\to O(Lk)$ 与「indexer 仍是 $O(L^{2})$」，按头展开是**本笔记补充（前置）**。
- **GRPO 的老配方**（原文 Eq (5)–(6)；Eq (7) 是下面的无偏 KL 修正，不是老配方）：每个问题用旧策略采 $G$ 条回答，用组内相对奖励作优势、不做 critic，再做 PPO 式裁剪的重要性比更新，并用 KL 惩罚把策略拴在参考策略上。本篇的改动是在这套目标上加 off-policy mask（Eq (8)–(9)）与无偏 KL 估计（Eq (7)）等稳定化手段，不是换 RL 算法。
- **专家蒸馏 + 混合 RL**（原文 §3）：先为每个域用 RL 训一个专家模型，让专家生成该域数据，把多域数据混在一起蒸馏进一个学生；再用一个大 RL 阶段同时优化 reasoning、agent 与 alignment。混合的动机是分阶段 RL 会在切换时遗忘前一个域。

### 数据流

```mermaid
flowchart LR
  A[V3.1-Terminus 128K] --> B[DSA 继续预训练<br/>架构与 V3.2-Exp 相同]
  B --> C[稀疏 base<br/>parity 用 V3.2-Exp 评]
  C --> D[专家蒸馏]
  D --> E[混合 RL]
  E --> F[V3.2]
  E --> G[V3.2-Speciale]
```

原文的对应关系（p3、p5）：V3.2 与 V3.2-Exp 架构完全相同；后训练流水线也与 V3.2-Exp 相同（专家蒸馏 + 混合 RL）；§2.2 的 parity 评测是在 V3.2-Exp 上做的，V3.2 在此基础上继续 RL。

### 1. DSA：把核心注意力从 $O(L^{2})$ 变成 $O(Lk)$

DSA 由两个组件构成：**lightning indexer** 对每个 query token 与每个历史 token 算一个标量分数；**fine-grained token selection** 只把分数最高的 $k$ 个 KV entry 送进主注意力。

**原文 Eq (1)–(2)（p3）**

```math
I_{t,s}=\sum_{j=1}^{H^{I}} w^{I}_{t,j}\cdot \mathrm{ReLU}\left(\mathbf{q}^{I}_{t,j}\cdot \mathbf{k}^{I}_{s}\right),
\qquad
\mathbf{u}_{t}=\mathrm{Attn}\left(\mathbf{h}_{t},\left\{\mathbf{c}_{s}\mid I_{t,s}\in \mathrm{Top}\text{-}k(I_{t,:})\right\}\right).
```

**逐项读法**：$I_{t,s}$ 是位置 $t$ 的 query 给历史 $s$ 打的分，由 $H^{I}$ 个头的 ReLU 点积按 $w^{I}_{t,j}$ 加权求和。原文的维度是 $\mathbf{h}_t,\mathbf{h}_s\in\mathbb{R}^{d}$、$\mathbf{q}^{I}_{t,j},\mathbf{k}^{I}_{s}\in\mathbb{R}^{d^{I}}$、$w^{I}_{t,j}\in\mathbb{R}$，且三者分别由 $\mathbf{h}_t$、$\mathbf{h}_s$ 导出，但**原文没有给投影式**。用 ReLU 而不是 softmax 是为了吞吐：分数只用来排序、不需要归一化；indexer 头少、可跑 FP8，所以它自身虽然仍是 $O(L^{2})$，实际计算远小于被替换掉的主注意力。第二式里 $\mathbf{h}_{t}$ 是当前隐藏态，$\mathbf{c}_{s}$ 是 MLA 的 KV entry，$\mathrm{Attn}$ 只在 $I_{t,s}$ 落在 top-$k$ 集合里的 entry 上计算，输出 $\mathbf{u}_{t}$。

**MLA 下的实例化（§2.1，p3）**：DSA 建在 MLA 的 MQA 模式上——每个 latent vector（MLA 的 KV entry，即 Figure 2 里的 $[\mathbf{c}_{t}^{\mathrm{KV}};\mathbf{k}_{t}^{R}]$）被该 query token 的所有 query head 共享。原文给的理由是 kernel 层要求一个 KV entry 服务多个 query；本笔记的理解是：只有索引在头间共享，top-k 选出的 entry 才能取一次、复用给所有头，否则每个头各取一批、访存碎片化，稀疏化省下的算力会被 gather 吃掉。附录 A 的 Figure 7（p20）说明 V3.1-Terminus 在训练/预填时用 MHA 模式、解码时用 MQA 模式，两者可以互相转换；V3.2 则直接把 DSA 放在 MQA 模式上。

![Figure 2：DSA 在 MLA 下的注意力结构](assets/fig2-dsa-arch.png)

*Figure 2（原文 p4）：输入隐藏态同时进入主注意力的 Q/KV 与 lightning indexer；indexer 打分后由 Top-k Selector 选出 $[c_{t}^{\mathrm{KV}}; k_{t}^{R}]$ 对，送入 Multi-Query Attention。绿色部分为 DSA 的选路。*

### 2. 两阶段训练（§2.1.1，p3–p4）

| 阶段 | 训练什么 | 数据量 | 关键超参 |
| --- | --- | --- | --- |
| dense warm-up | 冻结主模型，只训 indexer；保持 dense attention | 1000 步 × 16 条 × 128K ≈ 2.1B token | lr `1e-3` |
| sparse training | 放开全模型 + indexer；启用 top-k=2048 | 15000 步 × 480 条 × 128K ≈ 943.7B token | lr `7.3e-6` |

两个阶段的数据分布都与 V3.1-Terminus 的 128K 长上下文扩展数据完全对齐（p3）。

**原文 Eq (3)–(4)（p4）**

```math
\mathcal{L}^{I}=\sum_{t} D_{\mathrm{KL}}\left(p_{t,:}\,\|\,\mathrm{Softmax}(I_{t,:})\right),
\qquad
\mathcal{L}^{I}=\sum_{t} D_{\mathrm{KL}}\left(p_{t,\mathcal{S}_{t}}\,\|\,\mathrm{Softmax}(I_{t,\mathcal{S}_{t}})\right).
```

**逐项读法**：$p_{t,:}\in\mathbb{R}^{t}$ 是主注意力的目标分布，构造方式是先把主注意力在所有头上的分数**跨头求和**，再沿序列维做 L1 归一化；$\mathrm{Softmax}(I_{t,:})$ 是 indexer 的预测分布，KL 让后者逼近前者，对 $t$ 求和——这是 warm-up 阶段（左式）。warm-up 时主模型冻结，所以目标分布固定，indexer 学的是模仿 dense 注意力的选路偏好。稀疏阶段（右式）只在被选集合 $\mathcal{S}_{t}$ 上算同一条 KL：$\mathcal{S}_{t}=\{s\mid I_{t,s}\in\mathrm{Top}\text{-}k(I_{t,:})\}$，$p_{t,\mathcal{S}_{t}}$ 与 $I_{t,\mathcal{S}_{t}}$ 都是限制到该集合后的版本。两式共用 $\mathcal{L}^{I}$ 这个记号，读的时候按阶段区分。

**梯度解耦**：原文明确 detach indexer 的输入——训练信号只来自 $\mathcal{L}^{I}$，主模型只按语言建模损失优化。所以 indexer 学的是「哪里该看」，主模型学的是「看到之后怎么算」，两套 lr 也分开。代价是 indexer 无法从语言建模损失里获得「选错导致输出变差」的直接反馈，只能靠模仿主注意力的分布间接对齐。

### 3. 后训练：专家蒸馏 + 混合 RL（§3，p5–p6）

**专家蒸馏**：每个域先训练一个专家（都从同一个 V3.2 base checkpoint 微调），覆盖数学、编程、通用逻辑、通用 agent、agentic coding、agentic search 六个域，另加写作与通用问答，并支持 thinking / non-thinking 两种模式；thinking 的长 CoT 与 non-thinking 的直接回答由不同模型生成数据。蒸馏后的模型略低于专家，后续 RL 把差距抹平。

**混合 RL**：不再分「reasoning RL → agent RL → alignment RL」多阶段，而是合成一个 GRPO 阶段，避免多阶段带来的灾难性遗忘。奖励由三部分组成：规则化的结果奖励、长度惩罚、语言一致性奖励；通用任务用生成式奖励模型，每个 prompt 有自己的 rubric。

**原文 Eq (8)：带 mask 的 GRPO 目标（p8）**

```math
\mathcal{J}_{\mathrm{GRPO}}(\theta)=\mathbb{E}_{q\sim P(Q),\,\{o_i\}_{i=1}^{G}\sim\pi_{\mathrm{old}}(\cdot\mid q)}\left[\frac{1}{G}\sum_{i=1}^{G}\frac{1}{|o_i|}\sum_{t=1}^{|o_i|}\min\left(r_{i,t}(\theta)\hat{A}_{i,t},\ \mathrm{clip}\left(r_{i,t}(\theta),1-\varepsilon,1+\varepsilon\right)\hat{A}_{i,t}\right)M_{i,t}-\beta D_{\mathrm{KL}}\left(\pi_\theta(o_{i,t})\,\|\,\pi_{\mathrm{ref}}(o_{i,t})\right)\right],
```

**逐项读法**：$q$ 从问题分布 $P(Q)$ 采样，对每个问题用旧策略 $\pi_{\mathrm{old}}$ 采 $G$ 条回答 $\{o_{i}\}$；每条回答按 token 数 $\lvert o_{i}\rvert$ 取平均，再对 $G$ 条取平均。$r_{i,t}(\theta)$ 是当前策略与旧策略在 token $o_{i,t}$ 上的概率比；$\hat{A}_{i,t}$ 是优势；$\min$ 与 $\mathrm{clip}$ 是 PPO 式的保守更新，$\varepsilon$ 控制裁剪宽度。$M_{i,t}$ 是下文的 off-policy 序列 mask，乘在整个 `min(...)` 上，KL 项不带 mask；$\beta$ 是 KL 惩罚系数，以参考策略 $\pi_{\mathrm{ref}}$ 为锚。原文 Eq (5) 是同一目标的**无 mask 版本**（p7），两式除 $M_{i,t}$ 外逐字相同——所以 Eq (8) 相对 Eq (5) 只是加 mask；本篇的稳定化还包括 Eq (7) 的 KL 估计器修正等（见下一节），但都不是换 RL 算法。

```math
r_{i,t}(\theta)=\frac{\pi_\theta(o_{i,t}\mid q,o_{i,<t})}{\pi_{\mathrm{old}}(o_{i,t}\mid q,o_{i,<t})},
\qquad
\hat{A}_{i,t}=R_i-\mathrm{mean}(\mathbf{R}).
```

**逐项读法**（原文 Eq (6)，p7）：分母是采样时旧策略给该 token 的概率，分子是当前策略的概率；比值偏离 1 越多，说明这一步更新越 off-policy。奖励由一组 reward model 给每条回答打一个结果奖励 $R_{i}$，得到 $\mathbf{R}=\{R_{1},\dots,R_{G}\}$。优势 $\hat{A}_{i,t}=R_{i}-\mathrm{mean}(\mathbf{R})$——**只减组内均值，不除以组内标准差**，且对同一条回答的所有 token 相同（token 级优势来自序列级奖励）。原文正文用了 "normalizing the outcome reward within each group" 的说法，但给出的式子只是减均值；与一些除以 std 的 GRPO 实现不同，读代码时要对齐。

### 4. 四个稳定化手段（§3.1，p7–p8）

它们针对的都是同一类问题的不同来源：rollout 的采样策略与训练时的策略不是同一个分布。按原文顺序：

1. **Unbiased KL estimate**（原文 Eq (7)，p7）：样本由旧策略 $\pi_{\mathrm{old}}$ 采出，而 KL 用的是当前策略 $\pi_\theta$，所以逐 token 的 K3 估计器在这批样本上的期望不等于 $\pi_\theta$ 对 $\pi_{\mathrm{ref}}$ 的 KL。把每个 token 的贡献乘上重要性权重 $\pi_\theta/\pi_{\mathrm{old}}$，梯度就重新无偏。

```math
D_{\mathrm{KL}}\left(\pi_\theta(o_{i,t})\,\|\,\pi_{\mathrm{ref}}(o_{i,t})\right)=\frac{\pi_\theta(o_{i,t}\mid q,o_{i,<t})}{\pi_{\mathrm{old}}(o_{i,t}\mid q,o_{i,<t})}\left(\frac{\pi_{\mathrm{ref}}(o_{i,t}\mid q,o_{i,<t})}{\pi_\theta(o_{i,t}\mid q,o_{i,<t})}-\log\frac{\pi_{\mathrm{ref}}(o_{i,t}\mid q,o_{i,<t})}{\pi_\theta(o_{i,t}\mid q,o_{i,<t})}-1\right).
```

   **逐项读法**：括号内是 K3 估计器，记 $u=\pi_{\mathrm{ref}}/\pi_{\theta}$，它就是 $u-\log u-1$，在 $u=1$ 处取 0、且对 $u>0$ 非负。注意内外两层的方向相反：**外层是 $\pi_\theta/\pi_{\mathrm{old}}$（把「按旧策略采样」的期望换回当前策略），内层是 $\pi_{\mathrm{ref}}/\pi_\theta$（KL 的定义方向）**，读的时候别把两个比写反。原文指出的失效模式是 $\pi_\theta\ll\pi_{\mathrm{ref}}$：此时原 K3 给这些 token 无界大的权重，噪声梯度累积会拉低后续样本质量。代价是方差——外层权重很大时单样本影响被放大。原文还提到不同域适合不同 KL 强度，数学等域可以弱 KL 甚至不用（p7）。

2. **Off-policy sequence masking**（原文 Eq (9)，p8）：把负优势、且旧/新策略漂移超过阈值 $\delta$ 的序列整条 mask 掉；正优势样本不 mask。直觉是「从自己的错误里学」最有效，但高度 off-policy 的负样本会误导优化。

```math
M_{i,t}=\begin{cases}0, & \hat{A}_{i,t}<0\ \text{and}\ \frac{1}{|o_i|}\sum_{t=1}^{|o_i|}\log\frac{\pi_{\mathrm{old}}(o_{i,t}\mid q,o_{i,<t})}{\pi_\theta(o_{i,t}\mid q,o_{i,<t})}>\delta,\\ 1, & \text{otherwise}.\end{cases}
```

   **逐项读法**：条件里的求和是对整条回答的逐 token log 概率比取平均，衡量这条序列整体有多 off-policy；只有「优势为负」且「漂移超过 $\delta$」时才置 0。虽然记号写成逐 token 的 $M_{i,t}$，条件里没有任何 $t$ 的依赖，所以**整条序列共享一个 0/1**，是按序列算的。原文特别说明这里的 $\pi_{\mathrm{old}}$ 是推理框架直接返回的采样概率，因此这个 KL 同时涵盖两种 off-policy 来源：一次 rollout 拆成多个 mini-batch 做多步更新造成的陈旧，以及训练/推理框架实现差异。

3. **Keep routing**：MoE 在推理框架与训练框架中的专家路由可能不一致，即使输入相同；路由一变，被激活的参数子空间就跳变。把采样时的路由路径保留下来、训练时强制走同一路径，保证优化的是同一组专家参数。该做法自 DeepSeek-V3-0324 起进入 RL 流水线（p8）。
4. **Keep sampling mask**：top-p / top-k 截断会让 $\pi_{\mathrm{old}}$ 与 $\pi_\theta$ 的动作空间不一致，违反重要性采样假设。保留采样时的截断 mask 并在训练时套用，使两个策略共享同一动作子空间；原文说 top-p + keep sampling mask 能保住语言一致性。注意它保的是「哪些 token 可选」，与第 2 条的「整条序列要不要」是两级 mask。

**V3.2 与 V3.2-Speciale**：V3.2 用 reasoning + agent + alignment 的蒸馏数据做数千步 RL；Speciale 是实验变体，只用 reasoning 数据、降低长度惩罚，并加入 DeepSeekMath-V2 的数据与奖励来加强数学证明。

### 5. 把 thinking 放进 tool-use（§3.2，p9–p11）

**上下文管理（§3.2.1，p9）**：R1 的做法是「第二轮消息到达就丢掉 reasoning」；在工具调用里，这会逼模型每次拿到工具输出都重新想一遍问题，token 浪费很大。V3.2 的规则是（原文 Figure 4）：

- 只有**新的 user message** 出现时才丢弃历史 reasoning；
- 如果只是追加工具消息（工具输出），reasoning 全程保留；
- reasoning 被丢弃时，工具调用及其结果仍保留在上下文里。

工程含义很直接：多轮工具调用不需要每轮重算问题；但它依赖框架把工具输出放在 `tool` 角色里。Roo Code、Terminus 这类把工具交互模拟成 user message 的框架吃不到这个收益，原文因此建议这类架构直接用 non-thinking 模型。

**冷启动（§3.2.2，p9–p10）**：手上有两类数据——非 agent 的 reasoning 数据（用 `<think/>` 标注推理段）与不带 reasoning 的 agent 数据（带 tool-call 格式）。不改数据内容，只换 system prompt（附录 B 的 Table 8）：要求模型在 `<think/>` 里多次调用工具、单条轨迹最多 20 次代码执行，且最终答案里不再调工具。这样模型偶尔能生成「thinking 中调用工具」的轨迹；原文说这种模式还不稳健，但足以作为 RL 的起点。

**大规模 agent 任务（§3.2.3）**：Table 1 四类任务合计 85,267 条。Code agent 从 GitHub 挖 issue-PR 对，要求「打 gold patch 后 F2P>0 且 P2F=0」才算环境构建成功；search agent 用「标准答案正确、且所有候选都可验证为错」筛样本；general agent 由自动环境合成 agent 依次生成数据库与工具、任务、solution 与 verifier，RL 时只保留 pass@100 非零的实例，最终 1,827 个环境 / 4,417 条任务；code interpreter 用 Jupyter Notebook，覆盖数学、逻辑、数据科学。

### 6. 与已有方法的结构差异

- **vs full attention**：不改注意力的语义（仍是内容寻址），只把每个 query 的可见历史从全部压到 top-$k$；省的是主注意力的 $O(L^{2})$，代价是多一个 $O(L^{2})$ 的轻量 indexer。
- **vs 从头训练稀疏注意力模型**：参数形状不变，可以从 V3.1-Terminus 续训，2.1B + 943.7B token 就完成切换。

### 延伸阅读

以下是可选背景，不是读懂本节的前提：

- **MLA 与 DeepSeekMoE 的完整定义**：[DeepSeek-V3 笔记](../2412.19437-v2-deepseek-v3/note.md)。本节的前置知识已经覆盖读本篇所需的部分，想追投影式与配置细节再看这篇。
- **同族后续**：[DeepSeek-V4.1-Flash 笔记](../deepseek-v4.1-flash/note.md)。它接在 DSA 之后压 KV 存储；本篇的 DSA 只改「每个 query 看多少 entry」，不改变 KV 的存储量。
- **DSA 的开源实现**：原文脚注 2（p3）指向 `DeepSeek-V3.2-Exp` 的 inference 目录，indexer 与 top-k 选择的具体 kernel 细节在那里，本篇正文没有展开。

---

## 主要结果

**设置（§4.1）**：温度 1.0、上下文 128K；tool-use 基准用标准 function call 格式、模型处于 thinking 模式；数学类统一要求把最终答案放进 $\boxed{}$；MCP-Universe 与 MCP-Mark 在内部环境评测。Table 2 的开源对比只选支持 thinking in tool use 的模型。

| 基准 | V3.2 | 备注 |
| --- | ---: | --- |
| GPQA Diamond | 82.4 | 开源最高是 Kimi-K2-Thinking 84.5 |
| AIME 2025 | 93.1 | Kimi 94.5 |
| IMOAnswerBench | 78.3 | Kimi 78.6 |
| HLE（search） | 40.8 | Kimi 44.9 |
| Terminal Bench 2.0 | 46.4 | Claude Code 框架；对 Kimi +10.7 |
| SWE Verified | 73.1 | 内部框架主分 |
| MCP-Mark | 38.0 | 内部环境；对 Kimi +17.6 |
| MCP-Universe | 45.9 | GPT-5 47.9 |
| BrowseComp | 51.4（67.6*） | GPT-5 54.9（不带 `*`） |
| τ2-Bench | 80.3 | 三个分类的平均 |

*`*` 表示带上下文管理；差额为本笔记按 Table 2 复算。*

1. **开源内 15/19 最高，但不是全部**：19 个基准中 15 个是开源模型最高（本笔记按表复算）；落后的四个是 GPQA、AIME 2025、IMOAnswerBench 与 search 版 HLE，全部输给 Kimi-K2-Thinking。所以「推向前沿」成立，但不能写成「开源全面第一」。
2. **Agentic 的进步是真实的，但不是全面领先**：对 Kimi 的 Terminal +10.7、SWE Multilingual +9.1、MCP-Mark +17.6；但 MCP-Universe 对 GPT-5 仍是 45.9 对 47.9，BrowseComp 同口径 51.4 对 54.9（67.6 是加了上下文管理后的分数）。Terminal 的 46.4 用 Claude Code 框架取得，与 Terminus 下的数字不是同一 scaffold。
3. **Speciale 用更多 token 换分数**：8 项推理/代码基准对 GPT-5-High 七胜一平（GPQA 85.7 平），对 Gemini-3.0-Pro 4 胜 4 负——数学四项更高，GPQA 低 6.2、HLE 低 7.1。竞赛成绩（IMO 35/42、CMO 102/126、IOI 492/600、ICPC 10/12）不是单次生成：附录 D 说明 IOI 每题采样 500 个候选、过滤后取 50 个「thinking 最长」的提交，IMO/CMO 用 generate-verify-refine 循环。
4. **token 效率是双向的**：V3.2-Thinking 在 7 个可比基准上比 Kimi-K2-Thinking 省（7k–27k 对 12k–37k），但 Speciale 比 Gemini 费（HLE 35k 对 15k）。
5. **上下文管理值得单独部署**：BrowseComp 不做管理 51.4，做之后 67.6；Discard-all 的 67.6 与并行扩展可比，但步数少得多（Figure 6）。只在合成 general agent 数据上做 RL，在 9 个 agent 面板上整体高于 SFT 与 V3.2-Exp（non-thinking 模式）；这组消融不能直接外推到 thinking。

![Figure 6：不同测试时算力扩展策略](assets/fig6-context-mgmt.png)

*Figure 6（原文 p17）：BrowseComp 上四种策略的准确率—真实步数曲线；Summary 的散点 60.2 约在 364 步，Discard-all 到 67.6 且步数明显少于并行采样。*

---

## 边界与局限

**作者明确承认的（§5）**：

- 世界知识广度仍落后于领先闭源模型，原因是总训练 FLOPs 更少；计划靠扩大预训练算力解决。
- Token 效率与复杂任务仍是短板：V3.2 需要更长的生成轨迹才能匹配 Gemini-3.0-Pro 的质量；§4.2 说 Speciale 的 token 效率显著低于 Gemini，并用更严格的 token 约束缓解部署成本；复杂任务也仍不如前沿模型。

**读者根据证据提出的**：

- **DSA 的质量保持与自身消融都缺**：§2.2 的 parity evaluation 只有定性描述与零散数字（AA-LCR 高 4 分、Fiction.liveBench 一致更好），没有与 V3.1-Terminus 的逐项对比；$k=2048$、indexer 头数、FP8、warm-up 数据量都没扫，四个 RL 稳定化手段也没有去掉任一项的对比曲线或方差。
- **规模与评测细节缺失**：没有参数量、层数、专家数、预训练 token 数；Table 5 只在 50 条 general 任务上测 pass@K，Figure 5 未披露各面板样本量，两者都没有置信区间。
- **安全与复现条件缺位**：没有有害内容、越狱、agent 权限滥用的评测；搜索 API 只说 "standard commercial search API"，检索质量无法对齐。

---

## 与其他工作的关系

- **DeepSeek-V3（00042，[笔记](../2412.19437-v2-deepseek-v3/note.md)）**：MLA 与 DeepSeekMoE 的来源；DSA 建在 MLA 的 MQA 模式上，先读 V3 的 KV 压缩更容易理解「为什么稀疏选择要求 KV entry 共享」。
- **DeepSeek-V4.1-Flash（00191）**：同族后续工作；V4.1 的 CSA2 与 FP4 主 KV 是在 DSA 之后再压 KV 存储，两篇连起来是「先稀疏计算（V3.2）→ 再压 KV 存储（V4/V4.1）」。
- **DeepSeek-R1（00045 / 00095）**：thinking 能力与冷启动方法的基础；本文的 thinking 标签与 R1 的 reasoning 数据格式一脉相承。
- **DeepSeekMath-V2（00136）**：Speciale 的数学证明数据与奖励直接取自这篇。
- **Super-agent 设计探索（00221 / 00222）**：与本文「模型侧 tool-use 上下文管理」是同一问题的两个层面（模型规则 vs harness 设计），可对照阅读，两篇没有直接引用关系。
