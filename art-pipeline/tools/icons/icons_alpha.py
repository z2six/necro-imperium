"""New 16x16 interface icons for the alpha systems (enemy traits, catacomb doors, Tomb Key, Exhumation Writ,
Death Warrant, Sudden Overtake, champion capture), drawn as pixel art in code like the Keepsake sprites:
character maps of 2-3 tones per material, lit from the upper left, with a 1 px dark outline added round the
silhouette (as on the old atlas icons). The doors share one stone arch so they read as a set.
usage: icons_alpha.py <out dir> [preview.png]"""
import sys, os
import numpy as np
from PIL import Image


def hx(h):
    h = h.lstrip('#'); return [int(h[i:i + 2], 16) for i in range(0, len(h), 2)]


def grid(rows, pal, size=16):
    """rows: list of strings (any width up to size-2); '.' is empty. Centred in a size x size tile."""
    H, W = len(rows), max(len(r) for r in rows)
    assert H <= size - 2 and W <= size - 2, (H, W)
    a = np.zeros((size, size, 4), np.uint8)
    y0, x0 = (size - H) // 2, (size - W) // 2
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch in '. ': continue
            v = hx(pal[ch]); a[y0 + j, x0 + i, :3] = v[:3]; a[y0 + j, x0 + i, 3] = v[3] if len(v) > 3 else 255
    return a


def outline(a, col):
    m = a[..., 3] > 0
    n = np.zeros_like(m)
    n[1:] |= m[:-1]; n[:-1] |= m[1:]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]
    o = n & ~m
    a = a.copy(); a[o, :3] = hx(col)[:3]; a[o, 3] = 255
    return a


# ------------------------------------------------------------------ enemy traits
TRAITS = {
 # plate cuirass with a centre ridge and a fauld; cold steel
 'trait_armored': ('#121318', {'w': '#eef1f6', 'i': '#a9afbd', 'I': '#6d7383', 'd': '#3f4351', 'g': '#d6a04c', 'b': '#6a4228'}, [
  "ii........Id",
  "wiii....IIId",
  "wiiiwiiIIIdd",
  ".wiiwiiIIId.",
  ".wiiwiiIIId.",
  ".iiiwiIIIdd.",
  ".giiwiIIIdg.",
  "..iiwiIIdd..",
  "..dddddddd..",
  "..iiiiIIId..",
  "..dddddddd..",
  "...iiiIId...",
  "...dddddd..."]),
 # a winged boot, toe to the right
 'trait_swift': ('#140c08', {'w': '#f2f4f8', 'W': '#b4bccb', 'V': '#7c8496', 'b': '#9a6438', 'B': '#62402a', 'd': '#3a2414',
                             's': '#241610', 'h': '#c89a5a'}, [
  "ww......bbB...",
  "wWWw....bbB...",
  ".wWWWw..bbB...",
  "ww.VWWVVbbB...",
  "wWWw..VVbbB...",
  ".wWWWVVhhhh...",
  "...VVV.bbbB...",
  ".......bbbB...",
  ".......bbbbB..",
  ".......bbbbbBB",
  ".......bbbbbbd",
  ".......sssssss"]),
 # the Dawn church's holy sign: a gold sun round a white core
 'trait_warded': ('#2a1a06', {'Y': '#ffe070', 'y': '#e0a634', 'd': '#9a6418', 'w': '#fffdf0', 'W': '#f6e6a8'}, [
  "......Y......",
  ".Y....Y....y.",
  "..Y..YYy..y..",
  "...YYwwWyy...",
  "...YwwwWWy...",
  "..YwwwWWWyy..",
  "YYYwwWWWWydyd",
  "..YwWWWWyyd..",
  "...yWWWyyd...",
  "...yyyyydd...",
  "..y..yyd..d..",
  ".y....y....d.",
  "......d......"]),
 # a crowd: two heads behind, one in front, cheap russet cloth
 'trait_swarming': ('#1a0c08', {'u': '#c8b48a', 'U': '#8c7a5a', 'b': '#7a8088', 'B': '#4e545c', 'r': '#b4522e', 'R': '#76301a', 's': '#e2aa82', 'S': '#a8704c', 'h': '#6a4426', 'H': '#40280f', 'e': '#1a0e08',
                                'c': '#a84a2a', 'C': '#6e2c18', 'k': '#c8a050', 'K': '#8a6a30'}, [
  ".hh........cc.",
  "hhhH......cccC",
  "sese..kk..sese",
  "sssS.kkkK.sssS",
  "uuUkkkkkkkKbbB",
  "uuUUsesseSbbBB",
  "uuUUssssSSbbBB",
  "uuUU.sSSS.bbBB",
  "uuUrrrrrrRRbBB",
  "uUrrrrrrrRRRBB",
  "uUrrrrrrRRRRBB",
  "UUrrrrrrRRRRBB"]),
}

# ------------------------------------------------------------------ catacomb doors: one stone arch, five fillings
STONE = {'g': '#9a9486', 'G': '#6a655b', 'k': '#3c3834', 'm': '#b8b2a2'}
ARCH = [
 "....mmmmgg....",
 "..mmmgggggGG..",
 ".mmg......GGk.",
 ".mg........Gk.",
 "mg..........Gk",
 "mg..........Gk",
 "mg..........Gk",
 "mg..........Gk",
 "gg..........Gk",
 "gg..........Gk",
 "gG..........Gk",
 "gG..........Gk",
 "kkkkkkkkkkkkkk",
 "gggggGGGGGGkkk"]
# interior cells (the dots inside the ring) are filled by each door's own map, same shape as ARCH
DOORS = {
 'door_chamber': ({'w': '#9a6438', 'W': '#6e4628', 'd': '#3e2614', 'i': '#8a8e98', 'I': '#4a4e58'}, [
  "..............",
  "..............",
  "...wwWwwWd....",
  "..wwwWwwWWd...",
  "..wwwWwwWWd...",
  "..iiiiiiiiI...",
  "..wwwWwiIwd...",
  "..wwwWwIiwd...",
  "..wwwWwwWWd...",
  "..iiiiiiiiI...",
  "..wwwWwwWWd...",
  "..wwWWwwWWd...",
  "..............",
  ".............."]),
 'door_shrine': ({'n': '#1c1a22', 'N': '#2c2834', 'c': '#a8fff0', 'C': '#3ec8b0', 'w': '#ffffff', 'b': '#e8e0cc', 'B': '#a89c84',
                  'q': '#4a7c78'}, [
  "..............",
  "..............",
  "...NNNcNNn....",
  "..NNNNccNnn...",
  "..NNNcwcCnn...",
  "..NNNcwwCnn...",
  "..NNNcwcCnn...",
  "..NNNNCCNnn...",
  "..NNNNbBNnn...",
  "..qNNNbBNnq...",
  "..qqbbbbBBq...",
  "..BBBBBBBBB...",
  "..............",
  ".............."]),
 'door_vault': ({'i': '#8e929c', 'I': '#5a5e68', 'd': '#34363e', 'c': '#c4c8d0', 'r': '#d8402c', 'R': '#8a1e14'}, [
  "..............",
  "..............",
  "...ciiiiiId...",
  "..cciiiiIIdd..",
  "..cIciiiIcId..",
  "..iiIciIcIId..",
  "..iiiIrrRIId..",
  "..iiirrrRRId..",
  "..iiiIRRRIId..",
  "..iiIcIIcIId..",
  "..icIIIIIcId..",
  "..cIIIIIIIcd..",
  "..............",
  ".............."]),
 'door_spell': ({'s': '#4e4a58', 'S': '#36323e', 'v': '#e0b8ff', 'V': '#9a58e8', 'u': '#5a2a9a'}, [
  "..............",
  "..............",
  "...ssssssS....",
  "..ssssssSSS...",
  "..sssVVVSSS...",
  "..ssVsvsVSS...",
  "..sVsvvvsVS...",
  "..sVvvVvvVS...",
  "..sVsvvvsVS...",
  "..ssVsvsVSS...",
  "..sssVVVSSS...",
  "..ssSSSSSSS...",
  "..............",
  ".............."]),
 'door_tomb': ({'s': '#4a4640', 'S': '#2e2c28', 'b': '#e8e0c8', 'B': '#a89e84', 'e': '#141418', 'c': '#8af8e8'}, [
  "..............",
  "..............",
  "...ssssssS....",
  "..ssbbbbBSS...",
  "..sbbbbbbBS...",
  "..sbecbecBS...",
  "..sbbbebbBS...",
  "..ssbBBBBSS...",
  "..ssbsBsBSS...",
  "..sSSSSSSSS...",
  "..sBsBsBsBS...",
  "..sSSSSSSSS...",
  "..............",
  ".............."]),
}

# ------------------------------------------------------------------ items
ITEMS = {
 # an old iron Tomb Key, a skull for its bow with a soul-cyan eye, bit at the bottom right
 'tomb_key': ('#0e1014', {'b': '#ece4cc', 'B': '#aca084', 'D': '#6e6450', 'e': '#141418', 'c': '#9afcec',
                          'i': '#a4a8b4', 'I': '#646874', 'd': '#3a3c46'}, [
  ".bbbB.........",
  "bbbbBB........",
  "becbeB........",
  "bbbbBD........",
  ".BbBDi........",
  "..D.iiI.......",
  ".....iiI......",
  "......iiI.....",
  ".......iiI....",
  "........iiI...",
  ".........iiI..",
  "........I.iiI.",
  ".......IiI.iId",
  "........I..Id."]),
 # the Exhumation Writ: a parchment with a black ribbon and the red seal of the crypt
 'exhumation_writ': ('#1e1408', {'p': '#f0e0b8', 'P': '#c8b088', 'D': '#8a7050', 't': '#6a5a48', 'r': '#d8402c',
                                 'R': '#8a1e14', 'k': '#2a2430'}, [
  "pppppppppPP...",
  "PppppppppPPD..",
  ".pptttttpPD...",
  ".pppppppPPD...",
  ".ptttttpPPD...",
  ".pppppppPPD...",
  ".ptttpppPPD...",
  ".ppppkkpPPD...",
  ".pppkrrkPPD...",
  "pppprrRRPPPD..",
  "PPPPrRRRPPDD..",
  "....kRRk......",
  "....k..k......",
  "...k....k....."]),
 # the Death Warrant: a notice with a hero's head crossed out in red, nailed up with a dagger
 'death_warrant': ('#1a1008', {'p': '#eedcb2', 'P': '#c4aa80', 'D': '#8a6e4c', 'h': '#3a2e28', 'r': '#e0442e', 'R': '#9a2218',
                               'i': '#d8dce4', 'I': '#8a8e9a', 'y': '#e0b050', 'Y': '#9a6a24'}, [
  "......y.......",
  ".....yYY......",
  "..ppppiIpppD..",
  "..prppiIpprD..",
  "..pprhhhhrpD..",
  "..ppprhhrppD..",
  "..ppphrrhppD..",
  "..pppprrpppD..",
  "..phhrhhrhhD..",
  "..phrhhhhrhD..",
  "..prpppppprD..",
  "..pDDDDDDppD..",
  "..ppppppppPD..",
  "...DDDDDDDDD.."]),
 # Sudden Overtake: a wandering hero's banner planted in conquered ground
 'sudden_overtake': ('#100c14', {'w': '#d8dce6', 'W': '#9aa0ae', 'b': '#3e5ab8', 'B': '#28388a', 'y': '#ffd24a', 'Y': '#c8901c',
                                 'g': '#5a4a38', 'G': '#3a2e22'}, [
  ".y............",
  ".W............",
  ".WbbbbbbbB....",
  ".WbbbybbBB....",
  ".WbbyyyBBB....",
  ".WbbbyBBBB....",
  ".WbbBBBBBB....",
  ".WbbBBBBB.....",
  ".WbBBBB.......",
  ".WbB..........",
  ".W............",
  ".W............",
  "gWgg..........",
  "ggGGG........."]),
 # champion capture: a raised champion's great helm, soul light in its eye slit, a broken chain
 'champion_capture': ('#0c0e12', {'w': '#e4e8f0', 'i': '#a0a6b4', 'I': '#646a7a', 'd': '#383c48', 'c': '#a8fff4', 'C': '#3cc8b4',
                                  'y': '#e0a840', 'Y': '#9a6a20'}, [
  "..y.y.Y.Y.....",
  "..yyyyYYY.....",
  ".wwiiwiiIId.c.",
  ".wiiiwiiIIdc..",
  ".wiiiwiIIId.c.",
  ".dcCCCCCCdd...",
  ".wiiiwiiIId...",
  ".wiiiwiiIdd...",
  ".wiiiwiIIdd...",
  ".iiiiwiIIdd...",
  "..ddddddddd..."]),
}


def build():
    out = {}
    for k, (oc, pal, rows) in TRAITS.items(): out[k] = outline(grid(rows, pal), oc)
    for k, (pal, rows) in DOORS.items():
        merged = []
        for ra, rd in zip(ARCH, rows):
            merged.append(''.join(d if (a == '.' and d != '.') else a for a, d in zip(ra, rd)))
        out[k] = outline(grid(merged, {**STONE, **pal}), '#121014')
    for k, (oc, pal, rows) in ITEMS.items(): out[k] = outline(grid(rows, pal), oc)
    return out


if __name__ == '__main__':
    od = sys.argv[1]; os.makedirs(od, exist_ok=True)
    icons = build(); tiles = []
    for k, a in icons.items():
        Image.fromarray(a).save(f'{od}/i_{k}.png')
        t = np.zeros((20, 20, 4), np.uint8); t[..., :3] = (36, 36, 44); t[..., 3] = 255
        m = a[..., 3] > 0; t[2:18, 2:18][m] = a[m]; tiles.append(t)
    if len(sys.argv) > 2:
        row = [np.hstack(tiles[i:i + 7]) for i in range(0, len(tiles), 7)]
        w = max(r.shape[1] for r in row); row = [np.pad(r, ((0, 0), (0, w - r.shape[1]), (0, 0))) for r in row]
        Image.fromarray(np.kron(np.vstack(row), np.ones((8, 8, 1), np.uint8))).save(sys.argv[2])
