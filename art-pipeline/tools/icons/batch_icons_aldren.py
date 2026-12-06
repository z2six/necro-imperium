"""Review Desk batch: the new alpha icons and Sir Aldren raised. Copies only the asset files and writes batch.json last.
usage: batch_icons_aldren.py <icons dir> <raised aldren export dir> <review inbox> <batch name>"""
import sys, os, json, shutil
from PIL import Image

ICONS = [  # key, group, title, purpose
 ('trait_armored', 'Enemy traits', 'Armored', 'Marks an armored enemy: a plate cuirass.'),
 ('trait_swift', 'Enemy traits', 'Swift', 'Marks a swift enemy: a winged boot.'),
 ('trait_warded', 'Enemy traits', 'Warded', "Marks a warded enemy: the Dawn church's gold sun."),
 ('trait_swarming', 'Enemy traits', 'Swarming', 'Marks a swarming enemy: a crowd of villagers.'),
 ('door_chamber', 'Catacomb doors', 'Small chamber', 'The small chamber door (stat bonuses): a plain plank door.'),
 ('door_shrine', 'Catacomb doors', 'Shrine', 'The shrine (bigger bonuses): a niche with a soul candle.'),
 ('door_vault', 'Catacomb doors', 'Sealed vault', 'The sealed vault (rule changes): an iron door, chained and sealed.'),
 ('door_spell', 'Catacomb doors', 'Spell crypt', 'The spell crypt (a new active skill): a rune glowing in the stone.'),
 ('door_tomb', 'Catacomb doors', 'Unit tomb', "The unit tomb (choose a unit's B or C form): a skull slab."),
 ('tomb_key', 'Keys and papers', 'Tomb Key', 'The Tomb Key that opens catacomb doors: old iron, a skull bow with a soul eye.'),
 ('exhumation_writ', 'Keys and papers', 'Exhumation Writ', "Resets a unit's form choice: a parchment with the crypt's red seal."),
 ('death_warrant', 'Keys and papers', 'Death Warrant', "A hero's warrant: their likeness crossed out, nailed up with a dagger."),
 ('sudden_overtake', 'Map and champions', 'Sudden Overtake', "A wandering hero's banner planted in a region they took."),
 ('champion_capture', 'Map and champions', 'Champion capture', "A captured champion: a great helm with soul light in its slit."),
]
STATES = [('idle', 'Idle on guard, the sword planted. 8 frames at 6 fps.'),
          ('walk', 'The walk, the sword on his shoulder. 8 frames at 8 fps.'),
          ('attack', 'His approved heavy swing, now with soul light. 12 frames at 12 fps, hit on frame 4.'),
          ('death', 'He plants the sword and dies kneeling on it; the soul light goes out, then he topples. 13 frames at 10 fps.'),
          ('spawn', 'Rises from a grave: the greatsword breaks the ground first, then he climbs out and plants it. 10 frames at 10 fps.')]

if __name__ == '__main__':
    idir, adir, inbox, name = sys.argv[1:5]
    root = os.path.join(inbox, name); fd = os.path.join(root, 'files'); os.makedirs(fd)
    items = []
    for k, g, t, p in ICONS:
        shutil.copy(f'{idir}/i_{k}.png', f'{fd}/i_{k}.png')
        items.append(dict(id=f'icon_{k}', file=f'files/i_{k}.png', type='pixel', group=g, title=t, purpose=p + ' 16x16, shown 8x.',
                          game_size=dict(width=16, height=16, scale=8)))
    st = Image.open(f'{adir}/still.png'); shutil.copy(f'{adir}/still.png', f'{fd}/aldren_raised_still.png')
    items.append(dict(id='aldren_raised_still', file='files/aldren_raised_still.png', type='pixel', group='Sir Aldren raised',
                      title='Sir Aldren raised: still', game_size=dict(width=st.size[0], height=st.size[1], scale=4),
                      purpose='Your captured champion for the Mausoleum: his approved design raised into the legion, facing right. '
                              "Soul light burns in the helm's slit and down the blade's fuller instead of the Dawn's gold, and his colours are drained like the raised wolfhound."))
    meta = json.load(open(f'{adir}/aldren_raised_a_anim.json'))
    for s, p in STATES:
        shutil.copy(f'{adir}/gifs/aldren_raised_a_{s}.gif', f'{fd}/aldren_raised_{s}.gif')
        items.append(dict(id=f'aldren_raised_{s}', file=f'files/aldren_raised_{s}.gif', type='art', group='Sir Aldren raised',
                          title=f'Sir Aldren raised: {s}', purpose=p + ' Shown 4x.',
                          game_size=dict(width=meta['w'], height=meta['h'], scale=4)))
    items[-2]['ask'] = [dict(id='undead_death', type='yesno', text='The legion usually falls apart into pieces. Keep his own kneeling death instead?')]
    batch = dict(schema=1, batch=name, title='New icons, and Sir Aldren raised',
                 created=f'{name[:4]}-{name[4:6]}-{name[6:8]}T{name[9:11]}:{name[11:13]}:00Z',
                 note='Fourteen new icons the alpha systems need, drawn like the Keepsakes at the old icons\' 16x16 size, and Sir Aldren raised as a champion with every animation on its own.',
                 ask=[dict(id='redraw_old_icons', type='yesno', text='Should I redraw the 26 old interface icons in this same style?')],
                 items=items)
    json.dump(batch, open(os.path.join(root, 'batch.json'), 'w'), indent=1)
    print(root, len(items))
