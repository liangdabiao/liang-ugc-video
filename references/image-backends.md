# 生图通道：参数与调用

生图和视频走两套独立的通道，互不占用额度。首帧、母图、产品图都在这一步产出。

## 两条通道怎么选

| 通道 | 模型 | 特点 | 单价 | 适合 |
|---|---|---|---|---|
| apiz（默认首选） | `apiz/gpt-image-2.6-flare` | 质量高，多图参考保脸保款稳，最多 16 张参考图 | 约 30 积分/张 | 首帧、母图、任何质量优先的画面 |
| 即梦 | `seedream_5.5` | 便宜（本机 CLI，自己的登录态），出图快 | 约 4 积分/张 | 大量铺量出候选、补背景素材 |

用户自带照片时直接跳过生图。

---

## 通道一：apiz `gpt-image-2.6-flare`

CLI：`C:\Users\49707\.local\bin\apiz.exe`（可用环境变量 `APIZ_BIN` 覆盖）。已登录即可用，不需要秘塔的 Key。

### 工作方式

参考图只接受 HTTP(S) 地址，所以流程是：**上传参考图 → 提交任务 → 轮询 → 下载到本地**。`scripts/gen_image_apiz.py` 已经把这四步串好了。

```bash
python scripts/gen_image_apiz.py \
  --prompt-file prompts/A01_frame.txt \
  -r ref/master.png \
  -r ref/product.png \
  -o frames/A01.png \
  --aspect-ratio 9:16 --size 1K --quality high
```

`-r` 可以写多次，顺序就是提示词里「第一张参考图」「第二张参考图」的顺序。传 URL 也可以，脚本会跳过上传。

### 参数

| 参数 | 可选值 | 说明 |
|---|---|---|
| `reference_image_urls` | 数组，最多 16 张 | 参考图，按顺序对应提示词里的图 1 / 图 2 … |
| `aspect_ratio` | `9:16` `16:9` `1:1` `3:4` … | 竖版 UGC 用 `9:16` |
| `size` | `1K` `2K` `4K` | 首帧 `1K` 足够 |
| `quality` | `low` `medium` `high` `max` | 首帧用 `high` |
| `output_format` | `png` `jpeg` `webp` | 默认 png |
| `width` / `height` | 整数 | 自定义尺寸，必须成对出现 |

**不被接受的参数**（传了返回 400）：`image_urls`、`images`、`n`、`num_images`、`resolution`、`quality_level`、`background`。

### 手工调用

```bash
# ① 上传参考图拿公网 URL（免费，CDN 链接长期有效可复用）
apiz upload ref/master.png --folder ugc-ref
# -> "public_url": "https://cdn-hk.51sux.com/storage/ugc-ref/2026xxxx/xxx.png"

# ② 提交
apiz generate "<提示词>" \
  --model apiz/gpt-image-2.6-flare \
  --params '{"reference_image_urls":["<url1>","<url2>"],"aspect_ratio":"9:16","size":"1K","quality":"high"}' \
  --json
# -> {"task_id":"...","status":"pending","price":30}

# ③ 轮询
apiz tasks get <task_id> --json
# -> status: completed 时 result.images[].url 是下载地址
```

**注意**：`apiz tasks wait` 会 404，用 `apiz tasks get`。

### 其他命令

```bash
apiz account balance --json      # 余额
apiz models list --json          # 模型目录
apiz models info apiz/gpt-image-2.6-flare --json
```

### 提示词怎么写

三段式：

1. **锁死要保留的东西**——脸、五官、肤色、妆容、唇色、耳环、上衣、牛仔裤、场景环境、桌面道具、构图、比例。这些一个都不许变。
2. **写清唯一的关键变化**——这一张和母图到底差在哪。
3. **写死手部状态和表情**——手在画面里就必须写清楚有几只手、在做什么、五指分明；表情写正向、放松的描述。

**参考图里有假人的处理（首选：提示词内隔离）**：商品图如果是假人模特头戴着的，模型会把假人的脸一起搬进结果（产品上会长出一张脸）。在 i2i 提示词里直接划定参考图的可用范围，不用先修图：

```
Use <Picture 2> as the product she is holding. IMPORTANT — <Picture 2> shows the
product displayed on a mannequin head. Use <Picture 2> ONLY for the product itself:
the identical color, the identical texture, the identical pattern, the identical
size and proportions. The product must be a COMPLETELY EMPTY <品类> with NO mannequin
head, NO mannequin face, NO face of any kind anywhere on or inside it — only
<只保留的部分> visible.
```

结尾补一句 `No mannequin head. No face on the product. No face on any object.`

备选（多花一次生图，仅在隔离失败时用）——先用编辑指令做一张干净商品图：

```
Edit this product photo: remove the mannequin head and the mannequin's face
completely. Delete every trace of the mannequin — no face, no eyes, no skin,
no neck, no shoulders, no chest, no background lettering, no watermark.
What must remain is ONLY the wig itself: a single empty hairpiece ...
```

**完整示例**见 [`../cases/case-01-user-assets-ugc.md`](../cases/case-01-user-assets-ugc.md)、[`../cases/case-02-live-commerce-product-pitch.md`](../cases/case-02-live-commerce-product-pitch.md) 和 [`../templates/prompts/TVC01_frame_example.txt`](../templates/prompts/TVC01_frame_example.txt)。

---

## 通道二：即梦 `seedream_5.5`

CLI：`C:\Users\49707\bin\dreamina-canvas.exe`（可用环境变量 `DREAMINA_BIN` 覆盖）。需要即梦账号已登录（`dreamina-canvas auth status` 返回 `loggedIn: true`）。

| 项 | 值 | 注意 |
|---|---|---|
| 模型 | `seedream_5.5` | 备选 `seedream_5.0_pro`（更稳）/ `seedream_5.0_flash`（更快） |
| 模式 | `t2i`（文生图）/ `i2i`（图生图） | 有参考图时必须用 `i2i` |
| 参考图 | ≤ 10 张 | 母图 + 产品图通常 2 张就够 |
| 提示词 | ≤ 5000 字符 | 远松于 H3-Image 的 2000 |
| 比例 | `9:16` `1:1` `3:4` `16:9` `4:3` `2:3` `3:2` `21:9` | 竖版 UGC 用 `9:16` |
| 分辨率 | `1.5K`（免费）/ `2K` `3K`（需 VIP） | 默认用 `1.5K`，够用 |
| 价格 | 约 4 积分/张 | 比视频便宜一个量级 |
| 落地位置 | 本地 PNG | 直接喂给视频模型，不需要公网中转 |

```bash
# 母图（文生图，一次出 3 张挑）
python scripts/gen_image_jimeng.py \
  --prompt-file ref/master_prompt.txt \
  -n 3 --ratio 9:16 --resolution 1.5K \
  -o ref/master.png

# 首帧（i2i 多图参考）
python scripts/gen_image_jimeng.py \
  --prompt-file prompts/A01_frame.txt \
  -r ref/master.png -r ref/product.png \
  --ratio 9:16 --resolution 1.5K \
  -o frames/A01.png
```

`-r` 的顺序即提示词里 `<Picture 1>`、`<Picture 2>` 的顺序。

即梦 CLI 按「画布 → 节点」工作，同一画布里会留下节点记录，这是正常副作用，不影响使用。

**内置 help 可能滞后于后端**——help 里没列的模型版本，直接试一次再下结论。

---

## 通道三：小云雀 CLI（xyq）`Seedream 5.5`

apiz 或即梦余额不足时的备用通道，模型同样是 Seedream 5.5，按积分计费（约 4 积分/张）。CLI 由 xyq skill 的 `scripts/ensure-cli.js` 定位，通常在 `C:/Program Files/nodejs/node_modules/@pippit-dev/cli/bin/pippit-tool-cli.exe`。

```bash
CLI="C:/Program Files/nodejs/node_modules/@pippit-dev/cli/bin/pippit-tool-cli.exe"
"$CLI" get-credit-balance
"$CLI" generate-image --prompt "$(cat prompts/A01_frame.txt)" \
  --model "Seedream 5.5" \
  --image ref/model.png --image ref/product.png \
  --ratio 3 --resolution 1.5K --source workbuddy
# 返回 thread-id / run-id 后异步轮询，结果自动下载
"$CLI" query-result --thread-id "<thread>" --run-id "<run>" --download-dir frames/
```

- `--ratio 3` 即 9:16；`--resolution 1.5K`
- 水印开关是账号级设置，不想留水印先 `"$CLI" watermark off`
- 完整跑通示例见 [`../cases/case-03-salon-mannequin-h3.md`](../cases/case-03-salon-mannequin-h3.md)

---

## 秘塔自带的生图接口不要用

`MiniMax-H3-Image` 需要商务单独开通免费生图权限，未开通返回 `402 image_trial_exhausted`，反复重试只会白跑。用 apiz 或即梦。

---

## 生图的通用原则

1. **首帧必须 i2i，不能文生图。** 文生图出来的脸和母图只是「像」，不是「同一个人」，视频一运动就会漂。
2. **一张首帧只从一张母图派生。** 在同一张有问题的首帧上反复改，人脸会越漂越远，最后像换了个人。不行就回母图重来。
3. **手在画面里就在提示词里写死手部解剖。** 视频模型救不了畸形的手。
4. **产品要和实物一样。** 形状、颜色、包装文字、左右镜像都要对。
5. **出多张让用户挑。** `-n 3` 或多跑几次，不要自己拍板就用第一张。
6. **审完再进下一步。** 首帧不过审，视频再贵也是白花。
