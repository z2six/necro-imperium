"""Builds the review batch of Greywall's base designs: two options for each of the 7 human enemies and 2 bosses.
Only the designs: no scene or line-up image (the owner asked for none).
usage: batch_grey_base.py <batch name> <design dir> <out dir>"""
import sys, os, json, shutil
from PIL import Image

NAME, D, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
U = dict(
    xbow=('Greywall Arbalester', 'heavy crossbow from behind the stakes (Greywall regular)',
          dict(A='aiming a steel-prodded arbalest, sallet with the visor down, crimson brigandine', B='reloading behind a stake: foot in the stirrup, cranking the cranequin')),
    initiate=('Knight Initiate', 'young, armored, eager (Greywall regular)',
              dict(A='bareheaded and red-haired, helm at his hip, sword raised, a heater shield with the grey tower', B='charging behind a hound-snouted visor with a crimson plume, sword levelled over his shield')),
    pikeman=('Pavise Pikeman', 'armored; a wall of wood and a long point, reach (Greywall regular)',
             dict(A='crouched behind a tall standing pavise, pike levelled over its top', B='on the march, pike sloped and the pavise slung on his back')),
    heavy=('Heavy Footman', 'armored: greatsword, full plate, slow (Greywall regular)',
           dict(A='hulking in blackened plate and a barbute, greatsword held low across', B='sallet and bevor, a flamberge sloped over his shoulder, slashed crimson doublet')),
    templar=('Templar Novice', 'warded: consecrated steel built to unmake the dead (Greywall regular)',
             dict(A='flat-topped helm, white surcoat with the gold sun, saluting with a blade that burns with holy light', B='mail coif and white tabard, a sun shield, flinging blessed water from an aspergillum')),
    captain=('Banner Captain', 'his aura makes the living fight harder (Greywall regular)',
             dict(A="Greywall's crimson swallow-tailed banner held high, sword pointing the way, plumed sallet", B='grizzled and bareheaded, banner planted beside him, arm flung out to send his men on')),
    sapper=('Siege Sapper', 'swift: runs at your line with a lit keg and explodes (Greywall regular)',
            dict(A='sprinting bent low, the keg under his arm, fuse fizzing, scarf flying', B='the keg up on his shoulder, fuse burning close, face wrapped, a slow match at his wrist')),
    exorcist=('The Sunlit Exorcist', 'mid boss: a holy beam, a beam of noon in the dark; drawn at 1.3x like Brann',
              dict(A='white and gold robes and a sun-rayed crown, a gold monstrance blazing on a tall staff', B='blindfolded, a disc of noon light in a raised palm, a halo of gold rays')),
    hadrik=('Iron Marshal Hadrik', 'region boss: the wall answers to him, war hammer; drawn at 1.45x like Aldren',
            dict(A='massive blackened plate, visor down, crimson crest and cloak, a great war hammer on his shoulder', B='bareheaded and grizzled, fur-trimmed crimson mantle, hammer planted, pointing his men on')),
)
items = []
for u, (name, purpose, opts) in U.items():
    for v in 'AB':
        f = f'{u}_{v}.png'; shutil.copy(f'{D}/{f}', f'{OUT}/{f}'); w, h = Image.open(f'{OUT}/{f}').size
        items.append(dict(id=f'{u}_{v}', file=f, type='pixel', title=f'{name}, option {v}: {opts[v]}', purpose=purpose, group=u,
                          game_size=dict(width=w, height=h, scale=2)))
batch = dict(schema=1, batch=NAME, title="Greywall enemies: base designs, 2 options each",
             created=f'{NAME[0:4]}-{NAME[4:6]}-{NAME[6:8]}T{NAME[9:11]}:{NAME[11:13]}:00Z',
             note="Base designs for Greywall's seven human enemies and two bosses, two options each, so you can star a favourite per group. "
                  "Same house style and rules as Frostgrave and the Ashen Hamlet. Greywall's colours: blackened iron, the wall's crimson and a "
                  "pale grey tower on shields and banners; the Dawn church's white and gold for the templar and the exorcist. Mostly armoured, "
                  "so the silhouettes lean on helms and weapons. The bosses are the same kit drawn larger: the Exorcist 1.3x, Hadrik 1.45x. "
                  "They face left, as in battle. With this batch every human enemy of the three playable regions has a design.",
             questions=["Is blackened iron with crimson and a grey tower right for Greywall, or should it lean harder on the crimson eclipse?",
                        "The Templar Novice shares the Dawn church's white and gold with the Frost Paladin, the Holy Sister and the Exorcist. Fine, or should the templars get a mark of their own?"],
             items=items)
json.dump(batch, open(f'{OUT}/batch.json', 'w'), indent=1, ensure_ascii=False)
print(len(items), 'items')
