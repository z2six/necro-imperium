"""Builds the review batch of the three Greywall designs the owner sent back with notes from 20261201-2147: the
Arbalester (A), the Templar Novice (B) and the Banner Captain (B). Only the designs, no scene or line-up image.
usage: batch_grey_rev1.py <batch name> <design dir> <out dir>"""
import sys, os, json, shutil
from PIL import Image

NAME, D, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
PREV = '20261201-2147-greywall-enemies-base'
os.makedirs(OUT, exist_ok=True)
R = [
    ('xbow_A', 'xbow', 'Greywall Arbalester, option A rev1: aiming a steel-prodded arbalest, sallet with the visor down, crimson brigandine',
     'heavy crossbow from behind the stakes (Greywall regular)',
     'Your notes: "missing a brown pixel" at the back of his neck, and "missing pixels of bowstring". The neck is whole again, and the '
     'bowstring is now drawn as a clean, unbroken 1-pixel line from each tip of the steel bow to the nut. Nothing else changed.'),
    ('templar_B', 'templar', 'Templar Novice, option B rev1: mail coif and white tabard, a sun shield, an arming sword with a gold cross-guard levelled over the shield',
     'warded: consecrated steel built to unmake the dead (Greywall regular)',
     'Your note: "his arm is weird (thin) at the end and what is he holding? fire? the weapon is weird." The holy-water sprinkler and its '
     'glowing drops are gone: he now holds an arming sword with a wide gold cross-guard and a gold pommel, so it reads as a sword and as a '
     'cross, levelled over the rim of his shield. His sword arm is a full mailed arm down to the fist, and the fist closes over the grip.'),
    ('captain_B', 'captain', "Banner Captain, option B rev1: grizzled and bareheaded, Greywall's banner on a pole strapped to his back, sword raised to send his men on",
     'his aura makes the living fight harder (Greywall regular)',
     'Your note: "where does his banner go if he were to move? maybe make the banner stuck on his back and give him a weapon." The banner '
     'now rides on a pole strapped to his back, held at the shoulders and set in a socket at his belt, so it goes wherever he goes. He has '
     'a sword, raised forward to send his men on, in place of the open hand and the baton.'),
]
items = []
for iid, grp, title, purpose, addresses in R:
    f = f'{iid}.png'; shutil.copy(f'{D}/{f}', f'{OUT}/{f}'); w, h = Image.open(f'{OUT}/{f}').size
    items.append(dict(id=iid, file=f, type='pixel', title=title, purpose=purpose, group=grp, game_size=dict(width=w, height=h, scale=2),
                      revision_of=dict(batch=PREV, item=iid), addresses=addresses))
batch = dict(schema=1, batch=NAME, title='Greywall enemies: the three designs you sent back, revised',
             created=f'{NAME[0:4]}-{NAME[4:6]}-{NAME[6:8]}T{NAME[9:11]}:{NAME[11:13]}:00Z',
             note=f'Your review of {PREV} applied. You picked one option per enemy; the six you approved are recorded as the designs to '
                  'animate, and these are your three picks that came back with notes. Greywall is region 3, the Greywall Barricades: the '
                  "kingdom's wall under the crimson eclipse and Iron Marshal Hadrik's keep, the region after the Ashen Hamlet. Its colours "
                  'stay as they are: blackened iron, crimson and the grey tower.',
             items=items)
json.dump(batch, open(f'{OUT}/batch.json', 'w'), indent=1, ensure_ascii=False)
print(len(items), 'items')
