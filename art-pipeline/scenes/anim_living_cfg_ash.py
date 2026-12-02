"""Per-unit animation settings for the Ashen Hamlet's living (the owner's picks from review 20261201-2033), in the
format of scenes/anim_living_cfg.py (Frostgrave's): which hand holds what, where the weapon's point is, the attack
table, what the gear does as they fall. Designs: scenes/living_designs_ash.py, drawn facing right, flipped at the end."""
import math
import numpy as np
from scenes import living_designs_ash as D
from scenes.anim_units import Ctx, add, sub, rot, dist, FALL
from scenes.anim_living import LUnit as Unit, poses, emit_at, star, sparks
from scenes.anim_living_cfg import let_go, ring, gather, _dir, lerp_
import scenes.anim_units as AU
from scenes.living import LPAL
from scenes.necro3 import FL

for k_, v_ in LPAL.items():                    # the hamlet's ramps (russet, ochre, soot, brew ...) on the frames too
    AU.APAL.setdefault(k_, v_)

PI = math.pi


# ------------------------------------------------------------ Torch Farmer (A: torch thrust forward, sickle raised behind)
def farmer_a():
    """pulls the torch in and rears back with the sickle, then lunges with a step: the torch thrust at the dead's face,
    its flame streaming back, as the sickle hooks over the top and down into them; holds, then backs off. The flame
    stays alive through it (ft_rate). Drops both and falls on his face"""
    a0n, a0f = -0.75, -2.1; HF = (19, 13.5)
    tip = add(add(HF, _dir(a0f, 4.5)), _dir(a0f + 1.2, 3.6))          # the sickle's hooked point
    return Unit('farmer_a', D.farmer_a, dict(n=a0n, f=a0f), weapon='hand_f', pivot='sh_f', tip=tip, hit=3, smear_w=5,
                stride=8.5, arm_swing=(0.6, 0.5), walk_flame_lean=-0.4, ft_rate=0.25,
                fall_set=let_go(dict(n=[((32, 44.5), 0.6), ((36, 47.4), 1.25)], f=[((24, 46.5), -0.4), ((25, 47.6), -0.15)]),
                                fire=[1, 1, 1, 0.9, 0.7, 0.45, 0.2, 0.0]),
                attack=[
                    dict(root=(-1, 0.6), lean=-0.06, head=(-0.3, 0), hn=(9, 7), wa=-0.6, hf=(-5.5, -8.2), wa_f=-2.5, flame_lean=-0.2),
                    dict(root=(-2, 1.4), lean=-0.16, head=(-0.6, 0.2), hn=(7, 8), wa=-0.4, hf=(-6.4, -7.4), wa_f=-2.95, flame_lean=0.2),
                    dict(root=(-2.3, 1.8), lean=-0.19, head=(-0.7, 0.4), hn=(6.5, 8.5), wa=-0.35, hf=(-6.8, -7.0), wa_f=-3.1, flame_lean=0.3),
                    dict(root=(5, 2.2), lean=0.32, head=(0.6, 0.4), hn=(13.5, 5), wa=-0.25, hf=(9.6, 2), wa_f=0.3, foot=(6, 0), smear='arc', flame_lean=-1.1),
                    dict(root=(5.4, 2.6), lean=0.35, head=(0.4, 0.6), hn=(13.2, 5.4), wa=-0.3, hf=(8.8, 4.2), wa_f=0.8, foot=(6, 0), fade='arc', flame_lean=-0.7),
                    dict(root=(5, 2.6), lean=0.34, head=(0.4, 0.6), hn=(12.6, 6), wa=-0.4, hf=(8.8, 4.2), wa_f=0.85, foot=(6, 0), flame_lean=-0.3),
                    dict(root=(2.5, 1.2), lean=0.14, head=(0.2, 0.3), hn=(10.5, 6.8), wa=-0.55, hf=(2, 5), wa_f=1.6, foot=(3, -1), flame_lean=0.2),
                    dict(root=(0.8, 0.3), lean=0.04, hn=(9.5, 7), wa=-0.65, hf=(-4, -7), wa_f=-2.3, foot=(1, 0), flame_lean=0.1),
                    dict(root=(0, 0), wa=a0n, wa_f=a0f)])



# ------------------------------------------------------------ Village Guard (B: the older guard, mace hanging easy, buckler out)
def vguard_b():
    """an old hand: swings the mace back and up behind his head in one easy motion while the buckler comes up, then
    brings it over the top and down with his weight behind it, a short step in; lets it hang again. Drops the mace and
    the buckler and falls on his face"""
    a0n = 1.75; HN = (21.5, 37.5); tip = add(HN, _dir(a0n, 8.5))
    return Unit('vguard_b', D.vguard_b, dict(n=a0n, f=0.0), tip=tip, hit=3, smear_w=5, stride=7.5, bob=0.9, walk_lean=0.03,
                arm_swing=(1.4, 0.4), idle_wob=0.05,
                fall_set=let_go(dict(n=[((30, 44.5), -1.2), ((33, 46.6), -1.75)], f=[((31, 42.5), 0.4), ((32, 45.0), 0.9)]),
                                opts=[{}, {}, {}, dict(skirt_k=0.6), dict(skirt_k=0.35)]),     # the tunic's skirt lies along his thighs, never a cushion under him
                attack=[
                    dict(root=(-0.5, 0.5), lean=-0.05, head=(-0.2, 0), hn=(-3, 16.5), wa=2.35, hf=(8.6, 7.8)),
                    dict(root=(-1.5, 1.2), lean=-0.14, head=(-0.5, 0.2), hn=(-6, -12.5), wa=-2.35, hf=(9.6, 6.2)),
                    dict(root=(-2, 1.6), lean=-0.18, head=(-0.6, 0.4), hn=(-4.5, -15), wa=-2.8, hf=(10, 5.6)),
                    dict(root=(4, 2), lean=0.3, head=(0.5, 0.3), hn=(13, 9), wa=0.55, hf=(10.5, 7), foot=(5, 0), smear='arc'),
                    dict(root=(4.4, 2.4), lean=0.33, head=(0.4, 0.6), hn=(12, 11.5), wa=0.95, hf=(10.5, 7.5), foot=(5, 0), fade='arc'),
                    dict(root=(4.2, 2.4), lean=0.32, head=(0.4, 0.6), hn=(12, 11.5), wa=1.0, hf=(10.2, 7.8), foot=(5, 0)),
                    dict(root=(1.8, 0.8), lean=0.12, head=(0.2, 0.2), hn=(7, 16), wa=1.45, hf=(9, 8.2), foot=(2, -0.5)),
                    dict(root=(0, 0), wa=a0n)])



# ------------------------------------------------------------ Archer Scout (A: crouched, loosing on the run)
SCOUT_CHEEK = (23.0, 14.8)                # rev1: she draws to her cheek (the still over-draws past her ear)


def _scout_hand(P):
    """the near hand on the string, wherever the string is drawn to (opts pull: 0 at rest, nocked .. 1 full draw)"""
    return D.scout_string(P.get('opts', {}).get('pull', 0.0), SCOUT_CHEEK)


def scout_a():
    """walks and waits with an arrow nocked and the string at rest (rev1: never drawn while she is not shooting). Raises
    the bow and draws to the cheek, holds, looses: the string snaps forward and the drawing hand flies back; reaches down
    to the quiver at her hip, draws a new arrow and nocks it. The string and the arrow are in front of her. Drops the
    bow and falls"""
    TIP = (36.0, 16.8); dr = lambda k, **o: dict(pull=k, arrow=True, **o)
    return Unit('scout_a', D.scout_a, dict(f=0.0), follow=('ha_n', 'hand_f', _scout_hand), hit=4, ranged=True, projectile='scout_arrow',
                emit=emit_at('hand_f', TIP), stride=9.0, walk_lean=0.06, idle_wob_f=0.015, drape=0.45, arm_swing=(0.2, 0.3), bob=1.0,
                arm_len=dict(n=(7.4, 7.0)), opts=dict(arrow=True, pull=0.0, draw_to=SCOUT_CHEEK), rest=dict(hand_f=(0, 1.5), wa_f=0.1, opts=dict(arrow=True, pull=0.0)),
                walk_hand_f=(0, 1.5), walk_wa_f=0.1,
                fall_set=let_go(dict(f=[((34, 40.5), 0.5), ((35, 43.0), 1.3)]), opts=[dict(arrow=False, pull=0.0)]),
                attack=[
                    dict(root=(0, 0.2), lean=0.0, head=(0, 0.1), hf_off=(0, 1.5), wa_f=0.1, opts=dr(0.0)),
                    dict(root=(-0.2, 0.2), lean=-0.01, head=(-0.1, 0.1), hf_off=(0, 0.5), wa_f=0.03, opts=dr(0.4)),
                    dict(root=(-0.4, 0.3), lean=-0.02, head=(-0.2, 0.2), wa_f=0.0, opts=dr(0.85)),
                    dict(root=(-0.5, 0.3), lean=-0.03, head=(-0.2, 0.2), wa_f=-0.01, opts=dr(1.04)),
                    dict(root=(-0.9, 0.2), lean=-0.06, head=(-0.3, 0), wa_f=-0.07, free=True, hn=(-6.0, -1.0), opts=dict(pull=-0.06, arrow=False)),
                    dict(root=(-0.6, 0.3), lean=-0.03, head=(-0.2, 0.1), wa_f=-0.03, free=True, hn=(-6.5, 1.5), opts=dict(pull=0.0, arrow=False)),
                    dict(root=(-0.2, 0.6), lean=0.02, head=(-0.3, 0.3), wa_f=0.04, free=True, hn=(-4.6, 10.0), hf_off=(0, 1.0), opts=dict(pull=0.0, arrow=False)),
                    dict(root=(0, 0.5), lean=0.03, head=(-0.1, 0.2), wa_f=0.06, free=True, hn=(-1.0, 6.0), hf_off=(0, 1.5), opts=dict(pull=0.0, arrow=False, hand_arrow=True)),
                    dict(root=(0.2, 0.3), lean=0.02, head=(0.1, 0.1), wa_f=0.08, free=True, hn=(10.0, 1.0), hf_off=(0, 1.5), opts=dict(pull=0.0, arrow=False, hand_arrow=True)),
                    dict(root=(0, 0), hf_off=(0, 1.5), wa_f=0.1, opts=dr(0.0))])


# ------------------------------------------------------------ Plague Hunter (B: the pike with a cage of burning coals)
def plague_b():
    """lowers the pike and drives the cage of coals down into the dead with a step, the fire bursting and sparks
    flying; pulls it back and raises it again. The flame always rises straight up from the coals. Drops the pike, whose
    coals die down, and falls"""
    a0 = -1.2; HN = (27.5, 33.5); COALS = add(HN, _dir(a0, 21.0))
    return Unit('plague_b', D.plague_b, dict(n=a0), follow=('ha_f', 'hand_n', (30.6, 25.4)), slide=True, tip=COALS, hit=3,
                flash_ramp='glow_fire', flash_r=5, flash_off=(0, -1), spark_spread=(-2.6, -0.4), stride=7.0, bob=0.9, walk_lean=0.04,
                arm_swing=(0.3, 0.3), idle_wob=0.02, walk_wob=0.03, drape=0.5,
                fall_set=let_go(dict(n=[((30, 50.5), 0.7), ((33, 54.6), 1.25)]), fire=[1, 1, 1, 0.85, 0.65, 0.45, 0.3, 0.2]),
                attack=[
                    dict(root=(-1, 0.5), lean=-0.06, head=(-0.3, 0), hn=(7.5, 8), wa=-1.3, flame_lean=0.2),
                    dict(root=(-1.5, 1), lean=-0.1, head=(-0.5, 0.2), hn=(7, 9.5), wa=-0.7, flame_lean=0.3),
                    dict(root=(0.5, 1), lean=0.06, head=(0.1, 0.2), hn=(9, 10), wa=-0.1, foot=(2, -1), flame_lean=-0.3),
                    dict(root=(4, 2), lean=0.3, head=(0.5, 0.4), hn=(13.5, 7), wa=0.3, foot=(5, 0), flame_lean=-0.8),
                    dict(root=(4.2, 2.2), lean=0.32, head=(0.4, 0.6), hn=(13.5, 7.5), wa=0.32, foot=(5, 0), flame_lean=-0.3),
                    dict(root=(4, 2.2), lean=0.3, head=(0.4, 0.5), hn=(13.2, 7.5), wa=0.3, foot=(5, 0), flame_lean=0.1),
                    dict(root=(1.5, 0.8), lean=0.1, head=(0.2, 0.2), hn=(9.5, 8.5), wa=-0.4, foot=(2, -0.5), flame_lean=0.3),
                    dict(root=(0, 0), wa=a0)])



# ------------------------------------------------------------ Priest Acolyte (B: stout and hooded, the iron-banded club raised)
def _pacolyte_heal_fx(u, P, A, B, F, i):
    """the blessing: light gathers to his raised palm, bursts in a ring, and motes of light fall around him"""
    c = add(Ctx(u).live('hand_f', {}, P, A)(*u.J0['ha_f']), (0.5, -1.5))
    if 1 <= i <= 3: gather(F, c, i / 3, 180 + i, n=8, R=10)
    if i == 4: star(F, c, r=6, ramp='glow_holy', core='glow_holy'); ring(F, c, 6, 4)
    if i == 5: ring(F, c, 9, 3); ring(F, c, 5, 2, skip=2)
    if i == 6: ring(F, c, 12, 2, skip=2)
    if i >= 5:
        rng = np.random.default_rng(190)
        for j in range(8):
            x = c[0] + rng.uniform(-12, 12); y = c[1] + rng.uniform(0, 12) + (i - 5) * 4 + j % 3
            if y < u.G - 1: F.pix([(x, y)], 'glow_holy', 3 if (i + j) % 3 else 4)


def pacolyte_b():
    """hauls the club back behind his head and brings it down over the top with all his weight, a short step in.
    The blessing (heal row): raises his free hand; light gathers to the palm and falls around him. Drops the club and
    falls"""
    a0 = -1.05; HN = (27.5, 26); tip = add(HN, _dir(a0, 9.5))
    return Unit('pacolyte_b', D.pacolyte_b, dict(n=a0), tip=tip, hit=3, smear_w=6, stride=7.0, bob=1.0, walk_lean=0.03, arm_swing=(0.5, 0.9),
                idle_wob=0.03, skirt_robe=True, skirt_hem=9.6, skirt_push=1.0,
                fall_set=let_go(dict(n=[((31, 44.0), 0.9), ((34, 46.8), 1.05)])),
                attack=[
                    dict(root=(-0.5, 0.6), lean=-0.08, head=(-0.2, 0), hn=(4, -2), wa=-1.9, hf=(4.0, 12.6)),
                    dict(root=(-1.5, 1.2), lean=-0.16, head=(-0.5, 0.2), hn=(-3.5, -3.5), wa=-2.45, hf=(4.0, 12.6)),
                    dict(root=(-1.8, 1.5), lean=-0.19, head=(-0.6, 0.4), hn=(-4.2, -2.8), wa=-2.75, hf=(4.0, 12.6)),
                    dict(root=(4, 2), lean=0.3, head=(0.5, 0.3), hn=(13.4, 7.2), wa=0.5, foot=(5, 0), smear='sweep', smear_front=True),
                    dict(root=(4.4, 2.4), lean=0.33, head=(0.4, 0.6), hn=(12, 9.2), wa=0.9, foot=(5, 0), fade='sweep'),
                    dict(root=(4.2, 2.4), lean=0.32, head=(0.4, 0.6), hn=(12, 9.2), wa=0.92, foot=(5, 0)),
                    dict(root=(1.5, 0.7), lean=0.1, head=(0.2, 0.2), hn=(10, 8.5), wa=-0.35, foot=(2, -0.5)),
                    dict(root=(0, 0), wa=a0)],
                heal=[
                    dict(root=(0, 0.3), lean=-0.02, head=(0, -0.2), hf=(6, 9), fx=_pacolyte_heal_fx),
                    dict(root=(0, 0.2), lean=-0.05, head=(-0.2, -0.5), hf=(7, 1), fx=_pacolyte_heal_fx),
                    dict(root=(0, 0.0), lean=-0.07, head=(-0.3, -0.8), hf=(7, -6), fx=_pacolyte_heal_fx),
                    dict(root=(0, -0.3), lean=-0.08, head=(-0.3, -1.0), hf=(6.5, -9.5), fx=_pacolyte_heal_fx),
                    dict(root=(0, -0.3), lean=-0.08, head=(-0.3, -1.0), hf=(6.5, -9.5), fx=_pacolyte_heal_fx),
                    dict(root=(0, -0.1), lean=-0.07, head=(-0.3, -0.8), hf=(6.8, -8), fx=_pacolyte_heal_fx),
                    dict(root=(0, 0.2), lean=-0.04, head=(-0.2, -0.4), hf=(7, -2), fx=_pacolyte_heal_fx),
                    dict(root=(0, 0.2), lean=-0.01, hf=(6, 7), fx=_pacolyte_heal_fx),
                    dict(root=(0, 0))])



# ------------------------------------------------------------ Shieldman (A: the tall kite shield, the spear overhand)
def shieldman_a():
    """behind the kite shield, draws the spear back over its rim and drives it forward with a step, the shield shoved
    forward with it; short and solid. Drops spear and shield and falls"""
    a0 = 0.1; HF = (25, 16); tip = add(HF, _dir(a0, 19.0))
    return Unit('shieldman_a', D.shieldman_a, dict(n=0.0, f=a0), weapon='hand_f', pivot='sh_f', tip=tip, hit=3,
                stride=6.5, bob=0.6, walk_rise=0.6, foot_lift=(2.4, 2.4), walk_lean=0.04, arm_swing=(0.3, 0.4), idle_wob_f=0.02, walk_wob_f=0.03,
                fall_set=let_go(dict(f=[((24, 42.0), 0.25), ((25, 47.6), 0.0)], n=[((32, 44.0), 0.5), ((34, 47.0), 1.4)])),
                attack=[
                    dict(root=(-0.5, 0.4), lean=-0.04, head=(-0.2, 0), hf=(0, -4.2), wa_f=0.12),
                    dict(root=(-1.2, 0.8), lean=-0.1, head=(-0.4, 0.2), hf=(-3.0, -4.6), wa_f=0.18, hn=(9, 11.2)),
                    dict(root=(-1.4, 1.0), lean=-0.12, head=(-0.5, 0.3), hf=(-3.4, -4.4), wa_f=0.2, hn=(8.8, 11.4)),
                    dict(root=(3, 1.2), lean=0.2, head=(0.4, 0.2), hf=(6.4, -2.6), wa_f=0.08, hn=(11.2, 10.4), foot=(4, 0)),
                    dict(root=(3.4, 1.4), lean=0.22, head=(0.4, 0.4), hf=(6.6, -2.4), wa_f=0.08, hn=(11.4, 10.4), foot=(4, 0)),
                    dict(root=(3.2, 1.4), lean=0.21, head=(0.4, 0.4), hf=(6.4, -2.6), wa_f=0.09, hn=(11.2, 10.6), foot=(4, 0)),
                    dict(root=(1.2, 0.5), lean=0.08, head=(0.2, 0.1), hf=(3, -3.6), wa_f=0.1, hn=(10.4, 10.8), foot=(1.5, -0.5)),
                    dict(root=(0, 0), wa_f=a0)])



# ------------------------------------------------------------ Mother Mire, Queen of Carrion (mid boss, A: the crone with the pot of glowing brew)
MIRE_POT = (35.5, 21.0)                   # the pot's belly in the still, on her staff


def _mire_fx(u, P, A, B, F, i):
    """the brew slops out of the pot as she flings it: a fan of glowing drops flying forward and falling"""
    H = u.cfg['hit']; Ph, Ah = poses(u)[H]; c = Ctx(u).live('hand_n', {}, Ph, Ah)(*MIRE_POT)
    if i < H or i > H + 3: return
    rng = np.random.default_rng(230); t = i - H
    for j in range(13):
        a = rng.uniform(-1.1, 0.35); v = rng.uniform(4.0, 8.5)
        x = c[0] + math.cos(a) * v * (t + 0.6); y = c[1] + math.sin(a) * v * (t + 0.6) + 1.4 * t * t
        if y < u.G - 1: F.pix([(x, y)], 'glow_brew', 4 if (j + t) % 3 else 5)
        if t < 2 and y < u.G - 1: F.pix([(x - math.cos(a) * 1.2, y - math.sin(a) * 1.2)], 'glow_brew', 3)
    if t >= 2:                                                                 # where it lands: a sizzling puddle
        for j in range(5): F.pix([(c[0] + 9 + j * 2.2 + rng.uniform(-0.6, 0.6), u.G - 1.5)], 'glow_brew', 3 if j % 2 else 4)


def _mire_death_fx(u, P, A, B, F, i):
    """rev2: the staff falls and the pot hits the ground: the brew splashes out of it, then lies in a glowing pool that
    spreads and stays"""
    if i < 3: return
    c = Ctx(u).live('hand_n', {}, P, A)(*MIRE_POT); g = u.G - 0.8; t = i - 3; rng = np.random.default_rng(240)
    if t <= 1:
        for j in range(16):                                            # the splash: drops thrown up and out
            a = rng.uniform(-2.95, -0.2); v = rng.uniform(2.5, 6.5)
            x = c[0] + math.cos(a) * v * (t + 0.8); y = min(g, c[1] + math.sin(a) * v * (t + 0.8) + 1.8 * t * t)
            F.pix([(x, y)], 'glow_brew', 5 if j % 3 == 0 else 4)
            if t == 0 and j % 2: F.pix([(x - math.cos(a) * 1.1, y - math.sin(a) * 1.1)], 'glow_brew', 3)
    rx = min(8.5, 3.0 + 1.9 * t); cx = c[0] + 3.0; ry = 1.2 + 0.15 * min(t, 4)
    F.ellipse((cx, g - 0.2), rx, ry, 'glow_brew', 3, **FL)                                                  # the pool, in front of
    F.ellipse((cx - 0.8, g - 0.5), rx * 0.55, ry * 0.5, 'glow_brew', 4, **FL)                               # the pot on the ground
    if t >= 2: F.pix([(cx + rx * (0.45 if t % 2 else -0.35), g - 0.8)], 'glow_brew', 5)                    # a bubble


def mire_a():
    """hobbles on her crooked staff like a walking stick. Rocks back, then heaves the staff forward so the pot swings
    out and slops its glowing brew over the dead in a fan of drops. Drops the staff and crumples"""
    a0 = math.atan2(15.0 - 30.0, 31.5 - 28.5)
    return Unit('mire_a', D.mire_a, dict(n=a0), k=1.3, head_px=True, hit=3, stride=5.0, bob=0.7, walk_lean=0.04, foot_lift=(2.0, 2.0),
                arm_swing=(0.0, 0.4), idle_wob=0.02, drape=0.5, skirt_robe=True, skirt_hem=14.2,
                walk_staff=dict(side='n', tip=(29.5, 50.0), ahead=3.0, k=0.4, lead=2.0, hand_dx=0.6, lift=1.2),
                fall_set=let_go(dict(n=[((31, 44.0), 0.8), ((33, 47.6), 1.37)]), opts=[{}, {}, {}, dict(spilt=True)]),
                death_fx=_mire_death_fx,
                attack=[
                    dict(root=(-1, 0.6), lean=0.22, head=(-0.3, 0), hn=(7.5, 9.8), wa=a0 - 0.1, fx=_mire_fx),
                    dict(root=(-2, 1.0), lean=0.16, head=(-0.5, 0.2), hn=(6, 9), wa=a0 - 0.22, fx=_mire_fx),
                    dict(root=(-2.2, 1.2), lean=0.14, head=(-0.6, 0.3), hn=(5.6, 9.0), wa=a0 - 0.26, fx=_mire_fx),
                    dict(root=(3, 1.4), lean=0.4, head=(0.5, 0.3), hn=(12.5, 7.5), wa=a0 + 0.62, foot=(3, 0), fx=_mire_fx),
                    dict(root=(3.5, 1.8), lean=0.43, head=(0.5, 0.5), hn=(13, 8.5), wa=a0 + 0.72, foot=(3, 0), fx=_mire_fx),
                    dict(root=(3.2, 1.8), lean=0.42, head=(0.4, 0.5), hn=(12.8, 8.8), wa=a0 + 0.66, foot=(3, 0), fx=_mire_fx),
                    dict(root=(1.2, 0.8), lean=0.33, head=(0.2, 0.2), hn=(10.5, 9.5), wa=a0 + 0.25, foot=(1, 0), fx=_mire_fx),
                    dict(root=(0, 0), wa=a0, fx=_mire_fx)])



# ------------------------------------------------------------ The Lantern Priest, Keeper of the Flame (region boss, B: the lantern held up before him)
LANTERN_LIGHT = (31.4, 32.1)              # the holy flame inside the lantern in the still, on his hand


def _lantern_fx(u, P, A, B, F, i):
    """the light gathers in the lantern as he raises it, blazes as he thrusts it at the dead (the flame flies), and
    a ring of light spreads from it"""
    c = Ctx(u).live('hand_n', {}, P, A)(*LANTERN_LIGHT); H = u.cfg['hit']
    if i < H: gather(F, c, (i + 1) / H, 260 + i, n=8, R=11)
    if i == H: star(F, c, r=7, ramp='glow_holy', core='glow_holy'); ring(F, c, 7, 3)
    if i == H + 1: ring(F, c, 10, 2, skip=2)
    if H < i <= H + 3: sparks(F, c, i - H - 1, (5, 3, 2)[i - H - 1], 270 + i, ramp='glow_holy', spread=(-2.8, -0.3), dist0=4, rise=1.2)


def _lantern_heal_fx(u, P, A, B, F, i):
    """the lantern lifted high: its light gathers, bursts in a ring, and motes of light fall around him"""
    c = Ctx(u).live('hand_n', {}, P, A)(*LANTERN_LIGHT)
    if 1 <= i <= 3: gather(F, c, i / 3, 280 + i, n=10, R=13)
    if i == 4: star(F, c, r=8, ramp='glow_holy', core='glow_holy'); ring(F, c, 8, 4)
    if i == 5: ring(F, c, 12, 3); ring(F, c, 7, 2, skip=2)
    if i == 6: ring(F, c, 15, 2, skip=2)
    if i >= 5:
        rng = np.random.default_rng(290)
        for j in range(12):
            x = c[0] + rng.uniform(-16, 16); y = c[1] + rng.uniform(0, 18) + (i - 5) * 4 + j % 3
            if y < u.G - 1: F.pix([(x, y)], 'glow_holy', 3 if (i + j) % 3 else 4)


def _lantern_death_fx(u, P, A, B, F, i):
    """rev2: the lantern hits the ground and shatters: its light bursts out and dies, the glass flies and lies glinting"""
    if i < 3: return
    c = Ctx(u).live('hand_n', {}, P, A)(*LANTERN_LIGHT); g = u.G - 0.6; t = i - 3; rng = np.random.default_rng(250)
    o = (c[0], c[1] - 1.5)
    if t == 0: star(F, o, r=5, ramp='glow_holy', core='glow_holy'); ring(F, o, 5, 3)
    if t == 1: ring(F, o, 8, 2, skip=2)
    if 1 <= t <= 3:
        for j in range(3): F.pix([(c[0] + rng.uniform(-3, 3), c[1] - 2.0 - 2.0 * t - j)], 'glow_holy', 3 if t < 3 else 2)
    k = min(t, 2)
    for j in range(8):                                                 # the glass: flies out, then lies on the ground
        a = rng.uniform(-2.9, -0.25); v = rng.uniform(2.5, 5.5); d = rng.uniform(-1, 1)
        x = c[0] + math.cos(a) * v * (k + 0.7); y = min(g, c[1] + math.sin(a) * v * (k + 0.7) + 2.0 * k * k)
        F.pix([(x, y), (x + 1.0, y + (d if y < g else 0.0))], 'white', 4 if (j + t) % 4 else 5)


def lantern_b():
    """rev1, a full-body swing: coils, swinging the great lantern back behind him on its ring, then heaves it underhand
    forward and up over the dead in one sweep, his whole body following through onto the front foot; at the top a ball
    of purifying flame flies from it. He holds, and the lantern swings back down to hang before him. The heal: lifts it
    high; its light bursts and falls around him. Drops it, its light dying, and falls"""
    H = 3
    def emit(u):                                                       # the flame leaves the lantern where it is on the hit
        Ph, Ah = poses(u)[H]; return Ctx(u).live('hand_n', {}, Ph, Ah)(*LANTERN_LIGHT)
    return Unit('lantern_b', D.lantern_b, dict(n=0.0), k=1.45, head_px=True, hit=H, ranged=True, projectile='lantern_flame', emit=emit,
                tip=LANTERN_LIGHT, smear_ramp='glow_holy', smear_w=7, flash_ramp='glow_holy', flash_r=7, spark_spread=(-2.8, -0.3),
                stride=4.5, bob=0.6, walk_rise=0.8, foot_lift=(2.2, 2.2), walk_lean=0.03,
                arm_swing=(0.3, 0.5), idle_wob=0.03, walk_wob=0.07, drape=0.5, skirt_robe=True, skirt_hem=12.7,
                fall_set=let_go(dict(n=[((37, 45.0), -0.5), ((46, 53.1), -1.4)]),          # it falls ahead of him and lands on its side
                                opts=[{}, dict(lit=0.8), dict(lit=0.6), dict(lit=0.0, broken=True)]),
                death_fx=_lantern_death_fx,
                attack=[
                    dict(root=(-2, 1.0), lean=-0.12, head=(-0.4, 0.2), hn=(-4, 15), wa=0.5, hf=(4.0, 15.0)),
                    dict(root=(-2.6, 1.4), lean=-0.17, head=(-0.6, 0.3), hn=(-10, 10), wa=1.0, hf=(3.8, 15.0)),
                    dict(root=(0.5, 1.6), lean=0.04, head=(0.1, 0.3), hn=(8, 16), wa=-0.5, foot=(2, -1), smear='arc', smear_front=True, lead=0.9),
                    dict(root=(3, 1.2), lean=0.22, head=(0.5, 0.1), hn=(15, -11), wa=-2.2, foot=(4, 0), smear='arc', smear_front=True, lead=1.2),
                    dict(root=(3.6, 1.6), lean=0.28, head=(0.6, 0.3), hn=(10, -16), wa=-2.6, foot=(4, 0), fade='arc'),
                    dict(root=(3.6, 1.7), lean=0.28, head=(0.6, 0.4), hn=(9.5, -16.5), wa=-2.7, foot=(4, 0)),
                    dict(root=(2.6, 1.2), lean=0.18, head=(0.4, 0.2), hn=(13, -8), wa=-1.2, foot=(4, 0)),
                    dict(root=(1.4, 0.6), lean=0.09, head=(0.2, 0.1), hn=(13.5, -3), wa=-0.3, foot=(2, 0)),
                    dict(root=(0.5, 0.2), lean=0.03, hn=(12.7, -1.7), wa=0.25, foot=(0.5, 0)),
                    dict(root=(0, 0), wa=0.0)],
                heal=[
                    dict(root=(0, 0.3), lean=-0.02, head=(0, -0.2), hn=(12, -3), wa=0.03, fx=_lantern_heal_fx),
                    dict(root=(0, 0.2), lean=-0.05, head=(-0.2, -0.5), hn=(13.5, -7), wa=0.06, fx=_lantern_heal_fx),
                    dict(root=(0, 0.0), lean=-0.07, head=(-0.3, -0.8), hn=(14.5, -10), wa=0.08, fx=_lantern_heal_fx),
                    dict(root=(0, -0.3), lean=-0.08, head=(-0.3, -1.0), hn=(15, -11.5), wa=0.06, fx=_lantern_heal_fx),
                    dict(root=(0, -0.3), lean=-0.08, head=(-0.3, -1.0), hn=(15, -11.5), wa=0.03, fx=_lantern_heal_fx),
                    dict(root=(0, -0.1), lean=-0.07, head=(-0.3, -0.8), hn=(14.8, -10.5), wa=0.0, fx=_lantern_heal_fx),
                    dict(root=(0, 0.2), lean=-0.04, head=(-0.2, -0.4), hn=(13.6, -6), wa=0.02, fx=_lantern_heal_fx),
                    dict(root=(0, 0.2), lean=-0.01, hn=(12.4, -2.5), wa=0.01, fx=_lantern_heal_fx),
                    dict(root=(0, 0))])


UNITS = dict(farmer_a=farmer_a, vguard_b=vguard_b, scout_a=scout_a, plague_b=plague_b, pacolyte_b=pacolyte_b, shieldman_a=shieldman_a, mire_a=mire_a, lantern_b=lantern_b)
SPRITE = dict(farmer_a='farmer', vguard_b='vguard', scout_a='scout', plague_b='plague', pacolyte_b='pacolyte', shieldman_a='shieldman', mire_a='mire', lantern_b='lantern')
NAME = dict(farmer_a='Torch farmer', vguard_b='Village guard', scout_a='Archer scout', plague_b='Plague hunter', pacolyte_b='Priest acolyte', shieldman_a='Shieldman', mire_a='Mother Mire', lantern_b='The Lantern Priest')
NOTES = dict(
    farmer_a=dict(idle='the torch held out at the dead, the sickle ready behind', attack='rears back and hooks the sickle over the top and down with a step',
                  death='drops the torch, which gutters out in the ash, and the sickle, and falls on his face'),
    vguard_b=dict(idle='at ease, the mace hanging, the buckler out', attack='swings the mace up behind his head and brings it over the top and down',
                  death='drops the mace and the buckler and falls on his face'),
    scout_a=dict(idle='crouched, an arrow nocked, the string at rest', attack='draws to the cheek, looses (the string snaps, the hand flies back), takes a new arrow from the hip and nocks it',
                 death='drops the bow and falls on her face'),
    plague_b=dict(idle='the pike held up, its cage of coals burning', attack='lowers the pike and drives the burning coals into the dead with a step',
                  death='drops the pike, whose coals die down, and falls on his face'),
    pacolyte_b=dict(idle='the club raised, the sun on his breast glowing', attack='hauls the club back behind his head and brings it down over the top',
                    death='drops the club and falls on his face', heal='raises his free hand in blessing; light gathers to the palm and falls around him'),
    shieldman_a=dict(idle='behind the kite shield, the spear overhand above its rim', attack='draws the spear back and drives it forward over the shield with a step',
                     death='drops spear and shield and falls on his face'),
    mire_a=dict(idle='bent over her crooked staff, the pot of brew bubbling', attack='rocks back and heaves the staff forward; the pot slops its glowing brew over the dead',
                death='drops the staff and crumples; the pot hits the ground and the brew splashes into a glowing pool'),
    lantern_b=dict(idle='the great lantern held up before him, its light falling on the dead', attack='swings the lantern back and heaves it underhand forward and up with his whole body; a ball of purifying flame flies',
                   death='drops the lantern, which shatters on the ground, its light bursting and dying, and falls', heal='lifts the lantern high; its light bursts in a ring and falls around him'))
