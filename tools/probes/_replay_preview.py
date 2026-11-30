# -*- coding: utf-8 -*-
"""本地回放页预检：连 127.0.0.1:8085，逐页截图，确认绕飞可见、标注不挡字。

关键事实（决定录制脚本怎么写）
------------------------------
点一级导航（态势/走廊/处置/推演/日志）会让 `NationPanel` 重新挂载：
`minute` 回到 60、虚拟开关回落到关闭。所以**每切一页都要重新**开虚拟、拨帧、暂停，
否则页面会拿真实气象去算，屏幕上绕飞就没了。
"""
import asyncio
import base64
import json
import shutil
import urllib.request
from pathlib import Path

import websockets

EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
BASE = 'http://127.0.0.1:8085/'
PORT = 9371
ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / '.run' / 'replay'
PROFILE = ROOT / '.run' / 'shots' / 'edge-replay'
W, H = 1920, 1080
MINUTE = 120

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

METRICS_JS = """(() => Array.from(document.querySelectorAll('.nrn-metrics .m'))
   .map(e => (e.innerText || '').replace(/[\\r\\n]+/g, '/')).join(' | '))()"""

PAUSE_JS = """(() => {
  const b = Array.from(document.querySelectorAll('button'))
    .find(e => /暂停|播放/.test(e.innerText || ''));
  if (!b) return 'no-btn';
  const t = (b.innerText || '').trim();
  if (t.indexOf('暂停') >= 0) { b.click(); return 'paused'; }
  return 'already:' + t;
})()"""

VIRTUAL_JS = """(() => {
  const b = document.querySelector('button[data-virtual-toggle]');
  if (!b) return 'no-toggle';
  const t = (b.innerText || '').trim();
  if (t.indexOf('虚拟') >= 0) return 'already-on';
  b.click();
  return 'turned-on';
})()"""

SEARCH_JS = """(kw) => {
  const inp = Array.from(document.querySelectorAll('input'))
    .find(e => /搜索|班次|城市/.test(e.placeholder || ''));
  if (!inp) return 'no-input';
  const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
  set.call(inp, kw);
  inp.dispatchEvent(new Event('input', { bubbles: true }));
  return 'typed';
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
          const exact = Array.from(document.querySelectorAll('button,a,div,span,li'))
            .filter(e => (e.innerText || '').trim() === label && e.children.length === 0);
          if (exact.length) { exact[0].click(); return 'exact'; }
          return false;
        }"""
        return await self.js('(%s)(%s)' % (js, json.dumps(label, ensure_ascii=False)))

    async def shot(self, name):
        r = await self.call('Page.captureScreenshot', {'format': 'png'})
        (OUT / f'{name}.png').write_bytes(base64.b64decode(r['data']))
        print('  shot', name)

    async def settle(self, label=''):
        await asyncio.sleep(3.0)
        v = await self.js(VIRTUAL_JS)
        await asyncio.sleep(4.0)
        s = await self.js('(%s)(%d)' % (SET_MIN_JS, MINUTE))
        await asyncio.sleep(2.0)
        pz = await self.js(PAUSE_JS)
        await asyncio.sleep(1.5)
        print('  [%s] 虚拟=%s 拨帧=%s 暂停=%s' % (label, v, s, pz))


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
        print('引导:', await p.click('跳过并不再提示'))
        await p.settle('态势')
        await p.shot('p1-态势')
        print('  指标:', await p.js(METRICS_JS))

        print('推演:', await p.click('推演'))
        await p.settle('推演')
        await p.shot('p2-推演-进入')
        print('  搜索:', await p.js('(%s)("TC02110")' % SEARCH_JS))
        await asyncio.sleep(2.5)
        await p.shot('p3-推演-搜索')
        print('  点班次:', await p.js("""(() => {
          const rows = Array.from(document.querySelectorAll('*'))
            .filter(e => e.children.length === 0 && (e.innerText || '').indexOf('遂宁') >= 0);
          if (!rows.length) return 'no-row';
          rows[0].click();
          return rows[0].innerText.trim().slice(0, 30);
        })()"""))
        await asyncio.sleep(4.0)
        await p.shot('p4-推演-绕飞班次')
        print('  正文片段:', await p.js("document.body.innerText.slice(0,260).replace(/\\n/g,' | ')"))

        print('日志:', await p.click('日志'))
        await p.settle('日志')
        await p.shot('p5-日志')

        print('处置:', await p.click('处置'))
        await p.settle('处置')
        await p.shot('p6-处置')

        print('MISS:', await p.js("fetch('/_replay').then(r=>r.json()).then(d=>d.miss.join('; '))"))

    proc.terminate()
    print('done')


if __name__ == '__main__':
    asyncio.run(main())
