---
name: liang-ugc-video
description: 生成真人感 AI UGC 视频的完整工作流：定人设 → 找素材 → 做母图 → 分镜 → 每段首帧 → 生成视频 → 审片 → 剪辑成片。视频走秘塔开放平台（MiniMax-H3 默认，HappyWan 备用），生图走 apiz GPT Image 2.6 Flare 或即梦 Seedream 5.5。带货广告、社媒起号、推广 App、品牌内容都适用。用户说「做一条 UGC 视频」「AI UGC」「真人口播视频」「AI 达人视频」「带货视频」「用 H3 做视频」「用 HappyWan 做视频」时使用。
---

# AI UGC 真人视频：一步一步带你做

你要做的事：**让一个像真人的人，对着镜头自然地说一段话，手上拿着产品，全程不露破绽。**

难点不在调接口，在于三件事——**人不能变、话不能假、产品不能变形**。这个 skill 的所有步骤，都是为了守住这三条。

开工前先做第 0 步准备，然后按第 0–7 步（共 8 步）带用户走完。

> **想看完整链路怎么跑通的，看 `cases/`。** 里面是真实跑通的案例，从用户给的两张图到最后一条成片，参数、命令、审片结果全都有。

---

## 快速开始

用户已经有照片和商品图，想直接出一条带货视频时，按这个顺序做：

```bash
# ① 生图：拿模特照 + 商品图做 i2i，产出首帧（保住脸和款式）
python <skill>/scripts/gen_image_apiz.py \
  --prompt-file prompts/A01_frame.txt \
  -r ref/model.png -r ref/product.jpg \
  -o frames/A01.png --aspect-ratio 9:16 --size 1K --quality high

# ② 预估：这批视频要花多少钱
python <skill>/scripts/gen_video.py jobs/batch1.json clips/ --estimate

# ③ 生成：确认金额后提交，脚本自动轮询并下载
python <skill>/scripts/gen_video.py jobs/batch1.json clips/ --poll 8

# ④ 审片：抽帧拼图，逐帧放大查脸、查手、查产品
python <skill>/scripts/review_sheet.py clips clips/ --out review/ --master ref/model.png
```

完整示例（含每一步的提示词写法、参数、审片清单）见 [`cases/case-01-user-assets-ugc.md`](cases/case-01-user-assets-ugc.md)。

---

## 四条铁律

**① 生图决定视频的上限。**
首帧里的手是畸形的，视频里的手就是畸形的；首帧里的假发上长着一张脸，视频里就会一直带着。视频模型只会照着首帧继续生成，不会自动修好。**首帧不过审，绝不进第 6 步。**

**② 提示词必须逐字对齐首帧。**
首帧是奶白针织衫，提示词就不能写米色针织衫；首帧是咖啡店，提示词就不能写厨房。对不上，视频会在一两秒后硬切——人物突然换衣服、背景突然换房间。写完提示词，回头跟首帧对一遍服装、场景、发型。

**③ 手要在生图阶段就管住。**
i2i 提示词里显式写死：

```
exactly five fingers, clearly separated, natural finger lengths and joints,
no fused or merged fingers, no extra fingers, no hand passing through the hair
```

并要求手离镜头远一点、指头清晰可读。一次多出几张让用户挑，不要凑合。

**④ 可见手数量是首帧定死的契约。**
自拍镜头里举手机的那只手全程在画外，画面里能看见几只手，首帧有几只就是几只。视频中途凭空多出一只手——最典型的是一只手抓着产品、另一只手从画面边缘伸进来抚产品——就是穿帮，哪怕多出来那只手指完全正常。视频提示词里写死手数量，把每个动作绑定到那只可见的手，删掉 `her fingers` 这类无归属的动作词（模型会为它另造一只手），也删掉 `no sudden hand disappearing or popping into existence` 这类反向暗示。审片时**逐帧数手**，不只是看手长什么样。

---

## 流程总览

| 步 | 做什么 | 谁主导 | 产出 | 读这个文件 |
|---|---|---|---|---|
| 0 | 测能力、配密钥、定生产路线 | 你 | `progress.md` | `steps/0-setup.md` |
| 1 | 台词脚本 | 用户 | `brief.md`、`script.md` | `steps/1-script.md` |
| 2 | 找参考素材，反推提示词 | 你 | `ref/reference_prompt.txt` | `steps/2-reference.md` |
| 3 | 角色母图 / 产品图 | 你 | `ref/master.png`、`ref/product.png` | `steps/3-master.md` |
| 4 | 视频脚本（分镜） | 用户 | `shots.md`、`jobs/*.json` | `steps/4-shots.md` |
| 5 | 按分镜做首帧 | 你 | `frames/` | `steps/5-frames.md` |
| 6 | 生成视频 | 你 | `clips/` | `steps/6-video.md` |
| 7 | 剪辑成片 | 你 | `final/` | `steps/7-edit.md` |

不露脸的视频（只拍手和产品的开箱、演示）可以跳过第 2、3 步，第 5 步直接用产品图当首帧。

**怎么带用户：** 一次只做一步，进入某一步时只读对应的 `steps/` 文件；每步开头说清楚要做什么、需要用户给什么；每步结尾把产出拿给用户看，等他确认再进下一步。

---

## 生图路线怎么选（先问用户，再动手）

| 情况 | 路线 | 怎么做 |
|---|---|---|
| 用户有真人照片 | **A：素材驱动** | 用户的照片直接当母图，跳过第 3 步的生成 |
| 只有产品图，没有人像 | **B：产品驱动** | 第 3 步只生成产品图，第 5 步拿产品图当首帧 |
| 两者都没有，要虚拟人 | **C：生图驱动** | 生成母图，再基于母图做首帧 |

**两条生图通道，都支持多图参考：**

| 通道 | 模型 | 特点 | 单价 |
|---|---|---|---|
| apiz（默认首选） | `gpt-image-2.6-flare` | 质量高，多图参考保脸保款稳，支持最多 16 张参考图 | 约 30 积分/张 |
| 即梦 | `seedream_5.5` | 便宜（本机 CLI，用自己的登录态），出图快 | 约 4 积分/张 |

**关键：母图和首帧都用 i2i（多图参考），不要用文生图硬凑。** 参考图顺序即提示词里的「第一张参考图」「第二张参考图」——第一张是母图（保脸），第二张是产品图（保款）。纯文生图出的首帧，换到视频里脸和衣服会漂。

**参考图里有假人要注意。** 商品图如果是假人模特头戴着的，模型会把假人的脸一起搬进结果。**首选在 i2i 提示词里直接隔离**：`Use <Picture N> ONLY for the product itself` + `must be a COMPLETELY EMPTY ... with NO mannequin head, NO mannequin face` + 结尾 `No face on the product.`。三段一起写，不用先修图。详见 [`cases/case-02-live-commerce-product-pitch.md`](cases/case-02-live-commerce-product-pitch.md)。

两个通道的完整参数、调用方式见 [`references/image-backends.md`](references/image-backends.md)。

**视频不要走即梦。** 即梦的 Seedance 2.5 报价 80 积分/条，秘塔 H3 同样时长只要 27 积分还自带音画同步。视频一律走秘塔，apiz / 即梦只负责生图。

---

## 视频模型选哪个

两个模型同一套脚本、同一套 jobs 文件，只改 `model` 字段。

| | MiniMax-H3（默认） | HappyWan |
|---|---|---|
| 适合 | UGC 口播、多镜头成片、预算敏感 | 夸张表演、单条长镜头（可到 45 秒）、需要很多参考素材 |
| 音画同步 | 支持，原生生成台词和口型 | 支持 |
| 价格（480p） | 6.8 积分/秒 | 26.2 积分/秒 |
| 提示词增强 | 支持 Context IR | 不支持 |
| 升级 2K | 支持 | 不支持 |
| 首尾帧 + 参考图混用 | 支持 | 不支持，二选一 |

**规则：默认用 MiniMax-H3。** 用户明确要「表演夸张」「一条长视频」「带很多参考素材」，且余额撑得住，才切 HappyWan。

参数差异、价格、两个模型的硬约束详见 [`references/video-models.md`](references/video-models.md)。

---

## 「展示过程」还是「展示结果」——先问清楚

用户说「我想展示这个**过程**」（戴上、拆开、倒入、试穿前后）时，**不要只给一张结果态的图当首帧**。那样模型只能演一个静态的产品展示镜头，展示不出动作本身。

**首尾帧串联才是正解：**

| | 首帧（状态 A） | 尾帧（状态 B） |
|---|---|---|
| 例 1 | 手拿假发 | 假发戴在头上 |
| 例 2 | 包装完整 | 已拆开、内容物露出 |
| 例 3 | 空杯 | 倒满、冒气泡 |

两张图必须**同一人物、同一服装、同一场景、尺寸宽高比完全一致**，只有关键状态不同。尾帧用首帧 i2i 派生，身份和光线天然锁死。提示词要写完整的连续动作链，只给两张图模型会硬切。

详见 `steps/6-video.md` 第 7 节。

---

## 花钱的红线

**默认用 `MiniMax-H3`。** 账号里还有 `happywan`，以及 `seedance-2.0 / 2.5` 系列，**除非用户点名要求，否则一个都不许主动提交**。

| 模型 | 单价（每秒） | 一条 4 秒测试视频 |
|---|---|---|
| MiniMax-H3 | 6.8 积分 | ≈ ¥0.19 |
| happywan | 26.2 积分 | ≈ ¥0.72 |
| **seedance-2.5** | **260.7 积分** | **≈ ¥7.16** |

三条硬规则：

1. **「测能力」不等于「提交生成任务」。** 想确认某个模型能不能用，只查不提交：`metaso_api.py models`、`balance`、`tasks`、`transactions`、`prices`、`estimate` **全部免费**。只有 `video_generation` / `h3_context_ir` / `video_regeneration` / `image_generation` 这四个写接口扣钱。
2. **任何付费提交前，先报绝对金额，等用户点头。** 例：「Seedance 2.5 720p 4 秒 = 1042.88 积分 ≈ ¥7.16，要不要试？」
3. **已经扣掉的钱，主动、单独、第一时间报给用户。** 不许埋在总结里一句话带过，不许用「余额不足」「没成事」淡化已经发生的扣费。

---

## 两条分工原则

- **说什么由用户定。** 视频目的、给谁看、说什么、用什么结构、怎么分镜，都是用户的事。你负责提问引导、告诉他去哪找参考、审核能不能拍出来。用户要求时你可以起草，但要基于他给的信息和参考，不编造产品事实。
- **怎么拍得像真人由你带。** 反推角色、做母图、做首帧、写视频提示词、审片，这些是技术活，用户不一定会，你直接带着做，照每一步文件里的清单来。

---

## 贯穿全程的规矩

- **生成用的提示词一律写英文。** 中文提示词生成的人脸更精致、更像模特；英文提示词更像普通人随手拍。跟用户沟通用他的语言。
- **生图产出必须自己先看过再交给用户。** 生成完立刻检查：脸对不对、产品对不对、手对不对、参考图里的假人有没有被带进来。**不合格的图不要发给用户**，改完再给。同一轮里出多张候选，核验过再一起给。
- **人脸只从一张母图出发。** 每个镜头的首帧都基于母图来做，生成时把母图作为参考图一起传。不要把一张首帧反复改好几轮，人脸会越漂越远，最后像换了个人。
- **做首帧用 i2i，不用文生图。** 文生图出来的脸和母图只是「像」，不是「同一个人」；视频一运动就会漂。
- **画面里有产品，就要和实物一样。** 包装变形、文字变了、颜色变了、左右镜像，都算穿帮，要重做。
- **一段视频别超过 15 秒。** 超过 15 秒整条价格翻倍；台词再长就拆成两段。
- **先看余额。** 提交批量任务前看一眼 `metaso_api.py balance`，别让用户做到一半发现没积分。
- **查历史任务不花钱，生成视频才花钱。** 想知道账号跑过什么、某个模型是否可用，查 `metaso_api.py tasks`，别拿真金白银去「试一下」。

---

## 项目文件夹

第 0 步在用户指定的位置建一个文件夹，名字用视频主题的英文，比如 `SeaMossDrink_UGC/`：

```
<主题>_UGC/
  progress.md    进度：做到第几步、每步确认了什么
  brief.md       目的、受众、要说的重点（第 1 步）
  script.md      台词脚本（第 1 步）
  shots.md       视频脚本：镜头表 + 生成清单（第 4 步）
  my-rules.md    用户审片时提的意见，整理成能检查的规则
  ref/           参考照片、母图、产品图，以及它们的提示词
  frames/        每段视频的首帧、上一段的尾帧
  prompts/       每段视频的提示词（手动做时用户从这里复制）
  jobs/          批量生成的任务文件和结果
  clips/         生成回来的视频
  review/        审片对比图
  final/         成片、剪辑单
```

`progress.md` 的格式：

```
# 进度
当前：第 N 步
生图后端：apiz gpt-image-2.6-flare / 即梦 Seedream 5.5 / 用户自备素材

| 步 | 状态 | 用户确认了什么 |
|---|---|---|
| 0 | 完成 | ... |
```

---

## 越用越懂用户（审片校准）

每一步的自查有两部分：`steps/` 文件里自带的清单，加上用户项目里的 `my-rules.md`。

- **刚开始**：每一步都停下来等用户确认。用户每提一条意见，就整理成一条能检查的规则，追加进 `my-rules.md`，写明是哪一步、哪条片子提的。比如用户说「她看起来太精致了」，就记成「人物不能有精修感，皮肤要有自然纹理和小瑕疵（第 3 步，第 1 条片）」。
- **毕业**：某一步连续 2 条片子都没出现新规则，这一步改成自审。你按清单和 `my-rules.md` 自查、修好，只把结果和改了什么告诉用户，不再停下来等。
- **退回**：用户否决了一次自审结果，这一步回到「刚开始」。

---

## 脚本

都只用 Python 标准库，运行时工作目录在用户的项目文件夹里：

| 脚本 | 干什么 |
|---|---|
| `scripts/metaso_api.py` | 秘塔平台客户端兼命令行：查模型/余额/价格/任务/积分/取消/2K 升级/Context IR/积分预估 |
| `scripts/gen_image_apiz.py` | apiz `gpt-image-2.6-flare` 生图 / 参考图编辑（自动上传参考图、提交、轮询、下载） |
| `scripts/gen_image_jimeng.py` | 即梦 Seedream 5.5 生图 / 参考图编辑（t2i 文生图、i2i 多图参考） |
| `scripts/gen_video.py` | 把 `jobs/` 里的一批任务提交给 MiniMax-H3 或 HappyWan，轮询到完成并下载到 `clips/`，尾帧存 `frames/`，H3 任务可升级 2K |
| `scripts/review_sheet.py` | 给每段视频抽帧，和母图、产品图拼成对比图，存进 `review/` |
| `scripts/concat.py` | 用 ffmpeg 把片段拼成成片，可让 B-roll 静音 |
| `scripts/compress.py` | 压缩视频体积（阶梯降质 + 缩放），用于放进 GitHub 或网页预览 |
| `scripts/check_links.py` | 校验本 skill 所有文档里的图片和链接引用 |

**本 skill 完全自包含**：脚本、模板、案例、样例、参考文档都在本目录内，不依赖任何外部仓库或文件。

密钥放在项目根目录的 `.env`（`<project root>/.env`）。脚本查找顺序：环境变量 → 项目 `.env` → `~/.metaso-ugc/.env`。

apiz 和即梦生图不需要这个密钥——它们走各自的 CLI，用各自的登录态。CLI 路径可用环境变量 `APIZ_BIN` / `DREAMINA_BIN` 覆盖。

---

## 参考文档

| 想知道 | 看哪份 |
|---|---|
| 视频模型参数、价格、两个模型的硬约束 | [`references/video-models.md`](references/video-models.md) |
| 生图通道（apiz / 即梦）参数与调用 | [`references/image-backends.md`](references/image-backends.md) |
| 接口报错、字段怎么传、错误码、完整 Demo | [`references/metaso-api.md`](references/metaso-api.md) —— 秘塔开放平台完整 API 规范（已脱敏，无真实 Key） |
| 英文提示词模板 | [`templates/prompts.md`](templates/prompts.md) |
| 完整跑通的案例 | [`cases/`](cases/) |
| 成片样例 | [`examples/`](examples/) |

**遇到接口报错、参数拿不准、想知道某个字段怎么传，先翻 `references/`，别猜。**

本 skill 安装在项目内 `.workbuddy/skills/liang-ugc-video/`，不写用户目录。
