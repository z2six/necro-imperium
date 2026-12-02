"""Writes the sprite presentation's images and data.js (docs/presentations/2026-12-sprite-journey):
  img/new/<id>.png, _e.png   every animation sheet in the game (66 units and the necromancer); colour copied unchanged,
                             the glow map turned into alpha form (see glow_alpha) so a canvas can add it
  img/old/<key>.png, _e.png  the 0.15 atlas sprites: 10 authored frames in a row (0-1 idle, 2-5 walk, 6-9 attack)
  img/dirs/<unit>_<dir>.png  the six 3D art directions (out/u6pkg/sprites), copied unchanged
  img/rounds/<case>_<n>.png  review-round sheets from the PC's review archive (staged), copied unchanged
  data.js                    window.DATA: sheet metadata, names, the old/new mapping, ramps, rounds, numbers
usage: venv/bin/python tools/present/sprite_page_assets.py <page dir> <game dir> <old game dir> <review archive dir>"""
import sys, os, re, json, shutil, glob
import numpy as np
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, R)
from scenes import undead as U, living as L
from tools.undead_sheet import NAMES as UNAMES, CAP
page, game, old, arch = sys.argv[1:5]
A = f'{game}/public/assets'; OA = f'{old}/public/assets'
for d in ('img/new', 'img/old', 'img/dirs', 'img/rounds'): os.makedirs(f'{page}/{d}', exist_ok=True)
src = lambda p: open(f'{game}/src/content/{p}').read()
def glow_alpha(im):
    """a glow map (light on black) as RGBA: alpha = brightest channel, colour divided by it. Drawn with 'lighter' it
    adds exactly the original light; black stays fully transparent (an opaque black would add alpha to the canvas)"""
    a = np.asarray(im.convert('RGB')).astype(np.float32); m = a.max(2, keepdims=True)
    rgb = np.where(m > 0, a * 255.0 / np.maximum(m, 1), 0)
    return Image.fromarray(np.concatenate([rgb, m], 2).round().clip(0, 255).astype(np.uint8), 'RGBA')
FORMS = {k: re.findall(r"'([a-z_]+)'", v) for k, v in re.findall(r"^  ([a-z]+): (\[[^\]]+\])", src('forms.ts'), re.M)}
EN = []
for line in src('enemies.ts').splitlines():
    m = re.search(r"\{ id: '([a-z_]+)', name: '([^']+)'(?:, title: '([^']+)')?, sprite: '([a-z_]+)',(?: anim: '[a-z_]+',)? region: (\d)", line)
    if m:
        an = re.search(r"anim: '([a-z_]+)'", line)
        EN.append(dict(id=m[1], name=m[2], title=m[3], old=m[4], sheet=an[1] if an else m[4], region=int(m[5]), boss='boss: true' in line))
oldatlas = json.load(open(f'{OA}/atlas.json')); oim = Image.open(f'{OA}/atlas.png').convert('RGBA'); oie = Image.open(f'{OA}/atlas_e.png').convert('RGBA')
def cut_old(key):
    m = oldatlas[key]; n = m.get('frames', 1); box = (m['x'], m['y'], m['x'] + m['w'] * n, m['y'] + m['h'])
    oim.crop(box).save(f'{page}/img/old/{key}.png', optimize=True); glow_alpha(oie.crop(box)).save(f'{page}/img/old/{key}_e.png', optimize=True)
    return dict(w=m['w'], h=m['h'], cx=m['cx'], foot=m['foot'], anim=m['anim'], frames=n)
def colours(img):
    a = np.asarray(img.convert('RGBA')); a = a[a[..., 3] > 0][:, :3]; return len(np.unique(a.reshape(-1, 3), axis=0))
NEW, OLD, CAST = {}, {}, []
def add_new(sid):
    j = json.load(open(f'{A}/units/{sid}_anim.json' if sid != 'necromancer' else f'{A}/necromancer_anim.json'))
    base = f'{A}/units/{sid}_anim' if sid != 'necromancer' else f'{A}/necromancer_anim'
    shutil.copy(base + '.png', f'{page}/img/new/{sid}.png'); glow_alpha(Image.open(base + '_e.png')).save(f'{page}/img/new/{sid}_e.png', optimize=True)
    im = Image.open(base + '.png'); f0 = im.crop((0, 0, j['w'], j['h']))
    j['colours'] = colours(f0); j['nframes'] = sum(s['frames'] for s in j['states'].values())
    j['bbox'] = list(f0.getchannel('A').getbbox() or (0, 0, j['w'], j['h'])); NEW[sid] = j   # idle frame 0 bounds, for thumbnails
unames = dict(re.findall(r"\{ id: '([a-z]+)', name: '([^']+)'", src('units.ts')))
for u, forms in FORMS.items():
    OLD[u] = cut_old(u)
    for i, f in enumerate(forms):
        add_new(f); CAST.append(dict(id=f, name=CAP[u][i][0], desc=CAP[u][i][1], group='undead', unit=u, unitname=unames.get(u, UNAMES[u]), form='ABC'[i], old=u))
add_new('necromancer'); OLD['necromancer'] = cut_old('necromancer')
CAST.append(dict(id='necromancer', name='The Hollow Hood', desc='the necromancer, the player', group='necro', old='necromancer'))
for e in EN:
    if not os.path.exists(f'{A}/units/{e["sheet"]}_anim.json'): print('no sheet', e); continue
    add_new(e['sheet']); OLD[e['old']] = cut_old(e['old'])
    CAST.append(dict(id=e['sheet'], name=e['name'], title=e['title'], group=['frost', 'ash', 'grey'][e['region']], boss=e['boss'], old=e['old']))
for k, v in OLD.items():
    f0 = Image.open(f'{page}/img/old/{k}.png').convert('RGBA').crop((0, 0, v['w'], v['h'])); v['colours'] = colours(f0); v['bbox'] = list(f0.getchannel('A').getbbox())
# the six 3D directions
DIRS = {}
for f in sorted(glob.glob(f'{R}/out/u6pkg/sprites/*.json')):
    j = json.load(open(f)); n = os.path.basename(f)[:-5]
    shutil.copy(f[:-5] + '.png', f'{page}/img/dirs/{n}.png')
    DIRS[n] = dict(w=j['w'], h=j['h'], cx=j['cx'], foot=j['foot'], facing=j['facing'], bbox=list(Image.open(f[:-5] + '.png').getchannel('A').getbbox()))
for u in ('warrior', 'hulk', 'wraith', 'paladin', 'sister', 'recruit', 'necromancer'):
    if u not in OLD: OLD[u] = cut_old(u)
# review rounds: case -> [(batch, item)], the last entry is the game's sheet
CASES = {
    'aldren': ['20261201-1820-frostgrave-enemies-anim-rev1', '20261201-1845-frostgrave-enemies-anim-rev2', '20261201-1852-frostgrave-enemies-anim-rev3',
               '20261201-1949-frostgrave-enemies-anim-rev4'],
    'initiate': ['20261202-1055-greywall-enemies-anim', '20261202-1108-greywall-enemies-anim-rev1', '20261202-1153-greywall-enemies-anim-rev2',
                 '20261202-1200-greywall-enemies-anim-rev3', '20261202-1223-greywall-enemies-anim-rev4'],
    'recruit': ['20261201-1706-frostgrave-enemies-anim', '20261201-1820-frostgrave-enemies-anim-rev1'],
    'paladin': ['20261201-1706-frostgrave-enemies-anim', '20261201-1820-frostgrave-enemies-anim-rev1'],
    'lantern': ['20261201-2357-ashen-hamlet-enemies-anim-rev1', '20261202-1028-ashen-hamlet-enemies-anim-rev2']}
ROUNDS = {}
for c, bs in CASES.items():
    ROUNDS[c] = []
    for i, b in enumerate(bs):
        bj = json.load(open(f'{arch}/{b}/batch.json')); it = [x for x in bj['items'] if x['id'] == f'{c}_anim'][0]; sh = it['sheet']
        shutil.copy(f'{arch}/{b}/{c}_anim.png', f'{page}/img/rounds/{c}_{i}.png')
        ROUNDS[c].append(dict(img=f'rounds/{c}_{i}.png', batch=b, w=sh['frame_width'], h=sh['frame_height'],
                              states={a['name']: dict(row=a['row'], frames=a['frames'], fps=a['fps'], loop=a['loop']) for a in sh['animations']}))
    same = open(f'{page}/img/rounds/{c}_{len(bs) - 1}.png', 'rb').read() == open(f'{A}/units/{c}_anim.png', 'rb').read()
    print(c, 'last round is the game sheet:', same)
RAMPS = {'undead': {k: list(v) for k, v in U.PAL.items()}, 'living': {k: list(v) for k, v in L.LPAL.items() if k not in U.PAL}}
lines = sum(sum(1 for _ in open(f)) for f in glob.glob(f'{R}/pixel/drawn.py') + glob.glob(f'{R}/scenes/undead*.py') + glob.glob(f'{R}/scenes/living*.py')
            + glob.glob(f'{R}/scenes/anim_*.py') + glob.glob(f'{R}/scenes/necro_anim*.py'))
nf = sum(v['nframes'] for v in NEW.values())
proj = len(glob.glob(f'{A}/units/proj/*.json'))
NUM = dict(sheets=len(NEW), frames=nf, proj=proj, lines=lines, old_colours=round(np.mean([OLD[c['old']]['colours'] for c in CAST if c['old'] in OLD])),
           new_colours=round(np.mean([NEW[c['id']]['colours'] for c in CAST])), old_frames=10)
print(json.dumps(NUM))
src_l = open(f'{R}/scenes/living_designs_beasts.py').read().splitlines()
i0 = next(i for i, l in enumerate(src_l) if l.startswith('def wolf_head')); i1 = next(i for i in range(i0 + 1, len(src_l)) if src_l[i].startswith('def '))
CODE = '\n'.join(src_l[i0:i1]).rstrip()
open(f'{page}/data.js', 'w').write('window.DATA = ' + json.dumps(dict(NEW=NEW, OLD=OLD, CAST=CAST, DIRS=DIRS, ROUNDS=ROUNDS, RAMPS=RAMPS, NUM=NUM, CODE=CODE), separators=(',', ':')) + ';\n')
print('cast', len(CAST), 'old', len(OLD), 'dirs', len(DIRS))
