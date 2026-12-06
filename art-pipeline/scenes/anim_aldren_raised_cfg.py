"""Sir Aldren raised into the legion (the champion capture of the Mausoleum, ART_INVENTORY section 6): his approved
design and animation (scenes/living_designs.py aldren_a, scenes/anim_living_cfg.py aldren_a) with RAISED set: soul
light burns in the helm's slit and down the greatsword's fuller instead of the Dawn's gold, and every frame has its
colour drained like the raised hound (scenes/living_designs_brann_hound.py dead()). He faces right like the legion: he
is drawn under the legion's light and not flipped. The swing's flash and sparks are soul light. He rises from a grave
like the legion, the greatsword breaking the ground first (anim_units.spawn), and settles into his guard, the sword
planted. Death: his own (he plants the sword and dies kneeling on it), the soul light going out of slit and blade.
usage: tools/anim_units_out.py exports it (key aldren_raised_a); still: python scenes/anim_aldren_raised_cfg.py <out.png>"""
import math
import scenes.anim_units as AU
import scenes.anim_living as AL
import scenes.living as LV
import scenes.living_designs as LD
from scenes.anim_living_cfg import aldren_a as _aldren
from scenes.anim_skel import stack
from scenes.living_designs_brann_hound import dead
from scenes.living_designs_grey import fill_notches

SPAWN = [  # anim_units.SPAWN for a tall knight with a greatsword: the blade comes up first, point to the sky
    dict(depth=None, h=2.5, open=0.0, noeye=True),
    dict(depth=46, h=3.5, open=0.4, hn=(1, -6), wk=0.0, burst=0, noeye=True),
    dict(depth=36, h=3.5, open=0.8, hn=(2, -11), wk=0.0, burst=1, lean=0.08, noeye=True),
    dict(depth=26, h=3.6, open=1.0, hn=(2, -13), wk=0.05, burst=2, lean=0.2, noeye=True),
    dict(depth=17, h=3.3, open=1.0, hn=(4, -11), wk=0.25, lean=0.24, noeye=True),
    dict(depth=10, h=3.0, open=1.0, hn=(7, -9), wk=0.55, lean=0.2, an_n=(-3, -2.5), an_f=(2, 0), noeye=True),
    dict(depth=4, h=2.4, open=1.0, wk=0.85, lean=0.12, head=(0.6, 0.5), dirt=1, noeye=True),
    dict(depth=1, h=1.6, open=1.0, wk=1.0, lean=0.05, head=(-0.6, 0), dirt=2, noeye=True),
    dict(depth=0, h=0.9, open=1.0, wk=1.0, lean=0.0, head=(0, -0.3), fade=0.5, noeye=True),
    dict(depth=0, h=0.0, open=1.0, wk=1.0, lean=0.0, noeye=True)]


def _unflipped(u, layers):
    return dead(*stack(*layers))


class raised:
    """the design raised, drawn under the legion's light, frames not flipped and drained of colour"""
    def __enter__(self):
        self.s = (LD.RAISED, AL.render, LV.LIGHT_L, AU.idle); LD.RAISED = True; AL.render = _unflipped
        LV.LIGHT_L = AU.LIGHT; AU.idle = AL.idle        # spawn's last frame is the knight's own idle
    def __exit__(self, *a): LD.RAISED, AL.render, LV.LIGHT_L, AU.idle = self.s


class RaisedAldren(AL.LUnit):
    def render(self):
        with raised():
            R = {st: getattr(AL, st)(self) for st in ('idle', 'walk', 'attack', 'death')}
            clip = AU.clip_below; k = self.k           # spawn clips the body at the ground in frame pixels: at k, and drained
            AU.clip_below = lambda layer, y: dead(*clip(layer, (y + 0.5) * k - 0.5))
            try: R['spawn'] = AU.spawn(self)
            finally: AU.clip_below = clip
        return R


def aldren_raised_a():
    with raised(): b = _aldren()
    c = dict(b.cfg); c.update(flash_ramp='glow_soul', spawn_table=SPAWN, grave_w=16, grave_dx=1,
                              fps=dict(idle=6, walk=8, attack=12, death=10, spawn=10))
    with raised(): u = RaisedAldren('aldren_raised_a', b.fn, dict(b.a0), b.follow, b.layer_carrier, **c)
    return u


def still():
    with raised():
        S = LD.aldren_a(); img, em = dead(*S.render(**LV.STYLE))
    fill_notches(img); return img, em


UNITS = dict(aldren_raised_a=aldren_raised_a)

if __name__ == '__main__':
    import sys
    img, em = still(); img.save(sys.argv[1]); em.save(sys.argv[1].replace('.png', '_e.png'))
