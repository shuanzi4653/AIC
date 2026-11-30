# -*- coding: utf-8 -*-
"""第三张实拍：背景提纯到纯白，再补成海报图位需要的 2.37:1（设备完整、不裁切）。

这张是近正方形（1047×955），屏在上、板子在下。海报图位 900×380 是 2.37:1，
直接 cover 会切掉屏顶或 ESP32，所以改成「补白」而不是裁切：
设备保持原像素，居中放进 2263×955 的白画布。
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
SRC = HERE / 'src-board3.jpg'
OUT = HERE / '硬件实拍3-海报位.jpg'
OUT_BIG = HERE / '硬件实拍3-方形.jpg'
RATIO = 2.37


def main():
    im = Image.open(SRC).convert('RGB')
    W, H = im.size
    a = np.array(im).astype(np.int16)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = (mx - mn) / np.maximum(mx, 1)

    # 设备：高饱和（绿板/蓝屏/红钮/紫板）或很暗（黑芯片）
    dev = ((sat > 0.17) | (mx < 150)).astype(np.uint8) * 255
    m = Image.fromarray(dev)
    m = m.filter(ImageFilter.MaxFilter(9))
    m = m.filter(ImageFilter.MinFilter(9))
    m = m.filter(ImageFilter.MaxFilter(5))
    m = m.filter(ImageFilter.GaussianBlur(2.0))
    alpha = np.clip((np.array(m).astype(np.float32) / 255.0 - 0.45) / 0.25, 0, 1)[:, :, None]

    out = (a.astype(np.float32) * alpha + 255.0 * (1 - alpha)).astype(np.uint8)

    # 掩膜内残留的灰背景（板子与屏之间、板子外沿）再清一遍
    fr, fg, fb = out[:, :, 0].astype(int), out[:, :, 1].astype(int), out[:, :, 2].astype(int)
    fmx = np.maximum(np.maximum(fr, fg), fb)
    fmn = np.minimum(np.minimum(fr, fg), fb)
    fsat = (fmx - fmn) / np.maximum(fmx, 1)
    grey = (fsat < 0.075) & (fmx > 186)
    out[grey] = (255, 255, 255)

    # 板子上方、屏左右两侧仍是桌面/手（偏暖、低饱和），按位置再清一遍
    yy = np.arange(H)[:, None]
    above = (yy < 205) & ((np.arange(W)[None, :] < 470) | (np.arange(W)[None, :] > 726))
    out[above & (fmx > 175)] = (255, 255, 255)
    # 四边各 4px 抹白，避免原图边缘暗角撑大包围盒
    for sl in ((slice(0, 4), slice(None)), (slice(H - 4, H), slice(None)),
               (slice(None), slice(0, 4)), (slice(None), slice(W - 4, W))):
        out[sl] = (255, 255, 255)

    clean = Image.fromarray(out)
    clean.save(OUT_BIG, quality=95, subsampling=1)

    # 设备实际范围（去掉四周空白）
    nz = np.where(np.array(clean.convert('L')) < 248)
    y0, y1 = nz[0].min(), nz[0].max()
    x0, x1 = nz[1].min(), nz[1].max()
    print('device bbox', x0, y0, x1, y1, 'size', x1 - x0, y1 - y0)

    dev_img = clean.crop((x0, y0, x1 + 1, y1 + 1))
    dw, dh = dev_img.size

    # 2.37:1 画布：设备占高 108%（底部轻微溢出），否则在 900×380 的框里会显得太小
    OVER = 1.02
    canvas_h = int(dh / OVER)
    canvas_w = int(canvas_h * RATIO)
    if canvas_w < dw + 20:
        canvas_w = dw + 20
        canvas_h = int(canvas_w / RATIO)
    canvas = Image.new('RGB', (canvas_w, canvas_h), (255, 255, 255))
    # 顶部对齐（不切屏顶的金手指），溢出留在底部，切掉的是 ESP32 下沿
    canvas.paste(dev_img, ((canvas_w - dw) // 2 + 12, 0))

    canvas = canvas.resize((int(canvas_w * 1.5), int(canvas_h * 1.5)), Image.LANCZOS)
    canvas.save(OUT, quality=95, subsampling=1)
    print('poster slot', canvas.size, 'ratio %.2f' % (canvas.width / canvas.height))


if __name__ == '__main__':
    main()
