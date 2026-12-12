# 复核档案：Insights into DeepSeek-V3（arXiv:2505.09343v2）

## 来源与版本

| 项 | 内容 |
| --- | --- |
| 标题 | Insights into DeepSeek-V3: Scaling Challenges and Reflections on Hardware for AI Architectures |
| 作者 | Chenggang Zhao, Chengqi Deng, Chong Ruan, Damai Dai, Huazuo Gao, Jiashi Li, Liyue Zhang, Panpan Huang, Shangyan Zhou, Shirong Ma, Wenfeng Liang, Ying He, Yuqing Wang, Yuxuan Liu, Y.X. Wei |
| 机构 | DeepSeek-AI，北京（15 位作者均署同一机构） |
| 会议 | ISCA '25 Industry Track（2025-06-21–25，东京）；DOI `10.1145/3695053.3731412` |
| arXiv | `2505.09343`；[v1] 2025-05-14，[v2] 2025-12-23；Subjects: cs.DC; cs.AI; cs.AR |
| 许可 | arXiv `nonexclusive-distrib/1.0`；原文 p1 注明 Not for redistribution，另有 ACM 版权说明 |
| 基准版 | v2（15 页）；本笔记按 v2 阅读 |
| 对照版 | v1（14 页），仅用于版本差异核对，不替换基准 |

本地文件（临时目录，不归档）：

| 文件 | 字节 | 页数 | sha256 |
| --- | --- | --- | --- |
| `paper-v1.pdf` | 2,308,445 | 14 | `2c3a833084abe1465f5262678c138a7c430d82cab9d04a20624c564500139f5b` |
| `paper-v2.pdf` | 2,324,702 | 15 | `3e0067880bef3863581f94e43000d73aed1f680a715aedda1da6b2e52e735b81` |

v2 元数据：`creator=arXiv GenPDF (tex2pdf:57610bf)`、`producer=pikepdf 8.15.1`、`creationDate=D:20251224011924+00'00'`。v1 元数据：`creationDate=D:20250902074853+00'00'`（晚于 2025-05 的提交日期，可能是后续重编译，未据此推断版本内容）。

v1 → v2 的差异（按页眉/页脚归一化后做句子级 diff，再用渲染页抽查）：

| 方面 | v1 | v2 |
| --- | --- | --- |
| 页数 | 14 | 15（ACM 版权块与作者块占位变化） |
| 会议状态 | “The definitive version **will appear** …” | “The definitive version **appeared** …” |
| 作者信息 | 首页脚注列通讯作者与邮箱 | 首页作者块列出各作者邮箱，通讯作者脚注保留 |
| §2.3.2 | 只写“Assuming the computation time is equal to the communication time” | 改为“Assuming perfect overlap”；新增“Network latency is not included in this calculation.”；新增小 batch 效率下降的限定 |
| §3.1 | FP22 寄存器无命名说明 | 新增“FP22”命名来源与“Hopper FP8 问题在 2024 年初已被业界观察到”的说明，并新增引用 [77] |
| §4.2 | TP 在推理中“reduce latency and improve TPOT” | 改为“improve TTFT and TPOT” |
| §4.4.2 第 (2) 条 | 只写 offload packet processing 与 memory copy | 新增“类似 TMA 的 load/store 加速，以最小资源饱和带宽” |
| §5.1 | 未写两层网络的成本/延迟优势 | 新增“while retaining the cost and latency advantages of a two-layer network” |
| §5.1.2 | 标题拼写“Anlaysis” | 改为“Analysis” |
| §6.4 | RAR 写作“simple conceptual mechanism”，接收端维护 bitmap | 改为 PSN 与 RAR 两个选项并列，元数据写作 bitmaps or region-based counters |
| 参考文献 | Qwen2.5/Qwen3 编号不同 | [71]/[72] 重排，新增 SageAttention2 [77] |
| 表/图 | Table 1–5 的数值一致；Figure 1–8 的图号一致 | 同左；图未逐像素比对，文本与图注一致 |

关键数字（Table 1–5）在两版中一致；v2 的改动主要是措辞、引用与排版，不改变本文结论。v2 新增的“小 batch 效率下降”限定使 1,200 TPS 的理论性更明确，笔记按 v2 记录。

## 阅读范围与核对手段

- **正文**：v2 p1–p13（§1–§7）；p13–p15 为 References。无附录。
- **表格**：Table 1–5 全部回渲染页逐格核对（300–400 dpi 局部裁剪），不是只读文本层。
- **图**：Figure 1、3、5、6、7、8 回渲染页查看；Figure 1、Figure 3 整图裁出并用于笔记；Figure 2、Figure 4 只按文本层与图注引用，未单独渲染核对。Figure 5/6/7/8 只做趋势与标签核对，未逐点像素测量。
- **文本**：用 PyMuPDF 抽取 v2 全文（95,585 字符）与 v1 全文（93,243 字符）做 diff；正文论述以 PDF 渲染页为准，表格数字以渲染页为准。
- **未做**：没有运行论文代码、没有复现实验、没有核验 DeepGEMM/DeepEP/DualPipe/3FS 仓库状态、没有实测 H800/GB200 硬件、没有做像素颜色测量（Figure 8 用 PDF 矢量柱顶读数核对趋势，笔记只写趋势）。

## 复核记录

- 2026-12-12：初读 v2，建立本笔记；同日下载 v1 做版本差异核对。尚未做第二次独立复核（初读快照；后续见下条）。
- 2026-12-12（独立审计与修复）：基准 v2 sha256 `3e0067880bef3863581f94e43000d73aed1f680a715aedda1da6b2e52e735b81`；审计快照 note sha256 `1a8cfb04ad64cc55ef3bc91c14dce411881bd6f5d42a307f55d30412cfec2c42`，修复后 `510dd1029106649c926b6168509e906bef2bba18e0ef328e6f3a6c5e696473e1`。独立审计按 A–I 逐项查过；已修：
  - **数字/公式**：H 的 7K 口径（原文按 7,000 计，V3 实际 7,168；按 7,168 复算约 123.86 µs），GB200 的 0.82 ms 补上 `×2`（61×2×6.72≈0.82 ms），LogFMT 的 K 上限改为 `2^{n-1}-1`，补 `exp_min`、tile 长度 `m` 与“在原线性空间舍入”的约束。
  - **归属/限定**：PXN、IBGDA、自适应路由三者分开（AR 是 RoCE 侧建议，与 MPFT 无直接关系）；“不是受控实验”收窄为“模型质量层没有受控实验，系统层有 MPFT/MRFT 的 A/B 与微基准”；67 TPS 与 1,200 TPS 的限定分开；生产数据限定为“绝对吞吐/TPOT”，MTP 仍是相对 1.8×；TP 明确为“训练时不做，推理仍可选择性用”；“每一节/每一条”收窄。
  - **完整性**：补 dual micro-batch overlap 与 prefill/decode 分离、Figure 5/6/7 微基准、Table 4 的 bubble/opt、40 GB/s 有效带宽复算、CPU/内存带宽建议、combine 的 FP8/E5M6 测试与 2/3 通信量推算、MPFT⊂MRFT 的 NCCL 复用、§2.4 分层验证流程、TPOT/MFU 定义、Subjects、Not for redistribution 说明。
  - **读图**：Figure 8 改为“TP=2 差距最大”（矢量柱顶读数：TP=8 约 44/57、TP=4 约 82/103、TP=2 约 97/190）。
  - 未采纳独立审计的 E2（把 2× 直接解释为两个 micro-batch）：120.96 µs 已含 dispatch+combine，若再乘 2，14.76 ms 应对应 64 个 token，与 67 TPS 的单 token 口径冲突；note 保留“原文未逐字解释”并标出这一不一致。
  - 修正独立审计 F3 的 Figure 8 读数（99/195/197）：按 y 轴标签定标（0 在 y=185.43 pt、200 在 y=99.60 pt）重读为 44/57、82/103、97/190；TP=8 的相对差距（约 30%）大于 TP=4（约 26%），所以“TP 越小差距越大”不严格，note 已改。
  - 复核后重跑 `doc_lint.py`（无问题）、`site/build.py`（成功）、`check_render.mjs`（公式块 4/4、行内 52/52、图片 2、broken 0）、无头 Chromium（无 `render-error`）。
- 归属核对：摘要、§1.2、§2.3.2、§4.3、§5.1、§6 的具体断言均回原文对应页确认；笔记中“作者承认”与“读者判断”分列。
- 数字核对：Table 1–5 的所有数值均从渲染页抄录；MTP 的 1.8×、FP8 的 <0.25%、LogFMT 的 50%–100% 开销均回原文句子确认。
- 公式核对：`t_comm`、`Step` 两处公式回 §2.3.2 / §3.2 的渲染页逐项核对；原文公式未编号，笔记未虚构 Eq 号。
- 图注核对：Figure 1/3 的图号、图注与内容对应关系回 PDF 渲染页确认。

## 原文自身的表述张力

1. **Table 1 的倍数与两列数值不一致**：70.272 KB、327.680 KB、516.096 KB 对应 4.66×、7.28×。按 516.096/70.272 复算为 7.344×，与表内 7.28× 不符；4.66× 与 327.680/70.272=4.663× 一致。笔记在正文写“原文表内 7.28×，按两列复算 7.34×”，不把 7.28 当成唯一正确值。
2. **50 GB/s 与 40 GB/s 两个口径**：§2.3.2 的 120.96 µs / 67 TPS 用 50 GB/s（CX7 400G 峰值）；§4.3 明确说考虑小消息与延迟后按 40 GB/s 有效带宽。两者不是同一口径，67 TPS 是理想上界；本轮在 note §3 补了 40 GB/s 的复算（约 18.45 ms / 54 TPS，本笔记复算）。
3. **每层 2× 的来源未解释**：原文先算出 dispatch+combine 共 120.96 µs，再写“Total Time Per Layer = 2 × 120.96 = 241.92 µs”。这个 2× 没有逐字说明；若按同段 dual micro-batch 理解为两个 micro-batch，则 14.76 ms 应对应 64 个 token，与 67 TPS 的单 token 口径不一致。独立审计建议直接写成“两个 micro-batch”，本轮未采纳（会与 67 TPS 冲突）；笔记只照录原文数字，并标出这一不一致。
4. **Figure 7 的“接近饱和 400Gbps”与标注值**：400 Gbps = 50 GB/s，但图内标注的 dispatch 58.02 GB/s（32 GPU）、combine 56.96 GB/s（32 GPU）、dispatch 50.58 GB/s（64 GPU）都超过 50 GB/s。原文没有解释“algorithm bandwidth”是否按双向或按其他口径统计；笔记未引用 Figure 7 的具体数值，只把这一口径记为原文的表述张力。
5. **Table 4 的“nearly identical”没有给误差棒**：bubble 2.06 vs 2.03（MPFT 高约 1.5%）、opt 0.29 vs 0.31（MPFT 低约 6.5%）；原文把这归入“normal fluctuations and measurement error”，但没有给重复次数或方差。笔记照录数值，不把“完全一致”写成结论。
6. **§5.1.1 的“over 10k endpoints”与 Table 3 的 16,384**：前者是保守表述，后者是拓扑理论上限，不矛盾；笔记只保留 Table 3 的 16,384。
7. **§2.2.2 的 20 TPS 缺硬件细节**：原文只说“PCs with AI SoC chips”可接近 20 TPS，甚至翻倍，没有给 SoC 型号、内存带宽、量化方式和 batch；只能当量级参考。
8. **§4.1 的 400 GB/s 与 §4.3 的 200 GB/s**：前者是 H800 NVLink 的双向总带宽，后者是单向可用带宽（并给出实测约 160 GB/s）；笔记明确写“400 GB/s（双向，单向约 200 GB/s）”，避免读者误以为矛盾。
9. **“FP8 之前没有开源大模型用于训练”是作者的历史断言**：原文没有给检索范围或反例；note 未写入这一断言，此处仅记录原文表述，未独立核验。
10. **v1/v2 的措辞差异**：v2 把“计算时间等于通信时间”改成“完美重叠”，并新增小 batch 效率下降的限定；引用 v1 的数字或结论时要注意这一限定在 v1 中不存在。

## 核对凭据

**下载与完整性**

```text
curl -sL --max-time 900 https://arxiv.org/pdf/2505.09343v2 -o paper-v2.pdf
curl -sL --max-time 300 https://arxiv.org/pdf/2505.09343v1 -o paper-v1.pdf
```

两次均返回 HTTP 200；v2 实收 2,324,702 B，v1 实收 2,308,445 B；两文件尾部均为 `%%EOF`，页数分别 15 / 14。sha256 见上表。arXiv abs 页于 2026-12-12 抓取，Comments 写明 ISCA '25 Industry Track，提交记录为 `[v1] 2025-05-14`、`[v2] 2025-12-23`；license 链接为 `licenses/nonexclusive-distrib/1.0/`。

**渲染与裁剪**

| 对象 | 页 | 裁剪框（PDF pt） | DPI | 输出 |
| --- | --- | --- | --- | --- |
| Figure 1 | p3 | (45, 70, 567, 417) | 300 | 2176×1447，`assets/fig1-architecture.png` |
| Figure 3 | p8 | (314, 508, 566, 663) | 350 | 1226×754，`assets/fig3-mpft.png` |
| Table 1 | p4 | (50, 80, 300, 205) | 300 | 1042×522 |
| Table 2 | p4 | (314, 80, 562, 205) | 300 | 1034×522 |
| Table 3 | p9 | (314, 260, 562, 400) | 300 | 1034×584 |
| Table 4 | p10 | (314, 234, 562, 410) | 300 | 1034×734 |
| Table 5 | p11 | (50, 80, 297, 165) | 300 | 1030×355 |
| Figure 5 | p10 | (40, 40, 300, 240) | 400 | 1445×1112 |
| Figure 6 | p10 | (40, 240, 300, 440) | 400 | 1445×1112 |
| Figure 7 | p10 | (314, 70, 562, 181) | 400 | 1379×618 |
| Figure 8 | p11 | (314, 80, 562, 252) | 400 | 1379×956 |

Figure 1 的裁剪上界从 70 pt 开始，避开了 p3 页眉（62.2–69.1 pt），下界 417 pt 停在题注（419.1 pt）之前；Figure 3 的 508–663 pt 避开了 p8 上方正文与 664.3 pt 的题注。两图都回看成品：内容完整、无黑边、无截断，图内图例与坐标轴未被切掉。

**Table 1 的复算**

`516.096 / 70.272 = 7.3436…`；`327.680 / 70.272 = 4.6630…`。原文表内分别写 7.28×、4.66×；前者与复算不符，后者一致。笔记正文保留原文 7.28× 并注明复算 7.34×。

**Figure 7 的标签配对**

按 `x` 坐标（GPU 数）从图内标签读取：dispatch = 43.05（16）、58.02（32）、50.58（64）、45.34（128）；combine = 42.47（16）、56.96（32）、48.54（64）、41.6（128）。文本层把 43.05 排在 45.34 之后，不能按阅读顺序配对。本笔记未在正文引用这些数值；记录在此供复核，并与 400 Gbps 的口径并列。未做像素颜色测量，读数来自图内标签。

**Figure 8 的读数边界**

图上没有数据标签、误差棒或样本数；用 PDF 矢量柱顶读数、以 y 轴标签定标（0 在 y=185.43 pt、200 在 y=99.60 pt）：TP=8 时 ECMP 约 44（左）/45（右）GB/s、AR/静态约 57/56；TP=4 时 ECMP 约 82/83、AR/静态约 103；TP=2 时 ECMP 约 97、AR/静态约 190。相对差距 TP=8 约 30%、TP=4 约 26%、TP=2 约 96%，所以“TP 越小差距越大”并不严格成立，笔记写“其中 TP=2 的差距最大”。这些是图中读数，不是原文正文数字。

**否定性检索**

`grep -n "7.28"` 命中 Table 1 与正文各一次；`grep -n "1200\|1,200"` 命中 §2.3.2 的约 1,200 TPS；`grep -n "20 of the SMs"` 命中 §4.4.1；`grep -n "16,384"` 命中 §5.1 与 Table 3。未在原文找到 Figure 7 超过 50 GB/s 的解释，故列入“表述张力”。

## 工程实现与外部资料

- **DeepGEMM / DeepEP / DualPipe / 3FS**：原文称这些是开源工程产物；本次没有访问仓库、没有核验 commit/许可/可运行性。笔记只写“已开源为……”或“工程产物”，不写复现结果。
- **H800 规格**：400 GB/s NVLink（双向）、8×400G IB CX7、BF16 峰值约 990 TFLOPS（Table 4 的 43.73% MFU 与 432 TFLOPS 反推）均按原文；未查 NVIDIA 数据表。
- **KTransformers**：原文称约 1 万美元的消费级 GPU 服务器可跑完整 V3、接近 20 TPS；未核验该数字的硬件配置与量化方式。
- **Blackwell microscaling、ConnectX-8 四平面、UEC/UALink/UB**：均为原文引用的 2025 年路线/产品信息；本次未核验其发布状态。
- **ISCA/ACM**：DOI 与会议信息取自 arXiv abs 页 Comments 与首页版权块；未登录 ACM 核对最终版。
- **图 1/3 的许可**：按 arXiv `nonexclusive-distrib/1.0` 引用，并在图注标明来源；未联系作者取得额外授权。

## 迁移索引

- 本笔记为新建，没有从其他笔记迁移内容。
- 交叉引用：`notes/papers/2412.19437-v2-deepseek-v3/note.md`（V3 技术报告）、`notes/papers/2405.04434-v5-deepseek-v2/note.md`（MLA/DeepSeekMoE）、`notes/papers/deepseek-r1/note.md`（reasoning model 的长输出与 TPOT）。这些引用只用于定位，不构成方法前提。
- README 行：编号 00250，原“笔记地址”为“—（待生成笔记）”，本轮改为本笔记链接。
