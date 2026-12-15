# -*- coding: utf-8 -*-
"""生成 README 用的流程图与原理图。纯 PIL，无第三方依赖（除 Pillow）。"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "examples")
OUT = os.path.normpath(OUT)

BG = "#FFFFFF"
INK = "#111827"
MUTED = "#6B7280"
LINE = "#D1D5DB"

C_USER = "#2563EB"      # 用户主导
C_AI = "#7C3AED"        # AI 主导
C_OUT = "#0F766E"       # 产出物
C_GATE = "#B91C1C"      # 审核关口

def F(size, bold=False):
    p = "C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc"
    return ImageFont.truetype(p, size)

def rrect(d, box, r, fill, outline=None, width=2):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)

def arrow(d, x1, y1, x2, y2, color=LINE, width=3, head=9):
    d.line([(x1, y1), (x2, y2)], fill=color, width=width)
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    for s in (2.6, -2.6):
        d.line([(x2, y2), (x2 + head * math.cos(ang + s), y2 + head * math.sin(ang + s))],
               fill=color, width=width)

def txt(d, xy, s, font, fill=INK, anchor="la"):
    d.text(xy, s, font=font, fill=fill, anchor=anchor)


def wrap(d, s, font, maxw):
    """按字符宽度折行，中英文混排都正确。"""
    lines, cur = [], ""
    for ch in s:
        if ch == "\n":
            lines.append(cur); cur = ""; continue
        if d.textlength(cur + ch, font=font) > maxw and cur:
            lines.append(cur); cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- workflow
def workflow():
    W, H = 1400, 900
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)

    f_h1 = F(40, True)
    f_h2 = F(20)
    f_step = F(15, True)
    f_t = F(23, True)
    f_s = F(16)
    f_o = F(15)

    txt(d, (48, 46), "一条 UGC 视频是怎么生出来的", f_h1)
    txt(d, (48, 104), "蓝 = 用户拍板　紫 = AI 自动做　青 = 产出文件　红 = 必须过人的关口", f_h2, MUTED)

    steps = [
        ("0", "准备与定路线", "测通道、配密钥、决定用哪条生产路线", "progress.md", C_AI),
        ("1", "需求与台词", "定目的、受众、要说什么", "brief.md / script.md", C_USER),
        ("2", "找参考素材", "找同风格照片、构图、口语感", "ref/", C_AI),
        ("3", "做角色母图", "定妆：脸 / 穿搭 / 场景", "ref/master.png", C_AI),
        ("4", "分镜脚本", "拆成几段，每段配一句话", "shots.md", C_USER),
        ("5", "做每段首帧", "i2i 带母图，锁住脸和衣服", "frames/*.png", C_AI),
        ("6", "生成视频", "首帧 + 提示词 → 音画同步成片", "clips/*.mp4", C_AI),
        ("6", "审片核对", "逐帧查脸、查手、查产品", "review/", C_GATE),
        ("7", "剪辑成片", "拼接、调序、压缩体积", "final/ugc.mp4", C_OUT),
    ]

    bw, bh = 372, 176
    x0, y0 = 48, 168
    gap_x = (W - 2 * 48 - 3 * bw) / 2
    gap_y = 62

    boxes = []
    for i, (num, title, sub, out, c) in enumerate(steps):
        r, cidx = divmod(i, 3)
        x = x0 + cidx * (bw + gap_x)
        y = y0 + r * (bh + gap_y)
        boxes.append((x, y, x + bw, y + bh, c, num, title, sub, out))

    for (x1, y1, x2, y2, c, num, title, sub, out) in boxes:
        rrect(d, (x1, y1, x2, y2), 16, "#FFFFFF", c, 3)
        d.rounded_rectangle((x1, y1, x2, y1 + 8), radius=16, fill=c)
        d.rectangle((x1, y1 + 4, x2, y1 + 8), fill=c)
        d.ellipse((x1 + 18, y1 + 22, x1 + 58, y1 + 62), fill=c)
        txt(d, (x1 + 38, y1 + 42), num, F(20, True), "#FFFFFF", anchor="mm")
        txt(d, (x1 + 72, y1 + 30), title, f_t)
        lines = wrap(d, sub, f_s, bw - 44)
        yy = y1 + 82
        for ln in lines[:2]:
            txt(d, (x1 + 22, yy), ln, f_s, "#374151"); yy += 25
        rrect(d, (x1 + 22, y2 - 48, x2 - 22, y2 - 18), 8, "#F3F4F6")
        txt(d, (x1 + 34, y2 - 41), out, f_o, C_OUT)

    # 横向箭头：行内 0->1->2, 3->4->5, 6->7->8
    for row in range(3):
        for col in range(2):
            i = row * 3 + col
            x1 = boxes[i][2]; x2 = boxes[i + 1][0]
            y = (boxes[i][1] + boxes[i][3]) / 2
            arrow(d, x1 + 8, y, x2 - 12, y)
    # 换行箭头：2 -> 3, 5 -> 6
    for i in (2, 5):
        x = (boxes[i][0] + boxes[i][2]) / 2
        arrow(d, x, boxes[i][3] + 8, x, boxes[i + 1][1] - 14)

    im.save(os.path.join(OUT, "workflow.png"))
    print("workflow.png", im.size)


# ---------------------------------------------------------------- principle
def principle():
    W, H = 1400, 820
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)

    f_h1 = F(38, True)
    f_h2 = F(19)
    f_t = F(22, True)
    f_s = F(16)
    f_lab = F(16, True)
    f_m = F(15)

    txt(d, (48, 42), "为什么它能拍出像真人的视频", f_h1)
    txt(d, (48, 96), "一句话：视频的质量在出视频之前就已经定死了。首帧对了，后面才对。", f_h2, MUTED)

    # ---- 左：输入
    ix, iy = 48, 200
    rrect(d, (ix, iy, ix + 300, iy + 300), 16, "#F9FAFB", LINE, 2)
    txt(d, (ix + 20, iy + 18), "输入", f_t)
    rrect(d, (ix + 22, iy + 58, ix + 140, iy + 150), 10, "#FFFFFF", C_USER, 2)
    txt(d, (ix + 81, iy + 104), "真人\n照片", f_lab, INK, anchor="mm")
    align = "mm"
    txt(d, (ix + 81, iy + 175), "锁住这张脸", f_m, MUTED, anchor="mm")
    rrect(d, (ix + 160, iy + 58, ix + 278, iy + 150), 10, "#FFFFFF", C_OUT, 2)
    txt(d, (ix + 219, iy + 104), "商品\n图", f_lab, INK, anchor="mm")
    txt(d, (ix + 219, iy + 175), "锁住这个款式", f_m, MUTED, anchor="mm")
    rrect(d, (ix + 22, iy + 208, ix + 278, iy + 272), 10, "#FFFFFF", "#7C3AED", 2)
    txt(d, (ix + 150, iy + 240), "一句台词 / 一个产品卖点", f_lab, INK, anchor="mm")

    # ---- 中：母图 → 首帧
    mx = 420
    rrect(d, (mx, iy, mx + 330, iy + 300), 16, "#F5F3FF", "#7C3AED", 3)
    txt(d, (mx + 20, iy + 18), "生图（i2i 多图参考）", f_t)
    txt(d, (mx + 20, iy + 52), "参考图当输入，不是靠文字硬凑", f_m, MUTED)
    rrect(d, (mx + 24, iy + 92, mx + 306, iy + 164), 10, "#FFFFFF", "#7C3AED", 2)
    txt(d, (mx + 165, iy + 128), "母图 master.png", f_lab, INK, anchor="mm")
    arrow(d, mx + 165, iy + 168, mx + 165, iy + 198, "#7C3AED", 3)
    rrect(d, (mx + 24, iy + 202, mx + 306, iy + 278), 10, "#FFFFFF", "#B45309", 3)
    txt(d, (mx + 165, iy + 240), "首帧 frames/*.png", f_lab, "#B45309", anchor="mm")

    # ---- 右：视频
    vx = 820
    rrect(d, (vx, iy, vx + 530, iy + 300), 16, "#F0FDFA", "#0F766E", 3)
    txt(d, (vx + 20, iy + 18), "生成视频", f_t)
    txt(d, (vx + 20, iy + 52), "首帧当第一帧，模型顺着演下去", f_m, MUTED)
    # 帧条
    fx = vx + 24
    for i in range(6):
        rrect(d, (fx, iy + 96, fx + 68, iy + 186), 8, "#FFFFFF", "#0F766E", 2)
        txt(d, (fx + 34, iy + 141), f"帧{i+1}", f_m, "#0F766E", anchor="mm")
        fx += 76
    rrect(d, (vx + 24, iy + 210, vx + 506, iy + 272), 10, "#FFFFFF", "#0F766E", 2)
    txt(d, (vx + 265, iy + 241), "口播台词 + 口型 + 环境声，一次生成", f_lab, INK, anchor="mm")

    # 主链路箭头
    arrow(d, ix + 300, iy + 150, mx - 12, iy + 150, "#111827", 4)
    arrow(d, mx + 330, iy + 150, vx - 12, iy + 150, "#111827", 4)
    txt(d, ((ix + 300 + mx) / 2, iy + 118), "i2i 带入", F(15, True), MUTED, anchor="mm")
    txt(d, ((mx + 330 + vx) / 2, iy + 118), "首帧锁定", F(15, True), MUTED, anchor="mm")

    # ---- 三道保险
    gy = 560
    txt(d, (48, gy), "三道保险", F(26, True), INK)
    ins = [
        ("① 锁脸", "首帧的人脸来自参考图原图，不是重新想象出来的", "#2563EB"),
        ("② 对齐", "视频提示词逐字对齐首帧的服装和场景，模型没理由换装换景", "#7C3AED"),
        ("③ 手部约束", "生图提示词写死五指分明、手不穿过物体，畸形不会带到视频里", "#B45309"),
    ]
    iw = (W - 96 - 2 * 32) / 3
    for i, (t, s, c) in enumerate(ins):
        x = 48 + i * (iw + 32)
        rrect(d, (x, gy + 46, x + iw, gy + 176), 14, "#FFFFFF", c, 3)
        d.rounded_rectangle((x, gy + 46, x + iw, gy + 54), radius=8, fill=c)
        d.rectangle((x, gy + 50, x + iw, gy + 54), fill=c)
        txt(d, (x + 22, gy + 72), t, f_t, c)
        # 折行
        lines = wrap(d, s, f_s, iw - 44)
        yy = gy + 112
        for ln in lines:
            txt(d, (x + 22, yy), ln, f_s, "#374151"); yy += 26

    im.save(os.path.join(OUT, "principle.png"))
    print("principle.png", im.size)


if __name__ == "__main__":
    workflow()
    principle()
