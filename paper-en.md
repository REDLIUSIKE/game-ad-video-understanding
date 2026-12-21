# Optimizing Multimodal Large Language Model Inference for Game Advertising Video Understanding

**Can fewer API calls preserve the facts in a game ad?**

Heng Liu, Independent Researcher, Chengdu, China

## Abstract

Game ads mix live action, fictional events and game interfaces. A model may identify the objects yet confuse their states across frames. We examine three ways of organizing API calls to a multimodal model without fine-tuning it.

Across 18 sampled frames from three ad openings, itemized notes captured both states of 2 of 14 changes, compared with none for free captions. Only one was described in full. On a fourth ad, grouping questions about the same image reduced total calls from 20 to 11 and tokens by 8.5%. Agreement on individual checks rose from 8 to 11 of 16, while full coverage in the final text fell from 7 to 6 of 10 facts. In a separate test of 30 paired decisions, reusing identical requests avoided nine calls and preserved every choice.

We evaluate inference changes by tracing which facts survive into the final text before comparing cost. A cheaper verification step alone did not establish that the final description was better.

**Keywords**  game ad video understanding, automated analysis of user acquisition creatives, multimodal large language models, inference optimization, API calls, factual verification

## 1  Introduction

A row of cards slides left in a game ad. A model might correctly report one highlighted card in each of two successive views. A summary saying that the same card stayed lit would give an editor the wrong sequence. The gold border may have switched to another card.

Ads intended to attract new players can cut between actors, battles and rewards in seconds. An object can appear without warning or change shape between shots. Familiar assumptions about continuity can fill a gap with an event the ad never shows.

An application calling a model through a programming interface (API) controls what goes into each request, which observations reach the next call and when an answer is reused. With model parameters fixed, we ask which of these decisions preserve verifiable facts in the final description.

## 2  Related work and research questions

### 2.1  What is preserved across calls?

VideoAds evaluates visual finding, summarization and reasoning on fast-paced advertisements. [1](https://openaccess.thecvf.com/content/ICCV2025/papers/Zhang_VideoAds_for_Fast-Paced_Video_Understanding_ICCV_2025_paper.pdf) NOAH examines hallucinations and omissions when a video departs from familiar narrative patterns. [2](https://arxiv.org/abs/2511.06475) We therefore score a local answer and a completed description separately.

OACap uses gaps in a draft caption to request further observations. [3](https://arxiv.org/abs/2610.29327) Our first comparison holds the sampled frames fixed. The model writing the summary receives only the earlier notes. This restriction lets us identify changes for which both states were documented but the relation between them was lost in writing.

### 2.2  What can be saved?

Cheng and colleagues put several examples into one prompt to reduce inference costs. [4](https://arxiv.org/abs/2301.08721) We ask multiple questions about one image and follow the resulting evidence into a report. A second approach reuses the answer to a request that recurs unchanged. These interventions have different implications for what the model sees.

### 2.3  Three comparisons

We ask whether itemized notes help describe a change, whether grouping questions preserves previously correct facts and whether exact repeats can be skipped without changing decisions. Within each comparison we use the same model and inputs for the two conditions, apart from the intervention. The comparisons use different tasks, so they do not rank models.

## 3  Inference with a fixed model

Let M denote a model call with parameters θ held fixed within each comparison. We test three operations separately. They determine how notes enter a later call, how questions share an image and when to skip a repeated request.

### 3.1  From independent observations to a summary

$$
z_t=M_\theta(I_t,p),\qquad y=M_\theta([(t,z_t)]_{t\in S},s)\tag{1}
$$

S is an ordered set of sampled times. At each time t the model receives the image Iₜ and instruction p and produces notes zₜ. The same model receives time-stamped notes and instruction s to write the description y. This call has no images from which to recover missing details.

The itemized prompt specifies three fields for each entry, namely the object, its location and its state. The model chooses which objects to record in each image. No inventory from an earlier frame is provided.

### 3.2  Sharing an image across questions

$$
r_g=M_\theta(I_g,[q_{ga}]_{a\in A_g}),\qquad R_{\mathrm{group}}=|G|\tag{2}
$$

Group questions by clip, time, crop and verification conditions. G contains all nonempty groups. In group g, the model sees one image I and an ordered list of questions about attributes A. We assign each part of the reply to its question by position.

Nine images with two attributes each require 18 separate calls or nine grouped calls. The second question changes the context of the first. We therefore also examine the effect of reversing their order.

### 3.3  Skipping requests with identical inputs

$$
c_i=\mathbf{1}[\kappa(q_i)\notin K_{i-1}],\qquad K_i=K_{i-1}\cup\{\kappa(q_i)\}\tag{3}
$$

The key κ identifies the image bytes, prompt, ordered choices, generation settings and model environment. K starts empty and holds the keys of successful requests. If the condition in brackets is true, cᵢ is one. We run the call and store its reply and scores. Otherwise cᵢ is zero and we use the stored output.

For example, comparing frames 1 and 2 and then 2 and 3 can require the same question twice about frame 2 alone. Its answer can be reused. A question about a change relative to a different neighbor requires a new computation.

## 4  Experimental design

### 4.1  Fact preservation comes first

We identify the object, the earlier state, the later state and their order for each reference event. We locate support in the original notes and then score the report. Each event receives one rating. A contradiction is a conflict. A correct account of the subject, both states and their order is complete. Related but insufficient detail is partial. An unmentioned event is omitted.

We count previously complete facts that remain complete, then list gains and losses separately. An editor cannot recover a lost action from an extra detail about a prop.

$$
\varnothing\ne F_0\subseteq F_1\tag{4}
$$

Let F₀ and F₁ contain the facts fully reported under the baseline and the new policy. We require at least one complete baseline fact and preservation of every such fact. This diagnostic checks for losses. New errors require a separate check.

### 4.2  Conditions held in common

**Observation format.** We sampled one vertical ad per category from three library categories, using a predetermined order and excluding near-duplicates of earlier examples. The openings show a two-room scene, a battle and a number puzzle on paper. A local API served Qwen3-VL-2B-Instruct. It received frames 0, 10, 20, 30, 40 and 50 from each clip, one at a time.

Each frame yielded a free caption and a list. For each set of notes the model wrote a chronological summary and a second summary that first aligned possible instances of the same object. This yields four descriptions per clip. We hold the summary prompt fixed when comparing formats and the notes fixed when comparing summary prompts.

**Grouping.** On a fourth ad, DeepSeek Flash ran through an enterprise API. Two paths used a shared initial observation, identical regions and questions, then produced one report each. **Reuse.** A separate local Qwen test compared fresh calls against reuse in the same task order.

### 4.3  Scope and cost

Of 17 initial events, three depended on reading text or numbers and were excluded in analysis. The clips contributed four, five and five visual changes. Reports were rated with condition labels hidden before tracing cues in the notes. The same AI assisted with references and ratings. There was no independent human review. Text could still appear in the original notes.

We record calls, input plus output tokens and summed request durations per path. Concurrent requests can overlap. Summed duration does not measure time elapsed for a user. We make no cross-model speed or accuracy comparison.

## 5  How itemization affected the final description

**Table 1. Earlier and later states documented for the same 14 changes.**

| First pass | Neither | Before only | After only | Both | Total |
| --- | --- | --- | --- | --- | --- |
| Free captions | 10 | 2 | 2 | 0 | 14 |
| Itemization | 8 | 0 | 4 | 2 | 14 |

Free captions documented one state for each of four changes. Itemization retained all four cues and added four later states. Only two additions had a recorded starting point. For the other two we could not verify the transition from the text alone.

### 5.1  Two changes with both states recorded

**A person sits up.** At frame 30 both formats placed someone lying on the bed on the left. At frame 50 the free caption still described a person curled up on the bed. The list described a man sitting on it. Both summaries of the list captured the change in posture. Neither correctly reported the person raising their hands to cover their nose and mouth.

**A pen moves to the upper left.** The list placed the pen on the right at frame 0 and a hand holding it at the upper left at frame 10. The chronological account mentioned the pen on the right and later a hand holding it, without giving the destination. The object prompt omitted the movement altogether.

**Table 2. Paired outcomes for each summary prompt. Each column counts 14 changes.**

| After free captions | After itemization | Time prompt | Object prompt |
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
| Free captions | Time | 12,292 | 20.97 | 0 / 3 |
| Itemization | Time | 19,135 | 43.60 | 2 / 3 |
| Free captions | Object | 11,994 | 19.00 | 0 / 3 |
| Itemization | Object | 18,935 | 42.15 | 2 / 3 |

Consider the time prompt. During 18 image calls, input grew by 810 tokens. Output rose from 1,288 to 4,036 tokens, adding 2,748. The three summaries then read 2,741 more tokens and wrote 544 more. Together these four differences account for the extra 6,843 tokens.

Two itemized records reached the 384-token cap. The program dropped the last row of each before summarization. Under both prompts the reports from lists hit the 640-token limit on the two-room scene and the battle. Truncation may explain some omissions. Both puzzle reports from lists finished normally and still missed the full path of the pen.

## 6  Grouping questions on a single image

The first comparison showed that the output of one call can increase the cost of the next. We examined another option on a fourth ad, asking several questions in one call so that the same image need only be sent once.

### 6.1  Asking twice or asking two things at once

The model received 17 frames sampled every ten frames from 0 to 160 in one request and produced 36 observations. We selected the regions and two attributes to verify, the state of a held weapon and a blue-white light effect. Each request showed a single crop. The choices allowed agreement, disagreement, an absent target or an unclear view.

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

Nine fewer calls left these decisions unchanged. Some tasks involved reading text and no independent correctness labels were used. The comparison establishes agreement on these inputs. It cannot establish visual recognition accuracy on new ads.

Both grouping and reuse happened to save nine calls. Grouping changes the question context and calls for evaluation of the resulting report. Exact reuse skips an identical computation, so the first check is whether the returned value agrees with a fresh call. The two experiments used different tasks and model environments.

When an application needs independent samples from the same prompt, a stored answer would repeat one draw. Such requests should be rerun. A change in the model, image content, question or choice order also invalidates the previous result.

## 8  Discussion

A call count conceals several choices. More detailed observations can increase reading costs later. Grouping avoids repeated input while changing the context of each question. Identical requests can be reused under fixed conditions, but a stored answer also preserves any original error.

For an editor, the key diagnostic is where a fact disappeared. The free caption lacked the later posture of the person in bed. Both positions of the pen were on record, but their relation was missing in the report. Understanding a highlight requires tracing the same card as it moves. Appendix B illustrates this last case.

### 8.1  Limits of the evidence

Three openings and one development ad cover few scenes. Brief actions may fall between frames. Independent human ratings are missing. Format, length limits and question order can all influence the results. Different tasks and reference sets preclude a pooled accuracy estimate.

We did not compare one call over all sampled images with a complete staged workflow on matched clips. The evidence cannot establish superiority over a single call or tell us how the approach compares with fine-tuning.

## 9  Conclusion

Changing a request can recover missing evidence and also lose previously complete facts. Only exact reuse reduced calls while preserving every tested choice. Where the input changes, the first criterion for adoption is which facts survive in the final account.

**Data and responsibility.** Public scripts reproduce counts from saved records. Source video and enterprise infrastructure are excluded. The author used generative AI for annotation, scoring, code, analysis and bilingual writing and takes responsibility for the text. The DOI identifies the dataset.

## References

1. Zheyuan Zhang et al., [VideoAds for Fast-Paced Video Understanding](https://openaccess.thecvf.com/content/ICCV2025/papers/Zhang_VideoAds_for_Fast-Paced_Video_Understanding_ICCV_2025_paper.pdf), ICCV, 2025.

2. Kyuho Lee et al., [NOAH: Benchmarking Narrative Prior driven Hallucination and Omission in Video Large Language Models](https://arxiv.org/abs/2511.06475), arXiv:2511.06475, 2025.

3. Hao Shi et al., [OACap: Caption-Guided Active Observation for Detailed Video Captioning](https://arxiv.org/abs/2610.29327), arXiv:2610.29327, 2026.

4. Zhoujun Cheng, Jungo Kasai, and Tao Yu, [Batch Prompting: Efficient Inference with Large Language Model APIs](https://arxiv.org/abs/2301.08721), arXiv:2301.08721, 2023.

5. Nicolai Wojke, Alex Bewley, and Dietrich Paulus, [Simple Online and Realtime Tracking with a Deep Association Metric](https://arxiv.org/abs/1703.07402), arXiv:1703.07402, 2017.

[Source dataset DOI 10.57967/hf/12639](https://doi.org/10.57967/hf/12639)  ·  [Analysis code](https://github.com/REDLIUSIKE/game-ad-video-understanding)

## Appendix A. The 14 reference changes

Each row describes one change. Free and List give the frame numbers supporting the earlier and later states in the free captions and itemized notes. A dash denotes an unrecorded state. Zero denotes the first frame. A recorded cue may occur after the first visible evidence of a change.

**Table A1. Frame numbers supporting each state and paired outcomes in the final text.**

| ID | Reference change (abridged) | Free | List | Time | Object |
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

Time and Object refer to the two summary prompts. Each arrow runs from the outcome under free captions to that under itemization. C denotes complete, P partial, O omitted and X conflict. Gaps in the original numbering reflect the exclusion of text-dependent events.

For example, T3-1 has a starting location at frame 0 under free captioning. Itemization adds the destination at frame 10. Both chronological reports cover the change only partially. With the object prompt, the rating falls from partial to omitted.

T1, T2 and T3 identify the two-room scene, the battle and the number puzzle. Frame numbers are local to each clip. Partial descriptions are shown separately because they do not establish that the entire change was reported correctly.

## Appendix B. Did the same card stay highlighted?

Two details lost in the fourth ad involved moving cards. We examined identity matching separately on this ad. No matching result was supplied to the model in Section 6.

![Icon positions and highlights in frames 150, 160 and 170](positions.png)

Figure 1. Schematic drawn from annotated icon centers. Each row is a frame. The horizontal axis gives pixel positions. Lines track interior patterns. Gold rings mark highlights. Letters are for the reader.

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

## Appendix C. Implementation and reproducibility

### C.1  Matching the interior of a card

$$
d_{ij}(h)=\min_{u\in U_h}\frac{\sum_{p\in\Omega_u}\Vert P_i(p)-P_j(p+u)\Vert_1}{3\cdot255\cdot|\Omega_u|}\tag{5}
$$

Given the center and radius of an icon, sample a 32 × 32 RGB grid over a square of half-width 0.75 times the radius. For patches i and j, sum absolute channel differences over their overlap at each shift u. Normalize by the largest possible difference. The fixed crop permits no shift. Local alignment allows up to three cells per axis and requires at least 256 overlapping points.

$$
M^{\ast}\in\underset{M\in A_k,\ C(M)\le C^{\ast}+0.02k}{\arg\min}\sum_{(i,j)\in M}\Vert x_i-x_j\Vert_2\tag{6}
$$

Discard edges above the appearance threshold. Let k be the maximum feasible number of matches and Aₖ the set of one-to-one assignments of size k. C(M) is total appearance cost and C* its minimum. Among solutions within 0.02k of the minimum, choose the least total displacement of centers x. Identity and highlight labels enter only at scoring.

For the single row, take every fifth frame from 145 to 175 and compare neighbors, plus 150 with 160, 150 with 170 and 160 with 170. For the grid, compare neighbors and endpoints of the sequence 420, 450, 480, 570 and 600. Exclude a lower-left slot at risk of subtitle overlap. Two supplementary pairs are outside Table B1.

### C.2  Generation settings and accounting

The local observation run used Q4_K_M quantization, temperature zero and seed 1512. Both prompts requested about 100 Chinese characters, in a paragraph or rows of three fields. Summaries requested at most 300 characters, with frame numbers, subject and states for each change and no causal inference. Request order was shuffled within each stage.

The three openings required 36 first-pass calls and 12 summaries. Table 3 charges each path its share of the first pass, so its rows cannot be added. Both paths on the fourth ad share the initial observation. The nine reversed calls belong to neither report.

Reuse compares the model environment and complete request bytes, including image content, instructions, choices and decoding settings. The store is discarded after the batch. The public records include calls, replies and choices per pair but cannot regenerate source images or model scores.

**Reproduction.** The public scripts recompute the tables from event ratings, stage costs and saved icon distances. Source video is excluded.
