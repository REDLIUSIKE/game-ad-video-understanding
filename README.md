# Game Ad Video Understanding

**Fine-Grained Factual Recognition and Narrative Bias Correction in Video Ads for Game User Acquisition**

游戏买量广告视频的细粒度事实识别与叙事偏差纠正

[Read the paper](paper-en.md) · [中文全文](paper-zh.md) · [English PDF](paper-en.pdf) · [中文 PDF](paper-zh.pdf) · [Paired results](overview.csv) · [Reproduction guide](DATA.md) · [Hugging Face dataset](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding)

Heng Liu, Independent Researcher, Chengdu, China

Research manuscript v16, December 2026. This exploratory study has not been peer reviewed.

**What happens between seeing a detail and reporting it correctly?** A game ad can cut from a live actor to combat and a reward screen in seconds. A model may misread an object, lose track of it as the interface moves, or drop a verified detail while writing the final account. We trace a claim back to the frames that support it and check which facts survive each step.

**这篇论文研究什么？** 游戏买量广告常把真人剧情、战斗和奖励界面剪在一起。道具会突然变形，人物可能被特效遮住。同一位置上的卡片换了，模型却可能写成“原来的卡片一直亮着”。我们研究怎样让模型认准每张采样画面中的对象和状态，跨帧找回同一对象，并把看对的细节完整写进报告。

## The main finding · 主要发现

In one development ad, asking two questions about the same image together preserved all eight previously correct attribute answers and added three. The final report told a different story. It gained one complete detail and lost two that had been complete before.

**复核多答对了 3 项，最终描述却少写全了 1 项。** 两个阶段检查的内容不同。前者核对 16 个属性答案，后者逐项检查 10 条报告事实。我们的对照表分别标出新增和丢失，让读者可以回查每一项。

| Stage on the same ad | Separate questions | Grouped questions | Tokens | Sum of request durations |
| --- | ---: | ---: | ---: | ---: |
| [Attribute checks](attributes.csv) | 8/16 | 11/16 | −32.4% | −25.5% |
| [Complete facts in the report](reports.csv) | 7/10 | 6/10 | −8.5% | +3.0% |

The first row covers verification. The second includes initial observation, verification and writing. Some [requests](requests.csv) overlapped. Their summed durations differ from user waiting time. Separate questions also requested token scores, so the comparison cannot isolate the effect of grouping.

## Following the same object · 认回同一张卡片

![Three observations of moving game cards. B moves left and loses its highlight as C lights up.](positions.png)

**Frame 160 → 170.** The bright border moves from card B to card C. Tracking the interior pattern shows that B moved left and lost its highlight. A position-based match links B to C and makes the highlight look continuous. [Inspect the assignments](matches.csv) or read [Section 6](paper-en.md).

第 160 帧亮着的是中央的 B。到第 170 帧，B 已经移到左侧，黄边也消失了。此时亮着的是右侧的 C。两帧都说“有卡片高亮”并没有说错，却漏掉了高亮发生切换。

At the original 0.10 threshold, local alignment with a spatial tie-break recovered two of 36 identity assignments. Both involved icon F in pairs sharing frame 570. Neither involved a highlight change. After inspecting the errors, raising the fixed method’s threshold to 0.14 also yielded 36/36. The example above illustrates the task. The two recovered links are separate cases.

## Method and evidence · 方法与证据

1. **Describe each sampled frame.** The model lists objects and states without a preset inventory. Across three ad openings, enumeration retained four additional state cues. One more change reached the final report in full. [14 visual changes](events.csv)
2. **Recheck visible properties.** A verifier accepted all four supported descriptions and two of four altered versions. Four open questions, written after the errors were known, recovered the reviewed values. [Contradictory claims](checks.csv)
3. **Match before linking states.** Compare the visible parts of each icon, then use displacement to distinguish similar candidates. Read the changing border only after establishing identity. [Matching inputs](distances.csv)
4. **Audit what reaches the report.** Count complete facts gained and lost on the same items. Check the cost of the entire workflow before choosing a cheaper step. [Six paired comparisons](overview.csv)

三条广告开场各抽取 6 张画面，模型逐张自主枚举。另一条开发广告用于属性核验、卡片对应与报告复查。文字和数值依赖项单列。样本来自少数广告，部分画面重复使用，标注由 AI 辅助完成，尚无独立人工盲评。现有结果不能推断新游戏上的整片准确率，也没有测量投放回报。

## Models and exact reuse

We used [Qwen3-VL-2B-Instruct](https://huggingface.co/Qwen/Qwen3-VL-2B-Instruct) from [Qwen](https://huggingface.co/Qwen) locally for the initial description experiment and a separate reuse test. [DeepSeek](https://huggingface.co/deepseek-ai) Flash handled the verification and report comparison. Each comparison holds the model fixed.

Reusing identical requests reduced local calls from 60 to 51. All 30 paired decisions agreed, with 15.0% fewer tokens and 13.4% less cumulative local time. Agreement measures reproducibility of the choices. This test includes reading-dependent questions and does not establish their correctness. [Local trial records](reuse.csv)

## Reproduce the analysis · 复算

Run these commands from the repository root with Python 3.9 or later. They use the standard library. No model download or API key is needed.

```bash
python reproduce.py
python build_matches.py --check
python build_overview.py --check
```

Compare the first output with [expected.txt](expected.txt). The next two commands verify the 42 icon decisions and the six summary comparisons. [DATA.md](DATA.md) defines each unit and maps the records to the manuscript tables. The raw videos, private prompts and inference infrastructure are excluded. These files reproduce the analysis from archived observations.

第一条命令复算论文中的统计结果，后两条逐项检查图标对应表和汇总表。只读复算无需联网。每个表的统计单位不同，不能把行数相加当作视频数。

[File checksums](SHA256SUMS) · [Inspect the 42 icon decisions](https://huggingface.co/datasets/RedLiuSiKe/game-ad-video-understanding/viewer/matches/observations)

## Citation

Liu, Heng. 2026. *Fine-Grained Factual Recognition and Narrative Bias Correction in Video Ads for Game User Acquisition*. Exploratory research manuscript, v16. [Citation metadata](https://github.com/REDLIUSIKE/game-ad-video-understanding/blob/main/CITATION.cff).
