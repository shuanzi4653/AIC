# DESIGN.md — 天窗智巡 答辩 PPT（学术风 / 学术宝蓝 + 白底）

## 0. 需求对齐

| 维度 | 结论 |
|---|---|
| 主题 | 天窗智巡·低空交通协同运行管理系统 —— 国赛半决赛答辩 |
| 目标 | 按赛事评分口径拿分：创新性 25 / 需求分析 15 / AI 技术应用 20 / 项目实施 15 / 应用成效 15 / 总结与展望 10 |
| 受众 | 算法赛评委（懂技术、看证据、会追问边界） |
| 场景 | 现场答辩 + 材料留档，5 分钟左右讲完主体，其余留给追问 |
| 调性 | 平实、证据驱动、克制；不用卖点式标题 |
| 页数 | 25 页（封面 1 + 目录 1 + 5 章扉页 + 15 内容 + 封底 1） |
| 硬约束 | 全篇不得出现学校名称与指导教师信息；数值全部来自线上实测或既有实验记录 |

## 1. 全局视觉约定

### ① 画布与安全区
- 画布 1280×720
- 安全区：左右 60px，上 60px，下 60px（内容底边 660）
- 内容区 1160×600；正文区实际落位 top 96 / height 564（顶条 60 + 间隔 36）
- 页脚独立落在下 padding 带：top 678、height 20（底部 678–698，距底 22px）

### ② 配色（学术宝蓝）

| 槽位 | Hex | 用途 |
|---|---|---|
| 主色 | `#1E4FA8` | 顶条、章节号、表头、主强调 |
| 辅色 | `#3D7BD9` | 次级强调、图表第二序列、编号 |
| 浅蓝 | `#E8EFF8` | 信息横幅底、结论条底、图示填充 |
| 强调红 | `#D9534F` | 全篇 ≤3%：关键反差数字（2640→0、0.0） |
| 数据黄 | `#FFC107` | 全篇 ≤3%：单点提示 |
| 正文 | `#1A2230` / `#4A5568` / `#8B97A8` | 主 / 副 / 辅助 |
| 底色 | `#FFFFFF` | 主背景 ≥60% |
| 极浅底 | `#F7F9FC` | 局部卡底 |
| 线 | `#D6DCE5` / `#E5E7EB` | 描边、表格线、细线 |

纪律：蓝族合计 20–40%；红+黄 ≤5%；金色 0。

### ③ 字体
- 中文：`微软雅黑`（黑体族，Windows/Office 全量可用，避免思源黑体缺字回退）
- 西文数字：同行继承，不单独换字体；仅 KPI 巨数字可用同族 Bold 放大
- 字号阶梯：封面主标 62 / 章节大字 180 / 页主标 34 / 卡片小标 22 / 正文 19 / 表格 17 / 注释 14 / KPI 76

### ④ 视觉母题（全篇复用）
1. 顶部 60px 实色深蓝条：左页面主标（34px Bold 白），右章节标识（16px `#C9DAF3`，"01 · 问题与需求"）
2. 条下 36px 处起内容区；内容首块为浅蓝信息横幅（kicker 14px + 论断 21px），全篇同高同位置
3. 页脚 14px `#8B97A8`：左"天窗智巡 · 低空交通协同运行管理系统"，右"NN / 25"
4. 封面 / 目录 / 章节扉页 / 封底：无顶条、无页脚

### ⑤ 配图清单

| 文件 | 等级 | 来源 | 真实内容 | 用页 |
|---|---|---|---|---|
| `assets/home_nation.jpg` | L1 | 线上截图（材料图） | 全国态势首页：319 城点、492 航线、指标块、备案号 | P16 |
| `assets/model_metrics.jpg` | L2 | 线上截图 | 首页模型卡区：AUC 0.9488 / Brier 0.1201 / 覆盖 319 城 | P10 |
| `assets/deduce.jpg` | L1 | 线上截图 | 八步机理推演：判据 → 几何 → 时间窗 | P17 |
| `assets/counterfactual.jpg` | L1 | 线上截图 | 反事实对照：有模型 / 无模型两栏与改判明细 | P17 |
| `assets/city_drill.jpg` | L2 | 线上截图 | 下钻到沈阳市后的地图与头部作用域 | P16 |
| `assets/profile.jpg` | L2 | 线上截图 | 走廊剖面：逐 5 km 采样与站距权重 | P13 |
| `assets/caliber.jpg` | L2 | 线上截图 | 口径页分级切片（市层表头为"沈阳市"） | P6 |
| `assets/ledger.jpg` | L2 | 线上截图 | 调度台账：申请 / 计划 / 实际与处置档 | P21 |
| `assets/weather.jpg` | L3 | 线上截图 | 气象监测页：公开源分列 | P15 |
| `assets/mechanism.jpg` | L3 | 线上截图 | 算法机理页 | P8 |

图示（内联 SVG，均为结构化示意，不冒充具象主视觉）：走廊盲带示意（P4）、四级尺度链（P6）、五段链路（P8）、四层创新分级（P9）、剖面插值（P13）、三层架构（P15）。

## 2. 页面字段表

> role / rhythm / visual_role / anti_pattern 逐页给出；description 写明本页实际讲到的名词与数值。

### P1 封面
- type cover / role hero / rhythm peak / layout 非对称左文右图 / visual SVG 节点网络（右 34%，opacity 低）/ visual_role atmosphere / density 字数约 60 / 图示 1 / 留白 45%
- description：赛事名（2026 第八届全球校园人工智能算法精英大赛·算法主题赛（智慧气象））；主标题"天窗智巡"；副标"低空交通协同运行管理系统"；一行说明"低空航路气象风险裁决与班次处置"；信息层"知之队 · AIC-2026-41989115 · 2026.11"。不放任何数字指标。
- anti_pattern：禁止在封面放 AUC / 城市数等数据看板；禁止大色块铺满；禁止装饰性 icon。

### P2 目录
- type catalog / role supporting / rhythm transition / layout 左标识右清单 / visual 无 / visual_role — / density 字数约 90 / 留白 40%
- description：五个章节 + 页码（01→03、02→07、03→14、04→18、05→22）。
- anti_pattern：禁止"N 个章节 / 全篇 N 页"统计块；禁止复述阅读顺序；禁止主线预告行。

### P3 章节 01
- type section / role transition / rhythm transition / layout 左巨大编号右章节名 / visual 无 / visual_role — / density 字数约 20 / 留白 60%
- description：01 / 问题与需求 / 一句"低空走廊的观测盲带，以及三类现有手段各自缺的那一环"。
- anti_pattern：禁止大段导语；禁止"本章看点"列表；禁止结论条。

### P4 走廊穿越观测盲带
- type content / role hero / rhythm peak / layout 上图下文两栏（左图 660 右要点 460）+ 底部结论条 / visual SVG 走廊盲带示意 640×300 / visual_role anchor / density 字数约 210 / 图示 1 / 留白 18%
- description：横幅"问题的空间形态"+ 论断"走廊中段 100–300 km 无观测，天气只能被推断"。图示标出两端机场站（覆盖半径约 10 km）、中段盲带、逐 5 km 采样点。右栏三条：空间断层（站点稀疏、中段无观测）、时间断层（0–6 h 无外推依据）、责任断层（要素值到放行结论之间无可复现判据）。
- anti_pattern：禁止三条等宽卡片横排；禁止把"盲带"画成具象地图照片。

### P5 三类现有手段各缺一环
- type content / role supporting / rhythm valley / layout 表格 + 结论条 / visual Table 4 列 5 行 / visual_role evidence / density 字数约 240 / 留白 15%
- description：机场终端预报（站点 10 km 内、起降端能否落地、不描述中段）；行政区网格预报（9 km 网格、区域要素值、不落到航线与班次）；通用签派规则（阈值判据、无走廊几何与概率）；本系统行加粗。结论条：短板不在"有没有预报"，在"预报落不到这一班"。
- anti_pattern：禁止给表格加整行底色；禁止把结论写成中性陈述"手段对比分析"。

### P6 需求：四级尺度 + 五项可考核指标
- type content / role supporting / rhythm valley / layout 左图示右表格 / visual SVG 四级链条 420×300 + Table 3 列 6 行 / visual_role evidence / density 字数约 230 / 留白 16%
- description：四级（全国 30 省 / 大区 6 / 省 30 / 市 319）同判据切片；五项指标与实际值：四级下钻 486/157/119/109 ms、城市覆盖 319、决策可追溯 100%、结果可复现（快照+指纹+通道）、处置代价 0.1%。
- anti_pattern：禁止把五项指标画成等宽色块；禁止只列目标值不给实测值。

### P7 章节 02
- type section / layout 同 P3 / description：02 / 方法与技术路线。

### P8 技术路线五段链
- type content / role supporting / rhythm valley / layout 五段横向链 + 输出条 / visual SVG 箭头与阶段卡（用 Box 拼，不用 SVG，见实现）/ visual_role evidence / density 字数约 260 / 留白 14%
- description：① 观测同化（METAR/ISD + open-meteo 逐市）② 概率推断（ml-v3 逐城 + ml-v2 三站）③ 阈值判据（能见度 3000 m / 阵风 10 m/s / 回波 45 dBZ）④ 绕飞几何（外场内缩 9 km）⑤ 班次处置（改时隙→改航→停飞）。输出条写明每段产出的字段。
- anti_pattern：禁止五个等宽卡片做成"三大创新"式罗列；禁止箭头喧宾夺主。

### P9 创新定位：模型层不是创新点
- type content / role hero / rhythm peak / layout 四层分级（模型 / 特征 / 系统 / 应用）+ 左右权重 / visual SVG 四层条带 / visual_role anchor / density 字数约 250 / 留白 20%
- description：明确标注每层"沿用 / 本作"：模型层沿用成熟方法（逻辑回归 28 维、GBDT 100 棵 26 维）；特征层为本文构造（露点差、3–6 h 演变、缺测位）；系统层贡献是把判据—几何—时间窗贯通且每步可回溯；应用层贡献是同一套判据回答"全国哪里不可飞"与"这一班为何如此判定"。
- anti_pattern：禁止"三大创新"式对称罗列；禁止把沿用说成本作；禁止只贴标签不给理由。

### P10 ml-v3 全国模型
- type content / role hero / rhythm peak / layout 上 KPI 四联 + 下左特征右表 / visual assets/model_metrics.jpg 380×223（L2）+ Table 2 列 4 行 / visual_role anchor / density 字数约 230 / 图片 1 / 留白 14%
- description：319 城 / 227,447 条逐时样本 / 测试集 AUC 0.9488 / Brier 0.1201；训练 181,957、测试 45,490（按时间 8:2）；TS 0.2559、召回 0.9586、精确 0.2588、基率 6.58%；28 维特征分四组（当前要素、3–6 h 趋势、时间编码、站点属性与缺测位），24 项有效权重。结论：参数少、可逐项归因，这是"可被追问"的前提。
- anti_pattern：禁止把四个数做成四张同尺寸彩卡；禁止不写基率就报召回。

### P11 校准：阈值可被追问
- type content / role hero / rhythm peak / layout 左 Chart 右三条 / visual Chart 可靠性曲线 640×420 / visual_role anchor / density 字数约 180 / 图表 1 / 留白 16%
- description：横轴原始输出、纵轴实测频率；理想对角线 vs 保序校准曲线。原始 0.30 → 实测 3.1%，0.60 → 14.7%，0.80 → 29.6%。校正是单调映射：保留排序、修正幅度。停飞阈值 0.25 / 谨慎 0.15 作用在校准后概率上，与后端常量同源。
- anti_pattern：禁止用饼图；禁止只画曲线不给对角线参照；禁止把"校准"讲成"提高了准确率"。

### P12 可复现：三重锚定
- type content / role supporting / rhythm valley / layout 左三步链右校验表 / visual SVG 三锚点 + Table 2 列 4 行 / visual_role evidence / density 字数约 200 / 留白 18%
- description：快照编号 + 算法指纹 + 气象通道三者一致 → 重跑得到逐字节相同的运行计划；推理走纯 Python 前向（不依赖 sklearn/numpy 运行时），两侧同一模型文件给出同一档位；导出含口径字段，日志可回放。
- anti_pattern：禁止宣称"偏差 0.0"这类未实测数字；禁止把复现讲成"我们测了很多次"。

### P13 走廊空间推断
- type content / role hero / rhythm peak / layout 左剖面图右四步 / visual SVG 剖面 660×360 / visual_role anchor / density 字数约 210 / 图示 1 / 留白 16%
- description：三站 METAR 按 1/d² 归一化权重插值；沿走廊逐 5 km 采样取最差段；DEM 百米 8% 修正；不确定度合成后 11 条 >250 km 走廊降级为建议人工复核。
- anti_pattern：禁止把剖面画成平滑曲线而不标采样点；禁止省掉"降级"这句。

### P14 章节 03
- type section / layout 同 P3 / description：03 / 系统实现与部署。

### P15 三层架构与单机部署
- type content / role supporting / rhythm valley / layout 左架构图右部署实况 / visual SVG 三层架构 640×380 / visual_role evidence / density 字数约 210 / 留白 16%
- description：采集层（METAR/ISD 实测、open-meteo 逐市、雷达瓦片按陆地掩膜裁剪）、计算层（Python 判据与概率 + Java 会话与台账）、呈现层（态势 / 走廊 / 推演 / 台账 / 口径）。部署：2 核 3.7 GB 单机，systemd 双单元，发版自检 22 项，公网已备案。
- anti_pattern：禁止把架构图画成三个大圆；禁止只写"微服务架构"这类空话。

### P16 全国态势与四级下钻
- type content / role hero / rhythm peak / layout 左大图右时延 Chart / visual assets/home_nation.jpg 700×410（L1）+ Chart 四级时延 360×300 / visual_role anchor / density 字数约 170 / 图片 1 + 图表 1 / 留白 12%
- description：一屏之内全国 30 省 319 市 492 条航线；点市下钻到沈阳市；热路径 486 / 157 / 119 / 109 ms，全部 <0.5 s。
- anti_pattern：禁止截图加多余蒙层；禁止把四级时延画成四个并列大数字。

### P17 八步推演与反事实
- type content / role hero / rhythm peak / layout 左图右图 + 结论条 / visual assets/deduce.jpg + assets/counterfactual.jpg 各 560×328 / visual_role anchor / density 字数约 150 / 图片 2 / 留白 12%
- description：同一帧、同一规则，只摘掉最后一层模型：本帧在飞 124 架，有模型停 35、放 89；无模型停 0、放 124，差异 35 架全部来自模型。
- anti_pattern：禁止两张图不等高；禁止把差异说成"准确率提升"。

### P18 章节 04
- type section / layout 同 P3 / description：04 / 验证与成效。

### P19 三组对照
- type content / role supporting / rhythm valley / layout 上表格 + 下一条 / visual Table 4 列 4 行 / visual_role evidence / density 字数约 200 / 留白 18%
- description：A 基线（关闭判据，全放行）B 规则判据 C 规则+模型；控制变量（同一帧、同一网络、同一目标函数）；观测指标（不可飞暴露架次、改判构成、处置代价）。
- anti_pattern：禁止把三组画成并列卡片；禁止只报最好的一组。

### P20 结果一 2640 → 0
- type content / role hero / rhythm peak / layout KPI 三数字 + Chart 堆叠柱 + 代价条 / visual Chart 3048 构成 520×260 / visual_role anchor / density 字数约 180 / 图表 1 / 留白 15%
- description：2025-01-05 沈阳大雾反事实重放，7,760 班次：不可飞暴露 2,640 → 0；改判 3,048 = 观测触发 2,640 + 概率触发 408（86.6% / 13.4%）；代价改航 2,848 架次、延误 8 班、合计 320 分钟，占计划总时长 0.1%。
- anti_pattern：禁止把 2640→0 画成两根等宽柱；禁止省略代价只报暴露下降。

### P21 结果二 全国层
- type content / role supporting / rhythm valley / layout 左对照表右三条 / visual Table 3 列 3 行 + assets/ledger.jpg 340×199（L2）/ visual_role evidence / density 字数约 200 / 图片 1 / 留白 18%
- description：全国层每帧 24%–28% 在飞班次由模型单独拦下（本帧 35/124）；净空 113/492 条走廊穿越限制区，覆盖 35,283 km²；319 城全覆盖、56 个机场；明确说明与三站 2640→0 不同量级、不可混读。
- anti_pattern：禁止把 35 与 2640 放在同一根坐标轴；禁止不提"不可混读"。

### P22 章节 05
- type section / layout 同 P3 / description：05 / 边界与展望。

### P23 三处已知边界
- type content / role supporting / rhythm valley / layout 三行（现象 / 影响 / 处置）/ visual 无（细线分行）/ visual_role evidence / density 字数约 230 / 留白 16%
- description：① 插值 σ 触顶 0.15（1,685 个采样点）→ 11 条 >250 km 走廊降级人工复核；② <1000 m 正样本仅 202 条（0.77%），TS 0.2568 低于持续性 0.2683 → 阈值保守、只加严不放宽；③ ml-v3 输入与标签同源（open-meteo 模式能见度）→ 指标衡量"模式能见度的演变可不可预测"，不等于实测命中率。
- anti_pattern：禁止把局限写成"仍有提升空间"这类空话；禁止用浅色底块掩盖。

### P24 四条演进线
- type content / role supporting / rhythm valley / layout 四行编号清单 + 细线 / visual 无 / visual_role — / density 字数约 200 / 留白 20%
- description：01 观测密化（接入地方自动站与低空监视）02 标签换实测（用 METAR/ASOS 重训，去同源）03 空地协同（把时刻窗接到实时航迹）04 场景迁移（机场净空、应急救援、无人机物流）。
- anti_pattern：禁止画成四象限矩阵；禁止"未来可期"式收尾。

### P25 封底
- type ending / role hero / rhythm peak / layout 居中 / visual 无 / visual_role — / density 字数约 30 / 留白 55%
- description：天窗智巡 / 系统在线 tianchuang.shuanzi.site / 知之队 · AIC-2026-41989115。
- anti_pattern：禁止"谢谢观看"式大字；禁止加页脚。

## 3. 节奏预算
- Hero：P1、P4、P9、P10、P11、P13、P16、P17、P20、P25 = 10/25 = 40%。学术场景允许克制，但评分靠证据页，故峰值集中在 P9–P20。
- 无连续 3 页 supporting+valley：P5–P6 两页 valley 后接 P7 过渡，P19 valley 前有 P18 过渡、后有 P20 peak。
- 非对称版式：P1、P4、P6、P10、P11、P12、P13、P15、P16、P17、P21、P23 均为非等分 → 12/15 ≈ 80%。
