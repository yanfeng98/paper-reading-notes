# DualPath：让解码节点的空闲存储带宽替 prefill 读 KV-Cache

## 来源信息

| 项 | 内容 |
| --- | --- |
| 标题 | DualPath: Breaking the Storage Bandwidth Bottleneck in Agentic LLM Inference |
| 作者 | Yongtong Wu¹,³、Shaoyuan Chen²,³、Yinmin Zhong¹,³、Rilin Huang¹、Yixuan Tan³、Wentao Zhang³、Liyue Zhang³、Shangyan Zhou³、Yuxuan Liu³、Shunfeng Zhou³、Mingxing Zhang²、Xin Jin¹、Panpan Huang³ |
| 机构 | ¹ 北京大学计算机学院；² 清华大学；³ DeepSeek-AI |
| 来源 | [arXiv:2602.21548v2](https://arxiv.org/abs/2602.21548v2)（cs.DC），2026-02-26 |
| 基准版本 | v2（最新版；v1 为 2026-02-25，未逐页比对） |
| 许可 | arXiv perpetual non-exclusive license |
| 阅读日期 | 2026-12-13 |

## 核心结论

一句话：agentic 推理的瓶颈已经从算力挪到「从外部存储读 KV-Cache」，而现有 PD 分离架构只用 prefill 节点的存储网卡读，DualPath 让 decode 节点也读、再经计算网络 RDMA 倒给 prefill，把单边饱和变成全局池化。

- **解决什么问题**：多轮、短追加的 agent 负载命中率极高（其 trace 中 98.7%），每轮几乎不计算、只搬 KV-Cache；prefill 侧那 1 张 400 Gbps 存储网卡被打满，decode 侧同款网卡却基本空转。
- **核心想法**：KV-Cache 的加载不必「prefill 中心」。加一条 storage→decode→（RDMA）→prefill 的路径，两条路径按实时队列长度分配请求，存储带宽就从单一瓶颈资源变成可调度的池。
- **怎么做到**：所有进出 GPU 的流量（含本地 H2D/D2H）都改走 GPU 配对的 CNIC + GPUDirect RDMA，用 InfiniBand 虚通道把推理集合通信放进高优先级通道（正文称约 99% 带宽，配置见 §A.1）；再配一个两级调度器，同时平衡 token 数（代 GPU/网络负载）与各节点磁盘读队列。
- **关键结果**：离线 rollout 在 DeepSeek-V3.2 660B 上相对 Basic 吞吐最高 **1.87×**；在线服务在不违反 TTFT ≤ 4 s、TPOT ≤ 50 ms 的前提下，APS 容量 27B 为 1.67×、660B 为 2.25×（摘要所称「平均 1.96×」即两者算术平均，本笔记复算）。消融中叠加分层 prefill 后 JCT 累计降 17.21%，再加双路径累计降 38.19%，再加调度累计降 45.62%。
- **定位**：不是新模型、也不是新注意力，而是把「PD 分离 + 分层 prefill + 外部 KV 存储」这套既有架构的数据通路改一处、再补上配套的流控与调度，属于生产系统论文。

## 问题

### Agentic 负载把推理推向 I/O

一个 agent 回合是「上一轮全部上下文 + 本轮新追加的少量 token（多为工具输出）」，模型生成下一段动作。论文从生产级 coding agent 采集的 trace 显示：平均 **157 轮**、平均上下文 **32.7k**、每轮平均只追加 **429** token，于是 KV-Cache 命中率约 **98.7%**（这三个数是 Table 2 中 64K 上限那一行的均值；32K / 48K 两行分别是 60 / 106 轮、608 / 474 追加，按 context/(context+append) 复算命中比例约 96.6% / 98.1%）。命中意味着这些 token 的 K/V 不必重算，但必须从存储里读回来——计算量随追加长度走，I/O 量随上下文长度走，两者比例被拉开。

论文把这一比例定义成 cache-compute ratio（每 PFLOP 计算需要读多少 GB KV-Cache），并给出 429 追加长度、16K–64K 上下文下的量级（Table 1）：

| 模型 | GB/PFLOP（16K–64K） |
| --- | --- |
| Qwen2.5-32B（FP16） | 117–267 |
| GPT-OSS-120B | 47–95 |
| Qwen3-235B-A22B | 39–60 |
| DeepSeek-V3.2 660B | 13–36 |
| DeepSeek-V3 660B | 4.8–5.8 |

DeepSeek-V3.2 正文取其约 **22 GB/PFLOP**（落在表内区间）。有意思的是它的比值反而比 V3 高：稀疏注意力降低了计算需求，同样的 KV 体量对应的「每单位计算要读的字节」就更大——省算力的设计会把瓶颈推向 I/O。表注说明 KV-Cache 默认按 FP8 计，只有 Qwen2.5-32B 那行是 FP16，这也是它数值最高的原因之一。

### 三条证据说明这不是调参能解决的

![图 1：左为现状——prefill 侧 1 张 400 Gbps SNIC 打满（100% util.）、prefill GPU 只有 40% 利用率；右为 DualPath——两侧 SNIC 分担，prefill GPU 利用率升到 80%。](assets/fig1-bottleneck.png)

1. **负载形态**：短追加、长上下文、多轮，命中率天然 ≥95%，剩余计算不足以掩盖读盘时间。
2. **硬件趋势**：从 Ampere 到 Blackwell，GPU 计算能力涨 28.8×，PCIe 带宽只涨 2.0×、HBM 容量涨 2.4×，I/O 与计算之比下降 14.4×（28.8/2.0，本笔记复算，与正文一致）。这里 28.8×/2.0×/2.4× 三个倍数取自 Figure 3 的图内说明框，框里写的是 PCIe；图例那条网络曲线标的是 NIC，正文文字说的则是 network bandwidth——原文未统一这三处措辞，但 14.4× 正是按 28.8/2.0 算的。低网卡带宽直接让 GPU 空转；HBM 小又限制 forward batch 的 token 数，Tensor Core 喂不饱。
3. **架构性错配**：PD 分离后，命中 token 的 KV-Cache 一律由 prefill 引擎直接从远端存储读。存储读压力全部压到 prefill 侧 SNIC，decode 侧 SNIC 大量闲置，集群总存储带宽用不满。

### 明确排除的替代方案

- **只给 prefill 加带宽**：通用集群里不现实、成本高。
- **Mooncake 式分布式 DRAM 池**：RL rollout 阶段 DRAM 已被 reward model／优化器状态占用；在线服务工作集巨大时 DRAM 相对 SSD 不划算。
- **少读一点（HCache 类）或读得快一点（TARDIS 类）**：都不改变「引擎之间存储 I/O 不均」这一结构性低效。

本文的设定是：有 3FS 这类可打满 400 Gbps 的远端 SSD 存储、有计算网络与存储网络物理隔离的集群、以及 PD 分离 + 分层 prefill 的推理栈。

## 核心想法

**观察一**：每台机器上有两种网卡——8 张 400 Gbps 的 CNIC（east-west，跑集合通信）和 1 张 400 Gbps 的 SNIC（south-north，跑存储）。存储总量 400 Gbps/节点，计算网络 3.2 Tbps/节点，差 8 倍。

**观察二**：模型执行用的集合通信（EP AllToAll、TP/CP 的 ReduceScatter/AllGather）是**亚毫秒级突发**，因此计算网络大部分时间处于空档。

**推断**：让 decode 节点用自己的 SNIC 把 KV-Cache 读进主机内存，再经 CNIC 用 RDMA 送给 prefill。多出来的一次跨节点搬运走的是空闲的高速网络，换来的是把 1 张 SNIC 的活分给 2 张（甚至更多）SNIC。这笔账只有在「多搬一次」比「排队等盘」便宜时才成立——而 agent 负载恰好是后者极贵。

**走通的例子**：一个 32.7k 上下文、429 追加 token 的回合，约 32.7k 命中 token 的 K/V 要从存储进 prefill（32721/(32721+429)=98.7%，本笔记复算）。走原路径时这些字节全压在 prefill 节点那张 400 Gbps SNIC 上；走 DualPath 时其中一部分由某个 decode 节点的 SNIC 读入、再用 CNIC 倒灌。付出的代价是这部分数据在 decode 侧多过一次 PCIe（DRAM→GPU 或 GPU→CNIC），以及一次跨节点 RDMA。

**代价与前提**（论文用 §4.2 的形式化说明它们不是无条件的）：

- 计算网络必须有富余，且能被隔离——否则 KV 传输会顶掉集合通信，TTFT/TPOT 反而变差。
- PCIe 侧流量增加：decode 侧要额外做一次 H2D，prefill 侧要额外接收。P/D 比例失衡时，某一侧的 CNIC 会变成新瓶颈。
- 需要 DRAM 做中转缓冲（PE buffer / DE buffer）：DeepSeek 两个模型每节点 80 GB，Qwen 32B 因 KV 更大给到 320 GB（§A.4）。论文明确说这笔开销可以用 GPU Direct RDMA 绕过，但他们选择保留，因为 agent 场景生成长度短、TTFT 占比高，省 GPU 显存更值。

## 方法

### 前置知识：读懂本节所需的背景

- **PD 分离**：prefill 引擎（PE）算 prompt 的 KV，decode 引擎（DE）自回归出 token；PE 算完把 KV 经 RDMA 交给 DE。好处是两阶段各自用最合适的并行策略，坏处是多了一次跨节点 KV 传输。
- **分层 prefill（layerwise prefill）**：长上下文 prefill 受 HBM 容量限制（激活 + 整批 KV 都要放进去）。因为第 $l$ 层只需要第 $l$ 层的 KV，可以按层分配、按层释放，GPU 上只驻留一层，等效 batch 放大约「层数」倍。LayerKV、PrefillOnly 是这条线。
- **KV-Cache 与 MLA/GQA**：MLA 把 KV 压成低秩潜向量，单 token 的 KV 很小；GQA 介于 MHA 与 MQA 之间。本文的 DS 660B 是 MLA + 稀疏注意力，Qwen 32B 是 GQA。
- **3FS**：DeepSeek 开源的分布式文件系统，本文用作 KV-Cache 的持久层，集群内无 DRAM 缓存，可打满单节点 400 Gbps。
- **Virtual Lane / QoS**：InfiniBand 的虚通道与仲裁器可以按权重分配链路带宽；RoCE 用 DSCP→TC 映射达到类似效果。这是「让低优先级流量只吃剩余带宽」的硬件基础。
- **GPUDirect RDMA**：网卡直接读写 GPU 显存，不经过主机内存中转；本文反过来用它做「本地」H2D——把 RDMA Write 的目标地址设成同一台机器上的 GPU 显存。

### 符号表

| 符号 | 含义 | 维度/取值 |
| --- | --- | --- |
| $P$, $D$ | prefill / decode **节点**数 | 正整数 |
| $g$ | 每节点 GPU（= CNIC）数 | 实验为 8 |
| $B$ | 单张 CNIC 带宽 | 400 Gbps |
| $s$ | 每节点存储带宽相对 CNIC 的倍数，即 $s\times B$ | 实验约 1（$Bs\approx50$ GB/s） |
| $M$ | 每节点 DRAM 带宽 | 约 500 GB/s |
| $T_p$ | PE 读路径下单对 PE–DE 的流量 | $Bs/(Dg^2)$ |
| $T_c$ | DE 读路径下单对 PE–DE 的流量 | $Bs/(Pg^2)$ |
| $n_{layer}$ | 模型层数，PE 读路径的逐层循环次数 | DS 27B 为 30（§A.2）；DS 660B 未给 |
| $seq_e$ | 引擎 $e$ 上未完成的请求数 | 调度器上报 |
| $tok_e$ | 引擎 $e$ 上未完成请求的 token 总数 | 调度器上报，作 GPU/网络负载代理 |
| $read\_q_{n(e)}$ | 引擎 $e$ 所在节点 $n(e)$ 的磁盘读队列长度 | 调度器上报 |
| $\alpha$ | 「读队列短」阈值 | 按 3 秒可读 token 数预先 profile |
| $\beta$ | 未完成 token 上限 | 按单 GPU 5 秒可处理 token 数预先 profile |
| $Z$ | DE 组内「高 token」阈值 | $1.05\times(\sum_{r\in R}len_r+\sum_{e\in E}tok_e)/\lvert E\rvert$ |
| $E$ | DE 组内的引擎集合 | 用于 $Z$ 的分母 $\lvert E\rvert$ |
| $R$ | 组内按剩余 HBM 估算、本批可调度的请求集合 | 上界估计，假设无 HBM 碎片 |
| $r$ | 请求下标（$len_r$ 中的 $r$） | 哑元 |
| $len_r$ | 请求 $r$ 的上下文长度 | 用于 HBM 与阈值估算 |
| $(cached, bsz)$ | 批内单请求的「已有 KV 的 token 数 / 本批需计算的 token 数」 | PE 批选择用 |
| compute quota | 单次 forward 内注意力层执行时间的上界 | 实验取 300 ms |
| Layer Block | 只含一层的 KV 块 | 形状 `[1, tokens, bytes]` |
| Full Block | 含全部层的 KV 块 | 形状 `[layer, tokens, bytes]` |

### 双路径数据流

![图 4：双路径加载。左为 PE 读路径（storage→PE），右为 DE 读路径（storage→DE→PE）；粗箭头是 Full Block，细箭头是 Layer Block。](assets/fig4-dualpath.png)

论文在每台 PE、DE 上各留一块 DRAM 作中转（PE buffer / DE buffer）。两条路径的编号见 Figure 4：

**PE 读路径**（4a，传统路径的改造版）

1. 命中 token 的 KV 以 Full Block 从持久存储读入 PE buffer（(1)(2)）。
2. 每算到某一层之前，把该层的 Layer Block 经 CNIC 送进 PE HBM（(3)(4)），用于计算 cache-miss 的追加 token。
3. 一层算完，把「命中 + 新算」的完整层 KV 经 CNIC 送给 DE buffer（(5)–(7)）。
4. 步骤 2–3 重复 $n_{layer}$ 次；传输与计算重叠。

**DE 读路径**（4b，新增路径）

1. 命中 token 的 KV 先读到 DE buffer（(1)(2)）。
2. PE 做 prefill 时，按层从 DE buffer 读走对应层的 KV（(3)–(5)），同样与计算重叠；这一过程重复 $n_{layer}$ 次。
3. 每层算完，PE 只把 **miss token** 的 KV 送到 DE buffer，与已在那里的命中 KV 合并。

**两个细节值得记**

- 存储侧一律用 Full Block（避免分层 prefill 把块数放大到「层数倍」后的小块 I/O 与元数据开销，笔记推断）；PE HBM 的分层加载、PE→DE buffer 的传输、以及 DE buffer→PE HBM 的传输用 Layer Block，便于与逐层计算重叠。$n$ 个 Layer Block 直接拼接即为 Full Block，因此全程不需要手工转换内存布局——这是 §A.5 的设计，也是「分层 prefill 把块缩小到 1/层数、块数放大到层数倍」这一副作用的解法。
- decode 阶段先把 DE buffer 里的完整 prompt KV 做一次 H2D 进 DE HBM（4a 的 (8)(9)、4b 的 (6)(7)），然后释放主机内存再开始解码；解码过程中每凑满一块（如 64 token）就立即落盘，供下一轮命中。

### 不引入新瓶颈的边界

论文要证明的核心不是「快」，而是「在多数合理 P/D 比下，把存储网卡全打满也不会把 CNIC 或 DRAM 变成新瓶颈」。假设：PCIe 拓扑规整（每对 GPU–NIC 在同一 PCIe switch 下）、调度负载均衡、计算网络不拥塞、存储读带宽被完全利用。

单对 PE–DE 的流量：负载均衡时每个引擎分到 $sB/g$ 的存储带宽，PE 读路径要把这些数据摊到 $D\cdot g$ 个 DE 上，故 $T_p=Bs/(Dg^2)$；DE 读路径要把 DE 侧的数据摊到 $P\cdot g$ 个 PE 上，故 $T_c=Bs/(Pg^2)$（本笔记按其文字推导，与式 (1)(2) 的代数一致）。

PE 侧只看 PCIe 方向（回环流量不小于交换方向，因而不必另算）。读方向（原文 Eq (1)）：

```math
2\times T_p\times Dg=\frac{2Bs}{g}\le B
```

逐项读法：2 表示 PE 侧有两条读流——图 4a 的 (3) 把 PE buffer 的 DRAM 读进 CNIC、(5) 把 GPU 算完的层 KV 读进 CNIC；两者各按 $T_p$ 计，乘以 $Dg$ 个 DE 对端。因为实践上 $s\le g$，读方向恒不成为瓶颈。

写方向（原文 Eq (2)）：

```math
(T_p+T_c)\times Dg=\frac{Bs}{g}\left(1+\frac{D}{P}\right)\le B
```

逐项读法：PE 侧有两次写进 GPU HBM——(4) 把该层命中 KV 写进 PE HBM（PE 自己从存储读的那份，$T_p$），DE 路径的 (5) 把 DE 读到的命中 KV 写进 PE HBM（$T_c$），两项相加。整理得原文 Eq (3)：

```math
\frac{P}{D}\ge\frac{s}{g-s}
```

DE 侧读方向（原文 Eq (4)）：三次从本机 DE buffer 读出——4a 的 (8) 一次、4b 的 (3)(6) 各一次，按流量记 $T_p+2T_c$：

```math
(T_p+2T_c)\times Pg=\frac{s}{g}\left(\frac{P}{D}+2\right)B\le B
```

给出原文 Eq (5) 的上界 $P/D\le (g-2s)/s$。DE 侧写方向（原文 Eq (6)）统计三处写入：4a 的 (7) 落 DE buffer（$T_p$）、4a 的 (9) DE 侧 H2D 进 DE HBM（$T_p$）、4b 的 (7) DE 侧 H2D（$T_c$）：

```math
(2T_p+T_c)\times Pg\le B
```

整理即原文 Eq (7) 的 $P/D\le (g-s)/(2s)$。DRAM 是半双工，读写压力相加：PE 侧为 $2s \times B$，DE 侧为 $(3+2P/D)Bs$，后者不超过 $M$ 即得原文 Eq (8)：

```math
\frac{P}{D}\le\frac{M/Bs-3}{2}
```

合并成原文 Eq (9)：

```math
\frac{s}{g-s}\le\frac{P}{D}\le\min\left\{\frac{g-2s}{s},\ \frac{g-s}{2s},\ \frac{M/Bs-3}{2}\right\}
```

取 $g=8$、$s=1$、$M\approx500$ GB/s、$Bs\approx50$ GB/s，得 $1/7\le P/D\le7/2$。论文的实测配置 2P4D（=0.5）、1P2D（=0.5）、1P1D（=1）都落在区间内。这就是摘要里「inherently avoids network congestion」那句话的实际含义：不是没有额外流量，而是额外流量在常见比例下仍在 PCIe/CNIC 的承载范围内。

### CNIC 作为唯一的 QoS 关卡

现有的搬运手段都不合用，原因有两条：GPUDirect Storage、CUDA copy engine 走的是不受计算网络 QoS 约束的路径；而且 GPU 本身不支持 PCIe QoS，没法把推理通信和 KV 传输在 PCIe 上隔开。集合通信又是亚毫秒突发，软件整形器来不及插空。

于是论文做了一个反直觉的选择：**所有进出 GPU 的数据，包括本地 H2D/D2H，都走 GPU 配对的 CNIC + GPUDirect RDMA**。加载 KV-Cache 时先把数据从存储读进主机 DRAM，再对 CNIC 提交一个 RDMA Write，目标地址就是本机 GPU 显存。落盘对称：先经 CNIC 写到主机 DRAM，再走存储网卡持久化。

- 隔离：推理通信放高优先级虚通道，其余（含 KV 传输）放低优先级虚通道，权重轮询给高优先级约 99% 带宽，剩 1% 防饿死（具体 `qos_vlarb_*` 配置见 §A.1）。RoCE 上可用 DSCP + TC 达到同样效果。
- 为什么绕路反而更快：处理大量小块时，`cudaMemcpyAsync` 单次提交约 5–7 µs（CUDA 驱动闭源，未能进一步分解），而提交一次 RDMA Write 只是用户态对网卡寄存器做几次 mmio，约 1 µs，还可以用 doorbell batching 摊薄。分层 prefill 恰好把 KV 打碎成大量小块，这项开销差异因此重要。

### 两级调度

调度要同时平衡两件事：NIC 流量与 GPU 利用率。论文用 token 数 $tok_e$ 作两者的共同代理（GPU 负载、磁盘读负载、网络负载都与 token 数强相关），把调度分两层。引擎按组组织，只有组内 rank 0（Leader Engine）与中心调度器交互，同一节点的 GPU 必在同一组。

**跨引擎（inter-engine）：决定去哪个 PE、哪个 DE，以及走哪条读路径**

PE 侧对排队请求按 FIFO 依次分配，依赖两个常数 $\alpha$（读队列短阈值）与 $\beta$（未完成 token 上限），把引擎分三类（Algorithm 1）：

- $C_1$：$tok_e>\beta$ 的过载引擎，不再接新请求；
- $C_2$：$read\_q_{n(e)}\le\alpha$ 且 $tok_e\le\beta$，节点磁盘队列短，优先；
- $C_3$：$read\_q_{n(e)}>\alpha$ 且 $tok_e\le\beta$，可接但队列长，次优先。

在 $C_2$ 里取 $tok_e$ 最小的 PE，$C_2$ 空则退到 $C_3$，两类都空就结束本次 fetch、把已分配的请求交回 Leader。优先 $C_2$ 的理由是「读队列短的节点如果没有后续请求，存储网卡会闲着」——这和双路径要解决的问题是同一个：让 SNIC 始终有活干。

DE 侧是两级、且不保持全局 FIFO。第一级跨组：全局队列的请求分给总 $tok_e$ 最小的组。第二级组内：先按剩余 HBM 估算最多能塞多少请求得到集合 $R$（假设无碎片，是上界），算出高 token 阈值

```math
Z=1.05\times\frac{\sum_{r\in R}len_r+\sum_{e\in E}tok_e}{|E|}
```

逐项读法：分子是本组待调度请求的长度之和加上组内已有 token 总和，除以引擎数得到「人均 token」，再留 5% 余量。然后对每个请求：在 HBM 足够的 DE 里，$tok_e+len_r>Z$ 的算高负载，优先选非高负载里 $seq_e$ 最小的（平衡请求数）；若非高负载为空，则在高负载里选 $tok_e$ 最小的（降低 HBM 耗尽与抢占风险）。连 HBM 都不够就结束本轮 fetch。

**读路径选择**：确定 (PE, DE) 后，在**读队列较短**的一侧读。论文坦言更好的做法是把一个请求拆成两半、两侧同时读，留作 future work——这也说明当前实现里路径选择只是二选一，粒度是「整请求」。

**引擎内（intra-engine）：只对 PE 做**

DE 总是把所有请求塞进同一批，不需要批选择。PE 上注意力层用数据并行（MLA 模型常见），每张卡服务不同请求集合，注意力算完要同步进入 FFN，负载不均就产生 GPU 气泡。做法是给注意力层设一个执行时间上界 compute quota（实验取 300 ms）：按 FIFO 往批里加请求，预计超限就对 $bsz$ 做二分，找到能塞进剩余配额的分块，对该请求做 chunked prefill（把一条请求的 prefill 拆成几块、分批送进 forward）。理论计算量到墙钟时间的换算靠预先 profile 拟合。

### 与已有系统的结构差异

| 维度 | 常规 PD 分离 + 外部 KV 存储 | DualPath |
| --- | --- | --- |
| 谁读存储 | 只有 PE 的 SNIC | PE 与 DE 的 SNIC 共同分担 |
| PE 与 DE 之间的流量 | 单向：PE→DE 传完整 KV | 双向：PE→DE 传完整 KV（DE 读路径下只传 miss token 的层 KV），DE→PE 传命中 KV |
| GPU 数据通路 | GDS / CUDA copy engine 直连 | 一律经 CNIC + GPUDirect RDMA |
| 调度目标 | 平衡 GPU 负载 | 同时平衡 token 数、磁盘读队列、读路径 |

## 主要结果

实验台：8×Hopper GPU/节点、8×400 Gbps CNIC + 1×400 Gbps SNIC、InfiniBand、计算网与存储网物理隔离、3FS 无 DRAM 缓存。三个模型（DS 660B、DS 27B、Qwen 32B），三份各 500 条的生产 coding agent trace（32K/48K/64K 上限）。默认 P/D 为 DS 660B 2P4D、Qwen 32B 1P2D、DS 27B 1P1D（1P1D 指每侧一个节点）。指标：JCT=整任务完成时间，TTFT=首 token 时延，TTST=第二 token 时延，TPOT=每 token 时延，APS=每秒到达的 agent 数，MAL=最大 agent 上下文长度。基线 Basic 是未改动的自研框架；Oracle 建立在 DualPath 之上，屏蔽全部磁盘读、D2H/H2D 与跨 PD 传输，代表零 I/O 开销下的性能上界（即 JCT 下界）。

**1. 离线 rollout：越大批、越长上下文收益越大，且接近零 I/O 上界。** DS 660B 上相对 Basic 最多 **1.87×**，原文只写「demonstrates performance with Oracle」并称 KV-Cache I/O 基本被消除，没有给 660B 与 Oracle 的具体差距数字（Figure 7）。DS 27B 最多 **1.78×**，但仍比 Oracle 慢 1.09–1.85×，论文归因于 1P1D 下可用的存储带宽有限（§7.3、Figure 8）。

**2. 在线服务：容量提升明显，TPOT/TTST 不变差。** SLO 为 TTFT ≤ 4 s、TPOT ≤ 50 ms。达到 SLO 的 APS 容量为 DS 27B 1.67×、DS 660B 2.25×；均值口径下 TTST 与 TPOT 与 Basic 相当，即双路径没有给解码引入额外开销。TTFT 分解显示 Basic 的排队时间随 APS 迅速增长，而 DualPath 各分量稳定（Figure 12 左）。小模型（27B）上 Basic 与 DualPath 的 TPOT 都显著高于 Oracle，论文归因于基础 PD 传输开销，留作后续。

**3. 消融：双路径贡献最大，调度再补一刀**（DS 660B、64K、1024/2048 agents，Figure 12 右）。以 Basic 为基准的累计 JCT 降幅：

| 配置 | 平均 JCT 降幅 | 换算吞吐 |
| --- | --- | --- |
| + 分层 prefill | 17.21% | 约 1.21× |
| + 双路径加载 | 38.19% | 约 1.62× |
| + 调度 | 45.62% | 约 1.84× |

「换算吞吐」为本笔记按 $1/(1-\text{降幅})$ 复算，与正文「最多 1.87×」同量级。

**4. 调度确实在平衡，而不只是换个顺序。** 存储网卡流量的 Max/Avg 从轮询的 1.528 降到 1.184（正文写作 1.53→1.18）；注意力层执行时间的 Max/Avg 在任务前 5% 低至 1.06，减少等同步的气泡。论文说明任务后段系统欠载，比值失去意义，故不展示尾部（Figure 13、14）。

**5. P/D 比例与追加长度的敏感性验证了瓶颈就在存储带宽。** DS 27B 三种比例下平均 1.64×（最高 2.46×）；关键现象是 Basic 1P1D ≈ Basic 1P2D、DualPath 1P1D ≈ Basic 2P1D、DualPath 2P1D ≈ DualPath 1P2D——每一对「可用存储带宽相同」的配置性能就相同（Figure 8）。追加长度放大后 Basic 逐渐追上，说明那时瓶颈已转为 GPU 计算；在 x1–x3 各档上 DualPath 相对 Basic 为 1.82–1.99×（Figure 9）。

**6. 千卡规模近线性。** 最多 1152 GPU 的在线/离线实验（Table 3）：

| 场景 | 配置 | JCT | TTFT | TTST | TPOT |
| --- | --- | --- | --- | --- | --- |
| 离线 | 2P4D，2K agents | 3,167 s | – | – | – |
| 离线 | 48P96D，48K agents | 3,201 s | – | – | – |
| 在线 | 2P4D，0.4 APS | – | 1.739 s | 0.228 s | 0.039 s |
| 在线 | 44P88D，8.8 APS | – | 1.847 s | 0.194 s | 0.036 s |

在线规模放大 22×（0.4→8.8 APS）而延迟基本持平；离线 JCT 从 3,167 s 到 3,201 s，接近线性。调度器 CPU 占用始终低于 10 核。论文同时承认：由于没有为大规模单独调优并行度与 P/D 比，这组实验**没有**显示出相对「等成本的小规模单元堆叠」的额外收益。

## 边界与局限

作者承认的：

- 大规模实验未做并行度／P/D 比的精细调优，因而没有证明大集群本身的额外收益；作者把「自适应并行度、模拟器、在线调整」列为未来工作。
- 调度仍有提升空间，期望在大规模下拿到更低的 TTFT 分位数。
- 读路径目前是「整请求二选一」，拆请求两侧并读留作未来工作。
- DE buffer 额外占用 DRAM 与 CNIC 带宽（多一次 H2D），是刻意的取舍。
- 真实环境中的工作集分析做不了：评测假设零到达间隔、零工具调用延迟；若 JCT 放大 $r$ 倍，工作集会放大 $r^2$、成本放大 $r^3$，资源不够。

读者判断的：

- **基线不可公开复现**：Basic 是自研框架的未改动版本，SGL(MC) 与 DualPath 的比较被作者自己判定为不公平（实现差异），读者无法独立验证 1.87× 的绝对幅度，只能接受其相对关系。
- **单集群单网络形态**：结论建立在 InfiniBand + 物理隔离双网络 + 3FS 且存储无 DRAM 缓存的配置上；论文给了 RoCE/Ultra Ethernet 的迁移论证，但未实测。
- **负载覆盖窄**：三份数据集都来自 coding agent 的 bug 修复任务（沙箱 + bash 工具），上下文 ≤64K；论文提到的百万 token 级会话、非 coding 工具型 agent、以及带真实工具延迟的场景都未覆盖。
- **理论边界依赖假设**：原文式 (9) 成立需要 PCIe 拓扑规整、调度均衡、计算网无拥塞；$s\le g$ 与 $M/Bs$ 的取值都来自作者环境，换硬件要重算。
- **次要指标缺失**：论文没有给 P99 TTFT 或错误率/重试率。在线实验的终止条件是「TTFT 超 4 s」或「TTFT 在 150 s 滑窗内相对 30 分钟前波动 <5%（视为稳态）」二者之一，容量取 SLO 拐点，属临界点测量；TPOT/TTST 图还略去了超过 SLO 的数据点，所以 Figure 10 的 TPOT/TTST 面板在超 SLO 后没有点。
- **评测可比性有限**：SGL(MC) 未跑 DS 27B（SGLang 不支持这个缩小版模型），Qwen 32B 上 DualPath 用 DP、而 SGL(MC) 因不支持该模型的 DP attention 改用 TP=8。另外命中长度只按「同一轨迹内」计算、由客户端给出（§A.4），因此 98.7% 不含跨轨迹前缀共享，与 SGL(MC) 由 HiCache/Mooncake Store 内部状态决定的口径也不可比。

## 与其他工作的关系

- **Mooncake / TokenLake**：都是 DRAM 池路线，靠提高 DRAM 命中率缓解 I/O；DualPath 直接面向 SSD 存储层，用 SNIC 负载均衡替代大 DRAM 池，并指出在 RL rollout（DRAM 被训练状态占用）与大工作集在线服务下更合适。论文提到 DualPath 也能与中间层 DRAM 缓存叠加，但收益边际。
- **Strata / KVPR / TailorKV**：都在单条数据路径上做优化（GPU 辅助 I/O + 缓存感知调度、部分重算、分层混合量化）；DualPath 改的是「有几条路径、谁来读」。
- **LayerKV / PrefillOnly**：提供了分层 prefill，是本文的前置组件；DualPath 在它们之上加了双路径与块布局。
- **SGLang HiCache + Mooncake Store + 3FS**：作为可运行的开源对照，但在作者的配置下部分大规模用例直接报错（N/A）。
- **本仓库相关条目**：DeepSeek-V3.2（00133）是本文主力模型与稀疏注意力背景；DeepSeek-V4.1-Flash（00191）的 KV 压缩、DeepSeek-V4（00172）的长上下文优化都是同一条「把 KV 变便宜」的路线，只是分别从模型侧与系统侧下手。
