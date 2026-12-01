"""The crypt's own shadow and jade glow on a stage, as layers the game draws with the crypt sprite (so they move with
it), plus a baked preview. From two renders of the same stage: without the crypt (the backdrop's own EXR) and with the
crypt invisible to the camera but casting shadow and light (tools/crypt_option5.py bg).
The rest of the backdrop is untouched: only the pixels the crypt darkens or lights change.

usage: crypt_shadow_layer.py <D.npz without crypt> <D.npz with crypt> <backdrop.png> <outdir> [box x,top,w,h] [rendered region x,y,w,h]
writes crypt_shadow.png (RGBA, black, drawn under the crypt: alpha = how much light the crypt blocks),
       crypt_glow.png (RGBA additive jade light on the ground), backdrop_baked.png (preview), layers.json"""
import sys, os, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

B4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def main():
    d0, d1, bgp, out = sys.argv[1:5]
    box = [int(v) for v in sys.argv[5].split(',')] if len(sys.argv) > 5 else [-64, 170, 210, 300]
    os.makedirs(out, exist_ok=True)
    A = np.load(d0)['combined'][..., :3].astype(np.float32); B = np.load(d1)['combined'][..., :3].astype(np.float32)
    H, W = A.shape[:2]
    region = [int(v) for v in sys.argv[6].split(',')] if len(sys.argv) > 6 else [0, 0, W, H]   # the part B rendered
    inside = np.zeros((H, W), bool); rx, ry, rw, rh = region
    inside[max(0, ry) + 1:ry + rh - 1, max(0, rx) + 1:rx + rw - 1] = True
    B = np.where(inside[..., None], B, A)
    la = A.mean(-1); lb = B.mean(-1)
    # shadow: light the crypt takes away (ratio of luminance, smoothed to kill render noise)
    r = ndi.gaussian_filter(lb, 0.8) / np.maximum(ndi.gaussian_filter(la, 0.8), 1e-4)
    shade = np.clip(1 - r, 0, 1); shade[shade < 0.12] = 0
    # glow: light the crypt adds (its jade door and windows), kept as colour
    add = np.clip(B - A, 0, None); add = np.stack([ndi.gaussian_filter(add[..., c], 0.8) for c in range(3)], -1)
    ga = add.max(-1); ga[ga < 0.01] = 0
    # pixel-art steps: three shadow strengths, a few glow strengths with ordered dither at the edges
    bay = np.tile(B4, (H // 4 + 1, W // 4 + 1))[:H, :W]
    sq = np.floor(np.clip(shade / 0.5, 0, 1) * 3 + (bay - 0.5) * 0.8 + 0.5) / 3 * 0.5      # alpha 0, .17, .33, .5
    sq[shade == 0] = 0
    gnorm = np.clip(ga / max(np.quantile(ga[ga > 0], 0.98), 1e-4), 0, 1) if (ga > 0).any() else ga
    gq = np.floor(gnorm * 4 + (bay - 0.5) * 0.5 + 0.5) / 4; gq[(ga == 0) | (gnorm < 0.14)] = 0
    hue = add / np.maximum(add.max(-1, keepdims=True), 1e-5)
    jade = np.array([0.24, 1.0, 0.75])
    gcol = np.where((ga > 0)[..., None], hue * 0.5 + jade * 0.5, 0)
    shadow = np.zeros((H, W, 4), np.uint8); shadow[..., 3] = (sq * 255).astype(np.uint8)
    shadow[..., :3] = np.array([10, 12, 26], np.uint8)
    glow = np.zeros((H, W, 4), np.uint8); glow[..., :3] = (np.clip(gcol, 0, 1) * 255).astype(np.uint8); glow[..., 3] = (gq * 200).astype(np.uint8)
    Image.fromarray(shadow).save(f'{out}/crypt_shadow.png'); Image.fromarray(glow).save(f'{out}/crypt_glow.png')
    bg = np.asarray(Image.open(bgp).convert('RGB'), np.float32) / 255
    baked = bg * (1 - sq[..., None]) + shadow[..., :3] / 255 * sq[..., None]
    baked = 1 - (1 - baked) * (1 - glow[..., :3] / 255 * glow[..., 3:4] / 255 * 0.8)          # screen blend
    Image.fromarray((np.clip(baked, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{out}/backdrop_baked.png')
    ys, xs = np.nonzero((sq > 0) | (gq > 0))
    json.dump(dict(note='Full-frame layers in backdrop pixels. Draw crypt_shadow (normal alpha) and crypt_glow (screen or add) '
                        'after the backdrop and before the crypt sprite. They are tied to the crypt placement '
                        f'(sprite box x {box[0]}, top {box[1]}): offset them with the crypt if it moves.',
                   bbox=[int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1] if len(xs) else None,
                   shadow_px=int((sq > 0).sum()), glow_px=int((gq > 0).sum())), open(f'{out}/layers.json', 'w'), indent=1)
    print('shadow px', int((sq > 0).sum()), 'glow px', int((gq > 0).sum()))


main()
