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


# ------------------------------------------------------------ figures drawn from a skeleton (runs and walks)
def _grid(w, h): return [['.'] * w for _ in range(h)]


def _line(g, p0, p1, ch):
    (x0, y0), (x1, y1) = p0, p1
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for t in range(n + 1):
        x = round(x0 + (x1 - x0) * t / n); y = round(y0 + (y1 - y0) * t / n)
        if 0 <= y < len(g) and 0 <= x < len(g[0]): g[y][x] = ch


def _rows(g, rows, ox, oy):
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.' and 0 <= oy + j < len(g) and 0 <= ox + i < len(g[0]): g[oy + j][ox + i] = ch


# a run, eight frames, facing right. Per phase of the near leg: knee (dx, y), foot (dx, y), from the hip; ground row 15
RUN_LEG = [((2, 12), (3, 15)), ((2, 12), (1, 15)), ((1, 13), (0, 15)), ((-1, 13), (-2, 15)),
           ((-2, 12), (-4, 13)), ((-1, 12), (-3, 12)), ((2, 11), (1, 13)), ((3, 12), (4, 14))]
RUN_BOB = [0, 1, 0, -1, 0, 1, 0, -1]
RUN_ARM = [((2, 6), (3, 5)), ((2, 7), (3, 6)), ((0, 8), (1, 9)), ((-2, 7), (-3, 8)),
           ((-2, 6), (-3, 5)), ((-2, 7), (-3, 8)), ((0, 8), (1, 9)), ((2, 7), (3, 6))]


def runner_frame(k, carry=True, face='e'):
    """one frame of the bucket runner; returns (rows, hand (x, y)) where the bucket's handle hangs"""
    g = _grid(13, 16); b = RUN_BOB[k]; t = b                       # t: the top of the head
    hip = (6, t + 9); sh = (7, t + 5)
    fa = RUN_ARM[(k + 4) % 8 if carry else k]                     # the far arm swings against the far leg
    _line(g, sh, (sh[0] + fa[0][0], t + fa[0][1]), 'A'); _line(g, (sh[0] + fa[0][0], t + fa[0][1]),
                                                                  (sh[0] + fa[1][0], t + fa[1][1]), 'A')
    g[t + fa[1][1]][sh[0] + fa[1][0]] = 'S'
    def leg(ph, ch):
        (kx, ky), (fx, fy) = RUN_LEG[ph]
        ky = min(ky + b if ph in (4, 5, 6) else ky, 15); knee = (hip[0] + kx, ky); foot = (hip[0] + fx, fy)
        _line(g, hip, knee, ch); _line(g, knee, foot, ch)
        g[foot[1]][foot[0]] = 'k'
        if foot[0] + 1 < 13: g[foot[1]][foot[0] + 1] = 'k'
    leg((k + 4) % 8, 'P')
    _rows(g, ["..tttT", ".ttttT", ".tttTT", "tttT..", "bbbB.."], 4, t + 4)          # torso, leaning into the run
    _rows(g, ["..hhh", ".hhhhs", ".hhs" + face + "s", "...sS"], 4, t)               # head
    leg(k, 'p')
    if carry:
        hand = (9, t + 9); _line(g, (8, t + 5), (9, t + 8), 't'); g[hand[1]][hand[0]] = 'S'
    else:
        na = RUN_ARM[(k + 4) % 8]; e = (sh[0] + na[0][0], t + na[0][1]); h = (sh[0] + na[1][0], t + na[1][1])
        _line(g, (8, t + 5), e, 't'); _line(g, e, h, 't'); g[h[1]][h[0]] = 'S'; hand = h
    return [''.join(r) for r in g], hand


# ============================================================ bg_ash: the bucket runner between the houses
def ash(src):
    st = A.Stage(f'{src}/ashen/bg_ash.png', f'{src}/ashen/bg_ash_e.png', (500, 284, 620, 330))
    st.FRONT[284:330, 500:523] = True                       # the left house's corner
    st.FRONT[284:330, 597:620] = True                       # the right house's lit gable wall
    pal = lit(dict(h='#3a2016', s='#e6a878', S='#c47e56', t='#6c7690', T='#3a3e54', A='#30344a', p='#5e4a3c',
                   P='#2e2420', k='#1a100c', b='#4a2a1a', B='#2a1810', r='#ffb070', e='#2a140c', E='#fff4dc'),
              '#ff9a5a', 0.3, keep='rE')
    F = {}
    for carry in (True, False):
        for face in ('e', 'E'):
            F[(carry, face)] = [runner_frame(k, carry, face) for k in range(8)]
    order = [(True, 'e'), (False, 'e'), (False, 'E')]               # 0-7 carrying, 8-15 empty-handed, 16-23 startled
    right = [fr for key in order for fr, _ in F[key]]
    st.add('runner', right + [mirror(f) for f in right], pal)    # 24-47: the same, facing left
    HAND = [h for key in order for _, h in F[key]]
    bpal = lit(dict(w='#a06c3a', W='#5e3c1c', i='#55545e', q='#a8d4ec', Q='#f4fbff', d='#2a180c', k='#120a08'),
               '#ff9a5a', 0.25, keep='qQ')
    st.add('bucket', [[".ii.", "wqQW", "wwwW", ".wW."],               # 0 full
                      [".ii.", "wddW", "wwwW", ".wW."],               # 1 empty
                      ["..i.", ".wwW", "wqwW", "wwW."],               # 2 tipping, full
                      ["..i.", ".wwW", "wdwW", "wwW."],               # 3 tipping, empty
                      ["iwww.", "iwkWW", "iwwWW", ".WWW."],            # 4 on its side: the hole (k) shows
                      ["i.ii", "wwwW", "wwwW", "dWWd"]], bpal)         # 5 upside down, bouncing
    st.add('splash', [["q...", "...Q"], ["..q.", "Q..q"], [".Q..", "q..."], ["q..Q.", ".q..q"],
                      ["......", "qQq.q."], [".qqq..", "qqQqq."], ["..q...", ".qqq.."]], bpal)
    st.add('bang', [BANG], {k: A.hx(v) for k, v in BANG_PAL.items()})
    W = 13; y0 = 304                                                  # sprite top; feet on the road at y 319

    def variant(name, d):                                             # d = +1: running right (empty), -1: left (full)
        full = d < 0; base = 0 if d > 0 else 24; bf = 0 if full else 1
        def hand(fi, x):
            hx, hy = HAND[fi % 24]
            return (x + hx - 1, y0 + hy + 1) if d > 0 else (x + (W - 1 - hx) - 2, y0 + hy + 1)
        xs = list(range(506, 610, 3)) if d > 0 else list(range(606, 502, -3))
        peek, click = [], []
        for i, x in enumerate(xs):
            k = i % 8; hx, hy = hand(k, x)
            dr = [('runner', base + k, x, y0), ('bucket', bf, hx, hy)]
            if full and k in (1, 5): dr.append(('splash', (i // 4) % 3, hx - 2 * d, hy - 3))
            peek.append(dr); click.append(526 <= x <= 580)
        peek += [[], []]; click += [False, False]
        CL = [i for i, c in enumerate(click) if c]; ci = CL[len(CL) // 2]; cx = xs[ci]
        bx0, by0 = hand(ci % 8, cx)
        arc = [(3, -4, 2 + (not full)), (6, -6, 5), (8, -4, 2 + (not full)), (10, 0, 5), (11, 3, 4), (12, 1, 4), (12, 3, 4)]
        stl = []
        for j in range(18):
            rx = cx + d * (3 * j + (1 if j else 0))
            fi = base + (16 + (ci + j) % 8 if j < 6 else 8 + (ci + j) % 8)
            dr = [('runner', fi, rx, y0 - (1 if j == 0 else 0))]
            a = arc[min(j, len(arc) - 1)]
            dr.append(('bucket', a[2], bx0 + d * a[0] - (1 if d < 0 else 0), by0 + a[1]))
            if j < 3: dr.append(('bang', 0, rx + 5, y0 - 9))
            if full and j == 0: dr.append(('splash', 3, bx0, by0 - 3))
            if full and j >= 3: dr.append(('splash', min(4 + (j - 3) // 2, 6), bx0 + d * 10 - 2, by0 + 6))
            stl.append(dr)
        land = (bx0 + d * 12 - (1 if d < 0 else 0), by0 + 3)
        for _ in range(4):
            dr = [('runner', base + 8, 700, y0), ('bucket', 4, *land)]
            if full: dr.append(('splash', 6, bx0 + d * 10 - 2, by0 + 6))
            stl.append(dr)
        return dict(name=name, peek=peek, click=click, stl=stl, hit=[0, 0, 14, 16], loop=None,
                    ks=dict(id='old_bucket', img=st.lib['bucket'][4][0], x=land[0], y=land[1], click=ci))
    V = [variant('to_the_well', +1), variant('from_the_well', -1)]
    note = ('bg_ash, the gap between the two houses (owner mark at 522,301). Two variants, alternating: a villager runs '
            'left to right with an empty bucket (to the well), or right to left with it full, slopping water. An eight-'
            'frame run. A tap while the runner is in the open: a "!", the bucket flies from the hand, bounces and lands on '
            'its side (spilling, if full), and the villager runs on and is gone. The old bucket, with its hole, stays on '
            'the road until collected. Runner frames 0-7 carry, 8-15 run empty-handed, 16-23 the same startled; 24-47 are '
            'all of these facing left. front.png is the two house corners.')
    return dict(stage=st, variants=V, note=note)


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
    st.add_img('halo', [A.halo(9, '#b6f090', 110), A.halo(10, '#c8ff9a', 140)])
    st.add('mote', [[".", "m"], ["m", "."], ["m"]], {'m': A.hx('#d8ffb0c0')}, emit='m')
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
    def glow(frames):                                          # the halo pulses under the frog; motes drift up off it
        out = []
        for i, d in enumerate(frames):
            nd = []
            for dr in d:
                if dr[0] == 'frog':
                    nd.append(('halo', (i // 5) % 2, dr[2] + 4 - 9 - (i // 5) % 2, dr[3] + 3 - 9 - (i // 5) % 2))
            nd += d
            fr = [dr for dr in d if dr[0] == 'frog']
            if fr:
                fx, fy = fr[0][2], fr[0][3]
                for m, (ox, ph) in enumerate(((1, 0), (7, 5), (4, 9))):
                    t = (i + ph) % 12
                    if t < 8: nd.append(('mote', t % 3, fx + ox + (t // 3) % 2, fy - 1 - t))
            # the frog first: startle positions are relative to the first draw
            nd.sort(key=lambda dr: dr[0] != 'frog')
            out.append(nd)
        return out
    peek = glow(peek); stl = glow(stl)
    st.over.update({'halo', 'mote'})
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
    OPEN = ["..s....", "s.s.s..", "s.Y.s..", "sSYss.s", ".sssSs.", ".ssSS.."] + ARM
    GLNT = ["..s....", "s.s.s..", "s.Z.s..", "sSYss.s", ".sssSs.", ".ssSS.."] + ARM
    GRSP = [".......", ".......", ".s.s...", "sYsss..", "sYssSs.", ".ssSS.."] + ARM
    LEFT = [".s.....", "s.s.s..", "s.Y.s..", "sSYsS.s", ".sssSs.", ".ssSS.."] + ARM
    SPLY = ["s.s.s..", "s.s.s.s", "s.Z.s.s", "sSYssS.", ".sssS..", ".ssSS.."] + ARM
    LIE = ["s.s.......", "YYsssSsvvV", "sssSSSsvVV", "..s.......", ]
    TUMB = [".vVV...", ".vvV...", "..sSS..", "..ssS..", ".sssS..", "ssYss.s", "s.Y.s.."]
    st.add('arm', [OPEN, GLNT, GRSP, LEFT, SPLY, TUMB, LIE], pal, emit='YZ')
    st.add('spark', [["...", ".w.", "..."], [".w.", "wWw", ".w."], ["..w..", "..w..", "wwWww", "..w..", "..w.."]],
           {'w': A.hx('#ffe890c0'), 'W': A.hx('#ffffff')}, emit='wW'); st.over.add('spark')
    dp = lit(dict(c='#5a4636', C='#2e241e'), '#c8d0e8', 0.2)
    st.add('dirt', [["c...c", ".C.c."], ["c.....c", "..c.C..", "......."], [".......", "c.....c", ".C...C."]], dp)
    st.add('bang', [BANG], {k: A.hx(v) for k, v in BANG_PAL.items()})
    ax = 874; peek, click = [], []
    def add(d, c=False): peek.append(d); click.append(c)
    for i, dy in enumerate((9, 6, 3, 1)):
        add([('arm', 2, ax, GL - 10 + dy)] + ([('dirt', min(i, 2), ax - 1 - min(i, 2), GL - 3 - i)] if i < 3 else []))
    seq = [0, 0, 1, 0, 2, 2, 0, 0, 3, 3, 0, 1, 0, 0, 2, 2, 0, 0, 3, 0, 1, 0, 2, 2, 0, 0]
    for k, f in enumerate(seq):
        d = [('arm', f, ax, GL - 10)]
        if f == 1: d.append(('spark', 2, ax, GL - 10))                     # the ring catches the light
        elif k and seq[k - 1] == 1: d.append(('spark', 1, ax + 1, GL - 9))
        elif k + 1 < len(seq) and seq[k + 1] == 1: d.append(('spark', 0, ax + 1, GL - 9))
        add(d, True)
    for dy in (1, 3, 6, 9, 11): add([('arm', 2, ax, GL - 10 + dy)])
    add([]); add([])
    ci = 4 + 6
    stl = [[('arm', 4, ax, GL - 11), ('spark', 2, ax, GL - 11), ('bang', 0, ax + 1, GL - 20)], [('arm', 4, ax, GL - 10), ('bang', 0, ax + 1, GL - 19)],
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
    farish = np.abs(reg - far).sum(-1) <= 10                  # the far field's own colour (the stones are close to it)
    edge = []
    for r in range(reg.shape[0]):                              # the broken wall: each row, from the left to the far field
        run = farish[r, :-2] & farish[r, 1:-1] & farish[r, 2:]
        xs = np.nonzero(run)[0]; edge.append(xs[0] if len(xs) else reg.shape[1])
    for r in range(reg.shape[0]):                              # a median over three rows: the stones' clean outline
        e = int(np.median(edge[max(r - 1, 0):r + 2]))
        st.FRONT[178 + r, 378:378 + e] = True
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
    gy = 194          # hat 194-198, face 199-203: beside the block whose right edge is a straight line at x 395;
    #                   the body (204-207) stays behind the step below, which reaches to x 399
    peek, click = [], []
    def add(d, c=False): peek.append(d); click.append(c)
    for x in (389, 390, 391, 392, 393): add([('gnome', 0, x, gy)], x >= 392)     # edges out from behind the stone
    for f in [0] * 6 + [1] + [0] * 3 + [2] * 5 + [0] * 5 + [1] + [0] * 4:
        add([('gnome', f, 394, gy)], True)
    for x in (393, 392, 391, 390, 389): add([('gnome', 0, x, gy)])
    add([]); add([])
    ci = 10
    stl = [[('gnome', 3, 394, gy - 2), ('bang', 0, 398, gy - 11)],
           [('gnome', 4, 394, gy - 1), ('hat', 1, 394, gy - 8), ('bang', 0, 398, gy - 10)],
           [('gnome', 4, 394, gy), ('hat', 2, 398, gy - 10), ('bang', 0, 398, gy - 9)],
           [('gnome', 4, 392, gy), ('hat', 1, 401, gy - 7)],
           [('gnome', 4, 391, gy), ('hat', 2, 401, gy - 2)],
           [('gnome', 4, 390, gy), ('hat', 3, 397, gy + 7)],
           [('gnome', 4, 389, gy), ('hat', 3, 396, gy + 9)],
           [('gnome', 4, 386, gy), ('hat', 3, 396, gy + 9)]]
    for _ in range(4): stl.append([('gnome', 4, 370, gy), ('hat', 3, 396, gy + 9)])
    ks_img = st.lib['hat'][3][0]
    note = ('bg_eclipse, the broken stair of the wall on the left (owner mark at 395,194). Now and then a garden gnome '
            'edges round the broken stones, first the tip of his red hat, then his face; he looks about, blinks, glances '
            'back and slips away. A tap while he peeks: a "!", his hat (with a four-leaf clover on it) pops off his bald '
            'head, tumbles out and lands on a step of the wall, and he scurries back. The Gnome\'s Lucky Hat stays on the '
            'step until collected. front.png is the broken wall he hides behind; the hat is drawn over it (over: true).')
    return st, peek, click, stl, dict(id='gnomes_lucky_hat', img=ks_img, x=396, y=gy + 9, click=ci), [3, 0, 6, 10], None, note


# ============================================================ bg_eclipse_1: the lazy militiaman at the tent
def militia(src):
    st = A.Stage(f'{src}/greywall/bg_eclipse_1.png', f'{src}/greywall/bg_eclipse_1_e.png', (788, 246, 836, 290))
    L = st.BG.astype(np.float32).mean(-1)
    st.FRONT[254:261, 813:836] = True                       # the ridge end above the flaps
    edge = []
    for y in range(261, 282):                                # the tent and both flaps, outlined row by row
        xs = np.nonzero(L[y, 800:836] > 38)[0]; edge.append(800 + (xs[0] if len(xs) else 36))
    for i, y in enumerate(range(261, 282)):
        st.FRONT[y, int(np.median(edge[max(i - 1, 0):i + 2])):836] = True
    pal = lit(dict(i='#a4a6b0', I='#5c5e68', s='#e4a47a', S='#a4643e', l='#5a2a18', u='#7a4e38', e='#1e0e08',
                   E='#fff4dc', o='#3a1008', g='#b8945c', G='#6c5232', m='#9a9ca6', M='#50525c', c='#3a2010',
                   C='#7a4a20'), '#ff9a5a', 0.3)
    TOP = ["...iiiI....", "..iiiiiII..", "..ssssSI..."]
    BOT = ["..uSggggG..", ".gggggggGG.", ".ggggggGGG.", ".gggggGGGG.", ".ggggGGGGG."]   # upright: he stays inside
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
    for x in (809, 807, 805): add(man(0, x))
    seq = ([(0, 0)] * 4 + [(2, 0)] * 3 + [(0, 0)] * 2 + [(1, 0)] * 5 + [(0, 0)] * 2 + [(0, 1)] * 5 + [(0, 0)] * 3 +
           [(2, 0)] * 4 + [(0, 0)] * 3)
    for k, (f, mf) in enumerate(seq): add(man(f, 803, mf, k), True)
    for x in (805, 807, 809): add(man(2, x))
    add([]); add([])
    ci = 3 + 8
    stl = [man(3, 803, 0) + [('bang', 0, 804, my - 9)],
           [('man', 3, 803, my - 1), ('mug', 2, 799, my + 3), ('splash', 0, 797, my + 1), ('bang', 0, 804, my - 10)],
           [('man', 3, 805, my), ('mug', 3, 796, my + 9), ('splash', 1, 794, my + 7), ('bang', 0, 805, my - 9)],
           [('man', 2, 807, my), ('mug', 4, 793, my + 15)],
           [('man', 2, 810, my), ('mug', 4, 793, my + 15)],
           [('man', 2, 814, my), ('mug', 4, 793, my + 15)]]
    for _ in range(4): stl.append([('man', 2, 840, my), ('mug', 4, 793, my + 15)])
    ks_img = st.lib['mug'][4][0]
    note = ('bg_eclipse_1, the tent in the trench (owner mark at 784,255). Now and then a sleepy militiaman leans out of '
            'the tent flap, helmet askew, a steaming tin mug of coffee in hand; he dozes, yawns, sips, nods off and leans '
            'back in. A tap while he is out: his eyes snap open with a "!", the mug flies out of his hand and splashes '
            'down by the tent, and he ducks back inside. The Lazy Coffee lies there in its puddle until collected. '
            'front.png is the tent and its right flap he leans out from behind.')
    return st, peek, click, stl, dict(id='lazy_coffee', img=ks_img, x=793, y=my + 15, click=ci), [0, 0, 7, 12], None, note


# ============================================================ bg_eclipse_2: the princess lets down her hair
def princess(src):
    st = A.Stage(f'{src}/greywall/bg_eclipse_2.png', f'{src}/greywall/bg_eclipse_2_e.png', (556, 50, 600, 262))
    pal = dict(o='#3a1a10', Y='#ffd860', z='#ff4a8a', h='#f0b838', H='#b07818', l='#fff0a0', s='#f8c8a4', S='#d08a68',
               e='#2a1410', m='#c8485a', p='#c84a7a', P='#7e2650', E='#fff8f0', g='#ffe7a0')
    pal = {k: A.hx(v) for k, v in pal.items()}
    # the window at rest is lit glass (the backdrop). The casement opens onto a dim room; she rises from the sill.
    X0, Y0, X1, Y1 = 566, 58, 586, 88
    L = st.BG[Y0:Y1, X0:X1].astype(np.float32).mean(-1)
    GL = L > 150                                                      # the glass
    for y in range(GL.shape[0]):                                      # close it row by row (no holes)
        xs = np.nonzero(GL[y])[0]
        if len(xs): GL[y, xs[0]:xs[-1] + 1] = True
    glass = st.BG[Y0:Y1, X0:X1]
    def casement(leaf):                                               # leaf: px of glass still across the opening
        img = np.zeros((Y1 - Y0, X1 - X0, 4), np.uint8); em = np.zeros(img.shape[:2], bool)
        for y in range(Y1 - Y0):
            xs = np.nonzero(GL[y])[0]
            if not len(xs): continue
            l, r = xs[0], xs[-1]; w = r - l + 1
            for x in range(l, r + 1):
                f = (y / (Y1 - Y0))                                   # the room: dark above, a warm candle-glow low
                room = np.array([46, 20, 14]) * (1 - f) + np.array([120, 58, 26]) * f
                if abs(x - (l + w // 2)) <= 1 and y > (Y1 - Y0) * 0.6: room = room * 1.25
                img[y, x, :3] = np.clip(room, 0, 255); img[y, x, 3] = 255
            lw = min(leaf, w)
            for i in range(lw):                                       # the glass leaf, squeezed toward its hinge
                sx = l + int((i + 0.5) * w / lw); x = r - lw + 1 + i
                img[y, x, :3] = glass[y, min(sx, r)]; img[y, x, 3] = 255
            if lw < w: img[y, r - lw + 1, :3] = (40, 18, 10)          # the leaf's dark edge
        return img, em
    st.add_img('casement', [casement(n) for n in (8, 5, 2)])          # 0 just opening ... 2 open (leaf edge-on)
    st.z['casement'] = -1                                             # the room is behind her
    HEAD = {'calm': ["....oYo....", "...oYzYo...", "..ohhhhho..", ".ohhssshho.", ".ohsesesho.", ".ohsssssho.",
                     ".ohhsmshho.", ".ohhosshho."],
            'blink': ["....oYo....", "...oYzYo...", "..ohhhhho..", ".ohhssshho.", ".ohsSsSsho.", ".ohsssssho.",
                      ".ohhsmshho.", ".ohhosshho."],
            'gasp': ["....oYo....", "...oYzYo...", "..ohhhhho..", ".ohhssshho.", ".ohsEsEsho.", ".ohsssssho.",
                     ".ohhsoshho.", ".ohhosshho."]}
    BODY = ["ohhppppphho", "ohpppppppho", "hhpPpppPphh", "hhppppppphh"]
    st.add('princess', [HEAD[k] + BODY for k in ('calm', 'blink', 'gasp')], pal)
    st.clip['princess'] = (568, 58, 16, 28)                           # inside the window, above its sill (y 86)
    BRAID = ["lhhH", "hhHH", ".hhH", "hlhH", "hhHH", "hhH.", ".lhH", "hhHH"]
    def braid(n):
        return [BRAID[i % 8] for i in range(max(n - 3, 0))] + [".gg.", ".hH.", "hhHH"][:min(n, 3)]
    st.add('hair', [braid(n) for n in (4, 10, 17, 24, 30, 30)], pal); st.over.add('hair')
    st.add('lock', [["hl", "hH", ".h"], [".h", "lh", "Hh"], ["hh.", ".lH", "..h"], ["lhhH."]], pal); st.over.add('lock')
    st.add('bang', [BANG], {k: A.hx(v) for k, v in BANG_PAL.items()}); st.over.add('bang')
    px, HX, HY = 570, 574, 86
    PY = 75                                                           # fully up: head and shoulders, bust to the sill
    C = lambda n: ('casement', n, X0, Y0)
    peek, click = [], []
    def add(d, c=False): peek.append(d); click.append(c)
    for n in (0, 1, 2): add([C(n)])                                   # the casement swings open
    add([C(2)])
    for dy in (11, 8, 5, 2): add([('princess', 0, px, PY + dy), C(2)])   # she rises from the sill
    for i in range(5): add([('princess', 0, px, PY), C(2), ('hair', i, HX, HY)], i >= 2)
    seq = [0] * 8 + [1] + [0] * 8 + [1] + [0] * 6
    for f in seq: add([('princess', f, px, PY), C(2), ('hair', 5, HX, HY)], True)
    for i in (4, 3, 2, 1, 0): add([('princess', 0, px, PY), C(2), ('hair', i, HX, HY)])
    for dy in (2, 5, 8, 11): add([('princess', 0, px, PY + dy), C(2)])
    for n in (2, 1, 0): add([('princess', 0, px, 300), C(n)])
    add([]); add([])
    ci = 4 + 4 + 5 + 4
    stl = [[('princess', 2, px, PY - 1), C(2), ('hair', 5, HX, HY), ('bang', 0, px + 4, PY - 9)],
           [('princess', 2, px, PY + 4), C(1), ('hair', 5, HX, HY), ('bang', 0, px + 4, PY - 8)],
           [('princess', 2, px, PY + 9), C(0), ('hair', 5, HX, HY), ('bang', 0, px + 4, PY - 8)],
           [('princess', 0, px, 300), ('hair', 0, HX, HY), ('lock', 0, HX + 1, HY + 4)]]   # the glass slams on the braid
    fall = [(HX + 2, HY + 14, 1), (HX + 4, HY + 30, 2), (HX + 3, HY + 50, 0), (HX + 6, HY + 72, 1), (HX + 5, HY + 94, 2),
            (HX + 8, HY + 116, 0), (HX + 9, HY + 138, 1), (HX + 10, HY + 158, 2), (HX + 11, HY + 165, 3)]
    for (x, y, f) in fall: stl.append([('princess', 0, px, 300), ('lock', f, x, y)])
    land = fall[-1]
    for _ in range(4): stl.append([('princess', 0, px, 300), ('lock', 3, land[0], land[1])])
    ks_img = st.lib['lock'][3][0]
    note = ('bg_eclipse_2, the upper right window of the keep (owner mark at 569,59; the window is x 570-581, its sill at '
            'y 86). At rest the window is the backdrop\'s lit glass. Now and then the casement swings open on a dim room, '
            'a princess with a tiara rises from the sill and lets her long golden braid down the wall; she waits, blinks, '
            'draws it up, sinks out of sight and the casement swings shut. A tap while her hair is down: a "!", she gasps '
            'and ducks, and the glass slams shut on the braid, snipping off a lock. The lock flutters all the way down the '
            'keep to the parapet by the door torch, and the window is lit glass again. The Lock of Hair lies there until '
            'collected. Princess draws at y 300 are off-canvas anchors (drawn nowhere) that keep the startle\'s relative '
            'positions steady.')
    return st, peek, click, stl, dict(id='lock_of_hair', img=ks_img, x=land[0], y=land[1], click=ci), [0, 0, 12, 12], None, note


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
    SIT = ["....fFf...", "...fffFF..", "...sesFF..", "..sssSf...", "..sccccC..", "...cccccC.", "...ccccCC.",
           "..pppppC..", "..p...ww..", ".kk...w.w."]
    SITW = ["....fFf...", "...fffFF..", "...sEsFF..", "..sssSf...", ".s.ccccC.s", "...cccccC.", "...ccccCC.",
            "..pppppC..", "..p...ww..", ".kk...w.w."]
    # walk and run drawn from a skeleton, facing right (mirrored for the walk in): knee, foot from the hip; ground row 13
    WALK = [((1, 11), (2, 13)), ((1, 11), (1, 13)), ((0, 11), (0, 13)), ((0, 11), (-1, 13)),
            ((-1, 11), (-2, 13)), ((-1, 11), (-2, 12)), ((1, 10), (0, 12)), ((2, 11), (2, 12))]
    FRUN = [((1, 11), (3, 13)), ((1, 11), (1, 13)), ((0, 12), (-1, 13)), ((-1, 11), (-3, 12)),
            ((-1, 10), (-3, 11)), ((0, 10), (-1, 11)), ((2, 10), (2, 11)), ((2, 11), (4, 12))]
    def body(k, table, bobs, face, pump):
        g = _grid(10, 14); t = 1 + bobs[k]; hip = (4, t + 8)
        sw = [-1, -1, 0, 1, 1, 1, 0, -1]
        hx_ = 4 + sw[k] * (2 if pump else 1); _line(g, (4, t + 4), (hx_, t + 7), 'C')      # the far arm
        def leg(ph, ch):
            (kx, ky), (fx, fy) = table[ph]; ky = min(ky + (t - 1), 13)
            knee = (hip[0] + kx, ky); foot = (hip[0] + fx, fy)
            _line(g, hip, knee, ch); _line(g, knee, foot, ch)
            g[foot[1]][foot[0]] = 'k'; g[foot[1]][min(foot[0] + 1, 9)] = 'k'
        leg((k + 4) % 8, 'P')
        _rows(g, mirror(["..ccccC..", ".cccccCC.", ".ccbccCC.", "..ccccC.."]), 0, t + 4)
        _rows(g, mirror(["...fFf...", "..fffFF..", ".." + face + "FF..", ".sssSf..."]), 0, t)
        leg(k, 'p')
        if pump:                                                  # running: the near arm pumps too
            hn = 4 - sw[k] * 2; _line(g, (5, t + 4), (hn, t + 7), 'c'); g[t + 7][hn] = 's'
        else:                                                     # walking: the near hand holds the rod at the chest
            g[t + 5][6] = 'c'; g[t + 5][7] = 's'
        return [''.join(r) for r in g]
    walk = [body(k, WALK, [0, 0, -1, -1, 0, 0, -1, -1], 'ses', False) for k in range(8)]
    run = [body(k, FRUN, [0, 1, 0, -1, 0, 1, 0, -1], 'sEs', True) for k in range(8)]
    st.add('fisher', [mirror(f) for f in walk] + [SIT, SITW] + run, pal)   # 0-7 walk left, 8 sit, 9 startled, 10-17 run right
    rp = {k: A.hx(v) for k, v in dict(r='#7a5a3a', l='#e0e8ff90', h='#141a2c', H='#3a4a6a').items()}
    st.add('rod', [["...r", "..r.", ".r..", "l...", "l...", "l..."],                  # jigging: tip down
                   ["...r", "..r.", "rr..", "l...", "l...", "l..."[:4]],              # tip up
                   ["...r", "..r.", ".r..", "r..."]], rp)                            # carried over the shoulder
    st.add('hole', [["HhhhH", ".HHH."]], rp)
    fp = {k: A.hx(v) for k, v in dict(b='#c8e0f0', B='#6a8cb0', t='#9ab8d8', e='#101828', w='#ffffff').items()}
    st.add('fish', [[".bbb.t", "ebBbtt", ".BBB.t"], ["t.bbb.", "ttbBbe", "t.BBB."], ["..t..", ".tt..", ".bB..", ".bb..",
                                                                                        ".eB.."],
                    ["t.wbb.", "ttbBBe", "...BB."]], fp)
    st.over.add('fish')
    st.add('bang', [BANG], {k: A.hx(v) for k, v in BANG_PAL.items()}); st.over.add('bang')
    sy = 166                                                    # walking: top of the fisher's frame (feet at y 179)
    SX, SY = 964, 170                                           # sitting
    HX, HY = 957, 179                                           # the hole
    BOB = [0, 0, -1, -1, 0, 0, -1, -1]
    peek, click = [], []
    def add(d, c=False): peek.append(d); click.append(c)
    for i, x in enumerate(range(1041, SX - 1, -1)):             # walks in from the right edge, a step a pixel
        k = i % 8
        add([('fisher', k, x, sy), ('rod', 2, x + 3, sy + 2 + BOB[k])], x < 1030)
    add([('fisher', 8, SX, SY + 1), ('rod', 2, SX + 4, SY + 1), ('hole', 0, HX, HY)], True)
    a = len(peek)
    for k in range(16):                                         # fishing: jig the rod, now and then a long wait
        add([('fisher', 8, SX, SY), ('rod', 1 if k % 8 in (2, 3, 6) else 0, SX - 2, SY + 4), ('hole', 0, HX, HY)], True)
    b = len(peek) - 1
    ci = a + 4
    stl = [[('fisher', 9, SX, SY - 2), ('rod', 1, SX - 2, SY + 1), ('hole', 0, HX, HY), ('fish', 2, HX, HY - 4),
            ('bang', 0, SX + 3, SY - 10)],
           [('fisher', 10, SX, sy - 1), ('hole', 0, HX, HY), ('fish', 2, HX - 1, HY - 8), ('bang', 0, SX + 4, sy - 7)],
           [('fisher', 11, SX + 3, sy), ('hole', 0, HX, HY), ('fish', 0, HX - 4, HY - 6), ('bang', 0, SX + 6, sy - 6)],
           [('fisher', 12, SX + 6, sy), ('hole', 0, HX, HY), ('fish', 1, HX - 6, HY - 1)],
           [('fisher', 13, SX + 9, sy), ('hole', 0, HX, HY), ('fish', 0, HX - 7, HY - 1)],
           [('fisher', 14, SX + 12, sy), ('hole', 0, HX, HY), ('fish', 1, HX - 7, HY - 2)],
           [('fisher', 15, SX + 15, sy), ('hole', 0, HX, HY), ('fish', 0, HX - 7, HY - 1)]]
    x = SX + 15
    for j in range(22):
        x += 3
        stl.append([('fisher', 10 + (j + 6) % 8, x, sy), ('hole', 0, HX, HY), ('fish', 3 if j > 4 else j % 2, HX - 7, HY - 1)])
    for _ in range(4): stl.append([('fisher', 10, 1100, sy), ('hole', 0, HX, HY), ('fish', 3, HX - 7, HY - 1)])
    ks_img = st.lib['fish'][3][0]
    note = ('bg_frost_2, the frozen lake on the right (owner mark at 945,162). Now and then an ice fisher in a fur hat '
            'walks in from the right edge with his rod on his shoulder, sits on a little stool by a hole in the ice and '
            'fishes, jigging his rod. He stays: peek frames `loop` [a, b] repeat until the tap. A tap while he is out: a '
            '"!", he jerks the rod and a fish flips out of the hole onto the ice, and he bolts off to the right and out of '
            'the scene. The Frosty Fish flops twice and lies by the hole until collected. Fisher frames: 0-7 an eight-'
            'frame walk facing left, 8 sitting, 9 startled, 10-17 his run facing right.')
    return st, peek, click, stl, dict(id='frosty_fish', img=ks_img, x=HX - 7, y=HY - 1, click=ci), [-3, 0, 14, 12], [a, b], note


BUILD = {'bg_ash': ash, 'bg_ash_1': frog, 'bg_ash_2': arm, 'bg_eclipse': gnome, 'bg_eclipse_1': militia,
         'bg_eclipse_2': princess, 'bg_frost_1': wolf, 'bg_frost_2': fisher}

if __name__ == '__main__':
    src, out = sys.argv[1], sys.argv[2]; prev = sys.argv[3] if len(sys.argv) > 3 else None
    only = sys.argv[4] if len(sys.argv) > 4 else None
    for stem, fn in BUILD.items():
        if only and stem != only: continue
        r = fn(src)
        if isinstance(r, dict):                                   # several variants
            st, V, note = r['stage'], r['variants'], r['note']
            st.write(f'{out}/{stem}', stem, None, None, None, None, None, note=note, variants=V)
        else:
            st, peek, click, stl, ks, hit, loop, note = r
            V = [dict(name=None, peek=peek, click=click, stl=stl, ks=ks, hit=hit, loop=loop)]
            st.write(f'{out}/{stem}', stem, peek, click, stl, ks, hit, loop, note)
        allp = []
        for v in V:
            P = [st.render(d) for d in v['peek']]; ci = v['ks']['click']
            S = [st.render(d) for d in v['stl']]
            print(stem, v['name'] or '', 'peek', len(P), 'clickable', sum(v['click']), 'startle', len(S))
            allp += P + [P[-1]] * 5 + P[:ci + 1] + S + [S[-1]] * 10
        if prev:
            os.makedirs(prev, exist_ok=True)
            A.gif(allp, f'{prev}/{stem}_glimpse.gif', k=4)
            v = V[0]; ci = v['ks']['click']
            A.sheet([st.render(d) for d in v['peek'][:ci + 1] + v['stl']], f'{prev}/{stem}_sheet.png', k=4, cols=6)
