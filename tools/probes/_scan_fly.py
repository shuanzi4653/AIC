# -*- coding: utf-8 -*-
"""扫当前实时数据下，哪些推演分钟有绕飞架次。"""
import asyncio
import importlib.util
import json
import shutil
import subprocess
import time
import urllib.request
from pathlib import Path

import websockets

EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
PORT = 9381
ROOT = Path(__file__).resolve().parent.parent.parent
PROFILE = ROOT / '.run' / 'shots' / 'edge-scan'

spec = importlib.util.spec_from_file_location('rd', Path(__file__).with_name('_record_demo.py'))
rd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rd)

READ = """(() => Array.from(document.querySelectorAll('.nrn-metrics .m'))
  .map(e => (e.innerText || '').replace(/[\\r\\n]+/g, '/')).join(' | '))()"""


async def main():
    if PROFILE.exists():
        shutil.rmtree(PROFILE, ignore_errors=True)
    proc = subprocess.Popen([
        EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars',
        '--remote-debugging-port=%d' % PORT, '--user-data-dir=%s' % PROFILE,
        '--window-size=1920,1080', '--no-first-run', '--no-default-browser-check', 'about:blank',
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
        async with websockets.connect(tab['webSocketDebuggerUrl'], max_size=64 << 20) as ws:
            p = rd.Page(ws)
            asyncio.ensure_future(p.pump())
            await p.call('Emulation.setDeviceMetricsOverride',
                         {'width': 1920, 'height': 1080, 'deviceScaleFactor': 1, 'mobile': False})
            await p.call('Page.navigate', {'url': rd.BASE})
            for _ in range(60):
                ok = await p.js("(() => { const b=document.body.innerText||'';"
                                "return b.includes('态势') && !document.querySelector('.login-mask');})()")
                if ok:
                    break
                await asyncio.sleep(1.0)
            await asyncio.sleep(3)
            await p.click('跳过并不再提示')
            await asyncio.sleep(1)
            await p.click('暂停')
            await asyncio.sleep(1.2)
            for m in range(0, 181, 15):
                await p.js('(%s)(%d)' % (rd.SET_MIN_JS, m))
                await asyncio.sleep(1.6)
                print('%3d  %s' % (m, await p.js(READ)))
    finally:
        proc.terminate()


asyncio.run(main())
