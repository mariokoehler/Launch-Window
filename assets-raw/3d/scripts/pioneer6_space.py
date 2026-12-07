"""Pioneer 6 (December 1965, the first of four Pioneers in orbit round the Sun) from the climb to its measurements:
`pioneer-6-ascent`, `-deployment`, `-tpi`, `-sun-measurements`; three variants each, as frames, timed to the drawn
sidecars (Pioneer 2's timings). Pioneer 2's clips (pioneer2_space.py) on the Delta E (`LW_DELTA=delta-e`) with
the Pioneer 6 drum; the pad clips are Biosatellite's Delta through the look's rules. (shots/pioneer-6.md)
- TPI: the X-258's burn on its spin table, the probe let go, its booms swinging out as it spins.
- sun measurements: the drum spinning in deep space, its booms out, lit from over the camera's shoulder. Glitch: it wobbles (safe mode) and settles. Failure: its spin goes to a tumble and it drifts on.

    blender -b --python assets-raw/3d/scripts/p6_<ascent|deploy|tpi|sun>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/pioneer6_space.py -- --sidecars
"""
import json
import math
import os
import sys
from pathlib import Path

os.environ["LW_DELTA"] = "delta-e"
os.environ["LW_PREFIX"] = "pioneer-6"

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import launch_clip  # noqa: E402
import pioneer2_space as p2s  # noqa: E402
import pioneer6_probe  # noqa: E402
import ranger_space as rs  # noqa: E402
import style_tests  # noqa: E402

FPS = 30
smooth = launch_clip.smooth
keyed, cam_keys = rs.keyed, rs.cam_keys
p2s.PROBE = pioneer6_probe.build
rs.VIEW = 0.4
p2s.SPIN = rs.SPIN = 0.6                  # the drum's spin in every clip, drawn slower than its once a second (as the sun measurements)

SU_FORK = 3.1


SU_SUN = os.environ.get("LW_P6_SUN", "1") != "0"   # the Sun in the frame (user, 2026-12-07); 0: the old close shot
SU_LENS, SU_DIST = 500.0, 103.0                     # a long lens from far off: the whole probe, the Sun a sixth of the frame
SU_DIAM = 0.7                                       # (degrees) the Sun's size from 0.75-0.8 AU (Pioneer 9's and 6's perihelia)
SU_OFF = (1.15, 0.55)                               # (degrees) the Sun right of and above the probe in the frame
SU_EL, SU_ROT = 14.0, 200.0                         # the Sun's direction: behind the probe as the camera sees it


def sun_camera():
    """The camera's place and aim: looking toward the Sun past the probe, the Sun SU_OFF off the axis."""
    el, rot = math.radians(SU_EL), math.radians(SU_ROT)
    f = Vector((math.sin(rot) * math.cos(el), math.cos(rot) * math.cos(el), math.sin(el)))
    r = f.cross(Vector((0, 0, 1))).normalized()
    u = r.cross(f)
    v = (f - math.tan(math.radians(SU_OFF[0])) * r - math.tan(math.radians(SU_OFF[1])) * u).normalized()
    aim = Vector((0.0, 0.0, 0.5))
    return aim - v * SU_DIST, aim, f


def build_sun(variant, n):
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.05, 60.0)
    if SU_SUN:
        import sun_disc
        rs.black_space(sun_elev=SU_EL, sun_rot=SU_ROT)  # the Sun behind the probe: it lights the rims
        loc, aim, f = sun_camera()
        fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "SUN"))   # the cells read: a soft light from the
        fill.data.energy, fill.data.angle = 2.2, math.radians(30)                 # camera's side (no source in space,
        bpy.context.scene.collection.objects.link(fill)                           # the look's own)
        fill.rotation_euler = ((loc - aim).normalized() + Vector((0, 0, 0.4))).normalized().to_track_quat("Z", "Y").to_euler()
        cam = style_tests.camera(location=tuple(loc), target=tuple(aim), lens=SU_LENS)
        cam.data.clip_start, cam.data.clip_end = 1.0, 2.0e4
        sun_disc.build(f, distance=9000.0, diameter_deg=SU_DIAM, at=loc)
    else:
        rs.black_space(sun_elev=20, sun_rot=345)        # over the camera's shoulder: the cells lit, the Sun out of frame
        cam = style_tests.camera(location=(3.2, 4.0, 0.9), target=(0.0, 0.0, 0.5), lens=35)
        cam.data.clip_start, cam.data.clip_end = 0.05, 1.0e4
    p = pioneer6_probe.build(common.collection("p6"))
    pioneer6_probe.set_booms(1.0)
    p0 = Matrix.Rotation(math.radians(12), 4, "X")
    spin = 0.0
    for f in range(n + 1):
        t = f / FPS
        spin += 2 * math.pi * 0.6 / FPS                  # drawn slower than its once a second
        wob = 0.0
        if variant == "glitch" and t > SU_FORK:
            wob = math.radians(20) * smooth((t - SU_FORK) / 0.5) * (1 - smooth((t - 4.6) / 1.2))
        if variant == "failure" and t > SU_FORK:
            wob = math.radians(75) * smooth((t - SU_FORK) / 1.8)
        nut = Matrix.Rotation(wob, 4, Vector((math.cos(spin * 0.5), math.sin(spin * 0.5), 0.0)))
        drift = Vector((-0.25, -0.1, 0.0)) * max(0.0, t - SU_FORK) ** 2 if variant == "failure" else Vector()
        keyed(p, f, Matrix.Translation(drift) @ nut @ p0 @ Matrix.Rotation(spin, 4, "Z"))
        if SU_SUN:
            cam_keys(cam, f, loc + Vector((0.12, -0.1, 0.0)) * t, aim)      # (a slow drift: the Sun stays put)
        else:
            cam_keys(cam, f, Vector((3.2, 4.0, 0.9)) + Vector((-0.04, 0.03, 0.01)) * t, Vector((0.0, 0.0, 0.5)))
    rs.blur(0.15)


p2s.CLIPS_OF.clear()
p2s.CLIPS_OF.update({"ascent": "pioneer-6-ascent", "deploy": "pioneer-6-deployment", "tpi": "pioneer-6-tpi", "sun": "pioneer-6-sun-measurements"})
p2s.BUILD["sun"] = build_sun

_tpi = p2s.build_tpi


def build_tpi(variant, n):
    """Pioneer 2's TPI with the drum; its booms swing out once it is let go."""
    _tpi(variant, n)
    if variant == "failure":
        return
    let = p2s.TP_LET + 0.3
    for f in range(n + 1):
        pioneer6_probe.set_booms(smooth((f / FPS - let) / 1.2))
        pioneer6_probe.key_booms(f)


p2s.BUILD["tpi"] = build_tpi


def write_sidecars():
    p2s.write_sidecars()


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
