"""The Hollow Hood's skull projectile (take 2): a small hand-pixelled soul skull in profile, facing right, with a
flickering flame mane, chomping as it flies; plus an impact burst. The game spawns it at the cast's `emit` point on
the cast's hit frame and moves it itself, like the archers' arrows.

  fly    6 frames, loop: the jaw chomps closed / half / wide, the mane flickers
  impact 6 frames: flash, the skull cracks into shards that fly apart, sparks, gone

usage: python scenes/necro_skull_projectile.py <out dir>"""
import sys, os, math, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image
from pixel.drawn import Sprite
from scenes.necro3 import PAL, FL, STYLE

PW, PH = 44, 30            # frame size
PX, PY = 30, 14            # the pivot: the centre of the skull, which is the projectile's position
KEY = {'1': ('glow_soul', 1), '2': ('glow_soul', 2), '3': ('glow_soul', 3), '4': ('glow_soul', 4), '5': ('glow_soul', 5),
       'v': ('void', 0), 'w': ('glow_soul', 5), 'e': ('glow_soul', 5)}
CRAN = ["....3344444....",
        "..33444444554..",
        ".3444444445554.",
        "334444444vv544.",
        "3444444444vvvv4",
        "3344444444vevv4",
        "2334444443vvv44",
        "22334444333344v",
        ".2223333443444."]
BOT = [["..22223w4w4w4w.",          # jaw closed
        "....22w3w3w3w..",
        ".....2223333...",
        "...............",
        "..............."],
       ["..22223w4w4w4w.",          # half open
        "....22vvvvvvvv.",
        ".....2w3w3w3v..",
        "......22333....",
        "..............."],
       ["..22223w4w4w4w.",          # wide
        "....22vvvvvvvvv",
        "....22vvvvvvvv.",
        ".....23w3w3w3..",
        "......22233...."]]
SW, SH = 15, 14


def skull_tpl(S, c, jaw):
    """the skull with its top-left corner at c"""
    S.tpl(CRAN + BOT[jaw], c, KEY, outline=False)


def mane(S, c, t, seed=0, k=1.0):
    """soul flame streaming back from the skull: five tongues whose lengths flicker with t (0-1, loops)"""
    x, y = c; rng = np.random.default_rng(seed)
    for j in range(5):
        oy = (j - 2) * 2.3; ph = rng.uniform(0, 6.28)
        L = k * (9 + 5 * rng.random() + 3 * math.sin(2 * math.pi * t * (1 + j % 2) + ph))
        tip = (x - 3 - L, y + oy * 1.25 + 1.2 * math.sin(2 * math.pi * t + ph))
        S.poly([(x + 1, y + oy * 0.6 - 1.6), (x - 2 - L * 0.45, y + oy - 1.4), tip, (x - 2 - L * 0.5, y + oy + 1.4), (x + 1, y + oy * 0.6 + 1.6)],
               'glow_soul', 1 + (j % 2), **FL)
        S.stroke([(x, y + oy * 0.6), (x - 2 - L * 0.55, y + oy)], 0.9, 'glow_soul', 2 + (j % 2), **FL)
    for j in range(4):                                         # loose sparks shed off the tips
        u = (t + j / 4 + rng.random() * 0.1) % 1
        S.pix([(x - 8 - 14 * u, y + rng.uniform(-6, 6))], 'glow_soul', 3 if u < 0.5 else 2, outline=False)


def fly_frame(i, n=6):
    t = i / n; jaw = (0, 1, 2, 2, 1, 0)[i % 6]
    S = Sprite(PW - 2, PH - 2, PAL, light=(-0.35, -1.0))
    sx, sy = PX - 1 - SW // 2, PY - 1 - 6                     # draw coordinates are frame px - 1 (render pads 1)
    mane(S, (sx + 2, sy + 6), t, seed=11)
    skull_tpl(S, (sx, sy), jaw)
    return S.render(**STYLE)


def _layer():
    return Sprite(PW - 2, PH - 2, PAL, light=(-0.35, -1.0))


def impact_frames():
    """flash, crack, shards fly apart and fade, sparks"""
    from scenes.necro_anim2 import dither, stack, sparks, ring
    out = []
    sx, sy = PX - 1 - SW // 2, PY - 1 - 6
    S = _layer(); skull_tpl(S, (sx, sy), 2); base, bem = S.render(**STYLE)
    a = np.array(base); e = np.array(bem)
    yy, xx = np.indices(a.shape[:2]); cx, cy = PX, PY
    # five shards: wedges about the centre, cut at uneven angles, so the cracks run diagonally
    ang = np.arctan2(yy - cy + 0.5, xx - cx + 0.5)
    cuts = [-2.6, -1.35, -0.2, 0.95, 2.05]
    wedge = np.digitize(ang, cuts) % 5
    rng = np.random.default_rng(5)
    dirs = []
    for k in range(5):
        a0 = cuts[k]; a1 = cuts[(k + 1) % 5] + (2 * math.pi if k == 4 else 0); am = (a0 + a1) / 2
        dirs.append((math.cos(am), math.sin(am)))
    for i in range(6):
        F = _layer(); B = _layer(); layers = []
        if i == 0:                                              # flash: the bone goes white-hot, the eye stays dark
            w = a.copy(); m = (w[..., 3] > 0) & (w[..., :3].sum(-1) > 60); w[m, :3] = (216, 255, 248)
            layers.append((Image.fromarray(w), Image.fromarray(w[..., :3]), (0, 0)))
            ring(F, (cx - 1, cy - 1), 9, 8, tone=5, w=1.0)
            sparks(F, (cx - 1, cy - 1), 8, 9, 299, tones=(4, 5))
        else:
            d = [0, 2.5, 5.5, 8.5, 11, 13][i]; fall = [0, 0, 1, 2.5, 4.5, 7][i]
            for k in range(5):
                m = (wedge == k) & (a[..., 3] > 0)
                dx, dy = dirs[k]; ox = int(round(dx * d)); oy = int(round(dy * d * 0.8 + fall))
                w = np.zeros_like(a); ee = np.zeros_like(e); w[m] = a[m]; ee[m] = e[m]
                if i >= 3:                                      # the shards burn down: darker each frame
                    dim = [1, 1, 1, 0.8, 0.6, 0.45][i]; w[m, :3] = (w[m, :3] * dim).astype(np.uint8); ee[m] = (ee[m] * dim).astype(np.uint8)
                w = np.roll(np.roll(w, ox, 1), oy, 0); ee = np.roll(np.roll(ee, ox, 1), oy, 0)
                img, em = Image.fromarray(w), Image.fromarray(ee)
                if i >= 3: img, em = dither(img, em, [1, 1, 1, 0.7, 0.42, 0.18][i])
                layers.append((img, em, (0, 0)))
            if i <= 2: ring(B, (cx - 1, cy - 1), 9 + 4 * i, 8 + 3.5 * i, tone=4 - i, w=0.8)
            sparks(F, (cx - 1, cy - 1), [0, 14, 12, 9, 6, 3][i], 6 + 3 * i, 300 + i, tones=((3, 4, 5), (2, 3, 4), (2, 3), (1, 2), (1, 2))[i - 1])
        img = Image.new('RGBA', (PW, PH)); emi = np.zeros((PH, PW, 3), np.uint8)
        for li, le, _ in [(B.render(**STYLE) + ((0, 0),))[0:3]] + layers + [(F.render(**STYLE) + ((0, 0),))[0:3]]:
            img.alpha_composite(li); la = np.array(li)[..., 3] > 0; emi[la] = np.array(le.convert('RGB'))[la]
        out.append((img, Image.fromarray(emi)))
    return out


def frames():
    return [fly_frame(i) for i in range(6)], impact_frames()


def save(out):
    os.makedirs(out, exist_ok=True)
    fly, imp = frames(); cols = max(len(fly), len(imp))
    sheet = Image.new('RGBA', (PW * cols, PH * 2)); esh = Image.new('RGB', (PW * cols, PH * 2))
    for r, row in enumerate((fly, imp)):
        for c, (im, em) in enumerate(row):
            sheet.alpha_composite(im, (c * PW, r * PH)); esh.paste(em.convert('RGB'), (c * PW, r * PH))
    sheet.save(f'{out}/necro_skull_projectile.png'); esh.save(f'{out}/necro_skull_projectile_e.png')
    meta = dict(w=PW, h=PH, pivot=[PX, PY], facing='right',
                states=dict(fly=dict(row=0, frames=len(fly), fps=12, loop=True),
                            impact=dict(row=1, frames=len(imp), fps=14, loop=False)))
    json.dump(meta, open(f'{out}/necro_skull_projectile.json', 'w'), indent=1)
    return fly, imp


if __name__ == '__main__':
    save(sys.argv[1])
