# -*- coding: utf-8 -*-
"""P7 示意图：按站点同款深色底 + 雷达回波配色，画「原航路穿回波 / 绕飞改航」的路径选择。

配色取自系统：底 #0B142E，回波按 15/35/45 dBZ 三档递进（绿→黄→红），
实际改航段用琥珀色（与处置页「琥珀色段为实际航路」一致）。
"""
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

S = 2                      # 超采样倍数
W, H = 1200, 740
BG = (11, 20, 46)
OUT = Path(__file__).resolve().parent / 'prim-radar.png'

import random

# 回波配色：由外到内（dBZ 递进），alpha 直接给足，否则一模糊就只剩一片绿
ECHO = [
    ((40, 110, 60), 5.0, 215),    # 15 dBZ
    ((80, 158, 64), 4.0, 228),    # 25 dBZ
    ((214, 194, 62), 3.0, 240),   # 35 dBZ
    ((214, 74, 44), 2.0, 248),    # ≥45 dBZ
]

# 每层一团：中心、半径、抖动种子
CELLS = {
    0: [(300, 470, 150, 96), (455, 425, 170, 112), (620, 400, 168, 116),
        (790, 380, 150, 100), (930, 350, 110, 78), (520, 512, 118, 66)],
    1: [(360, 450, 104, 66), (500, 418, 116, 74), (650, 396, 104, 68),
        (800, 374, 92, 60), (930, 348, 62, 42), (545, 486, 70, 42)],
    2: [(430, 430, 46, 30), (560, 408, 54, 36), (700, 388, 50, 34),
        (830, 366, 38, 26)],
    3: [(600, 400, 26, 18), (735, 378, 22, 15)],
}


def blob(size, cx, cy, rx, ry, color, alpha, seed, jitter=0.20, n=26):
    """带抖动的封闭多边形：比椭圆更像雷达色块。"""
    rnd = random.Random(seed)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1 + rnd.uniform(-jitter, jitter)
        pts.append(((cx + math.cos(a) * rx * k), (cy + math.sin(a) * ry * k)))
    layer = Image.new('RGBA', size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).polygon(pts, fill=color + (alpha,))
    return layer


def dash(draw, p0, p1, color, width, dash=22, gap=14):
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    if L == 0:
        return
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    t = 0.0
    while t < L:
        a = t
        b = min(t + dash, L)
        draw.line([(x0 + ux * a, y0 + uy * a), (x0 + ux * b, y0 + uy * b)],
                  fill=color, width=width)
        t = b + gap


def bez(p0, p1, p2, n=160):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


def main():
    w, h = W * S, H * S
    img = Image.new('RGB', (w, h), BG)
    d = ImageDraw.Draw(img, 'RGBA')

    # 经纬网 / 底纹
    for x in range(0, w, 100 * S):
        d.line([(x, 0), (x, h)], fill=(58, 88, 138, 26), width=S)
    for y in range(0, h, 100 * S):
        d.line([(0, y), (w, y)], fill=(58, 88, 138, 26), width=S)

    # 稀疏路网（同站点地图上的细航线）
    roads = [((0, 610), (1200, 520)), ((60, 300), (1140, 640)), ((120, 120), (1080, 470)),
             ((0, 470), (900, 120)), ((300, 740), (760, 0)), ((160, 0), (1050, 680))]
    for (x0, y0), (x1, y1) in roads:
        d.line([(x0 * S, y0 * S), (x1 * S, y1 * S)], fill=(78, 106, 156, 18), width=int(1.6 * S))

    # 回波：分层抖动多边形叠加，模糊很轻，避免糊成一片绿
    base = img.convert('RGBA')
    for idx, (col, blur, alpha) in enumerate(ECHO):
        layer = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        for j, (cx, cy, rx, ry) in enumerate(CELLS[idx]):
            layer = Image.alpha_composite(
                layer, blob((w, h), cx * S, cy * S, rx * S, ry * S, col, alpha, seed=idx * 10 + j))
        layer = layer.filter(ImageFilter.GaussianBlur(blur * S))
        base = Image.alpha_composite(base, layer)
    img = base.convert('RGB')

    # 雷达色斑（细粒噪点），让回波更像回波而不是水墨
    spk = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(spk)
    rnd = random.Random(7)
    for _ in range(1400):
        cx = rnd.uniform(170, 990); cy = rnd.uniform(310, 500)
        # 只在回波带内撒点：用椭圆带作掩膜判断，避免点飘到干净底图上
        dx, dy = (cx - 590) / 430.0, (cy - 405) / 120.0
        if dx * dx + dy * dy > 1.0 or rnd.random() > 0.5:
            continue
        r = rnd.uniform(0.9, 2.2) * S
        c = rnd.choice([(56, 120, 60), (92, 160, 64), (208, 190, 68), (190, 80, 48)])
        sd.ellipse([cx * S - r, cy * S - r, cx * S + r, cy * S + r], fill=c + (70,))
    spk = spk.filter(ImageFilter.GaussianBlur(2.0 * S))
    img = Image.alpha_composite(img.convert('RGBA'), spk).convert('RGB')
    d = ImageDraw.Draw(img, 'RGBA')

    # 节点与细连线（候选图）
    nodes = [(120, 520), (300, 330), (430, 610), (560, 250), (700, 560),
             (820, 300), (950, 480), (620, 150), (880, 620), (1080, 300)]
    links = [(0, 1), (1, 3), (3, 5), (5, 9), (0, 2), (2, 4), (4, 6), (6, 9),
             (1, 7), (7, 3), (3, 6), (4, 8), (8, 9), (5, 6)]
    for a, b in links:
        d.line([(nodes[a][0] * S, nodes[a][1] * S), (nodes[b][0] * S, nodes[b][1] * S)],
               fill=(120, 170, 200, 38), width=2 * S)

    start, end = nodes[0], nodes[9]

    # ≥45 dBZ 内核轮廓（虚线，说明「这一块才是不许进的核心」）
    core = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    cd = ImageDraw.Draw(core)
    for i in range(48):
        a0 = 2 * math.pi * i / 48
        a1 = 2 * math.pi * (i + 0.55) / 48
        cd.line([(660 * S + math.cos(a0) * 96 * S, 392 * S + math.sin(a0) * 62 * S),
                 (660 * S + math.cos(a1) * 96 * S, 392 * S + math.sin(a1) * 62 * S)],
                fill=(255, 126, 96, 235), width=int(2.4 * S))
    core = core.filter(ImageFilter.GaussianBlur(0.8 * S))
    img = Image.alpha_composite(img.convert('RGBA'), core).convert('RGB')

    d = ImageDraw.Draw(img, 'RGBA')      # 上一次 alpha_composite 换掉了 img，旧的 d 已经失效

    # 原航路：直穿回波（红虚线）
    straight = bez(start, (600, 420), end)
    # 先描一层暗底，否则红线压在绿回波上看不清
    for i in range(len(straight) - 1):
        dash(d, (straight[i][0] * S, straight[i][1] * S),
             (straight[i + 1][0] * S, straight[i + 1][1] * S), (24, 8, 8, 190), 9 * S,
             dash=13 * S, gap=9 * S)
    for i in range(len(straight) - 1):
        dash(d, (straight[i][0] * S, straight[i][1] * S),
             (straight[i + 1][0] * S, straight[i + 1][1] * S), (245, 96, 74), 5 * S,
             dash=13 * S, gap=9 * S)

    # 备选航路：南绕（暗蓝细实线）
    south = bez(start, (560, 700), end)
    d.line([(x * S, y * S) for x, y in south], fill=(86, 120, 190, 170), width=3 * S, joint='curve')

    # 采纳航路：北绕（琥珀色，带辉光）
    north = bez(start, (600, 90), end)
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.line([(x * S, y * S) for x, y in north], fill=(240, 169, 59, 110), width=26 * S,
            joint='curve')
    glow = glow.filter(ImageFilter.GaussianBlur(9 * S))
    img = Image.alpha_composite(img.convert('RGBA'), glow).convert('RGB')
    d = ImageDraw.Draw(img, 'RGBA')
    d.line([(x * S, y * S) for x, y in north], fill=(252, 190, 78), width=14 * S, joint='curve')

    # 交点打叉（穿回波处）
    cross = straight[112]      # t≈0.56，正好落在 45 dBZ 核心里
    cx, cy = cross[0] * S, cross[1] * S
    r = 21 * S
    d.line([(cx - r, cy - r), (cx + r, cy + r)], fill=(255, 238, 234), width=7 * S)
    d.line([(cx - r, cy + r), (cx + r, cy - r)], fill=(255, 238, 234), width=7 * S)

    # 起终点
    for p, col in ((start, (90, 220, 130)), (end, (90, 220, 130))):
        px, py = p[0] * S, p[1] * S
        halo = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        hd = ImageDraw.Draw(halo)
        hd.ellipse([px - 30 * S, py - 30 * S, px + 30 * S, py + 30 * S], fill=col + (70,))
        halo = halo.filter(ImageFilter.GaussianBlur(8 * S))
        img = Image.alpha_composite(img.convert('RGBA'), halo).convert('RGB')
        d = ImageDraw.Draw(img, 'RGBA')
        d.ellipse([px - 15 * S, py - 15 * S, px + 15 * S, py + 15 * S],
                  outline=col + (255,), width=3 * S)
        d.ellipse([px - 7 * S, py - 7 * S, px + 7 * S, py + 7 * S], fill=col + (255,))

    # 其余候选节点（青点）
    for i, (x, y) in enumerate(nodes):
        if i in (0, 9):
            continue
        d.ellipse([(x - 5) * S, (y - 5) * S, (x + 5) * S, (y + 5) * S], fill=(126, 216, 232, 235))
        d.ellipse([(x - 9) * S, (y - 9) * S, (x + 9) * S, (y + 9) * S], outline=(126, 216, 232, 70), width=S)

    img = img.resize((W, H), Image.LANCZOS)

    # 裁掉四周空底，让图在 PPT 里能占满框
    img = img.crop((36, 96, 1164, 648))     # 去掉上下空底，主体占满画幅
    img.save(OUT, quality=96)
    print('saved', OUT, img.size)


if __name__ == '__main__':
    main()
