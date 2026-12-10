"""The direct-ascent Gemini on the Moon (#130; shots/lunar-gemini.md): the craft (lunar_gemini.py's "da" with its four legs out)
down, a flag planted, and the ascent module and capsule back up, after Apollo's drawn stories:
- **powered descent** (`gemini-da-powered-descent`): low over the Moon, engine first, braking and pitching upright (2.0 to 5.0
  s); glitch: its attitude shudders (1.95 to 3.2) and steadies; failure: the engine stops (2.8) and it aborts (3.0): the
  ascent module fires off the landing module and climbs, the landing module falling away;
- **landing** (`gemini-da-lunar-landing`): down onto the flat, dust blowing, touching at 2.6 s; glitch: it hovers (from 2.1)
  and comes down at 3.4; failure: it hovers, the engine dies (2.8) and it drops, landing hard and leaning over;
- **the flag** (`gemini-da-flag`): a figure walks out from the craft and plants it (1.6 to 2.4 s); glitch: it falls (2.3)
  and is planted again (3.3); failure: it topples (3.0) and lies there;
- **liftoff** (`gemini-da-lunar-liftoff`): the ascent engine lights (0.6) and the ascent module and capsule climb off the
  landing module; glitch: it sputters and lifts at 1.6; failure: it lifts at 1.6 and dies at 2.4, falling back beside it;
- **lunar ascent** (`gemini-da-lunar-ascent`): over the Moon, the climb's burn (0.4 to 2.4 s); glitch: cut at 1.4, relit
  2.2 to 3.0; failure: the relight dies at 2.4 and it sinks back.

    blender -b --python assets-raw/3d/scripts/dam_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/da_moon.py -- --sidecars
"""
import json
import math
import os
import random
import sys
from pathlib import Path

os.environ["LW_TITAN_TOP"] = "da"

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import astronaut  # noqa: E402
import common  # noqa: E402
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import lunar_gemini as lg  # noqa: E402
import lunar_ground  # noqa: E402
import lunar_trip as lt  # noqa: E402
import puffs  # noqa: E402
import ranger_space as rs  # noqa: E402
import space_fx  # noqa: E402
import style_tests  # noqa: E402

FPS = 30
smooth = launch_clip.smooth
keyed = rs.keyed
DESCENT_VIEW = 15.0                                        # the descent's camera distance (a smaller craft sets less)
FOOT = 1.08                                               # the pads' bottom below the craft's root
if lg.LPM_MODEL:                                          # (the user's model's, its legs out)
    FOOT = lg.craft_models.DA_FOOT
CREW_SUIT = "gemini"                                      # the walker's suit (astronaut.py's; lander_moon.py's cosmonauts: None)
SITE = "gemini-da"                                        # the landing site (lunar_scan.SITES: each program its own backdrop)


def site():
    rs.fresh()
    rs.black_space(sun_elev=16, sun_rot=140, below="moon", surface=True)
    lunar_ground.build(common.collection("ground"), radius=8000.0, seed=5, relief=0.0004, largest=120.0, site=SITE)   # (a mare site)
    return Vector((0.0, 0.0, lunar_ground.height(0.0, 0.0)))


def legged(col):
    root = lg.stack("da-legs", col)
    gm, asc = bpy.data.objects["gm"], bpy.data.objects["gd-ascent"]
    bpy.context.view_layer.update()
    m = gm.matrix_world.copy()
    gm.parent = asc                                       # the capsule rides on the ascent module
    gm.matrix_world = m
    return root


def flame(excol, obj, r, length, name):
    e = common.empty(f"{name}-exit", excol, bpy.data.objects[obj], (0, 0, 0))
    exhaust.flame(e, excol, nozzle_r=r, length=length, name=name)
    return e


def dust_mat():
    return puffs.material("puff-dust", density=3.0, white=(0.5, 0.49, 0.47), dark=(0.25, 0.24, 0.23))


def surface_camera(at, n, back=(16.0, -22.0, 3.0), up=None):
    cam = style_tests.camera(location=tuple(at + Vector(back)), target=tuple(at + Vector((0, 0, 2.5))), lens=30)
    cam.data.clip_start, cam.data.clip_end = 0.1, 2.0e4
    for f in range(n + 1):
        t = f / FPS
        lift = Vector((0, 0, up(t))) if up else Vector()
        rs.cam_keys(cam, f, at + Vector(back) + lift * 0.85 + Vector((-0.1, 0.05, 0.0)) * t, at + Vector((0, 0, 2.5)) + lift)   # (rises with the craft, the horizon kept)
    rs.blur(0.2)


def _z_land(variant, t):
    z = 20.0 * max(0.0, 1 - t / 2.6) ** 2
    if variant != "success" and t > 2.1:
        hover = 20.0 * (1 - 2.1 / 2.6) ** 2
        if variant == "glitch":
            z = hover * (1 - smooth((t - 2.1) / 1.3))
        else:
            z = hover if t < 2.8 else max(0.0, hover - 6.0 * (t - 2.8) ** 2)
    return z


def build_landing(variant, n):
    spot = site()
    craft = legged(common.collection("gd"))
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    e = flame(excol, "gd-engine", 0.35, 3.0, "gd-flame")
    dust = dust_mat()
    rnd = random.Random(4)
    touch = {"success": 2.6, "glitch": 3.4, "failure": 3.1}[variant]
    for f in range(n + 1):
        t = f / FPS
        z = _z_land(variant, t)
        x = -4.0 * max(0.0, 1 - t / 2.6) ** 2
        lean = 0.0
        if variant == "failure" and t > touch:
            lean = math.radians(18) * smooth((t - touch) / 0.5)
        keyed(craft, f, Matrix.Translation(spot + Vector((x, 0, FOOT + z))) @ Matrix.Rotation(lean, 4, "X"))
        k = 1.0 if t < touch - 0.05 and not (variant == "failure" and t >= 2.8) else 0.0
        rs.key_flame(e, f, k * (1 + 0.05 * math.sin(f * 2.3)), 1.0)
        if k > 0 and z < 7.0 and f % 3 == 0:
            for j in range(2):
                d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0.05)).normalized()
                puffs.emit(pcol, dust, f"dust-{f}-{j}", f, range(f, n + 1),
                           lambda age, d=d, x=x: spot + Vector((x, 0, 0.2)) + d * (6.0 * (1 - math.exp(-age / 0.4))),
                           lambda age: 0.6 + 1.2 * min(age, 1.0), lambda age: max(0.0, 0.5 * (1 - age / 1.6)))
    surface_camera(spot, n)


def build_descent(variant, n):
    """Engine first over the Moon, braking, pitching upright."""
    lt.ALONE = "da-legs"
    lg.LENGTH["da-legs"] = DESCENT_VIEW                     # (the camera drawn back: it stands up 8 m tall, and aborts upward)
    craft = lt.moon_scene(n)
    gm, asc, land = bpy.data.objects["gm"], bpy.data.objects["gd-ascent"], bpy.data.objects["gd-landing"]
    bpy.context.view_layer.update()
    m = gm.matrix_world.copy()
    gm.parent = asc
    gm.matrix_world = m
    excol = common.collection("exhaust")
    e = flame(excol, "gd-engine", 0.35, 4.0, "gd-flame")
    ea = flame(excol, "gd-asc-engine", 0.22, 2.5, "gd-asc-flame")
    rnd = random.Random(2)
    a0 = asc.matrix_world.copy()
    l0 = land.matrix_world.copy()
    for o in (asc, land):
        mm = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mm
    for f in range(n + 1):
        t = f / FPS
        pitch = math.radians(90) * (1 - smooth((t - 2.0) / 3.0))          # from engine first (nose -X) to upright (nose up)
        base = Matrix.Rotation(math.radians(-90) - pitch, 4, "Y")         # (lone() laid it nose +X: this turns it from there)
        if variant == "glitch" and 1.95 < t < 3.2:
            base = Matrix.Rotation(math.radians(4) * math.sin(14 * t), 4, Vector((1, 0.3, 0)).normalized()) @ base
        on = not (variant == "failure" and t >= 2.8)
        keyed(land, f, base @ l0 if t < 3.0 or variant != "failure" else
              Matrix.Translation((-0.6 * (t - 3.0), 0, -1.2 * (t - 3.0) ** 2)) @ base @ l0 @ Matrix.Rotation(math.radians(20) * (t - 3.0), 4, "X"))
        up = Vector((0, 0, 0))
        if variant == "failure" and t > 3.0:                               # the abort: the ascent module climbs off
            w = t - 3.0
            up = Vector((0.4 * w, 0, 1.6 * w * w + 0.8 * w))
        keyed(asc, f, Matrix.Translation(up) @ base @ a0)
        rs.key_flame(e, f, (1.0 + 0.05 * math.sin(f * 2.1)) if on else 0.0, 1.0)
        rs.key_flame(ea, f, 1.0 if variant == "failure" and t > 3.0 else 0.0, 1.0)


def build_flag(variant, n):
    spot = site()
    craft = legged(common.collection("gd"))
    keyed(craft, 0, Matrix.Translation(spot + Vector((-6.0, 3.0, FOOT))))
    ecol = common.collection("eva")
    w = astronaut.build(ecol, suit=CREW_SUIT)
    pole_mat = common.material("pole", (0.75, 0.75, 0.75), roughness=0.4, metallic=0.8)
    cloth = common.material("flag", (0.85, 0.85, 0.82), roughness=0.8)
    flagc = common.collection("flag")
    flag = common.empty("flag", flagc)
    import bmesh
    b = bmesh.new()
    common.beam((0, 0, 0), (0, 0, 2.2), 0.025, b)
    common.mesh_object("flag-pole", b, flagc, pole_mat, flag)
    common.mesh_object("flag-cloth", common.box((0.02, 0.9, 0.6), (0, 0.45, 1.85)), flagc, cloth, flag)
    plant = spot + Vector((0.0, 0.0, 0.0))
    suit = astronaut.free("eva")                          # (the suit walks up on its own legs: astronaut.py's animations)
    start = spot + (Vector((-2.4, 1.1, 0.0)) if suit else Vector((-4.5, 2.4, 0.0)))
    walked = {}
    for f in range(n + 1):
        t = f / FPS
        u = smooth(t / 1.5)
        at = start.lerp(plant + Vector((-0.6, 0, 0)), u)
        walked[f] = (at - start).length
        hop = 0.0 if suit else 0.12 * abs(math.sin(math.pi * 2.0 * t)) * (1 - u if u < 1 else 0)
        face = math.atan2((plant - start).y, (plant - start).x) if suit else math.radians(-10)
        keyed(w, f, Matrix.Translation(at + Vector((0, 0, 0.85 + hop))) @ Matrix.Rotation(face, 4, "Z"))
        if not suit:
            astronaut.pose("eva", f, t, "work")
        # the flag: carried, then pushed in (1.6 to 2.4)
        sink = 0.45 * smooth((t - 1.6) / 0.8)
        tilt = 0.0
        if variant == "glitch":                           # it falls, is pulled out and pushed in again (no jump: keycheck.py)
            if 2.3 < t < 3.3:
                tilt = math.radians(80) * smooth((t - 2.3) / 0.4) * (1 - smooth((t - 2.9) / 0.4))
            if t >= 2.3:
                s0 = 0.45 * smooth((2.3 - 1.6) / 0.8)
                sink = s0 * (1 - smooth((t - 2.3) / 0.4)) + 0.45 * smooth((t - 3.0) / 0.3)
        if variant == "failure" and t > 3.0:
            tilt = math.radians(85) * smooth((t - 3.0) / 0.5)
        carried = at + Vector((0.5, 0, 0.3))
        if suit:                                          # (upright in its right hand, gripped 0.7 m up: the carrying walk's)
            carried = at + Vector((0, 0, 0.85)) + Matrix.Rotation(face, 3, "Z") @ Vector((0.16, -0.22, 0.19 - 0.7))
        base = carried.lerp(plant, smooth((t - 1.4) / 0.3))
        keyed(flag, f, Matrix.Translation(base + Vector((0, 0, -sink))) @ Matrix.Rotation(tilt, 4, "X"))
    if suit:                                              # walk up, push the flag in, stand; the glitch: push it in again
        astronaut.walk("eva", 0, int(1.6 * FPS), walked, action="walk_carry_loop_fit")
        astronaut.play("eva", "interact_fit", int(1.45 * FPS), int(2.6 * FPS))
        if variant == "glitch":
            astronaut.play("eva", "interact_fit", int(2.75 * FPS), int(3.7 * FPS))
        astronaut.play("eva", "idle_loop_fit", int((3.8 if variant == "glitch" else 2.7) * FPS), n + 1)
        if variant != "failure" and "salute_fit" in bpy.data.actions:     # (then salutes the flag, Mixamo's: the user's, 2026-12-10;
            sal = astronaut.play("eva", "salute_fit", int((3.85 if variant == "glitch" else 2.75) * FPS), n,   # not the one that falls)
                                 blend=8, speed=1.1 if variant == "glitch" else 1.0)
            if sal is not None:                           # (the idle again after it)
                sal.extrapolation, sal.blend_out = "NOTHING", 8
    surface_camera(spot + Vector((-2.0, 1.0, 0.0)), n, back=(6.0, -9.0, 1.6))


def build_liftoff(variant, n):
    spot = site()
    craft = legged(common.collection("gd"))
    keyed(craft, 0, Matrix.Translation(spot + Vector((0, 0, FOOT))))
    bpy.context.view_layer.update()
    asc = bpy.data.objects["gd-ascent"]
    a0 = asc.matrix_world.copy()
    asc.parent = None
    asc.matrix_world = a0
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    ea = flame(excol, "gd-asc-engine", 0.22, 3.0, "gd-asc-flame")
    rnd = random.Random(7)
    lit = 0.6 if variant == "success" else 1.6
    climb, v, hs = 0.0, 0.0, []
    for f in range(n + 1):
        t = f / FPS
        k = 1.0 if t >= 0.6 else 0.0
        if variant != "success" and 0.6 <= t < 1.6:
            k = 0.2 + 0.6 * rnd.random()
        if variant == "failure" and t >= 2.4:
            k = 0.0
        if t >= lit:
            acc = 3.0 if k > 0.5 else -4.0                     # (its fall back drawn quicker than the Moon's 1.6: it lands)
            v += acc / FPS
            climb = max(0.0, climb + v / FPS)
            if climb == 0.0:
                v = 0.0
        side = 0.0
        if variant == "failure" and t > 2.4:
            side = 1.8 * smooth((t - 2.4) / 1.0)
        hs.append(climb)
        keyed(asc, f, Matrix.Translation((side, 0, climb)) @ a0 @ Matrix.Rotation(math.radians(8) * min(climb, 4.0) / 4.0, 4, "Y"))
        rs.key_flame(ea, f, k, 1.0)
    space_fx.gas(pcol, "pyros", spot + Vector((0, 0, FOOT + lg.LAND_H)), int(round(lit * FPS)), n, count=6, reach=1.2, size=0.3)
    surface_camera(spot, n, back=(18.0, -24.0, 3.0), up=lambda t: hs[min(int(round(t * FPS)), n)])   # (the camera follows it up: the user, 2026-12-09)


def build_ascent(variant, n):
    lt.ALONE = "da-asc"
    craft = lt.moon_scene(n)
    excol = common.collection("exhaust")
    ea = flame(excol, "gd-asc-engine", 0.22, 3.0, "gd-asc-flame")
    plan = {"success": [(0.4, 2.4)], "glitch": [(0.4, 1.4), (2.2, 3.0)], "failure": [(0.4, 1.4), (2.2, 2.4)]}[variant]
    p0 = craft.matrix_world.copy()
    climb, v = 0.0, 0.0
    for f in range(n + 1):
        t = f / FPS
        on = any(a <= t < b for a, b in plan)
        v += (2.5 if on else -1.0) / FPS
        climb += v / FPS
        nose = math.radians(70) * (1 - smooth((t - 0.4) / 2.4))            # nose up at first, over onto its way
        keyed(craft, f, Matrix.Translation((0, 0, climb)) @ Matrix.Rotation(-nose, 4, "Y") @ p0)
        rs.key_flame(ea, f, (1.0 + 0.05 * math.sin(f * 2.5)) if on else 0.0, 1.0)


CLIPS_OF = {"descent": "gemini-da-powered-descent", "landing": "gemini-da-lunar-landing", "flag": "gemini-da-flag",
            "liftoff": "gemini-da-lunar-liftoff", "ascent": "gemini-da-lunar-ascent"}
BUILD = {"descent": build_descent, "landing": build_landing, "flag": build_flag, "liftoff": build_liftoff, "ascent": build_ascent}


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            p.write_text(json.dumps(rs.drawn(clip, v), indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    clip = CLIPS_OF[which]
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(rs.D(clip)[variant] * FPS))
    sc.frame_start, sc.frame_end = 0, n
    BUILD[which](variant, n)
    sc.frame_start, sc.frame_end = 0, n
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / clip / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=clip)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
