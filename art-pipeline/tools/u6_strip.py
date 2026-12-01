"""quick review strip for units6: raw render and sprite (3x) per direction for some units.
usage: python tools/u6_strip.py <out.png> <unit>[:<dir>,<dir>] ..."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image
from pixel import exr
BG = np.array([0.23, 0.25, 0.3]); DIRS = ['toybox', 'gothic', 'snes', '8bit', 'hd2d', 'ink']
rows = []
for arg in sys.argv[2:]:
    u, _, ds = arg.partition(':'); ds = ds.split(',') if ds else DIRS
    tiles = []
    for d in ds:
        p = f'out/units6/{u}_{d}'
        c = exr.load(p + '.exr')['combined']; a = c[..., 3:4]
        rgb = np.clip(c[..., :3] ** (1 / 2.2), 0, 1) * a + (1 - a) * BG
        sp = Image.open(p + '.png').convert('RGBA'); bb = sp.getbbox()
        bg = Image.new('RGBA', sp.size, tuple(int(v * 255) for v in BG) + (255,)); bg.alpha_composite(sp)
        sp3 = bg.crop(bb).convert('RGB'); sp3 = sp3.resize((sp3.width * 3, sp3.height * 3), Image.NEAREST)
        raw = Image.fromarray((rgb * 255).astype(np.uint8)); s = raw.width / sp.width
        raw = raw.crop((int(bb[0] * s), int(bb[1] * s), int(bb[2] * s), int(bb[3] * s))).resize(sp3.size)
        t = Image.new('RGB', (sp3.width * 2 + 6, sp3.height), (20, 20, 24)); t.paste(raw, (0, 0)); t.paste(sp3, (sp3.width + 6, 0))
        tiles.append(t)
    H = max(t.height for t in tiles); W = sum(t.width + 10 for t in tiles)
    r = Image.new('RGB', (W, H), (20, 20, 24)); x = 0
    for t in tiles: r.paste(t, (x, H - t.height)); x += t.width + 10
    rows.append(r)
W = max(r.width for r in rows); H = sum(r.height + 10 for r in rows)
out = Image.new('RGB', (W, H), (20, 20, 24)); y = 0
for r in rows: out.paste(r, (0, y)); y += r.height + 10
out.save(sys.argv[1]); print(out.size)
