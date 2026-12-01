"""Side-by-side review of unit renders: the raw 3D render (supersampled) next to the pixel sprite at 4x.
usage: python tools/unit_review.py <out.png> <prefix> [<prefix> ...]   (prefix: path without .exr / .png)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image
from pixel import exr

BG = np.array([0.23, 0.25, 0.3])
tiles = []
for p in sys.argv[2:]:
    c = exr.load(p + '.exr')['combined']; a = c[..., 3:4]
    rgb = np.clip(c[..., :3] ** (1 / 2.2), 0, 1) * a + (1 - a) * BG
    raw = Image.fromarray((rgb * 255).astype(np.uint8))
    sp = Image.open(p + '.png').convert('RGBA'); bg = Image.new('RGBA', sp.size, tuple(int(v * 255) for v in BG) + (255,))
    bg.alpha_composite(sp); sp4 = bg.convert('RGB').resize((sp.width * 4, sp.height * 4), Image.NEAREST)
    raw = raw.resize(sp4.size)
    t = Image.new('RGB', (sp4.width * 2 + 8, sp4.height), (20, 20, 24)); t.paste(raw, (0, 0)); t.paste(sp4, (sp4.width + 8, 0))
    tiles.append(t)
W = sum(t.width for t in tiles) + 8 * (len(tiles) - 1); H = max(t.height for t in tiles)
out = Image.new('RGB', (W, H), (20, 20, 24)); x = 0
for t in tiles: out.paste(t, (x, 0)); x += t.width + 8
out.save(sys.argv[1]); print('saved', sys.argv[1], out.size)
