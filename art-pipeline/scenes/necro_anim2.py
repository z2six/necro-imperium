"""The Hollow Hood's animations, second take ("just for fun"), using what Shingan's reference GIFs teach:

  - constant effects carry the idle: three small soul skulls orbit him, passing in front and behind;
  - he hovers in every state (the walk was already a glide), the cloak and hem ripple all the time;
  - smear frames: the cast's throw is one smeared arc of soul light;
  - the attack effect is bigger than the character: a giant spectral skull lunges out of his palm, jaws open;
  - floating detached parts react: the skulls are pulled into the hand to fuel the cast, knocked wide on a hit,
    fall and shatter on death, and burst out of the portal on spawn.

Built on scenes/necro_anim.py, which is not changed: each v1 frame (96x90) is drawn as before and composited into a
wider frame with the effects on layers behind and in front of it.

usage: python scenes/necro_anim2.py <out dir>   (see tools/necro_anim2_out.py for the sheets)"""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image
from pixel.drawn import Sprite, preview
from scenes.necro3 import PAL, FL, STYLE
from scenes.necro2d import skull
from scenes import necro_anim as A
A.STAFF_OVER_SLEEVE = True

BW, BH = 176, 136          # the new frame: room to the right for the cast and above for the soul leaving him
BX, BY = 12, 44            # where the v1 frame sits inside it
GLOW = dict(shade='grad', jag=0.15, line=False)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def fx():
    """an effects layer in the new frame's coordinates (the renderer pads 1 px, so draw at frame px - 1)"""
    return Sprite(BW - 2, BH - 2, PAL, light=(-0.35, -1.0))


def fp(rg, part, x, y):
    """a point of a part of the figure, in effects-layer coordinates"""
    X, Y = rg.post(*rg.at(part, x, y)); return X + BX, Y + BY


def foot():
    return A.FOOTX + BX, A.GROUND + BY


def stack(*layers):
    """composite (img, em, (dx, dy)) layers back to front; the emissive follows what is on top"""
    img = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); em = np.zeros((BH, BW, 3), np.uint8)
    for li, le, (dx, dy) in layers:
        if li is None: continue
        img.alpha_composite(li, (dx, dy))
        a = np.zeros((BH, BW), bool); e = np.zeros((BH, BW, 3), np.uint8)
        la = np.array(li)[..., 3] > 0; h, w = la.shape
        a[dy:dy + h, dx:dx + w] = la; e[dy:dy + h, dx:dx + w] = np.array(le.convert('RGB'))
        em[a] = e[a]
    return img, Image.fromarray(em)


def dither(img, em, keep):
    """keep a fraction of the pixels in an ordered-dither pattern (pixel-art transparency)"""
    a = np.array(img); e = np.array(em); h, w = a.shape[:2]
    m = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w] >= keep
    a[m] = 0; e[m] = 0
    return Image.fromarray(a), Image.fromarray(e)


def silhouette(img, col, keep, shift):
    """a dithered, single-colour copy of a frame's silhouette, moved by shift (an after-image)"""
    a = np.array(img); al = a[..., 3] > 0
    al = np.roll(al, shift, 1)
    if shift > 0: al[:, :shift] = False
    h, w = al.shape
    al &= np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w] < keep
    out = np.zeros_like(a); out[al] = list(col) + [255]
    return Image.fromarray(out), Image.fromarray(out[..., :3])


# ------------------------------------------------------------ the orbiting soul skulls
CYAN_D = (14, 148, 162)
CYAN_M = (40, 196, 206)


def trail(img, t, length=16, seed=0, top=0.35):
    """wind-streaks peeling off the back edge of the figure: per row, a cyan streak whose length flickers frame to
    frame, bright at the robe and thinning to dither at its tip; strongest low on the robe, absent above `top`"""
    a = np.array(img); al = a[..., 3] > 0; h, w = al.shape
    out = np.zeros_like(a)
    rows = np.where(al.any(1))[0]
    if not len(rows): return Image.fromarray(out), Image.fromarray(out[..., :3])
    y0, y1 = rows[0], rows[-1]
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 6.283, h); fr = rng.uniform(0.6, 1.4, h)
    for y in rows:
        v = (y - y0) / max(1, y1 - y0)
        if v < top: continue
        on = 0.5 + 0.5 * math.sin(ph[y] + 2 * math.pi * fr[y] * t)
        if on < 0.45: continue
        Ly = length * (0.25 + 0.75 * ((v - top) / (1 - top)) ** 0.7) * (0.5 + 0.5 * on)
        x0 = np.where(al[y])[0][0]
        for d in range(1, int(Ly) + 1):
            x = x0 - d
            if x < 0: break
            u = d / Ly
            if u > 0.55 and BAYER[y % 4, x % 4] > (1 - u) * 1.4: continue
            out[y, x] = list(CYAN_M if u < 0.3 else CYAN_D) + [255]
    return Image.fromarray(out), Image.fromarray(out[..., :3])


def orbit_pos(rg, t, i, n=3, rx=21, ry=4.5, spin=1 / 3, lift=0.0):
    cx, cy = fp(rg, 'root', 39, 50)
    th = 2 * math.pi * (spin * t + i / n)
    return cx + rx * math.cos(th), cy + ry * math.sin(th) - lift * math.sin(th * 0.5) ** 2, math.sin(th), th


def soul_skull(S, p, front, trail_dir=None, glow=1.0, size=6):
    """one small orbiting skull wrapped in soul fire: a cyan aura, bone, two eye sparks, a flame trail behind it"""
    x, y = p
    if trail_dir is not None:
        dx, dy = trail_dir; n = math.hypot(dx, dy) or 1; dx, dy = dx / n, dy / n
        S.stroke([(x, y), (x - dx * 4, y - dy * 4 - 0.5), (x - dx * 8, y - dy * 8 - 1)], [4.5, 2.6, 0.8], 'glow_soul', 3 if front else 2,
                 gdir=(dx, dy), grange=(1, 3) if front else (1, 2), **GLOW)
    S.ellipse((x, y), 4, 3.8, 'glow_soul', 3 if front else 2, gdir=(0, -1), grange=(2, 3) if front else (1, 2), **GLOW)
    skull(S, (x, y), size, r='bone', tone=4 if front else 3)
    if glow > 0: S.pix([(x - 1, y), (x + 1, y)], 'glow_soul', 5 if front else 3, outline=False)


def orbit(rg, t, n=3, rx=21, ry=4.5, spin=1 / 3, pull=0.0, target=None, scale=None, lift=0.0, offset=(0, 0)):
    """the skulls on their ring around his chest; pull (0-1) draws them toward target. Returns (back, front) layers"""
    B, F = fx(), fx()
    for i in range(n):
        x, y, s, th = orbit_pos(rg, t, i, n, rx, ry, spin, lift)
        x += offset[0]; y += offset[1]
        if pull and target is not None:
            x, y = x + (target[0] - x) * pull, y + (target[1] - y) * pull
        if pull >= 0.98: continue
        front = s > 0
        d = (-math.sin(th), math.cos(th) * ry / rx)                 # direction of travel on the ring
        if pull and target is not None: d = (target[0] - x, target[1] - y)
        soul_skull(F if front else B, (x, y), front, trail_dir=d)
    return B.render(**STYLE), F.render(**STYLE)


# ------------------------------------------------------------ the giant spectral skull of the cast
def spirit_skull(S, c, s, jaw=0.0, seed=0):
    """a big skull of soul light in profile facing right, s px tall, jaw opening 0-1, a flame mane streaming back"""
    x, y = c; rng = np.random.default_rng(seed)
    for k in range(5):                                                       # mane
        oy = (k - 2) * s * 0.13; L = s * (0.55 + 0.25 * rng.random())
        S.poly([(x - s * 0.18, y - s * 0.2 + oy), (x - s * 0.35 - L * 0.5, y - s * 0.28 + oy * 1.3 + rng.normal(0, 1)),
                (x - s * 0.3 - L, y - s * 0.12 + oy * 1.6), (x - s * 0.3 - L * 0.55, y - s * 0.05 + oy * 1.2), (x - s * 0.2, y + oy * 0.4)],
               'glow_soul', 3, gdir=(1, 0), grange=(1, 3), seed=seed + k, **GLOW)
    S.ellipse((x - s * 0.04, y - s * 0.16), s * 0.42, s * 0.36, 'glow_soul', 4, gdir=(0.4, -1), grange=(2, 4), seed=seed + 7, **GLOW)
    S.poly([(x - s * 0.2, y + s * 0.02), (x + s * 0.3, y - s * 0.06), (x + s * 0.46, y + s * 0.08), (x + s * 0.42, y + s * 0.22),
            (x + s * 0.05, y + s * 0.26), (x - s * 0.22, y + s * 0.18)], 'glow_soul', 3, gdir=(0.3, -1), grange=(2, 4), seed=seed + 8, **GLOW)
    hx, hy = x - s * 0.12, y + s * 0.2; a = jaw * 0.55                      # the jaw swings down about the hinge
    rot = lambda px, py: (hx + (px - hx) * math.cos(a) - (py - hy) * math.sin(a), hy + (px - hx) * math.sin(a) + (py - hy) * math.cos(a))
    jaw_pts = [rot(px, py) for px, py in [(x - s * 0.16, y + s * 0.22), (x + s * 0.36, y + s * 0.26), (x + s * 0.34, y + s * 0.37),
                                          (x + s * 0.02, y + s * 0.44), (x - s * 0.15, y + s * 0.36)]]
    if jaw > 0.05:
        S.poly([(x - s * 0.1, y + s * 0.2), (x + s * 0.4, y + s * 0.22), jaw_pts[2], jaw_pts[3]], 'void', 1, **FL)
    S.poly(jaw_pts, 'glow_soul', 3, gdir=(0, -1), grange=(2, 4), seed=seed + 9, **GLOW)
    tw = max(1.0, s * 0.035); th = max(1.5, s * 0.07)
    for k in range(5):                                                       # fangs: upper row down, lower row up
        tx = x - s * 0.04 + k * s * 0.095; ty = y + s * (0.2 + 0.004 * k)
        S.poly([(tx - tw, ty - 0.5), (tx + tw, ty - 0.5), (tx + 0.3, ty + th)], 'glow_soul', 5, **FL)
        if jaw > 0.05 and k < 4:
            bx = tx + s * 0.03; by = y + s * 0.26
            S.poly([rot(bx - tw, by + 0.5), rot(bx + tw, by + 0.5), rot(bx, by - th * 0.8)], 'glow_soul', 5, **FL)
    for (ex, ey, r) in ((x + s * 0.12, y - s * 0.07, s * 0.11), (x + s * 0.33, y - s * 0.06, s * 0.06)):
        S.ellipse((ex, ey), r * 1.1, r, 'void', 0, **FL)
        S.poly([(ex - r * 1.5, ey - r * 1.6), (ex + r * 1.5, ey - r * 1.6), (ex + r * 1.5, ey - r * 0.05),
                (ex - r * 1.5, ey - r * 0.85)], 'glow_soul', 4, **FL)                # a heavy brow slanting down to the front
        pr = max(0.6, r * 0.32)
        S.ellipse((ex + r * 0.25, ey + r * 0.2), pr, pr, 'glow_soul', 5, **FL)       # the burning pupil
    S.poly([(x + s * 0.36, y + s * 0.06), (x + s * 0.42, y + s * 0.12), (x + s * 0.35, y + s * 0.15)], 'void', 1, **FL)


def held_skull(S, c, jaw=0, t=0.0, mane_k=1.0, up=False):
    """the projectile's skull (scenes/necro_skull_projectile.py) drawn into a frame, centred on c; up=True streams
    the mane downward-back, as it forms over the raised palm"""
    from scenes import necro_skull_projectile as P
    x, y = c
    if mane_k > 0: P.mane(S, (x - 6, y), t, seed=11, k=mane_k)
    P.skull_tpl(S, (x - P.SW // 2, y - 6), jaw)


def smear(S, pts, w0=1.5, w1=5.5):
    """a smear frame: the hand's path as one arc of soul light, brightest at the leading end"""
    n = len(pts); ws = [w0 + (w1 - w0) * (k / (n - 1)) ** 1.5 for k in range(n)]
    d = (pts[-1][0] - pts[0][0], pts[-1][1] - pts[0][1])
    S.stroke(pts, ws, 'glow_soul', 3, gdir=d, grange=(1, 5), **GLOW)
    for k in range(1, n - 1, 2):
        x, y = pts[k]; S.pix([(x, y)], 'glow_soul', 5)


def converge(S, target, t, n=14, r0=22, seed=0):
    """soul motes streaking in toward the palm"""
    rng = np.random.default_rng(seed)
    for k in range(n):
        a = rng.uniform(0, 2 * math.pi); r = r0 * (1 - ((t + rng.random()) % 1) * 0.8)
        x, y = target[0] + math.cos(a) * r, target[1] + math.sin(a) * r * 0.8
        L = 2 + r * 0.12
        S.stroke([(x, y), (x - math.cos(a) * L, y - math.sin(a) * L * 0.8)], [1.2, 0.5], 'glow_soul', 4, **FL)


def ring(S, c, rx, ry, tone=4, w=1.0, gap=None):
    pts = [(c[0] + rx * math.cos(a), c[1] + ry * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)]
    S.stroke(pts, w, 'glow_soul', tone, **FL)


def sparks(S, c, n, spread, seed, tones=(2, 3, 4), up=0.0):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        a = rng.uniform(0, 2 * math.pi); d = rng.uniform(0.3, 1) * spread
        S.pix([(c[0] + math.cos(a) * d, c[1] + math.sin(a) * d * 0.8 - up * rng.random())], 'glow_soul', int(rng.choice(tones)), outline=False)


def hover_mist(S, t, k=1.0, seed=0):
    """soul mist on the ground under him while he hovers"""
    fx_, fy = foot(); rng = np.random.default_rng(seed)
    for _ in range(int(10 * k)):
        x = fx_ + rng.uniform(-14, 14); y = fy + rng.uniform(-1.5, 1.5)
        x += 2 * math.sin(2 * math.pi * (t + rng.random()))
        S.pix([(x, y)], 'glow_soul', int(rng.integers(1, 3)), outline=False)


def v1(P):
    img, em = A.frame(P); return img, em, (BX, BY)


def L(layer, off=(0, 0)):
    return layer[0], layer[1], off


def s(x): return math.sin(2 * math.pi * x)


# ------------------------------------------------------------ states
def idle(n=8):
    """hovering a couple of pixels up, bobbing; the cloak and hem ripple; three soul skulls orbit (a third of a turn
    per loop, so the loop is seamless); the palm flame flickers"""
    out = []
    for i in range(n):
        t = i / n
        P = A.pose(t=t, by=-2.5 - 1.0 * (1 + s(t)) / 2, breath=1 if i in (3, 4, 5) else 0, cloak=0.9 * s(t), robe=0.5 * s(t - 0.1),
                   wave=0.9, wph=2 * math.pi * t, fl=1.0 + 0.15 * s(2 * t), fseed=141 + i, crystal=0.8 * s(t + 0.25),
                   eyes=4 if i == 6 else 5, head=0.02 * s(t), gem=4 if i % 3 else 5, mist=0.4)
        rg = A.Rig(P); ob, of = orbit(rg, t)
        M = fx(); hover_mist(M, t, seed=5)
        out.append(stack(L(M.render(**STYLE)), L(ob), v1(P), L(of)))
    return out


def walk(n=8):
    """the glide, with two dithered after-images trailing behind and the skulls' ring streaming back"""
    out = []
    W = A.walk(n)
    for i, P in enumerate(W):
        t = i / n; rg = A.Rig(P)
        img, em, off = v1(P)
        g1 = silhouette(img, CYAN_D, 0.18, -5); g2 = trail(img, t, 15, seed=7)
        ob, of = orbit(rg, t, rx=19, ry=4, offset=(-5, 1), spin=1 / 3)
        out.append(stack((g2[0], g2[1], off), (g1[0], g1[1], off), L(ob), (img, em, off), L(of)))
    return out


GATHER = dict(fa1=-1.45, fa2=-0.15)
PUSH = dict(fa1=-0.98, fa2=0.95)


def palm(rg):
    return fp(rg, 'fore', 60.3, 28.5)


def cast_poses():
    return [A.pose(t=0.0, lean=-0.04, by=-2.5, fa1=-0.85, fa2=-0.35, fl=1.3, fseed=170, cloak=0.8, gem=5, head=-0.03, wave=0.9, wph=0.3),
         A.pose(t=0.1, lean=-0.05, by=-3, fl=1.7, fseed=171, cloak=1.4, gem=5, crystal=1.0, head=-0.06, eyes=6, wave=1.0, wph=0.9, **GATHER),
         A.pose(t=0.2, lean=-0.06, by=-3.5, fl=2.1, fseed=172, cloak=1.6, gem=5, crystal=1.2, head=-0.07, eyes=6, wave=1.1, wph=1.5,
                fa1=-1.5, fa2=-0.1),
         A.pose(t=0.3, lean=0.02, by=-3, fa1=-1.2, fa2=0.5, hand='push', fl=0, cloak=-0.8, robe=-0.6, gem=5, crystal=0.2, eyes=6, wave=1.4, wph=2.1),
         A.pose(t=0.4, lean=0.07, by=-2.5, hand='push', fl=0, cloak=-2.6, robe=-1.6, gem=5, crystal=-1.0, head=0.05, eyes=6, wave=1.6,
                wph=2.7, **PUSH),
         A.pose(t=0.5, lean=0.06, by=-2.5, hand='push', fl=0, cloak=-2.2, robe=-1.3, gem=5, crystal=-1.3, head=0.05, eyes=6, wave=1.4,
                wph=3.3, fa1=-0.96, fa2=0.9),
         A.pose(t=0.6, lean=0.04, by=-2.5, hand='push', fl=0, cloak=-1.6, robe=-0.9, gem=4, crystal=-1.2, head=0.04, wave=1.2, wph=3.9,
                fa1=-0.9, fa2=0.8),
         A.pose(t=0.7, lean=0.02, by=-2.5, hand='push', fl=0, cloak=-0.9, robe=-0.5, gem=4, crystal=-0.8, wave=1.0, wph=4.5, fa1=-0.7, fa2=0.6),
         A.pose(t=0.8, lean=0.01, by=-2.5, hand='palm', fl=0.6, fseed=178, cloak=-0.4, robe=-0.2, crystal=-0.4, wave=0.9, wph=5.1,
                fa1=-0.4, fa2=0.35),
         A.pose(t=0.9, by=-2.5, hand='palm', fl=0.9, fseed=179, cloak=0.2, crystal=0.1, wave=0.9, wph=5.7, fa1=-0.1, fa2=0.05)]


def cast():
    """10 frames: anticipation, the skulls pulled into the palm, the flame swells, a smeared throw, the giant
    spectral skull lunges out (hit on frame 4), crosses the lane, bursts into shards; the skulls re-form"""
    P = cast_poses()
    out = []
    for i, p in enumerate(P):
        rg = A.Rig(p); B, F = fx(), fx(); hand = palm(rg)
        ob = of = None
        if i == 0: ob, of = orbit(rg, 0.0, spin=1.0)
        elif i == 1: ob, of = orbit(rg, 0.12, spin=1.0, pull=0.55, target=hand); converge(F, hand, 0.0, seed=180)
        elif i == 2:                                                   # the skulls fuse into the projectile over the palm
            converge(F, hand, 0.5, n=10, r0=14, seed=181); ring(F, hand, 6, 5, tone=3, w=0.8)
            held_skull(F, (hand[0] + 1, hand[1] - 10), jaw=0, t=0.3, mane_k=0.35, up=True)
        elif i == 3:                                                   # the throw: a smear, the skull at its leading end
            a = A.Rig(dict(p, **GATHER)); b = A.Rig(dict(p, **PUSH))
            pts = []
            for u in np.linspace(0, 1, 9):
                q = dict(p); q['fa1'] = GATHER['fa1'] + (PUSH['fa1'] - GATHER['fa1']) * u; q['fa2'] = GATHER['fa2'] + (PUSH['fa2'] - GATHER['fa2']) * u
                pts.append(palm(A.Rig(q)))
            smear(F, pts, w0=1.0, w1=4.5)
            for k in (-4, 0, 4): F.stroke([(hand[0] - 10, hand[1] + k), (hand[0] - 3, hand[1] + k * 0.6)], 0.6, 'glow_soul', 3, **FL)
            held_skull(F, (hand[0] + 3, hand[1] - 2), jaw=1, t=0.5, mane_k=0.6)
        elif i == 4:                                                   # release (hit): the projectile leaves the palm here
            ring(F, (hand[0] + 3, hand[1]), 4, 6, tone=5, w=1.0)
            for k in range(5): F.stroke([(hand[0] + 2, hand[1] - 6 + k * 3), (hand[0] - 8 - k % 2 * 4, hand[1] - 6 + k * 3)], 0.7, 'glow_soul', 4, **FL)
            sparks(F, (hand[0] + 3, hand[1]), 8, 6, 184, tones=(3, 4, 5))
        elif i == 5:
            ring(F, (hand[0] + 4, hand[1]), 6, 8, tone=3, w=0.8)
            sparks(F, (hand[0] + 4, hand[1]), 8, 9, 186, tones=(2, 3, 4))
        elif i == 6:
            sparks(F, (hand[0] + 4, hand[1] - 1), 6, 11, 188, tones=(1, 2, 3), up=3)
        elif i == 7:
            sparks(F, (hand[0] + 3, hand[1] - 3), 3, 12, 189, tones=(1, 2), up=5)
        elif i == 8:
            ob, of = orbit(rg, 0.85, spin=1.0, pull=0.6, target=hand)
        else:
            ob, of = orbit(rg, 1.0, spin=1.0, pull=0.15, target=hand)
        out.append(stack(L(B.render(**STYLE)), L(ob) if ob else (None, None, (0, 0)), v1(p), L(of) if of else (None, None, (0, 0)),
                         L(F.render(**STYLE))))
    return out


def hurt():
    """v1's spectral hit, plus a white impact star on the chest and the skulls knocked wide of their ring"""
    frames = A.hurt_frames() + [A.frame(A.pose(t=0.9, by=-2.5, fl=1.0, cloak=0.2, wave=0.9))]
    poses = [A.pose(**h[0]) for h in A.HURT] + [A.pose(t=0.9, by=-2.5)]
    rx = [30, 33, 29, 24, 21]; out = []
    for i, ((img, em), p) in enumerate(zip(frames, poses)):
        rg = A.Rig(p); ob, of = orbit(rg, 0.1 + i * 0.07, rx=rx[i], ry=6 + (rx[i] - 21) * 0.3, spin=1.0, offset=(-(rx[i] - 21) * 0.4, -2))
        F = fx()
        if i == 0:
            c = fp(rg, 'upper', 41, 28)
            for a in range(8):
                ang = a * math.pi / 4; L_ = 9 if a % 2 == 0 else 5
                F.stroke([c, (c[0] + math.cos(ang) * L_, c[1] + math.sin(ang) * L_)], [1.8, 0.4], 'glow_soul', 5, **FL)
            F.ellipse(c, 2.5, 2.5, 'glow_soul', 5, **FL)
        out.append(stack(L(ob), (img, em, (BX, BY)), L(of), L(F.render(**STYLE))))
    return out


class RigB(A.Rig):
    """the v1 rig, drawing straight into a take-2 effects layer"""
    def post(self, x, y, part=None):
        X, Y = super().post(x, y, part); return X + BX, Y + BY


def soul_release(S, c, k, seed=0, top=6):
    """the binding energy leaving the body: three bands of soul light twist out of his chest in a rising spiral,
    tear loose at the bottom and thin out as they climb (k 0-1); nothing rises above y=top"""
    rng = np.random.default_rng(seed); x0, y0 = c; span = y0 - top
    head = span * (0.3 + 0.7 * k); tail = span * max(0.0, (k - 0.3) / 0.7) * 0.8
    if k < 0.95:                                                        # a flame-shaped pillar of soul light
        n = 14; lt, rt = [], []
        for m in range(n):
            u = m / (n - 1); h = tail + (head - tail) * u
            w = (9 - 4 * k) * math.sin(math.pi * min(1.0, u * 1.25)) ** 0.7 * (1 - u) ** 0.35 + 0.5
            wv = 1.6 * math.sin(h * 0.25 + k * 5)
            lt.append((x0 - w + wv, y0 - h)); rt.append((x0 + w + wv * 0.6, y0 - h))
        S.poly(lt + rt[::-1], 'glow_soul', 3, gdir=(0, 1), grange=(2, 4), seed=seed + 1, **GLOW)
    for j in range(3):
        ph = j * 2 * math.pi / 3
        n = 12; pts = []; ws = []
        for m in range(n):
            u = m / (n - 1); h = tail + (head - tail) * u
            r = 4 + 10 * (h / span)                                      # the spiral widens as it climbs
            pts.append((x0 + r * math.sin(ph + h * 0.13 - k * 3), y0 - h))
            front = math.cos(ph + h * 0.13 - k * 3) > 0
            ws.append((3.4 if front else 2.2) * (1 - 0.4 * k) * (0.4 + 0.6 * math.sin(math.pi * u) ** 0.6) + 0.3)
        S.stroke(pts, ws, 'glow_soul', 4, **FL)
        S.stroke(pts[1:-1], [max(0.6, w * 0.45) for w in ws[1:-1]], 'glow_soul', 5, **FL)
    S.ellipse((x0, y0 - 1), 3.5 * (1 - k) + 1, 3 * (1 - k) + 1, 'glow_soul', 4, **FL)   # the wound of light at his chest
    for m in range(int(14 * (1 - 0.4 * k))):                            # motes shed along the way
        h = rng.uniform(2, span * (0.3 + 0.7 * k))
        S.pix([(x0 + rng.normal(0, 4 + 6 * h / span), y0 - h)], 'glow_soul', int(rng.choice((2, 3, 4))), outline=False)


def heap(S, D, seed=0):
    """the robes piling up where he stood, growing as the body above drops into them (D px dropped)"""
    fx_, fy = foot(); fx_ -= 1; fy -= 1
    hh = min(12.0, 2.5 + D * 0.27); hw = 19 + D * 0.22
    rng = np.random.default_rng(seed)
    top = []
    for m in range(9):                                                  # a lumpy top edge: folds of cloth
        u = m / 8; x = fx_ - hw + 2 * hw * u
        y = fy - hh * (0.55 + 0.45 * math.sin(math.pi * u) ** 0.7) + rng.normal(0, 0.9) + (1.5 if m % 2 else 0)
        top.append((x, y))
    pts = [(fx_ - hw - 3, fy + 0.5)] + top + [(fx_ + hw + 3, fy + 0.5)]
    S.poly(pts, 'cloth', 2, **A.CL, **A.T(A.folds(5, 0.85, seed=seed + 1), A.patches('slate', 4, 1.0, seed=seed + 2)))
    for m in range(2, 7, 2):                                            # purple robe showing in the folds
        x, y = top[m]
        S.poly([(x - 2.5, y + 2), (x + 2.5, y + 1.5), (x + 3.5, fy - 0.5), (x - 3, fy)], 'plum', 2, **A.CL)
    for m in range(1, 8, 2):                                            # fold shadows running down the pile
        x, y = top[m]
        S.stroke([(x, y + 1), (x + rng.normal(0, 1.5), fy - 0.5)], 0.8, 'cloth', 1, **FL)
    if D > 8:                                                           # tattered ends spilling out on the ground
        for sx in (-1, 1):
            L = 4 + D * 0.12
            S.poly([(fx_ + sx * hw, fy - 2.5), (fx_ + sx * (hw + L), fy - 0.5), (fx_ + sx * (hw + L * 0.6), fy + 0.5), (fx_ + sx * (hw - 2), fy + 0.5)],
                   'cloth', 2, **A.CL)
    return fy - hh


def death():
    """the binding soul tears out of him as ribbons of light; then there is nothing inside the robes: the hood,
    armour and arms drop straight down as one (accelerating), the cloth piles up under them, the staff topples
    forward and lands across the pile; the skulls fall and shatter (hold the last frame)"""
    # per frame: drop (px), forward tilt, hood nod, staff fall angle, soul k
    PL = [dict(t=0.0, lean=-0.10, head=-0.18, fa1=-1.3, fa2=-0.6, hand='open', fl=0, cloak=2.4, robe=1.2, eyes=6, gem=5, crystal=2.0),
          dict(t=0.1, lean=-0.07, head=-0.12, fa1=-1.0, fa2=-0.5, hand='open', fl=0, st=-0.1, cloak=1.8, robe=0.9, eyes=6, gem=5, crystal=1.4),
          dict(t=0.2, lean=-0.02, head=0.05, fa1=0.2, fa2=0.3, na1=0.15, hand='open', fl=0, cloak=0.6, robe=0.3, eyes=2, gem=1, crystal=-0.4,
               drop=2, stfall=0.12),
          dict(t=0.3, head=0.15, fa1=0.5, fa2=0.45, na1=0.3, hand='open', fl=0, cloak=-0.6, robe=-0.3, eyes=0, gem=0, crystal=-1.0,
               drop=9, tilt=0.04, stfall=0.42),
          dict(t=0.4, head=0.25, fa1=0.65, fa2=0.5, na1=0.4, hand='open', fl=0, cloak=-1.2, robe=-0.6, eyes=0, gem=0, crystal=-0.6,
               drop=20, tilt=0.08, stfall=0.9),
          dict(t=0.5, head=0.35, fa1=0.75, fa2=0.5, na1=0.5, hand='open', fl=0, cloak=-1.6, robe=-0.8, eyes=0, gem=0,
               drop=32, tilt=0.11, stfall=1.36),
          dict(t=0.6, head=0.5, hx=0.5, fa1=0.8, fa2=0.55, na1=0.55, hand='open', fl=0, cloak=-1.0, robe=-0.5, eyes=0, gem=0,
               drop=40, tilt=0.13, stfall=1.5),
          dict(t=0.7, head=0.46, hx=0.5, fa1=0.8, fa2=0.55, na1=0.55, hand='open', fl=0, cloak=-0.6, robe=-0.3, eyes=0, gem=0,
               drop=39, tilt=0.12, stfall=1.53)]
    SOUL = [None, 0.2, 0.5, 0.78, 1.0, None, None, None]
    out = []
    for i, kw in enumerate(PL):
        p = A.pose(mist=0, **kw); rg = A.Rig(p); B, F = fx(), fx(); fx_, fy = foot()
        layers = [L(B.render(**STYLE))]
        if i == 0:
            ob, of = orbit(rg, 0.2, spin=1.0, rx=26, ry=7, lift=6); layers.append(L(ob))
        # the body: no staff once it is dropped (it is drawn on its own, in front of the pile)
        body = v1(dict(p, staff=0) if p['stfall'] is not None else p)
        if p['drop'] > 0:
            Hp = fx(); ht = heap(Hp, p['drop'], seed=230)
            a = np.array(body[0]); e = np.array(body[1]); cut = int(round(ht + 4 + (p['drop'] > 25) * 2)) - BY
            a[max(0, cut):] = 0; e[max(0, cut):] = 0
            body = (Image.fromarray(a), Image.fromarray(e), body[2])
            layers += [body, L(Hp.render(**STYLE))]
        else:
            layers.append(body)
        if i == 0: layers.append(L(of))
        if p['stfall'] is not None:
            Sx = fx(); A.draw_staff(Sx, RigB(p), p); layers.append(L(Sx.render(**STYLE)))
        k = SOUL[i]
        if i == 0:                                                      # the blow cracks the gem: rays of light
            g = fp(rg, 'upper', 39, 27.5)
            for a_ in np.linspace(0, 2 * math.pi, 9)[:-1]:
                F.stroke([(g[0] + 3 * math.cos(a_), g[1] + 3 * math.sin(a_)), (g[0] + 8 * math.cos(a_), g[1] + 8 * math.sin(a_))], [1.0, 0.4],
                         'glow_soul', 5, **FL)
        if k is not None:
            T = fx(); soul_release(T, fp(rg, 'upper', 39, 26), k, seed=240)
            if k < 0.6:                                                 # light seeping up out of the whole robe too
                rr = np.random.default_rng(245 + i)
                for _ in range(12):
                    x, y = fx_ + rr.uniform(-13, 13), fy - rr.uniform(6, 46); Lh = rr.uniform(3, 7) * (1 + k)
                    T.stroke([(x, y), (x + rr.normal(0, 0.6), y - Lh)], [1.1, 0.4], 'glow_soul', int(rr.choice((3, 4))), **FL)
            ti, te = T.render(**STYLE)
            if k > 0.6: ti, te = dither(ti, te, 1.0 - (k - 0.6) * 1.7)
            layers.append((ti, te, (0, 0)))
        if i == 6:                                                      # the landing kicks up dust and the last motes
            for sx in (-1, 1):
                sparks(F, (fx_ + sx * 24, fy - 3), 7, 6, 250 + sx, tones=(1, 2, 3), up=3)
        if i >= 1:                                                      # the orbit skulls: falling, then shattered
            for kk in range(3):
                x0 = fx_ - 22 + kk * 20
                if i <= 2:
                    soul_skull(F, (x0 + i * 2, fy - 40 + i * 16 + kk * 2), True, trail_dir=(0, 1))
                elif i == 3:
                    skull(F, (x0 + 6, fy - 2), 5, r='bone', tone=3); sparks(F, (x0 + 6, fy - 2), 8, 6, 200 + kk, up=4)
                elif i <= 5:
                    F.pix([(x0 + 4, fy - 0.5), (x0 + 7, fy), (x0 + 9, fy - 0.5)], 'bone', 2)
                    sparks(F, (x0 + 6, fy - 6 - i * 2), 4, 5, 210 + kk, tones=(1, 2))
                else:
                    F.pix([(x0 + 5, fy), (x0 + 8, fy)], 'bone', 1)
        layers.append(L(F.render(**STYLE)))
        out.append(stack(*layers))
    return out


def idle_pose(i, n=8):
    t = i / n
    return A.pose(t=t, by=-2.5 - 1.0 * (1 + s(t)) / 2, breath=1 if i in (3, 4, 5) else 0, cloak=0.9 * s(t), robe=0.5 * s(t - 0.1),
                  wave=0.9, wph=2 * math.pi * t, fl=1.0 + 0.15 * s(2 * t), fseed=141 + i, crystal=0.8 * s(t + 0.25),
                  eyes=4 if i == 6 else 5, head=0.02 * s(t), gem=4 if i % 3 else 5, mist=0.4)


def spawn():
    """v1's portal rise; when he stands a shockwave ring runs out along the ground, the three skulls burst out of
    the portal and swing up along smooth arcs into exactly the places they hold on the first idle frame, and he
    lifts off into his hover, so spawn runs straight into idle"""
    V = A.spawn(); out = []
    rg0 = A.Rig(idle_pose(0))
    fx_, fy = foot()
    starts = [(fx_ - 6 + k * 6, fy - 6 - k * 2) for k in range(3)]
    ends = [orbit_pos(rg0, 0.0, k) for k in range(3)]
    U = {7: 0.28, 8: 0.6, 9: 0.88}
    LIFT = {8: -1, 9: -2}
    for i, (img, em) in enumerate(V):
        B, F = fx(), fx()
        if i == 7:
            ring(F, (fx_, fy), 26, 4.5, tone=4, w=1.2); ring(B, (fx_, fy), 20, 3.5, tone=2, w=0.8)
        elif i == 8:
            ring(F, (fx_, fy), 36, 6, tone=2, w=1.0)
        if i in U:
            u = U[i]; e = 1 - (1 - u) ** 2                                  # ease out: fast out of the portal, settling in
            for k in range(3):
                (x0, y0), (x1, y1, sn, th) = starts[k], ends[k]
                arc = -10 * math.sin(math.pi * min(1.0, e * 1.1))           # they swing up, then drop onto the ring
                x, y = x0 + (x1 - x0) * e, y0 + (y1 - y0) * e + arc
                u2 = min(1.0, u + 0.08); e2 = 1 - (1 - u2) ** 2
                xn = x0 + (x1 - x0) * e2; yn = y0 + (y1 - y0) * e2 - 10 * math.sin(math.pi * min(1.0, e2 * 1.1))
                front = sn > 0 or u < 0.5
                soul_skull(F if front else B, (x, y), front, trail_dir=(xn - x, yn - y))
        out.append(stack(L(B.render(**STYLE)), (img, em, (BX, BY + LIFT.get(i, 0))), L(F.render(**STYLE))))
    return out


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for name, fn in (('idle', idle), ('walk', walk), ('cast', cast), ('hurt', hurt), ('death', death), ('spawn', spawn)):
        fr = fn()
        A.sheet_preview([f[0] for f in fr], k=3).save(f'{out}/{name}.png'); print(name, len(fr), fr[0][0].size)
