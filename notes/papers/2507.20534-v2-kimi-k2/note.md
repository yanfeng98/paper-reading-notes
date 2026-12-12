# Kimi K2: Open Agentic Intelligence

## 来源信息

| 项 | 内容 |
| --- | --- |
| 标题 | Kimi K2: Open Agentic Intelligence（Technical Report of Kimi K2） |
| 作者 | Kimi Team（199 位作者） |
| 机构 | Moonshot AI（Kimi Team） |
| 来源 | [arXiv:2507.20534v2](https://arxiv.org/abs/2507.20534v2)（2026-02-03） |
| 许可 | CC BY-NC-ND 4.0 |
| 版本 | 本笔记基于 v2（32 页）；v1 与 v2 差异见 `audit.md` |
| 阅读日期 | 2026-11-07 |

---

## 核心结论

一句话：**K2 把「超稀疏 MoE + MLA + 64 个注意力头」推到 1.04T 总参数 / 32.6B 激活，用 MuonClip（Muon + 逐头 QK-Clip）在 15.5T token 上做到零 loss spike；再用「大规模合成工具调用轨迹 + 可验证奖励与自我批评 rubric 的 RL」把非思考模式下的 agentic 能力推到开源模型前列。**

- **解决什么问题**：Muon 在大规模训练时注意力 logit 会爆炸，而 QK-Norm 要求推理时物化 K，偏偏不适用于 MLA；同时高质量 agentic 轨迹在自然数据里又稀疏又昂贵。
- **核心想法**：不改前向，只在优化器更新后按头缩放 Q/K 投影，把最大 logit 压到阈值 $\tau$；agentic 数据则用「合成工具 / agent / 任务 + 真实 sandbox 校正」造出来，再叠加 RL。
- **怎么做到**：384 个路由专家、每 token 激活 8 个（外接 1 个共享专家），64 头 MLA；15.5T token 的 WSD 预训练 + 128k YaRN；SFT 后用 K1.5 的平方误差 RL 目标，加 budget control、PTX 辅助 loss 与 temperature decay。
- **关键结果**：SWE-bench Verified 65.8（多次尝试 71.6）、SWE-bench Multilingual 47.3、Tau2-Bench 66.1（micro）、ACEBench 76.5、LiveCodeBench v6 53.7、AIME 2025 49.5、GPQA-Diamond 75.1；LMSYS Arena 2025-07-17 快照为开源第 1、总榜第 5。
- **定位与边界**：「开源 SOTA」要按 Table 3 逐项拆：ACEBench、Tau2 micro、Aider-Polyglot、MMLU-Pro、Arena-Hard 的 hard prompt、MRCR 都有更强的对照；QK-Clip 的「不伤质量」目前只有小规模 loss 曲线支撑。

---

## 问题

论文的出发点不是「再做一个更大的 MoE」，而是三个约束同时收紧。

**一、高质量人类数据有限。** 预训练的边际收益取决于每个 token 能提供多少学习信号（token efficiency）。K2 的选择是用 Muon 替代 AdamW——Moonlight 的结果显示同算力下 Muon 更好——再用数据重述把高质量 token 的效用榨干。

**二、Muon 在大规模下会炸注意力 logit。** 论文在 9B 激活 / 53B 总参的 MoE 上用 vanilla Muon，最大 logit 很快超过 1000；原文说这个量级通常会导致训练不稳定，包括显著的 loss spike 甚至偶发发散，但没有说这次 9B/53B 运行实际出现了 spike 或发散。已有的 logit soft-cap 是在点积之后才截断，数值问题已经发生；QK-Norm 又要求推理时能物化 K，而 MLA 恰恰不物化 K。

**三、agentic 能力在自然数据里稀疏且昂贵。** 多步推理、长程规划、工具调用很难从网页文本里直接学到；真实环境又受成本、隐私、可访问性限制。K2 的解法是「合成工具、agent、任务、轨迹」+「真实 sandbox 校正」，再叠加 RL。

在架构层面，DeepSeek-V3 的 256 专家 / 128 头也不是显然的最优解：在总参数放大时，应该继续加专家还是加头，需要 scaling law 来回答，而不是照抄上一代配置。

在评测层面，K2 要证明的是「非思考模式」下的能力：所有模型都在 non-thinking 配置下比较，避免 test-time compute 带来的额外增益，也避免把「会多想几步」误当成模型本身更强。

对照也按这个口径选：开源侧是 DeepSeek-V3-0324 与 Qwen3-235B-A22B（no-thinking），闭源侧是 Claude Sonnet 4、Claude Opus 4、GPT-4.1 与 Gemini 2.5 Flash Preview（2025-05-20）。

因此论文的分数只与这些非思考基线比较，不与开了 test-time compute 的推理模型混在一起。

这些问题把论文的工作拆成四块：MuonClip、agentic 数据合成管线、可验证奖励 + 自我批评 rubric 的 RL 框架，以及一套面向 1T 模型的训练/RL 基础设施。

---

## 核心想法

### 一句话

不换掉 MoE/MLA 这套骨架，而是把「规模放大时最先失控的三个环节」——注意力数值、专家/头数取舍、agentic 数据——分别换成可工程化的机制。

### 直觉：把控制信号从计算图里拿出来

Muon 的更新矩阵接近满秩，权重奇异值容易一起长大；注意力 logit 是 $W_qW_k^\top$ 的双线性量，奇异值一涨就被平方放大，很快从几百冲到上千。softmax 一饱和，梯度就坏，接着是 loss spike 甚至发散。

已有的两种办法都卡在「前向」里：logit soft-cap 在点积之后才截断，数值问题已经发生；QK-Norm 要归一化 K，可 MLA 推理时只保留压缩 latent，K 根本不物化。

QK-Clip 换了个位置：它不改当前 step 的前向，而是在优化器更新完权重之后，用「这个 batch 里每个头的最大 logit」当反馈，把 Q/K 投影乘一个小因子。因为 logit 对 $W_q$、$W_k$ 是双线性的，Q、K 各乘 $\sqrt{\gamma}$ 就能让点积乘 $\gamma$（K2 的逐头版把 $\gamma$ 换成 $\gamma_h$，MLA 还要拆成三分量分别缩，见方法节），下一步的最大 logit 就被拉回阈值 $\tau$。代价是它只对下一步生效——当前 step 已经发生的 logit 不会被救回来。

### 为什么按头、按 MLA 分量裁

论文先写「所有头一起裁」，随后观察到只有一小部分头会爆炸，于是改成逐头因子 $\gamma_h=\min(1,\tau/S_\max^h)$。这一步对普通 MHA 很直接；MLA 不行，因为 MLA 的 K 由头相关的压缩分量与跨头共享的 RoPE 分量拼成。

K2 的做法是只裁「非共享」的部分：$q_C$、$k_C$ 各乘 $\sqrt{\gamma_h}$，$q_R$ 乘 $\gamma_h$，共享的 $k_R$ 不动。直觉很直白——$k_R$ 是所有头共用的，动它等于用一个头的爆炸信号改所有头的表示；只缩 $q_R$ 同样能把 $q_R\cdot k_R$ 压下来。

### 架构：两个反直觉取舍

**专家数从 256 增到 384。** 在固定激活参数（即固定 FLOPs）下，增加总专家数会同时降低训练与验证 loss。以验证 loss 1.5 为目标，稀疏度 48 相对 8/16/32 分别省 1.69×/1.39×/1.15× FLOPs。K2 因此选 384 个路由专家、每 token 激活 8 个；按 DeepSeek-V3 的表格惯例再加 1 个共享专家，实际参与计算的是 8 路由 + 1 共享 = 9 个（原文没有明说「9」，这是按惯例的解读）。

**注意力头从 128 减到 64。** 在等 token 条件下，头数翻倍只带来 0.5%–1.2% 的验证 loss 改善；但在固定 384 专家、128k 序列的例子中，头数从 64 增到 128 会让推理 FLOPs 增加 83%。长上下文下这笔账不划算。

两个取舍都不是拍脑袋：它们各自有一条 scaling law 曲线支撑；反过来，K2 报告没有给 MLA 的压缩维度、head dim、RoPE 维度与 tokenizer，这些是复现时最缺的形状信息。

### 数据：重述、合成、RL 三件事

**重述**解决「高质量知识只训一遍不够、多训几遍又过拟合」。做法是让模型在不同风格/视角下重写原文，长文档切块、带上下文重写，再做保真度校验。SimpleQA 上，原文重复 10 遍是 23.76；先重述一次再重复 10 遍是 27.39；重述 10 次、只训 1 遍是 28.94。论文没有说明三种设置的 token 预算是否对齐，所以不能把这组对比直接当成等算力实验。

**agentic 数据**解决「真实工具调用轨迹太贵」。管线分三段：先造工具（3,000+ 个真实 MCP 工具、20,000+ 个合成工具），再给数千个 agent 配任务与 rubric，最后用 user simulator、tool simulator 与 judge 生成并过滤轨迹；编码任务接真实 sandbox，用测试通过率做 rejection sampling。规模是「数万条」高质量示例，不是百万级。

**RL** 沿用 K1.5 的平方误差目标：每个问题采样 K 条回答，把「去基线的奖励」当目标、把「策略比率」当步子，最小化两者差的平方。它不是 PPO 的 clipped surrogate，也不是 GRPO 的组相对形式。K2 在规模上再加三个稳定器：per-sample token budget、PTX 辅助 loss、temperature decay。

### 一个走通的账

MuonClip 的证据是 Figure 2：vanilla Muon 在 9B 激活 / 53B 总参的中等规模实验里，最大 logit 一路涨到约 1,220；K2 用 $\tau=100$ 的 MuonClip，logit 很快顶到 100，维持到约 6.5 万–6.8 万步后自行下降，8.6 万–9 万步后稳定在 30–35。

触发比例也说明它只在前期干活：前 70,000 步只有 12.7% 的头至少触发过一次 QK-Clip；70,000 步之后所有头都低于阈值，QK-Clip 不再生效。论文的说法是「transiently active」，稳定后「deactivated and has no effect at all」。

---

## 方法

### 符号表

| 符号 | 含义 | 维度 / 取值 |
| --- | --- | --- |
| $h$ | 注意力头下标 | K2 共 64 头 |
| $d$ | 每个头的打分缩放维度 | 原文未定义；DeepSeek-V3 的分母是 $\sqrt{d_h+d_h^R}$ |
| $\mathcal{B}$ | 一个 batch 的样本集合 | 原文未给大小 |
| $\mathbf{X}$ | batch 中的一个样本 | — |
| $i,j$ | token 位置下标 | — |
| $\mathbf{Q}_i^h,\mathbf{K}_j^h$ | 第 $h$ 头在位置 $i$/$j$ 的 query / key 向量 | 原文未给维度 |
| $S_\max^h$ | 第 $h$ 头在一个 batch 内的最大注意力打分 | 标量 |
| $S_\max$ | 全头最大打分，naive（全头一起裁）版本用它 | $S_\max=\max_h S_\max^h$ |
| $\tau$ | QK-Clip 的阈值 | K2 取 100 |
| $\alpha$ | Q/K 缩放分配指数 | 0.5（原文说「typically」） |
| $\gamma$ | 全头共用的缩放因子 | $(0,1]$ |
| $\gamma_h$ | 第 $h$ 头的缩放因子 | $(0,1]$ |
| $\mathbf{W}_q^h,\mathbf{W}_k^h$ | 第 $h$ 头的 Q / K 投影权重 | 原文未给形状 |
| $\mathbf{W}_t$ | 第 $t$ 步（及上一步 $\mathbf{W}_{t-1}$）的权重 | 与梯度同形 |
| $\mathbf{M}_t$ | 第 $t$ 步的动量 | 与权重同形 |
| $\mathbf{G}_t$ | 第 $t$ 步的梯度 | 与权重同形 |
| $\mu$ | momentum 系数 | 前作取 0.95；K2 未给 |
| $\mathbf{O}_t$ | 正交化后的更新 | 与权重同形 |
| $n,m$ | 被更新权重矩阵的两个维度 | 原文未定义；按上下文理解为行数、列数 |
| $\mathrm{NewtonSchulz}(\cdot)$ | Newton–Schulz 正交化 | — |
| $T$ | Newton–Schulz 迭代步数 | 前作取 5；K2 未给 |
| $a,b,c$ | Newton–Schulz 五次多项式系数 | 前作取 3.4445 / −4.7750 / 2.0315；K2 未给 |
| $\eta$ | 学习率 | 预训练 $2\times10^{-4}\to2\times10^{-5}$，退火 $2\times10^{-5}\to7\times10^{-6}$ |
| $\lambda$ | weight decay | 0.1 |
| $q_C,k_C,q_R,k_R$ | MLA 中逐头的压缩 Q/K 分量与 RoPE Q/K 分量（$k_R$ 无头下标、全头共享） | 原文未给维度 |
| $\mathbf{W}_{qc},\mathbf{W}_{kc},\mathbf{W}_{qr},\mathbf{W}_{kr}$ | 产生上述四个分量的投影权重（Algorithm 1 的记号） | 原文未给形状 |
| $d_h,d_c,d_h^R$ | MLA 的每头维度、KV 压缩秩、RoPE 维度（DeepSeek-V3 记号） | K2 未给数值 |
| $\mathbf{c}_t^{KV},\mathbf{c}_t^Q$ | MLA 每层的 KV / Q 压缩 latent | 原文未给维度 |
| $x$ | RL 中的问题 | — |
| $L_{\mathrm{RL}}(\theta)$ | RL 目标函数 | 标量 |
| $\mathcal{D}$ | 问题分布 | — |
| $K$ | 每题采样回答数 | 原文未给数值 |
| $y_i$ | 第 $i$ 条回答 | — |
| $r(x,y_i)$ | 回答的奖励 | 标量 |
| $\bar r(x)$ | $K$ 条回答的平均奖励 | 标量 |
| $\tau$（RL） | 平方误差目标的正则系数 | 原文只写 $\tau>0$；与 QK-Clip 的阈值同名但含义不同 |
| $\theta$ | 策略参数 | — |
| $\mathbb{E}$ | 对问题分布（及旧策略采样）的期望 | — |
| $\pi_\theta,\pi_{\mathrm{old}}$ | 当前策略、采样时的旧策略 | — |
| $\rho$ | 重要性比率 $\pi_\theta/\pi_{\mathrm{old}}$（PPO/GRPO 用） | — |
| $A$ | 优势：PPO 由价值网络估计，GRPO 用组内标准化奖励 $\hat A_i$ | — |
| $\mathrm{std}(\cdot)$ | 组内标准差（GRPO 用它除优势；K2 不用） | — |
| $\epsilon$ | PPO/GRPO 的 clip 范围 | 原文未给（K2 不用） |
| $b_i,\gamma_b$ | DeepSeek-V3 无辅助损失负载均衡的专家偏置与更新步长 | 本笔记只用到「过载 $-\gamma_b$、欠载 $+\gamma_b$」的形式 |
| $u_t,N_r$ | MoE 层输入、路由专家总数 | K2 的 $N_r=384$ |

### 前置知识：读懂本节所需的背景

标「本笔记补充（前置）」的条目不是 K2 的贡献；原文有简述的按原文页/节为准，只有前作定义的注明前作版本——不需要先去读它们。K2 直接沿用的两块骨架（MLA、DeepSeekMoE）在 §2.3 只有一句话，下面补到「能读懂 §1 与 §4」为止。

**① Muon 与 Moonlight**（本笔记补充（前置）；K2 §2.1 p3 与 Algorithm 1 p4 只给最终式，迭代细节来自 Moonlight，即 K2 的 [47]，其又沿用 Jordan 的设定）：Muon 只作用于隐藏层的 2D 权重矩阵，embedding、LM head、norm 参数按 Moonlight 的做法仍交给 AdamW（K2 的 Algorithm 1 只写「for each weight $W\in\mathbb{R}^{n\times m}$」，1D 参数与 embedding/head 用什么，K2 没有说明）。做法是对动量矩阵做近似正交化，让更新的奇异值都接近 1、有效秩接近满秩；AdamW 是逐元素自适应，更新谱偏斜、有效秩低。K2 没写 `NewtonSchulz` 内部，它是把 $\mathbf{M}$ 的极因子 $UV^\top$（$\mathbf{M}=U\Sigma V^\top$）迭代逼近：

```math
\mathbf{X}_0=\frac{\mathbf{M}}{\|\mathbf{M}\|_F},\qquad
\mathbf{X}_k=a\mathbf{X}_{k-1}+b\left(\mathbf{X}_{k-1}\mathbf{X}_{k-1}^{\top}\right)\mathbf{X}_{k-1}+c\left(\mathbf{X}_{k-1}\mathbf{X}_{k-1}^{\top}\right)^2\mathbf{X}_{k-1}
```

取 $a,b,c=3.4445,-4.7750,2.0315$、$T=5$ 步（Moonlight 的选择：它试到 $N=10$ 时正交化更准但没有更好的性能，于是为效率取 5；K2 未给）。直觉：每次迭代是一个五次多项式，把小于 1 的奇异值往 1 推、大于 1 的压回 1。RMS 匹配与 weight decay 同样出自 Moonlight：满秩 $[n,m]$ 矩阵的正交化更新 RMS 约为 $\sqrt{1/\max(n,m)}$，乘 $\sqrt{\max(n,m)}$ 归一到 1，再乘 0.2 对齐 AdamW 的 0.2–0.4；weight decay 则把权重与层输出的 RMS 压在 bf16 的高精度区间内。

**② MLA 与解耦 RoPE**（MLA 出自 DeepSeek-V2；下面按 DeepSeek-V3 §2.1 的 Eq (1)–(10)，K2 沿用、不重新定义）：KV 先压成低秩 latent 再上投影，$c_t^{KV}=W^{DKV}h_t$、$k_t^C=W^{UK}c_t^{KV}$（按头切片成 $k_{t,i}^C$）、$v_t^C=W^{UV}c_t^{KV}$；RoPE 走单独一条支路，$k_t^R=\mathrm{RoPE}(W^{KR}h_t)$、$q_t^R=\mathrm{RoPE}(W^{QR}c_t^Q)$，其中 $c_t^Q=W^{DQ}h_t$、$q_t^C=W^{UQ}c_t^Q$（同样按头切片）。每头的打分是两支点积之和 $(q_{C,i}^{\top}k_{C,j}+q_{R,i}^{\top}k_j^{R})/\sqrt{d_h+d_h^{R}}$（DeepSeek-V3 的分母是两支维度之和；K2 只写 $\sqrt{d}$，$d$ 未定义）。推理时只缓存 $c^{KV}$ 与 $k^R$，K 不物化——这正是 QK-Norm 用不了、QK-Clip 能用的原因。结构上最关键的一点：$q_C,k_C,q_R$ 逐头不同，$k^R$ **没有头下标**，在所有头之间共享。

**③ DeepSeekMoE 的共享 + 路由专家**：MoE 输入 $u_t$ 同时进入 1 个共享专家与 $N_r$ 个路由专家里被选中的 Top-k 个，$\mathbf{h}_t'=u_t+\mathrm{FFN}_s(u_t)+\sum_{i\in\mathrm{TopK}}g_{i,t}\mathrm{FFN}_i(u_t)$（DeepSeek-V3 Eq (12)；这里的 $\mathbf{h}_t'$ 是 MoE 输出，与 ② 的层输入 $\mathbf{h}_t$ 只是同名），$g_{i,t}$ 是 top-k 亲和度归一化后的门控。共享专家吸收通用知识，路由专家分工；K2 是 384 路由 / 8 个路由激活 + 1 个共享。DeepSeek-V3 用 sigmoid 亲和度加可学习偏置 $b_i$ 做无辅助损失负载均衡（$b_i$ 只影响「选谁」，过载 $-\gamma_b$、欠载 $+\gamma_b$），K2 报告没有说明自己的 gating 形式与负载均衡方式，不要当成照抄。

**④ logit 尺度与 softmax 饱和**：打分 $z_{ij}=q_i\cdot k_j/\sqrt{d}$ 对 $W_q,W_k$ 是双线性的，谱范数一涨就被平方放大（附录 E Eq (6)，p31）。当某个 logit 远大于同一行其余值时 softmax 饱和：$p_{\max}\to1$，对 logit 的雅可比趋 0，梯度信号消失；而点积本身在大幅值下的数值精度已经先变差。三种干预的位置不同：logit soft-cap 在点积**之后**截断（形如 $c\tanh(z/c)$，改了前向，但点积已经算完）；QK-Norm 在点积**之前**归一化 q/k（改了前向，且推理时需要 K 本体）；QK-Clip 在优化器更新**之后**缩权重（当前 step 的前向/反向完全不变）。

**⑤ PPO / GRPO 与 K2 的目标**：PPO 最大化 clipped surrogate $\mathbb{E}\left[\min\left(\rho A,\ \mathrm{clip}(\rho,1-\epsilon,1+\epsilon)A\right)\right]$，$\rho=\pi_\theta/\pi_{\mathrm{old}}$，$A$ 由价值网络与 GAE 给出，另有熵项与 KL 项；GRPO 去掉价值网络，用同题 $K$ 条回答的组均值当基线，并把优势**除以组内 std**，再套同一个 surrogate（外加 KL 惩罚）。K2 的式（§3.2.3 p13）两者都不是：没有 clip、没有价值网络，优势也不除 std。

**⑥ agentic 数据合成里的三个角色**（§3.1.1 p9–11）：MCP 工具是真实工具规格的来源（从 GitHub 抓 3,000+）；tool simulator 是不接真系统的「世界模型」，维护并更新状态、返回成功/部分失败/边界情况；rubric 是每个任务的显式成功标准（期望的工具调用模式、评测检查点），judge 按它过滤轨迹。合起来就是「模拟换规模、真实 sandbox 换可信度」的 rejection sampling。

### 数据流

```text
知识/数学语料 → 重述与保真度校验 → 4,096 上下文预训练（MuonClip）
        → 退火 400B@4k + 60B@32k → YaRN 128k
        → SFT（通用 + agentic 轨迹）→ RL（可验证奖励 + rubric）
```

一次 Muon 更新走：计算梯度 → 动量累积 → Newton–Schulz 正交化 → RMS 匹配 → weight decay → 更新权重 → 按头检查 $S_\max^h$ → 超过 $\tau$ 才缩放 Q/K。QK-Clip 发生在权重更新之后，所以不改变当前 step 的前向/反向，只影响下一步。

### 1. MuonClip：把 Muon 的 logit 爆炸按住

**Muon 更新**

```math
\mathbf{M}_t=\mu\mathbf{M}_{t-1}+\mathbf{G}_t,\qquad
\mathbf{O}_t=\mathrm{NewtonSchulz}(\mathbf{M}_t)\cdot\sqrt{\max(n,m)}\cdot 0.2,\qquad
\mathbf{W}_t=\mathbf{W}_{t-1}-\eta\left(\mathbf{O}_t+\lambda\mathbf{W}_{t-1}\right)
```

**逐项读法**：$\mathbf{M}_t$ 是动量（$\mathbf{M}_0=0$），$\mu$ 是 momentum 系数，$\mathbf{G}_t$ 是本步梯度；$\mathrm{NewtonSchulz}(\cdot)$ 把动量矩阵正交化（迭代式与系数见前置知识 ①，不是 K2 给的），乘 $\sqrt{\max(n,m)}\cdot0.2$ 是为了把更新的 RMS 对齐到 AdamW 的 0.2–0.4（$n,m$ 是权重矩阵的行数与列数，原文未定义，按上下文理解；这个 0.2 与 RMS 匹配出自 Moonlight）；最后连同 weight decay（$\lambda$）一起更新 $\mathbf{W}_t$。原文 Algorithm 1（p4）第 3–7 行就是这个循环，第三行明确写「for each weight $W\in\mathbb{R}^{n\times m}$」，即只遍历矩阵权重。论文引用 Moonlight 的结论：同算力、同模型规模下 Muon 明显优于 AdamW，所以它被当作「token 效率」的一部分。

**最大注意力 logit**

```math
S_{\max}^{h}=\frac{1}{\sqrt{d}}\max_{\mathbf{X}\in\mathcal{B}}\max_{i,j}\mathbf{Q}_i^h\mathbf{K}_j^{h\top}
```

**逐项读法**：$h$ 是头，$d$ 是每个头的打分缩放维度（原文未定义；DeepSeek-V3 的同一位置是 $\sqrt{d_h+d_h^{R}}$，见前置知识 ②），$\mathcal{B}$ 是一个 batch；$\mathbf{Q}_i^h$ 与 $\mathbf{K}_j^h$ 是第 $h$ 头在位置 $i$、$j$ 的 query 与 key。整个式子在「所有样本 × 所有 token 对」上取 softmax 前的最大打分，得到一个头一个标量。vanilla Muon 的中等规模实验里，这个值很快超过 1000；一旦继续涨，softmax 会饱和、梯度数值变差。附录 E 的 Eq (1)（p30）把它写成不带 $1/\sqrt d$、也不带头下标的 $\max_{i,j}(q_i\cdot k_j)$，是同一个量的简写。

**QK-Clip（全头版 → 逐头版）**

原文先给一个 naive 实现：所有头共用 $\gamma$、用全模型最大的那个 $S_\max$（p3，无编号）：

```math
S_{\max}=\max_h S_{\max}^{h},\qquad
\gamma=\min\left(1,\frac{\tau}{S_{\max}}\right),\qquad
\mathbf{W}_q\leftarrow\gamma^{\alpha}\mathbf{W}_q,\qquad
\mathbf{W}_k\leftarrow\gamma^{1-\alpha}\mathbf{W}_k
```

**逐项读法**：$\alpha$ 是 Q/K 的分配指数，原文说「typically 0.5」；$\alpha=0.5$ 时 Q、K 各乘 $\sqrt{\gamma}$，由于点积对 $W_q,W_k$ 双线性，点积就乘 $\gamma$，正好把 $S_\max$ 拉回 $\tau$。$\gamma\in(0,1]$：没超过阈值时 $\gamma=1$，等于什么也没做。

实践中只有一小部分头会炸，于是改成逐头。原文只写「把 $\gamma$ 换成 $\gamma_h$」，没有再重写带 $\alpha$ 的逐头式；下式是本笔记把 MHA 的 $\alpha$ 分配一并带过来的写法：

```math
\gamma_h=\min\left(1,\frac{\tau}{S_{\max}^{h}}\right),\qquad
\mathbf{W}_q^h\leftarrow\gamma_h^{\alpha}\mathbf{W}_q^h,\qquad
\mathbf{W}_k^h\leftarrow\gamma_h^{1-\alpha}\mathbf{W}_k^h
```

**逐项读法**：$\gamma_h$ 是「把第 $h$ 头的最大 logit 拉回 $\tau$ 需要缩多少」，$\tau=100$。$\gamma_h^{\alpha}/\gamma_h^{1-\alpha}$ 这个写法是原文针对普通 MHA 给的；**MLA 不能照搬**，因为 MLA 的 K 不是一份，而是「逐头的 $k_C$ + 全头共享的 $k_R$」拼起来的，而 $k_R$ 不能按头缩（见下）。整个操作在优化器 step **之后**执行，$S_\max^h$ 用的就是本 step 前向已经算出的值（Algorithm 1 第 10 行注「already computed during forward」），所以不改变当前 step 的前向/反向，刹的是下一步的权重增长。

**MLA 的三分量处理**（原文 p3 三条 + Algorithm 1 第 13–15 行）：MLA 里 $q_C,k_C,q_R$ 逐头不同、$k_R$ 全头共享，所以只裁非共享分量：

```math
\mathbf{W}_{qc}^h\leftarrow\sqrt{\gamma_h}\,\mathbf{W}_{qc}^h,\qquad
\mathbf{W}_{kc}^h\leftarrow\sqrt{\gamma_h}\,\mathbf{W}_{kc}^h,\qquad
\mathbf{W}_{qr}^h\leftarrow\gamma_h\,\mathbf{W}_{qr}^h,\qquad
\mathbf{W}_{kr}\ \text{保持不动}
```

**逐项读法**：$\sqrt{\gamma_h}\cdot\sqrt{\gamma_h}=\gamma_h$，所以 $q_C\cdot k_C$ 乘 $\gamma_h$；$q_R$ 乘 $\gamma_h$ 而 $k_R$ 不变，所以 $q_R\cdot k_R$ 也乘 $\gamma_h$；两支相加整体乘 $\gamma_h$，最大 logit 就被拉回 $\tau$。换个说法：这在 MLA 上等价于「$C$ 分量取 $\alpha=0.5$、$R$ 分量取 $\alpha=1$」，而共享的 $k_R$ 不能按头缩——动它等于用一个头的爆炸信号改所有头的表示。K2 只训 MLA，Algorithm 1 把这三行直接写进「每个头」的循环，所以代码层面只有这一种 MLA 写法；带 $\gamma_h^{\alpha}$ 的通用式只出现在正文对 MHA 的描述里，不是 K2 实际执行的路径。

![Figure 2：vanilla Muon 与 K2 MuonClip 的最大注意力 logit 对比（左：9B 激活 / 53B 总参的中等规模实验；右：K2 全程；来源：arXiv:2507.20534v2 p4，裁剪自 PDF 渲染页）](assets/fig2-qkclip.png)

*左图：vanilla Muon 的最大 logit 持续上升；右图：K2 用 $\tau=100$ 的 MuonClip 把 logit 压在 100 附近，训练中后段自行降到 30–35。逐点读数见 `audit.md`。*

### 2. 架构与预训练

K2 是 1.04T 总参 / 32.6B 激活的 MoE Transformer，结构跟 DeepSeek-V3 类似：61 层，hidden 7,168，专家 hidden 2,048，MLA 注意力。原文 Table 2（p6）的逐项差异如下：

| 项 | DeepSeek-V3 | Kimi K2 | $\Delta$（原文） |
| --- | --- | --- | --- |
| #Layers | 61 | 61 | = |
| Total Parameters | 671B | 1.04T | ↑54% |
| Activated Parameters | 37B | 32.6B | ↓13% |
| Experts (total) | 256 | 384 | ↑50% |
| Experts Active per Token | 8 | 8 | = |
| Shared Experts | 1 | 1 | = |
| Attention Heads | 128 | 64 | ↓50% |
| Number of Dense Layers | 3 | 1 | ↓67% |
| Expert Grouping | Yes | No | — |

$\Delta$ 列按原文抄录；按表内数字复算是 1.04T/671B ≈ +55%、(37−32.6)/37 ≈ −12%，与原文的 +54%/−13% 差约 1 个百分点（原文的取整口径未说明）。专家数翻 1.5 倍、头数减半这两个改动的理由在 §2.3 有交代（稀疏度 scaling law、128k 下头数翻倍使推理 FLOPs +83%）；dense layer 3→1 与去掉 expert grouping 只出现在表里，正文没有解释。

**「8 out of 384」与「稀疏度 48」都只算路由专家；把共享专家并进去会得到 384/9 ≈ 42.7，那不是论文的口径。**

预训练配方：4,096 上下文、15.5T token、每步 67M token 的 batch，WSD schedule；前 10T 用 500 步 warm-up 后常数 $2\times10^{-4}$，后 5.5T 余弦降到 $2\times10^{-5}$，weight decay 0.1。退火阶段再训练 400B token（4k）与 60B token（32k），学习率 $2\times10^{-5}\to7\times10^{-6}$，最后用 YaRN 扩到 128k。Figure 3 的 per-step loss 从约 2.0 降到约 1.3（图中读数）；图注称训练全程没有尖峰，并明确说「为了清晰省略了训练最开始的一小段」，约 11T 处有一个很小的上冲，按原文口径不算 loss spike。

**数据重述**分知识数据与数学数据两条。知识数据用三个组件：风格/视角多样化提示（受 WRAP 启发）、分块自回归生成（长文档先切段，带上下文重写再拼回；图 4 标 256 token 的 partial input 与 4096 token 的 full input）、保真度校验（比较重述段落与原文的语义对齐）。数学文档改写成「学习笔记」风格（沿用 SwallowMath），并把其他语言的高质量数学材料翻成英文。论文说这套方法扩到其他大规模知识语料也有类似收益，每个语料最多重述两次。

### 3. 后训练（一）：SFT 与 agentic 数据合成

SFT 数据的原则是「prompt 多样性 + 回答质量」；管线混合人工标注、prompt engineering 与验证，用 K1.5 和内部领域专家模型生成候选回答，再用 LLM/human judge 过滤。

真正的重点是 **agentic 数据合成**，分三段：

1. **工具规格生成**：从 GitHub 抓 3,000+ 个真实 MCP 工具；用层级式领域演化合成 20,000+ 个合成工具——先定金融交易、软件应用、机器人控制等大类，再演化子领域，最后为每个领域生成接口、描述与操作语义。
2. **agent 与任务生成**：合成不同的 system prompt，给每个 agent 配不同的工具组合，生成数千个 agent；为每个 agent 配置从简单到复杂的任务，每个任务配一份显式 rubric（成功标准、期望的工具调用模式、评测检查点）。
3. **轨迹生成与过滤**：user simulator 生成不同风格/偏好的用户画像，与 agent 多轮对话；tool simulator 功能上等价于 world model，维护并更新状态，支持多步交互与持久效果，并引入受控随机性（成功、部分失败、边界情况）；judge 按 rubric 评轨迹，只保留满足成功标准的轨迹。

对编码与软件工程，K2 不只靠模拟：它接真实执行 sandbox，跑真实代码、真实开发环境，用测试套件通过率做 ground truth。这条混合管线本质上是大规模 rejection sampling；论文给的规模是「数万条」高质量示例（tens of thousands），不是百万级。

### 4. 后训练（二）：RL

对每个问题 $x$，从旧策略 $\pi_{\mathrm{old}}$ 采样 $K$ 条回答，最小化：

```math
L_{\mathrm{RL}}(\theta)=\mathbb{E}_{x\sim\mathcal{D}}\left[\frac{1}{K}\sum_{i=1}^{K}\left(r(x,y_i)-\bar{r}(x)-\tau\log\frac{\pi_\theta(y_i\mid x)}{\pi_{\mathrm{old}}(y_i\mid x)}\right)^2\right]
```

**逐项读法**：$r(x,y_i)$ 是第 $i$ 条回答的奖励，$\bar r(x)=\frac{1}{K}\sum_i r(x,y_i)$ 是这 $K$ 条回答的平均奖励、即组内基线（原文正文写 $K$ 条、$\bar r$ 定义里的分母写成小写 $k$，是同一个量）；$\tau>0$ 是正则系数，原文只说它「promotes stable learning」，没有给数值——它与 QK-Clip 的阈值 $\tau=100$ 只是同名，含义无关。对单条样本，平方项在 $\log\frac{\pi_\theta(y_i\mid x)}{\pi_{\mathrm{old}}(y_i\mid x)}=\frac{r(x,y_i)-\bar r(x)}{\tau}$ 时取最小，即 $\pi_\theta(y_i\mid x)\propto\pi_{\mathrm{old}}(y_i\mid x)\exp\left(\frac{r(x,y_i)-\bar r(x)}{\tau}\right)$——一个以 $\tau$ 为温度的指数重加权（本笔记的读法）。对 $\theta$ 求导（$\bar r$ 视为常数；原文没标 stop-gradient，这是按惯例的读法）得到 $-\frac{2\tau}{K}\sum_i\left(r_i-\bar r-\tau\log\frac{\pi_\theta}{\pi_{\mathrm{old}}}\right)\nabla_\theta\log\pi_\theta(y_i\mid x)$：权重可正可负，奖励高于基线的回答被提高概率、低于的被压低，$\tau$ 越小则同一奖励差对应越大的概率比。

**与 PPO/GRPO 的三点区别**（本笔记对照前置知识 ⑤）：① 没有 $\mathrm{clip}(\rho,1-\epsilon,1+\epsilon)$，比率不受区间约束，限幅靠 $\tau$ 与平方项；② 没有价值网络，基线直接取同题 $K$ 条回答的均值——这一点和 GRPO 相同；③ **优势没有除以组内 std**。GRPO 的 $\hat A_i=(r_i-\mathrm{mean})/\mathrm{std}$ 会把不同题目的奖励差归一化，K2 保留奖励的原始尺度，跨题的步子大小由 $\tau$ 统一控制（也因此 $\tau$ 的合适取值与奖励的取值范围绑定，这是本笔记的推断）。所以它既不是 PPO 的 clipped surrogate，也不是 GRPO 的组相对形式，而是 K1.5 的平方误差目标。

在 K2 的规模上，论文还加了三件事：**budget control** 按任务类型设 per-sample 最大 token 预算，超出的回答截断并罚分，防止 RL 把回答越写越长；**PTX loss** 把一份手工挑选的高质量数据以辅助 loss 的形式混进 RL 目标，防止在有限任务上过拟合并忘记通用能力；**temperature decay** 早期用高采样温度鼓励探索，后期逐步降低转向利用。

**可验证奖励 gym** 覆盖五类任务：数学/STEM/逻辑用专家标注、内部 QA 抽取与公开数据（NuminaMath、AIMO-2 等），逻辑题包括多跳表格推理、24 点、数独、谜语、密码算术、摩斯码解码，难度用 SFT 模型的 pass@k 筛到「中等」；复杂指令遵循用规则验证 + LLM judge + hack-check（检测模型「声称完成但实际没做」）；忠实性用受 FACTS Grounding 启发的句级 faithfulness judge；编码/SWE 用公开与合成竞赛题、人工单元测试，SWE 环境从 GitHub 的 PR/issue 构建，Kubernetes sandbox 支持 10,000+ 并发实例；安全用人工种子 prompt 覆盖暴力、诈骗、歧视等风险类别，再用 attack model / target model / judge model 做自动化 prompt 演化。

**Self-critique rubric reward** 用于没有可验证奖励的主观任务（创意写作、开放问答）：actor 生成、critic 成对比较并按三类 rubric 排序——core rubrics（AI 助手的基本价值）、prescriptive rubrics（消除 reward hacking，例如「不许以恭维开头」）、数据团队为具体场景写的人工 rubric；某些 rubric 可设为 mandatory，但模型仍可结合内部先验权衡。closed-loop critic refinement 用可验证奖励 prompt 的 on-policy rollout 持续更新 critic，把 RLVR 的客观信号蒸馏进 critic。附录 F.3 自己指出副作用：这套 rubric 偏好自信、果断的回答，可能惩罚「我不确定」这类 epistemic humility，在歧义场景下让模型过度自信。

### 5. 训练与 RL 基础设施

集群是 NVIDIA H800，每节点 2 TB RAM、8 张 GPU（节点内 NVLink/NVSwitch），跨节点 8×400 Gbps RoCE。并行用 Pipeline Parallelism（带 virtual stages）+ 16-way Expert Parallelism + ZeRO-1 Data Parallelism，目标是任意「32 的倍数」个节点都能跑；BF16 参数 + FP32 梯度累积缓冲约 6 TB，分布在 256 张卡的 model-parallel group 上，优化器状态按节点数分布，节点少时把一部分 offload 到 CPU。K2 不用 DualPipe（它会把参数与梯度的显存翻倍），而用 interleaved 1F1B，并增加 warm-up micro-batch 来重叠 EP all-to-all。EP=16 是能保持计算-通信完全重叠的最小可行值，因为 64 头让注意力计算变短，必须把 EP 通信时间也压小。

激活侧对 LayerNorm、SwiGLU、MLA up-projection 做 selective recomputation，MoE down-projection 也重算；MoE up-projection 的输入与 SwiGLU 用 FP8-E4M3 存储（1×128 tile、FP32 scale），但计算不用 FP8。RL 侧用 colocated 架构（训练与推理引擎在同一批 worker 上，谁工作时另一方释放/offload GPU），checkpoint engine 让每个 checkpoint engine worker 从训练引擎拿本地副本再广播，完整更新一次 K2 的参数 < 30 秒；agentic rollout 把重环境（VM、代码解释器）做成独立服务，用 partial rollout 把超长轨迹暂停、下一轮继续。

### 6. 工具调用模板与 enforcer

附录 B 把工具调用拆成三段 token 结构：tool declaration、tool invocation、tool result。工具声明用 TypeScript 表达（比 JSON 短，类型系统能表达参数约束），部分训练数据也用 JSON 以兼容第三方框架。并行工具调用放在同一个 assistant turn 里，每个调用有唯一 id：`functions.{tool-name}:{counter}`，counter 在对话内从 0 自增。推理时模型可能生成意外 token 导致解析失败，K2 用受 lm-format-enforcer 启发的 **enforcer** 做约束解码：一旦生成 `<|tool_call_section_begin|>`，后续工具相关 token 必须符合模板，JSON 参数必须符合声明的 schema。

### 7. 与已有方法的结构差异

- **vs AdamW + QK-Norm/logit soft-cap**：Muon 对动量做正交化；QK-Clip 在优化器更新后按头改权重，不改前向，且能用在「推理时不物化 K」的 MLA 上。
- **vs DeepSeek-V3**：同为 61 层 MLA + MoE，但 K2 把总专家 256→384、头数 128→64、dense layer 3→1，并去掉 expert grouping；这不是照抄，而是在「更稀疏 + 更少头」方向上重新做 scaling law。
- **vs PPO/GRPO**：RL 目标不是 clipped surrogate，也不是组相对优势，而是「去基线奖励 − $\tau$×对数比率」的平方误差；稳定器（budget、PTX、temperature decay）独立于具体算法。

**延伸阅读（不要求先读）**：Muon 的正交化迭代、系数、RMS 匹配与 weight decay 的原始论证见 Moonlight（arXiv:2502.16982）§2.1–2.2；MLA 的完整公式与 KV 缓存布局见 DeepSeek-V3（arXiv:2412.19437）§2.1；K2 的平方误差 RL 目标与 partial rollout 出自 Kimi K1.5（arXiv:2501.12599），K2 在其上加了 budget control、PTX loss 与 temperature decay。本仓库另有 DeepSeek-V3.2、Kimi Linear、K2.5、K3 的笔记，可作横向对照；本节不依赖它们。

---

## 主要结果

**设置**：非思考模式；除 SWE-bench Verified（Agentless）用 16,384 外，其余输出上限 8,192 token；统一 128K 窗口，超出截断；Tau2 用 Avg@4，AIME 2024/2025 用 Avg@64，HMMT 用 Avg@32，CNMO 用 Avg@16，PolyMath 用 Avg@4，GPQA 用 Avg@8；SWE-bench Verified 分 Agentless Single Patch、Agentic Single Attempt、Agentic Multi Attempt 三种口径，SWE-bench Multilingual 只测 Agentic Single Attempt。

**结论**：

1. **agentic 与编码是 K2 最强的面**：SWE-bench Verified 65.8（single attempt）、71.6（multi attempt + 内部 verifier）、SWE-bench Multilingual 47.3、Tau2-Bench 66.1（micro）、ACEBench 76.5。相比开源基线，SWE Verified 的 65.8 远高于 DeepSeek-V3-0324 的 38.8 与 Qwen3-235B-A22B 的 34.4。
2. **数学与知识也进入第一梯队**：LiveCodeBench v6 53.7、OJBench 27.1、AIME 2025 49.5、GPQA-Diamond 75.1、MMLU 89.5、SimpleQA 31.0、IFEval 89.8。
3. **长上下文检索是明显弱项**：MRCR 55.0，低于 Claude Sonnet 4 的 74.4、GPT-4.1 的 66.9、Gemini 2.5 Flash 的 81.7；DROP 93.5 则是全场最高。说明「128k 可用」与「128k 检索强」不是一回事。
4. **「全面领先」有多个反例**：ACEBench 上 GPT-4.1 的 80.1 高于 K2 的 76.5；Tau2 micro（Figure 1）上 Claude Opus 4 的 67.6 高于 66.1；Aider-Polyglot 上 Qwen3 的 61.8 高于 60.0；MMLU-Pro 上 DeepSeek-V3 的 81.2 高于 81.1；Arena-Hard hard prompt 上 Opus 的 59.7 高于 54.5。
5. **Arena 只代表一个时间点**：LMSYS Arena 2025-07-17 快照为开源第 1、总榜第 5（3,000+ 盲投票数）；v2 发布于 2026-02，但引用的仍是 2025-07 的快照。

**主表**（Table 3 节选，p16；完整表共 44 个数据行，本表摘 16 行，省略的 28 行清单见 `audit.md`）：

| Benchmark | Kimi-K2-Instruct | DeepSeek-V3-0324 | Qwen3-235B-A22B | Claude Sonnet 4 | Claude Opus 4 | GPT-4.1 | Gemini 2.5 Flash |
| --- | --- | --- | --- | --- | --- | --- | --- |
| LiveCodeBench v6 (Pass@1) | 53.7 | 46.9 | 37.0 | 48.5 | 47.4 | 44.7 | 44.7 |
| SWE-bench Verified Agentic-Single (Pass@1) | 65.8 | 38.8 | 34.4 | 72.7* | 72.5* | 54.6 | — |
| SWE-bench Verified Agentic-Multi (Pass@1) | 71.6 | — | — | 80.2* | 79.4* | — | — |
| SWE-bench Multilingual (Pass@1) | 47.3 | 25.8 | 20.9 | 51.0 | — | 31.5 | — |
| Aider-Polyglot (Acc.) | 60.0 | 55.1 | 61.8 | 56.4 | 70.7 | 52.4 | 44.0 |
| Tau2 retail (Avg@4) | 70.6 | 69.1 | 57.0 | 75.0 | 81.8 | 74.8 | 64.3 |
| Tau2 airline (Avg@4) | 56.5 | 39.0 | 26.5 | 55.5 | 60.0 | 54.5 | 42.5 |
| Tau2 telecom (Avg@4) | 65.8 | 32.5 | 22.1 | 45.2 | 57.0 | 38.6 | 16.9 |
| AceBench (Acc.) | 76.5 | 72.7 | 70.5 | 76.2 | 75.6 | 80.1 | 74.5 |
| AIME 2025 (Avg@64) | 49.5 | 46.7 | 24.7* | 33.1* | 33.9* | 37.0 | 46.6 |
| GPQA-Diamond (Avg@8) | 75.1 | 68.4* | 62.9* | 70.0* | 74.9* | 66.3 | 68.2 |
| MMLU (EM) | 89.5 | 89.4 | 87.0 | 91.5 | 92.9 | 90.4 | 90.1 |
| SimpleQA (Correct) | 31.0 | 27.7 | 13.2 | 15.9 | 22.8 | 42.3 | 23.3 |
| IFEval (Prompt Strict) | 89.8 | 81.1 | 83.2* | 87.6 | 87.4 | 88.0 | 84.3 |
| MRCR (Acc.) | 55.0 | 50.8 | — | 74.4 | — | 66.9 | 81.7 |
| DROP (Acc.) | 93.5 | 91.2 | 84.3 | 92.0 | — | 79.1 | 81.7 |

*带 `*` 的数字直接取自对应模型的技术报告或博客，不是 K2 自己复跑；完整表里粗体表示全场 SOTA、粗体加下划线表示开源最优，本表未复现这两种格式。Tau2 的 66.1 是 micro-average，不是 retail/airline/telecom 三个 domain 分数的算术平均（三者的简单平均是 64.3，本笔记复算）。*

---

## 边界与局限

**作者明确讨论的**：
- 在困难推理任务或工具定义不清晰时，模型会生成过多 token，导致输出被截断或工具调用不完整；在某些任务上，如果没必要地启用工具，性能反而下降。
- 构建完整软件项目时，一次性 prompt 的成功率不如把 K2 放在 agentic coding framework 里用；自动红队也有主观性，某些 plugin 涉及 API misuse 或外部工具，对 base LLM 的相关性有限，更适合评 agent 模型。

**读者根据证据提出的**：

- **QK-Clip 的「不伤质量」证据偏弱**：只有 0.5B/3B 的 loss 曲线与一句「no statistically significant degradation」，没有下游表、方差或置信区间；「zero loss spike」的 Figure 3 又省略了训练最开始的一小段。
- **agentic 数据规模与安全样本都不大**：「数万条」合成轨迹 + 数千 agent，相对于 1T 模型的后训练不算大，论文没有做数据规模消融；Table 6 每个 plugin-strategy 只有 3 条（双语 6 条）prompt，单个数字不宜当稳定指标。
- **长上下文是短板**：MRCR 55.0 与 Gemini 2.5 Flash 的 81.7、Claude Sonnet 4 的 74.4 差距明显；论文没有解释 64 头 + MLA 在检索任务上的具体损失机制。
- **复现缺口**：报告没有 MLA 的 `q_lora_rank`、`kv_lora_rank`、head dim、RoPE 维度、tokenizer、数据配比、集群卡数、训练时长、总 GPU-hours；权重页面在本机不可达，未验证权重格式与许可。

---

## 与其他工作的关系

- **Kimi Linear（00132）**：K2 是它的直接基础；Kimi Linear 的 1.4T 对照训练沿用 K2 的 MuonClip、WSD、数据管线与 MLA，但 1.4T 是它自己的预算，不是 K2 的 15.5T。
- **Kimi K2.5（00156）**：底座就是 K2（1.04T / 32B 激活 / 384 专家 / 8 激活 / MuonClip），在其上加 MoonViT-3D 视觉编码器、DEP 编码器复制与 PARL agent 编排；K2.5 笔记说「底座细节需查 K2 技术报告」，但 MLA 的压缩维度仍是这份报告的缺口。
- **Kimi K3（00225）**：K2 的后继，注意力从纯 MLA 换成「69 层 KDA + 24 层 MLA（每 4 层一组 3 KDA + 1 MLA，末尾再补一层 MLA）」的 3:1 混合，规模推到 2.78T / 104.2B 激活。
- **DeepSeek-V3（00042）/ V3.2（00133）**：V3 是 K2 的直接架构基线；V3.2 走 DSA 稀疏注意力路线，与 K2 的 MLA + 64 头 + YaRN 128k 形成同期对照。K1.5 提供 RL 目标，Moonlight 提供 Muon 的 scaling 证据。

<!-- 维护档案见同目录 audit.md（不随站点发布） -->
