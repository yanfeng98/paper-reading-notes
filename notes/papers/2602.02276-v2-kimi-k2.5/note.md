# Kimi K2.5: Visual Agentic Intelligence

## 来源信息

| 项 | 内容 |
| --- | --- |
| 标题 | Kimi K2.5: Visual Agentic Intelligence（Technical Report of Kimi K2.5） |
| 作者 | Kimi Team（arXiv 提交人 Yulun Du；附录 A 按姓氏字母序列出全部作者） |
| 机构 | Kimi Team（论文无 affiliation 行；checkpoint 发布于 Hugging Face `moonshotai` 组织） |
| 来源 | [arXiv:2602.02276v2](https://arxiv.org/abs/2602.02276v2)（cs.CL; cs.AI; cs.LG），v2 日期 2026-08-07，CC BY-NC-ND 4.0 |
| 版本 | v1 2026-02-02 → v2 2026-08-07；本笔记基于 v2，论文未说明 v2 相对 v1 的改动 |
| 阅读日期 | 2026-10-05 |

---

## 核心结论

一句话：**K2.5 = Kimi K2（1T MoE 语言底座）+ 原生多模态（MoonViT-3D，约 15T 图文混合 token 联合预训练）+ Agent Swarm（用 PARL 训练并行多智能体编排）**；论文的两个主张是「文本与视觉联合优化让两个模态互相增强」和「并行编排把任务复杂度从线性串行变为并行处理」。

- **解决什么问题**：串行 agent（思考→调工具→再思考）同时撞上延迟墙与上下文墙；把视觉当事后插件注入会打断已成型的语言表征；预训练好的 VLM 不会自发调用视觉工具。
- **核心想法**：固定视觉-文本 token 总预算时，**早期融合 + 较低视觉比例**（消融最低一档 10%:90%）优于「后期注入 + 高比例」；后训练只用纯文本 SFT 点亮视觉工具使用（zero-vision SFT），再按**能力**而非模态组织联合多模态 RL；编排层用一个可训练 orchestrator 调度一组冻结 subagent。
- **怎么做到**：PARL 奖励 = 任务结果分 + 子代理实例化奖励 + 子任务完成率奖励（后两项系数退火到 0）；预算按 **critical steps**（关键路径式步数）而非总步数计，使「有效并行、缩短最长分支」才被激励。
- **关键结果**：BrowseComp 60.6→**78.4**（超过 GPT-5.2 Pro 的 77.9）、WideSearch 72.7→**79.0**，达到同一目标 Item-F1 的墙钟时间最多省 **4.5×**；视觉/文档/长视频多项全表最优（OCRBench 92.3、InfoVQA 92.6、LVBench 75.9、LongVideoBench 79.8、HLE w/ tools 50.2）。
- **定位**：视觉与 agentic 搜索是强项；编码与纯推理只是「接近」Claude/GPT/Gemini，编码榜无一项最优。开源的是后训练 checkpoint，不是训练过程。

---

## 问题

### 串行 agent 的两堵墙

现有 agentic 模型（含 Kimi K2-Thinking）本质是**串行**执行「思考→调工具→再思考」。单次任务可以跑到几百步，但**推理时间随步数线性增长**：任务越复杂（大量信息搜集、多分支推理），延迟越不可接受；同时上下文不断累积，单个 agent 的推理深度与工具调用预算被逐步耗尽。§3 开头把问题定义为：任务复杂度与异构性上来之后，串行范式同时撞上**延迟墙**和**上下文墙**。

### 已有上下文管理都是「反应式」的

§5.2 末给出一个有用的视角：Hide-Tool-Result、Summary、Discard-all 这类手段都在上下文**溢出之后**才压缩或丢弃历史，属于反应式管理，代价是牺牲结构信息与中间推理。K2.5 想做的是**主动式上下文管理**——context sharding 而非 context truncation：长任务被拆成语义隔离的并行子任务，每个 subagent 只持有自己的局部上下文，只有任务相关输出回传 orchestrator。

### 多模态「后融合」的代价

主流做法是把视觉当作语言能力之上的**事后插件**（late fusion，训练后段按 50%+ 比例注入视觉 token）。K2.5 的消融（Table 1、附录 B.1）给出相反观察：固定总 token 预算时，早期、低比例的融合反而最强；晚融合在视觉数据刚引入时会出现文本能力的 **"dip-and-recover"**（先掉后恢复），作者解释为模态域漂移打断了已经成型的语言表征空间。

### 视觉工具的冷启动

预训练好的 VLM 不会自发做视觉工具调用；而人工标注或提示工程构造的视觉 CoT 数据多样性差，基本局限于裁剪、旋转、翻转这类原始操作。这构成后训练的第一个问题：怎样在没有高质量视觉轨迹的情况下把视觉推理「点亮」。

### 本文的设定与前提

- 底座是已经训好的 Kimi K2，不是从零开始的语言模型；
- 视觉与文本在**预训练阶段**就共享一个表征空间（约 15T 图文 token），后训练才有资格只给纯文本数据。

---

## 核心想法

### 一句话

不改底座架构、不从零训视觉编码器，而是换三个「配方」：什么时候把视觉混进来、后训练按什么维度分域、以及把并行拆解本身变成可训练的动作（RL 目标本身也有改动，见方法节 Eq (1)）。

### 直觉一：早混比晚混好，因为表征空间还没定型

late fusion 先在纯文本上把语言能力训好，再在后段注入 50%+ 的视觉 token。K2.5 的消融显示，视觉数据一进来，文本三项在 Mid/Late 配置上先掉再恢复（"dip-and-recover"）；Early（10:90）曲线最平稳。作者的解释是域漂移打断了已成型表征。换句话说：**表征空间的「地基」一旦按纯文本浇好，再掺另一个模态就要付重建成本**。全程恒定比例混合，代价是训练早期就要为视觉付算力，收益是没有这次重建。

至于「低比例」，消融里 10:90 在六项能力上五项最高（文本推理 58.5 略低于 Mid 的 58.6），作者据此说「视觉比例本身影响很小」，真正起作用的是**注入时点**。这点证据强度有限（见后文），但方向明确：不必为了视觉能力把视觉 token 堆到 50%。

### 直觉二：zero-vision SFT 能成立，靠预训练已经对齐

后训练 SFT 阶段不放任何人工视觉轨迹，全部用纯文本数据；视觉操作通过 IPython 里的程序化操作代理完成（如用二值化估计物体尺寸、计数），相当于把裁剪/旋转这类专用视觉工具泛化成通用代码操作。作者的观察是：纯文本 SFT 就足以「点亮」视觉推理与工具使用，随后接视觉 RL，MMMU-Pro、MathVision、CharXiv(RQ)、OCRBench 一路上升（Figure 2）；反过来，「文本+视觉」混合 SFT 在视觉 agentic 任务上更差。

成立的前提被作者写得很清楚：联合预训练已经建立了图文对齐，能力可以自然跨模态泛化。也就是说，zero-vision SFT 不是「文本数据更万能」，而是「对齐已经在预训练里付过费，后训练不必再付一次」。

### 直觉三：并行不会自发出现，得塑形，还得防刷

把任务交给 orchestrator 自由决定「自己干还是开 subagent」，RL 会收敛到最省事的局部最优：**serial collapse**，永远单 agent 干活。所以 PARL 在结果奖励之外加两项——鼓励实例化的 $r_{\text{parallel}}$ 与鼓励把子任务做完的 $r_{\text{finish}}$。但只鼓励并行又会诱导另一种奖励黑客：**spurious parallelism**，疯狂 spawn 但不做有意义的分解。两项辅助奖励都随训练退火到 0，最终只优化任务结果。

真正让「并行必须有用」的是资源口径：预算按 critical steps 而不是总步数计。开一堆子任务但最长分支没变短，关键路径不变，收益接近零；只有**均衡的分解**才真正缩短关键路径。

### 与已有做法的区别

| 环节 | 常见做法 | K2.5 的做法 |
| --- | --- | --- |
| 视觉融合 | 后段注入、50%+ 视觉比例 | 全程恒定比例、早期注入、视觉占比低 |
| 视觉后训练 | 人工视觉 CoT / 专用视觉工具轨迹 | zero-vision SFT + 程序化视觉操作 |
| 多模态 RL 分域 | 按输入模态分域 | 按能力分域，每个域专家同时吃文本与多模态 |
| 多智能体训练 | 端到端共优化所有 agent | 只训 orchestrator，subagent 冻结 |
| 并行资源口径 | 总步数 / 总 token | critical steps（关键路径） |

### 一个走通的账

WideSearch 上「达到同一目标 Item-F1」的墙钟时间：目标从 30% 抬到 70% 时，单 agent 从约 1.7× 涨到约 7.2×，Agent Swarm 维持在 0.6×~1.6×，图上标注的节省倍数为 ×3.0/×3.0/×3.2/×3.7/×4.5。BrowseComp 上以步数为横轴时，达到 75% 准确率约需 200 步（Swarm）对约 780 步（Discard-all），约 3.8×。

两个账说的是同一件事：收益不在「并行让单步更快」，而在**相同质量下把关键路径压短**。视频侧的 4× 时间压缩是同一逻辑的另一半——MoonViT-3D 把最多 4 个连续帧打包成一个时空体积、过 projector 前做轻量时间池化，于是同一上下文窗口能装 4× 长的视频。

### 代价

- **credit assignment 变粗**：只训 orchestrator，subagent 的好坏只能通过「任务成不成」间接体现，冻结策略的能力上限就是整套系统的上限。
- **辅助奖励必须退火**：$\lambda_1,\lambda_2\to0$ 是设计的一部分，不退火最终策略会被代理指标带偏。
- **上下文分片有信息损失**：子任务之间本可以互相启发的线索被隔离在各自局部上下文里，只能靠 orchestrator 汇总。

---

## 方法

### 符号表

| 符号 | 含义 | 维度 / 取值 |
| --- | --- | --- |
| $x$ | 一个任务或问题 | — |
| $y$、$y_j$ | 任务输出/轨迹；式 (1) 中 $y_j$ 为第 $j$ 条采样回复 | — |
| $K$ | 每个问题采样的回复条数 | 原文未给数值 |
| $N$ | 式 (1) 的归一化分母，$N=\sum_{i=1}^{K}\lvert y_i\rvert$（batch 内生成 token 总数） | 正整数 |
| $i,j$ | 下标：$j$ 为回复序号，$i$ 为 token 位置（critical steps 中 $i$ 为 subagent 序号） | $i=1,\dots,\lvert y_j\rvert$ |
| $y_j^{i}$、$y_j^{0:i}$ | 第 $j$ 条回复的第 $i$ 个 token、其之前的 token 前缀 | — |
| $\pi_\theta$、$\pi_{\mathrm{old}}$ | 当前策略（参数 $\theta$）、采样时的旧策略 | — |
| $\rho_{j,i}$ | 式 (1) 的 token 级重要性比 $\pi_\theta(y_j^i\mid x,y_j^{0:i})/\pi_{\mathrm{old}}(y_j^i\mid x,y_j^{0:i})$（本笔记为简写引入，原文直接把比值写在式内） | $>0$ |
| $\hat A_t$、$\hat A_i$ | 前置知识中 PPO 的 token 级 advantage、GRPO 第 $i$ 条回复的组内标准化 advantage | 标量 |
| $\epsilon$ | PPO clip 的幅度 | 标量，PPO 常用 0.2 |
| $G$ | GRPO 每题采样数（对应本篇的 $K$） | 正整数 |
| $g_i(x)$ | MoE 门控给第 $i$ 个路由专家的权重 | 标量 |
| $\alpha,\beta$ | 式 (1) 的 clip 参数：公式里作用在比值上，正文又描述为 log-ratio 的允许区间 $[\alpha,\beta]$（见下文） | 原文只给 $\alpha,\beta>0$，未给数值 |
| $r(x,y)$ | 任务级奖励 | 标量 |
| $\bar r(x)$ | 同一问题 $K$ 条回复的平均奖励（组内基线） | 标量 |
| $\tau$ | log-ratio 平方惩罚的系数 | 原文只给 $\tau>0$，未给数值 |
| $\mathcal{D}$ | RL 的问题分布 | — |
| $r_{\mathrm{PARL}}$ | PARL 总奖励 | 标量 |
| $r_{\text{perf}}$ | 任务级结果奖励（主目标，不参与退火） | 标量 |
| $r_{\text{parallel}}$ | 子代理实例化奖励 | 标量 |
| $r_{\text{finish}}$ | 子任务完成率奖励 | 标量 |
| $\lambda_1,\lambda_2$ | 上两项奖励的系数，训练中退火到 0 | $>0$ |
| $t$ | 两处复用：critical steps 的阶段序号；Toggle 的训练迭代序号 | — |
| $T$ | 一个任务被分解的阶段数 | — |
| $S_{\mathrm{main}}^{(t)}$ | 主 agent 在第 $t$ 阶段自身的步数 | 通常为 1 |
| $S_{\mathrm{sub},i}^{(t)}$ | 第 $t$ 阶段第 $i$ 个 subagent 的步数 | — |
| $\mathrm{CriticalSteps}$ | 按关键路径累计的步数 | 预算与评测口径 |
| $\mathrm{budget}(x)$ | 式 (2) 给出的每题 token 预算 | 训练开始时固定 |
| $\rho$ | 式 (2) 取分位数的分位点 | 原文未给数值 |
| $\lambda$ | Toggle 中触发预算约束的平均正确率阈值 | 原文未给数值 |
| $m$ | Toggle 两种模式的切换间隔（迭代数） | 原文未给数值 |
| $\tilde r(x,y)$ | Toggle 实际用于训练的奖励 | 标量 |
| $\mathbb{I}\{\cdot\}$ | 指示函数：条件成立取 1，否则取 0 | $\{0,1\}$ |

### 前置知识：读懂本节所需的背景

以下六条都是本节直接调用、但本篇没有从头定义的外部机制，均为**本笔记补充（前置）**；出处写在括号里，前作只解释到够读懂本节为止。

**① K2 底座：MLA + DeepSeekMoE**（K2 报告 arXiv:2507.20534 §2.3；本篇 §4.1 只列数字）。MoE 层 = 1 个所有 token 都经过的共享专家 + 384 个路由专家里按门控取 top-8：
```math
y=\mathrm{Expert}_{\text{shared}}(x)+\sum_{i\in\mathrm{Top8}(g(x))}g_i(x)\,\mathrm{Expert}_i(x)
```
总参数 1.04T、每 token 激活 32B（报告表 2 为 32.6B），61 层、hidden 7168、专家 hidden 2048、64 个注意力头；稀疏度 $384/8=48$ 就是本篇说的 "sparsity of 48"。MLA（Multi-head Latent Attention）把每层每 token 的 K/V 压成一个低秩潜向量（另加一份不压缩的 RoPE key）再缓存，长上下文时 KV cache 远小于缓存完整 K/V。直觉：专家「多而每次只开 8 个」用参数换容量、几乎不加 FLOPs；MLA 用低秩缓存换上下文长度——agent 的长轨迹靠这两点才跑得动。

**② MuonClip / QK-Clip**（K2 报告 §2.1；本篇 §4.1、§4.4.2 只提名字）。Muon 对动量矩阵做 Newton–Schulz 正交化得到更新方向（替代 Adam 的二阶矩，token 效率更高），代价是注意力 logit 容易爆炸；QK-Clip 在每个 step 更新后按头检查本 batch 的最大 logit $S^h_{\max}$，超过阈值 $\tau$ 就把该头非共享的 q/k 分量乘 $\sqrt{\gamma_h}$、query 的 RoPE 分量乘 $\gamma_h$（key 的共享 RoPE 分量不动），其中 $\gamma_h=\min(1,\tau/S^h_{\max})$。它不改当前步的前反向，只抑制权重继续增长。K2.5 的预训练与 RL 都沿用这套优化器，没有更换。

**③ 视觉编码器：SigLIP → MoonViT → patch n' pack**（本篇 §4.2/§4.3）。SigLIP 用图文对的 sigmoid 对比损失预训练：每个图文对独立判「匹配/不匹配」，不做 batch 内 softmax，得到对齐的图文表征；MoonViT-3D 从 SigLIP-SO-400M 初始化。**native-resolution** 指原图直接切 patch、不缩放也不切子图再拼；**patch n' pack**（NaViT）指把这些 patch 展平后按图拼进同一条 1D 序列一起前向，于是不同分辨率/宽高比的图可以同批训练，序列长度随图像内容变长而不是固定 224/336。MoonViT-3D 把这一思想推到时间维：最多 4 个连续帧的 patch 拼进同一序列、共用一套时空注意力，投影前再做时间池化，得到 4× 压缩。注意本篇 ViT 阶段只用 caption 交叉熵，不再用 SigLIP 的对比损失（§4.3）。

**④ Agent Swarm 的两个角色**（本篇 §3）。orchestrator 是可训练的主控策略，动作 = 普通工具调用（§3 图中为 search / browser）+ `create_subagent(name, system_prompt)` + `assign_task(agent, prompt)`；subagent 从固定的中间 checkpoint 实例化后**冻结**。冻结的含义是：subagent 生成的 token 不属于 orchestrator 的策略分布，因此被排除在优化目标之外；它们的输出被拼进 orchestrator 的上下文，和一次 search 的返回同属「环境观测」。梯度只落在「派谁、派什么、何时汇总」上，subagent 执行得好不好只通过最终结果间接体现。

**⑤ RL 的两种裁法：PPO vs 本篇**（通用背景；本篇改动见 §4.4.2）。PPO 对 token 级比值 $\rho_t=\pi_\theta/\pi_{\mathrm{old}}$ 用（最大化形式）
```math
L^{\mathrm{PPO}}=\mathbb{E}\Big[\min\big(\rho_t\hat A_t,\ \mathrm{clip}(\rho_t,1-\epsilon,1+\epsilon)\,\hat A_t\big)\Big]
```
$\min$ 的作用是悲观：$\hat A_t>0$ 时只裁上界、$\hat A_t<0$ 时只裁下界，所以「裁不裁」取决于 advantage 符号，越界后梯度也不一定为零（min 可能选中未裁的那一项）。GRPO 去掉 critic，对同一问题采 $G$ 条回复，用组内标准化奖励当基线：$\hat A_i=\big(r_i-\mathrm{mean}(r_{1:G})\big)/\mathrm{std}(r_{1:G})$。本篇 Eq (1) 借的是组内均值基线这一半（没有除标准差），裁法则换成不看 advantage 符号的双侧梯度掩码（细节见下文）。

**⑥ critical steps 为什么取 max**（本篇 §3）。一组并行子任务之间有同步屏障：全部返回后 orchestrator 才能继续，所以这段墙钟 ≈ 最慢子任务的耗时，而不是各子任务耗时之和。把每步近似为等长，单阶段成本就是「主 agent 步数 + 组内最长子代理步数」。直觉：总步数可以靠多开代理刷大却不缩短时间，最长分支才是真正决定延迟的量。

### 数据流：三件套 + 三阶段

**架构**（§4.2）：MoonViT-3D 视觉编码器 + MLP projector + Kimi K2 MoE 语言模型。图像/视频 patch 过 ViT 得到视觉 token，经 projector 映射进语言模型的 embedding 空间，再与文本 token 拼成一条序列交给主干。主干是 Kimi K2：1.04T 总参数 / 每 token 激活 32B，384 个路由专家 + 1 个共享专家（每 token 激活 8 个路由专家，稀疏度 48），61 层、64 个注意力头、hidden 7168，注意力用 MLA；文本预训练 15T token（本篇 §4.1 的写法，K2 报告为 15.5T）。预训练与 RL 都用 K2 的 MuonClip（Muon + QK-Clip），本篇不重新设计优化器。

MoonViT-3D 从 SigLIP-SO-400M 初始化，承接 Kimi-VL 的 native-resolution 路线与 NaViT 的 **patch n' pack**（原分辨率切 patch、展平、拼成 1D 序列，从而混训不同分辨率）。视频方向把该思想推到时间维：**最多 4 个连续帧打包成一个时空体积**，同一套注意力在时空上共用；过 MLP projector 前做**轻量时间池化**，把 4 帧的 patch 合回约 1 帧的量级，得到 4× 时间压缩——序列进 ViT 时要装 4 帧，出了 projector 只占 1 帧的上下文预算。图像与视频编码器完全共享权重与 embedding 空间，没有专门的视频模块。

![Figure 3：Agent Swarm 架构](assets/fig3-agent-swarm-arch.png)

*Figure 3：orchestrator（左，工具含 create_subagent / assign_task / search / browser）动态创建领域 subagent，再把任务切成并行子任务分派（图中示例一次分派 100 个子任务）。*

**三阶段预训练**（Table 3）：

| 阶段 | ViT Training | Joint Pre-training | Joint Long-context Mid-training |
| --- | --- | --- | --- |
| 数据 | Alt text、合成 caption、grounding、OCR、视频 | 上述 + 文本/知识/交错图文、视频、OS 截图 | 上述 + 高质量文本与多模态、长文本、长视频、推理、Long-CoT |
| 序列长度 | 4096 | 4096 | 32768 → 262144 |
| token 量 | 1T | 15T | 500B → 200B |
| 训练部分 | ViT | ViT & LLM | ViT & LLM |

ViT 阶段只保留交叉熵 caption loss（相比 Kimi-VL 去掉对比损失），先对齐到 Moonlight-16B-A3B（约 1T token），再用很短一阶段只训 MLP projector 桥接 1T LLM；联合预训练从「接近训练末端的 K2 checkpoint」续训 15T 图文 token；第三阶段用 YaRN 逐段外推 32K→256K，并混入更高质量 mid-training 数据。

### PARL 奖励（原文该式未编号）

```math
r_{\mathrm{PARL}}(x,y)=\lambda_1\, r_{\text{parallel}}+\lambda_2\, r_{\text{finish}}+r_{\text{perf}}(x,y)
```

**逐项读法**

- $r_{\text{perf}}$：任务级结果奖励，评价整条解 $y$ 对任务 $x$ 的成败与质量；三项里只有它不参与退火，全程都在。
- $r_{\text{parallel}}$：奖励「确实实例化了子代理」。没有它，orchestrator 会收敛到 serial collapse（永远自己干）。
- $r_{\text{finish}}$：奖励子任务被真正完成，而不是开出来就丢。没有它，策略会学会 spawn 一堆 subagent 刷实例化奖励（spurious parallelism）。
- $\lambda_1,\lambda_2$：随训练退火到 0，保证最终策略只对任务结果负责；退火曲线原文未给。
- 原文只给两项辅助奖励的语义，没有给它们的计算式（怎样算「实例化了一次」「完成了一个子任务」未展开）。

这一项的设计关键不在权重，而在「两个塑形项方向相反」——一个推着多开，一个推着做完，中间的可行域才是「有意义的分工」。

### Critical steps 资源约束（原文该式未编号）

```math
\mathrm{CriticalSteps}=\sum_{t=1}^{T}\Big(S_{\mathrm{main}}^{(t)}+\max_i S_{\mathrm{sub},i}^{(t)}\Big)
```

**逐项读法**

- $T$：任务被分解出的阶段数；每个阶段包含主 agent 的一步决策（直接调工具，或一次性派发一组并行子任务）与这批子任务返回。
- $S_{\mathrm{main}}^{(t)}$：主 agent 在第 $t$ 阶段自己的步数，通常为 1（想清楚怎么拆、派发、收结果）。
- $\max_i S_{\mathrm{sub},i}^{(t)}$：该阶段并行组里最慢那个 subagent 的步数（$i$ 遍历本阶段的子代理）。取最大值而非求和，因为同步屏障让墙钟由最长分支决定。
- 外层求和：各阶段串行叠加，得到整条关键路径。

若 subagent 自己还能再派子代理，原文未说明如何嵌套计入；按该定义只统计「主 agent + 一层并行组」。这一式子计的是**步数**不是 token 数，所以它约束的是交互轮次/墙钟，不是上下文长度。

以总步数计预算时，「开 100 个子代理、每个 2 步」和「开 2 个子代理、各 100 步」代价相近；以 critical steps 计时，前者便宜、后者贵。于是奖励结构迫使策略寻找**均衡的分解**——只有把工作切得足够均匀、让最长分支真正变短，预算才会下降。

### 后训练 RL 目标（原文 Eq (1)）

```math
\rho_{j,i}=\frac{\pi_\theta(y_j^i\mid x,y_j^{0:i})}{\pi_{\mathrm{old}}(y_j^i\mid x,y_j^{0:i})},\qquad
L_{\mathrm{RL}}(\theta)=\mathbb{E}_{x\sim\mathcal{D}}\Big[\frac{1}{N}\sum_{j=1}^{K}\sum_{i=1}^{|y_j|}\mathrm{Clip}(\rho_{j,i},\alpha,\beta)\,\big(r(x,y_j)-\bar r(x)\big)-\tau\big(\log\rho_{j,i}\big)^2\Big]
```

**逐项读法**

- 外层 $\mathbb{E}_{x\sim\mathcal{D}}$：对问题分布采样；每题先用 $\pi_{\mathrm{old}}$ 采 $K$ 条完整回复，内层对每条回复的每个 token 累加，再除以 $N$（这个 $\frac{1}{N}$ 只作用于前面的 Clip 求和项，不作用于后面的 $\tau$ 项）。
- $\rho_{j,i}$：第 $j$ 条回复第 $i$ 个 token 上，当前策略相对采样策略的重要性比。
- $\mathrm{Clip}(\rho_{j,i},\alpha,\beta)$：原文公式把 $\alpha,\beta$ 作用在**比值**上，但紧接的正文说「log-ratio 落在 $[\alpha,\beta]$ 内的 token 正常算梯度，落在区间外的 token 梯度置零」。这两句不能同时按字面成立：同一组 $\alpha,\beta>0$ 不会既是比值上下界又是 log 区间端点。本笔记按正文的**梯度掩码**来理解机制——越界 token 的策略梯度项被清零，而不是像 PPO 那样保留一个未裁项；原文未给 $\alpha,\beta$ 数值，也没说区间是否关于 0 对称，无法从公式反推是哪一种参数化。
- 与 PPO 的关键差别：掩码只看 log-ratio，**不看 advantage 符号**。正 advantage 的 token 只要比值偏得太多，同样拿不到梯度；PPO 则只在「对自己有利」的一侧裁。
- $r(x,y_j)-\bar r(x)$：序列级 advantage，整条回复的所有 token 共享同一个值（不是逐 token 的 critic 估计）；$\bar r(x)=\frac{1}{K}\sum_{j=1}^{K}r(x,y_j)$ 是同一问题 $K$ 条回复的均值，思路同 GRPO，但没有除以组内标准差。
- $N=\sum_{i=1}^{K}|y_i|$：batch 内生成 token 总数（原文明确给出）；按总 token 归一，使长短回复的权重可比。
- $-\tau(\log\rho_{j,i})^2$：log-ratio 的平方惩罚，把策略拉在采样策略附近。按 PDF 的排版，它在双重求和与 $\frac{1}{N}$ 之外，是一个不与 Clip 相乘、也不对 $j,i$ 求和的单项；按字面只涉及一个没有指明的 $\rho_{j,i}$，无法「对所有 token 生效」——这更像原文的记号/排版疏漏。若按逐 token 惩罚的意图理解，应把它放进内层求和，但原文没有这样写；本笔记只按 PDF 转写并标明这一点。原文只给 $\tau>0$，未给数值。
- 符号方向：奖励项为正、惩罚项为负，按符号这是一个**最大化**目标；原文末句却写 "minimize this objective"，属表述不一致（读者注，按公式符号理解即可）。

**为什么要这一项**：rollout 用推理引擎、更新用训练引擎，两边算出的 log-prob 有细微差异；长程 agent 轨迹把这点差异逐 token 累积成 off-policy 漂移（附录 D 用严格 Token-in-Token-out 与记录 log-prob 来校正）。作者称这个 token 级掩码对长程多步工具推理的训练稳定性是必需的；相对 K1.5 的算法，本篇新增的就是这一层 token 级 clip（原文只提这一点，未展开 K1.5 目标的其余部分）。优化器仍用 MuonClip。

### Toggle：token 效率与推理能力的交替优化（原文 Eq (2)）

**动机**：刚性 token 预算训练会造成**长度过拟合**——模型学不会在更高算力下花更多 token 解题，因为训练里从没允许它这么做。Toggle 则是在「效率」与「推理时缩放」两个目标之间做随机交替优化。

**机制**：每 $m$ 次迭代切换一次相位。原文先用一个未编号的 $\tilde r$ 定义相位，再用 Eq (2) 定义预算：

```math
\tilde r(x,y)=
\begin{cases}
r(x,y)\cdot\mathbb{I}\Big\{\frac{1}{K}\sum_{i=1}^{K}r(x,y_i)<\lambda\ \ \text{or}\ \ |y_i|\le \mathrm{budget}(x)\Big\}, & \lfloor t/m\rfloor \bmod 2=0\ \ (\text{Phase 0})\\
r(x,y), & \lfloor t/m\rfloor \bmod 2=1\ \ (\text{Phase 1})
\end{cases}
```

```math
\mathrm{budget}(x)=\operatorname{Percentile}\big(\{|y_j|\ \big|\ r(x,y_i)=1,\ i=1,\dots,K\},\rho\big)
```

**逐项读法**

- $\lfloor t/m\rfloor \bmod 2$：$t$ 是训练迭代序号；每 $m$ 个迭代换一次相位，偶数相位是 Phase 0、奇数是 Phase 1。
- Phase 0 的指示函数：只要「该题 $K$ 条 rollout 的平均正确率 $<\lambda$」，它就恒为 1，奖励不变——**不会做的题不压长度**；只有平均正确率 $\ge\lambda$（已经会做）时才检查 $|y_i|$，超出 $\mathrm{budget}(x)$ 的回复奖励被乘 0。这是**硬截断**，不是软惩罚。因此 $\lambda$ 越高，被约束的题越少。
- Phase 1：不加预算约束，只受最大 token 上限，鼓励用更多推理算力换质量。
- Eq (2)：先筛出**答对**的回复（$r(x,y_i)=1$），取它们长度的第 $\rho$ 分位作为该题预算。左侧下标是 $j$、条件里是 $i$，原文未解释这个混用；按上下文理解为同一条正确回复。指示函数里也写 $|y_i|$ 而奖励是 $r(x,y)$，同样按「这条回复自己的下标」理解。
- $\mathrm{budget}(x)$：训练开始时算一次后固定，不随训练动态调整；原文没有用单独的字母 $B$，直接写 $\mathrm{budget}(x)$。

实测在 **K2 Thinking** 上（不是 K2.5）：输出长度平均降 **25~30%**，性能影响可忽略；只在数学/代码上训练时，模型在 GPQA、MMLU-Pro 上也有 token 降幅（域泛化）。

### 结构差异：与已有做法的三处不同

- **融合**：不是「先语言后视觉」，而是固定总预算下全程恒定比例、早期注入、低视觉占比；视觉编码器与语言主干共享一个 embedding 空间，不需要单独的视频模块。
- **编排**：不是端到端共优化多智能体，而是**可训练 orchestrator + 冻结 subagent**。理由是 credit assignment 模糊（结果对不代表每个 subagent 都对，错也不代表全错）与训练不稳定；subagent 输出被当作环境观测而非可微决策点。
- **clip**：不是 PPO 那种与 advantage 符号耦合、且越界后仍可能保留梯度的 clip，而是按 log-ratio 的**硬掩码**（越界 token 的策略梯度直接清零）再加一个平方惩罚；动机也不是「限制单步策略更新幅度」，而是训推框架 log-prob 不一致带来的 off-policy 漂移。注意原文 Eq (1) 字面仍写作对重要性比值的 `Clip`，与正文的 log-ratio 描述存在张力（见上）。

### 训练与实现要点

- **配方顺序**：ViT 对齐 → 15T 图文联合预训练 → 长上下文 mid-training → SFT → 按能力分域的联合多模态 RL（含 Toggle 的 token 效率控制）。SFT 阶段用 **zero-vision SFT**：只用纯文本数据，不放人工视觉轨迹；作者的解释是联合预训练已把图文对齐做好，视觉推理与视觉工具调用可以由此「点亮」（§2.2）。
- **Agent Swarm 训练**：先用小尺寸 subagent 训 orchestrator，再过渡到大模型；RL 框架支持动态调整 subagent 与 orchestrator 的推理实例配比。工具接口只有两个：`create_subagent(name, system_prompt)` 与 `assign_task(agent, prompt)`（附录 E.8）。
- **步数预算**：BrowseComp orchestrator≤15 步、subagent≤100 步；WideSearch 均为 100；In-house Bench orchestrator≤100、subagent≤50（附录 E.8）。步数按工具调用与环境交互的总次数计。orchestrator 的步数远少于 subagent，职责是「想清楚怎么拆」而不是「自己干」。
- **Prompt 构造**：合成 wide search（许多独立信息源的并行探索）与 deep search（多推理分支 + 延迟聚合）两类压力 prompt，外加真实工作负载（长文档分析、大批量下载）；**不显式要求并行**，只让任务在串行预算下天然完不成，让并行分解在 RL 探索中自发出现。
- **多模态训练基础设施**：Decoupled Encoder Process（DEP）把每个训练步拆成三步——① 编码器在所有 GPU 上各复制一份，按图片/patch 数均摊全局 batch 的视觉前向，丢掉中间激活只留输出；② 主干前反向，可完全复用纯文本训练已验证的并行策略，梯度停在编码器输出处；③ 重算编码器前向并反传其参数梯度。多模态训练效率达纯文本的 90%。

**延伸阅读**（可选，不影响本节自足）：

- [Kimi K2 技术报告笔记](../2507.20534-v2-kimi-k2/note.md)：MLA / DeepSeekMoE 的架构参数与 MuonClip、QK-Clip 的完整机制。
- [DeepSeek-V3 笔记](../2412.19437-v2-deepseek-v3/note.md)：MLA 与 DeepSeekMoE 的原始设计。

---

## 主要结果

**设置**（§5.1.1、附录 E）：默认 temperature 1.0、top-p 0.95、上下文 256k；推理类最长 completion 96k；方差大的任务多次平均（AIME/HMMT Avg@64、GPQA Avg@8、图像/视频 Avg@3、编码 Avg@5）。视频短片段 128 帧，长视频 **2048 帧 / 448 分辨率**。对照模型取各家高性能推理配置（Claude 扩展思考、GPT-5.2 xhigh、Gemini 3 Pro high、DeepSeek-V3.2 thinking、Qwen3-VL thinking）；带 `*` 的为作者复测。

**读数口径**：编码类分数取 non-thinking 模式（SWE 三个变体的峰值出现在该模式，Terminal Bench 2.0 因 thinking 模式的上下文管理与会话状态处理不兼容也跑 non-thinking），与 thinking 模式的对照模型不完全同口径。

| 任务 | 单 agent | Agent Swarm | 同表最强对照 |
| --- | ---: | ---: | --- |
| BrowseComp | 60.6（有上下文管理 74.9） | **78.4** | GPT-5.2 Pro 77.9；GPT-5.2 单 agent 65.8 |
| WideSearch | 72.7 | **79.0** | — |
| In-house Swarm Bench | 41.6 | **58.3** | 内部基准，无公开对照 |
| WideSearch 达目标 Item-F1 的墙钟 | 约 1.7×→7.2× | 约 0.6×→1.6× | 目标 30%→70%，最多省 4.5× |

**表外两点**：BrowseComp 上达到 75% 准确率约需 200 步（Swarm）对约 780 步（Discard-all），约 3.8×，且 Swarm 的准确率上限更高（末段约 78.4% vs 75.0%）；Figure 6 的词云显示实际涌现出的 subagent 类型（Biography Researcher、Timeline Researcher、Cross Reference Analyst 等）是学出来的，不是预定义的。

1. **并行编排本身是能力来源，不只是加速手段**：单 agent 口径下 BrowseComp 60.6 低于 GPT-5.2 的 65.8；上 Agent Swarm 后 78.4 反超 GPT-5.2 Pro 的 77.9。同一底座、同一工具，差别只在「能不能把任务拆开并行做」。
2. **视觉、文档与长视频是强项区**：OCRBench 92.3、InfoVQA 92.6、OmniDocBench 1.5 88.8、MathVista 90.1、BLINK 78.9；长视频 LVBench 75.9、LongVideoBench 79.8（2048 帧设置下与 Gemini 3 Pro 的差距拉开）。Gemini 3 Pro 仍在基础感知与学科题上领先（MMMU-Pro 81.0、MathVision 86.1、BabyVision 49.7、MMVP 90.0）。
3. **编码与纯推理只是「接近」**：SWE-bench Verified 76.8、Terminal Bench 2.0 50.8、PaperBench 63.5 均低于 Claude Opus 4.5（80.9 / 59.3 / 72.9）；AIME 2025 96.1、GPQA-D 87.6 低于 GPT-5.2（100 / 92.4），MMLU-Pro 87.1 低于 Gemini 3 Pro 的 90.1。编码榜无一项最优，无工具的推理项也没有加粗。
4. **联合优化的收益是双向的**：视觉 RL 之后文本指标不降反升（MMLU-Pro 84.7→86.4、GPQA-Diamond 84.3→86.4、LongBench v2 56.7→58.9）；但这是训练中途快照，机制只有「Analysis suggests」级别的解释。
5. **效率是设计目标而非副产品**：MoonViT-3D 的 4× 时间压缩让长视频进同一上下文；critical steps 让 Swarm 的收益体现为墙钟（最多 4.5×）。反过来，token 用量对比里 K2.5 每一行都比 Gemini-3.0 Pro / DeepSeek-V3.2 更多，说明分数有一部分来自更长的推理。
6. **搜索子榜与工具增强推理同样领先**：DeepSearchQA 77.1、FinSearchComp T2&T3 67.8、Seal-0 57.4 均为全表最优；推理/知识行里 K2.5 唯一的全表最优项是 HLE w/ tools 50.2（无工具版 30.1 不是）。

---

## 边界与局限

**作者承认**：

- GPT-5.2 在视觉评测中约 10% 请求失败、失败计为错答，WideSearch 等昂贵评测因 API 不稳定被跳过——对照数字有系统性噪声。
- zero-vision SFT 优于 mixed SFT 是「preliminary experiments」，机制解释（缺高质量视觉数据）是猜测；视觉 RL 提升文本的机制是「Analysis suggests」，无因果实验。
- 编码类评测在 non-thinking 模式报分，与 thinking 模式的对照模型不完全同口径；K2.5 相对 v1 的变更未在报告中说明。

**读者判断（论文无相应实验）**：

- **消融混淆**：Table 1 三行同时改了注入时点与视觉比例（0%↔10%、50%↔20%、80%↔50%），无法分离两个因素；「比例影响很小」只建立在 3 个配置点上，且没有方差与多次运行。
- **跨模态迁移缺同成本对照**：Table 2 的 +1.7/+2.1/+2.2 是「视觉 RL 前后」，没有「等量文本 RL」对照，收益有多少来自视觉、多少来自继续 RL 无法区分。
- **Swarm 对照公平性未说明**：GPT-5.2 Pro 的 77.9 是否在同步数/同工具预算下取得、swarm 的步数预算如何影响与单 agent 的可比性，原文未交代；In-house Swarm Bench 与 image-to-code SOTA 声明均无公开数据与评审协议。
- **开源的边界**：权重已开源（仅后训练 checkpoint），但 15T 联合 token 的视觉:文本比例、SFT 数据规模、PARL 与 Toggle 的超参（$\lambda$、$m$、$\rho$ 等）均未公布。

---

## 与其他工作的关系

- **Kimi K2**：直接底座，架构与训练细节（MuonClip、QK-Clip、384 专家）引 K2 技术报告；K2.5 在其上加视觉与编排。
- **Kimi-VL / NaViT / SigLIP**：MoonViT-3D 从 SigLIP-SO-400M 初始化，承接 Kimi-VL 的 native-resolution 路线与 NaViT 的 patch n' pack；视频侧把打包推广到时间维。
- **PPO / GRPO**：式 (1) 的 clip 与 PPO 不同（按 log-ratio 而非 advantage 符号裁），基线用同一问题 $K$ 条回复的组内平均奖励，接近 GRPO 的思路。
