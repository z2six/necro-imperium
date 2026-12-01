"""Per-unit animation settings for the living (scenes/anim_living.py), in the format of scenes/anim_units_cfg.py: which
hand holds what, where the weapon's point is, the attack table (one entry per frame: root, lean, head, hn / hf (the
hand from its posed shoulder), wa / wa_f (the held thing's angle), foot (the front foot's step), smear, fade, opts,
fx, el_n_rel / el_f_rel (an elbow placed by hand)) and what the gear does as they fall (fall_set: one entry per death
frame: drop_n / drop_f lay the held thing on the ground, fire dims a torch).

Walk strides are half the game's speed (enemies.ts): at 8 frames and 8 fps the planted foot then keeps pace with
the ground (speed = 2 * stride px/s). All coordinates are the design's (scenes/living_designs.py), drawn facing right; the frames are flipped at the end."""
import math
import numpy as np
from scenes import living_designs as D
from scenes.living import lever_at
from scenes.anim_units import Ctx, add, sub, rot, dist, FALL
from scenes.anim_living import LUnit as Unit, poses, emit_at, star, sparks

PI = math.pi


def _dir(a, L): return (math.cos(a) * L, math.sin(a) * L)


def let_go(lie, at=2, fire=None, **more):
    """the death frames' gear: from frame `at` on, each held thing lies where it fell (lie: {'n' / 'f': [(point, turn)
    per frame, the last one repeated]}); the hands let go (free); fire: a torch's flame per frame"""
    out = []
    for i in range(len(FALL)):
        e = {}
        for sd, L in lie.items():
            if i >= at: e['drop_' + sd] = L[min(i - at, len(L) - 1)]
        if i >= at - 1: e['free'] = True
        if fire: e['fire'] = fire[min(i, len(fire) - 1)]
        for k, v in more.items(): e[k] = v[min(i, len(v) - 1)]
        out.append(e)
    return out


def ring(S, c, r, tone, n=14, ramp='glow_holy', sq=0.9, skip=1):
    pts = [(c[0] + math.cos(t) * r, c[1] + math.sin(t) * r * sq) for t in np.linspace(0, 2 * PI, n + 1)[:-1]]
    S.pix(pts[::skip], ramp, tone)


def gather(S, c, k, seed, n=7, R=9.0, ramp='glow_holy'):
    """motes of light drawn in toward c (k: 0 far .. 1 arrived)"""
    rng = np.random.default_rng(seed)
    for j in range(n):
        a = rng.uniform(0, 2 * PI); r = R * (1 - k) * rng.uniform(0.7, 1.1) + 1.5
        S.pix([(c[0] + math.cos(a) * r, c[1] + math.sin(a) * r)], ramp, int(rng.choice((3, 4))) if k > 0.4 else 2)


# ------------------------------------------------------------ Militia Recruit (A, the farmhand)
def recruit_a():
    """a nervous jab with the pitchfork: pulls it back to his hip, lunges with a step and drives it in, yanks it out
    and backs off onto his heels again"""
    ha = (25, 26); a0 = -0.32; tip = add(ha, _dir(a0, 23.2))
    return Unit('recruit_a', D.recruit_a, dict(n=a0), follow=('ha_f', 'hand_n', (29, 23.5)), slide=True, tip=tip, hit=3,
                stride=8.0,
                fall_set=let_go(dict(n=[((30, 41.2), 0.2), ((32, 42.6), 0.32)])),
                attack=[
                    dict(root=(-2, 0.8), lean=-0.12, head=(-0.5, 0), hn=(5.5, 12.5), wa=-0.26),
                    dict(root=(-3, 1.4), lean=-0.16, head=(-0.7, 0.3), hn=(4, 12.5), wa=-0.24),
                    dict(root=(3, 1), lean=0.12, head=(0.4, 0), hn=(11, 11), wa=-0.3, foot=(5, -1.5)),
                    dict(root=(6, 1.5), lean=0.22, head=(0.6, 0.3), hn=(13.5, 9.5), wa=-0.3, foot=(8, 0)),
                    dict(root=(6, 1.6), lean=0.22, head=(0.4, 0.5), hn=(13, 10), wa=-0.29, foot=(8, 0)),
                    dict(root=(3.5, 1.2), lean=0.1, head=(0.2, 0.3), hn=(10.5, 11.5), wa=-0.3, foot=(8, 0)),
                    dict(root=(1, 0.5), lean=-0.02, hn=(8.5, 12), wa=-0.31, foot=(3, -1)),
                    dict(root=(0, 0), wa=a0)])


# ------------------------------------------------------------ Torchbearer (A, the villager with the torch held high)
def torchbearer_a():
    """the torch swung from high over his head down into the dead like a club; the flame streams back on the swing and
    bursts on the hit, sparks rising. On death the torch falls in the snow and gutters out"""
    a0 = -1.4; tip = add((28.5, 20.5), _dir(a0, 7.4))
    return Unit('torchbearer_a', D.torchbearer_a, dict(n=a0, f=0.35), tip=tip, hit=3, smear_w=6, flash_r=5, flash_off=(0, -2),
                flash_ramp='glow_fire', smear_ramp='glow_fire', spark_spread=(-2.6, -0.5), stride=8.5, arm_swing=(0.3, 1.4),
                fall_set=let_go(dict(n=[((36, 50.5), 0.9), ((40, 54.4), 1.4)], f=[((26, 52.5), -0.15), ((27, 54.2), -0.35)]),
                                fire=[1, 1, 1, 0.9, 0.7, 0.45, 0.2, 0.0]),
                attack=[
                    dict(root=(-1, 1), lean=-0.12, head=(-0.4, 0), hn=(4, -12), wa=-1.85, hf=(6, 13.5), wa_f=0.25, flame_lean=0.35),
                    dict(root=(-1.5, 1.8), lean=-0.2, head=(-0.6, 0.3), hn=(0.5, -13), wa=-2.3, hf=(6.5, 13), wa_f=0.2, flame_lean=0.2),
                    dict(root=(2, 1), lean=0.1, head=(0.3, 0), hn=(9, -11), wa=-1.2, foot=(3, -2), smear='arc', flame_lean=-0.9),
                    dict(root=(5, 2), lean=0.3, head=(0.6, 0.3), hn=(13.5, -3), wa=-0.4, foot=(6, 0), smear='arc', flame_lean=-1.1),
                    dict(root=(5, 2.4), lean=0.33, head=(0.4, 0.6), hn=(13, 0), wa=-0.15, foot=(6, 0), fade='arc', flame_lean=-0.5),
                    dict(root=(3.5, 1.6), lean=0.22, head=(0.2, 0.3), hn=(12, -3), wa=-0.6, foot=(6, 0), flame_lean=0.25),
                    dict(root=(1.5, 0.5), lean=0.08, hn=(11, -5), wa=-1.1, foot=(3, -1), flame_lean=0.15),
                    dict(root=(0, 0), wa=a0)])


# ------------------------------------------------------------ Pass Warden (A, aiming the crossbow)
BOLT = (39.8, 17.8)                       # the loaded bolt's point in the still


def warden_a():
    """sights down the stock, holds his breath, shoots (the crossbow kicks up), tips it down to his hip, hooks the
    goat's-foot lever on the string and hauls it back to the nut, lays a new bolt and brings the crossbow up again"""
    a0 = -0.05; F0 = (30, 18.5); NUT = (27, 18.4); PROD = (35.5, 18.0); lo = dict(loaded=False); lv = dict(loaded=False, lever=True)
    H = lambda sp: lever_at(lerp_(PROD, NUT, sp), sp)              # the lever's handle, where the far hand is
    return Unit('warden_a', D.warden_a, dict(n=a0), follow=('ha_f', 'hand_n', F0), hit=3, ranged=True, projectile='warden_bolt',
                emit=emit_at('hand_n', BOLT), stride=7.5, idle_wob=0.02, walk_wa_n=0.12,
                fall_set=let_go(dict(n=[((31, 40.5), 0.3), ((30, 42.6), 0.05)])),
                attack=[
                    dict(root=(0.3, 0.3), lean=0.03, head=(0.3, 0.3), wa=-0.04),
                    dict(root=(0.5, 0.5), lean=0.05, head=(0.5, 0.6), wa=-0.05),
                    dict(root=(0.5, 0.6), lean=0.05, head=(0.5, 0.7), wa=-0.05),
                    dict(root=(-1, 0.3), lean=-0.05, head=(-0.4, 0.1), wa=-0.24, opts=dict(lo, spanned=0.0)),
                    dict(root=(-0.6, 0.4), lean=-0.02, head=(-0.2, 0.2), wa=-0.12, opts=dict(lo, spanned=0.0)),
                    dict(root=(0, 1.2), lean=0.16, head=(0.4, 0.8), hn=(3.5, 8), wa=0.62, follow_pt=H(0.15), opts=dict(lv, spanned=0.15)),
                    dict(root=(0, 1.3), lean=0.16, head=(0.4, 0.9), hn=(4, 8), wa=0.6, follow_pt=H(0.4), opts=dict(lv, spanned=0.4)),
                    dict(root=(0, 1.3), lean=0.14, head=(0.4, 0.9), hn=(5, 7.5), wa=0.55, follow_pt=H(0.8), opts=dict(lv, spanned=0.8)),
                    dict(root=(0, 1.1), lean=0.12, head=(0.3, 0.8), hn=(5.5, 7), wa=0.5, follow_pt=(31, 18.3), opts=dict(lo, spanned=1.0)),
                    dict(root=(0, 0.6), lean=0.06, head=(0.2, 0.4), hn=(7, 5.5), wa=0.25, follow_pt=(30.5, 18.4)),
                    dict(root=(0, 0), wa=a0)])


def lerp_(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


# ------------------------------------------------------------ Snow Ranger (B, bow low, arrow nocked)
UX, UY = 8 / 8.14, 1.5 / 8.14             # along the nocked arrow


def _string(P):
    """the far hand: on the arrow at rest (as in the still), on the string when drawing"""
    k = P.get('opts', {}).get('pull', 0.0)
    if P.get('opts', {}).get('nocking'): return (27, 28.5)
    return (29, 28) if k <= 0.01 else (26 - UX * k - 0.6, 29 - UY * k)


def ranger_b():
    """raises the bow and draws to the jaw, holds, looses (the string snaps forward, the drawing hand flies back past
    the ear), reaches over the shoulder to the quiver, draws a new arrow, nocks it and lowers the bow"""
    a0 = math.atan2(1.5, 8); TIP = (34.5, 30.6)
    return Unit('ranger_b', D.ranger_b, dict(n=a0), follow=('ha_f', 'hand_n', _string), hit=4, ranged=True, projectile='ranger_arrow',
                emit=emit_at('hand_n', (26 - UX * 6 + 8.5, 29 - UY * 6 + 1.6)), stride=8.0, walk_lean=0.1, idle_wob=0.03, drape=0.45,
                fall_set=let_go(dict(n=[((30, 42.5), -0.9), ((31, 44.2), -1.92)]), opts=[dict(arrow=False)]),
                attack=[
                    dict(root=(-0.3, 0.2), lean=0.06, head=(0, 0), hn=(12, 6), wa=0.05),
                    dict(root=(-0.6, 0.3), lean=0.0, head=(-0.2, 0), hn=(15, 3), wa=-0.08, opts=dict(pull=2.5), el_f_rel=(-3, 5)),
                    dict(root=(-0.8, 0.4), lean=-0.04, head=(-0.3, 0.1), hn=(15.4, 1.6), wa=-0.06, opts=dict(pull=6.0), el_f_rel=(-6, 0.5)),
                    dict(root=(-0.8, 0.5), lean=-0.04, head=(-0.3, 0.2), hn=(15.4, 1.6), wa=-0.06, opts=dict(pull=6.4), el_f_rel=(-6, 0.5)),
                    dict(root=(-1.2, 0.4), lean=-0.07, head=(-0.4, 0), hn=(15.6, 1.2), wa=-0.12, free=True, hf=(-3.5, 0), el_f_rel=(-7, 2),
                         opts=dict(pull=-0.6, arrow=False)),
                    dict(root=(-1, 0.5), lean=-0.05, head=(-0.3, 0.1), hn=(15.4, 1.6), wa=-0.08, free=True, hf=(-4.5, 0.5), el_f_rel=(-7, 2.5),
                         opts=dict(arrow=False)),
                    dict(root=(-0.5, 0.4), lean=0.0, head=(-0.4, -0.2), hn=(14, 4), wa=0.0, free=True, hf=(-8.5, -3.5), opts=dict(arrow=False)),
                    dict(root=(-0.3, 0.3), lean=0.03, head=(-0.1, 0), hn=(13, 5.5), wa=0.05, free=True, hf=(-6, -8), opts=dict(arrow=False, hand_arrow=True)),
                    dict(root=(-0.2, 0.2), lean=0.06, hn=(11.5, 8), wa=0.1, opts=dict(nocking=True)),
                    dict(root=(0, 0), wa=a0)])


# ------------------------------------------------------------ Holy Sister (B, the sun staff)
DISC = (21.5, 4.4)


def _cast_fx(u, P, A, B, F, i):
    """light gathers to the disc, flashes as the bolt leaves, a few motes linger"""
    c = Ctx(u).live('hand_f', {}, P, A)(*DISC); H = u.cfg['hit']
    if i < H: gather(F, c, (i + 1) / H, 60 + i)
    if i == H: star(F, c, r=6, ramp='glow_holy', core='glow_holy'); ring(F, c, 6.5, 3)
    if i == H + 1: ring(F, c, 8.5, 2, skip=2)
    if H < i <= H + 3: sparks(F, c, i - H - 1, (5, 3, 2)[i - H - 1], 70 + i, ramp='glow_holy', spread=(-2.8, -0.3), dist0=3, rise=1.2)


def _heal_fx(u, P, A, B, F, i):
    """the prayer: light gathers to the raised disc, bursts in a ring, and motes of light fall like snow around her"""
    c = Ctx(u).live('hand_f', {}, P, A)(*DISC)
    if 1 <= i <= 3: gather(F, c, i / 3, 80 + i, n=9, R=12)
    if i == 4: star(F, c, r=7, ramp='glow_holy', core='glow_holy'); ring(F, c, 7, 4)
    if i == 5: ring(F, c, 10, 3); ring(F, c, 6, 2, skip=2)
    if i == 6: ring(F, c, 13, 2, skip=2)
    if i >= 5:
        rng = np.random.default_rng(90)
        for j in range(10):
            x = c[0] + rng.uniform(-14, 14); y0 = c[1] + rng.uniform(0, 16); y = y0 + (i - 5) * 4 + j % 3
            if y < u.G - 1: F.pix([(x, y)], 'glow_holy', 3 if (i + j) % 3 else 4)


def sister_b():
    """lifts the sun staff and thrusts it toward the dead; light gathers to the disc and a bolt of holy light flies.
    The heal: raises the staff high in prayer; the disc blazes and light falls around her"""
    a0 = math.atan2(7.0 - 54.2, 21.7 - 26.2)
    return Unit('sister_b', D.sister_b, dict(f=a0), pole=('n',), hit=3, ranged=True, projectile='holy_light', emit=emit_at('hand_f', DISC),
                stride=7.0, bob=0.9, foot_lift=(2.2, 2.2), walk_lean=0.03, arm_swing=(0.4, 0.5), idle_wob_f=0.015,
                walk_staff=dict(tip=(26.2, 54.2), ahead=3.5, k=0.4, lead=2.5, hand_dx=1.0, lift=1.2),
                rest=dict(opts=dict(motes=4)),
                fall_set=let_go(dict(f=[((22, 44.0), -0.9), ((26, 51.6), -1.48)]),
                                opts=[{}, dict(lit=0.6), dict(lit=0.4, held=False), dict(lit=0.25, held=False), dict(lit=0, held=False)]),
                attack=[
                    dict(root=(-0.3, 0.3), lean=-0.04, hf=(3, 3.5), wa_f=a0 - 0.06, opts=dict(flare=0.5), fx=_cast_fx),
                    dict(root=(-0.6, 0.5), lean=-0.08, head=(-0.3, -0.2), hf=(2.4, 3.2), wa_f=a0 - 0.12, opts=dict(flare=1), fx=_cast_fx),
                    dict(root=(1, 0.4), lean=0.08, head=(0.2, -0.1), hf=(6, 3.5), wa_f=a0 + 0.3, opts=dict(flare=2), fx=_cast_fx),
                    dict(root=(1.8, 0.6), lean=0.14, head=(0.4, 0), hf=(8, 2.5), wa_f=a0 + 0.46, opts=dict(flare=2, rays_turn=0.2), fx=_cast_fx),
                    dict(root=(1.5, 0.6), lean=0.12, head=(0.3, 0.1), hf=(7.5, 3), wa_f=a0 + 0.42, opts=dict(flare=1), fx=_cast_fx),
                    dict(root=(0.8, 0.4), lean=0.06, hf=(5, 3.5), wa_f=a0 + 0.22, opts=dict(flare=0.5), fx=_cast_fx),
                    dict(root=(0.3, 0.2), lean=0.02, hf=(3.2, 4), wa_f=a0 + 0.08, fx=_cast_fx),
                    dict(root=(0, 0), wa_f=a0)],
                heal=[
                    dict(root=(0, 0.3), lean=-0.02, head=(0, -0.2), hf=(4.5, 2.5), wa_f=a0 + 0.03, fx=_heal_fx),
                    dict(root=(0, 0.2), lean=-0.05, head=(-0.2, -0.5), hf=(5.2, -1.5), wa_f=a0 + 0.08, opts=dict(flare=0.5), fx=_heal_fx),
                    dict(root=(0, 0.0), lean=-0.07, head=(-0.3, -0.8), hf=(4.8, -4.5), wa_f=a0 + 0.1, opts=dict(flare=1), fx=_heal_fx),
                    dict(root=(0, -0.3), lean=-0.08, head=(-0.3, -1.0), hf=(4.5, -5.5), wa_f=a0 + 0.1, opts=dict(flare=2, rays_turn=0.2), fx=_heal_fx),
                    dict(root=(0, -0.3), lean=-0.08, head=(-0.3, -1.0), hf=(4.5, -5.5), wa_f=a0 + 0.1, opts=dict(flare=2, rays_turn=0.4, motes=6, mseed=34), fx=_heal_fx),
                    dict(root=(0, -0.1), lean=-0.07, head=(-0.3, -0.8), hf=(4.8, -4.5), wa_f=a0 + 0.1, opts=dict(flare=1, motes=6, mseed=35), fx=_heal_fx),
                    dict(root=(0, 0.2), lean=-0.04, head=(-0.2, -0.4), hf=(5.2, -1), wa_f=a0 + 0.06, opts=dict(flare=0.5), fx=_heal_fx),
                    dict(root=(0, 0.2), lean=-0.01, hf=(4, 3), wa_f=a0 + 0.02, fx=_heal_fx),
                    dict(root=(0, 0), wa_f=a0)])


# ------------------------------------------------------------ Frost Paladin (A, mace raised behind, heater shield)
def paladin_a():
    """the shield shoved forward as the flanged mace, already raised behind, comes over the top and down; the heavy
    plate makes every move short and solid"""
    a0 = -2.45; tip = add((15.5, 10.5), _dir(a0, 9.0))
    return Unit('paladin_a', D.paladin_a, dict(n=0.0, f=a0), weapon='hand_f', pivot='sh_f', tip=tip, hit=3, smear_w=7,
                stride=7.0, bob=0.5, walk_rise=0.9, foot_lift=(2.4, 2.4), walk_sep=0.8, skirt_hem=9.5, walk_lean=0.04, arm_swing=(0.3, 0.3), idle_wob_f=0.03, walk_wob_f=0.05,
                fall_set=let_go(dict(f=[((15, 43.0), -1.0), ((16, 46.4), -0.59)]), opts=[{}, {}, {}, {}, dict(shield_flat=True)]),
                attack=[
                    dict(root=(-1, 1.2), lean=-0.12, head=(-0.4, 0), hf=(-9, -5), wa_f=-2.8),
                    dict(root=(-1.5, 2), lean=-0.2, head=(-0.6, 0.3), hf=(-8, -3), wa_f=-3.1),
                    dict(root=(2, 1.5), lean=0.12, head=(0.3, 0), hf=(0, -10.5), wa_f=-1.4, hn=(8, 10), foot=(3, -1.5), smear='arc'),
                    dict(root=(4, 2), lean=0.3, head=(0.5, 0.3), hf=(10, -1), wa_f=0.35, hn=(8.5, 9.5), foot=(5, 0), smear='arc'),
                    dict(root=(4, 2.5), lean=0.32, head=(0.4, 0.6), hf=(9.5, 1.5), wa_f=0.75, hn=(8.5, 9.5), foot=(5, 0), fade='arc'),
                    dict(root=(3, 1.6), lean=0.22, head=(0.2, 0.3), hf=(7, 0), wa_f=0.3, hn=(8, 10), foot=(5, 0)),
                    dict(root=(1, 0.4), lean=0.07, hf=(-6, -7), wa_f=-1.9, foot=(2, -1)),
                    dict(root=(0, 0), wa_f=a0)])


# ------------------------------------------------------------ Sir Aldren, the last guard (boss, A: the greatsword planted before him)
GRIP_N, GRIP_F, SWORD_TIP = (29.6, 25.6), (30.4, 25.2), (30.2, 50.6)


def _topple(a, lift=0.0):
    """the planted greatsword falling over about its point (a: how far it has turned, + forward)"""
    c = add(SWORD_TIP, rot(sub(GRIP_N, SWORD_TIP), (0, 0), a)); return ((c[0], c[1] - lift), a)


ALDREN_FALL = [
    dict(root=(-1.2, -0.2), lean=-0.14, head=(-0.8, -0.8), hrot=-0.2, hn=(6.5, 4.2), da=-3.85),     # struck as he walks: the sword jolts on his shoulder
    dict(root=(-0.8, 1.0), lean=-0.02, head=(-0.3, 0.2), hn=(9.5, 6.5), da=-0.4),                       # he swings it down off his shoulder, point first
    dict(root=(-0.5, 2.5), lean=0.04, head=(0.3, 0.6), hrot=0.1, ha_n_abs=GRIP_N, ha_f_abs=GRIP_F),
    dict(root=(0.5, 6.5), lean=0.12, head=(0.5, 0.8), hrot=0.2, an_n=(-3, -0.5), ha_n_abs=GRIP_N, ha_f_abs=GRIP_F),
    dict(root=(0.8, 9.8), lean=0.2, head=(0.6, 1.0), hrot=0.3, an_n=(-5.5, 0), ha_n_abs=GRIP_N, ha_f_abs=GRIP_F, kneel=True),
    dict(root=(0.8, 10.2), lean=0.26, head=(0.8, 1.4), hrot=0.45, an_n=(-5.5, 0), ha_n_abs=GRIP_N, ha_f_abs=GRIP_F),
    dict(root=(0.8, 10.2), lean=0.28, head=(0.9, 1.6), hrot=0.5, an_n=(-5.5, 0), ha_n_abs=GRIP_N, ha_f_abs=GRIP_F),
    dict(root=(1, 10.5), lean=0.32, head=(1, 1.9), hrot=0.62, an_n=(-5.5, 0), ha_n_abs=(29.8, 26.4), ha_f_abs=(30.4, 26.2)),
    dict(root=(2.5, 11.5), lean=0.62, head=(1, 1.2), hrot=0.8, an_n=(-7, -0.5), an_f=(-2, 0), hn=(9, 6), hf=(7, 6)),
    dict(root=(4, 14), lean=1.15, head=(0.8, 0.6), hrot=1.0, an_n=(-9, -1.5), an_f=(-8, -1.5), hn=(9, 4), hf=(7, 4)),
    dict(root=(4.5, 17), lean=1.5, head=(0.6, 0.4), hrot=1.2, an_n=(-10, -2), an_f=(-15, -2.5), hn=(9, 2), hf=(7, 1.5), impact=True),
    dict(root=(4.5, 15.8), lean=1.42, head=(0.4, -0.8), hrot=1.1, an_n=(-10, -2.5), an_f=(-15, -3), hn=(9, 1.5), hf=(7, 1), settle=True),
    dict(root=(4.5, 17), lean=1.52, head=(0.8, 0.5), hrot=1.25, an_n=(-10, -2), an_f=(-15, -2.5), hn=(9.5, 2.5), hf=(7.5, 2))]


def aldren_a():
    """the attack starts and ends as he walks, the greatsword on his shoulder. A heavy swing: he coils, the blade down his
    back, then lunges and brings it over the top and down in one frame, the fuller blazing; its weight carries it on
    round toward us and low behind him, where he holds it a beat; he straightens and swings it up behind him onto his
    shoulder. Walks with it on his shoulder. Struck, he swings it down off his shoulder and plants it, dies kneeling on it, head bowed, the light going
    out of the blade, then topples, the sword falling beside him"""
    a0 = PI / 2; SHOULDER = (7.0, 5.6); B = dict(sword_behind=True)  # the walk's hand on the hilt, the blade on his shoulder (from the posed near shoulder)
    return Unit('aldren_a', D.aldren_a, dict(n=a0), follow=('ha_f', 'hand_n', GRIP_F), k=1.45, tip=SWORD_TIP, hit=3, smear_w=17, drape=0.45,
                flash_r=7, flash_ramp='glow_holy', smear_ramp='white', spark_spread=(-2.4, 0.6), stride=5.0, bob=0.6, walk_rise=1.2, foot_lift=(2.4, 2.4),
                walk_lean=0.05, arm_swing=(0.2, 0.2), idle_hold=True, head_px=True, idle_wob=0.0, walk_wob=0.02,
                walk_wa_n=-2.45, walk_hand_n=(-4, -3), fall=ALDREN_FALL,
                fall_set=[{}, {}] + [dict(drop_n=(GRIP_N, 0.0))] * 5 + [dict(drop_n=(GRIP_N, 0.0), opts=dict(lit=0.3)),
                          dict(drop_n=_topple(0.3), free=True, opts=dict(lit=0)), dict(drop_n=_topple(0.85), free=True, opts=dict(lit=0)),
                          dict(drop_n=_topple(PI / 2, 1.2), free=True, opts=dict(lit=0, sword_flat=True))] +
                         [dict(drop_n=_topple(PI / 2, 1.2), free=True, opts=dict(lit=0, sword_flat=True))] * 2,
                attack=[
                    dict(root=(0, -0.6), lean=0.05, hn=SHOULDER, wa=-2.45),                                    # as he walks: on his shoulder
                    dict(root=(-0.6, 1.0), lean=-0.03, head=(-0.2, 0.3), hn=(4, -1.5), wa=-2.8, foot=(1.5, -1.0), opts=B),      # sinks, lifts it off,
                    dict(root=(-1.6, 0.2), lean=-0.13, head=(-0.5, 0.1), hn=(-0.5, -3.5), wa=-3.35, foot=(4.5, -1.5), opts=B),   # cocks it back by his ear
                    dict(root=(6, 5.5), lean=0.48, head=(0.9, 0.9), hn=(11, 6.5), wa=0.4, foot=(9, 0), foot_n=(-2, 0),     # over the top
                         smear='sweep'),                                                                                     # and down: the hit
                    dict(root=(7, 6.5), lean=0.55, head=(1, 1.2), hn=(9, 9), wa=1.6, wl_n=0.45, foot=(9, 0), foot_n=(-2, 0),
                         smear='sweep', smear_front=True),                                                                   # on round, toward us
                    dict(root=(6.5, 6.8), lean=0.52, head=(0.9, 1.3), hn=(4, 10), wa=2.95, wl_n=0.85, foot=(9, 0), foot_n=(-2, 0),
                         fade='sweep'),                                                                                      # low behind him
                    dict(root=(6.3, 7.0), lean=0.52, head=(0.9, 1.3), hn=(4, 10), wa=3.0, wl_n=0.9, foot=(9, 0), foot_n=(-2, 0)),   # its weight
                    dict(root=(6, 6.4), lean=0.47, head=(0.8, 1.0), hn=(4, 9.5), wa=3.0, wl_n=0.9, foot=(9, 0), foot_n=(-2, 0)),    # holds him down
                    dict(root=(4, 4), lean=0.3, head=(0.5, 0.6), hn=(4, 3), wa=3.35, foot=(7, 0), foot_n=(-1, 0), opts=B),    # straightens, the
                    dict(root=(2, 1.8), lean=0.15, head=(0.2, 0.3), hn=(5, -1), wa=3.65, foot=(4, -1.5), opts=B),            # blade swung up
                    dict(root=(0.5, 0), lean=0.07, hn=(6.5, 3.5), wa=3.78, foot=(1, 0)),                                  # behind him
                    dict(root=(0, -0.6), lean=0.05, hn=SHOULDER, wa=-2.45)])                                    # ... onto his shoulder


# ------------------------------------------------------------ Huntmaster Brann (boss, A: wolf hood, boar spear)
def huntmaster_a():
    """coils back on the boar spear and drives it forward with his whole weight behind it, a long step in; the wolf hide
    flies. Drops the spear and falls on his face"""
    a0 = -0.12; tip = add((27, 26.5), _dir(a0, 21))
    return Unit('huntmaster_a', D.huntmaster_a, dict(n=a0), follow=('ha_f', 'hand_n', (31.5, 26.1)), slide=True, k=1.3, tip=tip, hit=3, drape=0.45,
                stride=6.0, walk_lean=0.04, idle_wob=0.02, walk_wob=0.03,
                fall_set=let_go(dict(n=[((32, 40.5), 0.08), ((34, 44.4), 0.12)])),
                attack=[
                    dict(root=(-3, 1.5), lean=0.1, head=(-0.4, 0), hn=(4, 11), wa=-0.15),
                    dict(root=(-4, 2.2), lean=0.02, head=(-0.7, 0.3), hn=(2.5, 10.5), wa=-0.17),
                    dict(root=(3, 1.2), lean=0.35, head=(0.4, 0), hn=(11, 9), wa=-0.12, foot=(6, -2)),
                    dict(root=(7, 1.8), lean=0.42, head=(0.7, 0.3), hn=(13, 7.5), wa=-0.1, foot=(9, 0)),
                    dict(root=(7, 2), lean=0.42, head=(0.5, 0.5), hn=(12.5, 8), wa=-0.1, foot=(9, 0)),
                    dict(root=(5, 1.5), lean=0.35, head=(0.2, 0.3), hn=(11, 9), wa=-0.11, foot=(9, 0)),
                    dict(root=(2, 0.6), lean=0.26, hn=(9, 10), wa=-0.12, foot=(4, -1)),
                    dict(root=(0, 0), wa=a0)])


UNITS = dict(recruit_a=recruit_a, torchbearer_a=torchbearer_a, warden_a=warden_a, ranger_b=ranger_b, sister_b=sister_b, paladin_a=paladin_a, aldren_a=aldren_a, huntmaster_a=huntmaster_a)
