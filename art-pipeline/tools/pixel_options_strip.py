"""In-game strip (left pan with the crypt and units) for every look option in a folder."""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image, ImageDraw, ImageFont
from tools.crypt_ingame import compose
d = sys.argv[1]; C = sys.argv[2] if len(sys.argv) > 2 else 'out/crypt_final'
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 24)
P = json.load(open(f'{C}/portal.json')); cr = Image.open(f'{C}/crypt.png').convert('RGBA')
lay = Image.new('RGBA', cr.size, (0, 0, 0, 0)); lay.alpha_composite(Image.open(f'{C}/portal.png').convert('RGBA').crop((0, 0, P['w'], P['h'])), (P['x'], P['y'])); lay.alpha_composite(cr)
names = dict(A='A. Now', B='B. Clean clusters', C='C. Drawn stonework', D='D. Cel shading', E='E. Chunky pixels')
tiles = []
for k in 'ABCDE':
    g = compose(f'{d}/{k}.png', lay).crop((0, 0, 270, 480)).resize((540, 960), Image.NEAREST)
    t = Image.new('RGB', (540, 1000), (26, 27, 34)); t.paste(g, (0, 40)); ImageDraw.Draw(t).text((8, 6), names[k], fill=(235, 235, 245), font=F)
    tiles.append(t)
W = Image.new('RGB', (5 * 550 - 10, 1000), (26, 27, 34))
for i, t in enumerate(tiles): W.paste(t, (i * 550, 0))
W.save(f'{d}/options_ingame.png')
