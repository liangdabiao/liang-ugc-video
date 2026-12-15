# 提示词模板

`<尖括号>` 里的内容换成用户自己的。人称（she / he）、口音、场景都按用户的人设改。每个模板后面附一个例子，例子来自作者做过的一条芒果味电解质冲饮视频，只用来说明写法。

**三条硬约束**：

1. **即梦生图提示词不超过 5000 字符**（建议 2000 内）。给视频模型的提示词没有这个限制。
2. **编号约定**：第 5 步即梦生图的参考图按 `-r` 传入顺序编号——`<Picture 1>` = 母图（人物），`<Picture 2>` = 产品图。第 6 步视频的参考图按 `references` 数组顺序编号——图片1 = 母图，图片2 = 产品图；首帧和尾帧排在参考图后面，用「首帧」「尾帧」称呼，不要用编号。
3. **提示词里的服装和场景必须和首帧一致。** 首帧穿了灰 T 恤，提示词就不能写针织衫；首帧是白厨房，提示词就不能写木色橱柜。两者打架时，视频会在一两秒后硬切——人物换衣服、背景换房间，断得很明显。对不上就先改提示词，别指望模型自己调和。

## 母图调整

在第 2 步反推出来的提示词基础上改，不要整段重写。改法是**直接替换原提示词里对应的句子**，不是在末尾追加一句「请修改」：

- **动作和道具**：把描述手里拿着东西、正在做某事的句子，换成：
  `<her/his> arms and hands stay relaxed below the lower edge of the frame so nothing covers the face, looking directly into the lens with a relaxed, mid-sentence conversational expression, lips slightly parted as if casually talking to a friend.`
- **穿搭**：在描述人物的段落里加一句：
  `<She/He> wears <一件和人设相符的日常衣服，写清颜色、材质、版型>.`
  例：`She wears a simple pale cream ribbed cotton tank top sitting naturally across her collarbone.`
- **场景**：把背景描述换成视频场景，保留原图的光线方向和一两样特色物件：
  `Behind <her/him>, <保留的物件，比如 bright window light through white horizontal blinds>; <新场景的描述，比如 the soft-focus edge of a lived-in home kitchen corner with plain white cabinets and a small potted plant>.`
- **换脸**：把五官描述改成另一组特征（换脸型、眉形、眼睛颜色、发色深浅），同时删掉任何会让人联想到原图本人的细节。生成母图时只用文字（`t2i`），不传参考图。

最后确认提示词结尾是 `Final image in vertical 9:16 format.`

## 首帧（即梦 i2i，多图参考）

### A-roll 首帧（参考图：`<Picture 1>` = 母图，`<Picture 2>` = 产品图）

```
Use <Picture 1> as the exact same <woman/man> — identical face, eye color, eyebrows, skin texture, hair, and outfit. Use <Picture 2> as the exact same product — identical shape, colors, and un-mirrored packaging text. Change only: <这一段的动作和手里的东西>, <景别，比如 medium close-up from chest up>, <场景细节>. Candid iPhone front-camera photo, natural light, realistic skin texture, eyes open and looking at the lens, relaxed neutral expression. Only one hand visible; the other arm is out of frame holding the phone. No text, no captions, no watermark. Vertical 9:16.
```

例：`Change only: she lifts an open, unbranded glass jar of sea moss gel at chest height, about 20 cm from her face, in the same sunlit kitchen with white blinds.`

**注意**：用 `<Picture 1>` 这样的显式引用，不要只写「the first reference image」——即梦对 `<Picture N>` 的识别最稳。

### 手部约束（首帧里有手就一定要加）

生图模型画手最容易翻车（指头粘连、多一根、手指穿过产品）。**首帧手畸形，视频模型救不回来**——它只会照着错的手继续生成错的手，还会越动越离谱。所以手部约束必须写在生图提示词里。

在首帧提示词末尾追加这段：

```
HAND CORRECTNESS — critical: the visible hand must be anatomically correct: exactly five fingers, clearly separated from each other, natural finger lengths and joints, thumb on the correct side, correct number of knuckles, wrist bending naturally, no fused or merged fingers, no extra fingers, no missing fingers, no twisted fingers, and the hand does not pass through the hair or the product. The whole hand is fully visible and unobstructed, held slightly away from the camera so the fingers are in focus and readable.
```

配套三条做法：

1. **写清握持部位**：`gripping the top edge of the wig cap with one hand`，别只说 `holding it`。
2. **让手离镜头远一点**：`held slightly away from the camera`，指头有空间就不会糊成一团。
3. **一次多出几张**：`-n 3`，并排给用户挑。手是概率问题，重抽比重写提示词快。

参考实例见 `cases/case-01-happywan-wig.md`。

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
