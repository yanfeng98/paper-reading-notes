# Kimi K3: Open Frontier Intelligence

## 来源信息

| 项 | 内容 |
| --- | --- |
| 标题 | Kimi K3: Open Frontier Intelligence |
| 作者 | Kimi Team（arXiv 提交人 Yulun Du；附录 A 按姓氏字母序给出 401 位个人作者，论文未标共同一作或通讯作者） |
| 机构 | Kimi Team（论文无 affiliation 行；首页脚注给出权重地址 `huggingface.co/moonshotai/Kimi-K3`） |
| 来源 | [arXiv:2607.24653v2](https://arxiv.org/abs/2607.24653v2)（cs.CL；cs.LG） |
| 版本 | v2（2026-08-07，47 页）；v1 2026-07-27；本笔记基于 v2 |
| 许可 | arXiv 页面标注 CC BY-NC-ND 4.0（版面内图片按引用使用） |
| 阅读日期 | 2026-11-05 |
| 仓库编号 | 00225 |

---

## 核心结论

一句话：**K3 把开源模型的规模上限从 1T 级推到 2.78T 总参数 / 104.2B 激活，并沿序列（KDA + Gated MLA 混合注意力，KDA 来自 Kimi Linear）、深度（沿用前作 Attention Residuals [58]）、宽度（896 专家的 Stable LatentMoE，在 LatentMoE [32] 上加稳定化补丁）三个方向改造信息流，配合数据与训练配方换到约 2.5× 的 scaling 效率，再配上百万 token 的 agentic RL 与为 3T 级 + 1M 上下文重做的基础设施。**

- **规模与效率**（§1–§3，Table 1）：2.78T 总参、104.2B 激活、896 路由专家（每 token 激活 16 个，稀疏度 56）、93 层、96 头、160K 词表、原生视觉（401M 的 MoonViT-V2）、上下文 1M。作者用重拟合的 scaling law 声称整体效率约 2.5×；Figure 7 给了拟合曲线与沿线数据点，但纵轴无刻度值、未给拟合参数，也没有分项消融。
- **架构**（§2）：每 4 层一组 = 3 层 KDA（Kimi Delta Attention，线性注意力）+ 1 层 Gated MLA（全局注意力），末尾再补一层 MLA，共 69 KDA + 24 MLA；MLA 全部用 NoPE，位置与近因信息由 KDA 的衰减门提供，因此扩到 1M 不需要改 RoPE base 或上 YaRN；深度用前作 AttnRes [58]，宽度用 LatentMoE [32] 的 K3 变体 Stable LatentMoE。
- **训练**（§3–§4）：预训练 8K→64K，cooldown 阶段 256K→1M；余弦退火在各自独立调参后优于 WSD；后训练是 SFT → 3 领域 × 3 推理档（low/high/max）= 9 个专家 RL → 多教师 on-policy 蒸馏（MOPD）合并，从 SFT 起就做 QAT（专家权重 MXFP4 / 激活 MXFP8）。
- **基础设施**（§5）：FlashKDA 核、设备内 CP、KCP（固定大小 all-gather + 前缀扫描）、MoonEP（每 rank 至多 E/R 个冗余专家即可完美负载均衡，形状静态化消掉逐层 host 同步）、统一分页池 + 512 token 前缀缓存、microVM 沙箱。
- **结果与定位**（§6，Table 2）：在论文自建的 30+ 基准套件里总体落后 Claude Fable 5 与 GPT-5.6 Sol，领先 Claude Opus 4.8 / GPT-5.5 / GLM-5.2 的多数条目（有反例）。最强的是长程 coding/agent（SWE-Marathon 42.0、ProgramBench 77.8 全表第一、MCPMark-Verified 94.5），弱在研究级推理（HLE-Full 43.5/56.0、CritPt 23.4）、知识工作 Elo 与部分 computer-use；BrowseComp 91.2 对应 2.03 美元/任务。

---

## 问题

### 开源只在「第二条轴」上进步（§1）

作者把 LLM 的 scaling 拆成两条轴：部署前的预训练规模，和部署时的 test-time compute（长思维链、推理档位、工具调用、并行 agent）。过去两年开源在第二条轴上进展很快（R1、K1.5、K2.5 Agent Swarm），但预训练规模大多停在 1T 级或略高。当推理/agentic RL 方法被套到体量相近的底座上时，开源之间的差距会收敛，而**与最强闭源系统的差距有拉大的风险**（原文 "risks converging while the gap … widens"）。K3 的定位就是把两条轴同时推到前沿：底座进到 2.78T 总量级，RL 与推理档位在 1M 上下文上做。

### 三条「信息流」瓶颈（§2）

论文把架构设计统一叙述为「沿三个维度扩展信息流」，每一维都对应一个具体瓶颈：

- **序列维度**：全注意力在 1M 上下文下 KV cache 与计算都不可承受；纯 KDA 效率高但只有固定大小的状态，缺少全注意力的选择性高容量交互（原文对混合设计的说法是 "retaining selective high-capacity attention"）。→ 3:1 混合。
- **深度维度**：标准残差把所有历史压缩进一个状态 $h_l$，相当于「深度上的 RNN 瓶颈」，层数加到 93 后前层信息只能逐层衰减传递。→ 用注意力跨层取数（AttnRes）。
- **宽度维度**：常规 MoE 每个被选专家都要吃满 d 维表示，专家池一大，通信与权重流量随路由重数增长；而专家池不够大时专业化空间不足。→ LatentMoE 把路由专家放进窄潜空间，从而承受 896 专家 / 16 激活。

LatentMoE 与极端稀疏放大了原设计的两个失效模式，论文用三个组件处理：①潜空间链式矩阵乘（W↓ → 专家 FFN → W↑）条件数差导致激活爆炸（→ W↑ 前加 RMSNorm、并把 SwiGLU 换成有界激活 SiTU-GLU）；②近千专家的负载均衡超出 sign-based 无辅助损失更新的适用区间、收敛慢易震荡（→ Quantile Balancing）。

### 后训练与系统必须一起改（§1、§4、§5）

1M 上下文的 agentic RL 不是「把序列拉长」：单条轨迹跨多个训练迭代（部分 rollout）带来严重的数据陈旧；沙箱要在秒级创建数万个（全程累计 5100 万个）、单次可能上千次工具调用；线上服务又要同时管理两种生命周期完全不同的缓存（KDA 固定状态 vs MLA 逐 token KV）。论文因此把基础设施与算法放在同一篇里讲，这也是这份报告比一般模型卡更有信息量的部分。

### 本文的设定与前提

前提是「长上下文能力」与「agentic 能力」可以共用同一套底座，架构改动只需保证数值稳定与系统可落地；评测则用自建的 30+ 套件，闭源基线通过 API 跑，部分第三方数字直接取自外部榜。后一个前提决定了结果的比较口径，读「主要结果」时要与 `audit.md` 的口径说明一起看。

---

## 核心想法

### 一句话

不换掉 Transformer，而是把「信息在序列、深度、宽度三个方向上怎么流动」各改一处，让 2.78T 参数与 1M 上下文在工程上同时成立。

### 直觉：三个方向各有一个「信息被挤扁」的地方

- **序列**：全注意力让每个 token 与全部历史相连，代价是 KV cache 随长度线性涨；线性注意力把历史压进固定状态，便宜却没有「按内容挑着看」的能力。K3 的做法是让多数层用便宜的状态、少数层保留全注意力，并把位置信息交给状态本身的衰减。
- **深度**：标准残差 $h_l=h_{l-1}+f(h_{l-1})$ 是一条单通道，第 1 层的信息要经过 92 次相加才能到第 93 层，中间任何一层都可能把它冲淡。AttnRes 让每层直接对所有前序层的输出做一次注意力，等于把「深度」也变成一条可寻址的序列。
- **宽度**：MoE 的每个专家都是一块 d 维进、d 维出的 FFN，专家越多，路由通信与权重读取越重。把专家搬进 3584 维的潜空间后，同样的显存与带宽能放下更多专家，稀疏度才能到 56。

### 为什么这些改造能一起成立

- **混合注意力解决的是「谁来提供位置」**：KDA 的逐通道衰减门本身携带近因信息，MLA 因此可以全部去掉位置编码（NoPE）。位置不再由 RoPE 的基频决定，扩上下文就不需要重调 RoPE base 或上 YaRN——这是「直接外推到 1M」的机制来源。
- **有界衰减解决的是「能不能用 Tensor Core」**：Kimi Linear 的分块形式里，块内对角线 tile 需要逐位置对计算，原因是无界负 Softplus 会让累积衰减与倒数缩放溢出 BF16。给 log-decay 设一个固定下界，数值范围就被钉死，对角线 tile 也能走稠密矩阵乘。
- **潜空间 MoE 的两个次生问题都有对应补丁**：链式矩阵乘的尺度漂移用 RMSNorm 吸收，无界激活用 SiTU-GLU 压住；近千专家的均衡用一步分位解替代 sign 更新。
- **跨层注意力与分块**：全量 AttnRes 的算术量是 $O(L^{2}d)$，层数不到 100 时可算；真正的瓶颈是 $O(Ld)$ 的激活驻留与流水线跨 stage 通信，所以实际用的是按 12 层分块的 Block AttnRes。

### 与已有做法的区别

- **不是 MoE 加宽，而是专家变窄**：hidden 仍是 7168，总参数的增长主要来自专家数（384→896）与层数（61→93），不是把每条专家加宽。
- **不是「线性注意力替换全注意力」**：3:1 混合保留了 24 层全局注意力，这些 MLA 层仍做无限制的全局内容交互，只是不再编码位置。
- **不是「残差加一个门」**：AttnRes 把前序层输出当成 key/value 做 softmax 检索，层间连接从固定加法变成可学的、按内容选择的和。
- **不是「负载均衡再调参」**：QB 直接解一个平衡指派的坐标最小化问题，没有学习率类超参。

### 一个走通的账：有界衰减为什么够用

取 $g_{\min}=-5$：因为 Sigmoid 的值域是 (0,1)，每步 log-decay 落在 (−5,0)。一个 16-token 的 tile 累加 16 次，累计 log-decay 落在 (−80,0)；对应的倒数缩放因子小于 $e^{80}$，仍在 BF16 的动态范围以内。这就是「对角线 tile 可以走稠密矩阵乘」的全部算术依据——不是近似，而是把每一步的遗忘率钉在一个固定区间里。代价是单步遗忘率有严格下界 $\alpha_t>e^{-5}$，模型无法表达「一步几乎清空状态」；长期记忆端（$\alpha$→1）不受限，论文没有量化这一取舍。

### 第二个走通的例子：前缀缓存怎么在一棵混合模型上复用

KDA 的状态是「每请求一份、大小固定」，MLA 的 KV 是「逐 token 增长」，两者的块大小很难对齐；若强行统一，块大小会被 KDA 状态快照逼到 1024–6144 token，前缀几乎无法复用。K3 把两种粒度解耦：MLA 侧用 512 token 的细哈希块，KDA 侧只在哈希端点的一个稀疏子集存 checkpoint。于是「前 2800 token 命中」可以落到位置 2560（=5×512）处恢复，从该位置继续 prefill，[0,2560) 零重算——复用的最小单位从「一个物理块」降到「一个哈希端点」。

### 代价

- **架构改动的耦合度高**：KDA 的数值范围、MLA 的 NoPE、AttnRes 的伪查询、LatentMoE 的三个补丁互相依赖，单独拆一项未必还能保持同样的训练稳定性。
- **深度方向的读取不是免费的**：每层多一次跨层注意力与一个伪查询参数，服务侧要专门做融合核；块表示仍要跨 stage 传。
- **稀疏度把系统复杂度推到前台**：896 专家 / 16 激活要求 MoonEP 这样的静态形状负载均衡，否则逐层 host 同步与显存碎片会吃掉收益。
- **收益无法归因**：2.5× 是架构、数据、配方的合计，论文没有给 KDA / AttnRes / LatentMoE 各自贡献多少。

---

## 方法

### 符号表

| 符号 | 含义 | 维度 / 取值 |
| --- | --- | --- |
| $L,l,d$ | 层数 / 层下标 / hidden 维度 | $L=93$；$d=7168$ |
| $d_k,d_v$；$q_t,k_t,v_t$ | KDA 单头 key / value 维度；query / key / value | $q_t,k_t\in\mathbb{R}^{d_k}$，$v_t\in\mathbb{R}^{d_v}$；维度未给数值 |
| $\ell$ | LatentMoE 潜空间宽度 | 3,584（0.5 倍 hidden） |
| $d_c,d_R,c_t,W_c$ | MLA 的 KV 潜维度 / 解耦 RoPE key 维度 / 潜向量 / 压缩投影 | $c_t=W_cx_t$；$W_c$ 形状原文未给；K3 全 NoPE，不存 $d_R$ |
| $n_h,d_h$；$W_o,W_{KR},W_{UK},W_{UV}$ | 头数 / 单头维度；输出投影与 MLA 的 RoPE key、K/V 上投影 | 数值与形状原文未给 |
| $h_l$ | 第 $l$ 层残差流表示 | 原文未显式给；按上下文为 $\mathbb{R}^{d}$ |
| $x_t,\tilde o_t,y_t$ | KDA 的输入 hidden / 未门控输出 / 门控输出 | $x_t\in\mathbb{R}^{d}$；$\tilde o_t\in\mathbb{R}^{d_v}$；$y_t\in\mathbb{R}^{d}$ |
| $S_t$ | KDA 第 $t$ 步循环状态 | $\mathbb{R}^{d_k\times d_v}$ |
| $\alpha_t$ | KDA 逐通道保留（遗忘的补）系数 | 一般 $\in(0,1)^{d_k}$；K3 后 $\in(e^{-5},1)^{d_k}$ |
| $\beta_t$ | KDA 写入强度 | 每头标量，$\in(0,1)$ |
| $g_t^h$ | 第 $h$ 头逐通道 log-decay | $\in(g_{\min},0)^{d_k}$ |
| $g_{\min}$, $A^h$ | log-decay 下界 / 每头可学 log-scale | $-5$；$A^h$ 形状原文未给，按上下文为标量，初始 0 |
| $z_t^h$ | 低秩投影得到的逐通道 decay logit | $\mathbb{R}^{d_k}$ |
| $W_q^h,W_k^h,W_v^h,W_\beta^h,W_\alpha^\downarrow,W_\alpha^\uparrow,b_\alpha^h$ | Eq 2 的 q/k/v/$\beta$ 投影、decay 低秩投影与偏置 | 形状原文未给；$z_t^h=W_\alpha^\uparrow W_\alpha^\downarrow x_t+b_\alpha^h$ |
| $C,\gamma^{i\to j}_{[t]},\Gamma^{1\to C}_{[t]},\Gamma^{i\to C}_{[t]}$ | 块长 / 块内累计衰减 / 从块首到位置 $r$ 的累计衰减按行堆叠 / 从位置 $i$ 到块末的累计衰减按行堆叠 | $C$ 未给数值；$\gamma^{i\to j}_{[t]}=\prod_{r=i}^{j}\alpha^{r}_{[t]}$；两个 $\Gamma$ 均为 $\mathbb{R}^{C\times d_k}$ |
| $S_{[t]},Q_{[t]},K_{[t]},O_{[t]},A_{[t]}$ | 第 $t$ 块的进入状态 / 堆叠 query / 堆叠 key / 堆叠输出 / 块内因果打分矩阵 | $S_{[t]}\in\mathbb{R}^{d_k\times d_v}$；$Q_{[t]},K_{[t]}\in\mathbb{R}^{C\times d_k}$；$O_{[t]}\in\mathbb{R}^{C\times d_v}$；$A_{[t]}\in\mathbb{R}^{C\times C}$ |
| $U_{[t]},W_{[t]},\tilde V_{[t]}$ | UT 变换输出 / 伪 value | $U_{[t]},\tilde V_{[t]}\in\mathbb{R}^{C\times d_v}$；$W_{[t]}\in\mathbb{R}^{C\times d_k}$；$\tilde V_{[t]}=U_{[t]}-W_{[t]}S_{[t]}$ |
| $w_l,\phi$ | AttnRes 伪查询 / 打分函数 | $w_l\in\mathbb{R}^{d}$；$\phi(q,k)=\exp(q^{\top}\operatorname{RMSNorm}(k))$ |
| $k_i,v_i$；$b_n,b_n^i$；$N$ | 来源 key/value；块表示 / 部分和；块数 | $k_i=v_i\in\mathbb{R}^{d}$；$i=0$ 是 embedding；$N=8$（7 个满块 12 层 + 末块 9 层） |
| $f_i,\alpha_{i\to l},h_1,\mathcal{B}_n,S$ | 第 $i$ 层输出 / 第 $l$ 层对来源 $i$ 的权重 / token embedding / 第 $n$ 块的层集合 / 每块层数（$S$ 与 KDA 状态 $S_t$ 重名） | $f_i(h_i)$ 为第 $i$ 层输出；$h_1$ 是 embedding；$S=L/N$ |
| $N_s,\mathcal{T}_k(x)$ | 共享专家数 / 选中专家集 | 2；$\lvert\mathcal{T}_k\rvert=16$ |
| $E_i^{\text{routed}}$, $E_j^{\text{shared}}$ | 路由 / 共享专家 FFN | 路由专家 intermediate 3,072 |
| $p_i$（Eq 13 写作 $p_{i,j}$） | 路由专家混合权重 | 由 Eq 13 在选中集上、用原始分数归一化 |
| $W_\downarrow$, $W_\uparrow$ | 潜空间下 / 上投影 | $d\to\ell$ / $\ell\to d$ |
| $x$, $z$, $u$, $y$ | LatentMoE 输入 / 潜空间表示 / 聚合结果 / 层输出（Eq 6/7 的 $y_t$ 是注意力输出） | $z,u\in\mathbb{R}^{\ell}$；$x,y\in\mathbb{R}^{d}$ |
| $W_g$；$W_u$；$\beta_1,\beta_2$ | 注意力输出门 / SiTU 上分支 / 平滑上限 | 两处 $W_g$ 同名但不同矩阵；$\beta_1=4$，$\beta_2=25$ |
| $W_r$, $s_i$, $s_{:,j}$ | 路由打分投影 / 第 $i$ 个 token 的原始分数 / batch 内给专家 $j$ 的分数列 | 形状原文未给；$s_i=\operatorname{Sigmoid}(W_rx_i)$ |
| $b_j,\hat b_j,\alpha^{(t)}$ | 专家路由偏置 / Eq 14 的下一步候选偏置 / 每 token 的 cutoff（Top-$(k+1)$ 第 $k+1$ 名） | 偏置只进选择；cutoff 为逐 token 标量 |
| $m,q,n,k,B$ | batch token 数 / 目标负载 / 专家数 / 激活数 / 直方图 bin 数 | $q=mk/n$；896 / 16；$B=1000$ |
| $r_{\text{opd}},\pi_{\text{teacher}}^{(d,e)},\pi_\theta,R_{\max}$ | MOPD 奖励 / 教师 / 学生 / 裁剪上限 | $d$ 领域（与 hidden 维度 $d$ 重名），$e$ 推理档位；$R_{\max}$ 未给数值 |
| $\lambda,\tau,\sigma,\ell_0,b_0$ | 部分 rollout 比例 / 预算倍数 / 冗长倍数 / 初始冗长 / 初始预算 | 标量；原文未给数值 |
| $W_{E3},L_{\mathrm{LK}},\mathrm{sg}(\cdot)$ | EAGLE-3 融合投影 / 负对数接受率损失 / stop-gradient | $W_{E3}$ 初始化为 $[0\ 0\ I]$ |
| $\mathcal{V},V$；$p,q$ | 词表集合 / 词表大小（Eq 10 的 $V$ 另指 AttnRes 的 value 矩阵，原文重名）；LK 损失中的 target / draft 下一 token 分布（与路由权重 $p_i$ 重名） | $V=160\mathrm{K}$；$p,q$ 长度 $V$、温度 1 |

### 前置知识：读懂本节所需的背景

以下五条是 §2 直接调用、但没有从头定义的机制；标「本笔记补充（前置）」的内容来自前作或通用文献，不是 K3 的贡献。K3 有简述的小节已注明。

**① delta rule 与 KDA**（DeltaNet / Gated DeltaNet；K3 §2.1.1 的 Eq 1–2 给出递推与参数化）。delta rule 写入新键值前先沿当前 key 方向擦掉旧关联；GDN 再加「每头一个标量」衰减；KDA 把标量换成 $d_k$ 维逐通道向量。直觉：逐通道 $\alpha$ 让不同 key 通道以不同速度遗忘；代价是每个头要产生 $d_k$ 个衰减率而不是 1 个——本笔记补充（前置）。

```math
\begin{aligned}
\text{DeltaNet:}\quad & S_t=\left(I-\beta_t k_t k_t^{\top}\right)S_{t-1}+\beta_t k_t v_t^{\top},\\
\text{GDN / KDA:}\quad & S_t=\left(I-\beta_t k_t k_t^{\top}\right)\operatorname{Diag}(\alpha_t)S_{t-1}+\beta_t k_t v_t^{\top},\quad \alpha_t\in\mathbb{R}\ \text{(GDN)},\ \alpha_t\in\mathbb{R}^{d_k}\ \text{(KDA)}.
\end{aligned}
```

**② 分块与 UT/WY 变换**（Kimi Linear；K3 给出 Eq 3/4 的形式，UT 变换的推导交给 Kimi Linear）。直觉：逐 token 递推在 GPU 上只能串行，所以把序列切成 $C$ 个 token 的块：块间仍串行、只传 $S_{[t]}$；块内把全部因果交互写成一次掩码矩阵乘。每步转移是 $I-\beta_t k_t k_t^{\top}$ 的 rank-1 修正；WY/UT 变换把这些修正打包成 $W_{[t]}$、$U_{[t]}$（由 $C\times C$ 下三角方程前向替换解出，避免显式求逆），于是块末状态写成 $S_{[t+1]}=\operatorname{Diag}(\gamma^{C}_{[t]})S_{[t]}+(\Gamma^{i\to C}_{[t]}\odot K_{[t]})^{\top}(U_{[t]}-W_{[t]}S_{[t]})$，块内输出是 Eq 4 的 $A_{[t]}\tilde V_{[t]}$；衰减通过逐行缩放 $K$ 吸收（$K/\Gamma$）——本笔记补充（前置），完整推导见 Kimi Linear §3.1。注意这里的 $\Gamma^{i\to C}_{[t]}$ 与 K3 Eq 3 的 $\Gamma^{1\to C}_{[t]}$ 不是同一个矩阵：前者第 $i$ 行是 $\gamma^{i\to C}_{[t]}$（从位置 $i$ 衰减到块末），后者第 $r$ 行是 $\gamma^{1\to r}_{[t]}$（从块首衰减到位置 $r$）。

**③ MLA 的 KV 低秩压缩**（DeepSeek-V2；K3 §2.1.2 只重述结论）。直觉：每 token 的 KV 压成低维 latent，算注意力时再上投影重建；所有头共享同一份 latent，因此是 MQA 式缓存——本笔记补充（前置）。

```math
c_t=W_cx_t\in\mathbb{R}^{d_c},\qquad k_t^{R}=\mathrm{RoPE}(W_{KR}x_t)\in\mathbb{R}^{d_R};\qquad k_t=W_{UK}c_t,\quad v_t=W_{UV}c_t.
```

推理只缓存 $c_t$ 与（标准 MLA 的）RoPE key $k_t^{R}$，每 token KV cache 从 $2n_hd_h$ 降到 $d_c+d_R$，代价是多做上投影；K3 全 NoPE，只缓存 $c_t$，位置由前面的 KDA 层提供。

**④ Muon 的动量 + Newton–Schulz 正交化**（Muon；K3 §2.5 沿用 [112, 147] 的 per-head 变体）。先累积动量，再用 Newton–Schulz 迭代把动量矩阵近似正交化（奇异值拉平到 1），最后按正交化结果更新：$M_t=\mu M_{t-1}+G_t$，$O_t=\operatorname{NS}(M_t)\approx UV^{\top}$（$M_t=U\Sigma V^{\top}$），$W_t=W_{t-1}-\eta O_t$；NS 迭代 $X\leftarrow aX+b(XX^{\top})X+c(XX^{\top})^{2}X$，$(a,b,c)=(3.4445,-4.7750,2.0315)$，通常 5 步；K3 另用 0.1 的 weight decay（§3.3）。直觉：只保留更新方向、丢掉奇异值大小，避免少数大奇异值主导——本笔记补充（前置）。

**⑤ MoE 的 Top-k 路由与无辅助损失均衡**（K3 §2.3.3 给了 Eq 13/14，这里只补背景）。每 token 用 sigmoid 打分，加专家偏置后取 Top-k；偏置只参与选择、不参与混合权重：$s_i=\operatorname{Sigmoid}(W_rx_i)$，$\mathcal{T}_i=\operatorname{argtopk}(s_i+b)$，$p_{i,j}=s_{i,j}/\sum_{r\in\mathcal{T}_i}s_{i,r}$。直觉：$b_j$ 只改「分数线」、不改「录取权重」。DeepSeek-V3 式原版用 $b_j\leftarrow b_j+\gamma\operatorname{sign}(\bar\ell-\ell_j)$ 小步调；K3 改成 Eq 14 的一步分位解——本笔记补充（前置）。

### 数据流：一个 block 里信息怎么走

输入先过 token embedding；图像与视频经 MoonViT-V2 → MLP 投到共享 embedding。主干 93 层 = 23 个「3×(KDA + LatentMoE) + 1×(Gated MLA + LatentMoE)」块 + 末尾 1 层 MLA。每层开头不是简单相加，而是用 AttnRes 从「embedding + 前序块表示 + 本块已算出的部分和」里取一次加权和；KDA 或 MLA 的输出经全秩输出门后进入 Stable LatentMoE——2 个全宽共享专家 + 16 个潜空间路由专家，聚合后再升维回模型宽度。

![Figure 2：Kimi K3 架构](assets/fig2-architecture.png)

*Figure 2（原文 p3，CC BY-NC-ND 4.0）：右侧为主干，每个 block = 3×(KDA + Stable LatentMoE) + 1×(Gated MLA + Stable LatentMoE)；左侧上为 Stable LatentMoE，左侧下为 KDA，右下为 MoonViT-V2 视觉通路。*

### KDA：delta rule 加逐通道遗忘（原文 Eq 1、Eq 2，p4）

```math
S_t = \left(I-\beta_t k_t k_t^{\top}\right)\operatorname{Diag}(\alpha_t)S_{t-1}+\beta_t k_t v_t^{\top},
\qquad \tilde{o}_t = S_t^{\top} q_t
```

**逐项读法**：状态先按通道乘遗忘系数 $\alpha_t$，再减去「沿当前 key 方向的分量」（delta rule 的写入修正），最后写入 $\beta_t k_t v_t^{\top}$；输出是状态对 query 的投影。$\alpha_t$ 逐通道（$d_k$ 维），$\beta_t$ 是每头标量。$\operatorname{Diag}(\alpha_t)$ 乘在状态的行方向（每个 key 通道一行），而 $(I-\beta_t k_t k_t^{\top})$ 才是真正的「擦除」——这个顺序使状态转移依赖当前 token，这也是 K3 的跨设备并行（KCP，§5.1.2）必须合成「累计转移」、不能把各段状态直接相加的原因。各量来源见 Eq 2：q/k 过 ShortConv+Swish 再 L2Norm，v 只过 ShortConv+Swish，$\beta_t^h=\operatorname{Sigmoid}(W_\beta^hx_t)$，$z_t^h=W_\alpha^{\uparrow}W_\alpha^{\downarrow}x_t+b_\alpha^h\in\mathbb{R}^{d_k}$。ShortConv 给局部上下文，L2Norm 控 key 范数，低秩投影比直接学 $d_k$ 维门控省参数。

### 分块并行：块间递推、块内矩阵乘（原文 Eq 3、Eq 4，p4）

把序列切成 $C$ 个 token 的块，$S_{[t]}$ 是进入块 $t$ 的状态；块内位置 $i$ 到 $j$ 的累计衰减是 $\alpha$ 的连乘（Eq 3）：
```math
\gamma^{i\to j}_{[t]}:=\prod_{r=i}^{j}\alpha^{r}_{[t]},\qquad \gamma^{r}_{[t]}:=\gamma^{1\to r}_{[t]},\qquad
\Gamma^{1\to C}_{[t]}=\left[\gamma^{1}_{[t]},\dots,\gamma^{C}_{[t]}\right]^{\top}\in\mathbb{R}^{C\times d_k}
```
**逐项读法**：$\gamma^{i\to j}_{[t]}$ 是块内两个位置之间的累计衰减，$\Gamma^{1\to C}_{[t]}$ 把每个位置的累计衰减按行堆叠，供 Eq 4 逐行缩放 Q/K。UT 变换给出 $U_{[t]},W_{[t]}$ 与伪 value $\tilde V_{[t]}:=U_{[t]}-W_{[t]}S_{[t]}$，于是块内所有输出一次算完（Eq 4）：

```math
\begin{aligned}
A_{[t]}&=\operatorname{Tril}\!\left[\left(Q_{[t]}\odot\Gamma^{1\to C}_{[t]}\right)\left(K_{[t]}/\Gamma^{1\to C}_{[t]}\right)^{\top}\right],\\
O_{[t]}&=\underbrace{\left(\Gamma^{1\to C}_{[t]}\odot Q_{[t]}\right)S_{[t]}}_{\text{inter-chunk}}+\underbrace{A_{[t]}\tilde V_{[t]}}_{\text{intra-chunk}}.
\end{aligned}
```

**逐项读法**：$\operatorname{Tril}$ 保留下三角（含对角线，因为每个输出读「当前 token 更新后」的状态）。第一项从前序块继承状态，第二项做块内因果交互；$U,W$ 把块内每步 rank-1 转移累积成一个矩阵，不必逐位置递推。代价是 $1/\Gamma$ 会放大 key，这正是下一个改动要处理的数值问题。

### 有界衰减：让对角线 tile 也能走 Tensor Core（原文 Eq 5，p5）

Kimi Linear 的 log-decay 是 $g_t^h=-e^{A^h}\operatorname{Softplus}(z_t^h)\in(-\infty,0)^{d_k}$，无下界；分块时若把块再切成 16-token tile，非对角 tile 能走 Tensor Core，对角 tile 仍需逐位置对计算。K3 换成有界缩放 sigmoid：

```math
g_t^{h}=g_{\min}\operatorname{Sigmoid}\!\left(e^{A^{h}}z_t^{h}\right)\in(g_{\min},0)^{d_k},
\qquad \alpha_t^{h}=\exp(g_t^{h})\in(e^{g_{\min}},1)^{d_k}
```

**逐项读法**：$A^{h}$ 是每头可学 log-scale（初始 0），$g_{\min}=-5$。于是 $\alpha>e^{-5}\approx6.7\times10^{-3}$，16-token tile 累计 log-decay 落在 (−80,0)，倒数缩放因子小于 $e^{80}$，留在 BF16 内——对角线 tile 也能走稠密 Tensor Core 矩阵乘。代价是单步遗忘率有下界，无法表达「一步几乎清空状态」。

### 输出门：KDA 与 Gated MLA（原文 Eq 6、Eq 7，p5）
```math
\text{KDA:}\quad y_t=W_o\left[\operatorname{Sigmoid}(W_gx_t)\odot\operatorname{RMSNorm}(\tilde{o}_t)\right],
\qquad
\text{Gated MLA:}\quad y_t=W_o\left[\operatorname{Sigmoid}(W_gx_t)\odot\tilde{o}_t\right]
```

**逐项读法**：门是逐通道、输入相关、满秩的 $W_gx_t$，让每个 token 自己决定从注意力读回多少通道；K3 把 KDA 原来的低秩门换成满秩门（§2.1.1 末）。MLA 侧的关键变化是**所有层用 NoPE**（相对 K2/K2.5，沿用 Kimi Linear 的混合设计）：不加显式位置编码，位置与近因信息由 KDA 层提供，MLA 只做全局内容交互；扩上下文因此不用重调 RoPE base 或 YaRN，标准 MLA 的解耦 RoPE key 也不存在（前置③）。训练时注意力输出保持 FP32（修正 flash attention 的偏置舍入误差），代价是输出 tile 片上占用翻倍，训练核与 KV staging buffer 重叠。

### Attention Residuals：把注意力搬到深度方向（前作 [58]；原文 Eq 8–10，p6）

**归属**：AttnRes 出自 Kimi Team 的前作 *Attention Residuals*（预印本，2026，原文引用 [58]），不是 K3 的贡献。原文 §2.2 把它接到 93 层主干上并给出完整定义；§5.4.2 的 Block AttnRes 也标 [58]，$N\approx 8$ 的经验同样来自该前作。下面按原文 Eq 8–10 复述其形式。

```math
k_i=v_i=\begin{cases}h_1, & i=0\\ f_i(h_i), & 1\le i\le l-1\end{cases},\qquad
\alpha_{i\to l}=\frac{\phi(q_l,k_i)}{\sum_{j=0}^{l-1}\phi(q_l,k_j)},\qquad
h_l=\sum_{i=0}^{l-1}\alpha_{i\to l}\,v_i
```

**逐项读法**：第 $l$ 层用可学伪查询 $q_l=w_l$ 对所有前序表示做 softmax 注意力；key 与 value 都取各层输出 $f_i(h_i)$，第 0 个是 embedding $h_1$。$\phi(q,k)=\exp(q^{\top}\operatorname{RMSNorm}(k))$；RMSNorm 防止输出幅值大的层垄断权重。全量形式是 $O(L^{2}d)$ 算术，层数不到 100 时可承受；真正瓶颈是 $O(Ld)$ 激活驻留与流水线跨 stage 通信。因此实际用 **Block AttnRes**：把 L 层切成 $N=8$ 块，93 层 = 7 个满块 × 12 层 + 末块 9 层（原文称 `partial final block`），块内输出求和成 $b_n=\sum_{j\in\mathcal{B}_n}f_j(h_j)$，$b_n^{i}$ 是块内前 $i$ 层部分和，并令 $b_0=h_1$ 把 embedding 也算一个来源（共 9 个来源）。第 $n$ 块第 $i$ 层的 value 矩阵是（Eq 10）：
```math
V=\begin{cases}
\left[b_0,b_1,\dots,b_{n-1}\right]^{\top}, & i=1\ \text{(first layer)}\\[2pt]
\left[b_0,b_1,\dots,b_{n-1},b_n^{i-1}\right]^{\top}, & i\ge2\ \text{(subsequent layers)}
\end{cases}
```

**逐项读法**：块第一层只能看前序块；从第二层起把本块前 $i-1$ 层的部分和也作为一个来源，既有块级粗读、又不丢块内已算出的信息。key 与权重仍按 Eq 8/9，最后输出层聚合全部 $N$ 个块表示。显存与通信从 $O(Ld)$ 降到 $O(Nd)$，推理时块间并行结果可用 online softmax 与块内顺序部分和合并。

### Stable LatentMoE：潜空间路由与三个补丁（原文 Eq 11–14，p7–9）

**归属**：把路由专家放进窄潜空间本身来自前作 LatentMoE（原文引用 [32]）；RMSNorm、SiTU-GLU 与 Quantile Balancing 是 K3 的三个稳定化改动。下面按原文 Eq 11–14 复述。

路由路径是 $x\to z=W_\downarrow x\in\mathbb{R}^{\ell}$（$\ell=3584$）→ 选中的 16 个专家在潜空间计算 → 加权聚合 $u$ → $W_\uparrow$ 映回 $d$ 维；两个共享专家走全宽路径（Eq 11）：
```math
u=\sum_{i\in\mathcal{T}_k(x)} p_i E_i^{\text{routed}}\left(W_\downarrow x\right),
\qquad y=\sum_{j=1}^{N_s}E_j^{\text{shared}}(x)+W_\uparrow\operatorname{RMSNorm}(u)
```

**逐项读法**：路由专家只在 $\ell$ 维里算，聚合后先 RMSNorm 再升维，与两个全宽共享专家的输出相加。RMSNorm 是相对原版 LatentMoE 的第一个补丁——原版直接升维，$u$ 的尺度会随「选中了谁、权重多大」漂移，归一化后路由分支对尺度不敏感；作者称它稳定提升验证损失与下游指标（未给消融数字）。第二个补丁是 **SiTU-GLU**：把 SwiGLU 的两个无界因子都套上平滑上限 $\beta\tanh(\cdot/\beta)$（Eq 12）。
```math
\operatorname{SiTU\text{-}GLU}(x)=\left[\beta_1\tanh\!\left(\frac{W_g x}{\beta_1}\right)\odot\operatorname{Sigmoid}(W_g x)\right]\odot\left[\beta_2\tanh\!\left(\frac{W_u x}{\beta_2}\right)\right]
```

**逐项读法**：门分支保留 sigmoid，但把线性因子换成受 $\beta_1$ 限制的缩放 tanh；上分支受 $\beta_2$ 限制。$\beta_1=4$、$\beta_2=25$ 时逐坐标有 $\lvert y\rvert\le\beta_1\beta_2=100$（附录 B Eq 19），原点附近 $\beta\tanh(z/\beta)=z+O(z^{3}/\beta^{2})$（Eq 18），与 SwiGLU 一阶一致、$\beta\to\infty$ 时逐点退化；和硬截断的区别是饱和边界外仍有非零梯度。

第三个补丁是 **Quantile Balancing**（QB）。先看路由本身（Eq 13）：每 token 用 sigmoid 打分，加偏置后取 Top-k；偏置只进选择、不进权重：
```math
s_i=\operatorname{Sigmoid}(W_rx_i),\qquad
\mathcal{T}_i=\operatorname{argtopk}(s_i+b),\qquad
p_{i,j}=\frac{s_{i,j}}{\sum_{r\in\mathcal{T}_i}s_{i,r}},\quad j\in\mathcal{T}_i
```

**逐项读法**：$p_{i,j}$ 只在选中集 $\mathcal{T}_i$ 上、用原始分数 $s$ 归一化；$b$ 完全不出现，所以调 $b$ 不改混合权重、也不改 router 梯度。原版无辅助损失方法用固定步长 sign 更新调 $b$，896 专家时收敛慢、易震荡；QB 换成一步分位解（Eq 14）：

```math
\hat{b}_j^{(t+1)}\leftarrow-\operatorname{quantile}_{1-k/n}\!\left(s_{:,j}-\alpha^{(t)}\right),
\qquad b^{(t+1)}\leftarrow\hat{b}^{(t+1)}-\operatorname{mean}\!\left(\hat{b}^{(t+1)}\right)\mathbf{1}
```

**逐项读法**：对每个专家 $j$，取「本 batch 所有 token 上、它相对各自 cutoff 的 margin」的 $(1-k/n)$ 分位数，取负作为新偏置；再减均值（不影响 Top-k，只固定平移）。cutoff 来自 Top-$(k+1)$ 的第 $k+1$ 名，不用另算 token 侧分位数；更新只在下一步生效，不能用本 batch 自己的偏置路由自己。sign 只保留负载误差方向，QB 直接跳到同一对偶目标的精确坐标最优，所以没有学习率类超参。工程上落地的是**直方图估计**（附录 D）：统计量是「让专家 $j$ 正好落在 token cutoff 上所需的偏置」$r_{i,j}=\alpha_i-s_{i,j}$，范围被 sigmoid 值域与当前偏置夹住；每 rank 本地 scatter-add 进 $n\times B$ 计数矩阵，每层、每 step 只做一次 $nB$ 个整数的 all-reduce，再从合并计数取分位并线性插值。$B=1000$ 时误差不超过 bin 宽（原文说至多几个 $10^{-3}$），通信量不到「每 micro-batch 交换原始 margin」的 1%；计数可加，所以估的是全局 batch 分位数，不是各 rank 分位数的平均。

### 原生视觉与 Per-Head Muon

- **MoonViT-V2 从零训练**（相对 K2.5 的最大改动）：K2.5 用 SigLIP 对比预训练权重初始化视觉塔，K3 改成纯 next-token prediction 从零训练。理由不是效果而是稳定性：接预训练编码器后联合优化不稳，SigLIP 初始化的 MoonViT-3D 梯度范数持续更高、频繁尖峰，从零训练的 MoonViT-V2 全程平稳（Figure 6）；作者称视觉评测上与 SigLIP 初始化基线打平。
- **视觉通路**：27 层、约 0.4B 参数、RMSNorm、线性与注意力投影全部去 bias；图像与视频共享参数，注意力分解为帧内空间 + 帧间时间，时间维再池化；进 LLM 前做 2×2 pixel-shuffle（视觉 token 数降 4×），从而在 1M 上下文里装下最大 3584×3584 的输入。
- **Per-Head Muon**（原文把 per-head 变体标注为 [112, 147]）：前置④的 NS 正交化原本作用在整块 Q/K/V 投影上，等于把所有头当成一个耦合块，动量尺度大的头会主导共享更新方向。K3 沿用按头切分动量矩阵、逐头正交化的做法，既均衡各头更新尺度，也因「瘦长块」让 NS 迭代更便宜（§2.5）。

### 后训练：9 个专家合并回一个模型（原文 Eq 15、Eq 16，p14）

SFT 用前代 Kimi 模型合成 agentic 轨迹，统一用 XTML 模板序列化（`[open]/[sep]/[close]` 替代尖括号，`[end_of_msg]` 作停止符）。RL 不为单任务训专用模型，而是三大域（general / general agents / coding agents）× 三档推理努力（low / high / max）= 9 个专家。原文只说策略优化沿用 K2.5 的算法、未在本节给目标式；通常这类做法是同一 prompt 采 K 条、用组内相对回报作优势（GRPO 式，本笔记补充（前置））。最后用 MOPD 合并：

```math
r_{\text{opd}}^{d}(y_t\mid e,x,y_{<t})=\operatorname{clip}\!\left(\operatorname{sg}\!\left(\log\frac{\pi_{\text{teacher}}^{(d,e)}(y_t\mid x,y_{<t})}{\pi_{\theta}(y_t\mid e,x,y_{<t})}\right),-R_{\max},R_{\max}\right)
```

**逐项读法**：$d$ 是教师所属领域，$e$ 是推理档位；教师条件在 $(d,e)$ 上，学生只条件在 $e$ 上；$d$ 不出现在学生侧，原文没有进一步说明合并后的学生如何区分领域，按式子只能确认档位是显式条件。学生在当前策略下采样 token，教师对同一 token 的对数概率比作为稠密奖励；$\operatorname{sg}$ 切断奖励对概率的梯度，裁剪防止个别 token 的优势信号过大。作者试过更细的 top-k 蒸馏目标，收敛速度与最终性能都没看到明显收益。部署侧：专家权重 MXFP4、激活 MXFP8，注意力/潜空间投影/共享专家/路由等非专家模块保持高精度；QAT 覆盖 SFT 与 RL 全程，rollout 与训练用同一量化方案以消除训练-推理失配。草稿模型把预训练就有的 MTP 层微调成 EAGLE-3 草稿头，输入融合第 1、4、最后一个 AttnRes 块的三级特征，投影矩阵初始化为 $[0\ 0\ I]$，训练时展开 7 步，损失直接用接受率的负对数（Eq 16）：
```math
\mathcal{L}_{\mathrm{LK}}=-\log\sum_{x\in\mathcal{V}}\min\left(p(x),q(x)\right)
```

**逐项读法**：$p$ 是目标模型的下一 token 分布，$q$ 是草稿头的分布；$\sum_x\min(p,q)$ 正是无损投机采样的逐 token 接受率，取负对数就是直接优化它，而不是优化 KL 替代目标。$p,q$ 都在温度 1 下取、不加辅助的 ground-truth 交叉熵项。直觉：草稿头先猜若干 token，目标模型一次并行验证，被接受的前缀就不必逐 token 重算。

RL 的两个配套机制值得单独记：**部分 rollout** 不等全部完成，完成比例到 $\lambda$ 就暂停生成、进入策略优化，未完成的轨迹入队下一轮续跑（靠沙箱恢复），因此单条长轨迹会跨多个迭代，靠 per-token 正则把更新限制在局部邻域来容忍极端 off-policy；**预算与裁判** 给每个问题一个冷启动模型估的初始预算 $b_0(x)$，总预算超过 $\tau\cdot b_0(x)$ 的轨迹奖励置 −1，不可验证任务则用锦标赛式二元比较，裁判必须走「读产物 → 生成 rubric → 逐条打分 → 记进 scorepad」的固定协议，并用「输出长度超过 $\sigma\cdot\ell_0$ 直接判负」抑制靠啰嗦刷分。

### 与已有方法的结构差异

| 环节 | 常见做法 | K3 的做法 | 代价 |
| --- | --- | --- | --- |
| 序列建模 | 全注意力，或纯线性注意力 | 3:1 的 KDA + Gated MLA，MLA 全 NoPE | 需要维持两种状态的生命周期 |
| 位置编码 | RoPE / YaRN 外推 | 位置由 KDA 衰减门隐式携带 | 位置机制与状态数值范围绑定 |
| 深度连接 | 固定残差相加 | AttnRes / Block AttnRes 跨层检索 | 每层多一次读取与伪查询 |
| 专家宽度 | 专家吃满 hidden | 专家在 3584 维潜空间计算 | 链式矩阵乘需归一化与有界激活 |
| 负载均衡 | auxiliary loss 或 sign 更新 | Quantile Balancing 一步分位解 | 需要直方图统计与 all-reduce |

延伸阅读（不影响本节公式）：Kimi Linear 的 UT 推导见 [对应笔记](../2510.26692-v2-kimi-linear/note.md)；MLA 见 DeepSeek-V2；Muon 的 NS 迭代见其原论文。

---

## 主要结果

**设置**（§6.1）：四大轴共 30+ 基准（Reasoning & Knowledge、Coding、Agentic、Vision）。K3 全部 max effort、temperature 1.0；基线也多为 max effort，只有 GPT-5.5 用 xhigh。单步任务 top-p 0.95，agentic 任务 top-p 1.0。编码任务在 Kimi Code / Claude Code / Codex 三种 harness 里跑，Terminal-Bench 报各模型跨 harness 的最好分；GDPval-AA、AA-Briefcase、τ3-Banking、Harvey、APEX、SciCode、AA-LCR、CritPt 等取自 Artificial Analysis、Vals AI 与官方榜，**不是本地复跑**。

下表按原文列序照抄 14 行（完整表 44 行；`—` 表示原文为空；粗体照抄原文，下划线即原文第二名未复制）：

| 基准 | Kimi K3 (max) | Claude Fable 5 (max, w/ fallback) | GPT-5.6 Sol (max) | Claude Opus 4.8 (max) | GPT-5.5 (xhigh) | GLM-5.2 (max) |
| --- | :-: | :-: | :-: | :-: | :-: | :-: |
| GPQA Diamond | 93.5 | 92.6 | **94.1** | 91.0 | 93.5 | 91.2 |
| CritPt | 23.4 | 28.6 | **32.3** | 20.9 | 27.1 | 20.9 |
| HLE-Full（无工具 / 有工具） | 43.5 / 56.0 | **53.3 / 63.0** | 44.5 / 58.0 | 49.8 / 57.9 | 41.4 / 52.2 | — |
| DeepSWE | 67.5 | 70.0 | **73.0** | 59.0 | 67.0 | 46.2 |
| Terminal-Bench 2.1 | 88.3 | 88.0 | **88.8** | 84.6 | 83.4 | 82.7 |
| FrontierSWE | 81.2 | **86.6** | 71.3 | 66.7 | 64.9 | 67.3 |
| SWE-Marathon | **42.0** | 35.0 | 39.0 | 40.0 | 14.0 | 13.0 |
| BrowseComp | **91.2** | 88.0 | 90.4 | 84.3 | 84.4 | — |
| GDPval-AA v2（Elo） | 1686 | **1747** | 1736 | 1593 | 1491 | 1510 |
| MCPMark-Verified | **94.5** | 87.4 | 92.9 | 76.4 | 92.9 | — |
| AutomationBench | **30.8** | 29.1 | 29.7 | 27.2 | 22.7 | 12.9 |
| OSWorld 2.0 | 58.3 | **66.1** | 62.6 | 55.7 | 49.5 | — |
| Math-Vision（无 / 有 Python） | 94.3 / 97.8 | 94.8 / **98.6** | **95.8** / 97.8 | 86.7 / 97.1 | 92.2 / 96.8 | — |
| ZeroBench-main pass@5（无 / 有） | **23.0** / 41.0 | **23.0** / **46.0** | 17.0 / 35.0 | 17.0 / 34.0 | 22.0 / 41.0 | — |

**结论**：

1. **总体位置是「落后两个闭源前沿、领先第二梯队」**：论文自己的读法（§6.1.4）是 GPQA 与前沿持平、研究级任务仍有差距；多数 agentic 套件第一，但 HLE 有/无工具都落后 Fable 与 GPT-5.6，CritPt 落后三家。所谓「consistently 领先 Opus 4.8 / GPT-5.5」在 Table 2/3 里有反例，引用时应写「多数基准领先」（反例清单见 `audit.md`）。
2. **coding/agent 是最强的一侧**：SWE-Marathon 42.0 比 Fable 5 高 7 点、FrontierSWE 81.2 第二、ProgramBench 77.8 全表第一；agentic 在 BrowseComp、DeepSearchQA、MCPMark、AutomationBench 等 8 个套件上第一（MCPMark-Verified 94.5）。
3. **研究级推理与知识工作是明确短板**：HLE-Full 43.5/56.0、CritPt 23.4，均低于 Fable 与 GPT-5.6；GDPval-AA v2 1686 排第三，OSWorld 2.0 58.3 低于 Fable 66.1 与 Sol 62.6。
4. **成本是卖点，但口径要看清**：BrowseComp 91.2 分对应 2.03 美元/任务，约为 GPT-5.6 Sol 的一半、Claude 系最大 effort 的十分之一量级；四个套件上 K3 都落在「分数-成本」前沿附近。KCB 2.0 的成本对比里 K3 跑在 Kimi Code、对手跑在 Claude Code，差值不能全归模型。
5. **一个必须一起读的口径**：BrowseComp 的 91.2 是在 300K token 触发上下文压缩下得到的；同段自述「用完整 1M、不做上下文管理时是 90.4%」，而 Figure 1 与 Table 2 只呈现 91.2。

---

## 边界与局限

**作者明确承认的**：

- 总体仍落后 Claude Fable 5 与 GPT-5.6 Sol；研究级推理（HLE、CritPt）、Elo 类知识工作、部分 computer-use 是明确短板（§6.1.4），内部基准的短板见 §6.2.1；安全评测是「能力下界」，结论绑定当前模型版本与评测覆盖（§6.2.2），WorldVQA 为第二。

**读者判断（论文无对应实验）**：

- **逐组件归因缺失**：2.5× 是「架构 + 数据 + 配方」的合计，无法判断 KDA / AttnRes / LatentMoE 各值多少；Figure 7 纵轴无刻度、未给拟合参数，不能精确复算。
- **长上下文评测覆盖有限**：全文检索 `needle`/`NIAH`/`RULER`/`haystack` 均无命中，1M 上下文只有 AA-LCR 与长程 agent 任务，没有独立的检索式诊断。
- **数据与算力不透明**：预训练 token 数、数据配比、集群规模、训练时长与成本全部未给；开源的是权重与部分基础设施代码，不是训练过程。权重地址本次不可达，发布格式与许可未验证。
- **内部基准与定性案例不可复核**：KCB 2.0、Coding Experience、Swarm、CLIF、KAET 等无公开数据与评分协议；芯片原型、科研复现、视频剪辑是单次展示，无对照、无重复。

---

## 与其他工作的关系

- **[Kimi Linear](../2510.26692-v2-kimi-linear/note.md)**（00132）：K3 的 KDA 直接来自它，3:1 混合比例也沿用它。K3 的两处实质改动是①把 log-decay 从无界负 Softplus 换成有界缩放 sigmoid（消除对角线 tile 的逐位置对计算），②输出门从低秩换成输入相关全秩。
- **Attention Residuals（[58]，2026 预印本）与 LatentMoE（[32]）**：K3 的跨层注意力与潜空间 MoE 分别来自这两篇前作；K3 的工作是把它们接到 93 层主干上（Block AttnRes，N=8），并在 LatentMoE 上加 RMSNorm、SiTU-GLU、Quantile Balancing 三个稳定化补丁。
- **[Kimi K2.5](../2602.02276-v2-kimi-k2.5/note.md)**（00156）：视觉通路（MoonViT 系列 + MLP projector、帧内/帧间分解、时间池化）与「按域训专家再合并」的后训练思路都承接 K2.5；最大差别是视觉编码器改为从零训练，以及用 MOPD 合并 9 个专家（K2.5 用的是 PARL 编排 + 冻结 subagent，两者不是同一机制）。
- **DeepSeek-V4 / [V4.1-Flash](../deepseek-v4.1-flash/note.md)**（00172 / 00191）：同一问题域（百万 token 上下文 + 大规模 MoE 训练/推理）。K3 走「KDA 固定状态 + 稀疏全局层」的混合注意力路线，与 KV cache 压缩路线不同；本笔记未读这两篇细节，只作定位。

<!-- 维护档案见同目录 audit.md（不随站点发布） -->
