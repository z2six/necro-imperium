"""The Mausoleum hall's champion clip mask and preview (review 20261206-1303: a champion is clipped by the wall, never
drawn over it). Reads the render and the marks json from scenes/mausoleum_hall.py: each niche's opening outline
(`<niche>_poly`) becomes white in the clip mask; a champion sprite stands with its foot point on the niche's plinth
mark, centred on its idle frame's box, and only the part inside the mask shows (the game: draw the champion, then multiply its alpha by the mask, or
clip to the polygon). Writes `<name>_clip.png` and, given champion sheets, a preview with them placed.
usage: python tools/hall_clip.py <render.png> <marks.json> <out dir> [niche=sheet_base[@state] ...]"""
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw


def clip_mask(size, marks):
    im = Image.new('L', size, 0); dr = ImageDraw.Draw(im)
    for k, v in marks.items():
        if k.endswith('_poly'): dr.polygon([tuple(p) for p in v], fill=255)
    return im


def frame0(base, state='idle'):
    m = json.load(open(base + '.json')); sh = Image.open(base + '.png').convert('RGBA'); r = m['states'][state]['row']
    return sh.crop((0, r * m['h'], m['w'], (r + 1) * m['h'])), m['cx'], m['foot']


def main(render, marks_path, out, champs):
    os.makedirs(out, exist_ok=True)
    bg = Image.open(render).convert('RGBA'); mk = json.load(open(marks_path))
    mask = clip_mask(bg.size, mk); name = os.path.splitext(os.path.basename(render))[0]
    mask.save(f'{out}/{name}_clip.png')
    if not champs: return
    pv = bg.copy(); m = np.array(mask)
    for spec in champs:
        niche, src = spec.split('=', 1); base, _, state = src.partition('@')
        fr, cx, foot = frame0(base, state or 'idle'); x, y = mk[niche]
        layer = Image.new('RGBA', bg.size); bb = fr.getbbox(); mid = (bb[0] + bb[2]) / 2          # centred in the niche on its idle frame's box (a beast's cx is not its middle)
        layer.alpha_composite(fr, (int(round(x - mid)), int(round(y - foot))))
        a = np.array(layer); a[..., 3] = (a[..., 3].astype(int) * m // 255).astype(np.uint8)
        pv.alpha_composite(Image.fromarray(a))
    pv.save(f'{out}/{name}_champions.png')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:])
