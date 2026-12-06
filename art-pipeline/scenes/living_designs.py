"""Frostgrave's living foes: two designs (A, B) for each of the 6 enemies and 2 bosses of region 1, drawn with the parts
in scenes/living.py. Drawn facing right under a mirrored light, flipped to face left on render.
usage: python scenes/living_designs.py <out dir> [unit ...]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixel.drawn import preview
from scenes.living import *
from scenes.living import _dir
import scenes.undead as UD

RAISED = False   # True: Sir Aldren raised into the legion (scenes/anim_aldren_raised_cfg.py): soul light in the helm's slit and the fuller


def J_(x, foot, h=1.0, lean=0.0, wide=1.0, **moves):
    J = stance(x, foot, h=h, lean=lean, wide=wide); J.update(moves); return J


# ================================================================ Militia Recruit (swarming): a pressed villager
def recruit_a():
    """a farmhand with a pitchfork levelled at the dead, knitted cap, patched tunic, bare forearms; leaning back,
    half ready to run"""
    S = new(46, 46); J = J_(18, 44, lean=-0.06, el_n=(20, 25), ha_n=(25, 26), el_f=(24, 23), ha_f=(29, 23.5), head=(19.5, 8.5))
    def back(S): pass
    def torso(S): tunic(S, J, 'wool', 3, hem=6, seed=3); S.pix([(16, 18), (17, 18), (16, 19)], 'linen', 3)   # a patch
    def head(c): face(S, c, 'skin', 3, mouth=True); wool_cap(S, c, 'crimson', 2, seed=4)
    def near_arm(S): UD.carry(S, 'hand_n'); pitchfork(S, J['ha_n'], -0.32, L=19, back=9)
    human(S, J, dict(torso=torso, near_arm=near_arm), head=head, legs='linen', boots='leather')
    return S


def recruit_b():
    """a woodcutter with his own axe and a pot-lid for a shield, a quilted jerkin a size too big, bare messy head"""
    S = new(46, 46); J = J_(19, 44, lean=0.04, el_n=(16, 24), ha_n=(13.5, 19.5), el_f=(25, 22), ha_f=(28.5, 24))
    def back(S): axe(S, J['ha_n'], -2.0, L=11)
    def torso(S): gambeson(S, J, 'linen', 2, w=8.6, hem=5.5, rows=3, seed=5); S.stroke([(J['pelvis'][0] - 4, J['pelvis'][1] - 0.5), (J['pelvis'][0] + 5.5, J['pelvis'][1] - 1)], 1.1, 'leather', 2, **FL)
    def head(c): face(S, c, 'skin', 3, mouth=True); hair_cap(S, c, 'hair_red', 3, seed=6)
    def front(S): shield_round(S, (30, 25), 5, 'wood', 2, rim='metal', boss='metal', seed=7)
    human(S, J, dict(back=back, torso=torso, front=front), head=head, legs='wool', boots='leather', arms='linen')
    return S


# ================================================================ Torchbearer (swarming): fire hurts the dead
def torchbearer_a():
    """a villager holding a torch high over his head, a cudgel in the other hand, a grey wool cowl round his shoulders"""
    S = new(46, 58); J = J_(19, 56, lean=0.05, el_n=(26.5, 27), ha_n=(28.5, 20.5), el_f=(25, 36), ha_f=(28.5, 40), head=(20, 20.5))
    def far_arm(S): UD.carry(S, 'hand_f'); mace(S, J['ha_f'], 0.35, L=8, r='wood', tone=3)
    def torso(S):
        tunic(S, J, 'wool', 3, hem=6, seed=8)
        fur_mantle(S, (J['chest'][0] + 0.5, J['chest'][1] + 0.5), 'wool_grey', 3, w=8, seed=9)
    def head(c): face(S, c, 'skin', 3, mouth='open'); hair_cap(S, c, 'hair', 2, seed=10)
    def near_arm(S): UD.carry(S, 'hand_n'); torch(S, J['ha_n'], ang=-1.4, L=9, seed=11, flame_h=10)
    human(S, J, dict(far_arm=far_arm, torso=torso, near_arm=near_arm), head=head, legs='wool_grey', boots='leather')
    return S


def torchbearer_b():
    """a charcoal burner thrusting a torch at the dead like a spear, a scarf over his mouth, a soot-black apron"""
    S = new(50, 48); J = J_(18, 46, lean=0.16, wide=1.15, el_n=(23, 22), ha_n=(29, 21.5), el_f=(26, 21), ha_f=(30.5, 21), head=(22, 10.5))
    def torso(S):
        tunic(S, J, 'wool', 2, hem=5, seed=12)
        cx, cy = J['chest']; px, py = J['pelvis']
        S.poly([(cx + 0.5, cy + 1), (cx + 5.5, cy + 0.5), (px + 6, py + 6.5), (px + 0.5, py + 7)], 'cloth', 3, **CL)        # the apron
    def head(c):
        face(S, c, 'skin', 3); hair_cap(S, c, 'hair', 2, seed=13)
        x, y = c; S.poly([(x - 1.2, y + 0.6), (x + 4.6, y + 0.4), (x + 4.4, y + 3.8), (x - 1.6, y + 4.4)], 'crimson', 2, **CL)   # the scarf
    def near_arm(S): torch(S, J['ha_n'], ang=-0.38, L=11, seed=14, flame_h=9, flame_w=2.4)
    human(S, J, dict(torso=torso, near_arm=near_arm), head=head, legs='wool', boots='leather', arms='wool')
    return S


# ================================================================ Pass Warden: crossbow from behind the line
def warden_a():
    """a gate warden aiming his crossbow: kettle hat, frost-blue quilted coat over mail, a bolt case at the hip"""
    S = new(48, 46); J = J_(18, 44, lean=0.02, el_n=(22, 21), ha_n=(25, 18.5), el_f=(24, 19.5), ha_f=(30, 18.5), head=(21, 9))
    def back(S): quiver(S, (13, 25), (13.5, 33), 'leather', n=3, fletch='linen')
    def torso(S):
        gambeson(S, J, 'frost', 2, w=8.8, hem=6.5, rows=4, seed=15)
        px, py = J['pelvis']; S.stroke([(px - 4.2, py - 0.4), (px + 5.8, py - 0.8)], 1.2, 'leather', 2, **FL)
        S.poly([(px - 4.6, py + 5.6), (px + 6.4, py + 5.2), (px + 6.4, py + 7), (px - 4.6, py + 7.4)], 'steel', 2, **MT)   # mail skirt
    def head(c): face(S, c, 'skin', 3, beard='hair', beard_tone=3); kettle_hat(S, c, 'steel', 3, rust=0.2, seed=16)
    def near_arm(S): UD.carry(S, 'hand_n'); crossbow(S, J['ha_n'], ang=-0.05, L=12, prod=9, loaded=UD.opt('loaded', True), spanned=UD.opt('spanned', 1.0), lever=UD.opt('lever', False))
    human(S, J, dict(back=back, torso=torso, near_arm=near_arm), head=head, legs='wool_grey', boots='leather', arms='frost')
    return S


def warden_b():
    """the warden at rest: crossbow on his shoulder, a big pavise with the Dawn sun slung on his back, a hooded cloak"""
    S = new(50, 48); J = J_(22, 46, lean=0.0, el_n=(22, 24), ha_n=(25.5, 18.5), el_f=(28, 26), ha_f=(30, 30))
    def back(S):
        shield_tower(S, 6, 14, 17, 36, 'frost', 2, trim='steel', seed=17); sun_emblem(S, (11.5, 22), 'gold', 3)
    def torso(S):
        gambeson(S, J, 'wool_grey', 3, w=8.4, hem=6.5, rows=3, seed=18)
        cloak(S, (J['chest'][0] - 4.5, J['chest'][1] - 1.5), (J['chest'][0] + 2, J['chest'][1] - 2), (J['pelvis'][0] - 5.5, J['pelvis'][1] + 9), (J['pelvis'][0] - 1, J['pelvis'][1] + 9.5), 'frost', 2, seed=19)
    def head(c): face(S, c, 'skin', 3, age=0.5); kettle_hat(S, c, 'steel', 3, rust=0.35, brim=5.8, seed=20)
    def near_arm(S): crossbow(S, J['ha_n'], ang=-2.1, L=12, prod=9, loaded=False)
    human(S, J, dict(back=back, torso=torso, near_arm=near_arm), head=head, legs='wool', boots='leather', arms='wool_grey')
    return S


# ================================================================ Snow Ranger (swift): white-cloaked archer of the high pass
def ranger_a():
    """drawing a longbow mid-stride, hood up, white cloak streaming behind, leaning into the shot"""
    S = new(52, 48); J = J_(20, 46, lean=0.2, wide=1.2, el_n=(17.5, 18), ha_n=(14, 16.5), el_f=(27, 16), ha_f=(33, 15.5), head=(24, 10))
    def back(S):
        cloak(S, (J['chest'][0] - 2, J['chest'][1] - 2), (J['chest'][0] + 4, J['chest'][1] - 2.5), (J['pelvis'][0] - 14, J['pelvis'][1] + 6),
              (J['pelvis'][0] - 2, J['pelvis'][1] + 9), 'white', 2, seed=21, fly=3.0)
        quiver(S, (15, 13), (13, 22), 'leather', n=3, fletch='linen')
    def far_arm(S): bow(S, J['ha_f'], (31.5, 5), (31.5, 26), string_pull=(14.5, 16.5), r='wood', tone=3)
    def torso(S): tunic(S, J, 'white', 3, hem=5, belt='leather', seed=22, flare=0.5)
    def head(c): face(S, c, 'skin', 3); hood_up(S, c, 'white', 3, seed=23)
    human(S, J, dict(back=back, far_arm=far_arm, torso=torso), head=head, legs='wool_grey', boots='leather', arms='white')
    return S


def ranger_b():
    """bow low with an arrow nocked, a fur mantle and frost-blue scarf, light boots; poised to sprint"""
    S = new(48, 48); J = J_(19, 46, lean=0.12, wide=1.1, el_n=(23, 26), ha_n=(28, 29), el_f=(24, 25), ha_f=(29, 28), head=(22, 10))
    def back(S):
        quiver(S, (16, 15), (13, 26), 'leather', n=3, fletch='white')
        cloak(S, (J['chest'][0] - 3, J['chest'][1] - 1.5), (J['chest'][0] + 2, J['chest'][1] - 2), (J['pelvis'][0] - 9, J['pelvis'][1] + 9),
              (J['pelvis'][0] - 1, J['pelvis'][1] + 10), 'white', 2, seed=24, fly=1.5)
    def torso(S):
        tunic(S, J, 'linen', 3, hem=5, seed=25)
        fur_mantle(S, (J['chest'][0] + 0.5, J['chest'][1] + 0.2), 'fur_grey', 3, w=8, seed=26)
    def head(c):
        face(S, c, 'skin', 3); hair_cap(S, c, 'hair', 3, seed=27, long=2)
        x, y = c; S.poly([(x - 2, y + 2.6), (x + 3.6, y + 3), (x + 3, y + 5), (x - 2.4, y + 5.2)], 'frost', 3, **CL)
    def far_arm(S):                                                       # animated only: a new arrow drawn from the quiver
        if UD.opt('hand_arrow', False):
            UD.carry(S, 'hand_f'); x, y = J['ha_f']; S.stroke([(x - 2.5, y + 2), (x + 5, y - 3)], 0.6, 'wood', 4, **FL); S.pix([(x + 5.4, y - 3.3)], 'steel', 5)
    def near_arm(S):
        UD.carry(S, 'hand_n')
        k = UD.opt('pull', 0.0); ux, uy = 8 / 8.14, 1.5 / 8.14; sp = (26 - ux * k, 29 - uy * k)   # the string drawn back along the arrow
        bow(S, J['ha_n'], (31.5, 20), (25, 38), string_pull=sp, r='wood', tone=3)
        if UD.opt('arrow', True):
            S.stroke([sp, (sp[0] + 8, sp[1] + 1.5)], 0.6, 'wood', 4, **FL); S.pix([(sp[0] + 8.5, sp[1] + 1.6)], 'steel', 5)
        if k > 1: S.ellipse((sp[0] + 0.3, sp[1] + 0.2), 1.3, 1.2, 'skin', 3, **SKN)        # the drawing hand, fingers on the string
    human(S, J, dict(back=back, far_arm=far_arm, torso=torso, near_arm=near_arm), head=head, legs='wool_grey', boots='leather', arms='linen')
    return S


# ================================================================ Holy Sister (warded): heals the living, burns the dead
def sister_a():
    """a sister of the Dawn in a white habit and frost-blue veil, a glowing prayer book in one hand, the other raised
    in blessing with light in the palm; a thin halo behind her head"""
    S = new(46, 50); J = J_(19, 48, lean=0.0, el_n=(23, 24), ha_n=(26.5, 19.5), el_f=(23, 29), ha_f=(26, 31), head=(21, 13))
    def back(S):
        x, y = J['head']; S.ellipse((x - 1, y - 1.5), 6.4, 6.6, 'glow_holy', 3, **GLOW((0, -1), (2, 3)))
        S.ellipse((x - 1, y - 1.5), 5.2, 5.4, 'void', 0, **FL)
    def torso(S):
        cx, cy = J['chest']; px, py = J['pelvis']
        UD.robe(S, (cx - 4.4, cy - 1.5), (cx + 5.2, cy - 2), (px - 7, 48.5), (px + 8.4, 48.5), 'white', 3, seed=28, ragged_hem=False, folds=4.5)
        S.stroke([(px - 4.5, py - 0.6), (px + 6, py - 1)], 0.9, 'linen', 2, **FL)
        S.stroke([(px + 2, py), (px + 2.6, py + 8)], 0.7, 'linen', 2, **FL)
        sun_emblem(S, (cx + 1.5, cy + 4.5), 'gold', 3, rays=False)
    def far_arm(S): holy_book(S, (J['ha_f'][0] + 0.5, J['ha_f'][1] - 0.5), 'crimson')
    def head(c): face(S, c, 'skin_pale', 3, brow=True); wimple(S, c, 'white', 4, 'frost', seed=29)
    def near_arm(S): holy_glow(S, (J['ha_n'][0] + 1.5, J['ha_n'][1] - 2.5), 2.2, (3, 5), n=3, seed=30)
    human(S, J, dict(back=back, torso=torso, far_arm=far_arm, near_arm=near_arm), head=head, legs='white', boots='cloth', arms='white')
    return S


def sister_b():
    """a sister with a tall staff crowned by a sun disc that burns with holy light, hood up, rope girdle. The staff is in
    her far (right) hand, behind her; the near (left) arm lies across the blue scapular, prayer beads hanging from it"""
    S = new(46, 56); J = J_(18, 54, lean=0.02, el_n=(16.5, 31), ha_n=(21.5, 30), el_f=(22, 29.5), ha_f=(24.6, 27.4), head=(20, 19))
    def far_arm(S):
        UD.carry(S, 'hand_f')
        shaft(S, (26.2, 54.2), (21.7, 7.0), 1.3, 'wood', 3)                    # held at her front, leaning back behind her head
        top = (21.5, 4.4); fl = UD.opt('flare', 0.0); lit = UD.opt('lit', 1.0)
        S.ellipse(top, 3.2, 3.2, 'gold', 2, **MT)
        if lit <= 0: S.pix([top], 'gold', 4)                                 # animated: the light gone out of it
        else: holy_glow(S, top, (2.0 + 0.5 * fl) * min(1.0, lit + 0.3), (3, 5) if lit >= 1 else (2, 4), n=UD.opt('motes', 4) if lit >= 1 else 0, seed=UD.opt('mseed', 33))
        for k in range(8 if lit >= 1 else 0):
            ang = k * math.pi / 4 + UD.opt('rays_turn', 0.0); R = 4.6 + 1.2 * fl
            S.pix([(top[0] + math.cos(ang) * R, top[1] + math.sin(ang) * R)], 'glow_holy', 3 if fl < 1 else 4)
            if fl >= 1: S.pix([(top[0] + math.cos(ang) * (R + 1.2), top[1] + math.sin(ang) * (R + 1.2))], 'glow_holy', 2 + (fl >= 2))
        if UD.opt('held', True): S.ellipse(J['ha_f'], 1.4, 1.3, 'skin_pale', 3, **SKN)   # the hand round the staff, in front of it
    def torso(S):
        cx, cy = J['chest']; px, py = J['pelvis']
        UD.robe(S, (cx - 4.4, cy - 1.5), (cx + 5.2, cy - 2), (px - 7.4, 54.5), (px + 8, 54.5), 'white', 3, seed=31, ragged_hem=False, folds=5)
        S.stroke([(px - 4.5, py - 0.6), (px + 6, py - 1)], 1.0, 'straw', 3, **FL); S.stroke([(px + 3, py), (px + 3.4, py + 9)], 0.8, 'straw', 3, **FL)
        S.poly([(cx - 3.6, cy - 1), (cx + 5, cy - 1.6), (cx + 5.6, cy + 6.4), (cx - 4, cy + 7.2)], 'frost', 3, **CL)            # a scapular
        sun_emblem(S, (cx + 1, cy + 1.8), 'gold', 3, rays=False)
    def head(c): face(S, c, 'skin_pale', 3); hood_up(S, c, 'white', 4, seed=32)
    def near_hand_under(S):
        UD.carry(S, 'arm_n'); x, y = J['el_n']; S.poly([(x - 1.6, y - 0.6), (x + 2.6, y - 0.2), (x + 1.6, y + 3.0), (x - 1.0, y + 2.6)], 'white', 2, **CL)   # the hanging sleeve
    def near_arm(S):
        UD.carry(S, 'hand_n'); x, y = J['ha_n']; S.pix([(x + 0.4, y + 1.6), (x + 1.0, y + 2.6)], 'wood', 4); S.pix([(x + 0.6, y + 3.7)], 'gold', 3)   # prayer beads
    human(S, J, dict(far_arm=far_arm, torso=torso, near_hand_under=near_hand_under, near_arm=near_arm), head=head, legs='white', boots='cloth',
          arms='white', skin='skin_pale')
    return S


# ================================================================ Frost Paladin (armored): heavy holy knight
def paladin_a():
    """full plate under a white tabard with the Dawn sun, a closed helm with a gold crest; a heater shield strapped to
    the near (left) arm, the arm showing between pauldron and shield; a flanged mace raised behind in the far hand"""
    S = new(50, 50); J = J_(20, 48, lean=0.04, wide=1.1, el_n=(19.5, 30), ha_n=(26, 28.5), el_f=(20, 13.5), ha_f=(15.5, 10.5), head=(21, 12))
    def far_arm(S): UD.carry(S, 'hand_f'); mace(S, J['ha_f'], -2.45, L=9, r='steel', tone=4)
    def torso(S): cuirass(S, J, 'steel', 3, w=9.4, seed=34)
    def skirt(S): tabard(S, J, 'white', 3, w=6.4, hem=9.5, trim='gold', seed=35, emblem=lambda S, c: sun_emblem(S, c, 'gold', 3))
    def head(c):
        def crest(S, b): S.poly([(b[0] - 1, b[1] + 0.5), (b[0] - 4.5, b[1] - 3.5), (b[0] - 2, b[1] - 5.5), (b[0] + 1.5, b[1] - 1)], 'gold', 3, **MT)
        great_helm(S, c, 'steel', 3, crest=crest, seed=37)
    def near_arm(S): pauldron(S, J['sh_n'], 'steel', 3, s=1.05, seed=38)
    def front(S):
        UD.carry(S, 'hand_n')
        if UD.opt('shield_flat', False):                                    # animated: fallen, lying flat on the ground (seen edge-on)
            x, y = J['ha_n'][0] + 1.5, J['ha_n'][1] - 0.4
            S.poly([(x - 6.5, y - 1.0), (x + 4.5, y - 1.2), (x + 7, y), (x + 4.5, y + 1.2), (x - 6.5, y + 1.0)], 'frost', 2, **MT)
            S.stroke([(x - 6.5, y - 1.1), (x + 4.5, y - 1.3), (x + 7, y - 0.1)], 0.7, 'gold', 3, **FL)
        else: heater(S, (31.5, 28.5), w=10, h=13, r='frost', tone=3, rim='gold', emblem=lambda S, c: sun_emblem(S, c, 'gold', 3), seed=39)
    human(S, J, dict(far_arm=far_arm, torso=torso, skirt=skirt, near_arm=near_arm, front=front), head=head,
          legs='steel', boots='steel', arms='steel', arm_w=1.3, couters='steel', greaves='steel')
    return S


def paladin_b():
    """a paladin standing guard, both gauntlets on the haft of a great war hammer planted head-down in front of him;
    an open bascinet over a hard, grey-bearded face, a short frost-blue cape"""
    S = new(52, 50); J = J_(19, 48, lean=0.0, wide=1.15, el_n=(24, 27), ha_n=(29, 26.5), el_f=(26, 26), ha_f=(30.5, 25), head=(21, 12))
    def back(S):
        cloak(S, (J['chest'][0] - 4.5, J['chest'][1] - 1.5), (J['chest'][0] + 1.5, J['chest'][1] - 2), (J['pelvis'][0] - 7, J['pelvis'][1] + 8),
              (J['pelvis'][0] - 1, J['pelvis'][1] + 9), 'frost', 2, seed=40)
    def far_leg(S): greave(S, J['kn_f'], J['an_f'], 'steel', 2)
    def torso(S):
        cuirass(S, J, 'steel', 3, w=9.6, seed=41)
        sun_emblem(S, (J['chest'][0] + 3, J['chest'][1] + 4), 'gold', 3)
        pauldron(S, J['sh_f'], 'steel', 2, s=1.0, seed=42)
    def near_leg(S): greave(S, J['kn_n'], J['an_n'], 'steel', 3)
    def head(c):
        aventail(S, c, 'steel', 2)
        face(S, c, 'skin', 3, beard='hair_grey', beard_tone=3, age=0.6)
        bascinet(S, c, 'steel', 3, seed=43)
    def near_hand_under(S): hammer_planted(S, (30, 25.5), (31.5, 48.5), 'steel', 3)
    def near_arm(S): pauldron(S, J['sh_n'], 'steel', 3, s=1.2, seed=44)
    human(S, J, dict(back=back, far_leg=far_leg, torso=torso, near_leg=near_leg, near_hand_under=near_hand_under, near_arm=near_arm), head=head,
          legs='steel', boots='steel', arms='steel')
    return S


# ================================================================ Huntmaster Brann, of the High Pass (mid boss, swift): calls the wolf pack
def huntmaster_a():
    """the hunter in his wolf-head hood, running in low with a boar spear levelled, the wolf hide flying behind,
    a hunting horn at his hip and a string of wolf teeth on his chest"""
    S = new(50, 48, k=1.3); J = J_(19, 46, lean=0.2, wide=1.25, el_n=(23, 27), ha_n=(27, 26.5), el_f=(27, 27.5), ha_f=(31.5, 26.1), head=(23, 11))
    def back(S):
        cloak(S, (J['chest'][0] - 2.5, J['chest'][1] - 2.5), (J['chest'][0] + 3, J['chest'][1] - 3), (J['pelvis'][0] - 13, J['pelvis'][1] + 3),
              (J['pelvis'][0] - 3, J['pelvis'][1] + 7), 'fur_grey', 2, seed=50, ragged_hem=True, fly=3.0)
    def torso(S):
        tunic(S, J, 'leather', 3, hem=5.5, w=7.4, seed=51, belt='wool')
        fur_mantle(S, (J['chest'][0] + 0.5, J['chest'][1] - 0.2), 'fur', 3, w=8.4, seed=52)
        cx, cy = J['chest']; S.pix([(cx + 1.5 + i * 1.3, cy + 3.2 + 0.25 * i) for i in range(4)], 'bone', 5)        # wolf teeth
        px, py = J['pelvis']; horn(S, (px - 2, py + 2.5))
    def head(c): face(S, c, 'skin', 3, beard='hair', beard_tone=3, seed=53); wolf_hood(S, c, 'fur_grey', 3, seed=54)
    def near_hand_under(S):
        UD.carry(S, 'hand_n'); a = -0.12; x, y = J['ha_n']; dx, dy = math.cos(a), math.sin(a)
        shaft(S, (x - dx * 12, y - dy * 12), (x + dx * 15, y + dy * 15), 1.3, 'wood', 3)
        tip = (x + dx * 21, y + dy * 21); spearhead(S, tip, a, L=6.5, w=3.0, r='steel', tone=3)
        cb = (x + dx * 14.6, y + dy * 14.6); S.stroke([(cb[0] - dy * 2, cb[1] + dx * 2), (cb[0] + dy * 2, cb[1] - dx * 2)], 0.9, 'steel', 2, **FL)   # the lugs
    human(S, J, dict(back=back, torso=torso, near_hand_under=near_hand_under), head=head, legs='wool_grey', boots='fur', arms='leather')
    return S


def huntmaster_b():
    """the hunter calling the pack: a great horn raised to his lips, a hand axe low in the other fist, bareheaded with
    a braided red beard, a bearskin over the shoulders"""
    S = new(48, 50, k=1.3); J = J_(19, 48, lean=-0.04, wide=1.15, el_n=(24, 22), ha_n=(25, 15.5), el_f=(25, 30), ha_f=(28.5, 34), head=(21, 12))
    def back(S):
        cloak(S, (J['chest'][0] - 4.5, J['chest'][1] - 2.5), (J['chest'][0] + 2.5, J['chest'][1] - 3), (J['pelvis'][0] - 8, J['pelvis'][1] + 9),
              (J['pelvis'][0] - 1, J['pelvis'][1] + 10), 'fur', 2, seed=55, ragged_hem=True, fly=1.0)
    def far_arm(S): axe(S, J['ha_f'], 0.75, L=9, r='steel', tone=3)
    def torso(S):
        gambeson(S, J, 'leather', 3, w=8.6, hem=6, rows=3, seed=56)
        fur_mantle(S, (J['chest'][0] + 0.2, J['chest'][1] - 0.6), 'fur', 3, w=9.4, seed=57)
        cx, cy = J['chest']; S.pix([(cx + 1.2 + i * 1.3, cy + 3.6 + 0.25 * i) for i in range(4)], 'bone', 5)
    def head(c):
        face(S, c, 'skin', 3, beard='hair_red', beard_tone=3, seed=58, mouth=False); hair_cap(S, c, 'hair_red', 3, seed=59, long=2.5)
        x, y = c; S.stroke([(x + 2.4, y + 5.6), (x + 2.6, y + 8.6)], 1.0, 'hair_red', 2, **FL); S.pix([(x + 2.6, y + 7.2)], 'gold', 3)   # the braid, a gold ring
    def near_arm(S): war_horn(S, (J['head'][0] + 4.2, J['head'][1] + 2.4), (J['head'][0] + 12.5, J['head'][1] - 6.5), bend=-2.6)
    human(S, J, dict(back=back, far_arm=far_arm, torso=torso, near_arm=near_arm), head=head, legs='wool', boots='fur', arms='leather')
    return S


# ================================================================ Sir Aldren, the Last Guard (region boss, armored): the pass's last knight
def aldren_a():
    """the last knight of the pass at his post, standing tall: full plate, a great helm ringed with a gold coronet, a
    ragged frost-blue surcoat with the Dawn sun; a greatsword planted point-down in the snow before him, both gauntlets
    on the pommel; the blade's fuller burns with holy light"""
    S = new(50, 52, k=1.45)
    J = J_(19, 50, h=1.08, lean=0.0, wide=1.0, head=(20.5, 11.5),
           kn_n=(17.5, 40.5), an_n=(15.5, 48.5), kn_f=(22, 40.5), an_f=(21.5, 48.5),
           el_n=(23, 27.5), ha_n=(29.6, 25.6), el_f=(25.5, 26.5), ha_f=(30.4, 25.2))
    def blade(S):
        flat = UD.opt('sword_flat', False)                                         # animated: lying on the ground, seen edge-on
        greatsword_planted(S, (30, 25.4), 50.2, 'steel', 3, w=1.6 if flat else 3.8, guard=1.0 if flat else 5.0, seed=65,
                           glow=('glow_soul' if RAISED else 'glow_holy') if UD.opt('lit', 1.0) > 0.5 else None)
    def back(S):
        cloak(S, (J['chest'][0] - 5, J['chest'][1] - 2), (J['chest'][0] + 2, J['chest'][1] - 2.5), (J['pelvis'][0] - 9, 50),
              (J['pelvis'][0] - 1, 50.5), 'frost', 2, seed=60, ragged_hem=True, fly=1.5)
        if UD.opt('sword_behind', False): UD.carry(S, 'hand_n'); blade(S)          # animated: wound up, the blade down his back
    def far_arm(S): pauldron(S, J['sh_f'], 'steel', 2, s=0.85, seed=63)           # tucked behind the cuirass
    def torso(S): cuirass(S, J, 'steel', 3, w=10, seed=61)
    def skirt(S): tabard(S, J, 'frost', 3, w=7, hem=9, trim='gold', seed=62, emblem=lambda S, c: sun_emblem(S, c, 'gold', 3))
    def head(c):
        def crown(S, b):
            x, y = b; S.poly([(x - 3.4, y + 2.4), (x + 4.4, y + 2.0), (x + 4.4, y + 1.0), (x + 3.6, y - 0.2), (x + 2.8, y + 0.9), (x + 0.6, y - 0.6),
                              (x - 1.4, y + 1.0), (x - 2.4, y - 0.2), (x - 3.4, y + 1.2)], 'gold', 3, **MT)     # a thin coronet
        lit = RAISED and UD.opt('lit', 1.0) > 0.5
        great_helm(S, c, 'steel', 3, crest=crown, seed=64, w=1.1, **(dict(slit='glow_soul', slit_tone=5, visor_glow='glow_soul') if lit else {}))
    def near_hand_under(S):
        if not UD.opt('sword_behind', False): UD.carry(S, 'hand_n'); blade(S)
    def near_arm(S): pauldron(S, J['sh_n'], 'steel', 3, s=1.2, seed=66)
    human(S, J, dict(back=back, far_arm=far_arm, torso=torso, skirt=skirt, near_hand_under=near_hand_under, near_arm=near_arm),
          head=head, legs='steel', boots='steel', arms='steel', arm_w=1.35, couters='steel', greaves='steel', greave_w=3.6)
    return S


def aldren_b():
    """the old knight bareheaded but for an open bascinet, grey-bearded and scarred, advancing behind a tall shield
    with the Dawn sun, his sword levelled over its rim; the blade's edge glows with holy light; a grey fur mantle"""
    S = new(54, 52, k=1.45); J = J_(20, 50, lean=0.06, wide=1.2, el_n=(25, 32), ha_n=(28, 33), el_f=(26, 24), ha_f=(30.5, 23.5), head=(22, 13))
    def back(S):
        cloak(S, (J['chest'][0] - 5, J['chest'][1] - 2), (J['chest'][0] + 2, J['chest'][1] - 2.5), (J['pelvis'][0] - 10, 49),
              (J['pelvis'][0] - 1, 50), 'frost', 2, seed=67, ragged_hem=True, fly=2.0)
    def far_arm(S):
        x, y = J['ha_f']; sword(S, (x, y), -0.12, L=15, w=2.6, r='steel', tone=3, seed=68)
        dx, dy = math.cos(-0.12), math.sin(-0.12); S.stroke([(x + dx * 4, y + dy * 4 - 0.6), (x + dx * 16, y + dy * 16 - 0.6)], 0.6, 'glow_holy', 4, **FL)
    def far_leg(S): greave(S, J['kn_f'], J['an_f'], 'steel', 2, w=3.6)
    def torso(S):
        cuirass(S, J, 'steel', 3, w=10, seed=69)
        fur_mantle(S, (J['chest'][0] + 0.2, J['chest'][1] - 0.6), 'fur_grey', 3, w=9.6, seed=70)
        pauldron(S, J['sh_f'], 'steel', 2, s=1.1, seed=71)
    def near_leg(S): greave(S, J['kn_n'], J['an_n'], 'steel', 3, w=3.6)
    def head(c):
        aventail(S, c, 'steel', 2)
        face(S, c, 'skin', 3, beard='hair_grey', beard_tone=4, age=0.9, seed=72)
        x, y = c; S.stroke([(x + 1.0, y - 2.6), (x + 2.2, y + 1.0)], 0.6, 'skin', 1, **FL)              # an old scar across the eye
        bascinet(S, c, 'steel', 3, seed=73)
    def near_arm(S): pauldron(S, J['sh_n'], 'steel', 3, s=1.3, seed=74)
    def front(S):
        shield_tower(S, 27, 25, 37.5, 46, 'frost', 3, trim='gold', seed=75); sun_emblem(S, (32.3, 33), 'gold', 3)
    human(S, J, dict(back=back, far_arm=far_arm, far_leg=far_leg, torso=torso, near_leg=near_leg, near_arm=near_arm, front=front),
          head=head, legs='steel', boots='steel', arms='steel')
    return S


DESIGNS = dict(recruit=[recruit_a, recruit_b], torchbearer=[torchbearer_a, torchbearer_b], warden=[warden_a, warden_b],
               ranger=[ranger_a, ranger_b], sister=[sister_a, sister_b], paladin=[paladin_a, paladin_b],
               huntmaster=[huntmaster_a, huntmaster_b], aldren=[aldren_a, aldren_b])

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for u in sys.argv[2:] or list(DESIGNS):
        for i, fn in enumerate(DESIGNS[u]):
            img, em = render(fn()); n = f'{u}_{"AB"[i]}'
            img.save(f'{out}/{n}.png'); em.save(f'{out}/{n}_e.png')
