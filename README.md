# Optimizing Multimodal Large Language Model Inference for Game Advertising Video Understanding

**Can a model tell who took which object and what happened next?**

Heng Liu, Chengdu, China

*Research manuscript, version 21, December 2026. Not peer reviewed.*

[English PDF](paper-en.pdf) · [Chinese PDF](paper-zh.pdf) · [Chinese text](paper-zh.md) · [Worked equations](FORMULAS.md) · [Study materials](PROCESS.md)

## Abstract

Two customers step up to a counter in a game ad. One leaves with a fishing rod and the other with a bottle fitted with a funnel. A model can name both objects yet fail to say who took which one. We study how an application can preserve those changes when it calls a fixed multimodal model.

The application sends time-ordered batches of images. The model finds the people and objects in each image and records changes in position, possession and appearance. On the featured ad, ordinary batch notes covered 79.1% of target events in full. Structured checks covered 76.7%. An exploratory revision that recorded the initial state and subsequent changes covered 90.7%.

The revision used 50.7% fewer tokens and 53.2% less active request time than structured checking. It still used 36.1% more tokens than ordinary batching and missed a previously reported action at the hopper. These results describe a selected case. They do not establish a general improvement.

**Keywords**  game ad video understanding, automated analysis of user acquisition creatives, multimodal large language models, inference optimization, API calls, factual verification

[Watch the ad](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/case/source.mp4) · [Event-by-event comparison](case/method.md) · [Call records](case/calls.csv)

<p align="center"><img src="case/f0020.jpg" width="150" alt="0.67 s" /> <img src="case/f0060.jpg" width="150" alt="2.00 s" /> <img src="case/f0120.jpg" width="150" alt="4.00 s" /> <img src="case/f0150.jpg" width="150" alt="5.00 s" /></p>

Figure 1. The black vest, the gold rod, the red shirt and the funnel. Frames at 0.67, 2.00, 4.00 and 5.00 seconds show two customers at the same counter.

## 1  Introduction

A production team breaking down an ad needs to know who picked up an object, who received it and whether it reappeared after a cut. An inventory alone leaves the editor to reconstruct the scene. One mistaken handoff can shift the rest of the story to the wrong character.

Game ads mix realistic acting, abrupt shifts in style and impossible transformations. An object can materialize in midair. A vehicle can grow animal limbs while moving across the sea. Familiar expectations can help identify an object and still encourage a model to supply a transition the image never showed. A change near the bottom of the frame can be the central event.

We hold the model fixed and change how the application calls it. We ask which images reach the model, how it records changes, and which facts survive the final writing step. Correctly reported events take priority over speed and token use. We trace each event separately because a higher total can hide a new omission.

## 2  Related work

VideoAds evaluates visual finding, summarization and reasoning on fast-paced advertisements. [1](https://openaccess.thecvf.com/content/ICCV2025/papers/Zhang_VideoAds_for_Fast-Paced_Video_Understanding_ICCV_2025_paper.pdf) NOAH examines hallucinations and omissions when a video departs from familiar narrative patterns. [2](https://arxiv.org/abs/2511.06475) We therefore score a local answer and a completed description separately.

OACap uses gaps in a draft video description to request further observations. [3](https://arxiv.org/abs/2610.29327) Our first comparison holds the sampled frames fixed. The model writing the summary receives only the earlier notes. This restriction lets us identify changes for which both states were documented but the relation between them was lost in writing.

Cheng and colleagues put several examples into one prompt to reduce inference costs. [4](https://arxiv.org/abs/2301.08721) We ask multiple questions about one image and follow the resulting evidence into a report. A second approach reuses the answer to a request that recurs unchanged. These interventions have different implications for what the model sees.

We compare three ways to handle a complete ad. Separate experiments on other clips examine itemized observations, questions grouped by image and exact reuse. We compare outcomes within each task.

## 3  Three rules that change the work done at inference

One rule selects pictures, one tells the observer what to record, and one can skip a call. The scheduler and cache run in code. The observer follows a language instruction. Each rule has a different test.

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

### 3.4  How the enterprise workflow handles the pictures

An attached video and a short request normally trigger the enterprise material workflow. The steps below follow the implementation. Our structured condition exercised its visual stages and then used the same writing instruction as the other fixed-grid conditions.

### First, keep the original clock

The program keeps the original frame number and time bounds of each display interval. Identical successive pictures can share stored bytes while retaining separate times. Equation (1) then selects the inputs. The model can miss an event that begins and ends between two samples.

### Observe in parallel before linking across batches

Each batch starts without a roster. The model discovers people, objects, scenery and simultaneous changes. It assigns local identifiers and records first and last samples, visible states, uncertainty and witness images. The model sees the rest of its batch. Inspecting each picture does not make the judgments statistically independent.

Independent batches can run together. The worker count is bounded by available batches, configuration and the account limit, with a ceiling of 29. We used at most three concurrent requests. Overlap can reduce waiting while leaving token use unchanged.

### Handle missing evidence, occlusion and identity separately

The validator checks coverage and image references. Missing samples trigger targeted recovery. Oversized requests can be split. A visible picture with an obscured hand needs a different response. Keep the visible states on both sides and leave the motion unresolved. A valid reference alone cannot prove a claim.

Local identifiers stop at batch boundaries. The program groups candidates with common alternatives and can request neighboring images. Linking a subject preserves its distinct states. A writer receives time-ordered evidence. Comparing its report with the original then reveals omissions and mistaken handoffs.

Resuming a completed batch, sharing stored picture bytes and reusing a whole answer under Equation (3) eliminate different kinds of work.

## 4  Two customers at one counter

Figure 1 shows a stable counter and a change of customer. The man in the black vest leaves with a rod. The man in red takes a bottle to a second location. A list containing a hammer, rod, bottle and fish would miss the handoffs.

### 4.1  Three ways to request the breakdown

We deliberately selected an ad that had exposed recognition errors in development. Its 2,195 display frames span 73.17 seconds at 30 fps. Each vertical image was resized from 720 × 1,280 to 432 × 768. All runs used DeepSeek Flash in an isolated enterprise Harness with no access to prior analyses, retrieval or the evaluation list.

**A. Autonomous inspection.** We disabled automatic workflow routing and exposed a read-only video viewer built for the experiment. The user asked only for a breakdown. The model chose an initial two-second interval and then revisited sections. Context retained the latest 50 pictures. A saw 114 distinct pictures and sent 564 picture occurrences across calls.

**B. Fixed sampling.** The prompt requested every tenth frame. The runner enforced batches of 29 or fewer, from frame 0 through 2,190. The model described each batch freely, then wrote a chronology from the eight sets of notes.

**C. Structured checks.** The same 220 initial pictures went through the enterprise observation and boundary nodes. Seven joins triggered eight review calls with 78 additional picture occurrences. The program merged the events before handing them to the same writer as B.

<p align="center"><img src="case/f0470.jpg" width="150" alt="15.67 s" /> <img src="case/f0500.jpg" width="150" alt="16.67 s" /> <img src="case/f0600.jpg" width="150" alt="20.00 s" /> <img src="case/f0850.jpg" width="150" alt="28.33 s" /></p>

The second customer at 15.67, 16.67, 20.00 and 28.33 seconds. A bottle and a strip are held over the hopper. The striped fish appears above it, travels with the rider and reaches the scale.

Two preliminary MP4 uploads were rejected without an answer. A first attempt exhausted its viewing budget and returned another tool request. The scored restart explicitly signaled tool closure and requested the report. Pilot costs are logged separately.

[Original video](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/case/source.mp4) · [All 43 judgments](case/method.md) · [Raw A](case/A.txt) · [B](case/B.txt) · [C](case/C.txt) · [Follow-up C2](case/C2.txt)

### 4.2  Which events survived in the report?

A list of 43 visible events was frozen from sampled pictures before reading the final reports. Complete requires the target subject and transition. Partial covers a fragment. Contradictions and omissions are separate. Times locate the event. We inspect time offsets and other claims separately. The same AI assistant prepared the references and rated the visible conditions without independent human review.

**Table M1. Event coverage in the reports. C2 was added after viewing the main results.**

| Path | Full | Partial | Conflict | Absent | Full share |
| --- | --- | --- | --- | --- | --- |
| A | 1 | 22 | 0 | 20 | 2.3% |
| B | 34 | 9 | 0 | 0 | 79.1% |
| C | 33 | 9 | 1 | 0 | 76.7% |
| C2 | 39 | 4 | 0 | 0 | 90.7% |

A speculated about a download prompt where a pod actually dives. Its open brief also elicited marketing analysis. The A to B comparison changes the brief, evidence, context and report length. The 2.3% is coverage of specific targets in one answer. It cannot estimate the model’s recognition accuracy.

**Table M2. Model use in the same runs. Both time columns are in seconds.**

| Path | Calls | Images | Tokens | Sum | Active |
| --- | --- | --- | --- | --- | --- |
| A | 13 | 564 | 285,889 | 89.55 | 89.55 |
| B | 10 | 220 | 164,128 | 261.50 | 123.83 |
| C | 18 | 298 | 453,487 | 1,078.32 | 467.13 |
| C2 | 10 | 220 | 223,365 | 487.69 | 218.84 |

Tokens come from service receipts. Summed time adds call durations. Active time counts overlapping intervals only once. Both exclude offline preparation and manual pauses. Neither measures upload-to-delivery latency. The unsuccessful A pilot used another 238,602 tokens.

B used 42.6% fewer tokens than A but occupied the model for longer. C gained four events over B and lost five. The pictures seen again at boundaries carried different questions, so Equation (3) could skip none of them.

The archive includes per-call frame indices, tokens, times and event decisions. Run python case/audit.py to recompute the tables.

### 4.3  Where extra review helped and where it failed

<p align="center"><img src="case/f0860.jpg" width="150" alt="28.67 s" /> <img src="case/f0880.jpg" width="150" alt="29.33 s" /> <img src="case/f0920.jpg" width="150" alt="30.67 s" /> <img src="case/f1060.jpg" width="150" alt="35.33 s" /></p>

Figure 2. At 28.67, 29.33, 30.67 and 35.33 seconds, a fish glows, remains on the scale and later travels with the rider. The crab hangs in front of a different customer as the rider brings his hands together.

**Two pairs of hands.** B puts a crab in the rider’s hands. At 30.67 seconds his palms are together above it. C avoids that claim but describes a pile of fish on the scale. The follow-up again assigns the crab to the rider. A target-coverage count misses errors in additional claims.

<p align="center"><img src="case/f1800.jpg" width="150" alt="60.00 s" /> <img src="case/f1950.jpg" width="150" alt="65.00 s" /> <img src="case/f2010.jpg" width="150" alt="67.00 s" /> <img src="case/f2190.jpg" width="150" alt="73.00 s" /></p>

Figure 3. At 60.00, 65.00, 67.00 and 73.00 seconds the base changes from tentacles to a mechanical shark, a turtle and a submerged pod.

**Under the building.** B suggested a turtle when a toothed mechanical bow was still present. C distinguished the shark from the later turtle, gaining two events. At the opening, however, glare obscured contact. C left out the downward strike and the first customer’s departure with the rod.

### 4.4  Exploratory follow-up with change-only notes

C2 changed B’s note-taking instruction using Equation (2) with the same initial images and writer, without C’s separate boundary calls. It retained 33 of B’s events, gained six and lost the feed into the hopper, item 14. It used 53.2% less active time and 50.7% fewer tokens than C but 76.7% more active time than B. This difference cannot be credited to Equation (2) alone.

### 4.5  Looking across the entire clip

**Table M3. Complete events by sequence. Each target belongs to one sequence.**

| Sequence | Targets | A | B | C | C2 |
| --- | --- | --- | --- | --- | --- |
| Pier and bottle | 10 | 0 | 8 | 4 | 9 |
| Hopper | 6 | 1 | 6 | 6 | 5 |
| Scale and fish | 9 | 0 | 7 | 8 | 8 |
| Vehicle and rooms | 10 | 0 | 7 | 7 | 9 |
| Moving base and dive | 8 | 0 | 6 | 8 | 8 |

The opening tests handoffs and the ending tests transformations. C and C2 covered every target in the final sequence. At the hopper, B describes the rider feeding two items into the opening. C2 places them over it, then reports empty hands. We marked this partial because the target asks for the intervening action. A rubric restricted to visible endpoints would make these descriptions more alike.

The first blue flash is already visible at 1.00 s. C2 places it at 1.33 s. The coverage table accepts the sequence. An editor seeking a cut point would still need to inspect the frame.

### 4.6  Separate tests on other ads

**Observation format.** We sampled one vertical ad per category from three library categories, using a predetermined order and excluding near-duplicates of earlier examples. The openings show a two-room scene, a battle and a number puzzle on paper. A local API served Qwen3-VL-2B-Instruct. It received frames 0, 10, 20, 30, 40 and 50 from each clip, one at a time.

The model described each frame twice, once in a paragraph and once as a list of objects and their states. For each set of notes the model wrote a chronological summary and a second summary that first aligned possible instances of the same object. This yields four descriptions per clip. We hold the summary prompt fixed when comparing formats and the notes fixed when comparing summary prompts.

**Grouping.** On a fourth ad, DeepSeek Flash ran through an enterprise API. Two paths used a shared initial observation, identical regions and questions, then produced one report each. **Reuse.** A separate local Qwen test compared fresh calls against reuse in the same task order.

We excluded 3 of the 17 candidate events because they required reading words or numbers. The clips contributed four, five and five visual changes. Reports were rated with condition labels hidden before tracing cues in the notes. The same AI assisted with references and ratings. There was no independent human review. Text could still appear in the original notes.

We record calls, input plus output tokens and summed request durations per path. Concurrent requests can overlap. Summed duration does not measure time elapsed for a user. We make no cross-model speed or accuracy comparison.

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

**Accuracy.** At the scale, two customers overlap and the report assigns a crab to the wrong one. At the counter, glare hides the hammer and a report drops the action. A useful description tracks each holder and distinguishes obscured contact from visible changes.

**Speed.** Batching limits context and lets independent requests overlap. Extra checks and longer reports can outweigh these savings. A single run cannot predict production latency.

**Cost.** Similar images can straddle a transfer. Reuse requires an identical request. Grouping different questions alters context and can lead to omissions, as Section 6 shows.

### 8.1  Limits

This selected clip contains overlapping events. The exploratory rerun used knowledge of earlier errors. Longer answers can cover more events and add unscored mistakes. A stronger test would fix report length and time budget, use unseen ads and blind independent reviewers to the conditions.

## 9  Conclusion

Change-only notes covered the most events. Ordinary batches used the fewest tokens. No other path kept all of B’s complete events and also saved time and tokens. Editors need a link from each claim back to the corresponding pictures.

**Availability and responsibility.** The featured video, selected frames, answers and metering are public. Other ads are represented by authorized excerpts and records. The enterprise runtime remains private. The author used AI in annotation, scoring, analysis, programming and bilingual writing and is responsible for this work. The DOI identifies the dataset.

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
