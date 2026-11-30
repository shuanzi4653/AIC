# -*- coding: utf-8 -*-
"""离线回放服务（只读，8602）。

设计
----
- `/traffic/v2/nation*` 六个端点：**只读磁盘快照**，一字节不改。
- 其余一切路径：原样代理到真实计算层（8600），保证登录、气象图层、设置页照常。
- 快照未命中时回落代理，并在 stderr 打一行 `MISS`（录屏时看一眼就知道有没有跑出快照范围）。

为什么不是在 nation.py 里加开关
------------------------------
产品代码跑在云端，回放是一次性的答辩录制需求。改产品代码要重新构建、重新测试、再回滚，
而回放服务只在本地存在，跑完即弃，风险面为零。

口径
----
快照内容本身已带 `weatherMode.virtual = true` 与 `radar.source='VIRTUAL（演示包…）'`，
本服务**不做任何改写**：界面上照样显示"虚拟气象（演示包）"，标示"回波为合成对流系统"。
"""
from __future__ import annotations

import hashlib
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import Response

HERE = Path(__file__).resolve().parent
SNAP = HERE / 'snapshot'
UPSTREAM = 'http://127.0.0.1:8600'
NATION_PATHS = {
    '/traffic/v2/nation',
    '/traffic/v2/nation/flights',
    '/traffic/v2/nation/journal',
    '/traffic/v2/nation/evidence',
    '/traffic/v2/nation/explain',
    '/traffic/v2/nation/zones',
}

app = FastAPI(title='tianchuang-replay')
MISS: list[str] = []

# 快照只冻了一帧。界面上换页会重新挂载控件（时间轴回到默认 60、虚拟开关回落到关闭），
# 若照请求里的 minute 去查，就会 MISS 并回落真实计算层 —— 同一段视频里前 2 架绕飞、
# 后 0 架绕飞。所以回放层**只认这一帧**：minute 一律换成快照的分钟。
SNAP_MINUTE = 120


def _key(path: str, query: dict) -> str:
    """归一化：丢掉 virtual 与空值参数。

    前端请求常带 `id=`（空）、`case=`（空）这类占位参数，快照抓取时没带。
    不归一化就会出现"数据明明抓了，页面上却 MISS 回落真实计算层"——
    表现是同一段视频里一页 2 架绕飞、下一页 0 架。
    """
    clean = {k: v for k, v in sorted(query.items())
             if k != 'virtual' and str(v) not in ('', 'None', 'null')}
    if 'minute' in clean:
        clean['minute'] = str(SNAP_MINUTE)
    raw = path + '?' + urllib.parse.urlencode(clean)
    return hashlib.md5(raw.encode('utf-8')).hexdigest()[:16]


def _proxy(request: Request, path: str) -> Response:
    url = UPSTREAM + path + ('?' + request.url.query if request.url.query else '')
    req = urllib.request.Request(url, method=request.method)
    if request.headers.get('if-none-match'):
        req.add_header('If-None-Match', request.headers['if-none-match'])
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            body = resp.read()
            status = resp.status
            ctype = resp.headers.get('Content-Type', 'application/octet-stream')
    except urllib.error.HTTPError as exc:
        body = exc.read()
        status = exc.code
        ctype = exc.headers.get('Content-Type', 'application/json')
    except Exception as exc:  # noqa: BLE001
        body = ('{"status":"UPSTREAM_DOWN","note":"%s"}' % str(exc)[:120]).encode('utf-8')
        status = 502
        ctype = 'application/json'
    return Response(content=body, status_code=status, media_type=ctype)


@app.api_route('/{full_path:path}', methods=['GET', 'POST', 'PUT', 'DELETE', 'PATCH'])
def relay(full_path: str, request: Request):
    path = '/' + full_path
    if path == '/_replay':
        files = sorted(p.name for p in SNAP.glob('*.json'))
        return {'snapshot': str(SNAP), 'files': len(files), 'miss': MISS,
                'upstream': UPSTREAM, 'minute': SNAP_MINUTE}
    if path in NATION_PATHS:
        query = dict(request.query_params)
        key = _key(path, query)
        f = SNAP / f'{key}.json'
        if f.exists():
            body = f.read_bytes()
            etag = '"' + hashlib.md5(body).hexdigest() + '"'
            headers = {'ETag': etag, 'Cache-Control': 'private, max-age=20',
                       'X-Replay': 'HIT'}
            if request.headers.get('if-none-match') == etag:
                return Response(status_code=304, headers=headers)
            return Response(content=body, media_type='application/json', headers=headers)
        tag = f'MISS {path}?{urllib.parse.urlencode(sorted(query.items()))}'
        if tag not in MISS:
            MISS.append(tag)
            print(tag, file=sys.stderr, flush=True)
    return _proxy(request, path)
