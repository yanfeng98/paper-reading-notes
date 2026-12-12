# DeepSeek-Coder：仓库级代码语料、FIM 与 1.3B–33B 代码模型

## 来源信息

| 项 | 内容 |
| --- | --- |
| 标题 | DeepSeek-Coder: When the Large Language Model Meets Programming - The Rise of Code Intelligence |
| 作者 | Daya Guo\*, Qihao Zhu\*, Dejian Yang, Zhenda Xie, Kai Dong, Wentao Zhang, Guanting Chen, Xiao Bi, Y. Wu, Y. K. Li, Fuli Luo, Yingfei Xiong, Wenfeng Liang（13 人；\* 为核心贡献者，原文只注 `ordered alphabetically by the name`） |
| 机构 | DeepSeek-AI；Qihao Zhu 兼署北京大学（Key Lab of HCST (PKU), MOE; SCS） |
| 仓库编号 | 00239 |
| 来源 | [arXiv:2401.14196v2](https://arxiv.org/abs/2401.14196v2)（2024-01-26；cs.SE; cs.CL; cs.LG；该版本使用 arXiv nonexclusive-distrib/1.0，非 CC） |
| 版本 | v2，23 页；README 编号列指向 arXiv，无本地归档 PDF |
| 阅读日期 | 2026-12-12 |

---

## 核心结论

一句话：**DeepSeek-Coder 用 2T token 从零训练 1.3B/6.7B/33B 三档 dense 代码模型，靠“仓库级数据构造 + 0.5 PSM FIM + 16K 上下文”把开源代码模型的 HumanEval/MBPP/DS-1000 分数推到当时开源最强；Instruct 33B 在多数代码任务上超过 GPT-3.5 Turbo。**

- **解决什么问题**：闭源代码模型强但不可用；开源模型多在文件级代码上训练，跨文件依赖和“看前后文补中间”的代码补全能力不足。
- **核心想法**：先把同一仓库的文件按 import 依赖拓扑排序、拼成一条样本，并按仓库而不是按文件去重；再用 PSM 模式的 FIM 以 0.5 比例训练，让模型学会看前缀和后缀补中间。
- **怎么做到**：87 种语言，清洗后 798 GB / 6.03 亿文件；DeepSeek LLM 架构 + RoPE + SwiGLU，33B 用 GQA；RoPE 线性缩放把理论上下文从 16K 推到 64K；Instruct 用 2B token 的 Alpaca 格式数据微调。
- **关键结果**：Base 33B 的 HumanEval 八语言均值 50.3、MBPP 66.0，高于 CodeLlama-34B 的 41.0/55.2；Instruct 33B 为 69.2/70.0，HumanEval 均值超过 GPT-3.5 的 64.9，MBPP 70.0 略低于 70.8；LeetCode 27.8（+CoT 28.9）超过 GPT-3.5 的 23.3，仍低于 GPT-4-Turbo 的 40.6。
- **定位**：一份“代码数据 + 训练目标 + 规模系列”的技术报告，重点在仓库级数据与 FIM 配方；不是新架构论文，也没有给出 GPU 数量或训练成本。

---

## 问题

### 开源与闭源的差距

代码智能的进展主要由大模型推动，但强的代码模型大多闭源：Codex、GPT-3.5、GPT-4 只能通过 API 使用，研究者和开发者无法检查、微调或在本地部署。开源一侧有 StarCoder（16B）、CodeLlama（7B/13B/34B）、CodeGeeX2（6B）等，但在 HumanEval、MBPP 这类基准上仍与闭源模型有明显差距。论文的出发点很直接：用一套公开可复现的数据与训练配方，把开源代码模型的水平推近闭源模型。

### 文件级预训练看不到跨文件依赖

此前代码模型主要在**单个文件**上做预训练。真实项目却不是这样：`main.py` 会 `import` 工具模块，C# 文件会 `using` 另一个命名空间，C/C++ 文件会 `include` 头文件。文件级样本丢掉了这些调用关系，模型在补全一个跨文件调用时，看不到被调用函数的定义，只能靠参数名或注释猜。仓库级预训练要解决的就是把“同一项目里相关的文件”放进同一个上下文。

### 只做 next-token prediction 不会补中间

代码补全工具常见的请求不是“从零写一段”，而是“这里挖掉一行，请结合上文和下文补回来”。标准的 next-token prediction（NTP）只训练从左到右生成，模型没有见过“先看后缀再写中间”的格式。Fill-in-the-Middle（FIM）把文档切成前缀、中间、后缀，重排成“前缀 + 后缀 + 中间”再训练，从目标上把这个能力做出来。此前 StarCoder 等工作已经用过 FIM；本文对 FIM 比例（0/50/100%）与 50% PSM/50% MSP 做了系统消融，但没有比较 PSM 与 SPM。

### 长上下文、数据质量与污染

仓库级样本比单文件长得多，16K 上下文是这项工作的前提。数据侧还要处理三件事：GitHub 上大量低质量/重复代码；同一仓库内文件互相复制导致的重复；以及 HumanEval、MBPP、GSM8K、MATH 这类测试集可能已经出现在公开仓库里。论文分别用规则过滤、仓库级近重复去重和 n-gram 去污染来处理。

### 本文的设定

- 模型：1.3B、6.7B、33B 三档，每档都有 Base 与 Instruct 版本；这三档都从零训练，不是从 LLaMA 继续训练；另有从 DeepSeek-LLM-7B 继续训练的 v1.5。
- 数据：87 种编程语言，2T token；配比是 87% 源代码、10% 英文代码相关文本（GitHub Markdown、StackExchange）、3% 中文通用文本。
- 训练：NTP + 0.5 PSM FIM；16K 上下文；33B 用 GQA；HAI-LLM 框架，A100/H800 集群。
- 评测：HumanEval（Python + 7 种语言）、MBPP、DS-1000、自建 LeetCode Contest、单行 FIM、CrossCodeEval、PAL 数学推理；另有一个从 DeepSeek-LLM-7B 继续预训练的 v1.5 版本。

---

## 核心想法

### 仓库级：把文件按依赖排成一条样本

直觉很朴素：如果模型在读到 `main.py` 的 `from utils import add` 之前，已经在同一段上下文里读过 `utils.py` 的 `def add`，它就有机会学会“这个符号来自哪里、参数是什么”。做法是先把同一仓库内的文件建成依赖图：若文件 A 依赖文件 B（A 里出现 `import B`、`using B`、`include B` 等），就连一条 B→A 的边；然后按拓扑顺序排列，让被依赖的文件排在前面。每个文件开头加一行路径注释，告诉模型“这是哪个文件”；每个连通子图排成一个序列，各自拼成一条训练样本。

这和文件级预训练的区别不只是“多放几个文件”。文件级样本的边界是文件，模型学不到跨文件引用；仓库级样本的边界是项目，模型在同一个 16K 窗口里同时看到定义与调用。去重也跟着改成**仓库级**：把整个仓库拼接后的代码当成一个样本做近重复去重，而不是逐文件去重。逐文件去重可能删掉仓库里的某些文件，把目录结构和依赖关系拆散；仓库级去重至少保留了“这个仓库整体是否重复”的判断。

代价也明显：依赖解析只做正则级的 import/using/include 匹配，不做类型解析或跨语言构建系统分析；动态导入、反射、生成代码都不在描述范围内。拓扑排序要两两检查文件对，单仓库是 $O(n^2)$（$n$ 为单仓库文件数），论文没有给仓库规模上限；有环时用“最小入度”而不是“零入度”破环，顺序只是近似合法。这些都是工程近似，不是精确的编译级依赖图。

### FIM：0.5 PSM 的折中

FIM 把一个文档切成三段 $f_{\mathrm{pre}}$、$f_{\mathrm{middle}}$、$f_{\mathrm{suf}}$，再用特殊 token 重排。PSM（Prefix-Suffix-Middle）把前缀放最前、后缀放中间、待补的中间段放最后；SPM（Suffix-Prefix-Middle）则把后缀放最前。模型在训练时看到“前缀 + 后缀 + 哨兵”，要生成的正是被挖走的中间段。这样同一个模型既能从左到右写代码，也能在已知上下文时补洞。

比例是关键。论文在 1.3B、Python 子集上比较了 0%、50%、100% FIM，以及 50% 的 MSP（Masked Span Prediction，T5 式的多 span 掩码）。结果是：100% FIM 的峰值最高，但常规代码补全最弱；0% FIM 则相反。50% PSM 处在两者之间，在 HumanFIM 与 MBPP 上高于 50% MSP，在 HumanEval 上两者接近并交叉。作者因此选 0.5 PSM：用一半样本保留自然顺序，另一半学补洞。这不是“FIM 越多越好”，而是一个明确的 trade-off。

与 SPM 的区别在于后缀的位置：PSM 更接近“先读前缀、再读后缀、最后写中间”的补全请求，SPM 则把后缀提前。论文只在消融里比较了 50% PSM 与 50% MSP，没有给出 PSM/SPM 的全比例扫描；所以“PSM 更好”这个结论的范围是 1.3B、Python、单行 FIM，不能直接外推到所有语言和所有模型规模。

### 一个走通的例子（示意）

假设仓库里有两个文件：`utils.py` 定义 `def add(a, b): return a + b`，`main.py` 写 `from utils import add` 并调用 `add(1, 2)`。依赖图只有一条边 `utils.py → main.py`，拓扑排序得到 `utils.py, main.py`。拼样本时变成：

```text
# path: utils.py
def add(a, b):
    return a + b
# path: main.py
from utils import add
result = add(1, 2)
```

如果对 `main.py` 在调用行内部切分，前缀是 `# path: main.py`、`from utils import add` 和 `result = `，中间是 `add(1, 2)`，后缀是换行；PSM 训练序列把后缀放在洞后、中间放到最后。模型要利用前面已经出现的 `add` 定义和 import 行，才能补出正确的调用。这个例子是本笔记为解释机制构造的，不是论文里的实际样本。

### 代价

- **数据侧**：仓库级依赖解析和近重复去重要比文件级贵；正则依赖会漏，仓库太大时 $O(n^2)$ 的配对检查也不便宜。
- **目标侧**：FIM 重排破坏了自然顺序，50% 已经是折中；100% FIM 的补全能力明显下降。
- **上下文侧**：仓库级样本更长，16K 是训练长度；论文说理论上能到 64K，但可靠范围仍是 16K。
- **模型侧**：三档都是 dense 模型，33B 的推理成本不低；论文没有用 MoE，也没有给出推理吞吐。

---

## 方法

### 符号表

| 符号 | 含义 | 取值/维度 |
| --- | --- | --- |
| $f_{\mathrm{pre}}, f_{\mathrm{middle}}, f_{\mathrm{suf}}$ | 一个代码文件按 FIM 切出的前缀、中间、后缀 | 原文 §3.1.2；三段按切点划分 |
| $p_{\mathrm{FIM}}$ | FIM 应用比例 | 0.5；消融取 0、0.5、1.0；原文未给形式化定义，按上下文理解为对文档应用 FIM 的比例 |
| $n$ | 单仓库的文件数 | 由仓库规模决定；Algorithm 1 的配对检查是 $O(n^2)$ |
| $\eta_k$ | 第 $k$ 阶段的学习率 | $k=1,2,3$；$\eta_3=0.1\eta_1$ |
| $L_{\mathrm{ctx}}$ | 训练/可靠上下文长度 | 16K；论文称理论上限 64K |
| $d$ | hidden size | 2048 / 4096 / 7168 |
| $n_{\mathrm{layer}}$ | hidden layers | 24 / 32 / 62 |
| $n_h$ | attention heads | 16 / 32 / 56 |
| $g$ | GQA group size | 8（仅 33B） |
| $V$ | BPE 词表大小 | 32,000 |
| $B$ | batch size | 1024 / 2304 / 3840 |
| $\mathrm{lr}_{\max}$ | 最大学习率 | 5.3e-4 / 4.2e-4 / 3.5e-4 |

### 前置知识：读懂本节所需的背景

- **FIM（Fill-in-the-Middle）**：把文档切成前缀、中间、后缀，重排后训练模型生成中间段；PSM 的顺序是 prefix→suffix→middle，SPM 是 suffix→prefix→middle；哨兵 token 标出边界。FIM 本身来自 Bavarian 等与 StarCoder，本文的贡献是比例/模式的消融，不是提出 FIM。
- **仓库级预训练**：把同一仓库的多个文件按依赖顺序拼进一个样本，而不是一文件一样本；文件之间用路径注释分隔。这样模型在同一个注意力窗口里能看到跨文件引用。本文声称这是首次在预训练阶段引入仓库级数据构造（§1）。
- **RoPE 线性缩放**：把位置索引除以缩放因子（本文因子 4），并把基频从 10,000 改成 100,000，用来把上下文外推到更长；线性缩放沿用 Chen 等的位置插值与 kaiokendev 的实践，基频 10000→100000 是另一项设置，本文只报告设置与效果。
- **GQA（Grouped-Query Attention）**：把 query head 分组，每组共享一个 KV head，减少 KV cache 与注意力计算；本文只在 33B 上用 group size 8。
- **MultiPL-E**：把 Python 的 HumanEval 题目翻译成其他语言，用于八语言平均；论文用 C++、Java、PHP、TypeScript、C#、Bash、JavaScript 七种附加语言。
- **DS-1000 / CrossCodeEval / PAL**：DS-1000 是 1,000 道数据科学题、覆盖 7 个库的补全基准；CrossCodeEval 是跨文件补全基准，指标为 exact match（EM）与 edit similarity（ES）；PAL 让模型用代码分步解数学题，本文用它评 7 个数学基准。
- **两个单行 FIM 基准**：HumanEval-FIM（Fried et al.）是消融用的 Python 单行补洞基准；Table 6 的 Single-Line Infilling（Allal et al.）覆盖 Python/Java/JavaScript，两者不是同一个基准。
- **pass@1 / EM / ES**：pass@1 是生成一次即通过测试的比例；EM 是补全行与参考答案完全一致的比例；ES 是编辑相似度。

### 数据流

1. **抓取与规则过滤**：收集 2023 年 2 月前创建的公开 GitHub 仓库，只保留 87 种语言；沿用 StarCoder 式规则（平均行长 >100 字符、最大行长 >1000 字符、字母字符 <25%、HTML 可见文本 <20% 或 <100 字符、JSON/YAML 不在 50–5000 字符等会被过滤），过滤后只剩原始数据量的 32.8%。
2. **依赖解析与排序**：用正则提取文件间的 import/using/include 关系，建图后按拓扑顺序排列；每个文件开头加路径注释；每个连通子图各自拼成一条样本。对应原文 Algorithm 1。
3. **仓库级去重**：把整个仓库拼接后的代码当成一个样本做近重复去重，而不是逐文件去重，以保留仓库结构。
4. **质量筛选**：在规则过滤之外，再用编译器、质量模型和启发式规则剔除语法错误、可读性差、模块化差的代码；原文没有给质量模型的训练细节。
5. **去污染**：论文列出的去污染来源是 HumanEval、MBPP、GSM8K、MATH 四项（DS-1000 未在列表中）；≥10-gram 用 10-gram 完全相同即剔除，3–9 gram 用精确匹配剔除。
6. **配比**：87% 源代码 + 10% 英文代码相关文本 + 3% 中文通用文本。清洗后的代码语料见表 1：797.92 GB、603,173 千文件（约 6.03 亿）；Python 120.68 GB（15.12%）、Java 148.66 GB（18.63%）、C++ 90.87 GB（11.39%）。

### 依赖排序（原文 Algorithm 1）

Algorithm 1 的输入是同一项目内的文件列表，输出是若干条已排序的文件序列。过程分三步：

1. 为每个文件建邻接表和入度；对每一对文件 $(A,B)$，若 $A$ 依赖 $B$，就在图中加边 $B\rightarrow A$，并把 $A$ 的入度加一。这样“被依赖的文件”入度更小，会先被取出。
2. 把图拆成不连通子图，分别排序。
3. 在每个子图里，反复选择**入度最小**（不要求为零）的文件加入结果，并把它的所有后继入度减一；直到所有节点都被取出。选最小入度而不是零入度，是为了在存在环时仍能前进；这不是严格的拓扑排序，而是一个近似。

排序完成后，每个子图的文件按顺序拼接成一条训练样本；文件开头的路径注释保留在训练数据里。论文只考虑“调用关系”，用正则匹配 import/using/include 一类写法；没有说明如何处理类型、宏、构建系统或动态导入。

### 预训练目标：NTP + FIM

第一个目标仍是 next-token prediction：把多个文件拼成固定长度，预测下一个 token。第二个目标是 FIM：对文档级样本按 PSM 重排，训练模型生成中间段。原文给出的构造是（原文 §3.1.2，未编号）：

```text
<｜fim_start｜>f_pre<｜fim_hole｜>f_suf<｜fim_end｜>f_middle<|eos_token|>
```

逐项读法：`<｜fim_start｜>` 标记前缀开始，`<｜fim_hole｜>` 标记“洞”的位置，`<｜fim_end｜>` 标记后缀结束，`<|eos_token|>` 表示整条样本结束；模型要生成的是最后的 $f_{\mathrm{middle}}$。原文说为这个任务引入了三个哨兵 token；是否扩词表未明说。FIM 在 packing 之前、文档级别应用，比例为 0.5，模式为 PSM。

消融设置（§3.1.2、Figure 3）：模型用 DeepSeek-Coder-Base 1.3B，数据用训练集中的 Python 子集，评测用 HumanEval-FIM（单行 FIM，随机遮住 HumanEval 解法中的一行）。比较 0% FIM、50% FIM、100% FIM 和 50% MSP。结果是 100% FIM 的峰值最高、但常规代码补全最弱；50% PSM 在 HumanFIM 与 MBPP 上高于 50% MSP，在 HumanEval 上两者接近并交叉。最终选 0.5 PSM，兼顾 FIM 与常规补全。

![Figure 3：FIM 比例与模式的消融曲线](assets/fig3.png)

图 3（原文 Figure 3，p.7）：1.3B、Python 子集上的 FIM 消融；绿/红/蓝/青分别为 fim_0、fim_0.5、fim_1.0、msp_0.5。100% FIM 的峰值最高，但训练末期被 50% PSM 反超；它在 HumanEval/MBPP 上最低。50% PSM 在 HumanFIM 与 MBPP 上高于 50% MSP，在 HumanEval 上两者接近并交叉。

### 架构与优化

模型是 decoder-only Transformer，沿用 DeepSeek LLM 的框架：RoPE、SwiGLU（Pre-Norm/RMSNorm 见 00237，本文未复述）；注意力用 FlashAttention v2；33B 用 GQA（group size 8），1.3B 与 6.7B 用标准多头注意力。三档的具体配置是：

- **1.3B**：24 层，hidden 2048，16 个 attention head，intermediate 5504，batch 1024，最大学习率 5.3e-4。
- **6.7B**：32 层，hidden 4096，32 个 head，intermediate 11008，batch 2304，最大学习率 4.2e-4。
- **33B**：62 层，hidden 7168，56 个 head，intermediate 19200，GQA-8，batch 3840，最大学习率 3.5e-4。

优化器是 AdamW，$\beta_1=0.9$、$\beta_2=0.95$；batch size 与学习率按 DeepSeek LLM 的 scaling law 调整。学习率采用三阶段策略：2000 步 warm-up，每阶段结束后乘 $1/\sqrt{10}$，最后阶段的学习率是初始值的 10%。原文 §3.4 只给了文字描述，没有编号公式；用 $\eta_k$ 表示第 $k$ 阶段的学习率，写成相邻阶段的递推式是：

```math
\eta_k=\eta_{k-1}\cdot\frac{1}{\sqrt{10}},\qquad k=2,3
```

逐项读法：三个阶段、两次衰减，$(\sqrt{1/10})^2=1/10$，所以 $\eta_3=0.1\eta_1$，与原文“final learning rate is 10% of the initial rate”一致。这个一致性是本笔记按原文数字复算的，原文没有把两句话连起来解释。

训练框架是 High-Flyer 的 HAI-LLM，使用 tensor parallelism、ZeRO data parallelism 和 PipeDream pipeline parallelism；集群是 NVIDIA A100 与 H800，每节点 8 卡，A100 用 NVLink bridge，H800 用 NVLink/NVSwitch，节点间 InfiniBand。论文没有给节点数、GPU 总数、GPU 小时或成本。

### 长上下文

为了处理仓库级代码，论文把 RoPE 的线性缩放因子从 1 调到 4，基频从 10,000 调到 100,000；在此基础上用 batch 512、序列长度 16K 再训练 1000 步，学习率保持最终预训练阶段的值。作者称这些改动让模型**理论上**能处理 64K token，但经验上最可靠的输出仍集中在 16K 以内。

这里的 64K 是论文的表述；按“16K 训练长度 × 缩放因子 4”可以反推出 64K（本笔记的算术解释，原文没有写出乘法）。实际评测与推荐使用仍以 16K 为准；论文把更长上下文的适配留作未来工作。

### 指令微调

Instruct 版本在 Base 上用高质量、helpful/impartial 的人工指令做监督微调，数据组织成 Alpaca 格式；每个对话轮次用 `<|EOT|>` 分隔。训练用 cosine schedule、100 步 warm-up、初始学习率 1e-5、batch 4M token，总共 2B token。Figure 4 展示了一个多轮例子：先让模型用 pygame 写贪吃蛇，再要求加左上角计分，模型能改出 `score` 变量与 `display_score` 函数。正文这里写的是“Instruct 34B”，但图注和全文其他位置都是 33B；按 33B 理解，34B 是笔误。

### 从通用 LLM 继续预训练：v1.5

DeepSeek-Coder-v1.5 7B 不是从零训练，而是从 DeepSeek-LLM-7B Base 继续预训练 2T token，得到 6.9B 的模型。数据配比见表 9：70% 源代码、10% Markdown/StackExchange、7% 代码相关自然语言、7% 数学相关自然语言、6% 中英双语自然语言。与 DeepSeek-Coder 不同，v1.5 只用 next-token prediction，上下文 4K，不用 FIM。它的目的是补自然语言理解与数学推理；代码侧相对 6.7B 略降（详见主要结果），作者仍称其保持代码能力。由于只用 NTP、上下文 4K，v1.5 的定位是通用/数学底座，不是 FIM 或长上下文补全模型。

---

## 主要结果

以下数字取自 Table 3–10；除注明外均为原文数值，本笔记没有复跑实验；百分比差值是本笔记按原始分数算的百分点。

### 1. Base：33B 是当时开源最强，6.7B 超过 34B

Table 3 的 HumanEval 是八语言平均（Python + C++/Java/PHP/TS/C#/Bash/JS），MBPP 是 Python 500 题、few-shot。Base 33B 的 HumanEval 均值 50.3、MBPP 66.0，分别比 CodeLlama-Base 34B 的 41.0/55.2 高 9.3 和 10.8 个百分点（原文写 9% 和 11%）。6.7B 的 44.7/60.6 也已经超过 CodeLlama-34B；1.3B 为 28.3/46.2。DS-1000 上 33B 为 40.2，CodeLlama-34B 为 34.3；其中 Pandas 只有 25.8，是最弱的一库。另一个闭源基线 code-cushman-001（12B，Codex 系）没有 Avg/MBPP，JS 也没有值；Base 33B 在其余七个语言列上都高于它（如 Python 56.1 vs 33.5、C++ 58.4 vs 31.9），这是摘要说超过 Codex 的依据。

![Figure 1：HumanEval 八语言雷达图与 LeetCode Contest Pass@1](assets/fig1.png)

图 1（原文 Figure 1，p.1）：左侧雷达图为 HumanEval 八语言结果，图中 DeepSeek-Coder-7B 的数值对应正文 6.7B；右侧 LeetCode 柱状图中 DeepSeek 两根柱是 +CoT 的 21.1/28.9，三个开源基线柱（WizardCoder/CodeLlama/Phind）是未加 CoT 的分数，GPT-4-Turbo 虚线取 +CoT 41.8，因此这张图不是同口径对比。

| 模型 | 规模 | HumanEval Python | HumanEval 八语言均值 | MBPP |
| --- | ---: | ---: | ---: | ---: |
| CodeLlama-Base | 34B | 48.2 | 41.0 | 55.2 |
| DeepSeek-Coder-Base | 6.7B | 49.4 | 44.7 | 60.6 |
| DeepSeek-Coder-Base | 33B | 56.1 | 50.3 | 66.0 |
| GPT-3.5-Turbo | - | 76.2 | 64.9 | 70.8 |
| GPT-4 | - | 84.1 | 76.5 | 80.0 |
| DeepSeek-Coder-Instruct | 6.7B | 78.6 | 66.1 | 65.4 |
| DeepSeek-Coder-Instruct | 33B | 79.3 | 69.2 | 70.0 |

原文 Table 3 共 14 个数据行、12 列；本表只摘 7 行、保留 5 列（省略 C++/Java/PHP/TS/C#/Bash/JS 七列），省略的 7 行为 code-cushman-001、CodeGeeX2、StarCoderBase、CodeLlama-7B、CodeLlama-13B、DeepSeek-Coder-Base 1.3B、DeepSeek-Coder-Instruct 1.3B。HumanEval 是 zero-shot、MBPP 是 few-shot，两者都用 greedy；基线由作者用同一脚本和环境重跑。Table 3 的 GPT-4 与 Table 5 的 GPT-4-Turbo 不是同一端点，原文没有给快照/日期。

### 2. Instruct：多数代码任务超过 GPT-3.5，但仍低于 GPT-4

Instruct 33B 的 HumanEval 八语言均值 69.2、MBPP 70.0；GPT-3.5-Turbo 为 64.9/70.8。逐语言看，八种语言里 7 种高于 GPT-3.5（Python 79.3 vs 76.2），TypeScript 67.9 低于 69.1；MBPP 70.0 也低 0.8。所以“超过 GPT-3.5”在 HumanEval 八语言均值上成立，在 MBPP 上不成立。Instruct 33B 只在这三项（HumanEval/MBPP/LeetCode）上与 GPT-3.5 直接对比；DS-1000、FIM、CrossCodeEval、PAL 没有 Instruct 33B 结果（表中只有 Base），所以这里的“多数”是三项中的两项。

自建 LeetCode Contest（180 题，2023-07 至 2024-01，每题 100 个测试用例）上，Instruct 33B 的 Overall Pass@1 为 27.8，加 CoT 提示后 28.9；GPT-3.5 为 23.3，GPT-4-Turbo 为 40.6（+CoT 41.8）。表内开源模型里只有 DeepSeek-Coder-Instruct 33B 超过 GPT-3.5。CoT 不是单调增益：GPT-3.5 的 Easy 从 46.7 降到 42.2，DeepSeek 1.3B 的 Hard 从 4.5 降到 2.3；6.7B/33B 的 Overall 有提升，1.3B 与 GPT-3.5 的 Overall 持平，原文的推荐主要针对复杂题。

### 3. FIM、跨文件与数学：三组结果都支持对应能力

单行 FIM 基准（Python/Java/JavaScript，line exact match）上，Table 6 的 Mean 为 33B 81.2、7B 80.7、1B 70.4（表内 Size 写 1B/7B，正文为 1.3B/6.7B）；StarCoder 69.7、CodeLlama-13B 75.5。需要注意，表内 Mean 与三列简单平均并不一致（例如 33B 的 65.4/86.6/82.5 简单平均是 78.2，表内写 81.2），所以这里只把它当作原文报告值，不把它解释成“三语言平均”。

CrossCodeEval（7B 档，Python/Java/TS/C#，最大序列 2048、最大输出 50 token、BM25 检索的 512 token 跨文件上下文）上，DeepSeek-Coder-Base 6.7B 的 EM 在四种语言上都高于 CodeLlama-7B；ES 在 Java 上为 61.77，低于 CodeLlama-7B 的 62.64 和 StarCoder 的 62.57，所以原文“consistently outperforms”不能理解为两项指标全胜。加检索后整体提升；在 +Retrieval 设置下，去掉仓库级预训练（w/o Repo Pre-training）后 Java/TS/C# 的 EM/ES 都下降，Python 基本持平（w/o Repo 的 EM/ES 16.02/66.65 vs +Retrieval 的 16.14/66.51），这组消融支持“仓库级预训练对跨文件补全有用”。

PAL 数学推理（7 个基准，代码分步解题）上，Base 33B 平均 65.8，CodeLlama-34B 为 62.0；七个基准都更高（GSM8K 60.7 vs 58.2、MATH 29.1 vs 21.2、GSM-Hard 54.1 vs 51.8、SVAMP 71.6 vs 70.3、TabMWP 75.3 vs 69.8、ASDiv 76.7 vs 70.7、MAWPS 93.3 vs 91.8）。这里 Table 8 的 Avg 是七项简单平均（65.8 可复算），与 Table 4 的按库题数加权口径不同。

### 4. v1.5：代码略降，数学与自然语言大涨

从 DeepSeek-LLM-7B 继续训练 2T token 后，v1.5 的 HumanEval 八语言均值从 44.7 降到 43.2，MBPP 从 60.6 降到 60.4；数学与自然语言则明显上升：GSM8K 43.2→62.4、MATH 19.2→24.7、MMLU 36.6→49.1、BBH 44.3→55.2、HellaSwag 53.8→69.9、WinoGrande 57.1→63.8、ARC-C 32.5→47.2。Instruct-v1.5 也是同样的方向：HumanEval 66.1→64.1、MBPP 65.4→64.6，GSM8K 62.8→72.6、MATH 28.6→34.1、MMLU 37.2→49.5、HellaSwag 55.0→72.2。

这组结果的含义是：代码专模型可以靠“通用底座 + 代码继续训练”补回自然语言与数学，但补回的过程会牺牲一点代码分数。论文结论认为，最好的代码模型应建立在强通用模型上；这是一条有数据支持的趋势判断，不是控制实验证明的因果关系。

---

## 边界与局限

**作者承认的**

- LeetCode 可能存在数据污染：作者收集的是 2023-07 至 2024-01 的新题，但仍观察到 GPT-4-Turbo 与 DeepSeek-Coder 在 7/8 月比赛中分数偏高，提醒后续使用者注意。
- 长上下文：理论 64K，但作者明确说最可靠的范围仍是 16K。
- FIM 的 trade-off：100% FIM 的峰值最好，却让常规代码生成（HumanEval/MBPP）最弱；0.5 是折中。

**读者判断的**

- 没有 GPU 数量、GPU 小时、训练成本或推理吞吐；无法判断 2T token 的训练代价，也无法把“33B 超过 34B”换算成算力效率。
- 数据侧只写“公开 GitHub 仓库”，没有说明是否按许可证过滤、是否处理 opt-out/删除请求；不能把“permissive license”这句话推广成“训练数据都许可宽松”。模型权重许可原文也没有点名具体协议；代码仓库是 MIT，但模型权重许可本次未能核验（Hugging Face 不可达），不要把两者混为一谈。
- 评测主要是 pass@1、greedy；论文没有说明重复运行次数或方差，表中数字也没有置信区间。CoT 与 Instruct 结果也没有提示敏感性分析。
- FIM 消融只在 1.3B、Python 子集、单行 FIM 上做；33B 是否同样适合 0.5 PSM、其他语言是否同样受益，没有消融。
- 仓库级证据主要是 CrossCodeEval 7B 的跨文件补全；没有仓库级生成、修复或 agent 任务，也没有 33B 的跨文件结果。因此“仓库级预训练有用”目前是补全任务上的证据。
- Table 6 的 Mean 与逐语言值不一致（SantaCoder、CodeLlama-7B、DeepSeek-7B/33B 都对不上），依赖该列得出的“最小模型超过更大模型”结论要谨慎；即使按表内 Mean，1B 的 70.4 也低于 CodeLlama-13B 的 75.5，高于 SantaCoder 的 69.0、StarCoder 与 CodeLlama-7B 的 69.7。Table 4 的 Avg 不是七列简单平均（40.2 vs 41.7，后者为本笔记复算）；按 DS-1000 七库题数加权可复现 40.2（权重取自 DS-1000，本文没有复述）。
- §5 写 v1.5 继续训练 2 trillion token，结论写 2 billion token，相差 1000 倍；无法从原文判断哪个是笔误。本笔记按 §5 的 2T 叙述。
- §4.3 的“DeepSeek-Coder consistently outperforms other models in cross-file completion” 在 ES Java 上有反例（6.7B 的 61.77 < 62.64/62.57）；+Retrieval 的 Java/C# ES 也不是全胜。引言说 Base 33B “across all benchmarks” 都最好，但 33B 没有 CrossCodeEval 结果（该项只测 6.7B），所以这个“所有基准”把未测的基准也算进去了。

---

## 与其他工作的关系

- **DeepSeek LLM（00237）**：本文沿用它的架构、scaling law 与训练框架；v1.5 直接从 DeepSeek-LLM-7B Base 继续训练。两篇是同一机构的基础模型与代码专模型关系。
- **DeepSeekMoE（00238）**：MoE 是另一条线；DeepSeek-Coder 三档都是 dense 模型，没有用 MoE。不要把 Coder 的 33B 与 MoE 的专家结构混在一起。
- **DeepSeek-Coder-V2（00242）**：同系列的后续条目（本仓库尚未生成笔记）；本文不涉及后续版本的架构或数据变化。
- **DeepSeekMath（00057）**：DeepSeekMath-Base 7B 以 DeepSeek-Coder-Base-v1.5 7B 为初始化；本文的 PAL 数学评测是那条线的早期信号，但本文没有做数学专训练。
- **StarCoder / CodeLlama / SantaCoder**：本文的过滤规则、FIM 训练与单行补全基准都直接对照它们；Coder 的差异主要在仓库级数据、0.5 PSM 的系统消融与 16K 上下文。
