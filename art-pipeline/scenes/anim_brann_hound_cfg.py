"""The Huntmaster's hound raised into the legion (scenes/living_designs_brann_hound.py, option A, raised form; approved
6 December): the wolfhound on the four-legged rig of the undead (scenes/anim_quad.py) drawn 1.2x like its still,
facing right. It moves like the living hound (the beasts' bite and fall), with the legion's soul light; it collapses where it stands on the bite and
in its eyes, and rises from a grave like the ghouls. Every frame has the hide's colour drained, as the still.
usage: tools/anim_units_out.py exports it (key brann_hound_raised_a)"""
from scenes import living_designs_brann_hound as BH
from scenes.anim_quad import QuadUnit
from scenes import anim_quad as AQ
from scenes.anim_quad_cfg import rise
from scenes.anim_living_cfg_beasts import bite, fall_down
from scenes.anim_skel import s


def raised_a():
    """the design run with RAISED set (soul eyes, the torn flank, the spine)"""
    old = BH.RAISED; BH.RAISED = True
    try: return BH.brann_hound_a()
    finally: BH.RAISED = old


class RaisedQuad(QuadUnit):
    def render(self):
        R = AQ.render(self)
        return {k: [BH.dead(img, em) for img, em in v] for k, v in R.items()}


def brann_hound_raised_a():
    J = lambda j: j - 0.2
    u = RaisedQuad('brann_hound_raised_a', raised_a, k=BH.K, stride=11.5, duty=0.4,
                   fps=dict(idle=8, walk=12, attack=12, death=10, spawn=10), hit=3, flash_r=4, rig_eye=False, eye_off=(1.3, -1.5),   # one soul-cyan eye, the design's own, in every frame (owner, 1330: no white eye, no cross)
                   idle_jaw=0.35, idle=lambda t: dict(tail=0.06 * s(t - 0.2), jaw=J(0.32 + 0.18 * s(2 * t))),
                   run=lambda t: dict(tail=0.28 + 0.08 * s(t - 0.5), jaw=J(0.3 + 0.12 * s(2 * t - 0.3))),
                   attack=bite(J), fall=fall_down(J), tip=('head', (49.0, 17.0)))
    u.cfg['rise'] = rise(u.mid, u.G); return u


UNITS = dict(brann_hound_raised_a=brann_hound_raised_a)
