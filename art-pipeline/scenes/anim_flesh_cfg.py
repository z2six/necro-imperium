"""Per-unit settings for the flesh family (rotting corpses, corpse hulks, ghouls, bile ghouls): the same animator as
the skeletons (scenes/anim_units.py), with flesh limbs whose clothes follow them, and bodies that fall on their face."""
import math
from scenes import undead_designs as D
from scenes.anim_units import Unit, FLESH_LAYERS, attack_poses, Ctx, star, streaks, sparks, dust, FL, add, sub, dist
PI = math.pi


def corpse_unit(key, fn, **cfg):
    base = dict(death='fall', trail=False, eye_off=(2.2, -1.0), stride=9.0, bob=1.0, fps=dict(walk=8, idle=6), snap_head='round')
    base.update(cfg)
    return Unit(key, fn, base.pop('a0', {}), follow=base.pop('follow', None), layer_carrier=dict(FLESH_LAYERS), **base)


def rotting_a():
    """Shambler: arms out, dragging the far foot; lurches in and claws down with both hands, the jaw snapping"""
    return corpse_unit('rotting_a', D.rotting_a, foot_lift=(2.4, 0.6), walk_lean_wob=0.04, walk_hroll=0.12, idle_hroll=0.08,
                       arm_swing=(1.2, 1.0), tip=(31, 19), hit=3,
                       attack=[
                           dict(root=(-1, 0.5), lean=-0.1, head=(-0.5, -0.5), hn=(7, -7), hf=(8, -8), jaw=1, flare=1),
                           dict(root=(-1.5, 1), lean=-0.18, head=(-0.8, -0.6), hn=(6, -10), hf=(7, -11), jaw=2.5, flare=2),
                           dict(root=(2.5, 1), lean=0.3, head=(0.6, 0.5), hn=(10, -3), hf=(11, -4), jaw=3, foot=(3, -1.5), smear='arc'),
                           dict(root=(4, 2), lean=0.45, head=(0.8, 1), hn=(11, 5), hf=(12, 4), jaw=0.5, foot=(4, 0), smear='arc'),
                           dict(root=(3.5, 2), lean=0.42, head=(0.6, 1), hn=(10, 6), hf=(11, 5.5), jaw=0.5, foot=(4, 0), fade='arc'),
                           dict(root=(2, 1), lean=0.25, head=(0.3, 0.5), hn=(9, 2), hf=(10, 1), jaw=1.5, foot=(4, 0)),
                           dict(root=(0.5, 0.3), lean=0.06, hn=(10, 0.5), hf=(11, 0)),
                           dict(root=(0, 0))])


def rotting_b():
    """Hanged man: sways as if still hanging, the head lolling over the noose; lurches in and closes both hands on the
    throat, shakes, lets go"""
    return corpse_unit('rotting_b', D.rotting_b, foot_lift=(1.6, 1.4), walk_lean_wob=0.05, walk_hroll=0.16, idle_hroll=0.12,
                       arm_swing=(1.6, 1.4), tip=(22.5, 29), hit=3, idle_wob=0.0,
                       fall_set=[{}, {}, dict(lift=0.6), dict(lift=1.2), dict(lift=2.6), dict(lift=2.2), dict(lift=2.9), dict(lift=2.9)],
                       attack=[
                           dict(root=(-1, 0.5), lean=-0.08, head=(-0.4, 0.3), hn=(1, 9), hf=(1, 9), jaw=1, flare=1),
                           dict(root=(-1.5, 1), lean=-0.16, head=(-0.8, 0.2), hn=(-2, 8), hf=(-2, 8), jaw=2, flare=2),
                           dict(root=(2.5, 1), lean=0.3, head=(0.6, 0.4), hn=(10, -1), hf=(11, -2), jaw=3, foot=(3, -1.5), smear='thrust'),
                           dict(root=(4, 1.5), lean=0.42, head=(0.9, 0.8), hn=(12, 0.5), hf=(13, 0), jaw=2.5, foot=(4, 0), smear='thrust'),
                           dict(root=(4.5, 1.5), lean=0.44, head=(1.2, 0.6), hn=(12, 1.5), hf=(13, 1), jaw=3, foot=(4, 0)),
                           dict(root=(3, 1), lean=0.3, head=(0.5, 0.5), hn=(10, 3), hf=(11, 2.5), jaw=1.5, foot=(4, 0)),
                           dict(root=(1, 0.3), lean=0.1, hn=(4, 9), hf=(5, 9)),
                           dict(root=(0, 0))])


def scrape(u, P, A, B, F, i):
    """the dragged sword's point scrapes a line of dirt and the odd spark"""
    tip = Ctx(u).live('hand_n', {}, P, A)(*u.cfg['tip']); G = u.G - 0.5
    F.pix([(tip[0] + 1, G), (tip[0] + 3, G - 0.4)], 'soil', 3); F.pix([(tip[0] + 5, G)], 'soil', 2)
    if i % 4 == 1: F.pix([(tip[0] - 1, G - 1.5)], 'silver', 5); F.pix([(tip[0] - 2, G - 2.5)], 'gold', 4)


def rotting_c():
    """Fallen soldier: drags the rusted sword so its point scrapes the ground; hauls it up over the shoulder one-handed
    and hacks it down"""
    return corpse_unit('rotting_c', D.rotting_c, a0=dict(n=2.62), foot_lift=(2.4, 1.0), walk_lean_wob=0.04, walk_hroll=0.1, idle_hroll=0.07,
                       arm_swing=(0.8, 1.0), tip=(4.3, 38.5), hit=3, drag=dict(L=17.0), walk_fx=scrape, smear_w=8,
                       fall_set=[dict(wa_n=a) for a in (2.62, 2.45, 2.1, 1.3, 0.08, 0.15, 0.0, 0.0)],
                       attack=[
                           dict(root=(-1, 0.5), lean=-0.1, head=(-0.4, -0.2), hn=(-3, -1), wa=3.7, flare=1),
                           dict(root=(-1.5, 1), lean=-0.2, head=(-0.7, 0), hn=(-8, 4), wa=4.4, jaw=1.5, flare=2),
                           dict(root=(2, 1), lean=0.15, head=(0.4, 0.2), hn=(2, -8), wa=5.4, foot=(3, -1.5), smear='arc'),
                           dict(root=(4, 2), lean=0.4, head=(0.7, 0.6), hn=(10, 2), wa=6.9, foot=(4, 0), smear='arc', jaw=2),
                           dict(root=(4, 2.5), lean=0.42, head=(0.6, 0.8), hn=(9, 4), wa=7.3, foot=(4, 0), fade='arc'),
                           dict(root=(3, 1.5), lean=0.3, head=(0.3, 0.4), hn=(6, 7), wa=7.7, foot=(4, 0)),
                           dict(root=(1, 0.5), lean=0.1, hn=(1, 12), wa=8.4),
                           dict(root=(0, 0), wa=2.62 + 2 * PI)])


# ------------------------------------------------------------ corpse hulks: heavy, slow, every step lands
HULK_FALL = [
    dict(root=(-2, 0.5), lean=-0.15, head=(-1, -0.5), hrot=-0.2, jaw=2.5, flare=2, hk=0.0, hn_off=(-3, -2), hf_off=(-3, -2)),
    dict(root=(-3, 2), lean=-0.08, head=(0.3, 1), hrot=0.2, jaw=1.5, hk=0.0, hn_off=(-1, 2), hf_off=(-1, 3)),
    dict(root=(-1, 6), lean=0.28, head=(0.4, 0.8), hrot=0.35, jaw=1.0, hk=0.6, an_n=(-3, 0), an_f=(-2, 0)),
    dict(root=(2, 8), lean=0.75, head=(0.4, 0.6), hrot=0.6, jaw=1.0, hk=0.9, an_n=(-8, -1), an_f=(-6, -1)),
    dict(root=(4, 8.6), lean=1.2, head=(0.4, 0.5), hrot=1.0, jaw=2.0, an_n=(-14, -3), an_f=(-12, -3.5), impact=True),
    dict(root=(4, 7.4), lean=1.12, head=(0.3, -0.8), hrot=0.9, jaw=2.5, an_n=(-14, -4), an_f=(-12, -4.5)),
    dict(root=(4, 8.6), lean=1.24, head=(0.5, 0.6), hrot=1.05, jaw=2.0, an_n=(-14, -3), an_f=(-12, -3.5)),
    dict(root=(4, 8.6), lean=1.24, head=(0.5, 0.6), hrot=1.05, jaw=2.0, an_n=(-14, -3), an_f=(-12, -3.5))]


BUTCHER_ARM = {3: (16, 17), 4: (6, 23), 5: (3, 25), 6: (2, 24), 7: (2, 24)}  # flung out to break the fall, then lying limp


def hulk_rise(G, hands):
    """a hulk hauls itself out of the ground: a hand (and its weapon) breaks out, it digs in and drags itself up on
    its arms, roars as the shoulders come out, comes up onto one knee and stands. hands: per frame, what the hands and
    the weapon do (ha_n_abs, ha_f_abs, wa_n, drop_n, free, noeye)"""
    T = [dict(depth=None, h=2.5, open=0.0),
         dict(depth=52, h=3.5, open=0.4, burst=0, lean=0.2),
         dict(depth=40, h=3.6, open=0.8, burst=1, lean=0.3, head=(0.5, 0), hrot=-0.2, jaw=1),
         dict(depth=28, h=3.6, open=1.0, burst=2, lean=0.38, head=(0.6, -0.5), hrot=-0.3, jaw=3, flare=2),
         dict(depth=18, h=3.4, open=1.0, lean=0.4, head=(0.5, 0), hrot=-0.1, jaw=2, flare=1),
         dict(depth=10, h=3.0, open=1.0, lean=0.32, an_n=(4, 0), an_f=(-8, 0), dirt=1),
         dict(depth=4, h=2.4, open=1.0, lean=0.18, an_n=(2, 0), an_f=(-3, 0), dirt=1),
         dict(depth=0.5, h=1.6, open=1.0, lean=-0.04, head=(-0.4, 0), dirt=2),
         dict(depth=0, h=0.9, open=1.0, fade=0.5, flare=1),
         None]
    for i, h in hands.items(): T[i] = dict(T[i], **h)
    return T


W = dict(wfront=True)
CLEAVER_IN = ((40, 45), 1.32)                       # the cleaver chopped into the ground ahead, its handle where the hand is
BUTCHER_RISE = hulk_rise(60, {
    1: dict(ha_n_abs=(30, 64), wa_n=-2.35, opts=W),
    2: dict(drop_n=CLEAVER_IN, ha_n_abs=CLEAVER_IN[0], ha_f_abs=(58, 59), opts=W),
    3: dict(drop_n=CLEAVER_IN, ha_n_abs=CLEAVER_IN[0], ha_f_abs=(58, 59), opts=W),
    4: dict(drop_n=CLEAVER_IN, ha_n_abs=CLEAVER_IN[0], ha_f_abs=(57, 58), opts=W),
    5: dict(drop_n=CLEAVER_IN, ha_n_abs=CLEAVER_IN[0], ha_f_abs=(55, 50), opts=W),
    6: dict(ha_n_abs=(34, 30), wa_n=-0.5, ha_f_abs=(55, 44), opts=W),
    7: dict(ha_n_abs=(18, 15), wa_n=-1.05)})
ABOM_RISE = hulk_rise(60, {
    1: dict(ha_n_abs=(32, 64), wa_n=math.pi),
    2: dict(ha_n_abs=(40, 48), wa_n=0.0, ha_f_abs=(58, 59)),
    3: dict(ha_n_abs=(40, 48), wa_n=0.0, ha_f_abs=(58, 59)),
    4: dict(ha_n_abs=(40, 48), wa_n=-0.1, ha_f_abs=(58, 57)),
    5: dict(ha_n_abs=(39, 47), wa_n=-0.2, ha_f_abs=(60, 46)),
    6: dict(ha_n_abs=(33, 43), wa_n=-0.15, ha_f_abs=(61, 30))})
def stone_at(dx, dy, a=0.0):
    """the gravestone placed dx, dy from where it stands in the still (the near hand's rest point carries it)"""
    return ((39.5 + dx, 26 + dy), a)


BRUTE_RISE = [                       # the gravestone first: pushed up out of the grave by two hands, held up, carried over and
    dict(depth=None, h=2.5, open=0.0),                                   # set down where it will stand; then he climbs out behind it
    dict(depth=70, h=3.5, open=0.4, burst=0, free=True, noeye=True, drop_n=stone_at(-8, 29)),
    dict(depth=46, h=3.6, open=0.8, burst=1, free=True, noeye=True, drop_n=stone_at(-8, 18), lean=0.1,
         ha_n_abs=(28.5, 58), ha_f_abs=(54.5, 57)),
    dict(depth=33, h=3.6, open=1.0, burst=2, free=True, drop_n=stone_at(-8, -13), lean=0.05, head=(0, -0.5), hrot=-0.3, jaw=3, flare=1,
         ha_n_abs=(28.5, 46.5), ha_f_abs=(54.5, 46.5)),
    dict(depth=30, h=3.4, open=1.0, free=True, noeye=True, drop_n=stone_at(-2.5, -2.5, 0.05), rx=2, lean=0.1,
         ha_n_abs=(34.5, 46), ha_f_abs=(59.5, 45)),
    dict(depth=15, h=3.1, open=1.0, free=True, noeye=True, drop_n=stone_at(0, 0), rx=1.5, lean=0.3, puff=(40, 58),
         ha_n_abs=(39.5, 28.5), ha_f_abs=(56.5, 28)),
    dict(depth=7, h=2.6, open=1.0, noeye=True, lean=0.32, an_n=(4, 0), an_f=(-6, 0), dirt=1),
    dict(depth=2.5, h=1.9, open=1.0, lean=0.14, an_n=(2, 0), an_f=(-2, 0), head=(0.3, 0), jaw=2, flare=1, dirt=2),
    dict(depth=0.5, h=0.9, open=1.0, fade=0.5, lean=-0.04, flare=1),
    None]


def stomp(u, P, A, B, F, i):
    """each heavy footfall throws up dirt"""
    if i % 4 == 0:
        x = (A['an_n'] if i == 0 else A['an_f'])[0]; G = u.G - 0.5
        dust(F, x, G + 0.5, k=1.6, tone=2); F.pix([(x - 6, G - 1.5), (x + 7, G - 2)], 'soil', 3)


def hulk_unit(key, fn, **cfg):
    base = dict(death='fall', fall=HULK_FALL, trail=False, eye_off=(2.2, -1.0), stride=12.0, bob=2.0, foot_lift=(3.4, 3.4), snap_head='round',
                walk_lean_wob=0.03, fps=dict(walk=6, idle=6, attack=10), walk_fx=stomp, arm_swing=(1.0, 1.6), smear_w=12, flash_r=7)
    base.update(cfg)
    return Unit(key, fn, base.pop('a0', {}), follow=base.pop('follow', None), layer_carrier=dict(FLESH_LAYERS), **base)


def hulk_a():
    """Butcher: the man-long cleaver hauled back over the head, then brought down in one chop that cleaves the rank"""
    return hulk_unit('hulk_a', D.hulk_a, spawn_table=BUTCHER_RISE, grave_w=16, a0=dict(n=-1.2), tip=(36, 3), hit=3, idle_wob=0.03,
                     fall_set=[dict(wa_n=-1.2), dict(wa_n=-1.0), dict(wa_n=-0.7), dict(drop_n=((80, 38), 2.2)),
                               dict(drop_n=((88, 47.5), PI)), dict(drop_n=((88.5, 46.4), PI - 0.07)), dict(drop_n=((88, 47.5), PI)),
                               dict(drop_n=((88, 47.5), PI))],
                     fall=[dict(f, **({'hn': BUTCHER_ARM[i], 'hf': (6, 12)} if i >= 3 else {})) for i, f in enumerate(HULK_FALL)],
                     attack=[
                         dict(root=(-1.5, 1), lean=-0.1, head=(-0.6, -0.2), hn=(-13, -8), wa=-1.7, flare=1),
                         dict(root=(-2.5, 2), lean=-0.2, head=(-1, 0), hn=(-12, -11), wa=-2.2, flare=2, jaw=1.5),
                         dict(root=(2, 1.5), lean=0.1, head=(0.4, 0), hn=(2, -15), wa=-0.7, foot=(4, -2), smear='arc', opts=W),
                         dict(root=(5, 3.5), lean=0.36, head=(0.8, 0.6), hn=(16, 6), wa=0.85, foot=(6, 0), smear='arc', jaw=2, opts=W),
                         dict(root=(5, 4), lean=0.38, head=(0.6, 0.8), hn=(15, 9), wa=1.1, foot=(6, 0), fade='arc', opts=W),
                         dict(root=(3.5, 2.5), lean=0.25, head=(0.3, 0.4), hn=(11, 5), wa=0.6, foot=(6, 0), opts=W),
                         dict(root=(1, 0.8), lean=0.08, hn=(-4, -6), wa=-0.6, foot=(2, -1)),
                         dict(root=(0, 0), wa=-1.2)])


def hulk_b():
    """Abomination: the meat hook swung back low and ripped up through the rank; the third arm and the chain thrash"""
    return hulk_unit('hulk_b', D.hulk_b, walk_dangle=lambda t: 0.22 * math.cos(2 * math.pi * (t + 0.5)), spawn_table=ABOM_RISE, grave_w=16, tip=(31.5, 54), hit=3, idle_wob=0.06, spawn_wa=-0.6,
                     fall_set=[dict(lift=v) for v in (0, 0, -0.3, -1.0, -1.9, -2.3, -2.1, -2.1)],
                     attack=[
                         dict(root=(-1.5, 1), lean=-0.12, head=(-0.6, -0.2), hn=(-8, 16), wa=0.4, flare=1, swing=0.3),
                         dict(root=(-2.5, 2), lean=-0.22, head=(-1, 0), hn=(-12, 13), wa=0.8, jaw=2, flare=2, swing=0.5),
                         dict(root=(2, 1), lean=0.1, head=(0.4, 0), hn=(6, 18), wa=-0.3, foot=(4, -2), smear='arc', swing=-0.2),
                         dict(root=(5, 2), lean=0.3, head=(0.8, 0.4), hn=(18, 4), wa=-1.6, foot=(6, 0), smear='arc', jaw=3, swing=-0.6),
                         dict(root=(5, 2.5), lean=0.32, head=(0.6, 0.6), hn=(17, -2), wa=-2.0, foot=(6, 0), fade='arc', swing=-0.4),
                         dict(root=(3.5, 1.5), lean=0.2, head=(0.3, 0.3), hn=(12, 6), wa=-1.0, foot=(6, 0), swing=0.2),
                         dict(root=(1, 0.5), lean=0.06, hn=(3, 16), wa=-0.2, foot=(2, -1)),
                         dict(root=(0, 0), wa=0.0)])


def slam(u, P, A, B, F, i):
    """the gravestone's foot crashes into the ground: earth and grave dust thrown both ways, the ground cracks"""
    if i not in (3, 4, 5): return
    tip = Ctx(u).live('hand_n', {}, P, A)(*u.cfg['tip']); G = u.G - 0.5; k = (3, 2, 1)[i - 3]
    for sgn in (-1, 1): dust(F, tip[0] + sgn * (6 + 4 * (i - 3)), G + 0.5, k=1.4 + 0.5 * (i - 3), tone=k)
    if i == 3:
        F.stroke([(tip[0] - 12, G - 0.3), (tip[0] - 4, G - 0.6), (tip[0] + 4, G - 0.5), (tip[0] + 13, G - 0.2)], 0.6, 'void', 1, **FL)
        for dx, dy in ((-9, -4), (-5, -7), (6, -6), (10, -3), (2, -9)): F.pix([(tip[0] + dx, G + dy)], 'soil', 4)
    if i == 4:
        for dx, dy in ((-12, -6), (-7, -10), (8, -9), (13, -5), (3, -12)): F.pix([(tip[0] + dx, G + dy)], 'soil', 3)


def hulk_c():
    """Tombstone brute: heaves the gravestone up off the ground, steps in and drives it down like a pile driver;
    falls slumped behind it, and the stone is left standing over him"""
    hold = [(39.5, 26), (57, 25)]
    fall = [dict(root=(-2, 0.5), lean=-0.12, head=(-1, -0.5), hrot=-0.2, jaw=2.5, flare=2, ha_n_abs=(39.5, 26.5), ha_f_abs=(57, 25.5)),
            dict(root=(-1, 3), lean=0.05, head=(0.3, 0.8), hrot=0.2, jaw=1.5, ha_n_abs=(39.5, 28.5), ha_f_abs=(57, 27.5)),
            dict(root=(0, 7), lean=0.25, head=(0.4, 0.8), hrot=0.35, jaw=1, ha_n_abs=(40, 33), ha_f_abs=(56.5, 32), an_n=(-2, 0), an_f=(-2, 0)),
            dict(root=(1, 11), lean=0.45, head=(0.4, 0.6), hrot=0.3, jaw=1, ha_n_abs=(40.5, 38), ha_f_abs=(56, 37), an_n=(-5, 0), an_f=(-4, 0)),
            dict(root=(2, 13), lean=0.55, head=(0.4, 0.6), hrot=0.34, jaw=2, ha_n_abs=(41, 43), ha_f_abs=(55.5, 42), an_n=(-7, 0), an_f=(-6, 0), impact=True),
            dict(root=(2, 12.3), lean=0.58, head=(0.3, 0), hrot=0.36, jaw=2.5, ha_n_abs=(41, 43.5), ha_f_abs=(55.5, 42.5), an_n=(-7, 0), an_f=(-6, 0)),
            dict(root=(2, 13), lean=0.6, head=(0.5, 0.6), hrot=0.36, jaw=2, ha_n_abs=(41, 45), ha_f_abs=(55.5, 44), an_n=(-7, 0), an_f=(-6, 0)),
            dict(root=(2, 13), lean=0.6, head=(0.5, 0.6), hrot=0.36, jaw=2, ha_n_abs=(41, 45), ha_f_abs=(55.5, 44), an_n=(-7, 0), an_f=(-6, 0))]
    return hulk_unit('hulk_c', D.hulk_c, spawn_table=BRUTE_RISE, grave_w=22, grave_dx=3, spawn_clip=1.8, follow=('ha_f', 'hand_n', hold[1]), tip=(48.5, 63.5), hit=3, idle_hold=True, idle_wob=0.0,
                     walk_hand_n=(0, -3), walk_wob=0.03, arm_swing=(0.5, 0.5), spawn_wa=0.0, fall=fall,
                     fall_set=[dict(drop_n=(hold[0], 0.0))] * 8,
                     attack=[
                         dict(root=(-1, 1), lean=-0.1, head=(-0.5, -0.2), hn=(11, -2), wa=-0.08, flare=1),
                         dict(root=(-2, 1.5), lean=-0.2, head=(-0.8, -0.3), hn=(9, -9), wa=-0.14, jaw=2, flare=2),
                         dict(root=(2.5, 1.5), lean=0.12, head=(0.4, 0), hn=(15, -4), wa=-0.12, foot=(4, -2), smear='thrust'),
                         dict(root=(5, 3.5), lean=0.3, head=(0.8, 0.8), hn=(17, 3.5), wa=0.0, foot=(6, 0), smear='thrust', jaw=3, fx=slam),
                         dict(root=(5, 4), lean=0.32, head=(0.6, 1), hn=(17, 3), wa=0.0, foot=(6, 0), fx=slam),
                         dict(root=(3.5, 2.5), lean=0.2, head=(0.3, 0.5), hn=(15, 4), wa=0.0, foot=(6, 0), fx=slam),
                         dict(root=(1, 0.6), lean=0.06, hn=(13, 4), wa=0.0, foot=(2, -1)),
                         dict(root=(0, 0), wa=0.0)])


UNITS = dict(rotting_a=rotting_a, rotting_b=rotting_b, rotting_c=rotting_c, hulk_a=hulk_a, hulk_b=hulk_b, hulk_c=hulk_c)
