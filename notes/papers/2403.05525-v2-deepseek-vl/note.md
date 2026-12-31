# DeepSeek-VL：面向真实世界的视觉-语言理解

## 来源信息

| 项 | 内容 |
| --- | --- |
| 标题 | DeepSeek-VL: Towards Real-World Vision-Language Understanding |
| 作者 | Haoyu Lu∗†, Wen Liu∗, Bo Zhang∗‡, Bingxuan Wang†, Kai Dong, Bo Liu†, Jingxiang Sun†, Tongzheng Ren†, Zhuoshu Li, Hao Yang†, Yaofeng Sun, Chengqi Deng, Hanwei Xu, Zhenda Xie, Chong Ruan（15 人；∗ Equal contribution，† 在 DeepSeek-AI 实习期间完成，‡ Project lead；PDF 未标通讯作者，只列 `{neal, liuwen, bo}@deepseek.com`） |
| 机构 | DeepSeek-AI |
| 仓库编号 | 00240 |
| 来源 | [arXiv:2403.05525v2](https://arxiv.org/abs/2403.05525v2)（2024-03-08 提交 v1，2024-03-11 更新 v2；cs.AI；arXiv nonexclusive-distrib/1.0，不是 CC） |
| 版本 | v2，33 页；README 编号列直接指向 arXiv abs，无本地归档 PDF |
| 项目仓库 | [deepseek-ai/DeepSeek-VL](https://github.com/deepseek-ai/DeepSeek-VL)（代码 MIT；README 标注模型权重为 Model Agreement；2026-12-31 查询到默认分支 HEAD `681bffb`、创建于 2024-03-07；本次 Hugging Face 不可达，权重许可未核） |
| 阅读日期 | 2026-12-31 |

---

## 核心结论

一句话：**DeepSeek-VL 组合 SigLIP-L 的语义特征与 SAM-B 的高分辨率细节特征，把 1024×1024 图像压成 576 个视觉 token，再用“适配器预热 → 语言优先的联合预训练 → SFT”三阶段训练，在真实场景数据与多项视觉-语言基准上取得同级开源领先，同时把语言能力的损失控制在较小范围。**

- **解决什么问题**：2024 年初的开源 LMM 多在 SFT 上堆算力、直接用学术数据集拼 SFT、视觉编码器分辨率低，而且直接做多模态训练时 LLM 语言能力会明显退化。
- **核心想法**：视觉侧要同时有高层语义与低层细节，并把高分辨率塞进固定 token 预算；训练侧从一个训练好的语言模型出发，保留 70% 文本数据并逐步加入多模态，尽量避免灾难性遗忘；SFT 数据按真实用户场景整理出的用例分类法构造。
- **怎么做到**：混合视觉编码器把图像编码为 576 个视觉 token（拼接后 2048 维），经两层混合 MLP 适配器进入 DeepSeek-LLM-1B/7B 基座（对应 VL 型号为 1.3B/7B）；阶段 2 冻结视觉编码器、联合训练 LLM 与适配器；阶段 3 解冻 SigLIP-L，SAM-B 仍冻结。
- **关键结果**：DeepSeek-VL-7B 的 MMB/MMC 为 73.2/72.8，为表内所有开源模型最高；SEED 70.4 高于表内同规模开源模型，但低于 LLaVA-Next 13B 的 71.9；OCRBench 456 与 POPE 88.1 为表内开源最高。并非全项领先：MMMU 36.6 低于 Yi-VL 的 37.8，MMVet 41.5 低于 CogVLM 的 54.5。语言侧 MMLU 52.4 高于 DeepSeek-LLM-7B Chat 的 49.4，GSM8K 55.0 低于 63.0。
- **定位**：一份“数据 + 混合视觉编码器 + 训练配方”的开源多模态技术报告；只做视觉理解、不生成图像，适合作为中等规模 VLM 的基线。

---

## 问题

### 开源 LMM 与闭源模型的差距

论文 §1 把差距归到四件事上：

1. **预训练不足**：不少开源模型把算力主要花在指令微调上，而通用智能需要广泛的视觉-语言预训练与世界知识。
2. **SFT 数据不等于真实体验**：把各种学术数据集直接拼成 SFT 往往能提高 benchmark 分数，却不一定改善真实世界的使用体验。
3. **视觉编码器分辨率低**：多数方法直接接一个文本对齐的视觉 Transformer，输入通常在 336×336 或 448×448；OCR、密集文字和细小物体需要更高的分辨率。
4. **语言能力退化**：模型在长时间多模态训练后会损失原有语言能力，前沿开源工作很少专门处理这个取舍。

### 高分辨率与 token 预算的矛盾

文本对齐的 CLIP 类编码器（包括 SigLIP）擅长语义，但有两个短板：它们会把视觉上明显不同的图像编码得很相似（论文引用的 “CLIP-blind pairs”），而且输入分辨率低（224/336/384/512），难以保留 OCR 与视觉定位所需的低层细节。直接把输入换成 1024 分辨率会带来大量视觉 token，推高训练与推理成本。DeepSeek-VL 的目标是让 1024×1024 输入只产生 **576 个视觉 token**；这个数字在多数推理预算里可控，也支持图文交错与多轮对话。

### 语言能力退化的矛盾

论文先做了一个 1B 规模的直接多模态训练实验：多模态指标在涨，语言指标却严重下滑（§3.2.2，Figure 4）。作者给出两个可能原因：多模态语料过于简单、分布与语言语料差距大；两种模态之间存在竞争，连续训练导致 LLM 的灾难性遗忘。于是问题从“怎么再加一个视觉模态”变成“怎么在加视觉模态的同时不把语言能力丢掉”。

### 小模型训练不稳定

在 1.3B 上做阶段 2 时，生成式指标剧烈波动，难以据此选模型。论文引用 Schaeffer et al. (2024) 指出测量方式本身可能制造跳变，并归因为两点：1B 模型容量有限；预训练数据里没有 SFT 数据，模型即使知道答案也未必能按要求格式输出。因此训练监控改为多选题困惑度（Multi-choice PPL）：把题图与各选项一起输入，比较各选项的 PPL 来选答案；同时在阶段 2 混入极小比例的 SFT 数据。

### 本文的设定

- **模型**：DeepSeek-VL-1.3B（基于 DeepSeek-LLM-1B，约 500B 文本 token 训练）与 DeepSeek-VL-7B（基于 DeepSeek-LLM-7B，约 2T 文本 token 训练）；两者都从 DeepSeek 预训练 LLM 的中间 checkpoint 继续预训练。
- **数据**：阶段 2 约 70% 纯文本 + 30% 多模态（Table 1）；阶段 3 在 Table 2 的混合数据上做 SFT，其中纯文本 SFT 占 47.9%。
- **训练**：三阶段（适配器预热、联合预训练、SFT）；视觉编码器在阶段 1、2 冻结，阶段 3 只解冻 SigLIP-L；每步只对语言 token 计算 next-token prediction loss。
- **范围**：只做视觉理解，不做图像生成；公开 1.3B 与 7B 的 base/chat 模型。

---

## 核心想法

### 混合视觉编码器：语义和细节各走一路

一个 1024×1024 的图像如果直接切成 patch，会得到数千个视觉 token；全文只允许 576 个。DeepSeek-VL 的做法是把“看语义”和“看细节”分开：

- **SigLIP-L（384×384 输入）** 提供文本对齐的全局语义，输出 576×1024 的特征；
- **SAM-B（ViTDet 图像编码器，1024×1024 输入）** 提供纯视觉自监督学到的低层空间细节，输出 64×64×256 的特征图；
- SAM 特征先插值到 96×96，再用两层 stride-2 卷积降到 24×24×1024，展平后正好也是 576×1024；
- 两路在特征维拼接成 576×2048，经过 GeLU 与嵌入层进入 LLM。

这样既保留了 SigLIP 的语义对齐，又补上了 CLIP 类编码器缺失的低层细节，同时视觉 token 数不随分辨率增长。论文在 Figure 10 中用阶段 2 的训练损失比较了 CLIP、SigLIP、SigLIP+DINO、SigLIP+SAM，混合 SigLIP+SAM 的损失最低；Table 10 再比较了“序列拼接（Sequence Concatenation）vs 嵌入拼接（Embedding Concatenation）”和不同 MLP 适配器设计。

### 数据：先覆盖真实场景，再按用例做 SFT

预训练数据强调真实世界会遇到的输入：网页截图、PDF、OCR、图表、知识类文本。Table 1 中纯文本占 70.0%，其余 30% 分成图文交错（13.1%）、图像描述（11.1%）、表格与图表（2.1%）、文档 OCR（2.1%）、场景文字 OCR（1.2%）和网页代码（0.4%）。

SFT 数据除了 ShareGPT4V 等公开多模态数据，还包含一部分自建的、中英文混合的高质量指令数据（占 10.5%）。这部分数据不是把数据集随机拼起来，而是先从网上收集 GPT-4V 与 Gemini 的真实测试案例，归纳成 8 个主类别的用例分类法，再按分类法为每张测试图挑选代表性 prompt（Table 3）。同一套分类法也用于构造人工评测集。

### 语言优先：70% 文本 + 渐入多模态

Figure 4 是这一策略的直接证据。作者在 1B 模型上扫多模态:语言比例：当比例是 100%:0% 时，Pile-test 的 PPL 从约 2.16 一路上升到 2.24 以上，语言能力明显退化；多模态比例越高，多模态 benchmark 通常越好，而语言指标总体越差。最终模型选择“语言:多模态约 7:3”的配比（Table 1 中纯文本 70.0%）。在此之上还加了两个小技巧：

- **Modality grouping**：同一个 global step 内只放同一模态的数据，而不是在一个 batch 里混放两种模态；这样纯文本样本不用等最慢的多模态样本，原文报告训练效率提升 20%。
- **Modality warm-up**：一开始语言比例设为 1，再逐步降到目标比例（原文举例 0.7）；Figure 9 显示这样在早期避免语言能力骤降，最终语言与多模态两侧都不差于不做 warm-up。

![图 4：不同模态配比在阶段 2 的训练曲线](assets/figure4-modality-ratio.png)

*Figure 4（原文 p14）：多模态:语言比例的六面板消融（SeedBench、MMBench、MMBench_CN、MMLU、HellaSwag、Pile-test）。图中图例只给出 10%:90%、25%:75%、60%:40%、75%:25%、100%:0% 五档；正文决定采用“语言:多模态约 7:3”，与 Table 1 的 70.0% 文本一致（原文图注把方向写成 multimodal:language=70%:30%，与正文相反，且图例没有 70:30 档）。图片从 arXiv v2 的 p14 以 400 dpi 裁剪，保留全图与图内标签。*

### 三阶段：先把接口接上，再做联合预训练，最后对齐指令

- **阶段 1** 只训练视觉-语言适配器，冻结视觉编码器与 LLM，相当于先学会“把视觉特征翻译成 LLM 能读的 token”。作者发现继续扩大这一阶段的数据没有收益，因为适配器容量有限，于是在阶段 2 解冻 LLM。
- **阶段 2** 冻结视觉编码器，联合训练 LLM 与适配器，在全部预训练数据上做 next-token prediction；这是建立跨模态知识与保持语言能力的主阶段。
- **阶段 3** 使用指令数据做 SFT，训练 LLM、适配器与 SigLIP-L；SAM-B 因 GPU 显存限制仍冻结。只对答案与特殊 token 计算损失，system 与 user prompt 被 mask。

---

## 方法

### 符号表

原文没有编号公式；下表是为复述 §3.1 的数据流而引入的记号，维度取自 §3.1 与 Table 10。

| 符号 | 含义 | 维度 / 取值 |
| --- | --- | --- |
| $I$ | 输入图像 | 低分辨率分支按 384×384 输入，高分辨率分支按 1024×1024 输入 |
| $\mathrm{SigLIP}$、$\mathrm{SAM}$ | 两个视觉编码器：SigLIP-L 与 SAM-B | 输入 $I$，分别输出 $F_s$ 与 $F_h$ |
| $F_s$ | SigLIP-L 输出的语义特征 | 576×1024（原文直接给出） |
| $F_h$ | SAM-B 输出的高分辨率特征图 | 64×64×256 |
| $F_h'$ | 高分辨率分支经插值与卷积后的特征 | 576×1024；由 96×96×256 经两层 stride-2 卷积变成 24×24×1024 |
| $\mathrm{MLP}_s$、$\mathrm{MLP}_h$ | 两路特征各自经过的单层 MLP（原文称 distinct single-layer MLPs） | 输入/输出维度未给；拼接后共 2048 维 |
| $Z$ | 两路特征拼接后的视觉 token | 576×2048 |
| $\mathrm{MLP}_{\mathrm{out}}$ | 拼接后的第二层 MLP，即接入 LLM 输入空间的最终投影（原文也称之为 embedding layer） | 576×$d_{\mathrm{LLM}}$；$d_{\mathrm{LLM}}$ 原文未给 |
| $\mathrm{GeLU}$ | 逐元素 GeLU 激活 | — |
| $H_v$ | 最终进入 LLM 的视觉嵌入 | 576×$d_{\mathrm{LLM}}$ |
| $N_v$ | 送入 LLM 的视觉 token 数 | 576（两路拼接后仍保持） |
| $\mathcal{L}$ | 语言侧的 next-token prediction 损失 | 标量；原文只说明只在语言部分计算，未给公式 |

原文把最后接入 LLM 的模块同时称为 “another layer of MLP” 与 “embedding layer”，未说明两者是否同一层；本笔记将 $\mathrm{MLP}_{\mathrm{out}}$ 视为这一最终映射（推断）。

### 前置知识：读懂本节所需的背景

以下 1–4 为**本笔记补充（前置）**，用于补齐读懂方法所需的背景；除标注论文引用外，不是本文贡献。

1. **双层视觉特征（SigLIP 与 SAM）**：SigLIP 用图像-文本对比学习把图像与文本映射到同一语义空间，擅长“这张图整体是什么”，但受训练分辨率限制，细节往往被压掉；SAM 的图像编码器（这里取 SAM-B，论文称其为 ViTDet 图像编码器）在大量图像上做视觉预训练，保留更强的空间与低层细节。本文只取 SAM 的图像编码器，不使用它的 prompt encoder 或 mask decoder，目的是把 SAM-B 当作纯视觉特征提取器（这是背景说明，原文未明说“不使用的模块”）。两类编码器的取舍可概括为：SigLIP 负责**语义对齐**，SAM-B 负责**细节与定位**。
2. **CLIP-blind pairs**：指视觉上明显不同的图像被 CLIP 或 SigLIP 编码为相近表示的现象（Tong et al., 2024，论文引用）。补一个视觉自监督编码器是缓解这个问题的一条路。
3. **DeepSeek-LLM 的结构**：LLaMA 式 Pre-Norm 结构，使用 RMSNorm、SwiGLU FFN（中间层维度约为 $\frac{8}{3}d_{\text{model}}$）与旋转位置编码（RoPE），沿用 DeepSeek-LLM 的 tokenizer。这是本文语言模型的起点。
4. **适配器（projector / adaptor）**：连接冻结的视觉编码器与语言模型的可训练模块；此处是一个两层混合 MLP，两路视觉特征先各过一个单层 MLP，拼接后再过一层 MLP 映射到 LLM 的输入空间。

### 架构与数据流（原文 §3.1）

下面按原文 §3.1 的维度关系复述数据流。原文没有编号公式，也没有给 MLP 隐层宽度与卷积核大小的全部细节；这一块是本笔记把文字整理成等式，不是原文公式。

```math
\begin{aligned}
F_s &= \mathrm{SigLIP}(I) \in \mathbb{R}^{576\times 1024},\\
F_h &= \mathrm{SAM}(I) \in \mathbb{R}^{64\times 64\times 256},\\
F_h' &\in \mathbb{R}^{576\times 1024}
\quad\text{（}F_h\text{ 先插值到 }96\times 96\times 256\text{，再经两层 stride-2 卷积）},\\
Z &= \big[\,\mathrm{MLP}_s(F_s),\ \mathrm{MLP}_h(F_h')\,\big] \in \mathbb{R}^{576\times 2048},\\
H_v &= \mathrm{MLP}_{\mathrm{out}}\big(\mathrm{GeLU}(Z)\big) \in \mathbb{R}^{576\times d_{\mathrm{LLM}}}.
\end{aligned}
```

逐项读法：$I$ 是同一张输入图像的两个尺度版本；$F_s$ 来自 SigLIP-L 的 384×384 分支，形状是 576 个 token、每个 1024 维；$F_h$ 来自 SAM-B 的 1024×1024 分支，是 64×64 的空间特征图、通道 256。高分辨率分支先在空间上插值到 96×96，再用两层 stride-2 卷积把空间尺寸降 4 倍、通道升到 1024，因此得到 24×24×1024，展平为 576×1024，与 SigLIP 分支的 token 数对齐。$Z$ 把两路特征在同一 token 上拼接成 2048 维；$H_v$ 是经过 GeLU 与第二层投影 $\mathrm{MLP}_{\mathrm{out}}$ 后送入 DeepSeek-LLM 的视觉表示，原文在这一处分别用了 “another layer of MLP” 和 “embedding layer” 两种说法，本笔记按同一最终映射理解（推断）。原文没有给各层 MLP 的隐藏维度与卷积核大小；Table 10 比较了 Shared/Separate/Hybrid 三种 MLP 方案，正文采用 Hybrid MLP。

![图 3：DeepSeek-VL 的三阶段训练管线](assets/figure3-training-pipeline.png)

*Figure 3（原文 p12）：Stage 1 只训练视觉-语言适配器（火焰图标表示可训练，雪花表示冻结）；Stage 2 联合训练 DeepSeek LLM 与适配器；Stage 3 解冻 SigLIP-L，SAM-B 仍冻结（图中 Stage 3 的火焰标在整个 Hybrid Vision Encoder 外框上；按 §3.2.3 实际只训练 SigLIP-L，SAM-B 仍冻结）。图片取自 arXiv v2 HTML 的原始资产 `training_stage_2.png`。*

### 数据构造（原文 §2）

**预训练数据（Table 1，7 个类别、33 个数据集条目）**：

- **Interleaved image-text 13.1%**：MMC4、Wikipedia EN&CN、Wikihow、自建 PDF/Epub 教材。
- **Image caption 11.1%**：Capsfusion、TaiSu、Detailed Caption。
- **Table and chart 2.1%**：Chart2text、Geo170K、Ureader、Unichart、M-paper、ScienceQA、ScreenQA、SciGraphQA-295K、Paper2figure100k、Widget Captioning、Screen2words、Refexp 共 12 个。
- **Web Code 0.4%**：WebSight（UI 逆向渲染）与从 GitHub notebook 抓取的 Python 图表；原文处理约 146 万个 Jupyter notebook，得到约 200 万对图-代码，再筛成约 110 万对（单图且至少 5 行代码）。
- **Scene text OCR 1.2%**：ArT、MLT-17、LSVT、UberText、Coco-text、RCTW-17、ReCTS、TextOCR、OpenVINO、HierText。
- **Document OCR 2.1%**：arXiv 渲染 markdown；原文收集 140 万篇 arXiv 论文的源码与 PDF，用 Nougat 的处理工具生成图文对；另清洗 86 万本英文、18 万本中文电子书（Anna's Archive）以及数百万道 K-12 教辅题，用 HTML 渲染工具转成图文对。
- **Text-only corpus 70.0%**：与 DeepSeek-LLM 相同的 2T 文本语料。

**SFT 数据（Table 2，5 个类别、13 个数据集条目）**：10.5% 自建分类法 SFT 数据、35.5% 通用多模态（ShareGPT4V、LAION-GPTV、LVIS-Instruct4V、textOCR-GPT4V、LLaVA1.6-GPT4V、IconQA）、4.1% 表格与图表（Ureader、Geo170K、ScienceQA）、2.0% Web Code（Screen-to-code、ScreenQA）、47.9% 纯文本 SFT（DeepSeek-LLM）。五类合计 100.0%。

**自建分类法（Table 3）** 有 8 个主类：Recognition、Conversion、Analysis、Commonsense Reasoning、Logical Reasoning、Evaluation、Multi-graph、Safety；多数主类下分二级、三级任务，Evaluation 与 Safety 的 Secondary Category 为 `-`，只列三级任务。作者把从网上收集的 GPT-4V/Gemini 真实测试案例归入这套分类，再据此挑选 prompt 构造指令数据。

### 三阶段训练与超参数（原文 §3.2–3.3、Table 4）

**阶段 1：视觉-语言适配器预热。** 冻结 SigLIP、SAM-B 与 DeepSeek-LLM，只训练适配器；数据为来自 ShareGPT4V 的 125 万条图文描述与 250 万条 Document OCR 渲染对；序列长度 512，batch 256，学习率 $1.0\times10^{-3}$，cosine 调度，15,000 步，warm-up 128 步。Table 8 的消融显示把阶段 1 的训练步数从 2K 扩到 8K/20K/80K 后，平均分从 57.5 变成 55.1/55.5/55.6，没有收益，因此选择在阶段 2 解冻 LLM。

**阶段 2：联合视觉-语言预训练。** 冻结视觉编码器，优化 LLM 与适配器；数据为 70% 纯文本 + 30% 多模态；序列长度 4096，1.3B 用 batch 1024、96,000 步、学习率 $3\times10^{-5}$，7B 用 batch 2304、42,000 步、学习率 $4.2\times10^{-5}$；均使用 step 调度、warm-up 2000 步、开启 sequence packing（7B 还开 pipeline parallelism）。除 Figure 4 的比例扫描外，阶段 2 还做了 modality grouping 与 modality warm-up 两个工程/训练策略消融。按步数 × batch × 序列长度复算（假设 batch 以序列计），两档的阶段 2 都约处理 $4.0\times10^{11}$ 个 token（本笔记复算）。

**阶段 3：监督微调。** 优化 LLM、适配器与 SigLIP-L，SAM-B 因显存限制冻结；数据见 Table 2；序列长度 4096，batch 256，10,000 步，学习率 $2.0\times10^{-5}$，cosine 调度，warm-up 256 步；只对答案与特殊 token 计算损失，system 与 user prompt 被 mask。阶段 1 与阶段 3 的步数对两档模型相同，阶段 2 的步数不同但总 token 接近；所有阶段 weight decay 均为 0、gradient clip 为 1.0、优化器为 AdamW（$\beta_1=0.9,\beta_2=0.95$）。

**训练基础设施。** 使用 HAI-LLM 分布式框架。因为视觉编码器输出的图像 embedding 与文本 embedding 可以统一送入第一层，作者把视觉编码器与文本 embedding 当成一个模块放到流水线第一段；该层结构不适合张量并行，所以在所有张量并行 rank 上重算视觉编码器前向。由于视觉编码器让各层执行时间不均匀，作者重新划分了流水线阶段间的层数来平衡负载；其余 Transformer 块与 DeepSeek-LLM 相同，并用 3D 并行与计算-通信重叠。DeepSeek-VL-7B 用 64 节点 × 8 张 A100 训练 5 天；DeepSeek-VL-1B 用 16 节点训练 7 天（原文未写 1B 每节点卡数）。

---

## 主要结果

评测协议：多模态基准采用生成式评测、greedy decoding；MMB/MMC 用 dev 集，因为作者称官方 test 下载链接已失效；语言基准中 HellaSwag、MMLU 用选项困惑度，GSM8K、AGIEval 用 greedy 生成，Pile-test 用 bits-per-byte（Table 7 未列 Pile-test）；MBPP 的具体评测方式原文未在 §4.2 的协议段单独说明。

### 多模态基准（原文 Table 5 摘录）

原文 Table 5 有 13 个模型行（另有 3 个分组标签行：Close-source LMMs、Open-source 13B LMMs、Open-source 7B LMMs）与 9 个指标列（另加 LLM 列）；下表摘录 7 个模型行，保留全部 9 个指标列，省略 6 个模型行：Gemini Pro、Qwen-VL-Plus、Qwen-VL-MAX、VILA、EMU2-Chat、Qwen-VL-Chat；原文粗体未复刻。摘录的 7 行数值按原表逐格核对转写。

| 模型 | LLM | MMMU | CMMMU | MMB | MMC | SEED | OCRB | POPE | MathV | MMVet |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-4V | Unk | 56.8 | 42.5 | 75.0 | 74.7 | 71.6 | 659 | - | 47.8 | 49.9 |
| LLaVA-1.5 | 13B | 36.4 | - | 68.2 | 61.9 | 68.2 | 331 | 85.9 | 26.4 | 38.3 |
| LLaVA-Next | 13B | 36.2 | - | 70.0 | 64.4 | 71.9 | - | 86.7 | 35.3 | 48.4 |
| CogVLM | 7B | 37.3 | 24.8 | 63.7 | 53.8 | 68.8 | - | - | 34.7 | 54.5 |
| LLaVA-Next | 7B | 35.8 | - | 67.4 | 60.0 | 70.2 | - | 86.5 | 34.6 | 43.9 |
| Yi-VL | 6B | 37.8 | 35.8 | 68.2 | 68.9 | 67.6 | - | - | 28.0 | 31.1 |
| DeepSeek-VL | 7B | 36.6 | 37.9 | 73.2 | 72.8 | 70.4 | 456 | 88.1 | 36.1 | 41.5 |

- **7B 侧**：MMB/MMC 的 73.2/72.8 是表内所有开源模型（含 13B）最高；SEED 70.4 高于表内 7B/6B 开源（LLaVA-Next 7B 70.2、CogVLM 68.8），但低于 LLaVA-Next 13B 的 71.9，并接近 GPT-4V 的 71.6；CMMMU 37.9、OCRBench 456、POPE 88.1 也高于表内开源。**不是全项领先**：例如 MMMU 36.6 低于 Yi-VL 的 37.8 与 CogVLM 的 37.3；MMVet 41.5 低于 CogVLM 的 54.5 与 LLaVA-Next 13B 的 48.4（完整 Table 5 中未列入上表的 Qwen-VL-Chat 在 MMMU 37.0、MMVet 47.3 也更高）；MathVista 36.1 为表内开源最高，但比 GPT-4V 的 47.8 低 11.7 个百分点（本笔记差值）。
- **1.3B 侧（Table 6）**：DeepSeek-VL-1.3B 为 MMMU 32.2、CMMMU 27.4、MMB 64.6、MMC 61.3、SEED 66.7、OCRBench 409、POPE 87.6、MathVista 31.1、MMVet 34.8。Table 6 的基线只有 MobileVLM、MobileVLM V2、LLaVA-Phi，且多数单元格为空；可比的是 MMB 64.6 高于 MobileVLM V2 2.7B 的 63.2 与 MobileVLM 2.7B 的 59.6，POPE 87.6 高于 LLaVA-Phi 2.7B 的 85.0，MMVet 34.8 高于 LLaVA-Phi 的 28.9。其余指标没有同表基线，不能据该表推断“所有指标显著超过同规模”。MathVista 31.1 高于 LLaVA-1.5 7B 的 26.4、EMU2 的 30.0、Yi-VL 的 28.0，低于 Qwen-VL-Chat 的 33.8、CogVLM 的 34.7、LLaVA-Next 7B 的 34.6。
- **语言基准（Table 7）**：DeepSeek-VL-7B Chat / DeepSeek-LLM-7B Chat 的 HellaSwag 为 68.4 / 68.5，MMLU 52.4 / 49.4，GSM8K 55.0 / 63.0，MBPP 35.2 / 35.2，AGIEval 27.8 / 19.3；1B Chat 相应为 56.0、32.5、18.0、10.0、14.0。多数语言基准与基座持平或更高，数学 GSM8K 低 8.0 个百分点（本笔记差值），作者把它归因于 7B 容量有限。
- **人工与 GPT-4V 评测（Figure 6、Figure 7）**：100 道题按 7 类做人工评分（Figure 6 的 7 个分项不含 Table 3 的 Safety），DeepSeek-VL-7B 的总分为 5.65，GPT-4V 为 6.3，InternLM-XComposer2-VL 为 4.55，CogVLM-17B 为 4.65；DeepSeek-VL 在 Recognition 为 7.01（GPT-4V 7.14）、Conversion 6.82（7.73）、Commonsense 6.52（6.74）、Analysis 4.74（4.47），但 Multi-images 3.13 明显低于 GPT-4V 的 8.13。GPT-4V 作为裁判在 99 个样本上两两比较，DeepSeek-VL 的胜/平/负为：对 Fuyu-8B 91/6/2、对 CogVLM-17B 61/25/13、对 InternLM-XComposer2-VL 57/29/13、对 GPT-4V 21/34/44。
- **消融**：Table 9 的阶段组合平均分为 Stage 1+3 的 57.4、Stage 2+3 的 61.7、三阶段全开 62.4，说明联合预训练贡献最大、阶段 1 预热仍有小幅收益；Table 10 中 Hybrid MLP 的平均分 55.9 为最高，Token Pooling-W 55.5、Shared MLP 55.2、Separate MLP 54.5、Token Pooling-H 54.2（OCRBench 在计算平均时按总题数归一，本笔记复算与表内 Average 一致），但 Hybrid MLP 只在 MMC（60.1）与 POPE（87.8）上单项最高：MMB 61.7 低于 Shared MLP 62.0，SEED 62.9 低于 Separate MLP 63.1，ScienceQA 56.6 低于 Token Pooling-W 57.7，MMMU 31.3 低于 Token Pooling-H 32.0，OCRB 309 低于 Shared MLP 318。Figure 10 中混合 SigLIP+SAM 的训练损失低于 CLIP、SigLIP、SigLIP+DINO；Figure 8/9 分别报告 modality grouping 与 modality warm-up 的语言/多模态曲线（原文 Figure 8 图注首句将 modality grouping 误写为 modality warmup，这里按图例与曲线归属）。

---

## 边界与局限

### 作者明确提到的

- **GSM8K 的下降**：作者承认 7B 模型容量有限，语言与视觉存在竞争，可能要靠更大的模型缓解（§4.2）。
- **适配器容量与阶段 1 训练扩展**：阶段 1 只训练一个两层 MLP 适配器，容量有限；扩充该阶段训练步数（原文称扩大 data scale，Table 8 的列名是 Stage 1, Training Step）没有收益（§3.2.1、Table 8）。
- **SAM-B 冻结**：阶段 3 的训练目标包括混合视觉编码器，但 SAM-B 因为 GPU 显存有限保持冻结（§3.2.3）。
- **1.3B 的训练不稳定**：阶段 2 需要 Multi-choice PPL 监控与小比例 SFT 数据混入，原文没有给出这个比例。
- **后续方向**：§5 标题含 Limitation，但正文除了“主流 projector 式预训练存在局限”的概述外，只提到把模型扩展到更大规模并使用 MoE，没有单独列出局限清单。

### 读者根据证据的判断

- **人工评测规模小**：Figure 6 的 100 道题按 7 类评分（不含 Safety），Figure 7 只用 99 个样本做总体两两比较、没有按类别拆分；论文未说明评委人数、打分一致性、置信区间或重复运行，小样本下分项差距未必稳定，而且 100 与 99 本身相差 1。
- **1.3B 的同规模对比证据不完整**：Table 6 的基线在 9 个指标中大多为空，能支撑“同规模领先”的只有 MMB、POPE、MMVet 三项。
- **混合编码器的收益主要用训练损失证明**：Figure 10 只比较阶段 2 的训练损失（且只训练 8000 步），未报告在 Table 5 的主基准上分别训练 SigLIP-only 与 SigLIP+SAM 的完整对照。
- **效率主张缺少端到端数字**：“低计算开销”“训练效率加 20%”都没有给出推理延迟、显存、FLOPs 或每 token 成本；两个编码器的视觉计算与 576 个 token 只描述了结构，没有给出测量。
- **评测协议与覆盖的限制**：MMB/MMC 用的是 dev 集而非 test 集；论文没有重复运行或误差棒；未报告训练数据的完整语言分布或分语言评测结果；OCRBench 的具体 prompt/评分细节未在正文展开。

---

## 与其他工作的关系

- **DeepSeek-LLM（本仓库 00237）**：本文语言模型的基座，1.3B 与 7B 分别继承约 500B 与 2T 文本 token 训练后的中间 checkpoint。
- **LLaVA / InstructBLIP**：阶段 1 只训练适配器、冻结视觉编码器与 LLM 的配方参考了它们。
- **SigLIP 与 SAM**：本文的混合编码器把文本对齐的语义编码器与纯视觉自监督编码器的细节能力拼在一起；CLIP-blind pairs 的概念来自 Tong et al. (2024)。
- **DeepSeek-VL2（本仓库 00246，尚未有笔记）**：同系列后续模型，采用 MoE；本文只覆盖 1.3B/7B dense 版本。

<!-- 维护档案见同目录 audit.md -->
