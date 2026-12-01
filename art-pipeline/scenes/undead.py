"""The undead legion, redrawn in the style of the Hollow Hood and the reference sprites Shingan sent.

What the references teach (measured at native size):
  - 40-70 px tall, 12-28 colours, no outer outline; 2-3 tones per material in solid clusters;
  - strong, readable silhouettes: dynamic stances, weapons held on a diagonal, big shapes over fussy detail;
  - one hot accent per unit (a glow, a trim, a flame) against dark bodies; small bright pixels for eyes and edges;
  - effects (flames, arcs, wisps, smears) are part of the character and carry most of the motion.

Every unit faces right (the undead do). They share the legion's look: soul-cyan eyes and soul cores, bone, black and
teal-grey cloth, plum, silver and rusted iron; each unit adds its own accent.

Parts here: a posable skeleton (joints in, bones out), skull templates, armour, weapons, flesh and spirit bodies.
Designs are in scenes/undead_designs.py."""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixel.drawn import Sprite, preview
from scenes.necro3 import PAL as NPAL, CL, CL2, BN, FL, T, folds, patches, stitches, chain, tatters, charms, flame, fire, ragged

PAL = dict(NPAL)
PAL.update(
    rust=('#1e0e08', '#3c1c10', '#64301a', '#8c4a26', '#b4703c'),
    flesh=('#121618', '#232b2c', '#384442', '#53615a', '#76857a', '#a2ae9e'),
    rot=('#1a0f16', '#30202a', '#4a3440', '#6a4c58', '#8e6e76'),
    sinew=('#200a0c', '#3e1216', '#621e22', '#8a3430', '#b25a4a'),
    glow_bile=('#1c3008', '#346010', '#5a9a18', '#8cd030', '#c8f070', '#f4ffc0'),
    glow_ghost=('#0c2a3a', '#1a4a5e', '#3a7a8c', '#6ab4bc', '#a8e6e4', '#e8fffc'),
    bone=('#2a2422', '#4e4642', '#7a7068', '#a69a8e', '#cfc5b8', '#f2ece2'),
    glow_ember=('#3a0a04', '#7a1a06', '#c43c0a', '#f07a1a', '#ffc04a', '#fff4c0'),
)
STYLE = dict(outline=None, inner=False, halo=0.0)
BNS = dict(shade='cluster', dark=0.58, hi=0.3, lit=0, jag=0.05, line=False)     # small bones and plates
MT = dict(shade='cluster', dark=0.6, hi=0.25, lit=0, jag=0.08, line=False)      # metal
LIGHT = (-0.35, -1.0)


def new(w, h):
    if CTX is not None: return CTX.sprite(w, h)
    return Sprite(w, h, PAL, light=LIGHT)


# ------------------------------------------------------------ animation hooks
# The animators (scenes/anim_units.py) run the design functions themselves, so a still and its animation come from
# one drawing. While CTX is None (every still sprite) these hooks do nothing and the stills draw exactly as before.
#   carry(S, name, **kw): what is drawn next rides on a moving part: 'hand_n', 'hand_f' (a held weapon or shield,
#       turned with the hand), 'head', 'chest', 'pelvis', 'body' (cloth from chest to hips), 'flag' (cloth that
#       streams from an anchor), 'pt' (follows one joint), ...; uncarry(S) goes back to the layer's own part.
#   opt(name, default): a value the animation can change (a bowstring's pull, an arrow on the string ...).
CTX = None


def carry(S, name, **kw):
    if CTX is not None: S.warp = CTX.warp(name, **kw)


def uncarry(S):
    if CTX is not None: S.warp = CTX.warp(None)


def opt(name, default):
    return default if CTX is None else CTX.opts.get(name, default)


def wlayer(still='back'):
    """where a two-handed weapon is drawn: 'front' or 'back' when a frame asks for it; when animated, otherwise 'mid'
    (in front of the body and legs, behind the head and both hands); in the still, where the design put it"""
    if CTX is None: return still
    if CTX.opts.get('wfront'): return 'front'
    if CTX.opts.get('wback'): return 'back'
    return CTX.opts.get('wlayer', 'mid')


def animating():
    return CTX is not None


def live_wisp(S, pts, w, **kw):
    """a ghost's tail, a wisp of a gown or a strand of hair, redrawn every frame when animated (it waves in slow
    S-curves, trails behind the part it hangs from, twists, and a tail's end breaks into puffs). Returns False in the
    still: then the design draws its own, exactly as before."""
    if CTX is not None and hasattr(CTX, 'live_wisp'): return CTX.live_wisp(S, pts, w, kw)
    return False


def live_fire(S, base, w, h, **kw):
    """soul fire that burns: when animated, a flame redrawn every frame (tongues rising from the base, cooling and
    breaking off, embers above; scenes/anim_fire.py), standing straight up from base on the part kw['on'] rides,
    however that part turns. Returns False in the still: then the design draws its own flame, exactly as before."""
    if CTX is not None and hasattr(CTX, 'live_fire'): return CTX.live_fire(S, base, w, h, kw)
    return False


def fpix(S, groups):
    """single-pixel features (eyes, a mouth): groups of (points, ramp, tone). In the still, plain pixels; animated on
    a floating part, they move as one group in whole pixels so they never drift apart"""
    if CTX is not None and hasattr(CTX, 'fpix'): CTX.fpix(S, groups); return
    for pts, r, tone in groups: S.pix(pts, r, tone)


def qc(S, name, pts):
    """a four-legged figure's chain of points (a leg, the neck, the body outline) or one point (the head): as drawn,
    or posed when animated (and what is drawn next is drawn plainly, at the posed points)"""
    return pts if CTX is None else CTX.chain(S, name, pts)


def qjaw(j):
    """how far a jaw hangs open: as drawn, or opened and shut by the animation"""
    return j if CTX is None else max(0.0, j + CTX.P.get('jaw', 0.0))


def move_hand(J, sd, ha):
    """put a hand somewhere else, keeping the arm's bone lengths and the side its elbow bends to"""
    sh, el, h0 = J['sh_' + sd], J['el_' + sd], J['ha_' + sd]
    L1 = math.hypot(el[0] - sh[0], el[1] - sh[1]); L2 = math.hypot(h0[0] - el[0], h0[1] - el[1])
    bend = 1 if (h0[0] - sh[0]) * (el[1] - sh[1]) - (h0[1] - sh[1]) * (el[0] - sh[0]) > 0 else -1
    d = max(abs(L1 - L2) + 0.05, min(L1 + L2 - 0.05, math.hypot(ha[0] - sh[0], ha[1] - sh[1])))
    ux, uy = ha[0] - sh[0], ha[1] - sh[1]; n = math.hypot(ux, uy) or 1; ux, uy = ux / n, uy / n
    a = math.acos(max(-1, min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)))) * bend
    J['el_' + sd] = (sh[0] + (ux * math.cos(a) - uy * math.sin(a)) * L1, sh[1] + (ux * math.sin(a) + uy * math.cos(a)) * L1)
    J['ha_' + sd] = ha


def shift(S, dx, dy):
    """move the whole drawing (a design drawn a little lower on a taller canvas)"""
    if CTX is not None: CTX.set_shift(S, dx, dy)
    else: S.warp = lambda x, y: (x + dx, y + dy)


# ------------------------------------------------------------ skulls (hand-pixelled, facing right in 3/4)
SKULL_R8 = ['..33443...',
            '.3444443..',
            '344444443.',
            '3444444443',
            '34444vv4v3',
            '2344vev4e3',
            '23444vv4v2',
            '.23344433.',
            '..23v3v3..',
            '...2v2v2..',
            '....222...']
SKULL_R6 = ['.33443.',
            '3444443',
            '344vv4v',
            '234ev4e',
            '.2344v2',
            '..2v2v.',
            '...22..']


def skull_r(S, c, size=8, tone=4, eye='glow_soul', jaw_open=0, r='bone'):
    """a skull facing right; c is its centre; eye: the ramp of the glowing eyes (None: dark sockets)"""
    Tm = SKULL_R8 if size >= 8 else SKULL_R6
    if jaw_open: Tm = Tm[:-2] + ['.' * len(Tm[0])] * jaw_open + Tm[-2:]
    sh = tone - 4
    key = {str(v): (r, max(0, min(5, v + sh))) for v in range(6)}; key['v'] = ('void', 0)
    key['e'] = (eye, 5) if eye else ('void', 0); key['f'] = (eye, 2) if eye else ('void', 0)
    S.tpl(Tm, (round(c[0] - len(Tm[0]) / 2), round(c[1] - len(Tm) / 2)), key)


def eye_trail(S, p, d=(-1, -0.35), L=5, r='glow_soul'):
    """a wisp of soul fire streaming back from a glowing eye"""
    x, y = p
    S.stroke([(x, y), (x + d[0] * L * 0.5, y + d[1] * L * 0.5 - 0.5), (x + d[0] * L, y + d[1] * L - 1.5)], [1.2, 0.9, 0.5], r, 3,
             shade='grad', gdir=(-d[0], -d[1]), grange=(2, 4), jag=0.1, line=False)


# ------------------------------------------------------------ the posable skeleton
BONE = dict(shade='cluster', dark=0.42, hi=0.22, lit=0, jag=0.05, line=False)


def bone(S, a, b, w=2.4, tone=3, knob=0.0):
    S.stroke([a, b], w, 'bone', tone, **BONE)
    if knob: S.ellipse(b, knob, knob, 'bone', tone, **BONE)


def ribcage(S, chest, pelvis, w=7.0, n=3, tone=3, soul=True, fill='void'):
    """a solid ribcage (an egg of bone leaning forward) cut by dark rib gaps; the soul core glows through a gap"""
    cx, cy = chest; px, py = pelvis; h = (py - cy) * 0.7
    S.poly([(cx - 2.5, cy + 0.5), (cx + w * 0.5, cy - 0.5), (cx + w * 0.95, cy + h * 0.3), (cx + w * 0.8, cy + h * 0.85),
            (cx + w * 0.2, cy + h), (cx - 2.2, cy + h * 0.75)], 'bone', tone, **BONE)
    for i in range(n):
        y = cy + h * (0.28 + i * 0.24)
        S.stroke([(cx - 1, y), (cx + w * 0.45, y + 0.6), (cx + w * 0.9, y - 0.2)], 0.9, 'void', 1, **FL)
    if soul:
        S.pix([(cx + w * 0.35, cy + h * 0.52 + 0.3), (cx + w * 0.35 + 1, cy + h * 0.52 + 0.4)], 'glow_soul', 5)
        S.pix([(cx + w * 0.35 - 1, cy + h * 0.52 + 0.2), (cx + w * 0.35 + 2, cy + h * 0.52 + 0.3)], 'glow_soul', 3)
    S.stroke([(cx - 2, cy + 1), (cx - 1.8, cy + h)], 1.1, 'bone', tone - 1, **FL)
    S.stroke([(cx - 1, py - 4), (px, py)], 1.8, 'bone', tone - 1, **BONE)                         # lumbar spine


def pelvis(S, c, w=6, tone=3):
    x, y = c
    S.poly([(x - w / 2, y - 1.5), (x + w / 2, y - 1.8), (x + w / 2 + 0.5, y + 1), (x + 0.5, y + 2.6), (x - w / 2 - 0.3, y + 1.4)], 'bone', tone, **BONE)
    S.pix([(x - 0.8, y + 0.4), (x + 1.2, y + 0.4)], 'void', 0)


def foot(S, ankle, L=3.5, tone=3, r='bone'):
    x, y = ankle
    S.poly([(x - 1.5, y - 1), (x + 1, y - 1), (x + L, y + 0.6), (x + L, y + 1.6), (x - 1.6, y + 1.6)], r, tone, **BONE)


def hand_bone(S, p, tone=3, fist=True):
    S.ellipse(p, 1.7, 1.6, 'bone', tone, **BONE)


def skeleton(S, J, layers=None, tone=3, ribs=True, soul=True, skull=8, eye='glow_soul', trail=False, jaw=0):
    """draw a skeleton from joints (dict of points): head, neck, chest, pelvis, sh_f/el_f/ha_f (far arm),
    sh_n/el_n/ha_n (near arm), hip_f/kn_f/an_f and hip_n/kn_n/an_n (legs). layers: callables run between layers:
    'back', 'far_arm', 'far_leg', 'torso', 'near_leg', 'head', 'near_arm', 'front'.
    When animated (CTX set) the bones are drawn from the animated joints and the layers' gear rides on its part."""
    L = layers or {}
    if CTX is None:
        A = J; run = lambda k: L.get(k, lambda S: None)(S); seg = lambda k: None
    else:
        A = CTX.joints(J); eye = CTX.opts.get('eye', eye); jaw = CTX.opts.get('jaw', jaw)
        def run(k):
            CTX.layer = k; S.warp = CTX.warp(None); L.get(k, lambda S: None)(S); CTX.layer = None
        def seg(k): S.warp = CTX.warp('seg', seg=k)
    run('back')
    seg('ua_f'); bone(S, A['sh_f'], A['el_f'], 2.2, tone - 1)
    seg('fa_f'); bone(S, A['el_f'], A['ha_f'], 2.0, tone - 1); hand_bone(S, A['ha_f'], tone - 1)
    run('far_arm')
    seg('th_f'); bone(S, A['hip_f'], A['kn_f'], 2.6, tone - 1)
    seg('sn_f'); bone(S, A['kn_f'], A['an_f'], 2.2, tone - 1); foot(S, A['an_f'], tone=tone - 1)
    S.ellipse(A['kn_f'], 1.5, 1.5, 'bone', tone - 1, **BONE)
    run('far_leg')
    if CTX is None:
        pelvis(S, J['pelvis'], tone=tone)
        if ribs: ribcage(S, J['chest'], J['pelvis'], soul=soul, tone=tone)
    else:                                                   # the pelvis and ribcage ride their parts (they turn with the lean)
        S.warp = CTX.warp('pelvis'); pelvis(S, J['pelvis'], tone=tone)
        if ribs: S.warp = CTX.warp('ribs'); ribcage(S, J['chest'], J['pelvis'], soul=soul and CTX.opts.get('soul', True), tone=tone)
    run('torso')
    seg('th_n'); bone(S, A['hip_n'], A['kn_n'], 2.8, tone)
    seg('sn_n'); bone(S, A['kn_n'], A['an_n'], 2.4, tone); foot(S, A['an_n'], tone=tone)
    S.ellipse(A['kn_n'], 1.6, 1.6, 'bone', tone, **BONE)
    run('near_leg')
    seg('neck'); bone(S, A['neck'], A['chest'], 1.8, tone - 1)
    if CTX is not None: S.warp = CTX.warp('skull')
    skull_r(S, A['head'], skull, tone=tone + 1, eye=eye, jaw_open=jaw)
    if trail and eye: eye_trail(S, (A['head'][0] + 1, A['head'][1] - 0.5))
    run('head')
    seg('ua_n'); bone(S, A['sh_n'], A['el_n'], 2.4, tone)
    seg('fa_n'); bone(S, A['el_n'], A['ha_n'], 2.2, tone); hand_bone(S, A['ha_n'], tone)
    seg('ua_n'); S.ellipse(A['sh_n'], 1.8, 1.6, 'bone', tone, **BONE)
    run('near_arm')
    run('front')
    if CTX is not None: S.warp = CTX.warp(None)


def joints(base, **moves):
    J = dict(base)
    for k, v in moves.items(): J[k] = v
    return J


def stance(x=20, foot_y=44, h=1.0, lean=0.0, wide=1.0):
    """a default right-facing skeleton stance about 44 px tall, as joints"""
    def p(dx, dy): return (x + dx * wide + lean * (foot_y - (foot_y + dy * h)) * 0.0, foot_y + dy * h)
    s = h
    J = dict(head=(x + 2.5 + lean * 6, foot_y - 36 * s), neck=(x + 1 + lean * 5, foot_y - 31.5 * s), chest=(x + lean * 4.5, foot_y - 30 * s),
             pelvis=(x - 0.5 + lean * 2, foot_y - 19 * s),
             sh_n=(x - 1 + lean * 4.5, foot_y - 30 * s), el_n=(x - 3 + lean * 3, foot_y - 24 * s), ha_n=(x + 1 + lean * 2, foot_y - 19.5 * s),
             sh_f=(x + 4 + lean * 4.5, foot_y - 30.5 * s), el_f=(x + 7 + lean * 3, foot_y - 25 * s), ha_f=(x + 10 + lean * 2, foot_y - 21 * s),
             hip_n=(x - 2 + lean * 2, foot_y - 18 * s), kn_n=(x - 2.5 * wide, foot_y - 9.5 * s), an_n=(x - 6 * wide, foot_y - 1.5),
             hip_f=(x + 1.5 + lean * 2, foot_y - 18 * s), kn_f=(x + 6 * wide, foot_y - 10.5 * s), an_f=(x + 5 * wide, foot_y - 1.5))
    return J


# ------------------------------------------------------------ weapons
def _dir(a, L): return math.cos(a) * L, math.sin(a) * L


def sword(S, hand, ang, L=14, w=2.2, r='silver', tone=3, rust=0.0, guard=True, seed=0):
    """a straight blade from the hand along angle ang (radians, screen: 0 = right, -pi/2 = up)"""
    hx, hy = hand; dx, dy = _dir(ang, 1); nx, ny = -dy, dx
    tip = (hx + dx * (L + 3), hy + dy * (L + 3))
    base = (hx + dx * 2.5, hy + dy * 2.5)
    o = dict(MT); o['tex'] = [dict(kind='alt', ramp='rust', scale=1.2, thr=1.2 - rust)] if rust else []
    S.poly([(base[0] + nx * w / 2, base[1] + ny * w / 2), (tip[0] - dx * 2 + nx * w / 2.4, tip[1] - dy * 2 + ny * w / 2.4), tip,
            (tip[0] - dx * 2 - nx * w / 2.4, tip[1] - dy * 2 - ny * w / 2.4), (base[0] - nx * w / 2, base[1] - ny * w / 2)], r, tone, seed=seed, **o)
    S.stroke([(base[0] + dx * 1 - nx * 0.3, base[1] + dy * 1 - ny * 0.3), (tip[0] - dx * 2.5, tip[1] - dy * 2.5)], 0.7, r, min(5, tone + 2), **FL)
    if guard:
        g = (hx + dx * 2, hy + dy * 2)
        S.stroke([(g[0] + nx * 2.6, g[1] + ny * 2.6), (g[0] - nx * 2.6, g[1] - ny * 2.6)], 1.3, 'gold' if r == 'silver' and tone >= 3 else 'metal', 2, **FL)
    S.stroke([(hx - dx * 2, hy - dy * 2), (hx + dx * 1.5, hy + dy * 1.5)], 1.3, 'leather', 2, **FL)
    S.pix([(hx - dx * 2.6, hy - dy * 2.6)], 'metal', 3)


def shaft(S, a, b, w=1.4, r='wood', tone=3):
    S.stroke([a, b], w, r, tone, **dict(CL, jag=0.05))


def spearhead(S, tip, ang, L=6, w=2.6, r='silver', tone=3):
    dx, dy = _dir(ang, 1); nx, ny = -dy, dx; x, y = tip
    b = (x - dx * L, y - dy * L)
    S.poly([(x, y), (b[0] + dx * 2 + nx * w / 2, b[1] + dy * 2 + ny * w / 2), b, (b[0] + dx * 2 - nx * w / 2, b[1] + dy * 2 - ny * w / 2)], r, tone, **MT)
    S.pix([(x - dx * 2, y - dy * 2)], r, min(5, tone + 2))


def shield_round(S, c, r=6, ramp='wood', tone=2, rim='metal', boss='metal', emblem=None, seed=0):
    S.ellipse(c, r, r * 1.05, rim, 2, **MT)
    S.ellipse(c, r - 1.2, r * 1.05 - 1.2, ramp, tone, **dict(CL, jag=0.1), seed=seed,
              tex=[dict(kind='folds', sx=1, sy=3, thr=0.9, seed=seed + 1)] if ramp == 'wood' else [])
    S.ellipse(c, 1.6, 1.6, boss, 3, **MT); S.pix([(c[0] - 0.5, c[1] - 0.6)], boss, 4)
    if emblem: emblem(S, c)


def shield_tower(S, x0, y0, x1, y1, ramp='iron', tone=2, trim='silver', seed=0):
    w = x1 - x0
    S.poly([(x0, y0 + 1), (x0 + w / 2, y0 - 0.5), (x1, y0 + 1), (x1, y1 - 3), (x0 + w / 2, y1), (x0, y1 - 3)], trim, 2, **MT)
    S.poly([(x0 + 1, y0 + 1.6), (x0 + w / 2, y0 + 0.6), (x1 - 1, y0 + 1.6), (x1 - 1, y1 - 3.4), (x0 + w / 2, y1 - 1.3), (x0 + 1, y1 - 3.4)],
           ramp, tone, **dict(MT, hi=0.15), tex=[dict(kind='folds', sx=1, sy=4, thr=1.0, seed=seed)])


def bow(S, grip, top, bot, string_pull=None, r='wood', tone=3):
    gx, gy = grip
    S.stroke([top, (gx + 1.5, (top[1] + gy) / 2), (gx + 2, gy), (gx + 1.5, (bot[1] + gy) / 2), bot], [0.8, 1.4, 1.8, 1.4, 0.8], r, tone, **dict(CL, jag=0.05))
    s = string_pull or (gx - 2, gy)
    S.stroke([top, s, bot], 0.6, 'bone', 4, **FL)


# ------------------------------------------------------------ armour and cloth
def kettle_helm(S, head, r='metal', tone=3, rust=0.0, w=1.0):
    x, y = head
    S.poly([(x - 4.5 * w, y - 1.5), (x - 3.5 * w, y - 4.5), (x, y - 5.8), (x + 3.5 * w, y - 4.6), (x + 4.5 * w, y - 1.5)], r, tone, **MT,
           tex=[dict(kind='alt', ramp='rust', scale=1.0, thr=1.2 - rust)] if rust else [])
    S.stroke([(x - 6 * w, y - 1.2), (x + 6 * w, y - 1.2)], 1.3, r, tone - 1, **FL)
    S.pix([(x - 1.5, y - 4.4)], r, min(5, tone + 1))


def tatter_cloth(S, pts, r='cloth', tone=2, seed=0, fold=True):
    o = dict(CL);
    if fold: o['tex'] = [dict(kind='folds', sx=1, sy=4, thr=0.85, seed=seed)]
    return S.poly(pts, r, tone, seed=seed, **o)


def plate(S, pts, r='metal', tone=3, rivets=(), rust=0.0, seed=0):
    o = dict(MT)
    if rust: o['tex'] = [dict(kind='alt', ramp='rust', scale=1.0, thr=1.2 - rust, seed=seed)]
    s = S.poly(pts, r, tone, seed=seed, **o)
    if rivets: S.pix(list(rivets), r, min(5, tone + 2))
    return s


# ------------------------------------------------------------ effects
def soul_fire(S, base, h=6, w=2.5, seed=0, ramp='glow_soul'):
    x, y = base; tip = 0.3
    if CTX is not None and not CTX.opts.get('fire', True): return       # animated: put out (on death)
    if CTX is not None and CTX.tick is not None:          # animated: the flame flickers
        k = CTX.tick; h = h * (0.86 + 0.1 * math.sin(k * 1.9 + seed) + 0.08 * math.sin(k * 3.3 + seed * 2)); seed = seed + 17 * k
        tip = 0.3 + 0.7 * math.sin(k * 2.3 + seed * 0.5) + CTX.opts.get('fire_lean', 0.0)
    S.poly([(x - w, y), (x - w * 0.6, y - h * 0.5), (x + tip, y - h), (x + w * 0.7, y - h * 0.45), (x + w, y)], ramp, 3, shade='grad', gdir=(0, -1),
           grange=(2, 5), jag=0.2, seed=seed, line=False)


def motes(S, region, n, seed, ramp='glow_soul', tones=(2, 3, 4)):
    if CTX is not None: CTX.motes.append((region, n, seed, ramp, tones)); return      # the animator draws them drifting
    S.scatter(region, n, ramp, tones, seed=seed)


# ------------------------------------------------------------ flesh: ghouls, corpses and the hulk
FLS = dict(shade='cluster', dark=0.5, hi=0.2, lit=0, jag=0.08, line=False)        # dead skin in big clusters
SKIN = [dict(kind='mottle', scale=1.0, thr=0.95), dict(kind='alt', ramp='rot', scale=1.6, thr=0.8)]


HULK_SKIN = [dict(kind='mottle', scale=1.6, thr=1.0)]
HFL = dict(shade='cluster', dark=0.55, hi=0.28, lit=0, jag=0.06, line=False)       # the hulk's big forms: more shadow


def _skin(tex): return {'tex': SKIN if tex is True else tex} if tex else {}


def flesh(S, pts, w, tone=3, r='flesh', tex=True, seed=0, **kw):
    """a fleshy limb or body part along a polyline, w a width or a list of widths"""
    o = dict(FLS); o.update(kw)
    return S.stroke(pts, w, r, tone, seed=seed, **o, **_skin(tex))


def fpoly(S, pts, tone=3, r='flesh', tex=True, seed=0, **kw):
    o = dict(FLS); o.update(kw)
    return S.poly(pts, r, tone, seed=seed, **o, **_skin(tex))


def wound(S, c, rx, ry, bone_pix=(), seed=0):
    """an open wound: raw sinew round a dark centre, with bone (ribs) showing through"""
    S.ellipse(c, rx, ry, 'sinew', 3, **dict(FLS, dark=0.45), seed=seed)
    S.ellipse((c[0] + 0.3, c[1] + 0.3), max(rx - 1.1, 0.6), max(ry - 1, 0.5), 'sinew', 1, **FL)
    if bone_pix: S.pix(list(bone_pix), 'bone', 4)


def claws(S, hand, ang, n=3, L=2.5, spread=0.32, tone=3):
    """pale claws fanning out from a hand along angle ang"""
    for i in range(n):
        a = ang + (i - (n - 1) / 2) * spread; dx, dy = _dir(a, L)
        S.stroke([hand, (hand[0] + dx, hand[1] + dy)], 0.7, 'bone', tone, **FL)


def ghoul_head(S, c, jaw=2.0, eye='glow_soul', tone=3, r='flesh', ear=True, seed=0, teeth=True):
    """a ghoul's head in profile facing right: a long low skull, a snout and an open jaw full of teeth"""
    x, y = c
    if ear: fpoly(S, [(x - 2.5, y - 1.5), (x - 6, y - 4.5), (x - 1.5, y - 2.8)], tone - 1, r, tex=False)
    fpoly(S, [(x - 3.5, y - 0.5), (x - 2, y - 3), (x + 1.5, y - 3.2), (x + 5.5, y - 1.2), (x + 6.5, y + 0.6), (x + 1, y + 1.2), (x - 3, y + 1.8)],
          tone, r, seed=seed)
    fpoly(S, [(x - 2, y + 1.6), (x + 5, y + 1 + jaw), (x + 4.6, y + 2.2 + jaw), (x - 1.5, y + 3 + jaw * 0.6)], tone - 1, r, tex=False)
    if jaw > 0.6: S.poly([(x - 0.5, y + 1.4), (x + 6, y + 0.8), (x + 5, y + 1.2 + jaw), (x, y + 1.9 + jaw * 0.4)], 'sinew', 1, **FL)
    if teeth:
        S.pix([(x + 1 + i * 1.5, y + 1.3) for i in range(4)], 'bone', 4)
        S.pix([(x + 0.5 + i * 1.5, y + 1.4 + jaw * (0.4 + i * 0.15)) for i in range(3)], 'bone', 3)
    if eye:
        S.pix([(x + 1.5, y - 1.4)], eye, 5); S.pix([(x + 0.5, y - 1.3)], eye, 3)
    S.pix([(x + 6, y - 0.2)], 'void', 1)


def spine_knobs(S, pts, tone=4, every=2):
    """vertebrae showing through the skin along the back"""
    from scenes.necro3 import _along
    S.pix(_along(pts)[::every], 'bone', tone)


def head_at(A, J):
    """where a flesh head is drawn, and its feature lock: in the still, the design's own point; animated, the context
    can move it in whole pixels so the head keeps the still's exact pixels as it bobs"""
    if CTX is None or not hasattr(CTX, 'head_at'): return dict(c=A['head'])
    return CTX.head_at(A, J)


def zombie_head(S, c, jaw=1.5, eye='glow_soul', tone=3, skin='flesh', hair='cloth', seed=0, one_eye=False, lock=None):
    """a dead man's head facing right in 3/4: sunken cheek, a slack open jaw, a glowing eye in a dark socket.
    lock (animated): places the single-pixel features (teeth, eye) as one group, the still's own pixels moved in whole pixels"""
    x, y = c; feats = []
    px = (lambda pts, r, t: feats.extend((p, r, t) for p in pts)) if lock else S.pix
    fpoly(S, [(x - 3.5, y - 1), (x - 2.5, y - 4), (x + 1, y - 4.8), (x + 3.5, y - 3.2), (x + 4.2, y - 0.5), (x + 4.6, y + 0.8),
              (x + 3.6, y + 1.6), (x + 3.8, y + 2.5 + jaw), (x + 1, y + 3.5 + jaw), (x - 1.5, y + 2.5 + jaw * 0.5), (x - 3.3, y + 1.5)],
          tone, skin, seed=seed)
    S.stroke([(x - 1.5, y + 2.3), (x - 2.8, y + 0.8)], 0.8, skin, tone - 1, **FL)
    if jaw > 0.6:
        S.poly([(x + 0.5, y + 2), (x + 3.8, y + 1.6), (x + 3.4, y + 1.8 + jaw), (x + 0.8, y + 2.4 + jaw * 0.6)], 'sinew', 1, **FL)
        if lock: feats.extend([((x + 1.5, y + 1.9), 'bone', 4), ((x + 3, y + 1.8), 'bone', 4, (len(feats), 2, 0))])   # one pixel apart, always
        else: S.pix([(x + 1.5, y + 1.9), (x + 3, y + 1.8)], 'bone', 4)
    S.ellipse((x + 2, y - 1), 1.3, 1.1, 'void', 0, **FL)
    if eye: px([(x + 2.2, y - 1)], eye, 5); px([(x + 1.3, y - 1)], eye, 2)
    if not one_eye: px([(x + 4, y - 1.2)], 'void', 1)
    if lock and feats: lock(S, feats, c)
    if hair:
        for i, (a, b) in enumerate((((x - 3, y - 2), (x - 4.5, y + 1.5)), ((x - 1.5, y - 4.3), (x - 3.5, y - 1)), ((x + 0.5, y - 4.6), (x - 1, y - 2.2)))):
            S.stroke([a, b], 0.9, hair, 3 + (i % 2), **FL)


def corpse(S, J, layers=None, tone=3, skin='flesh', jaw=1.5, eye='glow_soul', hair='cloth', torso_w=7.0, one_eye=False):
    """a walking corpse from the same joints as the skeleton: flesh limbs, a body, a dead man's head.
    layers as in skeleton(); the clothes go in 'torso', 'near_leg' etc."""
    L = layers or {}
    if CTX is None:
        A = J; run = lambda k: L.get(k, lambda S: None)(S); seg = lambda k: None
    else:                                   # animated: limbs from the posed joints, clothes and gear ride their parts
        A = CTX.joints(J); eye = CTX.opts.get('eye', eye); jaw = max(0.0, jaw + 0.5 * CTX.opts.get('jaw', 0))      # opens wider from the drawn jaw, never shut
        def run(k):
            CTX.layer = k; S.warp = CTX.warp(None); L.get(k, lambda S: None)(S); CTX.layer = None
        def seg(k): S.warp = CTX.warp('seg', seg=k)
    run('back')
    seg('arm_f'); flesh(S, [A['sh_f'], A['el_f'], A['ha_f']], [2.6, 2.2, 2], tone - 1, skin, seed=31); S.ellipse(A['ha_f'], 1.5, 1.4, skin, tone - 1, **FLS)
    run('far_arm')
    seg('leg_f'); flesh(S, [A['hip_f'], A['kn_f'], A['an_f']], [3.3, 2.7, 2.1], tone - 1, skin, seed=32); foot(S, A['an_f'], tone=tone - 1, r=skin)
    run('far_leg')
    if CTX is not None: S.warp = CTX.warp('ribs')
    cx, cy = J['chest']; px, py = J['pelvis']; h = py - cy; w = torso_w
    fpoly(S, [(cx - 3, cy - 0.5), (cx + w * 0.55, cy - 1.2), (cx + w * 0.85, cy + h * 0.35), (px + w * 0.5, py + 0.5), (px - 3.2, py + 1),
              (cx - 3.2, cy + h * 0.45)], tone, skin, seed=33)
    run('torso')
    seg('leg_n'); flesh(S, [A['hip_n'], A['kn_n'], A['an_n']], [3.5, 2.8, 2.2], tone, skin, seed=34); foot(S, A['an_n'], tone=tone, r=skin)
    run('near_leg')
    seg('neck'); flesh(S, [A['chest'], A['neck']], 2.4, tone - 1, skin, tex=False)
    if CTX is not None: S.warp = CTX.warp('skull')
    zombie_head(S, **head_at(A, J), jaw=jaw, eye=eye, tone=tone, skin=skin, hair=hair, seed=35, one_eye=one_eye)
    run('head')
    seg('arm_n'); flesh(S, [A['sh_n'], A['el_n'], A['ha_n']], [2.8, 2.3, 2.1], tone, skin, seed=36); S.ellipse(A['ha_n'], 1.6, 1.5, skin, tone, **FLS)
    run('near_arm')
    run('front')
    if CTX is not None: S.warp = CTX.warp(None)


QUAD_LAYER = dict(back='body', far='body', body='body', near_hind='rear', head='head', front='body')


def quad(S, P, layers=None, tone=3, skin='flesh', jaw=2.0, eye='glow_soul', ear=True):
    """a ghoul on all fours from a dict of points: hf/hn (far/near hind leg: hip, knee, ankle, toe), ff/fn (far/near
    fore arm: shoulder, elbow, hand), body (outline), neck (polyline), head (centre). layers: 'back', 'far',
    'body', 'near_hind', 'head', 'front'"""
    L = layers or {}
    if CTX is None:
        Q = lambda k: P[k]; w = lambda k: None; run = lambda k: L.get(k, lambda S: None)(S)
    else:                                   # animated: legs and neck from the posed chains, the rest rides its part
        jaw = qjaw(jaw); eye = CTX.opts.get('eye', eye)
        for k in ('body', 'head'): CTX.chain(S, k, P[k])
        Q = lambda k: CTX.chain(S, k, P[k])
        def w(k): S.warp = CTX.warp(k)
        def run(k):
            CTX.layer = k; S.warp = CTX.warp(QUAD_LAYER.get(k, 'body')); L.get(k, lambda S: None)(S); CTX.layer = None
    run('back')
    flesh(S, Q('hf'), [4, 2.8, 2, 1.4], tone - 1, skin, seed=61)
    flesh(S, Q('ff'), [3, 2.2, 1.8], tone - 1, skin, seed=62); w('ff'); claws(S, P['ff'][-1], 0.25, L=2.4, tone=2)
    run('far')
    w('body'); fpoly(S, P['body'], tone, skin, seed=63)
    run('body')
    flesh(S, Q('hn'), [4.2, 3, 2.1, 1.5], tone, skin, seed=64)
    run('near_hind')
    flesh(S, Q('neck'), [3.4, 2.8, 2.6], tone, skin, seed=65)
    w('head'); ghoul_head(S, P['head'], jaw=jaw, eye=eye, tone=tone, r=skin, ear=ear, seed=66)
    run('head')
    flesh(S, Q('fn'), [3.4, 2.6, 2], tone, skin, seed=67); w('fn'); claws(S, P['fn'][-1], 0.25, L=2.6)
    S.ellipse(Q('fn')[1], 1.3, 1.3, skin, tone + 1, **FL)
    run('front')
    w(None)


BILE = dict(shade='grad', gdir=(0.5, 1), grange=(2, 4), jag=0.06, line=False)


def bile_sac(S, c, rx, ry, seed=0, veins=3):
    """a swollen, glowing sac of bile with dark veins and a wet highlight"""
    x, y = c
    S.ellipse(c, rx + 0.8, ry + 0.8, 'flesh', 2, **FLS)
    S.ellipse(c, rx, ry, 'glow_bile', 3, **BILE, seed=seed)
    rng = np.random.default_rng(seed)
    for i in range(veins):
        a = rng.uniform(0, 2 * np.pi); b = a + rng.uniform(0.6, 1.2)
        S.stroke([(x + np.cos(a) * rx * 0.9, y + np.sin(a) * ry * 0.9), (x + np.cos(a) * rx * 0.3, y + np.sin(a) * ry * 0.3),
                  (x + np.cos(b) * rx * 0.5, y + np.sin(b) * ry * 0.5)], 0.6, 'glow_bile', 1, **FL)
    S.pix([(x - rx * 0.45, y - ry * 0.5), (x - rx * 0.45 + 1, y - ry * 0.5)], 'glow_bile', 5)


def torn_sac(S, c, rx, ry, seed=0):
    """a burst sac: the empty skin hanging open in rags, a last wet glow inside"""
    x, y = c; y0 = y - ry * 0.35
    S.poly([(x - rx, y0 - ry * 0.3), (x + rx, y0 - ry * 0.4)] + ragged((x + rx * 0.8, y0 + ry * 0.5), (x - rx * 0.8, y0 + ry * 0.6), 4, ry * 0.5, seed),
           'flesh', 2, **FLS)
    S.ellipse((x + 0.3, y0 - ry * 0.1), rx * 0.45, max(0.6, ry * 0.2), 'sinew', 1, **FL)
    S.pix([(x - rx * 0.3, y0 + ry * 0.2), (x + rx * 0.4, y0 + ry * 0.3)], 'glow_bile', 3)
    S.pix([(x - rx * 0.1, y0 + ry * 0.9)], 'glow_bile', 2)


def polytrim(pts, w, L):
    """the first part (a fraction L of its length) of a polyline and its widths"""
    if L >= 1: return pts, w
    seg = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]; tot = sum(seg) * max(0.0, L); out = [pts[0]]; ow = [w[0]]
    for (a, b), d, wb in zip(zip(pts, pts[1:]), seg, w[1:]):
        if tot >= d: out.append(b); ow.append(wb); tot -= d; continue
        k = tot / d if d else 0; out.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)); ow.append(wb); break
    return out, ow


def pustules(S, pts, big=()):
    for p in pts: S.pix([p], 'glow_bile', 4); S.pix([(p[0] + 0.5, p[1] + 1)], 'glow_bile', 2)
    for p in big: S.ellipse(p, 1.3, 1.2, 'glow_bile', 3, **BILE); S.pix([(p[0] - 0.4, p[1] - 0.5)], 'glow_bile', 5)


def drips(S, pts, L=3):
    for i, (x, y) in enumerate(pts):
        S.stroke([(x, y), (x + 0.2, y + L - (i % 2))], [1.0, 0.7], 'glow_bile', 3, **FL); S.pix([(x + 0.2, y + L + 1 - (i % 2))], 'glow_bile', 4)


def hulk(S, J, layers=None, tone=3, skin='flesh', arm_skin=None, jaw=1.6, eye='glow_soul', hair=None, body=None, body_tone=None):
    """the corpse hulk: a huge stitched body on short thick legs, the head sunk between the shoulders.
    J: sh_f/el_f/ha_f, sh_n/el_n/ha_n, hip_f/kn_f/an_f, hip_n/kn_n/an_n, head; body: the torso outline.
    The limbs are told apart from the body by tone (far limbs darker, the near arm lighter) and by the shadow each
    front part casts on what is behind it"""
    L = layers or {}
    asn = arm_skin or skin
    H = dict(HFL); HC = dict(HFL, cast=2)
    if CTX is None:
        A = J; run = lambda k: L.get(k, lambda S: None)(S); seg = lambda k: None
    else:                                   # animated: the rig wants a pelvis, chest and neck; the hulk's sit between its joints
        J2 = dict(J)
        hp = ((J['hip_f'][0] + J['hip_n'][0]) / 2, (J['hip_f'][1] + J['hip_n'][1]) / 2 - 3)
        ch = ((J['sh_f'][0] + J['sh_n'][0]) / 2, (J['sh_f'][1] + J['sh_n'][1]) / 2)
        J2.setdefault('pelvis', hp); J2.setdefault('chest', ch); J2.setdefault('neck', ((ch[0] + J['head'][0]) / 2, (ch[1] + J['head'][1]) / 2))
        A = CTX.joints(J2); eye = CTX.opts.get('eye', eye); jaw = max(0.0, jaw + 0.5 * CTX.opts.get('jaw', 0))      # opens wider from the drawn jaw, never shut
        def run(k):
            CTX.layer = k; S.warp = CTX.warp(None); L.get(k, lambda S: None)(S); CTX.layer = None
        def seg(k): S.warp = CTX.warp('seg', seg=k)
    run('back')
    seg('arm_f'); flesh(S, [A['sh_f'], A['el_f'], A['ha_f']], [8, 6.5, 5.5], tone - 1, skin, seed=81, tex=HULK_SKIN, **H)
    S.ellipse(A['ha_f'], 3.4, 3.2, skin, tone - 1, **H)
    run('far_arm')
    seg('leg_f'); flesh(S, [A['hip_f'], A['kn_f'], A['an_f']], [9, 7.5, 6.5], tone - 1, skin, seed=82, tex=HULK_SKIN, **H)
    if CTX is not None: S.warp = CTX.warp('foot_f')
    S.poly([(J['an_f'][0] - 3.5, J['an_f'][1] - 1.5), (J['an_f'][0] + 4.5, J['an_f'][1] - 1.5), (J['an_f'][0] + 6, J['an_f'][1] + 2.4),
            (J['an_f'][0] - 3.5, J['an_f'][1] + 2.4)], skin, tone - 2, **H)
    run('far_leg')
    if CTX is not None: S.warp = CTX.warp('ribs')
    fpoly(S, body, tone if body_tone is None else body_tone, skin, seed=83, tex=HULK_SKIN, **HC)
    run('torso')
    seg('leg_n'); flesh(S, [A['hip_n'], A['kn_n'], A['an_n']], [9.5, 8, 7], tone, skin, seed=84, tex=HULK_SKIN, **HC)
    if CTX is not None: S.warp = CTX.warp('foot_n')
    S.poly([(J['an_n'][0] - 4, J['an_n'][1] - 1.5), (J['an_n'][0] + 4.5, J['an_n'][1] - 1.5), (J['an_n'][0] + 6.5, J['an_n'][1] + 2.4),
            (J['an_n'][0] - 4, J['an_n'][1] + 2.4)], skin, tone - 1, **H)
    run('near_leg')
    if CTX is not None: S.warp = CTX.warp('skull')
    zombie_head(S, **head_at(A, J), jaw=jaw, eye=eye, tone=tone, skin=skin, hair=hair, seed=85)
    run('head')
    seg('arm_n'); flesh(S, [A['sh_n'], A['el_n'], A['ha_n']], [9, 7, 6], tone + 1, asn, seed=86, tex=HULK_SKIN, **HC)
    S.ellipse(A['ha_n'], 3.6, 3.4, asn, tone + 1, **HC)
    run('near_arm')
    run('front')
    if CTX is not None: S.warp = CTX.warp(None)


def staples(S, pts, every=3):
    from scenes.necro3 import _along
    p = _along(pts)
    for i in range(0, len(p), every):
        S.pix([p[i]], 'metal', 4); S.pix([(p[i][0], p[i][1] + 1)], 'metal', 2)


# ------------------------------------------------------------ spirits and casters
GH = dict(shade='cluster', dark=0.5, hi=0.25, lit=0, jag=0.1, line=False)
GLOW = lambda gd=(0, 1), gr=(1, 4): dict(shade='grad', gdir=gd, grange=gr, jag=0.12, line=False)


def wisp_tail(S, pts, w, ramp='glow_ghost', tones=(1, 3), seed=0, specks=4):
    """a ghostly body trailing off into a wisp: a tapering stroke shaded dim toward its tip, a few loose specks past it"""
    d = (pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1])
    S.stroke(pts, w, ramp, tones[1], shade='grad', gdir=d, grange=tones, jag=0.15, seed=seed, line=False)
    x, y = pts[-1]; px, py = pts[-2]; dx, dy = x - px, y - py; n = math.hypot(dx, dy) or 1
    rng = np.random.default_rng(seed)
    S.pix([(x + dx / n * (1.5 + i * 1.3) + rng.normal(0, 0.6), y + dy / n * (1.5 + i * 1.3) + rng.normal(0, 0.6)) for i in range(specks)],
          ramp, tones[0])


def hood(S, c, r='cloth', tone=3, w=1.0, eyes='glow_soul', seed=0, peak=(-1.5, -6), face='void', open_w=2.6):
    """a deep hood seen from the side, facing right: a dark opening with two glowing eyes"""
    x, y = c
    if eyes and CTX is not None: eyes = CTX.opts.get('eye', eyes)
    S.poly([(x - 4.5 * w, y + 3.5), (x - 4.8 * w, y - 1.5), (x + peak[0] - 1.5, y + peak[1] + 1.5), (x + peak[0], y + peak[1]),
            (x + 3.5 * w, y - 3.5), (x + 5 * w, y + 0.5), (x + 4.8 * w, y + 4.5), (x, y + 5)], r, tone, seed=seed, **CL)
    S.ellipse((x + 2.2, y + 0.8), open_w, 3.0, face, 0, **FL)
    if eyes: fpix(S, [([(x + 2.4, y + 0.3), (x + 4, y + 0.1)], eyes, 5), ([(x + 1.6, y + 0.4)], eyes, 2)])


def sleeve(S, a, b, w0=3.2, w1=4.4, r='cloth', tone=3):
    """a wide robe sleeve from shoulder a to cuff b, flaring at the cuff"""
    S.stroke([a, b], [w0, w1], r, tone, **CL)


def robe(S, top_l, top_r, hem_l, hem_r, r='cloth', tone=2, seed=0, ragged_hem=True, folds=4.0):
    pts = [top_l, top_r, hem_r] + (ragged(hem_r, hem_l, 3, 2, seed) if ragged_hem else []) + [hem_l]
    return S.poly(pts, r, tone, seed=seed, **CL, tex=[dict(kind='folds', sx=1, sy=folds, thr=0.7, seed=seed)])


def lantern(S, c, ramp='metal', glow='glow_soul', seed=0):
    x, y = c; lit = opt('lantern', True)
    S.stroke([(x, y - 4.5), (x, y - 3)], 0.7, ramp, 3, **FL)
    S.poly([(x - 2, y - 3), (x + 2, y - 3), (x + 2.4, y + 2.5), (x - 2.4, y + 2.5)], ramp, 2, **MT)
    if lit: S.poly([(x - 1.2, y - 2), (x + 1.2, y - 2), (x + 1.4, y + 1.6), (x - 1.4, y + 1.6)], glow, 4 if lit is True else 2, **GLOW((0, -1), (3, 5) if lit is True else (1, 3)))
    else: S.poly([(x - 1.2, y - 2), (x + 1.2, y - 2), (x + 1.4, y + 1.6), (x - 1.4, y + 1.6)], 'slate', 1, **FL)
    S.stroke([(x - 2.6, y - 3.2), (x + 2.6, y - 3.2)], 1, ramp, 3, **FL); S.stroke([(x - 2.8, y + 2.8), (x + 2.8, y + 2.8)], 1, ramp, 2, **FL)
    if lit is True: S.pix([(x, y - 0.2)], glow, 5)
