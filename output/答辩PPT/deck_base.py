# -*- coding: utf-8 -*-
"""天窗智巡 · 总决赛答辩 PPT（16:9）

设计原则：字号放大、版面填满、动图体现交互、每页一个结论。
格式基准：与旧版同一视觉体系（浅底 + 深海军蓝标题带 + 蓝青强调），但信息密度与字号整体上调。
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from copy import deepcopy
import lxml.etree as etree

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE)
FIG = r'C:\Users\12921\Desktop\ALC\output\技术报告图'

# ---------- 配色 ----------
NAVY = RGBColor(0x0E, 0x2A, 0x5A)
BLUE = RGBColor(0x1B, 0x3E, 0x8F)
CYAN = RGBColor(0x0F, 0x8F, 0xB0)
PURPLE = RGBColor(0x5B, 0x3F, 0xD4)
RED = RGBColor(0xB0, 0x3A, 0x2E)
GREEN = RGBColor(0x1E, 0x7A, 0x46)
ORANGE = RGBColor(0xC0, 0x6A, 0x0E)
GRAY = RGBColor(0x54, 0x5A, 0x6E)
MUTED = RGBColor(0x83, 0x89, 0x9E)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BG = RGBColor(0xFF, 0xFF, 0xFF)
CARD = RGBColor(0xF5, 0xF7, 0xFC)
CARD2 = RGBColor(0xEE, 0xF2, 0xFA)
BORDER = RGBColor(0xD5, 0xDC, 0xEB)
DARKBG = RGBColor(0x0B, 0x14, 0x2E)

FONT = '微软雅黑'
NUMFONT = '微软雅黑'

W, H = 13.333, 7.5
M = 0.52          # 左右页边距
TOP = 1.06        # 内容区上沿（标题带下方）
BOT = 6.86        # 内容区下沿


def new_deck():
    prs = Presentation()
    prs.slide_width = Inches(W)
    prs.slide_height = Inches(H)
    return prs


def blank(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def rect(sl, x, y, w, h, fill=None, line=None, radius=0.06, lw=1.0, shadow=False):
    shp = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid(); shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line; shp.line.width = Pt(lw)
    try:
        shp.adjustments[0] = radius
    except Exception:
        pass
    shp.text_frame.text = ''
    if not shadow:
        shp.shadow.inherit = False
    return shp


def bar(sl, x, y, w, h, fill):
    shp = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid(); shp.fill.fore_color.rgb = fill
    shp.line.fill.background(); shp.shadow.inherit = False
    return shp


def txt(sl, x, y, w, h, s, size=14, bold=False, color=NAVY, align=PP_ALIGN.LEFT,
        anchor=MSO_ANCHOR.TOP, spacing=1.12, space_after=0, font=FONT, italic=False):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = 0; tf.margin_right = 0; tf.margin_top = 0; tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    lines = s.split('\n')
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        p.space_after = Pt(space_after)
        # 支持 **加粗片段**
        parts = ln.split('**')
        for k, seg in enumerate(parts):
            if not seg:
                continue
            r = p.add_run(); r.text = seg
            f = r.font
            f.name = font; f.size = Pt(size); f.color.rgb = color
            f.bold = bold or (k % 2 == 1)
            f.italic = italic
            rPr = r._r.get_or_add_rPr()
            for tag in ('a:latin', 'a:ea'):
                el = rPr.find(qn(tag))
                if el is None:
                    el = etree.SubElement(rPr, qn(tag))
                el.set('typeface', font)
    return tb


def head(sl, title, tag='', kicker='', sub=''):
    """顶部标题带。

    版式（自上而下）：
      ① 主标题：≤5 字主题词，30pt 加粗，白字
      ② 副标题：一句结论（原长标题），12.2pt
      ③ 细节：口径与范围，10.6pt
    """
    bar(sl, 0, 0, W, 1.06, NAVY)
    bar(sl, 0, 1.06, W, 0.035, CYAN)
    txt(sl, M, 0.07, 6.2, 0.44, title, size=29, bold=True, color=WHITE, anchor=MSO_ANCHOR.TOP,
        spacing=1.0)
    if sub:
        txt(sl, M, 0.53, 9.9, 0.24, sub, size=13.4, bold=True, color=RGBColor(0xE6, 0xEE, 0xFC))
    if kicker:
        txt(sl, M, 0.80, 10.4, 0.22, kicker, size=10.2, color=RGBColor(0xA6, 0xB9, 0xD8))
    if tag:
        txt(sl, W - M - 2.6, 0.16, 2.6, 0.36, tag, size=12.5, color=RGBColor(0x9F, 0xB3, 0xD8),
            align=PP_ALIGN.RIGHT)


def foot(sl, idx, total=18):
    bar(sl, 0, 7.18, W, 0.012, BORDER)
    txt(sl, M, 7.22, 6.6, 0.24, '天窗智巡 · 低空交通协同运行管理系统', size=10, color=MUTED)
    txt(sl, W - M - 1.2, 7.22, 1.2, 0.24, f'{idx:02d} / {total}', size=10,
        color=MUTED, align=PP_ALIGN.RIGHT)
    txt(sl, W - M - 5.4, 7.22, 4.0, 0.24, '知之队 · AIC-2026-41989115', size=10,
        color=MUTED, align=PP_ALIGN.RIGHT)


def notes(sl, text):
    sl.notes_slide.notes_text_frame.text = text


def big_num(sl, x, y, w, num, unit, label, color=BLUE, num_size=76, label_size=13.5,
            align=PP_ALIGN.LEFT, sub=''):
    txt(sl, x, y, w, 0.9, num, size=num_size, bold=True, color=color, align=align, spacing=0.9)
    if unit:
        txt(sl, x + (w - 0.05 if align == PP_ALIGN.RIGHT else 0.02), y + 0.36, w, 0.4, unit,
            size=17.5, bold=True, color=color, align=align)
    txt(sl, x, y + 0.98, w, 0.3, label, size=label_size, color=GRAY, align=align)
    if sub:
        txt(sl, x, y + 1.28, w, 0.3, sub, size=11.2, color=MUTED, align=align)


def set_cell(cell, s, size=13.5, bold=False, color=NAVY, fill=None, align=PP_ALIGN.LEFT,
             anchor=MSO_ANCHOR.MIDDLE, spacing=1.05):
    cell.text = ''
    cell.vertical_anchor = anchor
    cell.margin_left = Inches(0.10); cell.margin_right = Inches(0.08)
    cell.margin_top = Inches(0.03); cell.margin_bottom = Inches(0.03)
    tf = cell.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = spacing
    r = p.add_run(); r.text = s
    r.font.name = FONT; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color
    rPr = r._r.get_or_add_rPr()
    for tag in ('a:latin', 'a:ea'):
        el = rPr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rPr, qn(tag))
        el.set('typeface', FONT)
    if fill is not None:
        cell.fill.solid(); cell.fill.fore_color.rgb = fill
    else:
        cell.fill.background()


def cell_border(cell, color='D5DCEB', width=0.75, sides=('B',)):
    """设置单元格边框。ln* 必须排在 a:solidFill 之前，否则 PowerPoint 报架构错误。"""
    from pptx.oxml.ns import qn as _qn
    tcPr = cell._tc.get_or_add_tcPr()
    tag_map = {'L': 'a:lnL', 'R': 'a:lnR', 'T': 'a:lnT', 'B': 'a:lnB'}
    for s_ in ('L', 'R', 'T', 'B'):
        old = tcPr.find(_qn(tag_map[s_]))
        if old is not None:
            tcPr.remove(old)
    for idx, s_ in enumerate(('L', 'R', 'T', 'B')):
        ln = etree.Element(_qn(tag_map[s_]))
        ln.set('w', str(int(width * 12700)))
        ln.set('cap', 'flat'); ln.set('cmpd', 'sng'); ln.set('algn', 'ctr')
        if s_ in sides:
            sf = etree.SubElement(ln, _qn('a:solidFill'))
            c = etree.SubElement(sf, _qn('a:srgbClr'))
            c.set('val', color)
        else:
            etree.SubElement(ln, _qn('a:noFill'))
        tcPr.insert(idx, ln)


def hexstr(rgb):
    return '%02X%02X%02X' % (rgb[0], rgb[1], rgb[2])


def table(sl, x, y, w, rows, col_w, font=12.5, head_font=10.8, row_h=0.42, head_h=0.44,
          head_fill=NAVY, head_color=WHITE, zebra=(CARD, WHITE), aligns=None,
          first_bold=False, first_color=None):
    nrow, ncol = len(rows), len(rows[0])
    shp = sl.shapes.add_table(nrow, ncol, Inches(x), Inches(y), Inches(w),
                              Inches(head_h + row_h * (nrow - 1)))
    tbl = shp.table
    tbl.first_row = False
    tbl.horz_banding = False
    scale = w / sum(col_w)
    for i, cw in enumerate(col_w):
        tbl.columns[i].width = Inches(cw * scale)
    tbl.rows[0].height = Inches(head_h)
    for r in range(1, nrow):
        tbl.rows[r].height = Inches(row_h)
    for r in range(nrow):
        for c in range(ncol):
            cell = tbl.cell(r, c)
            al = PP_ALIGN.LEFT
            if aligns:
                al = aligns[c]
            if r == 0:
                set_cell(cell, rows[r][c], size=head_font, bold=True, color=head_color,
                         fill=head_fill, align=al)
                cell_border(cell, hexstr(head_fill), 1.0, ('B',))
            else:
                fill = zebra[(r - 1) % 2] if zebra else None
                bold = first_bold and c == 0
                col = first_color if (first_bold and c == 0 and first_color) else NAVY
                set_cell(cell, rows[r][c], size=font, bold=bold, color=col, fill=fill, align=al)
                cell_border(cell, hexstr(BORDER), 0.75, ('B',))
    return tbl
