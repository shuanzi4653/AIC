# -*- coding: utf-8 -*-
"""把 part*.md 排成符合半决赛标准格式的 .docx。

格式基准（取自 2026AIC 作品方案修正稿）：
  A4 210×297，左右边距 3.0 cm，上下 2.5 cm
  正文 宋体 五号 10.5pt，行距 1.4，首行缩进 2 字符
  一级标题 黑体 三号 16pt 居中；二级 黑体 四号 14pt；三级 黑体 12pt
  页眉「2026第八届全球校园人工智能算法精英大赛」+ 下框线，页脚居中页码
  表题在表上方，图注在图下方，均为宋体 9pt
"""
import io, os, re, sys
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT, WD_TAB_LEADER, WD_BREAK
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '《天窗智巡》技术报告.docx')

# ---------- 参考文献 ----------
REFS = [
 ('mht4016', '中国民用航空局. 民用航空气象地面观测规范：MH/T 4016—2019[S]. 北京：中国民航出版社，2019.'),
 ('icao3', '国际民航组织. 国际民用航空公约附件三：国际空中航行气象服务[S]. 第 20 版. 蒙特利尔：ICAO，2018.'),
 ('lae2026', '方巍，徐政，付海燕，等. 低空经济气象模型研究：关键挑战、技术途径与发展趋势[J]. 大气科学学报，2026，49(5)：923-936.'),
 ('laesvc', '中国民用航空局. 低空飞行服务保障体系建设总体方案[Z]. 2019.'),
 ('caaclaw', '全国人民代表大会常务委员会. 中华人民共和国民用航空法[S]. 2025-12-27 修订通过，2026-07-01 施行.'),
 ('iem', 'Iowa State University. Iowa Environmental Mesonet：ASOS/AWOS archive[DB/OL]. https://mesonet.agron.iastate.edu/.'),
 ('openmeteo', 'Open-Meteo. Historical weather API documentation[EB/OL]. https://open-meteo.com/en/docs.'),
 ('phydnet', '朱毓颖，郑玉，张备. 基于 PhyDNet-ATT 的能见度预报方法[J]. 应用气象学报，2024，35(6)：667-679.'),
 ('baiyun', '文俊鹏，蓝静，刘峰. 广州白云机场低能见度客观预报方法试验[J]. 气象科技进展，2021，11(2). DOI：10.3969/j.issn.2095-1973.2021.02.037.'),
 ('brier', 'Brier G W. Verification of forecasts expressed in terms of probability[J]. Monthly Weather Review, 1950, 78(1): 1-3.'),
 ('murphy', 'Murphy A H. A new vector partition of the probability score[J]. Journal of Applied Meteorology, 1973, 12(4): 595-600.'),
 ('gneiting', 'Gneiting T, Raftery A E. Weather forecasting with ensemble methods[J]. Science, 2005, 310(5746): 248-249.'),
 ('niculescu', 'Niculescu-Mizil A, Caruana R. Predicting good probabilities with supervised learning[C]//Proceedings of the 22nd International Conference on Machine Learning. 2005: 625-632.'),
 ('wilks', 'Wilks D S. Statistical Methods in the Atmospheric Sciences[M]. 3rd ed. Oxford: Academic Press, 2011.'),
 ('xgboost', 'Chen T, Guestrin C. XGBoost: A scalable tree boosting system[C]//Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining. 2016: 785-794.'),
 ('wmo8', '世界气象组织. 仪器与观测方法指南：WMO-No. 8[S]. 日内瓦：WMO，2021.'),
 ('uavpath', '赵嶷飞，谷瑞嘉，任新惠. 考虑城市低空风场的小型无人机路径规划方法[J/OL]. 北京航空航天大学学报. https://doi.org/10.13700/j.bh.1001-5965.2024.0281.'),
]
REF_MAP = dict(REFS)

FIGS = {
 '全国模型 ml-v3': 'fig-model.png',
 '端侧节点': 'fig-edge.png',
 '气象监测': 'weather.png',
 '推演页': 'descent.png',
 '走廊页': 'profile.png',
 '五段判定链路': 'fig-chain.png',
 '系统总体架构': 'fig-arch.png',
 '调度台账': 'ledger.png',
 '全国态势页': 'stage.png',
 '下钻至沈阳市': 'city.png',
 '数据口径与边界页': 'reference.png',
}

# ---------- 低层工具 ----------
def set_font(run, cn='宋体', en='Times New Roman', size=10.5, bold=False, color=None):
    run.font.name = en
    run.font.size = Pt(size)
    run.font.bold = bold
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts'); rPr.append(rFonts)
    rFonts.set(qn('w:ascii'), en)
    rFonts.set(qn('w:hAnsi'), en)
    rFonts.set(qn('w:eastAsia'), cn)
    if color:
        run.font.color.rgb = RGBColor(*color)


def para_format(p, first_indent_chars=0, line=1.4, before=0, after=0,
                align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=10.5):
    pf = p.paragraph_format
    pf.alignment = align
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    if first_indent_chars:
        pf.first_line_indent = Pt(size * first_indent_chars)
    return p


def add_field(paragraph, instr, placeholder='1'):
    """插入 PAGE 域。fldChar 必须各自独立成 run，同 run 会让 LibreOffice 累加页码。"""
    def _tag_run(el):
        r = paragraph.add_run()
        r._r.append(el)
        return r
    begin = OxmlElement('w:fldChar'); begin.set(qn('w:fldCharType'), 'begin')
    _tag_run(begin)
    instr_el = OxmlElement('w:instrText'); instr_el.set(qn('xml:space'), 'preserve')
    instr_el.text = ' %s ' % instr.strip()
    _tag_run(instr_el)
    sep = OxmlElement('w:fldChar'); sep.set(qn('w:fldCharType'), 'separate')
    _tag_run(sep)
    paragraph.add_run(placeholder)
    end = OxmlElement('w:fldChar'); end.set(qn('w:fldCharType'), 'end')
    _tag_run(end)


def add_page_border_bottom(paragraph):
    pPr = paragraph._p.get_or_add_pPr()
    pbdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single'); bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '1'); bottom.set(qn('w:color'), '808080')
    pbdr.append(bottom); pPr.append(pbdr)


def set_cell_borders(cell, sz=4, color='808080'):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement('w:tcBorders')
    for edge in ('top', 'left', 'bottom', 'right'):
        el = OxmlElement('w:' + edge)
        el.set(qn('w:val'), 'single'); el.set(qn('w:sz'), str(sz))
        el.set(qn('w:space'), '0'); el.set(qn('w:color'), color)
        borders.append(el)
    tcPr.append(borders)


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), hexcolor)
    tcPr.append(shd)


def cell_text(cell, text, bold=False, size=9, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ''
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(1.0)
    p.paragraph_format.space_after = Pt(1.0)
    p.paragraph_format.line_spacing = 1.05
    r = p.add_run(text)
    set_font(r, cn='宋体', size=size, bold=bold)



def vis_len(s):
    """估算显示宽度：ASCII 记 0.55，其余记 1。"""
    s = re.sub(r'[\[\]`*]', '', s or '')
    return sum(0.55 if ord(ch) < 128 else 1.0 for ch in s)


def set_col_widths(table, rows, ncol, total_cm=15.0, min_cm=1.9):
    """按各列最长内容分配列宽，避免窄列把长句压成两行。"""
    weights = []
    for ci in range(ncol):
        w = max(vis_len(r[ci]) if ci < len(r) else 0 for r in rows)
        weights.append(max(w, 3.0) ** 0.9)
    tot = sum(weights)
    widths = [max(min_cm, total_cm * w / tot) for w in weights]
    scale = total_cm / sum(widths)
    widths = [w * scale for w in widths]
    table.autofit = False
    for ci, w in enumerate(widths):
        table.columns[ci].width = Cm(w)
        for cell in table.columns[ci].cells:
            cell.width = Cm(w)
    return widths

def repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement('w:tblHeader'); el.set(qn('w:val'), 'true')
    trPr.append(el)


# ---------- 解析 md ----------
def parse_blocks(path):
    lines = io.open(path, encoding='utf-8').read().split('\n')
    blocks, i = [], 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1; continue
        if line.startswith('#### '):
            blocks.append(('h3', line[5:].strip())); i += 1; continue
        if line.startswith('### '):
            blocks.append(('h2', line[4:].strip())); i += 1; continue
        if line.startswith('## '):
            blocks.append(('h1', line[3:].strip())); i += 1; continue
        if line.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                cells = [c.strip() for c in lines[i].strip().strip('|').split('|')]
                if not set(''.join(cells)) <= set('-: '):
                    rows.append(cells)
                i += 1
            blocks.append(('table', rows)); continue
        if re.match(r'^表 \d', line):
            blocks.append(('table_caption', line.strip())); i += 1; continue
        if line.startswith('{{FIGROW:'):
            body = line[len('{{FIGROW:'):].rstrip('}').strip()
            blocks.append(('figrow', [x.strip() for x in body.split('|')]))
            i += 1; continue
        if line.startswith('图　'):
            blocks.append(('figure', line.strip())); i += 1; continue
        if line.strip() == '{{PB}}':
            blocks.append(('pb', '')); i += 1; continue
        if line.strip() == '{{REFS}}':
            blocks.append(('refs', '')); i += 1; continue
        # 段落：合并连续非空行
        buf = [line.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r'^(#{2,4} |\||表 \d|图 \d|\{\{REFS\}\})', lines[i].strip()):
            buf.append(lines[i].strip()); i += 1
        blocks.append(('p', ' '.join(buf)))
    return blocks


# ---------- 引用编号 ----------
class RefCounter:
    def __init__(self):
        self.order = []
        self.index = {}
    def number(self, key):
        if key not in REF_MAP:
            raise KeyError('未定义的文献键: ' + key)
        if key not in self.index:
            self.order.append(key)
            self.index[key] = len(self.order)
        return self.index[key]


def emit_rich(paragraph, text, refs, size=10.5, bold_all=False):
    """处理 [[key]] 与 **粗体**。"""
    tokens = re.split(r'(\[\[\w+\]\]|\*\*.+?\*\*|`[^`]+`)', text)
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith('`') and tok.endswith('`') and len(tok) > 2:
            r = paragraph.add_run(tok[1:-1])
            set_font(r, cn='宋体', en='Consolas', size=size - 0.5)
            continue
        m = re.fullmatch(r'\[\[(\w+)\]\]', tok)
        if m:
            n = refs.number(m.group(1))
            r = paragraph.add_run('[%d]' % n)
            set_font(r, size=max(7.0, size * 0.76))
            r.font.superscript = True
            continue
        m2 = re.fullmatch(r'\*\*(.+?)\*\*', tok)
        if m2:
            r = paragraph.add_run(m2.group(1))
            set_font(r, size=size, bold=True)
            continue
        r = paragraph.add_run(tok)
        set_font(r, size=size, bold=bold_all)


def main():
    doc = Document()

    # 默认样式
    style = doc.styles['Normal']
    style.font.name = 'Times New Roman'
    style.font.size = Pt(10.5)
    style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

    # 页面：A4，左右 3cm，上下 2.5cm
    sec = doc.sections[0]
    sec.page_width = Cm(21); sec.page_height = Cm(29.7)
    sec.left_margin = Cm(3.0); sec.right_margin = Cm(3.0)
    sec.top_margin = Cm(2.5); sec.bottom_margin = Cm(2.5)
    sec.header_distance = Cm(1.5); sec.footer_distance = Cm(1.5)

    # ---------- 封面 ----------
    rows = [('2026 年第八届', 22, 96, 8),
            ('全球校园人工智能算法精英大赛', 22, 0, 8),
            ('算法主题赛', 20, 0, 8),
            ('智慧气象', 18, 0, 8)]
    for text, size, before, after in rows:
        p = doc.add_paragraph()
        para_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.5, before=before, after=after)
        r = p.add_run(text); set_font(r, cn='黑体', size=size)
    p = doc.add_paragraph()
    para_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.5, before=40, after=6)
    r = p.add_run('技术报告'); set_font(r, cn='黑体', size=26, bold=True)

    info = [('团队名称', '知之队', 86),
            ('参赛编号', 'AIC-2026-41989115', 0),
            ('作品名称', '天窗智巡·低空交通协同运行管理系统', 0)]
    for label, value, before in info:
        p = doc.add_paragraph()
        para_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.45, before=before, after=8)
        r = p.add_run('%s：%s' % (label, value)); set_font(r, size=14)
    p = doc.add_paragraph()
    para_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.5, before=52, after=0)
    r = p.add_run('日期：2026 年 11 月 25 日'); set_font(r, size=14)

    # ---------- 分节：目录 ----------
    doc.add_section(WD_SECTION.NEW_PAGE)
    p = doc.add_paragraph()
    para_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.5, after=10)
    r = p.add_run('目　　录'); set_font(r, cn='黑体', size=16, bold=True)

    # ---------- 分节：正文 ----------
    doc.add_section(WD_SECTION.NEW_PAGE)

    # 三个 sectPr：前两个藏在分节符段落里，第三个在 body 末尾
    body = doc.element.body
    breaks = []
    for el in body:
        if el.tag != qn('w:p'):
            continue
        pPr = el.find(qn('w:pPr'))
        if pPr is not None and pPr.find(qn('w:sectPr')) is not None:
            breaks.append(el)
    assert len(breaks) == 2, '分节符数量异常: %d' % len(breaks)
    sp1 = breaks[0].find(qn('w:pPr')).find(qn('w:sectPr'))
    sp2 = breaks[1].find(qn('w:pPr')).find(qn('w:sectPr'))
    sp3 = body.find(qn('w:sectPr'))

    from docx.section import Section
    S1, S2, S3 = Section(sp1, doc.part), Section(sp2, doc.part), Section(sp3, doc.part)
    for S in (S1, S2, S3):
        S.page_width = Cm(21); S.page_height = Cm(29.7)
        S.left_margin = Cm(3.0); S.right_margin = Cm(3.0)
        S.top_margin = Cm(2.5); S.bottom_margin = Cm(2.5)
        S.header_distance = Cm(1.5); S.footer_distance = Cm(1.5)

    def set_pgnum(sp, fmt=None, start=None):
        old = sp.find(qn('w:pgNumType'))
        if old is not None:
            sp.remove(old)
        el = OxmlElement('w:pgNumType')
        if fmt:
            el.set(qn('w:fmt'), fmt)
        if start is not None:
            el.set(qn('w:start'), str(start))
        sp.insert_element_before(el, 'w:cols', 'w:formProt', 'w:vAlign', 'w:noEndnote',
                                 'w:titlePg', 'w:textDirection', 'w:bidi', 'w:rtlGutter',
                                 'w:docGrid', 'w:printerSettings', 'w:sectPrChange')

    # 页眉：目录与正文共用样式，封面不设
    for S in (S2, S3):
        S.header.is_linked_to_previous = False
        hp = S.header.paragraphs[0]
        hp.text = ''
        hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        hr = hp.add_run('2026 第八届全球校园人工智能算法精英大赛')
        set_font(hr, cn='宋体', size=9)
        add_page_border_bottom(hp)

    # 页脚：目录罗马数字，正文阿拉伯从 1
    S2.footer.is_linked_to_previous = False
    fp2 = S2.footer.paragraphs[0]; fp2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_field(fp2, ' PAGE ', 'i')
    for r in fp2.runs:
        set_font(r, size=9)
    set_pgnum(sp2, 'lowerRoman', 1)

    S3.footer.is_linked_to_previous = False
    fp3 = S3.footer.paragraphs[0]; fp3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_field(fp3, ' PAGE ', '1')
    for r in fp3.runs:
        set_font(r, size=9)
    set_pgnum(sp3, 'decimal', 1)

    # ---------- 正文 ----------
    refs = RefCounter()
    blocks = []
    for f in ('part1.md', 'part2.md', 'part3.md', 'part4.md'):
        blocks += parse_blocks(os.path.join(HERE, f))

    toc_items = []
    fig_no = [0]
    for kind, payload in blocks:
        if kind == 'h1':
            p = doc.add_paragraph()
            para_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.5, before=8, after=6)
            # 每个一级标题（「作品简介」已在正文首段，无需再断页）
            if not payload.startswith('作品简介'):
                p.paragraph_format.page_break_before = True
                p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.keep_with_next = True
            emit_rich(p, payload, refs, size=16, bold_all=True)
            for r in p.runs:
                set_font(r, cn='黑体', en='Times New Roman', size=16, bold=True)
            toc_items.append((1, payload))
        elif kind == 'h2':
            p = doc.add_paragraph()
            para_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, line=1.5, before=6, after=3)
            emit_rich(p, payload, refs, size=14, bold_all=True)
            for r in p.runs:
                set_font(r, cn='黑体', en='Times New Roman', size=14, bold=True)
            p.paragraph_format.keep_with_next = True
            toc_items.append((2, payload))
        elif kind == 'h3':
            p = doc.add_paragraph()
            para_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, line=1.5, before=5, after=2)
            emit_rich(p, payload, refs, size=12, bold_all=True)
            for r in p.runs:
                set_font(r, cn='黑体', en='Times New Roman', size=12, bold=True)
            p.paragraph_format.keep_with_next = True  # 三级标题不与下文分离；不进目录
        elif kind == 'p':
            p = doc.add_paragraph()
            para_format(p, first_indent_chars=2, line=1.28, after=2)
            emit_rich(p, payload, refs)
        elif kind == 'table_caption':
            p = doc.add_paragraph()
            para_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.3, before=4, after=1)
            emit_rich(p, payload, refs, size=9.5, bold_all=True)
            for r in p.runs:
                set_font(r, cn='黑体', en='Times New Roman', size=9.5, bold=True)
            p.paragraph_format.keep_with_next = True
        elif kind == 'table':
            rows = payload
            ncol = max(len(r) for r in rows)
            table = doc.add_table(rows=len(rows), cols=ncol)
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            set_col_widths(table, rows, ncol)
            for ri, row in enumerate(rows):
                for ci in range(ncol):
                    cell = table.cell(ri, ci)
                    txt = row[ci] if ci < len(row) else ''
                    cell_text(cell, '', bold=(ri == 0), size=9)
                    cp = cell.paragraphs[0]
                    emit_rich(cp, txt, refs, size=9, bold_all=(ri == 0))
                    set_cell_borders(cell)
                    if ri == 0:
                        shade(cell, 'EDF0F7')
            repeat_header(table.rows[0])
            # 行数不多的表强制整表不跨页：所有行内段落 keep_with_next，最后一行除外
            if len(rows) <= 13:
                for row in table.rows[:-1]:
                    for cell in row.cells:
                        for cp2 in cell.paragraphs:
                            cp2.paragraph_format.keep_with_next = True
            # 表后留白（用小字号段，避免整表刚好贴底时把空行挤到下一页）
            sp = doc.add_paragraph(); para_format(sp, line=1.0, after=0)
            sp.paragraph_format.space_after = Pt(2)
            _r = sp.add_run(''); set_font(_r, size=6)
        elif kind == 'figure':
            fig_no[0] += 1
            caption = payload[2:] if payload.startswith('图　') else payload
            key = None
            for k in FIGS:
                if caption.startswith(k):
                    key = k; break
            img = os.path.join(HERE, FIGS[key]) if key else None
            if img and os.path.exists(img):
                p = doc.add_paragraph()
                para_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.0, before=5, after=2)
                p.add_run().add_picture(img, width=Cm(11.6))
                p.paragraph_format.keep_with_next = True
            cp = doc.add_paragraph()
            para_format(cp, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.3, before=0, after=6)
            emit_rich(cp, '图 %d　%s' % (fig_no[0], caption), refs, size=9)
            for r in cp.runs:
                set_font(r, cn='宋体', en='Times New Roman', size=9)
        elif kind == 'pb':
            p = doc.add_paragraph()
            para_format(p, line=1.0)
            p.add_run().add_break(WD_BREAK.PAGE)
        elif kind == 'figrow':
            items = payload
            tb = doc.add_table(rows=2, cols=2)
            tb.alignment = WD_TABLE_ALIGNMENT.CENTER
            tb.autofit = False
            for ci in range(2):
                tb.columns[ci].width = Cm(6.75)
            for ci in range(2):
                cell = tb.cell(0, ci)
                cell.width = Cm(6.75)
                cp = cell.paragraphs[0]
                para_format(cp, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.0, before=2, after=1)
                fname = items[ci * 2]
                fp = os.path.join(HERE, fname)
                if os.path.exists(fp):
                    cp.add_run().add_picture(fp, width=Cm(6.5))
            for ci in range(2):
                fig_no[0] += 1
                cell = tb.cell(1, ci)
                cp = cell.paragraphs[0]
                para_format(cp, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.25, before=0, after=4)
                emit_rich(cp, '图 %d　%s' % (fig_no[0], items[ci * 2 + 1]), refs, size=9)
        elif kind == 'refs':
            ordered = [(k, REF_MAP[k]) for k in refs.order]
            for idx, (k, entry) in enumerate(ordered, 1):
                p = doc.add_paragraph()
                para_format(p, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.35, after=2)
                pf = p.paragraph_format
                pf.left_indent = Cm(0.85)
                pf.first_line_indent = Cm(-0.85)
                r = p.add_run('[%d]\t%s' % (idx, entry))
                set_font(r, size=9)

    # ---------- 目录回填（静态，页码由 fill_toc 二次写入） ----------
    toc_path = os.path.join(HERE, '_toc.txt')
    pages = {}
    if os.path.exists(toc_path):
        for line in io.open(toc_path, encoding='utf-8'):
            parts = line.rstrip('\n').split('\t')
            if len(parts) == 2:
                pages[parts[0]] = parts[1]
    new_paras = []
    for lvl, title in toc_items:
        p = doc.add_paragraph()
        para_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, line=1.3, after=1)
        pf = p.paragraph_format
        pf.left_indent = Cm(0.0 if lvl == 1 else (0.7 if lvl == 2 else 1.4))
        # 制表位：右对齐 + 点线
        pPr = p._p.get_or_add_pPr()
        tabs = OxmlElement('w:tabs')
        tab = OxmlElement('w:tab')
        tab.set(qn('w:val'), 'right'); tab.set(qn('w:leader'), 'dot')
        tab.set(qn('w:pos'), str(int(Cm(15.0).twips)))
        tabs.append(tab); pPr.append(tabs)
        r = p.add_run(title)
        set_font(r, cn='黑体' if lvl == 1 else '宋体', size=10.5, bold=(lvl == 1))
        r2 = p.add_run('\t' + pages.get(title, ''))
        set_font(r2, size=10.5)
        new_paras.append(p)
    # 目录条目插到第二个分节符段落之前（即目录区）
    for para in new_paras:
        breaks[1].addprevious(para._p)

    doc.save(OUT)
    print('saved', OUT)
    print('refs order', refs.order)
    print('toc entries', len(toc_items))



if __name__ == '__main__':
    main()
