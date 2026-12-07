"""The living's projectiles (Frostgrave): separate sprites, like the bone archers' (scenes/anim_projectiles.py), but
flying left, at the dead. The attack JSON of the unit names its projectile and the point it leaves from (`emit`, from
cx/foot) on the hit frame.

  warden_bolt   the Pass warden's crossbow bolt: short and heavy, a steel point, grey vanes
  ranger_arrow  the Snow ranger's arrow: a long ash shaft, white goose fletching, a narrow steel head
  holy_light    the Holy sister's bolt: a ball of holy light with a white heart, its light streaming back, sparkles
  scout_arrow   the Ashen Hamlet's Archer scout's arrow: a shorter shaft, ochre fletching, a steel head
  lantern_flame the Lantern Priest's purifying flame: a bigger ball of holy light, a long streaming tail, sparkles
  xbow_bolt     the Greywall arbalester's quarrel: heavier than the warden's, a square steel head, black iron vanes
  sapper_bomb   the siege sapper's bomb: a round iron ball tumbling, its fuse spitting sparks; bursts into fire and smoke
                (its own frame: 32x32, the pivot at the bomb's centre, so the burst has room)
  hero_hunter_axe the monster hunter's thrown hand axe (review 1402): the same silvered axe as in his right hand,
                spinning end over end; bites in, bone chips fly (its own 32x32 frame, the pivot at the axe's centre)
  exorcist_light the Sunlit Exorcist's beam of noon: a hard white-gold sun with short rays, a straight bright trail

Each has two rows: fly (4 frames, 12 fps, loop) and impact (6 frames, 14 fps, once). Frames are 32x24 and are stored
facing left: the pivot (the projectile's point, and the centre of the impact) is at (7, 12).
usage: python scenes/anim_projectiles_living.py <out dir>"""
import sys, os, math, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image
from pixel.drawn import Sprite
from scenes.living import LPAL, LIGHT_L, STYLE, FL, MT, GLOW
from scenes.anim_projectiles import flame_tail

PW, PH = 32, 24
PX, PY = 24, 12                              # drawn facing right ...
PIVOT = (PW - 1 - PX, PY)                    # ... stored facing left
NAMES = ('warden_bolt', 'ranger_arrow', 'holy_light', 'scout_arrow', 'lantern_flame', 'xbow_bolt', 'exorcist_light', 'sapper_bomb', 'hero_hunter_axe')
SPEED = dict(warden_bolt=300.0, ranger_arrow=260.0, holy_light=220.0, scout_arrow=270.0, lantern_flame=200.0, xbow_bolt=320.0, exorcist_light=240.0, sapper_bomb=150.0, hero_hunter_axe=230.0)
ARC = dict(warden_bolt=0.3, ranger_arrow=1.0, holy_light=0.0, scout_arrow=0.9, lantern_flame=0.0, xbow_bolt=0.2, exorcist_light=0.0, sapper_bomb=2.5, hero_hunter_axe=0.6)


def new():
    return Sprite(PW, PH, LPAL, light=LIGHT_L)


def flip(layer):
    img, em = layer
    return img.transpose(Image.FLIP_LEFT_RIGHT), em.transpose(Image.FLIP_LEFT_RIGHT)


def warden_bolt(k):
    S = new(); x, y = PX, PY
    S.stroke([(x - 14, y), (x - 3, y)], 1.3, 'wood', 4, **FL)
    S.poly([(x - 14.5, y - 0.6), (x - 12, y - 2.2), (x - 11, y - 0.6)], 'white', 2, **FL)
    S.poly([(x - 14.5, y + 0.6), (x - 12, y + 2.2), (x - 11, y + 0.6)], 'white', 1, **FL)
    S.poly([(x + 0.5, y), (x - 3.5, y - 1.5), (x - 3, y), (x - 3.5, y + 1.5)], 'steel', 3, **MT); S.pix([(x, y)], 'steel', 5)
    return flip(S.render(**STYLE))


def ranger_arrow(k):
    S = new(); x, y = PX, PY
    S.stroke([(x - 20, y), (x - 3, y)], 0.9, 'wood', 4, **FL)
    for dy in (-1, 1):                                                   # white fletching, flickering a little in flight
        S.stroke([(x - 20, y + dy * 0.6), (x - 17, y + dy * (0.6 + 0.4 * ((k + (dy > 0)) % 2))), (x - 15, y + dy * 0.2)], [1.0, 0.8, 0.4], 'white', 4 if dy < 0 else 3, **FL)
    S.pix([(x - 20.5, y)], 'wood', 2)                                    # the nock
    S.poly([(x + 0.5, y), (x - 3, y - 1.3), (x - 2.4, y), (x - 3, y + 1.3)], 'steel', 3, **MT); S.pix([(x, y)], 'steel', 5)
    return flip(S.render(**STYLE))


def holy_light(k):
    S = new(); x, y = PX - 2, PY
    flame_tail(S, (x - 1, y), 11 + (k % 2) * 2, 2.6, k, 51, ramp='glow_holy')
    S.ellipse((x, y), 2.7, 2.5, 'glow_holy', 4, shade='grad', gdir=(-0.6, -1), grange=(3, 5), jag=0.1, seed=52 + k, line=False)
    S.ellipse((x + 0.3, y - 0.3), 1.2, 1.1, 'glow_holy', 5, shade='flat', jag=0.0, line=False)
    for j in range(4):                                                   # a sparkle turning about it
        a = k * math.pi / 8 + j * math.pi / 2; r = 4.6 if j % 2 else 3.8
        S.pix([(x + math.cos(a) * r, y + math.sin(a) * r)], 'glow_holy', 4 if j % 2 else 3)
    rng = np.random.default_rng(53 + k)
    for _ in range(3): S.pix([(x - rng.uniform(8, 17), y + rng.uniform(-3, 3))], 'glow_holy', int(rng.choice((2, 3))))
    return flip(S.render(**STYLE))



def scout_arrow(k):
    S = new(); x, y = PX, PY
    S.stroke([(x - 17, y), (x - 3, y)], 0.9, 'wood', 4, **FL)
    for dy in (-1, 1):                                                   # ochre fletching, flickering a little in flight
        S.stroke([(x - 17, y + dy * 0.6), (x - 14.5, y + dy * (0.6 + 0.4 * ((k + (dy > 0)) % 2))), (x - 13, y + dy * 0.2)], [1.0, 0.8, 0.4], 'ochre', 4 if dy < 0 else 3, **FL)
    S.pix([(x - 17.5, y)], 'wood', 2)                                    # the nock
    S.poly([(x + 0.5, y), (x - 3, y - 1.3), (x - 2.4, y), (x - 3, y + 1.3)], 'steel', 3, **MT); S.pix([(x, y)], 'steel', 5)
    return flip(S.render(**STYLE))


def lantern_flame(k):
    S = new(); x, y = PX - 2, PY
    flame_tail(S, (x - 1.5, y), 14 + (k % 2) * 2, 3.4, k, 61, ramp='glow_holy')
    S.ellipse((x, y), 3.5, 3.2, 'glow_holy', 4, shade='grad', gdir=(-0.6, -1), grange=(3, 5), jag=0.1, seed=62 + k, line=False)
    S.ellipse((x + 0.4, y - 0.4), 1.6, 1.4, 'glow_holy', 5, shade='flat', jag=0.0, line=False)
    for j in range(6):                                                   # sparkles turning about it
        a = k * math.pi / 10 + j * math.pi / 3; r = 5.6 if j % 2 else 4.6
        S.pix([(x + math.cos(a) * r, y + math.sin(a) * r)], 'glow_holy', 4 if j % 2 else 3)
    rng = np.random.default_rng(63 + k)
    for _ in range(4): S.pix([(x - rng.uniform(9, 20), y + rng.uniform(-3.5, 3.5))], 'glow_holy', int(rng.choice((2, 3))))
    return flip(S.render(**STYLE))


def xbow_bolt(k):
    S = new(); x, y = PX, PY
    S.stroke([(x - 13, y), (x - 3.5, y)], 1.6, 'wood', 3, **FL)
    S.poly([(x - 13.5, y - 0.7), (x - 11, y - 2.4), (x - 10, y - 0.7)], 'iron', 3, **FL)
    S.poly([(x - 13.5, y + 0.7), (x - 11, y + 2.4), (x - 10, y + 0.7)], 'iron', 2, **FL)
    S.poly([(x + 1.0, y - 0.5), (x + 1.0, y + 0.5), (x - 4.0, y + 1.6), (x - 4.0, y - 1.6)], 'steel', 3, **MT); S.pix([(x + 0.5, y)], 'steel', 5)
    return flip(S.render(**STYLE))


def exorcist_light(k):
    S = new(); x, y = PX - 1, PY
    S.stroke([(x - 18, y), (x - 2, y)], [0.6, 2.4], 'glow_holy', 3, **FL)                                # a straight trail of noon
    S.stroke([(x - 12, y), (x - 2, y)], [0.4, 1.2], 'glow_holy', 4, **FL)
    for j in range(8):                                                   # short rays, turning
        a = k * math.pi / 16 + j * math.pi / 4; r0, r1 = 3.6, 5.4 + (j % 2)
        S.stroke([(x + math.cos(a) * r0, y + math.sin(a) * r0), (x + math.cos(a) * r1, y + math.sin(a) * r1)], 0.6, 'glow_holy', 4 if j % 2 else 3, **FL)
    S.ellipse((x, y), 3.2, 3.2, 'glow_holy', 4, shade='grad', gdir=(-0.6, -1), grange=(4, 5), jag=0.05, seed=72 + k, line=False)
    S.ellipse((x + 0.3, y - 0.3), 1.5, 1.5, 'glow_holy', 5, shade='flat', jag=0.0, line=False)
    return flip(S.render(**STYLE))


BW, BH, BX, BY = 32, 32, 16, 19                   # the bomb's own frame, drawn facing right; its centre is the pivot
PIVOTS = dict(sapper_bomb=(BW - 1 - BX, BY), hero_hunter_axe=(BW - 1 - BX, BY))


def _bnew():
    return Sprite(BW, BH, LPAL, light=LIGHT_L)


def sapper_bomb(k):
    S = _bnew(); x, y = BX, BY; a = -2.2 + k * math.pi / 2                 # it tumbles: the fuse goes round
    rng = np.random.default_rng(80 + k)
    for j in range(5):                                                   # sparks streaming behind it
        S.pix([(x - 3.5 - j * 2.2 + rng.uniform(-0.6, 0.6), y + rng.uniform(-1.6, 1.6))], 'glow_fire', (4, 4, 3, 3, 2)[j])
    S.ellipse((x, y), 3.2, 3.2, 'iron', 3, **dict(MT, jag=0.0)); S.pix([(x - 1.1, y - 1.2)], 'iron', 5)          # rev2: a pixel bigger, round
    n = (x + math.cos(a) * 3.2, y + math.sin(a) * 3.2); e = (x + math.cos(a) * 5.2, y + math.sin(a) * 5.2)
    S.stroke([n, e], 0.6, 'linen', 2, **FL)
    S.ellipse(e, 1.1, 1.1, 'glow_fire', 4, **GLOW((0, -1), (3, 5)))
    return flip(S.render(**STYLE))


def _anew():
    """the hunter's axe is drawn at the hunter's own scale (K 1.3), so it is the same size as the axe in his hand (review
    1433: "make larger, like original axe"); design coordinates are the frame's divided by K"""
    from scenes.living_designs_warrant import K
    return Sprite(BW / K, BH / K, LPAL, light=LIGHT_L, k=K), K                # the canvas stays BW x BH


def hero_hunter_axe(k):
    """the hunter's hand axe in flight, end over end (a quarter turn a frame, forward over the top), its centre on the
    pivot; a faint silver trail of its last turn"""
    from scenes.living_designs_warrant import hand_axe
    S, K = _anew(); x, y = BX / K, BY / K; a = -math.pi / 2 + k * math.pi / 2; L = 7.5
    c = (x - math.cos(a) * L * 0.45, y - math.sin(a) * L * 0.45)        # the hand's place, so the axe turns about its middle
    hand_axe(S, c, a, L=L)
    return flip(S.render(**STYLE))


def axe_bite():
    """the axe bites in, blade first, and judders; bone chips fly back and fall (no white flash), then it drops away"""
    from scenes.living_designs_warrant import hand_axe
    out = []; rng = np.random.default_rng(11)
    bits = [(rng.uniform(-2.8, -1.2), rng.uniform(2.5, 5.0)) for _ in range(7)]
    for f in range(6):
        S, K = _anew(); x, y = BX / K, BY / K
        if f < 4:
            a = 0.25 + (0.12, -0.08, 0.05, 0.0)[f]; c = (x - 5.5 + 0.4 * f, y - 2.5 + 0.5 * f)
            hand_axe(S, c, a if f < 3 else 0.9, L=7.5)
        for a, sp in bits:
            d = sp * (0.5 + f * 1.1); px_, py_ = x + 1 + math.cos(a) * d, y + math.sin(a) * d + 0.35 * f * f
            if py_ * K < BH - 1: S.pix([(px_, py_)], 'bone', 4 if f < 3 else 3)
        out.append(flip(S.render(**STYLE)))
    return out


def draw_burst(S, x, y, f, seed=90, ground=None):
    """the bomb going off at (x, y), frame f of 7: a white-hot flash, a ball of fire that swells and rises, iron and
    earth flung out, then black smoke rolling up and embers falling (on any layer: the bomb's sprite, a death row)"""
    rng = np.random.default_rng(seed); lo = ground if ground is not None else BH - 1
    bits = [(rng.uniform(-3.0, -0.15), rng.uniform(3.5, 6.0)) for _ in range(10)]
    puffs = [(rng.uniform(-5, 5), rng.uniform(-2, 1), rng.uniform(2.6, 3.8)) for _ in range(5)]
    er = np.random.default_rng(seed + 10 + f)
    if f >= 2:                                                           # smoke, rolling up
        for dx, dy, r in puffs:
            rr = r * min(1.0, 0.5 + 0.18 * f); cy = y - 2 - f * 1.6 + dy
            S.ellipse((x + dx * (0.6 + 0.12 * f), cy), rr, rr * 0.9, 'soot', 2 if f < 5 else 1, shade='grad', gdir=(-0.6, -1), grange=(1, 3),
                      jag=0.25, seed=seed + 1 + f, line=False)
    if f == 0:
        S.ellipse((x, y), 4.5, 4.0, 'glow_fire', 5, shade='flat', jag=0.1, seed=seed + 2, line=False)
        for t in np.linspace(0, 2 * math.pi, 9)[:-1]:
            S.stroke([(x + math.cos(t) * 3, y + math.sin(t) * 3), (x + math.cos(t) * 8, y + math.sin(t) * 7)], [1.4, 0.3], 'glow_fire', 5, **FL)
    if 1 <= f <= 4:                                                      # the fireball, swelling, rising, cooling
        r = (6.0, 7.5, 7.0, 5.0)[f - 1]; cy = y - (0.5, 2.0, 3.5, 5.0)[f - 1]
        S.ellipse((x, cy), r, r * 0.85, 'glow_fire', (4, 4, 3, 3)[f - 1], shade='grad', gdir=(0, -1), grange=((3, 5), (3, 5), (2, 4), (2, 3))[f - 1],
                  jag=0.3, seed=seed + 3 + f, line=False)
        if f <= 2: S.ellipse((x, cy + 0.5), r * 0.45, r * 0.4, 'glow_fire', 5, shade='flat', jag=0.2, seed=seed + 7 + f, line=False)
    for a, sp in bits:                                                   # iron and earth flung out, falling
        d = sp * (0.6 + f * 1.2); px_, py_ = x + math.cos(a) * d, y + math.sin(a) * d + 0.45 * f * f
        if f >= 1 and py_ < lo: S.pix([(px_, py_)], 'glow_fire' if f < 3 else 'iron', 4 if f < 3 else 3)
    if f >= 4:                                                           # embers drifting down
        for j in range(6 - f + 2):
            S.pix([(x + er.uniform(-8, 8), min(lo - 1, y - 6 + er.uniform(-4, 6) + f))], 'glow_fire', int(er.choice((2, 3))))


def bomb_burst():
    out = []
    for f in range(7):
        S = _bnew(); draw_burst(S, BX, BY, f); out.append(flip(S.render(**STYLE)))
    return out


def impact(kind):
    """where it strikes the dead. Bolt and arrow: no white flash (review 20261201-1706), only splinters and bone chips
    flying and falling and a puff of bone dust. Holy light (approved as it is): a flash, a ring, its motes rising"""
    if kind == 'sapper_bomb': return bomb_burst()
    if kind == 'hero_hunter_axe': return axe_bite()
    out = []; x, y = PX, PY; holy = kind in ('holy_light', 'lantern_flame', 'exorcist_light'); fl = 'glow_holy' if holy else 'white'
    rng = np.random.default_rng({'hero_hunter_axe': 11, 'warden_bolt': 5, 'ranger_arrow': 3, 'holy_light': 7, 'scout_arrow': 4, 'lantern_flame': 8, 'xbow_bolt': 6, 'exorcist_light': 9}[kind])
    bits = [(rng.uniform(-2.9, -0.5) if rng.random() < 0.75 else rng.uniform(-0.5, 0.6), rng.uniform(2.5, 5.0)) for _ in range(8 if holy else 7)]
    for f in range(6):
        S = new()
        if holy and f == 0:
            for a in (0, math.pi / 2, math.pi, -math.pi / 2):
                S.stroke([(x, y), (x + math.cos(a + 0.3) * 6, y + math.sin(a + 0.3) * 6)], [1.8, 0.4], fl, 5, **FL)
            S.ellipse((x, y), 2.3, 2.3, fl, 5, **FL)
        if holy and f in (1, 2):
            r = 3 + 2.5 * f
            pts = [(x + math.cos(t) * r, y + math.sin(t) * r * 0.9) for t in np.linspace(0, 2 * math.pi, 15)[:-1]]
            S.pix(pts[::1 if f == 1 else 2], fl, 4 if f == 1 else 2)
            S.ellipse((x, y), 2.0 - 0.6 * f, 1.8 - 0.5 * f, 'glow_holy', 4, shade='grad', gdir=(0, -1), grange=(3, 5), jag=0.2, line=False)
        for a, sp in bits:                                               # what flies apart, then falls
            d = sp * (0.5 + f * 1.1); px_, py_ = x + math.cos(a) * d, y + math.sin(a) * d + 0.35 * f * f
            if f >= (1 if holy else 0) and py_ < PH - 1:
                r = 'glow_holy' if holy else ('wood' if rng.random() < 0.4 else 'bone')
                S.pix([(px_, py_)], r, 4 if f < 3 else 3)
                if f < 3: S.pix([(px_ - math.cos(a), py_ - math.sin(a))], r, 2)
        if holy and f >= 2:                                              # holy motes rising off the burn
            for j in range(6 - f):
                S.pix([(x + rng.uniform(-6, 4), y - f * 1.4 + rng.uniform(-4, 3))], 'glow_holy', int(rng.choice((2, 3, 4))) if f < 4 else 2)
        if not holy:                                                     # a puff of bone dust
            for j in range(5):
                a = j * 1.3 + f; S.pix([(x - 1 + math.cos(a) * (2 + f), y + math.sin(a) * (1.5 + f * 0.6))], 'bone', 2 if f < 4 else 1)
        out.append(flip(S.render(**STYLE)))
    return out


FLY = dict(warden_bolt=warden_bolt, ranger_arrow=ranger_arrow, holy_light=holy_light, scout_arrow=scout_arrow, lantern_flame=lantern_flame,
           xbow_bolt=xbow_bolt, exorcist_light=exorcist_light, sapper_bomb=sapper_bomb, hero_hunter_axe=hero_hunter_axe)


def frames(kind):
    return [FLY[kind](k) for k in range(4)], impact(kind)


def save(out, kind):
    os.makedirs(out, exist_ok=True)
    fly, imp = frames(kind); cols = max(len(fly), len(imp)); PW, PH = (BW, BH) if kind in PIVOTS else (globals()['PW'], globals()['PH'])   # (the bomb's frame is bigger)
    sheet = Image.new('RGBA', (PW * cols, PH * 2)); esh = Image.new('RGB', (PW * cols, PH * 2))
    for r, row in enumerate((fly, imp)):
        for c, (im, em) in enumerate(row):
            sheet.alpha_composite(im, (c * PW, r * PH)); esh.paste(em.convert('RGB'), (c * PW, r * PH))
    sheet.save(f'{out}/{kind}.png'); esh.save(f'{out}/{kind}_e.png')
    meta = dict(w=PW, h=PH, pivot=list(PIVOTS.get(kind, PIVOT)), facing='left',
                states=dict(fly=dict(row=0, frames=len(fly), fps=12, loop=True), impact=dict(row=1, frames=len(imp), fps=14, loop=False)))
    json.dump(meta, open(f'{out}/{kind}.json', 'w'), indent=1)
    gf = [Image.new('RGBA', (PW, PH), (6, 52, 74, 255)) for _ in fly + imp]
    for g, (im, _) in zip(gf, fly + imp): g.alpha_composite(im)
    gf = [g.resize((PW * 6, PH * 6), Image.NEAREST) for g in gf]
    gf[0].save(f'{out}/{kind}.gif', save_all=True, append_images=gf[1:], duration=[83] * len(fly) + [71] * len(imp), loop=0)


def load_all():
    out = {}
    for kind in NAMES:
        fly, imp = frames(kind)
        out[kind] = dict(fly=[im for im, _ in fly], impact=[im for im, _ in imp], pivot=PIVOTS.get(kind, PIVOT), ipivot=PIVOTS.get(kind, PIVOT), speed=SPEED[kind], arc=ARC[kind])
    return out


if __name__ == '__main__':
    for kind in NAMES: save(sys.argv[1], kind)
