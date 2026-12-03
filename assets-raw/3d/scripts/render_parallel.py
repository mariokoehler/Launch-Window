"""Render a clip's frames in several Blender processes at once, each a slice of the frames.

    python assets-raw/3d/scripts/render_parallel.py <clip> <variant> [-j 3] [--script launch_clip.py]

EEVEE draws on the GPU, but Blender prepares every frame (animation, scene sync, saving the image)
on one CPU thread, so one process leaves the GPU waiting about half the time. Several processes,
each with its own thread, keep it busy. The frame count comes from the game's sidecar
(its own in assets-raw/3d/clips/, else the game's: duration x 30 fps, plus the frame at 0).
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
LOGS = Path(r"X:\Video\LaunchWindow\replay-3d\frames\logs")
FPS = 30


def sidecar(name):
    """A clip's sidecar: its own (assets-raw/3d/clips/, when the 3D clip's story has its own
    timing), else the game's."""
    own = HERE.parent / "clips" / f"{name}.json"
    return own if own.exists() else REPO / "assets" / "ui" / "replay" / f"{name}.json"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("variant")
    ap.add_argument("-j", type=int, default=3)   # 3: 68 s a clip, 2: 79 s, 1: 102 s (2026-11-29)
    ap.add_argument("--script", default="launch_clip.py")
    args = ap.parse_args()
    meta = json.loads(sidecar(f"{args.clip}-{args.variant}").read_text(encoding="utf-8"))
    last = int(round(meta["duration"] * FPS))
    n = last + 1
    cuts = [round(i * n / args.j) for i in range(args.j + 1)]
    LOGS.mkdir(parents=True, exist_ok=True)
    frames = LOGS.parent / f"{args.clip}-{args.variant}"
    for old in frames.glob("*.png"):        # a longer earlier render's frames would be published too
        old.unlink()
    start = time.time()
    procs = []
    for i in range(args.j):
        first, end = cuts[i], cuts[i + 1] - 1
        log = open(LOGS / f"{args.clip}-{args.variant}-{i}.log", "w")
        procs.append((subprocess.Popen([BLENDER, "-b", "--factory-startup", "--python",
                                        str(HERE / args.script), "--", args.variant, str(first), str(end)],
                                       stdout=log, stderr=subprocess.STDOUT), log, first, end))
    failed = 0
    for p, log, first, end in procs:
        p.wait()
        log.close()
        if p.returncode:
            failed += 1
            print(f"frames {first}-{end} failed (exit {p.returncode}); see {log.name}")
    print(f"{args.clip}-{args.variant}: {n} frames in {time.time() - start:.0f} s with {args.j} processes")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
