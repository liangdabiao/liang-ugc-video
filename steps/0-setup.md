# 第 0 步：测能力，配密钥，建项目文件夹

**跟用户说**：开工前先摸一下底：视频模型能不能用、积分够不够、生图通道能不能用。生图这一步决定后面用哪种方式做角色母图，先测清楚再动手。

## 1. 建项目文件夹

问用户视频主题和项目放在哪。没说位置就放在当前工作目录下。按 `SKILL.md` 里的结构建好文件夹，写一份 `progress.md`。

## 2. 配密钥

密钥写在项目根目录的 `.env`（`<project root>/.env`），脚本会从这里读，也读同名环境变量。

```
METASO_API_KEY=mk-xxxxxxxx
# 可选：换网关地址时填，留空就是 https://metaso.cn
METASO_BASE_URL=
```

**让用户自己打开文件填密钥，不要让他把密钥发到对话里。** 检查时只确认这一行有没有填，不要打印内容。

生图不需要这个密钥——apiz 和即梦都走各自的 CLI，用各自的登录态。

## 3. 测三项能力

依次跑，每项都能立刻看出结果：

```bash
# ① 模型：账号能用哪些模型
python <skill>/scripts/metaso_api.py models

# ② 余额：还剩多少积分
python <skill>/scripts/metaso_api.py balance

# ③ 最近跑过什么任务、花了多少（免费，用来核对）
python <skill>/scripts/metaso_api.py tasks
python <skill>/scripts/metaso_api.py transactions

# ④ 生图通道：跑一张小图测试
python <skill>/scripts/gen_image_apiz.py --prompt "a red apple on a white table, phone photo" --aspect-ratio 1:1 --size 1K --quality low -o ref/_test.png
```

出图了就删掉测试图（`rm ref/_test.png`）。

**结果怎么读**：

| 现象 | 含义 | 怎么办 |
|---|---|---|
| models 里有 `MiniMax-H3` | 视频能生成 | 继续 |
| models 里没有 `MiniMax-H3` | 账号没开视频模型 | 找秘塔商务开通 |
| models 里还有 `happywan` | 还能用阿里百炼 HappyWan 做长片/夸张表演 | 记下来，第 6 步按需切换（贵 4–8 倍，**要用必须用户点名**） |
| models 里还有 `seedance-*` | 账号还有 Seedance 系列 | **记下来就完事，不要试。** Seedance 2.5 是 H3 的 38 倍贵，用户不点名就一个都不许碰 |
| apiz CLI 报未登录 / 找不到 | apiz 没装或没登录 | 装好 apiz CLI 并登录；或改走即梦通道 |
| apiz 报余额不足 | apiz 账号没额度 | 充值；或改走即梦通道 |
| 即梦 CLI 报「需要登录」 | 即梦没登录 | 让用户跑 `dreamina-canvas auth login`，或直接走素材路线 |
| 即梦 CLI 找不到 | 本机没装 | 用环境变量 `DREAMINA_BIN` 指到可执行文件；或走素材路线 |
| 即梦报积分不足 | 即梦账号没额度 | 让用户在即梦充值；或走素材路线 |
| `metaso_api.py` 报 `401` | Key 不对 | 检查 `METASO_API_KEY` |

**秘塔自带的生图接口（`MiniMax-H3-Image`）不要试。** 该接口要求商务单独开通免费生图权限，未开通返回 `402 image_trial_exhausted`，反复重试只会白跑。用 apiz 或即梦。

### ⚠️ 绝对不要自行提交付费任务去「试能力」

**这条是硬规则，优先级高于任何「先试试看」的冲动。**

秘塔的 `models` 列表里还有 `seedance-2.0-mini` / `seedance-2.0-fast` / `seedance-2.0` / `seedance-2.5` 四个 Seedance 视频模型。**这些模型你不能主动提交去试。**

| 模型 | 480p | 720p | 1080p | 4k |
|---|---|---|---|---|
| Seedance 2.0 / 2.5 | 130.4/秒 | **260.7/秒** | 130.4/秒 | — |
| HappyWan | 26.2/秒 | 51.0/秒 | 102.0/秒 | — |
| MiniMax-H3 | 6.8/秒 | 10.2/秒（768P） | 15.9/秒 | 17.0/秒（2K） |

**Seedance 2.5 单价是 MiniMax-H3 的 38 倍。** 一条 4 秒的测试视频 = ¥7.16，一个「我随便试试」就是一条成片的价钱。

规则：

1. **只允许主动使用 `MiniMax-H3`。** 其他模型（HappyWan、Seedance 全系列）**必须由用户点名要求**才能用。
2. **想确认某个模型能不能用，只查不提交。** `python scripts/metaso_api.py models` 是零成本的；`GET /api/minimax/v2/query/video_generation` 查历史任务列表也是零成本的。**只有"生成视频"才是花钱的动作。**
3. **要试新模型，先报单价，等用户明确点头。** 报的时候给绝对金额：「Seedance 2.5 720p 4 秒 = 1042.88 积分 ≈ ¥7.16，要不要试？」
4. **已经花掉的钱，主动、单独、第一时间报给用户。** 不许埋在长总结里用一句话带过，不许用「余额不足/没成事」这种措辞淡化已经发生的扣费。扣了就是扣了。

**花钱的动作只有这些**，其余全部零成本：`video_generation`（生成）、`h3_context_ir`（8.74/次）、`video_regeneration`（2K 升级）、`image_generation`（H3-Image）。查询类接口（models / balance / task 查询 / credits 流水 / prices / estimate）全部免费，**estimate 甚至能免费算出任一模型的精确价**。

**问用户一个问题**：有没有想用的真人照片？有就走素材路线省掉生图，没有就生成虚拟人。

## 4. 记下这条片子的生产路线

| 路线 | 母图/首帧从哪来 | 适合 |
|---|---|---|
| A. 生图路线 | 用 apiz 或即梦生成母图和首帧 | 用户没有可用照片，要虚拟人出镜 |
| B. 素材路线 | 用户自己的手机照片/产品图当母图和首帧，没有就用上一段的尾帧串 | 不露脸、开箱、手持产品、用户有照片 |
| C. 混合路线 | 母图用用户照片，补充画面用生图通道生成 | 有照片但缺某些镜头 |

路线写进 `progress.md`。B 路线在第 3、5 步会用到，第 6 步串镜用尾帧。

## 5. 审片工具

审片对比图要用 `ffmpeg`，`ffmpeg -version` 能跑就行。Windows 用 `winget install Gyan.FFmpeg`，macOS 用 `brew install ffmpeg`。没有也能做，你直接看用户放进来的图和视频截图，只是慢一些。

## 6. 记成本预期

告诉用户大概的花费量级，让他心里有数（1 张参考图，不含 Context IR）：

| 用法 | 大概花多少 |
|---|---|
| apiz 生图（母图/首帧，每张） | 约 30 积分 |
| 即梦生图（母图/首帧，每张） | 约 4 即梦积分 |
| 试错（H3 480p，5 秒） | 约 34 积分 |
| 试错（H3 480p，5 秒 + Context IR） | 约 43 积分 |
| 成片（H3 2K，5 秒） | 约 85 积分 |
| HappyWan（480p，5 秒） | 约 131 积分 |
| HappyWan（720p，5 秒） | 约 255 积分 |

每次批量提交前用 `metaso_api.py estimate` 报一次精确预估，等用户点头再提交。

## 参考文档

| 想知道 | 看哪份 |
|---|---|
| 视频模型参数、价格、硬约束 | [`../references/video-models.md`](../references/video-models.md) |
| 生图通道参数与调用 | [`../references/image-backends.md`](../references/image-backends.md) |
| 接口报错、字段怎么传、错误码、完整 Demo | [`../references/metaso-api.md`](../references/metaso-api.md) |

**接口报错、参数拿不准、想知道某个字段怎么传，先翻 `references/`，别猜。**

## 完成标准

`progress.md` 里写清三件事：视频模型可用、余额多少、生图走哪条路线。告诉用户准备好了，进入第 1 步。

某一项暂时搞不定，可以先往下走：第 1 到第 4 步只需要说话和写字，到第 3 步才开始要素材。
