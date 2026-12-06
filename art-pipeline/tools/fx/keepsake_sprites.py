"""The Keepsake reveal sprites (assets/keepsakes/<id>.png), drawn as pixel art in code: about 16 px tall, a dark outline
('o'), lit from the upper left. usage: keepsake_sprites.py <out dir> [preview.png]"""
import sys, os
import numpy as np
from PIL import Image

def hx(h): h = h.lstrip('#'); return [int(h[i:i + 2], 16) for i in range(0, len(h), 2)]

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

# the eight Glimpses the owner placed (6 December 2026)
S2 = {
 'old_bucket': ({'o': '#1e1208', 'w': '#b07a44', 'W': '#7a4e26', 'd': '#4a2e16', 'i': '#8a8a96', 'I': '#4a4a56',
                 'h': '#0a0604', 'q': '#9ad0f0'}, [
  "....IIIIII....",
  "...I......I...",
  "..I........I..",
  ".oiiiiiiiiiIo.",
  ".owwWwwWwwWdo.",
  ".owwWwwWwwWdo.",
  ".oIiiiiiiiIIo.",
  "..owWwhhwWdo..",
  "..owWwhhwWdo..",
  "..owWwwWwWdo..",
  "..oIiiiiiIIo..",
  "...oooooooo...",
  "......q.......",
  "......q......."]),
 'glowing_frog': ({'o': '#0e200e', 'g': '#9ee07a', 'G': '#4a9a48', 'y': '#e4f6b0', 'e': '#0c1a0e', 'w': '#ffffff'}, [
  "..ooo...ooo...",
  ".ogwgo.ogwgo..",
  ".ogego.ogego..",
  "oggggggggggggo",
  "ogGggggggggGgo",
  "oGgyyyyyyyygGo",
  "oGgyyyyyyyygGo",
  ".oGGyyyyyyGGo.",
  "oGGoGGooGGoGGo",
  "ooo.oo..oo.ooo"]),
 'nobles_arm': ({'o': '#1a1612', 's': '#c4c4a8', 'S': '#7e7e66', 'v': '#8a2a4c', 'V': '#4a1428', 'Y': '#ffd24a',
                 'Z': '#fffbd0', 'c': '#f0e8d8'}, [
  "....o....",
  ".o.oso...",
  "oso.so.o.",
  "oso.sooso",
  "osossosso",
  "ossssssSo",
  "osssssSSo",
  ".osYZSSo.",
  ".osssSSo.",
  "..osSSo..",
  "..ossSo..",
  "..ossSo..",
  ".occccco.",
  ".ovvvvVo.",
  "ovvvVvVVo",
  "ovvVvvVVo",
  "oovvvvVoo",
  ".ooooooo."]),
 'gnomes_lucky_hat': ({'o': '#2a0a06', 'r': '#e04a34', 'R': '#9a2418', 'D': '#5a140e', 'c': '#5ad06a', 'C': '#2a8a3a',
                       'b': '#f4ece0', 'B': '#b8ac9c'}, [
  ".....o......",
  "....oro.....",
  "....orRo....",
  "...orrRo....",
  "...orrRRo...",
  "..orrrRRo...",
  "..orrrrRDo..",
  ".orrcrrRRDo.",
  ".orcCcrRRDo.",
  "orrrcrrrRRDo",
  "obbbbbbbbBBo",
  "obbbbbbbBBBo",
  ".oooooooooo."]),
 'lazy_coffee': ({'o': '#16161c', 'm': '#b4b6c0', 'M': '#6c6e78', 'D': '#3c3e48', 'c': '#4a2810', 'C': '#7a4a20',
                  'v': '#e8e0d8a0', 'w': '#ffffff'}, [
  "...v..v.....",
  "..v..v......",
  "...v..v.....",
  ".oooooooo...",
  "omcCcccMo...",
  "omwmmmMDooo.",
  "omwmmmMDo.Mo",
  "ommmmmMDo.Mo",
  "ommmmMMDoooo",
  "ommmmMMDo...",
  ".oDDDDDo....",
  "..ooooo....."]),
 'lock_of_hair': ({'o': '#4a2a08', 'h': '#f0b838', 'H': '#b07818', 'l': '#fff0a0', 'p': '#e04a8a', 'P': '#9a2458'}, [
  "...oo.....",
  "..ohho....",
  "..ohlho...",
  "...ohho...",
  ".opPopPo..",
  ".oppoppo..",
  "..ohhHo...",
  "..ohlhHo..",
  "...ohlHo..",
  "...ohhHo..",
  "..ohhHo...",
  ".ohlHo....",
  ".ohhHo....",
  "..ohhHo...",
  "...ohHo...",
  "....oo...."]),
 'echoed_howling_jar': ({'o': '#141828', 'c': '#a06a40', 'C': '#5e3a22', 'g': '#c8dcff', 'G': '#7a8cc0', 'b': '#e8f4ff',
                         'B': '#9ab8ff', 's': '#5a78d0', 'w': '#ffffff'}, [
  "...oooo...",
  "..occCCo..",
  "..occCCo..",
  "...oggo...",
  "..oggGGo..",
  ".ogbbbbGo.",
  "ogbBssBbGo",
  "ogBswwsBGo",
  "ogBsBBsBGo",
  "ogbBssBbGo",
  "ogbbBBbbGo",
  "ogwbbbbbGo",
  ".oGGGGGGo.",
  "..oooooo.."]),
 'frosty_fish': ({'o': '#101828', 'b': '#c8e0f0', 'B': '#6a8cb0', 't': '#9ab8d8', 'e': '#101828', 'w': '#ffffff',
                  'f': '#eaf6ff'}, [
  "....ooooo.......",
  "..oowbfbbBoo..oo",
  ".obwebbbfbbBoto.",
  "obbbbbbbbbbBBtto",
  "obbfbbbbbfbBBtto",
  ".oBBBBBBBBBBotto",
  "..ooBBBBBBoo.oto",
  "....oooooo....oo"]),
}


def render(pal, rows):
    H, W = len(rows), max(len(r) for r in rows)
    a = np.zeros((H, W, 4), np.uint8)
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.': v = hx(pal[ch]); a[j, i, :3] = v[:3]; a[j, i, 3] = v[3] if len(v) > 3 else 255
    return a

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); tiles = []
    SET = S2 if os.environ.get('NI_KEEPSAKES') == 'owner' else S
    for k, (pal, rows) in SET.items():
        a = render(pal, rows); Image.fromarray(a).save(f'{out}/{k}.png'); print(k, a.shape[1], 'x', a.shape[0])
        t = np.zeros((20, 20, 4), np.uint8); t[..., :3] = (40, 28, 30); t[..., 3] = 255
        y, x = (20 - a.shape[0]) // 2, (20 - a.shape[1]) // 2
        m = a[..., 3] > 0; t[y:y + a.shape[0], x:x + a.shape[1]][m] = a[m]; tiles.append(t)
    if len(sys.argv) > 2:
        Image.fromarray(np.kron(np.hstack(tiles), np.ones((10, 10, 1), np.uint8))).save(sys.argv[2])
