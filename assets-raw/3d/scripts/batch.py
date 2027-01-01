"""Render and publish several clips, every variant, one after another; then refresh the index.

    python assets-raw/3d/scripts/batch.py <clip>:<script> [<clip>:<script> ...] [--variants success,glitch,failure] [-j 3]

`-j`: how many Blenders render a clip at once (render_parallel.py's `-j`; 1 beside other work).
A clip that fails is reported and skipped; the rest go on. The cue check runs first and stops the
batch if a sidecar names a sound the game doesn't have. The renders live on the shared drive (X:): before each
clip the batch waits for it to be reachable, and a clip that failed because it went away (the NAS's
nightly shutdown) is tried once more when it's back. A file `PAUSE` beside the renders holds every batch
before its next clip until it's deleted (to free the GPU for something else).
"""
import argparse
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUT = Path(r"X:\Video\LaunchWindow\replay-3d")


PAUSE = OUT / "PAUSE"                                   # while this file exists, batches wait before their next clip (the GPU free)


def wait_while_paused():
    if not PAUSE.exists():
        return
    print(f"paused: delete {PAUSE} to go on", flush=True)
    t0 = time.time()
    while PAUSE.exists():
        time.sleep(30)
    print(f"resumed after {(time.time() - t0) / 60:.0f} min", flush=True)


def wait_for_out():
    if OUT.exists():
        return
    print(f"waiting for {OUT} (the NAS)", flush=True)
    t0 = time.time()
    while not OUT.exists():
        time.sleep(60)
    print(f"{OUT} back after {(time.time() - t0) / 60:.0f} min", flush=True)


def run(args):
    return subprocess.run([sys.executable] + args, cwd=REPO).returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("jobs", nargs="+")
    ap.add_argument("--variants", default="success,glitch,failure")
    ap.add_argument("-j", dest="procs", type=int, default=3)
    a = ap.parse_args()
    if run([str(HERE / "check_cues.py")]):
        sys.exit("cue check failed")
    failed = []
    for job in a.jobs:
        clip, script = job.split(":")
        for v in a.variants.split(","):
            for attempt in (1, 2):
                wait_for_out()
                wait_while_paused()
                ok = not (run([str(HERE / "render_parallel.py"), clip, v, "-j", str(a.procs), "--script", script]) or
                          run([str(HERE / "publish_clip.py"), f"{clip}-{v}"]))
                if ok or OUT.exists():                 # (a real failure, not the NAS gone: no second try)
                    break
                print(f"{clip}-{v}: the NAS went away; trying again when it's back", flush=True)
            if not ok:
                failed.append(f"{clip}-{v}")
                print(f"FAILED {clip}-{v}")
    run([str(HERE.parent / "shots" / "make_index.py")])
    print("failed:", ", ".join(failed) if failed else "none")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
