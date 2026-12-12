# DeepSeek-OCR 2: Visual Causal Flow

## 来源信息

| 项 | 内容 |
| --- | --- |
| 标题 | DeepSeek-OCR 2: Visual Causal Flow |
| 作者 | Haoran Wei、Yaofeng Sun、Yukun Li（3 人；原文未标注共同一作或通讯作者） |
| 机构 | DeepSeek-AI |
| 仓库编号 | 00251 |
| 来源 | [arXiv:2601.20552v1](https://arxiv.org/abs/2601.20552v1)（2026-01-28；cs.CV；CC BY 4.0） |
| 代码/权重 | [deepseek-ai/DeepSeek-OCR-2](https://github.com/deepseek-ai/DeepSeek-OCR-2)（Apache-2.0）；README 链到 Hugging Face 权重页，本次未核验权重 |
| 版本 | v1，15 页；提交历史只有 v1。官方仓库另附 `DeepSeek_OCR2_paper.pdf`（15 页），规范化文本与 v1 一致（仅少 arXiv 页边水印），页数与图表号也一致；本笔记以 arXiv v1 为准 |
| 阅读日期 | 2026-12-12 |

---

## 核心结论

一句话：**DeepSeek-OCR 2 把编码器里的 CLIP 换成 Qwen2-0.5B，并用一组与视觉 token 等量的可学习查询做因果注意，让送入 LLM 的视觉序列顺序由查询学出来，而不是固定为光栅扫描；在 OmniDocBench v1.5 上总分从 87.36 提到 91.09，阅读顺序编辑距离从 0.085 降到 0.057。**

- **解决什么问题**：现有 VLM 按左上到右下的 raster order 把 2D 图像压成 1D 序列，位置编码把这一顺序写死；文档的多栏、表格、公式并不按这个顺序阅读。
- **核心想法**：保留 DeepSeek-OCR 的 16× 压缩 tokenizer 与 3B MoE 解码器，主要改编码器；视觉 token 做双向注意，等量的 causal flow query 做因果注意，查询输出才交给 LLM。
- **怎么做到**：视觉 token 作前缀、查询作后缀拼接，套一块定制的块因果 mask；全局 1024×1024 视图给 256 个查询，每个 768×768 局部裁片给 144 个查询，0–6 个裁片合计 256–1120 个 token；分三阶段训练。
- **关键结果**：Overall 91.09（+3.73 个百分点，本笔记复算）；R-order ED 0.085→0.057；文本、公式、表格的总体指标均改善（分类型文本 7/9，见下）；生产环境的重复率从 6.25% 降到 4.17%（在线图像）、从 3.69% 降到 2.88%（PDF）。
- **定位**：这是一次编码器架构替换的可行性验证，不是完整消融；它也没有在 Table 1 总分上超过所有基线（PaddleOCR-VL 92.86），卖点是更小的 token 上限（在已报告预算的模型中）与更好的阅读顺序。

---

## 问题

### 光栅顺序是一种强归纳偏置

把图像切成 patch、按行优先排成一维序列，是 ViT/CLIP 一类编码器的默认做法；位置编码（例如 RoPE）再把“第几个 token 在哪个位置”写进表示。对自然图像，这种顺序通常够用；对文档，它会把多栏文本交错、把表格的行列关系压扁，也会让公式的二维结构变成一串按坐标排列的符号。

DeepSeek-OCR 第一代已经用 16× 卷积压缩把 token 数降下来，但压缩后的视觉 token 仍按光栅顺序进入解码器。阅读顺序因此要由解码器在生成时“自己纠正”，而编码器没有显式的阅读顺序建模（只有固定的光栅位置编码）。

### 文档是检验阅读顺序的场景

论文把文档 OCR 作为测试床，因为文档同时包含复杂版式、公式和表格，这些结构本身带有“先看什么、后看什么”的因果逻辑，适合检验编码器能否组织出符合阅读逻辑的序列。

### 已有查询式方案的问题

用可学习查询压缩视觉信息并不新：DETR 用 100 个 object query 做检测，BLIP-2 的 Q-former 用 32 个 query 把数百个 CLIP token 压成少量表示。但这两类方案的查询之间都是双向注意——查询是一个集合，没有先后之分。

另一条路是直接让解码器处理光栅序列：解码器是因果的，但它的输入顺序已经被编码器固定。论文要问的是，能不能把“顺序”这件事前移到编码器，让编码器输出一段已经按语义排好的因果序列。

### 本文的设定

- 输入仍是图像，输出仍是文档文本/markdown；不改解码器；编码器把 CLIP 换成 LLM 式编码器，tokenizer 输出维度改为 896，并调整多裁片策略。
- 视觉 token 数保持在 256–1120，与 DeepSeek-OCR Gundam 模式的 256–1156 接近（v1 还有更低 token 档），避免用“更多 token”换分数。
- 主要证据是 OmniDocBench v1.5（1,355 页、9 类文档、中英文）；实验只覆盖文档 OCR，未覆盖通用视觉推理或其它模态。

---

## 核心想法

### 让查询序列成为阅读轨迹

编码器不再把 $m$ 个视觉 token 直接交给 LLM，而是额外准备 $n$ 个可学习查询（$n=m$），把它们接在视觉 token 后面。查询之间是因果注意：第 $t$ 个查询只能看到前 $t-1$ 个查询和全部视觉 token。于是查询输出天然带顺序：第 1 个查询先“读”一遍全图，第 2 个查询在知道第 1 个查询读了什么之后继续读，依此类推。

只有这 $n$ 个查询输出被送进 LLM。LLM 看到的不是按坐标排好的 patch 序列，而是一段由查询逐位生成的“阅读轨迹”。

### 双向看全图，因果定顺序

视觉 token 之间保留双向注意，作用类似 CLIP 的全局建模：每个视觉 token 都能看到整张图，不会因为查询的因果顺序而丢失上下文。查询则通过左下角的全 1 块看到所有视觉 token，通过右下角的下三角看到之前的查询。这样，查询既能自由选择看哪里，又必须按顺序组织自己的表示。

### 为什么查询数要和视觉 token 一样多

原文给的理由是“容量”：等量的查询与视觉 token 能为 re-fixation 提供足够容量，原文还把 padding、边框等冗余 token 算作可用容量的一部分。至于“查询远少于视觉 token（例如 Q-former 的 32 个查询）会形成瓶颈”，是本笔记的补充解读，不是原文的对照结论。

代价是每个视图的编码器要处理 $n$ 个视觉 token 加 $n$ 个查询（合计 $n+n$ 个），且查询输出仍有 $n$ 个，所以送到 LLM 的 token 数没有减少——压缩比与解码器输入长度基本保持在同一量级（最大 1156→1120）。原文强调 token 数不变；把“排序”负担前移到编码器是本笔记的解读。

### 与 Q-former、DETR 的关键差别

DETR 和 Q-former 的查询是并行的、双向的：查询之间互相看，输出是一个无序集合。DeepSeek-OCR 2 的查询是串行的、因果的：第 $t$ 个查询的输出可以依赖前 $t-1$ 个查询的结果，因此查询索引本身携带顺序信息。论文把这一点称为“visual causal flow”，并把编码器的因果查询与解码器的因果语言模型合称“两级级联的 1D 因果推理”。

### 一个理解上的澄清与代价

“重排视觉 token”是论文的说法，但机制上并没有输出一个视觉 token 的排列：每个查询仍然看全部视觉 token，输出的是查询自己的隐状态；所谓顺序，是查询序列的顺序，而不是把 patch 重新编号。视觉 token 仍以光栅顺序作为编码器输入的一部分；论文未说明是否改写 Qwen2 的位置处理，但 LLM 不再直接读它们。这个区别对判断“模型是否真的学会了像人一样跳读”很重要：目前只有下游指标，未提供对查询注意力或阅读顺序的直接观测。

---

## 方法

### 符号表

| 符号 | 含义 | 维度 / 取值 |
| --- | --- | --- |
| $\mathbf I$ | 输入图像 | $H\times W\times 3$ |
| $H,W$ | 图像高、宽 | 像素 |
| $\mathcal E$ | 视觉 tokenizer：SAM-base + 两层卷积 | 图像 → $m$ 个 token |
| $m$ | 压缩后的视觉 token 数 | $WH/(16^2\cdot16)$（由 $n=m$ 推得） |
| $d$ | 编码器/查询的隐藏维度 | 896 |
| $\mathbf V$ | 视觉 token 序列 | $m\times d$ |
| $\mathbf Q_0$ | 可学习 causal query 嵌入 | $n\times d$ |
| $n$ | 查询数 | $n=m$ |
| $k$ | 局部裁片数 | 0–6 |
| $\mathbf M$ | 块因果注意力 mask | $\{0,1\}^{2n\times2n}$ |
| $\mathbf 1_{a\times b},\mathbf 0_{a\times b}$ | 全 1、全 0 矩阵 | 见 Eq (1) |
| $\mathrm{LowerTri}(n)$ | 下三角矩阵（含对角线 1） | $n\times n$ |
| $\mathcal T^L$ | $L$ 层 Transformer（带 mask） | 输入 $2n\times d$ |
| $\mathbf X$ | Transformer 输出的完整序列（视觉 + 查询） | $2n\times d$ |
| $\pi_Q$ | 取出最后 $n$ 个 token 的投影 | $2n\times d\to n\times d$ |
| $\mathbf Z$ | 查询输出，送入 LLM 的重排表示 | $n\times d$ |
| $\mathcal D$ | DeepSeek-3B MoE 解码器 | 约 500M 激活参数 |
| $\mathcal V$ | LLM 词表 | — |
| $\mathbf O$ | 输出 logits | 原文写 $n\times\vert\mathcal V\vert$ |
| $T_{\mathrm{LLM}}$ | 送入 LLM 的视觉 token 总数 | $k\times144+256$，256–1120 |
| $q_{\mathrm{global}},q_{\mathrm{local}}$ | 全局/局部视图的查询嵌入 | 256 / 144 个 |

注意：Figure 3 中的 $n$ 指输入 patch 数（$n\times16\times16$ patches），与 Eq (1)(2) 的查询数 $n$ 同名不同义；Figure 4 改用 $N_1,N_3$ 表示 patch 数、$N_2,N_4$ 表示查询数。

### 前置知识：读懂本节所需的背景

1. **ViT/CLIP 的 patchify 与双向注意**（本笔记补充）。图像被切成 $p\times p$ 的 patch，patch 数 $T=(H/p)(W/p)$；每个 patch 变成一个 token，token 之间做双向注意，位置编码告诉模型谁在谁旁边。CLIP 的输出就是一组这样的视觉 token。
2. **decoder-only LM 的因果注意**（本笔记补充）。第 $t$ 个文本 token 只能看到位置 $\le t$ 的 token，训练目标是预测下一个 token；因此“顺序”直接决定模型能看到什么。RoPE 是常见的位置编码方式。
3. **可学习查询**（本笔记补充）。DETR 的 100 个 object query、Q-former 的 32 个 query 都是可学习向量；它们通过 cross-attention 读取图像特征。区别在于，前作的查询之间是双向自注意，本文的查询之间是因果自注意。
4. **MoE 解码器**（本笔记补充）。DeepSeek-3B 是混合专家模型：路由专家按 token 选择少数几个，共享专家始终参与；总参数约 3B，单 token 激活约 500M。本文不改这一部分。
5. **多裁片与 token 预算**（本笔记补充）。高分辨率文档常被切成若干局部裁片以保留小字，再配一张全局视图保留版式；每张裁片都会产生一组视觉 token，因此裁片数直接决定 token 预算。
6. **评测指标**。OmniDocBench 用编辑距离衡量文本、公式、表格和阅读顺序的差异，越低越好；Table 1 的 Overall 是 0–100 的综合分数（越高越好），Table 2 的 Overall Edit 是编辑距离（越低越好）。原文未给出两者的换算公式，也未定义 CDM、TEDs、TEDSs 的内部计算，本笔记只按表头方向使用。

### 数据流

1. 输入图像按视图切分：全局视图缩放到 1024×1024；局部裁片为 768×768，裁片数 $k$ 取 0–6（宽高都小于 768 时不切）。
2. 视觉 tokenizer 用 80M 参数的 SAM-base 加两层卷积，把 patch 数压缩 16 倍，输出维度从 DeepSeek-OCR 的 1024 降到 896，与 Qwen2-0.5B 对齐；原文称 80M 与 LLM 文本嵌入常见的约 100M 参数相当，并说这个压缩 tokenizer 不是必需的，可换成简单 patch embedding。
3. 视觉 token 作为前缀、查询作为后缀拼接成 $n+n$ 个 token，送入 Qwen2-0.5B 的 $L$ 层 Transformer。
4. 按 Eq (1) 的 mask 做注意力：视觉 token 双向，查询因果，查询可看全部视觉 token。
5. 只取最后 $n$ 个查询输出 $\mathbf Z$；局部裁片共享 144 个查询，全局视图使用 256 个查询。
6. 各视图的查询输出拼成 $k\times144+256$ 个 token，连同 prompt 送入 3B MoE 解码器，自回归生成文本。

![图 3：DeepSeek-OCR 2 的整体架构](assets/fig3-architecture.png)

*Figure 3（原文 p5）：输入经 SAM+16× 卷积压缩成视觉 token，再由 Qwen2-0.5B 作为视觉编码器处理；只有查询输出（$n/16$）进入 DeepSeek-3B 解码器。图中 $n$ 是输入 patch 数，`2n/16` 是视觉 token 加查询的总数。图片裁剪自 arXiv v1，CC BY 4.0。*

### 注意力 mask（原文 Eq 1）

```math
\mathbf M=
\begin{bmatrix}
\mathbf 1_{m\times m} & \mathbf 0_{m\times n}\\
\mathbf 1_{n\times m} & \mathrm{LowerTri}(n)
\end{bmatrix},
\qquad n=m
```

逐项读法：左上块让视觉 token 之间全互看，保留 CLIP 式的双向全局建模；右上块为 0，视觉 token 看不到查询，保证查询是“后缀”而不是把答案提前泄漏进视觉表示；左下块全 1，每个查询都能看全部视觉 token，因此可以在任意位置“注视”；右下块是下三角，查询只能看自己和之前的查询，形成因果顺序。$n=m$ 使矩阵是 $2n\times2n$，也让查询数与视觉 token 数相等。

![图 5：DeepEncoder V2 的注意力 mask](assets/fig5-attention-mask.png)

*Figure 5（原文 p7）：左侧是 ViT 式双向 mask 与 LM 式因果 mask，右侧是拼接后的 DeepEncoder V2 mask。绿色表示可注意，白色圆圈表示自注意，粉色表示不可注意。图片裁剪自 arXiv v1，CC BY 4.0。*

### 前向传播（原文 Eq 2）

```math
\mathbf O=\mathcal D\!\left(\pi_Q\!\left(\mathcal T^{L}\!\left(\mathcal E(\mathbf I)\oplus\mathbf Q_0;\mathbf M\right)\right)\right)
```

逐项读法：$\mathcal E(\mathbf I)$ 得到 $m$ 个视觉 token，$\mathbf Q_0$ 是 $n$ 个查询嵌入，$\oplus$ 表示按序列拼接（视觉在前、查询在后）；$\mathcal T^L$ 是在 mask $\mathbf M$ 下运行的 $L$ 层 Transformer；$\pi_Q$ 取出最后 $n$ 个位置（即查询输出 $\mathbf Z=\mathbf X_{m+1:m+n}$）；$\mathcal D$ 是语言解码器。原文把输出 logits 写成 $\mathbf O\in\mathbb R^{n\times\vert\mathcal V\vert}$，其中 $n$ 是查询数；按自回归解码，实际输出长度是可变的，这一处记号并不严格（本笔记理解，原文未解释）。

### token 数量与多裁片

原文 §3.2.3 给出查询数的计算：

```math
n=\frac{W\times H}{16^2\times16},
\qquad
T_{\mathrm{LLM}}=k\times144+256
```

逐项读法：$16^2$ 是 patch 面积，再乘 16 是卷积压缩倍数；1024×1024 的全局视图得到 $1024^2/(256\times16)=256$ 个查询，768×768 的局部裁片得到 $768^2/(256\times16)=144$ 个查询。$k$ 个局部裁片加一个全局视图，合计 $k\times144+256$，范围 256–1120。

| 视图 | 分辨率 | 压缩前 patch 数 | 视觉 token $m$ | 查询 $n$ |
| --- | --- | ---: | ---: | ---: |
| 全局 | 1024×1024 | 4096 | 256 | 256 |
| 每个局部裁片 | 768×768 | 2304 | 144 | 144 |

原文未展开 $k$ 的具体选取规则（只说明宽高都小于 768 时不切、$k\le6$），也未说明各视图查询输出拼接时的先后顺序与位置编码；这些属于实现细节，论文未给。

原文还报告了一个负结果：把编码器换成 mBART 式 cross-attention 编码器-解码器结构时训练不收敛；作者推测原因是视觉 token 被隔离在独立编码器中、交互不足，而前缀拼接让视觉 token 在每一层都参与。这个对照只有定性描述，原文未给收敛曲线或数字。

### 解码器与训练

解码器沿用 DeepSeek-OCR：3B 参数的 DeepSeekMoE，约 500M 激活参数；Figure 3 标注为 `MOE-A570M`，与正文的“约 500M”有少量出入。训练分三阶段：

1. **编码器预训练**：用轻量解码器做 next-token prediction，联合训练 DeepEncoder V2（tokenizer + LLM 式编码器）与轻量解码器；两个 dataloader 分别用 768×768 和 1024×1024，tokenizer 从 DeepEncoder 初始化，编码器从 Qwen2-0.5B-base 初始化。AdamW + cosine，学习率 1e-4→1e-6，160 张 A100（20 节点×8 卡），batch 640，40k 迭代，8K 序列打包，约 1 亿图文对；预训练后只保留编码器参数。
2. **查询增强**：冻结 SAM+卷积 tokenizer，联合优化 LLM 式编码器与解码器；用多裁片把两个分辨率统一到一个 dataloader。4 段流水并行：tokenizer 在 PP0，编码器在 PP1，解码器在 PP2/PP3 各 6 层（合计 12 层，按原文推算）；160 张 40GB GPU，40 个数据并行副本（每副本 4 卡），global batch 1280，学习率 5e-5→1e-6，15k 迭代。
3. **继续训练 LLM**：冻结全部 DeepEncoder V2 参数，只更新 LLM；原文称同 global batch 下训练速度翻倍以上；学习率 1e-6→5e-8，20k 迭代。

数据沿用 DeepSeek-OCR 的 OCR 1.0、OCR 2.0 与 general vision；v2 的 OCR 数据占比为 80%（前作 DeepSeek-OCR 为 OCR 70%、general vision 20%、text-only 10%）。OCR 1.0 按文本/公式/表格 3:1:1 平衡采样，并把“figure caption”与“figure title”等语义相近的布局标签合并。作者认为这些差异很小，因此把 DeepSeek-OCR 当作有效基线。

---

## 主要结果

下表把原文 Table 1、Table 2、Table 4 的对应单元格并在一起，便于对照；每行标注来源，不是任何单张原表的完整转写。V-token max 是每页视觉 token 上限（越低越省）。Table 1 的 Overall 是分数（越高越好），Table 2 的 Overall Edit 是编辑距离（越低越好），原文未给两者的换算关系；Formula CDM 与 Formula Edit、Table TEDs/TEDSs 与 Table Edit 也是不同指标，不能混用。原文 Table 1 caption 还注明：除 DeepSeek-OCR 与 DeepSeek-OCR 2 外，其余模型结果来自 OmniDocBench 仓库；不同评测 harness 的可比性原文未讨论。

| 指标（来源） | DeepSeek-OCR | DeepSeek-OCR 2 | 变化 |
| --- | ---: | ---: | ---: |
| Overall ↑（Table 1） | 87.36 | 91.09 | +3.73 |
| V-token max ↓（Table 1） | 1156 | 1120 | −36 |
| Overall Edit ↓（Table 2） | 0.129 | 0.100 | −0.029 |
| Text Edit ↓（Table 2） | 0.073 | 0.048 | −0.025 |
| Formula Edit ↓（Table 2） | 0.236 | 0.198 | −0.038 |
| Formula CDM ↑（Table 1） | 84.14 | 90.31 | +6.17 |
| Table Edit ↓（Table 2） | 0.123 | 0.096 | −0.027 |
| Table TEDs ↑（Table 1） | 85.25 | 87.75 | +2.50 |
| Table TEDSs ↑（Table 1） | 89.01 | 92.06 | +3.05 |
| R-order Edit ↓（Table 1/2） | 0.085 | 0.057 | −0.028 |
| 在线图像重复率 ↓（Table 4） | 6.25% | 4.17% | −2.08 pp |
| PDF 重复率 ↓（Table 4） | 3.69% | 2.88% | −0.81 pp |

- **总分提升但并非榜首**：Overall 从 87.36 升到 91.09（+3.73 个百分点，相对提升约 4.3%，本笔记复算）。Table 1 中 PaddleOCR-VL 为 92.86，高于 DeepSeek-OCR 2；PaddleOCR-VL 属于 pipeline 组、表中 V-token 为 “-”，难以确认是否同等压缩条件（本笔记判断）。列出的所有端到端模型中，DeepSeek-OCR 2 的 91.09 最高，高于 Qwen3-VL-235B 的 89.15、dots.ocr 的 88.41、Gemini-2.5 Pro 的 88.03。
- **阅读顺序改善最直接**：R-order ED 从 0.085 降到 0.057（相对下降约 32.9%，本笔记复算），Table 3 的 9 类文档全部下降，例如 PPT 0.052→0.025、Newspaper 0.217→0.176、Note 0.089→0.035。这是“编码器在排序”最贴近的证据，但它仍是输出层指标，不是对查询顺序的直接观测。
- **文本识别并非全面更好**：Table 3 中 9 类里有 7 类文本 ED 下降，但 Book 从 0.022 升到 0.033、Newspaper 从 0.131 升到 0.139；作者只点出报纸，归因于更低的 token 上限和训练集中只有 25 万条报纸相关样本。
- **同预算对比**：Table 2 中 Gemini-3 Pro 在相同的 1120 token 上限下 Overall Edit 为 0.115，Seed-1.8 在 5120 下为 0.106，DeepSeek-OCR 2 为 0.100。Gemini-3 Pro 与 Seed-1.8 只报告 Overall Edit，未给分项；不同模型的 tokenizer 与感知方式也不同。在本笔记看来，这说明相同 1120 token 上限下 DeepSeek-OCR 2 的 Overall Edit 更低，但不是严格的同架构消融。
- **生产重复率**：在线用户图像从 6.25% 降到 4.17%，PDF 数据生产从 3.69% 降到 2.88%。生产环境没有 ground truth，重复率只是可观测的代理指标，不能覆盖漏识别、错识别等错误；原文也未给样本量与统计区间。
- **效率未量化**：论文称保留了图像压缩比与解码效率，但正文未给 tokens/s、延迟、FLOPs 或显存数字；官方仓库 README 称 PDF 并发推理“on-par speed with DeepSeek-OCR”，这是仓库自述，不是论文中的测量。

---

## 边界与局限

### 作者明确承认的

- **2D 推理仍是长期目标**：编码器负责阅读逻辑、解码器负责任务推理，这个两级级联只是起点；要支持多次复查与多跳重排，可能需要比原始视觉 token 更长的 causal flow token 序列（§6.1）。
- **报纸类偏弱**：更低的 token 上限可能影响文字极密的报纸，且训练数据中报纸样本只有约 25 万条；作者提出的改进方向是增加局部裁片与数据（§5.2）。
- **只验证了文档 OCR**：通用视觉推理和其他模态（音频、文本压缩等）都留作未来工作（§6、§7）。

### 读者根据证据补充的判断

- **比较存在多重混杂**：相比 DeepSeek-OCR，DeepSeek-OCR 2 同时换了编码器（CLIP 300M → Qwen2 500M）、改了数据采样（OCR 80%、3:1:1、标签合并）和训练流程；论文未报告“只换 mask”或“只换初始化”的消融，因此 3.73 个百分点的提升不能全部归因于因果查询。
- **mBART 对照只有定性描述**：原文说 cross-attention 版本训练不收敛，但未给收敛曲线、失败率或超参搜索记录；这支持“这套训练里前缀拼接能跑通”，不足以证明它普遍优于 cross-attention。
- **没有直接证据表明查询顺序等于人的阅读顺序**：论文未提供查询注意力的可视化，也未提供查询输出与版面区域对应关系的探测；R-order ED 是输出层指标，编码器也可能只是提供了更好的特征，而非真的“按语义重排”。
- **“重排”是隐式的**：查询看全部视觉 token，模型不输出排列；如果读者把“reorder”理解成对 token 做显式排序，会高估机制的透明度。
- **token 预算比较不完整**：Table 1 中多数基线的 V-token max 是 “-”“>6000” 或 “>7000”；Table 2 的 Gemini-3 Pro 也是 1120，Table 1 的 Gemini-2.5 Pro 则未报告上限。因此“最小上限”只在已报告预算的行里成立，且 1120 只比 1156 少 36 个 token（约 3.1%，本笔记复算），压缩比本身没有数量级变化。
- **单一基准、缺少重复与误差**：带 ground truth 的基准只有 OmniDocBench v1.5；未说明是否多次运行，也未给方差或置信区间；生产重复率未给样本量，也未见人工评估。
- **成本没有端到端核算**：作者称 Qwen2-0.5B（500M）与 CLIP ViT（300M）在计算开销上可比、未引入过多开销；但每个视图的编码器要处理 $n+n$ 个 token，端到端成本是否不变仍需实测（本笔记判断）。论文所谓“保留解码效率”只对应解码器输入长度，不能推出端到端更快。
- **记号与口径有几处不严谨**：Eq (2) 的输出形状与变长自回归不一致；Table 1 的 Overall 分数与 Table 2 的 Overall Edit 未给换算说明；Table 1 表头把 R-order Edit 的方向标成 ↑，与“编辑距离越低越好”及差异行的 ↓ 相反。

---

## 与其他工作的关系

- **DeepSeek-OCR（本仓库 00116）**：直接前作。tokenizer、3B MoE 解码器、数据来源与训练配方大体沿用；二代把 CLIP 换成 Qwen2-0.5B，并把局部裁片从 640×640/100 token 改为 768×768/144 token、最大裁片数从 9 降到 6，最大 token 数从 1156 降到 1120。参见 [DeepSeek-OCR 笔记](../2510.18234-v1-deepseek-ocr/note.md)。
- **DETR / BLIP-2 Q-former**：可学习查询的两条来源。DETR 用 100 个 object query 做检测，Q-former 用 32 个 query 做视觉压缩；两者的查询间都是双向注意，本文改成因果注意，使查询索引本身成为顺序。
- **Qwen2-0.5B**：编码器初始化与隐藏维度 896 的来源；论文未展开层数、是否改 RoPE 等细节。
- **DeepSeek-V2 / V3**：解码器 DeepSeekMoE 的结构基础，本仓库已有 [V2 笔记](../2405.04434-v5-deepseek-v2/note.md) 与 [V3 笔记](../2412.19437-v2-deepseek-v3/note.md)。
- **Gemini-3 Pro**：1120 token 预算的参照，也是 Table 2 的同预算对比对象。
