# Evidence and data dictionary

## Main case, Section 4 and Tables M1–M3

[Complete video and event review](case/method.md) · [中文核对表](case/zh.md) · [Event decisions](case/events.csv) · [Per-call records](case/calls.csv) · [Summary](case/summary.csv) · [Changes during validation](case/trace.md)

Run `python case/audit.py` to audit the full-length case. The `case/` files are separate from the four archived ads below. The root `events.csv` and `case/events.csv` cover different samples. The latter uses F, P, X and M for full, partial, contradiction and missing. The original notes use L as shorthand for C2. Published call tables cover the four completed runs in the paper. No sums across tasks are meaningful.

## 对照视频和原始回答 / Inspect the recordings

从 [实验过程](PROCESS.md) 选择片段。下载完整目录后可直接打开 `examples/index.html`。也可单独下载回放包，解压后离线打开里面的 HTML。片段来自获准分享的四条广告，保留原片帧率和采样点之间的画面，去掉了音轨。第 4 条分成两个不连续的区间。检查像素细节时请用归档图片，播放视频经过转码。

The [study walkthrough](PROCESS.md) links the recordings to the original observations. The two metadata tables use file names relative to their own folders. The Hub indexes add public media URLs. All indices refer to the source ad and start at zero.

| Hub configuration | File | What one row represents |
| --- | --- | --- |
| clips | `examples/clip_index.csv` | One of five excerpts. Both endpoints are included. Frame lists record first-pass images and the separate card study. |
| frame_index | `examples/frame_index.csv` | One of 49 unique archived images. Two images served both studies. The nine crops are separate. |
| frame_replies | `examples/observations.csv` | One of 36 replies to a single image from T1–T3. The image path is relative to `examples/`. |
| summaries | `examples/summaries.csv` | One of 12 text-only reports. Join each to its six first-pass replies by clip and policy, in frame order. |
| prompts | `examples/instructions.csv` | A local instruction for observation or summarization. |

原片时刻和片内时刻分别记为 `source_ms` 和 `clip_ms`。在 T4b 中，第 420 帧对应片段的第 0 毫秒。字段 `observation=1` 指首轮看图使用的图片，包括单张调用和一次传入多张图的情形。`icon_set` 区分主要和补充匹配帧，`none` 表示不适用。若有局部图，`crop` 给出 `examples/crops/` 中的文件名。图像和视频本地索引另存为 `examples/frames/metadata.csv` 和 `examples/videos/metadata.csv`。

For each first-pass reply, `answer` preserves the returned text. The summary used `passed_to_summary`. Itemized responses used only rows with two separators and discarded the final line on a length stop. The two such replies occurred at T2 frame 40 and T3 frame 0. Four final reports also stopped at the length cap. In both tables, `stop=length` flags the affected generations. The T4 enterprise comparison releases item-level decisions and costs only, alongside its visual evidence.

Run `python check_examples.py` with the media files present. It checks the example file hashes, the frame-to-clip mapping, the text passed to the summaries and the recorded costs. The root checksum file covers the common files shared by both hosts. The two homepages differ.

## API calls and inference costs / 调用与推理开销

The records support the manuscript *Optimizing Multimodal Large Language Model Inference for Game Advertising Video Understanding*, v22. The costs table combines archived logs. It contains no new model runs.

Run `python audit_calls.py --check` to verify the 17 rows of `inference_costs.csv` and the paired results used in Sections 5–7. Without `--check` the script regenerates that table. Time is in seconds. Empty input and output token fields indicate that only their sum was recorded. Summed request durations and local test time have different boundaries.

| Paper | Task | Read these rows | Compare on the same inputs |
| --- | --- | --- | --- |
| Table 3 | frame_notes | through_time, through_object | Paragraph descriptions and itemized observations. For the cost decomposition, use observe and write_time. |
| Table 4 | attribute_checks | verification | Separate, grouped, and reversed. Only this table uses the reversed condition. |
| Table 5 | attribute_checks | through_report | Each path includes the common observation once, one set of checks and one report. |
| Table 6 | single_image | paired_decisions | Plain execution and exact reuse of the same requests. Only total tokens are available. |

Rows overlap. The nine calls saved when grouping questions about one image are unrelated to the nine saved in the separate reuse test. Do not add the effects. A grouped check has a different prompt. Exact reuse retrieves the same single-image result and recomputes the decision for a pair. Independent sampling requires fresh calls.

调用开销表中，`observe` 表示逐图记录，`write_time` 和 `write_object` 表示两种整理指令。名称以 `through` 开头的行已经包括首轮开销。表 3 按时间整理时，逐图枚举比段落描述多用的 6,843 个词元来自首轮输入多 810、首轮输出多 2,748、整理输入多 2,741 和整理输出多 544。

逐项比较两份成稿时，`reports.csv` 的第 1、3、4、5、8 项保留，第 2 项补全，第 9、10 项由完整变为部分，第 6、7 项仍然缺失。原样复用的 30 对判断只查前后选择是否一致，不能据此断定它们全部正确。

## 从论文追到每一行记录 / Following a change from frame to report

Read `event_trace.csv` alongside Appendix A. Each row follows a single change. T1 is the two-room scene, T2 the battle and T3 the number puzzle. Frame numbers start over in each clip. The evidence columns report whether the notes mention the earlier state, the later state, both or neither. The four remaining columns give the report outcome for the time and object prompts after paragraph descriptions or itemized lists.

For example, T1-3 moved from a conflicting account to a complete account under both prompts. T3-1 gained the destination in the notes, yet its chronological description remained partial. Use `events.csv` for the actual frame indices. Its `regular` columns correspond to the time prompt and `explicit` to the object prompt. The event IDs preserve the original numbering after excluding three events that depended on reading text or numbers.

`caption_costs.csv` contains 18 aggregates from the archived request logs, one for each combination of clip and processing condition. The six rows per clip cover two sets of frame descriptions and four summaries. To reproduce one line of Table 3, add the first pass to just one of its summaries for all clips. For example, combine `list` and `list_time`. Sum input and output tokens. Seconds are summed request durations, and `at_limit` counts generations that hit the token cap. The table shows this last count for summaries only. Reusing the first pass means that costs for the two summary prompts overlap.

表 1、表 2、表 3 和附表 A1 可以用 `python audit_events.py --check` 核对。运行时去掉 `--check` 会依据 `events.csv` 重建 `event_trace.csv`。原表中空白表示未找到证据，0 是有效帧号。时间和对象两种整理提示共用首轮记录。比如按时间整理枚举记录，只把每段的 `list` 与 `list_time` 相加，不能再算入 `list_object`。

The reference events, verification labels and report ratings are unchanged. The [source dataset DOI](https://doi.org/10.57967/hf/12639) applies to the underlying dataset. No new model runs were added.

## Paired comparisons

Start with `overview.csv`. The six rows summarize different questions about the same archived observations. The two conditions are paired on the same items. Never add the rows or average their rates. In the Hub viewer choose the `overview` configuration for this table or `matches` for the original 42 item-level decisions. The older configuration names remain available.

| Rows | Criterion | Input records | Manuscript |
| --- | --- | --- | --- |
| 1–2 | Both state cues present, then a complete account under the regular summary prompt | events.csv | Tables 1–2 |
| 3 | Attribute agrees with its provisional label | attributes.csv | Table 4 |
| 4 | Complete detail in the final text | reports.csv | Table 5 |
| 5–6 | Correct source-icon assignment, including valid no-match decisions | matches.csv, main only | Table B1 |

For each row, baseline_hits = kept + lost and variant_hits = kept + gained. The denominator n equals kept + gained + lost + neither. Partial report entries fail the completeness test. The last row uses the post hoc 0.14 fixed-window threshold against 0.10 for local alignment. Rebuild the six rows with `python build_overview.py` or verify them in place with `python build_overview.py --check`.

## 怎样读汇总表

每行只比较同一批记录上的两种做法。先看两组分别达标多少项，再看 gained 和 lost。以第 4 行为例，原来写全 7 项，后来保住 5 项、增加 1 项、丢失 2 项，另有 2 项始终不完整。两列相减得到的净变化会掩盖这两项损失。第 6 行的简单基线是在看到错误后才放宽阈值，须与第 5 行分开看。

默认预览为 overview，原来的明细仍在 matches。用脚本读取图标记录时请显式选择 matches，分片名为 observations。逐项统计可以复算，片段及对应原帧见上方索引。

## Per-icon assignments

The file `matches.csv` is derived by `build_matches.py` from `windows.csv`, `distances.csv` and `reference.csv`. The reference labels are joined only after assignment. To verify the file without changing it, run `python build_matches.py --check`. The 42 rows count 36 main decisions and six supplementary decisions. The equal number of windows in `windows.csv` is coincidental. Windows are indexed by frame and can participate in multiple pairs.

| Column | Interpretation |
| --- | --- |
| cohort | main or extra, both from one development ad |
| first_frame, second_frame, source | The pair and the identity of one source icon |
| reference_target | Reference ID in the second frame, or none if no counterpart is visible |
| border_before, border_after | Reference states on the same icon. Missing counterparts use not_applicable |
| border_change | stable, changed, unknown or no_counterpart |
| position | Maximum number of pairs, with minimum total screen displacement |
| fixed_appearance, aligned_appearance | Minimum appearance cost among maximum-cardinality eligible assignments |
| fixed_joint, aligned_joint | Same eligibility rule with a spatial tie-break among near-optimal assignments |
| fixed_joint_posthoc | Sensitivity analysis on the fixed comparison at 0.14 |
| paired_result | Comparison from fixed_joint to aligned_joint at 0.10 with values retained, corrected, lost or both_wrong |

The prediction columns are target IDs. Compare each with `reference_target` to score identity. A border difference is evaluated only where both states are clear. A missed correspondence must not be counted as evidence of a border change.

## 逐项对应表

用起始帧、结束帧和源图标三个字段定位一项。后图中没有可辨对应时记为 `none`。黄边不清楚时记为 `unknown`。同一图标可在不同图对中重复出现，不能把 42 行当成独立视频。

`paired_result` 比较同一位置择优规则下的原位法和局部对齐法。保住原有正确、补回、改错和两者都错分别记作 `retained`、`corrected`、`lost` 和 `both_wrong`。其中 `fixed_joint_posthoc` 只供核对事后放宽阈值的结果，不参与该列判定。

## Verification, time, and token use in the fourth ad

The assessment uses different units at different stages. Keep the comparisons separate.

| File | Unit and interpretation |
| --- | --- |
| attributes.csv | One of two attribute checks at each of eight frames. S denotes the original state, N a different state, E an absent target, and X an unclear view. The reference is provisional. Remove cases with uncertain_label equal to 1 to reproduce the nine-item sensitivity check. The effect prompt suggested a source. Do not treat its responses as evidence of causation. |
| requests.csv | One service request. The 39 rows include one shared observation, 18 individual requests, 9 grouped requests, 9 reversed requests, and 2 descriptions. Frame 0 is a reference and counts toward costs only. Tokens combine input and output. Duration is recorded in milliseconds and may overlap across calls. |
| reports.csv | One of ten prespecified details in the final text. Only hit denotes full coverage. Count transitions between separate and grouped on the same row. |
| reuse.csv | Two rows for each of 30 local pairs. The flag first marks which condition ran first. These separate local timings include lookup, inference, recording, and choice. These historical requests include some reading tasks and only test reuse. |
| paired_costs.py | Sums the recorded calls, compares decisions and checks paired losses. The main script runs it automatically. |

For Table 4, compare solo, group, and reversed separately. For Table 5, use observe + solo + description_single versus observe + group + description_group. The original single-attribute requests asked for additional token scores. An observed duration difference cannot be attributed solely to batching.

The first comparison gained three judgments at frames 40, 120 and 160. The last was an acknowledgment that the attribute was unclear. The report gained item 2 and reduced items 9 and 10 to partial descriptions.

## 复核和计时

表 4 的 16 项判断不含首帧。成本统计含首帧。表 5 改用最终文本的 10 项事实，完整写出才计入。两组路径共用首次观察，各计一次。合问换序只作对照，不叠加到任何一条完整路径上。各请求可能并行，累计耗时不能当作从开始到完成的等待时间。

本地复用另算 30 对任务，历史样本包含文字，不用来计算视觉识别准确率。脚本能核对归档的判断、请求量、词元和用时，不能重新测量原服务的速度。

## Companion materials

Companion data for *Optimizing Multimodal Large Language Model Inference for Game Advertising Video Understanding* by Heng Liu. An exploratory study, December 2026.

## Reproduce the tables

Extract all files together. Run the following commands from this directory with Python 3.9 or later. The script uses only the standard library and makes no network or model calls.

```sh
python check_examples.py
python trace_workflow.py
python audit_calls.py --check
python audit_events.py --check
python reproduce.py
python build_matches.py --check
python build_overview.py --check
```

Compare the output of `python reproduce.py` with `expected.txt`. The script recomputes counts from labels, solves the one-to-one assignments from distance matrices, and scores the original and revised single-row detector predictions. It does not decode videos, rerun the original models, confirm the image labels independently, or regenerate the distances. All CSV files are UTF-8. The source statements and event labels are in Chinese.

## Data and units

[LaTeX source](equations/equations.tex) contains three operational rules. The web pages use typeset images. The archived keys `free` and `list` denote the paragraph and itemized list for each image.

- **The earlier tests in Section 5** use images from `examples/frames/`. Follow the clip and frame keys to `examples/observations.csv`, then the recording policy to `examples/summaries.csv`. The columns `regular` and `explicit` of `events.csv` rate the chronological and object-based reports from the itemized notes.
- **Table C1** compares two assignments of the three icons in frames 450 and 480. Run [`python trace_workflow.py`](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/trace_workflow.py) to check the archived examples. It reads the archived replies and distances, recomputes the assignments and checks the scores. It does not call the models, reconstruct cache keys or repeat the pixel measurements.

- **Tables 1, 2 and A1** use `events.csv`. Each row is one reference change. Frame indices start at zero within each opening. The unprefixed fields correspond to enumeration. Fields starting with `free_` refer to the paragraph descriptions. An empty endpoint means no cue was credited. A literal 0 is a cue in the first frame. Only Y counts as an exact report. P, M, and X mark partial, missing, and conflicting accounts. A clue for the later state can appear after the first frame where the change was visible. Three text-dependent changes were separated after the original task.
- **Archived parser and prompt checks outside the article** use `validation.csv` and `checks.csv`. The first file contains archived parser counts for two responses. The second contains four pairs of image claims and the four later open questions. A 1 under a decision means the claim was accepted. A 1 in the last column means the answer agreed with the review for the changed attribute. These are four attributes, not independent sets of positive and negative scenes.
- **Figure 4 and Table B1** use `windows.csv`, `distances.csv`, and `reference.csv`. Distances are normalized RGB differences rounded to five decimals. Fixed uses no shift. Aligned uses a radius of three grid cells. Slots in the distance file are one-based in the order of windows within a frame. Centers are in screen pixels. Cropped icons can have centers outside the frame. Reference letters identify icons within each sequence. Border values are 1 for highlighted, 0 for unhighlighted, and ? for unresolved. They must be read as strings, preserving leading zeros. The labels are used after assignment only. The main subset has 36 source decisions across 14 pairs. The extra subset has six decisions across two pairs from the same ad.
- **The separate archived localization check** uses `localization.json` with the same reference and windows. The arrays under frames give the detected center x, center y, radius and binary border flag. Arrays under assignments give zero-based destination slots in source order. A value of −1 means no match. Frames 0 through 140 are negative controls for this specific layout. The accepted center error is at most the reference radius. Binary outputs for the two ambiguous borders in frame 155 are excluded from border scoring. The single-row detector study overlaps with the main comparison. The matching test, detector test, and event test have different denominators.

## Interpretation

The alignment step was introduced after observing failures near frame 570. The spatial tie-break allows an extra total cost of 0.02 times the number of matches. The original distance thresholds are 0.08, 0.10, and 0.12. We added 0.14 after inspecting errors in the fixed comparison. Both methods with spatial tie-breaking match all 36 icons at 0.14. The two extra correct links at 0.10 both concern the same unchanged icon. No improvement was observed over the fixed spatial baseline on the 12 highlighted-border changes.

These are dependent observations, with AI-assisted reference labels and no independent blinded human judgment. The media are shared with permission for inspection of the study. All underlying media rights remain with their respective holders. No additional license is granted for reuse. Full source ads, service credentials, internal logs, enterprise code and private knowledge bases are excluded.

## 中文复算说明

此包配套刘恒《面向游戏买量广告视频理解的多模态大模型推理优化方法研究》。解压后在目录内使用 Python 3.9 或更高版本执行上方命令，无需安装第三方库。结果可与 `expected.txt` 对照。

1. 表 1、表 2 和附表 A1 按同一批 14 个变化复算段落描述与自主枚举。空白表示缺少该端线索，0 是有效帧号。Y、P、M、X 依次表示完整、部分、未述和冲突。只有 Y 计为完整。
2. 归档的补充核验另列同一属性的原陈述、改错句、开放问题与原回答。原校验器的处理条数另列，不能用来推断视觉准确率。
3. 表 B1 从归档差异矩阵重新求解对应。位置和外观参与分配，核读身份和黄边标签只在评分时读取。补充图对单独计算。0.14 是看过结果后加入的检查。事件表中的帧号只在各自片段内有效。
4. 自动定位另按原程序的输出复评。第 155 帧的两处不清晰黄边在参照里标为未知，不用程序的二值预测替代。与主分析有重叠，不把两组加总。

可用片段和归档帧检查视觉标注，并复算已有判定和计数。脚本不重新调用模型。原片未整条发布，企业推理环境未公开。
