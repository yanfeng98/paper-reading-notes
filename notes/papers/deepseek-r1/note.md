# DeepSeek-R1：技术报告 v1 与 Nature 2025 版

## 来源信息

| 项 | 内容 |
| --- | --- |
| 标题 | 技术报告：DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning；Nature：DeepSeek-R1 incentivizes reasoning in LLMs through reinforcement learning |
| 作者 / 机构 | DeepSeek-AI；Nature 版署名 DeepSeek-AI Team, Hangzhou, China，通讯作者 Wenfeng Liang。两版都列 18 位核心贡献者；Nature 明确按字母序，v1 附录 A 的名单顺序见原文；Nature 版文末注明这些核心贡献者 contributed equally |
| 来源 A | [GitHub: deepseek-ai/DeepSeek-R1/DeepSeek_R1.pdf](https://github.com/deepseek-ai/DeepSeek-R1/blob/main/DeepSeek_R1.pdf)；arXiv 编号 [2501.12948](https://arxiv.org/abs/2501.12948) |
| 归档 A | [原文 PDF](../../../papers/00045-DeepSeek_R1.pdf)（22 页，sha256 `d3571bb07eb86d0839481db5f76e4b881e87a21bbacc953069db07e6b23d7995`，仓库编号 00045） |
| 来源 B | [Nature 645, 633 (2025)](https://www.nature.com/articles/s41586-025-09422-z)；DOI `10.1038/s41586-025-09422-z` |
| 归档 B | [原文 PDF](../../../papers/00095-DeepSeek_R1.pdf)（11 页，sha256 `916fdaafc3b44143a9744481d079744f773d73d06372f82b1dba1076525927f2`，仓库编号 00095） |
| 版本 | 技术报告 arXiv v1（2025-01-22 提交，22 页；归档副本为 iOS 重导出，带读者高亮与圈注）；Nature 收稿 2025-02-14、接收 2025-07-17、在线 2025-09-17、纸刊 2025-09-18；arXiv 已于 2026-01-04 更新到 v2（86 页） |
| 阅读范围 | 技术报告 22 页全文（摘要、正文、附录 A）；Nature 11 页全文（正文、Methods、Extended Data Fig 1–2、Extended Data Table 1）；arXiv v2 只做版本级比对，未逐节阅读；Nature 的 Supplementary Information 未随 PDF 提供，未读 |
| 许可 | 技术报告 PDF 未标注许可，arXiv abs 页为 `nonexclusive-distrib/1.0`；Nature 版为 CC BY 4.0（Open Access） |
| 阅读日期 | 2026-11-29 |

---

## 核心结论

一句话：**DeepSeek-R1 用「可验证的最终答案 + 规则奖励 + GRPO」把长链思维（long CoT）从人工示范里解放出来：R1-Zero 证明不做 SFT 也能靠纯 RL 长出反思与验证，R1 再用冷启动、拒绝采样和第二段 RL 把它变成可读、可用的模型；蒸馏则把同一套推理模式压进 1.5B–70B 的稠密模型。**

- **同一工作的两个版本**：仓库里的 00045 是 2025-01 的 22 页技术报告 v1；00095 是 2025-09 的 Nature 同行评审版（11 页）。两者不是两项工作，关键差异在 R1-Zero 的训练长度：v1 的 AIME 2024 pass@1 是 **71.0**，Nature/v2 是 **77.9**；最终 R1 的主表数字基本一致（AIME 79.8、MATH 97.3、MMLU 90.8、GPQA 71.5 等）。
- **问题**：o1 证明了推理时扩展（test-time scaling）有效，但长 CoT 从哪来？主流做法依赖大量人工标注的推理轨迹，成本高，也把模型限制在人类示范的思路上。
- **核心方法**：以 DeepSeek-V3-Base 为基座，用 GRPO（无 critic）和规则奖励（答案正确性 + 格式）直接做 RL，得到 R1-Zero；R1 在此之上加入数千条冷启动长 CoT、一次推理 RL、拒绝采样 SFT（约 600k 推理 + 200k 非推理样本）和一次全场景 RL。
- **最有信息量的新证据**：Nature Table 2 给出 R1-Zero → Dev1 → Dev2 → Dev3 → R1 的逐阶段结果。冷启动让 AIME 从 77.9 掉到 59.0，但 IF-Eval 从 46.6 升到 71.7、Arena-Hard 从 53.6 升到 77.0；推理 RL 把 AIME 拉回 74.0，拒绝采样 SFT 到 78.1，最后一段 RL 到 79.8，同时把 AlpacaEval 2.0 从 62.1 推到 87.6。
- **R1 的关键数字**：AIME 2024 79.8、MATH-500 97.3、Codeforces 2029（96.3 百分位）、MMLU 90.8、MMLU-Pro 84.0、GPQA Diamond 71.5、LiveCodeBench 65.9、SWE-bench Verified 49.2、Aider-Polyglot 53.3、AlpacaEval 2.0 87.6、Arena-Hard 92.3。
- **代价**：R1 并非在所有指标上都超过 R1-Zero：GPQA 71.5 低于 75.8，SimpleQA 30.1 低于 30.3，CNMO 2024 78.8 低于 88.1，C-SimpleQA 63.7 低于 66.4，CLUEWSC 92.8 低于 93.1，C-Eval 91.8 低于 92.8。至少从表上看，可读性与通用能力的提升伴随着这些指标的下降；论文没有做因果归因。
- **版本提醒**：引用 R1-Zero 时，必须说清是 v1 的 71.0 还是 Nature/v2 的 77.9。两者对应不同的训练配置，不能混用。详见「版本关系」。

---

## 问题

### o1 打开了「推理时扩展」，但没公开怎么做出来

论文把 2024 年的 o1 系列描述为首次用更长的思维链把「推理时计算」变成独立于预训练规模的扩展轴，带来了数学、代码和科学推理的提升。但公开文献里，达到同等通用推理能力的路径并不清楚：过程奖励模型（PRM）、RL、MCTS/Beam Search 都有人试，效果都没有到 o1 的水平。

### 人工推理轨迹既是瓶颈，也是天花板

当时增强推理的主流方式是收集人类写的高质量多步推理，再做 SFT。问题有两层：

1. **规模化难**：逐步推理的标注比普通问答贵得多，而且不同领域的「好步骤」很难统一。
2. **认知偏差**：模型被要求模仿人类的解法，思路会被示范限制住；作者假设，不受人类模式约束的 RL 可能探索出非人类但更有效的推理路径。

### 为什么选「纯 RL + 规则奖励」

作者把推理任务看成「有明确答案、可自动判分」的问题：数学题可以比对最终答案，代码题可以跑测试。于是奖励可以只依赖最终正确性和格式，不需要训练一个会被人钻空子的神经奖励模型。这个选择是整篇工作的支点：**先用可验证任务证明纯 RL 能长出推理，再讨论怎么把它推广到不可验证的领域。**

### R1-Zero 的两个产品化缺陷

纯 RL 的 R1-Zero 虽然强，但输出可读性差、会中英混杂，而且只擅长推理，不擅长写作、开放问答等任务。R1 的冷启动、拒绝采样和第二阶段 RL，主要就是为这两个缺陷服务。

---

## 核心想法

### 一句话

**不要教模型「怎么想」，只奖励「想对了」；先让 RL 自己发现反思和验证，再用少量高质量数据把它整理成人类可读的形式。**

### 三个层次

| 层次 | 做法 | 作用 |
| --- | --- | --- |
| R1-Zero | V3-Base + GRPO + 规则奖励，不做 SFT | 证明纯 RL 能涌现推理；但不可读、通用弱 |
| R1 | 冷启动 SFT → 推理 RL → 拒绝采样 SFT → 全场景 RL | 把推理能力产品化，兼顾可读性与通用能力 |
| 蒸馏 | 用 R1 产出的样本 SFT 六个稠密模型 | 把推理模式压进 1.5B–70B，避免小模型自己做大 RL |

### 为什么 GRPO 适合这件事

PPO 需要一个与策略同规模的 critic 来估计基线，训练成本高。GRPO 对每个问题采样一组回答，用组内奖励的均值和标准差做标准化，直接得到每个回答的优势；省掉 critic 后，同样的算力可以更多花在 rollout 和验证上。对「答案可自动判分」的任务，这个取舍很划算。

### Nature 版的论证重点

技术报告更像「我们做了什么」，Nature 版更像「我们证明了什么」。它的核心论断可以概括为：**解锁推理潜力的关键不是大规模人工标注，而是难题、可靠验证器和足够的 RL 算力。** 这句话把方法的前提说得很清楚：没有可靠验证器的领域，这套方法不成立。

### 为什么蒸馏也重要

R1-Zero 的纯 RL 需要巨大的算力，而且小模型自己 RL 未必能追上来。R1 把训练数据整理成约 800k 条样本（技术报告 v1 的数字：约 600k 推理 + 200k 非推理），直接 SFT 给小模型；这相当于把「怎么反思、怎么验证、怎么回头改」压缩成可复制的数据。v1 Table 6 的对比是这条主张的核心证据：同样 32B，蒸馏 72.6，自己 RL 47.0。

### 代价与边界

- 规则奖励只适用于有可靠验证器的领域；写作、开放问答这类任务无法只靠规则。
- 纯 RL 会带来语言混杂和不可读的长篇输出，需要额外的语言一致性奖励与冷启动数据。
- 第二阶段引入偏好奖励模型后，也把 reward hacking 的风险带回来；可以理解为作者仍在推理任务上坚持规则奖励的原因之一（v1 未给第二阶段的步数细节，Nature 版 Methods 补充为 1,700 步、偏好奖励只在最后 400 步加入）。
- 推理能力强不等于通用能力强：函数调用、多轮、角色扮演、JSON 输出等仍是短板。

---

## 方法

### 3.1 GRPO：用组内相对优势替代 critic

对每个问题 $q$，从旧策略 $\pi_{\theta_{\mathrm{old}}}$ 采样一组回答 $\{o_1,\ldots,o_G\}$，然后用组内奖励的均值与标准差标准化得到优势 $A_i$。技术报告 Eq (1)–(3) 与 Nature Methods Eq (1)–(3) 形式一致：

```math
\mathcal{J}_{GRPO}(\theta)
= \mathbb{E}_{q\sim P(Q),\,\{o_i\}_{i=1}^{G}\sim \pi_{\theta_{old}}(O|q)}
\left[
\frac{1}{G}\sum_{i=1}^{G}
\left(
\min\left(
\frac{\pi_\theta(o_i|q)}{\pi_{\theta_{old}}(o_i|q)} A_i,\;
\mathrm{clip}\left(
\frac{\pi_\theta(o_i|q)}{\pi_{\theta_{old}}(o_i|q)},
1-\epsilon,\,
1+\epsilon
\right) A_i
\right)
- \beta\, \mathbb{D}_{KL}(\pi_\theta \,\|\, \pi_{ref})
\right)
\right]
```

读法：每个回答的重要性采样比被裁到 `[1-ε, 1+ε]`，优势为正就提高概率、为负就降低概率；同时用 KL 惩罚把策略拉在参考策略附近，避免 RL 把模型推得太远。

```math
A_i = \frac{r_i - \mathrm{mean}(\{r_1,\dots,r_G\})}{\mathrm{std}(\{r_1,\dots,r_G\})}
```

读法：优势不是绝对奖励，而是「在同一问题的 G 个回答里排第几」。这让不同难度的题目可以在同一个尺度上比较。

```math
\mathbb{D}_{KL}(\pi_\theta \,\|\, \pi_{ref})
= \frac{\pi_{ref}(o_i|q)}{\pi_\theta(o_i|q)}
- \log\frac{\pi_{ref}(o_i|q)}{\pi_\theta(o_i|q)}
- 1
```

读法：这是 KL 的一个低方差估计（k3 估计），只依赖参考策略与当前策略在采样回答上的概率比；它可能为负，但期望意义上是非负的。

### 3.2 奖励设计

**规则奖励**用于数学、代码、逻辑等可验证数据，由准确性奖励和格式奖励等权相加：

```math
R_{rule} = R_{acc} + R_{format}
```

- 准确性奖励：数学题要求把最终答案写在指定格式里（例如 boxed），用规则比对；代码题用编译器跑预定义测试用例。
- 格式奖励：要求把思考过程放在 `<think>` 与 `</think>` 之间；`<answer>` 标签来自训练模板（v1 Table 1、Nature p2），原文没有说明最终答案标签是否也计入格式奖励。

作者明确不对推理任务使用神经奖励模型（无论 outcome 还是 process），因为大规模 RL 下神经奖励模型容易被 reward hacking，重训又贵又复杂。

**模型奖励**用于通用数据：v1 只给了概念，Nature 版 Methods 补充了帮助性奖励模型和安全性奖励模型的训练细节。

- 帮助性：用 Arena-Hard prompt 格式构造偏好对；每对查询 DeepSeek-V3 四次，随机交换 A/B 位置，取四次判断的平均；只保留分数差大于 1 的对；并控制 chosen/rejected 的长度可比。共 66,000 对，batch 256、学习率 `6e-6`、训练 1 个 epoch、最大长度 8,192。
- 安全性：106,000 条 prompt，模型生成回答后按安全准则标注 safe/unsafe，用 pointwise 方法训练；超参数与帮助性模型相同。
- 帮助性只看最终摘要，避免干扰推理过程；无害性看整个回答（含推理过程），以覆盖潜在风险。

**语言一致性奖励**用于缓解中英混杂：

```math
R_{language} = \frac{\mathrm{Num}(\mathrm{Words}_{target})}{\mathrm{Num}(\mathrm{Words})}
```

即目标语言词数占 CoT 总词数的比例。作者说消融显示这会带来轻微性能下降，但可读性更好，所以仍然保留。

第二段 RL 的总奖励为（Nature Eq (8)–(10)）：

```math
R = R_{reasoning} + R_{general} + R_{language}
```

其中推理部分用规则奖励，通用部分用偏好奖励模型加格式奖励。

### 3.3 R1-Zero：纯 RL 的涌现

**技术报告 v1**：AIME 2024 pass@1 从 15.6% 升到 71.0%，cons@64 进一步到 86.7%，超过 o1-0912 的 83.3。15.6% 的起点见 v1 §2.2.4/Fig 2；71.0、86.7、83.3 见 v1 Table 2。训练过程中，平均回答长度从约一千 token 持续上升到约九千至一万 token（v1 Fig 3 的图中读数，目测），模型开始自发出现反思（回头检查上一步）、验证和换解法等行为。

**Nature/v2**：同一指标改为 77.9%，cons@16 为 86.7%（Nature 正文与 Fig 1a）。两版的关键配置差异是更长的训练：Nature Methods 给出 10,400 步、1.6 个 epoch，8.2k 步前最大长度 32,768，之后 65,536；v1 正文没有给总步数，图中横轴到约 8.5k。

两版都记录了「aha moment」：一个中间 checkpoint 在推导中突然写下 “Wait, wait. Wait. That’s an aha moment I can flag here.”，然后回头重做。作者把它当作 RL 能自发产生元认知行为的证据；这是定性例子，不是因果实验。

R1-Zero 的缺陷也很直接：输出常常不适合阅读，可能中英混杂，缺少 markdown 结构；而且只优化推理，写作和开放问答弱。

### 3.4 R1：四阶段管线

```mermaid
flowchart LR
  A["DeepSeek-V3-Base"] --> B["R1-Zero（纯 RL）"]
  A --> C["冷启动 SFT"]
  C --> D["R1 Dev1"]
  D --> E["推理 RL"]
  E --> F["R1 Dev2"]
  F --> G["拒绝采样 + SFT"]
  G --> H["R1 Dev3"]
  H --> I["全场景 RL"]
  I --> J["DeepSeek-R1"]
  J --> K["6 个蒸馏模型"]
```

**阶段 1：冷启动。** 收集数千条长 CoT 数据，微调 V3-Base 作为 RL 的初始 actor。数据来源包括 few-shot 长 CoT 示例、直接提示模型生成带反思与验证的详细答案、把 R1-Zero 的输出整理成可读格式，以及人工后处理。输出格式被设计成 `|special_token|<reasoning_process>|special_token|<summary>`：推理过程在前，摘要收尾，既方便阅读，也方便后续只对摘要做偏好评估。

**阶段 2：推理导向 RL。** 用与 R1-Zero 相同的大规模 RL，但额外加入语言一致性奖励。作者说消融显示这会带来轻微性能下降，但可读性更好，所以仍然保留；最终奖励是准确性奖励与语言一致性奖励直接相加。

**阶段 3：拒绝采样 + SFT。** 在推理 RL 收敛后，用当前 checkpoint 对推理 prompt 采样多条回答，只保留正确的；再加入写作、事实问答、自我认知等非推理数据。技术报告 v1 的数字是推理数据约 600k、非推理数据约 200k、合计约 800k，SFT 2 个 epoch；Nature 正文只说「rejection sampling and SFT」，未给样本量。采样时会过滤掉中英混杂、超长段落和代码块的 CoT。

**阶段 4：全场景 RL。** 再用混合 prompt 做一次 RL：推理数据继续用规则奖励；通用数据用偏好奖励模型。帮助性（helpfulness）只看最终摘要，避免干扰推理过程；无害性（harmlessness）看整个回答（含推理过程），以覆盖潜在风险。Nature Methods 补充：第二段 RL 保留第一段的大部分参数，温度从 1 降到 0.7，共 1,700 步；通用指令数据和偏好奖励只在最后 400 步加入，以避免更长时间的偏好优化导致 reward hacking。

### 3.5 蒸馏：把推理模式压进小模型

用 R1 产出的约 800k 样本（技术报告 v1 的数字；Nature 正文只说 “several smaller models”，型号清单见 v1），直接 SFT 六个稠密模型：

- Qwen2.5-Math-1.5B
- Qwen2.5-Math-7B
- Qwen2.5-14B
- Qwen2.5-32B
- Llama-3.1-8B
- Llama-3.3-70B-Instruct

蒸馏只做 SFT，不加 RL。作者的理由是先证明「蒸馏本身有效」，把 RL 阶段留给社区；他们也提到在蒸馏模型上继续 RL 会有进一步提升，但没有在本文报告。

---

## 实验与证据

### 4.1 技术报告 v1 的评测设置

- 基准：MMLU、MMLU-Redux、MMLU-Pro、C-Eval、CMMLU、IFEval、FRAMES、GPQA Diamond、SimpleQA、C-SimpleQA、SWE-bench Verified、Aider-Polyglot、LiveCodeBench（2024-08 至 2025-01）、Codeforces、CNMO 2024、AIME 2024，以及 AlpacaEval 2.0 / Arena-Hard。
- 生成：所有模型最大生成长度 32,768 token；需要采样的基准用 temperature 0.6、top-p 0.95，每题生成 64 个回答估计 pass@1；v1 的 AIME 评测每题采样 16 个回答。
- 基线：DeepSeek-V3、Claude-3.5-Sonnet-1022、GPT-4o-0513、o1-mini、o1-1217。o1-1217 因中国大陆 API 访问困难，数字取自官方报告。
- 开放生成：AlpacaEval 2.0 与 Arena-Hard 用 GPT-4-Turbo-1106 做 pairwise judge；只把最终摘要送评，避免长度偏差。R1 在 Arena-Hard 上的平均摘要长度为 689 token，在 AlpacaEval 2.0 上为 2,218 字符。

### 4.2 v1 主结果：与 o1-1217 互有胜负

下表从 v1 Table 4 摘录 15 行，完整表共 21 个 benchmark 行；省略 Claude-3.5-Sonnet、GPT-4o、o1-mini 三列，并省略 6 行：MMLU-Redux、Codeforces（Percentile）、CNMO 2024、CLUEWSC、C-Eval、C-SimpleQA。数值按 v1 p.13 渲染页核对。

| Benchmark（指标） | DeepSeek-V3 | OpenAI o1-1217 | DeepSeek-R1 |
| --- | ---: | ---: | ---: |
| MMLU（Pass@1） | 88.5 | 91.8 | 90.8 |
| MMLU-Pro（EM） | 75.9 | — | 84.0 |
| DROP（3-shot F1） | 91.6 | 90.2 | 92.2 |
| IF-Eval（Prompt Strict） | 86.1 | — | 83.3 |
| GPQA Diamond（Pass@1） | 59.1 | 75.7 | 71.5 |
| SimpleQA（Correct） | 24.9 | 47.0 | 30.1 |
| FRAMES（Acc.） | 73.3 | — | 82.5 |
| AlpacaEval 2.0（LC-winrate） | 70.0 | — | 87.6 |
| Arena-Hard（GPT-4-1106） | 85.5 | — | 92.3 |
| LiveCodeBench（Pass@1-COT） | 36.2 | 63.4 | 65.9 |
| Codeforces（Rating） | 1134 | 2061 | 2029 |
| SWE Verified（Resolved） | 42.0 | 48.9 | 49.2 |
| Aider-Polyglot（Acc.） | 49.6 | 61.7 | 53.3 |
| AIME 2024（Pass@1） | 39.2 | 79.2 | 79.8 |
| MATH-500（Pass@1） | 90.2 | 96.4 | 97.3 |

几个读法：

- **推理与代码算法**：R1 在 AIME、MATH-500、LiveCodeBench、SWE Verified 上略高于或接近 o1-1217；Codeforces rating 2029 对 2061，略低，但百分位 96.3 对 96.6，差距很小。
- **知识与事实性**：R1 的 MMLU 90.8 低于 o1-1217 的 91.8，SimpleQA 30.1 远低于 47.0；作者把 SimpleQA 的差距归因于 R1 更少「知道」事实，而不是推理能力。
- **中文事实性**：R1 的 C-SimpleQA 63.7 低于 V3 的 68.0。作者解释是安全 RL 后模型更倾向于拒答；不做安全 RL 时可以超过 70%。这是一条重要的「安全对齐会牺牲事实性得分」的观察。
- **工程类代码**：Aider-Polyglot 53.3 低于 o1-1217 的 61.7；作者说相关 RL 数据还很少，下一版会改进。

### 4.3 v1 蒸馏模型

v1 Table 5 的 6 个蒸馏模型全部转写（省略 GPT-4o、Claude-3.5、o1-mini、QwQ-32B 四个基线行）：

| 模型 | AIME 2024 pass@1 | AIME cons@64 | MATH-500 | GPQA Diamond | LiveCodeBench | Codeforces rating |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R1-Distill-Qwen-1.5B | 28.9 | 52.7 | 83.9 | 33.8 | 16.9 | 954 |
| R1-Distill-Qwen-7B | 55.5 | 83.3 | 92.8 | 49.1 | 37.6 | 1189 |
| R1-Distill-Qwen-14B | 69.7 | 80.0 | 93.9 | 59.1 | 53.1 | 1481 |
| R1-Distill-Qwen-32B | 72.6 | 83.3 | 94.3 | 62.1 | 57.2 | 1691 |
| R1-Distill-Llama-8B | 50.4 | 80.0 | 89.1 | 49.0 | 39.6 | 1205 |
| R1-Distill-Llama-70B | 70.0 | 86.7 | 94.5 | 65.2 | 57.5 | 1633 |

作者的关键比较：

- 7B 蒸馏模型在多项上超过 GPT-4o-0513；14B 在全部指标上超过 QwQ-32B-Preview；32B/70B 在多数指标上超过 o1-mini。
- 1.5B 模型在 AIME 上 28.9、MATH-500 上 83.9，已经超过 GPT-4o 与 Claude-3.5-Sonnet 的数学成绩（v1 Table 5 中 GPT-4o 为 9.3/74.6，Claude 为 16.0/78.3）。

v1 Table 6 是蒸馏 vs 小模型 RL 的核心对照：

| 模型 | AIME pass@1 | AIME cons@64 | MATH-500 | GPQA Diamond | LiveCodeBench |
| --- | ---: | ---: | ---: | ---: | ---: |
| QwQ-32B-Preview | 50.0 | 60.0 | 90.6 | 54.5 | 41.9 |
| R1-Zero-Qwen-32B（直接 RL） | 47.0 | 60.0 | 91.6 | 55.0 | 40.2 |
| R1-Distill-Qwen-32B（蒸馏） | 72.6 | 83.3 | 94.3 | 62.1 | 57.2 |

R1-Zero-Qwen-32B 用数学、代码、STEM 数据训练了 10K 步以上，整体大致与 QwQ-32B-Preview 持平；但同样的 32B 基座，蒸馏 R1 后全面更高。作者由此得出两个结论：强模型的推理模式可以有效地迁移到小模型；小模型自己做大规模 RL 需要极大的算力，且未必能达到蒸馏的效果。

### 4.4 Nature 的逐阶段主表

Nature Table 2 给出 R1-Zero → Dev1 → Dev2 → Dev3 → R1 的全表（21 个 benchmark 行 × 5 个 checkpoint 列）；下表按 PDF p.4 渲染页全表转写，省略原文粗体。

| Benchmark（指标） | R1-Zero | R1 Dev1 | R1 Dev2 | R1 Dev3 | R1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| MMLU（EM） | 88.8 | 89.1 | 91.2 | 91.0 | 90.8 |
| MMLU-Redux（EM） | 85.6 | 90.0 | 93.0 | 93.1 | 92.9 |
| MMLU-Pro（EM） | 68.9 | 74.1 | 83.8 | 83.1 | 84.0 |
| DROP（3-shot F1） | 89.1 | 89.8 | 91.1 | 88.7 | 92.2 |
| IF-Eval（Prompt Strict） | 46.6 | 71.7 | 72.0 | 78.1 | 83.3 |
| GPQA Diamond（Pass@1） | 75.8 | 66.1 | 70.7 | 71.2 | 71.5 |
| SimpleQA（Correct） | 30.3 | 17.8 | 28.2 | 24.9 | 30.1 |
| FRAMES（Acc.） | 82.3 | 78.5 | 81.8 | 81.9 | 82.5 |
| AlpacaEval 2.0（LC-winrate） | 24.7 | 50.1 | 55.8 | 62.1 | 87.6 |
| Arena-Hard（GPT-4-1106） | 53.6 | 77.0 | 73.2 | 75.6 | 92.3 |
| LiveCodeBench（Pass@1-COT） | 50.0 | 57.5 | 63.5 | 64.6 | 65.9 |
| Codeforces（Percentile） | 80.4 | 84.5 | 90.5 | 92.1 | 96.3 |
| Codeforces（Rating） | 1,444 | 1,534 | 1,687 | 1,746 | 2,029 |
| SWE-bench Verified（Resolved） | 43.2 | 39.6 | 44.6 | 45.6 | 49.2 |
| Aider-Polyglot（Acc.） | 12.2 | 6.7 | 25.6 | 44.8 | 53.3 |
| AIME 2024（Pass@1） | 77.9 | 59.0 | 74.0 | 78.1 | 79.8 |
| MATH-500（Pass@1） | 95.9 | 94.2 | 95.9 | 95.4 | 97.3 |
| CNMO 2024（Pass@1） | 88.1 | 58.0 | 73.9 | 77.3 | 78.8 |
| CLUEWSC（EM） | 93.1 | 92.8 | 92.6 | 91.6 | 92.8 |
| C-Eval（EM） | 92.8 | 85.7 | 91.9 | 86.4 | 91.8 |
| C-SimpleQA（Correct） | 66.4 | 58.8 | 64.2 | 66.9 | 63.7 |

**R1-Zero → Dev1：冷启动换来可用性，牺牲部分推理。** AIME 从 77.9 掉到 59.0，CNMO 从 88.1 掉到 58.0，GPQA 从 75.8 掉到 66.1；但 IF-Eval 从 46.6 升到 71.7，Arena-Hard 从 53.6 升到 77.0，AlpacaEval 从 24.7 升到 50.1。冷启动数据让模型更会「像人一样写」，但也把它从纯 RL 探索出的推理路径上拉回来一部分。

**Dev1 → Dev2：推理 RL 把推理拉回来。** AIME 回到 74.0，CNMO 到 73.9，LiveCodeBench 到 63.5，Codeforces 到 1,687；但 IF-Eval 只从 71.7 到 72.0，Arena-Hard 从 77.0 降到 73.2。这一阶段主要优化推理，对通用指令跟随帮助有限。

**Dev2 → Dev3：拒绝采样 SFT 同时补推理和通用。** AIME 到 78.1，AlpacaEval 到 62.1，Aider 到 44.8，MMLU-Pro 到 83.1；但 DROP 从 91.1 降到 88.7，GPQA 只从 70.7 到 71.2。SFT 数据的覆盖面决定了这一阶段的收益结构。

**Dev3 → R1：最后一段 RL 主要提升通用与偏好类指标。** AlpacaEval 从 62.1 到 87.6（+25.5 个百分点），Arena-Hard 从 75.6 到 92.3（+16.7 个百分点）；AIME 只从 78.1 到 79.8，MATH 从 95.4 到 97.3，Codeforces 从 1,746 到 2,029。作者说代码和数学的边际提升较小，因为前几阶段已经做了大量推理 RL。

**R1 vs R1-Zero：不是全面超越。** R1 在 MMLU、MMLU-Redux、MMLU-Pro、DROP、IF-Eval、FRAMES、AlpacaEval、Arena-Hard、LiveCodeBench、Codeforces、SWE-bench Verified、Aider-Polyglot、AIME、MATH 上更高；在 GPQA（71.5 对 75.8）、SimpleQA（30.1 对 30.3）、CNMO（78.8 对 88.1）、C-SimpleQA（63.7 对 66.4）、CLUEWSC（92.8 对 93.1）、C-Eval（91.8 对 92.8）上更低。论文的「更好」是整体可用性，不是每个指标都更高。

### 4.5 Extended Data 的证据

- **Extended Data Fig 1a**：统计 10 个反思类词（wait、mistake、however、but、retry、error、verify、wrong、evaluate、check）在训练过程中的词频；整体随训练上升，说明反思行为在增多。词表由三位人类专家各自提出、再共识合并。
- **Extended Data Fig 1b**：单词 “wait” 的频率在 4,000–7,000 步间零星出现，8,000 步后明显上升；这对应正文所说的 aha moment。它是频率证据，不是因果证明。
- **Extended Data Fig 2**：GRPO 的示意图——同一 query 采样一组回答，奖励模型（学习型或规则型）给标量奖励，组内标准化得到优势，更新策略并约束 KL；没有 value network。
- **Extended Data Table 1**：AIME 数据的一个例子，说明输入是数学题、输出是数字，判分是规则匹配。

---

## 工程视角

### 训练系统真正贵在哪里

GRPO 省掉了 critic，但没有省掉 rollout。每个问题要采样一组回答（v1 的 AIME 评测是 16 个；Nature Methods 明确 RL 也按 16 个输出采样）。技术报告 v1 的评测设置是 pass@1 每题 64 个回答、生成上限 32,768 token；RL 训练的最大长度 v1 未单独说明。这意味着训练和评测的主要成本在生成与验证，而不是在梯度更新。规则奖励的吞吐决定了 RL 能跑多大：数学题要解析答案，代码题要编译运行测试，这两类验证器是整条流水线的关键基础设施。

### 为什么规则奖励是「便宜」也是「窄」的

规则奖励不需要训练奖励模型，也不会被策略钻空子；但它只覆盖「答案可判定」的任务。作者在 Discussion 里明确说，PRM 和 MCTS 都试过但没走通：PRM 难定义细粒度步骤、难标注、易 reward hacking；MCTS 的 token 搜索空间指数级大，价值模型又难训，容易卡在局部最优。这些失败经验比成功路径更能说明「为什么最终选规则奖励」。

### 数据工程

技术报告 v1 的 800k SFT 数据不是简单堆量：推理数据用拒绝采样只留正确答案，并过滤中英混杂、超长段落和代码块；非推理数据复用 V3 的 SFT 管线，并对简单问题不强行加 CoT。冷启动数据则强调「可读的格式 + 摘要收尾」。这些过滤规则直接决定了 R1 的输出风格。

### 两段 RL 的分工

第一段 RL 在冷启动模型上做推理优化，clip ratio $\epsilon=10$（Nature 原文如此）、温度 1，主要提升数学/代码/STEM；第二段 RL 在加入通用数据后做偏好对齐，温度 0.7、1,700 步，通用数据和偏好奖励只在最后 400 步加入。这个「先推理、后偏好」的顺序，是为了避免偏好奖励过早干扰推理探索，也避免长时间偏好优化导致 reward hacking。

### 奖励模型的工程细节

帮助性奖励模型用 66,000 对偏好数据，四次判断取平均、随机交换 A/B、只留分差大于 1 的对、控制长度可比；安全性模型用 106,000 条 pointwise 数据。帮助性只看摘要，无害性看整个回答。这些细节决定了通用 RL 的稳定性，也是「纯 RL 只适用于可验证任务」这一限制的补丁。

### 部署与复现

- 技术报告 v1 只说明开源模型权重，并提到 API；未说明训练代码、完整数据或 RL 基础设施是否公开。
- Nature 版补充：权重以 MIT 许可发布；拒绝采样与 RL prompt 的样本在 GitHub / Zenodo 发布；推理脚本在 DeepSeek-V3 仓库发布；训练用内部 HAI-LLM，推理用 vLLM。论文只说明权重、数据样本与推理脚本的发布位置，未说明训练代码与完整数据生成管线是否公开。
- 蒸馏模型只做 SFT，部署成本远低于 R1；这也是「小模型 + 强教师」比「小模型 + 大 RL」更现实的工程路线。
- 评测里 o1-1217 的数字来自官方报告而非本地复跑，比较时应保留这个口径差异。

---

## 局限与待确认

### 作者明确承认的局限

- **通用能力**：函数调用、多轮对话、复杂角色扮演、JSON 输出等不如 V3；作者计划用长 CoT 改造这些任务。
- **语言混杂**：主要优化中英文，其他语言可能用英文推理和回答；作者认为与 V3-Base 的语料分布有关。
- **提示敏感**：few-shot 会稳定降低性能，建议零样本直接描述问题并指定输出格式。
- **软件工程**：评测耗时影响 RL 效率，大规模 RL 尚未充分用于 SWE，因此 R1 相对 V3 提升不大。
- **结构化输出与工具使用**：R1 的结构化输出仍不如现有模型，也不能使用搜索引擎、计算器等工具；作者认为这是可以靠 RL 环境解决的，留给下一版。
- **token 效率 / overthinking**：R1 会按问题难度动态分配 token，但简单问题上仍会出现过度推理（Nature 版明确写了这一点，v1 Conclusion 没有展开）。
- **reward hacking**：纯 RL 依赖可靠奖励；写作等难以规则判分的任务，如果改用模型奖励，会更容易被策略钻空子。作者对这类任务只用人工监督数据，并且只做数百步 RL。
- **安全**：R1 的安全水平总体为中等，与 GPT-4o（2024-05-13）可比；配合风险控制系统可达到更高水平。

### 读者判断

- **「首个」是 v1 的作者主张**：v1 §1.1 称它是首个公开验证纯 RL 即可激励推理、不需要 SFT 的研究；Nature 摘要只说 Here we show…，没有重复这个优先级声明。这个主张没有在文内做系统文献对比，宜当作作者主张。
- **「与 o1-1217 可比」是总体判断**：v1 Table 4 显示知识、事实性、Aider 仍低于 o1-1217；「可比」不等于「全面持平」。
- **aha moment 是定性证据**：它说明模型出现过回头重做的行为，但不能单独证明 RL 是唯一原因，也没有跨种子/跨规模的统计。
- **「surpassing conventional supervised learning」是总体表述**：Nature Table 2 中 R1 在 GPQA、SimpleQA、CNMO、C-SimpleQA、CLUEWSC、C-Eval 上低于 R1-Zero；如果把这些看作「纯 RL 对照」，则不是逐项超越。
- **没有独立复现**：评测由作者团队完成；Nature 的同行评审不等于结果被独立复现。
- **Supplementary 未读**：Nature 的数据规模、完整评测协议、安全细节、训练成本等都在 Supplementary；本笔记只能覆盖 11 页正文 + Methods + Extended Data。v2 的 86 页全文也没有逐节重读。

---

## 原文自身的表述张力

1. **v1 §4.1 写「shown in Figure 6」，但对比实际在 Table 6。** 全文只有 Figure 1–3，没有 Figure 6；这是原文的交叉引用错误，不影响结论。
2. **v1 摘要说「comparable to OpenAI-o1-1217」，Table 4 是互有胜负。** R1 在 AIME、MATH、SWE、LiveCodeBench 上略高，在 MMLU、GPQA、SimpleQA、Codeforces rating、Aider 上更低；「comparable」可以成立，但不能读成全面超越。
3. **v1 说 7B 蒸馏模型「across the board」超过 GPT-4o，但 Table 5 的 GPQA 是 49.1 对 49.9。** 7B 在 AIME、MATH、LiveCodeBench、Codeforces 上大幅领先，GPQA 却略低；「across the board」是作者的总体说法，不是逐项严格成立。
4. **v1 说 R1-Zero-Qwen-32B 与 QwQ-32B-Preview 持平，但 Table 6 中 AIME 47.0 低于 50.0、LiveCodeBench 40.2 低于 41.9。** MATH 与 GPQA 略高；「持平」是综合判断，不是每项都持平。
5. **Nature 正文说最终 RL 让 AlpacaEval 2.0 提升 25%、Arena-Hard 提升 17%，与表格的百分点不一致。** Nature Table 2 中 Dev3 → R1 是 62.1 → 87.6（+25.5 个百分点，相对 +41.1%）和 75.6 → 92.3（+16.7 个百分点，相对 +22.1%）。25 和 17 更像四舍五入后的百分点，但正文写成了百分号。
6. **Nature Table 2 的粗体含义不完整。** 表注只说粗体表示统计显著（t 检验 `P < 0.01`），没有说比较对象是 R1-Zero、上一阶段还是其他基线；因此不能仅凭粗体判断「哪个阶段提升显著」。
7. **Nature 摘要的「surpassing its counterparts trained through conventional supervised learning」是总体判断。** 若把 R1-Zero 视为纯 RL 对照，R1 在 GPQA、SimpleQA、CNMO、C-SimpleQA、CLUEWSC、C-Eval 上更低；「surpassing」不能读成逐项超越。
8. **「without any supervised data」指后训练阶段不做 SFT。** 基座 V3-Base 本身是预训练模型，当然见过监督信号；这句话不能被读成「从零开始无监督」。

---

## 版本关系

同一工作目前有三个主要版本，数字不能混用：

| 版本 | 形态 | 页数 | 关键差异 |
| --- | --- | ---: | --- |
| arXiv v1（00045） | 技术报告，GitHub PDF | 22 | R1-Zero AIME 71.0；正文未给总步数，图中横轴约 8.5k；评测最大生成长度 32,768；未给 65k 长度扩展；无 Methods/补充材料 |
| arXiv v2（2026-01-04） | 扩写版 | 86 | R1-Zero AIME 77.9；训练 10,400 步、1.6 epoch；8.2k 步后最大长度 65,536；新增 Methods、附录、AIME 2025 等评测 |
| Nature 2025（00095） | 同行评审论文 | 11 | Table 2 与 v2 Table 3 的 21 行数值一致（仅千位分隔符不同）；正文更短，细节放 Methods/Supplementary |

几点说明：

- GitHub 当前的 `main/DeepSeek_R1.pdf` 仍是 22 页 v1（2026-11-29 核验，1,328,991 B），不是 v2；v2 只在 arXiv。
- 归档的 00045 PDF 是 v1 的 iOS 重导出副本，带读者高亮和绿色圈注；这些标记不是原文内容。逐页文本比对显示，除字体连字（ﬁ → fi）和提取顺序外，正文与 arXiv v1 一致；关键数字 15.6/71.0/86.7 相同。
- Nature 版与 v2 的 Table 3 对应行数值一致；最终 R1 的主表数字（AIME 79.8、MATH 97.3、Codeforces 2029、MMLU 90.8、GPQA 71.5 等）在 v1 与 Nature 中一致。
- 本笔记对 v1 的 22 页和 Nature 的 11 页负责；v2 的 86 页只做了版本级比对（页数、AIME 数字、训练步数、Table 3 与 Nature Table 2 的对应关系），没有逐节重读。

---

## 与本仓库其他条目的关系

- **DeepSeek-V3（00042）**：R1 的基座是 DeepSeek-V3-Base；V3 笔记里的 MoE、MLA、FP8 训练细节是理解 R1 成本的前提。见 [DeepSeek-V3 笔记](../2412.19437-v2-deepseek-v3/note.md)。
- **DeepSeekMath（00057）**：GRPO 的出处（Shao et al., 2024），本仓库尚未生成笔记；R1 的 RL 算法直接沿用这条线。
- **DeepSeek-V3.2（00133）**：后续支持 thinking / non-thinking 的 DeepSeek 模型；本笔记不把它与 R1 做数字横比，因为训练数据、评测协议和模型形态都不同。

---

## 一句话收尾

R1 的贡献不只是「一个更强的开源推理模型」，而是把「可验证奖励 + 纯 RL」变成一条可复制的后训练路线：先证明它能长出推理，再用冷启动和拒绝采样把它整理成产品，最后用蒸馏把推理模式压进小模型。它的边界也同样清楚——没有可靠验证器的领域，这套方法还没有答案。
