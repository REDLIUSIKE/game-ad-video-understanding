# One ad from the first hammer swing to the dive

[Watch the original](source.mp4) · [Event decisions](events.csv) · [Call records](calls.csv) · [Tool requests](tools.csv) · [Totals](summary.csv) · [Audit script](audit.py)

The video is a deliberately chosen development example. It has 2,195 displayed frames at 30 fps (720 × 1280). Frame numbers start at zero. Its visual track lasts 73.17 s. The audio track runs slightly longer. Tested pictures were 432 × 768 JPEGs. The original and selected test pictures are shared with permission for this case. The media belong to their respective rights holders. The release grants no separate license for onward reuse.

## Read the actual reports

| Run | What changed | Model output in Chinese |
| --- | --- | --- |
| A | Isolated Harness with a single read-only tool. The model chose when to look again. | [Report](A.txt) |
| B | Fixed schedule and ordinary notes on each batch. | [Notes](B-notes.txt) · [Report](B.txt) |
| C | Fixed schedule, enterprise observation and boundary nodes, then the shared writer. | [Records passed to the writer](C-notes.txt) · [Report](C.txt) |
| C2 | Exploratory change-only notes after seeing A, B and C. Same base pictures as B, no second pass at boundaries. | [Notes](C2-notes.txt) · [Report](C2.txt) |

All answers are model output. Treat them as evidence about the runs, including their errors. They are not descriptions endorsed by the author. No transcription, inferred motive or off-screen cause was scored. The raw model can still mention text.

### Developer workflow and experimental schedule

[Full workflow](../PROCESS.md) · [Recorded batch timings](schedule.csv) · [Timing chart](timing.png) · [Reconstruct the timings](schedule.py)

The development workflow takes one image every ten frames, up to 29 images per batch. Observation and boundary review share 29 task slots. In a check with the source timestamps, all eight ready tasks could start together. We simulated the completions of batches 4 and 5 first. Their review then started before other batches finished. This check did not call the model.

B, C and C2 used a separate scheduler with a three-call limit. Each first pass reached three in flight. Their image indices match the development sampling plan. In C, reviews began after all eight initial calls had returned. A second check at the fourth join, around frames 1,150 and 1,160, examined the hands at the handlebars. This accounts for eight review calls over seven joins. All elapsed times in the study come from those recorded runs. No end-to-end time was measured for the development workflow.

### Method and limits

The standard enterprise chat routes the attached clip and the bare request to a full workflow. That would mix conditions. We disabled this route for the comparison and used isolated native Harness sessions on the same enterprise DeepSeek Flash route, with temperature zero and low reasoning effort. The only model-selectable tool in the first step was a read-only video viewer implemented for the experiment. It accepted times or a range and a stride. The file name was neutral. No archive, search, label list, earlier analysis or event checklist was available. The viewer delivered sampled images to the model.

- A received “拆一下这条片子” and file metadata. The tool returned at most 29 pictures per invocation. A requested another page when needed. We allowed 220 returned pictures and 12 rounds of tool requests, with the latest 50 images kept in the model context. The last tool result announced the limit and requested the report. Removals of older images may matter. A asks for an unconstrained breakdown. B, C and C2 explicitly ask for a visual chronology. The contrast therefore also measures the output brief.
- B received “拆一下这条片子。请从第0帧开始，每10帧抽一张，按顺序看到片尾再拆解。” The tool selected the requested spacing. The program enforced the same sampling interval and eight batches. Each page had the time list and “请拆一下这一段片子。” Up to three model requests were in flight. Seven pages contain 29 pictures each and the last contains 17. C and C2 used the same grid. The grouping of pages was verified by image hashes, independent of dispatch order.
- C added “使用工作流的画面核验规则。” Its structured observer identified local subjects, visible states, intervals, uncertainty and witnesses. The program checked references and missing images. It sent adjacent evidence through the actual visual boundary reviewer, then merged the event records and supplied a time-ordered projection to the writer. The seven joins used eight calls. The review added 78 image occurrences from the original grid. It included no sound or business retrieval. The application did not find a repeat eligible for reuse. Private prompts and internal implementation are excluded.
- C2 used the same scheduling and writer as B. Within a batch, inspect each image independently, record the initial state, then write only changes with subject, prior and new state. Keep short appearances, background changes and reappearances. Break continuity on cuts, occlusion or doubtful identity. When the middle is obscured describe each visible side. The model applies these instructions in language. No pixel comparison or exact set subtraction runs on its output. This was an exploratory rerun designed after reading the main results.
- The shared final instruction was “拆一下这条片子。以下是全片按原片时码分批观察的画面记录。请根据记录按时间顺序写出完整的画面拆解，保留具体动作、物件和变化。不要写拍摄或投放建议。” Only notes from the current condition were provided.

### How to audit a claim

Run `python case/audit.py` from the repository root. It validates the movie checksum, frame grid, number of calls, token totals, time accounting, outcome counts and gains and losses by event. It cannot verify the judgments themselves. The table below includes the full visual reference, and [events.csv](events.csv) gives the minimum target and interpretive notes. The event list was fixed from sampled images before reading the scored final reports. Reference annotation and subsequent scoring used the same AI assistant. Conditions were visible during scoring. The targets and notes clarify the decisions after inspection. No independent human panel reviewed them.

F means that the report conveys the required actor or object and the visible transition. P is relevant but incomplete. X contradicts the target. M omits it. Distinctive clothing can identify people. The descriptions of the scene in the reference help locate the event. Timestamps are navigation aids. Subsecond offsets, wording, unrelated extra claims and the number of sentences were not scored. F counts measure coverage of these targets only. The case does not estimate factual precision across all statements. Nearby events share frames.

In the original events.csv notes, L refers to the exploratory run labeled C2 in this paper. In calls.csv, each row is a dispatched model call. The service total includes reported cached input where applicable. The cached field refers to provider accounting. Application-level reuse is a separate decision to skip a call. The duration column is the locally measured request duration in milliseconds. The active time is the length of the union of the request intervals. It excludes idle gaps, manual inspection, offline preparation and tool-only time. Summed durations count overlap twice. Neither quantity represents end-to-end user latency or a bill. Tool arguments record requests. Image indices in the call table show the pictures actually delivered to the model, including context repeated across turns.

## Four observations before and after validation

[Trace the four records](trace.md) from the structured observer into the notes supplied to the writer. This is a retrospective inspection of existing records. No event scores have changed.

## All reference events

| ID | Seconds | Visible event | A | B | C | C2 |
|---|---|---|---|---|---|---|
|1|0–0.67|People queue on a wooden pier with glowing eggs of different colors.|P|F|F|F|
|2|0–0.67|The man in a dark tank top puts a pink egg on the counter.|M|P|P|F|
|3|0.33–1.33|The red-haired woman raises a heavy hammer and swings it down toward the pink egg.|P|F|P|F|
|4|1–1.67|A blue flash at the strike is followed by a long gold rod.|M|F|F|F|
|5|1.67–3.67|The man in the dark tank top walks away with a gold fishing rod.|M|F|P|F|
|6|3.33–4.33|A man in red steps up next with a blue egg.|P|F|P|F|
|7|4–5.33|After the second swing, a funnel-topped bottle appears on the counter.|P|F|P|F|
|8|6.33–7.67|The man in red takes the device and runs to a motorcycle.|P|F|F|F|
|9|7.33–8.33|The motorcycle rides away from the pier on blue pontoons.|P|F|F|F|
|10|8.33–9.33|In front view the rider holds up the bottle while steering with his other hand.|M|P|P|P|
|11|9.67–10.67|The pontoon bike approaches the ramp of an offshore building.|M|F|F|F|
|12|11–12.67|A burst of fire at the hopper beside the bearded man gives way to a tank device.|P|F|F|F|
|13|13.33–15.33|A dark-haired woman hands the bearded man a large transparent tank and he leaves with it.|M|F|F|F|
|14|15.33–16.33|The man in red puts the earlier bottle device and another item into the hopper.|F|F|F|P|
|15|16.33–17.67|A striped fish appears above the hopper and the man in red reaches for it.|P|F|F|F|
|16|18–20.67|He leaves with the fish and is still holding it while riding.|M|F|F|F|
|17|21–21.67|The bike approaches a different shack with a purple sign and steps.|P|F|F|F|
|18|22–23|A customer places a red lobster on a tabletop scale.|P|P|F|F|
|19|23.33–24.67|A woman aims a handheld device and the lobster on the scale lights up in several colors.|P|F|F|F|
|20|25.67–27.67|The woman returns the red lobster and the customer carries it away.|M|F|F|F|
|21|27.67–28.33|The man in red puts his fish on the same scale next.|P|F|F|F|
|22|28.33–29.33|The fish glows blue and then returns to its pale striped appearance.|P|P|X|P|
|23|30–32.33|The man gestures and the woman points to one side.|M|F|F|F|
|24|32.67–33.67|He retrieves the fish from the scale and runs off with it.|M|F|F|F|
|25|34–35.33|He gets back on the pontoon bike and holds up the fish as he comes toward the camera.|M|F|F|F|
|26|35.33–36.33|The realistic rider in red cuts to a drawn bald rider in a floral top.|P|F|F|F|
|27|35.67–37.33|The luggage-laden vehicle gives way to a nearly bare tricycle.|P|P|F|F|
|28|37.33–39.33|A wooden deck extends behind the rider and gains a fire, mattress and canopy in order.|P|P|P|F|
|29|40–41.33|The covered platform folds down to a four-tire chassis.|P|F|F|F|
|30|41.33–43.33|Railings rise around the vehicle and fabric and supplies appear inside.|M|F|F|F|
|31|43.33–44.33|The tall cage disappears and a green truck cab takes shape.|P|F|F|F|
|32|44.67–46.67|A pig appears at the front of the green truck and an upstairs bed appears at the rear.|P|F|F|F|
|33|47.67–50.67|The truck gets an enclosed cab and several rooms stack above it.|P|P|P|P|
|34|51–53.33|Wheels give way to tracks and a yellow cabin appears above them.|P|F|F|F|
|35|53.33–54.67|A white trailer-like cabin appears upstairs with plants on the roof.|P|F|P|F|
|36|55.33–57.67|The tracked base gives way to red crab legs and two claws, then the cabin turns red.|M|F|F|F|
|37|58.67–60|The red crab legs give way to gray octopus-like tentacles.|M|F|F|F|
|38|61–62.67|Lit rooms and a glass greenhouse take shape over the tentacles.|M|F|F|F|
|39|63–64.67|The tentacles disappear as a mechanical fish with a toothed mouth carries buildings on its back.|M|P|F|F|
|40|66.67–68|The fish head and fins give way to a turtle with flippers and a glass-covered shell.|M|P|F|F|
|41|68–70.33|Twin towers rise on the turtle’s back with a bridge between them.|M|F|F|F|
|42|70.33–71.33|The turtle turns upright and folds into a round multi-level pod.|M|F|F|F|
|43|71.67–73|The pod submerges and long tubes extend along its lower sides.|M|F|F|F|
