"""Images for the stage pipeline presentation, after the converter: the far field redrawn, the gate fix spliced in,
the glow map, the crypt with its shadow, jade glow and portal, and the game's glows (moon and bloom) laid over it the
way the game adds them. All at the backdrop's 1040x480; the glows are an approximation of the game's own drawing.
usage: python3 tools/present/stage_layers.py <v1 drawn final.png> <v2 package dir> <out dir>"""
import sys, os, json
import numpy as np
from PIL import Image, ImageFilter

V1, PKG, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
L = lambda p: Image.open(p).convert('RGBA')

Image.open(V1).convert('RGB').save(f'{OUT}/drawn.png')
bg = L(f'{PKG}/bg_frost.png'); bg.convert('RGB').save(f'{OUT}/gatefix.png')
em = L(f'{PKG}/bg_frost_e.png'); em.convert('RGB').save(f'{OUT}/emissive.png')

# the crypt: its shadow (normal alpha), its jade light (added), the portal's first frame, then the sprite itself
cx, ct = -140 + 260, 170
im = bg.copy(); im.alpha_composite(L(f'{PKG}/crypt_shadow.png'))
a = np.array(im).astype(np.float32); g = np.array(L(f'{PKG}/crypt_glow.png')).astype(np.float32)
a[..., :3] = np.minimum(255, a[..., :3] + g[..., :3] * g[..., 3:4] / 255); im = Image.fromarray(a.astype(np.uint8))
pj = json.load(open(f'{PKG}/crypt/portal.json')); portal = L(f'{PKG}/crypt/portal.png').crop((0, 0, pj['w'], pj['h']))
im.alpha_composite(portal, (cx + pj['x'], ct + pj['y'])); im.alpha_composite(L(f'{PKG}/crypt/crypt.png'), (cx, ct))
im.convert('RGB').save(f'{OUT}/crypt.png')

# the game's glows: the emissive map bloomed and added, and a soft breathing glow round the moon
cem = Image.new('RGBA', bg.size, (0, 0, 0, 255)); cem.alpha_composite(em)
ce = L(f'{PKG}/crypt/crypt_e.png') if os.path.exists(f'{PKG}/crypt/crypt_e.png') else None
if ce: cem.alpha_composite(ce, (cx, ct))
e = np.array(cem.convert('RGB')).astype(np.float32)
bloom = np.array(Image.fromarray(e.astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))).astype(np.float32)
m = json.load(open(f'{PKG}/moon.json')); H, W = e.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]
d = np.hypot(xx - m['x'], yy - m['y']); col = np.array([int(m['glow'][i:i + 2], 16) for i in (1, 3, 5)], np.float32)
glow = np.clip(1 - (d - m['r']) / (m['r'] * 5), 0, 1) ** 2.2 * (d > m['r'] - 1) * 0.55
out = np.array(im.convert('RGB')).astype(np.float32) + 0.35 * e + 0.9 * bloom + glow[..., None] * col
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(f'{OUT}/glows.png')
print('saved drawn, gatefix, emissive, crypt, glows')
