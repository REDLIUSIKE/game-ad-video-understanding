# Game Ad Video Understanding

**Optimizing Multimodal Large Language Model Inference for Game Advertising Video Understanding**

**面向游戏买量广告视频理解的多模态大模型推理优化方法研究**

[中文全文](paper-zh.md) · [中文 PDF](paper-zh.pdf) · [English text](paper-en.md) · [English PDF](paper-en.pdf) · [调用开销 / API costs](inference_costs.csv) · [复算说明 / Data guide](DATA.md) · [Hugging Face dataset](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding)

Heng Liu · Independent Researcher, Chengdu, China · Research manuscript v18 · December 2026 · Not peer reviewed

## 实验回放 / Watch the experiments

**[查看研究过程 / Study walkthrough](PROCESS.md)** · **[下载交互回放 / Download offline replay](https://github.com/REDLIUSIKE/game-ad-video-understanding/raw/main/examples/Game-Ad-Study-Replay.zip)** · [逐图回答 / Frame replies](examples/observations.csv) · [最终描述 / Reports](examples/summaries.csv)

点击画面打开视频。先看 T1 第 30 和 50 帧。人物已经坐起来了，为什么一份描述还写着“蜷缩着”？下载回放包，解压后打开 HTML，就能对照原帧、模型回答和最后的评分。

| [▶ T1 · 人物起身](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/videos/T1.mp4) | [▶ T2 · 战斗特效](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/videos/T2.mp4) | [▶ T3 · 红笔移动](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/videos/T3.mp4) | [▶ T4a · 高亮切换](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/videos/T4a.mp4) | [▶ T4b · 多排图标](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/videos/T4b.mp4) |
| --- | --- | --- | --- | --- |
| [![Posture](examples/frames/T1-050.jpg)](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/videos/T1.mp4) | [![Effects](examples/frames/T2-020.jpg)](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/videos/T2.mp4) | [![Red pen](examples/frames/T3-010.jpg)](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/videos/T3.mp4) | [![Highlight](examples/frames/T4-160.jpg)](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/videos/T4a.mp4) | [![Icon grid](examples/frames/T4-450.jpg)](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/resolve/main/examples/videos/T4b.mp4) |

Select a still to open one of five silent excerpts from four ads. The bilingual replay pairs the images with the archived responses and ratings. Extract the ZIP and open the HTML file offline. T4a and T4b show different portions of one ad.

## Can fewer API calls preserve the facts in a game ad?

Imagine a row of cards sliding across the screen. One card is highlighted before the move and one after. Did the same card stay lit? A model can answer both frame-level questions correctly yet describe the switch incorrectly.

We study what a developer can change without fine-tuning a multimodal model. Each comparison holds the model fixed and changes the way the application records a frame, combines questions or handles an identical request.

## 不微调模型，怎样调用 API 才能把广告里的变化说清楚？

在一条游戏广告中，我们让模型针对同一张局部图分别回答两道题，再把两道题放进一次请求。加上最初看图和最后写作，调用从 **20 次降到 11 次**。复核多答对 3 项，成稿却少写全 1 项。翻回原记录看，复核改善的是持械状态，成稿丢掉的是两处卡片变化。

论文把同一批事实逐项配对，检查哪些变化写对了，哪些只在中间记录里出现过，哪些在写作时丢失。以下三个实验分别回答三个问题。

| 调用策略 / API policy | 对照结果 / Paired result | 证据 / Records |
| --- | --- | --- |
| 逐图自主枚举 / Itemize each frame | 14 处变化中，前后状态均有记录的从 0 处增至 2 处，最终写全 1 处。按时间整理时，词元从 12,292 增至 19,135。 | [逐项记录](event_trace.csv) |
| 同图合问 / Group questions | 复核符合参照的从 8/16 增至 11/16。成稿写全的事实从 7/10 降至 6/10。全程词元少 8.5%，累计请求时间多 3.0%。 | [成稿核对](reports.csv) |
| 原样复用 / Reuse exact requests | 30 对判断的调用从 60 次降至 51 次，词元少 15.0%，本机累计用时少 13.4%。所有选择保持一致，未独立评判答案对错。 | [配对记录](reuse.csv) |

On 18 sampled frames from three ad openings, [Qwen3-VL-2B-Instruct](https://huggingface.co/Qwen/Qwen3-VL-2B-Instruct) recorded both states of two changes after itemization. Only one was fully described. On a fourth ad, [DeepSeek](https://huggingface.co/deepseek-ai) Flash used 20 calls with separate checks and 11 with grouped checks. Verification tokens fell 32.4%. Across the whole process, tokens fell 8.5% and summed request time rose 3.0%. The report retained five previously complete facts, gained one and lost two. A separate local Qwen test saved nine calls by reusing exact requests while preserving all 30 choices.

These small, AI-assisted comparisons test individual changes. They cannot establish that a full staged workflow outperforms one direct call on the same video.

## 亮着的还是同一张卡吗？ / Did the same card stay highlighted?

![The gold ring moves from A to B to C as the cards slide left.](positions.png)

第 160 帧亮的是 B，第 170 帧亮的是 C。连线跟随卡片图案，金边表示高亮。附录 B 说明如何分开核对卡片身份与高亮状态。示意图据标注位置绘制。

The lines follow the same interior pattern across frames. Gold rings show the changing highlight. Appendix B analyzes this example separately from the API experiments.

## Reproduce the comparisons / 复算

[Calls and tokens](inference_costs.csv) · [Paired facts](overview.csv) · [Event evidence](events.csv) · [Data dictionary](DATA.md) · [Checksums](SHA256SUMS)

Run in a local copy using Python 3.9 or later. These scripts use the standard library and make no inference requests.

```sh
python check_examples.py
python audit_calls.py --check
python audit_events.py --check
python reproduce.py
python build_matches.py --check
python build_overview.py --check
```

五段静音片段、49 张归档帧和 9 张局部图已获准公开，素材权利归各自权利人。完整广告及企业内部日志未公开。各实验使用不同样本和判据，不能合成一个准确率。

[Source dataset DOI 10.57967/hf/12639](https://doi.org/10.57967/hf/12639) · [Citation metadata](CITATION.cff)

The DOI identifies the source dataset. 该 DOI 标识配套数据集。论文为公开研究稿，尚未经过同行评审。
