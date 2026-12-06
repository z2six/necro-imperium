"""Review batch: the crypt grounds in 3D as one movable scene, plus the held raised-hound eye fix (5 sheets) and the
knight A / hunter A fixes (review 20261206-1303).
usage: python tools/living/batch_crypt_grounds3d.py <layers dir> <batch dir> <name>"""
import sys, os, json, shutil
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from PIL import Image
from tools.crypt_grounds_comp import background

PC = r'C:/Programming/NecroImperium'
ld, bd, name = sys.argv[1], sys.argv[2], sys.argv[3]
F = os.path.join(bd, 'files'); os.makedirs(F, exist_ok=True)
CROP = (0, 200, 700, 480)
background().crop(CROP).save(os.path.join(F, 'crypt_grounds_bg.png'))
L = json.load(open(os.path.join(ld, 'layers.json')))
LABEL = {
    'circle': 'Summoning Circle (under the necromancer)', 'stones_5': 'Circle standing stones, level 5',
    'stones_10': 'Circle standing stones, level 10', 'brazier_3': 'Crypt brazier, Crypt Heart 3',
    'brazier_10': 'Crypt brazier, Crypt Heart 10', 'banner_6': 'Crypt banner, Crypt Heart 6',
    'crown_20': 'Skull crown on the bell tower, Crypt Heart 20', 'palisade_15': 'Bone palisade, Crypt Heart 15',
    'well_1': 'Soul Well, first look', 'well_2': 'Soul Well, middle look', 'well_3': 'Soul Well, top look',
    'bones_1': 'Bone Yard pile, level 1', 'bones_5': 'Bone Yard pile, level 5', 'bones_10': 'Bone Yard pile and rack, level 10',
    'bone_wall': 'Bone Wall spell (8 segments across the lane)', 'corpse': 'Corpse waiting to be raised',
    'mound': 'Grave mound a summon rises from'}
for i in range(1, 9): LABEL[f'grave_{i}'] = f'Graveyard grave {i} (Graveyard level {2 * i - 1})'
ORDER = ['circle', 'stones_5', 'stones_10', 'brazier_3', 'brazier_10', 'banner_6', 'crown_20', 'palisade_15',
         'well_1', 'well_2', 'well_3', 'bones_1', 'bones_5', 'bones_10'] + [f'grave_{i}' for i in range(1, 9)] + ['bone_wall', 'corpse', 'mound']
layers = []
for pid in ORDER:
    m = L[pid]; shutil.copy(os.path.join(ld, pid + '.png'), os.path.join(F, f'cg_{pid}.png'))
    lay = dict(id=pid, src=f'files/cg_{pid}.png', x=m['x'] - CROP[0], y=m['y'] - CROP[1], z=m['y'] + m['h'] + (1000 if m['kind'] == 'lane' else 0),
               label=LABEL[pid])
    if pid.startswith('well'): lay['group'] = 'Soul Well'
    layers.append(lay)
lane = ['bone_wall', 'corpse', 'mound']
variants = [
    dict(name='Day 1', layers=['circle', 'well_1', 'bones_1', 'grave_1'] + lane),
    dict(name='Mid game', layers=['circle', 'stones_5', 'brazier_3', 'banner_6', 'well_2', 'bones_1', 'bones_5'] + [f'grave_{i}' for i in range(1, 5)] + lane),
    dict(name='Fully upgraded', layers=[p for p in ORDER if p not in ('well_1', 'well_2')]),
    dict(name='Crypt alone', layers=[])]
items = [dict(
    id='crypt_grounds_scene', file='files/crypt_grounds_bg.png', type='scene',
    title='Crypt grounds in 3D, in the scene: move any piece where you want it',
    purpose='Every battle piece of the crypt grounds, built in 3D with the crypt and run through its pixel pipeline, on the Frostgrave crypt end at game size. Drag each piece to its spot; the final positions go to the game.',
    scene=dict(layers=layers, variants=variants),
    ask=[dict(id='part_of_crypt', type='yesno', text='Do the well, bone yard, graves and decorations now look like part of the crypt?'),
         dict(id='bone_wall_ok', type='yesno', text='The Bone Wall is stacked as the game draws it (8 segments across the lane). Does it read as a wall?')])]
# raised hound: one sheet per state from the fixed sheet (the owner's idle edit is in it)
HD = os.path.join(PC, r'art-pipeline-3d/champions/brann_hound/wolfhound/raised_rev2')
J = json.load(open(os.path.join(HD, 'huntmasters_hound_raised_anim.json'))); S = Image.open(os.path.join(HD, 'huntmasters_hound_raised_anim.png'))
for st, d in J['states'].items():
    im = S.crop((0, d['row'] * J['h'], d['frames'] * J['w'], (d['row'] + 1) * J['h'])); fn = f'files/hound_raised_{st}.png'; im.save(os.path.join(bd, fn))
    an = dict(name=st, row=0, start=0, frames=d['frames'], fps=d['fps'], loop=d['loop'])
    it = dict(id=f'hound_raised_{st}', file=fn, type='sheet', group='The hound raised', title=f'The hound raised: {st}',
              purpose=f'{st.capitalize()}. {d["frames"]} frames at {d["fps"]} fps.', sheet=dict(frame_width=J['w'], frame_height=J['h'], animations=[an]),
              revision_of=dict(batch='20261206-1303-warrant-heroes-and-mausoleum-hall', item=f'hound_raised_{st}'),
              addresses='The eye is two soul-cyan pixels side by side in every frame, moving together.')
    if st == 'idle': it['ask'] = [dict(id='hound_eyes', type='yesno', text='Are the raised hound\'s eyes right now?')]
    items.append(it)
HR = os.path.join(PC, r'art-pipeline-3d/heroes/warrant-base/rev1')
for k, ttl, fix, gs in (('knight', 'The knight, option A, with your edit', 'Your edit of knight A, as the base for his animations.', (67, 70)),
                        ('hunter', 'The monster hunter, option A, lantern on the hip', 'The lantern hangs at the hip, not in front of the crotch.', (70, 64))):
    fn = f'files/hero_{k}_A.png'; shutil.copy(os.path.join(HR, f'{k}_A.png'), os.path.join(bd, fn))
    items.append(dict(id=f'hero_{k}_A', file=fn, type='pixel', title=ttl, purpose='Death Warrant hero, the picked option. Drawn at 1.3x like Brann, facing left.',
                      game_size=dict(width=gs[0], height=gs[1], scale=3),
                      revision_of=dict(batch='20261206-1303-warrant-heroes-and-mausoleum-hall', item=f'hero_{k}_A'), addresses=fix))
batch = dict(schema=1, batch=name, title='Crypt grounds in 3D, in the scene, and three held fixes',
             created=f'{name[:4]}-{name[4:6]}-{name[6:8]}T{name[9:11]}:{name[11:13]}:00Z',
             note='The crypt grounds rebuilt in 3D with the crypt: one scene where you can move every piece and switch between Day 1, mid game and fully upgraded. With it the raised hound with its eyes fixed (one sheet per state), and knight A and hunter A as fixed.',
             items=items)
json.dump(batch, open(os.path.join(bd, 'batch.json'), 'w'), indent=1)
print(len(items), 'items,', len(layers), 'layers')
