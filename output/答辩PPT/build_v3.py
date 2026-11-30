# -*- coding: utf-8 -*-
"""天窗智巡 · 总决赛答辩 PPT v3（10 页）

约束：讲述 4 分 30 秒 + 演示视频 3 分钟 = 7 分 30 秒。
原则：每页一个结论做标题；主体是实拍截图、图、表；正文只留注解。
字体：微软雅黑（答辩机非本机，按 WPS 通用字体走）。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deck_base
deck_base.FONT = '微软雅黑'
deck_base.NUMFONT = '微软雅黑'

from deck_base import *  # noqa: E402,F401,F403
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR  # noqa: E402
from PIL import Image  # noqa: E402

SHOT = os.path.join(HERE, 'shots-live')
OUT = os.path.join(HERE, '天窗智巡-答辩PPT-v3.pptx')
TOTAL = 10

prs = new_deck()


def pic(sl, path, x, y, w=None, h=None):
    if not os.path.isabs(path):
        path = os.path.join(SHOT, path) if os.path.exists(os.path.join(SHOT, path)) \
            else os.path.join(FIG, path)
    iw, ih = Image.open(path).size
    if w and not h:
        h = w * ih / iw
    elif h and not w:
        w = h * iw / ih
    sl.shapes.add_picture(path, Inches(x), Inches(y), width=Inches(w), height=Inches(h))
    return w, h


def cap(sl, x, y, w, s, size=10.2, color=MUTED):
    txt(sl, x, y, w, 0.28, s, size=size, color=color)


# ============================================================ P1 封面
sl = blank(prs)
bar(sl, 0, 0, W, H, NAVY)
sl.shapes.add_picture(os.path.join(HERE, 'cover_bg.png'), Inches(0), Inches(0),
                      width=Inches(W), height=Inches(H))
mask = rect(sl, 0, 0, W, H, NAVY, None, radius=0)
_sp = mask.fill._xPr
_sf = _sp.find(qn('a:solidFill'))
if _sf is not None:
    _c = _sf.find(qn('a:srgbClr'))
    if _c is not None:
        _al = etree.SubElement(_c, qn('a:alpha'))
        _al.set('val', '72000')
bar(sl, 0, 0, 0.16, H, CYAN)

txt(sl, 0.95, 0.92, 9.2, 0.4, '2026 年第八届全球校园人工智能算法精英大赛 · 算法主题赛（智慧气象）',
    size=15, color=RGBColor(0x8F, 0xAB, 0xD8))
txt(sl, 0.92, 1.64, 8.6, 1.3, '天窗智巡', size=64, bold=True, color=WHITE, spacing=0.95)
txt(sl, 0.95, 2.76, 8.6, 0.56, '低空交通协同运行管理系统', size=30, bold=True,
    color=RGBColor(0x7F, 0xC8, 0xE8), spacing=1.0)
txt(sl, 0.95, 3.66, 7.8, 0.86,
    '把一帧气象数据，换算成一条**可复核的放行结论**\n判据、几何、处置三层解耦；模型只能收紧，不能放宽',
    size=18, color=RGBColor(0xC8, 0xD4, 0xEA), spacing=1.42)

for i, (n, lab) in enumerate([('319', '覆盖城市'), ('492', '低空航线'),
                              ('0.9488', '测试集 AUC'), ('0.1%', '处置代价占比')]):
    x = 0.95 + i * 2.42
    sz = 46 if len(n) < 5 else 38
    txt(sl, x, 4.88, 2.2, 0.72, n, size=sz, bold=True, color=WHITE, spacing=0.9)
    txt(sl, x, 5.68, 2.2, 0.28, lab, size=13, color=RGBColor(0x8F, 0xAB, 0xD8))

bar(sl, 0.95, 6.42, 3.4, 0.02, RGBColor(0x3A, 0x55, 0x8E))
txt(sl, 0.95, 6.56, 9.6, 0.34,
    '知之队　·　参赛编号 AIC-2026-41989115　·　tianchuang.shuanzi.site',
    size=13.5, color=RGBColor(0x9F, 0xB3, 0xD8))
notes(sl, '讲什么：不念标题。一句话——「飞行汽车已经能飞，今天回答它能不能按时刻表飞。」\n'
          '不念什么：四个数字只指一下，说「规模与效果，后面都有出处」。\n'
          '被问：数据时次？「2026-11-24 的运行帧，报告里都标了。」')

# ============================================================ P2 背景
sl = blank(prs)
foot(sl, 2, TOTAL)
head(sl, '行业背景', '01 · 背景',
     '2024—2026 的公开节点；航展部分按主办方与展方已公布的计划引用',
     sub='飞行汽车已进入取证与产线，卡点转到「每天飞不飞」')

axis_y = 2.16
bar(sl, 1.70, axis_y, 9.90, 0.032, RGBColor(0xC7, 0xD2, 0xE6))
nodes = [('2024.11', '第十五届航展', '「陆地航母」首次公开飞行\n广汽 GOVE 首次底盘起飞', BLUE),
         ('2025.05', '生产许可受理', '小鹏汇天飞行体 PC 申请\n获民航中南局受理', PURPLE),
         ('2025.09', '产线与首架机', '汇天工厂竣工、试产下线\n沃飞 AE200-100 下线', CYAN),
         ('2026.07', '民用航空法施行', '16 章 262 条\n增设「发展促进」专章', GREEN),
         ('2026.12', '第十六届航展', '按公布：12 号馆整馆\n用于 eVTOL（展前计划）', ORANGE)]
for i, (d, t, body, col) in enumerate(nodes):
    x = 1.95 + i * 2.42
    bar(sl, x - 0.004, axis_y - 0.30, 0.018, 0.30, RGBColor(0xC7, 0xD2, 0xE6))
    dot = sl.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x - 0.075), Inches(axis_y - 0.075),
                              Inches(0.15), Inches(0.15))
    dot.fill.solid(); dot.fill.fore_color.rgb = col
    dot.line.color.rgb = WHITE; dot.line.width = Pt(1.8)
    dot.shadow.inherit = False
    txt(sl, x - 1.10, axis_y - 0.70, 2.20, 0.28, d, size=13, bold=True, color=col, align=PP_ALIGN.CENTER)
    txt(sl, x - 1.10, axis_y + 0.16, 2.20, 0.28, t, size=11.6, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
    txt(sl, x - 1.10, axis_y + 0.48, 2.20, 0.66, body, size=9.6, color=GRAY,
        align=PP_ALIGN.CENTER, spacing=1.24)

# 两条对照带
y0 = 3.34
rect(sl, M, y0, 6.05, 1.42, CARD, BORDER, radius=0.05)
txt(sl, M + 0.24, y0 + 0.14, 3.0, 0.28, '运输航空', size=13.5, bold=True, color=BLUE)
txt(sl, M + 0.24, y0 + 0.50, 5.5, 0.28, '能见度 800—3000 m：按 RVR 提高盲降标准', size=10.6, color=GRAY)
bar(sl, M + 0.24, y0 + 0.94, 5.55, 0.16, RGBColor(0xE3, 0xE9, 0xF4))
bar(sl, M + 0.24, y0 + 0.94, 5.55 * 0.66, 0.16, RGBColor(0x7E, 0xA6, 0xD8))
txt(sl, M + 0.24, y0 + 1.14, 5.5, 0.26, '继续运行', size=10.2, color=BLUE, align=PP_ALIGN.RIGHT)

rect(sl, 6.76, y0, 6.05, 1.42, RGBColor(0xFD, 0xF6, 0xF4), RGBColor(0xE8, 0xC8, 0xBE), radius=0.05)
txt(sl, 7.00, y0 + 0.14, 3.0, 0.28, '低空走廊', size=13.5, bold=True, color=RED)
txt(sl, 7.00, y0 + 0.50, 5.5, 0.28, '未装仪表着陆：能见度一掉，整条航段不成立', size=10.6, color=GRAY)
bar(sl, 7.00, y0 + 0.94, 5.55, 0.16, RGBColor(0xE3, 0xE9, 0xF4))
bar(sl, 7.00, y0 + 0.94, 5.55, 0.16, RGBColor(0xD9, 0x8A, 0x7C))
txt(sl, 7.00, y0 + 1.14, 5.5, 0.26, '整条停飞', size=10.2, color=RED, align=PP_ALIGN.RIGHT)

rect(sl, M, 5.02, 12.29, 1.28, RGBColor(0x12, 0x22, 0x44), radius=0.05)
txt(sl, M + 0.30, 5.18, 11.7, 1.0,
    '取证不等于能运营：TC / PC 是航空器的证，飞不飞还要空域、时刻与气象同时成立。\n'
    '**常态化运行的第一道约束是气象放行判断**——这正是既有航空气象产品没覆盖的一层。',
    size=15.5, color=WHITE, spacing=1.45)

txt(sl, M, 6.52, 12.29, 0.3,
    '已公开：航展飞行、PC 受理、产线下线、民航法施行。未公开：12 月航展的实际展品与演示。',
    size=10.2, color=MUTED)

notes(sl, '讲什么：一句「两年从航展飞一圈，走到产线下线与法规定位」，再指两条带子：一条继续飞、一条整条停。\n'
          '不念什么：五个日期不逐个念，挑 2025 下线与 2026 年 7 月民航法。\n'
          '被问：12 月航展数据？「按主办方 10 月发布会与展方公开计划引用，标了『拟』。」')

# ============================================================ P3 问题
sl = blank(prs)
foot(sl, 3, TOTAL)
head(sl, '问题缺口', '02 · 问题',
     '地面站测 10 m 风，雷达看雨团内部，300—1000 m 巡航层两头都不覆盖',
     sub='一条 300 km 的走廊，中段 200 km 不在任何观测里')

y = 1.18
box_y, box_h = y + 0.04, 0.80
rect(sl, M, box_y, 2.35, box_h, WHITE, BLUE, radius=0.05, lw=1.3)
txt(sl, M, box_y + 0.12, 2.35, 0.28, '起飞机场', size=13, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
txt(sl, M, box_y + 0.46, 2.35, 0.26, '本场实测 ≈ 10 km', size=10.8, color=GRAY, align=PP_ALIGN.CENTER)
rect(sl, W - M - 2.35, box_y, 2.35, box_h, WHITE, BLUE, radius=0.05, lw=1.3)
txt(sl, W - M - 2.35, box_y + 0.12, 2.35, 0.28, '降落机场', size=13, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
txt(sl, W - M - 2.35, box_y + 0.46, 2.35, 0.26, '本场实测 ≈ 10 km', size=10.8, color=GRAY, align=PP_ALIGN.CENTER)
mx, mw = M + 2.52, W - 2 * M - 5.04
rect(sl, mx, box_y, mw, box_h, RGBColor(0xFA, 0xFB, 0xFE), RGBColor(0xC2, 0xCB, 0xDF), radius=0.05, lw=1.1)
txt(sl, mx, box_y + 0.10, mw, 0.30, '航路中段 100—300 km', size=14, bold=True,
    color=RGBColor(0x8A, 0x4A, 0x3A), align=PP_ALIGN.CENTER)
txt(sl, mx, box_y + 0.46, mw, 0.28, '无直接观测 · 平流雾多发 · 只能插值', size=11.2,
    color=RGBColor(0x9A, 0x6A, 0x5A), align=PP_ALIGN.CENTER)

rows = [['气象产品', '空间尺度', '更新', '对走廊中段的描述能力'],
        ['机场终端预报', '起降端约 10 km', '逐时', '不覆盖'],
        ['区域数值模式', '约 9 km 网格', '逐时', '给出网格均值，非航路值'],
        ['雷达组合反射率', '1 km 级像元', '6—10 min', '回波形态，不含能见度']]
table(sl, M, 2.18, 6.42, rows, [1.45, 1.35, 0.85, 2.25], font=10.8, head_font=10.2,
      row_h=0.44, head_h=0.42, aligns=[PP_ALIGN.LEFT] * 4, first_bold=True)
txt(sl, M, 4.12, 6.42, 0.30, '三类产品各自到边界就停，都不输出「某班次此刻能不能飞」。',
    size=10.4, color=MUTED)

pic(sl, '10-态势-绕飞帧.png', 7.10, 2.14, w=5.20)
rect(sl, 7.10, 2.14, 5.20, 3.25, None, BORDER, radius=0.01, lw=0.75)
txt(sl, 7.10, 5.44, 5.20, 0.26, '态势页 · 492 条航线、105 架在飞，城市点铺满而走廊中段是空的',
    size=9.8, color=MUTED)

rect(sl, M, 5.72, 12.29, 0.70, RGBColor(0x12, 0x22, 0x44), radius=0.05)
txt(sl, M + 0.30, 5.82, 11.7, 0.48,
    '缺的不是数据，是**从数据到动作的那一步**：阈值、走廊几何、时刻窗分属三个系统。',
    size=14.6, color=WHITE)

notes(sl, '讲什么：先指走廊图——两端各有站，中间两百公里没人管；再指右侧系统截图：地图上城市点很密，但走廊中段没有任何点。\n'
          '不念什么：表格四行不逐行念，落到「都不输出某班次能不能飞」。\n'
          '被问：为什么不用卫星？「极轨过境 6—12 小时，雾的生消是小时级。」')

# ============================================================ P4 方案
sl = blank(prs)
foot(sl, 4, TOTAL)
head(sl, '技术链路', '03 · 方案',
     '每段只读上一段的输出；任一段可停用，下游走降级路径',
     sub='五段串联：从一帧数据到一条可执行的处置')

pic(sl, 'fig-chain.png', M, 1.18, w=7.18)
txt(sl, M, 1.18 + 7.18 * 1398 / 2100 + 0.05, 7.18, 0.26,
    '链路图：观测同化 → 概率推断 → 阈值判据 → 绕飞几何 → 班次处置', size=9.8, color=MUTED)

pic(sl, 't-推演.png', 8.02, 1.18, w=4.78)
rect(sl, 8.02, 1.18, 4.78, 2.99, None, BORDER, radius=0.01, lw=0.75)
txt(sl, 8.02, 4.21, 4.78, 0.26, '推演页 · 同一个班次，五段逐段展开、可折叠', size=9.6, color=MUTED)

items = [('三段分层', '采集 / 计算 / 呈现，部署两个 systemd 单元', BLUE),
         ('三层解耦', '判据 / 几何 / 处置，迁移只换特征集与阈值表', PURPLE),
         ('单一常量源', '15/35/45/60 dBZ、风险分、概率阈值全仓一处定义', CYAN)]
for i, (t, body, col) in enumerate(items):
    yy = 4.50 + i * 0.52
    bar(sl, 8.02, yy + 0.03, 0.045, 0.40, col)
    txt(sl, 8.18, yy, 1.35, 0.26, t, size=10.6, bold=True, color=col)
    txt(sl, 8.18, yy + 0.24, 4.62, 0.24, body, size=9.4, color=GRAY)

notes(sl, '讲什么：先讲链路图五段，再指右侧截图——「这就是五段落到界面上的样子，一段一行，能展开」。\n'
          '不念什么：右侧三行不念，只提「单一定义」这一条。\n'
          '被问：为什么不上微服务？「2 核 3.7 GB 单机，两个单元够用，拆开只增故障面。」')

# ============================================================ P5 模型与验证
sl = blank(prs)
foot(sl, 5, TOTAL)
head(sl, '模型验证', '04 · AI',
     '四张图：排序、阈值处的错、概率准不准、复杂模型值不值',
     sub='AUC 0.9488；校准后 0.30 只对应 3% 的发生频率')

tw = 2.30
th = tw * 975 / 1170
for i, (f, c) in enumerate([('fig-roc.png', '排序：AUC 0.9488'),
                            ('fig-cm.png', '阈值处：漏 124、误报 8216'),
                            ('fig-cal.png', '校准前：0.80 分只有 29.6%'),
                            ('fig-cmp.png', '复杂度没换来分数')]):
    x = M + (i % 2) * (tw + 0.20)
    y = 1.18 + (i // 2) * (th + 0.34)
    pic(sl, f, x, y, w=tw)
    txt(sl, x, y + th + 0.02, tw, 0.24, c, size=9.4, color=MUTED)

pic(sl, 't-气象监测.png', 6.10, 1.18, w=5.14)
rect(sl, 6.10, 1.18, 5.14, 3.21, None, BORDER, radius=0.01, lw=0.75)
txt(sl, 6.10, 4.43, 5.14, 0.26, '气象监测页 · 逐市低能见概率与实测并列，模型输出直接进界面', size=9.4, color=MUTED)

rows = [['指标', '训练集', '测试集'],
        ['样本数', '181 957', '45 490'],
        ['正样本基率', '4.96%', '6.58%'],
        ['AUC', '0.9591', '0.9488'],
        ['TS（0.25）', '0.2622', '0.2559'],
        ['召回 / 精确', '0.9362 / 0.2669', '0.9586 / 0.2588']]
table(sl, 6.10, 4.76, 6.71, rows, [1.55, 2.1, 2.1], font=10.2, head_font=10,
      row_h=0.30, head_h=0.28, aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT], first_bold=True)

notes(sl, '讲什么：四张图各一句——排序行、漏 124 误报 8216、校准前严重低估、复杂模型没赢；再指右侧界面：概率直接变成城市列表里的一个数。\n'
          '不念什么：指标表六行不念。\n'
          '被问：AUC 能当准确率吗？「不能，输入与标签同源，报告里写成适用条件而不是成绩。」')

# ============================================================ P6 可追溯
sl = blank(prs)
foot(sl, 6, TOTAL)
head(sl, '可追溯', '05 · 可复核',
     '三条：来源标注、分子分母、判据行附阈值出处与模型版本',
     sub='每条结论都能回到一行判据、一个观测帧、一条阈值')

pic(sl, 't-日志.png', M, 1.18, w=5.86)
rect(sl, M, 1.18, 5.86, 3.66, None, BORDER, radius=0.01, lw=0.75)
txt(sl, M, 4.88, 5.86, 0.26, '日志页 · 101 条决策记录，含时刻、对象、内容与明细', size=9.6, color=MUTED)

pic(sl, 'reference.png', 6.95, 1.18, w=5.86)
rect(sl, 6.95, 1.18, 5.86, 3.66, None, BORDER, radius=0.01, lw=0.75)
txt(sl, 6.95, 4.88, 5.86, 0.26, '口径页 · 每个数值标注定义、来源与边界（分母为「—」即非比值）', size=9.4, color=MUTED)

points = [('来源标注', '每行标「观测 / 派生 / 缺测」，不把缺失写成零。', BLUE),
          ('分子分母', '口径页给出每个数值的算法，外部核对不用读代码。', PURPLE),
          ('版本与指纹', '结论附模型版本、算法指纹与观测帧号，可重跑比对。', CYAN)]
for i, (t, body, col) in enumerate(points):
    x = M + i * 4.12
    bar(sl, x, 5.26, 0.05, 1.10, col)
    txt(sl, x + 0.20, 5.24, 3.6, 0.28, t, size=11.8, bold=True, color=col)
    txt(sl, x + 0.20, 5.58, 3.70, 0.76, body, size=10.2, color=GRAY, spacing=1.3)

txt(sl, M, 6.52, 12.29, 0.28, '判定的合法性来自公开标准与可复算的输入，不来自系统自证。',
    size=10.2, color=MUTED)

notes(sl, '讲什么：这页回答「凭什么信你」。左图是 101 条决策记录，右图是算法指纹与模型指标 —— 任何一条结论都能按这两张图倒推。\n'
          '不念什么：三条小字不念，指一下「指纹」和「帧号」。\n'
          '被问：能复现吗？「同一快照、同一指纹重跑逐字节一致，报告里写了重跑差异为 0。」')

# ============================================================ P7 绕飞
sl = blank(prs)
foot(sl, 7, TOTAL)
head(sl, '绕飞能力', '06 · 核心能力',
     '回波外轮廓内缩 9 km 生成内核；备选航路按法线侧移，航迹图上琥珀色段为实际航路',
     sub='原航路穿回波 17.1 km，外偏 3.3 km 绕过去')

pic(sl, '12-推演-绕飞帧.png', M, 1.16, w=7.06)
rect(sl, M, 1.16, 7.06, 4.41, None, BORDER, radius=0.01, lw=0.75)
txt(sl, M, 5.60, 7.06, 0.26,
    '实况回波下的绕飞 · 克拉玛依—昌吉 TC03110：由停飞改判绕飞放行（风险 0.72）', size=9.8, color=MUTED)

pic(sl, '11-处置-绕飞帧.png', 7.94, 1.16, w=4.62)
rect(sl, 7.94, 1.16, 4.62, 2.89, None, BORDER, radius=0.01, lw=0.75)
txt(sl, 7.94, 4.06, 4.62, 0.26, '处置页 · 回波绕飞事件与「已按法线侧移改航」', size=9.8, color=MUTED)

rect(sl, 7.94, 4.34, 4.62, 1.16, CARD, BORDER, radius=0.05)
txt(sl, 8.14, 4.46, 4.3, 0.92,
    '**为什么先绕后停**：备选航路可飞概率 ≥0.80 才参与最优比较；顺序 改时隙 → 改航 → 停飞。',
    size=10.2, color=GRAY, spacing=1.3)

metrics = [('3.3 km', '法线侧移距离', BLUE), ('17.1 km', '原航路穿回波长度', PURPLE),
           ('21 架', '同帧模型单独拦下', GREEN)]
for i, (n, lab, col) in enumerate(metrics):
    x = M + i * 4.12
    txt(sl, x, 5.86, 3.9, 0.36, n, size=17, bold=True, color=col, spacing=0.9)
    txt(sl, x, 6.22, 3.9, 0.26, lab, size=10, color=GRAY)

txt(sl, M, 6.62, 12.29, 0.3,
    '同帧对照：关闭模型时 21 架照常放行，开启后 0 架越界；额外绕飞 0 架、取消 0 班、延误代价 0 min。',
    size=10, color=MUTED)

notes(sl, '讲什么：这是全篇最该停住的一页。指地图——黄色实线是绕飞航迹、虚线是原航路；「17.1 公里穿回波，外偏 3.3 公里绕过去，判据行跟着走」。\n'
          '不念什么：两张图的小字不念。\n'
          '被问：3.3 km 怎么来的？「45 dBZ 外场内缩 9 km 得内核，几何求交后按法线侧移，不贴回波边缘。」')

# ============================================================ P8 成效
sl = blank(prs)
foot(sl, 8, TOTAL)
head(sl, '实测成效', '07 · 成效',
     '单机 2 核 3.7 GB；时延为热缓存端到端值，冷启动不计入',
     sub='暴露 2640 架次归零，代价 0.1%，四级下钻 486 ms')

rect(sl, M, 1.20, 3.52, 4.38, CARD, BORDER, radius=0.05)
txt(sl, M + 0.22, 1.32, 3.1, 0.28, '不可飞暴露（架次）', size=11, bold=True, color=NAVY)
base = 4.92
bar(sl, M + 0.50, base - 2.62, 0.92, 2.62, RGBColor(0xC8, 0x6A, 0x5C))
txt(sl, M + 0.50, base - 3.00, 0.92, 0.34, '2640', size=18, bold=True,
    color=RGBColor(0xB0, 0x3A, 0x2E), align=PP_ALIGN.CENTER)
txt(sl, M + 0.34, base + 0.10, 1.24, 0.26, '关闭判据', size=9.8, color=GRAY, align=PP_ALIGN.CENTER)
bar(sl, M + 2.02, base - 0.05, 0.92, 0.05, RGBColor(0x4E, 0x9A, 0x76))
txt(sl, M + 2.02, base - 0.42, 0.92, 0.34, '0', size=18, bold=True, color=GREEN, align=PP_ALIGN.CENTER)
txt(sl, M + 1.86, base + 0.10, 1.24, 0.26, '完整链路', size=9.8, color=GRAY, align=PP_ALIGN.CENTER)
bar(sl, M + 0.22, base, 3.05, 0.018, RGBColor(0xC7, 0xD2, 0xE6))

rect(sl, 4.20, 1.20, 3.52, 4.38, CARD, BORDER, radius=0.05)
txt(sl, 4.42, 1.32, 3.1, 0.28, '四级下钻时延（ms）', size=11, bold=True, color=NAVY)
for i, (t, v, col) in enumerate([('全国', 486, BLUE), ('大区', 157, PURPLE),
                                 ('省', 119, CYAN), ('市', 109, GREEN)]):
    yy = 1.72 + i * 0.66
    txt(sl, 4.42, yy, 0.56, 0.26, t, size=9.8, color=GRAY)
    bw = 1.95 * v / 486
    bar(sl, 5.02, yy + 0.04, bw, 0.17, col)
    txt(sl, 5.02 + bw + 0.06, yy, 0.66, 0.26, str(v), size=10, bold=True, color=col)
txt(sl, 4.42, 4.48, 3.1, 0.76, '32 rps 见顶 · 16 并发 p95 0.596 s 零错误\n60 s 浸泡内存无单调增长',
    size=9.8, color=GRAY, spacing=1.28)

pic(sl, '13-推演-绕飞几何.png', 7.92, 1.20, w=4.88)
rect(sl, 7.92, 1.20, 4.88, 3.05, None, BORDER, radius=0.01, lw=0.75)
txt(sl, 7.92, 4.28, 4.88, 0.26, '网络层对照（B−A）：同帧移除模型层后的差异', size=9.4, color=MUTED)

rows = [['处置项', '数量'],
        ['改航', '2848 架次'],
        ['延误', '8 班 / 320 min'],
        ['取消', '0 班 · 用例 662 项全通过']]
table(sl, 7.92, 4.62, 4.88, rows, [1.55, 3.1], font=9.8, head_font=9.6,
      row_h=0.34, head_h=0.30, aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT], first_bold=True)

txt(sl, M, 5.78, 7.20, 0.62,
    '7760 班次反事实重放：A 组关闭判据全部放行，C 组启用完整链路；两组同帧、同时刻表。',
    size=9.8, color=MUTED, spacing=1.3)

notes(sl, '讲什么：先两根柱子（2640→0），再说代价 0.1%、下钻 486 到 109；右侧这张是网络层对照，去掉模型层就能看出模型单独拦了多少。\n'
          '不念什么：表里几行不念，只说「取消 0、延误 8 班」。\n'
          '被问：2640 与 35 能加吗？「不能，一个是雾过程累计，一个是单帧在飞班次里的停飞数。」')

# ============================================================ P9 录屏
sl = blank(prs)
foot(sl, 9, TOTAL)
head(sl, '演示录屏', '08 · 演示',
     '全国态势 → 单班次绕飞 → 判据与概率，全程可暂停追问',
     sub='3 分钟，一次完整判定的全流程')

vx, vy, vw = 0.86, 1.30, 8.15
vh = vw * 9 / 16
rect(sl, vx, vy, vw, vh, RGBColor(0x0B, 0x14, 0x2E), RGBColor(0x2A, 0x3A, 0x66), radius=0.03)
c = sl.shapes.add_shape(MSO_SHAPE.OVAL, Inches(vx + vw / 2 - 0.44), Inches(vy + vh / 2 - 0.44),
                        Inches(0.88), Inches(0.88))
c.fill.solid(); c.fill.fore_color.rgb = RGBColor(0x1B, 0x3E, 0x8F)
c.line.color.rgb = RGBColor(0x7F, 0xC8, 0xE8); c.line.width = Pt(1.6)
c.shadow.inherit = False
tri = sl.shapes.add_shape(MSO_SHAPE.ISOSCELES_TRIANGLE, Inches(vx + vw / 2 - 0.13),
                          Inches(vy + vh / 2 - 0.18), Inches(0.32), Inches(0.36))
tri.rotation = 90
tri.fill.solid(); tri.fill.fore_color.rgb = WHITE
tri.line.fill.background(); tri.shadow.inherit = False
txt(sl, vx, vy + vh / 2 + 0.58, vw, 0.28, '将 mp4 拖入本框，铺满即可', size=10.2,
    color=RGBColor(0x7F, 0x9A, 0xC8), align=PP_ALIGN.CENTER)

seg3 = [('01', '全国态势', '2 架绕飞 · 32 架停飞 · 134 城低能见度', BLUE),
        ('02', '单班次绕飞', '遂宁—重庆，绕飞方案 +51 km', PURPLE),
        ('03', '判据与概率', '端点能见度、判据行与来源', CYAN)]
for i, (no, t, d, col) in enumerate(seg3):
    yy = 1.34 + i * 1.44
    rect(sl, 9.30, yy, 3.50, 1.24, CARD, BORDER, radius=0.05)
    bar(sl, 9.30, yy, 0.05, 1.24, col)
    txt(sl, 9.52, yy + 0.14, 0.5, 0.26, no, size=10.4, bold=True, color=col)
    txt(sl, 9.94, yy + 0.14, 2.7, 0.3, t, size=11.6, bold=True, color=NAVY)
    txt(sl, 9.52, yy + 0.56, 3.1, 0.6, d, size=10, color=GRAY, spacing=1.26)

txt(sl, 0.86, 6.24, 12.0, 0.3,
    '录屏为本地回放：回波取自系统「虚拟气象演示包」（合成对流系统），判定走同一套判据；航线与时隙为模拟排班。',
    size=10, color=MUTED)

notes(sl, '讲什么：先说明「现场不联网、不操作」，点播放；关键处暂停再讲。\n'
          '不念什么：右侧三段不念，视频里都有。\n'
          '被问：能不能现场跑？「公网可访问，展馆网络不稳，录屏与在线版本一致。」')

# ============================================================ P10 结尾
sl = blank(prs)
bar(sl, 0, 0, W, H, NAVY)
sl.shapes.add_picture(os.path.join(HERE, 'cover_bg.png'), Inches(0), Inches(0),
                      width=Inches(W), height=Inches(H))
mask = rect(sl, 0, 0, W, H, NAVY, None, radius=0)
_sp = mask.fill._xPr
_sf = _sp.find(qn('a:solidFill'))
_c = _sf.find(qn('a:srgbClr'))
if _c is not None:
    etree.SubElement(_c, qn('a:alpha')).set('val', '78000')
bar(sl, 0, 0, 0.16, H, CYAN)

txt(sl, 1.05, 2.28, 8.0, 0.5, '天窗智巡', size=40, bold=True, color=WHITE, spacing=1.0)
txt(sl, 1.05, 3.02, 8.6, 1.0, '飞行器已经能飞，接下来比的是**谁能天天按时刻表飞**。',
    size=25, color=RGBColor(0xC8, 0xD4, 0xEA), spacing=1.3)
bar(sl, 1.05, 4.24, 3.2, 0.02, RGBColor(0x3A, 0x55, 0x8E))
txt(sl, 1.05, 4.44, 8.4, 0.9,
    '判据外借民航标准，概率经校准，结论可逐项复算；\n一帧数据、一套判据、四级作用域。',
    size=15, color=RGBColor(0x9F, 0xB3, 0xD8), spacing=1.45)
txt(sl, 1.05, 6.28, 8.0, 0.34, '知之队　·　AIC-2026-41989115　·　tianchuang.shuanzi.site',
    size=13, color=RGBColor(0x8F, 0xAB, 0xD8))

qr = os.path.join(r'C:\Users\12921\Desktop\ALC\output\决赛海报\v4\assets', 'qr.png')
if os.path.exists(qr):
    sl.shapes.add_picture(qr, Inches(10.85), Inches(4.84), width=Inches(1.60), height=Inches(1.60))
    txt(sl, 10.55, 6.54, 2.4, 0.3, '扫码查看实时运行', size=11,
        color=RGBColor(0x8F, 0xAB, 0xD8), align=PP_ALIGN.CENTER)

notes(sl, '讲什么：不总结，只说一句「飞行器已经能飞，剩下的是每天按不按时刻表飞」，停。\n'
          '不念什么：不要念「感谢聆听」。\n'
          '被问：落地程度？「已在公网跑，二维码可扫。」')

prs.save(OUT)
print('saved', OUT)
