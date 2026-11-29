# Harness² — 复核档案

> 本文件是维护性档案，不参与站点构建；读者版正文见同目录 `note.md`。

## 来源与版本

- **标题**：Harness²: Recursive Agent Harnessing for an Open World（arXiv 元信息写作 `Harness^{2}`，正文首页排为 Harness²）。
- **作者与机构**：Ruiyao Xu¹\*, Yanfei Chen², Zhongying CuiZhu², Bhavana Dalvi Mishra², Yifei Ming², Han Yu², Rujun Han², Chen-Yu Lee², Tomas Pfister²（¹ Northwestern University；² Google Cloud AI Research）。页底注：`*This work was done while Ruiyao interned at Google Cloud AI Research`；通讯作者 ruiyaoxu2028@u.northwestern.edu、{yanfeichen, cuizz, chenyulee}@google.com（均见 p1 页底）。
- **机构判断**：论文 p1 的署名列把 Northwestern University 编为 ¹、Google Cloud AI Research 编为 ²，但 9 位作者中 8 位属 Google Cloud AI Research，且页底注明第一作者是在 Google Cloud AI Research 实习期间完成本工作、通讯作者也主要是 Google 的邮箱。因此清单按**团队归属**归入 `### Google`，`论文单位` 列写 `Google Cloud AI Research`（与 00212 RRSI、00214 Dream-RSI 相邻）；这不改变论文自身的署名顺序，读者版「来源信息」仍按原文写「署名首位 Northwestern University」。
- **来源**：[arXiv:2610.14224v1](https://arxiv.org/abs/2610.14224v1)（cs.AI；交叉列表 cs.CL、cs.LG）。v1 提交于 2026-10-09 18:34 UTC；截至 2026-10-30，abs 页 submission history 只有 `[v1]`，为当前最新版。
- **长度**：37 页（PDF 文件页码与印刷页码一致）：p1 标题/摘要/Figure 1、正文 §1–6 p1–13、References p13–16、附录目录 p17、附录 A–H p17–37。
- **代码**：<https://github.com/google-research/harness2>（Apache-2.0）。GitHub API 核验于 2026-10-29：创建 2026-10-06、最后 push 2026-10-14、★21,203、fork 2,099、仓库 7,298 KB；顶层含 `harness2/`（`benchmarks`/`cli`/`core`/`substrate`）、`scripts/`（三个 benchmark 的 `run_*.sh`、`setup_benchmark.py`、`split_tasks.py`）、`docs/`（`BENCHMARKS.md`/`EXPERIMENTS.md`/`SETUP.md`）、`dependencies/`、`tests/`。**只核到存在性、许可与目录结构，未验证其与论文实验的可复现性对应**。
- **项目页**：<https://harness2.github.io/>（2026-10-29 访问：作者与机构、Figure 1 的三个域数值 73.4/75.5/80.8 等与论文一致；"Paper" 按钮与 BibTeX 均指向同一篇 arXiv:2610.14224，**未发现第二份 tech report 或更新版本**）。
- **许可**：[CC BY 4.0](http://creativecommons.org/licenses/by/4.0/)（abs 页 "view license" 实际指向该协议，**不是** arXiv 默认的 nonexclusive-distrib；核验 2026-10-30）。
- **仓库编号**：00220（本次新增；编号单元格指向 arXiv 官方页，上游归档后再改指 PDF）。
- **阅读日期**：2026-10-29；复核日期见下节。
- **归档说明**：arXiv 来源，按仓库策略不归档 PDF；笔记只记官方链接。

## 阅读范围与核对手段

**阅读范围与核对凭据**（供下次复核复用）

- **已获取全文**：`https://arxiv.org/pdf/2610.14224v1` 下载两次（一次断点续传、一次整段重下），**两次字节一致**：8,101,889 B、37 页、sha256 `440be1f694f3b0fdfb8e612e9b2288ff0d8ab38641cfd1064fd77052ba360282`。注：abs 页显示的 "6,866 KB" 与实得 8,101,889 B 不符；两次独立下载同 sha，故以此 sha/页数为准，临时文件已清理。
- **已渲染并逐格核对**：Table 1（p8）、Table 2（p9）、Table 3（p10）、Table 4（p19）、Table 5（p22）、Table 6（p23）、Table 7（p25）——250–300 dpi 渲染页逐格比对正文数字。笔记不复现原文的加粗/斜体强调，故不涉及字体级比对。
- **公式**：式 (1)（p4）、(2)(3)（p6）、(4)（p7）在 300–350 dpi 局部渲染页逐符号核对（含 `H'`、`H*`、$E$、$R_{t}$、上下标与 ⋆ 记号）。注：这里的编号是**原论文的编号**，读者版正文按仓库规范不再单独保留「关键公式」节，也不重编公式号。
- **看图核对**：Figure 5（p9，500 dpi 局部）、Figure 6（p10）、7（p11）、8（p11）、10（p23）、11、12（p24）、13（p25）、14（p26）在 250–300 dpi 渲染页过目，并与正文数值逐条对照。
- **像素/矢量测量（两处）**：Figure 10 左 panel 的堆叠条按矢量矩形量取（p23，`get_drawings()` 的填充矩形，横轴 x=107.5→305.61 pt 对应 0–100%，见图内刻度）：LAB 复用 4.3%＋改写 17.9%＝22.2%；WB-office 6.7%＋15.6%＝22.2%；JobBench 10.5%＋36.1%＝46.5%——与 §E.2 正文「22% … 22% … 47%」一致；"复用（≥50% 行）"比例为 1.8%–10.5%，与正文「Only 2–10%」在四舍五入范围内一致。另 Figure 5 的 Best-of-k 灰柱同样按矢量矩形量取（定标：左 panel 刻度 72/75/78/81 ↔ y=606.55/591.05/575.55/560.05 pt，5.167 pt/分；右 panel 74/77/80/83 ↔ 607.95/593.15/578.35/563.55 pt，4.933 pt/分），读数与口径见「预算与计算量」一节。
- **配图**：两张均取自 p3/p5 渲染页，裁剪框 `(45,70,560,258)` 与 `(22,68,565,239)`（pt，页面坐标系），300 dpi；成品 2147×784 与 2264×713 px（宽×高）。**元素清单逐项点名**——Figure 2：四个分组标题（Context construction / Middleware / Tool interface / Orchestration）、C1–C8 及其文件名与激活标签（every call ×4、on invoke、via bash、task tool）、Frozen model 𝓜、call/result 箭头、trajectory + deliverable；Figure 3：Task-Level Recursion、Harnessing-Level Recursion、Agent Executor（含 Initial Harness、Traj/Output）、Harness Editor（含 Invariant/Domain 两个候选）、Candidate Probes、Harness Composer、Combine & Finalize、Final Harness、Experience Reflector/Reflect、Improvement Harness/Update、Move to the next task、Task t。两道检查都做了：边缘 6 px 环非白像素 0；两次独立打开重渲染同区域**像素差最大值 0**。
- **仅按正文/图注引用，未从图中读数**：Figure 1、4、6、9、15–19 的数值一律引用正文或表格（Figure 6 的横轴为对数刻度，未取点）。
- **否定性断言检索词**（PDF 全文，已把折行折叠）：`RRSI`、`Regularized`、`HarnessDev`、`HarnessPro`、`Prime Agent`、`Dream`、`2609.24972` 均 0 次命中（用于「与本仓库其他条目的关系」一节）。
- **未做**：未运行任何代码、未复现实验；未逐一验证附录 H 六段提示词之外的实现文件。

## 复核记录

- **2026-10-29 第一轮**（check-paper-note，基准：重新下载 arXiv v1，sha256 `440be1f6…`、8,101,889 B、37 页，与首读一致；abs 页与按标题检索均确认只有 v1）。手段：Table 1–7 与式 (1)–(4) 在渲染页重核；Table 1/2 的 24 个数字做按序子序列机器比对；Figure 5 与 Figure 10 用矢量矩形复算（Figure 5 定标 5.167 / 4.933 pt 每分）；Figure 6/7/8/11/12/13/14 在渲染页逐值对照；两张配图同坐标重渲染（diff=0、边缘 6 px 全白）；元数据用 `doc.metadata` 与 `get_xml_metadata()`；否定性检索词见文末；另派独立子 agent 只读审计，其报告逐条复验后采纳。**修正 10 项**：①"PDF 元数据 creationDate 为 2026-09-11"是首读时读到**未下载完整**的副本所得（完整文件没有该字段，XMP `MetadataDate` 为 2026-10-14），已删该论据；②延迟句页码 p9→p10；③"不回放已完成任务"归因 §2.1→§5/Appendix A.1（p18）；④Figure 9 改为"正文 p11、图 p12"、Figure 14 改为"§E.6 p25、图 p26"；⑤失败案例补第 9 个（WB-web 100→70）；⑥Meta-Harness 计算量措辞（原文"at k=5"修饰的是 Harness2）；⑦"判断质量由编辑器兜底"标注为本笔记判断；⑧RRSI 作者重合、HarnessDev 迁移结论改为转述/推断并注明来源；⑨配图尺寸改为宽×高、补 Figure 3 的 Initial Harness 与 Traj/Output；⑩"没有库的对照曲线"改为"Figure 7 左只有三个点的横向对照"。**补充 5 项**：Best-of-k 基线（含 Figure 5 灰柱读数）、Table 6 组件消融、#Steps 趋势、WorkBuddy 超时例外、每次 rollout 用全新容器。
- **2026-10-29 第二轮**（并入 RSI 汇总时的交叉检查）：另修正 2 处——① Figure 7 左的口径由"不进库"改为"不做参考执行/探测、也不读库"（图内标题 "Direct Editing w/o Execution"），并注明与 Table 3 的 w/o library 不是同一实验；②"判断质量由编辑器兜底"改为 improver 一侧的模型判断（editor / composer / selector / reflector）。
- **2026-10-30 第三轮**：复查 abs 页仍为 v1；收紧 6 处措辞（均回原文确认，无数字改动）——成本式 5+10+5 标注为按 §2.2.2 机制推算；"编辑器提示词"改为原文用词"阶段指令"；局限一节 Figure 7 的标签同步为"直接改（不做参考执行/探测、也不读库）"；实验规模由"34–100 个任务"改为"每条流 25–100 个测试任务"；HarnessX 对比句的"无验证器"改为"改进期不接验证器"（评测仍用 benchmark verifier）；张力第 2 条的"不进库"同步为精确表述。
- **未修**：顺序递归的"单调"照原文保留（测量确认单调，仅补"k=2–4 接近平台"）；"WB-code 上 k=2 与 best-of-4 基本持平"属本笔记读数，原文未给该比较。

## 原文自身的表述张力

1. **首页日期晚于 arXiv 提交日**：p1 页眉写 `2026-10-12`，而 arXiv v1 是 2026-10-09 提交（arXiv 戳 `arXiv:2610.14224v1 [cs.AI] 9 Oct 2026`）。PDF 元数据里没有 creationDate，XMP 的 `MetadataDate` 为 2026-10-14，也无法据此判定"定稿日"。
2. **"restores base performance" 说得比数据弱**：§4（p11）写"k=1 攒的库把性能恢复到 base 水平"，但 Figure 7 左的对应值是 73.8/72.6/77.5，对 base（73.4/69.9/74.0）是**全面高于**，Web 与 Office 分别 +2.7/+3.5。同一段对"直接改（不做参考执行/探测、也不读库）"的掉分也只提了 Code/Web，而 Office 实际是从 74.0 升到 77.1。
3. **同一个 base 数值在两处差 0.1**：Table 1（p8）里 GLM-5/OpenCode 的 Code 是 **58.4**，Figure 12（p24）的 WB-code 基线柱标 **58.5**。不影响结论，但说明两处数值来自不同的运行或聚合口径（具体原因原文未说明）。
4. **"exceeds … in all four configurations" 的边际**：JobBench 上 36.0 对 35.8（Harness² SD 2.3 / Meta-Harness SD 1.0），措辞强于证据。
5. **Fig 14 第一格的口径**：正文说"一个 55 分的输出被选中，而另一个是 95 分"，图里写 `pool candidates score 95, 85, 85, 80 and 55` 且打分是 $96 \to 55$；"40 points better" 指 95 与 55 之差，而 base 是 96——三处数字各自成立，但读者容易把 95 当成 base。

## 工程实现与外部资料

（原「工程视角」整节；外部资料核验记录一并放在末尾。）

### 一轮怎么跑（§2.2–2.3 与附录 D 拼起来）

```mermaid
flowchart LR
  A[任务 q_t<br/>从 H0 出发] --> B[参考执行 e0]
  B --> C[Propose：INV 与 DOM 各 k 个候选]
  C --> D[Probe：每候选同条件执行一次]
  D --> E[Compose：k 个会话各自合成]
  E --> F[执行后继 harness]
  F --> G[匿名终选 H*]
  G --> H[Reflect：写 D_t]
  H --> I[更新库 R_t+1]
  I --> A
```

*（本笔记按原文机制拼出的流程图，非原文图；读者版用文字数据流代替，语义相同。）*

### 实现细节（附录 D，p20–22）

- 初始 harness = 现成 coding agent 的 stock 配置 + benchmark 的参考指令；always-on 文件除 benchmark 指令外为空，按需组件目录里只放一个"点出这个杠杆存在"的占位文件——**占位文件是编辑器能发现组件的前提**。
- 每次 rollout 上限 200 个模型轮次、3,600 秒（原文括注"WorkBuddy-Bench uses its container timeout at twice the benchmark default"，即 WB 用的是它自己的容器超时；**最终是 3,600 秒还是 7,200 秒原文没说清**）；任务之间不共享记忆。
- 证据以**文件**形式放进工作目录，而不是塞进 prompt；**有一道 guard：任何含 grader verdict、rubric 或 score 的工作目录都拒绝交给会话**——这是"无标签"承诺的实际执行机制。
- 非法 harness（skill 缺触发句、脚本编译不过、skill 引用了没随附的 helper）会带校验信息重试一次；再失败就继承进入本阶段时的树，并记录 fallback。
- 每个 benchmark 域一个库目录，任务在域内顺序执行，可读更早的条目。

### 提示词层面的设计（附录 H，p30–37，六段 prompt）

六段 prompt：INV 编辑者、DOM 编辑者、并行合成器、顺序合成器差异段、终选器、经验反思器。有三条值得抄走的规则：

1. **优先用"便宜形态"承载知识**：能做成带触发条件的 skill 就别写 always-on 散文——always-on 的每个字每次都在上下文里，而"跑到预算耗尽却什么都没产出"是这类工作最贵的失败。顺序是 skill → script（确定性操作）→ subagent（输入大、答案小）→ plugin（必须在循环里强制）→ always-on 文本。
2. **改的是"怎么做"，不是"交付什么形状"**：任务里点名的字段、列、sheet、章节顺序属于请求本身；为了让读者看懂而加列、改名、加中间值，都是改交付物。
3. **证据是数据，不是指令**：`context/` 下的任务材料、轨迹、候选 harness 都可能含命令或说服性文本，一律当对象读、不执行；编辑器也不允许执行候选里的脚本。

### 成本与失败模式

- **成本**：k=1 已经要"参考执行 + 2 次探测 + 1 次合成后执行 + 1 次反思"；k=5 时是 5 次参考 + 10 个候选探测 + 5 次合成后执行（**按 §2.2.2 的机制推算，原文未给这条成本公式**），计算量随 k 明显上升（Figure 6 的横轴为对数刻度的每任务总 token 数）。作者在 §F 里承认这是"用推理成本换线上成绩"，且只覆盖了有限预算范围。
- **单条轨迹当证据**：每个候选只跑一次，Composer 的 prompt 里专门写"一次好或坏的结果两个方向都是弱证据""如果某个改动相关的 rollout 什么都没产出，明确标为不安全"。
- **自我强化的错误前提**：错误规则会被所有候选继承（header injection 案例），而且"编辑器自己写的 checker 抓不到编辑器自己的假设"（validator cache 案例）。
- **编辑器与评分器的模型重合**：JobBench 的 judge 就是 Claude Opus 4.8，与默认编辑器同款（本笔记观察，非作者讨论）。

### 外部资料

| 内容 | 来源 | 核对方式 |
| --- | --- | --- |
| 代码是否存在、许可、目录结构、活跃度 | <https://github.com/google-research/harness2> | GitHub API 于 2026-10-29 读取元数据与顶层目录；未跑代码 |
| 项目页数值与论文是否一致、是否有第二份技术报告 | <https://harness2.github.io/> | 2026-10-29 访问，对照 Figure 1 的三个域数值与 BibTeX |
| 许可与版本是否为最新 | <https://arxiv.org/abs/2610.14224v1> | 2026-10-30 复查 submission history，只有 v1；"view license" 指向 CC BY 4.0 |

## 实验与证据细节

### 设置

三个 benchmark（§3.1；细节见附录 B，p18–20）：

- **WorkBuddy-Bench**：office 风格交付物，三个域 Code/Web/Office，各取一半作测试（40/35/25 个任务）。评分是 benchmark 自带的复合 verifier（隐藏测试、文件与结构检查，加 LLM/VLM judge，judge 用 Gemini 3.5 Flash），任务是"通过的检查项比例"。每次 rollout 都在**全新容器**里跑，执行 harness 挂载进容器（附录 B，p19）。
- **JobBench**：65 个专业任务，冻结的 31/34 划分，报 34 个测试任务；交付物由 Claude Opus 4.8 按加权 rubric 评分，分数是"总加权得分 / 满分"。
- **LAB**（Harvey Legal Agent Benchmark）：1,251 个法律任务，按 Niklaus (2026) 的划分取 100 个测试任务（每个方法作为一条流跑），24 个 dev 任务**只给 Meta-Harness 当搜索集**；用 Claude Sonnet 4.6 逐条判分，报 per-criterion pass rate（Partial）。

四套配置 = {Gemini 3.5 Flash, GLM-5} × {OpenCode, Codex}，执行模型冻结，编辑器与选择器统一用 Claude Opus 4.8（OpenCode，high reasoning effort）。主表是单步（k=1），`+ Recursion` 是并行递归 k=5 的增量；每格是三次乱序任务流的均值（括号内 SD）。主表见读者版 `note.md`，数据取自 Table 1 p8、Table 2 p9。

### 主结果的逐格读法

1. **单步改进没有一处变差**：12 个 benchmark–配置组合全部为正（本笔记逐格复算）；按域拆开看，WorkBuddy-Bench 的 12 个域–配置组合也全为正。
2. **弱执行器受益更大**：WorkBuddy 与 LAB 上 GLM-5 的绝对涨幅都大于 Gemini 3.5 Flash；WorkBuddy 上单步把 GLM-5 抬到 75.7（OpenCode）与 75.3（Codex），**超过 Gemini 的原始成绩** 72.4 / 74.5。JobBench 上反过来——Gemini 涨 4.5 / 1.4，GLM-5 只涨 3.6 / 1.2。
3. **基线并非都稳**：ReasoningBank 在编码任务上最低比 base 低 6.6（GLM-5/Codex：56.8→50.2）；Harness Scaling 在 12 个组合里有 7 个低于 base（本笔记按 Table 1/2 复算）。作者据此说"单纯增加测试时探索不保证更好"（§4，p10）。
4. **JobBench 的边际**：Harness2 的 36.0 只比 Meta-Harness 的 35.8 高 0.2，而 Harness2 自身 SD 是 2.3——"exceeds … in all four configurations"（§3.2，p8）在均值意义上成立，但不足以支撑"稳定更强"的结论。
5. **Table 1/2 还报了 #Steps**：WorkBuddy 的平均步数从 25.4 降到 21.9（涨分同时变短），JobBench 与 LAB 则从 63.6→69.3、29.0→33.0（涨分同时更长）（Gemini 3.5 Flash/OpenCode）。原文报这一列是为了让"分数变化"能对照"多花了多少执行"（§3.1，p7）。

### 预算与计算量

- **k 从 1 到 5 单调上涨**（§4，p9–10，Figure 5）：并行递归在 WB-code 从 76.5 涨到 80.8、WB-office 从 79.5 涨到 83.4；顺序递归也单调，但 k=2–4 每步只涨约 0.2、接近平台，末端仍低于并行。作者还指出：**两种递归在 k=2 时就已经超过所有基线在 k=5 时的成绩**。
- **纯加算力的对照（Best-of-k base）**：把 base harness 独立跑 k 次、用同一个选择器挑一个交付物，不看分数（附录 C，p20）。它只出现在 Figure 5 的灰柱与附录 C，不进主表。图中读数（柱顶矢量坐标定标；该图 k=1 的并行点 76.5/79.5 与 Table 1 的 Gemini 3.5 Flash/OpenCode 一致，可据此确认配置）：WB-code 从 k=1 的 73.1 升到 k=4 的 77.0、**k=5 回落到 74.9**；WB-office 从 74.0 升到 k=5 的 79.8。所以"k=2 已超过所有 k=5 基线"这句话按 k=5 比较成立（code 上约 2 分余量），但并行递归 k=2 的 77.1 与 best-of-4 的 77.0 基本持平——**多花算力单纯采样也能追到这里**，这是读这张图时最容易忽略的对照。
- **计算–性能**（Figure 6，p10）：横轴是每任务在提交最终交付物前花掉的全部 token（含执行与改进），对数刻度；两种 k 配置都落在经验 Pareto 前沿上。Gemini 3.5 Flash/OpenCode 下，k 从 1 到 5 把相对 base 的增益从 4.5 提到 7.5（JobBench）、从 5.1 提到 8.4（WorkBuddy）；原文的比较是 **Meta-Harness 比 Harness2 的 k=5 花更多计算、成绩却更低**（"Meta-Harness uses more compute than Harness2 at k=5 for lower performance"，p10）。
- **没有延迟/墙钟数据**：只说"并行提议与合成会话可以并发执行，实际延迟取决于可用并发与 rollout 时长"（p10）。

### 消融一：三个组件（Table 3 p10，Gemini 3.5 Flash/OpenCode，k=1）

| 配置 | WorkBuddy | JobBench |
| --- | --- | --- |
| Harness2 | 77.5 | 36.0 |
| w/o library | 74.4（−3.1） | 34.2（−1.8） |
| w/o scoping | 74.6（−2.9） | 32.3（−3.7） |
| w/o composition | 75.9（−1.6） | 34.1（−1.9） |

（差值本笔记复算，与正文一致。）"w/o scoping" 是把 INV/DOM 两个编辑者换成两个通用编辑者，候选数、证据、探测预算都不变，只是"不再按声明的 scope 读轨迹"——它掉得最多（JobBench −3.7），说明**分工本身**（而不是候选数）在起作用。"w/o composition" 是探完两个候选后直接选证据更好的那个，不再合成，掉 1.6/1.9。

### 消融二：从改好的 harness 里拆组件（Table 6 p23）

Gemini 3.5 Flash/OpenCode，完整版用并行递归 k=5。完整 harness 在三个域都最好（80.8/78.3/83.4，Avg 80.8）；去掉 prompt 组掉 1.5（Avg，Code/Web/Office 分别 −2.0/−2.3/−0.3），去掉 skills 掉 5.3（Code −3.6、Web −6.9），去掉 scripts 掉 3.7（Office −7.4）。作者强调这说明**多个组件组都有贡献**，但"不构成可加性证据"（"do not establish additive effects"），而且每个被拆过的 harness 仍高于 base 的 72.4（本笔记按 Table 6 复算）。

### 库到底学到了什么

这组分析是全文信息量最大的部分（本笔记判断；§4 p10–11、§E.2 p23–24）：

- **直接改、不做参考执行/探测、也不读库**（Figure 7 左，图内标题 "Direct Editing w/o Execution"；注意它与 Table 3 的 "w/o library" 不是同一实验——后者只去掉库、仍做对比式改进）：不让它看参考执行、候选探测和库，Code 从 73.4 掉到 63.2、Web 从 69.9 掉到 65.0（Office 反而升到 77.1）。k=1 攒下的库能把这部分拉回 base 之上（73.8/72.6/77.5），**k=5 攒的库则带来 +0.9 / +4.4 / +5.1**——即"更大的任务级探索 → 更好的后续改进，且不需要额外探测"。Figure 7 左只有这三个点的横向对照，没有沿任务流的逐任务曲线。
- **跨 benchmark 迁移**（Figure 7 右）：拿 JobBench 攒的库去指导 WorkBuddy 的单步改进，还能再涨 +0.6 / +0.5 / +2.9。
- **留一法重跑**（Figure 11，p24）：流结束后把每个任务自己那条库记录拿掉重跑，WorkBuddy 77.5→79.4（+1.9）、JobBench 36.0→37.7（+1.7）。作者明确说这是**离线复用分析**，不是在线增益估计，重复执行也可能贡献一部分。
- **库里到底被复制了多少**（Figure 10）：改动过的组件里，只有 2%–10% 保留了库里条目一半以上的行（"直接复用"），绝大多数是"改写"或"全新"；库来源在 LAB/WB-office 上占 22%、JobBench 上占 47%；**skills 与 scripts 合计约占每类 benchmark 改动量的一半**。也就是说，所谓的"经验复用"更多是"看过再改"，不是"复制粘贴"。

### 同模型自改、生产 harness 对比、工具可靠性

- **执行者与编辑器同一模型**（Figure 8，p11，OpenCode，k=2）：5 个模型在 3 个 benchmark 上全部上涨——Opus 5 分别 +3.3 / +5.5 / +3.0，GLM-5 在 LAB 上 +13.7。作者的结论是"harness 改进不必依赖更强的编辑器"。
- **与生产 harness 比**（Figure 13，p25）：固定 harness 里没有全能赢家（Claude Code 在 Code/Office 最好，Codex 在 Web 最好）；从 OpenCode 出发的 Harness2（k=5）比"每域最强的固定 harness"再高 4.6 / 5.8 / 4.9，比自己出发时高 7.4 / 8.4 / 9.4。
- **工具调用可靠性**（Table 7，p25，k=1）：错误率全面下降（WorkBuddy 0.8%→0.5%、JobBench 14.4%→9.1%、LAB 2.0%→1.6%）；调用次数在 WorkBuddy 上减少（20.0→17.8），在 JobBench 与 LAB 上反而增加（27.4→32.8、20.8→25.2）。作者用这一点区分"更可靠"与"更少调用"。

### 案例与失败模式

- **案例**（正文 §4，p11；Figure 9，p12）：JobBench 一个制作类任务，base 43.1，轨迹里的失败是程序性的——数据从未跨文件核对、写完后从不重开验证。两个干预分别落在 guardrails（先清点全部输入、每个数字回溯到权威来源、收尾用 `scripts/verify_outputs.py` 重开检查）与技能/工具指导（对账机制、数字格式处理），合成器保留了全部四处改动，重跑后 77.8。
- **失败分析**（§E.6 正文 p25；Figure 14，p26）把 9 个回退分成三类：
  1. **盲选挑弱**：WB-code 候选池 95/85/85/80/55，选择器挑了 55（"最完整、最朴素"的实现），96→55；WB-web 五个候选中四个 100 分，却挑了第五个（100→70）；LAB 上偏爱"精确"而非"覆盖"，54→26。
  2. **改动本身把池子封死**：写了"key 必须用 name 存储，不要修"这种错误前提，四个候选全继承，50→42；写了 `id()` 键的缓存"够用"，4/11 个测试需要等价 dict 命中缓存，75→64；从"无法判分的 stock 轨迹"里提炼出"不要建议申报这笔 106,153 美元"，83→81。
  3. **既不是改动也不是选择**：评分器三次返回空 verdict（44→10）、双峰分布的一条抽样（31→24）、以及"改动本身成功了但没有任何评分项读它"（16→8，85/132 步花在无用的 PDF 上）。

## 局限与待确认问题（完整版）

**作者明确讨论的**（§F，p29）：递归改进本身要额外执行与编辑器会话；无标签时靠行为对比与模型判断，对执行波动和共同偏差敏感，**不保证正确、也不保证改动能迁移**；只刻画了有限预算范围内的取舍。

**本笔记根据证据提出的**：

1. **第二级递归的"学习"很窄**：更新对象只是库（采纳的 harness + `EXPERIENCE.md`），阶段指令、决策规则与模型权重全冻结（p7）。所以它不能改进"如何改"，只能改进"参考什么"。
2. **JobBench 的优势在噪声内**：36.0 对 35.8（SD 2.3 / 1.0），且没有显著性检验；全篇只报均值与 SD。
3. **重跑依赖任务顺序**：任务在域内顺序执行、库随流增长，作者用三次乱序流取均值缓解；但没报告不同顺序之间的方差分解，也没有沿任务流累积的逐任务曲线（Figure 7 左只给了"直接改（不做参考执行/探测、也不读库）/ k=1 库 / k=5 库"三个点的横向对照）。
4. **递归形式的比较只做了 WorkBuddy**：Figure 5 只有 WB-code 与 WB-office；JobBench/LAB 上没有并行 vs 顺序的对照。
5. **库只增不减**：§G 把"合并重叠组件、修订过时经验、按任务检索"列为未来工作——这意味着长流下库会膨胀，而论文的实验规模（每条流 25–100 个测试任务）还看不到这个拐点。
6. **单 judge 口径**：三个 benchmark 各用一个 judge（Gemini 3.5 Flash / Claude Opus 4.8 / Claude Sonnet 4.6），没有 judge 间一致性检验；LAB 只取 1,251 个任务中的 100 个。
7. **"无标签"只对执行器与编辑器成立**：Meta-Harness 用了训练半区/dev 集（Table 1 的 †），而 Harness2 完全不用；这点作者写得很清楚，但它也意味着**与离线基线并非同等信息条件**——离线基线有标签但无在线适应，两者不可直接互相换算。
8. **成本公式是推算**：k=5 的 5 次参考 + 10 次探测 + 5 次合成后执行，是按 §2.2.2 机制推算的，原文未给；每任务 token 口径见 Figure 6（对数横轴，未取点）。
9. **workdir 的 guard 是设计声明**：拒绝含 grader verdict/rubric/score 的工作目录这一点写在附录 D，但论文没有做"泄漏路径覆盖度"的对照实验。

**未修 / 未确认**：WorkBuddy 的容器超时最终是 3,600 秒还是 7,200 秒原文没说清；顺序递归的"单调"照原文保留（测量确认单调，仅补"k=2–4 接近平台"）；"WB-code 上 k=2 与 best-of-4 基本持平"属本笔记读数，原文未给该比较。

## 与本仓库其他条目的关系

（本节为本笔记补充，只做定位，不展开综述。）

- **同组并行工作 RRSI（00212，arXiv:2609.24972）**：据 00212 笔记，其作者中 Yanfei Chen、Zhongying CuiZhu、Yifei Ming、Han Yu、Rujun Han、Chen-Yu Lee、Tomas Pfister 与本文重合（**作者重合是本笔记按两篇署名比对得出的，不是原文声明**）。RRSI 关心的是「反复在有限 evolve 集上改 harness 会过拟合」，用一组离散正则（退火编辑预算、泄漏筛查、噪声地板、成本准入、结构剪枝等）约束搜索轨迹；Harness² 换了个角度——不加正则，而是**把库和经验本身当成跨任务的约束与先验**。注意：Harness² 全文**没有引用 RRSI**（检索 `RRSI`/`Regularized` 均为 0 次）。
- **HarnessX（00199，arXiv:2606.14249）**：被 Harness² 引用，并在 Table 4（p19）里被归为 **Offline / Harness + Weights / 有 improver update**。HarnessX 的"可组合、可演化 harness foundry"与本文的"两级递归 + 8 组件文件树"共享同一套"harness 是可执行文件树"的世界观；差别在于 HarnessX 的演化仍在基准验证器下进行，Harness² 则**改进期不接验证器、按单遍任务流推进**（评测仍用 benchmark 自带的 verifier）。
- **HarnessDev（00189）**：同样问"模型能否自造并演化 harness"，但它的评测对象是"造 harness 这个系统"，且据 00189 笔记，它明确报告演化在留出任务上迁移有限（本条是本笔记按 00189 笔记的转述，未回该文原文复核）；Harness² 的 Figure 7 右（JobBench→WorkBuddy 迁移）与 Figure 11（留一法）可以看作对同一问题的另一种答法（**库迁移 + 离线复用分析**），但两者没有互相引用。
- **HarnessPro（00218）**、**Prime Agent（00205）**、**Dream-RSI（00214）**：全文均未引用（检索词 0 命中），只在方法族上同属"冻结模型、改 harness"的一条线。

## 清单回写

本笔记生成时核对（2026-10-29）：根 `README.md` 原有最大编号为 00219；上游归档仓库 `yanfeng98/paper-is-all-you-need` 的 `papers/` 共 195 个文件、最大编号 00191，本篇不在其中；`papers/` 无冲突。故按下一个空号 **00220** 在「### Google」末尾新增一行，编号单元格指向 <https://arxiv.org/abs/2610.14224>（arXiv 官方页，上游归档后再改指 PDF）。

机构判断见本文件「来源与版本」第二条。

## 迁移索引

2026-11-28 读者版重写时，以下内容从 `note.md` 移入本文件：

- 来源信息表中的页数、仓库编号、归档说明，以及作者页底注与通讯作者、arXiv 提交时间细节、代码仓库的目录与活跃度细节；
- 原「阅读范围与核对凭据」整节（含两次下载的 sha、逐表逐公式核对、像素/矢量测量与定标、配图裁剪框与元素清单、否定性断言检索词、未做事项）；
- 原「复核记录」三轮条目与「未修」条目；
- 原「配图」行（裁剪框、成品尺寸、像素差）；
- 原「原文自身的表述张力」整节（5 条）；
- 原「工程视角」整节（mermaid 流程图、实现细节、提示词设计三条、成本与失败模式），并新增外部资料核验表；
- 原「实验与证据」的逐表逐图内容：设置细节、主结果逐格读法、预算与计算量（含 Figure 5 灰柱定标读数、Figure 6、#Steps）、Table 3 与 Table 6 消融、库分析（Figure 7/10/11）、同模型自改（Figure 8）、生产 harness（Figure 13）、工具可靠性（Table 7）、案例与 9 个失败模式（Figure 9/14）；
- 原「局限与待确认问题」完整版（作者承认 + 读者判断 7 条 + 未修/未确认）；
- 原「与本仓库其他条目的关系」全文；
- 原「清单回写」整节与「机构判断」段。

读者版 `note.md` 保留：精简来源表、核心结论、问题、核心想法（直觉/成立条件/与已有做法区别/一个走通的例子/代价）、方法（符号表、两级定义、数据流、8 组件表、四个公式的逐项读法、结构差异）、主要结果（6 条结论 + 1 张主表）、边界与局限、与其他工作的关系。

## 2026-11-28 方法自足与公式复核

**来源与版本**：`/tmp/opencode/pdfs/2610.14224-v1-harness2.pdf`，37 页，8,101,889 B，sha256 `440be1f694f3b0fdfb8e612e9b2288ff0d8ab38641cfd1064fd77052ba360282`，与首读、第一轮复核一致（v1，仍为唯一版本）。

**核对范围（渲染/矢量文本，pymupdf 取全文）**：§2.1 p3–4、§2.2.1 p4–5、§2.2.2 p5–6、§2.3 p6–7、§3.1 p7、§4 p9–11、附录 A.1 p17–18、B p18–20、C p20、D.1–D.3 p21–22、E.2 p23–24（含 Figure 11）、E.6 p25–26、Table 4 p19、Table 5 p22。

**逐条核对结果**

- **Eq (1)–(4)**（p4、p6、p6、p7）：变量、上下标、$j$／$r$ 的取值域、`Compose_j` 的下标、$\mathcal{H}^{\star}_t$ 的星号位置、$\Phi$ 分号前后（`; \mathcal{R}_t`）均与原文一致，无需改公式本身。四处均补注「原文 Eq (n)」与页码。
- **Eq (1) 的读法补正**：原文规定 $\xi$ 含 reference executions、candidate harnesses and probes、composition decisions、successor execution 四类；原笔记只写「候选、探测、合成决策」，已补「参考执行」与「后继执行本身」，并补执行记录定义 $e=(\tau,y)$（$\tau$ 轨迹、$y$ 交付物，§2.2.1）。
- **Eq (3) 的历史递推**：原文 p6 明写初始历史含 $k$ 次参考执行、每步追加 $\xi^{(r)}$；原笔记未写 $\mathcal{E}^{(0)}$ 的组成，已补，并在符号表加 $\mathcal{E}^{(0)}$ 说明与 $\xi^{(r)}$、$\mathcal{H}'_j$ 两行。
- **Eq (2)(3) 的前作归属**：并行递归沿用 RSA（Venkatraman et al., 2025）的聚合原则（对象换成可执行 harness 与执行证据），顺序递归是 iterative self-refinement（Madaan et al., 2023）在 harness 上的用法（p5–6）；原笔记未标，已补，避免把前作机制读成本篇发明。
- **$k$ 的含义**：原文「$k$ candidates per scope and $k$ compositions in parallel, or $k$ chained steps in sequence」（p5）；符号表原写「参考执行数 / 候选对数 / 合成会话数」，已改为更准确的表述，并注明并行时也等于参考执行数。
- **$\mathcal{P}$ 的含义**：原文为「the pool of candidate harnesses paired with their execution records」（p6），原笔记漏了「与执行记录配对」，已补。
- **组件表路径**：Table 5（p22）里 C4 是 `tool_descriptions/tool_guidance.md`（原笔记只写 `tool_guidance.md`），C6 的脚本在 `skills/<n>/scripts/*`（原笔记写 `scripts/*`）；激活一列改为原文标签（skill tool / task tool / run via bash / inside the tool loop），已改。
- **库的组织**：D.2（p21）——每个 benchmark 域一个库目录、任务域内顺序执行、条目 = 完整被采纳的树 + `EXPERIENCE.md`、索引列出全部条目、可执行组件「retained rather than summarised as prose」；p7 另有「证据不足时反思不加新经验条目」。这些原笔记只有半句，已在 §2.3 段补齐。
- **「改进期是否真的不用 verifier」**：§2.1（无 ground-truth answers 或 labeled validation feedback）、A.1 的 Label 条（Harness² 用 behavioral contrasts，无即时或延迟的正确性标签；「Benchmark scores are reserved for evaluation」）、D.2 的 guard（含 grader verdict / rubric / score 的工作目录拒绝交出）三处一致；评测仍用各 benchmark 自带 verifier/judge。笔记按此口径写，未把「不使用 verifier」扩大成「没有评测」。
- **Table 4 归类复核**：HarnessX 行 = Object「Harness + Weights」、Stage「Offline」、Label ✓、Streaming ✗、Scaling ✗、Improver Update ✓；Harness² 行 = Harness / Online / ✗ / ✓ / ✓ / ✓。原笔记「Offline / Harness + Weights / 有 improver update」无误。A.1 末句「a check records an update mechanism, not verified gains in improvement ability」说明该表只记机制有无；已在新增的前置第 3、7 条写明这一点，避免读成对 HarnessX 的效果贬低。
- **留一法与库迁移的对照**：Figure 11（p24）是「把该任务自己的条目从已完成的库里删掉再重跑」，重跑可读到更晚任务条目、且重复执行本身可能贡献差值，原文自述为 offline reuse analysis，不估计在线增益（前置第 5 条按此写）。Figure 7 右（p10）的迁移对照是同配置、无跨库经验的单步结果 76.5/76.4/79.5（对应 77.1/76.9/82.4），已在 §2.3 Reuse 段注明「有对照」，未改动「主要结果」里的数字与结论。

**新增内容**

- `### 前置知识：读懂本节所需的背景`（7 条，约 22 行）：① harness 作为可执行文件树的定义；② 改进期无验证器 + 单遍任务流；③ 与离线基准演化的信息条件差异（含 Table 4 两栏只记机制）；④ 库的写入/检索/复用三步；⑤ 留一法在测什么、不在测什么；⑥ 权重冻结 vs 库演化；⑦ RRSI / HarnessX / HarnessDev / HarnessPro / Prime Agent 的一句话定位。除标注「原文」的小节归属外，均为本笔记补充的前置背景，不是作者主张。
- `### 延伸阅读`（方法节末）：只放跨篇链接（RRSI 00212、HarnessX 00199、HarnessDev 00189、HarnessPro 00218、Prime Agent 00205），措辞为「需要时再看，不影响理解本节」，不作为理解前提。
- 数据流框下补一句：该图画的是并行递归 $k>1$；$k=1$ 时只有 1 次参考执行、2 个候选、1 个合成会话并跳过终选（p5–6）。

**未改动**：「核心结论」「问题」「核心想法」「主要结果」「边界与局限」「与其他工作的关系」的事实、数字与结论一律保留；阅读日期行未动。仍无法确认的点沿用上一节：WorkBuddy 容器超时是 3,600 还是 7,200 秒（p21 括注歧义）；顺序递归「单调」为原文表述（测量确认单调，仅 k=2–4 接近平台）。

## 2026-11-28 独立审计（方法自足版）

- **基准**：`/tmp/opencode/pdfs/2610.14224-v1-harness2.pdf`，37 页，8,101,889 B，sha256 `440be1f694f3b0fdfb8e612e9b2288ff0d8ab38641cfd1064fd77052ba360282`（与上节记录一致）。
- **核对范围**：§2.1 p3–4、§2.2.1 p4–5、§2.2.2 p5–6、§2.3 p6–7、Eq (1)–(4)、§3.1 p7、附录 A.1 p17–18、D.2 p21、D.3/Table 5 p22、Table 1 p8、Table 2 p9、E.2 p23–24。
- **确认**：Eq (1)–(4) 的输入输出、$j$/$r$ 取值范围、$\mathrm{Compose}_j$ 下标、$\mathcal H^\star_t$ 与 $\mathcal R_t$ 的位置逐项一致；「改进期不接 verifier」由 §2.1、A.1 的 Label 条（“Benchmark scores are reserved for evaluation.”）与 D.2 的 guard（含 grader verdict / rubric / score 的工作目录拒绝交出）三处支持；Table 1/2 的 12 个组合数字未改。
- **修正**：
  1. 「RRSI 用四项正则」与 RRSI 原文不符：RRSI 的机制是提议侧 3 项（退火预算、台账、结构化探索）+ 选择侧 4 项（泄漏筛查、噪声地板、成本准入、结构剪枝），共 A–G 七项；改为按名称列出的「一组离散正则」。`audit.md` 关系节同一处也改。
  2. 「论文没有做实验检验」「原文没有做对照实验」改为「没有报告…」。
- **仍无法确认**：WorkBuddy 容器超时是 3,600 还是 7,200 秒（p21 括注歧义）；顺序递归「单调」是原文表述（k=2–4 接近平台）。
- **doc_lint**：通过（独立公式块 4、行内公式 135、0 问题）。

## 2026-11-29 第三轮独立审计

- **基准**：arXiv:2610.14224v1，37 页，sha256 `440be1f694f3b0fdfb8e612e9b2288ff0d8ab38641cfd1064fd77052ba360282`；本轮重抽 p3–p11（§2–§4）、p17（附录 A.1）、p21–p23（附录 D.2/D.3、E.2），不沿用前两轮结论。
- **确认（页/式号）**：
  - Eq (1) p4、Eq (2) p6、Eq (3) p6、Eq (4) p7 与笔记一致。
  - 「改进期无验证器」有原文支撑：§2.1 p4 “without ground-truth answers or labeled validation feedback”；§A.1 p17 “Harness2 uses behavioral contrasts without immediate or delayed correctness labels. Benchmark scores are reserved for evaluation”；§D.2 p21 “A guard refuses to hand over any working directory that contains a grader verdict, rubric, or score”。笔记前置第 2 条与之一致。
  - Table 1 p8、Table 2 p9 的 12 个单步组合、Table 3 p10（3.1/1.8、2.9/3.7、1.6/1.9）、Figure 7 p11（+0.9/+4.4/+5.1；+0.6/+0.5/+2.9）、§E.2 的 2–10% 均一致。
- **修正**：
  1. 结果第 4 条原写「不再按声明的 scope 读轨迹掉得最多」，但 WorkBuddy 上去掉库掉 3.1、去掉 scoping 掉 2.9；改为「在 JobBench 上掉得最多（3.7，超过该 benchmark 上去掉库的 1.8），WorkBuddy 上则是去掉库最多（3.1 对 2.9）」（Table 3，p10）。
- **仍无法确认**：WorkBuddy 容器超时是 3,600 还是 7,200 秒（p21 括注歧义）；顺序递归单调性（k=2–4 接近平台）。同上轮。
- **校验**：`doc_lint.py` 通过（独立公式块 4、行内公式 135、0 问题）。

