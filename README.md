# Game Ad Video Understanding

**Fine-Grained Factual Recognition and Narrative Bias Correction in Video Ads for Game User Acquisition**  
Heng Liu · Independent Researcher · Chengdu, China · Research manuscript v14 · December 2026

[Read the paper](paper-en.pdf) · [中文论文](paper-zh.pdf) · [中文介绍](#中文介绍) · [Hugging Face dataset](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding) · [Data dictionary](DATA.md)

A model can correctly describe the highlight in two frames and still assign it to the wrong card. We ask what the initial record preserved, whether a verifier can reject a conflicting detail, and how to keep a changing state attached to the right object.

## One transition, two possible accounts

| Displayed frame | Highlighted icon | Location of icon B | Border of B |
| --- | --- | --- | --- |
| 150 | A | Right | Off |
| 160 | B | Center | On |
| 170 | C | Left | Off |

From frame 160 to 170, a position-only assignment connects B to C. Both have bright borders in their respective frames, so that assignment suggests the highlight persisted. Matching the same icon shows that B lost its highlight. See [the three observations](paper-en.pdf#page=5) and the rows for frames 160 and 170 in [the assignment table](matches.csv).

## What we measured

| Question | Evidence | Limit |
| --- | --- | --- |
| Did the description retain both states? | On 14 changes from three ad openings, object-by-object enumeration preserved the four cues in free captions and added four later states. Only two changes had both cues. | Both text-only summaries recovered the same one event. |
| Can a verifier distinguish opposite attributes? | It accepted four supported claims and two of four altered claims. | The four follow-up questions were written after seeing the errors. |
| Did alignment correct identity assignments? | Given icon windows at a distance threshold of 0.10, the fixed spatial baseline got 34/36. With alignment it got 36/36. | Both already matched all 12 changes in highlight. At a post-hoc threshold of 0.14 the baseline also got 36/36. |

The two corrections concern the same icon in two pairs sharing frame 570. These observations are dependent. The study uses AI-assisted labels without independent human validation. It does not estimate the accuracy of whole-ad narratives or performance on unseen games.

## Reproduce the analysis

Download this repository and run the following from its root with Python 3.9 or later. No packages, network connection or inference service are required.

```bash
python reproduce.py
python build_matches.py --check
```

The first command recomputes the paper tables from archived labels and distances. Compare its output with [expected.txt](expected.txt). The second reconstructs all 42 assignment rows and checks them against [matches.csv](matches.csv). Filter by `cohort = main` for the 36 main decisions. The six additional decisions are from the same ad.

The [dataset card](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding) organizes these records into separate configurations. The [file checksums](SHA256SUMS) identify the shared version on both platforms. Raw videos, credentials, private inference infrastructure and proprietary knowledge bases are excluded.

## 中文介绍

**《游戏买量广告视频的细粒度事实识别与叙事偏差纠正》**  
刘恒 · 独立研究者 · 中国成都

游戏买量素材自动拆解需要认清每一张采样图里的对象和状态，再把同一对象的变化连起来。以第 160 帧和第 170 帧为例，两张画面都有卡片高亮。如果只看位置，原卡片会被误记为持续高亮。跟随它的图案才能看清，它已经移到左边，黄边也消失了。

研究按变化事件、可见属性和跨帧对象分别核对。首次观察不预设对象清单，字幕与数值识别单独处理。逐项报告新增正确、原有正确项丢失和不可判情形，避免总分掩盖改错。

[中文稿](paper-zh.pdf) · [逐项核对表](matches.csv) · [复算说明](DATA.md) · [配套数据集](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding)

目前是探索性研究，尚无独立人工盲评。给定位置时找回的两个对应都来自同一图标，不能据此断言整条广告理解准确率提高。

## Citation

Liu, Heng. 2026. *Fine-Grained Factual Recognition and Narrative Bias Correction in Video Ads for Game User Acquisition.* Research manuscript, v14. See [CITATION.cff](CITATION.cff).
