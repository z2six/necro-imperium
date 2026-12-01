"""Animation for every skeleton design (thrall, warrior, archer, spearman and boneguard; A, B and C), on the rig the
Legionnaire pilot proved (scenes/anim_skel.py).

One drawing for the still and the animation: the design functions in scenes/undead_designs.py are run as they are,
with an animation context set (scenes/undead.py: CTX). The bones are then drawn from animated joints (two-bone IK,
the design's own bone lengths, so nothing stretches), and every piece of gear rides on its part through the hooks
the designs carry: a weapon turns with its hand, a helm follows the skull, a tabard bends between chest and hips,
a cape or a pennant streams from its anchor. On death the same hooks turn each part into a loose piece that falls,
bounces and settles; on spawn the body is drawn sunk into its grave.

What the reference GIFs teach, applied to every unit: constant small motion in the idle (a knee bob, the skull a
frame behind, cloth that never stops moving, the eye fire flickering); anticipation before each action, a bold
smear on the swing, a flash on the hit, particles that linger; on death detached parts react on their own.

usage: python scenes/anim_units.py <unit key> <out dir>   (tools/anim_units_out.py exports the sheets)"""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image
import scenes.undead as UD
from scenes.undead import STYLE, LIGHT, BONE, BNS, MT, FL, CL, Sprite, skull_r, shield_round
from scenes import undead_designs as D
from scenes.anim_skel import add, sub, rot, dist, lerp, ik, _bend, Piece, stack, clip_below, dither, crescent, s
from scenes.necro2d import ragged

FW, FH = 132, 92           # drawing size of a frame (the export crops every state to their common box)
FX, FY = 54, 80            # where the design's feet land
APAL = dict(UD.PAL, soil=('#100b0a', '#1e140f', '#2f2018', '#432e22', '#5a3e2c'), snow=('#4a5a70', '#7c8ca4', '#b4c4d6', '#e4eef8'))
OFF = 'off'
ID = lambda x, y: (x, y)


def frame():
    return Sprite(FW, FH, APAL, light=LIGHT)


class DSprite(Sprite):
    """a frame that keeps the still's own noise: shading and texture noise is generated at the design's canvas size
    and laid over the frame where the design sits (tiled beyond it), so a part at rest looks exactly as in the still"""
    def __init__(self, nw, nh, ox, oy):
        super().__init__(FW, FH, APAL, light=LIGHT); self.nw, self.nh, self.nox, self.noy = nw, nh, ox, oy

    def _small(self, fn, *a):
        w, h = self.w, self.h; self.w, self.h = self.nw, self.nh
        try: f = fn(self, *a)
        finally: self.w, self.h = w, h
        fy = (np.arange(h) - self.noy) % self.nh; fx = (np.arange(w) - self.nox) % self.nw
        return f[np.ix_(fy, fx)]

    def _field(self, scale, seed): return self._small(Sprite._field, scale, seed)
    def _field2(self, sx, sy, seed): return self._small(Sprite._field2, sx, sy, seed)


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def ease(u):
    u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)


# ------------------------------------------------------------ the rig: a design's joints, posed
SEGS = dict(ua_n=('sh_n', 'el_n'), fa_n=('el_n', 'ha_n'), ua_f=('sh_f', 'el_f'), fa_f=('el_f', 'ha_f'),
            th_n=('hip_n', 'kn_n'), sn_n=('kn_n', 'an_n'), th_f=('hip_f', 'kn_f'), sn_f=('kn_f', 'an_f'), neck=('neck', 'chest'))


class Rig:
    def __init__(self, J0, pole=()):
        self.B = J0; self.pole = set(pole)
        self.LEN = {k: dist(J0[a], J0[b]) for k, (a, b) in SEGS.items()}
        self.BEND = dict(n_arm=_bend(J0['sh_n'], J0['el_n'], J0['ha_n']), f_arm=_bend(J0['sh_f'], J0['el_f'], J0['ha_f']),
                         n_leg=_bend(J0['hip_n'], J0['kn_n'], J0['an_n']), f_leg=_bend(J0['hip_f'], J0['kn_f'], J0['an_f']))

    def build(self, P):
        """root (dx, dy) moves the pelvis and all on it; lean tilts the upper body about the pelvis (+ forward);
        head (dx, dy) is the skull's own offset; ha_n/ha_f/an_n/an_f are absolute hand and foot targets (default:
        carried with the shoulders / planted); elbows and knees are solved"""
        B = self.B; r = P.get('root', (0, 0)); lean = P.get('lean', 0.0); J = dict(B)
        piv = add(B['pelvis'], r)
        for k in ('pelvis', 'hip_n', 'hip_f'): J[k] = add(B[k], r)
        for k in ('chest', 'neck', 'head', 'sh_n', 'sh_f'): J[k] = rot(add(B[k], r), piv, lean)
        hd = P.get('head', (0, 0)); J['head'] = add(J['head'], hd); J['neck'] = add(J['neck'], (hd[0] * 0.4, hd[1] * 0.4))
        for sd in ('n', 'f'):
            sh = J['sh_' + sd]
            ha = P.get('ha_' + sd) or add(B['ha_' + sd], sub(sh, B['sh_' + sd]))
            J['ha_' + sd] = ha
            if sd in self.pole and dist(sh, ha) <= dist(B['sh_' + sd], B['ha_' + sd]) + 1.0:   # folded as in the design
                J['el_' + sd] = self.pole_elbow(sd, sh, ha, lean)
            else: J['el_' + sd] = ik(sh, ha, self.LEN['ua_' + sd], self.LEN['fa_' + sd], self.BEND[sd + '_arm'])
            an = P.get('an_' + sd) or B['an_' + sd]
            J['an_' + sd] = an
            J['kn_' + sd] = ik(J['hip_' + sd], an, self.LEN['th_' + sd], self.LEN['sn_' + sd], self.BEND[sd + '_leg'])
        return J

    def pole_elbow(self, sd, sh, ha, lean, tol=0.12):
        """the elbow of a tightly folded arm: as near the design's elbow (turned with the lean) as the forearm's length
        allows (within tol of it), on either side of the shoulder-hand line. Plain IK takes the elbow's side from the
        hand's direction, which a hand close to the shoulder swings round: the elbow then flops forward or back."""
        B = self.B; L1, L2 = self.LEN['ua_' + sd], self.LEN['fa_' + sd]
        v = sub(B['el_' + sd], B['sh_' + sd]); a0 = math.atan2(v[1], v[0]) + lean
        best, be = None, 1e9
        for k in range(721):
            a = a0 + math.radians((k + 1) // 2 * 0.5 * (1 if k % 2 else -1))
            el = (sh[0] + L1 * math.cos(a), sh[1] + L1 * math.sin(a)); e = abs(dist(el, ha) - L2)
            if e <= tol * L2: return el
            if e < be: best, be = el, e
        return best


LIMB = dict(arm_n=('sh_n', 'el_n', 'ha_n'), arm_f=('sh_f', 'el_f', 'ha_f'), leg_n=('hip_n', 'kn_n', 'an_n'), leg_f=('hip_f', 'kn_f', 'an_f'))
FLESH_LAYERS = dict(far_arm='arm_f', far_leg='leg_f', torso='ribs', near_leg='leg_n', near_arm='arm_n')     # a corpse's clothes follow its limbs


def seg_dist(p, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]; L2 = vx * vx + vy * vy or 1.0
    t = max(0.0, min(1.0, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L2))
    return math.hypot(p[0] - a[0] - vx * t, p[1] - a[1] - vy * t)


# ------------------------------------------------------------ the animation context the designs draw through
LAYER_CARRIER = dict(back='chest', far_arm='sh_f', far_leg='pelvis', torso='body', near_leg='pelvis', head='head',
                     near_arm='sh_n', front='chest')
PT_PIECE = dict(el_f='fa_f', ha_f='fa_f', el_n='fa_n', ha_n='fa_n', sh_n='ua_n', sh_f='ua_f', kn_n='sn_n', kn_f='sn_f',
                an_n='sn_n', an_f='sn_f', hip_n='th_n', hip_f='th_f', head='head', chest='ribs', pelvis='pelvis')


class Ctx:
    def __init__(self, u, P=None, A=None, opts=None, tick=None, death=None):
        self.u, self.P, self.A, self.death = u, P or {}, A, death
        self.opts = dict(opts or {}); self.tick = tick
        self.layer = None; self.motes = []; self.J0 = None; self.S = None; self.landed = {}; self.shift = (0, 0); self.size = None

    # hooks called from scenes/undead.py
    def sprite(self, w, h):
        self.size = (w, h)
        if self.A is None: self.S = frame()
        else:
            sx, sy = self.u.shift; self.S = DSprite(w, h, self.u.ox - sx, self.u.oy - sy)
        self.S.warp = self.warp(None); return self.S

    def set_shift(self, S, dx, dy):
        self.shift = (dx, dy); S.warp = self.warp(None)     # the shift only places the still on its canvas

    def joints(self, J):
        if self.A is None:
            self.J0 = {k: (float(v[0]), float(v[1])) for k, v in J.items()}; return J
        return self.A

    def base(self):
        ox, oy = getattr(self.u, 'ox', 0), getattr(self.u, 'oy', 0)
        return lambda x, y: (x + ox, y + oy)

    def warp(self, name, **kw):
        if name is None: name = self.u.layer_carrier.get(self.layer, LAYER_CARRIER.get(self.layer, 'body'))
        b = self.base()
        if self.A is None: return b
        T = self.tf(name, kw)
        if T is OFF: return lambda x, y: (x - 5000, y - 5000)
        if T is None: return b
        return lambda x, y: b(*T(x, y))

    def head_at(self, A, J):
        """a flesh head (snap_head='round'): drawn at the still's point moved in whole pixels, so its outline keeps
        the still's pixels as it bobs; the teeth and the eye are locked to it as one group (never drifting apart)"""
        if self.A is None or self.u.cfg.get('snap_head') != 'round': return dict(c=A['head'])
        h0 = J['head']; c = (h0[0] + round(A['head'][0] - h0[0]), h0[1] + round(A['head'][1] - h0[1]))
        return dict(c=c, lock=self.lockpix)

    def lockpix(self, S, feats, c):
        """single-pixel features: the still's own pixels, moved together by the whole-pixel shift and turn of the head"""
        b = self.base(); h0 = self.u.J0['head']; W = S.warp or b
        offs = [(f[0][0] - c[0], f[0][1] - c[1]) for f in feats]
        mx = sum(o[0] for o in offs) / len(offs); my = sum(o[1] for o in offs) / len(offs)
        a1 = W(c[0] + mx, c[1] + my); a0 = b(h0[0] + mx, h0[1] + my)
        D = (round(a1[0] - a0[0]), round(a1[1] - a0[1])); Q = []
        for (dx, dy), f in zip(offs, feats):
            if len(f) > 3: i, ex, ey = f[3]; Q.append((Q[i][0] + ex, Q[i][1] + ey)); continue     # placed from another feature
            q = b(h0[0] + dx, h0[1] + dy); Q.append((math.floor(q[0]) + D[0], math.floor(q[1]) + D[1]))
        wp = S.warp; S.warp = None
        for q, f in zip(Q, feats): S.pix([(q[0] + 0.5, q[1] + 0.5)], f[1], f[2])
        S.warp = wp

    # what each carrier does to design coordinates
    def rotation(self, name, kw, P):
        if name in ('hand_n', 'hand_f'):
            sd = name[-1]; a0 = self.u.a0.get(sd, 0.0); return P.get('wa_' + sd, a0) - a0
        if name in ('chest', 'ribs'): return P.get('lean', 0.0)
        return 0.0

    def live(self, name, kw, P, A):
        J0 = self.u.J0; hr = P.get('hrot', 0.0)
        if name == 'seg': return None
        if name == 'skull':                                 # drawn at the posed head; a flesh head can also turn (hrot)
            if not hr: return None
            h = A['head']
            if self.u.cfg.get('snap_head') == 'round': h = (J0['head'][0] + round(h[0] - J0['head'][0]), J0['head'][1] + round(h[1] - J0['head'][1]))
            return lambda x, y: rot((x, y), h, hr)
        if name == 'head' and self.u.cfg.get('snap_head') == 'round':     # rides a flesh head drawn in whole pixels
            h0 = J0['head']; d = (round(A['head'][0] - h0[0]), round(A['head'][1] - h0[1])); h = add(h0, d)
            if hr: return lambda x, y: rot((x + d[0], y + d[1]), h, hr)
            return lambda x, y: (x + d[0], y + d[1])
        if name == 'head' and hr:
            d = sub(A['head'], J0['head']); h = A['head']; return lambda x, y: rot((x + d[0], y + d[1]), h, hr)
        if name == 'head' and self.u.cfg.get('snap_head', True):       # rides the skull, which moves in whole pixels:
            j = int(self.opts.get('jaw', 0) or 0); h, h0 = A['head'], J0['head']       # the same rounding as skull_r()
            d = (round(h[0] - 5) - round(h0[0] - 5), round(h[1] - (11 + j) / 2) - round(h0[1] - 11 / 2))
            return lambda x, y: (x + d[0], y + d[1])
        if name in ('foot_n', 'foot_f'):
            j = 'an_' + name[-1]; d = sub(A[j], J0[j]); return lambda x, y: (x + d[0], y + d[1])
        if name in LIMB:                                    # clothes on a limb: each point rides the bone it lies on
            segs = []
            for a, b in zip(LIMB[name], LIMB[name][1:]):
                p0, p1, q0, q1 = J0[a], J0[b], A[a], A[b]
                da = math.atan2(q1[1] - q0[1], q1[0] - q0[0]) - math.atan2(p1[1] - p0[1], p1[0] - p0[0])
                segs.append((p0, p1, q0, da))
            def f(x, y):
                ds = [seg_dist((x, y), p0, p1) for p0, p1, _, _ in segs]; m = min(ds)
                X = Y = W = 0.0
                for d_, (p0, p1, q0, da) in zip(ds, segs):
                    w = math.exp(-(d_ - m) / 0.7); r = rot((x, y), p0, da)
                    X += w * (r[0] - p0[0] + q0[0]); Y += w * (r[1] - p0[1] + q0[1]); W += w
                return (X / W, Y / W)
            return f
        if name in ('pelvis', 'head', 'sh_n', 'sh_f', 'pt'):
            j = kw.get('j') if name == 'pt' else name
            d = sub(A[j], J0[j]); return lambda x, y: (x + d[0], y + d[1])
        if name in ('chest', 'ribs'):
            r = sub(A['pelvis'], J0['pelvis']); piv = A['pelvis']; lean = P.get('lean', 0.0)
            return lambda x, y: rot((x + r[0], y + r[1]), piv, lean)
        if name == 'body':
            Tc = self.live('chest', {}, P, A); Tp = self.live('pelvis', {}, P, A)
            y0, y1 = J0['chest'][1], J0['pelvis'][1]; sw = P.get('sway', 0.0) * kw.get('k', 1.0)
            def f(x, y):
                w = min(1.0, max(0.0, (y - y0) / (y1 - y0))); p = lerp(Tc(x, y), Tp(x, y), w)
                if y > y1: p = (p[0] + sw * (y - y1) / 6, p[1])
                return p
            return f
        if name in ('hand_n', 'hand_f'):
            sd = name[-1]; h0 = J0['ha_' + sd]
            if P.get('drop_' + sd):                         # let go of: the held thing lies where it fell (c, turned by a)
                c, a = P['drop_' + sd]; return lambda x, y: add(rot((x, y), h0, a), sub(c, h0))
            h1 = A['ha_' + sd]; da = self.rotation(name, kw, P)
            return lambda x, y: add(rot((x, y), h0, da), sub(h1, h0))
        if name == 'flag':
            on = kw.get('on', 'chest'); okw = dict(j=kw.get('j')); Ton = self.live(on, okw, P, A) or ID
            ax, ay = kw['anchor']; L = kw.get('L', 10.0); ph = P.get('wave', 0.0)
            if kw.get('hang'):                              # a tassel or chain: hangs straight down, swings
                a = -self.rotation(on, okw, P) + P.get('dangle', 0.0)
                if kw.get('rigid'): return lambda x, y: Ton(*rot((x, y), (ax, ay), a))     # a weighted chain: a straight pendulum
                return lambda x, y: Ton(*rot((x, y), (ax, ay), a * min(1.0, math.hypot(x - ax, y - ay) / L)))
            amp = P.get('flap', 0.5) * kw.get('k', 1.0); lift = P.get('lift', 0.0) * kw.get('lk', 1.0)
            tr = -self.rotation(on, okw, P) * kw.get('trail', 0.0)       # a pennant keeps streaming back as its pole turns
            def f(x, y):
                d = math.hypot(x - ax, y - ay); uu = min(1.0, d / L)
                q = rot((x, y), (ax, ay), lift * uu + tr * min(1.0, d / 3))
                return Ton(q[0], q[1] + amp * uu * math.sin(ph - d * 0.45))
            return f
        if name == 'swing':
            on = kw.get('on', 'hand_n'); Ton = self.live(on, {}, P, A) or ID; pv = kw['pivot']
            a = -self.rotation(on, {}, P) + P.get('swing', 0.0)
            return lambda x, y: Ton(*rot((x, y), pv, a))
        raise KeyError(name)

    def piece_id(self, name, kw):
        if name == 'seg': return kw['seg']
        if kw.get('id'): return kw['id']
        if name == 'flag':
            if kw.get('cloth'): return 'cloth'
            on = kw.get('on', 'chest'); return PT_PIECE.get(kw.get('j'), 'ribs') if on == 'pt' else on
        if name == 'pt': return PT_PIECE.get(kw.get('j'), 'ribs')
        if name == 'swing': return kw.get('on', 'hand_n')
        if name == 'body': return 'cloth'
        if name == 'chest': return 'chest'
        return name

    def tf(self, name, kw):
        if self.death is None:
            hide = self.P.get('hide', ())
            if hide and kw.get('id', name) in hide: return OFF
            return self.live(name, kw, self.P, self.A)
        pieces, t = self.death
        pid = self.piece_id(name, kw)
        if pid not in pieces: pid = '_default'
        while isinstance(pieces.get(pid), str) and pieces[pid] != OFF: pid = pieces[pid]
        pc = pieces.get(pid)
        if pc == OFF: return OFF
        Tl = self.live(name, kw, self.P, self.A) or ID
        if isinstance(pc, Crumple):
            Tc = pc.tf(t); return lambda x, y: Tc(*Tl(x, y))
        c, a, landed = pc.at(t)
        if landed and getattr(pc, 'replace', None): self.landed[pid] = (pc, c); return OFF
        c0 = pc.c0
        return lambda x, y: add(rot(Tl(x, y), c0, a), sub(c, c0))


class Crumple:
    """cloth with nothing left inside it: it drops and spreads into a heap on the ground"""
    def __init__(self, px, G, top, dur=3.0, spread=0.5, h_end=3.5, delay=0.0):
        self.px, self.G, self.top, self.dur, self.spread, self.h_end, self.delay = px, G, top, dur, spread, h_end, delay

    def tf(self, t):
        u = ease((t - self.delay) / self.dur) if t > self.delay else 0.0
        k = (1 - u) + u * self.h_end / max(1.0, self.G - self.top); px, G, sp = self.px, self.G, self.spread
        return lambda x, y: (px + (x - px) * (1 + sp * u), G - (G - y) * k if y < G else y)


class Pc(Piece):
    """a falling piece; replace: what to draw once it has landed (a shield lying flat ...)"""
    def __init__(self, c0, c1, da=0.0, delay=0.0, vy0=0.0, hop=0.18, replace=None):
        super().__init__(c0, c1, da, delay, vy0, hop); self.replace = replace


# ------------------------------------------------------------ a unit: its design, the rig and its moves
class Unit:
    def __init__(self, key, fn, a0, follow=None, layer_carrier=None, **cfg):
        self.key, self.fn, self.a0, self.follow = key, fn, a0, follow
        self.layer_carrier = layer_carrier or {}; self.cfg = cfg
        ctx = Ctx(self); UD.CTX = ctx
        try: fn()
        finally: UD.CTX = None
        J0 = ctx.J0; self.J0 = J0; self.motes = ctx.motes; self.shift = ctx.shift; self.size = ctx.size
        foot_y = J0['an_n'][1] + 1.5; mx = (J0['an_n'][0] + J0['an_f'][0]) / 2
        self.ox, self.oy = int(round(FX - mx)), int(round(FY - foot_y))
        self.G = foot_y - 0.5                               # the soles rest here (design coordinates)
        self.rig = Rig(J0, self.cfg.get('pole', ()))

    def solve(self, P):
        """the joints for a pose; a hand that holds the same weapon as the other (a two-handed grip, a bowstring)
        is placed on it"""
        A = self.rig.build(P)
        if self.follow and not P.get('free'):
            who, carrier, pt = self.follow
            if callable(pt): pt = pt(P)
            if P.get('follow_pt'): pt = P['follow_pt']
            T = Ctx(self).live(carrier, {}, P, A)
            P = dict(P); q = T(*pt)
            if self.cfg.get('slide') and not P.get('follow_pt'):     # a pole slides through the front hand
                q = self.slide(T, A, who, q)
            P[who] = q; A = self.rig.build(P)
        return P, A

    def slide(self, T, A, who, q):
        """the point on the pole's line nearest to where the grip would be, but within the arm's reach, and never so
        near the shoulder that the arm would fold tighter than most of the way from its design fold to fully folded
        (a folded arm's elbow has no stable side past that: it flips forward)"""
        sd = who[-1]; sh = A['sh_' + sd]; L1, L2 = self.rig.LEN['ua_' + sd], self.rig.LEN['fa_' + sd]; r = (L1 + L2) * 0.95
        dmin = abs(L1 - L2); d0 = dist(self.J0['sh_' + sd], self.J0['ha_' + sd]); rmin = dmin + min(0.8, 0.6 * max(0.0, d0 - dmin))
        p0 = T(*self.J0['ha_' + ('n' if sd == 'f' else 'f')]); d = sub(q, p0); L = math.hypot(*d) or 1; d = (d[0] / L, d[1] / L)
        ts = (sh[0] - p0[0]) * d[0] + (sh[1] - p0[1]) * d[1]; foot = (p0[0] + d[0] * ts, p0[1] + d[1] * ts); h = dist(sh, foot)
        if h >= r: return foot
        w = math.sqrt(r * r - h * h); t = max(ts - w, min(ts + w, L))
        if h < rmin:
            wm = math.sqrt(rmin * rmin - h * h)
            if abs(t - ts) < wm: t = ts + (wm if t >= ts else -wm)
        return (p0[0] + d[0] * t, p0[1] + d[1] * t)

    def draw(self, P, A, opts=None, tick=None, death=None):
        """run the design in the pose: returns (sprite, ctx); the sprite's warp is reset to plain design coordinates"""
        o = dict(self.cfg.get('opts', {})); o.update(P.get('opts', {})); o.update(opts or {})
        ctx = Ctx(self, P, A, o, tick, death); UD.CTX = ctx; self.curP = P
        try: S = self.fn()
        finally: UD.CTX = None
        S.warp = ctx.base()
        return S, ctx

    def layer(self):
        S = frame(); S.warp = Ctx(self).base(); return S

    def tip(self, P, A, which='tip'):
        """where a point of the held weapon is in this pose (design coordinates)"""
        name = self.cfg.get('weapon', 'hand_n'); pt = self.cfg[which]
        return Ctx(self).live(name, self.cfg.get('weapon_kw', {}), P, A)(*pt)

    def eye(self, A):
        x, y = A['head']
        if 'eye_off' in self.cfg:
            o = self.cfg['eye_off']; hr = getattr(self, 'curP', {}).get('hrot', 0.0)
            if hr: o = rot(o, (0, 0), hr)
            return (round(x + o[0]), round(y + o[1]))
        x0, y0 = round(x - 5), round(y - 5.5); return (x0 + 9, y0 + 5)


# ------------------------------------------------------------ effects (drawn in design coordinates)
def eye_trail(S, u, A, t, L=7.0, k=1.0):
    """soul fire leaking from the eye and streaming back past the skull (drawn behind the figure)"""
    if not u.cfg.get('trail', True): return
    ex, ey = u.eye(A); x, y = ex - 4, ey
    l = L * (0.8 + 0.2 * math.sin(2 * math.pi * t * 2)) * k; w = 0.6 * math.sin(2 * math.pi * t)
    S.stroke([(x + 2, y), (x - l * 0.5, y - 1 + w), (x - l, y - 2.2 - w)], [2.2, 1.3, 0.5], 'glow_soul', 3,
             shade='grad', gdir=(1, 0.3), grange=(1, 4), jag=0.12, line=False)


def eye_glow(S, u, A, flare=0):
    x, y = u.eye(A)
    S.pix([(x, y)], 'glow_soul', 5)
    if flare: S.pix([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], 'glow_soul', 4 if flare == 1 else 5)
    if flare >= 2: S.pix([(x + 2, y), (x - 2, y), (x, y - 2), (x, y + 2)], 'glow_soul', 3)


def drift_motes(S, u, t, k=1.0):
    """the design's soul motes, drifting up and winking (t: 0-1 over a loop)"""
    for region, n, seed, ramp, tones in u.motes:
        x0, y0, x1, y1 = region; H = y1 - y0 + 4; rng = np.random.default_rng(seed)
        for j in range(n):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1); tn = tones[rng.integers(len(tones))]; ph = rng.random()
            yy = y0 - 2 + ((y - y0 + 2 - H * t * k) % H); xx = x + 0.8 * math.sin(2 * math.pi * (t + ph))
            tt = max(1, min(5, tn + (1 if math.sin(2 * math.pi * (t * 2 + ph)) > 0.6 else 0)))
            S.pix([(xx, yy)], ramp, tt)


def dust(S, x, G, k=1.0, tone=1):
    S.pix([(x - 3 * k, G - 0.5), (x + 3 * k, G - 0.5), (x - 4 * k, G - 1.5), (x + 4 * k, G - 2)], 'bone', tone)


def star(S, p, r=5, core='silver'):
    """the hit flash: four rays and a hot core"""
    for a in (0, math.pi / 2, math.pi, -math.pi / 2):
        S.stroke([p, add(p, (math.cos(a + 0.35) * r, math.sin(a + 0.35) * r))], [1.6, 0.4], 'glow_soul', 5, **FL)
    S.ellipse(p, 1.4, 1.4, core, 5, **FL)


def sparks(S, p, i, n, seed, spread=(-1.2, 1.0), dist0=4, rise=1.5):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        a = rng.uniform(*spread); d = rng.uniform(dist0, dist0 + 5) + i * 3
        S.pix([(p[0] + math.cos(a) * d, p[1] + math.sin(a) * d - i * rise)], 'glow_soul', int(rng.choice((2, 3, 4))))


def streaks(S, a, b, n=3, w=4.0, seed=0, ramp='glow_soul'):
    """speed lines behind a thrust, from where the point was (a) to where it is (b)"""
    rng = np.random.default_rng(seed); d = sub(b, a); L = math.hypot(*d) or 1; nx, ny = -d[1] / L, d[0] / L
    for k in range(n):
        o = (k - (n - 1) / 2) * w / max(1, n - 1) + rng.uniform(-0.4, 0.4); f = 0.15 + 0.25 * rng.random()
        p0 = (a[0] + d[0] * f + nx * o, a[1] + d[1] * f + ny * o); p1 = (b[0] - d[0] * 0.12 + nx * o * 0.4, b[1] - d[1] * 0.12 + ny * o * 0.4)
        S.stroke([p0, p1], [0.4, 1.1], ramp, 3 if k != n // 2 else 4, **FL)


def tip_angle(sh, p): return math.atan2(p[1] - sh[1], p[0] - sh[0])


# ------------------------------------------------------------ states
def pose_P(u, base, **kw):
    P = dict(base); P.update(kw); return P


def drag_weapon(u, P):
    """a weapon dragged along the ground: turned so its point stays on the ground wherever the hand is"""
    d = u.cfg.get('drag')
    if not d or not P.get('ha_n'): return
    hy = P['ha_n'][1]; v = max(-1.0, min(1.0, (u.G - d.get('lift', 0.7) - hy) / d['L']))
    P['wa_n'] = math.pi - math.asin(v)


def idle(u, n=8):
    """the guard: a knee bob, the skull a frame behind, the hands and weapon a frame later, cloth swaying and
    streaming, the eye fire and any soul flame flickering, motes drifting, the jaw clicks once"""
    out = []; c = u.cfg; R = c.get('rest', {}); a0n, a0f = R.get('wa_n', u.a0.get('n', 0.0)), R.get('wa_f', u.a0.get('f', 0.0))
    for i in range(n):
        t = i / n; tl = (i - 1) / n
        dy = 0.6 * (1 - math.cos(2 * math.pi * t)); dyl = 0.6 * (1 - math.cos(2 * math.pi * tl))
        P = dict(root=(0, dy), head=(0, dyl - dy + 0.3 * s(t - 0.2)), sway=0.5 * s(t - 0.15), wave=2 * math.pi * t, flap=0.6,
                 lift=0.08 + 0.05 * s(t), dangle=0.12 * s(t - 0.1), swing=0.12 * s(t - 0.2),
                 ha_n=add(add(u.J0['ha_n'], R.get('hand_n', (0, 0))), (0, 0 if c.get('idle_hold') else dyl)),
                 ha_f=add(add(u.J0['ha_f'], R.get('hand_f', (0, 0))), (0, 0 if c.get('idle_hold') else 0.7 * dyl)),
                 wa_n=a0n + c.get('idle_wob', 0.05) * s(t - 0.25), wa_f=a0f + c.get('idle_wob_f', 0.0) * s(t - 0.3),
                 jaw=1 if i == 5 else 0, opts=dict(R.get('opts', {}), jaw=1 if i == 5 else 0), hrot=c.get('idle_hroll', 0.0) * s(t - 0.3))
        drag_weapon(u, P)
        P, A = u.solve(P)
        B = u.layer(); F = u.layer()
        eye_trail(B, u, A, t)
        S, ctx = u.draw(P, A, tick=i)
        eye_glow(S, u, A); drift_motes(F, u, t)
        out.append(stack(B.render(**STYLE), S.render(**STYLE), F.render(**STYLE)))
    return out


def foot_path(u, ph, cx, S=10.0, lift=3.2):
    ph %= 1; G = u.G
    if ph < 0.5: return (cx + S / 2 - S * ph / 0.5, G - 1)
    v = (ph - 0.5) / 0.5; e = v * v * (3 - 2 * v)
    return (cx - S / 2 + S * e, G - 1 - lift * math.sin(math.pi * v))


def walk(u, n=8):
    """the march: feet on a contact-pass cycle, the pelvis lowest at each contact, the body leans in, the skull and
    the arms lag, cloth streams back, grave dust at each footfall"""
    out = []; c = u.cfg; a0n, a0f = u.a0.get('n', 0.0), u.a0.get('f', 0.0)
    px = u.J0['pelvis'][0]; cn = px - 2.5 + c.get('walk_dx', 0); cf = px + 2.5 + c.get('walk_dx', 0)
    stride = c.get('stride', 10.0); sw_n, sw_f = c.get('arm_swing', (0.6, 1.2))
    for i in range(n):
        t = i / n; tl = (i - 1) / n
        bob = c.get('bob', 1.3); lift_n, lift_f = c.get('foot_lift', (3.2, 3.2))
        dy = bob * (0.5 + 0.5 * math.cos(4 * math.pi * t)); dyl = bob * (0.5 + 0.5 * math.cos(4 * math.pi * tl))
        P = dict(root=(0.4 * s(2 * t), dy), lean=c.get('walk_lean', 0.06) + c.get('walk_lean_wob', 0.0) * s(2 * t - 0.1),
                 head=(0, (dyl - dy) * 0.8), sway=-0.8 + 0.5 * s(2 * t),
                 wave=2 * math.pi * t * 2, flap=0.8, lift=0.22 + 0.06 * s(2 * t), dangle=-0.25 + 0.15 * s(2 * t), swing=-0.2 + 0.2 * s(2 * t),
                 an_n=foot_path(u, t, cn, stride, lift_n), an_f=foot_path(u, t + 0.5, cf, stride, lift_f),
                 hrot=c.get('walk_hroll', 0.0) * s(t - 0.15),
                 ha_n=add(u.J0['ha_n'], (sw_n * s(t), dyl)), ha_f=add(u.J0['ha_f'], (sw_f * s(t + 0.5), 0.8 * dyl)),
                 wa_n=a0n + c.get('walk_wob', 0.08) * s(t - 0.2), wa_f=a0f + c.get('walk_wob_f', 0.0) * s(t - 0.3))
        P['ha_n'] = add(P['ha_n'], c.get('walk_hand_n', (0, 0))); P['ha_f'] = add(P['ha_f'], c.get('walk_hand_f', (0, 0)))
        if 'walk_dangle' in c: P['dangle'] = c['walk_dangle'](t)
        if 'walk_wa_n' in c: P['wa_n'] += c['walk_wa_n'] - a0n
        if 'walk_wa_f' in c: P['wa_f'] += c['walk_wa_f'] - a0f
        P.update(c.get('walk_extra', {}))
        drag_weapon(u, P)
        P, A = u.solve(P)
        B = u.layer(); F = u.layer()
        for ph, cx in ((t, cn), ((t + 0.5) % 1, cf)):                       # dust where a foot has just landed
            if 0.0 <= ph < 0.13:
                x = cx + stride / 2 - stride * ph / 0.5
                F.pix([(x - 3, u.G - 1), (x - 4, u.G - 2), (x + 3, u.G - 1.5)], 'bone', 1); F.pix([(x - 5, u.G - 2.5)], 'bone', 2)
        eye_trail(B, u, A, t, L=9)
        if 'walk_fx' in c: c['walk_fx'](u, P, A, B, F, i)
        S, ctx = u.draw(P, A, tick=i)
        eye_glow(S, u, A); drift_motes(F, u, t, k=0.6)
        out.append(stack(B.render(**STYLE), S.render(**STYLE), F.render(**STYLE)))
    return out


def attack_poses(u):
    """the attack table as full poses (P, A) per frame"""
    out = []
    for i, f in enumerate(u.cfg['attack']):
        P = dict(root=f.get('root', (0, 0)), lean=f.get('lean', 0.0), head=f.get('head', (0, 0)), jaw=f.get('jaw', 0),
                 an_f=add(u.J0['an_f'], f.get('foot', (0, 0))), an_n=add(u.J0['an_n'], f.get('foot_n', (0, 0))),
                 sway=-1.2 * f.get('lean', 0.0) * 3 + f.get('sway', 0.0), wave=f.get('wave', i * 0.9), flap=0.7,
                 lift=f.get('lift', 0.15), dangle=f.get('dangle', 0.0), swing=f.get('swing', 0.0),
                 wa_n=f.get('wa', u.a0.get('n', 0.0)), wa_f=f.get('wa_f', u.a0.get('f', 0.0)),
                 opts=dict(f.get('opts', {}), jaw=f.get('jaw', 0)))
        for k in ('free', 'follow_pt'):
            if f.get(k) is not None: P[k] = f[k]
        J0 = u.rig.build(P)
        if f.get('hn') is not None: P['ha_n'] = add(J0['sh_n'], f['hn'])
        if f.get('hf') is not None: P['ha_f'] = add(J0['sh_f'], f['hf'])
        elif f.get('hf_root', True): P['ha_f'] = add(add(u.J0['ha_f'], f.get('root', (0, 0))), f.get('hf_off', (0, 0)))
        if f.get('ha_n_abs'): P['ha_n'] = f['ha_n_abs']
        P, A = u.solve(P)
        out.append((P, A))
    return out


def attack(u):
    """anticipation, the swing as a smear, the hit (a flash at the striking point), follow-through, lingering sparks,
    back to guard. Ranged units draw, loose (the projectile leaves: tools draw it as its own sprite) and re-nock."""
    c = u.cfg; poses = attack_poses(u); out = []; HIT = c['hit']
    for i, ((P, A), f) in enumerate(zip(poses, c['attack'])):
        B, F, M = u.layer(), u.layer(), u.layer(); T_ = None          # M: the smear, behind the figure and its weapon
        eye_trail(B, u, A, i / 8, L=6)
        if 'tip' in c:
            tip = u.tip(P, A); sh = A[c.get('pivot', 'sh_n')]
            if f.get('smear'):                                          # the swing: a crescent from the last tip to this one
                Pp, Ap = poses[i - 1]; tp = u.tip(Pp, Ap); a1, a2 = tip_angle(sh, tp), tip_angle(sh, tip)
                if f['smear'] == 'arc':
                    R = dist(sh, tip) + 0.5; L_ = c.get('smear_w', 9)
                    a1 = a2 - wrap(a2 - a1) * f.get('smear_k', 1.0)
                    crescent(F if f.get('smear_front', False) else M, sh, R - L_, R, a1, a2, lead=f.get('lead', 1.0))
                elif f['smear'] == 'thrust':
                    streaks(F if f.get('smear_front', False) else M, tp, tip, n=3, w=4, seed=i)
            if f.get('fade'):                                           # the smear fading on the follow-through
                Pp, Ap = poses[i - 1]; tp = u.tip(Pp, Ap); a1, a2 = tip_angle(sh, tp), tip_angle(sh, tip)
                T_ = frame(); T_.warp = Ctx(u).base(); R = dist(sh, tip) + 0.5; L_ = c.get('smear_w', 9)
                if f['fade'] == 'arc': crescent(T_, sh, R - L_, R, a2 - wrap(a2 - a1) * 1.3, a2, lead=0.7)
                else: streaks(T_, tp, tip, n=3, w=3, seed=i)
            if i == HIT: star(F, add(tip, c.get('flash_off', (0, 0))), r=c.get('flash_r', 5))
            if HIT < i <= HIT + 3:                                      # sparks drifting off the swing
                Ph, Ah = poses[HIT]; hp = add(u.tip(Ph, Ah), c.get('flash_off', (0, 0)))
                sparks(F, hp, i - HIT - 1, (7, 5, 3)[i - HIT - 1], 40 + i, spread=c.get('spark_spread', (-1.2, 1.0)))
        if 'fx' in f: f['fx'](u, P, A, B, F, i)
        S, ctx = u.draw(P, A, tick=i)
        eye_glow(S, u, A, f.get('flare', 0)); drift_motes(F, u, i / 8)
        layers = [B.render(**STYLE), M.render(**STYLE), S.render(**STYLE)]
        if T_ is not None: layers.append(dither(T_.render(**STYLE), 0.5))
        layers.append(F.render(**STYLE))
        out.append(stack(*layers))
    return out


DEATH_POSES = [
    dict(root=(-2, 0.5), lean=-0.3, head=(-1.5, -1.2), hn=(-9, -3), hf=(3, -2), jaw=2, flare=2, da=-0.5),
    dict(root=(-1.5, 2.5), lean=-0.12, head=(-0.6, 1.4), hn=(-5, 5), hf=(1, 3), jaw=1, flare=0, da=0.25)]
LAND = dict(ua_f=(7, 0), fa_f=(11, 0), th_f=(3, 0), sn_f=(6, 0), th_n=(-5, 0), sn_n=(-9, 0), ua_n=(-2, -2.5), fa_n=(-8, -1.2), neck=(0, -4))


def death_pose(u, D_):
    c = u.cfg; P = dict(root=D_['root'], lean=D_['lean'], head=D_['head'], jaw=D_['jaw'], sway=1.0, wave=1.0, flap=0.6, lift=-0.1,
                        dangle=0.3, wa_n=u.a0.get('n', 0.0) + D_['da'] * c.get('death_wa_k', 1.0), wa_f=u.a0.get('f', 0.0) + D_.get('daf', 0.0),
                        opts=dict(jaw=D_['jaw']))
    J0 = u.rig.build(P)
    if not c.get('death_keep_hands'):
        P['ha_n'] = add(J0['sh_n'], D_['hn']); P['ha_f'] = add(add(u.J0['ha_f'], D_['root']), D_['hf'])
    return u.solve(P)


def make_pieces(u, P, A):
    """every part of the sagging body as a loose piece: where it lands, how far it turns"""
    c = u.cfg; G = u.G - 1; px = A['pelvis'][0]; rng = np.random.default_rng(len(u.key) * 7 + 3); pieces = {}
    for k, (a, b) in SEGS.items():
        if k == 'neck': pieces[k] = 'ribs'; continue
        p0, p1 = A[a], A[b]; m = lerp(p0, p1, 0.5); phi = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        tgt = min((0.0, math.pi, -math.pi), key=lambda q: abs(q - phi)) + rng.uniform(-0.35, 0.35)
        da = tgt - phi; hl = dist(p0, p1) / 2
        x, dy = LAND[k]; y = G - hl * abs(math.sin(tgt)) - 0.6 + dy
        pieces[k] = Pc(m, (px + x, y), da, delay=rng.uniform(0, 0.15))
    pieces['ribs'] = Pc(A['chest'], (px + 1, G - 6.5), -1.15)
    pieces['pelvis'] = Pc(A['pelvis'], (px - 1, G - 1.5), 0.35)
    pieces['skull'] = Pc(A['head'], (px + 5, G - 8), 0.0, 0.25, hop=0.12)
    pieces['cloth'] = Crumple(px, u.G, A['chest'][1], **c.get('crumple', {}))
    pieces['chest'] = 'ribs'; pieces['sh_n'] = 'ribs'; pieces['sh_f'] = 'ribs'; pieces['_default'] = 'ribs'
    pieces['head'] = Pc(A['head'], (px + 19, G - c.get('helm_y', 1.0)), 2 * math.pi, 0.0, vy0=-3.2, hop=0.2)
    wa = P.get('wa_n', u.a0.get('n', 0.0)); tgt = c.get('w_land', min((0.0, math.pi, -math.pi), key=lambda q: abs(q - wa)))
    pieces['hand_n'] = Pc(A['ha_n'], (px + c.get('w_land_x', -3), G - c.get('w_land_y', 0.8)), tgt - wa, 0.0, vy0=-1.0, hop=0.3)
    pieces['hand_f'] = Pc(A['ha_f'], (px + 12, G - 1.0), 0.0, 0.1, hop=0.1)
    for k, v in c.get('pieces', {}).items():
        pieces[k] = v(u, P, A, px, G) if callable(v) else v
    return pieces


# a body of flesh does not come apart: it buckles at the knees and falls on its face (offsets in design px: root,
# the feet from where they stand, the hands from the posed shoulder (hn/hf) or the design's hands turned with the body)
FALL = [
    dict(root=(-2, 0.5), lean=-0.22, head=(-1.2, -0.8), hrot=-0.25, jaw=2.5, flare=2, hk=0.0, hn_off=(-3, -3), hf_off=(-2, -3)),
    dict(root=(-1.5, 3), lean=0.05, head=(0.4, 1.2), hrot=0.3, jaw=1.5, flare=0, hk=0.0, hn_off=(-1, 3), hf_off=(-1, 3)),
    dict(root=(0, 7), lean=0.35, head=(0.3, 0.8), hrot=0.45, jaw=1.0, hk=0.0, hn_off=(0.5, 7), hf_off=(0.5, 7), an_n=(-2, 0), an_f=(-1, 0)),
    dict(root=(2, 10), lean=0.85, head=(0.4, 0.6), hrot=0.65, jaw=1.0, hn=(4, 7), hf=(3, 7), an_n=(-7, -0.5), an_f=(-5, -1)),
    dict(root=(4, 12.8), lean=1.42, head=(0.6, 0.4), hrot=1.2, jaw=2.0, hn=(7, 2.5), hf=(5, 1.5), an_n=(-13, -2.5), an_f=(-11, -3), impact=True),
    dict(root=(4, 11.6), lean=1.34, head=(0.4, -1.0), hrot=1.05, jaw=2.5, hn=(7, 2), hf=(5, 1), an_n=(-13, -3.5), an_f=(-11, -4)),
    dict(root=(4, 12.8), lean=1.47, head=(0.8, 0.6), hrot=1.3, jaw=2.0, hn=(7.5, 3), hf=(5.5, 2), an_n=(-13, -2.5), an_f=(-11, -3)),
    dict(root=(4, 12.8), lean=1.47, head=(0.8, 0.6), hrot=1.3, jaw=2.0, hn=(7.5, 3), hf=(5.5, 2), an_n=(-13, -2.5), an_f=(-11, -3))]


def fall_pose(u, f, i=0):
    c = u.cfg; G = u.G - 0.5; k = c.get('fall_k', 1.0)
    sc = lambda v: (v[0] * k, v[1] * k)
    P = dict(root=sc(f['root']), lean=f['lean'], head=f.get('head', (0, 0)), hrot=f.get('hrot', 0.0), jaw=f.get('jaw', 0), sway=0.6,
             wave=f.get('wave', 1.0), flap=0.5, lift=-0.1, dangle=0.3, swing=0.0,
             wa_n=u.a0.get('n', 0.0) + f.get('da', 0.0), wa_f=u.a0.get('f', 0.0) + f.get('daf', 0.0), opts=dict(jaw=f.get('jaw', 0)))
    fs = c.get('fall_set', [])                          # per frame: what this unit's gear does as it falls
    if i < len(fs):
        e = dict(fs[i]); P['opts'].update(e.pop('opts', {})); P.update(e)
    for sd in ('n', 'f'):
        if 'an_' + sd in f: P['an_' + sd] = add(u.J0['an_' + sd], sc(f['an_' + sd]))
    J0 = u.rig.build(P)
    for sd in ('n', 'f'):
        sh = J0['sh_' + sd]
        if 'ha_%s_abs' % sd in f: h = f['ha_%s_abs' % sd]
        elif 'h' + sd in f: h = add(sh, sc(f['h' + sd]))
        else:
            o = rot(sub(u.J0['ha_' + sd], u.J0['sh_' + sd]), (0, 0), P['lean'] * f.get('hk', 1.0)); h = add(add(sh, o), f.get('h%s_off' % sd, (0, 0)))
        P['ha_' + sd] = (h[0], min(h[1], G - 1.0))
    return u.solve(P)


def death_fall(u):
    """struck: the head snaps back, the eye flares, the jaw drops; the soul goes out of it; the knees buckle, it drops to
    them and pitches forward onto its face; it bounces once and lies still (hold the last frame)"""
    out = []; c = u.cfg; G = u.G - 0.5; Gf = u.G + u.oy
    for i, f in enumerate(c.get('fall', FALL)):
        P, A = fall_pose(u, f, i); B = u.layer(); F = u.layer()
        o = dict(c.get('death_opts', {}))
        if i >= 2: o.update(eye=None, eyes=0, fire=False, soul=False)
        S, ctx = u.draw(P, A, opts=o, tick=20 + i)
        if i < 2: eye_glow(S, u, A, f.get('flare', 0))
        if i == 1:                                                      # the soul leaving: a wisp out of the eye
            x, y = u.eye(A)
            F.stroke([(x, y), (x + 1, y - 4), (x - 1, y - 8), (x + 0.5, y - 11)], [1.6, 1.8, 1.2, 0.5], 'glow_soul', 4,
                     shade='grad', gdir=(0, 1), grange=(2, 5), jag=0.1, line=False)
        if i == 2:
            x, y = A['head'][0] + 1, A['head'][1] - 12
            F.stroke([(x, y + 6), (x - 1, y + 2), (x + 0.5, y - 2)], [1.4, 1.2, 0.5], 'glow_soul', 3, **FL)
            F.pix([(x - 2, y - 4), (x + 2, y - 1), (x + 1, y - 6)], 'glow_soul', 2)
        if i == 3:
            x, y = A['head'][0] + 1, A['head'][1] - 20
            F.pix([(x, y), (x - 1, y - 3), (x + 2, y + 2)], 'glow_soul', 2); F.pix([(x + 1, y - 6)], 'glow_soul', 1)
        if f.get('impact'):                                             # the body hits the ground: dust along it
            for x in (A['pelvis'][0] - 6, A['chest'][0], A['head'][0] + 3): dust(F, x, G + 0.5, k=1.3, tone=2)
        if i == 5:
            for x in (A['pelvis'][0] - 8, A['head'][0] + 6): dust(F, x, G + 0.5, k=1.8, tone=1)
        if 'death_fx' in c: c['death_fx'](u, P, A, B, F, i, None, i)
        body = clip_below(S.render(**STYLE), Gf)
        out.append(stack(B.render(**STYLE), body, F.render(**STYLE)))
    return out


def death(u):
    """struck: knocked back, the eye flares, the jaw drops; the soul goes out of it as a wisp; then nothing holds the
    bones together: every part falls on its own, bounces and settles into a pile; helms pop off and roll, weapons
    clatter down, shields tip over, cloth slumps into a heap (hold the last frame)"""
    if u.cfg.get('death') == 'fall': return death_fall(u)
    out = []; c = u.cfg
    for i, D_ in enumerate(DEATH_POSES):
        P, A = death_pose(u, D_)
        S0 = u.layer(); F = u.layer(); B = u.layer()
        if i == 0: eye_trail(B, u, A, 0.2, L=8)
        S, ctx = u.draw(P, A, tick=20 + i); eye_glow(S, u, A, D_['flare'])
        if i == 1:                                                      # the soul leaving: a wisp out of the eye
            x, y = u.eye(A)
            F.stroke([(x, y), (x + 1, y - 4), (x - 1, y - 8), (x + 0.5, y - 11)], [1.6, 1.8, 1.2, 0.5], 'glow_soul', 4,
                     shade='grad', gdir=(0, 1), grange=(2, 5), jag=0.1, line=False)
        out.append(stack(B.render(**STYLE), S.render(**STYLE), F.render(**STYLE)))
    P, A = death_pose(u, DEATH_POSES[1]); pieces = make_pieces(u, P, A); G = u.G - 1
    Gf = u.G + u.oy                                                     # the ground in frame rows
    prev = {}
    for k in range(6):
        t = k + 0.9; F = u.layer(); B = u.layer()
        S, ctx = u.draw(P, A, opts=dict(dict(eye=None, eyes=0, fire=False, soul=False), **c.get('death_opts', {})), tick=30 + k, death=(pieces, t))
        for pid, (pc, cc) in ctx.landed.items(): pc.replace(S, cc, u)
        for pid, pc in pieces.items():                                  # a puff of grave dust where a piece lands
            if isinstance(pc, Pc):
                cc, a, landed = pc.at(t)
                if landed and not pc.at(t - 1)[2]: dust(F, cc[0], G + 0.5)
        if k == 0:                                                      # the soul rising out of it, fading
            x, y = A['head'][0] + 2, A['head'][1] - 10
            F.stroke([(x, y + 6), (x - 1, y + 2), (x + 0.5, y - 2)], [1.4, 1.2, 0.5], 'glow_soul', 3, **FL)
            F.pix([(x - 2, y - 4), (x + 2, y - 1), (x + 1, y - 6)], 'glow_soul', 2)
        if k == 1:
            x, y = A['head'][0] + 2, A['head'][1] - 16
            F.pix([(x, y), (x - 1, y - 3), (x + 2, y + 2)], 'glow_soul', 2); F.pix([(x + 1, y - 6)], 'glow_soul', 1)
        if 'death_fx' in c: c['death_fx'](u, P, A, B, F, k, pieces, t)
        body = clip_below(S.render(**STYLE), Gf)
        out.append(stack(B.render(**STYLE), body, F.render(**STYLE)))
    return out


def flat_disc(r, ramp='plum', rim='metal', emblem='bone'):
    """a round shield lying flat on the ground"""
    def f(S, c, u):
        G = u.G - 1
        S.warp = Ctx(u).base()
        S.ellipse((c[0], G - 0.8), r + 0.2, 2.2, rim, 3, **MT)
        S.ellipse((c[0] + 0.3, G - 1.0), r - 1.2, 1.3, ramp, 2, **MT)
        if emblem: S.pix([(c[0], G - 1.5), (c[0] + 1, G - 1.5)], emblem, 3)
    return f


def slab(L, ramp, tone=2, trim=None, h=3.0, studs=None):
    """a big shield or lid fallen flat on its face: its back edge on the ground"""
    def f(S, c, u):
        G = u.G - 1; S.warp = Ctx(u).base(); x0, x1 = c[0] - L / 2, c[0] + L / 2
        S.poly([(x0, G + 0.6), (x0 + 1, G - h), (x1 - 1, G - h - 0.3), (x1, G + 0.6)], trim or ramp, tone, **MT)
        S.poly([(x0 + 1, G - 0.2), (x0 + 1.6, G - h + 0.8), (x1 - 1.6, G - h + 0.6), (x1 - 1, G - 0.2)], ramp, tone, **MT)
        if studs: S.pix([(x0 + 2 + j * (L - 4) / (studs - 1), G - h + 0.4) for j in range(studs)], 'silver', 4)
    return f


# ------------------------------------------------------------ the grave (spawn)
def mound(S, cx, G, h, w=13, seed=0, front=True, open_=0.0):
    """the grave: a low heap of dark earth with a crust of snow; front=False draws the far rim (behind the body)"""
    rng = np.random.default_rng(seed)
    if h <= 0.2: return
    top = []
    for k in range(11):
        v = k / 10; x = cx - w + 2 * w * v
        y = G - h * math.sin(math.pi * v) ** 0.6 - (0.6 * rng.random() if 0 < k < 10 else 0)
        if open_ and abs(v - 0.5) < 0.22 * open_: y += h * 0.8 * open_
        top.append((x, y))
    if front:
        S.poly([(cx - w - 1, G + 0.8)] + top + [(cx + w + 1, G + 0.8)], 'soil', 2, shade='cluster', dark=0.5, hi=0.25, lit=0, jag=0.15,
               line=False, tex=[dict(kind='mottle', scale=1.2, thr=0.7)])
        for k in range(1, 10):
            if rng.random() < 0.6 and not (open_ and abs(k / 10 - 0.5) < 0.22 * open_):
                S.pix([top[k], (top[k][0] + 1, top[k][1])], 'snow', 2 + int(rng.random() < 0.4))
        for _ in range(3):
            x = cx + rng.uniform(-w * 0.7, w * 0.7); S.pix([(x, G - rng.uniform(0.3, max(0.4, h * 0.5)))], 'slate', 3)
    else:
        S.poly([(cx - w + 2, G)] + [(x, y - 1.2) for x, y in top[2:-2]] + [(cx + w - 2, G)], 'soil', 1, shade='flat', jag=0.1, line=False)


def clods(S, cx, G, t, n=13, seed=0, speed=1.0):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        vx = rng.uniform(-2.2, 2.2) * speed; vy = -rng.uniform(2.5, 4.5) * speed; x0 = cx + rng.uniform(-4, 4)
        x = x0 + vx * t; y = G - 3 + vy * t + 0.5 * 1.1 * t * t
        if y > G: continue
        if rng.random() < 0.4: S.ellipse((x, y), 1.1, 1.0, 'soil', 4, shade='flat', jag=0.1, line=False)
        else: S.pix([(x, y)], 'soil', int(rng.integers(3, 5)))
        if rng.random() < 0.3: S.pix([(x + 1, y)], 'snow', 2)


SPAWN = [  # depth the body is sunk, lean, the weapon hand (from the shoulder's x, the ground's y), weapon angle offset ...
    dict(depth=None, h=2.5, open=0.0),
    dict(depth=40, h=3.5, open=0.4, hn=(0, -11), wk=0.0, burst=0),
    dict(depth=30, h=3.5, open=0.8, hn=(1, -15), wk=0.15, burst=1, lean=0.1),
    dict(depth=21, h=3.5, open=1.0, hn=(-2, -14), hf=(9, -1), wk=0.45, burst=2, lean=0.25, flare=2, jaw=1),
    dict(depth=13, h=3.2, open=1.0, hn=(-4, -13), hf=(11, -6), wk=0.75, lean=0.28, flare=1),
    dict(depth=7, h=3.0, open=1.0, wk=0.9, lean=0.22, an_n=(-3, -2.5), an_f=(2, 0)),
    dict(depth=3, h=2.4, open=1.0, wk=1.0, lean=0.14, head=(0.6, 0.5), dirt=1),
    dict(depth=1, h=1.6, open=1.0, wk=1.0, lean=0.06, head=(-0.6, 0), dirt=2),
    dict(depth=0, h=0.9, open=1.0, wk=1.0, lean=0.0, head=(0, -0.3), fade=0.5, flare=1),
    dict(depth=0, h=0.0, open=1.0, wk=1.0, lean=0.0)]


def spawn(u):
    """rising from the grave: the earth heaves and soul light leaks from its cracks; the weapon breaks the surface
    first and dirt flies; the arm, then the head come up, the eye ignites; it hauls itself out, steps up, shakes
    the dirt off and settles into its guard as the grave sinks away (the last frame is idle's first)"""
    out = []; c = u.cfg; cx = u.J0['pelvis'][0] + 1 + c.get('grave_dx', 0); G = u.G; Gf = G + u.oy; W = c.get('grave_w', 13)
    a0n = u.a0.get('n', 0.0); up = c.get('spawn_wa', -math.pi / 2); TB = c.get('spawn_table', SPAWN)
    for i, Sp in enumerate(TB):
        if i == len(TB) - 1: out.append(idle(u)[0]); break
        Bk, Fr = u.layer(), u.layer()
        mound(Bk, cx, G, Sp['h'], w=W, seed=60, front=False, open_=Sp['open'])
        body = None
        if Sp['depth'] is not None:
            d = Sp['depth']; wk = Sp.get('wk', 1.0)
            P = dict(root=(Sp.get('rx', 0.0), d), lean=Sp.get('lean', 0.0), head=Sp.get('head', (0, 0)), jaw=Sp.get('jaw', 0), sway=0.3, wave=i, flap=0.4,
                     lift=0.0, wa_n=up + (a0n - up) * wk, wa_f=u.a0.get('f', 0.0), opts=dict(jaw=Sp.get('jaw', 0), eye='glow_soul' if i >= 3 else None,
                                                                                    eyes=1 if i >= 3 else 0))
            P['an_n'] = add(u.J0['an_n'], Sp['an_n']) if 'an_n' in Sp else add(u.J0['an_n'], (0, d))
            P['an_f'] = add(u.J0['an_f'], Sp['an_f']) if 'an_f' in Sp else add(u.J0['an_f'], (0, d))
            J0 = u.rig.build(P)
            hn = c.get('spawn_hn', {}).get(i, Sp.get('hn')); hf = c.get('spawn_hf', {}).get(i, Sp.get('hf'))
            P['ha_n'] = add((J0['sh_n'][0], G), hn) if hn else add(u.J0['ha_n'], (0, d))
            P['ha_f'] = add((J0['sh_f'][0], G), hf) if hf else add(u.J0['ha_f'], (0, d))
            R = c.get('rest', {})                           # a held thing comes up as it is carried, not as it is used
            for sd, h in (('n', hn), ('f', hf)):
                rel = c.get('spawn_h%s_rel' % sd, {}).get(i)
                if rel is not None: P['ha_' + sd] = add(P['ha_' + sd], rel)
                elif not h: P['ha_' + sd] = add(P['ha_' + sd], R.get('hand_' + sd, (0, 0)))
            P['wa_f'] = c.get('spawn_wf', {}).get(i, R.get('wa_f', P['wa_f']))
            P['opts'].update(R.get('opts', {}))
            for k in ('ha_n', 'ha_f'):                      # a table can place the hands, the weapon, a dropped thing
                if Sp.get(k + '_abs'): P[k] = Sp[k + '_abs']
            for k in ('wa_n', 'drop_n', 'free', 'hrot'):
                if k in Sp: P[k] = Sp[k]
            P['opts'].update(Sp.get('opts', {}))
            P, A = u.solve(P)
            Bd, ctx = u.draw(P, A, tick=40 + i)
            if i >= 3 and not Sp.get('noeye'): eye_glow(Bd, u, A, Sp.get('flare', 0))
            body = clip_below(Bd.render(**STYLE), Gf - 0.5 + c.get('spawn_clip', 0))
            for x in Sp.get('puff', ()): dust(Fr, x, G + 0.5, k=1.3, tone=2)          # something heavy set down
            if Sp.get('dirt'):
                rng = np.random.default_rng(70 + i)
                for _ in range(8 - 3 * Sp['dirt']):
                    x = A['pelvis'][0] + rng.uniform(-6, 7); y = A['chest'][1] + rng.uniform(-6, 20) + Sp['dirt'] * 2
                    Fr.pix([(x, y)], 'soil', int(rng.integers(2, 5)))
        if i == 0:
            for (x0, x1) in ((-6, -2), (1, 5), (-1, 1)):
                Fr.stroke([(cx + x0, G - 1.5), (cx + (x0 + x1) / 2, G - 2.4), (cx + x1, G - 1.8)], 0.6, 'glow_soul', 4, **FL)
            Fr.pix([(cx - 3, G - 6), (cx + 2, G - 8), (cx, G - 11)], 'glow_soul', 3)
        if Sp.get('burst') is not None:
            clods(Fr, cx, G, Sp['burst'] + 0.6, seed=80)
            if Sp['burst'] == 0:
                Fr.stroke([(cx - 7, G - 2), (cx - 3, G - 4), (cx + 3, G - 4), (cx + 8, G - 2)], 0.8, 'glow_soul', 4, **FL)
        Fm = u.layer(); mound(Fm, cx, G, Sp['h'], w=W, seed=60, front=True, open_=Sp['open'])
        mo = Fm.render(**STYLE)
        if Sp.get('fade'): mo = dither(mo, Sp['fade'])
        out.append(stack(Bk.render(**STYLE), body if body else (None, None), mo, Fr.render(**STYLE)))
    return out


STATES = ('idle', 'walk', 'attack', 'death', 'spawn')


def render(u):
    return dict(idle=idle(u), walk=walk(u), attack=attack(u), death=death(u), spawn=spawn(u))


if __name__ == '__main__':
    from scenes.anim_units_cfg import UNITS
    key, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    u = UNITS[key](); R = render(u)
    for k, frs in R.items(): print(k, len(frs))
