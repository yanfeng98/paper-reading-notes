# DeepSeek-Prover：用大规模合成数据推进 Lean 4 定理证明

## 来源信息

| 项 | 内容 |
| --- | --- |
| 标题 | DeepSeek-Prover: Advancing Theorem Proving in LLMs through Large-Scale Synthetic Data |
| 作者 | Huajian Xin¹,², Daya Guo¹, Zhihong Shao¹, Z.Z. Ren¹, Qihao Zhu¹, Bo Liu¹, Chong Ruan¹, Wenda Li³, Xiaodan Liang²,⁴*（9 人；* 为通讯作者；PDF 未标共同一作或贡献者类别） |
| 机构 | DeepSeek（¹）、Sun Yat-sen University（²）、University of Edinburgh（³）、MBZUAI（⁴）；第一机构为 DeepSeek |
| 仓库编号 | 00241 |
| 来源 | [arXiv:2405.14333v1](https://arxiv.org/abs/2405.14333v1)（2024-05-23 提交；cs.AI；CC BY 4.0；`Preprint. Under review.`） |
| 版本 | v1，17 页；无本地归档 PDF，README 编号列直接指向 arXiv abs |
| 阅读日期 | 2026-12-31 |

---

## 核心结论

一句话：**DeepSeek-Prover 把“非形式数学题 → Lean 4 陈述 → 质量筛选 → 自动证明 → 再微调”做成可重复的数据引擎，用 800 万条合成的陈述-证明对微调 DeepSeekMath-Base 7B，在 Lean 4 miniF2F 上达到 52.0%（test，cumulative）与 46.3%（64 次采样），把形式化定理证明的数据瓶颈转成了可扩展的数据合成问题。**

- **解决什么问题**：形式化证明语料远少于自然语言与代码；已有树搜索 / 强化学习方法受搜索空间与平行语料不足限制；此前自动形式化得到的数据集规模太小，难以充分训练 LLM。
- **核心想法**：不是只在人工写好的 Lean 定理上找证明，而是从大量非形式竞赛题出发，先合成形式化陈述，再用模型评分与“假设否决”过滤掉低质量、空洞或假设自相矛盾的陈述，最后让模型批量生成整段证明并由 Lean 4 验证；验证通过的原陈述证明与否定陈述证明都回流训练。
- **怎么做到**：以 DeepSeekMath-Base 7B 为基座，用 MMA 数据先微调成初始 prover；从 869,659 道非形式题自动形式化，筛出 712,073 条高质量陈述；每条陈述对原命题 $P$ 与否定 $\neg P$ 并行搜索证明，命中任一即停；通过验证的陈述-证明对用于微调下一轮 prover，迭代多轮（Table 4 报告 iteration 0–4），最终合成 8,066,621 条数据。
- **关键结果**：miniF2F-test 上 greedy 30.0%，64/128 次采样 46.3%，65536 次采样 50.0%，cumulative 52.0%；miniF2F-valid cumulative 60.2%。相同基准上 GPT-4-turbo 0409 为 23.0%（64 次）、DeepSeekMath-Base 为 27.5%（128 次），树搜索 / 强化学习方法 Hypertree Proof Search 为 41.0%（test，64×5000）。FIMO 上 §4.2 报告 149 题，每题 4096 次尝试时共证出 5 题（摘要写 5/148），GPT-4 为 0 题。
- **定位**：一条“以合成数据为核心”的整段证明（whole-proof generation）路线，推理时不需要与验证器逐步交互；代价是只覆盖初高中与本科竞赛的代数、数论为主的题目，且依赖 Lean 4 与固定 mathlib 版本。

---

## 问题

### 形式化证明的语料瓶颈

形式化数学语言（Lean、Isabelle、Coq）能让机器逐行检查证明，但会写形式化证明的人很少，公开的定理-证明对规模远小于自然语言数学题。已有的神经定理证明工作大多走两条路：

1. **逐步搜索**：模型生成策略步骤，验证器返回证明状态，再做树搜索或强化学习。搜索空间很大，推理成本高，而且每一步都要与验证器交互。
2. **自动形式化**：把自然语言题翻译成形式陈述，再用规则或 LLM 合成证明数据。此前数据集规模有限，对 LLM 的训练收益也有限。

本文要回答的是：能不能从互联网上大量的非形式数学题出发，批量生产**足够多、质量足够好**的 Lean 4 陈述-证明对，并把模型自身迭代地变强。

### 两个具体难点

- **质量问题**：自动形式化出来的陈述可能过于简单（没有训练价值），也可能虽然可证但假设自相矛盾，结论在数学上空洞（例如假设对所有复数 $z$ 都有 $z^2=-1 \wedge z^3=-1 \wedge z^6=1$）。这类陈述必须在大规模证明前剔掉。
- **规模与浪费**：即使过了质量过滤，作者观察到仍**至少 20%** 的形式陈述是错误的；对不可证命题反复采样只会浪费大量计算资源。同时，自动形式化的陈述质量会随 prover 变强而提高，因此需要让“生成数据”和“训练 prover”互相带动。

### 本文的设定

- **基座**：DeepSeekMath-Base 7B（§4.1 称预训练语料含 1200 亿数学相关 token）。
- **题目范围**：高中与本科水平的竞赛题，重点是代数与数论，也有少量组合、几何和统计；从在线练习、考试和竞赛资源抓取并清洗出 869,659 道非形式题。
- **验证环境**：Lean 4 `v4.7.0-rc2`，mathlib 固定到 commit `64528268b3c2cf578639bc479828882a9ecd3a82`。
- **训练**：微调，global batch size 512，常数学习率 $1\times10^{-4}$，6,000 步 warmup，使用合成数据训练（原文未说明是否全参数）。

---

## 核心想法

### 1. 先造题，再造证明

把“缺乏形式化定理”变成“缺少形式陈述的自动翻译”和“缺少证明的自动搜索”两个可以批量执行的问题。869,659 道非形式题先被翻译成 Lean 4 陈述，于是形式陈述的数量不再受限于人工编写。质量不够的陈述在进入证明阶段前被过滤，避免把算力花在无意义的命题上。

### 2. 质量筛选放在证明之前：评分 + 假设否决

- **模型评分**：让 DeepSeek-Prover 按相关性、复杂度和深度、跨学科潜力、社区需求、创新性五条标准做 chain-of-thought 评级，等级为 `excellent`、`good`、`above average`、`fair`、`poor`，只保留前三档（Appendix A.1 给了完整 prompt）。作者称人工复核这些评分的结果与人类直觉和预期基本吻合。
- **假设否决（hypothesis rejection）**：给陈述的假设加上结论 `False`，让模型尝试证明。若能证出 `False`，说明原假设不一致、原陈述没有数学意义，直接剔除。论文给出的例子是 `∀z : C, z^2 = -1 ∧ z^3 = -1 ∧ z^6 = 1` 这类不可能假设，模型用 `simpa using h0 1` 即可证出矛盾。

两步合计留下 712,073 条高质量陈述。评分过滤和假设否决解决的是不同问题：前者去掉“太简单/没意思”，后者去掉“前提自相矛盾所以任何结论都成立”。

### 3. 并行证明原命题与否定命题

对每条陈述 $P$，同时启动两条证明搜索：一条在当前假设 $\Gamma$ 下证明 $P$（$\Gamma \vdash P$），另一条证明 $\neg P$（$\Gamma \vdash \neg P$），每方向最多尝试 $k$ 个证明，谁先通过 Lean 4 验证就终止整条样本。这样做有两个好处：

- **提早止损**：若 $P$ 是错的（自动形式化常见失败），证明 $\neg P$ 可在命中时立即终止，无需在 $P$ 上耗尽采样。逻辑上 $P$ 与 $\neg P$ 不可能在一致的形式系统中同时可证，因此任一方向验证通过即可停止另一方向。
- **数据增广**：否定命题的证明同样通过验证，也进入训练集。原文说明，验证通过的证明无论针对原命题还是其否定，都会聚合起来继续训练 DeepSeek-Prover（转述）。

### 4. 用合成数据训练自己，再生成更好的数据

每轮把新合成的陈述-证明对加入训练，得到更强的 prover，再用于下一轮的自动形式化、评分与证明。作者报告这一循环在 miniF2F 上逐轮提升（Table 4，pass@128：iteration 0 的 38.1%/34.0% 到 iteration 4 的 59.4%/46.3%），因此最终数据质量也随轮次提高；循环持续到收益不再明显为止。

---

## 方法

### 符号表

原文没有编号公式。下表与后面的流程式是为了复述 §3 的数据流而引入的记号，不是原文公式。

| 符号 | 含义 | 取值 / 维度 |
| --- | --- | --- |
| $\mathcal{D}_{\mathrm{info}}$ | 非形式数学题集合 | 869,659 道（原文 §3.1） |
| $\mathrm{Prover}_t$ | 第 $t$ 轮迭代后的 DeepSeek-Prover | 基于 DeepSeekMath-Base 7B；$t=0$ 为用 MMA 微调后的初始版本（本笔记按 §3 流程约定） |
| $\mathcal{S}$ | 第 $t$ 轮自动形式化得到的 Lean 4 陈述集合 | 原文未给筛选前总数；本笔记加上轮次下标 $t$ |
| $s$ | 集合 $\mathcal{S}$ 中的单条 Lean 4 陈述 | Lean 4 命题 |
| $q(s)$ | 陈述 $s$ 的质量评级 | `excellent`、`good`、`above average`、`fair`、`poor` 五档 |
| $\mathrm{HypOK}(s)$ | 假设否决检查通过（无法用 $s$ 的假设证出 `False`） | 真 / 假 |
| $\mathcal{S}_{\mathrm{hq}}$ | 第 $t$ 轮通过评分与假设否决的高质量陈述集合 | 712,073 条（原文 §3.2）；本笔记加上轮次下标 $t$ |
| $P_s$、$\neg P_s$（正文简述为 $P$、$\neg P$） | 高质量陈述 $s$ 对应的 Lean 4 命题及其否定 | Lean 4 命题 |
| $P'$ | 进入数据集的证明所对应的命题，取 $P_s$ 或 $\neg P_s$ | Lean 4 命题 |
| $\Gamma$ | 陈述 $s$ 所带的假设/局部上下文；原文 §3.3 直接使用 $\Gamma \vdash P$，未另给定义 | Lean 4 局部假设 |
| $p$ | 一次生成的完整 Lean 4 证明脚本 | 由 $\mathrm{Prover}_t$ 生成、$\mathrm{Lean4}(p)$ 验证的代码 |
| $k$ | 每个方向最多尝试的证明采样数 | 原文只写 up to $k$，未给出 $k$ 的取值 |
| $\mathrm{Lean4}(\cdot)$ | Lean 4 形式验证器 | `v4.7.0-rc2`，mathlib commit `64528268…`；输出通过 / 失败 |
| $\mathcal{T}_t$ | 第 $t$ 轮合成并通过验证的陈述-证明对 | 单轮数量原文未给；最终数据集合计 8,066,621 条（Table 5） |
| $t$ | 迭代轮次 | Table 4 报告 0–4 轮 |

### 前置知识：读懂本节所需的背景

1. **Lean 4 与 Mathlib**：Lean 4 是交互式定理证明器，命题和证明都写成程序，内核逐步检查每一步是否合法。Mathlib 是 Lean 的形式化数学库。本文所有“正确”都以 Lean 4 编译通过为准，不是自然语言判断。
2. **自动形式化（autoformalization）**：把自然语言陈述翻译成形式系统里的命题。翻译错误会带来两类脏数据：陈述太简单没有训练价值，或陈述有误/假设矛盾导致“证出来也没用”。MMA 数据集（Jiang et al., 2023）把 Mathlib 的形式陈述反向翻译成自然语言，本文用它对基座做初始微调。
3. **整段证明生成（whole-proof generation）**：模型一次性生成完整证明脚本，交给 Lean 4 整体验证；相对逐步搜索，它不需要推理时反复调用验证器，可以靠多次采样（pass@$k$）提升命中率。
4. **pass@$k$ 与 cumulative**：pass@$k$ 表示前 $k$ 次生成中至少有一次通过验证；论文 Table 1 中 DeepSeek-Prover 另有 cumulative 行（60.2%/52.0%），原文未单独写定义，按表格语境可理解为“累计所有采样尝试的通过率”。

### 数据流（原文 §3，本笔记整理为流程式）

```math
\begin{aligned}
\mathcal{S}_t
  &= \mathrm{Autoformalize}\big(\mathrm{Prover}_t,\ \mathcal{D}_{\mathrm{info}}\big),\\
\mathcal{S}_{\mathrm{hq},t}
  &= \{\, s\in\mathcal{S}_t : q(s)\in\{\text{excellent},\text{good},\text{above average}\}\ \wedge\ \mathrm{HypOK}(s) \,\},\\
\mathcal{T}_t
  &= \{\, (P',p) : s\in\mathcal{S}_{\mathrm{hq},t},\ P'\in\{P_s,\neg P_s\},\ \mathrm{Lean4}(p)=\checkmark,\ p\text{ 证明 }P' \,\},\\
\mathrm{Prover}_{t+1}
  &= \mathrm{FineTune}\big(\mathrm{Prover}_t,\ \mathcal{T}_t\big).
\end{aligned}
```

逐项读法：第一式用第 $t$ 轮 prover 把非形式题集 $\mathcal{D}_{\mathrm{info}}$ 翻译为 Lean 4 陈述集 $\mathcal{S}_t$，这一步的 prompt 见 §3.1（Appendix A.2 给了自动形式化示例）；第二式只保留质量评级在前三档、且假设否决检查通过的陈述 $\mathcal{S}_{\mathrm{hq},t}$；第三式让 §3.3 的并行证明搜索对每条高质量陈述 $s$ 生成证明 $p$，$P_s$ 表示 $s$ 的命题，只有 Lean 4 验证通过的 $(P',p)$ 才进入 $\mathcal{T}_t$，$P'$ 既可以是原命题 $P_s$ 也可以是其否定 $\neg P_s$；第四式用 $\mathcal{T}_t$ 微调出下一轮 prover。训练超参数（global batch 512、常数学习率 $1\times10^{-4}$、6,000 步 warmup）见 §4.1；原文没有给出每轮的具体数据混合比例与 $k$ 的取值。

![图 1：DeepSeek-Prover 的五阶段数据合成循环](assets/figure1-pipeline.png)

*Figure 1（原文 p4）：1. Autoformalization → 2. Model Scoring and Hypothesis Rejection → 3. Statements Proving → 4. Fine-Tuning Prover → 5. Repeat。下方虚线框展开证明阶段的并行结构：同一批候选陈述同时送入“证明原陈述”和“证明否定陈述”两条分支，由 Lean 形式验证器判定，先成功者输出到合成数据并触发 STOP 终止另一分支。图片取自 arXiv v1 HTML 的原始资产 `pipeline.png`（1330×709，CC BY 4.0），与 PDF p4 的 Figure 1 逐项一致。*

### §3.1 自动形式化

- 用 DeepSeekMath-Base 7B 初始化 prover，先在 MMA 数据集上微调，使其能把自然语言题翻译成结构化 Lean 4 声明。
- 数据来自对在线练习、考试与竞赛资源的抓取和清洗；论文观察到，条件显式、目标明确的题目通常比需要复杂定义和构造的高等数学题更容易形式化。
- 翻译时给模型的 prompt 采用固定模板（§3.1）：`Mathematical Problem in Natural Language:` 后接 `{$informal_statement_with_answers}`，再要求 `Translate the problem to Lean 4 (only the core declaration):` 并给出 `lean4` 代码块；`Response:` 段返回 `{$formal_statement}`。输出只要求核心声明，不含证明。

### §3.2 质量过滤

1. **模型评分**：论文用 5 条标准的评分 prompt（Appendix A.1），要求模型输出 `Translate the code to natural language`（原文如此，实际指自然语言解释）、`Analysis` 和 `Assessment` 三段，最后给出五档评级之一；`fair` 与 `poor` 被剔除。评分时以 miniF2F-valid 的若干陈述作为 few-shot 示例。
2. **假设否决**：让模型证明“在原陈述的假设下 `False`”。若可证，说明假设不一致，原陈述被剔除。论文 §5.2 给出一个例子：原题给定非零实数 $a,b,c$ 与矩阵 $\begin{pmatrix}a&b&c\\1&4&9\\3&1&2\end{pmatrix}$，条件是该行列式等于 $D$，要求证 $D^2=154$；模型把条件形式化成 `∀a b c, a≠0 ∧ b≠0 ∧ c≠0 → det ... = D`，即认为对所有非零 $a,b,c$ 都成立，假设过强。模型进一步用 `have h1 := h0 1 2 3; have h2 := h0 1 4 9; simp ...; linarith` 由该形式化陈述证出 `False`，从而把它剔除。
3. 两者结合得到 712,073 条高质量陈述。§5.2 另给了这个例子的正确形式化版本，Appendix A.2 给了多个自动形式化示例。

### §3.3 证明搜索与数据聚合

- 对每条高质量陈述 $P$ 同时运行 $P$ 与 $\neg P$ 两条证明搜索，每条最多尝试 $k$ 个证明；任一方向第一次通过 Lean 4 验证即终止两条分支。
- 作者观察：即使经过质量过滤，仍有至少 20% 的陈述是错误的；若用朴素串行方式在错误陈述上耗尽采样，算力浪费很大。否定分支让“证明 $P$ 是错的”变成一次有效的早停与数据增广。
- 通过验证的原命题证明或否定命题证明都汇入合成数据。原文强调：即使原陈述本身是错的，其否定陈述的证明也是有效数据。

### §3.4 迭代增强

- 每一轮用新合成的数据继续微调 DeepSeek-Prover，再用更新后的模型做下一轮自动形式化、评分和证明。论文说迭代持续到改进变得 marginal（即收益不再明显），并称由此得到的 theorem-proof 对质量逐轮提高。
- 实验上 §4.3.3 用 iteration 0–4 报告消融（见下）；但没有说明每一轮具体用了哪些数据、各轮数据量如何增长，以及 8,066,621 条总数据在各轮之间如何分配。

---

## 主要结果

### 评测设置

- **miniF2F**：Lean 4 版本（LeanDojo 的 `miniF2F-lean4`），244 道 validation + 244 道 test，题目覆盖从基础算术到 AIME、AMC、IMO 级别的竞赛题。
- **FIMO**：§4.2 称 149 道来自 IMO shortlist、翻译成 Lean 4 的形式题；摘要写 5/148。
- **指标**：pass@$k$ 表示 $k$ 次生成中至少一次通过 Lean 4 验证；DeepSeek-Prover 另报 cumulative 指标（定义未单独说明）。

### Table 1：miniF2F 上的对比（原文全表，逐格核对转写）

| 方法 | 模型规模 | 生成次数 | miniF2F-valid | miniF2F-test |
| --- | ---: | ---: | ---: | ---: |
| *Tree Search Methods* | | | | |
| COPRA (GPT-3.5) [Thakur et al., 2023] | - | 1 × 60 | - | 9.0% |
| COPRA (GPT-4) [Thakur et al., 2023] | - | 1 × 60 | - | 26.6% |
| Proof Artifact Co-Training [Han et al., 2021] | 837M | 1 × 8 × 512 | 23.9% | 24.6% |
| Proof Artifact Co-Training [Han et al., 2021] | 837M | 8 × 8 × 512 | 29.3% | 29.2% |
| ReProver [Yang et al., 2024] | 229M | 1 × 3751 | - | 25.0% |
| Llemma [Azerbayev et al., 2023] | 7B | 1 × 3200 | - | 26.2% |
| Llemma [Azerbayev et al., 2023] | 34B | 1 × 3200 | - | 25.8% |
| Curriculum Learning [Polu et al., 2022] | 837M | 1 × 8 × 512 | 33.6% | 29.6% |
| Curriculum Learning [Polu et al., 2022] | 837M | 8 × 8 × 512 | 41.2% | 34.5% |
| Curriculum Learning [Polu et al., 2022] | 837M | 64 × 8 × 512 | 47.3% | 36.6% |
| Hypertree Proof Search [Lample et al., 2022] | 600M | cumulative | 58.6% | - |
| Hypertree Proof Search [Lample et al., 2022] | 600M | 64 × 5000 | - | 41.0% |
| *Whole-Proof Generation Methods* | | | | |
| GPT-4-turbo 0409 | - | 64 | 25.4% | 23.0% |
| DeepSeekMath-Base [Shao et al., 2024] | 7B | 128 | 25.4% | 27.5% |
| DeepSeek-Prover | 7B | cumulative | **60.2%** | **52.0%** |
| DeepSeek-Prover | 7B | 1 (greedy) | - | 30.0% |
| DeepSeek-Prover | 7B | 64 | - | 46.3% |
| DeepSeek-Prover | 7B | 128 | - | 46.3% |
| DeepSeek-Prover | 7B | 8192 | - | 48.8% |
| DeepSeek-Prover | 7B | 65536 | - | 50.0% |

表中粗体为原文 Table 1 对 DeepSeek-Prover cumulative 行的加粗，分组标题按原文使用斜体；其余行按原文数值转写，原文没有加粗其他行。

### 主要结论

- **整体领先，但 valid 上对树搜索优势很小**：miniF2F-test 上 DeepSeek-Prover 的 cumulative 52.0% 明显高于最好的树搜索方法 Hypertree Proof Search 的 41.0%，也高于 GPT-4-turbo 0409 的 23.0% 与 DeepSeekMath-Base 的 27.5%；miniF2F-valid 上 60.2% 只比 Hypertree Proof Search 的 58.6% 高 1.6 个百分点（本笔记差值）。
- **随采样次数扩展**：test 上 greedy 30.0% → 64 次 46.3% → 128 次 46.3% → 8192 次 48.8% → 65536 次 50.0% → cumulative 52.0%。64 与 128 次结果相同，65536 次到 cumulative 仍有提升；整体呈边际收益递减（本笔记观察）。
- **FIMO**：每题 100 次尝试证出 4 题，提升到每题 4096 次尝试后共证出 5 题；GPT-4 一题未证出。§4.2 写 FIMO 共 149 题，摘要写 5/148，两处分母不一致。
- **消融的共同结论（均在 miniF2F 上以 pass@128 报告）**：
  - **大规模自动形式化有效（Table 2）**：用 0.238B token 的 Mathlib 证明数据微调得到 30.3%/31.2%，用 3.108B token 的自动形式化数据得到 48.8%/42.6%，表中 `-` 行为 25.4%/27.5%（与 Table 1 的 DeepSeekMath-Base 7B 一致）。注意两组训练 token 数不同，不是等 token 对照。
  - **评分过滤有效（Table 3）**：用高分档（excellent/good/above average）数据训练得到 48.8%/42.6%，用低分档（fair/poor）数据得到 41.4%/38.1%，test 差 4.5 个百分点。
  - **迭代增强有效（Table 4）**：iteration 0→4 依次为 valid 38.1%→45.1%→49.2%→54.5%→59.4%，test 34.0%→39.3%→41.4%→45.1%→46.3%。
  - **合成数据规模有效（Table 5）**：数据量 1,000 → 10,000 → 100,000 → 1,000,000 → 8,066,621 时，valid 为 22.95%→32.79%→36.07%→39.34%→42.62%，test 为 24.18%→31.97%→37.7%→38.11%→40.16%。
- **跨表数值不能直接横比**：Table 4 的 iteration 4（pass@128 为 59.4%/46.3%）、Table 2 的 Autoformalized Statements 行与 Table 3 的高分档行（均为 48.8%/42.6%）、以及 Table 5 的 8,066,621 条数据模型（42.62%/40.16%）都是 pass@128，但数值不同，原文没有逐项说明训练配方差异。

---

## 边界与局限

**作者承认的：**

- 当前工作主要覆盖初高中与本科竞赛的代数、数论，以及少量组合、几何和统计；作者在结论中把扩大题目类型与多样性列为未来工作。

**读者判断：**

- **只在单一 Lean 4 / Mathlib 版本上验证**：全部实验限定在 Lean 4 `v4.7.0-rc2` 与固定 mathlib commit 上，没有其他证明助手或版本的评测。
- **未报告数据去污染 / 留出检查**：训练题来自抓取的考试与竞赛资源，评测集 miniF2F / FIMO 也是竞赛题；论文没有说明如何排除题目重叠，也没有报告与 miniF2F-valid 的相似度检查。此外评分模型的 few-shot 示例直接取自 miniF2F-valid。
- **双分支证明搜索的实际收益没有单独测量**：论文给出至少 20% 陈述错误的观察和并行早停机制，但没有报告并行与串行的采样数 / 时间 / 算力对比，也没有单独消融假设否决。论文只按生成次数报告 pass@$k$，没有给每题验证调用成本或墙钟时间。
- **迭代与数据配方不完全透明**：8,066,621 条总数据与 712,073 条高质量陈述之间的关系（每条陈述可生成多少证明、各轮如何累加、是否按轮次去重）未说明；Table 4 与 Table 5 在不同消融设置下给出的 final pass@128 不一致。
- **评测面较窄**：本文没有在逐步交互式设定下评测自己的模型，评测只覆盖整段证明生成 + miniF2F/FIMO 两个 Lean 4 基准，没有其他证明助手（Isabelle/Coq）或更广泛数学领域的评测。
- **资源发布是未来时**：摘要说数据集与模型“will be made available”，结论与 Broader Impact 称 open-sourcing / directly releasing code, model, and data，但 v1 没有给出代码仓库、数据集地址或许可；训练数据许可与抓取版权情况也未说明。

---

## 与其他工作的关系

- **基座 DeepSeekMath-Base 7B** 来自同机构的 DeepSeekMath（`notes/papers/2402.03300-v3-deepseekmath/note.md`，编号 00057）；本文只在其上做合成数据微调，未报告结构改动。
- **自动形式化线**：初始微调用 MMA（Jiang et al., 2023）；与 Wu et al., 2022 和 Huang et al., 2024 的 MUSTARD 等自动形式化路线相比，主要区别是把规模扩到 869,659 道非形式题、最终合成 800 万条陈述-证明对。
- **同系列后续**：README 还收录 DeepSeek-Prover-V1.5（00244）与 DeepSeek-Prover-V2（00249），本次未读取其原文；阅读本笔记时不要把后续版本的 RL / 子目标分解等机制默认为本文已有内容。

<!-- 维护档案见同目录 audit.md -->
