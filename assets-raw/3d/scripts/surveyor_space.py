"""Surveyor from the climb to the landing (`surveyor-ascent`, `-deployment`, `-tpi`, `-trans-lunar-coast`,
`-lunar-approach`, `-landing`), three variants each, as frames, timed to the drawn clips' sidecars. The
Atlas-Centaur (atlas.py's "centaur" kind): Ranger's clips (ranger_space.py) through its PAYLOAD and SHIP
hooks. (shots/surveyor.md)
- landing: low over the ground on its three verniers, dust starting to fly, touchdown at 2.4 s in every
  variant. Success: it settles, the camera's mirror turns (the servo cue). Glitch: the verniers don't cut
  off and it bounces, coming down again at 3.8 s (as Surveyor 3 did). Failure: a hard touchdown, a leg folds
  and it tips onto its side (lander lost).

    blender -b --python assets-raw/3d/scripts/sv_<ascent|deploy|tpi|coast|approach|landing>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/surveyor_space.py -- --sidecars
"""
import json
import math
import os
import random
import sys
from pathlib import Path

os.environ.setdefault("LW_ATLAS", "centaur")   # before anything imports atlas (Viking's clips set "titan" first: kept)

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import lunar_ground  # noqa: E402
import puffs  # noqa: E402
import ranger_space as rs  # noqa: E402
import surveyor  # noqa: E402
import style_tests  # noqa: E402

FPS = 30
PREFIX = "surveyor"
smooth = launch_clip.smooth


def _folded(col, parent):
    root = surveyor.build(col, parent)
    surveyor.set_open(0.0)
    return root


def _key_open(f, u):
    surveyor.key_open(f, u)


rs.PAYLOAD = dict(build=_folded, root="sv", key_open=_key_open,
                  shroud_r=None if surveyor.MODEL else 1.65)    # (the model flies in the Atlas-Centaur model's fairing)
rs.SHIP = lambda col: surveyor.build(col)

TOUCH, CUT, BOUNCE_DOWN, TIP = 2.4, 2.2, 3.8, (2.4, 0.9)
MIRROR = {"success": 3.133, "glitch": 4.433, "failure": None}


def flat_spot(radius=6.0):
    """Somewhere near the middle where all three pads find the ground within 15 cm."""
    best = None
    for i in range(-6, 7):
        for j in range(-6, 7):
            x, y = i * 1.5, j * 1.5
            hs = [lunar_ground.height(x + surveyor.LEG_R * math.cos(2 * math.pi * k / 3), y + surveyor.LEG_R * math.sin(2 * math.pi * k / 3))
                  for k in range(3)]
            spread = max(hs) - min(hs)
            if best is None or spread < best[0]:
                best = (spread, x, y, sum(hs) / 3)
            if spread < 0.15:
                return Vector((x, y, sum(hs) / 3))
    return Vector((best[1], best[2], best[3]))


def build_landing(variant, n):
    rs.fresh()
    sc = bpy.context.scene
    launch_clip.VOLUME_RANGE = (0.5, 200.0)
    rs.black_space(sun_elev=18, sun_rot=150, below="moon", surface=True)
    lunar_ground.build(common.collection("ground"), radius=8000.0, seed=3, relief=0.0004, site="surveyor")   # a fairly level mare
    spot = flat_spot()
    lander = surveyor.build(common.collection("sv"))
    ret = surveyor.retro()
    for o in [ret] + list(ret.children_recursive):
        bpy.data.objects.remove(o, do_unlink=True)                 # dropped high above (the approach)
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    flames = []
    for v in surveyor.verniers():
        e = common.empty(f"{v.name}-exit", excol, v, (0, 0, 0))
        exhaust.flame(e, excol, nozzle_r=0.09, length=1.6, name=f"flame-{v.name}")
        flames.append(e)
    dust = puffs.material("puff-dust", density=1.6, white=(0.2, 0.19, 0.18), dark=(0.09, 0.085, 0.08), noise_scale=2.0)
    rnd = random.Random(21)
    A, B, P = 1.2, 16.8, 2.3                      # height above the touchdown point: A(1-u) + B(1-u)^P, u = t / TOUCH: from 18 m,
    #                                               slowing to 0.5 m/s as it touches (was 3 m/s, abrupt: user, 2026-12-07)
    off = TOUCH if variant != "glitch" else BOUNCE_DOWN - 0.25
    pivot_dir = Vector((math.cos(0.0), math.sin(0.0), 0.0))
    for f in range(n + 1):
        t = f / FPS
        if t < TOUCH:
            u = t / TOUCH
            z = A * (1 - u) + B * (1 - u) ** P
        elif variant == "glitch" and t < BOUNCE_DOWN:
            d = BOUNCE_DOWN - TOUCH                                   # up and down again, the verniers still pushing
            w = t - TOUCH
            z = 4 * 1.2 * (w / d) * (1 - w / d)
        else:
            z = 0.0
        m = Matrix.Translation(spot + Vector((0, 0, z)))
        if variant == "failure" and t >= TIP[0]:
            # a leg folds: it tips about the line through the other two pads
            phi = math.radians(82) * smooth((t - TIP[0]) / TIP[1]) ** 1.5
            edge = spot + pivot_dir * (-surveyor.LEG_R * 0.5)
            axis = Vector((0, 0, 1)).cross(pivot_dir).normalized()
            m = Matrix.Translation(edge) @ Matrix.Rotation(-phi, 4, axis) @ Matrix.Translation(-edge) @ m
            surveyor.key_collapse(f, smooth((t - TIP[0]) / 0.3))
        rs.keyed(lander, f, m)
        on = t < (CUT if variant != "glitch" else BOUNCE_DOWN - 0.25)
        for e in flames:
            rs.key_flame(e, f, (1.0 + 0.06 * math.sin(f * 2.3)) if on else 0.0, 1.0)
        # the verniers' blast lifts dust once it's low: straight out along the ground, no air to hold it
        if on and z < 6.0 and f % 2 == 0:
            for j in range(3):
                a = rnd.uniform(0, 2 * math.pi)
                d = Vector((math.cos(a), math.sin(a), 0.08))
                strength = (6.0 - z) / 6.0
                at = spot + Vector((0, 0, 0.1))
                puffs.emit(pcol, dust, f"blast-{f:03d}-{j}", f, range(f, n + 1),
                           lambda age, d=d, at=at, s=strength: at + d * (9.0 * s * age),
                           lambda age: 0.3 + 0.9 * math.sqrt(min(age, 1.5) / 1.5),
                           lambda age, s=strength: s * min(1.0, age / 0.05) * max(0.0, 0.5 * (1 - age / 1.3)))
    # dust where it comes down (and where it falls over)
    downs = [TOUCH] + ([BOUNCE_DOWN] if variant == "glitch" else []) + ([TIP[0] + TIP[1]] if variant == "failure" else [])
    for k, td in enumerate(downs):
        fd = int(round(td * FPS))
        big = 1.6 if (variant == "failure" and k == 1) else 1.0
        for j in range(18):
            a = rnd.uniform(0, 2 * math.pi)
            d = Vector((math.cos(a), math.sin(a), rnd.uniform(0.15, 0.5))).normalized()
            v = rnd.uniform(1.5, 4.0) * big
            at = spot + (pivot_dir * (surveyor.LEG_R * 0.6) if variant == "failure" and k == 1 else Vector())
            puffs.emit(pcol, dust, f"down{k}-{j}", fd, range(fd, n + 1),
                       lambda age, d=d, v=v, at=at: at + d * v * age + Vector((0, 0, -0.81 * age * age)),
                       lambda age: (0.25 + 0.5 * math.sqrt(min(age, 1.2) / 1.2)) * big,
                       lambda age: min(1.0, age / 0.04) * max(0.0, 0.55 * (1 - age / 1.6)))
    # the camera's mirror turns to look about (the servo cue)
    mt = MIRROR[variant]
    for f in range(n + 1):
        t = f / FPS
        surveyor.key_mirror(f, smooth((t - mt) / 1.0) if mt else 0.0)
    cam = style_tests.camera(location=tuple(spot + Vector((14.0, -20.0, 3.5))), target=tuple(spot + Vector((0, 0, 8.0))), lens=35)
    cam.data.clip_start, cam.data.clip_end = 0.2, 1.0e5
    for f in range(n + 1):
        t = f / FPS
        sc.frame_set(f)
        hz = lander.matrix_world.translation.z - spot.z
        loc = spot + Vector((14.0, -20.0, 3.5)) + Vector((-0.4, 0.6, 0.0)) * t
        aim = spot + Vector((0, 0, 1.4 + 0.75 * hz))
        rs.cam_keys(cam, f, loc, aim)
    rs.blur(0.3)


CLIPS_OF = {"ascent": f"{PREFIX}-ascent", "deploy": f"{PREFIX}-deployment", "tpi": f"{PREFIX}-tpi",
            "coast": f"{PREFIX}-trans-lunar-coast", "approach": f"{PREFIX}-lunar-approach", "landing": f"{PREFIX}-landing"}
BUILD = {"deploy": rs.build_deploy, "tpi": rs.build_tpi, "coast": rs.build_coast, "approach": rs.build_approach,
         "landing": build_landing}


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            d = rs.deploy_sidecar(clip, v) if which == "deploy" else rs.drawn(clip, v)
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    clip = CLIPS_OF[which]
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    d = rs.D(clip)
    if which == "tpi" and rs.PAYLOAD and rs.PAYLOAD.get("tpi_d"):
        d = dict(rs.PAYLOAD["tpi_d"])                # (a payload that unfolds slowly: its own, longer TPI)
    n = int(round(d[variant] * FPS))
    shots = rs.shots_of(which, variant)

    def build(shot):
        sc.frame_start, sc.frame_end = 0, n
        if which == "ascent":
            rs.build_ascent(variant, n, shot)
        else:
            BUILD[which](variant, n)
        sc.frame_start, sc.frame_end = 0, n

    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        build([s for s, f0 in shots if f0 <= int(round(t * FPS))][-1])
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / clip / f"{variant}-{t:.2f}.png")
        return
    nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
    first = nums[0] if nums else 0
    last = nums[1] if len(nums) > 1 else n
    for i, (shot, f0) in enumerate(shots):
        f1 = shots[i + 1][1] - 1 if i + 1 < len(shots) else n
        lo, hi = max(first, f0), min(last, f1)
        if lo <= hi:
            build(shot)
            launch_clip.render_frames(variant, lo, hi, clip=clip)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
