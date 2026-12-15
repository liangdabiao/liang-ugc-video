# 案例：直播间式商品讲解，用两张参考图做出「举着商品讲」的口播

**产出**：`TVC02.mp4`（480p / 9:16 / 6.04 秒 / 带音轨 / 316 KB）
**链路**：apiz `gpt-image-2.6-flare` 生图 → HappyWan 单首帧视频
**成本**：生图 30 积分/张 × 1，视频 157.38 积分，合计约 187 积分（≈ ¥1.29）

和[案例 1](case-01-user-assets-ugc.md)共用同一批素材（模特照 + 假发商品图），但讲的是另一种内容形态：**不是展示自己戴假发的效果，而是像直播间里一样，把商品拿在手里对着镜头讲。**

差别体现在首帧：案例 1 的首帧是「戴好了、空着手」的结果态；本例的首帧是「一手举起商品、正在讲」的在场态。

## 输入素材

| 角色 | 文件 | 说明 |
|---|---|---|
| 人物母图 | `model.png` | 用户提供的模特照片，锁定脸、妆发、服装、场景 |
| 商品图 | `product.jpg` | 假发商品照片，锁定款式与色泽 |

## 生图：把商品图里的假人脸隔离开

商品图是**假人模特头戴着假发**的商品展示图。参考图里带人脸的物体会被模型连人脸一起搬进结果——直接当参考，出来的商品上会顶着假人的脸。

本例没有额外修图，而是**在提示词里把假人脸明确排除**，一步出图：

```
Use Picture 2 as the wig product she is holding. IMPORTANT — Picture 2 shows the wig
displayed on a mannequin head. Use Picture 2 ONLY for the hair itself: the identical
dark chocolate brown color, the identical silky silky texture, the identical loose
S-wave curl pattern, the identical length falling past the shoulders, and the
identical side parting. The product she holds must be a COMPLETELY EMPTY wig with
NO mannequin head, NO mannequin face, NO face of any kind anywhere on or inside it —
only loose hair strands and a plain bare hair cap visible.
```

三段式写法，缺一不可：

| 段 | 作用 |
|---|---|
| `Use Picture 2 ONLY for the hair itself` | 划定参考图的可用范围，只取发质 |
| `must be a COMPLETELY EMPTY wig with NO mannequin head, NO mannequin face` | 正向声明结果状态 |
| `No mannequin head. No face on the wig. No face on any object.` | 结尾再补一道否定约束 |

**换成中文同理，模型吃否定约束。** 正面写"空发套"、背面写"不能有脸"，两个方向都要堵。

### 首帧的关键决策：内衬朝镜头

首帧里她举着假发，**展示的是空发套的内侧**（深色蕾丝网面朝镜头，发丝垂下）。

这个朝向看起来不像广告图，但它解决了一个真问题：只要发套是空的、模型看得见内衬，就不会凭空长出一张假人脸。而外侧发面朝镜头时，模型需要"想象"发套内部的空腔，反而容易补出一张脸。

顺带一提，展示内衬也符合真实直播逻辑——卖假发的直播间确实会把发套翻过来讲发网和发际线。

### 调用方式

```bash
python scripts/gen_image_apiz.py \
  --prompt-file prompts/TVC02_frame_example.txt \
  -r ref/model.png \
  -r ref/product.jpg \
  -o frames/TVC02_first.png \
  --aspect-ratio 9:16 --size 1K --quality high
```

完整提示词见 [`../templates/prompts/TVC02_frame_example.txt`](../templates/prompts/TVC02_frame_example.txt)。

出图后裁成精确 9:16（`768×1376 → 768×1365`），视频模型对比例更敏感。

## 视频：HappyWan 单首帧

```json
[
  {
    "id": "TVC02",
    "model": "happywan",
    "prompt_file": "prompts/TVC02_video.txt",
    "duration": 6,
    "resolution": "480p",
    "ratio": "9:16",
    "generate_audio": true,
    "first_frame": "frames/TVC02_first_916.png"
  }
]
```

完整文件见 [`../templates/prompts/TVC02_jobs_example.json`](../templates/prompts/TVC02_jobs_example.json)。

### 视频提示词：把首帧状态写死

首帧是「内衬朝镜头」，这一点必须在视频提示词里重复一遍，否则模型会自己改成外侧发面，首尾状态就不一致了：

```
She is holding an EMPTY wig product up beside her face in one hand, the INSIDE of the
wig facing the camera — a dark mesh hair cap opening is clearly visible, with loose
dark-brown wavy hair strands cascading down over her fingers. The wig is completely
hollow: no mannequin head, no face, no head shape inside it, just a bare cap and
loose hair.
```

**产品锁定**段：

```
PRODUCT LOCK: the wig she holds keeps the exact same dark chocolate brown color, the
same silky gloss, the same loose S-wave curl pattern, the same length falling past
her wrist and the same side parting for the entire video. No morphing, no color
change, no shrinking or growing, no wig suddenly appearing on a head, no face ever
appearing on the product.
```

**动作链**——三拍，比案例 1 短，因为要留出说话时间：

```
She keeps the wig lifted at about chin height and slowly tilts it a little further
toward the lens so the camera can see the curls and the shine, then gently runs her
fingers down the length of the hair to show the wave pattern, then holds it steady
again. Her eyes stay on the lens the whole time.
```

**台词**——直播带货的语气，快语速、热情、有说服力：

```
"Okay look at this wig — look at these waves, they are so natural. I am literally
wearing it right now. Link in my bio."
```

**手部约束**——两只手都出现在画面里（右手举着、左手抚过发丝），约束照写：

```
exactly five clearly separated fingers on the visible hand, natural finger lengths and
joints, thumb on the correct side, no fused or merged fingers, no extra fingers, no
missing fingers, no hand passing through the hair, and no sudden hand disappearing or
popping into existence
```

完整提示词见 [`../templates/prompts/TVC02_video_example.txt`](../templates/prompts/TVC02_video_example.txt)。

### 报价与提交

```bash
python scripts/gen_video.py jobs_tvc02.json clips/ --estimate
# TVC02 happywan 480p 6s 预估积分 157.38

python scripts/gen_video.py jobs_tvc02.json clips/ --poll 8
```

## 审片

**抽帧网格**（12 帧）：

![12 帧网格](../examples/TVC02_grid12.jpg)

**右手（举假发）放大核验**：

![右手放大](../examples/TVC02_hand_right.png)

**左手（抚发丝）放大核验**：

![左手放大](../examples/TVC02_hand_left.png)

核验结果：

| 检查项 | 结果 |
|---|---|
| 首帧与成片第 1 帧一致 | ✅ 并排比对，脸、衣服、场景、假发内衬朝向完全对齐，无跳变 |
| 人脸全程不漂 | ✅ 12 帧同一张脸，妆容、耳环一致，尾帧同脸 |
| 服装场景不换 | ✅ 奶白方领针织衫 + 黑牛仔裤 + 咖啡店 + 拿铁 + 可颂全程一致 |
| 商品无假人脸 | ✅ 全程空发套，深色蕾丝内衬朝镜头，无假人头、无脸 |
| 商品形态不变 | ✅ 深棕同色同光泽同卷度同发长，未变形、未变色、未缩小 |
| 动作链完整 | ✅ 举起 → 倾展示 → 左手抚过发丝 → 回正，连贯无瞬移 |
| 右手解剖 | ✅ 放大 0.3s / 2.0s / 4.6s：握姿自然，指节清晰，甲面完整，无多指粘连 |
| 左手解剖 | ✅ 放大 2.6s：五指分明、关节正常、指尖轻贴发丝，无穿模 |
| 视线 | ✅ 全程看镜头 |
| 音轨 | ✅ AAC，mean -21.7dB / max -5.6dB，有人声台词 |
| 无字幕 | ✅ |

**已知小瑕疵**：左手在 2.2s 前后从画外伸入（提示词写了「另一只手出画」），但动作自然、观感像真实手势。

## 成本

| 项 | 数值 |
|---|---|
| 生图（apiz gpt-image-2.6-flare，1K high，2 参考图） | 30 积分/张 |
| 视频（HappyWan 480p 6 秒，含音轨） | 157.38 积分（26.23 积分/秒） |
| 合计 | 约 187 积分（≈ ¥1.29） |

比案例 1 省 30 积分——因为只用一张生图（案例 1 生了两张做首尾帧）。

## 参数速查

| 项 | 值 |
|---|---|
| 生图模型 | `apiz/gpt-image-2.6-flare` |
| 生图比例 / 尺寸 / 画质 | `9:16` / `1K` / `high` |
| 视频模型 | `happywan` |
| 视频分辨率 / 时长 / 比例 | `480p` / 6 秒 / `9:16` |
| 音轨 | 开（`generate_audio: true`） |
| 参考图与首帧 | 首帧模式下二选一，不混用 |
