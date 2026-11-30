# -*- coding: utf-8 -*-
import re,html,os
SRC='stage1/final_draft.md'
OUT='stage2/formatted-天窗智巡技术报告.html'
md=open(SRC,encoding='utf-8').read().split('\n')

def esc(t):
    return html.escape(t,quote=False).replace('**','\x00')
def inline(t):
    t=html.escape(t,quote=False)
    t=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',t)
    t=re.sub(r'`(.+?)`',r'<code>\1</code>',t)
    return t

out=[]; toc=[]; sec=0; i=0; in_list=None; pic_n=[0]
def close_list():
    global in_list
    if in_list: out.append('</%s>'%in_list); in_list=None

while i<len(md):
    ln=md[i].rstrip()
    if not ln.strip():
        close_list(); i+=1; continue
    if re.match(r'^---+$',ln.strip()):
        i+=1; continue
    m=re.match(r'^(#{1,4})\s+(.*)$',ln)
    if m:
        close_list()
        lvl=len(m.group(1)); txt=m.group(2).strip()
        if lvl==1:  # 文档标题 -> 封面已用，正文不再输出；并跳过其后到分隔线之间的封面块
            i+=1
            while i<len(md) and not re.match(r'^---+$',md[i].strip()):
                i+=1
            i+=1
            continue
        if lvl==2:
            sec+=1
            aid=f'section-{sec}'
            if sec==1:
                out.append('<section role="body" class="doc-body" data-page-restart="1">')
            else:
                out.append('</section><section role="body" class="doc-body">')
            out.append(f'<h2 id="{aid}">{inline(txt)}</h2>')
            toc.append((1,txt,aid))
        elif lvl==3:
            out.append(f'<h3>{inline(txt)}</h3>')
            toc.append((2,txt,aid if False else ''))
        else:
            out.append(f'<h4>{inline(txt)}</h4>')
        i+=1; continue
    # 表格
    if ln.lstrip().startswith('|') and i+1<len(md) and re.match(r'^\s*\|[\s\-:|]+\|\s*$',md[i+1]):
        close_list()
        head=[c.strip() for c in ln.strip().strip('|').split('|')]
        i+=2; rows=[]
        while i<len(md) and md[i].lstrip().startswith('|'):
            rows.append([c.strip() for c in md[i].strip().strip('|').split('|')]); i+=1
        out.append('<table class="tbl"><thead><tr>'+''.join(f'<th>{inline(c)}</th>' for c in head)+'</tr></thead><tbody>')
        for r in rows:
            out.append('<tr>'+''.join(f'<td>{inline(c)}</td>' for c in r)+'</tr>')
        out.append('</tbody></table>')
        continue
    # 图片
    m=re.match(r'^!\[(.*?)\]\((.*?)\)\s*$',ln)
    if m:
        close_list()
        alt,pic=m.group(1),m.group(2)
        base=os.path.basename(pic)
        rename={'01-首页-全国态势.png':'fig01-home.png','03-下钻-市沈阳.png':'fig03-city.png',
          '04-口径-分级切片市层.png':'fig04-caliber.png','05-气象监测.png':'fig05-weather.png',
          '06-走廊剖面.png':'fig06-profile.png','07-八步机理推演.png':'fig07-deduce.png',
          '08-反事实对照.png':'fig08-counterfactual.png','09-调度台账.png':'fig09-ledger.png',
          '11-首页-模型指标区.png':'fig11-model.png','fig1-arch.png':'fig-arch.png'}.get(base,base)
        pic_n[0]+=1
        out.append(f'<p class="caption">图 {pic_n[0]}\u3000{html.escape(alt)}</p>')
        i+=1; continue
    # 列表
    m=re.match(r'^(\s*)([-*]|\d+\.)\s+(.*)$',ln)
    if m:
        ordered=m.group(2)[0].isdigit()
        tag='ol' if ordered else 'ul'
        if in_list!=tag: close_list(); out.append(f'<{tag} class="lst">'); in_list=tag
        out.append(f'<li>{inline(m.group(3))}</li>'); i+=1; continue
    # 题注（表 x / 图 x 开头）
    if re.match(r'^(表|图)\s*\d+',ln.strip()):
        close_list(); out.append(f'<p class="caption">{inline(ln.strip())}</p>'); i+=1; continue
    if ln.startswith('>'):
        close_list(); out.append(f'<blockquote>{inline(ln.lstrip("> "))}</blockquote>'); i+=1; continue
    close_list()
    _t=ln.strip()
    if len(_t)>470:
        _buf=''
        for _seg in re.split(r'(?<=[。；])',_t):
            if not _seg.strip(): continue
            if len(_buf)+len(_seg)>470 and _buf:
                out.append(f'<p>{inline(_buf)}</p>'); _buf=_seg
            else:
                _buf+=_seg
        if _buf.strip(): out.append(f'<p>{inline(_buf)}</p>')
    else:
        out.append(f'<p>{inline(_t)}</p>')
    i+=1
close_list()

toc_html=[]
for idx,(lv,txt,aid) in enumerate(toc):
    if lv==1:
        sub=[]
        j=idx+1
        while j<len(toc) and toc[j][0]==2:
            sub.append(toc[j][1]); j+=1
        li=f'<li><a href="#{aid}">{html.escape(txt)}</a>'
        if sub:
            li+='<ol>'+''.join(f'<li>{html.escape(s)}</li>' for s in sub)+'</ol>'
        toc_html.append(li+'</li>')

CSS="""@page { @bottom-center { content: counter(page); } }
@page cover { @bottom-center { content: none; } }
section[role="cover"] { page: cover; }
:root {
  --color-ink: #000000;
  --color-text: #000000;
  --color-head: #12395c;
  --color-sub: #40566b;
  --color-line: #9fb3c4;
  --color-line-soft: #c8d6e2;
  --color-th: #eaf1f7;
  --color-quote: #f5f8fb;
  --color-code: #f2f5f8;
  --color-imgb: #d5dfe8;
  --color-kicker: #1f4e79;
  --color-meta: #333333;
  --fs-cover-title: 30pt;
  --fs-cover-sub: 15pt;
  --fs-kicker: 12pt;
  --fs-body: 12pt;
  --fs-h2: 19pt;
  --fs-h3: 14.5pt;
  --fs-h4: 12.5pt;
  --fs-small: 10.5pt;
  --fs-tbl: 9.5pt;
  --fs-toc: 11.5pt;
  --fs-toc2: 10.5pt;
  --fs-meta: 11pt;
  --fs-quote: 11pt;
  --fs-code: 10pt;
  --ff-body: "宋体", SimSun, serif;
  --ff-head: "黑体", SimHei, sans-serif;
  --ff-mono: "Consolas", monospace;
  --spacing-1: 0.28em;
  --spacing-2: 0.42em;
  --spacing-3: 0.6em;
  --spacing-4: 0.7em;
  --spacing-5: 1em;
  --spacing-6: 1.6em;
}
* { box-sizing: border-box; }
body { font-family: var(--ff-body); font-size: var(--fs-body); line-height: 1.65; color: var(--color-ink); margin: 0; }
.doc-cover { min-height: 88vh; padding: var(--spacing-6) var(--spacing-6); }
.cover-kicker { font-family: var(--ff-head); font-size: var(--fs-kicker); color: var(--color-kicker); margin: 0 0 var(--spacing-5) 0; text-indent: 0; }
.cover-title { font-family: var(--ff-head); font-size: var(--fs-cover-title); font-weight: 700; color: var(--color-head); line-height: 1.35; margin: 0 0 var(--spacing-2) 0; text-indent: 0; }
.cover-subtitle { font-family: var(--ff-head); font-size: var(--fs-cover-sub); color: var(--color-sub); margin: 0 0 var(--spacing-6) 0; text-indent: 0; }
.cover-rule { border: 0; border-top: 2px solid var(--color-head); width: 38%; margin: 0 0 var(--spacing-5) 0; }
.cover-meta p { font-size: var(--fs-meta); color: var(--color-meta); margin: 0 0 var(--spacing-3) 0; text-indent: 0; }
.toc-wrap { padding: var(--spacing-6) var(--spacing-6); }
.toc-title { font-family: var(--ff-head); font-size: var(--fs-h2); font-weight: 700; text-align: center; margin: 0 0 var(--spacing-5) 0; text-indent: 0; }
.toc-list, .toc-list ol { list-style: none; list-style-type: none; padding-left: 0; margin: 0; }
.toc-list li { margin: 0 0 var(--spacing-2) 0; font-size: var(--fs-toc); text-indent: 0; }
.toc-list ol { padding-left: var(--spacing-6); margin-top: var(--spacing-1); }
.toc-list ol li { font-size: var(--fs-toc2); color: var(--color-meta); }
.toc-list a { color: var(--color-ink); text-decoration: none; }
.doc-body { padding: var(--spacing-6) var(--spacing-6); }
h2 { font-family: var(--ff-head); font-size: var(--fs-h2); font-weight: 700; color: var(--color-head); margin: var(--spacing-6) 0 var(--spacing-4) 0; padding-bottom: var(--spacing-1); border-bottom: 1px solid var(--color-line-soft); text-indent: 0; }
h3 { font-family: var(--ff-head); font-size: var(--fs-h3); font-weight: 700; margin: var(--spacing-5) 0 var(--spacing-3) 0; text-indent: 0; }
h4 { font-family: var(--ff-head); font-size: var(--fs-h4); font-weight: 700; margin: var(--spacing-4) 0 var(--spacing-2) 0; text-indent: 0; }
p { font-family: var(--ff-body); font-size: var(--fs-body); line-height: 1.65; text-indent: 2em; margin: 0 0 var(--spacing-2) 0; text-align: justify; }
p.caption { font-family: var(--ff-head); font-size: var(--fs-small); text-indent: 0; margin: var(--spacing-5) 0 var(--spacing-1) 0; color: var(--color-head); }
ul.lst, ol.lst { margin: var(--spacing-1) 0 var(--spacing-3) 0; padding-left: var(--spacing-6); }
ul.lst li, ol.lst li { font-family: var(--ff-body); font-size: var(--fs-body); line-height: 1.6; margin: 0 0 var(--spacing-1) 0; text-align: justify; }
table.tbl { width: 100%; border-collapse: collapse; margin: var(--spacing-1) 0 var(--spacing-5) 0; font-size: var(--fs-tbl); }
table.tbl th, table.tbl td { border: 1px solid var(--color-line); padding: var(--spacing-1) var(--spacing-2); line-height: 1.45; vertical-align: top; text-align: left; }
table.tbl th { background: var(--color-th); font-family: var(--ff-head); font-weight: 700; }
figure { margin: var(--spacing-5) 0; text-align: center; page-break-inside: avoid; }
figure img { max-width: 92%; height: auto; border: 1px solid var(--color-imgb); }
figcaption { font-family: var(--ff-head); font-size: var(--fs-small); color: var(--color-sub); margin-top: var(--spacing-2); text-align: center; text-indent: 0; }
blockquote { margin: var(--spacing-3) 0; padding: var(--spacing-2) var(--spacing-4); border-left: 3px solid var(--color-line); background: var(--color-quote); font-size: var(--fs-quote); text-indent: 0; }
code { font-family: var(--ff-mono); font-size: var(--fs-code); background: var(--color-code); padding: 0 var(--spacing-1); }"""

cover_meta=['团队名称：知之队','参赛编号：AIC-2026-41989115','作品名称：天窗智巡·低空交通协同运行管理系统','在线系统：https://tianchuang.shuanzi.site','日期：2026 年 11 月']
doc=f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>天窗智巡·低空交通协同运行管理系统 技术报告</title>
<style>{CSS}</style>
</head>
<body>
<section role="cover" class="doc-cover">
  <p class="cover-kicker">2026 年第八届全球校园人工智能算法精英大赛 · 算法主题赛（智慧气象）</p>
  <p class="cover-title">天窗智巡·低空交通协同运行管理系统</p>
  <p class="cover-subtitle">技术报告（作品方案）</p>
  <hr class="cover-rule"/>
  <div class="cover-meta">{''.join(f'<p>{html.escape(x)}</p>' for x in cover_meta)}</div>
</section>
<section role="cover" class="toc-wrap">
<nav class="doc-toc" aria-label="文档目录">
  <p class="toc-title">目 录</p>
  <ol class="toc-list">{''.join(toc_html)}</ol>
</nav>
</section>
<section role="body" class="doc-body" data-page-restart="1">
{'\n'.join(out)}
</section>
</body>
</html>
"""
open(OUT,'w',encoding='utf-8').write(doc)
print('html bytes',len(doc),'| 章节',sec,'| 目录项',len(toc_html),'| 表格',doc.count('<table'),'| 图片',doc.count('<figure'))
