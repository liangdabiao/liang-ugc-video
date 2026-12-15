# 提示词模板

`<尖括号>` 里的内容换成用户自己的。人称（she / he）、口音、场景都按用户的人设改。

**三条硬约束**：

1. **生图提示词不超过 5000 字符**（建议 2000 内）。给视频模型的提示词没有这个限制。
2. **编号约定**：生图参考图按 `-r` 传入顺序编号——`<Picture 1>` = 母图（人物），`<Picture 2>` = 产品图。第 6 步视频的参考图按 `references` 数组顺序编号——图片1 = 母图，图片2 = 产品图；首帧和尾帧排在参考图后面，用「首帧」「尾帧」称呼，不要用编号。
3. **提示词里的服装和场景必须和首帧一致。** 首帧穿了灰 T 恤，提示词就不能写针织衫；首帧是白厨房，提示词就不能写木色橱柜。两者打架时，视频会在一两秒后硬切。对不上就先改提示词，别指望模型自己调和。

**两个生图通道的引用写法不一样**：即梦用 `<Picture 1>` 这样的显式引用最稳；apiz GPT Image 2.6 Flare 用「the first reference image」「the second reference image」这类自然语言指代。

## 母图调整

在第 2 步反推出来的提示词基础上改，不要整段重写。改法是**直接替换原提示词里对应的句子**，不是在末尾追加一句「请修改」：

- **动作和道具**：把描述手里拿着东西、正在做某事的句子，换成：
  `<her/his> arms and hands stay relaxed below the lower edge of the frame so nothing covers the face, looking directly into the lens with a relaxed, mid-sentence conversational expression, lips slightly parted as if casually talking to a friend.`
- **穿搭**：在描述人物的段落里加一句：
  `<She/He> wears <一件和人设相符的日常衣服，写清颜色、材质、版型>.`
  例：`She wears a simple pale cream ribbed cotton tank top sitting naturally across her collarbone.`
- **场景**：把背景描述换成视频场景，保留原图的光线方向和一两样特色物件：
  `Behind <her/him>, <保留的物件，比如 bright window light through white horizontal blinds>; <新场景的描述，比如 the soft-focus edge of a lived-in home kitchen corner with plain white cabinets and a small potted plant>.`
- **换脸**：把五官描述改成另一组特征（换脸型、眉形、眼睛颜色、发色深浅），同时删掉任何会让人联想到原图本人的细节。生成母图时只用文字，不传参考图。

最后确认提示词结尾是 `Final image in vertical 9:16 format.`

## 首帧（i2i，多图参考）

### A-roll 首帧（参考图：`<Picture 1>` = 母图，`<Picture 2>` = 产品图）

```
Use <Picture 1> as the exact same <woman/man> — identical face, eye color, eyebrows, skin texture, hair, and outfit. Use <Picture 2> as the exact same product — identical shape, colors, and un-mirrored packaging text. Change only: <这一段的动作和手里的东西>, <景别，比如 medium close-up from chest up>, <场景细节>. Candid iPhone front-camera photo, natural light, realistic skin texture, eyes open and looking at the lens, relaxed neutral expression. Only one hand visible; the other arm is out of frame holding the phone. No text, no captions, no watermark. Vertical 9:16.
```

例：`Change only: she lifts an open, unbranded glass jar of sea moss gel at chest height, about 20 cm from her face, in the same sunlit kitchen with white blinds.`

### 首帧提示词的三段式结构

首帧是整个链路里最关键的一张图，提示词按三段写：

1. **锁死要保留的**——脸、五官、肤色、妆容、唇色、耳环、上衣、裤子、场景环境、桌面道具、构图、比例。写「keep the exact same …」。
2. **写清唯一的关键变化**——这一张和母图差在哪，只写一处。
3. **写死手部状态和表情**——手在画面里就写清有几只、在做什么、五指分明；表情写正向、放松的描述。

完整实例见 [`../templates/prompts/TVC01_frame_example.txt`](prompts/TVC01_frame_example.txt)。

### 手部约束（首帧里有手就一定要加）

**首帧手畸形，视频模型救不回来**——它只会照着错的手继续生成错的手，还会越动越离谱。所以手部约束必须写在生图提示词里。

在首帧提示词末尾追加这段：

```
HAND CORRECTNESS — critical: the visible hand must be anatomically correct: exactly five fingers, clearly separated from each other, natural finger lengths and joints, thumb on the correct side, correct number of knuckles, wrist bending naturally, no fused or merged fingers, no extra fingers, no missing fingers, no twisted fingers, and the hand does not pass through the hair or the product. The whole hand is fully visible and unobstructed, held slightly away from the camera so the fingers are in focus and readable.
```

配套三条做法：

1. **写清握持部位**：`gripping the top edge of the wig cap with one hand`，别只说 `holding it`。
2. **让手离镜头远一点**：`held slightly away from the camera`，指头有空间就不会糊成一团。
3. **一次多出几张让用户挑**。手是概率问题，重抽比重写提示词快。

### 双手动作要写死分工

产品讲解最常见的镜头是**一手举产品、一手抚摸发丝或比划**。这种双手镜头必须把手写清楚，否则模型会生成一只**没有归属的手**——从画面边缘飘进来，五根手指解剖完全正确，却找不到它属于谁，看一眼就是穿帮。

四条缺一不可：

| # | 要写清 | 写法示例 |
|---|---|---|
| 1 | **哪只手在干什么** | `HER RIGHT HAND is the gripping hand…` / `HER LEFT HAND is the stroking hand…` |
| 2 | **从画面哪里进来、往哪里退** | `it rises into the frame from the bottom-left corner` / `it drops back out of the bottom-left corner` |
| 3 | **手腕、前臂、袖口可见** | `Her left wrist, her left forearm and the cuff of the sweater sleeve are clearly visible where the hand enters the frame — never a detached hand floating with no wrist` |
| 4 | **两只手不许互换角色** | `the two hands must never swap roles` / `the right hand keeps its grip from the first frame to the last` |

完整示例：

```
SHE IS SHOWING THE PRODUCT WITH BOTH HANDS — the exact assignment, and the two hands must never swap roles:
- HER RIGHT HAND is the gripping hand. It is already visible in the first frame, at the upper-left of the picture, fingers hooked over the top edge of the wig cap. This hand grips the wig and holds it up for the entire video. It never lets go, and it never travels down the hair.
- HER LEFT HAND is the stroking hand. This is her other hand, and it comes up from the bottom-left corner of the picture. Her left wrist, her left forearm and the cuff of the cream sweater sleeve are clearly visible where the hand enters the frame — the hand is always attached to her arm, never a detached hand floating in the picture with no wrist.
```

**动作词必须带归属。** 同一个动作，写法不同结果完全不同：

| 写法 | 结果 |
|---|---|
| `then gently runs her fingers down the hair` | ❌ 「her fingers」无归属，模型分不清是哪只手，就**自己造一只** |
| `her LEFT hand rises from the bottom-left corner and its fingertips glide down the hanging waves` | ✅ 明确是谁、从哪来、做什么 |

**别写反向暗示的句子。** `no sudden hand disappearing or popping into existence` 这类措辞等于告诉模型「手会凭空出现」，反而把它往这个方向引。

**把动作拆成带时间点的节拍。** 6 秒视频写成三段，模型对节奏的把握明显更稳：

```
The action is one continuous take in three beats:
BEAT 1 (0-2 s) — 她右手举起假发，内衬朝镜头，微微歪头看镜头。
BEAT 2 (2-4.5 s) — 左手从左下角升起，掌心朝发，五指张开，指尖落在右手下方的发绺上，沿 S 形波浪慢慢向下捋到发梢，让光顺着发丝走。右手全程不松手。
BEAT 3 (4.5-6 s) — 左手沿发丝回到上方，从左下角退出画面。右手仍保持和首帧完全一样的位置，她看着镜头把话说完。
```

**审片对应检查项**：逐帧确认每只手都有归属——能从画面里指出它连着哪条手臂、属于谁。多一只、换一只手、或出现没有手腕的漂浮手，都算不合格。

### 商品参考图带假人脸时，在提示词里隔离

商品图如果是假人模特头戴着的，模型会把假人的脸一起搬进结果（产品上会长出一张脸）。

**首选：在 i2i 提示词里直接隔离，不用先修图。** 三段一起写：

```
Use <Picture 2> as the product she is holding. IMPORTANT — <Picture 2> shows the
product displayed on a mannequin head. Use <Picture 2> ONLY for the product itself:
the identical <颜色>, the identical <材质与光泽>, the identical <纹理与图案>,
the identical <尺寸与比例>. The product must be a COMPLETELY EMPTY <品类> with
NO mannequin head, NO mannequin face, NO face of any kind anywhere on or inside
it — only <只保留的部分> visible.
```

结尾再补一道否定约束：

```
No mannequin head. No face on the product. No face on any object.
```

| 要素 | 作用 |
|---|---|
| `Use <Picture N> ONLY for the product itself` | 划定参考图可用范围，只取商品本体 |
| `must be a COMPLETELY EMPTY ... with NO mannequin head, NO mannequin face` | 正向声明结果状态 |
| `No mannequin head. No face on the product.` | 结尾否定约束，兜底 |

**备选：先用编辑指令做一张干净商品图再当参考**（多花一次生图，仅在提示词隔离失败时用）：

```
Edit this product photo: remove the mannequin head and the mannequin's face completely.
Delete every trace of the mannequin — no face, no eyes, no skin, no neck, no shoulders,
no chest, no background lettering, no watermark. What must remain is ONLY the product
itself, shown against a plain background. The result must look like a standalone
product photo, nothing more.
```

完整示例见 [`../cases/case-02-live-commerce-product-pitch.md`](../cases/case-02-live-commerce-product-pitch.md)。

### 动作的后一张（参考图：前一张首帧）

```
Use <Picture 1> as the base image. Keep EVERYTHING identical: the same person, face, outfit, hand position, camera angle, lighting, and the exact same product size and proportions in the same hand. The only change: <动作完成后的状态>.
```

例：`The only change: the top seal strip of the stick packet is now fully cut off, showing a clean open edge with the silver inner foil visible.`

### B-roll 首帧（参考图按需：母图 / 产品图 / 已定稿的场景首帧）

```
Candid handheld smartphone photo, real UGC look. <画面内容和构图>. <如果有人物身体：Use <Picture 1> for the same outfit and body, head out of frame.> <如果有产品：Use the product from the reference image, exactly the same shape, colors, and un-mirrored text.> Same lighting and surfaces as <已定稿的场景>. Natural light, slight imperfections. No text, no watermark. Vertical 9:16.
```

## A-roll 视频（人物说话）

```
Vertical 9:16 candid iPhone front-camera selfie video starting exactly from the first frame, <在同一个 场景>. Keep the same person as in the first reference image: identical face, eye color, eyebrows, hair, and outfit. <动作：在说到哪句话时做什么，写具体>. <如果有产品：PRODUCT LOCK: The <产品外观，形状、颜色、包装文字> keeps the exact same size, colors, and crisp un-mirrored text the whole time, no morphing.> <She/He> talks fast, energetic rapid-fire delivery, zero pauses between sentences, lively natural expressions and conversational emphasis. <She/He> keeps <her/his> eyes on the lens, lips perfectly synced. <She/He> speaks with a natural <口音，比如 upbeat young California American> accent; <American, absolutely not British>. The video is about <N> seconds long. Say only the words in quotes. No music, no captions, no on-screen text, natural room ambience. <She/He> says, clearly and completely: "<这段台词原文>"
```

例（剪开冲饮条那段）：`While speaking the first sentence, she cleanly closes the kitchen scissors to snip the top seal strip off the slim stick packet; the strip drops away naturally, then she lowers the scissors out of frame and holds up the open packet while gesturing with her free hand as she keeps talking.`

语气可以换：不想要快语速的，把快语速那句换成 `calm, warm, natural conversational pace`。

## B-roll 视频（没有台词）

```
Vertical 9:16 candid handheld smartphone B-roll footage starting exactly from the first frame. <固定机位还是轻微手持：Locked-off phone camera with very slight natural sway, no zoom.> <动作，越简单越好，只做一次>. <如果有产品：PRODUCT LOCK: ...> Natural human anatomy, no morphing. The video is about <N> seconds long. No speech, no music, no captions, no on-screen text, <自然的环境声，比如 subtle ice clink ambient sound>.
```

例：`Her hand gently swirls the glass of iced golden drink so the ice cubes clink and shift in the sunlight, then lets go.`

## 尾帧衔接（下一段的补充句）

下一段的首帧用上一段的尾帧时，在提示词开头加一句，把「从这一帧接上」写清楚：

```
Continue seamlessly from the first frame: the action from the previous shot carries on naturally, same lighting, same room, same outfit.
```

同时 `references` 里一定要带上母图，否则人脸会漂。

## 首尾帧串联（展示过程，i2va）

首帧 = 状态 A，尾帧 = 状态 B，模型自己演中间过程。**提示词必须写完整的连续动作链**，只给两张图模型会硬切。

```
Vertical 9:16 candid iPhone front-camera selfie video, one continuous take. The same <人物描述>, in the same <场景与服装>, wearing the same <商品>. The video starts with <状态 A 的画面>, and ends with <状态 B 的画面>.

The whole video is one continuous action: <动作 1>, <动作 2>, <动作 3>, <动作 4>. Then <收尾动作>.

Her face stays the same person throughout — <写死外貌：脸型、肤色、唇形、眉形、瞳色>. Her expression shifts naturally with the action: <起始表情>, <中间表情>, <结束表情>.

CRITICAL — her hands must stay anatomically correct for the entire video: exactly five clearly separated fingers on each hand, natural finger lengths and joints, thumb on the correct side, no fused or merged fingers, no extra fingers, no hand passing through the <物体>. Both hands stay continuously connected to her arms throughout, moving as one continuous gesture, never teleporting between poses.

She speaks while <动作>, lips perfectly synced to the words, in a fast excited American accent:
"<台词>"

Locked-off static camera, no zoom, no camera movement, consistent natural <光线> throughout. No captions, no on-screen text, no background music.
```

**动作链样例（单首帧 · 摸头发介绍）**：

```
The whole video is one continuous action: while speaking she raises her right hand
up to the side of her head, runs her fingers through the curls at her temple,
slides her hand down through the length of the waves past her shoulder, lightly
fluffs and pats the curls on the opposite side, then brings both hands up to tuck
a few curls behind her ear and finishes by stroking the top of the wig once from
the crown forward so the side part stays neat.
```

**四个容易漏的点**：

1. **动作链要写到 3–5 步**，每步都是具体动词。只写一个动作，模型会把其余全跳过去。
2. **手部解剖整段都要约束**——过程镜头里手出现得多，畸形概率比静态首帧高得多。
3. **首尾帧两张都要审**，尾帧的手也一样查 5 指。
4. **HappyWan 走这个模式不能传 `references`**（首尾帧与参考素材互斥），人物一致性靠尾帧由首帧 i2i 派生 + 提示词写死外貌。
