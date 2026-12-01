"""Soul fire drawn the way hand-animated pixel flames are: redrawn every frame, not bent.

What a sprite study of hand-drawn pixel fire showed (see the Duelyst study): the flame's tongues are born at the hot
base, rise, thin to a point, cool to a darker colour as they climb, then break off and float up as a shrinking piece
before they burn out; a few embers drift up above. The whole mass swells and sinks a little. Nothing in it keeps its
shape from frame to frame, and nothing sways sideways: it all goes up. Measured per frame, such a flame moves about
1 px up and 0 px sideways (ours used to sway 1.4 px sideways and hardly rise, which read as hair).

fire_tones() gives, for every canvas pixel near the flame, which tone of the ramp it takes this frame (0: none).
The loop is seamless: every tongue and ember repeats a whole number of times per animation loop (t: 0 to 1)."""
import math
import numpy as np


def tongues(seed, n, w):
    """the flame's tongues: (where across the base, how tall, how many times a loop, phase, how wide)"""
    rng = np.random.default_rng(seed); out = []
    for j in range(n):
        x0 = (j / max(1, n - 1) - 0.5) * 1.5 + rng.normal(0, 0.12)            # spread across the base
        mid = 1 - min(1.0, abs(x0) / 0.85)                                    # the middle ones the tallest
        L = 0.55 + 0.45 * mid + rng.normal(0, 0.06)
        k = 1 if j % 3 != 2 else 2                                            # a few small quick ones
        out.append((x0 * w * 0.85, L * (0.75 if k == 2 else 1.0), k, (j * 0.37 + rng.random() * 0.2) % 1.0, w * (0.48 + 0.34 * mid)))
    return out


def fire_heat(AL, LAT, t, w, h, seed=0, body=0.35, n=6, embers=4):
    """the heat of the flame at local points (AL: distance up the flame from its base, LAT: across it)"""
    br = 1 + 0.1 * math.sin(2 * math.pi * t + seed)                          # the whole fire swelling and sinking a little
    temp = lambda al: np.clip(1 - al / (h * 1.05), 0.15, 1.0)                # cooler (darker) as it climbs
    hb = max(1.0, h * body * br)                                             # the steady body: a rounded seat tapering up
    hw = np.where(AL >= 0, w * np.clip(1 - np.clip(AL / hb, 0, 1) ** 1.8, 0, 1) ** 0.75,          # round shoulders, then a point
                  w * np.sqrt(np.clip(1 - (AL / (0.7 * w + 0.5)) ** 2, 0, 1)))                    # a rounded bottom
    d = np.abs(LAT) / np.maximum(hw, 0.3)
    heat = (d < 1) * (0.74 + 0.16 * np.clip(1 - d, 0, 1)) * (hw > 0.25) * temp(np.maximum(AL, 0))
    for x0, L, k, ph, w0 in tongues(seed, n, w):
        a = (t * k + ph) % 1.0; Lh = h * L * br
        q = max(0.0, (a - 0.55) / 0.45)                                      # past 0.55 of its life it has broken off
        top = Lh * (0.35 + 0.65 * min(1.0, a / 0.55)) + Lh * 0.45 * q
        bot = -0.3 * w if q == 0 else Lh * 0.85 * q
        ww = w0 * (1 - 0.6 * q); xc = x0 + 0.15 * w * (a - 0.5) * (1 if x0 >= 0 else -1)
        span = np.clip((top - AL) / max(0.5, top - bot), 0, 1)                # tapering to a point at its top
        inside = (AL <= top) & (AL >= bot)
        d = np.abs(LAT - xc) / np.maximum(ww * span, 0.35)                     # a solid tongue, a little hotter down its middle
        ht = (d < 1) * (0.8 + 0.2 * np.clip(1 - d, 0, 1)) * inside
        heat = np.maximum(heat, np.minimum(0.88, ht * temp(np.maximum(AL, 0)) * (1.0 - 0.2 * a if q == 0 else 0.6)))
    return heat


def fire_tones(cw, ch, p0, w, h, t, lean=0.0, seed=0, tones=(1, 5), body=0.35, n=6, embers=4):
    """the tone grid (cw x ch, 0 for none) of a flame whose base sits at canvas point p0, rising straight up (lean: tilt,
    negative leans back, toward -x)"""
    out = np.zeros((ch, cw), np.int8)
    if h < 0.8 or w < 0.3: return out
    R = int(h * 1.5 + w * 2 + 6); x0, y0 = int(p0[0]) - R, int(p0[1]) - R
    xs, ys = np.arange(max(0, x0), min(cw, x0 + 2 * R)), np.arange(max(0, y0), min(ch, y0 + 2 * R))
    if not len(xs) or not len(ys): return out
    X, Y = np.meshgrid(xs + 0.5, ys + 0.5); dx, dy = X - p0[0], Y - p0[1]
    s, c = math.sin(lean), math.cos(lean)
    AL = dx * s - dy * c; LAT = dx * c + dy * s
    heat = fire_heat(AL, LAT, t, w, h, seed, body, n, embers)
    t0, t1 = tones; nl = t1 - t0 + 1; th = [0.1, 0.25, 0.45, 0.7, 0.92][-nl:]
    tn = np.zeros(heat.shape, np.int8)
    for j, v in enumerate(th): tn[heat > v] = t0 + j
    out[np.ix_(ys, xs)] = tn
    rng = np.random.default_rng(seed + 7)                                    # embers drifting up off it, cooling
    for j in range(embers):
        a = (t + j / max(1, embers) + rng.random() * 0.1) % 1.0
        if a > 0.85: continue
        al = h * (0.55 + 0.65 * a); lat = (rng.random() - 0.5) * 1.6 * w + 0.6 * math.sin(2 * math.pi * (a + j * 0.3))
        ex, ey = p0[0] + al * s + lat * c, p0[1] - al * c + lat * s
        X0, Y0 = int(math.floor(ex)), int(math.floor(ey))
        if 0 <= X0 < cw and 0 <= Y0 < ch and out[Y0, X0] == 0: out[Y0, X0] = t0 + (1 if a < 0.4 and nl > 1 else 0)
    return out
