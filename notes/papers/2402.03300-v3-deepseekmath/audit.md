# DeepSeekMath — 复核档案

本文件不属于读者版笔记，不参与站点构建；记录版本、核对凭据与原文自身的问题，供下次复核复用。

## 1. 版本与文件

- **论文**：DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models
- **arXiv**：2402.03300；abs 页 Subjects 为 `cs.CL; cs.AI; cs.LG`；提交历史 `[v1] 2024-02-05`、`[v2] 2024-02-06`、`[v3] 2024-04-27`。
- **本笔记基准**：v3 官方 PDF。
  - URL：https://arxiv.org/pdf/2402.03300v3
  - 字节数：1,844,642 B
  - sha256：`6cc20b3c5b8d25b8b53868fc4ec1792c144f07d67bdf7395138efd4422197e7b`
  - 页数：30（`gs` 解析）
  - 文件尾：`%%EOF` 存在
  - metadata：`producer=pdfTeX-1.40.25`，`creationDate=D:20240430002521Z`，`modDate` 同
- **README 00057 指向的上游副本**：
  - `https://raw.githubusercontent.com/yanfeng98/paper-is-all-you-need/main/papers/00057-GRPO.pdf`
  - 字节数：3,180,739 B
  - sha256：`159f4255da65cc2534ea162bf7b4be95576b159b2e070fcea8b4d5aa50badf5a`
  - 页数：30
  - metadata：`producer=iOS Version 18.4.1 (Build 22E252) Quartz PDFContext`，`creationDate=D:20250508150438Z00'00'`
  - 第 1 页水印：`arXiv:2402.03300v3 [cs.CL] 27 Apr 2024`
  - 结论：**同一 v3 的 iOS 重导出**，不是另一个版本。抽取全文后，两者全部 345 个百分比值（含重复）按多重集比较完全一致；`776K`、`144K`、`120B`、`35.5M`、`40B HTML`、`98%`、`64 outputs`、`0.04`、`1e-6`、`2e-5`、`5e-5`、`500 steps`、`64 samples`、`60.9%` 等关键串出现次数也一致。因 iOS 排版，箭头/连字/个别空格与官方版不同，未把排版差异当成版本差异。
- **许可**：arXiv abs 页 `licenses/nonexclusive-distrib/1.0/`；不是 CC。仓库 `deepseek-ai/DeepSeek-Math` 为 MIT（GitHub API，2026-11-29；created 2024-02-05，pushed 2024-04-15）。论文与仓库的许可不同，引用时分开写。

## 2. 阅读与核对范围

- 全书 30 页逐页抽取文本（pymupdf），§1–§6 与 Appendix A.1 通读。
- 渲染页核对：
  - Table 1（p6）、Table 2（p8）、Table 3/4（p9）、Table 5（p12）、Table 6（p16）、Table 7/8/9（p17）、Table 10（p19）。
  - Figure 2（p5）、Figure 4（p13）、Figure 5（p19）、Figure 6（p20）、Figure 7（p21）。
  - Algorithm 1（p14）。
  - Eq (1)（p11）、Eq (2)(3)（p13）、Eq (4)（p14）、Eq (5)（p18）、Eq (6)–(21)（p28–30）。
- Figure 1（p1）与 Figure 3（p7）只按正文/图注引用，未做像素测量。
- Figure 5/6 只按图注与趋势引用，未做像素测量；Figure 7 在复核时用 400 dpi 资产做颜色通道像素测量（见 §6），笔记只写近似差距。
- 未复现训练、RL、评测；未运行仓库代码；未核验模型权重与实验的可复现性。

## 3. 图表与公式的定位

- Figure 1 p1；Figure 2 p5；Figure 3 p7；Figure 4 p13；Figure 5 p19；Figure 6 p20；Figure 7 p21。
- Table 1 p6；Table 2 p8；Table 3 p9（上方）；Table 4 p9（下方）；Table 5 p12；Table 6 p16；Table 7 p17（上方）；Table 8 p17（中部）；Table 9 p17（下方）；Table 10 p19（上方）。
- Algorithm 1 在 p14 顶部；正文 p13 只提到它。
- Eq (1) p11；Eq (2) p13；Eq (3) p13；Eq (4) p14；Eq (5) p18；Eq (6)–(11) p28；Eq (12)–(19) p29；Eq (20)–(21) p30。

## 4. 表格核对

### Table 5（p12）

- 共 **26 个模型行**：CoT 区块 8 个闭源 + 11 个开源 = 19；Tool 区块 1 个闭源 + 6 个开源 = 7。
- 原文各区块内还有 `Closed-Source Model` / `Open-Source Model` 子标题；笔记表格已按原序保留。
- 原文四个 DeepSeekMath 模型名加粗；数值单元格只有两个 DeepSeekMath-RL 行加粗（`URWPalladioL-Bold`），Instruct 的数值是 `URWPalladioL-Roma`。本笔记已按字体修正：模型名都加粗，Instruct 数值不加粗，RL 数值加粗。
- 原文只有两个单元格是灰色（`color=7f807f`）：Gemini Ultra 的 GSM8K `94.4%`、Gemini Pro 的 GSM8K `86.5%`。其余百分比（包括 Gemini Ultra MATH `53.2%`、Gemini Pro MATH `32.6%`）都是黑色 Top1。caption 的「Scores in gray denote majority votes with 32 candidates」是逐单元格生效，不是整行。
- 因此笔记里把 `94.4%`/`86.5%` 标 `*`，并说明是 32 候选多数投票；MATH 的 51.7 与 53.2/52.9 可以直接按 Top1 比较。
- CoT 区块的 8 个闭源模型里，以 Instruct 的 MATH 46.8 为界：高于它的 4 个是 GPT-4 52.9、Gemini Ultra 53.2、Baichuan-3 49.2、GLM-4 47.9；低于它的 4 个是 Inflection-2 34.8、GPT-3.5 34.1、Gemini Pro 32.6、Grok-1 23.9。按表内集合，原文 §3.2 的「majority of proprietary models」是 4/8，不是多数。

### Table 4（p9）与 §2.3 的参照

- DeepSeekMath-Base：HumanEval 40.9、MBPP 52.6。
- 前身 checkpoint†：40.2/52.6（caption 明确说这是学习率衰减前的 checkpoint，用来初始化 DeepSeekMath-Base）。
- 最终 DeepSeek-Coder-Base-v1.5：43.2/60.4。
- 所以「effectively maintains the performance of DeepSeek-Coder-Base-v1.5」若按最终 Coder 读，是下降；按初始化前身†读，才是持平。笔记按前身†解释，并保留「低于最终 Coder」的事实。

### Table 1 的 120B / 120.2B

- 正文 §2.1 说 120B token；Table 1 写 120.2B，caption 说按论文 tokenizer（100K 词表）计算。两者是概数与精确值的关系，不是两个语料。

## 5. 原文自身的问题 / 张力

1. **Algorithm 1 第 11 行的公式编号**：原文写「maximize the GRPO objective (Equation 21)」；Eq (21) 在 p30 是 `GC_GRPO`（梯度系数），目标函数是正文 Eq (3) / 附录 Eq (19)。按上下文应指 Eq (19)（或正文 Eq (3)）。笔记在方法节用引注标出，不改原文。
2. **Eq (12) 的 DPO 目标疑似漏下标**：p29 的第二个 log 的分子与分母都渲染为 `o^-_{<t}`（`π_θ(o^-_{<t}|q,o^-_{<t})` / `π_ref(o^-_{<t}|q,o^-_{<t})`），按 DPO 的通常形式与同页 Eq (14) 应分别为 `o^-_t`。这看起来是原文排版/笔误；本笔记不使用 Eq (12)，只用 Eq (14) 的梯度系数。
3. **§2.3 的「maintains coding」参照不明**：见上节 Table 4。原文没有在句子里说明是相对前身†还是最终 Coder。
4. **§1 与 §3 的「beats all 7B counterparts」**：Table 5 的 CoT GSM8K 上，Math-Shepherd-Mistral 7B 84.1、WizardMath-v1.1 7B 83.2 都高于 DeepSeekMath-Instruct 7B 的 82.9；MATH 列 46.8 才是所有开源最高。若按「全部 7B 对手、全部指标」读，这句话不成立。
5. **Table 5 caption 的「beats all open-source models from 7B to 70B」**：Tool 区块 GSM8K 上 DeepSeekMath-RL 86.7 与 DeepSeek-LLM-Chat 67B 86.7 持平；严格说是「不低」，不是「严格高于」。CoT 四项与 Tool 的其余三项确实是最高。
6. **arXiv 消融的「无效」是总体判断**：Table 8 里 7B 的 SAT 从 40.6 升到 50.0（ArXiv-RedPajama），7B 的 Gaokao-MathQA 在 MathPile/ArXiv 都上升（21.1→25.6/24.8），Gaokao-MathCloze 只在 ArXiv-RedPajama 上升（5.9→7.6）；GSM8K/MATH/CMATH/MMLU-STEM 多数下降。1.3B 的 Gaokao-MathQA 反而从 17.9 降到 2.3–2.8。笔记把「无效」限定为多数数学基准没有稳定收益。
7. **60.9% self-consistency 只在摘要**：正文与 Table 5 没有给该数字的温度、采样数、投票规则；不能与 51.7% Top1 混为同一口径。笔记把它标为「摘要声明」。
8. **Table 5 的灰色标记是逐单元格的**：caption 用复数「Scores in gray」，实际只有两个单元格（Gemini Ultra GSM8K 94.4、Gemini Pro GSM8K 86.5）是灰色；如果不逐格看颜色，容易把整行或整列都当成多数投票。
9. **§3.2 的「majority of proprietary models」在 Table 5 内只有 4/8**：CoT 区块的 8 个闭源模型中，GPT-4 52.9、Gemini Ultra 53.2、Baichuan-3 49.2、GLM-4 47.9 高于 Instruct 的 46.8；Inflection-2 34.8、GPT-3.5 34.1、Gemini Pro 32.6、Grok-1 23.9 低于它。按表内集合读不出「多数」；作者可能指表外模型，但表内证据不支持。笔记已加这个限定。
10. **「RL enhances Maj@K but not Pass@K」按高 K 读**：Figure 7 的 K=1 处 Pass@1 = Maj@1，RL 的 Pass@1（GSM8K 约 88.3、MATH 约 51.3）也高于 SFT（约 81.8/45.1）；原文的 "not Pass@K" 若按每个 K 读不成立，按高 K 的渐近表现读才成立。笔记已限定为「高 K 的 Pass@K 基本不涨」。

## 6. 读图与裁剪凭据

- 渲染工具：`pymupdf`（Miniconda 环境），整页 180 dpi 用于阅读；资产 400 dpi 裁剪。
- 裁剪框（PDF 坐标，单位 pt；`(x0,y0,x1,y1)`）：
  - `fig2` p5：`(66, 80, 520, 259)`
  - `fig4` p13：`(66, 80, 530, 272)`
  - `fig5` p19：`(92, 244, 510, 456)`
  - `fig6` p20：`(76, 68, 512, 288)`
  - `fig7` p21：`(76, 68, 517, 300)`
- 成品尺寸：fig2 2523×995；fig4 2579×1068；fig5 2323×1179；fig6 2423×1223；fig7 2451×1290（400 dpi，alpha=False）。
- 每张裁剪后都回看成品：图内标题、图例、坐标轴标签、面板标题均在框内；fig6/fig7 第一次裁剪时图例上边框贴边，已把 y0 从 84 调到 68 重裁。
- Figure 4 的 legend（Trained Models / Frozen Models）在右侧，已包含；Figure 2 的四个步骤框、虚线箭头、Math Seed / Math Corpus 标签均包含。
- **Figure 7 像素测量（复核轮）**：
  - 资产 `assets/fig7.png`（400 dpi，2451×1290）；纯色 RGB：purple `(127,0,127)`、orange `(255,165,0)`、green `(0,127,0)`、blue `(0,0,255)`。
  - x 刻度（PDF pt）：GSM8K 124.4/156.4/188.3/220.2/252.2/284.1；MATH 339.9/371.9/403.8/435.7/467.7/499.6。
  - y 刻度：GSM8K 254.5→82、139.4→98；MATH 257.0→45、138.82→85。
  - 每列 ±10 px 取纯色像素中位数；线性定标；未用连通域质心，误差约 ±0.3。
  - Maj@K 读数（约）：GSM8K purple 81.7/85.8/87.6/89.3/89.2/89.5，orange 88.2/89.3/90.1/90.5/90.7/91.0；MATH purple 44.8/50.2/55.0/58.0/59.2/59.9，orange 51.0/55.3/57.6/59.2/60.4/60.9。差距分别从约 6.5/6.2 缩到约 1.5/1.0。
  - Pass@K 读数（约）：GSM8K green 81.8/92.1/95.1/96.7/98.1/99.1，blue 88.3/93.0/94.5/95.8/96.4/97.3；MATH green 45.1/64.1/71.7/78.0/83.4/87.4，blue 51.3/66.7/72.8/78.4/83.1/86.7。K=1 时 RL 的 Pass@1 更高；高 K 的 GSM8K RL 略低，MATH 接近。

## 7. 文本与数字核对

- Table 1/2/3/4/5/6/7/8/9/10 均在渲染页查看；正文引用到的数值逐项核对；Table 5 的 26 个模型行与灰色/加粗单元格用 `page.get_text('dict')` 的 span color/font 复核。正文只摘录部分表格值（Table 1/2/5/10 为全表，Table 3/4/6/7/8/9 为摘录/概述），不是所有表都逐格转写。
- 主要数字：
  - 120B token / 35.5M 网页 / 4 轮 / 98%（§2.1）。
  - 500B token、56/4/10/20/10 配比、lr 4.2e-4、batch 10M（§2.3）。
  - 776K SFT、500 步、batch 256、lr 5e-5（§3）。
  - 144K RL 题、64 outputs、max length 1024、batch 1024、KL 0.04、lr 1e-6（§4.2）。
- 复算：MATH 46.8→51.7 为 +4.9 绝对、约 +10.5% 相对；GSM8K 82.9→88.2 为 +5.3、约 +6.4%；MGSM-zh 73.2→79.6 为 +6.4；CMATH 84.6→88.8 为 +4.2。笔记中的相对百分比只出现在这一句（两个值）。
- 120B/13.6B ≈ 8.82，原文说「9 times OpenWebMath」；「7 times Minerva」的分母原文未给，按原文自报，未把它写成可复算值。

## 8. 未做的事

- 未逐版 diff v1/v2/v3；只核了 v3 与上游 v3 重导出。
- 未做 Figure 5/6 的像素测量；Figure 7 已做颜色通道测量（§6），文中只写近似差距。
- 未核验 DeepSeek-Math 仓库代码与论文实验的一一对应；只核了仓库存在性、许可与时间。
- 未核验 60.9% self-consistency 的具体协议；未找到正文/附录的对应表。
- 未核验数据去污染的语义级残留；只记录了原文的 n-gram 规则。
- 未核验 RM 的数据量/结构/准确率；原文只说明从 7B Base 初始化。

## 9. 复核记录（2026-11-29）

- **基准**：arXiv:2402.03300v3；官方 PDF sha256 `6cc20b3c…`，30 页；README 00057 的上游副本是同一 v3 的 iOS 重导出（30 页，`159f4255…`），345 个百分比值多重集一致。
- **方式**：30 页全文重读；Table 1–10、Figure 2/4/5/6/7、Algorithm 1、Eq (1)–(5) 与 Appendix Eq (6)–(21) 回 180 dpi 渲染页核对；Figure 7 另用 400 dpi 资产做颜色通道像素测量（纯色中位数，±10 px）。
- **本轮修正**：两阶段代码训练「有工具也最好」改为「无工具最好、有工具混合最好」；Figure 7「K 越大差距越明显」改为「差距随 K 缩小」，并补 K=1 Pass@1 的限定；把未在原文出现的 exact-match 改为 benchmark 准确率（Top1/多数投票）；1.3B Gaokao 例外改为 7B；SFT 的「奖励视为 1」改为「奖励视为人类选择」；补 Table 5 闭源 4/8 的 majority 反例；「数量级之外」改为「明显差别」；单次训练曲线改为「每条件一条曲线，原文未说明重复次数」；V2 的「同一团队」改为「DeepSeek-AI 后续」。
- **未修/未核**：未逐版 diff v1/v2；未做 Figure 5/6 像素测量；未运行代码；60.9% self-consistency 协议仍未找到正文说明。

本轮先按快照 `md5=46243154710aaa2ca42b2803200d63e2` 做了独立审计，再按原文修复；下面是修复清单，便于下次追溯。

### 9.1 事实/读图错误

- **两阶段代码训练的范围**：原笔记说两阶段「代码 400B → 数学 150B」在无工具与有工具都最好。Table 6（p16）显示有工具时最高是 Code & Math Mixed（GSM8K+Python 19.7、MATH+Python 13.5），代码→数学只有 17.4/9.4。已改为「无工具最好；有工具时一阶段混合最好」。
- **1.3B 的 Gaokao 例外**：原笔记把「Gaokao-MathCloze/MathQA 小幅上升」写在 1.3B 上。Table 8（p17）显示 1.3B 的 Gaokao-MathQA 从 17.9 降到 2.8/2.3，上升的是 7B（MathQA 21.1→25.6/24.8，Cloze 5.9→7.6 仅 ArXiv）。已改为 7B，并补 1.3B 的反向变化。
- **Figure 7 的差距方向**：原笔记写「K 越大差距越明显」。Figure 7（p21）的 Maj@K 差距在 K=1 最大、随 K 收窄；已改为「差距随 K 缩小」，并补 400 dpi 像素测量：GSM8K 约 6.5→1.5、MATH 约 6.2→1.0（读数与口径见 §6）。
- **Pass@K 的限定**：原笔记写「RL 不提升 Pass@K」。Figure 7 的 K=1 处 Pass@1 = Maj@1，RL 的 Pass@1 也高于 SFT；「not Pass@K」只在高 K 成立。已限定为「高 K 的 Pass@K 基本不涨」，并在正文注明 K=1 的例外。

### 9.2 表述/口径修正

- **exact-match**：原文没有用 exact-match 描述主结果；已改为「Top1 准确率 / benchmark 准确率」，并把形式化证明与代码的 proof success / Pass@1 分开。
- **SFT 的 reward**：原笔记写「奖励视为 1」；Table 10 的奖励列是 `—`，附录 A.1.1 说「可视为 human selection」。已改为「奖励视为人类选择（奖励列记 —）」。
- **多数闭源模型**：§3.2 p11 说 Instruct 超过「majority of proprietary models」；Table 5 的 CoT 区块 8 个闭源模型里只有 4 个低于 46.8（另 4 个更高），按表内集合不是多数。已在正文加限定，并列为「原文自身的问题」第 9 条。
- **Table 5 加粗**：原文四个 DeepSeekMath 模型名加粗，数值只有 RL 两行加粗；原笔记把 Instruct 数值也加粗。已按字体修正。
- **Table 5 子标题**：补回 `Closed-Source Model` / `Open-Source Model` 子标题，保持 26 个模型行完整。
- **Figure 6 的曲线数**：原笔记写「两条曲线」；每个面板实际是 Iteration-0/1/2 三条分段曲线。已改为「每个面板三条」；并注明横轴分段不能当连续训练逐点比较、MATH 第二轮轮末基本持平/略低。
- **Figure 5 的 PS/OS**：PS 与 OS 两条曲线多次交叉，不是全程逐点高于；已改为「整体/最终高于」。
- **「数量级之外」**：23.8 vs 11.5 等是约 2 倍，不是数量级；已改为「明显差别」。
- **「单次训练曲线」**：原文没有说明重复次数；已改为「每个条件只有一条曲线，原文未说明是否多次运行取平均」。
- **V2 的团队**：原笔记写「同一团队」；未逐字比对作者列表，已改为「DeepSeek-AI 后续」。
- **RM 规模**：原文说 RM 以 DeepSeekMath-Base 7B 初始化，不能写「没有给参数规模」；已改为「只说明从 7B Base 初始化，未给独立规模/结构/数据量/准确率」。
- **引用定位**：代码模型优于通用模型的原话在 §1 p2，不在 §2.3；已改为 §1 + §5.1.1/Table 6。
- **Eq (21) 的 q**：p30 Eq (20)(21) 的条件项写 `o_{i,<t}`、省略 q；笔记按 Eq (3) 补 q，已在公式后注明这是记号规范化。

### 9.3 补入的遗漏

- **§5.1 使用 89B 子集**：代码/arXiv 消融使用第二轮采集的 89B 子集，不是最终 120B；已加入 Table 6/7 段前。
- **Table 8/9 的训练预算**：1.3B 训 150B token、7B Coder 只训 40B token；已加入 arXiv 段前。
- **Table 1 的 epoch 差异**：同 150B token 预算但语料大小不同（Proof-Pile-2 约 3 epoch、DeepSeekMath 约 1.25 epoch），小语料被重复多轮；已加入 Table 1 读法。
- **作者的 Maj@K caveat**：作者说只使用 SFT 问题 + naive nucleus sampling，这可能是 RL 只提升 Maj@K 的原因；已加入「作者明确承认的」。
- **Table 5 解码/温度**：原文没有给主表解码/温度；Figure 7 明确 temperature 0.7；已加入表注说明。

### 9.4 复核后的自检

- `doc_lint.py`：通过（11 个独立公式块，0 个行内公式）。
- `github_render_check.py`：通过（公式 11/11，无残留）。
- `site/build.py --out _site`：通过。
- `check_render.mjs`：`renderError=""`、math 11/11、images 5、brokenImages 0、tables 6、literalStars 0。
- 修复后 `note.md` md5：`4d4ff7823283a28df8b12e4d49398689`（复核前快照为 `46243154710aaa2ca42b2803200d63e2`）。
- 未做：v1/v2 diff、Figure 5/6 像素测量、符号级语义污染审计、代码运行。

## 公式渲染修复（2026-12-11）

> 2026-12-11 维护性改动，不改变笔记的任何事实性内容。

站点用 MathJax 渲染 `$…$` 与 ```math 围栏，但行内代码（反引号）不会进入 MathJax。此前部分笔记把数学记号写成行内代码、或用了站点构建缺扩展的 TeX 命令，网页上会显示成等宽代码或红字。本轮统一改为行内公式；伪代码行引用、API/配置名、路径与命令仍保留行内代码。

- 符号表整表（24 行）由行内代码改为行内公式。
- 与文内公式块对齐：`\epsilon`→`\varepsilon`（Eq (1)/(3) 用 `\varepsilon`）、`\pi_{\mathrm{rf}}`→`\pi_{rf}`（Eq (5) 写法）、`\mathrm{index}(j)`→`index(j)`（process supervision 块写法）。
- Table 10 的数据源列改为 `$…$`；AdamW 的 `β₁/β₂` 改为 `$\beta_1$`/`$\beta_2$`。

**验证**：改动后用站点自己的 `site/vendor/mathjax/tex-svg.js` 对全仓库 48 篇（7,429 条 display/行内公式）逐条排版，0 失败、0 红字；受影响页面跑 `check_render.mjs`，`mathErrors=0`、公式计数与 `data-expected-*` 一致。

## 符号写法对齐（2026-12-12）

> 与上一节同一批改动的收尾：表与公式对不上，属符号记法不一致，不改变任何事实。

- 数据源符号由 `$D$` 改为 `$\mathcal{D}$`（表、正文、Table 10 说明处），与 Eq (5) 的 `\mathbb{E}_{(q,o)\sim\mathcal{D}}` 一致。
- 算法符号由 `$A$`/`$GC_A$` 改为 `$\mathcal{A}$`/`$GC_{\mathcal{A}}$`，与 Eq (5) 的 `\mathcal{J}_{\mathcal{A}}`、`GC_{\mathcal{A}}(q,o,t,\pi_{rf})` 一致。
