"""Three designs for each undead unit (A, B, C), drawn with the parts in scenes/undead.py.
usage: python scenes/undead_designs.py <out dir> [unit ...]"""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixel.drawn import preview
from scenes.undead import *
from scenes.undead import _dir
from scenes.necro2d import ragged
from scenes.necro3 import tatters, flame, charms

PAL['linen'] = ('#2a2622', '#4a443c', '#6e665a', '#948a7a', '#bab0a0')


# ================================================================ skeleton thrall: cheap bones that hold the line
def thrall_a():
    """bare bones, hunched and eager: a rusted cleaver, a plum rag at the hips and a scarf streaming back"""
    S = new(40, 46); J = stance(19, 44, lean=0.25)
    J.update(ha_n=(25, 26), el_n=(19, 25), ha_f=(28, 22.5), el_f=(25, 19))
    def back(S):
        carry(S, 'flag', anchor=(21, 13.5), on='chest', L=15, cloth=True)
        S.stroke([(21, 13.5), (15, 13), (10, 15.5), (6, 14)], [2.4, 2, 1.5, 0.8], 'plum', 3, **CL)
    def front(S):
        carry(S, 'hand_n')
        sword(S, J['ha_n'], -0.45, L=7, w=3.2, r='metal', tone=3, rust=0.8, guard=False)
    def torso(S):
        tatter_cloth(S, [(14.5, 24), (23.5, 23.5), (24, 27)] + ragged((24, 31), (14, 31), 3, 3, 5) + [(14, 27)], 'plum', 2, seed=3)
        S.stroke([(14.5, 24.5), (23.5, 24)], 0.9, 'leather', 3, **FL)
    def head(S):
        S.stroke([(18, 13.8), (24, 13.5)], 1.6, 'plum', 3, **FL)
    skeleton(S, J, layers=dict(back=back, torso=torso, head=head, near_arm=front))
    motes(S, (6, 30, 34, 45), 5, 9, tones=(1, 2))
    return S


def thrall_b():
    """in a torn burial shroud, a femur for a club raised over the shoulder"""
    S = new(40, 46); J = stance(19, 44, lean=0.1, wide=0.9)
    J.update(el_n=(15, 20), ha_n=(17, 14), ha_f=(27, 25), el_f=(24, 20))
    def club(S):
        carry(S, 'hand_n')
        bone(S, (16.5, 14.5), (11, 4), 2.6, 3); S.ellipse((11, 4), 2.2, 1.9, 'bone', 3, **BNS); S.ellipse((12.5, 3.2), 1.4, 1.4, 'bone', 4, **BNS)
    def back(S):
        if not opt('wfront', False): club(S)
    def front(S):
        if opt('wfront', False): club(S)
    def torso(S):
        tatter_cloth(S, [(15, 12), (22, 10), (26, 14), (25.5, 22)] + ragged((25, 26), (14, 28), 4, 3, 6) + [(13.5, 20)], 'linen', 2, seed=7)
        carry(S, 'ribs')
        S.poly([(18, 14), (23, 12.5), (24, 17), (20, 19.5)], 'void', 1, **FL)
        ribcage(S, (18.5, 13.5), (19, 21), w=5, n=3, soul=opt('soul', True))
        uncarry(S)
        stitches(S, [(15, 21), (25, 19)], 'linen', 1, 2)
    skeleton(S, J, layers=dict(back=back, torso=torso, front=front), ribs=False)
    motes(S, (4, 30, 36, 45), 4, 11, tones=(1, 2))
    return S


def thrall_c():
    """a risen gravedigger: a shovel across the body, a broken manacle and chain, a rag tied over the skull"""
    S = new(46, 46); J = stance(20, 44, lean=0.15)
    J.update(ha_n=(21.5, 26.5), el_n=(17.5, 25), ha_f=(28, 16.5), el_f=(27, 22))
    def shovel(S):
        carry(S, 'hand_n')
        shaft(S, (13, 41), (32.5, 11), 1.6, 'wood', 3)
        S.stroke([(11, 40), (13.5, 43.5)], 1.1, 'wood', 2, **FL); S.stroke([(11, 40), (15, 38.5)], 1.1, 'wood', 2, **FL)
        S.stroke([(13.5, 43.5), (15, 38.5)], 1.1, 'wood', 3, **FL)
        d, n, b = (0.545, -0.838), (0.838, 0.545), (32.5, 11)
        P = lambda u, v: (b[0] + d[0] * u + n[0] * v, b[1] + d[1] * u + n[1] * v)
        S.stroke([P(-1, 0), P(2.5, 0)], 2.2, 'metal', 2, **MT)
        S.poly([P(2, -3.6), P(9.5, -3.6), P(12.5, 0), P(9.5, 3.6), P(2, 3.6)], 'metal', 3, **MT,
               tex=[dict(kind='alt', ramp='rust', scale=1.2, thr=1.05)])
        S.stroke([P(2.6, -3), P(9.4, -3.1), P(12, -0.2)], 0.8, 'silver', 5, **FL)
        S.stroke([P(2, -3.6), P(2, 3.6)], 1.0, 'metal', 2, **FL); S.pix([P(5, 1.5)], 'rust', 3)
    def back(S):
        if wlayer() == 'back': shovel(S)
    def far_arm(S):
        carry(S, 'pt', j='el_f')
        S.ellipse((27, 22), 1.6, 1.3, 'metal', 2, **MT)
    def near_leg(S):                                    # animated: the shovel across the front, the far hand over it
        if wlayer() == 'mid':
            shovel(S); carry(S, 'pt', j='ha_f'); hand_bone(S, J['ha_f'], 2)
    def front(S):
        carry(S, 'pt', j='ha_n')
        S.ellipse((19.5, 26), 1.8, 1.4, 'metal', 2, **MT)
        carry(S, 'flag', anchor=(19, 27.5), on='pt', j='ha_n', L=6, hang=True)
        chain(S, [(19, 27.5), (18, 31), (19.5, 34)], 'metal', 3, 1)
        if wlayer() == 'front': shovel(S)
    def head(S):
        x, y = J['head']
        S.poly([(x - 4.5, y - 2), (x - 2, y - 5.2), (x + 2.5, y - 5), (x + 3.5, y - 3), (x - 1, y - 2.5), (x - 4, y + 0.5)], 'cloth', 3, **CL,
               tex=[dict(kind='folds', sx=1, sy=2, thr=0.9)])
        carry(S, 'flag', anchor=(x - 4, y - 0.5), on='head', L=6)
        S.stroke([(x - 4, y - 0.5), (x - 7, y + 1.5), (x - 8, y + 4)], [1.2, 0.9, 0.6], 'cloth', 2, **FL)
    def torso(S):
        S.stroke([(15, 24.5), (23.5, 24)], 1.1, 'leather', 2, **FL); S.pix([(20, 24)], 'metal', 4)
    skeleton(S, J, layers=dict(back=back, far_arm=far_arm, torso=torso, near_leg=near_leg, head=head, front=front))
    return S


from scenes.necro2d import skull as skull_front


# ================================================================ skeleton warrior: rusted helm, honest blade
def warrior_a():
    """a legionnaire: kettle helm, round shield painted with a plum skull, short sword cocked back to strike"""
    S = new(44, 46); J = stance(20, 44, lean=0.12)
    J.update(el_n=(12.5, 17.5), ha_n=(11.5, 11), el_f=(26, 19), ha_f=(29, 22))
    def back(S):
        sword(S, (11.5, 11), -2.3, L=11, w=2.6, r='silver', tone=3, rust=0.3)
    def torso(S):
        tatter_cloth(S, [(17, 14), (24, 13.5), (24.5, 30)] + ragged((24.5, 34), (17.5, 34), 2, 3, 8) + [(17, 30)], 'plum', 2, seed=8)
        S.stroke([(16.5, 24.5), (25, 24)], 1.2, 'leather', 2, **FL); S.pix([(21, 24)], 'gold', 3)
    def head(S):
        kettle_helm(S, J['head'], 'metal', 3, rust=0.5)
    def near_arm(S):
        plate(S, [(16, 12.8), (19.8, 12), (21.2, 14.8), (18.5, 16.6), (15.8, 15.6)], 'metal', 3, rivets=[(18, 13.6)], rust=0.4, seed=4)
    def front(S):
        def em(S, c): skull_front(S, (c[0] + 0.5, c[1] + 0.5), 5, r='bone', tone=4)
        shield_round(S, (31, 23), 7, 'plum', 2, rim='metal', boss='metal', seed=5)
        skull_front(S, (31.5, 23.5), 5, r='bone', tone=4)
    skeleton(S, J, layers=dict(back=back, torso=torso, head=head, near_arm=near_arm, front=front))
    return S


def warrior_b():
    """a fallen knight: a great helm crowned with soul fire, a breastplate, a longsword held two-handed on the diagonal, a torn cape"""
    S = new(46, 48); J = stance(20, 46, lean=0.05, wide=1.1)
    J.update(el_n=(17, 22), ha_n=(22, 25.5), el_f=(28.5, 19.5), ha_f=(24.2, 22))
    def blade(S):
        carry(S, 'hand_n')
        sword(S, (24.2, 22), -1.0, L=22, w=3.8, r='silver', tone=3)
        S.stroke([(20.8, 27.2), (24, 22.3)], 1.5, 'leather', 2, **FL); S.ellipse((20.6, 27.6), 1.2, 1.2, 'gold', 3, **MT)
        S.stroke([(23.2, 19.6), (28.8, 23.2)], 1.5, 'gold', 3, **FL); S.pix([(23, 19.4), (29, 23.4)], 'gold', 4)
        S.ellipse((22, 25.5), 1.7, 1.6, 'silver', 2, **MT); S.ellipse((24.4, 22.3), 1.7, 1.6, 'silver', 3, **MT)
    def back(S):
        carry(S, 'flag', anchor=(19.5, 14.5), on='chest', L=26, cloth=True)
        tatter_cloth(S, [(17, 15), (22, 14), (20, 30), (14, 42)] + ragged((14, 43), (6, 40), 3, 3, 12) + [(9, 28)], 'cloth', 2, seed=12)
        if opt('wback', False): blade(S)
    def torso(S):
        carry(S, 'chest')
        plate(S, [(16.5, 16), (25, 15), (27, 20), (25, 26), (18, 26.5), (16, 21)], 'silver', 2, rivets=[(18, 17), (25, 16.5)], seed=13)
        S.stroke([(17.5, 21), (25.5, 20.5)], 0.8, 'silver', 1, **FL)
        S.pix([(22, 22)], 'glow_soul', 4)
        carry(S, 'sh_f')
        plate(S, [(23.5, 14), (27.5, 13.5), (30, 16.5), (29, 19.5), (25, 19)], 'silver', 3, rivets=[(27.5, 15)], seed=17)
        S.stroke([(24.5, 18.6), (29, 19)], 0.8, 'silver', 1, **FL)
    def head(S):
        x, y = J['head']
        plate(S, [(x - 4.5, y - 4.5), (x + 4, y - 5), (x + 5, y + 2.5), (x + 3, y + 5), (x - 4, y + 5), (x - 5, y)], 'silver', 3, seed=14)
        S.stroke([(x - 2, y - 0.5), (x + 4.5, y - 0.5)], 1.1, 'void', 0, **FL); S.pix([(x + 1, y - 0.5), (x + 3.5, y - 0.5)], 'glow_soul' if opt('eyes', 1) else 'void', 5 if opt('eyes', 1) else 0)
        S.stroke([(x + 2.5, y + 1.5), (x + 2.5, y + 4)], 0.8, 'void', 0, **FL)
        soul_fire(S, (x - 0.5, y - 4.5), h=7, w=2.2, seed=15)
    def front(S):
        if not opt('wback', False): blade(S)
    skeleton(S, J, layers=dict(back=back, torso=torso, head=head, front=front))
    motes(S, (14, 0, 30, 10), 5, 16)
    return S


def warrior_c():
    """a reaver: horned helm, a fur mantle, a bearded axe cocked back over the shoulder, a small buckler and a mail skirt"""
    S = new(48, 46); J = stance(24, 44, lean=0.18, wide=1.15)
    J.update(el_n=(18, 15), ha_n=(15, 10), el_f=(30, 20), ha_f=(33, 24))
    def axe(S):
        carry(S, 'hand_n')
        shaft(S, (18, 13.5), (8.5, 1.5), 1.5, 'wood', 3)
        S.poly([(10.5, 1), (5.5, 0), (2.5, 3), (3, 8.5), (6, 9.5), (7.5, 5.5), (10.5, 4.5)], 'metal', 3, **MT,
               tex=[dict(kind='alt', ramp='rust', scale=1.2, thr=0.75)])
        S.stroke([(5, 0.4), (2.8, 3.2), (3.3, 8)], 0.8, 'silver', 4, **FL)
    def back(S):
        if not opt('wfront', False): axe(S)
    def torso(S):
        S.poly([(19.5, 25), (29, 24.5), (30.5, 31)] + ragged((30.5, 32), (19, 32), 3, 2, 18) + [(19, 31)], 'metal', 2, **MT,
               tex=[dict(kind='mottle', scale=0.8, thr=0.6)])
        S.stroke([(19.5, 25), (29, 24.5)], 1.2, 'leather', 3, **FL); S.pix([(24, 24.8)], 'gold', 3)
    def head(S):
        x, y = J['head']
        S.stroke([(x - 3.5, y - 3), (x - 7.5, y - 3.5), (x - 9.5, y - 6.5), (x - 9, y - 9.5)], [2.3, 1.9, 1.3, 0.6], 'bone', 2, **BNS)
        S.stroke([(x + 3, y - 4), (x + 7, y - 5), (x + 9, y - 8), (x + 8.5, y - 11)], [2.3, 1.9, 1.3, 0.6], 'bone', 3, **BNS)
        plate(S, [(x - 4.5, y - 1.5), (x - 3, y - 5), (x + 1, y - 6), (x + 4, y - 4.5), (x + 4.5, y - 1.5)], 'metal', 2, seed=19)
        S.stroke([(x + 0.5, y - 5.5), (x + 0.5, y + 1.5)], 1.0, 'metal', 3, **FL)
    def near_arm(S):
        carry(S, 'chest', id='mantle')
        S.poly([(16, 15)] + ragged((17, 19), (31, 17.5), 4, 2, 21) + [(31.5, 14.5), (29, 12), (21, 11.5)], 'leather', 2, **CL,
               tex=[dict(kind='folds', sx=1, sy=2.5, thr=0.55)])
        S.stroke([(18, 13), (29, 12.3)], 1.1, 'leather', 4, **FL)
    def front(S):
        carry(S, 'hand_f')
        shield_round(S, (34.5, 24), 4.2, 'metal', 2, rim='rust', boss='silver', seed=20)
        if opt('wfront', False): axe(S)
    skeleton(S, J, layers=dict(back=back, torso=torso, head=head, near_arm=near_arm, front=front))
    return S


# ================================================================ bone archer
def archer_a():
    """a hooded longbowman at full draw, the arrowhead burning with soul fire, a quiver of black-fletched arrows"""
    S = new(46, 46); J = stance(19, 44, lean=-0.05)
    J.update(el_n=(15, 17), ha_n=(21, 14.5), sh_f=(23, 13.5), el_f=(28, 14), ha_f=(33, 14.5))
    def back(S):
        carry(S, 'chest', id='quiver')
        S.poly([(13, 10), (16.5, 9), (18, 24), (14.5, 25)], 'leather', 2, **CL)
        for dx in (0, 1.5, 3): S.stroke([(13.5 + dx, 10), (12.5 + dx, 6)], 0.8, 'cloth', 4, **FL); S.pix([(12.5 + dx, 5.5)], 'plum', 3)
    def front(S):
        carry(S, 'hand_f'); pl = opt('pull', 0.0)
        bow(S, (33.5, 14.5), (32, 2), (32, 27), string_pull=opt('string', (21 - pl, 14.5)), r='wood', tone=3)
        if opt('arrow', True):
            S.stroke([(20 - pl, 14.5), (37 - pl, 14.5)], 0.8, 'wood', 3, **FL)
            S.pix([(37 - pl, 14.5), (38 - pl, 14.5)], 'metal', 4); soul_fire(S, (38.5 - pl, 15), h=4, w=1.6, seed=21)
    def head(S):
        x, y = J['head']
        tatter_cloth(S, [(x - 5, y + 4), (x - 5.5, y - 2), (x - 2, y - 6), (x + 3, y - 5.5), (x + 4.5, y - 2.5), (x + 1, y - 3.5), (x - 1, y + 3)], 'slate', 2, seed=22)
        carry(S, 'flag', anchor=(x - 2, y + 4), on='chest', L=9, cloth=True)
        tatter_cloth(S, [(x - 6, y + 2), (x - 2, y + 4), (x + 2, y + 6), (x - 1, y + 10)] + ragged((x - 1, y + 10), (x - 8, y + 8), 3, 2, 23), 'slate', 2, seed=24)
    skeleton(S, J, layers=dict(back=back, head=head, front=front))
    return S


def archer_b():
    """a crossbowman: kettle helm, studded brigandine, a heavy crossbow levelled, a bolt with a bone point"""
    S = new(46, 46); J = stance(19, 44, lean=0.05)
    J.update(el_n=(16, 20), ha_n=(21, 22), el_f=(25, 20), ha_f=(29, 21))
    def torso(S):
        carry(S, 'chest')
        plate(S, [(15.5, 15), (24, 14), (26, 21), (24.5, 27), (16, 27.5), (15, 21)], 'leather', 2, rivets=[(17, 17), (20, 16.5), (23, 16), (18, 22), (22, 21.5)], seed=25)
    def head(S):
        kettle_helm(S, J['head'], 'metal', 3, rust=0.3)
    def front(S):
        carry(S, 'hand_n')
        S.poly([(16, 21), (32, 19.5), (32.5, 21.5), (17, 23.5)], 'wood', 3, **CL)
        S.stroke([(31.5, 14), (33, 20.5), (31.5, 27)], [1.2, 1.8, 1.2], 'metal', 3, **MT)
        S.stroke([(31.5, 14), opt('string', (25, 20.5)), (31.5, 27)], 0.6, 'bone', 4, **FL)
        if opt('arrow', True): S.stroke([(25, 20), (36, 19.5)], 0.9, 'wood', 4, **FL); S.pix([(36.5, 19.5), (37.5, 19.5)], 'bone', 5)
        S.pix([(30, 20)], 'gold', 4)
    skeleton(S, J, layers=dict(torso=torso, head=head, front=front))
    return S


def archer_c():
    """a bone bow: a bow made from a spine strung with sinew, a feather mantle, an arrow that is a burning bone shard"""
    S = new(46, 46); J = stance(19, 44, lean=0.0)
    J.update(el_n=(14.5, 17), ha_n=(20, 15), sh_f=(23, 13.5), el_f=(28, 13.5), ha_f=(32.5, 13))
    def back(S):
        carry(S, 'flag', anchor=(19, 12.5), on='chest', L=14, cloth=True)
        tatter_cloth(S, [(14, 13), (24, 12), (26, 18), (22, 26)] + ragged((22, 27), (11, 26), 4, 4, 26) + [(11, 18)], 'cloth', 3, seed=27)
    def front(S):
        carry(S, 'hand_f'); pl = opt('pull', 0.0)
        pts = [(31, 1), (34, 6), (35, 13), (34, 20), (31, 25)]
        for (a_, b_) in zip(pts, pts[1:]): S.stroke([a_, b_], 1.8, 'bone', 3, **BONE)
        for i, p in enumerate([(32.5, 3.5), (34.5, 9.5), (34.5, 16.5), (32.5, 22.5)]): S.pix([p], 'bone', 1)
        S.stroke([(31, 1), opt('string', (20 - pl, 14.5)) or (31, 13), (31, 25)], 0.6, 'sinew', 3, **FL)
        if opt('arrow', True):
            S.stroke([(19.5 - pl, 14.5), (37 - pl, 13)], 0.9, 'bone', 3, **FL); S.pix([(37.5 - pl, 13)], 'bone', 5)
            soul_fire(S, (37.5 - pl, 13.5), h=4.5, w=1.8, seed=28)
    def head(S):
        x, y = J['head']
        for i, (dx, dy) in enumerate(((-4, -3), (-2, -5), (0.5, -5.5), (3, -4.5))):
            S.stroke([(x + dx * 0.6, y + dy * 0.5), (x + dx, y + dy - 2)], [1.4, 0.6], 'cloth', 3 if i % 2 else 2, **FL)
        S.pix([(x - 1, y - 6), (x + 2, y - 6.5)], 'plum', 3)
    def near_arm(S):
        carry(S, 'chest', id='mantle')
        S.poly([(13.5, 13), (21, 11), (25, 13), (20, 17), (14, 18)], 'cloth', 2, **CL, tex=[dict(kind='folds', sx=1, sy=1.2, thr=0.5)])
        S.pix([(16, 15), (19, 14), (22, 13)], 'plum', 3)
    skeleton(S, J, layers=dict(back=back, head=head, near_arm=near_arm, front=front))
    return S


# ================================================================ bone spearman: long reach, strikes two in a line
def spearman_a():
    """a pikeman braced low, the pike levelled; nasal helm, a round shield slung on the back"""
    S = new(56, 46); J = stance(20, 44, lean=0.2, wide=1.25)
    J.update(el_n=(16, 22), ha_n=(19, 25), el_f=(26, 21), ha_f=(29, 22.5))
    def back(S):
        carry(S, 'chest', id='backshield')
        shield_round(S, (17.5, 19.5), 5.6, 'wood', 2, rim='metal', boss='metal', seed=30)
    def torso(S):
        carry(S, 'chest')
        S.stroke([(19.5, 13.2), (22, 17.5), (25.5, 24.5)], 1.5, 'leather', 4, **FL); S.pix([(22.2, 18.2), (22.8, 18.6)], 'metal', 5)
        uncarry(S)
        S.stroke([(17, 22.5), (21.5, 25.5)], 1.3, 'leather', 3, **FL)
    def front(S):
        carry(S, 'hand_n')
        shaft(S, (8, 28), (48, 20.5), 1.3, 'wood', 3)
        spearhead(S, (54, 19.5), -0.18, L=7, w=3, r='silver', tone=3)
        carry(S, 'flag', anchor=(46.5, 20.5), on='hand_n', L=4, hang=True)
        S.stroke([(46.5, 20.5), (47.5, 22), (46, 24.5)], [1, 0.8, 0.5], 'plum', 3, **FL)
    def head(S):
        x, y = J['head']; kettle_helm(S, (x, y), 'metal', 3, rust=0.2, w=0.85)
        S.stroke([(x + 2.2, y - 1), (x + 2.2, y + 2.5)], 1, 'metal', 3, **FL)
    skeleton(S, J, layers=dict(back=back, torso=torso, head=head, front=front))
    return S


def spearman_b():
    """a halberdier: crested helm, the halberd held high and slanting forward, a crimson pennant streaming back"""
    S = new(48, 52); shift(S, 0, 2); J = stance(20, 48, lean=0.08)
    J.update(el_n=(16, 23), ha_n=(21, 26), el_f=(25, 20), ha_f=(27, 16))
    X = lambda y: 16 + 19 * (48 - y) / 45                  # the shaft's x at height y
    if animating():                                         # animated, the halberd is in front: both hands close on the shaft
        move_hand(J, 'n', (X(26), 26)); move_hand(J, 'f', (X(16), 16))
    def halberd(S):
        carry(S, 'hand_n')
        shaft(S, (16, 48), (X(3), 3), 1.4, 'wood', 3)
        S.poly([(X(5), 5), (40, 3.5), (42, 8.5), (40.5, 13), (X(12.5), 12.5), (X(9) + 0.6, 9)], 'silver', 3, **MT)
        S.stroke([(40.3, 3.8), (42, 8.5), (40.6, 12.6)], 0.8, 'silver', 5, **FL)
        S.stroke([(X(4), 4), (X(14), 14)], 1.6, 'metal', 2, **MT); S.pix([(X(6), 6), (X(11), 11)], 'metal', 4)
        S.poly([(X(7.5), 7.5), (28, 6), (X(9.5), 9.5)], 'silver', 2, **FL)
        spearhead(S, (X(-2), -2), -1.17, L=5.5, w=2.6)
        carry(S, 'flag', anchor=(X(12), 12), on='hand_n', L=20, trail=0.85)
        S.poly([(33, 12), (24, 9), (18, 12), (13, 10), (16, 14), (23, 14.5), (32.5, 15)], 'crimson', 3, **CL)
    def back(S):
        if wlayer() == 'back': halberd(S)
    def near_leg(S):                                    # animated: the halberd across the front, the far hand over it
        if wlayer() == 'mid':
            halberd(S); carry(S, 'pt', j='ha_f'); hand_bone(S, J['ha_f'], 2)
    def front(S):
        if wlayer() == 'front': halberd(S)
    def head(S):
        x, y = J['head']; kettle_helm(S, (x, y), 'silver', 3, w=0.85)
        carry(S, 'flag', anchor=(x - 2, y - 5.5), on='head', L=7)
        S.stroke([(x - 2, y - 5.5), (x - 5, y - 7), (x - 8, y - 6)], [2, 1.6, 1], 'crimson', 3, **CL)
    def torso(S):
        tatter_cloth(S, [(16.5, 15), (24.5, 14), (25, 31)] + ragged((25, 35), (17, 35), 2, 3, 31) + [(16.5, 31)], 'crimson', 2, seed=32)
        S.stroke([(16.5, 26), (25, 25.5)], 1.1, 'leather', 2, **FL)
    skeleton(S, J, layers=dict(back=back, torso=torso, near_leg=near_leg, head=head, front=front))
    return S


def spearman_c():
    """a bone lancer mid-lunge: a femur spear with a jagged jawbone blade wrapped in plum cloth, a skull mask with a plume"""
    S = new(56, 46); J = stance(19, 44, lean=0.38, wide=1.4)
    J.update(el_n=(19, 22), ha_n=(24, 23), el_f=(29, 19), ha_f=(33, 20))
    def front(S):
        carry(S, 'hand_n')
        S.stroke([(10, 26.5), (44, 18.5)], 2.0, 'bone', 3, **BONE)
        S.ellipse((10, 26.5), 1.8, 1.6, 'bone', 3, **BONE)
        d = (0.973, -0.229); n = (0.229, 0.973); b = (43.5, 18.6)
        P = lambda u, v: (b[0] + d[0] * u + n[0] * v, b[1] + d[1] * u + n[1] * v)
        S.poly([P(0, -2.2), P(6, -1.8), P(12.5, 0), P(7, 1.6), P(6, 2.6), P(4.5, 1.8), P(3, 2.8), P(1.5, 2), P(0, 2.4)], 'bone', 4, **BNS)
        S.stroke([P(1, -1.4), P(11.5, -0.1)], 0.7, 'bone', 5, **FL)
        S.pix([P(4.2, 0.4), P(6.6, 0.3)], 'void', 1)
        S.stroke([(41, 17.5), (43, 21)], 1.8, 'plum', 3, **FL)
        carry(S, 'flag', anchor=(42, 21), on='hand_n', L=6, hang=True)
        S.stroke([(42, 21), (40, 25), (38.5, 26)], [1, 0.7, 0.4], 'plum', 2, **FL)
    def head(S):
        x, y = J['head']
        carry(S, 'flag', anchor=(x - 2, y - 4), on='head', L=9, id='plume')
        S.stroke([(x - 2, y - 4), (x - 6, y - 7), (x - 11, y - 6)], [2.2, 1.8, 0.8], 'glow_soul', 3, shade='grad', gdir=(1, 0), grange=(1, 4), jag=0.2, line=False)
    skeleton(S, J, layers=dict(head=head, front=front))
    motes(S, (2, 2, 26, 14), 5, 33)
    return S


# ================================================================ bone guard: tower shield, the living strike it first
def boneguard_a():
    """the shield wall: a tower shield with a plum skull, a heavy great helm, a flanged mace cocked back over the shoulder"""
    S = new(46, 48); J = stance(19, 46, lean=0.05, wide=1.1)
    J.update(el_n=(14, 17), ha_n=(12, 11), el_f=(25, 22), ha_f=(28, 24))
    def mace(S):
        carry(S, 'hand_n')
        shaft(S, (13.5, 13.5), (7.5, 4), 1.5, 'metal', 2)
        S.poly([(7.5, 0.5), (11, 2), (10, 6.5), (6, 7.5), (3, 5.5), (4, 1.5)], 'metal', 3, **MT)
        for a, b in (((7.2, 0), (7.6, -0.5)), ((2.2, 4), (1.5, 4.5)), ((11.5, 4), (12.2, 4.3))): S.stroke([a, b], 1.2, 'metal', 3, **FL)
        S.pix([(5.5, 2.5), (8, 2)], 'metal', 5)
    def back(S):
        if not opt('wfront', False): mace(S)
    def head(S):
        x, y = J['head']; e = opt('eyes', 1)
        plate(S, [(x - 5, y - 4.5), (x + 4, y - 5.5), (x + 5.5, y - 3.5), (x + 5.5, y + 4.5), (x - 4.5, y + 4.8), (x - 5.3, y)], 'metal', 3, seed=40)
        S.stroke([(x - 4.5, y - 4.8), (x + 4, y - 5.6)], 0.9, 'silver', 4, **FL)
        S.stroke([(x - 1.5, y - 0.8), (x + 4.5, y - 1)], 1.1, 'void', 0, **FL); S.pix([(x + 0, y - 0.9), (x + 2.6, y - 0.9)], 'glow_soul' if e else 'void', 5 if e else 0)
        S.pix([(x + 4, y + 2), (x + 4, y + 3.5), (x + 2.5, y + 2.6)], 'void', 1)
    def front(S):
        carry(S, 'hand_f')
        shield_tower(S, 25.5, 13, 38.5, 44, 'metal', 2, trim='silver', seed=41)
        S.poly([(27.5, 17), (36.5, 16.5), (36.5, 23), (27.5, 23.5)], 'plum', 2, **FL)
        skull_front(S, (32, 20.5), 5, r='bone', tone=4)
        S.pix([(27, 15), (37, 15), (27, 40), (37, 40)], 'silver', 4)
        if opt('wfront', False): mace(S)
    skeleton(S, J, layers=dict(back=back, head=head, front=front))
    return S


def boneguard_b():
    """the coffin bearer: a coffin lid for a shield, banded in iron and studded with nails, a bucket helm with a soul-lit slit"""
    S = new(46, 50); J = stance(18, 48, lean=0.08, wide=1.1)
    J.update(el_n=(13.5, 22.5), ha_n=(10, 26.5), el_f=(25, 22), ha_f=(28, 25))
    def head(S):
        x, y = J['head']; e = opt('eyes', 1)
        plate(S, [(x - 4.5, y - 5), (x + 4.5, y - 5), (x + 5, y + 4.5), (x - 4.5, y + 4.5)], 'silver', 2, seed=42)
        S.stroke([(x - 2.5, y - 0.5), (x + 3.5, y - 0.5)], 1.1, 'void', 0, **FL); S.pix([(x - 0.5, y - 0.5), (x + 2, y - 0.5)], 'glow_soul' if e else 'void', 5 if e else 0)
        S.pix([(x + 3, y + 2), (x + 3, y + 3.5)], 'void', 1)
    def lid(S):
        carry(S, 'hand_f')
        S.poly([(26.5, 10), (34.5, 9), (39.5, 15), (38, 47), (28.5, 47.5), (24.5, 15)], 'wood', 2, **CL, tex=[dict(kind='folds', sx=1, sy=6, thr=0.7)])
        for y in (15, 28, 41): S.stroke([(25, y), (39, y - 0.3)], 1.3, 'metal', 2, **FL); S.pix([(26.5, y), (37.5, y - 0.3)], 'silver', 4)
        S.stroke([(32, 17), (32, 27)], 1.3, 'glow_soul', 3, **FL)
        S.stroke([(32, 21.5), (29, 25.5)], 1.2, 'glow_soul', 3, **FL); S.stroke([(32, 21.5), (35, 25.5)], 1.2, 'glow_soul', 3, **FL)
        S.pix([(32, 21.5)], 'glow_soul', 5)
    def flail(S):
        carry(S, 'hand_n')
        S.stroke([(7, 26.5), (13.5, 26.5)], 1.7, 'wood', 3, **CL); S.stroke([(13.2, 26.5), (14.6, 26.5)], 2, 'metal', 3, **FL)
        S.pix([(6.6, 26.5)], 'metal', 3); S.ellipse((10, 26.7), 1.7, 1.6, 'bone', 3, **BONE)
        carry(S, 'swing', pivot=(14.2, 27.7), on='hand_n')
        chain(S, [(14.2, 27.7), (14.2, 30), (14, 31.5)], 'metal', 4, 2)
        bx, by = 13.9, 34.9
        for a in range(8):
            t = a * math.pi / 4; S.pix([(bx + math.cos(t) * 3.4, by + math.sin(t) * 3.4)], 'silver', 4 if a % 2 == 0 else 3)
        S.ellipse((bx, by), 2.6, 2.6, 'metal', 2, **MT); S.pix([(bx - 0.8, by - 0.9)], 'silver', 5)
    def near_arm(S):
        if not opt('wfront', False): flail(S)
    def front(S):
        lid(S)
        if opt('wfront', False): flail(S)
    skeleton(S, J, layers=dict(head=head, near_arm=near_arm, front=front))
    return S


def boneguard_c():
    """the ossuary guard: a shield of long bones lashed with sinew around a skull, bone-plate pauldrons, a heavy cleaver"""
    S = new(48, 48); J = stance(19, 46, lean=0.05, wide=1.15)
    J.update(el_n=(14, 17), ha_n=(12, 11), el_f=(25, 22), ha_f=(28, 24))
    def cleaver(S):
        carry(S, 'hand_n')
        S.stroke([(12, 11.5), (14, 14)], 1.4, 'leather', 2, **FL)
        S.poly([(11.5, 10.5), (4, 2.5), (7.5, -0.5), (14.5, 7)], 'metal', 3, **MT, tex=[dict(kind='alt', ramp='rust', scale=1, thr=0.6)])
        S.stroke([(7.8, -0.2), (14.3, 6.8)], 0.8, 'silver', 4, **FL); S.pix([(5.5, 3)], 'void', 1)
    def back(S):
        if not opt('wfront', False): cleaver(S)
    def head(S):
        x, y = J['head']
        S.poly([(x - 5, y - 2), (x - 3, y - 5.5), (x + 3, y - 6), (x + 5, y - 2)], 'bone', 2, **BONE)
        for dx in (-3, 0, 3): S.poly([(x + dx - 1, y - 5), (x + dx, y - 9), (x + dx + 1, y - 5)], 'bone', 3, **BNS)
    def near_arm(S):
        carry(S, 'sh_n')
        for i, c in enumerate(((16, 13.5), (15, 16.5))): S.ellipse(c, 3.6 - i * 0.5, 2.2, 'bone', 3 - i, **BONE)
    def front(S):
        carry(S, 'hand_f')
        xs = (24, 27, 30, 33, 36)
        S.poly([(23, 14), (37, 13.5), (37, 42.5), (23, 43)], 'leather', 1, **CL)
        for i, bx in enumerate(xs):
            t, b = 13 + (i % 2) * 1.5 - (i == 2) * 1.5, 43 - (i % 2) * 1.2 + (i == 2) * 1
            S.stroke([(bx, t + 1), (bx, b - 1)], 2.5, 'bone', 3 if i % 2 == 0 else 2, **BONE)
            for e in (t, b): S.ellipse((bx - 0.7, e), 1.3, 1.1, 'bone', 3, **BONE); S.ellipse((bx + 0.7, e), 1.3, 1.1, 'bone', 4 if e == t else 2, **BONE)
            S.pix([(bx - 0.6, t + 3)], 'bone', 5)
        for y in (18.5, 37): S.stroke([(22.5, y), (37.5, y - 0.4)], 1.4, 'sinew', 2, **FL); S.pix([(25.5, y - 0.1), (31.5, y - 0.2)], 'sinew', 4)
        S.ellipse((30, 27.5), 5.2, 5.2, 'void', 0, **FL)
        skull_front(S, (30, 27.5), 6, r='bone', tone=4)
        if opt('wfront', False): cleaver(S)
    skeleton(S, J, layers=dict(back=back, head=head, near_arm=near_arm, front=front))
    return S


# ================================================================ ghoul: the pack that runs ahead of the legion
def ghoul_a():
    """a grave hound: lean and low on all fours, spine knuckling through the skin, long claws, jaw hanging open"""
    S = new(46, 38)
    qc(S, 'head', (35.5, 22)); qc(S, 'body', [(9.5, 20), (31, 17.5), (29.5, 22), (24, 23.6), (13, 23.5)])
    flesh(S, qc(S, 'hf', [(13, 19), (19, 24.5), (12.5, 31), (16.5, 35.5)]), [4, 2.8, 2, 1.4], 2)                    # far hind leg
    flesh(S, qc(S, 'ff', [(27, 16.5), (32, 23), (37, 34.5)]), [3, 2.2, 1.8], 2); carry(S, 'ff'); claws(S, (37.5, 35), 0.25, L=2.4, tone=2)       # far fore arm
    carry(S, 'body'); fpoly(S, [(9.5, 20), (11.5, 15.5), (17, 12.3), (23, 12.3), (28, 14), (31, 17.5), (29.5, 22), (24, 23.6), (18, 22.4), (13, 23.5)], 3, seed=1)
    for i in range(3): S.stroke([(18.5 + i * 2.6, 16.5 + i * 0.3), (19.5 + i * 2.6, 20.5 + i * 0.2)], 0.8, 'flesh', 1, **FL)
    spine_knobs(S, [(11.5, 16), (16.5, 12.6), (22, 12.3), (26.5, 13.5)], every=2)
    carry(S, 'rear'); tatter_cloth(S, [(9, 19.5), (15, 20.5), (15.5, 23)] + ragged((15, 27), (9, 26), 3, 2, 4) + [(8.5, 23)], 'plum', 2, seed=4)
    S.stroke([(9, 20), (15, 21)], 0.8, 'leather', 3, **FL)
    flesh(S, qc(S, 'hn', [(11, 21), (17.5, 26.5), (9.5, 33), (14.5, 36)]), [4.2, 3, 2.1, 1.5], 3, seed=2)        # near hind leg
    flesh(S, qc(S, 'neck', [(29, 17.5), (33, 20), (35, 21.5)]), [3.4, 2.8, 2.6], 3, seed=3)                            # neck
    carry(S, 'head'); ghoul_head(S, (35.5, 22), jaw=qjaw(2.4), eye=opt('eye', 'glow_soul'), seed=5)
    fn = qc(S, 'fn', [(25, 16.5), (26.5, 25), (29, 34.5)])
    flesh(S, fn, [3.4, 2.6, 2], 3, seed=6); carry(S, 'fn'); claws(S, (29.5, 35), 0.25, L=2.6)  # near fore arm
    uncarry(S); S.ellipse(fn[1], 1.3, 1.3, 'flesh', 4, **FL)
    carry(S, 'head')
    if opt('eye', 'glow_soul') and opt('drool', not animating()): S.scatter((30, 26, 42, 31), 3, 'glow_soul', (2, 3), seed=7)      # soul light dripping from the jaw
    return S


def ghoul_b():
    """a crawler: back arched high, arms too long, wet black hair hanging over the face, a torn flank with ribs and
    the soul light showing through"""
    S = new(46, 38)
    qc(S, 'head', (31.5, 22.5)); qc(S, 'body', [(9, 22), (27.5, 15), (26.5, 20.5), (21, 21.5), (11, 25)])
    flesh(S, qc(S, 'hf', [(12, 21), (17, 27), (11, 32.5), (15, 36)]), [4, 2.8, 2, 1.4], 2)
    flesh(S, qc(S, 'ff', [(25, 14.5), (31.5, 21), (38, 35)]), [3, 2.2, 1.6], 2); carry(S, 'ff'); claws(S, (38.5, 35.4), 0.2, L=3, tone=2)
    carry(S, 'body'); fpoly(S, [(9, 22), (10.5, 16), (15, 10.5), (20, 9.5), (25, 11.5), (27.5, 15), (26.5, 20.5), (21, 21.5), (15, 23), (11, 25)], 3, seed=11)
    S.poly([(14.5, 14.5), (21, 12.5), (24.5, 15), (23, 19.5), (17, 20.5), (14, 18)], 'sinew', 2, **dict(FLS, dark=0.4), seed=12)
    S.poly([(16, 15.5), (21, 14), (23, 16), (22, 18.5), (17.5, 19.2)], 'void', 1, **FL)
    for i in range(4): S.stroke([(15.5 + i * 2.2, 14.6 - i * 0.4), (16.8 + i * 2.2, 17), (16 + i * 2.2, 19.8 - i * 0.2)], 0.9, 'bone', 3 + (i == 1), **FL)
    if opt('soul', True): S.pix([(18.6, 17), (19, 16.4)], 'glow_soul', 5); S.pix([(20.6, 16.6), (18.4, 17.8)], 'glow_soul', 3)
    spine_knobs(S, [(10.5, 17), (14, 12), (19, 9.6), (24, 10.6)], every=2)
    flesh(S, qc(S, 'hn', [(10, 22.5), (16, 28.5), (8.5, 33.5), (13, 36)]), [4.2, 3, 2.1, 1.5], 3, seed=13)
    flesh(S, qc(S, 'neck', [(26, 15), (29, 18), (31, 21)]), [3.2, 2.8, 2.4], 3, seed=14)
    carry(S, 'head'); ghoul_head(S, (31.5, 22.5), jaw=qjaw(1.6), ear=False, eye=opt('eye', 'glow_soul'), seed=15)
    carry(S, 'hair')
    for i, (x, L) in enumerate(((28, 6), (30.5, 9), (33, 7.5))):                                       # hair hanging down
        S.stroke([(x, 19), (x - 0.8, 19 + L * 0.5), (x + 0.3, 19 + L)], [1.4, 1.0, 0.5], 'cloth', 4 - (i % 2), **FL)
    carry(S, 'head'); S.stroke([(26, 18.8), (31, 18.4), (34, 19.2)], [1.8, 1.6, 1], 'cloth', 4, **FL)
    fn = qc(S, 'fn', [(24, 15.5), (25.5, 25), (28.5, 35)])
    flesh(S, fn, [3.4, 2.5, 1.8], 3, seed=16); carry(S, 'fn'); claws(S, (29, 35.4), 0.2, L=2.8)
    uncarry(S); S.ellipse(fn[1], 1.3, 1.3, 'flesh', 4, **FL)
    return S


def ghoul_c():
    """the leashed hunter, pouncing: forelimbs raised to strike, an iron collar with the broken chain whipping back,
    bone spurs along the spine and elbows"""
    S = new(46, 38)
    qc(S, 'head', (33, 10.5)); qc(S, 'body', [(10, 26), (29.5, 13.5), (28.5, 19), (23, 22), (13, 28)])
    flesh(S, qc(S, 'hf', [(13, 25), (19, 29.5), (12, 33), (16.5, 36)]), [4, 2.8, 2, 1.4], 2)
    flesh(S, qc(S, 'ff', [(26, 14), (31, 17.5), (36.5, 14.5)]), [3, 2.3, 1.8], 2); carry(S, 'ff'); claws(S, (37, 14), -0.3, L=3, tone=3)
    carry(S, 'body')
    for i, (x, y) in enumerate(((13, 17.5), (17, 13.5), (21.5, 11))):                                   # spine spurs
        S.poly([(x - 1.5, y + 1.5), (x - 2.5, y - 3 - i * 0.5), (x + 1.2, y + 0.8)], 'bone', 3, **BNS)
    fpoly(S, [(10, 26), (10.5, 20.5), (15, 15), (21, 11.5), (26, 11), (29.5, 13.5), (28.5, 19), (23, 22), (17, 25.5), (13, 28)], 3, seed=21)
    for i in range(3): S.stroke([(18 + i * 2.4, 18 - i * 1.6), (19.5 + i * 2.4, 21.5 - i * 1.6)], 0.8, 'flesh', 1, **FL)
    flesh(S, qc(S, 'hn', [(11, 26), (18, 30.5), (9.5, 33.5), (14.5, 36)]), [4.4, 3, 2.1, 1.5], 3, seed=22)
    flesh(S, qc(S, 'neck', [(27.5, 13), (30.5, 11.5), (32, 11)]), [3.4, 3, 2.8], 3, seed=23)
    carry(S, 'front'); S.stroke([(27, 10), (28, 14.5)], 2, 'rust', 3, **MT); S.pix([(27.4, 11), (27.8, 13.5)], 'rust', 4)
    carry(S, 'leash', anchor=(26.5, 12), L=19); chain(S, [(26.5, 12), (22, 8), (17, 7), (12, 8.5), (8, 7)], 'metal', 4, 2)
    carry(S, 'head'); ghoul_head(S, (33, 10.5), jaw=qjaw(3.4), eye=opt('eye', 'glow_soul'), seed=24)
    if opt('eye', 'glow_soul'): S.stroke([(31, 6.5), (35.5, 7.5)], 0.7, 'glow_soul', 3, **FL)
    fn = qc(S, 'fn', [(25, 14.5), (30, 20), (36.5, 20.5)])
    flesh(S, fn, [3.4, 2.6, 2], 3, seed=25); carry(S, 'fn'); claws(S, (37, 20.5), 0.2, L=3.2)
    carry(S, 'spur'); S.poly([(29, 19), (26.5, 23), (31, 20.5)], 'bone', 3, **BNS)
    uncarry(S)
    if opt('debris', not animating()): S.scatter((4, 32, 20, 37), 5, 'leather', (2, 3), seed=26)
    return S


# ================================================================ rotting corpse: the freshly raised
def rotting_a():
    """the shambler: arms out in front, a torn peasant shirt and rope belt, a split belly, jaw hanging loose"""
    S = new(42, 46); J = stance(17, 44, lean=0.22, wide=0.95)
    J.update(el_n=(24, 18), ha_n=(30, 18.5), el_f=(28.5, 15.5), ha_f=(34, 15.5), head=(23.5, 9.5))
    def far_leg(S):
        S.poly([(J['hip_f'][0] - 1.6, J['hip_f'][1] - 1)] + ragged((J['kn_f'][0] + 1.8, J['kn_f'][1] + 1.5), (J['kn_f'][0] - 1.8, J['kn_f'][1] + 1), 2, 1.5, 41)
               + [(J['hip_f'][0] + 1.8, J['hip_f'][1] - 1)][::-1], 'slate', 2, **CL)
    def torso(S):
        x, y = J['chest']
        tatter_cloth(S, [(x - 3.5, y - 1), (x + 4.5, y - 1.8), (x + 6.5, y + 6), (x + 5.5, y + 11)] + ragged((x + 5, y + 12), (x - 3.5, y + 12.5), 3, 2, 42)
                     + [(x - 3.8, y + 6)], 'linen', 3, seed=43)
        wound(S, (x + 3, y + 8.5), 2.4, 2, bone_pix=[(x + 2.5, y + 8)], seed=44)
        S.stroke([(x + 1.5, y + 7), (x + 1.5, y + 10.5)], 0.8, 'linen', 1, **FL)
        S.stroke([(x - 3.5, y + 12.5), (x + 5, y + 11.8)], 1.2, 'wood', 3, **FL); S.pix([(x - 3.6, y + 13.5), (x - 4, y + 15)], 'wood', 2)
        S.poly([(x - 0.5, y - 1.5), (x + 3, y - 2), (x + 1.5, y + 2)], 'flesh', 2, **FL)
    def near_leg(S):
        S.poly([(J['hip_n'][0] - 2.2, J['hip_n'][1] - 1.5), (J['hip_n'][0] + 2.4, J['hip_n'][1] - 1.5)]
               + ragged((J['kn_n'][0] + 2.2, J['kn_n'][1] + 2), (J['kn_n'][0] - 2.2, J['kn_n'][1] + 1.5), 2, 1.5, 45), 'slate', 3, **CL)
    def near_arm(S):
        S.stroke([J['sh_n'], ((J['sh_n'][0] + J['el_n'][0]) / 2, (J['sh_n'][1] + J['el_n'][1]) / 2)], 3.4, 'linen', 3, **CL)
        for d in (-1, 1): S.stroke([(J['ha_n'][0] + 1, J['ha_n'][1] + d * 0.6), (J['ha_n'][0] + 2.8, J['ha_n'][1] + d * 0.9 + 0.5)], 0.8, 'flesh', 3, **FL)
    def far_arm(S):
        S.stroke([(J['ha_f'][0] + 1, J['ha_f'][1]), (J['ha_f'][0] + 2.8, J['ha_f'][1] + 0.8)], 0.8, 'flesh', 2, **FL)
    corpse(S, J, layers=dict(far_leg=far_leg, torso=torso, near_leg=near_leg, near_arm=near_arm, far_arm=far_arm), jaw=2.2)
    return S


def rotting_b():
    """the hanged man: skin gone violet, head lolling over the noose, a cut rope trailing, a gentleman's waistcoat"""
    S = new(40, 46); J = stance(19, 44, lean=0.12, wide=0.85)
    J.update(el_n=(19, 21), ha_n=(21.5, 27.5), el_f=(25, 20.5), ha_f=(27, 27), head=(24.5, 11), neck=(22.5, 14.5))
    def back(S):
        carry(S, 'flag', anchor=(19, 12), on='head', L=12, k=0.12, lk=0.3)     # the cut rope, tied in the noose
        S.stroke([(19, 12), (15, 9), (13.5, 4), (15, 0.5)], [1.4, 1.3, 1.1, 0.9], 'wood', 4, **CL)
        for d in (-1, 0, 1): S.stroke([(15, 0.8), (15 + d, -1)], 0.6, 'wood', 3, **FL)
    def torso(S):
        x, y = J['chest']
        S.poly([(x - 3.5, y - 1), (x + 4.5, y - 1.8), (x + 6.2, y + 5), (x + 5.5, y + 13), (x - 3.5, y + 13.5), (x - 3.8, y + 6)], 'linen', 3, **CL)
        tatter_cloth(S, [(x - 3.6, y - 1), (x + 0.5, y - 1.3), (x + 1.5, y + 7), (x + 3, y + 13.2)] + ragged((x + 3, y + 14.5), (x - 3.8, y + 14.5), 2, 2, 51)
                     + [(x - 3.9, y + 6)], 'plum', 2, seed=52)
        S.pix([(x + 1.2, y + 3), (x + 1.6, y + 6), (x + 2, y + 9)], 'gold', 3)
        S.stroke([(x - 3.8, y + 14), (x + 5.6, y + 13.5)], 1.2, 'cloth', 2, **FL)
    def near_leg(S):
        S.poly([(J['hip_n'][0] - 2.4, J['hip_n'][1] - 1.5), (J['hip_n'][0] + 2.6, J['hip_n'][1] - 1.5), (J['kn_n'][0] + 2.2, J['kn_n'][1] + 3),
                (J['an_n'][0] + 2, J['an_n'][1] - 3), (J['an_n'][0] - 1.6, J['an_n'][1] - 3), (J['kn_n'][0] - 2.2, J['kn_n'][1] + 2)], 'cloth', 3, **CL)
        foot(S, J['an_n'], tone=2, r='leather')
    def far_leg(S):
        S.poly([(J['hip_f'][0] - 2, J['hip_f'][1] - 1.5), (J['hip_f'][0] + 2.4, J['hip_f'][1] - 1.5), (J['kn_f'][0] + 2, J['kn_f'][1] + 3),
                (J['an_f'][0] + 1.8, J['an_f'][1] - 3), (J['an_f'][0] - 1.4, J['an_f'][1] - 3), (J['kn_f'][0] - 2, J['kn_f'][1] + 2)], 'cloth', 2, **CL)
    def head(S):
        x, y = J['head']
        S.stroke([(x - 4.5, y + 2.5), (x - 1, y + 4.5), (x + 2.5, y + 3.5)], 1.6, 'wood', 4, **CL)
        S.ellipse((x - 4.5, y + 1.5), 1.6, 1.6, 'wood', 3, **CL)
    def near_arm(S):
        S.stroke([J['sh_n'], J['el_n']], 3.4, 'linen', 3, **CL); S.pix([(J['ha_n'][0] + 0.5, J['ha_n'][1] + 2)], 'rot', 3)
    corpse(S, J, layers=dict(back=back, torso=torso, near_leg=near_leg, far_leg=far_leg, head=head, near_arm=near_arm), skin='rot', jaw=1.2, hair='leather')
    return S


def rotting_c():
    """the fallen soldier: a crimson gambeson, a broken spear through the chest, arrows in the back, a rusted sword
    dragged along the ground"""
    S = new(46, 46); J = stance(20, 44, lean=0.2, wide=1.0)
    J.update(el_n=(18.5, 24), ha_n=(19, 30), el_f=(28, 17.5), ha_f=(33, 16), head=(26, 9))
    def back(S):
        for i, (a, b) in enumerate((((19, 15), (11, 8)), ((18, 19), (10.5, 14.5)), ((20.5, 13.5), (15.5, 5.5)))):
            S.stroke([a, b], 0.8, 'wood', 3, **FL); S.pix([b, (b[0] + 1, b[1])], 'linen', 4); S.pix([(b[0] - 0.5, b[1] + 1)], 'crimson', 3)
    def far_arm(S):
        S.stroke([J['sh_f'], J['el_f']], 3.4, 'crimson', 1, **CL)
    def torso(S):
        x, y = J['chest']
        S.poly([(x - 3.8, y - 1.5), (x + 4.5, y - 2.2), (x + 7, y + 5), (x + 6, y + 13.5), (x - 4, y + 14), (x - 4.2, y + 6)], 'crimson', 2, **CL,
               tex=[dict(kind='folds', sx=3, sy=1, thr=0.6)])
        for k in range(3): S.stroke([(x - 3.5, y + 3 + k * 3.5), (x + 6.2, y + 2.5 + k * 3.5)], 0.6, 'crimson', 1, **FL)
        S.stroke([(x - 4, y + 11), (x + 6.2, y + 10.5)], 1.3, 'leather', 2, **FL); S.pix([(x + 2, y + 10.7)], 'metal', 4)
        S.stroke([(x - 5, y + 9), (x + 11, y + 1.5)], 1.4, 'wood', 3, **CL)
        spearhead(S, (x + 15, y - 0.5), -0.45, L=5, w=2.6, r='metal', tone=3)
        S.pix([(x + 6.8, y + 4.2), (x + 7.4, y + 3.8)], 'sinew', 3)
    def near_leg(S):
        S.poly([(J['hip_n'][0] - 2.4, J['hip_n'][1] - 1.5), (J['hip_n'][0] + 2.6, J['hip_n'][1] - 1.5), (J['kn_n'][0] + 2.2, J['kn_n'][1] + 3),
                (J['an_n'][0] + 2, J['an_n'][1] - 2.5), (J['an_n'][0] - 1.6, J['an_n'][1] - 2.5), (J['kn_n'][0] - 2.2, J['kn_n'][1] + 2)], 'leather', 2, **CL)
        foot(S, J['an_n'], tone=2, r='leather')
    def near_arm(S):
        S.stroke([J['sh_n'], J['el_n']], 3.6, 'crimson', 2, **CL)
        carry(S, 'hand_n')
        sword(S, J['ha_n'], 2.62, L=14, w=2.6, r='metal', tone=3, rust=0.6, guard=True)
        S.ellipse(J['ha_n'], 1.6, 1.5, 'flesh', 3, **FLS)
    corpse(S, J, layers=dict(back=back, far_arm=far_arm, torso=torso, near_leg=near_leg, near_arm=near_arm), jaw=1.8, one_eye=True)
    return S


# ================================================================ bile ghoul: a ghoul that has been fed something worse
def bileghoul_a():
    """bloated: a belly swollen into a glowing bile sac that sways under it, pustules along the back"""
    S = new(46, 38)
    P = dict(hf=[(12, 18), (18, 23.5), (11.5, 31), (15.5, 35.5)], hn=[(10.5, 19.5), (16.5, 25.5), (8.5, 33), (13.5, 36)],
             ff=[(28, 16), (33, 23), (37.5, 34.5)], fn=[(26, 16.5), (27.5, 25), (30, 34.5)],
             body=[(8.5, 19), (10.5, 14.5), (16, 11.5), (22, 11.5), (27.5, 13), (30.5, 16.5), (29.5, 21), (13, 22)],
             neck=[(29.5, 16.5), (33, 18.5), (35, 20)], head=(35.5, 20.5))
    def body(S):
        carry(S, 'sac', anchor=(20, 17.5), h=10)
        if opt('burst', 0) < 2: bile_sac(S, (20, 22.5), 7.5, 5.5, seed=71, veins=4)
        else: torn_sac(S, (20, 22.5), 7.5, 5.5, seed=71)                          # burst (death)
        carry(S, 'body'); pustules(S, [(14, 12.5), (19, 11.4), (24, 12.2)], big=[(16.5, 12.2), (21.8, 11.5)])
    def head(S):
        drips(S, [(38, 23.2), (40, 22.8)], L=3)
    quad(S, P, layers=dict(body=body, head=head), jaw=2.2, eye='glow_bile')
    return S


def bileghoul_b():
    """the spitter: reared up, a throat sac glowing under the jaw, bile pouring from the mouth into a smoking puddle"""
    S = new(46, 40)
    P = dict(hf=[(13, 23), (19, 28), (12, 34), (16.5, 38)], hn=[(11, 24.5), (17.5, 29.5), (9.5, 35), (14.5, 38)],
             ff=[(26, 14), (30.5, 21), (33.5, 37)], fn=[(24, 15), (25, 25), (27.5, 37)],
             body=[(9.5, 25), (10.5, 19), (15, 13.5), (21, 10.5), (26, 10.5), (28.5, 14), (27, 20), (20, 24), (13, 27)],
             neck=[(26.5, 12), (29.5, 10), (31.5, 9.5)], head=(32.5, 9.5))
    def body(S):
        pustules(S, [(12, 19), (15, 15), (19.5, 12), (23.5, 11)], big=[(13.5, 17), (17.5, 13.3)])
        for i in range(3): S.stroke([(17 + i * 2.4, 16 - i * 1.4), (18.5 + i * 2.4, 20 - i * 1.4)], 0.8, 'flesh', 1, **FL)
    def head(S):
        carry(S, 'sac', anchor=(31.5, 12.2), h=5, k=0.5, on='head', swell=True)              # the throat sac wobbles and swells
        if opt('burst', 0) < 2: bile_sac(S, (31.5, 14.5), 3.2, 2.6, seed=72, veins=2)
        else: torn_sac(S, (31.5, 14.5), 3.2, 2.6, seed=72)                         # burst (death)
        carry(S, 'pour', anchor=(35.5, 12.5), ground=37.0)                          # the bile pours down to the ground
        pts, w = polytrim([(35.5, 12.5), (37.5, 16), (38, 22), (37.5, 28), (38.5, 35)], [1.6, 1.4, 1.2, 1, 0.8], opt('pour', 1.0))
        if len(pts) > 1 and opt('pour', 1.0) > 0: S.stroke(pts, w, 'glow_bile', 3, **BILE)
        if opt('puddle', True):
            S.ellipse((38.5, 37), 5, 1.2, 'glow_bile', 2, **BILE); S.pix([(36.5, 36.5), (41, 36.8)], 'glow_bile', 4)
        if opt('pour', 1.0) >= 1: S.scatter((34, 26, 44, 34), 4, 'glow_bile', (3, 4), seed=73)
    quad(S, P, layers=dict(body=body, head=head), jaw=3.2, eye='glow_bile')
    return S


def bileghoul_c():
    """the bile bearer: a cracked alchemist's jar of bile fused to its back with iron bands and tubes, green fumes rising"""
    S = new(46, 40)
    P = dict(hf=[(12, 21), (18, 26), (11.5, 33), (15.5, 37.5)], hn=[(10.5, 22.5), (16.5, 28), (8.5, 35), (13.5, 38)],
             ff=[(28, 19), (33, 26), (37.5, 37)], fn=[(26, 19.5), (27.5, 28), (30, 37)],
             body=[(8.5, 22.5), (10.5, 18), (16, 15), (23, 15), (28.5, 16.5), (31, 20), (29.5, 24.5), (22, 26), (13, 26.5)],
             neck=[(29.5, 20), (33, 22), (35, 23.5)], head=(35.5, 24))
    def body(S):
        x, y = 19, 9
        if opt('burst', 0) >= 2:                                                    # the jar burst (death): its broken foot
            carry(S, 'body')
            S.poly([(x - 5.5, y + 6), (x - 6, y + 0.5), (x - 4, y + 2.5), (x - 2.5, y + 0.5), (x - 0.5, y + 2.5), (x + 2, y), (x + 4, y + 2.5),
                    (x + 6, y + 0.5), (x + 5.5, y + 6)], 'metal', 1, **MT)
            S.poly([(x - 4.6, y + 5.5), (x - 4.8, y + 2.5), (x - 3, y + 3.5), (x, y + 3), (x + 3, y + 3.6), (x + 4.6, y + 3), (x + 4.6, y + 5.5)], 'glow_bile', 2, **BILE)
            S.stroke([(x - 6.2, y + 3.5), (x + 6.2, y + 3.5)], 1.1, 'metal', 3, **MT)
            S.stroke([(x + 5.5, y + 4), (x + 9, y + 6), (x + 10.5, y + 9.5)], 1.0, 'sinew', 3, **FL)
            S.stroke([(x - 5.5, y + 4), (x - 8, y + 7.5)], 1.0, 'sinew', 3, **FL)
            pustules(S, [(13, 19.5), (26, 18)]); return
        carry(S, 'sac', anchor=(19, 15), h=12, k=0.35)                              # the jar sloshes a little on its bands
        S.poly([(x - 5.5, y + 6), (x - 6, y - 1), (x - 3.5, y - 4.5), (x - 2, y - 6.5), (x + 2, y - 6.5), (x + 3.5, y - 4.5), (x + 6, y - 1), (x + 5.5, y + 6)],
               'metal', 1, **MT)
        S.poly([(x - 4.6, y + 5.5), (x - 5, y - 0.6), (x - 2.8, y - 3.8), (x + 2.8, y - 3.8), (x + 5, y - 0.6), (x + 4.6, y + 5.5)], 'glow_bile', 3, **BILE)
        S.stroke([(x + 1.5, y - 3), (x - 0.5, y), (x + 1, y + 2.5)], 0.6, 'glow_bile', 5, **FL)
        S.stroke([(x - 3.5, y - 1.5), (x - 3.5, y + 3)], 0.8, 'glow_bile', 5, **FL)
        for yy in (y - 1, y + 3.5): S.stroke([(x - 6.2, yy), (x + 6.2, yy)], 1.1, 'metal', 3, **MT)
        S.stroke([(x - 2.3, y - 6.8), (x + 2.3, y - 6.8)], 1.3, 'leather', 3, **FL)
        S.stroke([(x + 5.5, y + 4), (x + 9, y + 6), (x + 10.5, y + 9.5)], 1.0, 'sinew', 3, **FL)
        S.stroke([(x - 5.5, y + 4), (x - 8, y + 7.5)], 1.0, 'sinew', 3, **FL)
        for i, (dx, h) in enumerate(((-1, 5), (1.5, 7), (0, 3.5))): soul_fire(S, (x + dx, y - 7), h=h, w=1.4, seed=74 + i, ramp='glow_bile')
        carry(S, 'body'); pustules(S, [(13, 19.5), (26, 18)])
    def head(S):
        drips(S, [(38.5, 27)], L=3)
    quad(S, P, layers=dict(body=body, head=head), jaw=2.0, eye='glow_bile')
    return S


# ================================================================ corpse hulk: many dead sewn into one
def hulk_a():
    """the butcher: a giant stitched together from many bodies, one arm taken from another corpse, torn leather
    trousers and a belt with a meat hook, the head sunk between the shoulders, a cleaver as long as a man"""
    S = new(70, 64)
    J = dict(sh_f=(46, 19), el_f=(53, 30), ha_f=(55, 40), sh_n=(26, 19), el_n=(16, 23), ha_n=(15, 12.5),
             hip_f=(39, 42), kn_f=(44, 51), an_f=(44, 59), hip_n=(28, 43), kn_n=(25, 51), an_n=(25, 59), head=(42.5, 14.5))
    body = [(18, 24), (21, 14), (30, 9.5), (41, 9.5), (49, 13), (52, 21), (51, 32), (46, 42), (36, 46), (25, 45), (19, 36)]
    def leg_cloth(h, k, tone, seed):
        S.poly([(h[0] - 5, h[1] - 3), (h[0] + 5, h[1] - 3), (k[0] + 4.6, k[1] + 3.5)] + ragged((k[0] + 4.6, k[1] + 4), (k[0] - 4.6, k[1] + 4), 3, 1.5, seed)
               + [(k[0] - 4.6, k[1] + 3.5)], 'leather', tone, **dict(CL, cast=1), tex=[dict(kind='folds', sx=1, sy=3, thr=0.75, seed=seed)])
    def cleaver(S):
        carry(S, 'hand_n')                                  # the cleaver turns in the raised hand
        S.stroke([(14, 15), (16.5, 8.5)], 2.4, 'leather', 2, **FL)
        S.poly([(12, 9), (17, 0), (35, 0.5), (36, 6), (33, 11), (22, 11.5)], 'metal', 3, **MT, tex=[dict(kind='alt', ramp='rust', scale=1.4, thr=0.85)])
        S.stroke([(17.5, 0.4), (35, 0.9)], 1.0, 'silver', 4, **FL); S.stroke([(35.6, 1.5), (35.6, 5.5)], 0.9, 'silver', 5, **FL)
        S.ellipse((30.5, 5.5), 1.4, 1.4, 'void', 0, **FL)
    def back(S):
        if not opt('wfront', False): cleaver(S)
    def front(S):                                           # animated: brought down in front of the body
        if opt('wfront', False): cleaver(S)
    def far_leg(S):
        leg_cloth(J['hip_f'], J['kn_f'], 1, 91)
    def torso(S):
        S.poly([(19.5, 37), (50.5, 34.5), (47, 42.5), (37, 47), (25, 46), (20, 41)], 'leather', 2, **CL, tex=[dict(kind='folds', sx=1, sy=3, thr=0.8)])
        S.stroke([(19.5, 37.2), (50.5, 34.8)], 1.6, 'leather', 4, **FL); S.pix([(35, 36)], 'metal', 4); S.pix([(34.5, 36), (35.5, 36)], 'metal', 2)
        S.stroke([(41, 36), (41.5, 40), (43.5, 41.5), (45, 40)], 0.9, 'metal', 3, **FL); S.pix([(45, 39.6)], 'silver', 4)
        staples(S, [(21, 16), (28, 13.5), (33, 15)], 3); staples(S, [(45, 25), (50, 21)], 3); staples(S, [(31, 22), (36, 30), (34, 34)], 3)
        S.pix([(27, 40), (28, 41), (44, 38.5)], 'crimson', 2)
    def near_leg(S):
        leg_cloth(J['hip_n'], J['kn_n'], 2, 92)
        S.pix([(23, 47), (26, 49), (27, 45.5)], 'crimson', 2)
    def near_arm(S):
        staples(S, [(22, 17.5), (25, 22.5)], 2)
    hulk(S, J, layers=dict(back=back, far_leg=far_leg, torso=torso, near_leg=near_leg, near_arm=near_arm, front=front), arm_skin='rot', body=body, jaw=1.4)
    return S


def hulk_b():
    """the abomination: a gut sewn shut over something still moving, a meat hook grown into one wrist, chains and
    hooks wrapped round the body, a third arm sprouting from the shoulder"""
    S = new(72, 64)
    J = dict(sh_f=(46, 20), el_f=(55, 23), ha_f=(62, 16), sh_n=(27, 20), el_n=(21, 31), ha_n=(26, 40),
             hip_f=(39, 43), kn_f=(44, 52), an_f=(45, 59), hip_n=(28, 44), kn_n=(25, 52), an_n=(25, 59), head=(45, 17))
    body = [(19, 26), (22, 15), (31, 10.5), (42, 10.5), (50, 15), (53, 25), (55, 35), (50, 45), (38, 48), (26, 46), (20, 37)]
    def back(S):
        carry(S, 'flag', anchor=(31, 14), on='chest', L=17, k=0.5, lk=0.5)        # the third arm twitches on its own
        flesh(S, [(31, 14), (24, 6.5), (16, 5)], [5, 4, 3.2], 2, seed=91, tex=HULK_SKIN); S.ellipse((15.5, 5), 2.4, 2.2, 'flesh', 2, **FLS)
        claws(S, (13.5, 4.5), 3.3, L=3, tone=3)
    def far_arm(S):
        carry(S, 'flag', anchor=(63, 15), on='hand_f', L=24, hang=True, rigid=animating())   # the chain and its weight hang from the fist
        chain(S, [(63, 15), (64, 39)] if animating() else [(63, 15), (66, 21), (65, 28), (66, 34), (64, 39)], 'metal', 4, 2)   # pulled straight by the weight
        S.poly([(61, 39), (67, 38.5), (68, 44), (64, 46), (60.5, 44)], 'metal', 2, **MT); S.pix([(62, 40), (66, 40)], 'metal', 4)
    def graft(S, pts, tone, seed):
        fpoly(S, pts, tone, 'rot', seed=seed, tex=[dict(kind='mottle', scale=1.4, thr=0.9)], **HFL)
        staples(S, pts + [pts[0]], 3)
    def torso(S):
        graft(S, [(30.5, 12), (39, 11.2), (43, 15.5), (39.5, 20.5), (32, 19.5)], 3, 191)          # sewn-on hide over the hump
        graft(S, [(20.5, 31), (26, 29.5), (28.5, 36), (24, 40.5), (20.8, 37)], 2, 192)             # on the flank, in shadow
        fpoly(S, [(33, 30), (45, 26.5), (53.5, 30), (54.5, 39), (49, 46), (39, 47.5), (32, 42)], 3, seed=92, tex=HULK_SKIN, **HFL)
        graft(S, [(44.5, 35.5), (52.5, 33), (53.5, 39.5), (49, 44.5), (45, 42)], 3, 193)            # a patch on the gut
        S.stroke([(40, 29), (43, 36), (41, 44)], 1.1, 'sinew', 2, **FL); staples(S, [(40, 29), (43, 36), (41, 44)], 2)
        S.stroke([(20, 17), (32, 26), (45, 31), (53, 30)], 1, 'sinew', 2, **FL)
        chain(S, [(22, 14), (31, 22), (41, 26), (52, 22)], 'metal', 4, 2)
        for x, y in ((31, 22.5), (45, 25.5)):
            S.stroke([(x, y), (x + 0.5, y + 3), (x + 2.5, y + 3.5), (x + 3, y + 1.8)], 0.9, 'metal', 3, **FL); S.pix([(x + 3, y + 1.5)], 'silver', 4)
        S.pix([(27, 37), (28, 37.4), (35, 15), (36, 15.2)], 'sinew', 3)
    def near_leg(S):
        graft(S, [(23.5, 45), (30.5, 44), (30, 50), (24.5, 51)], 3, 194)
    def near_arm(S):
        graft(S, [(23, 18.5), (29.5, 18), (28.5, 25), (22.5, 25.5)], 4, 195)                         # the shoulder: someone else's
        carry(S, 'hand_n')                                  # the meat hook grown into the wrist
        x, y = J['ha_n']
        S.stroke([(x, y + 1), (x + 0.5, y + 9), (x + 5.5, y + 14), (x + 11.5, y + 11.5), (x + 12.5, y + 6), (x + 10, y + 3.2)],
                 [3.4, 3.1, 2.8, 2.4, 1.9, 1.1], 'metal', 3, **MT)
        S.stroke([(x - 0.6, y + 2), (x - 0.4, y + 8.5), (x + 4.5, y + 13)], 0.8, 'silver', 4, **FL); S.pix([(x + 10, y + 3.3)], 'silver', 5)
        S.stroke([(x - 4, y - 1.5), (x + 4, y - 2)], 2.2, 'metal', 2, **MT); S.pix([(x - 2, y - 2), (x + 2, y - 2.2)], 'metal', 4)
    hulk(S, J, layers=dict(back=back, far_arm=far_arm, torso=torso, near_leg=near_leg, near_arm=near_arm), body=body, jaw=2.4, skin='flesh',
         body_tone=2)
    return S


def hulk_c():
    """the tombstone brute: a horned beast skull for a helm, armour of giant bones on the shoulder, forearm and knees,
    a broad belt at the waist, and a whole gravestone torn from its grave, taller than his legs, stood on the ground
    in front of him like a shield, both hands on it; its epitaph burns with soul fire"""
    S = new(72, 66)
    J = dict(sh_f=(46, 21), el_f=(54, 26), ha_f=(57, 25), sh_n=(27, 21), el_n=(29, 31), ha_n=(39.5, 26),
             hip_f=(39, 44), kn_f=(44, 53), an_f=(44, 61), hip_n=(28, 45), kn_n=(25, 53), an_n=(25, 61), head=(46, 20))
    body = [(18, 26), (21, 16), (30, 11.5), (41, 11.5), (49, 15), (52, 23), (51, 34), (46, 44), (36, 48), (25, 47), (19, 38)]
    def far_arm(S):
        S.poly([(43, 17.5), (49, 17), (51, 21), (47, 23.5), (43.5, 22)], 'bone', 2, **BONE)
    def far_leg(S):
        x, y = J['kn_f']; S.poly([(x - 4, y - 3), (x + 4, y - 3.5), (x + 4.5, y + 2), (x, y + 4), (x - 4, y + 2)], 'bone', 2, **BONE)
    def torso(S):
        S.poly([(19.6, 35.5), (51, 34), (50, 38.5), (20.3, 40)], 'leather', 2, **CL); S.stroke([(19.6, 35.8), (51, 34.3)], 0.9, 'leather', 4, **FL)
        for x in (24, 30, 42, 47.5): S.pix([(x, 37.6 - (x - 20) * 0.05)], 'metal', 4)
        S.poly([(31, 39.5), (41, 39), (40.5, 47), (36, 49.5), (31.5, 47)], 'leather', 2, **CL, tex=[dict(kind='folds', sx=1, sy=3, thr=0.7)])
        skull_r(S, (36.5, 37.2), 6, tone=4, eye=None)
    def near_leg(S):
        x, y = J['kn_n']
        S.poly([(x - 4, y - 3), (x + 3.5, y - 3.5), (x + 4.5, y + 1), (x + 2.5, y + 4.5), (x - 2.5, y + 4.5), (x - 4, y + 1)], 'bone', 2, **dict(BONE, cast=1))
        S.stroke([(x - 3, y - 1.8), (x + 3, y - 2.2)], 0.8, 'bone', 4, **FL)
        S.poly([(x - 1, y - 3), (x + 0.3, y - 6), (x + 1.6, y - 3)], 'bone', 3, **BNS)
    def head(S):
        x, y = J['head']
        S.poly([(x - 4.5, y - 2), (x - 3, y - 6), (x + 2, y - 7), (x + 5.5, y - 4.5), (x + 6.5, y - 1), (x + 2, y), (x - 4, y + 1)], 'bone', 3, **BONE)
        S.ellipse((x + 2.2, y - 2.8), 1.3, 1.1, 'void', 0, **FL); S.pix([(x + 2.2, y - 2.8)], 'glow_soul', 5)
        S.stroke([(x - 2, y - 5.5), (x - 6, y - 9), (x - 5, y - 13), (x - 2, y - 14)], [2.6, 2.2, 1.4, 0.7], 'bone', 4, **BNS)
        S.stroke([(x + 2, y - 6.5), (x + 4, y - 11), (x + 8, y - 13)], [2.2, 1.6, 0.7], 'bone', 3, **BNS)
    def near_arm(S):
        S.ellipse((25, 19.5), 6, 4.2, 'bone', 3, **dict(BONE, cast=1))
        for i in range(3): S.stroke([(20 + i * 3.5, 16.5), (21 + i * 3.5, 23)], 0.8, 'bone', 1, **FL)
        S.poly([(22, 16), (20, 10), (24, 15)], 'bone', 4, **BNS)
        for u in (0.3, 0.65):                                                   # bone vambrace on the forearm
            x = J['el_n'][0] + (J['ha_n'][0] - J['el_n'][0]) * u; y = J['el_n'][1] + (J['ha_n'][1] - J['el_n'][1]) * u
            S.stroke([(x - 0.5, y - 3.4), (x + 0.5, y + 3.4)], 2.0, 'bone', 4 if u < 0.5 else 3, **BONE)
    def front(S):
        # the gravestone: an arched slab, 2 px of side showing on the shadow side, soil and roots still on its foot
        carry(S, 'hand_n')                                  # animated: the stone goes where both hands take it
        x0, x1, yt, yb = 37, 60, 22, 63.5
        arch = [(x0 + (x1 - x0) * (0.5 - 0.5 * math.cos(a)), yt + 5.5 - 5.5 * math.sin(a)) for a in np.linspace(0, math.pi, 9)]
        S.poly([(x1, yb), (x1, yt + 5.5)] + arch[::-1][1:] + [(x0, yb)], 'metal', 3, **dict(MT, cast=2),
               tex=[dict(kind='mottle', scale=1.3, thr=0.72)])
        S.poly([(x1 - 0.2, yt + 5), (x1 + 2.2, yt + 6.5), (x1 + 2.2, yb), (x1 - 0.2, yb)], 'metal', 1, **MT)   # the side
        S.poly([(x0 + 15, yt + 0.3), (x0 + 19.5, yt + 2.4), (x0 + 17.5, yt + 4.5), (x0 + 15.5, yt + 3)], 'void', 2, **FL)  # a chipped corner
        S.stroke([(x0 + 0.7, yb - 1), (x0 + 0.7, yt + 5.5), (x0 + 2.5, yt + 2), (x0 + 6, yt + 0.4)], 0.9, 'metal', 4, **FL)
        cx = (x0 + x1) / 2                                                       # a carved soul rune, burning
        S.stroke([(cx, yt + 6.5), (cx, yt + 12.5)], 0.8, 'glow_soul', 3, **FL); S.stroke([(cx - 2.5, yt + 8.5), (cx + 2.5, yt + 8.5)], 0.8, 'glow_soul', 3, **FL)
        S.pix([(cx, yt + 8.5)], 'glow_soul', 5)
        rng = np.random.default_rng(77)                                          # the epitaph: rows of cut letters, glowing
        for y, w in ((yt + 15.5, 6.5), (yt + 18.5, 7.5), (yt + 21.5, 5.5), (yt + 24.5, 6.5)):
            x = cx - w
            while x < cx + w - 0.5:
                L = int(rng.integers(1, 4))
                S.pix([(x + q, y) for q in range(L)], 'glow_soul', 3 if rng.random() < 0.75 else 4)
                if rng.random() < 0.5: S.pix([(x + rng.integers(0, L), y - 1)], 'glow_soul', 2)
                x += L + 1 + (rng.random() < 0.3)
        S.stroke([(x0 + 13, yt + 30), (x0 + 11, yt + 33.5), (x0 + 13.5, yt + 36), (x0 + 12, yb - 1)], 0.6, 'void', 1, **FL)   # a crack
        S.poly([(x0 - 2.5, yb + 0.8), (x0 + 1, yb - 2.5), (x0 + 6, yb - 1.4), (x0 + 11, yb - 2.6), (x0 + 16, yb - 1.2), (x1 - 2, yb - 2.4),
                (x1 + 3.5, yb - 0.6), (x1 + 4, yb + 0.8)], 'leather', 1, **CL)                                   # soil on its foot
        for x in (x0 + 4, x0 + 13, x1 - 3): S.stroke([(x, yb - 1.8), (x - 1.5, yb + 0.6)], 0.6, 'leather', 2, **FL)
        # both hands on top of it, the fingers hooked over the edge onto its face
        for (x, y), tn, j in ((J['ha_f'], 3, 'ha_f'), (J['ha_n'], 4, 'ha_n')):
            carry(S, 'pt', j=j)                             # animated: each hand where its arm puts it
            S.ellipse((x, y - 1.2), 3.4, 2.4, 'flesh', tn, **dict(HFL, cast=1))
            for k in range(3):
                S.stroke([(x - 2.2 + k * 2.1, y + 0.2), (x - 2.1 + k * 2.1, y + 2.6)], 1.0, 'flesh', tn, **dict(FL, cast=1))
                S.pix([(x - 2.2 + k * 2.1, y + 2.6)], 'bone', 2)                                  # dirty nails
            S.pix([(x - 1.6, y - 2.6), (x + 0.6, y - 2.8)], 'flesh', min(5, tn + 1))                 # knuckles catching the light
    hulk(S, J, layers=dict(far_arm=far_arm, far_leg=far_leg, torso=torso, near_leg=near_leg, head=head, near_arm=near_arm, front=front),
         body=body, jaw=1.8, eye=None)
    return S

def wisp_a():
    """a soul flame: a teardrop of cyan fire with a small calm face, its tail curling behind"""
    S = new(30, 32)
    carry(S, 'flow', anchor=(13, 21), tip=(3, 23), k=1.3, tk=-1)              # animated: the tail waves and streams back
    wisp_tail(S, [(13, 21), (9, 25), (5, 25.5), (3, 23)], [5, 3.4, 2, 1], ramp='glow_soul', tones=(1, 3), seed=1)
    carry(S, 'flame', base=(15.5, 22), h=19, burn=True)                       # the fire licks and flickers
    if not live_fire(S, (15.5, 19.5), 5.4, 16.5, seed=2, body=0.55, n=7, tones=(1, 5)):    # animated: it burns
        S.poly([(10, 18), (11.5, 12), (14, 7.5), (15.5, 3), (17.5, 8), (20.5, 13), (20.5, 19), (17, 22.5), (12.5, 22)], 'glow_soul', 3,
               **GLOW((0.2, -1), (2, 4)), seed=2)
        S.poly([(13, 7), (12, 3.5), (14.2, 6)], 'glow_soul', 3, **FL); S.poly([(18.5, 9.5), (20.5, 6.5), (19.8, 10.5)], 'glow_soul', 3, **FL)
    carry(S, 'head')                                                          # the face
    S.ellipse((15.6, 17), 3.6, 3.4, 'glow_soul', 4, **FL); S.ellipse((15.2, 16.5), 1.8, 1.6, 'glow_soul', 5, **FL)
    if opt('face', True):
        e = opt('eyes', 'open')
        fpix(S, [([(14.5, 16.5), (17.5, 16.3)] if e == 'open' else [(14, 16.5), (15, 16.5), (17, 16.3), (18, 16.3)] if e == 'shut' else [], 'slate', 0),
                 ([(16, 18.8)] if opt('mouth', 1) == 1 else [(16, 18.8), (16, 19.8)] if opt('mouth', 1) == 2 else [], 'slate', 1)])
    uncarry(S)
    motes(S, (4, 4, 27, 30), 6, 3, tones=(2, 3, 4))
    return S


def wisp_b():
    """a skull lantern: a small skull wreathed in soul fire, the flames streaming back off the crown"""
    S = new(30, 32)
    if not live_fire(S, (14.5, 17.5), 5.4, 19, seed=13, lean=-0.6, body=0.3, n=7, tones=(1, 5)):   # animated: it burns, leaning back
        for i, (dx, dy, L) in enumerate(((-2, -1, 9), (0, -3, 8), (2, -3.5, 6))):
            carry(S, 'flow', anchor=(14 + dx, 15 + dy), tip=(2 + dx * 0.5, 9 + dy - i * 1.5), k=1.1, tk=-1.3, ph=i * 1.1, burn=True)   # streaming back
            wisp_tail(S, [(14 + dx, 15 + dy), (10 + dx, 10 + dy), (5 + dx, 8 + dy - i), (2 + dx * 0.5, 9 + dy - i * 1.5)][:4], [4, 3, 1.8, 0.8],
                      ramp='glow_soul', tones=(2, 4), seed=10 + i, specks=2)
        carry(S, 'flame', base=(15, 23), h=12, k=0.8, burn=True)
        flame(S, (15, 18), 5.2, 5, seed=13, tones=(2, 4), tongues=2, th=0.6)
    carry(S, 'head')
    skull_r(S, (16.5, 19), 8, tone=4, eye=opt('eye', 'glow_soul'), jaw_open=opt('jaw', 1))
    uncarry(S)
    motes(S, (3, 12, 28, 31), 5, 14, tones=(2, 3))
    return S


def wisp_c():
    """a lost soul: a tiny hooded ghost with its arms out, a soul spark cupped in its hands, its body a curling tail"""
    S = new(30, 32)
    if not live_wisp(S, [(13, 15), (13, 22), (10, 27), (5.5, 28.5), (3, 26.5)], [7, 6, 4, 2.2, 1], ramp='glow_ghost', tones=(1, 4), seed=21,
                     amp=1.4, K=3.6, tk=-1, twist=0.3, puffs=4, lag=2.0, lk=1.2):    # animated: the tail redrawn as it flows
        carry(S, 'flow', anchor=(13, 15), tip=(3, 26.5), k=1.2, tk=-1)          # animated: the tail waves and streams back
        wisp_tail(S, [(13, 15), (13, 22), (10, 27), (5.5, 28.5), (3, 26.5)], [7, 6, 4, 2.2, 1], ramp='glow_ghost', tones=(1, 4), seed=21)
    uncarry(S)
    S.stroke(qc(S, 'arm_f', [(15, 17), (19, 18.5), (21.5, 18)]), [2, 1.6, 1.3], 'glow_ghost', 3, **GLOW((0, -1), (2, 4)))
    carry(S, 'head')
    S.ellipse((13.5, 10.5), 4.6, 5, 'glow_ghost', 4, **GLOW((0.4, -1), (2, 5)), seed=22)
    S.poly([(11.5, 6), (12, 2.5), (15, 6)], 'glow_ghost', 4, **FL)
    S.ellipse((15.5, 11.5), 2.4, 2.8, 'void', 1, **FL)
    fpix(S, [([(15, 11), (17, 11)] if opt('eyes', 'open') == 'open' else [], 'glow_soul', 5)])
    carry(S, 'hand_n')                                                        # the spark rides the cupped hands
    if opt('spark', True):
        S.ellipse((23.5, 17.5), 2, 2, 'glow_soul', 4, **GLOW((0, -1), (3, 5))); fpix(S, [([(23.5, 17)], 'glow_soul', 5)])
    S.stroke(qc(S, 'arm_n', [(13, 16), (18, 18.8), (22, 19)]), [1.8, 1.4, 1.2], 'glow_ghost', 4, **GLOW((0, -1), (3, 5)))
    uncarry(S)
    motes(S, (18, 10, 29, 24), 4, 23, tones=(2, 3))
    return S


# ================================================================ wraith: the spirits that hunt in the front line
def wraith_a():
    """the reaper: a tattered hood and cloak that fade into ghost light below the waist, both bone hands on a scythe
    held in front of him"""
    S = new(50, 50)
    carry(S, 'flow', anchor=(24, 30), tip=(22, 46), k=1.4, tk=1)              # animated: the tatters wave and stream back
    tatters(S, np.arange(14, 34, 2.4), lambda x: 30 + abs(x - 24) * 0.2, 16, [('glow_ghost', 1), ('glow_ghost', 2), ('slate', 2)], seed=31, lean=-0.25)
    uncarry(S)
    robe(S, (16, 16), (31, 16), (13, 34), (34, 33), r='slate', tone=2, seed=32)
    sleeve(S, *qc(S, 'arm_f', [(21, 17), (23.5, 27.5)]), r='slate', tone=1)
    carry(S, 'head')
    hood(S, (23, 11), r='slate', tone=3, w=1.2, seed=33)
    uncarry(S)
    L = lambda u: (24 + 6 * u, 29 - 8.5 * u)                # the snath, through both hands
    sleeve(S, *qc(S, 'arm_n', [(25, 17), (29, 21.5)]), w0=3.6, w1=4.8, r='slate', tone=3)
    carry(S, 'lie', pivot=L(1), key='drop_n', on='hand_n')  # animated: the scythe turns with the near hand (or lies dropped)
    shaft(S, L(-2.1), L(2.75), 1.7, 'wood', 2)
    top = L(2.75)
    S.stroke([top, (top[0] + 4, top[1] - 2.5), (top[0] + 7.5, top[1] - 1), (top[0] + 9, top[1] + 3.5), (top[0] + 8, top[1] + 8)],
             [2.8, 3.2, 2.8, 1.8, 0.6], 'metal', 3, **MT)
    S.stroke([(top[0] + 3.6, top[1] - 1.6), (top[0] + 7, top[1] - 0.2), (top[0] + 8.3, top[1] + 3.6)], 0.7, 'silver', 5, **FL)
    S.stroke([(top[0] - 0.8, top[1] + 0.6), (top[0] + 1, top[1] - 0.8)], 1.6, 'metal', 2, **FL)
    carry(S, 'hand_f')                                      # the bone hands on the snath
    S.ellipse(L(0), 1.8, 1.7, 'bone', 3, **BONE); S.pix([(L(0)[0] + 1.2, L(0)[1] - 0.5)], 'bone', 4)
    carry(S, 'hand_n')
    S.ellipse(L(1), 1.8, 1.7, 'bone', 4, **BONE); S.pix([(L(1)[0] + 1.3, L(1)[1] + 0.2), (L(1)[0] - 0.6, L(1)[1] + 1.4)], 'bone', 3)
    carry(S, 'flow', anchor=(24, 30), tip=(22, 46), k=1.4, tk=1)
    for x in (16, 21, 26, 31): S.pix([(x, 41 + (x % 3)), (x - 1, 44)], 'glow_ghost', 2)
    uncarry(S)
    motes(S, (10, 34, 38, 49), 6, 34, ramp='glow_ghost', tones=(1, 2, 3))
    return S


def wraith_b():
    """the banshee: a gaunt ghost woman mid-wail, one heavy lock of hair streaming back with two loose strands, one
    long-fingered hand reaching out, her gown tearing into wisps behind her"""
    S = new(50, 48)
    for j, (pts, w, sd) in enumerate((([(26, 29), (26.5, 35), (24, 41), (19.5, 44.5)], [4.5, 3.6, 2.2, 0.8], 45),
                                      ([(23, 28), (19, 33.5), (13, 35.5), (8, 33.5)], [4.5, 3.4, 2, 0.7], 46),
                                      ([(25, 27), (23, 33), (18.5, 38.5), (12, 40.5), (7, 39)], [9, 7.5, 5.5, 3, 1.1], 41))):
        if not live_wisp(S, pts, w, ramp='glow_ghost', tones=(1, 3), seed=sd, ph=j * 1.4, amp=1.5, K=3.4, tk=1 if j == 0 else -0.6,
                         twist=0.4, puffs=3, lag=2.5, lk=1.3):            # animated: the gown's wisps redrawn as they flow
            carry(S, 'flow', anchor=pts[0], tip=pts[-1], k=1.3, tk=1 if j == 0 else -0.6, ph=j * 1.4, drift=True, dk=1.7)   # animated: the gown wisps drift
            wisp_tail(S, pts, w, ramp='glow_ghost', tones=(1, 3), seed=sd, specks=3)
    uncarry(S)
    S.poly([(21, 14), (30, 13.5), (31.5, 20), (29, 28.5), (21.5, 29)], 'glow_ghost', 3, **GLOW((0.3, -1), (2, 4)), seed=42)
    S.stroke([(22, 27.5), (29.5, 27)], 1, 'glow_ghost', 2, **FL)
    S.stroke(qc(S, 'arm_f', [(23, 16), (17, 22), (12, 25)]), [2.2, 1.8, 1.2], 'glow_ghost', 2, **GLOW((1, 0), (1, 3)))
    HAIR = [([(27, 12.5), (21, 13.5), (15, 15.5), (9, 19), (4.5, 21)], [2.4, 2.2, 1.7, 1.0, 0.5], (1, 2), 0.0),      # back to front
            ([(22, 12), (15, 14.5), (9, 18), (5, 18.5)], [1, 0.8, 0.6, 0.5], (2, 2), 1.6),
            ([(28, 10), (20, 10.5), (13, 12.5), (7, 15.5), (2.5, 18)], [3.2, 3.0, 2.4, 1.5, 0.6], (2, 3), 0.5),
            ([(28.5, 7), (19, 7), (11, 9.5), (4, 13), (-0.5, 15)], [3.4, 3.2, 2.6, 1.6, 0.6], (2, 4), 1.0),
            ([(28.5, 4.5), (20, 3.8), (12, 5.5), (5, 9), (0, 10.5)], [2.6, 2.4, 1.9, 1.2, 0.5], (3, 4), 1.5),
            ([(23, 5.5), (16, 3), (10, 1.5), (4.5, 2.5)], [1, 0.8, 0.6, 0.4], (3, 3), 2.2)]
    if not all([live_wisp(S, pts, w, on='head', ramp='glow_ghost', tones=tn, seed=47 + j, ph=ph, amp=1.6, K=3.2, tk=-0.5, twist=0.25,
                          hl=tn[1] >= 3, lag=3.0, lk=1.6) for j, (pts, w, tn, ph) in enumerate(HAIR)]):   # animated: long hair, strand by strand
        carry(S, 'flow', anchor=(28, 8), tip=(2, 15), on='head', k=1.0, tk=-0.5, kk=0.35, drift=True, dk=1.5)  # the lock of hair drifts
        S.poly([(30, 4), (24, 3), (17, 4), (10, 7.5), (4, 12.5), (2, 15), (6, 13.5), (12, 11.5), (18, 11), (24, 12.5), (28.5, 13)],
               'glow_ghost', 3, **GLOW((1, 0.2), (1, 4)), seed=47)
        S.stroke([(28, 4.2), (22, 3.6), (15, 5), (9, 8.5)], 0.9, 'glow_ghost', 5, **FL)
        carry(S, 'flow', anchor=(26, 5), tip=(5, 2.5), on='head', k=1.3, tk=-0.5, kk=0.4, ph=0.8, drift=True, dk=2.0)
        S.stroke([(23, 5.5), (16, 3), (10, 1.5), (5, 2.5)], [1, 0.8, 0.5], 'glow_ghost', 3, **FL)
        carry(S, 'flow', anchor=(25, 11), tip=(5, 18.5), on='head', k=1.3, tk=-0.5, kk=0.4, ph=1.6, drift=True, dk=2.0)
        S.stroke([(22, 12), (15, 14.5), (9, 18), (5, 18.5)], [1, 0.8, 0.5], 'glow_ghost', 2, **FL)
    carry(S, 'head')
    S.ellipse((29, 9.5), 4.2, 5, 'glow_ghost', 4, **GLOW((0.4, -1), (3, 5)), seed=43)
    S.stroke([(26, 4.5), (31, 4), (34, 6.5)], 1.8, 'glow_ghost', 2, **FL)
    S.ellipse((30.5, 8.5), 1, 1.1, 'void', 0, **FL); S.ellipse((33, 8.3), 0.8, 1, 'void', 0, **FL)
    fpix(S, [([(30.5, 8.5), (33, 8.3)] if opt('eye', 'glow_soul') else [], 'glow_soul', 5)])
    m = opt('mouth', 1.0); S.ellipse((32, 12.6), 1.2 * min(1.3, m), 1.9 * m, 'void', 0, **FL)
    for k, (r, tn) in enumerate(opt('rings', ((3.5, 4), (6, 3), (8.5, 2)))):                           # the wail
        S.stroke([(34 + r * 0.6, 12.6 - r * 0.8), (35 + r, 12.6), (34 + r * 0.6, 12.6 + r * 0.8)], 0.8, 'glow_ghost', tn, **FL)
    uncarry(S)
    S.stroke(qc(S, 'arm_n', [(28, 16), (34, 19), (39, 19)]), [2.2, 1.8, 1.4], 'glow_ghost', 4, **GLOW((0, -1), (3, 5)))
    carry(S, 'hand_n')                                                        # the long fingers and the manacle on the wrist
    for d in (-1.2, 0, 1.2): S.stroke([(39, 19 + d * 0.5), (42.5, 19.5 + d * 1.4)], 0.6, 'glow_ghost', 5, **FL)
    S.stroke([(35.5, 18.5), (38, 19.8)], 1.2, 'metal', 3, **FL)
    carry(S, 'pend', pivot=(37, 20.5), on='hand_n')                           # its broken chain hangs straight down
    chain(S, [(37, 20.5), (36.5, 27)] if animating() else [(37, 20.5), (37.5, 24), (36, 27)], 'metal', 4, 2)
    uncarry(S)
    motes(S, (8, 30, 40, 47), 5, 44, ramp='glow_ghost', tones=(1, 2, 3))
    return S


def wraith_c():
    """the lantern bearer: a stooped, hooded ghost bound in chains, a hooked staff with a soul lantern swinging from it"""
    S = new(48, 52)
    carry(S, 'lie', pivot=(31, 21), key='drop_n', on='hand_n')               # animated: the staff in the near hand (or dropped)
    shaft(S, (30, 50), (35, 4), 1.6, 'wood', 2)
    S.stroke([(35, 4.5), (37, 1.5), (40.5, 2), (41.5, 5.5)], 1.2, 'metal', 3, **FL)
    carry(S, 'pend', pivot=(41.5, 5.5), on='lie', on_kw=dict(pivot=(31, 21), key='drop_n', on='hand_n'), drop='drop_l')   # the lantern swings
    S.stroke([(41.5, 5.5), (41.5, 9)], 0.6, 'metal', 4, **FL); lantern(S, (41.5, 13.5), seed=51)
    carry(S, 'flow', anchor=(22, 33), tip=(20, 48), k=1.4, tk=1)
    tatters(S, np.arange(12, 32, 2.4), lambda x: 32 + abs(x - 22) * 0.15, 16, [('glow_ghost', 1), ('plum', 2), ('glow_ghost', 2)], seed=52, lean=-0.3)
    uncarry(S)
    robe(S, (14, 17), (29, 16), (11, 36), (31, 35), r='plum', tone=2, seed=53)
    sleeve(S, *qc(S, 'arm_f', [(19, 18), (21, 29)]), r='plum', tone=1); uncarry(S)
    S.poly([(13, 17), (18, 12), (26, 12), (30, 17), (27, 21), (16, 21.5)], 'plum', 3, **CL, seed=54)
    carry(S, 'head')
    hood(S, (24, 11), r='plum', tone=3, w=1.15, seed=55, peak=(-3, -6))
    carry(S, 'hand_f')
    S.ellipse((21, 29.5), 1.8, 1.6, 'bone', 3, **BONE)
    carry(S, 'pend', pivot=(20.5, 31), on='hand_f')
    chain(S, [(20.5, 31), (19.5, 42)] if animating() else [(20.5, 31), (19, 35), (20.5, 39), (18.5, 42)], 'metal', 4, 2)
    uncarry(S)
    sleeve(S, *qc(S, 'arm_n', [(24, 18), (30, 21.5)]), w0=3.6, w1=4.8, r='plum', tone=3)
    carry(S, 'hand_n')
    S.ellipse((31, 21), 1.9, 1.8, 'bone', 4, **BONE)
    S.stroke([(29.5, 22.5), (31.5, 22.2)], 1.2, 'metal', 3, **FL)
    carry(S, 'pend', pivot=(30, 23.5), on='hand_n')
    chain(S, [(30, 23.5), (29.5, 32)] if animating() else [(30, 23.5), (28.5, 28), (29.5, 32)], 'metal', 4, 2)
    uncarry(S)
    chain(S, [(14, 24), (22, 25.5), (30, 24)], 'metal', 4, 2)
    motes(S, (8, 36, 36, 51), 6, 56, ramp='glow_ghost', tones=(1, 2, 3)); motes(S, (36, 10, 47, 22), 4, 57)
    return S


# ================================================================ acolyte: the necromancer's novices
def acolyte_a():
    """the novice: a plum hooded robe, a grimoire on a chain, a soul flame held up in an open palm"""
    S = new(40, 46)
    carry(S, 'robe')                                            # animated: the hem stays on the ground
    robe(S, (14, 16), (24, 15.5), (11, 44), (28, 44), r='plum', tone=2, seed=61)
    uncarry(S)
    sleeve(S, *qc(S, 'arm_f', [(16, 17), (14, 28)]), r='plum', tone=1)
    carry(S, 'hand_f'); S.ellipse((14.5, 29), 1.6, 1.5, 'bone', 3, **BONE)
    S.poly([(10, 29), (15, 28.5), (16, 34), (10.5, 34.5)], 'leather', 2, **CL); S.stroke([(15.5, 29), (16, 34)], 0.8, 'bone', 4, **FL)
    S.pix([(12.5, 31.5)], 'glow_soul', 4); chain(S, [(15, 28), (17, 25.5), (17.5, 23)], 'silver', 3, 1)
    uncarry(S)
    S.poly([(13, 16), (19, 13), (25, 15), (25, 19), (14, 20)], 'plum', 3, **CL)
    S.stroke([(14, 27.5), (25, 27)], 1.2, 'leather', 3, **FL); S.pix([(22, 28.5), (22, 30)], 'leather', 3); S.pix([(22, 31)], 'bone', 4)
    carry(S, 'head')
    hood(S, (20, 10), r='plum', tone=3, seed=63)
    uncarry(S)
    sleeve(S, *qc(S, 'arm_n', [(22, 17), (27, 22)]), r='plum', tone=3)
    carry(S, 'hand_n'); S.ellipse((28, 21.5), 1.7, 1.7, 'bone', 4, **BONE)
    k = opt('palm', 1.0)                                        # the soul flame in the palm: swells to cast, gone once thrown
    if k > 0:
        carry(S, 'flame', base=(28.5, 19.5), h=8, on='hand_n', burn=True)
        if not live_fire(S, (28.5, 19.2), 2.3 * k, 8.5 * k, seed=64, on='hand_n', body=0.35, n=5, embers=3, tones=(2, 5)):
            flame(S, (28.5, 19.5 - 3 * k), 2.4 * k, 2.4 * k, seed=64, tones=(2, 5), tongues=2, th=1.4)
    uncarry(S)
    motes(S, (24, 6, 36, 22), 4, 65)
    return S


def acolyte_b():
    """the censer bearer: a skeletal novice in a black robe, swinging a censer that pours out soul smoke"""
    S = new(42, 46)
    carry(S, 'robe')
    robe(S, (14, 16), (24, 15.5), (11, 44), (28, 44), r='slate', tone=2, seed=71)
    uncarry(S)
    sleeve(S, *qc(S, 'arm_f', [(16, 17), (14, 28)]), r='slate', tone=1)
    carry(S, 'hand_f'); S.ellipse((14.5, 29), 1.5, 1.4, 'bone', 3, **BONE)
    uncarry(S)
    S.poly([(13, 16), (19, 13), (25, 15), (25, 19), (14, 20)], 'slate', 3, **CL)
    carry(S, 'robe')
    S.stroke([(14, 27.5), (25, 27)], 1.2, 'crimson', 2, **FL); S.stroke([(22, 27.2), (23, 33)], 1, 'crimson', 2, **FL)
    carry(S, 'head')
    S.poly([(15, 13), (15.5, 6), (20, 3.2), (25, 4), (28, 7.5), (27.5, 12.5), (25, 16), (19, 17)], 'slate', 3, **CL)
    S.ellipse((23.5, 11), 3.2, 3.8, 'void', 0, **FL)
    skull_r(S, (21.5, 11.5), 6, tone=4, eye=opt('eye', 'glow_soul'))
    S.poly([(18.4, 7.5), (25, 7.2), (25, 8.6), (21, 8.8), (20.4, 10), (20.2, 15), (18.4, 15)], 'void', 1, **FL)
    if not animating(): S.pix([(20, 9), (19.6, 13.5), (20.4, 14.4)], 'bone', 2)
    S.stroke([(19.5, 7.4), (24, 6.8), (27.8, 8.6)], 1.3, 'slate', 4, **FL)
    uncarry(S)
    sleeve(S, *qc(S, 'arm_n', [(22, 17), (26.5, 24)]), r='slate', tone=3)
    carry(S, 'hand_n'); S.ellipse((27.5, 24.5), 1.7, 1.7, 'bone', 4, **BONE)
    carry(S, 'pend', pivot=(28, 25.5), on='hand_n', key='cs', drop='drop_c')     # animated: the censer swings on its chain
    chain(S, [(28, 25.5), (30.5, 28.5), (32, 31)], 'silver', 4, 2)
    S.ellipse((33.5, 33.5), 2.6, 2.4, 'gold', 3, **MT); S.stroke([(31, 33.5), (36, 33.5)], 0.8, 'gold', 1, **FL)
    S.pix([(32.5, 32.5), (34.5, 32.6)], 'glow_soul', 5); S.pix([(33.5, 31)], 'gold', 5)
    if opt('smoke', True):                                      # the smoke rises straight up off the censer, however it swings
        if not live_fire(S, (33.6, 31.4), 2.3, 10.5, seed=73, on='pend', on_kw=dict(pivot=(28, 25.5), on='hand_n', key='cs', drop='drop_c'),
                         body=0.3, n=5, embers=4, tones=(1, 5)):   # animated: it burns straight up, however the censer tilts
            carry(S, 'ride', on='pend', on_kw=dict(pivot=(28, 25.5), on='hand_n', key='cs', drop='drop_c'), pt=(34, 31), k=1.0, h=20, lag='smoke_lag', burn=True)
            wisp_tail(S, [(34, 31), (36.5, 26), (35, 21), (37.5, 16), (36, 11)], [2.6, 2.4, 2, 1.4, 0.8], ramp='glow_soul', tones=(1, 4), seed=73)
            wisp_tail(S, [(35.5, 32), (38.5, 29), (38, 25), (40, 21)], [1.8, 1.6, 1.2, 0.6], ramp='glow_soul', tones=(1, 3), seed=74)
    uncarry(S)
    motes(S, (26, 8, 40, 30), 5, 72, tones=(2, 3))
    return S


def acolyte_c():
    """the masked cultist: a crimson-lined black robe, a pale bone mask under the hood, a ritual knife held low at the
    side and a blood bowl held out in front"""
    S = new(40, 46)
    carry(S, 'robe')
    robe(S, (14, 16), (24, 15.5), (11, 44), (28, 44), r='cloth', tone=3, seed=81)
    S.poly([(23.5, 18), (27.5, 44), (24, 44), (21.5, 20)], 'crimson', 2, **CL)
    uncarry(S)
    sleeve(S, *qc(S, 'arm_f', [(23, 17), (28, 21.5)]), r='cloth', tone=2)
    carry(S, 'hand_f'); S.ellipse((29, 21.5), 1.7, 1.7, 'bone', 3, **BONE)
    S.poly([(27.5, 20), (33.5, 20), (32.5, 23), (28.5, 23)], 'metal', 3, **MT)
    if opt('blood', True): S.stroke([(28, 20.1), (33, 20.1)], 0.9, 'crimson', 4, **FL)
    if opt('drip', True): S.pix([(31.5, 24), (31.5, 25.5), (31, 27)], 'crimson', 3)
    uncarry(S)
    S.poly([(13, 16), (19, 13), (25, 15), (25, 19), (14, 20)], 'cloth', 4, **CL)
    carry(S, 'robe')
    S.stroke([(14, 27.5), (25, 27)], 1.2, 'crimson', 3, **FL)
    carry(S, 'head')
    hood(S, (20, 10), r='cloth', tone=4, seed=83, eyes=None, face='void')
    S.poly([(20.6, 7.6), (24.6, 7.8), (25.3, 10.6), (24.6, 14.2), (22.6, 15.2), (21, 14), (20.3, 10.6)], 'bone', 4, **BONE)
    fpix(S, [([(22.4, 10), (24.1, 10)], 'void', 0)])                         # two plain black eye holes
    S.stroke([(23.2, 11), (23.2, 13.6)], 0.6, 'bone', 2, **FL)
    uncarry(S)
    sleeve(S, *qc(S, 'arm_n', [(17, 17), (19.5, 27)]), r='cloth', tone=3)
    carry(S, 'hand_n'); S.ellipse((20, 28.5), 1.7, 1.7, 'bone', 4, **BONE)
    carry(S, 'lie', pivot=(20, 28.5), key='drop_n', on='hand_n')                # the knife (or where it lies, dropped)
    S.stroke([(21, 29), (25, 30.6), (28.5, 30.8), (31, 29.6)], [2.2, 1.9, 1.3, 0.5], 'silver', 4, **MT)
    S.stroke([(22, 28.8), (25.5, 30), (29.5, 30)], 0.7, 'silver', 5, **FL)
    S.stroke([(18.6, 28), (21.4, 29)], 1.1, 'gold', 3, **FL)
    uncarry(S)
    return S


def gravepriest_a():
    """the high priest: a tall black mitre with a soul gem, a skull face, a silver stole, a crook with a lantern"""
    S = new(46, 54)
    carry(S, 'lie', pivot=(34.3, 24.5), key='drop_n', on='hand_n')              # animated: the crook rides the near hand
    shaft(S, (34, 52), (36, 7), 1.6, 'metal', 2)
    S.stroke([(36, 7.5), (36, 3), (39.5, 1.5), (42.5, 3.5), (42, 7)], 1.3, 'silver', 3, **MT); S.pix([(39.5, 1.5)], 'silver', 5)
    carry(S, 'pend', pivot=(42, 7), on='lie', on_kw=dict(pivot=(34.3, 24.5), key='drop_n', on='hand_n'), key='lsw', drop='drop_l')
    S.stroke([(42, 7), (42, 9)], 0.6, 'metal', 4, **FL); lantern(S, (42, 13.5), seed=91)
    carry(S, 'robe')
    robe(S, (15, 19), (29, 18.5), (10, 52), (33, 52), r='cloth', tone=3, seed=92, ragged_hem=False)
    for x0, x1 in ((19, 17), (24, 25)): S.stroke([(x0, 20), (x1, 51)], 2.2, 'silver', 3, **MT)
    S.pix([(17.3, 30), (17.5, 40), (24.7, 30), (24.9, 40)], 'bone', 5)
    S.pix([(18, 50), (24.5, 50)], 'glow_soul', 4)
    uncarry(S)
    sleeve(S, *qc(S, 'arm_f', [(17, 20), (15, 33)]), r='cloth', tone=2)
    carry(S, 'hand_f'); S.ellipse((15.5, 34), 1.6, 1.5, 'bone', 3, **BONE)
    uncarry(S)
    S.poly([(14, 19.5), (21, 16), (29, 18), (29, 23), (15, 24)], 'cloth', 4, **CL)
    S.stroke([(14.5, 20), (21, 16.5), (28.5, 18.5)], 1.0, 'silver', 4, **FL)
    carry(S, 'head')
    skull_r(S, (23.5, 13), 8, tone=4, eye=opt('eye', 'glow_soul'))
    carry(S, 'ride', on='head', pt=(22.4, 9.5), drop='drop_m')                   # the mitre (it falls off when he dies)
    S.poly([(17.5, 9.5), (19.5, 1), (22, -1), (24.5, 1.5), (27, 9), (22.5, 10.5)], 'cloth', 4, **CL)
    S.stroke([(17.5, 9.5), (27, 9)], 1.4, 'silver', 3, **MT); S.stroke([(22, 0), (22.4, 9)], 1.0, 'silver', 3, **FL)
    S.ellipse((22.4, 5), 1.2, 1.2, 'glow_soul', 5 if opt('gem', True) else 2, **FL)
    uncarry(S)
    sleeve(S, *qc(S, 'arm_n', [(25, 21), (33, 25)]), r='cloth', tone=4)
    carry(S, 'hand_n'); S.ellipse((34.3, 24.5), 1.8, 1.8, 'bone', 4, **BONE)
    uncarry(S)
    motes(S, (36, 14, 46, 28), 4, 93)
    return S


def gravepriest_b():
    """the bone bishop: a skeleton in plum and gold, a crown of finger bones, a rosary of little skulls, and an open
    tome floating in front with its pages lit by soul fire"""
    S = new(48, 54)
    carry(S, 'robe')
    robe(S, (15, 19), (29, 18.5), (10, 52), (33, 52), r='plum', tone=2, seed=101)
    S.stroke([(20.5, 20), (18.5, 51)], 2.4, 'gold', 2, **MT); S.pix([(19.4, 28), (19, 36), (18.7, 44)], 'gold', 4)
    uncarry(S)
    sleeve(S, *qc(S, 'arm_f', [(17, 20), (16, 32)]), r='plum', tone=1)
    carry(S, 'hand_f'); S.ellipse((16.5, 33), 1.6, 1.5, 'bone', 3, **BONE)
    uncarry(S)
    S.poly([(14, 19.5), (21, 16), (29, 18), (29, 23), (15, 24)], 'plum', 3, **CL)
    for i, (x, y) in enumerate(((16, 21), (18.5, 24.5), (22, 26.5), (25.5, 25), (27.5, 21.5))):
        S.pix([(x, y)], 'bone', 4); S.pix([(x, y + 1)], 'void', 1)
    S.pix([(22, 28), (22, 29.5)], 'bone', 4); S.pix([(21.5, 30.5), (22.5, 30.5)], 'bone', 3)
    carry(S, 'head')
    skull_r(S, (23.5, 13), 8, tone=4, eye=opt('eye', 'glow_soul'))
    for i, dx in enumerate((-3, -1, 1, 3)): S.stroke([(23.5 + dx, 9), (23 + dx * 1.3, 4.5 - (i % 2) * 1.5)], [1.4, 0.7], 'bone', 4 - (i % 2), **BNS)
    S.stroke([(19.5, 9), (27.5, 8.6)], 1.4, 'gold', 3, **MT); S.pix([(23.5, 8.7)], 'glow_soul', 5 if opt('eye', 1) else 2)
    uncarry(S)
    sleeve(S, *qc(S, 'arm_n', [(25, 21), (31, 27)]), r='plum', tone=3)
    carry(S, 'hand_n'); S.ellipse((32, 27.5), 1.7, 1.7, 'bone', 4, **BONE)
    TK = dict(on='body', pt=(38, 21), off='tome', turn='tome_a', drop='drop_t')                 # animated: the tome floats on its own
    carry(S, 'ride', **TK)
    lit = opt('pages', 4)
    S.poly([(32, 18), (38, 16), (44, 18.5), (44.5, 25), (38, 23), (32.5, 25)], 'linen', 4, **CL)
    S.stroke([(38, 16.3), (38, 23)], 0.8, 'leather', 2, **FL)
    for k in range(3):
        if lit:
            S.stroke([(33.5, 19.5 + k * 1.6), (37, 18.5 + k * 1.6)], 0.5, 'glow_soul', lit, **FL)
            S.stroke([(39, 18.5 + k * 1.6), (43, 19.8 + k * 1.6)], 0.5, 'glow_soul', lit, **FL)
    S.poly([(31.5, 24.8), (38, 23.2), (45, 25.5), (44.5, 26.6), (38, 24.5), (32, 26)], 'leather', 2, **CL)
    if opt('loose', True):
        carry(S, 'ride', **dict(TK, off2='pages_off'))
        for i, (x, y) in enumerate(((36, 12), (40.5, 10), (44, 13))): S.poly([(x, y), (x + 2.5, y - 0.8), (x + 3, y + 1.8), (x + 0.4, y + 2.5)], 'linen', 4, **FL)
        S.pix([(41.5, 11)], 'glow_soul', 5)
    uncarry(S)
    motes(S, (30, 6, 47, 28), 6, 102)
    return S


def gravepriest_c():
    """the bell keeper: a wide-brimmed hat over a hood, a long coat, a funeral bell hung on a tall staff, a shovel
    slung across the back"""
    S = new(48, 54)
    carry(S, 'robe')                                            # animated: the shovel's blade rests on the ground behind him
    shaft(S, (9, 46), (24, 8), 1.4, 'wood', 3); S.poly([(5, 44), (9.5, 42), (12, 47.5), (8, 51), (4, 49)], 'metal', 3, **MT)
    carry(S, 'lie', pivot=(34.5, 22), key='drop_n', on='hand_n')                # animated: the bell staff rides the near hand
    shaft(S, (35, 52), (36.5, 4), 1.6, 'wood', 2)
    S.stroke([(36.5, 4.5), (40, 3), (43, 5)], 1.3, 'metal', 3, **FL)
    carry(S, 'pend', pivot=(43, 5.5), on='lie', on_kw=dict(pivot=(34.5, 22), key='drop_n', on='hand_n'), key='bsw', drop='drop_b')
    S.poly([(41, 6), (45, 6), (46.2, 12), (39.8, 12)], 'gold', 3, **MT); S.stroke([(39.5, 12.2), (46.5, 12.2)], 1.2, 'gold', 2, **FL)
    S.pix([(43 + opt('clapper', 0), 13.5)], 'gold', 4); S.pix([(41.8, 7.5)], 'gold', 5)
    carry(S, 'robe')
    robe(S, (15, 19), (29, 18.5), (11, 52), (33, 52), r='leather', tone=2, seed=111, folds=5)
    S.stroke([(22.5, 19), (22, 51)], 0.8, 'leather', 1, **FL); S.pix([(23.5, 24), (23.4, 30), (23.3, 36)], 'metal', 4)
    uncarry(S)
    sleeve(S, *qc(S, 'arm_f', [(17, 20), (16, 32)]), r='leather', tone=1)
    carry(S, 'hand_f'); S.ellipse((16.5, 33), 1.6, 1.5, 'flesh', 3, **FLS)
    carry(S, 'robe')
    S.stroke([(15, 31), (29, 30)], 1.4, 'leather', 3, **FL)
    carry(S, 'pend', pivot=(17, 32.5), on='body', key='lnsw', drop='drop_l')
    lantern(S, (17, 37), seed=112)
    uncarry(S)
    S.poly([(14, 19.5), (21, 15.5), (29, 17.5), (30, 24), (15, 25)], 'slate', 3, **CL, tex=[dict(kind='folds', sx=1, sy=2, thr=0.6)])
    carry(S, 'head')
    hood(S, (23, 12), r='slate', tone=2, seed=113, open_w=2.4)
    S.ellipse((25, 13.3), 2, 2.4, 'flesh', 2, **FLS)
    e = opt('eye', 'glow_soul')
    if e: fpix(S, [([(24.6, 12.5), (26.3, 12.4)], e, 5)])
    S.poly([(13, 9), (18, 7.5), (20, 2.5), (26, 2), (28, 7), (34, 8), (33, 9.6), (13.5, 10.6)], 'cloth', 4, **CL)
    S.stroke([(18.5, 7.2), (28, 6.8)], 1.1, 'crimson', 2, **FL)
    uncarry(S)
    sleeve(S, *qc(S, 'arm_n', [(25, 21), (33, 22)]), r='leather', tone=3)
    carry(S, 'hand_n'); S.ellipse((34.5, 22), 1.8, 1.8, 'flesh', 3, **FLS)
    uncarry(S)
    motes(S, (38, 12, 48, 24), 3, 114, ramp='gold', tones=(3, 4))
    return S


DESIGNS = dict(thrall=[thrall_a, thrall_b, thrall_c], warrior=[warrior_a, warrior_b, warrior_c], archer=[archer_a, archer_b, archer_c],
               spearman=[spearman_a, spearman_b, spearman_c], boneguard=[boneguard_a, boneguard_b, boneguard_c],
               ghoul=[ghoul_a, ghoul_b, ghoul_c], rotting=[rotting_a, rotting_b, rotting_c],
               bileghoul=[bileghoul_a, bileghoul_b, bileghoul_c],
               hulk=[hulk_a, hulk_b, hulk_c], wisp=[wisp_a, wisp_b, wisp_c], wraith=[wraith_a, wraith_b, wraith_c],
               acolyte=[acolyte_a, acolyte_b, acolyte_c], gravepriest=[gravepriest_a, gravepriest_b, gravepriest_c])


def render_unit(fn):
    return fn().render(**STYLE)


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for u in sys.argv[2:] or list(DESIGNS):
        for i, fn in enumerate(DESIGNS[u]):
            img, em = render_unit(fn); n = f'{u}_{"ABC"[i]}'
            img.save(f'{out}/{n}.png'); em.save(f'{out}/{n}_e.png'); preview(img, 6, (6, 52, 74)).save(f'{out}/{n}_x6.png')
