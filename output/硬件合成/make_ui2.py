# -*- coding: utf-8 -*-
"""第二张图专用 UI：按 170×320 的屏原生分辨率排版（2 倍超采样绘制）。

第一版 UI 是 680×1280（4 倍），贴到只有 162×317 px 的屏上等于缩小 4 倍，字必糊。
这一版按屏的实际像素排版：主数值 34 px、正文 9–11 px，映射时几乎 1:1。
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 340, 640                 # 170×320 的 2 倍
BG = (4, 12, 16)
CYAN = (52, 224, 226)
YELLOW = (235, 213, 70)
WHITE = (238, 244, 246)
DIM = (146, 170, 178)
GREEN = (126, 208, 128)


def f(size, bold=False):
    p = 'C:/Windows/Fonts/consolab.ttf' if bold else 'C:/Windows/Fonts/consola.ttf'
    return ImageFont.truetype(p, size)


img = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(img)
m = 2

for i, t in enumerate(('TRIGGERING EDGE', 'OBSERVE WINDOW')):
    y = 5 + i * 31
    d.rectangle([m, y, W - m, y + 27], fill=CYAN)
    d.text((m + 6, y + 3), t, font=f(20, True), fill=(5, 22, 24))

d.text((m + 6, 92), 'p=', font=f(23, True), fill=WHITE)
d.text((m + 4, 118), '0.4388', font=f(64, True), fill=WHITE)

d.rectangle([m, 224, W - m, 272], fill=YELLOW)
d.text((m + 6, 231), 'CAUTION', font=f(28, True), fill=(24, 19, 3))

d.text((m + 6, 290), 'raw=0.8957', font=f(19), fill=CYAN)
d.text((m + 6, 321), 'RULE ID   RULE-PRECIP-01', font=f(16), fill=DIM)
d.text((m + 6, 348), 'sample 32', font=f(16), fill=DIM)

d.line([m + 4, 380, W - m - 4, 380], fill=(34, 104, 108), width=2)

d.text((m + 6, 396), 'DEVICE SELF-CHECK', font=f(16, True), fill=WHITE)
d.text((m + 6, 426), 'TEMP  27.1 C', font=f(19), fill=CYAN)
d.text((m + 6, 458), 'HUMID 38.4 %', font=f(19), fill=CYAN)
d.text((m + 6, 490), 'SENSOR BME280', font=f(19), fill=GREEN)

d.text((m + 6, 596), 'model edge-vis-20260512x', font=f(15), fill=DIM)

img.save(Path(__file__).resolve().parent / 'ui-v3.png')
print('saved ui-v3.png', img.size)
