# 三条公式解决了什么问题？ / What does each equation do?

[中文全文](paper-zh.md) · [English paper](paper-en.md) · [LaTeX](equations/equations.tex) · [可运行例子 / Examples](case/rules.py) · [原片与判断 / Full case](case/method.md)


在第 810 帧，女摊主和戴红头带的男子一起托着龙虾。第 820 帧，女摊主已经松手。只写“画面里有龙虾”，就会漏掉这次交接。

<p align="center"><img src="case/f0790.jpg" width="152" alt="26.33 s" /> <img src="case/f0800.jpg" width="152" alt="26.67 s" /> <img src="case/f0810.jpg" width="152" alt="27.00 s" /> <img src="case/f0820.jpg" width="152" alt="27.33 s" /></p>

从左到右是第 790、800、810、820 帧。选图的程序把它们放进了同一批。模型看到男子接过龙虾、女摊主松手，就可以写清物件的去向。下文的重复提问只用来演示复用条件。

Frames 790, 800, 810 and 820 share a batch. The vendor and the man in the red headband both support the lobster in frame 810. By frame 820, only the man holds it. The duplicate question below illustrates the reuse rule. The ad itself had no exact repeat.

在项目根目录运行 `python case/rules.py` 查看三个算例。示例程序预先给定了对象和状态，实际补测由模型自己逐张识别。运行 `python case/audit.py` 复算对照结果。

Run `python case/rules.py` for the examples and `python case/audit.py` for the measured results. The example supplies the identities and states that the model had to infer in the actual run.

## 中文

### 3.1　每隔多少帧取一张图，一次发几张？

相邻画面往往很像。每帧都发会反复传送相同的背景，每次只发一张又要频繁调用模型。我们先按固定间隔取图，再按顺序把多张图放进一次请求。

<p align="center"><img src="equations/eq-01.png" width="600" alt="(1) Schedule the sample and batch" /></p>

从原片第 a 帧开始，每隔 d 帧取一张。采样序号 k 从 0 开始，sₖ 是对应的原帧号。每批最多放 m 张，bₖ 是从 1 开始的批号。⌊ ⌋ 表示向下取整，除出来的小数部分舍去。

原片共 2,195 帧，从第 0 帧起每 10 帧取一张，每批最多 29 张。k 取 81 时选中第 810 帧。81 除以 29 取整得 2，批号再加 1，就是第 3 批。紧接着的第 820 帧也在这一批。

**按式（1）取图，模型用 8 次请求看完 220 张采样图，首轮送图量比逐帧发送少 90.0%。**

### 3.2　每张图都看，怎样把变化写清楚？

连续几张图都写“有一只龙虾”，读者还是不知道谁拿走了它。我们让模型先记全每批的第一张图，后面逐张找出人和物，只记录发生的变化。

<p align="center"><img src="equations/eq-02.png" width="600" alt="(2) Write additions and departures" /></p>

Sₖ 和 Sₖ₋₁ 分别是当前图和上一张图里的事实，包含对象、位置或持有者、可见状态。∖ 表示去掉两边相同的事实。Δₖ⁺ 是新增的事实，Δₖ⁻ 是可以确认已不再成立的事实。

第 810 帧，女摊主和男子一起托着龙虾。第 820 帧，“两人一起托着”不再成立（Δₖ⁻），新增的是“男子独自抱着龙虾往右走”（Δₖ⁺）。颜色没变，不再写。模型按提示比较，遮挡处记为未知。

**与同图自由描述相比，按式（2）记录后新写全 6 项，原来写全的有 1 项变为部分描述，完整覆盖率净增 11.6 个百分点。**

### 3.3　同一张图又来了，能直接用上次的答案吗？

拿第 820 帧连续问两次“谁抱着龙虾”，输入和设置都相同，第二次就能取回原答。改问“龙虾是什么颜色”，即使图片相同，也要重新调用模型。

<p align="center"><img src="equations/eq-03.png" width="600" alt="(3) Call only on an exact miss" /></p>

qᵢ 是第 i 次请求。κ 用模型设置、提示、输入内容、图片字节和顺序生成请求标识。Hᵢ 是本次运行中同一步骤可复用的请求标识集合，起初为空。∉ 表示不在集合里。1[ ] 在条件成立时取 1，否则取 0。cᵢ 为 1 就发请求，为 0 就取回原答再检查。

这条广告没有可复用的请求。**第 7 节的本地实验用式（3）跳过重复请求，调用次数和词元用量各减少 15.0%，所有选择保持一致。**

三条规则各管一件事，抽帧减少送图，按变化记录帮助写清交接，复用答案减少重复调用。



## English

### 3.1  How often should we sample, and how many images go in one call?

Adjacent frames often repeat the same background. Sending one frame per call also creates many requests. We sample at regular intervals and send several images together in time order.

<p align="center"><img src="equations/eq-01.png" width="600" alt="(1) Schedule the sample and batch" /></p>

Start at frame a and take every dth frame. Sample k, counted from zero, comes from frame sₖ. A batch holds up to m images. Batch numbers bₖ start at one. The floor brackets round down.

With a = 0, d = 10 and m = 29, sample 81 is frame 810. Dividing 81 by 29 and rounding down gives 2, so the image goes in batch 3. Frame 820 follows it in the same batch.

**Equation (1) put 220 samples into eight initial calls, reducing image inputs by 90.0% compared with sending all 2,195 frames.**

### 3.2  How can short notes preserve a change of hands?

Repeatedly noting a lobster tells us little about who took it. Describe the first image in each batch in full. Inspect each later image and record what stopped being true and what became true.

<p align="center"><img src="equations/eq-02.png" width="600" alt="(2) Write additions and departures" /></p>

Sₖ and Sₖ₋₁ contain facts about the current and previous images, including object, location or holder, and visible state. The sign ∖ removes shared facts. Δₖ⁺ records additions and Δₖ⁻ records facts confirmed to have ceased.

In frame 810, the vendor and the man both support the lobster. In frame 820, joint support ends (Δₖ⁻) and he carries it to the right alone (Δₖ⁺). Its color need not be repeated. The prompt tells the model to compare visible facts and mark obscured details as unknown.

**On the same images, the follow-up using Equation (2) gained six complete events and lost one compared with free notes, raising coverage by 11.6 percentage points.**

### 3.3  When is a previous answer safe to reuse?

Suppose we ask twice who holds the lobster in frame 820. Identical requests can share an answer. Asking about the color of the lobster requires a new call even with the same picture.

<p align="center"><img src="equations/eq-03.png" width="600" alt="(3) Call only on an exact miss" /></p>

For request i, κ encodes the full request qᵢ, including settings, prompts, image bytes and order. Hᵢ contains keys for validated answers in this run of the same step. It starts empty. The symbol ∉ means absent. The indicator 1[ ] sets cᵢ to 1 for a new call and 0 to retrieve and recheck an answer.

The main ad had no exact repeats. **In the local test in Section 7, Equation (3) cut calls and tokens by 15.0% each without changing any choices.**

In short, sampling limits image traffic, change notes preserve handoffs, and exact reuse skips repeated questions.
