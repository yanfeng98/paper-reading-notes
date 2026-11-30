# DeepSeekMath-V2 — 复核档案

> 本文件是维护性档案，不参与站点构建；读者版正文见同目录 `note.md`。

## 来源与版本

- **标题**：DeepSeekMath-V2: Towards Self-Verifiable Mathematical Reasoning。
- **作者 / 机构**：Zhihong Shao*、Yuxiang Luo*、Chengda Lu*†、Z.Z. Ren*、Jiewen Hu、Tian Ye、Zhibin Gou、Shirong Ma、Xiaokang Zhang，共 9 人；首页机构为 DeepSeek-AI。
- **贡献标记**：`*` = Core contributors（4 人：Zhihong Shao、Yuxiang Luo、Chengda Lu、Z.Z. Ren）；`†` 只标在 Chengda Lu 上，脚注为 “Work done during internship at DeepSeek-AI.”。原文没有 corresponding author 标记；p.1 的 `zhihongshao@deepseek.com` 是联系邮箱行，不据此写成通讯作者。
- **清单来源**：[GitHub PDF](https://github.com/deepseek-ai/DeepSeek-Math-V2/blob/main/DeepSeekMath_V2.pdf)，仓库编号 00136；README 的编号单元格保持原指向，不改指 arXiv。
- **本地归档**：[`papers/00136-DeepSeekMath_V2.pdf`](../../../papers/00136-DeepSeekMath_V2.pdf)，19 页，320,228 B；sha256 `2b6dcf9cfb435f678ca028daf9f6aab1e6bd64000ebf5309776d790655086a3e`；git blob `5062a44f9d1bd960abe1f1c107aee9106ec77fa1`。
- **PDF 元数据**：creator `LaTeX with hyperref`；producer `pdfTeX-1.40.27`；CreationDate / ModDate 均为 `2025-11-27 08:46:36 UTC`；标题与作者字段为空。
- **GitHub 远端核对**（2026-11-29）：`contents/DeepSeekMath_V2.pdf` 返回 size 320,228、git blob `5062a44f…`，与本地一致；默认分支 `main` 当前 commit 为 `665c840782baf7faae8a8b244ea313f3cfcc346f`（2025-12-01 07:01:35 UTC）。
- **arXiv 对应版本**：[arXiv:2511.22570v1](https://arxiv.org/abs/2511.22570v1)，2025-11-27 16:01:22 UTC 提交；subjects `cs.AI; cs.CL`；abs 页只有 v1；许可为 `nonexclusive-distrib/1.0`。
- **arXiv PDF 核对**：官方下载 386,488 B，Content-Length 386,488，文件尾有 `%%EOF`，19 页；sha256 `20ffcdebcbb88f24a7f84369fa1d71e2ec584b4d4a0e2e53c958d419103d6c11`。与 GitHub 归档逐页比较抽取文本：p.2–19 完全一致；p.1 只多一行 `arXiv:2511.22570v1 [cs.AI] 27 Nov 2025` 水印。两者是同一稿的不同编译副本，不是内容版本差异。
- **日期口径**：正文未标发布日期；arXiv 提交日、GitHub 仓库创建日与 PDF CreationDate 均为 2025-11-27。笔记写 2025-11-27，依据是 arXiv 元信息。
- **许可**：GitHub 仓库 API 标 Apache-2.0，`LICENSE` 为 Apache License 2.0；归档 PDF 内未见单独许可页。Hugging Face model card 本次请求超时，未核验模型卡许可，不把仓库许可外推成已核验的模型卡条款。

## 阅读范围与核对手段

- **全文范围**：19 页全部读取——p.1–10 摘要、引言、方法、实验、相关工作与结论；p.10–12 参考文献；p.13–19 附录 A 的四类 prompt template。未运行模型、未训练、未复现实验。
- **公式**：原文 Eq (1)–(6) 均在 600 dpi 渲染页逐条核对变量、上下标、系数、期望采样项与乘积项。Eq (2) 的 policy 条件原文省略 $I_v$，笔记照录并说明正文定义包含它。
- **表格**：Table 1 在 600 dpi 下核对；灰底矩形与下划线用 PDF vector drawing / word bbox 交叉确认，不靠缩略图目测。
- **图**：Figure 1–3 在 180–300 dpi 渲染页核对图号、图注、轴标签、图例与图内数值标签。Figure 1/2 的数值直接取自图内打印标签，**未做曲线/柱高像素测量**，因此不声称图中读数误差范围。
- **配图**：读者版只保留 Figure 1/2；Figure 3 只引用图内标签数值，不另存图片。
- **外部资料**：核到 GitHub 仓库元数据、PDF/README blob、commit、目录结构、LICENSE 与推理脚本快照；未逐条核参考文献，也未下载模型权重。
- **未做**：未验证仓库运行时行为、未检查 outputs 中每条证明的人工评分、未独立复跑任何 benchmark。

## 复核记录

### 2026-11-29 生成阶段自查

1. 确认本地 PDF 完整（19 页、字节数、sha256、git blob），并与 GitHub 远端 blob 对齐；
2. 通过 arXiv API 找到对应 v1，逐页文本比对确认仅水印差异；
3. Eq (1)–(6) 回 600 dpi 渲染页核对，修正文本抽取可能丢掉的上下标；
4. Table 1 的 CMO P6 与 Putnam B5 下划线用 vector 坐标确认，避免把 B4/B6 误抄成部分得分；
5. 明确 `Pass@1` / `Best@32` 是证明分而非通过率；
6. 将 meta-verifier 的「只检查所指缺陷、不检查声称正确的部分」写进正文与局限；
7. 将 4096 条初始化验证分析标为本笔记复算，并注明不含后续新证明验证。

### 2026-11-29 独立子 agent 复核

独立审计以同一归档 PDF 为基准，重新渲染公式、Figure 1–3 与 Table 1，并重新下载 GitHub / arXiv PDF 对照。当时结论：六条公式、Table 1（含 Putnam B5 部分得分）、三张图的主要数字、`Pass@1` / `Best@32` 定义、自动标注流程与训练顺序均无数字或公式硬错误。后续完整复核指出 meta-verifier 盲区与两处绝对化措辞仍需修正，见本轮记录。

本轮据复核修正：

1. 删除无来源的「生成器变强后新证明更长」；原文只说问题更难、错误更隐蔽；
2. 拆开顺序 refinement 与并行高算力搜索的作用：前者针对 128K 上下文不足，后者扩大验证与生成算力以探索策略；
3. 补充 4 位 Core contributors 与 Chengda Lu 的实习脚注；
4. 把验证器输出改为「总结发现的问题（若有），并评价关键或可疑步骤」；
5. 把 hallucination 风险限定到 $s_i<1$ 的有缺陷证明；
6. 「标签与专家判断一致」改为「总体一致」；
7. 「最多 16 轮」改为「最多 16 次 refinement 迭代」；
8. 补 Figure 2 的 1 / 8 次迭代定义、Shortlist 31 题、ProofBench 各 30 题，以及 Figure 3 的百分号与 `(Heavy)` 名称。

### 2026-11-29 check-paper-note 完整复核

- **冻结快照**：复核前 `note.md` 286 行，md5 `57289e18268f762cb434b76efed30475`，sha256 `d3b6dbff74ab32ee27c66ca984218f19910582af9621e3d864b73c2617d96344`；`audit.md` md5 `09ca0066f3151f755661ace932c0849c`。独立子 agent 报告基于该快照。
- **基准**：本地 / GitHub PDF 19 页，320,228 B，sha256 `2b6dcf9c…086a3e`；重新下载的 GitHub PDF 与本地字节一致。arXiv v1 PDF 386,488 B，sha256 `20ffcdeb…103d6c11`，p.2–19 文本一致，p.1 仅多版本水印。官方 HTML 650,498 B，含 62 个 `<math alttext>`。
- **公开版本现状**：arXiv API 仍只有 v1；GitHub `main` commit 仍为 `665c8407…`，PDF blob 仍为 `5062a44f…`，未发现更新版。
- **核对方式**：全文 19 页抽取 + NFKC 关键词检索；公式与 Appendix A.3 回 400–600 dpi 渲染页；Figure 1–3 / Table 1 回高倍渲染页并用 word bbox / vector 横线核状态；官方 HTML 公式 alttext 交叉核验；两张配图按原 clip 重裁，像素差 0。
- **关系段复核**：V3.2 本地 PDF p.6 明确 Speciale 使用 DeepSeekMath-V2 的 dataset 与 reward method，p.19 参考文献列出本文；V4 官方 HTML §5.3.1 明确用 self-verification（Shao et al., 2025）过滤自然语言解，再交 formal agent。
- **修正摘要**：
  1. 将 meta-verifier 的盲区从「整份分析无条件合理」收窄为「不独立验证正面结论；表达与分数仍检查」，并补 A.3 的 0 / 0.5 / 1 评级规则；
  2. 「避免编造问题」改为「降低风险」；删除「不能靠虚高自评获益」的绝对保证；
  3. 补 $\mathcal D_v$ 与 $\mathcal D_{mv}$ 的不同奖励，以及 Eq (6) 由增强后的 $\pi_\varphi$ 以 meta-verification 模式打分；同时限定 $R_{\mathrm{meta}}(Z)$ 只复核所报缺陷及其分析，不覆盖正面正确性判断；
  4. 补验证器 SFT 前置、固定格式文本、refinement 可复用 promising ideas；
  5. 补 CNML one-shot 与分类样本量、Table 1 下划线优先、Figure 3 人工评测百分比口径；
  6. 补符号表缺失的 $R_V,R,\hat A_i,j$，明确 $n,m,k$ 含义，并把「未公开」改为「原文未给」；
  7. 将 `Best@32` 的选优价值标为本笔记解读，并补充未报告的温度/解码、专家人数、标注一致性与总训练轮数。
- **未修项与理由**：Hugging Face model card 再次请求超时，模型卡许可仍未核；`outputs/` 内每条证明的人工评分未逐条复核；未运行模型、未复现 benchmark；论文未给 $n,m,k$、总成本、温度/解码、专家人数与标注一致性，无法补算。
- **Skill 沉淀**：本次「跨规则范围」「逐数据集奖励」「同模型角色模式」「多标记优先级」「`Human evaluations %` 口径」「否定词的人类/计算成本语义」「历史复核结论更新」已写入 `read-paper-blog`、`check-paper-note`、`summarize-paper-methods` 三个 skill。

### 2026-11-30 read-paper-blog 补读

- **触发与边界**：用户再次给出 arXiv:2511.22570，并选择「补读」而非完整复核；保留已有结构、公式、表格、配图与人工表述，只补充影响理解的遗漏。
- **版本复核**：abs 页仍只有 v1；重新下载官方 PDF 386,488 B、19 页、sha256 `20ffcdebcbb88f24a7f84369fa1d71e2ec584b4d4a0e2e53c958d419103d6c11`，文件尾有 `%%EOF`；官方 HTML 650,498 B、sha256 `ad0755bd7cc25d3130e97ada35b112f18ed90537481d6abac30df3def8e4139f`。PDF 与上次复核完全一致，本地 GitHub 归档仍为 320,228 B / `2b6dcf9c…086a3e`。
- **补读范围**：重新读取 p.1–10 正文与 p.13–19 全部 prompt template；用官方 HTML 的 62 个 `<math alttext>` 交叉确认 Eq (1)–(6) 与本文符号。未重做全表逐格审计，未运行模型或 benchmark。
- **新增内容**：① §1 的三条经验前提；② 题目要求答案时仍须给严格证明；③ 冷启动数据构造期的预 refinement 与训练后自验证的区别；④ meta-verifier 是生成式分析器、$R_{\mathrm{meta}}$ 来自生成结果；⑤ 0 分包含「未回答所要求的问题」；⑥ $0.76/0.24$ 的数值激励边界；⑦ Appendix A.3 对「错误步骤」与「后续结论未严格证明」的表达边界；⑧ §3.1 每轮验证→生成→checkpoint 合并的精确顺序；⑨ Appendix A.1 对自评逐步骤检查与诚实报错的要求；⑩ §3.3.3 未解题自诊与完全解题全过 64 次验证的定性观察；⑪ IMO-ProofBench 两档难度差异；⑫ Putnam 人类最高分 90 的论文脚注背景。
- **日期处理**：初稿阅读日期为 2026-11-29；本次补读后将读者版「阅读日期」更新为 2026-11-30，原建档日期保留在本节。
- **外部交叉核验**：论文脚注链接的 [2024 Putnam 官方统计页](https://kskedlaya.org/putnam-archive/putnam2024stats.html) 在 2026-11-30 可访问，显示最高分 90、Rank 1，共 3,988 名参赛者；与论文「highest score of 90」一致。
- **独立子 agent 对照**：以同一 PDF 对照 300 行读者版快照，未发现公式、数字或 Table 1 状态硬伤；指出顺序 refinement 的「绕过 128K」措辞偏强、meta-verifier 表达规则的条件应限定为「验证器把某步标为错误」。两处均已修正，并补入其提出的冷启动阶段、生成式 meta-verifier、0 分任务相关性、权重边界、ProofBench 难度分层与搜索池语义缺口。
- **未改项**：README 编号/来源指向、00136 归档、Eq (1)–(6)、Table 1、Figure 1–3 的既有转写与两张配图均未改动。

### 2026-11-30 check-paper-note 完整复核

- **冻结快照**：复核前 `note.md` 300 行，sha256 `f48a094dd43c075cd7969bbd1f2dbcbac97f5d33bd9e674bc3cef0b3d190677c`，md5 `e12934bb5b1fbe91a4e7132e567c0c64`；`audit.md` sha256 `59e65b2d7c05778d2e4af0cd39fe10dd3123e65d3b9b632cbb8459760d527400`。独立子 agent 审计以该快照为准。
- **基准与版本**：重新获取 arXiv v1 PDF 386,488 B / 19 页 / sha256 `20ffcdebcbb88f24a7f84369fa1d71e2ec584b4d4a0e2e53c958d419103d6c11`，官方 HTML 650,498 B / sha256 `ad0755bd7cc25d3130e97ada35b112f18ed90537481d6abac30df3def8e4139f`；GitHub `main` PDF 与本地 00136 归档均为 320,228 B / sha256 `2b6dcf9cfb435f678ca028daf9f6aab1e6bd64000ebf5309776d790655086a3e`。逐页文本仅 arXiv p.1 多版本水印。abs 与标题检索均只有 v1；GitHub commit 仍为 `665c840782baf7faae8a8b244ea313f3cfcc346f`。
- **核对方式**：19 页全文抽取与 NFKC 关键词检索；Eq (1)–(6) 回 600 dpi；Table 1 回 600 dpi；Figure 1–3 回 220–300 dpi；官方 HTML 62 个 `<math alttext>` 交叉核验；两张配图按原 clip 以 300 dpi 重裁，尺寸与像素差均为 0。关系段回查 V3.2 本地 PDF p.6 与 V4 官方 HTML §5.3.1；仓库工程断言按固定 commit 的 tree、README、`inference/run.sh`、`main.py`、`generate.py` 复核。
- **独立审计**：子 agent 按 A–I 逐项审计，未发现确凿事实错误、未标注推断或影响理解的高价值遗漏；公式、Table 1、Figure 1–3、训练顺序、自动标注与否定性断言均通过。主 agent 另做证据边界自查并作下述口径精化。
- **修正摘要**：
  1. 将 `can receive full reward` 的「会让」改为「可能让」，避免把能力描述写成必然结果；
  2. 给「会做题不等于会验题」、自诊与机制一致、ProofBench 难度差异三处补充「本笔记解读」标记；
  3. 将 rejection fine-tuning 标为「本笔记补充的前置」，展开 SFT；补 GRPO 英文全名，并把符号表中的 $\hat A_i,j$ 拆成 $\hat A_i$ 与 $j$；
  4. 补冷启动候选证明「未针对定理证明优化、倾向简洁但易错」的原因，并把 refinement 目标写为完整性与严密性；
  5. 删除原文未支持的「不是独立奖励头」，只保留 $R_{\mathrm{meta}}$ 取生成结果中的离散质量分；
  6. 将「自评不能补偿错误证明」收窄为公式支持的口径：自评最多为 0 分证明贡献 0.24，不能替代证明质量项；
  7. CNML / Shortlist 评测改为原文的「8 / 32 次验证分析多数投票」表述，不额外断言这些分析逐证明如何分配。
- **修复后快照**：`note.md` 300 行，sha256 `2dde7dff0defe47e69f548a4f730f67ad674a197b2b2131556062e35be22bf55`。数字、Eq (1)–(6)、Table 1、Figure 1–3、两张配图、README 与 00136 归档均未改动。
- **未修项与理由**：未运行模型、未训练、未复现 benchmark；未逐条重评仓库 outputs；Hugging Face model card 许可仍未核验。论文未给 $n,m,k$、总成本、温度/解码、专家人数、标注一致性与总训练轮数，无法补算。
- **他篇只报告**：`notes/papers/2512.02556-v1-deepseek-v3.2/audit.md:225` 仍写 00136「尚未生成笔记」，与本仓库现状不符；按规则未修改他篇。
- **可复现凭据**：公式 clip 与 Table 1 / Figure 1–2 clip 沿用本文件「核对凭据」中的坐标；Figure 3 见 p.8 全页 220 dpi 渲染。否定性检索 `GPU/dollar/cost/wall/parameter/batch/learning rate/temperature/top-p/variance/confidence interval/ablation/agreement` 均 0 命中，`token` 仅 128K，`hour` 仅人类选手耗时，`training iterations` 仅「最后两轮」。
- **Skill 沉淀**：本轮新增的通用规则已写入 `read-paper-blog`、`check-paper-note`、`summarize-paper-methods`：GitHub `updated_at` 不等于代码更新时间；样本数与 judge 分析数未明时不得自行分配；加权奖励的总分数值补偿与质量项不可替代分开，边界可行时按公式复算；生成式 judge 输出分数不推断无独立 reward head；冷启动 refinement 与训练后自验证分开；并列符号不只靠逗号粘连；独立审计「无问题」时主 agent 仍查证据边界。

## 原文自身的表述张力

> 以下区分原文内部口径、缺失证据与本笔记解读；不把作者没报告的过程性否定写成「没有做」。

1. **Meta-verifier 不是独立正确性验证器**。附录 A.3 明确：验证器声称正确的部分不在复核范围；若验证器认为证明完全正确、未发现缺陷，无论原证明实际是否正确，meta-verifier 仍把「未发现缺陷」这一判断视为合理。但规则 5 要求继续检查表达错误与分数是否匹配所报缺陷：有所报缺陷不合理时，全部不合理评 0、部分不合理评 0.5；无缺陷或缺陷全部合理时，表达/分数有错评 0.5，无错评 1。因此 Eq (3) 的 $R_{\mathrm{meta}}$ 主要约束「缺陷报告及分析是否忠实」，不能解读为对整份证明正确性的第二次独立确认，也不是整份分析无条件合理。
2. **`Pass@1` 的名称容易误导**。§3.3.2 定义它为 32 条线程最终证明的平均验证分，不是二进制通过率；`Best@32` 也是按自评分选优后的平均证明分。引用这两个指标时必须保留「proof score」口径。
3. **自家验证器参与评测**。Figure 1 与 Figure 2 的正确性都由最终验证器多数投票产生；高算力竞赛结果由本文专家评最高分证明。论文没有给出独立第三方按同一执行配置复跑的结果。
4. **自动标签质量只有定性声明**。§2.3 称最后两轮全自动标注替代人工，且「aligned well with expert judgments」，但未给检查集大小、一致率、$n,m,k$ 或误差类型。
5. **高算力成绩缺少成本分母**。初始化池明确为每题 64 份证明 × 每份 64 次验证，即 4096 条验证分析/题（本笔记复算）；但论文未给总 token、API 费用、GPU 小时或墙钟时间，不能据此判断与人类或其他系统的成本效率。
6. **「开源训练方法」需要区分论文与代码**。§4 称 open source DeepSeekMath-V2 and training methodology；仓库快照包含论文、推理脚本、inputs/outputs，未找到完整训练循环、GRPO 实现或冷启动数据构建代码。方法在论文中被公开描述，但不等于训练流水线代码完整开放。
7. **仓库示例配置与论文高算力描述不完全同值**。论文写初始化 64 份证明；`inference/run.sh` 设 `--n_parallel_proof_gen 128`。`run.sh` 还设 `--skip_meta_verification`，即该推理示例不在高算力搜索阶段跑 meta-verification；论文的自动标注/训练阶段与推理搜索阶段必须分开看。

## 核对凭据

### 文件与版本

| 材料 | 凭据 |
| --- | --- |
| GitHub / 本地 PDF | 19 页；320,228 B；sha256 `2b6dcf9c…086a3e`；git blob `5062a44f…` |
| arXiv v1 PDF | 19 页；386,488 B；sha256 `20ffcdeb…103d6c11`；p.1 仅多版本水印 |
| GitHub README | 5,046 B；git blob `d9c6f2acb3b274c62c9fa71e3118864c9636aa80` |
| GitHub 当前 commit | `665c840782baf7faae8a8b244ea313f3cfcc346f` |

### 公式渲染核对

| 公式 | 文件页 | 渲染 clip（pt） | DPI | 核对重点 |
| --- | --- | --- | --- | --- |
| Eq (1) | 3 | `(245,466,530,493)` | 600 | $1-\lvert s_i'-s_i\rvert$，不是平方误差 |
| Eq (2) | 3 | `(155,522,530,550)` | 600 | 期望采样、policy 条件、两项乘积 |
| Eq (3) | 4 | `(225,334,530,360)` | 600 | $R_{\mathrm{format}}R_{\mathrm{score}}R_{\mathrm{meta}}$ |
| Eq (4) | 4 | `(225,578,530,607)` | 600 | $\mathcal D_p$ 与 $\pi_\theta(\cdot\mid X_i)$ |
| Eq (5)(6) | 5 | `(210,246,530,288)` | 600 | $\alpha R_Y+\beta R_Z$；$R_Z$ 的乘积；$\alpha=0.76,\beta=0.24$ |

官方 HTML 的 62 个 `<math alttext>` 同时用于交叉核验：Eq (1)–(6) 的采样项、乘积项与 $\alpha=0.76,\beta=0.24$ 均一致。否定性断言检索词包括 `GPU`、`dollar`、`cost`、`wall`、`parameter`、`batch`、`learning rate`、`temperature`、`top-p`、`variance`、`confidence interval`、`ablation`、`agreement`；`token` 仅命中 128K 限制，`hour` 仅指人类选手耗时，未发现计算成本数字。

### Table 1 状态核对

- 渲染：p.8，clip `(286,405,529,490)`，600 dpi，成品 2026×709 px。
- IMO 2025：灰底 P1–P5；无下划线；P6 未列出。
- CMO 2024：灰底 P1、P2、P4、P5、P6；P6 有下划线 vector `(463.41,460.89)–(475.53,460.89)`；P3 未列出。
- Putnam 2024：灰底 A1、B4、B5、B6；只有 B5 有下划线 vector `(425.68,481.05)–(438.41,481.05)`。`A1∼B4` 按竞赛题号连续顺序展开为 A1–A6、B1–B4；故完全解出为 A1–A6、B1–B4、B6，共 11 题，B5 部分得分。
- 正文 §3.3.3 的「11 of 12 completely + remaining with minor errors」与上述状态一致。

### Figure 1 / 2 / 3 标签读数

- **Figure 1（p.6）**：Gemini 2.5-Pro = `0.35 / 0.17 / 0.32 / 0.32 / 0.45`；GPT-5-Thinking-High = `0.54 / 0.15 / 0.36 / 0.35 / 0.38`；DeepSeekMath-V2 = `0.60 / 0.52 / 0.54 / 0.47 / 0.59`，顺序为代数、几何、数论、组合、不等式。
- **Figure 2（p.7）**：`Pass@1` 从迭代 1–8 为 `0.15 / 0.18 / 0.21 / 0.22 / 0.24 / 0.24 / 0.26 / 0.27`；`Best@32` 为 `0.26 / 0.29 / 0.33 / 0.39 / 0.39 / 0.40 / 0.40 / 0.42`。
- **Figure 3（p.8）**：DeepSeekMath-V2 (Heavy) Basic `99.0%`、Advanced `65.7%`；DeepThink (IMO Gold) Basic `89.0%`、Advanced `61.9%`。图注说明除 DeepSeekMath-V2 外，结果来自 Luong et al. (2025)。

### 配图裁剪与校验

| 资产 | 原文位置 | clip（pt） | DPI | 成品尺寸 | 校验 |
| --- | --- | --- | --- | --- | --- |
| `assets/fig1-cnml-proof-scores.png` | p.6 Figure 1 | `(69,264,530,477)` | 300 | 1922×888 | 边缘全白；与同区域重裁像素差 0 |
| `assets/fig2-sequential-refinement.png` | p.7 Figure 2 | `(284,435,532,662)` | 300 | 1034×947 | 边缘全白；与同区域重裁像素差 0 |

元素清单已逐项回看：Figure 1 含图内标题、y 轴标题、全部刻度、图例、五类 x 轴标签、15 个数值标签与完整图注；Figure 2 含图内标题、双曲线、图例、全部刻度、16 个数值标签、x 轴标题与完整图注。像素差为 0 只证明资产与原文同区域一致，位置正确性另由元素清单确认。

## 工程实现与外部资料

### 仓库快照

- 仓库：<https://github.com/deepseek-ai/DeepSeek-Math-V2>；created `2025-11-27T06:12:26Z`，pushed `2025-12-01T07:01:42Z`，默认分支 `main`，语言 Python，许可 Apache-2.0（2026-11-29 核验）。
- 顶层目录：`figures/`、`inference/`、`inputs/`、`outputs/`，加 PDF、LICENSE、README。
- `inference/`：`README.md`、`generate.py`、`main.py`、`math_templates.py`、`run.sh`、`utils.py`；README 只称其为 proof-based evaluations 示例，需要先指定 API key。
- `inputs/`：IMO2025、CMO2024、CMO2025、Putnam2024；`outputs/`：IMO2025、CMO2024、Putnam2024、IMO-ProofBench Basic/Advanced 的预测与 README。outputs README 注明 IMO-ProofBench 来自 Google DeepMind，Apache-2.0。
- README 称模型基于 DeepSeek-V3.2-Exp-Base，推理支持参考 DeepSeek-V3.2-Exp 仓库；Hugging Face 链接本次超时，未核验权重细节。

### 论文算法与仓库实现的区别

- **论文高算力搜索**：64 份初始证明、每份 64 次验证；每轮选 64 份最高分证明，每份配 8 条分析生成新证明；最多 16 次 refinement 迭代或 64/64 全过。每轮名义新增 $64\times8=512$ 份证明（本笔记复算）；原文未明确新证明是否一律再做 64 次验证、如何去重，以及旧证明的保留/淘汰策略，复现时需要额外假设。
- **`run.sh` 快照**：初始并行证明数 128；`n_best_proofs_to_sample=32`、`n_proofs_to_refine=1`、`n_agg_trials=32`、每份证明 64 次验证、`skip_meta_verification`、16 轮。按该配置，后续轮次每个 refinement trial 采 4 份新证明，最多 32 个 trial，名义合计 128 份；实际 trial 数受组合去重影响。
- **默认值与示例值不同**：`main.py` 默认每份证明 4 次验证、最多 20 轮；`run.sh` 显式改成 64 次与 16 轮。不能把 parser 默认值当成论文设置。
- **开箱即用程度**：当前快照的 `generate.py` 需手填 API key / base_url；`main.py` 使用 `args.infer_script`、`args.proof_gen_url`，但 parser 未声明这两个参数；`run.sh` 也未传 `api_url`，且输入路径写成 `../IMO2025.json` 而仓库文件在 `../inputs/`。因此本笔记只把仓库视为推理/评测示例，未验证其可直接运行。
- **训练代码**：快照未包含完整 GRPO 训练、meta-verifier 训练或自动标注流水线；论文算法不能据此声称已由仓库代码完整复现。

### 成本与失败模式

- 初始化开销：每题 $64\times64=4096$ 条验证分析（本笔记复算），后续新证明的验证次数与总 token 未报告。
- 长证明可能超过 128K；顺序 refinement 依赖把前一轮输出重新放入上下文，成本随轮数增长。
- 自动标注依赖「多次独立采样 + 多数复评」的共识；若验证器与 meta-verifier 共享同类偏差，多数投票不保证纠错。
- meta-verifier 的范围故意排除「验证器说证明正确」的情况；对 false negative（漏报真实错误）的约束弱于对 false positive（编造错误）的约束。
- `0 / 0.5 / 1` 评分较粗；论文未报告评分者一致性、细分错误严重度或不同 rubric 的敏感性。

## 迁移索引

- 读者版：`notes/papers/deepseekmath-v2/note.md`
- 复核档案：`notes/papers/deepseekmath-v2/audit.md`
- 配图：`notes/papers/deepseekmath-v2/assets/fig1-cnml-proof-scores.png`、`fig2-sequential-refinement.png`
- 原文：`papers/00136-DeepSeekMath_V2.pdf`（既有归档，未改动）
- 根索引：`README.md` 的 00136 行仅回写笔记地址；编号、来源指向、单位与年份均不变
- 提交：未自动 commit / push
