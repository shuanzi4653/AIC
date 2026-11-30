# -*- coding: utf-8 -*-
"""推演页深度预检：定位绕飞班次、展开「绕飞几何」段，确认屏上有可讲的数字。"""
import asyncio
import base64
import json
import shutil
import urllib.request
from pathlib import Path

import websockets

EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
BASE = 'http://127.0.0.1:8085/'
PORT = 9372
ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / '.run' / 'replay'
PROFILE = ROOT / '.run' / 'shots' / 'edge-replay2'
W, H = 1920, 1080
MINUTE = 120

SET_MIN_JS = """(m) => {
  const el = document.querySelector('input[aria-label="运行推演时间"]') || document.querySelector('input[type=range]');
  if (!el) return 'no-slider';
  const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
  set.call(el, String(m));
  el.dispatchEvent(new Event('input', { bubbles: true }));
  el.dispatchEvent(new Event('change', { bubbles: true }));
  return el.value;
}"""


class Page:
    def __init__(self, ws):
        self.ws = ws
        self.n = 0
        self.pending = {}

    async def pump(self):
        async for raw in self.ws:
            msg = json.loads(raw)
            mid = msg.get('id')
            if mid is not None and mid in self.pending:
                fut = self.pending.pop(mid)
                if not fut.done():
                    fut.set_result(msg)

    async def call(self, method, params=None, timeout=60):
        self.n += 1
        mid = self.n
        fut = asyncio.get_event_loop().create_future()
        self.pending[mid] = fut
        await self.ws.send(json.dumps({'id': mid, 'method': method, 'params': params or {}}))
        msg = await asyncio.wait_for(fut, timeout=timeout)
        if 'error' in msg:
            raise RuntimeError('%s -> %s' % (method, msg['error']))
        return msg.get('result', {})

    async def js(self, expr):
        r = await self.call('Runtime.evaluate',
                            {'expression': expr, 'returnByValue': True, 'awaitPromise': True})
        if r.get('exceptionDetails'):
            return {'__error': str(r['exceptionDetails'].get('text'))}
        return r.get('result', {}).get('value')

    async def click(self, label):
        js = """(label) => {
          const nav = Array.from(document.querySelectorAll('button.nav-group'))
            .find(e => (e.innerText || '').includes(label));
          if (nav) { nav.click(); return 'nav'; }
          return false;
        }"""
        return await self.js('(%s)(%s)' % (js, json.dumps(label, ensure_ascii=False)))

    async def shot(self, name):
        r = await self.call('Page.captureScreenshot', {'format': 'png'})
        (OUT / f'{name}.png').write_bytes(base64.b64decode(r['data']))
        print('  shot', name)


async def main():
    OUT.mkdir(parents=True, exist_ok=True)
    shutil.rmtree(PROFILE, ignore_errors=True)
    proc = await asyncio.create_subprocess_exec(
        EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars',
        '--remote-debugging-port=%d' % PORT, '--user-data-dir=%s' % PROFILE,
        '--window-size=%d,%d' % (W, H), 'about:blank',
        stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL)
    ws_url = None
    for _ in range(60):
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/json/list' % PORT, timeout=3) as r:
                tabs = json.loads(r.read())
            page = next((t for t in tabs if t.get('type') == 'page'), None)
            if page:
                ws_url = page['webSocketDebuggerUrl']
                break
        except Exception:
            pass
        await asyncio.sleep(0.5)
    if not ws_url:
        raise SystemExit('Edge CDP 未就绪')

    async with websockets.connect(ws_url, max_size=64 * 1024 * 1024) as ws:
        p = Page(ws)
        asyncio.ensure_future(p.pump())
        await p.call('Page.enable')
        await p.call('Runtime.enable')
        await p.call('Emulation.setDeviceMetricsOverride',
                     {'width': W, 'height': H, 'deviceScaleFactor': 1, 'mobile': False})
        await p.call('Page.navigate', {'url': BASE})
        for _ in range(90):
            ok = await p.js("(() => { const b=document.body.innerText||'';"
                            "return b.includes('态势') && !document.querySelector('.login-mask');})()")
            if ok is True:
                break
            await asyncio.sleep(1.0)
        await asyncio.sleep(4.0)
        await p.js("(() => { const b=Array.from(document.querySelectorAll('button'))"
                   ".find(e=>/跳过并不再提示/.test(e.innerText||'')); if(b) b.click(); })()")
        await asyncio.sleep(1.0)

        # 直接进推演（先开虚拟，再切页会重置 —— 所以先进推演，再回来开）
        await p.js("(() => { const b=Array.from(document.querySelectorAll('button'))"
                   ".find(e=>/暂停/.test(e.innerText||'')); if(b) b.click(); })()")
        await asyncio.sleep(1.0)
        await p.js("(() => { const b=document.querySelector('button[data-virtual-toggle]'); if(b) b.click(); })()")
        await asyncio.sleep(5.0)
        await p.click('推演')
        await asyncio.sleep(5.0)
        print('推演页段标题:', await p.js("""(() => Array.from(document.querySelectorAll('[data-seg],.dd-seg-h,.seg-h,h4,h5'))
           .map(e => (e.innerText||'').trim().slice(0,16)).filter(t => t).slice(0,20))()"""))
        print('页面可点段:', await p.js("""(() => {
          const els = Array.from(document.querySelectorAll('*'))
            .filter(e => e.children.length === 0 && /绕飞|几何|判据|概率|观测|处置/.test(e.innerText||'')
                      && (e.innerText||'').length < 16);
          return els.map(e => (e.innerText||'').trim()).slice(0, 24);
        })()"""))

        # 不搜索（搜索会过滤掉列表），直接在全表里定位"绕飞方案 +51 km"那一行
        box = await p.js("""(() => {
          const el = Array.from(document.querySelectorAll('*'))
            .find(e => e.children.length === 0 && (e.innerText || '').indexOf('绕飞方案 +51 km') >= 0);
          if (!el) return 'no-el';
          let node = el;
          for (let i = 0; i < 4 && node.parentElement; i++) {
            const r = node.getBoundingClientRect();
            if (r.height > 40 && r.width > 200) break;
            node = node.parentElement;
          }
          node.scrollIntoView({ block: 'center' });
          const r = node.getBoundingClientRect();
          return JSON.stringify({ x: Math.round(r.left + r.width / 2),
                                  y: Math.round(r.top + r.height / 2),
                                  t: (node.innerText || '').trim().slice(0, 40).replace(/\\n/g, ' / ') });
        })()""")
        print('目标行:', box)
        if isinstance(box, str) and box.startswith('{'):
            b = json.loads(box)
            await p.call('Input.dispatchMouseEvent', {'type': 'mouseMoved', 'x': b['x'], 'y': b['y'], 'button': 'none'})
            await asyncio.sleep(0.2)
            await p.call('Input.dispatchMouseEvent', {'type': 'mousePressed', 'x': b['x'], 'y': b['y'], 'button': 'left', 'clickCount': 1})
            await asyncio.sleep(0.1)
            await p.call('Input.dispatchMouseEvent', {'type': 'mouseReleased', 'x': b['x'], 'y': b['y'], 'button': 'left', 'clickCount': 1})
        await asyncio.sleep(5.0)
        await p.shot('d1-推演-绕飞选中')
        print('右侧摘要:', await p.js("""(() => {
          const t = document.body.innerText || '';
          const i = t.indexOf('绕飞放行');
          return i >= 0 ? t.slice(Math.max(0, i - 120), i + 500).replace(/\\n/g, ' | ') : 'no-text';
        })()"""))

        # 逐段展开 2 判据 / 3 概率与裁决 / 6 结论
        for seg, name in (('判据', 'd2-判据'), ('概率与裁决', 'd3-概率'), ('结论与边界', 'd4-结论')):
            seg_js = """(seg) => {
              const h = Array.from(document.querySelectorAll('*'))
                .filter(e => e.children.length === 0 && (e.innerText || '').trim() === seg);
              if (!h.length) return 'not-found';
              h[0].scrollIntoView({ block: 'center' });
              h[0].click();
              return 'clicked';
            }"""
            r = await p.js('(%s)(%s)' % (seg_js, json.dumps(seg, ensure_ascii=False)))


if __name__ == '__main__':
    asyncio.run(main())
