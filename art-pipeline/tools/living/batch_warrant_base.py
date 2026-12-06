"""Review Desk batch: the Death Warrant heroes' base designs (two options each), their world-map pieces, the Mausoleum
hall layout, and the revised raised Sir Aldren and raised hound. Animations go as PNG sprite sheets, one `sheet` item per
state (owner, 20261206-1330: never GIFs). Copies only the asset files and writes batch.json last.
usage: batch_warrant_base.py <heroes dir> <map dir> <hall dir> <aldren rev dir> <hound rev dir> <inbox> <batch name>"""
import sys, os, json, shutil
from PIL import Image

HEROES = dict(
    knight=('The knight', 'armored; a knight errant, Ser Corvin the Oathsworn',
            dict(A='bright plate, crimson surcoat and plume, a poleaxe held high across him', B='blackened plate with gold edges, open sallet, a flail swung up behind, a round buckler')),
    inquisitor=('The inquisitor', 'warded; a witch-finder, Inquisitor Maelis',
                dict(A="tall black hat and long coat, the Dawn's sun held up blazing, a torch of holy fire", B='crimson hood and blank iron mask, a red-hot branding iron thrust out, a chained book')),
    hunter=('The monster hunter', 'swift; Wendel Ashgrave, who hunts the dead for coin',
            dict(A='coming in low with two silver hand axes, scarf and leather hat, stakes and a lit lantern', B='hooded, a long glaive raised behind him in both hands, a cord of claws')),
    fourth=('The fourth hero (pick the archetype)', 'A: a duellist (swift); B: a hedge mage (fire)',
            dict(A='Lisandre Vey, the duellist: lunging with a rapier, a parrying dagger, a feathered hat', B='Old Thessaly, the hedge mage: fire caught in a crooked staff, a flame in her palm')),
)
MAP = [('warrant_node', 'Hero node', "A hero's camp beside a cleared region: a striped tent, the hero's pennant, a campfire. 26x26 at the map's scale."),
       ('warrant_node_hunted', 'Hero node, hunted', 'After you win: the tent torn, the fire dead, a soul-lit skull on a stake as your mark.'),
       ('warrant_path_dot', 'Dotted path', 'One dot of the dotted path from the region to the hero node, repeated along it. 6x6.')]
ALDREN = [('idle', 'Idle on guard, the sword planted.'), ('walk', 'The walk, the sword on his shoulder.'),
          ('attack', 'His heavy swing with soul light.'), ('death', 'He plants the sword and dies kneeling on it.'),
          ('spawn', 'Rises from a grave, the greatsword first.')]
HOUND = [('idle', 'Idle.'), ('walk', 'The run.'), ('attack', 'The bite.'), ('death', 'The collapse.'), ('spawn', 'Rising from a grave.')]


def strips(src, base, fd, prefix, states, group, prev_batch, addresses, scale):
    """one single-row PNG sheet per state, cut from the exported sheet"""
    j = json.load(open(f'{src}/{base}_anim.json')); im = Image.open(f'{src}/{base}_anim.png'); W, H = j['w'], j['h']; out = []
    for s, p in states:
        st = j['states'][s]; n = st['frames']
        f = f'{prefix}_{s}.png'; im.crop((0, st['row'] * H, n * W, (st['row'] + 1) * H)).save(f'{fd}/{f}')
        out.append(dict(id=f'{prefix}_{s}', file=f'files/{f}', type='sheet', group=group, title=f'{group}: {s}',
                        purpose=f'{p} {n} frames at {st["fps"]} fps. Shown {scale}x.',
                        sheet=dict(frame_width=W, frame_height=H, animations=[dict(name=s, row=0, start=0, frames=n, fps=st['fps'], loop=bool(st.get('loop', s in ('idle', 'walk'))))]),
                        revision_of=dict(batch=prev_batch, item=f'{prefix}_{s}'), addresses=addresses))
    return out


if __name__ == '__main__':
    hd, md, hall, ad, hod, inbox, name = sys.argv[1:8]
    root = os.path.join(inbox, name); fd = os.path.join(root, 'files'); os.makedirs(fd)
    items = []
    for u, (gname, purpose, opts) in HEROES.items():
        for v in 'AB':
            f = f'hero_{u}_{v}.png'; shutil.copy(f'{hd}/{u}_{v}.png', f'{fd}/{f}'); w, h = Image.open(f'{fd}/{f}').size
            items.append(dict(id=f'hero_{u}_{v}', file=f'files/{f}', type='pixel', group=gname, title=f'{gname}, option {v}: {opts[v]}',
                              purpose=f'Death Warrant hero, {purpose}. Drawn at 1.3x like Brann, facing left.', game_size=dict(width=w, height=h, scale=3)))
    for k, t, p in MAP:
        shutil.copy(f'{md}/{k}.png', f'{fd}/{k}.png'); w, h = Image.open(f'{fd}/{k}.png').size
        items.append(dict(id=k, file=f'files/{k}.png', type='pixel', group='Death Warrant on the world map', title=t, purpose=p,
                          game_size=dict(width=w, height=h, scale=6)))
    shutil.copy(f'{hall}/mausoleum_hall_layout_champions.png', f'{fd}/mausoleum_hall_layout.png')
    items.append(dict(id='mausoleum_hall_layout', file='files/mausoleum_hall_layout.png', type='art', group='Mausoleum hall',
                      title='Mausoleum hall: layout (3D, before the pixel pass)',
                      purpose='The hall inside the Mausoleum (day 7): the great niche for your first champion, two wide niches, relic niches, '
                              'a banner per conquered region round a rose window. Raised Aldren and the hound stand at their marks to show scale. '
                              'Portrait 270x480 like the battle view; the bottom third stays free for the menu.',
                      game_size=dict(width=270, height=480, scale=1),
                      ask=[dict(id='hall_right', type='yesno', text='Is this the right hall: niches for champions, relic niches, region banners?')]))
    st = Image.open(f'{ad}/still.png'); shutil.copy(f'{ad}/still.png', f'{fd}/aldren_raised_still.png')
    items.append(dict(id='aldren_raised_still', file='files/aldren_raised_still.png', type='pixel', group='Sir Aldren raised',
                      title='Sir Aldren raised: still', purpose='Your edit of the eye slit, now drawn by the code in every frame.',
                      game_size=dict(width=st.size[0], height=st.size[1], scale=4),
                      revision_of=dict(batch='20261206-1241-icons-and-aldren-raised', item='aldren_raised_still'),
                      addresses='The blue pixel is gone and the ridge parts the slit into two eyes.',
                      ask=[dict(id='aldren_eye_fixed', type='yesno', text='Is the eye slit right now, in every animation?')]))
    items += strips(ad, 'aldren_raised_a', fd, 'aldren_raised', ALDREN, 'Sir Aldren raised', '20261206-1241-icons-and-aldren-raised',
                    'The eye slit fixed as in your edit; sent as a sprite sheet.', 4)
    items += strips(hod, 'huntmasters_hound_raised', fd, 'hound_raised', HOUND, 'The hound raised', '20261206-1330-hound-and-crypt-grounds-in-game',
                    'One soul-blue eye in every frame, no white eye or cross; sent as a sprite sheet.', 4)
    items[-4]['ask'] = [dict(id='hound_eye_fixed', type='yesno', text='Is the eye blue and steady in every frame now?')]
    batch = dict(schema=1, batch=name, title='Death Warrant heroes, the Mausoleum hall, and two fixes',
                 created=f'{name[:4]}-{name[4:6]}-{name[6:8]}T{name[9:11]}:{name[11:13]}:00Z',
                 note='Four Death Warrant heroes, two options each: star one per hero (for the fourth, the star also picks duellist or hedge mage). '
                      'With them their world-map pieces, the Mausoleum hall layout, and raised Aldren and the hound fixed, now as sprite sheets.',
                 items=items)
    json.dump(batch, open(os.path.join(root, 'batch.json'), 'w'), indent=1, ensure_ascii=False)
    print(root, len(items))
