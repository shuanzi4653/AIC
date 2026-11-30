# -*- coding: utf-8 -*-
"""把目录里的页码改成本次排版后的真实页码。

Word/LO 的 TOC 是域，转 PDF 时不一定重算，导出的页码会停在上一版；
这里按 PDF 实际页面（按目录顺序单调向后搜索，避免命中正文里的同名引用）
把 sdt 里的数字改掉，再让上层脚本重新导出一次 PDF。
"""
import re
import sys
from pathlib import Path

import docx
import pymupdf
from docx.oxml.ns import qn

ROOT = Path(r'C:\Users\12921\Desktop\ALC')
DOCX = ROOT / 'docs' / '国赛总决赛文档资源提交' / '《天窗智巡》技术报告-终稿.docx'
PDF = DOCX.with_suffix('.pdf')


def norm(s):
    return re.sub(r'\s+', '', s)


def main():
    doc = docx.Document(DOCX)
    body = doc.element.body
    paras = body.findall('.//' + qn('w:sdt') + '/' + qn('w:sdtContent') + '/' + qn('w:p'))
    if not paras:
        print('未找到目录域')
        return 1

    entries = []
    for p in paras:
        ts = p.findall('.//' + qn('w:t'))
        if len(ts) < 2:
            continue
        entries.append({'p': p, 'title': ts[-2].text or '', 'num': ts[-1]})
    print('目录条目', len(entries))

    pdf = pymupdf.open(PDF)
    pages = [norm(page.get_text()) for page in pdf]

    cursor = 2                      # 0=封面，1=目录，正文从 2 起
    fixed = 0
    for e in entries:
        key = norm(e['title'])
        found = None
        for i in range(cursor, len(pages)):
            if key in pages[i]:
                found = i
                break
        if found is None:
            print('  未命中：', e['title'])
            continue
        cursor = found
        if e['num'].text != str(found):
            print(f"  {e['title'][:22]:<24} {e['num'].text} → {found}")
            e['num'].text = str(found)
            fixed += 1

    doc.save(DOCX)
    print('修正', fixed, '条')
    return 0


if __name__ == '__main__':
    sys.exit(main())
