"""Animation for the living (Frostgrave's enemies), on the undead's rig (scenes/anim_units.py): the same two-bone IK,
the same carriers (gear rides the hand that holds it, clothes ride the body, the head's things ride the head) and
the same rules from the reference GIFs (constant small motion in the idle, anticipation before each action, a smear
on the swing).

What differs from the legion: no soul fire (no eye glow, eye trail or soul wisps). No white effects at all: no snow
puffs at the feet or where a body lands, no white flash or sparks on a steel hit, no speed lines on a thrust (review
20261201-1706); only fire and holy light flash and spark. The living die by falling (knees buckle, they pitch forward and lie still) and
never spawn (they march in from the right). Designs are drawn facing right, as in the stills, and every frame is
flipped at the end, so the living face left as the game wants.

usage: python scenes/anim_living.py <unit key> <out dir>   (tools/anim_living_out.py exports the sheets)"""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image
import scenes.undead as UD
import scenes.anim_units as AU
from scenes.anim_units import Unit, Ctx, frame, add, sub, rot, dist, lerp, wrap, tip_angle, attack_poses, fall_pose, FALL
from scenes.anim_skel import stack, clip_below, dither, crescent, s
from scenes.anim_fire import fire_tones
from scenes.living import LPAL, LIGHT_L, STYLE, FL
from pixel.drawn import Sprite

for k, v in LPAL.items():                       # the frames carry the living's ramps too
    if k not in AU.APAL: AU.APAL[k] = v


class LCtx(Ctx):
    """the living's animation context: a torch's flame is redrawn every frame (scenes/anim_fire.py: tongues born at the
    base, rising, cooling and breaking off), standing straight up from wherever the torch's head is; a boss's frame is
    drawn at its k"""
    def sprite(self, w, h):
        k = getattr(self.u, 'k', 1.0)
        if k == 1.0 or self.A is None: return super().sprite(w, h)
        self.size = (w, h); sx, sy = self.u.shift
        self.S = KDSprite(w, h, self.u.ox - sx, self.u.oy - sy, k); self.S.warp = self.warp(None); return self.S

    def live(self, name, kw, P, A):
        """a cloak on the back (P drape: 0-1) turns only that part of the body's lean as they fall: it drapes over the
        back instead of standing up off it like a fin. A skirt (a tabard hanging in front of both thighs) rides the body,
        and below the belt it is pushed forward by the near thigh as it swings past (cfg skirt_hem: its length below the
        pelvis; skirt_push: how much of the thigh's way it follows). A boss's head (cfg head_px) moves in whole pixels of its
        own frame, so the helm's slits and the face keep the still's pixels. A held thing can be foreshortened (P wl_n /
        wl_f: its length seen, 0-1), as a blade swinging round toward us or away"""
        if name == 'skirt':
            Tb = super().live('body', kw, P, A); J0 = self.u.J0; py = J0['pelvis'][1]
            hem = self.u.cfg.get('skirt_hem', 9.0); yh = 0.8 * hem
            def thigh_x(J):                                  # the near thigh's x at the hem's height, from the pelvis
                h, k = J['hip_n'], J['kn_n']; v = (J['pelvis'][1] + yh - h[1]) / ((k[1] - h[1]) or 1.0)
                return h[0] + (k[0] - h[0]) * v - J['pelvis'][0]
            if self.u.cfg.get('skirt_robe'):              # a long robe round both legs (review 20261201-2357): its front is
                if P.get('dead'): return Tb               # pushed by the leg furthest forward, its back by the one furthest
                def tx(J, sd):                            # back; lying down it lies with the body
                    h, k = J['hip_' + sd], J['kn_' + sd]; v = (J['pelvis'][1] + yh - h[1]) / ((k[1] - h[1]) or 1.0)
                    return h[0] + (k[0] - h[0]) * v - J['pelvis'][0]
                kp = self.u.cfg.get('skirt_push', 0.8); px0 = J0['pelvis'][0]
                fwd = max(0.0, max(tx(A, 'n'), tx(A, 'f')) - max(tx(J0, 'n'), tx(J0, 'f'))) * kp
                bck = min(0.0, min(tx(A, 'n'), tx(A, 'f')) - min(tx(J0, 'n'), tx(J0, 'f'))) * kp
                def fr(x, y):
                    p = Tb(x, y); w = min(1.0, max(0.0, (y - py) / hem)); t = min(1.0, max(0.0, (x - px0 + 3.0) / 6.0))
                    return (p[0] + (bck * (1 - t) + fwd * t) * w, p[1])
                return fr
            push = max(0.0, thigh_x(A) - thigh_x(J0)) * self.u.cfg.get('skirt_push', 0.6)
            def f(x, y):
                p = Tb(x, y); return (p[0] + push * min(1.0, max(0.0, (y - py) / hem)), p[1])
            return f
        sd = name[-1]
        if name in ('hand_n', 'hand_f') and P.get('wl_' + sd) is not None and not P.get('drop_' + sd):
            T = super().live(name, kw, P, A); f_ = P['wl_' + sd]; h0 = self.u.J0['ha_' + sd]   # the held thing seen end-on:
            a = self.u.a0.get(sd, 0.0); ux, uy = math.cos(a), math.sin(a)                       # shortened along its length
            def fs(x, y):
                t = ((x - h0[0]) * ux + (y - h0[1]) * uy) * (1 - f_); return T(x - ux * t, y - uy * t)
            return fs
        k = getattr(self.u, 'k', 1.0)
        if name == 'head' and k != 1.0 and self.u.cfg.get('head_px') and not P.get('hrot'):
            d = sub(A['head'], self.u.J0['head']); d = (round(d[0] * k) / k, round(d[1] * k) / k)   # whole pixels of the boss's
            return lambda x, y: (x + d[0], y + d[1])                                                 # frame: the still's own head
        T = super().live(name, kw, P, A)
        d = P.get('drape')
        if d is None or name != 'chest' or self.layer != 'back': return T
        a = -(1 - d) * P.get('lean', 0.0); c = self.u.J0['chest']
        return lambda x, y: T(*rot((x, y), c, a))

    def live_fire(self, S, base, w, h, kw):
        if self.A is None: return False
        P = self.P; fk = P.get('fire', 1.0) * self.opts.get('flame', 1.0)
        if fk < 0.05: return True
        T = S.warp or self.base(); p0 = T(*base); k = S.k; p0 = (p0[0] * k, p0[1] * k); w, h = w * k, h * k
        lean = P.get('flame_lean', 0.0) + kw.get('lean', 0.0)
        G = fire_tones(S.w, S.h, p0, w * (0.55 + 0.45 * fk), h * fk, P.get('ft', 0.0) % 1.0, lean, kw.get('seed', 0), (1, 5),
                       kw.get('body', 0.4), kw.get('n', 5), kw.get('embers', 3))
        r = kw.get('ramp', 'glow_fire')
        for tn in range(1, 6):
            m = G == tn
            if m.any(): S._add(m, r, tn, dict(shade='flat', line=False, mk=False))
        return True


class KDSprite(AU.DSprite):
    """a frame drawn k times bigger (a boss drawn at its own resolution): as DSprite, with the still's noise laid over
    it in whole pixels, so a part at rest is the still's own pixels"""
    def __init__(self, nw, nh, ox, oy, k):
        Sprite.__init__(self, AU.FW, AU.FH, AU.APAL, light=AU.LIGHT, k=k)
        self.nw, self.nh = int(round(nw * k)), int(round(nh * k)); self.nox, self.noy = int(round(ox * k)), int(round(oy * k))


class LUnit(Unit):
    """a living unit: the design is run with LCtx; a pose can place an elbow itself (el_n_rel / el_f_rel, from the posed
    shoulder): an arm drawing a bowstring has its upper arm pointing away from us, shorter than drawn in the still.
    cfg k: a boss drawn k times bigger (its still's k): the design sits on the frame in whole pixels"""
    def __init__(self, key, fn, a0, follow=None, layer_carrier=None, **cfg):
        lc = dict(far_leg='leg_f', near_leg='leg_n', skirt='skirt'); lc.update(layer_carrier or {})     # leg armour is part of the leg: it rides the bones
        super().__init__(key, fn, a0, follow, lc, **cfg)
        self.k = k = cfg.get('k', 1.0)
        for sd, (ua, fa) in cfg.get('arm_len', {}).items():         # an arm foreshortened in the still (drawn pointing away
            self.rig.LEN['ua_' + sd], self.rig.LEN['fa_' + sd] = ua, fa      # from us) gets its real length to move with
        for sd, b in cfg.get('arm_bend', {}).items(): self.rig.BEND[sd + '_arm'] = b
        if k != 1.0:
            foot_y = self.J0['an_n'][1] + 1.5; mx = (self.J0['an_n'][0] + self.J0['an_f'][0]) / 2
            self.ox, self.oy = round((AU.FX - mx) * k) / k, round((AU.FY - foot_y) * k) / k

    def layer(self):
        S = Sprite(AU.FW, AU.FH, AU.APAL, light=AU.LIGHT, k=self.k); S.warp = Ctx(self).base(); return S

    def tip(self, P, A, which='tip'):
        name = self.cfg.get('weapon', 'hand_n')
        return LCtx(self, P, A).live(name, self.cfg.get('weapon_kw', {}), P, A)(*self.cfg[which])

    def solve(self, P):
        P, A = super().solve(P)
        for sd in 'nf':
            r = P.get('el_%s_rel' % sd)
            if r is not None: A = dict(A); A['el_' + sd] = add(A['sh_' + sd], r)
        return P, A

    def draw(self, P, A, opts=None, tick=None, death=None):
        o = dict(self.cfg.get('opts', {})); o.update(P.get('opts', {})); o.update(opts or {})
        ctx = LCtx(self, P, A, o, tick, death); UD.CTX = ctx; self.curP = P
        try: S = self.fn()
        finally: UD.CTX = None
        S.warp = ctx.base()
        return S, ctx


class living_light:
    """the living are drawn facing right under the mirrored light (scenes/living.py), then flipped"""
    def __enter__(self): self.L = AU.LIGHT; AU.LIGHT = LIGHT_L
    def __exit__(self, *a): AU.LIGHT = self.L


def flip(layer):
    img, em = layer
    return img.transpose(Image.FLIP_LEFT_RIGHT), em.transpose(Image.FLIP_LEFT_RIGHT)


def star(S, p, r=5, ramp='white', core='white'):
    """the hit flash: four rays and a hot core (steel on steel: white; fire: glow_fire; holy: glow_holy)"""
    for a in (0, math.pi / 2, math.pi, -math.pi / 2):
        S.stroke([p, add(p, (math.cos(a + 0.35) * r, math.sin(a + 0.35) * r))], [1.6, 0.4], ramp, 5, shade='flat', line=False)
    S.ellipse(p, 1.4, 1.4, core, 5, shade='flat', line=False)


def sparks(S, p, i, n, seed, ramp='white', spread=(-1.2, 1.0), dist0=4, rise=1.5):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        a = rng.uniform(*spread); d = rng.uniform(dist0, dist0 + 5) + i * 3
        S.pix([(p[0] + math.cos(a) * d, p[1] + math.sin(a) * d - i * rise)], ramp, int(rng.choice((2, 3, 4))))


def render(u, layers):
    return flip(stack(*layers))


# ------------------------------------------------------------ states
def idle(u, n=8):
    """on guard: breathing (a small knee bob), the head a frame behind, the hands and weapon a frame later, cloth
    swaying, a flame flickering, holy motes drifting"""
    out = []; c = u.cfg; R = c.get('rest', {}); a0n, a0f = R.get('wa_n', u.a0.get('n', 0.0)), R.get('wa_f', u.a0.get('f', 0.0))
    for i in range(n):
        t = i / n; tl = (i - 1) / n
        dy = 0.6 * (1 - math.cos(2 * math.pi * t)); dyl = 0.6 * (1 - math.cos(2 * math.pi * tl))
        P = dict(root=(0, dy), head=(0, dyl - dy + 0.3 * s(t - 0.2)), sway=0.5 * s(t - 0.15), wave=2 * math.pi * t, flap=0.6,
                 lift=0.08 + 0.05 * s(t), dangle=0.12 * s(t - 0.1), swing=0.12 * s(t - 0.2),
                 ha_n=add(add(u.J0['ha_n'], R.get('hand_n', (0, 0))), (0, 0 if c.get('idle_hold') else dyl)),
                 ha_f=add(add(u.J0['ha_f'], R.get('hand_f', (0, 0))), (0, 0 if c.get('idle_hold') else 0.7 * dyl)),
                 wa_n=a0n + c.get('idle_wob', 0.04) * s(t - 0.25), wa_f=a0f + c.get('idle_wob_f', 0.0) * s(t - 0.3),
                 opts=dict(R.get('opts', {})), ft=2 * t, flame_lean=c.get('idle_flame_lean', 0.0))
        P, A = u.solve(P)
        B = u.layer(); F = u.layer()
        S, ctx = u.draw(P, A, tick=i)
        AU.drift_motes(F, u, t)
        out.append(render(u, [B.render(**STYLE), S.render(**STYLE), F.render(**STYLE)]))
    return out


def staff_step(u, P, t, stride, ws):
    """a staff used as a walking stick: its foot is planted on the ground ahead and stays put (it moves back at the
    ground's speed) while she walks past it, then is lifted and swung forward to the next plant, once a cycle (with the
    near foot: phase 0). The hand keeps its grip; the staff is rigid, so the hand sits the staff's length above the
    planted foot and the staff tilts as she passes it.
    ws: side ('f'), tip (the staff's foot in the still), k (how far the hand follows the foot), lead (the hand ahead of
    the foot as it swings), hand_dx, lift, ahead, phase"""
    sd = ws.get('side', 'f'); h0 = u.J0['ha_' + sd]; tip0 = ws['tip']; L = dist(h0, tip0)
    T = AU.foot_path(u, t + ws.get('phase', 0.0), tip0[0] + ws.get('ahead', 0.0), stride, ws.get('lift', 2.0))
    T = (T[0], T[1] + tip0[1] - (u.G - 1))
    ph = (t + ws.get('phase', 0.0)) % 1; lead = ws.get('lead', 0.0) * math.sin(math.pi * (ph - 0.5) / 0.5) if ph >= 0.5 else 0.0
    hx = h0[0] + ws.get('hand_dx', 0.0) + ws.get('k', 0.35) * (T[0] - tip0[0]) + lead       # the hand leads the swing
    dx = T[0] - hx; hy = T[1] - math.sqrt(max(0.0, L * L - dx * dx))
    a_rest = math.atan2(tip0[1] - h0[1], tip0[0] - h0[0]); a_now = math.atan2(T[1] - hy, T[0] - hx)
    P['ha_' + sd] = (hx, hy); P['wa_' + sd] = u.a0.get(sd, 0.0) + (a_now - a_rest)


def walk(u, n=8):
    """the march on the dead: feet on a contact-pass cycle, the pelvis lowest at each contact, leaning in, the head
    and arms lagging, cloth streaming back. A unit with its own gait (cfg walk_table, a pose table like the attack's
    whose feet are set against the ground moving under it) plays that instead (the duellist's advance, review 1402)"""
    if 'walk_table' in u.cfg: return table(u, 'walk_table')
    out = []; c = u.cfg; a0n, a0f = u.a0.get('n', 0.0), u.a0.get('f', 0.0)
    px = u.J0['pelvis'][0] + c.get('walk_dx', 0); sep = c.get('walk_sep', 0.5); cn = px - sep; cf = px + sep    # both feet track under the hips: equal contacts
    stride = c.get('stride', 10.0); sw_n, sw_f = c.get('arm_swing', (0.6, 1.2))
    for i in range(n):
        t = i / n; tl = (i - 1) / n
        bob = c.get('bob', 1.2); lift_n, lift_f = c.get('foot_lift', (3.0, 3.0))
        rise = c.get('walk_rise', 0.0)                                       # the pelvis carried higher than in a wide stance:
        dy = bob * (0.5 + 0.5 * math.cos(4 * math.pi * t)) - rise           # the leg it stands on is straight, not crouched
        dyl = bob * (0.5 + 0.5 * math.cos(4 * math.pi * tl)) - rise
        P = dict(root=(0.4 * s(2 * t), dy), lean=c.get('walk_lean', 0.06) + c.get('walk_lean_wob', 0.0) * s(2 * t - 0.1),
                 head=(0, (dyl - dy) * 0.8), sway=-0.8 + 0.5 * s(2 * t),
                 wave=2 * math.pi * t * 2, flap=0.8, lift=0.22 + 0.06 * s(2 * t), dangle=-0.25 + 0.15 * s(2 * t), swing=-0.2 + 0.2 * s(2 * t),
                 an_n=AU.foot_path(u, t, cn, stride, lift_n), an_f=AU.foot_path(u, t + 0.5, cf, stride, lift_f),
                 ha_n=add(u.J0['ha_n'], (sw_n * s(t), dyl)), ha_f=add(u.J0['ha_f'], (sw_f * s(t + 0.5), 0.8 * dyl)),
                 wa_n=a0n + c.get('walk_wob', 0.06) * s(t - 0.2), wa_f=a0f + c.get('walk_wob_f', 0.0) * s(t - 0.3))
        P['ha_n'] = add(P['ha_n'], c.get('walk_hand_n', (0, 0))); P['ha_f'] = add(P['ha_f'], c.get('walk_hand_f', (0, 0)))
        if 'walk_wa_n' in c: P['wa_n'] += c['walk_wa_n'] - a0n
        if 'walk_wa_f' in c: P['wa_f'] += c['walk_wa_f'] - a0f
        P.update(c.get('walk_extra', {})); P['ft'] = 2 * t; P['flame_lean'] = c.get('walk_flame_lean', -0.3)
        if 'walk_staff' in c: staff_step(u, P, t, stride, c['walk_staff'])
        P, A = u.solve(P)
        B = u.layer(); F = u.layer()
        S, ctx = u.draw(P, A, tick=i)
        AU.drift_motes(F, u, t, k=0.6)
        out.append(render(u, [B.render(**STYLE), S.render(**STYLE), F.render(**STYLE)]))
    return out


PASS = ('free', 'follow_pt', 'el_n_rel', 'el_f_rel', 'fire', 'flame_lean', 'wl_n', 'wl_f')


def poses(u, key='attack'):
    """a table (attack, heal) as full poses (P, A) per frame: as anim_units.attack_poses, with the living's extra keys"""
    out = []
    for i, f in enumerate(u.cfg[key]):
        P = dict(root=f.get('root', (0, 0)), lean=f.get('lean', 0.0), head=f.get('head', (0, 0)),
                 an_f=add(u.J0['an_f'], f.get('foot', (0, 0))), an_n=add(u.J0['an_n'], f.get('foot_n', (0, 0))),
                 sway=-1.2 * f.get('lean', 0.0) * 3 + f.get('sway', 0.0), wave=f.get('wave', i * 0.9), flap=0.7,
                 lift=f.get('lift', 0.15), dangle=f.get('dangle', 0.0), swing=f.get('swing', 0.0),
                 wa_n=f.get('wa', u.a0.get('n', 0.0)), wa_f=f.get('wa_f', u.a0.get('f', 0.0)), opts=dict(f.get('opts', {})))
        for k in PASS:
            if f.get(k) is not None: P[k] = f[k]
        J0 = u.rig.build(P)
        if f.get('hn') is not None: P['ha_n'] = add(J0['sh_n'], f['hn'])
        elif f.get('hn_root', False): P['ha_n'] = add(u.J0['ha_n'], f.get('root', (0, 0)))
        if f.get('hf') is not None: P['ha_f'] = add(J0['sh_f'], f['hf'])
        elif f.get('hf_root', True): P['ha_f'] = add(add(u.J0['ha_f'], f.get('root', (0, 0))), f.get('hf_off', (0, 0)))
        P, A = u.solve(P)
        out.append((P, A))
    return out


def emit_at(carrier, point):
    """where a projectile starts: its point (design coordinates, on the carrier) on the frame before the loose"""
    def f(u):
        Pp, Ap = poses(u)[u.cfg['hit'] - 1]; return Ctx(u).live(carrier, {}, Pp, Ap)(*point)
    return f


def reach(u, key='attack'):
    """the frames where a hand is set beyond its arm's reach (the forearm would be drawn stretched)"""
    bad = []
    for i, (P, A) in enumerate(poses(u, key)):
        for sd in 'nf':
            if P.get('el_%s_rel' % sd): continue
            L = u.rig.LEN['ua_' + sd] + u.rig.LEN['fa_' + sd]; d = dist(A['sh_' + sd], A['ha_' + sd])
            if d > L - 0.04: bad.append((key, i, sd, round(d, 1), round(L, 1)))
    return bad


def sweep(S, u, prev, cur, ramp, width=0.55, n=16, lead=1.0):
    """a smear that is the area the blade really swept between two poses: hand, angle and seen length (foreshortening)
    move together, the angle by its table difference (so a swing can go the long way round, over the top); a band
    over the outer part of the blade, thin at the trailing end and full at the leading end, a bright core along its
    edge. Its outline follows the swing in depth: a blade turning toward us traces an ellipse, not a circle"""
    (Pp, Ap), (Pc, Ac) = prev, cur; sd = u.cfg.get('weapon', 'hand_n')[-1]
    h0 = u.J0['ha_' + sd]; v = sub(u.cfg['tip'], h0); L = math.hypot(*v); b = math.atan2(v[1], v[0]); a0 = u.a0.get(sd, 0.0)
    wp, wc = Pp['wa_' + sd], Pc['wa_' + sd]; lp, lc = Pp.get('wl_' + sd, 1.0), Pc.get('wl_' + sd, 1.0)
    hp, hc = Ap['ha_' + sd], Ac['ha_' + sd]; outer, inner, mid = [], [], []
    for k_ in range(n + 1):
        t = k_ / n; ang = b + (wp + (wc - wp) * t) - a0; r = L * (lp + (lc - lp) * t); h = lerp(hp, hc, t)
        w = r * width * (0.15 + 0.85 * t ** 1.3) * lead; d = (math.cos(ang), math.sin(ang))
        outer.append((h[0] + d[0] * r, h[1] + d[1] * r)); inner.append((h[0] + d[0] * (r - w), h[1] + d[1] * (r - w)))
        mid.append((h[0] + d[0] * (r - w * 0.3), h[1] + d[1] * (r - w * 0.3)))
    S.poly(outer + inner[::-1], ramp, 3, shade='grad', gdir=(math.cos(ang), math.sin(ang)), grange=(2, 4), jag=0.1, line=False)
    S.stroke(mid[n // 3:], [0.6 + 1.2 * (k_ / n) for k_ in range(n // 3, n + 1)], ramp, 5, **FL)


def attack(u):
    """anticipation, the swing as a smear, follow-through, back on guard. A flash and lingering sparks at the striking
    point only for fire and holy light: no white particles on a steel hit and no speed lines on a thrust. Ranged attackers aim, loose (the projectile is its own sprite)
    and reload."""
    c = u.cfg; PS = poses(u); out = []; HIT = c['hit']; fr = c.get('flash_ramp', 'white'); sm = c.get('smear_ramp', 'white')
    for i, ((P, A), f) in enumerate(zip(PS, c['attack'])):
        B, F, M = u.layer(), u.layer(), u.layer(); T_ = None
        if 'tip' in c:
            tip = u.tip(P, A); sh = A[c.get('pivot', 'sh_n')]
            if f.get('smear'):
                Pp, Ap = PS[i - 1]; tp = u.tip(Pp, Ap); a1, a2 = tip_angle(sh, tp), tip_angle(sh, tip)
                if f['smear'] == 'arc':
                    R = dist(sh, tip) + 0.5; L_ = c.get('smear_w', 8); a1 = a2 - wrap(a2 - a1) * f.get('smear_k', 1.0)
                    crescent(F if f.get('smear_front', False) else M, sh, R - L_, R, a1, a2, lead=f.get('lead', 1.0), ramp=sm, core=sm)
                elif f['smear'] == 'sweep':
                    sweep(F if f.get('smear_front', False) else M, u, PS[i - 1], (P, A), sm, width=f.get('sweep_w', 0.55), lead=f.get('lead', 1.0))
            if f.get('fade'):
                Pp, Ap = PS[i - 1]; tp = u.tip(Pp, Ap); a1, a2 = tip_angle(sh, tp), tip_angle(sh, tip)
                T_ = u.layer(); R = dist(sh, tip) + 0.5; L_ = c.get('smear_w', 8)
                if f['fade'] == 'sweep': sweep(T_, u, PS[i - 1], (P, A), sm, width=0.4, lead=0.7)
                else: crescent(T_, sh, R - L_, R, a2 - wrap(a2 - a1) * 1.3, a2, lead=0.7, ramp=sm, core=sm)
            if i == HIT and c.get('flash', fr != 'white'): star(F, add(tip, c.get('flash_off', (0, 0))), r=c.get('flash_r', 5), ramp=fr)
            if HIT < i <= HIT + 3 and c.get('flash', fr != 'white'):
                Ph, Ah = PS[HIT]; hp = add(u.tip(Ph, Ah), c.get('flash_off', (0, 0)))
                sparks(F, hp, i - HIT - 1, (6, 4, 2)[i - HIT - 1], 40 + i, ramp=fr, spread=c.get('spark_spread', (-1.2, 1.0)))
        if 'fx' in f: f['fx'](u, P, A, B, F, i)
        P = dict(P, ft=i * c.get('ft_rate', 1.0 / len(PS)))          # ft_rate 0.25: a flame as alive as in the idle
        S, ctx = u.draw(P, A, tick=i)
        AU.drift_motes(F, u, i / 8)
        layers = [B.render(**STYLE), M.render(**STYLE), S.render(**STYLE)]
        if T_ is not None: layers.append(dither(T_.render(**STYLE), 0.5))
        layers.append(F.render(**STYLE))
        out.append(render(u, layers))
    return out


def keep_legs(u, P, A):
    """a leg never stretches past its length (review 20261202: lying on his face the body grew long, a leg drawn as a
    stretched slab): a foot set out of reach is drawn in along the leg's line to just within it"""
    P = dict(P); moved = False
    for sd in 'nf':
        L = (u.rig.LEN['th_' + sd] + u.rig.LEN['sn_' + sd]) * 0.97; h, a = A['hip_' + sd], A['an_' + sd]; d = dist(h, a)
        if d > L: P['an_' + sd] = add(h, ((a[0] - h[0]) * L / d, (a[1] - h[1]) * L / d)); moved = True
    return u.solve(P) if moved else (P, A)


def death(u):
    """struck: the head snaps back; the knees buckle, they drop and pitch forward onto their face, bounce once and lie
    still (hold the last frame)."""
    out = []; c = u.cfg; G = u.G - 0.5; Gf = (u.G + u.oy) * u.k
    for i, f in enumerate(c.get('fall', FALL)):
        P, A = fall_pose(u, f, i); B = u.layer(); F = u.layer(); P['ft'] = i / 8
        if c.get('leg_reach', True): P, A = keep_legs(u, P, A)
        if 'drape' in c: P['drape'] = c['drape']
        P['dead'] = True
        S, ctx = u.draw(P, A, opts=dict(c.get('death_opts', {}), **(dict(fire=False) if i >= 3 else {})), tick=20 + i)
        if 'death_fx' in c: c['death_fx'](u, P, A, B, F, i)
        body = clip_below(S.render(**STYLE), Gf)
        out.append(render(u, [B.render(**STYLE), body, F.render(**STYLE)]))
    return out


def table(u, key):
    """a looping row played from a pose table (no smear): frame i's flame and cloth phase run once round the loop"""
    out = []; PS = poses(u, key); n = len(PS)
    for i, ((P, A), f) in enumerate(zip(PS, u.cfg[key])):
        B, F = u.layer(), u.layer()
        if 'fx' in f: f['fx'](u, P, A, B, F, i)
        S, ctx = u.draw(dict(P, ft=2 * i / n), A, tick=i)
        AU.drift_motes(F, u, i / n, k=0.6)
        out.append(render(u, [B.render(**STYLE), S.render(**STYLE), F.render(**STYLE)]))
    return out


def heal(u):
    """the sister's prayer over an ally (the casters' extra row): her own table and effects (cfg heal, heal_fx)"""
    out = []; PS = poses(u, 'heal')
    for i, ((P, A), f) in enumerate(zip(PS, u.cfg['heal'])):
        B, F = u.layer(), u.layer()
        if 'fx' in f: f['fx'](u, P, A, B, F, i)
        S, ctx = u.draw(dict(P, ft=i / len(PS)), A, tick=40 + i)
        out.append(render(u, [B.render(**STYLE), S.render(**STYLE), F.render(**STYLE)]))
    return out


def throw(u):
    """a unit's opening throw (cfg throw: a table like attack, throw_hit, throw_cfg: settings for this row only, such as
    the weapon hand and its tip), played once before it closes in (the monster hunter, review 1402)"""
    import copy
    v = copy.copy(u); v.cfg = dict(u.cfg, attack=u.cfg['throw'], hit=u.cfg['throw_hit'], **u.cfg.get('throw_cfg', {})); return attack(v)


STATES = dict(idle=idle, walk=walk, attack=attack, death=death, heal=heal, throw=throw)


def run(u, states=None):
    states = states or (('idle', 'walk', 'attack', 'death') + (('heal',) if 'heal' in u.cfg else ()) + (('throw',) if 'throw' in u.cfg else ()))
    with living_light():
        return {st: STATES[st](u) for st in states}


if __name__ == '__main__':
    from scenes.anim_living_cfg import UNITS
    key, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    with living_light(): u = UNITS[key]()
    R = run(u)
    for st, frs in R.items():
        for i, (img, em) in enumerate(frs): img.save(f'{out}/{key}_{st}_{i}.png')
