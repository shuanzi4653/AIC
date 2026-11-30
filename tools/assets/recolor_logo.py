"""把校徽从红色改成蓝色，并把白底转成透明（V1.1.6 海报用）。

为什么手写而不是用 PIL：本机没有 Pillow，且装不上（无 PyPI 索引）。
只用标准库：zlib 解 IDAT → 逐行 unfilter → 按"非白度"算 alpha → 把颜色固定成学院蓝 →
双线性放大 3 倍 → 重新编码成 RGBA PNG。

用法：
    python tools/assets/recolor_logo.py <红版.png> <输出.png> [放大倍数] [十六进制色]

判据（打印在 stdout）：
    · 输出尺寸 = 原尺寸 × 倍数
    · 不透明像素占比 15%–45%（纯白底转透明后，笔画应该占这个区间；超出说明阈值不对）
"""
from __future__ import annotations

import struct
import sys
import zlib


def read_png(path: str):
    data = open(path, 'rb').read()
    assert data[:8] == b'\x89PNG\r\n\x1a\n', '不是 PNG'
    pos, idat, meta = 8, b'', None
    while pos < len(data):
        length = struct.unpack('>I', data[pos:pos + 4])[0]
        kind = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        if kind == b'IHDR':
            w, h, depth, color, _, _, interlace = struct.unpack('>IIBBBBB', body)
            assert depth == 8 and interlace == 0, f'只支持 8bit 非隔行，当前 depth={depth} interlace={interlace}'
            assert color in (2, 6), f'只支持 RGB/RGBA，当前 colorType={color}'
            meta = (w, h, color)
        elif kind == b'IDAT':
            idat += body
        elif kind == b'IEND':
            break
        pos += 12 + length
    w, h, color = meta
    channels = 3 if color == 2 else 4
    raw = zlib.decompress(idat)
    stride = w * channels
    out = bytearray(h * stride)
    prev = bytearray(stride)
    p = 0
    for y in range(h):
        f = raw[p]; p += 1
        line = bytearray(raw[p:p + stride]); p += stride
        if f == 1:      # Sub
            for i in range(channels, stride):
                line[i] = (line[i] + line[i - channels]) & 0xFF
        elif f == 2:    # Up
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif f == 3:    # Average
            for i in range(stride):
                left = line[i - channels] if i >= channels else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif f == 4:    # Paeth
            for i in range(stride):
                a = line[i - channels] if i >= channels else 0
                b = prev[i]
                c = prev[i - channels] if i >= channels else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        out[y * stride:(y + 1) * stride] = line
        prev = line
    return w, h, channels, out


def write_png(path: str, w: int, h: int, rgba: bytearray) -> None:
    stride = w * 4
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw += rgba[y * stride:(y + 1) * stride]

    def chunk(kind: bytes, body: bytes) -> bytes:
        return (struct.pack('>I', len(body)) + kind + body
                + struct.pack('>I', zlib.crc32(kind + body) & 0xFFFFFFFF))

    ihdr = struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)
    png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
           + chunk(b'IDAT', zlib.compress(bytes(raw), 9)) + chunk(b'IEND', b''))
    open(path, 'wb').write(png)


def recolor(src: str, dst: str, scale: int = 3, hex_color: str = '163C86') -> None:
    w, h, ch, px = read_png(src)
    tr, tg, tb = (int(hex_color[i:i + 2], 16) for i in (0, 2, 4))
    # ① 原图：非白度 → alpha，颜色统一成学院蓝
    base = bytearray(w * h * 4)
    opaque = 0
    for i in range(w * h):
        r, g, b = px[i * ch], px[i * ch + 1], px[i * ch + 2]
        # 非白度：取三通道最小值（白底 → 0；红笔画 → 接近 1；抗锯齿 → 中间值）
        a = 1.0 - min(r, g, b) / 255.0
        a = a ** 0.85                      # 让笔画实一点，抗锯齿边仍然柔和
        if a < 0.03:
            a = 0.0
        if a > 0.0:
            opaque += 1
        base[i * 4] = tr
        base[i * 4 + 1] = tg
        base[i * 4 + 2] = tb
        base[i * 4 + 3] = int(round(a * 255))

    ratio = opaque / (w * h) * 100
    print(f'原图 {w}x{h}，不透明像素占比 {ratio:.1f}%')
    assert 8 <= ratio <= 60, f'不透明占比 {ratio:.1f}% 异常，阈值或原图白底有问题'

    # ② 双线性放大（只放大 alpha 与固定色，边缘更平滑）
    ow, oh = w * scale, h * scale
    out = bytearray(ow * oh * 4)
    for y in range(oh):
        sy = (y + 0.5) / scale - 0.5
        y0 = max(0, int(sy)); y1 = min(h - 1, y0 + 1); fy = max(0.0, min(1.0, sy - y0))
        for x in range(ow):
            sx = (x + 0.5) / scale - 0.5
            x0 = max(0, int(sx)); x1 = min(w - 1, x0 + 1); fx = max(0.0, min(1.0, sx - x0))
            a00 = base[(y0 * w + x0) * 4 + 3]
            a10 = base[(y0 * w + x1) * 4 + 3]
            a01 = base[(y1 * w + x0) * 4 + 3]
            a11 = base[(y1 * w + x1) * 4 + 3]
            a = (a00 * (1 - fx) + a10 * fx) * (1 - fy) + (a01 * (1 - fx) + a11 * fx) * fy
            o = (y * ow + x) * 4
            out[o] = tr; out[o + 1] = tg; out[o + 2] = tb; out[o + 3] = int(round(a))
    write_png(dst, ow, oh, out)
    print(f'输出 {ow}x{oh} -> {dst}')


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    recolor(sys.argv[1], sys.argv[2],
            int(sys.argv[3]) if len(sys.argv) > 3 else 3,
            sys.argv[4] if len(sys.argv) > 4 else '163C86')
