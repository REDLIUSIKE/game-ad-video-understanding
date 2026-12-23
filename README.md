# Tracking and Verifying Events Across Frames in Game Advertising Videos

**A case study of multimodal inference workflows with a fixed model**

Heng Liu  ·  Chengdu, China  ·  December 2026  ·  Research manuscript, version 24  ·  Not peer reviewed

**[直接阅读中文原稿](paper-zh.md) · [中文 PDF](paper-zh.pdf)** · [English PDF](paper-en.pdf) · [Watch the ad](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/case/source.mp4)

[开发版工作流与分批图](PROCESS.md) · [三条公式与算例](FORMULAS.md) · [Event checklist](case/method.md) · [Data and code](DATA.md)

## Abstract

Game advertisers often make several variants of a successful ad. To tell what each version changes, a team needs a reliable account of the original. Some AI-generated game ads jump between events that defy everyday expectations. A model may recognize most of what appears on screen and still miss or misstate the change that drives the story.

We sent the same batches of sampled frames from one game ad to DeepSeek Flash through an API. With free-form notes, the final report fully described 79.1% of the target events. In an exploratory follow-up, we changed only the observation instructions. We asked the model to record the initial state of each batch and then describe changes image by image. Full coverage rose to 90.7%, at the cost of more tokens and more active request time. Against a separate workflow that reviewed batch boundaries, change notes used 50.7% fewer tokens and 53.2% less active request time.

Tracing events through the workflow also revealed that a program can discard correctly observed actions during validation. Comparing intermediate notes with the final report helped us locate these omissions. Each condition produced one report for comparison. The evaluator knew the conditions. Whether the differences hold for other ads remains open.

**Keywords**  game ad video understanding, automated analysis of user acquisition creatives, multimodal video analysis, cross-frame events, visual fact verification

## 1  Introduction

**When a game ad performs well, what should the next round of variants change, and what must it preserve?**

User acquisition teams produce several versions of an ad, run them in separate tests and compare their performance. [AppsFlyer](https://www.appsflyer.com/company/newsroom/pr/gaming-marketing/) [1] reports that leading game advertisers produced 2,400 to 2,600 creative variations per quarter in 2025, up 25% to 30% year over year. When several scripts draw on one breakdown of the original ad, an omission can propagate through the whole set. A team may think it changed one feature while inadvertently changing something it meant to keep.

AI has made it easier to generate variants. Describing the original can still be difficult. Some AI-generated game ads combine realistic images with highly abstract narratives. Time jumps, spatial relationships shift abruptly and successive states can defy physical intuition. The instant that surprises a viewer may be the very moment the team wants to preserve. A model that fills gaps with a plausible causal story can write that change out of the account.

Can we get a more complete account by changing how the model records its observations while holding the model and the images fixed? When the report omits an event, can we tell whether the loss occurred during observation, validation or writing? We trace target events from the video to the report and compare the resources each workflow used.

## 2  What makes an ad breakdown verifiable?

### 2.1  Defining a complete event

A list of people and objects can be exhaustive and still tell a scriptwriter little about what happened. A usable account also specifies who acted, what changed and in what order.

A **target event** is a visible fact that a report should convey about a specified time interval. Each event has its own requirements. These may concern the actor, action, possession, appearance or sequence. One event can span several frames, and one frame can support several events.

| Level | Question | Treatment in this study |
|---|---|---|
| Objects and states | What is visible and in what state? | Record features, locations and relationships. |
| Events and order | Who did what, and what changed? | Compare the sampled frames and the report against each requirement. |
| Function and intent | Does the footage establish a use or motive? | Leave it unknown when direct evidence is lacking. |
| Ad performance | Which edit affected views or installs? | Requires campaign data. We did not measure it. |

### 2.2  Related work and the question we ask

VideoAds [2] examines detail retrieval, summarization and reasoning in fast-paced ads. OACap [3] uses gaps in an existing description to guide further observation. Cheng et al. [4] study how combining examples in a single model request affects efficiency and performance. These studies provide context for ad understanding, additional observation and batching.

We follow a fact as it passes through the stages of one workflow. First, we compare the sampled images with the initial notes. Next, we compare the text before and after validation to see which observations the program rewrote or removed. Finally, we compare the material delivered to the writer with the finished report. When the records do not identify where information was lost, we leave the cause unresolved.

### 2.3  Units of comparison

We compare four reports against the same 43 events from one ad. Adjacent events may share visual evidence or depend on the same identification. The differences describe this particular ad. A study of generalization would need independent ads as its units of analysis.

Two local checks use Qwen3-VL-2B-Instruct. One asks whether single-image notes support an account of a change across images. The other measures the savings from reusing identical requests. They use a different model, tasks and timing conventions. Section 7 reports them separately.

## 3  Sampling, recording changes and reusing answers

The application selects and batches frames. The model examines each batch independently. The program restores chronological order before the model writes the final account. Code executes Equations (1) and (3). Equation (2) describes the task we give the model in its observation prompt.

### 3.1  Which frames enter each request?

Sending every frame would repeatedly submit similar images. A fixed schedule gives the comparison groups the same images and lets us trace each observation to a frame in the source.

<p align="center"><img src="equations/eq-01.png" width="600" alt="Equation 1. sₖ = a + kd, bₖ = 1 + ⌊k/m⌋" /></p>

A continuous segment starts at source frame a. The stride d is the difference in source frame numbers between successive samples. Samples start at k = 0, and sₖ is the corresponding source frame. Each batch holds at most m images. Batch numbers bₖ start at 1. The floor operator ⌊·⌋ rounds down. Sampling restarts after a gap in the source timeline.

Here a = 0, d = 10 and m = 29. Frames 0 through 280 fill the first batch, and frame 290 starts the second. **The initial pass sent 220 of 2,195 frames in eight batches, 90.0% fewer images than sending every frame.** Short actions can fall between samples. We ran no full-frame baseline, so this calculation gives no measured speedup.

### 3.2  Record the initial state, then describe each change

An object can remain visible while its state changes. At the start of each batch the model identifies people, objects, locations, possession and visible states. It looks for subjects afresh in every subsequent image before comparing it with the previous one. It merges only confirmed continuities and records frame numbers for changes, including brief events at the edges or in the background.

<p align="center"><img src="equations/eq-02.png" width="600" alt="Equation 2. Δₖ⁺ = Sₖ ∖ Sₖ₋₁, Δₖ⁻ = Sₖ₋₁ ∖ Sₖ" /></p>

Sₖ and Sₖ₋₁ contain facts that can be compared in the current and preceding image. The set difference ∖ removes the facts shared by both sets. Δₖ⁺ records facts that now hold. Δₖ⁻ records facts that have ceased to hold. Identity, correspondence and visibility must first be established. When occlusion, a cut or uncertain identity breaks that comparison, the state is unknown. Failure to see a fact once does not establish that it has changed.

**The rule asks the model to write down what changed between two states.** The program supplies no object list and does not resolve identity for the model. Section 5 tracks gains and losses in the report.

### 3.3  When is a previous answer reusable?

Adjacent tasks may ask the same question about the same image. A validated answer to an identical request can save a call.

<p align="center"><img src="equations/eq-03.png" width="600" alt="Equation 3. cᵢ = 1[κ(qᵢ) ∉ Hᵢ]" /></p>

For request qᵢ at position i, κ generates a key from model settings, prompts, input content, image bytes and order. Hᵢ starts empty and contains keys with validated answers from the same step in the current run. The symbol ∉ means “is absent from.” The indicator sets cᵢ to 1 for a new call. Otherwise cᵢ is 0 and the program retrieves and rechecks the earlier answer.

**Reuse avoids duplicate computation.** A different question about the same image requires a new call. No request qualified in the main case. Section 7.2 tests reuse independently.

## 4  Study design and scoring

### 4.1  Which reports are comparable?

We selected a game ad that had exposed recognition errors during development. It contains 2,195 frames at 30 frames per second, spanning 73.17 seconds. We resized images from 720 × 1,280 to 432 × 768 pixels. Each condition ran in an isolated session with DeepSeek Flash in the enterprise harness. Sessions had no access to prior breakdowns or to the checklist. We compared one completed report per condition.

| Condition | What the model received and produced | Question |
|---|---|---|
| A  Self-directed | The model sampled every two seconds, then chose intervals to revisit. | How does the model inspect and summarize the ad on its own? |
| B  Free notes | Describe each of eight fixed batches freely. Write from the notes in chronological order. | What does a fixed-input baseline produce? |
| C  Structured review | Record actions, states and evidence in fields. Validate the fields and review batch boundaries. | Where does information change during review? |
| C2  Change notes | Keep B’s inputs and writing task. Record initial states, changes and uncertainties. | What happens if only the observation instructions change? |

In A the user asked only for a breakdown. We disabled the default workflow and provided a read-only viewer. The viewer could return up to 220 images in at most 12 rounds. Each round retained at most the 50 most recent images. The model saw 114 distinct images. Its selection, context and report length differed from the other conditions, so we use A for description only.

B, C and C2 used the same 220 images selected by Equation (1). The first seven batches held 29 images each and the last held 17. At most three batches ran at once. As each finished, the next started. The program restored chronological order after all batches had returned. C also sent 78 image instances in eight review requests at seven boundaries. Appendix A distinguishes the development workflow from the study runs.

**The closest comparison is B versus C2.** Neither reviewed boundaries. We designed C2 as an exploratory follow-up to B after reading the results for A, B and C. Comparing C with C2 changes both the note format and the review procedure, so it cannot isolate the effect of review.

### 4.2  What counts as a fully described event?

We listed visible events from the sampled images, then scored each event once per report. An account was complete if it met all requirements, partial if it met only some, contradictory if it contradicted a key fact, and missing if it never mentioned the event.

Full event coverage is the fraction of the 43 events described completely. It does not separately score timing errors, unsupported claims outside the checklist or narrative quality. It cannot establish the accuracy of every statement in the report.

The same AI assistant compiled the checklist and scored the reports with knowledge of their conditions. There was no independent human review. Events absent from the samples may also be absent from the checklist.

### 4.3  Resource use

We count each image transmission, including repeats. Token counts come from the service logs. Cumulative time sums individual request durations. Active request time counts intervals with at least one request in progress, counting overlaps once. Both exclude offline preparation, manual pauses and the product’s text recognition, speech transcription, retrieval, tagging and archiving stages.

## 5  Results and resource use

### 5.1  Six events gained full coverage and one lost it

*Table 1. Coverage of the same checklist. Each row totals 43 events.*

| Condition | Full | Partial | Conflict | Missing | Full coverage |
|---|---:|---:|---:|---:|---:|
| A  Self-directed | 1 | 22 | 0 | 20 | 2.3% |
| B  Free notes | 34 | 9 | 0 | 0 | 79.1% |
| C  Structured review | 33 | 9 | 1 | 0 | 76.7% |
| C2  Change notes | **39** | 4 | 0 | 0 | **90.7%** |

B and C2 mentioned all 43 events. Both described 33 in full and three only partially. The other seven changed category.

*Table 2. Paired changes in the reports. IDs follow the public event checklist.*

| ID | B → C2 | Difference in the account |
|---|---|---|
| 2 | Partial → Full | B placed the pink egg near the counter. C2 said it landed on the surface. |
| 18 | Partial → Full | B said “red crustacean” on a counter. C2 specified a red lobster on the scale. |
| 27 | Partial → Full | C2 mentioned the disappearance of the luggage as the tricycle appeared. |
| 28 | Partial → Full | C2 distinguished hanging fabric beside the mattress from a canopy raised above it. |
| 39 | Partial → Full | C2 identified the toothed mechanical fish that followed the tentacles. |
| 40 | Partial → Full | C2 distinguished the mechanical fish from the later turtle with a transparent dome. |
| 14 | Full → Partial | C2 recorded the states before and after the drop but missed the action. |

The difference was 11.6 percentage points. Event 18 involved the name and placement of an object. Events 39 and 40 shared a transformation. The net gain of five includes both recognition and sequencing, so attributing the entire gain to cross-frame reasoning would overstate the evidence.

Neither report fully covered events 10, 22 and 33. They omitted the other hand on the handlebar, the return of the fish’s stripes and the change to the front of the truck. C’s one contradiction was event 22, where the report described several fish in place of one.

### 5.2  The cost comparison depends on the baseline

*Table 3. Model requests and resource use. Times are in seconds.*

| Run | Calls | Images sent | Tokens | Cumulative | Active time |
|---|---:|---:|---:|---:|---:|
| A | 13 | 564 | 285,889 | 89.55 | 89.55 |
| B | 10 | 220 | 164,128 | 261.50 | 123.83 |
| C | 18 | 298 | 453,487 | 1,078.32 | 467.13 |
| C2 | 10 | 220 | 223,365 | 487.69 | 218.84 |

**Compared with free notes (B),** C2 also made 10 calls and fully covered five more events on balance. It used 59,237 more tokens (36.1%) and about 95 more seconds of active request time (76.7%). Equal call counts did not imply equal costs.

**Compared with structured review (C),** C2 used 50.7% fewer tokens and 53.2% less active request time. The format and review count both changed. We cannot allocate these savings to a single change. Reuse saved no calls in the main case.

## 6  Tracing differences back to the footage

[Watch the ad](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/case/source.mp4) · [Read the event comparisons](case/method.md) · [Trace event 5](case/trace.md)

### 6.1  The canopy changed within one batch

<p align="center"><img src="case/f1140.jpg" width="150" alt="Frame 1140 at 38.00 s" /> <img src="case/f1150.jpg" width="150" alt="Frame 1150 at 38.33 s" /> <img src="case/f1160.jpg" width="150" alt="Frame 1160 at 38.67 s" /> <img src="case/f1170.jpg" width="150" alt="Frame 1170 at 39.00 s" /></p>

*Figure 1. Event 28 at 38.00, 38.33, 38.67 and 39.00 seconds. The first two images belong to batch 4 and the last two to batch 5.*

At the end of batch 4 the wooden platform already held a fire and a mattress. The first two images of batch 5 were about a third of a second apart. In frame 1,160, fabric hung behind the mattress to the right. In frame 1,170, a canopy stood above the mattress.

B listed the mattress, fabric and fire together. C2 separated the hanging fabric and the raised canopy into two successive states. Neither condition reviewed the boundary. These images alone cannot establish whether the fabric was the same piece.

### 6.2  An action fell between two samples

<p align="center"><img src="case/f0470.jpg" width="150" alt="Frame 470 at 15.67 s" /> <img src="case/f0475.jpg" width="150" alt="Frame 475 at 15.83 s" /> <img src="case/f0478.jpg" width="150" alt="Frame 478 at 15.93 s" /> <img src="case/f0480.jpg" width="150" alt="Frame 480 at 16.00 s" /></p>

*Figure 2. Event 14 at 15.67, 15.83, 15.93 and 16.00 seconds. We retrieved the two middle frames afterwards. B and C2 received only the first and last images in this sequence.*

**In the footage,** the man holds two items above the hopper at 15.67 seconds. Frames 475 and 478 show the bottle dropping in. By 16.00 seconds the items have left his hands, but his arms are still coming down.

**In the reports,** B explicitly described the man putting or throwing the items in. C2 placed the items above the hopper at 16.00 seconds and the man’s hands down at 16.33 seconds. Those are the model’s timestamps, later than the visible action. C2 scored partial because it omitted the act of dropping the items in. Timing errors received no separate penalty.

B described the action correctly even though neither set of sampled images directly showed the bottle falling.

### 6.3  Recognizing the rod and identifying who took it

<p align="center"><img src="case/f0020.jpg" width="150" alt="Frame 20 at 0.67 s" /> <img src="case/f0050.jpg" width="150" alt="Frame 50 at 1.67 s" /> <img src="case/f0060.jpg" width="150" alt="Frame 60 at 2.00 s" /> <img src="case/f0110.jpg" width="150" alt="Frame 110 at 3.67 s" /></p>

*Figure 3. Event 5. At 0.67 seconds a pink egg sits in front of the man in black. At 1.67 seconds a gold fishing rod is already visible above him. At 2.00 seconds he holds it with both hands. At 3.67 seconds he carries it away to the left.*

“A gold fishing rod appears” leaves its eventual owner unclear. The records for event 5 show how C lost this information.

| Stage in C | What survived at each step |
|---|---|
| Initial observation | The notes marked frames 50–110 and recorded the man holding the rod in both hands, turning and walking left. |
| Validation | A separate field for supporting evidence was empty. The program replaced the action with a review flag, retaining the time and object name. |
| Writing | The record no longer identified the holder or his direction. The final report mentioned only the rod’s appearance. |

Event 5 lies inside batch 1. Reviewing the boundary between frames 280 and 290 would miss it. Similar substitutions occurred for events 3, 5, 6 and 7, four of the five events that lost full coverage in C relative to B. The cause for event 35 remains unresolved.

One option is to preserve the observation and its frame numbers, flag the missing evidence separately and revisit that interval. We have not tested how many actions this would recover.

### 6.4  Why record a handoff if the object stays visible?

<p align="center"><img src="case/f0790.jpg" width="150" alt="Frame 790 at 26.33 s" /> <img src="case/f0800.jpg" width="150" alt="Frame 800 at 26.67 s" /> <img src="case/f0810.jpg" width="150" alt="Frame 810 at 27.00 s" /> <img src="case/f0820.jpg" width="150" alt="Frame 820 at 27.33 s" /></p>

*Figure 4. Event 20 at 26.33, 26.67, 27.00 and 27.33 seconds. The vendor hands the lobster back to the man.*

Both people support the lobster in frame 810. In frame 820 the vendor has let go and the man holds it alone. The object name is unchanged. Equation (2) captures the end of joint support and the start of sole possession.

B, C and C2 all covered this handoff fully. It illustrates how the rule works and contributes no gain to C2.

## 7  Two separate checks

### 7.1  Do single-image observations survive in the report?

We took frames 0, 10, 20, 30, 40 and 50 from each of three other ad openings. A local Qwen3-VL-2B-Instruct model saw one image per call. We asked for either a paragraph or an inventory of objects, positions and states. For 14 changes, we checked whether the two observations described the states before and after the change.

*Table 4. States recorded in the initial observations. Each row covers 14 changes.*

| Instruction | Neither | Before only | After only | Both |
|---|---:|---:|---:|---:|
| Paragraph | 10 | 2 | 2 | 0 |
| Object, position and state inventory | 8 | 0 | 4 | 2 |

The inventory preserved both states for two changes. A person lying on a bed sat up, and a red pen moved from the right of the image to the upper left. Whether the writer organized the observations by time or by object, only the person sitting up survived in full. Both pen positions appeared in the notes, yet the report never fully described the movement.

The model could not compare adjacent pictures during single-image observation. This check shows why it is useful to inspect the final report even if both states are present in the notes. It addresses a different question from the batched comparison in Section 5.

### 7.2  How many identical requests can be avoided?

We reused the three openings from Section 7.1. Six images per clip yielded five adjacent image pairs, for **15 pairs in total**. We asked two questions about each pair, giving 30 paired decisions. Each question required separate observations of the two images, or 60 calls if all requests were recomputed.

The second image in one pair can be the first in the next. Under Equation (3), we retrieved earlier answers and option scores only when the image, question and model settings also matched. Both conditions recomputed the final choice. Recalculation ran first for 15 decisions and reuse ran first for the other 15.

*Table 5. Reuse of identical requests in the local test.*

| Condition | Calls | Tokens | Local seconds | Agreement |
|---|---:|---:|---:|---:|
| Recompute | 60 | 25,888 | 15.26 | Baseline |
| Reuse | 51 | 22,002 | 13.22 | 30/30 |

Both conditions used Qwen3-VL-2B-Instruct locally. Timing included lookup, inference, recording and selection, excluding startup and warm-up. Reuse avoided nine calls. Both call count and token use fell by about 15.0%, and cumulative local time fell by 13.4%.

All 30 final choices matched the recomputed choices. Some questions concerned text or numbers on screen. This check measures agreement and resource use only. We exclude it from visual event coverage. An incorrect answer can also be reused unchanged.

## 8  Discussion and conclusions

### 8.1  Did recording changes improve completeness?

A team preparing variants needs to know which features stayed constant and which changes would alter the sequence if lost. In this case, **when the same model saw the same images, recording an initial state and subsequent changes yielded a more complete report than free notes.** Both mentioned every event on the checklist. What differed was whether they conveyed the order, participants and outcome.

Change notes gained full coverage on six events and lost it on one, a net increase of 11.6 percentage points. An event-by-event comparison can tell an editor which intervals warrant a second look. The checklist cannot identify which change influenced campaign performance.

### 8.2  Where should an editor look for a missing action?

First inspect what the model received. The instant the man dropped the bottle into the hopper fell between samples. If that action matters to the account, the editor needs to check the source footage between those frames.

Next, look at how the model organized its observations. The images before and after the canopy appeared were in the same batch. Listing the objects together obscured their order. Describing the states separately preserved it.

Finally, compare the text before and after validation. The first observation already described the man leaving with his fishing rod. A check for a missing evidence field replaced that description. More boundary checks would be unlikely to recover this action inside a batch. A useful next test is to preserve the original observation and review the frames it cites.

### 8.3  Can a more complete account also cost less?

Among the three fixed-sample conditions, free notes cost the least and change notes covered the most events fully. Change notes used less active request time and fewer tokens than structured review. They still cost more than free notes and lost an action that free notes had covered. If preserving previously correct observations takes priority, the current evidence does not justify replacing the baseline outright.

The separate reuse check shows how repeated work can be avoided. Because the main case had no identical requests, those savings cannot be attributed to the complete ad breakdown.

For a team developing variants, the practical result is an account it can check against the source. The next test is whether change notes can recover missing events while retaining previously correct facts on new ads under a matched budget.

## Appendix A  Development workflow and study runs

### A.1  From upload to the completed report

The development system has five stages. The main case tests image selection, observation, selected validation steps and writing. Text recognition, speech processing, retrieval and tagging have separate roles and do not contribute to the visual scores.

| Stage | How the program and model work together |
|---|---|
| 1  Identify the source | Check the project and report version. Retain that version’s evidence for a rewrite. Extract frames for a new video. |
| 2  Align the clocks | Index source frames by presentation time. Start a new segment after a gap. Recognize text separately for each extracted batch. In parallel, extract audio, transcribe speech and timestamp it. |
| 3  Observe batches | Dispatch each batch when its inputs are ready. The model identifies subjects and states in every image and notes changes with frame numbers. The program checks for identical requests before dispatch. |
| 4  Join segments | Review neighboring endpoints as soon as both batches and the required audio are ready. Revisit source images if needed while other batches continue. Once observations and audio are ready, look up domain knowledge and prior cases. Preserve evidence gaps in the merged notes. |
| 5  Write and archive | Reconstruct the timeline. One branch writes the report and shot-by-shot script while the other selects labels. Check versions and save the evidence and outputs. |

### A.2  Batch size and simultaneous requests

Each batch holds up to 29 images. Separately, observation and boundary review share 29 slots in the development system. A scheduling check using this video’s timestamps and simulated responses started eight ready batches at once. It made no model calls.

We limited initial observation to three concurrent batches in B, C and C2. The recorded peak was three in each run. C2 started batches 1, 2 and 3 together. Batch 3 returned first, and batch 4 took its place two milliseconds later. The first pass took 174.285 seconds. The 218.84 seconds of active time in Table 3 also include tool selection and writing.

*Table 6. Initial calls in C2. Sample every tenth frame. Times in seconds from the first dispatch.*

| Batch | Frame range | Images | Sent | Returned | After batch |
|---|---|---:|---:|---:|---:|
| 1 | 0–280 | 29 | 0.000 | 50.763 | — |
| 2 | 290–570 | 29 | 0.000 | 56.091 | — |
| 3 | 580–860 | 29 | 0.000 | 24.491 | — |
| 4 | 870–1150 | 29 | 24.493 | 78.786 | 3 |
| 5 | 1160–1440 | 29 | 50.765 | 126.630 | 1 |
| 6 | 1450–1730 | 29 | 56.093 | 124.531 | 2 |
| 7 | 1740–2020 | 29 | 78.787 | 142.228 | 4 |
| 8 | 2030–2190 | 17 | 124.532 | 174.285 | 6 |

<p align="center"><img src="case/timing.png" width="840" alt="Three concurrent slots in C2. Batch 4 follows 3, while 1 and 2 are still active." /></p>

B and C2 each used one call for tool selection, eight for observation and one for writing. After initial observation, C made eight review calls at seven boundaries. The extra call at the boundary between batches 4 and 5 checked the rider’s hand and handlebar. In A, repeatedly supplying earlier images brought the total to 564 image transmissions.

## Appendix B  Proposed validation and study materials

### B.1  Questions for future tests

Select ads that played no role in development. Fix prompts, sampling and scoring rules in advance. Test each ad in four conditions by crossing free notes and change notes with boundary review on and off. In a separate comparison, hold the observations fixed and vary only the handling of missing fields to see whether previously observed actions survive.

Repeat each condition and shuffle the reports. Two independent reviewers blinded to condition should inspect the footage, mark whether the samples include the key actions and score completeness, unsupported claims and timing errors. Report paired differences by ad, agreement between reviewers and variation across runs, including comparisons under matched budgets.

### B.2  Data and reproduction

AI assisted with organization, interpretation and writing. This revision uses the reports, request logs and scores from version 23. We made no new model calls. The two intermediate frames in Figure 2 were retrieved for this revision and did not change the scores.

[Supporting dataset DOI 10.57967/hf/12639](https://doi.org/10.57967/hf/12639) · [Watch the original ad](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/case/source.mp4)

[43 event scores](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/20cb374257867e58b3d8edd16b5216f1716bbe34/case/events.csv) · [Validation trace](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/case/trace.md) · [Batch schedule](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/20cb374257867e58b3d8edd16b5216f1716bbe34/case/schedule.csv) · [Workflow](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/PROCESS.md) · [Worked equations](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/20cb374257867e58b3d8edd16b5216f1716bbe34/FORMULAS.md)

[Request log](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/20cb374257867e58b3d8edd16b5216f1716bbe34/case/calls.csv) · [Report B](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/20cb374257867e58b3d8edd16b5216f1716bbe34/case/B.txt) · [Report C](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/20cb374257867e58b3d8edd16b5216f1716bbe34/case/C.txt) · [Report C2](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/20cb374257867e58b3d8edd16b5216f1716bbe34/case/C2.txt) · [Single-image notes](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/20cb374257867e58b3d8edd16b5216f1716bbe34/event_trace.csv) · [Reuse records](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/20cb374257867e58b3d8edd16b5216f1716bbe34/reuse.csv)

Follow the [data guide](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/DATA.md) to obtain the materials. Run these commands in the repository root. They check the main case, batch timings, equation examples, single-image observations and call costs, respectively.

```text
python case/audit.py
python case/schedule.py
python case/rules.py
python audit_events.py --check
python audit_calls.py --check
```

## References

1. AppsFlyer. [State of Gaming for Marketers 2026](https://www.appsflyer.com/company/newsroom/pr/gaming-marketing/). Report highlights, January 14, 2026.

2. Zheyuan Zhang et al., [VideoAds for Fast-Paced Video Understanding](https://openaccess.thecvf.com/content/ICCV2025/papers/Zhang_VideoAds_for_Fast-Paced_Video_Understanding_ICCV_2025_paper.pdf), ICCV, 2025.

3. Hao Shi et al., [OACap: Caption-Guided Active Observation for Detailed Video Captioning](https://arxiv.org/abs/2610.29327), arXiv:2610.29327, 2026.

4. Zhoujun Cheng, Jungo Kasai, and Tao Yu, [Batch Prompting: Efficient Inference with Large Language Model APIs](https://aclanthology.org/2023.emnlp-industry.74/), EMNLP Industry Track, 2023.

---

[Data and code](DATA.md) · [LaTeX](equations/equations.tex) · [Study materials](PROCESS.md) · [Checksums](SHA256SUMS) · [Citation](CITATION.cff) · [Hugging Face dataset](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding)

The DOI identifies the supporting dataset. The source media remain the property of their respective rights holders.
