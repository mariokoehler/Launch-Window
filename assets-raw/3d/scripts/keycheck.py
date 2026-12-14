"""Checks a clip's keyed motion without rendering (launch_clip.keycheck_dump): every variant built at its fork, then
- **parting early:** any object (not a puff or flame) whose place or visibility differs from the success's before the fork
  (0.5 s before the clip's earliest reveal), beyond 2 cm;
- **pops:** a jump in one frame much larger than the object's usual step (over 25 cm, 8 times its median step and 3 times
  the step before: a far planet easing away isn't one), in any
  variant (not cameras, whose jumps are cuts, nor the first frames, where a later shot starts, nor the suit's limb aims).
A hidden part counts as 1 m away from a shown one, one turned more than 3 degrees from it as 0.5 m; flames count (their
visibility tells a burn apart), puffs don't. A clip of several shots dumps only the shot its still falls in (a cut
failure's own shot then reads as parting from the start: check those by eye).

    python assets-raw/3d/scripts/keycheck.py <entry script> <clip> [<entry script> <clip> ...]
"""
import json
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from statistics import median

BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
HERE = Path(__file__).resolve().parent
CLIPS = HERE.parents[2] / "assets" / "ui" / "replay"   # (the 3D clips' sidecars, the game's since the movie pack)
GAME = HERE.parents[1] / "replay" / "drawn-sidecars"   # (the drawn clips' sidecars)


def sidecar(clip, v):
    for d in (CLIPS, GAME):
        p = d / f"{clip}-{v}.json"
        if p.exists():
            return json.loads(p.read_text(encoding="utf-8"))
    raise FileNotFoundError(clip)


def dump(entry, v, t, out):
    env = dict(os.environ, LW_KEYCHECK=str(out))
    subprocess.run([BLENDER, "-b", "--factory-startup", "--python", str(HERE / entry), "--", v, "--still", f"{t:.2f}"],
                   env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    return json.loads(out.read_text(encoding="utf-8")) if out.exists() else None


def check(entry, clip):
    try:
        sides = {v: sidecar(clip, v) for v in ("success", "glitch", "failure")}
    except FileNotFoundError:
        print(f"{clip:44s} no sidecar")
        return
    fork = min(s["revealAt"] for s in sides.values()) - 0.5
    tmp = Path(tempfile.mkdtemp())
    data = {v: dump(entry, v, max(0.0, fork), tmp / f"{v}.json") for v in sides}
    if any(d is None for d in data.values()):
        print(f"{clip:44s} no dump ({', '.join(v for v, d in data.items() if d is None)})")
        return
    ff = int(round(fork * 30))
    problems = []
    base = data["success"]
    idx = {n: i for i, n in enumerate(base["names"])}
    early = {}
    for v in ("glitch", "failure"):
        d = data[v]
        for j, name in enumerate(d["names"]):
            i = idx.get(name)
            if i is None:
                continue
            worst = 0.0
            for f in range(min(ff, len(d["frames"]), len(base["frames"]))):      # (up to the fork, not at it)
                a, b = base["frames"][f][i], d["frames"][f][j]
                dist = sum((a[k] - b[k]) ** 2 for k in range(3)) ** 0.5
                dot = min(1.0, abs(sum(a[3 + k] * b[3 + k] for k in range(4))))
                if 2 * math.degrees(math.acos(dot)) > 3.0:         # turned apart (a hatch on its hinge) counts as 0.5 m
                    dist = max(dist, 0.5)
                if a[7] != b[7]:
                    dist = max(dist, 1.0)
                worst = max(worst, dist)
            if worst > 0.02:
                early.setdefault(v, []).append((worst, name))
    for v, parts in early.items():                   # the worst few a variant
        parts.sort(reverse=True)
        problems.append(f"{v} parts early: " + ", ".join(f"{nm} ({w:.2f} m)" for w, nm in parts[:4])
                        + (f" and {len(parts) - 4} more" if len(parts) > 4 else "") + f" (before {fork:.2f} s)")
    for v, d in data.items():
        for j, name in enumerate(d["names"]):
            if name.startswith("cam") or "flame" in name or "exit" in name:     # (a camera's jump is a cut; flames scale)
                continue
            if name.endswith("-aim"):                     # (astronaut.py's suit aims: 5 m out along a limb, they swing 9 times
                continue                                  # its hand's step; the same limbs pass as the stick figure's)
            steps = []
            for f in range(1, len(d["frames"])):
                a, b = d["frames"][f - 1][j], d["frames"][f][j]
                steps.append(sum((a[k] - b[k]) ** 2 for k in range(3)) ** 0.5)
            moving = [s for s in steps if s > 1e-4]
            if len(moving) < 3:
                continue
            med = median(moving)
            for f, s in enumerate(steps, 1):
                if f > 2 and s > 0.25 and s > 8 * med and s > 3 * steps[f - 2]:     # (a jump, not a smooth speeding up)
                    problems.append(f"{v} pops: {name} {s:.2f} m at frame {f} ({f / 30:.2f} s; usual {med:.3f})")
                    break
    print(f"{clip:44s} fork {fork:.2f} s: " + ("ok" if not problems else f"{len(problems)} problem(s)"))
    for p in problems[:12]:
        print("    " + p)


if __name__ == "__main__":
    args = sys.argv[1:]
    for k in range(0, len(args), 2):
        check(args[k], args[k + 1])
