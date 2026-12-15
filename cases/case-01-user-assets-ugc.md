# 案例：用户自带人像 + 商品图，做一条真人 UGC 口播带货视频

**产出**：`TVC01.mp4`（480p / 9:16 / 6.04 秒 / 带音轨 / 397 KB）
**链路**：apiz `gpt-image-2.6-flare` 生图 → HappyWan 单首帧视频
**成本**：生图 30 积分/张 × 2，视频 157.38 积分，合计约 217 积分（≈ ¥1.49）

这是本 skill 最典型的使用场景：用户手里有一张人像照片和一张商品图，想要一条像真人随手拍的带货视频。

## 输入素材

| 角色 | 文件 | 说明 |
|---|---|---|
| 人物母图 | `model_wearing.png` | 用户提供的模特照片，用于锁定脸、妆发、服装、场景 |
| 商品图 | `product.jpg` | 假发商品照片，用于锁定款式与色泽 |

两张都是用户自己的素材，不需要另外找参考。

## 生图：用 apiz gpt-image-2.6-flare 做 i2i

生图走小云雀 apiz 平台，模型固定 `apiz/gpt-image-2.6-flare`（GPT Image 2.6 Flare）。它是 GPT-Image 系列的编辑模型，支持多张参考图一起喂。

### 参考图要先变成公网 URL

apiz 的参考图参数只接受 HTTP(S) 地址。本地文件先用 `apiz upload` 传到 CDN：

```bash
apiz upload ref/model_wearing.png --folder tvc/ref
# -> public_url: https://cdn-hk.51sux.com/storage/tvc/ref/20261215/xxxx.png
```

上传是免费的，返回的 CDN 链接长期有效，可以复用。

### 调用方式

```bash
python scripts/gen_image_apiz.py \
  --prompt-file prompts/TVC01_frame_example.txt \
  -r ref/model_wearing.png \
  -r ref/product.jpg \
  -o frames/TVC01_firstframe.png \
  --aspect-ratio 9:16 --size 1K --quality high
```

脚本内部做的事：上传参考图 → 调 `apiz generate` 提交 → `apiz tasks get` 轮询 → 下载到本地。

**参数说明**（实测可用，其余会返回 400）：

| 参数 | 值 | 说明 |
|---|---|---|
| `reference_image_urls` | 数组，最多 16 张 | 顺序对应提示词里的「第一张参考图」「第二张参考图」 |
| `aspect_ratio` | `9:16` / `16:9` / `1:1` … | 竖版 UGC 用 `9:16` |
| `size` | `1K` / `2K` / `4K` | 首帧 `1K` 足够 |
| `quality` | `low` / `medium` / `high` / `max` | 首帧用 `high` |
| `output_format` | `png` / `jpeg` / `webp` | 默认 png |

### 提示词写法：三段式

第一段**锁死要保留的东西**——脸、五官、肤色、妆容、唇色、耳环、上衣、牛仔裤、咖啡店环境、桌面拿铁、构图、比例。这些内容一个都不许变。

第二段**写清唯一的关键变化**。本例是「她已经戴上假发」，所以要写死：假发必须是第二张参考图那一顶（同样的深栗色、侧分、深波纹、发梢大卷、发丝光泽），她的原发髻被完全盖住，蕾丝发际线融入自己的发际线、看不见边缘。

第三段**写死手部状态和表情**。本例首帧她的手是空的、放松搭在桌边——因为这一版只展示结果，不展示戴上的动作。表情是「自信、满意、微微抬起下巴」。

模板见 `templates/prompts/TVC01_frame_example.txt`。

### 一条重要的图像参考原则

参考图里带人脸的物体（假人模特头、试戴图），会被模型连人脸一起搬进结果。**如果参考图的主体是假人，务必先用编辑指令把假人脸去掉再当参考**，否则会出现「假发上长着一张脸」这种结果。处理好的干净商品图才是合格的产品参考。

## 视频：HappyWan 单首帧

生图通过审片后，用首帧生成视频。

### 报价先于提交

```bash
python scripts/gen_video.py jobs_tvc01.json clips/ --estimate
# TVC01 happywan 480p 6s 预估积分 157.38
```

报价拿到后再向用户确认金额，得到许可才提交实际任务。

### jobs 文件

```json
[
  {
    "id": "TVC01",
    "model": "happywan",
    "prompt_file": "prompts/TVC01_video.txt",
    "duration": 6,
    "resolution": "480p",
    "ratio": "9:16",
    "generate_audio": true,
    "first_frame": "frames/TVC01_first.png"
  }
]
```

完整文件见 [`../templates/prompts/TVC01_jobs_example.json`](../templates/prompts/TVC01_jobs_example.json)。

单首帧模式，只有 `first_frame`，没有 `references`。

### 视频提示词：动作链 + 台词 + 手部约束

三块缺一不可：

**动作链**——写连续的手部动作，不写状态：

```
The whole video is one continuous action: while speaking she raises her right hand
up to the side of her head, runs her fingers through the curls at her temple,
slides her hand down through the length of the waves past her shoulder, lightly
fluffs and pats the curls on the opposite side, then brings both hands up to tuck
a few curls behind her ear and finishes by stroking the top of the wig once from
the crown forward so the side part stays neat.
```

**台词**——引号里写死原句，模型会照着生成音画同步：

```
She speaks directly to the camera, lips perfectly synced to the words, in a fast
warm American accent:
"Okay, look at these curls. I cannot stop touching them. Link in my bio."
```

**手部约束**——整段视频持续有效：

```
exactly five clearly separated fingers on each hand, natural finger lengths and
knuckles, thumb on the correct side, no fused or merged fingers, no extra fingers,
no hand passing through the wig or her own hair. Both hands stay continuously
connected to her arms, moving as one continuous gesture, never teleporting between poses.
```

模板见 `templates/prompts/TVC01_video_example.txt`。

### 提交

```bash
python scripts/gen_video.py jobs_tvc01.json clips/ --poll 8
```

## 审片

审片要逐项核，不能只看缩略图。

**抽帧网格**（12 帧）：

![12 帧网格](../examples/TVC01_grid12.jpg)

**手部放大核验**：

![手部放大](../examples/TVC01_hands.png)

核验结果：

| 检查项 | 结果 |
|---|---|
| 首帧与成片第 1 帧一致 | ✅ 假发戴好、手空、同脸同装同景 |
| 人脸全程不漂 | ✅ 12 帧同一张脸，妆容、耳环一致 |
| 服装场景不换 | ✅ 奶白针织衫 + 黑牛仔裤 + 咖啡店 + 桌面拿铁全程一致 |
| 假发形态不变 | ✅ 深栗色、侧分、深波纹、发梢大卷、发丝光泽全程一致 |
| 动作链完整 | ✅ 抬手 → 鬓角捋发 → 顺肩 → 拨另一侧 → 别耳后 → 头顶往前抚 → 双手落回 |
| 手部解剖 | ✅ 放大核验 3.9s / 4.15s：五指分明、不粘连、不穿模；2.25s 有运动模糊属正常快门 |
| 音轨 | ✅ AAC 48kHz 立体声，mean -24.3dB / max -5.1dB，有人声台词 |
| 无字幕 | ✅ |

## 成本

| 项 | 数值 |
|---|---|
| 生图（apiz gpt-image-2.6-flare，1K high，2 参考图） | 30 积分/张 |
| 视频（HappyWan 480p 6 秒，含音轨） | 157.38 积分（26.23 积分/秒） |
| 合计 | 约 217 积分（≈ ¥1.49） |

生图比视频便宜一个量级，视频是主要开销。

## 参数速查

| 项 | 值 |
|---|---|
| 生图模型 | `apiz/gpt-image-2.6-flare` |
| 生图比例 / 尺寸 / 画质 | `9:16` / `1K` / `high` |
| 视频模型 | `happywan` |
| 视频分辨率 / 时长 / 比例 | `480p` / 6 秒 / `9:16` |
| 音轨 | 开（`generate_audio: true`） |
| 参考图与首帧 | 首帧模式下二选一，不混用 |
