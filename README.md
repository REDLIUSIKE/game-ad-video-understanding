# Optimizing Multimodal Large Language Model Inference for Game Advertising Video Understanding

**[直接阅读中文原稿](paper-zh.md) · [中文 PDF](paper-zh.pdf)** · [开发版工作流与分批图](PROCESS.md) · [中文公式与原片算例](FORMULAS.md)

**How can the same model give a clearer account of who took what?**

Heng Liu, Chengdu, China

*Research manuscript, version 23, December 2026. Not peer reviewed.*

[English PDF](paper-en.pdf) · [Worked equations](FORMULAS.md) · [Workflow and batch timings](PROCESS.md)

## Abstract

A useful breakdown of a game ad identifies who took each object and in what order the scene changed. We study how an application can sample frames, record transitions and reuse answers through a model API without retraining the model.

We gave DeepSeek Flash the same batches of images from one ad. In one condition it described each batch freely. In an exploratory follow-up it examined every image, described the initial state of each batch and recorded subsequent changes in possession, position and appearance. Both runs used the same final writing instructions.

The follow-up report fully described 90.7% of the target events, a gain of 11.6 percentage points over free notes. Compared with a separate structured workflow that reviewed batch boundaries, it used 50.7% fewer tokens and 53.2% less active request time. In an independent local test with Qwen3-VL-2B-Instruct, exact request reuse cut calls and token use by 15.0% each with identical final choices.

**Keywords**  game ad video understanding, automated analysis of user acquisition creatives, multimodal large language models, inference optimization, API calls, factual verification

[Watch the ad](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/case/source.mp4) · [Event-by-event comparison](case/method.md) · [Call records](case/calls.csv)

<p align="center"><img src="case/f0020.jpg" width="150" alt="0.67 s" /> <img src="case/f0060.jpg" width="150" alt="2.00 s" /> <img src="case/f0120.jpg" width="150" alt="4.00 s" /> <img src="case/f0210.jpg" width="150" alt="7.00 s" /></p>

Figure 1. At 0.67 s, a pink egg stands in front of the man in black. At 2.00 s, he holds a gold fishing rod. At 4.00 s, the man in red puts a blue egg on the counter. At 7.00 s, he walks away with a bottle fitted with a funnel.

## 1  Introduction

Could an editor reconstruct a game ad from the report alone? A list of two men, a fishing rod and a bottle at a counter can be entirely correct and still leave the editor unsure whom to follow in the next shot. The report needs to say who left first and what each man took.

Game ads cut between live action, animation and gameplay. A prop can change while a character stands still. A rider remains in view while a raft, a fire and a shelter appear behind him. Familiar expectations can invite invented explanations, while a summary focused on the rider can omit what changed.

We trace an event from the original images through the first observations and the notes passed to the writer to the final report. DeepSeek Flash handles the main ad. Separate local tests with Qwen3-VL-2B-Instruct examine single-image observations and exact request reuse. Each comparison stays within one model.

### Research questions

**Which images reach the model?** How many images and initial calls does scheduled sampling require?

**How should changes be recorded?** With the same images, do initial states and changes preserve more events than free notes? Can validation discard an action already observed?

**Which calls can be skipped?** Can the application reuse an identical request without changing the final choice?

## 2  Related work

VideoAds tests detail retrieval, summarization and reasoning in fast-paced advertising. [1](https://openaccess.thecvf.com/content/ICCV2025/papers/Zhang_VideoAds_for_Fast-Paced_Video_Understanding_ICCV_2025_paper.pdf) OACap uses gaps in a caption to guide further observation. [2](https://arxiv.org/abs/2610.29327) We compare the notes and report separately to locate where a visible action went missing.

Cheng and colleagues study the cost and quality of prompting with multiple examples in one API call. [3](https://aclanthology.org/2023.emnlp-industry.74/) We separate batching several images into one call from reusing a validated answer to an identical request.

## 3  Three rules for image selection, observation and reuse

Consider a vendor handing a lobster to a man. The application selects images under (1). A prompt guides DeepSeek Flash under (2). The application checks for repeats under (3), which we test separately with Qwen3-VL-2B-Instruct.

### 3.1  How often should we sample, and how many images go in one call?

Adjacent frames often repeat the same background. Sending one frame per call also creates many requests. We sample at regular intervals and send several images together in time order.

<p align="center"><img src="equations/eq-01.png" width="600" alt="(1) Schedule the sample and batch" /></p>

Start at frame a and take every dth frame. Sample k, counted from zero, comes from frame sₖ. A batch holds up to m images. Batch numbers bₖ start at one. The floor brackets round down.

With a = 0, d = 10 and m = 29, sample 81 is frame 810. Dividing 81 by 29 and rounding down gives 2, so the image goes in batch 3. Frame 820 follows it in the same batch.

**With Equation (1), DeepSeek Flash saw 220 sampled images in eight initial calls, 90.0% fewer images than sending all 2,195 frames.**

### 3.2  How can short notes preserve a change of hands?

Repeatedly noting a lobster tells us little about who took it. Describe the first image in each batch in full. Inspect each later image and record what stopped being true and what became true.

<p align="center"><img src="equations/eq-02.png" width="600" alt="(2) Record changes in observable facts" /></p>

Sₖ and Sₖ₋₁ are the visible facts in the current and previous images, including subject, location, holder and state. The operator ∖ removes facts shared by both sets. Δₖ⁺ gives newly true facts and Δₖ⁻ gives those that ceased to hold.

In frame 810, the vendor and the man both hold the lobster. In frame 820, they no longer hold it together (Δₖ⁻) and he carries it to the right alone (Δₖ⁺). Compare only what can be assessed in both images. Mark obscured details as unknown.

**On the same images, the DeepSeek Flash report using Equation (2) covered five more events in full on balance, a gain of 11.6 percentage points over free notes.**

### 3.3  When is a previous answer safe to reuse?

Suppose we ask twice who holds the lobster in frame 820. Identical requests can share an answer. Asking about the color of the lobster requires a new call even with the same picture.

<p align="center"><img src="equations/eq-03.png" width="600" alt="(3) Reuse an identical validated answer" /></p>

For request i, κ encodes the full request qᵢ, including settings, prompts, image bytes and order. Hᵢ contains keys for validated answers in this run of the same step. It starts empty. The symbol ∉ means absent. The indicator 1[ ] sets cᵢ to 1 for a new call and 0 to retrieve and recheck an answer.

**In the separate Qwen3-VL-2B-Instruct test, Equation (3) cut calls and token use by 15.0% each without changing any choices.**

The duplicate question illustrates eligibility. No request in the main ad qualified for reuse.

[See frames 810 and 820 and the three worked examples](FORMULAS.md)

### 3.4  How the development workflow turns a video into a report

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

Section 4 isolates visual inspection, notes, review and writing. Its results and times exclude audio, text recognition, knowledge retrieval, labeling and archiving.

### 3.5  How the development workflow schedules eight batches

For this 73.17 s ad the development workflow takes every tenth frame from 0 to 2,190. Its 220 images fill eight chronological batches. The first seven contain 29 images each and the last contains 17.

**Table 1. From individual pictures to batches and neighboring pairs**

| Stage | Input | Scheduling rule |
| --- | --- | --- |
| Sampling | 2,195 frames | Every tenth frame gives 220 images |
| Observation | 220 images | 7 batches of 29 plus 1 of 17 |
| Review | 8 sets of notes | 7 joins, from batches 1–2 through 7–8 |

**Batch size and concurrency are separate settings.** Observation and review share 29 slots. In a scheduler check using the source timestamps, all eight batches were ready and all eight tasks started. When batches 4 and 5 finished first, their review began while the other batches were still active.

The check used simulated completions without calling the model. Actual requests depend on input readiness and available slots.

### 3.6  Measured concurrency in the study runs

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

## 4  Case study of four reports on the same game ad

### 4.1  DeepSeek Flash in three conditions and one exploratory follow-up

We chose an ad that had exposed errors involving people and props. It has 2,195 frames at 30 fps over 73.17 seconds. We resized images from 720 × 1,280 to 432 × 768. Each run used DeepSeek Flash in a fresh enterprise Harness session without search, past answers or the scoring list.

**A. Model-selected views.** We disabled the default workflow. The model received a read-only viewer and the request “Break down this video.” We allowed 220 returned images over at most 12 rounds and requested a report at the limit. The model sampled every two seconds and revisited portions. It saw 114 distinct images with the latest 50 available in context.

**B. Free notes on fixed samples.** We took every tenth frame from 0 through 2,190. The model freely described the 220 images in eight batches. A final request used the notes to write a chronological account.

**C. Structured notes and boundary review.** The model saw the same initial images as B and recorded subjects, states, actions and evidence. Once all eight batches returned, eight review calls across seven boundaries added 78 image inputs. We merged the records and used the same writing instruction as B.

**C2. Initial state followed by changes.** After reviewing the first three runs, we returned to B and changed only the observation instructions. The model described the first image of each batch in full, inspected every subsequent image and noted changes and uncertainties under Equation (2). It retained B’s images, batches and writing instructions, with no extra boundary review.

### Which stages are held fixed?

We checked image content and order in B, C and C2. Each writer received only that run’s notes in video order with the same writing instructions. C used the workbench observation and review stages but deferred reviews until the first pass was complete. A second request on the join between batches 4 and 5 checked the rider’s hands and handlebars. Seven joins therefore required eight calls, with a peak of three in flight.

C2 used one visual pass. It applied the development version’s state rule in short chronological notes. None of the study runs invoked the entire delivery workflow.

[Original video](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/case/source.mp4) · [All 43 judgments](case/method.md) · [Raw A](case/A.txt) · [B](case/B.txt) · [C](case/C.txt) · [Follow-up C2](case/C2.txt)

### 4.2  How many events did each report cover, and at what cost?

We specified 43 events from the sampled images before reading the reports. A full description identifies the key subject, action and transition. We distinguish partial descriptions, contradictions and omissions. The same AI assistant prepared the list and scored the reports with group labels visible. There was no independent human review.

**Table M1. Event coverage in the DeepSeek Flash reports. C2 was added after viewing the main results.**

| Path | Full | Partial | Conflict | Absent | Full share |
| --- | --- | --- | --- | --- | --- |
| A | 1 | 22 | 0 | 20 | 2.3% |
| B | 34 | 9 | 0 | 0 | 79.1% |
| C | 33 | 9 | 1 | 0 | 76.7% |
| C2 | 39 | 4 | 0 | 0 | 90.7% |

A had a different brief, set of images, context and report length from B. Its 2.3% describes coverage of the listed events in this particular response. B and C2 provide the closest comparison of note formats.

**Table M2. DeepSeek Flash usage. Both time columns are in seconds.**

| Path | Calls | Images | Tokens | Sum | Active |
| --- | --- | --- | --- | --- | --- |
| A | 13 | 564 | 285,889 | 89.55 | 89.55 |
| B | 10 | 220 | 164,128 | 261.50 | 123.83 |
| C | 18 | 298 | 453,487 | 1,078.32 | 467.13 |
| C2 | 10 | 220 | 223,365 | 487.69 | 218.84 |

**Why do eight batches require ten calls?** In B and C2 the model first selected a tool, then inspected eight batches and wrote one report. C added eight boundary reviews for a total of 18 calls. A had 12 tool rounds followed by a report, or 13 calls.

We count an image each time it enters a request, so A’s 114 distinct pictures account for 564 inputs. Token counts come from the service. Summed time adds all call durations. Active time counts overlaps once. Both exclude offline preparation and manual pauses.

C gained four full events over B and lost five. Both the format and the review process changed. Review calls used some of the same images with different questions, so Equation (3) could skip none of them.

The archive includes per-call frame indices, tokens, times and event decisions. Run `python case/audit.py` to recompute the tables.

### 4.3  Where did the account of the man leaving with the rod go missing?

Item 5 asks who left with the fishing rod. DeepSeek Flash answered that question in B and C2. The report in C described the rod above the man’s head but omitted his departure with it. We traced the event through the stages of C.

<p align="center"><img src="case/f0050.jpg" width="150" alt="1.67 s" /> <img src="case/f0060.jpg" width="150" alt="2.00 s" /> <img src="case/f0100.jpg" width="150" alt="3.33 s" /> <img src="case/f0110.jpg" width="150" alt="3.67 s" /></p>

Figure 2. Frames 50, 60, 100 and 110. The gold rod appears above the man in black. He holds it across his body with both hands, turns and walks to the left with it.

### Tracing one action from observation to report

**Observation.** All four images fell in batch 1. The first answer described the two-handed grip, the turn and the departure to the left. It also supplied the first and last frame numbers.

**Validation.** In addition to frame numbers, the program required a separate field explaining the visual evidence. It was blank. The check replaced the action with an uncertainty notice, keeping the time and the name of the object.

**Writing.** This entry no longer said who held the rod or where he went. The final report also left that out. The action fell within batch 1, well before the join at frames 280 and 290. The subsequent review did not restore it.

### What should a workflow check?

The same replacement affected records for items 3, 5, 6 and 7. The loss of the white cabin in item 35 remains unexplained. This audit identifies where four entries changed. It cannot tell us how many complete events a different check would recover.

**A blank field and an unclear image call for different checks.** A missing field could trigger another look at the cited frames. An obscured action should remain uncertain. This proposed change still needs a controlled test.

[Four entries before and after validation](case/trace.md) · [Final report in C](case/C.txt)

### 4.4  What appeared on the raft, and in what order?

Both B and C2 identified the man who took the rod. Item 28 shows a difference linked to Equation (2). The scene spans batches 4 and 5. DeepSeek Flash received the same images in both runs and neither included a separate boundary review.

<p align="center"><img src="case/f1130.jpg" width="150" alt="37.67 s" /> <img src="case/f1140.jpg" width="150" alt="38.00 s" /> <img src="case/f1150.jpg" width="150" alt="38.33 s" /> <img src="case/f1170.jpg" width="150" alt="39.00 s" /></p>

Figure 3. At 37.67 s an empty wooden platform trails the vehicle. A fire appears at 38.00 s, then a mattress comes into view at 38.33 s. At 39.00 s a green canopy stands over the mattress.

### Where the batch split falls

Equation (1) ends batch 4 at frame 1,150 and begins batch 5 at frame 1,160. Describing the fabric as part of the background can hide the moment when it becomes a canopy.

**B, free notes.** The report mentioned the fire and mattress. It then listed bedding, fabric, fire and other objects together. A reader could identify the contents of the raft but could not tell when the fabric became a shelter.

**C2, initial state and changes.** The account established the fabric beside the mattress at 38.67 s, then described it forming a canopy over the mattress at 39.00 s. The two entries preserve the order of construction.

### What changed across the whole ad?

C2 retained 33 of the 34 events fully described in B. On item 14 it mentioned objects above the hopper and hands lowering but omitted the act of putting the objects in. It gained items 2, 18, 27, 28, 39 and 40. The net gain was five events, from 79.1% to 90.7%.

C2 used 36.1% more tokens and 76.7% more active request time than B. Against C, it used 50.7% fewer tokens and 53.2% less active time. C2 also omitted the separate review pass, so Equation (2) alone cannot account for those savings.

[Report B](case/B.txt) · [Report C2](case/C2.txt) · [Event decisions](case/method.md)

## 5  Separate tests of event recording and request reuse

In the main ad one model handled both observation and writing, and no request qualified for reuse. We examined two separate questions with a local Qwen3-VL-2B-Instruct model. Do observations survive writing? When can a repeat call be skipped?

### 5.1  Does a better inventory ensure a more complete account?

For each of three other ad openings we took frames 0, 10, 20, 30, 40 and 50. Qwen3-VL-2B-Instruct saw one picture per request. It wrote either a paragraph or an inventory of objects, positions and states. We checked whether the notes across paired images recorded both endpoints of each change.

**Table 3. Which endpoints did the initial notes preserve for the same 14 changes?**

| Notes | Neither | Start only | End only | Both |
| --- | --- | --- | --- | --- |
| Paragraph | 10 | 2 | 2 | 0 |
| Inventory | 8 | 0 | 4 | 2 |

The inventory captured two transitions at both endpoints. A man went from lying in bed to sitting up. A red pen moved from the right to the upper left of the picture. Both chronological and subject-based reports fully preserved only the first transition.

Identifying an object in each image is a first step. Equation (2) also asks the model to connect the states explicitly. This test isolates the first step. B and C2 in the main case compare the complete note instructions.

### 5.2  Does reusing a single answer change the paired decision?

We used local Qwen3-VL-2B-Instruct for 30 paired decisions, asking about each time point separately. One run recomputed every answer. The other retrieved answers and option scores for exact repeats under Equation (3). Both recomputed the final paired decision. Each method ran first on 15 pairs.

**Table 4. Local calls and total time for the same 30 paired decisions**

| Method | Calls | Tokens | Local time (s) | Agreement |
| --- | --- | --- | --- | --- |
| Recompute | 60 | 25,888 | 15.26 | Reference |
| Exact reuse | 51 | 22,002 | 13.22 | 30/30 |

Reuse avoided nine calls. Calls and tokens each fell 15.0% and local time fell 13.4%. Timing covers lookup, inference, recording and selection, excluding startup and warmup. All 30 paired choices agreed. Agreement establishes that the choices were preserved in this run, without establishing their correctness.

Run `python audit_events.py --check` and `python audit_calls.py --check` to verify these records.

[Observation records](event_trace.csv) · [Reuse records](reuse.csv) · [Study materials](PROCESS.md)

## 6  Conclusion

Who took what? The man in black left with the gold fishing rod. The man in red took the bottle fitted with a funnel. To reconstruct those shots, an editor needs a report that preserves the action through image selection, observation, validation and writing.

### How should images reach the model?

Equation (1) selected 220 of 2,195 frames, reducing initial image inputs by 90.0%. DeepSeek Flash received eight batches. Brief events may fall between samples. We did not time a run on every frame.

### How can a report retain more changes?

On the same images, initial states and changes under Equation (2) gained six complete events over free notes, including the canopy, and lost one action at the hopper. The net gain was five events, or 11.6 percentage points. The fishing rod shows why validation must also be checked against what survives in the report.

### Which calls can be avoided?

Recording changes used 50.7% fewer tokens and 53.2% less active time than the structured review workflow. Free notes cost less still. Separately, Equation (3) saved 15.0% of calls with unchanged choices on local Qwen3-VL-2B-Instruct. The main ad had no exact repeats, so the savings cannot be combined.

### Scope and next test

We evaluated one report per condition on a selected ad. C2 was exploratory. Event coverage excludes extra claims and timestamp errors. A next test should fix sampling and writing instructions on unseen ads and ask blinded reviewers to check omissions, new errors and the survival of correct actions.

AI assisted with organization, event assessment and writing. The release includes the video, call statistics, event decisions and analysis scripts.

## References

1. Zheyuan Zhang et al., [VideoAds for Fast-Paced Video Understanding](https://openaccess.thecvf.com/content/ICCV2025/papers/Zhang_VideoAds_for_Fast-Paced_Video_Understanding_ICCV_2025_paper.pdf), ICCV, 2025.

2. Hao Shi et al., [OACap: Caption-Guided Active Observation for Detailed Video Captioning](https://arxiv.org/abs/2610.29327), arXiv:2610.29327, 2026.

3. Zhoujun Cheng, Jungo Kasai, and Tao Yu, [Batch Prompting: Efficient Inference with Large Language Model APIs](https://aclanthology.org/2023.emnlp-industry.74/), EMNLP Industry Track, 2023.

[Source dataset DOI 10.57967/hf/12639](https://doi.org/10.57967/hf/12639)  ·  [Analysis code](https://github.com/REDLIUSIKE/game-ad-video-understanding)

---

[Data and code](DATA.md) · [LaTeX](equations/equations.tex) · [Study materials](PROCESS.md) · [Checksums](SHA256SUMS) · [Citation](CITATION.cff) · [Hugging Face dataset](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding)

The DOI identifies the supporting dataset. The source media remain the property of their respective rights holders.
