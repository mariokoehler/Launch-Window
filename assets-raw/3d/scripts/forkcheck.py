"""Checks the rule that a clip's variants fork late: for every published clip (all three variants in the look's
folder), the frame 0.6 s before its earliest reveal, in each variant, and how far the glitch's and failure's
differ from the success's (mean absolute difference, 0-255). A clip over the limit is listed with
FORKS EARLY; a contact sheet of those frames is written beside the clips when asked.

    python assets-raw/3d/scripts/forkcheck.py [prefix] [--limit 6] [--sheet out.png]
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageStat

ROOT = Path(r"O:/Video/LaunchWindow/replay-3d/clean")
VARIANTS = ("success", "glitch", "failure")


def frame(clip, t, tmp):
    out = tmp / f"{clip.stem}.png"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{max(t, 0.0):.3f}", "-i", str(clip), "-frames:v", "1",
                    "-vf", "scale=320:180", str(out)], check=False)
    return Image.open(out).convert("RGB") if out.exists() else None


def main():
    args = sys.argv[1:]
    prefix = args[0] if args and not args[0].startswith("--") else ""
    limit = float(args[args.index("--limit") + 1]) if "--limit" in args else 6.0
    sheet = args[args.index("--sheet") + 1] if "--sheet" in args else None
    bases = sorted({p.stem.rsplit("-", 1)[0] for p in ROOT.glob(f"{prefix}*-success.webm")})
    tmp = Path(tempfile.mkdtemp())
    rows = []
    bad = 0
    for base in bases:
        clips = [ROOT / f"{base}-{v}.webm" for v in VARIANTS]
        if not all(c.exists() and c.with_suffix(".json").exists() for c in clips):
            continue
        reveal = min(json.loads(c.with_suffix(".json").read_text(encoding="utf-8"))["revealAt"] for c in clips)
        t = reveal - 0.6
        ims = [frame(c, t, tmp) for c in clips]
        if any(i is None for i in ims):
            print(f"{base}: no frame at {t:.2f} s")
            continue
        diffs = [sum(ImageStat.Stat(ImageChops.difference(ims[0], im)).mean) / 3 for im in ims[1:]]
        early = max(diffs) > limit
        bad += early
        print(f"{base:52s} at {t:5.2f} s  glitch {diffs[0]:5.1f}  failure {diffs[1]:5.1f}" + ("  FORKS EARLY" if early else ""))
        rows.append((f"{base} @{t:.2f}", ims, early))
    if sheet and rows:
        s = Image.new("RGB", (280 + 3 * 320, 180 * len(rows)), (20, 20, 20))
        d = ImageDraw.Draw(s)
        for i, (name, ims, early) in enumerate(rows):
            d.text((6, i * 180 + 84), name, fill=(255, 90, 90) if early else (230, 230, 230))
            for k, im in enumerate(ims):
                s.paste(im, (280 + k * 320, i * 180))
        s.save(sheet)
    print(f"{len(rows)} clips, {bad} forking early (mean difference over {limit})")


if __name__ == "__main__":
    main()
