# -*- coding: utf-8 -*-
"""离线回放快照抓取：把一帧（virtual=1, minute=120）的全部全国层载荷落到磁盘。

为什么需要
----------
真实回波在 2026-11-25 16:50Z 只有 CONVECTIVE 4 / STRONG 0，全网无走廊穿过 ≥45 dBZ，
即"今天录不到绕飞"。而绕飞是本项目最该被看见的能力，于是把**虚拟气象演示包**的那一帧
（同帧 2 架绕飞）固化成只读快照，由本地回放服务原样吐出。

口径纪律
--------
快照里 `weatherMode.virtual = true`、`radar.source = 'VIRTUAL（演示包：合成回波，非实况）'`
**原样保留**，一个字都不改。回放服务不修改任何字段，只是把"实时计算"换成"读同一个文件"。
"""
from __future__ import annotations

import hashlib
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

SRC = 'http://127.0.0.1:8600'
OUT = Path(__file__).resolve().parents[2] / 'output' / '答辩PPT' / 'replay' / 'snapshot'
MINUTE = 120


def key_of(path: str, query: dict) -> str:
    """规范化 key：参数排序、丢掉 virtual（回放不区分），保证命中稳定。"""
    clean = {k: v for k, v in sorted(query.items()) if k != 'virtual'}
    raw = path + '?' + urllib.parse.urlencode(clean)
    return hashlib.md5(raw.encode('utf-8')).hexdigest()[:16]


def grab(path: str, query: dict, note: str, index: dict) -> None:
    q = dict(query)
    q['virtual'] = 1
    url = SRC + path + '?' + urllib.parse.urlencode(q)
    t0 = time.time()
    with urllib.request.urlopen(url, timeout=300) as resp:
        body = resp.read()
    k = key_of(path, query)
    (OUT / f'{k}.json').write_bytes(body)
    index[k] = {'path': path, 'query': {kk: vv for kk, vv in query.items()}, 'note': note,
                'bytes': len(body), 'ms': round((time.time() - t0) * 1000)}
    print(f'  {k}  {len(body)/1024:7.1f} KB  {note}')


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    index: dict = {}
    print('抓取回放快照（virtual=1, minute=%d）' % MINUTE)

    grab('/traffic/v2/nation', {'level': 'nation', 'minute': MINUTE}, '全国态势主载荷', index)
    grab('/traffic/v2/nation/flights', {'level': 'nation', 'minute': MINUTE}, '全国班次（时间轴）', index)
    grab('/traffic/v2/nation/journal', {'minute': MINUTE, 'lookback': 40, 'level': 'nation'},
         '全国运行日志', index)
    grab('/traffic/v2/nation/zones', {'policy': 'APPROVAL_REQUIRED'}, '净空与限制区', index)

    # 大区层：绕飞所在的华东、西南
    for rid, name in (('east', '华东'), ('southwest', '西南')):
        grab('/traffic/v2/nation', {'level': 'region', 'id': rid, 'minute': MINUTE}, f'大区·{name} 主载荷', index)
        grab('/traffic/v2/nation/flights', {'level': 'region', 'id': rid, 'minute': MINUTE},
             f'大区·{name} 班次', index)

    # 绕飞班次的取证链与解读（录屏会点开这三班）
    for fid in ('NC-0211#0', 'NC-0038#0', 'NC-0169#0'):
        for ep, note in (('/traffic/v2/nation/evidence', '取证链'),
                         ('/traffic/v2/nation/explain', '一句解读')):
            try:
                grab(ep, {'flight': fid, 'minute': MINUTE}, f'{fid} {note}', index)
            except Exception as exc:  # noqa: BLE001
                print(f'  {fid} {note} 失败：{type(exc).__name__} {str(exc)[:60]}')

    (OUT / '_index.json').write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding='utf-8')
    total = sum(v['bytes'] for v in index.values())
    print(f'完成：{len(index)} 份，合计 {total/1024/1024:.2f} MB → {OUT}')


if __name__ == '__main__':
    main()
