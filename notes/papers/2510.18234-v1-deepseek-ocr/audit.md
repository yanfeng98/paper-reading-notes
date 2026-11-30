# DeepSeek-OCR — 复核档案

> 本文件是维护性档案，不参与站点构建；读者版正文见同目录 `note.md`。

## 来源与版本

- **标题**：DeepSeek-OCR: Contexts Optical Compression。
- **作者 / 机构**：Haoran Wei、Yaofeng Sun、Yukun Li（3 人）；DeepSeek-AI。原文未标共同一作、核心贡献者或通讯作者。
- **官方入口**：<https://arxiv.org/abs/2510.18234v1>；提交历史只有 v1（2025-10-21 02:41:44 UTC），Subjects 为 cs.CV。
- **公开版本关系**：2026-11-30 按标题检索 arXiv，另发现独立后续工作 [DeepSeek-OCR 2: Visual Causal Flow](https://arxiv.org/abs/2601.20552v1)（2026-01-28）；它不是 2510.18234 的新版本，本次未获取或比较其正文。
- **许可**：arXiv 页面为 CC BY 4.0。
- **官方 PDF**：<https://arxiv.org/pdf/2510.18234v1>；22 页 / 7,631,170 B / sha256 `a7297788968f8ad9ed21bcd273110814e4889efbbc99bfea86dca12205797a90`。
- **HTML**：<https://arxiv.org/html/2510.18234v1>；241,771 B / sha256 `9c1447f927f2a2e77f047c9fcf3180b4c47486c18f44e33011ae4d064c9e6010`。
- **镜像加速**：官方 PDF 下载慢时使用 `https://pdfs.assets.alphaxiv.org/2510.18234v1.pdf`；镜像大小与官方一致，且三段 65,536 B Range 请求逐字节相同。官方完整文件随后下载完成，sha256 与镜像完全一致。
- **清单编号**：00116。README 编号列指向上游 `paper-is-all-you-need` 的 `00116-DeepSeek-OCR.pdf`；git blob SHA 为 `d58d22bcc8f65c62cb0865c540d2b2db45b240e9`，7,738,845 B / sha256 `985280f3c9fbba1f2b681de55fb593f70fb9cf3de51740f592508948fe781aa1`。上游也是 22 页，逐页规范化文本与官方 v1 完全一致；字节不同，100 dpi 渲染的少量差异来自水印/划线层。判定为同版重导出，本笔记数字仍以官方 v1 为准。
- **阅读日期**：2026-11-30。

## 阅读范围与核对手段

- 全文 22 页：已抽取并阅读正文、表 1–4、图 1–13 的图注与相关图体；公式 (1)、(2) 回 PDF 渲染页核对。
- 关键页渲染：p1、p3–p12、p19、p22 以 150/220 dpi 渲染；p13–p18 以 150 dpi 渲染并合成联系表，确认图 7–12 是定性示例而非定量曲线。
- p1、p5、p11 另以 400 dpi 渲染；Figure 1(a) 与 Figure 3 从 PDF 裁剪进笔记。
- Table 1（p6）、Table 2（p10）、Table 3（p11）、Table 4（p12）均在渲染页逐格核对；Table 3 的 26 个数据行单独计数，排除三个组标签行与表头。
- 未运行模型、vLLM、训练或微调；未复现实验与吞吐。

**核对凭据**

- Figure 1(a)：PDF p1，clip `(74,488,296,670)` pt，400 dpi，成品 1234×1012 px；与 HTML 原图 <https://arxiv.org/html/2510.18234v1/precision_compression_chart.svg> 交叉核对。图中 900–1000 档 64-token 标签为 85.8%，Table 2 为 85.9%；1100–1200 档图中 76.3%，表为 76.4%。正文数字以 Table 2 为准。
- Figure 3：PDF p5，clip `(70,88,526,211)` pt，400 dpi，成品 2535×685 px；与 HTML 原图 <https://arxiv.org/html/2510.18234v1/1.png> 交叉核对。确认 Input、SAM、Conv 16x、vision tokens、CLIP、Prompt、Decoder、Output 与 low-activation 标注均在框内。
- 资产 sha256：`fig1a-compression.png` = `eb34199a8993f9a88632248c028ecab8dff3725110b79388243b8c1781be5b2f`；`fig3-architecture.png` = `6f63df2d1cedaddc70d0030fef49948d4aa88bec72bf3a755d7c41743764118f`。
- Table 2 共 7 个数据行，Pages 合计 100；Table 3 共 26 个数据行；Table 4 共 6 个模式行、9 个文档类型 + Overall。
- 否定性检查：PDF 文本检索 `latency`、`FLOPs` 无命中；`needle-in-a-haystack` 只在 §6 作为 future work 出现；`SFT` 与 `not a chatbot` 在 Figure 12 图注/§4.3.3 出现。未把“未检索到”改写成“作者明确否认”。

## 复核记录

**2026-11-30 第一轮（原文 → 笔记）**

- **版本**：abs 页确认只有 v1，未把 2026 年的仓库更新误当成论文新版。
- **压缩数字**：摘要的“97% / 60%”回表到具体区间：100 tokens 的 ≤10× 四档加权 97.1%；64 tokens 的 19.7× 档为 59.1%。
- **加权口径**：97.1% 与 90.8% 均为本笔记按 Table 2 的 Pages 列加权复算；100 tokens 全 100 页加权为 95.5%，不能把 97% 写成全表平均。
- **模式 token 数**：区分名义 token 与 valid token；Base 256(182)、Large 400(285)。Gundam/Gundam-M 的 Table 3 token 数是每页平均值，不是固定常数。
- **符号冲突**：Table 1/§3.2.2 的 $n$ 是瓦片数，Eq (2) 的 $n$ 是 vision token 数；正文用 $n_{\mathrm{tile}}$ 消歧。
- **表格节选**：Table 3 原表 26 行，正文摘 9 行、省略 17 行，并逐项列出省略模型。
- **Figure 1(a)**：图中个别标签与 Table 2 有 0.1 pp 舍入差，正文统一采用表值。
- **吞吐**：33M 页/天 ÷ 160 卡 = 206,250 页/卡/天，与摘要 200k+ 一致；明确这是均分复算，不是论文给出的单卡测量细节。
- **OmniDocBench**：Small 对 GOT、Gundam 对 MinerU2.0 的优势都限定为 overall 编辑距离；没有外推为所有分项全面领先。
- **Gundam-M**：保留 200 dpi 与 continued training 的混淆因素，没有当作低分辨率模式的纯 token 消融。
- **OCR 2.0**：图 7–10 只作为定性示例，未写成定量 benchmark 结果。
- **模型定位**：保留“无 SFT、不是 chatbot、部分能力需 completion prompt”的原文限定。

**2026-11-30 第二轮（独立审计）**

确认并修复：

- **细粒度数据规模**：把“每种语言 2M”改为“中文、英文各 2M 页”，避免误读为约 100 种语言各 2M。
- **MoE 补充公式**：补上 routed-expert 门控权重 $g_i(x)$，并明确这是本笔记简化示意，不是原文公式。
- **future work 归属**：作者明确列出的 interleaved pretraining / NIAH 与本笔记判断的未验证范围分开陈述。
- **Table 3 口径**：把“所有数值均为 edit distance”收窄为“英文/中文 overall 列”。
- **核心摘要条件**：19.7× / 59.1% 补上 64 vision tokens 条件。
- **Table 3 组标签**：排除的组标签行从两个改为三个；26/9/17 数据行结论不变。
- **文档类型解读**：把“救回密集复杂版面”标为本笔记解读，不写成作者因果结论。

独立审计同时确认：元数据、Eq (1)/(2)、Table 1–4、26/9/17 行计数、Gundam-M 200 dpi、valid tokens、MoE 6/64+2、两阶段冻结与 PP 配置、97.1%/90.8%/8.5×/206250 等复算均无误；两张 PNG 与 PDF 指定裁剪逐像素差为 0。

**2026-11-30 第三轮（正式 check-paper-note 复核）**

- **基准与快照**：重新获取官方 PDF/HTML；PDF 22 页 / 7,631,170 B / sha256 `a7297788968f8ad9ed21bcd273110814e4889efbbc99bfea86dca12205797a90`，HTML 241,771 B / sha256 `9c1447f927f2a2e77f047c9fcf3180b4c47486c18f44e33011ae4d064c9e6010`，均与笔记记录一致。复核前快照：`note.md` md5 `fb6c0a7f6133d0852fbbb31bbed27608`，`audit.md` md5 `8385769e914d4d4a9977933fb45dd0dd`。
- **上游与公开版本**：重新获取上游 git blob，22 页规范化文本仍与官方 v1 完全一致；arXiv 标题检索确认 2510.18234 仍只有 v1，DeepSeek-OCR 2（2601.20552）是独立后续工作，不是本篇新版本。
- **图像复核**：从新 PDF 按原 clip 重裁 Figure 1(a)/3，尺寸与仓库资产一致，逐像素差为 0。
- **独立审计结果**：0 个高严重度、2 个中严重度、4 个低严重度；无硬性数字、公式或引用错误。主 agent 逐条回原文复验后修复：
  - OCR 1.0 的 2M 细粒度标注改为 30M PDF 的标注子集，600K 样本与额外 3M Word/场景 OCR 分开；
  - 阶段 1 补上 compact language model，并注明原文未给规模/冻结细节；
  - 补明 Figure 3 的 $n$ 是压缩前 patch token 数、Eq (2) 的 $n$ 是压缩后 vision token 数；
  - deep parsing 补上 secondary model calls；
  - Fox 压缩实验补上 without-layout prompt `<image>\nFree OCR.`；
  - Figure 1(b) 的读图注意补上断轴、右移 token 更少与纵轴倒序。
- **主 agent 自修**：压缩比公式统一使用已定义的 $T_{\mathrm{vision}}$；把“内容难度影响精度”改为作者实际提到的布局复杂度与低分辨率模糊，并在改动点复核时进一步保留“可能原因”的情态，不写成确定性因果。
- **改动点复审**：独立复核确认其余 8 项通过；唯一剩余问题是“都会影响”过强，已改为“可能原因”，随后单独复查通过。
- **未采纳的审计建议**：独立审计把 Figure 1(b) 横轴称为对数轴；主 agent 检查 PDF 刻度坐标后确认左段 7000→2000、右段 1000→100 为断开的线性刻度，因此只补方向，不写“对数”。
- **未核实项**：Hugging Face 本次直连超时，模型卡字段未重新核验；DeepSeek-OCR 2 正文未获取/未比较；未运行模型或复现实验。
- **A–I 覆盖**：A 元数据/版本/README/上游关系；B Table 1–4 与全部复算；C Eq (1)/(2)、符号表与补充公式；D 全部显式章节/图表/页码；E 声称 vs 证据与否定断言；F Figure 1(a)/(b)、3、4、13；G 实验条件/数据范围/成本遗漏；H 内部一致性、本地链接、图片与表格；I 方法自足。图 7–12 本轮按图注与正文核对定性归属，未逐图做定量读数。

## 原文自身的表述张力与读图注意

| 位置 | 表述 | 读法 |
| --- | --- | --- |
| 摘要 / §4.1 | “within 10× ... 97%” | 对应 100 tokens、6.7×–9.7× 的 77 页；不是所有页面、所有模式的统一精度 |
| 摘要 / §1 | “20× ... about 60%” | Table 2 最接近 20× 的一档是 19.7× / 59.1% |
| §4.1 | “does not bring any overhead” | 只针对已使用 VLM 基础设施的情形；论文没有测文本渲染、encoder、prompt、输出与纯文本基线的端到端成本 |
| §4.1 | 输出格式不匹配 Fox，实际性能会更高 | 作者没有给格式校正后的分数，不能把“会更高”写成已测结果 |
| §4.2 | Large “on-par with state-of-the-arts” | 只在部分 overall 口径接近；并非所有语言/分项都达到表内最优 |
| §4.2 | Gundam “outperforms MinerU2.0” | English/Chinese overall 成立；token 统计与模型类型不同，不能当成严格等算力对比 |
| Figure 1 图注 / §1 | “state-of-the-art ... fewest vision tokens” | 是 token–accuracy Pareto 描述；Tiny 的 64 tokens 并非最高精度，Gundam-M 也并非所有分项最优 |
| §5 | “theoretically unlimited context architectures” | 属于展望，不是已验证能力；同节承认 early-stage |
| §6 | OCR alone is insufficient | 直接限制“光学上下文压缩”结论；后续 NIAH 与 interleaved pretraining 尚未完成 |
| §3.2.2 / §3.5 | `Gundam-master`；Table 1/3 写 `Gundam-M` | 同一模式的不同写法；笔记统一为 Gundam-M，并保留原文命名差异 |
| Table 3 | `†200dpi` 只标在 dots.ocr 与 Gundam-M | 不能把 Gundam-M 与未插值模式当作完全同预处理比较 |

**读图注意**

- Figure 1(a) 的左轴是 Precision，右轴是 Compression；点和柱不是同一口径，不能把点的高度当精度。
- Figure 1(b) 是 token–edit-distance 散点：横轴为平均 vision tokens，采用断开的线性刻度（左段 7000→2000，右段 1000→100），右移表示 token 更少；纵轴为 overall edit distance 且倒序，越向上数值越小。它适合看取舍，不适合替代 Table 3 的分项数字。
- Figure 4 是输入处理示意，瓦片数与尺寸关系按 Table 1 与正文读，不从示意图块长反推实际 token 数。
- Figure 13 是“遗忘”机制示意，没有给出保留率、检索曲线或生物记忆曲线的拟合。

## 工程实现与外部资料

### 官方仓库（核对日期 2026-11-30）

- 仓库：<https://github.com/deepseek-ai/DeepSeek-OCR>；默认分支 `main`，MIT License。
- 创建：2025-10-17；最后 push：2026-01-27；HEAD：`09eaf526153e7a01ed16c9dea8c96282aaea29c0`（README 增加 DeepSeek-OCR2 release info）。
- README 未写 `DeepEncoder` / `DeepSeek3B-MoE-A570M`；结构说明应引用论文，不应归给 README。
- 当前 README 列出的开源模式为 Tiny/Small/Base/Large/Gundam，未列 Gundam-M；论文 Table 1 包含 Gundam-M。
- 推理入口同时提供 vLLM 与 Transformers。README 称 2025-10-23 起获 upstream vLLM 支持；当前 vLLM 文档与 `deepseek_ocr.py` 实现文件存在，但本次未启动验证。
- README 的 `~2500 tokens/s (an A100-40G)` 是推理运行说明，缺 batch/文档/精度/延迟统计口径；不能与论文的 pages/day 或训练 tokens/day 混用。
- Hugging Face 官方模型页公开权重，首轮检索到的模型卡字段记录约 3.336B BF16 参数、权重文件约 6.67 GB；2026-11-30 本次正式复核直连 Hugging Face 超时，未重新核验这些字段，也未下载权重或复算权重哈希。6.67 GB 是权重大小，不是推理显存。
- 官方 GitHub 在 HEAD 的递归文件树中只有推理/评测脚本，没有训练或微调脚本；论文 §3.5 的训练流程不等于训练代码已发布。
- 项目页 <https://deepseek-ocr.github.io/> 当前 404，无法核对历史项目页与 README 的口径差异。

### 部署时的注意点（读者判断）

- 先按文档类型选模式：普通书页/幻灯片可用 Small/Base；报纸、密集小字文档更需要 Gundam/Gundam-M。
- 若目标是 OCR 数据生产，pages/day 必须在固定页面尺寸、DPI、prompt、输出长度与并发下复测。
- 若目标是长上下文压缩，需要额外测渲染成本、vision encoder FLOPs、解码延迟、压缩历史的检索/推理质量；论文这些指标缺失。
- “旧上下文逐步缩小”在实现上是可控的，但如何决定缩放 schedule、何时触发重新渲染、如何保留关键事实，论文均未给出。

## 实验与证据细节

### Table 2：Fox 压缩实验（完整 7 行）

| Text Tokens | 64-token Precision | 64-token Compression | 100-token Precision | 100-token Compression | Pages |
| --- | ---: | ---: | ---: | ---: | ---: |
| 600–700 | 96.5% | 10.5× | 98.5% | 6.7× | 7 |
| 700–800 | 93.8% | 11.8× | 97.3% | 7.5× | 28 |
| 800–900 | 83.8% | 13.2× | 96.8% | 8.5× | 28 |
| 900–1000 | 85.9% | 15.1× | 96.8% | 9.7× | 14 |
| 1000–1100 | 79.3% | 16.5× | 91.5% | 10.6× | 11 |
| 1100–1200 | 76.4% | 17.7× | 89.8% | 11.3× | 8 |
| 1200–1300 | 59.1% | 19.7× | 87.1% | 12.6× | 4 |

复算：100 tokens 的前四档共 77 页，加权 precision 97.136%；10–12× 的两档共 19 页，加权 90.784%；全 100 页加权 95.528%。

### Table 3：OmniDocBench 的读数边界

- 原表 26 个数据行：6 个 pipeline 行、14 个 end-to-end 基线行、6 个 DeepSeek-OCR 模式行。
- 正文摘录 9 行；省略 17 行已在 `note.md` 逐项列出。
- GOT-OCR2.0：256 tokens，English overall 0.287，Chinese overall 0.411。
- Small：100 tokens，0.221 / 0.284；对 GOT 的 overall 优势成立，但 formula/table 等分项不全面领先。
- Gundam：795 tokens，0.127 / 0.181；MinerU2.0 为 6790 tokens、0.133 / 0.238。
- Gundam-M†200dpi：1853 tokens，0.123 / 0.157，是表中 English/Chinese overall 最小值；但 200 dpi 与 continued training 是额外变量。
- Table 3 的 Tokens 是每页平均 vision token 数；DeepSeek Base/Large 括号内为 valid tokens。

### Table 4：文档类型差异（完整 6 行）

| Mode | Book | Slides | Financial Report | Textbook | Exam Paper | Magazine | Academic Papers | Notes | Newspaper | Overall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Tiny | 0.147 | 0.116 | 0.207 | 0.173 | 0.294 | 0.201 | 0.395 | 0.297 | 0.940 | 0.320 |
| Small | 0.085 | 0.111 | 0.079 | 0.147 | 0.171 | 0.107 | 0.131 | 0.187 | 0.744 | 0.205 |
| Base | 0.037 | 0.080 | 0.027 | 0.100 | 0.130 | 0.073 | 0.052 | 0.176 | 0.645 | 0.156 |
| Large | 0.038 | 0.108 | 0.022 | 0.084 | 0.109 | 0.060 | 0.053 | 0.155 | 0.353 | 0.117 |
| Gundam | 0.035 | 0.085 | 0.289 | 0.095 | 0.094 | 0.059 | 0.039 | 0.153 | 0.122 | 0.083 |
| Gundam-M | 0.052 | 0.090 | 0.034 | 0.091 | 0.079 | 0.079 | 0.048 | 0.100 | 0.099 | 0.077 |

- Overall 不是 9 个类型值的简单算术平均；可能按页面/样本量加权，原文未给权重。
- Gundam 的 Financial Report 0.289 高于 Base/Large，说明增加 token 不保证每类单调改善；不能写成“token 越多越好”。
- Newspaper 是最能体现高分辨率价值的类型：0.940 → 0.744 → 0.645 → 0.353 → 0.122 → 0.099。

## 局限与待确认（完整版）

- **任务范围**：压缩实验仅 100 页英文、600–1300 tokens；没有多语言压缩、超长文档、跨页文档或任意文本实验。
- **指标定义**：Fox 的 Precision 没有严格公式；格式差异会使数字偏低，但校正幅度未量化。
- **因果分离**：Tiny/Small 同时改变 token 数与像素分辨率，无法单独归因于 token 压缩。
- **系统成本**：没有 latency、FLOPs、峰值显存、渲染成本或与纯文本 LLM 的端到端对比。
- **上下文能力**：没有 NIAH、长对话 QA、检索、推理或 memory retention 实验。
- **遗忘机制**：只有示意与讨论，没有 schedule、保留率或下游任务曲线。
- **统计**：没有随机种子、误差棒或重复次数；Table 3/4 的小差距是否显著未知。
- **预处理混淆**：Gundam-M 使用 200 dpi 且经过 continued training；与其他模式的比较不是单变量消融。
- **模型定位**：无 SFT、不是 chatbot；general vision 数据只占 20%，不能当成通用 VLM 评测。
- **吞吐复现**：200k+ 页/天与 33M 页/天缺 batch、DPI、页面尺寸、输出长度与并发配置。
- **代码边界**：官方仓库公开推理与权重，但 HEAD 未见训练/微调脚本；本次未运行任何代码。
- **上游归档**：00116 上游 PDF 与官方大小/哈希不同，但 22 页逐页规范化文本一致，判定为同版重导出；本笔记的所有数字均来自官方 v1。

## 与本仓库其他条目的关系

- **DeepSeek-V2（00236，[笔记](../2405.04434-v5-deepseek-v2/note.md)）**：DeepSeekMoE 的结构来源之一；DeepSeek-OCR 的 decoder 复用这条路线。
- **DeepSeek-V3（00042，[笔记](../2412.19437-v2-deepseek-v3/note.md)）**：与 V2 一起被原文引用为 DeepSeekMoE 基础；不是 OCR 编码器的来源。
- **DeepSeek-VL2**：general vision 数据组织方式的来源，但 DeepSeek-OCR 只保留接口。
- **Vary / SAM / CLIP / GOT-OCR2.0 / OneChart / Slow Perception**：分别对应 token 压缩器、视觉感知、全局知识、OCR 2.0、图表数据与几何数据；本笔记已在方法节就地解释，不要求读者先读这些论文。

## 一句话取舍 / 一页速查

DeepSeek-OCR 最适合当作**高 token 效率的文档 OCR 与数据生产工具**；如果你关心的是长上下文，它提供的是一个有希望的表示方向，而不是可直接替换文本 memory 的成熟方案。真正部署前，必须补上系统成本与压缩历史的下游评测。

| 项 | 数值 / 结论 |
| --- | --- |
| DeepEncoder | 约 380M：80M SAM-base + 300M CLIP-large + 16× Conv |
| Decoder | 约 3B MoE；64 routed 中激活 6 + 2 shared；约 570M active |
| Fox ≤10× | 100 tokens，77 页加权约 97.1% precision |
| Fox 接近 20× | 64 tokens，19.7× / 59.1% |
| Small vs GOT | 100 vs 256 tokens；overall ED 更低 |
| Gundam vs MinerU2.0 | 795 vs 6790 tokens；overall ED 更低 |
| Gundam-M | 1853 tokens + 200 dpi；Table 3 overall 最优 |
| 生产吞吐 | 200k+ 页/天/卡；33M 页/天/160 卡（作者报告） |
| 未验证 | 长上下文推理、NIAH、端到端成本、遗忘曲线 |

## 迁移索引

2026-11-30 新建读者版与复核档案；无旧笔记迁移。Table 2/4 全表、工程仓库核对、版本与读图凭据从首轮起即放在本文件，不随站点发布。
