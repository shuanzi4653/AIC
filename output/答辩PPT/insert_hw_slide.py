# -*- coding: utf-8 -*-
"""在 P8（成效）与 P9（演示）之间插入一页硬件页，并把页码统一改成 /11。"""
import re
import sys
from pathlib import Path

from pptx.util import Inches

ROOT = Path(r'C:\Users\12921\Desktop\ALC')
sys.path.insert(0, str(ROOT / 'output' / '答辩PPT'))

import deck_base as D          # noqa: E402
from pptx import Presentation  # noqa: E402

PPT = ROOT / 'docs' / '国赛总决赛文档资源提交' / '天窗智巡-答辩PPT-总决赛.pptx'
A = ROOT / 'output' / '答辩PPT' / 'v4assets'

ROWS = [
    ['项目', '实测值', '说明'],
    ['主控与存储', 'ESP32-S3-N16R8', '16 MB Flash、8 MB PSRAM'],
    ['端侧模型', '树集成 28.6 k 节点', '605 KB，与云端同特征同阈值'],
    ['单次推理', '8.7 ms', '含定档与屏刷新的端到端值'],
    ['固件与内存', '716 692 B / 24 416 B', '占程序区 22%、静态内存 7%'],
]


def main():
    prs = Presentation(str(PPT))
    n_before = len(prs.slides)
    sl = D.blank(prs)                       # 追加到末尾，稍后挪位置

    D.head(sl, '端侧节点', '08 · 硬件',
           'ESP32-S3-N16R8 · 同 28 维特征 · 同阈值表 · 四档输出；不接运行计划，无放行裁量权',
           sub='断网也能给出同一档位：用来复核，不替代中心')

    # 左：实物
    sl.shapes.add_picture(str(A / 'hw.png'), Inches(0.52), Inches(1.22),
                          width=Inches(3.85), height=Inches(3.55))
    D.rect(sl, 0.52, 1.22, 3.85, 3.55, None, D.BORDER, radius=0.02, lw=0.75)
    D.txt(sl, 0.52, 4.84, 3.90, 0.30, '样机 · 屏上 p=0.4388 / CAUTION，四档与判据同源',
          size=10.4, color=D.MUTED)

    # 左下：三个数
    nums = [('8.7 ms', '端到端推理'), ('28.6 k', '树集成节点'), ('22%', '程序区占用')]
    for i, (v, lab) in enumerate(nums):
        x = 0.52 + i * 1.30
        D.txt(sl, x, 5.42, 1.24, 0.42, v, size=22, bold=True, color=[D.BLUE, D.PURPLE, D.CYAN][i])
        D.txt(sl, x, 5.86, 1.24, 0.26, lab, size=10.2, color=D.GRAY)

    # 右上：表
    D.table(sl, 4.62, 1.22, 8.35, ROWS, [1.55, 2.85, 3.95],
            font=11.6, head_font=11.2, row_h=0.46, head_h=0.46,
            aligns=[D.PP_ALIGN.LEFT] * 3, first_bold=True)

    # 右中：两张图
    sl.shapes.add_picture(str(A / 'occupy.png'), Inches(4.62), Inches(3.72),
                          width=Inches(4.05), height=Inches(1.64))
    sl.shapes.add_picture(str(A / 'modes.png'), Inches(8.85), Inches(3.72),
                          width=Inches(4.10), height=Inches(1.66))

    # 右下：口径说明
    D.txt(sl, 4.62, 5.52, 8.30, 0.66,
          '屏上 0.7 ms 为固件内单次前向计时，8.7 ms 为含定档与屏刷新的端到端值；'
          '传感器只做设备自检，不进入判定输入。',
          size=10.6, color=D.GRAY, spacing=1.34)

    # 底部结论条（与 P3 同款）
    D.rect(sl, 0.52, 6.32, 12.29, 0.60, D.NAVY, None, radius=0.05)
    D.txt(sl, 0.74, 6.44, 11.9, 0.36,
          '定位：断链时复核同一班次，不接运行计划、无放行裁量权；样机与单机验证完成，未进机场部署。',
          size=12.6, color=D.WHITE)

    D.foot(sl, 9, 11)
    D.notes(sl, '讲什么：一句话——「中心断了，边缘还能给出同一档位，用来复核而不是替代」。\n'
                '不念什么：表格四行不念，只念 8.7 ms 和 22%。\n'
                '被问怎么答：问「两端概率一样吗」，答「档位一致、概率有偏差且方向不固定；没做全量回归，'
                '所以不声称相同」。问「为什么 0.7 和 8.7 两个数」，答「0.7 是固件内单次前向，8.7 含定档与屏刷新」。\n'
                '不许说：已部署机场 —— 现状是样机与单机验证完成。')

    # 移到第 9 位（P8 之后）
    lst = prs.slides._sldIdLst
    ids = list(lst)
    el = ids[-1]
    lst.remove(el)
    lst.insert(8, el)

    # 页码统一 /11
    for i, s in enumerate(prs.slides, start=1):
        for sh in s.shapes:
            if not sh.has_text_frame:
                continue
            t = sh.text_frame.text.strip()
            if re.fullmatch(r'\d{2}\s*/\s*\d{2}', t):
                p = sh.text_frame.paragraphs[0]
                if p.runs:
                    p.runs[0].text = f'{i:02d} / 11'
                    for r in p.runs[1:]:
                        r.text = ''

    prs.save(str(PPT))
    print('slides', n_before, '->', len(prs.slides))


if __name__ == '__main__':
    main()
