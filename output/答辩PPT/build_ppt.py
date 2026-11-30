# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deck_base import *
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

prs = new_deck()
TOTAL = 18

# ============================================================ P1 封面
sl = blank(prs)
bar(sl, 0, 0, W, H, NAVY)
# 真实运行截图作底，压暗后叠深蓝蒙版
sl.shapes.add_picture(os.path.join(HERE, 'cover_bg.png'), Inches(0), Inches(0),
                      width=Inches(W), height=Inches(H))
mask = rect(sl, 0, 0, W, H, NAVY, None, radius=0)
_sp = mask.fill._xPr
_sf = _sp.find(qn('a:solidFill'))
if _sf is not None:
    _c = _sf.find(qn('a:srgbClr'))
    if _c is not None:
        _al = etree.SubElement(_c, qn('a:alpha'))
        _al.set('val', '70000')
bar(sl, 0, 0, 0.16, H, CYAN)

txt(sl, 0.95, 0.92, 9.0, 0.4, '2026 年第八届全球校园人工智能算法精英大赛 · 算法主题赛（智慧气象）',
    size=15, color=RGBColor(0x8F, 0xAB, 0xD8))
txt(sl, 0.92, 1.70, 8.6, 1.4, '天窗智巡', size=64, bold=True, color=WHITE, spacing=0.95)
txt(sl, 0.95, 2.82, 8.6, 0.58, '低空交通协同运行管理系统', size=30, bold=True,
    color=RGBColor(0x7F, 0xC8, 0xE8), spacing=1.0)
txt(sl, 0.95, 3.72, 7.4, 0.9,
    '把一帧气象数据，换算成一条**可复核的放行结论**\n——判据、几何、处置三层解耦，结论可追溯到报文',
    size=18, color=RGBColor(0xC8, 0xD4, 0xEA), spacing=1.35)

# 四个数字
xs = 0.95
for i, (n, u, lab) in enumerate([('319', '城', '覆盖城市'), ('492', '条', '低空航线'),
                                ('56', '个', '通航机场'), ('287', '个', '净空限制区')]):
    x = xs + i * 2.30
    txt(sl, x, 4.92, 1.9, 0.72, n, size=44, bold=True, color=WHITE, spacing=0.9)
    txt(sl, x, 5.70, 2.1, 0.28, f'{u} · {lab}', size=13.5, color=RGBColor(0x8F, 0xAB, 0xD8))

bar(sl, 0.95, 6.42, 3.4, 0.02, RGBColor(0x3A, 0x55, 0x8E))
txt(sl, 0.95, 6.56, 8.4, 0.34, '知之队　·　参赛编号 AIC-2026-41989115　·　2026.11　·　在线版本已上线',
    size=13.5, color=RGBColor(0x9F, 0xB3, 0xD8))
notes(sl, '开场不要念标题。一句话开场：「低空飞行最难的不是飞，是起飞前那一句准不准放行。」'
          '然后指屏幕上的四个数字：全国四张网都在这里面。20 秒内进入第二页。')

# ============================================================ P2 问题
sl = blank(prs)
head(sl, '走廊中段 200 公里，不在任何一只观测眼睛里', '01 · 问题',
     '低空巡航层 300—1000 m：地面站测不到，高空探测也不覆盖')

# 示意图
y = 1.30
rect(sl, M, y, 13.333 - 2 * M, 1.62, CARD, BORDER, radius=0.04)
# 两个机场
rect(sl, M + 0.28, y + 0.34, 2.5, 0.94, WHITE, BLUE, radius=0.05, lw=1.4)
txt(sl, M + 0.28, y + 0.50, 2.5, 0.3, '起飞机场', size=15, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
txt(sl, M + 0.28, y + 0.86, 2.5, 0.3, '本场实测 ≈ 10 km', size=12.5, color=GRAY, align=PP_ALIGN.CENTER)
rect(sl, W - M - 2.78, y + 0.34, 2.5, 0.94, WHITE, BLUE, radius=0.05, lw=1.4)
txt(sl, W - M - 2.78, y + 0.50, 2.5, 0.3, '降落机场', size=15, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
txt(sl, W - M - 2.78, y + 0.86, 2.5, 0.3, '本场实测 ≈ 10 km', size=12.5, color=GRAY, align=PP_ALIGN.CENTER)
# 中间空白
mid_x = M + 3.0
mid_w = W - 2 * M - 6.16
rect(sl, mid_x, y + 0.34, mid_w, 0.94, RGBColor(0xFA, 0xFB, 0xFE), RGBColor(0xC2, 0xCB, 0xDF),
     radius=0.05, lw=1.2)
txt(sl, mid_x, y + 0.46, mid_w, 0.34, '航路中段 100—300 km', size=16, bold=True,
    color=RGBColor(0x8A, 0x4A, 0x3A), align=PP_ALIGN.CENTER)
txt(sl, mid_x, y + 0.84, mid_w, 0.34, '无直接观测 · 平流雾高发 · 只能靠插值', size=13,
    color=RGBColor(0x9A, 0x6A, 0x5A), align=PP_ALIGN.CENTER)
# 虚线连接
for x0 in (M + 2.80, W - M - 2.80):
    bar(sl, x0, y + 0.80, 0.22, 0.02, RGBColor(0x9A, 0xA6, 0xC0))
txt(sl, M, y + 1.72, 13.3 - 2 * M, 0.3,
    '一条 300 km 的走廊在两端各有一个站，中段 200 km 内没有任何直接观测；平流雾的生成与消散恰好发生在这一段',
    size=12.5, color=MUTED)

# 三张卡
cards = [
    ('319', '城 / 960 万 km²', '平均每点代表 3 万 km²', '一个城市点的代表面积，比一条走廊的全部航段还大。', BLUE),
    ('1 h', 'METAR 更新周期', '模式网格 9 km', '判定的时效与动作的时效不匹配：起飞前 1—3 h 就要答案。', PURPLE),
    ('2 套', '观测体系都不覆盖', '300—1000 m 巡航层', '地面站测的是 10 m 风，雷达看的是雨团内部，中间那层空着。', CYAN),
]
cy = 3.42
cw = (13.333 - 2 * M - 0.36) / 3
for i, (n, u, lab, desc, col) in enumerate(cards):
    x = M + i * (cw + 0.18)
    rect(sl, x, cy, cw, 2.14, WHITE, BORDER, radius=0.05)
    bar(sl, x, cy, 0.06, 2.14, col)
    txt(sl, x + 0.24, cy + 0.20, cw - 0.4, 0.6, n, size=34, bold=True, color=col, spacing=0.9)
    txt(sl, x + 0.24, cy + 0.78, cw - 0.4, 0.28, u, size=13.5, bold=True, color=NAVY)
    txt(sl, x + 0.24, cy + 1.06, cw - 0.4, 0.28, lab, size=12, color=GRAY)
    txt(sl, x + 0.24, cy + 1.36, cw - 0.4, 0.66, desc, size=11.2, color=MUTED, spacing=1.22)

# 结论条
rect(sl, M, 5.66, 13.333 - 2 * M, 0.78, RGBColor(0x12, 0x22, 0x44), radius=0.05)
txt(sl, M + 0.28, 5.80, 12.2, 0.5,
    '缺的不是数据，是**从数据到动作的那一步**：阈值、走廊几何、时刻窗分属三个系统，没人把它合成一句话。',
    size=16, bold=False, color=WHITE, spacing=1.2)
notes(sl, '这一页是全场的「痛点锚」。不要念数字，讲一个具体场景：'
          '早上六点沈阳起雾，塔台知道机场能不能落，但不知道沈阳到长春中间那 200 公里能不能走。'
          '讲完指下面这条深色条，那是全篇的论点。')

# ============================================================ P3 四类手段
sl = blank(prs)
head(sl, '四类现成手段，都在同一处停下', '01 · 问题',
     '不是它们不好，是每一类都只走到自己的边界')
rows = [
    ['既有手段', '空间代表尺度', '它输出什么', '缺的那一环'],
    ['机场终端预报', '起降端约 10 km', '跑道与进近区能否落地', '不覆盖 100—300 km 航路中段'],
    ['区域数值模式', '约 9 km 网格', '区域平均的要素值', '落不到单条航线与具体班次'],
    ['通用签派规则', '全国，按机场', '要素是否越线的阈值', '没有绕飞几何、校准概率与代价核算'],
    ['气象服务网站', '城市级', '要素查询与预警推送', '没有判据，也没有处置动作'],
]
table(sl, M, 1.34, 13.333 - 2 * M, rows, [2.1, 2.5, 3.0, 4.0], font=13.5, head_font=11.5,
      row_h=0.62, head_h=0.52, first_bold=True,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.LEFT, PP_ALIGN.LEFT])

# 本系统行
by = 4.50
rect(sl, M, by, 13.333 - 2 * M, 0.72, RGBColor(0xEA, 0xF6, 0xF9), None, radius=0.04)
bar(sl, M, by, 0.06, 0.72, CYAN)
txt(sl, M + 0.26, by + 0.10, 2.6, 0.3, '天窗智巡', size=16, bold=True, color=CYAN)
txt(sl, M + 0.26, by + 0.42, 2.6, 0.26, '走廊级判据', size=11.2, color=GRAY)
txt(sl, M + 2.98, by + 0.10, 3.0, 0.3, '走廊全长逐 5 km', size=15.5, color=NAVY)
txt(sl, M + 5.86, by + 0.10, 3.4, 0.3, '概率 + 判据 + 几何 + 处置', size=15.5, color=NAVY)
txt(sl, M + 9.40, by + 0.10, 3.6, 0.3, '每步附来源与版本', size=15.5, color=NAVY)
txt(sl, M + 0.26, by + 0.74, 12.2, 0.26,
    '同一行里，前三列它都对得上，第四列它多了「处置」——这就是本系统补的那一段。',
    size=11.2, color=MUTED)

# 三个差异点
dy = 5.62
diffs = [('它给结论，不给要素', '输出的是一条班次结论：直飞 / 绕飞 / 暂不放行。'),
         ('它带几何，不只带阈值', '49? '),
         ('它能被复算', '每个数可回到报文、阈值出处与模型版本。')]
diffs[1] = ('它带几何，不只带阈值', '回波内核与 287 个净空区求交，绕多远是算出来的。')
dw = (13.333 - 2 * M - 0.32) / 3
for i, (t, d) in enumerate(diffs):
    x = M + i * (dw + 0.16)
    txt(sl, x, dy, dw, 0.3, '· ' + t, size=15, bold=True, color=BLUE)
    txt(sl, x, dy + 0.36, dw, 0.5, d, size=12, color=GRAY, spacing=1.2)
notes(sl, '这是「别人做什么、我们不重复什么」的定位页。'
          '讲法：先承认三类手段都很成熟（别贬低），再说它们的输出形态都不是「某班次能不能飞」。'
          '如果被问「数值模式不是也能给能见度吗」，答：给的是 9 km 网格的面平均，我们要的是航路上逐 5 km 的最差段。')

# ============================================================ P4 技术架构
sl = blank(prs)
head(sl, '技术架构：三层四段，数据进得来、结论出得去', '02 · 总体方案',
     '采集 → 计算（Python 判据 + Java 服务）→ 呈现；端侧节点离线复核')
pic_w = 8.30
sl.shapes.add_picture(os.path.join(FIG, 'fig-arch.png'), Inches(M), Inches(1.26),
                      width=Inches(pic_w))
# 右侧说明
rx = M + pic_w + 0.26
rw = W - M - rx
items = [('采集层', '五类数据源分列接入，缺测标记不补零', BLUE),
         ('计算层 · Python', '判据、概率、几何、期望损失；纯 Python 前向', PURPLE),
         ('计算层 · Java', '会话、台账、导出、鉴权；热路径字节透传', CYAN),
         ('呈现层', '态势 / 走廊 / 推演 / 台账 / 口径 五区', BLUE)]
iy = 1.30
for t, d, col in items:
    rect(sl, rx, iy, rw, 0.84, WHITE, BORDER, radius=0.05)
    bar(sl, rx, iy, 0.05, 0.84, col)
    txt(sl, rx + 0.18, iy + 0.10, rw - 0.28, 0.28, t, size=13.5, bold=True, color=col)
    txt(sl, rx + 0.18, iy + 0.40, rw - 0.28, 0.42, d, size=10.8, color=GRAY, spacing=1.15)
    iy += 0.94
# 端侧
rect(sl, rx, iy, rw, 0.86, RGBColor(0xFD, 0xF2, 0xF0), RGBColor(0xE6, 0xB8, 0xB0), radius=0.05)
txt(sl, rx + 0.18, iy + 0.10, rw - 0.28, 0.28, '端侧节点（离线复核）', size=13.5, bold=True, color=RED)
txt(sl, rx + 0.18, iy + 0.40, rw - 0.28, 0.42, 'ESP32-S3，同特征同阈值，断网出同档位判决', size=10.8,
    color=GRAY, spacing=1.15)
# 底部条
byt = 6.12
rect(sl, M, byt, 13.333 - 2 * M, 0.62, CARD2, None, radius=0.04)
txt(sl, M + 0.24, byt + 0.16, 12.4, 0.34,
    '**不设独立网关**：前端静态资源打进 Java 制品，两个 systemd 单元即完成部署 —— 单机 2 核 / 3.7 GB 跑完 319 城 × 492 条航线。',
    size=13, color=NAVY)
notes(sl, '这一页是评委看架构的地方，讲三层而不是讲技术栈名字。'
          '重点一句：「我们没有微服务，也没有网关，两个进程一台机器，因为要证明的是判据成立，不是架构复杂。」'
          '被问为什么不用 K8s：2 核机器上 K8s 本身就要吃掉一半内存。')

# ============================================================ P5 五段链路
sl = blank(prs)
head(sl, '一条结论要过五道关，每道关都有退路', '02 · 总体方案',
     '任一段可单独停用，下游转降级路径 —— 这是能做对照实验的前提')
sl.shapes.add_picture(os.path.join(FIG, 'fig-chain.png'), Inches(M), Inches(1.24),
                      width=Inches(7.35))
rx = M + 7.35 + 0.30
rw = W - M - rx
txt(sl, rx, 1.26, rw, 0.3, '为什么拆成五段', size=15, bold=True, color=NAVY)
txt(sl, rx, 1.62, rw, 1.1,
    '段与段之间只传结构化输出，不共享中间状态。\n好处是每一段都能被单独关掉，看下游怎么退化 —— 第五章的对照实验就是这么做的。',
    size=11.5, color=GRAY, spacing=1.3)
rows = [['段', '失败时怎么办'],
        ['①观测同化', '标缺测，不填默认值'],
        ['②概率推断', '该城不出概率，退回规则'],
        ['③阈值判据', '档位为空，不下结论'],
        ['④绕飞几何', '标无备选，只能改时隙'],
        ['⑤班次处置', '转人工复核，留原始输入']]
table(sl, rx, 2.86, rw, rows, [1.5, 3.0], font=10.8, head_font=9.2, row_h=0.50, head_h=0.40,
      first_bold=True, first_color=BLUE)
txt(sl, rx, 6.30, rw, 0.4, '「失败也有明确出口」比「成功路径跑通」更难写。', size=11.5,
    color=MUTED, italic=True)
notes(sl, '这页不要逐段念。讲两件事：一是为什么这么切（判据、几何、处置本来就是三件事）；'
          '二是右表的意义 ——「降级路径是设计出来的，不是出错后临时处理」。'
          '追问「哪一段最容易坏」：观测同化，因为源站会停更，所以我们标滞后分钟而不是拿旧帧顶。')

# ============================================================ P6 创新一
sl = blank(prs)
head(sl, '创新点一：判据只在一处定义，改一次全仓生效', '03 · 创新',
     '针对的是「同一要素多处赋值，运行三个月后前后端不一致」这类慢性病')

# 左：问题图示
lx, lw = M, 5.9
rect(sl, lx, 1.26, lw, 2.10, RGBColor(0xFD, 0xF6, 0xF5), RGBColor(0xE8, 0xC4, 0xBE), radius=0.04)
txt(sl, lx + 0.24, 1.38, lw - 0.4, 0.3, '如果不收口，会变成这样', size=13.5, bold=True, color=RED)
for i, (name, val, col) in enumerate([('前端常量', '0.75', RED), ('后端判据', '0.80', RED),
                                      ('导出脚本', '0.70', ORANGE)]):
    bx = lx + 0.30 + i * 1.82
    rect(sl, bx, 1.80, 1.62, 0.92, WHITE, RGBColor(0xE0, 0xC0, 0xBA), radius=0.05)
    txt(sl, bx, 1.90, 1.62, 0.26, name, size=10.8, color=GRAY, align=PP_ALIGN.CENTER)
    txt(sl, bx, 2.16, 1.62, 0.44, val, size=23, bold=True, color=col, align=PP_ALIGN.CENTER)
txt(sl, lx + 0.30, 2.84, lw - 0.5, 0.4, '同一班次算出三个结论，且没人知道哪个对', size=11.5,
    color=RED)

# 右：三步做法
rx, rw = M + lw + 0.30, W - M - (M + lw + 0.30)
steps = [('① 收成常量表', '阈值只在后端一处定义，界面不保留副本'),
         ('② 界面读同一份', '判据条的虚线位置与后端比较用的是同一组数'),
         ('③ 用断言锁死', '改常量必须同时改断言，否则测试红 —— 改成显式动作')]
sy = 1.26
for i, (t, d) in enumerate(steps):
    rect(sl, rx, sy, rw, 0.66, WHITE, BORDER, radius=0.05)
    bar(sl, rx, sy, 0.05, 0.66, PURPLE)
    txt(sl, rx + 0.18, sy + 0.08, rw - 0.3, 0.26, t, size=13.5, bold=True, color=PURPLE)
    txt(sl, rx + 0.18, sy + 0.36, rw - 0.3, 0.26, d, size=10.8, color=GRAY)
    sy += 0.74

# 底部常量清单
bart = 3.62
rect(sl, M, bart, 13.333 - 2 * M, 1.10, CARD, BORDER, radius=0.04)
txt(sl, M + 0.24, bart + 0.12, 4.0, 0.28, '全仓只有这一份常量', size=12.5, bold=True, color=NAVY)
cols = [('回波分档', '15 / 35 / 45 / 60 dBZ', BLUE),
        ('风险分档', '0.35 / 0.75', PURPLE),
        ('模型概率', '0.35 / 0.60', CYAN),
        ('时间归一', 'minute % 1440', ORANGE)]
for i, (t, v, col) in enumerate(cols):
    x = M + 0.24 + i * 3.18
    txt(sl, x, bart + 0.46, 3.0, 0.26, t, size=10.8, color=MUTED)
    txt(sl, x, bart + 0.72, 3.0, 0.28, v, size=13.5, bold=True, color=col)

# 效果条
rect(sl, M, 5.14, 13.333 - 2 * M, 1.36, RGBColor(0x11, 0x1E, 0x3C), radius=0.05)
txt(sl, M + 0.34, 5.06, 12.3, 0.32, '这条约束解决了什么', size=13.5, bold=True,
    color=RGBColor(0x7F, 0xC8, 0xE8))
txt(sl, M + 0.34, 5.58, 12.3, 0.88,
    '阈值漂移在运行状态里看不见：界面显示 0.75、后端执行 0.80，屏幕上不会报错，只会让同一班次在两处得到不同结论。\n'
    '收口之后，「改判据」变成一个必须显式提交、必须同步改断言的**动作**，而不是某次提交里顺手改的一个数。',
    size=14, color=WHITE, spacing=1.4)
notes(sl, '创新点不要讲成「我们代码写得好」。讲的是：判据漂移是这类系统最容易死的地方，而且死了不报警。'
          '举例：曾经把 dBZ 阈值在雷达侧写成 32/41，与主判据的 35/45 不一致，'
          '结果是「已经判了对流要绕飞，图上却画成深绿」。这就是漂移的样子。'
          '（讲这段要快，落脚在「所以我们用断言把它锁死了」。）')

# ============================================================ P7 创新二
sl = blank(prs)
head(sl, '创新点二：把雷达回波算成一个「能绕开的形状」', '03 · 创新',
     '图像本身不能算距离，要先把它变成几何体')

flow = [('① 取外场', '45 dBZ\n外轮廓', BLUE, '离散、断续、带尖刺'),
        ('② 内缩 9 km', '生成内核\n去掉毛刺', PURPLE, '形状与像元噪声分离'),
        ('③ 与航线求交', '逐 5 km\n采样点', CYAN, '算出穿了多少段'),
        ('④ 出绕飞方案', '备选航路\n+ 额外航程', GREEN, '给出「绕多远」')]
fw = (13.333 - 2 * M - 0.54) / 4
for i, (t, mid, col, note) in enumerate(flow):
    x = M + i * (fw + 0.18)
    rect(sl, x, 1.28, fw, 1.58, WHITE, BORDER, radius=0.05)
    bar(sl, x, 1.28, fw, 0.05, col)
    txt(sl, x + 0.16, 1.40, fw - 0.28, 0.26, t, size=13.5, bold=True, color=col)
    txt(sl, x + 0.16, 1.72, fw - 0.28, 0.62, mid, size=15, bold=True, color=NAVY, spacing=1.15)
    txt(sl, x + 0.16, 2.40, fw - 0.28, 0.4, note, size=10.5, color=MUTED, spacing=1.15)
    if i < 3:
        txt(sl, x + fw - 0.02, 1.92, 0.24, 0.3, '›', size=21, bold=True, color=BORDER)

# 关键数字
nums = [('104.87° → 39.21°', '最差外角：内缩前后的形状稳定性', PURPLE),
        ('0 / 945', '跨帧泄漏：相邻时次不再出现形状跳变', BLUE),
        ('113 / 492', '穿越净空限制区的航线（23%）', CYAN),
        ('35 283 km²', '限制区覆盖面积，占陆域 0.37%', GREEN)]
ny = 3.10
for i, (v, d, col) in enumerate(nums):
    x = M + (i % 2) * 6.32
    yy = ny + (i // 2) * 1.30
    rect(sl, x, yy, 6.0, 1.12, CARD, None, radius=0.04)
    txt(sl, x + 0.24, yy + 0.14, 5.5, 0.42, v, size=23, bold=True, color=col)
    txt(sl, x + 0.24, yy + 0.66, 5.5, 0.34, d, size=11.5, color=GRAY)

# 右下图
sl.shapes.add_picture(os.path.join(FIG, 'profile.png'), Inches(8.30), Inches(3.10),
                      width=Inches(4.50))
txt(sl, 8.30, 5.92, 4.5, 0.26, '走廊页实拍：回波压线段与绕飞路径', size=10, color=MUTED,
    align=PP_ALIGN.CENTER)

rect(sl, M, 6.52, 7.6, 0.52, RGBColor(0x11, 0x1E, 0x3C), radius=0.04)
txt(sl, M + 0.22, 6.62, 7.2, 0.34,
    '先做减法再做加法：**把噪声剪掉，几何才稳定**。', size=13.5, color=WHITE)
notes(sl, '这是最能体现「我们真算过」的一页。讲清楚为什么必须内缩：'
          '直接拿雷达外轮廓做布尔差集，交叉处会留下伸进空域的尖刺，下一帧又变一个样，绕飞路径会来回跳。'
          '内缩 9 km 之后形状连续，跨帧泄漏从 0/945 变成干净。'
          '被问「9 km 怎么定的」：按 1 km 像元尺度试了三档（6/9/12），9 km 时外角最小且不吞掉弱回波。')

# ============================================================ P8 创新三
sl = blank(prs)
head(sl, '创新点三：校准之后，模型只能收紧不能放宽', '03 · 创新',
     '两个动作：把分数变成频率；把融合写成不等式')

# 左：校准表
txt(sl, M, 1.24, 6.2, 0.3, '① 保序回归：让 0.30 真的等于三十分之一', size=14, bold=True, color=NAVY)
rows = [['原始分', '0.10', '0.20', '0.30', '0.50', '0.60', '0.80'],
        ['实际频率', '0.7%', '2.1%', '3.1%', '7.3%', '14.7%', '29.6%']]
table(sl, M, 1.62, 6.4, rows, [1.35, 0.85, 0.85, 0.85, 0.85, 0.85, 0.85], font=12.5,
      head_font=10, row_h=0.46, head_h=0.44, first_bold=True,
      aligns=[PP_ALIGN.LEFT] + [PP_ALIGN.CENTER] * 6)
txt(sl, M, 2.62, 6.4, 0.72,
    '92 个节点构造单调映射：不改变排序（AUC 不变），只改变每个数的含义。\n'
    '校准前拿 0.30 当停飞线，实际执行的严格程度是设计值的十倍。',
    size=11.5, color=GRAY, spacing=1.3)

# 左下：AUC vs TS
rect(sl, M, 3.50, 6.4, 1.62, CARD, BORDER, radius=0.04)
txt(sl, M + 0.22, 3.62, 6.0, 0.28, '两个数不能混着说', size=12, bold=True, color=NAVY)
txt(sl, M + 0.22, 3.96, 2.9, 0.42, 'AUC 0.9488', size=19, bold=True, color=BLUE)
txt(sl, M + 0.22, 4.42, 2.9, 0.26, '排序能力，与阈值无关', size=10.5, color=MUTED)
txt(sl, M + 3.24, 3.96, 2.9, 0.42, 'TS 0.2559', size=19, bold=True, color=PURPLE)
txt(sl, M + 3.24, 4.42, 2.9, 0.26, '阈值 0.25 下的命中技巧', size=10.5, color=MUTED)
txt(sl, M + 0.22, 4.74, 6.0, 0.26, '正样本只占 6.58%，所以不写「准确率 94.88%」。', size=10.8,
    color=RED)

# 右：不等式
rx = 7.24
rw = W - M - rx
txt(sl, rx, 1.24, rw, 0.3, '② 单调融合：写成一条不等式', size=14, bold=True, color=NAVY)
rect(sl, rx, 1.62, rw, 1.22, RGBColor(0x11, 0x1E, 0x3C), radius=0.05)
txt(sl, rx + 0.24, 1.78, rw - 0.4, 0.4, '融合档位  ≥  规则档位', size=21, bold=True, color=WHITE)
txt(sl, rx + 0.24, 2.28, rw - 0.4, 0.34, '取更严者；模型只能加重，不能翻案', size=11.5,
    color=RGBColor(0x9F, 0xC8, 0xE8))

# 四种组合
txt(sl, rx, 3.00, rw, 0.28, '四种组合，结论只有一种方向', size=11.5, bold=True, color=GRAY)
comb = [('规则 可飞 · 模型 安全', '直飞', GREEN),
        ('规则 可飞 · 模型 有风险', '停飞（收紧）', RED),
        ('规则 停飞 · 模型 安全', '停飞（不翻案）', RED),
        ('规则 停飞 · 模型 有风险', '停飞', RED)]
cy = 3.34
for a, b, col in comb:
    rect(sl, rx, cy, rw, 0.50, WHITE, BORDER, radius=0.04)
    txt(sl, rx + 0.16, cy + 0.12, rw - 1.9, 0.26, a, size=11.2, color=GRAY)
    txt(sl, rx + rw - 1.78, cy + 0.11, 1.62, 0.28, b, size=11.5, bold=True, color=col,
        align=PP_ALIGN.RIGHT)
    cy += 0.58
txt(sl, rx, 5.78, rw, 0.5, '只有一格是绿的 —— 这就是「单向」的意思。', size=11.5, color=MUTED, italic=True)

rect(sl, M, 5.52, 6.4, 0.92, RGBColor(0xEA, 0xF6, 0xF9), None, radius=0.04)
txt(sl, M + 0.24, 5.74, 6.0, 0.56,
    '审计路径因此只有一步：**两个数比大小**，不需要解释模型内部。', size=13, color=NAVY)
notes(sl, '这页回答「模型会不会把不该飞的班次放出去」——不会，因为写成了不等式，不是靠概率大小。'
          'AUC/TS 那段要主动说，别等评委问：我们从来不说准确率 94.88%，那是把排序能力当成命中率。'
          '补一句：校准的意义是让 0.30 有物理含义，不然阈值没法和外面对齐。')

# ============================================================ P9 创新四
sl = blank(prs)
head(sl, '创新点四：先挪时间，再改航，最后才停飞', '03 · 创新',
     '处置顺序固定，并给「取消」加一条约束 —— 否则算法会退化成一律停飞')

# 三步流程
steps = [('1', '先挪时隙', '同航路、换时段', '代价最小，运力不损失', GREEN),
         ('2', '再改航绕飞', '绕开回波内核', '增加里程，仍在计划内', BLUE),
         ('3', '最后才停飞', '两者都不可行', '计入取消与赔偿', RED)]
sw = (13.333 - 2 * M - 0.44) / 3
for i, (n, t, d, note, col) in enumerate(steps):
    x = M + i * (sw + 0.22)
    rect(sl, x, 1.28, sw, 1.46, WHITE, BORDER, radius=0.05)
    bar(sl, x, 1.28, sw, 0.05, col)
    txt(sl, x + 0.22, 1.40, 0.5, 0.5, n, size=24, bold=True, color=col, spacing=0.9)
    txt(sl, x + 0.72, 1.44, sw - 0.9, 0.3, t, size=15, bold=True, color=NAVY)
    txt(sl, x + 0.22, 1.94, sw - 0.44, 0.26, d, size=11.5, color=GRAY)
    txt(sl, x + 0.22, 2.26, sw - 0.44, 0.26, note, size=10.8, color=MUTED)

# 约束
rect(sl, M, 2.94, 7.4, 1.30, RGBColor(0xFD, 0xF6, 0xF5), RGBColor(0xE8, 0xC4, 0xBE), radius=0.05)
txt(sl, M + 0.24, 3.04, 7.0, 0.28, '如果没有这条约束', size=12, bold=True, color=RED)
txt(sl, M + 0.24, 3.34, 7.0, 0.8,
    '概率只要略高于 1.8%，最优比较就会选中「取消」——形式上满足安全，实质是算法失效：\n全网同一时刻集体停飞。',
    size=11.5, color=RGBColor(0x7A, 0x3A, 0x30), spacing=1.3)

rect(sl, 8.16, 2.94, W - M - 8.16, 1.30, RGBColor(0xEC, 0xF7, 0xF1),
     RGBColor(0xB8, 0xD8, 0xC4), radius=0.05)
txt(sl, 8.40, 3.04, 4.0, 0.28, '加了这条约束', size=12, bold=True, color=GREEN)
txt(sl, 8.40, 3.34, 4.0, 0.8, '备选航路可飞概率 < 0.80 时，\n取消不参与最优比较。', size=11.5,
    color=RGBColor(0x1E, 0x5A, 0x38), spacing=1.3)

# 结果
res = [('2856 → 0', '取消班次', GREEN), ('2848', '改航班次', BLUE),
       ('8 班 / 320 min', '延误', ORANGE), ('0.1%', '占计划总时长', PURPLE)]
for i, (v, d, col) in enumerate(res):
    x = M + i * 3.16
    rect(sl, x, 4.44, 3.0, 1.06, CARD, None, radius=0.04)
    txt(sl, x + 0.20, 4.54, 2.7, 0.42, v, size=20, bold=True, color=col)
    txt(sl, x + 0.20, 5.02, 2.7, 0.28, d, size=11.2, color=GRAY)

rect(sl, M, 5.70, 13.333 - 2 * M, 0.96, RGBColor(0x11, 0x1E, 0x3C), radius=0.05)
txt(sl, M + 0.30, 5.84, 12.4, 0.7,
    '同一套判定，如果改成「遇到风险就取消」，处置代价会从 **0.1%** 涨到 **30% 以上**。\n'
    '差的不是准确性，是**处置顺序**——这也是我们把它写进系统而不是留给调度员临场判断的原因。',
    size=13.5, color=WHITE, spacing=1.4)
notes(sl, '这页讲「代价」。评委最容易被 0.1% 打动，但必须先讲清楚顺序，否则像凑数。'
          '重点在中间那条约束：没有它，算法会退化成一律停飞，而且是数学意义上的最优解。'
          '被问「顺序为什么不能按代价实时算」：可以算，但结果不可复述，同一情形两次给不同处置，运行方无法审计。')

# ============================================================ P10 落地一：操作视频
sl = blank(prs)
head(sl, '落地一：现场不操作，我们录好给你看', '04 · 落地',
     '3 分 12 秒操作实录：全国态势一路点到单班次取证，全程真实运行、未剪辑')
gif_w = 7.55
rect(sl, M, 1.24, gif_w, 4.60, RGBColor(0x0D, 0x12, 0x24), RGBColor(0x3A, 0x44, 0x60),
     radius=0.04, lw=1.2)
play = sl.shapes.add_shape(MSO_SHAPE.OVAL, Inches(M + gif_w / 2 - 0.50), Inches(2.92),
                           Inches(1.00), Inches(1.00))
play.fill.solid(); play.fill.fore_color.rgb = BLUE
play.line.color.rgb = RGBColor(0x6F, 0xA8, 0xE0); play.line.width = Pt(1.4)
play.shadow.inherit = False
txt(sl, M + gif_w / 2 - 0.11, 3.14, 0.4, 0.5, '▶', size=24, color=WHITE, align=PP_ALIGN.CENTER)
txt(sl, M, 4.14, gif_w, 0.32, '操作实录　3:12', size=15, bold=True, color=WHITE,
    align=PP_ALIGN.CENTER)
txt(sl, M, 4.52, gif_w, 0.30, '全国 → 东北 → 辽宁 → 沈阳 → 单班次八段',
    size=10.5, color=RGBColor(0x8F, 0xA8, 0xC8), align=PP_ALIGN.CENTER)
txt(sl, M, 5.94, gif_w, 0.26, '（视频文件拷入后此处自动可播）', size=10, color=MUTED,
    align=PP_ALIGN.CENTER)

rx = M + gif_w + 0.28
rw = W - M - rx
txt(sl, rx, 1.24, rw, 0.3, '这 3 分钟里能看到什么', size=14, bold=True, color=NAVY)
segs = [('0:00—0:40', '全国态势：319 城 492 条，一帧数据'),
        ('0:40—1:30', '四级下钻：判据不动，只换切片'),
        ('1:30—2:20', '点开一个班次：八段链路逐段看'),
        ('2:20—3:12', '口径页：每个数的分母与出处')]
for i, (t, d) in enumerate(segs):
    yy = 1.62 + i * 0.90
    rect(sl, rx, yy, rw, 0.78, WHITE, BORDER, radius=0.04)
    bar(sl, rx, yy, 0.05, 0.78, BLUE)
    txt(sl, rx + 0.16, yy + 0.08, rw - 0.28, 0.26, t, size=11.5, bold=True, color=BLUE)
    txt(sl, rx + 0.16, yy + 0.36, rw - 0.28, 0.36, d, size=10.5, color=GRAY, spacing=1.15)

rect(sl, rx, 5.34, rw, 0.66, RGBColor(0x11, 0x1E, 0x3C), radius=0.04)
txt(sl, rx + 0.16, 5.44, rw - 0.28, 0.48, '全部在 2 核 / 3.7 GB 单机完成', size=11.5,
    bold=True, color=WHITE)
notes(sl, '现场不操作浏览器，放视频。播放前一句话：「接下来的三分钟是我们真实操作，没有剪辑；'
          '左边是画面，右边是这 3 分钟的时间轴。」'
          '播放时不说话；到 1:30 可以暂停，指着一行说「这一行就是它的判据」。'
          '万一投影放不出来，直接跳第 11 页动图，不要现场排障。')

# ============================================================ P11 落地二：五区联动
sl = blank(prs)
head(sl, '落地二：五个功能区，读的是同一份载荷', '04 · 落地',
     '动图为页签切换：态势 → 台账 → 推演 → 口径，同一个班的数在五处对得上')
sl.shapes.add_picture(os.path.join(HERE, 'g2-zones.gif'), Inches(M), Inches(1.24),
                      width=Inches(gif_w))
txt(sl, M, 6.02, gif_w, 0.28, '▲ 动图：切页签换的是视图，不是数据源', size=10.8, color=MUTED,
    align=PP_ALIGN.CENTER)

zones = [('态势', '全国至市四级地图，319 城 / 492 条', BLUE),
         ('走廊', '单条航路逐 5 km 剖面与绕飞段', PURPLE),
         ('推演', '一个班次的八段判定链路', CYAN),
         ('台账', '申请 / 计划 / 实际三时刻与处置档', BLUE),
         ('口径', '每个数的分子、分母与出处', GREEN)]
zy = 1.24
for nm, d, col in zones:
    rect(sl, rx, zy, rw, 0.82, WHITE, BORDER, radius=0.05)
    bar(sl, rx, zy, 0.05, 0.82, col)
    txt(sl, rx + 0.18, zy + 0.09, rw - 0.3, 0.28, nm, size=13, bold=True, color=col)
    txt(sl, rx + 0.18, zy + 0.39, rw - 0.3, 0.36, d, size=10.5, color=GRAY, spacing=1.15)
    zy += 0.92
txt(sl, rx, zy + 0.10, rw, 0.5, '五个区共用一份缓存载荷 —— 同一帧内，五处不可能出现两个数。',
    size=10.8, color=MUTED, italic=True)
notes(sl, '这页回答「是不是只有一个页面好看」。'
          '讲法：五个区不是五个系统，是同一份载荷的五个视图，所以口径天然一致。'
          '如果时间紧，这页可以 15 秒带过，重点留给下一页的八段推演。')

# ============================================================ P12 落地三：八段推演
sl = blank(prs)
head(sl, '落地三：一个班次，八段可查', '04 · 落地',
     '现场问到哪一段，就点开哪一段 —— 不必回到后台翻日志')
pw = 7.90
sl.shapes.add_picture(os.path.join(FIG, 'descent.png'), Inches(M), Inches(1.24),
                      width=Inches(pw))
txt(sl, M, 6.28, pw, 0.28, '推演页实拍：左侧班次列表，右上航线定位，下方八段链路（首段展开）',
    size=10.5, color=MUTED, align=PP_ALIGN.CENTER)

seg = [('① 观测', '报文原文与缺测标记'), ('② 判据', '四条阈值与接近度'),
       ('③ 概率', '28 维输入与输出'), ('④ 反事实', '不处置会怎样'),
       ('⑤ 损失', '直飞/绕飞/延期代价'), ('⑥ 结论', '档位与放行条件'),
       ('⑦ 对照', '去掉模型层的差异'), ('⑧ 台账', '三时刻与最终处置')]
sx = M + pw + 0.26
sw2 = W - M - sx
for i, (a_, b_) in enumerate(seg):
    x = sx + (i % 2) * (sw2 / 2)
    yy = 1.28 + (i // 2) * 0.86
    rect(sl, x, yy, sw2 / 2 - 0.10, 0.76, WHITE, BORDER, radius=0.04)
    txt(sl, x + 0.14, yy + 0.08, sw2 / 2 - 0.3, 0.26, a_, size=11.5, bold=True, color=BLUE)
    txt(sl, x + 0.14, yy + 0.36, sw2 / 2 - 0.3, 0.34, b_, size=9.6, color=GRAY, spacing=1.12)

rect(sl, sx, 4.86, sw2, 1.30, RGBColor(0x11, 0x1E, 0x3C), radius=0.04)
txt(sl, sx + 0.18, 4.98, sw2 - 0.32, 1.08,
    '八段的价值不是好看：\n每一段都能被单独质疑，\n也都能单独回答。', size=12.5, color=WHITE, spacing=1.4)
notes(sl, '现场不操作，这页靠讲。指左侧截图：「这是同一帧里点开的一个班次，下面这八行就是它的判据。」'
          '讲法：「评委如果问『这个 0.72 怎么来的』，我不用回后台，从第 2 段点开就是四条阈值和实测值。」'
          '不要说「我们做了八段」，要说「它能被问倒在哪一段」。'
          '如果时间允许，可以回放视频到 1:30 处定住，指着那一行当证据。')

# ============================================================ P13 落地四：端侧
sl = blank(prs)
head(sl, '落地四：断网了，档位还在', '04 · 落地',
     'ESP32-S3 端侧节点：同 28 维特征、同阈值，独立算一遍并给出同档位判决')

# 左：参数表
rows = [['项目', '取值'],
        ['主控', 'ESP32-S3-N16R8（16 MB / 8 MB）'],
        ['屏幕', '1.9 英寸 ST7789，170 × 320'],
        ['端侧模型', '树集成，28.6k 节点'],
        ['单次推理', '8.7 ms'],
        ['固件占用', '716 692 B / 3 145 728 B'],
        ['静态内存', '24 416 B / 327 680 B'],
        ['判决输出', 'RELEASE / WATCH / CAUTION / HOLD']]
table(sl, M, 1.26, 6.55, rows, [1.45, 3.6], font=11.5, head_font=10, row_h=0.50, head_h=0.44,
      first_bold=True, first_color=BLUE)

# 右：屏显示意
sxc = 7.42
rect(sl, sxc, 1.26, 5.4, 3.96, RGBColor(0x10, 0x14, 0x22), RGBColor(0x3A, 0x44, 0x60), radius=0.06)
txt(sl, sxc + 0.30, 1.40, 4.8, 0.26, '屏显（离线状态）', size=10.8, color=RGBColor(0x7A, 0x86, 0xA8))
txt(sl, sxc + 0.30, 1.72, 2.4, 0.40, 'p = 0.7321', size=23, bold=True,
    color=RGBColor(0x7F, 0xD8, 0xB0))
txt(sl, sxc + 2.90, 1.78, 2.2, 0.30, 'raw 0.7298', size=11.5, color=RGBColor(0x9A, 0xA6, 0xC4))
rect(sl, sxc + 0.30, 2.22, 2.5, 0.44, RGBColor(0xC0, 0x6A, 0x0E), None, radius=0.05)
txt(sl, sxc + 0.30, 2.30, 2.5, 0.30, 'CAUTION 谨慎', size=12.5, bold=True, color=WHITE,
    align=PP_ALIGN.CENTER)
txt(sl, sxc + 3.05, 2.28, 2.0, 0.28, 'sample S1', size=10, color=RGBColor(0x7A, 0x86, 0xA8))
txt(sl, sxc + 0.30, 2.84, 4.8, 0.26, '28.6k nodes · 8.7 ms · edge-vis', size=10.5,
    color=RGBColor(0x9A, 0xA6, 0xC4))
bar(sl, sxc + 0.30, 3.18, 4.8, 0.012, RGBColor(0x30, 0x38, 0x50))
txt(sl, sxc + 0.30, 3.30, 4.8, 0.26, 'OFFLINE / NO CLOUD', size=10.8, bold=True,
    color=RGBColor(0xB0, 0x7A, 0x6A))
txt(sl, sxc + 0.30, 3.62, 4.8, 0.6,
    '传感器只报设备健康，不参与裁决', size=10, color=RGBColor(0x7A, 0x86, 0xA8))

# 底：三个数字 + 口径
nums = [('22%', '固件占程序区', '716 692 B'), ('7%', '静态内存占用', '24 416 B'),
        ('8.7 ms', '单次推理', '28.6k 节点')]
for i, (v, d, s2) in enumerate(nums):
    x = M + i * 2.22
    txt(sl, x, 5.42, 2.1, 0.48, v, size=26, bold=True, color=PURPLE)
    txt(sl, x, 5.94, 2.1, 0.26, d, size=10.5, color=GRAY)
    txt(sl, x, 6.18, 2.1, 0.26, s2, size=10, color=MUTED)

rect(sl, 7.42, 5.42, 5.4, 0.96, RGBColor(0xFD, 0xF6, 0xF5), RGBColor(0xE8, 0xC4, 0xBE), radius=0.04)
txt(sl, 7.60, 5.52, 5.05, 0.8,
    '它只复核、不决策：无放行裁量权。\n只主张「档位一致」，不主张两端概率相同。', size=10.5,
    color=RGBColor(0x7A, 0x3A, 0x30), spacing=1.3)
notes(sl, '硬件页最怕被问「装到机场了吗」。标准回答：样机与单机验证已完成，56 个机场是设计覆盖目标，未现场部署。'
          '主动交底比被问出来好。'
          '另外强调「只主张档位一致」——这句话能挡住 90% 的追问。')

# ============================================================ P14 成效一：暴露归零
sl = blank(prs)
head(sl, '2640 架次越界放行，降到 0', '05 · 成效',
     '2025-01-05 沈阳大雾，7760 个班次反事实重放：同一帧气象、同一份时刻表，只切换裁决层')

# 左：两组数字
rect(sl, M, 1.26, 6.10, 1.52, RGBColor(0xFD, 0xF6, 0xF5), RGBColor(0xE8, 0xC4, 0xBE), radius=0.05)
txt(sl, M + 0.26, 1.36, 3.0, 0.28, 'A 组 · 关掉裁决层', size=11.5, bold=True, color=RED)
txt(sl, M + 0.26, 1.62, 3.4, 0.92, '2640', size=48, bold=True, color=RED, spacing=0.85)
txt(sl, M + 3.30, 1.70, 2.6, 0.32, '架次', size=14, bold=True, color=RED)
txt(sl, M + 3.30, 2.06, 2.6, 0.56, '飞入不可飞走廊', size=13.5, color=RGBColor(0x7A, 0x3A, 0x30))

rect(sl, M, 2.90, 6.10, 1.52, RGBColor(0xEC, 0xF7, 0xF1), RGBColor(0xB8, 0xD8, 0xC4), radius=0.05)
txt(sl, M + 0.26, 3.00, 3.4, 0.28, 'C 组 · 启用完整链路', size=11.5, bold=True, color=GREEN)
txt(sl, M + 0.26, 3.26, 2.0, 0.92, '0', size=48, bold=True, color=GREEN, spacing=0.85)
txt(sl, M + 1.30, 3.34, 2.6, 0.32, '架次（−100%）', size=13.5, bold=True, color=GREEN)
txt(sl, M + 1.30, 3.70, 4.5, 0.56, '给定气象输入下，没有一次越界放行', size=13.5, color=RGBColor(0x1E, 0x5A, 0x38))

# 右：改判拆解
rx2 = 6.86
rw2 = W - M - rx2
txt(sl, rx2, 1.26, rw2, 0.3, '改判 3048 班，拆开看谁在起作用', size=13.5, bold=True, color=NAVY)
bw = rw2
w1 = bw * 0.866
rect(sl, rx2, 1.62, w1, 0.58, BLUE, None, radius=0.03)
rect(sl, rx2 + w1, 1.62, bw - w1, 0.58, PURPLE, None, radius=0.03)
txt(sl, rx2 + 0.14, 1.74, w1 - 0.2, 0.32, '观测越线 2640 班（86.6%）', size=10.8, bold=True, color=WHITE)
txt(sl, rx2 + w1 + 0.10, 1.74, bw - w1 - 0.16, 0.32, '模型 408', size=10.5, bold=True, color=WHITE)
txt(sl, rx2, 2.28, bw, 0.26, '概率越过 0.15 / 0.25 两档触发，占 13.4% —— 这才是模型自己的贡献', size=10,
    color=GRAY)

notes2 = [('86.6%', '观测直接触发', '能见度与回波越线，规则层就能判'),
          ('13.4%', '模型提前拦下', '观测还没越线，概率已越过阈值')]
for i, (v, t, d) in enumerate(notes2):
    yy = 2.64 + i * 1.06
    rect(sl, rx2, yy, rw2, 0.94, CARD, None, radius=0.04)
    txt(sl, rx2 + 0.18, yy + 0.12, 1.5, 0.40, v, size=18, bold=True, color=BLUE)
    txt(sl, rx2 + 1.66, yy + 0.14, rw2 - 1.84, 0.26, t, size=11.2, bold=True, color=NAVY)
    txt(sl, rx2 + 1.66, yy + 0.42, rw2 - 1.84, 0.42, d, size=10, color=GRAY, spacing=1.15)

rect(sl, M, 4.86, 13.333 - 2 * M, 1.98, RGBColor(0x11, 0x1E, 0x3C), radius=0.05)
txt(sl, M + 0.30, 5.02, 12.4, 0.30, '这个 0 是什么意思，什么意思都不是', size=12.5, bold=True,
    color=RGBColor(0x7F, 0xC8, 0xE8))
txt(sl, M + 0.30, 5.36, 12.5, 1.34,
    '它表示：**在给定的气象输入下，没有出现越界放行**。\n'
    '它不表示运行风险为零 —— 观测稀疏处插值本身有误差，那时结论的置信度由「站距 > 250 km 不输出可飞」这条降级规则承担。\n'
    '两组口径也不同：2640 是一次雾过程累计的架次，单帧停飞十几架，两者不能相加、不能同坐标比较。',
    size=13, color=WHITE, spacing=1.5)
notes(sl, '这是全场最重要的数字，也是最容易被攻击的数字。必须先自己限定，再讲结果。'
          '讲法：「2640 到 0，这个 0 只说明一件事：给定这份气象输入，没有一次越界放行。'
          '它不说明运行风险为零，因为输入本身有插值误差。」'
          '最后一句主动交底会让评委觉得可信，而不是在挑刺时才补。')

# ============================================================ P15 成效二：代价与容量
sl = blank(prs)
head(sl, '代价 0.1%，容量 32 rps', '05 · 成效',
     '一台 2 核 3.7 GB 的云主机，同时回答「贵不贵」和「撑不撑得住」')

quads = [('0.1%', '处置代价', '改航 2848 架次 + 延误 8 班 320 min，占计划总时长', GREEN),
         ('32 rps', '吞吐见顶（8 并发）', 'p50 0.188 s / p95 0.463 s，16 并发零错误', BLUE),
         ('109—486 ms', '四级下钻（热缓存）', '全国 → 大区 → 省 → 市，端到端', PURPLE),
         ('300 / 0', '60 秒浸泡（5 rps）', '300 请求零错误；Java +9 MB、Python −2 MB', CYAN)]
qw = (13.333 - 2 * M - 0.30) / 2
for i, (v, t, d, col) in enumerate(quads):
    x = M + (i % 2) * (qw + 0.30)
    yy = 1.26 + (i // 2) * 1.92
    rect(sl, x, yy, qw, 1.72, WHITE, BORDER, radius=0.05)
    bar(sl, x, yy, qw, 0.05, col)
    txt(sl, x + 0.26, yy + 0.18, qw - 0.4, 0.62, v, size=30, bold=True, color=col, spacing=0.95)
    txt(sl, x + 0.26, yy + 0.86, qw - 0.4, 0.26, t, size=11.5, bold=True, color=NAVY)
    txt(sl, x + 0.26, yy + 1.18, qw - 0.4, 0.44, d, size=10.5, color=GRAY, spacing=1.18)

rect(sl, M, 5.10, 13.333 - 2 * M, 1.54, CARD, BORDER, radius=0.04)
txt(sl, M + 0.26, 5.22, 4.0, 0.28, '测试口径（不写清楚，数字不可引用）', size=11.5, bold=True, color=NAVY)
cols = [('环境', '2 核 vCPU · 3.7 GB · Ubuntu 22.04'),
        ('压测位置', '服务器内部执行，绕开公网带宽'),
        ('载荷', 'gzip 后 113 KB（未压缩 592 KB）'),
        ('累计用例', '前端 530 · Java 62 · 自检 22')]
for i, (t, v) in enumerate(cols):
    x = M + 0.26 + (i % 2) * 6.3
    yy = 5.56 + (i // 2) * 0.50
    txt(sl, x, yy, 1.2, 0.26, t, size=10.5, color=MUTED)
    txt(sl, x + 1.20, yy, 4.6, 0.26, v, size=10.5, color=NAVY)
notes(sl, '这四个数分别回答四个问题：贵不贵、撑不撑得住、快不快、会不会漏内存。'
          '如果评委只给 20 秒，只说 0.1% 和 32 rps 两个。'
          '主动说明「压测在服务器内部跑，不然测的是带宽」——这句能显出方法意识。')

# ============================================================ P16 竞争对比
sl = blank(prs)
head(sl, '和现成平台比，差在「谁来做最后一步」', '06 · 竞争',
     '不比谁预报得准，比谁能把预报收成一条可执行、可追溯的动作')
rows = [['维度', '通用气象服务平台', '无人机管控 / 飞行服务平台', '天窗智巡'],
        ['输出形态', '要素值、预警提示', '航迹监视、空域冲突告警', '班次结论：直飞 / 绕飞 / 暂不放行'],
        ['判据来源', '不提供判据', '以机场或空域规则为主', '外借民航阈值，逐条标出处'],
        ['空间粒度', '城市或网格', '航迹点，秒级', '航路逐 5 km，取最差段'],
        ['概率使用', '不涉及', '少量，多为阈值告警', '校准后入判据，且只能收紧'],
        ['处置动作', '无', '偏告警与调度指令', '改时隙 / 改航 / 停飞，含代价核算'],
        ['可追溯性', '看要素', '看轨迹', '看判据行：输入、阈值、版本']]
table(sl, M, 1.26, 13.333 - 2 * M, rows, [1.5, 2.9, 3.1, 3.9], font=11.5, head_font=10,
      row_h=0.56, head_h=0.48, first_bold=True,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT])

comps = [('竞争点一', '判据外借 + 单一源', '结论的合法性来自公开标准，不来自系统自证'),
         ('竞争点二', '几何是算出来的', '回波内核与净空求交，绕多远有数，不靠经验'),
         ('竞争点三', '代价可核算', '三类处置带代价，0.1% 是算出来的不是估的')]
for i, (k, t, d) in enumerate(comps):
    x = M + i * 4.13
    rect(sl, x, 5.28, 3.95, 1.24, WHITE, BORDER, radius=0.05)
    bar(sl, x, 5.28, 0.05, 1.24, PURPLE)
    txt(sl, x + 0.18, 5.38, 3.6, 0.24, k, size=10, bold=True, color=PURPLE)
    txt(sl, x + 0.18, 5.64, 3.6, 0.28, t, size=13.5, bold=True, color=NAVY)
    txt(sl, x + 0.18, 5.96, 3.6, 0.5, d, size=10.5, color=GRAY, spacing=1.18)
notes(sl, '这页要克制，不要贬低同行。'
          '核心一句：「我们不比谁预报得准，我们比谁能把预报收成动作。」'
          '如果被追问「那你们和飞行服务平台是什么关系」：我们是它上游的判据层，可以嵌进去。'
          '——这个回答很重要，它把「竞品」变成「可集成」。')

# ============================================================ P17 局限与路线
sl = blank(prs)
head(sl, '三条没解决的，和三条接下来要做的', '07 · 总结',
     '局限不是客套：每一条都写清了它影响哪个数')

lx2 = M
lw2 = 6.30
txt(sl, lx2, 1.24, lw2, 0.3, '已经知道、但还没解决的', size=14, bold=True, color=RED)
lims = [('观测密度', '319 点平均每点 3 万 km²，中段靠插值；11 条超长走廊降级为人工复核'),
        ('极端档样本', '能见度 < 1000 m 仅 202 条（0.77%），该档 TS 0.2568，略低于持续性预报'),
        ('标签同源', '全国模型输入与标签同取模式能见度，AUC 衡量的是模式场可预测性')]
ly = 1.66
for t, d in lims:
    rect(sl, lx2, ly, lw2, 1.22, RGBColor(0xFD, 0xF6, 0xF5), RGBColor(0xE8, 0xC4, 0xBE), radius=0.04)
    txt(sl, lx2 + 0.20, ly + 0.12, lw2 - 0.36, 0.28, t, size=12.5, bold=True, color=RED)
    txt(sl, lx2 + 0.20, ly + 0.44, lw2 - 0.36, 0.70, d, size=10.5,
        color=RGBColor(0x6A, 0x3A, 0x32), spacing=1.25)
    ly += 1.34

rx3 = M + lw2 + 0.40
rw3 = W - M - rx3
txt(sl, rx3, 1.24, rw3, 0.3, '接下来的四步', size=14, bold=True, color=GREEN)
plans = [('① 观测密化', '接入地方自动站与低空监视，把 100—300 km 空缺压到 30 km 以内'),
         ('② 标签替换', '以 METAR/ASOS 实测重建全国标签，让 AUC 变成命中率'),
         ('③ 空地协同', '接实时航迹，决策粒度从班次细到航段'),
         ('④ 场景迁移', '判据 / 几何 / 代价三层复用，先迁端侧再迁中心')]
py = 1.66
for t, d in plans:
    rect(sl, rx3, py, rw3, 0.94, RGBColor(0xEC, 0xF7, 0xF1), RGBColor(0xB8, 0xD8, 0xC4), radius=0.04)
    txt(sl, rx3 + 0.20, py + 0.10, rw3 - 0.36, 0.28, t, size=12.5, bold=True, color=GREEN)
    txt(sl, rx3 + 0.20, py + 0.42, rw3 - 0.36, 0.46, d, size=10.5,
        color=RGBColor(0x1E, 0x4A, 0x32), spacing=1.2)
    py += 1.05

rect(sl, M, 6.10, 13.333 - 2 * M, 0.62, CARD2, None, radius=0.04)
txt(sl, M + 0.26, 6.22, 12.4, 0.36,
    '局限写在系统里，不写在 PPT 里：站距超限自动降级、缺片标注缺口、同源问题写进模型卡 —— 界面上都能查到。',
    size=12, color=NAVY)
notes(sl, '这一页决定评委信不信你前面说的。'
          '讲法：不要念，挑一条最狠的讲 —— 「我们的 AUC 0.9488 不是命中率，因为输入和标签同源。'
          '这句话写在模型卡的橙字里，评委现在打开网站就能看到。」'
          '然后指最后那条：局限写在系统里，不是写在 PPT 里。这是最后的加分句。')

# ============================================================ P18 结尾
sl = blank(prs)
bar(sl, 0, 0, W, H, NAVY)
bar(sl, 0, 0, 0.16, H, CYAN)
txt(sl, 1.00, 1.30, 8.6, 0.9, '天窗智巡', size=56, bold=True, color=WHITE, spacing=0.95)
txt(sl, 1.00, 2.24, 8.8, 0.4, '低空交通协同运行管理系统', size=23, color=RGBColor(0x7F, 0xC8, 0xE8))
bar(sl, 1.00, 2.86, 3.2, 0.02, RGBColor(0x3A, 0x55, 0x8E))
txt(sl, 1.00, 3.04, 7.8, 1.0,
    '把一帧气象数据，换算成一条**可复核的放行结论**。\n每一条结论，都能追回到报文、阈值与版本。',
    size=16.5, color=RGBColor(0xC8, 0xD4, 0xEA), spacing=1.45)
txt(sl, 1.00, 4.44, 8.0, 0.34, '在线系统　https://tianchuang.shuanzi.site', size=15,
    color=RGBColor(0x9F, 0xC8, 0xE8))
txt(sl, 1.00, 5.66, 8.0, 0.34, '知之队　·　AIC-2026-41989115　·　2026.11', size=13.5,
    color=RGBColor(0x8F, 0xAB, 0xD8))
txt(sl, 1.00, 6.06, 8.0, 0.34, '恳请各位评委老师批评指正', size=17.5, bold=True,
    color=WHITE)
qrp = r'C:\Users\12921\Desktop\ALC\output\决赛海报\v3\assets\qr.png'
if os.path.exists(qrp):
    rect(sl, 9.70, 3.10, 2.66, 2.66, WHITE, None, radius=0.04)
    sl.shapes.add_picture(qrp, Inches(9.82), Inches(3.22), width=Inches(2.42))
    txt(sl, 9.70, 5.86, 2.66, 0.28, '扫码进入实时系统', size=10.8, color=RGBColor(0x8F, 0xAB, 0xD8),
        align=PP_ALIGN.CENTER)
notes(sl, '收尾不要复述前面的内容。一句：「系统现在就在线，评委老师可以扫码自己点。」'
          '然后停住，等提问。')

if __name__ == '__main__':
    out = os.path.join(HERE, '天窗智巡-答辩PPT-总决赛.pptx')
    prs.save(out)
    print('saved', out, len(prs.slides._sldIdLst), 'slides')
