# -*- coding: utf-8 -*-
"""重做版：屏界面重新排版（无边距、层次分明），四角按实测对齐，背景转纯白。

关键修正
--------
旧版 QUAD 宽 704 / 高 338，实际显示区只有 583 × 282 —— 内容被放大后溢出到银框上，
看上去就是「没对齐」。这次四点按 1.5 倍网格图逐角读出：
    LT (979,1679)  RT (1562,1683)  RB (1559,1961)  LB (977,1959)
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
SRC = HERE / 'src-board.jpg'
UI = HERE / 'ui-v2.png'

QUAD = [(963, 1671), (1655, 1673), (1652, 2015), (961, 2013)]

W, H = 680, 1280                     # UI 画布（170×320 的 4 倍）
BG = (4, 12, 16)
CYAN = (52, 224, 226)
YELLOW = (235, 213, 70)
WHITE = (238, 244, 246)
DIM = (146, 170, 178)
GREEN = (126, 208, 128)


def font(size, bold=False):
    path = 'C:/Windows/Fonts/consolab.ttf' if bold else 'C:/Windows/Fonts/consola.ttf'
    return ImageFont.truetype(path, size)


def build_ui():
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    m = 4                                   # 只留 4px，让色条几乎顶到屏边

    # 顶部两条：整宽青条，黑字
    for i, text in enumerate(('TRIGGERING EDGE', 'OBSERVE WINDOW')):
        y = 10 + i * 62
        d.rectangle([m, y, W - m, y + 54], fill=CYAN)
        d.text((m + 12, y + 6), text, font=font(40, True), fill=(5, 22, 24))

    # p= 主数值
    d.text((m + 12, 186), 'p=', font=font(46, True), fill=WHITE)
    d.text((m + 8, 240), '0.4388', font=font(124, True), fill=WHITE)

    # CAUTION 黄条
    d.rectangle([m, 452, W - m, 548], fill=YELLOW)
    d.text((m + 12, 466), 'CAUTION', font=font(56, True), fill=(24, 19, 3))

    # 依据三行
    d.text((m + 12, 584), 'raw=0.8957', font=font(38), fill=CYAN)
    d.text((m + 12, 646), 'RULE ID   RULE-PRECIP-01', font=font(32), fill=DIM)
    d.text((m + 12, 700), 'sample 32', font=font(32), fill=DIM)

    # 分隔线
    d.line([m + 6, 762, W - m - 6, 762], fill=(34, 104, 108), width=3)

    # 自检
    d.text((m + 12, 792), 'DEVICE SELF-CHECK', font=font(32, True), fill=WHITE)
    d.text((m + 12, 852), 'TEMP  27.1 C', font=font(38), fill=CYAN)
    d.text((m + 12, 916), 'HUMID 38.4 %', font=font(38), fill=CYAN)
    d.text((m + 12, 980), 'SENSOR BME280', font=font(38), fill=GREEN)

    # 底部型号
    d.text((m + 12, 1238), 'model edge-vis-20260512x', font=font(30), fill=DIM)

    # 发光：把亮部copy 一层模糊后叠加，模拟 TFT 背光扩散
    glow = img.filter(ImageFilter.GaussianBlur(7))
    img = Image.blend(img, glow, 0.22)
    img.save(UI)
    return img


def perspective_coeffs(src, dst):
    A, b = [], []
    for (xs, ys), (xd, yd) in zip(src, dst):
        A.append([xd, yd, 1, 0, 0, 0, -xs * xd, -xs * yd]); b.append(xs)
        A.append([0, 0, 0, xd, yd, 1, -ys * xd, -ys * yd]); b.append(ys)
    return tuple(np.linalg.solve(np.array(A, float), np.array(b, float)))


def white_out_background(rgb):
    """背景转纯白：先用形态学做出「设备粗掩膜」，掩膜外一律 255，掩膜内一个像素都不动。

    为什么不用逐像素判墙：板子的洞洞孔、白丝印、银框、投影过渡，全是「低饱和 + 中高亮度」，
    逐像素判断必然把板子啃出白块（上一版就是这样把左下角挖掉一块）。
    """
    from PIL import ImageFilter

    a = rgb
    h, w, _ = a.shape

    # 1/3 下采样做掩膜：分辨率再低，导线环内外会被膨胀连成一片
    small = Image.fromarray(a).resize((w // 3, h // 3), Image.BILINEAR)
    sa = np.array(small).astype(int)
    sr, sg, sb = sa[:, :, 0], sa[:, :, 1], sa[:, :, 2]
    smx = np.maximum(np.maximum(sr, sg), sb)
    smn = np.minimum(np.minimum(sr, sg), sb)
    ssat = (smx - smn) / np.maximum(smx, 1)

    device = ((ssat > 0.14) | (smx < 152)).astype(np.uint8) * 255
    m = Image.fromarray(device)
    m = m.filter(ImageFilter.MaxFilter(7))       # 膨胀
    m = m.filter(ImageFilter.MinFilter(7))       # 腐蚀（闭运算填孔）
    m = m.filter(ImageFilter.MaxFilter(3))       # 只外扩 1 px
    m = m.filter(ImageFilter.GaussianBlur(1.2))

    alpha = np.array(m.resize((w, h), Image.BILINEAR)).astype(np.float32) / 255.0
    alpha = np.clip((alpha - 0.48) / 0.22, 0, 1)          # 收缩过渡带，只留 1–2 px 羽化
    alpha = alpha[:, :, None]

    out = (a.astype(np.float32) * alpha + 255.0 * (1 - alpha)).astype(np.uint8)

    # 掩膜内残留的「灰墙小块」再清一遍：中高亮度 + 极低饱和，且离屏幕足够远
    fr, fg, fb = out[:, :, 0].astype(int), out[:, :, 1].astype(int), out[:, :, 2].astype(int)
    fmx = np.maximum(np.maximum(fr, fg), fb)
    fmn = np.minimum(np.minimum(fr, fg), fb)
    fsat = (fmx - fmn) / np.maximum(fmx, 1)

    scr = Image.new('L', (w, h), 0)
    sd2 = ImageDraw.Draw(scr)
    pad = 46
    sd2.polygon([(QUAD[0][0] - pad, QUAD[0][1] - pad), (QUAD[1][0] + pad, QUAD[1][1] - pad),
                 (QUAD[2][0] + pad, QUAD[2][1] + pad), (QUAD[3][0] - pad, QUAD[3][1] + pad)], fill=255)
    near_screen = np.array(scr) > 0

    grey = (fsat < 0.10) & (fmx > 186) & (fmx < 252) & (~near_screen)
    out[grey] = (255, 255, 255)
    return out


def main():
    board = Image.open(SRC).convert('RGB')

    # 1) 背景纯白（在贴屏之前做，避免屏幕辉光被一起提亮）
    arr = white_out_background(np.array(board))
    board = Image.fromarray(arr.astype(np.uint8))

    # 2) UI 逆时针转 90°（顶部朝左），再透视到屏
    ui = build_ui().transpose(Image.ROTATE_90)
    w, h = ui.size
    coeffs = perspective_coeffs([(0, 0), (w, 0), (w, h), (0, h)], QUAD)
    warped = ui.transform(board.size, Image.PERSPECTIVE, coeffs, Image.BICUBIC)

    # 3) 屏幕质感：提亮、加对比与锐度，再叠一层轻微玻璃反光
    warped = ImageEnhance.Brightness(warped).enhance(1.16)
    warped = ImageEnhance.Contrast(warped).enhance(1.13)
    warped = ImageEnhance.Sharpness(warped).enhance(1.25)

    mask = Image.new('L', board.size, 0)
    ImageDraw.Draw(mask).polygon(QUAD, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(0.8))

    sheen = Image.new('L', board.size, 0)
    sd = ImageDraw.Draw(sheen)
    x0, y0 = QUAD[0]
    x1, y1 = QUAD[2]
    for i in range(60):
        alpha = int(40 * (1 - abs(i - 14) / 46))
        if alpha <= 0:
            continue
        sd.line([(x0 - 60 + i * 7, y0 - 30 + i * 6), (x1 + 20 + i * 7, y1 - 200 + i * 6)],
                fill=alpha, width=7)
    sheen = sheen.filter(ImageFilter.GaussianBlur(16))
    warped = Image.composite(Image.new('RGB', board.size, (255, 255, 255)), warped,
                             sheen.point(lambda v: int(v * 0.55)))

    out = Image.composite(warped, board, mask)

    # 4) 整图顺时针 90°：屏变竖、内容正立
    final = out.transpose(Image.ROTATE_270)
    final.save(HERE / '硬件实拍-横版-完整.jpg', quality=95, subsampling=1)
    print('final', final.size)

    # 5) 裁切
    Wf, Hf = final.size
    for ratio, name in ((16 / 9, '硬件实拍-横版-16x9.jpg'), (3 / 2, '硬件实拍-横版-3x2.jpg')):
        hh = 1540
        ww = int(hh * ratio)
        if ww > Wf:
            ww = Wf; hh = int(ww / ratio)
        cx, cy = 2232, 1060
        x0 = max(0, min(Wf - ww, cx - ww // 2)); y0 = max(0, min(Hf - hh, cy - hh // 2))
        final.crop((x0, y0, x0 + ww, y0 + hh)).save(HERE / name, quality=95, subsampling=1)
        print(name, (ww, hh))


if __name__ == '__main__':
    main()
