"""Static preview of a falling-snow particle layer over a backdrop (in the game this would be an animated
particle layer, never baked into the backdrop). Flakes: far = 1px dim, near = 2px / short streaks."""
import sys, numpy as np
from PIL import Image

def snowfall(img, seed=3, n_far=900, n_near=160, wind=0.6, col=(236, 240, 248)):
    a = np.asarray(img.convert('RGB')).astype(np.float32)
    H, W = a.shape[:2]
    r = np.random.default_rng(seed)
    c = np.array(col, np.float32)
    def put(y, x, al):
        if 0 <= y < H and 0 <= x < W: a[y, x] = a[y, x] * (1 - al) + c * al
    for _ in range(n_far):
        put(r.integers(H), r.integers(W), r.uniform(0.35, 0.6))
    for _ in range(n_near):
        y, x = int(r.integers(H)), int(r.integers(W)); L = int(r.integers(1, 3))
        for k in range(L + 1):
            yy, xx = y + k, x + int(round(k * wind))
            put(yy, xx, 0.85); put(yy, xx + 1, 0.55)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

if __name__ == '__main__':
    snowfall(Image.open(sys.argv[1])).save(sys.argv[2])
