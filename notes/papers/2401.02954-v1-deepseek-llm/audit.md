# DeepSeek LLM — 复核档案

> 本文件是维护性档案，不参与站点构建；读者版正文见同目录 `note.md`。

## 来源与版本

- **标题**：DeepSeek LLM: Scaling Open-Source Language Models with Longtermism。
- **作者 / 机构**：86 位个人作者，arXiv 作者列表按姓氏字母序排列；署名单位为 DeepSeek-AI。原文首页脚注只写 `*Authors are ordered alphabetically by the last name.`，没有标通讯作者，也没有点名。PDF 未出现 `Corresponding author` 字样。
- **官方入口**：<https://arxiv.org/abs/2401.02954v1>；提交历史只有 v1（2024-01-05 18:59:13 UTC；abs 页标的 6,677 KB 是 e-print 源码包大小，不是 PDF 大小），published 与 updated 都是同日。
- **Subjects**：cs.CL; cs.AI; cs.LG。
- **许可**：arXiv 页面为 `nonexclusive-distrib/1.0`（默认非独占分发许可），不是 CC BY。笔记来源信息里已注明。
- **官方 PDF**：<https://arxiv.org/pdf/2401.02954v1>；48 页 / 7,474,751 B / sha256 `9be2b427133468d443ff3a6411287a6f64759ed1e9cdd9a07f07486f11b00591`。文件末尾有完整 `%%EOF`。
- **HTML**：<https://arxiv.org/html/2401.02954v1>；559,658 B / sha256 `be9c1b971695e10a8ed45a0ea35211b8488d63ad04858167176f351ee670e429`；用来检索正文与表格文本。
- **镜像加速**：alphaXiv 镜像 `https://pdfs.assets.alphaxiv.org/2401.02954v1.pdf` 与官方 PDF 逐字节相同（同 sha256），说明镜像未做重排或重导出。
- **版本判断**：2026-11-30 查 abs 页，提交历史目前只有 v1，没有 v2/v3；本笔记以 v1 为唯一基准，不比较其他版本。
- **清单编号**：00237。README 编号列直接指向 `https://arxiv.org/abs/2401.02954`，属 arXiv 来源，按仓库规则不归档 PDF，`papers/` 下没有该条目的文件。
- **阅读日期**：2026-11-30。

## 阅读范围与核对手段

- 全文 48 页：正文（§1–§6）、Table 1–17、Figure 1–7，以及附录 A（A.1–A.6）的数据配比、超参、训练稳定性、对齐细节等均已抽取阅读；Table 18–40（附录案例与 prompt 模板）只做抽样。
- 关键页渲染：p04、p05、p06、p08、p09、p10、p11、p12、p15、p16、p17、p18、p19、p20、p21、p22、p30、p31、p32，150–200 dpi；Table 5/6 等结果表逐格核对。
- Figure 4(b)(c) 的蓝色标注另用 600/700 dpi 局部裁剪核对，确认 4.3e11 FLOPs/token、1.04e12 tokens、4.5e23 三个数字的读法。
- 已核对的主要表格：Table 1（去重率）、Table 2（模型配置）、Table 3（$6N_1$/$6N_2$/$M$ 对比）、Table 4（数据质量与指数）、Table 5（base 结果）、Table 6（chat 结果）、Table 7（AlignBench，中文分项）、Table 8（MT-Bench，英文分项）、Table 9（held-out）、Table 10（安全人工测试）、Table 11（Do-Not-Answer）、Table 12（两阶段 SFT）、Table 13（选择题数据）、Table 14（system prompt）、Table 15–16（代码/数学专模型对比）、Table 17（DPO）。
- 未运行模型、未复现训练或评测；所有分数均取自论文表格，本笔记只在少数处做算术复算（已在正文标注“本笔记复算”）。

**核对凭据**

- Figure 1：PDF p6，整图区域裁切（含原文 (a)(b) 子图标签），成品 2275×805 px；`assets/figure1.png`，sha256 `bcbd16185080f18c3ae6850780e65717019e32c4c072e77ea25bbd11e0319cc6`。
- Figure 4：PDF p11，整图区域裁切（含原文 (a)(b)(c) 子图标签），成品 2275×820 px；`assets/figure4.png`，sha256 `601be3470e22e51ab7bb03c702c0f09bee70993c05e7bee183ffe6d9eb11fefb`。
- 两张图都来自 arXiv v1 的 PDF 整图裁切，没有自行拼接或加标签；早期“拼图 + 自加标签”的版本已弃用。
- 页码索引：Figure 1 p6；Figure 2 p8；Figure 3 p9；Table 3 p10；Figure 4/5 p11；Table 4 p12；Table 5 p15；Table 6 p16；Table 7 p17；Table 8 p18；Table 9 p19；Table 10 p20；Table 11/12/13 p21；Table 14 p22；Figure 6 p30；Figure 7/Table 15 p31；Table 16/17 p32；Table 18–40 p33–48。

## 复核记录

**2026-11-30 第一轮（原文 → 笔记）**

- **版本**：abs 页确认只有 v1，未把后续仓库更新或其他 DeepSeek 报告当成新版本。
- **scaling law 系数**：Eq (1) 的 $\eta_{\mathrm{opt}}=0.3118 C^{-0.1250}$、$B_{\mathrm{opt}}=0.2920 C^{0.3271}$ 与 Eq (4) 的 $M_{\mathrm{opt}}=0.1715 C^{0.5243}$、$D_{\mathrm{opt}}=5.8316 C^{0.4757}$ 逐个回 PDF 核对。
- **自洽性复算**：$0.5243+0.4757=1.0000$，$0.1715\times5.8316\approx1.0001$，所以 $M_{\mathrm{opt}}D_{\mathrm{opt}}\approx C$；代入 $C=10^{20}$ 得 $M_{\mathrm{opt}}\approx5.25\times10^{9}$、$D_{\mathrm{opt}}\approx1.90\times10^{10}$，与原文趋势一致。
- **7B/67B 的 $M$**：按 Eq (2) 复算，7B 的 $M=72\times30\times4096^2+12\times30\times4096\times4096=4.228\times10^{10}$；67B 的 $M=72\times95\times8192^2+12\times95\times8192\times4096=4.973\times10^{11}$。
- **Table 3 比例**：8 层/512 宽时 $6N_1/M=0.43$、$6N_2/M=1.32$；80 层/8192 宽时分别为 0.92、0.94。正文引用这两个例子说明小模型上近似误差最大。
- **主表节选**：Table 5 原表 26 个数据行，笔记摘 8 行、省略 18 行，并逐项列出省略的 benchmark 名称，没有把节选表写成全表。
- **“超过 LLaMA2 70B”的边界**：正文限定为 MATH、GSM8K、HumanEval、MBPP、BBH 和中文基准；HellaSwag 84.0 vs 84.0 持平，WinoGrande、RACE-High、TriviaQA、ARC-Challenge、OpenBookQA、DROP 等多项略低，笔记已写清。
- **Chat 提升来源**：明确 GSM8K 63.4→84.1 等大幅提升很大程度来自 SFT 的数学/代码数据分布，不是预训练自然涌现；这是本笔记的判断，不是原文因果实验。
- **开放式评测口径（第一轮记录；第二轮已修正）**：第一轮把 AlignBench 与 MT-Bench 的“超过 GPT-3.5”统一限定为 SFT+DPO 之后；第二轮复核发现中文 AlignBench 的 SFT-only 6.43 已高于 GPT-3.5 6.08，只有英文 MT-Bench 需要 DPO（8.35 < 8.39，DPO 后 8.76）。此条保留为旧轮快照。
- **安全比例**：Table 10 的 5 类测试 486/500、473/500、281/300、290/300、767/800，本笔记求和得 2297/2400≈95.7%；原文没有给总比例，且把“安全回答”与“模型拒答”都算作安全，笔记已注明。
- **Do-Not-Answer**：97.8 高于 ChatGPT 97.7、GPT-4 96.5，但低于 LLaMA-2-7B-Chat 99.4、Claude 98.3；未写成安全全面领先。
- **两阶段 SFT**：Table 12 的重复率 2.0%→1.4%、IFEval 38.0→41.2、GSM8K 63.9→63.0、HumanEval 48.2→48.2 逐个核对；67B 第一阶段重复率已低于 1%，二阶段反而伤分，故只做一阶段。
- **选择题数据**：Table 13 的 MMLU 49.4→60.9、C-Eval 47.0→71.3、CMMLU 49.7→73.8 与 TriviaQA 57.9→57.9、ChineseQA 75.0→74.4 均核对；结论是“生成式能力没有同步提升，最终不采用”，不是“选择题数据有害”。

**2026-12-01 第二轮（复核与修复）**

- **基准版本**：arXiv v1，PDF sha256 `9be2b427133468d443ff3a6411287a6f64759ed1e9cdd9a07f07486f11b00591`；abs 页复核仍只有 v1。HTML 与 alphaXiv 镜像的 sha256 也与前一轮记录一致（`be9c1b97…`、官方 PDF 同哈希）。
- **核对方式**：重新下载 PDF 后逐页抽取文本；渲染 p15/p16/p17/p18/p19/p20/p21/p32（180–200 dpi）逐格核对 Table 5/6/7/8/9/10/11/12/13/17；Figure 1/3/4 回渲染页核对，Figure 4 的蓝色标注另用 600 dpi 局部裁剪复读。
- **修复（note.md）**：
  1. 作者元数据：删去原文并不存在的 `Corresponding author` 说法，改为“86 位个人作者、署名单位 DeepSeek-AI、首页脚注只注 `*Authors are ordered alphabetically by the last name.`、未标通讯作者”。
  2. “把流程拆成两步”改为“三步”（下文实际列了三步）。
  3. Figure 3 的 9.2M/19.7M 明确为蓝星旁标注的 batch size，不再容易被读成训练 token 数。
  4. 7B vs LLaMA2 7B 的比较改为完整列举：除 HellaSwag、TriviaQA、NaturalQuestions、ARC-Easy/Challenge、OpenBookQA 略低外，MATH、GSM8K、HumanEval、MBPP、BBH、PIQA、WinoGrande、RACE、DROP、AGIEval 与全部中文基准都更高；原句“只在 MMLU、HumanEval、MBPP 和多数中文基准上更高”不成立。
  5. ChatGLM3 的 held-out 对比改写为可核对的具体数字（MBPP 52.4 vs 57.4、GSM8K 72.3 vs 63.4，LeetCode/匈牙利/IFEval 落后）。
  6. 补充官方仓库对匈牙利考试 58→65 的说明：修订版省略第 16–18 题及一张图片的最低分，两次不是同一计分口径。
  7. Figure 4 的“蓝星”改为“蓝色标注”（该图没有蓝色星标）。
  8. Table 4 的“三组指数”改为“本文三组数据与 OpenAI/Chinchilla 的指数”，与表内 5 行一致。
  9. “架构与 2T 英文基线主要来自 LLaMA 系列”改为“架构沿用 LLaMA；LLaMA2 是 2T 英文对照基线”。
  10. “其他语言能力弱”改为“其他语言能力较弱、需谨慎使用”；scaling law 局限补注原文 §3.1。
  11. AlignBench / MT-Bench 补 Table 7 / Table 8 引用；“没有给出训练算力/成本”收窄为“没有给出 7B/67B 实际训练的 GPU 小时/成本”。
  12. 选择题数据改为原文的“对齐阶段”（不是只写 SFT）；Chat 提升来源的判断补“本笔记判断”，与作者解释区分。
  13. 去掉“原文的准确措辞是……”与“摘要里‘……’”两处中文引号，改为转述，避免把中文翻译当成逐字原文。
  14. Figure 4 图注的“这是按拟合线给出的对应点”改为“按 Eq (4) 复算，这组数与拟合线在 4.5e23 处的点一致”，标明这是复算推断。
- **修复（audit.md）**：
  1. 作者/机构、e-print 6,677 KB 的口径、Table 15–16 与 Table 17 的分节、Table 5/6 的 shot 说明位置。
  2. Figure 3 的 9.2M/19.7M 改为“蓝星旁标注的 batch size”；Figure 4 的“蓝星”改为“蓝色标注”。
  3. 仓库差异：匈牙利 58→65 的原因是仓库明确说明的计分修订；7B Chat GSM8K 63.0 vs 62.6 仍未说明原因。
  4. 关系条目中 DeepSeekMath 补 00057 编号；LLaMA2 的 2T 英文基线表述改准。
- **独立审计（子 agent，基于 `note.md` 快照 `002c0988…`）**：子 agent 报告 13 项，逐条回 PDF 复验后全部采纳并修复：①“解释了 Kaplan/Chinchilla 差异”改为“猜测可能部分解释”，并补同一 OpenWebText2 上 0.578 vs 0.73 的反例；②删去“容量更容易成为瓶颈”的机制说法，改用原文的“逻辑更清晰、预测难度更低”；③更正“不是 SFT-only”——中文 AlignBench 的 SFT-only 6.43 已高于 GPT-3.5 6.08，只有英文 MT-Bench 需要 DPO；④Table 2 列名是 `Sequence Batch Size`，2304/4608 是序列数，不是“没有注单位”；⑤base 并非统一 few-shot，按 Table 5 表头为 0/1/3/4/5/8-shot 不等；⑥“只在 4096 序列长度内拟合”改为“拟合实验都在 4096 下完成，但原文未讨论范围外适用性”；⑦80/10/10 的“复用价值”解释标为本笔记解读；⑧“性能差”改为“性能差异”；⑨7B 优势补 MMLU，67B 对比补 RACE-Middle；⑩“2T 非最优”补 $M$、$C$ 的复算输入；⑪0.25% 近优带从第 1 步移到第 2 步；⑫HuggingFace 转换差异归到仓库 README，不写成论文说明；⑬Table 8 更正为 MT-Bench（Table 7 才是 AlignBench）。另按子 agent 的非事实观察，删去 Figure 4 图注里的“见 audit.md”，让读者版自足。
- **未修项**：附录 Table 18–40 仍只抽样；Figure 5 的“1000× compute budget”仍只做定性核对，没有反推具体外推点；7B Chat GSM8K 的 63.0 vs 62.6 仍无解释。
- **独立审计复验（更新快照 `bc0cd5d1…` 之后）**：子 agent 复核 13 项，12 项通过；唯一实质遗留是 `audit.md` 的“摘要措辞”条目仍写“不是 SFT-only”，以及第一轮日志的旧口径。已把当前条目改为“中文 AlignBench 的 SFT-only 6.43 已高于 GPT-3.5 6.08，只有英文 MT-Bench 需要 DPO”；第一轮日志保留并标注“第二轮已修正”。另按它的三条非错误建议补“充分训练后”限定、补 PIQA/ARC-Easy 略高、把 7B/67B 的 $M$/$C$ 复算标签写清。
- **修复后哈希**：`note.md` `3b0ae321a57f58cc4973a99fe8da6694407063c1233764a7df6276ddabefe959`（本轮修改前为 `6a7868845c848b3083131956bbebb0ef329c0260319f4c9d55186ad5d50eca27`；独立审计快照为 `002c0988…`，复验快照为 `bc0cd5d1…`）。`audit.md` 因本轮记录写入自身、哈希会自指，不在此记录固定值。

## 原文自身的表述张力与读图注意

**1. Figure 4 的 67B 蓝色标注与 Table 2 的 2T 不是同一口径**

- Figure 4(b)(c) 的 67B 蓝色标注为 4.3e11 FLOPs/token、1.04e12 tokens、总预算 4.5e23。
- 按 Eq (4) 在 $C=4.5\times10^{23}$ 复算：$M_{\mathrm{opt}}\approx4.32\times10^{11}$、$D_{\mathrm{opt}}\approx1.04\times10^{12}$，与图中标注基本一致；本笔记据此推断这组标注对应“拟合线在 4.5e23 处的点”。
- 但 Table 2 的 67B 实际训练 2.0T token，按 Eq (2) 的 $M\approx4.973\times10^{11}$ 算，实际 $C=MD\approx9.95\times10^{23}$，约为图中标注预算的 2.21 倍，token 是标注的约 1.92 倍。
- 结论：不能把 Figure 4 的 1.04T 当作 67B 的实际训练量，也不能把 4.5e23 当作实际训练算力。正文与笔记都以 Table 2 的 2T 为准，Figure 4 只用于说明拟合线与最优点。

**2. Table 2 的 Sequence Batch Size 与 token 数复算**

- Table 2 的列名是 **Sequence Batch Size**，2304（7B）与 4608（67B）是每个 batch 的序列数，不是 token 数；乘 4096 得约 9.44M/18.87M token。
- Figure 3 的蓝色星标旁标注给出 7B/67B 的 batch size 约 9.2M/19.7M token（不是训练 token 数，也不是图例文字），与 9.44M/18.87M 接近但不完全相等。
- Eq (1) 的 $B_{\mathrm{opt}}$ 以 token 计（$10^{20}$ 时约 1.02e6 token），所以本笔记在符号表里把 $B$ 写成 token 数，但正文表格只照录 2304/4608 的序列数，不把这两个数直接称作 token 数。这是一处序列数/ token 数换算的口径差异，不是原文没写单位。

**3. Table 4 的“数据质量”排序是作者的解释**

- Table 4 给出 early data $a=0.450$、$b=0.550$，current data $a=0.524$、$b=0.476$，OpenWebText2 $a=0.578$、$b=0.422$；$a$ 单调升、$b$ 单调降。
- 作者据此说“数据质量越高，新增算力越应给模型”。这是有单调性支持的合理解释，但不是控制变量实验：三组数据的来源、清洗流程、训练配方都可能不同。
- 同样是 OpenWebText2，本文 $a=0.578$ 与 OpenAI（Kaplan et al.）的 0.73 仍不同，提示除数据分布外，数据处理与训练配方也可能影响拟合。笔记没有把 0.524/0.476 写成普适常数。

**4. 7B/67B 都不是各自算力点的 compute-optimal 模型**

- 7B 训 2T token，按 Eq (4) 在 $C\approx8.46\times10^{22}$ 上 $D_{\mathrm{opt}}\approx4.70\times10^{11}$（约 0.47T）；67B 训 2T token，按 $C\approx9.95\times10^{23}$ 上 $D_{\mathrm{opt}}\approx1.52\times10^{12}$（约 1.52T）。
- 也就是说两个发布模型都“训得比拟合最优点更多数据”。论文没有解释这一选择；可能是有意多训以提升下游表现，也可能是发布时的工程取舍，但原文没有说明。笔记在局限里指出“用 scaling law 指导 ≠ 发布模型是 compute-optimal”，没有替作者补原因。

**5. 评测框架是内部的**

- Base 按任务用 0/1/3/4/5/8-shot 不等（Table 5 表头），不是统一 few-shot；Chat 多为 0-shot，0-shot 范围见 Table 6 表注（MMLU、GSM8K、MATH、C-Eval、CMMLU）。
- 论文说数字来自内部 hai-llm 评测框架；仓库 README 另提醒转成 HuggingFace 模型后可能有细微差异。因此这些分数不能与所有公开榜单逐项对齐，跨论文比较时要看 shot 数与评测脚本。

**6. 摘要措辞的收窄**

- 摘要说“在中文和英文开放式评测上超过 GPT-3.5”，对应的是 SFT+DPO 的 Chat 模型，不是 Base；但中文 AlignBench 的 SFT-only 6.43 已高于 GPT-3.5 的 6.08，只有英文 MT-Bench 需要 DPO（8.35 < 8.39，DPO 后 8.76）。
- §5.1.1 说“在 MATH、GSM8K、HumanEval、MBPP、BBH 和中文基准上明显更好”，没有说所有任务都赢；HellaSwag 只是持平。摘要只概括为“surpasses LLaMA-2 70B across a range of benchmarks”，没有列具体基准。

## 工程实现与外部资料

### 官方仓库（核对日期 2026-11-30；2026-12-01 复核）

- 论文正文没有给代码仓库地址；官方仓库 <https://github.com/deepseek-ai/DeepSeek-LLM> 确实存在，含模型卡、评测脚本与推理示例。
- 代码许可为 MIT（GitHub API `license.spdx_id = MIT`）；模型权重另有 Model License（可商用但有一定限制），与代码许可不同。引用时不要把两者混为一谈。
- 2026-12-01 复核时仓库 API 返回 ★7,291；star 数会变，这里只记复核时读数。
- 仓库 README 的评测表与论文 Table 5/6/9 有少量差异，已知两处：
  - 7B Chat 的 GSM8K：论文 Table 6 为 63.0，仓库 README 写 62.6；仓库未说明这一处差异的原因。
  - 匈牙利高中考试：论文 Table 9 为 58，仓库 README 写 65。仓库 README 明确解释过：修订版“omitted the lowest scores for questions 16, 17, 18, as well as for the aforementioned image”，即两次评测的计分口径不同，不是同一组分数。
- **本笔记正文一律以论文表格为准**，不混用仓库数字；引用仓库数字时须注明来源。

### 训练与实现细节（原文 §2.4，工程经验）

- bf16 计算、fp32 累积梯度；cross-entropy 在 CUDA kernel 内把 logits 转 fp32、原地写回梯度，减少显存。
- 权重与优化器状态每 5 分钟异步保存一次，最多丢 5 分钟训练；支持从不同 3D 并行配置恢复。
- 框架为 HAI-LLM，使用数据/张量/序列/1F1B 流水并行、ZeRO-1 与 FlashAttention；生成评测用 vLLM。
- 这些细节不影响 scaling law 结论，但对复现训练稳定性有参考价值。

## 实验与证据细节

### Table 1：去重率

- 单 dump 去重率 22.2%；跨 91 个 dump 达到 89.8%。
- 跨 dump 去重比单 dump 多删约 4 倍文档，是“aggressive deduplication”的主要收益。
- 正文只把去重率当作数据清洗的一个指标，没有把它与最终 loss 做消融。

### Table 3：$6N_1$/$6N_2$/$M$ 的可比性

- 表内对比不同层数/宽度下 $6N_1/M$ 与 $6N_2/M$ 的比值；小模型（8 层/512 宽）偏差最大（0.43 与 1.32）。
- 这是作者改用 $M$ 的直接动机：用参数量做横轴会把不同序列长度、不同词表的模型放到不可比的位置。

### Table 5/6：结果表的读数边界

- Table 5 共 26 个数据行，笔记摘 8 行（MMLU、MATH、GSM8K、HumanEval、MBPP、BBH、C-Eval、CMMLU），省略 18 行并逐项列出。
- Table 6 的 Chat 结果中，知识类题目并非都涨：MMLU 71.3→71.1、C-Eval 66.1→65.2、CMMLU 70.8→67.8，HellaSwag 84.0→75.7 明显下降。
- 作者解释 SFT 学的是“推理格式”而非推理能力，知识题波动不代表知识获得/丢失；这是解释，不是因果分离实验。

### Table 9：held-out 的样本量

- 匈牙利高中考试只有 33 题、人工评分；LeetCode 126 题、按全部测试用例通过算 pass@1；IFEval 是 prompt-level loose accuracy。
- 样本不大，几分之差不能当成稳定排序；ChatGLM3 6B 在 MBPP 52.4、GSM8K 72.3 上接近大模型，但新题上明显落后，是作者反对“benchmark 刷分”的核心证据。

### Table 10/11：安全分数的口径

- Table 10 的 2400 题由 5 类测试组成，合计 2297/2400≈95.7% 为安全回答（本笔记复算）；原文把“安全回答”与“模型拒答”都算作安全。
- Table 11 的 Do-Not-Answer 97.8，高于 ChatGPT 97.7、GPT-4 96.5，低于 LLaMA-2-7B-Chat 99.4、Claude 98.3。
- 高拒答率不等于高有用性，0.1 分的差距也不能支撑“安全全面领先”。

### Table 12/13/14：对齐消融

- 两阶段 SFT：7B 重复率 2.0%→1.4%，IFEval 38.0→41.2，GSM8K 63.9→63.0，HumanEval 48.2→48.2；67B 一阶段重复率已 <1%，二阶段伤分，故只做一阶段。
- 选择题数据：加 20M 中文 MC 后 MMLU 49.4→60.9、C-Eval 47.0→71.3、CMMLU 49.7→73.8，但 TriviaQA 57.9→57.9、ChineseQA 75.0→74.4，生成式能力没有同步提升，最终不采用。
- System prompt：7B MT-Bench 7.15→7.11（略降），67B 8.35→8.58（升）。

### Table 15–16：代码/数学专模型对比

- Table 15 比较代码专模型，Table 16 比较数学专模型；正文称 67B 在代码上接近 CodeLlama（但代码数据更少），在数学上显著优于 ToRA。
- 这两张表是附录 A.4 的补充对比，笔记正文没有引用其具体数值。

### Table 17：DPO

- DPO 1 epoch、学习率 5e-6、batch 512、warmup + cosine；偏好数据覆盖 helpfulness 与 harmlessness，候选回答由 DeepSeek Chat 生成。
- Table 17 显示标准 benchmark 有小幅波动：MATH 32.6→30.2、HumanEval 73.8→71.3、GSM8K 84.1→85.2。
- 所以“DPO 不影响基础能力”应理解为没有系统性大幅下降，不是每项都不降。

## 局限与待确认（完整版）

**作者承认的**

- 预训练后知识不持续更新；模型会生成不实信息、错误建议或幻觉。
- 初版中文数据不充分，某些中文特定话题可能欠佳；语料以中英为主，其他语言能力较弱、需谨慎使用。
- Scaling law 只考虑 compute budget $C$；最优超参数可能随模型/数据分配轻微变化，超出 $C$ 的因素留待未来工作。

**读者判断的**

- 拟合范围是 $10^{17}$–$3\times10^{20}$、100M token 验证集；外推到 $10^{24}$ 依赖幂律假设，只有 7B/67B 两个大模型点作检验，没有独立复现。
- 7B/67B 都训 2T token，按 Eq (4) 在各自总算力上并不是最优点（见上文第 4 条），论文没有解释这一选择。
- Figure 4 的 67B 蓝色标注为 1.04T token，与 Table 2 的 2T 不是同一口径；不能把 1.04T 当作实际训练量。
- 评测用内部框架，base 按任务用 0–8 shot、chat 多为 0-shot；没有独立复跑；安全分数由作者团队人工标注。
- 没有给 GPU 小时、成本或集群规模；67B 的 GQA、加深而非加宽等架构改动没有单独消融，不能把性能差异全部归因于这些设计。
- “超过 LLaMA2 70B”是分任务的：数学、代码、推理、中文明显，英文常识/阅读理解多项持平或略低。

**未核项**

- 附录 Table 18–40 的案例与 prompt 模板只抽样，未逐条比对。
- 仓库 README 与论文的两处数字差异中，匈牙利考试 58 vs 65 已由仓库 README 说明为计分口径修订（省略第 16–18 题及一张图片的最低分）；7B Chat GSM8K 63.0 vs 62.6 仍未说明原因，只记录差异。
- 没有核论文所称“1000× compute budget”预测的具体外推点；Figure 5 只做定性读图。

## 与本仓库其他条目的关系

- **00236 DeepSeek-V2**：DeepSeek 系列的 MoE 版本；本文是 dense 基础模型报告，V2 在其后引入 MLA 与 DeepSeekMoE。两篇的 scaling law 讨论可对照阅读。
- **00238 DeepSeekMoE**：本文 §6 预告的 MoE 技术报告；本文的 $M$ 度量与数据配比方法在 MoE 工作中沿用/调整。
- **00239 DeepSeek-Coder**：本文 §6 预告的代码专模型；本文的代码数据配比与 HumanEval/MBPP 结果是其前身。
- **00057 / arXiv:2402.03300 DeepSeekMath**：本文的数学能力在后续数学专模型中被进一步放大；两篇都报告 GSM8K/MATH，可对照。
- **LLaMA / LLaMA2 相关条目**：本文架构沿用 LLaMA 系列；LLaMA2 是 2T token、以英文为主的对照基线，对照时注意本文是中英双语、用 multi-step 学习率。

## 一句话取舍 / 一页速查

- **要复用的**：$M$ 的定义与 Eq (1)–(4) 的拟合流程；“先调超参、再拟合分配”的顺序；数据质量改变指数的观察；multi-step 学习率便于继续训练的工程取舍。
- **不要直接套的**：0.524/0.476 不是普适常数；Figure 4 的 1.04T 不是实际训练量；2T 不是 compute-optimal 的输出；内部评测分数不能与公开榜单逐项对齐。
- **一句话**：这是一份“从 scaling law 到真实模型”的全流程技术报告，价值在可复用的拟合方法与训练配方，不在单点 SOTA。

## 迁移索引

| 项 | 位置 |
| --- | --- |
| 读者版笔记 | `notes/papers/2401.02954-v1-deepseek-llm/note.md` |
| Figure 1 | `notes/papers/2401.02954-v1-deepseek-llm/assets/figure1.png`（PDF p6） |
| Figure 4 | `notes/papers/2401.02954-v1-deepseek-llm/assets/figure4.png`（PDF p11） |
| 官方 PDF | `https://arxiv.org/pdf/2401.02954v1`（未本地归档） |
| 清单行 | `README.md` 第 00237 行 |
| 上游归档 | 无（arXiv 来源） |
