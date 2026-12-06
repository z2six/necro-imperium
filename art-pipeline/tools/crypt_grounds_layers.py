"""Convert the crypt grounds pieces (scenes/crypt_grounds3d.py) into game sprites and scene layers.

Each piece: pixel/sprite.py with the crypt's settings ({"exposure": 2.0}), the crypt (object 1, a holdout) cut away,
then its moon shadow from the shadow-catcher render, in the crypt shadow's own three steps (#0a0c1a at alpha 42, 85,
127), joined under it. Writes <out>/<id>.png (layer: sprite + shadow, cropped), <id>_e.png (emissive, same frame),
<id>_sprite.png (the sprite alone) and layers.json (each layer's x, y in backdrop pixels).
usage: python tools/crypt_grounds_layers.py <render dir> <out dir>"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image
from pixel import sprite

SH_COL = (10, 12, 26)


def main(src, out):
    os.makedirs(out, exist_ok=True); os.makedirs(os.path.join(out, 'work'), exist_ok=True)
    man = json.load(open(os.path.join(src, 'manifest.json')))
    res = {}
    for pid, m in man.items():
        if 'box' not in m: continue
        bx0, by0, bx1, by1 = m['box']; sb = m['sbox']
        rgba, e = sprite.convert(os.path.join(src, pid + '.exr'), 4, os.path.join(out, 'work', pid), {'exposure': 2.0, 'drop_obj': 1})
        H, W = sb[3] - sb[1], sb[2] - sb[0]
        lay = np.zeros((H, W, 4), np.uint8); em = np.zeros((H, W, 3), np.uint8)
        sh = np.asarray(Image.open(os.path.join(src, pid + '_sh.png')).convert('RGBA')).astype(np.float32) / 255
        sa = np.zeros((H * 4, W * 4), np.float32); hh, ww = min(H * 4, sh.shape[0]), min(W * 4, sh.shape[1])
        sa[:hh, :ww] = sh[:hh, :ww, 3]          # Blender's border can come out a row short
        a = sa.reshape(H, 4, W, 4).mean(axis=(1, 3))
        lvl = np.where(a < 0.12, 0, np.where(a < 0.3, 42, np.where(a < 0.55, 85, 127))).astype(np.uint8)
        lay[..., :3] = SH_COL; lay[..., 3] = lvl
        h, w = min(rgba.shape[0], H), min(rgba.shape[1], W); rgba = rgba[:h, :w]; e = e[:h, :w]
        print(pid, 'sprite', rgba.shape[:2], 'box', (by1 - by0, bx1 - bx0))
        on = rgba[..., 3] > 0
        sub = lay[:h, :w]; sub[on] = rgba[on]; sube = em[:h, :w]; sube[on] = e[on]
        ys, xs = np.nonzero(lay[..., 3])
        if not on.any(): print(pid, 'EMPTY: hidden or off frame'); continue
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        Image.fromarray(lay[y0:y1, x0:x1], 'RGBA').save(os.path.join(out, pid + '.png'))
        Image.fromarray(em[y0:y1, x0:x1]).save(os.path.join(out, pid + '_e.png'))
        ys2, xs2 = np.nonzero(on)
        Image.fromarray(rgba[ys2.min():ys2.max() + 1, xs2.min():xs2.max() + 1], 'RGBA').save(os.path.join(out, pid + '_sprite.png'))
        res[pid] = dict(x=int(sb[0] + x0), y=int(sb[1] + y0), w=int(x1 - x0), h=int(y1 - y0), kind=m['kind'],
                        sprite=dict(x=int(bx0 + xs2.min()), y=int(by0 + ys2.min()), w=int(xs2.max() - xs2.min() + 1), h=int(ys2.max() - ys2.min() + 1)))
        print(pid, res[pid])
    json.dump(res, open(os.path.join(out, 'layers.json'), 'w'), indent=1)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
