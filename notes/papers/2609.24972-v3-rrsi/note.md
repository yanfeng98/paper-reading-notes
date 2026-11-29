# RRSI: Regularized Recursive Self-Improvement of Agent Harnesses

## 来源信息

| 项 | 内容 |
| --- | --- |
| 标题 | RRSI: Regularized Recursive Self-Improvement of Agent Harnesses |
| 作者 | Peng Xia¹,²\*, Rujun Han, Zifeng Wang, Yanfei Chen, Yufan Zhuang, Yoonho Lee³, Chengsong Huang⁴, Han Yu, Zhongying CuiZhu, Yifei Ming, Huaxiu Yao², Burak Gokturk, Tomas Pfister, Chen-Yu Lee（¹ Google Cloud AI Research；² UNC-Chapel Hill；³ Stanford；⁴ Washington University in St. Louis；\* p.1 脚注：Peng 在 Google Cloud AI Research 做 Student Researcher 期间完成） |
| 机构 | Google Cloud AI Research（第一机构） |
| 来源 | [arXiv:2609.24972v3](https://arxiv.org/abs/2609.24972v3)（cs.LG; cs.AI; cs.CL）；v1 2026-09-21 → v3 2026-10-04，本笔记基于 v3；仓库清单 00212 |
| 代码 | <https://github.com/google-research/rrsi>（Apache-2.0）；项目页 <https://regularized-rsi.com/> 提供逐轮 Evolution Explorer |
| 阅读日期 | 2026-10-07 |

---

## 核心结论

一句话：**RRSI 把「用 agent 自己跑出的反馈反复改 harness」这类 RSI 的失败诊断成过拟合——不是搜得不够，而是有限 evolve set 被反复自适应复用——然后用三类经典正则的功能类比（外加噪声地板与泄漏筛查）去限制搜索轨迹（而非编辑空间），换来「evolve 涨得最少、留出涨得最多、token 还更省」。**

- **问题**：harness 演进本质是在有限 evolve set 上的自适应经验优化；候选的提出依赖前几轮在同一批任务上的测量，于是会以三种耦合方式过拟合——benchmark-specific fitting、noise chasing、complexity accumulation。
- **核心想法**：不限制「能改什么」（9 类组件全部开放），只在提议与选择两侧加三类经典正则的功能类比——退火编辑预算对应 $L_0$、结构剪枝对应 Lasso/$L_1$、成本准入对应 Ridge/$L_2$——外加噪声地板与泄漏筛查；目标函数里没有范数惩罚项。
- **怎么做到**：一轮 = 分析失败反馈 → 按预算起草 $m=2$ 个候选 → 评测前读 diff 筛查泄漏 → 在完整 evolve set 上评估 → 非补偿准入（噪声地板、成本准入、领域守卫）→ 在可准入者中取分最高者。
- **关键结果**：Terminal-Bench 2.1 evolve 分 +6.0；六个留出 split 无一退步，OOD 最多 +4.7（JobBench）；是最省的演化臂（2.42M vs 无约束演化的 3.80M policy tokens/trial，约 −36%）。
- **定位**：贡献集中在「怎么提议、怎么接受」的准则，与「用什么模型当 proposer」正交；适合需要一个可迁移筛选器的人。

---

## 问题

「不改权重、只改 harness」是一条被寄望的 RSI 路线：prompts、控制流、工具接口、记忆与上下文管理围绕冻结模型自动改写（§1、§2）。harness 决定 agent 能做什么，所以这条路线理论上能在没有新权重的情况下持续涨分。

已有方法的共同循环（§2）只有四步：第 $t$ 轮把当前 harness $H_t$ 在 evolve set 上跑出轨迹、汇总失败反馈 $\mathcal{F}_t$ → proposer 生成候选 → **在同一批 evolve set 上评估** → 取分最高者当下一轮 incumbent。

问题出在最后两步。候选的提出条件于前几轮在同一批任务上的测量，所以这是一个**在有限 evolve set 上的自适应经验优化**：同一份数据既参与提议又参与选择，测量本身会被选择行为污染。论文把它类比为「在极强表达力的搜索空间上反复用同一份留出数据做选择」。

这种复用表现为三种耦合的失效行为（§1）：

| 失效 | 表现 | 对应正则（笔记归纳） |
| --- | --- | --- |
| benchmark-specific fitting | 把评测集特有内容（任务名、实体名、评分体系）写进 harness | 泄漏筛查 + 编辑预算 |
| noise chasing | 在有限样本的噪声里挑赢家，把随机波动固化成永久状态 | 噪声地板 $\delta$ |
| complexity accumulation | 堆上下文与推理成本换 evolve 分 | 成本准入 + 结构剪枝 |

右列不是原文表格，是笔记按 §3 机制归纳的对应关系。

论文的证据是：Meta-Harness 在 Harvey LAB 的 evolve 集上 93.0（高于 RRSI 的 90.5），但 OOD 平均只有 40.6；AHE 与 TTHE 的 OOD 平均甚至低于未演化的 $H_0$（39.2 / 38.0 vs 39.7）。**evolve 分与留出分可以脱钩，而且脱钩方向与「谁更会搜」无关。**

本文的设定有三条前提：策略模型全程冻结；每个领域只在一个 suite 上演化，再原样跑到留出集；「能改什么」不设限——9 类组件都可增删改，$\Omega(H)$ 保持开放。要正则化的是**搜索轨迹**，不是编辑空间。

---

## 核心想法

### 一句话

不是搜得不够，而是搜的东西会过拟合；所以不动「能改什么」，只动「怎么提议、怎么接受」。

### 直觉

harness 演进每一轮都在用同一小批任务做两件事：告诉 proposer 哪里失败、告诉选择器哪个候选更好。轮次一多，这两件事互相喂：上一轮在评测集上有效的偏方被写进 harness，下一轮的测量又在这个偏方上继续做，偏方于是被反复确认。

于是「evolve 分涨」可以来自三种与可迁移性无关的东西：记住了评测集的语境、追到了噪声里的赢家、用更多上下文与推理步骤硬换分。三种都不需要模型变强。

### 为什么这套约束能成立

泄漏筛查、噪声地板、成本准入与领域守卫是**非补偿性**的：每项都必须过，不能被另一项的高分补回来；结构剪枝则是跨轮的删除指令，不参与准入。

- 泄漏筛查在**评估之前**读 diff，把「写进评测语境」的候选直接挡掉，于是它拿不到虚高的 evolve 分，也不会污染后续的信用分配。
- 噪声地板要求候选不显著低于历史最佳（Eq 5），把「这次多对了几条」的随机波动挡在门外。
- 成本准入在涨幅超过噪声带时要求「多涨一分允许多花多少」（Eq 6–7；带内则走 Eq 17），把复杂度累积变成有价格的行为。
- 结构剪枝把最近若干轮都没有正增益的组件列为删除目标（Eq 11、14），防止只加不减。

提议侧的退火预算（Eq 4）解决另一个问题：一轮捆了多个改动，涨分也不知道是谁的功劳。把预算从 $b_{\max}$（3 或 4）退到接近 1（按向上取整，最后一轮实际是 2，见方法节），后期每次接受都接近单一可归因的编辑；台账（Eq 10）再把被否掉的机制留作负证据。停滞时把槽位让给从未被编辑过的组件（Eq 13），是对「只在已验证方向上深化」的对冲。

### 与已有做法的区别

Meta-Harness、AHE、TTHE、HarnessX 主要在**加能力**：更强的提案策略、更细的反馈、更结构化的 harness 表示。RRSI 不加能力，只在提议与接受两侧加约束；它与「用什么模型当 proposer」正交。

与经典正则化的关系是**功能类比**，不是数学等价：$L_0$ 对应「一次更新的活跃编辑数有上限」，$L_1$ 对应「删掉离散组件」，$L_2$ 对应「抑制整体资源足迹」。作者在 §3.1 与附录 D 开头都强调这一点——这里没有带范数惩罚的目标函数。

### 一个走通的例子

agentic workspace 的 20 轮里共评估 32 个候选，只接受 4 处编辑，全部接在基础 harness 已有的「最终提交前回弹」上：一次覆盖度与深度复查，三个标准库探针（把交付物读回来，指出缺什么，例如未展开的算术简写、某个产出文件里缺失的源值）。

这四个编辑能迁移，是因为探针报告的是**文件的结构性事实**，既不带 rubric 词汇也不带领域词汇；换到 JobBench / GDPval / APEX-Agents 仍然触发。作为对照，Meta-Harness 的 730 词工作法复述了 evolve suite 的评分体系（「交付物按逐条 rubric 打分、只读文件」），TTHE 的 8,500 词协议块里约 1,000 词只在 redline / markup / tracked-changes 这类体裁下触发——前者拟合评分器，后者拟合体裁。

### 代价

- **evolve 分涨得慢**：20 轮只接受 4 处编辑，Harvey LAB 上只涨 1.1，四个 baseline 涨 1.3–3.6。卖点不是更快涨分。
- **门槛依赖可信的测量**：噪声带 $\delta$ 由未改动 $H_0$ 的重复评测估计，任务量小或 judge 方差大时估计不稳。
- **需要读 diff 的 critic**：泄漏筛查读的是候选的实际 diff、不是提案说明，要求 critic 能判断「声明的组件是不是 diff 实际改的」。
- **省 token 部分是设计结果**：成本门槛直接拒绝贵的候选，「更省」与「不接受某些涨分」是同一件事的两面。

---

## 方法

### 符号表

| 符号 | 含义 | 取值 / 维度 |
| --- | --- | --- |
| $t$, $T$ | 演化轮次下标、总轮数 | $t=0,\dots,T-1$；$T=20$（coding / agentic）、40（engineering） |
| $\pi$, $A=(\pi,H)$ | 冻结的 backbone policy、由 policy 与 harness 组成的 agent | $\pi$ 全程冻结 |
| $D_{\text{evolve}}$ | 用于提议与选择的 evolve 任务集 | 每个领域一个 suite |
| $H_t$ | 第 $t$ 轮的 incumbent harness；$H_0$ 为未演化的基础 harness | 当前被演化的 harness |
| $H'$ | 候选 harness | $H'\in\Omega(H_t)$ |
| $\Omega(H_t)$ | 从 $H_t$ 出发经任意源码编辑可达的 harness 空间 | 9 类组件可增删改，保持开放 |
| $\mathcal{H}_t$ | 本轮提议出的候选集合 | $\lvert\mathcal{H}_t\rvert=m=2$（原文 Eq (2) 记 $m_t$） |
| $P_0$ / $P_{\mathrm{reg}}$ | 无约束 / 受正则约束的提议分布 | 原文 Eq (2) / Eq (8) |
| $\mathcal{F}_t$ | 当前轮由 analyst 汇总的失败反馈 | 由 $H_t$ 在 evolve set 上的轨迹得到 |
| $\mathcal{L}_t$ | 编辑台账 | 七元组，原文 Eq (10) |
| $b_t$ | 一轮可独立归因的编辑数上限 | $b_{\min}=1$，$b_{\max}=3$ 或 4 |
| $z_t$, $E_t$ | 候选对编辑池的选择向量、该轮原子编辑池 | $z_t\in\{0,1\}^{\lvert E_t\rvert}$，$\lVert z_t\rVert_0\le b_t$；$E_t$ 每轮从 $\Omega(H_t)$ 重抽、大小可变（原文 D.2） |
| $\mathcal{E}_t$ | 结构化探索指令 $(\sigma_t,U_t,m_{\mathrm{draft}})$ | 原文 Eq (13) 写作 $E_t$（与 §D.2 的原子编辑池同形不同物）；本笔记用花体区分 |
| $\mathcal{B}_t$ | 结构剪枝的删除目标组件集合 | 原文 Eq (14) |
| $\mathcal{A}_t$ | 可准入候选集合 | 泄漏筛查已过，且 Eq (5)、Eq (7)/Eq (17)、领域守卫全过者；为空则保留 $H_t$ |
| $\mathrm{DomainGuard}(H_t,H')$ | 每个领域实例自定义的额外准入检查 | 原文未展开；Algorithm 2 只写 “per-domain specific checks”，§D.3 写 “any domain guard the instance defines” |
| $S(H;D)$, $C(H;D)$ | 任务集 $D$ 上的期望分数、期望 policy-token 成本 | 原文 Eq (1) |
| $r(x,\tau)$, $c(\tau)$ | 任务 $x$ 上轨迹 $\tau$ 的验证器分数、消耗的 policy token 数 | $r\in[0,1]$ |
| $\hat{S}(H)$, $\hat{C}(H)$ | 有限 $k$ 次 trial 的经验分数、经验成本 | 原文 Eq (3) |
| $S^{\star}$ | 已接受 incumbent 在 **evolve set** 上达到过的最好分（Algorithm 2 用 $\hat S_{t+1}$ 更新） | 只升不降 |
| $\delta$ | 经验噪声带 | 0.017 / 0.004 / 0.020（三领域） |
| $\Delta S$, $\Delta C$ | 相对 incumbent 的分数变化、成本相对变化 | 原文 Eq (6)：$\Delta S=\hat S(H')-\hat S(H_t)$，$\Delta C=(\hat C(H')-\hat C(H_t))/\hat C(H_t)$ |
| $\beta_0$, $\beta_1$ | 零增益时的成本容忍度、每分增益允许的成本斜率 | 0.10 / 44.5 等（Table 5） |
| $w_s$, $w_c$, $w_n$ | 带内规则的分数、成本、结构新颖性权重 | 原文 §D.3 称见 Table 5，但该表未列；正文只说明 coding 取 $w_s=0$ |
| $\nu_t(H')$ | 候选触碰的、此前从未进入获胜编辑的结构组件类型数 | 原文 Eq (15)、(16) |
| $N_t(\ell)$ | 第 $t$ 轮前组件类型 $\ell$ 在已接受编辑记录中出现的次数 | 原文 §D.3 |
| $\mathrm{comp}(H')$ | 候选 $H'$ 触碰的组件类型集合 | 原文 §D.3 |
| $K$, $K_{\mathrm{str}}$ | 可编辑组件词表、享受新颖性加成的结构组件子集 | 9 类；$K_{\mathrm{str}}$ = `client_tool / skill / memory / subagent` |
| $\mathcal{T}_t$, $U_t$ | 已有至少一次被测量编辑的组件集合、从未被测量编辑过的组件集合 | $U_t=K\setminus\mathcal{T}_t$ |
| $\ell$, $t_i$, $\ell_i$, $h_i$, $d_i$, $n_t$ | 组件下标；第 $i$ 条台账记录的轮次 / 组件 / 假设 / diff；台账长度 | 原文 Eq (10)、(11) |
| $m$, $m_{\mathrm{draft}}$ | 每轮候选数、其中留给探索的槽位 | 2 / 1 |
| $w$, $\sigma_t$ | 停滞检测窗口、停滞标志 | $w=3$；$\sigma_t=\mathbf 1[\hat S_t-\hat S_{t-w}\le\delta]$ |
| $g_t(\ell)$, $n_{\mathrm{prune}}$ | 组件 $\ell$ 在最近 $n_{\mathrm{prune}}$ 轮内的最大 $\Delta S$、剪枝窗口 | 原文 Eq (11)；$n_{\mathrm{prune}}=4$ 或 5 |
| $k$, $a_i$ | 每任务每次评测的 trial 数、第 $i$ 条编辑记录是否随其候选成为当轮赢家 | 2 或 4；$a_i\in\{0,1\}$，原文 Eq (10) |

### 前置知识：读懂本节所需的背景

以下①–⑥均为**本笔记补充（前置）**；原文对应位置是 §2（①–②）、§3 与附录 D（③–⑤）、附录 C（⑥），本篇只给机制，以下按原文为准做自足化复述。文中的 “evolve set” 指 $D_{\text{evolve}}$，“留出集”指 ID held-out 与 OOD。

- **① agent harness 与「冻结模型、只改 harness」**（本笔记补充（前置））。agent 是 $A=(\pi,H)$：$\pi$ 是冻结的 backbone policy，$H$ 是权重之外的一切——系统/任务 prompt、控制流、工具接口与描述、memory/skill 文件、上下文管理。任务 $x$ 上轨迹 $\tau\sim A(\cdot\mid x)$，验证器给 $r(x,\tau)\in[0,1]$；harness 演化只把 $H$ 当优化变量，$\pi$ 全程不动。

- **② RSI（recursive self-improvement，递归自我改进）的提议—评估—选择循环**（本笔记补充（前置））。第 $t$ 轮先在 $D_{\text{evolve}}$ 上跑 $H_t$、汇总失败反馈 $\mathcal F_t$，再由 proposer 提议候选、在**同一批** evolve 任务上评估、取最高分者当 $H_{t+1}$。无约束版本是原文 Eq (2)：

```math
\mathcal H_t\sim P_0(\cdot\mid H_t,\mathcal F_t),\qquad
H_{t+1}=\arg\max_{H'\in\mathcal H_t\cup\{H_t\}}\hat S(H';D_{\text{evolve}}).
```

逐项读法：$\mathcal H_t$ 是本轮候选集，$P_0$ 是无约束提议分布，第二式在「本轮候选 ∪ 当前 incumbent」里取经验分最高者。同一份有限数据既参与提议又参与选择，循环因此是**自适应经验优化**；这是本文诊断的过拟合来源。

- **③ 各正则项在约束什么**（本笔记补充（前置））。提议侧：退火预算限制一轮捆绑的独立编辑数（A），台账把已否证的机制留作负证据（B），停滞时把槽位分给未探索组件（C）。选择侧：泄漏筛查在评测前拒绝 benchmark 特有逻辑（D），噪声地板阻止小幅回退累积（E），成本准入要求涨分覆盖资源增长（F），结构剪枝把近期无正增益的组件列为删除目标（G）。它们约束的是**搜索轨迹**，不限制 $H$ 能包含什么。

- **④ 为什么是 L0/Lasso/Ridge 类比，而不是加范数惩罚**（本笔记补充（前置））。原文 §3.1 与附录 D 开头明确：$L_0$ 只类比「一轮更新的活跃编辑数有基数上限」；Lasso/$L_1$ 只类比「删除离散组件，使保留的 harness 更稀疏」；Ridge/$L_2$ 只类比「抑制总资源足迹（policy token）的增长」。三者都作用在离散的提议/接受规则上，不是 $\lambda\lVert\theta\rVert_p$；候选仍按实测 $\hat S$ 排序，目标函数里没有惩罚项，组件也不是同一连续参数向量的坐标。

- **⑤ 接受准则、incumbent 与 held-in/held-out**（本笔记补充（前置））。候选必须非补偿地通过：评测前泄漏筛查 → 噪声地板（Eq 5）→ 成本分支（Eq 7 或 Eq 17）→ 领域守卫；在可准入集 $\mathcal A_t$ 中取 $\hat S$ 最高者，否则保留 $H_t$。$S^\star$ 只跟踪 **evolve set** 上的最好分且只升不降；ID held-out 与 OOD 不参与提议或接受，只用于最后报告——所以「被接受」不等于「留出一定更好」。

- **⑥ 四个直接 baseline 的路线**（本笔记补充（前置））。Meta-Harness 把 harness 工程写成对可执行 harness 代码的外层优化，proposer 看源码、分数与轨迹；AHE 是面向 coding harness 的可观测性驱动演化，把组件、执行经验与编辑结果组织成显式表示；TTHE 在测试时维护多个候选 harness，由 agentic judge 选一个延续到后续输入；HarnessX 把 harness 表示成模块化、带类型的原语组合，用轨迹反馈改写与选择配置。四者都属「加能力」路线；RRSI 与它们同 $H_0$、同 policy、同 evolve 集、同候选预算，只改提议与接受准则。

### 评测目标与估计量（原文 Eq (1)、(3)）

任务 $x$ 上 agent 产生轨迹 $\tau$ 与交付物，验证器给 $r(x,\tau)\in[0,1]$；$c(\tau)$ 是该轨迹消耗的 policy token 数。对任务集 $D$，分数与成本定义为

```math
S(H;D)=\mathbb E_{x\sim D}\mathbb E_{\tau\sim A(\cdot\mid x)}[r(x,\tau)],\qquad
C(H;D)=\mathbb E_{x\sim D}\mathbb E_{\tau\sim A(\cdot\mid x)}[c(\tau)].
```

逐项读法：$S$ 是任务集上的期望验证器分数，$C$ 是同分布下轨迹消耗的期望 policy-token 数；两者都先从任务集采任务、再从 agent 采轨迹。实际只能拿每任务 $k$ 次 trial 的经验估计（原文 Eq (3)）：

```math
\hat S(H)=\frac{1}{k\lvert D_{\text{evolve}}\rvert}\sum_{x\in D_{\text{evolve}}}\sum_{j=1}^{k}r\bigl(x,\tau_x^{(j)}\bigr),\qquad
\hat C(H)=\frac{1}{k\lvert D_{\text{evolve}}\rvert}\sum_{x\in D_{\text{evolve}}}\sum_{j=1}^{k}c\bigl(\tau_x^{(j)}\bigr).
```

逐项读法：$k$ 是每任务 trial 数（coding / agentic 为 2，engineering 为 4），$\tau_x^{(j)}$ 是任务 $x$ 的第 $j$ 条轨迹；$\hat S,\hat C$ 都是对完整 evolve set 的平均，不是抽样子集。RRSI 不优化带惩罚的目标：它保留这个 $\hat S$ 排序，只在 Eq (8) 的 argmax 前加可行域 $\mathcal A_t$。

### 一轮的数据流

按 Algorithm 1/2 与 §4.1 整理（步骤编号是本笔记的重排）：

1. **分析**：Claude Opus 4.8 analyst 在 evolve set 上跑当前 $H_t$，汇总跨轮失败反馈 $\mathcal{F}_t$（proposer / analyst / critic 与冻结 policy 同为 Claude Opus 4.8，只是角色不同；不是外部 LLM）；
2. **拟题**：算退火预算 $b_t$（Eq 4）、停滞标志 $\sigma_t$、未探索组件 $U_t$、剪枝目标 $\mathcal{B}_t$，proposer 从约 80 条编辑的池子里起草 $m=2$ 个候选；
3. **筛**（评测前）：critic 读候选 diff，拒绝含 evolve-suite 特有逻辑或「惰性机械」的候选；
4. **评**：通过筛查的候选在完整 evolve set 上并行评估 $k$ 次 trial，得到 $\hat{S}(H')$ 与成本；
5. **准入门**：噪声地板（Eq 5）→ 分支判据（超出噪声带用 Eq 6–7，带内用 Eq 17）→ 领域守卫；
6. **选择**：可准入者中取分最高者为 $H_{t+1}$，否则保留 $H_t$；更新 $S^{\star}$，把每个编辑连同 $a_i$ 记入台账。

![Figure 2：RRSI 的提议侧与选择侧正则](assets/figure2-rrsi-overview.png)

*图 2（原文 Figure 2，p.4）：A/B/C 为提议侧（退火预算、证据化信用分配、结构化探索），D/E/F/G 为选择侧（泄漏筛查、噪声地板、成本准入、结构剪枝）。*

### 提议侧：受正则约束的提议分布

原文 Eq (8) 把一轮演进写成：

```math
\mathcal{H}_t \sim P_{\mathrm{reg}}(\cdot \mid H_t, \mathcal{F}_t, \mathcal{L}_t, b_t, \mathcal{E}_t, \mathcal{B}_t) \subseteq \Omega(H_t), \qquad
H_{t+1} = \operatorname*{arg\,max}_{H' \in \mathcal{H}_t \cap \mathcal{A}_t} \hat{S}(H'),
```

逐项读法：$P_{\mathrm{reg}}$ 不是新目标函数，而是「在给定反馈、台账、编辑预算、探索指令、剪枝目标时的提议分布」，其中 $\mathcal{F}_t,\mathcal{L}_t$ 支撑证据化信用分配（B），$b_t$ 是退火预算（A），$\mathcal{E}_t$ 是结构化探索指令（C），$\mathcal{B}_t$ 是剪枝目标（G）；$\mathcal{H}_t\subseteq\Omega(H_t)$ 说明候选仍在开放编辑空间里，正则只改提议的偏好；第二式表示只有同时属于候选集与可准入集的 $H'$ 才能成为下一轮 incumbent，若 $\mathcal{A}_t=\varnothing$ 则原地不动。

**A. 退火编辑预算（Eq 4、9）。** 原文 Eq (4) 是预算的退火形状：

```math
b_t=\Big\lceil b_{\min}+(b_{\max}-b_{\min})\cdot\tfrac{1}{2}\big(1+\cos(\pi t/T)\big)\Big\rceil,
```

逐项读法：$b_t$ 是一轮里可独立归因的编辑数上限，从 $b_{\max}$ 余弦退火到 $b_{\min}=1$；$\lceil\cdot\rceil$ 保证取整后至少为 1。早期允许多个协同改动一起上，用于发现新机制；后期接近单一可归因的改动。**一个取整细节（复核时发现）**：算法按 $t=0,\dots,T-1$ 取 $b_t$，最后一轮 $t=T-1$ 的余弦值仍略大于 $-1$，向上取整后 $b_t=2$（$b_{\max}=3,T=20$ 时 $1.012\to2$；$b_{\max}=4,T=20$ 时 $1.018\to2$；$b_{\max}=4,T=40$ 时 $1.005\to2$），所以 $b_{\min}=1$ 是调度下界，实际最后一轮并未取到 1；原文没有讨论这个取整效应。附录 D.2 把它写成 $z_t$ 的基数约束（原文 Eq (9)）：

```math
\lVert z_t\rVert_0 \le b_t .
```

逐项读法：$z_t\in\{0,1\}^{\lvert E_t\rvert}$ 是候选对原子编辑池 $E_t$ 的选择向量，$z_{t,j}=1$ 表示纳入第 $j$ 条编辑；约束的是**一轮更新里捆绑的编辑数**，不是 harness 能包含哪些组件——后者始终开放。

**B. 证据化信用分配（Eq 10、11）。** 每个被评估候选中的每条原子编辑都记入台账：

```math
\mathcal L_t=\{(t_i,\ell_i,h_i,d_i,\Delta S_i,\Delta C_i,a_i):i\le n_t\},\qquad a_i\in\{0,1\},
```

逐项读法：$t_i,\ell_i,h_i,d_i$ 是轮次、组件、假设与候选源码 diff；$\Delta S_i,\Delta C_i$ 是该候选的实测变化；$a_i=1$ 当且仅当该编辑所在候选成为当轮赢家、进入接受路径。同一候选的多条编辑共享该候选的 $\Delta S_i,\Delta C_i$ 与轮次结果；被否掉的机制留作负证据，已成功的机制保留信用。组件级摘要为（原文 Eq (11)）：

```math
\mathcal T_t=\{\ell_i:i\le n_t\},\qquad
g_t(\ell)=\max\{\Delta S_i:\ell_i=\ell,\ t-t_i\le n_{\mathrm{prune}}\},\quad \max\varnothing=-\infty .
```

逐项读法：$\mathcal T_t$ 是至少有一条被测量编辑的组件集合；$g_t(\ell)$ 是组件 $\ell$ 在最近 $n_{\mathrm{prune}}$ 轮内的最好实测增益。因为捆绑编辑共享候选级测量，预算退到 1 后这份证据才更容易归因到单个组件。

**C. 结构化探索（Eq 12、13）。** 可编辑组件词表是 9 类（原文 Eq (12)）：`prompt / control_flow / config / output_plumbing / context_mgmt / client_tool / skill / memory / subagent`。探索指令为

```math
\mathcal E_t=(\sigma_t,U_t,m_{\mathrm{draft}}),\qquad
\sigma_t=\mathbf 1[\hat S_t-\hat S_{t-w}\le\delta],\qquad
U_t=K\setminus\mathcal T_t .
```

逐项读法：最近 $w$ 轮的进展没有超过噪声带 $\delta$ 时 $\sigma_t=1$，视为停滞；此时从 $m=2$ 个候选里保留 $m_{\mathrm{draft}}=1$ 个槽位给 $U_t$ 中从未被测量编辑过的组件。它只改变提议把容量花在哪，不改变 $K$。

### 选择侧：非补偿性准入与结构剪枝

选择侧先由 critic 在评测前读 diff 做泄漏筛查（D），评测后再用噪声地板（E）与成本准入（F）决定候选能否进入 $\mathcal{A}_t$；结构剪枝（G）不是准入条件，而是把删除目标交给下一轮 proposer。原文 Eq (5) 是噪声地板：

```math
\hat{S}(H') \ge S^{\star} - \delta .
```

逐项读法：$S^{\star}$ 是已接受 incumbent 在 **evolve set** 上的历史最好分且只升不降，$\delta$ 是用未改动 $H_0$ 反复评测得到的经验噪声带。这条门槛要求候选不能显著低于历史最佳，防止「这一轮多对了几条」的噪声赢家替换掉已验证的 incumbent。$\delta$ 因此是唯一被标为「不许调」的超参——调低就等于用噪声买 evolve 分。

成本准入先用原文 Eq (6) 定义相对变化：

```math
\Delta S=\hat S(H')-\hat S(H_t),\qquad
\Delta C=\frac{\hat C(H')-\hat C(H_t)}{\hat C(H_t)} .
```

逐项读法：$\Delta S$ 是 evolve set 上的绝对分数差，$\Delta C$ 是每 trial 平均 policy token 的相对变化（分母是 incumbent 的 $\hat C(H_t)$）。当增益超过噪声带（$\Delta S>\delta$）时，走原文 Eq (7)：

```math
\Delta C \le \beta_0 + \beta_1 \cdot \Delta S .
```

逐项读法：$\beta_0$ 是「零增益时还允许多花多少」，$\beta_1$ 是「每多一分增益允许多花多少」。它抑制的是整体资源足迹的增长，不要求删掉任何具体组件，所以作者把它类比 Ridge 而非硬约束。

若增益落在噪声带内（$\Delta S\le\delta$），改用原文 Eq (17)：

```math
w_s \cdot \Delta S - w_c \cdot \Delta C + w_n \cdot \nu_t(H') > 0 .
```

逐项读法：$w_s$ 给带内涨分、$w_c$ 惩罚成本、$w_n$ 奖励结构新颖性；coding 实例取 $w_s=0$，即带内涨分不算信用。其中 $\nu_t(H')$ 由原文 Eq (15)、(16) 定义：

```math
K_{\mathrm{str}}=\{\text{client\_tool},\text{skill},\text{memory},\text{subagent}\},\qquad
\nu_t(H')=\sum_{\ell\in K_{\mathrm{str}}}\mathbf 1[\ell\in\mathrm{comp}(H')\ \wedge\ N_t(\ell)=0].
```

逐项读法：$K_{\mathrm{str}}$ 只有四类结构组件；$N_t(\ell)$ 是第 $t$ 轮前组件类型 $\ell$ 在已接受编辑记录里出现的次数，所以 $\nu_t$ 统计「候选触碰的、此前从未进入获胜编辑的结构组件类型数」，prompt / control flow / config / output plumbing / context management 不计。也就是说，**在 coding 实例里，省 token 或碰到新结构，二者之一才可能让一个涨分在噪声内的候选过关**；agentic 与 engineering 的 $w_s>0$。

| 门槛 | 规则 | 位置 |
| --- | --- | --- |
| D 泄漏筛查 | critic 读候选 diff（不是提案说明），拒绝显式编码任务名/实体名/任务特有取值/答案的逻辑，以及「惰性机械」（inert machinery：新增但不改变行为的空转结构；原文未展开定义） | 评测前 |
| E 噪声地板 | $\hat{S}(H')\ge S^{\star}-\delta$ | 评测后 |
| F 成本准入 | 超出噪声带用 Eq (6)–(7)，带内用 Eq (17) | 评测后 |
| G 结构剪枝 | $g_t(\ell)\le 0$ 的组件列入 $\mathcal{B}_t$，交给 proposer 后续删除 | 每轮（提议侧，不参与准入） |

G 的 $g_t(\ell)$ 是组件 $\ell$ 在最近 $n_{\mathrm{prune}}$ 轮内的最大 $\Delta S$（Eq 11）；删除目标为（原文 Eq (14)）

```math
\mathcal B_t=\{\ell\in\mathcal T_t:g_t(\ell)\le 0\}.
```

逐项读法：只有在 $\mathcal T_t$ 中「被测量过、但最近窗口内没有严格正增益」的组件才会被列为删除目标；从未试过的组件不在 $\mathcal B_t$。D 在评测前筛掉候选，E、F 与领域守卫依次决定 $\mathcal A_t$；通过后，才在 $\mathcal H_t\cap\mathcal A_t$ 里取 $\hat S$ 最高者（Algorithm 2 第 16 步；第 17–18 步更新 $S^{\star}$ 与台账）。

### 与已有方法的结构差异

| 维度 | 已有 harness 演化 | RRSI |
| --- | --- | --- |
| 编辑空间 | 通常限定或提示可改的组件 | 9 类全部开放 |
| 提议 | 直接由反馈生成候选 | 预算退火 + 台账 + 停滞探索 |
| 接受 | 取 evolve 分最高 | 泄漏筛查 + 非补偿准入；剪枝交给下一轮 |
| 正则化位置 | 通常不显式正则化，直接按 evolve 分取最高 | 离散的提议与选择轨迹（功能类比，无范数惩罚项） |

### 延伸阅读

- Dream-RSI（[笔记](../dream-rsi/note.md)）：同属冻结权重的 harness RSI；RRSI 改的是**筛选准则**（提议与接受），Dream-RSI 改的是**探索控制器的获取方式**。读懂本篇不需要先读它。
- 经典正则化（$L_0$ / Lasso / Ridge）：本文只借功能类比，不要求读者先读任何外部材料；本篇的约束都可直接按上面的离散规则理解。

---

## 主要结果

**设置**：8 个 benchmark / 3 个领域，每个领域只在一个 suite 上演化，再原样跑到留出集。Coding 在 Terminal-Bench 2.1（89 个容器化终端任务）上演化、OOD 测 SWE-bench Verified；agentic workspace 在 Harvey LAB（120 任务 evolve + 40 任务 pristine held-out）上演化、OOD 测 JobBench / GDPval / APEX-Agents；engineering design 在 EngDesign（61 个设计任务）上演化、OOD 测 Frontier-Eng。策略与 proposer / analyst / critic 全程为 Claude Opus 4.8，对照为 $H_0$ 与 Meta-Harness / AHE / TTHE / HarnessX，同一时间窗口、同工具环境、同 judge、同 trial 数。

![Figure 1：evolve 涨分与 OOD 涨分的脱钩](assets/figure1-overfitting-evidence.png)

*图 1（原文 Figure 1，p.2）：(a) 横轴 evolve 相对涨分、纵轴 OOD 相对涨分，RRSI 是唯一在分布外继续放大的点；(b–d) 三领域留出分，柱为 $H_0$ / 四个 baseline 平均 / RRSI。*

**Agentic workspace**（原文 Table 1，p.8；加粗为原文强调列）：

| 方法 | Harvey LAB (Evolve) | Harvey LAB (ID held-out) | JobBench (OOD) | GDPval (OOD) | APEX-Agents (OOD) |
| --- | ---: | ---: | ---: | ---: | ---: |
| $H_0$ | 89.4 | 86.9 | 36.0 | 48.8 | 34.2 |
| Meta-Harness | **93.0** | 89.2 | 37.1 | 49.1 | 35.7 |
| AHE | 90.7 | 88.7 | 37.2 | 47.2 | 33.1 |
| TTHE | 91.1 | 88.5 | 35.2 | 47.0 | 31.7 |
| HarnessX | 91.8 | 89.1 | 36.3 | 48.5 | 34.3 |
| **RRSI** | 90.5 | **89.2** | **40.7** | **52.3** | **37.9** |

1. **这是唯一给出逐方法对照的领域，也是「以 evolve 换 transfer」最清楚的一处**：RRSI 的 evolve 分只涨 1.1（89.4→90.5），四个 baseline 涨 1.3–3.6；但三个 agentic OOD 全部最高，JobBench / GDPval / APEX-Agents 为 40.7 / 52.3 / 37.9，比 prior 最好的 37.2 / 49.1 / 35.7 高 3.5 / 3.2 / 2.2。ID held-out 上 RRSI 与 Meta-Harness 并列 89.2。

2. **coding 与 engineering design 只有单点证据**：TB2.1 74.2→80.2（+6.0）、SWE 82.0→83.8（+1.8）；EngDesign +4.9、Frontier-Eng +4.3（RRSI 22.0 vs prior 平均 17.9）。这两处没有逐方法表格，只有 $H_0$ 与 RRSI 的曲线加 prior 平均值，「涨得少、转得多」在两处不能算独立验证。

3. **消融说明两组正则各自贡献 transfer，且都不是免费的**：无正则演化 evolve 分 92.8（全表最高），但 OOD 平均 40.3，只比未演化的 39.7 高 0.6，token 3.80M；RRSI 43.6 / 2.42M。去掉提议侧，evolve 只差 0.2 分但 OOD 掉 1.7（41.9）；去掉接受侧，evolve 升到 91.5、OOD 掉到 41.0、token 涨到 3.59M。**「把搜索引到哪儿」即使什么都没拒绝也在起作用。**

4. **换 policy 与换 backbone 都有正迁移，但证据面窄**：同一 coding harness 换 Gemini 3.5 Flash 演化，TB2.1 64.6→78.7（+14.1）、SWE 76.8→79.0（+2.2）；把 Gemini 3.5 Flash 演化出的 harness 直接跑 Gemini 3.1 Flash Lite，TB2.1 11.2→14.6（+3.4，相对 +30.4%）。搜索重复一遍，九个 split 的最大分歧是 TB2.1 的 1.8 分，其余 ≤0.6。

5. **成本：RRSI 是所有演化臂里最省的**。最终 harness 2.42M policy tokens/trial、26.3 steps/trial；四个 baseline 是 27.3–34.6 steps，AHE 最贵（3.82M，比 RRSI 多 58%，OOD 平均还低 4.4 分）。但未演化的 $H_0$ 是 1.56M / 21.2 steps——**演化本身花了额外推理成本，RRSI 决定的是花多少**。

6. **定性上，留下的东西不一样**：20 轮 32 个候选只接受 4 处编辑，全部是「提交前回弹」上的覆盖度复查与三个结构探针；探针报告文件的结构性事实，不带 rubric 或领域词汇，所以在三个 agentic OOD 上仍触发。这条是机制解释，不是独立实验。

---

## 边界与局限

**作者明确讨论的**：只在冻结 backbone 下研究 harness 级 RSI，不更新权重；仍依赖有限 evolve set 与若干正则超参，效果取决于反馈质量与搜索预算；跨领域 / benchmark / policy 的迁移已验证，但更不同的 agent 架构、工具生态与更长程的自改进仍需更广验证。

**读者判断**：

- **收益最大的领域恰好全靠 LLM judge**：agentic workspace 的四个 benchmark 都是 judge 打分（Harvey LAB 与 APEX-Agents 用 Gemini 3.5 Flash 逐条判定，JobBench 取两个 judge 的均分，GDPval 用三模型评审团），而 OOD 增益恰在这里最大（+3.5 到 +4.7）。作者用「engineering design 是确定性判分、涨分照旧」反驳「只是学会讨好 judge」，但那只覆盖一个领域。
- **主实验、消融、可靠性分析全部用 Opus 4.8**：跨 policy 只有 coding 的两点，跨模型迁移只有一个弱 backbone 的一个 benchmark；「不绑定 policy」的证据强度有限。
- **proposer / analyst / critic 与 policy 同源**：三者都是 Opus 4.8。换更弱的 proposer 后，Eq (17) 的结构新颖性与 critic 的 diff 筛查是否还成立，论文没有报告这样的实验。
- **$\delta$ 与评测规模强耦合**：$\delta$ 由 $H_0$ 的重复评测估计（agentic 实例约 14,100 条判定里的 60 条）；任务量小得多或 judge 方差更大的场景，这个估计本身会不稳，论文未做敏感性分析；消融也只在 agentic workspace 一个领域做过。

---

## 与其他工作的关系

- **Dream-RSI**（00214，[笔记](../dream-rsi/note.md)）：同属「不改权重、只改 harness」的路线。RRSI 正则化的是**筛选准则**，Dream-RSI 改造的是**探索控制器的获取方式**；两者都把「怎么搜」当成一等公民。
- **Meta-Harness / AHE / TTHE / HarnessX**：本文的直接 baseline，也是「加能力」路线的代表；RRSI 与它们共享 $H_0$、policy、evolve 集与候选预算，只改接受准则。
- **经典正则化（$L_0$ / Lasso / Ridge）**：作者只做功能类比——离散的编辑预算、组件删除、成本收缩，不是带范数惩罚的目标函数。

<!-- 复核档案见同目录 audit.md（不随站点发布） -->
