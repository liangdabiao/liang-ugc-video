# 案例：发廊场景 + 真人大小假人头，MiniMax-H3 第一条成片

**产出**：`H3_01.mp4`（480p / 9:16 / 6.59 秒 / 带音轨 / 253 KB）
**链路**：小云雀 Seedream 5.5 生图 → MiniMax-H3 单首帧视频（开 Context IR）
**成本**：生图约 4 积分/张 × 1，视频 49.66 积分，合计约 54 积分（≈ ¥0.37）

前两个案例都是 HappyWan，这条第一次跑通 **MiniMax-H3**，也是第一条把人物**换场景**的案例：人物母图仍在咖啡店，只换背景、不换人。

## 输入素材

| 角色 | 文件 | 说明 |
|---|---|---|
| 人物母图 | `model.png` | 与前两个案例同一张模特照，锁脸、妆发、服装 |
| 商品图 | `product.jpg` | 假人模特头戴假发的商品图 |

和前两个案例不同：这次的假人模特头**保留在画面里**，按商品图原样展示（带假人脸是允许的），摆在发廊台面上。

## 首帧：换场景，但保留商品原样

两个关键点：

**1. 只换环境，其余全部锁定。**

```
Use Picture 1 as the exact same woman — identical face, eye color, eyebrows, makeup,
skin tone, gold hoop earring, identical long dark-chocolate side-parted wavy hair with
glossy highlights, identical cream ribbed square-neck sweater. Change ONLY the location:
she is now inside a bright modern hair salon — a styling chair, a large framed mirror,
shelves of hair products, warm soft salon lighting, the salon interior softly blurred
behind her.
```

**2. 假人头必须是真人大小。** 参考图里模特头只占画面一小块，模型默认会把它画成桌面摆件或小娃娃头，必须把尺寸写死：

```
SIZE — the mannequin head is LIFE-SIZE, a full-scale adult mannequin head the same size
as a real human head, and the wig is full human-scale with the same volume as a real
head of hair. It is NOT a miniature, NOT a doll-sized head, NOT scaled down. The
mannequin head is mounted on a tall salon mannequin stand on the counter right beside
her, so the wig sits at the same height as her own head and is exactly the same size as
her head in the frame.
```

摆位也一起写死：立在台面支架上、在她旁边、与她头同高。只写「大」不给参照，模型没有尺度概念。

**商品图带人脸时的取舍**：案例 2 是手持空发套，必须隔离假人脸；本例真要把假人头摆出来，就不隔离，反而要把「保留商品图上的假人头和脸」写清楚，避免模型把它擦掉或换成真人脸。

### 调用方式（小云雀 Seedream 5.5）

apiz、即梦余额不足时走小云雀 CLI，同样是 Seedream 5.5。`--ratio 3` 即 9:16。

```bash
CLI="C:/Program Files/nodejs/node_modules/@pippit-dev/cli/bin/pippit-tool-cli.exe"
"$CLI" generate-image \
  --prompt "$(cat prompts/H3_01_frame.txt)" \
  --model "Seedream 5.5" \
  --image ref/model.png --image ref/product.jpg \
  --ratio 3 --resolution 1.5K --source workbuddy
```

异步任务，拿到 `thread-id` / `run-id` 后轮询 `query-result --download-dir` 取图。

完整提示词见 [`../templates/prompts/H3_01_frame_example.txt`](../templates/prompts/H3_01_frame_example.txt)。

### 首帧自查

- 脸、妆、发型、奶白针织衫与母图一致，背景确实是发廊
- 假人头真人大小、立在支架上，与她的头同高
- 右手搭在假发头顶，五指清晰
- 小云雀账号水印开关未关，左上角有「AI生成」字样；不想留就去 CLI 里关掉水印再生成

## 视频：MiniMax-H3 + Context IR

```json
[
  {
    "id": "H3_01",
    "model": "MiniMax-H3",
    "prompt_file": "prompts/H3_01_video.txt",
    "duration": 6,
    "resolution": "480p",
    "ratio": "9:16",
    "context_ir_enabled": true,
    "generate_audio": true,
    "generate_tail_frame": false,
    "first_frame": "frames/H3_first_v2.png"
  }
]
```

完整文件见 [`../templates/prompts/H3_01_jobs_example.json`](../templates/prompts/H3_01_jobs_example.json)。

### 视频提示词要点

**首帧状态复述**——右手已经搭在假发头顶，这一点要写成「起始就在」，不是「抬起手」：

```
HER RIGHT HAND is already resting on top of the mannequin head in the first frame,
fingertips on the wig crown. It stays resting lightly on the crown for the entire video,
gently patting and smoothing the top of the wig once. It never leaves the crown, and it
never travels down the hair.
```

**左手进入路径与归属**——和案例 2 同一套写法，写清从哪进、手腕和袖口可见：

```
HER LEFT HAND is the gesturing and stroking hand. This is her other hand, and it rises
into the frame from the bottom-left corner. Her left wrist, her left forearm and the
cuff of the cream sweater sleeve are clearly visible where the hand enters the frame —
the hand is always attached to her arm, never a detached hand floating in the picture
with no wrist.
```

**动作三拍**：抬手示意（0–2s）→ 指尖顺发丝下滑（2–4.5s）→ 左手退出、右手保持（4.5–6s）。

**尺寸与商品锁定**——假人头不会缩小，假发不会戴到她头上：

```
PRODUCT LOCK: the mannequin head stays LIFE-SIZE, the same adult human-head scale as in
the first frame — it never shrinks, never becomes doll-sized. The wig on the mannequin
head keeps the exact same dark chocolate brown color, the same silky gloss, the same
loose S-wave curl pattern, the same length falling past the shoulders, the same side
parting and the same lace front for the entire video. No morphing, no color change, no
shrinking or growing, the wig never moves onto her head. The mannequin face stays the
same plain mannequin face throughout.
```

**台词**（6 秒短句）：

```
"Look at these waves — so natural! This is the exact wig on my mannequin head. Link in my bio."
```

完整提示词见 [`../templates/prompts/H3_01_video_example.txt`](../templates/prompts/H3_01_video_example.txt)。

### 报价与提交

```bash
python scripts/gen_video.py jobs/H3_01.json clips/ --estimate
# H3_01 MiniMax-H3 480p 6s 预估积分 49.66

python scripts/gen_video.py jobs/H3_01.json clips/ --poll 8
```

H3 480p 约 6.8 积分/秒 + 音频/首帧等，6 秒合计 49.66 积分，比 HappyWan 480p 同规格（157.38 积分）便宜不少。

## 审片

**12 帧网格**：

![12 帧网格](../examples/H3_01_grid12.jpg)

**双手放大核验**（左：右手搭在发顶；右：左手顺发丝，连前臂与袖口）：

![双手放大](../examples/H3_01_hands.png)

核验结果：

| 检查项 | 结果 |
|---|---|
| 首帧与成片第 1 帧一致 | ✅ 无跳变 |
| 人脸全程不漂 | ✅ 12 帧同一张脸，妆容耳环一致 |
| 服装场景不换 | ✅ 奶白针织衫 + 发廊背景全程一致 |
| 假人头尺寸 | ✅ 始终真人大小，立在同一支架上，无缩小、无变形 |
| 假发形态 | ✅ 深棕色、光泽、卷度、发长、侧分不变，未移到她头上 |
| 右手 | ✅ 全程搭在发顶，握姿不变，五指分明 |
| 左手 | ✅ 从画面左下角进入，手腕 + 前臂 + 奶白袖口可见，抚过发丝后原路退出 |
| 手部数量 | ✅ 全程只有两只手，无多手、无断手、无角色对调 |
| 视线 | ✅ 全程看镜头 |
| 音轨 | ✅ AAC，mean -20.6 dB / max -0.6 dB，人声正常 |
| 时长 | ✅ 6.59 秒，含音轨 |

## 成本

| 项 | 数值 |
|---|---|
| 生图（小云雀 Seedream 5.5，1.5K，2 参考图） | 约 4 积分 |
| 视频（MiniMax-H3 480p 6 秒，含音频、Context IR） | 49.66 积分 |
| 合计 | 约 54 积分（≈ ¥0.37） |

## 参数速查

| 项 | 值 |
|---|---|
| 生图通道 | 小云雀 CLI，`Seedream 5.5`（apiz / 即梦不可用时） |
| 生图比例 / 分辨率 | `3`（9:16） / `1.5K` |
| 视频模型 | `MiniMax-H3` |
| 视频分辨率 / 时长 / 比例 | `480p` / 6 秒 / `9:16` |
| Context IR | 开 |
| 音轨 | 开 |
| 首帧 | 单首帧（无参考图混用） |
