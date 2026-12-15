# liang-ugc-video

<p align="center">
  <b>生成真人感 AI UGC 视频的 Agent Skill</b><br>
  <sub>视频：秘塔 MiniMax-H3 / HappyWan　生图：即梦 Seedream 5.5</sub><br>
  <sub>台词脚本 → 找参考 → 定妆母图 → 分镜 → 每段首帧 → 批量生成 → 审片 → 剪辑成片</sub>
</p>

<p align="center">
  <a href="#-快速看效果">看效果</a> ·
  <a href="#-它能干什么">能力</a> ·
  <a href="#-怎么用">用法</a> ·
  <a href="#-案例">案例</a> ·
  <a href="#-成本">成本</a> ·
  <a href="#-目录结构">目录</a>
</p>

<p align="center">
  <img src="examples/HW02_happywan_put_on_wig_16frames.jpg" width="900" alt="首尾帧串联：手拿假发到戴上假发">
  <br><sub>首尾帧串联（i2va）—— 手拿假发 → 戴上假发，8 秒演完整过程，16 帧同脸同衣同景</sub>
</p>

---

## 快速看效果

### 成片 1：首尾帧串联——展示「把假发戴上」的过程

<div align="center">
  <img src="examples/HW02_lastframe_vs_tail.jpg" width="720" alt="成片末帧与尾帧原图对比">
  <br><sub>左：成片末帧　右：尾帧原图。几乎逐像素对齐——首尾帧串联精准命中</sub>
</div>

🎬 **成片** → [`examples/HW02_happywan_put_on_wig.mp4`](examples/HW02_happywan_put_on_wig.mp4) · 480p / 9:16 / 8.0 秒 / 带音轨 / **481 KB**

台词（音频转录）：`Okay. Watch this. Boom. Hairline? What hairline?`

> **这一版的意义**：用户想看的是「戴上」这个动作本身，不是结果。所以首帧给「手拿假发」，尾帧给「已经戴上」，中间的连续动作由模型自己演。只给一张结果态首帧，模型只能演静态产品展示。

### 成片 2：HappyWan 夸张表演版（带货口播）

<div align="center">
  <img src="examples/HW01_happywan_wig_sheet.jpg" width="860" alt="HappyWan 审片图">
  <br><sub>左 1 = 首帧，右 5 = 0.6s / 1.8s / 3.0s / 4.2s / 5.4s 抽帧。表情：平静 → 瞪眼 → 张嘴惊叫 → 龇牙 → 闭眼大笑</sub>
</div>

🎬 **成片** → [`examples/HW01_happywan_wig.mp4`](examples/HW01_happywan_wig.mp4) · 480p / 9:16 / 6.0 秒 / 带音轨 / **268 KB**

台词（音频转录）：`Stop girl, your hairline is going.`

### 成片 3：H3 完整链路（即梦生图 → H3 视频）

<div align="center">
  <img src="examples/E2E_A01_18frames.jpg" width="700" alt="H3 18 帧">
  <br><sub>即梦 t2i 母图 → 即梦 i2i 首帧 → H3 生成。18 帧同脸同衣同景，口型同步</sub>
</div>

🎬 **成片** → [`examples/E2E_A01_jimeng_to_h3.mp4`](examples/E2E_A01_jimeng_to_h3.mp4) · 480p / 9:16 / 4.5 秒 / 带音轨 / **183 KB**

> 仓库里所有视频都压到了 500 KB 以内，可以直接在 GitHub 上预览，不会撑爆仓库体积。压缩脚本见 `scripts/compress.py`。

---

## 它能干什么

| 能力 | 说明 |
|---|---|
| **原生音画同步** | MiniMax-H3 直接生成台词和口型，不用另外配音、对嘴型 |
| **首尾帧 + 参考图混用** | 母图、产品图、首帧、尾帧可以一起传，角色和产品都锁得住 |
| **首尾帧串联展示过程** | 想看「戴上」「拆开」「倒入」这类**过程**而不是结果时，状态 A 当首帧、状态 B 当尾帧，模型自己演中间动作 |
| **双视频模型** | 同一个 jobs 文件改 `model` 就能切 MiniMax-H3（便宜、稳定）或 HappyWan（表情夸张、可到 45 秒、可喂 70 个参考素材） |
| **Context IR** | 独立的提示词增强接口，先审扩写后的分镜描述再生成（8.74 积分/次） |
| **尾帧串联** | 上一段的尾帧直接当下一段的首帧，动作接得上 |
| **2K 再生成** | 768P 审片通过后升级 2K，锁住已审过的动作 |
| **优先通道** | `fast_mode` 走优先通道，排队更快 |
| **即梦 i2i 多图参考** | 母图 + 产品图一起喂，生成的首帧同脸同衣同景同产品（纯文生图的脸会漂） |
| **生图视频解耦** | 生图走本机即梦（4 积分/张），视频走秘塔。互不占用额度，也不会被单一通道卡住 |

**生图不是这个项目的核心。** 用户自带照片时直接跳过生图（第 2、3 步），视频照跑。

本 skill 完全自包含：所有脚本、提示词模板、案例、样例、API 参考文档都在本目录内，不依赖任何外部仓库或文件。

---

## 怎么用

### 在 Agent 里用

直接说「我要做一条 UGC 视频」或「用 H3 / HappyWan 做条口播视频」就会触发。Skill 会一步步带你走：问需求 → 出提示词 → 生成 → 给你看 → 你点头 → 继续。

### 直接跑脚本

```bash
# ① 环境自检：账号状态、余额、可用模型、历史任务、积分流水（全部免费）
python scripts/metaso_api.py models
python scripts/metaso_api.py balance
python scripts/metaso_api.py tasks
python scripts/metaso_api.py transactions

# ② 生图：母图（文生图，一次出 3 张挑）
python scripts/gen_image_jimeng.py --prompt-file ref/master_prompt.txt -n 3 -o ref/master.png

# ③ 生图：首帧（母图 + 产品图，i2i 保脸保款）
python scripts/gen_image_jimeng.py --prompt-file prompts/A01_frame.txt \
  -r ref/master.png -r ref/product.png -o frames/A01.png

# ④ 生成视频：先预估积分，再提交
python scripts/gen_video.py jobs/batch1.json clips/ --estimate
python scripts/gen_video.py jobs/batch1.json clips/ --poll 8

# ⑤ 审片 + 拼成片
python scripts/review_sheet.py clips clips/ --out review/ --master ref/master.png
python scripts/concat.py --out final/ugc.mp4 clips/A01.mp4 clips/B01.mp4 --mute clips/B01.mp4

# ⑥ 压到能放进 GitHub 的体积
python scripts/compress.py final/ugc.mp4 --out-dir web/ --max-mb 1.0
```

切到 HappyWan 只需要在 jobs 文件里改一行：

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

脚本会自动处理参数差异：分辨率转小写、音频开关挪到 `model_parameters.generate_audio`、剥离 fast_mode / Context IR / 2K 升级。

### 安装

本 skill 装在**项目内** `.workbuddy/skills/liang-ugc-video/`，随项目走，不污染用户目录。

```
<project root>/
  .env                          # 密钥（不要提交）
  .workbuddy/skills/liang-ugc-video/
```

配置密钥（写在项目根目录的 `.env`）：

```
METASO_API_KEY=mk-xxxxxxxx
METASO_BASE_URL=https://metaso.cn
```

脚本查找顺序：环境变量 → `<project root>/.env` → `~/.metaso-ugc/.env`（兼容旧路径）。

即梦生图不需要这个密钥——它走本机 CLI，用即梦自己的登录态。CLI 默认在 `C:\Users\49707\bin\dreamina-canvas.exe`，可用环境变量 `DREAMINA_BIN` 覆盖。

---

## 案例

四个真实跑通的案例，参数、命令、产物、复盘全都写在里面。踩坑的部分照实写。

### 案例 1：假发带货（HappyWan 夸张表演版）

<div align="center">
  <img src="examples/HW01_char_wig_candidates.jpg" width="820" alt="三张候选首帧">
  <br><sub>即梦 i2i 改人物 + 改商品，3 张候选，最终采用第 3 张</sub>
</div>

**这一版的重点是手。** 第一版首帧的手是指头粘连成一团的废图——**这种图喂进视频，模型只会照着错的手继续生成错的手**，必须回生图环节重做。

修复靠的是在 i2i 提示词里写死手部解剖：

```
CRITICAL — the hand must be anatomically correct: exactly five fingers on the
visible hand, clearly separated from each other, natural finger lengths and
joints, thumb on the opposite side, correct number of knuckles, wrist bending
naturally toward the wig, no fused or merged fingers, no extra fingers, no
twisted fingers, no missing fingers, no hand passing through the hair. The
whole hand is fully visible and unobstructed, held slightly away from the
camera so the fingers are in focus and readable.
```

生成视频后还要**逐帧放大核验手部**：

<div align="center">
  <img src="examples/HW01_happywan_wig_hands_row1.jpg" width="820" alt="手部放大 1">
  <br><sub>9 帧手部放大检查（第 1 行）——5 指齐全、互不粘连、关节正常</sub>
</div>

👉 [完整案例：case-01-happywan-wig.md](cases/case-01-happywan-wig.md)

### 案例 2：即梦 → H3 全链路

<div align="center">
  <img src="examples/E2E_master_vs_frame.jpg" width="560" alt="母图与首帧对比">
  <br><sub>左：母图　右：首帧。同脸、同灰 T、同白办公室，只多了杯子</sub>
</div>

最小可跑样板：即梦 t2i 出母图 → 即梦 i2i 出首帧 → H3 出带音画同步的视频。

**首帧必须带母图做参考**，纯文生图的首帧喂进视频脸会漂。

👉 [完整案例：case-02-jimeng-to-h3.md](cases/case-02-jimeng-to-h3.md)

### 案例 3：Context IR 换装事故（反面教材）

<div align="center">
  <img src="examples/T03_768p_sample_sheet.jpg" width="820" alt="换装事故">
  <br><sub>抽帧点 0.74s / 2.23s / 3.72s——一格在切换前、两格在切换后，断层一眼可见</sub>
</div>

人物在 **1.04 秒硬切**：灰 V 领 + 白厨房 → 米色针织衫 + 木色橱柜 + 冰箱。

**根因**：Context IR 扩写时只收到了纯文本、没收到首帧，于是凭空编了一套「米色针织衫 + 木色橱柜」，这段描述跟真实首帧直接打架。

**修复**：IR 要用 `build_content()` 把首帧和参考图一起传进去，让它照着真实画面写描述。

👉 [完整案例：case-03-context-ir-cloth-switch.md](cases/case-03-context-ir-cloth-switch.md)

### 案例 4：首尾帧串联——展示「把假发戴上」的过程

<div align="center">
  <img src="examples/HW02_happywan_put_on_wig_16frames.jpg" width="900" alt="首尾帧串联 16 帧">
  <br><sub>举起假发 → 甩过头顶 → 拉下来 → 抹发际线 → 拨卷发 → 手出画，全程连续渐变无硬切</sub>
</div>

**这一版来自用户的一个关键纠正**：

> 「首帧不应该是马上带上假发了，首帧应该就是手拿着假发那个，尾帧才是带上假发，因为我想展示的是这个带上的过程」

**「展示过程」和「展示结果」是两种需求**。只给结果态首帧，模型只能演一个静态的产品展示镜头——展示不出「戴上」这个动作本身。

正确做法：**首帧 = 状态 A，尾帧 = 状态 B**，中间的连续动作靠提示词描述：

```
The whole video is one continuous action: she lifts the black curly wig up from beside
her face, swings it over the top of her head, pulls it down onto her scalp with both
hands, then presses and smooths the front hairline with her fingertips...
```

**尾帧怎么来的**：用首帧当参考图做即梦 `i2i` 派生——这样身份、服装、场景、光线天然锁死，尺寸也能对齐。

**HappyWan 的硬约束**：首尾帧与参考图互斥，所以这条任务**没有** `references` 字段。人物一致性靠「尾帧由首帧派生」+「提示词写死人物外貌」兜住。脚本已加拦截，同时带首尾帧和参考图会直接报错，不会白提交。

👉 [完整案例：case-04-first-last-frame-process.md](cases/case-04-first-last-frame-process.md)

---

## 成本

**视频（实测，1 张参考图，不含 Context IR）**

| 分辨率 | 5 秒 | 15 秒 | 超过 15 秒每秒 |
|---|---|---|---|
| 480p | 34.1 | 102.3 | 13.64 |
| 768P | 51.0 | 153.0 | 20.4 |
| 1080p | 79.55 | 238.65 | 31.82 |
| 2K | 85.0 | 255.0 | 34.0 |

Context IR 每次 8.74 积分；参考图前 5 张不收费，第 6 张起 4.37/张。

**H3 vs HappyWan**

| | MiniMax-H3 | HappyWan |
|---|---|---|
| 适合 | 默认。UGC 口播、多镜头成片、预算敏感 | 夸张表演、单条长镜头、需要多个参考素材 |
| 分辨率写法 | `480p` `768P` `1080p` `2K`（**768P/2K 大写**） | `480p` `720p` `1080p`（**全小写**） |
| 时长 | 4–30 秒（2K 最长 15 秒） | 2–45 秒整数 |
| 参考素材 | 图片 ≤ 9，可混用首帧/尾帧/参考图 | 图片 ≤ 50、参考视频 ≤ 10、参考音频 ≤ 10，总 ≤ 70；**首尾帧与参考素材互斥** |
| 音频开关 | 顶层 `generate_audio` | `model_parameters.generate_audio` |
| Context IR | 支持 | **不支持** |
| 2K 升级 | 支持 | 不支持 |
| 价格（480p） | 6.8 积分/秒 | 26.2 积分/秒 |

**生图**：即梦 Seedream 5.5 约 4 积分/张，`1.5K` 免费档就够用。

**首尾帧串联（i2va）实测**：HappyWan 480p 8 秒 = 209.84 积分（26.23 积分/秒），带音轨。演完整过程要比静态展示多给 3–4 秒。

**成本策略**：试错阶段用 480p（约 6.8 积分/秒），审片通过后直出 2K（约 17 积分/秒）。单段别超 15 秒，超过整条价格翻倍。

---

## 花钱的红线

**默认只用 `MiniMax-H3`。** 秘塔账号里还有 `happywan` 和 `seedance-2.0 / 2.5` 系列，**除非用户点名要求，否则一个都不许主动提交**。

| 模型 | 单价（每秒） | 一条 4 秒测试视频 |
|---|---|---|
| MiniMax-H3 | 6.8 积分 | ≈ ¥0.19 |
| happywan | 26.2 积分 | ≈ ¥0.72 |
| **seedance-2.5** | **260.7 积分** | **≈ ¥7.16** |

- **只查不试**：确认模型能不能用，用 `models` / `tasks` / `transactions` / `prices` / `estimate` —— 这些**全部免费**。只有 `video_generation` / `h3_context_ir` / `video_regeneration` / `image_generation` 四个写接口扣钱。
- **付费提交前先报绝对金额，等用户点头**。
- **已扣的钱主动报**，不埋在总结里。

> 真实事故：2026-12-15 有人为「挨个试一遍秘塔支持哪些模型」自行提交了 `seedance-2.5` 720p 4 秒任务，扣了 **1042.88 积分 ≈ ¥7.16**，用户从未授权，事后也没被主动告知。

---

## 目录结构

```
liang-ugc-video/
  SKILL.md                    主入口：能力速查、流程总览、贯穿全程的规矩
  README.md                   本文件
  steps/
    0-setup.md                测能力、配密钥、定生产路线
    1-script.md               台词脚本
    2-reference.md            找参考素材 + 反推提示词
    3-master.md               角色母图 / 产品图
    4-shots.md                分镜 + 生成清单
    5-frames.md               每段的首帧（即梦 i2i）
    6-video.md                MiniMax-H3 / HappyWan 生成、审片、2K 升级
    7-edit.md                 剪辑成片
  templates/
    prompts.md                英文提示词模板（母图调整 / 首帧 / 手部约束 / 视频）
    jobs.example.json         批量任务文件示例
  references/
    metaso-api.md             秘塔开放平台完整 API 规范（已脱敏，无真实 Key）
  cases/                      四个真实跑通的案例，含参数、命令、复盘
    README.md
    case-01-happywan-wig.md
    case-02-jimeng-to-h3.md
    case-03-context-ir-cloth-switch.md
    case-04-first-last-frame-process.md
  examples/                   样例产物（视频已压到 500 KB 以内）
  scripts/
    metaso_api.py             秘塔平台 API 客户端兼命令行：模型/余额/价格/任务/预估/2K 升级/Context IR
    gen_image_jimeng.py       即梦 Seedream 5.5 生图（t2i 文生图 / i2i 多图参考）
    gen_video.py              批量生成视频（MiniMax-H3 / HappyWan）+ 尾帧 + 2K 升级
    review_sheet.py           审片对比图
    concat.py                 ffmpeg 拼成片
    compress.py               压缩视频体积（放 GitHub / 网页预览用）
    check_links.py            校验文档里的图片和链接引用
```

**目录里没有外部依赖**：脚本、模板、案例、样例、API 文档全在内部，克隆下来就能用。

---

## 依赖

- Python 3.9+（只用标准库）
- ffmpeg（审片拼图、成片拼接、视频压缩用）
- 秘塔 H3 API Key
- 即梦 CLI（`dreamina-canvas`）+ 已登录的即梦账号

---

## 注意

- **生成用的提示词一律写英文。** 中文提示词生成的人脸更精致、更像模特；英文提示词更像普通人随手拍。跟用户沟通用他的语言。
- **首帧务必用 i2i 带母图做参考。** 纯文生图的首帧喂进视频脸会漂。
- **提示词的服装和场景必须跟首帧一致。** 对不上，视频会在一两秒后硬切——人物突然换衣服、背景突然换房间。
- **手部要在生图阶段就管住。** 首帧手畸形，视频模型只会把错的手动得更离谱。显式写死「5 指、分离、不穿模」。
- **一段视频别超过 15 秒。** 超过 15 秒整条价格翻倍（HappyWan 不受此限，可到 45 秒）。
- **视频走秘塔，不走即梦。** 即梦的 Seedance 2.5 报价 80 积分/条（720p 4 秒），H3 同样时长只要 27 积分还自带音画同步。
- 秘塔自带的 `MiniMax-H3-Image` 生图接口需要商务单独开通，未开通返回 `402 image_trial_exhausted`，别反复重试——用即梦。
- **HappyWan 的首尾帧不能和参考图混用**，二选一；且不支持 Context IR、fast_mode、2K 升级。
- **用户说想看「过程」就用首尾帧，别只给结果态首帧。** 状态 A 当首帧、状态 B 当尾帧，提示词里写完整的连续动作链。

## License

MIT

感谢 https://linux.do 社区支持