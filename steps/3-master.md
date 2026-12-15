# 第 3 步：角色母图

**跟用户说**：用上一步的提示词生成这条片子的主角。会出 2 到 3 张，你挑一张最真实自然的当「母图」，后面所有镜头里的人都从这张图来。

**先问一句**：用户有没有想用的真人照片？有就直接用他的照片当母图——真人照片比 AI 生成的更真实，也省掉生图。没有再用生图通道生成。

## 1. 先定调整

照着参考图原样反推出来的人，会带着原图的道具、衣服和背景。生成前跟用户过一遍下面几项，按他的人设和视频场景决定改不改，并给出你的建议：

- **人物**：要不要改年龄感、发型、妆容？
- **动作和道具**：原图在化妆、拿着东西的，一般改成双手放下、睁眼对着镜头说话的样子。
- **穿搭**：原图看不到衣服的一定要补。按人设补一件日常衣服。
- **场景**：换成视频里的场景，比如冲饮放在厨房、护肤放在浴室、App 放在书桌前。保留原图的光线方向和一两样有特色的物件（百叶窗、天花板、绿植这类），真实感就还在。
- **换脸**：建议一定做。风格一致，但五官换成一张新的脸，不要和参考图里的人长得一样。

具体写法见 `templates/prompts.md` 的「母图调整」。改好的完整提示词存成 `ref/master_prompt.txt`。

一条视频有几个人物，就做几张母图，分别命名，比如 `master_a.png`、`master_b.png`。

## 2. 生成（路线 A：生图通道）

生图两个通道都可以，质量优先用 apiz，成本优先用即梦。完整参数见 [`../references/image-backends.md`](../references/image-backends.md)。

**apiz `gpt-image-2.6-flare`**（约 30 积分/张，多图参考稳）：

```bash
python <skill>/scripts/gen_image_apiz.py \
  --prompt-file ref/master_prompt.txt \
  --aspect-ratio 9:16 --size 1K --quality high \
  -o ref/master.png
```

**即梦 Seedream 5.5**（约 4 积分/张，出图快）：

```bash
python <skill>/scripts/gen_image_jimeng.py \
  --prompt-file ref/master_prompt.txt \
  -n 3 \
  --ratio 9:16 --resolution 1.5K \
  -o ref/master.png
```

母图是纯文字生成（不传参考图），这样出来的才是一张新的脸。用即梦时会存成 `master_1.png` 到 `master_3.png`，每张约 4 即梦积分，出 3 张约 12 积分。提交前告诉用户这个数。

**也可以手动**：把 `ref/master_prompt.txt` 给用户，让他去即梦网页版或 apiz 网页端生成 2 到 3 张，提醒他选竖版 9:16。生成好的图放进 `ref/`。

几张图并排给用户看，说一下你觉得哪张最自然、为什么。用户选定后复制成 `ref/master.png`。

## 3. 路线 B：用用户自己的照片当母图

母图直接用用户自己的照片：

- 让用户发一张自己的手机自拍照（正脸、睁眼、光线自然），存成 `ref/master.png`。
- 这张照片在第 6 步会同时作为 `first_frame`（起始画面）和 `reference_image`（身份锚点）传给视频模型，模型会照着它保持人脸一致。
- 竖版最好；横版也能用，模型会自己适配，但构图可能不是你想要的。

如果用户连一张合适的照片都没有，退一步：先用纯文生视频生成一段「母片」，把它的尾帧当母图用（见 `steps/5-frames.md` 的尾帧串联）。

## 4. 产品图（画面里有产品才需要）

让用户准备一张白底图，或者包装文字清楚的照片，存成 `ref/product.png`。包装正反面都重要的，两面都要。检查：文字清楚、没有镜像、颜色准确。

**商品图里有假人模特头的话，在第 5 步的 i2i 提示词里把假人脸隔离开**，不用先修图。否则模型会把假人的脸一起搬进结果（产品上会长出一张脸）。写法：

```
Use <Picture 2> as the product she is holding. IMPORTANT — <Picture 2> shows the
product displayed on a mannequin head. Use <Picture 2> ONLY for the product itself:
the identical color, the identical texture, the identical size and proportions. The
product must be a COMPLETELY EMPTY <品类> with NO mannequin head, NO mannequin face,
NO face of any kind anywhere on or inside it — only <只保留的部分> visible.
```

结尾补一句 `No mannequin head. No face on the product. No face on any object.`

提示词隔离失败时，再用 apiz 的编辑能力做一张去掉人脸的干净版本：

```bash
python <skill>/scripts/gen_image_apiz.py \
  --prompt-file prompts/product_clean.txt \
  -r ref/product_raw.png \
  -o ref/product.png --aspect-ratio 9:16 --size 1K --quality high
```

没有现成产品图的话，用生图通道生成一张干净的棚拍产品图：

```bash
python <skill>/scripts/gen_image_jimeng.py \
  --prompt-file ref/product_prompt.txt \
  --ratio 1:1 --resolution 1.5K \
  -o ref/product.png
```

## 避坑清单

- [ ] 皮肤有自然纹理和小瑕疵，没有磨皮感，没有油光。
- [ ] 表情放松中性，眼睛睁开，露出全脸。后面的表情都从这张图演变，母图本身不要大笑也不要皱眉。
- [ ] 衣服穿好了。
- [ ] 人物和参考图里的人长得不一样（路线 B 用用户自己的照片就跳过这条）。
- [ ] 画面里没有文字、水印、手机界面。
- [ ] 提示词在 5000 字符以内。
- [ ] `my-rules.md` 里第 3 步的规则逐条过了一遍。

用户选定母图后，更新 `progress.md`，进入第 4 步。
