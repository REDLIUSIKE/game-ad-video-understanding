# Fine-Grained Factual Recognition and Narrative Bias Correction in Video Ads for Game User Acquisition

**Heng Liu, Independent Researcher, Chengdu, China**

## Abstract

Game ads can switch from live action to combat and reward screens within seconds. A model may misread a detail in a single frame or describe two frames correctly while assigning a change to the wrong object. We trace these errors from the first observation to the final account. The workflow enumerates visible objects and states in sampled frames, rechecks uncertain attributes against the image, and matches identities before linking states.

Across 14 changes in three ad openings, enumeration preserved four more state cues than free captioning and yielded one additional complete change. On a separate ad, grouping questions about the same image increased agreement with provisional labels from 8/16 to 11/16. Verification used 32.4% fewer tokens and 25.5% less summed request time. Yet the final report covered only six of ten details in full, down from seven.

In a separate local test, reusing identical requests preserved all 30 paired decisions while reducing tokens by 15.0% and cumulative time by 13.4%. These exploratory results motivate checking which facts survive each processing step before adopting a cheaper workflow.

**Keywords**  automated breakdown of game ad creatives, game ad video understanding, visual fact verification, object correspondence

## 1   Introduction

A user acquisition team looking for a game ad in which a reward changes hands needs to know who held it first and who held it next. A caption that names both characters and the reward can be entirely accurate about each frame and still leave the team unable to find the clip.

Game ads often break the continuity that a viewer expects. A live actor can turn into an avatar, a prop can transform on contact, and a full-screen effect can obscure an opponent. A plausible retelling might turn a temporary occlusion into a departure, or an object appearing in a familiar place into an upgrade of the previous one.

We use narrative bias in a narrow, observable sense. We count omitted changes, misreported attributes and states assigned to the wrong object. Where does each error enter the account? If we spend less computation on repeated checks, which facts survive the rewrite?

## 2   Related work

VideoAds evaluates visual search, summarization and reasoning in fast-paced advertisements. [1](https://openaccess.thecvf.com/content/ICCV2025/papers/Zhang_VideoAds_for_Fast-Paced_Video_Understanding_ICCV_2025_paper.pdf) NOAH studies what video models omit or invent when events depart from the expected story. [2](https://arxiv.org/abs/2511.06475) These tasks motivate an examination of a smaller unit, a claim about one visible change. We ask whether evidence for that change was available when the model first described the frames and where it was subsequently lost.

OACap turns gaps and unsupported statements in a caption into requests for another observation. [3](https://arxiv.org/abs/2610.29327) Our verification experiment examines what the question itself contributes. A verifier can agree with a proposed description while also accepting a conflicting version of it. We compare the two responses and inspect what the model reports when the proposed value is withheld.

Deep SORT combines appearance and motion to maintain identity in multi-object tracking. [4](https://arxiv.org/abs/1703.07402) In a moving game interface, the salient visual property can be the very state we need to measure. Matching two cards because they share a bright border can erase a switch in which card is highlighted. We therefore test identity assignment on the icon interior before assigning the border state.

### 2.1   Scope of the comparison

Our contribution is a paired analysis across stages of the same description task. We distinguish a cue missing from the first record, a visible property misread during verification, an identity mismatch, and a supported fact lost during reporting. These failure modes can coexist. We count gains and losses on the same items within each experiment.

The comparisons use archived observations from four ad clips. We do not compare model families or rank systems on the benchmarks above. The aim is to determine which claims the evidence can support and which proposed savings warrant a controlled follow-up.

## 3   Methods

Each observation records a sampled frame, an object and a visible state. At first pass the model lists objects on its own, then describes location, action and state. We link observations only after checking object identity. Five expressions connect evidence, inference cost and assignment.

### 3.1   Evidence needed for a change

$$
N_{\mathrm{linked}}\leq N_{\mathrm{both}}=\sum_{e\in E}b^-(e)b^+(e)\tag{1}
$$

For each reference change e in E, the indicator b⁻(e) is one if the record contains a cue for the earlier state and zero otherwise. The same applies to b⁺(e) for the later state. Summing the products counts changes with both cues. This bounds the number of complete changes we can verify from the text alone. Both identity and order still have to be correct.

### 3.2   Grouping questions and reusing identical requests

$$
R_{\mathrm{separate}}=\sum_{g\in G}|A_g|,\qquad R_{\mathrm{grouped}}=|G|\tag{2}
$$

Group questions that share the ad, frame, crop and verification conditions. G contains the nonempty groups. The separate condition makes one call per attribute in each group g. The grouped condition makes one call per group and requests a distinct answer for each attribute.

$$
R_{\mathrm{reuse}}=|\lbrace\kappa(q)\mid q\in Q\rbrace|\tag{3}
$$

For a batch Q, the key κ(q) identifies the entire input, options, parameters and runtime environment of request q. Reuse requires an exact match. Grouping changes the context of a question. Reuse leaves that context intact. These counts predict calls. We measure tokens and elapsed time separately.

### 3.3   Visible overlap and spatial disambiguation

$$
d_{ij}(h)=\min_{u\in U_h}\frac{\sum_{p\in\Omega_u}\Vert P_i(p)-P_j(p+u)\Vert_1}{3\cdot255\cdot|\Omega_u|}\tag{4}
$$

For grids Pᵢ and Pⱼ, compare the RGB values visible in both grids over Ωᵤ after each allowed shift u within radius h. The cost is the smallest mean absolute channel difference, normalized to the range from zero to one.

$$
M^{\ast}\in\underset{M\in A_k,\ C(M)\le C^{\ast}+0.02k}{\arg\min}\sum_{(i,j)\in M}\Vert x_i-x_j\Vert_2\tag{5}
$$

After thresholding, let Aₖ contain all one-to-one assignments with the largest feasible number k of links. The best sum of appearance costs C(M) is C*. Among assignments within 0.02 per link of that minimum, choose one with minimum total displacement of the centers x. Objects may enter or leave.

## 4   Experimental design

We reanalyzed two sets of records. One covers the openings of three ads. A separate development ad supplies the verification, report and icon studies. We pair observations within each comparison and keep their denominators separate.

### 4.1   Initial descriptions and event recovery

We selected one live-action ad, one gameplay ad and one mixing a generated story with gameplay. We examined the first 51 frames of each and sampled frames 0, 10, 20, 30, 40 and 50. The model received each of the 18 images separately. It saw no object list, previous response or target event. Only the instruction changed between free captioning and object-by-object enumeration.

Both conditions used a local Qwen3-VL-2B-Instruct model (Q4_K_M), temperature 0, seed 1512 and a limit of 384 generated tokens per image. After collection, we separated three of 17 changes that depended on text or numbers. The remaining 14 were visual. We handle subtitles separately with optical character recognition.

We passed each record to a general summary prompt and a prompt explicitly requesting transitions. Full credit required the correct subject, both states and their order. We recorded partial, missing and conflicting accounts separately.

### 4.2   Attribute verification and reporting

For the development ad, DeepSeek Flash viewed 17 images together, sampled every ten frames from 0 through 160. It produced 36 observations without a preset object list. We then checked the weapon held by a character and a nearby blue-white effect. We used separate requests, one grouped request and the same group in reverse order. Frame 0 was a reference counted only in cost. Frames 20 through 160 at intervals of 20 gave eight scored times and 16 judgments.

Responses could indicate the same state, a different state, an absent target or an unclear view. Separate and grouped answers went through the same reporting procedure with the same initial observations. We scored ten prespecified details for complete, partial or missing coverage. Reversed order was tested only in verification. A separate local test examined reuse on 30 pairs.

### 4.3   Paired evaluation

Each item met the criterion in both conditions, only the variant, only the baseline or neither. We count these as retained, gained, lost and neither. We check for losses before considering savings. AI assisted labeling and scoring. Independent blinded review remains outstanding.

Tokens include input and output. Some calls ran concurrently. The sum of request durations does not measure how long a user waited.

## 5   Results

### 5.1   What object enumeration preserved

**Table 1. Evidence for the same 14 changes in the first descriptions**

| Description | Neither | Before only | After only | Both | Reported |
| --- | --- | --- | --- | --- | --- |
| Free caption | 10 | 2 | 2 | 0 | 0 / 14 |
| Enumeration | 8 | 0 | 4 | 2 | 1 / 14 |

The four cue categories are mutually exclusive. The final column scores the resulting report. Both summary prompts produced the same set of complete events within each condition.

Enumeration retained all four cues from free captioning and added four later states. Two had an earlier cue to pair with. Both summaries captured the person on the bed sitting up. The model also noted a red pen on the right and a hand holding a pen in the upper left, but the final account omitted the movement between them.

The other two additions lacked a starting point. For instance, a purple symbol was recorded without the earlier orange flame. Under Eq. (1), the pen was the only additional change that could be verified by revisiting the text alone. The remaining 12 changes each lacked at least one cue.

### 5.2   Grouping and question order

**Table 2. Attribute judgments and recorded costs during verification**

| Question format | Agreement | Clearer labels | Calls | Tokens | Summed time |
| --- | --- | --- | --- | --- | --- |
| Separate | 8 / 16 | 4 / 9 | 18 | 12,756 | 32.06 s |
| Grouped | 11 / 16 | 6 / 9 | 9 | 8,625 | 23.90 s |
| Order reversed | 9 / 16 | 5 / 9 | 9 | 7,770 | 27.75 s |

The sensitivity check excludes seven uncertain reference labels. Separate requests also returned token scores. Grouped requests returned answers alone.

Grouping retained all eight previously correct answers and gained three, all for the weapon. Agreement rose from 4/8 to 7/8 on that attribute and stayed at 4/8 on the effect. The gains occurred at frames 40, 120 and 160. At frame 160 the correct answer was that the view was unclear. Reversing the order preserved only the gain at frame 40.

Agreement rose from 50% to 68.75% in the original order. Grouping saved nine calls, 4,131 tokens and 8.16 seconds of summed request time. Tokens fell 32.4% and summed time fell 25.5%. This single run also changed the requested output, so it cannot isolate the effect of grouping.

The archived effect prompt suggested a source. We retain its scores for reanalysis without inferring causation. Results for the weapon alone and the subset with clearer labels are available separately.

### 5.3   Exact reuse and computational cost

Comparing three successive samples uses the middle image twice. If the image, question, choices and model settings are identical, Eq. (3) permits reuse of that answer. The decision about the previous pair cannot be carried forward because the other image has changed.

We alternated order on 30 pairs using the local Qwen model, with each condition running first in 15 pairs. Recomputing used 60 calls, 25,888 tokens and 15.26 seconds. Exact reuse used 51 calls, 22,002 tokens and 13.22 seconds. The responses at all 60 positions and all 30 final choices agreed. Tokens fell 15.0% and cumulative local time fell 13.4%.

Timing includes lookup, inference, logging and selection. Common startup, warm-up and request construction are excluded. Some archived questions involve text. This test measures agreement under reuse. The original answers may contain errors.

### 5.4   Contradictory statements and open questions

A validator retained 68 of 87 observations from two responses on the development ad. Four of the remaining 19 began with a claim that could be checked independently in one image or two adjacent images. Extracting the first complete sentence recovered one record. Extracting independent clauses at semicolon boundaries recovered four. Passing the validator only makes a record available to check.

We altered one visible property in each of four statements while retaining the other details. The original and altered statements were submitted separately. A follow-up identified the object and attribute without suggesting an answer.

**Table 3. A single changed attribute in each of four statements**

| Frame and detail | Supported | Altered | Altered claim | Open response |
| --- | --- | --- | --- | --- |
| 40   Gun angle | Near vertical | Horizontal | Accepted | Up, slightly right |
| 60   Largest figure | Center | Far left | Rejected | Center |
| 110   Light | Upper left | Right | Accepted | Upper left |
| 150, 160   Dimming | Full scene | Upper half | Rejected | Around all cards |

The fourth column records whether the verifier accepted the altered statement. Open responses are condensed translations of the Chinese answers.

The model accepted all four original statements and two conflicting versions. When asked about visible details such as weapon orientation or light position without a proposed value, its four answers agreed with the image review. We wrote the follow-ups after inspecting errors, so they serve as diagnostic cases.

## 6   Object correspondence across frames

### 6.1   Separating identity from highlight state

In frame 150, card B is on the right. In frame 160 it moves to the center and gains a yellow border. In frame 170 a card on the right has a bright border, but that card is C. B has moved to the left and lost its border. A record that says only that a card was highlighted in each frame misses the switch.

![Icon positions and highlights in frames 150, 160 and 170](positions.png)

**Figure 1. Three observations of the same card panel.** Each row shows one frame. The horizontal axis gives icon centers in pixels. Gold rings indicate highlights and lines connect the same icon. Dashed vertical lines mark screen edges. A cropped card may have its center off screen. Letters are for evaluation only.

The border is the property we want to measure. Using it as the main identity feature could make two different highlighted cards look more similar than one card before and after it lights up. We match the interior patterns first and read the border state after assignment.

### 6.2   Controlled comparison of matching rules

For a single row, we sampled every five frames from 145 to 175. We compared the six adjacent pairs plus 150→160, 150→170 and 160→170. For multiple rows, we used frames 420, 450, 480, 570 and 600, comparing the four adjacent pairs plus 420→600. We excluded a lower-left slot at risk of subtitle occlusion. Both sequences came from the same ad, giving 36 source-icon decisions across 14 frame pairs.

Using supplied centers and radii in a 432 × 768 image, we sampled a square with half-width 0.75 times the icon radius on a 32 × 32 grid. Fixed comparison permits no shift. Local alignment allows up to three grid cells along each axis, or 49 positions. We discard shifts with fewer than 256 shared samples, remove appearance edges above 0.10 and apply Eq. (5).

The position baseline minimizes total displacement at maximum cardinality. Appearance alone minimizes total visual cost at the largest feasible cardinality. The joint rule selects the least displacement among visually similar solutions. All rules allow missing counterparts. Reference identities and border labels enter only when scoring the assignments.

### 6.3   Assignments at the original threshold

**Table 4. Correct identity assignments with the same supplied windows**

| Assignment rule | All sources | Both clear | Changed | Full pairs |
| --- | --- | --- | --- | --- |
| Position only | 28 / 36 | 23 / 28 | 8 / 12 | 11 / 14 |
| Fixed, appearance only | 34 / 36 | 26 / 28 | 12 / 12 | 12 / 14 |
| Fixed, spatial tie-break | 34 / 36 | 26 / 28 | 12 / 12 | 12 / 14 |
| Aligned, appearance only | 32 / 36 | 24 / 28 | 10 / 12 | 12 / 14 |
| Aligned, spatial tie-break | 36 / 36 | 28 / 28 | 12 / 12 | 14 / 14 |

All sources includes correct no-match decisions. Both clear and Changed count correct identities on subsets with readable borders and changed highlighting, respectively. Full pairs also require the correct set of arrivals. Several pairs share frames.

Fixed comparison with spatial disambiguation missed icon F twice, in 480→570 and 570→600. The appearance distances were 0.13858 and 0.10459. We introduced local alignment after inspecting those errors. Distances fell to 0.05608 and 0.05432, and all 34 original successes were retained. The border of F did not change. Both rules assigned all 12 actual highlight changes correctly.

Choosing by aligned appearance alone recovered F but swapped two similar blue icons twice, introducing four errors. For 450→480, the swapped solution cost 0.09449 and the correct solution cost 0.10045. The difference was only 0.00596. Spatial disambiguation retained the original assignments.

### 6.4   Sensitivity to the appearance threshold

**Table 5. Correct assignments out of 36 with the same spatial tie-break**

| Comparison | 0.08 | 0.10 | 0.12 | 0.14 (post hoc) |
| --- | --- | --- | --- | --- |
| Fixed | 32 | 34 | 35 | 36 |
| Aligned | 36 | 36 | 36 | 36 |

We added 0.14 after observing the error at 0.13858. At that threshold the fixed method also scored 36/36. On two supplementary pairs from the same ad, 157→167 and 465→585, fixed and aligned comparison achieved 5/6 and 6/6 at 0.10. Both achieved 6/6 at 0.14. These nearby frames provide no test of generalization to new layouts.

### 6.5   Automatic localization

On 24 images from the same ad, a single-row detector made no detections on 15 negative frames. It found 21 icons in nine positive frames. All 19 readable borders agreed with the reference. Two borders in frame 155 were unclear. The detector included a bright strip in the panel at frame 145. Ignoring leading strips below 1% of image height raised assignments from 22/24 to 24/24 across ten pairs. This repair used a known failure and overlaps the main sample.

## 7   Fact retention in the final report

The verifier gained three correct answers in Section 5.2. To check whether the report improved as well, we passed both sets of answers through the same description procedure with the same initial observations and scored the resulting texts against one checklist.

**Table 6. Coverage and costs from initial observation through final description**

| Checks | Complete | Partial | Omitted | Tokens | Summed time |
| --- | --- | --- | --- | --- | --- |
| Separate | 7 / 10 | 0 | 3 | 55,345 | 159.47 s |
| Grouped | 6 / 10 | 2 | 2 | 50,635 | 164.19 s |

Both paths include the shared initial observation of 31,217 tokens. Table 2 scores 16 attribute answers. Table 6 scores ten report details. There is no one-to-one mapping between these checklists.

### 7.1   One gain and two losses

Of the seven details fully reported after separate checks, five remained complete after grouping. The grouped report added the initial position of a blue-white crystal above and to the left of the character. It only partially covered two other details. Frame 150 required dimming, two cards and a highlight on the left. Frame 160 required the panel moving left and the original right card lighting up. Both reports omitted the same two other details.

One record combined a visible card transition with an uncertain judgment about the weapon. The validator flagged the entire record for review. That left the card transition without usable support. This is one traceable explanation. A single run cannot exclude generation variability or losses elsewhere.

### 7.2   Cost through report generation

The full grouped path used 4,710 fewer tokens, a reduction of 8.5%. Generating the description took 38.495 seconds instead of 25.610, more than absorbing the 8.163 seconds saved in verification. Summed time across the full path rose by 4.72 seconds, or 3.0%.

## 8   Discussion

### 8.1   When local gains fail to reach the report

Finding ads in which a highlight persists requires distinguishing them from ads in which the highlight switches cards. Reconstructing a shot list also requires identifying the card on each side of the transition. A score based only on individual answers misses the two lost details in Table 6. If retaining previously correct facts is a condition for deployment, the grouped path fails that condition on this clip.

### 8.2   Implications for production workflows

With fixed model settings, exact request reuse is a candidate for testing first. Combining questions changes context and requires its own control. If a record mixes a confirmed observation with an unresolved one, a useful next test is to retain a frame reference and a decision for each claim, then revisit only the uncertain claim.

For ad retrieval and shot-by-shot review, an analyst could trace a missing detail to initial observation, verification or writing. We measured neither labor savings nor downstream ad performance.

## 9   Limitations and further evaluation

This exploratory analysis uses archived records. Three clips contribute only their openings. The other experiments on attributes, icons and final reports share one development ad. Frame pairs overlap and icons recur. These samples cannot estimate whole-ad accuracy on unseen games. Events that occur entirely between sampled frames may escape observation.

AI assisted labeling and scoring. The effect question suggested a source. Follow-ups, alignment and the 0.14 threshold used known errors. Separate and grouped requests differed in output requirements. A follow-up should hold out ads and layouts, fix questions, output format and thresholds in advance, use two independent blinded reviewers and record wall-clock latency.

## 10   Conclusion

Recovering a change requires linking two states of the same object. Enumeration recovered some missing cues. Grouped verification saved work and gained three answers, yet the final report lost two previously complete details. A simpler threshold adjustment matched the two recoveries from local alignment. These comparisons support checking fact retention before choosing between workflows on cost.

**Data and assistance.** We release scored observations, icon distances, timing records and analysis code. Raw videos and private inference infrastructure are excluded, so the release cannot reproduce full inference from pixels. AI assisted annotation, scoring, code, analysis and writing.

## References

1. Zheyuan Zhang et al., [VideoAds for Fast-Paced Video Understanding](https://openaccess.thecvf.com/content/ICCV2025/papers/Zhang_VideoAds_for_Fast-Paced_Video_Understanding_ICCV_2025_paper.pdf), ICCV, 2025.

2. Kyuho Lee et al., [NOAH: Benchmarking Narrative Prior driven Hallucination and Omission in Video Large Language Models](https://arxiv.org/abs/2511.06475), arXiv:2511.06475, 2025.

3. Hao Shi et al., [OACap: Caption-Guided Active Observation for Detailed Video Captioning](https://arxiv.org/abs/2610.29327), arXiv:2610.29327, 2026.

4. Nicolai Wojke, Alex Bewley, and Dietrich Paulus, [Simple Online and Realtime Tracking with a Deep Association Metric](https://arxiv.org/abs/1703.07402), arXiv:1703.07402, 2017.

[Experiment records](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding) · [Reproduction code](https://github.com/REDLIUSIKE/game-ad-video-understanding)
