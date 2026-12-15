# 案例 2：即梦 → H3 全链路（从零跑通一条口播 UGC）

**目标**：验证整条链路在干净目录下能一次跑通：即梦生母图 → 即梦 i2i 生首帧 → H3 出带音画同步的视频。

**这是「最小可跑」的完整样板**。想照着做一条新片子，从这里抄参数。

**成本**：即梦母图 4 积分 + 首帧 4 积分 + H3 480p/4.5 秒 ≈ 31 积分。

---

## 产物

**成片**：[`examples/E2E_A01_jimeng_to_h3.mp4`](../examples/E2E_A01_jimeng_to_h3.mp4)（480p / 9:16 / 4.5 秒 / 带音轨 / 183 KB）

<div align="center">
  <img src="../examples/E2E_A01_18frames.jpg" width="700" alt="H3 18 帧密集网格">
  <br><sub>18 帧全程同一张脸、同一件灰 T、同一只白杯子、同一间白办公室，口型跟着台词同步</sub>
</div>

---

## 链路拆解

### 第 1 步：即梦 t2i 生成母图

母图**不传参考图**，纯文生图——这样出来的是一张全新的脸，不会跟参考图里的人撞脸。

```bash
python scripts/gen_image_jimeng.py \
  --prompt-file ref/master_prompt.txt \
  --ratio 9:16 --resolution 1.5K \
  -n 3 -o ref/master.png
```

产出 `master_1.png` ~ `master_3.png`，3 张并排给用户挑，选定后复制成 `ref/master.png`。

母图提示词要点：

- 竖版 9:16、手机自拍视角、半身入镜
- 明亮自然光，保留一两样有特色的物件（百叶窗、绿植）
- **表情放松中性、眼睛睁开**——母图不要大笑也不要皱眉，后面的表情都从这张脸演变
- 写清衣服（AI 最容易漏）
- 明确 `no text, no watermark, no phone screen`

产物：[`examples/E2E_master.jpg`](../examples/E2E_master.jpg)

### 第 2 步：即梦 i2i 生成首帧

首帧**必须带母图做参考**，纯文生图的首帧喂进视频脸会漂。

```bash
python scripts/gen_image_jimeng.py \
  --prompt-file prompts/A01_frame.txt \
  -r ref/master.png \
  -o frames/A01.png \
  --ratio 9:16 --resolution 1.5K
```

首帧提示词的结构（这是 `templates/prompts.md` 的通用骨架）：

```
<Picture 1> 是母图，<Picture 2> 是产品图。

基于 <Picture 1> 保持完全相同的人物脸型、五官、发型、肤色和服装，
保持完全相同的场景、光线方向和机位。

[具体动作描述]：[她正在做什么，手里拿着什么]

产品必须和 <Picture 2> 完全一致：形状、颜色、包装上的文字，
不能变形、不能改字、不能左右镜像。

竖版 9:16，真人手机随手拍的质感，不要精修感。
```

**首帧和母图的差异要小**。这个案例里首帧只是手里多了一只白杯子，其余完全一致：

<div align="center">
  <img src="../examples/E2E_master_vs_frame.jpg" width="560" alt="母图与首帧并排对比">
  <br><sub>左：母图　右：首帧。同脸、同灰 T、同白办公室，只多了杯子</sub>
</div>

产物：[`examples/E2E_firstframe.jpg`](../examples/E2E_firstframe.jpg)

### 第 3 步：MiniMax-H3 生成视频

```json
{
  "id": "A01",
  "prompt_file": "prompts/A01_video.txt",
  "duration": 5,
  "resolution": "480p",
  "ratio": "9:16",
  "fast_mode": false,
  "context_ir_enabled": true,
  "generate_audio": true,
  "generate_tail_frame": true,
  "first_frame": "frames/A01.png",
  "references": [
    {"path": "ref/master.png", "role": "reference_image"}
  ]
}
```

```bash
python scripts/gen_video.py jobs/batch1.json clips/ --estimate
python scripts/gen_video.py jobs/batch1.json clips/ --poll 8
```

**母图同时作为 `first_frame` 和 `reference_image` 传**，双重锚定身份。MiniMax-H3 允许首帧/尾帧和参考图混传。

### 第 4 步：审片

```bash
python scripts/review_sheet.py clips clips/ --out review/ --master ref/master.png --points 5
```

得到 `review/A01_sheet.jpg`（首帧 + 5 个时间点），以及 `review/A01/` 里原尺寸抽帧。

逐项核对：

- [x] 同一个人——5 帧都是同一张脸
- [x] 衣服和场景没中途换
- [x] 台词完整
- [x] 口型同步
- [x] 没有自带字幕

---

## 复盘：这个案例确立了 4 条规矩

1. **生图和视频用两个不同的服务**：即梦生图（4 积分/张），秘塔 H3 出视频。理由见 `SKILL.md` 的「生图路线怎么选」——秘塔自带的 H3-Image 接口需要商务开通，没开通就是 402。
2. **母图 t2i，首帧 i2i。** 顺序不能反：i2i 需要一张母图当锚。
3. **首帧 + 母图一起喂给视频。** 只给首帧，脸会漂。
4. **首帧和母图的差异越小越好。** 只加一个道具（这里是白杯子），不要既换衣服又换场景。

## 一个诚实的观察

H3 的表情幅度比 HappyWan 小不少——这是模型差异，不是提示词写得不好。想要「戏剧化」的大表情，从一开始就选 HappyWan，别用提示词硬拗。对比见 [案例 1](case-01-happywan-wig.md)。
