# -*- coding: utf-8 -*-
"""诊断：下钻到华北后，"辽宁"以什么形态存在？"""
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
PORT = 9371
ROOT = Path(__file__).resolve().parent.parent.parent
PROFILE = ROOT / '.run' / 'shots' / 'edge-diag'

import importlib.util
spec = importlib.util.spec_from_file_location('rd', Path(__file__).with_name('_record_demo.py'))
rd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rd)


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
            await rd.boot(p)
            print('东北:', await p.click_flex('东北', 700, 260))
            await asyncio.sleep(3.5)
            print('辽宁省:', await p.click_flex('辽宁省', 700, 260))
            await asyncio.sleep(3.5)
            print('沈阳市:', await p.click_flex('沈阳市', 700, 260))
            await asyncio.sleep(3.5)
            top = await p.js("document.body.innerText.slice(0,160).replace(/\\n/g,' | ')")
            print('顶栏:', top)
            print('走廊nav:', await p.click('走廊'))
            await asyncio.sleep(4)
            print('选走廊:', await p.click_short('→'))
            await asyncio.sleep(3)
            print('列表首项:', await p.js("(() => { const e=[...document.querySelectorAll('*')].filter(x=>x.children.length===0 && (x.innerText||'').includes('→')); return e.slice(0,3).map(x=>x.innerText.trim().slice(0,24)); })()"))
            shot = await p.call('Page.captureScreenshot', {'format': 'png'})
            (ROOT / '.run' / 'diag-huabei.png').write_bytes(__import__('base64').b64decode(shot['data']))
            print('saved diag-huabei.png')
    finally:
        proc.terminate()


asyncio.run(main())
