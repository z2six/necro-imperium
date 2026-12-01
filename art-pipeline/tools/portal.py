"""Animated jade portal for the crypt door: a looping pixel-art frame strip that fills the hole the sprite converter
cut out of the crypt (crypt_hole.png / crypt_hole.json). Procedural, no external assets.

Look: a swirling vortex with a bright core low in the doorway, spiral arms turning inward, a pulsing inner rim along
the door edge, and motes spiralling into the core. Colours come from one jade ramp, with ordered dither between steps.

usage: python tools/portal.py <hole.png> <hole.json> <out_prefix> [frames] [fps]
writes <prefix>.png (RGBA strip, frames side by side), <prefix>_e.png (emissive strip), <prefix>.json (layout)"""
import sys, json, math
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

RAMP = ['#03120d', '#06301f', '#0b5a41', '#13906a', '#22c992', '#5effc8', '#b6ffe6', '#f2fffb']
B4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def hexs(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def frames(mask, n=12, seed=7, arms=3, twist=7.0, core=(0.5, 0.62)):
    H, W = mask.shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ys, xs = np.nonzero(mask)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    cx = x0 + (x1 - x0) * core[0]; cy = y0 + (y1 - y0) * core[1]
    sx = max((x1 - x0) / 2, 1); sy = max((y1 - y0) / 2, 1)
    u = (xx - cx) / sx; v = (yy - cy) / sy
    r = np.sqrt(u * u + v * v); th = np.arctan2(v, u)
    dist = ndi.distance_transform_edt(mask)                       # px from the door edge
    rg = np.random.default_rng(seed)
    ramp = np.stack([hexs(h) for h in RAMP])
    out = []
    # motes: start on the rim, spiral into the core over one loop, each with its own phase
    motes = [(rg.uniform(0, 2 * np.pi), rg.uniform(0, 1)) for _ in range(8)]
    for i in range(n):
        t = i / n
        arm = 0.5 + 0.5 * np.sin(arms * th - twist * np.sqrt(r) + 2 * np.pi * t)
        arm2 = 0.5 + 0.5 * np.sin((arms + 2) * th + twist * 0.6 * r - 2 * np.pi * 2 * t + 1.3)
        glow = np.clip(1 - r, 0, 1) ** 1.3
        f = 0.30 + 0.58 * glow + 0.32 * arm * np.clip(1.15 - r * 0.6, 0, 1) + 0.12 * arm2 * np.clip(1 - r, 0, 1)
        f *= 0.78 + 0.22 * np.clip((dist - 1) / 2.5, 0, 1)                 # deep shadow just inside the frame...
        rim = (dist <= 1.01) & mask
        f = np.where(rim, 0.62 + 0.16 * np.sin(2 * np.pi * t + th * 2), f)  # ...and a thin pulsing rim line on the edge
        f = np.clip(f, 0, 1) * (len(RAMP) - 1.001)
        lo = np.floor(f); fr = f - lo
        th_ = np.tile(B4, (H // 4 + 1, W // 4 + 1))[:H, :W]
        lvl = np.where(fr > th_ * 0.9 + 0.05, lo + 1, lo).astype(int)
        lvl = np.clip(lvl, 0, len(RAMP) - 1)
        rgb = ramp[lvl]
        for a0, ph in motes:
            p = (t + ph) % 1.0
            rr = 1.05 * (1 - p); aa = a0 + 5.0 * p
            mx, my = int(round(cx + np.cos(aa) * rr * sx)), int(round(cy + np.sin(aa) * rr * sy))
            if 0 <= my < H and 0 <= mx < W and mask[my, mx] and dist[my, mx] > 1:
                rgb[my, mx] = ramp[-1] if p > 0.3 else ramp[-2]
        alpha = mask.astype(np.float32)
        out.append(np.dstack([rgb, alpha]))
    return out


def main(hole_png, hole_json, prefix, n=12, fps=10):
    full = np.asarray(Image.open(hole_png)) > 127
    hb = json.load(open(hole_json))
    x, y, w, h = hb['x'], hb['y'], hb['w'], hb['h']
    mask = full[y:y + h, x:x + w]
    fr = frames(mask, n)
    strip = np.concatenate(fr, 1)
    rgba = (np.clip(strip, 0, 1) * 255 + .5).astype(np.uint8)
    Image.fromarray(rgba, 'RGBA').save(prefix + '.png')
    e = rgba.copy(); e[..., :3] = (e[..., :3].astype(np.float32) * (e[..., 3:4] / 255)).astype(np.uint8)
    Image.fromarray(e[..., :3]).save(prefix + '_e.png')
    json.dump(dict(frames=n, fps=fps, w=w, h=h, x=x, y=y,
                   note='frame k is at strip x = k*w. Draw it at (cryptX + x, cryptBase - 170 + y) under the crypt sprite; '
                        'add the _e strip to the emissive buffer at the same place.'), open(prefix + '.json', 'w'), indent=1)
    return fr, (x, y, w, h)


if __name__ == '__main__':
    a = sys.argv[1:]
    main(a[0], a[1], a[2], int(a[3]) if len(a) > 3 else 12, int(a[4]) if len(a) > 4 else 10)
