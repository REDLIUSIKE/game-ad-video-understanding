# 从原片到成稿 / From source footage to the final report

[中文论文](paper-zh.md) · [English manuscript](paper-en.md) · [公式与算例 / Worked equations](FORMULAS.md) · [73 秒原片 / Watch the ad](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/case/source.mp4) · [数据说明 / Data guide](DATA.md)

## 开发版工作流
### A.1　开发版工作流怎样把原片变成一份拆解稿？

在企业工作台里上传一条视频，要求“拆一下这条片子”，就可以启动素材分析。程序负责取图、安排任务、核对依据和合并结果。DeepSeek Flash 负责观察画面、复核有歧义的动作、写稿和选择标签。完整流程如下。

### 第一步　确认要看哪条片子，哪些工作已经做过

系统先核对素材和项目。看已有报告时，可以读整份，也可以只取指定片段。只要求重写报告时，沿用选定版本的证据、描述和标签。只有分析新片，才需要从原片重新取图。

### 第二步　图像和声音分开处理，保留同一条时间线

程序按播放顺序给原帧编号，保留显示时间。按式（1）在连续片段内抽帧、分批，遇到时间缺口就另起一段。画面文字由独立线路识别。每批资料一就绪就能送去观察，不必等后面几批。与此同时，另一条线路提取原声、转写对白并标出时间。

### 第三步　每批从头找人和物，逐张核对状态

每批独立看图。模型自己找出每张图里的人、物和环境变化，记录位置、动作、由谁拿着以及对应图号。没有预设的物件清单。只有看得出是同一对象、关系和状态都没变，才把多张图合记成一段。换手、变形或重新出现，都要另记。

式（2）把这条记录要求写成前后两组事实的差异。实际执行时由提示引导模型判断，程序核对图号和依据。按式（3），同一观察步骤内的常规请求完全相同时，程序可以取回先前通过检查的回答，再校验一次。

### 第四步　把相邻两批接起来，查清楚有没有漏看

相邻两批和所需的声音资料就绪后，系统就能对照前一批的结尾和后一批的开头。遇到身份、动作或交接不清的地方，复核时回看两侧原图，必要时再补看。仍看不清就保留疑点。其他批次可以继续观察。

各批观察和原声资料收齐后，程序还会根据本片证据查找业务知识、项目方法和相关案例，供核对时参考。程序汇合两路结果，按原片时间把同一对象的记录接起来，保留变化前后的状态，标出缺图或缺少依据的区间。

### 第五步　还原时间线，写报告、选标签并归档

模型先按播放顺序还原整条片子，再让两项工作同时进行。一边按场景写报告和逐镜脚本，检查后只修正有问题的内容。另一边根据同一份描述选择形式和元素标签。程序确认报告与标签引用了同一版描述，再把证据、描述、报告和标签一起存档，交付整份报告或指定片段。

第 4 至 6 节只比较选图、观察、复核与成稿。声音、文字识别、知识检索、标签和归档均不计入主案例的效果和耗时。

### A.2　开发版怎样安排这 8 批画面？

把这条 73.17 秒广告交给开发版，程序从第 0 帧开始，每 10 帧取一张，到第 2,190 帧结束。220 张图按时间顺序分成 8 批。每批最多 29 张，前 7 批各 29 张，末批 17 张。

**表 1　开发版把图片分批，再把相邻两批配起来复核**

| 环节 | 输入 | 安排方式 |
| --- | --- | --- |
| 抽帧 | 2,195 帧 | 每 10 帧取一张，共 220 张 |
| 分批观察 | 220 张图 | 7 批 × 29 张，加末批 17 张 |
| 交界复核 | 8 批记录 | 第 1、2 批配对，第 2、3 批配对，依次共 7 处 |

**一批装几张图，和同时能处理几批，由两个参数分别控制。** 开发版的观察与交界复核共用 29 个并发名额。拿原片时间戳做调度检查时，我们让 8 批都就绪，程序一次启动了 8 个观察任务。先让第 4、5 批返回，程序就安排这两批的交界复核，其他批次仍在处理。

这次检查用模拟返回验证任务顺序，没有调用模型。实际同时发出多少请求，取决于各批何时就绪和当时有多少空位。

### 论文实验怎样调度，实际同时发了几批？

为了让自由描述（B）、结构化核验（C）和按变化记录的补测（C2）在相同条件下看图，实验程序统一限制为 3 批并发。逐次核对请求的发出和返回时间，三组首轮的并发峰值都是 3。

**表 2　DeepSeek Flash 补测 C2 的首轮请求。时间从第一批发出算起，单位为秒。**

| 批次 | 原帧范围 | 张数 | 发出 | 返回 | 接替哪一批 |
| --- | --- | --- | --- | --- | --- |
| 1 | 0–280 | 29 | 0.000 | 50.763 | — |
| 2 | 290–570 | 29 | 0.000 | 56.091 | — |
| 3 | 580–860 | 29 | 0.000 | 24.491 | — |
| 4 | 870–1150 | 29 | 24.493 | 78.786 | 3 |
| 5 | 1160–1440 | 29 | 50.765 | 126.630 | 1 |
| 6 | 1450–1730 | 29 | 56.093 | 124.531 | 2 |
| 7 | 1740–2020 | 29 | 78.787 | 142.228 | 4 |
| 8 | 2030–2190 | 17 | 124.532 | 174.285 | 6 |

先发第 1、2、3 批。第 3 批在 24.491 秒先返回，2 毫秒后就发出第 4 批。第 1、2 批此时仍在处理。谁先完成就补上下一批，最后按原片顺序写稿。

<p align="center"><img src="case/timing.png" width="840" alt="第 1 批之后发第 5 批。第 2 批之后依次发第 6、8 批。第 3 批之后依次发第 4、7 批。" /></p>

每行代表一个并发名额。数字是批号，色块长度是从发出到返回的时间。图中只统计首轮看图请求。

[查看三组全部 24 批的发出和返回时间](case/schedule.csv) · [按请求记录复算](case/schedule.py)

## 沿着同一件事回查

| 核对什么 | 查看哪一步 |
| --- | --- |
| 谁带走了鱼竿？ | [同一条动作在核验前后的变化](case/trace.md) → [C 组写稿材料](case/C-notes.txt) → [C 组报告](case/C.txt) |
| 木筏上的篷布何时撑开？ | 关键的第 1,160、1,170 帧都在第 5 批。逐条对照 [B 的记录](case/B-notes.txt) 和 [C2 的记录](case/C2-notes.txt)，再看 [B 的成稿](case/B.txt) 和 [C2 的成稿](case/C2.txt) |
| 换一种记录方法，哪些事件补全了？ | [中文逐项对照](case/zh.md) · [原始判定](case/events.csv) · [汇总](case/summary.csv) |

## Development workflow

### A.1  How the development workflow turns a video into a report

A user can attach one video to the workbench and ask for a breakdown. The application selects images, schedules tasks, checks references and combines the results. DeepSeek Flash observes the scene, revisits ambiguous actions, writes the report and assigns labels.

### Step 1. Identify the video and any work already done

The user can open a whole saved report or selected segments. A rewrite uses the evidence, description and approved labels of the selected revision. A fresh analysis starts from the video after the project and source have been checked.

### Step 2. Prepare pictures and sound on the same clock

The program indexes display frames and keeps their timestamps. Equation (1) restarts after a gap in the source clock. Text in the picture is read separately. Each batch can proceed as soon as its own inputs are ready. In parallel, the audio branch extracts the soundtrack and timestamps the dialogue.

### Step 3. Identify subjects afresh in every batch

There is no supplied roster. The model locates people, objects and background changes in every sampled image and records actions, positions, holders and frame references. It extends a record only while identity, relationships and state remain clear and stable. A handoff, transformation or reappearance starts a new record.

Equation (2) describes a difference in facts. A prompt guides the model in recognizing the change. The application checks the evidence and frame references. Under Equation (3), it can reuse a validated answer to an identical routine request in the same observation step and checks it again.

### Step 4. Connect adjacent batches and locate gaps

As soon as two neighbors and the required audio evidence are ready, the reviewer can examine the join while other batches continue. It checks source images on either side of an uncertain identity or handoff, requests additional frames if needed and leaves unresolved details open.

Once all observations and sound are available, a parallel lookup finds domain guidance, project methods and references to relevant cases. The program then links records for the same subject in video order, preserves the states before and after each change and flags gaps in images or evidence.

### Step 5. Turn the timeline into a report, labels and a saved revision

The model first writes a chronological account. Two branches then run in parallel. One writes the scene report and shot list and repairs flagged passages. The other assigns format and content labels from the same account. The program checks that both cite the same revision, archives the evidence and outputs together and returns the full report or selected segments.

The case study in Sections 4–6 isolates visual inspection, notes, review and writing. The results and times exclude audio, text recognition, knowledge retrieval, labeling and archiving.

### A.2  How the development workflow schedules eight batches

For this 73.17 s ad the development workflow takes every tenth frame from 0 to 2,190. Its 220 images fill eight chronological batches. The first seven contain 29 images each and the last contains 17.

**Table 1. From individual pictures to batches and neighboring pairs**

| Stage | Input | Scheduling rule |
| --- | --- | --- |
| Sampling | 2,195 frames | Every tenth frame gives 220 images |
| Observation | 220 images | 7 batches of 29 plus 1 of 17 |
| Review | 8 sets of notes | 7 joins, from batches 1–2 through 7–8 |

**Batch size and concurrency are separate settings.** Observation and review share 29 slots. In a scheduler check using the source timestamps, all eight batches were ready and all eight tasks started. When batches 4 and 5 finished first, their review began while the other batches were still active.

The check used simulated completions without calling the model. Actual requests depend on input readiness and available slots.

### Measured concurrency in the study runs

The study capped observation at three concurrent calls for free notes (B), structured review (C) and the exploratory change notes (C2). Dispatch and return times confirm a peak of three outstanding calls in each first pass.

**Table 2. Initial calls in the DeepSeek Flash follow-up C2. Seconds since the first dispatch.**

| Batch | Source frames | Images | Start | End | Follows batch |
| --- | --- | --- | --- | --- | --- |
| 1 | 0–280 | 29 | 0.000 | 50.763 | — |
| 2 | 290–570 | 29 | 0.000 | 56.091 | — |
| 3 | 580–860 | 29 | 0.000 | 24.491 | — |
| 4 | 870–1150 | 29 | 24.493 | 78.786 | 3 |
| 5 | 1160–1440 | 29 | 50.765 | 126.630 | 1 |
| 6 | 1450–1730 | 29 | 56.093 | 124.531 | 2 |
| 7 | 1740–2020 | 29 | 78.787 | 142.228 | 4 |
| 8 | 2030–2190 | 17 | 124.532 | 174.285 | 6 |

Batch 3 returned at 24.491 s. Just 2 ms later batch 4 started while 1 and 2 were still active. The next batch took each free slot. Writing followed video order.

<p align="center"><img src="case/timing.png" width="840" alt="Batch 5 follows 1. Batches 6 and 8 follow 2. Batches 4 and 7 follow 3." /></p>

Each row is a slot. Bars show batch numbers and elapsed time for the initial client calls only.

[Dispatch and return times for all 24 batches](case/schedule.csv) · [Reconstruct from call records](case/schedule.py)

## Trace a single event

- **Who took the rod?** Follow [the observation before and after validation](case/trace.md), [what reached the writer](case/C-notes.txt) and [the report](case/C.txt).
- **When did the canopy open?** Compare [notes B](case/B-notes.txt) and [notes C2](case/C2-notes.txt) in batch 5 (frames 1,160 and 1,170), then [report B](case/B.txt) and [report C2](case/C2.txt).
- **Which events changed?** See [all 43 decisions](case/method.md), [the four reports](case/summary.csv) and [the individual calls](case/calls.csv).

## 两项本地检验 / Local Qwen3-VL-2B-Instruct tests

| 论文 / Section | 回放或记录 / Material | 核对方法 / Check |
| --- | --- | --- |
| §7.1 | [人物起身 / Posture](examples/videos/T1.mp4) · [战斗 / Battle](examples/videos/T2.mp4) · [红笔移动 / Pen](examples/videos/T3.mp4) | [首轮回答 / Initial replies](examples/observations.csv) → [成稿 / Reports](examples/summaries.csv) → [14 处变化 / 14 changes](event_trace.csv) |
| §7.2 | [逐对记录 / Paired decisions](reuse.csv) | [调用与用时 / Costs](inference_costs.csv) · [复算 / Check](audit_calls.py) |

## 复算 / Reproduce the measurements

下载项目原文件后从项目根目录执行。以下脚本只读已有记录，不发起模型调用。开发版的调度检查使用模拟返回，实验请求的计时表则从日志重建。

Run the commands below from a repository copy with the actual media files. They check archived results without a model call. The development scheduler check used simulated completions. The study timing table uses the recorded request intervals.

```sh
python case/schedule.py
python case/audit.py
python case/rules.py
python audit_events.py --check
python audit_calls.py --check
python check_examples.py
```

[附加片段离线回放包 / Supplementary media](examples/Game-Ad-Study-Replay.zip) · [校验值 / Checksums](SHA256SUMS) · [原始数据集 DOI / Source dataset DOI](https://doi.org/10.57967/hf/12639)

Source footage and excerpts are shared with permission for this study. Rights remain with their respective owners. Private model instructions, workplace code and knowledge-base contents are excluded.
