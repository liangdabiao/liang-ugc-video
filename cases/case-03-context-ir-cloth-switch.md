# 案例 3：Context IR 换装事故（反面教材）

**这一版是错的，留着当反面教材。**

**症状**：视频前 1 秒人物穿灰色 V 领、站在白橱柜厨房；**1.04 秒硬切**成米色针织衫 + 木色橱柜 + 冰箱。

<div align="center">
  <img src="../examples/T03_768p_sample_sheet.jpg" width="820" alt="换装事故审片图">
  <br><sub>抽帧点 0.74s / 2.23s / 3.72s——正好一格在切换前、两格在切换后，断层一眼可见</sub>
</div>

**产物**：[`examples/T03_768p_sample.mp4`](../examples/T03_768p_sample.mp4)（768P / 4.5 秒）

---

## 根因

当时的 `--ir-first` 流程是：

```
提示词（纯文本）──→ Context IR 扩写 ──→ 用扩写结果生成视频
```

**首帧没有进 IR。**

IR 只看到一句文本，看不到画面，于是**自己编了一套场景描述**：

```
integrated_multimodal_description: [Shot 1] Cinematic, vertical candid iPhone
front-camera selfie style, the woman in a beige knit sweater standing in a
warm wooden kitchen with a refrigerator behind her ...
```

而真实首帧里是**浅灰 V 领 + 白橱柜厨房**。

于是模型前 1 秒跟首帧走（首帧是图像条件，权重高），1 秒后文本条件占上风，**硬切**。不是渐变，是切换——因为两个条件描述的是两套完全不同的画面。

---

## 修复

IR 必须**带着首帧一起跑**，让它照着真实画面写描述。

```python
# ❌ 修复前：只传文本
prompt = load_prompt(job)
task_id = context_ir({
    "model": "MiniMax-H3",
    "content": prompt,          # ← 只有字符串
    "duration": duration,
    "ratio": ratio,
})

# ✅ 修复后：用 build_content()，首帧 + 参考图 + 文本一起进
prompt = load_prompt(job)
content = build_content(
    prompt,
    references=job.get("references"),
    first_frame=job.get("first_frame"),
    last_frame=job.get("last_frame"),
)
task_id = context_ir({
    "model": "MiniMax-H3",
    "content": content,         # ← 图像 + 文本
    "duration": duration,
    "ratio": ratio,
})
```

修复后重跑：

<div align="center">
  <img src="../examples/V01_480p_fixed_sample_18frames.jpg" width="700" alt="修复后 18 帧">
  <br><sub>全程 4.5 秒，18 帧全是同一件浅灰 V 领、同一间白橱柜厨房、同一张脸，零漂移</sub>
</div>

**产物**：[`examples/V01_480p_fixed_sample.mp4`](../examples/V01_480p_fixed_sample.mp4)

---

## 三条可迁移的规则

### 规则 1：任何「扩写/增强」环节都必须带上视觉条件

只要是让模型**重述画面**的环节（IR 扩写、字幕生成、分镜细化），就必须把首帧喂进去。否则它会凭空编。

### 规则 2：审 IR 结果时，盯服装和场景两行

IR 输出长这样：

```
integrated_multimodal_description: [...]
overall_soundscape: [...]
non_diegetic_music: N/A
```

逐字核对第一段里的**衣服、发型、背景、道具**是否跟首帧一致。对不上就**不要拿去生成**——先去修首帧，或者把 IR 输出里的服装/场景改回来。

改 IR 输出比改首帧便宜得多（IR 一次 8.74 积分，重新生图要 4 积分但可能反复）。

### 规则 3：换装是硬切，不是渐变，所以缩略图审片容易漏

审片时重点对比**第一格和最后一格**。中间几秒的变化在缩略图里不显眼，但观众一眼就能看出衣服变了。养成习惯：审片图的第一格和最后一格，永远并排看。

---

## 延伸：手部穿帮也是同一类问题

[案例 1](case-01-happywan-wig.md) 的第一版手畸形，根因跟这里是同一个家族——**条件之间不一致**。

IR 那个是「文本描述 vs 图像内容」打架；手那个是「提示词说的手势 vs 图像里画的手」打架。

共同的解法：**让约束在生成图像的环节就落到位**（在 i2i 提示词里写死手部解剖），不要指望下游的视频模型去修上游的图。
