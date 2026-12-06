"""The Huntmaster's hound: Brann's own hound at his side (Frostgrave, wave 20), raisable once as a named unit.

Not the Tracker Wolf (his pack) and not the War Hound: Brann's own, bigger than both, scarred, wearing the collar of
his house (the High Pass: the Pass's frost blue, brass). Drawn like the other beasts (scenes/living_designs_beasts.py):
facing right in profile, flipped at the end, on the four-legged chains so it animates on the ghouls' rig; drawn a
little larger (k) because it is a boss's companion.
usage: python scenes/living_designs_brann_hound.py <out dir>"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scenes.living import *
from scenes.living import LPAL
from scenes.undead import qc
from scenes.living_designs_grey import fill_notches
from scenes.living_designs_beasts import at, fur, leg, wolf_head, body, tail, FUR
import scenes.undead as UD

K = 1.2     # bigger than the wolf and the war hound (Brann himself is 1.3)
RAISED = False   # True: the same hound raised into the legion (soul eyes, torn hide, ribs showing), facing right


def mk(w, h, k):
    """the sprite: living (drawn facing right, flipped at the end) or raised (stays facing right, the legion's light)"""
    if not RAISED: return new(w, h, k=k)
    if UD.CTX is not None: return UD.CTX.sprite(w, h)
    return Sprite(w, h, LPAL, light=(-LIGHT_L[0], LIGHT_L[1]), k=k)


def E(eye):
    return 'glow_soul' if RAISED else eye


def rot(S, c, ribs=4, w=3.4, h=2.6, spine=()):
    """raised only: a ragged tear in the flank at c with the ribs and the soul light showing through, the torn hide
    hanging from its lower edge, and the spine's knuckles through the hide along the back (spine: points)"""
    if not RAISED: return
    x, y = c
    edge = [(-1.0, -0.5), (-0.6, -0.9), (-0.1, -0.7), (0.3, -1.0), (0.8, -0.8), (1.0, -0.2), (0.8, 0.4), (0.9, 0.8),
            (0.3, 0.6), (-0.1, 1.0), (-0.6, 0.7), (-0.9, 0.9), (-1.1, 0.2)]
    S.poly([(x + u * w, y + v * h) for u, v in edge], 'void', 1, **FL)
    for i in range(ribs):
        rx = x - w * 0.65 + i * (w * 1.3 / max(1, ribs - 1))
        S.stroke([(rx - 0.4, y - h * 0.75), (rx + 0.5, y - h * 0.1), (rx + 0.2, y + h * 0.6)], 0.9, 'bone', 4 if i % 2 else 3, **FL)
    S.pix([(x + 0.3, y + 0.4), (x - w * 0.4, y - 0.2)], 'glow_soul', 4)
    S.stroke([(x - w * 0.6, y + h * 0.8), (x - w * 0.5, y + h * 1.6), (x - w * 0.2, y + h * 1.1)], 0.7, 'skin_pale', 1, **FL)   # torn hide
    for sx, sy in spine: S.pix([(sx, sy - 0.3)], 'bone', 5); S.pix([(sx, sy + 0.9)], 'void', 1)


def jaw_soul(S, c, a):
    """raised only: soul light dripping from the jaw"""
    if RAISED: S.pix([at(c, a, (6.4, 2.8)), at(c, a, (6.0, 4.4)), at(c, a, (6.6, 5.8))], 'glow_soul', 4)


def collar(S, pts, w=1.5, studs=3, disc=True):
    """the collar of his house: frost-blue leather, brass studs, a brass disc hanging at the throat"""
    S.stroke(pts, w, 'frost', 2, **FL)
    S.stroke(pts[:2], w * 0.5, 'frost', 4, **FL)
    for i in range(studs):
        t = (i + 0.5) / studs; a, b = pts[1], pts[2]
        S.pix([(a[0] + (b[0] - a[0]) * t + 0.3, a[1] + (b[1] - a[1]) * t)], 'gold', 4)
    if disc: S.ellipse((pts[-1][0] + 0.8, pts[-1][1] + 1.2), 1.1, 1.1, 'gold', 3, **MT)


def scar(S, pts, tone=3):
    """an old scar: a line of bare pink skin, one pixel wide but solid so it reads at game size"""
    for a, b in zip(pts, pts[1:]):
        n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) * 1.6))
        S.pix([(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)], 'skin_pale', tone)


# ------------------------------------------------------------ A: the grey wolfhound
LEG_A = 0.92   # the wolfhound's legs, a little shorter than first drawn (owner, 6 December)


def short(pts, k=LEG_A):
    """a leg chain shortened towards its hip or shoulder"""
    y0 = pts[0][1]; return [(x, y0 + (y - y0) * k) for x, y in pts]


def brann_hound_a():
    """a great rough-coated grey wolfhound, tall and deep in the chest, a long head; old scars across the muzzle and
    the shoulder; the frost-blue collar of the High Pass with brass studs and a brass disc"""
    S = mk(52, 38, K); R = 'fur_grey'
    tail(S, [(9, 14), (6, 16.5), (4.6, 21), (5.4, 25.5)], [2.0, 2.2, 1.8, 0.9], R, 2, seed=601)
    leg(S, 'hf', short([(14, 16), (18, 24), (14, 30), (15.5, 35.5)]), [8, 3.8, 2.1, 1.7], R, 2, True, seed=602)
    leg(S, 'ff', short([(30, 16), (29, 25), (30.5, 35.5)]), [6.6, 3.2, 2.2], R, 2, True, seed=603)
    body(S, [(8.5, 15.5), (11.5, 12.2), (19, 13.6), (27, 11.6), (33, 13.8), (33, 22.5), (27, 23.4), (19, 20.4), (11, 20.6)], R, 3, 604)
    for k in range(6): S.stroke([(12 + k * 3.4, 12.8 + (k % 2) * 0.4), (11.6 + k * 3.4, 14.6)], 0.5, R, 4, **FL)   # the wiry coat
    S.stroke([(28, 20.6), (31.5, 21.8)], 0.8, R, 2, **FL)                                                           # the deep chest
    rot(S, (20.5, 17.0), w=4.4, h=3.0, spine=[(13, 12.4), (16, 13.0), (20.5, 13.2), (24, 12.2)]); scar(S, [(24.4, 13.6), (27.6, 18.2)]); scar(S, [(26.2, 13.2), (29.2, 17.4)]); scar(S, [(28, 13.0), (30.6, 16.2)])                                      # claw scars on the shoulder
    leg(S, 'hn', short([(12.5, 16.5), (16.5, 24.5), (12, 30.5), (13.5, 35.5)]), [8.4, 4.0, 2.2, 1.8], R, 3, True, seed=605)
    nk = qc(S, 'neck', [(31, 14.5), (34.5, 13.6), (37.5, 13.6)]); S.stroke(nk, [7.4, 6.4, 5.4], R, 3, seed=606, **FUR)
    UD.carry(S, 'head'); c = (40.5, 14); wolf_head(S, c, 0.3, R, 3, jaw=UD.qjaw(0.2), ear=0.55, eye=E('gold'), seed=607)
    scar(S, [at(c, 0.3, (3.4, -2.2)), at(c, 0.3, (5.6, -0.4))])                                                     # across the muzzle
    for p in ((5.0, 1.6), (3.6, 1.8), (2.4, 1.6)): S.pix([at(c, 0.3, (p[0] * 1.3, p[1] * 1.3 + 0.4))], R, 4)        # the beard
    jaw_soul(S, c, 0.3)
    qc(S, 'head', c)
    UD.carry(S, 'front'); collar(S, [(34.2, 10.8), (35.8, 11.6), (36.4, 17.6), (34.6, 18.6)])
    leg(S, 'fn', short([(29, 16.5), (27.5, 25.5), (28, 35.5)]), [7, 3.4, 2.3], R, 3, True, seed=608)
    return S


# ------------------------------------------------------------ B: the boarhound in its hunting coat
def brann_hound_b():
    """a massive dark boarhound, short coat and a heavy head, a long pale tusk scar down its flank and half an ear
    gone; a padded frost-blue hunting coat over its chest against the boar, a brass-studded collar"""
    S = mk(52, 38, K); R = 'fur'
    tail(S, [(9, 14.5), (6.5, 16), (5.2, 19.5)], [2.2, 1.8, 1.0], R, 2, seed=611)
    leg(S, 'hf', [(14, 17), (17.5, 24.5), (14, 30), (15.5, 35.5)], [9, 4.4, 2.5, 2.1], R, 2, True, seed=612)
    leg(S, 'ff', [(30, 17.5), (29, 26), (30.5, 35.5)], [7.6, 4.0, 2.7], R, 2, True, seed=613)
    body(S, [(8.5, 16), (12, 12), (21, 12.8), (29, 11), (35, 14.5), (34.5, 24), (27, 24), (19, 21.8), (11, 21.6)], R, 2, 614)
    rot(S, (17.5, 17.4), ribs=3, w=3.6, h=3.0, spine=[(12.5, 12.6), (15.5, 12.6), (18.5, 12.8)]); scar(S, [(12.5, 14.6), (16, 17.4), (20.5, 18.4)])                                                               # the tusk scar
    S.stroke([(12, 12.6), (21, 13.2), (27, 12.0)], 0.7, R, 4, **FL)                                                 # the light on the back
    S.poly([(22, 12.4), (30, 11.0), (34.6, 14.6), (34.2, 23.4), (28, 23.6), (23.4, 20.6), (21.6, 16.4)], 'frost', 3, seed=615, **CL)   # the coat
    for y in (14.4, 17.6, 20.8): S.stroke([(23.2, y - 0.8), (33.6, y)], 0.5, 'frost', 2, **FL)                     # its quilting
    S.stroke([(22, 12.6), (21.8, 16.4), (23.4, 20.6)], 0.7, 'leather', 2, **FL)                                     # its edge
    leg(S, 'hn', [(12.5, 17.5), (16, 25), (12, 30.5), (13.5, 35.5)], [9.4, 4.6, 2.6, 2.2], R, 3, True, seed=616)
    nk = qc(S, 'neck', [(32, 15.5), (35.5, 15), (38.5, 15.5)]); S.stroke(nk, [8.6, 7.6, 6.6], R, 2, seed=617, **FUR)
    UD.carry(S, 'head'); c = (41, 16); wolf_head(S, c, 0.18, R, 3, jaw=UD.qjaw(0.3), ear=0.45, broad=1.5, eye=E('gold'), seed=618)
    jaw_soul(S, c, 0.18)
    S.pix([at(c, 0.18, (-2.6, -3.8)), at(c, 0.18, (-2.0, -4.4))], 'skin_pale', 3)                                      # the torn ear
    qc(S, 'head', c)
    UD.carry(S, 'front'); collar(S, [(36.2, 11.8), (37.8, 12.6), (38.2, 19.6), (36.4, 20.6)], w=1.7, studs=4)
    leg(S, 'fn', [(29, 18), (27.5, 26), (28, 35.5)], [8, 4.2, 2.8], R, 3, True, seed=619)
    return S


# ------------------------------------------------------------ C: the half wolf
def brann_hound_c():
    """a wolf-cross bred from the pass's wolves: pale grey with a black saddle, hackles up, one eye scarred shut and
    milky; a collar of wolf teeth on frost-blue leather, like the string on Brann's own chest"""
    S = mk(52, 38, K); R = 'fur_grey'
    tail(S, [(9, 13.5), (5.5, 14.5), (3.2, 18), (3.0, 22)], [2.6, 3.2, 2.6, 1.0], R, 3, seed=621)
    leg(S, 'hf', [(14, 15.5), (18, 23.5), (14, 29.5), (16, 35.5)], [8.2, 3.9, 2.1, 1.7], R, 3, True, seed=622)
    leg(S, 'ff', [(30, 15.5), (29.5, 24.5), (31.5, 35.5)], [6.6, 3.3, 2.2], R, 3, True, seed=623)
    body(S, [(8.5, 15), (11, 11.4), (19, 12.0), (26, 9.8), (31, 10.4), (34, 14), (33, 21.5), (26, 21.8), (18, 20.2), (10.5, 20.2)], R, 4, 624)
    S.stroke([(10.5, 12.6), (15, 12.4), (19, 12.8), (23, 11.6), (26, 10.8), (30, 11.4)], [2.4, 3.0, 3.2, 3.0, 2.6, 1.6], R, 1, seed=625, **FUR)   # the black saddle
    for i, (x, y) in enumerate(((23, 10.6), (25.5, 9.6), (28, 9.4), (30.4, 10.0))):                                # hackles up
        S.stroke([(x, y + 0.8), (x - 0.6, y - 1.4 - (i % 2)), (x + 0.8, y - 0.2)], 0.7, R, 1, **FL)
    S.stroke([(14, 20.2), (21, 20.8), (27, 21.4)], 0.8, 'white', 3, **FL)                                           # pale belly
    rot(S, (21.0, 17.0), w=4.4, h=3.0, spine=[(12, 11.8), (15, 11.8), (18, 12.2)])
    leg(S, 'hn', [(12.5, 16), (17, 24), (12, 30), (14, 35.5)], [8.6, 4.1, 2.2, 1.8], R, 4, True, seed=626)
    nk = qc(S, 'neck', [(31, 12.5), (34.5, 13), (37.5, 14)]); S.stroke(nk, [8.0, 7.0, 5.8], R, 4, seed=627, **FUR)
    UD.carry(S, 'head'); c = (40.5, 14.5); a = 0.15
    wolf_head(S, c, a, R, 4, jaw=UD.qjaw(0.45), snarl=True, ear=0.9, eye=None, seed=628)
    S.pix([at(c, a, (0.8, -1.8))], E('white'), 4); jaw_soul(S, c, a)                                                                       # the milky blind eye
    scar(S, [at(c, a, (-0.4, -3.8)), at(c, a, (1.2, -1.6)), at(c, a, (2.4, 0.6))])                                  # the scar over it
    qc(S, 'head', c)
    UD.carry(S, 'front')
    pts = [(32.6, 10.6), (34.4, 11.4), (35.0, 17.4), (33.2, 18.4)]
    S.stroke(pts, 1.3, 'frost', 2, **FL)
    for i in range(5):                                                                                                # the wolf teeth
        t = i / 4; x = 34.4 + 0.6 * t + 0.9; y = 11.6 + 6.0 * t
        S.stroke([(x, y), (x + 1.3, y + 0.5)], [0.7, 0.3], 'bone', 5 if i % 2 else 4, **FL)
    leg(S, 'fn', [(29, 16), (27.5, 25), (28.5, 35.5)], [7, 3.5, 2.3], R, 4, True, seed=629)
    return S


DESIGNS = dict(brann_hound=[brann_hound_a, brann_hound_b, brann_hound_c])


def dead(img, em):
    """raised: the hide loses its life: colour drained towards a cold grey and a little darker; the soul light stays"""
    import numpy as np
    from PIL import Image
    a = np.array(img).astype(np.float32); e = np.array(em)[..., :3].max(-1) > 0
    lum = (a[..., :3] @ np.array([0.3, 0.55, 0.15], np.float32))[..., None]
    cold = lum * np.array([0.92, 1.0, 1.04], np.float32)
    g = a[..., :3] * 0.4 + cold * 0.6
    a[..., :3] = np.where(e[..., None], a[..., :3], g * 0.9)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), em


def draw(fn, raised=False):
    """(img, emit) of one design, living (faces left) or raised (faces right)"""
    global RAISED
    RAISED = raised
    try:
        S = fn()
        if raised: img, em = dead(*S.render(**STYLE))
        else: img, em = render(S)
    finally: RAISED = False
    fill_notches(img)
    return img, em


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for u, fns in DESIGNS.items():
        for i, fn in enumerate(fns):
            for raised in (False, True):
                img, em = draw(fn, raised); n = f'{u}{"_raised" if raised else ""}_{"ABC"[i]}'
                img.save(f'{out}/{n}.png'); em.save(f'{out}/{n}_e.png'); print(n, img.size)
