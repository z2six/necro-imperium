"""One frame of the hand-animated pixel flames on a layout or pixel still, seated from a scene's projected marks.
usage: python tools/fx/flames_still.py <in.png> <out.png> <marks.json> '<seats json>' [frame/frames] [seed]
  seats: [[left mark, right mark, n, w, h], ...]: n flames along the line between the two marks, each w px wide at its
  seat and up to h px tall. The same seats become the live layer's flame patches in the game."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from flame_overlay import flames, RAMP

if __name__ == '__main__':
    a = sys.argv[1:]
    img = np.array(Image.open(a[0]).convert('RGB'))
    mk = json.load(open(a[2])); seats = json.loads(a[3])
    f, F = (int(v) for v in (a[4] if len(a) > 4 else '0/12').split('/'))
    seed = int(a[5]) if len(a) > 5 else 5
    tot = 0
    for i, (l, r, n, w, h) in enumerate(seats):
        (x0, y0), (x1, y1) = mk[l], mk[r]
        tn = flames(img.shape[1], img.shape[0], (x0, y0, x1, y1), int(n), float(w), float(h), f / F, seed + 31 * i)
        on = tn > 0; img[on] = RAMP[tn[on]]; tot += int(on.sum())
    Image.fromarray(img).save(a[1]); print('flame px', tot)
