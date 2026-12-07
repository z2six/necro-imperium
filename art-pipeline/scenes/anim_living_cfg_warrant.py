"""Animation settings for the Death Warrant heroes (scenes/living_designs_warrant.py), the owner's picks from review
20261206-1303: knight A (Ser Corvin, poleaxe), inquisitor B (Maelis, masked, branding iron), hunter A (Wendel Ashgrave,
two hand axes; rev1 lantern on the hip), the fourth A (Lisandre Vey, the duellist, rapier and parrying dagger).
Format as scenes/anim_living_cfg.py; bosses in scale (k 1.3, like Brann). Drawn facing right, flipped by the export."""
import math
from scenes import living_designs_warrant as D
from scenes.anim_living import LUnit as Unit
from scenes.anim_living_cfg import let_go, _dir, ring, gather
from scenes.anim_living import star, sparks, poses
from scenes.anim_units import Ctx
from scenes.anim_units import add
import scenes.anim_units as AU
from scenes.living import LPAL

for _k, _v in LPAL.items():          # the heroes' own ramps (black, teal), added after anim_living copied the palette
    AU.APAL.setdefault(_k, _v)

PI = math.pi
POLE_A, POLE_B = (13.5, 41.0), (33.5, 11.5)


def knight_a():
    """Ser Corvin: the poleaxe goes up and back over his head with both gauntlets, he steps in and brings the axe head
    down in one chop, lets its weight carry it low, then lifts it back across his body. Drops it and falls forward"""
    a0 = math.atan2(POLE_B[1] - POLE_A[1], POLE_B[0] - POLE_A[0])
    ha_f = D.on_line(POLE_A, POLE_B, 0.62)
    return Unit('knight_a', D.knight_a, dict(n=a0), follow=('ha_f', 'hand_n', ha_f), k=D.K, tip=POLE_B, hit=3, smear_w=12, drape=0.45,
                flash_r=5, stride=5.5, bob=0.6, walk_lean=0.04, head_px=True, idle_wob=0.02, walk_wob=0.03,
                fall_set=let_go(dict(n=[((24, 46.0), 0.6), ((26, 48.2), 0.97)])),
                attack=[
                    dict(root=(-1, 1), lean=0.0, head=(-0.3, 0.2), hn=(2, 2), wa=-1.7),
                    dict(root=(-2, 1.5), lean=-0.12, head=(-0.6, 0.3), hn=(0, -1.5), wa=-2.35, foot=(1, -1)),
                    dict(root=(1.5, 1), lean=0.12, head=(0.2, 0.2), hn=(5, 0.5), wa=-1.3, foot=(5, -2)),
                    dict(root=(5, 3), lean=0.35, head=(0.7, 0.8), hn=(10, 8), wa=0.3, foot=(8, 0), smear='sweep'),
                    dict(root=(5.5, 3.4), lean=0.38, head=(0.8, 1.0), hn=(10, 9.5), wa=0.5, foot=(8, 0), fade='sweep'),
                    dict(root=(4.5, 2.8), lean=0.32, head=(0.6, 0.8), hn=(9, 9.5), wa=0.35, foot=(8, 0)),
                    dict(root=(2, 1), lean=0.16, head=(0.2, 0.3), hn=(6, 9), wa=-0.4, foot=(3, -1)),
                    dict(root=(0, 0), hn=(3.5, 8.6), wa=a0)])


def _brand_fx(u, P, A, B, F, i):
    """the brand's heat (review 1402: "make it swing instead of poke and heavy SFX"): heat gathers to the red-hot sun as
    she draws back, embers stream off it through the swing, and on the hit it bursts in fire and the Dawn's gold, a ring
    of holy light spreading and embers rising after"""
    H = u.cfg['hit']; tip = u.tip(P, A)
    if 1 <= i < H - 1: gather(F, tip, i / (H - 2), 900 + i, n=8, R=10, ramp='glow_fire')
    if i == H - 1: sparks(F, tip, 0, 5, 910, ramp='glow_fire', spread=(-3.1, -1.6), dist0=1, rise=0.5)
    if i == H: ring(F, tip, 6, 4, n=16, ramp='glow_holy'); star(F, tip, r=4, ramp='glow_holy', core='glow_holy')
    if i == H + 1: ring(F, tip, 9, 3, n=20, ramp='glow_holy', skip=2)
    if H < i <= H + 4: sparks(F, tip, i - H - 1, (7, 5, 3, 2)[i - H - 1], 920 + i, ramp='glow_fire', spread=(-2.6, -0.5), dist0=3, rise=1.6)


def inquisitor_b():
    """Maelis (rev 1402: a swing, not a poke): draws the branding iron back behind her at chest height, heat gathering
    in its sun, then swings it round flat in front of her (the near arm: the iron comes round toward us, foreshortened,
    and the smear is drawn in front) into the dead with a long step; it bursts in fire and gold, carries on past, she
    holds a beat and comes back to the walk. Drops the iron and falls"""
    a0 = -0.32; ha = (30.5, 26.5); tip = add(ha, _dir(a0, 11.0))
    return Unit('inquisitor_b', D.inquisitor_b, dict(n=a0), k=D.K, tip=tip, hit=4, drape=0.45, flash_r=6,
                flash_ramp='glow_fire', smear_ramp='glow_fire', smear_w=8,
                stride=5.0, walk_lean=0.04, head_px=True, idle_wob=0.03, walk_wob=0.04,
                fall_set=let_go(dict(n=[((30, 44.0), 0.2), ((31, 48.4), 0.32)])),
                attack=[
                    dict(root=(-1, 0.5), lean=0.02, head=(-0.3, 0.1), hn=(8, 7), wa=-0.5, fx=_brand_fx),
                    dict(root=(-2.5, 1.2), lean=-0.1, head=(-0.6, 0.2), hn=(-4, 4), wa=2.75, wl_n=0.85, foot=(1, -1), fx=_brand_fx),
                    dict(root=(-3.2, 1.5), lean=-0.16, head=(-0.8, 0.3), hn=(-7, 2), wa=3.15, wl_n=0.9, foot=(1, -1), fx=_brand_fx),
                    dict(root=(2, 1.4), lean=0.2, head=(0.2, 0.3), hn=(5, 8), wa=1.75, wl_n=0.35, foot=(5, -2), smear='sweep', smear_front=True, sweep_w=0.7, fx=_brand_fx),
                    dict(root=(6, 2), lean=0.36, head=(0.6, 0.5), hn=(15, 4), wa=0.0, foot=(9, 0), smear='sweep', smear_front=True, sweep_w=0.6, fx=_brand_fx),
                    dict(root=(6.5, 2.4), lean=0.4, head=(0.7, 0.6), hn=(13, 1), wa=-0.85, wl_n=0.7, foot=(9, 0), fade='sweep', fx=_brand_fx),
                    dict(root=(6, 2.4), lean=0.38, head=(0.6, 0.7), hn=(12.5, 1.5), wa=-0.8, wl_n=0.75, foot=(9, 0), fx=_brand_fx),
                    dict(root=(3, 1.2), lean=0.2, head=(0.3, 0.4), hn=(12, 5), wa=-0.5, foot=(4, -1), fx=_brand_fx),
                    dict(root=(0, 0), hn=(12, 6.5), wa=a0)])


HUNTER_AXE = (34.5, 12.5)                 # the far (right) axe's head in the still


def hunter_a():
    """Wendel (rev 1402, the owner's idea): he always opens by throwing his right axe (the far hand): it goes up and back
    behind his head, he whips it over with a step and it leaves his hand spinning (projectile hero_hunter_axe), the arm
    following through across his body; then he closes in and fights with the left axe alone: the long low chop down and
    across, the empty right fist held up as a guard. Drops his axe(s) and falls on his face"""
    an, af = 0.35, -1.1; ha = (29, 29); tip = add(ha, _dir(an, 7.5)); no = dict(axe_f=False)
    T = 3
    def throw_emit(u):                                                   # where the axe leaves his hand
        Ph, Ah = poses(u, 'throw')[T]; return Ctx(u).live('hand_f', {}, Ph, Ah)(*u.J0['ha_f'])
    return Unit('hunter_a', D.hunter_a, dict(n=an, f=af), k=D.K, tip=tip, hit=3, smear_w=6, drape=0.45, flash_r=3,
                stride=6.5, walk_lean=0.05, head_px=True, idle_wob=0.04, walk_wob=0.05,
                fall_set=let_go(dict(n=[((28, 42.0), 0.0), ((29, 44.6), -0.3)], f=[((16, 42.0), 1.0), ((14, 44.6), 1.5)])),
                throw_hit=T, throw_projectile='hero_hunter_axe', throw_emit=throw_emit,
                throw_cfg=dict(weapon='hand_f', tip=HUNTER_AXE, flash=False),
                throw=[
                    dict(root=(-0.5, 0.5), lean=0.2, head=(-0.2, 0.1), hn=(10, 12), wa=0.3, hf=(5, -2), wa_f=-1.5),
                    dict(root=(-2.5, 1.2), lean=0.02, head=(-0.6, 0.2), hn=(9, 7), wa=0.0, hf=(-3, -8), wa_f=-2.5, foot=(1, -1)),
                    dict(root=(-3, 1.4), lean=-0.06, head=(-0.8, 0.3), hn=(10, 6), wa=-0.1, hf=(-5.5, -6), wa_f=3.1, foot=(1, -1)),
                    dict(root=(3, 1.5), lean=0.36, head=(0.5, 0.3), hn=(8, 11), wa=0.4, hf=(10, -3), wa_f=2 * PI - 0.5, foot=(6, -1),   # 1433: the axe goes up and over the top (the sweep follows the table angle), not down through the head
                         smear='sweep', sweep_w=0.5, opts=no),
                    dict(root=(4, 2.2), lean=0.44, head=(0.7, 0.5), hn=(7, 12), wa=0.5, hf=(8, 7), wa_f=0.6, foot=(7, 0), opts=no),
                    dict(root=(3.4, 2.0), lean=0.4, head=(0.6, 0.6), hn=(8, 12.5), wa=0.45, hf=(7.5, 5), wa_f=0.3, foot=(7, 0), opts=no),
                    dict(root=(1.4, 0.8), lean=0.3, head=(0.2, 0.3), hn=(10, 13), wa=0.4, hf=(6.5, 2.5), foot=(3, -1), opts=no),
                    dict(root=(0, 0), hn=(10.8, 13), wa=an, hf=(6.8, 1.5), wa_f=af, opts=no)],
                attack=[
                    dict(root=(-1, 1), lean=0.2, head=(-0.3, 0.2), hn=(5, 5), wa=-1.2, hf=(5, 0), wa_f=-1.3, opts=no),
                    dict(root=(-2, 1.5), lean=0.12, head=(-0.6, 0.3), hn=(1, -2), wa=-2.3, hf=(6, 1), wa_f=-1.1, foot=(1, -1), opts=no),
                    dict(root=(2, 1), lean=0.32, head=(0.2, 0.2), hn=(8, 1.5), wa=-1.0, hf=(6, 1), wa_f=-1.2, foot=(5, -2), opts=no),
                    dict(root=(6, 2.5), lean=0.46, head=(0.7, 0.6), hn=(13, 10), wa=0.7, hf=(5, 3), wa_f=-1.4, foot=(8, 0), smear='sweep', opts=no),
                    dict(root=(6.5, 3), lean=0.48, head=(0.8, 0.8), hn=(12, 12), wa=1.1, hf=(5, 3), wa_f=-1.4, foot=(8, 0), fade='sweep', opts=no),
                    dict(root=(5, 2.5), lean=0.42, head=(0.6, 0.6), hn=(11, 12.5), wa=0.8, hf=(6, 2), wa_f=-1.2, foot=(8, 0), opts=no),
                    dict(root=(2, 1), lean=0.32, head=(0.2, 0.3), hn=(10.5, 13), wa=0.45, hf=(6.8, 1.5), wa_f=-1.1, foot=(3, -1), opts=no),
                    dict(root=(0, 0), hn=(10.8, 13), wa=an, hf=(6.8, 1.5), wa_f=af, opts=no)])


def _advance(S=5.0, n=8):
    """the duellist's gait (review 1402: "redo completely, too similar to all other units"): a fencer's advance, not a
    march. En garde all the way, rapier levelled: the front foot reaches out low and lands heel first, the body surging
    after it and sinking into the wider stance, then the back foot snaps up behind to close the guard again. The ground
    moves S px a cycle under her; feet on the ground move with it, so nothing slides"""
    rf = (0, 0.3, 0.75, 1, 1, 1, 1, 1); rn = (0, 0, 0, 0, 0.25, 0.7, 1, 1)
    lf = (0, -2.0, -1.2, 0, 0, 0, 0, 0); ln = (0, 0, 0, 0, -1.0, -1.5, -0.4, 0)
    ry = (0, 0.4, 1.0, 1.4, 1.2, 0.6, 0.2, 0); c = None; rows = []
    for i in range(n):
        g = S * i / n; fx_, nx_, bx = S * rf[i] - g, S * rn[i] - g, S * (rf[i] + rn[i]) / 2 - g
        rows.append([fx_, nx_, bx])
    c = sum(r[2] for r in rows) / n; out = []
    for i, (fx_, nx_, bx) in enumerate(rows):
        t = i / n; ph = 2 * math.pi * t
        out.append(dict(root=(bx - c, ry[i]), lean=0.02 * math.sin(ph), head=(0, -0.3 * math.sin(2 * ph)), foot=(fx_ - c, lf[i]), foot_n=(nx_ - c, ln[i]),
                        hn=(12.1 + 0.4 * math.sin(ph), 6.5 + 0.3 * math.sin(ph + 0.6)), wa=-0.05 + 0.03 * math.sin(ph - 0.4),
                        hf=(-13.4 + 0.5 * math.sin(ph + 1.0), 7.5 - 0.5 * math.sin(ph + 0.4)), wa_f=-2.6 + 0.05 * math.sin(ph),
                        wave=4 * math.pi * t, sway=-0.6 + 0.4 * math.sin(2 * ph), lift=0.2, dangle=-0.2))
    return out


def fourth_a():
    """Lisandre (rev 1402): her walk is a fencer's advance (_advance). Her attack strikes twice in one move: the rapier
    first, a full lunge, the blade level and dead straight; she binds the enemy's guard aside with it, brings her back
    foot up and closes in, and drives the parrying dagger in at close range with the other hand; then she slips back
    out to her guard. Drops both blades and falls"""
    an, af = -0.05, -2.6; ha = (31, 24.5); tip = add(ha, _dir(an, 21.0))
    return Unit('fourth_a', D.fourth_a, dict(n=an, f=af), k=D.K, tip=tip, hit=3, hits=(3, 7), drape=0.45, flash_r=3,
                stride=6.5, walk_lean=0.04, head_px=True, idle_wob=0.02, walk_wob=0.03,
                fall_set=let_go(dict(n=[((30, 44.0), 0.05), ((30, 46.4), 0.1)], f=[((12, 44.0), -0.3), ((12, 46.4), -0.54)])),
                walk_table=_advance(),
                attack=[
                    dict(root=(-1, 0.5), lean=0.06, head=(-0.3, 0), hn=(10, 7.5), wa=-0.1, hf=(-12, 5), wa_f=-2.7),
                    dict(root=(-3, 1), lean=0.04, head=(-0.6, 0.2), hn=(5.5, 8), wa=-0.12, hf=(-10, 4.5), wa_f=-2.8),
                    dict(root=(4, 1.5), lean=0.3, head=(0.4, 0.2), hn=(13.6, 5.5), wa=-0.06, hf=(-14, 7), wa_f=-2.5, foot=(8, -2)),
                    dict(root=(8, 2.5), lean=0.38, head=(0.7, 0.4), hn=(14.2, 4.5), wa=-0.04, hf=(-14, 7.5), wa_f=-2.45, foot=(12, 0)),
                    dict(root=(8, 2.6), lean=0.38, head=(0.7, 0.5), hn=(14, 4.8), wa=-0.04, hf=(-14, 7.5), wa_f=-2.45, foot=(12, 0)),
                    dict(root=(9.5, 2.2), lean=0.3, head=(0.5, 0.4), hn=(12, 1.5), wa=-0.75, hf=(-6, 7), wa_f=-1.4, foot=(12, 0), foot_n=(7, -2.5)),
                    dict(root=(12, 1.6), lean=0.34, head=(0.5, 0.3), hn=(10, 0.5), wa=-0.95, hf=(2, 5), wa_f=-0.3, foot=(13, 0), foot_n=(12, 0)),
                    dict(root=(14, 2.0), lean=0.42, head=(0.7, 0.4), hn=(9.5, 0), wa=-1.0, hf=(14, 2.5), wa_f=-0.05, foot=(14.5, 0), foot_n=(12, 0)),
                    dict(root=(14, 2.1), lean=0.42, head=(0.7, 0.5), hn=(9.5, 0.2), wa=-1.0, hf=(13.5, 2.8), wa_f=-0.05, foot=(14.5, 0), foot_n=(12, 0)),
                    dict(root=(9, 1.2), lean=0.25, head=(0.4, 0.3), hn=(11.5, 4), wa=-0.4, hf=(-5, 6.5), wa_f=-2.0, foot=(9, -1), foot_n=(6, -1.5)),
                    dict(root=(4, 0.6), lean=0.12, head=(0.2, 0.2), hn=(12, 6), wa=-0.1, hf=(-11, 7), wa_f=-2.5, foot=(4, 0), foot_n=(2, -1)),
                    dict(root=(0, 0), hn=(12.1, 6.5), wa=an, hf=(-13.4, 7.5), wa_f=af)])


UNITS = dict(knight_a=knight_a, inquisitor_b=inquisitor_b, hunter_a=hunter_a, fourth_a=fourth_a)
SPRITE = dict(knight_a='hero_knight', inquisitor_b='hero_inquisitor', hunter_a='hero_hunter', fourth_a='hero_duellist')
NAME = dict(knight_a='Ser Corvin (knight A)', inquisitor_b='Inquisitor Maelis (B)', hunter_a='Wendel Ashgrave (hunter A)', fourth_a='Lisandre Vey (duellist A)')
NOTES = dict(
    knight_a=dict(idle='poleaxe held high across the body, plume stirring', attack='lifts the poleaxe over his head and chops down with a step in',
                  death='drops the poleaxe and falls forward'),
    inquisitor_b=dict(idle='the branding iron levelled, its sun glowing', attack='draws the iron back behind her and swings it round flat into the dead; it bursts in fire and gold',
                      death='drops the iron and falls'),
    hunter_a=dict(idle='low and ready, an axe in each fist, the lantern on his hip', attack='the right axe already thrown: chops down and across with the left axe, the empty fist up as a guard',
                  throw='opens every fight: whips the right axe over his head and throws it spinning (projectile hero_hunter_axe)',
                  death='drops both axes and falls on his face'),
    fourth_a=dict(idle='en garde, rapier levelled, dagger back', walk="a fencer's advance: front foot out, back foot snaps up", attack="two hits in one move: a full rapier lunge (hit frame 3), then she closes in and drives the dagger home (hit frame 7)",
                  death='drops both blades and falls'))
