"""Necro Imperium alpha asset pipeline.
Builds every runtime sprite, icon, crypt tier and region background from the approved Frostgrave (iteration 2)
art kit and writes a packed atlas + emissive atlas + JSON metadata for the game client.
Usage: python game_assets.py <out_dir>"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from themes import base_theme
import sprites2 as S2
import props3 as P3

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out/game'
os.makedirs(OUT, exist_ok=True)
G = lambda a, b, n=5, **k: Mat(make_ramp(a, b, n, **k))
T = base_theme(
    bone=G('#1a1e26', '#f2f4f2', 6, hue_shift=.02),
    cloth=G('#0a0c12', '#3a4250', 5), cloth2=G('#08090e', '#262a34', 4),
    rust=G('#0e1014', '#5a606a', 4), wood=G('#0c0c10', '#4a4848', 4), leather=G('#0c0c10', '#3a3a40', 4),
    steel=Mat(make_ramp('#141820', '#f4f8fc', 6, hue_shift=-.02), spec=1.0), metal=G('#0c0e12', '#5a6070', 5),
    gold=G('#2a2010', '#e8d0a0', 4), flesh=G('#101416', '#8a9896', 5), flesh2=G('#141618', '#9a9aa0', 5),
    spectral=G('#0a1418', '#bff0e6', 5), stitch=G('#1a1a1c', '#4a4a50', 3),
    ecloth=G('#20242c', '#dfe4ea', 5), ecloth2=G('#14161c', '#7a808a', 4), paint=G('#20242c', '#e6eaee', 4),
    plume=G('#2a1a0a', '#e8a040', 4), skin=G('#2a1e1a', '#e6c8b4', 5), fur=Mat(make_ramp('#14161a', '#c8ccd0', 5), tex=.5),
    cape=G('#14161c', '#c8ccd4', 5), robe=G('#2a2e36', '#f8f8f6', 6), stone=Mat(make_ramp('#0c0e12', '#9aa2ae', 6), tex=.6),
    roof=Mat(make_ramp('#0a0c10', '#d8e0ea', 5), tex=.3), blade=Mat(make_ramp('#1a2028', '#ffffff', 6), spec=1.4),
    eye=Mat(ramp('#3dffc0', '#b0ffe6', '#ffffff'), emissive=True, glow=1.5),
    rune=Mat(ramp('#2be0a6', '#8affd6', '#e8fff8'), emissive=True), orb=Mat(ramp('#2be0a6', '#9affdc', '#ffffff'), emissive=True, glow=1.8),
    doorglow=Mat(ramp('#0a5a44', '#2be0a6', '#9affdc', '#f0fffa'), emissive=True, glow=1.0),
    glass=Mat(ramp('#2be0a6', '#9affdc', '#f0fffa'), emissive=True), holy=Mat(ramp('#e89a30', '#ffd08a', '#fff6e0'), emissive=True, glow=1.2),
    fire=Mat(ramp('#e8701a', '#ffb050', '#ffe0a0', '#fff8ec'), emissive=True, glow=1.4),
    soulfire=Mat(ramp('#2be0a6', '#8affd6', '#e8fff8', '#ffffff'), emissive=True),
    bile=Mat(ramp('#2be0a6', '#8affd6', '#e8fff8'), emissive=True, glow=.8),
    crystal=G('#101a24', '#b8e0f0', 5), relic=G('#1a1410', '#e8b070', 5), glassg=Mat(ramp('#2be0a6', '#9affdc', '#f0fffa'), emissive=True),
)
T_nec = dict(T, cloth=G('#06080c', '#26303a', 5), cloth2=Mat(ramp('#0a3a30', '#147a5e', '#2be0a6', '#8affd6'), emissive=False))
RS = dict(outline='selout', rim=(120, 255, 210), rim_dir=(1, 0), rim_strength=.55, dither=.15, texk=.3)
RSE = dict(outline='selout', rim=(255, 190, 110), rim_dir=(-1, 0), rim_strength=.5, dither=.15, texk=.3)
RSP = dict(outline='selout', rim=(220, 230, 245), rim_dir=(0, -1), rim_strength=.35, dither=.15, texk=.3)

RS = dict(outline='selout', rim=(120, 255, 210), rim_dir=(1, 0), rim_strength=.55, dither=.15, texk=.3)
RSE = dict(outline='selout', rim=(255, 190, 110), rim_dir=(-1, 0), rim_strength=.5, dither=.15, texk=.3)
RSP = dict(outline='selout', rim=(220, 230, 245), rim_dir=(0, -1), rim_strength=.35, dither=.15, texk=.3)
T_dark = dict(T, steel=Mat(make_ramp('#0c0e14', '#9aa4b4', 6, hue_shift=-.02), spec=1.0), cape=G('#08090c', '#4a505c', 5),
              ecloth=G('#101216', '#6a707a', 5), gold=G('#1a1408', '#c8a060', 4))
T_mire = dict(T, flesh2=Mat(make_ramp('#101412', '#7e8a80', 5), tex=.6), ecloth2=G('#0c0e10', '#4a5048', 4))

# ------------------------------------------------------------------ sprite table
# key: (fn, theme, rs, kwargs, enemy?, anim)
# anim: biped | quad | float | blob | caster | static
SPR = {}
import core as _core
PAD = 4
# Animation frames: every character is re-drawn (not sheared) per frame by warping the control points of its
# vector primitives before rasterising, so limbs stay connected and lighting/outlines are recomputed per frame.
# frame order: idle0 idle1 | walk0..3 | windup strike follow recover
FRAMES = {
    'biped': [dict(), dict(bob=.8),
              dict(sl=2, sr=-2), dict(bob=-1, lr=1.6), dict(sl=-2, sr=2), dict(bob=-1, ll=1.6),
              dict(lean=-.09), dict(lean=.15, bob=.6, sl=-.5, sr=1.5), dict(lean=.09, bob=.3), dict(lean=.03)],
    'caster': [dict(), dict(bob=.8),
               dict(sl=1.5, sr=-1.5), dict(bob=-1, lr=1), dict(sl=-1.5, sr=1.5), dict(bob=-1, ll=1),
               dict(lean=-.1), dict(lean=.12, bob=.5), dict(lean=.07, bob=.2), dict(lean=.02)],
    'quad': [dict(), dict(bob=.7),
             dict(sl=2, sr=-2), dict(bob=-1, ll=1.2, lr=.6), dict(sl=-2, sr=2), dict(bob=-1, lr=1.2, ll=.6),
             dict(lean=-.07, bob=.5), dict(lean=.12, sl=-1, sr=1.5), dict(lean=.06), dict(lean=.02)],
    'blob': [dict(), dict(bob=1),
             dict(sl=1, sr=-1, bob=.5), dict(bob=-1), dict(sl=-1, sr=1, bob=.5), dict(bob=-1),
             dict(lean=-.08, bob=.6), dict(lean=.1, bob=-.5), dict(lean=.05), dict(lean=.02)],
    'float': [dict(), dict(bob=-1, sway=.6),
              dict(bob=0, sway=1.2), dict(bob=-1, sway=.4), dict(bob=-2, sway=-1.2), dict(bob=-1, sway=-.4),
              dict(lean=-.08), dict(lean=.14, bob=-1), dict(lean=.08), dict(lean=.02)],
}

def make_warp(kind, H, F, cx, bob=0., lean=0., sl=0., sr=0., ll=0., lr=0., sway=0.):
    ca, sa = math.cos(lean), math.sin(lean)
    span = max(F - H, 1.)
    def w(x, y):
        if kind == 'float':
            dx, dy = x - cx, y - H
            xr = cx + dx * ca - dy * sa; yr = H + dx * sa + dy * ca
            t = min(max((y - H) / span, 0), 1)
            return xr + sway * t * t * 2, yr + bob
        if y <= H:
            dx, dy = x - cx, y - H
            return cx + dx * ca - dy * sa, H + dx * sa + dy * ca + bob
        t = min(max((y - H) / span, 0), 1)
        left = x < cx
        sw, lf = (sl, ll) if left else (sr, lr)
        return x + sw * t, y + bob * (1 - t) - lf * t * t
    return w

def build(fn, theme, kw, warp=None, pad=0, enemy=False, rs=RS):
    _core.POSE['warp'] = warp; _core.POSE['pad'] = pad
    try:
        sb, m = fn(theme, **kw)
    finally:
        _core.POSE['warp'] = None; _core.POSE['pad'] = 0
    if enemy: sb.flip()
    return sb.render(m.mats, **rs)

def add(key, fn, theme=T, rs=RS, enemy=False, anim='biped', legs=None, **kw):
    rgba, em = build(fn, theme, kw, None, PAD, enemy, rs)
    a = rgba[..., 3] > 10; rows = np.where(a.any(1))[0]; cols = np.where(a.any(0))[0]
    top, bot = rows.min(), rows.max()
    hip = bot - (bot - top) * (.5 if anim == 'float' else .28)
    cxp = (cols.min() + cols.max()) / 2
    # warps run in the sprite's own (pre-pad, pre-flip) coordinates; enemies are flipped afterwards
    W_ = rgba.shape[1]
    cx_src = (W_ - 1 - cxp) if enemy else cxp
    H, F, CX = hip - PAD, bot - PAD, cx_src - PAD
    frames = [(rgba, em)]
    for f in FRAMES[anim][1:]:
        frames.append(build(fn, theme, kw, make_warp(anim, H, F, CX, **f), PAD, enemy, rs))
    hmax = max(f[0].shape[0] for f in frames)
    SPR[key] = dict(rgba=np.concatenate([f[0] for f in frames], 1), em=np.concatenate([f[1] for f in frames], 1),
                    anim=anim, legs=legs, enemy=enemy, frames=len(frames), fw=rgba.shape[1])

# undead (face right)
add('necromancer', S.necromancer, T_nec, anim='caster')
add('thrall', S.skeleton_warrior, helmet=False, seed=9)
add('warrior', S.skeleton_warrior)
add('spearman', S2.skeleton_spearman)
add('boneguard', S2.bone_guard)
add('archer', S.skeleton_archer)
add('rotting', S2.rotting_corpse)
add('ghoul', S.ghoul, anim='quad')
add('bileghoul', S2.bile_ghoul, anim='quad')
add('wisp', S2.wisp, anim='float')
add('wraith', S.wraith, anim='float')
add('acolyte', S2.acolyte, anim='caster')
add('gravepriest', S2.grave_priest, anim='caster')
add('hulk', S.abomination, anim='blob')
# invaders (flipped to face left) -- region I Frostgrave Pass
add('torchbearer', S2.peasant, rs=RSE, enemy=True, hat='hood', weapon='none', torch=True, seed=41)
add('recruit', S2.peasant, rs=RSE, enemy=True, hat='brim', weapon='pitchfork', seed=42)
add('paladin', S.footman, rs=RSE, enemy=True)
add('warden', S.crossbowman, rs=RSE, enemy=True)
add('sister', S.priest, rs=RSE, enemy=True)
add('wolf', S.hound, rs=RSE, enemy=True, anim='quad')
add('ranger', S2.archer_scout, rs=RSE, enemy=True, hood=True)
# region II Ashen Hamlet
add('farmer', S2.peasant, rs=RSE, enemy=True, hat='brim', weapon='sickle', torch=True, seed=43)
add('vguard', S2.soldier, rs=RSE, enemy=True, helm='coif', shield='round', weapon='mace', tabard='ecloth2')
add('scout', S2.archer_scout, rs=RSE, enemy=True, hood=False, seed=44)
add('plague', S2.plague_hunter, rs=RSE, enemy=True)
add('hound', S.hound, dict(T, fur=Mat(make_ramp('#0e0c0c', '#8a8078', 5), tex=.6)), rs=RSE, enemy=True, anim='quad', seed=19)
add('pacolyte', S2.peasant, dict(T, ecloth=G('#2a2e36', '#f0f0ec', 5)), rs=RSE, enemy=True, hat='hood', weapon='club', seed=45)
add('shieldman', S2.soldier, rs=RSE, enemy=True, helm='kettle', shield='kite', weapon='sword', tabard='ecloth2')
# region III Greywall Barricades
add('xbow', S.crossbowman, dict(T, ecloth=G('#14161c', '#8a909a', 5)), rs=RSE, enemy=True, seed=17)
add('initiate', S2.soldier, rs=RSE, enemy=True, helm='sallet', shield='round', weapon='sword', plume=True)
add('heavy', S2.soldier, rs=RSE, enemy=True, helm='great', shield='none', weapon='greatsword', big=True)
add('templar', S2.soldier, rs=RSE, enemy=True, helm='great', shield='kite', weapon='mace', cross=True)
add('captain', S2.soldier, rs=RSE, enemy=True, helm='sallet', shield='none', weapon='sword', plume=True, banner=True)
add('sapper', S2.sapper, rs=RSE, enemy=True)
add('pikeman', S2.soldier, rs=RSE, enemy=True, helm='kettle', shield='pavise', weapon='halberd')
# bosses
add('huntmaster', S2.huntmaster, rs=RSE, enemy=True)
add('aldren', S.boss_knight, rs=RSE, enemy=True)
add('mire', S2.mother_mire, T_mire, rs=RSE, enemy=True, anim='blob')
add('lantern', S2.tall_cleric, rs=RSE, enemy=True, anim='caster', kind='lantern')
add('exorcist', S2.tall_cleric, dict(T, robe=G('#16181e', '#9a9ea8', 6), paint=G('#2a1a0a', '#e8b060', 4)), rs=RSE, enemy=True, anim='caster', kind='exorcist', seed=33)
add('hadrik', S.boss_knight, T_dark, rs=RSE, enemy=True, seed=18)

# props / structures
def addp(key, fn, theme=T, rs=RSP, **kw):
    sb, m = fn(theme, **kw)
    rgba, em = sb.render(m.mats, **rs)
    SPR[key] = dict(rgba=rgba, em=em, anim='static', legs=None, enemy=False)
for tier, (w, h) in enumerate(((150, 170),), 1):
    addp('crypt', S.crypt, rs=dict(RS, rim_strength=.3), w=w, h=h)
addp('brazier', S.brazier, dict(T, fire=Mat(ramp('#0f8a5c', '#2fe0a0', '#8dffd6', '#eafff7'), emissive=True, glow=1.6)))
addp('banner', S.banner, dict(T, cloth=G('#06080c', '#2a343e', 5)), h=50)
addp('circle', S.summoning_circle, rs=dict(outline=None), rx=26, ry=6)
addp('corpse', S.corpse, dict(T, cloth=G('#20242c', '#c8ccd4', 5), cloth2=G('#14161c', '#7a808a', 4)))
addp('bones', S.bones_pile)
for k in range(3): addp(f'grave{k}', S.gravestone, kind=k, seed=20 + k)
addp('palisade', S.bone_palisade, dict(T, bloodblade=Mat(ramp('#2be0a6', '#8affd6', '#e8fff8'), emissive=True)), w=60, h=46)

# crypt growth buildings and spell props (0.4)
for k in range(3): addp(f'wseg{k}', P3.wall_seg, rs=RS, seed=60 + k, h=28 + k * 3)
addp('well', P3.soul_well, rs=RS)
addp('chapel', P3.chapel, rs=RS); addp('chapel2', P3.chapel, rs=RS, tall=True)
addp('reliq', P3.reliquary, rs=RS)
addp('throne', P3.throne, dict(T, cloth2=G('#0a2a24', '#2be0a6', 4)), rs=RS)
for k in range(3): addp(f'stone{k}', P3.standing_stone, rs=RS, seed=70 + k, h=18 + k * 4)
addp('skullcrown', P3.skull_crown, rs=RS)
addp('mound', P3.mound, rs=RSP)

# icons (16px, solid outline, Frostgrave palette)
ICONS = ['soul', 'gold', 'bone', 'corpse', 'essence', 'relic', 'skull', 'sword', 'shield', 'scroll', 'crown', 'chest', 'tower',
         'flask', 'map', 'hourglass', 'gear', 'raise', 'burst', 'wall', 'plague', 'haste', 'heart', 'ad', 'portal', 'blood']
for k in ICONS:
    rgba, em = icon_sprite(T, k, outline=(10, 12, 16))
    SPR['i_' + k] = dict(rgba=rgba, em=em, anim='icon', legs=None, enemy=False)

# ------------------------------------------------------------------ atlas packing (shelf)
def pack(items, width=2048, pad=2):
    order = sorted(items, key=lambda k: -items[k]['rgba'].shape[0])
    x = pad; y = pad; rowh = 0; pos = {}
    for k in order:
        h, w = items[k]['rgba'].shape[:2]
        if x + w + pad > width: x = pad; y += rowh + pad; rowh = 0
        pos[k] = (x, y, w, h); x += w + pad; rowh = max(rowh, h)
    H = y + rowh + pad
    H = 1 << (H - 1).bit_length()
    col = np.zeros((H, width, 4), np.uint8); emi = np.zeros((H, width, 4), np.uint8)
    for k, (x, y, w, h) in pos.items():
        col[y:y + h, x:x + w] = np.clip(items[k]['rgba'], 0, 255).astype(np.uint8)
        e = items[k]['em']; a = (e.max(-1) > 1)
        emi[y:y + h, x:x + w, :3] = np.clip(e, 0, 255).astype(np.uint8)
        emi[y:y + h, x:x + w, 3] = a * 255
    return col, emi, pos

def leg_row(rgba):
    """first row of the lower ~28% of the opaque body (where legs start), for runtime walk shearing."""
    a = rgba[..., 3] > 10
    rows = np.where(a.any(1))[0]
    top, bot = rows.min(), rows.max()
    return int(bot - (bot - top) * .28), int(bot)

col, emi, pos = pack(SPR)
Image.fromarray(col, 'RGBA').save(f'{OUT}/atlas.png')
Image.fromarray(emi, 'RGBA').save(f'{OUT}/atlas_e.png')
meta = {}
for k, (x, y, w, h) in pos.items():
    d = SPR[k]
    lr, bot = leg_row(d['rgba'])
    a = d['rgba'][..., 3] > 10
    cols = np.where(a.any(0))[0]
    if d.get('frames'):
        fw = d['fw']; f0 = d['rgba'][:, :fw]
        lr, bot = leg_row(f0); a = f0[..., 3] > 10; cols = np.where(a.any(0))[0]
        meta[k] = dict(x=x, y=y, w=fw, h=h, anim=d['anim'], legs=lr, foot=bot, cx=int((cols.min() + cols.max()) / 2), enemy=d['enemy'], frames=d['frames'])
    else:
        meta[k] = dict(x=x, y=y, w=w, h=h, anim=d['anim'], legs=lr, foot=bot, cx=int((cols.min() + cols.max()) / 2), enemy=d['enemy'])
json.dump(meta, open(f'{OUT}/atlas.json', 'w'))
print('atlas', col.shape, len(meta), 'sprites')

# ------------------------------------------------------------------ region backgrounds
BW, BH, HZ = 520, 480, 330
def finish(wd, ambient, fogs, name, gradek):
    img = light_pass(wd, ambient)
    img = apply_fog(img, [fog_band(BH, BW, y, h, c, a, seed=s, scale=3) for (y, h, c, a, s) in fogs])
    img = grade(img, **gradek)
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGB').save(f'{OUT}/bg_{name}.png')
    e = np.clip(wd.em, 0, 255).astype(np.uint8)
    Image.fromarray(e, 'RGB').save(f'{OUT}/bg_{name}_e.png')

def dress(wd, rng, graves, rocks=None, pines=None):
    for i, (x, y) in enumerate(graves): wd.blit_c((SPR[f'grave{i % 3}']['rgba'], SPR[f'grave{i % 3}']['em']), x, y)
    for x, y in (rocks or []): wd.blit_c(ROCK, x, y)
    for (x, y, h) in (pines or []): wd.blit_c(PINE[h], x, y)

PINE = {h: mkp(S.snow_pine, T, None, rs=RSP, h=h, seed=70 + h) for h in (60, 80, 110, 140)}
ROCK = mkp(S.snow_rock, T, None, rs=RSP)

# --- I. Frostgrave Pass
wd = World(BW, BH, 1)
sky(wd, '#141820', '#aab4c0', 0, HZ, steps=16, mid='#4a5462')
moon(wd, 380, 120, 15, '#b4bcc8', '#7e8896', seed=5)
stars(wd, 90, 200, seed=3, col=(200, 210, 230))
cloud_layer(wd, 60, 160, ['#2a313c', '#38404c', '#48515e', '#5c6674'], seed=4, scale=4, thresh=.55, stretch=6, alpha=.9)
cols = [('#7a8694', '#b8c4d0'), ('#5e6a78', '#a0acba'), ('#444e5a', '#7a8694'), ('#2e353e', '#56606c'), ('#1e232a', '#3a424c')]
for i, (b, a) in enumerate([(220, 34), (252, 28), (282, 22), (306, 15), (322, 10)]):
    c, tc = cols[i]
    ridge(wd, b, a, c, seed=10 + i, freq=(.02 + i * .008) * .8, top_col=tc, y_floor=HZ + 2, jag=1.4, lit=.15)
    if i >= 2: pine_line(wd, b + 6, c, seed=20 + i, density=.25, hmin=6 + i * 2, hmax=12 + i * 4, lit=.15)
castle_silhouette(wd, 400, 312, .6, '#3a424e', win='#ffc070', seed=6, lit=.15, rim='#6a7482')
ground(wd, HZ - 2, ['#7e8a98', '#98a4b0', '#aeb8c4', '#c2ccd6', '#d4dce4', '#e2e8ee'], seed=5, noise_scale=4,
       path=dict(y0=384, y1=430, cols=['#a4aebb', '#b0bac6', '#bcc6d0']), tufts=dict(n=120, cols=['#4a525c', '#6a7480']))
for (cy, amp, ph) in [(372, 3, 0), (440, 4, 2), (470, 5, 4)]:
    for x in range(BW):
        y = int(cy + math.sin(x * .03 + ph) * amp); wd.rgb[y:y + 2, x] *= .9
rng = np.random.default_rng(1)
dress(wd, rng, [(170, 342), (236, 338), (330, 346), (470, 350)], rocks=[(300, 350), (505, 364)], pines=[(500, 352, 80), (470, 342, 60), (150, 338, 60)])
wd.lights.append((380, 120, 160, np.array([120, 130, 150], np.float32), .25, 1, 1.6))
finish(wd, (0.9, 0.94, 1.0), [(HZ - 30, 34, '#c4ccd6', .45, 1), (HZ, 14, '#dfe6ec', .4, 2)], 'frost',
       dict(sat=.88, contrast=1.05, gain=(.98, 1.0, 1.03)))

# --- II. Ashen Hamlet
wd = World(BW, BH, 1)
sky(wd, '#100e0e', '#4a3226', 0, HZ, steps=12, mid='#2a2220')
cloud_layer(wd, 20, 140, ['#0e0c0c', '#161414', '#1e1b1a', '#2a2522'], seed=3, scale=3, thresh=.35, stretch=5)
cloud_layer(wd, 110, 230, ['#1a1514', '#2a201c', '#3a2a22', '#4e3428'], seed=8, scale=4, thresh=.42, stretch=5)
ridge(wd, 300, 14, '#221a16', seed=4, freq=.02, top_col='#3a2a22', y_floor=HZ)
house_c = hx('#140e0c'); fires = []
for hx_ in range(230, BW - 24, 26):
    hw = rng.integers(14, 22); hh = rng.integers(10, 18); base = 322 + rng.integers(0, 4)
    wd.rgb[base - hh:base, hx_:hx_ + hw] = house_c; wd.lit[base - hh:base, hx_:hx_ + hw] = .1
    for i in range(hw // 2 + 2):
        y = base - hh - i; x0, x1 = hx_ - 1 + i, hx_ + hw + 1 - i
        if x1 > x0: wd.rgb[y, max(0, x0):min(BW, x1)] = house_c
    if rng.random() < .7: fires.append((hx_ + rng.integers(2, hw - 2), base - hh - hw // 2 + 2, rng.uniform(.6, 1.1)))
    wx = hx_ + hw // 2; wd.rgb[base - 6:base - 3, wx] = (255, 150, 60); wd.em[base - 6:base - 3, wx] += (220, 120, 40)
for i in range(46):
    hw = max(0, int(i * .14)); wd.rgb[272 + i, 430 - hw:431 + hw] = house_c
wd.rgb[310:322, 424:437] = house_c
for fx, fy, s in fires:
    fh = int(14 * s)
    for j in range(fh):
        t = j / fh; hw = 4 * s * (1 - t) ** .6 * (0.8 + 0.4 * math.sin(j * 1.3 + fx)); sway = math.sin(j * .5 + fx) * 1.5 * t
        for x in range(int(fx - hw + sway), int(fx + hw + sway) + 1):
            y = fy - j
            if 0 <= y < BH and 0 <= x < BW and rng.random() < 1 - t * .6:
                core = 1 - abs(x - fx - sway) / max(hw, 1)
                c = mix((190, 70, 20), (255, 230, 170), np.clip(core * (1 - t) * 1.4, 0, 1))
                wd.rgb[y, x] = c; wd.em[y, x] += c * .9; wd.lit[y, x] = 0
    wd.light(fx, fy, 60 * s, (255, 140, 60), 1.0)
for fx, fy, s in fires[::2]:
    for j in range(110):
        y = fy - 8 - j
        if y < 0: break
        cx = fx + j * .5 + math.sin(j * .12) * 4; r = 2 + j * .12
        for x in range(int(cx - r), int(cx + r) + 1):
            if 0 <= x < BW and rng.random() < .85 - j / 160:
                t = j / 110; c = mix((60, 44, 36), (34, 30, 30), min(1, t * 2))
                wd.rgb[y, x] = mix(wd.rgb[y, x], c, .5 * (1 - t * .5))
pine_line(wd, 326, '#0e0b0a', seed=6, density=.05, hmin=6, hmax=14)
tree_line(wd, 330, '#0a0807', seed=7, density=.025, hmin=10, hmax=26)
ground(wd, HZ - 2, ['#1e1a18', '#28221e', '#342c26', '#40362e', '#4c4036', '#5a4c40'], seed=5, noise_scale=10,
       path=dict(y0=384, y1=430, cols=['#241e1a', '#2c241e', '#342a22', '#3e3226']), tufts=dict(n=260, cols=['#141410', '#22221a', '#34321e']))
for px_, py_, rx, ry in ((200, 420, 18, 3), (330, 448, 24, 3.5), (450, 400, 14, 2.5)):
    yy, xx = np.mgrid[0:BH, 0:BW]; mm = ((xx - px_) / rx) ** 2 + ((yy - py_) / ry) ** 2 <= 1
    wd.rgb[mm] = mix(wd.rgb[mm], (100, 64, 44), .55); wd.lit[mm] = .3; wd.em[mm] += np.array([40, 22, 10], np.float32)
scatter_pebbles(wd, HZ, BH, 240, ['#0c0a08', '#4a3e32'], seed=3)
cart = mkp(S.siege_ram_cart, T, None, rs=RSE); wd.blit_c(cart, 488, 356)
dt = mkp(S.dead_tree, dict(T, bark=Mat(make_ramp('#0a0809', '#3a302c', 5), tex=.6)), None, rs=RSP, h=80, w=60); wd.blit_c(dt, 190, 344)
dress(wd, rng, [(150, 346), (280, 340), (380, 350)])
finish(wd, (0.55, 0.5, 0.48), [(HZ - 24, 30, '#3a2c24', .5, 1), (HZ + 6, 14, '#5a4436', .35, 2)], 'ash',
       dict(sat=.8, contrast=1.06, gain=(1.04, .98, .92)))

# --- III. Greywall Barricades (crimson eclipse)
wd = World(BW, BH, 1)
sky(wd, '#0e0a0c', '#4a2a2c', 0, HZ, steps=14, mid='#24161a')
stars(wd, 60, 160, seed=9, col=(230, 200, 200))
# eclipse: dark disc with a crimson corona ring
ex, ey, er = 340, 110, 20
yy, xx = np.mgrid[0:BH, 0:BW]; d = np.sqrt((xx - ex) ** 2 + (yy - ey) ** 2)
ringm = (d > er - 1.5) & (d < er + 1.5); wd.rgb[ringm] = (255, 120, 110); wd.em[ringm] += (255, 70, 60)
corona = np.clip(1 - (d - er) / 30, 0, 1) * (d >= er); wd.rgb += (corona ** 2)[..., None] * np.array([70, 18, 18]) * (yy < HZ)[..., None]
wd.rgb[d < er - 1.5] = (10, 6, 8)
cloud_layer(wd, 120, 220, ['#1a1012', '#24161a', '#301c20', '#3e2428'], seed=12, scale=4, thresh=.5, stretch=6, alpha=.85)
for i, (b, a, c, tc) in enumerate([(262, 26, '#2a1c20', '#3e2a2e'), (292, 18, '#1e1418', '#2e2024'), (316, 10, '#140e10', '#22181a')]):
    ridge(wd, b, a, c, seed=30 + i, freq=.018 + i * .006, top_col=tc, y_floor=HZ, jag=1.1, lit=.15)
# Greywall: long fortified wall with towers on the right horizon
wallc = hx('#1a1416')
wd.rgb[292:326, 250:BW] = wallc; wd.lit[292:326, 250:BW] = .1
for x in range(250, BW, 6): wd.rgb[288:292, x:x + 3] = wallc
for tx in (262, 330, 410, 490):
    wd.rgb[262:326, tx:tx + 16] = wallc
    for x in range(tx, tx + 16, 4): wd.rgb[258:262, x:x + 2] = wallc
    wd.rgb[280:284, tx + 7] = (255, 170, 90); wd.em[280:284, tx + 7] += (220, 120, 50)
    wd.light(tx + 8, 282, 26, (255, 140, 70), .6)
castle_silhouette(wd, 300, 262, .5, '#24181c', win='#ffa060', seed=8, lit=.1)
tree_line(wd, 330, '#0e0a0c', seed=13, density=.02, hmin=8, hmax=20)
ground(wd, HZ - 2, ['#1e181a', '#282022', '#32282a', '#3e3234', '#4a3c3e', '#584848'], seed=7, noise_scale=8,
       path=dict(y0=384, y1=430, cols=['#221a1c', '#2a2022', '#322628']), tufts=dict(n=200, cols=['#120e10', '#201a1c']))
scatter_pebbles(wd, HZ, BH, 200, ['#0c0a0a', '#463a3a'], seed=4)
stakes = mkp(S.bone_palisade, dict(T, wood=Mat(make_ramp('#0e0a0a', '#5a4a44', 5), tex=1.0), bloodblade=Mat(ramp('#b03040', '#ff6070', '#ffd0d0'), emissive=True)), None, rs=RSE, w=70, h=40)
wd.blit_c(stakes, 470, 352); wd.blit_c(stakes, 400, 344)
cart = mkp(S.siege_ram_cart, T, None, rs=RSE); wd.blit_c(cart, 300, 348)
dress(wd, rng, [(170, 344), (230, 340)])
wd.lights.append((ex, ey, 180, np.array([200, 60, 60], np.float32), .35, 1, 1.4))
finish(wd, (0.62, 0.52, 0.55), [(HZ - 26, 30, '#3a2226', .45, 1), (HZ + 4, 14, '#4a3034', .35, 2)], 'eclipse',
       dict(sat=.82, contrast=1.06, gain=(1.03, .97, .98)))

# --- foreground frame pieces (drawn over units)
fg = {}
for name, h in (('fgpine', 140), ('fgpine2', 110)):
    p = PINE[h][0].copy(); p[..., :3] *= np.array([.55, .6, .68]); fg[name] = p
Image.fromarray(np.clip(fg['fgpine'], 0, 255).astype(np.uint8), 'RGBA').save(f'{OUT}/fg_pine.png')
print('backgrounds ok')
