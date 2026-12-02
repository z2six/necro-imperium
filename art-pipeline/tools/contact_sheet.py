"""Contact sheet of exported animation sheets for checking every frame: one row per state, frames side by side on a
mid-grey ground (so dark and light pixels both show), several units stacked, nearest-neighbour enlarged. Keep the
result under about 1000 px wide when you look at it yourself (TOKEN_EFFICIENCY): pick the scale and states to fit.
usage: python tools/contact_sheet.py <out.png> <scale> <dir/name_anim.json> [more .json ...] [--states idle,attack]"""
import sys, json
from PIL import Image

BG = (52, 46, 44, 255)


def rows(js, states=None):
    m = json.load(open(js)); sh = Image.open(js[:-5] + '.png').convert('RGBA'); w, h = m['w'], m['h']; out = []
    for st, d in sorted(m['states'].items(), key=lambda kv: kv[1]['row']):
        if states and st not in states: continue
        r = Image.new('RGBA', (w * d['frames'], h), BG)
        for i in range(d['frames']):
            r.alpha_composite(sh.crop((i * w, d['row'] * h, (i + 1) * w, (d['row'] + 1) * h)), (i * w, 0))
        out.append(r)
    return out


if __name__ == '__main__':
    a = sys.argv[1:]; states = None
    if '--states' in a: i = a.index('--states'); states = a[i + 1].split(','); a = a[:i] + a[i + 2:]
    out, k, files = a[0], int(a[1]), a[2:]
    R = [r for f in files for r in rows(f, states)]
    W = max(r.width for r in R); H = sum(r.height + 2 for r in R)
    c = Image.new('RGBA', (W, H), (20, 20, 24, 255)); y = 0
    for r in R: c.alpha_composite(r, (0, y)); y += r.height + 2
    c = c.resize((W * k, H * k), Image.NEAREST); c.save(out); print(out, c.size)
