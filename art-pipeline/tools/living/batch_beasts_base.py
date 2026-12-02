"""Builds the review batch of the living's two beasts: the tracker wolf (Frostgrave) and the war hound (Ashen Hamlet),
two options each. The last enemies in the game still on the old code-drawn sprites.
usage: batch_beasts_base.py <batch name> <design dir> <out dir>"""
import sys, os, json, shutil
from PIL import Image

NAME, D, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
U = dict(
    wolf=('Tracker Wolf', 'fast, bred to find graves (Frostgrave regular, the huntmaster\'s pack)',
          dict(A='a lean grey wolf, head low on the scent, a leather collar with a brass tag',
               B='a big frost-white wolf of the high pass, hackles up, lips curled back from its fangs')),
    hound=('War Hound', 'hungry, like your ghouls (Ashen Hamlet regular)',
           dict(A='a heavy brindled mastiff, cropped ears, a spiked iron collar and a leather coat on its shoulders',
                B='a gaunt, scarred war dog gone half wild, ribs showing, a broken chain trailing from its collar')),
)
items = []
for u, (name, purpose, opts) in U.items():
    for v in 'AB':
        f = f'{u}_{v}.png'; shutil.copy(f'{D}/{f}', f'{OUT}/{f}'); w, h = Image.open(f'{OUT}/{f}').size
        items.append(dict(id=f'{u}_{v}', file=f, type='pixel', title=f'{name}, option {v}: {opts[v]}', purpose=purpose, group=u,
                          game_size=dict(width=w, height=h, scale=2)))
batch = dict(schema=1, batch=NAME, title='Beasts: tracker wolf and war hound, 2 options each',
             created=f'{NAME[0:4]}-{NAME[4:6]}-{NAME[6:8]}T{NAME[9:11]}:{NAME[11:13]}:00Z',
             note='The last two enemies in the game still on old sprites. Star one per group and I animate it on the ghouls\' '
                  'four-legged rig: idle, run, a lunging bite, death.',
             ask=[dict(id='beast_size', type='yesno', text='Is their size right next to the soldiers (about waist high)?')],
             items=items)
json.dump(batch, open(f'{OUT}/batch.json', 'w'), indent=1, ensure_ascii=False)
print(len(items), 'items')
