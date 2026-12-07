"""The Death Warrant heroes (MGDD 11b): named living heroes who show up beside regions you have cleared, two designs
(A, B) each for the first four of a rotating cast: a knight, an inquisitor, a monster hunter, and a fourth (A: a
duellist, B: a hedge mage, so the owner picks the archetype too). Same house style and rules as the region enemies
(scenes/living_designs*.py): no outline, 2-3 tones per material, dark eyes, only fire and holy gold glow. They come
from anywhere in the kingdom, so each wears a colour of their own instead of a region's livery. Bosses in scale:
drawn at 1.3x like Brann. Drawn facing right, flipped.
usage: python scenes/living_designs_warrant.py <out dir> [unit ...]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scenes.living import *
from scenes.living import _dir, LPAL
from scenes.living_designs import J_
from scenes.living_designs_ash import soft_elbow, nasal_helm, lantern
from scenes.living_designs_grey import sallet, plume, fill_notches, LPAL as _GL
import scenes.undead as UD

K = 1.3

LPAL.update(
    black=('#0c0b0e', '#19171c', '#29262d', '#3c3842', '#55505c', '#726c7a'),     # the inquisition's black cloth
    teal=('#06140f', '#0e2a20', '#1a4434', '#2a6450', '#428870', '#68ac92'),      # the duellist's doublet
)


# ------------------------------------------------------------ gear
def on_line(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def poleaxe(S, a, b, r='steel', tone=3):
    """a knight's poleaxe from butt a to head b: a hafted axe blade on the near side, a hammer fluke behind, a top spike"""
    shaft(S, a, b, 1.3, 'wood', 3)
    d = math.dist(a, b); dx, dy = (b[0] - a[0]) / d, (b[1] - a[1]) / d; nx, ny = -dy, dx      # n: toward the front edge
    for t in (0.7, 0.8): S.pix([on_line(a, b, t)], 'metal', 3)                                # langets
    c = (b[0] - dx * 3.2, b[1] - dy * 3.2)
    S.poly([(c[0] - dx * 2.0 + nx * 0.6, c[1] - dy * 2.0 + ny * 0.6), (c[0] - dx * 3.4 + nx * 5.0, c[1] - dy * 3.4 + ny * 5.0),
            (c[0] + dx * 2.6 + nx * 5.4, c[1] + dy * 2.6 + ny * 5.4), (c[0] + dx * 1.6 + nx * 0.6, c[1] + dy * 1.6 + ny * 0.6)], r, tone, **MT)
    S.stroke([(c[0] - dx * 3.0 + nx * 4.8, c[1] - dy * 3.0 + ny * 4.8), (c[0] + dx * 2.2 + nx * 5.2, c[1] + dy * 2.2 + ny * 5.2)], 0.7, r, min(5, tone + 2), **FL)
    S.poly([(c[0] - dx * 0.8 - nx * 0.6, c[1] - dy * 0.8 - ny * 0.6), (c[0] - nx * 3.4, c[1] - ny * 3.4),
            (c[0] + dx * 0.8 - nx * 0.6, c[1] + dy * 0.8 - ny * 0.6)], r, tone - 1, **MT)                    # the fluke
    spearhead(S, (b[0] + dx * 4.5, b[1] + dy * 4.5), math.atan2(dy, dx), L=6, w=2.0, r=r, tone=tone)


def flail(S, hand, ang, L=5.5, chain=(0.6, 1.0), links=5, r='iron', tone=3):
    """a knight's flail: a short haft from the hand along ang, a chain falling from its cap, a spiked iron ball"""
    hx, hy = hand; dx, dy = _dir(ang, 1)
    S.stroke([(hx - dx * 1.5, hy - dy * 1.5), (hx + dx * L, hy + dy * L)], 1.4, 'wood', 3, **FL)
    cap = (hx + dx * (L + 0.6), hy + dy * (L + 0.6)); S.ellipse(cap, 0.9, 0.9, 'metal', 3, **MT)
    cx, cy = chain; end = cap
    for i in range(1, links + 1):
        p = (cap[0] + cx * i * 1.3, cap[1] + cy * i * 1.3); S.pix([p], 'metal', 3 + i % 2); end = p
    b = (end[0] + cx * 2.6, end[1] + cy * 2.6)
    for a in range(8):                                                                         # the spikes
        aa = a * math.pi / 4 + 0.3; S.stroke([b, (b[0] + math.cos(aa) * 3.4, b[1] + math.sin(aa) * 3.4)], 0.7, r, tone + 1, **FL)
    S.ellipse(b, 2.3, 2.3, r, tone, **MT); S.pix([(b[0] - 0.7, b[1] - 0.8)], r, 5)


def armet(S, c, r='steel', tone=3, seed=0):
    """a rounded armet, visor shut, a pointed visor and a single breath slot, a rondel at the back"""
    x, y = c
    S.poly([(x - 4.2, y + 3.8), (x - 4.6, y - 1.4), (x - 3.0, y - 5.2), (x + 0.6, y - 6.2), (x + 3.4, y - 5.0), (x + 4.6, y - 2.4),
            (x + 6.4, y + 0.4), (x + 4.4, y + 2.4), (x + 3.6, y + 4.6), (x - 0.4, y + 5.0)], r, tone, seed=seed, **dict(MT, hi=0.24))
    S.stroke([(x + 0.4, y - 1.6), (x + 3.0, y - 1.2)], 1.0, 'void', 1, **FL)       # the slit stops short of the visor's point (owner's edit, reviews 1303 and 1402)
    S.stroke([(x - 0.2, y + 0.4), (x + 4.4, y + 1.0)], 0.7, r, min(5, tone + 2), **FL)
    S.pix([(x + 3.4, y + 2.4)], 'void', 1)
    S.ellipse((x - 4.2, y + 2.4), 1.2, 1.2, 'gold', 3, **MT)


def capotain(S, c, r='black', tone=3, brim=6.8, band='crimson', seed=0):
    """a witch-finder's hat: a tall, slightly tapering crown and a wide flat brim, a band and a gold buckle"""
    x, y = c
    S.poly([(x - 3.6, y - 2.0), (x - 3.0, y - 10.0), (x + 3.0, y - 10.4), (x + 4.0, y - 2.0)], r, tone, seed=seed, **CL2)
    S.stroke([(x - 3.5, y - 3.4), (x + 3.9, y - 3.4)], 1.2, band, 3, **FL); S.pix([(x + 1.2, y - 3.4)], 'gold', 4)
    S.poly([(x - brim, y - 1.0), (x + brim + 0.8, y - 1.4), (x + brim + 0.6, y - 0.2), (x - brim + 0.4, y + 0.2)], r, tone - 1, seed=seed + 1, **CL2)


def cavalier(S, c, r='black', tone=3, feather='white', seed=0):
    """a broad cocked hat, the brim up at the back, a long feather sweeping back"""
    x, y = c
    S.poly([(x - 3.2, y - 2.2), (x - 2.4, y - 6.2), (x + 2.4, y - 6.6), (x + 3.8, y - 2.4)], r, tone, seed=seed, **CL2)
    S.poly([(x - 6.4, y - 5.4), (x - 4.2, y - 1.4), (x + 7.0, y - 1.8), (x + 7.4, y - 0.6), (x - 3.8, y), (x - 6.8, y - 3.6)], r, tone - 1, seed=seed + 1, **CL2)
    S.stroke([(x + 1.6, y - 5.8), (x - 2.6, y - 8.4), (x - 7.4, y - 8.0), (x - 10.4, y - 5.0)], [1.6, 2.0, 1.6, 0.8], feather, 4, **CL2)
    S.pix([(x + 1.6, y - 3.0)], 'gold', 4)


def sun_sigil(S, c, rad=2.6):
    """the Dawn's sun on a chain, held up: gold, blazing with holy light"""
    x, y = c
    for k in range(8):
        a = k * math.pi / 4; S.stroke([(x + math.cos(a) * rad, y + math.sin(a) * rad), (x + math.cos(a) * (rad + 1.8), y + math.sin(a) * (rad + 1.8))], 0.8, 'glow_holy', 3 + k % 2, **FL)
    S.ellipse(c, rad, rad, 'gold', 3, **MT); holy_glow(S, c, rad * 0.6, (3, 5))


def brand(S, hand, ang, L=12.0):
    """a branding iron: a wooden grip, an iron rod, the Dawn's sun at its end burning red hot"""
    hx, hy = hand; dx, dy = _dir(ang, 1)
    S.stroke([(hx - dx * 2.0, hy - dy * 2.0), (hx + dx * 2.0, hy + dy * 2.0)], 1.5, 'wood', 2, **FL)
    S.stroke([(hx + dx * 2.0, hy + dy * 2.0), (hx + dx * L, hy + dy * L)], 0.9, 'iron', 3, **FL)
    t = (hx + dx * (L + 1.4), hy + dy * (L + 1.4))
    S.ellipse(t, 1.8, 1.8, 'glow_fire', 4, **GLOW((0, -1), (3, 5))); S.pix([t], 'glow_fire', 5)
    for k in range(4):
        a = ang + math.pi / 2 + k * math.pi / 2 + math.pi / 4; S.pix([(t[0] + math.cos(a) * 2.6, t[1] + math.sin(a) * 2.6)], 'glow_fire', 3)


def chained_book(S, belt, r='crimson'):
    x, y = belt
    for i in range(3): S.pix([(x + 0.3 * i, y + 1 + i)], 'metal', 3 + i % 2)
    holy_book(S, (x + 1.2, y + 5.4), r)


def hand_axe(S, hand, ang, L=7.5, r='silver', tone=3):
    """a short bearded hand axe, its head silvered"""
    hx, hy = hand; dx, dy = _dir(ang, 1); nx, ny = -dy, dx
    S.stroke([(hx - dx * 1.6, hy - dy * 1.6), (hx + dx * L, hy + dy * L)], 1.3, 'wood', 3, **FL)
    h = (hx + dx * (L - 1.4), hy + dy * (L - 1.4))
    S.poly([(h[0] - dx * 1.0, h[1] - dy * 1.0), (h[0] - dx * 1.6 + nx * 3.8, h[1] - dy * 1.6 + ny * 3.8), (h[0] + dx * 2.6 + nx * 4.4, h[1] + dy * 2.6 + ny * 4.4),
            (h[0] + dx * 1.6, h[1] + dy * 1.6)], r, tone, **MT)
    S.stroke([(h[0] - dx * 1.4 + nx * 3.8, h[1] - dy * 1.4 + ny * 3.8), (h[0] + dx * 2.4 + nx * 4.2, h[1] + dy * 2.4 + ny * 4.2)], 0.7, r, 5, **FL)


def stakes(S, a, b, n=4):
    """a bandolier across the chest with ash stakes in its loops"""
    S.stroke([a, b], 1.2, 'leather', 2, **FL)
    for i in range(n):
        p = on_line(a, b, 0.2 + 0.2 * i); S.stroke([(p[0] - 0.4, p[1] - 1.6), (p[0] + 0.4, p[1] + 1.6)], 0.9, 'bone', 4, **FL)


def glaive(S, hand, ang, L=24.0, back=6.0, r='silver'):
    """a long-hafted glaive: a single-edged blade like a big knife on a pole, a hook on its back"""
    hx, hy = hand; dx, dy = _dir(ang, 1); nx, ny = -dy, dx
    tip = (hx + dx * L, hy + dy * L); shaft(S, (hx - dx * back, hy - dy * back), tip, 1.3, 'wood', 2)
    b0 = (tip[0] - dx * 1.0, tip[1] - dy * 1.0)
    S.poly([(b0[0] + nx * 0.8, b0[1] + ny * 0.8), (b0[0] + dx * 4.0 + nx * 2.8, b0[1] + dy * 4.0 + ny * 2.8), (b0[0] + dx * 10.0 + nx * 1.4, b0[1] + dy * 10.0 + ny * 1.4),
            (b0[0] + dx * 9.0 - nx * 0.6, b0[1] + dy * 9.0 - ny * 0.6), (b0[0] - nx * 0.8, b0[1] - ny * 0.8)], r, 3, **MT)
    S.stroke([(b0[0] + dx * 1.0 + nx * 1.6, b0[1] + dy * 1.0 + ny * 1.6), (b0[0] + dx * 9.0 + nx * 1.2, b0[1] + dy * 9.0 + ny * 1.2)], 0.7, r, 5, **FL)
    S.stroke([(b0[0] + dx * 2.0 - nx * 0.6, b0[1] + dy * 2.0 - ny * 0.6), (b0[0] + dx * 2.6 - nx * 2.6, b0[1] + dy * 2.6 - ny * 2.6)], 0.9, r, 2, **FL)  # the hook


def rapier(S, hand, ang, L=20.0, r='silver'):
    """a long thin blade, a swept gold hilt round the fist"""
    hx, hy = hand; dx, dy = _dir(ang, 1); nx, ny = -dy, dx
    S.stroke([(hx + dx * 1.6, hy + dy * 1.6), (hx + dx * L, hy + dy * L)], [1.1, 0.8], r, 4, **FL)
    S.stroke([(hx + dx * 1.6 + nx * 2.2, hy + dy * 1.6 + ny * 2.2), (hx + dx * 1.6 - nx * 2.2, hy + dy * 1.6 - ny * 2.2)], 0.9, 'gold', 3, **FL)
    S.stroke([(hx + dx * 1.6 - nx * 2.0, hy + dy * 1.6 - ny * 2.0), (hx - nx * 2.4, hy - ny * 2.4), (hx - dx * 1.6 - nx * 0.8, hy - dy * 1.6 - ny * 0.8)], 0.7, 'gold', 3, **FL)
    S.pix([(hx - dx * 2.2, hy - dy * 2.2)], 'gold', 4)


def dagger(S, hand, ang, L=6.0):
    """a parrying dagger with a long cross guard"""
    hx, hy = hand; dx, dy = _dir(ang, 1); nx, ny = -dy, dx
    S.stroke([(hx + dx * 1.4, hy + dy * 1.4), (hx + dx * L, hy + dy * L)], [1.4, 0.8], 'silver', 3, **FL)
    S.stroke([(hx + dx * 1.2 + nx * 2.0, hy + dy * 1.2 + ny * 2.0), (hx + dx * 1.2 - nx * 2.0, hy + dy * 1.2 - ny * 2.0)], 0.8, 'gold', 2, **FL)


def staff_fire(S, top, foot, seed=0):
    """a hedge mage's crooked staff, a burning knot of fire caught in its forked head"""
    shaft(S, foot, top, 1.4, 'wood', 2)
    x, y = top; S.stroke([(x, y), (x - 1.6, y - 3.4), (x - 1.0, y - 5.0)], 1.0, 'wood', 2, **FL); S.stroke([(x, y), (x + 1.8, y - 3.0), (x + 2.6, y - 4.6)], 1.0, 'wood', 3, **FL)
    fire_still(S, (x + 0.4, y - 2.2), w=2.0, h=7.0, seed=seed)


# ================================================================ the knight (armored)
def knight_a():
    """Ser Corvin the Oathsworn, a knight errant: bright plate under a crimson surcoat with a gold lion's paw, a rounded
    armet, a tall crimson plume; a poleaxe held high across his body in both gauntlets, striding in"""
    S = new(50, 52, k=K)
    a, b = (13.5, 41.0), (33.5, 11.5)
    J = J_(19, 50, lean=0.08, wide=1.2, el_n=(19, 31), ha_n=on_line(a, b, 0.42), el_f=(23, 24), ha_f=on_line(a, b, 0.62), head=(21.5, 13))
    soft_elbow(J, 'n'); soft_elbow(J, 'f')
    def back(S):
        cloak(S, (J['chest'][0] - 4.6, J['chest'][1] - 2.2), (J['chest'][0] + 2, J['chest'][1] - 2.6), (J['pelvis'][0] - 10, 49.4),
              (J['pelvis'][0] - 1, 49.8), 'crimson', 2, seed=701, ragged_hem=False, fly=2.0)
    def far_arm(S): pauldron(S, J['sh_f'], 'steel', 2, s=0.9, seed=702)
    def torso(S): cuirass(S, J, 'steel', 3, w=9.8, seed=703)
    def skirt(S):
        def paw(S, c):
            x, y = c; S.ellipse((x, y + 0.6), 1.5, 1.3, 'gold', 3, **FL); S.pix([(x - 1.4, y - 1.2), (x, y - 1.6), (x + 1.4, y - 1.2)], 'gold', 4)
        tabard(S, J, 'crimson', 3, w=6.8, hem=9.5, trim='gold', seed=704, emblem=paw)
    def head(c): armet(S, c, 'steel', 3, seed=705); plume(S, (c[0] - 1.2, c[1] - 6.0), 'plume', 3, n=4, sweep=1.8, seed=706)
    def near_hand_under(S): UD.carry(S, 'hand_n'); poleaxe(S, a, b)
    def near_arm(S): pauldron(S, J['sh_n'], 'steel', 3, s=1.25, seed=707)
    human(S, J, dict(back=back, far_arm=far_arm, torso=torso, skirt=skirt, near_hand_under=near_hand_under, near_arm=near_arm),
          head=head, legs='steel', boots='steel', arms='steel', arm_w=1.3, couters='steel', greaves='steel', greave_w=3.6)
    return S


def knight_b():
    """Ser Corvin as a black knight: blackened plate with gold edges, an open sallet over a young, hard, dark-bearded
    face; a flail swung up behind in the far hand, a round steel buckler with a gold boss out in front"""
    S = new(52, 52, k=K)
    J = J_(19, 50, lean=0.04, wide=1.25, el_n=(23, 30), ha_n=(27.5, 30.5), el_f=(17.5, 22), ha_f=(14.5, 16), head=(21.5, 13))
    soft_elbow(J, 'n'); soft_elbow(J, 'f')
    def back(S):
        cloak(S, (J['chest'][0] - 4.6, J['chest'][1] - 2.2), (J['chest'][0] + 2, J['chest'][1] - 2.6), (J['pelvis'][0] - 9, 49.4),
              (J['pelvis'][0] - 1, 49.8), 'black', 2, seed=711, ragged_hem=True, fly=1.2)
    def far_arm(S): UD.carry(S, 'hand_f'); flail(S, J['ha_f'], -2.2, chain=(-0.75, -0.25), links=4)
    def torso(S):
        cuirass(S, J, 'iron', 3, w=10, seed=712, faulds=3)
        cx, cy = J['chest']; S.stroke([(cx - 3.4, cy + 7.6), (cx + 5.0, cy + 7.2)], 0.8, 'gold', 3, **FL)
        pauldron(S, J['sh_f'], 'iron', 2, s=0.95, seed=713)
    def head(c):
        face(S, c, 'skin', 3, beard='hair', beard_tone=2, seed=714, age=0.1)
        sallet(S, c, 'iron', 3, visor=False, seed=715); S.pix([(c[0] - 3.0, c[1] - 4.4)], 'gold', 4)
    def near_arm(S): pauldron(S, J['sh_n'], 'iron', 3, s=1.3, seed=716)
    def front(S):
        UD.carry(S, 'hand_n'); x, y = J['ha_n']
        shield_round(S, (x + 2.6, y), r=5.4, ramp='iron', tone=3, rim='gold', boss='gold', seed=717)
    human(S, J, dict(back=back, far_arm=far_arm, torso=torso, near_arm=near_arm, front=front),
          head=head, legs='iron', boots='iron', arms='iron', arm_w=1.3, couters='iron', greaves='iron', greave_w=3.6)
    return S


# ================================================================ the inquisitor (warded)
def inquisitor_a():
    """Inquisitor Maelis, a witch-finder: a tall black hat, a long black coat over crimson, a white collar; the Dawn's sun
    held up on its chain blazing at the dead, a torch of gold holy fire low in the other hand"""
    S = new(50, 54, k=K)
    J = J_(19, 52, lean=0.04, wide=1.1, el_n=(25, 26), ha_n=(30, 21), el_f=(23, 36), ha_f=(27, 39.5), head=(21.5, 15))
    soft_elbow(J, 'n'); soft_elbow(J, 'f')
    def back(S):
        cloak(S, (J['chest'][0] - 4.4, J['chest'][1] - 2.0), (J['chest'][0] + 2.4, J['chest'][1] - 2.4), (J['pelvis'][0] - 9, 50.6),
              (J['pelvis'][0] + 0.5, 51.0), 'black', 3, seed=721, ragged_hem=False, fly=1.6)
    def far_arm(S):
        UD.carry(S, 'hand_f'); x, y = J['ha_f']
        S.stroke([(x - 0.6, y + 2.6), (x + 1.6, y - 5.4)], 1.3, 'wood', 2, **FL)
        fire_still(S, (x + 1.9, y - 6.4), w=1.9, h=7.0, seed=722, ramp='glow_holy')
    def torso(S):
        gambeson(S, J, 'crimson', 2, w=8.0, hem=6.0, rows=3, seed=723)
        cx, cy = J['chest']; px, py = J['pelvis']
        S.poly([(cx - 4.4, cy - 1.4), (cx - 1.0, cy - 1.8), (cx - 0.6, py + 10), (px - 6.4, py + 11)], 'black', 3, seed=724, **CL2)    # the coat
        S.poly([(cx - 1.6, cy - 2.2), (cx + 3.6, cy - 2.4), (cx + 1.4, cy + 0.8)], 'white', 4, **FL)                                 # the collar
        S.stroke([(px - 4.0, py - 0.6), (px + 4.6, py - 0.8)], 1.1, 'leather', 1, **FL); S.pix([(px + 1.0, py - 0.7)], 'gold', 3)
    def head(c): face(S, c, 'skin_pale', 3, seed=725, age=0.5, mouth=False); hair_cap(S, c, 'hair_grey', 2, seed=726, long=1.5); capotain(S, c, seed=727)
    def near_arm(S):
        UD.carry(S, 'hand_n'); x, y = J['ha_n']
        S.stroke([(x, y - 0.6), (x + 0.6, y - 2.4)], 0.6, 'metal', 4, **FL); sun_sigil(S, (x + 0.9, y - 4.8), 2.2)
    human(S, J, dict(back=back, far_arm=far_arm, torso=torso, near_arm=near_arm), head=head,
          legs='black', boots='leather', arms='black', skin='skin_pale')
    return S


def inquisitor_b():
    """Inquisitor Maelis hooded and masked: a crimson hood and mantle, a blank iron mask, a black cassock; a branding
    iron with the Dawn's sun burning red hot thrust at the dead, a chained book of judgements at the belt"""
    S = new(52, 52, k=K)
    J = J_(19, 50, lean=0.12, wide=1.2, el_n=(25, 30), ha_n=(30.5, 26.5), el_f=(17, 34), ha_f=(19, 39), head=(22.5, 13))
    soft_elbow(J, 'n'); soft_elbow(J, 'f')
    def back(S):
        cloak(S, (J['chest'][0] - 4.0, J['chest'][1] - 2.4), (J['chest'][0] + 2.4, J['chest'][1] - 2.8), (J['pelvis'][0] - 7, J['pelvis'][1] + 4),
              (J['pelvis'][0] + 0.5, J['pelvis'][1] + 4.6), 'crimson', 2, seed=731, ragged_hem=True, fly=1.6)
    def torso(S):
        tunic(S, J, 'black', 3, hem=10.0, w=7.6, seed=732, belt='leather', flare=1.25, buckle='gold')
        cx, cy = J['chest']; S.poly([(cx - 4.6, cy - 1.8), (cx + 4.6, cy - 2.4), (cx + 3.8, cy + 3.8), (cx - 3.6, cy + 4.4)], 'crimson', 3, seed=733, **CL2)
        sun_emblem(S, (cx + 0.6, cy + 1.4), 'gold', 3, rays=False)
    def skirt(S): px, py = J['pelvis']; chained_book(S, (px + 3.4, py - 0.6), 'black')
    def head(c):
        x, y = c
        hood_up(S, c, 'crimson', 3, seed=734, peak=(-2.6, -6.0))
        S.poly([(x + 0.4, y - 2.6), (x + 4.2, y - 2.4), (x + 4.6, y + 1.0), (x + 3.6, y + 4.0), (x + 0.6, y + 3.6)], 'steel', 3, **MT)    # the mask
        S.stroke([(x + 2.0, y - 0.8), (x + 4.4, y - 0.8)], 0.9, 'void', 1, **FL)
    def near_hand_under(S): UD.carry(S, 'hand_n'); brand(S, J['ha_n'], -0.32, L=11)
    human(S, J, dict(back=back, torso=torso, skirt=skirt, near_hand_under=near_hand_under), head=head,
          legs='black', boots='leather', arms='black', skin='skin_pale')
    return S


# ================================================================ the monster hunter (swift)
def hunter_a():
    """Wendel Ashgrave, monster hunter: lean and coming in low, a silver hand axe in each fist, a scarf over the face
    under a battered leather hat, a bandolier of ash stakes, a lantern swinging at the hip"""
    S = new(52, 48, k=K)
    J = J_(18, 46, lean=0.26, wide=1.35, el_n=(24, 27), ha_n=(29, 29), el_f=(25, 21), ha_f=(30, 17), head=(24, 11))
    soft_elbow(J, 'n'); soft_elbow(J, 'f')
    def back(S):
        cloak(S, (J['chest'][0] - 3.0, J['chest'][1] - 2.4), (J['chest'][0] + 2.6, J['chest'][1] - 2.8), (J['pelvis'][0] - 13, J['pelvis'][1] + 6),
              (J['pelvis'][0] - 3, J['pelvis'][1] + 10), 'leather', 2, seed=741, ragged_hem=True, fly=3.0)
    def far_arm(S):
        UD.carry(S, 'hand_f')
        if UD.opt('axe_f', True): hand_axe(S, J['ha_f'], -1.1)                 # animated: thrown first (review 1402)
    def torso(S):
        tunic(S, J, 'soot', 3, hem=5.5, w=7.2, seed=742, belt='leather')
        cx, cy = J['chest']; px, py = J['pelvis']; stakes(S, (cx - 3.0, cy - 1.0), (px + 3.6, py - 0.8))
    def head(c):
        x, y = c; face(S, c, 'skin', 3, seed=744, mouth=False)
        S.poly([(x - 1.0, y + 0.6), (x + 4.6, y + 0.4), (x + 4.4, y + 4.0), (x - 0.4, y + 4.6)], 'crimson', 2, seed=745, **CL2)       # the scarf
        kettle_hat(S, c, 'leather', 3, brim=6.0, seed=746)
    def skirt(S):                                                                                              # the lantern on the hip, over the near leg (owner, 1303: not in front of the crotch)
        px, py = J['pelvis']; S.stroke([(px - 1.6, py + 0.2), (px - 1.4, py + 1.6)], 0.5, 'metal', 3, **FL); lantern(S, (px - 1.4, py + 2.0), size=0.7, light=1.0, seed=743)
    def near_hand_under(S): UD.carry(S, 'hand_n'); hand_axe(S, J['ha_n'], 0.35)
    human(S, J, dict(back=back, far_arm=far_arm, torso=torso, skirt=skirt, near_hand_under=near_hand_under), head=head, legs='wool_grey', boots='leather', arms='leather')
    return S


def hunter_b():
    """Wendel Ashgrave with a glaive: a long single-edged blade on a pole raised high behind him in both hands, ready to sweep down; a
    hooded leather coat hung with claws and teeth, a silver flask at the belt"""
    S = new(54, 48, k=K)
    gang = -2.25; gd = _dir(gang, 1)
    J = J_(21, 46, lean=0.2, wide=1.4, el_n=(22, 27), ha_n=(23.5, 24), el_f=(26, 31), ha_f=(23.5 - gd[0] * 7, 24 - gd[1] * 7), head=(24, 12))
    soft_elbow(J, 'n'); soft_elbow(J, 'f')
    def torso(S):
        gambeson(S, J, 'leather', 3, w=8.0, hem=9.0, rows=3, seed=751)
        cx, cy = J['chest']; S.stroke([(cx - 1.6, cy + 1.2), (cx + 1.2, cy + 3.4), (cx + 4.0, cy + 1.6)], 0.5, 'leather', 1, **FL); S.pix([(cx - 0.4, cy + 3.2), (cx + 1.2, cy + 4.4), (cx + 2.8, cy + 3.4)], 'bone', 4)   # a cord of claws
        px, py = J['pelvis']; S.ellipse((px + 3.6, py + 1.8), 1.2, 1.6, 'silver', 3, **MT)                               # the flask
    def head(c): face(S, c, 'skin', 3, beard='hair', beard_tone=2, seed=752, age=0.3); hood_up(S, c, 'leather', 2, seed=753, peak=(-3.4, -5.4))
    def near_hand_under(S):
        UD.carry(S, 'hand_n'); glaive(S, J['ha_n'], gang, L=16, back=12)
    human(S, J, dict(torso=torso, near_hand_under=near_hand_under), head=head, legs='soot', boots='leather', arms='leather')
    return S


# ================================================================ the fourth: A the duellist (swift), B the hedge mage
def fourth_a():
    """Lisandre Vey, the duellist: a teal slashed doublet, a black half-cape on one shoulder, a cavalier hat with a long
    white feather; lunging, a rapier levelled at the dead, a parrying dagger held back in the other hand"""
    S = new(56, 50, k=K)
    J = J_(19, 48, lean=0.2, wide=1.55, el_n=(26, 25), ha_n=(31, 24.5), el_f=(14, 27), ha_f=(10.5, 25), head=(22.5, 12.5))
    soft_elbow(J, 'n'); soft_elbow(J, 'f')
    def back(S):
        cloak(S, (J['chest'][0] - 4.0, J['chest'][1] - 2.6), (J['chest'][0] + 1.8, J['chest'][1] - 2.8), (J['pelvis'][0] - 9, J['pelvis'][1] + 2),
              (J['pelvis'][0] - 2, J['pelvis'][1] + 4), 'black', 2, seed=761, ragged_hem=False, fly=2.4)
    def far_arm(S): UD.carry(S, 'hand_f'); dagger(S, J['ha_f'], -2.6)
    def torso(S):
        tunic(S, J, 'teal', 3, hem=4.5, w=7.2, seed=762, belt='leather', buckle='gold')
        cx, cy = J['chest']
        for i in range(3): S.stroke([(cx - 1.6 + i * 2.0, cy + 0.6), (cx - 1.2 + i * 2.0, cy + 4.6)], 0.6, 'gold', 2, **FL)   # the slashes
        S.poly([(cx - 1.2, cy - 2.4), (cx + 3.4, cy - 2.6), (cx + 1.2, cy - 0.6)], 'white', 4, **FL)                         # the falling band
    def head(c): face(S, c, 'skin', 3, seed=763, age=0.0); hair_cap(S, c, 'hair', 2, seed=764, long=3.0); cavalier(S, c, seed=765)
    def near_hand_under(S): UD.carry(S, 'hand_n'); rapier(S, J['ha_n'], -0.05, L=21)
    human(S, J, dict(back=back, far_arm=far_arm, torso=torso, near_hand_under=near_hand_under), head=head, legs='black', boots='leather', arms='teal')
    return S


def fourth_b():
    """Old Thessaly, the hedge mage: a patched moss-green coat to the knee, a wide drooping hood, grey braids; striding
    on a crooked staff with fire caught in its fork, a flame cupped in the other palm"""
    S = new(50, 52, k=K)
    J = J_(19, 50, lean=0.1, wide=1.15, el_n=(25, 32), ha_n=(29, 31.5), el_f=(24, 22), ha_f=(28.5, 18.5), head=(21.5, 13.5))
    soft_elbow(J, 'n'); soft_elbow(J, 'f')
    def far_arm(S): UD.carry(S, 'hand_f'); staff_fire(S, (J['ha_f'][0] + 0.6, J['ha_f'][1] - 6.0), (J['ha_f'][0] - 1.8, 49.8), seed=771)
    def torso(S):
        tunic(S, J, 'moss', 3, hem=11.0, w=7.6, seed=772, belt='leather', flare=1.3)
        px, py = J['pelvis']; S.poly([(px - 2.0, py + 4.0), (px + 1.4, py + 3.6), (px + 1.0, py + 7.0), (px - 1.8, py + 7.2)], 'russet', 3, seed=773, **CL2)  # a patch
        S.ellipse((px + 4.0, py + 2.0), 1.4, 1.8, 'leather', 2, **CL2)                                                                       # a pouch
    def head(c):
        face(S, c, 'skin', 3, seed=774, age=0.9); x, y = c
        S.stroke([(x - 2.4, y + 1.0), (x - 2.8, y + 7.4)], 1.1, 'hair_grey', 3, **FL)
        hood_up(S, c, 'moss', 2, seed=775, peak=(-5.0, -4.0), deep=3.0)
    def near_arm(S):
        UD.carry(S, 'hand_n'); x, y = J['ha_n']; fire_still(S, (x + 1.2, y - 1.6), w=1.6, h=5.5, seed=776)
    human(S, J, dict(far_arm=far_arm, torso=torso, near_arm=near_arm), head=head, legs='wool', boots='leather', arms='moss')
    return S


DESIGNS = dict(knight=[knight_a, knight_b], inquisitor=[inquisitor_a, inquisitor_b], hunter=[hunter_a, hunter_b], fourth=[fourth_a, fourth_b])

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for u in sys.argv[2:] or list(DESIGNS):
        for i, fn in enumerate(DESIGNS[u]):
            img, em = render(fn()); n = f'{u}_{"AB"[i]}'
            f = fill_notches(img)
            if f: print(n, 'filled', f)
            img.save(f'{out}/{n}.png'); em.save(f'{out}/{n}_e.png')
