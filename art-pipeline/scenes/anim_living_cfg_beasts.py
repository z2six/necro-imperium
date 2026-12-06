"""The living's beasts on the four-legged rig (scenes/anim_quad.py): the tracker wolf (Frostgrave Pass, option A) and
the war hound (Ashen Hamlet, option B) of scenes/living_designs_beasts.py.

Drawn facing right under the living's mirrored light and flipped to face left, like the rest of the living
(tools/anim_living_out.py exports them with them). The ghouls' idle and gallop; the bite and the fall are the ghouls'
too, with what is undead taken out (no soul light, no grave): a white flash and a little blood on the bite, the eye
shutting as it dies, and the tail swinging from the hips (the pose's 'tail')."""
import math
import numpy as np
from scenes import anim_living as AL
from scenes import anim_quad as AQ
from scenes import living_designs_beasts as D
from scenes.anim_quad import QuadUnit, compose, eyes, motes
from scenes.anim_quad_cfg import feet
from scenes.anim_units import Ctx, frame, streaks, dust
from scenes.anim_skel import add, stack, clip_below, dither, s
from scenes.undead import STYLE, FL


def blood(F, p, t, seed, G, n=6):
    """a few drops thrown off the bite (t: frames since), falling; what reaches the ground lies there"""
    rng = np.random.default_rng(seed)
    for _ in range(n):
        a = rng.uniform(-2.0, -0.5); v = rng.uniform(0.8, 1.8); x = p[0] + math.cos(a) * v * t; y = p[1] + math.sin(a) * v * t + 0.9 * t * t
        if y > G - 0.5: F.pix([(x, G - 0.5)], 'blood', 1)
        else: F.pix([(x, y)], 'blood', 3 if t < 1.5 else 2)


class LQuad(QuadUnit):

    def attack_frames(self):
        c = self.cfg; poses = self.attack_poses(); out = []; HIT = c['hit']
        Ph, Ah = poses[HIT]; hp = self.tip(Ph, Ah)
        for i, ((P, A), f) in enumerate(zip(poses, c['attack'])):
            B, F, M = self.layer(), self.layer(), self.layer(); T_ = None; tip = self.tip(P, A)
            if f.get('smear'):
                Pp, Ap = poses[i - 1]; streaks(M, self.tip(Pp, Ap), tip, n=3, w=4, seed=i, ramp='white')
            if f.get('fade'):
                Pp, Ap = poses[i - 1]; T_ = self.layer(); streaks(T_, self.tip(Pp, Ap), tip, n=3, w=3, seed=i, ramp='white')
            if i == HIT and c.get('flash', True): AL.star(F, hp, r=c.get('flash_r', 4), ramp='white', core='white')
            if HIT < i <= HIT + 2: blood(F, hp, i - HIT, 40, self.G, n=4)
            S, ctx = self.draw(P, A, tick=i); motes(F, self, A, i / 8)
            layers = [B.render(**STYLE), M.render(**STYLE), S.render(**STYLE)]
            if T_ is not None: layers.append(dither(T_.render(**STYLE), 0.5))
            layers.append(F.render(**STYLE)); out.append(stack(*layers))
        return out

    def death_frames(self):
        c = self.cfg; out = []; G = self.G - 0.5
        for i, f in enumerate(c['fall']):
            P = {k: v for k, v in f.items() if k not in ('flare', 'impact', 'fx', 'opts')}
            P.setdefault('wave', 1.0); P.setdefault('leash', -0.4)
            P, A = self.solve(P); B = self.layer(); F = self.layer()
            o = dict(eye=None) if i >= c.get('eye_shut', 4) else {}
            if f.get('impact') and c.get('dust', True):
                for x in (A['_T']['rear'](self.H0)[0] - 2, (self.H0[0] + self.S0[0]) / 2 + P.get('root', (0, 0))[0], A['head'][0] + 2):
                    dust(F, x, G + 0.5, k=1.2, tone=2)
            S, ctx = self.draw(P, A, opts=o, tick=20 + i)
            out.append(stack(B.render(**STYLE), clip_below(S.render(**STYLE), self.gy()), F.render(**STYLE)))
        return out

    def run_living(self):
        with AL.living_light():
            R = dict(idle=AQ.idle(self), walk=AQ.walk(self), attack=self.attack_frames(), death=self.death_frames())
        return {k: [AL.flip(x) for x in v] for k, v in R.items()}


def beast(key, fn, jaw0, **cfg):
    """jaw0: how far the design's jaw hangs open as drawn; the tables below give the jaw as it should be (0 shut, 1
    wide), so they are made relative to it"""
    J = lambda j: j - jaw0
    run = cfg.pop('run_k', 1.0)
    base = dict(stride=14.7, duty=0.4, fps=dict(idle=8, walk=12, attack=12, death=10), hit=3, flash_r=3, eye=None, sniff=True,
                idle_jaw=0.35, idle_leash=-0.3,
                idle=lambda t: dict(tail=0.06 * s(t - 0.2), jaw=J(jaw0 + 0.12 + 0.18 * s(2 * t))),   # panting
                run=lambda t: dict(tail=0.35 * run + 0.08 * s(t - 0.5), jaw=J(0.3 + 0.12 * s(2 * t - 0.3))),
                attack=bite(J), fall=fall(J))
    base.update(cfg)
    return LQuad(key, fn, **base)


def bite(J):
    """gather and coil, spring with the jaws wide, they snap shut on the hit, it worries and shakes, tears free"""
    return [
        dict(root=(-1.5, 1), rear=(0, 1.5), front=(0, 2), arch=0.6, head=(-1, 0.5), hrot=-0.05, jaw=J(0.0), tail=0.1),
        dict(root=(-3, 2), rear=(0, 2.5), front=(-0.5, 3), arch=1.2, head=(-1.5, 0.5), hrot=-0.1, jaw=J(0.3), tail=0.15),
        dict(root=(4, -2.5), front=(2, -4), arch=-0.5, head=(2, -1.5), hrot=-0.35, jaw=J(1.0), tail=0.5,
             feet=feet(hn=(-1, 0), ff=(9, -8), fn=(8, -6))),
        dict(root=(8, -0.5), rear=(0, -0.5), front=(1, -1.5), head=(2.5, -2), hrot=-0.3, jaw=J(0.0), tail=0.45,
             feet=feet((5, -2), (4, -3), (12, -3), (11, 0))),
        dict(root=(8, 0.5), rear=(0, 0.5), front=(0, -0.5), head=(3, -0.5), hrot=0.0, jaw=J(0.0), tail=0.3,
             feet=feet((6, 0), (5, 0), (12, 0), (11, 0))),
        dict(root=(7, 0.5), front=(0, -0.5), head=(1, -2), hrot=-0.3, jaw=J(0.5), tail=0.25,
             feet=feet((6, 0), (5, 0), (11, 0), (10, 0))),
        dict(root=(3, 0.3), hrot=-0.05, jaw=J(0.2), tail=0.1, feet=feet((3, -2), (2, 0), (5, -2), (4, 0))),
        dict(root=(0, 0), jaw=J(0.1))]


def fall(J):
    """struck: the head snaps back with a yelp, the legs buckle, it tips over and falls on its side (the far side, the
    belly towards us): the legs swing out and up as it goes over, it hits the ground, a hind leg kicks once, and it lies
    stretched out, the legs stiff and pointing the same way, the head flat on its cheek, the tail limp, the mouth open
    (review 20261202-1310: not flat on the belly)"""
    from scenes.anim_quad_cfg import FALL
    LIE = dict(root=(0, 11), rear=(0, 0.5), front=(0, 0.5), arch=-0.3, head=(2.5, -3), hrot=-0.5)
    FA = lambda k: dict(hf=1.6 * k, hn=1.6 * k)                         # the hind feet turn back with the legs
    out = [dict(FALL[0], jaw=J(0.9), tail=0.3),
           dict(FALL[1], jaw=J(0.5), tail=0.1),
           dict(root=(-0.5, 4), rear=(0, 3), front=(0, 2), head=(0.5, 1), hrot=0.25, jaw=J(0.3), tail=-0.05, fa=FA(0.3),
                feet=feet((-3, 0), (-2, -2), (2, 0), (3, -2))),
           dict(root=(0, 8), rear=(0, 1.5), front=(0, 1), head=(1.5, -1), hrot=-0.1, jaw=J(0.3), tail=-0.15, fa=FA(0.7),
                feet=feet((-10, -3), (-9, -7), (9, -3), (10, -7))),
           dict(LIE, jaw=J(0.4), tail=-0.25, impact=True, fa=FA(1), feet=feet((-16, -0.5), (-14, -3.5), (14, -0.5), (10, -6))),
           dict(LIE, root=(0, 10.5), jaw=J(0.45), tail=-0.3, fa=FA(1.1), feet=feet((-16, -0.5), (-16, -6), (14, -0.5), (10.5, -6))),
           dict(LIE, jaw=J(0.45), tail=-0.3, fa=FA(1), feet=feet((-16, -0.5), (-14, -3), (14, -0.5), (10, -5.5))),
           dict(LIE, jaw=J(0.45), tail=-0.3, fa=FA(1), feet=feet((-16, -0.5), (-14, -3), (14, -0.5), (10, -5.5)))]
    return out


def wolf():
    return beast('wolf_a', D.wolf_a, 0.0, tip=('head', (48.0, 25.0)), stride=12.0)             # 36 px/s, the game's speed


def hound():
    return beast('hound_b', D.hound_b, 0.7, tip=('head', (49.0, 23.5)), stride=12.7, run_k=0.8)   # 38 px/s


def fall_down(J):
    """struck: the head snaps back, the legs fold under it and it drops where it stands, slumping onto its belly, the
    head sinking to the ground (owner, 6 December: no fall onto its side)"""
    from scenes.anim_quad_cfg import FALL
    jaw = (0.9, 0.6, 0.45, 0.4, 0.5, 0.5, 0.5, 0.5); tail = (0.3, 0.1, -0.05, -0.15, -0.25, -0.3, -0.3, -0.3)
    return [dict({k: v for k, v in f.items() if k != 'flare'}, jaw=J(j), tail=tl) for f, j, tl in zip(FALL, jaw, tail)]


def brann_hound():
    """Huntmaster Brann's own grey wolfhound (scenes/living_designs_brann_hound.py, option A, legs shortened; owner,
    6 December), drawn 1.2x like its still; it collapses where it stands"""
    from scenes import living_designs_brann_hound as BH
    J = lambda j: j - 0.2
    return beast('brann_hound_a', BH.brann_hound_a, 0.2, tip=('head', (49.0, 17.0)), stride=11.5, run_k=0.8, k=BH.K, fall=fall_down(J),
                 flash=False, dust=False)          # no white flash, no dust puffs on the living (MADD 6, mistake 7)


UNITS = dict(wolf_a=wolf, hound_b=hound, brann_hound_a=brann_hound)
SPRITE = dict(wolf_a='wolf', hound_b='hound', brann_hound_a='brann_hound')
NAME = dict(wolf_a='Tracker wolf', hound_b='War hound', brann_hound_a="The Huntmaster's hound")
NOTES = dict(
    brann_hound_a=dict(idle="at Brann's side, panting, the tail swaying", attack='gathers, springs with the jaws wide, bites, worries and tears free',
                       death='yelps, the legs fold under it and it drops where it stands; the eye shuts'),
    wolf_a=dict(idle='head low on the scent, breathing, panting, the tail swaying', attack='gathers, springs with the jaws wide, bites, worries and tears free',
                death='yelps, the legs fold, it drops and slumps over; the eye shuts'),
    hound_b=dict(idle='head low, panting, drool, the broken chain swinging', attack='gathers, springs with the jaws wide, bites, worries and tears free',
                 death='yelps, the legs fold, it drops and slumps over; the eye goes out'))
