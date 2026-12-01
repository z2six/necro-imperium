"""Animated preview of the crypt with its portal layer (and, optionally, the door motes the game's particle system
would add) on a backdrop, in the game's placement. Writes a GIF."""
import sys, json, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.crypt_ingame import compose

def run(bg, crypt_png, portal_png, portal_json, out, k=3, motes=True, crop=(0, 250, 230, 480), loops=2):
    P = json.load(open(portal_json)); strip = Image.open(portal_png).convert('RGBA')
    cr = Image.open(crypt_png).convert('RGBA')
    rg = np.random.default_rng(1)
    parts = []
    frames = []
    n = P['frames'] * loops
    door_x = -64 + P['x'] + P['w'] / 2; door_y = 470 - 170 + P['y'] + P['h']
    for i in range(n):
        f = i % P['frames']
        layer = Image.new('RGBA', cr.size, (0, 0, 0, 0))
        layer.alpha_composite(strip.crop((f * P['w'], 0, (f + 1) * P['w'], P['h'])), (P['x'], P['y']))
        layer.alpha_composite(cr)
        im = compose(bg, layer).convert('RGBA')
        if motes:   # game-side particles: jade motes drifting out of the door and fading
            for _ in range(2):
                parts.append([door_x + rg.uniform(-4, 4), door_y - rg.uniform(2, P['h'] * 0.7), rg.uniform(4, 14), rg.uniform(-6, -2), 0, rg.uniform(1.0, 1.8)])
            px = im.load()
            for p in parts:
                p[0] += p[2] / 10; p[1] += p[3] / 10; p[4] += 0.1
                a = 1 - p[4] / p[5]
                x, y = int(p[0]), int(p[1])
                if a > 0 and 0 <= x < im.width and 0 <= y < im.height:
                    c = px[x, y]; col = (166, 255, 226) if a > 0.5 else (60, 255, 190)
                    px[x, y] = tuple(int(c[j] * (1 - a) + col[j] * a) for j in range(3)) + (255,)
            parts = [p for p in parts if p[4] < p[5]]
        im = im.convert('RGB').crop(crop)
        frames.append(im.resize((im.width * k, im.height * k), Image.NEAREST))
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=int(1000 / P['fps']), loop=0)
    return frames

if __name__ == '__main__':
    run(*sys.argv[1:6])
