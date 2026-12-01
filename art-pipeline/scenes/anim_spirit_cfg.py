"""Per-unit settings for the floating spirits (scenes/anim_spirit.py): the wisps and the wraiths."""
import math
from scenes import undead_designs as D
from scenes.anim_spirit import SpiritUnit, flare_at, clamp
from scenes.anim_units import star, sparks, streaks
from scenes.anim_skel import add, sub, s
from scenes.undead import FL

Z = (0, 0)


def spirit_unit(key, fn, **cfg):
    base = dict(fps=dict(idle=8, walk=10, attack=12, death=10, spawn=10), hit=3, flash_r=4, glow='glow_soul', float=True)
    base.update(cfg)
    return SpiritUnit(key, fn, **base)


# ================================================================ wisps: stray souls, floating, throwing soul fire
def wisp_idle(t):
    return dict(opts=dict(eyes='shut' if abs(t - 0.625) < 0.01 else 'open'))


def wisp_attack(cast):
    """gathers itself and draws back, a ball of soul fire swells in front of it, it lunges and the fire leaves (the
    projectile, on the hit frame), recoils and settles"""
    return [dict(root=(-1, 0), lean=-0.06, squash=(1.04, 0.96), flick=0.9, flares=[(cast, 0)]),
            dict(root=(-2, 0), lean=-0.16, stretch=0.18, flick=1.1, flares=[(cast, 1)], opts=dict(eyes='shut', mouth=2)),
            dict(root=(-3, -1), lean=-0.22, stretch=0.25, flick=1.2, flares=[(cast, 2)], opts=dict(mouth=2), charge=1),
            dict(root=(2, 0), lean=0.24, squash=(1.12, 0.9), sweep=0.35, flick=1.0, opts=dict(mouth=2), release=True),
            dict(root=(1, 0), lean=0.12, sweep=0.2, flick=0.9, opts=dict(mouth=1)),
            dict(root=(0, 0), lean=0.04, flick=0.8),
            dict(root=(0, 0), lean=0.0, flick=0.7),
            dict(root=(0, 0))]


def wisp_attack_fx(u, poses, i, B, F):
    """the charge in front of it, then the flash and streaks as the soul fire leaves"""
    P, A = poses[i]; p = u.at(P, A, 'cast'); g = u.cfg['glow']
    if P.get('charge'):
        F.ellipse(p, 1.8, 1.8, g, 4, shade='grad', gdir=(0, -1), grange=(3, 5), jag=0.2, line=False); F.pix([p], g, 5)
    if P.get('release'):
        star(F, add(p, (2, 0)), r=4); streaks(F, add(p, (-6, 0)), add(p, (2, 0)), n=3, w=3.0, seed=7, ramp=g)
    if i == 4: sparks(F, add(p, (3, 0)), 0, 4, seed=11, spread=(-0.6, 0.6), dist0=2, rise=0.5)


def wisp_death(fade=True):
    """it flares and shudders, then gutters out like a candle: the flame sinks and shrinks into a last ember that
    winks out, sparks bursting off it and a thread of soul smoke rising (nothing is left of a wisp: the last frame
    is empty)"""
    return [dict(flick=1.3, stretch=0.2, squash=(0.92, 1.08), opts=dict(eyes='open', mouth=2), burst=0),
            dict(root=(-1, 0), flick=1.6, stretch=0.35, scale=0.95, opts=dict(eyes='shut', mouth=2), burst=1),
            dict(root=(0, 1), flick=1.2, scale=0.78, squash=(1.1, 0.85), opts=dict(eyes='shut', mouth=0), keep=0.9, burst=2),
            dict(root=(0, 2), flick=1.0, scale=0.58, squash=(1.15, 0.8), opts=dict(eyes='shut', mouth=0), keep=0.8, burst=3),
            dict(root=(0, 3), flick=0.8, scale=0.4, opts=dict(face=False), keep=0.7, burst=4),
            dict(root=(0, 4), flick=0.6, scale=0.24, opts=dict(face=False), keep=0.0, burst=5, ember=2),
            dict(root=(0, 5), scale=0.12, opts=dict(face=False), keep=0.0, burst=6, ember=1),
            dict(root=(0, 5), scale=0.05, opts=dict(face=False), keep=0.0, burst=7)]


def wisp_death_fx(u, P, A, i, B, F):
    c = u.cfg['core']; p = A['_T']['body'](c); g = u.cfg['glow']; k = P.get('burst', 0)
    if k >= 1: sparks(F, p, k - 1, 7 - k, seed=31 + k, spread=(-math.pi, 0.2), dist0=2, rise=1.5)
    for j in range(min(k, 4)):                                         # a last thread of soul smoke curling up off it
        y = p[1] - 3 - j * 3 - k * 1.5; x = p[0] + 1.2 * math.sin(j * 1.3 + k * 0.8)
        if k < 7: F.pix([(x, y)], g, 2 if j < 2 else 1)
    if k == 0: F.pix([(p[0] - 5, p[1] - 3), (p[0] + 5, p[1] - 2), (p[0] - 1, p[1] - 9)], g, 4)
    e = P.get('ember')                                                 # the last ember, dimming
    if e == 2: x, y = round(p[0]), round(p[1]); F.pix([(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)], g, 4); F.pix([(x, y)], g, 5)
    if e == 1: F.pix([(round(p[0]) + 0.5, round(p[1]) + 1.5)], g, 3)


def wisp_rise(cx, G, d=10):
    """soul light pours out of the grave and a small flame climbs out of it, swelling to its full size as it rises"""
    return [dict(h=2.5, open=0.0),
            dict(h=3.2, open=0.4, burst=0, glowup=0.4),
            dict(h=3.4, open=0.8, burst=1, glowup=0.8, root=(0, d), scale=0.3, keep=0.45, opts=dict(eyes='shut', face=False)),
            dict(h=3.4, open=1.0, burst=2, glowup=0.6, root=(0, d * 0.6), scale=0.55, keep=0.65, opts=dict(eyes='shut', mouth=0)),
            dict(h=3.2, open=1.0, glowup=0.3, root=(0, d * 0.35), scale=0.8, keep=0.85, stretch=0.2, opts=dict(eyes='shut')),
            dict(h=2.8, open=1.0, root=(0, d * 0.15), scale=0.95, flares=[('eye', 2)], opts=dict(mouth=2)),
            dict(h=2.2, open=1.0, root=(0, -1), flares=[('eye', 1)]),
            dict(h=1.5, open=1.0, root=(0, 0)),
            dict(h=0.8, open=1.0, fade=0.5, root=(0, 0)),
            None]


def wisp_air(shut=True):
    """no grave for a soul: specks of soul light drift in from all around and swirl together, wink into a spark, and the
    spark blooms into the flame, small and dim at first, swelling to its size (the last frame is idle's first)"""
    sh = dict(eyes='shut', face=False) if shut else {}; sh2 = dict(eyes='shut') if shut else {}
    return [dict(gather=0.0),
            dict(gather=0.3),
            dict(gather=0.62, spark=1),
            dict(gather=0.9, spark=2, star=3),
            dict(body=True, scale=0.35, keep=0.6, bloom=0.0, opts=dict(sh)),
            dict(body=True, scale=0.65, keep=0.85, bloom=0.5, opts=dict(sh2)),
            dict(body=True, scale=0.92, bloom=1.0),
            dict(body=True, scale=1.05, flares=[('eye', 2)], opts=dict(mouth=2)),
            dict(body=True, scale=1.0, flares=[('eye', 1)]),
            None]


SKULL_AIR = [dict(gather=0.0),        # the skull can't grow: it fades in out of the spark, dark, and the soul fire catches on it
             dict(gather=0.3),
             dict(gather=0.62, spark=1),
             dict(gather=0.9, spark=2, star=3),
             dict(body=True, keep=0.4, fire=0.0, bloom=0.0, opts=dict(eye=None, jaw=0)),
             dict(body=True, keep=0.75, fire=0.2, bloom=0.5, flares=[('eye', 1)], opts=dict(jaw=1)),
             dict(body=True, fire=0.55, bloom=1.0, opts=dict(jaw=2)),
             dict(body=True, fire=0.85, flick=1.2, flares=[('eye', 2)], opts=dict(jaw=2)),
             dict(body=True, fire=1.0),
             None]


def wisp_unit(key, fn, **cfg):
    base = dict(bob=1.0, glide_lean=0.14, glide_trail=0.35, glide_sweep=0.25, idle=wisp_idle, attack_fx=wisp_attack_fx,
                death_fx=wisp_death_fx, ranged=True, grave_w=10, speed_px=37.5)
    base.update(cfg)
    u = spirit_unit(key, fn, **base)
    u.cfg.setdefault('rise', wisp_rise(u.mid, u.G))
    u.cfg.setdefault('air', wisp_air())
    return u


def wisp_a():
    """Soul flame: a teardrop of soul fire with a calm little face"""
    cast = 'cast'
    FK = dict(base=(15.5, 22), h=19, burn=True)
    return wisp_unit('wisp_a', D.wisp_a, core=(15.5, 15), neck=(15.6, 17), ground=31.5, mid=14.5,
                     cast=('head', (21, 17)), eye=('head', (17.5, 16.5)), tip=('head', (21, 17)),
                     attack=wisp_attack(cast), death=wisp_death(), projectile='soul_flame',
                     emit=lambda u: u.at(*u.attack_poses()[3], 'cast'))


SKULL_DEATH = [   # the soul fire flares and dies, and the skull it carried drops to the ground, bounces and lies there dark
    dict(flick=1.4, stretch=0.25, flares=[('eye', 2)], opts=dict(jaw=2), burst=0),
    dict(root=(-1, 0), flick=1.6, stretch=0.4, fire=0.85, opts=dict(jaw=2), burst=1),
    dict(root=(0, 2), fire=0.55, flick=1.2, opts=dict(jaw=1), burst=2),
    dict(root=(0, 4), fire=0.25, flick=1.0, opts=dict(jaw=1, eye=None), burst=3),
    dict(root=(1, 6), fire=0.0, opts=dict(jaw=0, eye=None), burst=4, dust=1),
    dict(root=(1, 4), fire=0.0, opts=dict(jaw=1, eye=None), burst=5),
    dict(root=(2, 6), fire=0.0, opts=dict(jaw=1, eye=None), burst=6, dust=2),
    dict(root=(2, 6), fire=0.0, opts=dict(jaw=1, eye=None), burst=7)]


def skull_death_fx(u, P, A, i, B, F):
    wisp_death_fx(u, P, A, i, B, F)
    if P.get('dust'):                                                  # where the skull hits the ground
        x = A['_T']['body'](u.cfg['core'])[0]; G = u.G
        k = P['dust']; F.pix([(x - 4 - k, G - 0.5), (x + 5 + k, G - 0.5), (x - 5 - k, G - 1.5 - (k == 1)), (x + 6 + k, G - 2)], 'bone', 2 if k == 1 else 1)


SKULL_RISE = [dict(h=2.5, open=0.0),
              dict(h=3.2, open=0.4, burst=0, glowup=0.4),
              dict(h=3.4, open=0.8, burst=1, glowup=0.8, root=(0, 13), fire=0.0, opts=dict(eye=None, jaw=0)),
              dict(h=3.4, open=1.0, burst=2, glowup=0.6, root=(0, 9), fire=0.2, flares=[('eye', 1)], opts=dict(jaw=1)),
              dict(h=3.2, open=1.0, glowup=0.3, root=(0, 5), fire=0.5, stretch=0.2, opts=dict(jaw=2)),
              dict(h=2.8, open=1.0, root=(0, 2), fire=0.8, flares=[('eye', 2)], opts=dict(jaw=2)),
              dict(h=2.2, open=1.0, root=(0, -1), fire=1.0),
              dict(h=1.5, open=1.0, root=(0, 0)),
              dict(h=0.8, open=1.0, fade=0.5, root=(0, 0)),
              None]


def wisp_b():
    """Skull lantern: a small skull wreathed in soul fire, the flames streaming back off it"""
    FL_ = [dict(anchor=(14 + dx, 15 + dy), tip=(2 + dx * 0.5, 9 + dy - i * 1.5), k=1.1, tk=-1.3, ph=i * 1.1, burn=True)
           for i, (dx, dy) in enumerate(((-2, -1), (0, -3), (2, -3.5)))]
    return wisp_unit('wisp_b', D.wisp_b, core=(15.5, 18), neck=(16.5, 19), ground=31.5, mid=14.5,
                     cast=('head', (22, 20)), eye=('head', (18.5, 18)), tip=('head', (22, 20)),
                     attack=wisp_attack('cast'), death=SKULL_DEATH, death_fx=skull_death_fx, projectile='skull_fire', fire_at=(16.5, 20),
                     idle=lambda t: dict(opts=dict(jaw=1 + (1 if abs(t - 0.5) < 0.01 else 0))),
                     emit=lambda u: u.at(*u.attack_poses()[3], 'cast'), rise=SKULL_RISE, air=SKULL_AIR)


def spark_attack():
    """the Lost soul draws the spark in to its chest, then thrusts its cupped hands out and lets it fly; a new spark
    kindles in its hands as it settles"""
    T = wisp_attack('cast')
    for f, hn, sp in zip(T, [(-1, 0), (-3, 0.5), (-4, 1), (3, -1), (2, -0.5), (0.5, 0), (0, 0), (0, 0)],
                         [True, True, True, False, False, True, True, True]):
        f['hn'] = hn; f.setdefault('opts', {}); f['opts'] = dict(f['opts'], spark=sp)
    T[5]['flares'] = [('cast', 1)]
    for f in T: f['opts'].pop('mouth', None)
    return T


def wisp_c():
    """Lost soul: a tiny hooded ghost cupping a soul spark in its hands"""
    return wisp_unit('wisp_c', D.wisp_c, core=(13.5, 15), neck=(13.5, 12), hand_n=(22, 19), hand_f=(21.5, 18), follow=('f', (21.5, 18)), ground=31.5, mid=13,
                     glow='glow_soul', cast=('hand_n', (23.5, 17.5)), eye=('head', (17, 11)), tip=('hand_n', (23.5, 17.5)),
                     attack=spark_attack(), death=wisp_death(), projectile='soul_spark', air=wisp_air(shut=False),
                     emit=lambda u: u.at(*u.attack_poses()[3], 'cast'))


UNITS = dict(wisp_a=wisp_a, wisp_b=wisp_b, wisp_c=wisp_c)


# ================================================================ wraiths: the spirits that hunt in the front line
from scenes.anim_skel import crescent                                  # noqa: E402


def wraith_unit(key, fn, **cfg):
    base = dict(bob=1.0, glide_lean=0.08, glide_trail=0.45, glide_sweep=0.2, grave_w=13, speed_px=32.5, glow='glow_soul')
    base.update(cfg)
    return spirit_unit(key, fn, **base)


def wraith_rise(d=30):
    """the grave heaves and ghost light pours out of it; the hood comes up first and it rises out of the earth,
    dim and thin at first, gathering itself as it comes (the last frame is idle's first)"""
    return [dict(h=2.5, open=0.0),
            dict(h=3.2, open=0.4, burst=0, glowup=0.5),
            dict(h=3.5, open=0.8, burst=1, glowup=0.9, root=(0, d), keep=0.55, opts=dict(eye=None)),
            dict(h=3.5, open=1.0, burst=2, glowup=0.6, root=(0, d * 0.66), keep=0.7, flares=[('eye', 1)], lean=0.1),
            dict(h=3.3, open=1.0, glowup=0.3, root=(0, d * 0.4), keep=0.85, lean=0.12, trail=0.3),
            dict(h=3.0, open=1.0, root=(0, d * 0.18), keep=0.95, lean=0.06, trail=0.2, flares=[('eye', 2)]),
            dict(h=2.4, open=1.0, root=(0, d * 0.05), lean=0.02),
            dict(h=1.6, open=1.0, root=(0, -1)),
            dict(h=0.8, open=1.0, fade=0.5, root=(0, 0)),
            None]


def wraith_mist(eye2=2):
    """no grave for a wraith either: cold ghost mist gathers on the spot and winds itself up into a turning column; the
    wraith condenses inside it from the hood down, the eyes kindle, and the mist unwinds and thins away (the last frame
    is idle's first)"""
    return [dict(m=0.3),
            dict(m=0.6),
            dict(m=1.0, r=0.15, keep=0.6, opts=dict(eye=None)),
            dict(m=0.9, r=0.4, keep=0.75, flares=[('eye', 1)]),
            dict(m=0.7, r=0.65, keep=0.85, trail=0.2),
            dict(m=0.5, r=0.9, keep=0.95, trail=0.3, wide=1.2),
            dict(m=0.3, r=1.1, flares=[('eye', eye2)], wide=1.4),
            dict(m=0.15, r=1.1, wide=1.6),
            dict(r=1.1),
            None]


def swing_fx(pivot_pt, tip_pt, frames, r_in=0.55, ramp='glow_soul'):
    """the smear of a big swing: the band the blade swept between the previous frame and this one (frames: which
    frames smear, how strong), a hit flash at the blade on the hit frame"""
    def fx(u, poses, i, B, F):
        if i not in frames or i == 0: return
        (P0, A0), (P1, A1) = poses[i - 1], poses[i]
        h = A1['_T']['hand_n'](pivot_pt); t0 = A0['_T']['hand_n'](tip_pt); t1 = A1['_T']['hand_n'](tip_pt)
        r = math.hypot(t1[0] - h[0], t1[1] - h[1]); a0 = math.atan2(t0[1] - h[1], t0[0] - h[0]); a1 = math.atan2(t1[1] - h[1], t1[0] - h[0])
        if a1 < a0: a1 += 2 * math.pi
        if frames[i] > 0: crescent(F, h, r * r_in, r, a0, a1, lead=frames[i], ramp=ramp)
        if i == u.cfg['hit']: star(F, t1, r=u.cfg.get('flash_r', 5))
    return fx


REAP = [dict(root=(-1, 0), lean=-0.1, wa_n=-0.35, hn=(-2, -2), trail=0.1),
        dict(root=(-2, -1), lean=-0.2, wa_n=-1.1, hn=(-4, -6), trail=0.2, flares=[('eye', 1)]),
        dict(root=(1, 0), lean=0.05, wa_n=0.15, hn=(2, -3), trail=0.0),
        dict(root=(3, 1), lean=0.25, wa_n=1.2, hn=(6, 2), trail=-0.2),
        dict(root=(3, 1), lean=0.28, wa_n=1.6, hn=(5, 5), trail=-0.25),
        dict(root=(2, 0), lean=0.15, wa_n=0.8, hn=(3, 2), trail=-0.1),
        dict(root=(1, 0), lean=0.05, wa_n=0.2, hn=(1, 0)),
        dict(root=(0, 0))]


def reaper_death(lie):
    """the hood snaps back and the eyes flare; the scythe slips from the bone hands and falls; with nothing left
    inside it the cloak drops into a heap on the ground, the ghost light leaking out of it and fading"""
    return [dict(root=(-2, -1), lean=-0.15, hrot=-0.2, wa_n=-0.3, flares=[('eye', 2)]),
            dict(root=(-1, 0), lean=-0.05, hrot=-0.1, wa_n=0.1, crumple=0.05, opts=dict(eye=None)),
            dict(crumple=0.25, hrot=0.15, drop_n=lie[0], opts=dict(eye=None)),
            dict(crumple=0.5, hrot=0.3, drop_n=lie[1], opts=dict(eye=None)),
            dict(crumple=0.8, hrot=0.45, drop_n=lie[2], opts=dict(eye=None), dust=1),
            dict(crumple=0.95, hrot=0.5, drop_n=lie[2], opts=dict(eye=None)),
            dict(crumple=1.0, hrot=0.5, drop_n=lie[2], opts=dict(eye=None)),
            dict(crumple=1.0, hrot=0.5, drop_n=lie[2], opts=dict(eye=None))]


def wraith_death_fx(u, P, A, i, B, F):
    """ghost light leaking out of the falling cloak and rising away"""
    c = A['_T']['body'](u.cfg['core']); g = 'glow_ghost'
    if 1 <= i <= 6:
        sparks(F, c, i - 1, 6, seed=50 + i, spread=(-2.6, -0.5), dist0=3, rise=2.0)
    if P.get('dust'): F.pix([(c[0] - 12, u.G - 0.5), (c[0] + 13, u.G - 1), (c[0] - 14, u.G - 1.5)], 'bone', 2)


def wraith_a():
    """Reaper: a tattered hood fading to ghost light below the waist, both bone hands on a scythe"""
    L = lambda k: (24 + 6 * k, 29 - 8.5 * k)
    lie = [((28, 16.5), -0.6), ((24, 25.7), -1.4), ((19, 48.4), -2.185)]   # the scythe tips back, its butt sliding out along the ground, and lies flat
    return wraith_unit('wraith_a', D.wraith_a, core=(24, 22), neck=(23, 15), hand_n=L(1), hand_f=L(0), follow=('f', L(0)), ground=49.5,
                       mid=24, eye=('head', (26, 11)), tip=('hand_n', (48.5, 13.6)), attack=REAP, hit=3,
                       attack_fx=swing_fx(L(1), (48.5, 13.6), {2: 0.5, 3: 1.0, 4: 0.6}), heap=dict(top=5, h=6, spread=0.5),
                       death=reaper_death(lie), death_fx=wraith_death_fx, rise=wraith_rise(), mist=wraith_mist(), height=46, flash_r=5)


UNITS.update(wraith_a=wraith_a)


# ---------------------------------------------------------------- the banshee: she wails
def rings(t, n=3, r0=3.5, dr=2.5, tone0=4):
    """the wail's rings, drifting outward (t: 0-1 over one ring's spacing) and dimming as they spread"""
    out = []
    for k in range(n):
        r = r0 + dr * (k + t); tn = int(round(tone0 - (k + t) * (tone0 - 1) / n))
        if tn >= 1: out.append((r, tn))
    return tuple(out)


def banshee_idle(t):
    return dict(opts=dict(rings=rings((t * 2) % 1), mouth=1.0 + 0.1 * s(2 * t)), hn=(0.5 * s(t - 0.2), 0.4 * s(t - 0.4)), hf=(-0.4 * s(t), 0.3 * s(t - 0.3)))


def banshee_walk(t):
    return dict(opts=dict(rings=rings((t * 2) % 1, n=2), mouth=0.9), hn=(1, -0.5), hf=(-1, 0.5))


SCREAM = [dict(root=(-1, 0), lean=-0.08, hrot=-0.12, opts=dict(rings=(), mouth=0.6), hn=(-1, 0), trail=0.1),
          dict(root=(-2, -1), lean=-0.18, hrot=-0.3, opts=dict(rings=(), mouth=0.8), hn=(-4, -2), trail=0.25, flow=1.3, flares=[('eye', 1)]),
          dict(root=(2, 0), lean=0.14, hrot=0.08, opts=dict(rings=((3.5, 5),), mouth=1.4), hn=(2, 0), trail=0.5),
          dict(root=(3, 0), lean=0.2, hrot=0.1, opts=dict(rings=((4, 5), (7.5, 5), (11, 4), (14.5, 3), (18, 2)), mouth=1.7), hn=(4, 1), trail=0.7,
               flow=1.5, flares=[('eye', 2)]),
          dict(root=(3, 0), lean=0.18, hrot=0.08, opts=dict(rings=((9, 4), (13, 3), (17, 3), (21, 2), (25, 1)), mouth=1.5), hn=(3, 1), trail=0.6, flow=1.3),
          dict(root=(2, 0), lean=0.1, opts=dict(rings=((15, 2), (20, 1), (25, 1)), mouth=1.1), hn=(2, 0), trail=0.3),
          dict(root=(1, 0), lean=0.04, opts=dict(rings=((3.5, 3),), mouth=1.0), hn=(1, 0)),
          dict(root=(0, 0))]


def banshee_fx(u, poses, i, B, F):
    if i == u.cfg['hit']:
        P, A = poses[i]; p = u.at(P, A, 'tip'); star(F, p, r=4, core='glow_ghost')


BANSHEE_DEATH = [   # a last shriek, then she comes apart into wisps that stream up and away; nothing is left
    dict(nodrift=True, root=(-2, -1), lean=-0.2, hrot=-0.35, flow=1.6, trail=0.4, opts=dict(rings=((4, 5), (7.5, 4), (11, 3)), mouth=1.8), flares=[('eye', 2)]),
    dict(nodrift=True, root=(-1, -2), lean=-0.15, hrot=-0.3, flow=1.8, trail=0.6, opts=dict(rings=((8, 4), (12, 3), (16, 2)), mouth=1.6), keep=0.9),
    dict(nodrift=True, root=(0, -4), lean=-0.1, hrot=-0.25, flow=2.0, trail=0.8, opts=dict(rings=((14, 2), (19, 1)), mouth=1.3, eye=None), keep=0.75),
    dict(nodrift=True, root=(0, -6), lean=-0.05, hrot=-0.2, flow=2.2, trail=1.0, opts=dict(rings=(), mouth=1.0, eye=None), keep=0.6),
    dict(nodrift=True, root=(0, -8), flow=2.4, trail=1.1, opts=dict(rings=(), mouth=0.8, eye=None), keep=0.45),
    dict(nodrift=True, root=(0, -10), flow=2.6, trail=1.2, opts=dict(rings=(), mouth=0.6, eye=None), keep=0.3),
    dict(nodrift=True, root=(0, -12), flow=2.8, trail=1.3, opts=dict(rings=(), eye=None), keep=0.15),
    dict(nodrift=True, root=(0, -13), opts=dict(rings=(), eye=None), keep=0.0)]


def wraith_b():
    """Banshee: a gaunt ghost woman mid-wail, hair and gown streaming"""
    return wraith_unit('wraith_b', D.wraith_b, core=(26, 21), neck=(28, 13), hand_n=(39, 19), hand_f=(12, 25), ground=47.5, mid=24,
                       eye=('head', (33, 8.3)), tip=('head', (50, 12.6)), attack=SCREAM, hit=3, attack_fx=banshee_fx,
                       idle=banshee_idle, walk=banshee_walk, glow='glow_ghost',
                       death=BANSHEE_DEATH, death_fx=wraith_death_fx, rise=wraith_rise(28), mist=wraith_mist(), height=44, wisp_in_death=True)


# ---------------------------------------------------------------- the lantern bearer: swings the lantern on its staff
def bearer_idle(t):
    return dict(swing=0.12 * s(t - 0.1), wa_n=0.03 * s(t - 0.2))


def bearer_walk(t):
    return dict(swing=0.25 + 0.12 * s(2 * t - 0.3), wa_n=0.06)


BEARER_SWING = [dict(root=(-1, 0), lean=-0.06, wa_n=-0.15, hn=(-1, -1), swing=-0.15),
                dict(root=(-2, -1), lean=-0.15, wa_n=-0.4, hn=(-3, -3), swing=-0.45, flares=[('eye', 1)]),
                dict(root=(1, 0), lean=0.08, wa_n=0.3, hn=(2, -2), swing=0.55),
                dict(root=(3, 1), lean=0.2, wa_n=0.8, hn=(5, 1), swing=-0.6),
                dict(root=(3, 1), lean=0.22, wa_n=0.85, hn=(5, 2), swing=-0.2),
                dict(root=(2, 0), lean=0.12, wa_n=0.45, hn=(3, 1), swing=0.3),
                dict(root=(1, 0), lean=0.04, wa_n=0.15, hn=(1, 0), swing=0.1),
                dict(root=(0, 0), swing=-0.05)]


def bearer_fx(u, poses, i, B, F):
    P, A = poses[i]; p = u.at(P, A, 'tip')
    if i in (2, 3) and i > 0:
        q = u.at(*poses[i - 1], 'tip'); streaks(F, q, p, n=3, w=3.0, seed=5 + i)
    if i == u.cfg['hit']: star(F, p, r=4)
    if i == 4: sparks(F, p, 0, 5, seed=21, spread=(-2.5, 0.5), dist0=2, rise=1.0)


def bearer_death(lie):
    return [dict(root=(-2, -1), lean=-0.15, hrot=-0.2, wa_n=-0.2, swing=-0.4, flares=[('eye', 2)]),
            dict(root=(-1, 0), lean=-0.05, hrot=-0.1, wa_n=0.05, swing=0.3, crumple=0.05, opts=dict(eye=None)),
            dict(crumple=0.25, hrot=0.15, drop_n=lie[0][0], swing=0.6, opts=dict(eye=None)),
            dict(crumple=0.5, hrot=0.3, drop_n=lie[1][0], drop_l=lie[1][1], opts=dict(eye=None, lantern='dim')),
            dict(crumple=0.8, hrot=0.45, drop_n=lie[2][0], drop_l=lie[2][1], opts=dict(eye=None, lantern='dim'), dust=1),
            dict(crumple=0.95, hrot=0.5, drop_n=lie[2][0], drop_l=lie[2][1], opts=dict(eye=None, lantern='dim')),
            dict(crumple=1.0, hrot=0.5, drop_n=lie[2][0], drop_l=lie[2][1], opts=dict(eye=None, lantern=False)),
            dict(crumple=1.0, hrot=0.5, drop_n=lie[2][0], drop_l=lie[2][1], opts=dict(eye=None, lantern=False))]


def wraith_c():
    """Lantern bearer: stooped and chained, a hooked staff with a soul lantern swinging from it"""
    st = (31, 21)
    lie = [(((32, 26), 0.35), None), (((36, 38), 0.95), ((44, 47), 1.2)), (((39, 49.4), 1.68), ((48, 49.6), 1.5708))]
    return wraith_unit('wraith_c', D.wraith_c, core=(22, 24), neck=(23, 16), hand_n=st, hand_f=(21, 29.5), ground=51.5, mid=22,
                       eye=('head', (27, 11)), tip=('pend', (41.5, 13.5)),
                       tip_kw=dict(pivot=(41.5, 5.5), on='lie', on_kw=dict(pivot=st, key='drop_n', on='hand_n')),
                       attack=BEARER_SWING, hit=3, attack_fx=bearer_fx, idle=bearer_idle, walk=bearer_walk,
                       heap=dict(top=6, h=6, spread=0.5), death=bearer_death(lie), death_fx=wraith_death_fx, rise=wraith_rise(30), mist=wraith_mist(), height=48)


UNITS.update(wraith_b=wraith_b, wraith_c=wraith_c)
