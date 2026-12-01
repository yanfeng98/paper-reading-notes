# DeepSeekMoE: Towards Ultimate Expert Specialization in Mixture-of-Experts Language Models

## 来源信息

| 项 | 内容 |
| --- | --- |
| 标题 | DeepSeekMoE: Towards Ultimate Expert Specialization in Mixture-of-Experts Language Models |
| 作者 / 机构 | Damai Dai、Chengqi Deng、Chenggang Zhao、R.X. Xu、Huazuo Gao 等 17 人；第一单位 DeepSeek-AI，Dai 兼署北京大学、Zhao 兼署清华大学、Yu 兼署南京大学。`∗` 表示该工作**在 DeepSeek-AI 实习期间完成**，不是共同一作 |
| 来源 | [arXiv:2401.06066v1](https://arxiv.org/abs/2401.06066)（[PDF](https://arxiv.org/pdf/2401.06066v1)）；Subjects：cs.CL |
| 版本 | v1（2024-01-11 提交，33 页）；abs 页只有 `[v1]` 一条提交记录，没有后续版本 |
| 代码 / 模型 | 论文给出 [deepseek-ai/DeepSeek-MoE](https://github.com/deepseek-ai/DeepSeek-MoE)：代码 MIT，模型另用仓库里的 `LICENSE-MODEL`（Model Agreement）。2026-12-01 核验：仓库创建 2024-01-02、最后 push 2024-01-16；本笔记未运行代码 |
| 许可 | arXiv 页面为 `nonexclusive-distrib/1.0`，不是 CC 许可 |
| 阅读日期 | 2026-12-01 |

---

## 核心结论

一句话：**在不增加专家参数与激活计算的前提下，把每个 FFN 专家切成 $m$ 份、每 token 激活 $mK$ 份，再划出 $K_s$ 个永远激活的共享专家，就能把 MoE 的「分工」做细——2B 验证模型全面超过同 FLOPs 的 GShard 并逼近同为 16× FFN 的 dense 上界，16B 模型用约 40% 计算量追平 7B dense 模型。**

- **问题**：常规 MoE 的专家很少（原文举例 8 或 16），每个专家要同时容纳差异很大的知识（knowledge hybridity），不同专家又重复学习公共知识（knowledge redundancy），结果专家「不专」，达不到同容量 dense 上界。
- **核心想法**：（1）细粒度专家切分——专家变小 $m$ 倍、激活数变 $m$ 倍，组合空间从 $\binom{16}{2}=120$ 涨到 $\binom{64}{8}=4{,}426{,}165{,}368$；（2）共享专家隔离——$K_s$ 个专家对所有 token 无条件计算，把公共知识从路由专家里抽走。
- **怎么做到**：2B 验证配置里总专家参数仍等于 16 个标准 FFN、激活的专家参数仍等于 2 个标准 FFN（两个恒等式见方法节），所以两个改动都不加计算；代价是每个 token 要分发到更多专家，路由通信与设备负载均衡变难（16B/145B 的专家数为 66/132，总专家参数实际是 16.5×）。
- **关键结果**：2B / 100B token 受控实验里，DeepSeekMoE 在同一 4.3T FLOPs 预算下全面超过 GShard（Pile loss 1.808 vs 1.867，HellaSwag 54.8 vs 50.5，TriviaQA 16.6 vs 10.2）；16.4B / 2.8B 激活的模型以 40.5% FLOPs 追平 DeepSeek 7B、以 39.6% 追平 LLaMA2 7B；145B 初步结果用 28.5%（半激活版 18.2%）计算量追平 DeepSeek 67B。
- **定位**：这不是新的训练目标或系统论文，而是一次「MoE 参数怎么切、公共知识放哪里」的架构实验；它给出的骨架（细粒度路由专家 + 常驻共享专家）被 DeepSeek-V2/V3/V3.2/V4 一路沿用（本仓库 00236、00042、00133、00172 有对应笔记）。

---

## 问题

### MoE 的卖点与它的天花板

MoE 把 Transformer 里的 FFN 换成 $N$ 个结构相同的专家，每个 token 只激活 $K$ 个（Switch Transformer 用 top-1，GShard 用 top-2）。这样总参数可以远大于每 token 的计算量，是「加参数不加 FLOPs」的标准做法。但作者指出，现有 MoE 的专家分工并没有做到底：

- **知识混杂（knowledge hybridity）**：现有 MoE 实践用的专家很少（原文举例 8 或 16），一个专家会收到语义上非常分散的 token。它被迫用同一组参数拟合多种映射，梯度方向互相拉扯，单个专家的容量被摊薄，学到的知识难以被同时调用。
- **知识冗余（knowledge redundancy）**：不同专家收到的 token 都需要同一批公共知识（语法、常见事实、格式）。于是每个被激活的专家都学一遍公共部分，参数重复；更糟的是这部分容量本来可以用于差异化知识。

两者合起来的效果是：MoE 用掉了参数容量，却换不到相应的性能——作者把「同总专家参数、全部专家都激活」的 dense 模型当作 MoE 的**容量上界**（$N$ 个 FFN 的容量），认为现有 MoE 离这个上界还有距离，原因正是分工不够细、公共知识重复存。

### 本文的设定与前提

- **2B 消融里只改 FFN 的切分与路由**：对比模型共享同一语料与训练超参，MoE 模型总参数同为 2.0B、FLOPs 分 2.9T / 4.3T 两档，差异集中在专家怎么切、公共知识放哪。
- **2B 消融固定两个预算**：总专家参数 = 16 × 标准 FFN，激活的专家参数 = 2 × 标准 FFN。所有消融都在这个约束下比较，所以「更好」不是靠加参数或加计算换来的。
- **路由仍是 learned top-$K$ + softmax affinity**，没有换路由器类型；2B 与 16B 显式不丢 token（145B 未提），2B 的全部参数放在单张 GPU 上，16B 只用流水线并行、每层专家同设备，145B 才用专家并行。

因此本文回答的是一个很窄但很基础的问题：在同样的参数与 FLOPs 预算下，专家应该切多细、公共知识应该放在哪里。数据配比、训练目标与推理系统不是本文的研究对象；推理只给了单卡部署与一个未说明测量设置的速度数字。

---

## 核心想法

### 把专家切细，用「组合」换专业化

一个 FFN 的容量主要体现在中间隐层宽度上。作者的做法是把每个专家的中间维缩到 $\frac{1}{m}$，于是一个专家变成 $m$ 个更窄的专家；为了保持计算量，把每 token 激活的专家数从 $K$ 提到 $mK$。参数与计算都不变，变的是「一个 token 能用哪几种专家组合」。

组合数是这个改动最直观的收益。原文的例子：$N=16$、top-2 时只有 120 种激活组合；把每个专家切成 4 份后是 64 个专家、激活 8 个，组合数变成 44 亿。组合越丰富，token 越可能凑出一组「刚好适合自己」的子专家，而不是被塞进一个什么都学的大专家。

这里有一个容易忽略的等价关系：切分不是把知识「分块存」，而是把同一层 FFN 的**宽度**拆成多份、按 token 动态拼装。每个子专家仍然是一个完整的（窄）FFN，只是它负责的那部分映射更窄，梯度冲突更少。

### 把公共知识抽走，交给共享专家

第二个改动针对冗余：划出 $K_s$ 个专家，所有 token 都无条件通过它们，不参与路由；同时把路由侧激活数减掉 $K_s$，保持总算力不变。直觉是「公共部分固定、差异部分路由」——公共专家不必和任何 token 竞争，路由专家也不必再重复学公共知识，容量可以全部用于差异。

这条设计不是本文首创：作者明确说原型可追溯到 DeepSpeed-MoE，区别在于对方是从工程角度提出，本文是从算法角度（在固定算力下提升专家专业化）提出并做了受控验证。

### 一个走通的例子

Table 1 是最干净的对照：四个 MoE 模型总参数都是 2.0B，dense 基线只有 0.2B；DeepSeekMoE 与 GShard 的激活参数都是 0.3B、每 2K token 都是 4.3T FLOPs。DeepSeekMoE 用 1 个共享专家 + 63 个路由专家（每个 0.25× 标准 FFN，激活 7 个路由专家），GShard 用 16 个专家（激活 2 个）。结果 11 项指标全胜：HellaSwag 54.8 vs 50.5、PIQA 72.3 vs 70.6、ARC-challenge 34.3 vs 31.6、TriviaQA 16.6 vs 10.2、Pile loss 1.808 vs 1.867。同样是「0.3B 激活参数、4.3T FLOPs」，只是换了切分与共享方式；TriviaQA 的差距尤其大（+6.4），NaturalQuestions 为 5.7 vs 3.2。

### 代价

- **每 token 激活的专家更多**：以 2B 为例从 2 个变成 8 个；dispatch/combine 的通信量、kernel 启动与路由开销都会上升，而这些不在 FLOPs 账上（工程推断，原文未测量）。
- **专家更小，硬件效率下降**：单个专家的 GEMM 变窄，GPU 利用率变差。作者在 16B 时明确不再细分——0.25× 已到效率边界，「更大规模可以再用更细的粒度」（§5.1.2）。
- **负载均衡更难**：专家多、粒度细，路由更容易塌缩；专家分散到多设备后，不均衡会直接变成流水线气泡。145B 因此开了 device-level balance loss，而 2B 全部参数在单卡、16B 每层专家在同一设备，不需要这个损失。

---

## 方法

### 前置知识：通用 MoE 与负载均衡

标准 Transformer block 是「self-attention + 残差，FFN + 残差」（原文 Eq (1)–(2)；因为是标准残差结构，本笔记不复现）。MoE 把 FFN 换成专家集合，输出为：

原文 Eq (3)：

```math
\mathbf{h}_t^l=\sum_{i=1}^{N}g_{i,t}\operatorname{FFN}_i\left(\mathbf{u}_t^l\right)+\mathbf{u}_t^l
```

原文 Eq (4)：

```math
g_{i,t}=\begin{cases}s_{i,t}, & s_{i,t}\in\operatorname{Topk}\left(\{s_{j,t}\mid 1\le j\le N\},K\right),\\ 0, & \text{otherwise}\end{cases}
```

原文 Eq (5)：

```math
s_{i,t}=\operatorname{Softmax}_i\left({\mathbf{u}_t^l}^{T}\mathbf{e}_i^l\right)
```

**逐项读法**：$\mathbf{u}_t^l$ 是第 $l$ 层 attention 之后、进入 MoE 的 token 表示；$\mathbf{e}_i^l$ 是第 $i$ 个专家的 router 向量（原文称 centroid）；$s_{i,t}$ 是两者的内积过 softmax 得到的亲和度；$\operatorname{Topk}(\cdot,K)$ 取亲和度最高的 $K$ 个专家，只有这些专家的门控值保留为 $s_{i,t}$，其余置 0。于是每个 token 只算 $K$ 个专家，$\mathbf{h}_t^l$ 是「被选中专家的加权和 + 残差」。

**为什么需要负载均衡**：如果路由自由学习，模型会很快只偏爱少数专家（routing collapse），其余专家得不到训练；专家分到多设备时，某个设备过热还会拖慢整条流水线。Switch Transformer 等经典 MoE 用辅助损失抑制塌缩，形如 $\alpha N\sum_i f_iP_i$（本笔记补充（前置）；GShard 也用同类负载均衡项）：$f_i$ 是路由到专家 $i$ 的 token 比例，$P_i$ 是 router 分给它的平均概率，两者同高时惩罚最大，梯度会把概率从热门专家推走。DeepSeekMoE 沿用这个形状，只改成适配细粒度专家与设备分组的两版。

### 符号表

| 符号 | 含义 | 维度 / 取值 |
| --- | --- | --- |
| $l$ / $L$ | 层下标 / 总层数 | $1\le l\le L$ |
| $T$ | 序列长度（token 数） | 2K / 4K |
| $t$ / $i$ / $j$ | token / 专家 / 专家（求和哑元）下标 | $1\le t\le T$；$1\le i,j\le N$ 或 $mN$ |
| $d$ | hidden 维度 | 1280（2B）、2048（16B）、4096（145B） |
| $\mathbf{h}_t^{l-1}$ | 第 $l$ 个 block 的输入 | $\mathbb{R}^{d}$ |
| $\mathbf{u}_t^l$ | 第 $l$ 层 attention 输出，即 MoE 输入 | $\mathbb{R}^{d}$ |
| $\mathbf{h}_t^l$ | 第 $l$ 个 block 输出 | $\mathbb{R}^{d}$ |
| $\operatorname{Self-Att}(\cdot)$ / $\operatorname{FFN}(\cdot)$ | 自注意力 / 前馈网络 | 原文 Eq (1)–(2) |
| $N$ | 切分前的专家数（2B 对照由 1 共享 + 63 路由、0.25× 反推；原文只在组合例子中写 $N=16$） | 16 |
| $K$ | 切分前每 token 激活的专家数（激活专家参数 = $K$ 个 FFN） | 2 |
| $m$ | 细粒度切分倍数（2B 由 64 个专家反推） | 4（2B）；16B / 145B 原文只给专家总数与相对大小 |
| $K_s$ | 共享专家数 | 1 / 2 / 4 |
| $mN$ | 专家总数（含共享，原文记号） | 64 / 66 / 132 |
| $mK$ | 每 token 激活的专家总数（含共享，原文记号） | 8 / 8 / 16 |
| $N'$ | 路由专家数，$N'=mN-K_s$ | 63 / 64 / 128 |
| $K'$ | 激活的路由专家数，$K'=mK-K_s$ | 7 / 6 / 12 |
| $\mathbf{e}_i^l$ | 第 $i$ 个专家的 router 向量 | $\mathbb{R}^{d}$ |
| $s_{i,t}$ | token $t$ 对专家 $i$ 的亲和度 | 标量，softmax 后的概率 |
| $g_{i,t}$ | 稀疏门控值 | 选中为 $s_{i,t}$，否则 0 |
| $\operatorname{FFN}_i(\cdot)$ | 第 $i$ 个专家 | 中间维 $\frac{1}{m}$ 倍标准 FFN |
| $\alpha_1$ / $\alpha_2$ | 专家级 / 设备级平衡系数 | 0.01 / 0（2B）；0.001 / 0（16B）；0.003 / 0.05（145B） |
| $f_i$ / $P_i$ | 专家 $i$ 的负载比例 / 平均门控概率 | 无量纲，均匀路由时 $f_i=1$、$P_i=1/N'$（按 3.2 的归一化推断） |
| $f_i'$ / $P_i'$ | 设备组 $i$ 的负载比例均值 / 门控概率和（式 (16)/(17)） | 组级统计量 |
| $\mathcal{L}_{\mathrm{ExpBal}}$ / $\mathcal{L}_{\mathrm{DevBal}}$ | 专家级 / 设备级负载均衡损失（式 (12)/(15)） | 标量 |
| $D$ / $\mathcal{E}_i$ | 设备组数 / 第 $i$ 组的专家集合 | 145B 为 4 组 |
| $\mathbb{1}(\cdot)$ | 指示函数 | 0 / 1 |

### 3.1 细粒度专家切分（Eq (6)–(8)）

原文 Eq (6)：

```math
\mathbf{h}_t^l=\sum_{i=1}^{mN}g_{i,t}\operatorname{FFN}_i\left(\mathbf{u}_t^l\right)+\mathbf{u}_t^l
```

原文 Eq (7)：

```math
g_{i,t}=\begin{cases}s_{i,t}, & s_{i,t}\in\operatorname{Topk}\left(\{s_{j,t}\mid 1\le j\le mN\},mK\right),\\ 0, & \text{otherwise}\end{cases}
```

原文 Eq (8)：

```math
s_{i,t}=\operatorname{Softmax}_i\left({\mathbf{u}_t^l}^{T}\mathbf{e}_i^l\right)
```

**逐项读法**：与 Eq (3)–(5) 相比只改了两处——专家总数 $N\to mN$、激活数 $K\to mK$；每个 $\operatorname{FFN}_i$ 的中间维变成原来的 $\frac{1}{m}$。原文强调「$mN$ 个专家的总参数等于 $N$ 个标准 FFN 的参数」，也就是切分不改变容量预算。

**两个恒等式**（本笔记按原文配置推导，用于解释「计算不变」）：

- 总专家参数 $=mN\times\frac{1}{m}\text{FFN}=N\text{ FFN}$（2B：$64\times0.25=16$）；
- 激活专家参数 $=(K_s+mK-K_s)\times\frac{1}{m}\text{FFN}=K\text{ FFN}$。

第二个式子说明：不管 $m$ 多大、共享几个，每 token 实际计算的专家参数始终是 $K$ 个标准 FFN。这是 2B 验证配置所有「同预算」比较的基础。

**注意 16B/145B 的预算不是严格 16×**：66 个专家 ×0.25、132 个专家 ×0.125 都等于 16.5 个标准 FFN。原文只对 2B 验证配置明确给出 16× 总专家参数；145B 还提到为把专家中间维对齐到 64 的倍数，模型比 GShard 137B 大 6%（§5.1.2、§7.1）。激活侧 $K=2$ 在三个规模都成立。

组合数的例子：$N=16$、$K=2$ 时 $\binom{16}{2}=120$；$m=4$ 时 $\binom{64}{8}=4{,}426{,}165{,}368$。作者用这个数字论证「组合灵活性」的量级变化，但要注意它只上界了「可能的组合」，实际能用到多少取决于路由学到的分工。

### 3.2 共享专家隔离（Eq (9)–(11)）

原文 Eq (9)：

```math
\mathbf{h}_t^l=\sum_{i=1}^{K_s}\operatorname{FFN}_i\left(\mathbf{u}_t^l\right)+\sum_{i=K_s+1}^{mN}g_{i,t}\operatorname{FFN}_i\left(\mathbf{u}_t^l\right)+\mathbf{u}_t^l
```

原文 Eq (10)：

```math
g_{i,t}=\begin{cases}s_{i,t}, & s_{i,t}\in\operatorname{Topk}\left(\{s_{j,t}\mid K_s+1\le j\le mN\},mK-K_s\right),\\ 0, & \text{otherwise}\end{cases}
```

原文 Eq (11)：

```math
s_{i,t}=\operatorname{Softmax}_i\left({\mathbf{u}_t^l}^{T}\mathbf{e}_i^l\right)
```

**逐项读法**：

- 第一个求和是共享专家：**不加门控、直接相加**，所有 token 都算；索引 $1..K_s$ 的专家完全绕过 router。
- 第二个求和是路由专家：只有 $K_s+1..mN$ 参与打分与 Top-k，激活数为 $mK-K_s$，正好补回共享专家占用的算力。
- 残差 $\mathbf{u}_t^l$ 与前面一致。

**两处需要读者注意的口径**（第一处是推断，第二处按原文写法推出）：

1. Eq (11) 只写 $\operatorname{Softmax}_i$，没有明示归一化范围是全部 $mN$ 个专家还是仅路由专家。结合 Eq (10) 的 Top-k 只在 $K_s+1..mN$ 上取、且共享专家不参与路由，合理的读法是 softmax 只在路由专家上归一化；原文未讨论这一点。
2. 门控值没有在被选中的专家间重新归一化（$g_{i,t}=s_{i,t}$），所以被选中专家的门控和小于 1。这一点与后续 V3 的「选中后归一化」不同（V3 见本仓库 00042 笔记），不要回填。

由此得到全架构的三个计数：共享专家 $K_s$、路由专家 $mN-K_s$、非零门控 $mK-K_s$。

### 3.3 负载均衡（Eq (12)–(17)）

专家级损失针对 routing collapse，设备级损失针对跨设备的计算瓶颈。原文 Eq (12)：

```math
\mathcal{L}_{\mathrm{ExpBal}}=\alpha_1\sum_{i=1}^{N'}f_iP_i
```

原文 Eq (13)：

```math
f_i=\frac{N'}{K'T}\sum_{t=1}^{T}\mathbb{1}\left(\text{token }t\text{ selects expert }i\right)
```

原文 Eq (14)：

```math
P_i=\frac{1}{T}\sum_{t=1}^{T}s_{i,t}
```

**逐项读法**：$N'=mN-K_s$ 是路由专家数，$K'=mK-K_s$ 是激活的路由专家数；$\mathbb{1}(\cdot)$ 统计有多少 token 选中专家 $i$。$f_i$ 前面的 $N'/(K'T)$ 是归一化因子——均匀路由时每个专家被 $TK'/N'$ 个 token 选中，$f_i=1$；均匀路由下 $P_i=1/N'$（承接 3.2 的推断：softmax 只在路由专家上归一化；若按字面在全部 $mN$ 上归一化则为 $\frac{1}{mN}$），于是 $\sum_i f_iP_i=1$、$\mathcal{L}_{\mathrm{ExpBal}}=\alpha_1$（本笔记推导）。乘积 $f_iP_i$ 在「已经很挤、router 还给它高概率」的专家上最大，梯度会把概率推走；系数 $\alpha_1$ 很小，是为了不干扰语言建模目标。

原文 Eq (15)：

```math
\mathcal{L}_{\mathrm{DevBal}}=\alpha_2\sum_{i=1}^{D}f_i'P_i'
```

原文 Eq (16)：

```math
f_i'=\frac{1}{|\mathcal{E}_i|}\sum_{j\in\mathcal{E}_i}f_j
```

原文 Eq (17)：

```math
P_i'=\sum_{j\in\mathcal{E}_i}P_j
```

**逐项读法**：把路由专家分成 $D$ 组、每组放一台设备。$f_i'$ 是组内 $f_j$ 的**平均**，$P_i'$ 是组内 $P_j$ 的**求和**。一平均、一求和的组合让两项在均匀时分别约等于 1 和 $|\mathcal{E}_i|/N'$，于是 $\mathcal{L}_{\mathrm{DevBal}}\approx\alpha_2$，与专家级损失同量级（本笔记推导；原文只说「设较小的 $\alpha_1$、较大的 $\alpha_2$」，没有解释为什么这样归一化）。

设备级损失的意义是：只要求设备之间总算力均衡，不要求专家之间严格均衡。严格均衡会强迫 router 放弃更合适但更热的专家，损害模型性能，所以作者「小 $\alpha_1$ + 大 $\alpha_2$」分工。2B 的全部参数在单张 GPU 上、16B 每层专家在同一设备，因此不使用这个损失（相当于 $\alpha_2=0$）。

### 三个规模的数据流与配置

每层 MoE 的前向是：$\mathbf{u}_t^l$ → 对 $N'$ 个路由专家打分 → Top-$K'$ → 被选专家的 $s_{i,t}$ 加权求和 → 加上 $K_s$ 个共享专家的无条件输出 → 加残差。配置如下（§4.1.3、§5.1.2、§7.1，Appendix Table 7）：

- **2B 验证模型**：9 层、hidden 1280、10 头 × 128、8K 词表；所有 FFN 都是 MoE；1 共享 + 63 路由（每个 0.25×），激活 7 个路由；总参 2.0B、激活 0.3B；100B token、batch 2K × 序列 2K、25,000 步、lr $1.08\times10^{-3}$、$\alpha_1=0.01$、不丢 token。
- **16B**：28 层、hidden 2048、16 头 × 128、100K 词表；**除第一层外**都是 MoE（第一层负载均衡收敛太慢）；2 共享 + 64 路由（0.25×），激活 6 个路由；总参 16.4B、激活 2.8B；2T token、batch 4.5K × 序列 4K（18M token/步）、106,449 步、lr $4.2\times10^{-4}$、$\alpha_1=0.001$；流水线并行，每层专家放在同一设备。
- **145B（初步）**：62 层、hidden 4096、32 头 × 128；与 16B 一样除第一层外都是 MoE；4 共享 + 128 路由（0.125×），激活 12 个路由；总参 144.6B、激活 22.2B；245B token、13,000 步、lr $3.0\times10^{-4}$（warmup 后恒定）、$\alpha_1=0.003$、$\alpha_2=0.05$；专家并行到 4 台设备。

2B 规模较小：单卡放得下所有专家，因此可以关掉 device-level loss 与 token dropping，把变量控制在「切分方式」上。

![Figure 2：DeepSeekMoE 的三段式结构](assets/fig2-architecture.png)

*Figure 2（原文 p5）：(a) 常规 top-2 路由；(b) 细粒度切分后 2N 个专家、激活 4 个；(c) 再加共享专家（绿色，1 个）与 3 个激活路由专家。三段的总专家参数与计算量相同。*

---

## 主要结果

### 同计算量下全面超过 GShard（§4.2）

Table 1 是全文最干净的架构对照：除 Dense 是 0.2B 外，其余四个模型总参都是 2.0B，DeepSeekMoE 与 GShard 的激活参数同为 0.3B、FLOPs 同为 4.3T；Hash Layer 与 Switch 的激活参数是 0.2B、FLOPs 2.9T。DeepSeekMoE 在 11 项指标上全部最优，且把「同为 4.3T FLOPs」的 GShard 拉开明显差距；差距较大的有 TriviaQA（16.6 vs 10.2，+6.4）、ARC-easy（49.4 vs 43.9，+5.5）与 HellaSwag（54.8 vs 50.5，+4.3），NaturalQuestions 只高 2.5（5.7 vs 3.2）。

| 指标 | # Shots | Dense | Hash Layer | Switch | GShard | DeepSeekMoE |
| --- | --- | --- | --- | --- | --- | --- |
| # 总参数 | N/A | 0.2B | 2.0B | 2.0B | 2.0B | 2.0B |
| # 激活参数 | N/A | 0.2B | 0.2B | 0.2B | 0.3B | 0.3B |
| FLOPs / 2K token | N/A | 2.9T | 2.9T | 2.9T | 4.3T | 4.3T |
| # 训练 token | N/A | 100B | 100B | 100B | 100B | 100B |
| Pile (Loss) | N/A | 2.060 | 1.932 | 1.881 | 1.867 | **1.808** |
| HellaSwag (Acc.) | 0-shot | 38.8 | 46.2 | 49.1 | 50.5 | **54.8** |
| PIQA (Acc.) | 0-shot | 66.8 | 68.4 | 70.5 | 70.6 | **72.3** |
| ARC-easy (Acc.) | 0-shot | 41.0 | 45.3 | 45.9 | 43.9 | **49.4** |
| ARC-challenge (Acc.) | 0-shot | 26.0 | 28.2 | 30.2 | 31.6 | **34.3** |
| RACE-middle (Acc.) | 5-shot | 38.8 | 38.8 | 43.6 | 42.1 | **44.0** |
| RACE-high (Acc.) | 5-shot | 29.0 | 30.0 | 30.9 | 30.4 | **31.7** |
| HumanEval (Pass@1) | 0-shot | 0.0 | 1.2 | 2.4 | 3.7 | **4.9** |
| MBPP (Pass@1) | 3-shot | 0.2 | 0.6 | 0.4 | 0.2 | **2.2** |
| TriviaQA (EM) | 5-shot | 4.9 | 6.5 | 8.9 | 10.2 | **16.6** |
| NaturalQuestions (EM) | 5-shot | 1.4 | 1.4 | 2.5 | 3.2 | **5.7** |

*Table 1（原文 p10）全表 15 行转写，无省略；加粗是原文所加（已按 PDF 字体核对，11 个指标行的 DeepSeekMoE 列全为粗体）。*

### 离 MoE 的容量上界有多远（§4.3）

作者把 DeepSeekMoE 与两类更大模型比：GShard×1.5（专家参数与专家计算 1.5 倍）和 Dense×16（16 个全宽共享专家，等价于 16× FFN 的 dense，代表容量上界）。

- 对 GShard×1.5：Pile loss 1.808 与 1.808 持平，11 项里 7 胜 3 负 1 平，算「相当」；注意总 FLOPs 是 5.8T vs 4.3T（1.35 倍，高 35%），因为 attention 计算没变，「1.5 倍」指的是专家计算。
- 对 Dense×16：Pile 1.806 vs 1.808，11 项里 dense 6 胜、MoE 4 胜、1 平，差距最大的是 ARC-easy（51.9 vs 49.4）。注意 Dense×16 的 FLOPs 是 **24.6T**（DeepSeekMoE 4.3T 的 5.7 倍），这是容量上界对照，不是同算力对照；所以「接近上界」是容量口径下、看整体的判断，不是逐项追平。
- 更大一点（13.3B，Appendix Table 10；Appendix B 另给了 GShard×1.2 与 Dense×4 两组对照）：DeepSeekMoE 的 HellaSwag 69.1 高于 GShard×1.5 的 67.7，但 PIQA（75.7 vs 76.0）与 MBPP（10.6 vs 11.6）略低，所以「distinctly 超过」对应的是整体表现，不是逐项。

### 两条策略各自的增益（§4.4）

Figure 3 在同一参数、同一激活预算下逐个叠加改动：GShard（0 共享 + 2/16）→ 加 1 个共享专家（1 + 1/15）→ 再细分成 31 个路由专家（1 + 3/31）→ 再细分成 63 个（1 + 7/63）。原文的结论是：加共享专家让「多数基准」提升；继续细分让整体性能持续提升。图内柱高按各指标的最优值归一化，未标数值。

共享/路由的配比则是**不敏感**的：在 64 专家、激活 8 个的配置下隔离 1、2、4 个共享专家，Pile loss 分别为 1.808、1.806、1.811（差 0.005 以内），原文据此认为配比影响不显著，只因为 1:3 略好而选它做放大（1:3 即 2 共享 : 6 路由，本笔记按 8 个激活专家换算）。换句话说，这条设计的关键是「有共享专家」，不是「共享几个」。

### 放大到 16B：40% 计算量追平 7B dense（§5.2）

- 对同语料的 DeepSeek 7B：74.4T vs 183.5T FLOPs（40.5%），20 项指标（含 Pile BPB）12 胜 8 负；Pile BPB 0.74 vs 0.75、HellaSwag 77.1 vs 75.4、TriviaQA 64.8 vs 59.7、NaturalQuestions 25.5 vs 22.2 领先，MMLU（45.0 vs 48.2）、CEval（40.6 vs 45.0）、CMMLU（42.5 vs 47.2）落后。
- 对 LLaMA2 7B：39.6% FLOPs，20 项（含 Pile BPB）16 胜 1 平 3 负；但在 ARC-easy（68.1 vs 69.1）、DROP（32.9 vs 34.0）、MMLU（45.0 vs 45.8）略低。中文与代码的优势混入了语料差异，不能全算给架构。
- SFT 后的 Chat 模型（Table 5，1.4M 样本、8 epoch）保持同一定位：代码（HumanEval 45.7、MBPP 46.2）与 TriviaQA（63.3）领先，NaturalQuestions 与 LLaMA2 SFT 基本持平（35.1 vs 35.2），MMLU 仍低于两个 7B dense chat 模型。
- **工程意义**：16.4B 总参、2.8B 激活，可在单张 40GB GPU 上不量化部署；作者称在算子优化后推理速度约为 7B dense 的 2.5 倍（原文未给测量设置）。

### 145B：28.5% 计算量追平 67B（§7）

- 对 GShard 137B（同层数、同 hidden）：Table 6 的 20 项全部领先，Pile loss 1.876 vs 1.961。
- 对 DeepSeek 67B（2057.5T FLOPs）：DeepSeekMoE 145B 用 585.6T（28.5%），20 项（含 Pile loss）12 胜 8 负；Pile、HellaSwag、PIQA、ARC-easy、DROP、GSM8K、MATH、TriviaQA、NaturalQuestions、WinoGrande、CLUEWSC、CHID 领先，ARC-challenge、RACE-middle/high、HumanEval、MBPP、MMLU、CEval、CMMLU 落后。
- 半激活版 DeepSeekMoE 142B（2 共享 + 6 路由，总参数 142.3B，激活参数从 145B 的 22.2B 降到 12.2B）用 374.6T（18.2%）仍追平 DeepSeek 67B，且优于 GShard 137B；这是「激活参数有效利用率更高」最直接的证据之一。

### 专家真的更专了吗（§4.5）

三条间接证据都指向「路由专家冗余更低、共享专家不可替代」：

1. **屏蔽 top 路由专家**（Figure 4）：从每个 token 的最高概率专家开始屏蔽，DeepSeekMoE 的 Pile loss 上升比 GShard×1.5 更快（两者未屏蔽时 Pile 都是 1.808）。若专家之间可互相替代，屏蔽几个不会掉这么多；更敏感说明每个专家更不可替代、冗余更低。
2. **移除共享专家**（§4.5 正文）：把共享专家关掉、补一个路由专家（同计算量），Pile loss 从 1.808 升到 2.414。说明共享专家承载的是路由专家没有覆盖的基础知识，不是可有可无的一份容量。
3. **减少激活专家**（Figure 5、Figure 6）：只激活 4 个路由专家时 Pile loss 已与 GShard（按 top-2 正常激活）相当；另训一个 1 共享 + 3/63 路由的模型（激活专家参数只有一半），仍优于 GShard（原文 caption 未逐项列出数值）。

![Figure 1：DeepSeekMoE 16B 与开源模型在 Open LLM Leaderboard 上的位置](assets/fig1-openllm.png)

*Figure 1（原文 p2）：横轴是激活参数（2–7B），纵轴是平均分（36–52）。红色星号是 DeepSeekMoE 16B，图中读数约 2.76B、51 分，明显高于红色虚线（其余模型的线性拟合，x=2.76B 处约 37 分）；LLaMA2 7B 约 6.74B、51 分，分数相近。灰色虚线只是星号的坐标参考线。图中未标数值，以上读数由 PDF 矢量标记位置按刻度（2–7 与 36–52）换算，并与 300 dpi 像素测量交叉核对。*

---

## 边界与局限

**作者承认的**

- **多选类任务偏弱**：base 的 MMLU / CEval / CMMLU 都低于 DeepSeek 7B；chat 的 MMLU 仍低于两个 7B dense 模型，CEval / CMMLU 低于 DeepSeek Chat、但高于 LLaMA2 SFT。作者归因于 attention 参数少（16B 只有约 0.5B attention 参数，DeepSeek 7B 有 2.5B），并引用此前对 DeepSeek 7B MQA 版本的观察作为旁证。
- **145B 只是初步结果**：仅训 245B token，未完成全量训练，checkpoint 计划在完成后公开；因此 145B 的数字只说明趋势。
- **16B 没有继续细分**：作者说更细的粒度会降低计算效率，更大规模才值得再切。
- **「maybe even 18.2%」**：摘要括注里的 18.2% 指半激活版 142B 的比例（374.6T/2057.5T），是可复算的确定数；作者用「maybe even」只是把它作为主模型之外的附加结果。

**读者判断的**

- **「接近上界」是容量口径**：Dense×16 在 11 项里 6 项更高，ARC-easy 差 2.5 分；Pile loss 只差 0.002；而且它的 FLOPs 是 DeepSeekMoE 的 5.7 倍。把它读成「同算力逐项追平」会高估。
- **LLaMA2 对照混入了语料差异**：DeepSeekMoE 的中英双语语料与更多数学/代码文本，直接抬高了中文与代码基准。干净的架构比较是 Table 1（同语料）与 DeepSeek 7B 对照（同语料）。
- **未报告方差，也未说明重复运行**：原文没有给置信区间；2B 上的消融结论不能直接外推到 16B/145B。
- **专门化证据是间接的**：屏蔽专家后的 loss 敏感性、共享专家的 Pile loss 跳变都只是行为证据，没有路由分布、专家相似度或专家-领域对应关系的直接测量。
- **attention 容量的解释没有受控实验**：没有「只增加 attention 参数、其余不变」的对照，因此 MMLU 差距是否真由 attention 容量造成，仍是假设。
- **token dropping 未进实验**：2B 的全部参数在单卡、16B 每层专家同设备，两者都显式不丢 token；本文没有回答专家并行下 capacity factor 与丢 token 的影响，145B 才用专家并行。
- **FLOPs 的口径未说明**：原文只给 `FLOPs per 4K Tokens`，没有说明是否含 all-to-all 与路由开销；这些开销不在表中数字里，实际墙钟差距通常会更小（工程推断）。

---

## 与其他工作的关系

- **GShard / Switch Transformer / Hash Layer**：Table 1 的直接基线，代表 top-2 / top-1 / 固定哈希路由。DeepSeekMoE 没有换路由器，只改「切多细、共享几个」。
- **DeepSpeed-MoE**：共享专家的工程原型；本文把它从系统优化提升为算法设计，并给出固定算力下的受控对照。
- **DeepSeek-V2**（本仓库 00236，[笔记](../2405.04434-v5-deepseek-v2/note.md)）：沿用细粒度专家 + 共享专家，新增 device-limited routing、三类负载均衡损失与 token dropping，把规模推到 236B/21B 激活。
- **DeepSeek-V3 / V3.2 / V4**（00042、00133、00172）：继续沿用该骨架；V3 把 softmax 门控换成 sigmoid、在选中专家间归一化，并以无辅助损失均衡替代 $\mathcal{L}_{\mathrm{ExpBal}}$（仍保留极小的序列级辅助损失），属于本文之后的代际改动。
