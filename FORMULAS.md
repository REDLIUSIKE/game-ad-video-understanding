# 公式与算例 / Equations and worked examples

[中文论文](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/paper-zh.md) · [English manuscript](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/paper-en.md) · [实验过程与视频 / Study replay](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/PROCESS.md) · [公式源码 / LaTeX](equations/equations.tex)

**同一批图，为什么记录里有的变化，成稿却没写出来？** 式（1）把看图和写作分开。式（2）和（3）决定什么时候调用模型。式（4）检查节省开销后还保住了哪些事实。式（5）和（6）单独研究跨帧匹配。下文沿用第 20 版的公式编号，另列三条统计关系。

**怎么读这六式？** 前三条广告用式（1）逐图记录。第四条广告先一次读入 17 张全图，再用式（2）组织局部复核，最后用式（4）检查成稿。式（3）验证能否复用完全相同的请求。式（5）和（6）一起解决图标配对，配对结果没有交给写作模型。

Equations (1)–(6) follow the manuscript. The first three ads used (1). The fourth used a shared 17-image call, local checks in (2) and a final audit in (4). Exact reuse (3) and icon matching (5)–(6) were independent tests.

[复算六个例子 / Trace the six examples](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/trace_workflow.py) · `python trace_workflow.py`

## 1　逐张发现对象，再串联变化 / From images to events

<p align="center">
  <img src="equations/eq-01.png" width="600" alt="Equation 1. Observe each frame independently and write the report from the ordered records.">
</p>

每张采样图 Iₜ 单独交给同一个模型 M，模型参数 θ 保持不变。指令 p 规定如何记录画面。枚举时，模型自己找出这张图里的对象，逐个填写名称、位置和可见状态。全部观察结束后，把记录 zₜ 连同帧号按时间顺序 S 排好，用指令 s 生成描述 y。

T1 的两行记录把 `vf-30` 和 `vf-50` 填进了名称栏。检查分隔符只能确认行格式，判断是不是同一人还得读位置和状态。第 30 帧记下“躺着”，第 50 帧记下“坐在床上”。模型把两条记录串成起身的动作。T3 也记下了红笔的起点和终点，按时间整理时却漏写了终点。

The model discovers the objects independently in each sampled frame. It receives no list of objects from a previous image. The second call type sees only the timestamped notes. In T1 the change in posture survived. In T3 the destination of the pen was lost.

**怎样查出信息丢在哪一步？ / Where was the evidence lost?**

<p align="center">
  <img src="equations/eq-evidence.png" width="600" alt="The count of linked events cannot exceed the count with evidence of both states.">
</p>

给定参照事件集合 E，变化前、后的状态在首轮记录里出现时，分别把 b⁻、b⁺ 记作 1，否则记作 0。乘积为 1 才算两端都有记录。左侧只计其中还能核实同一对象与先后顺序的事件。这个统计用来回查，模型看图时拿不到参照答案。

Among 14 changes, the paragraph descriptions captured both states for 0 and the itemized lists for 2. One of these two changes was fully described. The inequality bounds the number supported by linked evidence. A generated statement can still be unsupported.

[逐图记录 / Frame replies](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/examples/observations.csv) · [按事件核对 / Events](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/event_trace.csv) · [成稿 / Reports](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/examples/summaries.csv)

## 2　同一张图问几次 / Grouping questions

<p align="center">
  <img src="equations/eq-02.png" width="600" alt="Equation 2. Send one image and its attribute questions in one request per group.">
</p>

<p align="center">
  <img src="equations/eq-groups.png" width="600" alt="Separate calls count individual questions. Grouped calls count images with questions.">
</p>

素材、帧号、裁剪区域和复核条件一致的问题归入一组 g。A 的下标 g 指明组别，它列出该组要查的属性。G 是所有非空组的集合。分开问时，每个属性各调用一次。合问时，同一张图和它的全部问题只发一次。

T4a 第 40 帧先查持械状态，再查蓝白光效。程序按这个顺序读出两项答案。分问得到 N、N，合问得到 S、N。持械判断由不符合描述改为符合，光效判断不变。这一帧少送一次图，但输出从 213 增至 899 个词元，总用量从 1,184 增至 1,444 个。

T4a 有 9 张局部图，每张问 2 项。复核从 18 次减到 9 次。两边都要加一次观察和一次写作，全程分别是 20 次和 11 次。首图也消耗调用，但只作参照，评分用后 8 张图的 16 个答案。

At frame 40, grouping changed only the weapon answer. Despite one fewer image submission, total tokens for this frame rose from 1,184 to 1,444. Across nine crops, grouping reduced verification calls from 18 to 9. Across all stages, tokens fell from 55,345 to 50,635 while summed request time rose from 159.47 to 164.19 seconds. The separate calls also requested candidate scores, so timing differences cannot be attributed to grouping alone.

[请求明细 / Requests](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/requests.csv) · [全流程开销 / Costs](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/inference_costs.csv)

## 3　什么时候可以跳过一次调用 / Exact request reuse

<p align="center">
  <img src="equations/eq-03.png" width="600" alt="Equation 3. Issue a request only when its full key has no prior result.">
</p>

<p align="center">
  <img src="equations/eq-reuse.png" width="600" alt="With successful calls, the number of requests equals the number of distinct complete inputs.">
</p>

用 κ 标识完整请求，包括图像、问题、选项顺序、生成设置和模型环境。K 从空集开始，只保存本批已成功返回的请求。新请求需要调用，记为 1。命中已有记录时读取原答，记为 0。在每个不同请求第一次调用均成功的条件下，调用总数就是不同标识的个数。

在 `T1-10-0` 这一对中，第一张图命中已有答案，第二张图仍要调用。程序用两份答案重新判断这一对，选择仍为 AA，词元从 866 降到 433。

连续比较 A、B 和 B、C 两对图。若两次对 B 的单图问题完全相同，只需问 B 一次。若问题包含另一张图或引用上一次的内容，完整输入就变了。

The local test needed 51 calls for 60 single-image decisions. All 30 paired choices matched the recomputed choices. This measures consistency. The choices have no independent correctness labels.

[逐对选择 / Paired choices](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/reuse.csv)

## 4　原来写对的事实还在吗？ / Retention of complete facts

<p align="center">
  <img src="equations/eq-04.png" width="600" alt="Equation 4. The nonempty set of complete baseline facts must be a subset of the new set.">
</p>

F₀ 收集原方案完整写出的事实，F₁ 收集新方案完整写出的事实。需要先有事实可保留，再逐项检查有没有丢失。新增的事实另计。这个条件用于事后评价，还要单独检查新增错误。

在 T4a 的 10 项事实中，原来写全 7 项。合问后只保住 5 项，补回第 2 项，原来的第 9、10 项卡片变化都只写了一部分。因此 7 项变为 6 项的背后，实际有 2 项退步，1 项改善。

The grouped report fails the retention test. A net loss of one hides two losses and one gain. A passing result would still require a separate check for new errors.

[逐项查看第 2、9、10 项 / Compare items 2, 9 and 10](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/reports.csv)

## 5　图案移动后是否仍相同 / Comparing icon interiors

<p align="center">
  <img src="equations/eq-05.png" width="600" alt="Equation 5. Take the smallest normalized difference over allowed shifts of the icon interior.">
</p>

为判断图标身份，只比较内部图案，金边留到匹配完再判断。把两个小图案按允许的位移 u 对齐，计算重合区域 Ω 内的 RGB 平均绝对差，再除以 255。所有允许位移中最小的差值就是这对图案的距离。固定窗口只允许零位移。

第 570 帧到第 600 帧的图标 F，固定窗口距离为 0.10459，局部对齐后为 0.05432。在阈值 0.10 下，前者被排除，后者留下。把固定窗口阈值放宽到 0.14 也会留下这对图标。

The border is an attribute under test. Matching uses the interior only. For icon F in frames 570 and 600, the distance crosses the 0.10 cutoff after alignment. The relaxed 0.14 threshold was tried after inspecting the errors.

[图案距离 / Distances](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/distances.csv) · [位置与半径 / Windows](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/windows.csv)

## 6　多张相似卡片如何一一对应 / Assigning identities

<p align="center">
  <img src="equations/eq-06.png" width="600" alt="Equation 6. Minimize total displacement among maximum matchings within 0.02 per match of the lowest appearance cost.">
</p>

先排除外观差太大的候选，再找能配成最多 k 对的一对一方案。用 C 表示总外观差。最优外观差为 C∗，允许的额外差值为 0.02k。在这个范围内，选图标中心总位移最小的方案。

第 450 帧到第 480 帧可以配成 3 对。交换前两个位置的总外观差最小，为 0.15132。式（6）允许的上限为 0.15132 + 0.02 × 3 = 0.21132。保持顺序的总差为 0.15728，也在范围内。保持顺序的总位移是 264.90 像素，交换则是 509.56 像素，因此保留原顺序。

第 160 帧亮的是中间的 B，到第 170 帧它已移到左侧，中央亮起的是 C。只按最近位置会把 B 连到 C。在阈值 0.10 下，固定窗口加位置认对 34/36，局部对齐加位置认对 36/36。把固定窗口阈值事后放宽到 0.14，同样得到 36/36。

For a fixed maximum match count, choose the smallest total displacement among assignments whose total appearance cost is within 0.02 per match of the minimum. From frame 450 to 480, both candidates fall below 0.21132. Keeping the slot order requires 264.90 pixels of travel versus 509.56 for swapping the first two icons. The identity labels confirm the choice after matching. Both the fixed and the aligned windows with the position tie-break matched the correct icon in all 12 cases where its highlight changed at the 0.10 threshold. The two extra correct matches involved the same unchanged icon F.

[逐项匹配 / Matches](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/matches.csv) · [图标与高亮 / Labels](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/reference.csv) · [复算说明 / Reproduction](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/DATA.md)
