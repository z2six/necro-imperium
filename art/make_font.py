"""Convert the Phase 1 VESPER bitmap face (lowercase + caps + digits) into a pixel TTF for the game UI."""
import sys
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
import numpy as np
import font as F

EXTRA = {
    '=': "....|....|####|....|####|....|....",
    '[': "##|#.|#.|#.|#.|#.|##", ']': "##|.#|.#|.#|.#|.#|##",
    '_': "....|....|....|....|....|....|####", ';': ".|.|#|.|.|#|#",
    '"': "#.#|#.#|...|...|...|...|...", '|': "#|#|#|#|#|#|#",
    '~': ".....|.....|.#..#|#.##.|.....|.....|.....",
    '^': ".#.|#.#|...|...|...|...|...",
    '·': ".|.|.|#|.|.|.",
    '…': ".....|.....|.....|.....|.....|.....|#.#.#",
    '↑': "..#..|.###.|#.#.#|..#..|..#..|..#..|..#..",
    '↓': "..#..|..#..|..#..|..#..|#.#.#|.###.|..#..",
    '▸': "#...|##..|###.|####|###.|##..|#...",
    '×': ".....|.....|#...#|.#.#.|..#..|.#.#.|#...#",
}
P = 128
glyphs = {}
for k, v in F._C.items(): glyphs[k] = F._parse(v)
for k, v in EXTRA.items(): glyphs[k] = F._parse(v)
for k, v in F._L.items(): glyphs[k] = F._parse(v)
names = ['.notdef']; cmap = {}; glyf = {}; metrics = {}

def build(arr):
    pen = TTGlyphPen(None)
    h, w = arr.shape
    for r in range(h):
        for c in range(w):
            if arr[r, c]:
                x0, y0 = c * P, (6 - r) * P
                pen.moveTo((x0, y0)); pen.lineTo((x0, y0 + P)); pen.lineTo((x0 + P, y0 + P)); pen.lineTo((x0 + P, y0)); pen.closePath()
    return pen.glyph(), (w + 1) * P

g, adv = build(np.ones((7, 4), bool) & False); glyf['.notdef'] = g; metrics['.notdef'] = (adv, 0)
for ch, arr in glyphs.items():
    n = 'u%04X' % ord(ch)
    g, adv = build(arr)
    names.append(n); glyf[n] = g; metrics[n] = (adv, 0); cmap[ord(ch)] = n
fb = FontBuilder(1024, isTTF=True)
fb.setupGlyphOrder(names); fb.setupCharacterMap(cmap); fb.setupGlyf(glyf)
fb.setupHorizontalMetrics(metrics); fb.setupHorizontalHeader(ascent=1024, descent=-256)
fb.setupNameTable(dict(familyName='Vesper', styleName='Regular'))
fb.setupOS2(sTypoAscender=1024, sTypoDescender=-256, usWinAscent=1024, usWinDescent=256)
fb.setupPost(); fb.save(sys.argv[1])
print('font ok', len(cmap))
