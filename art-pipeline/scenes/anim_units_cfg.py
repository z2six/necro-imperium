"""Per-unit animation settings for scenes/anim_units.py: which hand holds what, where the weapon's point is, the
attack table (one entry per frame) and anything special about the unit's death.

Attack entries: root (dx, dy) of the pelvis, lean of the upper body, head offset, hn / hf (the near / far hand from
its shoulder; None: carried), wa (the held weapon's angle, radians, screen: 0 = right, -pi/2 = up), foot (the front
foot's step), smear ('arc': a crescent from the last frame's weapon point to this one; 'thrust': speed lines),
fade (the smear dissolving), flare (the eye), jaw, opts (switches in the design: wfront = the weapon in front)."""
import math
from scenes import undead_designs as D
from scenes.anim_units import Unit, Pc, Ctx, flat_disc, slab, clods, dust, streaks, star, add, sub, OFF, attack_poses

PI = math.pi


def _dir(a, L): return (math.cos(a) * L, math.sin(a) * L)


def impact_dirt(at_frames, seed=5, n=9):
    """earth kicked up where a heavy blow lands (fx for an attack)"""
    def fx(u, P, A, B, F, i):
        if i in at_frames:
            k = at_frames.index(i); x = fx.x
            clods(F, x, u.G, k + 0.5, n=n, seed=seed, speed=0.7); dust(F, x, u.G, k=1.2 + 0.4 * k, tone=2 - min(1, k))
    return fx


# ------------------------------------------------------------ skeleton thralls
def thrall_a():
    """Scrapper: a hunched, eager hack with the rusted cleaver"""
    J = dict(ha_n=(25, 26))
    return Unit('thrall_a', D.thrall_a, dict(n=-0.45), tip=add(J['ha_n'], _dir(-0.45, 10)), smear_w=7, hit=3,
                pieces=dict(head='skull'), w_land=-PI,
                attack=[
                    dict(root=(-1, 1.5), lean=-0.1, head=(-0.5, 0), hn=(-6, -8), wa=-2.6, flare=1),
                    dict(root=(-1.5, 2.2), lean=-0.18, head=(-0.6, 0.3), hn=(-7, -5), wa=-3.0, flare=2, jaw=1),
                    dict(root=(2.5, 1.5), lean=0.15, head=(0.3, 0), hn=(3, -8), wa=-1.2, foot=(3, -2), smear='arc', smear_front=False),
                    dict(root=(5, 2), lean=0.35, head=(0.6, 0.3), hn=(9, 2), wa=0.5, foot=(6, 0), smear='arc', jaw=1),
                    dict(root=(5, 2.6), lean=0.38, head=(0.4, 0.6), hn=(7, 6), wa=1.1, foot=(6, 0), fade='arc'),
                    dict(root=(3.5, 1.6), lean=0.25, head=(0.2, 0.3), hn=(5, 4), wa=0.6, foot=(6, 0)),
                    dict(root=(1.5, 0.4), lean=0.12, hn=(4, 8), wa=0.0, foot=(3, -1.5)),
                    dict(root=(0, -0.3), wa=-0.45)])


def thrall_b():
    """Shrouded: the femur raised high, then brought down two-handed... one-handed, hard, into the ground"""
    fx = impact_dirt([3, 4, 5], seed=11)
    u = Unit('thrall_b', D.thrall_b, dict(n=-2.0534), tip=(10.5, 3.5), smear_w=8, hit=3, pieces=dict(), w_land=-PI,
             attack=[
                 dict(root=(-1, 1.2), lean=-0.15, head=(-0.5, -0.3), hn=(-4, -6), wa=-2.4, flare=1),
                 dict(root=(-1.5, 2.5), lean=-0.25, head=(-0.8, 0.3), hn=(-6, -7), wa=-2.9, flare=2, jaw=1),
                 dict(root=(2, 0.5), lean=0.1, head=(0.3, -0.3), hn=(2, -9), wa=-1.4, foot=(3, -2), smear='arc', smear_front=False,
                      opts=dict(wfront=True)),
                 dict(root=(5, 3), lean=0.4, head=(0.8, 0.5), hn=(10, 0), wa=1.3, foot=(6, 0), smear='arc', jaw=1, opts=dict(wfront=True), fx=fx),
                 dict(root=(5, 3.4), lean=0.42, head=(0.5, 0.9), hn=(9, 3), wa=1.45, foot=(6, 0), fade='arc', opts=dict(wfront=True), fx=fx),
                 dict(root=(3.5, 2), lean=0.25, head=(0.2, 0.4), hn=(6, 1), wa=0.8, foot=(6, 0), opts=dict(wfront=True), fx=fx),
                 dict(root=(1.5, 0.5), lean=0.05, hn=(-3, -5), wa=-1.75, foot=(3, -1.5)),
                 dict(root=(0, -0.3), wa=-2.0534)])
    fx.x = 0
    return _hit_x(u, fx)


def thrall_c():
    """Gravedigger: the shovel swung up over the head and slammed down blade first"""
    fx = impact_dirt([3, 4, 5], seed=12, n=12)
    J0f = (28, 16.5)
    u = Unit('thrall_c', D.thrall_c, dict(n=-0.9945), follow=('ha_f', 'hand_n', J0f), slide=True, pole=('f',), tip=(39.3, 0.5), smear_w=9, hit=3,
             pieces=dict(head='skull'), w_land=0.0, w_land_x=4, death_wa_k=-0.6,
             attack=[
                 dict(root=(-1, 1), lean=-0.15, head=(-0.5, 0), hn=(-1.5, 7.5), wa=-1.8, flare=1),
                 dict(root=(-1.5, 2), lean=-0.25, head=(-0.8, 0.3), hn=(-3, 6.5), wa=-2.2, flare=2, jaw=1),
                 dict(root=(2, 1), lean=0.1, head=(0.3, 0), hn=(3, 7), wa=-0.9, foot=(3, -2), smear='arc', smear_front=False),
                 dict(root=(5, 2.5), lean=0.38, head=(0.6, 0.3), hn=(8, 8), wa=0.5, foot=(6, 0), smear='arc', jaw=1, fx=fx),
                 dict(root=(5, 3), lean=0.42, head=(0.4, 0.6), hn=(8, 9), wa=0.6, foot=(6, 0), fade='arc', fx=fx),
                 dict(root=(3.5, 2), lean=0.25, head=(0.2, 0.3), hn=(6, 8), wa=0.2, foot=(6, 0), fx=fx),
                 dict(root=(1.5, 0.5), lean=0.1, hn=(3, 10), wa=-0.6, foot=(3, -1.5)),
                 dict(root=(0, -0.3), wa=-0.9945)])
    return _hit_x(u, fx)


def _hit_x(u, fx):
    """put the impact dirt where the weapon's point is on the hit frame"""
    from scenes.anim_units import attack_poses
    P, A = attack_poses(u)[u.cfg['hit']]; fx.x = u.tip(P, A)[0]
    return u


# ------------------------------------------------------------ skeleton warriors (A, the Legionnaire: scenes/anim_skel.py)
def warrior_b():
    """Fallen knight: the longsword raised two-handed behind the great helm, then a heavy diagonal cleave"""
    return Unit('warrior_b', D.warrior_b, dict(n=-1.0), follow=('ha_f', 'hand_n', (24.2, 22)), tip=(37.7, 0.96), smear_w=11, hit=3,
                eye_off=(3.5, -0.5), trail=False, helm_y=5.0, w_land=0.0, w_land_x=-6, flash_r=6,
                attack=[
                    dict(root=(-1, 1.5), lean=-0.15, head=(-0.5, 0), hn=(-2, 0), wa=-1.9, flare=1, opts=dict(wback=True)),
                    dict(root=(-2, 2.5), lean=-0.28, head=(-0.8, 0.4), hn=(-4, -6), wa=-2.7, flare=2, jaw=1, opts=dict(wback=True)),
                    dict(root=(2, 1), lean=0.1, head=(0.3, -0.2), hn=(1, -8), wa=-1.3, foot=(3, -2), smear='arc'),
                    dict(root=(6, 2.5), lean=0.4, head=(0.7, 0.4), hn=(9, 4), wa=0.45, foot=(7, 0), smear='arc', jaw=1),
                    dict(root=(6, 3), lean=0.44, head=(0.5, 0.7), hn=(8, 7), wa=0.85, foot=(7, 0), fade='arc'),
                    dict(root=(4.5, 2), lean=0.3, head=(0.2, 0.3), hn=(6, 6), wa=0.4, foot=(7, 0)),
                    dict(root=(2, 0.6), lean=0.12, hn=(4, 9), wa=-0.4, foot=(3, -1.5)),
                    dict(root=(0, -0.3), wa=-1.0)])


def warrior_c():
    """Reaver: the bearded axe hauled back over the shoulder and brought down in one chop, the buckler tucked in"""
    return Unit('warrior_c', D.warrior_c, dict(n=-2.24), tip=(3.5, 4.5), smear_w=8, hit=3, helm_y=1.5, w_land=0.0, w_land_x=-12,
                pieces=dict(mantle='cloth', hand_f=lambda u, P, A, px, G: Pc(A['ha_f'], (px + 11, G - 1.0), 0.0, 0.1, hop=0.1,
                                                              replace=flat_disc(4.2, 'metal', 'rust', None))),
                attack=[
                    dict(root=(-1, 1.5), lean=-0.12, head=(-0.5, 0), hn=(-9, -7), wa=-2.6, flare=1),
                    dict(root=(-1.5, 2.2), lean=-0.22, head=(-0.6, 0.3), hn=(-9, -3), wa=-3.05, flare=2, jaw=1),
                    dict(root=(2.5, 1.5), lean=0.15, head=(0.3, 0), hn=(1, -9), wa=-1.3, foot=(3, -2), smear='arc', opts=dict(wfront=True)),
                    dict(root=(5, 2), lean=0.35, head=(0.6, 0.3), hn=(9, 1), wa=0.55, foot=(6, 0), smear='arc', jaw=1, opts=dict(wfront=True)),
                    dict(root=(5, 2.6), lean=0.38, head=(0.4, 0.6), hn=(8, 5), wa=1.0, foot=(6, 0), fade='arc', opts=dict(wfront=True)),
                    dict(root=(3.5, 1.6), lean=0.25, head=(0.2, 0.3), hn=(4, 2), wa=0.3, foot=(6, 0), opts=dict(wfront=True)),
                    dict(root=(1.5, 0.4), lean=0.07, hn=(-5, -6), wa=-1.8, foot=(3, -1.5)),
                    dict(root=(0, -0.3), wa=-2.24)])


# ------------------------------------------------------------ bone archers: the projectile is its own sprite (scenes/anim_projectiles.py)
def release_fx(carrier, point):
    """the loose: a snap of light where the projectile leaves and speed lines ahead of it (fx for the hit frame and the
    one after); point: the projectile's point in design coordinates, as it was on the frame before"""
    def fx(u, P, A, B, F, i):
        H = u.cfg['hit']
        if i not in (H, H + 1): return
        Pp, Ap = attack_poses(u)[H - 1]; p = Ctx(u).live(carrier, {}, Pp, Ap)(*point)
        if i == H:
            star(F, p, r=3); streaks(F, add(p, (2, 0)), add(p, (16, -0.5)), n=3, w=3, seed=7)
        else:
            streaks(F, add(p, (10, -0.5)), add(p, (22, -1)), n=2, w=3, seed=8); F.pix([add(p, (-2, -2)), add(p, (1, 2))], 'glow_soul', 2)
    return fx


def emit_at(carrier, point):
    """where the projectile starts: its point on the frame before the loose (design coordinates)"""
    def f(u):
        Pp, Ap = attack_poses(u)[u.cfg['hit'] - 1]; return Ctx(u).live(carrier, {}, Pp, Ap)(*point)
    return f


BOW_UP = {1: (1, -12), 2: (2, -16), 3: (4, -14), 4: (6, -9)}          # the bow breaks the ground first
BOW_UP_WA = {1: 0.9, 2: 0.75, 3: 0.6, 4: 0.5}                          # ... carried tipped forward, not aimed
REST_BOW = dict(wa_f=0.45, hand_f=(-3, 5), opts=dict(pull=-6))         # a bow at rest: lowered, the string slack


def _pull(x0, y0):
    return lambda P: (x0 - P.get('opts', {}).get('pull', 0.0), y0)


def archer_a():
    """Longbowman: the bow is carried low; it comes up, draws to the ear, looses (the string snaps forward), reaches back
    to the quiver, nocks again and lowers the bow"""
    fx = release_fx('hand_f', (34.7, 14.5)); PULL = 3.8
    return Unit('archer_a', D.archer_a, dict(f=0.0), follow=('ha_n', 'hand_f', _pull(21, 14.5)), hit=4, ranged=True, projectile='soul_arrow',
                emit=emit_at('hand_f', (38.5 - PULL, 14.5)), idle_wob_f=0.02, rest=REST_BOW,
                walk_wa_f=0.45, walk_hand_f=(-3, 5), walk_extra=dict(opts=dict(pull=-6)), spawn_hf=BOW_UP, spawn_wf=BOW_UP_WA,
                death_opts=dict(arrow=False, string=None),
                pieces=dict(head='skull', hand_f=lambda u, P, A, px, G: Pc(A['ha_f'], (px + 10, G - 2.5), PI / 2, 0.1, hop=0.15),
                            quiver=lambda u, P, A, px, G: Pc(Ctx(u).live('chest', {}, P, A)(15.5, 17), (px - 9, G - 2), -PI / 2, 0.05, hop=0.2)),
                attack=[
                    dict(root=(-0.2, 0.2), lean=-0.03, head=(-0.1, 0.1), wa_f=0.2, hf_off=(-1.5, 2.5), opts=dict(pull=-3.5)),
                    dict(root=(-0.5, 0.4), lean=-0.06, head=(-0.3, 0.2), wa_f=-0.02, flare=1, opts=dict(pull=1.8)),
                    dict(root=(-1, 0.8), lean=-0.1, head=(-0.5, 0.3), wa_f=-0.04, flare=2, opts=dict(pull=3.5)),
                    dict(root=(-1, 0.9), lean=-0.1, head=(-0.5, 0.5), wa_f=-0.05, flare=2, jaw=1, opts=dict(pull=PULL)),
                    dict(root=(-1.6, 0.6), lean=-0.14, head=(-0.8, 0.2), wa_f=-0.1, flare=2, follow_pt=(13.5, 13), fx=fx,
                         opts=dict(arrow=False, string=(33.4, 14.5))),
                    dict(root=(-1.2, 0.7), lean=-0.1, head=(-0.6, 0.3), wa_f=-0.04, follow_pt=(13, 14.5), fx=fx,
                         opts=dict(arrow=False, string=(30.6, 14.5))),
                    dict(root=(-0.6, 0.5), lean=-0.05, head=(-0.6, 0), wa_f=0.05, free=True, ha_n_abs=(14.5, 8), opts=dict(arrow=False, string=None)),
                    dict(root=(-0.3, 0.3), lean=-0.02, head=(-0.2, 0), wa_f=0.06, opts=dict(pull=-7)),
                    dict(root=(-0.1, 0.1), wa_f=0.24, hf_off=(-1.5, 2.5), opts=dict(pull=-6)),
                    dict(root=(0, 0), wa_f=0.45, hf_off=(-3, 5), opts=dict(pull=-6))])


def archer_b():
    """Crossbowman: sights down the stock, shoots (the crossbow kicks up), tips it down, hauls the string back and
    lays a new bolt"""
    fx = release_fx('hand_n', (37.5, 19.5))
    return Unit('archer_b', D.archer_b, dict(n=0.0), follow=('ha_f', 'hand_n', (29, 21)), hit=3, ranged=True, projectile='bone_bolt',
                emit=emit_at('hand_n', (37.5, 19.5)), walk_wa_n=0.25, death_opts=dict(arrow=False, string=(31.0, 20.5)), w_land=0.0,
                attack=[
                    dict(root=(0.5, 0.5), lean=0.08, head=(0.5, 0.6), wa=-0.03, flare=1),
                    dict(root=(0.5, 0.6), lean=0.09, head=(0.6, 0.7), wa=-0.05, flare=2),
                    dict(root=(0.6, 0.6), lean=0.09, head=(0.6, 0.8), wa=-0.05, flare=2, jaw=1),
                    dict(root=(-1.2, 0.2), lean=-0.06, head=(-0.6, 0), wa=-0.28, fx=fx, opts=dict(arrow=False, string=(31.0, 20.5))),
                    dict(root=(-0.8, 0.4), lean=-0.03, head=(-0.3, 0.2), wa=-0.14, fx=fx, opts=dict(arrow=False, string=(31.0, 20.5))),
                    dict(root=(0, 1.2), lean=0.12, head=(0.4, 0.8), wa=0.5, follow_pt=(30.6, 20.5), opts=dict(arrow=False, string=(30.6, 20.5))),
                    dict(root=(0, 1.4), lean=0.12, head=(0.4, 0.9), wa=0.45, follow_pt=(25, 20.5), opts=dict(arrow=False, string=(25, 20.5))),
                    dict(root=(0, 0.8), lean=0.08, head=(0.2, 0.5), wa=0.25, follow_pt=(31, 19.8)),
                    dict(root=(0, 0), wa=0.0)])


def archer_c():
    """Spine bow: carried low; raised, the sinew drawn back, the bone shard loosed burning, a new shard drawn from the
    mantle and nocked, the bow lowered"""
    fx = release_fx('hand_f', (34.3, 13)); PULL = 3.2
    return Unit('archer_c', D.archer_c, dict(f=0.0), follow=('ha_n', 'hand_f', _pull(20, 15)), hit=4, ranged=True, projectile='bone_shard',
                emit=emit_at('hand_f', (37.5 - PULL, 13)), idle_wob_f=0.02, rest=REST_BOW,
                walk_wa_f=0.45, walk_hand_f=(-3, 5), walk_extra=dict(opts=dict(pull=-6)), spawn_hf=BOW_UP, spawn_wf=BOW_UP_WA,
                death_opts=dict(arrow=False, string=None),
                pieces=dict(head='skull', mantle='cloth', hand_f=lambda u, P, A, px, G: Pc(A['ha_f'], (px + 10, G - 3), PI / 2, 0.1, hop=0.15)),
                attack=[
                    dict(root=(-0.2, 0.2), lean=-0.03, head=(-0.1, 0.1), wa_f=0.2, hf_off=(-1.5, 2.5), opts=dict(pull=-3.5)),
                    dict(root=(-0.5, 0.4), lean=-0.06, head=(-0.3, 0.2), wa_f=-0.02, flare=1, opts=dict(pull=1.5)),
                    dict(root=(-1, 0.8), lean=-0.1, head=(-0.5, 0.3), wa_f=-0.04, flare=2, opts=dict(pull=3.0)),
                    dict(root=(-1, 0.9), lean=-0.1, head=(-0.5, 0.5), wa_f=-0.05, flare=2, jaw=1, opts=dict(pull=PULL)),
                    dict(root=(-1.6, 0.6), lean=-0.14, head=(-0.8, 0.2), wa_f=-0.1, flare=2, follow_pt=(13, 13.5), fx=fx,
                         opts=dict(arrow=False, string=(32.6, 13))),
                    dict(root=(-1.2, 0.7), lean=-0.1, head=(-0.6, 0.3), wa_f=-0.04, follow_pt=(12.5, 15), fx=fx,
                         opts=dict(arrow=False, string=(30.2, 13))),
                    dict(root=(-0.6, 0.5), lean=-0.05, head=(-0.4, 0.2), wa_f=0.05, free=True, ha_n_abs=(17, 16), opts=dict(arrow=False, string=None)),
                    dict(root=(-0.3, 0.3), lean=-0.02, head=(-0.2, 0), wa_f=0.06, opts=dict(pull=-7)),
                    dict(root=(-0.1, 0.1), wa_f=0.24, hf_off=(-1.5, 2.5), opts=dict(pull=-6)),
                    dict(root=(0, 0), wa_f=0.45, hf_off=(-3, 5), opts=dict(pull=-6))])


# ------------------------------------------------------------ skeleton spearmen: the pole slides through the front hand
def spearman_a():
    """Pikeman: the pike drawn back, then driven forward with a step; speed lines and a flash at the point"""
    return Unit('spearman_a', D.spearman_a, dict(n=-0.1853), follow=('ha_f', 'hand_n', (29, 22.5)), slide=True, tip=(54, 19.5), hit=3,
                flash_r=4, w_land=0.0, w_land_x=-10, spark_spread=(-0.8, 0.8),
                pieces=dict(backshield=lambda u, P, A, px, G: Pc(Ctx(u).live('chest', {}, P, A)(17.5, 19.5), (px - 11, G - 1.0), 0.0, 0.05,
                                                                  hop=0.15, replace=flat_disc(5.6, 'wood', 'metal', None))),
                attack=[
                    dict(root=(-2, 1), lean=0.12, head=(-0.4, 0), hn=(-4, 10.5), wa=-0.22, flare=1),
                    dict(root=(-3, 1.6), lean=0.06, head=(-0.6, 0.3), hn=(-6, 10), wa=-0.24, flare=2, jaw=1),
                    dict(root=(3, 1), lean=0.3, head=(0.3, 0), hn=(6, 9.5), wa=-0.17, foot=(5, -1.5), smear='thrust'),
                    dict(root=(6, 1.5), lean=0.36, head=(0.6, 0.3), hn=(10, 7.5), wa=-0.15, foot=(8, 0), smear='thrust', jaw=1),
                    dict(root=(6, 1.6), lean=0.36, head=(0.4, 0.5), hn=(10, 8), wa=-0.13, foot=(8, 0), fade='thrust'),
                    dict(root=(4, 1.2), lean=0.3, head=(0.2, 0.3), hn=(6, 9.5), wa=-0.17, foot=(8, 0)),
                    dict(root=(1.5, 0.5), lean=0.24, hn=(1, 11), wa=-0.19, foot=(4, -1)),
                    dict(root=(0, 0), wa=-0.1853)])


def spearman_b():
    """Halberdier: the halberd hauled up and back, then the axe blade chopped down in a long arc"""
    return Unit('spearman_b', D.spearman_b, dict(n=-1.171), follow=('ha_f', 'hand_n', (16 + 19 * 32 / 45, 16)), slide=True, tip=(42, 8.5), hit=3,
                smear_w=10, flash_r=6, w_land=-PI, w_land_x=2, helm_y=1.0,
                attack=[
                    dict(root=(-1, 1.2), lean=-0.12, head=(-0.4, 0), hn=(-3, 2), wa=-1.6, flare=1),
                    dict(root=(-2, 2.2), lean=-0.25, head=(-0.7, 0.4), hn=(-5, -3), wa=-2.2, flare=2, jaw=1),
                    dict(root=(2, 1), lean=0.1, head=(0.3, -0.2), hn=(2, -6), wa=-1.1, foot=(3, -2), smear='arc'),
                    dict(root=(6, 2.5), lean=0.4, head=(0.7, 0.4), hn=(9, 4), wa=0.15, foot=(7, 0), smear='arc', jaw=1),
                    dict(root=(6, 3), lean=0.44, head=(0.5, 0.7), hn=(8, 6), wa=0.35, foot=(7, 0), fade='arc'),
                    dict(root=(4, 2), lean=0.3, head=(0.2, 0.3), hn=(6, 5), wa=0.0, foot=(7, 0)),
                    dict(root=(2, 0.6), lean=0.12, hn=(3, 7), wa=-0.7, foot=(3, -1.5)),
                    dict(root=(0, 0), wa=-1.171)])


def spearman_c():
    """Bone lancer: coils back on the lunge, then explodes forward behind the jawbone blade"""
    return Unit('spearman_c', D.spearman_c, dict(n=-0.231), follow=('ha_f', 'hand_n', (33, 20)), slide=True, tip=(55.7, 15.7), hit=3,
                flash_r=4, w_land=0.0, w_land_x=-8, spark_spread=(-0.8, 0.8), pieces=dict(plume=OFF),
                attack=[
                    dict(root=(-3, 1.5), lean=0.1, head=(-0.4, 0), hn=(-2, 9), wa=-0.28, flare=1),
                    dict(root=(-4, 2.2), lean=0.0, head=(-0.7, 0.3), hn=(-4, 8.5), wa=-0.3, flare=2, jaw=1),
                    dict(root=(3, 1.2), lean=0.45, head=(0.4, 0), hn=(8, 8), wa=-0.22, foot=(5, -2), smear='thrust'),
                    dict(root=(7, 1.8), lean=0.5, head=(0.7, 0.3), hn=(11, 6.5), wa=-0.2, foot=(9, 0), smear='thrust', jaw=1),
                    dict(root=(7, 2), lean=0.5, head=(0.5, 0.5), hn=(11, 7), wa=-0.18, foot=(9, 0), fade='thrust'),
                    dict(root=(5, 1.5), lean=0.45, head=(0.2, 0.3), hn=(8, 8), wa=-0.21, foot=(9, 0)),
                    dict(root=(2, 0.6), lean=0.4, hn=(5, 9), wa=-0.23, foot=(4, -1)),
                    dict(root=(0, 0), wa=-0.231)])


# ------------------------------------------------------------ boneguards: the shield goes forward, the weapon comes over it
# a shield comes out of the grave dragged up by its grip, tipped and dug into the earth, and is only raised into the
# guard as the body stands: the hand (from where the risen body carries it) and the shield's tilt for each spawn frame
SHIELD_UP = dict(spawn_hf={3: None, 4: None}, spawn_hf_rel={3: (-2, 3), 4: (-3, 5), 5: (-3, 6), 6: (-2.5, 5), 7: (-1.5, 3), 8: (-0.5, 1)},
                 spawn_wf={3: 0.7, 4: 0.55, 5: 0.42, 6: 0.3, 7: 0.15, 8: 0.05})


def _shield_slab(L, ramp, tone, trim, studs, dx=16):
    """a big shield that topples forward and lands flat on its face"""
    return lambda u, P, A, px, G: Pc(A['ha_f'], (px + dx, G - 6), PI / 2, 0.15, hop=0.08, replace=slab(L, ramp, tone, trim, studs=studs))


def _overhand(a0, hf_rest, wfront=True):
    """the boneguards' chop over the shield: wound back, brought over the shield's top edge, the shield shoved forward"""
    o = dict(wfront=True) if wfront else {}; hx, hy = hf_rest
    return [
        dict(root=(-1, 1.5), lean=-0.12, head=(-0.5, 0), hn=(-8, -8), wa=-2.6, flare=1),
        dict(root=(-1.5, 2.2), lean=-0.2, head=(-0.6, 0.3), hn=(-8, -5), wa=-3.05, flare=2, jaw=1),
        dict(root=(2, 1.5), lean=0.12, head=(0.3, 0), hn=(0, -10), wa=-1.4, foot=(3, -1.5), smear='arc', hf=(hx - 0.5, hy), opts=o),
        dict(root=(4, 2), lean=0.3, head=(0.5, 0.3), hn=(11, -1), wa=0.45, foot=(5, 0), smear='arc', jaw=1, hf=(hx - 2, hy + 0.5), opts=o),
        dict(root=(4, 2.5), lean=0.32, head=(0.4, 0.6), hn=(10, 2), wa=0.85, foot=(5, 0), fade='arc', hf=(hx - 2, hy + 0.5), opts=o),
        dict(root=(3, 1.6), lean=0.22, head=(0.2, 0.3), hn=(6, 1), wa=0.3, foot=(5, 0), hf=(hx - 1, hy), opts=o),
        dict(root=(1, 0.4), lean=0.07, hn=(-5, -7), wa=-1.7, foot=(2, -1)),
        dict(root=(0, 0), wa=a0)]


def boneguard_a():
    """Shield wall: the flanged mace wound back and brought down over the tower shield as the shield is shoved forward"""
    J = D.stance(19, 46, lean=0.05, wide=1.1); hf = sub((28, 24), J['sh_f'])
    return Unit('boneguard_a', D.boneguard_a, dict(n=-2.134), tip=(6.5, 3.5), smear_w=8, hit=3, eye_off=(2.6, -0.9), trail=False,
                helm_y=4.8, w_land=-PI, pieces=dict(hand_f=_shield_slab(31, 'metal', 2, 'silver', 4)), attack=_overhand(-2.134, hf), **SHIELD_UP)


def boneguard_b():
    """Coffin bearer: the flail whirled back and over the top, the ball smashed down in front of the coffin lid"""
    J = D.stance(18, 48, lean=0.08, wide=1.1); hf = sub((28, 25), J['sh_f']); o = dict(wfront=True)
    return Unit('boneguard_b', D.boneguard_b, dict(n=0.0), tip=(13.9, 34.9), weapon='swing', weapon_kw=dict(pivot=(14.2, 27.7), on='hand_n'),
                smear_w=7, hit=3, eye_off=(2, -0.5), trail=False, helm_y=4.5, w_land=0.0, walk_hand_f=(0, -2), **SHIELD_UP,
                pieces=dict(hand_f=_shield_slab(37, 'wood', 2, 'metal', 3, dx=17)),
                attack=[
                    dict(root=(-1, 1), lean=-0.1, head=(-0.4, 0), hn=(-6, 4), wa=-0.6, swing=0.9, flare=1),
                    dict(root=(-1.5, 1.5), lean=-0.2, head=(-0.6, 0.3), hn=(-6, -4), wa=-1.2, swing=2.0, flare=2, jaw=1),
                    dict(root=(1, 1), lean=0.0, head=(0.2, 0), hn=(-2, -10), wa=-1.5, swing=3.5, smear='arc', hf=(hf[0] - 0.5, hf[1]), opts=o),
                    dict(root=(4, 2), lean=0.3, head=(0.5, 0.3), hn=(11, -2), wa=0.25, swing=4.75, foot=(4, 0), smear='arc', jaw=1, hf=(hf[0] - 3, hf[1] + 1), opts=o),
                    dict(root=(4, 2.4), lean=0.32, head=(0.4, 0.6), hn=(10, 0), wa=0.35, swing=5.25, foot=(4, 0), fade='arc', hf=(hf[0] - 3, hf[1] + 1), opts=o),
                    dict(root=(3, 1.6), lean=0.22, head=(0.2, 0.3), hn=(6, 3), wa=0.2, swing=6.6, foot=(4, 0), hf=(hf[0] - 1.5, hf[1]), opts=o),
                    dict(root=(1, 0.5), lean=0.07, hn=(-2, 7), wa=0.0, swing=6.1, foot=(2, -1)),
                    dict(root=(0, 0), wa=0.0, swing=2 * PI)])


def boneguard_c():
    """Ossuary guard: the heavy cleaver hauled back and hacked down over the bone shield"""
    J = D.stance(19, 46, lean=0.05, wide=1.15); hf = sub((28, 24), J['sh_f'])
    return Unit('boneguard_c', D.boneguard_c, dict(n=-2.13), tip=(5.5, 1.5), smear_w=8, hit=3, helm_y=2.0, w_land=-PI,
                pieces=dict(hand_f=_shield_slab(30, 'bone', 3, 'leather', 0)), attack=_overhand(-2.13, hf), **SHIELD_UP)


UNITS = dict(thrall_a=thrall_a, thrall_b=thrall_b, thrall_c=thrall_c, warrior_b=warrior_b, warrior_c=warrior_c,
             archer_a=archer_a, archer_b=archer_b, archer_c=archer_c, spearman_a=spearman_a, spearman_b=spearman_b, spearman_c=spearman_c,
             boneguard_a=boneguard_a, boneguard_b=boneguard_b, boneguard_c=boneguard_c)


from scenes.anim_flesh_cfg import UNITS as _FLESH                       # noqa: E402  (the flesh family)
UNITS.update(_FLESH)
from scenes.anim_quad_cfg import UNITS as _QUAD                         # noqa: E402  (the four-legged flesh)
UNITS.update(_QUAD)
from scenes.anim_spirit_cfg import UNITS as _SPIRIT                     # noqa: E402  (the floating spirits)
UNITS.update(_SPIRIT)
from scenes.anim_caster_cfg import UNITS as _CASTER
UNITS.update(_CASTER)
from scenes.anim_brann_hound_cfg import UNITS as _CHAMP                # noqa: E402  (captured champions)
UNITS.update(_CHAMP)
from scenes.anim_aldren_raised_cfg import UNITS as _ALDREN                # noqa: E402  (Sir Aldren raised)
UNITS.update(_ALDREN)
