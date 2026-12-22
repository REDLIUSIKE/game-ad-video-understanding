# Optimizing Multimodal Large Language Model Inference for Game Advertising Video Understanding

**Can a model use fewer API calls and still describe what changes in a game ad?**

Heng Liu, Chengdu, China

*Research manuscript, version 20, December 2026. Not peer reviewed.*

[English PDF](paper-en.pdf) · [Chinese PDF](paper-zh.pdf) · [Chinese text](paper-zh.md) · [Equations](FORMULAS.md) · [Study materials](PROCESS.md)

## Abstract

A model can recognize the objects in each frame of a fast-moving game ad and still miss which object moved or where it went. We keep the model fixed and change how the application asks questions through the API and uses the answers.

We show the model one sampled image at a time. It lists the objects it sees, their positions and their states. The application orders the notes by time. The model links observations of the same object to describe what changed. Comparing the images, notes and report shows whether a detail was missed during observation or lost during writing.

For local checks, we sent each crop once with all its questions in their original order. Compared with separate requests, this raised agreement with the reference from 50% to 68.75%, reduced token use by 32.4% and cut cumulative request time by 25.5%. Reviewing the report fact by fact also caught an omission the local score could not reveal, namely which card lit up after the row moved.

In a separate test, we reused answers when the image, question and settings were identical. Every final choice matched the recomputed result. Calls and token use each fell by 15.0%, and cumulative local processing time fell by 13.4%.

**Keywords**  game ad video understanding, automated analysis of user acquisition creatives, multimodal large language models, inference optimization, API calls, factual verification

## 1  Introduction

A row of cards slides left in a game ad. A model might correctly report one highlighted card in each of two successive views. A summary saying that the same card stayed lit would give an editor the wrong sequence. The gold border may have switched to another card.

Ads intended to attract new players can cut between actors, battles and rewards in seconds. An object can appear without warning or change shape between shots. Familiar assumptions about continuity can fill a gap with an event the ad never shows.

An application calling a model through a programming interface (API) controls what goes into each request, which observations reach the next call and when an answer is reused. With model parameters fixed, we ask which of these decisions preserve verifiable facts in the final description.

## 2  Related work and research questions

### 2.1  What is preserved across calls?

VideoAds evaluates visual finding, summarization and reasoning on fast-paced advertisements. [1](https://openaccess.thecvf.com/content/ICCV2025/papers/Zhang_VideoAds_for_Fast-Paced_Video_Understanding_ICCV_2025_paper.pdf) NOAH examines hallucinations and omissions when a video departs from familiar narrative patterns. [2](https://arxiv.org/abs/2511.06475) We therefore score a local answer and a completed description separately.

OACap uses gaps in a draft video description to request further observations. [3](https://arxiv.org/abs/2610.29327) Our first comparison holds the sampled frames fixed. The model writing the summary receives only the earlier notes. This restriction lets us identify changes for which both states were documented but the relation between them was lost in writing.

### 2.2  What can be saved?

Cheng and colleagues put several examples into one prompt to reduce inference costs. [4](https://arxiv.org/abs/2301.08721) We ask multiple questions about one image and follow the resulting evidence into a report. A second approach reuses the answer to a request that recurs unchanged. These interventions have different implications for what the model sees.

### 2.3  Three comparisons

We ask whether itemized notes help describe a change, whether grouping questions preserves previously correct facts and whether exact repeats can be skipped without changing decisions. Within each comparison we use the same model and inputs for the two conditions, apart from the intervention. The comparisons use different tasks, so they do not rank models.

## 3  Workflow from sampled frames to the report

Which objects appear, which observations refer to the same object, and which changes survive in the report?

The application samples frames from the video and keeps their original frame numbers and times. The vision model identifies objects and records their locations and visible states. A local check can revisit a selected property at a specific time. The writer uses frame and object information to describe what changed and when. We tested individual choices within this workflow.

| Test | Data flow within the test | What we checked |
| --- | --- | --- |
| Notes | 6 frames per clip → 6 notes → text-only report | 14 changes in three clips |
| Checks | 17 full frames → 9 crops → notes plus checks → report | 16 answers and 10 facts |
| Reuse | Image pair → two cache lookups → new pair decision | 30 decisions and costs |
| Icons | Known slots → pattern costs → assignment → borders | 36 source icons |

Each row is a separate comparison. Follow the arrows within one row. Icon matching uses the fourth ad in a separate test.

**Frame notes (§3.1)**  Describe one image per call, then summarize the ordered notes.

<p align="center">
  <img src="equations/eq-01.png" width="600" alt="Equation 1. Observe each frame independently and write the report from the ordered records.">
</p>

**Grouped checks (§3.2)**  Send one crop with several questions. Unpack answers in order.

<p align="center">
  <img src="equations/eq-02.png" width="600" alt="Equation 2. Send one image and its attribute questions in one request per group.">
</p>

**Reuse (§3.3)**  Check the complete request before calling the model. Retrieve an exact hit.

<p align="center">
  <img src="equations/eq-03.png" width="600" alt="Equation 3. Issue a request only when its full key has no prior result.">
</p>

**Retention (§4.1)**  Compare the sets of complete facts after both reports have been scored.

<p align="center">
  <img src="equations/eq-04.png" width="600" alt="Equation 4. The nonempty set of complete baseline facts must be a subset of the new set.">
</p>

**Pattern cost (App. C)**  Compare shifted interiors and discard implausible matches.

<p align="center">
  <img src="equations/eq-05.png" width="600" alt="Equation 5. Take the smallest normalized difference over allowed shifts of the icon interior.">
</p>

**Assignment (App. C)**  Maximize matches, then use movement to resolve near ties in appearance.

<p align="center">
  <img src="equations/eq-06.png" width="600" alt="Equation 6. Minimize total displacement among maximum matchings within 0.02 per match of the lowest appearance cost.">
</p>

Equations (1)–(3) control API requests. Equation (4) is a retrospective check. Equations (5) and (6) ran separately. Their outputs never entered the writing prompt.

### 3.1  From individual objects to a change in the report

**Sampling.** We kept the source frame index and time. T1, T2 and T3 each supplied frames 0, 10, 20, 30, 40 and 50. A ten-frame gap spans about 0.33 s in T1 at 30 fps and 0.40 s in T3 at 25 fps. An intervening action could be missed.

| T1, frame 30 | T1, frame 50 | T3, frame 0 | T3, frame 10 |
| --- | --- | --- | --- |
| ![Person lying down](examples/frames/T1-030.jpg) | ![Person sitting up](examples/frames/T1-050.jpg) | ![Pen on the right](examples/frames/T3-000.jpg) | ![Pen held at upper left](examples/frames/T3-010.jpg) |
| Person lying down | Person sitting up | Pen on the right | Pen held at upper left |

Figure 1. Two model inputs from each of two ads, with short descriptions of the visible states. Frame numbers restart at zero for each ad.

**Independent observations.** In (1), M includes the call with fixed weights θ and its output handling. Each observation takes an image Iₜ and a prompt p. One prompt asks for a paragraph about the image. The other requests one row per object with its name, position and visible state. The model chooses the objects afresh. It never receives a roster from a previous image.

**Handoff.** The program trims whitespace around each paragraph. For a list it drops the last row if generation hit the limit, then keeps lines with exactly two separators. These records zₜ enter the next call in frame order S. Prompt s asks for a chronological account or for matching objects before writing. Both produce report y from the six texts alone, citing the object, states and frames. Silence in a note does not establish disappearance.

| List excerpt | Field 1 | Location | State translated from Chinese |
| --- | --- | --- | --- |
| T1, frame 30 | vf-30 | Left | A person lying on the bed |
| T1, frame 50 | vf-50 | Upper left by the bed | A man sitting on the bed |

The model put frame IDs in the name field. Both rows passed the format check. Linking the person still required the descriptions.

**Tracing an omission.** At T1 frame 50, the paragraph said “curled up” while the list said “sitting on the bed.” Only the latter supported a change from frame 30. In T3 both locations of the pen reached the writer, but the destination disappeared from the chronological report. The two failures call for inspecting different inputs.

### 3.2  Which questions can share an image?

The first window of the fourth ad (T4a) followed a different path. One call received 17 full frames and returned 36 observations. We specified a shared region for two checks, weapon state and a blue-white effect. The program extracted nine views of that region at 20-frame intervals from frame 0 to 160. The crop spans 78% to 98% of the image height.

**Build a request.** Equation (2) groups checks g by source, frame, crop coordinates, image content, model service and checking policy. G contains all nonempty groups. In each group, the program sends image I once with one question q per attribute in list A. It checks the count and allowed codes in response r, then assigns each code to its question in the order asked.

**Return the evidence.** At frame 40, weapon then effect yielded S then N. S supports the weapon statement. N rejects the effect statement without supplying an alternative. E denotes absence and X an unclear view. Each answer applies only to that frame and crop. Frame 0 is the reference. The writer gets the original observations plus 16 time-indexed checks from the other eight frames.

Separate questions need 18 calls. Nine groups need nine. Charge each path once for observation and once for writing, giving 20 and 11 calls.

| Frame 40 | Crop submissions | Weapon | Effect | Input + output tokens |
| --- | --- | --- | --- | --- |
| Separate | 2 | N | N | 548 + 636 = 1,184 |
| Grouped | 1 | S | N | 1,444 |

Only the weapon answer changed. One image submission was saved, but output rose from 213 to 899 tokens.

### 3.3  When can an earlier answer be retrieved?

In a separate test, (3) runs before each single-image request. The key κ combines the runtime and the complete request, including image, question, choice order and decoding settings. The batch starts with an empty store K. A miss sets cᵢ to 1. A successful call stores its answer and scores. A hit sets cᵢ to 0 and retrieves both. The store expires with the batch.

For pair T1-10-0, the first lookup hit and the second required inference. The program recomputed the pair from the two single-image results. The choice stayed AA while recorded tokens fell from 866 to 433. A reusable single-image answer never substitutes for a new pair decision.

For consecutive pairs, the middle image can recur with exactly the same question. A question about a change relative to a neighbor also depends on that neighbor. A match on the middle image alone would be unsafe. Grouping changes the context. Reuse leaves the context intact.

## 4  Experimental design

### 4.1  Testing whether the original facts survived

For each reference event, we rated the report with its condition hidden and then traced the evidence in the notes. For a person sitting up, the report must identify the same person and convey lying down before sitting. A contradiction scores as conflict, a correct subject and transition as complete, related detail alone as partial, and no mention as omitted. Each item gets one rating.

Equation (4) is a post hoc criterion applied after scoring. F₀ and F₁ collect the IDs of complete facts under the baseline and the alternative. An empty F₀ leaves nothing to test. Otherwise every ID in F₀ must remain complete in F₁. One lost fact fails the test even if the new report gains another.

In the fourth ad, separate calls yielded items 1, 3, 4, 5, 8, 9 and 10 in full. The grouped report contained 1, 2, 3, 4, 5 and 8 in full. Losing 9 and 10 fails (4). Even a pass would leave new errors to be checked separately.

### 4.2  Conditions held in common

**Observation format.** We sampled one vertical ad per category from three library categories, using a predetermined order and excluding near-duplicates of earlier examples. The openings show a two-room scene, a battle and a number puzzle on paper. A local API served Qwen3-VL-2B-Instruct. It received frames 0, 10, 20, 30, 40 and 50 from each clip, one at a time.

The model described each frame twice, once in a paragraph and once as a list of objects and their states. For each set of notes the model wrote a chronological summary and a second summary that first aligned possible instances of the same object. This yields four descriptions per clip. We hold the summary prompt fixed when comparing formats and the notes fixed when comparing summary prompts.

**Grouping.** On a fourth ad, DeepSeek Flash ran through an enterprise API. Two paths used a shared initial observation, identical regions and questions, then produced one report each. **Reuse.** A separate local Qwen test compared fresh calls against reuse in the same task order.

### 4.3  Scope and cost

We excluded 3 of the 17 candidate events because they required reading words or numbers. The clips contributed four, five and five visual changes. Reports were rated with condition labels hidden before tracing cues in the notes. The same AI assisted with references and ratings. There was no independent human review. Text could still appear in the original notes.

We record calls, input plus output tokens and summed request durations per path. Concurrent requests can overlap. Summed duration does not measure time elapsed for a user. We make no cross-model speed or accuracy comparison.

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

Five of the seven facts originally covered in full stayed complete. Two became partial. The grouped report gained one detail, a blue-white crystal above and to the left of the character in the opening frame. It failed the preservation test in Equation (4).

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

A call count conceals several choices. More detailed observations can increase reading costs later. Grouping avoids repeated input while changing the context of each question. Identical requests can be reused under fixed conditions, but a stored answer also preserves any original error.

For an editor, the key diagnostic is where a fact disappeared. The paragraph missed the change in posture of the person in bed. Both positions of the pen were on record, but their relation was missing in the report. Understanding a highlight requires tracing the same card as it moves. Appendix B illustrates this last case.

### 8.1  Limits of the evidence

Three openings and one development ad cover few scenes. Brief actions may fall between frames. Independent human ratings are missing. Format, length limits and question order can all influence the results. Different tasks and reference sets preclude a pooled accuracy estimate.

We did not compare one call over all sampled images with a complete staged workflow on matched clips. The evidence cannot establish superiority over a single call or tell us how the approach compares with fine-tuning.

## 9  Conclusion

Changing a request can recover missing evidence and also lose previously complete facts. Only exact reuse reduced calls while preserving every tested choice. Where the input changes, the first criterion for adoption is which facts survive in the final account.

**Data and responsibility.** Public scripts reproduce counts from saved records. Excerpts and archived frames are public. Full ads and enterprise infrastructure are excluded. The author used generative AI for annotation, scoring, code, analysis and bilingual writing and takes responsibility for the text. The DOI identifies the dataset.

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

Figure 2. Schematic drawn from annotated icon centers. Each row is a frame. The horizontal axis gives pixel positions. Lines track interior patterns. Gold rings mark highlights. Letters are for the reader.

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

## Appendix C. How the icon assignments are computed

### C.1  Which candidates survive equation (5)?

Given an icon center and radius, sample a square with half-width 0.75 times the radius as a 32 × 32 RGB patch P. The border is an attribute to inspect later. The cost uses the interior. The test starts from supplied locations and does not detect icons in a full image.

For each shift u, sum absolute differences over three channels at grid points Ωᵤ visible in both patches. Divide by the number of points and by 3 × 255, the maximum difference per point. Equation (5) takes the minimum. Uₕ permits shifts of at most h cells along each axis. The fixed window uses h = 0. Local alignment uses h = 3, testing 49 shifts and rejecting overlaps below 256 points.

Between frames 570 and 600, slot 3 to slot 3 costs 0.10459 without alignment and 0.05432 with it. Only the latter passes 0.10. At the later threshold of 0.14 both pass.

### C.2  How equation (6) resolves a near tie

A slot can occur in at most one pair. Let k be the largest feasible number of pairs and Aₖ all assignments of that size. Here M denotes an assignment. C(M) sums its appearance costs. Keep assignments at most 0.02k above the minimum C∗, then minimize the total Euclidean displacement of centers x.

**Table C1. Two assignments in slot order using the published distance matrix**

| Frames 450 → 480 | Three appearance costs | Sum | Travel (px) |
| --- | --- | --- | --- |
| Swap first two | 0.04612 + 0.04837 + 0.05683 | 0.15132 | 509.56 |
| Keep slot order | 0.04530 + 0.05515 + 0.05683 | 0.15728 | 264.90 |

With k = 3, the cost limit is 0.15132 + 0.06 = 0.21132. Both pass. Appearance alone swaps the first two icons. Equation (6) selects the second row because it entails less movement. Only then do we consult the labels. D and E retained their identity. This result never entered the report in Section 6.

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

The release includes five silent excerpts, 49 archived frames and nine crops. Full ads, the enterprise environment and raw service logs are excluded.

[Replay](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/PROCESS.md)　[Equations](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/FORMULAS.md)　[Trace script](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/trace_workflow.py)

---

[Data and reproduction guide](DATA.md) · [LaTeX source](equations/equations.tex) · [Paired results](overview.csv) · [Request costs](inference_costs.csv) · [Checksums](SHA256SUMS) · [Citation](CITATION.cff) · [Hugging Face dataset](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding)

The dataset DOI identifies the supporting data. The source media remain the property of their respective rights holders.
