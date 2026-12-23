# 鱼竿的去向为什么没写进成稿？ / Where the observation went missing

[中文原稿 §6.3](../paper-zh.md) · [English paper](../paper-en.md) · [原片 / Film](source.mp4) · [写稿前的记录 / Writer input](C-notes.txt) · [成稿 / Report C](C.txt) · [43 项核对表](zh.md)

<p align="center"><img src="f0060.jpg" width="156" alt="2.00 s, the man in black holds the rod" /> <img src="f0110.jpg" width="156" alt="3.67 s, the man in black walks away as the man in red approaches" /> <img src="f0120.jpg" width="156" alt="4.00 s, the man in red places the blue egg" /> <img src="f0130.jpg" width="156" alt="4.33 s, the woman brings the hammer down" /></p>

从左到右是第 60、110、120、130 帧。穿黑背心的男子拿着鱼竿转身离开。穿红背心的男子捧着蓝色的蛋上前，红发女子再次挥锤。

第 5 项最容易核对。模型第一遍已经描述了黑背心男子拿着鱼竿离开，还标明第 50 帧和第 110 帧。程序检查这类动作时，除了起止帧，还要求另填一栏说明判断依据。这一栏为空，动作描述就被替换成了“待核”提示。写稿时，模型只看到了替换后的这一条记录，以及其他相关记录，最后只写到鱼竿出现在男子头顶，没交代他带着鱼竿离开。

下面是看过结果后追查的四条记录。每条都标明了起止帧，单列的判断依据都为空。表内保留模型原话，便于对照写稿前后的信息。第一遍的文字也可能有误。仅凭这次追查，无法知道如果保留它们，成稿最终能多写全几项。

The four images show frames 60, 110, 120 and 130. The man in black leaves with the rod. The man in red steps forward with a blue egg, and the woman swings again. In the follow-up audit below, the observer had cited both endpoints for four interaction records but left a separate evidence field blank. Validation replaced each description with an uncertainty notice before writing. The original Chinese wording preserves possible errors by the model. The audit identifies where text was lost. Recovering the text would not guarantee that the final report would cover each event.

| 事件 / Item | 原帧 / Frames | 首轮原话 / Initial observation | 写稿收到的对应记录 / Input to writer |
| --- | --- | --- | --- |
| 3 | 20–30 | 20帧女子把大锤高举过肩，锤头在画面右上、粉色光球直立在台座上；30帧她俯身向前挥落，锤头到达原粉色光球与台座所在位置，接触处爆出蓝白色强光。 | 0.667–1.033s T6 红发女子、大锤与粉色光球 待核 这项细节缺少可定位的画面依据。 |
| 5 | 50–110 | 50帧金色鱼竿带绕线轮横浮在黑色背心男子头顶；60至90帧他双手把鱼竿横持在胸腹前，竿尖朝画面左侧；100帧转身，110帧背向镜头向左后方走，金色竿身随之移到画面左缘并被裁切。 | 1.667–3.7s T12 金色带轮长竿 待核 这项细节缺少可定位的画面依据。 |
| 6 | 110–120 | 110帧红色无袖男子双手在胸腹前捧着青蓝色发光椭圆体走到台前；120帧他将其放到台座上，红发女子同时把大锤举过头顶。 | 3.667–4.033s T13 红色无袖男子与青蓝色发光椭圆体 待核 这项细节缺少可定位的画面依据。 |
| 7 | 120–130 | 120帧女子在台右侧双手把大锤举到右上方，青蓝色光球已落到台面；130帧她俯身向下砸，锤头与光球所在台面处被灰白色烟尘包围。 | 4–4.367s T15 红发女子、大锤与青蓝色光球 待核 这项细节缺少可定位的画面依据。 |

| Item | What the first pass recorded | What the final report left out |
| --- | --- | --- |
| 3 | The woman raises the hammer and swings it toward the pink egg. | The downward swing. |
| 5 | The man in black takes the rod, turns and leaves. | His departure with the rod. |
| 6 | The man in red steps forward with the blue egg and places it on the counter. | His arrival with the egg. |
| 7 | The woman swings the hammer toward the blue egg. | The swing before the bottle appears. |

另有一处退步发生在第 35 项。C 写了屋顶的植物，却没交代上层新出现的白色舱体。现有证据不足以把它归为同一个原因。

The fifth loss relative to B was item 35. C described the rooftop plants but omitted the new white upper cabin. We have no basis for assigning it to the same cause.
