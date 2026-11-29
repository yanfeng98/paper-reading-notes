# HarnessPAI：把 VLA/WAM 降为原语，用可执行代码 harness 做「一次执行、跨轮进化」

## 来源信息

| 项 | 内容 |
| --- | --- |
| 标题 | HarnessPAI: An Evolving Harness for Physical AI |
| 作者 | 首页署名 **Darwin Agent Team**；arXiv 元信息列 23 位作者，其中 Core Contributors 6 人（Xin Wang、Wenhao Wu、Menghao Zhang 同等贡献；Zhi Wang、Kun Shao、Jian Luan 通讯，Kun Shao 兼 project lead），其余 17 位为 Contributors（完整名单见 `audit.md`） |
| 机构 | 第一机构 **Xiaomi Inc.**（作者 1 兼属清华大学）；另有南京大学、上海交通大学、华东师范大学、UCL、KCL、帝国理工学院、中科院自动化所、上海创智学院、牛津大学、爱丁堡大学、南洋理工大学（p36） |
| 来源 | [arXiv:2609.29166v2](https://arxiv.org/abs/2609.29166v2)（cs.RO; cs.AI）；v1 2026-09-24，v2 2026-10-21；本笔记基于 v2 |
| 项目页 | <https://darwin-agent.github.io/HarnessPAI/> |
| 代码 | <https://github.com/Darwin-Agent/HarnessPAI>（研究代码；未标注 license，进化后的 code/skill library 未发布；核验细节见 `audit.md`） |
| 阅读日期 | 2026-11-09 |

---

## 核心结论

一句话：**HarnessPAI 不把 VLA/WAM 当成整个 agent，而把它降为「动作原语」；单次 rollout 内运行一个固定的、带感知/几何推理/成功检查的可执行程序（program-level open-loop），跨 rollout 用执行反馈让 coding agent 改程序、把失败蒸馏成按任务图节点索引的 repair skill（closed-loop）。**

- **问题**：标准基准上很强的 VLA/WAM，在语言扰动、场景扰动和精细操作上会急剧失效；论文把主因归到 action-centric 训练配方——视觉 grounding（V）与语言理解（L）被 action prediction 目标挤掉，动作头（A）更擅长粗粒度、低频动作，在精细位移上不稳定。
- **做法**：执行时由代码当 planner，先感知与几何推理，再在接触丰富的阶段调用 action model；进化时 writer 模型改代码、diagnoser 模型看视频给节点级 verdict、确定性 gate 兜底，三者分离。
- **结果**：LIBERO 98.1（π0.5 96.9）；LIBERO-PRO 96.5（ASPIRE 71.7、Harness VLA 87.7）；RoboCasa Atomic-Seen 92.2（65.0）；robosuite 96.3（ASPIRE 81.0）；另有 BEHAVIOR-1K、VacuSim、MicroDuck 三类非桌面设置。
- **代价**：加速与 0 API 成本只针对**部署执行**（23.1×、在线 LLM 调用为 0）；写代码、VLM 诊断、感知进化、仿真与硬件的开发/生命周期成本没有计入。
- **定位**：面向「同一物理任务反复执行」的部署 regime，不是「任意新任务一次成功」的通用修复；实验全部在仿真基准上，没有真机结果。

---

## 问题

论文的出发点是：Physical AI 的很大一部分研究围绕 **action model**（VLA 或 WAM）展开，但一个在标准 benchmark 上很强的模型，换个说法、换个摆位、要求精细接触就会失效。§3.1（p7–9）给了三个失败例子，§3.2（p9–10）另用 Figure 7 说明不可逆错误。

- **语言扰动**（Figure 4，p8）：LIBERO 指令是 “pick up the black bowl between the plate and the ramekin”；在 “between” 前加 “not”，指代对象翻转成另一个碗，π0.5 仍抓原来的碗；即使外部把场景 mask 掉也救不回来。
- **场景扰动**（Figure 5，p9）：指令不变，只把 plate 与 ramekin 的位置互换，π0.5 仍把碗搬到 plate 的旧位置。LIBERO-PRO 正是用这类扰动，把标准 LIBERO 上 90%+ 的模型打到 39.7%/30.1%。
- **精细操作**（Figure 6，p10）：WAM 能走到微波炉前、伸手到 start button，但在示例 trial 里按不下去。原文明确说，不能据此判定失败来自目标定位、接触控制还是动作生成——它只说明粗粒度动作成功不足以保证精细操作完成。
- **不可逆错误**（Figure 7，p10）：双臂任务里抓错物体并抬起，场景状态已被改变，后续无法恢复。物理错误不像软件错误那样可以随便重试。

论文把这些失败归因于 **action-centric 的训练配方**：VLM backbone 被 action prediction 目标覆盖，V 与 L 退化；diffusion / flow-matching action head 在粗粒度、低频动作上可靠，在精细位移上不稳定。它不声称这些例子能证明失败一定来自 V/L 退化（原文写 “do not establish whether it results from degradation...”），而是用它们说明**动作能力本身不足以保证任务完成**。

### 两种部署 regime

§3.3（p10–11）把部署分成两种：

- **many tasks, each once**：真实部署里 agent 面对很多任务，每个只做一次；纯 VLA/WAM 是为这个 regime 设计的，目标是从未见过的指令直接生成正确动作。
- **one task, many times**：同一个物理任务反复执行；HarnessPAI 只针对这个 regime。

第二种 regime 不是「可以容忍失败」：每次 rollout 仍是 open-loop，仍要争取一次成功，因为物理错误可能不可逆。它的价值在于**跨 rollout 的反馈可以积累**——把一次性的推理变成可复用的程序与 repair skill。

### 为什么是代码

§3.3 给了三个理由：**executable**（程序把任务落到当前场景、分解步骤、调用原语、运行 success check）、**inspectable**（感知、grounding、recovery 都是可读可改的语句，不是权重里的数）、**evolvable**（程序可以被修改、再执行，这正是 closed-loop evolution 需要的表示）。

代码还能把不同 VLA/WAM 包成可替换的 primitive；没有 learned action model 时退化为直接 API 控制。这条「系统级可改」的路线与两条已有路线不同：post-training 把适应写进权重，VLA harness 在 rollout 内保留一个在线 planner——后者每一步都要重新推理，执行成本与延迟都高。

---

## 核心想法

### 直觉

一个物理任务真正需要的能力可以拆成三块：看清场景（perception）、算清怎么动（geometry / planning）、把动作做出来（action）。VLA/WAM 把三块压进一个网络；HarnessPAI 把它们重新摊开，用一份可执行代码把前两块和「做完没有」的检查固定下来，只在接触丰富的阶段调用第三块。

论文的原话是（p12）：

> “a physical AI is not an action model; it is perception, geometry, and action held together by an executable plan, of which the action model is only one, replaceable part.”

### 为什么成立

- **失败集中在 V 与 L，而不是全部在 A**：语言否定词、物体互换位置、目标点几厘米的偏移，都是 grounding 与几何问题；代码可以用 segmentation、3D 位姿、显式坐标检查把这些补回来，而 VLA 继续负责抓取、放置这类接触丰富的动作。
- **同一任务的失败会重复**：一个任务反复执行，错误模式（抓空、滑落、路径碰撞、放偏）会反复出现；把「症状—根因—修法」记成 skill，下一次在同一个图节点上就能直接取用。
- **代码同时满足三个条件**：能跑（可自检）、能读（可诊断）、能改（可进化）。权重不满足后两条，纯文本记忆不满足第一条。
- **确定性阶段不需要模型**：grounding、approach、transport 用固定代码就够，只有 grasp / place 等阶段交给 VLA。这既省掉在线推理，也把「模型不擅长的那部分」隔离出来。

需要保留的限定：论文自己说三个失败例子**不能证明**失败一定来自 V/L 退化；「代码补 V/L」是作者的解释框架，不是被单独隔离验证过的因果结论。

### 与已有做法的区别

四种范式的差别不在「用不用模型」，而在**适应存在哪里、什么时候发生**：

| 范式 | 适应存在哪 | rollout 内有 coding agent | API 控制 | 用 learned policy | 跨 rollout 进化 |
| --- | --- | --- | --- | --- | --- |
| VLA/WAM post-training | 模型参数 | ✗ | ✗ | ✓ | 仅训练 |
| Code-as-policy | 程序 | ✗ | ✓ | ✗ | 有时 |
| VLA harness | runtime/memory | ✓ | ✓ | ✓ | 通常 |
| **HarnessPAI** | **程序/memory** | **✗** | **✓** | **✓** | **为持续进化设计** |

关键一行是最后一行：HarnessPAI 把 coding agent 从 rollout 内移到 rollout 之间。执行时没有在线 planner，所以快；进化时有执行反馈，所以能改。

### 一个走通的例子

Appendix C（p44–45）的 `align-object-to-basket-mouth` 展示了 skill 真正解决的是什么问题。place 阶段把物体 3D-align 到 basket 的 **body** 而不是 **mouth**，导致目标在深度方向偏向相机、rim 的 Z 被低估。在 `libero_object_task` task2 ep51 上，body 估计是 `[0.0585, 0.2653, 0.1321]`，mouth 是 `[0.0056, 0.2708, 0.1386]`，X（深度）误差 **5.3 cm**。place 看起来「成功」——物体中心到了目标——实际偏离开口 5 cm、蹭到 rim、没进 `contain_region`。

这个失败先后被误诊为 transport drop（ep51/ep53）和 release timing bug（ep54），其实是同一个 place-target bias。skill 记录的是「症状 → 根因 → 修法」，所以下一次在 place 节点上直接命中，不必在 transport 或 release 阶段空修。这正是「按任务图节点组织 skill」相对 flat 文件堆的价值。

### 代价

- **开发成本转移到离线**：执行时 0 在线 LLM 调用，但写代码、跑诊断、改感知模块都要花模型调用与仿真机时；论文没有给出这部分成本的汇总。
- **依赖 success contract 可写、可检查**：如果「成功」无法用代码判定，主循环就没有可靠的停止条件。
- **不制造能力**：harness 只组织已有的原子能力；模型连「抓住」都做不到时，代码修不了。
- **只适合 repeated task**：每个任务要单独进化一份程序；「很多任务、每个只做一次」不是它的场景。
- **物理不可逆性仍在**：open-loop 加 success check 能减少盲目重试，但论文没有报告碰撞率、损坏率或人工干预次数。

---

## 方法

### 符号表

| 符号 | 含义 | 取值 / 说明 |
| --- | --- | --- |
| $C$ | success contract：一次任务的成功契约 | 框架在第一轮写出（原文未说明由哪个模型执笔）；含 evaluation scope、goal、graph terminal state 与「不构成成功」的信号 |
| $T$ | 进化主循环的轮数预算 | Algorithm 1 的输入；原文未给数值 |
| $r$ | 主循环的轮次下标 | 第 1 到第 $T$ 轮 |
| $P$ | 当前候选 code package | 在隔离的 candidate copy 上编辑；只有全部通过才 promote |
| $I$ | 给 writer 的 instruction | 第 1 轮是 task description；之后由诊断与 self-review 合成 |
| $d$ | Diagnose 产出的诊断报告 | VLM 按 task-graph 节点给 verdict；具体字段原文未定义 |
| $v$ | Diagnose 同时给出的 video reward | 原文未定义；按上下文理解为从 rollout video 得到的奖励读数 |
| $g$ | Gate 产出的确定性奖励 | milestone-prefix reward，不依赖 VLM；原文未给具体形式与权重 |
| $S$ | 蒸馏出的 failure-to-repair skill 集合 | 写入 skill library |
| $\pi_\theta$ | 被包装的动作模型（VLA 或 WAM），参数 $\theta$ | 进化期间冻结；本笔记记法，原文直接写 VLA/WAM |
| $o_t,\ s_t$ | 第 $t$ 步的观测与环境状态 | 本笔记记法；原文用 “observation”“scene state” |
| $\tau$ | 一次 rollout 的轨迹 $(o_{0:T'}, a_{0:T'})$ | 本笔记记法；$T'$ 为轨迹长度（本笔记记法），原文用 “rollout / episode” |
| $e$ | 一个 episode（一个环境实例） | 本笔记记法；原文写 “episode”，未给符号 |
| $k,\ M,\ H$ | 任务下标、程序的阶段数、动作块长度 | 本笔记记法；$H$ 的数值原文未给，阶段数由 graph 或单文件决定 |
| $\mathcal D,\ \mathcal S$ | 确定性阶段集合、语义/接触丰富阶段集合 | 本笔记记法，按 Table 3 划分：$\mathcal D$ = grounding/approach/transport，$\mathcal S$ = grasp/place |
| $\mathcal E,\ G,\ s_\top,\ \mathcal N$ | contract 的四个分量：评测范围、目标条件、图终止节点（原文写 terminal state）、非成功信号集 | 本笔记把 Algorithm 1 第 1 行的文字压缩成符号；原文未给符号。另用 $\mathrm{end}_e$ 记 episode $e$ 结束时所处的图节点（本笔记记法） |

表中前 9 行直接来自 Algorithm 1（p14）与 §4.3；后 7 行是为本节公式补的记法，原文没有对应符号。

### 前置知识：读懂本节所需的背景

下面七条是本节直接调用、但本篇没有从头定义的外部概念。每条只给定义、必要公式与一句直觉；标注「原文有简述」的地方以原文为准。

- **① 语言 agent 的 harness。** harness 指冻住底座模型、在模型外面加的一层系统件：工具（函数）定义与调用协议、observe → act → verify 循环、上下文与记忆管理、错误恢复和终止判据。一个够用的形式是（本笔记的示意写法）

```math
h_{t+1}=h_t\oplus\big(o_t,\ a_t,\ r_t\big),\qquad a_t\sim\pi_\theta(\cdot\mid h_t,\ \mathcal{T})
```

其中 $h_t$ 是累积的上下文/记忆，$\mathcal T$ 是可调用的工具集合，$r_t$ 是工具返回；模型权重 $\theta$ 不动，动的只有 $h_t$ 与外部工具。直觉：harness 把一个「只会预测下一个 token」的模型变成能多步执行、能被检查的 agent（本笔记补充（前置）；原文 §1（p3）有一段简述，以原文为准）。

- **② 物理任务为什么需要不同的 harness。** 语言 harness 的反馈是文本/工具返回，物理 harness 的反馈是环境状态，而且动作可能不可逆（抓错、撞倒后无法回到初始状态；§3.2，p9–10），所以「执行前检查、成功契约、失败可诊断」必须进入主循环；另一条回路是，收敛后的成功 rollout 可以反过来当 SFT 数据（§4.5，p17–18；§5.6，p27–29）。直觉：物理侧不能靠「再试一次」兜底，必须把判断提前、把成功经验留下来。本笔记补充（前置）。

- **③ VLA 与 WAM 的输入输出。** VLA 把当前观测 $o_t$ 与语言指令 $\ell$ 直接映射成一段动作 $a_{t:t+H}=\pi_\theta(o_t,\ell)$；WAM 在同一条件上再预测未来观测 $\hat o_{t+1:t+K}$，用视频预测学动作后果，动作输出相同。直觉：两者都是「给图给话、出动作块」的策略，区别只在 WAM 多预测了一步世界状态；本文把两者都降级为可替换的 model primitive，只在 grasp/place 这类接触丰富阶段调用。本笔记补充（前置）；原文 §1（p3）与 §3.1（p7）有简述，以原文为准。

- **④ task code package 与 skill library 的分工。** code package 是某个任务的可执行程序：感知、几何规划、动作调用、成功检查都写在里面，执行时充当 planner；skill library 是按 workflow 节点索引的「problem → repair」经验库，只在候选程序整套通过后被写入，新任务到了同一节点再按节点检索。直觉：code 记「怎么做」，skill 记「做错时怎么救」，分开是为了让可执行实现只有一份、经验能跨任务复用。本笔记补充（前置）；原文 §4.1–4.4（p11–17）给出定义，以原文为准。

- **⑤ success contract 与 verifier 在物理任务里的形式。** 物理 verifier 不是拿参考答案比对文本，而是对环境状态求一个可执行谓词：夹爪是否真的闭合在物体上、物体中心是否进入 `contain_region`、地面覆盖率达到多少、移动底座是否到达目标（p11、p22–23、Appendix C）。直觉：成功判据必须先于代码存在，否则改代码的模型会给自己判分。本笔记补充（前置）；success contract 的四个分量见 §4.3（p14）与 Algorithm 1 第 1 行，以原文为准。

- **⑥ 与 HarnessX / HarnessPro / Harness² 的一句话定位。** 三者都是语言 agent 的 harness 工作：HarnessX 是可组合、可适应、可进化的 agent harness foundry；HarnessPro 与 Harness² 则把 harness 本身当作可递归改进或组合的对象。本文把同一问题搬到物理侧，被改进的单元变成任务 code package，判据变成物理 success contract，并多出一条 harness→model 的单向 SFT 反馈；共同点是都冻结底座、只改外面的系统。本笔记补充（前置）；原文 §1 只引 HarnessX，另两篇的定位来自本仓库笔记（见文末延伸阅读，非理解前提）。

- **⑦ 「系统级适应」不是模型自进化。** 本文的进化只改程序、skill library 与 code library，$\theta$ 在整个进化循环里冻结（§4.5，p17–18）；权重只在后训练那一步变一次，变完也不会重新包回 harness。所以它是 system-level adaptation（改系统），不是 model self-improvement（改模型）。本笔记补充（前置）。

### 执行时的数据流：三个 memory + 一个 primitive library

§4.1（p11–12；Figure 8，p12）把执行时需要的知识分成四块：

- **Task Memory**：机器人被要求做过的任务描述（如 “turn on the stove”、“pick up A and place it in B”）。新任务先在这里查：命中就直接跑 Executable Code Memory 里已存的代码，未命中才带 Structured Skill Memory 进入 §4.2 的闭环进化（p11）。
- **Structured Skill Memory**：按任务图节点挂载的 failure-to-repair skill。
- **Executable Code Memory**：已经进化好的可执行代码包。
- **Primitive Library**：三类可替换原语——感知（SAM3、Molmo；Figure 8 图中还列了 OpenCV，正文只点名 SAM3/SAM/Molmo）、控制（`goto_pose`、`close/open_gripper` 等）、模型（VLA、WAM、PPO）。

执行时 code 就是 planner：先调感知原语 grounding 场景，再在感知结果上做几何推理，决定动作，最后才调用 action model 完成接触丰富的操作。所谓 open-loop 限定在 **program level**：程序在一次 rollout 内固定，但执行过程中仍可使用当前观测、预定义检查和 recovery（§3.2）。它反对的不是反馈，而是「每个 action step 都让一个大模型重新推理」。

这里的 verification 也不是「反复试到成功」的 retry loop，而是 **success test**：夹爪是否真的夹住、物体是否到了该到的位置，通过后才允许进入下一步（p11）。

**混合执行**（Table 3，p15）把阶段分工写得很清楚：

| 阶段 | 执行者 |
| --- | --- |
| grounding | 固定代码（segmentation + geometry） |
| approach | 固定代码（Cartesian servo，Pyroki IK rescue） |
| grasp | VLA |
| transport | 固定代码 |
| place | VLA |

这张表是理解全文的关键：deterministic 的阶段用代码，semantic / contact-rich 的阶段交给 VLA。代码不是替代动作模型，而是把动作模型放到它擅长的那几个阶段。

### 任务程序、success contract 与 gate（形式化）

原文没有编号公式：机制靠 Algorithm 1（p14）、Table 3（p15）与 Figure 8 的伪代码示例表达。下面把它压缩成三组式子，**均为本笔记的形式化**，变量含义与原文一致，原文没有的符号见符号表。

第一，一个 code package 是一串阶段，每个阶段由「感知 + 几何 + 动作 + 检查」四件事组成，动作按阶段分派给代码或动作模型：

```math
\mathrm{prog}_k=\big[p_1,\dots,p_M\big],\qquad p_j=\big(\mathrm{perc}_j,\ \mathrm{geom}_j,\ \mathrm{act}_j,\ \mathrm{chk}_j\big)
```

```math
a_{t:t+H}=
\begin{cases}
\mathrm{servo}\big(\hat g_j(o_t)\big), & j\in\mathcal D\ (\text{grounding / approach / transport})\\
\pi_\theta\big(o_t,\ \ell_j\big), & j\in\mathcal S\ (\text{grasp / place})
\end{cases}
```

**逐项读法**：$k$ 是任务，$M$ 是阶段数（有 workflow graph 时 $M$ 等于节点数，否则是单文件里手写的阶段数）；$\mathrm{perc}$ 调 SAM/Molmo 做分割与 grounding，$\mathrm{geom}$ 用 NumPy/SciPy、OSC 与 IK 做几何推理，$\mathrm{act}$ 按上式分派，$\mathrm{chk}$ 是 `success test`——不通过就不允许进入下一阶段（p11、p15）。$\hat g_j(o_t)$ 是代码从当前观测算出的目标位姿；$\ell_j$ 是这一阶段的条件（原文未定义该符号，按上下文理解为任务指令或其子任务描述）；$H$ 是动作块长度，原文未给数值。这里对动作模型 $\pi_\theta$ 的调用只出现在 $\mathcal S$ 的两个阶段，正因为如此，执行时不存在「每一步都问一次大模型」的路径。

第二，contract 是四个分量的合取式判据，promote 则要求整套 rollout 全过：

```math
C=(\mathcal E,\ G,\ s_\top,\ \mathcal N),\qquad
\mathrm{succ}_e(P)=\mathbf{1}\big[s_{e,T}\in G\ \wedge\ \mathrm{end}_e=s_\top\big],\qquad
\mathrm{promote}(P)=\prod_{e\in\mathcal E}\mathrm{succ}_e(P)
```

**逐项读法**：$\mathcal E$ 是评测范围（每个 suite 的每个 episode），$G$ 是目标条件，$s_\top$ 是任务图指定的终止节点（原文写 terminal state），$\mathrm{end}_e$ 是 episode 结束时所处的图节点（本笔记记法）；$s_{e,T}$ 是 episode $e$ 结束时的环境状态，成功要求同时满足目标条件与终止节点。$\mathcal N$ 是「本身不算成功」的信号集——clean exit、到达某个终止节点、高 dense reward、writer 自称收敛——它们不进入正向条件，只作否决：单独出现时不能替代 $G$ 与 $s_\top$。$\mathrm{promote}(P)=1$ 等价于 Algorithm 1 第 12 行的 “all rollouts succeed under C”，也就是 §4.3（p15）说的「整套 episode batch 跨每个 suite 都通过」才原子写入 code library。乘积而非平均是关键：一个 episode 失败就不能 promote，这与通常报告平均成功率的评测口径不同。

第三，gate 是与 VLM 无关的兜底信号：$g$ 是确定性的 milestone-prefix reward，原文未定义 milestone 的粒度与权重；按字面理解为「按任务图走到第几个节点」给的部分分。它的作用不是替代 $C$，而是在 Gemini 看视频误判时仍留下一条不依赖模型的数值信号（p14）；promote 的最终判据仍然只看 $C$。

### 跨 rollout 的数据流：三个可选步骤 + 一个必经主循环

§4.2（p12–13）把进化分成 3 个可选步骤 + 1 个必经主循环（Figure 9）：

1. **workflow graph generation（可选）**：VLM 读专家轨迹视频，生成任务的 workflow graph，固定代码与 skill 的结构。
2. **capability assessment（可选）**：VLA/WAM 在任务上跑几次，VLM 判断每个 workflow node 上模型是 “good / needs code / mixed”，产出 capability report。
3. **perception module initialization（可选）**：对感知重的任务，coding agent 调 SAM/Molmo 进化感知代码，VLM 用专家轨迹验证。
4. **main evolution loop（必经）**：给任务指令、环境信息、success contract，coding agent 在已有 code structure 上构建 code package，跨多个环境运行，读 diagnostics 与 rollout video 决定下一次编辑；出错时从 skill library 检索 repair，成功时把代码存入 code library、把新 skill 合并进 skill library。

![Figure 9：HarnessPAI 的完整 pipeline](assets/figure9-pipeline.png)

*Figure 9（p13）：左侧三个可选步骤分别处理专家轨迹、VLA/WAM 能力评估、感知模块；右侧是必经的 code evolution 主循环，包含 env batch、diagnose report、codebase、pre-flight、gate 与 skills management。*

Algorithm 1（p14）是主循环的精确写法：

```text
输入：task description, environment information, success contract C, round budget T
输出：promoted code package P, distilled skills S
1  Define success contract C（scope / goal / terminal state / non-success signals）
2  P ← 构建 code skeleton（有 task graph 就用 graph，否则单文件）
3  I ← task description
4  for r ← 1 to T do
5      P ← Write(Codex 用 I 编辑 candidate copy)
6      if pre-flight 或 probe 失败 then
7          修 bug
8      end if
9      execute P open-loop on every episode × every suite
10     (d, v) ← Diagnose(VLM node-wise verdict 与 video reward)
11     g ← Gate(deterministic milestone-prefix reward)
12     if all rollouts succeed under C then
13         promote P into code library
14         S ← 把 failure-to-repair pairs 蒸馏进 skill library
15         return P, S
16     else
17         I ← Synthesize(Codex 对 d 与 g 的 self-review)
18     end if
19 end for
```

**逐项读法**：

- **第 1 步**：$C$ 先于任何代码。scope、goal、graph terminal state，以及「不构成成功」的信号——clean exit、reached terminal state、high dense reward、writer 自称收敛——都写进同一份 contract，并注入 writer、diagnoser、reviewer，避免「自己给自己判分」。
- **第 2–3 步**：$P$ 从 skeleton 起，有 task graph 就用 graph，否则单文件；$I$ 初始为 task description。进化从结构开始，而不是每轮从零写。
- **第 5–8 步**：每轮先在隔离的 candidate copy 上写。pre-flight 只检查代码能不能跑，把环境/驱动崩溃与 policy failure 分开；probe 只挑上一轮失败的 3 个 seed 修，修完再跑全训练集确认没有回归（p14）。两级快速反馈避免每轮都付全量 rollout 的代价。
- **第 9–11 步**：open-loop 跑完所有 episode × suite（LIBERO-PRO 上是三个 suite、base 与 Swap/Task 两种扰动共用同一份程序），得到 $d$（VLM 节点级 verdict）与 $v$（video reward）；$g$ 是确定性的 milestone-prefix reward，即使 VLM 误判，也有一条不依赖模型的数值信号。循环内的 rollout 用 development seeds（LIBERO 是 0–14，p13、p18–19）；最终报告的 50-seed 分数是循环结束后另跑的，其中 35 个新 seed 不参与 promote 判定。
- **第 12–15 步**：只有全部 rollout 在 $C$ 下成功才 promote；$S$ 把本轮 failure-to-repair 对蒸馏进 skill library，然后返回。失败或轮数耗尽时，library 原样不动，candidate 留在 run directory 供诊断（p15）。
- **第 17 步**：$I$ 由 Codex 对 $d$ 与 $g$ 的 self-review 合成，进入下一轮；这是「同一份 contract 同时约束写、诊断、复核」的闭环。
- **两个模型分工**（Table 2，p14）：`GPT-5.6-sol` 是 writer + synthesizer，`Gemini-3.5-Flash` 是 diagnoser；诊断信号与改代码的人分离，避免「改代码的人给自己打分」。
- **candidate isolation**：writer、pre-flight、rollout 都在隔离 copy 上工作；只有整套 episode batch 全部通过才原子 promote 到 code library。

### 技能库：按任务图节点组织

§4.4（p15–17）把 skill library 设计成四级结构：

| 层级 | 内容 |
| --- | --- |
| L1 Graph Library | 每个任务的 workflow graph |
| L2 Node Library | graph 的节点（approach、grasp、transport、place 等） |
| L3 Skill Library | 每个节点下挂多个 problem–repair pair |
| L4 Code Library | skill 的 repair 指向的具体实现代码 |

一个 skill 由 **problem**（这个阶段会遇到什么失败）与 **repair**（怎么过）组成。它可以是小的 markdown note，附解释性代码片段；真正的可执行实现只在 code library 里维护，skill 通过 “refers to” 边指过去。这样避免「每个 skill 都是一段独立代码」导致的重复与失同步。

**写入与检索的时机不对称**：进化过程中检索发生在「某个节点报错、要找怎么修」的时刻，键是失败发生的节点（Figure 10b）；写入只发生在候选程序整套通过 $C$、被 promote 的那一刻——失败 candidate 留下的只是 run directory 里的临时条目，library 保持原样（§4.3，p15；Figure 9 图注，p13）。

两个好处：**retrievability**——flat 文件堆（`obj_loc_error.md`、`empty_grasp.md`、`slipping.md`、`path_collision.md`）与任务阶段关联弱，按节点挂载后到了 grasp 阶段就查 grasp 节点；**transfer**——新任务与已解决任务共享 grasp/transport/place 节点，节点上的 repair 可以直接迁移。论文把这一点说成 §5 里 “with skill library, convergence arrives within the first few rounds” 的机制（p16–17）。

### 模型反馈：harness 生成专家数据，模型单向学习

§4.5（p17–18）讨论如何用 harness 反过来改 action model：

- 主进化循环中 action model **保持冻结**，进化只改 code。
- 收敛后的程序是一个 **trajectory generator**：它在扰动的 LIBERO 变体上跑出成功轨迹，而 LIBERO-PRO 本身不提供这些扰动变体的人类演示。
- 用 success gate 过滤，只保留满足成功条件的 rollout，作为 **success-filtered demonstrations** 做监督微调。写成式子就是

```math
\mathcal D_{\text{SFT}}=\{\tau_e:\mathrm{succ}_e=1\},\qquad
\theta'=\arg\min_\theta\ \mathbb E_{\tau\sim\mathcal D_{\text{SFT}}}\Big[-\sum_t \log\pi_\theta(a_t\mid o_t,\ell)\Big]
```

**逐项读法**：$\mathcal D_{\text{SFT}}$ 只收 $\mathrm{succ}_e=1$ 的完整轨迹（不是单步状态），$\theta'$ 是微调后的权重。原文只写「success-filtered demonstrations + supervised fine-tuning」，没有给损失函数，这个式子是**本笔记的形式化**；论文另外提到同一批轨迹也可以配 success gate 作 reward 走 RL，但本文只评测 SFT（p17）。关键在数据流方向：$\theta$ 在进化时冻结，只在这一步更新一次，而 code library / skill library / 收敛程序都保持微调前的状态。
- 这条路径是 **单向** 的：harness 是数据源，model 是 learner；本文没有把 fine-tune 后的 model 重新包回 harness 再进化。论文写 “Nothing flows back”，作者把反向路径列为自然后续方向但本文未做（p18）。
- 实验口径（§5.6，p27–29）：per-suite 版只用该 suite 自己采的轨迹，把 Base : Swap : Task 按 1:1:1 混；全 mixture 版把三个 suite × 三种条件的九类等量采样。两者都是每任务 seeds 0–39 训练、40–49 测试，per-suite 报 15,000 步内最佳 checkpoint，全 mixture 报 30,000 步内最佳，DreamZero 在 LIBERO-Object 上用 1:1:1 并选 Swap/Task 平均最高的 8,500 步共享 checkpoint。这些是**训练/测试 seed 分开**的一份协议，和上面 50-seed 主表的口径不同，不能混着比。

### 评测与进化口径（读数字前先对齐）

- **dev seeds 与评测 seeds 分开写**：LIBERO / LIBERO-PRO 在 seeds 0–14 上进化、在 seeds 0–49 上报告（50 个里含这 15 个，只有另外 35 个是新 scene）；robosuite 进化 101–125、报告 1–100；BEHAVIOR-1K 进化 26–35、zero-shot 报 1–25，再在失败的 1–25 上做 8 轮 few-shot；RoboCasa 每任务 20 seeds。崩溃与超时都算失败，只有全部通过 $C$ 的候选才 promote（§5.1，p18）。
- **Figure 19 的分母是 30，不是 50**：曲线每个点把 seeds 0–14 在 Swap 与 Task 两种扰动上的成功数相加，即 $15\times2=30$ 个 dev rollout；base 条件也会跑，但不计入这条曲线，另外 35 个评测 seed 也不在曲线里（p25 图注、p26）。
- **Figure 21 的分母是每条件 50 个 rollout**：Swap、Task 各 50 次 rollout（seeds 0–49，合计 100 次）。1134.9 / 49.2 / 7.7 s 是**平均单次 rollout 时间**；151.36M 输入 token、0.544M 输出 token 与 168.2243 美元是**该条件 50 次 rollout 的合计**，不是单次。7.7 / 8.3 s 由 7 张 GPU 同时 rollout 得到，不是单卡（p27、Figure 21 图注）。
- **per-suite SFT 的扰动口径**：每个 suite 单独微调，只用该 suite 在 Base/Swap/Task 三种条件下采的轨迹、按 1:1:1 混；评测仍在该 suite 的 Swap 与 Task 上，seeds 0–39 训练、40–49 测试（§5.6.1，p28–29）。所以 21.5→88.0 这类数字是「同 suite、扰动条件下的 held-out seed」结果，不是 50-seed 主表的重测。

### 结构差异

- **vs VLA/WAM post-training**：不改权重，改可执行系统；适应落在程序与 memory 里，可读、可诊断、可回滚。
- **vs code-as-policy**：保留 learned action model，只在 grasp / place 等接触丰富阶段调用；不是用程序替代动作。
- **vs VLA harness**：把在线 planner 移出 rollout，执行时不再 per-step 推理；代价是适应只能发生在 rollout 之间，而不是执行过程中。
- **vs 纯 prompt / memory**：skill 带可执行 repair 与 code library 指针，不只是给下一次提案的文本提示。
- **它是系统级适应，不是模型自进化**：整个进化循环里 $\theta$ 不变，变的是 code package、skill library 与 code library；权重只在 §4.5 的后训练里单独更新，且不回流。按 §4.5（p18）的 “the underlying action model remains frozen” 与 “Nothing flows back”，这属于 system-level adaptation，不能写成模型自己变强。

### 延伸阅读

以下链接只作定位与延伸，**读懂本节不依赖它们**：

- 00199 HarnessX（`../2606.14249-v3-harnessx/note.md`）：语言 agent 侧的通用 harness foundry，本文 §1 引用。
- 00218 HarnessPro（`../2610.26770-v2-harnesspro/note.md`）、00220 Harness²（`../2610.14224-v1-harness2/note.md`）：都在递归地改进或组合 harness，对象是语言 agent。
- 00212 RRSI（`../2609.24972-v3-rrsi/note.md`）、00214 Dream-RSI（`../dream-rsi/note.md`）、00192 RSI 导读（`../../blogs/awesome-rsi-understanding-rsi/note.md`）：递归自进化脉络，用于区分「改模型」与「改系统」。

---

## 主要结果

**设置**（§5.1，p18–19）：7 个设置，覆盖 4 类 embodiment、5 种动作接口；后端冻结，只进化 harness，进化在 development seeds 上做。LIBERO / LIBERO-PRO 的 50-seed 评测包含 15 个进化 seed；RoboCasa 每任务 20 seeds；robosuite 用 1–100（进化用 101–125）；BEHAVIOR-1K 的 zero-shot 1–25 与 evolution 26–35 分开。

| 设置 | 对照 | HarnessPAI | 差值 | 证据 |
| --- | --- | ---: | --- | --- |
| LIBERO overall | π0.5 96.9 | **98.1** | +1.2 pp | Table 4（p20） |
| LIBERO-PRO overall | Harness VLA (CC) 87.7；ASPIRE 71.7；π0.5 34.9 | **96.5** | +8.8 / +24.8 / +61.6 pp | Table 7（p37）、Figure 13（p21） |
| RoboCasa Atomic-Seen | WorldDreamer 65.0 | **92.2** | +27.2 pp | Table 5（p22） |
| robosuite avg | ASPIRE 81.0；Human 82.6；CaP-Agent0 68.3 | **96.3** | +15.3 / +13.7 / +28.0 pp | Table 6（p37） |
| VacuSim coverage | 初始 4.90（40×40 无家具）/ 11.7（25×25 有家具） | **63.76 / 53.92** | +58.86 / +42.22 pp | Figure 15/16（p23–24） |
| 执行成本（LIBERO-Goal Task1 Swap） | Harness VLA 1134.9 s | **49.2 s** | 23.1× | Figure 21（p27） |

![Figure 13：LIBERO-PRO 的分 suite 结果](assets/figure13-libero-pro.png)

*Figure 13（p21）：Object / Goal / Spatial 三个 suite 在 Swap / Task 两种扰动下的成功率。HarnessPAI 六个格子都在 93.8 以上；π0.5 在 Object/Task 只有 10.8、Goal/Task 29.0。*

1. **真正的增益在扰动与精细任务，不在标准 LIBERO**。98.1 只比 π0.5 的 96.9 高 1.2 pp，而且 π0.5 在 Object 上已是 100.0；98.1 主要来自 Goal +2.0、Spatial +1.6。相比之下，LIBERO-PRO 从 34.9 到 96.5，robosuite 的 Insert 从 ASPIRE 的 9% 到 83%、2A-Lift 从 71% 到 91%。Figure 13 的六个格子是 98.6 / 99.2 / 94.6 / 97.8 / 93.8 / 95.2（Object/Swap、Object/Task、Goal/Swap、Goal/Task、Spatial/Swap、Spatial/Task），都在 93.8 以上；π0.5 在 Object/Task 只有 10.8、Goal/Task 29.0。

2. **同一后端的前后差比跨论文对照更干净**。RoboCasa 的 65.0 → 92.2 是同一个 WorldDreamer 加不加 harness 的差；π0.5 的 96.9 → 98.1、DreamZero 的 0.6/9.6 → 73.4/84.4 同理。Table 5 里 Harness VLA (Codex) 的 91.6 来自另一套协议，论文自己说跨方法比较只能算 “evidence of a performance advantage”。

3. **跨 embodiment / 后端也能工作，但强依赖动作能力**。RoboCasa 是移动机械臂、BEHAVIOR-1K 是移动底座加人形上半身、VacuSim 是差速扫地机器人、MicroDuck 是足式直行。VacuSim 没有 VLA、没有 workflow graph、没有 perception 可选阶段，只靠 diagnostics 与 painted coverage 驱动改代码，最终策略执行时不需要 LLM 调用；MicroDuck 不改 PPO 权重，只加代码纠正，把 4 m 前进中最多 0.8 m 的横向漂移拉回接近零。

4. **BEHAVIOR-1K 的价值在「导航到完成」的 gap**：radio 导航 100%，zero-shot 任务 84%，8 轮 few-shot 到 100%；soda 导航 92%，任务 72% → 92%。也就是说，移动底座能到的 episode，closed loop 最后都能完成（p22–23）。

5. **程序能零样本迁移到另一个动作模型，但补不了底层动作差距**。在 LIBERO-Object 上用 π0.5 进化出的 harness 原封不动套到 DreamZero，只换 action-model 调用：Swap 0.6 → 73.4、Task 9.6 → 84.4（Table 15，p44）。方向是「代码能泛化、权重不能」，但 73.4/84.4 仍低于同 harness 套 π0.5 的 96.5；论文自己说 residual gap 反映 “the weaker underlying WAM”（p25）。

6. **harness 还能当数据源，但只是单向 SFT**。用 success gate 过滤的轨迹做监督微调：π0.5-LIBERO 在 LIBERO-PRO 的 60 个扰动任务上 34.9 → 73.7（seeds 0–39 训练、40–49 测试）；分 suite 的 Swap/Task 扰动上 Object 21.5 → 88.0、Spatial 50.0 → 82.5、Goal 32.5 → 54.5；DreamZero 平均 5.1 → 26.5。SFT 改善了 standalone WAM，但没有替代 harness。

**成本口径要一起读**：49.2 s 对 1134.9 s（23.1×）是**平均单次 rollout 时间**（每个条件 50 次 rollout 的均值）；Task 侧 53.2 s 对 978.1 s（18.4×）；7 GPU 并行版 7.7 / 8.3 s（147.4× / 117.8×），不是单卡加速。API 成本从 Swap 的 168.2243 美元、Task 的 200.4173 美元降到 0，这两个数字是**该条件 50 次 rollout 的合计**（token 数同为 50 次合计），不是单次成本；且这里的 0 只是 **online high-level LLM API charge**——perception、action-model inference、simulation、hardware 与 program development / lifecycle 成本都不计入（p27）。

---

## 边界与局限
**作者明确讨论的**：
- **依赖 atomic competence 与 success contract**：harness 只组织已有的物理能力，不制造缺失的低层能力；success contract 必须先写清 scope / goal / terminal state / non-success signals（§4.3、§6.2）。
- **不是通用修复**：目标 regime 是 repeated task，不是「任意新任务一次成功」；§6.2 明确写 “The framework is not a universal repair”。
- **模型反馈在本文是单向的**：没有把 fine-tune 后的模型重新包回 harness 再优化；作者说这是自然的后续方向，但本文未做（§4.5，p18）。在线感知也被列为脆弱性与进化成本的来源（§8）。

**读者根据证据的判断**：
- **没有真机结果**：实验全是仿真基准；MicroDuck 只给轨迹与误差，没有硬件部署协议。§2.4 标题写着 “Real-Robot Validation”，但那一节只做 related work 与动机。
- **LIBERO / LIBERO-PRO 的 50 seeds 含 15 个 dev seeds**：98.1 / 96.5 比完全 held-out 更乐观；BEHAVIOR-1K 与 robosuite 的进化/评测 seed 分开，这两处更干净。
- **跨方法比较协议不统一**：Harness VLA、ASPIRE、AtomVLA 的数字来自不同论文或设置；98.1 与 AtomVLA 97.9 只差 0.2 pp，没有置信区间，不能据此说显著更好。
- **没有方差 / 置信区间，也没有进化成本**：50 seeds 是固定评测种子，不是重复训练；coding agent、VLM 诊断、perception 进化、仿真机时、失败 candidate 的成本都没有汇总。
- **消融与发布不完整**：skill library 只在 3 个 task 上做了 with/without，三个可选阶段没有逐项 disable；VLM diagnoser 的误判率未量化；仓库 `runs/` 为空、`code_library/` 只有模板，进化后的程序未发布，也没有 license。

---

## 与其他工作的关系

- **00199 HarnessX**（arXiv:2606.14249）：同为 **Darwin Agent Team** 署名、作者有重合；HarnessX 是通用 agent harness foundry，本文把 harness 思路搬到 Physical AI，§1 引用了 HarnessX。
- **00218 HarnessPro**（arXiv:2610.26770）与 **00220 Harness²**（arXiv:2610.14224）：都在问「harness 能不能被自动改进」，对象是语言 agent 的 harness；本文的对象是 VLA/WAM 的物理程序，多了物理执行、success contract 与 post-training 反馈。
- **00212 RRSI / 00214 Dream-RSI**：都是 recursive self-improvement；本文的「进化单位」是 task code package，不是模型或 world model。
- **00227 ScientistTwo**：同样把「代码/程序」当作可执行、可审计的中间产物；区别是 ScientistTwo 的产物是论文加代码库，本文的产物是机器人任务程序加 skill library。
- **00192 RSI 导读**：本文可以放在 harness / RSI 脉络里读，但核心不是 model self-improvement，而是 **system-level adaptation**；不要把它误读成「模型自己变强」。

> 以上关系只作定位，不扩展为文献综述；本仓库尚未把本文并入 `docs/rsi-methods.md`。
