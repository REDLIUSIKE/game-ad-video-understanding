# Optimizing Multimodal Large Language Model Inference for Game Advertising Video Understanding

**[直接阅读中文原稿](paper-zh.md) · [中文 PDF](paper-zh.pdf)** · [中文公式与原片算例](FORMULAS.md)

**Can a model keep track of who took what?**

Heng Liu, Chengdu, China

*Research manuscript, version 22, December 2026. Not peer reviewed.*

[English PDF](paper-en.pdf) · [Worked equations](FORMULAS.md) · [Study materials](PROCESS.md)

## Abstract

Two men step up to the same counter in a game ad. The man in a black tank top leaves with a gold fishing rod. The man in a red tank top takes a bottle fitted with a funnel. A model can name both objects and still confuse who took which one.

We keep the model fixed and change how the application sends images through the API and records observations. The model examines every sampled image in a batch. It describes the first in full, then records changes such as arrivals, departures and transfers. A final call turns the notes into a chronological account.

In an exploratory run on this ad, the report covered 90.7% of target events in full, 11.6 percentage points above free descriptions of the same batches. Compared with structured checks that included a second look across batch boundaries, the exploratory run used 50.7% fewer tokens and 53.2% less active request time. These comparisons concern one development case and need testing on new ads.

**Keywords**  game ad video understanding, automated analysis of user acquisition creatives, multimodal large language models, inference optimization, API calls, factual verification

[Watch the ad](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/case/source.mp4) · [Event-by-event comparison](case/method.md) · [Call records](case/calls.csv)

<p align="center"><img src="case/f0020.jpg" width="150" alt="0.67 s" /> <img src="case/f0060.jpg" width="150" alt="2.00 s" /> <img src="case/f0120.jpg" width="150" alt="4.00 s" /> <img src="case/f0150.jpg" width="150" alt="5.00 s" /></p>

Figure 1. At 0.67 s, a red-haired woman raises a hammer over a glowing pink egg in front of the man in a black tank top. At 2.00 s, he holds a gold fishing rod. At 4.00 s, the man in a red tank top places a blue egg on the counter. At 5.00 s, a clear bottle with a funnel stands there.

## 1  Introduction

Game advertising teams break a finished video into shots for writers and editors. A note that lists two men, a rod and a bottle leaves an editor to work out who took what, who left first and whom the next shot follows. One mistaken handoff can shift several scenes to the wrong character.

Game ads often defy everyday expectations. Live action gives way to animation. A moving vehicle grows crab legs. A sea turtle carries a building that barely changes while the entire structure beneath it transforms. Relying on familiar stories risks inventing actions. Summarizing only the most prominent object can miss the point of the shot.

We ask how an application can select images, prompt a fixed model and assemble its responses into a faithful account without retraining. We first compare the events gained and lost in the final text. We then examine calls, token use and time.

## 2  Related work

VideoAds evaluates visual search, summarization and reasoning on fast-paced ads. [1](https://openaccess.thecvf.com/content/ICCV2025/papers/Zhang_VideoAds_for_Fast-Paced_Video_Understanding_ICCV_2025_paper.pdf) NOAH examines invented and omitted details when events depart from familiar narratives. [2](https://arxiv.org/abs/2511.06475) A game ad can test both skills. A model may locate the frame with a fishing rod yet misidentify the person who took it.

OACap uses gaps in an existing description to guide further observation. [3](https://arxiv.org/abs/2610.29327) In our single-image study, the input images stay fixed and the writer sees only the notes. Comparing the two answers distinguishes details missing from the notes from those lost when writing the report.

Cheng and colleagues study the cost of putting several examples in a single prompt. [4](https://arxiv.org/abs/2301.08721) We group questions about the same image and check both the individual answers and the account written from them.

Section 3 describes three rules for model calls. Section 4 compares three approaches and an exploratory follow-up on a complete ad. Sections 5–7 test itemized observations, grouped questions and exact reuse separately. We compare results within each task.

## 3  Which images to send, what to record and when to reuse an answer

Consider the return of a lobster. The application selects the images, the model records who holds the lobster, and the application checks for duplicate requests before asking a follow-up question.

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

[See frames 810 and 820 and the three worked examples](FORMULAS.md)

### 3.4  From the uploaded video to the final report

Uploading a video and asking for a breakdown normally starts the enterprise workflow. We describe the visual analysis steps below. The comparisons in Section 4 run different subsets of these steps.

### Step 1. Keep the source time of each image

The application records each frame number and its start and end times. Identical consecutive frames can share one stored image while keeping separate timestamps. Sampling follows Equation (1) and restarts after a timing gap. An editor can locate each sample, but a brief action between two samples can still be missed.

### Step 2. Inspect each image without a predefined list of objects

Each batch starts without a list of subjects. The model finds people, objects and changes in the surroundings. It can see the whole batch while checking each image. In the structured workflow, it assigns a local identifier to each subject and records frame ranges, changes, visibility and supporting frames.

The application can process batches in parallel, subject to a ceiling of 29, the remaining batches, the configured limit and the account quota. We ran up to three requests at once. This overlaps waiting time while leaving each request’s tokens chargeable.

### Step 3. Check missing images, occlusion and identity across batches

The program checks image coverage and frame references. It can resend a missing image or split a batch that exceeds capacity. Occlusion requires a different response. Keep what is visible before and after the gap, and mark the hidden part as uncertain. Section 4.3 shows how a check discarded a visible action.

Local identifiers restart with each batch. To link people and objects across batches, the application groups comparisons that share candidates and can resend images from both sides of a boundary. A confirmed match links the subject while preserving its successive states. The writer receives the resulting notes in time order.

### Step 4. Trace the report back to the video

To check “the man carries the lobster away,” compare the frames with the initial observations, the notes passed to the writer and the final sentence. This separates missing observations from losses during processing or writing. This last step belongs to our evaluation, outside the automated workflow.

Equation (3) applies only to eligible requests. Failed calls, missing images, repairs and independent repetitions require fresh calls. Sharing a file saves storage but cannot replace this check.

## 4  Two hammer swings at the same counter

In Figure 1, the man in a black tank top walks away with a rod. The man in red later takes the bottle to a second location. The order matters because the camera goes on to follow only the second man.

### 4.1  Three initial conditions and an exploratory follow-up

We chose an ad that had exposed errors involving people and props. It has 2,195 frames at 30 fps over 73.17 seconds. We resized images from 720 × 1,280 to 432 × 768. Each run used DeepSeek Flash in a fresh enterprise Harness session without search, past answers or the scoring list.

**A. Model-selected views.** We disabled the default workflow. The model received a read-only viewer and the request “Break down this video.” We allowed 220 returned images over at most 12 rounds and requested a report at the limit. The model sampled every two seconds and revisited portions. It saw 114 distinct images with the latest 50 available in context.

**B. Free notes on fixed samples.** We took every tenth frame from 0 through 2,190. The model freely described the 220 images in eight batches. A final request used the notes to write a chronological account.

**C. Structured notes and boundary review.** The model saw the same initial images as B and recorded subjects, states, actions and evidence. Eight review calls across seven boundaries added 78 image inputs. We merged the records and used the same writing instruction as B.

**C2. Initial state followed by changes.** After reviewing the first three runs, we returned to B and changed only the observation instructions. The model described the first image of each batch in full, inspected every subsequent image and noted changes and uncertainties under Equation (2). It retained B’s images, batches and writing instructions, with no extra boundary review.

<p align="center"><img src="case/f0470.jpg" width="150" alt="15.67 s" /> <img src="case/f0500.jpg" width="150" alt="16.67 s" /> <img src="case/f0600.jpg" width="150" alt="20.00 s" /> <img src="case/f0850.jpg" width="150" alt="28.33 s" /></p>

The man in red at 15.67, 16.67, 20.00 and 28.33 s. He holds two items above a hopper. A striped fish appears. He rides away with the fish and places it on a scale.

[Original video](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/case/source.mp4) · [All 43 judgments](case/method.md) · [Raw A](case/A.txt) · [B](case/B.txt) · [C](case/C.txt) · [Follow-up C2](case/C2.txt)

### 4.2  How many events did each report cover, and at what cost?

We specified 43 events from the sampled images before reading the reports. A full description identifies the key subject, action and transition. We distinguish partial descriptions, contradictions and omissions. The same AI assistant prepared the list and scored the reports with group labels visible. There was no independent human review.

**Table M1. Event coverage in the reports. C2 was added after viewing the main results.**

| Path | Full | Partial | Conflict | Absent | Full share |
| --- | --- | --- | --- | --- | --- |
| A | 1 | 22 | 0 | 20 | 2.3% |
| B | 34 | 9 | 0 | 0 | 79.1% |
| C | 33 | 9 | 1 | 0 | 76.7% |
| C2 | 39 | 4 | 0 | 0 | 90.7% |

A discussed marketing and speculated about a download prompt where a pod actually dives. A had a broader assignment and different images, context and report length. Its 2.3% measures coverage of these particular targets in one report. It cannot establish the model’s recognition accuracy.

**Table M2. Model use in the same runs. Both time columns are in seconds.**

| Path | Calls | Images | Tokens | Sum | Active |
| --- | --- | --- | --- | --- | --- |
| A | 13 | 564 | 285,889 | 89.55 | 89.55 |
| B | 10 | 220 | 164,128 | 261.50 | 123.83 |
| C | 18 | 298 | 453,487 | 1,078.32 | 467.13 |
| C2 | 10 | 220 | 223,365 | 487.69 | 218.84 |

**Why do eight batches require ten calls?** In B and C2 the model first selected a tool, then inspected eight batches and wrote one report. C added eight boundary reviews for a total of 18 calls. A had 12 tool rounds followed by a report, or 13 calls.

We count an image each time it enters a request, so A’s 114 distinct pictures account for 564 inputs. Token counts come from the service. Summed time adds all call durations. Active time counts overlaps once. Both exclude offline preparation and manual pauses.

B used 42.6% fewer tokens than A and had longer active time. C gained four full events over B, while five previously complete accounts became partial. Boundary reviews repeated images with different questions, so none qualified for reuse under Equation (3).

The archive includes per-call frame indices, tokens, times and event decisions. Run python case/audit.py to recompute the tables.

### 4.3  What happened between observation and writing?

**The missing exit.** C initially recorded the man holding the rod, turning and walking away, with frame references. A separate evidence field was empty. The program replaced the action with an uncertainty notice before writing. In all, the filter affected records for items 3, 5, 6 and 7.

[Compare the four observations before and after validation](case/trace.md)

<p align="center"><img src="case/f0860.jpg" width="150" alt="28.67 s" /> <img src="case/f0880.jpg" width="150" alt="29.33 s" /> <img src="case/f0920.jpg" width="150" alt="30.67 s" /> <img src="case/f1060.jpg" width="150" alt="35.33 s" /></p>

Figure 2. The fish glows blue at 28.67 s and its stripes reappear at 29.33 s. At 30.67 s, the man in red presses his palms together. A crab hangs behind him. At 35.33 s he holds up the fish as he rides.

**Who held the crab?** B and C2 put it in the hands of the man in red. C avoided that error but described several fish on the scale. Coverage alone misses extra claims.

<p align="center"><img src="case/f1800.jpg" width="150" alt="60.00 s" /> <img src="case/f1950.jpg" width="150" alt="65.00 s" /> <img src="case/f2010.jpg" width="150" alt="67.00 s" /> <img src="case/f2190.jpg" width="150" alt="73.00 s" /></p>

Figure 3. At 60, 65, 67 and 73 s, the pictures show tentacles, a mechanical shark, a turtle and finally a pod under water.

**What changed beneath the building?** B mentioned a turtle while the mechanical shark was still visible. C distinguished both transformations, the lobster reaching the scale and the luggage disappearing. These were its four gains over B.

### 4.4  What did recording changes improve?

C2 retained 33 full events from B, gained six and only partly described item 14. It used 36.1% more tokens and 76.7% more active time than B. Against C it used 50.7% fewer tokens and 53.2% less active time. Omitting the extra review also changed the workload, so Equation (2) cannot account for all the savings.

### 4.5  Where did the reports differ most?

**Table M3. Complete events by sequence. Each target belongs to one sequence.**

| Sequence | Targets | A | B | C | C2 |
| --- | --- | --- | --- | --- | --- |
| Pier and bottle | 10 | 0 | 8 | 4 | 9 |
| Hopper | 6 | 1 | 6 | 6 | 5 |
| Scale and fish | 9 | 0 | 7 | 8 | 8 |
| Vehicle and rooms | 10 | 0 | 7 | 7 | 9 |
| Moving base and dive | 8 | 0 | 6 | 8 | 8 |

At the counter, C2 added the man in black placing the pink egg on the stone surface. Later it recorded the fire, mattress and canopy appearing in order on the expanding deck. Together with the four events C also recovered, these account for its six gains over B.

Item 14 requires the man putting two items into the hopper. B described that action. C2 reported the items above the opening and then the man lowering his hands. We rated this partial. C2 also placed the first blue flash at 1.33 s instead of 1.00 s. Timestamps locate events but are not scored.

### 4.6  What do the other experiments test?

**Single images.** We chose one vertical ad per category in a predetermined order, excluding near-duplicates of earlier examples. The openings show two rooms, a battle and a number puzzle. A local Qwen3-VL-2B-Instruct received frames 0, 10, 20, 30, 40 and 50 separately.

Each image elicited a paragraph and a list of subjects and states. Each set of notes supported two reports, one chronological and one linking observations by subject. This produced four reports per opening. Each comparison held the other instruction fixed.

**Grouping and reuse.** On a fourth ad, the enterprise DeepSeek Flash API took two questions about one image either separately or together. A separate local Qwen experiment compared fresh calls with reuse of identical requests.

Of 17 proposed events, three required reading words or numbers. The clips contributed four, five and five visual changes. The same AI assisted with labeling and scoring. Group labels were hidden while rating the reports before tracing the notes. There was no independent human review. We report calls, total tokens and summed request durations within each study.

[Case requests](case/calls.csv) · [Other clips and reproduction guide](PROCESS.md)

## 5  How itemization affected the final description

**Table 1. Earlier and later states documented for the same 14 changes.**

| First pass | Neither | Before only | After only | Both | Total |
| --- | --- | --- | --- | --- | --- |
| Paragraph | 10 | 2 | 2 | 0 | 14 |
| Itemized list | 8 | 0 | 4 | 2 | 14 |

The paragraphs documented one state for each of four changes. Itemization retained all four cues and added four later states. Only two additions had a recorded starting point. For the other two we could not verify the transition from the text alone.

### 5.1  Two changes with both states recorded

**A person sits up.** At frame 30 both formats placed someone lying on the bed on the left. At frame 50 the paragraph still described a person curled up on the bed. The list described a man sitting on it. Both summaries of the list captured the change in posture. Neither correctly reported the person raising their hands to cover their nose and mouth.

**A pen moves to the upper left.** The list placed the pen on the right at frame 0 and a hand holding it at the upper left at frame 10. The chronological account mentioned the pen on the right and later a hand holding it, without giving the destination. The object prompt omitted the movement altogether.

**Table 2. Paired outcomes for each summary prompt. Each column counts 14 changes.**

| Report from paragraphs | Report from lists | Time prompt | Object prompt |
| --- | --- | --- | --- |
| Conflict | Complete | 1 | 1 |
| Omitted | Partial | 2 | 1 |
| Partial | Omitted | 4 | 3 |
| Partial | Partial | 2 | 2 |
| Omitted | Omitted | 4 | 6 |
| Conflict | Conflict | 1 | 1 |
| Total |  | 14 | 14 |

Both prompts corrected the same posture error. Under the time prompt, four partial accounts disappeared and two omissions became partial accounts. The corresponding counts under the object prompt were three and one. Appendix A lists every change.

The two prompts shared the same evidence. Neither baseline summary captured a whole event, so preservation of complete events remains untested.

### 5.2  Why did the same call count cost 6,843 more tokens?

Both prompts requested about 100 Chinese characters per frame. Listing objects, locations and states produced longer outputs. The next call also had to read those outputs.

**Table 3. Total cost per condition across three openings, including all 21 calls.**

| First pass | Summary | Tokens | Seconds | Reports at token limit |
| --- | --- | --- | --- | --- |
| Paragraph | Time | 12,292 | 20.97 | 0 / 3 |
| Itemized list | Time | 19,135 | 43.60 | 2 / 3 |
| Paragraph | Object | 11,994 | 19.00 | 0 / 3 |
| Itemized list | Object | 18,935 | 42.15 | 2 / 3 |

Consider the time prompt. During 18 image calls, input grew by 810 tokens. Output rose from 1,288 to 4,036 tokens, adding 2,748. The three summaries then read 2,741 more tokens and wrote 544 more. Together these four differences account for the extra 6,843 tokens.

Two itemized records reached the 384-token cap. The program dropped the last row of each before summarization. Under both prompts the reports from lists hit the 640-token limit on the two-room scene and the battle. Truncation may explain some omissions. Both puzzle reports from lists finished normally and still missed the full path of the pen.

## 6  Grouping questions on a single image

The first comparison showed that the output of one call can increase the cost of the next. We examined another option on a fourth ad, asking several questions in one call so that the same image need only be sent once.

### 6.1  Asking twice or asking two things at once

The model received 17 frames sampled every ten frames from 0 to 160 in one request and produced 36 observations. The experiment fixed the crop and questions. Grouping removed a repeated image input but let each question influence the other. We also tested the reversed order.

Frame 0 supplied a reference. We also checked frames 20, 40, 60, 80, 100, 120, 140 and 160. All nine images contribute to cost. Only 16 checks on the later eight images are scored. Grouping asked about the weapon first, then the effect. We also reversed the order. The separate calls requested candidate scores as well, so the comparison cannot isolate grouping alone.

### 6.2  Three more matching answers, one fewer complete fact

**Table 4. Attribute checks on the fourth ad. Costs cover verification alone.**

| Question format | Agreement | Calls | Tokens | Seconds |
| --- | --- | --- | --- | --- |
| Separate | 8 / 16 | 18 | 12,756 | 32.06 |
| Grouped | 11 / 16 | 9 | 8,625 | 23.90 |
| Grouped, order reversed | 9 / 16 | 9 | 7,770 | 27.75 |

Grouping in the original order preserved all eight answers that agreed with the provisional labels. Three more agreed, all about the weapon. At frame 160 the reference was “unclear.” Reversing the order retained only the gain at frame 40. Excluding seven uncertain labels left agreement on four and six of the nine checks for separate and grouped calls, respectively.

Grouping reduced verification tokens by 32.4% and summed verification time by 25.5%. We then passed each set of checks to the same report generator and assessed ten prespecified facts. The reverse-order condition ended after verification.

**Table 5. Coverage of ten report facts. Costs include observation, checks and writing.**

| Question format | Complete | Partial | Omitted | Calls | Tokens | Seconds |
| --- | --- | --- | --- | --- | --- | --- |
| Separate | 7 | 0 | 3 | 20 | 55,345 | 159.47 |
| Grouped | 6 | 2 | 2 | 11 | 50,635 | 164.19 |

Five of the seven facts originally covered in full stayed complete. Two became partial. The grouped report gained one detail, a blue-white crystal above and to the left of the character in the opening frame. The grouped report therefore lost two facts it had previously described in full.

Both losses concerned cards. At frame 150 the report needed to convey a darker background, two new cards and a highlight on the left card. At 160 the row shifted left and the former right card lit up. The three better answers concerned the weapon. The data do not tell us whether those answers contributed to the missing card details.

### 6.3  Nine fewer calls, more accumulated time

Both paths include the same 101.79 seconds of initial observation. Grouping saved about 8.16 seconds of checks. Writing took 38.50 seconds instead of 25.61, adding about 12.89 seconds. Across all stages the call count fell from 20 to 11 and tokens fell by 8.5%, while summed duration rose 3.0%.

Each report was generated once. Because service load can vary, we cannot infer that grouping consistently speeds up or slows down writing.

## 7  Reusing identical requests

Grouping changes the context of a question. Another way to save calls is to look for computations already performed. For example, when tracking an object across three observations, the same question about the middle image might arise twice. Reuse requires matching both the request and the model environment.

### 7.1  Reusing single-frame answers and recomputing each pair

We replayed 30 pairs of decisions in a fixed local Qwen environment. Each pair covered two time points. A request contained only the current image and used a fixed order of choices within a pair. The model returned a choice and candidate scores. Following Equation (3), we stored the original response for a single image within the batch and recomputed the decision for each pair.

The two conditions alternated which ran first, with 15 pairs in each order. The baseline issued a fresh request at each time point. The other condition retrieved stored results on exact matches. Timing included lookup, inference, recording and selection. It excluded shared startup, warm-up and request construction.

**Table 6. The two policies returned the same choices for all 30 pairs.**

| Policy | Pairs | Calls | Tokens | Local seconds |
| --- | --- | --- | --- | --- |
| Call each time | 30 | 60 | 25,888 | 15.26 |
| Exact reuse | 30 | 51 | 22,002 | 13.22 |

Of the 30 pairs, 21 still required two calls and nine required one, for 51 calls in total. Reuse saved 3,886 tokens, or 15.0%, and reduced accumulated local time by 13.4%. The raw replies and final choices agreed across all pairs.

### 7.2  What agreement establishes

Nine fewer calls left these decisions unchanged. This separate test included reading tasks. It had no independent correctness labels. The comparison establishes agreement on these inputs. It cannot establish visual recognition accuracy on new ads.

Both grouping and reuse happened to save nine calls. Grouping changes the question context and calls for evaluation of the resulting report. Exact reuse skips an identical computation, so the first check is whether the returned value agrees with a fresh call. The two experiments used different tasks and model environments.

When an application needs independent samples from the same prompt, a stored answer would repeat one draw. Such requests should be rerun. A change in the model, image content, question or choice order also invalidates the previous result.

## 8  Discussion

**Accuracy.** A missing explanation should trigger a review of the cited images. When glare hides the point of contact, a report can still describe the hammer rising and falling. Future tests should distinguish incomplete records from obstructed views.

**Time.** Parallel calls can overlap, but extra reviews take time. Measuring user wait time requires repeated runs from upload to delivery under comparable service loads.

**Cost.** Nearly identical images can capture a change of hands. Skipping one risks losing the action. Reusing an identical request avoids that particular risk. Grouping different questions changes the context and calls for another check of the report.

### 8.1  Limits of the evidence

We chose the main ad deliberately. Events share images and the initial results informed the follow-up. Full coverage counts specified events. Timing accuracy and additional claims require separate review. The next test should fix report length, time budget and scoring criteria, then use unseen ads and independent reviewers blinded to condition.

## 9  Conclusion

On the same 220 pictures, recording changes after an initial description yielded the most complete events. Free notes used the fewest tokens. Both missed details. Tracing a sentence back to the images and notes lets an editor decide whether to inspect a frame, recover an observation or revise the writing.

**Materials and authorship.** We share the main video, selected images, responses and call records, plus authorized excerpts and records for the other ads. The enterprise runtime remains private. The author used AI for annotation, scoring, analysis, programming and bilingual writing and takes responsibility for the manuscript. The DOI identifies the dataset.

## References

1. Zheyuan Zhang et al., [VideoAds for Fast-Paced Video Understanding](https://openaccess.thecvf.com/content/ICCV2025/papers/Zhang_VideoAds_for_Fast-Paced_Video_Understanding_ICCV_2025_paper.pdf), ICCV, 2025.

2. Kyuho Lee et al., [NOAH: Benchmarking Narrative Prior driven Hallucination and Omission in Video Large Language Models](https://arxiv.org/abs/2511.06475), arXiv:2511.06475, 2025.

3. Hao Shi et al., [OACap: Caption-Guided Active Observation for Detailed Video Captioning](https://arxiv.org/abs/2610.29327), arXiv:2610.29327, 2026.

4. Zhoujun Cheng, Jungo Kasai, and Tao Yu, [Batch Prompting: Efficient Inference with Large Language Model APIs](https://arxiv.org/abs/2301.08721), arXiv:2301.08721, 2023.

5. Nicolai Wojke, Alex Bewley, and Dietrich Paulus, [Simple Online and Realtime Tracking with a Deep Association Metric](https://arxiv.org/abs/1703.07402), arXiv:1703.07402, 2017.

[Source dataset DOI 10.57967/hf/12639](https://doi.org/10.57967/hf/12639)  ·  [Analysis code](https://github.com/REDLIUSIKE/game-ad-video-understanding)

## Appendix A. The 14 reference changes

Each row describes one change. Paragraph and List give the frame numbers supporting the earlier and later states in the paragraph descriptions and itemized notes. A dash denotes an unrecorded state. Zero denotes the first frame. A recorded cue may occur after the first visible evidence of a change.

**Table A1. Frame numbers supporting each state and paired outcomes in the final text.**

| ID | Reference change (abridged) | Paragraph | List | Time | Object |
| --- | --- | --- | --- | --- | --- |
| T1-1 | Roof smoke spreads from a small plume | – / 40 | – / 40 | P→P | P→P |
| T1-2 | Smoke appears above the left bedroom | – / – | – / – | O→O | O→O |
| T1-3 | Person in bed goes from lying to sitting up | 30 / – | 30 / 50 | X→C | X→C |
| T1-4 | Person raises hands to cover nose and mouth | – / – | – / – | X→X | X→X |
| T2-1 | Creature descends toward the ground | – / – | – / – | O→O | O→O |
| T2-2 | Orange flame gives way to a purple symbol | – / – | – / 20 | P→O | P→P |
| T2-5 | Dark shape on the right becomes a blue beam | – / – | – / – | P→O | O→O |
| T2-6 | Creature reappears as the beam fades | – / 50 | – / 50 | O→O | O→O |
| T2-7 | Red health bar falls below half | – / – | – / – | O→O | O→O |
| T3-1 | Pen moves from the right to the top left | 0 / – | 0 / 10 | P→P | P→O |
| T3-2 | Rope moves from above the head to below the body | – / – | – / – | O→P | O→P |
| T3-3 | Left red line extends to the lower edge | – / – | – / – | P→O | P→O |
| T3-4 | Pen returns from lower left to upper left of the box | – / – | – / 40 | O→P | O→O |
| T3-5 | Top line joins the vertical line to make a corner | – / – | – / – | P→O | P→O |

Time and Object refer to the two summary prompts. Each arrow goes from the result for paragraphs to the result for lists. C denotes complete, P partial, O omitted and X conflict. Gaps in the original numbering reflect the exclusion of text-dependent events.

For example, T3-1 has a starting location at frame 0 in the paragraph. Itemization adds the destination at frame 10. Both chronological reports cover the change only partially. With the object prompt, the rating falls from partial to omitted.

T1, T2 and T3 identify the two-room scene, the battle and the number puzzle. Frame numbers are local to each clip. Partial descriptions are shown separately because they do not establish that the entire change was reported correctly.

## Appendix B. Did the same card stay highlighted?

Two details lost in the fourth ad involved moving cards. We examined identity matching separately on this ad. No matching result was supplied to the model in Section 6.

![Icon positions and highlights in frames 150, 160 and 170](positions.png)

Figure 4. Schematic drawn from annotated icon centers. Each row is a frame. The horizontal axis gives pixel positions. Lines track interior patterns. Gold rings mark highlights. Letters are for the reader.

Card B moves from the right at frame 150 to the center at 160 and lights up. By 170, B is on the left and its gold border is gone. Card C is now lit. Nearest-position matching would turn this switch into a persistent highlight.

Deep SORT uses appearance to reduce identity switches in tracking. [5](https://arxiv.org/abs/1703.07402) Here, the border is the attribute being checked. We match interior patterns first and only then compare the borders.

**Table B1. Matches given icon locations. Appearance rules use a threshold of 0.10.**

| Matching rule | Identity | Changed border | All correct |
| --- | --- | --- | --- |
| Position alone | 28 / 36 | 8 / 12 | 11 / 14 |
| Fixed crop with position tie-break | 34 / 36 | 12 / 12 | 12 / 14 |
| Local shifts, appearance only | 32 / 36 | 10 / 12 | 12 / 14 |
| Local shifts with position tie-break | 36 / 36 | 12 / 12 | 14 / 14 |

The 36 source decisions across 14 pairs include correct findings of no match. The third column restricts the count to 12 icons whose borders changed. Both methods with a position tie-break recovered all 12.

Both additional correct links under local shifts involved the same unchanged icon F at frame 570. After inspecting the errors, we relaxed the fixed threshold from 0.10 to 0.14. This simpler rule also recovered 36/36.

## Appendix C. Checking icon identity

We used known icon centers and radii. A square with half-width equal to 0.75 times the radius was resized to 32 × 32 pixels. The crop excludes the highlighted border. For each overlap we averaged absolute differences across pixels and color channels, dividing by 255. We tested up to 49 shifts within three cells per axis and skipped overlaps below 256 pixels.

For the third icon in frames 570 and 600, the fixed distance was 0.10459. Shifting reduced it to 0.05432, below the 0.10 cutoff. Raising the fixed cutoff to 0.14 after seeing the error also admits the pair.

Each icon can be used once. Maximize the number paired, then find the smallest total appearance difference at that count. Allow an extra 0.02 per pair above this minimum and choose the eligible assignment with the shortest total center displacement.

**Table C1. Two assignments in slot order using the published distance matrix**

| Frames 450 to 480 | Three differences | Sum | Travel (px) |
| --- | --- | --- | --- |
| Swap first two | 0.04612 + 0.04837 + 0.05683 | 0.15132 | 509.56 |
| Keep slot order | 0.04530 + 0.05515 + 0.05683 | 0.15728 | 264.90 |

The three pairs allow 0.06 above the minimum. Both rows qualify. The shorter displacement selects the second row. Identity labels are consulted only afterwards. This separate test uses known locations and supplied no evidence to the featured case.

For the single row we used every fifth frame from 145 through 175, adjacent pairs and three longer pairs (150–160, 150–170, 160–170). For the grid we compared neighbors and endpoints of 420, 450, 480, 570 and 600, excluding a lower-left slot at risk of occlusion. Table B1 excludes the two supplementary pairs.

## Appendix D. Request settings and reproduction

### D.1  From images to text

The local frame study used Q4_K_M quantization, temperature zero and seed 1512. Both prompts requested about 100 Chinese characters. Summaries requested at most 300 characters, with frame numbers, subject and states on each line and no causal inferences. Request order was shuffled within each stage.

The three openings required 36 image calls and 12 reports. One path uses a single observation format and one writing prompt. Six image calls and one summary per clip give 21 calls across three clips. The two writing prompts share the notes, so the rows of Table 3 cannot be added.

Visual scoring covers object positions, actions and states. The original notes could contain visible text. We excluded the three changes that required reading words or numbers. The fourth ad used full frames and crops as visual inputs. We report the reuse test separately.

### D.2  Accounting for calls and their outputs

For the fourth ad, both paths start with the same observation. Each appends its own checks and produces one report. The nine reversed calls test question order only. The separate calls requested candidate scores, but those scores were incomplete. All 16 labels passed on from this arm matched the direct answers.

Reuse compares the runtime and the complete request bytes. Only successful answers and scores qualify. The released pair records contain counts, replies and choices. They do not reconstruct private requests or independently establish correctness.

### D.3  Replaying the examples

Start with T1 frames 30 and 50 in the replay. Compare the two replies, the text passed to the writer and the rating for T1-3. Run `python trace_workflow.py` from the repository root to check the worked examples. It reads archived distances and recomputes assignments. It does not run the models or remeasure latency.

The release includes five silent excerpts, 49 archived frames and nine crops. The separate main case includes the full ad and per-call records. Use python case/audit.py to check its tables.

[Replay](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/PROCESS.md)　[Equations](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/FORMULAS.md)　[Trace script](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/trace_workflow.py)

---

[Data and code](DATA.md) · [LaTeX](equations/equations.tex) · [Study materials](PROCESS.md) · [Checksums](SHA256SUMS) · [Citation](CITATION.cff) · [Hugging Face dataset](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding)

The DOI identifies the supporting dataset. The source media remain the property of their respective rights holders.
