"""Make the home page banner (src/banner.png): a 1-bit, ordered-dithered picture.

    python tools/banner.py                 # the procedural placeholder landscape
    python tools/banner.py photo.jpg       # dither your own photo instead

The PNG is ink-on-transparent at 360x120; the page shows it at exactly 2x with
no smoothing (see .banner in src/style.css), so every dither dot stays crisp.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

W, H = 360, 120
INK = (31, 58, 147)  # --blue in src/style.css
SEED = 11
SPIRES = (2, 3, 3, 2)  # spires per ridge, far to near
OUT = Path(__file__).resolve().parent.parent / "src" / "banner.png"


def bayer(n):
    m = np.array([[0.0]])
    while m.shape[0] < n:
        m = np.block([[4 * m, 4 * m + 2], [4 * m + 3, 4 * m + 1]])
    return (m + 0.5) / (n * n)


def ridge(rng, base, amp, x):
    """A ridgeline: a few summed sines with random phase, low frequencies dominant."""
    y = np.zeros_like(x)
    for k, f in enumerate([0.9, 2.1, 4.7, 11.0, 23.0]):
        y += np.sin(x * f * 2 * np.pi + rng.uniform(0, 7)) / (2.0 ** k)
    return base - amp * (y / 1.9)


def landscape():
    rng = np.random.default_rng(SEED)
    x = np.linspace(0, 1, W)
    yy, xx = np.mgrid[0:H, 0:W].astype(float)

    # sky: blank paper, with a little haze gathering toward the horizon
    d = 0.16 * np.clip((yy / H - 0.15) / 0.5, 0, 1) ** 2

    # sun: a solid disc of ink
    d[np.hypot(xx - W * 0.64, yy - H * 0.30) < 13] = 1.0

    # four ridges, far to near, each a flat tone that thins into mist at its foot
    layers = [(0.50, 0.13, 0.22), (0.64, 0.14, 0.42), (0.80, 0.13, 0.66), (0.97, 0.10, 1.0)]
    for i, (base, amp, dark) in enumerate(layers):
        top = ridge(rng, base * H, amp * H, x)
        # a few slender spires standing on the ridge
        for _ in range(SPIRES[i]):
            cx, h, w = rng.uniform(0, W), rng.uniform(10, 22) * (0.6 + dark), rng.uniform(3, 5.5)
            top = top - h * np.clip(1 - np.abs(np.arange(W) - cx) / w, 0, 1) ** 1.3
        inside = yy >= top[None, :]
        depth = np.clip((yy - top[None, :]) / (0.34 * H), 0, 1)
        d = np.where(inside, dark * (1 - 0.35 * depth ** 2), d)
    return d


def photo(path):
    im = ImageOps.exif_transpose(Image.open(path)).convert("L")
    im = ImageOps.fit(im, (W, H), Image.LANCZOS)
    im = ImageOps.autocontrast(im, cutoff=1)
    return 1.0 - np.asarray(im, dtype=float) / 255.0


def main():
    d = photo(sys.argv[1]) if len(sys.argv) > 1 else landscape()
    ink = d > np.tile(bayer(8), (H // 8 + 1, W // 8 + 1))[:H, :W]
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgba[ink] = (*INK, 255)
    Image.fromarray(rgba, "RGBA").save(OUT, optimize=True)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
