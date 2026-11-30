# -*- coding: utf-8 -*-
"""天窗智巡 · 总决赛答辩 PPT v2（图多、字少、靠讲）

改版原则：
  1. 每页一个结论做标题，页面主体是图 / 表 / 数据，正文只留注解。
  2. 数据全部取技术报告 V1.1.2 口径，可逐项核对。
  3. 备注写三条：讲什么 / 不要念什么 / 被问怎么答。
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deck_base import *
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from PIL import Image

OUT = os.path.join(HERE, '天窗智巡-答辩PPT-v2.pptx')
TOTAL = 18

prs = new_deck()


def pic(sl, name, x, y, w=None, h=None, base=FIG):
    """按原比例插图；给 w 或 h 之一即可。"""
    path = name if os.path.isabs(name) else os.path.join(base, name)
    iw, ih = Image.open(path).size
    if w and not h:
        h = w * ih / iw
    elif h and not w:
        w = h * iw / ih
    sl.shapes.add_picture(path, Inches(x), Inches(y), width=Inches(w), height=Inches(h))
    return w, h


def caption(sl, x, y, w, s, size=11, color=MUTED, align=PP_ALIGN.LEFT):
    txt(sl, x, y, w, 0.3, s, size=size, color=color, align=align)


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

txt(sl, 0.95, 0.90, 9.0, 0.4, '2026 年第八届全球校园人工智能算法精英大赛 · 算法主题赛（智慧气象）',
    size=15, color=RGBColor(0x8F, 0xAB, 0xD8))
txt(sl, 0.92, 1.62, 8.6, 1.3, '天窗智巡', size=64, bold=True, color=WHITE, spacing=0.95)
txt(sl, 0.95, 2.74, 8.6, 0.56, '低空交通协同运行管理系统', size=30, bold=True,
    color=RGBColor(0x7F, 0xC8, 0xE8), spacing=1.0)
txt(sl, 0.95, 3.62, 7.6, 0.86,
    '把一帧气象数据，换算成一条**可复核的放行结论**\n判据、几何、处置三层解耦，结论可追溯到报文与阈值出处',
    size=18, color=RGBColor(0xC8, 0xD4, 0xEA), spacing=1.42)

for i, (n, u, lab) in enumerate([('319', '城', '覆盖城市'), ('492', '条', '低空航线'),
                                ('0.9488', '', '测试集 AUC'), ('0.1%', '', '处置代价占比')]):
    x = 0.95 + i * 2.42
    sz = 46 if len(n) < 5 else 38
    txt(sl, x, 4.86, 2.2, 0.72, n, size=sz, bold=True, color=WHITE, spacing=0.9)
    txt(sl, x, 5.66, 2.2, 0.28, (u + ' · ' if u else '') + lab, size=13, color=RGBColor(0x8F, 0xAB, 0xD8))

bar(sl, 0.95, 6.40, 3.4, 0.02, RGBColor(0x3A, 0x55, 0x8E))
txt(sl, 0.95, 6.54, 9.6, 0.34,
    '知之队　·　参赛编号 AIC-2026-41989115　·　2026.11　·　tianchuang.shuanzi.site',
    size=13.5, color=RGBColor(0x9F, 0xB3, 0xD8))
notes(sl, '讲什么：不念标题。一句话开场——「飞行汽车已经能飞了，今天要回答的是它能不能按时刻表飞。」\n'
          '不念什么：四个数字不用逐个念，只指一下说「这是规模，后面每一项都有出处」。\n'
          '被问怎么答：如果问更新时间，答「数据取自 2026-11-24 的运行帧，报告里有帧时次」。')

# ============================================================ P2 背景：飞行汽车进度
sl = blank(prs)
foot(sl, 2, TOTAL)
head(sl, '飞行汽车已进入取证与产线，剩下的是「每天能不能飞」', '01 · 背景',
     '2024—2026 的公开节点；航展部分为主办方与展方已公布的计划')

# 时间轴
axis_y = 2.62
bar(sl, M + 0.3, axis_y, 12.1, 0.035, RGBColor(0xC7, 0xD2, 0xE6))

nodes = [
    ('2024.11', '第十五届中国航展', '小鹏汇天「陆地航母」首次公开飞行\n广汽 GOVE 首次完成底盘起飞', BLUE),
    ('2025.05', '生产许可受理', '小鹏汇天飞行体 PC 申请\n获民航中南局受理', PURPLE),
    ('2025.09–11', '产线与首架机', '汇天工厂竣工、试产下线首台\n沃飞 AE200-100 首架机下线', CYAN),
    ('2026.07', '《民用航空法》施行', '16 章 262 条，增设「发展促进」专章\n无人机适航审定专门规定', GREEN),
    ('2026.12', '第十六届中国航展', '按主办方公布：12 号馆整馆用于 eVTOL\n高域拟双机双会场参展', ORANGE),
]
xs = [1.72 + i * 2.36 for i in range(5)]
for i, (d, t, body, col) in enumerate(nodes):
    x = xs[i]
    bar(sl, x - 0.005, axis_y - 0.36, 0.02, 0.36, RGBColor(0xC7, 0xD2, 0xE6))
    dot = sl.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x - 0.085), Inches(axis_y - 0.085),
                              Inches(0.17), Inches(0.17))
    dot.fill.solid(); dot.fill.fore_color.rgb = col
    dot.line.color.rgb = WHITE; dot.line.width = Pt(2)
    dot.shadow.inherit = False
    txt(sl, x - 1.14, axis_y - 0.78, 2.28, 0.3, d, size=14.5, bold=True, color=col, align=PP_ALIGN.CENTER)
    txt(sl, x - 1.14, axis_y + 0.20, 2.28, 0.3, t, size=13, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
    txt(sl, x - 1.14, axis_y + 0.54, 2.28, 0.8, body, size=10.8, color=GRAY,
        align=PP_ALIGN.CENTER, spacing=1.26)

# 下方结论 + 口径
rect(sl, M, 4.62, 12.29, 0.92, RGBColor(0x12, 0x22, 0x44), radius=0.05)
txt(sl, M + 0.30, 4.74, 11.7, 0.7,
    '2024 年还在「飞给谁看」，2025 年比的是**谁拿到证、谁下了线**；到了 2026 年，比的是**谁能天天按时刻表飞**。',
    size=17, color=WHITE, spacing=1.2)

rect(sl, M, 5.74, 12.29, 0.86, CARD, BORDER, radius=0.05)
txt(sl, M + 0.28, 5.86, 5.7, 0.62,
    '**已发生**：航展飞行、PC 受理、产线下线、民航法施行。\n**未发生**：12 月航展的实际展品与演示——本文按展前公布口径引用。',
    size=11.6, color=GRAY, spacing=1.32)
txt(sl, M + 6.35, 5.86, 5.7, 0.62,
    '**取证不等于能运营**：TC/PC 是航空器的证，运行还需要\n空域、时刻与气象条件同时成立——这是本作品的落点。',
    size=11.6, color=GRAY, spacing=1.32)

notes(sl, '讲什么：这条时间轴只用一句话——「两年时间，飞行汽车从航展飞一圈，走到了产线下线和法规定位。」\n'
          '不念什么：不要逐条念日期和公司名，挑「2025 年下线」和「2026 年 7 月民航法施行」两个节点说。\n'
          '被问怎么答：若质疑 12 月航展数据，答「按主办方 10 月发布会和展方公开计划引用，PPT 上标了『拟』，实际以现场为准」。')

# ============================================================ P3 背景：实际面临情况
sl = blank(prs)
foot(sl, 3, TOTAL)
head(sl, '取证之后，卡点是气象：同一片天，两种处置', '01 · 背景',
     '运输航空可提高盲降标准继续运行；未装仪表着陆的低空走廊只能整条停')

# 上：两条对照带
y0 = 1.34
rect(sl, M, y0, 12.29, 1.30, CARD, BORDER, radius=0.05)
txt(sl, M + 0.30, y0 + 0.16, 2.5, 0.3, '运输航空', size=15, bold=True, color=BLUE)
txt(sl, M + 0.30, y0 + 0.54, 2.4, 0.34, '能见度 800—3000 m', size=12, color=GRAY)
# 刻度
sx, sw = M + 3.05, 6.4
bar(sl, sx, y0 + 0.62, sw, 0.10, RGBColor(0xE3, 0xE9, 0xF4))
bar(sl, sx + sw * 0.33, y0 + 0.62, sw * 0.67, 0.10, RGBColor(0x7E, 0xA6, 0xD8))
txt(sl, sx, y0 + 0.16, sw, 0.3, '按 RVR 提高盲降标准 → 继续运行', size=12.5, color=BLUE)
txt(sl, M + 9.65, y0 + 0.52, 2.4, 0.4, '可降标准', size=13, bold=True, color=BLUE, align=PP_ALIGN.RIGHT)

y1 = y0 + 1.42
rect(sl, M, y1, 12.29, 1.30, RGBColor(0xFD, 0xF6, 0xF4), RGBColor(0xE8, 0xC8, 0xBE), radius=0.05)
txt(sl, M + 0.30, y1 + 0.16, 2.5, 0.3, '低空走廊', size=15, bold=True, color=RED)
txt(sl, M + 0.30, y1 + 0.54, 2.4, 0.34, '未装仪表着陆系统', size=12, color=GRAY)
bar(sl, sx, y1 + 0.62, sw, 0.10, RGBColor(0xE3, 0xE9, 0xF4))
bar(sl, sx, y1 + 0.62, sw, 0.10, RGBColor(0xD9, 0x8A, 0x7C))
txt(sl, sx, y1 + 0.16, sw, 0.3, '整条航段不可执行 → 全班次停止放行', size=12.5, color=RED)
txt(sl, M + 9.65, y1 + 0.52, 2.4, 0.4, '整条停', size=13, bold=True, color=RED, align=PP_ALIGN.RIGHT)

# 下：三张事实卡
cards = [
    ('适航 ≠ 运行', '拿到 TC/PC 只说明航空器合规；\n飞不飞还要空域、时刻、气象同时成立。', BLUE),
    ('载人更敏感', '载人运行对低云、阵风、能见度的\n余度要求高于运输航空的巡航段。', PURPLE),
    ('走廊无盲降', '56 个通航机场与走廊中段多数\n没有仪表着陆能力，只能看天。', CYAN),
]
cy = 4.28
cw = (12.29 - 0.36) / 3
for i, (t, body, col) in enumerate(cards):
    x = M + i * (cw + 0.18)
    rect(sl, x, cy, cw, 1.50, WHITE, BORDER, radius=0.05)
    bar(sl, x, cy, 0.055, 1.50, col)
    txt(sl, x + 0.26, cy + 0.18, cw - 0.45, 0.34, t, size=15, bold=True, color=col)
    txt(sl, x + 0.26, cy + 0.60, cw - 0.45, 0.78, body, size=11.8, color=GRAY, spacing=1.34)

rect(sl, M, 6.00, 12.29, 0.72, RGBColor(0x12, 0x22, 0x44), radius=0.05)
txt(sl, M + 0.30, 6.10, 11.8, 0.5,
    '常态化运行的第一道约束不是航程与载荷，而是**气象条件能否支撑连续放行判断**。',
    size=15.5, color=WHITE, spacing=1.2)
notes(sl, '讲什么：这一页是全篇的「为什么」。指两条带子：上面那条继续飞，下面那条整条停，差别只在有没有仪表着陆能力。\n'
          '不念什么：三张卡的小字不要念，只念标题「适航不等于运行」。\n'
          '被问怎么答：问「凭什么说低空走廊没盲降」，答「56 个通航机场里具备仪表着陆能力的极少，走廊中段本身就没有着陆设施」。')

# ============================================================ P4 问题量化
sl = blank(prs)
foot(sl, 4, TOTAL)
head(sl, '一条 300 km 的走廊，中段 200 km 不在任何一只观测眼睛里', '02 · 问题',
     '地面站测 10 m 风，雷达看雨团内部，300—1000 m 巡航层两头都不覆盖')

# 走廊示意
y = 1.30
ex0, ex1 = M, W - M
box_y, box_h = y + 0.10, 0.92
rect(sl, ex0, box_y, 2.55, box_h, WHITE, BLUE, radius=0.05, lw=1.4)
txt(sl, ex0, box_y + 0.16, 2.55, 0.3, '起飞机场', size=14.5, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
txt(sl, ex0, box_y + 0.52, 2.55, 0.3, '本场实测 ≈ 10 km', size=12, color=GRAY, align=PP_ALIGN.CENTER)
rect(sl, ex1 - 2.55, box_y, 2.55, box_h, WHITE, BLUE, radius=0.05, lw=1.4)
txt(sl, ex1 - 2.55, box_y + 0.16, 2.55, 0.3, '降落机场', size=14.5, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
txt(sl, ex1 - 2.55, box_y + 0.52, 2.55, 0.3, '本场实测 ≈ 10 km', size=12, color=GRAY, align=PP_ALIGN.CENTER)
mx, mw = ex0 + 2.72, ex1 - ex0 - 5.44
rect(sl, mx, box_y, mw, box_h, RGBColor(0xFA, 0xFB, 0xFE), RGBColor(0xC2, 0xCB, 0xDF), radius=0.05, lw=1.2)
txt(sl, mx, box_y + 0.14, mw, 0.32, '航路中段 100—300 km', size=16, bold=True,
    color=RGBColor(0x8A, 0x4A, 0x3A), align=PP_ALIGN.CENTER)
txt(sl, mx, box_y + 0.52, mw, 0.32, '无直接观测 · 平流雾多发 · 只能插值', size=12.5,
    color=RGBColor(0x9A, 0x6A, 0x5A), align=PP_ALIGN.CENTER)

# 表格：三类产品覆盖边界
rows = [
    ['气象产品', '空间代表尺度', '时间更新', '对走廊中段的描述能力'],
    ['机场终端预报', '起降端约 10 km', '逐时', '不覆盖'],
    ['区域数值模式', '约 9 km 网格', '逐时', '给出网格均值，非航路值'],
    ['雷达组合反射率', '1 km 级像元', '约 6—10 min', '给出回波形态，不含能见度'],
]
table(sl, M, 3.02, 7.62, rows, [1.55, 1.55, 1.15, 2.4], font=12.5, head_font=11.5,
      row_h=0.46, head_h=0.46, aligns=[PP_ALIGN.LEFT] * 4, first_bold=True)

# 右侧三个数字
for i, (n, lab, sub) in enumerate([('319', '城 / 960 万 km²', '平均每点代表 3 万 km²'),
                                   ('1 h', 'METAR 更新周期', '起飞前 1—3 h 就要答案'),
                                   ('9 km', '模式网格', '格内极值被平滑')]):
    yy = 3.02 + i * 1.10
    txt(sl, 8.55, yy, 1.5, 0.5, n, size=28, bold=True, color=[BLUE, PURPLE, CYAN][i], spacing=0.9)
    txt(sl, 10.05, yy + 0.04, 2.6, 0.28, lab, size=12.5, bold=True, color=NAVY)
    txt(sl, 10.05, yy + 0.34, 2.7, 0.28, sub, size=11, color=MUTED)

rect(sl, M, 6.02, 12.29, 0.70, RGBColor(0x12, 0x22, 0x44), radius=0.05)
txt(sl, M + 0.30, 6.12, 11.8, 0.48,
    '缺的不是数据，是**从数据到动作的那一步**：阈值、走廊几何、时刻窗分属三个系统，没人把它合成一句话。',
    size=15.5, color=WHITE, spacing=1.2)
notes(sl, '讲什么：先讲走廊图——两端各有站，中间两百公里没人管；再指表格说三类产品各自的边界。\n'
          '不念什么：表格四行不要逐行念，只念最后一句「都不输出某班次此刻能不能飞」。\n'
          '被问怎么答：问「为什么不用卫星」，答「极轨卫星过境间隔 6—12 小时，雾的生消是小时级」。')

# ============================================================ P5 方案总览
sl = blank(prs)
foot(sl, 5, TOTAL)
head(sl, '五段串联、三层解耦：数据进得来，结论出得去', '03 · 方案',
     '每段只读上一段的结构化输出；任一段可单独停用，下游走降级路径')

pic(sl, 'fig-chain.png', M, 1.30, w=8.15)

items = [
    ('三段分层', '采集 / 计算 / 呈现；前端打进 Java 制品，\n部署只有两个 systemd 单元。', BLUE),
    ('三层解耦', '判据、几何、处置互不依赖；迁移场景\n只换特征集与阈值表。', PURPLE),
    ('单一常量源', '15/35/45/60 dBZ、风险分、概率阈值\n全仓各一处定义。', CYAN),
]
for i, (t, body, col) in enumerate(items):
    yy = 1.42 + i * 1.66
    rect(sl, 9.05, yy, 3.76, 1.44, CARD, BORDER, radius=0.05)
    bar(sl, 9.05, yy, 0.055, 1.44, col)
    txt(sl, 9.30, yy + 0.16, 3.3, 0.32, t, size=15, bold=True, color=col)
    txt(sl, 9.30, yy + 0.56, 3.35, 0.76, body, size=11.6, color=GRAY, spacing=1.32)

notes(sl, '讲什么：这页是全篇骨架。一句话——「五段，每段只认上一段的输出；任一段坏了，下游知道怎么降级。」\n'
          '不念什么：右侧三张卡的正文不念，只提「单一定义」这一条，因为后面创新点会展开。\n'
          '被问怎么答：问「为什么不用微服务」，答「2 核 3.7 GB 单机，两个单元就够；拆开只会增加故障面」。')

# ============================================================ P6 数据与模型
sl = blank(prs)
foot(sl, 6, TOTAL)
head(sl, '28 维特征、一份逻辑回归、92 个节点的校准', '04 · AI',
     '任务定义很窄：估计未来 1 h 内能见度低于 3000 m 的概率')

pic(sl, 'fig-model.png', M, 1.34, w=8.45)

rows = [
    ['指标', '训练集', '测试集'],
    ['样本数', '181 957', '45 490'],
    ['正样本基率', '4.96%', '6.58%'],
    ['AUC', '0.9591', '0.9488'],
    ['TS（阈值 0.25）', '0.2622', '0.2559'],
    ['召回 / 精确', '0.9362 / 0.2669', '0.9586 / 0.2588'],
]
table(sl, 9.10, 1.30, 3.71, rows, [1.25, 1.5, 1.5], font=11.5, head_font=11,
      row_h=0.40, head_h=0.40, aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
      first_bold=True)

txt(sl, 9.10, 4.34, 3.72, 1.0,
    '**为什么是逻辑回归**：24 项非零权重，任一判定可逐项分解；22 万条样本下，深层模型的方差收益抵不过解释成本。',
    size=12, color=GRAY, spacing=1.38)
txt(sl, 9.10, 5.48, 3.72, 1.0,
    '**按时间切分**：前 80% 训练、后 20% 测试，不打乱；指标低于随机切分，但反映对未见时段的适应能力。',
    size=12, color=GRAY, spacing=1.38)

notes(sl, '讲什么：这页只讲三件事——特征 28 维、模型是逻辑回归、指标分训练与测试两列。\n'
          '不念什么：表里六行不要念，指一下 AUC 和 TS 两行即可。\n'
          '被问怎么答：问「为什么不用 XGBoost」，答「三站实验里 26 维树集成 TS 0.2568，低于持续性预报 0.2683；稀疏事件下复杂度不划算」。')

# ============================================================ P7 模型验证四图
sl = blank(prs)
foot(sl, 7, TOTAL)
head(sl, 'AUC 0.9488；校准后 0.30 对应约 3% 的发生频率', '04 · AI',
     '四张图回答四个问题：排序行不行、阈值处错在哪、概率准不准、复杂模型值不值')

tw = 2.92
th = tw * 975 / 1170
gx = [M + 0.02, M + tw + 0.30]
gy = [1.22, 1.22 + th + 0.46]
pics = [('fig-roc.png', '排序：AUC 0.9488，TPR 0.959 / FPR 0.193'),
        ('fig-cm.png', '阈值处：漏 124、误报 8216'),
        ('fig-cal.png', '校准前：0.80 分实际只有 29.6%'),
        ('fig-cmp.png', '复杂度没换来分数：0.2568 < 0.2683')]
for i, (f, cap) in enumerate(pics):
    x = gx[i % 2]
    y = gy[i // 2]
    pic(sl, f, x, y, w=tw)
    caption(sl, x, y + th + 0.03, tw, cap, size=10.4)

# 右侧结论卡
rect(sl, 8.86, 1.22, 3.96, 5.28, CARD, BORDER, radius=0.05)
bar(sl, 8.86, 1.22, 0.055, 5.28, PURPLE)
txt(sl, 9.14, 1.38, 3.5, 0.32, '两条必须分开讲', size=14.5, bold=True, color=PURPLE)
txt(sl, 9.14, 1.84, 3.52, 1.30,
    '**AUC 管排序**\n与阈值无关，只说明「更可能起雾的排前面」。',
    size=11.8, color=GRAY, spacing=1.36)
txt(sl, 9.14, 2.92, 3.52, 1.90,
    '**TS 管命中**\n正样本 6.58%，随机预报 TS 接近 0，0.2559 已是可用水平；'
    '把 AUC 读成「准确率 94.88%」是误读。',
    size=11.8, color=GRAY, spacing=1.36)
rect(sl, 9.14, 4.52, 3.42, 0.03, RGBColor(0xD5, 0xDC, 0xEB))
txt(sl, 9.14, 4.70, 3.52, 1.10,
    '校准不改变排序，只改变**数值含义**：0.30 从无量纲分数变成频率估计。',
    size=11.8, color=NAVY, spacing=1.36)

notes(sl, '讲什么：四张图各一句话——排序行、阈值处漏 124 个、校准前严重低估、复杂模型没赢。\n'
          '不念什么：不要把 AUC 说成准确率，也不要念混淆矩阵四个数，只念「漏 124、误报 8216」。\n'
          '被问怎么答：问「误报 8216 是不是太多」，答「这是阈值 0.25 的取舍：召回优先，误报由后续几何与时隙层消化，不直接停飞」。')

# ============================================================ P8 空间推断与几何
sl = blank(prs)
foot(sl, 8, TOTAL)
head(sl, '把城市概率摊到航路上，每 5 km 取最差段', '05 · 关键环节',
     '300 km 走廊 61 个采样点；站距超 250 km 的 11 条走廊只给「建议人工复核」')

# 上：走廊采样示意
y = 1.30
rect(sl, M, y, 12.29, 1.58, CARD, BORDER, radius=0.05)
lx, lw_ = M + 0.55, 11.2
txt(sl, lx, y + 0.12, 6.0, 0.3, '沿航路每 5 km 一个采样点，共 61 点', size=13, bold=True, color=NAVY)
txt(sl, lx + 6.4, y + 0.12, 4.8, 0.3, '站距权重取平方倒数并归一', size=11.4, color=GRAY, align=PP_ALIGN.RIGHT)
base_y = y + 1.02
bar(sl, lx, base_y, lw_, 0.028, RGBColor(0xB9, 0xC6, 0xDE))
for i in range(61):
    px = lx + lw_ * i / 60
    hh = 0.09 if i % 5 else 0.15
    bar(sl, px, base_y - hh, 0.011, hh, RGBColor(0x9F, 0xB0, 0xCE))
for px in (lx, lx + lw_ * 0.5, lx + lw_):
    d = sl.shapes.add_shape(MSO_SHAPE.OVAL, Inches(px - 0.075), Inches(base_y - 0.06), Inches(0.15), Inches(0.15))
    d.fill.solid(); d.fill.fore_color.rgb = BLUE; d.line.color.rgb = WHITE; d.line.width = Pt(1.6)
    d.shadow.inherit = False
bar(sl, lx + lw_ * 0.44, base_y + 0.10, lw_ * 0.10, 0.075, RGBColor(0xD9, 0x8A, 0x7C))
txt(sl, lx + lw_ * 0.38, base_y + 0.22, 2.4, 0.26, '最差段决定整条档位', size=10.8, color=RED)

# 左下：9 km 内缩示意
gy2 = 3.10
rect(sl, M, gy2, 6.02, 2.62, WHITE, BORDER, radius=0.05)
txt(sl, M + 0.24, gy2 + 0.16, 5.5, 0.3, '45 dBZ 外轮廓向内收缩 9 km 生成内核', size=13.5, bold=True, color=NAVY)
cx, cy2 = M + 1.95, gy2 + 1.28
for r, col, lw_, fill in ((1.16, RGBColor(0xD2, 0xA0, 0x92), 1.4, None),
                          (0.80, PURPLE, 1.8, RGBColor(0xEF, 0xEB, 0xFD))):
    o = sl.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - r), Inches(cy2 - r * 0.82),
                            Inches(2 * r), Inches(2 * r * 0.82))
    if fill is None:
        o.fill.background()
    else:
        o.fill.solid(); o.fill.fore_color.rgb = fill
    o.line.color.rgb = col; o.line.width = Pt(lw_)
    o.shadow.inherit = False
txt(sl, cx - 0.5, cy2 - 0.15, 1.0, 0.28, '内核', size=11, bold=True, color=PURPLE, align=PP_ALIGN.CENTER)
txt(sl, cx + 0.98, cy2 - 1.26, 1.2, 0.26, '外轮廓', size=10.5, color=RGBColor(0xC0, 0x8A, 0x7E))
# 收缩箭头
a0 = sl.shapes.add_shape(MSO_SHAPE.LEFT_ARROW, Inches(cx + 0.80), Inches(cy2 - 0.08),
                         Inches(0.36), Inches(0.15))
a0.fill.solid(); a0.fill.fore_color.rgb = RGBColor(0x9A, 0xA6, 0xC0)
a0.line.fill.background(); a0.shadow.inherit = False
txt(sl, cx + 0.74, cy2 + 0.12, 0.9, 0.24, '9 km', size=9.5, color=GRAY, align=PP_ALIGN.CENTER)
txt(sl, M + 0.24, gy2 + 2.32, 5.6, 0.3, '最差外角 104.87° → 39.21°，相邻帧不再跳变',
    size=10.8, color=MUTED)

# 右侧三个数字
metrics = [('61', '个采样点 / 300 km 走廊', BLUE), ('250 km', '以上站距 → 只给人工复核', ORANGE),
           ('945 组', '包络审计，泄漏 0 组', GREEN)]
for i, (n, lab, col) in enumerate(metrics):
    yy = gy2 + i * 0.84
    txt(sl, 6.92, yy, 2.1, 0.46, n, size=24, bold=True, color=col, spacing=0.9)
    txt(sl, 9.02, yy + 0.06, 3.8, 0.28, lab, size=11.6, color=GRAY)

rect(sl, 6.92, 5.86, 5.88, 0.62, RGBColor(0x12, 0x22, 0x44), radius=0.05)
txt(sl, 7.12, 5.96, 5.5, 0.44, '取最差段，不取均值：安全裕度由最差处决定。', size=12.6, color=WHITE)

notes(sl, '讲什么：先讲 61 个点、最差段定档；再讲回波为什么要内缩——外轮廓是断续的，不内缩会算出锯齿状的绕飞路线。\n'
          '不念什么：11 条走廊、945 组这些数字一带而过，重点在「降级而不是硬算」。\n'
          '被问怎么答：问「为什么不取平均」，答「廊道内任一处不满足就整条不可执行，取均值会把恶劣段抹掉」。')

# ============================================================ P9 判定与处置
sl = blank(prs)
foot(sl, 9, TOTAL)
head(sl, '规则与概率取严；先挪时间，再改航，最后才停飞', '05 · 关键环节',
     '融合档位不低于规则档位——模型只能收紧，不能放宽')

# 左：融合示意
rect(sl, M, 1.30, 5.97, 2.12, CARD, BORDER, radius=0.05)
txt(sl, M + 0.26, 1.44, 5.4, 0.3, '融合规则', size=14, bold=True, color=NAVY)
bands = [('可飞', RGBColor(0xE6, 0xF4, 0xEC), GREEN), ('谨慎', RGBColor(0xFD, 0xF3, 0xE2), ORANGE),
         ('不可飞', RGBColor(0xFB, 0xE9, 0xE6), RED)]
for i, (t, bg, fg) in enumerate(bands):
    x = M + 0.26 + i * 1.86
    rect(sl, x, 1.86, 1.72, 0.62, bg, fg, radius=0.08, lw=1.2)
    txt(sl, x, 1.98, 1.72, 0.34, t, size=14, bold=True, color=fg, align=PP_ALIGN.CENTER)
txt(sl, M + 0.26, 2.62, 5.4, 0.34, '规则档位与概率档位取更严者，作为最终档位', size=11.8, color=GRAY)
txt(sl, M + 0.26, 3.02, 5.4, 0.34, '概率 ≥0.35 提示 · ≥0.60 暂不放行；走廊层 0.15 / 0.25', size=11.8, color=MUTED)

# 左上：处置顺序
rect(sl, M, 3.60, 5.97, 2.28, WHITE, BORDER, radius=0.05)
txt(sl, M + 0.26, 3.76, 5.4, 0.3, '处置顺序固定', size=14, bold=True, color=NAVY)
steps3 = [('① 改时隙', BLUE), ('② 改航绕飞', PURPLE), ('③ 停飞', RED)]
for i, (t, col) in enumerate(steps3):
    txt(sl, M + 0.26 + i * 1.90, 4.20, 1.8, 0.34, t, size=13, bold=True, color=col)
bar(sl, M + 0.26, 4.62, 5.35, 0.014, RGBColor(0xE1, 0xE7, 0xF2))
txt(sl, M + 0.26, 4.74, 5.4, 0.30, '顺序不是代价最优，但结果可复述、可核对。', size=11.6, color=GRAY)
txt(sl, M + 0.26, 5.10, 5.4, 0.62,
    '同一情形落在不同班次上，处置结果一致；\n审计时只需比对两个数值，不必解释模型内部状态。',
    size=11.2, color=MUTED, spacing=1.32)

# 右：表 5-1
rows = [
    ['组别', '不可飞暴露', '改判', '改航', '延误', '取消'],
    ['A 关闭判据', '2640 架次', '—', '—', '—', '—'],
    ['C 完整链路', '0 架次', '3048 班', '2848', '8 班 / 320 min', '0'],
]
table(sl, 6.86, 1.30, 5.95, rows, [1.25, 1.15, 0.95, 0.8, 1.35, 0.7], font=11.5, head_font=11,
      row_h=0.52, head_h=0.48,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
      first_bold=True)

# 取消约束说明
txt(sl, 6.86, 3.06, 5.95, 0.3, '为什么给「取消」加约束', size=14, bold=True, color=NAVY)
txt(sl, 6.86, 3.44, 5.95, 1.3,
    '备选航路可飞概率低于 0.80 时，取消不参与最优比较。\n'
    '缺少该约束会退化：概率略高于 1.8% 时全网统一取消——形式上满足安全要求，实质是算法失效。\n'
    '加约束后取消由 2856 班降为 0 班。',
    size=11.6, color=GRAY, spacing=1.38)

rect(sl, 6.86, 5.10, 5.95, 0.80, RGBColor(0x12, 0x22, 0x44), radius=0.05)
txt(sl, 7.06, 5.20, 5.6, 0.6, '处置代价 320 min，占计划总时长 **0.1%**。', size=14, color=WHITE)
txt(sl, 6.86, 6.06, 5.95, 0.5, '若改为遇险即取消，代价比例上升到 30% 量级。', size=11.6, color=MUTED)

notes(sl, '讲什么：先讲色带——两个判据取严，模型只能把「可飞」往「不可飞」推；再讲处置顺序和取消约束。\n'
          '不念什么：不要念表里六个数字，只念「暴露归零、代价 0.1%」。\n'
          '被问怎么答：问「为什么不直接取消最安全」，答「取消的代价是全网停摆，2856 班；加约束后取消为 0，暴露仍为 0」。')


# ============================================================ P10 系统落地
sl = blank(prs)
foot(sl, 10, TOTAL)
head(sl, '五个功能区，读的是同一份载荷', '06 · 落地',
     '全国 / 6 大区 / 30 省 / 319 市：切换只换数据切片，判据不重算')

pic(sl, 'stage.png', M, 1.24, w=6.95)
pic(sl, 'descent.png', 7.86, 1.24, w=4.25)
txt(sl, 7.86, 4.06, 4.45, 0.60, '左：全国态势页　右：单班次推演页\n同一帧驱动地图、台账与判定，换页不重新取数。',
    size=10.6, color=MUTED, spacing=1.34)

zones = [('态势区', '全国航线与气象分布', BLUE),
         ('走廊区', '单条航路剖面，逐 5 km', CYAN),
         ('推演区', '单班次八段链路', PURPLE),
         ('台账区', '处置结果与触发通路', ORANGE),
         ('口径区', '每个数值的分子与出处', GREEN)]
for i, (t, d, col) in enumerate(zones):
    x = M + i * 2.46
    rect(sl, x, 5.66, 2.30, 0.96, CARD, BORDER, radius=0.06)
    bar(sl, x, 5.66, 0.05, 0.96, col)
    txt(sl, x + 0.18, 5.78, 2.0, 0.26, t, size=11.6, bold=True, color=col)
    txt(sl, x + 0.18, 6.10, 2.04, 0.44, d, size=9.6, color=GRAY, spacing=1.18)

notes(sl, '讲什么：这页别逐区介绍，只说「五个区读同一个载荷，换页不重新算」。\n'
          '不念什么：五张卡的说明不念。\n'
          '被问怎么答：问「为什么不做成多个页面跳转」，答「同一帧才能对照：地图上一个红点，台账里能查到是哪一班」。')

# ============================================================ P11 录屏页
sl = blank(prs)
foot(sl, 11, TOTAL)
head(sl, '现场不操作，录屏走一遍完整判定', '06 · 落地',
     '3 分 20 秒：四级下钻 → 单班次八段 → 端侧同步，全程可暂停追问')

vx, vy, vw = 0.86, 1.34, 8.20
vh = vw * 9 / 16
rect(sl, vx, vy, vw, vh, RGBColor(0x0B, 0x14, 0x2E), RGBColor(0x2A, 0x3A, 0x66), radius=0.03)
c = sl.shapes.add_shape(MSO_SHAPE.OVAL, Inches(vx + vw / 2 - 0.46), Inches(vy + vh / 2 - 0.46),
                        Inches(0.92), Inches(0.92))
c.fill.solid(); c.fill.fore_color.rgb = RGBColor(0x1B, 0x3E, 0x8F)
c.line.color.rgb = RGBColor(0x7F, 0xC8, 0xE8); c.line.width = Pt(1.6)
c.shadow.inherit = False
tri = sl.shapes.add_shape(MSO_SHAPE.ISOSCELES_TRIANGLE, Inches(vx + vw / 2 - 0.13),
                          Inches(vy + vh / 2 - 0.19), Inches(0.34), Inches(0.38))
tri.rotation = 90
tri.fill.solid(); tri.fill.fore_color.rgb = WHITE
tri.line.fill.background(); tri.shadow.inherit = False
txt(sl, vx, vy + vh / 2 + 0.62, vw, 0.3, '操作录屏 · 将 mp4 拖入本框即可播放', size=10.6,
    color=RGBColor(0x7F, 0x9A, 0xC8), align=PP_ALIGN.CENTER)

txt(sl, 9.36, 1.40, 3.4, 0.3, '录屏里的三段', size=12.6, bold=True, color=NAVY)
seg3 = [('01　四级下钻', '全国 → 大区 → 省 → 市，表头随层级换', BLUE),
        ('02　单班次推演', '八段逐段展开，含判据行与来源', PURPLE),
        ('03　端侧同步', '同一班次在节点屏上给出同档位', CYAN)]
for i, (t, d, col) in enumerate(seg3):
    yy = 1.80 + i * 1.42
    rect(sl, 9.36, yy, 3.46, 1.22, CARD, BORDER, radius=0.05)
    bar(sl, 9.36, yy, 0.05, 1.22, col)
    txt(sl, 9.58, yy + 0.14, 3.1, 0.3, t, size=11.4, bold=True, color=col)
    txt(sl, 9.58, yy + 0.52, 3.14, 0.60, d, size=10.2, color=GRAY, spacing=1.26)

txt(sl, 0.86, 6.28, 12.0, 0.3,
    '录屏以 2026-11-24 13:12 UTC 帧录制；航线与时隙为模拟排班，底图与回波为公开数据派生。',
    size=10.2, color=MUTED)

notes(sl, '讲什么：先说明「现场不联网、不操作」，再点播放；播放时不要解说，等关键处暂停再讲。\n'
          '不念什么：右侧三段不要念，视频里都有。\n'
          '被问怎么答：问「能不能现场操作」，答「服务器在公网可以访问，但展馆网络不稳，录屏与在线版本内容一致」。')

# ============================================================ P12 端侧节点
sl = blank(prs)
foot(sl, 12, TOTAL)
head(sl, '断网了，档位还在', '06 · 落地',
     'ESP32-S3 以同样的 28 维特征与阈值独立算一遍；不接计划、无裁量权')

flow = [('采集', '温湿压与报文注入', '仅用于设备自检', BLUE),
        ('特征', '28 维，同序同归一', '与云端同一构造', PURPLE),
        ('推理', '树集成 28.6k 节点', '单次 8.7 ms', CYAN),
        ('定档', '校准断点查表', '四档判决', GREEN),
        ('屏显', 'ST7789 170×320', 'p / raw / 档位', ORANGE)]
fw, fh, fgap = 2.16, 1.36, 0.34
for i, (t, a, b_, col) in enumerate(flow):
    x = M + i * (fw + fgap)
    rect(sl, x, 1.36, fw, fh, WHITE, BORDER, radius=0.06)
    bar(sl, x, 1.36, fw, 0.08, col)
    txt(sl, x + 0.20, 1.54, fw - 0.3, 0.3, t, size=14, bold=True, color=col)
    txt(sl, x + 0.20, 1.92, fw - 0.34, 0.34, a, size=10.6, color=NAVY, spacing=1.2)
    txt(sl, x + 0.20, 2.34, fw - 0.34, 0.28, b_, size=9.8, color=MUTED)
    if i < 4:
        ar = sl.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + fw + 0.06), Inches(1.94),
                                 Inches(0.22), Inches(0.13))
        ar.fill.solid(); ar.fill.fore_color.rgb = RGBColor(0xC2, 0xCB, 0xDF)
        ar.line.fill.background(); ar.shadow.inherit = False

txt(sl, M, 2.92, 12.29, 0.3,
    '端侧只跑第 2 段（概率推断）：同特征、同阈值、同四档，用于断网时确认云端结论能否被复现。',
    size=11.4, color=GRAY)

rows = [
    ['项目', '实测值'],
    ['主控与内存', 'ESP32-S3-N16R8 · 16 MB Flash · 8 MB PSRAM'],
    ['端侧模型', '树集成 28.6k 节点 · 605 KB 常驻 PSRAM'],
    ['固件与内存', '716 692 B（22%）· 静态 24 416 B（7%）'],
    ['判决输出', 'RELEASE / WATCH / CAUTION / HOLD 四档'],
]
table(sl, M, 3.42, 7.30, rows, [1.35, 4.6], font=11, head_font=10.8,
      row_h=0.50, head_h=0.44, aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT], first_bold=True)

rect(sl, 8.24, 3.42, 4.57, 2.24, CARD, BORDER, radius=0.05)
bar(sl, 8.24, 3.42, 0.05, 2.24, ORANGE)
txt(sl, 8.48, 3.58, 4.2, 0.3, '验证到哪一步', size=12.6, bold=True, color=ORANGE)
txt(sl, 8.48, 3.96, 4.15, 1.70,
    '**已验证**：3 条自检样本两端档位一致。\n'
    '**未验证**：未作全量一致性回归，不主张两端概率相同。\n'
    '**未部署**：样机与单机验证完成，未进机场。',
    size=10.6, color=GRAY, spacing=1.36)

txt(sl, M, 6.12, 12.29, 0.3,
    '56 个通航机场是设计覆盖目标，不是已部署站点；传感器数据不参与裁决，避免健康数据混入判定输入。',
    size=10.6, color=MUTED)

notes(sl, '讲什么：一句话——「中心断了，边缘还能给出同一档位，用来复核而不是代替」。\n'
          '不念什么：五个方块不要逐个念，指一下 8.7 ms 和 22%。\n'
          '被问怎么答：问「两端概率一样吗」，答「档位一致、概率有偏差且方向不固定；没做全量回归，所以不声称相同」。')

# ============================================================ P13 成效一：暴露归零
sl = blank(prs)
foot(sl, 13, TOTAL)
head(sl, '关闭判据 2640 架次飞进不可飞走廊，启用后为 0', '07 · 成效',
     '沈阳大雾过程 7760 班次反事实重放；两组同帧、同时刻表')

# 柱状对比
bx, by = M + 0.55, 1.60
base = 5.62
rect(sl, M, 1.28, 6.10, 4.94, CARD, BORDER, radius=0.05)
txt(sl, M + 0.30, 1.42, 5.6, 0.3, '不可飞暴露（架次）', size=13, bold=True, color=NAVY)
# 柱 1
h1 = 3.42
bar(sl, bx + 0.55, base - h1, 1.35, h1, RGBColor(0xC8, 0x6A, 0x5C))
txt(sl, bx + 0.55, base - h1 - 0.52, 1.35, 0.42, '2640', size=26, bold=True,
    color=RGBColor(0xB0, 0x3A, 0x2E), align=PP_ALIGN.CENTER)
txt(sl, bx + 0.35, base + 0.10, 1.75, 0.28, '关闭判据', size=11.6, color=GRAY, align=PP_ALIGN.CENTER)
# 柱 2
bar(sl, bx + 2.85, base - 0.06, 1.35, 0.06, RGBColor(0x4E, 0x9A, 0x76))
txt(sl, bx + 2.85, base - 0.60, 1.35, 0.42, '0', size=26, bold=True,
    color=GREEN, align=PP_ALIGN.CENTER)
txt(sl, bx + 2.65, base + 0.10, 1.75, 0.28, '完整链路', size=11.6, color=GRAY, align=PP_ALIGN.CENTER)
bar(sl, bx - 0.10, base, 5.05, 0.02, RGBColor(0xC7, 0xD2, 0xE6))

# 右：表 5-1
rows = [
    ['处置项', '数量', '占改判'],
    ['改判班次', '3048 班', '100%'],
    ['其中：观测触发', '2640 班', '86.6%'],
    ['其中：概率触发', '408 班', '13.4%'],
    ['改航', '2848 架次', '—'],
    ['延误', '8 班 / 320 min', '—'],
    ['取消', '0 班', '—'],
]
table(sl, 6.86, 1.30, 5.95, rows, [1.55, 1.5, 1.0], font=11.2, head_font=11,
      row_h=0.47, head_h=0.44,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT], first_bold=True)

txt(sl, 6.86, 4.74, 5.95, 0.62,
    '**改判 ≠ 处置**：前者统计判定结果变化，后者统计实际改了时刻或航路，两者不作加减比较。',
    size=10.8, color=GRAY, spacing=1.32)
rect(sl, 6.86, 5.48, 5.95, 0.62, RGBColor(0x12, 0x22, 0x44), radius=0.05)
txt(sl, 7.06, 5.58, 5.5, 0.44, '模型直接贡献 408 班，占改判的 13.4%。', size=12.6, color=WHITE)

notes(sl, '讲什么：两根柱子对比，然后补一句「3048 里有 2640 是观测本身就能拦下的，模型只多拦 408」。\n'
          '不念什么：表格七行不念完，重点说「取消 0、延误 8 班」。\n'
          '被问怎么答：问「2640 和 35 能加吗」，答「不能：2640 是一次雾过程累计架次，35 是单帧在飞班次里的停飞数」。')

# ============================================================ P14 成效二：时延与容量
sl = blank(prs)
foot(sl, 14, TOTAL)
head(sl, '四级下钻 486 ms，8 并发见顶 32 rps，16 并发零错误', '07 · 成效',
     '单机 2 核 3.7 GB；时延为热缓存下的端到端值，冷启动不计入')

# 左：时延横条
rect(sl, M, 1.28, 6.10, 3.10, CARD, BORDER, radius=0.05)
txt(sl, M + 0.30, 1.42, 5.6, 0.3, '四级下钻时延（ms，热缓存）', size=13, bold=True, color=NAVY)
lvl = [('全国', 486, BLUE), ('大区', 157, PURPLE), ('省', 119, CYAN), ('市', 109, GREEN)]
maxv = 486
for i, (t, v, col) in enumerate(lvl):
    yy = 1.92 + i * 0.58
    txt(sl, M + 0.30, yy - 0.02, 0.7, 0.28, t, size=11.5, color=GRAY)
    bw = 3.90 * v / maxv
    bar(sl, M + 1.05, yy + 0.04, bw, 0.20, col)
    txt(sl, M + 1.05 + bw + 0.10, yy - 0.02, 0.9, 0.28, str(v), size=11.8, bold=True, color=col)

# 左下：并发表
rows = [
    ['并发', 'p50', 'p95', '吞吐'],
    ['2', '0.052 s', '0.226 s', '24.9 rps'],
    ['8', '0.188 s', '0.463 s', '31.9 rps'],
    ['16', '0.372 s', '0.596 s', '—'],
    ['浸泡 300 请求', '0.089 s', '0.145 s', '零错误'],
]
table(sl, M, 4.62, 6.10, rows, [1.5, 1.1, 1.1, 1.3], font=11, head_font=10.8,
      row_h=0.40, head_h=0.38, aligns=[PP_ALIGN.LEFT] + [PP_ALIGN.RIGHT] * 3, first_bold=True)

# 右：三条结论
notes_list = [('32 rps', '8 并发附近见顶，加压只增延迟不增吞吐', BLUE),
              ('0 错误', '16 并发无超时，退化形态是延迟而非失败', PURPLE),
              ('±9 MB', '60 s 浸泡内存无单调增长', GREEN)]
for i, (n, d, col) in enumerate(notes_list):
    yy = 1.34 + i * 1.46
    rect(sl, 6.86, yy, 5.95, 1.24, WHITE, BORDER, radius=0.05)
    bar(sl, 6.86, yy, 0.05, 1.24, col)
    txt(sl, 7.10, yy + 0.14, 1.9, 0.44, n, size=22, bold=True, color=col, spacing=0.95)
    txt(sl, 7.10, yy + 0.66, 5.5, 0.46, d, size=11.4, color=GRAY)

rect(sl, 6.86, 5.84, 5.95, 0.66, RGBColor(0x12, 0x22, 0x44), radius=0.05)
txt(sl, 7.06, 5.94, 5.5, 0.46,
    '662 项用例全通过：界面 530 · 接口 110 · 发版自检 22。', size=12.2, color=WHITE)

notes(sl, '讲什么：先指四条时延条——全国 486、到市 109；再指三个数字：32 rps、0 错误、内存不涨。\n'
          '不念什么：表里 p50/p95 不逐个念。\n'
          '被问怎么答：问「486 ms 是不是慢」，答「这是全国 492 条航线一帧的端到端，到市是 109 ms；冷启动另需 20—30 s，我们不混着说」。')

# ============================================================ P15 质量体系
sl = blank(prs)
foot(sl, 15, TOTAL)
head(sl, '662 项用例、22 项发版自检，全部通过', '08 · 质量',
     '三层各管一段，不互相替代：界面管口径、接口管契约、部署管产物')

# 堆叠条
bx, by, bw_, bh = M, 1.46, 12.29, 0.62
seg = [('界面 530', 530, BLUE), ('接口 110', 110, PURPLE), ('自检 22', 22, CYAN)]
total = 662
cur = bx
for t, v, col in seg:
    w = bw_ * v / total
    bar(sl, cur, by, w, bh, col)
    if v > 100:
        txt(sl, cur, by + 0.16, w, 0.3, t, size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    else:
        txt(sl, cur, by + 0.16, w, 0.3, str(v), size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    cur += w
txt(sl, M, 2.16, 12.29, 0.28, '按用例数占比（530 / 110 / 22）', size=10.5, color=MUTED)

rows = [
    ['层', '规模', '覆盖对象', '通过判据'],
    ['界面层', '前端 530 项', '渲染、判据展示、口径一致、空值与降级', '用例被收集且断言锚点存在'],
    ['接口层', 'Java 62 + 冒烟 48', '转发、校验、缓存协商、参数边界', '状态码与字段值符合预期'],
    ['部署层', '发版自检 22 项', '版本号、产物哈希、服务状态、备案信息', '22 项全通过，公网执行'],
]
table(sl, M, 2.62, 12.29, rows, [1.2, 1.85, 4.6, 3.1], font=11.2, head_font=10.8,
      row_h=0.54, head_h=0.46, aligns=[PP_ALIGN.LEFT] * 4, first_bold=True)

items = [('断言覆盖全分支', '判停飞有三条路径，缺一条则正确实现被判红', BLUE),
         ('测量口径与被测一致', '未声明 Accept-Encoding 时测的是未压缩体', PURPLE),
         ('工具语义先验证', 'HTTP 客户端默认跟随重定向，301 会被读成 200', CYAN)]
for i, (t, d, col) in enumerate(items):
    x = M + i * 4.13
    rect(sl, x, 4.94, 3.95, 1.42, CARD, BORDER, radius=0.05)
    bar(sl, x, 4.94, 0.05, 1.42, col)
    txt(sl, x + 0.22, 5.10, 3.5, 0.3, t, size=12, bold=True, color=col)
    txt(sl, x + 0.22, 5.46, 3.55, 0.80, d, size=10.8, color=GRAY, spacing=1.3)

txt(sl, M, 6.52, 12.29, 0.3, '测试自身也可能骗人：这三条是我们踩过之后写进流程的。', size=11, color=MUTED)

notes(sl, '讲什么：这一页回答「测试这么多有什么用」——三层各管一段，最后一排是测试自身的有效性。\n'
          '不念什么：表格四行不念，指一下 662 这个总数。\n'
          '被问怎么答：问「530 项界面用例是不是灌水」，答「每一项对应一个口径或一个降级分支，改判据常量必须同时改断言，否则测试红」。')

# ============================================================ P16 对比
sl = blank(prs)
foot(sl, 16, TOTAL)
head(sl, '和现成手段比，差在「谁来做最后一步」', '09 · 对比',
     '不是比谁报得准，是比谁把要素值变成可执行的动作')

rows = [
    ['手段', '覆盖尺度', '输出内容', '缺的那一步'],
    ['机场终端预报', '起降端约 10 km', '起降端能否落地', '不描述走廊中段'],
    ['区域数值模式', '约 9 km 网格', '区域要素值', '不落到航线与班次'],
    ['通用签派规则', '全国，按机场', '阈值判据', '无走廊几何与概率'],
    ['气象服务网站', '城市级', '要素查询与预警', '无判据也无处置'],
    ['本系统', '走廊全长，逐 5 km', '概率 + 判据 + 几何 + 处置', '每步附来源与版本'],
]
tbl = table(sl, M, 1.34, 12.29, rows, [1.75, 2.15, 3.3, 2.9], font=11.8, head_font=11.4,
            row_h=0.56, head_h=0.50, aligns=[PP_ALIGN.LEFT] * 4, first_bold=True)

# 高亮本系统行
for c in range(4):
    cell = tbl.cell(5, c)
    cell.fill.solid(); cell.fill.fore_color.rgb = RGBColor(0xEE, 0xF3, 0xFC)
txt(sl, M, 4.94, 12.29, 0.32, '四处相对优势', size=13.5, bold=True, color=NAVY)
adv = [('判定单元是班次', '不是城市，也不是机场'),
       ('三层解耦', '换特征集与阈值表即可迁移'),
       ('阈值外借并标注出处', '可对照标准原文核验'),
       ('四级同一套判据', '全国层与市级不设两套标准')]
for i, (t, d) in enumerate(adv):
    x = M + i * 3.08
    txt(sl, x, 5.40, 0.34, 0.26, '0%d' % (i + 1), size=11, bold=True, color=CYAN)
    txt(sl, x + 0.36, 5.38, 2.55, 0.3, t, size=11.8, bold=True, color=NAVY)
    txt(sl, x + 0.36, 5.72, 2.6, 0.5, d, size=10.4, color=GRAY, spacing=1.26)

txt(sl, M, 6.42, 12.29, 0.3,
    '已有综述指出：低空气象研究集中在要素的分钟级预警，「预报结果」到「决策服务」的转化仍是薄弱环节。',
    size=10.6, color=MUTED)

notes(sl, '讲什么：表格最后一行是重点——别人各有边界，我们做的是把边界连起来的那一步。\n'
          '不念什么：前四行不逐行念，只说「四类都在同一处停下」。\n'
          '被问怎么答：问「你和他们重复吗」，答「数据源全部公开，不重复造；我们造的是判据层，这一层公开手段里没有」。')

# ============================================================ P17 局限与路线
sl = blank(prs)
foot(sl, 17, TOTAL)
head(sl, '三条没解决的，三条接下来要做的', '10 · 总结',
     '不足写在明处：能说清边界，结论才站得住')

left_items = [('观测密度没改善', '走廊中段仍靠插值，站距 >250 km 的 11 条走廊只给人工复核。'),
              ('极端档位样本少', '能见度 <1000 m 仅 202 条（0.77%），该档 TS 可信度有限。'),
              ('模型输入与标签同源', 'AUC 0.9488 衡量的是模式场的可预测性，不等于实测命中率。')]
right_items = [('观测密化', '接入地方自动站与低空监视数据，把 100—300 km 空缺压到 30 km 内。'),
               ('标签替换', '用 METAR/ASOS 实测重建标签，消除同源，再重校准。'),
               ('空地协同', '时刻窗对接实时航迹，决策粒度由班次细化到航段。')]

txt(sl, M, 1.34, 6.0, 0.34, '现在没解决的', size=17, bold=True, color=RED)
for i, (t, d) in enumerate(left_items):
    yy = 1.86 + i * 1.54
    rect(sl, M, yy, 5.95, 1.30, RGBColor(0xFD, 0xF7, 0xF5), RGBColor(0xEC, 0xD6, 0xCF), radius=0.05)
    txt(sl, M + 0.26, yy + 0.18, 5.4, 0.3, t, size=13, bold=True, color=RGBColor(0xA8, 0x4A, 0x3A))
    txt(sl, M + 0.26, yy + 0.58, 5.45, 0.66, d, size=10.8, color=GRAY, spacing=1.3)

txt(sl, 6.86, 1.34, 6.0, 0.34, '接下来要做的', size=17, bold=True, color=GREEN)
for i, (t, d) in enumerate(right_items):
    yy = 1.86 + i * 1.54
    rect(sl, 6.86, yy, 5.95, 1.30, RGBColor(0xF5, 0xFB, 0xF7), RGBColor(0xD2, 0xE6, 0xD8), radius=0.05)
    txt(sl, 7.12, yy + 0.18, 5.4, 0.3, t, size=13, bold=True, color=GREEN)
    txt(sl, 7.12, yy + 0.58, 5.45, 0.66, d, size=10.8, color=GRAY, spacing=1.3)

txt(sl, M, 6.42, 12.29, 0.3, '本作品的目标不是提高预报精度，而是把已有预报转换成可复核的运行结论。',
    size=11.4, color=NAVY)

notes(sl, '讲什么：左边先认三条短板，右边给三条路线；结尾一句回到「我们做的是转化不是预报」。\n'
          '不念什么：左右各三条不要逐条念，挑「同源」和「标签替换」这一对讲。\n'
          '被问怎么答：问「AUC 0.9488 能不能算命中率」，答「不能，输入与标签同源，我们把它写成适用条件而不是成绩」。')

# ============================================================ P18 结尾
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
        _al.set('val', '78000')
bar(sl, 0, 0, 0.16, H, CYAN)

txt(sl, 1.05, 2.30, 8.0, 0.5, '天窗智巡', size=40, bold=True, color=WHITE, spacing=1.0)
txt(sl, 1.05, 3.05, 8.4, 1.0,
    '飞行器已经能飞，接下来比的是**谁能天天按时刻表飞**。',
    size=26, color=RGBColor(0xC8, 0xD4, 0xEA), spacing=1.3)
bar(sl, 1.05, 4.28, 3.2, 0.02, RGBColor(0x3A, 0x55, 0x8E))
txt(sl, 1.05, 4.48, 8.4, 0.9,
    '判据外借民航标准，概率经校准，结论可逐项复算；\n一帧数据、一套判据、四级作用域。',
    size=15, color=RGBColor(0x9F, 0xB3, 0xD8), spacing=1.45)
txt(sl, 1.05, 6.30, 8.0, 0.34, '知之队　·　AIC-2026-41989115　·　tianchuang.shuanzi.site',
    size=13, color=RGBColor(0x8F, 0xAB, 0xD8))

qr = os.path.join(r'C:/Users/12921/Desktop/ALC/output/决赛海报/v4/assets', 'qr.png')
if os.path.exists(qr):
    sl.shapes.add_picture(qr, Inches(10.85), Inches(4.86), width=Inches(1.62), height=Inches(1.62))
    txt(sl, 10.55, 6.56, 2.4, 0.3, '扫码查看实时运行', size=11,
        color=RGBColor(0x8F, 0xAB, 0xD8), align=PP_ALIGN.CENTER)

notes(sl, '讲什么：不总结全文，只说一句「飞行器已经能飞，剩下的是每天按不按时刻表飞」，然后停。\n'
          '不念什么：不要念「感谢聆听」。\n'
          '被问怎么答：留白等提问；被问落地，答「已经在公网跑着，二维码可以扫」。')

prs.save(OUT)
print('saved', OUT)
