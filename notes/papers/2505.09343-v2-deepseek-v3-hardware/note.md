# Insights into DeepSeek-V3: Scaling Challenges and Reflections on Hardware for AI Architectures

## 来源信息

| 项 | 内容 |
| --- | --- |
| 标题 | Insights into DeepSeek-V3: Scaling Challenges and Reflections on Hardware for AI Architectures |
| 作者 | Chenggang Zhao, Chengqi Deng, Chong Ruan, Damai Dai, Huazuo Gao, Jiashi Li, Liyue Zhang, Panpan Huang, Shangyan Zhou, Shirong Ma, Wenfeng Liang, Ying He, Yuqing Wang, Yuxuan Liu, Y.X. Wei（15 人，DeepSeek-AI；Yuqing Wang、Liyue Zhang 为通讯作者；按名字字母序） |
| 机构 | DeepSeek-AI，北京 |
| 来源 | [arXiv:2505.09343v2](https://arxiv.org/abs/2505.09343)（[PDF](https://arxiv.org/pdf/2505.09343v2)）；ISCA '25 Industry Track，[DOI 10.1145/3695053.3731412](https://doi.org/10.1145/3695053.3731412) |
| Subjects | cs.DC; cs.AI; cs.AR |
| 版本 | v2（2025-12-23，15 页）；v1（2025-05-14，14 页）是同一工作的早期版本 |
| 许可 | arXiv 元数据为 `nonexclusive-distrib/1.0`；原文 p1 注明 Not for redistribution（图 1/3 为本笔记从 PDF 裁出，未获额外再分发许可） |
| 阅读日期 | 2026-12-12 |

## 核心结论

一句话：**这是一篇“把模型结构反过来按 H800 的带宽和显存来设计”的经验论文：MLA 压 KV、MoE 压计算、FP8 压位宽、MTP 压 decode 延迟、node-limited routing 压跨节点 all-to-all、MPFT 压集群成本；§3–§6 基本按“硬件瓶颈 → 模型/系统应对 → 还缺什么”收尾。**

- **显存**：MLA 把每 token 的 KV cache 从 GQA 模型的 327–516 KB 降到 70.272 KB（原文 Table 1 标 4.66×/7.28×；按两列复算，LLaMA 一行是 7.34×）。
- **计算**：671B 总参 / 37B 激活的 MoE，训练计算量约 250 GFLOPS/token，低于 72B dense 的 394 和 405B dense 的 2,448（Table 2，序列长 4,096）。
- **推理**：在 CX7 400G IB、每设备 32 token 的理想 EP 下，61 层 decode 的通信上限约 14.76 ms/token（67 TPS）；换成 900 GB/s 的 GB200 NVL72 可降到 0.82 ms（约 1,200 TPS），但原文明确说这是忽略小 batch 效率下降的上界。MTP 在真实业务中把 TPS 提高 1.8×。
- **网络**：8 平面两层 fat-tree（MPFT）用 FT2 的每端点成本（4.39k 美元 vs FT3 7.5k）把理论上限推到 16,384 个端点；2,048 卡上训练吞吐与单平面 MRFT 基本一致（272.80 vs 272.52 B tokens/day，MFU 43.73% vs 43.68%）。
- **定位**：不是 V3 技术报告的替代，而是它的“硬件视角”姊妹篇；后半篇是对未来硬件的建议清单（低精度累加、scale-up/out 收敛、低延迟网络、内存语义通信等）。

## 问题

V3 技术报告回答“模型怎么做”，这篇回答“为什么这样做对 H800 划算”。问题可以拆成四层：

1. **显存墙**：LLM 的显存需求每年涨超过 1000%，HBM 容量每年只涨不到 50%。decode 每步只算当前 token 的 K/V，GEMM 退化成 GEMV，算术强度低，瓶颈从算力转到显存带宽和容量；KV cache 还随上下文线性增长。
2. **计算墙**：dense 模型每 token 要让全部参数参与，405B dense 的训练成本是 2,448 GFLOPS/token；MoE 想用“总参大、激活小”把成本压下来，但专家分散到多卡后又引入 all-to-all。
3. **互联墙**：H800 的 NVLink 被监管削到 400 GB/s（双向），节点内/节点间带宽约 4:1；跨节点的 dispatch/combine 必须走 IB，带宽和延迟都成为 decode 的上限。训练时还要用 SM 参与网络收发，直接抢计算资源。
4. **集群墙**：三层 fat-tree 能扩到 65,536 端点，但交换机和链路成本高；两层 fat-tree 便宜，却受 64 端口交换机限制。论文要在“成本、层数、故障隔离、延迟”之间找折中。

前提也很明确：**2,048 张 H800、单集群、作者自己的生产栈**；不是 H100/B200 的受控对比，也不是跨厂商复现。

## 核心想法

### 三条设计主线

- **低精度驱动**：既然 HBM 容量和带宽都不够，就把“每个数占多少字节”当成一等公民。FP8 把权重/激活减半；MLA 把 KV 从 per-head 向量压成 latent；LogFMT 则尝试把 combine 的激活压到 8–10 bit。
- **互联驱动**：模型结构要跟着“哪一级带宽更贵”走。H800 节点内 NVLink 比节点间 IB 快约 4 倍，所以 V3 训练时不做 TP（推理仍可选择性用 TP 改善 TTFT/TPOT）、用 DualPipe 做 PP、用 node-limited routing 把每个 token 的目标节点数压到不超过 4，让 IB 流量从 $8\,t$ 降到 $M\,t$。
- **网络驱动**：集群拓扑不是背景板。MPFT 把 8 个 GPU–NIC 对分到 8 个平面，用两层 fat-tree 换三层；PXN 负责跨平面转发，IBGDA 降低控制面延迟；自适应路由则是 RoCE 侧的另一条线。

### 一个走通的例子：decode 的通信账

假设每设备放一个专家、一次处理 32 个 token，每个 token 的 hidden 约 7K 维，dispatch 用 FP8（1 B）、combine 用 BF16（2 B），每个 token 发往 8 个路由专家 + 1 个共享专家（9 份）。在 50 GB/s 的 CX7 400G IB 上：

```math
t_{\mathrm{comm}}=\frac{(1+2)\times 32\times 9\times 7\mathrm{K}}{50\ \mathrm{GB/s}}=120.96\ \mu\mathrm{s}
```

原文按每层 $2\times120.96=241.92\ \mu\mathrm{s}$ 计，61 层就是 14.76 ms，约 67 TPS。这个账说明：**decode 的速度上限由互联带宽决定，而不是由 GPU 算力决定**；也解释了为什么论文后面反复主张“把 scale-up 域做大”。

### 与已有做法的结构差异

| 环节 | 常见做法 | 本文做法 |
| --- | --- | --- |
| KV cache | GQA/MQA 让多个头共享 K/V | MLA 把所有头压成一个 latent + 一份 RoPE key |
| 计算 | dense 模型全部参数参与 | 671B 总参、37B 激活的 MoE |
| decode | 每步一个 token | MTP 模块 self-draft，再并行验证 |
| 精度 | BF16，或 per-tensor FP8 | 激活 1×128、权重 128×128 的 FP8；尝试 LogFMT |
| 专家路由 | 全局 Top-K | node-limited：每 token 最多去 4 个节点 |
| 集群网络 | 三层 fat-tree | 8 平面两层 fat-tree（MPFT） |

### 代价与边界

这些设计不是免费的：MLA 需要训练时联合学习投影矩阵；MoE 引入 all-to-all 和负载不均；FP8 受 Hopper 累加精度限制；node-limited routing 牺牲了路由自由度；MPFT 的跨平面流量要绕节点内 NVLink。FP8、LogFMT、node-limited routing、MPFT 都给了局限；MLA/MoE 的代价本文未展开。

## 方法

### 符号表

| 符号 | 含义 | 取值 / 维度 |
| --- | --- | --- |
| $b_{\mathrm{disp}},b_{\mathrm{comb}}$ | dispatch / combine 每个元素的字节数 | 1（FP8）/ 2（BF16） |
| $T_{\mathrm{dev}}$ | 每设备一次处理的 token 数 | 32 |
| $E$ | 每 token 发送的专家份数 | 9 = 8 路由 + 1 共享 |
| $H$ | 每 token 的 hidden 维度 | 原文按 7K（7,000）计；V3 实际为 7,168 |
| $B$ | 单 NIC 带宽 | 50 GB/s（CX7 400G）；有效 40 GB/s |
| $L$ | Transformer 层数 | 61 |
| $t_{\mathrm{comm}}$ | 一次 EP 两段 all-to-all 的时间 | µs |
| $M$ | 一个 token 的目标专家所在节点数 | 不超过 4 |
| $t$ | 一个 token 经 IB 发送一次的时间 | — |
| $n$ | LogFMT 位宽（含符号位） | 8 / 10 |
| $x_i$ | 1×128 tile 内的元素 | — |
| $m$ | 每个 1×128 tile 的元素数 | 128 |
| $\min,\max$ | tile 内 $\log\vert x_i\vert$ 的最小 / 最大值 | — |
| $S$ | 符号位 | 0 / 1 |
| $\exp_{\min}$ | $\min$ 对应的 log 值（$\log\min\vert x_i\vert$） | — |
| $\mathrm{Step}$ | log 空间的量化步长 | $(\max-\min)/(2^{n-1}-2)$ |
| $K$ | 量化码（整数） | $1,\dots,2^{n-1}-1$（最大码） |

### 前置知识：读懂本节所需的背景

1. **KV cache 与算术强度**（本笔记补充（前置））。自回归 decode 每生成一个 token，只计算当前 token 的 query 与 K/V，再与历史 K/V 做注意力；历史 K/V 缓存下来避免重算。于是每步的计算从矩阵乘（GEMM）退化成矩阵向量乘（GEMV），每读一个字节只做很少的浮点运算，性能由显存带宽决定，而不是由 TFLOPS 决定。
2. **MLA、GQA、MQA 的区别**（MLA 出自 DeepSeek-V2；本笔记补充（前置））。MHA 每个头都缓存独立的 K/V；GQA/MQA 让多个头共享 K/V，靠减少 KV 头数省 cache；MLA 则把所有头的 K/V 压成一个低秩 latent，推理时只缓存 latent 与一份解耦 RoPE key。前者是“少存几份”，后者是“存一个压缩表示”。
3. **MoE 与 EP**（本笔记补充（前置））。MoE 把 FFN 换成多个专家，每个 token 只激活其中几个；EP（Expert Parallelism）把不同专家放到不同设备上，token 先 all-to-all dispatch 到目标设备，算完再 all-to-all combine 回来。总参可以远大于单卡显存容量，但通信量随“每 token 发往几个专家”增长。
4. **MTP 与投机解码**（本笔记补充（前置））。普通自回归每步只出一个 token；投机解码先用一个便宜的 draft 模型/模块猜几个 token，再用主模型并行验证，接受的部分直接跳过若干步。MTP 把 draft 模块接在主模型上，共享 embedding 和输出头，训练时多预测未来 token，推理时当 self-draft。
5. **FP8 与分组缩放**（本笔记补充（前置））。E4M3 是 4 位指数 + 3 位尾数，E5M2 是 5 位指数 + 2 位尾数；前者精度高、范围窄，后者反过来。per-tensor scaling 给整个张量一个 scale，一个 outlier 就会压低其余元素的精度；per-tile（1×128）或 per-block（128×128）给小组各一个 scale，outlier 只影响本组。Hopper 的 FP8 Tensor Core 在累加时保留的尾数位有限，长内积会累积误差。
6. **fat-tree、rail/plane 与 RDMA**（本笔记补充（前置））。fat-tree 分 leaf/spine 层，层数越少延迟越低、但端口数限制规模；multi-rail 让每台机器有多张网卡接到不同 rail，multi-plane 则把每张网卡分到独立平面。IB 与 RoCE 都是 RDMA：网卡直接读写远端内存，绕过 CPU；IBGDA 进一步让 GPU 直接填 work request 并敲门铃，省掉 CPU proxy。
7. **TPOT 与 MFU**（本笔记补充（前置））。TPOT 是每输出 token 的耗时；MFU 是模型 FLOPs 利用率，按 BF16 峰值算。本文的 causal MFU 只计注意力下三角（对齐 FlashAttention），non-causal 计整个注意力矩阵（对齐 Megatron）。

### 一条 token 的数据流

训练时，token 先过 embedding，进入 MLA 做注意力；推理时 MLA 只缓存 latent 与 RoPE key。随后 token 进入 DeepSeekMoE：router 为每个 token 选 8 个路由专家 + 1 个共享专家；EP 把 token dispatch 到专家所在 GPU，专家算完再 combine 回来；MTP 模块（图 1 画了 3 个）各接一层，预测未来 token。推理 decode 时，KV cache 只增量写入当前 token；MTP 先用自己猜几个 token，再让主模型一次验证。下面按“显存 → 计算 → 精度 → 互联 → 网络”拆开。

### 1. 显存：MLA 把 KV cache 压到 70 KB/token

论文先把矛盾摆出来：显存需求每年涨超过 1000%，HBM 容量每年只涨不到 50%。decode 的瓶颈不在算力，而在“每步要读多少 K/V”。

MLA 的做法是把所有头的 K/V 压成一个低秩 latent $c_t^{KV}$，再单独保留一份带 RoPE 的 key $k_t^R$；推理时只缓存这两者。按 V3 技术报告的配置（61 层、latent 512 维、RoPE key 64 维、BF16），每 token 的 cache 是：

```math
61\times(512+64)\times2\ \mathrm{B}=70{,}272\ \mathrm{B}=70.272\ \mathrm{KB}
```

这是**本笔记按 V3 技术报告的维度复算**，与原文 Table 1 的 70.272 KB 一致；原文没有在本文重复 512/64 这两个维度。与 GQA 模型对比，Qwen-2.5 72B 是 327.680 KB（4.66×），LLaMA-3.1 405B 是 516.096 KB。原文表内写 7.28×，按两列相除是 7.34×。

| 模型 | 每 token KV cache（BF16） | 原文倍数 |
| --- | --- | --- |
| DeepSeek-V3（MLA） | 70.272 KB | 1× |
| Qwen-2.5 72B（GQA） | 327.680 KB | 4.66× |
| LLaMA-3.1 405B（GQA） | 516.096 KB | 7.28× |

论文同时列出其他压缩路线：GQA/MQA（共享 KV）、windowed KV（只保留滑窗，牺牲长上下文）、量化压缩（低比特存 KV）。它没有声称 MLA 在所有维度上都最优，只说在“长上下文 + 多轮对话”的显存账上更划算。

### 2. 计算：MoE 用 37B 激活换 671B 容量

MoE 的账很直接：总参可以做大，但每 token 只算激活的那部分。V2 是 236B 总参 / 21B 激活；V3 是 671B / 37B。原文 Table 2 用“序列长 4,096 时每 token 的训练 FLOPs”比较：

| 模型 | 规模 | 训练成本（GFLOPS/token） |
| --- | --- | --- |
| DeepSeek-V2 MoE | 236B | 155 |
| DeepSeek-V3 MoE | 671B | 250 |
| Qwen-72B Dense | 72B | 394 |
| LLaMa-405B Dense | 405B | 2,448 |

也就是说，V3 的总参约为 V2 的 2.84 倍（原文说“接近 3 倍”），但每 token 训练成本只从 155 涨到 250 GFLOPS；相比 405B dense，低约一个数量级。这个比较只覆盖训练 FLOPs，不含通信、显存和推理成本。

MoE 还有单机部署的好处：V2 只激活 21B，原文称在带 AI SoC 的 PC 上可接近 20 TPS（甚至翻倍），而同能力 dense 70B 只有个位数 TPS；KTransformers 能在约 1 万美元的消费级 GPU 服务器上跑完整 V3，接近 20 TPS。这些数字没有给硬件型号、batch 和量化配置，只能当作量级参考。

### 3. 推理：EP 的通信时间决定 TPOT

§2.3.1 的吞吐侧机制是 dual micro-batch overlap：一个 micro-batch 算 MLA/MoE 时，另一个做对应的 dispatch/combine 通信；生产环境再用 prefill/decode 分离，把大 batch prefill 和低延迟 decode 分到不同 EP 组。下面的 2× 和“完美重叠”都以这个为前提。

TPOT（Time Per Output Token）是 decode 的核心指标。论文把它写成“每层两次 all-to-all”的账。按 §2.3.2 的设定（每设备一个专家、32 token、hidden 约 7K、dispatch FP8、combine BF16、每 token 9 份、CX7 400G IB 50 GB/s）：

```math
t_{\mathrm{comm}}=\frac{(b_{\mathrm{disp}}+b_{\mathrm{comb}})\times T_{\mathrm{dev}}\times E\times H}{B}
=\frac{(1+2)\times32\times9\times7\mathrm{K}}{50\ \mathrm{GB/s}}=120.96\ \mu\mathrm{s}
```

**逐项读法**：分子是“每设备一批要搬的字节数”——$b_{\mathrm{disp}}+b_{\mathrm{comb}}$ 是 dispatch 与 combine 每个元素的字节和，32 是每设备一次处理的 token 数，9 是每个 token 要去的专家份数，7K 是 hidden 维度（原文按 7,000 计；V3 实际为 7,168，按 7,168 复算约 123.86 µs，本笔记复算）；分母 50 GB/s 是单张 CX7 400G NIC 的峰值带宽，原文没有把网络延迟算进去。原文接着写“每层总时间 $=2\times120.96=241.92\ \mu\mathrm{s}$”，再乘 61 层得到 14.76 ms，约 67 TPS。这里的 2× 原文没有逐字解释；按 dual micro-batch 理解会与 67 TPS 的单 token 口径不一致，因此这里只照录原文数字，不把它当作可独立复算的上界。若按 §4.3 的 40 GB/s 有效带宽复算，同口径约 18.45 ms / 54 TPS（本笔记复算），所以 67 TPS 是峰值带宽下的最乐观值。

换成 GB200 NVL72 的 900 GB/s，单次通信降到 6.72 µs，61 层 ×2×6.72 µs ≈ 0.82 ms，即约 1,200 TPS。原文明确加了两条限制：这是“计算与通信完美重叠”的上界；小 batch 下 GPU 效率会显著下降，真实吞吐远低于此。这个对比是论文主张“scale-up 带宽值得投资”的核心论据。

### 4. MTP：用 1.8× 的实测换 decode 延迟

MTP 模块只加一层 Transformer，共享主模型的 embedding 和输出头，训练时多预测未来 token，推理时作为 self-draft 并行验证。原文给出两个业务数字：第二个后续 token 的接受率 80%–90%；端到端 TPS 提升 1.8×。代价是“slightly hurting throughput”，但换来了更低的生成延迟；同时 MTP 增大 batch，提升 EP 的计算强度。论文没有给 1.8× 的模型版本、序列长度和 batch 配置。

### 5. FP8：细粒度量化 + 高精度累加

V3 的 FP8 方案是混合精度：GEMM 的主体用 FP8，embedding、输出头、gating、norm 以及 MLA 内部的 Multi-Head Attention 等仍用 BF16/FP32（Figure 1 标出了每部分的精度）。量化粒度是激活 1×128 tile、权重 128×128 block；细粒度 FP8 GEMM 已开源为 DeepGEMM。原文称在 16B 和 230B 的 DeepSeek-V2 上做消融，相对 BF16 的精度损失低于 0.25%。这是 §2.4 的分层验证流程：小模型充分消融 → 最小大规模调节 → 一次完整训练。

硬件限制有两条：

- **Hopper 的 FP8 累加**：Tensor Core 先把 32 个尾数乘积按最大指数右移对齐，只保留最高的 13 位小数，超出部分截断，结果累加到“FP22”寄存器（1 符号 + 8 指数 + 13 尾数）。原文指出这会影响大模型训练稳定性；按机制理解，内积越长，截断误差越容易累积。原文建议把累加精度提高到 FP32，或做成可配置。
- **反量化开销**：1×128 / 128×128 量化要把部分和从 Tensor Core 搬到 CUDA Core 去乘 scaling factor，频繁的数据移动会吃掉算力。原文建议 Tensor Core 原生支持分组缩放，把部分和累加与反量化都留在核内；Blackwell 的 microscaling 格式是工业界的例子。

### 6. LogFMT：把 combine 的激活压到 8–10 bit

combine 阶段仍然用 BF16（每个元素 2 字节，是 dispatch 的两倍；按 1 B:2 B 推算，combine 约占 EP 通信量的 2/3）。原文说 combine 仍在测试 FP8、E5M6 和 FP8-BF16 混合。论文尝试了一种对数浮点格式 LogFMT-$n$Bit：把一个 1×128 tile 的激活取绝对值、取对数，在 log 空间做等距量化：

```math
\mathrm{Step}=\frac{\max-\min}{2^{n-1}-2},\qquad
\min\mapsto S.00\cdots01,\qquad
\max\mapsto S.11\cdots11
```

**逐项读法**：$\min$ 与 $\max$ 是 tile 内 $\log|x_i|$ 的最小值和最大值；分母 $2^{n-1}-2$ 是 $n-1$ 个数值位去掉全 0 码之后的编码区间数（最小码 $00\cdots01$ 到最大码 $11\cdots11$）。最小值编码为 $S.00\cdots01$，最大值编码为 $S.11\cdots11$，0 单独编码为 $S.00\cdots00$；其余值四舍五入到 $\mathrm{Step}$ 的整数倍 $K$，解码为 $S$、$exp_{\min}+\mathrm{Step}\times(K-1)$；作者强调舍入要在原线性空间做，不在 log 空间做，否则量化有偏。把 $\min$ 约束为大于 $\max-\log(2^{32})$，使动态范围接近 E5。

论文在约 7B 的 dense 模型上验证：量化 residual branch 的输出，模拟 MoE 的 combine 阶段。$n=8$（与 FP8 同位数）时训练精度优于 E4M3/E5M2；$n=10$ 时接近 BF16。但 LogFMT 需要频繁做 log/exp，Hopper 的带宽和寄存器压力使 encode/decode 与 all-to-all 融合时开销达到 50%–100%，所以最终**没有采用**。原文的建议是让硬件原生支持压缩/解压缩单元。

### 7. 互联：node-limited routing 把 IB 流量从 8t 降到 Mt

H800 的节点内 NVLink 是 400 GB/s（双向，单向约 200 GB/s，实测约 160 GB/s），节点间每张 CX7 400G IB 网卡是 50 GB/s（考虑小消息和延迟，按 40 GB/s 有效）。两者约 4:1，所以模型要尽量把通信留在节点内。

论文用 8 节点 / 64 GPU 的 EP 组做例子：256 个路由专家、每 GPU 4 个专家。一个 token 要发往 1 个共享专家 + 8 个路由专家；如果 8 个目标分散在 8 个节点，IB 上要发 8 次（$8\,t$）。但发往同一节点的多份可以先发一次，再由 NVLink 转发给节点内其他 GPU，于是 IB 成本降到 $M\,t$（$M$ 为目标节点数）。V3 把 256 个专家分成 8 组、每组 32 个、每组放一个节点，并在算法上保证每个 token 最多去 4 个节点，所以 $M\le4$。

代价是：训练时最多 20 个 SM 被拿去做网络收发、转发、reduce、类型转换和内存布局，留给计算的 SM 变少；推理时则把 EP all-to-all 全部走 NIC RDMA，避开 SM 争用。原文的建议是把这些工作下放到专用通信协处理器 / I/O die，并把 NVLink 与 IB 收敛成统一框架。

### 8. 网络：MPFT 用两层 fat-tree 换三层

MPFT 的物理形态是：每个节点 8 个 GPU + 8 张 IB 网卡，每个 GPU–NIC 对属于一个独立平面；另有一张 400G RoCE 网卡接 3FS 存储平面。scale-out 用 64 端口 400G IB 交换机，8 个平面 × 两层 fat-tree，理论上限 16,384 个 GPU；实际因监管只部署了“略多于两千”张。MPFT 是 MRFT 的子集，能直接复用 NCCL 的 multi-rail 优化和 PXN。

理想形态是每张网卡有多个物理端口、分别接不同平面，但对用户暴露成单个逻辑接口；一个 QP 可以同时用所有端口发包（类似 packet spraying），包可能乱序到达，因此网卡要原生支持乱序放置。当前的 CX7 做不到，CX8 原生支持 4 个平面；所以现在的跨平面流量还要靠节点内转发，增加延迟。成本上，MPFT 把 8 个 FT2 叠起来：16,384 端点、768 台交换机、16,384 条链路、约 72M 美元，每端点 4.39k 美元；FT3 是 7.5k/端点（完整对比见“主要结果”）。

### 9. 低延迟网络与 RoCE

decode 的 EP 对延迟敏感：一次传输约 120 µs，网络本身的微秒级延迟不可忽略。原文 Table 5 测了 64 B 消息的 CPU 侧端到端延迟：RoCE 同 leaf 3.6 µs、跨 leaf 5.6 µs；IB 2.8 / 3.7 µs；NVLink 3.33 µs。IB 延迟更低，但更贵，且交换机通常 64 端口（RoCE 常见 128 端口），扩展性受限。

对 RoCE 的建议是三条：专用低延迟交换机（去掉不必要的以太网功能）、自适应路由（AR 代替 ECMP，把流量动态喷到多条路径）、流量隔离/拥塞控制（VOQ、RTTCC/PCC）。Figure 8 的 AllGather/ReduceScatter 测试里，ECMP 在 TP=2/4/8 下都明显低于 AR 和静态路由，其中 TP=2 的差距最大（图中读数，无数据标签）。

IBGDA 则解决“谁来填 work request”的问题：传统路径要 GPU 通知 CPU proxy，CPU 填 WR、敲门铃；IBGDA 让 GPU 直接填 WR 并写 RDMA doorbell，省掉 GPU–CPU 往返，也能用 GPU 的多线程分摊大量小包的控制面开销。

### 10. 对硬件的建议清单

| 瓶颈 | 论文的建议 |
| --- | --- |
| FP8 累加精度不足 | 提高到 FP32 或可配置；Tensor Core 原生支持分组缩放 |
| LogFMT 编解码开销 | 原生压缩/解压缩单元，支持 FP8/自定义格式 |
| 跨节点 all-to-all 占 SM | 统一 network adapter；专用通信协处理器；硬件转发/广播/reduce；硬件同步原语 |
| NVLink/PCIe 争用 | 动态流量优先级；NIC 集成进 I/O die；CPU–GPU 也走 NVLink |
| CPU/内存带宽 | CPU–GPU 直连（NVLink/Infinity Fabric）；约 1 TB/s 内存带宽；单核 >4 GHz；每 GPU 足够核数 |
| 多平面网卡不支持 | 多端口 NIC、单 QP 跨平面、原生乱序放置 |
| RoCE 延迟/拥塞 | 专用低延迟交换机、自适应路由、VOQ/更好的 CC |
| 静默数据错误 | checksum、硬件冗余校验、诊断工具包 |
| 内存语义乱序 | PSN 保序、region-based acquire/release（RAR） |
| 网络内计算 | dispatch 的多播、combine 的聚合、LogFMT 的原生支持 |
| 显存带宽 | DRAM 堆叠、System-on-Wafer |

## 主要结果

1. **MLA 的显存收益是数倍的**：70.272 KB/token 对 GQA 的 327.680 / 516.096 KB；这直接降低了长上下文和多轮对话的 KV cache 占用，原文称它更适合长上下文和资源受限环境。（Table 1）
2. **MoE 把训练算力压到 405B dense 的约 1/10**：671B 总参 / 37B 激活，250 GFLOPS/token；72B dense 是 394，405B dense 是 2,448。（Table 2）
3. **decode 的上限由互联决定**：CX7 IB 下 14.76 ms / 67 TPS；GB200 NVL72 下 0.82 ms / 约 1,200 TPS，但原文明确说后者忽略小 batch 效率下降，是理论值。MTP 在业务中把 TPS 提高 1.8×（接受率 80%–90%）。
4. **MPFT 用 FT2 的成本把两层 fat-tree 推到 16,384 端点**：72M 美元、4.39k 美元/端点；FT3 能到 65,536 端点，但每端点 7.5k 美元。（Table 3）
5. **MPFT 与 MRFT 的训练性能基本一致**：2,048 卡上 272.80 vs 272.52 B tokens/day；19.926 vs 19.946 s/step；bubble 2.06 vs 2.03、opt 0.29 vs 0.31，原文归为正常波动、未给方差；MFU（non-causal）43.73% vs 43.68%，causal 38.94% vs 38.90%。（Table 4）配套微基准也支持这一点：Figure 5 的 32–128 卡 all-to-all 带宽 MPFT≈MRFT，Figure 6 的 16 卡延迟几乎重合，Figure 7 的 DeepEP dispatch/combine 在各规模超过 40 GB/s。
6. **低延迟网络的选择是“IB 更好，但 RoCE 可救”**：IB 64 B 延迟 2.8/3.7 µs，RoCE 3.6/5.6 µs；AR 能把 RoCE 的集合通信带宽拉回接近静态路由，ECMP 明显偏低。（Table 5、Figure 8）

| 指标 | FT2 | MPFT | FT3 | SF | DF |
| --- | --- | --- | --- | --- | --- |
| 端点 | 2,048 | 16,384 | 65,536 | 32,928 | 261,632 |
| 交换机 | 96 | 768 | 5,120 | 1,568 | 16,352 |
| 链路 | 2,048 | 16,384 | 131,072 | 32,928 | 384,272 |
| 成本（百万美元） | 9 | 72 | 491 | 146 | 1,522 |
| 每端点成本（千美元） | 4.39 | 4.39 | 7.5 | 4.4 | 5.8 |

*Table 3（原文 p9）：成本按 Slim Fly 论文的方法估算，DF 为 canonical dragonfly。*

![Figure 1：DeepSeek-V3 的基本架构与各部分的计算精度](assets/fig1-architecture.png)

*Figure 1（原文 p3）：主模型 + 3 个 MTP 模块；MLA、DeepSeekMoE、FP8 混合精度分别标出了每一段的精度。*

![Figure 3：8 平面两层 fat-tree（MPFT）](assets/fig3-mpft.png)

*Figure 3（原文 p8）：每个 GPU–IB NIC 对属于一个平面；跨平面流量必须换一张网卡，并经 PCIe 或 NVLink 在节点内转发。*

## 边界与局限

**作者承认的**：

- FP8 的累加精度受 Hopper 限制；细粒度量化的反量化会搬运数据。
- LogFMT 的编解码开销 50%–100%，最终没有采用。
- SM 参与通信会抢计算资源；PCIe 在 KV cache 传输时会饱和。
- 当前的 CX7 不支持多端口多平面，跨平面需要节点内转发；MPFT 因监管只部署了 2,000+ 卡。
- 67 TPS 是峰值带宽 + 理想重叠的上界，实际受通信开销、延迟、带宽利用率和计算效率影响；1,200 TPS 还额外忽略小 batch 下 GPU 效率下降。

**读者判断的**：

- 系统层有受控 A/B（MPFT vs MRFT、2,048 卡）与微基准；但模型质量层没有受控实验：论文没有报告 V3 全规模的精度基准，FP8 的低于 0.25% 是在 16B/230B V2 上测的。
- 论文没有给绝对吞吐/TPOT 的生产数据（只有 MTP 的相对 1.8×）；MTP 的 1.8× 也没有模型版本、序列长度、batch 和基线配置。
- 论文没有报告 node-limited routing 对模型质量的影响；路由自由度被限制到不超过 4 节点，可能影响专家 specialization。
- MPFT 只在 2,048 卡上验证；16,384 端点是拓扑理论上限，论文未说明是否在该规模上做过故障注入或长稳测试。
- Table 3 的成本是估算，不是实际采购价；Slim Fly / Dragonfly 的对比也只按该方法。
- Figure 8 没有数据标签和误差棒，本文只做趋势性引用；Table 1 的 7.28× 与两列复算的 7.34× 不一致。
- 对 H100/B200 的比较多是理论外推；GB200 的 1,200 TPS 没有实测。

## 与其他工作的关系

- **DeepSeek-V3 技术报告**（[arXiv:2412.19437](https://arxiv.org/abs/2412.19437)，[本仓库笔记](../2412.19437-v2-deepseek-v3/note.md)）：本文的架构、FP8、DualPipe、MTP 细节都以它为基准；本文补充的是“为什么这些选择与 H800 匹配”。
- **DeepSeek-V2**（[arXiv:2405.04434](https://arxiv.org/abs/2405.04434)，[本仓库笔记](../2405.04434-v5-deepseek-v2/note.md)）：MLA 与 DeepSeekMoE 的来源；本文的 KV cache / 训练成本对比都以 V2 为参照。
- **DeepSeek-R1**（[本仓库笔记](../deepseek-r1/note.md)）：本文用 reasoning model 的长输出来说明 TPOT/推理吞吐为什么重要；R1 的具体训练不在本文范围。
- **开源组件**：DeepGEMM（FP8 GEMM）、DeepEP（EP all-to-all）、DualPipe（PP 调度）、3FS（存储）是本文反复提到的工程产物；本文只描述设计动机，没有给这些仓库的复现结果。
- **硬件生态**：UEC、UALink、UB、ConnectX-8、Blackwell microscaling 是论文对 future hardware 的参照；这些是 2025 年的路线/产品信息，本文没有逐一实测。
