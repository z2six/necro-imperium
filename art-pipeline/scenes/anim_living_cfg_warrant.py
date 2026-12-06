"""Animation settings for the Death Warrant heroes (scenes/living_designs_warrant.py), the owner's picks from review
20261206-1303: knight A (Ser Corvin, poleaxe), inquisitor B (Maelis, masked, branding iron), hunter A (Wendel Ashgrave,
two hand axes; rev1 lantern on the hip), the fourth A (Lisandre Vey, the duellist, rapier and parrying dagger).
Format as scenes/anim_living_cfg.py; bosses in scale (k 1.3, like Brann). Drawn facing right, flipped by the export."""
import math
from scenes import living_designs_warrant as D
from scenes.anim_living import LUnit as Unit
from scenes.anim_living_cfg import let_go, _dir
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


def inquisitor_b():
    """Maelis: draws the branding iron back to the hip, the sun on its end flaring red, and drives it at the dead with a
    long step; holds it there a beat, then draws back. Drops the iron and falls"""
    a0 = -0.32; ha = (30.5, 26.5); tip = add(ha, _dir(a0, 11.0))
    return Unit('inquisitor_b', D.inquisitor_b, dict(n=a0), k=D.K, tip=tip, hit=3, drape=0.45, flash_r=4,
                stride=5.0, walk_lean=0.04, head_px=True, idle_wob=0.03, walk_wob=0.04,
                fall_set=let_go(dict(n=[((30, 44.0), 0.2), ((31, 48.4), 0.32)])),
                attack=[
                    dict(root=(-2, 1), lean=0.05, head=(-0.4, 0.1), hn=(7, 8), wa=-0.25),
                    dict(root=(-3, 1.5), lean=0.0, head=(-0.6, 0.3), hn=(5, 8.5), wa=-0.22),
                    dict(root=(3, 1.2), lean=0.3, head=(0.4, 0.2), hn=(14, 5.5), wa=-0.3, foot=(6, -2)),
                    dict(root=(6, 1.8), lean=0.36, head=(0.6, 0.4), hn=(16, 5), wa=-0.3, foot=(9, 0)),
                    dict(root=(6, 2), lean=0.36, head=(0.5, 0.5), hn=(15.5, 5.3), wa=-0.3, foot=(9, 0)),
                    dict(root=(4, 1.4), lean=0.28, head=(0.3, 0.3), hn=(14, 6), wa=-0.31, foot=(9, 0)),
                    dict(root=(1.5, 0.5), lean=0.18, hn=(12.5, 6.3), wa=-0.32, foot=(4, -1)),
                    dict(root=(0, 0), hn=(12, 6.5), wa=a0)])


def hunter_a():
    """Wendel: the far axe up as a guard, the near axe cocked back past his ear, then a long low chop down and across
    with the near axe, the far one held up; recovers into his crouch. Drops both axes and falls on his face"""
    an, af = 0.35, -1.1; ha = (29, 29); tip = add(ha, _dir(an, 7.5))
    return Unit('hunter_a', D.hunter_a, dict(n=an, f=af), k=D.K, tip=tip, hit=3, smear_w=6, drape=0.45, flash_r=3,
                stride=6.5, walk_lean=0.05, head_px=True, idle_wob=0.04, walk_wob=0.05,
                fall_set=let_go(dict(n=[((28, 42.0), 0.0), ((29, 44.6), -0.3)], f=[((16, 42.0), 1.0), ((14, 44.6), 1.5)])),
                attack=[
                    dict(root=(-1, 1), lean=0.2, head=(-0.3, 0.2), hn=(5, 5), wa=-1.2, hf=(5, 0), wa_f=-1.3),
                    dict(root=(-2, 1.5), lean=0.12, head=(-0.6, 0.3), hn=(1, -2), wa=-2.3, hf=(6, 1), wa_f=-1.1, foot=(1, -1)),
                    dict(root=(2, 1), lean=0.32, head=(0.2, 0.2), hn=(8, 1.5), wa=-1.0, hf=(6, 1), wa_f=-1.2, foot=(5, -2)),
                    dict(root=(6, 2.5), lean=0.46, head=(0.7, 0.6), hn=(13, 10), wa=0.7, hf=(5, 3), wa_f=-1.4, foot=(8, 0), smear='sweep'),
                    dict(root=(6.5, 3), lean=0.48, head=(0.8, 0.8), hn=(12, 12), wa=1.1, hf=(5, 3), wa_f=-1.4, foot=(8, 0), fade='sweep'),
                    dict(root=(5, 2.5), lean=0.42, head=(0.6, 0.6), hn=(11, 12.5), wa=0.8, hf=(6, 2), wa_f=-1.2, foot=(8, 0)),
                    dict(root=(2, 1), lean=0.32, head=(0.2, 0.3), hn=(10.5, 13), wa=0.45, hf=(6.8, 1.5), wa_f=-1.1, foot=(3, -1)),
                    dict(root=(0, 0), hn=(10.8, 13), wa=an, hf=(6.8, 1.5), wa_f=af)])


def fourth_a():
    """Lisandre: draws the rapier back en garde, then a full fencer's lunge, the blade level and dead straight, the
    dagger flung back for balance; holds the lunge a beat and recovers. Drops both blades and falls"""
    an, af = -0.05, -2.6; ha = (31, 24.5); tip = add(ha, _dir(an, 21.0))
    return Unit('fourth_a', D.fourth_a, dict(n=an, f=af), k=D.K, tip=tip, hit=3, drape=0.45, flash_r=3,
                stride=6.5, walk_lean=0.04, head_px=True, idle_wob=0.02, walk_wob=0.03,
                fall_set=let_go(dict(n=[((30, 44.0), 0.05), ((30, 46.4), 0.1)], f=[((12, 44.0), -0.3), ((12, 46.4), -0.54)])),
                attack=[
                    dict(root=(-2, 0.5), lean=0.12, head=(-0.4, 0), hn=(7, 7.5), wa=-0.1, hf=(-11, 6), wa_f=-2.7),
                    dict(root=(-3, 1), lean=0.06, head=(-0.6, 0.2), hn=(5, 8), wa=-0.12, hf=(-10, 5), wa_f=-2.8),
                    dict(root=(4, 1.5), lean=0.32, head=(0.4, 0.2), hn=(15, 6), wa=-0.06, hf=(-14, 7), wa_f=-2.5, foot=(8, -2)),
                    dict(root=(8, 2.5), lean=0.38, head=(0.7, 0.4), hn=(17, 6), wa=-0.04, hf=(-15, 8), wa_f=-2.45, foot=(12, 0)),
                    dict(root=(8, 2.6), lean=0.38, head=(0.7, 0.5), hn=(16.5, 6.3), wa=-0.04, hf=(-15, 8), wa_f=-2.45, foot=(12, 0)),
                    dict(root=(5, 1.8), lean=0.3, head=(0.4, 0.3), hn=(14, 6.5), wa=-0.05, hf=(-14, 7.5), wa_f=-2.5, foot=(12, 0)),
                    dict(root=(2, 0.6), lean=0.22, hn=(12.5, 6.5), wa=-0.05, hf=(-13.4, 7.5), wa_f=-2.6, foot=(4, -1)),
                    dict(root=(0, 0), hn=(12.1, 6.5), wa=an, hf=(-13.4, 7.5), wa_f=af)])


UNITS = dict(knight_a=knight_a, inquisitor_b=inquisitor_b, hunter_a=hunter_a, fourth_a=fourth_a)
SPRITE = dict(knight_a='hero_knight', inquisitor_b='hero_inquisitor', hunter_a='hero_hunter', fourth_a='hero_duellist')
NAME = dict(knight_a='Ser Corvin (knight A)', inquisitor_b='Inquisitor Maelis (B)', hunter_a='Wendel Ashgrave (hunter A)', fourth_a='Lisandre Vey (duellist A)')
NOTES = dict(
    knight_a=dict(idle='poleaxe held high across the body, plume stirring', attack='lifts the poleaxe over his head and chops down with a step in',
                  death='drops the poleaxe and falls forward'),
    inquisitor_b=dict(idle='the branding iron levelled, its sun glowing', attack='draws the iron back to the hip and drives it in with a long step',
                      death='drops the iron and falls'),
    hunter_a=dict(idle='low and ready, an axe in each fist, the lantern on his hip', attack='far axe up as a guard, chops down and across with the near axe',
                  death='drops both axes and falls on his face'),
    fourth_a=dict(idle='en garde, rapier levelled, dagger back', attack="a full fencer's lunge, the dagger flung back for balance",
                  death='drops both blades and falls'))
