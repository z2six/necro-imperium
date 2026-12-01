"""Per-unit settings for the four-legged flesh (scenes/anim_quad.py): the ghouls and the bile ghouls.

Pose keys (all optional, offsets from the design as drawn): root (the whole body), rear and front (the hips and the
shoulders on their own: pitch and spine flex), arch (the back humps up), head (from the end of the neck) and hrot
(the head turning), jaw (opens + / shuts -), feet (each foot's offset from where it stands in the design; 'ride'
lists feet that move with the shoulders instead, like raised claws), abs (a foot put at a design point), fa (a hind
foot's angle), leash/whip/wave (a trailing chain), sac/sac_s (a bile sac's swing and squash)."""
from scenes import undead_designs as D
from scenes.anim_quad import QuadUnit
from scenes.anim_skel import add, s as sn

Z = (0, 0)


def ghoul_unit(key, fn, **cfg):
    base = dict(stride=14.7, duty=0.4, fps=dict(idle=8, walk=12, attack=12, death=10, spawn=10), hit=3, flash_r=4)
    base.update(cfg)
    return QuadUnit(key, fn, **base)


def feet(hf=Z, hn=Z, ff=Z, fn=Z): return dict(hf=hf, hn=hn, ff=ff, fn=fn)


# the pounce and bite: gather, coil, spring with the claws out, the jaws snap shut on the hit, worry it, tear free
POUNCE = [
    dict(root=(-1, 0.5), rear=(0, 1.5), front=(0, 1.5), arch=0.8, head=(-1, 1), hrot=0.1, jaw=-1.5, flare=1),
    dict(root=(-2.5, 1.5), rear=(0, 2.5), front=(-0.5, 3), arch=1.5, head=(-1.5, 1.5), hrot=0.15, jaw=1.0, flare=2),
    dict(root=(4, -2), front=(2, -4), arch=-0.5, head=(1.5, -1), hrot=-0.25, jaw=3.0, feet=feet(hn=(-1, 0), ff=(9, -8), fn=(8, -6)), smear=True),
    dict(root=(8, -0.5), rear=(0, -0.5), front=(1, -1.5), head=(2, -1), hrot=-0.05, jaw=-2.0, feet=feet((5, -2), (4, -3), (12, -3), (11, 0)), smear=True),
    dict(root=(8, 0.5), rear=(0, 0.5), front=(0, -0.5), head=(2.5, -0.5), hrot=0.18, jaw=-2.0, feet=feet((6, 0), (5, 0), (12, 0), (11, 0))),
    dict(root=(6.5, 0.5), front=(0, -0.5), head=(0.5, -2), hrot=-0.3, jaw=1.2, feet=feet((6, 0), (5, 0), (11, 0), (10, 0))),
    dict(root=(3, 0.3), hrot=-0.05, jaw=0.3, feet=feet((3, -2), (2, 0), (5, -2), (4, 0))),
    dict(root=(0, 0))]

# struck: the head snaps back, the soul leaves, the legs fold, it drops and slumps over, the legs splay
FALL = [
    dict(root=(-1.5, -0.5), front=(0, -1.5), head=(-1, -1.5), hrot=-0.4, jaw=2.5, flare=2),
    dict(root=(-1, 1.5), rear=(0, 1.5), front=(0, 1), head=(0, 1), hrot=0.15, jaw=1.5, feet=feet((-1, 0), (-1, 0))),
    dict(root=(-0.5, 4), rear=(0, 4), front=(0, 2), head=(0.5, 1), hrot=0.3, jaw=1.0, feet=feet((-3, 0), (-3, 0), (1, 0), (1, 0))),
    dict(root=(0, 7), rear=(0, 4), front=(0, 2), head=(1, 0.5), hrot=0.4, jaw=1.0, feet=feet((-5, 0), (-5, 0), (3, 0), (3, 0))),
    dict(root=(0, 10.5), rear=(0, 1), front=(0, 0.5), head=(1.5, -1.2), hrot=0.38, jaw=1.6, feet=feet((-8, 0), (-9, 0), (6, 0), (7, 0)), impact=True),
    dict(root=(0, 9.8), rear=(0, 1), front=(0, 0.3), head=(1.5, -1.8), hrot=0.3, jaw=2.0, feet=feet((-8.5, -0.5), (-9.5, 0), (6.5, 0), (7.5, 0))),
    dict(root=(0, 10.5), rear=(0, 1.2), front=(0, 0.5), arch=-0.5, head=(1.8, -1.4), hrot=0.36, jaw=2.0, feet=feet((-9, -0.5), (-10, 0), (7, 0), (8, 0))),
    dict(root=(0, 10.5), rear=(0, 1.2), front=(0, 0.5), arch=-0.5, head=(1.8, -1.4), hrot=0.36, jaw=2.0, feet=feet((-9, -0.5), (-10, 0), (7, 0), (8, 0)))]


def rise(cx, G):
    """claws first out of the grave, the head after them, it hauls itself out and shakes the dirt off"""
    return [
        dict(h=2.5, open=0.0),
        dict(h=3.5, open=0.4, burst=0, root=(2, 30), front=(0, -6), abs=dict(fn=(cx + 7, G - 8), ff=(cx + 9, G + 6))),
        dict(h=3.5, open=0.8, burst=1, root=(1, 20), front=(0, -6), abs=dict(fn=(cx + 8, G - 1.5), ff=(cx + 10, G - 3))),
        dict(h=3.5, open=1.0, burst=2, root=(0.5, 12), front=(0, -5), rear=(0, 4), abs=dict(fn=(cx + 9, G - 1), ff=(cx + 11, G - 1.5)),
             head=(0, -1), hrot=-0.3, jaw=2.0, eye=True, flare=2),
        dict(h=3.2, open=1.0, root=(0, 6), front=(0, -3), rear=(0, 5), feet=feet(ff=(3, 0), fn=(2, 0)), eye=True, flare=1),
        dict(h=3.0, open=1.0, root=(0, 2.5), rear=(0, 3), feet=feet((-1, 0), (-1, 0), (2, 0), (2, 0)), eye=True, dirt=1),
        dict(h=2.4, open=1.0, root=(-1, 0.5), hrot=0.25, head=(1, -0.5), arch=0.8, eye=True, shake=1, dirt=2),
        dict(h=1.6, open=1.0, root=(1, 0), hrot=-0.25, head=(-1, 0), arch=0.3, eye=True, shake=-1),
        dict(h=0.9, open=1.0, fade=0.5, root=(0, 0), hrot=0.05, eye=True, flare=1),
        None]


def fall_reared(front, fore, head, rear=Z, k=(0, 0.1, 0.35, 0.65, 1, 0.95, 1, 1)):
    """FALL for a ghoul that stands reared up: the shoulders come down further and the raised claws drop to the ground"""
    out = []
    for f, kk in zip(FALL, k):
        f = dict(f); ft = dict(f.get('feet', feet()))
        f['front'] = (f.get('front', Z)[0] + front[0] * kk, f.get('front', Z)[1] + front[1] * kk)
        f['rear'] = (f.get('rear', Z)[0] + rear[0] * kk, f.get('rear', Z)[1] + rear[1] * kk)
        f['head'] = (f.get('head', Z)[0] + head[0] * kk, f.get('head', Z)[1] + head[1] * kk)
        for j, kf in enumerate(FORE_):
            ft[kf] = (ft[kf][0] + fore[j][0] * kk, ft[kf][1] + fore[j][1] * kk)
        f['feet'] = ft; out.append(f)
    return out


FORE_ = ('ff', 'fn')


def fall_from(base, front, rear, head, k=(0, 0.1, 0.35, 0.65, 1, 0.95, 1, 1)):
    """FALL for a ghoul standing in a base pose of its own: it starts from that pose and ends lying like the others
    (front, rear, head: where the lying pose sits against the design as drawn)"""
    out = []; T = lambda a, b, kk: (a[0] * (1 - kk) + b[0] * kk, a[1] * (1 - kk) + b[1] * kk)
    for f, kk in zip(FALL, k):
        f = dict(f); ft = f.get('feet', feet())
        f['front'] = add(f.get('front', Z), T(base.get('front', Z), front, kk))
        f['rear'] = add(f.get('rear', Z), T(base.get('rear', Z), rear, kk))
        f['head'] = add(f.get('head', Z), T(base.get('head', Z), head, kk))
        f['hrot'] = f.get('hrot', 0.0) + base.get('hrot', 0.0) * (1 - kk)
        f['abs'] = {k_: add(v, ft.get(k_, Z)) for k_, v in base.get('abs', {}).items()}
        f['nobase'] = True; out.append(f)
    return out


def ghoul_a():
    """Grave hound: lopes low, pounces and bites"""
    u = ghoul_unit('ghoul_a', D.ghoul_a, tip=('head', (41, 23)), attack=POUNCE, fall=FALL)
    u.cfg['rise'] = rise(u.mid, u.G); return u


def ghoul_b():
    """Crawler: the same pack hunter, back arched high, hair hanging over its face"""
    u = ghoul_unit('ghoul_b', D.ghoul_b, tip=('head', (37, 24)), attack=POUNCE, fall=FALL)
    u.cfg['rise'] = rise(u.mid, u.G); return u


CROUCH = dict(rear=(0, -1), front=(0, 11.5), head=(1, -6.5), hrot=-0.62, leash=-0.35,
              abs=dict(ff=(33.5, 35.0), fn=(30.5, 35.8)))        # the Leashed hunter down on all fours, coiled to spring


def hunter_idle(t):
    """coiled low, weight back on the hind legs, the near fore paw lifted and pawing, the head low and tracking"""
    return dict(feet=dict(fn=(1.0 + 0.8 * sn(t - 0.1), -2.5 - 1.2 * max(0.0, sn(t - 0.1))), ff=(0, 0)),
                head=(0.4 * sn(t - 0.2), 0.4 * sn(t - 0.25)), hrot=0.07 * sn(t - 0.3), root=(-0.4 + 0.3 * sn(t - 0.3), 0.0))


HUNTER_POUNCE = [
    dict(root=(-1, 0.5), rear=(0, 1.5), front=(0, 1), head=(-1, 0.5), jaw=-1, flare=1),
    dict(root=(-2.5, 1.5), rear=(0, 2.5), front=(-0.5, 2), arch=1.5, head=(-1.5, 1), jaw=1, flare=2),
    dict(root=(5, -3.5), front=(3, -7), arch=-0.5, head=(1, 1.5), hrot=0.25, jaw=3, ride=('ff', 'fn'), feet=feet(hn=(-1, 0), ff=(0, -1), fn=(0, 0)), smear=True),
    dict(root=(8, -1), front=(2, -6), head=(2, 2.5), hrot=0.3, jaw=-1, ride=('ff', 'fn'), feet=feet((4, -2), (3, -2), (5, 9), (4, 10)), smear=True),
    dict(root=(8, 0), front=(1, -1.5), head=(2.5, 1), hrot=0.15, jaw=-1.5, feet=feet((6, 0), (5, 0), (9, 0), (9, 0))),
    dict(root=(6, 0), front=(0, -0.5), head=(0.5, -1.5), hrot=-0.25, jaw=1.2, feet=feet((6, 0), (5, 0), (8, 0), (8, 0))),
    dict(root=(3, 0.3), jaw=0.3, feet=feet((3, -2), (2, 0), (4, -2), (3, 0))),
    dict(root=(0, 0))]


def ghoul_c():
    """Leashed hunter: crouched low on all fours, coiled to spring, the near fore paw pawing the ground; runs low, the
    broken chain whipping behind; springs up onto its hind legs to rake down with both claws"""
    u = ghoul_unit('ghoul_c', D.ghoul_c, tip=('fn', (37, 20.5)), attack=HUNTER_POUNCE, base=CROUCH, idle=hunter_idle,
                   fall=fall_from(CROUCH, front=(0, 3.0), rear=(0, -4.5), head=(0, 4)),
                   plant=dict(ff=(-5.5, 19.5), fn=(-7.5, 14.5)), duty_k=dict(ff=0.32, fn=0.32), run_front=(0, 12), run_head=(1.5, -6),
                   run_hrot=-0.62, reach=1.0)
    u.cfg['rise'] = rise(u.mid, u.G); return u


# ================================================================ bile ghouls: heavier, a trot, bile on every strike, they burst
import math                                                             # noqa: E402
from scenes.anim_quad import droplets                                    # noqa: E402
from scenes.undead import FL                                             # noqa: E402

TROT = dict(hn=0.0, ff=0.04, hf=0.5, fn=0.54)                           # diagonal pairs strike together


def trot(t):
    c2 = lambda ph: math.cos(4 * math.pi * (t - ph))
    return dict(rear=(0, 0.7 * c2(0.06)), front=(0, 0.8 * c2(0.1)), arch=0.2 + 0.2 * c2(0.3), head=(0.4, -0.4 * c2(0.2)),
                sac=(-0.6 + 0.6 * sn(2 * t - 0.2), 1.3 * c2(0.16)), sac_s=0.07 * c2(0.16), jaw=0.4 + 0.3 * sn(2 * t), pour_sway=-1.5)


def bile_unit(key, fn, **cfg):
    base = dict(stride=11.67, duty=0.56, gait=TROT, lift=dict(hf=2.6, hn=2.6, ff=3.2, fn=3.2), plant=dict(ff=(-1.5, 0), fn=(-0.5, 0)), reach=1.0, flex=0.3, toe_curl=0.35,
                run=trot, fps=dict(idle=8, walk=12, attack=12, death=10, spawn=10), hit=3, eye='glow_bile', splash=True,
                smear_ramp='glow_bile', flash_r=4, death_fx=burst_fx)
    base.update(cfg)
    return QuadUnit(key, fn, **base)


def lunge(sac=True, k=0.75):
    """the heavier bite: the pounce with less spring in it; the sac swings back on the lunge and slops forward on the hit"""
    out = []
    SAC = [(0.5, 0), (1.2, 0.5), (-2.5, -1), (2.2, 1.5), (1.5, 2.2), (-1.2, 0.8), (0.5, -0.3), (0, 0)]
    for f, sc in zip(POUNCE, SAC):
        f = dict(f); r = f.get('root', Z); fr = f.get('front', Z)
        f['root'] = (r[0] * k, r[1] * k); f['front'] = (fr[0] * k, fr[1] * k)
        f['feet'] = {kk: (v[0] * k, v[1] * k) for kk, v in f.get('feet', feet()).items()}
        if sac: f['sac'] = sc; f['sac_s'] = 0.06 * sc[1] / 2
        out.append(f)
    return out


def burst_fx(u, P, A, B, F, i):
    """the sac (or the jar) bursts: a flash and a spray of bile, the drops rain down, a puddle spreads under the body
    and fumes rise from it"""
    name, pt = u.cfg['burst_at']; p = u.carrier(name, P, A, {})(*pt); G = u.G
    if i == 2:
        for a in [k * math.pi / 4 + 0.2 for k in range(8)]:
            F.stroke([add(p, (math.cos(a) * 2, math.sin(a) * 2)), add(p, (math.cos(a) * 7, math.sin(a) * 7))], [1.4, 0.4], 'glow_bile', 5, **FL)
        F.ellipse(p, 3.2, 2.8, 'glow_bile', 4, shade='flat', jag=0.25, line=False)
        u._burst = p
    if i >= 2:
        q = getattr(u, '_burst', p)
        droplets(F, q, 22, 61, (i - 1.6) * 1.3 if i < 7 else 20, spread=(-math.pi, 0.2), v=(1.0, 3.5), G=G)
        k = min(1.0, (i - 1) / 4); cx = q[0] + 1
        B.ellipse((cx, G - 0.5), 3 + 9 * k, 1.0 + 0.6 * k, 'glow_bile', 2, shade='flat', jag=0.2, line=False)
        if i >= 4:
            F.ellipse((cx + 0.5, G + 0.3), 3 + 7 * k, 0.7, 'glow_bile', 3, shade='flat', jag=0.3, line=False)
        if i >= 4:                                                     # fumes rising off it
            for j, dx in enumerate((-6, 1, 7)):
                y = G - 3 - (i - 4) * 2.5 - j
                F.pix([(cx + dx + 0.6 * math.sin(i + j), y), (cx + dx + 1, y - 2)], 'glow_bile', 2 if i < 7 else 1)


BURST = [
    dict(root=(-1.5, -0.5), front=(0, -1.5), head=(-1, -1.5), hrot=-0.4, jaw=2.5, flare=2, sac_k=1.12, opts=dict(burst=1)),
    dict(root=(-1, 0.5), rear=(0, 0.5), front=(0, -0.5), head=(-0.5, -1), hrot=-0.25, jaw=3, flare=2, sac_k=1.3, sac_s=0.05,
         opts=dict(burst=1), feet=feet((-1, 0), (-1, 0)))] + [dict(f, opts=dict(burst=2, pour=0.0, puddle=False)) for f in FALL[2:]]
BURST[2] = dict(BURST[2], root=(-0.5, 3), head=(0.5, 1), hrot=0.3, jaw=2)


def bile_rise(u, opts_from=None):
    r = rise(u.mid, u.G)
    for j, f in enumerate(r):
        if f is not None and f.get('root') is not None:
            f['opts'] = dict(opts_from(j)) if opts_from else {}
    return r


def bileghoul_a():
    """Bloated: trots with the glowing sac swinging under it, lunges and bites, bile bursting over the target;
    dies with the sac swelling and bursting"""
    u = bile_unit('bileghoul_a', D.bileghoul_a, tip=('head', (41, 22)), attack=lunge(), fall=BURST, burst_at=('body', (20, 23)))
    u.cfg['rise'] = bile_rise(u); return u


def spew(u, P, A, B, F, i):
    """the spitter's attack: a gout of bile from the mouth onto the target"""
    if i not in (2, 3, 4): return
    m = u.carrier('head', P, A, {})(37.5, 11.5); t = u.tip(P, A); k = (0.45, 1.0, 0.75)[i - 2]
    e = (m[0] + (t[0] - m[0]) * k, m[1] + (t[1] - m[1]) * k); mid = ((m[0] + e[0]) / 2, min(m[1], e[1]) - 3)
    w = (2.2, 2.6, 1.6)[i - 2]
    F.stroke([m, mid, e], [w * 0.7, w, w * 0.8], 'glow_bile', 4 if i == 3 else 3, shade='grad', gdir=(0.5, 1), grange=(3, 5), jag=0.12, line=False)
    droplets(F, mid, 6, 70 + i, 0.8, spread=(-2.2, 0.8), v=(1.0, 2.5), G=u.G)


SPIT = [
    dict(root=(-1, 0.5), rear=(0, 1), front=(-0.5, -1.5), head=(-1.5, -1.5), hrot=-0.3, jaw=0.5, flare=1, opts=dict(pour=0.2, puddle=False)),
    dict(root=(-2, 0.5), rear=(0, 1.5), front=(-1, -3.5), head=(-2.5, -2), hrot=-0.5, jaw=2.0, flare=2, sac_k=1.2, opts=dict(pour=0.0, puddle=False)),
    dict(root=(1.5, 0), front=(1.5, -1), head=(1.5, 0), hrot=0.15, jaw=3.5, fx=spew, opts=dict(pour=0.0, puddle=False)),
    dict(root=(2.5, 0), front=(2, 0), head=(2, 0.5), hrot=0.22, jaw=3.5, fx=spew, opts=dict(pour=0.0, puddle=False)),
    dict(root=(2, 0), front=(1.5, 0), head=(1.5, 0.5), hrot=0.18, jaw=3.0, fx=spew, opts=dict(pour=0.0, puddle=False)),
    dict(root=(1, 0), front=(0.5, 0), head=(0.5, 0.3), hrot=0.08, jaw=1.5, opts=dict(pour=0.3, puddle=False)),
    dict(root=(0.3, 0), jaw=0.8, opts=dict(pour=0.6, puddle=False)),
    dict(root=(0, 0), opts=dict(pour=0.9, puddle=False))]


def bileghoul_b():
    """Spitter: rears and spews a gout of bile over the target; the throat sac bursts when it dies"""
    u = bile_unit('bileghoul_b', D.bileghoul_b, tip=('head', (46, 17)), attack=SPIT, fall=BURST, burst_at=('head', (31.5, 14.5)),
                  walk_opts=dict(pour=0.3, puddle=False), sniff=False)
    u.cfg['rise'] = bile_rise(u, lambda j: dict(pour=0.0 if j < 7 else 0.6, puddle=j >= 8)); return u


def bileghoul_c():
    """Bile bearer: the jar on its back sloshes and fumes as it trots; a lunging bite; the jar bursts when it dies"""
    u = bile_unit('bileghoul_c', D.bileghoul_c, tip=('head', (41, 25.5)), attack=lunge(), fall=BURST, burst_at=('body', (19, 6)))
    u.cfg['rise'] = bile_rise(u); return u


UNITS = dict(ghoul_a=ghoul_a, ghoul_b=ghoul_b, ghoul_c=ghoul_c, bileghoul_a=bileghoul_a, bileghoul_b=bileghoul_b, bileghoul_c=bileghoul_c)
