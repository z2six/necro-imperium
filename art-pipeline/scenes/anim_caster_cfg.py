"""Per-unit settings for the robed casters (scenes/anim_caster.py): the acolytes and the grave priests."""
import math
import numpy as np
from scenes.anim_caster import CasterUnit
from scenes.anim_skel import add, sub, rot, lerp
from scenes.anim_units import star, sparks, streaks, dust
from scenes.undead import FL
import scenes.undead_designs as D


def caster_unit(key, fn, **cfg):
    base = dict(fps=dict(idle=8, walk=10, attack=12, death=10, spawn=10, heal=12), hit=3, flash_r=4, glow='glow_soul', ranged=True,
                grave_w=14, bob=0.0)
    base.update(cfg)
    u = CasterUnit(key, fn, **base)
    u.cfg.setdefault('rise', caster_rise())
    return u


# ================================================================ shared effects
def charge_fx(F, p, n, g='glow_soul'):
    """soul light (or blood) gathering at a point: specks drawn in from around it, a growing ball"""
    top = 5 if g.startswith('glow') else 4
    for j in range(6):
        a = j * 1.05 + n * 0.7; r = 6 - 1.6 * n
        F.pix([(p[0] + math.cos(a) * r, p[1] + math.sin(a) * r * 0.8)], g, top - 2 + (j % 2))
    if n >= 2: F.ellipse(p, 1.2 + 0.4 * (n - 2), 1.2 + 0.4 * (n - 2), g, top - 1, shade='grad', gdir=(0, -1), grange=(top - 2, top), jag=0.2, line=False)


def release_fx(F, p, i, hit, g='glow_soul', r=4):
    """the flash and streaks as the bolt leaves (soul light; or a splash of blood for the cultist)"""
    q = add(p, (2, 0))
    if i == hit and g.startswith('glow'): star(F, q, r=r)
    elif i == hit:
        for a in (0.35, 1.92, 3.49, 5.06): F.stroke([q, add(q, (math.cos(a) * r, math.sin(a) * r))], [1.6, 0.4], g, 4, **FL)
        F.pix([q], 'sinew', 4)
    if i == hit: streaks(F, add(p, (-6, 0)), q, n=3, w=3.0, seed=7, ramp=g)
    if i == hit + 1:
        if g.startswith('glow'): sparks(F, add(p, (3, 0)), 0, 4, seed=11, spread=(-0.6, 0.6), dist0=2, rise=0.5)
        else: F.pix([add(p, (5, 1)), add(p, (7, 3)), add(p, (4, 4))], g, 3)


def heal_burst(F, p, k, g='glow_soul', seed=5):
    """the mending light: gathers (k 0-2), bursts in a ring and rises as motes (k 3-6)"""
    rng = np.random.default_rng(seed)
    if k <= 2:
        for j in range(5 + 2 * k):
            a = rng.uniform(0, 2 * math.pi); r = 7 - 2 * k + rng.uniform(-1, 1)
            F.pix([(p[0] + math.cos(a) * r, p[1] + math.sin(a) * r * 0.8)], g, 3 + (k == 2))
        if k == 2: F.ellipse(p, 1.4, 1.4, g, 5, shade='flat', jag=0.0, line=False)
    else:
        q = k - 3; r = 3 + 2.6 * q
        if q <= 2:
            pts = [(p[0] + math.cos(t) * r, p[1] + math.sin(t) * r * 0.85) for t in np.linspace(0, 2 * math.pi, 17)[:-1]]
            F.pix(pts[::1 if q < 2 else 2], g, 5 - q if q < 2 else 2)
        if q == 0: star(F, p, r=3)
        for j in range(7 - q):
            x = p[0] + rng.uniform(-6, 6); y = p[1] - 2 - q * 2.2 - rng.uniform(0, 5)
            F.pix([(x, y)], g, int(rng.choice((3, 4, 5))) if q < 3 else 2)


def soul_leaves(F, p, k, g='glow_soul'):
    """the soul light leaving the body as a thin wisp, rising"""
    if k <= 0: return
    for j in range(4):
        y = p[1] - 1 - j * 2.2 - k * 2.4; x = p[0] + 1.1 * math.sin(j * 1.4 + k)
        F.pix([(x, y)], g, max(1, 4 - j - (k > 3)))


def caster_rise(d=28):
    """the grave heaves and leaks soul light, a hand claws up out of it, then the caster rises out of the earth, robe
    and all, and shakes the dirt off; the last frame is idle's first"""
    return [dict(h=2.5, open=0.0),
            dict(h=3.2, open=0.4, burst=0, glowup=0.4),
            dict(h=3.6, open=0.8, burst=1, glowup=0.8, root=(0, d), plant=0, hn=(1, -12), wa_n=-0.3, opts=dict(palm=0.0)),
            dict(h=3.6, open=1.0, burst=2, glowup=0.6, root=(0, d * 0.7), plant=0, lean=0.12, hn=(1, -9), opts=dict(palm=0.0)),
            dict(h=3.4, open=1.0, glowup=0.3, root=(0, d * 0.45), plant=0, lean=0.14, hn=(1, -6), opts=dict(palm=0.3)),
            dict(h=3.0, open=1.0, root=(0, d * 0.22), plant=0, lean=0.1, hn=(0, -3), opts=dict(palm=0.6)),
            dict(h=2.6, open=1.0, root=(0, d * 0.06), plant=0.6, lean=0.04, flares=[('eye', 2)], opts=dict(palm=0.9)),
            dict(h=2.2, open=1.0, root=(0, 0), flares=[('eye', 1)]),
            dict(h=1.2, open=1.0, fade=0.5, root=(0, 0)),
            None]


def kneel_death(item=None):
    """struck, it reels, the light in it gutters and it sinks to its knees, the robe pooling, and slumps forward;
    the soul light leaves as a wisp"""
    o = lambda **k: dict(k, **(item or {}))
    return [dict(root=(-1, 0), lean=-0.12, hrot=-0.1, flares=[('eye', 2)], opts=dict(palm=1.2)),
            dict(root=(0, 1), lean=-0.04, hn=(0, 2), opts=dict(palm=0.7), soul=1),
            dict(root=(1, 4), lean=0.2, flare=0.4, hn=(1, 4), hf=(0, 2), opts=dict(palm=0.35, eye=None), soul=2),
            dict(root=(1, 8), lean=0.45, flare=0.9, hn=(2, 5), hf=(1, 3), hrot=0.15, opts=dict(palm=0.1, eye=None), soul=3),
            dict(root=(2, 11), lean=0.75, flare=1.3, hn=(2, 5), hf=(1, 0), hrot=0.25, opts=dict(palm=0.0, eye=None), soul=4, dust=1),
            dict(root=(2, 12), lean=0.86, flare=1.45, hn=(2, 5), hf=(1, -1), hrot=0.3, opts=dict(palm=0.0, eye=None), soul=5),
            dict(root=(2, 12), lean=0.86, flare=1.45, hn=(2, 5), hf=(1, -1), hrot=0.3, opts=dict(palm=0.0, eye=None), soul=6),
            dict(root=(2, 12), lean=0.86, flare=1.45, hn=(2, 5), hf=(1, -1), hrot=0.3, opts=dict(palm=0.0, eye=None))]


def heap_death(hd=(1, 2), extra=None):
    """the soul light leaves and the bones inside give way: the robe collapses into a heap and the skull comes down
    onto it"""
    D = [dict(root=(-1, 0), lean=-0.1, hrot=0.1, flares=[('eye', 2)]),
         dict(root=(0, 1), lean=-0.03, hrot=0.03, hn=(0, 2), soul=1),
         dict(crumple=0.3, plant=0, lean=0.08, hrot=-0.08, hn=(1, 3), soul=2, opts=dict(eye=None)),
         dict(crumple=0.6, plant=0, lean=0.12, hrot=-0.12, hn=(1, 3), hd=(hd[0] * 0.5, hd[1] * 0.5), soul=3, opts=dict(eye=None)),
         dict(crumple=0.86, plant=0, lean=0.12, hrot=-0.12, hn=(1, 3), hd=(hd[0], hd[1] + 1), soul=4, dust=1, opts=dict(eye=None)),
         dict(crumple=0.92, plant=0, lean=0.12, hrot=-0.12, hn=(1, 3), hd=(hd[0], hd[1] - 1), soul=5, opts=dict(eye=None)),
         dict(crumple=0.92, plant=0, lean=0.12, hrot=-0.12, hn=(1, 3), hd=hd, soul=6, opts=dict(eye=None)),
         dict(crumple=0.92, plant=0, lean=0.12, hrot=-0.12, hn=(1, 3), hd=hd, opts=dict(eye=None))]
    if extra:
        for j, f in enumerate(D): extra(j, f, f.setdefault('opts', {}))
    return D


def death_fx(u, P, A, i, B, F):
    if P.get('soul'): soul_leaves(F, u.at(P, A, 'eye'), P['soul'] - 1, u.cfg['glow'])
    if P.get('dust'):
        x0 = A['_T']['body'](u.cfg['core'])[0]; G = u.G
        for dx in (-9, -6, 9, 12):
            F.pix([(x0 + dx, G - 0.5), (x0 + dx + (1 if dx > 0 else -1), G - 1.5)], 'bone', 2)


# ================================================================ acolytes
def novice_attack_fx(u, poses, i, B, F):
    P, A = poses[i]; p = u.at(P, A, 'cast'); g = u.cfg['glow']
    if P.get('charge'): charge_fx(F, p, P['charge'], g)
    release_fx(F, p, i, u.cfg['hit'], g)


def novice_heal_fx(u, poses, i, B, F):
    P, A = poses[i]
    if P.get('hk') is not None: heal_burst(F, u.at(P, A, 'cast'), P['hk'], u.cfg['glow'])


NOVICE_ATTACK = [dict(hn=(-2, 1), wa_n=-0.15, lean=-0.04, opts=dict(palm=1.15)),
                 dict(hn=(-3, 2), wa_n=-0.2, lean=-0.08, opts=dict(palm=1.4), charge=1, flares=[('eye', 1)]),
                 dict(hn=(-3, 2), wa_n=-0.2, lean=-0.1, opts=dict(palm=1.65), charge=2),
                 dict(hn=(5, -1), wa_n=0.2, lean=0.12, opts=dict(palm=0.0)),
                 dict(hn=(3, 0), wa_n=0.15, lean=0.08, opts=dict(palm=0.0)),
                 dict(hn=(1, 0), lean=0.03, opts=dict(palm=0.35)),
                 dict(hn=(0, 0), opts=dict(palm=0.7)),
                 dict(opts=dict(palm=1.0))]
NOVICE_HEAL = [dict(hn=(0, -2), opts=dict(palm=1.1)),
               dict(hn=(-1, -5), lean=-0.05, hrot=-0.12, opts=dict(palm=1.3), hk=0),
               dict(hn=(-1, -7), lean=-0.07, hrot=-0.16, opts=dict(palm=1.5), hk=1),
               dict(hn=(-1, -7), lean=-0.07, hrot=-0.16, opts=dict(palm=1.6), hk=2, flares=[('eye', 1)]),
               dict(hn=(-1, -6), lean=-0.05, hrot=-0.12, opts=dict(palm=1.3), hk=3),
               dict(hn=(0, -4), lean=-0.02, opts=dict(palm=1.1), hk=4),
               dict(hn=(0, -2), opts=dict(palm=1.0), hk=5),
               dict(hk=6)]


def acolyte_a():
    """Novice: the palm flame swells and is thrown"""
    return caster_unit('acolyte_a', D.acolyte_a, core=(19.5, 26), neck=(20, 15), ground=43.5, mid=19.5, waist=26, hem_w=8.5,
                       hand_n=(28, 21.5), hand_f=(14.5, 29), cast=('hand_n', (28.5, 16.5)), eye=('head', (23.2, 10.2)),
                       tip=('hand_n', (28.5, 16.5)), attack=NOVICE_ATTACK, attack_fx=novice_attack_fx, heal=NOVICE_HEAL,
                       heal_fx=novice_heal_fx, death=kneel_death(), death_fx=death_fx, projectile='soul_flame', speed_px=22.5,
                       emit=lambda u: u.at(*u.attack_poses()[3], 'cast'))


def cast_fx(u, poses, i, B, F):
    """generic: soul light gathering at the cast point, then the flash and streaks as the bolt leaves"""
    P, A = poses[i]; p = u.at(P, A, 'cast'); g = u.cfg['glow']
    if P.get('charge'): charge_fx(F, p, P['charge'], u.cfg.get('charge_ramp', g))
    release_fx(F, add(p, u.cfg.get('release_dx', (0, 0))), i, u.cfg['hit'], u.cfg.get('release_ramp', g))


def heal_fx(u, poses, i, B, F):
    P, A = poses[i]
    if P.get('hk') is not None: heal_burst(F, u.at(P, A, 'cast'), P['hk'], u.cfg['glow'])


def lifted(rows, **k):
    """a heal table: the item is raised (rows give the hand and the rest), the light gathers and bursts"""
    return [dict(r, hk=j - 1 if j >= 1 else None) for j, r in enumerate(rows)]


# ---------------------------------------------------------------- the censer bearer
PL = 0.62                                                   # the censer's swing that hangs it plumb under the hand
CENSER_KW = dict(pivot=(28, 25.5), on='hand_n', key='cs', drop='drop_c')


SMOKE_KW = dict(on='pend', on_kw=CENSER_KW, pt=(34, 31), k=1.0, h=20, lag='smoke_lag', burn=True)


def censer_idle(t): return dict(cs=PL + 0.14 * math.sin(2 * math.pi * t), smoke_lag=(0.0, 0.0))
def censer_walk(t): return dict(cs=PL + 0.12 + 0.2 * math.sin(4 * math.pi * t - 1.2), smoke_lag=(-2.0, 0.5))


CENSER_ATTACK = [dict(cs=PL + 0.5, hn=(-1, 0), lean=-0.04, smoke_lag=(1, 0)),
                 dict(cs=PL + 0.95, hn=(-3, -1), lean=-0.08, charge=1, smoke_lag=(2, 0), flares=[('eye', 1)]),
                 dict(cs=PL - 0.2, hn=(0, -1), charge=2, smoke_lag=(-3, 1)),
                 dict(cs=PL - 1.45, hn=(3, -3), lean=0.1, smoke_lag=(-5, 2), opts=dict(smoke=False), nolicks=True),
                 dict(cs=PL - 1.1, hn=(2, -2), lean=0.06, opts=dict(smoke=False), nolicks=True),
                 dict(cs=PL - 0.35, hn=(1, -1), smoke_lag=(-2, 0)),
                 dict(cs=PL + 0.3, hn=(0, 0), smoke_lag=(1, 0)),
                 dict(cs=PL + 0.05)]
CENSER_HEAL = lifted([dict(cs=PL, hn=(0, -2)), dict(cs=PL + 0.5, hn=(-1, -6), lean=-0.04, hrot=-0.04),
                      dict(cs=PL - 0.4, hn=(0, -9), lean=-0.05, hrot=-0.05, smoke_lag=(-3, -1)),
                      dict(cs=PL - 0.9, hn=(1, -9), lean=-0.05, hrot=-0.05, smoke_lag=(-4, -2), flares=[('eye', 1)]),
                      dict(cs=PL + 0.2, hn=(0, -7), hrot=-0.04, smoke_lag=(2, -1)),
                      dict(cs=PL + 0.5, hn=(0, -4)), dict(cs=PL + 0.1, hn=(0, -2)), dict(cs=PL - 0.1)])


def censer_death():
    def ex(j, f, o):
        f['cs'] = PL + (0.3, -0.2, 0.2, 0, 0, 0, 0, 0)[j]
        if j >= 3: f['drop_c'] = ((31, 43.0 if j > 3 else 41.0), -1.18 if j > 3 else -0.6); o['smoke'] = j == 3; f['nolicks'] = j > 3
    return heap_death((1, 2), ex)


def acolyte_b():
    """Censer bearer: swings the censer back, then up and forward, and a ball of soul smoke flies off it"""
    return caster_unit('acolyte_b', D.acolyte_b, core=(19.5, 26), neck=(20, 15), ground=43.5, mid=19.5, waist=26, hem_w=8.5,
                       hand_n=(27.5, 24.5), hand_f=(14.5, 29), cast=('pend', (33.5, 33.5)), cast_kw=CENSER_KW, eye=('head', (23.5, 11.5)),
                       head_px=True,
                       tip=('pend', (33.5, 33.5)), tip_kw=CENSER_KW, idle=censer_idle, walk=censer_walk,
                       attack=CENSER_ATTACK, attack_fx=cast_fx, heal=CENSER_HEAL, heal_fx=heal_fx, death=censer_death(), death_fx=death_fx,
                       heap=dict(x=19.5, top=3, h=8, spread=0.3),
                       projectile='soul_smoke', speed_px=22.5, emit=lambda u: u.at(*u.attack_poses()[3], 'cast'))


# ---------------------------------------------------------------- the masked cultist
CULT_ATTACK = [dict(hn=(3, -5), wa_n=-0.5, hf=(0, -1)),
               dict(hn=(6, -8), wa_n=-0.2, hf=(0, -2), charge=1, lean=-0.03),
               dict(hn=(3, -6), wa_n=0.4, hf=(-2, -1), lean=-0.06, charge=2),
               dict(hn=(1, -2), wa_n=0.2, hf=(4, -3), wa_f=-0.45, lean=0.1, opts=dict(blood=False, drip=False)),
               dict(hn=(0, -1), hf=(3, -2), wa_f=-0.3, lean=0.06, opts=dict(blood=False, drip=False)),
               dict(hf=(1, -1), wa_f=-0.1, opts=dict(blood=False, drip=False)),
               dict(opts=dict(drip=False)),
               dict()]
CULT_HEAL = lifted([dict(hf=(0, -2)), dict(hf=(-1, -5), lean=-0.05, hrot=-0.12), dict(hf=(-1, -8), lean=-0.07, hrot=-0.16),
                    dict(hf=(-1, -8), lean=-0.07, hrot=-0.16), dict(hf=(-1, -6), hrot=-0.1), dict(hf=(0, -4)), dict(hf=(0, -2)), dict()])


def cult_death():
    D = kneel_death()
    for j, f in enumerate(D):
        if j >= 2: f['drop_n'] = ((27, 41.8), 0.12) if j >= 3 else None; f.setdefault('opts', {}).update(drip=False)
        if j >= 4: f['opts'].update(blood=False); f['spill'] = j - 3
    return D


def cult_death_fx(u, P, A, i, B, F):
    death_fx(u, P, A, i, B, F)
    k = P.get('spill')                                         # the bowl tips and the blood spreads on the ground
    if k:
        x = u.at(P, A, 'cast')[0]; G = u.G
        B.stroke([(x - 2 - k, G - 0.5), (x + 3 + 1.5 * k, G - 0.5)], 1.0, 'crimson', 2, **FL)
        if k >= 2: B.stroke([(x - 4 - k, G + 0.3), (x + 5 + 1.5 * k, G + 0.3)], 0.8, 'crimson', 1, **FL)


def acolyte_c():
    """Masked cultist: cuts across the bowl with the knife and flings the blood from it"""
    return caster_unit('acolyte_c', D.acolyte_c, core=(19.5, 26), neck=(20, 15), ground=43.5, mid=19.5, waist=26, hem_w=8.5,
                       hand_n=(20, 28.5), hand_f=(29, 21.5), cast=('hand_f', (31, 20)), eye=('head', (23.2, 10)),
                       tip=('hand_f', (31, 20)), attack=CULT_ATTACK, attack_fx=cast_fx, heal=CULT_HEAL, heal_fx=heal_fx,
                       death=cult_death(), death_fx=cult_death_fx, projectile='blood_bolt', speed_px=22.5, charge_ramp='sinew', release_ramp='crimson',
                       emit=lambda u: u.at(*u.attack_poses()[3], 'cast'))


# ================================================================ grave priests
CROOK = dict(pivot=(34.3, 24.5), key='drop_n', on='hand_n')
LANTERN_KW = dict(pivot=(42, 7), on='lie', on_kw=CROOK, key='lsw', drop='drop_l')


def priest_idle(t): return dict(lsw=0.1 * math.sin(2 * math.pi * t))
def priest_walk(t): return dict(lsw=0.12 + 0.16 * math.sin(4 * math.pi * t - 1.2))


PRIEST_ATTACK = [dict(hn=(-1, -3), wa_n=-0.1, lsw=0.2),
                 dict(hn=(-2, -6), wa_n=-0.25, lean=-0.06, lsw=0.45, charge=1),
                 dict(hn=(-2, -7), wa_n=-0.3, lean=-0.06, lsw=0.3, charge=2, flares=[('gem', 1)]),
                 dict(hn=(3, -4), wa_n=0.35, lean=0.1, lsw=-0.6),
                 dict(hn=(3, -3), wa_n=0.3, lean=0.06, lsw=-0.2),
                 dict(hn=(1, -1), wa_n=0.1, lsw=0.3),
                 dict(lsw=0.1),
                 dict(lsw=-0.05)]
PRIEST_HEAL = lifted([dict(hn=(0, -2)), dict(hn=(-1, -5), lean=-0.05, hrot=-0.03, lsw=0.2), dict(hn=(-1, -8), lean=-0.07, hrot=-0.04, lsw=0.1),
                      dict(hn=(-1, -8), lean=-0.07, hrot=-0.04, flares=[('gem', 2)]), dict(hn=(-1, -6), hrot=-0.03, lsw=-0.15),
                      dict(hn=(0, -4), lsw=0.1), dict(hn=(0, -2)), dict()])


def staff_death(lie, pend_key, pend_lie, extra=None):
    """kneels and slumps; the staff falls back behind it and what hangs on it lies on the ground"""
    D = kneel_death()
    for j, f in enumerate(D):
        o = f.setdefault('opts', {})
        if j == 1: f['hn'] = (0, -1)
        if j == 2: f['drop_n'] = lie[0]; f[pend_key] = 0.5
        if j >= 3: f['drop_n'] = lie[min(j - 2, len(lie) - 1)]
        if j >= 4: f['drop_' + pend_lie[0]] = pend_lie[1]
        if j == 3: f[pend_key] = 0.9
        if extra: extra(j, f, o)
    return D


def gravepriest_a():
    """High priest: raises the crook and thrusts it; the lantern flares and a soul orb flies from it"""
    def ex(j, f, o):
        o['lantern'] = True if j < 3 else 'dim' if j < 6 else False; o['gem'] = j < 3
        f['lsw'] = (0.2, -0.2, 0.5, 0.9, 0, 0, 0, 0)[j]
        if j == 1: f['hn'] = (0, -1)
        if j >= 2: f['drop_n'] = ((24.85, 25.6), -0.35) if j == 2 else ((12.7, 34.2), -0.9) if j == 3 else ((15, 50.0), -1.53)
        if j >= 4: f['drop_l'] = ((2, 48.0), -1.53)
        if j >= 3: f['drop_m'] = ((30, 42), 0.7) if j == 3 else ((33, 46.7), 1.45)
    return caster_unit('gravepriest_a', D.gravepriest_a, core=(22, 30), neck=(23, 19), ground=51.5, mid=21.5, waist=30, hem_w=11.5,
                       hand_n=(34.3, 24.5), hand_f=(15.5, 34), staff=True, cast=('pend', (42, 13.5)), cast_kw=LANTERN_KW,
                       eye=('head', (26, 13)), gem=('head', (22.4, 5)), tip=('pend', (42, 13.5)), tip_kw=LANTERN_KW,
                       idle=priest_idle, walk=priest_walk, attack=PRIEST_ATTACK, attack_fx=cast_fx, heal=PRIEST_HEAL, heal_fx=heal_fx,
                       death=heap_death((0, 3), ex), death_fx=death_fx, heap=dict(x=21.5, top=0, h=10, spread=0.3), projectile='soul_orb',
                       speed_px=20.0, grave_w=16, emit=lambda u: u.at(*u.attack_poses()[3], 'cast'))


# ---------------------------------------------------------------- the bone bishop
TOME = dict(on='body', pt=(38, 21), off='tome', turn='tome_a', drop='drop_t')


def bishop_idle(t): return dict(tome=(0, round(0.9 * math.sin(2 * math.pi * t))), pages_off=(0, round(0.7 * math.sin(2 * math.pi * t + 1.5))))
def bishop_walk(t): return dict(tome=(-1, round(0.9 * math.sin(4 * math.pi * t))), pages_off=(-1, round(0.7 * math.sin(4 * math.pi * t + 1.5))))


BISHOP_ATTACK = [dict(tome=(0, -1), hn=(1, -1), opts=dict(pages=5)),
                 dict(tome=(0, -3), hn=(2, -3), lean=-0.04, charge=1, opts=dict(pages=5), pages_off=(0, -1)),
                 dict(tome=(0, -4), tome_a=-0.1, hn=(3, -4), lean=-0.05, charge=2, opts=dict(pages=5), pages_off=(0, -2)),
                 dict(tome=(2, -3), tome_a=0.08, hn=(5, -3), lean=0.08, opts=dict(pages=5), pages_off=(1, -1)),
                 dict(tome=(1, -2), hn=(3, -2), lean=0.05, opts=dict(pages=4)),
                 dict(tome=(0, -1), hn=(1, -1)),
                 dict(tome=(0, 0)),
                 dict(tome=(0, 0))]
BISHOP_HEAL = lifted([dict(tome=(0, -1)), dict(tome=(0, -4), hn=(1, -4), hf=(0, -4), lean=-0.05, hrot=-0.03, opts=dict(pages=5)),
                      dict(tome=(0, -6), hn=(1, -6), hf=(0, -6), lean=-0.07, hrot=-0.04, opts=dict(pages=5), pages_off=(0, -2)),
                      dict(tome=(0, -6), hn=(1, -6), hf=(0, -6), lean=-0.07, hrot=-0.04, opts=dict(pages=5), pages_off=(0, -3)),
                      dict(tome=(0, -5), hn=(1, -4), hf=(0, -4), opts=dict(pages=5), pages_off=(0, -2)),
                      dict(tome=(0, -3), hn=(0, -2), hf=(0, -2)), dict(tome=(0, -1)), dict()])


def bishop_death():
    def ex(j, f, o):
        f['tome'] = (0, (0, 2, 5)[min(j, 2)])
        if j >= 3: f['drop_t'] = ((41, 46.2 if j == 3 else 45.2), 0.0 if j > 3 else 0.25); o['pages'] = 2 if j < 5 else 0; o['loose'] = False; f['pages_fall'] = j - 2
    return heap_death((1, 3), ex)


def bishop_death_fx(u, P, A, i, B, F):
    death_fx(u, P, A, i, B, F)
    k = P.get('pages_fall')                                    # the loose pages flutter down and lie on the ground
    if k:
        G = u.G
        for j, (x, y) in enumerate(((36, 12), (40.5, 10), (44, 13))):
            yy = min(G - 1, y + 10 + k * 9 + j * 2); xx = x + 2 * math.sin(k + j)
            B.poly([(xx, yy), (xx + 2.5, yy - 0.6), (xx + 2.8, yy + 0.8), (xx + 0.3, yy + 1.2)], 'linen', 4 if yy < G - 1 else 3, **FL)


def gravepriest_b():
    """Bone bishop: the floating tome rises and flares, and a burning page flies from it"""
    return caster_unit('gravepriest_b', D.gravepriest_b, core=(22, 30), neck=(23, 19), ground=51.5, mid=21.5, waist=30, hem_w=11.5,
                       hand_n=(32, 27.5), hand_f=(16.5, 33), cast=('ride', (44, 21)), cast_kw=TOME, eye=('head', (26, 13)),
                       tip=('ride', (44, 21)), tip_kw=TOME, idle=bishop_idle, walk=bishop_walk, attack=BISHOP_ATTACK, attack_fx=cast_fx,
                       heal=BISHOP_HEAL, heal_fx=heal_fx, death=bishop_death(), death_fx=bishop_death_fx, projectile='soul_page',
                       heap=dict(x=21.5, top=2, h=10, spread=0.3),
                       speed_px=20.0, grave_w=16, emit=lambda u: u.at(*u.attack_poses()[3], 'cast'))


# ---------------------------------------------------------------- the bell keeper
STAFF_B = dict(pivot=(34.5, 22), key='drop_n', on='hand_n')
BELL_KW = dict(pivot=(43, 5.5), on='lie', on_kw=STAFF_B, key='bsw', drop='drop_b')


def bell_idle(t): return dict(bsw=0.08 * math.sin(2 * math.pi * t), lnsw=0.1 * math.sin(2 * math.pi * t + 1))
def bell_walk(t): return dict(bsw=0.1 + 0.18 * math.sin(4 * math.pi * t - 1.2), lnsw=0.1 + 0.25 * math.sin(4 * math.pi * t - 1.6))


BELL_ATTACK = [dict(hn=(0, -2), bsw=0.3),
               dict(hn=(-1, -4), wa_n=-0.15, bsw=0.75, charge=1, opts=dict(clapper=-1)),
               dict(hn=(1, -5), wa_n=0.1, bsw=-0.3, charge=2, opts=dict(clapper=1)),
               dict(hn=(3, -4), wa_n=0.25, bsw=-0.95, lean=0.08, opts=dict(clapper=1)),
               dict(hn=(2, -3), wa_n=0.15, bsw=-0.3, opts=dict(clapper=-1)),
               dict(hn=(1, -1), bsw=0.4),
               dict(bsw=0.15),
               dict(bsw=-0.05)]
BELL_HEAL = lifted([dict(hn=(0, -2), bsw=0.2), dict(hn=(-1, -5), lean=-0.05, hrot=-0.1, bsw=0.6), dict(hn=(-1, -8), lean=-0.07, hrot=-0.14, bsw=-0.5, opts=dict(clapper=1)),
                    dict(hn=(-1, -8), lean=-0.07, hrot=-0.14, bsw=0.5, opts=dict(clapper=-1)), dict(hn=(-1, -6), bsw=-0.3, opts=dict(clapper=1)),
                    dict(hn=(0, -4), bsw=0.2), dict(hn=(0, -2), bsw=-0.1), dict()])


def gravepriest_c():
    """Bell keeper: swings the bell staff so the bell tolls, and the toll rolls out at the target"""
    def ex(j, f, o):
        o['lantern'] = True if j < 3 else 'dim' if j < 6 else False; f['lnsw'] = (0.3, -0.3, 0.4, 0.2, 0.1, 0, 0, 0)[j]
    lie = [((24.2, 23.5), -0.35), ((11.2, 33.3), -0.9), ((14, 50.2), -1.53)]   # tips back over its foot, then lies on the ground
    return caster_unit('gravepriest_c', D.gravepriest_c, core=(22, 30), neck=(23, 19), ground=51.5, mid=22, waist=30, hem_w=11,
                       hand_n=(34.5, 22), hand_f=(16.5, 33), staff=True, cast=('pend', (43, 10)), cast_kw=BELL_KW,
                       eye=('head', (25.5, 12.5)), tip=('pend', (43, 10)), tip_kw=BELL_KW, idle=bell_idle, walk=bell_walk,
                       attack=BELL_ATTACK, attack_fx=cast_fx, heal=BELL_HEAL, heal_fx=heal_fx,
                       death=staff_death(lie, 'bsw', ('b', ((0, 47.5), -1.53)), ex), death_fx=death_fx, projectile='toll',
                       speed_px=20.0, grave_w=16, emit=lambda u: u.at(*u.attack_poses()[3], 'cast'))


UNITS = dict(acolyte_a=acolyte_a, acolyte_b=acolyte_b, acolyte_c=acolyte_c,
             gravepriest_a=gravepriest_a, gravepriest_b=gravepriest_b, gravepriest_c=gravepriest_c)
