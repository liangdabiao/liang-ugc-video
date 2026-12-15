# 案例 1：假发带货（HappyWan 夸张表演版）

**目标**：一条竖版口播 UGC，年轻黑人女性举着一顶黑色蕾丝假发，用夸张到搞笑的表情吐槽朋友发际线。

**选型理由**：要「表演夸张」，所以走 HappyWan 而不是 MiniMax-H3——HappyWan 的大表情幅度明显更大（实测见下方 18 帧）。

**成本**：即梦生图 3 张 ≈ 12 积分；HappyWan 480p / 6 秒 = **157.38 积分**。

---

## 产物

<div align="center">
  <img src="../examples/HW01_happywan_wig_sheet.jpg" width="860" alt="HappyWan 首帧 + 5 个时间点抽帧">
  <br><sub>左 1 是首帧，右 5 是 0.6s / 1.8s / 3.0s / 4.2s / 5.4s 抽帧</sub>
</div>

<div align="center">
  <img src="../examples/HW01_happywan_wig_18frames.jpg" width="700" alt="18 帧密集网格">
  <br><sub>18 帧全程同脸、同灰 T、同假发、同白办公室；表情：平静 → 瞪眼 → 张嘴惊叫 → 龇牙 → 闭眼大笑</sub>
</div>

**成片**：[`examples/HW01_happywan_wig.mp4`](../examples/HW01_happywan_wig.mp4)（480p / 9:16 / 6.0 秒 / 带音轨 / 268 KB，已压到适合放 GitHub）

**首帧**：[`examples/HW01_char_wig_source.jpg`](../examples/HW01_char_wig_source.jpg)

**音频转录**：`Stop girl, your hairline is going.` — 台词有出入，但**出声了、口型同步了**，符合「夸张吐槽」这个诉求。

---

## 完整链路

### 第 1 步：即梦 i2i 改人物 + 改商品

拿上一版的母图当参考，用 i2i 同时换人（年轻黑人女性）和换商品（黑色蕾丝假发），场景、光线、构图全部锁死。

```bash
python scripts/gen_image_jimeng.py \
  --prompt-file prompts/hw_char_wig.txt \
  -r ref/master.jpg \
  -o frames/HW_char_wig.png \
  --ratio 9:16 --resolution 1.5K -n 3
```

提示词（英文，`<Picture 1>` = 参考母图）关键部分：

```
Edit <Picture 1> keeping the exact same bright white home office background,
the same white window blinds, the same natural window light, the same candid
iPhone front-camera selfie framing, chest-up, vertical 9:16.

Replace the person with a young Black woman in her early twenties: warm deep
brown skin with natural realistic texture and visible pores, rounded face,
full lips, defined brows, dark brown eyes, shoulder-length natural curly coils
pulled loosely back.

She wears a simple light grey ribbed cotton t-shirt, same style as in <Picture 1>.

Change the product in her hand into a realistic black lace-front curly wig.
She holds it up beside her right cheek, gripping the top edge of the wig cap
with one hand.

CRITICAL — the hand must be anatomically correct: exactly five fingers on the
visible hand, clearly separated from each other, natural finger lengths and
joints, thumb on the opposite side, correct number of knuckles, wrist bending
naturally toward the wig, no fused or merged fingers, no extra fingers, no
twisted fingers, no missing fingers, no hand passing through the hair. The
whole hand is fully visible and unobstructed, held slightly away from the
camera so the fingers are in focus and readable.

The wig itself: dense black curly hair strands hanging down, a clean straight
lace band along the top edge where her fingers grip it, realistic hair volume.
```

**为什么写这么啰嗦**：见下面「翻车与修复」。

### 第 2 步：HappyWan 生成

```json
{
  "id": "HW01",
  "model": "happywan",
  "prompt_file": "prompts/HW01_video.txt",
  "duration": 6,
  "resolution": "480p",
  "ratio": "9:16",
  "generate_audio": true,
  "generate_tail_frame": true,
  "first_frame": "frames/HW01.png"
}
```

```bash
python scripts/gen_video.py jobs_hw01.json clips/ --estimate   # 157.38
python scripts/gen_video.py jobs_hw01.json clips/ --poll 8      # 实际 157.38
```

视频提示词要点：**先描述镜头和人物，再给动作节奏，最后才是台词**。

```
Vertical 9:16 candid iPhone front-camera selfie video. The same young Black
woman in her early twenties, in the same bright white home office with white
window blinds, wearing the same light grey ribbed cotton t-shirt, holding the
same black lace-front curly wig up beside her face.

She looks straight into the camera and delivers a wildly exaggerated,
over-the-top influencer reaction: eyes blown wide open, eyebrows shooting up,
jaw dropping open in a huge dramatic gasp for one beat, then breaking into a
huge open-mouth toothy grin, laughing hard with her head tilting back and her
shoulders bouncing with the laugh. Big theatrical UGC energy — dramatic,
playful, deliberately overplayed. Not a subtle smile: a full dramatic
performance with big readable facial acting.

Her visible hand keeps a correct natural grip on the wig the whole time —
exactly five clearly separated fingers, no fused or extra fingers, no hand
passing through the hair, the fingers staying in the same position and shape
from the first frame to the last.

She says loudly and fast with an exaggerated American accent, lips perfectly
synced to the words:

"Stop. Girl. Your hairline is showing!"

No captions, no on-screen text, no background music.
```

---

## 翻车与修复：第一版手是错的

**第一版**（提示词只写 "she holds it up beside her face with one hand"）出来的首帧，手是这样的：

- 手指粘连成一团，辨不出是几根
- 手指和假发蕾丝边互相穿插，像从网眼里长出来
- 握姿不像人握东西，更像手指陷进布里

**这种图喂进视频，模型会照着错的手继续生成错的手**，而且越动越离谱。所以这不是「视频模型能救」的问题，是**首帧就得重做**。

### 修复手段（按有效性排序）

| 手段 | 效果 |
|---|---|
| 写 `CRITICAL — the hand must be anatomically correct: exactly five fingers, clearly separated, natural finger lengths and joints, no fused or merged fingers, no extra fingers, no hand passing through the hair` | ✅ 决定性。显式负面约束比只说「拿起来」有效得多 |
| 要求 `the whole hand is fully visible and unobstructed, held slightly away from the camera so the fingers are in focus and readable` | ✅ 让手离镜头远一点，指头有空间就不会糊成一团 |
| 描述握持部位 `gripping the top edge of the wig cap with one hand` | ✅ 明确抓哪里，模型不会把手指埋进发丝里 |
| 出 3 张让用户挑 | ✅ 生图阶段就该挑，不要凑合 |

### 三张候选的手部对比

<div align="center">
  <img src="../examples/HW01_char_wig_candidates.jpg" width="820" alt="三张候选首帧">
  <br><sub>候选 1 / 2 / 3。最终采用 3 号</sub>
</div>

| 候选 | 手部 | 商品呈现 | 结论 |
|---|---|---|---|
| 1 | 从上方抓握蕾丝边，5 指可辨 | 蕾丝内衬朝镜头，最清楚 | 可用，但握姿略怪 |
| 2 | 手心正对镜头，5 指完全分开 | 只捏了一小撮，商品太弱 | 手干净但没商品信息 |
| **3（采用）** | 手托蕾丝，5 指分离正常 | 蕾丝边 + 卷发都清楚 | ✅ |

### 视频里的手也要单独核验

图对了不代表视频对。**抽 9 帧把手部区域放大 2 倍逐帧看**：

<div align="center">
  <img src="../examples/HW01_happywan_wig_hands_row1.jpg" width="820" alt="手部放大 第 1 行">
  <br><sub>第 0.0 / 0.7 / 1.3 / 2.0 / 2.7 秒</sub>
</div>

<div align="center">
  <img src="../examples/HW01_happywan_wig_hands_row2.jpg" width="820" alt="手部放大 第 2 行">
  <br><sub>第 3.3 / 4.0 / 4.7 / 5.3 / 6.0 秒</sub>
</div>

结论：9 帧全部 5 指齐全、互不粘连、关节走向正常、无穿模。蕾丝网托在指间属于「托着蕾丝边」的合理手法，不是穿帮。

---

## HappyWan 的三条硬约束（实测确认）

1. **首尾帧和参考图不能混用。** 二选一。本案例走 `first_frame` 模式，所以没有同时传 `reference_image`。
2. **不支持 Context IR。** 提示词必须自己写细，别指望模型帮你扩写。脚本遇到 `--ir-first` 会自动跳过。
3. **不支持 2K 升级。** 要更清晰直接用 `1080p` 重跑（102 积分/秒）。

## 找通道的弯路

一开始试错了三个地方：

| 尝试 | 结果 |
|---|---|
| LibTV `happywan` | ❌ 会员专属模型，账号非会员 |
| LibTV Wan 3.0 | ❌ 算力不足 |
| 小云雀 happyhorse-1.1 | ❌ 积分不足 |
| **秘塔原生接口 `model: happywan`** | ✅ 通 |

秘塔文档里 HappyWan 那段藏在 1800 行之后，第一次没读到。**遇到「这个模型在哪」的问题，先把文档搜干净。**
