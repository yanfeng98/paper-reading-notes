# 复核档案：DeepSeek-OCR 2: Visual Causal Flow

本文件不参与站点构建；读者版见同目录 `note.md`。

## 来源与版本

| 项 | 记录 |
| --- | --- |
| 身份 | arXiv:2601.20552v1，cs.CV；提交 2026-01-28 12:46:07 UTC；submission history 只有 `[v1]` |
| 标题/作者/机构 | DeepSeek-OCR 2: Visual Causal Flow；Haoran Wei、Yaofeng Sun、Yukun Li；DeepSeek-AI |
| 许可 | arXiv abs 页 `licenses/by/4.0/`，即 CC BY 4.0；页脚未见额外版权声明 |
| 官方 PDF | 15 页、976,522 字节；sha256 `7c8aceb1dbe0845b9e1a0c5afd761925913662e2e2c4c79b482198f3e5e1a96b`；`%%EOF` 完整 |
| 获取方式 | 官方直连 600 s 超时，仅收到 85,256/976,522 字节；改用 alphaXiv 镜像 |
| 实际阅读副本 | alphaXiv 镜像 `https://pdfs.assets.alphaxiv.org/2601.20552v1.pdf`，与官方同长；用官方 Range 请求核对 3 段（0–3999、480000–483999、972522–976521）逐字节一致，HTTP 206 |
| 仓库内 PDF | `DeepSeek_OCR2_paper.pdf`（GitHub `deepseek-ai/DeepSeek-OCR-2`），15 页、921,582 字节、sha256 `fc39a9de46743676a1d88191f6dda34697b9017e4b49321b98a22e713bec4c6a`；pdfTeX 生成，2026-01-27T02:08:57Z |
| 仓库 PDF 与 arXiv v1 关系 | 逐页规范化文本比对：仅 p1 少 `arXiv:2601.20552v1 [cs.CV] 28 Jan 2026` 页边水印，其余文本一致；页数、图表号一致。正文结论以 arXiv v1 为准 |
| 上游归档 | 本仓库 00251 编号列指向 arXiv，不归档 PDF；无本地 `papers/00251-*.pdf` |
| 抓取日期 | 2026-12-12 |

备注：arXiv abs 页 e-print 大小为 696 KB，与本 PDF 的 976,522 字节不是同一口径（e-print 是源码包），不写作版本差异。

## 阅读范围与核对手段

- **正文**：p1–p15 全部读取；p1 摘要/图 1，p3 引言，p4 相关工作/图 2，p5–p7 方法/图 3–5/Eq (1)(2)，p8 数据与训练，p9–p11 评测/表 1–4/讨论，p12–p15 参考文献。
- **渲染**：p1、p5、p6、p7、p9、p10、p11 以 200 dpi 整页渲染核对版面；Table 1 表头另以 400 dpi 裁剪确认箭头；Figure 3、Figure 5 以 400 dpi 裁剪成资产。
- **公式**：Eq (1)、Eq (2) 在 p7 渲染页逐符号核对；`n=m`、`2n×2n`、`LowerTri(n)`、`π_Q` 的写法以渲染页为准。
- **表格**：Table 1（p9，25 个模型行：10 个 Pipeline + 13 个 End-to-end + 2 个 DeepSeek 行）、Table 2（p10，4 行）、Table 3（p10，4 行 × 9 类）、Table 4（p11，2 行）均在 200 dpi 渲染页逐格核对。
- **图内读数**：本笔记没有从图中读取定量曲线；图 1/2/3/4/5 均为架构或 mask 示意，未做像素测量。
- **未运行**：未安装或运行仓库代码、未下载/加载模型权重、未复现实验。

## 复核记录

- 2026-12-12：首轮生成。逐页读取 arXiv v1；核对 Table 1/2/3/4 与 Eq (1)(2)；用官方 Range 请求验证镜像完整性；比对仓库 PDF 与 arXiv v1；检查 GitHub 仓库元数据与 README。
- 2026-12-12：第二轮（独立审计 + 主 agent 复验）。基准仍为 arXiv v1，sha256 `7c8aceb1dbe0845b9e1a0c5afd761925913662e2e2c4c79b482198f3e5e1a96b`；审计快照 `note.md` sha256 `07182992567cf9773ed6d6c5baa506507b752cd461bf5d4330fcc8d272680501`，修复后 `91bded3ae5ce1e6bed19c80b17cea7e82ce0ca44ceefa1f42a92c5b17d981cdd`。独立审计按 A–I 检查（G/I 为部分查），主 agent 逐条回渲染页复验后修复：
  - 核心结论把“查询前缀”改为原文的“视觉 token 作前缀、查询作后缀”（p6“appended after visual tokens as a suffix”）。
  - `\pi_{\mathcal Q}` 改为原文的 `\pi_Q`（p7，600 dpi 确认 Q 为普通斜体，不是花体）。
  - 补 mBART 式 cross-attention 编码器-解码器不收敛的负结果（p6 §3.2.2），并在局限中注明它只有定性描述。
  - 补 Table 1 caption 的基线来源（除两个 DeepSeek 行外，其余模型结果来自 OmniDocBench 仓库）与 V-token max 定义；修正“Gemini-3 Pro 在 Table 1”的表号错位（它在 Table 2，Table 1 是 Gemini-2.5 Pro），并补 `>7000` 档。
  - 将 70%→80% 标明 70% 来自前作 DeepSeek-OCR（v2 只写 80%）；把 `m=WH/(16²·16)` 标为由 `n=m` 推得。
  - 并列作者对 Qwen2 500M 与 CLIP 300M 的“comparable / without excessive computational overhead”说法，再保留“端到端成本仍需实测”的读者判断。
  - 将“压缩比/解码器输入长度保持不变”弱化为“同一量级（最大 1156→1120）”；“编码器没有显式顺序建模”改为“没有显式的阅读顺序建模（只有固定的光栅位置编码）”；“只替换 CLIP”改为“主要改编码器，tokenizer 输出维度改为 896，并调整多裁片策略”。
  - 补 80M tokenizer 与约 100M 文本嵌入的对比、tokenizer 可替换为 patch embedding、Stage 1 后只保留编码器；Decoder 12 层标为“按原文 6+6 推算”。
  - 将“文本/公式/表格均改善”限定为总体指标（分类型文本 7/9，Book 与 Newspaper 反例）；删除 note 末尾的维护注释。
- 未修/无法进一步确认：Hugging Face 权重页本次请求超时，权重未核验；Table 1 其余模型结果与 DeepSeek 自跑行的 harness 差异原文未讨论，无法判定影响大小；mBART 失败只有定性描述；论文没有推理延迟/吞吐/FLOPs/tokens/s 数字；Table 1 表头 `R-order Edit ↑` 与 Table 1 差异行 `↓0.028` 的矛盾按原文笔误记录，不改写原文。
- 独立审计的其余低风险建议（补 §3.2.1/3.2.2/3.2.4 等小节号）未逐条执行：这些描述已能落到正确小节，且不影响读者理解；保留现状。

## 原文自身的表述张力

1. **Table 1 表头方向**：`R-order^Edit` 后标 `↑`，但 R-order 是编辑距离（越低越好），Table 2 同指标标 `↓`，Table 1 自身的差异行也写 `↓0.028`。400 dpi 表头裁剪确认 `↑` 确实印在表头；这是原文表头笔误，不改变数值。
2. **“3.73%”的口径**：87.36→91.09 是 +3.73 个百分点；相对提升为 3.73/87.36≈4.27%（本笔记复算）。引言与 §5.1 写作 “3.73% performance gains/improvement”，容易被读成相对提升。
3. **激活参数量**：Figure 3 标 `DeepSeek-3B (MOE-A570M)`，正文 §3.3 写 “about 500M active parameters”，§4.2.2 写 `DeepSeek-3B-A500M`；570M 与 500M 的差异原文未解释。
4. **Eq (2) 的输出形状**：原文写 `O ∈ R^{n×|V|}`，但解码器是自回归的，输出长度可变；`n` 同时是查询数与输出位置数。原文没有解释这个记号，本笔记按“n 是查询/前缀位置数”理解，未把它当成实际输出长度。
5. **Table 1 拼写**：分组标题 `Pipline`（应为 Pipeline）；Table 2 caption 的 “V-token^max denotes the lowest maximum number of visual tokens” 措辞也较绕。
6. **“smallest upper limit” 的范围**：Table 1 中多数基线 V-token max 为 `-`、`>6000` 或 `>7000`（`-` 12 行、`>6000` 7 行、`>7000` 4 行）；Gemini-3 Pro 在 Table 2 也是 1120，Table 1 的 Gemini-2.5 Pro 则为 `-`。因此“最小上限”只在已报告预算的行里成立，且 1120 只比 DeepSeek-OCR 的 1156 少 36 个 token（约 3.1%，本笔记复算），不是数量级差异。
7. **文本 ED 的“most cases”**：§5.2 说 DeepSeek-OCR 2 在多数情况下更好，但只点名报纸；Table 3 中 Book 也从 0.022 升到 0.033。7/9 类改善的说法成立，但“such as newspapers”没有覆盖 Book 这一反例。
8. **Overall 分数与 Overall Edit**：Table 1 的 Overall 91.09 与 Table 2 的 Overall Edit 0.100 不是同一个量；`1−0.100=0.900`，与 91.09 不一致（DeepSeek-OCR 的 `1−0.129=0.871` 与 87.36 也不严格一致）。原文没有给换算公式，不能把两者互相换算。
9. **Stage 1 样本数口径**：`batch 640 × 40k iterations` 约为 2,560 万个序列，但原文写 “about 100M image-text pair samples”；若 8K 序列打包约 4 张图/序列，则约 1 亿图文对，但原文没有说明打包因子。本笔记不据此判定矛盾，只记录口径未说明。
10. **训练速度 vs 推理效率**：§4.2.3 的“more than doubles the training speed”是训练吞吐，不是推理延迟；论文没有给推理效率数字，不能把这句话当成端到端加速。
11. **代码/权重声明**：摘要称 codes and model weights publicly accessible；GitHub 代码仓库已核（Apache-2.0、HEAD、README 推理脚本），Hugging Face 权重页本次 API 请求 40 s 超时，**未核验**权重是否存在、许可与可下载性。笔记只写“代码已验证、权重入口见 README”，不把权重写成已核。

## 核对凭据

- **Table 1**：p9。2 个 DeepSeek 行与差异行在 200 dpi 渲染页核对；表头箭头在 400 dpi 裁剪 `t1_header.png`（clip `Rect(70,150,560,190)`，400 dpi）核对。Table 1 共 25 个模型行；笔记的 digest 表只取 DeepSeek 两行，未转写其它 23 行。
- **Table 2**：p10。列序 `Model | V-token^max↓ | Text^Edit↓ | Formula^Edit↓ | Table^Edit↓ | R-order^Edit↓ | Overall^Edit↓`；DeepSeek-OCR 行 1156/0.073/0.236/0.123/0.085/0.129，DeepSeek-OCR 2 行 1120/0.048/0.198/0.096/0.057/0.100。
- **Table 3**：p10。列序 `PPT | Academic Paper | Book | Colorful Textbook | Exam Paper | Magazine | Newspaper | Note | Research Report`；DS-OCR Text 行 0.052/0.028/0.022/0.130/0.074/0.049/0.131/0.145/0.015，R-order 行 0.052/0.021/0.040/0.125/0.083/0.101/0.217/0.089/0.016；DS-OCR 2 Text 行 0.031/0.013/0.033/0.053/0.047/0.026/0.139/0.068/0.008，R-order 行 0.025/0.013/0.027/0.066/0.048/0.100/0.176/0.035/0.011。
- **Table 4**：p11。在线图像 6.25%→4.17%（↓2.08%），PDF 3.69%→2.88%（↓0.81%）；差异为百分点。
- **Eq (1)**：p7。`M = [[1_{m×m}, 0_{m×n}], [1_{n×m}, LowerTri(n)]]`，`n=m`；`M∈{0,1}^{2n×2n}`。
- **Eq (2)**：p7。`O = D(π_Q(T^L(E(I) ⊕ Q_0; M)))`；`E: I → V∈R^{m×d}`，`Q_0∈R^{n×d}`，`π_Q` 取 `X_{m+1:m+n}`，`O∈R^{n×|V|}`。
- **Figure 3 资产**：p5，clip `Rect(66,82,528,238)`，400 dpi，输出 2568×868；含输入图、`n×16×16 patches`、SAM/Conv、`2n/16`、`n/16`、`hidden dim 896`、`Prompt` 与全部标签；未含图注。
- **Figure 5 资产**：p7，clip `Rect(110,78,482,240)`，400 dpi，输出 2067×901；含 `DeepEncoder V2` 顶部标签、VIT/LM 两个 mask、图例、行号 0–5、`vision token`/`causal query` 标签。首次裁剪 `y0=94` 切掉了顶部 `DeepEncoder V2`，回整页确认其位于 y=86.8–97.4 后改为 `y0=78`；复看成品完整。
- **未做像素测量**：图 1–5 都是示意图/架构图；没有坐标轴或定量曲线，笔记不写“图中读数”。
- **否定性检查**：全文检索 `latency`、`throughput`、`FLOPs`、`tokens/s`、`memory`——`latency` 与 `tokens/s` 无命中；`throughput`/`FLOPs` 仅出现在 §4.2 的“同 FLOPs 下训练吞吐更高”句，`memory` 仅出现在 §3.2.1 的 tokenizer 激活显存定性句；没有推理延迟、吞吐或显存测量。检索 `ablation` 无命中，正文没有消融小节；检索 `user study` 无命中，未见人工评估。仓库 README 的 “on-par speed with DeepSeek-OCR” 是仓库自述，不是论文测量。
- **跨篇数据配比**：v1 的 70%/20%/10% 已回 `2510.18234v1` §3.4.4 核对（原文：“OCR data accounts for 70%, general vision data accounts for 20%, and text-only data accounts for 10%”）；v2 只写 OCR 80%。

## 工程实现与外部资料

- **GitHub**：`deepseek-ai/DeepSeek-OCR-2`，Apache-2.0；创建 2026-01-27T03:05:42Z，`pushed_at` 2026-02-03T00:34:18Z，`updated_at` 2026-12-11T19:12:14Z（仓库级元数据，不等于默认分支代码更新）；默认分支 HEAD `2f3699ebbb96fa8af32212e8c170f2cc28730fad`（2026-02-03T00:34:17Z，提交信息 “Update Arxiv paper link in README.md”）；核验日 2026-12-12，star 3,578。
- **顶层结构**：`DeepSeek-OCR2-master/`、`DeepSeek_OCR2_paper.pdf`、`LICENSE.txt`、`README.md`、`assets/`、`requirements.txt`。README 提供 vLLM（0.8.5）与 Transformers 两条推理路径、动态分辨率说明（`(0-6)×768×768 + 1×1024×1024`、`(0-6)×144 + 256` visual tokens）与两个 prompt（`<image>\n<|grounding|>Convert the document to markdown.`、`<image>\nFree OCR.`）。
- **Hugging Face**：README 链到 `deepseek-ai/DeepSeek-OCR-2`；本次 `https://huggingface.co/api/models/deepseek-ai/DeepSeek-OCR-2` 超时，未核验模型卡、许可、文件列表或下载可用性。
- **未运行**：没有执行 README 的 vLLM/Transformers 推理，也没有验证论文与仓库在动态裁片、prompt、后处理上的逐项对应关系；以上只到结构层面。
- **与 DeepSeek-OCR 的衔接**：v2 的 tokenizer 初始化自 DeepEncoder、解码器沿用 DeepSeek-3B-A500M、数据沿用 OCR 1.0/2.0 + general vision；这些是论文自述，本笔记没有逐项回 v1 源码核对。

## 迁移索引

- 本条为新笔记，没有旧版迁移内容。
- 前作笔记：`notes/papers/2510.18234-v1-deepseek-ocr/note.md`；其 `audit.md` 在 2026-11-30 记录 “DeepSeek-OCR 2 正文未获取/未比较”，那是当时复核轮次的范围，不表示本仓库没有本篇笔记。
