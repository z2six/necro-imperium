"""Hand-built bitmap fonts for Necro Imperium mockups.
CRYPT5: 5x7 bold uppercase UI face.  VESPER: 4x7 condensed with lowercase (body text / minimal direction).
Text rendering supports outline, drop shadow, vertical gradient fills and bevel - the 'text treatments'."""
import numpy as np

_C = {
'A': ".###.|#...#|#...#|#####|#...#|#...#|#...#",
'B': "####.|#...#|#...#|####.|#...#|#...#|####.",
'C': ".###.|#...#|#....|#....|#....|#...#|.###.",
'D': "####.|#...#|#...#|#...#|#...#|#...#|####.",
'E': "#####|#....|#....|####.|#....|#....|#####",
'F': "#####|#....|#....|####.|#....|#....|#....",
'G': ".###.|#...#|#....|#.###|#...#|#...#|.####",
'H': "#...#|#...#|#...#|#####|#...#|#...#|#...#",
'I': "###|.#.|.#.|.#.|.#.|.#.|###",
'J': "..###|...#.|...#.|...#.|#..#.|#..#.|.##..",
'K': "#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#",
'L': "#....|#....|#....|#....|#....|#....|#####",
'M': "#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#",
'N': "#...#|##..#|#.#.#|#..##|#...#|#...#|#...#",
'O': ".###.|#...#|#...#|#...#|#...#|#...#|.###.",
'P': "####.|#...#|#...#|####.|#....|#....|#....",
'Q': ".###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#",
'R': "####.|#...#|#...#|####.|#.#..|#..#.|#...#",
'S': ".####|#....|#....|.###.|....#|....#|####.",
'T': "#####|..#..|..#..|..#..|..#..|..#..|..#..",
'U': "#...#|#...#|#...#|#...#|#...#|#...#|.###.",
'V': "#...#|#...#|#...#|#...#|#...#|.#.#.|..#..",
'W': "#...#|#...#|#...#|#.#.#|#.#.#|##.##|#...#",
'X': "#...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#",
'Y': "#...#|#...#|.#.#.|..#..|..#..|..#..|..#..",
'Z': "#####|....#|...#.|..#..|.#...|#....|#####",
'0': ".###.|#..##|#.#.#|#.#.#|##..#|#...#|.###.",
'1': ".#.|##.|.#.|.#.|.#.|.#.|###",
'2': ".###.|#...#|....#|...#.|..#..|.#...|#####",
'3': "####.|....#|....#|.###.|....#|....#|####.",
'4': "...#.|..##.|.#.#.|#..#.|#####|...#.|...#.",
'5': "#####|#....|####.|....#|....#|#...#|.###.",
'6': ".###.|#....|#....|####.|#...#|#...#|.###.",
'7': "#####|....#|...#.|..#..|.#...|.#...|.#...",
'8': ".###.|#...#|#...#|.###.|#...#|#...#|.###.",
'9': ".###.|#...#|#...#|.####|....#|....#|.###.",
'.': ".|.|.|.|.|.|#",
',': "..|..|..|..|..|.#|#.",
':': ".|.|#|.|.|#|.",
'!': "#|#|#|#|#|.|#",
'?': ".###.|#...#|....#|..##.|..#..|.....|..#..",
'/': "....#|...#.|...#.|..#..|.#...|.#...|#....",
'-': "....|....|....|####|....|....|....",
'+': ".....|..#..|..#..|#####|..#..|..#..|.....",
'%': "##..#|##..#|...#.|..#..|.#...|#..##|#..##",
'(': ".#|#.|#.|#.|#.|#.|.#",
')': "#.|.#|.#|.#|.#|.#|#.",
"'": "#|#|.|.|.|.|.",
'x': ".....|.....|#...#|.#.#.|..#..|.#.#.|#...#",
' ': "...|...|...|...|...|...|...",
'#': ".#.#.|#####|.#.#.|.#.#.|.#.#.|#####|.#.#.",
'<': "...#|..#.|.#..|#...|.#..|..#.|...#",
'>': "#...|.#..|..#.|...#|..#.|.#..|#...",
'*': ".....|#.#.#|.###.|#####|.###.|#.#.#|.....",
'&': ".##..|#..#.|#.#..|.#...|#.#.#|#..#.|.##.#",
}
# Lowercase for VESPER (5 tall x-height area within 7 rows, descenders use row 8)
_L = {
'a': "....|....|.###|#..#|#..#|#..#|.###|....",
'b': "#...|#...|###.|#..#|#..#|#..#|###.|....",
'c': "....|....|.###|#...|#...|#...|.###|....",
'd': "...#|...#|.###|#..#|#..#|#..#|.###|....",
'e': "....|....|.##.|#..#|####|#...|.###|....",
'f': ".##|#..|###|#..|#..|#..|#..|...",
'g': "....|....|.###|#..#|#..#|.###|...#|###.",
'h': "#...|#...|###.|#..#|#..#|#..#|#..#|....",
'i': "#|.|#|#|#|#|#|.",
'j': ".#|..|.#|.#|.#|.#|.#|#.",
'k': "#...|#...|#..#|#.#.|##..|#.#.|#..#|....",
'l': "#.|#.|#.|#.|#.|#.|.#|..",
'm': ".....|.....|####.|#.#.#|#.#.#|#.#.#|#.#.#|.....",
'n': "....|....|###.|#..#|#..#|#..#|#..#|....",
'o': "....|....|.##.|#..#|#..#|#..#|.##.|....",
'p': "....|....|###.|#..#|#..#|###.|#...|#...",
'q': "....|....|.###|#..#|#..#|.###|...#|...#",
'r': "...|...|#.#|##.|#..|#..|#..|...",
's': "....|....|.###|#...|.##.|...#|###.|....",
't': "#..|#..|###|#..|#..|#..|.##|...",
'u': "....|....|#..#|#..#|#..#|#..#|.###|....",
'v': "....|....|#..#|#..#|#..#|.##.|.##.|....",
'w': ".....|.....|#...#|#.#.#|#.#.#|#.#.#|.#.#.|.....",
'x': "....|....|#..#|#..#|.##.|#..#|#..#|....",
'y': "....|....|#..#|#..#|#..#|.###|...#|###.",
'z': "....|....|####|...#|.##.|#...|####|....",
}

def _parse(s):
    rows = s.split('|')
    return np.array([[c == '#' for c in r] for r in rows], bool)

GLYPHS = {k: _parse(v) for k, v in _C.items()}
LOWER = {k: _parse(v) for k, v in _L.items()}

def glyph(ch, lower=False):
    if lower and ch in LOWER: return LOWER[ch]
    if ch in GLYPHS: return GLYPHS[ch]
    if ch.upper() in GLYPHS: return GLYPHS[ch.upper()]
    return GLYPHS['?']

def text_mask(s, spacing=1, lower=False, scale=1, condensed=False):
    gl = [glyph(c, lower) for c in s]
    if condensed:  # drop one interior column from 5-wide glyphs for a narrower face
        gl = [np.delete(g, 2, axis=1) if g.shape[1] == 5 and not np.array_equal(g[:, 1], g[:, 2]) is None else g for g in gl]
    h = 8 if lower else 7
    w = sum(g.shape[1] for g in gl) + spacing * (len(gl) - 1)
    m = np.zeros((h, max(w, 1)), bool)
    x = 0
    for g in gl:
        m[:g.shape[0], x:x + g.shape[1]] = g
        x += g.shape[1] + spacing
    if scale > 1:
        m = np.repeat(np.repeat(m, scale, 0), scale, 1)
    return m

def render_text(s, fill, outline=None, shadow=None, grad=None, lower=False, scale=1, spacing=1, bevel=None, thick_outline=False):
    """Return RGBA float array.  fill: rgb.  grad: (top_rgb, bottom_rgb) vertical gradient.  bevel: highlight rgb on top edge."""
    m = text_mask(s, spacing, lower, scale)
    pad = 2 if thick_outline else 1
    pad += 1 if shadow is not None else 0
    H, W = m.shape[0] + pad * 2, m.shape[1] + pad * 2
    rgb = np.zeros((H, W, 3), np.float32); a = np.zeros((H, W), np.float32)
    M = np.zeros((H, W), bool); M[pad:pad + m.shape[0], pad:pad + m.shape[1]] = m
    def shift(arr, dy, dx):
        o = np.zeros_like(arr)
        ys = slice(max(dy, 0), H + min(dy, 0)); yd = slice(max(-dy, 0), H + min(-dy, 0))
        xs = slice(max(dx, 0), W + min(dx, 0)); xd = slice(max(-dx, 0), W + min(-dx, 0))
        o[ys, xs] = arr[yd, xd]
        return o
    if shadow is not None:
        sm = shift(M, 1, 1) | shift(M, 2, 1) if thick_outline else shift(M, 1, 1)
        if outline is not None:
            om = M.copy()
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): om |= shift(M, dy, dx)
            sm = shift(om, 1, 0) | shift(om, 1, 1)
        rgb[sm] = shadow; a[sm] = 1
    if outline is not None:
        om = np.zeros_like(M)
        nb = ((1, 0), (-1, 0), (0, 1), (0, -1))
        if thick_outline: nb = nb + ((1, 1), (-1, -1), (1, -1), (-1, 1))
        for dy, dx in nb: om |= shift(M, dy, dx)
        rgb[om] = outline; a[om] = 1
    if grad is not None:
        ys = np.nonzero(M.any(1))[0]
        t = np.clip((np.arange(H) - ys.min()) / max(1, ys.max() - ys.min()), 0, 1)[:, None, None]
        col = np.asarray(grad[0], np.float32) * (1 - t) + np.asarray(grad[1], np.float32) * t
        col = np.broadcast_to(col, (H, W, 3))
        rgb[M] = col[M]
    else:
        rgb[M] = fill
    a[M] = 1
    if bevel is not None:
        top = M & ~shift(M, 1, 0)
        rgb[top] = rgb[top] * 0.4 + np.asarray(bevel, np.float32) * 0.6
    return np.dstack([rgb, a * 255])

def text_width(s, spacing=1, lower=False, scale=1):
    return text_mask(s, spacing, lower, scale).shape[1]
