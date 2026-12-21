# Fine-Grained Factual Recognition and Narrative Bias Correction in Video Ads for Game User Acquisition

**Does listing objects in each frame help a model describe what changed?**

Heng Liu, Independent Researcher, Chengdu, China

## Abstract

Game ads often show a brief change in a character’s pose or a shift in the position of a game item. Can a model describe such changes more accurately if it lists the objects and their states in each sampled frame before writing a summary?

We compared free captions with itemized observations from the same vision-language model on 18 frames from the openings of three game ads. Of 14 reference changes, none had both states recorded in the free captions. Itemization supplied both states for two changes, one of which was fully described in the final text. Under the chronological summary prompt, four partial accounts became omissions and two omissions became partial accounts.

In a separate ad, grouping questions about an image reduced verification token use by 32.4%, but the final text covered six of ten facts in full, down from seven. These observations motivate comparing the fate of individual facts across processing stages. They do not establish a general accuracy gain from itemization.

**Keywords**  game ad video understanding, automated breakdown of game ad creatives, video captioning, state changes, factual verification

## 1  Introduction

An editor reviewing a game ad can find a shot from the caption “a person is in bed.” To reproduce the action, the editor still needs to know whether the person sat up and whether they covered their mouth. Identifying a character and describing a change in that character’s behavior require different evidence.

In ads designed to attract new players, live action can give way to combat and a reward screen within seconds. A prop can transform instantly. A flash can hide a character. Filling gaps with everyday expectations can turn a momentary obstruction into an exit, or a new item in the same slot into an upgrade of the old one.

One way to preserve details is to ask the model to list the objects, locations and states in each sampled frame. Longer notes also give the model more material to sort through. We ask how often the additional observations help the model describe a change correctly when it writes the final account.

## 2  Related work and scope of the comparison

### 2.1  From locating a detail to describing an event

VideoAds evaluates visual finding, video summary and reasoning in fast-paced advertising footage. [1](https://openaccess.thecvf.com/content/ICCV2025/papers/Zhang_VideoAds_for_Fast-Paced_Video_Understanding_ICCV_2025_paper.pdf) NOAH examines hallucinations and omissions when events depart from familiar narrative patterns. [2](https://arxiv.org/abs/2511.06475) These studies motivate two questions about a missed change. Did the frame descriptions document both states? If so, did the final text connect them to the same object in the right order?

OACap uses missing or unsupported details in a caption to direct further observations. [3](https://arxiv.org/abs/2610.29327) In our main experiment the model receives only its earlier notes when writing the final text. This restriction helps distinguish a change that might be recovered by reorganizing the notes from one that requires another look at the images.

### 2.2  Telling the object apart from its state

Deep SORT incorporates appearance information into tracking to reduce identity switches. [4](https://arxiv.org/abs/1703.07402) We examine a narrower problem in a game interface. As cards move, a bright border can switch from one card to another. The border is the property we want to follow. Matching cards on the basis of that border could mistakenly link two different highlighted cards. We therefore compare the interior patterns before examining the border.

### 2.3  What would count as a correction?

We limit narrative bias to discrepancies that can be checked against visible evidence. A full correction requires a change that the original account contradicted and the revised account describes with the right subject, states and order. We also check what disappears during revision. A single new success can coexist with several omissions.

The main comparison follows the same 14 changes across two ways of describing frames and two ways of organizing the resulting notes. We use a fourth ad to examine verification costs and object identity separately. The observations from that ad are not additional trials of the first comparison.

## 3  Methods

Equation (1) bounds the changes verifiable from the first pass. Equations (2) and (3) count requests in the cost comparisons. Equations (4) and (5) identify icons in a separate analysis of moving cards. The three analyses address different questions.

### 3.1  Evidence for a change

$$
N_{\mathrm{linked}}\leq N_{\mathrm{both}}=\sum_{e\in E}b^-(e)b^+(e)\tag{1}
$$

Let E be the set of reference changes. For event e, b⁻(e) equals one if the notes document the earlier state and zero otherwise. Define b⁺(e) similarly for the later state. Summing their products counts changes with evidence at both ends.

The left side counts those changes for which identity and order can also be verified. Two mentions of a person in bed cannot establish that the person sat up. This bound is for evaluation. The model never sees the reference events.

### 3.2  Grouping questions and reusing an answer

$$
R_{\mathrm{separate}}=\sum_{g\in G}|A_g|,\qquad R_{\mathrm{grouped}}=|G|\tag{2}
$$

Group questions that share a clip, frame, crop and verification conditions. G contains the nonempty groups. A with subscript g denotes the attributes in group g. The bars count elements. We request each attribute separately or send one request per group.

$$
R_{\mathrm{reuse}}=|\lbrace\kappa(q)\mid q\in Q\rbrace|\tag{3}
$$

For a batch Q, the key κ(q) identifies the image, question, choices, parameters and running conditions. Each distinct key requires one call. Reuse returns a prior answer. Grouping changes what the model sees in a single request.

### 3.3  Matching cards before comparing their borders

$$
d_{ij}(h)=\min_{u\in U_h}\frac{\sum_{p\in\Omega_u}\Vert P_i(p)-P_j(p+u)\Vert_1}{3\cdot255\cdot|\Omega_u|}\tag{4}
$$

For each allowed shift u, compare the RGB values of patches i and j over their visible overlap. Divide the absolute difference by the largest possible difference over those points. The smallest value across shifts is the appearance cost.

$$
M^{\ast}\in\underset{M\in A_k,\ C(M)\le C^{\ast}+0.02k}{\arg\min}\sum_{(i,j)\in M}\Vert x_i-x_j\Vert_2\tag{5}
$$

Reject edges above the threshold. Aₖ contains one-to-one assignments with the maximum feasible number k of matches. C(M) is total appearance cost, with minimum C*. Among solutions within 0.02 per match of this minimum, choose the one with the smallest total displacement of icon centers x.

## 4  Main experiment

We took the opening of each of three game ads. One showed a scene in two rooms, another showed a battle, and the third showed a number puzzle on paper. We sampled frames 0, 10, 20, 30, 40 and 50 of each clip. All references to frame-level observation in this experiment concern these 18 images.

### 4.1  Two ways of recording the same images

We ran Qwen3-VL-2B-Instruct locally with Q4_K_M quantization, temperature zero and seed 1512. Each request contained one image. The model received no inventory of objects, target events or outputs from other frames. Both prompts asked it to inspect the center and edges and to record visible locations, states and actions.

**Free captions** described each image in a single paragraph. **Itemization** let the model choose the objects and required one entry per line, giving a name, a location and a state. For instance, a pen on the right might point toward an empty cell. Both prompts requested about 100 Chinese characters and allowed up to 384 generated tokens per image. The output constraints differed by format. Actual lengths differed as well.

### 4.2  Two summaries of the same notes

For each clip, the model read six observations in chronological order. The time prompt asked it to describe what happened in sequence. The object prompt also asked it to match possible instances of the same object before comparing their states. Both required frame numbers, the subject and the earlier and later states. Neither included the images or requested causal explanations.

Each prompt requested at most 300 Chinese characters. Generation stopped at 640 tokens if it had not finished earlier. Each of three clips yielded four reports, for a total of 12. We held the summary prompt constant when comparing observation formats and held the notes constant when comparing summary prompts.

### 4.3  Rating an individual change

Of 17 original changes, three depended on reading text or numbers and were set aside after the initial task. This left 4, 5 and 5 visual changes in the three clips. Visible text could appear in the notes and may have influenced generation.

Each change received one rating. **Complete** required the correct subject, both states and their order. **Conflict** marked a contradiction. **Partial** indicated relevant but insufficient detail. **Omitted** meant no identifiable account. Condition labels were hidden for the report ratings before we traced the evidence in the notes. The same AI assisted with references and ratings. No independent human review was conducted.

## 5  Which changes reached the final text?

**Table 1. Earlier and later states documented for the same 14 changes.**

| First pass | Neither | Before only | After only | Both | Total |
| --- | --- | --- | --- | --- | --- |
| Free captions | 10 | 2 | 2 | 0 | 14 |
| Itemization | 8 | 0 | 4 | 2 | 14 |

Free captions supplied one state for each of four changes. Itemization kept all four cues and added four later states. Two of those additions had a recorded starting point. The other two did not. By equation (1), at most two of the 14 changes could be verified from the itemized notes alone.

### 5.1  Two changes with both states on record

**A person sits up.** At frame 30 both formats placed someone lying on the left bed. At frame 50 the free caption still described a person curled up on the bed. The itemized entry described a man sitting on it. Both summaries of those entries conveyed the change in posture. Neither correctly described the person raising their hands to cover their nose and mouth. We scored the two actions separately.

**A pen moves to the upper left.** The itemized notes placed the pen on the right at frame 0 and a hand holding it at the upper left at frame 10. These cues indicated a broad change of location. The chronological account mentioned the pen on the right and later a hand holding it, without giving the destination. The object prompt omitted the move altogether. Both reports finished within the token limit.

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

Under both prompts, only the change in posture went from conflicting to complete. With the time prompt, four partial accounts disappeared and two omissions became partial accounts. The baseline had no complete events, so retention of complete events remains untested. Appendix A lists all 14 changes.

### 5.2  How much more text did the model produce?

The first pass requested similar lengths in both conditions. Across 18 frames, the model generated 1,288 tokens of free captions and 4,036 tokens of itemized observations. The second pass then read those tokens again as input.

**Table 3. Total cost per condition across three openings, including all 21 calls.**

| First pass | Summary | Tokens | Seconds | Reports at token limit |
| --- | --- | --- | --- | --- |
| Free captions | Time | 12,292 | 20.97 | 0 / 3 |
| Itemization | Time | 19,135 | 43.60 | 2 / 3 |
| Free captions | Object | 11,994 | 19.00 | 0 / 3 |
| Itemization | Object | 18,935 | 42.15 | 2 / 3 |

Each row counts the input and output tokens and the sum of request durations for one complete path. The two summary prompts shared the same first pass, so their rows cannot be added. With chronological summaries, itemization consumed 6,843 more tokens and added 22.63 seconds of cumulative request time.

Two itemized frame descriptions reached the 384-token cap. The program removed the last row from both before summarization. Under each summary prompt, the reports on the two-room scene and the battle hit the 640-token limit. Output length may therefore explain some losses. It cannot explain all of them. Both reports on the number puzzle finished normally and still missed the full movement of the pen.

## 6  Grouping questions on a fourth ad

With few complete events in the first experiment, we examined a fourth development ad for evidence about preservation. In these archived runs, DeepSeek Flash used the same initial description for both verification conditions. This separate comparison cannot rank the two models.

### 6.1  Checking attributes in the same images

The model first received 17 frames sampled every ten frames from 0 to 160 and listed 36 observations. Two attributes were selected for verification, the state of a held weapon and a blue-white light effect. At frames 20, 40, 60, 80, 100, 120, 140 and 160, the model compared each attribute with frame 0. The options were unchanged, changed, target absent or unclear.

We asked one question at a time, asked both questions together on the same frame, and then reversed their order in the grouped prompt. Frame 0 contributed to cost. Only the 16 checks on the eight later frames contributed to agreement. Equation (2) gives 18 separate calls across nine frames or nine grouped calls.

### 6.2  Three more matching answers, one fewer complete fact

**Table 4. Attribute checks on the fourth ad. Costs cover verification alone.**

| Question format | Agreement | Calls | Tokens | Seconds |
| --- | --- | --- | --- | --- |
| Separate | 8 / 16 | 18 | 12,756 | 32.06 |
| Grouped | 11 / 16 | 9 | 8,625 | 23.90 |
| Grouped, order reversed | 9 / 16 | 9 | 7,770 | 27.75 |

Grouping preserved all eight answers that had agreed with the provisional labels and added three, all about the weapon. At frame 160 the correct response was “unclear.” With the order reversed, only the gain at frame 40 remained. After excluding seven uncertain labels, separate and grouped questions in the original order matched four and six of the nine remaining labels, respectively.

Grouping in the original order cut verification tokens by 32.4% and summed request time by 25.5%. Separate requests also asked for candidate scores. Grouped requests asked only for answers. We cannot attribute the entire saving to grouping.

**Table 5. Coverage of ten report facts. Costs include observation, checks and writing.**

| Question format | Complete | Partial | Omitted | Tokens | Seconds |
| --- | --- | --- | --- | --- | --- |
| Separate | 7 | 0 | 3 | 55,345 | 159.47 |
| Grouped | 6 | 2 | 2 | 50,635 | 164.19 |

Only the separate and original grouped conditions produced reports. Of the seven facts covered in full after separate checks, five remained complete and two became partial. Grouping added one previously missing fact. A blue-white crystal was above and to the left of the character in the opening frame.

The two losses concerned cards. At frame 150 the report had to capture a darker background, the appearance of two cards and a highlight on the left card. At frame 160 it had to convey that the row shifted left and the former right card lit up. These facts differ from the weapon judgments that improved in Table 4. A higher verification score did not predict better coverage here. The data cannot show that the weapon answers displaced card details.

### 6.3  Where the time went

Both paths shared the same 101.79 seconds of initial observation. Grouping saved about 8.16 seconds in verification. Writing then took 38.50 seconds instead of 25.61. Across all stages, token use fell 8.5% and summed request time rose 3.0%. Some calls overlapped, so these sums do not measure elapsed time for a user.

One record combined a clear change in the cards with an uncertain weapon state. A validator marked the whole record for review. This could suppress usable details, but the runs did not isolate the effect of that decision.

## 7  Did the same card stay highlighted?

The fourth ad contains a row of cards that slides sideways. A card is highlighted at both frame 160 and frame 170. To determine whether the highlight persisted, we first need to know where the previous card went.

![Icon positions and highlights in frames 150, 160 and 170](positions.png)

Figure 1. Schematic based on annotated center positions in pixels. Each row is a sampled frame. Lines follow matching interior patterns. Gold rings mark highlights. Letters are for the reader.

Card B starts on the right at frame 150, moves to the center and lights up at 160, then moves left and loses its border at 170. Card C is now highlighted. Matching the nearest positions would link B to C and turn a switch into apparent continuity.

We examined 36 source icons across 14 pairs of single-row and grid images. Given a center and a radius, we sampled a 32 by 32 grid inside a square with half-width 0.75 times the radius. Equation (4) allows shifts up to three cells in each direction with at least 256 shared points. Equation (5) uses position to break close ties. Reference identities and borders were withheld during matching.

**Table 6. Matches given the icon locations. Appearance-based rules use a threshold of 0.10.**

| Matching rule | Identity | Changed border | All correct |
| --- | --- | --- | --- |
| Position alone | 28 / 36 | 8 / 12 | 11 / 14 |
| Fixed crop with position tie-break | 34 / 36 | 12 / 12 | 12 / 14 |
| Local shifts, appearance only | 32 / 36 | 10 / 12 | 12 / 14 |
| Local shifts with position tie-break | 36 / 36 | 12 / 12 | 14 / 14 |

The third column counts correct identities among the 12 icons whose border changed. The last column requires a whole image pair to match correctly. Both methods with position tie-breaking recovered the 12 changes. The two additional matches from local shifts concern the same unchanged icon F in two pairs sharing frame 570.

After inspecting the failures, we relaxed the fixed-crop threshold from 0.10 to 0.14. This simpler rule also recovered 36 of 36. These examples show why identity and highlight should be checked separately. They establish neither a unique advantage for local shifts nor an improvement in the final description.

## 8  Discussion

The failure cases suggest different places to look for evidence. The free captions lacked the later posture of the person in bed. Both locations of the pen were available in the itemized notes. The card sequence required resolving identity before interpreting a highlight. A single score for the final text can conceal all three distinctions.

For an editor reviewing an ad, a useful account should identify the object and the observations on either side of a change. If a state is missing from the text, the image is the place to check. If both states appear, the next questions are whether they describe the same object and whether the final account retained their relationship.

### 8.1  Limits of the evidence

The main comparison includes only three openings. The other analyses draw on one further ad. Pairs can share frames and an icon can recur. Brief events can fall between sampled images. A missing phrase in the notes does not establish what the model perceived internally.

The reference labels and ratings were AI-assisted. Itemization changed the instructions, the output constraints and the length of the text. These effects cannot be separated here. The results do not estimate performance across games, staff time saved or returns on ad spend.

## 9  Conclusion

Itemization documented both states of two changes. One conflicting account became complete and the other change remained incomplete. In a separate comparison, improved local answers coincided with lost detail in the final text. To decide whether a method improves a video description, compare the same facts before and after the change in method. Cost savings become relevant once previously correct details are preserved.

**Data and responsibility.** The dataset DOI identifies the underlying records. Appendix A lists paired outcomes and Appendix B describes supporting checks. Public code recomputes the analysis from archived data. Source video and enterprise infrastructure are excluded. The author used generative AI to assist with annotation, scoring, code, analysis, writing and translation and takes responsibility for the manuscript.

## References

1. Zheyuan Zhang et al., [VideoAds for Fast-Paced Video Understanding](https://openaccess.thecvf.com/content/ICCV2025/papers/Zhang_VideoAds_for_Fast-Paced_Video_Understanding_ICCV_2025_paper.pdf), ICCV, 2025.

2. Kyuho Lee et al., [NOAH: Benchmarking Narrative Prior driven Hallucination and Omission in Video Large Language Models](https://arxiv.org/abs/2511.06475), arXiv:2511.06475, 2025.

3. Hao Shi et al., [OACap: Caption-Guided Active Observation for Detailed Video Captioning](https://arxiv.org/abs/2610.29327), arXiv:2610.29327, 2026.

4. Nicolai Wojke, Alex Bewley, and Dietrich Paulus, [Simple Online and Realtime Tracking with a Deep Association Metric](https://arxiv.org/abs/1703.07402), arXiv:1703.07402, 2017.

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

## Appendix B. Additional checks and reproducibility

### B.1  Reuse of identical requests

Two adjacent comparisons may ask the same question about the middle image. Equation (3) permits reuse only when the complete request matches. An answer about that image alone can be reused. A comparison with a different neighbor cannot.

In a separate local Qwen test, we alternated which condition ran first across 30 paired choices, 15 in each order. Reuse cut calls from 60 to 51, tokens from 25,888 to 22,002 and accumulated time from 15.26 to 13.22 seconds. This saved 15.0% of tokens and 13.4% of time. Timing covered lookup, inference, logging and selection, excluding shared startup, warm-up and request construction.

All 30 choices agreed. This test included text-reading questions. It measured whether reuse changed an answer, without establishing that the answer was correct.

### B.2  Acceptance of conflicting claims

A parser retained 68 of 87 observations across two descriptions of the fourth ad. Taking the first complete sentence recovered one more. Splitting at boundaries between independently checkable clauses recovered four. These counts describe which records could be checked.

We changed one visible attribute in each of four statements. The verifier accepted all four originals and two altered versions, including mutually inconsistent orientations of a weapon. Four later questions that asked for the visible property without supplying a value agreed with the review. We wrote them after seeing the errors. An earlier question suggested a source for a light effect, so we draw no conclusion about its origin.

### B.3  Frame pairs and localization

The single row appeared in seven frames sampled every five frames from 145 to 175. We paired adjacent frames and added 150 with 160, 150 with 170 and 160 with 170. For the grid, we paired neighbors and the first and last frames of the sequence 420, 450, 480, 570 and 600. We excluded a lower-left cell vulnerable to subtitle overlap. The 36 decisions include correct findings of no visible match.

Two supplementary pairs from the same ad were kept separate. In a detector check, excluding a narrow strip near the upper edge increased correct links from 22 to 24 of 24. The adjustment used the failed example and was not tested on an independent ad.

**Scope of reproduction.** The public scripts recompute counts and assignments from archived ratings, costs and icon distances. They cannot reconstruct the source pixels or independently validate the visual judgments.
