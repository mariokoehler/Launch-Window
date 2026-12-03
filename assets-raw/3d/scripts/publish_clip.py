"""Rendered frames to the game's clip size, in both looks, with the sidecar beside each.

    python assets-raw/3d/scripts/publish_clip.py <clip>-<variant> [--kbps 800]

Reads X:\\Video\\LaunchWindow\\replay-3d\\frames\\<clip>-<variant>\\*.png (1920 x 1080), writes
  replay-3d\\clean\\<clip>-<variant>.webm     scaled to 960 x 540
  replay-3d\\archival\\<clip>-<variant>.webm  graded (grade_archival.py, no grain), then scaled
as VP9 at the game's 800 kbps, 30 fps, and copies the game's sidecar (assets/ui/replay/<name>.json:
length, reveal, sound cues) beside each, so the replayer plays them with the game's timing and
sounds. The rendered clip must be exactly the sidecar's length; it says so if not. Copies
assets-raw/3d/clips/rules.json there too, when it exists.
"""
import argparse
import json
import multiprocessing
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grade_archival import grade  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = Path(r"X:\Video\LaunchWindow\replay-3d")
REPO = Path(__file__).resolve().parents[3]
SIZE = (960, 540)
FPS = 30


def encode(frames, out, kbps):
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
                    "-i", str(frames / "%04d.png"), "-an", "-c:v", "libvpx-vp9", "-b:v", f"{kbps}k",
                    "-pix_fmt", "yuv420p", str(out)], check=True)


def _frame(job):
    src, dst, look, i = job
    im = Image.open(src).convert("RGB")
    if look == "archival":
        im = grade(im, i, grain=False)
    im.resize(SIZE, Image.LANCZOS).save(dst, compress_level=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--kbps", type=int, default=800)
    ap.add_argument("--looks", default="clean",
                    help="clean (chosen, user 2026-11-29) or clean,archival")
    args = ap.parse_args()
    src = ROOT / "frames" / args.name
    frames = sorted(src.glob("*.png"))
    if not frames:
        sys.exit(f"no frames in {src}")
    own = HERE.parent / "clips" / f"{args.name}.json"           # the 3D clip's own timing
    sidecar = own if own.exists() else REPO / "assets" / "ui" / "replay" / f"{args.name}.json"
    meta = json.loads(sidecar.read_text(encoding="utf-8"))
    length = (len(frames) - 1) / FPS
    if abs(length - meta["duration"]) > 0.5 / FPS:
        print(f"warning: {len(frames)} frames make {length:.3f} s, the sidecar says {meta['duration']}")

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        looks = args.looks.split(",")
        for look in looks:
            (tmp / look).mkdir()
        # Grading and scaling are CPU work, one frame at a time: spread them over the cores.
        jobs = [(str(f), str(tmp / look / f"{i:04d}.png"), look, i)
                for look in looks for i, f in enumerate(frames)]
        with multiprocessing.Pool() as pool:
            pool.map(_frame, jobs, chunksize=4)
        for look in looks:
            d = tmp / look
            out = ROOT / look / f"{args.name}.webm"
            encode(d, out, args.kbps)
            shutil.copyfile(sidecar, out.with_suffix(".json"))
            # the 3D clips' own rules (a program's own clip the game doesn't name yet): the replayer
            # reads them from the look's folder (ReplayClips.load); they join replay-clips.json when
            # the 3D clips ship
            rules = HERE.parent / "clips" / "rules.json"
            if rules.exists():
                shutil.copyfile(rules, ROOT / look / "rules.json")
            print(f"{look}: {out} ({out.stat().st_size // 1024} KB)")
    # a draft render (launch_clip.render_frames' DRAFT mark) listed for the final pass; a full one taken off the list
    drafts = ROOT / "draft-clips.txt"
    listed = drafts.read_text(encoding="utf-8").split() if drafts.exists() else []
    if (src / "DRAFT").exists() and args.name not in listed:
        listed.append(args.name)
    elif not (src / "DRAFT").exists() and args.name in listed:
        listed.remove(args.name)
    if listed or drafts.exists():
        drafts.write_text("".join(f"{n}\n" for n in listed), encoding="utf-8")


if __name__ == "__main__":
    main()
