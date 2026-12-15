# 视频模型参数与价格

秘塔开放平台的视频通道：`POST https://metaso.cn/api/minimax/v2/video_generation`，同一个 Key 里有多条通道。**默认只走 MiniMax-H3**，其他通道要用户点名。

## 通道一览

| 模型 | 适合 | 分辨率 | 时长 | 参考素材 |
|---|---|---|---|---|
| `MiniMax-H3`（默认） | UGC 口播、多镜头成片、预算敏感 | `480p` `512p` `768P` `1080p` `2K` | 4–30 秒整数（2K 最长 15 秒） | 图片 ≤ 9，可混用首帧/尾帧/参考图；视频/音频各 ≤ 3 段且总时长 ≤ 15 秒 |
| `happywan` | 夸张表演、单条长镜头、多个参考素材 | `480p` `720p` `1080p`（**全小写**） | 2–45 秒整数 | 图片 ≤ 50、参考视频 ≤ 10、参考音频 ≤ 10，总 ≤ 70 |

**分辨率大小写**：MiniMax-H3 用大写 `768P` 和 `2K`（`480p` `512p` `1080p` 小写）；HappyWan 全部分辨率小写。

## 价格（实测，1 张参考图，不含 Context IR）

### MiniMax-H3

| 分辨率 | 5 秒 | 15 秒 | 超过 15 秒每秒 |
|---|---|---|---|
| 480p | 34.1 | 102.3 | 13.64 |
| 512p | 51.0 | 153.0 | 20.4 |
| 768P | 51.0 | 153.0 | 20.4 |
| 1080p | 79.55 | 238.65 | 31.82 |
| 2K | 85.0 | 255.0 | 34.0 |

### HappyWan

| 分辨率 | 每秒 | 6 秒 | 8 秒 |
|---|---|---|---|
| 480p | 26.2 | 157.38 | 209.84 |
| 720p | 51.0 | 306.06 | 408.24 |
| 1080p | 102.0 | 612.12 | 816.24 |

### 其他开销

| 项 | 费用 |
|---|---|
| Context IR 提示词增强 | 8.74 积分/次 |
| 参考图 | 前 5 张不收费，第 6 张起 4.37/张 |

### 其他通道（用户不点名不许碰）

| 模型 | 480p | 720p | 1080p |
|---|---|---|---|
| Seedance 2.0 / 2.5 | 130.4/秒 | **260.7/秒** | 130.4/秒 |

Seedance 2.5 单价是 MiniMax-H3 的 38 倍。

**精确报价**用 `metaso_api.py estimate`，免费：

```bash
python scripts/metaso_api.py estimate --resolution 480p --duration 6 --image-count 1
# -> "totalCreditCost": 40.92
```

## 两个模型的硬约束

| | MiniMax-H3 | HappyWan |
|---|---|---|
| 音频开关位置 | 顶层 `generate_audio` | `model_parameters.generate_audio` |
| Context IR | 支持 | **不支持**（`--ir-first` 会自动跳过） |
| 2K 升级 | 支持（源任务 ≤15 秒、7 天内） | 不支持 |
| fast_mode 优先通道 | 支持 | 不支持 |
| 首帧 + 尾帧 | 支持 | 支持（文档明确「单独尾帧」） |
| 首尾帧 + 参考图混用 | 支持 | **不支持**，二选一（脚本会直接拦下报错） |
| seed 固定随机 | — | 支持（0–2147483647） |
| 水印 | `aigc_watermark` | `aigc_watermark` |

**HappyWan 走首尾帧时，母图不能再当 `reference_image` 传。** 人物一致性靠：首尾帧两张都从同一张母图 i2i 派生 + 提示词里写死人物外貌描述。

## MiniMax-H3 Body 参数要点

```json
{
  "model": "MiniMax-H3",
  "content": [
    {"type": "text", "text": "<视频提示词>"},
    {"type": "image_url", "image_url": {"url": "<首帧>"}, "role": "first_frame"},
    {"type": "image_url", "image_url": {"url": "<尾帧>"}, "role": "last_frame"},
    {"type": "image_url", "image_url": {"url": "<参考图>"}, "role": "reference_image"}
  ],
  "resolution": "768P",
  "duration": 8,
  "ratio": "9:16",
  "fast_mode": false,
  "context_ir_enabled": true,
  "generate_audio": true,
  "generate_tail_frame": true,
  "aigc_watermark": false
}
```

| 参数 | 值 | 注意 |
|---|---|---|
| `resolution` | `480p` `512p` `768P` `1080p` `2K` | **768P 和 2K 大写** |
| `duration` | 4–30 秒整数 | 超过 15 秒整条价格翻倍，单段尽量 ≤15 秒 |
| `ratio` | `9:16` `16:9` `1:1` `adaptive` … | **纯文生视频不能填 adaptive**，必须给具体比例 |
| `generate_audio` | `true` / `false` | `false` 的片段**不能再升级 2K** |
| `generate_tail_frame` | `true` | 任务完成后可下载尾帧 JPEG，用于串下一镜 |
| `context_ir_enabled` | `true` / `false` | 开启后提示词会被扩写 |
| `fast_mode` | `true` / `false` | 走优先通道，排队更快，按优先通道计价 |

**图片素材**：≤ 9 张。**视频/音频素材**：各 ≤ 3 段，总时长 ≤ 15 秒。**首尾帧不能和视频/音频混用。**

## HappyWan Body 参数要点

```json
{
  "model": "happywan",
  "content": [
    {"type": "text", "text": "<视频提示词>"},
    {"type": "image_url", "image_url": {"url": "<首帧>"}, "role": "first_frame"}
  ],
  "resolution": "480p",
  "duration": 6,
  "ratio": "9:16",
  "model_parameters": {
    "generate_audio": true,
    "seed": 12345
  },
  "generate_tail_frame": false,
  "aigc_watermark": false
}
```

`model_parameters` 支持 `generate_audio`、`seed`、`output_format`（`mp4`）。

## Context IR（提示词增强）

MiniMax-H3 自带的提示词扩写器，把粗略描述扩写成导演级分镜描述。

两种用法：

- **生成时顺带开**（`context_ir_enabled: true`）：省事，但扩写结果你看不到，没法审。8.74 积分/次。
- **先单独跑一遍**（`gen_video.py --ir-first`）：脚本先把增强结果存到 `prompts/<段号>_ir.txt`，审完再用增强版生成（此时视频任务不再重复收费增强）。

**关键：IR 必须和首帧、参考图一起送进去。** 只传纯文本的话，IR 看不到画面，会凭空编一套服装和场景，跟真实首帧打架，视频一两秒后硬切。`gen_video.py` 的 `--ir-first` 已经用 `build_content()` 把首帧和参考图一起传了。

扩写结果长这样：

```
integrated_multimodal_description: [Shot 1] Cinematic, vertical candid iPhone front-camera selfie style, ...
overall_soundscape: Subtle ambient room tone of a quiet residential interior, ...
non_diegetic_music: N/A
```

审的时候重点看第一段的服装和场景跟首帧对不对得上。

## 尾帧串联

开了 `generate_tail_frame` 的任务，尾帧会存到 `frames/<段号>_tail.jpg`，用途是把上一段的动作接到下一段。

下一段的 `first_frame` 直接填这个尾帧路径：

```json
{"id": "B02", "first_frame": "frames/A02_tail.jpg", ...}
```

**风险是人脸会漂。** 用尾帧时必须同时把母图放进 `references` 当 `reference_image`，让模型再锚一次身份；连续串联不要超过 3 段。

## 2K 升级

768P 审片通过后升级 2K，锁住已审过的动作：

```bash
python scripts/gen_video.py jobs/batch1.json clips/ --upgrade-2k
```

源任务须 ≤15 秒、7 天内，账号可能需要白名单。成品存成 `clips/<段号>_2k.mp4`。

**成本策略**：试错阶段用 480p，审片通过后直出 2K（约 17 积分/秒）。768P 先出片再升级 2K 反而更贵（768P 51 + 升级 27 = 78，对比直出 2K 的 85 里还多等一轮）。

## 相关命令

```bash
python scripts/metaso_api.py models            # 可用模型（免费）
python scripts/metaso_api.py balance           # 余额（免费）
python scripts/metaso_api.py prices            # 公开价格表（免费）
python scripts/metaso_api.py tasks             # 历史任务列表（免费）
python scripts/metaso_api.py transactions      # 积分流水（免费）
python scripts/metaso_api.py estimate --resolution 480p --duration 6 --image-count 1
python scripts/metaso_api.py task <task_id>    # 查单个任务
python scripts/metaso_api.py usage <task_id>   # 单任务积分拆分
python scripts/metaso_api.py cancel <task_id>  # 取消任务
python scripts/metaso_api.py regen <task_id>   # 2K 再生成
```

完整接口规范、错误码、字段定义见 [`metaso-api.md`](metaso-api.md)。
