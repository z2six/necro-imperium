"""Builds the review batch for the animation revisions of 20261201-1706 plus the two boss sheets.
usage: batch_anim_rev1.py <batch name> <out dir>"""
import sys, os, json, shutil
import numpy as np
from PIL import Image, ImageSequence

NAME, OUT = sys.argv[1], sys.argv[2]
R, RB = 'out/living/rev2', 'out/living/rev2boss'
PREV = '20261201-1706-frostgrave-enemies-anim'
os.makedirs(OUT, exist_ok=True)
ANIM_NOTE = 'Rows: {rows}; attack hits on frame {hit}, death holds its last frame. Faces left, as the game draws the living.'


def sheet_of(js):
    j = json.load(open(js)); st = sorted(j['states'].items(), key=lambda kv: kv[1]['row'])
    return j, dict(frame_width=j['w'], frame_height=j['h'],
                   animations=[dict(name=k, row=v['row'], start=0, frames=v['frames'], fps=v['fps'], loop=bool(v.get('loop', False))) for k, v in st])


def unit(sprite, root, title, purpose, group, rev=None, addresses=None):
    j, sh = sheet_of(f'{root}/{sprite}/{sprite}_anim.json')
    shutil.copy(f'{root}/{sprite}/{sprite}_anim.png', f'{OUT}/{sprite}_anim.png')
    rows = ', '.join(a['name'] for a in sh['animations'])
    it = dict(id=f'{sprite}_anim', file=f'{sprite}_anim.png', type='sheet', title=title,
              purpose=purpose + ' ' + ANIM_NOTE.format(rows=rows, hit=j['states']['attack']['hit']), group=group, sheet=sh)
    if rev: it['revision_of'] = dict(batch=PREV, item=rev); it['addresses'] = addresses
    return it


def proj(kind, title, purpose, group, addresses):
    j = json.load(open(f'{R}/projectiles/{kind}.json'))
    shutil.copy(f'{R}/projectiles/{kind}.png', f'{OUT}/{kind}.png')
    sh = dict(frame_width=j['w'], frame_height=j['h'],
              animations=[dict(name=k, row=v['row'], start=0, frames=v['frames'], fps=v['fps'], loop=bool(v.get('loop', False)))
                          for k, v in sorted(j['states'].items(), key=lambda kv: kv[1]['row'])])
    return dict(id=kind, file=f'{kind}.png', type='sheet', title=title, purpose=purpose, group=group, sheet=sh,
                revision_of=dict(batch=PREV, item=kind), addresses=addresses)


def scene(gif, fid, title, purpose):
    """the stage GIF (2x, 20 fps) as a sheet the review tool can play: every other frame at 1x, 4 s (40 frames) a row"""
    g = Image.open(gif); fr = [f.convert('RGBA') for f in ImageSequence.Iterator(g)][::2]
    fr = [Image.fromarray(np.array(f)[::2, ::2]) for f in fr]; w, h = fr[0].size; n = 40
    rows = [fr[i:i + n] for i in range(0, len(fr), n)]
    S = Image.new('RGBA', (w * n, h * len(rows)))
    for r, row in enumerate(rows):
        for c, f in enumerate(row): S.paste(f, (c * w, r * h))
    S.save(f'{OUT}/{fid}.png', optimize=True)
    anims = [dict(name=f'part {r + 1} ({r * 4}-{r * 4 + len(row) // 10} s)', row=r, start=0, frames=len(row), fps=10, loop=False)
             for r, row in enumerate(rows)]
    return dict(id=fid, file=f'{fid}.png', type='sheet', title=title, purpose=purpose, group='Scene check',
                sheet=dict(frame_width=w, frame_height=h, animations=anims))


WHITE = 'No white effects anywhere now: no puffs at the feet in the walk or where a body lands in the death row, no white flash or sparks on a steel hit, no speed lines.'
items = [
    unit('recruit', R, 'Militia recruit: animation sheet (revised)',
         'Nervous jab with the pitchfork: pulls it back to his hip, lunges with a step and drives it in, backs off onto his heels.',
         'Militia recruit', 'recruit_anim',
         'Note 1: the white puffs at his feet in the walk are gone. Note 2: the white flash, sparks and speed lines when the fork hits are gone; the jab now reads from the body alone.'),
    unit('torchbearer', R, 'Torchbearer: animation sheet (revised)',
         'The torch is his weapon: swung from high over his head down like a club. The flame is redrawn every frame and streams back on the swing; on death the torch gutters out.',
         'Torchbearer', 'torchbearer_anim',
         'Note 1: the white stomping puffs in the walk are gone, and the snow puffs in his death row too. The burst of fire where the torch hits stays, since it is fire, not white.'),
    unit('warden', R, "Pass warden: animation sheet (revised)",
         "Holds his breath and shoots on the hit frame (the crossbow kicks up), then hauls the string back with a goat's-foot lever, lays a new bolt and aims again.",
         'Pass warden', 'warden_anim',
         'Note 1: the white stomping puffs in the walk are gone. The same kind of effect is also gone from the attack: no white snap and speed lines at the crossbow when he shoots.'),
    unit('ranger', R, 'Snow ranger: animation sheet (revised)',
         'Raises the bow and draws to the chest, looses on the hit frame, reaches over the shoulder for a new arrow and nocks it.',
         'Snow ranger', 'ranger_anim',
         'Note 1: the white stomping puffs in the walk are gone, and the white snap and speed lines when she looses. Her cloak now lies over her back as she falls instead of standing up.'),
    unit('sister', R, 'Holy sister: animation sheet (revised)',
         'Attack: thrusts the sun staff; light gathers to the disc and a bolt of holy light leaves on the hit frame. Heal row: raises the staff, the disc blazes and light falls around her.',
         'Holy sister', 'sister_anim',
         'Note 1: the white stomping puffs are gone from her walk and, as you asked, from every character: walks, death rows, hits and projectiles. Her holy light is unchanged.'),
    unit('paladin', R, 'Frost paladin: animation sheet (revised)',
         'Shoves the shield forward as the mace, already raised behind, comes over the top and down. On death the shield falls flat and the mace drops behind him.',
         'Frost paladin', 'paladin_anim',
         'Note 1: walking legs redone. No white puffs; the leg he stands on is now straight instead of a constant crouch, so one leg clearly passes the other; the tabard hangs in front of both thighs and is pushed forward by the near leg instead of the gold-hemmed shape swinging loose between the legs. '
         'Note 2: the shin guards are now the legs themselves, drawn on the shins and moving with them in every row. His mace no longer flashes white on the hit.'),
    proj('warden_bolt', 'Pass warden: crossbow bolt (revised)',
         'The crossbow bolt as its own sprite, flying left at the dead: short and heavy, steel point, grey vanes; bursts into splinters and bone dust on the dead. Row 0 fly (loops), row 1 impact.',
         'Pass warden', 'Note 1: the flying air streaks behind the bolt are gone. The white flash at the impact is gone too: only splinters, bone chips and dust.'),
    proj('ranger_arrow', 'Snow ranger: arrow (revised)',
         'The arrow as its own sprite, flying left at the dead: long ash shaft, white goose fletching, a narrow steel head. Row 0 fly (loops), row 1 impact.',
         'Snow ranger', 'Note 1: the flashing pixel is gone. It came from an air shimmer behind the arrow whose stroke wrapped round to the left edge of the frame; the shimmer is removed. The white flash at the impact is gone too.'),
    unit('aldren', RB, 'Sir Aldren (boss): animation sheet (favourite A)',
         'Drawn 1.45 times a regular, as the approved still. Heaves the greatsword out of the snow, swings it back over his shoulder and cleaves down in one great arc, the fuller blazing; plants it again. Walks with it on his shoulder. Dies kneeling on the sword, head bowed, the light leaving the blade, then topples with the sword falling beside him. '
         'Built with the lessons from this review: greaves on the legs, the tabard in front of the thighs, a straight standing leg, no white effects (only the gold of holy light on the hit).',
         'Sir Aldren'),
    unit('huntmaster', RB, 'Huntmaster Brann (boss): animation sheet (favourite A)',
         'Drawn 1.3 times a regular, as the approved still (wolf hood, boar spear). Runs in low with the spear levelled, coils back and drives it in with a long step, and on death drops the spear and falls on his face, the wolf hide draped over him. No white effects.',
         'Huntmaster Brann'),
    scene(f'{RB}/living_frostgrave.gif', 'bosses_scene', 'In Frostgrave: Aldren and Brann',
          'A check in the game\'s scene, not an asset: the two bosses march in from the right at the game\'s speeds, strike the dead twice, take a blow and fall. The dead are the game\'s own sheets. Play the parts in order.'),
]
note = ('Your review of ' + PREV + ' applied: every white effect is gone from all the living (walks, deaths, hits, bolts and arrows), '
        "the paladin walks on straight legs with the greaves on them and the tabard in front, and the holy light is now in the game's assets. "
        'The two bosses, animated with the same lessons, come with it, plus a scene check of them in Frostgrave.')
batch = dict(schema=1, batch=NAME, title='Frostgrave enemies: animation revisions and the two bosses',
             created=f'{NAME[0:4]}-{NAME[4:6]}-{NAME[6:8]}T{NAME[9:11]}:{NAME[11:13]}:00Z', note=note, items=items)
json.dump(batch, open(f'{OUT}/batch.json', 'w'), indent=1, ensure_ascii=False)
print(len(items), 'items')
