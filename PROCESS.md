# 实验回放 · Game ad study replay

## 73 秒主案例 / Full-length case

[原片 / Watch the video](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/case/source.mp4) · [中文逐项对照](case/zh.md) · [English evidence and method](case/method.md) · [请求明细 / Calls](case/calls.csv) · [三条规则 / Equations](FORMULAS.md)

先看黑背心男子拿着鱼竿离开时，红背心男子从哪里走过来。对照[核验前后的四条记录](case/trace.md)，可以看到模型原先写了什么、写稿时又收到了什么。再看[第 810 帧和第 820 帧](FORMULAS.md)，核对女摊主怎样把龙虾还给戴红头带的男子。

| Method | Full events | Model tokens | Active seconds | Original answer |
| --- | --- | --- | --- | --- |
| A · 自主查看 / Autonomous | 1 of 43 | 285,889 | 89.55 | [A](case/A.txt) |
| B · 固定抽帧 / Fixed grid | 34 of 43 | 164,128 | 123.83 | [B](case/B.txt) |
| C · 结构化核验 / Structured | 33 of 43 | 453,487 | 467.13 | [C](case/C.txt) |
| C2 · 按变化记录 / Follow-up | 39 of 43 | 223,365 | 218.84 | [C2](case/C2.txt) |

A 的写作要求更宽泛。表中只统计成稿完整描述的目标事件，其他说法要另外核实。C2 是在 B 基础上追加的补测，只改了第一轮怎样记。第 14 项中，B 和 C 写出了投料动作，C2 只写了前后状态。计时时，并行请求的重叠时段只算一次，准备和停顿不计入。

The open request in A allowed a broader report. Coverage counts specified events and leaves extra claims ungraded. C2 was an exploratory rerun. It missed item 14, which both B and C had covered. Active time counts overlapping request intervals once and excludes idle gaps. Run `python case/audit.py` from the root.

## 补充实验 / Separate studies on other ads

[播放 T1](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/videos/T1.mp4) · [播放 T2](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/videos/T2.mp4) · [播放 T3](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/videos/T3.mp4) · [播放 T4a](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/videos/T4a.mp4) · [播放 T4b](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/videos/T4b.mp4) · [下载交互回放 / Offline replay](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/Game-Ad-Study-Replay.zip?download=true)

**先看 T1 的两张图。** 同样的六张图，为什么一份成稿写对了人物从躺到坐的变化，另一份却写错了？下面可以沿着原帧、首轮回答、成稿和评分逐项核对。下载并解压回放包，打开其中的 HTML 文件即可左右切换采样帧，也能播放对应的无声片段。

Start with the two stills below. Each came from an actual model input. Follow the frame number into the first response, the summary and the paired rating. For the interactive version, extract the replay ZIP and open the enclosed HTML file. It runs offline. The interface is bilingual and the original model outputs are in Chinese.

## 1　同一张图，两种记录方式 / What did the model record?

| T1 · 帧 / Frame 30 | T1 · 帧 / Frame 50 |
| --- | --- |
| [![T1-030](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/frames/T1-030.jpg)](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/frames/T1-030.jpg) | [![T1-050](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/frames/T1-050.jpg)](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/frames/T1-050.jpg) |

第 30 帧两种回答都写到左侧人物躺在床上。到第 50 帧，段落描述仍写“一人在床铺上蜷缩着”，枚举则写“男子坐在床上”。最终描述把姿势从冲突改为完整，手捂口鼻的动作仍写错。附表 A1 将两个动作分别记作 T1-3 和 T1-4。

At frame 50, the paragraph still described the person as curled up. The list recorded the person sitting up. Both summaries from that list captured the change in posture. The hand movement remained incorrect. The two actions have separate ratings.

| 片段 / Clip | 原片帧号 / Source frames | 需要核对的变化 / What to inspect |
| --- | --- | --- |
| [T1 · 人物起身](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/videos/T1.mp4) | 0–50 · 30 fps | Compare frames 30 and 50. Did the posture and the hand movement both survive? |
| [T2 · 战斗特效](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/videos/T2.mp4) | 0–50 · 30 fps | A purple pattern appears in the notes. Did the report convey the change from orange light? |
| [T3 · 红笔移动](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/videos/T3.mp4) | 0–50 · 25 fps | Compare the pen on the right at frame 0 and the hand holding it at the upper left at frame 10. |
| [T4a · 属性与卡片](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/videos/T4a.mp4) | 0–175 · 30 fps | The API run ends at 160. The separate card comparison continues to 175. |
| [T4b · 多排图标](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/videos/T4b.mp4) | 420–600 · 30 fps | A second window of T4 for icon matching. The first local frame is source frame 420. |

区间两端均包含。五段来自 Gampex / Artstrio 模板库中的四条游戏广告。短片保留了采样间隙，供人回看上下文。模型没有逐张读取片段里的所有原帧。原音轨未进入实验，片段已静音。涉及视觉变化的评分不含三个依靠读字或数字判断的项目。

The four ads come from the Gampex / Artstrio library. The excerpts are silent H.264 viewing copies with inclusive, zero-based source frame numbers. Playback includes intermediate frames for context. For pixel-level inspection, use the archived images in the [frame index](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/examples/frames/metadata.csv). The video files are re-encoded. Frame numbers reset for each source ad.

## 2　从逐图回答到最终描述 / From frame replies to reports

1. 分别从 T1、T2、T3 取第 0、10、20、30、40、50 帧。每张图独立调用 Qwen3-VL-2B-Instruct 两次。一组段落描述，另一组由模型自己列出对象、位置和状态。没有预填对象清单。
2. 每个片段的六份文字记录按帧号排列。模型只读文字，分别按时间整理或先辨认同一对象再整理。每条广告得到四份成稿，三条共 12 份。
3. 对照 14 处可见变化，先给成稿评分，再回查首轮记录。参照与评分由 AI 辅助完成，尚无独立人工盲评。原始回答中的内容可能有误。

Each of 18 images yielded two independent replies. For each ad, two sets of notes were each summarized in two ways. The resulting 12 reports are alternative accounts of the same three openings. They do not constitute 12 separate videos.

[原始中文指令 / Prompts](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/examples/instructions.csv) · [36 条逐图回答 / Replies](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/examples/observations.csv) · [12 份成稿 / Reports](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/examples/summaries.csv) · [14 处逐项评分 / Ratings](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/event_trace.csv) · [词元和耗时 / Costs](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/inference_costs.csv)

**如何读截断记录。** `answer` 保留原始回复，`passed_to_summary` 是进入整理阶段的文字。T2 第 40 帧和 T3 第 0 帧的枚举达到 384 个生成词元上限，进入整理前各去掉最后一行。四份成稿也达到 640 个词元上限，表格用 `stop=length` 标出。

For illustration, T3 has a start and a destination in the itemized notes. Its time-based report omits the destination. Its object-based report omits the move. Both reports ended normally. The length limit alone cannot explain every omission.

| T3 · 帧 / Frame 0 | T3 · 帧 / Frame 10 |
| --- | --- |
| [![T3-000](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/frames/T3-000.jpg)](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/frames/T3-000.jpg) | [![T3-010](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/frames/T3-010.jpg)](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/frames/T3-010.jpg) |

## 3　局部复核与整篇描述 / Local checks and the final account

T4a 使用企业接口调用 DeepSeek Flash。第 0 到 160 帧每隔 10 帧取一张，共 17 张，一次送入。局部复核每隔 20 帧取一张。第 0 帧作参照，后八张图各检查两个属性。9 张图全部计入成本，评分分母为 16。

| 比较 / Outcome | 分开问 / Separate | 同图合问 / Grouped |
| --- | --- | --- |
| 复核调用 / Verification calls | 18 | 9 |
| 与暂定参照相符 / Check agreement | 8 / 16 | 11 / 16 |
| 全程调用 / Calls including writing | 20 | 11 |
| 最终写全 / Complete facts | 7 / 10 | 6 / 10 |

合问后，持械状态多答对 3 项。原本完整的 7 项成稿事实只保住了 5 项，补回 1 项，另有 2 项卡片细节变成部分提及。两处变化涉及不同对象，无法推断前者导致后者。

The extra matching checks concerned the weapon. Two facts that lost detail in the report concerned the cards. These are different targets. The original order and the reversed order are recorded separately. Only the original order led to a grouped report. Separate requests also asked for candidate scores.

[局部复核图 / Crops](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/tree/main/examples/crops) · [16 个回答 / Attribute decisions](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/attributes.csv) · [10 项成稿事实 / Report coverage](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/reports.csv) · [调用记录 / Call records](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/requests.csv)

## 4　先认图案，再看金边 / Following the same card

| T4 · 帧 / Frame 150 | T4 · 帧 / Frame 160 | T4 · 帧 / Frame 170 |
| --- | --- | --- |
| [![T4-150](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/frames/T4-150.jpg)](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/frames/T4-150.jpg) | [![T4-160](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/frames/T4-160.jpg)](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/frames/T4-160.jpg) | [![T4-170](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/frames/T4-170.jpg)](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/frames/T4-170.jpg) |

第 150 帧右边的图案，到第 160 帧移至中间并亮起。第 170 帧它已在左边，金边换到了另一张卡。T4b 再比较多排卡片。这组匹配实验独立进行，没有把结果输入第 3 节的写作请求。

The card study uses 12 main frames and four supplementary frames. Two main frames also appear among the 17 initial observations. The 49 archived images therefore comprise 35 observation frames plus 14 additional images. The nine verification crops are counted separately. The two excerpt windows of T4 come from the same source ad.

[图标参照 / Icon labels](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/reference.csv) · [36 个主要对应和 6 个补充对应 / Assignments](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/matches.csv) · [图标差异 / Distances](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/distances.csv)

## 5　重复请求 / Reusing the same request

另一次本地测试比较了 30 对判断。只有图像、问题、选项顺序和运行设置均一致时，才取回单图原答，随后重新决定每对的结果。60 次调用降至 51 次，30 对选择相同。测试包含读字项目，检查的是复用前后是否一致，未独立判断正确率。

A separate local test measured agreement after exact request reuse. Nine calls were avoided and all 30 paired choices matched. These choices have no independent correctness labels. [Paired reuse records](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/reuse.csv)

## 6　复算与公开范围 / Reproduction and scope

运行 [`python trace_workflow.py`](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/trace_workflow.py) 可复核补充实验的记录和判断。前三条广告逐图观察，第四条先一次读入 17 张图。请求复用与图标匹配分别验证，两者没有接入第四条广告的写作步骤。

The trace follows six worked examples. The first three ads used independent image requests. The fourth used a single 17-image request before local checks. Reuse and icon matching were tested separately.

从项目根目录执行以下命令即可核对文件、词元、时间以及逐项结果。无需安装模型。Use Python 3.9 or later from a local copy with the actual media files downloaded.

```sh
python check_examples.py
python trace_workflow.py
python audit_events.py --check
python audit_calls.py --check
python reproduce.py
python build_matches.py --check
python build_overview.py --check
```

以下范围仅适用于补充实验。公开内容包括授权实验片段、存档帧、局部图、三条广告的本地模型输入指令与文字回复，以及第四条广告的逐项判断和成本。这四条未附带完整广告、企业原始对话、私有代码、账号信息、密钥或内部知识库。片段和截图的原有权利归各自权利人，本项目未另授素材的转载、训练或商业使用许可。

The supplement covers four ads from earlier runs. It includes research excerpts and frame images shared with permission, selected local prompts and responses, and the recorded decisions and costs from the enterprise run. This separate supplement excludes full-length source ads and proprietary service logs. Rights in the underlying media remain with their respective owners. The project grants no additional media license.

[中文论文](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/paper-zh.md) · [English manuscript](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/paper-en.md) · [数据说明 / Data dictionary](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/DATA.md)
