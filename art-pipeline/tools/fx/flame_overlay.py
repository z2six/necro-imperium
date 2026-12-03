"""Hand-animated pixel flames over a backdrop: a row of flame seats along a line, each drawn with anim_fire's flame
(redrawn per frame, tongues breaking off), in the fire ramp. Used for a still (layout/pixel review) or a strip of frames
(the live layer).
usage: venv/bin/python tools/fx/flame_overlay.py <in.png> <out.png> <x0,y0,x1,y1> <n> <w> <h> [frame/frames] [seed]
  the seats run along the line (x0,y0)-(x1,y1); each flame w px wide at its seat, up to h px tall (taller mid-line)"""
import sys, os, math
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'scenes'))
import numpy as np
from PIL import Image
from anim_fire import fire_heat

RAMP = np.array([[0, 0, 0], [0xd9, 0x50, 0x2a], [0xff, 0x8a, 0x3a], [0xff, 0xc2, 0x6b], [0xff, 0xfd, 0x8d], [0xff, 0xff, 0xd1]], np.uint8)
TH = [0.12, 0.3, 0.5, 0.7, 0.83]


def flames(Wd, Hd, line, n, w, h, t, seed):
    x0, y0, x1, y1 = line
    tone = np.zeros((Hd, Wd), np.int8)
    Y, X = np.mgrid[0:Hd, 0:Wd].astype(float) + 0.5
    rg = np.random.default_rng(seed)
    for i in range(n):
        u = (i + 0.5) / n + rg.uniform(-0.3, 0.3) / n
        px, py = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + rg.uniform(-2, 2)
        hh = h * (0.45 + 0.55 * math.sin(math.pi * u)) * rg.uniform(0.75, 1.0)
        ww = w * rg.uniform(0.8, 1.2)
        heat = fire_heat(-(Y - py), X - px, (t + rg.random()) % 1.0, ww, hh, seed + i * 7, body=0.4, n=6, embers=2)
        for j, v in enumerate(TH):
            tone = np.where((heat > v) & (tone < j + 1), j + 1, tone)
    return tone


if __name__ == '__main__':
    a = sys.argv[1:]
    img = np.array(Image.open(a[0]).convert('RGB'))
    line = [float(v) for v in a[2].split(',')]
    n, w, h = int(a[3]), float(a[4]), float(a[5])
    f, F = (int(v) for v in (a[6] if len(a) > 6 else '0/12').split('/'))
    seed = int(a[7]) if len(a) > 7 else 5
    tn = flames(img.shape[1], img.shape[0], line, n, w, h, f / F, seed)
    on = tn > 0
    img[on] = RAMP[tn[on]]
    Image.fromarray(img).save(a[1])
    print('flame px', int(on.sum()))
