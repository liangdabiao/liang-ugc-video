# liang-ugc-video

<p align="center">
  <b>生成真人感 AI UGC 视频的 Agent Skill</b><br>
  <sub>台词脚本 → 找素材 → 定妆母图 → 分镜 → 每段首帧 → 生成视频 → 审片 → 剪辑成片</sub><br>
  <sub>视频：秘塔 MiniMax-H3 / HappyWan　生图：apiz GPT Image 2.6 Flare / 即梦 Seedream 5.5</sub>
</p>

<p align="center">
  <a href="#-效果">效果</a> ·
  <a href="#-能做什么">能力</a> ·
  <a href="#-安装">安装</a> ·
  <a href="#-快速开始">快速开始</a> ·
  <a href="#-目录结构">目录结构</a> ·
  <a href="#-成本">成本</a> ·
  <a href="#-依赖">依赖</a>
</p>

<p align="center">
  <img src="examples/TVC01_grid12.jpg" width="900" alt="UGC 带货视频 12 帧">
  <br><sub>真人 UGC 带货口播：12 帧全程同一张脸、同一件奶白针织衫、同一顶深栗色大卷假发、同一个咖啡店</sub>
</p>

---

## 效果

🎬 **[`examples/TVC01.mp4`](examples/TVC01.mp4)** · 480p / 9:16 / 6.04 秒 / 带音轨 / 397 KB

用户给一张模特照片 + 一张商品图，产出一条真人带货口播视频。

![首帧](examples/TVC01_firstframe.jpg)

<p align="center"><sub>首帧：apiz GPT Image 2.6 Flare 用两张参考图（模特 + 商品）i2i 生成</sub></p>

![12 帧网格](examples/TVC01_grid12.jpg)

<p align="center"><sub>12 帧网格：抬手 → 鬓角捋发 → 顺肩 → 拨另一侧 → 别耳后 → 头顶往前抚 → 双手落回</sub></p>

![手部放大](examples/TVC01_hands.png)

<p align="center"><sub>手部放大核验：五指分明、互不粘连、关节正常、无穿模</sub></p>

台词：`Okay, look at these curls. I cannot stop touching them. Link in my bio.`

完整链路见 [`cases/case-01-user-assets-ugc.md`](cases/case-01-user-assets-ugc.md)。

---

## 能做什么

| 能力 | 说明 |
|---|---|
| **原生音画同步** | MiniMax-H3 直接生成台词和口型，不用另外配音、对嘴型 |
| **多图参考生图** | apiz / 即梦都能带多张参考图，首帧同脸同衣同景同产品 |
| **首尾帧串联** | 想展示「戴上」「拆开」「倒入」这类**过程**，状态 A 当首帧、状态 B 当尾帧，模型自己演中间动作 |
| **双视频模型** | 同一个 jobs 文件改 `model` 就能切 MiniMax-H3（便宜稳定）或 HappyWan（表演细腻、可到 45 秒） |
| **提示词增强** | Context IR 把粗略描述扩写成导演级分镜，可先审后用（8.74 积分/次） |
| **尾帧串联** | 上一段的尾帧直接当下一段的首帧，动作接得上 |
| **2K 再生成** | 768P 审片通过后升级 2K，锁住已审过的动作 |
| **生图视频解耦** | 生图和视频走两套通道，互不占用额度，也不会被单一通道卡住 |
| **审片工具链** | 抽帧拼图、手部放大核验、片段拼接、体积压缩，脚本都带 |

**生图不是核心。** 用户自带照片时直接跳过生图，视频照跑。

---

## 安装

Skill 装在**项目内** `.workbuddy/skills/liang-ugc-video/`，随项目走，不污染用户目录。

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

脚本查找顺序：环境变量 → `<project root>/.env` → `~/.metaso-ugc/.env`。

apiz 和即梦生图不需要这个密钥——它们走各自的 CLI，用各自的登录态。CLI 路径可用环境变量 `APIZ_BIN` / `DREAMINA_BIN` 覆盖。

**在 Agent 里用**：直接说「我要做一条 UGC 视频」或「用 H3 / HappyWan 做条口播视频」就会触发。Skill 会一步步带你走：问需求 → 出提示词 → 生成 → 给你看 → 你点头 → 继续。

---

## 快速开始

### 在 Agent 里用

说「做一条 UGC 带货视频」「用 HappyWan 做条口播」，Skill 会自动加载并按 7 步流程带你走。

### 直接跑脚本

```bash
cd .workbuddy/skills/liang-ugc-video

# ① 环境自检（全部免费）
python scripts/metaso_api.py models
python scripts/metaso_api.py balance
python scripts/metaso_api.py prices

# ② 生图：首帧（模特照 + 商品图，i2i 保脸保款）
python scripts/gen_image_apiz.py --prompt-file prompts/A01_frame.txt \
  -r ref/model.png -r ref/product.jpg \
  -o frames/A01.png --aspect-ratio 9:16 --size 1K --quality high

# ③ 生成视频：先预估积分，再提交
python scripts/gen_video.py jobs/batch1.json clips/ --estimate
python scripts/gen_video.py jobs/batch1.json clips/ --poll 8

# ④ 审片 + 拼成片
python scripts/review_sheet.py clips clips/ --out review/ --master ref/model.png
python scripts/concat.py --out final/ugc.mp4 clips/A01.mp4 clips/B01.mp4 --mute clips/B01.mp4

# ⑤ 压到能放进 GitHub 的体积
python scripts/compress.py final/ugc.mp4 --out-dir web/ --max-mb 1.0
```

切到 HappyWan 只需要在 jobs 文件里改一行：

```json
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
```

脚本会自动处理参数差异：分辨率转小写、音频开关挪到 `model_parameters.generate_audio`、剥离 fast_mode / Context IR / 2K 升级。

---

## 目录结构

```
liang-ugc-video/
  SKILL.md                    主入口：流程总览、三条铁律、模型选择、花钱红线
  README.md                   本文件
  steps/                      7 步流程，每步一个文件
    0-setup.md                测能力、配密钥、定生产路线
    1-script.md               台词脚本
    2-reference.md            找参考素材 + 反推提示词
    3-master.md               角色母图 / 产品图
    4-shots.md                分镜 + 生成清单
    5-frames.md               每段的首帧（i2i 多图参考）
    6-video.md                生成视频、审片、2K 升级、首尾帧串联
    7-edit.md                 剪辑成片
  templates/
    prompts.md                英文提示词模板（母图 / 首帧 / 手部约束 / 视频）
    prompts/                  真实案例的提示词实例
    jobs.example.json         批量任务文件示例
  references/
    video-models.md           视频模型参数、价格、两个模型的硬约束
    image-backends.md         生图通道（apiz / 即梦）参数与调用
    metaso-api.md             秘塔开放平台完整 API 规范（已脱敏）
  cases/                      真实跑通的案例
    README.md
    case-01-user-assets-ugc.md
  examples/                   样例产物（视频已压到 400 KB 以内）
    TVC01.mp4
    TVC01_firstframe.jpg
    TVC01_grid12.jpg
    TVC01_hands.png
  scripts/
    metaso_api.py             秘塔平台客户端兼命令行
    gen_image_apiz.py         apiz GPT Image 2.6 Flare 生图 / 参考图编辑
    gen_image_jimeng.py       即梦 Seedream 5.5 生图 / 参考图编辑
    gen_video.py              批量生成视频（MiniMax-H3 / HappyWan）
    review_sheet.py           审片对比图
    concat.py                 ffmpeg 拼成片
    compress.py               压缩视频体积
    check_links.py            校验文档里的图片和链接引用
```

**完全自包含**：脚本、模板、案例、样例、参考文档都在本目录内，不依赖任何外部仓库或文件。

---

## 成本

**视频（实测，1 张参考图，不含 Context IR）**

| 模型 | 480p | 720p | 1080p | 2K |
|---|---|---|---|---|
| MiniMax-H3 | 6.8/秒 | 10.2/秒（`768P`） | 15.9/秒 | 17.0/秒 |
| HappyWan | 26.2/秒 | 51.0/秒 | 102.0/秒 | — |

Context IR 8.74 积分/次；参考图前 5 张不收费，第 6 张起 4.37/张。

**生图**：apiz GPT Image 2.6 Flare 约 30 积分/张；即梦 Seedream 5.5 约 4 积分/张。

**实测案例**：apiz 生图 2 张（60）+ HappyWan 480p 6 秒（157.38）= 约 217 积分（≈ ¥1.49）。

**成本策略**：试错阶段用 480p，审片通过后直出 2K。单段别超 15 秒，超过整条价格翻倍。

**精确报价**：`python scripts/metaso_api.py estimate --resolution 480p --duration 6 --image-count 1`（免费）。

---

## 依赖

- Python 3.9+（只用标准库）
- ffmpeg（审片拼图、成片拼接、视频压缩）
- 秘塔开放平台 API Key（生视频）
- apiz CLI + 已登录的 apiz 账号，或即梦 CLI（`dreamina-canvas`）+ 已登录的即梦账号（生图，可选）

---

## License

MIT

本仓库为独立实现，不包含任何第三方项目代码或文件。

感谢 https://linux.do 社区支持
