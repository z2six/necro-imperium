"""Contact sheets for review and presentation: labelled grids, nearest-neighbour crops, before/after pairs."""
from PIL import Image, ImageDraw, ImageFont

def font(size=16):
    try: return ImageFont.load_default(size=size)
    except TypeError: return ImageFont.load_default()

def label(im, text, size=16, pad=6, bg=(16, 18, 24), fg=(230, 232, 238)):
    f = font(size)
    w, h = im.size
    out = Image.new('RGB', (w, h + size + pad * 2), bg)
    out.paste(im.convert('RGB'), (0, size + pad * 2))
    ImageDraw.Draw(out).text((pad, pad - 1), text, fill=fg, font=f)
    return out

def grid(items, cols, k=1, gap=6, bg=(16, 18, 24), size=16):
    """items: list of (image_or_path, caption)"""
    ims = []
    for im, cap in items:
        if isinstance(im, str): im = Image.open(im)
        im = im.convert('RGB')
        if k != 1: im = im.resize((im.width * k, im.height * k), Image.NEAREST)
        ims.append(label(im, cap, size))
    W = max(i.width for i in ims); H = max(i.height for i in ims)
    rows = (len(ims) + cols - 1) // cols
    out = Image.new('RGB', (cols * W + (cols + 1) * gap, rows * H + (rows + 1) * gap), bg)
    for n, im in enumerate(ims):
        out.paste(im, (gap + (n % cols) * (W + gap), gap + (n // cols) * (H + gap)))
    return out

def crop(path, box, k):
    im = Image.open(path).convert('RGB').crop(box)
    return im.resize((im.width * k, im.height * k), Image.NEAREST)
