# Evidence and data dictionary

[Paper](paper-en.md) · [中文全文](paper-zh.md) · [Workflow and replay](PROCESS.md) · [Source dataset DOI](https://doi.org/10.57967/hf/12639)

## 从哪一步开始核对？ / Where to begin

| Manuscript | Files | Unit and interpretation |
| --- | --- | --- |
| §3.1–3.3 | [Three rules](FORMULAS.md) · [Examples](case/rules.py) | Worked scheduling, state and reuse examples. The example states are supplied to illustrate the rule. A model made the observations in the study. |
| Appendix A | [Workflow](PROCESS.md) | The development template takes every tenth frame. The resulting 220 images fill eight batches of up to 29. Observation and review share 29 task slots. Scheduling was checked with simulated completions. No model timing or accuracy is inferred from this check. |
| §A.2 | [Schedule](case/schedule.csv) · [Script](case/schedule.py) | One row per initial batch, eight for each of B, C and C2. Times in seconds relative to the first observation call per group. The last column identifies the preceding batch in the reconstructed three-slot schedule. It contains no server worker identifiers. |
| §4.3 and §5.2 | [Calls](case/calls.csv) · [Summary](case/summary.csv) · [Audit](case/audit.py) | One call per row with offset and duration in milliseconds, picture indices and token use. Active time counts overlapping intervals once. This excludes gaps, offline preparation and manual work. Provider-cached tokens still belong to a call. Application-level reuse skips a call. |
| §4.2, §5.1 and §6 | [Event decisions](case/events.csv) · [English](case/method.md) · [中文](case/zh.md) · [Trace](case/trace.md) | One visible target event per row across the reports. F means full, P partial, X contradiction and M missing. Earlier notes refer to C2 as L. Coverage does not assess every claim outside the checklist. |
| §7.1 | [Events](events.csv) · [Trace](event_trace.csv) · [Audit](audit_events.py) | One of 14 reference changes across three short openings. These events are separate from the 43 main-case targets. |
| §7.2 | [Paired choices](reuse.csv) · [Timing](inference_costs.csv) · [Audit](audit_calls.py) | The same 15 adjacent image pairs each have two questions, for 30 paired decisions. Compare both conditions by unit. Each decision uses two single-image observations. Filter the timing table to single_image and paired_decisions. |

主案例的 220 张采样图分为 8 批，逐批图号和用时见 [时间表](case/schedule.csv)。`case/events.csv` 记录 43 项全片核对结果，根目录中的 `events.csv` 记录另外三条开场的 14 处变化。`reuse.csv` 核对 15 对相邻画面上 30 组判断的选择在复用前后是否一致。三项测试的样本、任务与计时方式不同，分别计算。

The original ad, source images and model outputs are included for inspection. The scoring was AI-assisted and unblinded. The release supports reanalysis of observed outputs. It does not include enterprise software, model access or a full set of proprietary prompts.

Figure 2 uses [frames 475](case/f0475.jpg) and [478](case/f0478.jpg) for a retrospective check of the source footage. These extra frames were outside the fixed sample and did not change the scoring.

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

## Local measurements

Read `event_trace.csv` with Table 4. The evidence columns show whether the notes mention the earlier state, the later state, both or neither. The other columns give the outcome of the two writing instructions after paragraph descriptions and inventories. T1, T2 and T3 denote three different ads.

Read `reuse.csv` with Table 5. Join on `unit` within the two arms. The columns `reply` and `selected` hold the original replies and the final choices. Time includes lookup, inference, recording and selection in the local test. The test checks agreement after reuse. It does not rate individual decisions for correctness.

## Earlier material retained for reproducibility

The root-level attribute, report, matching and crop files and the T4 excerpts are earlier studies. Their results do not contribute to the current main-case or local tables. Historical section labels in archived media indexes and the offline replay bundle follow their original release. See [the earlier data dictionary](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/2e8b2d92383f8ab3d0995424c8144e545de7ec5c/DATA.md) for those file formats.

[Analysis instructions](PROCESS.md) · [Checksums](SHA256SUMS) · [Citation](CITATION.cff)
