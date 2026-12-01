"""The bone archers' and the wisps' projectiles: separate sprites, so the game moves them itself (like the necromancer's skull). The
archer's attack JSON names its projectile and the point it leaves from (`emit`, from cx/foot) on the hit frame.

  soul_arrow  the Longbowman's arrow: black fletching, an iron head wrapped in soul fire that streams back
  bone_bolt   the Crossbowman's bolt: short and heavy, a bone point, a faint speed streak
  bone_shard  the Spine bow's arrow: a sharpened bone shard burning with soul fire, embers trailing
  soul_flame  the Soul flame's bolt: a ball of soul fire, its fire streaming back
  skull_fire  the Skull lantern's bolt: a skull made of soul fire, flames streaming off its crown
  soul_spark  the Lost soul's spark: a small twinkling star of soul light with a thin ghostly trail
  soul_smoke  the Censer bearer's bolt: a ball of soul smoke trailing puffs
  blood_bolt  the Masked cultist's bolt: a gout of blood, drops shed behind it
  soul_orb    the High priest's bolt: a big orb of soul light with sparks circling it
  soul_page   the Bone bishop's bolt: a page torn from the tome, burning with soul fire
  toll        the Bell keeper's bolt: the toll of the bell, rings of sound rolling out

Each has two rows: fly (4 frames, 12 fps, loop) and impact (6 frames, 14 fps, once). Frames are 32x24 and the pivot
(the point of the projectile, and the centre of the impact) is at (24, 12).
usage: python scenes/anim_projectiles.py <out dir>"""
import sys, os, math, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image
from pixel.drawn import Sprite
from scenes.undead import PAL, STYLE, LIGHT, FL, CL, MT, BONE

PW, PH = 32, 24
PX, PY = 24, 12
NAMES = ('soul_arrow', 'bone_bolt', 'bone_shard', 'soul_flame', 'skull_fire', 'soul_spark', 'soul_smoke', 'blood_bolt', 'soul_orb',
         'soul_page', 'toll')
SOUL = ('soul_flame', 'skull_fire', 'soul_spark', 'soul_smoke', 'blood_bolt', 'soul_orb', 'soul_page', 'toll')   # magic: no shaft, no arc
PAL.setdefault('linen', ('#2a2622', '#4a443c', '#6e665a', '#948a7a', '#bab0a0'))


def new():
    return Sprite(PW, PH, PAL, light=LIGHT)


def flame_tail(S, tip, L, h, k, seed, ramp='glow_soul'):
    """soul fire streaming back from a point: a tapering tongue, ragged and flickering"""
    rng = np.random.default_rng(seed * 31 + k); x, y = tip
    w = lambda u: h * (1 - u) ** 0.8
    top, bot = [], []
    for j in range(7):
        u = j / 6; xx = x - L * u * (0.9 + 0.2 * rng.random()); wob = math.sin(k * 1.7 + j * 1.3) * 0.6 * u
        top.append((xx, y - w(u) - 0.2 + wob)); bot.append((xx, y + w(u) * 0.8 + wob))
    S.poly([(x + 1, y)] + top + bot[::-1], ramp, 3, shade='grad', gdir=(1, 0), grange=(1, 5), jag=0.2, seed=seed + k, line=False)


def soul_arrow(k):
    S = new(); x, y = PX, PY
    S.stroke([(x - 19, y), (x - 3, y)], 0.9, 'wood', 3, **FL)
    for dy in (-1, 1): S.stroke([(x - 19, y + dy * 0.6), (x - 16, y + dy * 0.6), (x - 14.5, y + dy * 0.2)], [1.0, 0.8, 0.4], 'cloth', 1, **FL)
    S.pix([(x - 19, y - 1.6), (x - 17.5, y + 1.6)], 'plum', 3)
    flame_tail(S, (x - 1, y), 10 + (k % 2), 2.2, k, 21)
    S.poly([(x + 0.5, y), (x - 2.5, y - 1.6), (x - 2, y), (x - 2.5, y + 1.6)], 'metal', 4, **MT); S.pix([(x, y)], 'silver', 5)
    S.pix([(x - 13 - 2 * (k % 2), y - 2 + (k % 3)), (x - 16 - k, y + 1.5)], 'glow_soul', 2 + (k % 2))
    return S.render(**STYLE)


def bone_bolt(k):
    S = new(); x, y = PX, PY
    for j in range(3):                                                   # the speed streak
        S.stroke([(x - 22 + 2 * ((k + j) % 2), y - 1.5 + 1.5 * j), (x - 15, y - 1.5 + 1.5 * j)], 0.5, 'bone', 1 + (j == 1), **FL)
    S.stroke([(x - 14, y), (x - 3, y)], 1.3, 'wood', 4, **FL)
    S.poly([(x - 14.5, y - 0.6), (x - 12, y - 2.2), (x - 11, y - 0.6)], 'leather', 3, **FL)
    S.poly([(x - 14.5, y + 0.6), (x - 12, y + 2.2), (x - 11, y + 0.6)], 'leather', 2, **FL)
    S.poly([(x + 0.5, y), (x - 3.5, y - 1.5), (x - 3, y), (x - 3.5, y + 1.5)], 'bone', 4, **BONE); S.pix([(x, y)], 'bone', 5)
    return S.render(**STYLE)


def bone_shard(k):
    S = new(); x, y = PX, PY
    flame_tail(S, (x - 1, y), 15 + (k % 2) * 2, 3.2, k, 28)
    S.stroke([(x - 17, y + 0.4), (x - 3, y - 0.2)], 1.0, 'bone', 3, **FL)
    S.poly([(x + 0.5, y - 0.3), (x - 4, y - 1.8), (x - 3, y + 0.2), (x - 4.5, y + 1.4)], 'bone', 4, **BONE); S.pix([(x, y - 0.3)], 'bone', 5)
    rng = np.random.default_rng(80 + k)
    for _ in range(3):                                                   # embers shed behind
        S.pix([(x - rng.uniform(10, 22), y + rng.uniform(-3, 3))], 'glow_soul', int(rng.choice((2, 3, 4))))
    return S.render(**STYLE)


def impact(kind):
    """the burst where it strikes: a flash, then what it is made of flies apart and the light lingers and fades"""
    out = []; x, y = PX, PY; glow = kind != 'bone_bolt'
    rng = np.random.default_rng({'soul_arrow': 3, 'bone_bolt': 5, 'bone_shard': 7}[kind])
    bits = [(rng.uniform(-2.9, -0.5) if rng.random() < 0.75 else rng.uniform(-0.5, 0.6), rng.uniform(2.5, 5.0)) for _ in range(7)]
    for f in range(6):
        S = new(); u = f / 5
        if f == 0:                                                       # the flash
            for a in (0, math.pi / 2, math.pi, -math.pi / 2):
                S.stroke([(x, y), (x + math.cos(a + 0.3) * 6, y + math.sin(a + 0.3) * 6)], [1.8, 0.4], 'glow_soul' if glow else 'bone', 5, **FL)
            S.ellipse((x, y), 2.2, 2.2, 'glow_soul' if glow else 'bone', 5, **FL)
        if f in (1, 2):                                                  # the burst ring
            r = 3 + 2.5 * f
            pts = [(x + math.cos(t) * r, y + math.sin(t) * r * 0.9) for t in np.linspace(0, 2 * math.pi, 15)[:-1]]
            S.pix(pts[::1 if f == 1 else 2], 'glow_soul' if glow else 'bone', 4 if f == 1 else 2)
            if glow: flame_tail(S, (x - 1, y), 5 - f, 2.6 - f * 0.6, f, 9)
        for a, sp in bits:                                               # splinters and chips flying out, then falling
            d = sp * (0.5 + f * 1.1); px_, py_ = x + math.cos(a) * d, y + math.sin(a) * d + 0.35 * f * f
            if f >= 1 and py_ < PH - 1:
                r = 'bone' if kind != 'soul_arrow' else ('wood' if rng.random() < 0.6 else 'metal')
                S.pix([(px_, py_)], r, 4 if f < 3 else 3)
                if f < 3: S.pix([(px_ - math.cos(a), py_ - math.sin(a))], r, 2)
        if glow and f >= 2:                                              # soul embers lingering, drifting up
            for j in range(6 - f):
                S.pix([(x + rng.uniform(-6, 4), y - f * 1.2 + rng.uniform(-4, 3))], 'glow_soul', int(rng.choice((2, 3, 4))) if f < 4 else 2)
        if not glow and f >= 1:                                          # a puff of bone dust
            for j in range(5):
                a = j * 1.3 + f; S.pix([(x - 1 + math.cos(a) * (2 + f), y + math.sin(a) * (1.5 + f * 0.6))], 'bone', 2 if f < 4 else 1)
        out.append(S.render(**STYLE))
    return out


# ------------------------------------------------------------ the wisps' soul fire
def soul_flame(k):
    """the Soul flame's bolt: a ball of soul fire with a white-hot core, its fire streaming back and flickering"""
    S = new(); x, y = PX - 2, PY
    flame_tail(S, (x - 1, y), 11 + (k % 2) * 2, 2.8, k, 41)
    S.ellipse((x, y), 2.6, 2.4, 'glow_soul', 4, shade='grad', gdir=(-1, 0), grange=(3, 5), jag=0.15, seed=42 + k, line=False)
    S.pix([(x, y), (x + 1, y)], 'glow_soul', 5)
    rng = np.random.default_rng(43 + k)
    for _ in range(3): S.pix([(x - rng.uniform(8, 17), y + rng.uniform(-3, 3))], 'glow_soul', int(rng.choice((2, 3))))
    return S.render(**STYLE)


SKULL_FIRE = ['.33443.', '3444443', '344..4.', '344.44.', '.3444.3', '..3.3..']


def skull_fire(k):
    """the Skull lantern's bolt: a skull made of soul fire, its flames streaming back off the crown"""
    S = new(); x, y = PX - 3, PY
    flame_tail(S, (x - 2, y - 1), 13 + (k % 2) * 2, 3.2, k, 51)
    key = {'2': ('glow_soul', 2), '3': ('glow_soul', 3), '4': ('glow_soul', 4)}
    S.tpl(SKULL_FIRE, (round(x - 3), round(y - 3)), key)
    S.pix([(x + 1, y - 1)], 'glow_soul', 5)
    rng = np.random.default_rng(53 + k)
    for _ in range(3): S.pix([(x - rng.uniform(9, 18), y + rng.uniform(-3, 2))], 'glow_soul', int(rng.choice((2, 3))))
    return S.render(**STYLE)


def soul_spark(k):
    """the Lost soul's spark: a small bright star of soul light, twinkling, with a thin ghostly trail"""
    S = new(); x, y = PX - 1, PY
    S.stroke([(x - 14, y + 0.6 * math.sin(k * 1.6)), (x - 7, y - 0.4 * math.sin(k * 1.6)), (x - 1, y)], [0.5, 1.0, 1.6], 'glow_ghost', 3,
             shade='grad', gdir=(1, 0), grange=(1, 4), jag=0.1, line=False)
    S.ellipse((x, y), 1.4, 1.4, 'glow_soul', 4, shade='flat', jag=0.0, line=False); S.pix([(x, y)], 'glow_soul', 5)
    r = 3 if k % 2 == 0 else 2
    S.pix([(x - r, y), (x + r, y), (x, y - r), (x, y + r)], 'glow_soul', 3 if k % 2 == 0 else 4)
    return S.render(**STYLE)


# ------------------------------------------------------------ the casters' bolts
def soul_smoke(k):
    """the Censer bearer's bolt: a ball of soul smoke with a bright heart, puffs trailing off behind and curling"""
    S = new(); x, y = PX - 3, PY
    for j in range(4):
        px_ = x - 4 - j * 3.6; py_ = y + 1.2 * math.sin(k * 1.6 + j * 1.1); r = 2.4 - j * 0.45
        S.ellipse((px_, py_), r, r * 0.9, 'glow_ghost', 3 - (j > 1), shade='grad', gdir=(1, -1), grange=(1, 3), jag=0.25, seed=60 + j + k, line=False)
    S.ellipse((x, y), 3.0, 2.7, 'glow_ghost', 4, shade='grad', gdir=(0.6, -1), grange=(2, 4), jag=0.25, seed=64 + k, line=False)
    S.ellipse((x + 0.5, y - 0.3), 1.5, 1.3, 'glow_soul', 4, shade='grad', gdir=(0, -1), grange=(3, 5), jag=0.2, seed=66 + k, line=False)
    S.pix([(x + 1, y - 1)], 'glow_soul', 5)
    return S.render(**STYLE)


def blood_bolt(k):
    """the Masked cultist's bolt: a gout of blood flung from the bowl, a thinning tail and drops shed behind it"""
    S = new(); x, y = PX - 2, PY; w = math.sin(k * 1.7)
    S.stroke([(x - 12 - (k % 2), y + 0.5 * w), (x - 6, y - 0.3 * w), (x - 1, y)], [0.4, 1.4, 2.4], 'crimson', 2,
             shade='grad', gdir=(1, 0), grange=(1, 3), jag=0.12, line=False)
    S.ellipse((x, y), 2.4, 2.1, 'crimson', 3, shade='grad', gdir=(-0.5, 1), grange=(2, 4), jag=0.1, seed=71 + k, line=False)
    S.pix([(x + 0.5, y - 1)], 'sinew', 4)
    rng = np.random.default_rng(73 + k)
    for _ in range(3): S.pix([(x - rng.uniform(5, 14), y + rng.uniform(-2.5, 2.5))], 'crimson', int(rng.choice((2, 3))))
    return S.render(**STYLE)


def soul_orb(k):
    """the High priest's bolt: a big orb of soul light with a white heart, sparks circling it, a short flame behind"""
    S = new(); x, y = PX - 3, PY
    flame_tail(S, (x - 2, y), 9 + (k % 2), 2.4, k, 81)
    S.ellipse((x, y), 3.2, 3.0, 'glow_soul', 4, shade='grad', gdir=(-0.6, -1), grange=(3, 5), jag=0.1, seed=82 + k, line=False)
    S.ellipse((x + 0.4, y - 0.4), 1.4, 1.3, 'glow_soul', 5, shade='flat', jag=0.0, line=False)
    for j in range(4):
        a = k * math.pi / 8 + j * math.pi / 2
        S.pix([(x + math.cos(a) * 5.2, y + math.sin(a) * 3.6)], 'glow_soul', 4 if math.sin(a) > 0 else 3)
    return S.render(**STYLE)


def soul_page(k):
    """the Bone bishop's bolt: a page torn from the tome, flapping as it flies, its lines lit and its edge burning"""
    S = new(); x, y = PX - 3, PY; fl = (0, 1.2, 0, -1.2)[k]
    flame_tail(S, (x - 3, y), 8 + (k % 2) * 2, 2.2, k, 91)
    S.poly([(x - 3, y - 2.5 - fl * 0.5), (x + 2.5, y - 2 + fl), (x + 3, y + 2.5 - fl * 0.3), (x - 2.5, y + 2.2 + fl * 0.6)], 'linen', 4, **FL)
    for j in range(2): S.stroke([(x - 1.8, y - 0.8 + j * 1.6 + fl * 0.3), (x + 1.6, y - 0.5 + j * 1.6 + fl * 0.3)], 0.5, 'glow_soul', 4, **FL)
    S.pix([(x + 3, y + 2 - fl * 0.3)], 'glow_soul', 5)
    return S.render(**STYLE)


def toll(k):
    """the Bell keeper's bolt: the toll of the funeral bell, three rings of sound rolling forward, pulsing"""
    S = new(); x, y = PX - 2, PY
    for j in range(3):
        r = 2.5 + j * 2.6 + (k % 2) * 0.6
        pts = [(x - 6 + r * math.cos(t), y + r * 1.25 * math.sin(t)) for t in np.linspace(-1.0, 1.0, 7)]
        S.stroke(pts, 1.0 if j == 0 else 0.8, 'gold', min(4, (4, 3, 2)[j] + (k % 2 == 0)), **FL)
    S.pix([(x - 6, y)], 'gold', 4)
    return S.render(**STYLE)


def blood_impact():
    """the blood bursting on the target: a red splash, drops flying out and falling"""
    out = []; x, y = PX, PY; rng = np.random.default_rng(29)
    sp = [(rng.uniform(-2.9, 0.6), rng.uniform(2.5, 5.5)) for _ in range(9)]
    for f in range(6):
        S = new()
        if f == 0:
            S.ellipse((x, y), 2.6, 2.4, 'crimson', 4, **FL); S.pix([(x, y)], 'sinew', 4)
            for a in (0.3, 1.9, 3.4, 4.9): S.stroke([(x, y), (x + math.cos(a) * 5, y + math.sin(a) * 5)], [1.6, 0.4], 'crimson', 3, **FL)
        if f in (1, 2): S.ellipse((x, y + f * 0.5), 2.2 - 0.5 * f, 1.6 - 0.3 * f, 'crimson', 2, **FL)
        for a, v in sp:
            d = v * (0.5 + f * 1.1); px_, py_ = x + math.cos(a) * d, y + math.sin(a) * d + 0.45 * f * f
            if f >= 1 and py_ < PH - 1: S.pix([(px_, py_)], 'crimson', 3 if f < 3 else 2)
        out.append(S.render(**STYLE))
    return out


def toll_impact():
    """the toll striking: a gold flash, then two rings of sound spreading out and fading"""
    out = []; x, y = PX, PY
    for f in range(6):
        S = new()
        if f == 0: S.ellipse((x, y), 2.2, 2.2, 'gold', 4, **FL)
        for j in range(2):
            r = 2 + 3 * f - j * 3
            if r > 1 and f < 5:
                pts = [(x + r * math.cos(t), y + r * math.sin(t) * 0.9) for t in np.linspace(0, 2 * math.pi, 9 + 2 * int(r))[:-1]]
                S.pix(pts[::1 if f < 3 else 2], 'gold', max(1, 4 - f - j))
        out.append(S.render(**STYLE))
    return out


def soul_impact(kind):
    """soul fire bursting on the target: a flash, a ring of soul light, sparks flying out and falling, embers
    lingering and drifting up as the light fades"""
    out = []; x, y = PX, PY; rng = np.random.default_rng({'soul_flame': 13, 'skull_fire': 15, 'soul_spark': 17, 'soul_smoke': 19, 'soul_orb': 21, 'soul_page': 23}[kind])
    sp = [(rng.uniform(-2.8, 0.9), rng.uniform(2.5, 5.0)) for _ in range(8 if kind != 'soul_spark' else 6)]
    big = kind != 'soul_spark'
    for f in range(6):
        S = new()
        if f == 0:
            for a in (0, math.pi / 2, math.pi, -math.pi / 2):
                S.stroke([(x, y), (x + math.cos(a + 0.3) * (6 if big else 4), y + math.sin(a + 0.3) * (6 if big else 4))], [1.8, 0.4], 'glow_soul', 5, **FL)
            S.ellipse((x, y), 2.4 if big else 1.6, 2.4 if big else 1.6, 'glow_soul', 5, **FL)
        if f in (1, 2):
            r = 3 + 2.5 * f
            pts = [(x + math.cos(t) * r, y + math.sin(t) * r * 0.9) for t in np.linspace(0, 2 * math.pi, 15)[:-1]]
            S.pix(pts[::1 if f == 1 else 2], 'glow_soul', 4 if f == 1 else 2)
            if big: S.ellipse((x, y), 2.0 - 0.6 * f, 1.8 - 0.5 * f, 'glow_soul', 4, shade='grad', gdir=(0, -1), grange=(3, 5), jag=0.2, line=False)
        if kind == 'skull_fire' and f in (1, 2):                         # the fire skull's two eyes, staring as it bursts
            S.pix([(x, y - 1), (x + 2, y - 1)], 'glow_soul', 5)
        for a, v in sp:                                                  # sparks flying out, then falling
            d = v * (0.5 + f * 1.1); px_, py_ = x + math.cos(a) * d, y + math.sin(a) * d + 0.35 * f * f
            if f >= 1 and py_ < PH - 1:
                S.pix([(px_, py_)], 'glow_soul', 4 if f < 3 else 3)
                if f < 3: S.pix([(px_ - math.cos(a), py_ - math.sin(a))], 'glow_soul', 2)
        if f >= 2:                                                       # embers lingering, drifting up
            for j in range(6 - f):
                S.pix([(x + rng.uniform(-6, 4), y - f * 1.2 + rng.uniform(-4, 3))], 'glow_soul', int(rng.choice((2, 3, 4))) if f < 4 else 2)
        out.append(S.render(**STYLE))
    return out


FLY = dict(soul_arrow=soul_arrow, bone_bolt=bone_bolt, bone_shard=bone_shard, soul_flame=soul_flame, skull_fire=skull_fire, soul_spark=soul_spark,
           soul_smoke=soul_smoke, blood_bolt=blood_bolt, soul_orb=soul_orb, soul_page=soul_page, toll=toll)
SPEED = dict(soul_arrow=260.0, bone_bolt=300.0, bone_shard=240.0)                 # scene px/s in the previews; magic bolts 220
SPEED.update({k: 220.0 for k in SOUL})


def frames(kind):
    imp = blood_impact() if kind == 'blood_bolt' else toll_impact() if kind == 'toll' else soul_impact(kind) if kind in SOUL else impact(kind)
    return [FLY[kind](k) for k in range(4)], imp


def save(out, kind):
    os.makedirs(out, exist_ok=True)
    fly, imp = frames(kind); cols = max(len(fly), len(imp))
    sheet = Image.new('RGBA', (PW * cols, PH * 2)); esh = Image.new('RGB', (PW * cols, PH * 2))
    for r, row in enumerate((fly, imp)):
        for c, (im, em) in enumerate(row):
            sheet.alpha_composite(im, (c * PW, r * PH)); esh.paste(em.convert('RGB'), (c * PW, r * PH))
    sheet.save(f'{out}/{kind}.png'); esh.save(f'{out}/{kind}_e.png')
    meta = dict(w=PW, h=PH, pivot=[PX, PY], facing='right',
                states=dict(fly=dict(row=0, frames=len(fly), fps=12, loop=True), impact=dict(row=1, frames=len(imp), fps=14, loop=False)))
    json.dump(meta, open(f'{out}/{kind}.json', 'w'), indent=1)
    gf = [Image.new('RGBA', (PW, PH), (6, 52, 74, 255)) for _ in fly + imp]
    for g, (im, _) in zip(gf, fly * 1 + imp): g.alpha_composite(im)
    gf = [g.resize((PW * 6, PH * 6), Image.NEAREST) for g in gf]
    gf[0].save(f'{out}/{kind}.gif', save_all=True, append_images=gf[1:], duration=[83] * len(fly) + [71] * len(imp), loop=0)


def load_all():
    """the projectiles for the scene previews"""
    out = {}
    for kind in NAMES:
        fly, imp = frames(kind)
        out[kind] = dict(fly=[im for im, _ in fly], impact=[im for im, _ in imp], pivot=(PX, PY), ipivot=(PX, PY), speed=SPEED[kind],
                         arc=0.0 if kind in SOUL else 1.0 if kind != 'bone_bolt' else 0.3)
    return out


if __name__ == '__main__':
    for kind in NAMES: save(sys.argv[1], kind)
