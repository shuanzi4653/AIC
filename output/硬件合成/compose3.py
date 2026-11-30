# -*- coding: utf-8 -*-
"""第二张实拍：左转 90° → 贴屏 → 背景纯白（保留洞洞板）。

照片 src-board2.jpg 是竖构图（861×1920），屏横放、金手指在右。
左转 90°（逆时针）后屏变竖、金手指转到底部排针的反面，内容正贴即正立。
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

HERE = Path(__file__).resolve().parent
SRC = HERE / 'src-board2.jpg'
UI = HERE / 'ui-v4.png'

# 旋转 90° 后（1920×861）屏幕显示区四角：左上、右上、右下、左下
QUAD = [(794, 94), (950, 94), (950, 405), (794, 405)]

# 设备区（旋转后坐标）：洞洞板 + 伸出的屏
RECTS = [(496, 218, 1244, 802), (778, 26, 1014, 572)]


def perspective_coeffs(src, dst):
    A, b = [], []
    for (xs, ys), (xd, yd) in zip(src, dst):
        A.append([xd, yd, 1, 0, 0, 0, -xs * xd, -xs * yd]); b.append(xs)
        A.append([0, 0, 0, xd, yd, 1, -ys * xd, -ys * yd]); b.append(ys)
    return tuple(np.linalg.solve(np.array(A, float), np.array(b, float)))


def device_alpha(w, h):
    """设备掩膜：矩形并集，外扩几像素 + 羽化。矩形内一个像素都不动。"""
    m = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(m)
    for x0, y0, x1, y1 in RECTS:
        d.rounded_rectangle([x0, y0, x1, y1], radius=6, fill=255)
    m = m.filter(ImageFilter.MaxFilter(3))
    m = m.filter(ImageFilter.GaussianBlur(1.4))
    a = np.array(m).astype(np.float32) / 255.0
    a = np.clip((a - 0.55) / 0.2, 0, 1)
    return a[:, :, None]


def main():
    raw = Image.open(SRC).convert('RGB')
    rot = raw.transpose(Image.ROTATE_90)          # 左转 90°
    W, H = rot.size
    print('rotated', rot.size)

    # 1) 背景纯白
    arr = np.array(rot).astype(np.float32)
    alpha = device_alpha(W, H)
    out = (arr * alpha + 255.0 * (1 - alpha)).astype(np.uint8)

    # 掩膜内残留的灰（板边阴影）
    r, g, b = out[:, :, 0].astype(int), out[:, :, 1].astype(int), out[:, :, 2].astype(int)
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = (mx - mn) / np.maximum(mx, 1)
    scr = Image.new('L', (W, H), 0)
    ImageDraw.Draw(scr).polygon([(QUAD[0][0] - 40, QUAD[0][1] - 40), (QUAD[1][0] + 40, QUAD[1][1] - 40),
                                 (QUAD[2][0] + 40, QUAD[2][1] + 40), (QUAD[3][0] - 40, QUAD[3][1] + 40)], fill=255)
    near = np.array(scr) > 0
    grey = (sat < 0.13) & (mx > 186) & (~near)
    out[grey] = (255, 255, 255)
    board = Image.fromarray(out)

    # 2) 贴屏
    ui = Image.open(UI).convert('RGB')
    w, h = ui.size
    coeffs = perspective_coeffs([(0, 0), (w, 0), (w, h), (0, h)], QUAD)
    warped = ui.transform(board.size, Image.PERSPECTIVE, coeffs, Image.BICUBIC)
    warped = ImageEnhance.Brightness(warped).enhance(1.14)
    warped = ImageEnhance.Contrast(warped).enhance(1.12)
    warped = ImageEnhance.Sharpness(warped).enhance(1.2)
    warped = warped.filter(ImageFilter.UnsharpMask(radius=1.2, percent=95, threshold=2))

    mask = Image.new('L', board.size, 0)
    ImageDraw.Draw(mask).polygon(QUAD, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(0.7))
    final = Image.composite(warped, board, mask)

    final.save(HERE / '硬件实拍2-横版-完整.jpg', quality=95, subsampling=1)
    print('full', final.size)

    # 3) 裁切
    bbox = (446, 16, 1252, 812)
    for ratio, name in ((16 / 9, '硬件实拍2-横版-16x9.jpg'), (3 / 2, '硬件实拍2-横版-3x2.jpg')):
        cx = (bbox[0] + bbox[2]) // 2
        cy = (bbox[1] + bbox[3]) // 2
        hh = (bbox[3] - bbox[1]) + 40
        ww = int(hh * ratio)
        if ww > final.width:
            ww = final.width; hh = int(ww / ratio)
        x0 = max(0, min(final.width - ww, cx - ww // 2))
        y0 = max(0, min(final.height - hh, cy - hh // 2))
        final.crop((x0, y0, x0 + ww, y0 + hh)).save(HERE / name, quality=95, subsampling=1)
        print(name, (ww, hh))


if __name__ == '__main__':
    main()
