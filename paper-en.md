# Fine-Grained Factual Recognition and Narrative Bias Correction in Video Ads for Game User Acquisition

**Heng Liu     ·     Independent Researcher, Chengdu, China**

## Abstract

Two frames can both show a highlighted card even though the original card has lost its highlight. We study how such errors enter descriptions of game ads. Our approach lists visible objects in each sampled frame, checks their attributes, and matches each object across frames before reporting a change.

In three ad openings, only two of 14 changes had evidence for both states in the initial descriptions. In a separate test on one ad, asking DeepSeek Flash two questions about the same image in one request raised agreement with provisional labels from 8/16 to 11/16. Token use fell by 32.4% and summed request duration by 25.5%. The final report used 8.5% fewer tokens, but summed request time rose by 3.0% and complete observations fell from seven of ten to six. In a separate matching task with supplied icon locations, local alignment recovered two of 36 links at the original threshold. Both involved the same unchanged icon. These results show why gains in attribute verification need to be checked again in the final account.

**Keywords**  automated breakdown of game ad creatives, game ad video understanding, attribute verification, object correspondence

## Introduction

“A card is highlighted” and “the same card is still highlighted” sound almost interchangeable. The second statement makes two extra claims. Someone has identified the card at an earlier time and verified that its border was already lit.

In game advertising, a live-action sequence can give way to combat and then a reward screen in seconds. A character disappears behind an effect. A different item occupies a familiar spot. A plausible summary can turn a brief occlusion into a departure, or the appearance of a new item into an upgrade of the original one.

We use narrative bias in a narrow sense. We look for observable changes that a report omits, attributes it misstates, and transitions it assigns to the wrong object. The practical question is where these errors first enter the description and which corrections survive the final rewrite.

## 1   Five rules for tracing a change

We begin with independent descriptions of sampled frames. The model names the visible objects, then records their positions, actions, and states. When an attribute needs checking, it returns to the relevant image. A change enters the account only after the two observations have been linked to the same object. The following equations describe the decisions we examine at each step.

### 1.1   Which changes can the written record support?

$$
N_{\mathrm{linked}}\leq N_{\mathrm{both}}=\sum_{e\in E}b^-(e)b^+(e)\tag{1}
$$

For each reference change e in E, let b⁻(e) and b⁺(e) be 1 if the record contains evidence for the earlier and later states, respectively, and 0 otherwise. A text-only report can substantiate at most the number of changes with both cues. Even then, it may link the wrong objects.

### 1.2   When can the model do less work?

$$
R_{\mathrm{separate}}=\sum_{g\in G}|A_g|,\qquad R_{\mathrm{grouped}}=|G|\tag{2}
$$

Group the questions by image and verification conditions. Each group g in G contains a set of attributes. Separate requests cost one call per attribute. A grouped request submits the image once and still requires an individual answer for every attribute.

$$
R_{\mathrm{reuse}}=|\lbrace\kappa(q)\mid q\in Q\rbrace|\tag{3}
$$

A second opportunity arises when a batch Q repeats a request exactly. The key κ(q) identifies the complete request and runtime. Within a fixed deterministic run, only distinct keys need a call. Grouping changes the question the model sees. Exact reuse leaves the question intact.

### 1.3   Which object carries the new state?

$$
d_{ij}(h)=\min_{u\in U_h}\frac{\sum_{p\in\Omega_u}\Vert P_i(p)-P_j(p+u)\Vert_1}{3\cdot255\cdot|\Omega_u|}\tag{4}
$$

For icon grids Pᵢ and Pⱼ, try the allowed shifts u within radius h. Compare RGB values only at points visible in both grids, denoted by Ωᵤ. The smallest normalized difference is the appearance cost of linking the icons.

$$
M^{\ast}\in\underset{M\in A_k,\ C(M)\le C^{\ast}+0.02k}{\arg\min}\sum_{(i,j)\in M}\Vert x_i-x_j\Vert_2\tag{5}
$$

Among eligible assignments with the maximum number k of links, let C* be the lowest total appearance cost. Keep assignments within 0.02k of that value. From those candidates choose the one with the smallest total displacement of the icon centers x.

## 2   What the first description leaves out

“Smoke billows from the roof” may be enough for a summary. To find examples of a small wisp spreading into a cloud, an editor needs the earlier state too. No detail about the final cloud can supply that missing observation.

VideoAds tests visual search, summarization, and reasoning in fast-paced advertisements. [1](https://openaccess.thecvf.com/content/ICCV2025/papers/Zhang_VideoAds_for_Fast-Paced_Video_Understanding_ICCV_2025_paper.pdf) NOAH studies what video models omit or invent when an event departs from its narrative context. [2](https://arxiv.org/abs/2511.06475) We focus on a single transition and trace it back to two observations.

### 2.1   The model chooses what to describe

We selected one ad each from live action, gameplay, and generated narrative mixed with gameplay. We reviewed the first 51 displayed frames of each. The model saw only frames 0, 10, 20, 30, 40, and 50, for 18 images per condition. Each request contained one image with no object list, prior answer, or target event. One prompt asked for a free caption. The other asked the model to list visible objects before describing each position and state.

Both conditions used Qwen3-VL-2B-Instruct (Q4_K_M) at temperature 0 with seed 1512 and a limit of 384 generated tokens per image. We separated three reading-dependent events after data collection, leaving 14 visual changes. We treat OCR as a separate task.

**Table 1. Evidence for the same 14 changes in the first descriptions**

| Description | Neither | Before only | After only | Both | Reported |
| --- | --- | --- | --- | --- | --- |
| Free caption | 10 | 2 | 2 | 0 | 0 / 14 |
| Enumeration | 8 | 0 | 4 | 2 | 1 / 14 |

The four cue categories are mutually exclusive. A complete report requires the correct object, both states, and the order of change. A routine summary and an explicit linking prompt recovered the same events in each condition.

### 2.2   Four additional cues yield one more complete account

Enumeration preserved all four original cues and added four later states. Two had a recorded starting point. Both reports described a person lying in bed and then sitting up. In the other case, the model described a red pen on the right and a hand holding it at the upper left. Neither report fully described the movement of the pen.

The other two additions lacked a starting point. For example, the model noticed a purple symbol but omitted the orange glow that preceded it. Under Equation (1), rewriting alone could recover at most the pen movement. The remaining 12 changes require a return to the images.

## 3   Can one request answer two questions better?

A character near the bottom of a game ad often appears beside a blue-white effect. To check the weapon and the effect, must we send the same crop twice? We asked DeepSeek Flash about each attribute separately and then together. We tracked each answer and the cost of obtaining it.

### 3.1   The same images and the same attributes

We sampled one image every ten frames from the first 170 frames of a development ad. Shown all 17 images together, the model produced 36 observations without a list of objects. We then selected two attributes for verification using an existing crop. We used frame 0 as a reference and tested every twentieth frame from 20 to 160. The 16 judgments cover eight test frames. Request costs also include the reference frame.

Equation (2) groups questions only when they share the ad, frame, crop, and model settings. Each answer could indicate the original state, another state, absence, or insufficient visibility. The two answers were scored independently. A third condition reversed the order within each group.

**Table 2. Attribute judgments and recorded costs during verification**

| Question format | Agreement | Clearer labels | Calls | Tokens | Summed time |
| --- | --- | --- | --- | --- | --- |
| Separate | 8 / 16 | 4 / 9 | 18 | 12,756 | 32.06 s |
| Grouped | 11 / 16 | 6 / 9 | 9 | 8,625 | 23.90 s |
| Order reversed | 9 / 16 | 5 / 9 | 9 | 7,770 | 27.75 s |

Token counts include input and output. Summed durations include overlapping requests and cannot be read as user waiting time. Separate requests also asked for token scores. Grouped requests returned answers only.

### 3.2   All three gains concern the weapon

The grouped condition retained all eight previously correct answers and gained three at frames 40, 120, and 160. Weapon judgments rose from 4/8 to 7/8. The gain at frame 160 was a correct acknowledgment of uncertainty. Judgments of the effect stayed at 4/8. Reversing the questions preserved only the gain at frame 40. After excluding seven uncertain labels, the original order still gained two answers.

Agreement with the provisional labels rose from 50% to 68.75%. Grouping saved nine calls, 4,131 tokens and 8.16 seconds of summed request time. Token use fell by 32.4% and summed duration by 25.5%. These are differences from one run with different response requirements.

The archived prompt for the visual effect suggested a source. We retain the original labels for reproducibility, report the weapon separately, and draw no conclusion about what caused the effect.

## 4   When to reuse a result and when to look again

### 4.1   Repeated observations

Comparing three consecutive samples uses the middle image twice. If the image, question, answer options, parameters, and runtime are identical, Equation (3) lets us reuse the raw response. The earlier comparison cannot be carried forward because the other image has changed.

We ran 30 pairs locally with the same Qwen model, alternating which condition ran first for 15 pairs each. Recomputing every request took 60 calls, 25,888 tokens, and 15.26 seconds. Reuse took 51 calls, 22,002 tokens, and 13.22 seconds. The 60 responses and all 30 final choices agreed. Tokens fell by 15.0% and cumulative local time by 13.4%.

Timing includes lookup, inference, logging, and selection. It excludes startup, warm-up, and request construction. These historical requests included reading tasks. We use them only to test the cost of repeated work.

### 4.2   Opposite answers to the same question

OACap revisits video evidence when a caption lacks information or support. [3](https://arxiv.org/abs/2610.29327) One choice matters when asking a model to look again. Should it judge a proposed sentence or describe the relevant attribute without seeing a proposed value?

On the development ad, the validator kept 68 of 87 observations from two DeepSeek Flash responses. Four of the remaining 19 had a standalone clause referring to one or two adjacent samples. Keeping the first sentence restored one observation. Extracting the clause before a semicolon restored all four. A parser can accept either “left” or “right” equally well.

**Table 3. A single changed attribute in each of four statements**

| Frame and detail | Supported | Altered | Altered claim | Open response |
| --- | --- | --- | --- | --- |
| 40   Gun angle | Near vertical | Horizontal | Accepted | Up, slightly right |
| 60   Largest figure | Center | Far left | Rejected | Center |
| 110   Light | Upper left | Right | Accepted | Upper left |
| 150, 160   Dimming | Full scene | Upper half | Rejected | Around all cards |

We submitted each original and altered statement separately. The model accepted all four originals and two conflicting claims. We then asked questions such as “Where is the light relative to the head?” All four replies agreed with the image review. We wrote these questions after seeing the errors, so this test cannot establish that automatic questioning would work as well.

## 5   Is the same card still highlighted?

In frame 150, the card at the right carries icon B. By frame 160, B is in the center and its border has lit up. In frame 170 a bright card appears on the right. Matching by screen distance would connect B to that card, C, and report that the highlight persisted. B is now on the left, unlit.

![Icon positions in frames 150, 160 and 170](positions.png)

**Figure 1. Three observations of the same card panel.** Each row is a frame. The horizontal axis gives icon centers in pixels. The gold ring marks a bright border. Lines connect observations of the same icon. Outer dashed lines mark the screen edges. A clipped icon can have a center outside the screen. Labels are for evaluation only.

### 5.1   Compare the regions visible in both images

Multi-object tracking often combines appearance with motion to maintain identity. [4](https://arxiv.org/abs/1703.07402) In this case the border itself is the state of interest. If we used it to establish identity, two different highlighted cards might look more alike than the same card before and after it lights up. We compare the icon interiors first and attach the border states afterward.

For Equation (4), we start with supplied centers and radii in a 432 × 768 image. Each square has a half-width of 0.75 times the icon radius. We sample a 32 × 32 grid with channel values between 0 and 255. We exclude shifts with fewer than 256 shared visible points. The fixed comparison uses no shift. Local alignment allows up to three cells along each axis, giving 49 possible shifts.

### 5.2   Use position when appearance is ambiguous

We exclude pairs whose distance exceeds 0.10, then seek the largest possible one-to-one assignment. Under Equation (5), if the average appearance cost is within 0.02 of the best, total screen displacement decides among these candidates. A source may leave the frame and a new target may appear. An unclear border stays unknown.

## 6   Which assignments improved and which got worse?

In a single row of cards, we sampled frames 145 to 175 every five frames. We compared six consecutive pairs plus 150→160, 150→170, and 160→170. For a multi-row panel in the same ad, we used frames 420, 450, 480, 570, and 600, comparing four consecutive pairs and 420→600. We excluded the lower-left icon where subtitles could obscure it.

**Table 4. Correct identity assignments with the same supplied windows**

| Assignment rule | All sources | Both clear | Changed | Full pairs |
| --- | --- | --- | --- | --- |
| Position only | 28 / 36 | 23 / 28 | 8 / 12 | 11 / 14 |
| Fixed, appearance only | 34 / 36 | 26 / 28 | 12 / 12 | 12 / 14 |
| Fixed, spatial tie-break | 34 / 36 | 26 / 28 | 12 / 12 | 12 / 14 |
| Aligned, appearance only | 32 / 36 | 24 / 28 | 10 / 12 | 12 / 14 |
| Aligned, spatial tie-break | 36 / 36 | 28 / 28 | 12 / 12 | 14 / 14 |

All sources include correctly identified exits. Both clear and Changed are nested subsets with scorable borders, then changes in highlighting. Both count correct identities. Full pairs also require all new targets to be identified. The same images appear in more than one pair.

### 6.1   Two errors share one frame

The fixed spatial comparison missed the lower-right icon F twice, in 480→570 and 570→600. Its distances of 0.13858 and 0.10459 both exceeded 0.10. After inspecting the misses, we added alignment. The distances fell to 0.05608 and 0.05432. All 34 correct links survived. F did not change its border. Both methods matched all 12 cases with a change in highlighting.

Choosing the best aligned appearance alone recovered F but swapped two similar blue icons twice, creating four errors. In 450→480, the exchanged links cost 0.09449 versus 0.10045 for the correct links. A gap of 0.00596 kept both assignments in contention. Position resolved the choice.

### 6.2   Can a looser threshold do the same job?

**Table 5. Correct assignments out of 36 with the same spatial tie-break**

| Comparison | 0.08 | 0.10 | 0.12 | 0.14 (post hoc) |
| --- | --- | --- | --- | --- |
| Fixed | 32 | 34 | 35 | 36 |
| Aligned | 36 | 36 | 36 | 36 |

We chose 0.14 after observing the failed distance of 0.13858. At that threshold the fixed method also recovered every link. Two extra pairs from the same ad, 157→167 and 465→585, gave 5/6 and 6/6 respectively at 0.10. These neighboring frames cannot establish which method will work better on new ads.

## 7   What made it into the final account?

Did the three extra correct judgments in Section 3 reach the reader? We used the same initial observations and reporting process in both conditions. We checked each report against ten facts selected before generation.

**Table 6. Coverage and costs from initial observation through final description**

| Checks | Complete | Partial | Omitted | Tokens | Summed time |
| --- | --- | --- | --- | --- | --- |
| Separate | 7 / 10 | 0 | 3 | 55,345 | 159.47 s |
| Grouped | 6 / 10 | 2 | 2 | 50,635 | 164.19 s |

Both totals include the same 31,217 tokens for initial observation. These ten facts in the final report differ from the 16 attribute judgments scored during verification.

### 7.1   One gain and two losses

The grouped report recovered the blue-white crystal above and to the left of the character in the opening image. It lost two other details. In frame 150 the scene dimmed and the left card lit up. In frame 160 the cards shifted left and the original right card lit up. The validator set aside the card movement because it shared a record with an uncertain observation about the weapon.

Total token use fell by 4,710, or 8.5%. Description time rose from 25.610 to 38.495 seconds, offsetting the 8.163 seconds saved in verification. Summed request time rose by 4.72 seconds.

### 7.2   Finding the icons automatically

A detector tailored to the single-row panel found 21 icons in nine images and no panels in 15 negative images from the same ad. All 19 clear borders matched the reference. Two unclear borders in frame 155 were excluded. The detector merged a thin strip into the panel at frame 145. Ignoring leading strips shorter than 1% of the image height raised correct matches from 22/24 to 24/24 on ten pairs. This change used the failed image and the pairs overlap with the main analysis.

## 8   Conclusion

Grouped verification improved three judgments, yet fewer facts reached readers. The next test should trace each claim to its image, freeze prompts and thresholds, hold out ad templates, and use independent blinded readers to count gains and losses.

**Data and assistance.** AI assisted labeling, scoring, coding, analysis, and writing. Independent human review is pending. The package reproduces counts, matches, and recorded costs. It excludes source videos and private infrastructure.

## References

1. Zheyuan Zhang et al., [VideoAds for Fast-Paced Video Understanding](https://openaccess.thecvf.com/content/ICCV2025/papers/Zhang_VideoAds_for_Fast-Paced_Video_Understanding_ICCV_2025_paper.pdf), ICCV, 2025.

2. Kyuho Lee et al., [NOAH: Benchmarking Narrative Prior driven Hallucination and Omission in Video Large Language Models](https://arxiv.org/abs/2511.06475), arXiv:2511.06475, 2025.

3. Hao Shi et al., [OACap: Caption-Guided Active Observation for Detailed Video Captioning](https://arxiv.org/abs/2610.29327), arXiv:2610.29327, 2026.

4. Nicolai Wojke, Alex Bewley, and Dietrich Paulus, [Simple Online and Realtime Tracking with a Deep Association Metric](https://arxiv.org/abs/1703.07402), arXiv:1703.07402, 2017.
