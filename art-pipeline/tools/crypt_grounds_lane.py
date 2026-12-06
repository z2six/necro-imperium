"""Lane pieces as the game lays them out: a Bone Wall column (eight segments, kind i % 3, feet at lane y 370 + 13 i,
x +-2 px, drawn top to bottom), plus the corpse and the grave mound at given spots. Adds 'bone_wall' to layers.json.
usage: python tools/crypt_grounds_lane.py <layers dir> <wall x> <corpse x,y> <mound x,y>   (x, y: foot centre, backdrop px)"""
import sys, os, json
from PIL import Image

ld = sys.argv[1]; WX = int(sys.argv[2])
L = json.load(open(os.path.join(ld, 'layers.json')))
segs = []
for i in range(8):
    k = i % 3; m = L[f'wseg{k}']; s = m['sprite']
    fx, fy = WX + (i % 2) * 4 - 2, 370 + i * 13
    ox, oy = fx - (s['x'] + s['w'] // 2), fy - (s['y'] + s['h'])
    segs.append((Image.open(os.path.join(ld, f'wseg{k}.png')).convert('RGBA'), m['x'] + ox, m['y'] + oy))
x0 = min(x for _, x, _ in segs); y0 = min(y for _, _, y in segs)
x1 = max(x + im.width for im, x, _ in segs); y1 = max(y + im.height for im, _, y in segs)
W = Image.new('RGBA', (x1 - x0, y1 - y0))
for im, x, y in segs:
    W.alpha_composite(im, (x - x0, y - y0))
W.save(os.path.join(ld, 'bone_wall.png'))
L['bone_wall'] = dict(x=x0, y=y0, w=W.width, h=W.height, kind='lane', sprite=None)
for pid, arg in (('corpse', sys.argv[3]), ('mound', sys.argv[4])):
    fx, fy = (int(v) for v in arg.split(',')); s = L[pid]['sprite']
    dx, dy = fx - (s['x'] + s['w'] // 2), fy - (s['y'] + s['h'])
    for d in (L[pid], s): d['x'] += dx; d['y'] += dy
json.dump(L, open(os.path.join(ld, 'layers.json'), 'w'), indent=1)
print('bone_wall', L['bone_wall'])
