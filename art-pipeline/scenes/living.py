"""The living: the human enemies, drawn with the undead's kit and in the same style (scenes/undead.py, pixel/drawn.py):
no outline, 2-3 tones per material in solid clusters, strong silhouettes, weapons on a diagonal, one hot accent per unit.

What sets them apart from the legion: warm skin and warm, worn cloth (wool, linen, leather) against the undead's cold
bone and teal; eyes are dark pixels, not glows; the hot accents are fire (torch, lantern) and holy gold (the Dawn
church), never soul cyan. Their traits show in the silhouette: swarming = cheap, unarmoured, improvised weapons;
swift = light, lean, leaning forward, cloaks that fly; armored = big plate shapes, broad shoulders, helms;
warded = white and gold, a visible holy sign that glows.

The living face left. The designs are drawn facing right (the kit's parts all face right) under a mirrored light,
then flipped, so they are lit from the same side as the undead.

Parts: a posable human (the skeleton's joints, flesh limbs, a living head), heads, hair and beards, hats and helms,
clothes, armour and gear. Designs are in scenes/living_designs.py."""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image
from pixel.drawn import Sprite, preview
import scenes.undead as UD
from scenes.undead import (PAL, STYLE, BNS, MT, FL, CL, CL2, FLS, GLOW, joints, stance, _dir, sword, shaft, spearhead,
                           shield_round, shield_tower, bow, kettle_helm, plate, carry, uncarry, opt, fpix, foot, flesh, fpoly)
from scenes.necro2d import ragged

LPAL = dict(PAL)
LPAL.update(
    skin=('#2a1510', '#5a2e1e', '#8c4e34', '#b8744e', '#dca07a', '#f4cca4'),       # warm, weathered
    skin_pale=('#2a1a1a', '#583838', '#8a5e56', '#b88878', '#dcb4a0', '#f6dcc8'),
    hair=('#120a06', '#2a180e', '#46281a', '#6a3e24', '#8e5a34'),                    # brown
    hair_grey=('#1c1c20', '#3a3a3e', '#5e5c5c', '#8a8682', '#b4aea6', '#dcd6cc'),
    hair_red=('#1e0a04', '#481a0a', '#7a3212', '#a8521e', '#cc7a36'),
    wool=('#1a120c', '#30221a', '#4a3628', '#664c38', '#84684e'),                    # brown homespun
    wool_grey=('#141618', '#262a2e', '#3c4248', '#565e66', '#767e86'),
    linen=('#2a2622', '#4a443c', '#6e665a', '#948a7a', '#bab0a0', '#ddd4c4'),
    frost=('#0a1222', '#142440', '#203a66', '#30548c', '#4a74b0', '#7aa0d4'),         # the Pass's livery blue
    white=('#2c3040', '#4e5466', '#7a8094', '#a8aec0', '#d4d8e4', '#f6f8fc'),         # habits, cloaks, snow-white cloth
    steel=('#16191e', '#2c323a', '#4a535e', '#717d8a', '#a0acb8', '#dde4ea'),         # bright plate
    fur=('#16100c', '#2e2218', '#4c3a2a', '#6e5840', '#94805e', '#bcae8e'),
    fur_grey=('#18181a', '#323234', '#525254', '#78787a', '#a2a2a2', '#d0d0ce'),
    straw=('#2a1e08', '#4e3a12', '#7a5e20', '#a68634', '#ccae52'),
    glow_holy=('#4a2a00', '#8a5a00', '#c89000', '#f0c430', '#ffe878', '#fffbe0'),
    glow_fire=('#3a0a04', '#7a1a06', '#c43c0a', '#f07a1a', '#ffc04a', '#fff4c0'),
    eye=('#0a0606', '#1c1010', '#2e1c18'),
    blood=('#160306', '#3a0810', '#64101c', '#8e1c28'),
)
LIGHT_L = (0.35, -1.0)          # mirrored: after the flip the light comes from the upper left, like the legion's
SKN = dict(shade='cluster', dark=0.52, hi=0.22, lit=0, jag=0.06, line=False)      # living skin: clean clusters
CLH = dict(CL, jag=0.1)


def new(w, h):
    if UD.CTX is not None: return UD.CTX.sprite(w, h)
    return Sprite(w, h, LPAL, light=LIGHT_L)


def render(S):
    """render, then flip to face left"""
    img, em = S.render(**STYLE)
    return img.transpose(Image.FLIP_LEFT_RIGHT), em.transpose(Image.FLIP_LEFT_RIGHT)


# ------------------------------------------------------------ heads
def face(S, c, skin='skin', tone=3, jaw=0.0, beard=None, beard_tone=3, brow=True, nose=True, eye_px=True, age=0.0, seed=0, mouth=None):
    """a living head facing right in 3/4: cheek and jaw, a nose that breaks the profile, one dark eye under a brow.
    beard: a hair ramp name (a full beard), or None. age: 0..1, sunken cheek and a deeper brow"""
    x, y = c
    S.poly([(x - 3.4, y - 0.8), (x - 2.6, y - 3.8), (x + 0.6, y - 4.6), (x + 3.2, y - 3.6), (x + 3.9, y - 1.6), (x + 4.9, y + 0.4),
            (x + 4.0, y + 1.0), (x + 4.0, y + 2.4), (x + 3.2, y + 3.6), (x + 0.8, y + 4.4), (x - 1.6, y + 3.6), (x - 3.3, y + 1.6)],
           skin, tone, seed=seed, **SKN)
    S.poly([(x - 3.3, y - 0.5), (x - 2.0, y - 0.8), (x - 1.4, y + 2.6), (x - 2.6, y + 2.6)], skin, tone - 1, **FL)   # jaw shadow
    if age: S.stroke([(x + 1.2, y + 1.2), (x + 2.4, y + 2.4)], 0.6, skin, tone - 1, **FL)
    if nose: S.pix([(x + 4.4, y + 0.3)], skin, min(5, tone + 1))
    if brow: S.stroke([(x + 1.4, y - 1.9), (x + 3.6, y - 1.7)], 0.8, skin, tone - 1 - (1 if age > 0.5 else 0), **FL)
    if eye_px: S.pix([(x + 2.6, y - 0.9)], 'eye', 0)
    if mouth == 'open': S.poly([(x + 2.4, y + 2.2), (x + 3.8, y + 2.0), (x + 3.6, y + 3.2), (x + 2.6, y + 3.3)], 'blood', 0, **FL)
    elif mouth: S.stroke([(x + 2.4, y + 2.5), (x + 3.6, y + 2.3)], 0.6, skin, tone - 2, **FL)
    if beard:
        S.poly([(x - 2.2, y + 0.6), (x + 0.2, y + 1.4), (x + 2.0, y + 2.0), (x + 4.2, y + 2.2), (x + 4.2, y + 3.6), (x + 3.0, y + 5.8),
                (x + 0.4, y + 6.4), (x - 1.8, y + 4.6)], beard, beard_tone, seed=seed + 3, **dict(CL, jag=0.2), tex=[dict(kind='folds', sx=1, sy=2, thr=0.8, seed=seed)])
        S.stroke([(x + 2.6, y + 2.6), (x + 3.8, y + 2.5)], 0.6, 'eye', 1, **FL)


def hair_cap(S, c, r='hair', tone=3, seed=0, long=0.0, fringe=True):
    """hair on the back and top of the head; long > 0 lets it fall to the neck"""
    x, y = c
    pts = [(x - 3.8, y - 0.2), (x - 3.2, y - 3.6), (x - 0.6, y - 5.2), (x + 2.4, y - 5.0), (x + 3.8, y - 3.4), (x + 1.8, y - 3.0),
           (x + 0.2, y - 2.4), (x - 1.2, y - 0.6), (x - 1.8, y + 1.0 + long), (x - 3.4, y + 1.6 + long)]
    S.poly(pts, r, tone, seed=seed, **dict(CL, jag=0.2), tex=[dict(kind='folds', sx=1, sy=2, thr=0.8, seed=seed)])
    if fringe: S.stroke([(x + 1.0, y - 3.4), (x + 2.6, y - 2.4)], 0.8, r, tone - 1, **FL)


def wool_cap(S, c, r='wool', tone=3, seed=0, tail=True):
    """a soft knitted cap pulled down to the brow, its tail flopping back"""
    x, y = c
    S.poly([(x - 3.9, y - 0.6), (x - 3.0, y - 4.4), (x + 0.4, y - 5.6), (x + 3.2, y - 4.4), (x + 4.1, y - 2.0), (x - 1.0, y - 1.6)],
           r, tone, seed=seed, **CLH, tex=[dict(kind='folds', sx=3, sy=1, thr=0.8, seed=seed)])
    S.stroke([(x - 3.8, y - 1.0), (x + 4.0, y - 2.2)], 1.2, r, tone - 1, **FL)
    if tail: S.poly([(x - 1.2, y - 5.0), (x - 4.6, y - 5.4), (x - 6.4, y - 3.4), (x - 3.4, y - 3.2)], r, tone - 1, seed=seed + 1, **CLH)


def kettle_hat(S, c, r='steel', tone=3, rust=0.0, brim=6.4, seed=0):
    """a chapel-de-fer: a round crown and a wide, slightly drooping brim"""
    x, y = c
    o = dict(MT)
    if rust: o['tex'] = [dict(kind='alt', ramp='rust', scale=1.0, thr=1.2 - rust, seed=seed)]
    S.poly([(x - 3.6, y - 1.8), (x - 3.0, y - 4.8), (x + 0.4, y - 6.2), (x + 3.4, y - 5.0), (x + 4.0, y - 1.8)], r, tone, seed=seed, **o)
    S.poly([(x - brim, y - 0.4), (x - 3.4, y - 2.2), (x + 3.8, y - 2.2), (x + brim + 0.6, y - 0.6), (x + brim, y + 0.4), (x - brim + 0.4, y + 0.6)],
           r, tone - 1, seed=seed + 1, **o)
    S.pix([(x - 0.8, y - 5.0)], r, min(5, tone + 2))


def great_helm(S, c, r='steel', tone=3, crest=None, visor_glow=None, seed=0, w=1.0):
    """a closed great helm facing right: flat-topped, an eye slit, breaths, a reinforcing cross"""
    x, y = c
    S.poly([(x - 4.4 * w, y + 3.6), (x - 4.6 * w, y - 3.0), (x - 3.4 * w, y - 5.4), (x + 1.0, y - 6.0), (x + 4.2 * w, y - 5.0),
            (x + 5.2 * w, y - 1.8), (x + 5.0 * w, y + 3.6), (x + 0.4, y + 4.6)], r, tone, seed=seed, **dict(MT, hi=0.22))
    S.stroke([(x - 0.2, y - 1.2), (x + 5.0 * w, y - 1.4)], 1.0, 'void', 1, **FL)          # the slit
    S.stroke([(x + 3.0, y - 5.4), (x + 3.4, y + 4.0)], 0.9, r, min(5, tone + 1), **FL)   # the ridge down the face
    S.pix([(x + 4.2, y + 1.4), (x + 4.2, y + 2.8)], 'void', 1)
    if visor_glow: S.pix([(x + 3.8, y - 1.3)], visor_glow, 4)
    if crest: crest(S, (x, y - 6.0))


def hood_up(S, c, r='white', tone=3, seed=0, w=1.0, peak=(-2.0, -6.6), deep=2.4):
    """a hood up over a living face: the face stays visible under its lip"""
    x, y = c
    S.poly([(x - 4.8 * w, y + 4.4), (x - 5.2 * w, y - 1.4), (x + peak[0] - 1.6, y + peak[1] + 1.4), (x + peak[0], y + peak[1]),
            (x + 3.4 * w, y - 4.8), (x + 4.8 * w, y - 2.2), (x + 1.6, y - 2.8), (x - 0.4, y - 0.2), (x - 0.6, y + 3.0), (x + 1.0, y + 5.2), (x - 2.0, y + 5.6)],
           r, tone, seed=seed, **CL2, tex=[dict(kind='folds', sx=1, sy=3, thr=0.8, seed=seed)])
    S.stroke([(x + 0.6, y - 3.4), (x + 4.4, y - 2.4)], 0.9, r, tone - 2, **FL)              # the lip's shadow on the brow


def wimple(S, c, r='white', tone=4, veil='frost', seed=0):
    """a nun's wimple framing the face, and a veil falling behind"""
    x, y = c
    S.poly([(x - 2.8, y - 5.6), (x + 1.4, y - 6.0), (x + 4.4, y - 4.2), (x + 2.8, y - 3.6), (x - 0.6, y - 3.4), (x - 1.4, y + 0.8),
            (x - 0.2, y + 4.4), (x + 3.4, y + 4.2), (x + 2.6, y + 6.4), (x - 2.6, y + 6.6), (x - 4.4, y + 2.4), (x - 4.0, y - 2.6)],
           r, tone, seed=seed, **CL)
    S.poly([(x - 2.6, y - 5.8), (x + 2.0, y - 6.6), (x - 3.4, y - 6.0), (x - 6.4, y - 1.8), (x - 7.4, y + 8.6), (x - 3.6, y + 8.0), (x - 3.6, y + 2.0)],
           veil, 2, seed=seed + 1, **CL2, tex=[dict(kind='folds', sx=1, sy=3, thr=0.8, seed=seed)])


# ------------------------------------------------------------ bodies and clothes
def human(S, J, layers=None, tone=3, skin='skin', head=None, legs='wool', boots='leather', arms=None, torso=None):
    """a living human from the skeleton's joints. Draw order (back to front) with layer hooks as in UD.skeleton/corpse:
    back, far arm, far leg, torso, near leg, head, near arm, front.
    head(S, c): draws the whole head (face, hair, hat); legs/boots: ramps for the default trousers and boots;
    arms: ramp of default sleeves (None: bare skin); torso(S, J): the body's clothing (else a plain tunic)."""
    L = layers or {}
    run = lambda k: L.get(k, lambda S: None)(S)
    A = J
    run('back')
    # far arm
    if arms: S.stroke([A['sh_f'], A['el_f'], A['ha_f']], [3.0, 2.6, 2.2], arms, tone - 2, **CLH)
    else: flesh(S, [A['sh_f'], A['el_f'], A['ha_f']], [2.6, 2.2, 2], tone - 1, skin, tex=False)
    S.ellipse(A['ha_f'], 1.4, 1.3, skin, tone - 1, **SKN)
    run('far_arm')
    # far leg
    S.stroke([A['hip_f'], A['kn_f'], A['an_f']], [3.6, 3.0, 2.6], legs, tone - 2, **CLH)
    boot(S, A['an_f'], boots, tone - 2)
    run('far_leg')
    # torso
    if torso: torso(S, J)
    else: tunic(S, J, 'wool', tone)
    run('torso')
    # near leg
    S.stroke([A['hip_n'], A['kn_n'], A['an_n']], [3.8, 3.2, 2.8], legs, tone - 1, **CLH)
    boot(S, A['an_n'], boots, tone - 1)
    run('near_leg')
    S.stroke([A['chest'], A['neck']], 2.6, skin, tone - 1, **FL)
    if head: head(S, A['head'])
    else: face(S, A['head'], skin, tone); hair_cap(S, A['head'])
    run('head')
    if arms: S.stroke([A['sh_n'], A['el_n'], A['ha_n']], [3.2, 2.8, 2.4], arms, tone - 1, **CLH)
    else: flesh(S, [A['sh_n'], A['el_n'], A['ha_n']], [2.8, 2.3, 2.1], tone, skin, tex=False)
    run('near_hand_under')
    S.ellipse(A['ha_n'], 1.5, 1.4, skin, tone, **SKN)
    run('near_arm')
    run('front')


def boot(S, an, r='leather', tone=2, L=4.0, h=3.0):
    x, y = an
    S.poly([(x - 1.6, y - h), (x + 1.4, y - h), (x + 1.6, y - 0.6), (x + L, y + 0.2), (x + L, y + 1.4), (x - 1.8, y + 1.4)], r, tone, **dict(MT, hi=0.1))


def tunic(S, J, r='wool', tone=3, hem=6.0, belt='leather', w=7.0, seed=0, flare=1.0, buckle='metal'):
    """a belted tunic from shoulders to mid-thigh"""
    cx, cy = J['chest']; px, py = J['pelvis']
    pts = [(cx - 3.6, cy - 1.0), (cx + w * 0.55, cy - 1.4), (cx + w * 0.75, cy + (py - cy) * 0.5), (px + w * 0.6 + flare, py + hem),
           (px - 4.0 - flare, py + hem + 0.6), (cx - 3.8, cy + (py - cy) * 0.55)]
    S.poly(pts, r, tone, seed=seed, **CL2, tex=[dict(kind='folds', sx=1, sy=3, thr=0.75, seed=seed)])
    if belt:
        S.stroke([(px - 3.8, py - 0.6), (px + w * 0.62, py - 1.0)], 1.3, belt, 2, **FL)
        if buckle: S.pix([(px + 1.5, py - 0.8)], buckle, 4)


def gambeson(S, J, r='linen', tone=3, w=8.0, hem=5.0, seed=0, rows=4):
    """a quilted padded coat: horizontal stitched rows"""
    cx, cy = J['chest']; px, py = J['pelvis']
    pts = [(cx - 4.0, cy - 1.4), (cx + w * 0.6, cy - 1.8), (cx + w * 0.8, cy + (py - cy) * 0.5), (px + w * 0.7, py + hem),
           (px - 4.6, py + hem + 0.4), (cx - 4.4, cy + (py - cy) * 0.5)]
    S.poly(pts, r, tone, seed=seed, **CL2)
    for k in range(rows):
        t = (k + 1) / (rows + 1); y0 = cy + (py + hem - cy) * t
        S.stroke([(cx - 4.0, y0 + 0.3), (cx + w * 0.72, y0 - 0.3)], 0.6, r, tone - 1, **FL)


def tabard(S, J, r='frost', tone=3, w=6.0, hem=9.0, emblem=None, seed=0, trim=None):
    """a tabard hanging from the shoulders past the hips, cut straight, an emblem on the chest"""
    cx, cy = J['chest']; px, py = J['pelvis']
    pts = [(cx - 2.4, cy - 0.6), (cx + w * 0.7, cy - 1.0), (px + w * 0.6, py + hem - 1), (px + w * 0.4, py + hem + 0.4),
           (px - 2.6, py + hem + 0.8), (px - 3.0, py + hem - 0.6)]
    S.poly(pts, r, tone, seed=seed, **CL2, tex=[dict(kind='folds', sx=1, sy=4, thr=0.8, seed=seed)])
    if trim: S.stroke([(px - 2.8, py + hem + 0.2), (px + w * 0.5, py + hem - 0.2)], 0.8, trim, 3, **FL)
    if emblem: emblem(S, (cx + w * 0.25, cy + (py - cy) * 0.45))


def cuirass(S, J, r='steel', tone=3, w=8.4, rust=0.0, seed=0, faulds=2):
    """a breastplate with a centre ridge, and lames (faulds) over the hips"""
    cx, cy = J['chest']; px, py = J['pelvis']
    plate(S, [(cx - 4.2, cy - 1.6), (cx + w * 0.62, cy - 2.2), (cx + w * 0.86, cy + (py - cy) * 0.45), (px + w * 0.64, py - 0.4),
              (px - 4.2, py), (cx - 4.6, cy + (py - cy) * 0.5)], r, tone, rust=rust, seed=seed)
    S.stroke([(cx + w * 0.42, cy - 1.6), (px + w * 0.3, py - 0.8)], 0.8, r, min(5, tone + 2), **FL)
    for k in range(faulds):
        y0 = py + 0.6 + k * 2.2
        plate(S, [(px - 4.6, y0), (px + w * 0.7, y0 - 0.4), (px + w * 0.8, y0 + 2.0), (px - 4.8, y0 + 2.4)], r, tone - 1, rust=rust, seed=seed + 1 + k)


def pauldron(S, sh, r='steel', tone=3, s=1.0, rust=0.0, seed=0):
    """a rounded shoulder plate with two lames"""
    x, y = sh
    plate(S, [(x - 3.6 * s, y + 1.0), (x - 2.8 * s, y - 2.6 * s), (x + 1.0, y - 3.4 * s), (x + 3.8 * s, y - 1.8 * s), (x + 4.2 * s, y + 1.4)],
          r, tone, rust=rust, seed=seed)
    plate(S, [(x - 3.2 * s, y + 1.2), (x + 4.0 * s, y + 1.6), (x + 3.4 * s, y + 3.2 * s), (x - 2.6 * s, y + 3.0 * s)], r, tone - 1, rust=rust, seed=seed + 1)


def greave(S, kn, an, r='steel', tone=3, w=3.2):
    S.stroke([kn, an], [w + 0.4, w], r, tone, **dict(MT, hi=0.25))
    S.ellipse(kn, w * 0.7, w * 0.6, r, min(5, tone + 1), **MT)


def cloak(S, top_l, top_r, hem_l, hem_r, r='white', tone=2, seed=0, ragged_hem=False, folds=4.0, fly=0.0):
    """a cloak hanging (or flying, fly > 0: the hem swept back to the left)"""
    hl = (hem_l[0] - fly, hem_l[1] - fly * 0.4)
    pts = [top_l, top_r, hem_r] + (ragged(hem_r, hl, 3, 2, seed) if ragged_hem else []) + [hl]
    return S.poly(pts, r, tone, seed=seed, **CL2, tex=[dict(kind='folds', sx=1, sy=folds, thr=0.7, seed=seed)])


def fur_mantle(S, c, r='fur', tone=3, w=7.0, seed=0):
    """a fur collar and mantle around the shoulders, ragged at the edge"""
    x, y = c
    pts = [(x - w * 0.6, y - 1.6), (x + w * 0.5, y - 2.2), (x + w * 0.8, y + 1.2)] + ragged((x + w * 0.8, y + 2.4), (x - w * 0.7, y + 3.6), 2, 1.6, seed) + [(x - w * 0.8, y + 1.2)]
    S.poly(pts, r, tone, seed=seed, **dict(CL, jag=0.25), tex=[dict(kind='folds', sx=1, sy=1.5, thr=0.75, seed=seed)])


def sun_emblem(S, c, r='gold', tone=3, rays=True):
    """the Dawn church's sun: a disc with four short rays"""
    x, y = c
    S.ellipse((x, y), 1.4, 1.4, r, tone, **FL)
    if rays: S.pix([(x, y - 2.4), (x, y + 2.4), (x - 2.4, y), (x + 2.4, y)], r, tone - 1)
    S.pix([(x - 0.4, y - 0.4)], r, min(4, tone + 1))


# ------------------------------------------------------------ gear
def torch(S, hand, ang=-1.4, L=9.0, seed=0, flame_h=7.0):
    """a wooden torch with a pitch-soaked head and a live flame (glow_fire, emissive)"""
    hx, hy = hand; dx, dy = _dir(ang, 1)
    top = (hx + dx * L * 0.6, hy + dy * L * 0.6); bot = (hx - dx * L * 0.4, hy - dy * L * 0.4)
    S.stroke([bot, top], 1.4, 'wood', 3, **CL)
    S.stroke([top, (top[0] + dx * 2.0, top[1] + dy * 2.0)], 2.4, 'cloth', 2, **FL)
    tip = (top[0] + dx * 2.0, top[1] + dy * 2.0)
    if not UD.live_fire(S, tip, 3.4, flame_h, seed=seed, ramp='glow_fire'): UD.soul_fire(S, tip, h=flame_h, w=2.2, seed=seed, ramp='glow_fire')
    return tip


def crossbow(S, hand, ang=0.0, L=12.0, prod=9.0, loaded=True, r='wood'):
    """a crossbow held at the stock (hand), pointing along ang; the prod (bow) across the front"""
    hx, hy = hand; dx, dy = _dir(ang, 1); nx, ny = -dy, dx
    back = (hx - dx * 4, hy - dy * 4); tip = (hx + dx * L, hy + dy * L)
    S.stroke([back, tip], [2.2, 1.6], r, 3, **CL)
    p0 = (tip[0] - dx * 1.5 + nx * prod / 2, tip[1] - dy * 1.5 + ny * prod / 2); p1 = (tip[0] - dx * 1.5 - nx * prod / 2, tip[1] - dy * 1.5 - ny * prod / 2)
    S.stroke([p0, (tip[0] + dx * 0.6, tip[1] + dy * 0.6), p1], [1.0, 1.6, 1.0], 'steel', 3, **MT)
    nut = (hx + dx * 2, hy + dy * 2)
    S.stroke([p0, nut, p1], 0.5, 'linen', 4, **FL)
    if loaded:
        S.stroke([nut, (tip[0] + dx * 2.5, tip[1] + dy * 2.5)], 0.7, 'wood', 4, **FL)
        S.pix([(tip[0] + dx * 2.8, tip[1] + dy * 2.8)], 'steel', 5)


def quiver(S, top, bot, r='leather', n=3, fletch='white'):
    S.stroke([top, bot], 2.6, r, 2, **CL)
    for k in range(n):
        x = top[0] - 1.0 + k * 1.0; S.stroke([(x, top[1]), (x - 0.6, top[1] - 2.6)], 0.8, fletch, 3 + k % 2, **FL)


def holy_book(S, c, r='crimson', glow='glow_holy'):
    x, y = c
    S.poly([(x - 2.4, y - 1.8), (x + 2.6, y - 2.2), (x + 2.8, y + 1.8), (x - 2.2, y + 2.2)], r, 2, **MT)
    S.stroke([(x - 2.0, y - 1.4), (x + 2.4, y - 1.8)], 0.7, 'linen', 5, **FL)
    S.pix([(x + 0.2, y + 0.2)], glow, 4)


def holy_glow(S, c, rad=3.0, tones=(2, 4), n=0, seed=0):
    """a soft holy light (emissive): a small grad disc and optional motes"""
    S.ellipse(c, rad, rad, 'glow_holy', tones[1], **GLOW((0, -1), tones))
    S.pix([c], 'glow_holy', 5)
    if n: UD.motes(S, (c[0] - rad * 2, c[1] - rad * 2, c[0] + rad * 2, c[1] + rad * 2), n, seed, ramp='glow_holy', tones=(2, 3, 4))


def mace(S, hand, ang, L=9.0, r='steel', tone=3):
    hx, hy = hand; dx, dy = _dir(ang, 1)
    head = (hx + dx * L, hy + dy * L)
    S.stroke([(hx - dx * 1.5, hy - dy * 1.5), head], 1.2, 'wood', 3, **CL)
    S.ellipse(head, 2.2, 2.2, r, tone, **MT)
    nx, ny = -dy, dx
    S.pix([(head[0] + nx * 2.4, head[1] + ny * 2.4), (head[0] - nx * 2.4, head[1] - ny * 2.4), (head[0] + dx * 2.6, head[1] + dy * 2.6)], r, tone + 1)


def warhammer(S, hand, ang, L=16.0, r='steel', tone=3):
    hx, hy = hand; dx, dy = _dir(ang, 1); nx, ny = -dy, dx
    head = (hx + dx * L, hy + dy * L)
    S.stroke([(hx - dx * 6, hy - dy * 6), head], 1.4, 'wood', 3, **CL)
    S.poly([(head[0] + nx * 3.4 - dx * 1.6, head[1] + ny * 3.4 - dy * 1.6), (head[0] + nx * 3.4 + dx * 1.6, head[1] + ny * 3.4 + dy * 1.6),
            (head[0] - nx * 1.0 + dx * 1.4, head[1] - ny * 1.0 + dy * 1.4), (head[0] - nx * 4.6, head[1] - ny * 4.6),
            (head[0] - nx * 1.0 - dx * 1.4, head[1] - ny * 1.0 - dy * 1.4)], r, tone, **MT)


def pitchfork(S, hand, ang, L=20.0, back=6.0):
    hx, hy = hand; dx, dy = _dir(ang, 1); nx, ny = -dy, dx
    a = (hx - dx * back, hy - dy * back); b = (hx + dx * L, hy + dy * L)
    S.stroke([a, b], 1.2, 'wood', 3, **CL)
    S.stroke([(b[0] + nx * 2.2, b[1] + ny * 2.2), (b[0] - nx * 2.2, b[1] - ny * 2.2)], 0.9, 'metal', 3, **FL)
    for k in (-2.2, 0, 2.2):
        S.stroke([(b[0] + nx * k, b[1] + ny * k), (b[0] + nx * k + dx * 4.2, b[1] + ny * k + dy * 4.2)], 0.8, 'metal', 3, **FL)


def axe(S, hand, ang, L=10.0, r='metal', tone=3):
    hx, hy = hand; dx, dy = _dir(ang, 1); nx, ny = -dy, dx
    h = (hx + dx * L, hy + dy * L)
    S.stroke([(hx - dx * 2, hy - dy * 2), h], 1.3, 'wood', 3, **CL)
    S.poly([(h[0] - dx * 0.6, h[1] - dy * 0.6), (h[0] + nx * 4.0 - dx * 2.2, h[1] + ny * 4.0 - dy * 2.2),
            (h[0] + nx * 4.6 + dx * 1.6, h[1] + ny * 4.6 + dy * 1.6), (h[0] + dx * 1.0, h[1] + dy * 1.0)], r, tone, **MT)
    S.pix([(h[0] + nx * 4.4 - dx * 0.4, h[1] + ny * 4.4 - dy * 0.4)], r, tone + 2)


def heater(S, c, w=9.0, h=11.0, r='frost', tone=3, rim='steel', emblem=None, seed=0):
    """a heater shield seen face-on: flat top, curving to a point"""
    x, y = c
    out = [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y), (x + w * 0.3, y + h * 0.3), (x, y + h / 2), (x - w * 0.3, y + h * 0.3), (x - w / 2, y)]
    S.poly(out, rim, 2, **MT)
    k = 1.0
    inn = [(x - w / 2 + k, y - h / 2 + k), (x + w / 2 - k, y - h / 2 + k), (x + w / 2 - k, y), (x + w * 0.3 - k * 0.6, y + h * 0.3 - k * 0.4),
           (x, y + h / 2 - k * 1.2), (x - w * 0.3 + k * 0.6, y + h * 0.3 - k * 0.4), (x - w / 2 + k, y)]
    S.poly(inn, r, tone, seed=seed, **dict(MT, hi=0.18))
    if emblem: emblem(S, (x, y - h * 0.08))


def horn(S, c, r='bone'):
    x, y = c
    S.stroke([(x - 3, y + 1.6), (x, y + 0.8), (x + 2.4, y - 0.8)], [0.8, 1.4, 2.0], r, 4, **BNS)
    S.pix([(x + 2.6, y - 1.0)], 'gold', 3)


def wolf_hood(S, c, r='fur_grey', tone=3, seed=0):
    """a wolf's head pelt worn as a hood: the muzzle over the brow, ears up, the hide down the back"""
    x, y = c
    S.poly([(x - 5.2, y + 4.6), (x - 5.6, y - 1.0), (x - 3.4, y - 5.2), (x + 0.4, y - 6.4), (x + 3.6, y - 5.6), (x + 7.2, y - 4.2),
            (x + 7.6, y - 2.6), (x + 3.6, y - 2.6), (x + 1.0, y - 2.4), (x - 1.0, y + 0.4), (x - 1.6, y + 5.6)], r, tone, seed=seed,
           **dict(CL, jag=0.25), tex=[dict(kind='folds', sx=1, sy=1.5, thr=0.75, seed=seed)])
    S.poly([(x - 2.6, y - 5.6), (x - 1.6, y - 9.0), (x + 0.4, y - 5.8)], r, tone - 1, **CL)       # ears
    S.poly([(x + 0.2, y - 6.0), (x + 1.6, y - 9.2), (x + 2.6, y - 5.8)], r, tone, **CL)
    S.pix([(x + 7.4, y - 3.6)], 'void', 1); S.pix([(x + 3.8, y - 4.6)], 'gold', 3)              # nose, a glass eye
    S.pix([(x + 5.6, y - 2.4), (x + 4.4, y - 2.4)], 'bone', 5)                                    # teeth
