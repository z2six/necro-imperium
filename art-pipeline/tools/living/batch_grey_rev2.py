"""Builds the revision batch of the Banner Captain (B), sent back in chat (23:41) from 20261201-2204: his own pose and a
heavier one-handed blade, where rev1 levelled a sword just like the Templar Novice's. Only the design, no scene image.
usage: batch_grey_rev2.py <batch name> <design dir> <out dir>"""
import sys, os, json, shutil
from PIL import Image

NAME, D, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
PREV = '20261201-2204-greywall-enemies-rev1'
os.makedirs(OUT, exist_ok=True)
f = 'captain_B.png'; shutil.copy(f'{D}/{f}', f'{OUT}/{f}'); w, h = Image.open(f'{OUT}/{f}').size
items = [dict(id='captain_B', file=f, type='pixel', group='captain', game_size=dict(width=w, height=h, scale=2),
              title="Banner Captain, option B rev2: Greywall's banner strapped to his back, his free hand flung forward, a heavy falchion held low",
              purpose='his aura makes the living fight harder (Greywall regular)',
              revision_of=dict(batch=PREV, item='captain_B'),
              addresses='Your note: "the Templar Novice and the Banner Captain have exactly the same arm, position of the weapon... let\'s give '
                        'Banner Captain a more unique one... The swords also look too similar... still have a one-handed... a relatively '
                        'thicker, bigger sword in one hand." He has his own pose now: his free hand flung forward and up to send his men '
                        'on, his sword arm low, the blade held forward and down at the hip, ready. The blade is a broad, heavy falchion, '
                        'one-handed: almost twice as wide as the templar\'s sword, single-edged and widening to a clipped point, with a '
                        'plain iron guard and a heavy iron pommel instead of the templar\'s gold cross. The banner on his back is unchanged.')]
batch = dict(schema=1, batch=NAME, title='Greywall enemies: the Banner Captain, his own pose and a heavier sword',
             created=f'{NAME[0:4]}-{NAME[4:6]}-{NAME[6:8]}T{NAME[9:11]}:{NAME[11:13]}:00Z',
             note=f'Your review of {PREV} (in chat) applied. You approved the Arbalester (A) and the Templar Novice (B); they are '
                  'recorded as the designs to animate. This is the Banner Captain again, with his own pose and a heavier sword.',
             items=items)
json.dump(batch, open(f'{OUT}/batch.json', 'w'), indent=1, ensure_ascii=False)
print(len(items), 'items')
