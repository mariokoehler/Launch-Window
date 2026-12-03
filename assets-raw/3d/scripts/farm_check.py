"""Checks a farm run's workers against this PC: for each worker, one of the shots it rendered, three frames (the shot's
first, middle and last) rendered here from the saved file and compared with the worker's; then each worker's seconds a
frame over the run. Needs the run's saved files: run the batch with `--keep` (farm_batch.py).

    python assets-raw/3d/scripts/farm_check.py <run folder>      (X:\\Video\\LaunchWindow\\replay-3d\\farm\\<run>)

A frame past the shot's first is rendered after the frame before it, as the worker rendered it: a fresh start blurs less
(the README's Findings), so a frame rendered on its own differs from the worker's on any GPU. Like with like, the
pilot's workers matched within 9 levels in 255 (2026-12-03). The renders go to `check\\` in the run folder.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
FRAMES = Path(r"X:\Video\LaunchWindow\replay-3d\frames")


def main():
    run = Path(sys.argv[1])
    state = json.loads(next(iter(sorted(run.glob("state*.json"), key=lambda p: p.stat().st_mtime, reverse=True)))
                       .read_text(encoding="utf-8"))
    picked, times = {}, {}
    for name, s in state.items():
        for shot in s.get("shots", []):
            worker = shot.get("worker", "?")
            if shot.get("status") == "completed" and Path(shot["blend"]).exists():
                picked.setdefault(worker, (name, shot))
            if shot.get("seconds"):
                t = times.setdefault(worker, [0.0, 0])
                t[0] += shot["seconds"]
                t[1] += shot["last"] - shot["first"] + 1
    for worker, (secs, n) in sorted(times.items()):
        print(f"{worker}: {n} frames in {secs:.0f} s, {secs / n:.2f} s a frame")
    if not picked:
        sys.exit("no saved files left: run the batch with --keep")
    for worker, (name, shot) in sorted(picked.items()):
        a, b = shot["first"], shot["last"]
        out = run / "check" / name
        out.mkdir(parents=True, exist_ok=True)
        for f in sorted({a, (a + b) // 2, b}):
            subprocess.run([BLENDER, "-b", "-y", shot["blend"], "--render-output", str(out / "####"),
                            "--render-format", "PNG", "--render-frame", f"{max(a, f - 1)}..{f}"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
            x = np.asarray(Image.open(out / f"{f:04d}.png").convert("RGB"), dtype=np.int16)
            y = np.asarray(Image.open(FRAMES / name / f"{f:04d}.png").convert("RGB"), dtype=np.int16)
            d = np.abs(x - y)
            print(f"{worker} ({shot.get('gpu')}) {name} frame {f}: max {d.max()} mean {d.mean():.3f} "
                  f">8: {(d.max(axis=2) > 8).mean() * 100:.3f} %")


if __name__ == "__main__":
    main()
