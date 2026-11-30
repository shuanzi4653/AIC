# -*- coding: utf-8 -*-
"""连线上站点、用 Edge CDP 拍答辩截图。

用法：
    python tools/probes/_shot_live.py probe        # 首屏文本
    python tools/probes/_shot_live.py shot         # 9 个页面各一张
    python tools/probes/_shot_live.py fly 60       # 拨到 T+60min，抓有绕飞的一帧

前置：本机 Edge；python -m pip install websockets
"""
import asyncio
import base64
import json
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import websockets

EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
BASE = 'https://tianchuang.shuanzi.site/'
PORT = 9341
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = ROOT / 'output' / '答辩PPT' / 'shots-live'
PROFILE = ROOT / '.run' / 'shots' / 'edge-live'

CLICK_JS = """(label) => {
  const exact = Array.from(document.querySelectorAll('button,a,div,span,li'))
    .filter(e => (e.innerText || '').trim() === label && e.children.length === 0);
  if (exact.length) { exact[0].click(); return true; }
  const loose = Array.from(document.querySelectorAll('button,a,div,span,li'))
    .filter(e => (e.innerText || '').trim().includes(label) && e.getBoundingClientRect().width < 300);
  if (loose.length) { loose[0].click(); return true; }
  return false;
}"""

NAV_JS = """(label) => {
  const b = Array.from(document.querySelectorAll('button.nav-group'))
    .find(e => (e.innerText || '').includes(label));
  if (b) { b.click(); return true; }
  return false;
}"""

SET_MIN_JS = """(m) => {
  const el = document.querySelector('input[aria-label="运行推演时间"]')
          || document.querySelector('input[type=range]');
  if (!el) return 'no-slider';
  const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
  set.call(el, String(m));
  el.dispatchEvent(new Event('input', { bubbles: true }));
  el.dispatchEvent(new Event('change', { bubbles: true }));
  return el.value;
}"""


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


async def call(ws, i, fn_src, *args):
    payload = ','.join(json.dumps(a, ensure_ascii=False) for a in args)
    return await js(ws, i, '(%s)(%s)' % (fn_src, payload))


async def click(ws, i, label):
    if await call(ws, i, NAV_JS, label):
        return True
    return await call(ws, i, CLICK_JS, label)


async def wait_ready(ws, i, timeout=45):
    t0 = time.time()
    while time.time() - t0 < timeout:
        ok = await js(ws, i, "(() => { const b=document.body.innerText||'';"
                             "return b.includes('态势') && !document.querySelector('.login-mask');})()")
        if ok:
            return True
        await asyncio.sleep(1.0)
    return False


async def shot(ws, i, name):
    r = await rpc(ws, i, 'Page.captureScreenshot', {'format': 'png'})
    p = OUT / (name + '.png')
    p.write_bytes(base64.b64decode(r['data']))
    print('  saved', p.name, p.stat().st_size // 1024, 'KB')


async def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'probe'
    minute = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    OUT.mkdir(parents=True, exist_ok=True)
    if PROFILE.exists():
        shutil.rmtree(PROFILE, ignore_errors=True)
    proc = subprocess.Popen([
        EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars',
        '--remote-debugging-port=%d' % PORT, '--user-data-dir=%s' % PROFILE,
        '--window-size=1600,1000', '--no-first-run', '--no-default-browser-check', 'about:blank',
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
            await rpc(ws, nid(), 'Emulation.setDeviceMetricsOverride',
                      {'width': 1600, 'height': 1000, 'deviceScaleFactor': 2, 'mobile': False})
            await rpc(ws, nid(), 'Page.navigate', {'url': BASE})
            print('ready:', await wait_ready(ws, nid()))
            await asyncio.sleep(2.5)
            await click(ws, nid(), '跳过并不再提示')
            await asyncio.sleep(0.8)

            if mode == 'probe':
                print(await js(ws, nid(), "document.body.innerText.slice(0,2600)"))
                await shot(ws, nid(), 'probe-home')
                return

            if mode == 'frames':
                v = await call(ws, nid(), SET_MIN_JS, minute)
                await asyncio.sleep(2.2)
                print('minute ->', v)
                for label, name, wait in (('推演', 't-推演', 3.0),
                                          ('气象监测', 't-气象监测', 3.0),
                                          ('日志', 't-日志', 2.6),
                                          ('设置', 't-信息面板', 2.6),
                                          ('运行总览', 't-运行总览', 2.6)):
                    ok = await click(ws, nid(), label)
                    await asyncio.sleep(wait)
                    print('  click', label, ok)
                    await shot(ws, nid(), name)
                return

            if mode == 'fly':
                v = await call(ws, nid(), SET_MIN_JS, minute)
                await asyncio.sleep(2.2)
                print('minute ->', v)
                await shot(ws, nid(), '10-态势-绕飞帧')
                for label, name in (('处置', '11-处置-绕飞帧'), ('推演', '12-推演-绕飞帧')):
                    ok = await click(ws, nid(), label)
                    await asyncio.sleep(3.0)
                    txt = await js(ws, nid(), "document.body.innerText") or ''
                    lines = [x for x in txt.split(chr(10)) if ('绕' in x or '改航' in x or '改线' in x)]
                    print('== %s ok=%s 命中 %d 行' % (label, ok, len(lines)))
                    for x in lines[:25]:
                        print('   ', x)
                    await shot(ws, nid(), name)
                    if label == '推演':
                        await click(ws, nid(), '全部展开')
                        await asyncio.sleep(1.6)
                        await click(ws, nid(), '绕飞几何')
                        await asyncio.sleep(1.6)
                        find_seg = """() => {
                          const e = Array.from(document.querySelectorAll('*'))
                            .find(x => x.children.length === 0
                                    && (x.innerText || '').trim().indexOf('\\u7ed5\\u98de\\u51e0\\u4f55') >= 0);
                          return e ? (e.scrollIntoView({ block: 'center' }), 'found') : 'not-found';
                        }"""
                        print('   seg:', await js(ws, nid(), '(%s)()' % find_seg))
                        await asyncio.sleep(1.2)
                        await shot(ws, nid(), '13-推演-绕飞几何')
                return

            # ---------------- shot ----------------
            await asyncio.sleep(1.0)
            await shot(ws, nid(), '01-态势-全国')
            await click(ws, nid(), '空域视角')
            await asyncio.sleep(3.0)
            await shot(ws, nid(), '02-态势-空域视角')
            await click(ws, nid(), '运行视角')
            await asyncio.sleep(1.8)
            for label, name, wait in (('走廊', '03-走廊', 3.2),
                                      ('处置', '04-处置', 2.6),
                                      ('推演', '05-推演', 3.2),
                                      ('日志', '06-日志', 2.6),
                                      ('运行总览', '07-运行总览', 2.6),
                                      ('气象监测', '08-气象监测', 3.2),
                                      ('设置', '09-设置-口径', 2.6)):
                ok = await click(ws, nid(), label)
                await asyncio.sleep(wait)
                print('  click', label, ok)
                await shot(ws, nid(), name)
    finally:
        proc.terminate()


if __name__ == '__main__':
    asyncio.run(main())
