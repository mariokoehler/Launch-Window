"""Lunar Orbiter from the climb to lunar orbit (`lunar-orbiter-ascent`, `-deployment`, `-tpi`, `-trans-lunar-coast`,
`-lunar-approach`, `-lunar-orbit`), three variants each, as frames, timed to the drawn clips' sidecars (the same
timings as Ranger's). The Atlas-Agena D: Ranger's clips (ranger_space.py) with Lunar Orbiter on the Agena,
under a wider shroud, through its PAYLOAD and SHIP hooks. (shots/lunar-orbiter.md)
- lunar orbit: over the Moon, holding its attitude, the lenses down, the ground turning below. Glitch: it
  drifts off its attitude and the jets bring it back (safe mode). Failure: it tumbles and passes into the
  Moon's shadow (data lost).

    blender -b --python assets-raw/3d/scripts/lo_<ascent|deploy|tpi|coast|approach|orbit>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/lunar_orbiter_space.py -- --sidecars
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import launch_clip  # noqa: E402
import lunar_orbiter  # noqa: E402
import moon  # noqa: E402
import ranger_space as rs  # noqa: E402
import style_tests  # noqa: E402
import vostok_flight  # noqa: E402

FPS = 30
PREFIX = "lunar-orbiter"
MOON_SCALE = 0.05
smooth = launch_clip.smooth


def _folded(col, parent):
    root = lunar_orbiter.build(col, parent)
    lunar_orbiter.set_open(0.0)
    return root


def _open(col):
    return lunar_orbiter.build(col)


rs.PAYLOAD = dict(build=_folded, root="lo", key_open=lambda f, u: lunar_orbiter.key_open(f, u), shroud_r=0.98)
LO_OPEN, LO_OPEN_S = rs.TP_OPEN + 1.6, 2.0   # the model's panels: they fold under the deck and swing aft past the
#                                               adapter, so they open once it is clear, over 2 s (the TPI 3 s longer)
if lunar_orbiter.MODEL:            # (the model's own one-piece shroud, in the ascent too)
    import craft_models  # noqa: E402
    rs.PAYLOAD.update(shroud_r=None, shroud=craft_models.lunar_orbiter_shroud,
                      key_open=lambda f, u: lunar_orbiter.key_open(f, smooth((f / FPS - LO_OPEN) / LO_OPEN_S)))
rs.SHIP = _open

OR_FORK = 3.1


def build_orbit(variant, n):
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.1, 80.0)
    rs.black_space(sun_elev=25, sun_rot=210, below="moon")
    sunlamp = next(o for o in bpy.data.objects if o.type == "LIGHT")
    e0 = sunlamp.data.energy
    cam = style_tests.camera(location=(4.5, -7.5, 2.5), target=(0.0, 0.0, -0.4), lens=30)
    cam.data.clip_start, cam.data.clip_end = 0.1, 5.0e6
    h = 1.0e5 * MOON_SCALE                         # mapping orbits came down to about 50 km; drawn a little higher
    c = Vector((0, 0, -(moon.R * MOON_SCALE + h)))
    m = moon.build(common.collection("moono"), c, Vector((0, 0, 1)), turn=20.0)
    m.scale = (MOON_SCALE,) * 3
    bpy.context.view_layer.update()
    base = m.matrix_world.copy()
    lo = _open(common.collection("lo"))
    jet_at = Vector((0.6, 0.0, 1.6))
    if lunar_orbiter.MODEL:            # (its camera window on -Y: turned to the Moon, the door open)
        lo.matrix_world = Matrix.Rotation(math.radians(90), 4, "X") @ lo.matrix_world
        door = bpy.data.objects["lo-model-LO_CameraDoor"]
        door.rotation_axis_angle[0] = math.radians(door["open_deg"])
        jet_at = Matrix.Rotation(math.radians(90), 3, "X") @ jet_at
        bpy.context.view_layer.update()
    p0 = lo.matrix_world.copy()
    pcol = common.collection("puffs")
    for f in range(n + 1):
        t = f / FPS
        m.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(math.radians(-1.6) * t, 4, "Y") @ Matrix.Translation(-c) @ base
        m.keyframe_insert("location", frame=f)
        m.keyframe_insert("rotation_euler", frame=f)
        att = Matrix()
        if variant == "glitch" and t > OR_FORK:
            ang = math.radians(25) * smooth((t - OR_FORK) / 0.6) * (1 - smooth((t - 4.4) / 1.2))
            att = Matrix.Rotation(ang, 4, Vector((1.0, 0.4, 0.0)).normalized())
        if variant == "failure" and t > OR_FORK:
            att = Matrix.Rotation(math.radians(70) * (t - OR_FORK) ** 1.3, 4, Vector((1.0, 0.6, 0.3)).normalized())
        mid = Matrix.Translation((0, 0, 1.0))
        rs.keyed(lo, f, mid @ att @ mid.inverted() @ p0)
        sunlamp.data.energy = e0 * (1.0 - 0.88 * smooth((t - 3.6) / 1.4)) if variant == "failure" else e0   # (a faint earthshine stays)
        sunlamp.data.keyframe_insert("energy", frame=f)
        rs.cam_keys(cam, f, Vector((4.5, -7.5, 2.5)) + Vector((0.05, -0.04, 0.0)) * t, Vector((0.0, 0.0, -0.4)))
    if variant == "glitch":
        vostok_flight.jets(pcol, "jet", jet_at, int(round((OR_FORK + 1.2) * FPS)), n, Vector((0, -1, 0)), 61)
    rs.blur(0.2)


CLIPS_OF = {"ascent": f"{PREFIX}-ascent", "deploy": f"{PREFIX}-deployment", "tpi": f"{PREFIX}-tpi",
            "coast": f"{PREFIX}-trans-lunar-coast", "approach": f"{PREFIX}-lunar-approach", "orbit": f"{PREFIX}-lunar-orbit"}
BUILD = {"deploy": rs.build_deploy, "tpi": rs.build_tpi, "coast": rs.build_coast, "approach": rs.build_approach, "orbit": build_orbit}


def durations(which):
    """The drawn lengths; the model's TPI Ranger's model's (3 s longer: it unfolds after the adapter is clear)."""
    if which == "tpi" and lunar_orbiter.MODEL:
        return dict(rs.TPI_D)
    return rs.D(CLIPS_OF[which])


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            d = rs.deploy_sidecar(clip, v) if which == "deploy" else dict(rs.drawn(clip, v), duration=durations(which)[v])
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    clip = CLIPS_OF[which]
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(durations(which)[variant] * FPS))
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
