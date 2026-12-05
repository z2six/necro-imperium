"""The Keepsake reveal sprites (assets/keepsakes/<id>.png), drawn as pixel art in code: about 16 px tall, a dark outline
('o'), lit from the upper left. usage: keepsake_sprites.py <out dir> [preview.png]"""
import sys, os
import numpy as np
from PIL import Image

def hx(h): h = h.lstrip('#'); return [int(h[i:i + 2], 16) for i in (0, 2, 4)]

S = {
 'corn_dolly': ({'o': '#2a160a', 'y': '#e8c060', 'Y': '#b88a3c', 'd': '#6e4a1e', 'q': '#c8341e', 'Q': '#7a1a10'}, [
  "....oooo....",
  "...oyyYYo...",
  "...oyyYdo...",
  "...oYyYdo...",
  "....oYdo....",
  ".oooqqQQooo.",
  "oyyYoqQoYYdo",
  ".oood..oooo.",
  "...oyYdo....",
  "...oyYYdo...",
  "..oyyYYdo...",
  "..oyYyYddo..",
  ".oyyYyYYdo..",
  ".oyYyYyYddo.",
  "oyYoyYoYdYdo",
  "ooo.ooo.oooo"]),
 'witch_bottle': ({'o': '#0c1a0e', 'c': '#a8744a', 'C': '#5e3a20', 'g': '#9ae890', 'G': '#4aa050', 'h': '#2e6a34',
                   'w': '#e8ffe0', 'b': '#1e4a24'}, [
  "....oooo....",
  "....occo....",
  "....oCCo....",
  "....oggo....",
  "....ogGo....",
  "...ooGGoo...",
  "..oggGGGho..",
  ".owgGGGGhho.",
  ".ogwGbGGGho.",
  ".ogGGGGbGho.",
  ".oGGbGGGhho.",
  ".oGGGGGhhho.",
  ".ohGGGhhhbo.",
  "..ohhhhhbo..",
  "...oooooo..."]),
 'kettle_helm': ({'o': '#14151a', 'w': '#eef0f6', 'i': '#b0b4c0', 'I': '#6c707c', 'd': '#3a3c46', 'r': '#7a3c28'}, [
  ".....oooooo.....",
  "....owwiiiIo....",
  "...owwiiiiIIo...",
  "..owiiiiiiIIdo..",
  "..owiiiiiiIIdo..",
  "..oiiiiiiIIIdo..",
  "..oiiiiiIIIddo..",
  "..oIrIIrIIrddo..",
  "ooooooooooooooo.",
  "owwiiiiiiIIIIddo",
  ".ooIIIIIIIddddo.",
  "...oooooooooo..."]),
 'copper_ladle': ({'o': '#2a1208', 'w': '#ffd8a8', 'c': '#e8945a', 'C': '#a85a2c', 'd': '#6a3418', 'k': '#3a2418'}, [
  "..........ooo..",
  ".........owco..",
  "........occdo..",
  ".......occdo...",
  "......occdo....",
  ".....occdo.....",
  "....occdo......",
  "...ocCdo.......",
  ".oooCdooo......",
  "owwccccCdo.....",
  "owcccccCdo.....",
  "occcccCCdo.....",
  ".oCCCCCddo.....",
  "..odddddo......",
  "...ooooo......."]),
}

def render(pal, rows):
    H, W = len(rows), max(len(r) for r in rows)
    a = np.zeros((H, W, 4), np.uint8)
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.': a[j, i, :3] = hx(pal[ch]); a[j, i, 3] = 255
    return a

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); tiles = []
    for k, (pal, rows) in S.items():
        a = render(pal, rows); Image.fromarray(a).save(f'{out}/{k}.png'); print(k, a.shape[1], 'x', a.shape[0])
        t = np.zeros((20, 20, 4), np.uint8); t[..., :3] = (40, 28, 30); t[..., 3] = 255
        y, x = (20 - a.shape[0]) // 2, (20 - a.shape[1]) // 2
        m = a[..., 3] > 0; t[y:y + a.shape[0], x:x + a.shape[1]][m] = a[m]; tiles.append(t)
    if len(sys.argv) > 2:
        Image.fromarray(np.kron(np.hstack(tiles), np.ones((10, 10, 1), np.uint8))).save(sys.argv[2])
