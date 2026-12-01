"""Animation for the robed casters: the acolytes and the grave priests, whose robes reach the ground.

They use the floating rig of the spirits (scenes/anim_spirit.py: one drawing for the still and the animation, the
design functions run with an animation context set) with one more part:
  'robe'    the robe below the waist: its top rides the body, its hem stays on the ground (it sways and flares as
            the legs move under it, and pools when the caster sinks to its knees)
and two more carriers for what hangs and rises:
  'ride'    follows a point on another part without turning (the smoke rising off a swinging censer)
Every state is a table in scenes/anim_caster_cfg.py; there is one extra row, 'heal' (the cast on an ally), which the
game can play when a support unit heals.

usage: python scenes/anim_caster.py <unit key>   (tools/anim_units_out.py exports the sheets)"""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import scenes.undead as UD
from scenes.undead import STYLE, FL
from scenes.anim_skel import add, sub, rot, lerp, stack, clip_below, dither, s
from scenes.anim_units import star, sparks, streaks, mound, clods, dust
from scenes.anim_spirit import SpiritUnit, compose, base_pose, flare_at, clamp, dissolve, burn
from scenes import anim_spirit as SP


class CasterUnit(SpiritUnit):
    """cfg (besides the spirit rig's): waist (design y where the robe starts to stay behind on the ground), hem_w
    (half the hem's width), heal (the cast table), heal_fx"""

    def build(self, P):
        A = SpiritUnit.build(self, P); A['_Tb0'] = A['_T']['body']
        if self.cfg.get('head_px') and not P.get('crumple'):    # the head moves in whole pixels and never turns: the skull
            neck = self.cfg['neck']; q = A['_T']['head'](neck)    # template and the hood around it stay locked together
            d = (round(q[0] - neck[0]), round(q[1] - neck[1])); A['_T']['head'] = lambda p: (p[0] + d[0], p[1] + d[1]); A['_R']['head'] = 0.0
        if P.get('crumple'):                                # the robe collapses, but the skull comes down whole onto the heap
            A0 = SpiritUnit.build(self, {k: v for k, v in P.items() if k != 'crumple'})
            neck = self.cfg.get('neck', self.cfg['core']); Th0 = A0['_T']['head']
            d = add(sub(A['_T']['body'](neck), Th0(neck)), P.get('hd', (0, 0)))
            A['_T']['head'] = lambda p: add(Th0(p), d)
        return A

    def carrier(self, name, P, A, kw):
        if name == 'robe':
            c = self.cfg; Tb = A['_Tb0']; G = self.G; wy = c['waist']; root = P.get('root', (0, 0)); pl = P.get('plant', 1.0)
            hem = P.get('hem', 0.0); fl = P.get('flare', 0.0); mx = self.mid; hw = c.get('hem_w', 8.0); sk = P.get('skirt', 0.0)
            def f(x, y):
                q = Tb((x, y)); v = clamp((y - wy) / max(1.0, G - wy), 0.0, 1.0)
                w = v * v * (3 - 2 * v) * pl
                if w <= 0: return q
                gx = x + root[0] + hem * v + fl * v * (x - mx) / hw + sk * v * max(0.0, (x - mx) / hw)
                return (q[0] + (gx - q[0]) * w, q[1] + (y - q[1]) * w)
            return f
        if name == 'ride':                                  # moves with a point on another part, without turning with it
            pt = kw['pt']
            if kw.get('drop') and P.get(kw['drop']):        # dropped: lies where it fell
                (cx, cy), a = P[kw['drop']]; return lambda x, y: add(rot((x, y), pt, a), (cx - pt[0], cy - pt[1]))
            Ton = self.carrier(kw.get('on', 'body'), P, A, kw.get('on_kw', {}))
            d = sub(Ton(*pt), pt); z = (0.0, 0.0)
            off = add(P.get(kw.get('off', '_'), z), P.get(kw.get('off2', '_'), z)); a = P.get(kw.get('turn', '_'), 0.0)
            amp = P.get('flow', 0.8) * kw.get('k', 0.0); ph = P.get('wave', 0.0) + kw.get('ph', 0.0); lag = P.get(kw.get('lag', '_'), z)
            if kw.get('burn'):                              # soul fire rising off it: licking like a flame
                hh = kw.get('h', 10.0)
                def f(x, y):
                    al, lat = burn(pt[1] - y, x - pt[0], hh, P, kw); u = clamp((pt[1] - y) / hh, 0.0, 1.5)
                    return (pt[0] + lat + d[0] + off[0] + lag[0] * u, pt[1] - al + d[1] + off[1] + lag[1] * u)
                return f
            def f(x, y):
                q = rot((x, y), pt, a) if a else (x, y)
                u = clamp((pt[1] - y) / kw.get('h', 10.0), 0.0, 1.5)
                return (q[0] + d[0] + off[0] + amp * u * math.sin(ph + y * 0.6) + lag[0] * u, q[1] + d[1] + off[1] + lag[1] * u)
            return f
        return SpiritUnit.carrier(self, name, P, A, kw)

    def render(self): return render(self)
    def attack_poses(self): return SP.attack_poses(self)


# ------------------------------------------------------------ idle: standing, breathing, what is held moving
def idle(u, n=8):
    c = u.cfg; out = []
    for i in range(n):
        t = i / n; P = base_pose(t)
        P.update(root=(0, 1 if s(t) < -0.3 else 0), lean=0.0, head=(0, 0), hrot=0.03 * s(t - 0.3), flow=0.8, swing=0.1 * s(t - 0.1), flick=0.7,
                 stretch=0.04 * s(2 * t))
        if c.get('staff'): P['hn'] = (0.0, -P['root'][1])
        if c.get('idle'): P.update(c['idle'](t))
        P, A = u.solve(P)
        out.append(compose(u, P, A, i, t=t))
    return out


# ------------------------------------------------------------ walk: a slow, robed walk (the hem sways and flares at each step)
def walk(u, n=8):
    c = u.cfg; out = []
    for i in range(n):
        t = i / n; P = base_pose(t); ph = 2 * math.pi * t
        P['wave'] = 2 * math.pi * 2 * t; P['fph'] = 2 * math.pi * 2 * t
        step = abs(math.cos(ph))                            # 1 at each footfall (t = 0, 0.5), 0 as the legs pass
        P.update(root=(0, 1 if step > 0.7 else 0), lean=c.get('walk_lean', 0.05) + 0.015 * math.cos(2 * ph), head=(0, 0),
                 hrot=-0.03 + 0.04 * math.sin(2 * ph - 0.6), flow=1.0, trail=0.15, flare=c.get('walk_flare', 1.6) * (step - 0.4),
                 hem=1.0 * math.sin(ph), swing=-0.12 + 0.16 * math.sin(2 * ph - 1.2), flick=0.9, sweep=0.12,
                 hn=(0.6 * math.sin(ph + math.pi), 0.0), hf=(0.6 * math.sin(ph), 0.0))
        if c.get('staff'): P['hn'] = (0.0, -P['root'][1])         # a staff's foot stays on the ground as the body dips
        if c.get('walk'): P.update(c['walk'](t))
        P, A = u.solve(P)
        out.append(compose(u, P, A, i, t=t))
    return out


# ------------------------------------------------------------ the cast tables: attack (the bolt) and heal (on an ally)
def table(u, key, fx_key):
    c = u.cfg; out = []; rows = c[key]; poses = []
    for i, f in enumerate(rows):
        t = i / len(rows); P = base_pose(t); P.update(flow=0.9, flick=0.8); P.update(f); poses.append(u.solve(P))
    for i, (P, A) in enumerate(poses):
        B, F = u.layer(), u.layer()
        if fx_key in c: c[fx_key](u, poses, i, B, F)
        out.append(compose(u, P, A, i, B=B, F=F, t=i / len(poses)))
    return out


# ------------------------------------------------------------ death: from the unit's table
def death(u):
    c = u.cfg; out = []
    for i, f in enumerate(c['death']):
        t = i / len(c['death']); P = base_pose(t); P.update(flow=0.8, flick=0.8); P.update({k: v for k, v in f.items() if k not in ('keep', 'mk')})
        P, A = u.solve(P); B, F = u.layer(), u.layer()
        if 'death_fx' in c: c['death_fx'](u, P, A, i, B, F)
        out.append(compose(u, P, A, i, B=B, F=F, t=t, keep=f.get('keep'), mk=f.get('mk', 0.0), clip=u.G + u.oy + 0.5))   # resting on the ground, not in it
    return out


def render(u):
    I = idle(u); sp = SP.spawn(u)
    if u.cfg['rise'][-1] is None: sp[-1] = I[0]                # the spawn ends on the caster's own idle, not the spirit's
    R = dict(idle=I, walk=walk(u), attack=table(u, 'attack', 'attack_fx'), death=death(u), spawn=sp)
    if 'heal' in u.cfg: R['heal'] = table(u, 'heal', 'heal_fx')
    return R


if __name__ == '__main__':
    from scenes.anim_units_cfg import UNITS
    u = UNITS[sys.argv[1]](); R = render(u)
    print({k: len(v) for k, v in R.items()})
