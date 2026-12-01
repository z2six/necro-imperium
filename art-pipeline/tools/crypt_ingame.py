"""Place a crypt sprite on a backdrop exactly as the game does (x -64, bottom 470), add the necromancer, its circle
and a few units from the atlas, and return the left part of the stage. For review only."""
import sys, json, os
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.environ.get('NI3D_REF', os.path.join(ROOT, 'ref'))

def compose(bg_path, crypt_rgba, units=True, cryptX=-64, base=470):
    bg = Image.open(bg_path).convert('RGBA')
    cr = crypt_rgba if isinstance(crypt_rgba, Image.Image) else Image.open(crypt_rgba).convert('RGBA')
    bg.alpha_composite(cr.crop((max(0, -cryptX), 0, cr.width, cr.height)), (max(0, cryptX), base - cr.height))
    if units:
        atlas = Image.open(os.path.join(REF, 'atlas.png')).convert('RGBA'); meta = json.load(open(os.path.join(REF, 'atlas.json')))
        def put(name, x, y, flip=False):
            m = meta[name]; sp = atlas.crop((m['x'], m['y'], m['x'] + m['w'], m['y'] + m['h']))
            if flip: sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
            cx = m['w'] - m['cx'] if flip else m['cx']
            bg.alpha_composite(sp, (int(x - cx), int(y - m['foot'])))
        ci = meta['circle']; bg.alpha_composite(atlas.crop((ci['x'], ci['y'], ci['x'] + ci['w'], ci['y'] + ci['h'])), (104 - ci['w'] // 2, 452 - ci['h'] // 2))
        for nm, x, y in (('boneguard', 170, 398), ('archer', 150, 418), ('warrior', 186, 430), ('thrall', 204, 452)):
            if nm in meta: put(nm, x, y)
        put('necromancer', 104, 454)
    return bg.convert('RGB')

if __name__ == '__main__':
    bg, cr, out = sys.argv[1:4]; k = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    im = compose(bg, cr).crop((0, 250, 230, 480))
    im.resize((im.width * k, im.height * k), Image.NEAREST).save(out)
