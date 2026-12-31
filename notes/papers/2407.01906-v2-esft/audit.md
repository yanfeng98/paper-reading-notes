# ESFT — 复核档案

> 本文件是维护性档案，不参与站点构建；读者版正文见同目录 `note.md`。

## 来源与版本

- **标题**：Let the Expert Stick to His Last: Expert-Specialized Fine-Tuning for Sparse Architectural Large Language Models。
- **作者**：Zihan Wang¹²\*、Deli Chen¹、Damai Dai¹、Runxin Xu¹、Zhuoshu Li¹、Y. Wu¹（6 人）。
  - ¹DeepSeek AI；²Northwestern University。
  - `*` 只标在 Zihan Wang 上，脚注写 `Work done during internship at DeepSeek.`；不是共同一作，也没有 `†` 或 corresponding author 行。
  - 联系邮箱只列 `{zw, victorchen}@deepseek.com`；原文没有写谁 is corresponding author，按「联系邮箱」记录。
- **编号**：本仓库 README 编号 **00243**；编号列指向 arXiv 官方页（arXiv 论文不归档 PDF）。
- **来源**：https://arxiv.org/abs/2407.01906 ；
  - abs 页：2024-07-02 首次提交，2024-07-05 更新；citation_date 2024/07/02、citation_online_date 2024/07/05；Subjects：cs.CL; cs.AI; cs.LG；primary：Computation and Language (cs.CL)。
  - 提交历史只有 `[v1]`（2024-07-02 03:11:13 UTC）与 `[v2]`（2024-07-05 03:23:59 UTC），两条的 e-print size 均显示 8,250 KB（这是源码包大小，不是 PDF 大小）。
- **PDF 版本**：
  - **v2（本笔记基准）**：18 页；文件 **7,146,205 B**；sha256 `8a8ba80ad9495e559fcf92137141a1a5fda0773429ac528669dc15f9aa52f7a7`；PDF 元数据 creation/modification `D:20240708010736Z`、producer `pdfTeX-1.40.25`。
  - **v1（仅用于版本比对）**：18 页；文件 **7,145,612 B**；sha256 `ffd7735214d58bf64ec43bf0ff92fe43620a4fe3be37c46af6c6ce8c7981eb5d`。
- **许可**：arXiv 页面为 `licenses/nonexclusive-distrib/1.0/`，不是 CC 许可。
- **版本关系（v1 → v2，逐页文本 diff）**：
  - 页数同为 18 页，章节结构、公式 Eq. (1)–(8)、Table 1–11 与 Figure 1–9 的编号和位置未见变化；数值表未见变动（脚本比对数字集合，除页码/脚注/编号与新增文字带来的局部差异外未见表值变化；页 15 除 §H 文字重排外，Table 8 的 `Vanilla` 行由表底移至表首并改名 `Vanilla Model`，caption 改写）。
  - p1：摘要末尾在 v2 新增 `Our code is available at https://github.com/deepseek-ai/ESFT.`（v1 摘要没有这一句）；`*Work done during internship at DeepSeek.` 的位置随排版移动。
  - p5：v2 在 §4.1.2 末补 `All evaluations use few-shot examples.`；删除 v1 脚注 6（`we plan to release the ESFT training and evaluation script, the vanilla backbone model, and all trained checkpoints on different tasks.`），因而后续脚注编号 7→6。
  - p9：v2 把 §6.4 粗粒度分组实验的说明从 v1 的「Experts in the same group share the same gate for each token, initialized by the average of the original gates' vector」「We conduct experiments ... performance ... decreases ... training cost (i.e., the average number of experts used) becomes larger」改写为「share the average affinity score」「We maintain the computational cost by selecting a constant 1/8 of experts for each token」「training cost (i.e., trainable experts) rises」等；`DeepSeek-V2 MoE model` 改为 `DeepSeek-V2 model`，并重排若干句。
  - p15：Table 8 的 `Vanilla` 改为 `Vanilla Model`（该行由表底移至表首）；caption 从 `Performance comparison across methods. Results show ...` 改为 `... across methods trained on specialized tasks. Best or near-best results are shown in bold. ESFT retains ...`；§H 文字有重排/措辞调整（`Results in Table 8 show...`、`Notably...` 等）。
  - p16：Table 10 caption 末尾由 `showcases ESFT's nature in adapting ...` 改为 `showcases that ESFT can adapt ...`。
  - p1–p4 等页主要是换行/断词重排；p9/p15 的变更部分列出如上。未做 v1/v2 渲染图像素差，只做了全文文本 diff 与数字集合比对。
- **副本核验**：
  - 官方 arXiv 直接下载 v2 时 120 s 仅得到 27,495 B（`Content-Length` 为 7,146,205，文件尾不是 `%%EOF`），已丢弃。改用 alphaXiv 镜像 `https://pdfs.assets.alphaxiv.org/2407.01906v2.pdf` 下载完整 7,146,205 B（sha256 如上）。
  - 官方 `HEAD` 的 `Content-Length` 与镜像完全一致；官方与镜像在 `0–99999`、`3000000–3099999`、`7046204–7146204` 三段均返回 HTTP 206、逐字节相同。因此镜像可作为官方 v2 的同一副本阅读；未取得官方整文件 sha256。
  - v1 同法从 `https://pdfs.assets.alphaxiv.org/2407.01906v1.pdf` 下载 7,145,612 B（官方 `Content-Length` 一致）；官方与镜像在 `0–99999`、`3500000–3599999`、`7045613–7145612` 三段 HTTP 206 逐字节相同。
  - `https://arxiv.org/html/2407.01906v2` 可取（336,328 B，`</html>` 完整）；本轮正文阅读与公式/表格核对以 PDF 渲染页为准，HTML 仅用于确认图资产名（未将 HTML 作为引用基准）。2026-12-31 复核轮重新下载 v2/v1 到 `~/tmp/esft_check/`：v2 7,146,205 B / sha256 `8a8b…`、v1 7,145,612 B / sha256 `ffd7…`，与上列一致；HTML 重新取到完整 336,328 B。

## 阅读范围与核对手段

- **范围**：v2 全文 18 页：正文 p1–p10（含 §1–§7 与 Limitations），References p10–p12，Appendix A–H p13–p18；eps 全部文本用 PyMuPDF 抽取并通读，逐页分段读取确认未截断。Table 1–11、Figure 1–9 的 caption 全部读过。
- **渲染核对**：
  - p2（Eq. (1)–(3)，250–300 dpi 裁剪）、p3（Fig. 1 + Eq. (4)–(5)，300/170 dpi）、p4（Fig. 2/3 + Eq. (6)–(8)，220–300 dpi）、p6（Table 1/2，300 dpi）、p7（Fig. 4/5，110 dpi 整页 + Figure 5 局部 200 dpi 备查）、p8（Table 3 300 dpi、Fig. 6 250 dpi 裁剪）、p9（Table 4 + Fig. 7，110 dpi 整页 + 300 dpi 表格局部）、p10（正文/结论，110 dpi）以及 p14–p18（附录，120 dpi）。
  - Table 1、Table 3 的粗体用 PyMuPDF `get_text('dict')` 的 `NimbusRomNo9L-Medi` 字体核对；Table 1 的下划线用 `get_drawings()` 的细横线与数字 bbox 相交检测核对；Table 3 的 ✓/× 列归属用 `get_text('words')` 的 x 坐标核对（x≈120.7 为 Non-shared 标签列、177.9 为 Shared、235.6 为 Non-expert；首行/相关行的 `ALL`/`Relevant`/`×` 在 120.7 列，而 ✓/× 只在后两列）。
  - Table 2、Table 4、Table 6–10、Table 5/11 按文本层/渲染页读过；Table 6/7 的勾选列与 Table 3 同构（见上），未逐格做字体级加粗核对；Table 5/11 为 Appendix 的任务示例与评分 prompt 原文，未转写进读者版。
  - Figure 1、Figure 6 整图裁剪用于 `assets/`；Figure 2、3、4、5、7、8、9 只按图注/正文/整页目视引用，**未做像素测量或定量读数**（Fig. 5 的数值只引 §5.2 正文）。Figure 6 在 2026-12-31 复核轮另做了右轴红点 marker 的像素定标（见复核记录），用于说明原文 `at any point` 与逐点比较的张力；其余图未做像素测量。
- **未做/未验证**：
  - 未运行 GitHub 代码、未复现任何实验或评测；未审阅 `deepseek-ai/ESFT` 仓库代码内容，只核了 GitHub API 元数据。
  - 未做 v1/v2 渲染图逐像素差；未验证 Table 1 的方差（原文未给）。
  - 未验证 Eq. (7) 中 $K$ 的共享专家计入语义（原文未消歧；见下「原文自身的表述张力」）。
  - 未从 Fig. 5 的柱/折线读取 LoRA 的存储数值（只知正文称其更小；note 写明「未从图中读数」）。

## 核对凭据

**文件与抽取**

- v2 PDF：`/home/luyanfeng/tmp/esft/esft_v2.pdf`（临时文件，不归档到仓库）；页数 18（PyMuPDF 1.28.2 读取）；文本 57,862 字符；metadata `pdfTeX-1.40.25`、`creationDate 2024-07-08`。
- v1 PDF：`/home/luyanfeng/tmp/esft/esft_v1.pdf`（临时文件）；页数 18。
- 文本抽取用 `~/miniconda3/bin/python3 -I` + PyMuPDF；剔除了 `<32` 的控制字符后按页存入 `pdf.txt`（临时）。官方 v2 与镜像三段字节比对脚本在工作临时目录执行，脚本结果为三行 `True`（0–99999、3000000–3099999、7046204–7146204）。

**裁剪资产**

| 读者版图号 | 文件 | 来源页（PDF 文件页） | 裁剪框（pt，左/上/右/下） | DPI | 输出像素 | 元素检查 |
| --- | --- | --- | --- | --- | --- | --- |
| 图 1 | `assets/fig1-esft-comparison.png` | p3（0-based p2） | `(70, 70, 527, 211)` | 300 | 1905×589 | 目检包含顶部 Trainable/Frozen 图例、三个子图标题、全部模块标签、底部 FFT/LoRA/ESFT 标签、下方题注文字未被裁入；左边界 70 pt 未截断最左虚线框，右边界 527 pt 未截断最右专家框 |
| 图 6 | `assets/fig6-esft-efficiency.png` | p8（0-based p7） | `(55, 228, 535, 365)` | 250 | 1668×477 | 目检包含三个子面板标题、左/右双 y 轴标题与刻度、底部 x 轴、全部 p/rank 标注；上边界 228 pt 在 Table 3 caption（止于 224.6）之后，下边界 365 pt 在 Figure 6 caption（始于 368.8）之前。复核轮复测试裁 `(70,230,527,365)`：左白边 24 px、内容 bbox 已完整，左侧 `Specialized Ability` 并未被裁；为避免边距过窄统一用 `(55,228,535,365)`（左/上/右/下白边 77/51/59/41 px）。两框均完整，最终资产与 PDF 裁剪像素差 0 |

**Table 1 排版核对（粗体/下划线）**

- 粗体（`NimbusRomNo9L-Medi`）：FFT 的 23.4、66.4、78.8、69.4、38.4、51.0；LoRA 的 44.8；ESFT-Token 的 66.0；ESFT-Gate 的 43.3、78.6、49.1。
- 下划线（细横线与 bbox 相交）：Vanilla 的 42.1、44.6；FFT 的 42.1、47.0；ESFT-Token 的 36.2；ESFT-Gate 的 23.2、65.8、50.2。
- 读者版 Table 1 用 `**…**` 复现粗体、用 `*…*`（斜体）代替原文下划线并已在表前说明；单元格逐格与渲染页核对（含 `Humaneval` 原拼写与 `Vanilla Model` 行）。复核轮发现初版漏了 FFT 的 Law 47.0 下划线（原文矢量线位于 x=408.94–424.63、y=131.22），已补为 `*47.0*`。

**Table 3 核对（p8，300 dpi + 词坐标）**

列顺序：Non-shared Experts | Shared Experts | Non-expert Parameters | Trainable Parameters | Specialized Ability | General Ability | Average。原文首列是 `ALL`/`Relevant`/`×` 的状态而非 ✓/×，后两列是 ✓/×：

| Non-shared | Shared | Non-expert | Trainable | Specialized | General | Average |
| --- | --- | --- | --- | --- | --- | --- |
| ALL | ✓ | ✓ | 15.7B | **51.0** | 58.8 | 54.9 |
| Relevant | ✓ | × | 1.85B | 49.8 | 60.7 | 55.3 |
| Relevant | × | × | 1.4B | 49.4 | **61.5** | **55.4** |
| × | ✓ | × | **450M** | 47.4 | 61.2 | 54.3 |
| × | ✓ | ✓ | 1.3B | 49.0 | 60.0 | 54.5 |
| Relevant | ✓ | ✓ | 2.7B | **50.8** | 60.3 | **55.6** |
| × | × | × | − | 33.8 | 62.4 | 48.1 |

（上表为核对用；读者版未转写全表，仅在「主要结果」引用 1.4B / 1.85B / 2.7B / 15.7B 与对应数值。✓/× 列层归属用 x 坐标独立确认，避免把首列标签误读为勾选列。）

**正文数字复算**

- 训练时间减少：1 − 19.8/28.5 = 30.53%；1 − 20.9/28.5 = 26.67%，即约 27–31%。
- 训练参数存储减少：1 − 2.57/28.6 = 91.01%；1 − 3.20/28.6 = 88.81%，即约 89–91%；与摘要「up to 90% / up to 30%」的取整相符。
- Table 4 的 Average 变化 −2.8 / −4.4：若以 Table 1 的 49.4 / 50.2 为原值，对应 46.6 / 45.8（读者版只写 Δ，不把复算的绝对值当原文值）。
- Table 8（Appendix H）：Vanilla 平均 40.5；FFT 31.5、LoRA 28.1、ESFT-Token 39.7、ESFT-Gate 39.8；FFT/LoRA 相对 Vanilla 的下降约 9.0 / 12.4，ESFT 约 0.8 / 0.7（与 §H 的「9.0、12.4、less than 1」一致）。
- Table 9/10 的 `+ mix data` 行是**相对同方法无 mix 基线的差值**，不是绝对值；读者版没有引用其具体数值（只写 ESFT 混入无整体增益、ESFT-Gate 下游平均小幅上升）。

**Figure 6 像素定标（2026-12-31 复核轮）**

- 来源：v2 PDF p8 的嵌入位图（PyMuPDF `get_image_info(xrefs=True)` 得 xref 528，4050×1080，bbox `(72.0, 237.75, 523.28, 358.09)` pt）；不是矢量 marker。
- 定标：对嵌入图取暗色像素，三个面板的顶/底框行均为 y=108–110 / 898–900；右轴短刻度行 y=109、267、425、583、741、899 对应 65、64、63、62、61、60（线性，158 px/1 分）。
- 取数：对红色像素（R>150、G<120、B<120、R−G>70、R−B>70）做 9×9 最小值滤波腐蚀掉线宽，取连通域质心；三面板的 marker y 依次为 ESFT-Token `(599.0, 587.8, 529.1, 495.1, 495.0, 640.0)`；ESFT-Gate `(513.0, 472.0, 531.0, 612.0, 640.0)`；LoRA `(796.9, 570.3, 713.1, 670.5, 659.9, 830.2, 819.5)`。由 `value = 60 + (899 − y)/158` 得：LoRA rank=16 y=570.3 → 62.08；ESFT-Token $p=1.0$ y=640.0 → 61.64；ESFT-Gate $p=0.4$ y=640.0 → 61.64（约 ±0.05 分，质心口径；仅用于相对高低判断，不当作论文数值）。其余 marker 或蓝线未做完整表格恢复；note 仅引用这三个粗测值。

**否定性检索 / 口径说明**

- 检索全篇 `corresponding` / `†`：未出现通讯作者标记；只有 `{zw, victorchen}@deepseek.com` 联系邮箱。
- 检索 `66 experts`、`64`、`non-shared`：§2.2/§4.3 写每层 66 个专家，Appendix B 写 `64 non-shared experts out of the 66 experts`；由此推得 2 个共享专家（读者版标注为「推得」）。每 token 8 个活跃专家（§2.2）与路由 top-6（Appendix E 图注）为合并推断。
- 检索 `few-shot`：v2 §4.1.2 末尾有 `All evaluations use few-shot examples.`；v1 无此句（版本差异已记）。
- 检索 `Figure 6`：§5.2 首句写 `The results in Figure 6 demonstrates ... training time and storage space requirements`，但 Figure 6 实际是 Math 任务上训练参数预算—性能三面板曲线；训练时间/存储柱线图是 Figure 5（p7）。读者版在效率处标 `Fig. 5`，不沿原文的 Figure 6 引用（见「原文自身的表述张力」）。
- 初版未做任何图中的像素测量，读者版没有「图中读数」；图 6 的峰值（p=0.5 / 0.3 / 0.1）与饱和点（p=0.2 / 0.1）直接取自 §6.2 文字，不是目测曲线。2026-12-31 复核轮对 Figure 6 的右轴红点 marker 做了像素定标（见下），note 的边界与局限写入约 62.1 与 61.6 的粗测值，标记为像素粗测。

## 复核记录

**2026-12-31 首轮（对照 v2 PDF 渲染页、v1 文本 diff、容器内 PyMuPDF 检查）**

已确认的事实与修正：

1. **Table 3 的列语义**：初看整页时容易把首列的 `ALL`/`Relevant` 当作「Non-shared Experts 已勾选」；`get_text('words')` 的 x 坐标显示 ✓/× 在 Shared（177.9）与 Non-expert（235.6）列，首列只有 `ALL`/`Relevant`/`×` 文字。已按坐标解释重写全部 Table 3 引用（1.4B/1.85B/2.7B/15.7B 与对应数值见上表）。Table 3 的粗体为 51.0、61.5、55.4、450M、50.8、55.6（`Medi` 字体）。
2. **§5.2 的图引用错位**：原文说 `Figure 6` 展示训练时间/存储，实际对应 Figure 5；读者版引用 Fig. 5，不把 Figure 6 当效率柱线图。
3. **Eq. (7) 的 K**：Eq. (5) 写 `K-K_s`，Eq. (7) 的说明写 `K is the number of experts selected per token`，并在分母使用 `K`；原文未说明这里的 K 是否含共享专家。若按 V2-Lite 每 token 8 个激活专家（6 路由 + 2 共享）理解，路由选择指示之和为 6 而非 8；若 K 指路由选中数则为 6。读者版保留公式并明确此歧义。
4. **v1/v2 版本差异**：v2 新增摘要代码链接、few-shot 句、删除 v1 脚注 6 的发布计划、改写 §6.4 粗粒度实验说明与 Table 8 标题等；数字表未见变化。初稿曾把 v1 脚注内容当作现状，已从读者版移除（读者版只写「v2 删去 v1 脚注声明」）。
5. **few-shot 与 GPT-4 版本**：v2 §4.1.2 补了 few-shot；GPT-4 具体版本 `gpt-4-1106-preview` 在 p5 脚注 4；已写入读者版评测设置。
6. **Table 2 的 ± 聚合**：原文表注为 `averaged across all training experiments, followed by the standard deviation across tasks`；读者版照引数值并注明表注措辞略含混，不将其改写为确定的三次重复。
7. **Table 4 的方向**：`∆ of rand` 多为负，但正项不只 MBPP（+0.2/+1.6），还有 ESFT-Token 的 Law（+1.3）与 ESFT-Gate 的 Summary（+0.3）；Humaneval 为负（−2.5/−4.3）。作者 caption 写 replacing relevant with random harms performance；读者版只写 Δ 与方向，不把负号解释成随机优于原版。（2026-12-31 复核轮补全）
8. **附录 H 的下降值**：Table 8 复算 FFT 31.5 vs 40.5 = −9.0、LoRA 28.1 vs 40.5 = −12.4、ESFT-Token 39.7 = −0.8、ESFT-Gate 39.8 = −0.7；与 §H 文字吻合。
9. **代码仓库**：v1 摘要无代码句、v1 脚注称计划发布；v2 摘要已有 `https://github.com/deepseek-ai/ESFT`，同时删去计划脚注。GitHub API 2026-12-31 查得仓库存在、MIT、created 2024-07-04、pushed 2025-05-22、default branch `main`；注意 `updated_at` 不代表默认分支代码更新时间，未查 HEAD commit 与文件内容。
10. **图 1/图 6 裁剪**：图 1 一次裁剪即含完整图例与三面板；图 6 首次因左边界 70 pt 截掉 `Specialized Ability` y 轴标题，改用 55 pt 后完整（见核对凭据）。两图均回看成品、确认无黑边/无 caption 混入。

**未核/未做**

- 未复现训练、评测或生成；未运行 `deepseek-ai/ESFT` 任何代码；未核对仓库实现与论文细节（如阈值选择、LoRA 配置）是否一致。
- 未取得官方整文件 sha256；只做了官方 `Content-Length` + 三段 HTTP 206 逐字节比对。
- 未做 Fig. 2–5、7–9 的像素测量或曲线读数；Fig. 5 的 LoRA 存储未读图；Fig. 7 的分组曲线未读数（只按正文/图注趋势）。
- 未做 Table 5/6/7/8/9/10/11 的逐格字体加粗转写（Table 8 标题与数值在渲染页复核；Table 9/10 的差值符号在 120 dpi 渲染页复核）。


**2026-12-31 复核轮（check-paper-note；基准 v2 sha256 `8a8ba80ad9495e559fcf92137141a1a5fda0773429ac528669dc15f9aa52f7a7`；note 快照 `0e957da2681648957668b14b30e4fd49efda835f46603d09bbfeaeed3075928a` → 修复后 `d1d3403c15c0b0a756f03213867f3800b2a7045380dd522aa03fb04f8dd24d32`）**

- **重新取原文并复核**：v2/v1 重新从 alphaXiv 镜像下载到 `~/tmp/esft_check/`（v2 7,146,205 B、v1 7,145,612 B，sha256 与首轮一致）；abs 页再次核 v1/v2 日期、6 位作者、Subjects、license、代码链接；HTML 重新取到完整 336,328 B，仅用其 `<math alttext>` 交叉核对 Eq. (1)–(8)（与 PDF 渲染页一致）。主 agent 重渲染 p2–p10、p13–p18 与页面文本核对；独立子代理（无上下文）按 A–I 清单出具报告，主 agent 对其每条问题回渲染页/原文复验后采纳；其提出的「初版 crop (70,230,527,365) 截掉左侧 y 轴标签」经主 agent 复测不成立（该 clip 内容 bbox 左白边 24 px，标签完整），已在裁剪凭据按实际复测改写。
- **修改摘要（note.md）**：
  1. Table 1：补 FFT 的 Law `47.0` 的斜体（对应原文下划线，矢量线 x=408.94–424.63、y=131.22）；其余数值/粗体/斜体逐格复核。
  2. 任务数口径：核心结论、评测设置、主结果标题、边界与局限中的「8 个下游任务」统一改为「6 个下游任务（Table 1 为 8 个下游评测项）」（原文 §4.1 列 2 个增强任务 + 4 个适配任务，Appendix C 写 `for each of the six tasks`）。
  3. Fig. 5 描述从「只画折线」改为「蓝色柱为训练时间、绿色折线为存储，均未标数值」；不改变 §5.2 引用的数字。
  4. 把「零推理开销 / 不增加任何推理时延」改为「不新增参数、推理路由与计算路径不变（原文未测推理时延，零推理开销为本笔记推断）」；将优化器状态、前向/反向耗时拆分、一次选择前向等实现细节标为推断，不再把 §5.2 当因果机制来源。
  5. 前置知识整节标「本笔记补充（前置）」；把「中间维缩为 1/m、总参数量不变」明确归到 DeepSeekMoE 原文（本文 §3.1 只写 `segmented into m ones` 与计算量不变）；关系段改为本文 Eq. (4)–(5) 复述、对应 DeepSeekMoE 原文 Eq. (9)–(11)；不再把 DeepSeek-V2 写成 Eq. (1)–(5) 的来源。
  6. 符号表补 $j$ 在 Eq. (2)/(5) TopK 中的专家哑元角色、$N$ 在 Eq. (4)–(5) 的解释与在 $D$ 中复用为样本数、$D_s$ 原文也写作 $i$、$g_{i,t}$ 在 Eq. (5) 取 top-$(K-K_s)$。
  7. Table 2 改为「除 Vanilla 行外」的均值±标准差，并注明 ± 聚合口径含混、不能当作运行方差；正文补 Appendix H（Table 8）：Vanilla 均值 40.5，FFT 31.5、LoRA 28.1、ESFT-Token 39.7、ESFT-Gate 39.8。
  8. Table 4 补全方向：Humaneval −2.5/−4.3；正项为 MBPP +0.2/+1.6、ESFT-Token Law +1.3、ESFT-Gate Summary +0.3；其余为负。
  9. Table 3 更正：Table 1 的 ESFT-Token 下游 Average 49.4 对应 Table 3 1.4B 行的 Specialized Ability（该行 Average 55.4）；「通用最好」限定为训练配置（非训练 ××× 行 62.4）；策略 1 对应 2.7B 行（共享专家 + 非专家参数 + 相关非共享专家）。
  10. Fig. 4 段落由「远少于 20%」改为「多数任务/层 5–15%（§6.1 跨层平均 2–15 个/66）」；Appendix F 措辞改为「没有整体增益（仅 ESFT-Gate 下游平均小幅上升，通用均值下降）」。
  11. 增加 Figure 6 的原文张力：用嵌入图 xref 528（4050×1080）做像素测量，右轴刻度行 y=109/267/425/583/741/899 对应 65/64/63/62/61/60（158 px/分）；红点 marker 质心 y 得 LoRA rank=16 约 62.08、ESFT-Token p=1.0 约 61.64、ESFT-Gate p=0.4 约 61.64；原文 §6.2「outperform LoRA at any point」与逐点绝对高低不完全一致（原文未说明比较口径）。note 边界与局限与 §6.2 结果段已加限定；审计同时记录该张力。
  12. 来源信息加「仓库编号 00243」行；版本行补 v2 摘要代码链接、Table 8 标题与行序说明；代码元数据改以 `pushed_at` 精确表述。
- **同步修正 audit 旧文**：裁剪凭据删去不成立的「70 pt 裁掉左标签」说法并改为实际白边测量；Table 4 方向补全；Appendix F 与 Fig. 4 的 note 引述改为当前文字；Fig. 6/Table 8 的核对范围按实际复测更新。
- **保留的原文自身张力（未修，原文如此）**：§5.2 的 Figure 6/5 错指；Eq. (7) 的 K 与 Eq. (5) 的 K−Ks；Appendix F 的「no increases in either」与 Table 9 Gate 下游 +0.5；Table 2 表注的 std 聚合口径；Eq. (8) 的 exceeds/≥；§6.2「at any point」与 Figure 6 逐点高低；摘要 up to 90%/30% 与均值复算的取整；v1/v2 脚注与代码声明差异。
- **未核/未做**：未运行代码、未复现实验；未做官方整文件 sha256（仅 Content-Length + 三段 HTTP 206 字节比对）；未做 v1/v2 渲染图像素 diff；未核仓库源码内容；Table 5/6/7/11 未逐格字体级加粗转写；Fig. 6 测量为 marker 质心像素粗测（±约 0.1 分），未做完整数据表恢复。

## 原文自身的表述张力

1. **§5.2 的 Figure 编号**：正文 `The results in Figure 6 demonstrates that ESFT exhibits several advantages in terms of training time and storage space requirements`，但 Figure 6 是训练参数预算—性能的折线图；训练时间/存储柱线图是 p7 的 Figure 5。读者版将效率数据归 Figure 5。
2. **Eq. (7) 的 K 与 Eq. (5) 的 K−Ks**：Eq. (5) 对路由专家用 top-(K−Ks)，Eq. (7) 的分母是 K，并说 K 是每 token 选择的专家数；原文没有说明是否含共享专家。V2-Lite 每 token 激活 8 个专家（§2.2，6 路由+2 共享由 66−64 与 top-6 推得）时，两种读法相差 6/8 的因子，会影响 $r_i^l$ 的绝对标度与 Eq. (8) 阈值含义；但主实验的 $p$ 是在同一套代码下取的，不影响报告的性能。
3. **Appendix F 的结论措辞**：正文 §F 说混入对齐数据 `does not result in performance increases in either general or downstream tasks`；Table 9 的 `+ mix data` 差值中，ESFT-Token 下游 −0.6、ESFT-Gate 下游 **+0.5**，Table 10 通用两项 −0.8 / −1.6。严格说下游有一项为 +0.5，不是全为负；读者版写「混入对齐数据对 ESFT 没有整体增益（仅 ESFT-Gate 下游平均小幅上升，通用均值下降）」，保留这一点限定。
4. **Table 2 表注的聚合维度**：caption 写「The performance for a task is averaged across all training experiments, followed by the standard deviation across tasks」；每格是一个通用基准（任务）的均值±标准差，若标准差是「across tasks」则与每格单任务数字不自洽；读者版保留原文的均值±数字，不使用其 std 做显著性判断。
5. **Eq. (8) 的 `exceeds` 与 `≥`**：正文描述写 `cumulative relevance score exceeds the threshold p`，公式写 $\sum_{i\in E_s^l}R_i^l \ge p$；读者版按公式用 `≥`，不影响理解。
6. **摘要的 up to 90% 存储 / up to 30% 训练时间**：按 §5.2 均值复算，存储减少 91.0%（Token）/88.8%（Gate）、时间减少 30.5%/26.7%；「up to」与四舍五入一致，但 2.57 GB 相对 28.6 GB 实际略超过 90%（取整后的宣称），读者版保留「约 89–91% / 27–31%」的复算范围。
7. **§6.1 的「2–15 out of 66」与「75–95% fewer trainable parameters」**：2/66=3.0%、15/66=22.7% 对应少 77.3%–97.0% 的专家；「75–95%」是作者的概括（且可训练参数还含/不含共享与非专家参数的配置差异），不是严格的区间换算；读者版引用「多数任务/层 5–15%、跨层平均 2–15/66」（复核轮已把这一表述补入 note 的阈值段落，现第 79 行），未把 75–95% 当精确推导。
8. **v1 与 v2 的脚注/代码声明**：v1 脚注 6 称 `we plan to release ...`，v1 摘要没有代码链接；v2 摘要补了 `Our code is available` 并删除该脚注。仓库 GitHub 元数据（2024-07-04 创建）显示代码在 v1 与 v2 提交间隔出现；但 `pushed_at` 只作辅助，本轮未核仓库内是否有全部脚本/检查点。
9. **§6.2 的「at any point」与 Figure 6 的逐点高低**：正文写 `Both ESFT-Token and ESFT-Gate outperform LoRA at any point`，但 Figure 6 右轴红点 marker 的像素粗测显示 LoRA rank=16 的通用能力约 62.1，高于 ESFT-Token $p=1.0$ 与 ESFT-Gate $p=0.4$（均约 61.6）。若「at any point」指横轴训练预算点（ESFT 的每层可训练专家数 vs LoRA rank）尚可讨论，但按图中全部点做绝对比较并不成立；原文未说明该句的比较口径，读者版已在边界与局限记录。

## 工程实现与外部资料

- **外部代码仓库**：`https://github.com/deepseek-ai/ESFT`。2026-12-31 GitHub API：存在、MIT License、默认分支 `main`、created 2024-07-04、pushed 2025-05-22。未拉取仓库、未核对 README 与 paper 的训练/评测设置是否一致。「论文摘要称代码可用」是论文陈述，与仓库存在性是两件事；本轮只独立核了后者。
- **实现视角（读者版未展开）**：
  - 选择阶段对每个任务跑一次 32×4096 token 的前向，统计每层每个专家的 $g_i^l$ 或 $r_i^l$；这需要能读取每层 router 输出与专家编号，论文未说明具体 hooks/实现方式。
  - 训练时仍需要完整前向（路由可能经过冻结专家），只对选中专家参数计算/应用梯度与优化器状态；因此训练时间只减少约 27–31%，而可训练参数/checkpoint 的存储减少约 89–91%。论文的「storage space of parameters trained」是否含优化器状态未说明。
  - 推理不增加参数、不改变路由（结构上；原文未测推理时延）；是否可以把微调后的专家作为 delta 单独分发、或与量化/服务框架结合，论文未讨论。
  - `p` 是每层独立的阈值，实际选中专家数由 score 分布决定（Fig. 4 的 ESFT-Token 与 ESFT-Gate 在 2–15 之间变化，中间层通常选得少）；选择前向的校准成本很低但需要目标领域训练数据。
  - 评估用 GPT-4 0–10 打分（`gpt-4-1106-preview`），prompt 模板在 Appendix G（Summary/Law 为中文评分指令，Translation 为英文）；Table 1 对 Intent 用 exact match。
  - 所有实验超参：batch 32、序列 4096、最多 500 steps、每 100 步评测；LoRA rank 8、scaling 2、除 token embedding 与 LM head 外都加；学习率 FFT 3e-5 / LoRA 1e-4 / ESFT 1e-5（搜索空间 `{1e-5, 3e-5, 1e-4, 3e-4}`）；硬件 2 节点 × 8 张 A100 PCIe。
- **与同仓库其他条目的关系**：
  - DeepSeekMoE（README 00238，`notes/papers/2401.06066-v1-deepseekmoe/note.md`）：本文 §3.1 的 Eq. (1)–(5) 沿用其细粒度专家 + 共享专家设定；§6.4 的结论「细粒度是 ESFT 的前提」与 DeepSeekMoE 的「专家越细组合越专门」相呼应。
  - DeepSeek-V2（README 00236，`notes/papers/2405.04434-v5-deepseek-v2/note.md`）：DeepSeek-V2-Lite 骨干来自该家族，本文每层 66 专家/64 非共享/2 共享、每 token 8 活跃（6 路由+2 共享）与 V2-Lite 架构对应。
  - 仓库其他 MoE 笔记（DeepSeek-V3/DeepSeek-V3.2/DeepSeek-Math-V2 等）未与本文做数字横比；不同骨干/设置不可直接比较。

## 迁移索引

- README 第 46 行（`### DeepSeek-AI` 分组）编号 00243：原「笔记地址」列为 `—（待生成笔记）`；本轮改为 `[笔记](./notes/papers/2407.01906-v2-esft/note.md)`，其余列（编号指向 arXiv 官方页、标题、年份、单位）未改。
- 原文在线地址保持 `https://arxiv.org/abs/2407.01906`；arXiv 来源不归档 PDF，`papers/` 未新增文件。
- 笔记目录：`notes/papers/2407.01906-v2-esft/`；`assets/fig1-esft-comparison.png` 来自 v2 p3 裁剪，`assets/fig6-esft-efficiency.png` 来自 v2 p8 裁剪；裁剪框与 DPI 见「核对凭据」。
- 阅读日期：2026-12-31（note.md 来源信息行 `| 阅读日期 | 2026-12-31 |`，供站点 `data-read-date` 解析）。

