"""The Ashen Hamlet's and Greywall's Glimpses (MGDD 18b), built with glimpse_kit.
usage: glimpses_ag.py <stages dir with ashen/ and greywall/ backdrops> <out dir> [preview dir]
  writes <out>/<stage>/ (glimpse json, strips, keepsake) per Glimpse; previews: a GIF and a frame sheet of each."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glimpse_kit as GK

def mirror(rows): return [r[::-1] for r in rows]

# ------------------------------------------------------------------ the child at the farmhouse window (bg_ash)
CHILD_F = ["..kk..", ".kkkk.", "kkkkkk", "kkkkkk", "kkkkkk", ".kkkk.", "..kk..", ".kkkk.", "kkkkkk", "kkkkkk", "kkkkkk"]
CHILD_L = ["..kk..", ".kkkk.", "kkkkk.", "kkkkk.", "kkkkkk", ".kkkk.", "..kk..", ".kkkk.", "kkkkkk", "kkkkkk", "kkkkkk"]
CHILD_S = ["..kk..", ".kkkk.", "kkkkkk", "kEkkEk", "kkkkkk", ".kkkk.", "k.kk.k", "kkkkkk", ".kkkk.", ".kkkk.", ".kkkk."]
DOLLY = {'held': [".y.", "yYy", ".q.", "yYy", "y.y"],
         't1': ["y...", ".Yy.", ".qY.", "..yy"], 't2': ["..yy", ".Yq.", ".yY.", "y..."],
         'lie': ["yYqYy", ".y.y."]}
FARM = dict(
    stage='bg_ash', keepsake='corn_dolly', opening=(681, 296, 691, 308), lit=150, canvas=(670, 280, 705, 330),
    dark='#24140e', pal={'y': '#b88a3c', 'Y': '#6e4a1e', 'q': '#b02a1c'},
    anchor=(683, 297), hold=(2, 6), lean=2, rise=7, bang=(1, -9),
    poses={'front': CHILD_F, 'left': CHILD_L, 'right': mirror(CHILD_L), 'startle': CHILD_S, 'down': CHILD_F},
    items=DOLLY, fall=[(686, 309, 't1'), (687, 313, 't2'), (688, 317, 't1'), (688, 321, 'lie')],
    hit_box=[679, 293, 14, 18],
    note='The Glimpse at the farmhouse window, visuals only. A child rises into the lit window, holding a corn dolly, '
         'looks left and right and ducks away. A click on a clickable frame of peek jumps to startle frame 0: a "!" pops '
         'over the child, the dolly falls from the sill into the yard below (lands on frame 5), and the child ducks out '
         'of sight. Hold startle\'s last frame (or draw keepsake at its x, y) until the keepsake is collected. Formats as '
         'bg_frost.glimpse.json (MADD 2.7).')

# ------------------------------------------------------------------ the apprentice at Mother Mire's window (bg_ash_1)
HOOD_F = [".kkk.", "kkkkk", "kkkkk", "kkkkk", ".kkk.", "kkkkk", "kkkkk", "kkkkk"]
HOOD_L = [".kkk.", "kkkkk", "kkkk.", "kkkk.", ".kkk.", "kkkkk", "kkkkk", "kkkkk"]
HOOD_S = [".kkk.", "kkkkk", "kEkEk", "kkkkk", ".kkk.", "kkkkk", "kkkkk", "kkkkk"]
BOTTLE = {'held': [".c.", "gGg", "gGg", ".g."], 't1': ["c..", ".gG", ".Gg"], 't2': ["gG.", "Gg.", "..c"],
          'lie': ["cgGg", ".gg."]}
BOG = dict(
    stage='bg_ash_1', keepsake='witch_bottle', opening=(635, 281, 643, 290), lit=110, canvas=(625, 268, 660, 310),
    dark='#0e1610', pal={'g': '#7ad070', 'G': '#2e7a3a', 'c': '#8a5a3a'}, emit='g',
    anchor=(637, 282), hold=(1, 4), lean=1, rise=6, bang=(1, -9),
    poses={'front': HOOD_F, 'left': HOOD_L, 'right': mirror(HOOD_L), 'startle': HOOD_S, 'down': HOOD_F},
    items=BOTTLE, fall=[(640, 291, 't1'), (641, 294, 't2'), (642, 297, 't1'), (642, 300, 'lie')],
    hit_box=[633, 278, 12, 14],
    note='The Glimpse at Mother Mire\'s hut window, visuals only. Her hooded apprentice rises into the green-gold window '
         'with a glowing bottle of brew, looks left and right and ducks away. On a click: a "!", the bottle slips and drops '
         'off the stilts into the reeds (lands on frame 5; it keeps glowing faintly, em), and the apprentice ducks out of '
         'sight. Hold startle\'s last frame (or draw keepsake) until collected. Formats as bg_frost.glimpse.json.')

# ------------------------------------------------------------------ the sentry in the wall passage (bg_eclipse_1)
SEN_F = ["..kkk..", "..kkk..", "..kkk..", "...k...", ".kkkkk.", "kkkkkkk", "kkkkkkk", "kkkkkkk", ".kkkkk.", ".kkkkk.",
         ".kk.kk.", ".kk.kk.", ".kk.kk.", ".kk.kk."]
SEN_L = [".kkk...", ".kkkk..", "..kkk..", "...k...", ".kkkkk.", "kkkkkkk", "kkkkkkk", "kkkkkkk", ".kkkkk.", ".kkkkk.",
         ".kk.kk.", ".kk.kk.", ".kk.kk.", ".kk.kk."]
SEN_S = ["..kkk..", "..kEk..", "..kkk..", "k..k..k", "kkkkkkk", ".kkkkk.", ".kkkkk.", ".kkkkk.", ".kkkkk.", ".kkkkk.",
         ".kk.kk.", ".kk.kk.", ".kk.kk.", ".kk.kk."]
HELM = {'held': [".IiwI.", "IiiiiiI"[:6]], 't1': [".wi", "iiI", "Ii."], 't2': ["Ii.", "iiI", ".wI"],
        'lie': ["IiiiI", ".iwi."]}
HELM['held'] = ["..iwi..", "IIiiiII"]
TRENCH = dict(
    stage='bg_eclipse_1', keepsake='kettle_helm', opening=(547, 222, 563, 252), lit=140, canvas=(530, 215, 580, 300),
    dark='#1a0e0c', pal={'i': '#9a9ca6', 'I': '#4c4e58', 'w': '#d8dce6'},
    anchor=(552, 238), hold=(0, -2), lean=0, rise=14, bang=(2, -11),
    poses={'front': SEN_F, 'left': SEN_L, 'right': mirror(SEN_L), 'startle': SEN_S, 'down': SEN_F},
    items=HELM, fall=[(553, 247, 't1'), (552, 253, 't2'), (551, 259, 't1'), (550, 265, 't2'), (550, 271, 't1'),
                      (549, 277, 't2'), (548, 283, 't1'), (547, 289, 'lie')],
    look=[('left', -1, 6), ('front', 0, 3), ('right', 1, 6), ('front', 0, 4)],
    hit_box=[546, 232, 16, 20],
    note='The Glimpse in the wall passage at the top of the stair, visuals only. A sentry steps up into the lit doorway, '
         'looks left and right and steps back down. On a click: a "!", his kettle helm flies off and tumbles down the '
         'whole stair, clanging step by step (lands on frame 9), and he ducks back into the passage. Hold startle\'s last '
         'frame (or draw keepsake) until collected. Formats as bg_frost.glimpse.json.')

# ------------------------------------------------------------------ the cook at the keep window (bg_eclipse_2)
COOK_F = ["..rrr..", ".kkkkk.", ".kkkkk.", "..kkk..", "..kkk..", ".kkkkk.", "kkkkkkk", "kkkkkkk", "kkkkkkk", "kkkkkkk"]
COOK_L = ["..rrr..", ".kkkkk.", "kkkkk..", ".kkkk..", "..kkk..", ".kkkkk.", "kkkkkkk", "kkkkkkk", "kkkkkkk", "kkkkkkk"]
COOK_S = ["..rrr..", ".kkkkk.", ".kEkEk.", "..kkk..", "k.kkk.k", "kkkkkkk", ".kkkkk.", ".kkkkk.", ".kkkkk.", ".kkkkk."]
LADLE = {'held': [".c", ".c", ".c", "cC", "CC"], 't1': ["c...", ".c..", "..cC", "..CC"], 't2': ["CC..", "Cc..", "..c.", "...c"],
         'lie': ["CC....", "CCcccc"]}
KEEP = dict(
    stage='bg_eclipse_2', keepsake='copper_ladle', opening=(515, 126, 526, 152), lit=150, canvas=(500, 110, 545, 262),
    dark='#1e100c', pal={'c': '#f4b070', 'C': '#4a2210'},
    anchor=(517, 136), hold=(5, 7), lean=1, rise=12, bang=(2, -10),
    poses={'front': COOK_F, 'left': COOK_L, 'right': mirror(COOK_L), 'startle': COOK_S, 'down': COOK_F},
    items=LADLE, fall=[(522, 153, 't1'), (522, 162, 't2'), (521, 175, 't1'), (521, 191, 't2'), (520, 209, 't1'),
                       (520, 227, 't2'), (519, 243, 't1'), (518, 250, 'lie')],
    hit_box=[513, 124, 15, 30],
    note='The Glimpse at a keep window above the great door, visuals only. A cook in a kerchief leans into the lit window '
         'with a copper ladle, looks left and right over the court and withdraws. On a click: a "!", the ladle slips and '
         'falls the whole height of the keep, landing on the stair before the door (frame 9), and the cook ducks away. '
         'Hold startle\'s last frame (or draw keepsake) until collected. Formats as bg_frost.glimpse.json.')

if __name__ == '__main__':
    src, out = sys.argv[1], sys.argv[2]; prev = sys.argv[3] if len(sys.argv) > 3 else None
    for spec, sub in ((FARM, 'ashen'), (BOG, 'ashen'), (TRENCH, 'greywall'), (KEEP, 'greywall')):
        st = spec['stage']
        g = GK.Glimpse(f'{src}/{sub}/{st}.png', f'{src}/{sub}/{st}_e.png', spec)
        peek, click, stl = g.write(f'{out}/{st}', st)
        print(st, 'peek', len(peek), 'clickable', len(click), 'startle', len(stl))
        if prev:
            os.makedirs(prev, exist_ok=True)
            GK.sheet(peek[::2] + stl, f'{prev}/{st}_glimpse_sheet.png', k=5, cols=10)
            GK.gif(peek + [peek[len(peek) // 2]] * 3 + stl, f'{prev}/{st}_glimpse.gif', k=5, extra_hold=10)
