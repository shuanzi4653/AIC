# -*- coding: utf-8 -*-
"""按图二重建 1.9 寸屏的界面（170×320 逻辑，4 倍绘制）。

配色与版式照图二「推理终端」：青底黑字两行抬头、特大 p 值、黄底 CAUTION、
raw / RULE / sample、分隔线、DEVICE SELF-CHECK 四行、model 串号。
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 170 * 4, 320 * 4          # 680 × 1280
BG = (5, 14, 18)
CYAN = (47, 216, 216)
YELLOW = (230, 210, 75)
WHITE = (232, 238, 240)
DIM = (150, 172, 178)

FONTS = [
    'C:/Windows/Fonts/consola.ttf',
    'C:/Windows/Fonts/consolab.ttf',
    'C:/Windows/Fonts/cour.ttf',
]


def font(size, bold=False):
    path = 'C:/Windows/Fonts/consolab.ttf' if bold else 'C:/Windows/Fonts/consola.ttf'
    for p in (path, *FONTS):
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default()


def main():
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    m = 12                              # 左右边距（4 倍）

    # 顶部两行：青底黑字
    for i, text in enumerate(('TRIGGERING EDGE', 'OBSERVE WINDOW')):
        y = 34 + i * 66
        d.rectangle([m, y, W - m, y + 54], fill=CYAN)
        d.text((m + 10, y + 5), text, font=font(42, True), fill=(6, 20, 22))

    # p= 与主数值
    d.text((m + 8, 236), 'p=', font=font(48, True), fill=WHITE)
    d.text((m + 6, 288), '0.4388', font=font(118, True), fill=WHITE)

    # CAUTION 黄条
    d.rectangle([m, 500, W - m, 603], fill=YELLOW)
    d.text((m + 10, 515), 'CAUTION', font=font(58, True), fill=(20, 16, 4))

    # raw / RULE / sample
    d.text((m + 8, 638), 'raw=0.8957', font=font(38), fill=CYAN)
    d.text((m + 8, 700), 'RULE ID   RULE-PRECIP-01', font=font(33), fill=DIM)
    d.text((m + 8, 752), 'sample 32', font=font(33), fill=DIM)

    # 分隔线
    d.line([m, 810, W - m, 810], fill=(30, 96, 100), width=3)

    # 自检四行
    d.text((m + 8, 838), 'DEVICE SELF-CHECK', font=font(33, True), fill=WHITE)
    d.text((m + 8, 902), 'TEMP  27.1 C', font=font(38), fill=CYAN)
    d.text((m + 8, 966), 'HUMID 38.4 %', font=font(38), fill=CYAN)
    d.text((m + 8, 1030), 'SENSOR BME280', font=font(38), fill=(120, 200, 120))

    # 底部 model 串
    d.text((m + 8, 1190), 'model edge-vis-20260512x', font=font(30), fill=DIM)

    out = Path(__file__).resolve().parent / 'ui-raw.png'
    img.save(out)
    print('saved', out, img.size)


if __name__ == '__main__':
    main()
