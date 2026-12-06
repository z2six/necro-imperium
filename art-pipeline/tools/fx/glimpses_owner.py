"""The eight Glimpses the owner placed (Review Desk 20261206-0802-glimpse-spots; notes/glimpses/OWNER_SPOTS_2026-12-06.md).
usage: glimpses_owner.py <stages dir> <out dir> [preview dir] [only stem]
Each builder returns (stage, peek, clickable, startle, keepsake, hit, loop, note); see actors.py for the format."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import actors as A
from actors import mirror, lit

BANG = ["eee", "eEe", "eEe", "eEe", "eee", "eEe", "eee"]
BANG_PAL = {'e': '#3a1a10', 'E': '#fff4dc'}


# ============================================================ bg_ash: the bucket runner between the houses
def ash(src):
    st = A.Stage(f'{src}/ashen/bg_ash.png', f'{src}/ashen/bg_ash_e.png', (500, 286, 620, 330))
    st.FRONT[286:330, 500:523] = True                       # the left house's corner
    st.FRONT[286:330, 597:620] = True                       # the right house's lit gable wall
    pal = lit(dict(h='#3a2016', s='#e6a878', S='#a05e3a', t='#6c7690', T='#3a3e54', p='#5a463a', P='#2e2420',
                   b='#1e1410', r='#ffb070', e='#2a140c'), '#ff9a5a', 0.3, keep='r')
    UP = ["....hhh...", "...hhhhs..", "...hhsss..", "....sSs...", "...rttTt..", "...rtttTs.", "...rttT.s.", "....ttT..."]
    UPS = ["...h.h.h..", "...hhhhs..", "...hhsEs..", "....sSs...", "..s.ttT.s.", "..srttTts.", "...rttT...", "....ttT..."]
    UPN = ["....hhh...", "...hhhhs..", "...hhsss..", "....sSs...", "...rttTts.", "..srtttT..", "...rttT...", "....ttT..."]
    LEG = {'c1': ["....pPP...", "...rp.pP..", "..rp...pP.", "..p.....P.", ".bb.....bb"],
           'p1': ["....pPP...", "....ppP...", "....rpP...", "....pP....", "....bbb..."],
           'c2': ["....pPP...", "...rP.pp..", "..rP...pp.", "..P.....p.", ".bb.....bb"],
           'p2': ["....PPp...", "....PPp...", "....rPp...", "....Pp....", "....bbb..."]}
    pal['E'] = A.hx('#fff4dc')
    cyc = ['c1', 'p1', 'c2', 'p2']; bob = [0, -1, 0, -1]
    st.add('runner', [UP + LEG[c] for c in cyc] + [UPS + LEG['c1']] + [UPN + LEG[c] for c in cyc], pal)
    bpal = lit(dict(w='#a06c3a', W='#5e3c1c', i='#55545e', q='#a8d4ec', Q='#f4fbff', d='#1e1410', k='#120a08'), '#ff9a5a', 0.25,
               keep='qQ')
    st.add('bucket', [[".ii.", "wqQW", "wwwW", ".wW."],                        # carried
                      [".ii.", "wqqW", "wwwW", ".wW."],
                      ["..i.", ".wwW", "wqwW", "wwW."],                        # tipping
                      ["iwww.", "iwkWW", "iwwWW", ".WWW."],                     # on its side: the hole (k) shows
                      ], bpal)
    st.add('splash', [["q...", "...Q"], ["..q.", "Q..q"], [".Q..", "q..."], ["q..Q.", ".q..q"],
                      ["......", "qQq.q."], [".qqq..", "qqQqq."], ["..q...", ".qqq.."]], bpal)
    st.add('bang', [BANG], {k: A.hx(v) for k, v in BANG_PAL.items()})

    y0 = 306; peek, click = [], []
    xs = list(range(510, 606, 3))
    for i, x in enumerate(xs):
        c = i % 4; y = y0 + bob[c]
        d = [('runner', c, x, y), ('bucket', i % 2, x + 7, y + 7)]
        if c in (0, 2): d.append(('splash', (i // 2) % 3, x + 9, y + 4))
        peek.append(d); click.append(524 <= x <= 572)
    peek += [[], []]; click += [False, False]
    CL = [i for i, c in enumerate(click) if c]
    ci = CL[len(CL) // 2]; cx = xs[ci]; cy = y0 + bob[ci % 4]
    # startle: the "!", the bucket jerks up and flies, tips, spills; the runner, empty-handed, keeps running off
    stl = []
    arc = [(8, 3, 1), (11, 6, 2), (13, 10, 2), (14, 13, 3), (14, 13, 3)]
    for j in range(16):
        rx = cx + (1 if j == 0 else 2 + 4 * j); ry = cy + (-1 if j == 0 else [0, -1, 0, -1][j % 4])
        d = [('runner', 4 if j == 0 else 5 + j % 4, rx, ry)] if rx < 600 else [('runner', 5, 640, cy)]
        bx, by, bf = arc[min(j, len(arc) - 1)]
        d.append(('bucket', bf, cx + bx, cy + by))
        if j == 0: d.append(('bang', 0, rx + 4, ry - 8)); d.append(('splash', 3, cx + 8, cy + 2))
        if j in (1, 2): d.append(('bang', 0, rx + 4, ry - 8))
        if j >= 3: d.append(('splash', min(4 + (j - 3) // 2, 6), cx + 10, cy + 16))
        stl.append(d)
    # the off-screen runner draw must stay first (positions are relative to it): keep a hidden runner draw
    ks_img, _ = st.lib['bucket'][3]
    land = (cx + 14, cy + 13)
    for _ in range(4): stl.append([('runner', 5, 640, cy), ('bucket', 3, *land), ('splash', 6, cx + 10, cy + 16)])
    note = ('bg_ash, the gap between the two houses (owner mark at 522,301). A villager runs across from behind the left '
            'house to behind the right one, carrying a bucket that slops water. A tap while it is in the open: a "!", the '
            'bucket flies from its hand, tips and spills, and the villager runs on and is gone. The old bucket (with a hole) '
            'stays on the road until collected. To run the other way, mirror every draw around x 560 and flip the sprites.')
    return st, peek, click, stl, dict(id='old_bucket', img=ks_img, x=land[0], y=land[1], click=ci), [0, 0, 14, 14], None, note


# ============================================================ bg_ash_1: the glowing frog on the little shore
def frog(src):
    st = A.Stage(f'{src}/ashen/bg_ash_1.png', f'{src}/ashen/bg_ash_1_e.png', (330, 305, 395, 352))
    WL = 338                                                  # the water line: below it the frog is under water
    st.FRONT[WL:352, 330:395] = True
    pal = {'g': A.hx('#9ee07a'), 'G': A.hx('#4a9a48'), 'y': A.hx('#e4f6b0'), 'e': A.hx('#0c1a0e'), 'w': A.hx('#f4ffe4'),
           'h': A.hx('#b6f09040'), 'H': A.hx('#b6f09070')}      # h, H: the faint glow around it
    SIT = ["..h...h..", ".hgg.ggh.", "hgeg.geHh", "hgggggggh", "hgGyyyGgh", "hGG.g.GGh", ".hh...hh."]
    BLINK = ["..h...h..", ".hgg.ggh.", "hgggggggh", "hgggggggh", "hgGyyyGgh", "hGG.g.GGh", ".hh...hh."]
    CROAK = ["..h...h..", ".hgg.ggh.", "hgeg.geHh", "hgggggggh", "hgyyyyygh", "hGGyyyGGh", ".hh...hh."]
    HOP = ["..h...h..", ".hgg.ggh.", "hgeg.gegh", ".hgggggh.", ".hgyyygh.", "..hgGgh..", ".hG...Gh.", ".h.....h."]
    STARTLE = [".h.h.h.h.", "hgwghgwgh", "hgegHgegh", "hgggggggh", "hgGyyyGgh", "hGG.g.GGh", ".hh...hh."]
    st.add('frog', [SIT, BLINK, CROAK, HOP, STARTLE], pal, emit='gGyHh')
    rp = {'w': A.hx('#c8e8b080'), 'W': A.hx('#e8ffd0b0')}
    st.add('ripple', [["..W..", ".W.W."], ["..WWW..", ".W...W.", "..WWW.."], [".WW.WW.", "W.....W", ".WW.WW."],
                      ["W.......W", ".w.....w.", "..wwwww.."]], {**rp, 'w': A.hx('#c8e8b050')})
    st.add('bang', [BANG], {k: A.hx(v) for k, v in BANG_PAL.items()})
    sx, sy = 356, 321                                          # sitting: top-left of the frog (feet at y 327)
    ex, ey = 350, WL - 2                                       # where it comes out of the water
    peek, click = [], []
    def add(d, c=False): peek.append(d); click.append(c)
    for i, yy in enumerate((WL + 3, WL + 1, WL - 2, WL - 4)):             # rises out of the water
        add([('frog', 0, ex, yy), ('ripple', min(i, 3), ex + 2 - min(i, 3), WL - 1)])
    for i, (x, y) in enumerate(((351, 328), (353, 322), (355, 320))):  # hops up the shore
        add([('frog', 3, x, y)] + ([('ripple', 3, ex, WL - 1)] if i == 0 else []))
    seq = [0] * 6 + [1] + [0] * 5 + [2, 2, 0, 2, 2] + [0] * 6 + [1] + [0] * 6
    for f in seq: add([('frog', f, sx, sy)], True)
    for i, (x, y) in enumerate(((354, 322), (352, 330), (350, WL - 3), (349, WL + 1))):   # hops back in
        add([('frog', 3, x, y)] + ([('ripple', i - 2, ex - 1, WL - 1)] if i >= 2 else []))
    for r in (2, 3): add([('frog', 0, 349, WL + 9), ('ripple', r, ex - 1 - (r - 2), WL - 1)])
    add([]); add([])
    CL = [i for i, c in enumerate(click) if c]; ci = CL[3]
    stl = []
    for j, (dy, f) in enumerate(((-3, 4), (-5, 4), (-3, 4), (0, 4), (0, 0), (-1, 3), (0, 0), (0, 2), (0, 2), (0, 0))):
        d = [('frog', f, sx, sy + dy)]
        if j < 5: d.append(('bang', 0, sx + 3, sy + dy - 8))
        stl.append(d)
    for _ in range(4): stl.append([('frog', 0, sx, sy)])
    ks_img = A.grid([".gg.gg.", "ggeggeg", "ggggggg", "gGyyyGg", "GG.g.GG"], pal)[0]
    note = ('bg_ash_1, the little shore under the bent tree (owner mark at 342,317). Now and then a small glowing frog '
            'surfaces in a ring of ripples, hops up onto the shore, sits (blinks, puffs its throat) and hops back into the '
            'water. A tap while it sits: it jumps with a "!" and freezes, stunned and glowing, on the shore; the frog itself '
            'is the Keepsake and stays there until collected. front.png is the water, drawn over it as it surfaces.')
    return st, peek, click, stl, dict(id='glowing_frog', img=ks_img, x=sx, y=sy, click=ci), [-2, -2, 13, 11], None, note


# ============================================================ bg_ash_2: the noble's arm out of a grave
def arm(src):
    st = A.Stage(f'{src}/ashen/bg_ash_2.png', f'{src}/ashen/bg_ash_2_e.png', (860, 212, 900, 252))
    GL = 241                                                  # the ground line: the arm comes up through it
    st.FRONT[GL:252, 866:886] = True
    pal = lit(dict(s='#b4b49c', S='#6e6e5a', d='#3a3a30', v='#7a2442', V='#40142a', Y='#ffd24a', Z='#fffbd0'),
              '#c8d0e8', 0.25, keep='YZ')
    ARM = ["..ssS..", "..sSS..", ".vvVV..", ".vVVV.."]
    OPEN = ["..s....", "s.s.s..", "sSsss..", "sssss.s", ".sssSs.", ".sYsS.."] + ARM
    GLNT = ["..s....", "s.s.s..", "sSsss..", "sssss.s", ".sssSs.", ".sZsS.."] + ARM
    GRSP = [".......", ".......", ".s.s...", "sssss..", "sssSss.", ".sYsS.."] + ARM
    LEFT = [".s.....", "s.s.s..", "sssss..", "ssssS.s", ".sssSs.", ".sYsS.."] + ARM
    SPLY = ["s.s.s..", "s.s.s.s", "sSsss.s", "sssssS.", ".sssS..", ".sZsS.."] + ARM
    LIE = ["s.s.......", "sssssSsvvV", "ssYsSSsvVV", "..s.......", ]
    TUMB = [".vVV...", ".vvV...", "..sSS..", "..ssS..", ".sYsS..", "sssss.s", "s.s.s.."]
    st.add('arm', [OPEN, GLNT, GRSP, LEFT, SPLY, TUMB, LIE], pal, emit='YZ')
    dp = lit(dict(c='#5a4636', C='#2e241e'), '#c8d0e8', 0.2)
    st.add('dirt', [["c...c", ".C.c."], ["c.....c", "..c.C..", "......."], [".......", "c.....c", ".C...C."]], dp)
    st.add('bang', [BANG], {k: A.hx(v) for k, v in BANG_PAL.items()})
    ax = 874; peek, click = [], []
    def add(d, c=False): peek.append(d); click.append(c)
    for i, dy in enumerate((9, 6, 3, 1)):
        add([('arm', 2, ax, GL - 10 + dy)] + ([('dirt', min(i, 2), ax - 1 - min(i, 2), GL - 3 - i)] if i < 3 else []))
    for f in [0, 0, 2, 2, 0, 0, 1, 0, 3, 3, 0, 0, 2, 2, 0, 1, 0, 0, 3, 0, 0, 2, 2, 0]:
        add([('arm', f, ax, GL - 10)], True)
    for dy in (1, 3, 6, 9, 11): add([('arm', 2, ax, GL - 10 + dy)])
    add([]); add([])
    ci = 4 + 6
    stl = [[('arm', 4, ax, GL - 11), ('bang', 0, ax + 1, GL - 20)], [('arm', 4, ax, GL - 10), ('bang', 0, ax + 1, GL - 19)],
           [('arm', 4, ax, GL - 13), ('dirt', 1, ax - 2, GL - 4), ('bang', 0, ax + 1, GL - 21)],
           [('arm', 5, ax + 1, GL - 18), ('dirt', 2, ax - 2, GL - 3)],
           [('arm', 5, ax + 3, GL - 14)],
           [('arm', 6, ax + 2, GL - 5)], [('arm', 6, ax + 2, GL - 4)], [('arm', 6, ax + 2, GL - 4)]]
    for _ in range(4): stl.append([('arm', 6, ax + 2, GL - 4)])
    ks_img = st.lib['arm'][6][0]
    note = ('bg_ash_2, in front of the small gravestone beside the mausoleum (owner mark at 871,226). Now and then a '
            'hand pushes up out of the grave in a spray of earth, grasps at the air and turns, a gold ring glinting on it, '
            'and sinks back. A tap while it is up: a "!", the arm wrenches loose and flops onto the grass, velvet sleeve '
            'and all. The Noble\'s Arm lies there until collected. front.png is the ground the arm rises through.')
    return st, peek, click, stl, dict(id='nobles_arm', img=ks_img, x=ax + 2, y=GL - 4, click=ci), [-2, -2, 9, 13], None, note


# ============================================================ bg_eclipse: the gnome behind the broken wall
def gnome(src):
    st = A.Stage(f'{src}/greywall/bg_eclipse.png', f'{src}/greywall/bg_eclipse_e.png', (378, 178, 430, 226))
    far = np.array([113, 43, 23])
    reg = st.BG[178:226, 378:430].astype(int)
    farish = np.abs(reg - far).sum(-1) < 40
    for r in range(reg.shape[0]):                              # the broken wall: each row, from the left to the far field
        xs = np.nonzero(farish[r])[0]
        st.FRONT[178 + r, 378:378 + (xs[0] if len(xs) else reg.shape[1])] = True
    pal = lit(dict(r='#d8402c', R='#8a2018', s='#f2b48c', S='#c07a5a', n='#ff8a6a', w='#f6eee2', W='#b8aca0',
                   e='#1a0c08', b='#3a6ab0', B='#22407a', k='#2a1a10', c='#4ec060', E='#fff4dc'), '#ff9a5a', 0.3, keep='c')
    HAT = ["...r....", "...rr...", "..rrrR..", ".rrrcRR.", "rrrrrrRR"]
    FACE = {'look': [".wsses..", ".wssssn.", ".wwwwws.", ".wwwwW..", "..wwW..."],
            'blink': [".wssss..", ".wssssn.", ".wwwwws.", ".wwwwW..", "..wwW..."],
            'back': [".wseS...", ".wsssn..", ".wwwww..", ".wwwwW..", "..wwW..."],
            'wide': [".wsEsE..", ".wssssn.", ".wwkkws.", ".wwwwW..", "..wwW..."]}
    BODY = [".bbbbB..", "bbkkkBB.", ".bbbBB..", ".k..k..."]
    BALD = ["........", "........", "..sssS..", ".ssssSS.", "sssssssS"]       # the hat gone: a bald pink pate
    st.add('gnome', [HAT + FACE['look'] + BODY, HAT + FACE['blink'] + BODY, HAT + FACE['back'] + BODY,
                     HAT + FACE['wide'] + BODY, BALD + FACE['wide'] + BODY], pal)
    st.add('hat', [HAT, ["..rr....", ".rRrr...", "rrcrrr..", ".RrrrrR.", "...RrR.."],
                   ["rrrrr...", ".RcrrR..", "...rrRr.", ".....rR."], ["rRrrrcrr.", ".RRrrrRrr", "......rR."]], pal)
    st.over.add('hat')
    st.add('bang', [BANG], {k: A.hx(v) for k, v in BANG_PAL.items()})
    gy = 189                                                   # the gnome's top (hat tip); face at y 194-198
    peek, click = [], []
    def add(d, c=False): peek.append(d); click.append(c)
    for x in (388, 390, 392): add([('gnome', 0, x, gy)])               # the hat tip edges out
    for x in (393, 394): add([('gnome', 0, x, gy)], True)               # the face peeks round the stone
    for f in [0] * 6 + [1] + [0] * 3 + [2] * 5 + [0] * 5 + [1] + [0] * 4:
        add([('gnome', f, 394, gy)], True)
    for x in (393, 391, 389, 387): add([('gnome', 0, x, gy)])
    add([]); add([])
    ci = 8
    stl = [[('gnome', 3, 394, gy - 2), ('bang', 0, 399, gy - 10)],
           [('gnome', 4, 394, gy - 1), ('hat', 1, 394, gy - 7), ('bang', 0, 399, gy - 9)],
           [('gnome', 4, 394, gy), ('hat', 2, 398, gy - 8), ('bang', 0, 399, gy - 8)],
           [('gnome', 4, 392, gy), ('hat', 1, 400, gy - 5)],
           [('gnome', 4, 390, gy), ('hat', 2, 400, gy + 3)],
           [('gnome', 4, 388, gy), ('hat', 3, 397, gy + 13)],
           [('gnome', 4, 385, gy), ('hat', 3, 396, gy + 14)],
           [('gnome', 4, 382, gy), ('hat', 3, 396, gy + 14)]]
    for _ in range(4): stl.append([('gnome', 4, 370, gy), ('hat', 3, 396, gy + 14)])
    ks_img = st.lib['hat'][3][0]
    note = ('bg_eclipse, the broken stair of the wall on the left (owner mark at 395,194). Now and then a garden gnome '
            'edges round the broken stones, first the tip of his red hat, then his face; he looks about, blinks, glances '
            'back and slips away. A tap while he peeks: a "!", his hat (with a four-leaf clover on it) pops off his bald '
            'head, tumbles out and lands on a step of the wall, and he scurries back. The Gnome\'s Lucky Hat stays on the '
            'step until collected. front.png is the broken wall he hides behind; the hat is drawn over it (over: true).')
    return st, peek, click, stl, dict(id='gnomes_lucky_hat', img=ks_img, x=396, y=gy + 14, click=ci), [2, 0, 8, 14], None, note


# ============================================================ bg_eclipse_1: the lazy militiaman at the tent
def militia(src):
    st = A.Stage(f'{src}/greywall/bg_eclipse_1.png', f'{src}/greywall/bg_eclipse_1_e.png', (788, 246, 836, 290))
    st.FRONT[254:282, 814:836] = True                       # the right flap and the tent: he leans out from behind them
    pal = lit(dict(i='#a4a6b0', I='#5c5e68', s='#e4a47a', S='#a4643e', l='#5a2a18', u='#7a4e38', e='#1e0e08',
                   E='#fff4dc', o='#3a1008', g='#b8945c', G='#6c5232', m='#9a9ca6', M='#50525c', c='#3a2010',
                   C='#7a4a20'), '#ff9a5a', 0.3)
    TOP = ["...iiiI....", "..iiiiiII..", "..ssssSI..."]
    BOT = ["...uSggggG.", "....gggggGG", ".....ggggGG", "......gggGG", ".......ggGG"]
    FACE = {'doze': [".llssSS....", "sssssS.....", ".uussSgg..."],
            'yawn': [".llssSS....", "sssssS.....", ".oosSSgg..."],
            'shut': [".SSssSS....", "sssssS.....", ".uussSgg..."],
            'wide': [".EeEsSS....", "sssssS.....", ".uosSSgg..."]}
    st.add('man', [TOP + FACE[k] + BOT for k in ('doze', 'yawn', 'shut', 'wide')], pal)
    st.add('mug', [["mcm.", "mmMs", "MMM."],                    # held at the chest
                   [".mcm", "smmM", ".MMM"],                    # raised to the lips
                   ["m...", "mmc.", ".Mc."],                    # flung, tipping
                   ["MmM.", "mmmc", ".cC."],
                   ["c.mmM", "CcmMM"]], pal)                    # on its side in a puddle of coffee
    st.over.add('mug')
    st.add('steam', [[".v.", "v..", ".v."], ["v..", ".v.", "..v"], ["..v", ".v.", "v.."]],
           {'v': A.hx('#f0e8e078')})
    st.over.add('steam')
    st.add('splash', [["c.C.c", ".C.c."], ["c...C..", "..C...c"]], pal); st.over.add('splash')
    st.add('bang', [BANG], {k: A.hx(v) for k, v in BANG_PAL.items()}); st.over.add('bang')
    my = 263; peek, click = [], []
    def add(d, c=False): peek.append(d); click.append(c)
    def man(f, x, mf=0, steam=None):
        d = [('man', f, x, my)]
        d.append(('mug', mf, x + 1, my + 7 if mf == 0 else my + 4))
        if steam is not None: d.append(('steam', steam % 3, x + 1, my + (4 if mf == 0 else 1)))
        return d
    for x in (807, 804, 802): add(man(0, x))
    seq = ([(0, 0)] * 4 + [(2, 0)] * 3 + [(0, 0)] * 2 + [(1, 0)] * 5 + [(0, 0)] * 2 + [(0, 1)] * 5 + [(0, 0)] * 3 +
           [(2, 0)] * 4 + [(0, 0)] * 3)
    for k, (f, mf) in enumerate(seq): add(man(f, 800, mf, k), True)
    for x in (802, 805, 809): add(man(2, x))
    add([]); add([])
    ci = 3 + 8
    stl = [man(3, 800, 0) + [('bang', 0, 803, my - 8)],
           [('man', 3, 801, my - 1), ('mug', 2, 797, my + 3), ('splash', 0, 795, my + 1), ('bang', 0, 804, my - 9)],
           [('man', 3, 802, my), ('mug', 3, 794, my + 9), ('splash', 1, 792, my + 7), ('bang', 0, 805, my - 8)],
           [('man', 2, 805, my), ('mug', 4, 792, my + 15)],
           [('man', 2, 809, my), ('mug', 4, 792, my + 15)],
           [('man', 2, 813, my), ('mug', 4, 792, my + 15)]]
    for _ in range(4): stl.append([('man', 2, 840, my), ('mug', 4, 792, my + 15)])
    ks_img = st.lib['mug'][4][0]
    note = ('bg_eclipse_1, the tent in the trench (owner mark at 784,255). Now and then a sleepy militiaman leans out of '
            'the tent flap, helmet askew, a steaming tin mug of coffee in hand; he dozes, yawns, sips, nods off and leans '
            'back in. A tap while he is out: his eyes snap open with a "!", the mug flies out of his hand and splashes '
            'down by the tent, and he ducks back inside. The Lazy Coffee lies there in its puddle until collected. '
            'front.png is the tent and its right flap he leans out from behind.')
    return st, peek, click, stl, dict(id='lazy_coffee', img=ks_img, x=792, y=my + 15, click=ci), [0, 0, 11, 13], None, note


# ============================================================ bg_eclipse_2: the princess lets down her hair
def princess(src):
    st = A.Stage(f'{src}/greywall/bg_eclipse_2.png', f'{src}/greywall/bg_eclipse_2_e.png', (556, 50, 600, 262))
    pal = dict(o='#3a1a10', Y='#ffd860', z='#ff4a8a', h='#f0b838', H='#b07818', l='#fff0a0', s='#f8c8a4', S='#d08a68',
               e='#2a1410', m='#c8485a', p='#c84a7a', P='#7e2650', E='#fff8f0',
               w='#6a3c22', W='#3a2012', k='#20100a', g='#ffe7a0')
    pal = {k: A.hx(v) for k, v in pal.items()}
    HEAD = {'calm': ["....oYo....", "...oYzYo...", "..ohhhhho..", ".ohhssshho.", ".ohsesesho.", ".ohssssshho"[:11],
                     ".ohhsmshho.", ".ohhosshho."],
            'blink': ["....oYo....", "...oYzYo...", "..ohhhhho..", ".ohhssshho.", ".ohsSsSsho.", ".ohsssssho.",
                      ".ohhsmshho.", ".ohhosshho."],
            'gasp': ["....oYo....", "...oYzYo...", "..ohhhhho..", ".ohhssshho.", ".ohsEsEsho.", ".ohsssssho.",
                     ".ohhsoshho.", ".ohhosshho."]}
    HEAD['calm'][5] = ".ohsssssho."
    BODY = ["ohhppppphho", "ohpppppppho", "hhpPpppPphh", "hhppppppphh"]
    st.add('princess', [HEAD[k] + BODY for k in ('calm', 'blink', 'gasp')], pal)
    BRAID = ["lhhH", "hhHH", ".hhH", "hlhH", "hhHH", "hhH.", ".lhH", "hhHH"]          # one 8-row twist of the braid
    def braid(n):                                                                  # n px long, with a tasselled end
        rows = [BRAID[i % 8] for i in range(max(n - 3, 0))] + [".gg.", ".hH.", "hhHH"][:min(n, 3)]
        return rows
    st.add('hair', [braid(n) for n in (4, 10, 17, 24, 30, 30)], pal); st.over.add('hair')
    st.add('lock', [["hl", "hH", ".h"], [".h", "lh", "Hh"], ["hh.", ".lH", "..h"], ["lhhH."]], pal); st.over.add('lock')
    # the shutters: two leaves swinging shut over the lit opening (x 570-581, y 60-87)
    def shut(n):                                                                    # n = leaf width (0..6)
        rows = []
        for y in range(28):
            r = ['.'] * 12
            for i in range(n): r[i] = 'w' if i % 3 else 'W'; r[11 - i] = 'w' if i % 3 else 'W'
            if n == 6: r[5] = 'k'; r[6] = 'g' if 4 < y < 24 else 'k'
            if y in (6, 20) and n: r[:n] = ['k'] * n; r[12 - n:] = ['k'] * n
            rows.append(''.join(r))
        return rows
    st.add('shutters', [shut(n) for n in (2, 4, 6)], pal)
    st.add('bang', [BANG], {k: A.hx(v) for k, v in BANG_PAL.items()}); st.over.add('bang')
    st.clip['princess'] = (570, 58, 12, 30)                  # she is inside the window
    px, py = 570, 67; HX, HY = 574, 88
    peek, click = [], []
    def add(d, c=False): peek.append(d); click.append(c)
    for dy in (10, 6, 3, 1): add([('princess', 0, px, py + dy)])
    for i in range(5): add([('princess', 0, px, py), ('hair', i, HX, HY)], i >= 2)
    seq = [0] * 8 + [1] + [0] * 8 + [1] + [0] * 6
    for f in seq: add([('princess', f, px, py), ('hair', 5, HX, HY)], True)
    for i in (4, 3, 2, 1, 0): add([('princess', 0, px, py), ('hair', i, HX, HY)])
    for dy in (1, 3, 6, 10): add([('princess', 0, px, py + dy)])
    add([]); add([])
    ci = 4 + 5 + 4
    stl = [[('princess', 2, px, py - 1), ('hair', 5, HX, HY), ('bang', 0, px + 4, py - 9)],
           [('princess', 2, px, py + 2), ('hair', 5, HX, HY), ('shutters', 0, 570, 60), ('bang', 0, px + 4, py - 8)],
           [('princess', 2, px, py + 5), ('hair', 5, HX, HY), ('shutters', 1, 570, 60), ('bang', 0, px + 4, py - 8)],
           [('shutters', 2, 570, 60), ('hair', 0, HX, HY), ('lock', 0, HX + 1, HY + 4)]]
    fall = [(HX + 2, HY + 14, 1), (HX + 4, HY + 30, 2), (HX + 3, HY + 50, 0), (HX + 6, HY + 72, 1), (HX + 5, HY + 94, 2),
            (HX + 8, HY + 116, 0), (HX + 9, HY + 138, 1), (HX + 10, HY + 156, 2), (HX + 11, HY + 163, 3)]
    for (x, y, f) in fall: stl.append([('shutters', 2, 570, 60), ('lock', f, x, y)])
    land = fall[-1]
    for _ in range(14): stl.append([('shutters', 2, 570, 60), ('lock', 3, land[0], land[1])])
    for n in (1, 0): stl.append([('shutters', n, 570, 60), ('lock', 3, land[0], land[1])])
    for _ in range(4): stl.append([('lock', 3, land[0], land[1])])
    # the first draw of every startle frame must be the same actor for relative positions: start each with a still
    # anchor (the princess's frame 0 is drawn off-canvas once she has gone)
    for d in stl:
        if d[0][0] != 'princess': d.insert(0, ('princess', 0, px, 300))
    ks_img = st.lib['lock'][3][0]
    note = ('bg_eclipse_2, the upper right window of the keep (owner mark at 569,59). Now and then a princess with a '
            'tiara leans into the lit window and lets down her long golden braid over the sill, so that it hangs down the '
            'wall; she waits, blinks, then draws it up again and withdraws. A tap while her hair is down: a "!", she '
            'gasps and pulls back, and two shutters slam shut on the window, snipping off a lock of hair. The lock flutters '
            'all the way down the keep and lands on the parapet by the door torch; the shutters stay shut a while, then '
            'creak open on the empty window. The Lock of Hair lies there until collected. The princess frames with y 300 '
            'are off-canvas anchors (drawn nowhere): they keep the startle\'s relative positions steady.')
    return st, peek, click, stl, dict(id='lock_of_hair', img=ks_img, x=land[0], y=land[1], click=ci), [0, 0, 12, 22], None, note


# ============================================================ bg_frost_1: the white wolf howling at the moon
def wolf(src):
    st = A.Stage(f'{src}/bg_frost_1/bg_frost_1.png', f'{src}/bg_frost_1/bg_frost_1_e.png', (420, 80, 490, 124))
    L = st.BG.astype(np.float32).mean(-1)
    st.FRONT[94:114, 420:449] = L[94:114, 420:449] < 0x30        # the dark pines it steps out from among
    pal = {k: A.hx(v) for k, v in dict(w='#eef2ff', W='#a8b6dc', d='#5c6890', e='#141828', n='#141828',
                                       o='#2a2038', m='#ffffff').items()}
    TOP2 = [".............", "............."]
    HEADF = ["........w.w..", "........wwww.", "W......wwewwn"]
    BODY = [".WwwwwwwwwW..", "..wwwwwwwWW.."]
    LEGS = {'a': ["..wd....wd...", "..wd....wd...", "..d.....d...."],
            'b': ["..wd....wd...", ".wd......wd..", ".d........d.."],
            'c': ["...wd..wd....", "...wd..wd....", "...d...d....."]}
    HOWL = ["..........n..", ".........wwo.", "........wwe..", ".......wwwW..", "W.....wwwwW..",
            ".Wwwwwwwwww..", "..wwwwwwwW...", "..wd....wd...", "..wd....wd...", "..d.....d...."]
    RUN = [".............", ".............", "........w.w..", "W.......wwww.", ".Www...wwewwn", "..WwwwwwwwW..",
           "...wwwwwwW...", ".wd.....wd...", "wd.......wd..", "d.........d.."]
    LEAP = [".............", "........w.w..", "........wwww.", "W......wweEwn", ".WwwwwwwwwW..", "..wwwwwwwWW..",
            "..wd....wd...", ".wd......wd..", "wd........d..", "............."]
    pal['E'] = A.hx('#ffffff')
    walk = [TOP2 + HEADF + BODY + LEGS[k] for k in ('a', 'b', 'a', 'c')]
    stand = TOP2 + HEADF + BODY + LEGS['a']
    frames = walk + [stand, HOWL, LEAP, RUN]
    st.add('wolf', frames + [mirror(f) for f in frames], pal)          # 0-3 walk, 4 stand, 5 howl, 6 leap, 7 run; +8 left
    st.add('echo', [["..v..", ".v.v."], [".vvv.", "v...v"], ["..vvv..", ".v...v.", "v.....v"]],
           {'v': A.hx('#d8e4ffa0')}); st.over.add('echo')
    jar = {k: A.hx(v) for k, v in dict(c='#8a5a3a', C='#5a3a22', g='#c8dcff', G='#7a8cc0', b='#e8f4ff', B='#9ab8ff',
                                       h='#b8ccff60').items()}
    st.add('jar', [[".h.h.", "h...h", ".h.h."], ["h.h.h", ".hhh.", "h.h.h"],
                   [".cc..", ".CC..", "gbBg.", "gBbG.", "gbBG.", ".GG.."]], jar, emit='bBh'); st.over.add('jar')
    st.add('bang', [BANG], {k: A.hx(v) for k, v in BANG_PAL.items()}); st.over.add('bang')
    fy = 103                                                   # top of the wolf's frame; its feet on the ledge at y 112
    peek, click = [], []
    def add(d, c=False): peek.append(d); click.append(c)
    for i, x in enumerate(range(434, 452, 2)): add([('wolf', i % 4, x, fy)], x >= 446)
    for _ in range(4): add([('wolf', 4, 452, fy)], True)
    for k in range(18):
        d = [('wolf', 5, 452, fy)]
        if k % 6 < 5: d.append(('echo', (k % 6) // 2, 462 + (k % 6), fy - 4 - (k % 6) * 2))
        add(d, True)
    for _ in range(4): add([('wolf', 4, 452, fy)], True)
    for i, x in enumerate(range(450, 432, -2)): add([('wolf', 8 + i % 4, x, fy)], x >= 446)
    add([]); add([])
    ci = 9 + 4 + 8
    stl = [[('wolf', 6, 452, fy - 2), ('echo', 2, 461, fy - 10), ('bang', 0, 461, fy - 9)],
           [('wolf', 14, 451, fy - 3), ('echo', 2, 461, fy - 11), ('bang', 0, 457, fy - 10)],
           [('wolf', 15, 447, fy - 1), ('echo', 1, 462, fy - 9), ('bang', 0, 453, fy - 8)],
           [('wolf', 15, 443, fy), ('echo', 1, 462, fy - 7)],
           [('wolf', 14, 439, fy - 1), ('echo', 0, 462, fy - 5)],
           [('wolf', 15, 435, fy), ('jar', 0, 462, fy + 1)],
           [('wolf', 15, 431, fy), ('jar', 1, 462, fy + 2)],
           [('wolf', 15, 427, fy), ('jar', 2, 462, fy + 3)]]
    for _ in range(4): stl.append([('wolf', 15, 380, fy), ('jar', 2, 462, fy + 3)])
    ks_img = st.lib['jar'][2][0]
    note = ('bg_frost_1, the lit rock ledge right of the pines (owner mark at 452,106). Now and then a white wolf pads out '
            'of the dark pines onto the ledge, stops, raises its head and howls at the moon, the echoes rising towards '
            'it, then turns and pads back into the forest. A tap while it is out: a "!", it leaps round and bolts into '
            'the trees; its last echo curls together on the ledge into a small corked jar of glowing blue. The Echoed '
            'Howling In A Jar stays there until collected. front.png is the dark pines it steps out from among. Wolf '
            'frames 8-15 are 0-7 mirrored (facing left).')
    return st, peek, click, stl, dict(id='echoed_howling_jar', img=ks_img, x=462, y=fy + 3, click=ci), [0, 0, 13, 10], None, note


# ============================================================ bg_frost_2: the ice fisher on the lake
def fisher(src):
    st = A.Stage(f'{src}/bg_frost_2/bg_frost_2.png', f'{src}/bg_frost_2/bg_frost_2_e.png', (936, 150, 1040, 194))
    pal = lit(dict(f='#d8c8a8', F='#8a7a62', s='#f0b490', S='#b07458', e='#1a1420', c='#a84a3a', C='#5e2a26',
                   b='#3a2a1e', p='#3c3a52', P='#24243a', k='#1a1622', w='#8a6a48', W='#4a3826', r='#6a4a2a',
                   E='#ffffff'), '#b8ccff', 0.3)
    HEAD = ["...fFf...", "..fffFF..", "..sesFF..", ".sssSf..."]
    HEADW = ["...fFf...", "..fffFF..", "..sEsFF..", ".sssSf..."]
    TORSO = ["..ccccC..", ".cccccCC.", ".ccbccCC.", "..ccccC.."]
    LEGS = {'a': ["..pp.pP..", "..p...P..", ".kk..kk.."], 'b': ["...ppP...", "...pP....", "...kkk..."],
            'c': ["..pP.pp..", "..P...p..", ".kk..kk.."]}
    SIT = ["....fFf...", "...fffFF..", "...sesFF..", "..sssSf...", "..sccccC..", "...cccccC.", "...ccccCC.",
           "..pppppC..", "..p...ww..", ".kk...w.w."]
    SITW = ["....fFf...", "...fffFF..", "...sEsFF..", "..sssSf...", ".s.ccccC.s", "...cccccC.", "...ccccCC.",
            "..pppppC..", "..p...ww..", ".kk...w.w."]
    walk = [HEAD + TORSO + LEGS[k] for k in ('a', 'b', 'c', 'b')]
    run = [HEADW + TORSO + LEGS[k] for k in ('a', 'b', 'c', 'b')]
    st.add('fisher', walk + [SIT, SITW] + [mirror(f) for f in run], pal)   # 0-3 walk left, 4 sit, 5 startled, 6-9 run right
    rp = {k: A.hx(v) for k, v in dict(r='#7a5a3a', l='#e0e8ff90', h='#141a2c', H='#3a4a6a').items()}
    st.add('rod', [["...r", "..r.", ".r..", "l...", "l...", "l..."],                  # jigging: tip down
                   ["...r", "..r.", "rr..", "l...", "l...", "l..."[:4]],              # tip up
                   ["r...", ".r..", "..r.", "...r"]], rp)                            # carried over the shoulder
    st.add('hole', [["HhhhH", ".HHH."]], rp)
    fp = {k: A.hx(v) for k, v in dict(b='#c8e0f0', B='#6a8cb0', t='#9ab8d8', e='#101828', w='#ffffff').items()}
    st.add('fish', [[".bbb.t", "ebBbtt", ".BBB.t"], ["t.bbb.", "ttbBbe", "t.BBB."], ["..t..", ".tt..", ".bB..", ".bb..",
                                                                                        ".eB.."],
                    ["t.wbb.", "ttbBBe", "...BB."]], fp)
    st.over.add('fish')
    st.add('bang', [BANG], {k: A.hx(v) for k, v in BANG_PAL.items()}); st.over.add('bang')
    sy = 169                                                    # walking: top of the fisher (feet at y 179)
    SX, SY = 964, 170                                           # sitting
    HX, HY = 957, 179                                           # the hole
    peek, click = [], []
    def add(d, c=False): peek.append(d); click.append(c)
    for i, x in enumerate(range(1042, SX - 1, -2)):
        add([('fisher', i % 4, x, sy), ('rod', 2, x + 4, sy + 1)], x < 1030)
    add([('fisher', 4, SX, SY + 1), ('rod', 2, SX + 4, SY + 2), ('hole', 0, HX, HY)], True)
    a = len(peek)
    for k in range(16):                                         # fishing: jig the rod, now and then a long wait
        add([('fisher', 4, SX, SY), ('rod', 1 if k % 8 in (2, 3, 6) else 0, SX - 2, SY + 4), ('hole', 0, HX, HY)], True)
    b = len(peek) - 1
    ci = a + 4
    stl = [[('fisher', 5, SX, SY - 2), ('rod', 1, SX - 2, SY + 1), ('hole', 0, HX, HY), ('fish', 2, HX, HY - 4),
            ('bang', 0, SX + 3, SY - 10)],
           [('fisher', 6, SX + 1, sy - 1), ('hole', 0, HX, HY), ('fish', 2, HX - 1, HY - 8), ('bang', 0, SX + 4, sy - 10)],
           [('fisher', 7, SX + 4, sy), ('hole', 0, HX, HY), ('fish', 0, HX - 4, HY - 6), ('bang', 0, SX + 6, sy - 9)],
           [('fisher', 8, SX + 8, sy), ('hole', 0, HX, HY), ('fish', 1, HX - 6, HY - 1)],
           [('fisher', 9, SX + 12, sy), ('hole', 0, HX, HY), ('fish', 0, HX - 7, HY - 1)],
           [('fisher', 6, SX + 16, sy), ('hole', 0, HX, HY), ('fish', 1, HX - 7, HY - 2)],
           [('fisher', 7, SX + 21, sy), ('hole', 0, HX, HY), ('fish', 0, HX - 7, HY - 1)]]
    x = SX + 21
    for j in range(16):
        x += 5
        stl.append([('fisher', 6 + j % 4, x, sy), ('hole', 0, HX, HY), ('fish', 3 if j > 4 else j % 2, HX - 7, HY - 1)])
    for _ in range(4): stl.append([('fisher', 6, 1100, sy), ('hole', 0, HX, HY), ('fish', 3, HX - 7, HY - 1)])
    ks_img = st.lib['fish'][3][0]
    note = ('bg_frost_2, the frozen lake on the right (owner mark at 945,162). Now and then an ice fisher in a fur hat '
            'walks in from the right edge with his rod on his shoulder, sits on a little stool by a hole in the ice and '
            'fishes, jigging his rod. He stays: peek frames `loop` [a, b] repeat until the tap. A tap while he is out: a '
            '"!", he jerks the rod and a fish flips out of the hole onto the ice, and he bolts off to the right and out of '
            'the scene. The Frosty Fish flops twice and lies by the hole until collected. Fisher frames 6-9 are his run, '
            'facing right.')
    return st, peek, click, stl, dict(id='frosty_fish', img=ks_img, x=HX - 7, y=HY - 1, click=ci), [-3, 0, 14, 12], [a, b], note


BUILD = {'bg_ash': ash, 'bg_ash_1': frog, 'bg_ash_2': arm, 'bg_eclipse': gnome, 'bg_eclipse_1': militia,
         'bg_eclipse_2': princess, 'bg_frost_1': wolf, 'bg_frost_2': fisher}

if __name__ == '__main__':
    src, out = sys.argv[1], sys.argv[2]; prev = sys.argv[3] if len(sys.argv) > 3 else None
    only = sys.argv[4] if len(sys.argv) > 4 else None
    for stem, fn in BUILD.items():
        if only and stem != only: continue
        st, peek, click, stl, ks, hit, loop, note = fn(src)
        st.write(f'{out}/{stem}', stem, peek, click, stl, ks, hit, loop, note)
        P = [st.render(d) for d in peek]; ci = ks['click']
        S = [st.render(d) for d in stl]
        seq = P[:ci + 1] + S
        print(stem, 'peek', len(P), 'clickable', sum(click), 'startle', len(S))
        if prev:
            os.makedirs(prev, exist_ok=True)
            A.gif(P + [P[-1]] * 5 + seq, f'{prev}/{stem}_glimpse.gif', k=4, hold_last=10)
            A.sheet(seq, f'{prev}/{stem}_sheet.png', k=4, cols=6)
