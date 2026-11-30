# -*- coding: utf-8 -*-
"""把屏界面贴到实拍照片的屏幕上，再整图顺时针旋转 90°，输出 jpg。

几何：源图（UI）四角 → 照片里屏幕四点，做一次透视映射。
    UI 竖版（680×1280）先逆时针转 90°（顶部转到左侧），
    因为照片里这块屏是横放的、金手指在右（即屏幕的下沿），
    整图顺时针转 90° 之后内容才正立。
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

HERE = Path(__file__).resolve().parent
SRC = HERE / 'src-board.jpg'
UI = HERE / 'ui-raw.png'
OUT_JPG = HERE / '硬件-合成-横版.jpg'
OUT_RAW = HERE / 'step-screen-on.jpg'          # 贴屏后、旋转前
OUT_UI90 = HERE / 'ui-rot90.png'

# 照片（src-board.jpg，1832×4096）里屏幕有效区的四角：左上、右上、右下、左下
# 由 crop(700,1450) + 局部测量得到；内缩 3 px 避开金属边框
QUAD = [(981, 1682), (1685, 1689), (1685, 2021), (981, 2014)]


def perspective_coeffs(src, dst):
    """求 PIL PERSPECTIVE 需要的 8 个系数：把 dst 坐标映回 src 坐标。"""
    A, b = [], []
    for (xs, ys), (xd, yd) in zip(src, dst):
        A.append([xd, yd, 1, 0, 0, 0, -xs * xd, -xs * yd]); b.append(xs)
        A.append([0, 0, 0, xd, yd, 1, -ys * xd, -ys * yd]); b.append(ys)
    res = np.linalg.solve(np.array(A, dtype=float), np.array(b, dtype=float))
    return tuple(res)


def main():
    board = Image.open(SRC).convert('RGB')
    ui = Image.open(UI).convert('RGB')

    # 1) UI 逆时针 90°：竖版 → 横躺（顶部朝左）
    ui90 = ui.transpose(Image.ROTATE_90)      # PIL 的 ROTATE_90 是逆时针
    ui90.save(OUT_UI90)
    w, h = ui90.size

    # 2) 透视映射到照片坐标
    src = [(0, 0), (w, 0), (w, h), (0, h)]
    coeffs = perspective_coeffs(src, QUAD)
    warped = ui90.transform(board.size, Image.PERSPECTIVE, coeffs, Image.BICUBIC)

    # 3) 掩膜：同一变换下取四边形内部
    mask = Image.new('L', board.size, 0)
    ImageDraw.Draw(mask).polygon(QUAD, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(1.2))

    # 4) 屏面质感：压一点亮度、抬一点黑位、加斜向玻璃反光与边缘内阴影
    warped = ImageEnhance.Brightness(warped).enhance(0.93)
    warped = ImageEnhance.Color(warped).enhance(0.96)
    warped = Image.blend(warped, Image.new('RGB', board.size, (26, 30, 34)), 0.06)

    # 斜向高光带（模拟白墙在玻璃上的反光）
    base = Image.new('L', board.size, 0)
    bd = ImageDraw.Draw(base)
    bd.polygon(QUAD, fill=255)
    quad_mask = base.filter(ImageFilter.GaussianBlur(1.0))
    sheen = Image.new('L', board.size, 0)
    sd = ImageDraw.Draw(sheen)
    x0, y0 = QUAD[0]
    x1, y1 = QUAD[2]
    for i in range(70):
        alpha = int(46 * (1 - abs(i - 18) / 40))
        if alpha <= 0:
            continue
        sd.line([(x0 - 120 + i * 6, y0 - 40 + i * 9), (x1 + 40 + i * 6, y1 - 260 + i * 9)],
                fill=max(0, alpha), width=8)
    sheen = sheen.filter(ImageFilter.GaussianBlur(18))
    warped = Image.composite(Image.new('RGB', board.size, (255, 255, 255)), warped,
                             sheen.point(lambda v: int(v * quad_mask.getpixel((0, 0)) / 255 if False else v * 0.5)))

    # 边缘内阴影：屏玻璃与金属框交界压暗
    edge = Image.new('L', board.size, 0)
    ed = ImageDraw.Draw(edge)
    ed.polygon(QUAD, fill=0, outline=255, width=7)
    edge = edge.filter(ImageFilter.GaussianBlur(3))
    warped = Image.composite(Image.new('RGB', board.size, (4, 6, 8)), warped, edge.point(lambda v: int(v * 0.55)))

    out = Image.composite(warped, board, mask)
    out.save(OUT_RAW, quality=95)

    # 5) 整图顺时针 90°，让屏变竖、内容正立
    final = out.transpose(Image.ROTATE_270)   # ROTATE_270 = 顺时针 90°
    final.save(OUT_JPG, quality=94, subsampling=1)
    print('screen-on', out.size, '→ final', final.size)
    print('saved', OUT_JPG)


if __name__ == '__main__':
    main()
