"""Animation for the four-legged flesh: the ghouls and the bile ghouls.

Same approach as scenes/anim_units.py (one drawing for the still and the animation): the design functions are run
with an animation context set. A four-legged design hands its chains to the context through qc() (the legs: hip,
knee, ankle, toe or shoulder, elbow, hand; the neck; the head's centre) and draws everything else on a part through
carry(): 'body' (bends between the hips and the shoulders, so the spine can flex and arch), 'rear', 'front', 'head',
a leg's end ('hf', 'hn', 'ff', 'fn': claws and toes), and a few special carriers (hanging hair, a whipping chain, a
swinging bile sac).

The rig: the body is two rigid ends (hips and shoulders) blended along the spine; each leg is solved with two-bone
IK from where it joins the body to its foot (the hind foot keeps its shape, turned by a foot angle), with the
design's own bone lengths and the side each knee and elbow bends to; the head turns about the end of the neck.

usage: python scenes/anim_quad.py <unit key>   (tools/anim_units_out.py exports the sheets)"""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import scenes.undead as UD
from scenes.undead import STYLE, FL, Sprite
from scenes.anim_skel import add, sub, rot, dist, lerp, ik, _bend, stack, clip_below, dither, s
from scenes import anim_units as AU
from scenes.anim_units import Ctx, frame, ease, dust, star, sparks, streaks, mound, clods, eye_glow, FX, FY

LEGS = ('hf', 'hn', 'ff', 'fn')
HIND, FORE = ('hf', 'hn'), ('ff', 'fn')


def ang(a, b): return math.atan2(b[1] - a[1], b[0] - a[0])


class KDSprite(AU.DSprite):
    """a frame drawn k times bigger (cfg k: a boss's beast drawn at its still's k), the still's noise in whole pixels"""
    def __init__(self, nw, nh, ox, oy, k):
        Sprite.__init__(self, AU.FW, AU.FH, AU.APAL, light=AU.LIGHT, k=k)
        self.nw, self.nh = int(round(nw * k)), int(round(nh * k)); self.nox, self.noy = int(round(ox * k)), int(round(oy * k))


class QCtx(Ctx):
    def sprite(self, w, h):
        k = getattr(self.u, 'k', 1.0)
        if k == 1.0 or self.A is None: return super().sprite(w, h)
        self.size = (w, h); sx, sy = self.u.shift
        self.S = KDSprite(w, h, self.u.ox - sx, self.u.oy - sy, k); self.S.warp = self.warp(None); return self.S

    def chain(self, S, name, pts):
        if self.A is None:                                  # the still: remember the chain as drawn
            if self.J0 is None: self.J0 = {}
            if isinstance(pts[0], (int, float)): self.J0[name] = (float(pts[0]), float(pts[1]))
            else: self.J0[name] = [(float(x), float(y)) for x, y in pts]
            return pts
        S.warp = self.base()
        return self.A.get(name, pts)

    def warp(self, name, **kw):
        b = self.base()
        if self.A is None or name is None: return b
        T = self.u.carrier(name, self.P, self.A, kw)
        return lambda x, y: b(*T(x, y))


class QuadUnit:
    def __init__(self, key, fn, **cfg):
        self.key, self.fn, self.cfg = key, fn, cfg; self.a0 = {}; self.layer_carrier = {}
        ctx = QCtx(self); UD.CTX = ctx
        try: fn()
        finally: UD.CTX = None
        J0 = ctx.J0; self.J0 = J0; self.motes = ctx.motes; self.shift = ctx.shift; self.size = ctx.size
        self.H0 = lerp(J0['hf'][0], J0['hn'][0], 0.5); self.S0 = lerp(J0['ff'][0], J0['fn'][0], 0.5)
        self.feet0 = {k: J0[k][-1] for k in LEGS}
        self.G = max(self.feet0[k][1] for k in HIND) + 0.5           # the hind soles rest here (design coordinates)
        mx = (self.H0[0] + self.S0[0]) / 2 + cfg.get('mid_dx', 0.0)
        self.ox, self.oy = int(round(FX - mx)), int(round(FY - (self.G + 0.5)))
        self.k = k = cfg.get('k', 1.0)                               # drawn k times bigger: the feet still land on FX, FY
        if k != 1.0: self.ox, self.oy = round(FX - mx * k) / k, round(FY - (self.G + 0.5) * k) / k
        self.mid = mx

    def mid_x(self): return self.mid

    # ---------------------------------------------------------------- the rig
    def build(self, P):
        J0 = self.J0; root = P.get('root', (0, 0)); H0, S0 = self.H0, self.S0
        H = add(add(H0, root), P.get('rear', (0, 0))); Sx = add(add(S0, root), P.get('front', (0, 0)))
        da = ang(H, Sx) - ang(H0, S0)
        Tr = lambda p: add(rot(p, H0, da), sub(H, H0))
        Tf = lambda p: add(rot(p, S0, da), sub(Sx, S0))
        ax = sub(S0, H0); L2 = ax[0] ** 2 + ax[1] ** 2; arch = P.get('arch', 0.0); belly = P.get('belly', 0.0)
        cy = (H0[1] + S0[1]) / 2

        def Tb(p):
            w = ((p[0] - H0[0]) * ax[0] + (p[1] - H0[1]) * ax[1]) / L2; w = max(0.0, min(1.0, w)); ws = w * w * (3 - 2 * w)
            q = lerp(Tr(p), Tf(p), ws); b = math.sin(math.pi * w)
            dy = -arch * b + (belly * b if p[1] > cy + 2 else 0.0)
            return (q[0], q[1] + dy)
        A = {}
        n0, n1, n2 = J0['neck']; h0 = J0['head']; ha = da + P.get('hrot', 0.0)
        piv_p = add(Tf(n2), P.get('head', (0, 0)))
        Th = lambda p: add(rot(p, n2, ha), sub(piv_p, n2))
        A['neck'] = [Tb(n0), lerp(Tb(n1), Th(n1), 0.5), Th(n2)]; A['head'] = Th(h0)
        A['body'] = [Tb(p) for p in J0['body']]
        feet = P.get('feet', {}); ride = P.get('ride', ()); fa = P.get('fa', {})
        for k in LEGS:
            ch = J0[k]; r = Tb(ch[0]); off = feet.get(k, (0, 0))
            tgt = add(Tf(ch[-1]) if k in ride else ch[-1], off)
            if k in P.get('abs', {}): tgt = P['abs'][k]
            if len(ch) == 4:
                hip, kn, an, toe = ch; fv = rot(sub(an, toe), (0, 0), fa.get(k, 0.0)); anp = add(tgt, fv)
                L1, L2_ = dist(hip, kn), dist(kn, an); b = _bend(hip, kn, an)
                anp2 = self.reach(r, anp, L1, L2_); tgt = add(tgt, sub(anp2, anp)); anp = anp2
                A[k] = [r, ik(r, anp, L1, L2_, b), anp, tgt]
            else:
                sh, el, hd = ch; L1, L2_ = dist(sh, el), dist(el, hd); b = _bend(sh, el, hd)
                tgt = self.reach(r, tgt, L1, L2_)
                A[k] = [r, ik(r, tgt, L1, L2_, b), tgt]
        A['_T'] = dict(rear=Tr, front=Tf, body=Tb, head=Th, da=da, ha=ha)
        return A

    @staticmethod
    def reach(r, p, L1, L2):
        """a foot target the leg can reach (pulled in, or pushed out of a fold tighter than the bones allow)"""
        d = dist(r, p); hi = L1 + L2 - 0.05; lo = abs(L1 - L2) + 0.4
        if lo <= d <= hi or d == 0: return p
        k = (hi if d > hi else lo) / d
        return (r[0] + (p[0] - r[0]) * k, r[1] + (p[1] - r[1]) * k)

    def carrier(self, name, P, A, kw):
        T = A['_T']; J0 = self.J0
        if name in ('body', 'rear', 'front', 'head'): f = T[name]; return lambda x, y: f((x, y))
        if name in LEGS or name in ('spur',):               # a leg's end (claws, toes); 'spur': the near fore arm's elbow
            k, i = (name, len(J0[name]) - 2) if name in LEGS else ('fn', 0)
            p0, p1, q0, q1 = J0[k][i], J0[k][i + 1], A[k][i], A[k][i + 1]
            a = ang(q0, q1) - ang(p0, p1)
            return lambda x, y: add(rot((x, y), p1, a), sub(q1, p1))
        if name == 'hair':                                  # hangs from the head, staying more or less straight down
            Th = T['head']; y0 = kw.get('y0', 19.0); ha = T['ha']; dg = P.get('dangle', 0.0)
            def f(x, y):
                a = Th((x, y0)); return add(a, rot((0, y - y0), (0, 0), -ha * 0.8 + dg))
            return f
        if name == 'leash':                                 # a broken chain from the collar: trails, droops or whips
            Tf = T['front']; ax_, ay_ = kw['anchor']; L = kw.get('L', 15.0); lag = P.get('leash', 0.0); ph = P.get('wave', 0.0)
            amp = P.get('whip', 0.6); da = T['da']
            def f(x, y):
                d = math.hypot(x - ax_, y - ay_); u = min(1.0, d / L)
                q = rot((x, y), (ax_, ay_), (lag - da) * u)
                return Tf((q[0], q[1] + amp * u * math.sin(ph - d * 0.5)))
            return f
        if name == 'sac':                                   # a bile sac (or a jar): rides the body, swings, wobbles and swells
            Tb = T[kw.get('on', 'body')]; ax_, ay_ = kw['anchor']; k = kw.get('k', 1.0); jx, jy = P.get('sac', (0.0, 0.0))
            e = P.get('sac_s', 0.0) * k; sk = P.get('sac_k', 1.0) if kw.get('swell', k >= 1) else 1.0; a = Tb((ax_, ay_)); h = max(1.0, kw.get('h', 8.0))
            def f(x, y):
                dx, dy = (x - ax_) * sk, (y - ay_) * sk; v = abs(dy) / h
                return (a[0] + dx * (1 + e) + jx * k * v, a[1] + dy * (1 - e) + jy * k * v)
            return f
        if name == 'pour':                                  # liquid from the mouth: hangs from it down to the ground
            Th = T['head']; ax_, ay_ = kw['anchor']; g = kw['ground']; a = Th((ax_, ay_)); sw = P.get('pour_sway', 0.0)
            k = max(0.1, (g - a[1]) / max(1.0, g - ay_))
            return lambda x, y: (x + a[0] - ax_ + sw * max(0.0, y - ay_) / max(1.0, g - ay_), a[1] + (y - ay_) * k)
        raise KeyError(name)

    # ---------------------------------------------------------------- drawing
    def draw(self, P, A, opts=None, tick=None):
        o = dict(self.cfg.get('opts', {})); o.update(P.get('opts', {})); o.update(opts or {})
        ctx = QCtx(self, P, A, o, tick); UD.CTX = ctx; self.curP = P
        try: S = self.fn()
        finally: UD.CTX = None
        S.warp = ctx.base()
        return S, ctx

    def layer(self):
        S = frame() if self.k == 1.0 else Sprite(AU.FW, AU.FH, AU.APAL, light=AU.LIGHT, k=self.k); S.warp = Ctx(self).base(); return S

    def gy(self):
        """the ground line in frame pixels"""
        return (self.G + self.oy) * self.k

    def eye(self, A):
        p = A['_T']['head'](add(self.J0['head'], self.cfg.get('eye_off', (1.5, -1.4))))
        return (round(p[0]), round(p[1]))

    def tip(self, P, A, which='tip'):
        name, pt = self.cfg[which]
        return self.carrier(name, P, A, {})(*pt)

    def solve(self, P):
        """a unit can stand in a pose of its own (cfg base: added to every pose but the run's), e.g. down on all fours
        when the design is drawn reared up"""
        b = self.cfg.get('base')
        if b and not P.get('nobase'):
            P = dict(P)
            for k in ('root', 'rear', 'front', 'head'):
                if k in b: P[k] = add(P.get(k, (0, 0)), b[k])
            for k in ('hrot', 'arch', 'jaw', 'leash'):
                if k in b: P[k] = P.get(k, 0.0) + b[k]
            ab = dict(P.get('abs', {})); ride = P.get('ride', ())
            for k, v in b.get('abs', {}).items():
                if k not in ride and k not in ab: ab[k] = add(v, P.get('feet', {}).get(k, (0, 0)))
            P['abs'] = ab
        return P, self.build(P)

    def attack_poses(self): return attack_poses(self)
    def render(self): return render(self)


# ------------------------------------------------------------ helpers
def motes(F, u, A, t, idle=False):
    """the design's glowing motes drift up from where they are now; other scatter (dirt, scraps) lies still, idle only"""
    T = A['_T']
    for region, n, seed, ramp, tones in u.motes:
        if not ramp.startswith('glow'):
            if idle: Sprite.scatter(F, region, n, ramp, tones, seed=seed)
            continue
        x0, y0, x1, y1 = region; c = ((x0 + x1) / 2, (y0 + y1) / 2)
        tf = T['head'] if c[0] > u.S0[0] + 4 else T['body']; d = sub(tf(c), c)
        H = y1 - y0 + 4; rng = np.random.default_rng(seed)
        for j in range(n):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1); tn = tones[rng.integers(len(tones))]; ph = rng.random()
            yy = y0 - 2 + ((y - y0 + 2 - H * t) % H); xx = x + 0.8 * math.sin(2 * math.pi * (t + ph))
            tt = max(1, min(5, tn + (1 if math.sin(2 * math.pi * (t * 2 + ph)) > 0.6 else 0)))
            F.pix([(xx + d[0], yy + d[1])], ramp, tt)


def eyes(S, u, A, flare=0):
    if u.cfg.get('eye', 'glow_soul') is None: return                  # the living's beasts: the design draws its own eye
    if u.cfg.get('eye', 'glow_soul') == 'glow_soul': eye_glow(S, u, A, flare)
    else:
        x, y = u.eye(A); r = u.cfg['eye']; S.pix([(x, y)], r, 5)
        if flare: S.pix([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], r, 4 if flare == 1 else 5)


def compose(u, P, A, i, B=None, F=None, M=None, flare=0, opts=None, eye=True, clip=False, idle_motes=False, t=None):
    B = B or u.layer(); F = F or u.layer()
    S, ctx = u.draw(P, A, opts=opts, tick=i)
    if eye: eyes(S, u, A, flare)
    motes(F, u, A, (i / 8) if t is None else t, idle_motes)
    body = S.render(**STYLE)
    if clip: body = clip_below(body, u.gy())
    layers = [B.render(**STYLE)] + ([M.render(**STYLE)] if M is not None else []) + [body, F.render(**STYLE)]
    return stack(*layers)


# ------------------------------------------------------------ idle: crouched, breathing, sniffing, the jaw working
def idle(u, n=8):
    c = u.cfg; out = []; ride = c.get('raised', ())
    for i in range(n):
        t = i / n; br = 0.5 * (1 - math.cos(2 * math.pi * t)); brl = 0.5 * (1 - math.cos(2 * math.pi * (t - 0.12)))
        sniff = 0.35 * s(2 * t + 0.1) if c.get('sniff', True) else 0.0
        P = dict(root=(0.25 * s(t - 0.3), 0.0), rear=(0, 0.35 * br), front=(0, 0.75 * brl - 0.3), arch=0.35 * br,
                 head=(0.3 * s(t - 0.2), 0.5 * s(t - 0.25) + sniff), hrot=0.05 * s(t - 0.3) - 0.04 * s(2 * t),
                 jaw=c.get('idle_jaw', 0.7) * max(0.0, s(t - 0.1)), leash=c.get('idle_leash', -0.25) + 0.08 * s(t - 0.2),
                 wave=2 * math.pi * t, whip=0.4, dangle=0.1 * s(t - 0.25), sac=(0.4 * s(t - 0.3), 0.5 * s(t - 0.35)),
                 sac_s=0.04 * s(t - 0.3), ride=ride,
                 feet={k: (0.4 * s(t - 0.2 - 0.1 * j), 0.6 * s(t - 0.35 - 0.1 * j)) for j, k in enumerate(ride)})
        if c.get('idle'): P.update(c['idle'](t))
        P, A = u.solve(P)
        out.append(compose(u, P, A, i, flare=1 if i == 4 else 0, idle_motes=True, t=t))
    return out


# ------------------------------------------------------------ walk: a loping gallop
GAIT = dict(hn=0.0, hf=0.09, fn=0.44, ff=0.53)          # when each foot strikes the ground in the cycle


def gait_pose(u, t):
    """the pose at cycle phase t: feet on their gallop paths, the spine flexing and the body pitching with them"""
    c = u.cfg; D = 2 * c.get('stride', 14.7); beta = c.get('duty', 0.4); feet = {}; fa = {}; land = []
    plant = c.get('plant', {}); lift = c.get('lift', dict(hf=4.0, hn=4.0, ff=5.0, fn=5.0))
    for k in LEGS:
        ph = (t - c.get('gait', GAIT)[k]) % 1; off = plant.get(k, (0, 0)); beta = c.get('duty_k', {}).get(k, c.get('duty', 0.4))
        if ph < beta: x = D * beta / 2 - D * ph; y = 0.0
        else:
            v = (ph - beta) / (1 - beta); e = ease(v)
            x = -D * beta / 2 + D * beta * e + (c.get('reach', 2.0) * math.sin(math.pi * v) if k in FORE else 0.0)
            y = -lift[k] * math.sin(math.pi * v) ** 0.8
            fa[k] = c.get('toe_curl', 0.5) * math.sin(math.pi * v) if k in HIND else 0.0
        feet[k] = (x + off[0], y + off[1])
    fl = c.get('flex', 1.0); bob = c.get('bob', 1.0); rf = c.get('run_front', (0, 0)); rr = c.get('run_rear', (0, 0))
    P = dict(root=(0, c.get('run_dy', 0.8)), feet=feet, fa=fa,
             rear=(rr[0] - 0.8 * fl * math.cos(2 * math.pi * (t - 0.42)), rr[1] + bob * math.cos(2 * math.pi * (t - 0.2))),
             front=(rf[0] + 0.8 * fl * math.cos(2 * math.pi * (t - 0.42)), rf[1] + bob * 1.2 * math.cos(2 * math.pi * (t - 0.66))),
             arch=1.2 * fl * max(0.0, -math.cos(2 * math.pi * (t - 0.42))),
             head=(c.get('run_head', (0.6, 0.4))[0], c.get('run_head', (0.6, 0.4))[1] - 0.6 * bob * math.cos(2 * math.pi * (t - 0.75))),
             hrot=c.get('run_hrot', 0.0) + 0.06 * s(t - 0.6), jaw=c.get('run_jaw', 0.8) + 0.4 * s(t - 0.3),
             leash=0.15 + 0.1 * s(t), wave=2 * math.pi * t * 2, whip=0.9, dangle=-0.25 + 0.15 * s(t - 0.3),
             sac=(-1.0 + 0.8 * s(t - 0.35), 1.2 * math.cos(2 * math.pi * (t - 0.45))), sac_s=0.06 * math.cos(2 * math.pi * (t - 0.45)))
    if c.get('run'): P.update(c['run'](t))
    if c.get('walk_opts'): P['opts'] = dict(c['walk_opts'])
    P['nobase'] = True
    return P


def walk(u, n=8):
    c = u.cfg; out = []; beta = c.get('duty', 0.4)
    for i in range(n):
        t = i / n; P = gait_pose(u, t); P, A = u.solve(P); F = u.layer()
        for k in LEGS:                                       # a puff of grave dust where a foot strikes
            ph = (t - c.get('gait', GAIT)[k]) % 1
            if ph < 1 / n and c.get('dust', True): dust(F, A[k][-1][0], u.feet0[k][1] + 0.5 + (0 if k in HIND else 1), k=0.8, tone=1)
        if 'walk_fx' in c: c['walk_fx'](u, P, A, None, F, i)
        out.append(compose(u, P, A, i, F=F, t=t))
    return out


# ------------------------------------------------------------ attack: from the unit's table
def attack_poses(u):
    out = []
    for f in u.cfg['attack']:
        P = {k: v for k, v in f.items() if k not in ('smear', 'fade', 'fx', 'flare', 'smear_front')}
        P.setdefault('ride', u.cfg.get('raised', ()))
        P.setdefault('wave', 0.0); P.setdefault('leash', 0.1)
        out.append(u.solve(P))
    return out


def attack(u):
    c = u.cfg; poses = attack_poses(u); out = []; HIT = c['hit']
    for i, ((P, A), f) in enumerate(zip(poses, c['attack'])):
        B, F, M = u.layer(), u.layer(), u.layer(); T_ = None
        tip = u.tip(P, A)
        if f.get('smear'):
            Pp, Ap = poses[i - 1]; tp = u.tip(Pp, Ap)
            streaks(F if f.get('smear_front') else M, tp, tip, n=3, w=4, seed=i, ramp=c.get('smear_ramp', 'glow_soul'))
        if f.get('fade'):
            Pp, Ap = poses[i - 1]; tp = u.tip(Pp, Ap); T_ = u.layer()
            streaks(T_, tp, tip, n=3, w=3, seed=i, ramp=c.get('smear_ramp', 'glow_soul'))
        if c.get('splash'): splash(u, F, poses, i, HIT)
        elif i == HIT: star(F, add(tip, c.get('flash_off', (0, 0))), r=c.get('flash_r', 5))
        if HIT < i <= HIT + 3 and not c.get('splash'):
            Ph, Ah = poses[HIT]; hp = add(u.tip(Ph, Ah), c.get('flash_off', (0, 0)))
            sparks(F, hp, i - HIT - 1, (7, 5, 3)[i - HIT - 1], 40 + i, spread=c.get('spark_spread', (-1.2, 1.0)))
        if 'fx' in f: f['fx'](u, P, A, B, F, i)
        S, ctx = u.draw(P, A, tick=i); eyes(S, u, A, f.get('flare', 0)); motes(F, u, A, i / 8)
        layers = [B.render(**STYLE), M.render(**STYLE), S.render(**STYLE)]
        if T_ is not None: layers.append(dither(T_.render(**STYLE), 0.5))
        layers.append(F.render(**STYLE))
        out.append(stack(*layers))
    return out


def droplets(F, p, n, seed, t, spread=(-math.pi, 0.0), v=(1.5, 4.0), g=2.0, ramp='glow_bile', G=None):
    """liquid thrown from p: each drop flies out (v: px a frame) and falls (g: px a frame, a frame); t in frames;
    a drop that reaches the ground lies there as a fleck"""
    rng = np.random.default_rng(seed)
    for _ in range(n):
        a = rng.uniform(*spread); sp = rng.uniform(*v); tn = int(rng.choice((3, 4, 5)))
        x = p[0] + math.cos(a) * sp * t; y = p[1] + math.sin(a) * sp * t + 0.5 * g * t * t
        if G is not None and y > G - 0.5:                   # landed: a fleck where it came down
            vy = math.sin(a) * sp; h = G - 0.5 - p[1]; tl = (-vy + math.sqrt(max(0.0, vy * vy + 2 * g * h))) / g
            if rng.random() < 0.6: F.pix([(p[0] + math.cos(a) * sp * tl, G - 0.5)], ramp, 2)
            continue
        F.pix([(x, y)], ramp, max(2, tn - int(t * 0.5)))
        if t < 1.5 and sp > 3: F.pix([(x - math.cos(a), y - math.sin(a))], ramp, 2)


def splash(u, F, poses, i, HIT):
    """bile bursting over the target on the hit, the drops flying on and falling"""
    c = u.cfg; Ph, Ah = poses[HIT]; hp = add(u.tip(Ph, Ah), c.get('flash_off', (0, 0))); G = u.G
    if i == HIT:
        for a in (0, math.pi / 2, math.pi, -math.pi / 2):
            F.stroke([hp, add(hp, (math.cos(a + 0.35) * c.get('flash_r', 4), math.sin(a + 0.35) * c.get('flash_r', 4)))], [1.6, 0.4], 'glow_bile', 5, **FL)
        F.ellipse(hp, 2.2, 1.8, 'glow_bile', 4, shade='flat', jag=0.2, line=False)
    if HIT <= i <= HIT + 3:
        droplets(F, hp, 12, 50, i - HIT + 0.6, spread=(-2.6, 0.6), G=G)
    if HIT + 1 <= i:                                         # what lands on the ground lies there a moment
        k = min(1.0, (i - HIT) / 3); F.ellipse((hp[0] + 2, G - 0.6), 1.5 + 2.5 * k, 0.8, 'glow_bile', 2 if i < HIT + 4 else 1, shade='flat', jag=0.15, line=False)


# ------------------------------------------------------------ death: struck, it buckles and slumps on its side
def death(u):
    c = u.cfg; out = []; G = u.G - 0.5
    for i, f in enumerate(c['fall']):
        P = {k: v for k, v in f.items() if k not in ('flare', 'impact', 'fx', 'burst')}
        P.setdefault('wave', 1.0); P.setdefault('leash', -0.4); P.setdefault('dangle', 0.3)
        P, A = u.solve(P); B = u.layer(); F = u.layer()
        o = dict(c.get('death_opts', {}))
        if i >= 2: o.update(eye=None, soul=False)
        o.update(f.get('opts', {}))
        if i == 1:                                                      # the soul leaving: a wisp out of the eye
            x, y = u.eye(A)
            F.stroke([(x, y), (x + 1, y - 4), (x - 1, y - 8), (x + 0.5, y - 11)], [1.6, 1.8, 1.2, 0.5], c.get('eye', 'glow_soul'), 4,
                     shade='grad', gdir=(0, 1), grange=(2, 5), jag=0.1, line=False)
        if i == 2:
            x, y = A['head'][0], A['head'][1] - 12
            F.stroke([(x, y + 6), (x - 1, y + 2), (x + 0.5, y - 2)], [1.4, 1.2, 0.5], c.get('eye', 'glow_soul'), 3, **FL)
            F.pix([(x - 2, y - 4), (x + 2, y - 1), (x + 1, y - 6)], c.get('eye', 'glow_soul'), 2)
        if i == 3:
            x, y = A['head'][0], A['head'][1] - 19
            F.pix([(x, y), (x - 1, y - 3), (x + 2, y + 2)], c.get('eye', 'glow_soul'), 2)
        if f.get('impact'):
            for x in (A['_T']['rear'](u.H0)[0] - 2, (u.H0[0] + u.S0[0]) / 2 + P.get('root', (0, 0))[0], A['head'][0] + 2):
                dust(F, x, G + 0.5, k=1.2, tone=2)
        if 'fx' in f: f['fx'](u, P, A, B, F, i)
        if 'death_fx' in c: c['death_fx'](u, P, A, B, F, i)
        S, ctx = u.draw(P, A, opts=o, tick=20 + i)
        if i < 2: eyes(S, u, A, f.get('flare', 0))
        out.append(stack(B.render(**STYLE), clip_below(S.render(**STYLE), u.gy()), F.render(**STYLE)))
    return out


# ------------------------------------------------------------ spawn: claws first out of the grave, then a shake
def spawn(u):
    c = u.cfg; out = []; cx = u.mid + c.get('grave_dx', 0); G = u.G; Gf = u.gy(); W = c.get('grave_w', 17)
    for i, f in enumerate(c['rise']):
        if f is None: out.append(idle(u)[0]); break
        Bk, Fr = u.layer(), u.layer()
        mound(Bk, cx, G, f['h'], w=W, seed=60, front=False, open_=f['open'])
        body = None
        if f.get('root') is not None:
            P = {k: v for k, v in f.items() if k not in ('h', 'open', 'burst', 'dirt', 'fade', 'flare', 'shake')}
            P.setdefault('wave', i * 1.3); P.setdefault('leash', -0.3)
            P, A = u.solve(P)
            o = {} if f.get('eye') else dict(eye=None, soul=False)
            S, ctx = u.draw(P, A, opts=o, tick=40 + i)
            if f.get('eye'): eyes(S, u, A, f.get('flare', 0))
            body = clip_below(S.render(**STYLE), Gf - 0.5 * u.k)
            if f.get('shake'):                                          # dirt flung off as it shakes itself
                rng = np.random.default_rng(90 + i); sg = f['shake']
                for _ in range(10):
                    x = u.mid + rng.uniform(-10, 12); y = rng.uniform(A['body'][0][1] - 10, G - 6)
                    Fr.pix([(x + sg * rng.uniform(2, 5), y)], 'soil', int(rng.integers(2, 5)))
            if f.get('dirt'):
                rng = np.random.default_rng(70 + i)
                for _ in range(8 - 3 * f['dirt']):
                    x = u.mid + rng.uniform(-9, 10); y = min(G - 2.5, A['body'][0][1] + rng.uniform(-3, 10) + f['dirt'] * 2)
                    Fr.pix([(x, y)], 'soil', int(rng.integers(2, 5)))
        if i == 0:
            for (x0, x1) in ((-8, -3), (1, 6), (-2, 1)):
                Fr.stroke([(cx + x0, G - 1.5), (cx + (x0 + x1) / 2, G - 2.4), (cx + x1, G - 1.8)], 0.6, c.get('eye', 'glow_soul'), 4, **FL)
            Fr.pix([(cx - 4, G - 6), (cx + 3, G - 8), (cx, G - 11)], c.get('eye', 'glow_soul'), 3)
        if f.get('burst') is not None:
            clods(Fr, cx + c.get('burst_dx', 6), G, f['burst'] + 0.6, seed=80)
            if f['burst'] == 0:
                Fr.stroke([(cx - 9, G - 2), (cx - 4, G - 4), (cx + 4, G - 4), (cx + 10, G - 2)], 0.8, c.get('eye', 'glow_soul'), 4, **FL)
        Fm = u.layer(); mound(Fm, cx, G, f['h'], w=W, seed=60, front=True, open_=f['open'])
        mo = Fm.render(**STYLE)
        if f.get('fade'): mo = dither(mo, f['fade'])
        out.append(stack(Bk.render(**STYLE), body if body else (None, None), mo, Fr.render(**STYLE)))
    return out


def render(u):
    return dict(idle=idle(u), walk=walk(u), attack=attack(u), death=death(u), spawn=spawn(u))


if __name__ == '__main__':
    from scenes.anim_units_cfg import UNITS
    u = UNITS[sys.argv[1]](); R = render(u)
    for k, frs in R.items(): print(k, len(frs))
