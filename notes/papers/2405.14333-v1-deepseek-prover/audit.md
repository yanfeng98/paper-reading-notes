# DeepSeek-Prover 复核档案

## 来源与版本

- 论文：DeepSeek-Prover: Advancing Theorem Proving in LLMs through Large-Scale Synthetic Data。
- arXiv：2405.14333；abs 页提交历史只有 `[v1]`（Thu, 23 May 2024 09:03:42 UTC，e-print 4,425 KB）；分类 `cs.AI`；许可 `licenses/by/4.0/`（CC BY 4.0）；无 Comments / journal ref。
- 基准版本：v1，17 页，601,408 B，sha256 `5731f6e680035a6aab3e35f11eedcc558b7939de5b290a589f43322251eb3e04`，文件尾有 `%%EOF`，抓取日期 2026-12-31。
- HTML 辅助版：`https://arxiv.org/html/2405.14333v1`，317,247 B，sha256 `320ac3889657434eef9200cbd986ef9c33d11cd097a69a880b3ab82b1497f2d9`，与 PDF 同版本；只有 1 个 figure，即 `pipeline.png`。
- README 00241 的编号列指向 `https://arxiv.org/abs/2405.14333`，无本地归档 PDF；本笔记按官方 v1 阅读。
- 作者：PDF p1 为 `Huajian Xin^{1,2}, Daya Guo^1, Zhihong Shao^1, Z.Z. Ren^1, Qihao Zhu^1, Bo Liu^1, Chong Ruan^1, Wenda Li^3, Xiaodan Liang^{2,4*}`，脚注只有 `*Corresponding author.`，没有共同一作、贡献者类别或通讯作者姓名之外的信息；第一页页脚 `Preprint. Under review.`。机构上第一机构写作 `DeepSeek`（README 单位列写 `DeepSeek-AI`），其余为 Sun Yat-sen University、University of Edinburgh、MBZUAI。
- 论文没有给代码仓库或数据集下载地址；摘要与结论称数据集和模型 “will be made available” / open-sourcing，Broader Impact 写 “By directly releasing the code, model, and data”，属于 v1 发表时的声明。未检索后续版本或 2026 年的实际发布状态。

## 阅读范围与核对手段

- 读完 17 页全部正文（§1–§6）与 Appendix A（A.1 评分 prompt、A.2 自动形式化案例、A.3 miniF2F/FIMO 证明样例、A.4 验证前缀）；参考文献只按正文引用需要查阅，未逐条通读。
- 以 PyMuPDF 抽取 17 页文本通读（文本抽取文件 49,985 B）；另将 p1、p4、p7、p8 以 150 dpi 渲染并目视核对（作者脚注、Figure 1、Table 1/2、Table 3/4/5），并在第二轮复核时以 220 dpi 重渲染 p1/p2/p4/p6/p7/p8/p9 抽查。
- 全文没有编号公式；HTML 检索 `ltx_figure` 只有 1 张图。Table 1–5 均已在 p7/p8 的渲染页逐格核对（文本层作交叉索引）。笔记中的流程式是为了复述 §3 流程自建的记号，不是原文公式，正文与符号表均已声明。
- Figure 1 取自 arXiv v1 HTML 原始资产 `https://arxiv.org/html/2405.14333v1/pipeline.png`（127,807 B，1330×709，sha256 `bf4259ee7854d223be1adb0d96d91f0eacc6ebf7f744949690953aa6dd5d781a`），整图复制为 `assets/figure1-pipeline.png`，未裁剪；已与 PDF p4 的 Figure 1 对照（五阶段主循环、下方虚线框内的 Proving Original / Negated Statements 两分支、Formal Verifier、STOP、Synthesized Data 两块、验证器方框中的 Lean 字样均一致）。
- 读了 PDF p7 Table 1 渲染页并按网格逐格核对；Table 1 有 20 个方法数据行 + 2 个分组标签行（Tree Search Methods、Whole-Proof Generation Methods），5 列（Method、Model size、Generation times、miniF2F-valid、miniF2F-test）；主笔记全表转写。按文本层 `page.get_text('dict')` 与渲染页确认：只有 DeepSeek-Prover 的 `60.2%` 与 `52.0%` 两个数值加粗，其余方法名与数值均未加粗。
- 未训练模型、未运行任何代码、未复现实验。

## 复核记录

2026-12-31 初读并撰写；无前版笔记。

### 2026-12-31 复核（check-paper-note）

- **基准重取**：重新下载官方 v1 PDF（HTTP 200，601,408 B，17 页，尾有 `%%EOF`，sha256 `5731f6e6…` 与初读一致）、HTML v1（317,247 B，sha256 `320ac388…` 一致）、`pipeline.png`（127,807 B，sha256 `bf4259ee…` 一致）；abs 页仍只有 `[v1]`（2024-05-23 09:03:42 UTC）、`cs.AI`、CC BY 4.0。快照：`note.md` 复核前 sha256 `131e875fbadd806b0bbf7d3f777cc4ab6c7f86ea5845f09fd907f2f3e65b3c7a`；主 agent 本轮修复后的中间快照 `babefdca5dced288c11d33e700264ea6dbd2efe2ebd38ceb89a0cfd78bf18f45`（独立子 agent 读到的是该版本）；采纳独立审计补丁后的最终版本 `e4c41826278029e9b2404ca2bd65fa3f78d53db40e42272a89cdb263ce30974e`。
- **核对方式**：逐条对照 PDF 文本与 p1/p4/p7/p8 的 150 dpi 渲染页（第二轮另以 220 dpi 重渲染 p1/p2/p4/p6/p7/p8/p9 抽查）；Table 1 用 `page.get_text('dict')` 字体名（`NimbusRomNo9L-Medi`）列全部 span，确认只有 `60.2%` 与 `52.0%` 加粗，分组标题为 `NimbusRomNo9L-ReguItal` 斜体；Table 1–5 数值逐格核对；Figure 1 资产与 PDF p4 对照。检索词（NFKC 归一化后）：`overlap`、`contamin`、`leak`、`held-out`、`deduplic`、`temperature`、`top-p`、`timeout`、`GPU`、`hour`、`sequential`、`ablation`、`license`、`github`、`will be made` 等，用于支撑否定性断言。
- **已修正**：
  1. “循环 4 轮以上”改为“迭代多轮（Table 4 报告 iteration 0–4）”，不对迭代总轮数作推断。
  2. FIMO 的 100 次与 4,096 次明确为“每题”尝试（§4.2），摘要 5/148 与 §4.2 149 题两处分母冲突保留说明。
  3. “全参数微调”删除，改为“微调（原文未说明是否全参数）”；audit 工程段同步。
  4. “人工抽查评分”改为“人工复核这些评分的结果”；原文只写 `Manual review`，未说是否抽查。
  5. §3.3 的 `¬P` 表述由“往往比在 P 上更快”改为“命中即停、无需耗尽采样预算”；“P 与 ¬P 不可能同时为真”改为“一致的形式系统中不可能同时可证”。数据增广句去掉中文翻译引号并标“转述”。
  6. §3.2 例子改写：原题是给定矩阵行列式等于 $D$、要求证 $D^2=154$，模型把条件形式化成对一切非零 $a,b,c$ 成立，假设过强；补出矩阵内容并说明 `False` 证明（§5.2）。
  7. §3.1 prompt 模板按原文补出 `{$informal_statement_with_answers}`、`{$formal_statement}` 与 `Response:` 结构。
  8. Table 1 恢复方法名后的方括号引用（Thakur/Han/Yang/Azerbayev/Polu/Lample/Shao），分组标题改为原文斜体；表下加粗/斜体说明相应改写。现在与“原文全表”一致。
  9. 符号表：$P$/$\neg P$ 明确为高质量陈述 $s$ 的命题；$\mathcal{T}_t$ 的“最终 8,066,621 条”改为“单轮数量原文未给；最终数据集合计 8,066,621 条（Table 5）”。图注补 CC BY 4.0。
  10. Table 2 的 `-` 行由“未微调基座”改为“与 Table 1 的 DeepSeekMath-Base 7B 一致”；“Table 2/3 的高分自动形式化模型”改为分别点名 Table 2 的 Autoformalized Statements 行与 Table 3 的高分档行；边际收益递减标注“本笔记观察”。
  11. 独立子 agent 审计返回后追加修正：自建流程式改为按轮次加下标（$\mathcal{S}_t$、$\mathcal{S}_{\mathrm{hq},t}$），$\mathcal{T}_t$ 的配对由 $(s,p)$ 改为 $(P',p)$（$P'$ 取 $P_s$ 或 $\neg P_s$），并在符号表补 $\Gamma$、$P_s/\neg P_s$、$P'$；$k$ 的说明由“每轮不统一”改为“未给出取值”；“耗尽预算”改为“浪费大量计算资源 / 耗尽采样”；逐项读法中“Appendix A”改为“§3.1（Appendix A.2 给示例）”。
  12. 边界与局限：单一 Lean 4/Mathlib 版本从“作者承认的”移到“读者判断”；“结论与讨论”改为“结论”；未来工作、自动形式化线等中文转述去引号；补 Broader Impact 的 code/model/data 释放声明；交互式评测与 pass@$k$ 措辞收紧。
  13. 与其他工作的关系：“同仓库的 DeepSeekMath”改为“同机构的 DeepSeekMath”；“没有改模型结构”改为“未报告结构改动”；自动形式化线改为“初始微调用 MMA，与 Wu et al., 2022 和 MUSTARD 相比规模扩展”。
  14. audit 自身修正：“评分向量”→“评分”；文本抽取的描述与 Table 1–5 渲染核对范围；工程段“全参数微调”→未说明；成本/发布状态补 FIMO 与 Broader Impact（独立审计复核时该项已同步）。
- **未改项与理由**：cumulative 的原文没有定义，保留“本笔记理解”标注；原文未给每轮数据分配、采样温度、超时、$k$ 值、GPU 成本，保持“原文未给”；外部发布状态（2026 年是否真有仓库/数据）不在本次离线核对范围，保持“未核验”。
- **覆盖度**：A 元数据（作者/单位/脚注/版本/许可/README 链接）已核（CC BY 4.0、提交日期、`cs.AI` 已用 abs 页复核），渠道发布未核；B 全部数字与 Table 1–5 回渲染页/文本核；C 原文无编号公式，自建流程式逐符号对照 §3；D 所有 §、Table、Figure、Appendix 引用回原文确认；E 声称与引号逐句核，中文转述去引号；F Figure 1 对照；G 核心消融 Table 2–5 均在主要结果覆盖；H 全文与 audit/README 一致性核对；I 方法符号表、前置知识、符号定义检查。另派独立子 agent 对修复前快照（`131e875f…`）做只读审计，其报告当时读到的是部分修复后的 `babefdc…`；已采纳其 `T_t` 配对/下标、$\Gamma$ 未定义、`k` 表述、Appendix A 指向、“耗尽预算”措辞等条目（见上第 11 条），其余核实项无异议。

### 表格与数字核对

- **Table 1（p7）**：20 个方法行，逐格与渲染页核对。正文 §4.2 写 GPT-4 “25.41% and 22.95%”，表内为 25.4% 与 23.0%（正文多给了两位、表格取整）。Hypertree Proof Search 在 valid 上是 cumulative 58.6%，test 上是 64×5000 的 41.0%，两格来自不同配置行。DeepSeek-Prover 行：cumulative 60.2%/52.0%，且 test 各档 1 (greedy) 30.0%、64 与 128 均为 46.3%、8192 48.8%、65536 50.0%。
- **Table 2（p7）**：4 行（`-`、Mathlib、Autoformalized Statements），3 个数值列。`-` 行 25.4/27.5 与 Table 1 的 DeepSeekMath-Base 7B 行一致；Mathlib 0.238B → 30.3/31.2；Autoformalized 3.108B → 48.8/42.6。按表注标题为 pass@128。
- **Table 3（p8）**：2 行；高分档 48.8/42.6，低分档 41.4/38.1。正文说 “outperformed ... by 4.5%”：test 差值 42.6−38.1=4.5 个百分点，valid 差值 48.8−41.4=7.4 个百分点；4.5 只对应 test 列（本档案复算）。
- **Table 4（p8）**：iteration 0–4；valid 38.1、45.1、49.2、54.5、59.4；test 34.0、39.3、41.4、45.1、46.3。表注 pass@128。
- **Table 5（p8）**：1,000 / 10,000 / 100,000 / 1,000,000 / 8,066,621；valid 22.95、32.79、36.07、39.34、42.62；test 24.18、31.97、37.7、38.11、40.16。100,000 行的 test 原文只写一位小数 `37.7%`，照抄。
- **数据计数**：869,659 道非形式题（§3.1）；712,073 条高质量陈述（§3.2）；8,066,621 条数据（Table 5 末行）与摘要“8 million formal statements with proofs”一致（约 806.7 万）。原文没有说明 712,073 条陈述如何变成 8,066,621 条陈述-证明对（每陈述多证明、多轮累计、否定证明是否计入等均未给出拆分）。
- **FIMO 计数**：摘要 `5 out of 148`，§4.2 `149 formal problems`，正文先证出 4 题（100 次/题）再在 4096 次/题下多证出 1 题，共 5 题；GPT-4 为 0 题。
- **训练超参**（§4.1）：DeepSeekMath-Base 7B，global batch size 512，常数学习率 $1\times10^{-4}$，6,000 步 warmup，合成数据微调；原文未给总训练步数、总 token 数、GPU 型号与数量/时长。
- **验证环境**（p3 脚注）：Lean 4 `v4.7.0-rc2`，mathlib commit `64528268b3c2cf578639bc479828882a9ecd3a82`。Appendix A.4 给出验证前缀（约 80 个 Mathlib import，`import Aesop`、`set_option maxHeartbeats 0`、`set_option trace.aesop true`、`set_option trace.aesop.proof true`、`open Nat Real Rat BigOperators`）。

### 主要数字回查

- miniF2F-test 上 DeepSeek-Prover 52.0%（cumulative）相对 GPT-4-turbo 0409 的 23.0%（64 次）高 29.0 个百分点，相对 Hypertree Proof Search 的 41.0%（64×5000）高 11.0 个百分点（本档案复算）；miniF2F-valid 上 60.2% 相对 HPS 58.6% 仅高 1.6 个百分点（本档案复算）。
- “至少 20% 的自动形式化陈述是错误的”见 §3.3 原文 “at least 20% of the formal statements generated by our model, even after quality filtering, were incorrect”。
- “由 712,073 条高质量陈述生成 8M 数据”未在原文出现；笔记只把 712,073 与 8,066,621 分列为两阶段计数，不写推导。
- 评分的 5 个标准与五档评级取自 Appendix A.1；原文评分 prompt 的格式要求写 “Translate the code to natural language:”，正文只有这一个词与“数学陈述”不符，照原文保留并注明。
- 假设否决例子（§3.2、§5.2）与 determinant 完整证明例子（§5.1）均来自原文文本；例子中的 Lean 代码只核对原文抽取，未在 Lean 中编译。

## 原文自身的表述张力

1. **FIMO 题数 148 vs 149**：摘要写 `5 out of 148 problems`；§4.2 写 `FIMO benchmark comprises 149 formal problems`。同一小节又同时写 100 次证出 4 题、4096 次多证出 1 题（合计 5 题），与摘要的 5 吻合，但分母不一致。
2. **同一 pass@128 指标在不同消融表里给出多套终值**：Table 2 的 Autoformalized Statements 与 Table 3 的高分档均为 48.8%/42.6%；Table 4 的 iteration 4 为 59.4%/46.3%；Table 5 的 8,066,621 条数据为 42.62%/40.16%。Table 4 的 iteration 0（38.1%/34.0%）与 Table 3 低分档（41.4%/38.1%）数值形态相近（valid/test 有 38.1 交叉）。原文没有说明这些消融的训练数据配比、模型初始化与采样预算是否一致，不能把跨表数值直接当同设置对比。
3. **“4.5%”只对 test 成立**：§4.3.2 称高分数据比低分数据高 4.5%，按 Table 3 复算 test 为 +4.5 个百分点、valid 为 +7.4 个百分点；正文没有说明取的是哪一列。
4. **Table 5 文字与数据关系**：§4.3.4 称性能 “improves proportionally to the exponential increase in dataset size”；表内从 1,000 到 8,066,621（约 8,000 倍）时 test 24.18→40.16（+66% 相对），并非按数据量比例增长，更像随 log 规模递减的收益。按“文字只是宽松描述”理解，不做数值结论。
5. **Table 1 正文与表格的 GPT-4 数字精度**：正文写 25.41%/22.95%，表内写 25.4%/23.0%；属于四舍五入差异。
6. **“8M 数据”与 712,073 条高质量陈述的关系未交代**：从 712,073 条陈述到 8,066,621 条陈述-证明对的扩增机制（多条证明 / 多轮 / 否定命题）原文只在方法中分别描述，没有给出计数映射；不能据此推断平均每条陈述生成了多少证明。

## 核对凭据

- PDF：`https://arxiv.org/pdf/2405.14333v1`，601,408 B，17 页，sha256 `5731f6e680035a6aab3e35f11eedcc558b7939de5b290a589f43322251eb3e04`，抓取命令 `curl -sL --max-time 120 -w '%{http_code} %{size_download}\n' https://arxiv.org/pdf/2405.14333v1 -o p.pdf`，HTTP 200，`size_download` 601,408 与内容长度一致（未取得独立 `Content-Length` 头，已用 `%%EOF` + `gs ... pdfpagecount` = 17 校验）。
- HTML：`https://arxiv.org/html/2405.14333v1`，317,247 B，sha256 `320ac3889657434eef9200cbd986ef9c33d11cd097a69a880b3ab82b1497f2d9`；页面完整（curl 退出码 0），含 1 张 Figure（`pipeline.png`），图号与 PDF 一致，无 HTML→PDF 偏移。
- 图片资产：`pipeline.png` 127,807 B，1330×709，sha256 `bf4259ee7854d223be1adb0d96d91f0eacc6ebf7f744949690953aa6dd5d781a`；成品 `assets/figure1-pipeline.png` 与其 SHA-256 相同（整图复制）。与 PDF p4 在 150 dpi 的渲染页目视对照。
- 渲染页：p1、p4、p7、p8 以 PyMuPDF `get_pixmap(dpi=150)` 输出，p7 用于 Table 1 逐格核对，p4 用于 Figure 1 对照。
- 否定性检索：全文无编号公式（检索 `Eq`、`Equation` 无命中）；HTML `ltx_figure` 计数 1；未运行代码、未复现实验。
- 外部资料：仅使用 arXiv 官方 abs/PDF/HTML；论文未给代码仓库或数据链接，本次未检索 GitHub/Hugging Face 或后续版本状态。2026-12-31 抓取。

## 工程实现与外部资料

- **实现路径**：整段证明生成（一次前向生成完整 Lean 4 证明脚本），推理端不依赖与验证器的逐步交互；数据端由 Lean 4 批量编译验证。模型在 DeepSeekMath-Base 7B 上微调；原文没有说明是否全参数或参数高效微调。
- **prompt 与流程**：§3.1 的自动形式化 prompt 只要核心声明；Appendix A.1 的评分 prompt 要求先自然语言解释、再分析、最后给五档评级；Appendix A.4 的验证前缀展示实际编译上下文与 `maxHeartbeats 0`（关闭心跳限制）。原文未给采样温度、top-p、最大生成长度、超时和每方向尝试数 $k$ 的取值。
- **成本**：没有报告 GPU 型号/数量/小时、数据合成总采样数或每轮耗时；结果只有 miniF2F 的 pass@$k$ / cumulative 与 FIMO 的证出题数。
- **发布状态（v1）**：论文没有给仓库、数据下载链接或许可；摘要/结论使用将来时 “will be made available”，Broader Impact 称直接释放 code、model、data。本次未验证 2026 年是否有后续公开仓库或数据集。
- **工程备注**：论文的“至少 20% 错误”是驱动双分支搜索的设计动机，但未报告错误陈述的检测率、并行早停节省了多少采样，也未单独消融假设否决；阅读时不要把机制描述当作已量化的效率收益。

## 迁移索引

- 本笔记为 2026-12-31 首次创建，无迁移索引。
- 同仓库相关条目：DeepSeekMath（00057，`notes/papers/2402.03300-v3-deepseekmath/note.md`）为基座来源；DeepSeek-Prover-V1.5（00244）与 DeepSeek-Prover-V2（00249）尚为 README 中待生成笔记条目，本次未读。
