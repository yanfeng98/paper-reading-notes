# DeepSeek-V2：用 MLA 与 DeepSeekMoE 同时压低训练与推理成本

## 来源信息
| 项目 | 信息 |
| --- | --- |
| 标题 | DeepSeek-V2: A Strong, Economical, and Efficient Mixture-of-Experts Language Model |
| 作者与机构 | DeepSeek-AI 团队署名；首页联系邮箱 `research@deepseek.com`。附录 A 未标共同一作或通讯作者，另称 Huazuo Gao 与 Wangding Zeng 对 MLA 有关键创新 |
| 来源与版本 | [arXiv:2405.04434v5](https://arxiv.org/abs/2405.04434v5)；v1 发布于 2024-05-07，v5 修订于 2024-06-19；分类 `cs.CL; cs.AI` |
| 仓库编号 | 00236 |
| 模型与许可 | 236B 总参数、21B 激活参数、128K 上下文；arXiv 为 `nonexclusive-distrib`，开放权重另受 DeepSeek Model License 约束 |
| 阅读日期 | 2026-11-29 |

## 核心结论
一句话：DeepSeek-V2 把“注意力缓存压缩”和“FFN 稀疏化”结合起来，再配合面向专家并行的路由与训练系统，使一个 236B MoE 模型每 token 只激活 21B 参数，同时取得接近当时一流开源模型的能力。

- **问题**：dense 模型扩大参数后训练更贵；MHA 推理时 KV cache 随层数、头数和序列长度增长，限制 batch 与长上下文吞吐。
- **MLA**：对 K/V 做低秩联合压缩，把位置信息单独走一条解耦 RoPE 通路；推理只缓存压缩潜变量与共享 RoPE key。
- **DeepSeekMoE**：沿用细粒度专家与共享专家隔离；V2 每个 MoE 层存 2 个共享专家和 160 个路由专家，每 token 执行 2 个共享专家和 6 个路由专家。
- **关键结果**：相对 DeepSeek 67B，作者报告训练成本降 42.5%、实际部署 KV cache 降 93.3%、最大生成吞吐提升到 5.76 倍；93.3% 是 MLA 与 6 bit KV 量化的字节口径，5.76× 是 FP8、KV 量化与服务条件共同的系统结果。
- **定位**：这是一篇“新注意力机制 + 已采用 MoE 架构 + 完整训练/对齐实践”的技术报告，不是只在理论上证明稀疏化，也不是所有基准都第一。

## 问题
### 1. 训练侧：扩大容量不等于能负担计算
Dense Transformer 的每 token 计算量随总参数增长。MoE 允许把容量放进大量专家、每 token 只选少数专家，但传统 MoE 也有两个具体问题：

1. 专家较粗时，不同专家容易学到重复知识，专用化不充分；
2. 专家并行把 token 发到多台设备，若一个 token 选中很多远端专家，all-to-all 通信可能吞掉稀疏计算节省。

DeepSeek-V2 因此不是简单“把 dense 换成 MoE”，而是同时改注意力、FFN 路由和并行策略。

### 2. 推理侧：KV cache 是内存与带宽瓶颈
MHA 每层为每个 token 缓存所有头的 K 和 V。序列越长、层数越多，缓存越大；解码每步都要读取它，因而即使 FLOPs 不高，也可能受内存带宽限制。

GQA/MQA 让多个 query 头共享少量 K/V，缩小缓存，但原文 Appendix D.1 的 7B 对照中，MHA 在 BBH、MMLU、C-Eval、CMMLU 上均高于 GQA/MQA。三个模型均训练 1.33T token，除注意力外架构相同，并通过调层数对齐到约 7B。本文想保留 MHA 的表达能力，同时把缓存压到接近 GQA 的规模。

### 3. 本文成立的前提
- 预训练使用 8.1T token 的中英文多来源语料，不是小模型上的机制玩具实验；
- 训练依赖 H800 集群、HAI-LLM、16 路 pipeline、8 路 expert parallel 和 ZeRO-1；
- 42.5% 训练成本与 5.76 倍吞吐是相对 DeepSeek 67B 的实际系统比较，不是只替换一个模块的严格等算力消融；
- 128K 来自 4K 预训练后的 YaRN 扩展，长上下文证据主要是 NIAH。

## 核心想法
### MLA：缓存“足够重建 K/V 的信息”，而不是缓存重建后的 K/V
设 hidden 是 5120 维、128 头、每头 128 维。MHA 每层要存 $2\times128\times128=32768$ 个 cache 元素；MLA 先压到 512 维潜变量，再额外存 64 维 RoPE key，每层只存 576 个元素。

关键不只是“降维”，还包括**把投影吸收到相邻线性层**：内容 K/V 可以从缓存潜变量重建，但推理时不必真的逐 token 重建；RoPE 若直接作用在压缩 K 上，会让位置相关矩阵卡在两次投影之间，破坏吸收，所以必须拆出独立的 RoPE 通道。

### DeepSeekMoE：把“常见知识”和“专门知识”分开
- **共享专家**始终运行，承接跨 token 通用的模式；
- **路由专家**按 token 选择，追求更细的知识专用化；
- 细粒度专家增加组合灵活性，但也放大路由与通信成本，因此 V2 限制每个 token 最多发往 3 台设备，并显式平衡专家、设备和通信负载。

### 一个 token 的完整路径
1. block 输入先经 RMSNorm；作为 MLA 输入的 $\mathbf{h}_t$ 同时产生 query 潜变量 $\mathbf{c}_t^Q$ 与 KV 潜变量 $\mathbf{c}_t^{KV}$；
2. query 分为内容通道与 RoPE 通道，key 也分为内容通道与共享 RoPE key，value 只有内容通道；
3. 注意力投影输出为 Eq (19) 的 $\mathbf{u}_t$；Figure 2 的 pre-norm block 将其与 block 输入残差相加，再经 RMSNorm 后进入 FFN（Eq (20) 复用 $\mathbf{u}_t$ 表示该 FFN 输入）；
4. router 按设备内最高专家亲和度选最多 3 台设备，再在这些设备上选 6 个路由专家；
5. 2 个共享专家的输出直接相加，6 个路由专家按 $g_{i,t}$ 加权求和，再加 FFN 残差，得到 $\mathbf{h}'_t$；
6. 推理只把 $\mathbf{c}_t^{KV}$ 和 $\mathbf{k}_t^R$ 放入 KV cache。

## 方法
### 符号表
| 符号 | 含义 | 维度/取值 |
| --- | --- | --- |
| $t,j,i$ | 当前 token、历史 token、注意力头编号 | 整数索引 |
| $d,l,n_h,d_h$ | hidden 维、层数、头数、每头维 | `5120, 60, 128, 128` |
| $\mathbf{h}_t,\mathbf{u}_t,\mathbf{h}'_t$ | $\mathbf{h}_t$ 为注意力输入；$\mathbf{u}_t$ 在 Eq (19) 是注意力投影输出、在 Eq (20) 复用为经注意力残差与 RMSNorm 后的 FFN 输入；$\mathbf{h}'_t$ 为 MoE 输出 | $\mathbb{R}^{5120}$ |
| $d_c,d'_c,d_h^R$ | KV 潜变量、query 潜变量、RoPE 通道维 | `512, 1536, 64` |
| $\mathbf{c}_t^Q,\mathbf{c}_t^{KV}$；$\mathbf{q}_t^C,\mathbf{k}_t^C,\mathbf{v}_t^C$；$\mathbf{q}_{t,i},\mathbf{k}_{t,i},\mathbf{o}_{t,i}$ | query/KV 潜变量、内容 Q/K/V、拼接 Q/K 与头输出 | 潜变量为 $\mathbb{R}^{1536},\mathbb{R}^{512}$；内容 Q/K/V 为 $\mathbb{R}^{128\cdot128}$；拼接 Q/K 为 $\mathbb{R}^{192}$；头输出为 $\mathbb{R}^{128}$ |
| $\mathbf{q}_{t,i}^R,\mathbf{k}_t^R$ | 分头 RoPE query、跨头共享 RoPE key | $\mathbb{R}^{64},\mathbb{R}^{64}$ |
| $W^{Q,K,V,O}$ | MHA 的 query/key/value/output 投影 | $16384\times5120$ 或 $5120\times16384$ |
| $W^{DKV},W^{DQ},W^{UK},W^{UV},W^{UQ}$ | KV/query 降投影与 K/V/query 升投影 | 依次为 $512\times5120,\ 1536\times5120,\ 16384\times512,\ 16384\times512,\ 16384\times1536$ |
| $W^{QR},W^{KR}$ | RoPE query/key 投影 | $8192\times1536,\ 64\times5120$ |
| $N_s,N_r,K_r,D,M,\mathcal{E}_i$；$\operatorname{FFN}^{(s)}_i,\operatorname{FFN}^{(r)}_i$ | 共享/路由专家数、Top-K、设备数/上限、专家集合与专家 FFN | `2, 160, 6, 8, 3`；每层专家分布在 8 台设备；FFN 输入输出 5120、中间维 1536 |
| $\mathbf{e}_i,\mathbf{s}_{i,t},\mathbf{g}_{i,t}$ | 专家中心、token-expert 亲和度、有效门控 | $\mathbf{e}_i$ 维度原文未直接定义；由点积可知与 $\mathbf{u}_t$ 同维 |
| $T,\mathbb{1}(\cdot)$ | 负载损失中的序列 token 数、指示函数 | 整数；条件成立为 1，否则为 0 |
| $f_i,P_i,f'_i,P'_i,f''_i,P''_i$；$\mathcal{L}_{\mathrm{ExpBal}},\mathcal{L}_{\mathrm{DevBal}},\mathcal{L}_{\mathrm{CommBal}}$ | 专家/设备/通信负载统计与三类平衡损失 | 标量，定义见 Eq (23)–(31) |
| $\alpha_1,\alpha_2,\alpha_3$ | 专家、设备、通信平衡损失权重 | `0.003, 0.05, 0.02` |
| $q,G,o_i,\theta,P(Q),\pi_\theta,\pi_{\theta_{old}},\pi_{ref},\mathcal{J}_{GRPO},\mathbb{D}_{KL}$ | RL 问题、组大小、输出、策略参数/分布、当前/旧/参考策略、目标与 KL | 序列级条件概率 $\pi(O\mid q)$；$G$ 取值原文未说明；目标/KL 为标量 |
| $r_i,A_i,\varepsilon,\beta$；$RM_{reasoning},RM_{helpful},RM_{safety},RM_{rule}$ | 奖励、优势、clip/KL 超参与四类奖励模型 | 标量或评分函数；$\varepsilon,\beta$ 与 RM 型号未说明 |
| $c_1,c_2,c_3$ | 人类偏好阶段三个奖励的组合权重 | 具体值原文未说明 |
| $s_{\mathrm{YaRN}},\alpha_{\mathrm{YaRN}},\beta_{\mathrm{YaRN}},\sqrt{t}_{\mathrm{YaRN}}$ | YaRN scale、修正参数与长度缩放因子 | `40, 1, 32`；$\sqrt{t}_{\mathrm{YaRN}}=0.0707\ln s_{\mathrm{YaRN}}+1$ |
### 前置知识：读懂本节所需的背景
- **MHA**：query 与每个历史 key 打分，softmax 后加权 value；所有头的 K/V 都要缓存。下面先复现其最小公式。
- **MoE Top-K**：router 为每个 token 对所有候选专家算亲和度，只保留分数最高的 K 个；未选专家的门控置零。
- **RMSNorm 与 FFN（本笔记补充前置）**：RMSNorm 可写为 $\mathrm{RMSNorm}(x)=x/\sqrt{\mathrm{mean}(x^2)+\epsilon_{\mathrm{norm}}}\odot\gamma_{\mathrm{norm}}$，其中 $\epsilon_{\mathrm{norm}}$ 是数值稳定项、$\gamma_{\mathrm{norm}}$ 是可学习缩放；直觉是按均方根缩放而不引入 BatchNorm 的 batch 统计。FFN 是两层线性投影夹非线性激活；原文 §2 只说默认细节沿用 DeepSeek 67B，未在本文展开。
- **RoPE**：按相对位置旋转 query/key 的某些通道。位置相关旋转若插在固定投影之间，就不能把投影预先吸收掉。
- **GRPO**：不需要与 policy 等大的 critic；同一问题采样一组回答，用组内奖励的均值和标准差构造相对优势。完整目标在下文。
- **YaRN**：通过位置缩放扩展上下文，并修正注意力熵。本文只把 YaRN 作用于承载 RoPE 的共享 key，而不是整个 hidden。
### 1. MHA 基线：缓存为什么昂贵
**原文 Eq (1)–(3)**
```math
\mathbf{q}_t=W^Q\mathbf{h}_t,\qquad
\mathbf{k}_t=W^K\mathbf{h}_t,\qquad
\mathbf{v}_t=W^V\mathbf{h}_t.
```
逐项读法：三个投影把 5120 维 hidden 映射到 128×128 维；$W^Q,W^K,W^V$ 分别产生 query、key、value。推理时 K/V 不能丢，因为后续 token 还要与它们做注意力。
**原文 Eq (7)–(8)**
```math
\mathbf{o}_{t,i}=\sum_{j=1}^{t}\operatorname{Softmax}_{j}
\left(\frac{\mathbf{q}_{t,i}^{\top}\mathbf{k}_{j,i}}{\sqrt{d_h}}\right)\mathbf{v}_{j,i},
\qquad
\mathbf{u}_t=W^O[\mathbf{o}_{t,1};\cdots;\mathbf{o}_{t,n_h}].
```
逐项读法：第 i 个 query 头与所有历史 key 头点积，除以 $\sqrt{d_h}$ 防止分数随维数变大，softmax 后加权对应 value；所有头拼接后再用 $W^O$ 回到 hidden 维。原文 Eq (4)–(6) 只是把 $\mathbf{q}_t,\mathbf{k}_t,\mathbf{v}_t$ 切成头，本笔记用上述索引表达，不重复抄写。
### 2. MLA：联合压缩、解耦 RoPE 与推理吸收
**原文 Eq (9)–(11)**
```math
\mathbf{c}_t^{KV}=W^{DKV}\mathbf{h}_t,\qquad
\mathbf{k}_t^C=W^{UK}\mathbf{c}_t^{KV},\qquad
\mathbf{v}_t^C=W^{UV}\mathbf{c}_t^{KV}.
```
逐项读法：$W^{DKV}$ 把 hidden 压成 512 维共享潜变量；$W^{UK},W^{UV}$ 再把它展开成所有头的内容 K/V。训练时仍可计算完整多头注意力，推理时只缓存 512 维 $\mathbf{c}_t^{KV}$。
内容 K 的分数可写成 $(\mathbf{c}_t^Q)^\top(W^{UQ})^\top W^{UK}\mathbf{c}_j^{KV}$，因此固定乘积 $(W^{UQ})^\top W^{UK}$ 可预先吸收进 query 路径；value 侧的 $W^{UV}$ 可吸收进 $W^O$。这避免每步为全部前缀重建 K/V。Appendix C 写的是吸收进 $W^{UQ}$；§2.1.2 为简化表述写成了 $W^Q$，本笔记按附录的压缩 query 路径解释。
**原文 Eq (12)–(13)**
```math
\mathbf{c}_t^Q=W^{DQ}\mathbf{h}_t,\qquad
\mathbf{q}_t^C=W^{UQ}\mathbf{c}_t^Q.
```
逐项读法：query 也先压到 1536 维再展开，目的是降低训练激活显存；它不进入推理 KV cache，不能算作 cache 压缩来源。
**原文 Eq (14)–(17)**
```math
\begin{aligned}
[\mathbf{q}_{t,1}^R;\cdots;\mathbf{q}_{t,n_h}^R]
&=\mathbf{q}_t^R=\operatorname{RoPE}(W^{QR}\mathbf{c}_t^Q),\\
\mathbf{k}_t^R&=\operatorname{RoPE}(W^{KR}\mathbf{h}_t),\\
\mathbf{q}_{t,i}&=[\mathbf{q}_{t,i}^C;\mathbf{q}_{t,i}^R],\\
\mathbf{k}_{t,i}&=[\mathbf{k}_{t,i}^C;\mathbf{k}_t^R].
\end{aligned}
```
逐项读法：RoPE query 每个头都有 64 维；RoPE key 则是所有头共享的 64 维。内容通道保留可压缩、可吸收的路径，RoPE 通道单独承担位置信息，因此不再需要旋转压缩后的 $\mathbf{k}_t^C$。
**原文 Eq (18)–(19)**
```math
\mathbf{o}_{t,i}=\sum_{j=1}^{t}\operatorname{Softmax}_{j}
\left(\frac{\mathbf{q}_{t,i}^{\top}\mathbf{k}_{j,i}}{\sqrt{d_h+d_h^R}}\right)\mathbf{v}_{j,i}^C,
\qquad
\mathbf{u}_t=W^O[\mathbf{o}_{t,1};\cdots;\mathbf{o}_{t,n_h}].
```
逐项读法：拼接后的 query/key 维度是 128+64，所以缩放分母必须是 $\sqrt{192}$；value 仍只用 128 维内容通道，不带 RoPE。输出投影与 MHA 相同。
**缓存账（本笔记复算，元素数口径）**：V2 每层 MLA 缓存 $512+64=576$ 个元素；同头数 MHA 为 $2\times128\times128=32768$。60 层合计分别为 34,560 与 1,966,080，MLA 为 MHA 的约 1.76%，即少约 98.24%。这**不等于**摘要的“部署 KV cache 减少 93.3%”：后者相对 DeepSeek 67B，按实际字节计，MLA 之外还把 cache 平均量化为 6 bit；FP8 用于权重，不属于 cache 元素压缩。Table 1 还指出，V2 的 cache 元素数相当于仅 2.25 个 GQA group。
Appendix C 的 Eq (37)–(47) 是 Eq (9)–(19) 的完整展开，并用蓝框标出只需缓存的 $\mathbf{c}_t^{KV}$ 与 $\mathbf{k}_t^R$；本笔记不重复抄写这组公式。
### 3. DeepSeekMoE：共享专家、细粒度路由与通信约束
**原文 Eq (20)–(22)**
```math
\begin{aligned}
\mathbf{h}'_t&=\mathbf{u}_t+
\sum_{i=1}^{N_s}\operatorname{FFN}^{(s)}_i(\mathbf{u}_t)+
\sum_{i=1}^{N_r}g_{i,t}\operatorname{FFN}^{(r)}_i(\mathbf{u}_t),\\
g_{i,t}&=\begin{cases}s_{i,t},&s_{i,t}\in\operatorname{Topk}(\{s_{j,t}:1\le j\le N_r\},K_r),\\0,&\text{otherwise},\end{cases}\\
s_{i,t}&=\operatorname{Softmax}_i(\mathbf{u}_t^\top\mathbf{e}_i).
\end{aligned}
```
逐项读法：残差 $\mathbf{u}_t$ 直接保留；2 个共享专家无条件相加；160 个路由专家先对 token 打分，只有 Top-6 保留原始 softmax 分数 $s_{i,t}$，其余乘 0。V2 **没有**在选中专家内重新归一化门控，也不要回填 V3 的 sigmoid/偏置路由。
**Device-limited routing**：每 token 先按设备内最高专家亲和度选最多 3 台设备，再只在这些设备上的专家里选 Top-6。它限制单 token 的发送通信不超过 $M=3$ 台设备；原文称 $M\ge3$ 时性能与无限制 Top-K 大致对齐，但这不是全局严格负载均衡。
**原文 Eq (23)–(25)：专家级平衡**
```math
\mathcal{L}_{\mathrm{ExpBal}}=\alpha_1\sum_{i=1}^{N_r}f_iP_i,\qquad
f_i=\frac{N_r}{K_rT}\sum_{t=1}^{T}\mathbb{1}(\text{token }t\text{ 选中专家 }i),\qquad
P_i=\frac{1}{T}\sum_{t=1}^{T}s_{i,t}.
```
逐项读法：$f_i$ 是专家 i 被选频率按理想均匀负载缩放，$P_i$ 是平均亲和度；让“常被选中/常被看好”的专家承担更大损失，抑制路由坍塌。理想均匀时 $f_i=1$、$P_i=1/N_r=1/160$，故 $\sum_iP_i=1$，专家级损失为 $\alpha_1=0.003$ 而非 0；它提供的是平衡梯度，不是以零为最优。
**原文 Eq (26)–(28)：设备级平衡**
```math
\mathcal{L}_{\mathrm{DevBal}}=\alpha_2\sum_{i=1}^{D}f'_iP'_i,\qquad
f'_i=\frac{1}{|\mathcal{E}_i|}\sum_{j\in\mathcal{E}_i}f_j,\qquad
P'_i=\sum_{j\in\mathcal{E}_i}P_j.
```
逐项读法：先把设备内专家的实测选中频率取平均，再把设备内所有专家的平均亲和度相加；两项相乘鼓励每台设备的计算量接近，而不只是单个专家不坍塌。
**原文 Eq (29)–(31)：通信级平衡**
```math
\mathcal{L}_{\mathrm{CommBal}}=\alpha_3\sum_{i=1}^{D}f''_iP''_i,\qquad
f''_i=\frac{D}{MT}\sum_{t=1}^{T}\mathbb{1}(\text{token }t\text{ 被发往设备 }i),\qquad
P''_i=\sum_{j\in\mathcal{E}_i}P_j.
```
逐项读法：$f''_i$ 是设备 i 收到 token 的频率按“每台设备平均收到 M 份 hidden”缩放；它与该设备专家的亲和度总量相乘，抑制某些设备成为接收热点。设备限制约束发送侧，通信损失约束接收侧。
**Token dropping**：训练时每台设备按平均计算预算（capacity factor 1.0）丢弃亲和度最低的 token；约 10% 训练序列中的 token 不丢弃。评测不丢 token。平衡损失是软约束，dropping 是硬截断，两者用途不同。
### 4. 预训练、长上下文与对齐
**模型与训练配置**：60 层、hidden 5120；第一层 dense，其余 59 层为 MoE。每个 MoE 层 2 个共享专家 + 160 个路由专家，专家中间维 1536，Top-6；合计 236B 总参数、21B 激活参数。压缩潜向量后加 RMS Norm，并在潜变量与路由专家中间维这两个宽度瓶颈乘额外缩放，以稳定训练。训练不使用 tensor parallelism，并把共享专家计算与 expert-parallel all-to-all 重叠。
语料使用 100K BBPE tokenizer，中文 token 约比英文多 12%。AdamW 使用 $\beta_1=0.9,\beta_2=0.95$、weight decay 0.1、梯度裁剪 1.0；学习率 2K 步 warmup 到 $2.4\times10^{-4}$，在约 60% 与 90% token 处各乘 0.316。batch（序列数）在前 225B token 从 2304 增至 9216，之后固定；预训练序列长 4K、总语料 8.1T token。
**长上下文**：YaRN 只作用于共享 $\mathbf{k}_t^R$，$s_{\mathrm{YaRN}}=40,\alpha_{\mathrm{YaRN}}=1,\beta_{\mathrm{YaRN}}=32$，目标 160K；原文把长度缩放因子记作 $\sqrt{t}$，此处它不是 token 索引，其值为 $\sqrt{t}_{\mathrm{YaRN}}=0.0707\ln s_{\mathrm{YaRN}}+1$。随后以 32K 序列、batch 576 训练 1000 步，再测到 128K。
**SFT**：1.5M 条指令数据，其中 1.2M helpful、0.3M safety；训练 2 epoch，学习率 $5\times10^{-6}$。这些 SFT 数据未混入预训练。
**原文 Eq (32)：GRPO 目标**
```math
\begin{aligned}
\mathcal{J}_{GRPO}(\theta)=\mathbb{E}_{q\sim P(Q),\,\{o_i\}_{i=1}^G\sim\pi_{\theta_{old}}(O\mid q)}
\Bigg[\frac{1}{G}\sum_{i=1}^G\Bigg(&\min\left(
\frac{\pi_\theta(o_i\mid q)}{\pi_{\theta_{old}}(o_i\mid q)}A_i,
\operatorname{clip}\left(\frac{\pi_\theta(o_i\mid q)}{\pi_{\theta_{old}}(o_i\mid q)},1-\varepsilon,1+\varepsilon\right)A_i
\right)\\
&-\beta\mathbb{D}_{KL}(\pi_\theta\Vert\pi_{ref})\Bigg)\Bigg].
\end{aligned}
```
逐项读法：先按旧策略采样，再最大化组内目标。概率比鼓励策略朝高优势回答移动；clip 限制单次更新幅度；KL 拉住参考策略。这里的概率比是**整条输出**的序列概率比，不是逐 token 比值。
**原文 Eq (33)–(34)**
```math
\mathbb{D}_{KL}(\pi_\theta\Vert\pi_{ref})
=\frac{\pi_{ref}(o_i\mid q)}{\pi_\theta(o_i\mid q)}
-\log\frac{\pi_{ref}(o_i\mid q)}{\pi_\theta(o_i\mid q)}-1,
\qquad
A_i=\frac{r_i-\operatorname{mean}(\{r_1,\ldots,r_G\})}
{\operatorname{std}(\{r_1,\ldots,r_G\})}.
```
逐项读法：KL 使用 k3 无偏估计形式；优势把原始奖励减去同组均值、再除同组标准差。高于组内平均的回答得正优势，低于平均得负优势；不需要额外 critic 网络。
**原文 Eq (35)–(36)：两阶段奖励**
```math
r_i=RM_{reasoning}(o_i),
\qquad
r_i=c_1RM_{helpful}(o_i)+c_2RM_{safety}(o_i)+c_3RM_{rule}(o_i).
```
逐项读法：第一阶段只做代码/数学推理对齐；第二阶段把 helpful、safety 与规则奖励线性组合。代码偏好数据来自编译器反馈，数学偏好来自 ground-truth；奖励模型由 Chat (SFT) 初始化，用 point-wise 或 pair-wise 损失训练。推理奖励模型的具体型号、三个系数与 GRPO 超参数原文未说明。
## 主要结果
![Figure 1：左为 MMLU 与激活参数，右为训练成本、部署 KV cache 与最大生成吞吐](./assets/figure1-overview.png)
图 1 来自 arXiv v5；左侧为原图 (a)、右侧为 (b)。右下图“576% of maximum throughput”与正文“5.76 times”是同义表述。效率数字是实际训练/部署系统结果，不是 MLA 单独消融。

**Table 2 数值转写**：共 28 个 benchmark 行，全部保留；省略 Architecture、# Activated Params、# Total Params 三个元数据行；将原 English/Code/Math/Chinese 组标签转为“领域”列，benchmark 行序与模型列序不变；所有模型在作者内部框架共享评测设置；未复现原文粗体/下划线。BPB 越低越好；Qwen1.5 的 CHID `-` 是其 tokenizer 在作者框架中报错。

| 领域 | Benchmark (Metric) | # Shots | DeepSeek 67B | Qwen1.5 72B | Mixtral 8x22B | LLaMA 3 70B | DeepSeek-V2 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| English | Pile-test (BPB) | - | 0.642 | 0.637 | 0.623 | 0.602 | 0.606 |
| English | BBH (EM) | 3-shot | 68.7 | 59.9 | 78.9 | 81.0 | 78.9 |
| English | MMLU (Acc.) | 5-shot | 71.3 | 77.2 | 77.6 | 78.9 | 78.5 |
| English | DROP (F1) | 3-shot | 69.7 | 71.5 | 80.4 | 82.5 | 80.1 |
| English | ARC-Easy (Acc.) | 25-shot | 95.3 | 97.1 | 97.3 | 97.9 | 97.6 |
| English | ARC-Challenge (Acc.) | 25-shot | 86.4 | 92.8 | 91.2 | 93.3 | 92.4 |
| English | HellaSwag (Acc.) | 10-shot | 86.3 | 85.8 | 86.6 | 87.9 | 84.2 |
| English | PIQA (Acc.) | 0-shot | 83.6 | 83.3 | 83.6 | 85.0 | 83.7 |
| English | WinoGrande (Acc.) | 5-shot | 84.9 | 82.4 | 83.7 | 85.7 | 84.9 |
| English | RACE-Middle (Acc.) | 5-shot | 69.9 | 63.4 | 73.3 | 73.3 | 73.1 |
| English | RACE-High (Acc.) | 5-shot | 50.7 | 47.0 | 56.7 | 57.9 | 52.7 |
| English | TriviaQA (EM) | 5-shot | 78.9 | 73.1 | 82.1 | 81.6 | 79.9 |
| English | NaturalQuestions (EM) | 5-shot | 36.6 | 35.6 | 39.6 | 40.2 | 38.7 |
| English | AGIEval (Acc.) | 0-shot | 41.3 | 64.4 | 43.4 | 49.8 | 51.2 |
| Code | HumanEval (Pass@1) | 0-shot | 45.1 | 43.9 | 53.1 | 48.2 | 48.8 |
| Code | MBPP (Pass@1) | 3-shot | 57.4 | 53.6 | 64.2 | 68.6 | 66.6 |
| Code | CRUXEval-I (Acc.) | 2-shot | 42.5 | 44.3 | 52.4 | 49.4 | 52.8 |
| Code | CRUXEval-O (Acc.) | 2-shot | 41.0 | 42.3 | 52.8 | 54.3 | 49.8 |
| Math | GSM8K (EM) | 8-shot | 63.4 | 77.9 | 80.3 | 83.0 | 79.2 |
| Math | MATH (EM) | 4-shot | 18.7 | 41.4 | 42.5 | 42.2 | 43.6 |
| Math | CMath (EM) | 3-shot | 63.0 | 77.8 | 72.3 | 73.9 | 78.7 |
| Chinese | CLUEWSC (EM) | 5-shot | 81.0 | 80.5 | 77.5 | 78.3 | 82.2 |
| Chinese | C-Eval (Acc.) | 5-shot | 66.1 | 83.7 | 59.6 | 67.5 | 81.7 |
| Chinese | CMMLU (Acc.) | 5-shot | 70.8 | 84.3 | 60.0 | 69.3 | 84.0 |
| Chinese | CMRC (EM) | 1-shot | 73.4 | 66.6 | 73.1 | 73.3 | 77.5 |
| Chinese | C3 (Acc.) | 0-shot | 75.3 | 78.2 | 71.4 | 74.0 | 77.4 |
| Chinese | CHID (Acc.) | 0-shot | 92.1 | - | 57.0 | 83.2 | 92.7 |
| Chinese | CCPM (Acc.) | 0-shot | 88.5 | 88.1 | 61.0 | 68.1 | 93.1 |

- **能力**：V2 以 21B 激活参数取得 MMLU 78.5、C-Eval 81.7、CMMLU 84.0；相对 DeepSeek 67B 提升明显，但并非全面领先——LLaMA 3 的 BBH 81.0、HellaSwag 87.9 更高，Qwen1.5 的中文多学科选择题更好。原文把差距小于 0.3 视为同档。
- **MLA 的机制证据**：Appendix D.1 的三个 7B 模型均训练 1.33T token；Appendix D.2 的小模型对训练 1.33T、大模型对训练 420B，且每对除注意力外架构相同。两个约 16B MoE 对照中，MLA cache 为 MHA 的约 14%，BBH/MMLU/CMMLU 提升，但小模型 C-Eval 从 51.6 降到 50.9；两个约 250B MoE 对照中，cache 为约 4%，四项均提升。因此“更强”是有边界的结果，不是所有设置都成立。
- **训练与部署效率**：每 1T token，DeepSeek 67B 需 300.6K GPU 小时，V2 需 172.8K，节省 42.5%；8×H800 单节点部署 V2，按实际 DeepSeek 67B 服务的 prompt/generation 长度分布评测，生成吞吐超过 50K token/s、输入吞吐超过 100K token/s，最大生成吞吐为 DeepSeek 67B 的 5.76 倍。
- **对齐**：Chat (SFT)→Chat (RL) 的 HumanEval 76.8→81.1（0-shot）、LiveCodeBench 28.7→32.5（0-shot，题目区间 2023-09-01—2024-04-01；Figure 5 纵轴标 Pass@1）、GSM8K 90.8→92.2（8-shot）、MATH 52.7→53.9（4-shot）；本笔记复算分别为 +4.3、+3.8、+1.4、+1.2 个百分点。MT-Bench 8.62→8.97，AlpacaEval 2.0 length-controlled win rate 30.0→38.9；AlignBench 7.74→7.91，judge 为 GPT-4-0613。
- **反例与代价**：RL 后 BBH 81.3→79.7、C-Eval 80.9→78.0，体现 alignment tax；128K 扩展只在 32K 序列上训练，长上下文评测主要是预训练扩展阶段的 Base NIAH，不能外推为所有长上下文任务都已验证。

![Figure 2：DeepSeek-V2 的 Transformer block、MLA 与 DeepSeekMoE 总览](./assets/figure2-architecture.png)
图 2 来自 arXiv v5。虚线框表示一个 block 重复 L 层；MLA 的缓存潜变量与 RoPE key 被标为推理时缓存，MoE 区区分共享专家和路由专家。

## 边界与局限
### 作者明确承认
- 预训练后知识不会持续更新，可能给出非事实建议或产生幻觉；
- 数据以中英文为主，其他语言能力需谨慎；
- 论文所述的 2024 版本只支持文本，多模态是未来方向；
- 人类偏好对齐可能损伤部分标准基准，作者称只能取得可容忍的折中（原文为 a tolerable trade-off）。

### 读者根据证据补充
- 21B 是激活参数，不是部署显存；236B 总参数、专家权重和 all-to-all 通信仍然存在；
- 42.5% 成本与 5.76 倍吞吐是相对 DeepSeek 67B 的系统结果，不能把全部收益归因于 MLA 或 MoE 单一模块；
- 主表来自作者内部评测框架，未给温度、解码方式、平均/重复次数、方差/置信区间与统一输出上限；开放基准分数不等于独立复现；
- online RL 优于 offline RL 只有定性陈述，没有对照表、样本量或消融，证据强度有限。

## 与其他工作的关系
- **MLA 是本文提出的核心机制**；本仓库 [DeepSeek-V3 笔记](../2412.19437-v2-deepseek-v3/note.md) 也使用 MLA，但 V3 的 gating 已改为 sigmoid，并加入偏置路由，不能混为 V2 配置。
- **DeepSeekMoE 不是 V2 首创**：V2 明确沿用 Dai et al. 的 [DeepSeekMoE](https://arxiv.org/abs/2401.06066)，本文增量主要是 device-limited routing、三类平衡损失与 token dropping。
- **GRPO 来自 DeepSeekMath**；V2 的贡献是两阶段奖励与大规模在线对齐工程，而非新的 RL 算法。
- **YaRN 是外部扩展方法**；本文针对 MLA 只缩放共享 RoPE key，并调整注意力熵因子。
