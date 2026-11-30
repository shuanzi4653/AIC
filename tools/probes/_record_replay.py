# -*- coding: utf-8 -*-
"""录制离线回放版演示视频（CDP screencast，无浏览器界面、无地址栏）。

用法：
    python tools/probes/_record_replay.py record

合成 mp4 由 _make_video.py 完成（读 .run/demo-replay/timeline.json）。

与上一版的差别
--------------
上一版录线上站点，绕飞要看天气脸色（当天两次跑同一分钟，一次 1 架一次 0 架）。
这一版录本地回放服务，数据是冻结的一帧：全国 2 架绕飞（南充—重庆 +9 km、遂宁—重庆 +51 km），
其余 32 架因"无可用绕飞方案"停飞 —— 这组对照本身就是最该被看见的那句话。

每切一次一级导航，`NationPanel` 会重新挂载（minute 回 60、虚拟开关回落关闭），
所以每页都要重新开虚拟、拨帧、暂停，脚本里的 `settle()` 干这件事。
"""
import asyncio
import base64
import json
import shutil
import sys
import time
import urllib.request
from pathlib import Path

import websockets

EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
BASE = 'http://127.0.0.1:8085/'
PORT = 9381
ROOT = Path(__file__).resolve().parent.parent.parent
OUTDIR = ROOT / '.run' / 'demo-replay'
FRAMES = OUTDIR / 'frames'
PROFILE = ROOT / '.run' / 'shots' / 'edge-rec-replay'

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

CLICK_JS = """(label) => {
  const nav = Array.from(document.querySelectorAll('button.nav-group'))
    .find(e => (e.innerText || '').includes(label));
  if (nav) { nav.click(); return 'nav'; }
  const exact = Array.from(document.querySelectorAll('button,a,div,span,li'))
    .filter(e => (e.innerText || '').trim() === label && e.children.length === 0);
  if (exact.length) { exact[0].click(); return 'exact'; }
  return false;
}"""


class Page:
    def __init__(self, ws):
        self.ws = ws
        self.n = 0
        self.pending = {}
        self.frames = []
        self.recording = False
        self.t0 = 0.0

    async def pump(self):
        async for raw in self.ws:
            msg = json.loads(raw)
            mid = msg.get('id')
            if mid is not None and mid in self.pending:
                fut = self.pending.pop(mid)
                if not fut.done():
                    fut.set_result(msg)
                continue
            if msg.get('method') == 'Page.screencastFrame':
                p = msg['params']
                if self.recording:
                    idx = len(self.frames) + 1
                    fp = FRAMES / ('f%06d.jpg' % idx)
                    fp.write_bytes(base64.b64decode(p['data']))
                    self.frames.append((fp.name, time.monotonic() - self.t0))
                asyncio.ensure_future(self.call('Page.screencastFrameAck',
                                                {'sessionId': p['sessionId']}))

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
        return await self.js('(%s)(%s)' % (CLICK_JS, json.dumps(label, ensure_ascii=False)))

    async def move(self, x, y, steps=14, dur=0.8):
        """平滑移动鼠标：瞬移会让画面像跳帧。"""
        cur = await self.js('(() => window.__mx === undefined ? [960, 540] : [window.__mx, window.__my])()') or [960, 540]
        x0, y0 = float(cur[0]), float(cur[1])
        for i in range(1, steps + 1):
            xx = x0 + (x - x0) * i / steps
            yy = y0 + (y - y0) * i / steps
            await self.call('Input.dispatchMouseEvent',
                            {'type': 'mouseMoved', 'x': int(xx), 'y': int(yy)})
            await asyncio.sleep(dur / steps)
        await self.js('(() => { window.__mx=%d; window.__my=%d; })()' % (int(x), int(y)))

    async def tap(self, x, y):
        await self.call('Input.dispatchMouseEvent', {'type': 'mouseMoved', 'x': int(x), 'y': int(y), 'button': 'none'})
        await asyncio.sleep(0.15)
        await self.call('Input.dispatchMouseEvent', {'type': 'mousePressed', 'x': int(x), 'y': int(y),
                                                    'button': 'left', 'clickCount': 1})
        await asyncio.sleep(0.10)
        await self.call('Input.dispatchMouseEvent', {'type': 'mouseReleased', 'x': int(x), 'y': int(y),
                                                    'button': 'left', 'clickCount': 1})
        await self.js('(() => { window.__mx=%d; window.__my=%d; })()' % (int(x), int(y)))

    async def hold(self, s):
        await asyncio.sleep(s)

    async def settle(self, label=''):
        await asyncio.sleep(3.0)
        v = await self.js(VIRTUAL_JS)
        await asyncio.sleep(4.5)
        s = await self.js('(%s)(%d)' % (SET_MIN_JS, MINUTE))
        await asyncio.sleep(2.2)
        pz = await self.js(PAUSE_JS)
        await asyncio.sleep(1.8)
        print('  [%s] 虚拟=%s 拨帧=%s 暂停=%s' % (label, v, s, pz))


async def boot(p):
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
    await p.click('跳过并不再提示')
    await asyncio.sleep(1.2)


async def main(mode):
    OUTDIR.mkdir(parents=True, exist_ok=True)
    shutil.rmtree(FRAMES, ignore_errors=True)
    FRAMES.mkdir(parents=True, exist_ok=True)
    shutil.rmtree(PROFILE, ignore_errors=True)

    proc = await asyncio.create_subprocess_exec(
        EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--mute-audio',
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
        await boot(p)
        await p.settle('态势')
        print('  指标:', await p.js(METRICS_JS))

        if mode == 'probe':
            # 只验证关键元素位置，不录
            print('  绕飞行盒:', await p.js("""(() => Array.from(document.querySelectorAll('*'))
               .filter(e => e.children.length === 0 && /绕飞方案/.test(e.innerText||''))
               .map(e => { const r = e.getBoundingClientRect();
                           return [(e.innerText||'').trim().slice(0,16), Math.round(r.left), Math.round(r.top)]; }))()"""))
            await p.click('推演')
            await p.settle('推演')
            print('  推演绕飞行:', await p.js("""(() => Array.from(document.querySelectorAll('*'))
               .filter(e => e.children.length === 0 && /绕飞方案/.test(e.innerText||''))
               .map(e => { const r = e.getBoundingClientRect();
                           return [(e.innerText||'').trim().slice(0,16), Math.round(r.left),
                                   Math.round(r.top), Math.round(r.height)]; }))()"""))
            proc.terminate()
            return

        await p.call('Page.startScreencast',
                     {'format': 'jpeg', 'quality': 92, 'maxWidth': W, 'maxHeight': H, 'everyNthFrame': 1})
        await asyncio.sleep(1.2)
        p.t0 = time.monotonic()
        p.recording = True
        print('录制开始')

        # ---- 1 全国态势（0:00-0:14）----
        await p.move(1000, 262, 18, 1.4)
        await p.hold(17.0)

        # ---- 2 鼠标沿回波区走一圈，指向两架绕飞（0:14-0:38）----
        await p.move(1200, 470, 20, 2.2)     # 四川盆地回波
        await p.hold(8.0)
        await p.move(1330, 432, 14, 1.8)     # 重庆附近
        await p.hold(8.0)
        await p.move(880, 402, 16, 2.0)      # 华东回波
        await p.hold(7.0)
        await p.move(1560, 250, 14, 1.6)     # 右侧大区列表
        await p.hold(5.0)

        # ---- 3 切推演：列表两行绕飞 vs 一片停飞（0:38-1:02）----
        print(' 切推演', await p.click('推演'))
        await p.settle('推演')
        await p.move(700, 400, 12, 1.0)
        await p.hold(4.0)
        row = await p.js("""(() => {
          const el = Array.from(document.querySelectorAll('*'))
            .find(e => e.children.length === 0 && (e.innerText || '').indexOf('绕飞方案 +51 km') >= 0);
          if (!el) return null;
          let node = el;
          for (let i = 0; i < 4 && node.parentElement; i++) {
            const r = node.getBoundingClientRect();
            if (r.height > 40 && r.width > 200) break;
            node = node.parentElement;
          }
          node.scrollIntoView({ block: 'center' });
          const r = node.getBoundingClientRect();
          return { x: Math.round(r.left + r.width / 2), y: Math.round(r.top + r.height / 2) };
        })()""")
        print(' 绕飞行:', row)
        await p.hold(6.0)

        # ---- 4 点开绕飞班次（1:02-1:30）----
        if isinstance(row, dict):
            await p.move(row['x'], row['y'], 14, 1.2)
            await asyncio.sleep(0.6)
            await p.tap(row['x'], row['y'])
        await p.hold(11.0)
        await p.move(1240, 646, 16, 1.4)
        await p.hold(9.0)

        # ---- 5 展开判据与概率（1:30-2:00）----
        for seg, wait in (('判据', 10.0), ('概率与裁决', 11.0)):
            r = await p.js("""(() => {
              const seg = %s;
              const h = Array.from(document.querySelectorAll('*'))
                .filter(e => e.children.length === 0 && (e.innerText || '').trim() === seg);
              if (!h.length) return 'not-found';
              h[0].scrollIntoView({ block: 'center' });
              const b = h[0].getBoundingClientRect();
              return { x: Math.round(b.left + b.width / 2), y: Math.round(b.top + b.height / 2) };
            })()""" % json.dumps(seg, ensure_ascii=False))
            print(' 段', seg, r)
            if isinstance(r, dict):
                await p.move(r['x'], r['y'], 10, 0.8)
                await asyncio.sleep(0.4)
                await p.tap(r['x'], r['y'])
            await p.hold(wait)

        # ---- 6 回态势收尾（2:00-2:30）----
        print(' 回态势', await p.click('态势'))
        await p.settle('态势')
        await p.move(1620, 520, 16, 1.6)
        await p.hold(10.0)
        await p.move(1240, 470, 14, 1.4)
        await p.hold(10.0)

        p.recording = False
        dur = time.monotonic() - p.t0
        await p.call('Page.stopScreencast')
        print('录制结束 %.1f s，帧数 %d' % (dur, len(p.frames)))
        (OUTDIR / 'timeline.json').write_text(
            json.dumps({'duration': dur, 'frames': [{'f': f, 't': t} for f, t in p.frames]},
                       ensure_ascii=False), encoding='utf-8')

        print('MISS:', await p.js("fetch('/api/_replay').then(r=>r.json()).then(d=>JSON.stringify(d.miss)).catch(e=>'n/a')"))
    proc.terminate()


if __name__ == '__main__':
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else 'record'))
