"""Juno I's paint, as a cylindrical map for the rocket's main body (`scripts/juno1.py`).

Rows are height (row 0 = the rocket's top, the last row its base), columns the angle round the
body: u = atan2(y, x) / 2pi + 0.5, so the front (facing -Y, the camera's side) is u = 0.25.
Heights are in the reference drawing's units (`juno1.PX`, 1400 for the whole rocket), so the
two scripts share one set of numbers.

    python assets-raw/3d/textures/make_juno1_paint.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUT = HERE / "juno1-paint.png"

W, H = 2048, 4096          # angle x height
TOTAL_PX = 1400            # the drawing's height for the whole rocket
METRES = 21.2              # 68 ft 7 in, Juno I's length
RADIUS = 0.89              # 70 in body
S = METRES / TOTAL_PX      # metres per drawing unit
ROW = H / TOTAL_PX         # texture rows per drawing unit
CIRC = 2 * np.pi * RADIUS

WHITE = np.array([236, 234, 228])
BLACK = np.array([28, 28, 30])
TAIL = np.array([196, 197, 197])
SEAM = np.array([200, 199, 194])

# Black bands (top, bottom in drawing units) and the helix between the second and third.
BANDS = [(250, 268), (497, 513), (788, 805)]
HELIX = (513, 788)
HELIX_WIDTH = 0.15         # metres, across the stripe
SEAMS = [380, 570, 668, 870, 915, 1015, 1115]
TAIL_TOP = 1210


def rows(y):
    return int(round(y * ROW))


def main():
    img = np.empty((H, W, 3), np.float32)
    img[:] = WHITE
    img[rows(TAIL_TOP):] = TAIL

    for top, bottom in BANDS:
        img[rows(top):rows(bottom)] = BLACK

    # Two helices from the front at the top band to the back at the lower band: an inverted V
    # seen from the front, an S seen from the side.
    y0, y1 = HELIX
    r0, r1 = rows(y0), rows(y1)
    length = (y1 - y0) * S
    run = np.pi * RADIUS
    cos_phi = length / np.hypot(length, run)
    u = (np.arange(W) + 0.5) / W
    arc = ((u - 0.25 + 0.5) % 1.0 - 0.5) * CIRC          # metres from the front, -C/2..C/2
    for r in range(r0, r1):
        t = (r - r0) / (r1 - r0)
        for sign in (1, -1):
            d = np.abs(((arc - sign * run * t) + CIRC / 2) % CIRC - CIRC / 2) * cos_phi
            cover = np.clip(HELIX_WIDTH / 2 - d + 0.5 * (CIRC / W), 0, CIRC / W) / (CIRC / W)
            img[r] = img[r] * (1 - cover[:, None]) + BLACK * cover[:, None]

    for y in SEAMS:
        r = rows(y)
        img[r - 1:r + 1] = np.minimum(img[r - 1:r + 1], SEAM)

    out = Image.fromarray(img.clip(0, 255).astype(np.uint8))

    # "UE" (Redstone 29): front and back halfway down the helices, between their arms (as in the
    # launch photos); on the sides low, where the helices have passed.
    font = ImageFont.truetype(str(REPO / "assets/fonts/WorkSans-Medium.ttf"), 200)
    letter_m = 0.40                              # cap height in metres
    for u_at, y_at in ((0.25, 650), (0.75, 650), (0.0, 765), (0.5, 765)):
        stamp = Image.new("L", (520, 260), 0)
        ImageDraw.Draw(stamp).text((260, 130), "UE", fill=255, font=font, anchor="mm")
        stamp = stamp.crop(stamp.getbbox())
        tall = rows(letter_m / S)
        wide = int(round(stamp.width / stamp.height * letter_m / CIRC * W))
        stamp = stamp.resize((wide, tall), Image.LANCZOS)
        x = int(round(u_at * W - wide / 2)) % W
        y = rows(y_at) - tall // 2
        ink = Image.new("RGB", stamp.size, tuple(int(c) for c in BLACK))
        for dx in (0, -W):                       # wrap round the seam at u = 0
            out.paste(ink, (x + dx, y), stamp)

    out.save(OUT, optimize=True)
    print("wrote", OUT, out.size)


if __name__ == "__main__":
    main()
