# NSA — 复核档案

> 本文件是维护性档案，不参与站点构建；读者版正文见同目录 `note.md`。

## 来源与版本

- **标题**：Native Sparse Attention: Hardware-Aligned and Natively Trainable Sparse Attention。
- **作者**：Jingyang Yuan\*、Huazuo Gao、Damai Dai、Junyu Luo、Liang Zhao、Zhengyan Zhang、Zhenda Xie、Y. X. Wei、Lean Wang、Zhiping Xiao、Yuqing Wang、Chong Ruan、Ming Zhang、Wenfeng Liang、Wangding Zeng（15 人）。`∗` 只标在 Yuan 上，脚注为「Contribution during internship at DeepSeek-AI.」；原文没有 `†` 或 corresponding author 行，只列 `{yuanjy, mzhang_cs}@pku.edu.cn`、`{zengwangding, wenfeng.liang}@deepseek.com` 两个联系邮箱。不要把 `∗` 写成共同一作或核心贡献者。
- **机构**：¹DeepSeek-AI；²Key Laboratory for Multimedia Information Processing, School of Computer Science, Peking University, PKU-Anker LLM Lab（v1 的同一行没有 `School of Computer Science`，v2 补上）；³University of Washington。Yuan 兼署 ¹²，Junyu Luo 与 Ming Zhang 只署 ²，Zhiping Xiao 只署 ³，其余 11 人只署 ¹。
- **来源**：[arXiv:2502.11089v2](https://arxiv.org/abs/2502.11089v2)，2025-02-27；v1 为 2025-02-16。Subjects：cs.CL; cs.AI; cs.LG。
- **页数 / 体积 / sha256（v2）**：25 页 / 1,435,777 B / `2314e53e3c122a839b14724e4a5096a208f0317d02cca21cc6962e52e070c74e`。
- **v1**：24 页 / 1,425,073 B / `d96f7b38fa7480cbb8add18fba1307249175865a6674583ccbd5db14b5a13aa2`。
- **许可**：arXiv 页面标注 `nonexclusive-distrib/1.0`（不是 CC 许可）。
- **版本关系**：逐页/全文文本 diff 显示，v2 相对 v1 的实质变化集中在：① p1 机构名补 `School of Computer Science`；② §1 个别措辞（`also, most methods mainly focus on inference stage, lacking...` → `moreover, most methods lack effective training-time support...`）与引用（补 Gao et al., 2024；Xiao et al. 2024 → 2024a）；③ Eq (7) 的起始下标从 `1 ≤ i` 改为 `0 ≤ i`，Eq (8) 的维度从 `floor((t-l)/d)` 改为 `floor((t-l)/d)+1`；④ Eq (9) 的聚合下标从 `(l'/d)j + m + n` 改为 `(l'/d)j − m − n`，前提从只写 `d | l, d | l'` 改为新增 `l ≤ l'`（方向改动原文未解释，是修正还是笔误待确认）；⑤ §6.1 的辅助损失选块基线描述扩写（补逐 token query、mean-pooling、KL 监督、与 SeerAttention 的关系）；⑥ §7 Related Work 大幅扩写：§7.1 补 MoA/Longformer/DuoAttention，§7.2 补 BUZZ/SepLLM/FastGen/HeadKV 并把 v1 已有的 SnapKV 描述缩短，§7.3 补 MInference/TokenSelect/SeerAttention；⑦ 参考文献增补 Longformer/MoA/DuoAttention/BUZZ/SepLLM/SeerAttention/TokenSelect 等（MInference 参考文献 v1 已有），页数从 24 增至 25。Table 1–4 与实验数字未见变化；图注/图号未见变化，未逐像素比对图形本身。本笔记以 v2 为基准。
- **副本核验**：arXiv 官方 PDF 下载在 413,696 B 处停住（`Content-Length` 为 1,435,777），终止后用 alphaXiv 镜像 `https://pdfs.assets.alphaxiv.org/2502.11089v2.pdf` 取得完整文件；官方 `HEAD` 的 `Content-Length` 与镜像一致，且官方与镜像在 `0–65535`、`700000–765535`、`1370241–1435776` 三段 64 KiB 上逐字节相同（sha256 前缀分别一致）。因此镜像可作为官方 v2 的同一副本阅读；未取得官方整文件 sha256。
- **HTML**：`https://arxiv.org/html/2502.11089v2` 抓取 279,926 B，文件以 `</html>` 结束；`fig2.png` 单独下载为 2038×579 RGB。

## 阅读范围与核对手段

- 全文 25 页；p1–p17 正文与 p22–p25 附录的文本读过，p18–p21 参考文献按需检索；p2、p3、p5、p6、p7、p8、p9、p10、p11、p12、p13、p14、p15、p22 按 170–300 dpi 渲染核对。
- 公式 Eq (1)–(12) 在 p5–p8 渲染页逐条对照；Eq (7) 的集合定义、Eq (8) 的 `+1` 与无缩放、Eq (9) 的索引、Eq (10) 的按头求和、Eq (11)–(12) 的 top-$n$/拼接均按 300 dpi 页面核对。
- Table 1（p10）、Table 2（p11）、Table 3（p13）、Table 4（p14）在渲染页逐格核对；Table 1、Table 2 的数值与正文的相对提升逐一复算。
- Figure 1（p2）、Figure 2（p3）、Figure 4（p10）、Figure 5（p12）、Figure 6（p13）、Figure 7/8（p15）回渲染页核对图注、图例、坐标轴与标注；Figure 3（p9）按正文/图注引用，未单独裁剪。
- 未做曲线像素测量；Figure 6 的 2.1×/3.8×/6.3×/9.0× 与 1.1×/2.0×/3.4×/6.0× 直接读图内标注；Table 4 只用于解码访存量口径，Figure 6 是训练前向/反向 kernel 时延，二者不能互相验证；Figure 4/7 只按趋势与图注引用。
- 未运行代码、未训练模型、未复现评测；未做 v1 与 v2 的渲染页逐图像素差。

**核对凭据**

- 页面渲染：p2/p3/p12/p13/p15 为 170 dpi；p10/p11/p14 为 200 dpi；p6/p7/p8 为 300 dpi。
- Figure 6 裁剪：PDF p13（0-based p12），clip `(140, 180, 452, 363)` pt，400 dpi，输出 1735×1017；裁剪后目检标题、图例、坐标轴、8k/16k/32k/64k 刻度、2.1×/3.8×/6.3×/9.0× 与 1.1×/2.0×/3.4×/6.0× 均在框内，无黑边。
- Figure 2 资产：`https://arxiv.org/html/2502.11089v2/fig2.png`，2038×579，整图复制，未裁剪；与 PDF p3 的整页渲染对照，三分支与三种 mask 的元素一致。
- Table 4 复算：8192/2048=4.0；16384/2560=6.4；32768/3584≈9.14；65536/5632≈11.64；与表中 4×/6.4×/9.1×/11.6× 一致。
- 2560 复算：32k 时压缩项按 `s/d` 计在最后一个 query 为 2048，加上 `n l'=1024` 与 `w=512` 得 3584；对所有 query 位置取平均，压缩项为 `s/(2d)=1024`，加 1024+512 得 2560，与 §4.3 的 LongBench 预算一致。
- 否定性断言：全文检索 `github`/`open-source`/`code is`，除 NIAH 的 GitHub 引用外没有代码仓库入口；因此档案只记录「论文未给代码仓库入口」，不写「不存在」；读者版未展开这一点。
- 未做：官方整文件 sha256；解码 kernel 实测；batch/dtype/GPU 型号（只知 8×A100）；端到端训练吞吐。

## 复核记录

**2026-12-01 首轮（对照 v2 PDF 渲染页、v2 HTML、v1 PDF）**

确认并修正/限定的点：

- **260B vs 270B**：§1 引言写 260B，§4.1 写 270B；Table 1/2 的实验设置按 §4.1 的 270B 记录，并在正文括注两者不一致。
- **Table 1 的 7/9**：逐项核对为 MMLU、MBPP 两项更低，其余 7 项更高；平均 0.456 对 0.443。正文没有把「7/9」写成「全面超过」。
- **Table 2 的三项更低**：MFQA-en 0.503<0.512、GovRpt 0.307<0.324、PassR-zh 0.550<0.560；正文明确列出，不写「全面超过」。
- **Eq (7) 的维度**：v2 的集合定义为 `0 ≤ i ≤ floor((t-l)/d)`，元素数为 `+1`；紧随的 `R^{d_k×floor((t-l)/d)}` 少 1。v1 原本是 `1 ≤ i`，与 `floor` 维度一致；v2 把下标改成 `0`，却只同步改了 Eq (8) 的维度，Eq (7) 后面的维度仍是 `floor`。正文按 v2 的集合定义与 Eq (8) 的 `+1` 理解，并注明这处不一致是 v2 引入的。
- **Eq (8) 的维度**：v1 是 `R^{floor((t-l)/d)}`，v2 改成 `R^{floor((t-l)/d)+1}`；与 v2 Eq (7) 的 `0 ≤ i` 集合一致。
- **Eq (9) 的方向与前提**：v1 p7 是 `(l'/d)j + m + n`，前提只写 `d | l, d | l'`；v2 p7 改为 `(l'/d)j − m − n`，并新增 `l ≤ l'`。正文按 v2 转写；方向改动原文未解释，记为「修正或笔误待确认」。
- **§5.2 的压缩项口径**：v2 p14 §5.2 写 `floor((s-l)/d)`，按此计 8k/16k/32k/64k 为 2046/2558/3582/5630，比 Table 4 的 2048/2560/3584/5632 少 2；Table 4 实际按 `s/d` 计。正文与档案均已注明这处三口径不一致。
- **Eq (8) 的缩放**：原文 `Softmax(q_t^T K̃_t^cmp)` 未写 `1/√d_k`，与 Eq (2) 不同；正文照抄并注明，不自行补。
- **HTML 的 Figure 8**：HTML §6.1 写「As shown in Figure 8, both methods exhibited inferior loss」，但 PDF §6.1 写 Figure 7；Figure 8 是注意力热图，Figure 7 才是 loss 曲线。正文按 PDF 的 Figure 7 记录，并在本档案记录 HTML 的交叉引用错误。
- **11.6× 的性质**：Table 4 的 caption 写「Expected Speedup」，§5.2 却写「achieving up to 11.6× speedup」；正文把它限定为「按访存量估算」，与 Figure 6 的实测 kernel 时延区分。
- **Figure 1 的推理柱**：左图三组柱中，Reasoning 柱约 0.09/0.15，接近 Table 3 的 16k 两值（0.092/0.146），但原文没有说明用的是 8k 还是 16k；正文没有把该柱当作独立测量。
- **LongBench 预算**：原文写 2560「corresponds to the average number of tokens activated in NSA when handling 32k」；正文解释了 2560 是「对所有 query 位置平均」的口径，而最后一个 query 是 3584。没有把 2560 写成 NSA 的固定预算。
- **Table 2 的基线**：原文称这些是 inference-stage 方法，且稀疏基线不支持训练；正文把「原生训练 + 结构」的混淆写进边界，不把 +0.032 全归给结构。
- **Figure 6 的标注**：前向 2.1×/3.8×/6.3×/9.0×、反向 1.1×/2.0×/3.4×/6.0× 与正文的 9.0×/6.0× 一致；图内另有一个 `9.0×` 出现在图例下方（原文排版），不影响读数。
- **Figure 4 的「consistently」**：两条 loss 曲线大部分区间几乎重合，NSA 略低；原文的 `consistently outperforming` 是作者的概括，正文没有把它写成「显著更低」。
- **Figure 7 的三种策略**：原文说 auxiliary-loss-based 与 heuristic parameter-free 两种选择策略的 loss 都更高；正文只按图注/正文引用，没有从曲线读具体差值。

**2026-12-01 复核轮（check-paper-note；note.md 快照 `6f61ea7c…f0c6` → 修复后 `3515e58a…5d60f`）**

- 基准：v2 25 页，sha256 `2314e53e…c74e`（镜像完整文件；官方 `Content-Length` 1,435,777 一致，本轮官方下载停在 442,018 B，前缀与镜像逐字节一致）；v1 24 页用于版本对比。
- 方式：重读 `note.md`/`audit.md`；p5–p8、p10–p15 渲染核对；v1 p7/p16 对照 Eq (9) 与 SnapKV；Table 1–4 复算；Figure 1/2/5/6/7 图注与标注核对；HTML 交叉核 §6.1 图号。
- 修正：
  1. **版本关系**：补 Eq (9) 的 v1 `(l'/d)j + m + n` → v2 `(l'/d)j − m − n` 与新增 `l ≤ l'`；修正 SnapKV 的方向（v1 已有且更详细，v2 反而缩短）；把 MInference 改为 §7 讨论而非新参考文献（v1 参考文献已有）。
  2. **§5.2 口径**：§5.2 的 `floor((s-l)/d)` 加 `n l' + w` 得 2046/2558/3582/5630，比 Table 4 少 2；Eq (7) 的 `+1` 则少 1；三处口径不一致写入正文与「原文自身的表述张力」。
  3. **遗漏补充**：LongBench 只含 10 个保留子集（0.469 非全量平均）、2560 预算含 128 leading + 512 local、Table 1 无稀疏基线的原因、Figure 8 的块状聚集证据、Figure 4 的 loss 曲线、AIME 因小模型 RL 效果有限改用 R1 蒸馏。
  4. **推断标注**：门控“不归一化”、Exact-Top 是 oracle、Full Attention 权重不能直接替换、DSA 只写“同一机构”、实验规模从「作者承认」移到「读者判断」、Eq (9) 的 `n` 与选块数 `n` 同名不同义。
  5. **档案**：删去 Figure 6 与 Table 4 的“交叉验证”（前者是训练 kernel 时延、后者是解码访存量，口径不同）；修正“正文只写代码仓库入口”的不实描述。
- 未修/未核：未复现训练/评测；官方整文件 sha 未取得；未做 Figure 4/7 曲线像素测量；Eq (9) 的方向改动是否有意仍待确认（原文未说明）。

**未核/未做**

- 未取得官方整文件 sha256（只做了 Content-Length + 三段字节比对）。
- 未做 Figure 4/7 的像素测量；未复现 27B 预训练、LongBench、AIME、kernel benchmark。
- 未逐页做 v1/v2 的渲染图像素差；版本关系基于全文文本 diff 与页数/目录变化。
- 未验证论文是否在别处开源了 NSA kernel（正文没有给入口，不能据此断言没有）。

## 原文自身的表述张力

1. **预训练 token 数**：§1 写 260B，§4.1 写 270B；两处都指同一轮 8k 预训练。正文取 §4.1 的 270B 并括注 260B。
2. **压缩块维度**：Eq (7) 的集合有 `floor((t-l)/d)+1` 个元素，紧随的 `R^{d_k×floor((t-l)/d)}` 少 1；Eq (8) 又用 `+1`。这是 v2 引入的：v1 的集合下标从 1 开始，与 `floor` 一致；v2 改为 0 后没有同步维度。不影响算法，但公式与维度不一致。
3. **HTML 与 PDF 的图号**：HTML §6.1 的「both methods exhibited inferior loss」链到 Figure 8，PDF 同一句是 Figure 7；按内容应指 Figure 7（loss 曲线），Figure 8 是注意力热图。
4. **70–80% 时延占比**：原文用「Theoretical estimates indicate」但没有给引用或推导；正文把它标为「没有给引用的工程估计」。
5. **11.6× 的措辞**：Table 4 是「Expected Speedup」，§5.2 与 Figure 1 把它写成 speedup，容易被读成实测解码时延；正文区分了「访存估算」与「kernel 实测」。
6. **LongBench 的同等稀疏度**：基线固定 2560 token/query，NSA 的预算随位置增长（最后一个 query 3584），所谓「same sparsity」是平均值口径；正文已注明。
7. **Figure 1 的 Reasoning 柱**：柱高接近 Table 3 的 16k 值，但原文没有说明取哪一档；正文没有把它当成独立实验。
8. **§5.2 与 Table 4 的压缩项口径**：§5.2 写 `floor((s-l)/d)`，压缩项为 510/1022/2046/4094，加 `n l'=1024` 与 `w=512` 后是 2046/2558/3582/5630，比 Table 4 的 2048/2560/3584/5632 少 2；Eq (7) 的集合是 `floor+1`，压缩项 511/1023/2047/4095，加同样的 1536 后是 2047/2559/3583/5631，比 Table 4 少 1。Table 4 实际隐含 `s/d`（512/1024/2048/4096）。三处口径不一致；不影响 4×/6.4×/9.1×/11.6× 的取整。
9. **Eq (9) 的 v1→v2 方向改动**：v1 用 `+m+n`、前提只写 `d|l, d|l'`；v2 改为 `−m−n` 并新增 `l≤l'`。原文没有说明是有意修正还是笔误，笔记以 v2 为准。

## 工程实现与外部资料

- **Kernel**：Triton 实现；压缩/滑窗复用 FlashAttention-2，选择分支按 GQA 组加载 Q、按 `I_t` 加载共享 KV 块；`B_k | l'`。原文没有给 Triton 版本、CUDA 版本、dtype、batch size、序列 batch、GPU 显存型号（只说 8-GPU A100）。
- **成本**：没有端到端训练吞吐（tokens/s）、没有解码 kernel 实测、没有显存占用、没有 KV cache 字节数；Table 4 只是等价 token 数。
- **代码/模型**：正文没有给代码仓库或模型权重入口；未检索到官方 NSA kernel 仓库。不能把「未检索到」写成「不存在」。
- **与后续工作的关系**：DeepSeek-V3.2 的 DSA 见本仓库 `notes/papers/2512.02556-v1-deepseek-v3.2/note.md`；DSA 用独立 lightning indexer + token 级 top-2048 + KL 监督，和 NSA 的块级、压缩分数选块不同。此处是本笔记补充，不是 NSA 原文内容。
- **作者归属**：第一机构 DeepSeek-AI，与 README 的 `论文单位` 一致；Yuan 的 ∗ 是实习标注，不是通讯作者。

## 迁移索引

- README 编号 00248，原「笔记地址」为 `—（待生成笔记）`；本轮改为 `./notes/papers/2502.11089-v2-nsa/note.md`。
- 原文在线地址保持 `https://arxiv.org/abs/2502.11089`（arXiv 论文不归档 PDF）。
- 本笔记的图 1 来自 arXiv HTML 的 `fig2.png`；图 2 从 v2 PDF p13 裁剪，裁剪框与 DPI 见「核对凭据」。
