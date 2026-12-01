# DeepSeekMoE（2401.06066v1）— 复核档案

> 本文件是维护性档案，不参与站点构建；读者版正文见同目录 `note.md`。

## 来源与版本

- **标题**：DeepSeekMoE: Towards Ultimate Expert Specialization in Mixture-of-Experts Language Models。
- **作者**：Damai Dai、Chengqi Deng、Chenggang Zhao、R.X. Xu、Huazuo Gao、Deli Chen、Jiashi Li、Wangding Zeng、Xingkai Yu、Y. Wu、Zhenda Xie、Y.K. Li、Panpan Huang、Fuli Luo、Chong Ruan、Zhifang Sui、Wenfeng Liang，共 17 人。
- **机构**：¹DeepSeek-AI（第一单位）、²National Key Laboratory for Multimedia Information Processing, Peking University、³Institute for Interdisciplinary Information Sciences, Tsinghua University、⁴National Key Laboratory for Novel Software Technology, Nanjing University。Dai 兼署 ¹²，Zhao 兼署 ¹³，Yu 兼署 ¹⁴，其余作者只署 ¹。
- **`∗` 的含义**：p.1 脚注写 “Contribution during internship at DeepSeek-AI.”，标在 Dai、Zhao、Yu 三人上。这是**实习经历标注**，不是共同一作，也不是通讯作者标注。首页只给三个联系邮箱（daidamai、szf、wenfeng.liang），没有 `†` / corresponding author 标记。
- **来源**：[arXiv:2401.06066v1](https://arxiv.org/abs/2401.06066)，PDF `https://arxiv.org/pdf/2401.06066v1`；Subjects 为 `cs.CL`（primary-subject 为 Computation and Language）。
- **版本**：abs 页 submission history 只有 `[v1] Thu, 11 Jan 2024 17:31:42 UTC (293 KB)`，没有 v2 及以后，2026-12-01 抓取时仍如此。
- **本次使用的 PDF**：733,666 B，33 页，sha256 `a64b509e1410d09cf5b70570788d27790985fb9808ce436b9da8de73f2eed651`，producer `pdfTeX-1.40.25`，CreationDate `D:20240112021331Z`。下载后核对 `size_download` = 733,666、`%%EOF` 存在、pymupdf 报 33 页。
- **abs 页 293 KB 与 PDF 733,666 B 的差别不是异常**：abs 页的 size 是提交的 e-print 源码包大小（本文为 LaTeX 源码 + 图表），不是编译后的 PDF；不用它校验 PDF 完整性。
- **许可**：arXiv 页面为 `nonexclusive-distrib/1.0`（非 CC）。本笔记中的两张插图按此转载，图注标明来源页。
- **仓库编号**：README 00238，分组 `DeepSeek-AI`；这是本仓库首次为本文建档。

## 阅读范围与核对手段

- **已读**：PDF 全部 33 页（p1–p33），包括正文 §1–§9、References、Appendix A–C。逐页抽取文本后在页边界处核对，未发现截断。
- **公式**：Eq (1)–(17) 以 arXiv HTML（LaTeXML oxide 0.7.6）的 `alttext` 为准，并对 p6、p7 的 170 dpi 整页渲染逐条核对上下标、集合范围、`\qquad` 分隔与编号；Eq (3)–(17) 的写法与编号一一对应。`math` 围栏里把原文用 `\qquad` 并排的公式拆开（Eq (6)/(7)/(8)、(9)/(10)/(11)、(12)/(13)/(14)、(15)/(16)/(17) 各成一块），符号未改。
- **表格**：
  - Table 1（p10）：15 行全表转写；加粗用 `page.get_text('dict')` 的 span 字体判定（`URWPalladioL-Bold` vs `URWPalladioL-Roma`），确认 11 个指标行的 DeepSeekMoE 列全为粗体、其余模型列为常规体。
  - Table 2/3/4/5/6（p11、p17、p18、p20、p23）：逐行对照 PDF 文本层，正文引用的数字（40.5%、39.6%、28.5%、18.2%、1.808→2.414 等）均在表内可回溯；未做逐格渲染裁图。
  - Table 7–10（Appendix A/B）：配置行与 13.3B / Dense×4 的补充对照按文本层核对，未进正文表。
- **图**：
  - Figure 2（p5）与 Figure 1（p2）整块裁剪后放入 `assets/`：300 dpi，裁剪框分别为 `(70, 80, 526, 310)` 与 `(70, 75, 526, 318)`（pt），成品 1901×959 / 1901×1013 px；边缘干净、无黑边，图例 / 子图标注 / 轴标签逐项确认在框内。
  - Figure 1（p2）的散点位置另外做了读数：2026-12-01 复核用 PDF 矢量 marker 的 bbox 中心定标，并用 300 dpi 像素连通域交叉核对（数值见「核对凭据」）；正文按「图中读数」引用。
  - Figure 3（p12，消融归一化柱图）、Figure 4（p13，屏蔽 top 专家的 Pile loss）、Figure 5（p14，激活专家数的 Pile loss）、Figure 6（p14，半激活 vs GShard）、Figure 7（p33，训练曲线）**只按正文与图注引用，未做像素测量**；Figure 3/7 的柱与曲线没有数值标签（文本层只有 0.5–1.2 与 0.3–0.7 等刻度），正文未引用其具体读数。
- **未做**：未复现训练、未运行仓库代码、未核验 16B/145B 的 checkpoint 行为；未逐页 diff 版本（只有 v1）。

## 复核记录

- **2026-12-01（初次建档）**：首次为该文生成笔记，无历史复核记录。建档时执行的检查：
  - 版本：abs 页 submission history 只有 v1；用 `[v1]` 时间戳与 PDF CreationDate 交叉（提交 2024-01-11，编译 2024-01-12）。
  - 数值：Table 1 全部 11 个指标值与表内一致；Table 2/3/4/6 的对照数字逐条回表；40.5% = 74.4/183.5、39.6% = 74.4/187.9、28.5% = 585.6/2057.5、18.2% = 374.6/2057.5 均复算一致（本笔记复算）。
  - 计数：Table 1 的胜负/持平、Table 3/4/6 的「12 胜 8 负」「16 胜 1 平 3 负」「12 胜 8 负」按表内数值逐项数过（口径为指标行，不含参数行）。
  - 归属：摘要 / §4.3 / §5.2.1 / §4.5 / §7 的引述句逐句回原页确认，未把 §4.5 的行为证据写成 §4.2 的实验结论。
  - 图注与图号：Figure 1/2 的页号按 caption 所在页（p2、p5）记录，不按正文首次提及处。
  - 排版声明：Table 1 的加粗归属用字体判据确认，未凭目测；Figure 1 的「约 2.8B 激活参数」在初次建档时只写「约」、未做读数（2026-12-01 复核已补测，见下）。

- **2026-12-01（复核，同日）**：基准 arXiv:2401.06066v1（重新下载，sha256 与初次一致 `a64b509e…e651`，33 页）。`note.md` 修复前 sha256 `6f4c2ea0…231a`，修复后 `5c1bd476…51c5`。逐条复核 A–I，并另派独立审计子 agent 交叉检查；其报告逐条复验后采纳了 F1（五个模型总参）、U2（§4.4 配比被写成「需要调」）、M1–M5、E1–E6 等，未采纳项见末尾。
  - **事实**：Table 1 的「五个模型总参 2.0B」改为「四个 MoE 2.0B + dense 0.2B」（「一个走通的例子」与 Table 1 上文两处）；145B 对 DeepSeek 67B 的胜绩补上 ARC-easy（12 项）；chat 的 NaturalQuestions 改为「与 LLaMA2 SFT 基本持平（35.1 vs 35.2）」，MMLU/CEval/CMMLU 的结论限定到 DeepSeek 7B 系；「MoE 在同等总参数下不如 dense」改为「达不到同容量 dense 上界」；Figure 5 的「top-2 全激活」改为「按 top-2 正常激活」。
  - **口径**：§4.4 的共享/路由配比由「需要调」改为原文的「不敏感」，并把 Figure 3 的主消融补进主要结果；Dense×16 补 24.6T（5.7×）说明；「1.35 倍」改为「1.35 倍（高 35%）」；「maybe even 18.2%」改为半激活版的可复算比例；2B/16B 的设备描述改为「2B 单卡、16B 每层专家同设备」；FLOPs 与 token dropping 的表述改为「原文未说明/未提」；V3 的「无辅助损失均衡」补「仍保留极小序列级辅助损失」。
  - **标注**：16B/145B 总专家参数 16.5×、$N/m$ 的反推、softmax 归一化前提、all-to-all/kernel 开销（工程推断）均补标注；DeepSpeed-MoE 的「通信、显存」删除；作者兼署按人拆分。
  - **读图**：Figure 1 补矢量 marker + 300 dpi 像素读数（星号 2.76B/51.0，LLaMA2 6.74B/51.0，x=2.76 处拟合线约 37），caption 改为「图中读数」并注明两种方法交叉；Figure 6 的「全面优于」改为「仍优于（caption 未逐项列数值）」。
  - **未修/未核**：Figure 3/4/5/6/7 的柱高仍只按正文与图注引用，未逐项测量；16B/145B 的 checkpoint 行为未核验；「追平」保留为对原文 comparable 的中文概括（正文给出胜负计数与原话口径）；独立审计建议可把 Figure 3 作为配图，本笔记仍只用文字（控制配图为 2 张）。
  - **未采纳的审计判断**：审计认可 Figure 1 的「约 2.8B」与「未做像素读数」并存可接受，本轮仍改为精确读数（更强证据，且两种方法一致）；审计对 Figure 6「6 项全部更高」的柱高读数与正文「仍优于」不冲突，正文采用更保守的写法。

## 原文自身的表述张力

1. **「1.5× 计算」的口径**：摘要写 DeepSeekMoE 2B 追平「GShard 2.9B, which has 1.5× expert parameters and computation」，§4.3 也写 “1.5 times both expert parameters and expert computation”。但 Table 2 的 FLOPs 是 5.8T vs 4.3T = 1.35×，只有专家参数 2.83B vs 1.89B = 1.50× 对得上。原因是 attention 的 FLOPs 不随专家变大；**「1.5× 计算」指专家计算，不是总计算**。读者若按总 FLOPs 理解会高估对比基线。
2. **「2.9B」与「2.83B」**：摘要写 GShard 2.9B，Table 2 的 `# Total Expert Params` 是 2.83B（不含 attention）。两者是不同口径的取整，不是矛盾；正文没有给出该基线的总参数行。
3. **「comparable」的粒度**：摘要与 §4.2 说与 GShard×1.5 相当；Table 2 逐项是 7 胜 3 负 1 平（Pile 持平，RACE-middle/high 与 MBPP 落后）。「相当」是整体口径，正文没有列出这几项的反例。
4. **共享/路由配比的表述**：§4.4 写「1, 2, and 4 experts as shared ones」得到 Pile loss 1.808 / 1.806 / 1.811，随后写「the ratio of 1:3 yields a marginally better Pile loss」。1:3 对应的是 **2 个共享 : 6 个激活路由**，原文没有把「2 shared」和「1:3」显式对应起来（这是本笔记的推断；64 专家、8 激活的约束下，2+6 是唯一解）。
5. **Eq (11) 的 softmax 范围**：式 (11) 只写 `Softmax_i`，未说明 $i$ 取全部 $mN$ 个专家还是仅路由专家；Eq (10) 的 Top-k 集合限于 $K_s+1..mN$，暗示路由只在路由专家上归一化。原文未讨论，笔记已标为推断。
6. **Table 3 的加粗说明**：caption 写 “Bold font indicates the best or near the best”，本身留了「near the best」的余地；逐格看，DeepSeekMoE 在 MMLU 等列并未加粗，符合「可不加」的宽松表述，但读者不能把未加粗当成「没有接近」。
7. **多选任务归因**：§5.2.1 把 MMLU 类落后归因于 attention 参数少（0.5B vs 2.5B），依据是「此前对 DeepSeek 7B MQA 的观察」。原文没有只改 attention 容量的受控实验，这条是解释性假设（笔记已在局限中标出）。
8. **13.3B 规模的「distinctly」**：Appendix B 正文写 DeepSeekMoE「even outperforms GShard×1.5 distinctly」，Table 10 中 PIQA（75.7 vs 76.0）与 MBPP（10.6 vs 11.6）其实略低，HellaSwag / ARC-easy / HumanEval / TriviaQA / NQ 领先；「distinctly」对应整体而非逐项。
9. **145B 的「6% larger」**：正文说为对齐中间维到 64 的倍数，DeepSeekMoE 145B 比 GShard 137B 大 6%；表内 144.6B vs 136.5B = +5.9%，一致，属于取整。

## 核对凭据

- 官方 PDF：733,666 B；33 页；sha256 `a64b509e1410d09cf5b70570788d27790985fb9808ce436b9da8de73f2eed651`；`pdfTeX-1.40.25`；`D:20240112021331Z`。
- abs 页：`[v1] Thu, 11 Jan 2024 17:31:42 UTC (293 KB)`；`citation_arxiv_id=2401.06066`；`primary-subject = Computation and Language (cs.CL)`。
- 公式来源：`https://arxiv.org/html/2401.06066v1`（LaTeXML oxide 0.7.6），用 `alttext` 逐个比对；渲染核对页为 p6、p7（170 dpi）。
- Table 1 字体判据：粗体 span 字体名 `URWPalladioL-Bold`，常规体 `URWPalladioL-Roma`；11 个指标行的最后一列均为 Bold，其余列为 Roma。
- 插图：Figure 2 clip `(70, 80, 526, 310)` p5 @300 dpi → 1901×959；Figure 1 clip `(70, 75, 526, 318)` p2 @300 dpi → 1901×1013；裁剪后回看成品，确认图例（Routed/Shared Expert）、子图标题 (a)/(b)/(c)、坐标轴与刻度均在框内。
- Figure 1 读数（2026-12-01）：PDF `get_drawings()` 中红色星形 bbox `(218.1, 103.2)-(226.6, 111.3)` pt、中心 (222.35, 107.25)；蓝色圆点 `(414.2, 106.2)-(418.0, 110.0)`、中心 (416.1, 108.1)。x 定标 2→185.3 pt、7→428.8 pt（48.7 pt/单位）；y 定标 36→267.5 pt、52→97.2 pt（10.65 pt/单位）⇒ 星号 2.76B/51.0、LLaMA2 6.74B/51.0；300 dpi 像素连通域（星形质心 634.9, 136.3 px；蓝点 1441.8, 138.4 px）交叉一致。浅红拟合线在 x=635 px 处 y≈765 px（≈36.8 分）。
- 复算：74.4/183.5 = 0.40545；74.4/187.9 = 0.39596；585.6/2057.5 = 0.28462；374.6/2057.5 = 0.18205；2.83/1.89 = 1.497；5.8/4.3 = 1.349。
- 否定性检索：Figure 3 与 Figure 7 的文本层没有柱/点数值标签（只有刻度与图例），故正文不引用其读数；Table 2 无「# Total Params」行，只有 expert params 行。

## 工程实现与外部资料

- **训练框架**：HAI-LLM（High-Flyer），组合 tensor parallelism、ZeRO 数据并行、PipeDream 流水线并行与 expert parallelism；gating 与跨专家的 linear 融合用 CUDA + Triton 手写 kernel。集群为 A100 与 H800，节点内 NVLink/NVSwitch、节点间 InfiniBand。
- **部署**：16.4B 总参 / 2.8B 激活，可单张 40GB GPU 免量化部署；作者称算子优化后推理速度约为 7B dense 的 2.5 倍（§5.2.1）。本笔记未核验该速度。
- **仓库**（2026-12-01 经 GitHub API 核验）：
  - `deepseek-ai/DeepSeek-MoE`，description 与论文标题一致；默认分支 `main`；创建 2024-01-02，最后 push 2024-01-16；star 2,005（当次快照）。
  - 许可分层：**代码 MIT**（`LICENSE-CODE`），**模型另用 `LICENSE-MODEL`（Model Agreement）**；GitHub API 的 `license: mit` 只反映代码许可，不要据此说「模型也是 MIT」。
  - README 声明放出 16B Base 与 16B Chat 两个 checkpoint（Hugging Face `deepseek-ai/deepseek-moe-16b-base` / `-chat`，序列长度 4096），并重复论文的 40.5% / 39.6% 两个数字；本笔记未核验权重可下载性或复现性。
- **论文与仓库的关系**：仓库没有实现训练代码，只给推理与模型卡入口；论文的 Triton kernel 与 expert parallelism 细节未公开，无法据此核对「2.5× 推理速度」或训练吞吐。
- **与后续工作的衔接**（外部背景，非本文内容）：DeepSeek-V2 沿用细粒度 + 共享专家，并加 device-limited routing、三类负载均衡损失与 token dropping；V3 换 sigmoid 门控 + 选中后归一化 + 无辅助损失均衡（仍保留极小的序列级辅助损失）。详见本仓库 00236、00042 笔记。

## 与读者版正文的对应

- 正文「来源信息」压缩了作者 / 机构 / `∗` 解释，完整署名与单位见上。
- 正文「边界与局限」把作者承认的四条与读者判断的七条分开；原文没有「limitation」专节，作者承认项分别来自 §5.2.1、§7、§5.1.2 与摘要的「maybe even 18.2%」。
- 正文未收录：§6 SFT 的完整 Table 5（只引用结论）、§4.4 Figure 3 的具体柱高（只作文字描述）、Appendix Table 8/9/10 的完整数值（只引用 13.3B 的对比结论）、Figure 4/5/6/7（只引用正文与图注的结论）。
- 正文的「本笔记复算」「本笔记推导」标记对应上文的复算式与均匀路由下的损失值推导。

## 迁移索引

- **清单行**：`README.md` 00238（分组 `DeepSeek-AI`）；编号单元格指 arXiv 官方页（arXiv 来源不归档 PDF），笔记单元格指向本目录。
- **目录**：`notes/papers/2401.06066-v1-deepseekmoe/`（`note.md`、`audit.md`、`assets/fig1-openllm.png`、`assets/fig2-architecture.png`）。
- **同族/后续条目**：00042（V3）、00057（DeepSeekMath）、00133（V3.2）、00172（V4）、00191（V4.1-Flash）、00236（V2）；引用关系见正文「与其他工作的关系」。
- **未归档**：本文没有本仓库 `papers/` 归档；上游归档仓库是否收录，本轮未核。
