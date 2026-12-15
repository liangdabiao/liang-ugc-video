# 案例 4：首尾帧串联——展示「把假发戴上」的过程

**模型**：HappyWan（秘塔兼容端点）
**产出**：`examples/HW02_happywan_put_on_wig.mp4`（480p / 9:16 / 8 秒 / 带音轨，209.84 积分）

这个案例来自用户的一个关键反馈：

> 「你的首帧不应该是马上带上假发了，首帧应该就是手拿着假发那个，尾帧才是带上假发，因为我想展示的是这个带上的过程」

## 为什么这个反馈很重要

之前做 HW01 时，我把「戴上假发」的状态图直接当首帧，结果模型只能演一个静态的产品展示镜头——**用户想看的是「戴上」这个动作本身，不是结果**。

**首尾帧串联（i2va）才是展示过程的正解**：首帧给状态 A，尾帧给状态 B，模型自己演中间的连续动作。

## 两张图怎么来的

| | 首帧（状态 A） | 尾帧（状态 B） |
|---|---|---|
| 文件 | `_hw2/frames/HW_char_wig_3.png` | `_hw2/frames/HHWw2_2.png` |
| 状态 | 手拿假发举在脸旁 | 假发已戴好，双手出画 |
| 来源 | 即梦 i2i（母图 + 手部约束） | 即梦 i2i，**传首帧当参考图**派生 |
| 尺寸 | 1080×1920 | 1080×1920（必须完全一致） |

尾帧用首帧当参考图 i2i 派生，是保证身份/服装/场景/光线天然锁死的关键。提示词重点写了两条：

1. **蕾丝边不能像发带**——第一次生成出来蕾丝太宽太显眼，像贴在额头上的一条带子。改成「2-3 毫米宽、半透明、与肤色融合、边缘不可见、有 baby hair 过渡」。
2. **双手完全出画**——尾帧不需要手，避免给模型额外的自由度。

## 生成命令

```bash
# ① 尾帧：传首帧当参考图 i2i 派生
python scripts/gen_image_jimeng.py \
  --prompt-file _hw2/prompts/hw_char_wearing_wig.txt \
  -r _hw2/frames/HW_char_wig_3.png \
  -o _hw2/frames/HWw2.png --ratio 9:16 --resolution 1.5K -n 3

# ② 预估
python scripts/gen_video.py jobs_hw02.json clips/ --estimate
# HW02 happywan 480p 8s 预估积分 209.84

# ③ 生成
python scripts/gen_video.py jobs_hw02.json clips/ --poll 8
```

jobs 文件（**注意没有 `references`**）：

```json
[
  {
    "id": "HW02",
    "model": "happywan",
    "prompt_file": "prompts/HW02_video.txt",
    "duration": 8,
    "resolution": "480p",
    "ratio": "9:16",
    "generate_audio": true,
    "first_frame": "frames/HW_char_wig_3.png",
    "last_frame": "frames/HWw2_2.png"
  }
]
```

## HappyWan 的硬约束：首尾帧与参考图互斥

API 文档写得很明确：

> 首尾帧不可与参考素材混用；首尾帧模式与多模态参考模式互斥，不能在同一请求中混用。

所以走首尾帧时**母图不能再当 `reference_image` 传**。人物一致性靠三件事兜住：

1. 尾帧用首帧 i2i 派生（身份、服装、场景、光线全继承）
2. 提示词里逐条写死人物外貌（脸型、肤色、唇形、眉形、瞳色、具体服装）
3. 首尾帧两张都审过

脚本里已经加了拦截：HappyWan 任务同时带 `first_frame`/`last_frame` 和 `references` 会直接报错退出，不会白提交。

## 提示词：必须写清中间的连续动作

只给首尾两张图不够，模型可能硬切或一笔带过。关键是描述**完整的连续动作链**：

```
The whole video is one continuous action: she lifts the black curly wig up from beside
her face, swings it over the top of her head, pulls it down onto her scalp with both
hands, then presses and smooths the front hairline with her fingertips so the lace
melts into her own hairline. She pats and fluffs the curls on both sides, then lowers
her hands out of frame.
```

再配一段表情变化线（得意坏笑 → 瞪眼惊喜 → 满足微笑）和手部解剖约束。

## 审片结果

![16 帧网格](../examples/HW02_happywan_put_on_wig_16frames.jpg)

| 检查项 | 结果 |
|---|---|
| 首帧 = 手拿假发 | ✅ 第 1 帧就是举着假发 |
| 尾帧 = 戴上假发 | ✅ 末帧与尾帧原图几乎逐像素对齐 |
| 过程是渐变不是硬切 | ✅ 举起 → 甩过头顶 → 拉下来 → 抹发际线 → 拨卷发 → 手出画 |
| 人脸不漂 | ✅ 16 帧同脸同衣同景 |
| 手部逐帧核验 | ✅ 前 12 帧手部放大 2 倍，5 指齐全、互不粘连、关节正常、无穿模 |
| 台词完整 | ✅ `Okay. Watch this. Boom. Hairline? What hairline?` |
| 无字幕 | ✅ |

尾帧对齐对比（左=成片末帧，右=尾帧原图）：

![尾帧对齐](../examples/HW02_lastframe_vs_tail.jpg)

手部逐帧放大（前 6 帧）：

![手部 row1](../examples/HW02_hands_row1.jpg)

## 成本

| 项 | 数值 |
|---|---|
| 时长 / 分辨率 | 8 秒 / 480p |
| 消耗 | 209.84 积分（≈ ¥1.44） |
| 单价 | 26.23 积分/秒 |

比 HW01（6 秒 157.38 积分）贵是因为时长更长——**要演完整过程就得多给秒数**，8 秒是「举起+戴上+整理+一句台词」的最小可用长度。

## 复盘

1. **「展示过程」和「展示结果」是两种完全不同的需求。** 用户说「我想展示这个过程」时，必须用首尾帧，不能只给结果态首帧。
2. **尾帧优先用首帧 i2i 派生**，比文生图稳得多。
3. **提示词要写动作链，不是写状态。** 首尾两张图只提供端点，中间全靠提示词描述。
4. **审片要多看一条**：首帧对不对状态 A，末帧对不对状态 B，中间有没有硬切。
5. **同一人物的两个状态，首尾帧的构图尽量接近**（人物在画面里的位置、镜头高度），否则模型会为了「衔接」而拉镜头，反而显得假。
