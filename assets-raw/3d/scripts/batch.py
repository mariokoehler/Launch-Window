"""Render and publish several clips, every variant, one after another; then refresh the index.

    python assets-raw/3d/scripts/batch.py <clip>:<script> [<clip>:<script> ...] [--variants success,glitch,failure]

A clip that fails is reported and skipped; the rest go on. The cue check runs first and stops the
batch if a sidecar names a sound the game doesn't have.
"""
import argparse
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def run(args):
    return subprocess.run([sys.executable] + args, cwd=REPO).returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("jobs", nargs="+")
    ap.add_argument("--variants", default="success,glitch,failure")
    a = ap.parse_args()
    if run([str(HERE / "check_cues.py")]):
        sys.exit("cue check failed")
    failed = []
    for job in a.jobs:
        clip, script = job.split(":")
        for v in a.variants.split(","):
            if run([str(HERE / "render_parallel.py"), clip, v, "--script", script]) or \
                    run([str(HERE / "publish_clip.py"), f"{clip}-{v}"]):
                failed.append(f"{clip}-{v}")
                print(f"FAILED {clip}-{v}")
    run([str(HERE.parent / "shots" / "make_index.py")])
    print("failed:", ", ".join(failed) if failed else "none")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
