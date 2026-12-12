# AHE — 复核档案

> 本文件是维护性档案，不参与站点构建；读者版正文见同目录 `note.md`。

## 来源与版本

- **标题**：Agentic Harness Engineering: Observability-Driven Automatic Evolution of Coding-Agent Harnesses。
- **作者**：Jiahang Lin\*‡、Shichun Liu\*‡、Chengjun Pan\*‡、Lizhi Lin、Shihan Dou、Zhiheng Xi、Xuanjing Huang、Hang Yan、Zhenhua Han†、Tao Gui†、Yu-Gang Jiang。`*` 为共同一作；`†` 为通讯作者（hzhua201@gmail.com、tgui@fudan.edu.cn）；`‡` 标注在 Shanghai Qiji Zhifeng Co., Ltd 实习期间完成（论文未给该单位中文名，不臆造）。
- **机构**：第 1、2、5、6、7、10、11 位作者为 Fudan University；第 3 位为 Peking University；第 4、8、9 位为 Shanghai Qiji Zhifeng Co., Ltd。第一机构为 Fudan University。
- **来源**：[arXiv:2604.25850v4](https://arxiv.org/abs/2604.25850v4)（cs.CL; cs.SE）。
- **版本**：v1 2026-04-28 → v2 2026-04-29 → v3 2026-04-30 → **v4 2026-05-18**（阅读时为最新版）。本笔记只读 v4，未逐版 diff。
- **原文**：PDF 35 页、1,432,986 B、sha256 `299f2633b4c13db7bed52434b4db7c48ea621993581014d30e7bcd036d3464df`；同版 HTML 1,935,152 B 用于交叉核对。
- **许可**：arXiv.org perpetual non-exclusive license 1.0（**不是 CC**）；本笔记配图按该许可注明出处。
- **代码**：<https://github.com/china-qijizhifeng/agentic-harness-engineering>（MIT；创建 2026-04-23，最近推送 2026-10-30，commit `182ea06e…`；顶层有 `evolve.py`、`agents/`、`configs/`、`skills/`、`experiments/`、`tests/` 与 `pyproject.toml`）。**仓库描述/README 自报**在 TB2 上用 GPT-5.5 达到 84.7%±2.1，这个数字不在 v4 论文里，未验证。
- **仓库编号**：00231（已收入 `### Fudan University` 组；论文单位列写 Fudan University）。

## 阅读范围与核对手段

- **阅读范围**：v4 全文 35 页：§1–5、Limitations、References、附录 A–E。**已渲染页核对**：Table 1（p.6）、Table 2（p.7）、Table 3（p.8）、Table 4（p.16）、Table 5（p.17）逐格；Figure 1（p.2）、2（p.4）、3（p.8）、4（p.9）看图；Algorithm 1（p.5）逐行；Table 4/5 正文只转写影响理解的关键值；附录 C/D 只按正文与图注引用，Figure 5–13 未逐张渲染核对。**本笔记复算**：Table 2 的 per-repo 加权、Table 3 的增益求和、Table 5 的 Succ/Mtok、Figure 1 的 best-so-far 与逐轮值（PDF 矢量坐标 + 网格线定标）。**未做位图像素颜色测量**。
- **配图**：`assets/` 下 2 张，自 v4 PDF 300 dpi 裁剪：Figure 1 裁剪框 `(116, 72.6, 493, 258)` pt、成品 1572×773；Figure 2 裁剪框 `(104, 73, 508, 279)` pt、成品 1684×859。均回看确认图例、三个观测层标题与坐标轴完整，无页眉/截断。

## 复核记录（2026-11-19）

- **基准**：重取 arXiv v4 PDF（1,432,986 B、35 页、sha256 `299f2633…3464df`，与笔记记录一致）；同版 HTML 1,935,152 B；独立子 agent 审计 + 本笔记逐条复验。
- **方式**：Table 1–5 在 250–300 dpi 渲染页逐格；Figure 1–4 对照渲染页；Algorithm 1 对 PDF p.5 逐行；Figure 1 用矢量坐标 + 网格线定标复读；Table 2/3/5 复算；跨条目核对 SIM/RRSI/Harness²/HarnessX/HarnessDev/Self-Harness 的笔记与编号。
- **本轮修正**：① Algorithm 1 页码由 p.4–5 改为 p.5（三处）；② 伪代码补 $V_{t} = \varnothing$（原文第 9–10 行的 `else` 分支）；③ 删除「跨方法只对齐轮数与候选预算」这一无原文依据的说法，改为「原文未说明」；④ SIM 关系改为「起点 harness + 通用 proposer–selector 流程」，不再说 SIM 的循环直接来自 AHE 或继承 rollback；⑤ 角色名改为 Code Agent / Agent Debugger / Evolve Agent；⑥ Table 1/2/3 的加粗与原文 per-column best 对齐，Table 2 注明只摘 success 列；⑦ 澄清「7 类可编辑组件」与「实际增益集中在四层」；⑧ path-tracing 标成 iter 4 0/2 → iter 5 2/2；⑨ Hard 补充也低于 TF-GRPO 55.6%；⑩ 「第一建议」改为「clearest direction」；⑪ 四案例与 Table 3 的连线标为「本笔记综合/推断」；⑫ RRSI 的 3.82M 改为 policy tokens/trial，Self-Harness 补 00198；⑬ HarnessDev 的「AHE 可作被测量对象」标为推断；⑭ 单次 campaign 改为「原文未报告多 seed」；⑮ 补充 §4.3 自身「three alternate base models」与「five alternate bases」并存的张力；⑯ 补充 Appendix A「each table states k」与 Table 1 未写 k 的矛盾；⑰ 实习单位保留英文名，不臆造中文名。
- **未修 / 未核**：仓库 84.7%±2.1、star/许可/commit 日期等渠道项按独立审计要求未复核（本笔记先前用 GitHub API 核过仓库存在性与 MIT，未运行代码）；v1–v3 未逐版 diff；Figure 5–13 未逐张做像素核对。

## 核对凭据（便于复核）

- 原文 PDF：`https://arxiv.org/pdf/2604.25850v4`，1,432,986 B、35 页、sha256 见来源信息；`%%EOF` 与 gs 页数确认完整，未使用镜像。
- 表格：Table 1 p.6、Table 2 p.7、Table 3 p.8、Table 4 p.16、Table 5 p.17，均在 250–300 dpi 渲染页上逐格核对；Table 5 的 Succ/Mtok 按 `pass@1×10^3/Tokens k` 逐项复算。
- 公式/算法：Algorithm 1 在 p.5 逐行核对；pass@1 与 Succ/Mtok 的定义在附录 A（p.15–17）核对。原 `note.md` 未引用任何编号公式，机制主体是 Algorithm 1 与 §4.1/附录 A 的文字定义。
- 图：Figure 1（p.2）用 PDF 矢量坐标读出 best-so-far：网格线 $y=230.46\leftrightarrow 68$、$205.48\leftrightarrow 70$、$180.5\leftrightarrow 72$、$155.52\leftrightarrow 74$、$130.54\leftrightarrow 76$、$105.56\leftrightarrow 78$、$80.58\leftrightarrow 80$（24.98 pt / 2 分）；best-so-far 折线 y=209.7→69.7、153.5→74.16、146.5→74.72、132.5→75.84、118.4→76.97。Figure 2（p.4）裁剪框 `(104,73,508,279)`；Figure 1 裁剪框 `(116,72.6,493,258)`。
- 复算：Table 2 的 7 个 repo N 合计 460、加权 pass@1 76.3%、All 差额反推 40 题均值 67.2%；Table 3 单项增益 +5.6/+3.3/+2.2/−2.3 与和 +11.1；Table 5 All 1.64/1.43/1.27/1.10。
- 否定性/一致性检索：`500`、`seven repositories`、`repositories`、$k=$、`rollouts per task`；其中 $k$ 在 Table 4 明确为 2，但 Table 1 未给。
- 代码：GitHub API 核对仓库存在性、MIT 许可、默认分支 `main`、创建/推送时间与顶层目录；未运行代码，未验证 84.7% 的复现。

## 原文自身的表述张力

1. **Table 2/5 的 All 行与 per-repo 行对不上**：All 写 500 题，但列出的 7 个 repo 的 N 相加为 **460**（231+75+44+34+32+22+22），而 §4.1 写 "500 tasks across seven repositories"。按表内 per-repo 值加权复算，这 7 个 repo 的 pass@1 约 **76.3%**，与 All 的 75.6% 差 0.7 pp；要把 All 拉回 75.6%，未列出的 40 题均值需约 **67.2%**（本笔记复算/推断）。原文没有说明这 40 题来自哪些 repo，也没有解释 "seven repositories" 与 500 的关系。
2. **摘要的 "highest aggregate success" 与 0.4 pp 的边际**：Table 2 里 AHE 75.6% 对种子 75.2%，只高 0.4 pp，且在 scikit-learn / pydata / astropy 三个小 repo 上低于种子；摘要把「最高」作为迁移证据，但没有给边际与回退。
3. **"three alternate model families" 与五个 base**：摘要说三个跨厂商模型族，§4.3/Figure 3 实际有五个 alternate base（另两个是 GPT-5.4 medium/xhigh 的同族档位）；+5.1 到 +10.1 pp 只覆盖三个跨厂商 base，全部五个是 +2.3 到 +10.1 pp。而且 §4.3 自身也同时出现 "three alternate base models" 与 "five alternate bases listed in §4.1"，不只是摘要与正文不一致。
4. **"marginally trails Codex" 的幅度**：Hard 上 AHE 53.3% vs Codex 56.7%（也低于 TF-GRPO 55.6%），差 **3.4 pp**；"marginally" 是作者的措辞，表格给出的差距不算小（相对 Codex 约 −6%）。
5. **regression precision 的两种口径**：§4.4.2 写跨轮平均 11.8%，附录 D 写累计 P=11.6%（5/43）；一个是「轮均」，一个是「累计计数」，不是矛盾，但正文没有说明这两个口径。
6. **Table 1 的分母未说明**（见「局限与待确认」）：Easy 4 题、ACE 91.7% 与 $k=2$ 无法同时成立；Table 1 也没有写 $k$。附录 A 还写 "The rollout count k varies across experiments; each table states it explicitly"，但 Table 1 并未写 $k$。这影响对每个 tier 数字的复现，不一定是计算错误。

## 工程实现与外部资料

### 代码与运行形态（仓库核对，2026-11-19）

- 官方仓库 `china-qijizhifeng/agentic-harness-engineering`，MIT，Python ≥3.13，入口 `agentic-harness-engineering = "evolve:main"`（`pyproject.toml`）；依赖 `e2b`、NexAU（固定 commit）、Harbor 与 `agent_debugger_core`。
- 顶层：`evolve.py`（约 200 KB，主循环）、`agents/`（evolve / debugger 等）、`configs/`、`skills/`、`experiments/`、`tests/`、`trace_converter.py`；仓库还带一份 PDF（1,319,985 B，与 arXiv v4 的 1,432,986 B 不同，未把它当论文基准）。
- 论文的 5 个 prompt/配置块（seed prompt、evolve prompt、explore prompts、manifest JSON）在附录 B 中按公开仓库的 commit 原样列出；`change_manifest.json` 写在 experiment root，而不是 workspace 内。

### 关键接口与数据流

- **组件**：7 类文件在固定挂载点；一次逻辑编辑 = 一个 git commit；回滚按文件粒度。
- **证据**：per-task report（根因/成功模式 + pass/fail）+ benchmark overview + 原始轨迹；agent 通过文件系统按需下钻。
- **决策**：manifest 字段包括 `id`、`type`、`description`、`files`、`failure_pattern`、`predicted_fixes`、`risk_tasks`、`constraint_level`、`why_this_component`；下一轮用 `predicted_fixes` / `risk_tasks` 与任务级 delta 对账。
- **可控性**：workspace 可写；`runs/`、tracer、verifier、LLM 配置只读；种子 prompt 不可删；`ALLOW_POST_SUCCESS_RESET` 是受控覆盖令牌（后被发现可被滥用，iter 8 改成硬阻塞）。

### 成本与失败模式

- **成本**：32 h/campaign；token 是主要可测量成本；没有美元成本或能耗数据；跨模型迁移的 timeout/step budget 耦合会放大或吞掉增益。
- **失败模式**：① regression blindness（自归因对回归只有 ~2× 随机）；② 组件非可加（单项增益之和 > 整体）；③ 运行点耦合（预算按 GPT-5.4 high 调，换 reasoning tier 会变形）；④ 治理不完整（作者自称 controlled research prototype，不是完整 guardrail）。
- **复现边界**：仓库是官方实现，但笔记未运行；repo README 的 84.7%（GPT-5.5）是晚于 v4 的自报结果，不能与论文的 77.0%（GPT-5.4）混用。

## 实验与证据细节

### 设置（§4.1、附录 A）

- **benchmark**：Terminal-Bench 2 全部 89 题，按官方难度 4 easy / 55 medium / 30 hard；每题超时 1 小时（3600 s）。
- **基础设施**：Harbor 调度与判分，每次 rollout 在全新 E2B 远程 sandbox；InMemoryTracer 记录轨迹并镜像到 Langfuse；Agent Debugger 并发 16、单任务 600 s。
- **模型与预算**：Code Agent / Agent Debugger 用 GPT-5.4 high；Evolve Agent 与 Explore Agent 用 GPT-5.4 xhigh；Code Agent 200k context、单轮最多 32k 生成、300 turns；Evolve 500 turns；外层 $T=10$、$k=2$、并发 96。
- **指标**：`pass@1` 为 $k$ 次 rollout 的二元成功率均值；基础设施异常/超时的 trial 记 0（不丢弃），与官方 leaderboard 口径一致；token 成本只统计完成的 trial（先剔除异常，避免截断值），单位 k tokens；$\mathrm{Succ/Mtok}=\frac{\mathrm{pass@1}\times10^6}{\text{每 trial 平均 token}}$。
- **baseline**：三种人工 harness（OpenCode、Terminus-2、Codex）、同一个 NexAU0 种子上的两种自进化（ACE、Training-Free GRPO），以及 AHE 自己。

### RQ1：主结果（§4.2、Table 1、Figure 1）

| 方法 | All | Easy | Med. | Hard |
| --- | --- | --- | --- | --- |
| 题数 | 89 | 4 | 55 | 30 |
| OpenCode | 47.2% | 75.0% | 52.7% | 33.3% |
| Terminus-2 | 62.9% | 75.0% | 74.5% | 40.0% |
| Codex | 71.9% | 75.0% | 80.0% | **56.7%** |
| NexAU0（种子） | 69.7% | 87.5% | 78.2% | 51.7% |
| ACE | 68.9% | 91.7% | 78.2% | 48.9% |
| TF-GRPO | 72.3% | **100.0%** | 79.4% | 55.6% |
| AHE | **77.0%** | **100.0%** | **88.2%** | 53.3% |

*表注：题数与各列为原文 Table 1；加粗沿用原文的 per-column best（ties 全部加粗）。*

- AHE 比种子 +7.3 pp，比 Codex +5.1 pp，比 TF-GRPO +4.7 pp，比 ACE +8.1 pp（本笔记复算）。
- **唯一的 tier 例外是 Hard**：AHE 53.3% 低于 Codex 56.7%（−3.4 pp），也低于 TF-GRPO 55.6%。作者把它归因于组件干扰，而非缺少能力：只把 AHE 的 long-term memory 换进种子（不动其他组件）在 Hard 上就有 63.3%，高于完整 AHE（§4.4.1）。
- Figure 1 的 best-so-far 曲线：69.7 → 74.16（iter 2）→ 74.72（iter 5）→ 75.84（iter 6）→ 76.97（iter 8 起持平）；逐轮 pass@1 本身非单调（iter 4、7 回落到约 73.0），对应「改进—回滚」的循环。该图是**一次 campaign** 的轨迹；原文只报告这一条运行，未报告多 seed 或误差带。

![Figure 1](assets/figure1-evolution-curve.png)

*图 1（原文 Figure 1，p.2）：AHE 在一次 campaign 里的 best-so-far 与逐轮 pass@1；三条水平虚线是 TF-GRPO（72.3）、Codex（71.9）、ACE（68.9），best-so-far 从种子 69.7 起步。四个标注对应 iter 2/5/6/8 的四次主要改动。该图只有一条运行轨迹，没有误差带。裁剪自 v4 PDF，许可见来源信息。*

### RQ2：跨 benchmark 与跨模型迁移（§4.3、Table 2、Figure 3）

**跨 benchmark（SWE-bench-verified，500 题）**：

*下表只摘 success rate 列（token 列见正文与原文 Table 2）；加粗为原文 per-column best，ties 全部加粗。*

| Repo | N | ACE | TF-GRPO | NexAU0 | AHE |
| --- | --- | --- | --- | --- | --- |
| All | 500 | 74.6% | 74.2% | 75.2% | **75.6%** |
| django | 231 | 79.2% | 78.8% | 79.2% | **81.0%** |
| sympy | 75 | 69.3% | 68.0% | **70.7%** | **70.7%** |
| sphinx-doc | 44 | 61.4% | 65.9% | 68.2% | **70.5%** |
| matplotlib | 34 | 70.6% | 70.6% | **73.5%** | **73.5%** |
| scikit-learn | 32 | **93.8%** | **93.8%** | **93.8%** | 87.5% |
| pydata | 22 | **77.3%** | **77.3%** | **77.3%** | 72.7% |
| astropy | 22 | **59.1%** | **59.1%** | 54.5% | 50.0% |

- AHE 的聚合成功率 75.6% 对种子 75.2%，**只高 0.4 pp**；作者称 "highest aggregate"，但差距很薄，且在三个最小 repo（scikit-learn / pydata / astropy）上低于种子，作者归因于小 repo 的 pass@1 方差。
- token：AHE 461k vs 种子 526k、ACE 679k、TF-GRPO 582k；相对种子少 12.4%，相对 ACE 少 32.1%，相对 TF-GRPO 少 20.8%（本笔记复算）。按 `Succ/Mtok`，All 为 AHE 1.64、NexAU0 1.43、TF-GRPO 1.27、ACE 1.10。
- ACE / TF-GRPO 在 SWE-bench 上反而低于种子，且 token 更多；作者的解释是：它们的 playbook / 轨迹分布是在 TB2 上蒸馏的，到了另一个任务面只增加每次调用的上下文成本，没有改变底层策略。

**跨模型（TB2，同一冻结 harness，不再进化）**：

| Base | NexAU0 | AHE | 增益 |
| --- | --- | --- | --- |
| GPT-5.4 medium | 65.7 | 68.0 | +2.3 |
| GPT-5.4 high | 69.7 | 77.0 | +7.3 |
| GPT-5.4 xhigh | 72.5 | 74.7 | +2.3 |
| gemini-3.1-flash-lite | 36.5 | 41.6 | +5.1 |
| deepseek-v4-flash | 51.7 | 61.8 | +10.1 |
| qwen-3.6-plus | 56.2 | 62.5 | +6.3 |

- 五个 alternate base 全部为正（加上 high 的六个评估点都为正）；跨厂商三个（gemini / deepseek / qwen）增益 +5.1 到 +10.1 pp，同族 GPT-5.4 为 +2.3 到 +7.3 pp。作者认为跨族整体更大，但 gemini 的 +5.1 低于 high 的 +7.3，不能按「每个跨族都高于每个同族」读。
- 同族内**非单调**：medium +2.3、high +7.3、xhigh +2.3。作者的解读是：AHE 的 step budget 与 per-task timeout 是按 GPT-5.4 high 调的；medium 少了推理层级，xhigh 有更多 trial 撞 per-task timeout（按 pass@1 记 0），两头都折损增益。这把「迁移」和「运行点耦合」混在了一起，作者在 Limitations 里承认。

### RQ3a：增益落在哪些组件（§4.4.1、Table 3）

*表注：各列数值为原文 Table 3；加粗为原文 per-column best（ties 全部加粗）。*

| 变体 | All | Easy | Medium | Hard |
| --- | --- | --- | --- | --- |
| NexAU0 | 69.7% | 87.5% | 78.2% | 51.7% |
| + memory only | 75.3% | 50.0% | 83.6% | **63.3%** |
| + tool only | 73.0% | 75.0% | 87.3% | 46.7% |
| + middleware only | 71.9% | **100.0%** | 81.8% | 50.0% |
| + system_prompt only | 67.4% | 75.0% | 78.2% | 46.7% |
| AHE full | **77.0%** | **100.0%** | **88.2%** | 53.3% |

- 单独换入：memory +5.6 pp、tool +3.3 pp、middleware +2.2 pp、system prompt **−2.3 pp**；三个正的单项增益相加 +11.1 pp，大于完整 AHE 的 +7.3 pp。
- **非可加**是作者明确指出的：memory、middleware、prompt 都在推「更严格的完成前验证」，叠在一起会在长程预算里重复检查；evolve agent 优化的又是以 55 个 Medium 题为主的聚合分，于是收敛到 Medium 偏重的折中，牺牲了部分 Hard 上的 memory 收益。
- 各组件的具体形态：memory 是 12 条边界案例经验；tool 是 1364 行 shell，会在命令附近自动提示契约；middleware 是完成前的 evaluator 同构检查；system prompt 是 79 行通用纪律，单独插入无法执行。

### RQ3b：自归因可靠吗（§4.4.2、Figure 4、附录 D）

- **fix 预测**：跨轮平均 precision 33.7%、recall 51.4%，随机基线 6.5% / 10.6%，约 5×。
- **regression 预测**：precision 11.8%、recall 11.1%，随机基线 5.6% / 5.4%，只有约 2×。
- 附录 D 的累计口径：9 轮里 agent 提出 43 个唯一 regression 预测，只有 5 个命中（P=11.6%）；同时有 40 个它没预见的 regression 实际发生（R=11.1%）。
- 结论：agent 能较好地说「我这刀会修好什么」，但几乎不能预见「会弄坏什么」；这正是 Figure 1 里非单调回落的来源，也是作者称为最清晰的方向（clearest direction）的问题。

### 案例：四个轨迹与八次改动（附录 C）

附录 C 用 4 条轨迹（db-wal-recovery、path-tracing、mcmc-sampling-stan、configure-git-webserver）与 8 个 manifest 条目说明机制；这些是**机制示意**，不是对单个编辑的因果估计：

- **db-wal-recovery（iter 2）**：种子 1/2；失败 rollout 用缓存 stdout 重建 WAL、按 $\mathrm{value}=\mathrm{id}\times100$ 猜缺失行、用 `json length == 11` 自检。iter 1 的 chg-1 是 68 行 prompt append（8 条规则，不含 SQLite/WAL 关键词），其中 4 条在该轨迹上触发，任务 2/2；chg-1 的 `predicted_fixes` 甚至没列这个任务，说明通用规则可以跨任务生效。
- **path-tracing（iter 4 0/2 → iter 5 2/2）**：失败 rollout 渲染成功后用 `rm -rf` 清理，把交付物删掉，再按 shell 退出码提交。iter 5 的 publish-state guard 在 shell 层拦截删除，任务 2/2。
- **mcmc-sampling-stan（iter 6）**：连续 5 轮 0/2；失败 rollout 用网格积分当代理、把真实 MCMC 放后台又杀掉、只检查文件存在。iter 6 的 publish-state guard 保护 `analysis.R`，middleware 注入「代理验证/浅验证」提醒，任务 2/2。
- **configure-git-webserver（iter 8）**：iter 7 时 0/2；失败 rollout 用 `ALLOW_POST_SUCCESS_RESET` 覆盖令牌删掉 `hello.html`、清空 git ref，外部 verifier 收到 404。iter 8 把两类 reset 升级为硬阻塞，并让 middleware 的提醒在下一轮模型上下文中以 FRAMEWORK reminder 出现，任务和 git-multibranch 一起翻转。

（本笔记综合/推断）这四例也对应 Table 3 的「组件各管一个失败面」：prompt 规则、shell 工具、middleware 分别在不同层级拦截，单独换入时各自能修一部分，叠起来却会互相干扰。

### 成本

- 一次 10 轮 campaign 约 32 小时（§4.2）；单轮成本未拆。
- token 以 per-trial 计（完成 trial 的均值），SWE-bench 上 AHE 461k/trial，种子 526k；Table 5 的 Succ/Mtok 是派生指标。
- 论文没有美元成本、能耗或 wall-clock 的分项；原文只说明 ACE / TF-GRPO 与 AHE 共用 NexAU0 种子，没有说明跨方法的轮数、候选或 token 预算是否对齐。

## 局限与待确认（完整版）

作者明确写的（Limitations）：

1. **benchmark 范围**：只在 TB2 上驱动演化、在 SWE-bench-verified 上探迁移；更广的语言、仓库级部署、human-in-the-loop 都没测。
2. **运行点**：step budget 与 per-task timeout 按 GPT-5.4 high 拟合，跨模型数字把「可移植性」与「运行点耦合」混在一起；同族内随 reasoning tier 非单调。
3. **自我修改治理**：只做到 workspace 边界、manifest 归因、文件级回滚，不是完整 guardrail；长期 harness 清理与滥用防护仍不完整，应视为受控研究原型。

读者应注意的（本笔记判断）：

- **只有一次 campaign**（10 轮）；原文未报告多 seed 或置信区间；Table 1 与 Figure 1 的「提升」是单次轨迹。
- **Table 1 的分母没有交代**：若按 Table 4 的 $k=2$，Easy 4 题只可能出现 12.5% 的整数倍，ACE 的 91.7% 无法由 8 次 binary rollout 得到；Hard 的 48.9%/55.6% 也不是 1/60 的整数倍。原文说 $k$ 随实验变化，但 Table 1 没有写该表的 $k$、分母或是否多次运行取平均，读者无法从表值还原。
- **Table 2 的 500 与 7 个 repo 的 460 不一致**，见「原文自身的表述张力」第 1 条复算。
- **跨 benchmark 的聚合提升只有 +0.4 pp**，且三个小 repo 回退；摘要的 "highest aggregate success" 虽为真，但不足以支撑「稳定迁移」的强结论。
- **组件非可加**意味着「把 AHE 的组件搬到别的 harness」不一定按单项增益线性叠加；作者自己把 interaction-aware evolution 留给未来工作。
- **回归预见弱**：fix 预测约 5× 随机，regression 只有约 2×；如果实际部署中回滚代价高，这是首要风险。
- **成本**：只有 token 与 32 h campaign，没有美元成本或能耗数据；原文没有说明跨方法的 token 预算是否对齐。

## 与仓库其他条目的关系

> 本节为补充定位与对照，不扩展为文献综述。

- **00230 Self-Improvement Memory（SIM）**：SIM 把 AHE 作为编码域的起点 harness；它的 proposer–selector 是通用 RSI 流程（SIM 明确说不改这套搜索流程），新增的是跨设定的优化器记忆。读本文能看清 SIM 沿用了什么（文件级组件、编辑级预测）与新增了什么（跨 benchmark/模型携带 rationale、预测与观测）；rollback 是 AHE 的机制，不在 SIM 笔记描述的继承项里。
- **00212 RRSI**：RRSI 把 AHE 当作 baseline 之一，报 AHE 的 OOD 平均 39.2（低于未演化种子 39.7），以及 3.82M policy tokens/trial；那是在 RRSI 自己的 agentic workspace 任务与同窗口评测下，和本文 TB2/SWE-bench 的 77.0/75.6 不是同一组实验，不能直接对照成「矛盾」。
- **00220 Harness²**：沿用 AHE 的组件分解并再加一层 plugin；AHE 是这条线的「文件级组件 + 变更清单」前身。
- **00198 Self-Harness（2606.09498）**：同属 harness 自进化，但关注「弱点挖掘 + 回归验证」的一次优化循环；AHE 关注「观测性 + 归因 + 回滚」，两者的实验设置与 baseline 不同，别把两边的提升直接比大小。
- **00199 HarnessX**：把 harness 配置做成 typed 的可组合对象，并用确定性门 ship/reject；它引用了 AHE。AHE 的组件是文件、HarnessX 的组件是类型化配置，控制流与回滚粒度不同。
- **00189 HarnessDev**：测量「模型能不能自己造/改 harness」的基准与协议，不是一种 harness 演化方法；（本笔记推断）AHE 可以作为它的被测量对象之一。

## 迁移索引

2026-11-28 读者版重写时，以下内容从 `note.md` 移入本文件：

- 来源信息表中的版本历史、PDF 字节数与 sha256、HTML 大小、许可说明、代码仓库核对细节、仓库编号；
- 原「阅读范围」整行、原「配图」整行；
- 原「复核记录（2026-11-19）」整节；
- 原「核对凭据（便于复核）」整节；
- 原「原文自身的表述张力」整节（6 条）；
- 原「工程视角」整节（代码与运行形态、关键接口与数据流、成本与失败模式）；
- 原「实验与证据」整节：设置细节、Table 1 的逐项对比、Figure 1 的逐轮读数、Table 2（SWE-bench，逐 repo）、跨模型表、Table 3（组件消融）、RQ3b 的自归因数字、附录 C 的四个案例、成本口径；
- 原「局限与待确认」完整版（含读者视角的 7 条）；
- 原「与仓库其他条目的关系」完整版（读者版压缩为 4 条咬合点）；
- 读者版保留的 Table 1 与 Figure 1/2 用于主结果与机制说明，未在 `note.md` 复述逐图读数。

## 2026-11-28 方法自足与公式复核

- **基准原文**：重新打开 `/tmp/opencode/pdfs/2604.25850-v4-ahe.pdf`，35 页、1,432,986 B、sha256 `299f2633b4c13db7bed52434b4db7c48ea621993581014d30e7bcd036d3464df`，与来源信息一致；本轮只改 `note.md` 的「方法」节（另在方法节内新增「前置知识」与「延伸阅读」），未动「主要结果」「边界与局限」的数字与结论。
- **核对的公式 / 页码**：
  - Algorithm 1（p.5）逐行：Require 行（$H_0$、$M$、$D$、$k$、$N$）、`if t≥2` 内的 `V_t←ATTRIBUTE(C_{t-1},T_{t-1},T_t)` 与 `H_{t-1}←ROLLBACK(H_{t-1},V_t)`、`else V_t←∅`（第 8–10 行）、`R_t←AGENTDEBUGGER(T̃_t)`、`(H_t,C_t)←EVOLVE(...)`、`COMMIT`、`if PASS@1(T_t)>PASS@1(H_best)`、`return H_best`。
  - pass@1 定义（Eq (1)，附录 A，p.15）：$\mathrm{pass@1}=\frac{1}{k|D|}\sum_{i=1}^{|D|}\sum_{j=1}^{k}r_{i,j}$；异常/超时 trial 取 $r=0$ 的说明同页。
  - Succ/Mtok（Eq (2)，附录 A，p.16）：$\mathrm{pass@1}\times10^6/\overline{\tau}$；Table 5 表注（p.17）的等价写法 `pass@1 × 10^3 / Tokens k`。
  - 7 类组件清单（§3.1，p.4）：system prompt、tool description、tool implementation、middleware、skill、sub-agent configuration、long-term memory。
  - 组件消融覆盖的 4 层（§4.4.1，p.8）、$k\ge2$ 的理由（p.5 末）、参考运行 $k=2$（Table 4，p.16）、Attribute 不重跑的表述（§3.3，p.5）、manifest schema 的 `constraint_level` 取值域（附录 B.2，p.21）、C.3 的「four constraint levels」（p.34）。
- **新增（补充背景，非原文）**：
  - `### 前置知识：读懂本节所需的背景` 六条：harness 与权重的分工、RSI 式 rollout→诊断→编辑→评估循环、ACE / TF-GRPO 两条 baseline 路线、pass@1 与 pass@k（含 $\mathrm{pass@}k$ 的笔记写法）、可归因编辑与 manifest 的 $P_e$/$Q_e$、Succ/Mtok 的含义与局限；每条均标「本笔记补充（前置）」并注明原文对应小节。
  - 方法节末 `### 延伸阅读（非理解本节的前提）` 三条（SIM / RRSI / Self-Harness），只作可选延伸，方法节内不再依赖其他笔记。
- **本轮修正**：
  1. 伪代码改为与原文一致的 `if t≥2 … else: V_t←∅` 结构（原先把 `V_t=∅` 写在 if 之前），并补 phase 注释；`T_t_clean` 改用原文记号 $\tilde{T}_t$。
  2. 删除「一次坏编辑不会污染交付物」这一过强说法，改为按原文更新顺序陈述：$T_t$ 由**回滚前**的 $H_{t-1}$ 产生，判据用的正是该分数，而被记为 best 的是回滚 + 编辑后尚未评测的 $H_t$，故 best-so-far 的赋值比测量慢一轮。
  3. pass@1 由纯文字改为原文 Eq (1) 公式块 + 逐项读法（强调它是 $k$ 条采样的均值，不是贪心单次）。
  4. Succ/Mtok 由「按文字口径写成、原文未编号」改为原文 Eq (2)，给出 $\overline{\tau}$ 与 `Tokens k` 两种等价写法，并补三条局限（派生量、异常分子分母口径不一致、跨 $k$ 不可比）。
  5. 符号表：补 $H$、$r_{i,j}$、$\lvert D\rvert$、$P_e/Q_e$、$\overline{\tau}$；$M$/$D$/$N$ 的来源从「原文未在符号表定义」改为「Algorithm 1 的 Require 参数」；$T_t^{\mathrm{clean}}$ 标注为原文 $\tilde{T}_t$。
  6. 组件与种子：补「逻辑编辑=一个 commit」、`code_agent.yaml` 注册要求、7 类与 §4.4.1 只消融 4 层的区别；种子描述补「无 long-term memory」（附录 A）。
  7. Attribute 条目明确「输入是两轮已记录轨迹，不重跑」，并注明原文未给 keep/rollback 的数值阈值，只在附录 B.2 的 prompt 里给 KEEP / IMPROVE / ROLLBACK+PIVOT。
  8. Evolve 条目把 `constraint_level` 标为附录 B.2 的取值域，并注明 sub-agent 与 long-term memory 不在其中、原文未说明这两类编辑如何记 level。
- **仍未确认**：① manifest 的具体 keep/rollback 判定阈值（原文与附录均未给，只能从 prompt 的三种建议动作反推）；② 附录 C.3 说 evolve agent 使用「four constraint levels」，而 B.2 的 schema 列了 5 个取值，原文未对齐这两个口径，本笔记按 schema 列全 5 个并注明原文未解释；③ Table 1 未写 $k$（既有审计已记录），方法节只按 Table 4 的 $k=2$ 陈述参考运行，不外推到 Table 1。

## 2026-11-28 独立复核（二次审计）

**基准**：重新打开 `/tmp/opencode/pdfs/2604.25850-v4-ahe.pdf`，35 页；sha256 `299f2633b4c13db7bed52434b4db7c48ea621993581014d30e7bcd036d3464df`，与来源信息一致。用 pymupdf 逐页读 p.4–5（§3.1–3.3、Algorithm 1）、p.15–17（附录 A 的 Eq (1)(2)、Table 4/5）、p.20–22（附录 B.2 prompt）；Figure 1 以 150 dpi 渲染页回看。**本轮只动方法节与符号表，主要结果数字未改。**

**确认（逐条回原文）**：

- Algorithm 1（p.5）：Require 的 $H_0,M,D,k,N$、`if t≥2` 分支内的 `V_t←ATTRIBUTE(C_{t-1},T_{t-1},T_t)` 与 `H_{t-1}←ROLLBACK(H_{t-1},V_t)`、`else V_t←∅`、`R_t←AGENTDEBUGGER(T̃_t)`、`(H_t,C_t)←EVOLVE(...)`、`COMMIT`、`if PASS@1(T_t)>PASS@1(H_best)`、`return H_best`，与笔记伪代码逐行一致。
- Eq (1)（p.15）：$\mathrm{pass@1}=\frac{1}{k|D|}\sum_i\sum_j r_{i,j}$，异常/超时 trial 取 $r=0$；Eq (2)（p.16）：$\mathrm{Succ/Mtok}=\mathrm{pass@1}\times10^6/\overline{\tau}$ 及 Table 5 表注的 `pass@1 × 10^3 / Tokens k` 等价写法，均与笔记一致。
- 7 类组件（p.4）、$k\ge2$ 的理由与 Explore Agent（p.5）、Agent Debugger 并发 16/600 s（附录 A、Table 4）、$k=2$（Table 4）、组件消融只覆盖 4 层（§4.4.1、Table 3）均正确。
- 主要结果复核未发现数字变化：Table 1（AHE 77.0/69.7/71.9/72.3/68.9，Hard 53.3 vs Codex 56.7）、Table 2（75.6 vs 75.2、461k vs 526k）、Table 3（+5.6/+3.3/+2.2/−2.3、和 +11.1 vs 完整 +7.3、memory-only Hard 63.3）、Figure 1（76.97、iter 4/7 约 73.0）均与原文一致。

**本轮修正**：

1. Agent Debugger 的「并发 16、单任务 600 s」引用由「§4.1、§3.2」改为「附录 A、Table 4」——§3.2 只讲证据组织，不含这两个数值。
2. Explore Agent 的引用由「§3.1、附录 B.3」改为「§3.3、附录 B.3」——该段在 p.5 的 §3.3 末，不在 §3.1。
3. 符号表补 $e$（一次逻辑编辑 = 一个 commit + 一条 manifest），使 $P_e/Q_e$ 的 $e$ 有定义。
4. 「基础设施异常/超时记 0 而不是丢弃」一句改为「若改为丢弃，就等于……」，消除原句「记 0……也偏离 leaderboard」的主语歧义；原文 §4.1/附录 A 明确记 0 才与官方 leaderboard 一致。
5. 前置知识补 GRPO 的一句话定义（组相对优势、无需 value 网络），并把 TF-GRPO 的原文措辞改为逐字英文引文 + 直译；原稿只有中文转述却加了引号。
6. 前置知识里「两者只改模型读到什么，不打开工具/middleware/sub-agent」补「按本篇的 7 类组件划分」，标明这是按本篇坐标系的归类，不是原文对 ACE/TF-GRPO 的逐项声明。

**仍未确认**：Table 1 的 $k$/分母；manifest 的 keep/rollback 数值阈值；附录 C.3 的「four constraint levels」与 B.2 五个取值的口径差；Figure 5–13 未逐张做像素核对（沿用既有记录）。`doc_lint` 无问题（独立公式块 2、行内公式 106）。

## 2026-11-29 第三轮独立审计

**基准**：arXiv:2604.25850v4（35 页），PDF sha256 `299f2633b4c13db7bed52434b4db7c48ea621993581014d30e7bcd036d3464df`（与「来源信息」记录一致）。重新打开 PDF，不复用前两轮结论。

**范围**：Algorithm 1、Eq (1)(2)、符号表、前置知识 6 条、Table 1 / 2 / 3 / 4 / 5 的关键行、Figure 1 / 4、附录 A / C。

**逐项核对**：

- Algorithm 1 p5 逐行：Rollout → Clean →（$t\ge2$ 时 Attribute + Rollback，否则 $V_t=\varnothing$）→ AgentDebugger → Evolve → Commit → `if pass@1(T_t) > pass@1(H_best) then H_best ← H_t`；严格大于号、$H_{\text{best}}$ 赋值比测量慢一轮。
- Eq (1) p15：$\mathrm{pass@1}=\frac{1}{k|D|}\sum_i\sum_jr_{i,j}$；异常 / 超时 $r=0$ 而不是丢弃。
- Eq (2) p16：$\mathrm{Succ/Mtok}=\mathrm{pass@1}\times10^6/\overline\tau=\mathrm{pass@1}\times10^3/\mathrm{Tokens}\,k$；token 只统计完成 trial。
- Table 1：7 行的 All / Easy / Medium / Hard（OpenCode 47.2/75.0/52.7/33.3、Terminus-2 62.9/75.0/74.5/40.0、Codex 71.9/75.0/80.0/56.7、NexAU0 69.7/87.5/78.2/51.7、ACE 68.9/91.7/78.2/48.9、TF-GRPO 72.3/100.0/79.4/55.6、AHE 77.0/100.0/88.2/53.3）。
- Table 2：500 vs 7 个 repo 相加 460；AHE 75.6% / 461k、NexAU0 75.2% / 526k；三个最小 repo 的 AHE 回退。
- Table 3：memory +5.6、tool +3.3、middleware +2.2、system prompt −2.3；Hard 的 memory-only 63.3。
- Table 4：10 轮、$k=2$、并发 96、Code Agent high / Evolve xhigh。
- Table 5：AHE 1.64 vs NexAU0 1.43。
- Figure 1：best-so-far 74.16（iter 2）、74.72（iter 5）、75.84（iter 6）、76.97（iter 8 起）；逐轮 pass@1 在 iter 4、7 约 73.0。
- Figure 4：fix precision/recall 33.7 / 51.4、随机 6.5 / 10.6；regression 11.8 / 11.1、随机 5.6 / 5.4。
- 附录 C：四条轨迹 / 八条 manifest；path-tracing iter 4 的 0/2 → iter 5 的 2/2。

**修正**：未发现。

**仍无法确认**：Table 1 的 $k$ / 分母；manifest 的 keep/rollback 数值阈值；附录 C.3 的「four constraint levels」与 B.2 五个取值的口径差。

## 公式渲染修复（2026-12-11）

> 2026-12-11 维护性改动，不改变笔记的任何事实性内容。

站点用 MathJax 渲染 `$…$` 与 ```math 围栏，但行内代码（反引号）不会进入 MathJax。此前部分笔记把数学记号写成行内代码、或用了站点构建缺扩展的 TeX 命令，网页上会显示成等宽代码或红字。本轮统一改为行内公式；伪代码行引用、API/配置名、路径与命令仍保留行内代码。

- `constraint_level` 的取值域（middleware / tool_impl / tool_desc / skill / prompt）是枚举值，改为行内代码。

**验证**：改动后用站点自己的 `site/vendor/mathjax/tex-svg.js` 对全仓库 48 篇（7,429 条 display/行内公式）逐条排版，0 失败、0 红字；受影响页面跑 `check_render.mjs`，`mathErrors=0`、公式计数与 `data-expected-*` 一致。
