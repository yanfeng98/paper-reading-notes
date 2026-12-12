# DeepSeek-V2 阅读与复核档案

## 来源与版本

- 论文：DeepSeek-V2: A Strong, Economical, and Efficient Mixture-of-Experts Language Model。
- 作者：首页署名 DeepSeek-AI，联系邮箱 `research@deepseek.com`；arXiv 元数据共 157 个作者条目（DeepSeek-AI 团队条目 + 156 个个人姓名）。Appendix A 的 Research & Engineering、Data Annotation、Business & Compliance 分别有 107、32、19 个角色条目，共 158 个角色条目、156 个不同姓名；Shengfeng Ye 与 Yanhong Xu 各跨两个角色重复。未标共同一作或通讯作者；明确称 Huazuo Gao 与 Wangding Zeng 对 MLA 有关键创新。
- 官方版本：[arXiv:2405.04434v5](https://arxiv.org/abs/2405.04434v5)，提交历史 v1 为 2024-05-07、v5 为 2024-06-19；分类 `cs.CL; cs.AI`。
- 许可：arXiv abs 页指向 `nonexclusive-distrib/1.0`。论文称模型 checkpoints 开放；模型权重另受 DeepSeek License Agreement 约束，不能把“open-source model”按 OSI 许可理解。
- PDF：52 页，1,586,880 字节，sha256 `f149f9c09aa8b46ce6a740a255a99b7cc2317ac5b065989339919b7e6c329c9b`。
- HTML：726,990 字节，sha256 `fcaa6742195da31af8114fc9ca17f7d975fba893739e021ca30a73a3697fcc4e`。
- 首次获取日期：2026-11-29；独立复核日期：2026-11-30。arXiv 论文只用于阅读核对，不归档 PDF 到本仓库；两轮临时下载、渲染页与截图均在各自交付检查后清理。

### 官方 PDF 完整性

官方 PDF 首次下载在 240 秒超时，只得到 868,352 / 1,586,880 字节；该半截文件未被读取或用于结论。随后从 alphaXiv 镜像取得完整文件，并对官方地址发起 Range 请求 `868352-1586879`，取回剩余 718,528 字节。拼接结果与镜像逐字节相同，长度为 1,586,880，尾部有 `%%EOF`，PyMuPDF 解析为 52 页。最终 sha256 以上表为准，镜像不视为新版本。

### 版本关系（2026-11-30 复核）

- arXiv API 按编号与标题检索均只返回 2405.04434v5；entry `<updated>` 为 2024-06-19，abs 提交历史只有 v1–v5，没有更新公开版。
- 模型仓库的技术报告为 52 页、1,293,409 字节，sha256 `aedf0bf55b21049cd0f3a4a8b1807814ed4f5f418b75b4a4a06aa2006a494e63`，Git blob `8b5756c1b395e9e270b97d6e7c131112264c60cd`。逐页规范化文本与官方 PDF 完全一致，唯一差异是官方 p.1 的 arXiv v5 水印；`42.5%`、`93.3%`、`5.76`、checkpoint 链接等关键句出现次数也一致。它是同内容的重编译副本，不改变笔记基准。

### 收录决定

- 根 `README.md`、本地 `papers/`、上游 `yanfeng98/paper-is-all-you-need` 均无 2405.04434 / DeepSeek-V2 条目或归档文件。
- 分配前实际检查：本地 README 最大编号 00235，本地 `papers/` 文件名最大编号 00214，两侧合并扫描最大 00235；上游 tree 与上游 README 的归档编号最大均为 00191，且无 DeepSeek-V2 匹配。
- 用户明确同意收录到现有 `### DeepSeek-AI` 分组，使用 00236。复核时 README 共 235 个唯一编号，00236 只出现一次；arXiv 来源只链官方 abs 页，不归档 PDF。

## 阅读范围与核对手段

### 实际阅读

- 通读 §1–§5：文件页 pp.4–21；目录 pp.2–3 用于定位。
- Appendix A：pp.27–28，用于作者角色与 MLA 贡献说明。
- Appendix B：pp.29–30，核对 V2-Lite 与 V2 的配置差异。
- Appendix C：p.31，核对 MLA 完整公式与缓存项。
- Appendix D：pp.31–32，核对 MHA/GQA/MQA 与 MLA/MHA 消融。
- Appendix E–F：pp.32–34，核对去偏讨论、SC-Math6 与代码评测说明；Figure 5 本体在 p.34。
- Appendix G：列出 Table 12–37 的全部题注，并抽查 AGIEval、ARC、BBH、GSM8K、HellaSwag、HumanEval、MATH、MBPP、MMLU、WinoGrande、CRUXEval 等模板；未逐字阅读全部 few-shot 示例，也未把示例文本写入笔记。
- 参考文献 pp.21–26 只用于出处检索，未逐条精读。

### 已渲染并核对

- 公式：PDF pp.6–11、17、31；笔记中的 13 个公式块逐块对照变量、上下标、系数、mask/条件项与 clip 项。
- 表格：Table 1（p.9）、Table 2（p.15）、Table 3/4（p.19）、Table 5（p.20）、Table 7（p.30）、Table 8/9（p.32）回 PDF 渲染页；Table 2 的 28 个 benchmark 行逐格核对。
- 插图：Figure 1（p.1）、Figure 2（p.5）、Figure 3（p.7）、Figure 4（p.13）、Figure 5（p.34）与 HTML 资产/PDF 渲染页做视觉对照。
- 未做曲线/柱高的像素测量；正文没有把图中读数当作精确论文数字。效率百分比与模型分数均取正文或表格。

### 复现边界

未运行模型、训练、推理或评测代码；未复现实验。当前仓库与网页只核到文档、许可与发布结构层面，不声称验证实验可复现性。

## 复核记录

### 2026-11-30 独立复核

- 基准：重新从官方地址分段获取 v5 PDF，并重新获取 HTML；两者 sha256 与首次阅读一致。审计快照为 note md5 `0dee32f063b37089fc59d3d1e3cb2bfd`、audit md5 `155f106541ea8197901a9ae6a969f0f1`；独立子 agent 在快照上只读审计，主 agent 未在审计期间改文件。
- 已修复：Table 2 的 26→28 行计数；Eq (19)/(20) 的 `u_t` 数据流与 Figure 2 的注意力残差/pre-FFN RMSNorm；共享专家无权重的求和；专家平衡损失均匀值 `f_i=1, P_i=1/160`；Table 8/9 训练预算；LiveCodeBench 日期区间与 Figure 5 的 Pass@1 标注；Base NIAH 阶段；YaRN/GRPO 同名符号消歧；Top-K 范围；RMSNorm/FFN 前置说明；符号表缺项；Figure 5 页码；作者角色统计；编号扫描口径。
- 同步修正：Table 2 组标签转“领域”列的说明、BPB 方向、CHID 缺测原因、内部框架共同设置、服务长度分布、SFT 未混入预训练、历史文本模态表述与两处中文引号。
- 独立审计误报复核：Eq (37)–(47) 的范围表述保留，因为 p.31 的 Eq (41)/(42)/(45) 确实重写了 Eq (9)–(11) 的 KV 降/升投影；LiveCodeBench 的 prompt-level loose accuracy 属于 IFEval，未套给 LiveCodeBench；Appendix A 正确角色计数为 107/32/19，而非子 agent 分项中的 122/17/19。
- 未修项：原文未给 GRPO 的 `G/ε/β`、奖励系数与 RM 结构，也未给统一温度、解码方式、输出上限和平均次数；无法补成确定值。Appendix G 全部 few-shot 示例未逐字重读。

| 检查项 | 结果 |
| --- | --- |
| arXiv 身份与版本 | abs 页 submission history 确认 v5；PDF 水印为 `arXiv:2405.04434v5 19 Jun 2024` |
| 下载完整性 | 官方分段拼合与镜像逐字节一致；长度、EOF、52 页、sha256 均记录 |
| 公式 | Eq (1)–(3)、(7)–(36) 按分组复现；Eq (4)–(6) 明确说明为切头操作；Eq (37)–(47) 明确说明与 Eq (9)–(19) 重复而不抄写 |
| Table 2 | 28 个 benchmark 行全部转写；省略 Architecture、# Activated Params、# Total Params 三个元数据行；未复现粗体/下划线 |
| 关键效率数字 | 42.5%、93.3%、5.76× 均区分训练成本、部署字节 cache 与系统吞吐 |
| 反例 | 保留 Table 9 小模型 C-Eval 51.6→50.9 的下降，以及 RL 后 BBH/C-Eval 的 alignment tax |
| 本地链接与图片 | 两张图片均使用 `![...](...)`，路径位于本篇 `assets/` |
| 文档格式 | `doc_lint.py` 通过；站点构建与真实浏览器渲染结果见最终交付检查 |

## 原文自身的表述张力

### 1. MLA 吸收目标：§2.1.2 与 Appendix C 的简写差异

§2.1.2 写 `W^{UK}` 可吸收进 `W^Q`，但 V2 的 query 实际先经 `W^{DQ}` 压缩、再由 `W^{UQ}` 展开。Appendix C 明确写吸收进 `W^{UQ}`。笔记按 Appendix C 的压缩 query 路径解释，并写出 `(W^{UQ})^\top W^{UK}`；不把简写当作另一套架构。

### 2. “MLA shows better performance”不是无例外

Appendix D.2 正文概括 MLA 优于 MHA，但 Table 9 的小模型 C-Eval 为 MHA 51.6、MLA 50.9。笔记保留这一反例，并把结论限定为“小规模四项中三项提升；大规模四项均提升”。

### 3. 93.3% 与 98.24% 不是同一口径

- 93.3% 来自摘要/§3.2.3：实际部署 V2 相对 DeepSeek 67B 的 KV cache 字节减少，MLA 之外还把 cache 平均量化为 6 bit；FP8 用于权重，不应算作 cache 元素压缩。
- 98.24% 是本笔记按 V2 最终配置复算：同 128 头 MHA 与 MLA 的 cache **元素数**比较，未计存储精度，也未跨 DeepSeek 67B 的层/头配置。
两者不矛盾，但不能互换或把后者写成论文摘要数字。

### 4. online RL 优于 offline RL 的证据强度

§4.4 只有定性陈述，没有 online/offline 对照表、样本量、预算或重复次数。笔记标为有限证据，不扩写为已充分证明的普遍结论。

### 5. “最强开源 MoE”是 2024 年时点与作者评测口径

Table 2 使用作者内部框架，所有模型共享评测设置，但未给重复次数、方差/置信区间和统一输出上限；DeepSeek 67B Chat 还直接引用前次发布结果。笔记使用时点表述，不把 2024 的排名当成当前排名。

### 6. Appendix G 的 OpenBookQA 示例不等于主结果

Table 31 给出 OpenBookQA prompt 示例，但 §3.2.1 的 benchmark 清单与 Table 2/3 没有 OpenBookQA 结果。笔记不声称论文报告了该基准分数。

### 7. “开放”需要区分代码、权重与论文许可

模型仓库 README 称 code repository 为 MIT、模型使用 Model License；顶层实际只有 README、两份许可、论文 PDF 与 figures，没有训练代码。arXiv 论文本身是 nonexclusive-distrib。三者不能混为“全部 MIT 开源”。

## 核对凭据

### 公式定位

| 公式 | 文件页 | 笔记处理 |
| --- | --- | --- |
| Eq (1)–(8) | 6–7 | 复现 Eq (1)–(3)、(7)–(8)；Eq (4)–(6) 文字说明 |
| Eq (9)–(19) | 7–8 | 全部复现，核对 `d_h+d_h^R`、共享 `k^R`、value 仅内容通道 |
| Eq (20)–(22) | 9 | 全部复现，核对 Top-K 后不重新归一化 |
| Eq (23)–(31) | 10–11 | 全部复现，核对 `N_r/(K_rT)`、`D/(MT)` 与三个 `P` 的差异 |
| Eq (32)–(36) | 17 | 全部复现，核对序列概率比、clip、k3 KL、组标准差与两阶段奖励 |
| Eq (37)–(47) | 31 | 展开 Eq (9)–(19)；Eq (41)/(42)/(45) 重写 KV 降/升投影，蓝框确认只缓存 `c^{KV}` 与 `k^R` |

### 数值复算

- MLA 每层 cache：`512 + 64 = 576`；MHA 每层：`2 × 128 × 128 = 32768`。
- 60 层：MLA `34,560`；MHA `1,966,080`；比值 `0.017578125`，即约 1.76%，减少约 98.24%。
- 若仅按平均 6 bit 做算术推导，MLA 为 `34560 × 6 / 8 = 25920` 字节/token；这不是论文报告的实际服务测量，未写进读者版。
- 训练成本：`(300.6 - 172.8) / 300.6 = 42.508%`，与正文 42.5% 一致。
- Figure 1(b) 的 “576% of maximum throughput” 与 “5.76 times” 等价：V2 吞吐是 DeepSeek 67B 最大吞吐的 5.76 倍。
- Chat (SFT)→Chat (RL)：HumanEval +4.3 pp、LiveCodeBench +3.8 pp、GSM8K +1.4 pp、MATH +1.2 pp；均为本笔记按 Table 3 原始分数复算。
- Table 9：小模型 cache 比 `15.6 / 110.6 ≈ 14.1%`；大模型 `34.6 / 860.2 ≈ 4.02%`，与正文 14%/4% 一致。
- 专家级平衡：softmax 使 `sum_i P_i = 1`；理想均匀时 `f_i=1`、`P_i=1/160`，故 `L_ExpBal=α1=0.003`，不是 `P_i=1` 或零损失。

### 2026-11-30 复核凭据

- 官方 PDF 分段重取：`0–399999`、`400000–799999`、`800000–1199999`、`1200000–1586879`；第三段首次超时得到 317,609 字节，续取 `1117609–1199999` 的 82,391 字节。四段合计 1,586,880 字节，与 alphaXiv 副本逐字节一致，sha256 不变。
- 主 agent 以 300 dpi 复核 p.5/p.10/p.31/p.33/p.34；独立子 agent 以 300 dpi 渲染 pp.1–21、27–34、52，重点公式页 6–11/17/31、表格页 9/15/19/20/30/32、作者页 27–28。
- Table 2 按 HTML 行组展开后再与笔记 Markdown 机器比对：14 English + 4 Code + 3 Math + 7 Chinese = 28 行，28 行零不一致；独立审计另用 PDF `find_tables()` 交叉核对 140 个模型格与 28 个 shots 格。
- 否定性检索词：`temperature`、`max_new_tokens`、`maximum output`、`output limit`、`repeat`、`variance`、`confidence interval`、`greedy`、`sampling`、`runs`、`top-p`、`seed`。`temperature` 的 3 次命中均为 Appendix G 例题文本，其余词未命中评测协议说明；因此保留“未说明”而不写“未做”。
- 作者角色计数直接解析 Appendix A 的 `<br>` 姓名列表：107 + 32 + 19 = 158 个角色条目，156 个不同姓名；重复项为 Shengfeng Ye 与 Yanhong Xu。

### 插图资产

| 读者版图片 | 资产 URL | 处理 | 最终尺寸 | sha256 |
| --- | --- | --- | --- | --- |
| Figure 1 | `https://arxiv.org/html/2405.04434v5/mmlu.svg` 与 `.../efficiency.svg` | ImageMagick 300 dpi 渲染，原图不裁剪，左右拼接（间隔 36 px） | 3186×1350 | `1dff0bd2f51639909e2dbe84e4153a6ecdcd9865e7c7b88b88d491383adad110` |
| Figure 2 | `https://arxiv.org/html/2405.04434v5/deepseekv2.png` | 原图直接复制，不裁剪 | 1687×1357 | `f3eb2b0aacebc9c51b88c8b6f935c15c44c0646ba669342c7195b0b38c8a4ebc` |

Figure 1 的两张 SVG 渲染后保留了坐标轴、刻度、图例、点、曲线与标注；Figure 2 保留全部模块、连线、图例与缓存标记。两者分别与 PDF p.1/p.5 视觉对照。Figure 3/4/5 也做了资产与 PDF 对照，但未放入读者版。

## 工程实现与外部资料

### 论文中的系统设计

- 训练：HAI-LLM、16 路 zero-bubble pipeline、8 路 expert parallel、ZeRO-1；不做 tensor parallelism，部分算子重算以省激活显存。
- 通信：共享专家计算与 expert-parallel all-to-all 重叠；定制 CUDA 通信、路由与跨专家融合线性 kernel；MLA 使用改进版 FlashAttention-2。
- 路由：device-limited routing 约束发送侧，三类辅助损失平衡专家/设备/接收负载，token dropping 在训练时硬截断。
- RL：训练与推理使用不同并行策略的 hybrid engine，vLLM 大 batch 推理，CPU offload/GPU reload 调度。
- 部署：FP8 参数 + 平均 6 bit KV cache；5.76× 吞吐来自 8×H800 单节点与实际 DeepSeek 67B 服务长度分布，不是 MLA 单独加速比。

### 失败模式（读者判断）

- 直接在压缩 K 上应用 RoPE 会破坏投影吸收；
- 只做专家级平衡而不管设备/接收侧，会让 all-to-all 热点抵消稀疏收益；
- 把 21B 激活参数当成显存需求，会忽略 236B 权重与专家存储；
- 将内部基准分数当作独立复现，会把评测框架差异误当成模型差异。

### 模型仓库核验

- 仓库：`https://github.com/deepseek-ai/DeepSeek-V2`。
- 核验日期：2026-11-29；默认分支 `main`，commit `ec98ee3cbffc32104cd55dba8af884b3d772602a`，提交时间 2024-09-25。
- 创建时间 2024-04-22，最后 push 2024-09-25；未归档、未禁用。
- 顶层结构：`LICENSE-CODE`、`LICENSE-MODEL`、`README.md`、`deepseek-v2-tech-report.pdf`、`figures/`；没有训练代码目录。
- `LICENSE-CODE` 为 MIT；`LICENSE-MODEL` 为 DeepSeek License Agreement v1.0（2023-10-23），含 use-based restrictions。README 给出 Hugging Face 权重入口与 SGLang/vLLM 示例。
- 2026-11-30 经 GitHub contents API 按上述 commit 复核文件 blob：README `9f123f95f14983b7a2cb33073b9d5b9e0b945b19`、LICENSE-CODE `d84f527e101b2cdd171e2b14253f84ea4fedabe9`、LICENSE-MODEL `9489e95c444dd3a396ec884bfd8afa719e59160f`；raw 域名当时超时，API 内容成功。
- README 中 BF16 推理“80GB×8 GPU”是当前文档陈述，未运行验证；README 的部分 vLLM 指引仍是 2024 年 PR 写法，不能当作 2026 年当前软件行为。

### 跨条目关系核验

- 读者版称 DeepSeek-V3 已将 gating 改为 sigmoid 并加入偏置路由；复核 [DeepSeek-V3 官方 HTML v2](https://arxiv.org/html/2412.19437v2)，其 DeepSeekMoE 小节明确写 sigmoid affinity、bias term 与 bias-only-for-routing，关系表述成立。
- 上游 README 的 `papers/<5位编号>-...` 链接最大编号为 00191，与上游 tree 一致；无 DeepSeek-V2/2405.04434 条目。

## 迁移索引

- 读者版：`notes/papers/2405.04434-v5-deepseek-v2/note.md`。
- 复核档案：`notes/papers/2405.04434-v5-deepseek-v2/audit.md`。
- 图片：`notes/papers/2405.04434-v5-deepseek-v2/assets/figure1-overview.png`、`figure2-architecture.png`。
- README：00236，归入既有 `### DeepSeek-AI` 分组；不加入主题汇总，不改其他行。
- 原文：不归档 PDF；README 编号格与标题格均指 arXiv 官方页面。
- 其他笔记占位：只读检索未发现“DeepSeek-V2 待生成”。发现 K2、V3、R1、V3.2 笔记仍有其他论文的过期“未生成”占位；按边界未改他篇，交付时另行提示。

## 交付前检查

- 读者版 274 行；`doc_lint.py` 对 note 与 audit 均通过。
- `github_render_check.py`：GitHub 识别 13 个显示公式、65/91 个行内公式；差异来自强调块，退出码通过，无 language-math 残留。
- `python3 site/build.py --out _site`：43 个文档、235 条 README 行、42 条已读；新页面成功生成。
- `check_render.mjs`：`math=13/13`、`mathInline=91/91`、`mathErrors=0`、`images=2`、`brokenImages=0`、`tables=3`、`toc=8`、`literalStars=0`、`renderError` 为空。
- 首页 42 张卡片的 `data-read-date` 均非空；Playwright Chromium 实际加载目标页无 `render-error`。
- 最终 note md5 `9686ded93dda0304ce70b20127dac3d5`；`git diff --check` 通过；未提交 Git。

## 尚待确认

- 已完成独立子 agent 的只读审计并由主 agent 逐条复验；未做人工第二审，不冒充人类审查。
- 未核验 Hugging Face 权重文件完整性、模型许可的当前解释或实际推理行为。
- 未复现训练/评测；无法独立确认内部框架分数与吞吐。
- GRPO 的 `G/ε/β`、奖励系数、RM 结构以及统一温度/解码/输出上限/平均次数原文未给，保留“未说明”。
- Appendix G 的全部 few-shot 文本未逐字纳入阅读范围；只核对协议用途与代表模板。

## 公式渲染修复（2026-12-11）

> 2026-12-11 维护性改动，不改变笔记的任何事实性内容。

站点用 MathJax 渲染 `$…$` 与 ```math 围栏，但行内代码（反引号）不会进入 MathJax。此前部分笔记把数学记号写成行内代码、或用了站点构建缺扩展的 TeX 命令，网页上会显示成等宽代码或红字。本轮统一改为行内公式；伪代码行引用、API/配置名、路径与命令仍保留行内代码。

- `2 × 128 × 128 = 32768` 改为行内公式。

**验证**：改动后用站点自己的 `site/vendor/mathjax/tex-svg.js` 对全仓库 48 篇（7,429 条 display/行内公式）逐条排版，0 失败、0 红字；受影响页面跑 `check_render.mjs`，`mathErrors=0`、公式计数与 `data-expected-*` 一致。
