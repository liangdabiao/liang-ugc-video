# 秘塔 AI 视频与图像生成完整 API 参考文档

  key: <你的秘塔 API Key，从 https://metaso.cn/minimax-h3-console 获取；请写到项目根目录的 .env，不要提交到仓库>

- Base URL: `https://metaso.cn`
- 统一鉴权: `Authorization: Bearer <H3_API_KEY>`（控制台获取：`/minimax-h3-console`）
- 纯文本 Markdown 规范地址: `https://metaso.cn/minimax-h3/api-docs/llms.txt`
- 覆盖能力: MiniMax-H3 视频生成 / Context IR / 2K 再生成 / HappyWan / Seedance 2.0 & 2.5 / MiniMax-H3-Image 图片生成 / 账户计费 / Ark & 通用 & OpenAI & MCP 兼容协议

## 目录
- **准备工作**
  - [快速开始与 AI 对接指引](#quickstart)
  - [Base URL、鉴权与幂等](#auth)
  - [模型能力矩阵与可用模型](#models) — `GET /api/minimax/v1/models`
  - [素材输入与引用规范](#media-input)
- **视频生成（MiniMax-H3）**
  - [创建视频生成任务（MiniMax-H3）](#h3-video-create) — `POST /api/minimax/v2/video_generation`
  - [H3 Context IR 提示词增强](#h3-context-ir) — `POST /api/minimax/v2/h3_context_ir`
  - [视频再生成（768P → 2K 超清升级）](#h3-video-regeneration) — `POST /api/minimax/v2/video_regeneration`
  - [查询任务、任务列表与取消任务](#video-query) — `GET /api/minimax/v2/query/video_generation/{taskId}`
  - [下载结果视频与尾帧](#video-download) — `GET /api/minimax/v2/video_generation/{taskId}/content`
- **HappyWan、Seedance 与兼容协议**
  - [HappyWan 视频生成](#happywan-video) — `POST /api/minimax/v2/video_generation`
  - [Seedance 2.0 / 2.5 视频生成](#seedance-video) — `POST /api/minimax/v2/video_generation`
  - [Ark / 通用 / OpenAI 兼容协议](#compat-protocols)
- **图片生成（H3-Image）**
  - [创建图片生成 / 多图参考编辑任务](#image-create) — `POST /api/minimax/v2/image_generation`
  - [查询生图任务与下载结果](#image-query) — `GET /api/minimax/v2/query/image_generation/{taskId}`
  - [生图常用尺寸与规格表](#image-sizes)
- **账户、计费与参考**
  - [积分余额、流水与单任务用量查询](#credits) — `GET /api/minimax/v2/credits/balance`
  - [MCP 与第三方生态接入](#ecosystem) — `POST /api/mcp/video`
  - [错误响应格式与 HTTP 状态码](#errors)
  - [完整端到端对接 Demo（提交 → 轮询 → 下载 → 查扣费）](#full-demo)

---

# 准备工作

## 快速开始与 AI 对接指引

秘塔 AI 视频与图像生成开放平台提供统一的 HTTP REST API，一套 API Key 即可调用 MiniMax-H3 视频生成、Context IR 提示词增强、2K 视频再生成、HappyWan 视频生成、Seedance 2.0/2.5 视频生成、MiniMax-H3-Image 图片生成及积分余额查询。

> **面向 AI 编程助手（Cursor / Claude / Antigravity / Codex）的阅读提示**：本页面采用服务端全量静态渲染，所有接口路径、参数表、枚举约束、请求示例、响应结构与错误码均完整呈现于 DOM。也可直接访问纯文本 Markdown 版本 `/minimax-h3/api-docs/llms.txt` 或点击右上角「复制全文」，一次性提供给 AI 生成完整可运行对接代码。

### 全部能力与入口总览

| 能力模块 | 模型 / 标识 | 推荐接口路径 | 鉴权方式 | 任务模式 |
| --- | --- | --- | --- | --- |
| MiniMax-H3 视频生成 | MiniMax-H3 | POST /api/minimax/v2/video_generation | Bearer API Key | 异步（创建 → 轮询 → 下载） |
| H3 Context IR 增强 | MiniMax-H3 | POST /api/minimax/v2/h3_context_ir | Bearer API Key | 异步（返回优化后提示词） |
| H3 2K 视频再生成 | MiniMax-H3 | POST /api/minimax/v2/video_regeneration | Bearer API Key | 异步（768P → 2K） |
| HappyWan 视频生成 | happywan | POST /api/minimax/v2/video_generation | Bearer API Key | 异步（复用 H3 创建与查询接口） |
| Seedance 视频生成 | seedance-2.0-mini / fast / 2.0 / 2.5 | POST /api/minimax/v2/video_generation | Bearer API Key | 异步（复用 H3 创建与查询接口） |
| 图片生成 / 多图编辑 | MiniMax-H3-Image | POST /api/minimax/v2/image_generation | Bearer API Key | 异步（创建 → 轮询 → 下载） |
| 积分余额 / 流水 / 单任务用量 | 账户与计费 | GET /api/minimax/v2/credits/balance | Bearer API Key | 同步查询 |
| 兼容协议（Ark / 通用 / OpenAI / MCP） | 多协议网关接入 | /api/v3/contents/generations/tasks 等 | Bearer API Key | 异步 / JSON-RPC |

### 注意事项

- 所有视频生成、图片生成任务均为异步模式：调用创建接口立即返回 task_id → 每隔 3–10 秒轮询对应查询接口 → status 变为 succeeded 后读取签名下载链接并及时保存至自有存储。
- MiniMax-H3、HappyWan、Seedance 与图片生成共用同一个 H3 API Key（可在 /minimax-h3-console 创建与管理），同一账号共享余额与并发配额。

---

## Base URL、鉴权与幂等

生产环境统一通过 HTTPS 访问，所有开放接口均挂载在 /api 路径前缀下。请求使用标准 HTTP Bearer Token 鉴权，并支持通过 Idempotency-Key 实现安全重试。

### Header 参数

| 字段 | 类型 | 必填 | 默认 / 可选值 | 说明 |
| --- | --- | --- | --- | --- |
| `Authorization` | string | 必填 | `Bearer <API_KEY>` | 在「H3 控制台（/minimax-h3-console）」获取的 API Key。未携带或无效返回 HTTP 401。 |
| `Content-Type` | string | POST JSON 必填 | `application/json` | JSON 接口固定为 application/json；OpenAI 兼容视频接口另支持 multipart/form-data。 |
| `Idempotency-Key` | string | 选填（推荐） | `UUID / 1–256 字符` | 用于防重复建单与重复扣费。网络超时重试时携带相同 Key 与原参数会返回同一 task_id；图片生成接口要求严格 UUID 格式，参数变更返回 HTTP 409。 |


### 注意事项

- Base URL：https://metaso.cn（例如完整创建地址为 https://metaso.cn/api/minimax/v2/video_generation）。
- 如果账号在控制台配置了 IP 白名单，非白名单来源 IP 的请求将返回 HTTP 403（forbidden_error）。
- JSON 请求体总大小上限为 64 MiB；当使用 Base64 Data URI 传入多个素材时，体积会膨胀约 33%，较大图片或音视频推荐托管到公网 HTTP(S) 对象存储/CDN 后传公开链接。

### 请求示例

#### 环境变量配置

```bash
export METASO_BASE_URL="https://metaso.cn"
export METASO_API_KEY="<你的 H3 API Key>"
```

```python
import os

BASE_URL = os.getenv("METASO_BASE_URL", "https://metaso.cn")
API_KEY = os.environ["METASO_API_KEY"]
HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}
```

```javascript
const BASE_URL = process.env.METASO_BASE_URL ?? "https://metaso.cn";
const API_KEY = process.env.METASO_API_KEY;
const HEADERS = {
  Authorization: `Bearer ${API_KEY}`,
  "Content-Type": "application/json",
};
```

### 响应示例

#### 401 鉴权失败
```json
{
  "type": "error",
  "error": {
    "type": "authorized_error",
    "message": "login fail: Please carry the API secret key in the 'Authorization' field of the request header (1004)",
    "http_code": "401"
  },
  "request_id": "021785229015510a2c883cf675b9804d"
}
```

#### 403 IP 未在白名单
```json
{
  "type": "error",
  "error": {
    "type": "forbidden_error",
    "message": "request IP is not allowed",
    "http_code": "403"
  },
  "request_id": "021785229015510a2c883cf675b9804d"
}
```

---

## 模型能力矩阵与可用模型

`GET https://metaso.cn/api/minimax/v1/models`

汇总当前开放的视频与图片模型精确参数边界（分辨率、时长、素材上限与特性开关），同时可通过 GET /api/minimax/v1/models 查询当前账号实际可用模型列表。

### 响应字段

| 字段 | 类型 | 必填 | 默认 / 可选值 | 说明 |
| --- | --- | --- | --- | --- |
| `object` | string | 返回 | `list` | 列表对象类型，固定为 "list"。 |
| `data` | object[] | 返回 | - | 当前账号可用的模型对象数组，每项包含模型 ID 与归属信息。 |
| `data[].id` | string | 返回 | - | 模型唯一 ID（如 MiniMax-H3、happywan、seedance-2.0、seedance-2.5 等），创建任务时填入 model 字段。 |
| `data[].object` | string | 返回 | `model` | 数组元素类型，固定为 "model"。 |
| `data[].created` | integer | 返回 | - | Unix 时间戳（秒），部分模型返回 0。 |
| `data[].owned_by` | string | 返回 | - | 模型提供方标识（如 minimax、happywan、seedance）。 |


### 视频与图片模型能力规格

| 模型 ID | 支持分辨率 / 尺寸 | 时长范围 | 参考素材上限 | 特有能力 / 限制 |
| --- | --- | --- | --- | --- |
| MiniMax-H3 | 480p, 512p, 768P, 1080p, 2K | 4–30s（2K 最长 15s） | 图片 ≤ 9、视频 ≤ 3（总 ≤ 15s）、音频 ≤ 3（总 ≤ 15s） | 支持首尾帧 + 参考图混用、fast_mode 优先通道、generate_audio 音轨开关（默认 true）、Context IR、768P→2K 再生成；>15s 总价翻倍 |
| happywan | 480p, 720p, 1080p | 2–45s | 图片 ≤ 50（240–8000px，≤ 30 MiB）、视频 ≤ 10（总 ≤ 45s，≤ 200 MiB）、音频 ≤ 10（总 ≤ 45s，≤ 15 MiB）、总素材 ≤ 70 | 支持 2–45 秒长视频、单独尾帧、纯音频参考、首尾帧固定比例与 seed(0–2147483647)；不支持首尾帧+参考素材混用、Context IR / fast_mode / 再生成 |
| seedance-2.0-mini | 480p, 720p | 4–15s | 图片 ≤ 9、视频 ≤ 3（总 ≤ 15s）、音频 ≤ 3（总 ≤ 15s） | 不支持首尾帧+参考图混用、不支持 Context IR / fast_mode / 再生成；aigc_watermark 省略或 false |
| seedance-2.0-fast | 480p, 720p | 4–15s | 图片 ≤ 9、视频 ≤ 3（总 ≤ 15s）、音频 ≤ 3（总 ≤ 15s） | 高速档位，限制同 seedance-2.0-mini |
| seedance-2.0 | 480p, 720p, 1080p, 4k | 4–15s | 图片 ≤ 9、视频 ≤ 3（总 ≤ 15s）、音频 ≤ 3（总 ≤ 15s） | 支持 4k（小写 k，部分浏览器需用 H.265 播放器）；限制同 seedance-2.0-mini |
| seedance-2.5 | 480p, 720p, 1080p | 4–30s | 图片 ≤ 30、视频 ≤ 10（总 ≤ 30s）、音频 ≤ 10（总 ≤ 30s）、总素材 ≤ 50 | 支持 30 秒长视频与纯音频参考；不支持首尾帧+参考图混用、不支持 Context IR / fast_mode / 再生成 |
| MiniMax-H3-Image | 默认 2560x1440；自定义 655,360–20,000,000 px（1:3–3:1） | 单张静态图 | 参考图 ≤ 3 张（256–5760 px，宽高比 0.4–2.5，单张 ≤ 30 MiB） | 支持 jpeg / png / webp 与 output_compression(0–100)，默认开启提示词增强 |

### 注意事项

- 分辨率大小写注意：MiniMax-H3 使用大写 768P 和 2K（480p、512p、1080p 小写）；HappyWan 全部分辨率为小写（480p、720p、1080p）；Seedance 全部分辨率为小写（480p、720p、1080p、4k）。
- 实时公开价格表可通过免鉴权接口 GET /api/h3/prices 获取，提交前精确积分预估可调用 POST /api/minimax/v2/credits/estimate。

### 请求示例

#### 查询可用模型列表

```bash
curl --request GET \
  --url "https://metaso.cn/api/minimax/v1/models" \
  --header "Authorization: Bearer $METASO_API_KEY"
```

```python
import requests

resp = requests.get(
    f"{BASE_URL}/api/minimax/v1/models",
    headers={"Authorization": f"Bearer {API_KEY}"},
    timeout=30,
)
resp.raise_for_status()
print(resp.json())
```

```javascript
const resp = await fetch(`${BASE_URL}/api/minimax/v1/models`, {
  headers: { Authorization: `Bearer ${API_KEY}` },
});
console.log(await resp.json());
```

### 响应示例

#### 200 成功
```json
{
  "object": "list",
  "data": [
    {
      "id": "MiniMax-H3",
      "object": "model",
      "created": 0,
      "owned_by": "minimax"
    }
  ]
}
```

---

## 素材输入与引用规范

视频生成和图片生成的媒体输入支持三种形式：① 无需鉴权即可访问的公网 HTTP(S) URL（推荐）；② Base64 Data URI（保留 data:image/png;base64, 等前缀）；③ 引用当前账号已有文件 ID（mm_file://<file_id>，例如复用 MiniMax-H3-Image 生图结果返回的 file_id）。

### 素材硬性规格、格式与 Prompt 引用规则（请求体总大小 ≤ 64 MiB）

| 素材类型 | 大小与数量上限 | 格式 / 编解码 / 像素硬性要求 | 在 Prompt 中的引用方式 |
| --- | --- | --- | --- |
| 图片（`image_url`） | 单张 ≤ 30 MiB；视频 H3/Seedance 2.0 ≤ 9 张（2.5 ≤ 30 张）；生图 ≤ 3 张 | JPG / JPEG / PNG / WebP / HEIC / HEIF；宽高 256–5760 px（Seedance ≥ 300 px）；宽高比 0.4–2.5 | 视频：`图片1`、`图片2`（或 `@图片1`）；生图：`<Picture 1>`、`<Picture 2>` |
| 视频（`video_url`） | 单段 ≤ 50 MiB；H3/Seedance 2.0 ≤ 3 段（总 ≤ 15s），2.5 ≤ 10 段（总 ≤ 30s） | MP4 / MOV；视频 H.264/AVC 或 H.265/HEVC，音频 AAC / MP3；单段 2–15s；宽高 256–5760 px，宽高比 0.4–2.5 | `视频1`、`视频2`（或 `@视频1`） |
| 音频（`audio_url`） | 单段 ≤ 15 MiB；H3/Seedance 2.0 ≤ 3 段（总 ≤ 15s），2.5 ≤ 10 段（总 ≤ 30s） | WAV / MP3 / M4A；单段 2–15s | `音频1`、`音频2`（或 `@音频1`） |

### 各接口数组元素对象结构速查（避免字段嵌套写错）

| 所属接口 / 字段 | 数组类型 | 单个数组元素的完整 JSON 结构 |
| --- | --- | --- |
| H3 / Seedance / Ark：content[]（文本） | object[] | { "type": "text", "text": "视频提示词..." } |
| H3 / Seedance / Ark：content[]（图片） | object[] | { "type": "image_url", "image_url": { "url": "https://..." }, "role": "first_frame \| last_frame \| reference_image" } |
| H3 / Seedance / Ark：content[]（视频） | object[] | { "type": "video_url", "video_url": { "url": "https://..." }, "role": "reference_video \| base_video" } |
| H3 / Seedance / Ark：content[]（音频） | object[] | { "type": "audio_url", "audio_url": { "url": "https://..." }, "role": "reference_audio" } |
| MiniMax-H3-Image：images[] | object[] | { "image_url": "https://... 或 mm_file://<file_id>" }（单层对象，无 type，无 { url } 嵌套） |
| 通用协议 /api/v1/video/generations：images[] / video_urls[] / audio_urls[] | string[] | 直接传 URL 字符串数组：["https://example.com/1.png", "https://example.com/2.png"] |

### 注意事项

- 公网 HTTP(S) URL 须允许服务端直接拉取（不能要求登录态或内网地址），适合较大图片、参考视频与音频。
- 本地小图可直接转为 Base64 Data URI 传入，注意编码后体积约为原文件的 4/3，整个 JSON 请求体不得超过 64 MiB。
- mm_file://<file_id> 仅允许引用归属于当前 API Key 账号的已有资产（例如生图成功响应中 task.content.file_id），不可跨账号引用。

### 请求示例

#### 三种媒体输入写法

```bash
# 1) 公网 HTTP(S) URL（推荐）
"image_url": { "url": "https://your-cdn.example.com/character.png" }

# 2) 本地文件转 Base64 Data URI（单次 JSON 请求体 ≤ 64 MiB）
BASE64_IMG=$(base64 -w 0 ./character.png)
# 在 JSON 中填入: "data:image/png;base64,$BASE64_IMG"

# 3) 复用当前账号已有文件 ID（例如生图结果返回的 task.content.file_id）
"image_url": { "url": "mm_file://424010985738630" }
```

```python
import base64

def file_to_data_uri(path: str, mime: str = "image/png") -> str:
    with open(path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("ascii")
    return f"data:{mime};base64,{encoded}"

# 三种合法写法：
public_url = "https://your-cdn.example.com/character.png"
data_uri = file_to_data_uri("character.png", "image/png")
owned_mm_file = "mm_file://424010985738630"  # 来自当前账号生图等已有结果
```

```javascript
import fs from "node:fs";

function fileToDataUri(filePath, mime = "image/png") {
  const encoded = fs.readFileSync(filePath).toString("base64");
  return `data:${mime};base64,${encoded}`;
}

// 三种合法写法：
const publicUrl = "https://your-cdn.example.com/character.png";
const dataUri = fileToDataUri("character.png", "image/png");
const ownedMmFile = "mm_file://424010985738630"; // 来自当前账号生图等已有结果
```

================================================================================

# 视频生成（MiniMax-H3）

## 创建视频生成任务（MiniMax-H3）

`POST https://metaso.cn/api/minimax/v2/video_generation`

核心视频生成 V2 接口。通过多模态 content 数组同时支持文生视频（t2va）、首尾帧图生视频（i2va）、多模态参考生视频（r2va，图片+视频+音频）以及首尾帧 + 参考图混合生成，原生带音画同步输出。

### Body 参数

| 字段 | 类型 | 必填 | 默认 / 可选值 | 说明 |
| --- | --- | --- | --- | --- |
| `model` | string | 选填 | `MiniMax-H3（默认）` | 模型 ID。支持 MiniMax-H3、happywan，以及 seedance-2.0-mini / seedance-2.0-fast / seedance-2.0 / seedance-2.5。 |
| `content` | object[] | 必填 | - | 多模态输入对象数组，必须包含至少一条非空 text 项，可按需组合 image_url / video_url / audio_url 对象（详见下方展开字段）。 |
| `content[].type` | string | 必填 | `text \| image_url \| video_url \| audio_url` | 单个数组元素的内容类型；不同 type 对应不同的内容字段（text / image_url / video_url / audio_url）。 |
| `content[].text` | string | type=text 必填 | - | 视频提示词。多参考模式下可按同类出现顺序用「图片1 / 视频1 / 音频1」（或 @图片1）指定素材。 |
| `content[].image_url` | object | type=image_url 必填 | - | 图片媒体包装对象，结构为 { "url": "..." }。 |
| `content[].image_url.url` | string | type=image_url 必填 | - | 图片地址，支持公网 HTTP(S) URL、data:image/...;base64,... 或 mm_file://<file_id>。 |
| `content[].video_url` | object | type=video_url 必填 | - | 参考视频包装对象，结构为 { "url": "..." }。 |
| `content[].video_url.url` | string | type=video_url 必填 | - | 参考视频地址，支持公网 URL、Base64 Data URI 或 mm_file://<file_id>。 |
| `content[].audio_url` | object | type=audio_url 必填 | - | 参考音频包装对象，结构为 { "url": "..." }。 |
| `content[].audio_url.url` | string | type=audio_url 必填 | - | 参考音频地址，支持公网 URL、Base64 Data URI 或 mm_file://<file_id>。 |
| `content[].role` | string | 媒体项必填 | `first_frame \| last_frame \| reference_image \| reference_video \| reference_audio` | 素材角色。first_frame 与 last_frame 各自最多 1 张；MiniMax-H3 支持首尾帧与 reference_image 混用（总图片 ≤ 9），但首尾帧不可与视频/音频混用。 |
| `resolution` | string | 必填 | `480p \| 512p \| 768P \| 1080p \| 2K` | MiniMax-H3 输出分辨率。注意 768P 与 2K 字母大写。 |
| `duration` | integer | 必填 | `4–30（2K 为 4–15）` | 整数秒数。MiniMax-H3 超过 15 秒时整条视频总价翻倍（含基础费、素材费、输出费；Context IR 不翻倍）。 |
| `ratio` | string | 必填 | `adaptive \| 21:9 \| 16:9 \| 4:3 \| 1:1 \| 3:4 \| 9:16` | 画面比例。纯文生视频不支持 adaptive，请传具体比例（如 16:9 / 9:16）；图生/参考生视频推荐 adaptive。 |
| `fast_mode` | boolean | 选填 | `false` | 仅 MiniMax-H3 支持。true 使用优先通道加快排队与生成，按优先通道单价计费。 |
| `generate_audio` | boolean | 选填 | `true（默认） \| false` | 控制视频声音（仅 MiniMax-H3 视频生成支持，须传严格布尔值）。默认 true 输出有声视频；传 false 时服务端在下载模型结果后移除全部音轨，交付无音轨 MP4（文生、图生、多模态参考与首尾帧+参考图混合均支持，不影响计费）。 |
| `context_ir_enabled` | boolean | 选填 | `跟随控制台设置` | 仅 MiniMax-H3 支持。控制是否启用 H3 Context IR 提示词增强；传入时优先级高于控制台全局开关。 |
| `generate_tail_frame` | boolean | 选填 | `false` | 为 true 时在任务完成后额外提取尾帧图（JPEG），便于连续分镜串联首尾帧。 |
| `aigc_watermark` | boolean | 选填 | `false` | 是否添加 AIGC 显式水印，默认 false。 |
| `callback_url` | string | 选填 | - | 仅 /api/minimax/v2 视频类接口（video_generation / h3_context_ir / video_regeneration）支持的公网 HTTP(S) 异步回调地址；生图、Ark/通用/OpenAI 兼容协议和 MCP 均不支持。 |


### 响应字段

| 字段 | 类型 | 必填 | 默认 / 可选值 | 说明 |
| --- | --- | --- | --- | --- |
| `task_id` | string | 返回 | - | 异步任务 ID，保存后传入查询接口轮询状态与结果。 |


### 注意事项

- 控制视频声音（generate_audio）：文生视频、图生视频、多模态参考生视频与首尾帧+参考图混合均可在请求体传入 generate_audio（须为 JSON 布尔值 true/false，不接受字符串 "false" 或数字 1）。传 false 时交付无音轨 MP4，不改变视频积分计费；注意无音轨视频不可作为 2K 视频再生成的 base_video。
- 如传入 callback_url：服务端首次回调会先 POST {"challenge": "<随机串>"}，接收端必须返回 HTTP 200 JSON {"challenge": "<原样随机串>"} 完成握手校验，校验通过后每次任务状态变化将 POST 与查询接口同结构的 {"task": {...}} 报文。

### 请求示例

#### 文生视频 (t2va)

```bash
curl --request POST \
  --url "https://metaso.cn/api/minimax/v2/video_generation" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --header "Idempotency-Key: 550e8400-e29b-41d4-a716-446655440000" \
  --data '{
  "model": "MiniMax-H3",
  "content": [
    {
      "type": "text",
      "text": "史诗级太空歌剧院线预告：女舰长独自站在巨大观景窗前，最后一支舰队正在集结并跃迁离去，强光爆闪、舰桥震动，她被留在原地。"
    }
  ],
  "resolution": "2K",
  "duration": 5,
  "ratio": "16:9",
  "fast_mode": false,
  "context_ir_enabled": true
}'
```

```python
import uuid, requests

resp = requests.post(
    f"{BASE_URL}/api/minimax/v2/video_generation",
    headers={**HEADERS, "Idempotency-Key": str(uuid.uuid4())},
    json={
        "model": "MiniMax-H3",
        "content": [
            {
                "type": "text",
                "text": "史诗级太空歌剧院线预告：女舰长独自站在巨大观景窗前，最后一支舰队正在集结并跃迁离去，强光爆闪、舰桥震动，她被留在原地。",
            }
        ],
        "resolution": "2K",
        "duration": 5,
        "ratio": "16:9",
        "fast_mode": False,
        "context_ir_enabled": True,
    },
    timeout=60,
)
resp.raise_for_status()
task_id = resp.json()["task_id"]
```

```javascript
import crypto from "node:crypto";

const resp = await fetch(`${BASE_URL}/api/minimax/v2/video_generation`, {
  method: "POST",
  headers: { ...HEADERS, "Idempotency-Key": crypto.randomUUID() },
  body: JSON.stringify({
    model: "MiniMax-H3",
    content: [
      {
        type: "text",
        text: "史诗级太空歌剧院线预告：女舰长独自站在巨大观景窗前，最后一支舰队正在集结并跃迁离去，强光爆闪、舰桥震动，她被留在原地。",
      },
    ],
    resolution: "2K",
    duration: 5,
    ratio: "16:9",
    fast_mode: false,
    context_ir_enabled: true,
  }),
});
const { task_id } = await resp.json();
```

#### 首尾帧图生视频 (i2va)

```bash
curl --request POST \
  --url "https://metaso.cn/api/minimax/v2/video_generation" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "model": "MiniMax-H3",
  "content": [
    {
      "type": "text",
      "text": "镜头缓慢向前推进，热气从拉面碗上升腾，背景食客自然虚化。"
    },
    {
      "type": "image_url",
      "image_url": { "url": "https://your-cdn.example.com/first-frame.jpg" },
      "role": "first_frame"
    },
    {
      "type": "image_url",
      "image_url": { "url": "https://your-cdn.example.com/last-frame.jpg" },
      "role": "last_frame"
    }
  ],
  "resolution": "768P",
  "duration": 5,
  "ratio": "adaptive"
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/minimax/v2/video_generation",
    headers=HEADERS,
    json={
        "model": "MiniMax-H3",
        "content": [
            {"type": "text", "text": "镜头缓慢向前推进，热气从拉面碗上升腾，背景食客自然虚化。"},
            {"type": "image_url", "image_url": {"url": "https://your-cdn.example.com/first-frame.jpg"}, "role": "first_frame"},
            {"type": "image_url", "image_url": {"url": "https://your-cdn.example.com/last-frame.jpg"}, "role": "last_frame"},
        ],
        "resolution": "768P",
        "duration": 5,
        "ratio": "adaptive",
    },
    timeout=60,
)
```

```javascript
const resp = await fetch(`${BASE_URL}/api/minimax/v2/video_generation`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    model: "MiniMax-H3",
    content: [
      { type: "text", text: "镜头缓慢向前推进，热气从拉面碗上升腾，背景食客自然虚化。" },
      { type: "image_url", image_url: { url: "https://your-cdn.example.com/first-frame.jpg" }, role: "first_frame" },
      { type: "image_url", image_url: { url: "https://your-cdn.example.com/last-frame.jpg" }, role: "last_frame" },
    ],
    resolution: "768P",
    duration: 5,
    ratio: "adaptive",
  }),
});
```

#### 多模态参考生视频 (r2va)

```bash
curl --request POST \
  --url "https://metaso.cn/api/minimax/v2/video_generation" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "model": "MiniMax-H3",
  "content": [
    {
      "type": "text",
      "text": "图片1中的角色在雨夜街头转身说话，运镜节奏参考视频1，音色参考音频1。"
    },
    {
      "type": "image_url",
      "image_url": { "url": "https://your-cdn.example.com/character.png" },
      "role": "reference_image"
    },
    {
      "type": "video_url",
      "video_url": { "url": "https://your-cdn.example.com/motion-ref.mp4" },
      "role": "reference_video"
    },
    {
      "type": "audio_url",
      "audio_url": { "url": "https://your-cdn.example.com/voice-ref.mp3" },
      "role": "reference_audio"
    }
  ],
  "resolution": "2K",
  "duration": 5,
  "ratio": "adaptive"
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/minimax/v2/video_generation",
    headers=HEADERS,
    json={
        "model": "MiniMax-H3",
        "content": [
            {"type": "text", "text": "图片1中的角色在雨夜街头转身说话，运镜节奏参考视频1，音色参考音频1。"},
            {"type": "image_url", "image_url": {"url": "https://your-cdn.example.com/character.png"}, "role": "reference_image"},
            {"type": "video_url", "video_url": {"url": "https://your-cdn.example.com/motion-ref.mp4"}, "role": "reference_video"},
            {"type": "audio_url", "audio_url": {"url": "https://your-cdn.example.com/voice-ref.mp3"}, "role": "reference_audio"},
        ],
        "resolution": "2K",
        "duration": 5,
        "ratio": "adaptive",
    },
    timeout=60,
)
```

```javascript
const resp = await fetch(`${BASE_URL}/api/minimax/v2/video_generation`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    model: "MiniMax-H3",
    content: [
      { type: "text", text: "图片1中的角色在雨夜街头转身说话，运镜节奏参考视频1，音色参考音频1。" },
      { type: "image_url", image_url: { url: "https://your-cdn.example.com/character.png" }, role: "reference_image" },
      { type: "video_url", video_url: { url: "https://your-cdn.example.com/motion-ref.mp4" }, role: "reference_video" },
      { type: "audio_url", audio_url: { url: "https://your-cdn.example.com/voice-ref.mp3" }, role: "reference_audio" },
    ],
    resolution: "2K",
    duration: 5,
    ratio: "adaptive",
  }),
});
```

#### 首尾帧 + 参考图混用

```bash
curl --request POST \
  --url "https://metaso.cn/api/minimax/v2/video_generation" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "model": "MiniMax-H3",
  "content": [
    { "type": "text", "text": "从首帧平滑过渡到尾帧，保持参考图中角色的外观与服装一致。" },
    { "type": "image_url", "image_url": { "url": "https://your-cdn.example.com/first-frame.jpg" }, "role": "first_frame" },
    { "type": "image_url", "image_url": { "url": "https://your-cdn.example.com/last-frame.jpg" }, "role": "last_frame" },
    { "type": "image_url", "image_url": { "url": "https://your-cdn.example.com/reference.jpg" }, "role": "reference_image" }
  ],
  "resolution": "2K",
  "duration": 5,
  "ratio": "adaptive"
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/minimax/v2/video_generation",
    headers=HEADERS,
    json={
        "model": "MiniMax-H3",
        "content": [
            {"type": "text", "text": "从首帧平滑过渡到尾帧，保持参考图中角色的外观与服装一致。"},
            {"type": "image_url", "image_url": {"url": "https://your-cdn.example.com/first-frame.jpg"}, "role": "first_frame"},
            {"type": "image_url", "image_url": {"url": "https://your-cdn.example.com/last-frame.jpg"}, "role": "last_frame"},
            {"type": "image_url", "image_url": {"url": "https://your-cdn.example.com/reference.jpg"}, "role": "reference_image"},
        ],
        "resolution": "2K",
        "duration": 5,
        "ratio": "adaptive",
    },
    timeout=60,
)
```

```javascript
const resp = await fetch(`${BASE_URL}/api/minimax/v2/video_generation`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    model: "MiniMax-H3",
    content: [
      { type: "text", text: "从首帧平滑过渡到尾帧，保持参考图中角色的外观与服装一致。" },
      { type: "image_url", image_url: { url: "https://your-cdn.example.com/first-frame.jpg" }, role: "first_frame" },
      { type: "image_url", image_url: { url: "https://your-cdn.example.com/last-frame.jpg" }, role: "last_frame" },
      { type: "image_url", image_url: { url: "https://your-cdn.example.com/reference.jpg" }, role: "reference_image" },
    ],
    resolution: "2K",
    duration: 5,
    ratio: "adaptive",
  }),
});
```

#### 优先通道 + 尾帧 + 回调

```bash
curl --request POST \
  --url "https://metaso.cn/api/minimax/v2/video_generation" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --header "Idempotency-Key: 550e8400-e29b-41d4-a716-446655440009" \
  --data '{
  "model": "MiniMax-H3",
  "content": [
    { "type": "text", "text": "霓虹雨夜航拍镜头，车流如光带穿过立交桥，缓慢拉远。" }
  ],
  "resolution": "768P",
  "duration": 6,
  "ratio": "16:9",
  "fast_mode": true,
  "context_ir_enabled": false,
  "generate_tail_frame": true,
  "callback_url": "https://your-server.example.com/webhooks/metaso-h3"
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/minimax/v2/video_generation",
    headers={**HEADERS, "Idempotency-Key": str(uuid.uuid4())},
    json={
        "model": "MiniMax-H3",
        "content": [
            {"type": "text", "text": "霓虹雨夜航拍镜头，车流如光带穿过立交桥，缓慢拉远。"}
        ],
        "resolution": "768P",
        "duration": 6,
        "ratio": "16:9",
        "fast_mode": True,
        "context_ir_enabled": False,
        "generate_tail_frame": True,
        "callback_url": "https://your-server.example.com/webhooks/metaso-h3",
    },
    timeout=60,
)
```

```javascript
const resp = await fetch(`${BASE_URL}/api/minimax/v2/video_generation`, {
  method: "POST",
  headers: { ...HEADERS, "Idempotency-Key": crypto.randomUUID() },
  body: JSON.stringify({
    model: "MiniMax-H3",
    content: [
      { type: "text", text: "霓虹雨夜航拍镜头，车流如光带穿过立交桥，缓慢拉远。" },
    ],
    resolution: "768P",
    duration: 6,
    ratio: "16:9",
    fast_mode: true,
    context_ir_enabled: false,
    generate_tail_frame: true,
    callback_url: "https://your-server.example.com/webhooks/metaso-h3",
  }),
});
```

#### 无声视频 (generate_audio=false)

```bash
curl --request POST \
  --url "https://metaso.cn/api/minimax/v2/video_generation" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "model": "MiniMax-H3",
  "content": [
    { "type": "text", "text": "晨雾笼罩的江南水乡，一叶乌篷船缓缓划过拱桥，电影级慢推镜头。" }
  ],
  "resolution": "2K",
  "duration": 5,
  "ratio": "16:9",
  "generate_audio": false
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/minimax/v2/video_generation",
    headers=HEADERS,
    json={
        "model": "MiniMax-H3",
        "content": [
            {"type": "text", "text": "晨雾笼罩的江南水乡，一叶乌篷船缓缓划过拱桥，电影级慢推镜头。"}
        ],
        "resolution": "2K",
        "duration": 5,
        "ratio": "16:9",
        "generate_audio": False,
    },
    timeout=60,
)
```

```javascript
const resp = await fetch(`${BASE_URL}/api/minimax/v2/video_generation`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    model: "MiniMax-H3",
    content: [
      { type: "text", text: "晨雾笼罩的江南水乡，一叶乌篷船缓缓划过拱桥，电影级慢推镜头。" },
    ],
    resolution: "2K",
    duration: 5,
    ratio: "16:9",
    generate_audio: false,
  }),
});
```

### 响应示例

#### 200 成功
```json
{
  "task_id": "424010985738629"
}
```

#### 400 参数错误
```json
{
  "type": "error",
  "error": {
    "type": "bad_request_error",
    "message": "invalid params, content must include a non-empty text item (prompt is required) (2013)",
    "http_code": "400"
  },
  "request_id": "021785229015510a2c883cf675b9804d"
}
```

#### 402 余额不足
```json
{
  "type": "error",
  "error": {
    "type": "insufficient_balance_error",
    "message": "insufficient balance (1008)",
    "http_code": "402"
  },
  "request_id": "021785229015510a2c883cf675b9804d"
}
```

#### 422 内容审核拦截
```json
{
  "type": "error",
  "error": {
    "type": "unprocessable_entity_error",
    "message": "video description contains sensitive content (1026)",
    "http_code": "422"
  },
  "request_id": "021785229015510a2c883cf675b9804d"
}
```

#### 429 限流
```json
{
  "type": "error",
  "error": {
    "type": "rate_limit_error",
    "message": "rate limit, please retry later (1002)",
    "http_code": "429"
  },
  "request_id": "021785229015510a2c883cf675b9804d"
}
```

---

## H3 Context IR 提示词增强

`POST https://metaso.cn/api/minimax/v2/h3_context_ir`

独立调用 MiniMax-H3 的多模态语义理解与分镜提示词增强任务，输出细化后的导演级脚本文本（modality="text"）。适用于希望在真正生成视频前先审核或二次编辑扩写后提示词的流水线。

### Body 参数

| 字段 | 类型 | 必填 | 默认 / 可选值 | 说明 |
| --- | --- | --- | --- | --- |
| `model` | string | 必填 | `MiniMax-H3` | 仅支持 MiniMax-H3。 |
| `content` | object[] | 必填 | - | 与视频生成相同的多模态对象数组，至少包含 1 条非空 text 项，可附带首尾帧图片或参考视频/音频。 |
| `content[].type` | string | 必填 | `text \| image_url \| video_url \| audio_url` | 数组元素内容类型。 |
| `content[].text` | string | type=text 必填 | - | 待增强的原始视频提示词。 |
| `content[].image_url` | object | type=image_url 必填 | - | 图片媒体包装对象，结构为 { "url": "..." }。 |
| `content[].image_url.url` | string | type=image_url 必填 | - | 图片地址（公网 URL / Base64 Data URI / mm_file://<file_id>）。 |
| `content[].video_url` | object | type=video_url 必填 | - | 参考视频包装对象，结构为 { "url": "..." }。 |
| `content[].video_url.url` | string | type=video_url 必填 | - | 参考视频地址。 |
| `content[].audio_url` | object | type=audio_url 必填 | - | 参考音频包装对象，结构为 { "url": "..." }。 |
| `content[].audio_url.url` | string | type=audio_url 必填 | - | 参考音频地址。 |
| `content[].role` | string | 媒体项必填 | `first_frame \| last_frame \| reference_image \| reference_video \| reference_audio` | 媒体项角色定义，规则与创建视频任务一致。 |
| `duration` | integer | 必填 | `4–30` | 目标视频时长（秒），用于规划镜头节奏。 |
| `ratio` | string | 必填 | `adaptive \| 21:9 \| 16:9 \| 4:3 \| 1:1 \| 3:4 \| 9:16` | 目标画面比例；纯文生视频不可传 adaptive。 |
| `callback_url` | string | 选填 | - | 异步完成回调地址（需响应首次 challenge 握手校验）。 |


### 响应字段

| 字段 | 类型 | 必填 | 默认 / 可选值 | 说明 |
| --- | --- | --- | --- | --- |
| `task_id` | string | 返回 | - | 异步 Context IR 任务 ID，通过查询接口轮询并在 succeeded 后读取 task.content.prompt。 |


### 注意事项

- 不要传入 resolution 字段，且不可传 fast_mode=true。
- 创建后返回 task_id，调用 GET /api/minimax/v2/query/video_generation/{taskId} 轮询，成功后从 task.content.prompt 读取增强文本（task_type 为 h3_context_ir，modality 为 text）。
- 如在视频生成前已单独调用本接口，可在后续视频生成请求中设置 context_ir_enabled=false 避免重复扩写。

### 请求示例

#### 文生视频 (t2va)

```bash
curl --request POST \
  --url "https://metaso.cn/api/minimax/v2/h3_context_ir" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "model": "MiniMax-H3",
  "content": [
    {
      "type": "text",
      "text": "一只小狐狸在雪夜森林里寻找发光的灯笼，宫崎骏动画质感。"
    }
  ],
  "duration": 5,
  "ratio": "16:9"
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/minimax/v2/h3_context_ir",
    headers=HEADERS,
    json={
        "model": "MiniMax-H3",
        "content": [{"type": "text", "text": "一只小狐狸在雪夜森林里寻找发光的灯笼，宫崎骏动画质感。"}],
        "duration": 5,
        "ratio": "16:9",
    },
    timeout=60,
)
```

```javascript
const resp = await fetch(`${BASE_URL}/api/minimax/v2/h3_context_ir`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    model: "MiniMax-H3",
    content: [{ type: "text", text: "一只小狐狸在雪夜森林里寻找发光的灯笼，宫崎骏动画质感。" }],
    duration: 5,
    ratio: "16:9",
  }),
});
```

#### 图生视频 (i2va)

```bash
curl --request POST \
  --url "https://metaso.cn/api/minimax/v2/h3_context_ir" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "model": "MiniMax-H3",
  "content": [
    { "type": "text", "text": "将焦点切到背景人群，同时让拉面碗升起更多热气。" },
    { "type": "image_url", "image_url": { "url": "https://your-cdn.example.com/first-frame.jpg" }, "role": "first_frame" }
  ],
  "duration": 5,
  "ratio": "adaptive"
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/minimax/v2/h3_context_ir",
    headers=HEADERS,
    json={
        "model": "MiniMax-H3",
        "content": [
            {"type": "text", "text": "将焦点切到背景人群，同时让拉面碗升起更多热气。"},
            {"type": "image_url", "image_url": {"url": "https://your-cdn.example.com/first-frame.jpg"}, "role": "first_frame"},
        ],
        "duration": 5,
        "ratio": "adaptive",
    },
    timeout=60,
)
```

```javascript
const resp = await fetch(`${BASE_URL}/api/minimax/v2/h3_context_ir`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    model: "MiniMax-H3",
    content: [
      { type: "text", text: "将焦点切到背景人群，同时让拉面碗升起更多热气。" },
      { type: "image_url", image_url: { url: "https://your-cdn.example.com/first-frame.jpg" }, role: "first_frame" },
    ],
    duration: 5,
    ratio: "adaptive",
  }),
});
```

#### 多模态参考 (r2va)

```bash
curl --request POST \
  --url "https://metaso.cn/api/minimax/v2/h3_context_ir" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "model": "MiniMax-H3",
  "content": [
    { "type": "text", "text": "角色说话：Follow the wind, live free. 运镜参考视频1，音色参考音频1。" },
    { "type": "video_url", "video_url": { "url": "https://your-cdn.example.com/motion-ref.mp4" }, "role": "reference_video" },
    { "type": "audio_url", "audio_url": { "url": "https://your-cdn.example.com/voice-ref.mp3" }, "role": "reference_audio" }
  ],
  "duration": 5,
  "ratio": "adaptive"
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/minimax/v2/h3_context_ir",
    headers=HEADERS,
    json={
        "model": "MiniMax-H3",
        "content": [
            {"type": "text", "text": "角色说话：Follow the wind, live free. 运镜参考视频1，音色参考音频1。"},
            {"type": "video_url", "video_url": {"url": "https://your-cdn.example.com/motion-ref.mp4"}, "role": "reference_video"},
            {"type": "audio_url", "audio_url": {"url": "https://your-cdn.example.com/voice-ref.mp3"}, "role": "reference_audio"},
        ],
        "duration": 5,
        "ratio": "adaptive",
    },
    timeout=60,
)
```

```javascript
const resp = await fetch(`${BASE_URL}/api/minimax/v2/h3_context_ir`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    model: "MiniMax-H3",
    content: [
      { type: "text", text: "角色说话：Follow the wind, live free. 运镜参考视频1，音色参考音频1。" },
      { type: "video_url", video_url: { url: "https://your-cdn.example.com/motion-ref.mp4" }, role: "reference_video" },
      { type: "audio_url", audio_url: { url: "https://your-cdn.example.com/voice-ref.mp3" }, role: "reference_audio" },
    ],
    duration: 5,
    ratio: "adaptive",
  }),
});
```

### 响应示例

#### 200 创建响应
```json
{
  "task_id": "424010985738630"
}
```

#### 200 查询成功 (prompt)
```json
{
  "task": {
    "id": "424010985738630",
    "model": "MiniMax-H3",
    "status": "succeeded",
    "created_at": 1785125529,
    "updated_at": 1785125536,
    "content": {
      "prompt": "雪夜静谧的森林中，暖黄色手绘质感灯光洒在厚厚积雪上，一只蓬松橘色小狐狸仰头缓步走向悬在松枝间的微光灯笼，雪花轻落，慢推中近景镜头。"
    },
    "duration": 5,
    "ratio": "16:9",
    "task_type": "h3_context_ir",
    "modality": "text",
    "usage": {
      "total_tokens": 218,
      "prompt_tokens": 42,
      "completion_tokens": 176
    }
  }
}
```

#### 400 参数错误
```json
{
  "type": "error",
  "error": {
    "type": "bad_request_error",
    "message": "h3_context_ir does not accept resolution or fast_mode (2013)",
    "http_code": "400"
  },
  "request_id": "021785229015510a2c883cf675b9804d"
}
```

---

## 视频再生成（768P → 2K 超清升级）

`POST https://metaso.cn/api/minimax/v2/video_regeneration`

将已生成的 MiniMax-H3 768P 视频升级再生成为 2K 电影级版本，保留原动作构图与声音表现。支持「按原任务 ID（source_task_id）」以及「提交源视频（base_video）+ 原始提示词与素材」共 4 种常见调用场景。

### Body 参数

| 字段 | 类型 | 必填 | 默认 / 可选值 | 说明 |
| --- | --- | --- | --- | --- |
| `model` | string | 必填 | `MiniMax-H3` | 固定 MiniMax-H3。 |
| `resolution` | string | 必填 | `2K` | 固定 2K。 |
| `source_task_id` | string | 与 content 二选一 | - | 源 768P 任务 ID（须属于当前账号、状态为 succeeded、在 7 天窗口内且时长 ≤ 15 秒；部分账号需白名单权限）。 |
| `content` | object[] | 与 source_task_id 二选一 | - | 按源视频模式时的多模态对象数组：必须包含原任务最终提示词（text）、唯一一条 role="base_video" 的源 768P 视频，以及原任务所用的全部首尾帧/参考素材对象。 |
| `content[].type` | string | 传 content 时必填 | `text \| image_url \| video_url \| audio_url` | 单个数组元素类型。 |
| `content[].text` | string | type=text 必填 | - | 原任务的最终完整提示词（建议通过 return_result_prompt=true 从原任务查询获取，确保与 768P 一致）。 |
| `content[].image_url` | object | type=image_url 必填 | - | 原任务图片素材包装对象，结构为 { "url": "..." }。 |
| `content[].image_url.url` | string | type=image_url 必填 | - | 原任务首尾帧或参考图地址（公网 URL / Base64 Data URI / mm_file://<file_id>）。 |
| `content[].video_url` | object | type=video_url 必填 | - | 视频包装对象，结构为 { "url": "..." }；源 768P 视频与原参考视频均使用该字段并通过 role 区分。 |
| `content[].video_url.url` | string | type=video_url 必填 | - | 源 768P 视频（role="base_video"）或原参考视频（role="reference_video"）地址。 |
| `content[].audio_url` | object | type=audio_url 必填 | - | 原任务参考音频包装对象，结构为 { "url": "..." }。 |
| `content[].audio_url.url` | string | type=audio_url 必填 | - | 原任务参考音频地址。 |
| `content[].role` | string | 媒体项必填 | `base_video \| first_frame \| last_frame \| reference_image \| reference_video \| reference_audio` | 媒体角色。源 768P 视频必须传 base_video 且整个 content 数组中仅能出现 1 次；其余原始素材保持原 role。 |
| `callback_url` | string | 选填 | - | 异步完成回调地址（需响应首次 challenge 握手校验）。 |
| `aigc_watermark` | boolean | 选填 | `false` | 是否添加 AIGC 水印。 |


### 响应字段

| 字段 | 类型 | 必填 | 默认 / 可选值 | 说明 |
| --- | --- | --- | --- | --- |
| `task_id` | string | 返回 | - | 2K 再生成任务 ID，复用 GET /api/minimax/v2/query/video_generation/{taskId} 轮询结果。 |


### 源视频 `base_video` 硬性规格要求（请求体总大小 ≤ 64 MiB）

| 校验项 | 硬性规格要求 |
| --- | --- |
| 音轨 | 必须包含音轨；使用 `generate_audio=false` 生成的无音轨视频不可再生成 |
| 帧率 | 24 fps |
| 宽 / 高 | 均须可被 32 整除 |
| 像素面积 | 768×768 至 768×1344（含边界） |
| 总帧数与时长 | 107–362 帧（每档递增 17 帧，约 4–15 秒） |

### 注意事项

- source_task_id 与 content 必须且只能提供其一；不支持传入 fast_mode=true。
- 源视频规格要求：符合 MiniMax-H3 768P 输出规格（必须包含音轨，使用 generate_audio=false 生成的无音轨视频不可再生成；24 fps、宽高被 32 整除、像素面积 768×768–768×1344、总帧数 107–362 且每档递增 17 帧，时长 ≤ 15 秒）。
- 按源视频模式升级图生/多模态任务时，须把原任务的所有首尾帧、参考图、参考视频、参考音频一并按原 role 放进 content 数组，最后附带一条 role="base_video" 的 768P 视频。
- 查询结果与普通视频生成复用同一查询接口，返回中 task.task_type 为 "regeneration"。

### 请求示例

#### 按任务 ID 再生成

```bash
curl --request POST \
  --url "https://metaso.cn/api/minimax/v2/video_regeneration" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "model": "MiniMax-H3",
  "source_task_id": "424010985738629",
  "resolution": "2K"
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/minimax/v2/video_regeneration",
    headers=HEADERS,
    json={
        "model": "MiniMax-H3",
        "source_task_id": "424010985738629",
        "resolution": "2K",
    },
    timeout=60,
)
```

```javascript
const resp = await fetch(`${BASE_URL}/api/minimax/v2/video_regeneration`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    model: "MiniMax-H3",
    source_task_id: "424010985738629",
    resolution: "2K",
  }),
});
```

#### 源视频 · 文生 (base_video)

```bash
curl --request POST \
  --url "https://metaso.cn/api/minimax/v2/video_regeneration" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "model": "MiniMax-H3",
  "content": [
    {
      "type": "text",
      "text": "史诗级太空歌剧院线预告：女舰长独自站在巨大观景窗前，最后一支舰队正在集结并跃迁离去，强光爆闪、舰桥震动，她被留在原地。"
    },
    {
      "type": "video_url",
      "video_url": { "url": "https://your-cdn.example.com/h3-t2va-768p.mp4" },
      "role": "base_video"
    }
  ],
  "resolution": "2K"
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/minimax/v2/video_regeneration",
    headers=HEADERS,
    json={
        "model": "MiniMax-H3",
        "content": [
            {
                "type": "text",
                "text": "史诗级太空歌剧院线预告：女舰长独自站在巨大观景窗前，最后一支舰队正在集结并跃迁离去，强光爆闪、舰桥震动，她被留在原地。",
            },
            {
                "type": "video_url",
                "video_url": {"url": "https://your-cdn.example.com/h3-t2va-768p.mp4"},
                "role": "base_video",
            },
        ],
        "resolution": "2K",
    },
    timeout=60,
)
```

```javascript
const resp = await fetch(`${BASE_URL}/api/minimax/v2/video_regeneration`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    model: "MiniMax-H3",
    content: [
      {
        type: "text",
        text: "史诗级太空歌剧院线预告：女舰长独自站在巨大观景窗前，最后一支舰队正在集结并跃迁离去，强光爆闪、舰桥震动，她被留在原地。",
      },
      {
        type: "video_url",
        video_url: { url: "https://your-cdn.example.com/h3-t2va-768p.mp4" },
        role: "base_video",
      },
    ],
    resolution: "2K",
  }),
});
```

#### 源视频 · 图生 (first_frame + base_video)

```bash
curl --request POST \
  --url "https://metaso.cn/api/minimax/v2/video_regeneration" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "model": "MiniMax-H3",
  "content": [
    {
      "type": "text",
      "text": "镜头缓慢向前推进，热气从拉面碗上升腾，背景食客自然虚化。"
    },
    {
      "type": "image_url",
      "image_url": { "url": "https://your-cdn.example.com/first-frame.jpg" },
      "role": "first_frame"
    },
    {
      "type": "video_url",
      "video_url": { "url": "https://your-cdn.example.com/h3-i2va-768p.mp4" },
      "role": "base_video"
    }
  ],
  "resolution": "2K"
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/minimax/v2/video_regeneration",
    headers=HEADERS,
    json={
        "model": "MiniMax-H3",
        "content": [
            {"type": "text", "text": "镜头缓慢向前推进，热气从拉面碗上升腾，背景食客自然虚化。"},
            {"type": "image_url", "image_url": {"url": "https://your-cdn.example.com/first-frame.jpg"}, "role": "first_frame"},
            {"type": "video_url", "video_url": {"url": "https://your-cdn.example.com/h3-i2va-768p.mp4"}, "role": "base_video"},
        ],
        "resolution": "2K",
    },
    timeout=60,
)
```

```javascript
const resp = await fetch(`${BASE_URL}/api/minimax/v2/video_regeneration`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    model: "MiniMax-H3",
    content: [
      { type: "text", text: "镜头缓慢向前推进，热气从拉面碗上升腾，背景食客自然虚化。" },
      { type: "image_url", image_url: { url: "https://your-cdn.example.com/first-frame.jpg" }, role: "first_frame" },
      { type: "video_url", video_url: { url: "https://your-cdn.example.com/h3-i2va-768p.mp4" }, role: "base_video" },
    ],
    resolution: "2K",
  }),
});
```

#### 源视频 · 多模态参考

```bash
curl --request POST \
  --url "https://metaso.cn/api/minimax/v2/video_regeneration" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "model": "MiniMax-H3",
  "content": [
    {
      "type": "text",
      "text": "角色说话：Follow the wind, live free. Leave worries behind, enjoy the moment，音色参考音频1"
    },
    {
      "type": "video_url",
      "video_url": { "url": "https://your-cdn.example.com/motion-ref.mp4" },
      "role": "reference_video"
    },
    {
      "type": "audio_url",
      "audio_url": { "url": "https://your-cdn.example.com/voice-ref.mp3" },
      "role": "reference_audio"
    },
    {
      "type": "video_url",
      "video_url": { "url": "https://your-cdn.example.com/h3-r2va-768p.mp4" },
      "role": "base_video"
    }
  ],
  "resolution": "2K"
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/minimax/v2/video_regeneration",
    headers=HEADERS,
    json={
        "model": "MiniMax-H3",
        "content": [
            {"type": "text", "text": "角色说话：Follow the wind, live free. Leave worries behind, enjoy the moment，音色参考音频1"},
            {"type": "video_url", "video_url": {"url": "https://your-cdn.example.com/motion-ref.mp4"}, "role": "reference_video"},
            {"type": "audio_url", "audio_url": {"url": "https://your-cdn.example.com/voice-ref.mp3"}, "role": "reference_audio"},
            {"type": "video_url", "video_url": {"url": "https://your-cdn.example.com/h3-r2va-768p.mp4"}, "role": "base_video"},
        ],
        "resolution": "2K",
    },
    timeout=60,
)
```

```javascript
const resp = await fetch(`${BASE_URL}/api/minimax/v2/video_regeneration`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    model: "MiniMax-H3",
    content: [
      { type: "text", text: "角色说话：Follow the wind, live free. Leave worries behind, enjoy the moment，音色参考音频1" },
      { type: "video_url", video_url: { url: "https://your-cdn.example.com/motion-ref.mp4" }, role: "reference_video" },
      { type: "audio_url", audio_url: { url: "https://your-cdn.example.com/voice-ref.mp3" }, role: "reference_audio" },
      { type: "video_url", video_url: { url: "https://your-cdn.example.com/h3-r2va-768p.mp4" }, role: "base_video" },
    ],
    resolution: "2K",
  }),
});
```

### 响应示例

#### 200 创建响应
```json
{
  "task_id": "424010985738631"
}
```

#### 200 查询运行中
```json
{
  "task": {
    "id": "424010985738631",
    "model": "MiniMax-H3",
    "status": "running",
    "created_at": 1785126001,
    "updated_at": 1785126020,
    "resolution": "2K",
    "duration": 5,
    "ratio": "16:9",
    "task_type": "regeneration",
    "modality": "video",
    "usage": {}
  }
}
```

#### 200 查询成功 (2K)
```json
{
  "task": {
    "id": "424010985738631",
    "model": "MiniMax-H3",
    "status": "succeeded",
    "created_at": 1785126001,
    "updated_at": 1785126320,
    "content": {
      "url": "https://metaso.cn/api/minimax/v2/video_generation/424010985738631/content?expires=1785212720&signature=..."
    },
    "resolution": "2K",
    "duration": 5,
    "ratio": "16:9",
    "task_type": "regeneration",
    "modality": "video",
    "usage": {
      "total_seconds": 5,
      "input_seconds": 0,
      "output_seconds": 5,
      "input_image_count": 1
    }
  }
}
```

#### 400 参数错误
```json
{
  "type": "error",
  "error": {
    "type": "bad_request_error",
    "message": "video regeneration requires exactly one of source_task_id or content (2013)",
    "http_code": "400"
  },
  "request_id": "021785229015510a2c883cf675b9804d"
}
```

#### 402 余额不足
```json
{
  "type": "error",
  "error": {
    "type": "insufficient_balance_error",
    "message": "insufficient balance (1008)",
    "http_code": "402"
  },
  "request_id": "021785229015510a2c883cf675b9804d"
}
```

---

## 查询任务、任务列表与取消任务

`GET https://metaso.cn/api/minimax/v2/query/video_generation/{taskId}`

查询最近 7 天内的视频生成、Context IR、再生成及 Seedance 任务状态与产物地址；同时支持分页检索任务列表与取消尚未结束的任务。

### Path 参数

| 字段 | 类型 | 必填 | 默认 / 可选值 | 说明 |
| --- | --- | --- | --- | --- |
| `taskId` | string | 单任务查询/取消必填 | - | 创建接口返回的任务 ID。 |


### Query 参数

| 字段 | 类型 | 必填 | 默认 / 可选值 | 说明 |
| --- | --- | --- | --- | --- |
| `return_result_prompt` | boolean | 单任务查询选填 | `false` | 为 true 时在单任务结果中附带实际执行/扩写后的提示词（便于复用至 2K 再生成）。 |
| `page_num / page_size` | integer | 列表查询选填 | `1 / 20（最大 100）` | GET /api/minimax/v2/query/video_generation 的分页参数。 |
| `filter.status` | string | 列表查询选填 | `queued \| running \| succeeded \| failed \| cancelled` | 按状态过滤任务列表。 |
| `filter.task_ids` | string[] | 列表查询选填 | - | 按多个 taskId 批量查询（如重复传参或逗号分隔）。 |
| `filter.model` | string | 列表查询选填 | - | 按模型名称过滤（如 MiniMax-H3）。 |
| `filter.task_type` | string | 列表查询选填 | `generation \| regeneration \| h3_context_ir` | 按任务类型过滤。 |


### 响应字段

| 字段 | 类型 | 必填 | 默认 / 可选值 | 说明 |
| --- | --- | --- | --- | --- |
| `task` | object | 单任务返回 | - | 单个任务详情对象。 |
| `task.id` | string | 单任务返回 | - | 任务唯一 ID。 |
| `task.model` | string | 单任务返回 | - | 任务使用的模型 ID（如 MiniMax-H3、seedance-2.5）。 |
| `task.status` | string | 单任务返回 | `processing \| queued \| running \| succeeded \| failed \| cancelled` | 任务当前状态，详见下方状态机表。 |
| `task.task_type` | string | 单任务返回 | `generation \| regeneration \| h3_context_ir` | 任务类型。 |
| `task.modality` | string | 单任务返回 | `video \| text` | 输出模态：视频任务为 video，Context IR 为 text。 |
| `task.content` | object | 成功返回 | - | 任务产出对象（succeeded 时出现）。 |
| `task.content.url` | string | 视频成功返回 | - | 带时效签名的 MP4 下载链接，无需额外 Header 即可下载。 |
| `task.content.prompt` | string | Context IR 成功返回 | - | H3 Context IR 任务（modality="text"）增强后的提示词文本。 |
| `task.result_prompt` | string | return_result_prompt=true 返回 | - | 当单任务查询携带 return_result_prompt=true 时返回实际执行/扩写后的最终提示词（可直接复用至 2K 再生成）。 |
| `task.usage` | object | 单任务返回 | - | 任务计费用量统计对象（运行中为空对象 {}）。 |
| `task.usage.total_seconds` | number | 视频成功返回 | - | 总计费秒数。 |
| `task.usage.input_seconds` | number | 视频成功返回 | - | 输入参考视频计费秒数。 |
| `task.usage.output_seconds` | number | 视频成功返回 | - | 实际输出视频秒数。 |
| `task.usage.input_image_count` | integer | 可选返回 | - | 输入图片总张数。 |
| `task.error` | object | 失败返回 | - | 任务失败时的错误对象，包含 code 与 message。 |
| `task.error.code` | string | 失败返回 | - | 错误码。 |
| `task.error.message` | string | 失败返回 | - | 人类可读错误原因。 |
| `items` | object[] | 列表接口返回 | - | GET /api/minimax/v2/query/video_generation 返回的任务对象数组，每个元素的内部结构与上方 task 对象完全一致。 |
| `items[].id` | string | 列表接口返回 | - | 任务 ID。 |
| `items[].status` | string | 列表接口返回 | - | 任务状态（queued / running / succeeded / failed / cancelled）。 |
| `items[].content` | object | 列表项成功时返回 | - | 单条任务产物对象，结构同 task.content。 |
| `items[].content.url` | string | 列表项成功时返回 | - | 已成功任务的签名 MP4 下载地址。 |
| `total` | integer | 列表接口返回 | - | 符合过滤条件的任务总条数。 |
| `task_id` | string | DELETE 取消返回 | - | 被取消/删除的任务 ID。 |
| `action` | string | DELETE 取消返回 | `cancelled \| deleted` | 执行结果动作类型。 |
| `status` | string | DELETE 取消返回 | `cancelled \| deleted` | 取消/删除后的状态。 |


### 视频任务接口集合

| 方法 | 路径 | 用途 |
| --- | --- | --- |
| GET | /api/minimax/v2/query/video_generation/{taskId} | 查询单个任务状态、视频下载地址（task.content.url）与用量 |
| GET | /api/minimax/v2/query/video_generation | 分页查询最近任务列表，支持按状态/模型/类型过滤 |
| GET | /api/minimax/v2/query/video_generation/{taskId}/usage | 查询单任务精确积分扣费明细（输入/输出/Context IR/总积分） |
| DELETE | /api/minimax/v2/video_generation/{taskId} | 取消排队中或运行中的任务 |

### task.status 状态机

| 状态值 | 是否终态 | 说明与建议处理 |
| --- | --- | --- |
| processing / queued / running | 否 | 任务准备、排队或生成中，建议每 5–10 秒轮询一次 |
| succeeded | 是 | 生成成功。视频任务读取 task.content.url 下载 MP4；Context IR 任务读取 task.content.prompt |
| failed | 是 | 生成失败，读取 task.error（含 code / message），已预扣积分会自动退还 |
| cancelled | 是 | 任务已主动取消 |

### 请求示例

#### 查询单任务状态

```bash
curl --request GET \
  --url "https://metaso.cn/api/minimax/v2/query/video_generation/424010985738629" \
  --header "Authorization: Bearer $METASO_API_KEY"
```

```python
resp = requests.get(
    f"{BASE_URL}/api/minimax/v2/query/video_generation/424010985738629",
    headers={"Authorization": f"Bearer {API_KEY}"},
    timeout=30,
)
task = resp.json()["task"]
```

```javascript
const resp = await fetch(
  `${BASE_URL}/api/minimax/v2/query/video_generation/424010985738629`,
  { headers: { Authorization: `Bearer ${API_KEY}` } }
);
const { task } = await resp.json();
```

#### 查询并附带最终提示词

```bash
curl --request GET \
  --url "https://metaso.cn/api/minimax/v2/query/video_generation/424010985738629?return_result_prompt=true" \
  --header "Authorization: Bearer $METASO_API_KEY"
```

```python
resp = requests.get(
    f"{BASE_URL}/api/minimax/v2/query/video_generation/424010985738629",
    headers={"Authorization": f"Bearer {API_KEY}"},
    params={"return_result_prompt": "true"},
    timeout=30,
)
final_prompt = resp.json()["task"].get("result_prompt")
```

```javascript
const resp = await fetch(
  `${BASE_URL}/api/minimax/v2/query/video_generation/424010985738629?return_result_prompt=true`,
  { headers: { Authorization: `Bearer ${API_KEY}` } }
);
const { task } = await resp.json();
console.log(task.result_prompt);
```

#### 分页查询列表

```bash
curl --request GET \
  --url "https://metaso.cn/api/minimax/v2/query/video_generation?page_num=1&page_size=20&filter.status=succeeded" \
  --header "Authorization: Bearer $METASO_API_KEY"
```

```python
resp = requests.get(
    f"{BASE_URL}/api/minimax/v2/query/video_generation",
    headers={"Authorization": f"Bearer {API_KEY}"},
    params={"page_num": 1, "page_size": 20, "filter.status": "succeeded"},
    timeout=30,
)
data = resp.json()  # {"items": [...], "total": ...}
```

```javascript
const resp = await fetch(
  `${BASE_URL}/api/minimax/v2/query/video_generation?page_num=1&page_size=20&filter.status=succeeded`,
  { headers: { Authorization: `Bearer ${API_KEY}` } }
);
const { items, total } = await resp.json();
```

#### 取消任务 (DELETE)

```bash
curl --request DELETE \
  --url "https://metaso.cn/api/minimax/v2/video_generation/424010985738629" \
  --header "Authorization: Bearer $METASO_API_KEY"
```

```python
resp = requests.delete(
    f"{BASE_URL}/api/minimax/v2/video_generation/424010985738629",
    headers={"Authorization": f"Bearer {API_KEY}"},
    timeout=30,
)
```

```javascript
const resp = await fetch(
  `${BASE_URL}/api/minimax/v2/video_generation/424010985738629`,
  { method: "DELETE", headers: { Authorization: `Bearer ${API_KEY}` } }
);
```

### 响应示例

#### 200 已完成 (succeeded)
```json
{
  "task": {
    "id": "424010985738629",
    "model": "MiniMax-H3",
    "status": "succeeded",
    "created_at": 1785125529,
    "updated_at": 1785125946,
    "content": {
      "url": "https://metaso.cn/api/minimax/v2/video_generation/424010985738629/content?expires=1785212346&signature=..."
    },
    "resolution": "2K",
    "duration": 5,
    "ratio": "16:9",
    "task_type": "generation",
    "modality": "video",
    "usage": {
      "total_seconds": 5,
      "input_seconds": 0,
      "output_seconds": 5,
      "input_image_count": 1,
      "input_audio_seconds": 6
    }
  }
}
```

#### 200 运行中 (running)
```json
{
  "task": {
    "id": "424010985738629",
    "model": "MiniMax-H3",
    "status": "running",
    "created_at": 1785125529,
    "updated_at": 1785125540,
    "resolution": "2K",
    "duration": 5,
    "ratio": "16:9",
    "task_type": "generation",
    "modality": "video",
    "usage": {}
  }
}
```

#### 200 任务失败 (failed)
```json
{
  "task": {
    "id": "424010985738629",
    "model": "MiniMax-H3",
    "status": "failed",
    "created_at": 1785125529,
    "updated_at": 1785125600,
    "resolution": "2K",
    "duration": 5,
    "ratio": "16:9",
    "task_type": "generation",
    "modality": "video",
    "error": {
      "code": "1026",
      "message": "video generation failed due to content moderation"
    },
    "usage": {}
  }
}
```

#### 200 任务列表 (items)
```json
{
  "items": [
    {
      "id": "424010985738629",
      "model": "MiniMax-H3",
      "status": "succeeded",
      "created_at": 1785125529,
      "updated_at": 1785125946,
      "content": {
        "url": "https://metaso.cn/api/minimax/v2/video_generation/424010985738629/content?expires=1785212346&signature=..."
      },
      "resolution": "2K",
      "duration": 5,
      "ratio": "16:9",
      "task_type": "generation",
      "modality": "video"
    }
  ],
  "total": 1
}
```

#### 200 取消成功 (DELETE)
```json
{
  "task_id": "424010985738629",
  "action": "cancelled",
  "status": "cancelled"
}
```

#### 404 任务不存在
```json
{
  "type": "error",
  "error": {
    "type": "not_found_error",
    "message": "task not found",
    "http_code": "404"
  },
  "request_id": "021785229015510a2c883cf675b9804d"
}
```

---

## 下载结果视频与尾帧

`GET https://metaso.cn/api/minimax/v2/video_generation/{taskId}/content`

视频任务成功后，直接使用查询接口返回的签名 URL（task.content.url）即可免额外 Header 下载 MP4 成品，支持 HTTP Range 断点续传；若开启了 generate_tail_frame=true，可下载对应尾帧 JPEG 图片。

### Query 参数

| 字段 | 类型 | 必填 | 默认 / 可选值 | 说明 |
| --- | --- | --- | --- | --- |
| `expires` | integer | 必填（签名链接自带） | - | Unix 时间戳（秒），签名过期后重新调用查询接口即可获得新链接。 |
| `signature` | string | 必填（签名链接自带） | - | 服务端 HMAC 签名，请勿手动修改 URL 参数。 |


### 产物下载地址

| 产物 | 路径格式 | Content-Type |
| --- | --- | --- |
| 成品视频 | GET /api/minimax/v2/video_generation/{taskId}/content?expires=...&signature=... | video/mp4 |
| 尾帧图（需 generate_tail_frame=true） | GET /api/minimax/v2/video_generation/{taskId}/last-frame?expires=...&signature=... | image/jpeg |

### 请求示例

#### 下载成品视频

```bash
curl --fail --location '<task.content.url>' --output output.mp4
```

```python
video_url = task["content"]["url"]
with requests.get(video_url, stream=True, timeout=180) as r:
    r.raise_for_status()
    with open("output.mp4", "wb") as f:
        for chunk in r.iter_content(chunk_size=1024 * 1024):
            f.write(chunk)
```

```javascript
import fs from "node:fs";

const videoResp = await fetch(task.content.url);
if (!videoResp.ok) throw new Error(`Download failed: ${videoResp.status}`);
fs.writeFileSync("output.mp4", Buffer.from(await videoResp.arrayBuffer()));
```

#### Range 断点续传

```bash
# 仅拉取前 1 MiB 验证文件头或断点续传
curl --fail --location \
  --header "Range: bytes=0-1048575" \
  '<task.content.url>' --output part.mp4
```

```python
resp = requests.get(
    task["content"]["url"],
    headers={"Range": "bytes=0-1048575"},
    timeout=60,
)
assert resp.status_code in (200, 206)
```

```javascript
const partial = await fetch(task.content.url, {
  headers: { Range: "bytes=0-1048575" },
});
console.log(partial.status, partial.headers.get("content-range"));
```

#### 下载尾帧图 (JPEG)

```bash
# 创建任务时传入 generate_tail_frame=true；尾帧链接复用同一 expires/signature，将 /content 替换为 /last-frame
LAST_FRAME_URL="${VIDEO_URL/\/content?/\/last-frame?}"
curl --fail --location "$LAST_FRAME_URL" --output last-frame.jpg
```

```python
# 尾帧下载复用同一套 expires 与 signature，只需把路径中的 /content 改为 /last-frame
last_frame_url = task["content"]["url"].replace("/content?", "/last-frame?", 1)
img_resp = requests.get(last_frame_url, timeout=60)
img_resp.raise_for_status()
with open("last-frame.jpg", "wb") as f:
    f.write(img_resp.content)
```

```javascript
// 尾帧下载复用同一套 expires 与 signature，只需把路径中的 /content 改为 /last-frame
const lastFrameUrl = task.content.url.replace("/content?", "/last-frame?");
const frameResp = await fetch(lastFrameUrl);
if (!frameResp.ok) throw new Error(`Download failed: ${frameResp.status}`);
fs.writeFileSync("last-frame.jpg", Buffer.from(await frameResp.arrayBuffer()));
```

### 响应示例

#### 401 签名过期或无效
```json
{
  "type": "error",
  "error": {
    "type": "authorized_error",
    "message": "invalid or expired video download signature (1004)",
    "http_code": "401"
  },
  "request_id": "021785229015510a2c883cf675b9804d"
}
```

================================================================================

# HappyWan、Seedance 与兼容协议

## HappyWan 视频生成

`POST https://metaso.cn/api/minimax/v2/video_generation`

阿里云百炼 HappyWan 全能参考视频生成模型，直接复用秘塔统一的 POST /api/minimax/v2/video_generation 创建接口与 GET /api/minimax/v2/query/video_generation/{taskId} 查询接口，只需将请求体中的 model 设为 "happywan"。

> **HappyWan 与 MiniMax-H3 / Seedance 的关键参数差异**：① 分辨率全部为小写（480p / 720p / 1080p，默认 720p）；② 时长支持 2–45 整数秒（不支持自动时长）；③ 图片 ≤ 50（单边 240–8000px，≤ 30 MiB）、视频 ≤ 10（总 ≤ 45s，单边 240–4096px，24–60 FPS，≤ 200 MiB）、音频 ≤ 10（总 ≤ 45s，≤ 15 MiB）、总素材 ≤ 70、长宽比 ≤ 8:1；④ 支持单独传入尾帧（last_frame）及纯音频参考，且首尾帧模式允许选择固定画面比例；⑤ 首尾帧不可与参考素材混用；⑥ 不支持 fast_mode、Context IR 和视频再生成；⑦ 有/无参考视频同价，实际扣费以提交前积分报价为准。

### Body 参数

| 字段 | 类型 | 必填 | 默认 / 可选值 | 说明 |
| --- | --- | --- | --- | --- |
| `model` | string | 必填 | `happywan` | HappyWan 模型 ID，固定为 "happywan"。 |
| `content` | object[] | 必填 | - | 多模态对象数组，必须包含且仅包含 1 条非空 text 项，可组合首尾帧图片（first_frame / last_frame，支持单尾帧），或参考图/视频/音频（首尾帧不可与参考素材混用）。 |
| `content[].type` | string | 必填 | `text \| image_url \| video_url \| audio_url` | 单个数组元素类型。 |
| `content[].text` | string | type=text 必填 | - | 视频提示词（建议不超过 25,000 字符），多参考模式下可用「图1 / 视频1 / 音频1」按同类顺序引用素材。 |
| `content[].image_url` | object | type=image_url 必填 | - | 图片媒体包装对象，结构为 { "url": "..." }。 |
| `content[].image_url.url` | string | type=image_url 必填 | - | 图片地址（公网 URL / Base64 Data URI / mm_file://<file_id>），单边 240–8000px，单张 ≤ 30 MiB。 |
| `content[].video_url` | object | type=video_url 必填 | - | 参考视频包装对象，结构为 { "url": "..." }。 |
| `content[].video_url.url` | string | type=video_url 必填 | - | 参考视频地址，单段 2–45s（总 ≤ 45s），单边 240–4096px，24–60 FPS，单文件 ≤ 200 MiB。 |
| `content[].audio_url` | object | type=audio_url 必填 | - | 参考音频包装对象，结构为 { "url": "..." }。 |
| `content[].audio_url.url` | string | type=audio_url 必填 | - | 参考音频地址（支持纯音频参考），单段 2–45s（总 ≤ 45s），单文件 ≤ 15 MiB。 |
| `content[].role` | string | 媒体项必填 | `first_frame \| last_frame \| reference_image \| reference_video \| reference_audio` | 素材角色；图片必须显式传入 first_frame、last_frame 或 reference_image，首尾帧与参考素材互斥。 |
| `resolution` | string | 选填 | `480p \| 720p（默认） \| 1080p` | 输出分辨率，全部小写。 |
| `duration` | integer | 必填 | `2–45` | 生成视频时长（2 到 45 之间的整数秒，不支持自动时长）。 |
| `ratio` | string | 选填 | `adaptive（默认） \| 21:9 \| 16:9 \| 4:3 \| 1:1 \| 3:4 \| 9:16` | 画面比例；首尾帧模式同样支持指定固定比例或 adaptive。 |
| `aigc_watermark` | boolean | 选填 | `false` | 是否在生成视频右下角添加 AIGC 水印。 |
| `model_parameters` | object | 选填 | - | HappyWan 扩展控制参数对象（详见下方子字段）。 |
| `model_parameters.generate_audio` | boolean | 选填 | `true` | 是否生成伴随音频；默认 true，可设为 false 生成静音视频。 |
| `model_parameters.seed` | integer | 选填 | `0–2147483647` | 随机数种子，固定后有助于结果复现。 |
| `model_parameters.output_format` | string | 选填 | `mp4` | 输出封装格式，仅支持 mp4。 |
| `generate_tail_frame` | boolean | 选填 | `false` | 为 true 时任务完成后额外生成尾帧 JPEG。 |
| `callback_url` | string | 选填 | - | 异步完成回调地址（需响应首次 challenge 握手校验）。 |


### 响应字段

| 字段 | 类型 | 必填 | 默认 / 可选值 | 说明 |
| --- | --- | --- | --- | --- |
| `task_id` | string | 返回 | - | 异步任务 ID，复用 GET /api/minimax/v2/query/video_generation/{taskId} 轮询。 |


### HappyWan 输入素材与规格限制

| 限制维度 | 上限 / 范围 | 补充说明 |
| --- | --- | --- |
| 生成时长与分辨率 | 2–45 整数秒；480p / 720p / 1080p | 不支持自动时长；有/无参考视频同价，实际扣费以提交前积分报价为准 |
| 图片（first_frame / last_frame / reference_image） | 首帧 ≤ 1、尾帧 ≤ 1、参考图 ≤ 50 | 单边 240–8000px，长宽比 ≤ 8:1，单文件 ≤ 30 MiB；支持单独尾帧 |
| 参考视频（reference_video） | ≤ 10 段，单段 2–45s，总时长 ≤ 45s | 单边 240–4096px，长宽比 ≤ 8:1，帧率 24–60 FPS，单文件 ≤ 200 MiB |
| 参考音频（reference_audio） | ≤ 10 段，单段 2–45s，总时长 ≤ 45s | 单文件 ≤ 15 MiB；支持仅传入参考音频生成视频 |
| 总参考素材数量 | 图片 + 视频 + 音频 ≤ 70 | 首尾帧模式与多模态参考模式互斥，不能在同一请求中混用 |

### 请求示例

#### HappyWan 文生视频 (720p)

```bash
curl --request POST \
  --url "https://metaso.cn/api/minimax/v2/video_generation" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "model": "happywan",
  "content": [
    {
      "type": "text",
      "text": "晨光中的湖面，一叶扁舟缓缓驶过，水波荡漾，写实电影风格。"
    }
  ],
  "resolution": "720p",
  "duration": 5,
  "ratio": "16:9",
  "model_parameters": {
    "generate_audio": true,
    "seed": 42
  }
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/minimax/v2/video_generation",
    headers=HEADERS,
    json={
        "model": "happywan",
        "content": [
            {"type": "text", "text": "晨光中的湖面，一叶扁舟缓缓驶过，水波荡漾，写实电影风格。"}
        ],
        "resolution": "720p",
        "duration": 5,
        "ratio": "16:9",
        "model_parameters": {
            "generate_audio": True,
            "seed": 42,
        },
    },
    timeout=60,
)
resp.raise_for_status()
task_id = resp.json()["task_id"]
```

```javascript
const resp = await fetch(`${BASE_URL}/api/minimax/v2/video_generation`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    model: "happywan",
    content: [
      { type: "text", text: "晨光中的湖面，一叶扁舟缓缓驶过，水波荡漾，写实电影风格。" },
    ],
    resolution: "720p",
    duration: 5,
    ratio: "16:9",
    model_parameters: {
      generate_audio: true,
      seed: 42,
    },
  }),
});
const { task_id } = await resp.json();
```

#### HappyWan 首尾帧 / 单尾帧生视频

```bash
curl --request POST \
  --url "https://metaso.cn/api/minimax/v2/video_generation" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "model": "happywan",
  "content": [
    {
      "type": "text",
      "text": "花蕾在微风中缓慢绽放至盛开状态，柔和自然光线。"
    },
    {
      "type": "image_url",
      "image_url": { "url": "https://your-cdn.example.com/flower-bud.jpg" },
      "role": "first_frame"
    },
    {
      "type": "image_url",
      "image_url": { "url": "https://your-cdn.example.com/flower-bloom.jpg" },
      "role": "last_frame"
    }
  ],
  "resolution": "1080p",
  "duration": 6,
  "ratio": "16:9"
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/minimax/v2/video_generation",
    headers=HEADERS,
    json={
        "model": "happywan",
        "content": [
            {"type": "text", "text": "花蕾在微风中缓慢绽放至盛开状态，柔和自然光线。"},
            {"type": "image_url", "image_url": {"url": "https://your-cdn.example.com/flower-bud.jpg"}, "role": "first_frame"},
            {"type": "image_url", "image_url": {"url": "https://your-cdn.example.com/flower-bloom.jpg"}, "role": "last_frame"},
        ],
        "resolution": "1080p",
        "duration": 6,
        "ratio": "16:9",
    },
    timeout=60,
)
```

```javascript
const resp = await fetch(`${BASE_URL}/api/minimax/v2/video_generation`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    model: "happywan",
    content: [
      { type: "text", text: "花蕾在微风中缓慢绽放至盛开状态，柔和自然光线。" },
      { type: "image_url", image_url: { url: "https://your-cdn.example.com/flower-bud.jpg" }, role: "first_frame" },
      { type: "image_url", image_url: { url: "https://your-cdn.example.com/flower-bloom.jpg" }, role: "last_frame" },
    ],
    resolution: "1080p",
    duration: 6,
    ratio: "16:9",
  }),
});
```

#### HappyWan 多模态参考生视频 (最长 45s)

```bash
curl --request POST \
  --url "https://metaso.cn/api/minimax/v2/video_generation" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "model": "happywan",
  "content": [
    {
      "type": "text",
      "text": "参考图1的角色造型、视频1的镜头运镜和音频1的背景旋律，生成一段 30 秒的连续剧情短片。"
    },
    {
      "type": "image_url",
      "image_url": { "url": "https://your-cdn.example.com/character.jpg" },
      "role": "reference_image"
    },
    {
      "type": "video_url",
      "video_url": { "url": "https://your-cdn.example.com/camera-motion.mp4" },
      "role": "reference_video"
    },
    {
      "type": "audio_url",
      "audio_url": { "url": "https://your-cdn.example.com/bgm.mp3" },
      "role": "reference_audio"
    }
  ],
  "resolution": "720p",
  "duration": 30,
  "ratio": "adaptive"
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/minimax/v2/video_generation",
    headers=HEADERS,
    json={
        "model": "happywan",
        "content": [
            {"type": "text", "text": "参考图1的角色造型、视频1的镜头运镜和音频1的背景旋律，生成一段 30 秒的连续剧情短片。"},
            {"type": "image_url", "image_url": {"url": "https://your-cdn.example.com/character.jpg"}, "role": "reference_image"},
            {"type": "video_url", "video_url": {"url": "https://your-cdn.example.com/camera-motion.mp4"}, "role": "reference_video"},
            {"type": "audio_url", "audio_url": {"url": "https://your-cdn.example.com/bgm.mp3"}, "role": "reference_audio"},
        ],
        "resolution": "720p",
        "duration": 30,
        "ratio": "adaptive",
    },
    timeout=60,
)
```

```javascript
const resp = await fetch(`${BASE_URL}/api/minimax/v2/video_generation`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    model: "happywan",
    content: [
      { type: "text", text: "参考图1的角色造型、视频1的镜头运镜和音频1的背景旋律，生成一段 30 秒的连续剧情短片。" },
      { type: "image_url", image_url: { url: "https://your-cdn.example.com/character.jpg" }, role: "reference_image" },
      { type: "video_url", video_url: { url: "https://your-cdn.example.com/camera-motion.mp4" }, role: "reference_video" },
      { type: "audio_url", audio_url: { url: "https://your-cdn.example.com/bgm.mp3" }, role: "reference_audio" },
    ],
    resolution: "720p",
    duration: 30,
    ratio: "adaptive",
  }),
});
```

### 响应示例

#### 200 任务创建成功
```json
{
  "task_id": "2130563439135961088",
  "base_resp": {
    "status_code": 0,
    "status_msg": "success"
  }
}
```

---

## Seedance 2.0 / 2.5 视频生成

`POST https://metaso.cn/api/minimax/v2/video_generation`

Seedance 全系列模型直接复用秘塔统一的 POST /api/minimax/v2/video_generation 创建接口与 GET /api/minimax/v2/query/video_generation/{taskId} 查询接口，只需将请求体中的 model 替换为对应 Seedance 模型 ID。

> **Seedance 与 MiniMax-H3 的关键参数差异**：① 分辨率全部为小写（480p / 720p / 1080p / 4k）；② 不支持首尾帧与参考图混用（frame-reference）；③ 不支持 fast_mode、Context IR（自动关闭）和视频再生成；④ 有参考视频时按「参考视频计费时长 + 生成时长」合并计费（参考视频总时长不足 ⌈生成时长 × 2/3⌉ 秒时，按 ⌈生成时长 × 2/3⌉ 秒计费），图片和音频不额外收费；⑤ aigc_watermark 请省略或传 false。

### Body 参数

| 字段 | 类型 | 必填 | 默认 / 可选值 | 说明 |
| --- | --- | --- | --- | --- |
| `model` | string | 必填 | `seedance-2.0-mini \| seedance-2.0-fast \| seedance-2.0 \| seedance-2.5` | Seedance 模型 ID。 |
| `content` | object[] | 必填 | - | 多模态对象数组，至少包含 1 条非空 text 项，可组合首尾帧图片，或参考图/视频/音频（首尾帧不可与参考图混用）。 |
| `content[].type` | string | 必填 | `text \| image_url \| video_url \| audio_url` | 单个数组元素类型。 |
| `content[].text` | string | type=text 必填 | - | 视频提示词，多参考模式下可用「图片1 / 视频1 / 音频1」按同类顺序引用素材。 |
| `content[].image_url` | object | type=image_url 必填 | - | 图片媒体包装对象，结构为 { "url": "..." }。 |
| `content[].image_url.url` | string | type=image_url 必填 | - | 图片地址（公网 URL / Base64 Data URI / mm_file://<file_id>）。 |
| `content[].video_url` | object | type=video_url 必填 | - | 参考视频包装对象，结构为 { "url": "..." }。 |
| `content[].video_url.url` | string | type=video_url 必填 | - | 参考视频地址。 |
| `content[].audio_url` | object | type=audio_url 必填 | - | 参考音频包装对象，结构为 { "url": "..." }。 |
| `content[].audio_url.url` | string | type=audio_url 必填 | - | 参考音频地址（seedance-2.5 支持纯音频参考）。 |
| `content[].role` | string | 媒体项必填 | `first_frame \| last_frame \| reference_image \| reference_video \| reference_audio` | 素材角色。注意 Seedance 不允许同时传入 first_frame/last_frame 与 reference_image。 |
| `resolution` | string | 必填 | `480p \| 720p \| 1080p \| 4k` | 输出分辨率，全部小写（4k 仅 seedance-2.0 支持，1080p 仅 seedance-2.0 / 2.5 支持）。 |
| `duration` | integer | 必填 | `4–15（2.5 为 4–30）` | 整数秒数。 |
| `ratio` | string | 必填 | `adaptive \| 21:9 \| 16:9 \| 4:3 \| 1:1 \| 3:4 \| 9:16` | 画面比例；纯文生视频请传明确比例（如 16:9），图生/参考生视频推荐 adaptive。 |
| `generate_tail_frame` | boolean | 选填 | `false` | 为 true 时任务完成后额外生成尾帧 JPEG。 |
| `callback_url` | string | 选填 | - | 异步完成回调地址（需响应首次 challenge 握手校验）。 |


### 响应字段

| 字段 | 类型 | 必填 | 默认 / 可选值 | 说明 |
| --- | --- | --- | --- | --- |
| `task_id` | string | 返回 | - | 异步任务 ID，复用 GET /api/minimax/v2/query/video_generation/{taskId} 轮询。 |


### Seedance 4 款模型参数对照

| model | 分辨率 | 时长（整数秒） | 素材上限 | 特点 |
| --- | --- | --- | --- | --- |
| seedance-2.0-mini | 480p, 720p | 4–15 | 图 ≤ 9、视频 ≤ 3(≤15s)、音频 ≤ 3(≤15s) | 高性价比轻量版 |
| seedance-2.0-fast | 480p, 720p | 4–15 | 图 ≤ 9、视频 ≤ 3(≤15s)、音频 ≤ 3(≤15s) | 更快出片速度 |
| seedance-2.0 | 480p, 720p, 1080p, 4k | 4–15 | 图 ≤ 9、视频 ≤ 3(≤15s)、音频 ≤ 3(≤15s) | 支持 4k（H.265/HEVC） |
| seedance-2.5 | 480p, 720p, 1080p | 4–30 | 图 ≤ 30、视频 ≤ 10(≤30s)、音频 ≤ 10(≤30s) | 支持 30 秒长视频与纯音频参考 |

### 请求示例

#### Seedance 2.0 Mini 文生 (480p)

```bash
curl --request POST \
  --url "https://metaso.cn/api/minimax/v2/video_generation" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "model": "seedance-2.0-mini",
  "content": [
    {
      "type": "text",
      "text": "一只黄色纸船在平静的蓝色水面上缓缓漂浮，固定镜头，自然日光，无人物，无文字。"
    }
  ],
  "resolution": "480p",
  "duration": 5,
  "ratio": "16:9"
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/minimax/v2/video_generation",
    headers=HEADERS,
    json={
        "model": "seedance-2.0-mini",
        "content": [
            {"type": "text", "text": "一只黄色纸船在平静的蓝色水面上缓缓漂浮，固定镜头，自然日光，无人物，无文字。"}
        ],
        "resolution": "480p",
        "duration": 5,
        "ratio": "16:9",
    },
    timeout=60,
)
```

```javascript
const resp = await fetch(`${BASE_URL}/api/minimax/v2/video_generation`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    model: "seedance-2.0-mini",
    content: [
      { type: "text", text: "一只黄色纸船在平静的蓝色水面上缓缓漂浮，固定镜头，自然日光，无人物，无文字。" },
    ],
    resolution: "480p",
    duration: 5,
    ratio: "16:9",
  }),
});
```

#### Seedance 2.0 首尾帧图生 (i2va)

```bash
curl --request POST \
  --url "https://metaso.cn/api/minimax/v2/video_generation" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "model": "seedance-2.0",
  "content": [
    { "type": "text", "text": "纸船从平静湖面平稳驶向夕阳逆光水面，水波微澜。" },
    { "type": "image_url", "image_url": { "url": "https://your-cdn.example.com/first-frame.jpg" }, "role": "first_frame" },
    { "type": "image_url", "image_url": { "url": "https://your-cdn.example.com/last-frame.jpg" }, "role": "last_frame" }
  ],
  "resolution": "720p",
  "duration": 5,
  "ratio": "adaptive"
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/minimax/v2/video_generation",
    headers=HEADERS,
    json={
        "model": "seedance-2.0",
        "content": [
            {"type": "text", "text": "纸船从平静湖面平稳驶向夕阳逆光水面，水波微澜。"},
            {"type": "image_url", "image_url": {"url": "https://your-cdn.example.com/first-frame.jpg"}, "role": "first_frame"},
            {"type": "image_url", "image_url": {"url": "https://your-cdn.example.com/last-frame.jpg"}, "role": "last_frame"},
        ],
        "resolution": "720p",
        "duration": 5,
        "ratio": "adaptive",
    },
    timeout=60,
)
```

```javascript
const resp = await fetch(`${BASE_URL}/api/minimax/v2/video_generation`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    model: "seedance-2.0",
    content: [
      { type: "text", text: "纸船从平静湖面平稳驶向夕阳逆光水面，水波微澜。" },
      { type: "image_url", image_url: { url: "https://your-cdn.example.com/first-frame.jpg" }, role: "first_frame" },
      { type: "image_url", image_url: { url: "https://your-cdn.example.com/last-frame.jpg" }, role: "last_frame" },
    ],
    resolution: "720p",
    duration: 5,
    ratio: "adaptive",
  }),
});
```

#### Seedance 2.0 4K 标准版

```bash
curl --request POST \
  --url "https://metaso.cn/api/minimax/v2/video_generation" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "model": "seedance-2.0",
  "content": [
    {
      "type": "text",
      "text": "清晨阿尔卑斯雪山延时航拍，金色阳光缓慢铺满山脊与云海，4K 电影级清晰质感。"
    }
  ],
  "resolution": "4k",
  "duration": 5,
  "ratio": "16:9"
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/minimax/v2/video_generation",
    headers=HEADERS,
    json={
        "model": "seedance-2.0",
        "content": [
            {"type": "text", "text": "清晨阿尔卑斯雪山延时航拍，金色阳光缓慢铺满山脊与云海，4K 电影级清晰质感。"}
        ],
        "resolution": "4k",
        "duration": 5,
        "ratio": "16:9",
    },
    timeout=60,
)
```

```javascript
const resp = await fetch(`${BASE_URL}/api/minimax/v2/video_generation`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    model: "seedance-2.0",
    content: [
      { type: "text", text: "清晨阿尔卑斯雪山延时航拍，金色阳光缓慢铺满山脊与云海，4K 电影级清晰质感。" },
    ],
    resolution: "4k",
    duration: 5,
    ratio: "16:9",
  }),
});
```

#### Seedance 2.5 30s 多模态参考

```bash
curl --request POST \
  --url "https://metaso.cn/api/minimax/v2/video_generation" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "model": "seedance-2.5",
  "content": [
    {
      "type": "text",
      "text": "参考图片1中的纸船外观、视频1中的水面运动和音频1的氛围配乐，生成纸船在暮色中航行的长镜头。"
    },
    {
      "type": "image_url",
      "image_url": { "url": "https://your-cdn.example.com/boat.jpg" },
      "role": "reference_image"
    },
    {
      "type": "video_url",
      "video_url": { "url": "https://your-cdn.example.com/water-motion.mp4" },
      "role": "reference_video"
    },
    {
      "type": "audio_url",
      "audio_url": { "url": "https://your-cdn.example.com/ambient.mp3" },
      "role": "reference_audio"
    }
  ],
  "resolution": "1080p",
  "duration": 20,
  "ratio": "adaptive"
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/minimax/v2/video_generation",
    headers=HEADERS,
    json={
        "model": "seedance-2.5",
        "content": [
            {"type": "text", "text": "参考图片1中的纸船外观、视频1中的水面运动和音频1的氛围配乐，生成纸船在暮色中航行的长镜头。"},
            {"type": "image_url", "image_url": {"url": "https://your-cdn.example.com/boat.jpg"}, "role": "reference_image"},
            {"type": "video_url", "video_url": {"url": "https://your-cdn.example.com/water-motion.mp4"}, "role": "reference_video"},
            {"type": "audio_url", "audio_url": {"url": "https://your-cdn.example.com/ambient.mp3"}, "role": "reference_audio"},
        ],
        "resolution": "1080p",
        "duration": 20,
        "ratio": "adaptive",
    },
    timeout=60,
)
```

```javascript
const resp = await fetch(`${BASE_URL}/api/minimax/v2/video_generation`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    model: "seedance-2.5",
    content: [
      { type: "text", text: "参考图片1中的纸船外观、视频1中的水面运动和音频1的氛围配乐，生成纸船在暮色中航行的长镜头。" },
      { type: "image_url", image_url: { url: "https://your-cdn.example.com/boat.jpg" }, role: "reference_image" },
      { type: "video_url", video_url: { url: "https://your-cdn.example.com/water-motion.mp4" }, role: "reference_video" },
      { type: "audio_url", audio_url: { url: "https://your-cdn.example.com/ambient.mp3" }, role: "reference_audio" },
    ],
    resolution: "1080p",
    duration: 20,
    ratio: "adaptive",
  }),
});
```

### 响应示例

#### 200 创建响应
```json
{
  "task_id": "424010985738629"
}
```

#### 200 查询成功示例
```json
{
  "task": {
    "id": "424010985738629",
    "model": "seedance-2.5",
    "status": "succeeded",
    "created_at": 1785125529,
    "updated_at": 1785125620,
    "content": {
      "url": "https://metaso.cn/api/minimax/v2/video_generation/424010985738629/content?expires=...&signature=..."
    },
    "resolution": "1080p",
    "duration": 20,
    "ratio": "adaptive",
    "task_type": "generation",
    "modality": "video"
  }
}
```

#### 400 混用首尾帧与参考图
```json
{
  "type": "error",
  "error": {
    "type": "bad_request_error",
    "message": "seedance does not support mixing first_frame/last_frame with reference_image (2013)",
    "http_code": "400"
  },
  "request_id": "021785229015510a2c883cf675b9804d"
}
```

---

## Ark / 通用 / OpenAI 兼容协议

如果你已有基于火山方舟（Ark）、通用视频接口或 OpenAI Sora（New API / Sub2API）的代码，无需重写业务逻辑，只需将 Base URL 指向秘塔并替换 API Key 即可平滑迁移。以下明确列出三种协议在数组与媒体对象结构上的区别。

### Body 参数

| 字段 | 类型 | 必填 | 默认 / 可选值 | 说明 |
| --- | --- | --- | --- | --- |
| `content` | object[] | Ark 协议必填 | - | Ark (/api/v3/contents/generations/tasks) 的多模态对象数组（最多 71 项，须含且仅含 1 条非空 text）。 |
| `content[].type` | string | Ark 协议必填 | `text \| image_url \| video_url \| audio_url` | Ark 数组元素类型。 |
| `content[].text` | string | Ark type=text 必填 | - | Ark 文本提示词。 |
| `content[].image_url` | object | Ark type=image_url 必填 | - | Ark 图片包装对象，结构为 { "url": "..." }。 |
| `content[].image_url.url` | string | Ark type=image_url 必填 | - | 图片地址；单张图片时可省略 role（默认 first_frame），多张图须显式指定 role。 |
| `content[].video_url` | object | Ark type=video_url 必填 | - | Ark 参考视频包装对象，结构为 { "url": "..." }。 |
| `content[].video_url.url` | string | Ark type=video_url 必填 | - | 参考视频地址（role 固定为 reference_video）。 |
| `content[].audio_url` | object | Ark type=audio_url 必填 | - | Ark 参考音频包装对象，结构为 { "url": "..." }。 |
| `content[].audio_url.url` | string | Ark type=audio_url 必填 | - | 参考音频地址（role 固定为 reference_audio）。 |
| `content[].role` | string | Ark 多素材必填 | `first_frame \| last_frame \| reference_image \| reference_video \| reference_audio` | Ark 素材角色。 |
| `images` | string[] | 通用协议选填 | - | 通用协议 (/api/v1/video/generations) 参考图 URL 字符串数组（如 ["https://.../1.png"]），不是对象数组；与单图字段 image 二选一。 |
| `video_urls` | string[] | 通用协议选填 | - | 通用协议参考视频 URL 字符串数组（如 ["https://.../ref.mp4"]）。 |
| `audio_urls` | string[] | 通用协议选填 | - | 通用协议参考音频 URL 字符串数组（如 ["https://.../ref.mp3"]）。 |
| `input_reference` | object | OpenAI 协议选填 | - | OpenAI (/api/openai/v1/videos) JSON 模式下的首帧参考图对象；multipart/form-data 模式可直接上传文件字段 input_reference。 |
| `input_reference.image_url` | string | 传 input_reference 时必填 | - | OpenAI 兼容接口的参考图地址（公网 URL 或 Base64 Data URI）。 |


### 多协议兼容端点一览（均使用 Authorization: Bearer <H3_API_KEY>）

| 协议类型 | 创建接口 | 查询 / 下载接口 | 支持模型与核心差异 |
| --- | --- | --- | --- |
| 火山方舟 Ark 兼容 | POST /api/v3/contents/generations/tasks | GET /api/v3/contents/generations/tasks/{id} | 支持 MiniMax-H3、happywan 与全部 seedance-*；创建返回 { "id" }，成功后返回 content.video_url；happywan / Seedance 额外支持 seed / generate_audio / output_format |
| 通用视频协议 | POST /api/v1/video/generations | GET /api/v1/video/generations/{id} 与 /{id}/content | 支持 MiniMax-H3、happywan 与全部 seedance-*；平铺 JSON（model, prompt, duration/seconds, resolution/size, ratio/aspect_ratio, image, images[], video_urls[], audio_urls[]）；成功后返回 metadata.url |
| OpenAI Videos 兼容 | POST /api/openai/v1/videos | GET /api/openai/v1/videos/{videoId} 与 /{videoId}/content、DELETE /{videoId} | 支持 MiniMax-H3、happywan（480x832 / 832x480 / 720x1280 / 1280x720 / 1080x1920 / 1920x1080，最多 50 张 input_reference）与 seedance-*；支持 JSON 与 multipart/form-data，兼容 New API Sora 渠道；配套 /api/openai/v1/files 与 /api/openai/v1/models |

### 注意事项

- 通过不同协议创建的任务须使用同一协议对应的查询端点轮询（各协议有独立的 task idempotency 前缀隔离）。
- 三种兼容协议均不支持 callback_url；如需服务端异步推送，请使用 /api/minimax/v2/video_generation。
- New API 完整图文教程见 /minimax-h3/new-api-guide；Sub2API 接入教程见 /minimax-h3/sub2api-guide。

### 请求示例

#### Ark 文生 / 图生

```bash
curl --request POST \
  --url "https://metaso.cn/api/v3/contents/generations/tasks" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "model": "seedance-2.0",
  "content": [
    { "type": "text", "text": "清晨薄雾中的山谷铁路，一列蒸汽火车缓缓驶过。" },
    { "type": "image_url", "image_url": { "url": "https://your-cdn.example.com/first-frame.jpg" }, "role": "first_frame" }
  ],
  "resolution": "720p",
  "duration": 5,
  "ratio": "adaptive",
  "generate_audio": true
}'
```

```python
create_resp = requests.post(
    f"{BASE_URL}/api/v3/contents/generations/tasks",
    headers=HEADERS,
    json={
        "model": "seedance-2.0",
        "content": [
            {"type": "text", "text": "清晨薄雾中的山谷铁路，一列蒸汽火车缓缓驶过。"},
            {"type": "image_url", "image_url": {"url": "https://your-cdn.example.com/first-frame.jpg"}, "role": "first_frame"},
        ],
        "resolution": "720p",
        "duration": 5,
        "ratio": "adaptive",
        "generate_audio": True,
    },
    timeout=60,
)
task_id = create_resp.json()["id"]
status_resp = requests.get(f"{BASE_URL}/api/v3/contents/generations/tasks/{task_id}", headers={"Authorization": f"Bearer {API_KEY}"})
```

```javascript
const created = await fetch(`${BASE_URL}/api/v3/contents/generations/tasks`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    model: "seedance-2.0",
    content: [
      { type: "text", text: "清晨薄雾中的山谷铁路，一列蒸汽火车缓缓驶过。" },
      { type: "image_url", image_url: { url: "https://your-cdn.example.com/first-frame.jpg" }, role: "first_frame" },
    ],
    resolution: "720p",
    duration: 5,
    ratio: "adaptive",
    generate_audio: true,
  }),
}).then((r) => r.json());
// 轮询 GET /api/v3/contents/generations/tasks/${created.id}
```

#### Ark 多模态参考

```bash
curl --request POST \
  --url "https://metaso.cn/api/v3/contents/generations/tasks" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "model": "seedance-2.5",
  "content": [
    { "type": "text", "text": "参考图片1的主体外观与视频1的运镜轨迹，生成森林晨雾镜头。" },
    { "type": "image_url", "image_url": { "url": "https://your-cdn.example.com/subject.png" }, "role": "reference_image" },
    { "type": "video_url", "video_url": { "url": "https://your-cdn.example.com/camera-ref.mp4" }, "role": "reference_video" }
  ],
  "resolution": "1080p",
  "duration": 10,
  "ratio": "adaptive"
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/v3/contents/generations/tasks",
    headers=HEADERS,
    json={
        "model": "seedance-2.5",
        "content": [
            {"type": "text", "text": "参考图片1的主体外观与视频1的运镜轨迹，生成森林晨雾镜头。"},
            {"type": "image_url", "image_url": {"url": "https://your-cdn.example.com/subject.png"}, "role": "reference_image"},
            {"type": "video_url", "video_url": {"url": "https://your-cdn.example.com/camera-ref.mp4"}, "role": "reference_video"},
        ],
        "resolution": "1080p",
        "duration": 10,
        "ratio": "adaptive",
    },
    timeout=60,
)
```

```javascript
const resp = await fetch(`${BASE_URL}/api/v3/contents/generations/tasks`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    model: "seedance-2.5",
    content: [
      { type: "text", text: "参考图片1的主体外观与视频1的运镜轨迹，生成森林晨雾镜头。" },
      { type: "image_url", image_url: { url: "https://your-cdn.example.com/subject.png" }, role: "reference_image" },
      { type: "video_url", video_url: { url: "https://your-cdn.example.com/camera-ref.mp4" }, role: "reference_video" },
    ],
    resolution: "1080p",
    duration: 10,
    ratio: "adaptive",
  }),
});
```

#### 通用协议多参考

```bash
curl --request POST \
  --url "https://metaso.cn/api/v1/video/generations" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "model": "MiniMax-H3",
  "prompt": "图片1中的角色在雨夜赛博朋克街头转身，动作参考视频1，音色参考音频1。",
  "duration": 5,
  "resolution": "768P",
  "aspect_ratio": "adaptive",
  "images": ["https://your-cdn.example.com/character.png"],
  "video_urls": ["https://your-cdn.example.com/motion-ref.mp4"],
  "audio_urls": ["https://your-cdn.example.com/voice-ref.mp3"]
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/v1/video/generations",
    headers=HEADERS,
    json={
        "model": "MiniMax-H3",
        "prompt": "图片1中的角色在雨夜赛博朋克街头转身，动作参考视频1，音色参考音频1。",
        "duration": 5,
        "resolution": "768P",
        "aspect_ratio": "adaptive",
        "images": ["https://your-cdn.example.com/character.png"],
        "video_urls": ["https://your-cdn.example.com/motion-ref.mp4"],
        "audio_urls": ["https://your-cdn.example.com/voice-ref.mp3"],
    },
    timeout=60,
)
```

```javascript
const resp = await fetch(`${BASE_URL}/api/v1/video/generations`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    model: "MiniMax-H3",
    prompt: "图片1中的角色在雨夜赛博朋克街头转身，动作参考视频1，音色参考音频1。",
    duration: 5,
    resolution: "768P",
    aspect_ratio: "adaptive",
    images: ["https://your-cdn.example.com/character.png"],
    video_urls: ["https://your-cdn.example.com/motion-ref.mp4"],
    audio_urls: ["https://your-cdn.example.com/voice-ref.mp3"],
  }),
});
```

#### OpenAI 兼容 (/api/openai/v1/videos)

```bash
curl --request POST \
  --url "https://metaso.cn/api/openai/v1/videos" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "model": "MiniMax-H3",
  "prompt": "一艘木质帆船驶入晨光微露的港湾，海鸥盘旋，电影感胶片色调。",
  "seconds": "5",
  "size": "1280x720",
  "input_reference": {
    "image_url": "https://your-cdn.example.com/harbor-first-frame.jpg"
  }
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/openai/v1/videos",
    headers=HEADERS,
    json={
        "model": "MiniMax-H3",
        "prompt": "一艘木质帆船驶入晨光微露的港湾，海鸥盘旋，电影感胶片色调。",
        "seconds": "5",
        "size": "1280x720",
        "input_reference": {
            "image_url": "https://your-cdn.example.com/harbor-first-frame.jpg",
        },
    },
    timeout=60,
)
video_id = resp.json()["id"]
# 轮询 GET /api/openai/v1/videos/{video_id}，完成后 GET /api/openai/v1/videos/{video_id}/content
```

```javascript
const created = await fetch(`${BASE_URL}/api/openai/v1/videos`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    model: "MiniMax-H3",
    prompt: "一艘木质帆船驶入晨光微露的港湾，海鸥盘旋，电影感胶片色调。",
    seconds: "5",
    size: "1280x720",
    input_reference: {
      image_url: "https://your-cdn.example.com/harbor-first-frame.jpg",
    },
  }),
}).then((r) => r.json());
// 轮询 GET /api/openai/v1/videos/${created.id}
```

### 响应示例

#### Ark 创建 / 完成响应
```json
// 创建响应
{ "id": "424010985738629" }

// 查询成功响应
{
  "id": "424010985738629",
  "model": "seedance-2.0",
  "status": "succeeded",
  "duration": 5,
  "resolution": "720p",
  "ratio": "16:9",
  "content": {
    "video_url": "https://metaso.cn/api/minimax/v2/video_generation/424010985738629/content?expires=...&signature=..."
  },
  "error": null
}
```

#### 通用协议响应
```json
{
  "id": "424010985738629",
  "task_id": "424010985738629",
  "object": "video.generation",
  "model": "MiniMax-H3",
  "status": "succeeded",
  "created_at": 1785125529,
  "updated_at": 1785125946,
  "duration": 5,
  "resolution": "768P",
  "ratio": "adaptive",
  "metadata": {
    "url": "https://metaso.cn/api/minimax/v2/video_generation/424010985738629/content?expires=...&signature=..."
  },
  "error": null
}
```

#### OpenAI 协议响应
```json
{
  "id": "424010985738629",
  "object": "video",
  "model": "MiniMax-H3",
  "status": "completed",
  "progress": 100,
  "created_at": 1785125529,
  "completed_at": 1785125946,
  "error": null,
  "expires_at": null,
  "prompt": "一艘木质帆船驶入晨光微露的港湾，海鸥盘旋，电影感胶片色调。",
  "remixed_from_video_id": null,
  "seconds": "5",
  "size": "1280x720"
}
```

================================================================================

# 图片生成（H3-Image）

## 创建图片生成 / 多图参考编辑任务

`POST https://metaso.cn/api/minimax/v2/image_generation`

使用同一 H3 API Key 提交文生图、单图编辑或多图参考编辑任务（最多 3 张参考图），支持 1K / 2K / 4K 与自定义像素宽高，输出 JPEG / PNG / WebP。生成的图片 file_id 也可直接以 mm_file://<file_id> 投入视频生成。

### Body 参数

| 字段 | 类型 | 必填 | 默认 / 可选值 | 说明 |
| --- | --- | --- | --- | --- |
| `model` | string | 选填 | `MiniMax-H3-Image` | 默认 MiniMax-H3-Image；如传入必须为此值。 |
| `prompt` | string | 必填 | `1–2000 字符` | 文生图描述；多图参考编辑时按 images 数组顺序使用 <Picture 1>、<Picture 2>、<Picture 3> 引用对应图片。 |
| `size` | string | 选填 | `2560x1440` | 宽x高正整数格式（如 5472x3072）。总像素 655,360–20,000,000，宽高比 1:3–3:1（含边界）。 |
| `output_format` | string | 选填 | `jpeg \| jpg \| png \| webp` | 输出图片格式，默认 jpeg；传入 jpg 响应统一返回 jpeg。 |
| `output_compression` | integer | 选填 | `95（范围 0–100）` | 仅对 jpeg / jpg / webp 生效，数值越高细节越完整；png 时忽略。 |
| `images` | object[] | 选填 | `最多 3 项` | 参考图对象数组，每项为单层对象 { "image_url": "..." }（注意：不是视频接口的 { "type": "image_url", "image_url": { "url": "..." } } 结构）。 |
| `images[].image_url` | string | 传 images 时必填 | - | 单张参考图地址，支持公网 HTTP(S) URL、Base64 Data URI 或 mm_file://<file_id>。单张 ≤ 30 MiB，宽高 256–5760 px，宽高比 0.4–2.5。 |
| `enhance_prompt` | boolean | 选填 | `true` | 是否启用提示词增强，默认 true；传 false 使用原始提示词。 |


### 响应字段

| 字段 | 类型 | 必填 | 默认 / 可选值 | 说明 |
| --- | --- | --- | --- | --- |
| `task_id` | string | 返回 | - | 异步生图任务 ID，传入 GET /api/minimax/v2/query/image_generation/{taskId} 轮询。 |
| `output_format` | string | 返回 | `jpeg \| png \| webp` | 归一化后的输出图片格式（传入 jpg 时返回 jpeg）。 |


### 注意事项

- 可选请求头 Idempotency-Key 要求 UUID 格式；相同 UUID 重试必须保持参数完全一致，否则返回 HTTP 409。
- 网页与 API 共用账号的免费试用额度与生图并发名额（默认 UID 并发 4）；额度耗尽返回 402（image_trial_exhausted），并发满返回 429（image_concurrency_limit）。

### 请求示例

#### 文生图（4K 16:9）

```bash
curl --request POST \
  --url "https://metaso.cn/api/minimax/v2/image_generation" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "model": "MiniMax-H3-Image",
  "prompt": "一只黄色纸船漂浮在湖面上，日落暖光，水彩插画。",
  "size": "5472x3072",
  "output_format": "jpeg",
  "output_compression": 95
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/minimax/v2/image_generation",
    headers=HEADERS,
    json={
        "model": "MiniMax-H3-Image",
        "prompt": "一只黄色纸船漂浮在湖面上，日落暖光，水彩插画。",
        "size": "5472x3072",
        "output_format": "jpeg",
        "output_compression": 95,
    },
    timeout=60,
)
image_task_id = resp.json()["task_id"]
```

```javascript
const resp = await fetch(`${BASE_URL}/api/minimax/v2/image_generation`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    model: "MiniMax-H3-Image",
    prompt: "一只黄色纸船漂浮在湖面上，日落暖光，水彩插画。",
    size: "5472x3072",
    output_format: "jpeg",
    output_compression: 95,
  }),
});
const { task_id } = await resp.json();
```

#### 多图参考编辑

```bash
curl --request POST \
  --url "https://metaso.cn/api/minimax/v2/image_generation" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "model": "MiniMax-H3-Image",
  "prompt": "保留 <Picture 1> 中纸船的形状，参考 <Picture 2> 的日落色调，把纸船放在湖面上。",
  "size": "2560x1440",
  "output_format": "webp",
  "output_compression": 95,
  "images": [
    { "image_url": "https://example.com/reference-1.png" },
    { "image_url": "mm_file://424010985738630" }
  ]
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/minimax/v2/image_generation",
    headers=HEADERS,
    json={
        "model": "MiniMax-H3-Image",
        "prompt": "保留 <Picture 1> 中纸船的形状，参考 <Picture 2> 的日落色调，把纸船放在湖面上。",
        "size": "2560x1440",
        "output_format": "webp",
        "output_compression": 95,
        "images": [
            {"image_url": "https://example.com/reference-1.png"},
            {"image_url": "mm_file://424010985738630"},
        ],
    },
    timeout=60,
)
```

```javascript
const resp = await fetch(`${BASE_URL}/api/minimax/v2/image_generation`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    model: "MiniMax-H3-Image",
    prompt: "保留 <Picture 1> 中纸船的形状，参考 <Picture 2> 的日落色调，把纸船放在湖面上。",
    size: "2560x1440",
    output_format: "webp",
    output_compression: 95,
    images: [
      { image_url: "https://example.com/reference-1.png" },
      { image_url: "mm_file://424010985738630" },
    ],
  }),
});
```

#### Base64 本地参考图

```bash
DATA_URI="data:image/png;base64,$(base64 -w 0 ./product.png)"
curl --request POST \
  --url "https://metaso.cn/api/minimax/v2/image_generation" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data "{
  \"model\": \"MiniMax-H3-Image\",
  \"prompt\": \"将 <Picture 1> 中的产品放在极简大理石台面上，柔光棚拍。\",
  \"size\": \"2048x2048\",
  \"images\": [{ \"image_url\": \"$DATA_URI\" }]
}"
```

```python
import base64

with open("product.png", "rb") as f:
    data_uri = "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")

resp = requests.post(
    f"{BASE_URL}/api/minimax/v2/image_generation",
    headers=HEADERS,
    json={
        "model": "MiniMax-H3-Image",
        "prompt": "将 <Picture 1> 中的产品放在极简大理石台面上，柔光棚拍。",
        "size": "2048x2048",
        "images": [{"image_url": data_uri}],
    },
    timeout=60,
)
```

```javascript
import fs from "node:fs";

const dataUri = `data:image/png;base64,${fs.readFileSync("product.png").toString("base64")}`;
const resp = await fetch(`${BASE_URL}/api/minimax/v2/image_generation`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    model: "MiniMax-H3-Image",
    prompt: "将 <Picture 1> 中的产品放在极简大理石台面上，柔光棚拍。",
    size: "2048x2048",
    images: [{ image_url: dataUri }],
  }),
});
```

#### PNG 无损 + 关闭增强

```bash
curl --request POST \
  --url "https://metaso.cn/api/minimax/v2/image_generation" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --header "Idempotency-Key: 550e8400-e29b-41d4-a716-446655440012" \
  --data '{
  "model": "MiniMax-H3-Image",
  "prompt": "Minimalist isometric tech icon of a glowing prism on pure dark slate background, clean vector lighting.",
  "size": "1440x2560",
  "output_format": "png",
  "enhance_prompt": false
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/minimax/v2/image_generation",
    headers={**HEADERS, "Idempotency-Key": str(uuid.uuid4())},
    json={
        "model": "MiniMax-H3-Image",
        "prompt": "Minimalist isometric tech icon of a glowing prism on pure dark slate background, clean vector lighting.",
        "size": "1440x2560",
        "output_format": "png",
        "enhance_prompt": False,
    },
    timeout=60,
)
```

```javascript
const resp = await fetch(`${BASE_URL}/api/minimax/v2/image_generation`, {
  method: "POST",
  headers: { ...HEADERS, "Idempotency-Key": crypto.randomUUID() },
  body: JSON.stringify({
    model: "MiniMax-H3-Image",
    prompt: "Minimalist isometric tech icon of a glowing prism on pure dark slate background, clean vector lighting.",
    size: "1440x2560",
    output_format: "png",
    enhance_prompt: false,
  }),
});
```

### 响应示例

#### 200 创建响应
```json
{
  "task_id": "424010985738629",
  "output_format": "jpeg"
}
```

#### 400 参数错误
```json
{
  "type": "error",
  "error": {
    "type": "bad_request_error",
    "message": "请输入 1 至 2000 个字符的提示词",
    "http_code": "400"
  },
  "request_id": "021785229015510a2c883cf675b9804d"
}
```

#### 402 试用额度耗尽
```json
{
  "type": "error",
  "error": {
    "type": "insufficient_balance_error",
    "code": "image_trial_exhausted",
    "message": "图片生成免费试用次数已用完，请联系商务顾问开通免费生图权限",
    "http_code": "402"
  },
  "request_id": "021785229015510a2c883cf675b9804d"
}
```

#### 409 幂等冲突
```json
{
  "type": "error",
  "error": {
    "type": "conflict_error",
    "message": "同一请求编号对应的生图参数已变更",
    "http_code": "409"
  },
  "request_id": "021785229015510a2c883cf675b9804d"
}
```

#### 429 并发上限
```json
{
  "type": "error",
  "error": {
    "type": "rate_limit_error",
    "code": "image_concurrency_limit",
    "message": "该账号的生图任务已达到并发上限，请等待已有任务完成后再试",
    "http_code": "429"
  },
  "request_id": "021785229015510a2c883cf675b9804d"
}
```

---

## 查询生图任务与下载结果

`GET https://metaso.cn/api/minimax/v2/query/image_generation/{taskId}`

轮询图片生成任务状态。当 task.status 变为 succeeded 时，响应返回带签名的图片下载链接 task.content.url、建议文件名 task.content.filename、以及可直接用于图生视频的 task.content.file_id。

### Path 参数

| 字段 | 类型 | 必填 | 默认 / 可选值 | 说明 |
| --- | --- | --- | --- | --- |
| `taskId` | string | 必填 | - | 生图创建接口返回的 task_id。 |


### 响应字段

| 字段 | 类型 | 必填 | 默认 / 可选值 | 说明 |
| --- | --- | --- | --- | --- |
| `task` | object | 返回 | - | 生图任务详情对象。 |
| `task.status` | string | 返回 | `queued \| running \| succeeded \| failed` | queued/running 继续轮询；failed 时查看 task.error_message。 |
| `task.content` | object | 成功返回 | - | 生图成功后的产物对象。 |
| `task.content.file_id` | string | 成功返回 | - | 文件 ID，可拼成 mm_file://<file_id> 直接作为视频生成首帧/参考图。 |
| `task.content.url` | string | 成功返回 | - | 带时效签名的原图下载链接，过期后重新查询即可刷新。 |
| `task.content.filename` | string | 成功返回 | - | 推荐保存文件名（如 MiniMax-H3-424010985738629.jpeg）。 |
| `task.enhanced_prompt` | string | 可选返回 | - | 启用提示词增强时返回实际扩写后的英文提示词。 |
| `task.seed` | integer | 成功返回 | - | 本次生图随机种子。 |
| `task.error_message` | string | 失败返回 | - | 生图失败时的详细错误说明。 |


### 请求示例

#### 查询与下载图片

```bash
# 1. 查询生图状态
curl --request GET \
  --url "https://metaso.cn/api/minimax/v2/query/image_generation/424010985738629" \
  --header "Authorization: Bearer $METASO_API_KEY"

# 2. 成功后下载图片
curl --fail --location '<task.content.url>' --output '<task.content.filename>'
```

```python
resp = requests.get(
    f"{BASE_URL}/api/minimax/v2/query/image_generation/424010985738629",
    headers={"Authorization": f"Bearer {API_KEY}"},
    timeout=30,
)
task = resp.json()["task"]
if task["status"] == "succeeded":
    img_bytes = requests.get(task["content"]["url"], timeout=60).content
    with open(task["content"]["filename"], "wb") as f:
        f.write(img_bytes)
```

```javascript
const { task } = await fetch(
  `${BASE_URL}/api/minimax/v2/query/image_generation/424010985738629`,
  { headers: { Authorization: `Bearer ${API_KEY}` } }
).then((r) => r.json());
if (task.status === "succeeded") {
  const buf = Buffer.from(await (await fetch(task.content.url)).arrayBuffer());
  fs.writeFileSync(task.content.filename, buf);
}
```

### 响应示例

#### 200 生图成功
```json
{
  "task": {
    "id": "424010985738629",
    "model": "MiniMax-H3-Image",
    "status": "succeeded",
    "size": "5472x3072",
    "output_format": "jpeg",
    "output_compression": 95,
    "content": {
      "file_id": "424010985738630",
      "filename": "MiniMax-H3-424010985738629.jpeg",
      "url": "https://metaso.cn/api/minimax/v1/files/424010985738630/content?expires=1785212346&signature=..."
    },
    "enhanced_prompt": "A yellow paper boat floats on a lake at sunset, watercolor illustration.",
    "seed": 123456
  }
}
```

#### 200 处理中 (running)
```json
{
  "task": {
    "id": "424010985738629",
    "model": "MiniMax-H3-Image",
    "status": "running",
    "size": "5472x3072",
    "output_format": "jpeg",
    "output_compression": 95
  }
}
```

#### 200 生图失败 (failed)
```json
{
  "task": {
    "id": "424010985738629",
    "model": "MiniMax-H3-Image",
    "status": "failed",
    "size": "5472x3072",
    "output_format": "jpeg",
    "output_compression": 95,
    "error_message": "图片生成触发内容安全审核"
  }
}
```

#### 404 任务不存在
```json
{
  "type": "error",
  "error": {
    "type": "not_found_error",
    "message": "图片生成任务不存在",
    "http_code": "404"
  },
  "request_id": "021785229015510a2c883cf675b9804d"
}
```

---

## 生图常用尺寸与规格表

MiniMax-H3-Image 支持以下 10 种常用比例的 1K / 2K / 4K 预设像素宽高（直接填入 size 字段），也支持在总像素 655,360–20,000,000、宽高比 1:3–3:1 范围内的任意正整数宽高。

### MiniMax-H3-Image 常用输出尺寸（宽x高）

| 宽高比 | 1K | 2K | 4K |
| --- | --- | --- | --- |
| 1:1 | 1024x1024 | 2048x2048 | 4096x4096 |
| 16:9 | 1376x768 | 2720x1536 | 5472x3072 |
| 9:16 | 768x1376 | 1536x2720 | 3072x5472 |
| 4:3 | 1184x896 | 2368x1760 | 4736x3552 |
| 3:4 | 896x1184 | 1760x2368 | 3552x4736 |
| 3:2 | 1248x832 | 2496x1664 | 5024x3360 |
| 2:3 | 832x1248 | 1664x2496 | 3360x5024 |
| 21:9 | 1568x672 | 3136x1344 | 6272x2688 |
| 3:1 | 1728x576 | 3552x1184 | 7104x2368 |
| 1:3 | 576x1728 | 1184x3552 | 2368x7104 |

### 注意事项

- 当输出面积低于 4,194,304 像素（2048×2048）时，上游默认使用同比例更大画布生成后再等比缩放到目标 size。
- 更详细的生图参数说明亦可查阅独立页面 /minimax-h3/image-api-guide。

================================================================================

# 账户、计费与参考

## 积分余额、流水与单任务用量查询

`GET https://metaso.cn/api/minimax/v2/credits/balance`

查询当前 API Key 归属账户的可用积分余额、历史积分变动流水（items 对象数组），以及单个视频任务的精确输入/输出/Context IR 扣费拆分，并支持提交前积分预估与公开价格表查询。

### 响应字段

| 字段 | 类型 | 必填 | 默认 / 可选值 | 说明 |
| --- | --- | --- | --- | --- |
| `balance` | number | 余额接口返回 | - | 当前账户可用通用积分余额。 |
| `lecture_balance` | number | 余额接口返回 | - | 专项/活动赠送积分余额（无则为 0）。 |
| `items` | object[] | 流水接口返回 | - | GET /api/minimax/v2/credits/transactions 返回的积分流水对象数组。 |
| `items[].id` | integer | 流水接口返回 | - | 流水记录 ID。 |
| `items[].taskId` | integer | 流水接口可选返回 | - | 关联的生成任务 ID（充值类流水可能为 null）。 |
| `items[].type` | string | 流水接口返回 | - | 变动类型（如扣费、退款、充值等）。 |
| `items[].amount` | number | 流水接口返回 | - | 本次变动积分总额（扣费为负数，退款/充值为正数）。 |
| `items[].inputAmount` | number | 流水接口可选返回 | - | 输入素材部分对应的积分。 |
| `items[].outputAmount` | number | 流水接口可选返回 | - | 输出视频部分对应的积分。 |
| `items[].balanceAfter` | number | 流水接口返回 | - | 本笔变动后的账户剩余积分。 |
| `items[].reason` | string | 流水接口返回 | - | 扣费/变动原因说明。 |
| `items[].createTime` | string | 流水接口返回 | - | 流水创建时间。 |
| `total` | integer | 流水接口返回 | - | 符合条件的流水总条数。 |
| `credits` | object | 用量接口返回 | - | 单任务视频计费拆分对象（/query/video_generation/{taskId}/usage）。 |
| `credits.input` | number | 用量接口返回 | - | 输入素材部分扣除的积分。 |
| `credits.output` | number | 用量接口返回 | - | 输出视频部分扣除的积分。 |
| `credits.total` | number | 用量接口返回 | - | 视频本体合计积分（input + output）。 |
| `context_ir` | object | 用量接口返回 | - | 单任务关联的 Context IR 计费对象。 |
| `context_ir.count` | integer | 用量接口返回 | - | 该任务触发 Context IR 的次数。 |
| `context_ir.credits` | number | 用量接口返回 | - | Context IR 消耗积分。 |
| `total_credits` | number | 用量接口返回 | - | 该任务总消耗积分（视频 + Context IR）。 |


### 账户与计费接口列表

| 方法 | 路径 | 鉴权 | 说明 |
| --- | --- | --- | --- |
| GET | /api/minimax/v2/credits/balance | Bearer API Key | 查询可用积分余额（balance）。同一账号请串行查询，并发可能返回 429 |
| GET | /api/minimax/v2/credits/transactions?page_num=1&page_size=20 | Bearer API Key | 分页查询当前 API Key 关联的积分流水（page_size 1–100） |
| GET | /api/minimax/v2/query/video_generation/{taskId}/usage | Bearer API Key | 查询单任务输入/输出/Context IR 精确积分拆分 |
| GET | /api/h3/prices | 无需鉴权 | 拉取当前实时公开价格表（支持动态展示报价） |
| POST | /api/minimax/v2/credits/estimate | 可选登录态 | 提交前按模型、分辨率、输出时长和参考素材数量预估消耗积分 |

### 请求示例

#### 查询积分余额

```bash
curl --request GET \
  --url "https://metaso.cn/api/minimax/v2/credits/balance" \
  --header "Authorization: Bearer $METASO_API_KEY"
```

```python
balance = requests.get(
    f"{BASE_URL}/api/minimax/v2/credits/balance",
    headers={"Authorization": f"Bearer {API_KEY}"},
    timeout=30,
).json()
print("balance:", balance["balance"])
```

```javascript
const balance = await fetch(`${BASE_URL}/api/minimax/v2/credits/balance`, {
  headers: { Authorization: `Bearer ${API_KEY}` },
}).then((r) => r.json());
console.log("balance:", balance.balance);
```

#### 分页查询积分流水

```bash
curl --request GET \
  --url "https://metaso.cn/api/minimax/v2/credits/transactions?page_num=1&page_size=20" \
  --header "Authorization: Bearer $METASO_API_KEY"
```

```python
tx_page = requests.get(
    f"{BASE_URL}/api/minimax/v2/credits/transactions",
    headers={"Authorization": f"Bearer {API_KEY}"},
    params={"page_num": 1, "page_size": 20},
    timeout=30,
).json()
for item in tx_page["items"]:
    print(item["id"], item["taskId"], item["amount"], item["balanceAfter"])
```

```javascript
const { items, total } = await fetch(
  `${BASE_URL}/api/minimax/v2/credits/transactions?page_num=1&page_size=20`,
  { headers: { Authorization: `Bearer ${API_KEY}` } }
).then((r) => r.json());
console.log("total:", total, "first:", items[0]);
```

#### 单任务积分拆分

```bash
curl --request GET \
  --url "https://metaso.cn/api/minimax/v2/query/video_generation/424010985738629/usage" \
  --header "Authorization: Bearer $METASO_API_KEY"
```

```python
usage = requests.get(
    f"{BASE_URL}/api/minimax/v2/query/video_generation/424010985738629/usage",
    headers={"Authorization": f"Bearer {API_KEY}"},
    timeout=30,
).json()
print("total_credits:", usage["total_credits"])
```

```javascript
const usage = await fetch(
  `${BASE_URL}/api/minimax/v2/query/video_generation/424010985738629/usage`,
  { headers: { Authorization: `Bearer ${API_KEY}` } }
).then((r) => r.json());
console.log("total_credits:", usage.total_credits);
```

#### 提交前预估 & 价格表

```bash
# 1) 预估单次视频任务积分消耗
curl --request POST \
  --url "https://metaso.cn/api/minimax/v2/credits/estimate" \
  --header "Content-Type: application/json" \
  --data '{
  "model": "MiniMax-H3",
  "taskType": "GENERATION",
  "resolution": "2K",
  "outputVideoSeconds": 5,
  "inputVideoSeconds": 0,
  "inputImageCount": 1,
  "fastMode": false,
  "contextIrEnabled": true
}'

# 2) 拉取实时公开价格表（免鉴权）
curl --request GET --url "https://metaso.cn/api/h3/prices"
```

```python
estimate = requests.post(
    f"{BASE_URL}/api/minimax/v2/credits/estimate",
    json={
        "model": "MiniMax-H3",
        "taskType": "GENERATION",
        "resolution": "2K",
        "outputVideoSeconds": 5,
        "inputVideoSeconds": 0,
        "inputImageCount": 1,
        "fastMode": False,
        "contextIrEnabled": True,
    },
    timeout=30,
).json()
prices = requests.get(f"{BASE_URL}/api/h3/prices", timeout=30).json()
```

```javascript
const estimate = await fetch(`${BASE_URL}/api/minimax/v2/credits/estimate`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    model: "MiniMax-H3",
    taskType: "GENERATION",
    resolution: "2K",
    outputVideoSeconds: 5,
    inputVideoSeconds: 0,
    inputImageCount: 1,
    fastMode: false,
    contextIrEnabled: true,
  }),
}).then((r) => r.json());
```

### 响应示例

#### 200 余额响应
```json
{
  "balance": 1250.5,
  "lecture_balance": 0,
  "lecture_granted_at": null
}
```

#### 200 积分流水 (items)
```json
{
  "items": [
    {
      "id": 900182,
      "taskId": 424010985738629,
      "creditType": "H3",
      "type": "DEDUCT",
      "amount": -64.0,
      "inputAmount": 0,
      "outputAmount": 58.2,
      "balanceAfter": 1250.5,
      "reason": "MiniMax-H3 2K 5s 视频生成",
      "createTime": "2026-12-09T08:12:09.000+00:00",
      "lectureVideo": false,
      "lectureAmount": 0,
      "lectureBalanceAfter": 0
    }
  ],
  "total": 1
}
```

#### 200 单任务扣费明细
```json
{
  "task_id": "424010985738629",
  "usage": {
    "total_seconds": 5,
    "input_seconds": 0,
    "output_seconds": 5,
    "input_image_count": 1
  },
  "credits": {
    "input": 0,
    "output": 58.2,
    "total": 58.2
  },
  "context_ir": {
    "count": 1,
    "credits": 5.8
  },
  "total_credits": 64.0
}
```

#### 200 提交前积分预估
```json
{
  "errCode": 0,
  "errMsg": "success",
  "data": {
    "taskType": "GENERATION",
    "resolution": "2K",
    "inputVideoSeconds": 0,
    "outputVideoSeconds": 5,
    "inputImageCount": 1,
    "chargeableInputImageCount": 0,
    "inputCreditCost": 0,
    "outputCreditCost": 58.2,
    "totalCreditCost": 64.0,
    "priceVersion": 2
  }
}
```

#### 429 余额并发限流
```json
{
  "type": "error",
  "error": {
    "type": "rate_limit_error",
    "message": "rate limit, please retry later (1002)",
    "http_code": "429"
  },
  "request_id": "021785229015510a2c883cf675b9804d"
}
```

---

## MCP 与第三方生态接入

`POST https://metaso.cn/api/mcp/video`

除直接调用 REST API 外，秘塔还提供标准 MCP（Model Context Protocol，JSON-RPC 2.0）服务端点与主流网关/工作流接入指南，方便接入 AI 客户端或现有中转平台。

### 生态与工具接入入口

| 接入方式 | 地址 / 文档 | 说明 |
| --- | --- | --- |
| Video MCP Server | POST https://metaso.cn/api/mcp/video | 使用 Bearer API Key 鉴权，支持 JSON-RPC 2.0：tools/list 与 tools/call（generate_video / get_video_task / list_video_tasks / delete_video_task / get_video_credit_balance；不支持 callback_url） |
| New API 接入 | /minimax-h3/new-api-guide | 支持 OpenAI Sora 渠道（/api/openai）或 MiniMax-Meta 任务插件（/api） |
| Sub2API 接入 | /minimax-h3/sub2api-guide | 支持 Sub2API 网关对接 |
| ComfyUI 节点 | https://github.com/meta-sota/ComfyUI-MiniMaxH3-API | 官方开源 ComfyUI 自定义节点 |

### 请求示例

#### MCP 发现工具 (tools/list)

```bash
curl --request POST \
  --url "https://metaso.cn/api/mcp/video" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/list"
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/mcp/video",
    headers=HEADERS,
    json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
    timeout=30,
)
print(resp.json())
```

```javascript
const resp = await fetch(`${BASE_URL}/api/mcp/video`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "tools/list" }),
}).then((r) => r.json());
console.log(resp);
```

#### MCP 调用 generate_video

```bash
curl --request POST \
  --url "https://metaso.cn/api/mcp/video" \
  --header "Authorization: Bearer $METASO_API_KEY" \
  --header "Content-Type: application/json" \
  --data '{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/call",
  "params": {
    "name": "generate_video",
    "arguments": {
      "model": "MiniMax-H3",
      "content": [
        { "type": "text", "text": "一只金色小猫在阳光窗台伸懒腰，胶片暖光，特写慢镜。" }
      ],
      "resolution": "768P",
      "duration": 5,
      "ratio": "16:9"
    }
  }
}'
```

```python
resp = requests.post(
    f"{BASE_URL}/api/mcp/video",
    headers=HEADERS,
    json={
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/call",
        "params": {
            "name": "generate_video",
            "arguments": {
                "model": "MiniMax-H3",
                "content": [{"type": "text", "text": "一只金色小猫在阳光窗台伸懒腰，胶片暖光，特写慢镜。"}],
                "resolution": "768P",
                "duration": 5,
                "ratio": "16:9",
            },
        },
    },
    timeout=60,
)
```

```javascript
const resp = await fetch(`${BASE_URL}/api/mcp/video`, {
  method: "POST",
  headers: HEADERS,
  body: JSON.stringify({
    jsonrpc: "2.0",
    id: 2,
    method: "tools/call",
    params: {
      name: "generate_video",
      arguments: {
        model: "MiniMax-H3",
        content: [{ type: "text", text: "一只金色小猫在阳光窗台伸懒腰，胶片暖光，特写慢镜。" }],
        resolution: "768P",
        duration: 5,
        ratio: "16:9",
      },
    },
  }),
});
```

### 响应示例

#### 200 JSON-RPC 工具返回
```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "{\"task_id\":\"424010985738629\"}"
      }
    ],
    "structuredContent": {
      "task_id": "424010985738629"
    },
    "isError": false
  }
}
```

---

## 错误响应格式与 HTTP 状态码

所有 API Key 开放接口出错时均返回统一的 JSON 错误信封，便于程序做结构化重试与告警。请务必在日志中保留 request_id 以便排查问题。

### 响应字段

| 字段 | 类型 | 必填 | 默认 / 可选值 | 说明 |
| --- | --- | --- | --- | --- |
| `type` | string | 返回 | `error` | 固定为 "error"。 |
| `error` | object | 返回 | - | 错误详情对象。 |
| `error.type` | string | 返回 | - | 结构化错误分类（如 bad_request_error、authorized_error、rate_limit_error）。 |
| `error.code` | string | 可选返回 | - | 业务细分子错误码（如 image_trial_exhausted、image_concurrency_limit）。 |
| `error.message` | string | 返回 | - | 错误说明文本（常附带上游数字码，如 (2013)、(1008)）。 |
| `error.http_code` | string | 返回 | - | 对应的 HTTP 状态码字符串（如 "400"、"429"）。 |
| `request_id` | string | 返回 | - | 全链路排查 ID，向技术支持反馈问题时请附带此字段。 |


### HTTP 状态码与处理策略

| HTTP 状态 | error.type | 常见原因 | 建议处理策略 |
| --- | --- | --- | --- |
| 400 | bad_request_error | 参数缺失、分辨率/时长超范围、URL 非法、首尾帧与音视频混用 | 勿直接重试，修正请求参数 |
| 401 | authorized_error | 缺失或无效的 Bearer API Key，或签名下载链接过期 | 检查 API Key；下载链接过期可重新查询任务刷新 |
| 402 | insufficient_balance_error | 账户积分余额不足（1008）或生图免费额度耗尽（image_trial_exhausted） | 充值积分或开通权限后再提交 |
| 403 | forbidden_error | 来源 IP 不在账号白名单内，或使用了非 API Key 凭证访问生图接口 | 检查控制台 IP 白名单与凭证类型 |
| 404 | not_found_error | 任务 ID 不存在、非当前账号归属或超出 7 天查询窗口 | 核对 task_id 与对应协议端点 |
| 409 | conflict_error | 同一 Idempotency-Key 重复提交但请求参数已变更 | 重试须保持原参数；新任务请换新 UUID |
| 422 | unprocessable_entity_error | 触发内容安全审核（1026）或文件体积超限 | 调整提示词/素材或压缩文件大小 |
| 429 | rate_limit_error | 触发限流（1002）或并发上限（image_concurrency_limit / 余额并发查） | 使用指数退避（如 2s → 4s → 8s）重试 |
| 500 / 503 | server_error | 服务端临时异常或队列繁忙 | 携带相同 Idempotency-Key 退避重试，保留 request_id |

### 响应示例

#### 统一错误响应结构
```json
{
  "type": "error",
  "error": {
    "type": "rate_limit_error",
    "code": "image_concurrency_limit",
    "message": "rate limit, please retry later (1002)",
    "http_code": "429"
  },
  "request_id": "021785229015510a2c883cf675b9804d"
}
```

---

## 完整端到端对接 Demo（提交 → 轮询 → 下载 → 查扣费）

以下完整脚本演示生产级对接闭环：直接通过公网 URL（或本地图片 Base64 Data URI）携带 Idempotency-Key 创建多模态视频任务（在 Prompt 中用 图片1 引用），轮询直到终态并流式下载成品 MP4，最后打印实际积分消耗。

### 请求示例

#### 视频生成闭环（提交→轮询→下载→查扣费）

```bash
# 1) 提交多模态参考视频生成任务（参考图直接传公网 URL 或 data:image/png;base64,...）
TASK_ID=$(curl -sS -X POST "https://metaso.cn/api/minimax/v2/video_generation" \
  -H "Authorization: Bearer $METASO_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d '{
    "model": "MiniMax-H3",
    "content": [
      {"type": "text", "text": "图片1中的角色在雨夜霓虹街头缓缓回眸，电影级布光。"},
      {"type": "image_url", "image_url": {"url": "https://your-cdn.example.com/character.png"}, "role": "reference_image"}
    ],
    "resolution": "2K",
    "duration": 5,
    "ratio": "adaptive"
  }' | jq -r '.task_id')

# 2) 轮询任务直到 succeeded，然后下载 MP4
while true; do
  RESP=$(curl -sS "https://metaso.cn/api/minimax/v2/query/video_generation/$TASK_ID" \
    -H "Authorization: Bearer $METASO_API_KEY")
  STATUS=$(echo "$RESP" | jq -r '.task.status')
  echo "status=$STATUS"
  if [ "$STATUS" = "succeeded" ]; then
    VIDEO_URL=$(echo "$RESP" | jq -r '.task.content.url')
    curl --fail --location "$VIDEO_URL" --output "video-$TASK_ID.mp4"
    break
  elif [ "$STATUS" = "failed" ] || [ "$STATUS" = "cancelled" ]; then
    echo "$RESP" >&2
    exit 1
  fi
  sleep 5
done
```

```python
import base64
import os
import time
import uuid
import requests

BASE_URL = os.getenv("METASO_BASE_URL", "https://metaso.cn")
API_KEY = os.environ["METASO_API_KEY"]
AUTH = {"Authorization": f"Bearer {API_KEY}"}


def local_image_to_data_uri(path: str, mime: str = "image/png") -> str:
    with open(path, "rb") as f:
        return f"data:{mime};base64,{base64.b64encode(f.read()).decode('ascii')}"


def generate_and_download():
    # 推荐传公网 HTTP(S) URL；本地小图也可用 local_image_to_data_uri("character.png")
    ref_image = "https://your-cdn.example.com/character.png"

    create_resp = requests.post(
        f"{BASE_URL}/api/minimax/v2/video_generation",
        headers={**AUTH, "Content-Type": "application/json", "Idempotency-Key": str(uuid.uuid4())},
        json={
            "model": "MiniMax-H3",
            "content": [
                {"type": "text", "text": "图片1中的角色在雨夜霓虹街头缓缓回眸，电影级布光。"},
                {"type": "image_url", "image_url": {"url": ref_image}, "role": "reference_image"},
            ],
            "resolution": "2K",
            "duration": 5,
            "ratio": "adaptive",
        },
        timeout=60,
    )
    create_resp.raise_for_status()
    task_id = create_resp.json()["task_id"]

    while True:
        poll = requests.get(
            f"{BASE_URL}/api/minimax/v2/query/video_generation/{task_id}",
            headers=AUTH,
            timeout=30,
        )
        poll.raise_for_status()
        task = poll.json()["task"]
        status = task["status"]
        if status == "succeeded":
            video_url = task["content"]["url"]
            with requests.get(video_url, stream=True, timeout=180) as dl:
                dl.raise_for_status()
                with open(f"video-{task_id}.mp4", "wb") as out:
                    for chunk in dl.iter_content(chunk_size=1024 * 1024):
                        out.write(chunk)
            usage = requests.get(
                f"{BASE_URL}/api/minimax/v2/query/video_generation/{task_id}/usage",
                headers=AUTH,
                timeout=30,
            ).json()
            print("Done!", f"video-{task_id}.mp4", "total_credits=", usage.get("total_credits"))
            return
        if status in ("failed", "cancelled"):
            raise RuntimeError(f"Task {task_id} ended with {status}: {task.get('error')}")
        time.sleep(5)


if __name__ == "__main__":
    generate_and_download()
```

```javascript
import crypto from "node:crypto";
import fs from "node:fs";

const BASE_URL = process.env.METASO_BASE_URL ?? "https://metaso.cn";
const API_KEY = process.env.METASO_API_KEY;
const AUTH = { Authorization: `Bearer ${API_KEY}` };

function localImageToDataUri(filePath, mime = "image/png") {
  return `data:${mime};base64,${fs.readFileSync(filePath).toString("base64")}`;
}

async function main() {
  // 推荐传公网 HTTP(S) URL；本地小图也可用 localImageToDataUri("character.png")
  const refImage = "https://your-cdn.example.com/character.png";

  const created = await fetch(`${BASE_URL}/api/minimax/v2/video_generation`, {
    method: "POST",
    headers: { ...AUTH, "Content-Type": "application/json", "Idempotency-Key": crypto.randomUUID() },
    body: JSON.stringify({
      model: "MiniMax-H3",
      content: [
        { type: "text", text: "图片1中的角色在雨夜霓虹街头缓缓回眸，电影级布光。" },
        { type: "image_url", image_url: { url: refImage }, role: "reference_image" },
      ],
      resolution: "2K",
      duration: 5,
      ratio: "adaptive",
    }),
  });
  if (!created.ok) throw new Error(await created.text());
  const { task_id: taskId } = await created.json();

  for (;;) {
    const poll = await fetch(`${BASE_URL}/api/minimax/v2/query/video_generation/${taskId}`, {
      headers: AUTH,
    });
    if (!poll.ok) throw new Error(await poll.text());
    const { task } = await poll.json();
    if (task.status === "succeeded") {
      const videoRes = await fetch(task.content.url);
      if (!videoRes.ok) throw new Error(`Download failed: ${videoRes.status}`);
      fs.writeFileSync(`video-${taskId}.mp4`, Buffer.from(await videoRes.arrayBuffer()));
      console.log("Saved", `video-${taskId}.mp4`);
      return;
    }
    if (task.status === "failed" || task.status === "cancelled") {
      throw new Error(`Task ${taskId} ${task.status}: ${JSON.stringify(task.error)}`);
    }
    await new Promise((resolve) => setTimeout(resolve, 5000));
  }
}

main();
```

#### 文生图 → mm_file:// → 图生视频串联

```bash
# 1) 调用 MiniMax-H3-Image 生成首帧图
IMG_TASK_ID=$(curl -sS -X POST "https://metaso.cn/api/minimax/v2/image_generation" \
  -H "Authorization: Bearer $METASO_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "MiniMax-H3-Image",
    "prompt": "雨后京都石板小巷，红灯笼倒映在水洼里，电影构图。",
    "size": "2560x1440",
    "output_format": "jpeg"
  }' | jq -r '.task_id')

# 2) 轮询生图拿到 file_id，再以 mm_file://<file_id> 直接投入图生视频
while true; do
  IMG_RESP=$(curl -sS "https://metaso.cn/api/minimax/v2/query/image_generation/$IMG_TASK_ID" \
    -H "Authorization: Bearer $METASO_API_KEY")
  [ "$(echo "$IMG_RESP" | jq -r '.task.status')" = "succeeded" ] && break
  sleep 3
done
FILE_ID=$(echo "$IMG_RESP" | jq -r '.task.content.file_id')

curl -sS -X POST "https://metaso.cn/api/minimax/v2/video_generation" \
  -H "Authorization: Bearer $METASO_API_KEY" \
  -H "Content-Type: application/json" \
  -d "{
    \"model\": \"MiniMax-H3\",
    \"content\": [
      {\"type\": \"text\", \"text\": \"镜头缓缓前推，细雨落下在水洼泛起涟漪，灯笼随微风轻晃。\"},
      {\"type\": \"image_url\", \"image_url\": {\"url\": \"mm_file://$FILE_ID\"}, \"role\": \"first_frame\"}
    ],
    \"resolution\": \"2K\",
    \"duration\": 5,
    \"ratio\": \"adaptive\"
  }"
```

```python
def image_then_video():
    # 1) 文生图得到首帧
    img_task_id = requests.post(
        f"{BASE_URL}/api/minimax/v2/image_generation",
        headers={**AUTH, "Content-Type": "application/json"},
        json={
            "model": "MiniMax-H3-Image",
            "prompt": "雨后京都石板小巷，红灯笼倒映在水洼里，电影构图。",
            "size": "2560x1440",
            "output_format": "jpeg",
        },
        timeout=60,
    ).json()["task_id"]

    while True:
        img_task = requests.get(
            f"{BASE_URL}/api/minimax/v2/query/image_generation/{img_task_id}",
            headers=AUTH,
            timeout=30,
        ).json()["task"]
        if img_task["status"] == "succeeded":
            file_id = img_task["content"]["file_id"]
            break
        if img_task["status"] == "failed":
            raise RuntimeError(img_task.get("error_message"))
        time.sleep(3)

    # 2) 用 mm_file://<file_id> 直接作为 H3 图生视频首帧
    video_task_id = requests.post(
        f"{BASE_URL}/api/minimax/v2/video_generation",
        headers={**AUTH, "Content-Type": "application/json", "Idempotency-Key": str(uuid.uuid4())},
        json={
            "model": "MiniMax-H3",
            "content": [
                {"type": "text", "text": "镜头缓缓前推，细雨落下在水洼泛起涟漪，灯笼随微风轻晃。"},
                {"type": "image_url", "image_url": {"url": f"mm_file://{file_id}"}, "role": "first_frame"},
            ],
            "resolution": "2K",
            "duration": 5,
            "ratio": "adaptive",
        },
        timeout=60,
    ).json()["task_id"]
    print("Submitted video task:", video_task_id)
```

```javascript
async function imageThenVideo() {
  const { task_id: imgTaskId } = await fetch(`${BASE_URL}/api/minimax/v2/image_generation`, {
    method: "POST",
    headers: { ...AUTH, "Content-Type": "application/json" },
    body: JSON.stringify({
      model: "MiniMax-H3-Image",
      prompt: "雨后京都石板小巷，红灯笼倒映在水洼里，电影构图。",
      size: "2560x1440",
      output_format: "jpeg",
    }),
  }).then((r) => r.json());

  let fileId;
  for (;;) {
    const { task } = await fetch(`${BASE_URL}/api/minimax/v2/query/image_generation/${imgTaskId}`, {
      headers: AUTH,
    }).then((r) => r.json());
    if (task.status === "succeeded") {
      fileId = task.content.file_id;
      break;
    }
    if (task.status === "failed") throw new Error(task.error_message);
    await new Promise((r) => setTimeout(r, 3000));
  }

  const { task_id: videoTaskId } = await fetch(`${BASE_URL}/api/minimax/v2/video_generation`, {
    method: "POST",
    headers: { ...AUTH, "Content-Type": "application/json", "Idempotency-Key": crypto.randomUUID() },
    body: JSON.stringify({
      model: "MiniMax-H3",
      content: [
        { type: "text", text: "镜头缓缓前推，细雨落下在水洼泛起涟漪，灯笼随微风轻晃。" },
        { type: "image_url", image_url: { url: `mm_file://${fileId}` }, role: "first_frame" },
      ],
      resolution: "2K",
      duration: 5,
      ratio: "adaptive",
    }),
  }).then((r) => r.json());
  console.log("Submitted video task:", videoTaskId);
}
```
