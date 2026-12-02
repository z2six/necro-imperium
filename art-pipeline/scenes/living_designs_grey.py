"""Greywall's living foes: two designs (A, B) for each of the 7 human enemies and 2 bosses of region 3, the kingdom's last
wall under a crimson eclipse. Same house style and rules as Frostgrave and the Ashen Hamlet (scenes/living_designs.py,
scenes/living_designs_ash.py): no outline, 2-3 tones per material, dark eyes, only fire and holy gold glow. Greywall's
colours: blued iron and black, the wall's crimson, a pale grey tower on the shields; the Dawn church's white and gold
for the templar and the exorcist. Mostly armoured: big plate shapes, helms, shields. Drawn facing right, flipped.
usage: python scenes/living_designs_grey.py <out dir> [unit ...]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image
from scenes.living import *
from scenes.living import _dir, LPAL
from scenes.living_designs import J_
from scenes.living_designs_ash import nasal_helm, mail_coif, kite_shield, lantern, club, fuel_keg, soft_elbow, skirt_of, LegsInRobe
import scenes.undead as UD

LPAL.update(
    iron=('#0e1014', '#1a1e24', '#2a3038', '#3e4650', '#58626e', '#7a8592'),       # blued, blackened plate
    wallgrey=('#22242a', '#3a3c44', '#565a62', '#767a82', '#9a9ea6', '#c4c6cc'),    # the wall's stone, the tower emblem
    plume=('#2a0408', '#520a12', '#7e1420', '#a8222e', '#cc3a44', '#e8646a'),
)



def px_line(S, pts, r, tone):
    """a clean 1-px line (Bresenham between the corner pixels): never broken, never doubled at a step (bowstrings)"""
    k = S.k; P = [(int(math.floor(x * k)), int(math.floor(y * k))) for x, y in S._w(pts)]; out = []
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        dx, dy = abs(x1 - x0), -abs(y1 - y0); sx, sy = (1 if x1 > x0 else -1), (1 if y1 > y0 else -1); e = dx + dy
        while True:
            out.append(((x0 + 0.5) / k, (y0 + 0.5) / k))
            if (x0, y0) == (x1, y1): break
            e2 = 2 * e
            if e2 >= dy: e += dy; x0 += sx
            if e2 <= dx: e += dx; y0 += sy
    wp, S.warp = S.warp, None; S.pix(out, r, tone); S.warp = wp


def fill_notches(img, em=None):
    """fill single transparent pixels that the sprite closes round on three sides with the same colour opposite each
    other (a pixel missing from a neck, a strap or an edge); returns the filled pixels"""
    a = np.array(img); al = a[..., 3] > 0; h, w = al.shape; done = []
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if al[y, x]: continue
            nb = [al[y - 1, x], al[y + 1, x], al[y, x - 1], al[y, x + 1]]
            if sum(nb) < 3: continue
            for (ya, xa), (yb, xb) in (((y - 1, x), (y + 1, x)), ((y, x - 1), (y, x + 1))):
                if al[ya, xa] and al[yb, xb] and (a[ya, xa] == a[yb, xb]).all():
                    a[y, x] = a[ya, xa]; done.append((x, y)); break
    img.paste(Image.fromarray(a)); return done


# ------------------------------------------------------------ Greywall's gear
def tower_emblem(S, c, r='wallgrey', tone=5):
    """Greywall's sign: a squat crenellated tower"""
    x, y = c
    S.poly([(x - 1.8, y + 2.4), (x - 1.8, y - 1.0), (x + 1.8, y - 1.0), (x + 1.8, y + 2.4)], r, tone, **FL)
    S.pix([(x - 1.6, y - 1.8), (x, y - 1.8), (x + 1.6, y - 1.8)], r, tone)
    S.pix([(x, y + 1.6)], 'void', 1)


def sallet(S, c, r='iron', tone=3, visor=True, seed=0):
    """a sallet: a round skull sweeping back into a long tail; with its visor down, an eye slit"""
    x, y = c
    plate(S, [(x - 7.2, y + 1.6), (x - 4.6, y - 3.4), (x - 1.6, y - 6.2), (x + 1.8, y - 6.4), (x + 4.4, y - 4.2), (x + 5.0, y - 1.0) if visor else (x + 3.8, y - 2.4),
              (x + 4.8, y + 1.0) if visor else (x + 1.0, y - 2.6), (x - 1.0, y + 1.0), (x - 4.6, y + 2.6)], r, tone, seed=seed)
    if visor: S.stroke([(x + 0.4, y - 1.6), (x + 4.9, y - 1.8)], 1.0, 'void', 1, **FL)
    S.stroke([(x - 1.4, y - 6.0), (x - 6.4, y + 1.2)], 0.7, r, min(5, tone + 2), **FL)


def bevor(S, c, r='iron', tone=2, seed=0):
    """a plate bevor guarding chin and throat (worn with a sallet)"""
    x, y = c
    plate(S, [(x - 1.4, y + 0.8), (x + 4.6, y + 0.4), (x + 4.8, y + 3.6), (x + 2.4, y + 5.6), (x - 1.8, y + 5.0)], r, tone, seed=seed)


def hounskull(S, c, r='steel', tone=3, seed=0):
    """a bascinet with a pointed 'hound's skull' visor, breaths along the snout"""
    x, y = c
    plate(S, [(x - 4.4, y + 3.0), (x - 4.4, y - 3.0), (x - 1.8, y - 6.6), (x - 0.4, y - 7.8), (x + 2.6, y - 5.4), (x + 4.6, y - 2.8),
              (x + 8.0, y + 0.4), (x + 4.6, y + 3.0), (x + 0.6, y + 4.4)], r, tone, seed=seed)
    S.stroke([(x + 1.2, y - 1.6), (x + 5.6, y - 1.0)], 0.9, 'void', 1, **FL)
    S.pix([(x + 5.2, y + 1.0), (x + 3.8, y + 1.4)], 'void', 1)
    S.stroke([(x - 0.4, y - 7.4), (x + 7.6, y + 0.4)], 0.6, r, min(5, tone + 2), **FL)


def barbute(S, c, r='iron', tone=3, seed=0):
    """a barbute: an Italian helm covering the face, a T-shaped opening for eyes and mouth"""
    x, y = c
    plate(S, [(x - 4.6, y + 3.8), (x - 4.6, y - 2.6), (x - 2.6, y - 5.8), (x + 1.0, y - 6.6), (x + 4.0, y - 4.8), (x + 5.2, y - 1.2),
              (x + 5.0, y + 4.0), (x + 0.6, y + 4.8)], r, tone, seed=seed)
    S.stroke([(x + 1.4, y - 1.4), (x + 5.0, y - 1.6)], 1.0, 'void', 1, **FL)
    S.stroke([(x + 3.6, y - 1.4), (x + 3.8, y + 3.0)], 0.9, 'void', 1, **FL)
    S.stroke([(x - 0.6, y - 6.2), (x - 3.4, y + 2.6)], 0.7, r, min(5, tone + 2), **FL)


def plume(S, base, r='plume', tone=3, n=3, sweep=1.0, seed=0):
    """feathers rising from a helm and swept back"""
    x, y = base
    for k in range(n):
        a = -1.9 - k * 0.32 * sweep; L = 6.0 - k * 0.6; dx, dy = _dir(a, L)
        S.stroke([(x, y), (x + dx * 0.6 - 0.6, y + dy * 0.6), (x + dx - 1.4 * sweep, y + dy + 1.0)], [1.4, 1.2, 0.5], r, tone + (k == 0), **FL)


def brigandine(S, J, r='crimson', tone=3, w=8.8, hem=5.0, seed=0, rivets='steel'):
    """a cloth-covered brigandine: rows of rivets over hidden plates, a skirt of the same"""
    cx, cy = J['chest']; px, py = J['pelvis']
    S.poly([(cx - 4.2, cy - 1.6), (cx + w * 0.62, cy - 2.0), (cx + w * 0.82, cy + (py - cy) * 0.5), (px + w * 0.72, py + hem),
            (px - 4.6, py + hem + 0.4), (cx - 4.4, cy + (py - cy) * 0.5)], r, tone, seed=seed, **dict(MT, hi=0.12))
    for k in range(4):
        t = (k + 0.6) / 4.6; y0 = cy + (py + hem - cy) * t
        for j in range(3): S.pix([(cx - 1.5 + j * 2.6, y0 - j * 0.2)], rivets, 4)


def arbalest(S, hand, ang=0.0, L=14.0, prod=11.0, loaded=True, crank=None):
    """a heavy steel-prodded crossbow: a long stock, a steel bow, a stirrup at the front; crank: (x, y) where a cranequin's
    handle is held, drawn as a gear box on the stock and its handle"""
    hx, hy = hand; dx, dy = _dir(ang, 1); nx, ny = -dy, dx; prod = prod * UD.opt('prod_k', 1.0)     # animated: lying, the prod seen end-on
    back = (hx - dx * 4, hy - dy * 4); nose = (hx + dx * L, hy + dy * L)
    S.stroke([back, nose], [2.0, 1.6], 'wood', 3, **CL)
    p0 = (nose[0] - dx * 1.4, nose[1] - dy * 1.4)
    S.stroke([(p0[0] + nx * prod / 2 - dx * 1.6, p0[1] + ny * prod / 2 - dy * 1.6), p0, (p0[0] - nx * prod / 2 - dx * 1.6, p0[1] - ny * prod / 2 - dy * 1.6)],
             [1.0, 1.5, 1.0], 'steel', 4, **dict(MT, hi=0.3))
    S.stroke([(nose[0] + nx * 1.2, nose[1] + ny * 1.2), (nose[0] + dx * 2.2, nose[1] + dy * 2.2), (nose[0] - nx * 1.2, nose[1] - ny * 1.2)], 0.6, 'metal', 3, **FL)  # stirrup
    sp = UD.opt('span', 1.0); nut = (hx + dx * 2, hy + dy * 2); s = (p0[0] + (nut[0] - p0[0]) * sp, p0[1] + (nut[1] - p0[1]) * sp)
    loaded = loaded and UD.opt('loaded', True); crank = UD.opt('crank', crank)   # animated only: loosed, reloading
    px_line(S, [(p0[0] + nx * prod / 2 - dx * 1.6, p0[1] + ny * prod / 2 - dy * 1.6), s, (p0[0] - nx * prod / 2 - dx * 1.6, p0[1] - ny * prod / 2 - dy * 1.6)],
            'linen', 4)                                                                                     # the string, unbroken
    if loaded: S.stroke([nut, (p0[0] + dx * 0.6, p0[1] + dy * 0.6)], 0.7, 'iron', 4, **FL); S.pix([(p0[0] + dx * 1.2, p0[1] + dy * 1.2)], 'steel', 5)
    if crank:
        g = (hx - dx * 2.6, hy - dy * 2.6)
        S.ellipse(g, 1.8, 1.8, 'metal', 3, **MT); S.stroke([g, crank], 0.7, 'metal', 3, **FL); S.ellipse(crank, 0.8, 0.8, 'wood', 3, **FL)


def pike(S, hand, ang, L=30.0, back=10.0, r='wood'):
    hx, hy = hand; dx, dy = _dir(ang, 1)
    a = (hx - dx * back, hy - dy * back); b = (hx + dx * L, hy + dy * L)
    S.stroke([a, b], 1.1, r, 3, **dict(CL, jag=0.05))
    spearhead(S, (b[0] + dx * 5, b[1] + dy * 5), ang, L=5.5, w=1.8, r='steel', tone=3)
    return b


def pavise(S, x0, y0, x1, y1, r='crimson', tone=3, seed=0, emblem=True, prop=None):
    """a tall standing pavise: wooden board with a centre ridge, painted; prop: the strut's foot (x, y) behind it"""
    if prop: S.stroke([((x0 + x1) / 2, y0 + 6), prop], 1.0, 'wood', 2, **CL)
    shield_tower(S, x0, y0, x1, y1, r, tone, trim='iron', seed=seed)
    S.stroke([((x0 + x1) / 2, y0 + 1.2), ((x0 + x1) / 2, y1 - 2.0)], 1.2, r, tone + 1, **FL)
    if emblem: tower_emblem(S, ((x0 + x1) / 2, y0 + (y1 - y0) * 0.36))


def banner(S, foot, top, w=11.0, h=8.0, r='crimson', tone=3, wave=1.0, seed=0, emblem=True):
    """a swallow-tailed banner on a pole: hanging from a crossbar at the top, its tails streaming back (to the left)"""
    S.stroke([foot, top], 1.2, 'wood', 3, **dict(CL, jag=0.05))
    x, y = top
    S.stroke([(x - 0.6, y + 0.8), (x - w - 0.6, y + 0.4 * wave)], 0.8, 'wood', 2, **FL)
    pts = [(x - 0.4, y + 1.2), (x - w * 0.5, y + 0.8 + wave * 1.0), (x - w, y + 1.0 + wave * 0.2), (x - w - 1.2 * wave, y + h + wave),
           (x - w * 0.72, y + h * 0.7 + wave * 1.4), (x - w * 0.5, y + h + wave * 0.2), (x - 0.6, y + h * 0.9)]
    S.poly(pts, r, tone, seed=seed, **CL2, tex=[dict(kind='folds', sx=2, sy=1, thr=0.7, seed=seed)])
    S.stroke([(x - 0.4, y + 1.2), (x - w, y + 1.0 + wave * 0.2)], 0.7, 'gold', 3, **FL)
    if emblem: tower_emblem(S, (x - w * 0.42, y + h * 0.44 + wave * 0.6))
    S.ellipse((x, y - 0.6), 0.9, 0.9, 'gold', 3, **MT)                                                     # the finial


def keg_lit(S, c, ang=0.0, seed=0, tone=4):
    """a powder keg with a lit fuse: the fuse curls out of the bung, a fizzing spark at its end"""
    x, y = c
    fuel_keg(S, c, 'wood', tone)
    f = [(x + 0.4, y - 4.2), (x + 1.4, y - 6.0), (x + 0.2, y - 7.6), (x + 1.6, y - 9.0)]
    S.stroke(f, 0.5, 'linen', 2, **FL)
    e = f[-1]; lit = UD.opt('fuse', 1.0)                                               # animated only: 0 = gone out
    if lit <= 0: S.pix([e], 'soot', 2); return
    fuse_spark(S, e, lit, seed)


def fuse_spark(S, e, lit=1.0, seed=0):
    """a fuse's fizzing end: a glow and a few sparks (animated: new sparks each frame)"""
    S.ellipse(e, 1.1 * lit, 1.1 * lit, 'glow_fire', 4, **GLOW((0, -1), (3, 5)))
    C = UD.CTX; k = int((getattr(C, 'P', None) or {}).get('ft', 0) * 40) + 1 if C is not None else 0
    r = np.random.default_rng(seed + k) if k else None                                 # animated: a new spark each frame
    sp = [(e[0] + 1.4, e[1] - 1.0), (e[0] - 1.0, e[1] - 1.6), (e[0] + 0.6, e[1] - 2.4)] if r is None else \
         [(e[0] + r.uniform(-1.8, 1.8), e[1] - r.uniform(0.6, 2.8)) for _ in range(3)]
    S.pix(sp[:max(1, int(round(3 * lit)))], 'glow_fire', 4)


def bomb_lit(S, c, seed=0):
    """a round iron bomb, a short lit fuse out of its neck; animated: opts fuse (0 = not lit yet / gone out)"""
    x, y = c
    S.ellipse(c, 3.2, 3.2, 'iron', 3, **dict(MT, jag=0.0)); S.pix([(x - 1.1, y - 1.2)], 'iron', 5)   # rev2: as big and round as the thrown one
    S.poly([(x + 0.4, y - 3.6), (x + 2.0, y - 3.2), (x + 1.8, y - 2.2), (x + 0.4, y - 2.6)], 'iron', 4, **FL)          # the neck
    e = (x + 2.2, y - 5.3); S.stroke([(x + 1.1, y - 3.5), e], 0.5, 'linen', 2, **FL)
    lit = UD.opt('fuse', 1.0)
    if lit <= 0: S.pix([e], 'linen', 3); return
    fuse_spark(S, e, lit, seed)


def bomb_bag(S, c, seed=0):
    """a leather satchel of bombs at the hip, two iron balls showing at its mouth"""
    x, y = c
    S.ellipse((x - 1.2, y - 2.8), 1.6, 1.6, 'iron', 3, **MT); S.ellipse((x + 1.4, y - 2.6), 1.5, 1.5, 'iron', 3, **MT)
    S.pix([(x - 1.8, y - 3.6), (x + 0.9, y - 3.4)], 'iron', 5)
    S.poly([(x - 3.0, y - 2.4), (x + 3.2, y - 2.6), (x + 3.0, y + 2.6), (x + 1.0, y + 3.4), (x - 2.6, y + 2.8)], 'linen', 2, seed=seed, **CL)
    S.stroke([(x - 3.0, y - 2.2), (x + 3.2, y - 2.4)], 0.7, 'leather', 4, **FL)


def aspergillum(S, hand, ang, L=7.0, r='gold'):
    """a holy-water sprinkler: a short rod ending in a pierced gold ball, drops of blessed water flying (holy glow)"""
    hx, hy = hand; dx, dy = _dir(ang, 1)
    b = (hx + dx * L, hy + dy * L)
    S.stroke([(hx - dx * 1.6, hy - dy * 1.6), b], 1.0, 'silver', 3, **FL)
    S.ellipse(b, 1.6, 1.6, r, 3, **MT); S.pix([(b[0] + 0.4, b[1] - 0.4)], r, 5)
    for k, (u, v) in enumerate([(2.6, -1.4), (4.0, 0.6), (3.0, 2.4), (5.4, -0.4)]):
        S.pix([(b[0] + dx * u - dy * v, b[1] + dy * u + dx * v)], 'glow_holy', 4 if k % 2 == 0 else 3)


def monstrance(S, foot, top, rad=4.2, seed=0):
    """a gold sunburst on a tall staff: a disc of holy light ringed with rays, the exorcist's weapon"""
    S.stroke([foot, top], 1.3, 'gold', 2, **dict(MT, hi=0.3))
    x, y = top; c = (x, y - rad - 0.6)
    for k in range(12):
        a = k * math.pi / 6; L = rad + (2.6 if k % 2 == 0 else 1.4)
        S.stroke([(c[0] + math.cos(a) * rad * 0.7, c[1] + math.sin(a) * rad * 0.7), (c[0] + math.cos(a) * L, c[1] + math.sin(a) * L)], 0.8, 'gold', 4 if k % 2 == 0 else 3, **FL)
    S.ellipse(c, rad * 0.8, rad * 0.8, 'gold', 3, **MT)
    holy_glow(S, c, rad * 0.62, (3, 5), n=4, seed=seed)
    return c


def blindfold(S, c, r='white', tone=4):
    x, y = c
    S.poly([(x - 3.6, y - 2.6), (x + 4.6, y - 2.8), (x + 4.8, y - 0.2), (x - 3.4, y + 0.4)], r, tone, **CL)
    S.stroke([(x - 3.6, y - 1.2), (x - 6.4, y + 2.8)], [1.0, 0.5], r, tone - 1, **FL)


def baton(S, hand, ang, L=6.0):
    hx, hy = hand; dx, dy = _dir(ang, 1)
    S.stroke([(hx - dx * 2, hy - dy * 2), (hx + dx * L, hy + dy * L)], 1.2, 'crimson', 3, **FL)
    S.pix([(hx + dx * L, hy + dy * L), (hx - dx * 2, hy - dy * 2)], 'gold', 4)


def flamberge(S, hand, ang, L=18.0, w=2.6, seed=0):
    """a two-handed sword with a waved blade, long grip and parrying hooks"""
    hx, hy = hand; dx, dy = _dir(ang, 1); nx, ny = -dy, dx
    S.stroke([(hx - dx * 4, hy - dy * 4), (hx + dx * 1.6, hy + dy * 1.6)], 1.2, 'leather', 2, **FL)
    S.ellipse((hx - dx * 4.6, hy - dy * 4.6), 1.1, 1.1, 'steel', 3, **MT)
    g = (hx + dx * 2.0, hy + dy * 2.0)
    S.stroke([(g[0] + nx * 3.6, g[1] + ny * 3.6), (g[0] - nx * 3.6, g[1] - ny * 3.6)], 1.1, 'steel', 3, **FL)
    edge_a, edge_b = [], []
    for k in range(13):
        t = k / 12; wv = math.sin(t * math.pi * 6) * 0.5; ww = w * (1 - 0.65 * t) / 2
        p = (g[0] + dx * (1.6 + L * t), g[1] + dy * (1.6 + L * t))
        edge_a.append((p[0] + nx * (ww + wv), p[1] + ny * (ww + wv))); edge_b.append((p[0] - nx * (ww - wv), p[1] - ny * (ww - wv)))
    tip = (g[0] + dx * (L + 3.4), g[1] + dy * (L + 3.4))
    S.poly(edge_a + [tip] + edge_b[::-1], 'steel', 3, seed=seed, **MT)
    S.stroke([edge_a[1], edge_a[-2]], 0.5, 'steel', 5, **FL)



def cross_sword(S, hand, ang, L=13.0, w=2.4, seed=0):
    """a templar's arming sword: a steel blade, a wide gold cross-guard and a gold pommel, so it reads as a cross"""
    hx, hy = hand; dx, dy = _dir(ang, 1); nx, ny = -dy, dx
    sword(S, hand, ang, L=L, w=w, r='steel', tone=3, guard=False, seed=seed)
    g = (hx + dx * 2.0, hy + dy * 2.0)
    S.stroke([(g[0] + nx * 3.2, g[1] + ny * 3.2), (g[0] - nx * 3.2, g[1] - ny * 3.2)], 1.3, 'gold', 3, **FL)
    S.pix([(hx - dx * 2.6, hy - dy * 2.6)], 'gold', 4)

def falchion(S, hand, ang, L=14.0, w=3.6, seed=0):
    """a heavy one-handed falchion: a broad single-edged blade that widens towards a clipped point, a plain iron
    cross-guard with turned-down quillons, a leather grip and a heavy iron wheel pommel (the captain's, unlike the
    templar's slim gold-hilted cross)"""
    hx, hy = hand; dx, dy = _dir(ang, 1); nx, ny = -dy, dx          # +n: the cutting edge, -n: the straight spine
    g = (hx + dx * 2.0, hy + dy * 2.0)
    P = lambda t, o: (g[0] + dx * (1.0 + L * t) + nx * o, g[1] + dy * (1.0 + L * t) + ny * o)
    spine = [P(t, -w * 0.32) for t in (0.0, 0.5, 0.86)]
    edge = [P(t, w * 0.32 + (w * 0.42) * math.sin(min(1.0, t / 0.8) * math.pi / 2)) for t in (0.0, 0.25, 0.5, 0.7, 0.82)]
    tip = P(1.0, -w * 0.32)
    S.poly(spine + [tip] + edge[::-1], 'steel', 3, seed=seed, **MT)
    S.stroke([P(0.04, -w * 0.12), P(0.8, -w * 0.12)], 0.6, 'steel', 5, **FL)                      # the bright spine bevel
    S.stroke([P(0.1, w * 0.5), P(0.7, w * 0.62)], 0.6, 'steel', 2, **FL)                            # the darker edge bevel
    S.stroke([(g[0] + nx * 2.9, g[1] + ny * 2.9), (g[0] - nx * 2.9, g[1] - ny * 2.9)], 1.4, 'iron', 4, **FL)
    S.pix([(g[0] + nx * 2.9 + dx * 0.9, g[1] + ny * 2.9 + dy * 0.9), (g[0] - nx * 2.9 + dx * 0.9, g[1] - ny * 2.9 + dy * 0.9)], 'iron', 4)
    S.stroke([(hx - dx * 2.2, hy - dy * 2.2), (hx + dx * 1.4, hy + dy * 1.4)], 1.4, 'leather', 2, **FL)
    S.ellipse((hx - dx * 3.0, hy - dy * 3.0), 1.3, 1.3, 'iron', 4, **MT)

# ================================================================ Greywall Arbalester: heavy crossbows behind stakes
def xbow_a():
    """an arbalester aiming a steel-prodded arbalest, a sallet with the visor down and a bevor, a crimson brigandine,
    a quiver of heavy bolts at his hip"""
    S = new(54, 48); J = J_(18, 46, lean=0.03, wide=1.15, el_n=(21.5, 22), ha_n=(25, 19.5), el_f=(24.5, 20.5), ha_f=(30.5, 19.5), head=(21, 9.5))
    soft_elbow(J, 'n'); soft_elbow(J, 'f')                                    # anim: even arms, a soft elbow
    def back(S): quiver(S, (13, 24), (13.5, 32), 'leather', n=3, fletch='iron')
    def torso(S): brigandine(S, J, 'crimson', 3, w=9.0, hem=6, seed=301); px, py = J['pelvis']; S.stroke([(px - 4.4, py - 0.4), (px + 6.2, py - 0.8)], 1.2, 'leather', 2, **FL)
    def head(c): face(S, c, 'skin', 3, seed=302); bevor(S, c, 'iron', 2, seed=303); sallet(S, c, 'iron', 3, visor=True, seed=304)
    def near_arm(S): UD.carry(S, 'hand_n'); arbalest(S, J['ha_n'], ang=-0.04, L=15, prod=12)
    human(S, J, dict(back=back, torso=torso, near_arm=near_arm), head=head, legs='wool_grey', boots='leather', arms='iron', couters='iron')
    return S


def xbow_b():
    """an arbalester reloading behind a stake: the arbalest stood nose-down, his foot in its stirrup, cranking the
    cranequin; an open sallet, a padded grey coat with a crimson sash"""
    S = new(50, 50); J = J_(18, 48, lean=0.2, wide=1.2, el_n=(23, 30.5), ha_n=(27, 26), el_f=(25, 28), ha_f=(28.5, 25), head=(23.5, 13.5))
    J['an_f'] = (29.5, 46.0); J['kn_f'] = (28.5, 38)                                                       # his front foot in the stirrup on the ground
    def back(S):
        S.poly([(5.0, 48.4), (5.6, 32.0), (7.0, 29.4), (8.6, 32.0), (9.0, 48.4)], 'wood', 2, **dict(CL, jag=0.1))   # the stake
        S.stroke([(6.0, 33), (8.2, 33.4)], 0.6, 'wood', 1, **FL)
    def torso(S):
        gambeson(S, J, 'wool_grey', 3, w=9.0, hem=6.5, rows=3, seed=311)
        cx, cy = J['chest']; px, py = J['pelvis']; S.stroke([(cx - 3.4, cy - 0.8), (px + 5.6, py + 0.4)], 1.4, 'crimson', 3, **FL)
    def head(c): face(S, c, 'skin', 3, beard='hair', beard_tone=3, seed=312, mouth=True); sallet(S, c, 'iron', 3, visor=False, seed=313)
    def near_arm(S):
        UD.carry(S, 'hand_n'); arbalest(S, (J['ha_n'][0] + 1.0, J['ha_n'][1] + 0.5), ang=1.5, L=18.5, prod=13, loaded=False, crank=(J['ha_n'][0] - 1.8, J['ha_n'][1] - 1.2))
    human(S, J, dict(back=back, torso=torso, near_arm=near_arm), head=head, legs='wool', boots='leather', arms='wool_grey')
    return S


# ================================================================ Knight Initiate (armored): young, armoured, eager
def initiate_a():
    """a young knight bareheaded, his helm hung at his belt, plate over a crimson arming coat; sword raised high, a
    heater shield with the grey tower; eager, leaning in"""
    S = new(50, 50); J = J_(19, 48, lean=0.1, wide=1.2, el_n=(23, 31), ha_n=(28, 29.5), el_f=(21, 19), ha_f=(18.5, 12.5), head=(22, 12.5))
    soft_elbow(J, 'n'); soft_elbow(J, 'f')                                    # anim: even arms, a soft elbow
    def far_arm(S): UD.carry(S, 'hand_f'); sword(S, J['ha_f'], -1.95, L=12 * UD.opt('blade_k', 1.0), w=2.4, r='steel', tone=3, seed=321)   # animated: foreshortened as it swings toward us
    def torso(S):
        tunic(S, J, 'crimson', 3, hem=7, belt=None, w=8.8, seed=322)
        cuirass(S, J, 'steel', 3, w=9.0, seed=323, faulds=1)
        px, py = J['pelvis']; S.ellipse((px - 3.6, py + 3.6), 2.4, 2.6, 'steel', 2, **MT)                  # his helm at his hip
    def head(c): face(S, c, 'skin', 3, seed=324, mouth='open'); hair_cap(S, c, 'hair_red', 3, seed=325)
    def near_arm(S): pauldron(S, J['sh_n'], 'steel', 3, s=0.95, seed=326)
    def front(S):
        UD.carry(S, 'hand_n')
        if UD.opt('shield_flat', False):                                    # animated: fallen, lying flat (seen edge-on)
            x, y = J['ha_n'][0] + 1.6, J['ha_n'][1] - 0.4
            S.poly([(x - 5.5, y - 1.0), (x + 3.5, y - 1.1), (x + 6, y), (x + 3.5, y + 1.1), (x - 5.5, y + 1.0)], 'crimson', 2, **MT)
            S.stroke([(x - 5.5, y - 1.1), (x + 3.5, y - 1.2), (x + 6, y - 0.1)], 0.7, 'steel', 3, **FL)
        else: heater(S, (J['ha_n'][0] + 1.6, J['ha_n'][1] + 0.6), w=9, h=11, r='crimson', tone=3, rim='steel',
                     emblem=lambda S, c: tower_emblem(S, c), seed=327)
    human(S, J, dict(far_arm=far_arm, torso=torso, near_arm=near_arm, front=front), head=head, legs='steel', boots='steel', arms='steel', couters='steel', greaves='steel')
    return S


def initiate_b():
    """an initiate charging behind a hounskull visor with a short crimson plume, sword levelled to thrust over his
    shield, a crimson surcoat over plate"""
    S = new(54, 50); J = J_(18, 48, lean=0.2, wide=1.3, el_n=(23, 30), ha_n=(28.5, 30), el_f=(26, 22), ha_f=(30, 21), head=(23.5, 13))
    def far_arm(S): UD.carry(S, 'hand_f'); sword(S, J['ha_f'], 0.05, L=13, w=2.4, r='steel', tone=3, seed=331)
    def torso(S):
        cuirass(S, J, 'steel', 3, w=9.0, seed=332, faulds=1)
        tabard(S, J, 'crimson', 3, w=6.6, hem=8.5, trim=None, seed=333, emblem=lambda S, c: tower_emblem(S, c))
    def head(c): hounskull(S, c, 'steel', 3, seed=334); plume(S, (c[0] - 1.2, c[1] - 7.2), 'plume', 3, n=2, seed=335)
    def near_arm(S): pauldron(S, J['sh_n'], 'steel', 3, s=0.95, seed=336)
    def front(S):
        UD.carry(S, 'hand_n'); heater(S, (J['ha_n'][0] + 1.2, J['ha_n'][1] - 0.4), w=8.4, h=10.5, r='iron', tone=3, rim='steel',
                                      emblem=lambda S, c: tower_emblem(S, c), seed=337)
    human(S, J, dict(far_arm=far_arm, torso=torso, near_arm=near_arm, front=front), head=head, legs='steel', boots='steel', arms='steel', couters='steel', greaves='steel')
    return S


# ================================================================ Pavise Pikeman (armored): a wall of wood and a long point
def pikeman_a():
    """a pikeman crouched behind a tall standing pavise painted with the grey tower, his pike levelled over its top;
    kettle hat, mail and grey padding"""
    S = new(64, 50); J = J_(15, 48, lean=0.14, wide=1.25, el_n=(18.5, 30), ha_n=(22.5, 26.5), el_f=(21.5, 26), ha_f=(26.5, 22.5), head=(19, 13))
    def torso(S):
        gambeson(S, J, 'wool_grey', 3, w=9.0, hem=6.5, rows=3, seed=341)
        px, py = J['pelvis']; S.poly([(px - 4.6, py + 5), (px + 6.4, py + 4.6), (px + 6.6, py + 7.6), (px - 4.6, py + 8.0)], 'steel', 2, **MT)
    def head(c): face(S, c, 'skin', 3, beard='hair_grey', beard_tone=3, seed=342); kettle_hat(S, c, 'iron', 3, rust=0.15, seed=343)
    def near_arm(S): UD.carry(S, 'hand_n'); pike(S, J['ha_n'], -0.12, L=32, back=10)
    def front(S): pavise(S, 27, 19, 37, 48.5, 'crimson', 3, seed=344, prop=None)
    human(S, J, dict(torso=torso, near_arm=near_arm, front=front), head=head, legs='wool', boots='leather', arms='wool_grey')
    return S


def pikeman_b():
    """a pikeman on the march, the pike sloped on his shoulder and the pavise slung on his back with its strut; a sallet
    and a crimson brigandine"""
    S = new(50, 58); J = J_(19, 56, lean=0.04, wide=1.15, el_n=(22.5, 39), ha_n=(26.5, 33.5), el_f=(26, 36), ha_f=(29, 32), head=(22, 20.5))
    soft_elbow(J, 'n'); soft_elbow(J, 'f')                                    # anim: even arms, a soft elbow
    def back(S): pavise(S, 6, 24, 16, 48, 'crimson', 3, seed=351, prop=None)
    def torso(S): brigandine(S, J, 'crimson', 3, w=9.0, hem=6, seed=352)
    def head(c): face(S, c, 'skin', 3, seed=353); sallet(S, c, 'iron', 3, visor=False, seed=354)
    def near_arm(S): UD.carry(S, 'hand_n'); pike(S, J['ha_n'], -1.05, L=32, back=8)
    human(S, J, dict(back=back, torso=torso, near_arm=near_arm), head=head, legs='wool_grey', boots='leather', arms='iron', couters='iron')
    return S


# ================================================================ Heavy Footman (armored): greatsword, full plate, slow
def heavy_a():
    """a hulking footman in blackened full plate and a barbute, a greatsword held low and across in a guard, a crimson
    sash; wide and slow"""
    S = new(56, 52); J = J_(19, 50, lean=0.04, wide=1.35, el_n=(23, 33), ha_n=(27, 33.5), el_f=(25.5, 31), ha_f=(30, 32.5), head=(21.5, 13.5))
    soft_elbow(J, 'n'); soft_elbow(J, 'f')                                    # anim: even arms, a soft elbow
    def torso(S):
        cuirass(S, J, 'iron', 3, w=11, seed=361, faulds=3)
        cx, cy = J['chest']; px, py = J['pelvis']; S.stroke([(cx - 3.6, cy - 0.6), (px + 6.6, py)], 1.6, 'crimson', 3, **FL)
    def far_arm(S): pauldron(S, J['sh_f'], 'iron', 2, s=1.0, seed=362)
    def head(c): barbute(S, c, 'iron', 3, seed=363)
    def near_arm(S): pauldron(S, J['sh_n'], 'iron', 3, s=1.35, seed=364)
    def blade(S): UD.carry(S, 'hand_n'); sword(S, J['ha_n'], 0.42, L=18, w=3.2, r='steel', tone=3, seed=365)
    def back(S):
        if UD.opt('behind', False): blade(S)                                  # animated: wound up, the blade behind him
    def near_hand_under(S):
        if not UD.opt('behind', False): blade(S)
    human(S, J, dict(back=back, torso=torso, far_arm=far_arm, near_hand_under=near_hand_under, near_arm=near_arm), head=head, legs='iron', boots='iron',
          arms='iron', arm_w=1.4, couters='iron', greaves='iron', greave_w=3.8)
    return S


def heavy_b():
    """a footman in a sallet and bevor marching with a flamberge sloped over his shoulder, a landsknecht's way; plate
    over a slashed crimson doublet"""
    S = new(52, 58); J = J_(19, 56, lean=0.02, wide=1.3, el_n=(23, 36), ha_n=(27.5, 31.5), el_f=(28, 35), ha_f=(29.5, 31), head=(21.5, 19.5))
    def torso(S):
        tunic(S, J, 'crimson', 3, hem=6.5, belt=None, w=10, seed=371)
        cx, cy = J['chest']; px, py = J['pelvis']
        for k in range(3): S.stroke([(cx - 2 + k * 2.8, cy + 2), (cx - 1.4 + k * 2.8, py + 4)], 0.6, 'ochre' if 'ochre' in LPAL else 'gold', 2, **FL)  # the slashes
        cuirass(S, J, 'steel', 3, w=10, seed=372, faulds=2)
    def head(c): face(S, c, 'skin', 3, seed=373); bevor(S, c, 'steel', 2, seed=374); sallet(S, c, 'steel', 3, visor=True, seed=375)
    def near_hand_under(S): UD.carry(S, 'hand_n'); flamberge(S, J['ha_n'], -2.42, L=19, w=2.8, seed=376)
    def near_arm(S): pauldron(S, J['sh_n'], 'steel', 3, s=1.25, seed=377)
    human(S, J, dict(torso=torso, near_hand_under=near_hand_under, near_arm=near_arm), head=head, legs='steel', boots='steel', arms='steel',
          arm_w=1.3, couters='steel', greaves='steel', greave_w=3.6)
    return S


# ================================================================ Templar Novice (warded): consecrated steel
def templar_a():
    """a templar novice in mail under a white surcoat with the gold sun, a flat-topped helm, saluting with a sword whose
    blade burns with holy light, held upright before his face"""
    S = new(48, 52); J = J_(19, 50, lean=0.0, wide=1.1, el_n=(23.5, 33), ha_n=(26.5, 28.5), el_f=(27, 29), ha_f=(28, 28.5), head=(21, 14.5))
    def torso(S):
        cx, cy = J['chest']; px, py = J['pelvis']
        S.poly([(cx - 4.4, cy - 1.6), (cx + 6, cy - 2), (cx + 7, cy + 6), (px + 6.6, py + 8), (px - 4.8, py + 8.4), (cx - 4.6, cy + 6)],
               'steel', 2, seed=381, **dict(MT, hi=0.14), tex=[dict(kind='alt', ramp='steel', scale=0.6, thr=0.8, seed=381)])
        tabard(S, J, 'white', 4, w=7, hem=10, trim='gold', seed=382, emblem=lambda S, c: sun_emblem(S, c, 'gold', 3))
    def head(c):
        x, y = c
        plate(S, [(x - 4.4, y + 3.4), (x - 4.4, y - 4.6), (x + 4.8, y - 4.8), (x + 5.0, y + 3.6), (x + 0.6, y + 4.6)], 'steel', 3, seed=383)   # flat-topped helm
        S.stroke([(x + 0.2, y - 1.4), (x + 4.9, y - 1.6)], 1.0, 'void', 1, **FL); S.stroke([(x + 3.2, y - 4.4), (x + 3.4, y + 4.0)], 1.0, 'gold', 3, **FL)
    def near_hand_under(S):
        UD.carry(S, 'hand_n'); x, y = J['ha_n']; sword(S, (x, y), -1.62, L=15, w=2.4, r='steel', tone=4, seed=384)
        S.stroke([(x + 0.0, y - 4.0), (x - 0.4, y - 16.0)], 0.7, 'glow_holy', 4, **FL); holy_glow(S, (x - 0.5, y - 19.0), 1.2, (3, 4))
    human(S, J, dict(torso=torso, near_hand_under=near_hand_under), head=head, legs='steel', boots='steel', arms='steel', couters='steel')
    return S


def templar_b():
    """a templar novice in a mail coif and white tabard, a round shield with the gold sun on his far arm, an arming
    sword with a gold cross-guard levelled over the shield's rim (rev1: the sword replaces the holy-water sprinkler,
    which read as fire, and the arm is a full mailed arm to the fist)"""
    S = new(52, 50); J = J_(19, 48, lean=0.08, wide=1.15, el_n=(23, 22.5), ha_n=(28.5, 19.5), el_f=(25, 29), ha_f=(29, 29), head=(21.5, 12.5))
    soft_elbow(J, 'n'); soft_elbow(J, 'f')                                    # anim: even arms, a soft elbow
    def far_arm(S):
        UD.carry(S, 'hand_f'); c = (J['ha_f'][0] + 1.4, J['ha_f'][1] - 0.6)
        if UD.opt('shield_flat', False):                                    # animated: fallen, lying flat (seen edge-on)
            S.ellipse(c, 5.4, 1.1, 'white', 3, **MT); S.stroke([(c[0] - 5.2, c[1] - 0.7), (c[0] + 5.2, c[1] - 0.7)], 0.6, 'gold', 3, **FL); return
        shield_round(S, c, 5.2, 'white', 4, rim='gold', boss='gold', seed=391)
        sun_emblem(S, (J['ha_f'][0] + 1.4, J['ha_f'][1] - 0.6), 'gold', 3)
    def torso(S):
        S.poly([(J['chest'][0] - 4.4, J['chest'][1] - 1.6), (J['chest'][0] + 6, J['chest'][1] - 2), (J['pelvis'][0] + 6.6, J['pelvis'][1] + 7.6),
                (J['pelvis'][0] - 4.8, J['pelvis'][1] + 8)], 'steel', 2, seed=392, **dict(MT, hi=0.14), tex=[dict(kind='alt', ramp='steel', scale=0.6, thr=0.8, seed=392)])
        tabard(S, J, 'white', 4, w=6.6, hem=9, trim='gold', seed=393, emblem=lambda S, c: sun_emblem(S, c, 'gold', 3, rays=False))
        px, py = J['pelvis']; S.stroke([(px - 4.4, py - 0.4), (px + 6.2, py - 0.8)], 1.1, 'leather', 2, **FL)
    def head(c): face(S, c, 'skin', 3, seed=394, mouth=True); mail_coif(S, c, 'steel', 2, seed=395)
    def blade(S): UD.carry(S, 'hand_n'); cross_sword(S, J['ha_n'], -0.42, L=13, w=2.4, seed=396)
    def back(S):
        if UD.opt('behind', False): blade(S)                                  # animated: cocked back, the blade behind him
    def near_hand_under(S):
        if not UD.opt('behind', False): blade(S)
    human(S, J, dict(back=back, far_arm=far_arm, torso=torso, near_hand_under=near_hand_under), head=head, legs='steel', boots='leather', arms='steel',
          arm_w=1.25, couters='steel')
    return S


# ================================================================ Banner Captain: where the banner stands, the living fight harder
def captain_a():
    """a captain holding Greywall's swallow-tailed crimson banner high, the grey tower on it, a sword pointing the
    way; a plumed sallet, half plate over crimson, a short black cape"""
    S = new(56, 62); J = J_(21, 60, lean=0.06, wide=1.2, el_n=(24, 43), ha_n=(29.5, 41.5), el_f=(25, 33), ha_f=(26.5, 27.5), head=(23.5, 24.5))
    def back(S):
        cloak(S, (J['chest'][0] - 4.4, J['chest'][1] - 1.6), (J['chest'][0] + 1.6, J['chest'][1] - 2), (J['pelvis'][0] - 7, J['pelvis'][1] + 7),
              (J['pelvis'][0] - 1, J['pelvis'][1] + 8), 'soot', 3, seed=401, fly=2.0)
    def far_arm(S): UD.carry(S, 'hand_f'); hx, hy = J['ha_f']; banner(S, (hx - 0.6, 59.0), (hx + 0.6, 3.0), w=13, h=9, r='crimson', tone=3, wave=1.4, seed=402)
    def torso(S):
        tunic(S, J, 'crimson', 3, hem=6, belt=None, w=9, seed=403)
        cuirass(S, J, 'steel', 3, w=9.2, seed=404, faulds=2)
    def head(c): face(S, c, 'skin', 3, beard='hair', beard_tone=3, seed=405, mouth='open'); sallet(S, c, 'steel', 3, visor=False, seed=406); plume(S, (c[0] - 3.0, c[1] - 5.0), 'plume', 3, n=3, seed=407)
    def near_arm(S): UD.carry(S, 'hand_n'); pauldron(S, J['sh_n'], 'steel', 3, s=1.0, seed=408); sword(S, J['ha_n'], -0.25, L=12, w=2.2, r='steel', tone=3, seed=409)
    human(S, J, dict(back=back, far_arm=far_arm, torso=torso, near_arm=near_arm), head=head, legs='steel', boots='steel', arms='steel', couters='steel', greaves='steel')
    return S


def captain_b():
    """a grizzled captain with Greywall's banner on a pole strapped to his back, so it goes wherever he goes; his free
    hand flung forward to send his men on, a broad, heavy falchion held low and ready in the other; bareheaded, a long
    crimson cloak, a breastplate (rev1: the banner was planted beside him, with no weapon; rev2: his own pose and a
    heavier blade, where rev1 levelled a sword just like the templar's)"""
    S = new(58, 62); J = J_(19, 60, lean=0.04, wide=1.15, el_n=(21.5, 36.5), ha_n=(27, 39.5), el_f=(27.5, 26), ha_f=(31.5, 21.5), head=(21.5, 24.5))
    soft_elbow(J, 'n'); soft_elbow(J, 'f')                                    # anim: even arms, a soft elbow
    def back(S):
        cloak(S, (J['chest'][0] - 5, J['chest'][1] - 2), (J['chest'][0] + 2.4, J['chest'][1] - 2.4), (J['pelvis'][0] - 9, 59.6), (J['pelvis'][0] + 1, 59.8),
              'crimson', 2, seed=411, folds=5)
        t = UD.opt('banner_tilt', 0.0); top = (14.0 + 0.6 * -math.cos(t) + 34 * math.sin(t), 43.0 - 34 * math.cos(t) - 0.6 * math.sin(t))
        banner(S, (14.0, 43.0), top if t else (13.4, 9.0), w=11, h=10, r='crimson', tone=3, wave=0.8, seed=412)            # the pole rides in a socket at his belt
        S.poly([(12.4, 41.0), (15.0, 41.0), (14.8, 44.0), (12.6, 44.0)], 'leather', 2, **FL)                 # the socket
        S.stroke([(12.6, 31.0), (15.2, 31.4)], 1.0, 'leather', 2, **FL)                                      # the strap at his shoulders
        if UD.opt('behind', False): blade(S)                                  # animated: cocked back, the blade behind him
    def far_arm(S):                                                                            # the raised gauntlet catches the light
        UD.carry(S, 'hand_f'); x, y = J['ha_f']; S.ellipse((x, y), 1.5, 1.4, 'iron', 3, **MT); S.pix([(x + 0.6, y - 0.8)], 'iron', 5)
    def torso(S): tunic(S, J, 'wool_grey', 3, hem=6.5, belt='leather', w=9, seed=413); cuirass(S, J, 'iron', 3, w=9.4, seed=414, faulds=2)
    def head(c): face(S, c, 'skin', 3, beard='hair_grey', beard_tone=4, age=0.7, seed=415, mouth='open'); hair_cap(S, c, 'hair_grey', 3, seed=416)
    def blade(S): UD.carry(S, 'hand_n'); falchion(S, J['ha_n'], 0.32, L=16, w=4.4, seed=418)
    def near_hand_under(S):
        if not UD.opt('behind', False): blade(S)
    def near_arm(S): pauldron(S, J['sh_n'], 'iron', 3, s=1.05, seed=417)
    human(S, J, dict(back=back, far_arm=far_arm, torso=torso, near_hand_under=near_hand_under, near_arm=near_arm), head=head, legs='iron',
          boots='iron', arms='iron', arm_w=1.2, couters='iron', greaves='iron')
    return S


# ================================================================ Siege Sapper (swift): runs at your line with a lit keg
def sapper_a():
    """a sapper sprinting bent low, a powder keg clutched under his arm with its fuse fizzing, a leather cap and a
    scorched leather apron, a scarf flying"""
    S = new(52, 46); J = J_(20, 44, lean=0.32, wide=1.4, el_n=(24, 25), ha_n=(28, 22), el_f=(25.5, 24), ha_f=(29.5, 21), head=(27, 10))
    J['an_f'] = (31, 41.5); J['kn_f'] = (30, 34); J['an_n'] = (10, 41); J['kn_n'] = (15, 35)                # a long running stride
    def torso(S):
        tunic(S, J, 'wool', 3, hem=4.5, belt='leather', seed=421, flare=0.4)
        cx, cy = J['chest']; px, py = J['pelvis']; S.poly([(cx + 1, cy + 0.6), (cx + 5, cy), (px + 6, py + 4), (px + 1, py + 4.6)], 'leather', 2, seed=422, **CLH)
    def head(c):
        face(S, c, 'skin', 3, seed=423, mouth='open'); x, y = c
        S.poly([(x - 3.8, y - 1.0), (x - 3.0, y - 4.6), (x + 0.6, y - 5.6), (x + 3.6, y - 4.2), (x + 4.0, y - 2.2)], 'leather', 3, **CLH)
        S.stroke([(x - 2.6, y + 4.0), (x - 6.6, y + 3.0), (x - 9.6, y + 4.4)], [1.6, 1.2, 0.6], 'crimson', 3, **FL)   # the scarf flying
    def front(S): UD.carry(S, 'hand_n'); keg_lit(S, (J['ha_n'][0] + 0.6, J['ha_n'][1] + 1.6), seed=424, tone=4)
    human(S, J, dict(torso=torso, front=front), head=head, legs='wool_grey', boots='leather', arms='wool')
    return S


def sapper_b():
    """a sapper with a lit bomb raised behind his head to throw, a satchel of bombs at his hip, his face wrapped and a
    burning slow match coiled round his wrist; a sooty padded coat (rev1, review 20261202-1055: he throws bombs, where
    he ran at the line with a lit keg on his shoulder)"""
    S = new(50, 50); J = J_(19, 48, lean=0.2, wide=1.3, el_n=(14, 16), ha_n=(14.5, 11), el_f=(27, 29), ha_f=(31, 27), head=(23.5, 13))
    J['an_f'] = (28.5, 45.5); J['kn_f'] = (28, 38); J['an_n'] = (10.5, 45); J['kn_n'] = (14.5, 38.5)
    soft_elbow(J, 'n'); soft_elbow(J, 'f')                                    # anim: even arms, a soft elbow
    def far_arm(S):
        UD.carry(S, 'hand_f'); x, y = J['ha_f']; S.stroke([(x - 1, y - 1), (x + 1.4, y + 1.4)], 1.0, 'linen', 2, **FL)               # the slow match round his wrist
        S.pix([(x + 2.2, y + 2.2)], 'glow_fire', 4); S.pix([(x + 2.6, y + 1.0)], 'glow_fire', 3)
    def torso(S):
        gambeson(S, J, 'soot', 4, w=8.6, hem=5.5, rows=3, seed=431); px, py = J['pelvis']; cx, cy = J['chest']
        S.stroke([(cx + 3.2, cy - 3.8), (px + 1.0, py + 0.4)], 0.9, 'leather', 2, **FL)                          # the satchel's strap
        S.stroke([(px - 4.2, py - 0.4), (px + 6, py - 0.8)], 1.1, 'leather', 2, **FL)
    def head(c):
        face(S, c, 'skin', 3, seed=432); x, y = c
        S.poly([(x - 2.4, y - 0.2), (x + 4.4, y - 0.6), (x + 5.0, y + 1.0), (x + 4.0, y + 3.8), (x - 2.4, y + 3.6)], 'crimson', 3, **CLH)
        hair_cap(S, c, 'hair', 3, seed=433)
    def near_arm(S):
        UD.carry(S, 'hand_n')
        if UD.opt('bomb', True): bomb_lit(S, (J['ha_n'][0] + 0.4, J['ha_n'][1] - 2.4), seed=434)   # animated: thrown, a new one
    def front(S): bomb_bag(S, (J['pelvis'][0] + 2.4, J['pelvis'][1] + 3.0), seed=435)
    human(S, J, dict(far_arm=far_arm, torso=torso, near_arm=near_arm, front=front), head=head, legs='wool', boots='leather', arms='soot')
    return S


# ================================================================ The Sunlit Exorcist (mid boss): a beam of noon in the dark
def exorcist_a():
    """an exorcist in white and gold robes and a sun-rayed crown, a gold monstrance on a tall staff blazing like the
    noon sun, a stole of crimson and gold"""
    S = new(52, 62, k=1.3); J = J_(19, 60, h=1.05, lean=0.02, wide=1.0, el_n=(23, 42), ha_n=(27, 39), el_f=(25, 32), ha_f=(28, 27.5), head=(21.5, 20))
    def far_arm(S): UD.carry(S, 'hand_f'); monstrance(S, (J['ha_f'][0] - 1.0, 59.8), (J['ha_f'][0] + 0.6, 9.0), rad=4.4, seed=441)
    def torso(S):
        cx, cy = J['chest']; px, py = J['pelvis']
        UD.robe(S, (cx - 4.6, cy - 1.6), (cx + 5.6, cy - 2.0), (px - 7.4, 59.6), (px + 8.6, 59.4), 'white', 4, seed=442, ragged_hem=False, folds=5)
        S.stroke([(cx + 0.6, cy - 1.6), (px + 1.6, py + 16)], 1.4, 'crimson', 3, **FL); S.stroke([(cx + 3.0, cy - 1.8), (px + 4.6, py + 16)], 1.4, 'crimson', 3, **FL)
        S.pix([(px + 1.6, py + 16.4), (px + 4.6, py + 16.4)], 'gold', 4)
        S.stroke([(px - 7.0, 59.0), (px + 8.4, 58.8)], 0.8, 'gold', 3, **FL)
    def head(c):
        face(S, c, 'skin_pale', 3, seed=443, age=0.4); x, y = c
        for k in range(5):                                                                                 # the sun crown
            a = -math.pi / 2 - 0.9 + k * 0.45; S.stroke([(x + math.cos(a) * 3.6, y - 2 + math.sin(a) * 3.6), (x + math.cos(a) * 6.4, y - 2 + math.sin(a) * 6.4)], 0.9, 'gold', 4, **FL)
        S.stroke([(x - 3.8, y - 3.4), (x + 4.0, y - 3.6)], 1.2, 'gold', 3, **FL)
        hair_cap(S, c, 'hair_grey', 4, seed=444)
    def near_arm(S): S.pix([(J['ha_n'][0] + 1.2, J['ha_n'][1] - 1.4)], 'glow_holy', 4)
    human(S, J, dict(far_arm=far_arm, torso=torso, near_arm=near_arm), head=head, legs='white', boots='leather', arms='white', skin='skin_pale')
    return S


def exorcist_b():
    """a blindfolded exorcist, white-robed, one hand raised with a disc of noon light blazing in the palm, a halo of
    gold rays behind the head, a chained book of rites at the belt"""
    S = new(52, 62, k=1.3); J = J_(19, 60, h=1.05, lean=0.06, wide=1.0, el_n=(25, 30.5), ha_n=(30.5, 23.5), el_f=(24, 40), ha_f=(27, 43), head=(22, 20))
    soft_elbow(J, 'n'); soft_elbow(J, 'f')                                    # anim: even arms, a soft elbow
    def back(S):
        x, y = J['head']; lit = min(1.0, UD.opt('lit', 1.0))                      # animated only: the halo dies with her
        if lit <= 0: return
        UD.carry(S, 'head'); r1 = 5.6 + 3.0 * lit
        for k in range(10):
            a = k * math.pi / 5; S.stroke([(x - 1.0 + math.cos(a) * 5.6, y - 1.0 + math.sin(a) * 5.6), (x - 1.0 + math.cos(a) * r1, y - 1.0 + math.sin(a) * r1)], 0.9, 'gold', 3 + k % 2, **FL)
        if lit > 0.5: S.ellipse((x - 1.0, y - 1.0), 6.0, 6.0, 'glow_holy', 2, **GLOW((0, -1), (2, 3)))
    cx, cy = J['chest']; px, py = J['pelvis']; LG = LegsInRobe(S, ((px - 7.6, 58.4), (px + 8.2, 58.2)))
    def robe(S): UD.robe(S, (cx - 4.6, cy - 1.6), (cx + 5.6, cy - 2.0), (px - 7.6, 58.4), (px + 8.2, 58.2), 'white', 4, seed=451, ragged_hem=False, folds=5)
    def torso(S): robe(S); LG.mark('n0')                      # anim: her legs inside the robe, only her feet under its hem
    def far_arm(S): LG.mark('f0')
    def far_leg(S): LG.mark('f1')
    def near_leg(S): LG.mark('n1')
    def skirt(S):
        LG.cut(S); skirt_of(S, J, robe)
        S.stroke([(px - 4.8, py - 0.6), (px + 6.6, py - 1.0)], 1.2, 'gold', 3, **FL)
        S.stroke([(px + 3.0, py - 0.6), (px + 3.6, py + 0.8)], 0.5, 'metal', 3, **FL); holy_book(S, (px + 4.4, py + 2.8), 'crimson')   # at the girdle
    def head(c): face(S, c, 'skin_pale', 3, seed=452, eye_px=False); hair_cap(S, c, 'hair', 2, seed=453, long=2); blindfold(S, c, 'white', 4)
    def near_arm(S):
        x, y = J['ha_n']; lit = UD.opt('lit', 1.0)                                    # animated only: dies with her
        if lit <= 0: return
        UD.carry(S, 'hand_n')                                                         # the light rides the palm
        holy_glow(S, (x + 1.6, y - 3.0), 2.6 * lit, (3, 5), n=4, seed=454)
        for k in range(8 if lit > 0.5 else 0):
            a = k * math.pi / 4; S.pix([(x + 1.6 + math.cos(a) * 4.4, y - 3.0 + math.sin(a) * 4.4)], 'glow_holy', 3 + k % 2)
    human(S, J, dict(back=back, far_arm=far_arm, far_leg=far_leg, torso=torso, near_leg=near_leg, skirt=skirt, near_arm=near_arm), head=head,
          legs='white', boots='leather', arms='white', skin='skin_pale')
    return S


# ================================================================ Iron Marshal Hadrik (region boss): the wall answers to him
def hadrik_a():
    """the marshal in massive blackened plate, a crimson cloak, a great bascinet with its visor down and a crimson crest,
    a great war hammer carried on his shoulder"""
    S = new(58, 56, k=1.45); J = J_(21, 54, lean=0.02, wide=1.35, el_n=(27, 33), ha_n=(29.5, 26), el_f=(29.5, 31), ha_f=(31.5, 27), head=(23.5, 17.5))
    soft_elbow(J, 'n'); soft_elbow(J, 'f')                                    # anim: even arms, a soft elbow
    def back(S):
        cloak(S, (J['chest'][0] - 6, J['chest'][1] - 2.4), (J['chest'][0] + 2, J['chest'][1] - 2.8), (J['pelvis'][0] - 12, 53.8), (J['pelvis'][0] + 0, 54),
              'crimson', 2, seed=461, ragged_hem=True, folds=5)
        if UD.opt('behind', False): hammer(S)                                 # animated: cocked back, the head behind him
    def far_arm(S): pauldron(S, J['sh_f'], 'iron', 2, s=1.1, seed=462)
    def torso(S): cuirass(S, J, 'iron', 3, w=11.6, seed=463, faulds=3); cx, cy = J['chest']; tower_emblem(S, (cx + 3.4, cy + 4.6), 'wallgrey', 4)
    def head(c): hounskull(S, c, 'iron', 3, seed=464); plume(S, (c[0] - 0.8, c[1] - 7.6), 'crimson', 3, n=3, sweep=1.4, seed=465)
    def hammer(S): UD.carry(S, 'hand_n'); warhammer(S, J['ha_n'], -2.25, L=21, r='iron', tone=4)
    def near_arm(S):
        pauldron(S, J['sh_n'], 'iron', 3, s=1.5, seed=466)
        if not UD.opt('behind', False): hammer(S)
    human(S, J, dict(back=back, far_arm=far_arm, torso=torso, near_arm=near_arm), head=head, legs='iron', boots='iron',
          arms='iron', arm_w=1.45, couters='iron', greaves='iron', greave_w=4.0)
    return S


def hadrik_b():
    """the marshal bareheaded, grizzled and heavy-bearded, in plate under a fur-trimmed crimson mantle, a war hammer
    planted head-down before him, one gauntlet resting on it and the other pointing the wall's men on"""
    S = new(58, 56, k=1.45); J = J_(20, 54, lean=0.0, wide=1.3, el_n=(26, 36), ha_n=(31, 34.5), el_f=(27, 27), ha_f=(33.5, 22), head=(22.5, 17.5))
    def back(S):
        cloak(S, (J['chest'][0] - 6, J['chest'][1] - 2.4), (J['chest'][0] + 2, J['chest'][1] - 2.8), (J['pelvis'][0] - 11, 53.8), (J['pelvis'][0] + 1, 54),
              'crimson', 3, seed=471, folds=5)
    def far_arm(S): pauldron(S, J['sh_f'], 'iron', 2, s=1.1, seed=472)
    def torso(S):
        cuirass(S, J, 'iron', 3, w=11.4, seed=473, faulds=3)
        fur_mantle(S, (J['chest'][0] + 0.4, J['chest'][1] - 0.6), 'fur', 3, w=11, seed=474)
    def head(c): face(S, c, 'skin', 3, beard='hair_grey', beard_tone=3, age=0.8, seed=475, mouth=True); hair_cap(S, c, 'hair_grey', 2, seed=476)
    def near_hand_under(S): UD.carry(S, 'hand_n'); hammer_planted(S, (J['ha_n'][0] + 0.4, J['ha_n'][1] - 0.4), (J['ha_n'][0] + 1.6, 54.2), r='iron', tone=3, w=11, h=6)
    def near_arm(S): pauldron(S, J['sh_n'], 'iron', 3, s=1.45, seed=477)
    human(S, J, dict(back=back, far_arm=far_arm, torso=torso, near_hand_under=near_hand_under, near_arm=near_arm), head=head, legs='iron', boots='iron',
          arms='iron', arm_w=1.45, couters='iron', greaves='iron', greave_w=4.0)
    return S


DESIGNS = dict(xbow=[xbow_a, xbow_b], initiate=[initiate_a, initiate_b], pikeman=[pikeman_a, pikeman_b], heavy=[heavy_a, heavy_b],
               templar=[templar_a, templar_b], captain=[captain_a, captain_b], sapper=[sapper_a, sapper_b],
               exorcist=[exorcist_a, exorcist_b], hadrik=[hadrik_a, hadrik_b])

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for u in sys.argv[2:] or list(DESIGNS):
        for i, fn in enumerate(DESIGNS[u]):
            img, em = render(fn()); n = f'{u}_{"AB"[i]}'
            f = fill_notches(img)
            if f: print(n, 'filled', f)
            img.save(f'{out}/{n}.png'); em.save(f'{out}/{n}_e.png')
