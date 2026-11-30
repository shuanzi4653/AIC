# -*- coding: utf-8 -*-
"""给终稿加引用标记与跳转。

做法：
- 参考文献 12 条各加一个书签 `ref1`…`ref12`（书签覆盖整段）；
- 正文引出处插入上标 [n]，包成 `<w:hyperlink w:anchor="ref1">`，
  Word / WPS 里 Ctrl+点击即跳到文末对应条目；
- 段 29 已有的 [1][2] 原本是纯文本，重写为同样样式的超链接。

引用位置按内容判定，不做全文撒网：每个标记都落在一段综述或一个论断的末尾。
"""
import re
from pathlib import Path

import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

DOC = Path(r'C:\Users\12921\Desktop\ALC\docs\国赛总决赛文档资源提交\《天窗智巡》技术报告-终稿.docx')

# 段落起始文字 → 该段末尾要挂的文献号
ANCHORS = [
    ('航空气象领域对低能见度的研究主要集中在两个方向', [4, 1, 7]),
    ('概率预报的检验与校准是另一条独立的技术线索', [5, 6, 7, 9]),
    ('工程实践中，低空飞行服务保障体系的建设重点', [3]),
    ('系统使用的气象数据分三类', [11, 12]),
    ('数据处理遵循四项约束', [1]),
    ('模型采用线性形式而非深度集成', [5, 8]),
    ('梯度提升树并未因此弃用', [10]),
    ('模型输出存在系统性高估', [9]),
    ('校准采用保序回归', [9]),
]

# 正文里已有的纯文本 [1][2] → 超链接（按内容定位，不按标题）
INLINE_KEY = '四项制度安排'


def bookmark(p, name, bid):
    start = OxmlElement('w:bookmarkStart')
    start.set(qn('w:id'), str(bid))
    start.set(qn('w:name'), name)
    end = OxmlElement('w:bookmarkEnd')
    end.set(qn('w:id'), str(bid))
    p._p.insert(0, start)
    p._p.append(end)


def ref_run(num, superscript=True):
    hl = OxmlElement('w:hyperlink')
    hl.set(qn('w:anchor'), f'ref{num}')
    r = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')
    rf = OxmlElement('w:rFonts')
    for k in ('w:ascii', 'w:hAnsi', 'w:cs'):
        rf.set(qn(k), 'Times New Roman')
    rf.set(qn('w:eastAsia'), '宋体')
    rPr.append(rf)
    if superscript:
        va = OxmlElement('w:vertAlign')
        va.set(qn('w:val'), 'superscript')
        rPr.append(va)
    sz = OxmlElement('w:sz')
    sz.set(qn('w:val'), '24')
    rPr.append(sz)
    r.append(rPr)
    t = OxmlElement('w:t')
    t.set(qn('xml:space'), 'preserve')
    t.text = f'[{num}]'
    r.append(t)
    hl.append(r)
    return hl


def main():
    doc = docx.Document(DOC)
    paras = doc.paragraphs

    # 1) 参考文献加书签
    n = 0
    for p in paras:
        t = p.text.strip()
        m = re.match(r'^\[(\d+)\]\s', t)
        if m and p.style.name == 'Normal' and len(t) > 30:
            idx = int(m.group(1))
            bookmark(p, f'ref{idx}', 900 + idx)
            n += 1
            # 顺带补两条缺失的责任者分隔点
            if t.startswith('[1] 中国民用航空局 民用航空') or t.startswith('[4] 世界气象组织 仪器'):
                for r in p.runs:
                    if '民用航空局 民用航空' in r.text:
                        r.text = r.text.replace('中国民用航空局 民用航空', '中国民用航空局. 民用航空')
                    if '世界气象组织 仪器' in r.text:
                        r.text = r.text.replace('世界气象组织 仪器', '世界气象组织. 仪器')
    print('书签', n, '个')

    # 2) 段 29 的 [1][2] 重写为超链接
    for p in paras:
        text = p.text
        if INLINE_KEY not in text or '[1]' not in text:
            continue
        # 清空原有 run，按 [n] 切分重建
        for r in list(p.runs):
            r._element.getparent().remove(r._element)
        pos = 0
        for m in re.finditer(r'\[(\d)\]', text):
            if m.start() > pos:
                r = p.add_run(text[pos:m.start()])
                r.font.size = Pt(12)
            p._p.append(ref_run(int(m.group(1))))
            pos = m.end()
        if pos < len(text):
            r = p.add_run(text[pos:])
            r.font.size = Pt(12)
        print('段 29 内联引用已转超链接')
        break

    # 3) 段末挂标记
    for head, nums in ANCHORS:
        hit = None
        for p in paras:
            if p.text.strip().startswith(head):
                hit = p
                break
        if hit is None:
            print('  未找到锚点:', head[:18])
            continue
        for num in nums:
            hit._p.append(ref_run(num))
        print(f'  {head[:16]}… → {nums}')

    doc.save(DOC)
    print('saved')


if __name__ == '__main__':
    main()
