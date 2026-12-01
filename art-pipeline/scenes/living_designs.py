"""Frostgrave's living foes: two designs (A, B) for each of the 6 enemies and 2 bosses of region 1, drawn with the parts
in scenes/living.py. Drawn facing right under a mirrored light, flipped to face left on render.
usage: python scenes/living_designs.py <out dir> [unit ...]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixel.drawn import preview
from scenes.living import *
from scenes.living import _dir
import scenes.undead as UD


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
    def near_arm(S): pitchfork(S, J['ha_n'], -0.32, L=19, back=9)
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
    S = new(46, 52); J = J_(19, 50, lean=0.05, el_n=(21, 23), ha_n=(23, 16), el_f=(25, 30), ha_f=(28.5, 34), head=(20, 14.5))
    def far_arm(S): mace(S, J['ha_f'], 0.35, L=8, r='wood', tone=3)
    def torso(S):
        tunic(S, J, 'wool', 3, hem=6, seed=8)
        fur_mantle(S, (J['chest'][0] + 0.5, J['chest'][1] + 0.5), 'wool_grey', 3, w=8, seed=9)
    def head(c): face(S, c, 'skin', 3, mouth='open'); hair_cap(S, c, 'hair', 2, seed=10)
    def near_arm(S): torch(S, J['ha_n'], ang=-1.45, L=9, seed=11, flame_h=7)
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
    def near_arm(S): torch(S, J['ha_n'], ang=-0.38, L=11, seed=14, flame_h=6)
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
    def head(c): face(S, c, 'skin', 3, beard='hair', beard_tone=2); kettle_hat(S, c, 'steel', 3, rust=0.2, seed=16)
    def near_arm(S): crossbow(S, J['ha_n'], ang=-0.05, L=12, prod=9)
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
        quiver(S, (15, 13), (13, 22), 'leather', n=3, fletch='crimson')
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
    def near_arm(S):
        bow(S, J['ha_n'], (31.5, 20), (25, 38), string_pull=(26, 29), r='wood', tone=3)
        S.stroke([(26, 29), (34, 30.5)], 0.6, 'wood', 4, **FL); S.pix([(34.5, 30.6)], 'steel', 5)
    human(S, J, dict(back=back, torso=torso, near_arm=near_arm), head=head, legs='wool_grey', boots='leather', arms='linen')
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
    """a sister with a tall staff crowned by a sun disc that burns with holy light, hood up, rope girdle"""
    S = new(46, 56); J = J_(18, 54, lean=0.02, el_n=(22, 30), ha_n=(25, 27), el_f=(23, 33), ha_f=(25.5, 35), head=(20, 19))
    def back(S): pass
    def torso(S):
        cx, cy = J['chest']; px, py = J['pelvis']
        UD.robe(S, (cx - 4.4, cy - 1.5), (cx + 5.2, cy - 2), (px - 7.4, 54.5), (px + 8, 54.5), 'white', 3, seed=31, ragged_hem=False, folds=5)
        S.stroke([(px - 4.5, py - 0.6), (px + 6, py - 1)], 1.0, 'straw', 3, **FL); S.stroke([(px + 3, py), (px + 3.4, py + 9)], 0.8, 'straw', 3, **FL)
        S.poly([(cx - 3.6, cy - 1), (cx + 5, cy - 1.6), (cx + 5.6, cy + 4.6), (cx - 4, cy + 5.4)], 'frost', 3, **CL)            # a scapular
        sun_emblem(S, (cx + 1, cy + 2), 'gold', 3, rays=False)
    def head(c): face(S, c, 'skin_pale', 3); hood_up(S, c, 'white', 4, seed=32)
    def near_arm(S):
        x, y = J['ha_n']; shaft(S, (x - 0.5, y + 24), (x + 0.6, y - 18), 1.3, 'wood', 3)
        top = (x + 0.7, y - 20.5)
        S.ellipse(top, 3.2, 3.2, 'gold', 2, **MT); holy_glow(S, top, 2.0, (3, 5), n=4, seed=33)
        for a in range(8):
            ang = a * math.pi / 4; S.pix([(top[0] + math.cos(ang) * 4.6, top[1] + math.sin(ang) * 4.6)], 'glow_holy', 3)
    human(S, J, dict(back=back, torso=torso, near_arm=near_arm), head=head, legs='white', boots='cloth', arms='white')
    return S


# ================================================================ Frost Paladin (armored): heavy holy knight
def paladin_a():
    """full plate under a frost-blue tabard with the Dawn sun, a closed helm with a gold crest, heater shield and a
    flanged mace raised to strike"""
    S = new(50, 50); J = J_(20, 48, lean=0.04, wide=1.1, el_n=(17, 24), ha_n=(15, 17), el_f=(27, 26), ha_f=(30, 29), head=(21, 12))
    def back(S): mace(S, J['ha_n'], -1.9, L=10, r='steel', tone=4)
    def far_leg(S): greave(S, J['kn_f'], J['an_f'], 'steel', 2)
    def torso(S):
        cuirass(S, J, 'steel', 3, w=9.4, seed=34)
        tabard(S, J, 'frost', 3, w=6.4, hem=9.5, trim='gold', seed=35, emblem=lambda S, c: sun_emblem(S, c, 'gold', 3))
        pauldron(S, J['sh_f'], 'steel', 2, s=1.0, seed=36)
    def near_leg(S): greave(S, J['kn_n'], J['an_n'], 'steel', 3)
    def head(c):
        def crest(S, b): S.poly([(b[0] - 1, b[1] + 0.5), (b[0] - 4.5, b[1] - 3.5), (b[0] - 2, b[1] - 5.5), (b[0] + 1.5, b[1] - 1)], 'gold', 3, **MT)
        great_helm(S, c, 'steel', 3, crest=crest, seed=37)
    def near_arm(S): pauldron(S, J['sh_n'], 'steel', 3, s=1.15, seed=38)
    def front(S): heater(S, (31, 28), w=10, h=13, r='frost', tone=3, rim='gold', emblem=lambda S, c: sun_emblem(S, c, 'gold', 3), seed=39)
    human(S, J, dict(back=back, far_leg=far_leg, torso=torso, near_leg=near_leg, near_arm=near_arm, front=front), head=head,
          legs='steel', boots='steel', arms='steel')
    return S


def paladin_b():
    """a paladin with a two-handed war hammer on the shoulder, an open bascinet showing a hard, bearded face, a short
    frost-blue cape, plate gauntlets"""
    S = new(52, 50); J = J_(21, 48, lean=0.0, wide=1.15, el_n=(24, 24), ha_n=(27, 20), el_f=(27, 24), ha_f=(30, 21), head=(22, 12))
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
        face(S, c, 'skin', 3, beard='hair_grey', beard_tone=3, age=0.6)
        x, y = c
        plate(S, [(x - 4.6, y + 3.6), (x - 4.8, y - 2), (x - 3, y - 5.6), (x + 1, y - 6.4), (x + 4, y - 5), (x + 4.4, y - 2.6), (x + 1.4, y - 2.8),
                  (x - 0.4, y - 0.6), (x - 0.8, y + 3.8)], 'steel', 3, seed=43)
        S.poly([(x - 4.6, y + 3), (x + 2.6, y + 5.2), (x + 2, y + 7), (x - 4.6, y + 6.4)], 'steel', 2, **MT)          # mail aventail
    def near_arm(S):
        pauldron(S, J['sh_n'], 'steel', 3, s=1.2, seed=44)
        warhammer(S, J['ha_n'], -2.35, L=14, r='steel', tone=3)
    human(S, J, dict(back=back, far_leg=far_leg, torso=torso, near_leg=near_leg, near_arm=near_arm), head=head,
          legs='steel', boots='steel', arms='steel')
    return S


DESIGNS = dict(recruit=[recruit_a, recruit_b], torchbearer=[torchbearer_a, torchbearer_b], warden=[warden_a, warden_b],
               ranger=[ranger_a, ranger_b], sister=[sister_a, sister_b], paladin=[paladin_a, paladin_b])

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for u in sys.argv[2:] or list(DESIGNS):
        for i, fn in enumerate(DESIGNS[u]):
            img, em = render(fn()); n = f'{u}_{"AB"[i]}'
            img.save(f'{out}/{n}.png'); em.save(f'{out}/{n}_e.png')
