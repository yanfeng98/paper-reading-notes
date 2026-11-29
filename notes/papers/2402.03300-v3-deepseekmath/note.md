# DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models

## 来源信息

| 项 | 内容 |
| --- | --- |
| 标题 | DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models |
| 作者 | Zhihong Shao、Peiyi Wang、Qihao Zhu、Runxin Xu、Junxiao Song、Xiao Bi、Haowei Zhang、Mingchuan Zhang、Y.K. Li、Y. Wu、Daya Guo（11 人） |
| 贡献标注 | `∗` 标 Core contributors：Zhihong Shao、Peiyi Wang、Qihao Zhu、Daya Guo；`†` 标前三人在 DeepSeek-AI 实习期间完成工作；未标通讯作者，只列了四个联系邮箱 |
| 机构 | ¹DeepSeek-AI、²Tsinghua University、³Peking University；Shao 兼署 ¹²，Wang、Zhu 兼署 ¹³，其余作者只署 ¹ |
| 来源 | [arXiv:2402.03300v3](https://arxiv.org/abs/2402.03300)（[PDF](https://arxiv.org/pdf/2402.03300v3)）；Subjects：cs.CL; cs.AI; cs.LG |
| 版本 | v3（2024-04-27 提交，30 页）；v1 2024-02-05、v2 2024-02-06、v3 2024-04-27；本笔记以 v3 为准，未逐版比对 v1/v2 |
| 仓库编号 | 00057；README 编号列指向上游归档 `00057-GRPO.pdf`。该副本是同一 v3 的 iOS Quartz 重导出（30 页，producer `iOS Version 18.4.1 … Quartz PDFContext`，2025-05-08），水印仍为 `arXiv:2402.03300v3`，全部 345 个百分比值的多重集与官方 v3 完全一致；详见同目录 `audit.md` |
| 许可 | arXiv 页面为 `nonexclusive-distrib/1.0`，不是 CC 许可 |
| 代码/模型 | 论文给出 [deepseek-ai/DeepSeek-Math](https://github.com/deepseek-ai/DeepSeek-Math)；2026-11-29 核验仓库存在、MIT、创建于 2024-02-05、最后 push 2024-04-15；本笔记未运行代码，也未核对实验可复现性 |
| 阅读日期 | 2026-11-29 |

**阅读范围**：v3 全文 30 页，§1–§6 与 Appendix A.1 逐页读；Table 1–10 的表注与引用数值、Figure 2/4/5/6/7 的图注、坐标轴与图例在 180 dpi 整页渲染上核对（插图资产为 400 dpi 裁剪）；Eq (1)–(5) 与附录 Eq (6)–(21) 的关键项回渲染页核对；Figure 3 按正文/图注引用，Figure 1 未在正文展开；Figure 5/6 的曲线只按趋势与图注引用，未做像素测量；Figure 7 在复核时用 400 dpi 资产做颜色通道像素测量（纯色中位数，±10 px；精确读数见 `audit.md`）。未复现训练、RL 或评测，未运行仓库代码。

### 复核记录（2026-11-29）

- **基准**：arXiv:2402.03300v3；官方 PDF sha256 `6cc20b3c…`，30 页；README 00057 的上游副本是同一 v3 的 iOS 重导出（30 页，`159f4255…`），345 个百分比值多重集一致。
- **方式**：30 页全文重读；Table 1–10、Figure 2/4/5/6/7、Algorithm 1、Eq (1)–(5) 与 Appendix Eq (6)–(21) 回 180 dpi 渲染页核对；Figure 7 另用 400 dpi 资产做颜色通道像素测量（纯色中位数，±10 px；读数见 `audit.md`）。
- **本轮修正**：两阶段代码训练「有工具也最好」改为「无工具最好、有工具混合最好」；Figure 7「K 越大差距越明显」改为「差距随 K 缩小」，并补 K=1 Pass@1 的限定；把未在原文出现的 exact-match 改为 benchmark 准确率（Top1/多数投票）；1.3B Gaokao 例外改为 7B；SFT 的「奖励视为 1」改为「奖励视为人类选择」；补 Table 5 闭源 4/8 的 majority 反例；「数量级之外」改为「明显差别」；单次训练曲线改为「每条件一条曲线，原文未说明重复次数」；V2 的「同一团队」改为「DeepSeek-AI 后续」。
- **未修/未核**：未逐版 diff v1/v2；未做 Figure 5/6 像素测量；未运行代码；60.9% self-consistency 协议仍未找到正文说明。

---

## 核心结论

一句话：**DeepSeekMath 7B 的贡献不是新模型结构，而是把「公开网页里的数学数据」与「不训练 critic 的 GRPO」各自做成一条可复用的流水线：先用 fastText + 域名发现从 Common Crawl 迭代挖出 120B 数学 token，以 code-first 的 7B 模型继续预训练 500B token，再在 776K 指令数据上做 SFT、在 144K 道 GSM8K/MATH 题上做 GRPO，把 MATH Top1 从 46.8 推到 51.7、GSM8K 从 82.9 推到 88.2。**

- **数据侧**：120B token 的 DeepSeekMath Corpus 来自 35.5M 个网页、四轮迭代；在 1.3B 受控实验里，它在 8 个中英文数学基准上全面优于 MathPile、OpenWebMath、Proof-Pile-2（Table 1）。
- **底座侧**：从 DeepSeek-Coder-Base-v1.5 7B 继续训练 500B token，数据配比为 56% 数学网页、4% AlgebraicStack、10% arXiv、20% GitHub 代码、10% 自然语言；base 的 MATH 36.2 超过 77 倍大的 Minerva 540B（33.6），GSM8K 64.2 也高于 Minerva 540B（58.8）。
- **RL 侧**：GRPO 对同一问题采样一组输出，用组内归一化奖励代替 PPO 的 value function；主实验每题采样 64 条、最大长度 1024、batch 1024、KL 系数 0.04。它只在 GSM8K/MATH 的 CoT 数据上训练，却让 Table 5 的 CoT 与 tool-integrated、英文与中文基准全部高于 Instruct。
- **机制侧**：online sampling 优于 offline（Online RFT > RFT），process supervision 优于 outcome supervision（GRPO+PS > GRPO+OS），迭代更新 reward model 又有增益；但 RL 主要提升 Maj@K，高 K 的 Pass@K 基本不涨（K=1 时 Pass@1 与 Maj@1 相同，仍高于 SFT），作者据此认为它让输出分布更稳，而不是增加「基础能力」。
- **统一视角**：SFT、RFT、DPO、PPO、GRPO 都可以写成「数据源 × 奖励函数 × 梯度系数」的同一个策略梯度式（Eq 5、Table 10）；差别在于数据是否 online、奖励来自规则还是模型、梯度系数是否按奖励大小和正负缩放。
- **定位**：一篇 7B 数学专用模型 + RL 方法论文；几何与定理证明仍弱，规模带来 few-shot 上限，GRPO 的显存/吞吐收益只有定性声明，没有测量表。它的长期影响主要来自 GRPO：后来的 DeepSeek-R1、V3 系列都沿用了这一算法家族（本笔记补充的外部背景，不是本文结论）。

---

## 问题与动机

### 开源模型差在哪

论文的出发点是数学推理同时考验「知识、计算、严格输出」：题面往往需要多步推导，答案又要精确匹配。GPT-4、Gemini Ultra 这类闭源模型在 MATH 上领先，而开源模型在 2024 年初仍明显落后。作者把可改进的空间拆成两条：

1. **预训练数据**：数学能力高度依赖高质量、领域匹配的语料；已有数学语料要么小，要么以英文/arXiv 为主，公开网页中的数学内容没有被充分利用。
2. **后训练 RL**：SFT 之后的 RL 能提升推理，但 PPO 需要与策略同规模的 value function（critic），显存和计算都重；而 LLM 的 reward 通常只在最后一个 token 给出，逐 token 的 value 很难学准。

### 已有语料的三个具体瓶颈

- **规模**：MathPile 8.9B token，OpenWebMath 13.6B，Proof-Pile-2 51.9B；论文的 120B 约为 OpenWebMath 的 9 倍、Minerva 所用数学网页的 7 倍（原文 §1.1 自报；按 120B/13.6B 复算约 8.8 倍）。
- **来源偏置**：MathPile 超过 85% 来自 arXiv，Proof-Pile-2 也以 arXiv + 数学代码为主；本笔记的解读是，arXiv 数学论文的写法与竞赛/教材题差异很大，未必直接提升解题（§5.1.2 的消融支持这个方向）。
- **语言**：多数语料以英文为中心；中文数学能力容易被牺牲。

### 本文要回答的问题

1. 公开的 Common Crawl 里能否稳定挖出高质量的数学语料，规模能到多大？
2. 先训代码、再训数学，是否比直接训数学更好？把代码与数学混在一起能否避免灾难性遗忘？
3. 只用 arXiv 论文训数学，是否真的有效？
4. 不训练 critic，能否用同一问题的一组采样奖励做出可用的 RL？
5. RL 到底提升了什么：是模型会做原本不会的题，还是只是把已有的正确回答「选」得更稳？

### 设定与前提

- 底座是 **DeepSeek-Coder-Base-v1.5 7B**，不是通用 LLM；作者在 §1 明确说从代码模型起步比通用模型更好，§5.1.1/Table 6 给出代码训练的消融。
- 主 RL 实验只使用 SFT 数据中 **GSM8K 与 MATH 的 CoT 格式问题**（约 144K 道），刻意排除其他 SFT 问题，用来观察 out-of-domain 基准是否也能受益。
- reward model 以 DeepSeekMath-Base 7B 为初始化；RL 主实验每题采样 64 条输出，训练时策略只做一次更新。
- 「数学能力」主要由 GSM8K、MATH、MGSM-zh、CMATH 的 Top1 准确率衡量（Table 5 的部分闭源数字标为 32 候选多数投票）；工具使用与形式化证明是另外两组评测。

---

## 核心想法

### 一句话

把「找数学网页」做成一个会自我扩充种子的分类器闭环，把「RL 的 baseline」从 critic 换成一题多答的组内平均。

### 数据飞轮

1. 用 OpenWebMath 做种子，训练 fastText 分类器区分「像数学网页」与普通网页；
2. 在去重后的 40B HTML 页面上召回数学网页，按分类器分数排序，先保留 top 40B token；
3. 把 Common Crawl 按域名切分，某域名中超过 10% 的页面被召回，就判为数学相关域名；人工标注该域名下的数学 URL 路径，把尚未召回的页面补进种子；
4. 用扩充后的种子重训 fastText，再召回；重复四轮，得到 35.5M 网页 / 120B token；
5. 用 10-gram 精确匹配（短于 10-gram 但至少 3-gram 的基准文本用精确匹配）过滤 GSM8K、MATH、CMATH、AGIEval 等评测集的题目与答案。

论文给出的原因是种子正例缺乏多样性；本笔记的解读是，这个闭环的关键不只是 fastText 本身，而是「域名级的人工标注」把分类器从种子分布里拉出来：只靠 OpenWebMath 的种子，召回容易偏向同一种写作风格；域名发现让新站点进入种子，下一轮才能覆盖更多数学社区。

### code-first 初始化

作者观察到先从代码模型起步比通用模型更好；本笔记的解读是，数学推理与代码共享「符号操作、分步执行、精确结果」的结构。作者不从头训一个数学模型，而是从代码模型继续训练：代码预训练提供程序性知识，数学继续训练再把分布拉到数学题上。消融还显示：

- 两阶段「先代码 400B、再数学 150B」在无工具数学上最好；有工具时一阶段「代码 + 数学混合」最好（见 Table 6）；
- 一阶段「代码 + 数学混合」能缓解两阶段带来的代码能力遗忘，并提升工具使用，但在 1.3B 上会牺牲无工具的数学成绩（作者归因于容量不足）；
- 只用 arXiv 继续训练，在 GSM8K/MATH/CMATH/MMLU-STEM 上没有稳定收益，部分设置还下降。

### GRPO：把 critic 换成一个组

PPO 用 value function 估计 baseline，再做 GAE；GRPO 对每个问题采样 `G` 条输出，用 reward model 打分，再在组内做减均值、除标准差：

- 组均值就是 baseline，组内标准差就是尺度；
- 归一化后的奖励直接作为该条输出所有 token 的 advantage（outcome supervision）；
- 如果 reward model 给的是每一步的分数，则把「当前步及其后所有步」的归一化奖励相加，作为该 token 的 advantage（process supervision）；
- KL 不再塞进 reward，而是把 `π_θ` 与 `π_ref` 的 KL 估计直接加进 loss，避免 KL 项污染 advantage 的计算。

这样省掉了与策略同规模的 critic；同时，组内比较与 reward model 的训练方式一致——reward model 通常就是在同一问题的两条回答之间做比较。

### 统一范式

论文把训练方法写成同一个策略梯度形式：

- 数据源 `D`：离线（SFT 数据、SFT 模型的采样）还是在线（当前策略的采样）；
- 奖励函数 `π_rf`：规则（答案对错）还是模型（reward model）；
- 算法 `A`：把奖励处理成梯度系数 `GC`，决定对每个 token 加多少权、是正还是负。

在这个视角下，SFT 是「数据来自人工、奖励视为人类选择（Table 10 的奖励列记 —）、系数恒为 1」的退化 RL；RFT 是「离线采样 + 规则奖励 + 只对正确样本加 1」；DPO 是「离线成对比较 + 规则奖励 + sigmoid 系数」；PPO/GRPO 是「在线采样 + 模型奖励 + 按 advantage 缩放」。

### 一个走通的账

- **语料**：4 轮迭代，35.5M 网页，120B token；第 4 轮时 98% 的数据已在第 3 轮收集，于是停止。
- **底座**：500B token 继续训练；base 的 MATH 36.2、GSM8K 64.2。
- **SFT**：776K 条中英文数学指令，500 步、batch 256、常量学习率 5e-5、4K 上下文。
- **RL**：144K 道 GSM8K/MATH CoT 题，每题 64 条输出，最大长度 1024，batch 1024，KL 0.04，策略学习率 1e-6。
- **收益**：MATH 46.8→51.7（+4.9 绝对，本笔记复算约 +10.5% 相对），GSM8K 82.9→88.2（+5.3，约 +6.4%）；MGSM-zh 73.2→79.6，CMATH 84.6→88.8。
- **代价**：没有 critic，但每题要采样 64 条输出；按原文的机制描述，GRPO 省的是 value model 的显存与计算，不是采样成本（本笔记的解读）。论文没有给显存、吞吐或 GPU 小时的对比。

---

## 方法

### 符号表

| 符号 | 含义 |
| --- | --- |
| `q` | 一道题（question） |
| `o` | 一条完整输出（output），`o_t` 是第 t 个 token，`o_<t` 是它之前的 token |
| \|o\| | 输出长度（token 数；原文记作竖线 o 竖线） |
| `G` | 同一问题采样的输出条数（组大小） |
| `i` | 组内第 i 条输出，`i = 1,…,G` |
| `π_θ` | 当前策略（正在训练的语言模型） |
| `π_old` | 采样时使用的旧策略；GRPO 里通常就是上一步的策略 |
| `π_ref` | 参考策略，通常是初始 SFT 模型；迭代 GRPO 里会重置为当前策略 |
| `π_sft` | SFT 后的策略，RFT/DPO 的采样来源 |
| `r_φ` | reward model，参数为 φ |
| `r_i` | 第 i 条输出的奖励 |
| `R` | 一组输出（或一组步骤）的奖励集合 |
| `A_t` | PPO 在 token t 上的 advantage（由 GAE 与 value function 得到） |
| `Â_i,t` | GRPO 对第 i 条输出第 t 个 token 的组相对 advantage |
| `ε` | PPO/GRPO 的 clip 范围 |
| `β` | KL 正则系数 |
| `D_KL` | KL 散度估计 |
| `D` | 训练数据源 |
| `P_sft` | SFT 数据分布 |
| `GC_A` | 算法 A 产生的梯度系数（gradient coefficient） |
| `I(o)` | 指示函数：答案正确为 1，错误为 0 |
| `index(j)` | 第 j 个推理步骤的结束 token 下标 |
| `K_i` | 第 i 条输出的推理步骤数 |
| `μ` | 每次探索后允许的策略更新次数 |

### 前置知识：读懂本节所需的背景

**策略梯度**。语言模型的 RL 仍是「提高高奖励序列的概率、降低低奖励序列的概率」：对参数 θ 求梯度，核心是 `∇θ log πθ(o_t | q, o_<t)` 乘以一个系数。系数怎么来，决定了算法是 SFT、RFT、DPO 还是 PPO/GRPO。

**PPO 的 actor-critic**。PPO 同时训练策略 `π_θ` 与 value function `V_ψ`；value function 估计每个状态的价值，GAE 用它和实际奖励计算 advantage `A_t`，再用 `A_t` 给策略梯度加权。PPO 还会把当前策略与旧策略的概率比裁到 `[1-ε, 1+ε]`，防止一次更新走太远。标准 RLHF 还会在奖励里减去相对参考模型的 KL，避免策略为了骗 reward model 而偏离太远。

**为什么 LLM 里的 critic 贵**。value function 通常与策略同规模；在 LLM 里，reward model 往往只在整条输出结束时给一个分数，但 value function 要在每个 token 上给出估计，训练信号与模型规模都不友好。GRPO 的动机就是把这部分省掉。

**reward model 与两类监督**。outcome supervision 只在答案末尾给一个对/错或一个标量分；process supervision 在每一步推理结束给分。后者能提供更细的信用分配，但需要 step-level 标注或 process reward model。

**RFT、DPO 与 online/offline**。RFT 从 SFT 模型采样多条输出，只保留答案正确的继续做 SFT；DPO 用同一问题的正/负回答做成对偏好损失；Online RFT 与 RFT 的区别只是采样来自当前策略而不是固定的 SFT 模型。把这些放在同一个策略梯度框架里，就能看清它们与 PPO/GRPO 的差别。

### 1. 数据：从 Common Crawl 迭代挖数学网页

数据流水线如 Figure 2。具体参数与流程（§2.1）：

- 种子是 OpenWebMath；从种子随机取 500,000 条正例，从 Common Crawl 取 500,000 条负例，训练 fastText。向量维度 256、学习率 0.1、词 n-gram 最大 3、最小词频 3、训练 3 个 epoch。
- Common Crawl 先做 URL 去重与近重复去重，得到 40B HTML 页面。
- 用 fastText 召回数学网页，按分数排序；在 top 40B/80B/120B/160B token 上做预训练实验，第一轮保留 top 40B token。
- 域名发现：把 Common Crawl 按 base URL 切成互不重叠的域名；某域名中超过 10% 的页面被第一轮召回，就判为数学相关域名；人工标注该域名下的数学 URL 路径，把尚未召回的页面加入种子。
- 重复四轮，最终 35.5M 网页、120B token；第四轮发现 98% 的数据已在第三轮收集，停止。
- 去污染：任何包含与评测集完全匹配的 10-gram 的文本段会被删除；短于 10-gram 但至少 3-gram 的基准文本用精确匹配过滤。覆盖 GSM8K、MATH、CMATH、AGIEval 等。

![Figure 2：从 Common Crawl 迭代收集数学网页的流水线（原文 p5）](assets/fig2.png)

**质量验证**（§2.2）。作者在 DeepSeek-LLM 1.3B 上分别用四种语料训练 150B token，统一用 few-shot CoT 评测。Table 1 的完整结果如下（语料大小按论文 tokenizer、100K 词表计算）：

| 语料 | 大小 | GSM8K | MATH | OCW | SAT | MMLU-STEM | CMATH | Gaokao-MathCloze | Gaokao-MathQA |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| No Math Training | N/A | 2.9% | 3.0% | 2.9% | 15.6% | 19.5% | 12.3% | 0.8% | 17.9% |
| MathPile | 8.9B | 2.7% | 3.3% | 2.2% | 12.5% | 15.7% | 1.2% | 0.0% | 2.8% |
| OpenWebMath | 13.6B | 11.5% | 8.9% | 3.7% | 31.3% | 29.6% | 16.8% | 0.0% | 14.2% |
| Proof-Pile-2 | 51.9B | 14.3% | 11.2% | 3.7% | 43.8% | 29.2% | 19.9% | 5.1% | 11.7% |
| DeepSeekMath Corpus | 120.2B | 23.8% | 13.6% | 4.8% | 56.3% | 33.1% | 41.5% | 5.9% | 23.6% |

Table 1 是全文最直接的数据证据：同一 1.3B 模型、同一 150B token 预算，DeepSeekMath Corpus 在 8 列上全部高于三种对照语料；中文 CMATH 从 19.9 提到 41.5，说明语料不是只偏向英文。但各语料大小不同，Proof-Pile-2 的 51.9B 在 150B 下约 3 epoch，DeepSeekMath 的 120.2B 约 1.25 epoch；小语料被重复多轮，所以「同 token 预算」不等于「同数据量/同 epoch」。Figure 3 进一步显示，在 50B token（Proof-Pile-2 的一个完整 epoch）时 DeepSeekMath Corpus 已经领先，曲线也更晚进入平台。

### 2. 预训练：code-first 的 7B 底座

DeepSeekMath-Base 7B 以 DeepSeek-Coder-Base-v1.5 7B 为初始化，继续训练 500B token（§2.3）：

- 56% DeepSeekMath Corpus，4% AlgebraicStack，10% arXiv，20% GitHub 代码，10% 英文/中文自然语言（Common Crawl）。
- 训练设置沿用 §2.2.1 的 AdamW（β₁=0.9、β₂=0.95、weight decay 0.1）、2,000 步 warmup；与 1.3B 实验不同的是最大学习率 4.2e-4、batch 10M token。
- 评测分三块：无工具的 few-shot CoT（Table 2）、有工具的 program-of-thought 与 Isabelle 形式化证明（Table 3）、通用语言理解/推理/代码（Table 4）。

Table 2 的完整结果：

| 模型 | 大小 | GSM8K | MATH | OCW | SAT | MMLU-STEM | CMATH | Gaokao-MathCloze | Gaokao-MathQA |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Minerva | 7B | 16.2% | 14.1% | 7.7% | — | 35.6% | — | — | — |
| Minerva | 62B | 52.4% | 27.6% | 12.0% | — | 53.9% | — | — | — |
| Minerva | 540B | 58.8% | 33.6% | 17.6% | — | 63.9% | — | — | — |
| Mistral | 7B | 40.3% | 14.3% | 9.2% | 71.9% | 51.1% | 44.9% | 5.1% | 23.4% |
| Llemma | 7B | 37.4% | 18.1% | 6.3% | 59.4% | 43.1% | 43.4% | 11.9% | 23.6% |
| Llemma | 34B | 54.0% | 25.3% | 10.3% | 71.9% | 52.9% | 56.1% | 11.9% | 26.2% |
| DeepSeekMath-Base | 7B | 64.2% | 36.2% | 15.4% | 84.4% | 56.5% | 71.7% | 20.3% | 35.3% |

读法：

- 对开源 base 模型，DeepSeekMath-Base 在 8 列上全部最高；MATH 36.2 比 Llemma 34B 的 25.3 高 10.9 个点，GSM8K 64.2 比 54.0 高 10.2 个点。
- 对 Minerva 540B，MATH 36.2 高于 33.6、GSM8K 64.2 高于 58.8；但 OCW 15.4 低于 17.6、MMLU-STEM 56.5 低于 63.9。更准确的说法是「在竞赛数学上超过 77 倍大的 Minerva，但不是全面超过」。
- Table 3 中，DeepSeekMath-Base 的 GSM8K+Python 66.9、MATH+Python 31.4，高于 Llemma 34B 的 64.6/26.3；miniF2F-valid/test 25.8/24.6，也高于 Llemma 34B 的 21.0/21.3。
- Table 4 中，MMLU 54.9（前身 checkpoint† 42.9）、BBH 59.5（42.9），说明数学继续训练也带动了通用推理；代码侧 HumanEval 40.9、MBPP 52.6，和前身 checkpoint† 的 40.2/52.6 基本持平，但低于最终 DeepSeek-Coder-Base-v1.5 的 43.2/60.4。原文 §2.3 说「effectively maintains」代码能力，按 Table 4 应理解为「相对初始化用的前身 checkpoint† 基本持平」，不是相对最终 Coder 模型无损。

### 3. SFT：776K 数学指令数据

SFT 数据（§3.1）共 776K 条，覆盖英文与中文、不同数学领域与难度，答案是 CoT、PoT 或 tool-integrated 格式：

- 英文：GSM8K 与 MATH 人工标注 tool-integrated 解；MathInstruct 的子集；Lila-OOD 训练集（CoT 或 PoT）。
- 中文：K-12 数学题，覆盖 76 个子主题（如线性方程），同时有 CoT 与 tool-integrated 解。
- 训练：样本随机拼接至 4K 上下文，训练 500 步，batch 256，常量学习率 5e-5（§3.2）。

DeepSeekMath-Instruct 7B 在 Table 5 的 CoT 四项为 GSM8K 82.9、MATH 46.8、MGSM-zh 73.2、CMATH 84.6；tool-integrated 四项为 83.7、57.4、72.0、84.3。作者说它在 MATH 上超过所有开源模型、并超过多数闭源模型至少 9 个绝对点；但 Table 5 的 CoT 区块有 8 个闭源模型，其中 4 个高于它（GPT-4 52.9、Gemini Ultra 53.2、Baichuan-3 49.2、GLM-4 47.9，后两者高 2.4/1.1 个点），4 个低于它，按表内集合读不出「多数」。

### 4. GRPO：去掉 critic 的 PPO 变体

#### 4.1 PPO 的负担

PPO 的目标（原文 Eq 1）：

```math
\mathcal{J}_{\mathrm{PPO}}(\theta)=\mathbb{E}_{q\sim P(Q),\,o\sim\pi_{\theta_{\mathrm{old}}}(O|q)}\left[\frac{1}{|o|}\sum_{t=1}^{|o|}\min\left(\frac{\pi_\theta(o_t|q,o_{<t})}{\pi_{\theta_{\mathrm{old}}}(o_t|q,o_{<t})}A_t,\ \mathrm{clip}\left(\frac{\pi_\theta(o_t|q,o_{<t})}{\pi_{\theta_{\mathrm{old}}}(o_t|q,o_{<t})},1-\varepsilon,1+\varepsilon\right)A_t\right)\right]
```

白话读法：对每个 token 算新旧策略的概率比，乘以 advantage；如果比率跑出 `[1-ε, 1+ε]`，就把它裁回边界，取「未裁」与「裁后」的较小者。`A_t` 由 GAE 基于奖励 `{r_{≥t}}` 与学到的 value function `V_ψ` 计算。

标准 RLHF 还会在 reward 里减 KL（原文 Eq 2）：

```math
r_t=r_\varphi(q,o_{\le t})-\beta\log\frac{\pi_\theta(o_t|q,o_{<t})}{\pi_{\mathrm{ref}}(o_t|q,o_{<t})}
```

白话读法：第 t 个 token 的奖励等于 reward model 的分数，减去「当前策略相对参考策略多给了这个 token 多少概率」的惩罚；β 控制惩罚强度。

PPO 的问题是 value function 通常与策略同规模，显存和计算都重；而且 reward model 往往只在最后一个 token 给分，逐 token 的 value 很难学准。GRPO 因此不再训练 value function，改用「同一问题的一组输出」的组内统计量做 baseline。

#### 4.2 组内相对优势

GRPO 的目标（原文 Eq 3）：

```math
\mathcal{J}_{\mathrm{GRPO}}(\theta)=\mathbb{E}_{q\sim P(Q),\,\{o_i\}_{i=1}^{G}\sim\pi_{\theta_{\mathrm{old}}}(O|q)}\left[\frac{1}{G}\sum_{i=1}^{G}\frac{1}{|o_i|}\sum_{t=1}^{|o_i|}\left(\min\left(\frac{\pi_\theta(o_{i,t}|q,o_{i,<t})}{\pi_{\theta_{\mathrm{old}}}(o_{i,t}|q,o_{i,<t})}\hat A_{i,t},\ \mathrm{clip}\left(\frac{\pi_\theta(o_{i,t}|q,o_{i,<t})}{\pi_{\theta_{\mathrm{old}}}(o_{i,t}|q,o_{i,<t})},1-\varepsilon,1+\varepsilon\right)\hat A_{i,t}\right)-\beta D_{\mathrm{KL}}[\pi_\theta\|\pi_{\mathrm{ref}}]\right)\right]
```

白话读法：和 PPO 一样做概率比裁剪，但 advantage 换成组内相对的 `Â_i,t`；KL 不再进 reward，而是直接在 loss 里减。`D_KL` 用下面的无偏估计（原文 Eq 4）：

```math
D_{\mathrm{KL}}[\pi_\theta\|\pi_{\mathrm{ref}}]=\frac{\pi_{\mathrm{ref}}(o_{i,t}|q,o_{i,<t})}{\pi_\theta(o_{i,t}|q,o_{i,<t})}-\log\frac{\pi_{\mathrm{ref}}(o_{i,t}|q,o_{i,<t})}{\pi_\theta(o_{i,t}|q,o_{i,<t})}-1
```

白话读法：这是 `π_ref/π_θ - log(π_ref/π_θ) - 1`，对任意正比值都非负；它把「参考策略比当前策略更可能给这个 token」的程度变成惩罚。

#### 4.3 outcome 与 process supervision

**Outcome supervision**：每题采样 `G` 条输出，reward model 给每条一个分数 `r_i`；在组内减均值、除标准差，得到归一化奖励 `r̃_i`，并把整条输出所有 token 的 advantage 都设成它：

```math
\hat A_{i,t}=\tilde r_i=\frac{r_i-\mathrm{mean}(\mathbf r)}{\mathrm{std}(\mathbf r)}
```

白话读法：一条输出里每个 token 共享同一个「这条回答在组内相对多好」的信号；组均值就是 baseline，组标准差负责尺度归一化。

**Process supervision**：process reward model 在每个推理步骤结束时给分，得到 `R = {{r_i^{index(1)},…,r_i^{index(K_i)}}}`；先对所有步骤分数做组内归一化，再把 token t 的 advantage 设为「当前步及其后所有步」的归一化奖励之和：

```math
\hat A_{i,t}=\sum_{index(j)\ge t}\tilde r_i^{index(j)}
```

白话读法：越早的 token 会累加更多后续步骤的奖励，因此获得更细的信用分配；越靠后的 token 只看到剩余步骤。原文说这是 follow Wang et al. (2023b) 的 process supervision。

#### 4.4 iterative GRPO

Algorithm 1 的流程（原文 p14）：

1. 用初始策略 `π_init` 初始化 `π_θ`；
2. 每一轮迭代把参考模型设为当前策略 `π_ref ← π_θ`；
3. 每个 step 从数据里采一个 batch，令 `π_old ← π_θ`，对每个问题采 `G` 条输出，reward model 打分，算组相对 advantage；
4. 做 `μ` 次 GRPO 更新；
5. 用 policy 的新采样继续训练 reward model，replay 中混入 10% 历史数据；
6. 重复，输出最终策略。

主 RL 实验里策略在每次探索后只更新一次（即 `μ=1` 的效果），迭代实验做了两轮。这样做的原因是：策略变强后，旧 reward model 可能不再能区分新策略的输出；用新策略的采样继续训练 RM，并重置 reference，能让 reward 跟上策略。

主实验的 RM 设置补充：初始 reward model 以 DeepSeekMath-Base 7B 初始化，学习率 2e-5；训练集按 Math-Shepherd（Wang et al., 2023b）的方式构造。原文只说明它从 7B Base 初始化，没有给 RM 的独立规模/结构、训练数据量，也没有给 RM 的准确率/校准指标。

> **原文自身的一个编号问题**：Algorithm 1 第 11 行写「maximize the GRPO objective (Equation 21)」，但 Eq (21) 在附录是 GRPO 的梯度系数，目标函数是正文 Eq (3) / 附录 Eq (19)。按上下文应指 Eq (19) 或 Eq (3)；这不影响算法本身，但读伪代码时容易被编号误导。详见 `audit.md`。

![Figure 4：PPO 与 GRPO 的对比；GRPO 去掉了 Value Model，用一组输出的 Group Computation 代替（原文 p13）](assets/fig4.png)

### 5. 统一范式：数据源、奖励函数、梯度系数

论文把各种训练方法的梯度写成同一形式（原文 Eq 5）：

```math
\nabla_\theta \mathcal{J}_{\mathcal{A}}(\theta)=\mathbb{E}_{(q,o)\sim\mathcal{D}}\left[\frac{1}{|o|}\sum_{t=1}^{|o|}GC_{\mathcal{A}}(q,o,t,\pi_{rf})\nabla_\theta\log\pi_\theta(o_t|q,o_{<t})\right]
```

白话读法：不管什么方法，都是在「数据源 `D` 上采到的 (q,o)」上，对每个 token 的 log 概率求梯度，再乘一个由算法 A 和奖励函数 `π_rf` 决定的系数 `GC`。三个自由度就是：

- **数据源**：离线（SFT 数据 / SFT 模型采样）还是在线（当前策略采样）；
- **奖励函数**：规则（答案对错）还是模型（reward model）；
- **算法**：如何把奖励变成梯度系数（是否裁剪、是否按奖励大小/正负缩放）。

Table 10 的完整对照：

| 方法 | 数据源 | 奖励函数 | 梯度系数 |
| --- | --- | --- | --- |
| SFT | `q, o ~ P_sft(Q,O)` | — | 1 |
| RFT | `q ~ P_sft(Q), o ~ π_sft(O\|q)` | Rule | Eq (10) |
| DPO | `q ~ P_sft(Q), o+, o- ~ π_sft(O\|q)` | Rule | Eq (14) |
| Online RFT | `q ~ P_sft(Q), o ~ π_θ(O\|q)` | Rule | Eq (10) |
| PPO | `q ~ P_sft(Q), o ~ π_θ(O\|q)` | Model | Eq (18) |
| GRPO | `q ~ P_sft(Q), {o_i} ~ π_θ(O\|q)` | Model | Eq (21) |

注：Table 10 的数据源写 `π_θ`；正文在讲 PPO/GRPO 时区分 `π_old`（采样时）与 `π_θ`（当前），读表时不要把两者混为一谈。

附录给出的四个关键梯度系数：

```math
GC_{\mathrm{RFT}}(q,o,t)=\mathbb{I}(o)=\begin{cases}1 & \text{the answer of }o\text{ is correct}\\0 & \text{the answer of }o\text{ is incorrect}\end{cases}
```

白话读法：RFT 只对答案正确的输出加正号，错误输出不加权，也不惩罚。

```math
GC_{\mathrm{DPO}}(q,o,t)=\sigma\left(\beta\log\frac{\pi_\theta(o^-_t|q,o^-_{<t})}{\pi_{\mathrm{ref}}(o^-_t|q,o^-_{<t})}-\beta\log\frac{\pi_\theta(o^+_t|q,o^+_{<t})}{\pi_{\mathrm{ref}}(o^+_t|q,o^+_{<t})}\right)
```

白话读法：DPO 的系数是「负例相对参考模型的概率比」减「正例相对参考模型的概率比」再过 sigmoid；正例与负例的梯度方向相反。

```math
GC_{\mathrm{PPO}}(q,o,t,\pi_{\theta_{rm}})=A_t
```

白话读法：PPO 直接把 GAE 算出的 advantage 当作梯度系数。

```math
GC_{\mathrm{GRPO}}(q,o,t,\pi_{\theta_{rm}})=\hat A_{i,t}+\beta\left(\frac{\pi_{\mathrm{ref}}(o_{i,t}|q,o_{i,<t})}{\pi_\theta(o_{i,t}|q,o_{i,<t})}-1\right)
```

白话读法：GRPO 的系数是组相对 advantage 加上 KL 项带来的梯度；KL 项随 `π_ref/π_θ` 变化，因此即使 advantage 相同，偏离参考策略的 token 也会被额外拉回。原文 Eq (20)(21) 的条件项写作 `o_{i,<t}`、省略了 `q`；上面按 Eq (3) 的记号补上 `q`，含义不变。

**这张表最重要的对比是 GRPO 与 Online RFT**：两者都是 online 采样，但 Online RFT 的系数只有 0 或 1，且只奖励正确输出；GRPO 的系数由 reward model 的分数连续缩放，正负都可能出现，因此能「按好坏程度」加强或惩罚。论文的 Figure 5 就是用这个差别解释 GRPO 为什么高于 Online RFT。

> 附录 Eq (6)–(21) 还给出 SFT、RFT、Online RFT、DPO、PPO、GRPO 的目标函数与梯度中间步骤；本笔记只展开与 GRPO 对比直接相关的 Eq (10)(14)(18)(21)。其余公式是同一套推导的展开，不影响本节结论；需要实现时按编号回原文。

### 6. 与已有方法的结构差异

- **vs Minerva / Llemma**：它们也做数学继续预训练，但语料以 arXiv/网页为主、模型更大；DeepSeekMath 用更小的 7B 和更聚焦的网页语料，在竞赛数学上追平或超过更大的模型。
- **vs PPO**：GRPO 去掉了 value function，用组内奖励的均值/标准差代替 baseline；KL 从 reward 移到 loss；其余 clip 机制保留。
- **vs RFT / Online RFT**：RFT 是离线拒绝采样，只对正确输出做 SFT；Online RFT 改成在线采样，但仍是 0/1 系数；GRPO 用模型奖励与连续系数，能惩罚错误、按幅度缩放。
- **vs DPO**：DPO 是离线成对偏好，不需要 reward model 在线打分；GRPO 是在线策略优化，需要 reward model，但能利用同题多答的比较结构。
- **vs Math-Shepherd / WizardMath**：它们用 process reward model 或 PPO 做数学 RL；DeepSeekMath 的 GRPO 仍可用 process reward，但省掉 critic，并把方法统一到一个梯度框架里。

---

## 主要结果

### 1. 语料质量（Table 1）

见上文完整 Table 1。最关键的三组对比：

- **vs Proof-Pile-2（51.9B）**：DeepSeekMath Corpus 在 GSM8K 23.8 vs 14.3、MATH 13.6 vs 11.2、CMATH 41.5 vs 19.9、Gaokao-MathQA 23.6 vs 11.7 上明显更高；SAT 56.3 vs 43.8、MMLU-STEM 33.1 vs 29.2、OCW 4.8 vs 3.7、Gaokao-MathCloze 5.9 vs 5.1 也更高。8 列全胜。
- **vs OpenWebMath（13.6B）**：GSM8K 23.8 vs 11.5、MATH 13.6 vs 8.9、CMATH 41.5 vs 16.8；说明「同是 Common Crawl，筛选与扩充种子带来了明显差别」。
- **vs No Math Training**：数学训练把 GSM8K 从 2.9 提到 23.8、MATH 从 3.0 提到 13.6；中文 CMATH 从 12.3 提到 41.5。

Table 1 的语料大小是 120.2B，正文概称 120B；这是分词器口径与概数的差别，不是两个不同语料。

### 2. base 模型（Table 2–4）

- **无工具 few-shot CoT（Table 2）**：DeepSeekMath-Base 7B 的 GSM8K 64.2、MATH 36.2、OCW 15.4、SAT 84.4、MMLU-STEM 56.5、CMATH 71.7、Gaokao-MathCloze 20.3、Gaokao-MathQA 35.3；8 列均为开源 base 最高。MATH 36.2 比 Minerva 540B 的 33.6 高 2.6 个点，GSM8K 64.2 比 58.8 高 5.4 个点；但 OCW 15.4 低于 17.6、MMLU-STEM 56.5 低于 63.9。
- **工具与形式化（Table 3，few-shot）**：GSM8K+Python 66.9、MATH+Python 31.4，高于 Llemma 34B 的 64.6/26.3；miniF2F-valid 25.8、test 24.6，高于 Llemma 34B 的 21.0/21.3。形式化证明用的是「生成 proof sketch + Sledgehammer 补细节」的 few-shot 流程，不是端到端证明器。
- **通用与代码（Table 4）**：MMLU 54.9（前身 checkpoint† 42.9）、BBH 59.5（42.9）；HumanEval 40.9（zero-shot）、MBPP 52.6（few-shot），和前身 checkpoint† 的 40.2/52.6 基本持平，但低于最终 Coder 的 43.2/60.4。原文的「maintains coding performance」应按这个参照读。

### 3. Instruct 与 RL（Table 5）

Table 5 共 26 个模型行（CoT 区块 19 行 + Tool 区块 7 行），下表全表转写。原文只有 Gemini Ultra 的 GSM8K 94.4% 与 Gemini Pro 的 GSM8K 86.5% 标灰（32 候选多数投票），其余（包括两者 MATH 列的 53.2/32.6）都是 Top1；四个 DeepSeekMath 模型名在原文加粗，数值单元格只有两条 DeepSeekMath-RL 行加粗。

| 模型 | 大小 | GSM8K | MATH | MGSM-zh | CMATH |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Chain-of-Thought Reasoning** | | | | | |
| **Closed-Source Model** | | | | | |
| Gemini Ultra | — | 94.4%* | 53.2% | — | — |
| GPT-4 | — | 92.0% | 52.9% | — | 86.0% |
| Inflection-2 | — | 81.4% | 34.8% | — | — |
| GPT-3.5 | — | 80.8% | 34.1% | — | 73.8% |
| Gemini Pro | — | 86.5%* | 32.6% | — | — |
| Grok-1 | — | 62.9% | 23.9% | — | — |
| Baichuan-3 | — | 88.2% | 49.2% | — | — |
| GLM-4 | — | 87.6% | 47.9% | — | — |
| **Open-Source Model** | | | | | |
| InternLM2-Math | 20B | 82.6% | 37.7% | — | — |
| Qwen | 72B | 78.9% | 35.2% | — | — |
| Math-Shepherd-Mistral | 7B | 84.1% | 33.0% | — | — |
| WizardMath-v1.1 | 7B | 83.2% | 33.0% | — | — |
| DeepSeek-LLM-Chat | 67B | 84.1% | 32.6% | 74.0% | 80.3% |
| MetaMath | 70B | 82.3% | 26.6% | 66.4% | 70.9% |
| SeaLLM-v2 | 7B | 78.2% | 27.5% | 64.8% | — |
| ChatGLM3 | 6B | 72.3% | 25.7% | — | — |
| WizardMath-v1.0 | 70B | 81.6% | 22.7% | 64.8% | 65.4% |
| **DeepSeekMath-Instruct** | 7B | 82.9% | 46.8% | 73.2% | 84.6% |
| **DeepSeekMath-RL** | 7B | **88.2%** | **51.7%** | **79.6%** | **88.8%** |
| **Tool-Integrated Reasoning** | | | | | |
| **Closed-Source Model** | | | | | |
| GPT-4 Code Interpreter | — | 97.0% | 69.7% | — | — |
| **Open-Source Model** | | | | | |
| InternLM2-Math | 20B | 80.7% | 54.3% | — | — |
| DeepSeek-LLM-Chat | 67B | 86.7% | 51.1% | 76.4% | 85.4% |
| ToRA | 34B | 80.7% | 50.8% | 41.2% | 53.4% |
| MAmmoTH | 70B | 76.9% | 41.8% | — | — |
| **DeepSeekMath-Instruct** | 7B | 83.7% | 57.4% | 72.0% | 84.3% |
| **DeepSeekMath-RL** | 7B | **86.7%** | **58.8%** | **78.4%** | **87.6%** |

`*` 原文灰色数字，表示 32 候选多数投票；其余为 Top1。原文没有给 Table 5 主表的解码/温度设置；Figure 7 的 Maj@K/Pass@K 明确 temperature 0.7。原文 Table 5 的 caption 另称 DeepSeekMath-RL「beats all open-source models from 7B to 70B」；严格看 Tool 区块的 GSM8K，DeepSeekMath-RL 与 DeepSeek-LLM-Chat 67B 都是 86.7%，是持平而不是严格更高。

关键读法：

- **RL 的增益是全面的，不只是 MATH**：CoT 的 GSM8K +5.3、MATH +4.9、MGSM-zh +6.4、CMATH +4.2；Tool 的 GSM8K +3.0、MATH +1.4、MGSM-zh +6.4、CMATH +3.3。RL 训练数据只有 GSM8K/MATH 的 CoT 题，但中文、工具、MGSM-zh 都涨，说明收益不是只记住了训练题。
- **MATH 51.7 与闭源顶部的差距很小**：GPT-4 52.9、Gemini Ultra 53.2，差 1.2/1.5 个点；但它仍是 7B 模型，且没有用外部工具或投票（对比的是 Top1 列）。
- **摘要里的 60.9% 是另一回事**：摘要说 64 样本 self-consistency 达到 60.9% MATH；正文与 Table 5 没有给这组的温度、投票规则或逐项设置，不能把它和 51.7% 的 Top1 当成同一口径。本笔记只把它当作摘要声明。
- **「Instruct beats all 7B counterparts」在 GSM8K 上有反例**：Math-Shepherd-Mistral 7B 84.1、WizardMath-v1.1 7B 83.2 都高于 Instruct 的 82.9；CoT 区块的 MATH 46.8 确实是所有开源模型最高。原文这句话若按「全部 7B 对手、全部指标」读，不成立。

### 4. code / arXiv 消融（Table 6–9）

**代码训练（Table 6、Table 7）**。1.3B 模型上比较。注意 §5.1 的代码/arXiv 消融使用第二轮采集的 89B 子集，不是最终 120B 语料（§5.1 p15）；这些结论不能直接当成 120.2B 语料的性质。

- 两阶段「代码 400B → 数学 150B」在无工具数学上最好：GSM8K 21.9、MATH 15.3、CMATH 39.7；两阶段「通用 400B → 数学 150B」是 19.1/14.4/37.2；只做数学 150B 是 20.5/13.1/37.6。
- 有工具时，一阶段「代码 400B + 数学 150B 混合」最好：GSM8K+Python 19.7、MATH+Python 13.5；代码→数学是 17.4/9.4；只数学是 11.4/6.5。混合训练同时保住了代码能力：Table 7 的 HumanEval 29.3、MBPP 39.4，而代码→数学只剩 12.2/17.0（灾难性遗忘）。
- 代价是：在 1.3B 上，混合训练的无工具数学（GSM8K 17.6、MATH 12.1）低于纯数学（20.5/13.1）。作者猜测是小模型容量不足以同时吸收代码与数学，这个解释没有在 7B 上验证。

**arXiv 训练（Table 8、Table 9）**。用 MathPile（8.9B，>85% arXiv）或 ArXiv-RedPajama（28.0B）继续训练；1.3B 训 150B token，7B Coder 只训 40B token（§5.1.2 p18）：

- 1.3B：无数学训练 GSM8K 2.9、MATH 3.0、CMATH 12.3；MathPile 2.7/3.3/1.2；ArXiv-RedPajama 3.3/3.4/7.4。CMATH 明显下降。
- 7B Coder：无数学训练 GSM8K 29.0、MATH 12.5、CMATH 45.9；MathPile 23.6/11.5/37.9；ArXiv-RedPajama 28.1/11.1/42.6。
- 形式化：无数学训练 miniF2F-valid/test 20.1/21.7；MathPile 16.8/16.4；ArXiv-RedPajama 14.8/11.9。
- 例外：SAT 在 7B 上从 40.6 升到 50.0（ArXiv-RedPajama）；7B 的 Gaokao-MathQA 在 MathPile/ArXiv 都上升（21.1→25.6/24.8），Gaokao-MathCloze 只在 ArXiv-RedPajama 上升（5.9→7.6）。因此「arXiv 无效」是总体判断，不是每一列都下降；作者自己在 §5.1.2 也列了三条未研究边界（informalization、与其他数据混合、更大模型规模）。

### 5. RL 机制实验（Figures 5–7）

**online vs offline、process vs outcome（Figure 5，1.3B）**。在 DeepSeekMath-Instruct 1.3B 上比较 RFT、Online RFT、GRPO+OS、GRPO+PS：

- Online RFT 在早期与 RFT 接近，后期明显拉开；作者解释为早期 actor 与 SFT 模型还很像，采样差异小，越到后期在线采样越有价值。
- GRPO 高于 Online RFT；作者归因于梯度系数：Online RFT 只对正确输出加 1、不惩罚错误，GRPO 用 reward model 的分数连续缩放，正负都能体现。
- GRPO+PS 整体/最终高于 GRPO+OS（两条曲线多次交叉，不是全程逐点高于），说明 step-level 的细粒度信用分配有增益。

![Figure 5：1.3B Instruct 上不同 RL 方法的曲线；注意这是 1.3B 机制实验，不是 7B 主结果（原文 p19）](assets/fig5.png)

**迭代 RL（Figure 6，7B）**。图 6 的每个面板画了 Iteration-0/1/2 三条分段曲线；正文说做了两轮迭代，并说第一轮提升最明显。按图与正文的对应关系，可把 Iteration-0 理解为初始 RM 下的起点段、Iteration-1/2 为正文所说的两轮迭代（原文没有逐条解释编号与横轴分段）。GSM8K 上第二轮的轮末读数继续小幅上升，MATH 基本持平/略低；第一轮增益更大是正文的说法，不能把三条分段曲线当成同一段连续训练逐点比较。原文没有说明这些曲线是否多次运行取平均，也没有给方差或置信区间，图上只能看到一条轨迹。

![Figure 6：7B 模型的迭代 GRPO；GSM8K 继续上升，MATH 基本持平/略低（原文 p20）](assets/fig6.png)

**RL 提升了什么（Figure 7，7B）**。在 GSM8K 与 MATH 上比较 SFT 与 RL 的 Maj@K、Pass@K（温度 0.7）：

- RL 的 Maj@K 全程高于 SFT，但差距随 K 增大而缩小（SFT 的 Maj@K 逐渐追上）。复核时在 400 dpi 资产上按颜色通道取纯色像素中位数：GSM8K 的差距从约 6.5 个点（K=1）缩到约 1.5（K=64），MATH 从约 6.2 缩到约 1.0（图中读数，取数口径见 `audit.md`）。
- Pass@K 在高 K 处趋于重合：GSM8K 高 K 处 RL 甚至略低，MATH 在 K=64 附近两者接近；K=1 时 Pass@1 与 Maj@1 相同，RL 在这一点的 Pass@1 也高于 SFT。
- 作者据此判断（主要针对高 K 的 Maj@K）：RL 主要是让输出分布更稳、把本来就在 TopK 里的正确答案「选」出来，而不是增加模型的基础解题能力。这个解释与「RL 只在 GSM8K/MATH CoT 数据上训练」一致，也解释了为什么 out-of-domain 也能涨：更像是在校准输出分布，而不是学新知识。

![Figure 7：SFT 与 RL 的 Maj@K / Pass@K；RL 提升 Maj@K，高 K 的 Pass@K 基本不涨（原文 p21）](assets/fig7.png)

### 6. 结果怎么读

- **最强证据是「同预算、同模型、换语料」的 Table 1**：它把数据质量的影响隔离出来了；但它是 1.3B、150B token 的受控实验，不是 7B 的消融。
- **7B 的 Table 2/3/4 是「模型级」对比**：DeepSeekMath-Base 与 Minerva/Llemma/Mistral 的训练数据、token 数、评测协议并不完全一致，不能把差距全部归因于语料。
- **Table 5 是「系统级」对比**：闭源模型的版本、解码、投票设置不完全可控；原文用灰色标出 32 候选多数投票，读表时要看清是 Top1 还是 majority。
- **RL 的因果证据主要来自 Figure 5/6/7 的受控比较**：它们支持「online 优于 offline、process 优于 outcome、迭代有增益、RL 提升 Maj@K 而高 K 的 Pass@K 基本不涨」，但每个条件只有一条曲线，原文没有说明是否多次运行取平均，也没有给误差棒。

---

## 边界与局限

### 作者明确承认的

- **几何与定理证明仍弱**：作者说在 dry run 中模型处理不了三角形、椭圆相关的问题，可能反映预训练/微调的数据选择偏差（§6）。
- **规模限制 few-shot**：DeepSeekMath 不如 GPT-4 的 few-shot 能力；GPT-4 能靠 few-shot 示例提升，DeepSeekMath 的 zero-shot 与 few-shot 表现接近（§6）。
- **arXiv 结论有边界**：作者明确说没有研究 arXiv 对 informalization、与其他数据混合、更大模型规模的影响（§5.1.2）。
- **代码混合的容量解释是猜测**：1.3B 上混合训练牺牲无工具数学，作者猜是容量不足，未在 7B 上验证（§5.1.1）。
- **RL 只用了 SFT 问题 + naive nucleus sampling**：作者说这可能是 RL 只提升 Maj@K 的原因（§5.2.3）。
- **RL 的未来方向**：数据源（OOD 问题、树搜索/高级解码、高效推理）、对噪声奖励稳健的算法（文中引用 PRM800K 约 20% 标注错误）、reward model 的泛化/不确定性/process RM（§5.2.3）。

### 读者根据证据提出的

- **GRPO 的「省资源」只有定性声明**：原文说省掉与策略同规模的 value model、显著降低训练资源，但没有显存、吞吐、GPU 小时或与 PPO 的对照测量。每题 64 条采样的成本也没有展开。
- **RL 曲线没有误差棒**：Figure 5/6/7 的每个条件只有一条曲线；原文没有说明是否多次运行取平均，也没有给方差/置信区间。Table 5 的分数也没有置信区间或显著性检验。
- **Table 5 的两处全称断言要打折**：Instruct「beats all 7B counterparts」在 GSM8K 上有 Math-Shepherd-Mistral 7B 84.1、WizardMath-v1.1 7B 83.2 两个反例；RL「beats all open-source 7B–70B」在 Tool 的 GSM8K 上与 DeepSeek-LLM-Chat 67B 同为 86.7（持平）。
- **§2.3 的「maintains coding」参照不明**：相对最终 DeepSeek-Coder-Base-v1.5 的 43.2/60.4，DeepSeekMath-Base 的 40.9/52.6 是下降；相对初始化用的前身 checkpoint† 的 40.2/52.6 才是持平。原文没有在句子里点明参照的是哪一个。
- **arXiv「无效」有列级例外**：7B 的 SAT 从 40.6 升到 50.0（ArXiv-RedPajama），7B 的 Gaokao-MathQA 在 MathPile/ArXiv 都上升（21.1→25.6/24.8），Gaokao-MathCloze 只在 ArXiv-RedPajama 上升（5.9→7.6）；1.3B 则相反（Gaokao-MathQA 17.9→2.3–2.8）。「无效」应理解为多数数学基准没有稳定收益，而不是所有指标都下降。
- **60.9% 的 self-consistency 只有摘要**：正文没有给这组的温度、采样数、投票规则或与 51.7% Top1 的逐项对照；不能把它当作 Table 5 的同一行结果。
- **「RL 提升 Maj@K、高 K 的 Pass@K 不涨」是解释而非因果证明**：它支持「分布更稳」的假说，但没有做分布度量、温度消融或「新题」测试；也没有排除 RL 只是让答案格式/终止符更规范带来的答案匹配收益。
- **数据去污染只到 n-gram 级**：10-gram/3-gram 精确匹配能挡住直接泄漏，但不能证明语义等价题、翻译题或改数题没有进入语料；论文没有报告污染审计的抽样结果。
- **只测英文/中文数学**：多语言能力只在 MGSM-zh、CMATH 等中文基准上验证；「multilingual」的覆盖范围有限。
- **正文没有报告人类评测或系统错误分析**：数学问答主结果用准确率（Top1；Table 5 部分为多数投票），形式化证明与代码另有 proof success / Pass@1 指标；几何、证明、开放题的错误类型没有系统分类。

---

## 与其他工作的关系

- **Minerva（Lewkowycz et al., 2022）**：PaLM 540B 上做数学继续预训练，是本文最直接的「大模型 + 数学语料」对照；DeepSeekMath 用 7B 在 MATH/GSM8K 上超过它，但 OCW/MMLU-STEM 仍低。Table 2 的 Minerva 数字直接引自该文。
- **Llemma / Proof-Pile-2（Azerbayev et al., 2023）**：Proof-Pile-2 = OpenWebMath + AlgebraicStack + arXiv，比例 2:4:1；Llemma 34B 是本文最强的开源 base 对照。本文的 Table 1 把 Proof-Pile-2 当语料基线，Table 2/3 把 Llemma 当模型基线。
- **MathPile / OpenWebMath**：本文的语料对照；MathPile 8.9B（>85% arXiv）、OpenWebMath 13.6B（Common Crawl 过滤）。Table 1 显示「同是网页/arXiv，筛选方式不同，下游差距很大」。
- **PPO / RLHF（Schulman et al., 2017; Ouyang et al., 2022）**：GRPO 的直接前身；本文保留 PPO 的 clip 与 KL 正则，去掉 value function，把 KL 从 reward 移到 loss。
- **Math-Shepherd（Wang et al., 2023b）**：process supervision 与 process reward model 的来源之一；本文的 process GRPO 沿用其 step-level 奖励思路，并用组内归一化 + 未来步骤求和做 advantage。
- **WizardMath（Luo et al., 2023）**：用 PPO 做数学 RL 的代表；Table 5 里 WizardMath-v1.1 7B 是 Instruct 在 GSM8K 上的反例之一。
- **RFT（Yuan et al., 2023a）与 DPO（Rafailov et al., 2023）**：本文统一范式中的离线方法；RFT 是「拒绝采样 + SFT」，DPO 是「成对偏好 + sigmoid 系数」。
- **DeepSeek-R1（00095，[合并笔记](../deepseek-r1/note.md)）**：R1 沿用 GRPO 家族做推理 RL，但奖励与数据设置不同（R1 强调规则奖励、冷启动与多阶段训练）；不要把本文的 reward model + 144K GSM8K/MATH 设置直接套到 R1。
- **DeepSeek-V3（00042，[笔记](../2412.19437-v2-deepseek-v3/note.md)）**：V3 的后训练使用 GRPO；V3 笔记里的 GRPO 公式与本文同源，但 V3 的模型规模、数据与奖励设置不同。
- **DeepSeek-V3.2 / V4（00133 / 00172，[V3.2 笔记](../2512.02556-v1-deepseek-v3.2/note.md)、[V4 笔记](../deepseek-v4/note.md)）**：更晚的代际；GRPO 仍是其 RL 工具箱的一部分，但 V3.2/V4 的稀疏注意力、长上下文与 agent 数据不在本文范围内。
- **DeepSeekMath-V2（00136）**：DeepSeek-AI 后续的「自验证数学推理」工作；本文是它的前作之一，但 V2 的目标（self-verifiable reasoning）与本文的「网页语料 + GRPO」不同，不能把两篇的数字混用。

---

## 延伸阅读

- 原文：arXiv:2402.03300v3，§2 数据与预训练、§4 GRPO、§5.2 统一范式与 RL 分析、Appendix A.1 推导。
- 代码/模型：https://github.com/deepseek-ai/DeepSeek-Math（MIT；本笔记未运行）。
- 相关笔记：[DeepSeek-R1](../deepseek-r1/note.md)、[DeepSeek-V3](../2412.19437-v2-deepseek-v3/note.md)、[DeepSeek-V3.2](../2512.02556-v1-deepseek-v3.2/note.md)、[DeepSeek-V4](../deepseek-v4/note.md)。
- 外部背景：PPO（Schulman et al., 2017）、RLHF（Ouyang et al., 2022）、Math-Shepherd（Wang et al., 2023b）、Llemma/Proof-Pile-2（Azerbayev et al., 2023）。

<!-- 复核档案见同目录 audit.md（不随站点发布） -->
