# -*- coding: utf-8 -*-
"""按分镜录制线上系统的演示视频（CDP screencast，无浏览器界面，不含地址栏）。

用法：
    python tools/probes/_record_demo.py probe    # 验证每个要点的元素是否存在
    python tools/probes/_record_demo.py record   # 正式录制 -> .run/demo/frames + 时间戳

合成 mp4 由 _make_video.py 完成。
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
PORT = 9361
ROOT = Path(__file__).resolve().parent.parent.parent
OUTDIR = ROOT / '.run' / 'demo'
FRAMES = OUTDIR / 'frames'
PROFILE = ROOT / '.run' / 'shots' / 'edge-rec'

W, H = 1920, 1080

CLICK_JS = """(label) => {
  const nav = Array.from(document.querySelectorAll('button.nav-group'))
    .find(e => (e.innerText || '').includes(label));
  if (nav) { nav.click(); return 'nav'; }
  const exact = Array.from(document.querySelectorAll('button,a,div,span,li'))
    .filter(e => (e.innerText || '').trim() === label && e.children.length === 0);
  if (exact.length) { exact[0].click(); return 'exact'; }
  const loose = Array.from(document.querySelectorAll('button,a,div,span,li'))
    .filter(e => (e.innerText || '').includes(label) && e.getBoundingClientRect().width < 340);
  if (loose.length) { loose[0].click(); return 'loose'; }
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


class Page:
    def __init__(self, ws):
        self.ws = ws
        self.n = 0
        self.pending = {}
        self.frames = []          # (path, t)
        self.recording = False
        self.t0 = 0.0
        self.task = None

    async def pump(self):
        async for raw in self.ws:
            msg = json.loads(raw)
            mid = msg.get('id')
            if mid is not None and mid in self.pending:
                fut = self.pending.pop(mid)
                if not fut.done():
                    fut.set_result(msg)
                continue
            # 事件
            if msg.get('method') == 'Page.screencastFrame':
                p = msg['params']
                if self.recording:
                    idx = len(self.frames) + 1
                    fp = FRAMES / ('f%06d.jpg' % idx)
                    fp.write_bytes(base64.b64decode(p['data']))
                    self.frames.append((fp.name, time.monotonic() - self.t0))
                asyncio.ensure_future(self.call('Page.screencastFrameAck',
                                                {'sessionId': p['sessionId']}))

    async def call(self, method, params=None, timeout=30):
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

    async def click_flex(self, pattern, maxw=620, maxh=320):
        """点「包含 pattern 且面积最小的可见元素」——用于大区卡、省份块这类容器元素。"""
        js = """(arg) => {
          const pat = arg[0], mw = arg[1], mh = arg[2];
          const all = Array.from(document.querySelectorAll('div,button,span,li,a,section'))
            .filter(e => {
              const t = (e.innerText || '').trim();
              const r = e.getBoundingClientRect();
              return t.indexOf(pat) >= 0 && r.width > 24 && r.height > 12
                     && r.width < mw && r.height < mh;
            });
          if (!all.length) return false;
          all.sort((a, b) => {
            const ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect();
            return ra.width * ra.height - rb.width * rb.height;
          });
          const el = all[0];
          el.scrollIntoView({ block: 'center' });
          el.click();
          return el.tagName + ':' + (el.innerText || '').trim().slice(0, 18);
        }"""
        return await self.js('(%s)([%s,%d,%d])'
                             % (js, json.dumps(pattern, ensure_ascii=False), maxw, maxh))

    async def click_short(self, pattern):
        """点「文本最短且包含 pattern」的最内层元素——用于城市名、班次号这类列表项。"""
        js = """(pat) => {
          const c = Array.from(document.querySelectorAll('*'))
            .filter(e => e.children.length === 0 && (e.innerText || '').indexOf(pat) >= 0
                      && e.getBoundingClientRect().width > 0);
          c.sort((a, b) => a.innerText.trim().length - b.innerText.trim().length);
          if (!c.length) return false;
          c[0].click();
          return c[0].innerText.trim().slice(0, 24);
        }"""
        return await self.js('(%s)(%s)' % (js, json.dumps(pattern, ensure_ascii=False)))

    async def wait(self, s):
        await asyncio.sleep(s)

    async def move(self, x, y, steps=12, dur=0.6):
        """平滑移动鼠标，避免瞬移造成画面跳变。"""
        for i in range(1, steps + 1):
            await self.call('Input.dispatchMouseEvent',
                            {'type': 'mouseMoved', 'x': int(x * i / steps), 'y': int(y * i / steps)})
            await asyncio.sleep(dur / steps)

    async def tap(self, x, y):
        await self.call('Input.dispatchMouseEvent',
                        {'type': 'mouseMoved', 'x': int(x), 'y': int(y), 'button': 'none'})
        await asyncio.sleep(0.15)
        await self.call('Input.dispatchMouseEvent',
                        {'type': 'mousePressed', 'x': int(x), 'y': int(y),
                         'button': 'left', 'clickCount': 1})
        await asyncio.sleep(0.10)
        await self.call('Input.dispatchMouseEvent',
                        {'type': 'mouseReleased', 'x': int(x), 'y': int(y),
                         'button': 'left', 'clickCount': 1})

    async def tap(self, x, y):
        await self.call('Input.dispatchMouseEvent',
                        {'type': 'mouseMoved', 'x': int(x), 'y': int(y), 'button': 'none'})
        await asyncio.sleep(0.15)
        await self.call('Input.dispatchMouseEvent',
                        {'type': 'mousePressed', 'x': int(x), 'y': int(y),
                         'button': 'left', 'clickCount': 1})
        await asyncio.sleep(0.10)
        await self.call('Input.dispatchMouseEvent',
                        {'type': 'mouseReleased', 'x': int(x), 'y': int(y),
                         'button': 'left', 'clickCount': 1})

    async def hold(self, s):
        await asyncio.sleep(s)


async def boot(p):
    await p.call('Page.enable')
    await p.call('Runtime.enable')
    await p.call('Emulation.setDeviceMetricsOverride',
                 {'width': W, 'height': H, 'deviceScaleFactor': 1, 'mobile': False})
    await p.call('Page.navigate', {'url': BASE})
    for _ in range(60):
        ok = await p.js("(() => { const b=document.body.innerText||'';"
                        "return b.includes('态势') && !document.querySelector('.login-mask');})()")
        if ok:
            break
        await asyncio.sleep(1.0)
    await asyncio.sleep(3.0)
    await p.click('跳过并不再提示')
    await asyncio.sleep(1.0)
    # 先暂停，再拨帧——顺序反了页面会继续推进，绕飞帧会跑掉
    await p.click('暂停')
    await asyncio.sleep(1.2)
    v = await p.js('(%s)(60)' % SET_MIN_JS)
    await asyncio.sleep(2.5)
    m = await p.js("(() => Array.from(document.querySelectorAll('.nrn-metrics .m'))"
                   ".map(e => (e.innerText || '').replace(/[\\r\\n]+/g, '/')).join(' '))()")
    print('metrics', m)
    return v


async def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'probe'
    OUTDIR.mkdir(parents=True, exist_ok=True)
    if FRAMES.exists():
        shutil.rmtree(FRAMES, ignore_errors=True)
    FRAMES.mkdir(parents=True, exist_ok=True)
    if PROFILE.exists():
        shutil.rmtree(PROFILE, ignore_errors=True)
    proc = subprocess.Popen([
        EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars',
        '--remote-debugging-port=%d' % PORT, '--user-data-dir=%s' % PROFILE,
        '--window-size=%d,%d' % (W, H), '--no-first-run', '--no-default-browser-check',
        '--autoplay-policy=no-user-gesture-required', 'about:blank',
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
        async with websockets.connect(tab['webSocketDebuggerUrl'], max_size=128 * 1024 * 1024) as ws:
            p = Page(ws)
            p.task = asyncio.ensure_future(p.pump())
            v = await boot(p)
            print('slider ->', v)

            if mode == 'probe':
                for label in ['华北', '东北', '辽宁', '沈阳', '走廊', '处置', '推演', '日志', '态势']:
                    hit = await p.js("(() => { const q = Array.from(document.querySelectorAll('*'))"
                                     ".filter(e => e.children.length === 0 && (e.innerText||'').includes(%s));"
                                     " return q.length ? q[0].innerText.trim().slice(0,20) : 'NONE'; })()"
                                     % json.dumps(label, ensure_ascii=False))
                    print('%-6s -> %s' % (label, hit))
                print(p.js and '')
                await p.js('(%s)(60)' % SET_MIN_JS)
                await asyncio.sleep(2)
                await p.click('推演')
                await asyncio.sleep(3)
                lst = await p.js("document.body.innerText.slice(0,900)")
                print('--- 推演页文本 ---')
                print(lst)
                return

            # ---------------- record ----------------
            await p.call('Page.startScreencast',
                         {'format': 'jpeg', 'quality': 90, 'maxWidth': W, 'maxHeight': H,
                          'everyNthFrame': 1})
            p.t0 = time.monotonic()
            p.recording = True
            print('recording...')

            # 1 首屏
            await p.move(1500, 300, 10, 0.8)
            await p.hold(9.5)

            # 2 四级下钻：华北 → 辽宁省 → 沈阳市 → 退回
            print(' 下钻 东北', await p.click_flex('东北', 700, 260)); await p.hold(8.0)
            print(' 下钻 辽宁省', await p.click_flex('辽宁省', 700, 260)); await p.hold(9.0)
            await p.move(760, 640, 12, 0.9)
            print(' 返回', await p.click('返回上一级')); await p.hold(3.5)
            print(' 回全国', await p.click('全国')); await p.hold(3.5)

            # 3 走廊
            print(' 走廊', await p.click('走廊')); await p.hold(5.0)
            await p.move(190, 300, 10, 0.7)
            await p.tap(190, 300)
            print(' 选走廊 tap(190,300)'); await p.hold(8.5)
            await p.move(1100, 620, 16, 1.2)
            await p.hold(6.5)

            # 4 处置
            print(' 处置', await p.click('处置')); await p.hold(5.0)
            await p.js("(() => { const e = Array.from(document.querySelectorAll('*'))"
                       ".find(x => (x.innerText||'').includes('回波绕飞'));"
                       " if (e) e.scrollIntoView({ block: 'center' }); return !!e; })()")
            await p.move(760, 420, 12, 0.9)
            await p.hold(10.0)

            # 5 推演（重点）
            print(' 推演', await p.click('推演')); await p.hold(6.0)
            print(' 选班次', await p.click_short('克拉玛依')); await p.hold(8.0)
            for seg in ('判据', '概率与裁决', '绕飞几何'):
                print('  展开', seg, await p.click(seg)); await p.hold(12.0)
            await p.move(700, 700, 14, 1.0)
            await p.hold(5.0)

            # 6 日志
            print(' 日志', await p.click('日志')); await p.hold(5.0)
            await p.move(900, 380, 10, 0.7)
            await p.js('window.scrollBy(0, 520)'); await p.hold(5.0)
            await p.js('window.scrollBy(0, 520)'); await p.hold(5.0)

            # 7 回态势收尾
            await p.click('态势'); await p.hold(2.5)
            await p.move(1200, 420, 12, 0.8)
            await p.hold(9.0)

            p.recording = False
            await p.call('Page.stopScreencast')
            dur = time.monotonic() - p.t0
            await asyncio.sleep(0.5)
            meta = {'duration': dur, 'frames': [{'f': f, 't': t} for f, t in p.frames]}
            (OUTDIR / 'timeline.json').write_text(json.dumps(meta, ensure_ascii=False), encoding='utf-8')
            print('frames', len(p.frames), 'duration %.1fs' % dur, 'fps %.1f' % (len(p.frames) / dur))
    finally:
        proc.terminate()


if __name__ == '__main__':
    asyncio.run(main())
