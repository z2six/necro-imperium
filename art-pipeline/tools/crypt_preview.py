"""Composite a full-frame crypt render (widened frame, RGBA) over a backdrop, with the sprite box drawn."""
import sys
from PIL import Image, ImageDraw
src, bg, out = sys.argv[1:4]; S = int(sys.argv[4]) if len(sys.argv) > 4 else 2
cr = Image.open(src).convert('RGBA'); EX = 64
b = Image.open(bg).convert('RGBA').resize((520 * S, 480 * S), Image.NEAREST)
canvas = Image.new('RGBA', ((520 + EX) * S, 480 * S), (20, 20, 26, 255)); canvas.paste(b, (EX * S, 0))
canvas.alpha_composite(cr.resize(canvas.size, Image.LANCZOS))
d = ImageDraw.Draw(canvas)
d.rectangle([0, 300 * S, 150 * S - 1, 470 * S - 1], outline=(255, 60, 60, 255))
d.line([(EX * S, 0), (EX * S, 480 * S)], fill=(255, 255, 0, 255))
canvas.crop((0, 150 * S, 330 * S, 480 * S)).save(out)
