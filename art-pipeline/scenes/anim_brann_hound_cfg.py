"""The Huntmaster's hound raised into the legion (scenes/living_designs_brann_hound.py, option B, raised form; approved
6 December): the boarhound on the four-legged rig of the undead (scenes/anim_quad.py) drawn 1.2x like its still,
facing right. It moves like the living hound (the beasts' bite and fall), with the legion's soul light on the bite and
in its eyes, and rises from a grave like the ghouls. Every frame has the hide's colour drained, as the still.
usage: tools/anim_units_out.py exports it (key brann_hound_raised_b)"""
from scenes import living_designs_brann_hound as BH
from scenes.anim_quad import QuadUnit
from scenes import anim_quad as AQ
from scenes.anim_quad_cfg import rise
from scenes.anim_living_cfg_beasts import bite, fall
from scenes.anim_skel import s


def raised_b():
    """the design run with RAISED set (soul eyes, the torn flank, the spine)"""
    old = BH.RAISED; BH.RAISED = True
    try: return BH.brann_hound_b()
    finally: BH.RAISED = old


class RaisedQuad(QuadUnit):
    def render(self):
        R = AQ.render(self)
        return {k: [BH.dead(img, em) for img, em in v] for k, v in R.items()}


def brann_hound_raised_b():
    J = lambda j: j - 0.3
    u = RaisedQuad('brann_hound_raised_b', raised_b, k=BH.K, stride=11.5, duty=0.4,
                   fps=dict(idle=8, walk=12, attack=12, death=10, spawn=10), hit=3, flash_r=4, eye_off=(1.1, -1.7),
                   idle_jaw=0.35, idle=lambda t: dict(tail=0.06 * s(t - 0.2), jaw=J(0.42 + 0.18 * s(2 * t))),
                   run=lambda t: dict(tail=0.28 + 0.08 * s(t - 0.5), jaw=J(0.3 + 0.12 * s(2 * t - 0.3))),
                   attack=bite(J), fall=fall(J), tip=('head', (48.0, 18.5)))
    u.cfg['rise'] = rise(u.mid, u.G); return u


UNITS = dict(brann_hound_raised_b=brann_hound_raised_b)
