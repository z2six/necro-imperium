"""Per-unit animation settings for Greywall's living (the owner's picks, all approved by review 20261202-1028), in the
format of scenes/anim_living_cfg.py (Frostgrave's): which hand holds what, where the weapon's point is, the attack
table, what the gear does as they fall. Designs: scenes/living_designs_grey.py, drawn facing right, flipped at the end."""
import math
import numpy as np
from scenes import living_designs_grey as D
from scenes.anim_units import Ctx, add, sub, rot, dist, FALL
from scenes.anim_living import LUnit as Unit, poses, emit_at, star, sparks
from scenes.anim_living_cfg import let_go, ring, gather, _dir, lerp_
import scenes.anim_units as AU
from scenes.living import LPAL, FL
from scenes import anim_projectiles_living as PJ

for k_, v_ in LPAL.items():                    # Greywall's ramps (wallgrey, crimson, plume ...) on the frames too
    AU.APAL.setdefault(k_, v_)

PI = math.pi


# ------------------------------------------------------------ Greywall Arbalester (A: aiming the steel arbalest)
XBOW_BOLT = (39.8, 18.9)                  # the loaded bolt's point in the still
XBOW_GEAR = (22.4, 19.6)                  # the cranequin's gear box on the stock, behind his hand


def _crank(t): return (XBOW_GEAR[0] + 3.0 * math.cos(t), XBOW_GEAR[1] + 3.0 * math.sin(t))


def xbow_a():
    """sights, holds his breath, shoots (the arbalest kicks up, the string snaps forward); tips it down to his hip,
    fits the cranequin and winds the string back to the nut in three turns of its handle, lays a new bolt and brings
    it up again. Drops it and falls"""
    a0 = -0.04; F0 = (30.5, 19.5); lo = dict(loaded=False)
    wind = lambda sp, t: dict(follow_pt=_crank(t), opts=dict(lo, span=sp, crank=_crank(t)))
    return Unit('xbow_a', D.xbow_a, dict(n=a0), follow=('ha_f', 'hand_n', F0), hit=3, ranged=True, projectile='xbow_bolt',
                emit=emit_at('hand_n', XBOW_BOLT), stride=7.0, bob=0.8, walk_lean=0.04, idle_wob=0.02, walk_wa_n=0.12,
                fall_set=let_go(dict(n=[((31, 38.5), 0.3), ((29, 42.4), 0.04)]), opts=[{}, {}, {}, dict(prod_k=0.6), dict(prod_k=0.3)]),
                attack=[
                    dict(root=(0.3, 0.3), lean=0.03, head=(0.3, 0.3), wa=-0.04),
                    dict(root=(0.5, 0.5), lean=0.05, head=(0.5, 0.6), wa=-0.05),
                    dict(root=(0.5, 0.6), lean=0.05, head=(0.5, 0.7), wa=-0.05),
                    dict(root=(-1, 0.3), lean=-0.05, head=(-0.4, 0.1), wa=-0.26, opts=dict(lo, span=0.0)),               # the loose
                    dict(root=(-0.6, 0.4), lean=-0.02, head=(-0.2, 0.2), wa=-0.12, opts=dict(lo, span=0.0)),
                    dict(root=(0, 1.2), lean=0.16, head=(0.4, 0.8), hn=(3.5, 8), wa=0.62, **wind(0.0, -1.6)),
                    dict(root=(0, 1.3), lean=0.16, head=(0.4, 0.9), hn=(3.8, 8), wa=0.6, **wind(0.35, 0.5)),
                    dict(root=(0, 1.3), lean=0.15, head=(0.4, 0.9), hn=(4, 8), wa=0.6, **wind(0.7, 2.6)),
                    dict(root=(0, 1.3), lean=0.14, head=(0.4, 0.9), hn=(4.2, 7.8), wa=0.58, **wind(1.0, 4.7)),
                    dict(root=(0, 1.1), lean=0.12, head=(0.3, 0.8), hn=(5, 7), wa=0.5, follow_pt=(31, 18.3), opts=dict(lo, span=1.0)),   # lays a bolt
                    dict(root=(0, 0.6), lean=0.06, head=(0.2, 0.4), hn=(6.5, 5.5), wa=0.25, follow_pt=(30.5, 18.8)),
                    dict(root=(0, 0), wa=a0)])


# ------------------------------------------------------------ Knight Initiate (A: sword raised high, the heater before him)
def _band(S, c, rx, ry, tilt, a0, a1, w, n=16, lead=1.0, ramp='white'):
    """a flat smear: the band a blade sweeps round a near-horizontal circle seen from the side (an ellipse, rx by ry,
    its front end tipped down by tilt), from angle a0 to a1; thin at the trailing end, full at the leading end"""
    ct, st = math.cos(tilt), math.sin(tilt)
    def at(a, k): x, y = math.cos(a) * rx * k, math.sin(a) * ry * k; return (c[0] + x * ct - y * st, c[1] + x * st + y * ct)
    outer, inner, mid = [], [], []
    for q in range(n + 1):
        t = q / n; a = a0 + (a1 - a0) * t; k = 1 - w * (0.15 + 0.85 * t ** 1.3) * lead / rx
        outer.append(at(a, 1.0)); inner.append(at(a, k)); mid.append(at(a, 1 - (1 - k) * 0.3))
    S.poly(outer + inner[::-1], ramp, 3, shade='grad', gdir=(0, 1), grange=(2, 4), jag=0.1, line=False)
    S.stroke(mid[n // 3:], [0.6 + 1.2 * (q / n) for q in range(n // 3, n + 1)], ramp, 5, **FL)


def _initiate_cut(u, P, A, B, F, i):
    """rev2: the cut goes round flat at chest height out at the dead; rev3 (review 20261202-1153): it is his far
    (sword, right) arm, so the smear is behind him; rev4 (review 20261202-1200): a forehand, from his right to his left,
    so the blade comes round on the far side of him (the top of the flat circle, away from us), never the near side"""
    PS = poses(u); Ph, Ah = PS[3]; tip = u.tip(Ph, Ah); sh = Ah['sh_f']
    c = (sh[0] - 1.0, tip[1] - 1.5); rx = tip[0] - c[0]; ry = 6.0; tl = 0.12
    if i == 2: _band(B, c, rx, ry, tl, -PI * 0.95, -PI * 0.5, 6, lead=0.7)
    if i == 3: _band(B, c, rx, ry, tl, -PI * 0.75, 0.0, 7)


def initiate_a():
    """eager (rev2, from review 20261202-1108: a mostly horizontal swing; rev4: a forehand, right to left): draws the
    sword back at his right side at chest height, the blade level, then swings it round flat on the far side of him
    with a step and out at the dead, the heater shoved forward; it carries on a little, and he raises it again. His head bobs as he walks
    (rev1). Drops sword and shield and falls"""
    a0f = -1.95; HF = (18.5, 12.5); tip = add(HF, _dir(a0f, 15.0)); K = lambda k: dict(blade_k=k)
    return Unit('initiate_a', D.initiate_a, dict(n=0.0, f=a0f), weapon='hand_f', pivot='sh_f', tip=tip, hit=3, smear_w=5,
                stride=8.0, bob=1.9, walk_rise=0.4, foot_lift=(2.4, 2.4), walk_lean=0.06, arm_swing=(0.3, 0.3), idle_wob_f=0.02, walk_wob_f=0.04,
                fall_set=let_go(dict(f=[((16, 32.0), -0.6), ((12, 46.2), -1.19)], n=[((32, 40.0), 0.3), ((33, 46.4), 0.0)]),   # the sword falls behind him
                                opts=[{}, {}, {}, dict(shield_flat=True)]),
                attack=[
                    dict(root=(-1, 0.8), lean=-0.08, head=(-0.3, 0.1), hf=(-6, 0), wa_f=-2.9, hn=(8.5, 10.5)),                     # back behind him,
                    dict(root=(-1.6, 1.2), lean=-0.14, head=(-0.5, 0.2), hf=(-7, 1), wa_f=-3.05, hn=(8, 10.5), foot=(2, -1)),     # the blade level
                    dict(root=(1.5, 1.2), lean=0.1, head=(0.2, 0.1), hf=(3, -1), wa_f=-1.45, hn=(10, 10), foot=(4, -1.5), opts=K(0.35),
                         fx=_initiate_cut),                                                                                          # round the far side
                    dict(root=(4.5, 2), lean=0.28, head=(0.5, 0.3), hf=(9.5, 1.5), wa_f=0.05, hn=(11, 10.5), foot=(6, 0), fx=_initiate_cut),   # out at the dead
                    dict(root=(4.6, 2.3), lean=0.3, head=(0.4, 0.5), hf=(8, 3), wa_f=0.45, hn=(11.5, 10), foot=(6, 0), opts=K(0.8)),                     # on round
                    dict(root=(4, 2.1), lean=0.27, head=(0.3, 0.4), hf=(7.5, 3.5), wa_f=0.5, hn=(11, 10), foot=(6, 0), opts=K(0.8)),
                    dict(root=(1.4, 0.6), lean=0.1, hf=(-2, -5), wa_f=-1.6, hn=(10, 11), foot=(2, -1)),
                    dict(root=(0, 0), wa_f=a0f)])


# ------------------------------------------------------------ Pavise Pikeman (B: the pike sloped, the pavise on his back)
def pikeman_b():
    """levels the pike and draws it back, then steps and drives it straight out at the dead, its long reach well ahead
    of him; holds, pulls it back and slopes it again. Drops the pike and falls"""
    a0 = -1.05; HN = (26.5, 33.5); tip = add(HN, _dir(a0, 32.0))
    return Unit('pikeman_b', D.pikeman_b, dict(n=a0), follow=('ha_f', 'hand_n', (27.8, 31.3)), slide=True, tip=tip, hit=3,
                stride=7.5, bob=0.9, walk_lean=0.04, arm_swing=(0.3, 0.3), idle_wob=0.02, walk_wob=0.03, drape=0.5,
                fall_set=let_go(dict(n=[((29, 46.0), 0.6), ((31, 54.0), 1.03)])),
                attack=[
                    dict(root=(-0.5, 0.6), lean=-0.02, head=(-0.1, 0.1), hn=(6, 7.5), wa=-0.55),
                    dict(root=(-1.5, 1.2), lean=-0.08, head=(-0.3, 0.2), hn=(2.5, 7), wa=-0.08),
                    dict(root=(-2, 1.6), lean=-0.12, head=(-0.5, 0.3), hn=(0.5, 7), wa=-0.05, foot=(2, -1)),
                    dict(root=(5, 2), lean=0.3, head=(0.6, 0.4), hn=(12, 6), wa=0.02, foot=(7, 0)),                         # the thrust
                    dict(root=(5.4, 2.4), lean=0.33, head=(0.5, 0.6), hn=(12.5, 6), wa=0.03, foot=(7, 0)),
                    dict(root=(5, 2.4), lean=0.3, head=(0.4, 0.6), hn=(12, 6.2), wa=0.03, foot=(7, 0)),
                    dict(root=(2, 1.2), lean=0.1, head=(0.2, 0.3), hn=(5, 7.5), wa=-0.05, foot=(3, -1)),
                    dict(root=(0.6, 0.4), lean=0.04, hn=(6, 7.5), wa=-0.5, foot=(1, 0)),
                    dict(root=(0, 0), wa=a0)])


# ------------------------------------------------------------ Heavy Footman (A: blackened plate, the greatsword low)
def heavy_a():
    """slow and heavy: hauls the greatsword up over his shoulder, the blade behind him, and brings it round and down
    in one great sweep with a step, its weight carrying it on low toward us; holds, then lifts it back to his guard.
    Drops it and falls"""
    a0 = 0.42; HN = (27, 33.5); tip = add(HN, _dir(a0, 19.0)); B = dict(behind=True)
    return Unit('heavy_a', D.heavy_a, dict(n=a0), follow=('ha_f', 'hand_n', (30, 32.5)), tip=tip, hit=3, smear_w=9,
                stride=6.0, bob=0.5, walk_rise=0.8, foot_lift=(2.2, 2.2), walk_lean=0.03, arm_swing=(0.2, 0.2), idle_wob=0.02, walk_wob=0.03,
                fall_set=let_go(dict(n=[((31, 42.0), 0.0), ((32, 47.6), -0.38)])),
                attack=[
                    dict(root=(-0.6, 0.8), lean=-0.04, head=(-0.2, 0.2), hn=(6, 8), wa=-0.6),
                    dict(root=(-1.4, 1.0), lean=-0.12, head=(-0.5, 0.2), hn=(2, -4), wa=-2.6, opts=B),                   # over the shoulder
                    dict(root=(-2, 1.4), lean=-0.18, head=(-0.6, 0.3), hn=(-1, -5), wa=-3.0, foot=(3, -1.5), opts=B),
                    dict(root=(5, 3), lean=0.36, head=(0.7, 0.6), hn=(12, 6), wa=0.25, foot=(7, 0), smear='sweep', smear_front=True),
                    dict(root=(5.6, 3.6), lean=0.42, head=(0.7, 0.8), hn=(10, 10), wa=0.62, foot=(7, 0), fade='sweep'),
                    dict(root=(5.4, 3.8), lean=0.42, head=(0.7, 0.8), hn=(9, 10.5), wa=0.72, foot=(7, 0)),
                    dict(root=(5.3, 3.8), lean=0.41, head=(0.7, 0.8), hn=(9, 10.5), wa=0.72, foot=(7, 0)),
                    dict(root=(3, 2), lean=0.2, head=(0.4, 0.4), hn=(8, 11), wa=0.55, foot=(4, -1)),
                    dict(root=(1, 0.6), lean=0.06, hn=(8.5, 13), wa=0.45, foot=(1, 0)),
                    dict(root=(0, 0), wa=a0)])


# ------------------------------------------------------------ Templar Novice (B: the round sun shield, the sword levelled)
def templar_b():
    """cocks the sword back by his ear behind the sun shield, then cuts over the top and down with a step, the shield
    shoved forward; holds, then levels the sword over the rim again. Drops sword and shield and falls"""
    a0 = -0.42; HN = (28.5, 19.5); tip = add(HN, _dir(a0, 14.0)); B = dict(behind=True)
    return Unit('templar_b', D.templar_b, dict(n=a0, f=0.0), tip=tip, hit=3, smear_w=5,
                stride=7.5, bob=0.8, walk_rise=0.5, foot_lift=(2.2, 2.2), walk_lean=0.05, arm_swing=(0.3, 0.3), idle_wob=0.02, walk_wob=0.03,
                fall_set=let_go(dict(n=[((32, 38.0), 0.6), ((34, 45.6), 0.42)], f=[((40, 40.0), 0.3), ((50, 46.6), 0.0)]),
                                opts=[{}, {}, {}, dict(shield_flat=True)]),
                attack=[
                    dict(root=(-0.5, 0.6), lean=-0.05, head=(-0.2, 0.1), hn=(6, -4), wa=-1.4, hf=(6.5, 10)),
                    dict(root=(-1.4, 1.2), lean=-0.14, head=(-0.5, 0.2), hn=(1.5, -7), wa=-2.7, hf=(7, 9.5), opts=B),      # by his ear
                    dict(root=(-1.8, 1.5), lean=-0.17, head=(-0.6, 0.3), hn=(0.5, -7.5), wa=-2.95, hf=(7, 9), foot=(3, -1.5), opts=B),
                    dict(root=(4.5, 2), lean=0.3, head=(0.6, 0.3), hn=(12, 4), wa=0.2, hf=(10, 8), foot=(6, 0), smear='arc', smear_front=True),
                    dict(root=(4.8, 2.4), lean=0.33, head=(0.5, 0.6), hn=(11, 6.8), wa=0.7, hf=(10, 8), foot=(6, 0), fade='arc'),
                    dict(root=(4.5, 2.4), lean=0.31, head=(0.4, 0.6), hn=(10.6, 7.4), wa=0.75, hf=(9.5, 8.5), foot=(6, 0)),
                    dict(root=(2, 1), lean=0.12, head=(0.2, 0.3), hn=(10, 4), wa=0.1, hf=(7, 10), foot=(3, -1)),
                    dict(root=(0.6, 0.3), lean=0.04, hn=(10, 2), wa=-0.35, hf=(6, 11), foot=(1, 0)),
                    dict(root=(0, 0), wa=a0)])


# ------------------------------------------------------------ Banner Captain (B: the banner on his back, the falchion low)
def captain_b():
    """cocks the heavy falchion back behind his head and chops it over the top and down with a step, his free hand
    pulling back to drive the blow; holds, then flings the hand forward again to send his men on. Drops the falchion
    and falls, the banner going down with him"""
    a0 = 0.32; HN = (27, 39.5); tip = add(HN, _dir(a0, 17.0)); B = dict(behind=True)
    return Unit('captain_b', D.captain_b, dict(n=a0), tip=tip, hit=3, smear_w=6,
                stride=7.0, bob=0.8, walk_rise=0.5, foot_lift=(2.2, 2.2), walk_lean=0.04, arm_swing=(0.3, 0.3), idle_wob=0.02, walk_wob=0.03, drape=0.5,
                fall_set=let_go(dict(n=[((33, 48.0), 0.4), ((35, 56.6), 0.0)]),
                                opts=[{}, {}, {}, dict(banner_tilt=0.2), dict(banner_tilt=0.45), dict(banner_tilt=0.75)]),     # the pole on his back comes down with him
                attack=[
                    dict(root=(-0.5, 0.6), lean=-0.04, head=(-0.2, 0.1), hn=(6, 2), wa=-1.2, hf=(6, -6)),
                    dict(root=(-1.4, 1.2), lean=-0.12, head=(-0.4, 0.2), hn=(1.5, -6.5), wa=-2.55, hf=(7, -2), opts=B),
                    dict(root=(-1.8, 1.6), lean=-0.16, head=(-0.5, 0.3), hn=(0, -7), wa=-2.75, hf=(8, -1), foot=(3, -1.5), opts=B),
                    dict(root=(4.5, 2.2), lean=0.3, head=(0.6, 0.4), hn=(12.5, 5), wa=0.35, hf=(-2, 4), foot=(6, 0), smear='arc', smear_front=True),
                    dict(root=(4.8, 2.6), lean=0.33, head=(0.5, 0.6), hn=(10.6, 8.8), wa=0.85, hf=(-3, 5), foot=(6, 0), fade='arc'),
                    dict(root=(4.5, 2.6), lean=0.31, head=(0.4, 0.6), hn=(10.2, 9.3), wa=0.9, hf=(-2, 5), foot=(6, 0)),
                    dict(root=(2, 1), lean=0.12, head=(0.2, 0.3), hn=(9, 8), wa=0.5, hf=(3, -3), foot=(3, -1)),
                    dict(root=(0.6, 0.3), lean=0.04, hn=(8.8, 9), wa=0.35, hf=(7, -7), foot=(1, 0)),
                    dict(root=(0, 0), wa=a0)])


# ------------------------------------------------------------ Siege Sapper (B rev1: the bomb thrower)
SAPPER_BOMB = (14.9, 8.6)                 # the bomb in his raised hand in the still


def _sapper_death_fx(u, P, A, B, F, i):
    """rev2 (review 20261202-1108): the bomb he drops hits the ground and goes off, leaving a scorch and smoke"""
    if i < 4: return
    c = Ctx(u).live('hand_n', {}, P, A)(*SAPPER_BOMB); g = u.G - 0.6
    F.ellipse((c[0], g), 5.5, 1.0, 'soot', 1, **FL)                                                      # the scorch
    PJ.draw_burst(F, c[0], c[1], (0, 1, 3, 6)[min(i - 4, 3)], ground=g)


def sapper_b():
    """rev1 (review 20261202-1055: a ranged unit that throws bombs): cocks the lit bomb further back, the slow-match
    hand pointing at the dead, and hurls it overhand with a step (it leaves his hand on the hit frame and arcs over);
    takes a new bomb from the satchel at his hip, lights its fuse on the slow match and raises it again. Drops the
    bomb, whose fuse sputters out, and falls"""
    H = 3; no = dict(bomb=False)
    def emit(u):                                                       # where the bomb leaves his hand
        Ph, Ah = poses(u)[H]; return Ctx(u).live('hand_n', {}, Ph, Ah)(*SAPPER_BOMB)
    return Unit('sapper_b', D.sapper_b, dict(n=0.0), hit=H, ranged=True, projectile='sapper_bomb', emit=emit,
                stride=8.0, bob=1.2, walk_rise=0.4, foot_lift=(2.6, 2.6), walk_lean=0.08, arm_swing=(0.1, 0.6), idle_wob=0.02, walk_wob=0.03,
                fall_set=let_go(dict(n=[((15, 28.0), 0.0), ((11, 46.4), 0.0)]),                          # it drops from his raised hand behind him ...
                                opts=[{}, {}, {}, {}, dict(bomb=False)]),                                     # ... and goes off
                death_fx=_sapper_death_fx,
                attack=[
                    dict(root=(-0.6, 0.4), lean=0.06, head=(-0.2, 0), hn=(-5.5, -6.5), hf=(8, 3)),                    # cocks it back,
                    dict(root=(-1.4, 0.8), lean=-0.06, head=(-0.4, 0.1), hn=(-6.5, -4.5), hf=(8.5, 0.5), foot=(2, -1)),   # the match hand
                    dict(root=(-1.6, 1.0), lean=-0.1, head=(-0.5, 0.1), hn=(-6.5, -4), hf=(8.5, 0), foot=(2, -1)),      # aiming
                    dict(root=(3, 1.5), lean=0.3, head=(0.5, 0.3), hn=(9.4, -3.8), hf=(1, 8), foot=(5, 0), opts=no),       # the throw
                    dict(root=(3.4, 1.8), lean=0.33, head=(0.5, 0.4), hn=(9, 4), hf=(0, 8.5), foot=(5, 0), opts=no),
                    dict(root=(2, 1.2), lean=0.2, head=(0.3, 0.3), hn=(3, 9.6), hf=(4, 9), foot=(3, -1), opts=no),      # into the satchel
                    dict(root=(1, 0.8), lean=0.15, head=(0.2, 0.4), hn=(2.8, 9.8), hf=(5, 8.5), opts=dict(fuse=0.0)),     # a new bomb
                    dict(root=(0.5, 0.4), lean=0.12, head=(0.3, 0.6), hn=(5, 6), wa=1.3, hf=(4.9, 4.6), opts=dict(fuse=0.0)),   # its fuse to the match
                    dict(root=(0.3, 0.2), lean=0.1, head=(0.3, 0.5), hn=(5, 5.6), wa=1.25, hf=(4.9, 4.4), opts=dict(fuse=0.6)), # lit
                    dict(root=(0.1, 0.1), lean=0.03, hn=(1, -5), hf=(5, 6)),
                    dict(root=(0, 0))])


# ------------------------------------------------------------ The Sunlit Exorcist (mid boss, B: the blindfolded exorcist, noon in the palm)
EXO_LIGHT = (32.1, 20.5)                  # the disc of light in her palm in the still


def _exo_fx(u, P, A, B, F, i):
    """light gathers to her palm as she draws it in, bursts as she thrusts it at the dead (the light flies), and a
    ring spreads from it"""
    c = Ctx(u).live('hand_n', {}, P, A)(*EXO_LIGHT); H = u.cfg['hit']
    if i < H: gather(F, c, (i + 1) / H, 470 + i, n=9, R=12)
    if i == H: star(F, c, r=7, ramp='glow_holy', core='glow_holy'); ring(F, c, 7, 3)
    if i == H + 1: ring(F, c, 10, 2, skip=2)
    if H < i <= H + 3: sparks(F, c, i - H - 1, (5, 3, 2)[i - H - 1], 480 + i, ramp='glow_holy', spread=(-2.8, -0.3), dist0=4, rise=1.2)


def exorcist_b():
    """draws the blazing palm in to her breast as the light gathers, then thrusts it at the dead: the noon light flies
    from her hand. Sinks, the light in her palm dying, and falls; the book stays chained at her belt"""
    L = lambda k: dict(lit=k)
    return Unit('exorcist_b', D.exorcist_b, dict(n=0.0), k=1.3, head_px=True, hit=3, ranged=True, projectile='exorcist_light',
                emit=emit_at('hand_n', EXO_LIGHT), stride=5.5, bob=0.6, walk_rise=0.6, foot_lift=(2.0, 2.0), walk_lean=0.03,
                arm_swing=(0.0, 0.4), idle_wob=0.02, walk_wob=0.03, drape=0.5, skirt_robe=True, skirt_hem=18.3, skirt_push=1.0,
                fall_set=let_go({}, opts=[{}, L(0.6), L(0.3), L(0.0)]),
                attack=[
                    dict(root=(-0.3, 0.3), lean=-0.03, head=(-0.1, -0.1), hn=(9, -5), opts=L(1.1), fx=_exo_fx),
                    dict(root=(-0.8, 0.5), lean=-0.08, head=(-0.3, -0.2), hn=(6, -3.5), opts=L(1.25), fx=_exo_fx),
                    dict(root=(-1, 0.6), lean=-0.1, head=(-0.4, -0.3), hn=(5, -2.5), opts=L(1.4), fx=_exo_fx),
                    dict(root=(2, 0.6), lean=0.12, head=(0.4, 0), hn=(14, -3.5), opts=L(1.0), fx=_exo_fx),              # the thrust
                    dict(root=(2.2, 0.8), lean=0.14, head=(0.4, 0.1), hn=(14, -3), opts=L(0.7), fx=_exo_fx),
                    dict(root=(1.4, 0.6), lean=0.08, head=(0.2, 0.1), hn=(13, -4), opts=L(0.8), fx=_exo_fx),
                    dict(root=(0.5, 0.3), lean=0.03, hn=(12.5, -4.8), opts=L(0.9), fx=_exo_fx),
                    dict(root=(0, 0))])


# ------------------------------------------------------------ Iron Marshal Hadrik (region boss, A: the warhammer on his shoulder)
def hadrik_a():
    """the attack starts and ends with the warhammer on his shoulder: he sinks, cocks it back behind his head, then
    lunges and brings it over the top and down into the ground before him in one frame; its weight holds him down a
    beat; he heaves it back up onto his shoulder. Drops it and falls"""
    a0 = -2.25; HN = (29.5, 26); tip = add(HN, _dir(a0, 21.0)); B = dict(behind=True)
    return Unit('hadrik_a', D.hadrik_a, dict(n=a0), follow=('ha_f', 'hand_n', (31.5, 27)), k=1.45, head_px=True, tip=tip, hit=3, smear_w=8,
                flash_r=6, spark_spread=(-2.6, -0.4), stride=5.0, bob=0.6, walk_rise=1.0, foot_lift=(2.4, 2.4), walk_lean=0.04,
                arm_swing=(0.2, 0.2), idle_wob=0.0, walk_wob=0.02, drape=0.45,
                fall_set=let_go(dict(n=[((33, 40.0), 1.0), ((33, 50.0), 2.22)])),
                attack=[
                    dict(root=(-0.6, 1.0), lean=-0.03, head=(-0.2, 0.3), hn=(6, -1), wa=-2.6, foot=(1.5, -1)),
                    dict(root=(-1.6, 0.4), lean=-0.13, head=(-0.5, 0.1), hn=(1, -4), wa=-3.0, foot=(4.5, -1.5), opts=B),       # cocked back
                    dict(root=(-1.8, 0.6), lean=-0.16, head=(-0.6, 0.2), hn=(-0.5, -5), wa=-3.15, foot=(5, -1.5), opts=B),
                    dict(root=(6, 5), lean=0.45, head=(0.9, 0.9), hn=(12.6, 8.8), wa=0.8, foot=(9, 0), foot_n=(-2, 0),           # into the ground
                         smear='sweep', smear_front=True),
                    dict(root=(6.5, 6), lean=0.5, head=(1, 1.1), hn=(12.2, 9.6), wa=0.85, foot=(9, 0), foot_n=(-2, 0), fade='sweep'),
                    dict(root=(6.4, 6.2), lean=0.5, head=(1, 1.2), hn=(12.2, 9.6), wa=0.85, foot=(9, 0), foot_n=(-2, 0)),
                    dict(root=(6.2, 6.0), lean=0.48, head=(0.9, 1.1), hn=(12.2, 9.5), wa=0.85, foot=(9, 0), foot_n=(-2, 0)),
                    dict(root=(4, 4), lean=0.3, head=(0.5, 0.6), hn=(8, 5), wa=0.3, foot=(7, 0), foot_n=(-1, 0)),             # heaves it up
                    dict(root=(2, 1.6), lean=0.15, head=(0.2, 0.3), hn=(6, 0), wa=-1.0, foot=(4, -1.5)),
                    dict(root=(0.5, 0), lean=0.05, hn=(8.5, 1.5), wa=-2.0, foot=(1, 0)),
                    dict(root=(0, 0), wa=a0)])


UNITS = dict(xbow_a=xbow_a, initiate_a=initiate_a, pikeman_b=pikeman_b, heavy_a=heavy_a, templar_b=templar_b, captain_b=captain_b,
             sapper_b=sapper_b, exorcist_b=exorcist_b, hadrik_a=hadrik_a)
SPRITE = dict(xbow_a='xbow', initiate_a='initiate', pikeman_b='pavise', heavy_a='heavy', templar_b='templar', captain_b='captain',
              sapper_b='sapper', exorcist_b='exorcist', hadrik_a='hadrik')
NAME = dict(xbow_a='Greywall arbalester', initiate_a='Knight initiate', pikeman_b='Pavise pikeman', heavy_a='Heavy footman',
            templar_b='Templar novice', captain_b='Banner captain', sapper_b='Siege sapper', exorcist_b='The Sunlit Exorcist',
            hadrik_a='Iron Marshal Hadrik')
NOTES = dict(
    xbow_a=dict(idle='aiming the arbalest over his line', attack='shoots (the arbalest kicks, the string snaps), winds the string back with the cranequin and lays a new bolt',
                death='drops the arbalest and falls on his face'),
    initiate_a=dict(idle='sword raised high, the heater before him', attack='rears back and brings the sword over the top and down with a step, the shield shoved forward',
                    death='drops sword and shield and falls on his face'),
    pikeman_b=dict(idle='the pike sloped, the pavise on his back', attack='levels the pike, draws it back and drives it straight out with a step',
                   death='drops the pike and falls on his face'),
    heavy_a=dict(idle='the greatsword held low and across', attack='hauls the greatsword over his shoulder and sweeps it round and down with a step',
                 death='drops the greatsword and falls on his face'),
    templar_b=dict(idle='behind the sun shield, the sword levelled over its rim', attack='cocks the sword by his ear and cuts over the top and down, the shield shoved forward',
                   death='drops sword and shield and falls on his face'),
    captain_b=dict(idle='the banner on his back, the falchion low, his hand flung forward', attack='cocks the falchion back and chops over the top and down, his free hand pulling back',
                   death='drops the falchion and falls on his face, the banner with him'),
    sapper_b=dict(idle='a lit bomb raised behind his head, the fuse fizzing', attack='hurls the bomb overhand (it arcs over and bursts), takes a new one from his satchel and lights it on his slow match',
                  death='drops the bomb, whose fuse sputters out, and falls on his face'),
    exorcist_b=dict(idle='the blazing palm raised at the dead', attack='draws the palm in as light gathers, then thrusts it out: the noon light flies',
                    death='sinks, the light in her palm dying, and falls'),
    hadrik_a=dict(idle='the warhammer on his shoulder', attack='cocks the hammer back and brings it over the top and down into the ground; heaves it back up',
                  death='drops the warhammer and falls on his face'))
