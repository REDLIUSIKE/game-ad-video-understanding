# Game Ad Video Understanding

**Fine-Grained Factual Recognition and Narrative Bias Correction in Video Ads for Game User Acquisition**

**游戏买量广告视频的细粒度事实识别与叙事偏差纠正**

[中文全文](paper-zh.md) · [中文 PDF](paper-zh.pdf) · [Read in English](paper-en.md) · [English PDF](paper-en.pdf) · [14 个变化逐项对照 / Event records](event_trace.csv) · [Data guide](DATA.md) · [Hugging Face dataset](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding)

Heng Liu · Independent Researcher, Chengdu, China · Research manuscript v17 · December 2026 · Not peer reviewed

## What changes did the model describe correctly?

A person lies in bed, then sits up. In another clip, a red pen moves from the right side of the picture to the upper left. We asked a vision-language model to describe each sampled frame before writing a summary. Does listing objects and states help it tell us what changed?

With free captions, the model continued to describe the person as lying down. With itemized notes it recorded the new posture, and the summary described the person sitting up. The pen tells a different story. Both locations appeared in the notes, yet the summary left out the destination.

## 逐张列出对象和状态，能让模型把变化说清楚吗？

游戏广告里，一个人从床上坐起来，一支红笔从画面右侧移到左上角。我们把相同的采样图分别交给同一个模型，让它自由描述，或自己逐项列出看到的对象、位置和状态。随后，模型只读自己的记录，再讲一遍发生了什么。

**人物起身写对了，红笔移到了哪里却漏了。** 这两个例子的区别在于，前者需要补看人物后来的姿势，后者在记录里已经有了起点和终点。论文第 5 节把两条记录和最终描述放在一起，附录 A 列出全部 14 处变化。

| 核对内容 / Outcome | 原做法 / Baseline | 改动后 / Variant |
| --- | --- | --- |
| 三段广告的首轮记录有前后两个状态 / Both states recorded | 自由描述 0/14 | 逐项枚举 2/14 |
| 按时间整理后完整写出变化 / Complete events in chronological summaries | 自由描述 0/14 | 逐项枚举 1/14 |
| 第四条广告的属性答案符合暂定参照 / Attribute agreement | 逐题问 8/16 | 同图合问 11/16 |
| 第四条广告最终描述中写全的事实 / Complete facts in the final report | 逐题问 7/10 | 同图合问 6/10 |

前三段广告按时间整理时，总词元从 12,292 增至 19,135。第四条广告在复核环节合并提问，词元减少 32.4%，累计请求时间减少 25.5%。算上观察和成稿，词元减少 8.5%，累计请求时间增加 3.0%。每行的评价对象不同，不能合算成一个准确率。

The main comparison used [Qwen3-VL-2B-Instruct](https://huggingface.co/Qwen/Qwen3-VL-2B-Instruct) on 18 sampled images from three ad openings. Itemization used more tokens and two of three chronological reports hit the output limit. In the separate [DeepSeek](https://huggingface.co/deepseek-ai) Flash comparison, grouping questions saved 32.4% of verification tokens. Across the full workflow it saved 8.5% of tokens, while summed request time rose 3.0%. The small sample and AI-assisted labels limit what can be inferred about other ads.

## 亮着的还是同一张卡吗？ / Did the same card stay highlighted?

![Three frames of moving game cards. The gold ring moves from A to B to C.](positions.png)

第 160 帧亮的是 B，第 170 帧亮的是 C。根据图案把同一张卡连起来，才能看出高亮换了对象。示意图根据标注位置绘制。第 7 节给出比较方法、失败案例和调整阈值后的结果。

In this schematic, each line follows the same icon. A gold ring marks a highlight. Following only the closest position would mistake a switch from B to C for a persistent highlight.

## 核对原始记录 / Check the results

[Paired comparisons](overview.csv) · [Event records](event_trace.csv) · [Caption costs](caption_costs.csv) · [Icon assignments](matches.csv) · [Data dictionary](DATA.md) · [File checksums](SHA256SUMS)

Run the following commands from a local copy with Python 3.9 or later. The scripts use the standard library. They recalculate the tables from archived records. The release omits source video, full model logs and the private execution environment.

```sh
python audit_events.py --check
python reproduce.py
python build_matches.py --check
python build_overview.py --check
```

[Source dataset DOI 10.57967/hf/12639](https://doi.org/10.57967/hf/12639) · [Citation metadata](CITATION.cff)

DOI 标识配套数据集。论文是公开研究稿，尚未经过同行评审。The DOI identifies the source dataset. Please refer to the manuscript by title and version.
