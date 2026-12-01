"""Builds the review batch answering 20261201-1820 (sister and Aldren revised; the two skipped projectiles again).
usage: batch_anim_rev2.py <batch name> <out dir>"""
import sys, os, json, shutil
import numpy as np
from PIL import Image, ImageSequence

NAME, OUT = sys.argv[1], sys.argv[2]
R3, R2 = 'out/living/rev3', 'out/living/rev2'
PREV = '20261201-1820-frostgrave-enemies-anim-rev1'
os.makedirs(OUT, exist_ok=True)


def anims(j):
    return [dict(name=k, row=v['row'], start=0, frames=v['frames'], fps=v['fps'], loop=bool(v.get('loop', False)))
            for k, v in sorted(j['states'].items(), key=lambda kv: kv[1]['row'])]


def unit(sprite, title, purpose, group, addresses):
    j = json.load(open(f'{R3}/{sprite}/{sprite}_anim.json'))
    shutil.copy(f'{R3}/{sprite}/{sprite}_anim.png', f'{OUT}/{sprite}_anim.png')
    rows = ', '.join(a['name'] for a in anims(j))
    return dict(id=f'{sprite}_anim', file=f'{sprite}_anim.png', type='sheet', title=title,
                purpose=f"{purpose} Rows: {rows}; attack hits on frame {j['states']['attack']['hit']}, death holds its last frame. Faces left, as the game draws the living.",
                group=group, sheet=dict(frame_width=j['w'], frame_height=j['h'], animations=anims(j)),
                revision_of=dict(batch=PREV, item=f'{sprite}_anim'), addresses=addresses)


def proj(kind, title, purpose, group):
    j = json.load(open(f'{R2}/projectiles/{kind}.json'))
    shutil.copy(f'{R2}/projectiles/{kind}.png', f'{OUT}/{kind}.png')
    return dict(id=kind, file=f'{kind}.png', type='sheet', title=title, purpose=purpose, group=group,
                sheet=dict(frame_width=j['w'], frame_height=j['h'], animations=anims(j)),
                revision_of=dict(batch=PREV, item=kind), addresses='Skipped last time, so sent again unchanged.')


def scene(gif, fid, title, purpose):
    """the stage GIF (2x, 20 fps) as a sheet the review tool can play: every other frame at 1x, 4 s (40 frames) a row"""
    fr = [Image.fromarray(np.array(f.convert('RGBA'))[::2, ::2]) for f in ImageSequence.Iterator(Image.open(gif))][::2]   # convert each frame as it is read
    w, h = fr[0].size; n = 40; rows = [fr[i:i + n] for i in range(0, len(fr), n)]
    S = Image.new('RGBA', (w * n, h * len(rows)))
    for r, row in enumerate(rows):
        for c, f in enumerate(row): S.paste(f, (c * w, r * h))
    S.save(f'{OUT}/{fid}.png', optimize=True)
    return dict(id=fid, file=f'{fid}.png', type='sheet', title=title, purpose=purpose, group='Scene check',
                sheet=dict(frame_width=w, frame_height=h, animations=[
                    dict(name=f'part {r + 1} ({r * 4}-{r * 4 + len(row) // 10} s)', row=r, start=0, frames=len(row), fps=10, loop=False)
                    for r, row in enumerate(rows)]))


items = [
    unit('sister', 'Holy sister: animation sheet (revised)',
         'Walks with the sun staff as a walking stick; attack: thrusts the staff and a bolt of holy light flies; heal row: raises the staff, the disc blazes.',
         'Holy sister',
         'Note 1: she now walks with the staff as a walking stick. Its foot is planted on the ground ahead and stays put while she walks past it, '
         'then she lifts it and swings it forward to the next step, once a cycle with her left foot. Only the walk row changed.'),
    unit('aldren', 'Sir Aldren (boss): animation sheet (revised)',
         'Drawn 1.45 times a regular. Heaves the greatsword out of the snow, raises it over his head with the blade down his back, brings it over in one full overhead cleave, follows through, then straightens and plants it again.',
         'Sir Aldren',
         'Note 1: his eye slits are 2 px high in every frame now. The helm moved by fractions of a pixel at his 1.45 scale, which squeezed the slit; '
         'his head now moves in whole pixels of his own frame. Note 2: the attack is a proper swing. He lifts the sword over his head, the blade '
         'hanging down behind his back (drawn behind him), swings it up and over and down to the hit, follows through low in front, and only then '
         'straightens up and sets the point back in the snow as a separate move.'),
    proj('warden_bolt', 'Pass warden: crossbow bolt (revised)',
         'The crossbow bolt as its own sprite, flying left at the dead: short and heavy, steel point, grey vanes; bursts into splinters and bone dust on the dead. Row 0 fly (loops), row 1 impact.',
         'Pass warden'),
    proj('ranger_arrow', 'Snow ranger: arrow (revised)',
         'The arrow as its own sprite, flying left at the dead: long ash shaft, white goose fletching, a narrow steel head; no shimmer or stray pixel behind it. Row 0 fly (loops), row 1 impact.',
         'Snow ranger'),
    scene(f'{R3}/living_frostgrave.gif', 'revised_scene', 'In Frostgrave: the sister and Aldren',
          "A check in the game's scene, not an asset: the two revised units march in from the right at the game's speeds (watch the sister's staff), "
          'strike the dead twice (Aldren with the new swing), take a blow and fall. Play the parts in order.'),
]
note = ('Your review of ' + PREV + ' applied: the six approved sheets are in the game now. Here are the two revisions (the sister walks with her '
        "staff, Aldren's eye slits and his swing) and the two projectiles you skipped, unchanged. It is smaller than the usual 10 items because that is all that was left.")
batch = dict(schema=1, batch=NAME, title='Frostgrave enemies: sister and Aldren revised, the two projectiles again',
             created=f'{NAME[0:4]}-{NAME[4:6]}-{NAME[6:8]}T{NAME[9:11]}:{NAME[11:13]}:00Z', note=note, items=items)
json.dump(batch, open(f'{OUT}/batch.json', 'w'), indent=1, ensure_ascii=False)
print(len(items), 'items')
