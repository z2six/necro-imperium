"""Review Desk batch: the revisions from review 20261206-1402 (Art 12). Each animation state is its own `sheet` item cut
from the exported sheet; the hunter's new opening throw and its axe projectile; the new map tokens; the Mausoleum hall
with the fixed champions. batch.json is written last.
usage: python tools/living/batch_warrant_rev1.py <export dir (warrant-anim, warrant-cards, mausoleum-hall)> <batch dir>"""
import sys, os, json, datetime
from PIL import Image

PREV = '20261206-1402-warrant-heroes-animated-hall-fix-lane-pieces'


def rev(item): return dict(batch=PREV, item=item)


def main(src, out):
    batch = os.path.basename(out.rstrip('/')); os.makedirs(out, exist_ok=True); items = []
    def sheet_item(slug, st, title, purpose, addresses=None, ask=None, new=False):
        m = json.load(open(f'{src}/warrant-anim/{slug}/{slug}_anim.json')); d = m['states'][st]
        sh = Image.open(f'{src}/warrant-anim/{slug}/{slug}_anim.png')
        fr = sh.crop((0, d['row'] * m['h'], d['frames'] * m['w'], (d['row'] + 1) * m['h'])); f = f'{slug}_{st}.png'; fr.save(f'{out}/{f}')
        it = dict(id=f'{slug}_{st}', file=f, type='sheet', title=title, purpose=purpose, group=slug,
                  sheet=dict(frame_width=m['w'], frame_height=m['h'], animations=[dict(name=st, row=0, start=0, frames=d['frames'], fps=d['fps'], loop=d['loop'])]))
        if not new: it['revision_of'] = rev(f'{slug}_{st}')
        if addresses: it['addresses'] = addresses
        if ask: it['ask'] = ask
        items.append(it)
    yn = lambda i, t: [dict(id=i, type='yesno', text=t)]
    for st in ('idle', 'walk', 'attack', 'death'):
        sheet_item('hero_knight', st, f'Ser Corvin, {st}', 'Death Warrant knight', addresses='Helm eyehole fixed in the design, as your edit, every frame.',
                   ask=yn('knight_eyehole', 'Is the helm eyehole fixed?') if st == 'idle' else None)
    sheet_item('hero_inquisitor', 'attack', 'Inquisitor Maelis, attack', 'Death Warrant inquisitor', addresses='A flat swing round the body, fire trail, gold burst, embers.',
               ask=yn('inq_swing', 'Does the swing feel heavy enough now?'))
    sheet_item('hero_hunter', 'throw', 'Wendel Ashgrave, opening throw', 'Death Warrant hunter: thrown once at the start of every fight', new=True,
               ask=[dict(id='hunter_one_axe', type='yesno', text='After the throw, should his idle and walk show one axe too?')])
    items.append(dict(id='hero_hunter_axe', file='hero_hunter_axe.png', type='sheet', title="Wendel's thrown axe", purpose='Projectile of the opening throw',
                      group='hero_hunter', sheet=dict(frame_width=32, frame_height=32, animations=[dict(name='fly', row=0, start=0, frames=4, fps=12, loop=True),
                                                                                                   dict(name='impact', row=1, start=0, frames=6, fps=14, loop=False)])))
    Image.open(f'{src}/warrant-anim/hero_hunter/proj/hero_hunter_axe.png').save(f'{out}/hero_hunter_axe.png')
    sheet_item('hero_hunter', 'attack', 'Wendel Ashgrave, attack', 'Death Warrant hunter: after the throw', addresses='Your chop, now with the left axe only; empty right fist as guard.')
    sheet_item('hero_duellist', 'walk', 'Lisandre Vey, walk', 'Death Warrant duellist', addresses="Redone as a fencer's advance; legs straighter.",
               ask=yn('duel_walk', 'Does the walk read as her own now?'))
    sheet_item('hero_duellist', 'attack', 'Lisandre Vey, attack', 'Death Warrant duellist: two hits, frames 3 and 7', addresses='Rapier lunge, then she closes in and stabs with the dagger.')
    for h in ('knight', 'inquisitor', 'hunter', 'duellist'):
        f = f'warrant_token_{h}.png'; Image.open(f'{src}/warrant-cards/{f}').save(f'{out}/{f}')
        it = dict(id=f'warrant_token_{h}', file=f, type='pixel', title=f'Map token, {h}', purpose='World map token (32 px; the game may draw it smaller)',
                  group='warrant_tokens', revision_of=rev(f'warrant_token_{h}'), addresses='New drawing from the hero concept, 32x32.', game_size=dict(width=32, height=32, scale=4))
        if h == 'hunter': it['ask'] = yn('tokens_read', 'Can you read each hero at a glance now?')
        items.append(it)
    Image.open(f'{src}/mausoleum-hall/mausoleum_hall_layout_champions.png').save(f'{out}/mausoleum_hall_layout.png')
    items.append(dict(id='mausoleum_hall_layout', file='mausoleum_hall_layout.png', type='art', title='Mausoleum hall with champions', purpose='The Mausoleum hall screen',
                      revision_of=rev('mausoleum_hall_layout'), addresses='Fixed raised Aldren; hound turned left; left niche faces left, right niche right.',
                      game_size=dict(width=270, height=480, scale=2), ask=yn('hall_fixed', 'Are Aldren and the hound right now?')))
    b = dict(schema=1, batch=batch, title='Warrant heroes: revisions, throw, tokens; Mausoleum hall',
             created=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
             note='Every change from your 1402 review. The hunter now opens with an axe throw (new row and projectile), and the tokens are new 32 px drawings.',
             items=items)
    json.dump(b, open(f'{out}/batch.json', 'w'), indent=1); print(batch, len(items), 'items')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
