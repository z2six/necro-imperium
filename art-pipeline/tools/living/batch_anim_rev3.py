"""Builds the review batch answering 20261201-1845 (Sir Aldren's attack from and back to the walk).
usage: batch_anim_rev3.py <batch name> <out dir>"""
import sys, os, json, shutil
import numpy as np
from PIL import Image, ImageSequence

NAME, OUT = sys.argv[1], sys.argv[2]
R4 = 'out/living/rev4'; PREV = '20261201-1845-frostgrave-enemies-anim-rev2'
os.makedirs(OUT, exist_ok=True)
anims = lambda j: [dict(name=k, row=v['row'], start=0, frames=v['frames'], fps=v['fps'], loop=bool(v.get('loop', False)))
                   for k, v in sorted(j['states'].items(), key=lambda kv: kv[1]['row'])]
j = json.load(open(f'{R4}/aldren/aldren_anim.json')); shutil.copy(f'{R4}/aldren/aldren_anim.png', f'{OUT}/aldren_anim.png')
items = [dict(id='aldren_anim', file='aldren_anim.png', type='sheet', title='Sir Aldren (boss): animation sheet (revised)',
              purpose='Drawn 1.45 times a regular. The attack starts and ends as he walks, the greatsword on his shoulder: he raises it over '
                      'his head, the blade down his back, brings it over in one full overhead cleave, follows through, straightens and lays it '
                      f"back on his shoulder. Rows: idle, walk, attack, death; attack hits on frame {j['states']['attack']['hit']}, death holds "
                      'its last frame. Faces left, as the game draws the living.',
              group='Sir Aldren', sheet=dict(frame_width=j['w'], frame_height=j['h'], animations=anims(j)),
              revision_of=dict(batch=PREV, item='aldren_anim'),
              addresses='Note 1: the attack now starts from his walking pose and ends in it, the sword on his shoulder; it no longer tries '
                        'to get back to the planted sword of the idle. Frame 0 and the last frame are the walk\'s pose. In between: off the '
                        'shoulder, over his head with the blade down his back, the swing and the hit, the follow-through, then he brings the '
                        'blade up in front of him and lays it back on his shoulder. Idle, walk and death are unchanged.')]
fr = [Image.fromarray(np.array(f.convert('RGBA'))[::2, ::2]) for f in ImageSequence.Iterator(Image.open(f'{R4}/living_frostgrave.gif'))][::2]
w, h = fr[0].size; n = 40; rows = [fr[i:i + n] for i in range(0, len(fr), n)]
S = Image.new('RGBA', (w * n, h * len(rows)))
for r, row in enumerate(rows):
    for c, f in enumerate(row): S.paste(f, (c * w, r * h))
S.save(f'{OUT}/aldren_scene.png', optimize=True)
items.append(dict(id='aldren_scene', file='aldren_scene.png', type='sheet', title='In Frostgrave: Sir Aldren',
                  purpose="A check in the game's scene, not an asset: Aldren marches in from the right with the sword on his shoulder, "
                          'strikes the dead twice with the new swing, takes a blow and falls. Play the parts in order.', group='Scene check',
                  sheet=dict(frame_width=w, frame_height=h, animations=[
                      dict(name=f'part {r + 1} ({r * 4}-{r * 4 + len(row) // 10} s)', row=r, start=0, frames=len(row), fps=10, loop=False)
                      for r, row in enumerate(rows)])))
batch = dict(schema=1, batch=NAME, title="Frostgrave enemies: Sir Aldren's attack from his walk",
             created=f'{NAME[0:4]}-{NAME[4:6]}-{NAME[6:8]}T{NAME[9:11]}:{NAME[11:13]}:00Z',
             note=f'Your review of {PREV} applied: the sister, the bolt and the arrow are in the game now. Only Aldren was left, so this batch '
                  'is just his revised sheet and a scene check of him.', items=items)
json.dump(batch, open(f'{OUT}/batch.json', 'w'), indent=1, ensure_ascii=False)
print(len(items), 'items')
