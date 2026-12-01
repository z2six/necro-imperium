"""Splice a re-rendered region of the stage (tools/fx/fix_gate.py) into the backdrop, keeping every other pixel identical.

A fresh render of the region has its own sampling noise everywhere (about 2% per pixel), so it is not pasted whole:
- pixels inside the edit boxes whose object/material changed (the removed lantern post, the new door leaf) take the
  new render's passes outright; their posterized albedo is snapped to the nearest tone the stage already uses for
  that material, so they come out in the backdrop's own colours
- elsewhere the lighting change (the light and the shadow that went with the removed post and passage light) is
  taken as a smoothed difference, region_smooth(new) - region_smooth(old), applied on top of the old passes, and
  only where it is coherent (over 4% and part of an area of 20+ px); the old pixels keep their old noise
Then the strip around the region is restyled with the stage's palette lock (stylise_fx) and the changed pixels are
written into conv/final.png, drawn/final.png (only where drawn == conv, i.e. outside the redrawn far zone) and the
emissive maps.
usage: splice_region.py <old fg dir> <old fx data dir> <new region D.npz | exr> x0,y0,x1,y1 <new fg dir>"""
import sys, os, json, pickle, shutil, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'tools', 'fx'))
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from pixel.convert import id_downsample, to_oklab, srgb_enc, lum
from pixel.emissive import emissive_map
import pools, stylise_fx as SF

FG, FXD, SRC, BOX, OUT = sys.argv[1:6]
x0, y0, x1, y1 = map(int, BOX.split(','))
S = 4
# where the scene was edited, in backdrop px (from the key-change components of the region render)
EDITS = [(699, 336, 714, 373),     # lantern post in front of the left gate torch (removed)
         (713, 311, 760, 372)]     # the gatehouse arch (a stray slab of wall core and the gap beside it -> double door)
LIGHT_PASSES = ('combined', 'diff_dir', 'diff_ind', 'gloss_dir', 'gloss_ind', 'lg_moon', 'lg_sky', 'lg_warm')

t0 = time.time()
D = dict(np.load(f'{FG}/conv/D.npz'))
conv = np.array(Image.open(f'{FG}/conv/final.png').convert('RGB'))
drawn = np.array(Image.open(f'{FG}/drawn/final.png').convert('RGB'))
conv_e = np.array(Image.open(f'{FG}/conv/final_e.png'))
drawn_e = np.array(Image.open(f'{FG}/drawn/final_e.png'))
lock = pickle.load(open(f'{FXD}/pal_lock.pkl', 'rb'))
AQ = np.load(f'{FXD}/aq_lock.npy')
if SRC.endswith('.npz'): Dc = dict(np.load(SRC))
else:
    from pixel import exr
    Dc = id_downsample(exr.load(SRC), S)
H, W = D['key'].shape
assert Dc['key'].shape == (y1 - y0, x1 - x0), Dc['key'].shape
sl = (slice(y0, y1), slice(x0, x1))
ko = D['key'][sl]

# 1. geometry edits
edit = np.zeros(ko.shape, bool)
for a, b, c_, d in EDITS: edit[b - y0:d - y0, a - x0:c_ - x0] = True
# new geometry, plus the pixels the removed lantern glass used to bleed its glow into (the pixel filter spreads
# emission into its neighbours), and a 1px ring so the edit's edges come from one render
K = ((Dc['key'] != ko) | (np.abs(lum(Dc['emit']) - lum(D['emit'][sl])) > 0.02)) & edit
K = ndi.binary_dilation(K, iterations=1) & edit
print('geometry pixels', int(K.sum()))

# 2. coherent lighting change, on pixels whose object did not change
same = Dc['key'] == ko
rs_o = pools.region_smooth(D['combined'][sl] * same[..., None], np.where(same, ko, 0), 2.0)
rs_n = pools.region_smooth(Dc['combined'] * same[..., None], np.where(same, ko, 0), 2.0)
rel = (lum(rs_n) - lum(rs_o)) / np.maximum(lum(rs_o), 1e-3)
L = same & (np.abs(rel) > 0.04)
lab, n = ndi.label(L, np.ones((3, 3)))
if n:
    sz = ndi.sum(np.ones_like(rel), lab, np.arange(1, n + 1))
    L = np.isin(lab, 1 + np.nonzero(sz >= 20)[0])
print('lighting pixels', int(L.sum()))

D2 = {k: (v.copy() if hasattr(v, 'ndim') else v) for k, v in D.items()}
for k in LIGHT_PASSES:
    if k not in D: continue
    so = pools.region_smooth(D[k][sl] * same[..., None], np.where(same, ko, 0), 2.0)
    sn = pools.region_smooth(Dc[k] * same[..., None], np.where(same, ko, 0), 2.0)
    v = D2[k][sl]
    v[L] = np.maximum(v[L] + (sn - so)[L], 0)
for k, v in Dc.items():
    if k in D2 and hasattr(D2[k], 'ndim') and D2[k].ndim >= 2:
        D2[k][sl][K] = v[K]

# 3. posterized albedo for the new geometry: the nearest tone the stage already has for that material
AQ2 = AQ.copy()
Aq_c = AQ2[sl]; Wt = np.array([2, 1, 1])
for m_ in np.unique(Dc['mat'][K]):
    sel = K & (Dc['mat'] == m_)
    tones = np.unique(AQ[(D['mat'] == m_) & (lum(D['diff_col']) > 0.01)].reshape(-1, 3), axis=0)
    if not len(tones):
        print('  material', m_, 'is new to the stage: raw albedo'); Aq_c[sel] = Dc['diff_col'][sel]; continue
    a = ((to_oklab(srgb_enc(Dc['diff_col'][sel]))[:, None] - to_oklab(srgb_enc(tones))[None]) ** 2 * Wt).sum(-1).argmin(1)
    Aq_c[sel] = tones[a]
    print('  material', m_, len(tones), 'tones,', int(sel.sum()), 'px')

# 4. restyle the strip with the lock
M = 16
sx0, sx1 = max(0, x0 - M), min(W, x1 + M)
cf = dict(SF.PRESETS['final']); cf['pal_lock'] = lock; cf['aq_lock'] = AQ2[:, sx0:sx1]; cf['col_off'] = sx0
img, _ = SF.stylise(SF.crop(D2, sx0, sx1), cf)
strip = (np.clip(img, 0, 1) * 255 + .5).astype(np.uint8)
new = strip[y0:y1, x0 - sx0:x1 - sx0]
chg = (new != conv[sl]).any(-1)
zone = ndi.binary_dilation(K | L, iterations=3)
print('restyled pixels changed', int(chg.sum()), 'of which outside the edits (+3px)', int((chg & ~zone).sum()))
# only changes that belong to the edit (a strip restyle is exact elsewhere; anything else would be a seam)
chg &= zone

conv2 = conv.copy(); conv2[sl][chg] = new[chg]
dz = (drawn[sl] == conv[sl]).all(-1)
drawn2 = drawn.copy(); drawn2[sl][chg & dz] = new[chg & dz]
print('drawn pixels changed', int((chg & dz).sum()), '(skipped in the redrawn far zone:', int((chg & ~dz).sum()), ')')
e = emissive_map(strip.astype(np.float32) / 255, SF.crop(D2, sx0, sx1))
e8 = (np.clip(e, 0, 1) * 255).astype(np.uint8)[y0:y1, x0 - sx0:x1 - sx0]
echg = chg | K
conv_e2 = conv_e.copy(); conv_e2[sl][echg] = e8[echg]
drawn_e2 = drawn_e.copy(); drawn_e2[sl][echg & dz] = e8[echg & dz]

os.makedirs(f'{OUT}/conv', exist_ok=True); os.makedirs(f'{OUT}/drawn', exist_ok=True)
np.savez_compressed(f'{OUT}/conv/D.npz', **D2)
Image.fromarray(conv2).save(f'{OUT}/conv/final.png'); Image.fromarray(conv_e2).save(f'{OUT}/conv/final_e.png')
Image.fromarray(drawn2).save(f'{OUT}/drawn/final.png'); Image.fromarray(drawn_e2).save(f'{OUT}/drawn/final_e.png')
for f in ('moon.json',):
    if os.path.exists(f'{FG}/drawn/{f}'): shutil.copy(f'{FG}/drawn/{f}', f'{OUT}/drawn/{f}')
shutil.copy(f'{FXD}/pal_lock.pkl', f'{OUT}/pal_lock.pkl'); np.save(f'{OUT}/aq_lock.npy', AQ2)
np.save(f'{OUT}/splice_mask.npy', np.pad(chg, ((y0, H - y1), (x0, W - x1))))
print('done', round(time.time() - t0, 1), 's')
