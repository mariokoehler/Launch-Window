"""The `archival` look: a render graded like 1950s colour reversal film, after the render.

Faded and warm (blacks lifted towards brown, highlights towards cream), less saturated, a soft
S-curve, halation (bright edges bleeding red-orange, as on old film), a slight softness, grain and
a vignette. Runs in the system Python (PIL and numpy), not in Blender:

    python assets-raw/3d/scripts/grade_archival.py <in.png> <out.png> [seed] [--no-grain]

For a clip, each frame gets its own seed so the grain moves. Grain is hard on a video codec
(new random detail every frame, nothing to predict from the last), so `--no-grain` leaves it out;
if grain is wanted in the game, the client could add it at playback instead.
"""
import sys

import numpy as np
from PIL import Image, ImageFilter


def grade(img, seed=0, grain=True):
    rgb = np.asarray(img.convert("RGB"), np.float32) / 255.0
    h, w, _ = rgb.shape

    # Halation: blur the brightest parts and add them back, tinted red-orange.
    lum = rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    bright = np.clip((lum - 0.7) / 0.3, 0, 1)
    glow = Image.fromarray((bright * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(radius=w / 260))
    glow = np.asarray(glow, np.float32)[..., None] / 255.0
    rgb = rgb + glow * np.array([0.22, 0.08, 0.02], np.float32)

    # Less saturation, then a warm, faded tone curve per channel.
    lum = (rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    rgb = lum + (rgb - lum) * 0.72
    s = np.clip(rgb, 0, 1)
    s = s * s * (3 - 2 * s) * 0.55 + s * 0.45                  # soft S-curve
    lift = np.array([0.075, 0.055, 0.035], np.float32)          # brown blacks
    top = np.array([0.97, 0.93, 0.82], np.float32)              # cream whites
    rgb = lift + s * (top - lift)

    # Softness, as from an old lens and a duplicate print.
    soft = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(radius=w / 1400))
    rgb = np.asarray(soft, np.float32) / 255.0

    # Vignette.
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)) / np.sqrt(2)
    rgb *= (1 - 0.45 * d ** 2.2)[..., None]

    if not grain:
        return Image.fromarray((np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8))

    # Grain: luminance noise, a little coarser than a pixel.
    rng = np.random.default_rng(seed)
    gw, gh = int(w / 1.6), int(h / 1.6)
    grain = rng.normal(0, 1, (gh, gw)).astype(np.float32)
    grain = np.asarray(Image.fromarray(grain).resize((w, h), Image.BILINEAR))
    amount = 0.045 * (1 - 0.5 * np.clip(rgb.mean(-1), 0, 1))    # more grain in the shadows
    rgb += (grain * amount)[..., None]

    return Image.fromarray((np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    src, dst = args[0], args[1]
    seed = int(args[2]) if len(args) > 2 else 0
    grade(Image.open(src), seed, grain="--no-grain" not in sys.argv).save(dst)
    print("wrote", dst)
