"""The game's emissive map (bg_*_e.png): the light-emitting pixels only, in their palette colours, black elsewhere.
The game adds it at 35% and feeds it to its bloom, so windows, torches and the moon glow in-engine."""
import numpy as np
from pixel.convert import lum

def emissive_map(art, D, gain=1.0, moon=0.35):
    em = (lum(D['emit']) > 0.05)
    out = np.zeros_like(art)
    out[em] = art[em] * gain
    m = D['mat'] == 20
    out[m] = art[m] * moon
    return out
