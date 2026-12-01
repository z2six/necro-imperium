"""The production mix chosen on the hybrid sheet: the 3D pipeline foreground with a drawn backdrop, i.e. the sky, the
mountains and the valley redrawn with the game's original painters (art/core.py, art/scene.py), each layer cut and
shaped by the 3D passes so it sits exactly where the 3D geometry is.
  sky      old stepped Bayer gradient, pixel stars, moonlit banded clouds, the flat moon at the 3D moon's pixel
           (the 3D moonlight is aimed from that same pixel, so the shadows agree with it)
  mountains flat ridge layers by depth, snow / rock / shade tones from the 3D, lit top edges on real silhouettes
  valley    receding ridge layers along the 3D depth contours, each with an old pine_line on its crest, hazier with
           distance (so the far forest reads as painted rows of pines, not as render noise)
The moon's glow is not painted: it goes to the emissive map (and the preview adds it as a smooth FX glow), so the game
can draw it as a live effect. No god rays.

usage: NI3D_OLDART=<game art dir> drawn_backdrop.py <pipeline dir> <name> <outdir>
writes <outdir>/<name>.png, <name>_e.png, <name>_preview.png (with the FX moon glow), moon.json"""
import sys, os, math, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from tools import hybrid as HY
OS, OC = HY.OS, HY.OC


def drawn_valley(sc, out, bands=4, haze=(0.08, 0.42), fogc=None, seed=40):
    W, H = HY.W, HY.H
    far = sc.far; dep = sc.D['depth']; back = sc.sky | sc.moon | sc.mtn | sc.far
    q = np.quantile(dep[far], np.linspace(0, 1, bands + 1)[1:-1]); band = np.digitize(dep, q)
    band = HY.majority(band, far, 2, 2)
    fogc = np.asarray(fogc if fogc is not None else sc.sky_bot, np.float32)
    cols = []
    for b in range(bands):
        mb = far & (band == b)
        c = np.median(sc.img[mb], 0) if mb.sum() > 20 else np.median(sc.img[far], 0)
        k = haze[0] + (haze[1] - haze[0]) * b / max(1, bands - 1)
        cols.append(c * (1 - k) + fogc * k)
    rows = np.arange(H)[:, None]
    bottom = np.where(far.any(0), H - 1 - np.argmax(far[::-1], 0), -1)          # lowest far-zone row per column
    canvas = out.copy()
    for b in range(bands - 1, -1, -1):                                            # far to near
        R = far & (band <= b)
        has = R.any(0)
        top = np.where(has, np.argmax(R, 0), H).astype(float)
        top = ndi.median_filter(top, 9, mode='nearest'); top = ndi.gaussian_filter1d(top, 1.2, mode='nearest')
        top = np.round(top).astype(int)
        fill = (rows >= top[None]) & (rows <= bottom[None]) & far
        canvas[fill] = cols[b]
        edge = fill & (rows == top[None])
        canvas[edge] = np.clip(cols[b] * 1.12 + 10, 0, 255)
        # a row of the old pines along the crest; nearer rows have taller trees
        wd = OS.World(W, H, 1)
        near = 1 - b / max(1, bands - 1)
        OS.pine_line(wd, top - 0, HY.hexs(cols[b] * 0.82), seed=seed + b, density=0.18 + 0.16 * near,
                     hmin=int(4 + 5 * near), hmax=int(8 + 10 * near), lit=.1)
        pm = (wd.a > 0) & back & (rows <= bottom[None] + 0)
        canvas[pm] = wd.rgb[pm]
    out[back] = canvas[back]        # the far rows, and the tips of the farthest pines against the mountains


def moon_glow(sc, img, k=1.0):
    """the FX glow for previews (the game draws its own): smooth, unquantized, centred on the drawn moon"""
    cx, cy, r = sc.moon_c
    yy, xx = np.mgrid[0:HY.H, 0:HY.W].astype(np.float32)
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    g = np.exp(-((d - r) / (r * 1.6)).clip(0) ** 2) * 0.55 + np.exp(-(d - r).clip(0) / (r * 4.5)) * 0.35
    col = np.array([0.72, 0.80, 1.0]) * 255
    return np.clip(img + g[..., None] * col * k * 0.45, 0, 255)


def build(d, name, out_dir):
    sc = HY.Scene(d, name)
    out = sc.img.copy(); em = sc.em.copy()
    fogc = sc.sky_bot * 1.1 + 10
    sc.old_sky(out, em, clouds=True, aurora=False)
    sc.flat_layers(out, sc.mtn, bands=4, tones=3, haze=(0.0, 0.3), fog=fogc)
    drawn_valley(sc, out, bands=4, fogc=fogc)
    back = sc.sky | sc.moon | sc.mtn | sc.far
    hz = sc.hz
    sc.old_fog(out, [(hz - 4, 10, HY.hexs(fogc), .35, 1), (int(np.nonzero(sc.far.any(1))[0].max()) - 6, 26, HY.hexs(fogc * .95), .3, 2)], zone=back)
    sc.posterize(out, back & ~sc.sky & ~sc.moon)
    # the moon to the emissive map, so the game's bloom / glow effect picks it up
    cx, cy, r = sc.moon_c
    em[sc.moon] = np.maximum(em[sc.moon], out[sc.moon] * 0.9)
    img = np.clip(out, 0, 255).astype(np.uint8)
    os.makedirs(out_dir, exist_ok=True)
    Image.fromarray(img).save(f'{out_dir}/{name}.png'); Image.fromarray(np.clip(em, 0, 255).astype(np.uint8)).save(f'{out_dir}/{name}_e.png')
    Image.fromarray(moon_glow(sc, out).astype(np.uint8)).save(f'{out_dir}/{name}_preview.png')
    json.dump(dict(x=round(cx, 1), y=round(cy, 1), r=round(r, 1), glow='#b8ccff',
                   note='moon disc centre and radius in backdrop pixels; draw a soft additive glow here (slow breathing)'),
              open(f'{out_dir}/moon.json', 'w'), indent=1)
    return img


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2], sys.argv[3]); print('done')
