"""Contact sheet of the crypt variants (rows: camera height, columns: turn) and an in-game strip for the stage camera.
Usage: crypt_angles_sheet.py <variant dir> <out dir>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crypt_ingame import compose
VD, OUT = sys.argv[1], sys.argv[2]
ROWS = [('low', 'eye level'), ('level44', 'the stage camera'), ('pitched', 'pitched ~35° (HD-2D)'),
        ('iso30', 'orthographic 30° (isometric)'), ('high', 'high ~50°')]
YAWS = [0, 20, 40, 65]
try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 18); FB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
except Exception: F = FB = ImageFont.load_default()
K = 2; CW, CH = 160 * K, 184 * K; LW = 340; TH = 60
sheet = Image.new('RGB', (LW + CW * len(YAWS), TH + (CH + 10) * len(ROWS)), (30, 31, 40))
d = ImageDraw.Draw(sheet)
for j, y in enumerate(YAWS):
    d.text((LW + j * CW + 10, 8), f'turned {y}\u00b0', fill=(220, 220, 230), font=FB)
    sub = {0: 'square, like the scene', 65: 'the game sprite'}.get(y, '')
    if sub: d.text((LW + j * CW + 10, 34), sub, fill=(160, 165, 180), font=F)
for i, (cam, label) in enumerate(ROWS):
    y0 = TH + i * (CH + 10)
    d.text((12, y0 + CH // 2 - 30), cam, fill=(240, 240, 250), font=FB)
    d.text((12, y0 + CH // 2), label, fill=(170, 175, 190), font=F)
    for j, yaw in enumerate(YAWS):
        p = os.path.join(VD, f'{cam}_y{yaw}.png')
        if not os.path.exists(p): continue
        sp = Image.open(p).convert('RGBA').crop((0, 36, 160, 220))
        cell = Image.new('RGBA', sp.size, (44, 46, 58, 255)); cell.alpha_composite(sp)
        sheet.paste(cell.resize((CW, CH), Image.NEAREST).convert('RGB'), (LW + j * CW, y0))
sheet.save(os.path.join(OUT, 'crypt_angles_sheet.png'))
# the stage camera's turns, standing in the 3D frost scene exactly as the game draws them
BG = os.environ.get('BG', '/mnt/project-files/art-pipeline-3d/final/bg_frost3d.png')
tiles = []
for yaw in YAWS:
    p = os.path.join(VD, f'level44_y{yaw}.png')
    if not os.path.exists(p): continue
    im = compose(BG, p, units=True, cryptX=-64, base=470).crop((0, 240, 240, 480))
    t = Image.new('RGB', (im.width * 3, im.height * 3 + 34), (30, 31, 40)); t.paste(im.resize((im.width * 3, im.height * 3), Image.NEAREST), (0, 34))
    ImageDraw.Draw(t).text((8, 6), f'stage camera, turned {yaw}°', fill=(230, 230, 240), font=FB); tiles.append(t)
if tiles:
    strip = Image.new('RGB', (sum(t.width for t in tiles) + 10 * (len(tiles) - 1), tiles[0].height), (30, 31, 40))
    x = 0
    for t in tiles: strip.paste(t, (x, 0)); x += t.width + 10
    strip.save(os.path.join(OUT, 'crypt_angles_in_frost.png'))
print('ok')
