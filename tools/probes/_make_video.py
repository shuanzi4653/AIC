# -*- coding: utf-8 -*-
"""把 _record_demo.py 录下的 JPEG 帧序列按真实时间戳合成 30fps CFR 的 mp4。"""
import json
import subprocess
import sys
from pathlib import Path

FFMPEG = r'C:\Users\12921\AppData\Roaming\kingsoft\wps\addons\pool\win-i386\kapower_3.1.0.357\kapowerapp\x86\ffmpeg.exe'
ROOT = Path(__file__).resolve().parent.parent.parent
DEMO = ROOT / '.run' / (sys.argv[1] if len(sys.argv) > 1 else 'demo')
FRAMES = DEMO / 'frames'
OUT = ROOT / 'output' / '答辩PPT' / (sys.argv[2] if len(sys.argv) > 2 else '天窗智巡-演示-3min.mp4')

FPS = 30


def main():
    meta = json.loads((DEMO / 'timeline.json').read_text(encoding='utf-8'))
    frames = meta['frames']
    if not frames:
        sys.exit('no frames')

    lines = []
    for i, f in enumerate(frames):
        nxt = frames[i + 1]['t'] if i + 1 < len(frames) else meta['duration']
        dur = max(nxt - f['t'], 1.0 / FPS)
        lines.append("file '%s'" % (FRAMES / f['f']).as_posix())
        lines.append('duration %.4f' % dur)
    lines.append("file '%s'" % (FRAMES / frames[-1]['f']).as_posix())

    lst = DEMO / 'list.txt'
    lst.write_text('\n'.join(lines) + '\n', encoding='utf-8')

    OUT.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        FFMPEG, '-y', '-f', 'concat', '-safe', '0', '-i', str(lst),
        '-vf', 'fps=%d,scale=1920:1080:flags=lanczos' % FPS,
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
        '-pix_fmt', 'yuv420p', '-r', str(FPS), '-movflags', '+faststart',
        str(OUT),
    ]
    print(' '.join(cmd))
    r = subprocess.run(cmd, capture_output=True, text=True)
    print(r.stdout[-800:])
    print(r.stderr[-1200:])
    print('rc', r.returncode, 'size', OUT.stat().st_size // 1024 if OUT.exists() else 0, 'KB')


if __name__ == '__main__':
    main()
