# -*- coding: utf-8 -*-
"""半决赛稿 → 终稿：格式统一 + 插入四图 + 图号重编。

格式依据 `2026AIC-算法主题赛-作品方案模板示例.doc`：
    正文小四宋体、单倍行距；各级标题粗体且字号递减；页面 A4、边距 2.5/2.5/3/3。
    图题与表题五号宋体居中。

只改第三章之后的排版与插图，第一章「选题缘起 / 运行形态 / 覆盖边界 / 判据缺口」
与「作品简介」一字不动（只跟随全局字体字号，不改文字）。
"""
import copy
import re
import shutil
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

ROOT = Path(r'C:\Users\12921\Desktop\ALC')
SRC = ROOT / '.run' / 'doc' / '2026AIC-算法主题赛-作品方案半决赛修正稿.docx'
DST = ROOT / 'docs' / '国赛总决赛文档资源提交' / '《天窗智巡》技术报告-终稿.docx'
FIG = ROOT / 'output' / '技术报告图' / 'naked'

SONG = '宋体'
LATIN = 'Times New Roman'

# 四张新图：在“哪个段落之前”插入，题注文字
INSERTS = [
    # (锚点段落文本前缀, 图片, 题注, 宽度 cm)
    ('3. 模型形式的选择依据', 'fig-roc.png',
     '图 %d　ROC 曲线：测试集 AUC 0.9488，阈值 0.25 处真阳率 0.959、假阳率 0.193', 10.8),
    ('3. 模型形式的选择依据', 'fig-cm.png',
     '图 %d　混淆矩阵：测试集 45 490 条、阈值 0.25；漏判 124 班、空报 8 216 班', 10.6),
    ('（三）概率校准与阈值确定', 'fig-cmp.png',
     '图 %d　模型形式对比（三站尺度）：树集成与线性形式的 TS 评分均低于持续性预报', 10.2),
    ('校准后的概率设置两条阈值', 'fig-cal.png',
     '图 %d　概率校准（校准前）：原始输出与实际发生频率的对应关系，各档位均低于对角线', 10.4),
]


# 正文引出句：让新增图在正文里各有对应（不新增段落，只在原句末尾续写，控制篇幅）
TEXT_EDITS = [
    ('特征共 28 维，分四组', '模型在测试集上的排序能力与阈值处的分类取舍分别见图 3、图 4。'),
    ('梯度提升树并未因此弃用', '两者的 TS 评分对比见图 5。'),
    ('模型输出存在系统性高估', None),   # 该段改“（表 3-3）”为“（表 3-3、图 6）”
]

# 现有图题的题注起始文字（用于按顺序重编）
NEW_START = 3          # 新图从图 3 开始编号

# ---------- 端侧节点小节（第四章末尾新增，表 4-4）----------
HW_HEAD = '（六）端侧节点的离线复核'
HW_PARAS = [
    '判定结论由中心侧生成，其可用性仍依赖链路。为在链路中断或受限时仍能复核同一班次，'
    '系统另设端侧节点：以与云端相同的 28 维特征、相同的归一化方式与相同的阈值表独立计算一次，'
    '输出同一套四档判决，供现场与中心结论比对。节点不接入运行计划，不具备放行裁量权，'
    '其定位是复核而非替代。',
    '端侧节点的实测占用与推理开销见表 4-4。受算力与内存约束，端侧不采用与云端相同的 28 维线性形式，'
    '改用 28.6 k 节点的树集成形式。该形式推理时只需逐节点比较，不涉及浮点矩阵运算，单次推理 8.7 ms，'
    '屏显刷新在目视检查中未见滞后。传感器仅提供温湿度读数用于设备自检，不参与判定输入，'
    '以免设备健康数据混入气象判据。',
]
HW_FORM = ('节点为 100 mm × 100 mm × 100 mm 的独立盒体：1.9 英寸 170×320 屏朝上固定于盒盖内侧，'
           '主控与传感器板平铺于盒底，盒壁仅开一个 φ10 走线孔供电与烧录，整机由一节 18650 电池供电，'
           '物料成本约 372 元。盒体不设对外接口，数据经单板自带的 USB 串口注入，用于自检与复现。')
TRIMS = [('第四，在正样本稀疏的场景中，校准与判据编排的收益高于模型形式的复杂化。本研究两轮模型调整的数据支持这一判断。', '第四，在正样本稀疏的场景中，校准与判据编排的收益高于模型形式的复杂化。'), ('但会使判定结果无法拆分到来源，也就无法在出现偏差时定位成因。分列处理是本系统的一项基本设计。', '但会使判定结果无法拆分到来源，无法定位偏差成因。分列处理是本系统的基本设计。'), ('该事实记录于模型文件的 provenance 字段，并在附录中列明。', '该事实记录于模型文件的 provenance 字段。'), ('将 100—300 km 的观测空缺压缩至 30 km 以内，使插值由主要手段退回为兜底手段。', '将 100—300 km 的观测空缺压缩至 30 km 以内，使插值退为兜底手段。'), ('在此样本量下，模型结构的调整对评分影响有限，改善前提是增加极端样本。', '该样本量下，模型结构调整对评分影响有限，改善前提是增加极端样本。')]
HW_CAP = '表 4-4　端侧节点的实测占用与推理开销'
HW_ROWS = [
    ('项目', '实测值', '说明'),
    ('主控与存储', 'ESP32-S3-N16R8', '16 MB Flash、8 MB PSRAM'),
    ('端侧模型', '树集成 28.6 k 节点', '605 KB，与云端同特征同阈值'),
    ('单次推理', '8.7 ms', '四档判决，屏显 170×320'),
    ('固件与内存', '716 692 B / 24 416 B', '占程序区 22%、静态内存 7%'),
]
HW_W = (2.8, 4.9, 7.9)
HW_TAIL = ('端侧的验证范围限于单机自检：3 条自检样本在两端得到相同档位，概率存在偏差且方向不固定。'
           '系统未作全量一致性回归，因此不主张两端概率相等；节点亦未进入机场部署。'
           '当前状态为样机与单机验证完成，其结论用于现场比对，不构成放行依据。')


def set_run_font(run, size=None, bold=None, name_latin=LATIN, name_ea=SONG):
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = rPr.makeelement(qn('w:rFonts'), {})
        rPr.insert(0, rFonts)
    rFonts.set(qn('w:ascii'), name_latin)
    rFonts.set(qn('w:hAnsi'), name_latin)
    rFonts.set(qn('w:eastAsia'), name_ea)
    rFonts.set(qn('w:cs'), name_latin)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold


def style_paragraph(p, first_indent=True, size=12.0, align=None, space_before=0, space_after=0,
                    line=1.0, bold=None, center=False):
    pf = p.paragraph_format
    pf.line_spacing = line
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.first_line_indent = Pt(size * 2) if first_indent else Pt(0)
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align is not None:
        p.alignment = align
    for r in p.runs:
        set_run_font(r, size=size, bold=bold)



def chapter_breaks(doc):
    """每个一级标题另起一页。

    文档里原有的分页是「上一段末尾插 w:br type=page」，逐处判断容易漏；
    统一改成在 Heading 1 上设 pageBreakBefore，再把正文里的 run 级分页符清掉，
    否则两者叠加会多出空白页。封面那段带 sectPr，不能动。
    """
    total = 0
    for p in doc.paragraphs:
        if p.style is None or p.style.name != 'Heading 1':
            continue
        p.paragraph_format.page_break_before = True
        total += 1
        print('  章首分页：', p.text.strip()[:20])

    removed = 0
    for p in doc.paragraphs:
        if p._p.find(qn('w:pPr')) is not None and p._p.pPr.find(qn('w:sectPr')) is not None:
            continue                                   # 带分节符的封面段，跳过
        for r in p.runs:
            for br in r._element.findall(qn('w:br')):
                if br.get(qn('w:type')) == 'page':
                    r._element.remove(br)
                    removed += 1
    print(f'  一级标题 {total} 个已设为段前分页，清除旧分页符 {removed} 处')


def insert_hardware(doc):
    """在第四章末尾插入端侧节点小节：标题 + 两段 + 表 4-4 + 一段边界说明。

    表格直接复用文档里已有的 5 行 3 列三线表作模板（深拷贝后换字），
    避免自建表格时边框、单元格边距与全文不一致。
    """
    from docx.table import Table

    anchor = None
    for p in doc.paragraphs:
        if p.text.strip() == '五、应用成效':
            anchor = p
            break
    if anchor is None:
        print('  端侧小节锚点未找到（五、应用成效）')
        return

    def new_para(text='', style='Normal'):
        p = doc.add_paragraph()
        p.style = doc.styles[style]
        if text:
            p.add_run(text)
        return p

    h = new_para(HW_HEAD, 'Heading 2')
    anchor._p.addprevious(h._p)
    for t in HW_PARAS:
        anchor._p.addprevious(new_para(t)._p)

    anchor._p.addprevious(new_para(HW_FORM)._p)

    cap = new_para(HW_CAP)
    anchor._p.addprevious(cap._p)

    tpl = None
    for tb in doc.tables:
        if len(tb.rows) == len(HW_ROWS) and len(tb.columns) == 3:
            tpl = tb
            break
    if tpl is None:
        print('  未找到 5 行 3 列三线表模板')
        return

    tbl = copy.deepcopy(tpl._tbl)
    cap._p.addnext(tbl)
    tb = Table(tbl, doc)

    for ri, row in enumerate(HW_ROWS):
        for ci, val in enumerate(row):
            cell = tb.cell(ri, ci)
            for extra in cell.paragraphs[1:]:
                extra._p.getparent().remove(extra._p)
            p0 = cell.paragraphs[0]
            if p0.runs:
                p0.runs[0].text = val
                for r in p0.runs[1:]:
                    r.text = ''
            else:
                p0.add_run(val)
            p0.paragraph_format.first_line_indent = Pt(0)

    grid = tbl.find(qn('w:tblGrid'))
    for gc, w in zip(grid.findall(qn('w:gridCol')), HW_W):
        gc.set(qn('w:w'), str(int(w * 567)))
    for ri in range(len(HW_ROWS)):
        for ci, w in enumerate(HW_W):
            tb.cell(ri, ci).width = Cm(w)

    tail = new_para(HW_TAIL)
    tbl.addnext(tail._p)
    print(f'  端侧小节：1 标题 + {len(HW_PARAS)} 段 + 表 4-4（{len(HW_ROWS)} 行）+ 1 段')


def main():
    DST.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC, DST)
    doc = docx.Document(DST)

    # ---------- 0. 端侧节点小节（先插入，后面的格式归一才会覆盖到它）----------
    insert_hardware(doc)
    chapter_breaks(doc)

    # ---------- 0.1 版本号同步：附录两处 v1.1.1 → 当前版本 ----------
    for p in doc.paragraphs:
        if 'v1.1.1' in p.text:
            for r in p.runs:
                if 'v1.1.1' in r.text:
                    r.text = r.text.replace('v1.1.1', 'v1.1.6')
            if 'v1.1.1' in p.text:                     # 跨 run 的情形：整段重建
                new_t = p.text.replace('v1.1.1', 'v1.1.6')
                if p.runs:
                    for r in p.runs[1:]:
                        r.text = ''
                    p.runs[0].text = new_t
            print('  版本同步:', p.text.strip()[:40])

    # ---------- 1. 样式定义归一 ----------
    st = doc.styles
    for nm, size, bold in (('Normal', 12.0, False), ('Heading 1', 16.0, True),
                           ('Heading 2', 14.0, True), ('Heading 3', 12.0, True)):
        s = st[nm]
        s.font.size = Pt(size)
        s.font.bold = bold
        s.font.name = LATIN
        f = s.font.element.rPr
        rFonts = f.rFonts
        rFonts.set(qn('w:ascii'), LATIN)
        rFonts.set(qn('w:hAnsi'), LATIN)
        rFonts.set(qn('w:eastAsia'), SONG)
        s.paragraph_format.line_spacing = 1.0

    # ---------- 1.5 页眉：首页（封面）不显示页眉；其余缩字号收空格 ----------
    if doc.sections:
        doc.sections[0].different_first_page_header_footer = True
    for sec in doc.sections:
        for hp in sec.header.paragraphs:
            for r in hp.runs:
                if r.text and not r.text.strip() and len(r.text) > 4:
                    r.text = ' ' * 6
                elif r.text.strip():
                    set_run_font(r, size=9.0, bold=False)

    # ---------- 2. 逐段格式 ----------
    caption_re = re.compile(r'^(图|表)\s*\d')
    for p in doc.paragraphs:
        t = p.text.strip()
        name = p.style.name if p.style is not None else 'Normal'
        if not t:
            continue
        if name == 'Heading 1':
            style_paragraph(p, first_indent=False, size=16.0, bold=True,
                            space_before=12, space_after=6)
        elif name == 'Heading 2':
            style_paragraph(p, first_indent=False, size=14.0, bold=True,
                            space_before=6, space_after=4)
            p.paragraph_format.keep_with_next = True
        elif name == 'Heading 3':
            style_paragraph(p, first_indent=False, size=12.0, bold=True,
                            space_before=4, space_after=3)
            p.paragraph_format.keep_with_next = True
        elif name == '标题样式':
            style_paragraph(p, first_indent=False, size=22.0, bold=True, center=True,
                            space_before=12, space_after=12)
        elif caption_re.match(t):
            style_paragraph(p, first_indent=False, size=10.5, bold=False, center=True,
                            space_before=3, space_after=6)
            if t.startswith('表'):
                p.paragraph_format.keep_with_next = True
        elif t in ('目  录', '目录'):
            style_paragraph(p, first_indent=False, size=22.0, bold=True, center=True,
                            space_before=6, space_after=12)
        else:
            style_paragraph(p, first_indent=True, size=12.0, bold=False)

    # 表格：表头行跨页重复、行内不拆页；表题与表格同页
    from docx.oxml import OxmlElement
    for tb in doc.tables:
        tbl = tb._tbl
        for i, tr in enumerate(tbl.tr_lst):
            trPr = tr.get_or_add_trPr()
            if trPr.find(qn('w:cantSplit')) is None:
                trPr.append(OxmlElement('w:cantSplit'))
            if i == 0 and trPr.find(qn('w:tblHeader')) is None:
                trPr.append(OxmlElement('w:tblHeader'))

    # 所有标题与下段同页，避免标题落在页脚
    for p_ in doc.paragraphs:
        if p_.style is not None and p_.style.name.startswith('Heading'):
            p_.paragraph_format.keep_with_next = True

    # 小表（≤8 行）整体不拆页：除末行外所有单元格段落 keep_with_next
    for tb in doc.tables:
        if len(tb.rows) <= 8:
            for tr in tb.rows[:-1]:
                for cell in tr.cells:
                    for cp in cell.paragraphs:
                        cp.paragraph_format.keep_with_next = True

    # 表格内文字：五号、不加粗
    for tb in doc.tables:
        for row in tb.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    for r in p.runs:
                        set_run_font(r, size=10.5, bold=False)

    # ---------- 4. 原图题重编：图 3..11 → 图 7..15 ----------
    shift = len(INSERTS)              # 新图占掉的编号数量
    pat = re.compile(r'^图\s*(\d+)(.*)$')
    for p in doc.paragraphs:
        t = p.text.strip()
        m = pat.match(t)
        if not m:
            continue
        old = int(m.group(1))
        if old < NEW_START:               # 图 1、图 2 不动
            continue
        new = old + shift
        # 重写 run 文本（保留首个 run 的格式）
        tail = m.group(2)
        if p.runs:
            p.runs[0].text = f'图 {new}{tail}'
            for r in p.runs[1:]:
                r.text = ''
        print(f'  重编 图{old} → 图{new}')

    # 口径修正：表 3-3 / 图 6 用的是全国 ml-v3（线性）测试集，原文写“树集成模型”与第 88、124 段冲突
    for p_ in doc.paragraphs:
        if p_.text.strip().startswith('树集成模型的输出存在系统性高估'):
            for r in p_.runs:
                if '树集成模型的输出存在系统性高估' in r.text:
                    r.text = r.text.replace('树集成模型的输出存在系统性高估', '模型输出存在系统性高估')
            print('  口径修正: 树集成模型 → 模型')
            break

    # ---------- 2.5 正文引出句 ----------
    for head, extra in TEXT_EDITS:
        target = None
        for p in doc.paragraphs:
            if p.text.strip().startswith(head):
                target = p; break
        if target is None:
            print('  引出句锚点未找到:', head[:14]); continue
        if extra:
            last = target.runs[-1] if target.runs else target.add_run('')
            last.text = last.text + extra
            print('  续写:', head[:12], '→', extra[:20])
        else:
            old = target.text
            new = old.replace('（表 3-3）', '（表 3-3、图 6）')
            if new != old and target.runs:
                for r in target.runs[1:]:
                    r.text = ''
                target.runs[0].text = new
                print('  改写: （表 3-3）→（表 3-3、图 6）')
            else:
                print('  改写未命中:', head[:14])

    # 图 2 题注精简（原题注折行后只剩一个“列”字）
    for p in doc.paragraphs:
        if p.text.strip().startswith('图 2　气象监测页：在飞实况、低能见度模型卡'):
            newt = '图 2　气象监测页：在飞实况、低能见度模型卡与机场净空'
            if p.runs:
                for r in p.runs[1:]:
                    r.text = ''
                p.runs[0].text = newt
                print('  题注精简: 图 2')

    # ---------- 3. 插入四张图 ----------
    body = doc.element.body

    def find_para(prefix):
        for p in doc.paragraphs:
            if p.text.strip().startswith(prefix):
                return p
        raise SystemExit('锚点找不到：' + prefix)

    # 先算好每张图的最终编号：新图 3,4,5,6，其后原图整体后移 4
    num = NEW_START
    for prefix, img, cap_tpl, cap_w in INSERTS:
        anchor = find_para(prefix)
        # 图片段
        pic_p = doc.add_paragraph()
        pic_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pic_p.paragraph_format.space_before = Pt(6)
        pic_p.paragraph_format.space_after = Pt(3)
        pic_p.paragraph_format.first_line_indent = Pt(0)
        pic_p.paragraph_format.line_spacing = 1.0
        pic_p.paragraph_format.keep_with_next = True     # 图与题注同页
        pic_p.add_run().add_picture(str(FIG / img), width=Cm(cap_w))
        anchor._p.addprevious(pic_p._p)

        # 题注段
        cap_p = doc.add_paragraph()
        cap_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap_p.paragraph_format.space_before = Pt(0)
        cap_p.paragraph_format.space_after = Pt(8)
        cap_p.paragraph_format.first_line_indent = Pt(0)
        cap_p.paragraph_format.line_spacing = 1.0
        r = cap_p.add_run(cap_tpl % num)
        set_run_font(r, size=10.5, bold=False)
        anchor._p.addprevious(cap_p._p)
        print(f'  插入 图 {num} <- {img}  (before {prefix})')
        num += 1

    # ---------- 5. 正文里的图号引用（跳过图题段落，否则会把重编后的“图 11”二次改成“图 15”）----------
    cap_head = re.compile(r'^图\s*\d')
    for p in doc.paragraphs:
        t = p.text
        if cap_head.match(t.strip()) or '图 11' not in t:
            continue
        new_t = t.replace('图 11', f'图 {11 + shift}')
        if p.runs:
            for r in p.runs[1:]:
                r.text = ''
            p.runs[0].text = new_t
            print('  正文引用 图 11 →', f'图 {11 + shift}')

    # ---------- 5.2 第六章去冗：删复述性小句，让六章收在本页（否则末段 2 行单独占一页）----------
    for old_s, new_s in TRIMS:
        done = False
        for p_ in doc.paragraphs:
            if old_s not in p_.text:
                continue
            t = p_.text.replace(old_s, new_s)
            for r in p_.runs[1:]:
                r.text = ''
            p_.runs[0].text = t
            print(f'  精简 {len(old_s)} → {len(new_s)} 字')
            done = True
            break
        if not done:
            print('  未命中精简单句：', old_s[:14])

    # ---------- 5.5 架构段补一句，把端侧节点挂进系统结构，避免像后贴上去的 ----------
    for p_ in doc.paragraphs:
        if p_.text.strip().startswith('系统采用三层结构'):
            tail = '另配端侧节点一台，用于链路受限时的现场复核，不参与服务端部署。'
            if tail not in p_.text:
                last = p_.runs[-1] if p_.runs else p_.add_run('')
                last.text = last.text + tail
                print('  架构段补端侧节点一句')
            break

    # ---------- 6. 五（一）段落压一句、图 11 收窄，避免该页只剩三分之一就被图挤到下一页 ----------
    for p_ in doc.paragraphs:
        if not p_.text.strip().startswith('系统部署于公网'):
            continue
        old_t = p_.text
        new_t = old_t  # 原文保留（压缩版会丢掉八段名称，收益不足，不改）
        if new_t != old_t:
            for r in p_.runs[1:]:
                r.text = ''
            p_.runs[0].text = new_t
            print(f'  压缩五（一）段：{len(old_t)} → {len(new_t)} 字')
        break

    for p_ in doc.paragraphs:
        if p_.text.strip().startswith('图 11　下钻至沈阳市'):
            for r in p_.runs[1:]:
                r.text = ''
            p_.runs[0].text = '图 11　下钻至沈阳市：作用域切换后判据与阈值不变'
            print('  图 11 题注压为一行')
            break

    # 图 11、图 12 由 15 cm 收到 10.8 cm（与图 3 同宽）：15 cm 时两张合计 538 pt，
    # 必被整块挤到下一页，上一页只剩五（一）一段（留 215 pt 空白）；收到 10.8 后图 11 落回该页
    narrow = 0
    for sh in doc.inline_shapes:
        if narrow >= 2:                                # 只改图 11、图 12，图 13 也是 14.05 cm
            break
        if abs(sh.width.cm - 14.04) < 0.08 or abs(sh.width.cm - 14.03) < 0.08:
            ratio = sh.height.cm / sh.width.cm        # 先算比例再改宽度，否则图会被压扁
            sh.width = Cm(10.8)
            sh.height = Cm(10.8 * ratio)
            narrow += 1
    print(f'  图 11/12 收到 10.8 cm（{narrow} 张）')

    doc.save(DST)
    print('saved', DST)


if __name__ == '__main__':
    main()
