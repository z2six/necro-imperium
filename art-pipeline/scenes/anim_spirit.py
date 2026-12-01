"""Animation for the units with no legs to walk on: the wisps and the wraiths, which float, and (later) the robed
casters, whose robes reach the ground.

Same approach as scenes/anim_units.py (one drawing for the still and the animation): the design functions are run
with an animation context set, and what they draw rides moving parts named through carry():
  'body'    the core: floats (root), leans about the design's core point, can squash and stretch
  'head'    turns about the neck and rides the body (a hood, a skull, a face)
  'hand_n', 'hand_f'  a held thing, turned with the hand; a hand can follow a point on the other hand's weapon
  'flow'    a tail, tatters, hair, a torn gown: waves along its length and streams back as the unit moves
  'flame'   soul fire: licks and flickers, more toward its tip, and is swept back in flight
  'pend'    a lantern or a censer on a chain: a straight pendulum that swings both ways
Sleeves are chains handed over through qc() (shoulder to hand), drawn at the posed points.
Single-pixel features (eyes, a mouth) are drawn through fpix(): the still's own pixels, moved as one group in whole
pixels, so they never drift apart or merge as the part moves by fractions of a pixel.

usage: python scenes/anim_spirit.py <unit key>   (tools/anim_units_out.py exports the sheets)"""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import scenes.undead as UD
from scenes.undead import STYLE, FL, Sprite
from scenes.anim_skel import add, sub, rot, dist, lerp, stack, clip_below, dither, crescent, s
from scenes.anim_fire import fire_tones
from scenes.anim_units import Ctx, frame, ease, star, sparks, streaks, mound, clods, FX, FY


def clamp(v, a, b): return max(a, min(b, v))


class SCtx(Ctx):
    def chain(self, S, name, pts):
        if self.A is None:                                  # the still: remember the chain as drawn
            if self.J0 is None: self.J0 = {}
            self.J0[name] = [(float(x), float(y)) for x, y in pts]
            return pts
        S.warp = self.base()
        return self.A.get(name, pts)

    def warp(self, name, **kw):
        b = self.base()
        if self.A is None: return b
        T = self.u.carrier(name or 'body', self.P, self.A, kw)
        return lambda x, y: b(*T(x, y))

    def fpix(self, S, groups):
        """single-pixel features (groups of (points, ramp, tone)): the still's pixels, moved together as one group by
        the part's whole-pixel shift, so they never drift apart or merge"""
        if self.A is None:
            for pts, r, tone in groups: S.pix(pts, r, tone)
            return
        allp = [p for pts, _, _ in groups for p in pts]
        if not allp: return
        b = self.base(); W = S.warp or b
        cx = sum(p[0] for p in allp) / len(allp); cy = sum(p[1] for p in allp) / len(allp)
        a1 = W(cx, cy); a0 = b(cx, cy); D = (round(a1[0] - a0[0]), round(a1[1] - a0[1]))
        wp = S.warp; S.warp = None
        for pts, r, tone in groups:
            S.pix([(math.floor(b(*p)[0]) + D[0] + 0.5, math.floor(b(*p)[1]) + D[1] + 0.5) for p in pts], r, tone)
        S.warp = wp


    def live_fire(self, S, base, w, h, kw):
        """a flame redrawn every frame (scenes/anim_fire.py), its base riding kw['on'] and the flame itself upright"""
        if self.A is None or not self.u.cfg.get('live_fire', True): return False
        P = self.P; fk = P.get('fire', 1.0)
        if fk < 0.05: return True
        T = self.warp(kw.get('on', 'body'), **kw.get('on_kw', {}))
        p0 = T(*base); p1 = T(base[0], base[1] - 1.0)
        if p0[0] < -1000: return True
        sc = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) or 1.0
        t = (P.get('fph', 0.0) / (4 * math.pi)) % 1.0
        lean = kw.get('lean', 0.0) - P.get('sweep', 0.0) * kw.get('ks', 1.0)
        hk = (1 + P.get('stretch', 0.0)) * (1 + 0.35 * (P.get('flick', 0.7) - 0.7)) * kw.get('hk', 1.0)
        G = fire_tones(S.w, S.h, p0, w * sc * (0.55 + 0.45 * fk), h * sc * fk * hk, t, lean, kw.get('seed', 0), kw.get('tones', (1, 5)),
                       kw.get('body', 0.35), kw.get('n', 6), kw.get('embers', 4))
        r = kw.get('ramp', 'glow_soul')
        for tn in range(1, 6):
            m = G == tn
            if m.any(): S._add(m, r, tn, dict(shade='flat', line=False, mk=False))
        return True


    def lag(self, on, kw):
        """how far behind the part a point s of the way down a strand trails: where the part was kw['lag'] * s frames
        ago (the row's track), times kw['lk'] -- so the tip follows every movement late, and overshoots as it settles"""
        trk = self.P.get('_trk'); n = kw.get('lag', 0.0)
        if not trk or n <= 0: return lambda s: (0.0, 0.0)
        arr = trk.get(on) or trk['body']; N = len(arr); i = self.P.get('_ti', 0); loop = trk['loop']; k = kw.get('lk', 1.0)
        def at(f):
            f = f % N if loop else min(max(f, 0.0), N - 1.0)
            i0 = int(math.floor(f)); fr = f - i0; i1 = (i0 + 1) % N if loop else min(N - 1, i0 + 1)
            return lerp(arr[i0], arr[i1], fr)
        p0 = arr[i]
        return lambda s: tuple(k * v for v in sub(at(i - s * n), p0))

    def live_wisp(self, S, pts, w, kw):
        """a ghost's tail, a wisp of a spectral gown or a strand of long hair, redrawn every frame (wisp_ribbon)"""
        if self.A is None or not self.u.cfg.get('live_wisp', True) or (self.P.get('nodrift') and not self.u.cfg.get('wisp_in_death')): return False
        P = self.P; on = kw.get('on', 'body'); wp = S.warp
        S.warp = self.warp(on, **kw.get('on_kw', {}))
        wisp_ribbon(S, pts, w, P, kw, self.lag(on, kw))
        S.warp = wp
        return True


def burn(al, lat, L, P, kw):
    """soul fire, in the flame's own frame (al: distance from the base toward the tips, lat: across): tongues lick up
    from the base as waves that run out to the tips, each strip of the flame stretching and shrinking on its own, so
    the outline keeps changing like a flame's instead of swaying as one piece"""
    ph = P.get('fph', 0.0) + kw.get('ph', 0.0); amp = P.get('flick', 0.6) * kw.get('k', 1.0); u = clamp(al / L, 0.0, 1.4)
    dl = amp * 1.4 * u ** 1.2 * (math.sin(5.5 * u - ph) + 0.45 * math.sin(9.0 * u - 1.5 * ph + 1.3))
    tq = 0.5 * math.sin(lat * 0.85 + ph) + 0.35 * math.sin(lat * 1.6 - 1.5 * ph + 0.4)
    sa = 1 + P.get('stretch', 0.0) * kw.get('k', 1.0) * u + kw.get('tongue', 0.24) * min(1.5, P.get('flick', 0.6) / 0.7) * u * u * tq
    return al * sa, lat + dl


def licks(F, u, P, A, t, ramp):
    """bits of flame breaking off the tips and rising as they burn out (two from each tip per loop)"""
    for j, (name, pt, kw) in enumerate(u.cfg['licks']):
        f = u.carrier(name, P, A, kw); x0, y0 = f(*pt)
        for n in range(2):
            q = (t * 2 + j * 0.37 + n * 0.5) % 1.0
            if q > 0.8: continue
            x = x0 + 0.8 * math.sin(2 * math.pi * (q + j * 0.3)); y = y0 - 1.5 - 6.0 * q
            tn = 4 if q < 0.3 else 3 if q < 0.55 else 2
            F.pix([(x, y)], ramp, tn)
            if q < 0.3: F.pix([(x, y + 1)], ramp, tn - 1)


class SpiritUnit:
    """cfg: core (the body's pivot), neck (the head's), hand_n/hand_f (where the hands rest), ground (design y of
    the ground under it), mid (its x), follow=('f', point on the near hand's weapon) ..."""
    def __init__(self, key, fn, **cfg):
        self.key, self.fn, self.cfg = key, fn, cfg; self.a0 = {}; self.layer_carrier = {}
        ctx = SCtx(self); UD.CTX = ctx
        try: fn()
        finally: UD.CTX = None
        self.J0 = ctx.J0 or {}; self.motes = ctx.motes; self.shift = ctx.shift; self.size = ctx.size
        self.G = cfg['ground']; mx = cfg.get('mid', cfg['core'][0])
        self.ox, self.oy = int(round(FX - mx)), int(round(FY - (self.G + 0.5)))
        self.mid = mx

    def mid_x(self): return self.mid

    # ---------------------------------------------------------------- the rig
    def build(self, P):
        c = self.cfg; core = c['core']; root = P.get('root', (0, 0)); lean = P.get('lean', 0.0); sx, sy = P.get('squash', (1.0, 1.0))
        piv = c.get('squash_at', core)

        def Tb(p):
            q = rot(p, core, lean); q = (piv[0] + (q[0] - piv[0]) * sx, piv[1] + (q[1] - piv[1]) * sy)
            return add(q, root)
        neck = c.get('neck', core); hr = P.get('hrot', 0.0); npos = add(Tb(neck), P.get('head', (0, 0)))
        Th = lambda p: add(rot(p, neck, lean + hr), sub(npos, neck))
        T = dict(body=Tb, head=Th); R = dict(body=lean, head=lean + hr); H = {}
        for sd in ('n', 'f'):
            rest = c.get('hand_' + sd)
            if rest is None: continue
            hp = P.get('ha_%s_abs' % sd) or add(Tb(rest), P.get('h' + sd, (0, 0))); wa = lean + P.get('wa_' + sd, 0.0)
            T['hand_' + sd] = (lambda rest, hp, wa: lambda p: add(rot(p, rest, wa), sub(hp, rest)))(rest, hp, wa)
            R['hand_' + sd] = wa; H[sd] = hp
        fo = c.get('follow')                                # the far hand holds on further along the near hand's weapon
        if fo and 'hand_n' in T and not P.get('free'):
            sd, pt = fo; hp = T['hand_n'](pt); rest = c['hand_' + sd]; wa = R['hand_n']
            T['hand_' + sd] = (lambda rest, hp, wa: lambda p: add(rot(p, rest, wa), sub(hp, rest)))(rest, hp, wa); H[sd] = hp
        sc = P.get('scale')                                 # the whole spirit shrinking (guttering out) or swelling about a point
        if sc:
            k, cc = sc if isinstance(sc, tuple) else (sc, c.get('scale_at', core)); cc = add(cc, root)
            T = {n: (lambda f: lambda p: add(cc, tuple(k * v for v in sub(f(p), cc))))(f) for n, f in T.items()}
            H = {sd: add(cc, tuple(k * v for v in sub(h, cc))) for sd, h in H.items()}
            Tb = T['body']
        cr = P.get('crumple')                               # nothing left inside the cloak: it drops into a heap on the ground
        if cr:
            hp = c.get('heap', {}); px = hp.get('x', core[0]) + root[0]; G = self.G; top = hp.get('top', 0.0)
            kk = (1 - cr) + cr * hp.get('h', 5.0) / max(1.0, G - top); sp = hp.get('spread', 0.5) * cr
            C = lambda q: (px + (q[0] - px) * (1 + sp), G - (G - q[1]) * kk if q[1] < G else q[1])
            T = {n: (lambda f: lambda p: C(f(p)))(f) for n, f in T.items()}
            H = {sd: C(h) for sd, h in H.items()}; Tb = T['body']
        A = {'_T': T, '_R': R}
        for name, pts in self.J0.items():
            if name.startswith('arm_') and name[-1] in H:  # a sleeve: from the shoulder (on the body) to the hand
                a = Tb(pts[0]); b = H[name[-1]]; a0, b0 = pts[0], pts[-1]
                hand = c.get('hand_' + name[-1]); off = sub(b0, hand) if hand else (0, 0)   # the cuff sits where it sat
                b = add(b, rot(off, (0, 0), R['hand_' + name[-1]]))
                v0, v1 = sub(b0, a0), sub(b, a); n0 = math.hypot(*v0) or 1.0
                k = math.hypot(*v1) / n0; da = math.atan2(v1[1], v1[0]) - math.atan2(v0[1], v0[0])
                A[name] = [add(a, tuple(k * q for q in rot(sub(p, a0), (0, 0), da))) for p in pts]
            else: A[name] = [Tb(p) for p in pts]
        return A

    def carrier(self, name, P, A, kw):
        T = A['_T']; R = A['_R']
        if name in T: f = T[name]; return lambda x, y: f((x, y))
        fk = P.get('fire', 1.0)
        if name in ('flow', 'flame') and kw.get('fire', True) and fk < 1:     # the fire dying down (or catching) about its seat
            if fk < 0.05: return lambda x, y: (-5000.0, -5000.0)
            cc = T['body'](self.cfg.get('fire_at', self.cfg['core'])); f0 = self.carrier(name, dict(P, fire=1.0), A, kw)
            return lambda x, y: add(cc, tuple(fk * v for v in sub(f0(x, y), cc)))
        if name == 'flow':                                  # waves along its length, bends back as it streams
            on = kw.get('on', 'body'); Ton = T[on]; ax, ay = kw['anchor']; tx, ty = kw.get('tip', (ax, ay + 10))
            L = max(1.0, math.hypot(tx - ax, ty - ay)); dx, dy = (tx - ax) / L, (ty - ay) / L; nx, ny = -dy, dx
            amp = P.get('flow', 0.8) * kw.get('k', 1.0); ph = P.get('wave', 0.0) + kw.get('ph', 0.0); kk = kw.get('kk', 0.5)
            tr = P.get('trail', 0.0) * kw.get('tk', 1.0) - (R.get(on, 0.0) if kw.get('hang') else 0.0)
            if kw.get('drift') and not P.get('nodrift'):
                return self.drift(Ton, (ax, ay), (dx, dy), L, tr, P, kw)
            if kw.get('burn'):                              # streaming soul fire: licks and tongues along it, bent back
                def f(x, y):
                    al = (x - ax) * dx + (y - ay) * dy; lat = (x - ax) * nx + (y - ay) * ny
                    a2, l2 = burn(al, lat, L, P, kw); u = clamp(al / L, 0.0, 1.4)
                    q = rot((ax + dx * a2 + nx * l2, ay + dy * a2 + ny * l2), (ax, ay), tr * u)
                    return Ton(q)
                return f
            def f(x, y):
                al = (x - ax) * dx + (y - ay) * dy; u = clamp(al / L, 0.0, 1.4)
                q = rot((x, y), (ax, ay), tr * u)
                w = amp * u * math.sin(ph - al * kk)
                return Ton((q[0] + nx * w, q[1] + ny * w))
            return f
        if name == 'flame' and kw.get('burn'):              # soul fire: tongues licking up, swept back in flight
            Ton = T[kw.get('on', 'body')]; bx, by = kw['base']; h = kw['h']; sw = P.get('sweep', 0.0) * kw.get('ks', 1.0)
            def f(x, y):
                al, lat = burn(by - y, x - bx, h, P, kw); v = clamp((by - y) / h, 0.0, 1.2) ** 1.5
                return Ton((bx + lat - sw * v * h, by - al))
            return f
        if name == 'flame':                                 # licks and flickers toward the tip; swept back in flight
            Ton = T[kw.get('on', 'body')]; bx, by = kw['base']; h = kw['h']; amp = P.get('flick', 0.6) * kw.get('k', 1.0)
            ph = P.get('fph', 0.0) + kw.get('ph', 0.0); st = P.get('stretch', 0.0) * kw.get('k', 1.0); sw = P.get('sweep', 0.0) * kw.get('ks', 1.0)
            def f(x, y):
                v = clamp((by - y) / h, 0.0, 1.2); v15 = v ** 1.5
                return Ton((x + amp * v15 * math.sin(ph + v * 4.0) - sw * v15 * h, by - (by - y) * (1 + st * v)))
            return f
        if name == 'pend':                                  # a weight on a chain: a straight pendulum, hanging plumb
            pv = kw['pivot']
            if kw.get('drop') and P.get(kw['drop']):        # dropped: lies where it fell
                (cx, cy), a = P[kw['drop']]; return lambda x, y: add(rot((x, y), pv, a), (cx - pv[0], cy - pv[1]))
            on = kw.get('on', 'body'); Ton = self.carrier(on, P, A, kw.get('on_kw', {}))
            a = P.get(kw.get('key', 'swing'), 0.0) - self.rotation(on, P, A, kw.get('on_kw', {}))
            return lambda x, y: Ton(*rot((x, y), pv, a))
        if name == 'lie':                                   # dropped: lies where it fell (P[kw key] = (where pivot goes, angle))
            k = kw.get('key', 'drop_n')
            if P.get(k):
                (cx, cy), a = P[k]; pv = kw['pivot']; return lambda x, y: add(rot((x, y), pv, a), (cx - pv[0], cy - pv[1]))
            return self.carrier(kw.get('on', 'hand_n'), P, A, {})
        raise KeyError(name)

    def drift(self, Ton, a, d, L, tr, P, kw):
        """long hair (or a spectral gown) drifting as if in water or in space: the strand bends along its whole length
        and slow S-curves run from the root out to the tip, growing toward it, so the tip lags and sweeps behind
        every movement instead of the strand swinging stiffly as one piece"""
        ax, ay = a; dx, dy = d; nx, ny = -dy, dx; a0 = math.atan2(dy, dx)
        T0 = P.get('wave', 0.0) + kw.get('ph', 0.0); A = P.get('drift', 1.0) * kw.get('dk', kw.get('k', 1.0)); K = kw.get('kw', 5.0)
        N = int(L * 1.5 / 0.5) + 2; ds = L * 1.5 / (N - 1); cx, cy, th = [ax], [ay], [a0]
        for i in range(1, N):
            u = i * ds / L
            ang = a0 + tr * u + A * u * (0.2 * math.sin(K * u - T0) + 0.07 * math.sin(1.9 * K * u - 2 * T0 + 1.1))
            th.append(ang); cx.append(cx[-1] + math.cos(ang) * ds); cy.append(cy[-1] + math.sin(ang) * ds)
        def f(x, y):
            al = (x - ax) * dx + (y - ay) * dy; lat = (x - ax) * nx + (y - ay) * ny
            if al <= 0: return Ton((x, y))
            k = min(N - 2, int(al / ds)); r = min(1.0, al / ds - k); ex = max(0.0, al - (N - 1) * ds)
            px = cx[k] + (cx[k + 1] - cx[k]) * r; py = cy[k] + (cy[k + 1] - cy[k]) * r; ang = th[k] + (th[k + 1] - th[k]) * r
            px += math.cos(ang) * ex; py += math.sin(ang) * ex
            return Ton((px - math.sin(ang) * lat, py + math.cos(ang) * lat))
        return f

    def rotation(self, name, P, A, kw):
        """how far a carrier has turned the drawing (so a hanging thing can stay plumb)"""
        if name == 'lie':
            k = kw.get('key', 'drop_n')
            return P[k][1] if P.get(k) else A['_R'].get(kw.get('on', 'hand_n'), 0.0)
        return A['_R'].get(name, 0.0)

    # ---------------------------------------------------------------- drawing
    def draw(self, P, A, opts=None, tick=None):
        o = dict(self.cfg.get('opts', {})); o.update(P.get('opts', {})); o.update(opts or {})
        ctx = SCtx(self, P, A, o, tick); UD.CTX = ctx; self.curP = P
        try: S = self.fn()
        finally: UD.CTX = None
        S.warp = ctx.base()
        return S, ctx

    def layer(self):
        S = frame(); S.warp = Ctx(self).base(); return S

    def at(self, P, A, which):
        """a named point of the unit as posed: cfg[which] = (carrier, design point)"""
        name, pt = self.cfg[which]
        return self.carrier(name, P, A, self.cfg.get(which + '_kw', {}))(*pt)

    def tip(self, P, A, which='tip'): return self.at(P, A, which)

    def solve(self, P):
        b = self.cfg.get('base')
        if b:
            P = dict(P)
            for k, v in b.items():
                if isinstance(v, tuple): P[k] = add(P.get(k, (0, 0)), v)
                else: P[k] = P.get(k, 0.0) + v
        return P, self.build(P)

    def attack_poses(self): return attack_poses(self)
    def render(self): return render(self)


# ------------------------------------------------------------ helpers
def motes(F, u, A, t, idle=False, k=1.0):
    """the design's glowing motes drift up and wink, riding the body as it floats"""
    T = A['_T']; d = sub(T['body'](u.cfg['core']), u.cfg['core'])
    for region, n, seed, ramp, tones in u.motes:
        x0, y0, x1, y1 = region; H = y1 - y0 + 4; rng = np.random.default_rng(seed)
        for j in range(int(round(n * k))):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1); tn = tones[rng.integers(len(tones))]; ph = rng.random()
            yy = y0 - 2 + ((y - y0 + 2 - H * t) % H); xx = x + 0.8 * math.sin(2 * math.pi * (t + ph))
            tt = max(1, min(5, tn + (1 if math.sin(2 * math.pi * (t * 2 + ph)) > 0.6 else 0)))
            F.pix([(xx + d[0] * 0.6, yy + d[1] * 0.6)], ramp, tt)


def dissolve(layer, keep, seed=0, block=2):
    """fade a spirit by losing pixels in small clumps, the thin edges and tips first (never an ordered checkerboard)"""
    a = np.array(layer[0]); e = np.array(layer[1]); h, w = a.shape[:2]; m = a[..., 3] > 0
    if keep >= 1 or not m.any(): return layer
    rng = np.random.default_rng(seed); nb = rng.random((h // block + 2, w // block + 2))
    nz = np.kron(nb, np.ones((block, block)))[:h, :w]
    depth = np.zeros((h, w)); cur = m.copy()
    for _ in range(4):                                   # how far inside the shape each pixel lies (0-4)
        er = cur.copy(); er[1:] &= cur[:-1]; er[:-1] &= cur[1:]; er[:, 1:] &= cur[:, :-1]; er[:, :-1] &= cur[:, 1:]
        depth += er; cur = er
    score = 0.65 * nz + 0.35 * depth / 4.0
    gone = m & (score < 1 - keep)
    a[gone] = 0; e[gone] = 0
    from PIL import Image
    return Image.fromarray(a), Image.fromarray(e)


def flare_at(S, p, n=1, ramp='glow_soul'):
    x, y = round(p[0]), round(p[1])
    S.pix([(x, y)], ramp, 5)
    if n >= 1: S.pix([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], ramp, 4 if n == 1 else 5)
    if n >= 2: S.pix([(x + 2, y), (x - 2, y), (x, y - 2), (x, y + 2)], ramp, 3)


def wisp_ribbon(S, pts, w, P, kw, lagf):
    """a tapering ribbon of ghost light along pts (design points, root first), redrawn every frame the way a
    hand-animated cloth or hair is: slow S-curves run from the root to the tip and grow toward it (its own phase, so
    strands drawn together separate and rejoin), the far end trails where the part was a moment ago (lagf), the
    ribbon narrows where it twists, and a tail's end breaks off into puffs that drift on and fade"""
    ramp = kw.get('ramp', 'glow_ghost'); tones = kw.get('tones', (1, 3)); seed = kw.get('seed', 0)
    d = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]; L = sum(d) or 1.0
    cum = [0.0]
    for v in d: cum.append(cum[-1] + v)
    ws = w if isinstance(w, (list, tuple)) else [w] * len(pts)
    N = max(8, int(L / 1.2)); T0 = P.get('wave', 0.0) + kw.get('ph', 0.0)
    A = kw.get('amp', 1.0) * min(1.2, P.get('flow', 0.8)) / 0.8; K = kw.get('K', 4.0); tr = P.get('trail', 0.0) * kw.get('tk', 1.0)
    def at(a):                                          # the rest polyline at arc length a: point, direction, width
        j = min(len(d) - 1, max(0, next((k for k in range(len(d)) if cum[k + 1] >= a), len(d) - 1)))
        u = (a - cum[j]) / (d[j] or 1.0)
        return lerp(pts[j], pts[j + 1], u), math.atan2(pts[j + 1][1] - pts[j][1], pts[j + 1][0] - pts[j][0]), ws[j] + (ws[j + 1] - ws[j]) * u
    Q = [pts[0]]; W = [ws[0]]; x, y = pts[0]
    for k in range(1, N + 1):
        s0 = (k - 0.5) / N; s1 = k / N
        _, ang, _ = at(s0 * L)
        ang += tr * s0 + A * s0 * (0.22 * math.sin(K * s0 - T0) + 0.08 * math.sin(1.9 * K * s0 - 2 * T0 + 1.1))
        x += math.cos(ang) * L / N; y += math.sin(ang) * L / N
        _, _, wk = at(s1 * L)
        tw = 1 - kw.get('twist', 0.0) * max(0.0, math.cos(2 * math.pi * 1.3 * s1 - 2 * T0 + seed)) ** 6
        o = lagf(s1); Q.append((x + o[0] * s1, y + o[1] * s1)); W.append(max(0.35, wk * tw))
    g = (Q[0][0] - Q[-1][0], Q[0][1] - Q[-1][1])
    S.stroke(Q, W, ramp, tones[1], shade='grad', gdir=g, grange=tones, jag=kw.get('jag', 0.12), seed=seed, line=False)
    if kw.get('hl'):                                    # hair: a lit edge along the top of the strand
        m = int(len(Q) * kw.get('hl_len', 0.6))
        hp = []
        for k in range(max(2, m)):
            a, b = Q[max(0, k - 1)], Q[min(len(Q) - 1, k + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dy) or 1.0
            nx, ny = dy / n, -dx / n
            if ny > 0: nx, ny = -nx, -ny                    # the side facing up
            hp.append((Q[k][0] + nx * W[k] * 0.32, Q[k][1] + ny * W[k] * 0.32))
        S.stroke(hp, 0.6, ramp, min(5, tones[1] + 1), **FL)
    n = kw.get('puffs', 0)
    if n:                                               # the end breaking off into puffs that drift on and fade
        t = (P.get('wave', 0.0) / (2 * math.pi)) % 1.0; (ex, ey), (px, py) = Q[-1], Q[-3]
        dx, dy = ex - px, ey - py; m = math.hypot(dx, dy) or 1.0; dx, dy = dx / m, dy / m; w0 = kw.get('puff_w', max(1.0, ws[-2]))
        rng = np.random.default_rng(seed + 5)
        for j in range(n):
            a = (t * (1 + (j % 2)) + j / n + rng.random() * 0.1) % 1.0; r = w0 * 0.55 * (1 - a)
            if r < 0.4: continue
            dist = 1.0 + 7.0 * a; side = (rng.random() - 0.5) * 2.5 + 0.8 * math.sin(2 * math.pi * a + j)
            S.ellipse((ex + dx * dist - dy * side, ey + dy * dist + dx * side), r, r * 0.85, ramp, max(tones[0], tones[1] - 1 - int(a * 2.5)), **FL)


def tracked(u, poses, loop):
    """remember where the body and the head are in every frame of a row, so trailing strands can follow them late"""
    c = u.cfg; core = c['core']; neck = c.get('neck', core)
    trk = dict(loop=loop, body=[A['_T']['body'](core) for P, A in poses], head=[A['_T']['head'](neck) for P, A in poses])
    for i, (P, A) in enumerate(poses): P['_trk'] = trk; P['_ti'] = i
    return poses


def compose(u, P, A, i, B=None, F=None, opts=None, t=None, keep=None, clip=None, mk=1.0):
    B = B or u.layer(); F = F or u.layer()
    S, ctx = u.draw(P, A, opts=opts, tick=i)
    for name, n in P.get('flares', ()):                 # an eye or a held flame flaring
        flare_at(S, u.at(P, A, name), n, u.cfg.get('glow', 'glow_soul'))
    if mk: motes(F, u, A, (i / 8) if t is None else t, k=mk)
    sc = P.get('scale') or 1.0; sc = sc[0] if isinstance(sc, tuple) else sc
    if u.cfg.get('licks') and P.get('fire', 1.0) > 0.6 and sc > 0.6 and not P.get('nolicks'):
        licks(F, u, P, A, (i / 8) if t is None else t, u.cfg.get('glow', 'glow_soul'))
    body = S.render(**STYLE)
    if keep is not None and keep < 1: body = dissolve(body, keep, seed=17 + i)
    if clip is not None: body = clip_below(body, clip)
    return stack(B.render(**STYLE), body, F.render(**STYLE))


def base_pose(t):
    return dict(wave=2 * math.pi * t, fph=2 * math.pi * 2 * t)


# ------------------------------------------------------------ idle: hovering, breathing, the fire and the tatters moving
def idle(u, n=8):
    c = u.cfg; out = []
    for i in range(n):
        t = i / n; P = base_pose(t)
        P.update(root=(0, round(c.get('bob', 1.0) * s(t - 0.25))), lean=0.03 * s(t - 0.1), head=(0, 0), hrot=0.04 * s(t - 0.3),
                 flow=0.8, trail=0.0, swing=0.12 * s(t - 0.1), flick=0.7, stretch=0.04 * s(2 * t))
        if c.get('idle'): P.update(c['idle'](t))
        out.append(u.solve(P))
    return [compose(u, P, A, i, t=i / n) for i, (P, A) in enumerate(tracked(u, out, True))]


# ------------------------------------------------------------ walk: gliding forward (the game moves it; the body leans in)
def walk(u, n=8):
    c = u.cfg; out = []
    for i in range(n):
        t = i / n; P = base_pose(t)
        P['wave'] = 2 * math.pi * 2 * t; P['fph'] = 2 * math.pi * 2 * t
        P.update(root=(0, round(c.get('bob', 1.0) * s(2 * t - 0.25))), lean=c.get('glide_lean', 0.12) + 0.02 * s(2 * t), head=(0, 0),
                 hrot=-0.04 + 0.03 * s(2 * t - 0.3), flow=1.0, trail=c.get('glide_trail', 0.35) + 0.06 * s(2 * t),
                 swing=-0.25 + 0.15 * s(2 * t - 0.3), flick=0.9, sweep=c.get('glide_sweep', 0.25), stretch=0.03 * s(2 * t))
        if c.get('walk'): P.update(c['walk'](t))
        out.append(u.solve(P))
    return [compose(u, P, A, i, t=i / n) for i, (P, A) in enumerate(tracked(u, out, True))]


# ------------------------------------------------------------ attack: from the unit's table
def attack_poses(u):
    out = []
    for i, f in enumerate(u.cfg['attack']):
        t = i / len(u.cfg['attack']); P = base_pose(t); P.update(flow=0.9, flick=0.8)
        P.update(f); out.append(u.solve(P))
    return out


def attack(u):
    c = u.cfg; out = []; poses = tracked(u, attack_poses(u), False); hit = c.get('hit', 3)
    for i, (P, A) in enumerate(poses):
        B, F = u.layer(), u.layer()
        if 'attack_fx' in c: c['attack_fx'](u, poses, i, B, F)
        out.append(compose(u, P, A, i, B=B, F=F, t=i / len(poses)))
    return out


# ------------------------------------------------------------ death and spawn: from the unit's tables
def death(u):
    c = u.cfg; out = []; poses = []
    for i, f in enumerate(c['death']):
        t = i / len(c['death']); P = base_pose(t); P.update(flow=0.8, flick=0.8); P.update({k: v for k, v in f.items() if k not in ('keep', 'mk')})
        poses.append(u.solve(P))
    for i, ((P, A), f) in enumerate(zip(tracked(u, poses, False), c['death'])):
        t = i / len(c['death']); B, F = u.layer(), u.layer()
        if 'death_fx' in c: c['death_fx'](u, P, A, i, B, F)
        out.append(compose(u, P, A, i, B=B, F=F, t=t, keep=f.get('keep'), mk=f.get('mk', 0.0)))
    return out


def air_spawn(u):
    """a soul has no grave: specks of soul light drift in from all around and swirl together, wink into a spark,
    and the spark blooms into the wisp (cfg 'air': one dict a frame; the last frame is idle's first)"""
    c = u.cfg; out = []; g = c.get('glow', 'glow_soul'); P0, A0 = u.solve(base_pose(0)); p = A0['_T']['body'](c['core'])
    for i, f in enumerate(c['air']):
        if f is None: out.append(idle(u)[0]); break
        Bk, Fr = u.layer(), u.layer(); body = None
        ga = f.get('gather')
        if ga is not None:                                  # the specks spiralling in
            for j in range(9):
                r = 1.5 + 12 * (1 - ga) * (0.7 + 0.3 * ((j * 7) % 5) / 4); a = j * 0.7 + ga * 2.6
                Fr.pix([(p[0] + math.cos(a) * r, p[1] + math.sin(a) * r * 0.8)], g, min(5, 2 + int(ga * 2.5) + (j % 2)))
        sp = f.get('spark', 0)
        if sp: flare_at(Fr, p, sp, g)
        if f.get('star'): star(Fr, p, r=f['star'])
        if f.get('bloom') is not None:                      # a ring of light spreading off the bloom
            r = 4 + 5 * f['bloom']; n = 14
            Fr.pix([(p[0] + math.cos(t) * r, p[1] + math.sin(t) * r * 0.8) for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]][::1 if f['bloom'] < 0.6 else 2],
                   g, 3 if f['bloom'] < 0.6 else 2)
        if f.get('body'):
            t = i / len(c['air']); P = base_pose(t); P.update(flow=0.9, flick=1.0)
            P.update({k: v for k, v in f.items() if k not in ('gather', 'spark', 'star', 'bloom', 'body', 'keep')})
            P, A = u.solve(P); S, ctx = u.draw(P, A, tick=40 + i)
            for name, n in P.get('flares', ()): flare_at(S, u.at(P, A, name), n, g)
            body = S.render(**STYLE)
            if f.get('keep', 1) < 1: body = dissolve(body, f['keep'], seed=23 + i)
        out.append(stack(Bk.render(**STYLE), body if body else (None, None), Fr.render(**STYLE)))
    return out


def reveal(layer, r, seed=0, block=2, cx=None, core=6.0):
    """a spirit condensing out of the mist: from the top down, and from the middle of the column out, so a blade or a
    lantern held out to the side comes last; what is past the ragged line is not there yet"""
    a = np.array(layer[0]); e = np.array(layer[1]); m = a[..., 3] > 0
    if r >= 1 or not m.any(): return layer
    ys = np.where(m.any(1))[0]; xs = np.where(m.any(0))[0]; top = ys.min(); h, w = a.shape[:2]
    X = np.arange(w)[None, :]; Y = np.arange(h)[:, None]
    side = 0 if cx is None else 1.2 * np.maximum(0, np.abs(X - cx) - core)
    depth = (Y - top) + side; full = depth[m].max() if np.ndim(side) else ys.max() - top
    rng = np.random.default_rng(seed); nb = rng.random((h // block + 2, w // block + 2)); nz = np.kron(nb, np.ones((block, block)))[:h, :w]
    gone = m & (depth > r * (full + 6) - 3 + nz * 6)
    a[gone] = 0; e[gone] = 0
    from PIL import Image
    return Image.fromarray(a), Image.fromarray(e)


def mist_column(Bk, Fr, cx, G, H, m, i, wide=1.0, rise=1.0):
    """ghost mist winding up round the spot like a slow whirlwind: curls of mist turning round it at every height,
    the column opening out a little as it goes up, the near side of each curl bright in front of the spirit and the far
    side dim behind it; a pool of mist turns on the ground under it"""
    hh = H * clamp((m - 0.1) / 0.75, 0.0, 1.0) * rise; nr = 8
    for k in range(nr):
        q = (k + 0.5) / nr; y = G - 2 - q * hh * 0.95
        if q * hh < 2 and k: continue
        rx = (5.0 + 3.5 * q + 0.8 * math.sin(k * 2.3)) * wide; ry = 0.32 * rx
        th0 = k * 2.1 - i * 0.9; span = 3.0 + 0.6 * math.sin(k * 1.7 + i * 0.6)
        tn = max(1, min(4, int(round((1.0 + 2.8 * m) * (1 - 0.35 * q)))))
        pts = [(a, cx + rx * math.cos(a), y + ry * math.sin(a)) for a in np.linspace(th0, th0 + span, 11)]
        run, side = [], None
        for a, x, yy in pts:
            fr = math.sin(a) > 0
            if fr != side and len(run) > 1: (Fr if side else Bk).stroke(run, 0.75, 'glow_ghost', tn if side else max(1, tn - 1), **FL); run = run[-1:]
            side = fr; run.append((x, yy))
        if len(run) > 1: (Fr if side else Bk).stroke(run, 0.75, 'glow_ghost', tn if side else max(1, tn - 1), **FL)
    for j in range(14):                                     # the pool of mist on the ground, turning
        a = 2 * math.pi * j / 14 - i * 0.5; r = (7 + 2.5 * m) * wide
        if (j + i) % 3 == 0: continue
        (Fr if math.sin(a) > 0 else Bk).pix([(cx + r * math.cos(a), G - 1 + 1.6 * math.sin(a))], 'glow_ghost', max(1, min(3, int(round(1 + 2 * m)))))


def mist_spawn(u):
    """a wraith has no grave either: cold ghost mist gathers on the spot and winds itself up into a turning column,
    the wraith condenses inside it from the hood down, the eyes kindle, and the mist unwinds and thins away
    (cfg 'mist': one dict a frame; the last frame is idle's first)"""
    c = u.cfg; out = []; P0, A0 = u.solve(base_pose(0)); cx = u.mid; G = u.G; H = c.get('height', 40); top = G - H
    for i, f in enumerate(c['mist']):
        if f is None: out.append(idle(u)[0]); break
        Bk, Fr = u.layer(), u.layer(); body = None; m = f.get('m', 0.0)
        if m > 0: mist_column(Bk, Fr, cx, G, H, m, i, f.get('wide', 1.0), f.get('rise', 1.0))
        if f.get('r') is not None:
            t = i / len(c['mist']); P = base_pose(t); P.update(flow=1.0, flick=1.0)
            P.update({k: v for k, v in f.items() if k not in ('m', 'r', 'keep', 'rise', 'wide')})
            P, A = u.solve(P); S, ctx = u.draw(P, A, tick=40 + i)
            for name, n in P.get('flares', ()): flare_at(S, u.at(P, A, name), n, c.get('glow', 'glow_soul'))
            body = reveal(S.render(**STYLE), f['r'], seed=31 + i, cx=cx + u.ox)
            if f.get('keep', 1) < 1: body = dissolve(body, f['keep'], seed=23 + i)
        out.append(stack(Bk.render(**STYLE), body if body else (None, None), Fr.render(**STYLE)))
    return out


def spawn(u):
    """the grave heaves and leaks soul light, and the spirit rises out of it: a dim, thin shape at first that gathers
    itself, brightens and floats up to where it hovers (the last frame is idle's first)"""
    c = u.cfg; out = []; cx = u.mid + c.get('grave_dx', 0); G = u.G; Gf = G + u.oy; W = c.get('grave_w', 12)
    glow = c.get('glow', 'glow_soul')
    for i, f in enumerate(c['rise']):
        if f is None: out.append(idle(u)[0]); break
        Bk, Fr = u.layer(), u.layer()
        mound(Bk, cx, G, f['h'], w=W, seed=60, front=False, open_=f['open'])
        body = None
        if f.get('root') is not None:
            t = i / len(c['rise']); P = base_pose(t); P.update(flow=1.0, flick=1.0)
            P.update({k: v for k, v in f.items() if k not in ('h', 'open', 'burst', 'keep', 'glowup')})
            P, A = u.solve(P); S, ctx = u.draw(P, A, tick=40 + i)
            for name, n in P.get('flares', ()): flare_at(S, u.at(P, A, name), n, glow)
            body = S.render(**STYLE)
            if f.get('keep', 1) < 1: body = dissolve(body, f['keep'], seed=23 + i)
            body = clip_below(body, Gf - 0.5)
        if f.get('glowup') is not None:                     # soul light pouring up out of the grave
            g = f['glowup']; rng = np.random.default_rng(90 + i)
            for _ in range(int(6 + 8 * g)):
                x = cx + rng.normal(0, W * 0.25); y = G - 1 - rng.uniform(0, 6 + 14 * g)
                Fr.pix([(x, y)], glow, int(rng.choice((2, 3, 4))))
        if i == 0:
            for (x0, x1) in ((-6, -2), (1, 5), (-1, 1)):
                Fr.stroke([(cx + x0, G - 1.5), (cx + (x0 + x1) / 2, G - 2.4), (cx + x1, G - 1.8)], 0.6, glow, 4, **FL)
            Fr.pix([(cx - 3, G - 6), (cx + 2, G - 8), (cx, G - 11)], glow, 3)
        if f.get('burst') is not None:
            clods(Fr, cx, G, f['burst'] + 0.6, seed=80)
            if f['burst'] == 0: Fr.stroke([(cx - 7, G - 2), (cx - 3, G - 4), (cx + 3, G - 4), (cx + 8, G - 2)], 0.8, glow, 4, **FL)
        Fm = u.layer(); mound(Fm, cx, G, f['h'], w=W, seed=60, front=True, open_=f['open'])
        mo = Fm.render(**STYLE)
        if f.get('fade'): mo = dither(mo, f['fade'])
        out.append(stack(Bk.render(**STYLE), body if body else (None, None), mo, Fr.render(**STYLE)))
    return out


def render(u):
    sp = air_spawn(u) if 'air' in u.cfg else mist_spawn(u) if 'mist' in u.cfg else spawn(u)
    return dict(idle=idle(u), walk=walk(u), attack=attack(u), death=death(u), spawn=sp)


if __name__ == '__main__':
    from scenes.anim_units_cfg import UNITS
    u = UNITS[sys.argv[1]](); R = render(u)
    print({k: len(v) for k, v in R.items()})
