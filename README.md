# liang-ugc-video

**用 AI 拍一条像真人随手拍的 UGC 视频。**

你给几张参考照片和一句想说的话，它产出一条竖屏短视频：一个真人对着镜头自然地说着台词，手上拿着你的产品，全程不露破绽。

<p align="center">
  <a href="#这是什么">这是什么</a> ·
  <a href="#长什么样">长什么样</a> ·
  <a href="#原理为什么它能拍得像真人">原理</a> ·
  <a href="#工作流程">工作流程</a> ·
  <a href="#怎么用">怎么用</a> ·
  <a href="#成本">成本</a>
</p>

<p align="center">
  <img src="examples/workflow.png" width="100%" alt="UGC 视频生成流程">
</p>

---

## 这是什么

UGC（User Generated Content）就是普通人在手机上随手拍的那种内容——不像广告片那么精致，反而更像"我朋友在跟我说这个好用"。这类内容在带货、社媒起号、App 推广里转化率往往比精修广告高。

问题是：真人出镜要约人、化妆、找场地、拍几十条、重拍，最后还要剪。成本和时间都卡死大多数小团队。

这个 skill 把这件事拆成第 0–7 步，每一步都规定好要做什么、产出什么文件、什么标准算过。每一步都做成可执行、可检查、可返工的流程，AI 负责执行，你负责拍板。

**它不是一个 API 封装，是一套带审片关口的制作 SOP。**

**适合谁：** 想做带货口播、社媒起号内容、App 推广短片，但请不起演员、租不起场地、耗不起重拍时间的人。

---

## 长什么样

### 案例 1：展示自己戴假发的效果

🎬 **[`examples/TVC01.mp4`](examples/TVC01.mp4)** · 480p / 9:16 / 6.04 秒 / 带音轨 / 388 KB

<p align="center">
  <img src="examples/TVC01_grid12.jpg" width="900" alt="成片 12 帧">
  <br><sub>12 帧全程同一张脸、同一件奶白针织衫、同一顶深栗色大卷假发、同一个咖啡店</sub>
</p>

台词：`Okay, look at these curls. I cannot stop touching them. Link in my bio.`

<p align="center"><img src="examples/TVC01_firstframe.jpg" width="240" alt="首帧">
  <sub>首帧</sub>
</p>

<p align="center"><img src="examples/TVC01_hands.png" width="240" alt="手部核验">
  <sub>手部放大核验</sub>
</p>

### 案例 2：像直播间一样把商品拿在手里讲

🎬 **[`examples/TVC02.mp4`](examples/TVC02.mp4)** · 480p / 9:16 / 6.04 秒 / 带音轨 / 316 KB

<p align="center">
  <img src="examples/TVC02_grid12.jpg" width="900" alt="成片 12 帧">
  <br><sub>头上戴一顶同款，手里举一顶空发套对着镜头讲；内衬朝镜头，全程无假人脸</sub>
</p>

台词：`Okay look at this wig — look at these waves, they are so natural. I am literally wearing it right now. Link in my bio.`

<p align="center"><img src="examples/TVC02_firstframe.jpg" width="240" alt="首帧">
  <sub>首帧</sub>
</p>

<p align="center"><img src="examples/TVC02_hand_right.png" width="240" alt="右手核验">
  <sub>右手（举假发）</sub>
</p>

<p align="center"><img src="examples/TVC02_hand_left.png" width="240" alt="左手核验">
  <sub>左手（抚发丝）</sub>
</p>

### 案例 3：发廊场景 + 真人大小假人头（MiniMax-H3）

🎬 **[`examples/H3_01.mp4`](examples/H3_01.mp4)** · 480p / 9:16 / 6.59 秒 / 带音轨 / 253 KB

<p align="center">
  <img src="examples/H3_01_grid12.jpg" width="900" alt="成片 12 帧">
  <br><sub>同一张模特脸换进发廊；假人头按真人大小立在支架上；右手搭发顶，左手顺发丝</sub>
</p>

台词：`Look at these waves — so natural! This is the exact wig on my mannequin head. Link in my bio.`

<p align="center"><img src="examples/H3_01_firstframe.jpg" width="240" alt="首帧">
  <sub>首帧（小云雀 Seedream 5.5）</sub>
</p>

<p align="center"><img src="examples/H3_01_hands.png" width="360" alt="双手核验">
  <sub>双手核验：右手搭发顶，左手连前臂与袖口</sub>
</p>

完整链路见 [`cases/case-01-user-assets-ugc.md`](cases/case-01-user-assets-ugc.md)、[`cases/case-02-live-commerce-product-pitch.md`](cases/case-02-live-commerce-product-pitch.md) 和 [`cases/case-03-salon-mannequin-h3.md`](cases/case-03-salon-mannequin-h3.md)。

---

## 原理：为什么它能拍得像真人

<p align="center">
  <img src="examples/principle.png" width="100%" alt="工作原理">
</p>

**核心认知：视频的质量在出视频之前就已经定死了。**

视频模型是"顺着首帧往下演"，不是"重新想象一个画面"。所以：

1. **人脸来自参考图，不是重新生成的。** 首帧用 i2i（多图参考）生成，参考图当输入喂进去。纯文生图出来的脸只是"像"那个人，一动就漂；i2i 出来的才是"同一个人"。
2. **产品外观来自参考图。** 包装的形状、颜色、文字，都从商品图带进来，不会变形、不会左右镜像。
3. **提示词逐字对齐首帧。** 首帧穿奶白针织衫，提示词就不能写米色针织衫；对不上，模型会在一两秒后硬切——人物突然换衣服、背景突然换房间。
4. **手在生图阶段就管死。** 首帧的手是畸形的，视频里的手就是畸形的，而且会越动越离谱。所以生图提示词里显式写死"五指分明、不粘连、不穿过物体"，一次多出几张让用户挑。

剩下的是"为什么听起来像人"：

- **音画同步是模型原生能力。** 台词、口型、语气、环境声一次生成，不用后期配音再对嘴型。
- **提示词用英文写。** 英文提示词出的人脸更"普通人随手拍"，中文提示词出的人脸偏精致、像模特。
- **每段 6–8 秒，多段拼接。** 长镜头容易露馅，分段做反而更像随手连拍。

### 商品图带假人脸怎么办

商品图如果是**假人模特头戴着**拍的，模型会把假人的脸一起搬进结果——产品上会长出一张脸。

**不用先修图，在 i2i 提示词里三段隔离就够：**

```
Use <Picture 2> as the product she is holding. IMPORTANT — <Picture 2> shows the
product displayed on a mannequin head. Use <Picture 2> ONLY for the product itself:
the identical color, the identical texture, the identical size and proportions. The
product must be a COMPLETELY EMPTY <品类> with NO mannequin head, NO mannequin face,
NO face of any kind anywhere on or inside it — only <只保留的部分> visible.
```

结尾再补一句 `No mannequin head. No face on the product. No face on any object.`

案例 2 用的就是这个写法，一张图直出，没多花积分修图。

---

## 工作流程

| 步 | 做什么 | 谁拍板 | 产出 |
|---|---|---|---|
| 0 | 测通道、配密钥、定生产路线 | AI | `progress.md` |
| 1 | 定目的、受众、台词 | **用户** | `brief.md`、`script.md` |
| 2 | 找参考素材，反推提示词 | AI | `ref/reference_prompt.txt` |
| 3 | 做角色母图 / 产品图 | AI | `ref/master.png`、`ref/product.png` |
| 4 | 拆分镜，每段配一句话 | **用户** | `shots.md`、`jobs/*.json` |
| 5 | 按分镜做每段首帧 | AI | `frames/*.png` |
| 6 | 生成视频 | AI | `clips/*.mp4` |
| 6 | 审片核对（脸 / 手 / 产品） | AI + **用户把关** | `review/` |
| 7 | 剪辑成片 | AI | `final/ugc.mp4` |

**第 6 步里的审片是硬关口。** 审片不过就退回第 5 步重做首帧，不进下一步。AI 先自己逐帧核验（人脸漂移、手部畸形、产品变形、构图突变、音轨缺失），确认合格再交给用户看。

**分工原则：说什么由用户定，怎么拍得像真人由 AI 带。** 视频目的、给谁看、说什么、怎么分镜是用户的；反推角色、做母图、做首帧、写视频提示词、审片是 AI 的技术活。

不露脸的视频（只拍手和产品的开箱、演示）可以跳过第 2、3 步，第 5 步直接用产品图当首帧。

每一步的详细操作见 `steps/` 目录，进入某步时只读那一个文件。

---

## 三种生产路线

开工先判断用户手上有什么：

| 情况 | 路线 | 做法 |
|---|---|---|
| 用户有真人照片 | **A. 素材驱动** | 照片直接当母图，跳过第 3 步的生成 |
| 只有产品图，没有人像 | **B. 产品驱动** | 第 3 步只做产品图，第 5 步用产品图当首帧 |
| 两者都没有，要虚拟人 | **C. 生图驱动** | 先做母图，再基于母图做首帧 |

生图有两条通道，都支持多图参考：

| 通道 | 模型 | 特点 | 单价 |
|---|---|---|---|
| apiz（首选） | `gpt-image-2.6-flare` | 质量高，多图参考保脸保款稳 | 约 30 积分/张 |
| 即梦 | `seedream_5.5` | 便宜，本机 CLI，出图快 | 约 4 积分/张 |

> **参考图里有假人要注意。** 商品图如果是假人模特头戴着的，模型会把假人的脸一起搬进结果。先做一张去掉人脸的干净商品图再当参考。

---

## 视频模型

同一个 jobs 文件，改 `model` 字段就能切：

| | MiniMax-H3（默认） | HappyWan |
|---|---|---|
| 适合 | UGC 口播、多镜头成片、预算敏感 | 夸张表演、单条长镜头（可到 45 秒） |
| 音画同步 | 支持 | 支持 |
| 价格（480p） | 6.8 积分/秒 | 26.2 积分/秒 |
| 提示词增强 | 支持 Context IR | 不支持 |
| 升级 2K | 支持 | 不支持 |
| 首尾帧 + 参考图混用 | 支持 | 不支持，二选一 |

**默认 MiniMax-H3。** 用户明确要"表演夸张""一条长视频""带很多参考素材"且余额撑得住，才切 HappyWan。

**想展示过程**（戴上、拆开、倒入、试穿前后）时，用首尾帧串联：状态 A 当首帧、状态 B 当尾帧，模型自己演中间动作。两张图必须同人物、同服装、同场景、尺寸比例一致，尾帧用首帧 i2i 派生。详见 `steps/6-video.md`。

---

## 怎么用

### 在 Agent 里用

装好 skill 后直接说人话：

> 做一条 UGC 带货视频
> 用 HappyWan 做条口播，模特在咖啡店

skill 会自动加载，按第 0–7 步带你走：问需求 → 出提示词 → 生成 → 给你看 → 你点头 → 继续。每一步只做一步，每步产出都先自查再交给你。

### 直接跑脚本

```bash
cd .workbuddy/skills/liang-ugc-video

# ① 环境自检（全部免费，不扣分）
python scripts/metaso_api.py models
python scripts/metaso_api.py balance

# ② 生图：模特照 + 商品图 → 首帧（i2i 保脸保款）
python scripts/gen_image_apiz.py --prompt-file prompts/A01_frame.txt \
  -r ref/model.png -r ref/product.jpg \
  -o frames/A01.png --aspect-ratio 9:16 --size 1K --quality high

# ③ 生成视频：先预估积分，确认后再提交
python scripts/gen_video.py jobs/batch1.json clips/ --estimate
python scripts/gen_video.py jobs/batch1.json clips/ --poll 8

# ④ 审片 + 拼成片
python scripts/review_sheet.py clips clips/ --out review/ --master ref/model.png
python scripts/concat.py --out final/ugc.mp4 clips/A01.mp4 clips/B01.mp4
python scripts/compress.py final/ugc.mp4 --out-dir web/ --max-mb 1.0
```

jobs 文件长这样：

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
    "first_frame": "frames/TVC01_firstframe.png"
  }
]
```

脚本自动处理模型差异：分辨率转小写、音频开关挪到对应字段、剥离不支持的 fast_mode / Context IR / 2K 升级。

---

## 安装

Skill 装在**项目内** `.workbuddy/skills/liang-ugc-video/`，随项目走，不污染用户目录。

```
<project root>/
  .env                          # 密钥，不要提交
  .workbuddy/skills/liang-ugc-video/
```

项目根目录 `.env` 里写：

```
METASO_API_KEY=mk-xxxxxxxx
METASO_BASE_URL=https://metaso.cn
```

脚本查找顺序：环境变量 → `<project root>/.env` → `~/.metaso-ugc/.env`。

apiz 和即梦生图不需要这个密钥——走各自的 CLI，用各自的登录态。CLI 路径可用 `APIZ_BIN` / `DREAMINA_BIN` 覆盖。

---

## 成本

**视频（实测单价，1 张参考图，不含 Context IR）**

| 模型 | 480p | 720p | 1080p | 2K |
|---|---|---|---|---|
| MiniMax-H3 | 6.8/秒 | 10.2/秒（`768P`） | 15.9/秒 | 17.0/秒 |
| HappyWan | 26.2/秒 | 51.0/秒 | 102.0/秒 | — |

Context IR 8.74 积分/次；参考图前 5 张不收费，第 6 张起 4.37/张。

**生图**：apiz `gpt-image-2.6-flare` 约 30 积分/张；即梦 Seedream 5.5 约 4 积分/张。

**实测一条完整片**：apiz 生图 2 张（60）+ HappyWan 480p 6 秒（157.38）≈ **217 积分 ≈ ¥1.49**。只生 1 张首帧的片子约 187 积分 ≈ ¥1.29。

**策略**：试错阶段用 480p，审片通过后直出 2K。单段别超 15 秒，超过整条价格翻倍。

**精确报价**：`python scripts/metaso_api.py estimate --resolution 480p --duration 6 --image-count 1`（免费）。

---

## 目录结构

```
liang-ugc-video/
  SKILL.md                    主入口：铁律、流程总览、模型选择、花钱红线
  README.md                   本文件
  steps/                      第 0–7 步流程，每步一个文件
    0-setup.md                测通道、配密钥、定生产路线
    1-script.md               台词脚本
    2-reference.md            找参考素材 + 反推提示词
    3-master.md               角色母图 / 产品图
    4-shots.md                分镜 + 生成清单
    5-frames.md               每段首帧（i2i 多图参考）
    6-video.md                生成视频、审片、2K 升级、首尾帧串联
    7-edit.md                 剪辑成片
  templates/
    prompts.md                英文提示词模板（母图 / 首帧 / 手部约束 / 视频）
    prompts/                  真实案例的提示词与 jobs 实例
    jobs.example.json         批量任务文件示例
  references/
    video-models.md           视频模型参数、价格、硬约束
    image-backends.md         生图通道（apiz / 即梦）参数与调用
    metaso-api.md             秘塔开放平台完整 API 规范（已脱敏）
  cases/                      真实跑通的案例
    case-01-user-assets-ugc.md            展示自己戴假发的效果
    case-02-live-commerce-product-pitch.md  举着商品讲（直播式）
    case-03-salon-mannequin-h3.md          发廊场景 + 真人大小假人头（H3 通道）
  examples/                   样例产物
    TVC01.mp4 / TVC01_firstframe.jpg / TVC01_grid12.jpg / TVC01_hands.png
    TVC02.mp4 / TVC02_firstframe.jpg / TVC02_grid12.jpg / TVC02_hand_right.png / TVC02_hand_left.png
    H3_01.mp4 / H3_01_firstframe.jpg / H3_01_grid12.jpg / H3_01_hands.png
    workflow.png / principle.png
  scripts/
    metaso_api.py             秘塔平台客户端兼命令行
    gen_image_apiz.py         apiz GPT Image 2.6 Flare 生图
    gen_image_jimeng.py       即梦 Seedream 5.5 生图
    gen_video.py              批量生成视频
    review_sheet.py           审片对比图
    concat.py                 ffmpeg 拼成片
    compress.py               压缩视频体积
    check_links.py            校验文档引用
    make_readme_figures.py    生成本 README 的流程图与原理图
```

**完全自包含**：脚本、模板、案例、样例、参考文档都在本目录内，不依赖任何外部仓库或文件。

---

## 依赖

- Python 3.9+（只用标准库，Pillow 仅用于生成 README 配图）
- ffmpeg（审片拼图、成片拼接、视频压缩）
- 秘塔开放平台 API Key（生成视频）
- apiz CLI + 已登录账号，或即梦 CLI（`dreamina-canvas`）+ 已登录账号（生成图片，可选）

---

## License

MIT

本仓库为独立实现，不包含任何第三方项目代码或文件。

感谢 https://linux.do 社区支持
