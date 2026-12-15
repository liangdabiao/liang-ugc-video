# 样例产物

| 文件 | 内容 | 体积 |
|---|---|---|
| `TVC01.mp4` | 用户自带人像 + 商品图 → 真人 UGC 口播带货（案例 1） | 388 KB |
| `TVC01_firstframe.jpg` | 视频首帧（apiz gpt-image-2.6-flare i2i 产物） | 207 KB |
| `TVC01_grid12.jpg` | 成片抽 12 帧网格 | 118 KB |
| `TVC01_hands.png` | 手部放大核验图 | 396 KB |
| `TVC02.mp4` | 同一批素材 → 举着商品讲的直播式口播（案例 2） | 319 KB |
| `TVC02_firstframe.jpg` | 视频首帧（举着空发套，内衬朝镜头） | 214 KB |
| `TVC02_grid12.jpg` | 成片抽 12 帧网格 | 115 KB |
| `TVC02_hand_right.png` | 右手（举假发）放大核验图 | 513 KB |
| `TVC02_hand_left.png` | 左手（抚发丝）放大核验图 | 543 KB |
| `H3_01.mp4` | 同一批素材 → 发廊场景 + 真人大小假人头（案例 3，MiniMax-H3） | 253 KB |
| `H3_01_firstframe.jpg` | 视频首帧（小云雀 Seedream 5.5 产出，发廊场景） | 143 KB |
| `H3_01_grid12.jpg` | 成片抽 12 帧网格 | 186 KB |
| `H3_01_hands.png` | 双手放大核验图（右手搭发顶 / 左手顺发丝） | 731 KB |
| `workflow.png` | 流程图（README 用） | 100 KB |
| `principle.png` | 工作原理图（README 用） | 102 KB |

视频已压到 400 KB 以内，可直接在 GitHub 上预览。压缩脚本：[`../scripts/compress.py`](../scripts/compress.py)。流程图与原理图由 [`../scripts/make_readme_figures.py`](../scripts/make_readme_figures.py) 生成（`python scripts/make_readme_figures.py`）。

## `TVC01.mp4`

用户提供一张模特照片（`model_wearing.png`）和一张商品照片（`product.jpg`），产出一条 6 秒竖版带货口播视频。

链路：

1. **生图** — apiz `gpt-image-2.6-flare`，两张参考图（模特 + 商品）做 i2i，9:16 / 1K / high，30 积分
2. **视频** — HappyWan 单首帧，480p / 9:16 / 6 秒 / 带音轨，157.38 积分

![12 帧网格](TVC01_grid12.jpg)

12 帧全程同一张脸、同一件奶白针织衫、同一顶深栗色侧分大卷假发、同一个咖啡店场景，无换装无换景。动作链完整：抬手 → 鬓角捋发 → 顺肩 → 拨另一侧 → 别耳后 → 头顶往前抚 → 双手落回。

台词：`Okay, look at these curls. I cannot stop touching them. Link in my bio.`

![手部放大](TVC01_hands.png)

手部放大核验：五指分明、互不粘连、关节正常、无穿模。

完整参数、命令与审片清单见 [`../cases/case-01-user-assets-ugc.md`](../cases/case-01-user-assets-ugc.md)。

## `TVC02.mp4`

同一批素材，换一种内容形态：她一手举起假发商品、像直播间一样对着镜头讲。头上戴一顶同款，手里举一顶空发套。

链路：

1. **生图** — apiz `gpt-image-2.6-flare`，两张参考图做 i2i，商品图里的假人脸在提示词里隔离掉，30 积分
2. **视频** — HappyWan 单首帧，480p / 9:16 / 6 秒 / 带音轨，157.38 积分

![12 帧网格](TVC02_grid12.jpg)

12 帧同脸同装同景；手里的空发套全程深色蕾丝内衬朝镜头，无假人头、无脸；商品颜色、光泽、卷度、发长全程不变。

台词：`Okay look at this wig — look at these waves, they are so natural. I am literally wearing it right now. Link in my bio.`

![右手放大](TVC02_hand_right.png)

右手（举起假发）放大核验：五指分明、握姿自然，指节清晰，甲面完整，无多指粘连。

![左手放大](TVC02_hand_left.png)

左手（抚过发丝）放大核验：五指张开、拇指在正确一侧、指尖贴发丝、无穿模，**手腕连着前臂和奶白袖口**，从画面左下角进入、原路退出。

**双手分工是这条的关键**：右手全程抓假发上缘不松手，左手 3.8s 进画抚过发丝、4.8s 退出，全程只有这两只手，没有漂浮手、没有角色对调。

完整参数、命令与审片清单见 [`../cases/case-02-live-commerce-product-pitch.md`](../cases/case-02-live-commerce-product-pitch.md)。

## `H3_01.mp4`

同一批素材，换成发廊场景，第一次跑通默认模型 **MiniMax-H3**。假人模特头按商品图原样保留，但按真人大小立在支架上，她坐在旁边，右手搭在假发头顶，左手抬起示意并顺过发丝。

链路：

1. **生图** — 小云雀 CLI `Seedream 5.5`，两张参考图做 i2i（apiz / 即梦余额不足时的备用通道），约 4 积分
2. **视频** — MiniMax-H3 单首帧，480p / 9:16 / 6 秒 / 带音轨 / 开 Context IR，49.66 积分

![12 帧网格](H3_01_grid12.jpg)

12 帧同脸同装同场景；假人头始终真人大小；右手全程搭在发顶，左手从画面左下角进入、连着手腕和前臂与奶白袖口，抚过发丝后原路退出，全程只有两只手。

台词：`Look at these waves — so natural! This is the exact wig on my mannequin head. Link in my bio.`

![双手放大](H3_01_hands.png)

完整参数、命令与审片清单见 [`../cases/case-03-salon-mannequin-h3.md`](../cases/case-03-salon-mannequin-h3.md)。
