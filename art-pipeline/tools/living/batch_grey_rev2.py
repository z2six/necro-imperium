"""Builds the revision batch of the Banner Captain (B), sent back in chat from 20261201-2204: his own pose and a heavier
one-handed blade. ASSET_REVIEW 1.2: a short note, a one-line addresses, one yes/no ask per fix.
usage: batch_grey_rev2.py <batch name> <design dir> <out dir>"""
import sys, os, json, shutil
from PIL import Image

NAME, D, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
PREV = '20261201-2204-greywall-enemies-rev1'
os.makedirs(OUT, exist_ok=True)
f = 'captain_B.png'; shutil.copy(f'{D}/{f}', f'{OUT}/{f}'); w, h = Image.open(f'{OUT}/{f}').size
items = [dict(id='captain_B', file=f, type='pixel', group='captain', game_size=dict(width=w, height=h, scale=2),
              title='Banner Captain, option B rev2', purpose='his aura makes the living fight harder (Greywall regular)',
              revision_of=dict(batch=PREV, item='captain_B'),
              addresses='His own pose (free hand flung forward, blade held low) and a broad iron falchion.',
              ask=[dict(id='own_pose', type='yesno', text="Does his pose read as his own, not the Templar's?"),
                   dict(id='heavy_blade', type='yesno', text='Does the falchion read as a thicker, bigger one-handed sword?'),
                   dict(id='blades_differ', type='yesno', text="Do his sword and the Templar's now look clearly different?")])]
batch = dict(schema=1, batch=NAME, title='Greywall: Banner Captain rev2',
             created=f'{NAME[0:4]}-{NAME[4:6]}-{NAME[6:8]}T{NAME[9:11]}:{NAME[11:13]}:00Z',
             note='Your chat notes on 20261201-2204 applied. The Arbalester and the Templar Novice are approved; this is the Banner Captain again.',
             items=items)
json.dump(batch, open(f'{OUT}/batch.json', 'w'), indent=1, ensure_ascii=False)
print(len(items), 'items')
