# 三条规则怎样改变调用 / How the three rules affect inference

[中文全文](paper-zh.md) · [English paper](paper-en.md) · [LaTeX](equations/equations.tex) · [可运行例子 / Examples](case/rules.py) · [原片与判断 / Full case](case/method.md)

在仓库根目录运行 `python case/rules.py` 可检查三个小例子。第二个例子预先给定对象身份，实测让模型自己识别。运行 `python case/audit.py` 可复算正式记录。

Run `python case/rules.py` for the examples. The toy example supplies object identity. In the run the model inferred it. Use `python case/audit.py` for the actual records.

## 中文

### 3.1　先排好每张图的位置，再分批送入模型

<p align="center"><img src="equations/eq-01.png" width="600" alt="(1) Schedule the sample and batch" /></p>

a 是连续片段的起始帧号。k 是这段里的采样序号，从 0 开始。d 是两张采样图相隔的原帧数。sₖ 是第 k 张采样图对应的原帧号。m 是每批最多容纳的图片数。bₖ 是批号，从 1 开始。⌊ ⌋ 表示向下取整。

本例 a 为 0，d 为 10，m 为 29。原帧 280 排在第一批末尾，290 是第二批开头。按这个间隔，2,195 帧中选出 220 张，比逐帧送图少 90.0%。初看只需 8 次请求。每张都要看，一次请求可以看多张。时钟有缺口就另起一段。

### 3.2　逐张找对象，写的时候只记变化

<p align="center"><img src="equations/eq-02.png" width="600" alt="(2) Write additions and departures" /></p>

Sₖ 是模型在第 k 张采样图上看到的一组事实。每条写对象、所在位置或持有者、可见状态。Sₖ₋₁ 是上一张的记录。符号 ∖ 表示从左边去掉两边都有的事实。Δₖ⁺ 留下本次新增的事实，Δₖ⁻ 留下上次有、本次已不再成立的记录。

首图记全。龙虾从秤上到了顾客手中，就同时记下“离开秤盘”和“顾客接走”。若被挡住，只记看不清。每批重新观察，不把上一批当成固定名单。模型按这条指令判断两张图中是不是同一个对象。补测比普通分批多写全 6 项、少写全 1 项。

### 3.3　完全相同、已经核验过的请求才复用

<p align="center"><img src="equations/eq-03.png" width="600" alt="(3) Call only on an exact miss" /></p>

i 是请求顺序，qᵢ 是当前完整请求。κ 是把请求转成比对键的函数，比较模型设置、系统和用户提示、输入内容、图片字节及顺序。Hᵢ 是同一节点本次运行中已接收且可复用的键集合，初始为空。∉ 表示不在集合里。1[ ] 在括号内成立时取 1，否则取 0。cᵢ 为 1 就调用模型，为 0 就取原答重新校验。

同一张鱼的图，问颜色和问位置仍要分别算。失败、缺图、修复请求和独立复测不复用。本例没有命中。第 7 节的本地测试中，相同请求复用后，调用与词元均减少 15.0%。


## English

### 3.1  Schedule pictures and assign them to batches

<p align="center"><img src="equations/eq-01.png" width="600" alt="(1) Schedule the sample and batch" /></p>

a is the first original frame of a continuous span. k counts samples from zero. d is the stride in original frames and sₖ is the selected frame number. m is the maximum pictures per batch. bₖ counts batches from one. The floor brackets round down.

Here a is 0, d is 10 and m is 29. Frame 280 ends the first batch and 290 opens the second. Eight first-pass calls carry 220 pictures, 90.0% fewer than sending all 2,195 frames. A gap in the source clock starts a new span.

### 3.2  Inspect each picture and write what changed

<p align="center"><img src="equations/eq-02.png" width="600" alt="(2) Write additions and departures" /></p>

Sₖ is the set of observed facts at sample k. Each fact names an object, its location or holder, and its visible state. Sₖ₋₁ is the preceding set. The backslash keeps items on the left that are absent on the right. Δₖ⁺ lists newly seen facts. Δₖ⁻ lists earlier facts no longer supported in this view.

Start each batch with the full visible state. When a customer takes a lobster, record both the empty scale and its new holder. If the view is blocked, mark uncertainty. The exploratory prompt asks the model to recognize equivalence. It gained six complete events over ordinary notes and lost one. No program subtracts strings.

### 3.3  Reuse an identical, validated request

<p align="center"><img src="equations/eq-03.png" width="600" alt="(3) Call only on an exact miss" /></p>

i counts requests and qᵢ is the whole current request. κ makes a key from model settings, both prompts, payload and ordered image bytes. Hᵢ contains eligible keys already accepted in this node run and starts empty. The symbol ∉ means absent from the set. The indicator 1[ ] returns one when true and zero otherwise. A value of one for cᵢ dispatches a call. Zero retrieves the response for validation again.

Different questions on the same image require separate answers. Exclude errors, gaps, repairs and independent repeats. The featured run had no hits. Section 7 found 15.0% fewer calls and tokens in a separate local test.
