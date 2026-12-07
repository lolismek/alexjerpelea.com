"""Turn a picture into ASCII art and put it at the top of research.html.

    python tools/ascii.py path/to/picture.png

The art is real text inside an inline SVG, between the <!-- ascii:start --> and
<!-- ascii:end --> markers in research.html. SVG is used so the block scales
with the column on any screen, and textLength pins every row to the same width
whatever monospace font the reader has.

Light parts of the picture become ink and dark parts stay blank paper, so a
night scene reads as a drawing on a light page.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter, ImageOps

COLS = 170            # characters per row
CELL_W, CELL_H = 6, 8  # one character cell, in SVG units (font-size is 10)
RAMP = " .:-=+*#@"     # blank paper to heaviest ink
GAMMA = 1.5           # above 1 keeps the mid-tones light, so only highlights get heavy ink
FLOOR = 0.22          # anything darker than this stays blank
EQUALIZE = 0.6        # 0 = the picture as is, 1 = fully histogram-equalised
SHARPEN = 140         # unsharp-mask strength after shrinking
PAGE = Path(__file__).resolve().parent.parent / "research.html"


def to_rows(path):
    im = Image.open(path).convert("RGB")
    rows = round(COLS * CELL_W * im.height / im.width / CELL_H)
    g = ImageOps.grayscale(im)
    # lift the dark half of the picture: blend in a histogram-equalised copy,
    # so dim ground separates from the silhouettes standing on it
    g = Image.blend(g, ImageOps.equalize(g), EQUALIZE)
    g = g.filter(ImageFilter.GaussianBlur(im.width / COLS / 4))
    g = g.resize((COLS, rows), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.2, percent=SHARPEN))
    g = ImageOps.autocontrast(g, cutoff=0.5)
    v = np.asarray(g, dtype=float) / 255.0
    v = np.clip((v - FLOOR) / (1 - FLOOR), 0, 1) ** GAMMA
    idx = np.minimum((v * len(RAMP)).astype(int), len(RAMP) - 1)
    return ["".join(RAMP[i] for i in r) for r in idx]


def to_svg(rows, alt):
    w, h = COLS * CELL_W, len(rows) * CELL_H
    esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;").replace(" ", " ")
    lines = [
        f'      <svg class="ascii" viewBox="0 0 {w} {h}" role="img" aria-label="{alt}" xmlns="http://www.w3.org/2000/svg">'
    ]
    for i, r in enumerate(rows):
        if r.strip():
            lines.append(f'        <text x="0" y="{(i + 1) * CELL_H - 1}" textLength="{w}">{esc(r)}</text>')
    lines.append("      </svg>")
    return "\n".join(lines)


def main():
    rows = to_rows(sys.argv[1])
    alt = sys.argv[2] if len(sys.argv) > 2 else "ASCII art"
    s = PAGE.read_text()
    a, b = s.index("<!-- ascii:start -->"), s.index("<!-- ascii:end -->")
    s = s[: a + len("<!-- ascii:start -->")] + "\n" + to_svg(rows, alt) + "\n      " + s[b:]
    PAGE.write_text(s)
    print(f"{COLS} x {len(rows)} characters written into {PAGE.name}")


if __name__ == "__main__":
    main()
