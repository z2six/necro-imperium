"""The living's beasts: the tracker wolf (Frostgrave Pass) and the war hound (Ashen Hamlet), two options each.

Drawn facing right in profile, flipped to face left at the end, in the living's palette, with the four-legged chains
of scenes/anim_quad.py (qc: the legs hf, hn, ff, fn as hip..toe and shoulder..paw, the neck, the head's centre; carry:
'body', 'rear', 'front', 'head' and the legs' ends), so they animate on the same rig as the ghouls.
usage: python scenes/living_designs_beasts.py <out dir> [wolf|hound ...]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scenes.living import *
from scenes.living import _dir, LPAL
from scenes.undead import qc, FLS
from scenes.living_designs_grey import fill_notches
import scenes.undead as UD

FUR = dict(FLS)


def at(c, ang, p):
    """a point given in the head's own frame (x along the muzzle), placed at c turned by ang"""
    ca, sa = math.cos(ang), math.sin(ang); return (c[0] + p[0] * ca - p[1] * sa, c[1] + p[0] * sa + p[1] * ca)


def fur(S, pts, r, tone, seed=0, strands=True):
    """a furred shape: soft shading and a few strands of texture"""
    tex = [dict(kind='folds', sx=1, sy=2, thr=0.78, seed=seed)] if strands else None
    return S.poly(pts, r, tone, seed=seed, **FUR, **({'tex': tex} if tex else {}))


def leg(S, name, pts, w, r, tone, paw, seed=0):
    """a leg along its chain (posed when animated), a paw at its end on the leg-end carrier"""
    p = qc(S, name, pts); S.stroke(p, w, r, tone, seed=seed, **FUR)
    UD.carry(S, name); x, y = pts[-1]
    S.poly([(x - 1.4, y - 1.2), (x + 2.2, y - 1.0), (x + 2.6, y + 0.4), (x - 1.4, y + 0.4)], r, tone - 1, **FL)
    if paw: S.pix([(x + 2.4, y), (x + 1.4, y + 0.2)], 'bone', 2)                                     # claws
    UD.uncarry(S)
    return p


def wolf_head(S, c, ang, r, tone, jaw=0.0, snarl=False, ear=1.0, eye='gold', seed=0, crop=False, broad=1.0, k=1.3):
    """a canine head in profile: skull, a long muzzle (broad: >1 for a mastiff's short heavy one), a pointed ear (crop:
    a cropped stub), the eye, the nose; jaw opens it (teeth), snarl wrinkles the muzzle and bares the fangs"""
    L = 7.0 / broad; P = lambda *q: [at(c, ang, (p[0] * k, p[1] * k)) for p in q]
    if not crop: fur(S, P((-3.0, -2.0), (-2.2, -2.4 - 4.0 * ear), (0.2, -2.6)), r, tone - 1, seed=seed, strands=False)
    else: fur(S, P((-2.6, -2.2), (-2.0, -4.4), (-0.2, -2.6)), r, tone - 1, seed=seed, strands=False)
    jd = jaw * 2.2
    fur(S, P((-3.4, 1.8), (-1.0, 2.6 + jd * 0.4), (L - 1.0, 1.8 + jd), (L, 1.0 + jd), (2.0, 0.8 + jd * 0.3)), r, tone - 1, seed=seed + 1, strands=False)  # lower jaw
    if jaw > 0.2:
        S.poly(P((0.5, 0.8), (L - 0.8, 0.4), (L - 0.8, 1.0 + jd), (0.5, 1.4 + jd * 0.4)), 'blood', 1, **FL)                  # the mouth
        S.pix(P((L - 1.4, 0.8), (L - 1.6, 0.4 + jd), (L - 3.2, 1.0), (L - 3.4, 0.6 + jd * 0.9)), 'bone', 5)                  # fangs
    fur(S, P((-3.6, -0.6), (-2.2, -2.8), (0.6, -3.0), (2.6, -1.6 * broad), (L, -0.6 * broad), (L + 0.4, 0.6), (L - 0.4, 1.2),
             (1.0, 1.2), (-2.6, 2.0)), r, tone, seed=seed + 2)                                                                 # skull and muzzle
    S.ellipse(P((L, -0.1))[0], 0.9 * k, 0.8 * k, 'void', 1, **FL)                                                                # the nose
    if snarl:
        for k in range(3): S.stroke(P((L - 2.4 - k * 1.2, -1.2), (L - 2.0 - k * 1.2, -0.2)), 0.5, r, tone - 2, **FL)            # wrinkles
        S.pix(P((L - 1.4, 1.0), (L - 3.0, 1.2)), 'bone', 5)
    eye = UD.opt('eye', eye)
    if eye == 'glow_soul': S.pix_pair(P((0.6, -1.4))[0], eye, 4)                                                         # a raised eye: two soul pixels side by side
    elif eye: S.pix(P((0.6, -1.4)), eye, 4); S.pix(P((1.2, -1.4)), 'void', 1)                                                  # the eye
    else: S.stroke(P((0.0, -1.2), (1.4, -1.2)), 0.5, r, tone - 2, **FL)                                                   # shut (dead)
    S.stroke(P((-0.2, -2.0), (1.8, -1.9)), 0.5, r, tone + 1, **FL)                                                             # the brow


def body(S, pts, r, tone, seed):
    qc(S, 'body', pts); UD.carry(S, 'body'); fur(S, pts, r, tone, seed=seed)


def pose(name, default=0.0):
    """a value of the animation's pose (the still: as drawn)"""
    return default if UD.CTX is None or not UD.CTX.P else UD.CTX.P.get(name, default)


def tail(S, pts, w, r, tone, seed=0):
    """the tail rides the hips; animated, it swings from its root by the pose's 'tail' (more towards the tip, so it
    curves: + streams it out behind, - lets it hang)"""
    a = pose('tail')
    if a:
        q = [pts[0]]; n = len(pts) - 1
        for i in range(1, len(pts)):
            dx, dy = pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]; b = a * (0.55 + 0.45 * i / n)
            q.append((q[-1][0] + dx * math.cos(b) - dy * math.sin(b), q[-1][1] + dx * math.sin(b) + dy * math.cos(b)))
        pts = q
    UD.carry(S, 'rear'); S.stroke(pts, w, r, tone, seed=seed, **FUR)


# ================================================================ Tracker Wolf (Frostgrave): fast, bred to find graves
def wolf_a():
    """a lean grey tracker wolf, head low on the scent of graves, a leather collar with the huntmaster's brass tag"""
    S = new(50, 34); R = 'fur_grey'
    tail(S, [(9, 13.5), (5.5, 15.5), (3.6, 19.5), (4.2, 23.5)], [2.2, 3.0, 2.6, 1.0], R, 2, seed=501)
    leg(S, 'hf', [(14, 15.5), (17.5, 22.5), (13.5, 27), (15, 31.5)], [7.5, 3.6, 2.0, 1.6], R, 2, True, seed=502)
    leg(S, 'ff', [(29, 15.5), (27, 23), (28.2, 31.5)], [6.0, 3.0, 2.0], R, 2, True, seed=503)
    body(S, [(8.5, 15), (11.5, 11.6), (20, 12.4), (28, 11.2), (32.5, 14.5), (31.5, 20.5), (25, 20), (17, 19.4), (10.5, 19.6)], R, 3, 504)
    S.stroke([(12, 11.6), (20, 12.2), (27.5, 11.0)], 0.8, R, 4, **FL)                                       # the light along the back
    S.stroke([(14, 19.6), (21, 20.2), (27, 20.6)], 0.8, 'white', 2, **FL)                                   # the pale belly
    leg(S, 'hn', [(12.5, 16), (16, 23), (11.5, 27.5), (13, 31.5)], [8, 3.8, 2.1, 1.7], R, 3, True, seed=505)
    nk = qc(S, 'neck', [(30, 14), (33.5, 16), (36.5, 19)]); S.stroke(nk, [7.6, 6.6, 5.4], R, 3, seed=506, **FUR)
    UD.carry(S, 'head'); c = (39.5, 21.5); wolf_head(S, c, 0.55, R, 3, jaw=UD.qjaw(0.0), seed=507)
    qc(S, 'head', c)
    UD.carry(S, 'front')                                                                                    # the collar and its tag
    S.stroke([(32.4, 12.6), (34.6, 13.6), (35.4, 18.2), (33.2, 19.4)], 1.1, 'leather', 2, **FL); S.pix([(34.2, 20.2)], 'gold', 4)
    leg(S, 'fn', [(28, 16), (26, 23.5), (26.4, 31.5)], [6.4, 3.2, 2.1], R, 3, True, seed=508)              # near fore leg
    return S


def wolf_b():
    """a big frost-white wolf of the high pass, hackles up and lips curled back from its fangs, rime in its fur"""
    S = new(50, 34); R = 'fur'
    tail(S, [(9, 12.5), (5, 12.0), (2.6, 14.5), (2.0, 18)], [2.6, 3.4, 2.8, 1.2], 'white', 2, seed=511)
    leg(S, 'hf', [(14, 15), (18, 22), (14, 27), (16, 31.5)], [8, 3.8, 2.1, 1.7], 'white', 2, True, seed=512)
    leg(S, 'ff', [(30, 15), (29.5, 23), (31.5, 31.5)], [6.4, 3.2, 2.1], 'white', 2, True, seed=513)
    body(S, [(8.5, 14.5), (11, 10.8), (19, 11.4), (25, 9.0), (29.5, 9.2), (34, 13.5), (33, 20.5), (26, 20), (18, 19.4), (10.5, 19.6)], 'white', 3, 514)
    for i, (x, y) in enumerate(((22, 10.4), (24.5, 9.0), (27, 8.4), (29.5, 8.6), (31.5, 9.6))):            # hackles up
        S.stroke([(x, y + 0.8), (x - 0.6, y - 1.6 - (i % 2)), (x + 0.8, y - 0.2)], 0.7, 'white', 4, **FL)
    S.pix([(15, 13.4), (20, 13.0), (26.5, 11.6), (12.5, 12.6)], 'white', 5)                                  # rime on the back
    leg(S, 'hn', [(12.5, 15.5), (17, 22.5), (12, 27.5), (14, 31.5)], [8.4, 4, 2.2, 1.8], 'white', 3, True, seed=515)
    nk = qc(S, 'neck', [(31, 12), (34.5, 12.4), (37.5, 13.4)]); S.stroke(nk, [8.4, 7.2, 6.0], 'white', 3, seed=516, **FUR)
    UD.carry(S, 'head'); c = (40, 13.5); wolf_head(S, c, 0.12, 'white', 3, jaw=UD.qjaw(0.6), snarl=True, ear=0.8, eye='glow_ghost', seed=517)
    qc(S, 'head', c)
    leg(S, 'fn', [(29, 15.5), (27.5, 23.5), (28.5, 31.5)], [6.8, 3.4, 2.2], 'white', 3, True, seed=518)     # near fore leg
    return S


# ================================================================ War Hound (Ashen Hamlet): hungry, like your ghouls
def hound_a():
    """a heavy brindled war mastiff, broad chest and a short heavy muzzle, cropped ears, a spiked iron collar and a
    russet leather coat strapped round its chest"""
    S = new(52, 36); R = 'fur'
    tail(S, [(9, 14), (6.5, 15.5), (5.4, 18.5)], [2.0, 1.6, 0.9], R, 2, seed=521)
    leg(S, 'hf', [(14, 17), (17.5, 24), (14, 28.5), (15.5, 33.5)], [8.4, 4.2, 2.4, 2.0], R, 2, True, seed=522)
    leg(S, 'ff', [(30, 17.5), (29, 25), (30.5, 33.5)], [7.2, 3.8, 2.6], R, 2, True, seed=523)
    body(S, [(8.5, 16), (12, 12), (21, 12.6), (29, 11.4), (34.5, 15), (34, 23.5), (27, 23.2), (19, 21.4), (11, 21.4)], R, 3, 524)
    for k in range(5): S.stroke([(13 + k * 3.6, 12.8), (12.4 + k * 3.6, 18.6)], 0.6, R, 1, **FL)              # brindle
    S.poly([(21, 12.2), (30, 11.0), (33.2, 14.4), (31.5, 18.6), (24, 18.4), (21.4, 16.6)], 'leather', 3, seed=525, **CL)   # a leather coat on the shoulders
    S.stroke([(21.2, 12.4), (22, 16.6)], 0.6, 'crimson', 3, **FL); S.stroke([(26, 18.4), (26.6, 22.6)], 0.8, 'leather', 1, **FL)   # its strap
    leg(S, 'hn', [(12.5, 17.5), (16, 24.5), (12, 29), (13.5, 33.5)], [9, 4.4, 2.5, 2.1], R, 3, True, seed=526)
    nk = qc(S, 'neck', [(31.5, 15.5), (35, 15), (38, 15.5)]); S.stroke(nk, [8, 7, 6.2], R, 3, seed=527, **FUR)
    UD.carry(S, 'head'); c = (40.5, 15.5); wolf_head(S, c, 0.2, R, 3, jaw=UD.qjaw(0.35), ear=0.6, crop=True, broad=1.45, eye='gold', seed=528)
    S.pix([at(c, 0.2, (3.4, 2.6))], 'white', 3)                                                              # a drop of drool
    qc(S, 'head', c)
    UD.carry(S, 'front')                                                                                      # the spiked collar
    S.stroke([(35.6, 11.6), (37.2, 12.4), (37.4, 19.6), (35.4, 20.6)], 1.6, 'metal', 3, **MT)
    for y in (12.4, 15.2, 18.0): S.stroke([(37.6, y), (39.4, y - 0.6)], 0.7, 'steel', 4, **FL)
    leg(S, 'fn', [(29, 18), (27.5, 25.5), (28, 33.5)], [7.6, 4.0, 2.7], R, 3, True, seed=529)               # near fore leg
    return S


def hound_b():
    """a gaunt, scarred war dog gone half wild, every rib showing, a torn ear, a broken chain trailing from its collar"""
    S = new(52, 36); R = 'fur'
    tail(S, [(9, 15), (6, 17.5), (4.6, 22), (5.2, 25)], [1.6, 1.4, 1.0, 0.6], R, 1, seed=531)
    leg(S, 'hf', [(14, 17), (18, 24), (14, 29), (16, 33.5)], [6.4, 3.0, 1.8, 1.5], R, 2, True, seed=532)
    leg(S, 'ff', [(30, 17), (29, 25), (31, 33.5)], [5.2, 2.6, 1.8], R, 2, True, seed=533)
    body(S, [(8.5, 16.5), (11.5, 12.6), (20, 14), (28.5, 12.2), (33.5, 15.5), (32.5, 22.5), (27, 21.8), (21, 19.2), (15, 18.4), (10.5, 20)], R, 2, 534)
    for k in range(5): S.stroke([(19.5 + k * 2.2, 15.6), (20.2 + k * 2.2, 18.2 + k * 0.6)], 0.7, R, 4, **FL)   # the ribs
    S.stroke([(14, 14.6), (17.5, 16.6)], 0.6, 'flesh', 4, **FL); S.stroke([(26, 14.8), (28.6, 13.6)], 0.6, 'flesh', 4, **FL)   # scars
    leg(S, 'hn', [(12.5, 17.5), (16.5, 24.5), (12, 29.5), (13.5, 33.5)], [7, 3.2, 1.9, 1.6], R, 3, True, seed=535)
    nk = qc(S, 'neck', [(31, 15.5), (34.5, 17), (37.5, 19)]); S.stroke(nk, [6.6, 5.6, 4.8], R, 2, seed=536, **FUR)
    UD.carry(S, 'head'); c = (40.5, 20.5); wolf_head(S, c, 0.35, R, 2, jaw=UD.qjaw(0.7), ear=0.5, eye='glow_fire', seed=537)
    S.pix([at(c, 0.35, (-2.4, -4.6))], 'flesh', 3)                                                            # the torn ear
    S.stroke([at(c, 0.35, (4.0, 2.4)), at(c, 0.35, (4.4, 4.8))], 0.6, 'white', 3, **FL)                        # drool
    qc(S, 'head', c)
    leg(S, 'fn', [(29, 17.5), (27.5, 25.5), (28.6, 33.5)], [5.6, 2.8, 1.9], R, 3, True, seed=538)           # near fore leg
    UD.carry(S, 'front')                                                                                      # the collar, the chain
    S.stroke([(33.4, 14.2), (35.2, 15.2), (35.6, 20.6), (33.6, 21.6)], 1.2, 'leather', 1, **FL)
    UD.carry(S, 'leash', anchor=(34.0, 21.8), L=9.0)                                                          # it swings and trails
    for i, (x, y) in enumerate(((34.4, 22.4), (33.2, 24.6), (31.4, 26.2), (29.2, 27.2), (27, 27.6))):
        S.ellipse((x, y), 0.9, 0.7, 'metal', 3 + i % 2, **FL)
    return S


DESIGNS = dict(wolf=[wolf_a, wolf_b], hound=[hound_a, hound_b])

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for u in sys.argv[2:] or list(DESIGNS):
        for i, fn in enumerate(DESIGNS[u]):
            img, em = render(fn()); n = f'{u}_{"AB"[i]}'
            f = fill_notches(img)
            if f: print(n, 'filled', f)
            img.save(f'{out}/{n}.png'); em.save(f'{out}/{n}_e.png')
