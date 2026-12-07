"""Review Desk batch: the hunter's two revisions from review 20261207-1433 (Art 13): the opening throw's smear now goes
up and over his head, and the thrown axe is drawn at his own scale (K 1.3), the size of the axe in his hand. Every
other item of 1433 was approved. batch.json is written last.
usage: python tools/living/batch_warrant_rev2.py <export dir (rev2: hero_hunter/, hero_hunter/proj/)> <batch dir>"""
import sys, os, json, datetime
from PIL import Image

PREV = '20261207-1433-warrant-heroes-rev1-hall'


def main(src, out):
    batch = os.path.basename(out.rstrip('/')); os.makedirs(out, exist_ok=True); items = []
    m = json.load(open(f'{src}/hero_hunter/hero_hunter_anim.json')); d = m['states']['throw']
    sh = Image.open(f'{src}/hero_hunter/hero_hunter_anim.png')
    sh.crop((0, d['row'] * m['h'], d['frames'] * m['w'], (d['row'] + 1) * m['h'])).save(f'{out}/hero_hunter_throw.png')
    items.append(dict(id='hero_hunter_throw', file='hero_hunter_throw.png', type='sheet', title='Wendel Ashgrave, opening throw',
                      purpose='Death Warrant hunter: thrown once at the start of every fight', group='hero_hunter',
                      revision_of=dict(batch=PREV, item='hero_hunter_throw'), addresses='The swing now arcs up and over his head (frame 3).',
                      sheet=dict(frame_width=m['w'], frame_height=m['h'], animations=[dict(name='throw', row=0, start=0, frames=d['frames'], fps=d['fps'], loop=d['loop'])]),
                      ask=[dict(id='throw_arc', type='yesno', text='Does the arc go the right way now?'),
                           dict(id='hunter_one_axe', type='yesno', text='After the throw, should his idle and walk show one axe too?')]))
    Image.open(f'{src}/hero_hunter/proj/hero_hunter_axe.png').save(f'{out}/hero_hunter_axe.png')
    items.append(dict(id='hero_hunter_axe', file='hero_hunter_axe.png', type='sheet', title="Wendel's thrown axe", purpose='Projectile of the opening throw',
                      group='hero_hunter', revision_of=dict(batch=PREV, item='hero_hunter_axe'), addresses='Drawn at his scale: the same size as the axe in his hand.',
                      sheet=dict(frame_width=32, frame_height=32, animations=[dict(name='fly', row=0, start=0, frames=4, fps=12, loop=True),
                                                                              dict(name='impact', row=1, start=0, frames=6, fps=14, loop=False)]),
                      ask=[dict(id='axe_size', type='yesno', text='Is the axe big enough now?')]))
    b = dict(schema=1, batch=batch, title='Hunter: throw arc and axe size',
             created=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
             note='Your two notes from 1433 on the hunter. Everything else there was approved.', items=items)
    json.dump(b, open(f'{out}/batch.json', 'w'), indent=1); print(batch, len(items), 'items')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
