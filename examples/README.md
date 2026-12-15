# 样例产物

| 文件 | 内容 | 体积 |
|---|---|---|
| `TVC01.mp4` | 用户自带人像 + 商品图 → 真人 UGC 口播带货（案例 1） | 397 KB |
| `TVC01_firstframe.jpg` | 视频首帧（apiz gpt-image-2.6-flare i2i 产物） | 207 KB |
| `TVC01_grid12.jpg` | 成片抽 12 帧网格 | 118 KB |
| `TVC01_hands.png` | 手部放大核验图 | 396 KB |
| `workflow.png` | 8 步流程图（README 用） | 92 KB |
| `principle.png` | 工作原理图（README 用） | 103 KB |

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
