# -*- coding: utf-8 -*-
"""用 Edge 无头模式打开一个 SPA 链接，把渲染后的正文 dump 到文件。

用法：python tools/probes/_fetch_page.py <url> <out.txt> [等待秒数]
"""
import asyncio
import json
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import websockets

EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
PORT = 9351
ROOT = Path(__file__).resolve().parent.parent.parent
PROFILE = ROOT / '.run' / 'shots' / 'edge-fetch'


async def rpc(ws, i, method, params=None):
    await ws.send(json.dumps({'id': i, 'method': method, 'params': params or {}}))
    while True:
        msg = json.loads(await ws.recv())
        if msg.get('id') == i:
            if 'error' in msg:
                raise RuntimeError('%s -> %s' % (method, msg['error']))
            return msg.get('result', {})


async def js(ws, i, expr):
    r = await rpc(ws, i, 'Runtime.evaluate',
                  {'expression': expr, 'returnByValue': True, 'awaitPromise': True})
    if r.get('exceptionDetails'):
        return {'__error': str(r['exceptionDetails'].get('text'))}
    return r.get('result', {}).get('value')


async def main():
    url = sys.argv[1]
    out = Path(sys.argv[2])
    wait = float(sys.argv[3]) if len(sys.argv) > 3 else 6.0
    if PROFILE.exists():
        shutil.rmtree(PROFILE, ignore_errors=True)
    proc = subprocess.Popen([
        EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars',
        '--remote-debugging-port=%d' % PORT, '--user-data-dir=%s' % PROFILE,
        '--window-size=1600,1200', '--no-first-run', '--no-default-browser-check', 'about:blank',
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(40):
            try:
                json.load(urllib.request.urlopen('http://127.0.0.1:%d/json/version' % PORT, timeout=1))
                break
            except Exception:
                time.sleep(0.5)
        tabs = json.load(urllib.request.urlopen('http://127.0.0.1:%d/json/list' % PORT, timeout=2))
        tab = [t for t in tabs if t['type'] == 'page'][0]
        async with websockets.connect(tab['webSocketDebuggerUrl'], max_size=64 * 1024 * 1024) as ws:
            seq = [0]

            def nid():
                seq[0] += 1
                return seq[0]

            await rpc(ws, nid(), 'Page.enable')
            await rpc(ws, nid(), 'Runtime.enable')
            await rpc(ws, nid(), 'Page.navigate', {'url': url})
            await asyncio.sleep(wait)
            # 滚动到底，触发懒加载
            for _ in range(6):
                await js(ws, nid(), 'window.scrollBy(0, window.innerHeight*0.9)')
                await asyncio.sleep(0.8)
            txt = await js(ws, nid(), 'document.body.innerText') or ''
            meta = await js(ws, nid(), "(() => ({ifr: document.querySelectorAll('iframe').length,"
                                      " html: document.documentElement.outerHTML.length,"
                                      " title: document.title,"
                                      " ifrSrc: Array.from(document.querySelectorAll('iframe')).map(f=>f.src).slice(0,3)}))()")
            print('meta', meta)
            frames = await js(ws, nid(), "(() => Array.from(document.querySelectorAll('iframe'))"
                                        ".map(f => { try { return f.contentDocument.body.innerText.slice(0,200); }"
                                        " catch(e) { return 'CROSS-ORIGIN'; } }))()")
            if frames:
                txt += chr(10) + '--- frames ---' + chr(10) + chr(10).join(str(x) for x in frames)
            out.write_text(txt, encoding='utf-8')
            print('chars', len(txt), '->', out)
            html = await js(ws, nid(), 'document.documentElement.outerHTML')
            out.with_suffix('.html').write_text(html or '', encoding='utf-8')
    finally:
        proc.terminate()


if __name__ == '__main__':
    asyncio.run(main())
