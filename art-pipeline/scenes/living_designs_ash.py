"""Ashen Hamlet's living foes: two designs (A, B) for each of the 6 human enemies and 2 bosses of region 2, drawn with the
parts in scenes/living.py plus the hamlet's own gear below. Same house style as Frostgrave (scenes/living_designs.py):
no outline, 2-3 tones per material, warm skin and worn cloth, dark eyes, and only fire and holy gold glow (Mother
Mire's brew is the one exception offered, in her option A). The hamlet's colours: russet and ochre (the reeve's
livery, a wheat sheaf), soot and ash on everything, ember orange for the fires. Drawn facing right, flipped to face left.
usage: python scenes/living_designs_ash.py <out dir> [unit ...]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from scenes.living import *
from scenes.living import _dir, LPAL
from scenes.living_designs import J_
import scenes.undead as UD

LPAL.update(
    russet=('#1e0c08', '#3a160e', '#5c2416', '#843620', '#a84e2c', '#c86e40'),      # the hamlet reeve's livery
    ochre=('#2a1c06', '#4e360c', '#7a5614', '#a67a22', '#c89c36', '#e4c060'),       # its trim and the wheat sheaf
    soot=('#0c0c0e', '#18181a', '#26262a', '#38383c', '#4e4e52', '#6a6a6e'),        # charred leather and cloth
    moss=('#0e140a', '#1a2410', '#2a3818', '#3e4e22', '#566a30', '#748a44'),
    bog=('#101410', '#1c221c', '#2c342a', '#40483c', '#565e50', '#727a68'),
    feather=('#08080c', '#121218', '#1e1e28', '#2e2e3c', '#444456', '#5e5e74'),     # crow-black, a little blue
    brass=('#2a1a06', '#4e3410', '#7a561c', '#a67e30', '#cca44c', '#ecd080'),
    glow_brew=('#1e2a04', '#3a5208', '#628a10', '#94c024', '#c4e05a', '#eef8a8'),  # Mother Mire's plague brew (option A only)
)


def skirt_of(S, J, draw, above=0.6):
    """the part of a long garment below the belt, drawn again in the skirt layer (over the near leg), so both legs
    are inside it and only come out under its hem (review 20261201-2357: never a leg through a hole in a robe).
    draw(S) draws the garment; everything it draws above the belt (pelvis - above) is cut away"""
    n0 = len(S.shapes); draw(S); y = J['pelvis'][1] - above
    for sh in S.shapes[n0:]: S.cut(sh, [(-99, -99), (299, -99), (299, y), (-99, y)])


class LegsInRobe:
    """review 20261202-1028: a leg never shows above a robe's hem nor past its edges. Marks which shapes are the legs
    (hooks far_arm / far_leg / torso / near_leg, in human()'s draw order) and, from the skirt layer (so the cut moves
    with the robe), cuts away every part of them above the hem line: they only come out from under it"""
    def __init__(self, S, hem): self.S, self.hem, self.m = S, hem, {}
    def mark(self, k): self.m[k] = len(self.S.shapes)
    def cut(self, S):
        C = UD.CTX
        if C is not None and (getattr(C, 'P', None) or {}).get('dead'): return      # lying, the legs lie out behind the robe
        (xl, yl), (xr, yr) = self.hem; m = self.m
        poly = [(-99, -99), (299, -99), (299, yr - 0.3), (xr, yr - 0.3), (xl, yl - 0.3), (-99, yl - 0.3)]
        for i in list(range(m['f0'], m['f1'])) + list(range(m['n0'], m['n1'])): S.cut(S.shapes[i], poly)


def soft_elbow(J, sd, seg=7.8):
    """the elbow halfway down the arm: upper arm and forearm the same length (half the drawn arm, at most seg), the
    elbow bent to the side the drawn elbow was on (review 20261202: a long upper arm and a stub of forearm bent
    sharply near the hand looked wrong)"""
    sh, el, ha = J['sh_' + sd], J['el_' + sd], J['ha_' + sd]
    dx, dy = ha[0] - sh[0], ha[1] - sh[1]; d = math.hypot(dx, dy) or 1.0; m = (sh[0] + dx / 2, sh[1] + dy / 2)
    s = max(d / 2 * 1.06, min((math.dist(sh, el) + math.dist(el, ha)) / 2, seg))
    nx, ny = -dy / d, dx / d; side = 1.0 if (el[0] - sh[0]) * nx + (el[1] - sh[1]) * ny >= 0 else -1.0
    h = math.sqrt(max(0.0, s * s - (d / 2) ** 2))
    J['el_' + sd] = (m[0] + nx * h * side, m[1] + ny * h * side)
    return J



# ------------------------------------------------------------ the scout's short bow (option A), animated
SCOUT_GRIP, SCOUT_DRAW = (33.0, 17.0), (15.5, 18.0)
SCOUT_TIPS = ((SCOUT_GRIP[0] + 6.0, SCOUT_GRIP[1] - 9.6), (SCOUT_GRIP[0] - 2.6, SCOUT_GRIP[1] + 9.4))


def scout_string(k, to=SCOUT_DRAW):
    """the string's nocking point: k 0 at rest (just behind the stave), 1 drawn to `to` (the still: the near hand; the
    animation draws to her cheek, opts draw_to)"""
    (tx, ty), (bx, by) = SCOUT_TIPS; rest = ((tx + bx) / 2 - 1.4, (ty + by) / 2)
    return (rest[0] + (to[0] - rest[0]) * k, rest[1] + (to[1] - rest[1]) * k)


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


def bow_px(S, grip, top, bot, sp, r='wood', tone=3):
    """a short bow (the stave as scenes/undead.py bow) with its string as an unbroken 1-px line"""
    gx, gy = grip
    S.stroke([top, (gx + 1.5, (top[1] + gy) / 2), (gx + 2, gy), (gx + 1.5, (bot[1] + gy) / 2), bot], [0.8, 1.4, 1.8, 1.4, 0.8], r, tone, **dict(CL, jag=0.05))
    if sp is not None: px_line(S, [top, sp, bot], 'bone', 4)                                                 # None: the string drawn elsewhere


def bow_arrow(S, nock, point):
    """an arrow from its nock to its point: an ash shaft, ochre fletching, a steel head"""
    dx, dy = point[0] - nock[0], point[1] - nock[1]; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
    S.stroke([nock, point], 0.6, 'wood', 4, **FL)
    S.pix([(nock[0] + ux * 0.8, nock[1] + uy * 0.8 - 0.8), (nock[0] + ux * 1.8, nock[1] + uy * 1.8 - 0.8)], 'ochre', 4)
    S.pix([(point[0] + ux * 0.6, point[1] + uy * 0.6)], 'steel', 5)



# ------------------------------------------------------------ the hamlet's gear
def straw_hat(S, c, r='straw', tone=3, seed=0, brim=6.6):
    """a farmer's wide straw hat, the brim a little ragged"""
    x, y = c
    S.poly([(x - 3.0, y - 2.4), (x - 2.4, y - 5.6), (x + 0.8, y - 6.6), (x + 3.0, y - 5.4), (x + 3.4, y - 2.4)], r, tone, seed=seed, **CLH,
           tex=[dict(kind='folds', sx=3, sy=1, thr=0.8, seed=seed)])
    S.stroke([(x - 3.0, y - 2.9), (x + 3.4, y - 2.9)], 0.8, 'russet', 2, **FL)                           # the band
    S.poly([(x - brim, y - 0.6), (x - 3.4, y - 2.6), (x + 3.8, y - 2.6), (x + brim + 0.8, y - 1.0), (x + brim + 0.4, y + 0.2), (x - brim + 0.6, y + 0.4)],
           r, tone - 1, seed=seed + 1, **dict(CLH, jag=0.3))


def sickle(S, hand, ang, L=4.5, r='metal', tone=3):
    """a short wooden grip and a hooked blade curving forward"""
    hx, hy = hand; dx, dy = _dir(ang, 1); nx, ny = -dy, dx
    t = (hx + dx * L, hy + dy * L)
    S.stroke([(hx - dx * 1.5, hy - dy * 1.5), t], 1.2, 'wood', 3, **CL)
    pts = []
    for k in range(9):
        a = -0.2 + k * 0.42; R = 4.4
        pts.append((t[0] + dx * R * math.sin(a) - nx * R * (1 - math.cos(a)) + nx * 0.0, t[1] + dy * R * math.sin(a) - ny * R * (1 - math.cos(a))))
    S.stroke(pts, [1.4, 1.5, 1.4, 1.2, 1.0, 0.8, 0.7, 0.6, 0.5], r, tone, **dict(MT, hi=0.3))
    S.stroke(pts[2:6], 0.5, r, min(5, tone + 2), **FL)


def nasal_helm(S, c, r='steel', tone=3, rust=0.0, seed=0):
    """a conical iron cap with a nose guard"""
    x, y = c; o = dict(MT)
    if rust: o['tex'] = [dict(kind='alt', ramp='rust', scale=1.0, thr=1.2 - rust, seed=seed)]
    S.poly([(x - 3.9, y - 1.2), (x - 3.2, y - 4.4), (x + 0.2, y - 7.2), (x + 3.2, y - 4.8), (x + 4.2, y - 1.6)], r, tone, seed=seed, **o)
    S.stroke([(x - 3.9, y - 1.4), (x + 4.2, y - 1.8)], 1.1, r, tone - 1, **FL)                              # the brow band
    S.stroke([(x + 3.9, y - 1.8), (x + 4.4, y + 1.2)], 1.0, r, tone, **FL)                                 # the nasal
    S.pix([(x - 0.6, y - 5.0)], r, min(5, tone + 2))


def mail_coif(S, c, r='steel', tone=2, seed=0, cap=None):
    """a mail hood framing the face and falling on the shoulders; cap: a ramp for a leather cap over it"""
    x, y = c
    S.poly([(x - 4.4, y + 5.4), (x - 4.6, y - 1.6), (x - 3.4, y - 4.8), (x + 0.6, y - 6.0), (x + 3.6, y - 4.8), (x + 4.4, y - 2.6),
            (x + 1.8, y - 2.8), (x + 0.2, y - 0.6), (x + 0.2, y + 3.2), (x + 2.6, y + 4.4), (x + 4.4, y + 4.2), (x + 3.6, y + 6.4), (x - 2.0, y + 7.0)],
           r, tone, seed=seed, **dict(MT, hi=0.15), tex=[dict(kind='alt', ramp=r, scale=0.6, thr=0.8, seed=seed)])
    if cap: S.poly([(x - 3.8, y - 3.2), (x - 2.8, y - 5.6), (x + 0.6, y - 6.6), (x + 3.6, y - 5.2), (x + 4.0, y - 3.4)], cap, 2, seed=seed + 1, **CLH)


def feather_cap(S, c, r='russet', tone=3, plume='linen', seed=0):
    """a soft leather cap with a short peak and a feather swept back"""
    x, y = c
    S.poly([(x - 3.8, y - 1.6), (x - 3.0, y - 4.8), (x + 0.6, y - 5.8), (x + 3.4, y - 4.4), (x + 5.4, y - 2.4), (x + 3.6, y - 1.8)], r, tone, seed=seed, **CLH)
    S.stroke([(x - 1.2, y - 4.4), (x - 4.8, y - 7.4), (x - 7.8, y - 8.0)], [1.4, 1.2, 0.6], plume, 4, **FL)
    S.stroke([(x - 1.8, y - 4.6), (x - 5.6, y - 7.0)], 0.5, plume, 2, **FL)


def scarf_mask(S, c, r='linen', tone=3, seed=0):
    """a cloth wrapped over nose and mouth against the smoke"""
    x, y = c
    S.poly([(x - 2.4, y + 0.0), (x + 4.4, y - 0.4), (x + 5.0, y + 1.0), (x + 4.0, y + 3.8), (x + 0.6, y + 5.0), (x - 2.6, y + 3.4)], r, tone, seed=seed, **CLH)
    S.stroke([(x - 3.4, y + 1.0), (x - 6.0, y + 3.6)], [1.4, 0.8], r, tone - 1, **FL)                     # the knot's tail


def goggle_mask(S, c, seed=0):
    """a plague hunter's leather mask: smoked glass goggles, a snout of linen stuffed with herbs"""
    x, y = c
    S.poly([(x - 2.6, y - 3.4), (x + 3.6, y - 3.8), (x + 4.6, y - 1.0), (x + 6.4, y + 1.0), (x + 6.0, y + 2.6), (x + 3.6, y + 3.0),
            (x + 2.6, y + 4.6), (x - 2.0, y + 4.4), (x - 3.2, y + 1.0)], 'leather', 2, seed=seed, **CLH)
    S.ellipse((x + 2.8, y - 1.2), 1.4, 1.3, 'brass', 3, **MT); S.ellipse((x + 2.9, y - 1.2), 0.8, 0.7, 'void', 1, **FL)
    S.pix([(x + 2.5, y - 1.6)], 'linen', 4)                                                              # glint on the glass
    S.stroke([(x + 4.4, y + 0.6), (x + 6.2, y + 1.6)], 1.2, 'linen', 2, **FL)                              # the herb snout's wrap


def broad_hat(S, c, r='leather', tone=2, brim=7.0, seed=0):
    """a wide-brimmed leather hat with a low round crown"""
    x, y = c
    S.poly([(x - 3.4, y - 2.6), (x - 2.6, y - 6.0), (x + 1.0, y - 6.8), (x + 3.4, y - 5.6), (x + 3.8, y - 2.6)], r, tone, seed=seed, **CLH)
    S.poly([(x - brim, y - 1.2), (x - 3.6, y - 3.0), (x + 4.0, y - 3.0), (x + brim + 0.8, y - 2.0), (x + brim + 0.2, y - 0.8), (x - brim + 0.4, y - 0.2)],
           r, tone - 1, seed=seed + 1, **CLH)


def tonsure(S, c, r='hair', tone=3, seed=0):
    """a monk's ring of hair round a shaved crown"""
    x, y = c
    S.poly([(x - 3.8, y + 0.4), (x - 3.6, y - 2.6), (x - 2.4, y - 3.8), (x - 1.2, y - 2.6), (x - 1.6, y - 0.4), (x - 1.8, y + 1.4)], r, tone, seed=seed, **CLH)
    S.stroke([(x - 2.6, y - 3.6), (x + 2.6, y - 3.8)], 0.9, r, tone - 1, **FL)


def club(S, hand, ang, L=8.0, r='wood', tone=3, bands=None):
    """a heavy wooden club thickening to the head; bands: a ramp for iron bands round it"""
    hx, hy = hand; dx, dy = _dir(ang, 1); nx, ny = -dy, dx
    h = (hx + dx * L, hy + dy * L)
    S.stroke([(hx - dx * 1.6, hy - dy * 1.6), (hx + dx * L * 0.5, hy + dy * L * 0.5), h], [1.1, 1.6, 2.6], r, tone, **dict(CL, jag=0.1))
    if bands:
        for t in (0.62, 0.86):
            p = (hx + dx * L * t, hy + dy * L * t); w = 1.0 + 1.6 * t
            S.stroke([(p[0] + nx * w, p[1] + ny * w), (p[0] - nx * w, p[1] - ny * w)], 0.7, bands, 3, **FL)
        S.pix([(h[0] + nx * 1.4, h[1] + ny * 1.4), (h[0] + dx * 1.2, h[1] + dy * 1.2)], bands, 4)


def kite_shield(S, top, w=10.0, h=19.0, r='russet', tone=3, rim='ochre', emblem=None, tilt=0.0, seed=0, arrows=()):
    """a tall kite shield seen face-on: rounded top, long taper to a point. arrows: (u, v, ang) spent arrows stuck in
    it (u, v from 0..1 across and down the face)"""
    x, y = top
    def P(u, v): return (x + u * w * 0.5 + tilt * v * h, y + v * h)
    out = [P(-1, 0.12), P(-0.7, 0.0), P(0, -0.04), P(0.7, 0.0), P(1, 0.12), P(0.92, 0.45), P(0.5, 0.78), P(0, 1.0), P(-0.5, 0.78), P(-0.92, 0.45)]
    S.poly(out, rim, 2, **MT)
    k = 0.86
    inn = [P(-k, 0.14), P(-0.64, 0.05), P(0, 0.02), P(0.64, 0.05), P(k, 0.14), P(0.8, 0.45), P(0.42, 0.76), P(0, 0.93), P(-0.42, 0.76), P(-0.8, 0.45)]
    S.poly(inn, r, tone, seed=seed, **dict(MT, hi=0.16), tex=[dict(kind='folds', sx=1, sy=3, thr=0.9, seed=seed)])
    if emblem: emblem(S, P(0.05, 0.36))
    for u, v, a in arrows:
        p = P(u, v); dx, dy = _dir(a, 1)
        S.stroke([p, (p[0] - dx * 8, p[1] - dy * 8)], 0.8, 'straw', 4, **FL)
        e = (p[0] - dx * 8, p[1] - dy * 8); nx, ny = -dy, dx
        S.stroke([(e[0] + dx * 1.6 + nx * 0.9, e[1] + dy * 1.6 + ny * 0.9), (e[0] + nx * 0.4, e[1] + ny * 0.4)], 0.6, 'linen', 4, **FL)
        S.stroke([(e[0] + dx * 1.6 - nx * 0.9, e[1] + dy * 1.6 - ny * 0.9), (e[0] - nx * 0.4, e[1] - ny * 0.4)], 0.6, 'linen', 3, **FL)


def sheaf(S, c, r='ochre', tone=4):
    """the hamlet's wheat sheaf: three stalks bound in the middle"""
    x, y = c
    for d in (-1.2, 0, 1.2):
        S.stroke([(x + d * 0.4, y + 2.6), (x + d, y - 2.0)], 0.6, r, tone - 1, **FL)
        S.pix([(x + d, y - 2.4)], r, tone)
    S.stroke([(x - 1.0, y + 0.4), (x + 1.0, y + 0.4)], 0.6, r, tone - 2, **FL)


def burning_sheaf(S, c, seed=0, flame_h=10.0):
    """a bundle of straw on the tines, alight"""
    x, y = c
    S.poly([(x - 4.6, y - 0.6), (x - 1.0, y - 2.6), (x + 3.6, y - 2.8), (x + 5.4, y + 0.6), (x + 3.0, y + 3.8), (x - 1.6, y + 4.2), (x - 4.8, y + 2.6)],
           'straw', 4, seed=seed, **dict(CLH, jag=0.35), tex=[dict(kind='folds', sx=3, sy=1, thr=0.7, seed=seed)])
    for k in range(4): S.stroke([(x - 4.0 + k * 2.4, y + 3.6), (x - 3.4 + k * 2.6, y + 6.0)], 0.6, 'straw', 3, **FL)   # loose straws hanging
    S.stroke([(x - 0.4, y - 2.4), (x + 0.2, y + 3.8)], 0.9, 'russet', 2, **FL)                              # the binding
    S.poly([(x - 2.0, y - 2.0), (x + 3.4, y - 2.4), (x + 3.0, y - 0.6), (x - 1.6, y - 0.2)], 'soot', 2, seed=seed + 1, **dict(CLH, jag=0.3))
    fire_still(S, (x + 0.6, y - 2.0), 3.8, flame_h, seed=seed + 2)


def fire_lance(S, hand, ang, L=24.0, back=6.0, seed=0, flame_h=6.0):
    """a fire lance: an ash pole, a spike, and just behind it a brass pot of burning pitch that spits fire forward;
    the pilot flame on the pot rises"""
    hx, hy = hand; dx, dy = _dir(ang, 1); nx, ny = -dy, dx
    a = (hx - dx * back, hy - dy * back); b = (hx + dx * L, hy + dy * L)
    S.stroke([a, b], 1.3, 'wood', 3, **CL)
    spearhead(S, (b[0] + dx * 4.5, b[1] + dy * 4.5), ang, L=5, w=2.2, r='steel', tone=3)
    p = (hx + dx * (L - 5), hy + dy * (L - 5))
    S.poly([(p[0] + nx * 2.0 - dx * 2.6, p[1] + ny * 2.0 - dy * 2.6), (p[0] + nx * 2.4 + dx * 1.6, p[1] + ny * 2.4 + dy * 1.6),
            (p[0] + nx * 1.0 + dx * 3.6, p[1] + ny * 1.0 + dy * 3.6), (p[0] - nx * 1.0 + dx * 3.6, p[1] - ny * 1.0 + dy * 3.6),
            (p[0] - nx * 2.4 + dx * 1.6, p[1] - ny * 2.4 + dy * 1.6), (p[0] - nx * 2.0 - dx * 2.6, p[1] - ny * 2.0 - dy * 2.6)], 'brass', 3, **MT)
    S.stroke([(p[0] + nx * 2.2 - dx * 0.6, p[1] + ny * 2.2 - dy * 0.6), (p[0] - nx * 2.2 - dx * 0.6, p[1] - ny * 2.2 - dy * 0.6)], 0.6, 'brass', 5, **FL)
    m = (p[0] + dx * 3.8, p[1] + dy * 3.8)                                                                 # the pot's mouth
    fire_still(S, (m[0] - nx * 0.4, m[1] - ny * 0.4 + 0.4), 1.8, flame_h, seed=seed)
    return m


def fuel_keg(S, c, r='wood', tone=2):
    """a small keg of pitch on the back, iron hoops"""
    x, y = c
    S.poly([(x - 2.8, y - 4.2), (x + 2.4, y - 4.4), (x + 3.0, y), (x + 2.4, y + 4.4), (x - 2.8, y + 4.2), (x - 3.4, y)], r, tone, **dict(CL, jag=0.1),
           tex=[dict(kind='folds', sx=3, sy=1, thr=0.8, seed=3)])
    for yy in (-2.6, 2.6): S.stroke([(x - 3.1, yy + y), (x + 2.8, yy + y - 0.2)], 0.7, 'metal', 2, **FL)


def cresset_pike(S, hand, ang, L=26.0, back=5.0, seed=0, flame_h=9.0):
    """a pike with an iron cage of burning coals below its point, for burning the dead where they lie"""
    hx, hy = hand; dx, dy = _dir(ang, 1); nx, ny = -dy, dx
    a = (hx - dx * back, hy - dy * back); b = (hx + dx * L, hy + dy * L)
    S.stroke([a, b], 1.3, 'wood', 3, **CL)
    spearhead(S, (b[0] + dx * 6, b[1] + dy * 6), ang, L=6, w=2.4, r='steel', tone=3)
    c = (hx + dx * (L - 3), hy + dy * (L - 3))
    for k in (-1, 0, 1):                                                                                   # the cage's bars
        S.stroke([(c[0] + nx * k * 2.4 - dx * 3, c[1] + ny * k * 2.4 - dy * 3), (c[0] + nx * k * 2.8 + dx * 2.6, c[1] + ny * k * 2.8 + dy * 2.6)], 0.6, 'metal', 2, **FL)
    S.ellipse(c, 2.2, 2.2, 'glow_fire', 3, **GLOW((0, -1), (2, 4)))                                        # the coals
    S.pix([(c[0] + 0.6, c[1] - 0.4)], 'glow_fire', 5)
    base = (c[0], c[1] - 1.4)
    if not UD.live_fire(S, base, 2.4 * 1.1, flame_h, seed=seed, ramp='glow_fire'):                         # animated: a live flame,
        if UD.CTX is not None and S.warp is not None:                                                       # rising straight up
            wp = S.warp; bx, by = wp(*base); S.warp = None; fire_still(S, (bx, by), 2.4, flame_h, seed=seed); S.warp = wp
        else: fire_still(S, base, 2.4, flame_h, seed=seed)


def lantern(S, top, r='brass', tone=3, size=1.0, light=1.0, seed=0, chain=0.0, broken=False):
    """a church lantern: a pierced brass cap, glass panes full of holy light, a foot; hung by its ring at top (chain:
    the length of chain above the ring). broken: the glass shattered and the flame out, a few shards left in the frame"""
    x, y = top; s = size
    if chain: S.stroke([(x, y - chain), (x, y)], 0.6, 'metal', 3, **FL)
    S.ellipse((x, y + 0.6 * s), 0.9 * s, 0.9 * s, r, tone, **MT)                                           # the ring
    S.poly([(x - 1.0 * s, y + 1.4 * s), (x + 1.0 * s, y + 1.4 * s), (x + 3.0 * s, y + 3.6 * s), (x - 3.0 * s, y + 3.6 * s)], r, tone, **MT)
    if broken:                                                                                              # dark and empty, shards in the frame
        S.poly([(x - 2.6 * s, y + 3.6 * s), (x + 2.6 * s, y + 3.6 * s), (x + 2.8 * s, y + 9.4 * s), (x - 2.8 * s, y + 9.4 * s)], 'soot', 1, **FL)
        S.poly([(x - 2.6 * s, y + 3.6 * s), (x - 0.8 * s, y + 3.6 * s), (x - 2.0 * s, y + 6.0 * s)], 'white', 3, **FL)
        S.poly([(x + 2.8 * s, y + 9.4 * s), (x + 1.0 * s, y + 9.4 * s), (x + 2.2 * s, y + 7.0 * s)], 'white', 2, **FL)
        for u in (-2.7, 2.7): S.stroke([(x + u * s, y + 3.6 * s), (x + u * 1.04 * s, y + 9.4 * s)], 0.6, r, tone - 1, **FL)
        S.stroke([(x, y + 3.6 * s), (x + 0.9 * s, y + 6.2 * s), (x + 0.2 * s, y + 9.4 * s)], 0.6, r, tone - 1, **FL)   # a bent strut
    else:
        S.poly([(x - 2.6 * s, y + 3.6 * s), (x + 2.6 * s, y + 3.6 * s), (x + 2.8 * s, y + 9.4 * s), (x - 2.8 * s, y + 9.4 * s)], 'glow_holy', 4,
               **GLOW((0, -1), (3, 5)))
        for u in (-2.7, 0.0, 2.7): S.stroke([(x + u * s, y + 3.6 * s), (x + u * 1.04 * s, y + 9.4 * s)], 0.6, r, tone - 1, **FL)
        S.ellipse((x, y + 6.4 * s), 1.0 * s, 1.5 * s, 'glow_holy', 5, **FL)                                # the flame
    S.poly([(x - 3.2 * s, y + 9.2 * s), (x + 3.2 * s, y + 9.2 * s), (x + 2.2 * s, y + 10.8 * s), (x - 2.2 * s, y + 10.8 * s)], r, tone - 1, **MT)
    if light and not broken: holy_glow(S, (x, y + 6.4 * s), 2.4 * s * light, (2, 4), n=3, seed=seed)
    return (x, y + 6.4 * s)


def crook_staff(S, foot, top, hook=4.0, r='wood', tone=3):
    """a tall staff ending in a shepherd's hook bending forward (a lantern hangs from it)"""
    S.stroke([foot, top], 1.4, r, tone, **dict(CL, jag=0.05))
    x, y = top
    pts = [(x, y)] + [(x + hook * 0.5 * (1 - math.cos(a)) + 0.0, y - hook * 0.5 * math.sin(a)) for a in np.linspace(0.3, math.pi, 7)]
    pts = [(x + (p[0] - x) * 1.6, p[1]) for p in pts]
    S.stroke(pts, 1.3, r, tone, **dict(CL, jag=0.05))
    return pts[-1]


def gnarled_staff(S, foot, top, r='wood', tone=2, seed=0):
    """a crooked branch for a staff, a knot near the top"""
    r_ = np.random.default_rng(seed); pts = []
    for t in np.linspace(0, 1, 7):
        pts.append((foot[0] + (top[0] - foot[0]) * t + r_.uniform(-0.6, 0.6) * (0 < t < 1), foot[1] + (top[1] - foot[1]) * t))
    S.stroke(pts, [1.0, 1.2, 1.3, 1.4, 1.5, 1.8, 1.6], r, tone, **dict(CL, jag=0.12))
    S.stroke([pts[-2], (pts[-2][0] + 2.6, pts[-2][1] - 2.0)], [1.0, 0.5], r, tone, **FL)                  # a twig


def hanging_pot(S, ring, glow=True, seed=0, empty=False):
    """a small iron pot hanging from a chain, its brew steaming (glowing green if glow); empty: spilled, dark inside"""
    x, y = ring
    S.stroke([(x, y), (x - 1.2, y + 3.0), (x + 1.2, y + 3.0), (x, y)], 0.5, 'metal', 3, **FL)
    S.poly([(x - 3.0, y + 3.2), (x + 3.0, y + 3.2), (x + 2.6, y + 6.4), (x + 1.2, y + 7.4), (x - 1.2, y + 7.4), (x - 2.6, y + 6.4)], 'metal', 2, **MT)
    if empty:
        S.ellipse((x, y + 3.4), 2.6, 0.8, 'metal', 1, **FL); S.pix([(x + 1.6, y + 3.4)], 'glow_brew', 2)       # a last smear of brew
    elif glow:
        S.ellipse((x, y + 3.4), 2.6, 0.8, 'glow_brew', 4, **FL)
        S.pix([(x - 1.0, y + 1.6), (x + 1.2, y + 0.2), (x - 0.4, y - 1.8)], 'glow_brew', 3)                 # bubbles rising
        S.pix([(x + 2.2, y + 6.6)], 'glow_brew', 3)                                                         # a drip
    else:
        S.ellipse((x, y + 3.4), 2.6, 0.8, 'bog', 2, **FL)
        S.stroke([(x - 0.6, y + 2.6), (x + 0.4, y + 0.0), (x - 0.4, y - 2.6)], [1.2, 1.0, 0.5], 'linen', 2, **FL)   # grey steam


def bottles(S, pts, glow=True):
    """little flasks hanging on a cord"""
    for k, (x, y) in enumerate(pts):
        S.stroke([(x, y - 1.6), (x, y - 0.6)], 0.6, 'leather', 3, **FL)
        S.ellipse((x, y + 0.6), 1.2, 1.4, 'glow_brew' if glow and k % 2 == 0 else 'bog', 3 if glow else 3, **FL)


def crow(S, c, ang=0.0, wing=0.0):
    """a carrion crow perched, facing right (wing > 0: half open)"""
    x, y = c
    S.poly([(x - 3.2, y + 0.6), (x - 1.6, y - 1.6), (x + 1.2, y - 2.2), (x + 2.4, y - 1.0), (x + 1.6, y + 1.6), (x - 1.0, y + 2.0), (x - 4.6, y + 2.8)],
           'feather', 4, **dict(CLH, jag=0.15, hi=0.3))
    S.stroke([(x - 2.4, y + 0.2), (x + 1.0, y - 1.6)], 0.6, 'feather', 5, **FL)                           # the sheen on its back
    S.ellipse((x + 2.2, y - 2.2), 1.4, 1.2, 'feather', 4, **FL)
    S.poly([(x + 3.2, y - 2.6), (x + 5.2, y - 2.0), (x + 3.2, y - 1.6)], 'soot', 4, **FL)                  # the beak
    S.pix([(x + 2.6, y - 2.6)], 'linen', 4)
    if wing: S.poly([(x - 1.0, y - 1.0), (x - 4.0 - wing, y - 4.0 - wing), (x - 6.0 - wing, y - 2.4), (x - 2.0, y + 0.6)], 'feather', 2, **dict(CLH, jag=0.2))
    S.stroke([(x + 0.2, y + 1.8), (x + 0.4, y + 3.2)], 0.5, 'soot', 4, **FL)


def ladle(S, hand, ang, L=12.0, r='wood', tone=3, glow=False):
    """a long wooden ladle, its bowl dripping"""
    hx, hy = hand; dx, dy = _dir(ang, 1)
    b = (hx + dx * L, hy + dy * L)
    S.stroke([(hx - dx * 3, hy - dy * 3), b], 1.0, r, tone, **CL)
    S.ellipse((b[0] + dx * 1.6, b[1] + dy * 1.6 + 0.6), 2.2, 1.6, r, tone - 1, **CL)
    S.pix([(b[0] + dx * 1.6, b[1] + 3.0), (b[0] + dx * 1.2, b[1] + 4.6)], 'glow_brew' if glow else 'bog', 3)


def mitre(S, c, r='white', tone=4, trim='gold', seed=0):
    """a bishop's tall mitre, two peaks seen from the side, a gold band"""
    x, y = c
    S.poly([(x - 3.6, y - 2.4), (x - 3.0, y - 7.6), (x - 0.6, y - 11.0), (x + 1.4, y - 8.6), (x + 3.0, y - 10.4), (x + 4.2, y - 6.6), (x + 3.8, y - 2.4)],
           r, tone, seed=seed, **CL)
    S.stroke([(x - 3.6, y - 2.8), (x + 3.8, y - 2.8)], 1.0, trim, 3, **FL)
    S.stroke([(x + 0.4, y - 3.0), (x + 0.4, y - 9.4)], 0.8, trim, 3, **FL)
    S.pix([(x + 0.4, y - 6.0)], 'glow_holy', 4)


def chasuble(S, J, r='white', tone=4, trim='gold', hem=26.0, w=9.0, seed=0, foot=None):
    """long vestments to the ground: an alb, a chasuble over it with a gold orphrey down the front"""
    cx, cy = J['chest']; px, py = J['pelvis']; fy = foot or (py + hem)
    UD.robe(S, (cx - 4.6, cy - 1.4), (cx + w * 0.6, cy - 2.0), (px - 7.4, fy), (px + w * 0.9, fy), r, tone, seed=seed, ragged_hem=False, folds=5)
    S.poly([(cx - 4.4, cy - 1.0), (cx + w * 0.7, cy - 1.8), (px + w * 0.9, py + 5), (px + 1.0, py + 7.6), (px - 5.6, py + 5.4)], r, tone - 1, seed=seed + 1,
           **CL2, tex=[dict(kind='folds', sx=1, sy=4, thr=0.8, seed=seed)])
    S.stroke([(cx + 1.6, cy - 1.4), (px + 1.8, py + 7.0)], 1.4, trim, 3, **FL)                             # the orphrey
    S.stroke([(px - 6.0, fy - 0.4), (px + w * 0.9, fy - 0.4)], 0.8, trim, 2, **FL)


# ================================================================ Torch Farmer (swarming): the hamlet's angry farmers
def farmer_a():
    """a farmer in a wide straw hat leaning in with a torch thrust at the dead and a sickle raised behind, shirt
    sleeves rolled, soot on his face and shirt"""
    S = new(48, 50); J = J_(19, 48, lean=0.12, wide=1.1, el_n=(22.5, 30), ha_n=(28, 28), el_f=(22, 20), ha_f=(19, 13.5), head=(22.5, 13.5))
    soft_elbow(J, 'n'); soft_elbow(J, 'f')                                    # rev1: even arms, a soft elbow
    def far_arm(S): UD.carry(S, 'hand_f'); sickle(S, J['ha_f'], -2.1, L=4.5)
    def torso(S):
        tunic(S, J, 'linen', 3, hem=5, belt='russet', seed=101, flare=0.6)
        cx, cy = J['chest']; S.pix([(cx + 2, cy + 3), (cx + 3, cy + 4), (cx - 1, cy + 6)], 'soot', 3)   # soot on the shirt
    def head(c):
        face(S, c, 'skin', 3, mouth='open', seed=102); S.pix([(c[0] - 1.0, c[1] + 1.4), (c[0] + 0.2, c[1] + 2.4)], 'soot', 3)
        straw_hat(S, c, 'straw', 3, seed=103)
    def near_arm(S): UD.carry(S, 'hand_n'); torch(S, J['ha_n'], ang=-0.75, L=10, seed=104, flame_h=9)
    human(S, J, dict(far_arm=far_arm, torso=torso, near_arm=near_arm), head=head, legs='wool', boots='leather')
    return S


def farmer_b():
    """a big farmer charging with a hayfork held in both hands, a burning sheaf of straw on its tines; a sooty smock,
    a bald crown with a fringe of red hair, shouting"""
    S = new(52, 50); J = J_(18, 48, lean=0.1, wide=1.2, el_n=(22.5, 31), ha_n=(25.5, 30.5), el_f=(24, 27.5), ha_f=(29.5, 27), head=(21.5, 13.5))
    def torso(S):
        gambeson(S, J, 'linen', 3, w=9.2, hem=6.5, rows=0, seed=111)
        cx, cy = J['chest']; px, py = J['pelvis']
        S.poly([(px - 3, py + 2), (px + 5, py + 1), (px + 6, py + 6), (px - 3.6, py + 6.8)], 'soot', 2, seed=112, **dict(CLH, jag=0.3))  # soot on the smock
        S.stroke([(px - 4.4, py - 0.4), (px + 6.2, py - 0.8)], 1.0, 'wool', 2, **FL)
    def head(c):
        face(S, c, 'skin', 3, mouth='open', beard='hair_red', beard_tone=3, seed=113)
        x, y = c; S.poly([(x - 3.8, y + 0.2), (x - 3.4, y - 2.0), (x - 1.6, y - 2.2), (x - 1.4, y + 0.6)], 'hair_red', 3, **CLH)   # the fringe
    def near_arm(S):
        UD.carry(S, 'hand_n'); pitchfork(S, J['ha_n'], -0.5, L=17, back=7)
        dx, dy = _dir(-0.5, 1); b = (J['ha_n'][0] + dx * 20.5, J['ha_n'][1] + dy * 20.5)
        burning_sheaf(S, b, seed=114, flame_h=11)
    human(S, J, dict(torso=torso, near_arm=near_arm), head=head, legs='wool', boots='leather', arms='linen')
    return S


# ================================================================ Village Guard: the reeve's stubborn militia
def vguard_a():
    """a guard in the reeve's russet gambeson and a nasal helm, square on his feet, a buckler punched forward and a
    flanged mace raised behind"""
    S = new(50, 50); J = J_(19, 48, lean=0.03, wide=1.25, el_n=(22.5, 30.5), ha_n=(28.5, 29.5), el_f=(21.5, 20), ha_f=(17.5, 14.5), head=(21.5, 12.5))
    def far_arm(S): UD.carry(S, 'hand_f'); mace(S, J['ha_f'], -2.35, L=9, r='steel', tone=3)
    def torso(S):
        gambeson(S, J, 'russet', 3, w=9.4, hem=6.5, rows=4, seed=121)
        px, py = J['pelvis']; S.stroke([(px - 4.6, py - 0.4), (px + 6.4, py - 0.8)], 1.3, 'leather', 2, **FL); S.pix([(px + 1.6, py - 0.6)], 'ochre', 4)
        cx, cy = J['chest']; sheaf(S, (cx + 3.4, cy + 4.2), 'ochre', 4)
    def head(c): face(S, c, 'skin', 3, beard='hair_red', beard_tone=2, seed=122); nasal_helm(S, c, 'steel', 3, rust=0.25, seed=123)
    def front(S): UD.carry(S, 'hand_n'); shield_round(S, (J['ha_n'][0] + 1.4, J['ha_n'][1]), 4.2, 'wood', 2, rim='metal', boss='steel', seed=124)
    human(S, J, dict(far_arm=far_arm, torso=torso, front=front), head=head, legs='wool_grey', boots='leather', arms='russet')
    return S


def vguard_b():
    """an older, barrel-chested guard in a mail coif under a leather cap and a leather jerkin over russet, the buckler
    held out on his far arm, the mace hanging easy in his near hand: he is not moving"""
    S = new(50, 50); J = J_(19, 48, lean=-0.02, wide=1.3, el_n=(19, 31), ha_n=(21.5, 37.5), el_f=(27, 27), ha_f=(31, 26), head=(21, 12.5))
    soft_elbow(J, 'n'); soft_elbow(J, 'f')                                    # rev1: even arms, a soft elbow
    def far_arm(S): UD.carry(S, 'hand_f'); shield_round(S, (J['ha_f'][0] + 0.8, J['ha_f'][1] - 0.4), 4.4, 'russet', 3, rim='metal', boss='steel', seed=135)
    def torso(S):
        tunic(S, J, 'russet', 3, hem=6.5 * UD.opt('skirt_k', 1.0), belt=None, w=9.6, seed=131, flare=1.4 * UD.opt('skirt_k', 1.0))   # skirt_k: animated only, lying
        cx, cy = J['chest']; px, py = J['pelvis']
        S.poly([(cx - 4.4, cy - 0.6), (cx + 6.6, cy - 1.0), (cx + 7.6, cy + 6), (px + 7.0, py + 1), (px - 4.6, py + 1.4), (cx - 4.8, cy + 6)],
               'leather', 3, seed=132, **dict(MT, hi=0.12))                                                 # the jerkin, a belly under it
        S.stroke([(px - 4.6, py + 0.6), (px + 7.0, py + 0.2)], 1.3, 'wool', 1, **FL); S.pix([(px + 2.0, py + 0.4)], 'metal', 4)
    def head(c): face(S, c, 'skin', 3, beard='hair_grey', beard_tone=3, age=0.6, seed=133); mail_coif(S, c, 'steel', 2, seed=134, cap='leather')
    def near_arm(S): UD.carry(S, 'hand_n'); mace(S, J['ha_n'], 1.75, L=8.5, r='steel', tone=3)
    human(S, J, dict(far_arm=far_arm, torso=torso, near_arm=near_arm), head=head, legs='wool', boots='leather', arms='wool_grey')
    return S


# ================================================================ Archer Scout (swift): quick bows, quicker legs
def scout_a():
    """a scout crouched low and loosing on the run, the short bow canted, a feathered leather cap, a short russet cape
    flying, light leathers"""
    S = new(54, 48); J = J_(20, 46, lean=0.24, wide=1.3, el_n=(18.5, 19.5), ha_n=(15.5, 18), el_f=(28, 18), ha_f=(33, 17), head=(25.5, 11))
    def back(S):
        cloak(S, (J['chest'][0] - 2.5, J['chest'][1] - 2), (J['chest'][0] + 3, J['chest'][1] - 2.4), (J['pelvis'][0] - 12, J['pelvis'][1] + 1),
              (J['pelvis'][0] - 2, J['pelvis'][1] + 3), 'russet', 2, seed=141, fly=4.0, ragged_hem=True)
    def far_arm(S):
        UD.carry(S, 'hand_f'); gx, gy = J['ha_f']; t, b = SCOUT_TIPS                                     # canted forward at the top
        bow_px(S, J['ha_f'], t, b, None, r='wood', tone=3)                                                 # the stave, in her far hand
    def near_arm(S):                                                                                          # animated only: a new arrow from the quiver
        if UD.opt('hand_arrow', False):
            UD.carry(S, 'hand_n'); x, y = J['ha_n']; bow_arrow(S, (x - 3.0, y + 2.2), (x + 9.0, y - 4.0))
    def front(S):                                                                                             # the string and the arrow: in front of her
        UD.carry(S, 'hand_f'); gx, gy = J['ha_f']; t, b = SCOUT_TIPS
        sp = scout_string(UD.opt('pull', 1.0), UD.opt('draw_to', SCOUT_DRAW))                              # 1: drawn to the near hand, as in the still
        if UD.opt('arrow', False): bow_arrow(S, sp, (gx + 3.0, gy - 0.2))
        px_line(S, [t, sp, b], 'bone', 4)
    def torso(S):
        tunic(S, J, 'leather', 3, hem=4.5, belt='wool', seed=142, flare=0.4)
        quiver(S, (J['pelvis'][0] - 4.5, J['pelvis'][1] - 1), (J['pelvis'][0] - 7.5, J['pelvis'][1] + 6), 'leather', n=3, fletch='ochre')
    def head(c): face(S, c, 'skin', 3, seed=143); feather_cap(S, c, 'russet', 3, plume='ochre', seed=144)
    human(S, J, dict(back=back, far_arm=far_arm, torso=torso, near_arm=near_arm, front=front), head=head, legs='wool_grey', boots='leather', arms='leather')
    return S


def scout_b():
    """a lean scout with a scarf over her mouth against the smoke, nocking an arrow from the three held against the
    bow grip, a quiver at the hip, a hood down on her shoulders; light on her feet"""
    S = new(48, 48); J = J_(19, 46, lean=0.1, wide=1.1, el_n=(23, 23.5), ha_n=(27.5, 21.5), el_f=(25.5, 26), ha_f=(30.5, 25), head=(22, 10.5))
    def back(S): quiver(S, (15, 26), (12, 35), 'leather', n=4, fletch='linen')
    def far_arm(S):
        gx, gy = J['ha_f']
        bow(S, J['ha_f'], (gx - 0.5, gy - 12.0), (gx - 1.0, gy + 11.0), r='wood', tone=3)
        for k in range(3):                                                                                 # spare arrows held against the grip
            a = -0.55 - k * 0.12; dx, dy = _dir(a, 1)
            S.stroke([(gx - dx * 3, gy - dy * 3), (gx + dx * 8, gy + dy * 8)], 0.6, 'wood', 3, **FL)
            S.pix([(gx + dx * 8.6, gy + dy * 8.6)], 'steel', 4)
    def torso(S):
        tunic(S, J, 'moss', 3, hem=5, belt='leather', seed=151, flare=0.3)
        cx, cy = J['chest']; S.poly([(cx - 4.2, cy - 1.8), (cx + 3.0, cy - 2.6), (cx + 4.0, cy + 1.0), (cx - 4.6, cy + 2.0)], 'russet', 2, seed=152, **CLH)   # hood down
    def head(c): face(S, c, 'skin', 3, seed=153); hair_cap(S, c, 'hair', 2, seed=154, long=3); scarf_mask(S, c, 'russet', 4, seed=155)
    def near_arm(S):
        UD.carry(S, 'hand_n'); hx, hy = J['ha_n']; dx, dy = _dir(-0.25, 1)
        S.stroke([(hx - dx * 2, hy - dy * 2), (hx + dx * 10, hy + dy * 10)], 0.6, 'wood', 3, **FL)        # the arrow being nocked
        S.pix([(hx + dx * 10.6, hy + dy * 10.6)], 'steel', 4)
    human(S, J, dict(back=back, far_arm=far_arm, torso=torso, near_arm=near_arm), head=head, legs='wool', boots='leather', arms='moss')
    return S


# ================================================================ Plague Hunter: burns corpses before you can raise them
def plague_a():
    """a hunter in a broad leather hat and a goggled herb mask, a heavy soot-black coat and apron, a keg of pitch on his
    back; both hands on a fire lance whose brass pot spits fire"""
    S = new(62, 50); J = J_(18, 48, lean=0.08, wide=1.15, el_n=(22, 30.5), ha_n=(25, 30), el_f=(25, 28), ha_f=(30, 27.5), head=(21.5, 12.5))
    def back(S): fuel_keg(S, (13.5, 23), 'wood', 2)
    def torso(S):
        cx, cy = J['chest']; px, py = J['pelvis']
        UD.robe(S, (cx - 4.4, cy - 1.6), (cx + 5.6, cy - 2.0), (px - 6.4, py + 11), (px + 6.6, py + 10.4), 'soot', 3, seed=161, ragged_hem=True, folds=4)
        S.poly([(cx + 0.6, cy + 1.0), (cx + 5.0, cy + 0.6), (px + 6.0, py + 9.6), (px + 0.4, py + 10.0)], 'leather', 3, seed=162, **CLH)   # the apron
        S.stroke([(cx - 3.6, cy - 1.0), (px - 3.6, py - 2)], 0.9, 'leather', 2, **FL)                       # the keg's strap
    def head(c): face(S, c, 'skin', 3, seed=163); goggle_mask(S, c, seed=164); broad_hat(S, c, 'leather', 2, brim=7.0, seed=165)
    def near_arm(S): UD.carry(S, 'hand_n'); fire_lance(S, J['ha_n'], -0.2, L=26, back=8, seed=166, flame_h=6)
    human(S, J, dict(back=back, torso=torso, near_arm=near_arm), head=head, legs='soot', boots='leather', arms='soot')
    return S


def plague_b():
    """a hunter in a hooded, tarred leather coat, the face wrapped in linen to the eyes, holding up a pike with an iron
    cage of burning coals below its point; heavy gauntlets"""
    S = new(50, 58); J = J_(19, 56, lean=0.04, wide=1.15, el_n=(23.5, 36), ha_n=(27.5, 33.5), el_f=(26, 30), ha_f=(29.5, 25), head=(21.5, 20))
    def torso(S):
        cx, cy = J['chest']; px, py = J['pelvis']
        UD.robe(S, (cx - 4.6, cy - 1.8), (cx + 5.8, cy - 2.2), (px - 7.0, py + 12), (px + 7.0, py + 11.4), 'soot', 2, seed=171, ragged_hem=True, folds=3)
        S.stroke([(px - 4.4, py - 0.6), (px + 6.2, py - 1.0)], 1.2, 'leather', 3, **FL)
        for k in range(3): S.pix([(px - 3.6 + k * 1.6, py + 0.4)], 'brass', 4)
    def head(c):
        face(S, c, 'skin', 3, seed=172); x, y = c
        S.poly([(x - 2.0, y - 0.2), (x + 4.6, y - 0.6), (x + 5.0, y + 1.2), (x + 3.8, y + 4.0), (x - 1.6, y + 4.4)], 'linen', 2, seed=173, **CLH)   # the wrap
        hood_up(S, c, 'soot', 3, seed=174)
    def near_arm(S): UD.carry(S, 'hand_n'); cresset_pike(S, J['ha_n'], -1.2, L=24, back=14, seed=175, flame_h=9)
    human(S, J, dict(torso=torso, near_arm=near_arm), head=head, legs='soot', boots='leather', arms='soot', couters='leather')
    return S


# ================================================================ Priest Acolyte (warded): club and catechism
def pacolyte_a():
    """a young tonsured acolyte in a brown habit under a white surplice, the catechism held up and glowing in one hand,
    a stout club in the other; the Dawn sun hangs at his chest"""
    S = new(46, 50); J = J_(19, 48, lean=0.02, el_n=(22.5, 30.5), ha_n=(27.5, 30), el_f=(24, 22), ha_f=(27, 16.5), head=(21, 12.5))
    def far_arm(S): holy_book(S, (J['ha_f'][0] + 0.6, J['ha_f'][1] - 0.6), 'crimson'); holy_glow(S, (J['ha_f'][0] + 0.8, J['ha_f'][1] - 2.6), 1.8, (2, 4))
    def torso(S):
        cx, cy = J['chest']; px, py = J['pelvis']
        UD.robe(S, (cx - 4.2, cy - 1.4), (cx + 5.0, cy - 1.8), (px - 6.4, 47.8), (px + 7.4, 47.6), 'wool', 3, seed=181, ragged_hem=False, folds=4)
        S.poly([(cx - 4.4, cy - 1.0), (cx + 5.2, cy - 1.6), (px + 6.4, py + 4), (px - 5.6, py + 4.6)], 'white', 4, seed=182, **CL2,
               tex=[dict(kind='folds', sx=1, sy=3, thr=0.8, seed=182)])                                     # the surplice
        S.stroke([(cx + 0.4, cy - 1.6), (cx + 1.6, cy + 3.6)], 0.5, 'gold', 2, **FL); sun_emblem(S, (cx + 1.8, cy + 4.6), 'gold', 3, rays=False)
        holy_glow(S, (cx + 1.8, cy + 4.6), 1.2, (2, 3))
    def head(c): face(S, c, 'skin', 3, seed=183); tonsure(S, c, 'hair', 3, seed=184)
    def near_arm(S): UD.carry(S, 'hand_n'); club(S, J['ha_n'], -0.6, L=8.5, r='wood', tone=3)
    human(S, J, dict(far_arm=far_arm, torso=torso, near_arm=near_arm), head=head, legs='wool', boots='leather', arms='white')
    return S


def pacolyte_b():
    """a stout hooded acolyte raising an iron-banded club, a great catechism chained to his rope girdle; a sun disc on
    his breast glows"""
    S = new(48, 50); J = J_(19, 48, lean=0.0, wide=1.15, el_n=(23.5, 30.5), ha_n=(27.5, 26), el_f=(25.5, 29), ha_f=(28, 31), head=(21, 12.5))
    soft_elbow(J, 'n'); soft_elbow(J, 'f')                                    # rev1: even arms, a soft elbow
    cx, cy = J['chest']; px, py = J['pelvis']; LG = LegsInRobe(S, ((px - 6.2, py + 9.8), (px + 7.8, py + 9.4)))
    def robe(S): UD.robe(S, (cx - 4.6, cy - 1.4), (cx + 6.0, cy - 1.8), (px - 6.2, py + 9.8), (px + 7.8, py + 9.4), 'linen', 3, seed=191, ragged_hem=False, folds=4)
    def far_arm(S): LG.mark('f0')
    def far_leg(S): LG.mark('f1')
    def near_leg(S): LG.mark('n1')
    def torso(S):                                             # rev2: to the knee, the legs inside it, the book at the girdle
        robe(S); sun_emblem(S, (cx + 2.4, cy + 3.6), 'gold', 3, rays=True); holy_glow(S, (cx + 2.4, cy + 3.6), 1.6, (2, 3)); LG.mark('n0')
    def skirt(S):
        LG.cut(S); skirt_of(S, J, robe)                       # rev3: no leg above the hem, nor past the robe's front
        S.stroke([(px - 4.8, py - 0.4), (px + 7.0, py - 0.8)], 1.0, 'straw', 2, **FL)                       # rope girdle
        S.stroke([(px + 3.0, py - 0.6), (px + 3.6, py + 0.6)], 0.5, 'metal', 3, **FL)                       # the chain
        holy_book(S, (px + 4.6, py + 2.6), 'russet')
    def head(c): face(S, c, 'skin', 3, seed=192, mouth=True); hood_up(S, c, 'linen', 3, seed=193)
    def near_arm(S): UD.carry(S, 'hand_n'); club(S, J['ha_n'], -1.05, L=9.5, r='wood', tone=3, bands='metal')
    human(S, J, dict(far_arm=far_arm, far_leg=far_leg, torso=torso, near_leg=near_leg, skirt=skirt, near_arm=near_arm), head=head, legs='wool', boots='leather', arms='linen')
    return S


# ================================================================ Shieldman (armored): kite shields turn arrows aside
def shieldman_a():
    """a shieldman behind a tall russet kite shield with the ochre sheaf, a nasal helm over a mail coif, a spear held
    overhand above the shield's rim"""
    S = new(52, 52); J = J_(19, 50, lean=0.04, wide=1.15, el_n=(23, 33), ha_n=(28, 31), el_f=(22.5, 21), ha_f=(25, 16), head=(21.5, 14.5))
    def far_arm(S):
        UD.carry(S, 'hand_f'); hx, hy = J['ha_f']; dx, dy = _dir(0.1, 1)
        shaft(S, (hx - dx * 12, hy - dy * 12), (hx + dx * 13, hy + dy * 13), 1.2, 'wood', 3); spearhead(S, (hx + dx * 19, hy + dy * 19), 0.1, L=6, w=2.4, r='steel')
    def torso(S):
        gambeson(S, J, 'wool_grey', 3, w=9.4, hem=7, rows=0, seed=201)
        px, py = J['pelvis']; S.poly([(px - 4.8, py + 4.8), (px + 6.6, py + 4.4), (px + 6.8, py + 7.4), (px - 4.8, py + 7.8)], 'steel', 2, **MT)   # mail skirt
    def head(c):
        face(S, c, 'skin', 3, seed=202); mail_coif(S, c, 'steel', 2, seed=203); nasal_helm(S, c, 'steel', 3, seed=204)
    def front(S):
        UD.carry(S, 'hand_n'); hx, hy = J['ha_n']
        kite_shield(S, (hx + 1.5, hy - 12.5), w=11, h=22, r='russet', tone=3, rim='ochre', seed=205, emblem=lambda S, c: sheaf(S, c, 'ochre', 4))
    human(S, J, dict(far_arm=far_arm, torso=torso, front=front), head=head, legs='wool_grey', boots='leather', arms='wool_grey', couters='steel')
    return S


def shieldman_b():
    """a shieldman in a mail hauberk and an open bascinet, his kite shield bristling with spent arrows, a falchion raised
    behind it to strike"""
    S = new(52, 54); J = J_(19, 52, lean=0.06, wide=1.2, el_n=(23, 35), ha_n=(28, 33.5), el_f=(21.5, 22), ha_f=(19.5, 15.5), head=(21.5, 16.5))
    def far_arm(S): UD.carry(S, 'hand_f'); sword(S, J['ha_f'], -2.1, L=9, w=3.2, r='steel', tone=3, seed=211)
    def torso(S):
        cx, cy = J['chest']; px, py = J['pelvis']
        S.poly([(cx - 4.4, cy - 1.6), (cx + 6.0, cy - 2.0), (cx + 7.2, cy + 6), (px + 6.8, py + 8), (px - 5.0, py + 8.4), (cx - 4.8, cy + 6)],
               'steel', 2, seed=212, **dict(MT, hi=0.14), tex=[dict(kind='alt', ramp='steel', scale=0.6, thr=0.8, seed=212)])   # hauberk
        S.stroke([(px - 4.4, py - 0.6), (px + 6.4, py - 1.0)], 1.2, 'leather', 2, **FL)
        S.poly([(cx - 2.6, cy - 0.8), (cx + 4.6, cy - 1.2), (px + 4.4, py + 7.0), (px - 2.8, py + 7.4)], 'russet', 3, seed=213, **CL2)   # surcoat
    def head(c): face(S, c, 'skin', 3, beard='hair', beard_tone=3, seed=214); bascinet(S, c, 'steel', 3, seed=215)
    def front(S):
        UD.carry(S, 'hand_n'); hx, hy = J['ha_n']
        kite_shield(S, (hx + 1.0, hy - 12.5), w=11, h=22, r='russet', tone=3, rim='steel', seed=216, emblem=lambda S, c: sheaf(S, c, 'ochre', 4),
                    arrows=[(-0.35, 0.22, 0.3), (0.4, 0.4, 0.05), (-0.05, 0.62, 0.4)])
    human(S, J, dict(far_arm=far_arm, torso=torso, front=front), head=head, legs='steel', boots='leather', arms='steel', couters='steel')
    return S


# ================================================================ Mother Mire, Queen of Carrion (mid boss)
def mire_a():
    """a bent bog crone under a hood of moss and rags, stringy grey hair, flasks of her brew on a cord, leaning on a
    crooked staff from which an iron pot of plague brew hangs and bubbles; the brew glows sickly green"""
    S = new(52, 52, k=1.3); J = J_(19, 50, lean=0.28, wide=1.0, el_n=(24, 33), ha_n=(28.5, 30), el_f=(25, 34), ha_f=(28.5, 33), head=(26, 19))
    soft_elbow(J, 'n'); soft_elbow(J, 'f')                                    # rev1: even arms, a soft elbow
    def back(S):
        cx, cy = J['chest']; S.ellipse((cx - 2.0, cy - 0.6), 5.4, 4.6, 'bog', 2, seed=221, **CL2)            # her hump under the shawl
    def far_arm(S): pass
    cx, cy = J['chest']; px, py = J['pelvis']
    def robe(S): UD.robe(S, (cx - 5.6, cy - 2.6), (cx + 5.0, cy - 2.4), (px - 9.0, 45.4), (px + 9.4, 45.0), 'bog', 3, seed=222, ragged_hem=True, folds=5)
    def shawl(S):
        S.poly([(cx - 6.4, cy - 3.6), (cx + 5.6, cy - 3.4), (cx + 7.4, cy + 4), (px + 4, py - 1)] + ragged((px + 4, py - 1), (px - 8, py + 1), 3, 2, 223) + [(cx - 7.6, cy + 4)],
               'moss', 3, seed=224, **dict(CL2, jag=0.2), tex=[dict(kind='folds', sx=1, sy=2, thr=0.7, seed=224)])
    def torso(S): robe(S); shawl(S)                           # rev2: the robe to her shins, her legs inside it
    def skirt(S):
        skirt_of(S, J, robe); skirt_of(S, J, shawl, above=2.6)                                              # the shawl's ragged edge over it
        bottles(S, [(px - 2.4, py + 1.2), (px + 0.4, py + 1.8), (px + 3.2, py + 1.4)], glow=True)
    def head(c):
        face(S, c, 'skin_pale', 3, age=1.0, seed=225, mouth=True); x, y = c
        S.stroke([(x - 1.0, y - 1.4), (x - 2.0, y + 6.4)], [1.2, 0.6], 'hair_grey', 3, **FL); S.stroke([(x + 0.6, y - 2.0), (x + 0.4, y + 5.4)], [1.0, 0.5], 'hair_grey', 4, **FL)
        hood_up(S, c, 'moss', 3, seed=226, peak=(-3.0, -6.0))
    def near_arm(S):
        UD.carry(S, 'hand_n'); top = (J['ha_n'][0] + 3.0, J['ha_n'][1] - 15.0)
        gnarled_staff(S, (J['ha_n'][0] + 1.0, 50.0), top, 'wood', 2, seed=227)
        S.stroke([top, (top[0] + 4.4, top[1] + 1.0)], 1.1, 'wood', 2, **CL)                                # a branch the pot hangs from
        hanging_pot(S, (top[0] + 4.0, top[1] + 1.4), glow=True, seed=228, empty=UD.opt('spilt', False))     # spilt: animated only
    human(S, J, dict(back=back, far_arm=far_arm, torso=torso, skirt=skirt, near_arm=near_arm), head=head, legs='bog', boots='leather', skin='skin_pale')
    return S


def mire_b():
    """the Queen of Carrion standing tall in a cloak of crow feathers, a crown of reeds and bones, a carrion crow on her
    raised fist, a long brewing ladle raised in the other hand; no glow: her brew is a murky black-green"""
    S = new(54, 56, k=1.3); J = J_(19, 54, lean=0.0, wide=1.05, el_n=(24, 37), ha_n=(29, 34), el_f=(26.5, 24), ha_f=(29.5, 18.5), head=(21.5, 18))
    def back(S):
        cx, cy = J['chest']; px, py = J['pelvis']
        cloak(S, (cx - 5.4, cy - 2.4), (cx + 3.6, cy - 3.0), (px - 11.4, 54), (px + 0.0, 54), 'feather', 3, seed=231, ragged_hem=True, folds=6)
    def far_arm(S): crow(S, (J['ha_f'][0] + 0.6, J['ha_f'][1] - 3.0), wing=2.5)
    def torso(S):
        cx, cy = J['chest']; px, py = J['pelvis']
        UD.robe(S, (cx - 4.6, cy - 1.8), (cx + 5.6, cy - 2.2), (px - 7.6, 53.8), (px + 8.6, 53.6), 'bog', 3, seed=232, ragged_hem=True, folds=4)
        S.poly([(cx - 5.6, cy - 3.0), (cx + 5.4, cy - 3.0), (cx + 6.6, cy + 2.4)] + ragged((cx + 6.6, cy + 2.4), (cx - 6.6, cy + 3.6), 4, 1.8, 233) + [(cx - 6.6, cy + 3.6)],
               'feather', 3, seed=234, **dict(CL2, jag=0.25))                                               # feathered collar
        S.stroke([(px - 4.4, py - 0.6), (px + 6.4, py - 1.0)], 1.0, 'leather', 2, **FL)
        bottles(S, [(px - 1.6, py + 1.0), (px + 1.4, py + 1.4)], glow=False)
    def head(c):
        face(S, c, 'skin_pale', 3, age=0.7, seed=235, mouth=True); x, y = c
        hair_cap(S, c, 'hair_grey', 2, seed=236, long=7, fringe=False)
        for k, (dx, h) in enumerate([(-3.0, 4.0), (-1.4, 6.2), (0.4, 5.0), (2.0, 6.6), (3.4, 3.8)]):    # reeds and little bones
            S.stroke([(x + dx * 0.9, y - 3.6), (x + dx, y - 3.6 - h)], 0.7, 'straw' if k % 2 else 'bone', 2 if k % 2 else 4, **FL)
        S.stroke([(x - 3.6, y - 3.4), (x + 3.8, y - 3.6)], 0.9, 'leather', 2, **FL)
    def near_arm(S): UD.carry(S, 'hand_n'); ladle(S, J['ha_n'], -0.55, L=11, r='wood', tone=3, glow=False)
    human(S, J, dict(back=back, far_arm=far_arm, torso=torso, near_arm=near_arm), head=head, legs='bog', boots='leather', skin='skin_pale', arms='feather')
    return S


# ================================================================ The Lantern Priest, Keeper of the Flame (region boss)
def lantern_a():
    """a tall, gaunt old priest in white and gold vestments and a mitre, white-bearded, a crook-topped staff in his far
    hand from which hangs a great church lantern full of holy light; the other hand raised in blessing"""
    S = new(56, 60, k=1.45); J = J_(19, 58, h=1.06, lean=0.0, wide=0.95, el_n=(23, 41), ha_n=(27.5, 38), el_f=(25, 30), ha_f=(27, 24), head=(21.5, 18.5))
    def back(S): pass
    def far_arm(S):
        UD.carry(S, 'hand_f'); hx, hy = J['ha_f']
        end = crook_staff(S, (hx - 1.5, 58.4), (hx + 0.4, 7.0), hook=4.6, r='brass', tone=3)
        lantern(S, (end[0], end[1] + 2.4), 'brass', 3, size=1.1, light=1.0, seed=241, chain=2.4)
    def torso(S): chasuble(S, J, 'white', 4, trim='gold', w=9.6, seed=242, foot=57.8)
    def head(c): face(S, c, 'skin_pale', 3, beard='hair_grey', beard_tone=5, age=0.9, seed=243); mitre(S, c, 'white', 4, trim='gold', seed=244)
    def near_arm(S): S.pix([(J['ha_n'][0] + 1.4, J['ha_n'][1] - 1.6)], 'glow_holy', 4)
    human(S, J, dict(back=back, far_arm=far_arm, torso=torso, near_arm=near_arm), head=head, legs='white', boots='leather', arms='white', skin='skin_pale')
    return S


def lantern_b():
    """the priest under a heavy white hood and gold-trimmed mantle, holding his great lantern up before him by its
    ring so that its light falls on the dead; a censer chain at his belt, a long white beard"""
    S = new(58, 60, k=1.45); J = J_(19, 58, h=1.06, lean=0.06, wide=1.0, el_n=(25.5, 33), ha_n=(31, 24.5), el_f=(24.5, 37), ha_f=(28, 41), head=(22, 18.5))
    def back(S):
        cx, cy = J['chest']; px, py = J['pelvis']
        cloak(S, (cx - 5.6, cy - 2.6), (cx + 4.6, cy - 3.0), (px - 10.0, 57.6), (px + 2.0, 57.8), 'white', 3, seed=251, folds=5)
        S.stroke([(px - 10.0, 57.0), (px + 2.0, 57.2)], 0.8, 'gold', 3, **FL)
    px, py = J['pelvis']
    def vest(S): chasuble(S, J, 'white', 4, trim='gold', w=9.6, seed=252, foot=50.6)
    def torso(S): vest(S)                                     # rev2: to mid-shin, his legs inside it, in front of the mantle
    def skirt(S):
        skirt_of(S, J, vest)
        S.stroke([(px - 4.6, py - 0.4), (px + 8.0, py - 0.8)], 0.9, 'white', 2, **FL)                       # the cincture
        S.stroke([(px + 4.0, py - 0.4), (px + 5.0, py + 5.0), (px + 4.4, py + 7.0)], 0.5, 'metal', 3, **FL)
        S.ellipse((px + 4.4, py + 8.2), 1.4, 1.6, 'brass', 3, **MT)                                         # the censer
    def head(c): face(S, c, 'skin_pale', 3, beard='hair_grey', beard_tone=5, age=0.9, seed=253); hood_up(S, c, 'white', 4, seed=254)
    def near_arm(S):
        UD.carry(S, 'hand_n'); hx, hy = J['ha_n']
        lantern(S, (hx + 0.4, hy - 0.4), 'brass', 3, size=1.25, light=1.3 * UD.opt('lit', 1.0), seed=255, broken=UD.opt('broken', False))   # animated only
    human(S, J, dict(back=back, torso=torso, skirt=skirt, near_arm=near_arm), head=head, legs='wool_grey', boots='leather', arms='white', skin='skin_pale')
    return S


DESIGNS = dict(farmer=[farmer_a, farmer_b], vguard=[vguard_a, vguard_b], scout=[scout_a, scout_b], plague=[plague_a, plague_b],
               pacolyte=[pacolyte_a, pacolyte_b], shieldman=[shieldman_a, shieldman_b], mire=[mire_a, mire_b], lantern=[lantern_a, lantern_b])

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for u in sys.argv[2:] or list(DESIGNS):
        for i, fn in enumerate(DESIGNS[u]):
            img, em = render(fn()); n = f'{u}_{"AB"[i]}'
            img.save(f'{out}/{n}.png'); em.save(f'{out}/{n}_e.png')
