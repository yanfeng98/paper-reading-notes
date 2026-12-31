# DeepSeek-VL 复核档案

## 来源与版本

- 论文：DeepSeek-VL: Towards Real-World Vision-Language Understanding。
- arXiv：2403.05525；提交历史为 v1（2024-03-08 18:46:00 UTC）与 v2（2024-03-11 16:47:41 UTC），v2 是最新版；分类只有 `cs.AI`；abs 页无 journal ref，Comments 只写 “this https URL”；许可路径 `licenses/nonexclusive-distrib/1.0/`，不是 CC。
- 基准版本：v2，33 页，6,079,366 B，sha256 `09e6a250407a046b156a0f97c81ac681b57983d89c8287ccdc77d51e379692b9`，文件尾有 `%%EOF`，抓取日期 2026-12-31。
- HTML 辅助版：`https://arxiv.org/html/2403.05525v2`，325,256 B，sha256 `bf7de8c739aa8be2444d83b8494a242692f8b4be325fdf6ef544d4168181a024`，用于正文文本抽取与 Figure 3 原始资产；与 PDF 同版本。
- v1 未单独下载比较；v2 为最新版，未发现需要以旧版为基准的情形。
- README 00240 的编号列指向 `https://arxiv.org/abs/2403.05525`，无本地归档 PDF；本笔记按官方 v2 阅读。
- 作者脚注：PDF p1 只有 `∗ Equal contribution`、`† Work done during the internship at DeepSeek-AI`、`‡ Project lead`，以及 `{neal, liuwen, bo}@deepseek.com`，没有通讯作者姓名；HTML 的 author notes 带有 `ltx_role_correspondent` 的空标签 `Corresponding author:`（后面直接接 Equal contribution 脚注，未指人），本笔记按 PDF 写“PDF 未标通讯作者”。
- 项目仓库：`https://github.com/deepseek-ai/DeepSeek-VL`，GitHub API 返回 MIT、创建 2024-03-07、`pushed_at` 2024-04-24、默认分支 `main` 的 HEAD `681bffb4519856ad27cc17531aacde31ddf6f1a7`（2024-04-24）、约 4,193 stars（2026-12-31 查询）。README 的 Release 段（2024-03-11）列出 `DeepSeek-VL-7B-base`、`DeepSeek-VL-7B-chat`、`DeepSeek-VL-1.3B-base`、`DeepSeek-VL-1.3B-chat`；代码徽章为 MIT，模型徽章为 `LICENSE-MODEL` / Model Agreement。未运行仓库代码。Hugging Face 本次 `curl` 超时（HTTP 000），模型权重页与权重许可未核。

## 阅读范围与核对手段

- 读全文 33 页的正文（§1–§5）、Table 1–10、Figure 1–14 的图注及 Appendix A；参考文献只按正文引用需要查阅，未逐条通读。
- 已渲染并查看以下页面（PyMuPDF，170 dpi，1406×1988）：p1（作者脚注、摘要）、p4（Figure 1）、p7（Table 1）、p8（Table 2）、p9（Table 3）、p12（Figure 3）、p14（Figure 4）、p16（Table 4）、p17（Table 5/6）、p18（Table 7）、p19（Figure 6/7）、p20（Table 8/9、Figure 8）、p21（Figure 9）、p22（Figure 10、Table 10）。
- 未渲染 Figure 2（p11）、Figure 5（p15）与 Appendix A 的 Figure 11–14（p30–33）；这些是可视化对话示例，正文没有从中取数。其余纯文字页通过 PDF 文本抽取与 HTML 文本交叉阅读。
- 论文没有编号公式：HTML 只有 22 个行内 `<math>` 标签（如乘号、指数），检索 `Eq`/`Equation` 无命中；笔记中的维度等式是为复述 §3.1 数据流自建的记号，不是原文公式，已在正文声明。
- Figure 3 采用 arXiv HTML 的独立资产 `https://arxiv.org/html/2403.05525v2/training_stage_2.png`（2039×815，119,011 B，sha256 `91d32c7ba6ab6f94adbfdfa4abc0e05909f65641e4d937bd1cb73a1398f8e145`），整图复制，未裁剪；已与 PDF p12 的渲染图对照（三阶段标题、模块图标、冻结/解冻标记一致）。
- Figure 4 从 PDF p14 以 400 dpi 裁剪，clip `Rect(68, 82, 528, 478)` pt，成品 2557×2201，sha256 `ae7b4dadfb4ac3167d56cd62a6a185a6b2b18f44c3f8c8647d43dc5118782144`；四边最小像素值均为 255（无黑边/越界），逐项检查六个面板标题、图例、坐标轴标签、刻度与底部 x 轴标签均在框内。没有使用 HTML 的 `ablation_ratio.svg`，避免 MSVG 渲染器丢线。
- Figure 6/7 的柱/标签数值从 p19 的 170 dpi 渲染页读取（Figure 6 为数据标签，Figure 7 为堆叠条内的计数）；Figure 6 标签与 PDF 文本层一致，Figure 7 另以 400 dpi 局部裁剪（clip `Rect(60, 280, 540, 500)` pt）复核；未做像素测量。Figure 10 只用于定性判断（SigLIP+SAM 的损失曲线最低），未报读数。
- 未训练模型、未运行论文仓库代码、未复现实验。

## 复核记录

2026-12-31 初读并核对；无前版笔记。

### 表格与算术

- **Table 1（p7）**：7 个类别、33 个数据集条目；占比 13.1+11.1+2.1+0.4+1.2+2.1+70.0=100.0%。文档 OCR 的 2.1% 一行在正文中对应 arXiv rendered markdown；Web Code 的 0.4% 对应 WebSight 与 GitHub notebook 抓取的 Python plots。
- **Table 2（p8）**：5 个类别、13 个数据集条目；占比 10.5+35.5+4.1+2.0+47.9=100.0%。Table 2 第一行的 “taxonomy (Figure 3)” 指错，分类法实际是 Table 3，Figure 3 是训练管线。
- **Table 3（p9）**：主类 8 个：Recognition、Conversion、Analysis、Commonsense Reasoning、Logical Reasoning、Evaluation、Multi-graph、Safety；多数主类下有二级/三级任务（如 Recognition 下 Global/Local Description 与 OCR and Transcription），Evaluation 与 Safety 的 Secondary Category 为 `-`，只列 Tertiary Category 任务。
- **Table 4（p16）**：超参数逐格核对；1B 与 7B 的 stage 1/2/3 学习率、调度器、步数、batch、序列长度与表一致。按 steps × batch × sequence length 复算（假设 batch 以序列计）：stage 1 为 15,000×256×512=1,966,080,000；1B stage 2 为 96,000×1024×4096=402,653,184,000；7B stage 2 为 42,000×2304×4096=396,361,728,000；stage 3 为 10,000×256×4096=10,485,760,000。两档 stage 2 都约 4.0×10^11 token（本笔记复算）。
- **Table 5（p17）**：13 个模型行 + 3 个分组标签行（Close-source LMMs、Open-source 13B LMMs、Open-source 7B LMMs），9 个指标列（另加 LLM 列）；主笔记摘录 7 行并逐项列出省略的 6 行（Gemini Pro、Qwen-VL-Plus、Qwen-VL-MAX、VILA、EMU2-Chat、Qwen-VL-Chat），保留全部 9 个指标列；全表数值已在渲染页逐格核对。原文粗体未复刻（表内无下划线）。
- **Table 6（p17）**：6 个模型行（5 个基线 + DeepSeek-VL 1.3B），9 个指标列；MobileVLM/MobileVLM V2/LLaVA-Phi 只在 MMB、POPE 以及 LLaVA-Phi 的 MMVet 上有值，其余多为 `-`；这限制了“1.3B 同规模领先”的结论范围。
- **Table 7（p18）**：5 个 benchmark × 3 个模型列，逐格核对；按 `page.get_text('dict')` 的字体名（`URWPalladioL-Bold` vs `URWPalladioL-Roma`）核对，粗体出现在：HellaSwag 68.5（DeepSeek-LLM 7B Chat）、MMLU 52.4（DeepSeek-VL 7B Chat）、GSM8K 63.0（DeepSeek-LLM 7B Chat）、MBPP 35.2（DeepSeek-VL 7B Chat 与 DeepSeek-LLM 7B Chat 两格）、AGIEval 27.8（DeepSeek-VL 7B Chat）；1B Chat 列没有粗体。笔记未复制粗体。1B Chat 的数值为 56.0/32.5/18.0/10.0/14.0（HellaSwag/MMLU/GSM8K/MBPP/AGIEval）。
- **Table 8（p20）**：4 个 Stage 1 步数档；每行 5 项指标的简单平均与 Average 一致（57.5、55.1、55.5、55.6）。
- **Table 9（p20）**：3 行阶段组合；第 2、3 行按 5 项显示值复算并四舍五入到一位后与 Average 一致（61.74→61.7、62.42→62.4）；第 1 行显示值之和 286.7，/5=57.34，表列 Average 为 57.4（相差 0.06，可能是未舍入原始值的取整）。
- **Table 10（p22）**：逐格核对；按“OCRBench 分数除以 1000 换算为百分制，再与其余 6 项等权平均”复算，5 行 Average 均与表一致（Token Pooling-W 55.514、Token Pooling-H 54.243、Hybrid MLP 55.900、Shared MLP 55.243、Separate MLP 54.471）。表注只说“divide the OCRBench by the total number of questions”，没有写总题数为 1000；1000 是与表内 Average 全部吻合的取值（本档案推断，来自 OCRBench 计分与复算）。因此 Hybrid MLP 的 Average 第一，但单项只在 MMC（60.1）与 POPE（87.8）最高，其余五项均有更高者：MMB 61.7 < Shared MLP 62.0，SEED 62.9 < Separate MLP 63.1，ScienceQA 56.6 < Token Pooling-W 57.7，MMMU 31.3 < Token Pooling-H 32.0（也低于 Token Pooling-W 31.6），OCRB 309 < Shared MLP 318。
- **Figure 6/7（p19）**：Figure 6 的柱标签读数：TOTAL SCORE 为 4.55/4.65/5.65/6.3（InternLM-XComposer2-VL/CogVLM-17B/DeepSeek-VL-7B/GPT-4V，顺序下同）；Recognition 5.71/4.76/7.01/7.14；Conversion 4.09/4.09/6.82/7.73；Analysis 4.21/5.26/4.74/4.47；Commonsense 5.22/6.96/6.52/6.74；Logical 3.21/1.43/4.29/5.36；Multi-Images 3.75/3.75/3.13/8.13；Evaluation 3.75/2.5/3.75/3.75。Figure 7 的堆叠条计数：vs Fuyu-8B 为 91/6/2（win/tie/lose），vs CogVLM-17B 为 61/25/13，vs InternLM-XComposer2-VL 为 57/29/13，vs GPT-4V 为 21/34/44；每行合计 99。
- **Figure 4（p14）**：以 400 dpi 裁剪放大确认图例只有 Multimodal:Language=10%:90%、25%:75%、60%:40%、75%:25%、100%:0% 五档；图例中 `Language` 拼作 `Langauge`。正文 §3.2.2 说最终选择“language to multimodal data of roughly 7:3”，Table 1 的 text-only 为 70.0%；Figure 4 图注却写 “multimodal:language=70%:30%”，与正文口径相反；图例也没有 70:30 一档。Table 1 中 30% 多模态 + 70% 文本与“语言:多模态=7:3”一致，按此理解正文与图表；图注是原文自身的口径/标签张力。
- **Figure 1（p4）**：18 格（9 组 Prompt/Response）可视化示例，清晰度只适合整页查看；未从中取数，也未收入笔记（笔记只放 Figure 3 与 Figure 4 两张关键图）。

### 主要数字回查

- 7B 结果在 Table 5：MMMU 36.6、CMMMU 37.9、MMB 73.2、MMC 72.8、SEED 70.4、OCRB 456、POPE 88.1、MathV 36.1、MMVet 41.5。MMB/MMC/SEED 的“同级开源领先”成立（SEED 70.4 高于 LLaVA-Next 7B 70.2、CogVLM 68.8；低于 LLaVA-Next 13B 71.9）；MMMU 低于 Yi-VL 37.8、CogVLM 37.3 与未列入笔记摘录表的 Qwen-VL-Chat 37.0；MMVet 低于 CogVLM 54.5、Qwen-VL-Chat 47.3 与 LLaVA-Next 13B 48.4。MathVista 36.1 高于所有开源的 26.4/30.0/33.8/34.7/34.6/35.3/28.0（含 13B），低于 GPT-4V 47.8。
- 1.3B 结果在 Table 6：MMMU 32.2、CMMMU 27.4、MMB 64.6、MMC 61.3、SEED 66.7、OCRB 409、POPE 87.6、MathV 31.1、MMVet 34.8。Table 6 基线中仅有 MMB/POPE/MMVet 可比；1.3B 对 2.7B 参数比 1.3/2.7≈48.1%（原文“close to half”成立）。
- “1.3B 在 MathVista 上与 7B 开源模型可比”这一说法：31.1 低于 Qwen-VL-Chat 33.8、CogVLM 34.7、LLaVA-Next 7B 34.6，高于 LLaVA-1.5 7B 26.4、EMU2 30.0、Yi-VL 28.0；只能说处于 7B 开源区间内，原文未限定“可比”的含义。
- 语言基准（Table 7）：DeepSeek-VL-7B Chat 相对于 DeepSeek-LLM-7B Chat，HellaSwag −0.1、MMLU +3.0、GSM8K −8.0、MBPP 0.0、AGIEval +8.5；作者称“多数基准持平或超过”，但 GSM8K 明确下降 8 分，正文明确承认。
- 人工评测的“over 60%”说法：对 Fuyu-8B 为 91/99=91.9%，对 CogVLM-17B 为 61/99=61.6%，对 InternLM-XComposer2-VL 为 57/99=57.6%；若按三个开源对手的胜场合计为 209/297=70.4%。单看 InternLM 不到 60%；笔记直接报告胜/平/负计数，不照搬该句。
- 人工评测类别数：Table 3 主类 8 个（含 Safety），§4.3 说人工集 100 题分 7 类并称与 Table 3 相同；Figure 6 的 7 个分项为 Recognition/Conversion/Analysis/Commonsense/Logical/Multi-Images/Evaluation，没有 Safety，与 Table 3 的 8 类不一致。Figure 7 又说 99 个测试样本，§4.3 为 100 题。
- Table 10 的 Average：按 OCRB/1000 折算后复算与表一致（见上）；原文表注没有明确写 1000，属于本档案的推断。

### 2026-12-31 复核（check-paper-note）

- **基准重取与校验**：重新下载官方 v2 PDF（HTTP 200，6,079,366 B，33 页，文件尾 `%%EOF`，sha256 `09e6a250407a046b156a0f97c81ac681b57983d89c8287ccdc77d51e379692b9`，与初读记录一致）；HTML v2 325,256 B，sha256 `bf7de8c739aa8be2444d83b8494a242692f8b4be325fdf6ef544d4168181a024`；abs 页提交历史仍只有 v1/v2、分类 `cs.AI`、许可 `nonexclusive-distrib/1.0/`。用重下的 PDF 以同一 clip（p14，`Rect(68,82,528,478)` pt，400 dpi）重裁 Figure 4，得 2557×2201、sha256 `ae7b4dad…`，与 `assets/figure4-modality-ratio.png` 一致。GitHub API 复核：MIT、创建 2024-03-07、HEAD `681bffb…`（2024-04-24）、4,193 stars（2026-12-31）；Hugging Face 再次 curl 超时（HTTP 000）；`LICENSE-MODEL` 首行为 `DEEPSEEK LICENSE AGREEMENT`（Version 1.0, 23 October 2023）。
- **快照与方式**：`note.md` 复核前 sha256 `8bcffe63f7609fff20d91c55e617c1d5c989606aabd0662327138c44b31dd43c`；复核后 `99f6c41f72c89ce947769ff5e9249eafcd2b1ab263b58a1990c50a35b1f503d8`。独立子 agent 按 snapshot 对 A–I 做只读审计（网络渠道项由主 agent 另核）；主 agent 逐条回原文/渲染页复验后统一修复。Figure 6/7 以 p19 的 170 dpi 渲染与 400 dpi 局部裁剪（clip `Rect(60,280,540,500)` pt）复核；Figure 6 标签同时与 PDF 文本层交叉。
- **已修正**：
  1. 作者行补上 `Haoyu Lu` 的 `†`（p1 为 `*1†`），`†` 说明改为“在 DeepSeek-AI 实习期间完成”；写明 PDF 未标通讯作者，只列联系邮箱。
  2. `Table 5` 分组标签行由 4 改为 3（Close-source LMMs、Open-source 13B LMMs、Open-source 7B LMMs）；删除“下划线未复刻”（表内无下划线）；“数值逐格转写”改为“摘录 7 行按原表逐格核对转写”。
  3. `DeepSeek-LLM（1.3B/7B）` 改为基座 `DeepSeek-LLM-1B/7B`（对应 VL 型号 1.3B/7B）。
  4. 自建数据流公式补出拼接后的 `$\mathrm{MLP}_{\mathrm{out}}$`（原文在 §3.1 分别称 “another layer of MLP” 与 “embedding layer”，本笔记按同一最终映射理解并标为推断）；符号表补齐 `SigLIP/SAM`、`MLP_s/MLP_h`、`MLP_out`、`GeLU`；删掉无对应标记的“标注复算”说明；删除“原文没有给是否共享权重”的错误表述，改为“正文采用 Hybrid MLP，未给各层隐藏维度与卷积核大小”；前置知识加“本笔记补充（前置）”声明，删去无原文依据的“ViT-B 主干”与 CLIP-blind pairs 的“语义标签接近”扩写。
  5. `Table 10` 反例补全：Hybrid MLP 只在 MMC 60.1 与 POPE 87.8 上单项最高，另五项均非最高（补 MMMU 31.3 < Token Pooling-H 32.0、ScienceQA 56.6 < Token Pooling-W 57.7；原列 MMB、SEED、OCRB 保留）；`audit.md` 的 Table 9 复算注明第 1 行显示值 57.34 与表列 57.4 的 0.06 舍入差，第 2/3 行与 Average 一致。
  6. `Table 3` 改为“多数主类下分二级、三级；Evaluation 与 Safety 的 Secondary Category 为 `-`”；`Table 8` 消融改为“训练步数（原文称扩大 data scale，列名为 Stage 1, Training Step）”。
  7. 人工评测补注：Figure 6 的 7 个分项不含 Table 3 的 Safety；Figure 7 只用 99 个样本做总体比较、未按类别拆分（删去“都只覆盖 7 个类别”的推断）；总分 6.30 改为图中标注 6.3；audit 的 6.30/2.50 同步改为 6.3/2.5。
  8. Figure 3 图注说明 Stage 3 火焰标在整个 Hybrid Vision Encoder 外框上、按 §3.2.3 只训练 SigLIP-L；在 audit 的原文张力中增列 Fig. 3 图标粒度一条；删去图注中的核对过程句。
  9. Figure 4 图注补注原文图注把比例方向写成 multimodal:language=70%:30%、图例无 70:30 档；主要结果对 Figure 8 图注首句的误写加说明；`audit.md` 中 Figure 8 的“内容互换”改为“图注首句用错词”，并删除“GPT-4V 多数维度与 Analysis 有出入”的过度解读。
  10. 其余文字修正：删去“出图侧的”；“特征拼接”改为“嵌入拼接（Embedding Concatenation）”；Table 8 段由“扩充数据”改为“扩充训练步数”；§5 说明补上“主流 projector 式预训练有局限”的概述；`MMMU/MMVet` 反例补上未列入摘录表的 Qwen-VL-Chat 37.0/47.3；语言分布改为“未报告训练数据的完整语言分布或分语言评测结果”；`PPL 约 2.24` 改为“2.24 以上”；补 Multi-choice PPL 的一句解释；Figure 1 的 audit 计数改为 18 格（9 组 Prompt/Response）。
  11. `audit.md` 的“本笔记推断/本笔记换算”（note 无对应文字）改为“本档案推断/本档案换算”。
- **未采纳的子 agent 条目**：`note.md` 末尾 `<!-- 维护档案见同目录 audit.md -->` 保留——check-paper-note 与 read-paper-blog 都允许“维护档案”这类中性注释（不是“复核记录/复核档案”指针），`grep` 也无匹配；其余独立审计条目均经主 agent 回原文复核后采纳并修复。
- **仍未核**：Hugging Face 模型页与权重许可（curl 超时，HTTP 000，来源信息继续标注未核）；论文没有给数据许可、总数据量与完整语言分布；未运行论文仓库代码或复现实验。

## 原文自身的表述张力

1. **多模态:语言配比方向与图例**：§3.2.2 写“language to multimodal data of roughly 7:3”，Table 1 的 text-only 为 70.0%；Figure 4 图注却写“multimodal:language=70%:30%”（方向相反）。Figure 4 图例只有 10:90、25:75、60:40、75:25、100:0 五档，没有 70:30；Figure 8/9 的图注所标消融标签又是 Multimodal:Language=60%:40%，与最终模型的 7:3（或 30:70）不同。另有图例拼写 `Langauge`。
2. **Figure 8 的图注首句**：Figure 8（p20）的图例与曲线是 `w/o group by modality` 对 `w/ group by modality`，图注却以“Comparative analysis of modality warmup...”开头，把 modality grouping 误写成 warmup；Figure 9 才是 modality warm-up，其图注与图例一致。§4.4 “Scale Up Projector Training” 段又说结果 depicted in Figure 8，但 projector/stage 1 数据扩展的结果在 Table 8，不在 Figure 8。
3. **人工评测类别数与 Table 3 不一致**：Table 3 有 8 个主类（含 Safety）；§4.3 写 100 题分七类并称与 Table 3 相同，Figure 6 实际只画 7 个分项且没有 Safety；Figure 7 又写 99 个测试样本。
4. **“超过 60% 的情况优于开源模型”**：按 Figure 7 的计数，对 InternLM-XComposer2-VL 是 57/99=57.6%，不到 60%；只有把三个开源对手的胜场合计 209/297=70.4% 才超过 60%。对 GPT-4V 的计数为 DeepSeek 胜 21、平 34、负 44，正文只说“comparably exceptional performance”。
5. **模型规模命名**：摘要写“1.3B and 7B”，§5 结论写“1.3B and 6.7B”，Table 4 列头写“DeepSeek-VL 1B”，Table 6/7 写“1.3B / 1B”，Table 5 写“7B”；正文 §3.1 写“DeepSeek-LLM-1B”与“DeepSeek-LLM-7B”。同一组模型在 1B/1.3B 与 7B/6.7B 之间混用，原文未解释差异。
6. **Table 2 的交叉引用**：Table 2 的 “SFT data based on taxonomy (Figure 3)” 应为 Table 3（分类法），Figure 3 是训练管线。
7. **训练 step 与消融规模**：Table 4 阶段 2 步数 1B 为 96,000、7B 为 42,000，但 §4.4 的视觉编码器比较为效率把阶段 2 训练步数减到 8,000；Figure 10 只比较 8000 步训练损失，不是完整训练结果。
8. **Figure 3 Stage 3 的图标粒度**：图中 Stage 3 把火焰图标放在整个 Hybrid Vision Encoder 外框上，未分别标出 SigLIP-L 可训练、SAM-B 冻结；§3.2.3 正文明确只训练 SigLIP-L，SAM-B 因显存限制冻结。图注只写 low-resolution vision encoder SigLIP-L、VL adaptor 与语言模型被训练，未解释图标的粒度。

## 核对凭据

- PDF v2：6,079,366 B，33 页，sha256 `09e6a250407a046b156a0f97c81ac681b57983d89c8287ccdc77d51e379692b9`；`%%EOF` 存在；下载到 `~/tmp/deepseek-vl-v2/paper.pdf`。
- HTML v2：325,256 B，sha256 `bf7de8c739aa8be2444d83b8494a242692f8b4be325fdf6ef544d4168181a024`；curl 实测 `http=200 size=325256`。
- 渲染：PyMuPDF 170 dpi，整页 PNG 共 14 张（p1、p4、p7、p8、p9、p12、p14、p16、p17、p18、p19、p20、p21、p22，1406×1988）；Figure 4 局部裁剪 400 dpi，clip `Rect(68, 82, 528, 478)` pt，成品 2557×2201。
- Figure 3 资产：`https://arxiv.org/html/2403.05525v2/training_stage_2.png`，2039×815，119,011 B，sha256 `91d32c7b…`；Figure 1/2/5 资产另见 HTML（`sample.png` 1648×2039、`sample6.png`、`sample7.png` 等），本笔记未收入。
- Figure 4 资产：未使用 HTML `ablation_ratio.svg`；裁剪来自 PDF p14；图例在 400 dpi 局部裁剪上复核为 10:90/25:75/60:40/75:25/100:0。
- arXiv abs 页：`https://arxiv.org/abs/2403.05525`（2026-12-31 抓取）；提交历史 v1/v2；许可 `licenses/nonexclusive-distrib/1.0/`。
- GitHub API：`https://api.github.com/repos/deepseek-ai/DeepSeek-VL`（2026-12-31 查询）；`commits?per_page=1` 返回 HEAD `681bffb4519856ad27cc17531aacde31ddf6f1a7`（2024-04-24T05:01:06Z）。
- 未核项：Hugging Face 模型页/权重许可（curl 超时，HTTP 000）；论文未给数据许可与数据总样本数（只有占比与部分子集计数）。

## 工程实现与外部资料

- **训练框架**：HAI-LLM（High-flyer）。视觉编码器与文本 embedding 合成流水线第一段；因为第一层不适合张量并行，视觉编码器前向在所有张量并行 rank 上重算。视觉编码器导致各层耗时不均，作者重新划分流水线各 rank 的层数；其余部分同 DeepSeek-LLM，采用 3D 并行与计算-通信重叠。
- **算力**：7B 为 64 节点 × 8 张 A100、5 天（512 卡 × 5 天 = 2,560 卡·天，本档案换算）；1B 为 16 节点、7 天（原文未写每节点卡数，不能换算总卡数或总卡·天）。原文未给分阶段 GPU 小时数、tokens/s 或推理延迟。
- **数据处理**：arXiv 文档用 Nougat 工具渲染成图文对；电子书用 HTML 渲染工具；GitHub notebook 的图表按 MATCHA 式逆向渲染；WebSight 用于 UI 逆向渲染。这些是论文的工程描述，没有给出清洗规则的完整细节。
- **接口/适配器细节**：SAM-B 的来源与 ViTDet 出处见论文引用的 Kirillov et al. (2023) 与 Li et al. (2022)；上文“前置知识”中的背景补充不是原文新增。论文没有给各层 MLP 的隐藏维度与卷积核大小；Table 10 比较了 Shared/Separate/Hybrid 三种 MLP 方案，正文采用 Hybrid MLP。
- **模型与代码发布**：GitHub README 标明代码 MIT、模型 Model Agreement；Release 2024-03-11 列出 1.3B/7B 的 base/chat 四个模型；Hugging Face 页面本次不可达，权重是否公开可下载只据 README，没有实际下载核验。
- **外部资料使用**：SigLIP、SAM、CLIP-blind pairs（Tong et al. 2024）、LLaVA/InstructBLIP、ShareGPT4V 等均按论文引用理解；未另取外部论文做数字对照，唯一外部核验是 GitHub API 与 arXiv abs/HTML/PDF。

## 迁移索引

- 新笔记；对应 README 00240。无旧目录、无历史版本可迁移；`note.md` 与 `audit.md` 首次建立。
