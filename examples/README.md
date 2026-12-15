# 样例产物

所有视频都已压缩到 500 KB 以内，可直接在 GitHub 上预览。压缩脚本：[`../scripts/compress.py`](../scripts/compress.py)。

| 文件 | 内容 | 体积 |
|---|---|---|
| `HW02_happywan_put_on_wig.mp4` | 首尾帧串联：手拿假发 → 戴上假发（案例 4） | 481 KB |
| `HW01_happywan_wig.mp4` | HappyWan 夸张表演版（案例 1） | 268 KB |
| `E2E_A01_jimeng_to_h3.mp4` | 即梦 → H3 全链路（案例 2） | 183 KB |
| `V01_480p_fixed_sample.mp4` | Context IR 修复后（案例 3） | 150 KB |
| `T03_768p_sample.mp4` | Context IR 换装事故，反面教材（案例 3） | 233 KB |

完整的参数、命令、复盘见 [`../cases/`](../cases/)。

## `HW02_happywan_put_on_wig.mp4`

**首尾帧串联（i2va）** showcase：展示「把假发戴上」这个过程本身，而不是展示结果。

1. 首帧 = 即梦 `i2i` 产物：手拿黑色蕾丝假发举在脸旁
2. 尾帧 = 再用即梦 `i2i`，**传首帧当参考图**派生：假发已戴好，双手出画
3. 首帧 + 尾帧一起喂给 HappyWan（`model=happywan`，480p / 9:16 / 8 秒 / 带音频，209.84 积分）

![16 帧网格](HW02_happywan_put_on_wig_16frames.jpg)

配套文件：

- `HW02_firstframe_holding.jpg` — 首帧（手拿假发）
- `HW02_lastframe_worn.jpg` — 尾帧原图（假发戴好）
- `HW02_lastframe_vs_tail.jpg` — 成片末帧 vs 尾帧原图并排，几乎逐像素对齐
- `HW02_happywan_put_on_wig_16frames.jpg` — 抽 16 帧的密集网格
- `HW02_hands_row1.jpg` / `HW02_hands_row2.jpg` — 前 12 帧手部放大逐帧核验图

表现：举起假发 → 甩过头顶 → 拉下来 → 抹发际线 → 拨卷发 → 手出画，全程连续渐变无硬切，16 帧同脸同衣同景。手部放大核验 5 指齐全无粘连。音频转录：`Okay. Watch this. Boom. Hairline? What hairline?`

**关键约束**：HappyWan 的首尾帧与参考图互斥，所以这条任务**没有** `references` 字段——人物一致性靠「尾帧由首帧 i2i 派生」+「提示词写死人物外貌」兜住。脚本已加拦截，同时带首尾帧和参考图会直接报错。

## `HW01_happywan_wig.mp4`

阿里百炼 HappyWan（Wan 4.0）经秘塔原生接口 `model=happywan` 生成，2026-12-15 实跑。

1. 即梦 Seedream 5.5 `i2i` 把人物改成年轻黑人女性、商品改成黑色蕾丝假发
2. 该图作首帧喂给 HappyWan，480p / 9:16 / 6 秒 / 带音频，157.38 积分

配套文件：

- `HW01_char_wig_source.jpg` — 生图产物（年轻黑人女性 + 黑色蕾丝假发 + 白办公室）
- `HW01_char_wig_candidates.jpg` — 三张候选首帧并排
- `HW01_happywan_wig_sheet.jpg` — 首帧 + 5 个时间点抽帧的审片图
- `HW01_happywan_wig_18frames.jpg` — 抽 18 帧的密集网格
- `HW01_happywan_wig_hands_row1.jpg` / `_row2.jpg` — 手部放大逐帧核验图

表现：18 帧全程同一张脸、同一件灰 T、同一顶黑卷发假发、同一间白办公室，无换装无换景。表情从平静 → 瞪眼 → 张嘴惊叫 → 龇牙 → 大笑，夸张幅度足够做 UGC 口播。音频转录：`Stop girl, your hairline is going.`（台词出入不影响，口型和出声都到位）。

**注意**：HappyWan 的 `first_frame` 不能和参考图（`reference_image`）混用，要么首帧模式、要么多图参考模式，二选一。

## `E2E_A01_jimeng_to_h3.mp4`

即梦 Seedream 5.5 → H3 的端到端产物，2026-12-15 在全新目录从零跑通：

1. 即梦 `t2i` 生成母图（`E2E_master.jpg`）
2. 即梦 `i2i` 带母图做参考生成首帧（`E2E_firstframe.jpg`）
3. 首帧 + 母图喂给 H3 生成 4.5 秒视频

配套文件：

- `E2E_master_vs_frame.jpg` — 母图与首帧并排（同一张脸、同一件灰 T、同一间白办公室，只多了杯子）
- `E2E_A01_18frames.jpg` — 抽 18 帧的密集网格，用来检查中途有没有跳变
- `E2E_A01_jimeng_to_h3_sheet.jpg` — 首帧 + 5 个时间点抽帧的审片图

18 帧全程同一张脸、同一件灰 T、同一只白杯子、同一间白办公室，口型跟着台词同步，无换装无换景。

## `V01_480p_fixed_sample.mp4`

Context IR 修复后的产物：IR 带着首帧一起跑，扩写出的服装/背景严格跟随首帧。

- `V01_480p_fixed_sample_sheet.jpg` — 首帧 + 5 个时间点抽帧的审片图
- `V01_480p_fixed_sample_18frames.jpg` — 抽 18 帧的密集网格

全程 4.5 秒，18 帧全是同一件浅灰 V 领、同一间白橱柜厨房、同一张脸，无换装无换景。

## `T03_768p_sample.mp4`（反面教材）

修复**之前**的产物，留着做对照：人物在 **1.04 秒处硬切**，灰色 V 领 + 白厨房 → 米色针织衫 + 木色橱柜 + 冰箱。

根因：当时的 `--ir-first` 只把纯文本交给 Context IR，没传首帧。IR 看不到画面，就凭空编了一套「米色针织衫 + 木色橱柜」，这段描述和真实首帧直接打架，模型前 1 秒跟首帧，之后文本条件占上风，就切了。

`T03_768p_sample_sheet.jpg` 是当时的审片图，5 个抽帧点分别是 0.45s、1.34s、2.24s、3.14s、4.03s —— 第一格在切换前、后四格在切换后，能看出这个断层。

**规避**：跑 `--ir-first` 时让首帧和参考图一起进 IR（现在的脚本默认这么做），并核对扩写结果里的服装/场景跟首帧一致再生成。
