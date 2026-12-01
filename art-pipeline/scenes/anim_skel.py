"""Skeleton animation (the pilot: the Legionnaire, skeleton warrior A), built on the posable skeleton in
scenes/undead.py. A frame is a set of joint positions: the pelvis and chest move, the torso leans about the
pelvis, and elbows and knees are solved from the hands and feet (two-bone IK, bone lengths kept from the design),
so the bones never stretch. The gear (helm, tabard, pauldron, sword, shield) rides on the joints.

What the reference GIFs and the necromancer's second take teach, applied here:
  - small constant motion carries the idle: a knee bob, the skull lagging a frame behind the body, a flickering
    soul-fire trail from the eye, the tabard swaying;
  - anticipation before every action (the crouch and wind-up), then a bold smear crescent on the swing, a hit
    flash, and particles that linger after it;
  - detached parts react: on death the bones come apart and fall as separate pieces, bounce and settle into a pile,
    the helm pops off and rolls; on spawn the sword breaks the ground first and the dirt flies.

usage: python scenes/anim_skel.py <out dir>   (see tools/anim_skel_out.py for the sheets)"""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image
from scenes.undead import *                      # Sprite kit, PAL, skeleton(), stance(), sword(), shields, helms ...
from scenes.undead import _dir
from scenes.necro2d import ragged, skull as skull_front

FW, FH = 104, 74          # drawing size; frames are FW+2 x FH+2 (the renderer pads 1 px)
FX, FY = 40, 66           # where the design's stance foot point (x=20, y=44) lands
DX, DY = FX - 20, FY - 44
GROUND = FY - 0.5         # the soles rest here


def add(p, d): return (p[0] + d[0], p[1] + d[1])
def sub(p, q): return (p[0] - q[0], p[1] - q[1])
def rot(p, c, a):
    x, y = p[0] - c[0], p[1] - c[1]; ca, sa = math.cos(a), math.sin(a)
    return (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca)
def dist(p, q): return math.hypot(p[0] - q[0], p[1] - q[1])
def lerp(p, q, u): return (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u)


def design_joints():
    """the Legionnaire's joints from scenes/undead_designs.py (warrior_a), moved into the animation frame"""
    J = stance(20, 44, lean=0.12)
    J.update(el_n=(12.5, 17.5), ha_n=(11.5, 11), el_f=(26, 19), ha_f=(29, 22))
    return {k: add(v, (DX, DY)) for k, v in J.items()}


BASE = design_joints()
LEN = {k: dist(BASE[a], BASE[b]) for k, a, b in (('ua_n', 'sh_n', 'el_n'), ('fa_n', 'el_n', 'ha_n'), ('ua_f', 'sh_f', 'el_f'),
                                                ('fa_f', 'el_f', 'ha_f'), ('th_n', 'hip_n', 'kn_n'), ('sh_n_', 'kn_n', 'an_n'),
                                                ('th_f', 'hip_f', 'kn_f'), ('sh_f_', 'kn_f', 'an_f'))}


def _bend(a, b, c):
    return 1 if (c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0]) > 0 else -1


BEND = dict(n_arm=_bend(BASE['sh_n'], BASE['el_n'], BASE['ha_n']), f_arm=_bend(BASE['sh_f'], BASE['el_f'], BASE['ha_f']),
            n_leg=_bend(BASE['hip_n'], BASE['kn_n'], BASE['an_n']), f_leg=_bend(BASE['hip_f'], BASE['kn_f'], BASE['an_f']))


def ik(a, c, L1, L2, bend):
    """the middle joint of a two-bone chain from a to c (c is pulled in if out of reach)"""
    d = dist(a, c); d = max(abs(L1 - L2) + 0.05, min(L1 + L2 - 0.05, d))
    ux, uy = (c[0] - a[0]), (c[1] - a[1]); n = math.hypot(ux, uy) or 1; ux, uy = ux / n, uy / n
    ca = (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d); ang = math.acos(max(-1, min(1, ca))) * bend
    bx, by = ux * math.cos(ang) - uy * math.sin(ang), ux * math.sin(ang) + uy * math.cos(ang)
    return (a[0] + bx * L1, a[1] + by * L1)


def build(P):
    """joints for a pose: root (dx, dy) moves the pelvis and everything on it; lean tilts the upper body about the
    pelvis (+ forward); head (dx, dy) is the skull's own offset (lag); ha_n/ha_f/an_n/an_f are absolute hand and
    foot positions (default: carried with the body / planted); elbows and knees are solved"""
    r = P.get('root', (0, 0)); lean = P.get('lean', 0.0); J = dict(BASE)
    piv = add(BASE['pelvis'], r)
    for k in ('pelvis', 'hip_n', 'hip_f'): J[k] = add(BASE[k], r)
    for k in ('chest', 'neck', 'head', 'sh_n', 'sh_f'): J[k] = rot(add(BASE[k], r), piv, lean)
    hd = P.get('head', (0, 0)); J['head'] = add(J['head'], hd); J['neck'] = add(J['neck'], (hd[0] * 0.4, hd[1] * 0.4))
    for side in ('n', 'f'):
        sh = J['sh_' + side]
        ha = P.get('ha_' + side) or add(BASE['ha_' + side], sub(sh, BASE['sh_' + side]))
        J['ha_' + side] = ha
        J['el_' + side] = ik(sh, ha, LEN['ua_' + side], LEN['fa_' + side], BEND[side + '_arm'])
        an = P.get('an_' + side) or BASE['an_' + side]
        J['an_' + side] = an
        J['kn_' + side] = ik(J['hip_' + side], an, LEN['th_' + side], LEN['sh_' + side + '_'], BEND[side + '_leg'])
    return J


# ------------------------------------------------------------ the Legionnaire's gear on the joints
TAB_TOP = [(17, 14), (24, 13.5)]
TAB_BOT = [(24.5, 30)] + ragged((24.5, 34), (17.5, 34), 2, 3, 8) + [(17, 30)]
PAULDRON = [(16, 12.8), (19.8, 12), (21.2, 14.8), (18.5, 16.6), (15.8, 15.6)]
SH_OFF = (2, 1)


def gear_pts(pts, d): return [(x + DX + d[0], y + DY + d[1]) for x, y in pts]


def legionnaire(S, J, P):
    sa = P.get('sword', -2.3); sfront = P.get('sword_front', False); helm = P.get('helm', True)
    dc = sub(J['chest'], BASE['chest']); dp = sub(J['pelvis'], BASE['pelvis']); sway = P.get('sway', 0.0)
    dsn = sub(J['sh_n'], BASE['sh_n'])
    def swd(S):
        if P.get('sword_vis', True): sword(S, J['ha_n'], sa, L=11, w=2.6, r='silver', tone=3, rust=0.3)
    def back(S):
        if not sfront: swd(S)
    def torso(S):
        top = gear_pts(TAB_TOP, dc); bot = gear_pts(TAB_BOT, (dp[0] + sway, dp[1]))
        bot = [(x + sway * ((y - (30 + DY + dp[1])) / 4), y) for x, y in bot]
        tatter_cloth(S, top + bot, 'plum', 2, seed=8)
        a, b = add((16.5 + DX, 24.5 + DY), dp), add((25 + DX, 24 + DY), dp)
        S.stroke([a, b], 1.2, 'leather', 2, **FL); S.pix([add((21 + DX, 24 + DY), dp)], 'gold', 3)
    def head(S):
        if helm: kettle_helm(S, J['head'], 'metal', 3, rust=0.5)
    def near_arm(S):
        plate(S, gear_pts(PAULDRON, dsn), 'metal', 3, rivets=[add((18 + DX, 13.6 + DY), dsn)], rust=0.4, seed=4)
    def front(S):
        if P.get('shield', True):
            c = add(J['ha_f'], SH_OFF)
            shield_round(S, c, 7, 'plum', 2, rim='metal', boss='metal', seed=5)
            skull_front(S, (c[0] + 0.5, c[1] + 0.5), 5, r='bone', tone=4)
        if sfront: swd(S)
    skeleton(S, J, layers=dict(back=back, torso=torso, head=head, near_arm=near_arm, front=front),
             eye='glow_soul' if P.get('eyes', 1) else None, jaw=P.get('jaw', 0))


APAL = dict(PAL, soil=('#100b0a', '#1e140f', '#2f2018', '#432e22', '#5a3e2c'), snow=('#4a5a70', '#7c8ca4', '#b4c4d6', '#e4eef8'))


def frame():
    return Sprite(FW, FH, APAL, light=LIGHT)


def stack(*layers):
    """composite (img, em) layers of the same size back to front; the emissive follows what is on top"""
    img = Image.new('RGBA', layers[0][0].size, (0, 0, 0, 0)); em = np.zeros((img.height, img.width, 3), np.uint8)
    for li, le in layers:
        if li is None: continue
        img.alpha_composite(li); a = np.array(li)[..., 3] > 0; em[a] = np.array(le.convert('RGB'))[a]
    return img, Image.fromarray(em)


def clip_below(layer, y):
    """hide what is under the ground (image rows below draw-y y)"""
    a = np.array(layer[0]); e = np.array(layer[1]); r = int(math.floor(y)) + 2
    a[r:] = 0; e[r:] = 0
    return Image.fromarray(a), Image.fromarray(e)


def dither(layer, keep):
    BAY = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
    a = np.array(layer[0]); e = np.array(layer[1]); h, w = a.shape[:2]
    m = np.tile(BAY, (h // 4 + 1, w // 4 + 1))[:h, :w] >= keep; a[m] = 0; e[m] = 0
    return Image.fromarray(a), Image.fromarray(e)


def crescent(S, c, r0, r1, a0, a1, n=12, lead=1.0, ramp='glow_soul', core='silver'):
    """a smear: the band swept between radii r0 and r1 from angle a0 to a1, thin at the trailing end and full at the
    leading end; a bright core along the outer edge"""
    outer, inner, mid = [], [], []
    for k in range(n + 1):
        u = k / n; a = a0 + (a1 - a0) * u; w = (r1 - r0) * (0.15 + 0.85 * u ** 1.3) * lead
        outer.append((c[0] + math.cos(a) * r1, c[1] + math.sin(a) * r1))
        inner.append((c[0] + math.cos(a) * (r1 - w), c[1] + math.sin(a) * (r1 - w)))
        mid.append((c[0] + math.cos(a) * (r1 - w * 0.3), c[1] + math.sin(a) * (r1 - w * 0.3)))
    S.poly(outer + inner[::-1], ramp, 3, shade='grad', gdir=(math.cos(a1), math.sin(a1)), grange=(2, 4), jag=0.1, line=False)
    S.stroke(mid[n // 3:], [0.6 + 1.2 * (k / n) for k in range(n // 3, n + 1)], core, 5, **FL)


def eye_xy(J):
    x0, y0 = round(J['head'][0] - 5), round(J['head'][1] - 5.5)
    return (x0 + 9, y0 + 5)


def eye_trail(S, J, t, L=7.0, k=1.0):
    """soul fire leaking from the eye and streaming back past the skull (drawn behind the figure)"""
    x, y = J['head'][0] - 1, J['head'][1] - 1
    l = L * (0.8 + 0.2 * math.sin(2 * math.pi * t * 2)) * k
    w = 0.6 * math.sin(2 * math.pi * t)
    S.stroke([(x + 2, y), (x - l * 0.5, y - 1 + w), (x - l, y - 2.2 - w)], [2.2, 1.3, 0.5], 'glow_soul', 3,
             shade='grad', gdir=(1, 0.3), grange=(1, 4), jag=0.12, line=False)


def eye_glow(S, J, flare=0):
    """the burning eye; flare adds a cross of light round it"""
    x, y = eye_xy(J)
    S.pix([(x, y)], 'glow_soul', 5)
    if flare: S.pix([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], 'glow_soul', 4 if flare == 1 else 5)
    if flare >= 2: S.pix([(x + 2, y), (x - 2, y), (x, y - 2), (x, y + 2)], 'glow_soul', 3)


def s(x): return math.sin(2 * math.pi * x)


# ------------------------------------------------------------ states
def idle(n=8):
    """a guard stance: the knees give a 1 px bob, the skull lags a frame behind, the sword tip and shield follow a
    frame later, the tabard sways, the eye fire flickers, the jaw clicks once"""
    out = []
    for i in range(n):
        t = i / n; tl = (i - 1) / n
        dy = 0.6 * (1 - math.cos(2 * math.pi * t)); dyl = 0.6 * (1 - math.cos(2 * math.pi * tl))
        P = dict(root=(0, dy), head=(0, dyl - dy + 0.3 * s(t - 0.2)), sway=0.5 * s(t - 0.15),
                 ha_n=add(BASE['ha_n'], (0, dyl)), ha_f=add(BASE['ha_f'], (0, 0.7 * dyl)), sword=-2.3 + 0.05 * s(t - 0.25),
                 jaw=1 if i == 5 else 0)
        S = frame(); J = build(P)
        eye_trail(S, J, t); legionnaire(S, J, P); eye_glow(S, J)
        out.append(S.render(**STYLE))
    return out


def foot_path(ph, cx, S=10.0, lift=3.2):
    """a foot over one stride: planted and sliding back for half the cycle, then lifted and swung forward"""
    ph %= 1
    if ph < 0.5: return (cx + S / 2 - S * ph / 0.5, GROUND - 1)
    u = (ph - 0.5) / 0.5; e = u * u * (3 - 2 * u)
    return (cx - S / 2 + S * e, GROUND - 1 - lift * math.sin(math.pi * u))


def walk(n=8):
    """the march: feet on a contact-pass cycle, the pelvis lowest at each contact, the upper body leans in, the skull
    and the sword arm lag, the tabard trails, a puff of grave dust at each footfall, the eye fire streams back"""
    out = []
    cn = BASE['pelvis'][0] - 2.5; cf = BASE['pelvis'][0] + 2.5
    for i in range(n):
        t = i / n; tl = (i - 1) / n
        dy = 1.3 * (0.5 + 0.5 * math.cos(4 * math.pi * t)); dyl = 1.3 * (0.5 + 0.5 * math.cos(4 * math.pi * tl))
        P = dict(root=(0.4 * s(2 * t), dy), lean=0.06, head=(0, (dyl - dy) * 0.8), sway=-0.8 + 0.5 * s(2 * t),
                 an_n=foot_path(t, cn), an_f=foot_path(t + 0.5, cf),
                 ha_n=add(BASE['ha_n'], (0.6 * s(t), dyl)), ha_f=add(BASE['ha_f'], (1.2 * s(t + 0.5), 0.8 * dyl)),
                 sword=-2.3 + 0.08 * s(t - 0.2))
        S = frame(); J = build(P)
        for ph, cx in ((t, cn), ((t + 0.5) % 1, cf)):                       # dust where a foot has just landed
            if 0.0 <= ph < 0.13:
                x = cx + 5 - 10 * ph / 0.5
                S.pix([(x - 3, GROUND - 1), (x - 4, GROUND - 2), (x + 3, GROUND - 1.5)], 'bone', 1)
                S.pix([(x - 5, GROUND - 2.5)], 'bone', 2)
        eye_trail(S, J, t, L=9); legionnaire(S, J, P); eye_glow(S, J)
        out.append(S.render(**STYLE))
    return out


ATTACK = [  # root, lean, hand (from the shoulder), sword angle, front sword, front foot (from its base), shield hand, extra
    dict(root=(-1, 1.5), lean=-0.12, hand=(-7, -8), sword=-2.75, front=False, foot=(0, 0), sh=(-2, 1), head=(-0.5, 0), flare=1),
    dict(root=(-1.5, 2.2), lean=-0.2, hand=(-8, -5), sword=-3.1, front=False, foot=(0, 0), sh=(-2.5, 1.5), head=(-0.6, 0.3), flare=2, jaw=1),
    dict(root=(2.5, 1.5), lean=0.15, hand=(2, -8), sword=-1.05, front=True, foot=(3, -2), sh=(-1, 3), head=(0.3, 0)),
    dict(root=(5, 2), lean=0.32, hand=(9.5, 1), sword=0.3, front=True, foot=(6, 0), sh=(-1, 3.5), head=(0.6, 0.3), jaw=1),
    dict(root=(5, 2.6), lean=0.36, hand=(8, 5), sword=0.95, front=True, foot=(6, 0), sh=(-1, 3), head=(0.4, 0.6)),
    dict(root=(3.5, 1.6), lean=0.2, hand=(4, 1), sword=0.25, front=True, foot=(6, 0), sh=(0, 2), head=(0.2, 0.3)),
    dict(root=(1.5, 0.4), lean=0.07, hand=(-3, -7), sword=-1.75, front=False, foot=(3, -1.5), sh=(0, 0.5), head=(-0.2, 0)),
    dict(root=(0, -0.3), lean=0.0, hand=None, sword=-2.35, front=False, foot=(0, 0), sh=(0, -0.3), head=(0, 0.3))]
HIT = 3


def attack():
    """anticipation (crouch, sword drawn further back, the eye flares), a lunge with a step, the swing as a smear
    crescent, the hit with a flash at the blade, follow-through, sparks that linger, and back to guard"""
    out = []; base_sh = BASE['sh_n']
    for i, A_ in enumerate(ATTACK):
        P = dict(root=A_['root'], lean=A_['lean'], head=A_['head'], sword=A_['sword'], sword_front=A_['front'], jaw=A_.get('jaw', 0),
                 an_f=add(BASE['an_f'], A_['foot']), sway=-1.2 * A_['lean'] * 3)
        J0 = build(P)
        P['ha_n'] = add(J0['sh_n'], A_['hand']) if A_['hand'] else None
        P['ha_f'] = add(add(BASE['ha_f'], A_['root']), A_['sh'])
        J = build(P); S = frame(); B = frame(); F = frame()
        sh = J['sh_n']; R = dist(sh, J['ha_n']) + 14
        eye_trail(B, J, i / 8, L=6)
        if i == 2: crescent(B, sh, R - 9, R, -3.05, -1.2, lead=0.9)
        if i == 3: crescent(F, sh, R - 10, R + 0.5, -1.5, 0.28, lead=1.0)
        if i == 4:
            T = frame(); crescent(T, sh, R - 9, R, -0.6, 0.9, lead=0.7); F_ = dither(T.render(**STYLE), 0.5)
        legionnaire(S, J, P); eye_glow(S, J, A_.get('flare', 0))
        if i == HIT:                                                    # the hit flash at the blade
            tip = add(J['ha_n'], _dir(A_['sword'], 13))
            for a in (0, math.pi / 2, math.pi, -math.pi / 2):
                F.stroke([tip, add(tip, _dir(a + 0.35, 5))], [1.6, 0.4], 'glow_soul', 5, **FL)
            F.ellipse(tip, 1.4, 1.4, 'silver', 5, **FL)
        if i in (4, 5, 6):                                              # sparks drifting off the swing
            rng = np.random.default_rng(40 + i); tip = add(J0['sh_n'], (14, 2))
            for _ in range((7, 5, 3)[i - 4]):
                a = rng.uniform(-1.2, 1.0); d = rng.uniform(4, 9) + (i - 4) * 3
                F.pix([(tip[0] + math.cos(a) * d, tip[1] + math.sin(a) * d - (i - 4) * 1.5)], 'glow_soul', int(rng.choice((2, 3, 4))))
        layers = [B.render(**STYLE), S.render(**STYLE)]
        if i == 4: layers.append(F_)
        layers.append(F.render(**STYLE))
        out.append(stack(*layers))
    return out


class Piece:
    """a loose part falling under gravity from c0 to c1 (draw-y), turning by da, hopping once when it lands"""
    def __init__(self, c0, c1, da=0.0, delay=0.0, vy0=0.0, hop=0.18, spin_after=0.0):
        self.c0, self.c1, self.da, self.delay, self.vy0, self.hop, self.spin_after = c0, c1, da, delay, vy0, hop, spin_after

    def at(self, t, g=4.2):
        t = t - self.delay
        if t <= 0: return self.c0, 0.0, False
        h = self.c1[1] - self.c0[1]                                     # how far down it has to go
        v = self.vy0                                                    # vy0 < 0: thrown up first
        tl = (-v + math.sqrt(max(0.0, v * v + 2 * g * max(h, 0.1)))) / g  # time to land
        if t < tl:
            u = t / tl; y = self.c0[1] + v * t + 0.5 * g * t * t
            return (self.c0[0] + (self.c1[0] - self.c0[0]) * u, y), self.da * u, False
        tb = t - tl; hb = min(3.0, self.hop * abs(h)); db = 1.6
        if tb < db: return (self.c1[0], self.c1[1] - hb * math.sin(math.pi * tb / db)), self.da + self.spin_after * tb / db, True
        return self.c1, self.da + self.spin_after, True


def warp_piece(S, c0, c, a):
    S.warp = lambda x, y: add(rot((x, y), c0, a), sub(c, c0))


def unwarp(S): S.warp = None


DEATH_POSES = [
    dict(root=(-2, 0.5), lean=-0.3, head=(-1.5, -1.2), hand=(-9, -3), sh=(3, -2), jaw=2, flare=2),
    dict(root=(-1.5, 2.5), lean=-0.12, head=(-0.6, 1.4), hand=(-5, 5), sh=(1, 3), jaw=1, flare=0)]


def death():
    """struck: knocked back, the eye flares and the jaw drops; the soul goes out of him as a wisp from the eye and
    the core; then nothing holds the bones together: they come apart and fall as separate pieces, bounce and
    settle into a pile; the helm pops off and rolls, the sword clatters down behind, the shield tips over flat in
    front (hold the last frame)"""
    out = []
    for i, D in enumerate(DEATH_POSES):
        P = dict(root=D['root'], lean=D['lean'], head=D['head'], jaw=D['jaw'], sway=1.0 - i)
        J0 = build(P); P['ha_n'] = add(J0['sh_n'], D['hand']); P['ha_f'] = add(add(BASE['ha_f'], D['root']), D['sh'])
        P['sword'] = -2.75 if i == 0 else -2.0
        J = build(P); S = frame(); F = frame(); B = frame()
        if i == 0: eye_trail(B, J, 0.2, L=8)
        legionnaire(S, J, dict(P, eyes=1)); eye_glow(S, J, D['flare'])
        if i == 1:                                                      # the soul leaving: a wisp out of the eye
            x, y = eye_xy(J)
            F.stroke([(x, y), (x + 1, y - 4), (x - 1, y - 8), (x + 0.5, y - 11)], [1.6, 1.8, 1.2, 0.5], 'glow_soul', 4,
                     shade='grad', gdir=(0, 1), grange=(2, 5), jag=0.1, line=False)
        out.append(stack(B.render(**STYLE), S.render(**STYLE), F.render(**STYLE)))
    # ---- the collapse: every part becomes a piece falling from where it was in the sag pose
    J = build(dict(root=DEATH_POSES[1]['root'], lean=DEATH_POSES[1]['lean'], head=DEATH_POSES[1]['head'],
                   ha_n=add(build(dict(root=(-1.5, 2.5), lean=-0.12))['sh_n'], (-5, 5)), ha_f=add(add(BASE['ha_f'], (-1.5, 2.5)), (1, 3))))
    G = GROUND - 1; px = J['pelvis'][0]
    def mid(a, b): return lerp(J[a], J[b], 0.5)
    def bone_piece(a, b, c1, da, delay=0.0, w=2.4, tone=3):
        return ('bone', (J[a], J[b], w, tone), Piece(mid(a, b), c1, da, delay))
    pieces = [
        bone_piece('sh_f', 'el_f', (px + 7, G - 1), 1.2, w=2.2, tone=2), bone_piece('el_f', 'ha_f', (px + 11, G - 1), -1.1, w=2.0, tone=2),
        bone_piece('hip_f', 'kn_f', (px + 3, G - 1.2), 1.35, w=2.6, tone=2), bone_piece('kn_f', 'an_f', (px + 6, G - 0.8), 1.5, w=2.2, tone=2),
        ('tabard', None, Piece(J['pelvis'], (px, G - 1), 0.0)),
        ('pelvis', None, Piece(J['pelvis'], (px - 1, G - 1.5), 0.35)),
        ('ribs', None, Piece(J['chest'], (px + 1, G - 6.5), -1.15)),
        bone_piece('hip_n', 'kn_n', (px - 5, G - 1.2), -1.4, w=2.8), bone_piece('kn_n', 'an_n', (px - 9, G - 0.8), -1.5),
        bone_piece('sh_n', 'el_n', (px - 2, G - 3.5), -1.0, w=2.4), bone_piece('el_n', 'ha_n', (px - 8, G - 2.2), 1.3, w=2.2),
        ('sword', None, Piece(J['ha_n'], (px - 3, G - 0.8), math.pi - 2.0 - 0.04, 0.0, vy0=-1.0, hop=0.3)),
        ('skull', None, Piece(J['head'], (px + 5, G - 8), 0.0, 0.25, hop=0.12)),
        ('helm', None, Piece(J['head'], (px + 19, G - 1.0), 0.0, 0.0, vy0=-3.2, hop=0.2, spin_after=0.0)),
        ('shield', None, Piece(add(J['ha_f'], SH_OFF), (px + 12, G - 1.0), 0.0, 0.1, hop=0.1)),
    ]
    for k in range(6):                                                  # frames 2-7 of the death
        t = k + 0.9; S = frame(); F = frame(); B = frame()
        for kind, data, pc in pieces:
            c, a, landed = pc.at(t)
            if kind == 'bone':
                (pa, pb, w, tone) = data; warp_piece(S, pc.c0, c, a); bone(S, pa, pb, w, tone); unwarp(S)
                if kind == 'bone' and (pa is J['kn_n'] or pa is J['kn_f']): pass
            elif kind == 'sword':
                hand = c; ang = -2.0 - a
                sword(S, hand, ang, L=11, w=2.6, r='silver', tone=3, rust=0.3)
            elif kind == 'tabard':
                u = min(1.0, t / 3.0); top = J['chest'][1] + (G - 4 - J['chest'][1]) * u
                x0, x1 = px - 4 - 4 * u, px + 4 + 5 * u
                pts = [(x0 + 1, top + 1), (px, top - 0.5), (x1 - 1, top + 1)] + ragged((x1, G + 0.5), (x0, G + 0.5), 3, 1.0 + 2 * (1 - u), 8)
                tatter_cloth(S, pts, 'plum', 2, seed=8)
            elif kind == 'pelvis':
                warp_piece(S, pc.c0, c, a); pelvis(S, pc.c0, tone=3); unwarp(S)
            elif kind == 'ribs':
                warp_piece(S, pc.c0, c, a); ribcage(S, J['chest'], J['pelvis'], soul=False, tone=3); unwarp(S)
            elif kind == 'skull':
                skull_r(S, c, 8, tone=4, eye=None, jaw_open=1 if not landed else 0)
            elif kind == 'helm':
                spin = 0.0 if t < 0.5 else min(2 * math.pi, (t - 0.5) * 2.0)      # a full flip in the air, lands upright
                warp_piece(S, pc.c0, c, spin); kettle_helm(S, pc.c0, 'metal', 3, rust=0.5); unwarp(S)
            elif kind == 'shield':
                u = 0.0 if not landed else 1.0
                cc = c if not landed else (c[0], c[1])
                if not landed:
                    shield_round(S, cc, 7, 'plum', 2, rim='metal', boss='metal', seed=5)
                    skull_front(S, (cc[0] + 0.5, cc[1] + 0.5), 5, r='bone', tone=4)
                else:                                                   # tipped over: a flat disc on the ground
                    S.ellipse((cc[0], cc[1] - 0.8), 7.2, 2.2, 'metal', 3, **MT)
                    S.ellipse((cc[0] + 0.3, cc[1] - 1.0), 5.8, 1.3, 'plum', 2, **MT)
                    S.pix([(cc[0], cc[1] - 1.5), (cc[0] + 1, cc[1] - 1.5)], 'bone', 3)
            if landed and pc.at(t - 1)[2] is False:                     # just landed: a puff of grave dust
                F.pix([(c[0] - 3, G - 0.5), (c[0] + 3, G - 0.5), (c[0] - 4, G - 1.5), (c[0] + 4, G - 2)], 'bone', 1)
        if k == 0:                                                      # the soul rising out of him, fading
            x, y = J['head'][0] + 2, J['head'][1] - 10
            F.stroke([(x, y + 6), (x - 1, y + 2), (x + 0.5, y - 2)], [1.4, 1.2, 0.5], 'glow_soul', 3, **FL)
            F.pix([(x - 2, y - 4), (x + 2, y - 1), (x + 1, y - 6)], 'glow_soul', 2)
        if k == 1:
            x, y = J['head'][0] + 2, J['head'][1] - 16
            F.pix([(x, y), (x - 1, y - 3), (x + 2, y + 2)], 'glow_soul', 2); F.pix([(x + 1, y - 6)], 'glow_soul', 1)
        out.append(stack(B.render(**STYLE), S.render(**STYLE), F.render(**STYLE)))
    return out


def mound(S, cx, h, w=13, seed=0, front=True, open_=0.0):
    """the grave: a low heap of dark earth with a crust of snow; front=False draws the far rim (behind the body).
    open_ (0-1) splits the top where the body comes through"""
    rng = np.random.default_rng(seed); G = GROUND
    if h <= 0.2: return
    top = []
    for k in range(11):
        u = k / 10; x = cx - w + 2 * w * u
        y = G - h * math.sin(math.pi * u) ** 0.6 - (0.6 * rng.random() if 0 < k < 10 else 0)
        if open_ and abs(u - 0.5) < 0.22 * open_: y += h * 0.8 * open_
        top.append((x, y))
    if front:
        pts = [(cx - w - 1, G + 0.8)] + top + [(cx + w + 1, G + 0.8)]
        S.poly(pts, 'soil', 2, shade='cluster', dark=0.5, hi=0.25, lit=0, jag=0.15, line=False,
               tex=[dict(kind='mottle', scale=1.2, thr=0.7)])
        for k in range(1, 10):                                          # snow crust on the top edge
            if rng.random() < 0.6 and not (open_ and abs(k / 10 - 0.5) < 0.22 * open_):
                S.pix([top[k], (top[k][0] + 1, top[k][1])], 'snow', 2 + int(rng.random() < 0.4))
        for _ in range(3):                                              # stones in the earth
            x = cx + rng.uniform(-w * 0.7, w * 0.7); S.pix([(x, G - rng.uniform(0.3, max(0.4, h * 0.5)))], 'slate', 3)
    else:
        pts = [(cx - w + 2, G)] + [(x, y - 1.2) for x, y in top[2:-2]] + [(cx + w - 2, G)]
        S.poly(pts, 'soil', 1, shade='flat', jag=0.1, line=False)


def clods(S, cx, t, n=13, seed=0, speed=1.0):
    """earth thrown up out of the grave, falling back (t in frames since the burst)"""
    rng = np.random.default_rng(seed); G = GROUND
    for _ in range(n):
        vx = rng.uniform(-2.2, 2.2) * speed; vy = -rng.uniform(2.5, 4.5) * speed; x0 = cx + rng.uniform(-4, 4)
        x = x0 + vx * t; y = G - 3 + vy * t + 0.5 * 1.1 * t * t
        if y > G: continue
        big = rng.random() < 0.4
        if big: S.ellipse((x, y), 1.1, 1.0, 'soil', 4, shade='flat', jag=0.1, line=False)
        else: S.pix([(x, y)], 'soil', int(rng.integers(3, 5)))
        if rng.random() < 0.3: S.pix([(x + 1, y)], 'snow', 2)


SPAWN = [  # depth the body is sunk, lean, near hand / far hand (absolute, None = carried), sword, mound h, open, eyes flare, extra
    dict(depth=None, h=2.5, open=0.0),
    dict(depth=40, h=3.5, open=0.4, sword=-1.57, ha_n=(0, -11), burst=0),
    dict(depth=30, h=3.5, open=0.8, sword=-1.45, ha_n=(1, -15), burst=1, lean=0.1),
    dict(depth=21, h=3.5, open=1.0, sword=-1.9, ha_n=(-2, -14), ha_f=(9, -1), burst=2, lean=0.25, flare=2, jaw=1),
    dict(depth=13, h=3.2, open=1.0, sword=-2.1, ha_n=(-4, -13), ha_f=(11, -6), lean=0.28, flare=1),
    dict(depth=7, h=3.0, open=1.0, sword=-2.2, lean=0.22, an_n=(-3, -2.5), an_f=(2, 0)),
    dict(depth=3, h=2.4, open=1.0, sword=-2.3, lean=0.14, head=(0.6, 0.5), dirt=1),
    dict(depth=1, h=1.6, open=1.0, sword=-2.3, lean=0.06, head=(-0.6, 0), dirt=2),
    dict(depth=0, h=0.9, open=1.0, sword=-2.3, lean=0.0, head=(0, -0.3), fade=0.5, flare=1),
    dict(depth=0, h=0.0, open=1.0, sword=-2.3, lean=0.0)]


def spawn():
    """rising from the grave: the earth heaves and soul light leaks from its cracks; the sword breaks the surface
    first and dirt flies; the arm, then the helm come up, the eye ignites; he hauls himself out, steps up, shakes
    the dirt off and settles into his guard as the grave sinks away"""
    out = []; cx = BASE['pelvis'][0] + 1
    for i, Sp in enumerate(SPAWN):
        if i == len(SPAWN) - 1: out.append(idle()[0]); break          # ends on idle's first frame exactly
        Bk, Bd, Fr = frame(), frame(), frame()
        mound(Bk, cx, Sp['h'], seed=60, front=False, open_=Sp['open'])
        body = None
        if Sp['depth'] is not None:
            d = Sp['depth']; P = dict(root=(0, d), lean=Sp.get('lean', 0.0), head=Sp.get('head', (0, 0)), sword=Sp['sword'], jaw=Sp.get('jaw', 0))
            if 'an_n' in Sp: P['an_n'] = add(BASE['an_n'], Sp['an_n'])
            else: P['an_n'] = add(BASE['an_n'], (0, d))
            if 'an_f' in Sp: P['an_f'] = add(BASE['an_f'], Sp['an_f'])
            else: P['an_f'] = add(BASE['an_f'], (0, d))
            J0 = build(P)
            if 'ha_n' in Sp: P['ha_n'] = add((J0['sh_n'][0], GROUND), Sp['ha_n'])
            else: P['ha_n'] = add(BASE['ha_n'], (0, d))
            if 'ha_f' in Sp: P['ha_f'] = add((J0['sh_f'][0], GROUND), Sp['ha_f'])
            else: P['ha_f'] = add(BASE['ha_f'], (0, d))
            J = build(P)
            legionnaire(Bd, J, dict(P, eyes=1 if i >= 3 else 0)); eye_glow(Bd, J, Sp.get('flare', 0)) if i >= 3 else None
            body = clip_below(Bd.render(**STYLE), GROUND - 0.5)
            if Sp.get('dirt'):                                          # earth falling off him
                rng = np.random.default_rng(70 + i)
                for _ in range(8 - 3 * Sp['dirt']):
                    x = J['pelvis'][0] + rng.uniform(-6, 7); y = J['chest'][1] + rng.uniform(-6, 20) + Sp['dirt'] * 2
                    Fr.pix([(x, y)], 'soil', int(rng.integers(2, 5)))
        if i == 0:                                                      # soul light leaking through the cracks
            for (x0, x1) in ((-6, -2), (1, 5), (-1, 1)):
                Fr.stroke([(cx + x0, GROUND - 1.5), (cx + (x0 + x1) / 2, GROUND - 2.4), (cx + x1, GROUND - 1.8)], 0.6, 'glow_soul', 4, **FL)
            Fr.pix([(cx - 3, GROUND - 6), (cx + 2, GROUND - 8), (cx, GROUND - 11)], 'glow_soul', 3)
        if Sp.get('burst') is not None:
            clods(Fr, cx, Sp['burst'] + 0.6, seed=80)
            if Sp['burst'] == 0:                                        # the burst: a ring of soul light at the surface
                Fr.stroke([(cx - 7, GROUND - 2), (cx - 3, GROUND - 4), (cx + 3, GROUND - 4), (cx + 8, GROUND - 2)], 0.8, 'glow_soul', 4, **FL)
        Fm = frame(); mound(Fm, cx, Sp['h'], seed=60, front=True, open_=Sp['open'])
        mo = Fm.render(**STYLE)
        if Sp.get('fade'): mo = dither(mo, Sp['fade'])
        out.append(stack(Bk.render(**STYLE), body if body else (None, None), mo, Fr.render(**STYLE)))
    return out


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for name, fn in (('idle', idle), ('walk', walk)):
        fr = fn(); print(name, len(fr), fr[0][0].size)
