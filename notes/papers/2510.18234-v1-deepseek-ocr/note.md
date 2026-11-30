# DeepSeek-OCR: Contexts Optical Compression

## 来源信息

| 项 | 内容 |
| --- | --- |
| 标题 | DeepSeek-OCR: Contexts Optical Compression |
| 作者 | Haoran Wei、Yaofeng Sun、Yukun Li（3 人；原文未标注共同一作或通讯作者） |
| 机构 | DeepSeek-AI |
| 仓库编号 | 00116 |
| 来源 | [arXiv:2510.18234v1](https://arxiv.org/abs/2510.18234v1)（2025-10-21；cs.CV；CC BY 4.0） |
| 版本 | v1，22 页；提交历史目前只有 v1。README 编号列的上游 PDF 为同版重导出（22 页、规范化文本一致），本笔记以官方 v1 为准 |
| 阅读日期 | 2026-11-30 |

---

## 核心结论

一句话：**DeepSeek-OCR 把长文本渲染成图像，再用少量 vision tokens 送进语言模型解码，在 OCR 场景中证明了约 10× token 压缩仍能保持约 97% 的解码精度；但它验证的是“压缩—重构”，不是已经跑通的通用长上下文记忆。**

- **解决什么问题**：长文本 token 多、attention 成本高；作者想用视觉模态作为文本的二维压缩介质，用更少的 vision tokens 承载一页文本。
- **核心想法**：OCR 天然提供“图像压缩、文本解压”的配对，因此可以先测量压缩边界，再讨论历史上下文压缩与“遗忘”。
- **怎么做到**：DeepEncoder 用 SAM 的局部感知、16× 卷积压缩器和 CLIP 的全局知识依次处理图像；3B MoE 解码器每次激活约 570M 参数，把压缩后的视觉 token 还原成文本或结构化结果。
- **关键结果**：Fox 的 100 页英文文档中，100 vision tokens 在 ≤10× 压缩档按页数加权约 97.1% 精度（本笔记复算）；64 vision tokens 在 19.7× 时仍有 59.1%。OmniDocBench 上，Small 的 100 tokens 在整体编辑距离上优于 GOT-OCR2.0 的 256 tokens，Gundam 的 795 tokens 优于 MinerU2.0 的 6790 tokens。
- **定位**：它首先是可用的 OCR/文档解析模型与数据生产工具，其次才是长上下文压缩的 proof-of-concept；作者明确承认，仅靠 OCR 不足以验证真正的上下文光学压缩。

---

## 问题

### 文本上下文为什么需要新的压缩轴

纯文本序列越长，模型要处理的 token 越多；标准 attention 的计算量随序列长度平方增长。DeepSeek-OCR 不试图直接训练一个更好的文本摘要器，而是换一种表示：把文本排到二维页面上，让 vision tokens 成为压缩后的上下文载体。

这里必须区分三个口径：

- **token 压缩比**：$r=N_{\mathrm{text}}/T_{\mathrm{vision}}$，即 ground-truth 文本 token 数除以模型输入的 vision token 数。这是论文主要报告的量。
- **信息压缩**：渲染和编码是否有损失、布局和语义能否恢复。论文用 OCR precision 与 edit distance 间接衡量。
- **系统成本**：文本渲染、图像预处理、vision encoder、prompt 与解码输出都要算进去；论文没有把这些成本与纯文本基线做端到端对比。

### 为什么先用 OCR 验证

OCR 有明确的“图像 → 文本”映射，也有可直接计算的精度指标。它适合回答一个最小问题：**一页包含约 1000 个文本 token 的文档，至少需要多少 vision tokens 才能解码回来？** 如果连 OCR 重构都做不到，就不能直接声称图像 token 可以替代任意长上下文。

### 现有 vision encoder 的三类瓶颈

原文 §2.1 把常见方案分成三类：

1. **双塔**（如 Vary）：参数量和激活可控，但双路预处理复杂，训练时不利于 encoder pipeline parallelism。
2. **切块**（如 InternVL2.0）：高分辨率下激活可控，但原生分辨率偏低，大图被切得很碎，vision token 数膨胀。
3. **自适应分辨率**（如 Qwen2-VL）：分辨率灵活，但大图全局处理带来高激活和长序列，prefill 与 generation 都变慢。

DeepEncoder 的目标因此不是单纯“更高分辨率”，而是同时满足：**高分辨率、低激活、少 vision tokens、多分辨率输入、适中参数量**。

### 本文实际验证的范围

- **压缩实验**：Fox benchmark 的英文文档，ground-truth 为 600–1300 tokens，共 100 页；只测 Tiny（64 tokens）与 Small（100 tokens），使用不含 layout 的 prompt `<image>\nFree OCR.`。
- **文档解析实验**：OmniDocBench，报告英文与中文的 overall/text/formula/table/order 编辑距离，越小越好。
- **作者明确列出的 future work**：digital-optical text interleaved pretraining、needle-in-a-haystack 等（原文 §6）。
- **本笔记据实验范围判断尚未验证**：任意文本的无损压缩、长对话推理、跨页检索、以及压缩历史后的下游任务表现。

---

## 核心想法

### 把文本变成“可读取的图像压缩包”

文本先按版面渲染成图像，DeepEncoder 再把图像变成 $\mathbf Z$。语言模型并不是直接从像素里“看见”所有字，而是读取少量视觉 token，并自回归生成文本。若 $T_{\mathrm{vision}}\ll N_{\mathrm{text}}$，就得到 token 序列层面的压缩。

这个思路的关键不是“图片比文字省 token”这一句口号，而是：**视觉 token 必须保留足够 information 供 decoder 做 OCR 式重构。** 因此论文先测压缩比与精度的 Pareto 曲线，而不是先讲一个抽象的 memory 架构。

### 先局部感知，再压缩，最后全局知识

DeepEncoder 是串行结构：

```text
图像 → SAM（局部感知，多 token）→ 16× Conv 压缩 → CLIP（全局注意力，少 token）→ MoE decoder
```

昂贵的全局注意力只处理压缩后的 token；前面的 SAM 虽然要处理更多 patch，但参数量较小、以局部注意力为主。1024×1024 输入先变成 4096 个 patch token，经过两层 stride-2 卷积后变成 256 个 vision tokens，正好进入后续全局模块。

### 用分辨率而不是单独一个模块来控制压缩比

同一个模型通过 Tiny/Small/Base/Large/Gundam/Gundam-M 六种模式改变 token 预算。低分辨率模式省 token，但小字可能模糊；高分辨率或“局部瓦片 + 全局视图”模式更清楚，但 token 更多。这样，压缩比成为一个可调 knob，而不是训练完成后固定的性质。

### 用主动参数很小的 MoE 承担解码

decoder 是约 3B 参数的 DeepSeekMoE，推理时激活 64 个 routed experts 中的 6 个，再加 2 个 shared experts，总激活参数约 570M。它让模型保有 3B 级容量，同时按约 500M 级模型的计算路径运行。

### “遗忘”是这幅图景最有想象力的部分

作者提出：较新的上下文保留高分辨率，较旧的上下文逐步缩小渲染图像，使 token 数递减、文字逐渐模糊，从而模拟记忆衰减。这个设计很自然，但论文只给了示意图与讨论，没有测记忆保留率、检索准确率或遗忘曲线。

---

## 方法

### 符号表

| 符号 | 含义 | 维度 / 取值 |
| --- | --- | --- |
| $I,H,W$ | 输入图像及其高、宽 | 像素 |
| $p$ | SAM 的 patch size | 16 |
| $T_{\mathrm{patch}}$ | patchify 后的 token 数 | $(H/p)(W/p)$ |
| $T_{\mathrm{vision}}$ | DeepEncoder 输出的 vision token 数 | 随分辨率模式变化 |
| $r$ | 文本 / vision token 压缩比 | $N_{\mathrm{text}}/T_{\mathrm{vision}}$ |
| $N_{\mathrm{text}}$ | ground-truth 文本 token 数 | 由 DeepSeek-OCR tokenizer 统计 |
| $N_{\mathrm{actual}}$ | 某分辨率模式实际分配的 vision token 数 | 64 / 100 / 256 / 400 等 |
| $N_{\mathrm{valid}}$ | padding 后仍落在有效图像区域的 token 数 | 原文 Eq (1) |
| $w,h$ | 原文 Eq (1) 中图像的宽、高 | 像素 |
| $n_{\mathrm{tile}}$ | Gundam 类模式的局部瓦片数；原文在 Table 1 与 §3.2.2 写作 $n$ | 通常 2–9；小图 Gundam 可为 0 |
| $n$ | Eq (2) 中压缩后的 vision token 数；Figure 3 中则表示压缩前的 patch token 数 | Eq (2) 中 $n\le N$；Figure 3 中输出为 $n/16$ |
| $N$ | 原文 Eq (2) 中重构文本的 token 数 | $N\ge n$ |
| $d_{\mathrm{latent}},d_{\mathrm{text}}$ | 视觉 latent 与文本表示的维度 | 原文未给具体数值 |
| $\mathbf Z$ | DeepEncoder 输出的压缩视觉 token 序列 | $\mathbb R^{n\times d_{\mathrm{latent}}}$ |
| $\hat{\mathbf X}$ | decoder 重构出的文本表示 | $\mathbb R^{N\times d_{\mathrm{text}}}$ |
| $f_{\mathrm{dec}}$ | DeepSeek3B-MoE 解码器 | 非线性映射 |
| $x,g(\cdot),g_i,E_i,E_{\mathrm{shared}}$ | 补充 MoE 公式中的输入、路由函数、第 $i$ 个 expert 的门控权重、routed expert 与 shared expert | $i$ 为 expert 索引 |
| $y,K$ | 补充 MoE 公式的输出与激活 expert 数 | $K=6$ |

### 前置知识：读懂本节所需的背景

1. **ViT patchify 与局部/全局 attention**（本笔记补充）。patchify 把图像切成固定大小的 patch，每个 patch 变成一个 token；局部 attention 只在邻近窗口内交互，全局 attention 让所有 token 互相看到。这里的关键公式是 $T_{\mathrm{patch}}=(H/p)(W/p)$：token 数随像素面积增长，所以高分辨率必须先控制激活，否则全局 attention 很快变贵。
2. **MoE 路由**（本笔记补充）。每个 token 由 router 选择少数 routed experts，shared experts 则始终参与。简化示意可写成 $y=\sum_{i\in\mathrm{TopK}(g(x))}g_i(x)E_i(x)+E_{\mathrm{shared}}(x)$，其中 $\mathrm{TopK}$ 取路由分数最高的 $K$ 个 expert，$g_i(x)$ 是第 $i$ 个 routed expert 的门控权重；本文 $K=6$、routed experts 共 64 个、shared experts 共 2 个。原文未给这个公式，它只用于说明“routed experts 加权求和、shared experts 直接相加”的背景。直觉是“总容量大、每个 token 只走一小部分参数”。
3. **OCR precision 与 edit distance**。论文用 precision 表示 Fox 上的解码一致程度，用 edit distance 表示 OmniDocBench 上的文本差异；后者越小越好。原文没有给 precision 的严格公式，且承认输出格式与 Fox ground truth 不完全一致，因此不能把 97% 当成任意意义上的无损率。

### 数据流

1. 文本或文档图像按目标模式 resize / padding；Gundam 类模式还生成局部瓦片与一个全局视图。
2. SAM-base 以 patch size 16 提取局部感知特征。
3. 两层 kernel 3、stride 2、padding 1 的卷积把空间 token 数压缩 16 倍，通道由 256 增至 1024。
4. CLIP-large 去掉原来的首层 patch embedding，直接接收上一步的 token，做全局知识特征提取。
5. 压缩后的 vision tokens 与 prompt 一起送入 DeepSeek3B-MoE，生成纯文本、带坐标的 layout 文本、HTML 表格、SMILES 或几何字典等结果。

![图 3：DeepSeek-OCR 的整体架构](assets/fig3-architecture.png)

*Figure 3（原文 p5）：SAM 与卷积构成 tokenizer，CLIP 作为 embedding layer，decoder 为 DeepSeek-3B-MoE（MOE-A570M）。图中的 $n$ 是压缩前 patch token 数，压缩后为 $n/16$；Eq (2) 的 $n$ 则专指压缩后的 vision token 数。图片来自 arXiv v1，CC BY 4.0。*

### 16× token 压缩是怎么来的（原文 §3.2.1）

本笔记据原文的 patch size 与两层 stride-2 卷积推导（原文未编号）：

```math
T_{\mathrm{patch}}=\frac{H}{p}\frac{W}{p},\qquad
T_{\mathrm{vision}}=\frac{T_{\mathrm{patch}}}{16}
```

逐项读法：$p=16$ 表示每个 patch 覆盖 16×16 像素；$H/p$ 与 $W/p$ 分别是纵向与横向 patch 数。两层 stride-2 卷积各把高、宽减半，也就是各把 token 数变成 1/4，两层合起来变成 1/16。1024×1024 输入因此是 $64\times64=4096$ 个 patch token，压缩后为 256 个 vision tokens。这个等式只描述 token 数，不代表信息无损。

### 多分辨率模式（原文 Table 1、§3.2.2）

| 模式 | 输入处理 | vision tokens |
| --- | --- | --- |
| Tiny | 512×512，直接 resize | 64 |
| Small | 640×640，直接 resize | 100 |
| Base | 1024×1024，保持比例后 padding | 256 |
| Large | 1280×1280，保持比例后 padding | 400 |
| Gundam | $n_{\mathrm{tile}}$ 个 640×640 局部视图 + 1024×1024 全局视图 | $n_{\mathrm{tile}}\times100+256$ |
| Gundam-M | $n_{\mathrm{tile}}$ 个 1024×1024 局部视图 + 1280×1280 全局视图 | $n_{\mathrm{tile}}\times256+400$ |

Tiny/Small 不 padding，避免为保持比例浪费 token；Base/Large padding 后，有效 token 数少于名义 token 数。原文 Eq (1) 给出估计：

```math
N_{\mathrm{valid}}=\left\lceil N_{\mathrm{actual}}\times\left[1-\frac{\max(w,h)-\min(w,h)}{\max(w,h)}\right]\right\rceil
```

逐项读法：方括号里的比值可化简为 $\min(w,h)/\max(w,h)$，所以图像越接近正方形，有效 token 比例越高；$N_{\mathrm{actual}}$ 是模式分配的 token 数，$\lceil\cdot\rceil$ 向上取整。例如 2:1 的长图只有约一半区域有效。Table 3 中 Base 平均为 256（182 valid），Large 平均为 400（285 valid），就是按这种口径报告的。

Gundam 类模式把切块当成第二级 window attention：局部视图保留细节，全局视图提供整页布局。原文称瓦片数通常控制在 2–9；若宽高都小于 640，Gundam 令 $n_{\mathrm{tile}}=0$，退化为 Base。Gundam-M 分辨率更大，因此没有和四种 native 模式一起训练，而是在已训练的 DeepSeek-OCR 上用 6M 采样数据继续训练。

### decoder：从少量视觉 token 扩展出文本（原文 Eq (2)）

```math
f_{\mathrm{dec}}:\mathbb R^{n\times d_{\mathrm{latent}}}
\rightarrow \mathbb R^{N\times d_{\mathrm{text}}},
\qquad
\hat{\mathbf X}=f_{\mathrm{dec}}(\mathbf Z),
\qquad n\le N
```

逐项读法：$\mathbf Z$ 是 $n$ 个压缩视觉 token，每个 token 宽为 $d_{\mathrm{latent}}$；decoder 输出 $N$ 个文本 token，宽度为 $d_{\mathrm{text}}$。$n\le N$ 正是“压缩—解压”的形状：输入序列短，输出序列长。这里的 $n$ 是 vision token 数，不是 Gundam 的瓦片数。

### 训练数据：OCR 为主，保留语言与视觉接口

- **OCR 1.0**：30M 页、约 100 种语言的 PDF；中文与英文约 25M，其他语言约 5M。其中中文、英文各 2M 页有细粒度标注，小语种标注流程生成 600K 样本。此外收集 3M Word 数据，以及中英文各 10M 场景 OCR 数据。
- **OCR 2.0**：10M 图表（输出 HTML table）、5M 化学式（PubChem SMILES + RDKit 渲染）、1M 平面几何（线段、端点坐标、类型等字典）。
- **联合训练配比**：OCR 70%、general vision 20%、text-only 10%。general vision 主要用于保留 caption/detection/grounding 接口，并不把模型定位成通用 VLM。
- **输出格式**：layout 文本把每段坐标与标签放在段落前，坐标归一化到 1000 bins；是否输出检测框由 prompt 控制。

### 两阶段训练（原文 §3.5）

**阶段 1：单独训练 DeepEncoder。** 借助一个 compact language model，以 next-token prediction 训练 DeepEncoder；原文未给该语言模型的规模与冻结细节。训练数据为 OCR 1.0/2.0 全部数据，加从 LAION 采样的 100M general 数据；2 epochs，batch 1280，AdamW + cosine annealing，学习率 5e-5，序列长度 4096。

**阶段 2：训练完整 DeepSeek-OCR。** HAI-LLM 上做 4 段 pipeline parallelism：SAM + compressor 在 PP0 并冻结，CLIP 在 PP1 训练，12 层 decoder 在 PP2/PP3 各放 6 层。20 节点 × 8 张 A100-40G，DP=40，global batch 640，AdamW + step scheduler，初始学习率 3e-5，序列长度 8192。原文报告 text-only 训练速度 90B tokens/day，多模态为 70B tokens/day。

---

## 主要结果

### 压缩边界：约 10× 是当前甜点

![图 1(a)：Fox benchmark 上的压缩比与 OCR 精度](assets/fig1a-compression.png)

*Figure 1(a)（原文 p1）：柱为 precision（左轴），点为 compression ratio（右轴）；100 vision tokens 在 6.7×–9.7× 档保持 96.8%–98.5%，64 vision tokens 在 19.7× 时降至 59.1%。图片裁剪自 arXiv v1，CC BY 4.0。*

- **≤10× 档**：100 tokens 的前四档共 77 页，precision 为 98.5%、97.3%、96.8%、96.8%；按页数加权约 **97.1%**（本笔记复算）。
- **10×–12× 档**：100 tokens 的 1000–1200 token 两档共 19 页，precision 为 91.5%、89.8%；加权约 **90.8%**（本笔记复算）。
- **接近 20×**：64 tokens 的 1200–1300 token 档为 **19.7× / 59.1%**。高压缩不是“免费保留”，而是明显的有损重构。
- **没有严格单调**：例如 64 tokens 在 800–900 与 900–1000 档分别为 83.8% 与 85.9%；作者将精度下降的可能原因归为页面布局复杂度与低分辨率下的文字模糊。

### OmniDocBench：token 数与编辑距离的取舍

下表摘自原文 Table 3。原表共 **26 个数据行**，这里摘录 9 行，省略 17 行；只保留 overall 编辑距离，省略 text/formula/table/order 分项。英文/中文 overall 列均为 edit distance，越小越好；tokens 是每页平均 vision token 数，括号内为 valid tokens，† 表示 200 dpi 输入。

| 模型 / 模式 | Tokens | English overall | Chinese overall |
| --- | ---: | ---: | ---: |
| GOT-OCR2.0 | 256 | 0.287 | 0.411 |
| MinerU2.0 | 6790 | 0.133 | 0.238 |
| dots.ocr†200dpi | 5545 | 0.125 | 0.160 |
| DeepSeek-OCR Tiny | 64 | 0.386 | 0.361 |
| DeepSeek-OCR Small | 100 | 0.221 | 0.284 |
| DeepSeek-OCR Base | 256 (182) | 0.137 | 0.240 |
| DeepSeek-OCR Large | 400 (285) | 0.138 | 0.208 |
| DeepSeek-OCR Gundam | 795 | 0.127 | 0.181 |
| DeepSeek-OCR Gundam-M†200dpi | 1853 | 0.123 | 0.157 |

省略的 17 行是：Dolphin、Marker、Mathpix、MinerU-2.1.1、MonkeyOCR-1.2B、PPstructure-v3、Nougat、SmolDocling、InternVL2-76B、Qwen2.5-VL-7B、OLMOCR、OCRFlux-3B、GPT4o、InternVL3-78B、Qwen2.5-VL-72B、dots.ocr、Gemini2.5-Pro。

- **Small 的效率点**：100 tokens 约为 GOT-OCR2.0 的 39%，整体编辑距离更低；说明“token 少”不必然等于效果差。
- **Gundam 的效率点**：795 tokens 约为 MinerU2.0 的 12%，英文与中文 overall 都更低；token 数约相差 8.5 倍（本笔记复算）。
- **Gundam-M 是表中 overall 最优**：英文 0.123、中文 0.157，但它使用 1853 tokens 和 200 dpi 输入，不能与低分辨率模式当作纯 token 消融。
- **文档类型差异很大**：Table 4 中 Slides 用 Tiny 就达到 0.116，Newspaper 却从 Tiny 的 0.940 降到 Gundam 的 0.122、Gundam-M 的 0.099。表中可见高 token 预算对 Newspaper 的改善远大于 Slides；“改善密集复杂版面”是本笔记对这一现象的解读，不是作者建立的因果结论。

### 工程吞吐与附加能力

- 摘要报告单张 A100-40G 可生成 **200k+ 页/天**；引言报告 20 节点 × 8 卡生成 **33M 页/天**。按 160 卡均分约为 206,250 页/卡/天（本笔记复算），两个数字相互一致，但原文没有给 batch、精度、页面尺寸与 prompt 配置。
- deep parsing 通过二次模型调用解析文档内图像；其定性示例覆盖图表 → HTML 表格、自然图像 → dense caption、化学式 → SMILES、平面几何 → 结构化字典。这些是可视化案例，不是 OCR 2.0 的定量 benchmark。
- 模型保留了一定 general vision 接口，但没有 SFT，不是 chatbot；部分能力需要 completion prompt 激活。

---

## 边界与局限

### 作者明确承认的

- **OCR 不足以验证真正的上下文光学压缩**；后续需要 digital-optical text interleaved pretraining、needle-in-a-haystack 等评估（原文 §6）。
- 这只是早期探索；无限上下文、记忆衰减与实际系统收益仍需要进一步研究（原文 §5）。

### 读者根据证据补充的判断

- **压缩实验很小**：只有 100 页英文、600–1300 tokens，不能外推到多语言、任意布局或超长文档。
- **高压缩比与低分辨率绑定**：Fox 只测 512/640 输入，精度下降同时包含 token 变少和像素变少两个因素，没有单独分离。
- **token 压缩不等于端到端省算力**：没有计入文本渲染、图像编码、prompt、输出 token，也没有与纯文本 LLM 做延迟/显存/FLOPs 对比。
- **“遗忘”尚未被测量**：逐步缩小旧图像只是方案与示意图，没有给出记忆保留、检索或下游任务曲线。
- **OmniDocBench 不是严格等成本对比**：Gundam-M 的 200 dpi 与 continued training、不同模型的 token 统计口径，都可能影响可比性；论文也未给误差棒或重复次数。
- **生产吞吐缺少复现配置**：200k+ 页/天不能直接当作任意文档与任意硬件的保证。

---

## 与其他工作的关系

- **DeepSeek-V2 / DeepSeek-V3**：提供 DeepSeekMoE 解码器的结构基础；本仓库已有 [V2 笔记](../2405.04434-v5-deepseek-v2/note.md) 与 [V3 笔记](../2412.19437-v2-deepseek-v3/note.md)。
- **SAM / CLIP / Vary**：分别提供局部视觉感知、全局视觉知识和卷积 token 压缩器的设计来源。
- **GOT-OCR2.0 / OneChart / Slow Perception**：分别支撑 OCR 2.0、图表数据生成与几何结构化数据。
- **DeepSeek-VL2**：general vision 数据的组织方式来源；但 DeepSeek-OCR 只保留接口，不宣称自己是通用 VLM。

<!-- 复核档案见同目录 audit.md（不随站点发布） -->
