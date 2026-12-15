# 第 6 步：生成视频

**跟用户说**：首帧都定了，现在让视频模型把每一段变成视频。分镜是给人看的，模型要的是更具体的英文视频提示词：从哪张图开始、人物做什么动作、用什么语气和口音、产品不能变形、要说哪句台词。提示词我来写，你看一下再生成。

## 1. 写视频提示词

按生成清单逐段写，模板见 `templates/prompts.md` 的「A-roll 视频」和「B-roll 视频」。每段存成 `prompts/<段号>_video.txt`。要点：

- 开头写清竖版 9:16、手机随手拍的质感、**从首帧这一帧开始**。
- 动作写具体，并且和台词对上：在说到哪个词的时候做什么。MiniMax-H3 原生生成同步口型，台词和动作必须对得上。
- 画面里有产品就加一句产品锁定，写清形状、颜色、包装上的文字，全程不能变形。
- A-roll 写语气和口音：快语速、自然的口语表达、眼睛看镜头、嘴型对上。口音写明目标市场，比如 American, absolutely not British。
- 结尾固定写：只说引号里的话，不要音乐、不要字幕、不要画面文字。
- 写明这段的时长，按台词长度加 1 到 2 秒，最长 15 秒。
- 最后一句放台词原文。
- 提到人物时写「保持图片1中人物的脸型、发型与服装一致」（图片1 = 母图，图片2 = 产品图）。

## 2. 提示词增强（Context IR）

MiniMax-H3 自带一个提示词增强器，把粗略描述扩写成导演级分镜描述。两种用法：

- **生成时顺带开**（默认，`context_ir_enabled: true`）：省事，但增强后的提示词你看不到，没法审。费用 8.74 积分/次。
- **先单独跑一遍再生成**（推荐给重要的片子）：用 `gen_video.py --ir-first`，脚本会先把增强结果存到 `prompts/<段号>_ir.txt` 给你看，你改完再用增强版生成（这时视频任务不再重复收费增强）。

增强结果长这样，是结构化的一段文本：

```
integrated_multimodal_description: [Shot 1] Cinematic, vertical candid iPhone front-camera selfie style, ...
overall_soundscape: Subtle ambient room tone of a quiet residential interior, ...
non_diegetic_music: N/A
```

看这三段：画面描述对不对、环境声要不要、要不要背景音乐。

**重点核对服装和场景描述跟首帧是否一致。** IR 增强时会以首帧为准来写描述，服装、背景都该跟首帧对得上。如果它写出来的衣服、厨房跟首帧不是一回事，说明首帧没传进去或者首帧本身有问题，**不要直接拿去生成**——先修首帧，或者把 IR 输出里的服装/场景改回跟首帧一致。这种不一致会在视频一两秒后表现为硬切：人物突然换衣服、背景突然换房间。

## 3. 生成

先报成本，再提交：

```bash
# ① 预估这一批的积分
python <skill>/scripts/gen_video.py jobs/batch1.json clips/ --estimate

# ② 确认后提交，脚本会轮询到完成并自动下载
python <skill>/scripts/gen_video.py jobs/batch1.json clips/ --poll 8
```

脚本做的事：提交全部任务 → 每 8 秒轮询一次 → 成功后下载 MP4 到 `clips/<段号>.mp4` → 如果该段开了 `generate_tail_frame`，把尾帧存到 `frames/<段号>_tail.jpg` → 记录每段实际积分到 `jobs/batch1_results.json`。

常用参数：

| 参数 | 作用 |
|---|---|
| `--resolution 480p` | 覆盖 jobs 里的分辨率，试错时用 480p |
| `--fast` | 走优先通道，排队更快，按优先通道计价 |
| `--no-ir` | 关掉提示词增强 |
| `--ir-first` | 先跑 Context IR 存成 `<段号>_ir.txt`，再用增强版生成 |
| `--no-audio` | 生成无音轨片段（**这样的片段不能再升级 2K**） |
| `--estimate` | 只算积分不提交 |
| `--upgrade-2k` | 把已完成的任务升级成 2K |

已经存在 `clips/<段号>.mp4` 的任务会跳过。重跑某一段，先把旧文件改名。

### 3.1 切到 HappyWan（可选）

同一个脚本、同一个 jobs 文件，改 `model` 就行：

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

脚本会自动处理两边的参数差异：分辨率转小写、音频开关挪到 `model_parameters.generate_audio`、去掉 fast_mode / Context IR / 2K 升级。

**HappyWan 的三条硬约束**：

1. **首尾帧和参考图不能混用。** 要么 `first_frame`（+可选 `last_frame`），要么 `references` 全是 `reference_image`，二选一。想同时用人物母图和产品图，就得走全参考模式、把图都放 `references` 里。
2. **不支持 Context IR**，`--ir-first` 会自动跳过并提示。这时提示词必须自己写细，别指望模型帮你扩写。
3. **不支持 2K 升级**，`--upgrade-2k` 对 HappyWan 任务无效，要更清晰就直接用 `1080p` 重跑（价格 102 积分/秒）。

**什么时候值得切**：用户要夸张表演（HappyWan 的表情幅度明显更大）、要一条超过 30 秒的长镜头、要同时喂 10 张以上参考素材。日常 UGC 口播仍然用 MiniMax-H3，HappyWan 贵 4–8 倍。

## 4. 审片

每段视频回来后跑一遍对比图：

```bash
python <skill>/scripts/review_sheet.py clips clips/ --master ref/master.png --product ref/product.png --points 5
```

它会给每段视频按几个时间点抽帧，和母图、产品图拼成一张，存进 `review/`。逐段看对比图，再完整播放一遍听声音：

- [ ] **同一个人**：每个时间点的脸都和母图一致，没有中途变脸、换瞳色。
- [ ] **衣服和场景没中途换**：整套衣服、发型、背景从头到尾一致。这一条最容易漏——看审片图时重点对比**第一格和最后一格**，换装往往发生在中间几秒，是硬切不是渐变。
- [ ] **产品没走样**：拿在手里转动、掂量的镜头最容易变款。把成片会用到的那几秒逐帧放大，和产品图并排比，缩略图看着像不算过。
- [ ] **台词完整**：一个词不漏、不多，结尾没被截断。
- [ ] **口音对**：目标市场的口音，美国市场不能是英式口音。
- [ ] **没有自带字幕**，也没有把表演说明念出来。
- [ ] **情绪自然**：没有演成哭丧脸、夸张的假笑。（如果这一段就是走 HappyWan 要「夸张表演」，那这条反过来查——表情幅度够大吗？瞪眼、张嘴、笑到见牙这些动作有没有真的做出来？HappyWan 的强项就是大表情，别让它演成礼貌微笑。）
- [ ] **动作合理**：闻东西不会把瓶子怼到鼻子上，喝东西不会穿模，手的数量对。
- [ ] **手部逐帧核验**：**缩略图看着像不算过。** 抽 5–9 帧把画面里出现的手裁出来放大 2 倍看，5 根手指齐全、互不粘连、关节走向正常、不穿进产品里。手在视频里动了几个来回，畸形往往在中间几帧才出现——只看首帧和最后一帧会漏。
- [ ] **可见手数量与首帧一致**：**逐帧数手，不是只看手长什么样。** 自拍镜头里举手机的手在画外，画面里可见的手数量是首帧定死的契约；视频中途凭空多出一只（常见于一只手拿产品、另一只手从画面边缘伸进来抚产品）就是穿帮，哪怕多出来那只解剖完全正确也算不合格。首帧有几只手，视频就只能有几只手。
- [ ] **B-roll 是动的**：不是一张几乎不动的图。
- [ ] `my-rules.md` 里第 6 步的规则逐条过了一遍。

不过关的段改提示词重新生成，首帧有问题就回第 5 步重做首帧。**不要截这段视频里的某一帧当新首帧**，人脸会漂；确实要用就用尾帧机制（第 7 节）。

## 5. 升级成 2K

审片通过的片段想要更清楚的成片，两种做法：

- **直出 2K**（推荐，成本一样还少等一轮）：把 jobs 里的 `resolution` 改成 `2K` 重跑该段。2K 最长 15 秒。
- **768P 升级 2K**（锁住已审过的动作，源任务须 ≤15 秒、7 天内，账号可能需要白名单）：

  ```bash
  python <skill>/scripts/gen_video.py jobs/batch1.json clips/ --upgrade-2k
  ```

  脚本按 `jobs/batch1_results.json` 里的 task_id 逐个升级，成品存成 `clips/<段号>_2k.mp4`。

## 6. 尾帧串联

开了 `generate_tail_frame` 的任务，尾帧会存到 `frames/<段号>_tail.jpg`。它的用处是**把上一段的动作接到下一段**，比如「剪开包装」接「倒进水里」。

用法：下一段的 `first_frame` 直接填这个尾帧路径。

```json
{"id": "B02", "first_frame": "frames/A02_tail.jpg", ...}
```

风险：**人脸会漂**。所以用尾帧时，必须同时把母图放进 `references` 当 `reference_image`，让模型再锚一次身份；连续串联不要超过 3 段，超过就回到母图重新派生首帧。

## 7. 首尾帧串联：展示「过程」的正解

用户想展示一个**变化过程**（把假发戴上、拆开包装、倒进杯里、试穿前后）时，**不要只给一张「结果态」的图当首帧**。正确做法是首尾帧各给一张，让模型自己演中间的过程：

```json
{
  "id": "HW02",
  "model": "happywan",
  "prompt_file": "prompts/HW02_video.txt",
  "duration": 8,
  "resolution": "480p",
  "ratio": "9:16",
  "generate_audio": true,
  "first_frame": "frames/state_before.png",
  "last_frame": "frames/state_after.png"
}
```

| | 状态 A（首帧） | 状态 B（尾帧） |
|---|---|---|
| 例 1 | 手拿假发 | 假发戴在头上 |
| 例 2 | 包装完整 | 已拆开、内容物露出 |
| 例 3 | 空杯 | 倒满、冒气泡 |

**为什么必须这样**：只给「结果态」当首帧，模型只能演一个静止的产品展示镜头，展示不出过程——用户要的是「戴上」这个动作本身。

**两张图的要求**：

- **同一人物、同一服装、同一场景**，只有关键状态不同。否则模型会把它理解成「换了个场景」，中间硬切。
- **尺寸和宽高比完全一致**（两张都 1080×1920 才能用）。
- **两张都要审核过再提交**，尾帧的手也一样要查 5 指。
- 尾帧可以用 `i2i` 从首帧派生（传首帧当参考图），这样身份、衣服、场景、光线天然锁死。

**提示词要写清中间的连续动作**，这是关键——只写首尾两张图，模型可能硬切或飘过去：

```
The whole video is one continuous action: she lifts the wig up from beside her face,
swings it over the top of her head, pulls it down onto her scalp with both hands,
then presses and smooths the front hairline with her fingertips. ...
```

**两个模型的差异**：

| | MiniMax-H3 | HappyWan |
|---|---|---|
| 首帧 + 尾帧 | 支持 | 支持（文档明确「单独尾帧」） |
| 首尾帧 + 参考图混用 | 支持 | **不支持**（二选一，脚本会直接拦下报错） |
| 首尾帧固定比例 | — | 支持（`ratio` 可指定固定比例） |

用 HappyWan 走首尾帧时，**母图不能再当 `reference_image` 传**，人物一致性要靠：首尾帧两张都从同一张母图 `i2i` 派生 + 提示词里写死人物外貌描述。

**审片时多看一条**：首帧和尾帧都要能对上——第一格该是状态 A，最后一格该是状态 B，中间是**渐变的过程**而不是硬切。


## 改提示词的经验

- **别写负面情绪词**：想要嫌弃的表情，不要写 crying、disgusted frown、nose-scrunch 这种词，模型看到反而容易演成快哭的样子。改成正向的、放松的描述，比如 brief lip-press, quiet head-shake, relaxed forehead。
- **模型念出了表演说明**：在台词前写明 Say only the words in quotes。
- **出现了字幕或文字**：再强调一次 No captions, no on-screen text。
- **产品一直变形**：减少拿着产品的动作，让产品放在桌上或者静止拿着；产品锁定句写得更具体。
- **手的动作穿帮**：动作只做一次，镜头写 Locked-off static camera, no zoom。手在画面里出现的镜头，先回第 5 步重做首帧——在 i2i 提示词里显式写死手部解剖（`exactly five fingers, clearly separated, natural finger lengths and joints, no fused or merged fingers, no extra fingers, no hand passing through the hair`），并要求手离镜头远一点、指头清晰可读。首帧手对了，视频里的手一般就跟着对。
- **声音不对**：模型默认自带环境声和台词，人物声音不对时在提示词里写清音色和语速，比关掉再补音频省事。
- **人脸漂了**：确认 `references` 里带了母图，并且 `first_frame` 不是从视频里截的帧。
- **中途换衣服/换房间**：提示词（或 IR 扩写结果）里的服装、场景跟首帧对不上。改提示词去对齐首帧，别硬着头皮生成。也检查一下 `first_frame` 路径是否真的传上了——脚本的 `--ir-first` 会把首帧和参考图一起交给 Context IR，IR 会照着真实画面写描述。

用户确认每段都可以用之后，更新 `progress.md`，进入第 7 步。
