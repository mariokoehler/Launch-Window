"""Checks a clip's keyed motion without rendering (launch_clip.keycheck_dump): every variant built at its fork, then
- **parting early:** any object (not a puff or flame) whose place or visibility differs from the success's before the fork
  (0.5 s before the clip's earliest reveal), beyond 2 cm;
- **pops:** a jump in one frame much larger than the object's usual step (over 25 cm and 8 times its median step), in any
  variant.

    python assets-raw/3d/scripts/keycheck.py <entry script> <clip> [<entry script> <clip> ...]
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from statistics import median

BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
HERE = Path(__file__).resolve().parent
CLIPS = HERE.parent / "clips"
GAME = HERE.parents[2] / "assets" / "ui" / "replay"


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
    sides = {v: sidecar(clip, v) for v in ("success", "glitch", "failure")}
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
    for v in ("glitch", "failure"):
        d = data[v]
        for j, name in enumerate(d["names"]):
            i = idx.get(name)
            if i is None:
                continue
            worst = 0.0
            for f in range(min(ff, len(d["frames"]) - 1, len(base["frames"]) - 1) + 1):
                a, b = base["frames"][f][i], d["frames"][f][j]
                dist = sum((a[k] - b[k]) ** 2 for k in range(3)) ** 0.5
                if a[7] != b[7]:
                    dist = max(dist, 1.0)
                worst = max(worst, dist)
            if worst > 0.02:
                problems.append(f"{v} parts early: {name} ({worst:.2f} m before {fork:.2f} s)")
    for v, d in data.items():
        for j, name in enumerate(d["names"]):
            steps = []
            for f in range(1, len(d["frames"])):
                a, b = d["frames"][f - 1][j], d["frames"][f][j]
                steps.append(sum((a[k] - b[k]) ** 2 for k in range(3)) ** 0.5)
            moving = [s for s in steps if s > 1e-4]
            if len(moving) < 3:
                continue
            med = median(moving)
            for f, s in enumerate(steps, 1):
                if s > 0.25 and s > 8 * med:
                    problems.append(f"{v} pops: {name} {s:.2f} m at frame {f} ({f / 30:.2f} s; usual {med:.3f})")
                    break
    print(f"{clip:44s} fork {fork:.2f} s: " + ("ok" if not problems else f"{len(problems)} problem(s)"))
    for p in problems[:12]:
        print("    " + p)


if __name__ == "__main__":
    args = sys.argv[1:]
    for k in range(0, len(args), 2):
        check(args[k], args[k + 1])
