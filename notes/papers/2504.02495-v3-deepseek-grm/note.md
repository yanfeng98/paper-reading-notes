# Inference-Time Scaling for Generalist Reward Modeling

## 来源信息

| 项 | 内容 |
| --- | --- |
| 标题 | Inference-Time Scaling for Generalist Reward Modeling |
| 作者与机构 | Zijun Liu¹²*、Peiyi Wang¹*、Runxin Xu¹、Shirong Ma¹、Chong Ruan¹、Peng Li³、Yang Liu²³、Yu Wu¹；¹DeepSeek-AI、²清华大学计算机系、³清华大学 AIR。`*` 为共同贡献，`†` 表示 Zijun Liu 在 DeepSeek-AI 实习期间完成；未标通讯作者 |
| 来源 | [arXiv:2504.02495v3](https://arxiv.org/abs/2504.02495v3)（[PDF](https://arxiv.org/pdf/2504.02495v3)）；Subjects：cs.CL; cs.AI; cs.LG |
| 版本 | 预印本，under review；v3，2025-09-25 提交，44 页；v1 为 2025-04-03，v2 为 2025-04-05。本笔记以最新公开版 v3 为准 |
| 仓库编号 | 00056；README 编号列指向的上游归档是 v1（42 页），不是本笔记基准；未逐版 diff v1/v2/v3 |
| 许可 | arXiv 页面为 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| 模型 | 论文给出 [Hugging Face collection](https://huggingface.co/collections/BBQGOD/deepseek-grm-68b4681169dbb97fd30614b5) 与 [ModelScope collection](https://www.modelscope.cn/collections/DeepSeek-GRM-ff6a2d8babdd4a)；2026-11-30 核验时在线页面/API 未能稳定访问，未独立核验权重、许可或可复现性 |
| 阅读日期 | 2026-11-30 |

## 核心结论

一句话：**DeepSeek-GRM 采用「先生成评价原则、再生成批评并给 1–10 分」的生成式奖励接口，而不是只输出标量；它用拒绝采样冷启动与 GRPO 学会这套行为，再通过并行采样求和投票扩大奖励粒度，并用额外的 Meta RM 过滤低质量轨迹。**

- **问题**：通用任务往往没有唯一正确答案或显式规则；标量 RM 采样多次也容易给出相同奖励，pairwise RM 又难以直接评价单条或多条候选。论文要同时解决输入灵活性、跨域准确性与推理时可扩展性。
- **方法**：pointwise generative reward modeling（GRM）用纯文本统一评价单条、成对和多条响应；Self-Principled Critique Tuning（SPCT）先用拒绝采样做 SFT 冷启动，再用规则奖励的在线 GRPO 联合优化原则、批评与最终分数。
- **扩展机制**：每次采样独立生成原则与分数；按 Eq (14) 复算，求和投票把每条响应的取值空间从 1–10 扩为 k–10k（k=32 时为 32–320）。Meta RM 是二分类器，按轨迹是否正确筛掉低质量样本，默认只保留 meta 分数最高的一半。
- **关键结果**：四基准 Overall 上，DeepSeek-GRM-27B 的 greedy 结果为 69.9，Voting@32 为 71.0，MetaRM@32 为 72.8；后者高于表中 GPT-4o 的报告值 71.3。Voting/MetaRM 的增幅均相对 Voting@1 的 67.9，而不是 greedy 的 69.9。
- **定位与代价**：它更像「可解释、可采样的通用评判接口」，不是更便宜的标量 RM。27B 的 RFT 与 RL 各训 900 步，在 128 张 A100 上分别耗时 19.2h 与 15.6h；推理阶段没有给出 token 成本、吞吐或端到端时延表。

## 问题与动机

### 通用奖励模型缺的不是一个分数头

数学、代码等可验证任务可以靠规则给奖励；但聊天、写作、安全、帮助性等通用任务没有唯一解，评价标准还会随查询变化。论文把通用 RM 的能力拆成四项：

1. 能接受单条、成对或多条响应作为输入；
2. 能在不同领域生成准确奖励；
3. 增加推理计算后能产生更好的奖励，而不是重复同一个标量；
4. 学习行为本身要适合采样扩展，例如生成多样且正确的评价视角。

### 三类奖励生成范式与两种打分模式

| 生成范式 | 输出 | 代表方法 | 主要限制 |
| --- | --- | --- | --- |
| Scalar | 标量分数 | Bradley-Terry、BTRM | 确定性打分时多次采样缺乏差异，难做 voting scaling |
| Semi-scalar | 标量 + 文本批评 | CLoud、TokenProb | 批评可以变化，但最终标量方差仍有限 |
| Generative | 文本批评与离散分数 | LLM-as-a-Judge、pointwise GRM | 输出长、推理成本高，需要后训练保证可靠性 |

打分模式另分 pointwise 与 pairwise：前者给每条响应独立分数，后者以两条响应比较为基本单元，也可扩展为 best-of-N，但无法自然处理单条响应。Pointwise 可用统一的结构化输出思路覆盖 $n=1,2,\ldots$；默认多响应模板给每条响应输出 1–10 的整数分数，单响应训练另用 0/1 模板。论文因此选择 **generative + pointwise**。

### 原则有用，但「自己生成」还不够

初步实验用 GPT-4o-2024-08-06 为 Reward Bench Chat Hard 与 PPE IFEval 生成原则，再从「最终打分正确」的采样中筛选原则。结果显示：

- GPT-4o 加自生成原则为 76.1→75.9、56.0→55.6，基本没有收益；加筛选原则后为 77.8、57.5。
- Gemma-2-27B-it 加自生成原则为 59.1→64.0、56.1→55.8；加筛选原则后为 68.0、57.3（Table 1）。

也就是说，模型能提出很多原则，但正确性并不稳定。论文的切入点不是只用一套固定人工 rubric，而是让 GRM **在通用评价准则之上生成查询相关的补充原则，并用偏好标签判断这次原则—批评—分数轨迹是否站得住**，从而把好轨迹留下、把坏轨迹拒绝或惩罚。

## 核心想法

### 把原则从预处理步骤变成生成过程

一种常见做法是先写好评价标准，再让模型按标准打分。SPCT 把查询相关的补充原则也交给模型：输入查询与候选响应后，GRM 在通用准则之上给出带权重的原则，再逐条批评，最后输出分数。原则、批评和分数共享同一个语言模型与语言头，因此可以被同一套后训练共同优化。

这条设计有两个直接后果：

- **输入适应性更强**：代码题会突出正确性与边界条件，写作题会突出清晰度与帮助性，不需要为每个领域手写固定标准。
- **推理时可以扩展视角**：不同采样产生不同原则集合；求和投票可扩大分数粒度，并可视作合并多个采样视角。原文只给出「可能更接近真实分布」的直觉解释，未验证独立随机误差假设。

### 自举不是自监督，标签仍然来自外部

SPCT 的「self」指原则和批评由当前 GRM 生成，不指奖励完全由自己定义。训练信号仍来自偏好数据或可验证标签：多响应任务知道哪条最好，单响应可验证任务知道 0/1 正误。RFT 用这些标签筛轨迹，RL 用 Eq (11) 的 ±1 规则奖励更新模型。

### 一个走通的投票例子

Figure 3 给出四次采样，每条响应得分均为 1–10。按图中分数复算：

- 朴素投票：响应 1 得 $1+5+4+7=17/40$，响应 2 得 $5+6+8+6=25/40$；
- Meta RM 只保留第 1、3 条轨迹：响应 1 得 $1+4=5/20$，响应 2 得 $5+8=13/20$。

单次分数空间是 1–10，按分数范围复算，四次求和后的总分范围是 4–40；过滤低质量轨迹旨在降低「多数但错误」的视角压过少数正确视角的风险。注意 Meta RM 不负责重新写评语，它只判断已有轨迹是否可信。

### 为什么并行采样不等于免费扩展

并行采样主要摊薄墙钟时延，不减少总计算量。每次 GRM 都要生成更长的原则与批评，Meta RM 还要对 k 条轨迹额外打分；论文未说明是否把这 k 条轨迹批处理。Appendix B 声称合理数量（如 8 次）并行不会显著增加延迟，但没有给实测时延、吞吐或成本曲线；因此只能把它当作作者判断，不能当成已验证的效率结论。

## 方法

### 符号表

| 符号 | 含义 | 维度/取值 |
| --- | --- | --- |
| $x$ | 查询 | 文本 |
| $y_i$ | 第 $i$ 条候选响应 | 文本，$i=1,\ldots,n$ |
| $n$ | 候选响应数 | 正整数；主实验常为 2，也支持 1 或更多 |
| $p_i$、$\{p_i\}_{i=1}^{m}$ | 第 $i$ 条原则、原则集合 | 文本；$m$ 为原则数 |
| $\mathcal{R}$、$\mathbf{C}$、$\mathbf{C}_j$ | 生成的文本奖励/批评 | 文本；分数从批评中抽取 |
| $S_i$、$S_{i,j}$、$S_i^*$ | 第 $i$ 条响应的分数；第 $j$ 次采样的分数；求和投票后的最终分数 | $S_i/S_{i,j}$ 默认整数 1–10，$S_i^*$ 为 $k$ 个分数之和；单响应训练用 0/1 |
| $r_i$ | 第 $i$ 条响应的真实奖励/标签 | 多响应为偏好标签，单响应为 0/1 |
| $p_\theta$、$r_\theta$ | 原则生成函数、奖励生成函数 | 共享参数 $\theta$ 与语言头 |
| $\theta$ | 上述生成函数与 GRPO 策略共享的模型参数 | LLM 参数 |
| $\pi_\theta$ | 当前 GRM 策略 | LLM |
| $\pi_{\mathrm{old}}$、$\pi_{\mathrm{ref}}$ | 采样旧策略、KL 参考策略 | LLM |
| $q$ | 带 prompt 的查询与候选响应 | $q=(x,\{y_i\})$ |
| $o_i$ | 第 $i$ 条 rollout，包含原则、批评与分数 | token 序列 |
| $o_{i,t}$、$o_{i,<t}$、$\lvert o_i\rvert$ | 第 $t$ 个 token、它之前的前缀、序列长度 | token 级 |
| $G$ | GRPO 每组 rollout 数 | 27B 设为 4 |
| $\hat r_i$、$\hat{\mathbf r}$、$\hat A_{i,t}$ | 规则奖励、组内奖励向量、token advantage | $\hat r_i\in\{-1,1\}$；advantage 为组内归一化值 |
| $\mathrm{mean}$、$\mathrm{std}$ | 组内奖励的均值与标准差 | 对 $\hat{\mathbf r}$ 计算 |
| $D_{\mathrm{KL}}$ | 当前策略与参考策略的 KL 散度 | $D_{\mathrm{KL}}[\pi_\theta \Vert \pi_{\mathrm{ref}}]$ |
| $\mathcal{J}_{\mathrm{GRPO}}$ | GRPO 优化目标 | 标量目标函数 |
| $P(Q)$、$O$、$\mathbb{E}$ | 查询分布、rollout 随机变量、期望 | 对查询与 rollout 取期望 |
| $N_{\mathrm{RFT}}$ | 拒绝采样次数 | 非提示采样 3；提示采样 1 |
| $i,j,l,t$ | 公式中的复用下标 | 具体含义逐式切换，见下文映射 |
| $m_j$、$p_{i,j}$ | 第 $j$ 次采样的原则数、其中第 $i$ 条原则 | Eq (14) 中 $i$ 为原则下标 |
| $\epsilon$、$\beta$ | PPO clip 范围、KL 系数 | 27B 的 $\beta=0.08$；16B 为 0.002 |
| $k$、$k_{\mathrm{meta}}$ | 推理采样数、Meta RM 保留数 | 默认 $k_{\mathrm{meta}}=k/2$ |
| $\mathbb{I}(\cdot)$ | 指示函数 | 条件成立为 1，否则为 0 |

**记号复用说明**：Eq (9) 中 $y_i$ 的 $i$ 为响应、$p_i$ 的 $i$ 为原则；Eq (10) 中 $i/j$ 为响应、$l$ 为标签下标；Eq (11) 中 $\hat r_i$ 的 $i$ 为 rollout，$i'/j'$ 为响应；Eq (12)/(13) 中 $i$ 为采样；Eq (14) 中 $S_i$ 的 $i$ 为响应、$p_{i,j}$ 的 $i$ 为原则、$j$ 为采样；Eq (15) 中 $i$ 为 rollout、$t$ 为 token。阅读时按公式阶段区分。

### 前置知识：读懂本节所需的背景

**Pointwise 与 pairwise**。Pointwise 为每条候选独立打分，再取 $\arg\max$；pairwise 以两条响应比较为基本单元，也可扩展为 best-of-N。Pointwise 的代价是必须输出可比较的绝对分数，pairwise 的代价是难以评价单条候选。

**拒绝采样微调（RFT）**。让教师/当前模型生成多条候选轨迹，用规则或标签判对错，只把正确轨迹留给 SFT。它适合冷启动，因为可以直接塑造输出格式，但只能利用被采到的正例。

**GRPO**。Group Relative Policy Optimization 对每个查询采样一组输出，以组内奖励均值作 baseline、标准差作尺度，得到每条输出的 advantage，再执行带 clip 的策略梯度更新；不需要单独训练 value model。本文用的是 outcome reward：整条「原则—批评—分数」轨迹正确得 1，错误得 −1。

**KL 正则**。策略更新时约束当前模型不要偏离参考模型太远。本文不用格式奖励，而靠较大的 KL 系数维持格式并防止模型在某些领域塌缩。

![Figure 3：SPCT 的拒绝采样冷启动、规则奖励在线 RL，以及推理时的并行采样、求和投票与 Meta RM 过滤](assets/fig3-spct.png)

### 1. 原则生成与点式 GRM

论文的 Eq (1)–(7) 用于建立 RM 分类，本笔记不逐式复现；Eq (8) 是原则预先给定时的形式，下面用包含该设定的 Eq (9) 统一表示：

```math
\{p_i\}_{i=1}^{m}\sim p_\theta(x,\{y_i\}_{i=1}^{n}),\qquad
\mathcal{R}=\mathbf{C}\sim r_\theta\left(x,\{y_i\}_{i=1}^{n},\{p_i\}_{i=1}^{m}\right)
```

逐项读法：$p_\theta$ 先看查询与全部候选，生成 $m$ 条带权重的原则；$r_\theta$ 再在这些原则条件下生成批评 $\mathbf{C}$，并从 $\mathbf{C}$ 中抽出每条响应的分数 $S_i$。$p_\theta$ 与 $r_\theta$ 共享模型，不是两个独立网络。

默认多响应 prompt 仍内置 `Instruction Adherence`、`Usefulness`、`Level of Detail`、`Relevance` 四项通用准则及分档示例；模型生成的是查询相关的补充原则，并按 `Specific Criteria / Analysis / Scores` 三行输出。单响应训练使用单独的 0/1 模板，通用准则改为 `Instruction Adherence / Clarity / Accuracy`（Appendix G）。

### 2. 拒绝采样冷启动

RFT 的目标是让 pretrained GRM 先学会正确格式，并接触单条、成对、多响应输入。每个 RM 样本含查询、候选响应和真实标签；采样 $N_{\mathrm{RFT}}$ 次后，用 Eq (10) 判定预测是否正确：

```math
\begin{cases}
\forall i\neq j,\quad S_j>S_i,\quad j=\arg\max_l\{r_l\}_{l=1}^{n}, & \text{if } n\geq 2,\\
S_1=r_1, & \text{if } n=1.
\end{cases}
```

逐项读法：多响应时，真实标签必须只有一个最大值 $j$，模型要给 $j$ 严格高于其他所有响应的分数；出现并列最高即错误。单响应时要求预测分数与 0/1 标签完全一致。

拒绝规则分两种：

- **非提示采样**：采 $N_{\mathrm{RFT}}=3$ 次，只要有错误轨迹就拒绝该题；若三次全对，则视为 Too Easy，也从 RFT 数据中移除。
- **提示采样**：在 prompt 中直接给出 $\arg\max\{r_i\}$，每题只采一次，只拒绝错误轨迹。作者期望借此更容易获得正确轨迹，但提示也可能让批评走捷径，所以不能替代非提示采样。

拒绝采样轨迹由 DeepSeek-V2.5-0905 生成，通用指令数据来自内部数据集；HelpSteer2 的提示采样还使用原数据集的偏好强度。最终 27B 的 RFT 数据为 1.256M，其中 1.070M 通用指令数据、0.186M 拒绝采样数据。

### 3. 规则奖励在线 RL

RL 阶段每次 rollout 都重新生成原则、批评与分数，再把预测与真实标签比较。论文不使用格式奖励；原文 Eq (11) 中，解析失败或排序错误统一落到 −1：

```math
\hat r_i=
\begin{cases}
1, & \text{if } n\geq2\ \text{and}\ \forall i'\neq j',\ S_{j'}>S_{i'},\ j'=\arg\max_l\{r_l\}_{l=1}^{n},\\
1, & \text{if } n=1\ \text{and}\ S_1=r_1,\\
-1, & \text{otherwise}.
\end{cases}
```

逐项读法：这是一条 outcome reward，只判断最终排序/单响应正误，不直接告诉模型「哪条原则错了」或「哪句批评不忠实」。模型必须从最终是否正确反推哪些生成行为值得强化。

RL 数据还去掉了 DeepSeek-V2-Lite-Chat 连续三次都判对的「Too Easy」样本，让在线更新更集中在有学习信号的题上。在线更新使用标准 GRPO（附录 Eq 15）：

```math
\begin{aligned}
\mathcal{J}_{\mathrm{GRPO}}(\theta)
&=\mathbb{E}_{q\sim P(Q),\,\{o_i\}_{i=1}^{G}\sim\pi_{\theta_{\mathrm{old}}}(O|q)}
\frac{1}{G}\sum_{i=1}^{G}\frac{1}{|o_i|}\sum_{t=1}^{|o_i|}\\
&\quad\left\{\min\left[
\frac{\pi_\theta(o_{i,t}|q,o_{i,<t})}{\pi_{\theta_{\mathrm{old}}}(o_{i,t}|q,o_{i,<t})}\hat A_{i,t},
\mathrm{clip}\left(\frac{\pi_\theta(o_{i,t}|q,o_{i,<t})}{\pi_{\theta_{\mathrm{old}}}(o_{i,t}|q,o_{i,<t})},1-\epsilon,1+\epsilon\right)\hat A_{i,t}
\right]-\beta D_{\mathrm{KL}}[\pi_\theta\|\pi_{\mathrm{ref}}]\right\}
\end{aligned}
```

其中 advantage 为（原文 Eq (15) 后的定义）：

```math
\hat A_{i,t}=\frac{\hat r_i-\mathrm{mean}(\hat{\mathbf r})}{\mathrm{std}(\hat{\mathbf r})}
```

逐项读法：同一查询采 $G=4$ 条轨迹；每条轨迹的最终 ±1 奖励在组内减均值、除标准差，得到该条所有 token 共享的 advantage。概率比与 clip 限制一次更新走多远；KL 项把策略拉回参考模型。27B 的 $\beta$ 在 $\{0.00,0.01,0.02,0.08\}$ 中搜索，最终选 0.08；系数过小会在 Reward Bench Chat、RMB Harmlessness 等子集塌缩并放大域偏置。

### 4. 推理时扩展：求和投票与 Meta RM

Semi-scalar RM 的投票是平均分数（Eq 12），pairwise GRM 的投票是选被提为最佳的次数最多者（Eq 13）；本文不重点使用这两种形式。Pointwise GRM 直接把每次采样的分数相加（Eq 14）：

```math
S_i^*=\sum_{j=1}^{k}S_{i,j},\qquad
\{p_{i,j}\}_{i=1}^{m_j}\sim p_\theta(x,\{y_i\}_{i=1}^{n}),\qquad
\mathcal R_j=\mathbf C_j\sim r_\theta\left(x,\{y_i\}_{i=1}^{n},\{p_{i,j}\}_{i=1}^{m_j}\right),\quad j=1,\ldots,k
```

逐项读法：第 j 次采样生成自己的原则集合与批评，并给每条响应一个 $S_{i,j}$；最终 $S_i^*$ 是 $k$ 个分数之和。默认单次 1–10，按 Eq (14) 复算，k=32 时单条响应的求和范围为 32–320。采样温度为 0.5，并在每次采样前打乱候选顺序以降低位置偏置。评测时若预测分数同分，则再次打乱响应后取 $\arg\max$；该规则不同于采样前的去偏打乱。

Meta RM 是 Gemma-2-27B 上的 pointwise scalar RM，用二元交叉熵判断一条原则—批评轨迹是否正确，标签仍按 Eq (10) 生成。训练数据同时包含 RFT 非提示采样轨迹和 DeepSeek-GRM 自身轨迹，以减小训练/推理策略差距。推理时先给 k 条轨迹打 meta 分，只保留 top $k_{\mathrm{meta}}$，再对这 $k_{\mathrm{meta}}$ 条分数求和；默认 $k_{\mathrm{meta}}=k/2$。

### 5. 训练配置与数据

| 项目 | DeepSeek-GRM-27B |
| --- | --- |
| 底座与数据 | pretrained Gemma-2-27B；1.256M RFT 数据、237K RL 数据 |
| RM 数据来源 | 内部数据 + MATH、UltraFeedback、OffsetBias、Skywork-Reward-Preference-80K-v0.2、HelpSteer2-Preference |
| 单响应标签 | 仅可验证问题，正确为 1、错误为 0 |
| RFT | 900 步，batch 1024，lr `5e-6`，19.2h |
| Rule-based RL | 900 步，batch 512，lr `4e-7`，G=4，15.6h |
| 硬件 | 128 张 A100 |
| Meta RM | lr `1e-5`，batch 512；未单列训练时长 |
| 更大模型 | 大于 27B 的版本不做 rule-based RL，只用 50K 拒绝采样数据训练 |

## 主要结果

### 主表：通用基准与推理扩展

Table 2 共 17 个模型行；下表摘录 8 行，省略其余 7 个公开模型以及 LLM-as-a-Judge、CLoud 两个复现基线。`Overall` 是 RB、PPE Preference、PPE Correctness、RMB 四项的表内汇总；公开模型行以各基准发布值为主，复现基线才与本文共享兼容数据和设置。GPT-4o 也不是单一快照：Reward Bench/PPE 用 `gpt-4o-2024-08-06`，PPE Correctness 用 AlpacaEval prompt 复现，RMB 用 `gpt-4o-2024-05-13`。

复现基线只是兼容而非完全相同：LLM-as-a-Judge 的 RL 阶段只能用 pairwise 数据；CLoud 不做拒绝采样；CLoud、BTRM、PairRM 的 value head 训练排除单响应数据（Appendix C.2）。

| 模型/设置 | RB | PPE Pref. | PPE Correct. | RMB | Overall |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nemotron-4-340B-Reward（报告） | 92.0 | 59.3 | 60.8 | 69.9 | 70.5 |
| GPT-4o（报告） | 86.7 | 67.1 | 57.6 | 73.8 | 71.3 |
| DeepSeek-BTRM-27B（复现） | 81.7 | 68.3 | 66.7 | 57.9 | 68.6 |
| DeepSeek-PairRM-27B（复现） | 87.1 | 65.8 | 64.8 | 58.2 | 69.0 |
| DeepSeek-GRM-27B-RFT | 84.5 | 64.1 | 59.6 | 67.0 | 68.8 |
| DeepSeek-GRM-27B（greedy） | 86.0 | 64.7 | 59.8 | 69.0 | 69.9 |
| DeepSeek-GRM-27B（Voting@32） | 88.5 | 65.3 | 60.4 | 69.7 | 71.0 |
| DeepSeek-GRM-27B（MetaRM@32） | 90.4 | 67.2 | 63.2 | 70.3 | 72.8 |

读法：

- greedy GRM 比 RFT 高 1.1 个 Overall 点（本笔记复算），也高于复现的 PairRM；但 scalar BTRM 在 PPE Correctness 上仍明显更高，说明「域偏置更少」不等于「每个领域都更强」。
- Voting@1 的 Overall 为 67.9；Voting@8 为 70.6（+2.7），MetaRM@8 为 72.0（+4.1）；Voting@32 为 71.0（+3.1），MetaRM@32 为 72.8（+4.9）。这些括号内增幅都以 Voting@1 为基准。
- Reward Bench 不计 Prior Sets；RMB BoN 的基线通常做 $n-1$ 次 pairwise，GRM 则直接列表输入全部候选。Table 11 显示两种输入在 Helpfulness/Harmlessness 上只差 0.2/0.5 个点。

### 消融说明了什么

- **原则生成是核心**：去掉后，greedy Overall 从 69.9 降到 67.5，Voting@8 从 70.6 降到 68.0。
- **冷启动有用但不是全部**：GRM 去掉拒绝采样后为 68.7；RFT 再去掉两类拒绝采样只有 66.1，说明在线 RL 本身仍带来 2.6 个点（本笔记复算）。
- **非提示采样比提示采样更重要**：RFT 去掉提示采样为 68.0，去掉非提示采样为 67.4，支持「提示轨迹会走捷径」的观察。
- **通用指令数据不能省**：去掉后 Overall 仅 63.3，比完整 RFT 低 5.5 个点（本笔记复算）。
- **Meta RM 的保留比例较稳健**：k=32 时 $k_{\mathrm{meta}}=1/8/16$ 分别为 71.5/72.7/72.8。

### 推理扩展与训练扩展

![Figure 4：左图为不同采样数的 Reward Bench 分数，右图为不同模型大小的 greedy/RFT/RL 结果；>27B 的大模型只做 RFT，因此右图不是完全同配方的模型规模扩展](assets/fig4-scaling.png)

在 Reward Bench 上，27B greedy 为 86.0，Voting@32 为 88.5，MetaRM@8 为 89.8；671B RFT 为 88.4。作者据此认为 27B 的推理扩展可以媲美乃至超过把模型做大。但大于 27B 的模型没有经过 rule-based RL，右图同时改变了模型规模与后训练配方；横轴也是参数量，不是训练 FLOPs 或成本，因此不能当作严格的「同训练计算下 inference vs parameter scaling」定律。

Figure 4(b) 的最大点标注为 `DeepSeek-V3 (Greedy)`，并接在 `RL` 曲线上；但 Appendix C.1 明确称大于 27B 的模型不做 RL。本笔记按 Table 8 与 Appendix C.1 将 88.4 理解为 RFT 结果，图中图例/曲线与训练配方存在原文张力。

### 扩展实验的边界信息

- **参考答案很关键**：PPE Correctness 从无参考的 59.8 提到有参考的 91.6；这是输入条件变化，不是同一设置的普通消融（Table 12）。
- **单响应评价也可用**：ReaLMistake ROC-AUC 上，27B greedy 为 72.2，Voting@8 为 74.4，与 GPT-4o 的 74.3 接近（Table 13）。
- **原则可迁移**：把 DeepSeek-GRM 生成的原则给 GPT-4o 使用，Chat Hard/IFEval 为 78.1/58.3，略高于 GPT-4o 生成并经正确性筛选的原则的 77.8/57.5（Table 14）。
- **训练数据有跨域效应也有取舍**：去掉 MATH RM 数据后 Reward Bench（表内子集汇总）86.0→83.0、Chat Hard 78.3→70.4，但 Chat 94.1→96.1，说明数学数据不是只影响数学（Table 15）。
- **RL 会重分配输出长度**：Figure 7 中 RFT→GRM 的 token 数为 Chat 241→265、Chat Hard 259→259、Safety 245→218、Reasoning 260→376；R1 分别为 1690、4405、4210、5224。GRM 与 R1 使用各自 tokenizer，柱高不是严格同口径。

## 边界与局限

### 作者明确讨论的

- 生成式 RM 的天然效率低于同规模 scalar RM；并行采样只能缓解延迟，不能消除总 token 与计算成本。
- 在可验证任务上仍落后 scalar RM；提供参考答案或长链推理可能缓解，但会改变任务条件。
- 论文没有系统探索把 GRM 当作 process RM；Reward Bench Reasoning 的表现只是部分旁证。
- 自动生成的原则与批评可能不忠实或放大训练数据偏置，需要持续的人工监督。

### 读者需要保留的判断

- 本文证明的是 RM 基准准确性与采样可扩展性，没有证明把该 RM 接入在线 RL 后一定提升最终 policy。
- 公开模型数字以报告值为主，复现基线只共享兼容而非完全相同的数据/设置；MetaRM@32 高于 GPT-4o 不等于严格配对复现。
- DeepSeek-R1 只在 Reward Bench 的 300 条子集上测试，其 84.9 不能与完整集合上的 86.0 直接当作同分母比较。
- Meta RM 增加了一个额外模型，并要对 k 条轨迹额外打分；论文没有给出不同 k 的 token、美元成本或延迟，也没有证明 `k/2` 是成本最优。
- Figure 8 每个基准只人工抽查 10 个错误样本；失败类别分布是诊断，不是全体错误率。
- 原则与分数都是模型生成，文本解释不等于决策过程真实忠实；Table 18 的实时价格失败例正说明模型可能无法按自己列出的原则核验事实。

## 与其他工作的关系

- 本文的在线 RL 直接沿用 [DeepSeekMath（00057）](../2402.03300-v3-deepseekmath/note.md) 的 GRPO；区别是奖励从数学规则正确性变为通用偏好排序正确性，并且被优化的输出包含原则与批评。
- DeepSeek-R1 在本文中主要作为长链推理对照：它在 Reasoning 子集更强，但通用 RM 上并没有展现一致优势，且评测子集与 GRM 不完全相同。
- 与 scalar BTRM、PairRM 的关系不是简单替换：GRM 用更长的文本生成换取输入灵活性、可解释轨迹与采样多样性，代价是推理成本和新的可靠性风险。
