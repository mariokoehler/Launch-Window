"""Viking (1975-76) from the climb to Mars's ground: `viking-ascent`, `-deployment`, `-tpi` (Surveyor's, on the Titan IIIE:
atlas.py's "titan" kind), `-earth-mars-transit` (Ranger's coast), `-mars-approach` (planets.py's), `viking-separation`,
`mars-entry` (planets.py's, over Mars), `mars-descent`, `mars-landing`, `mars-surface`, `viking-mars-orbit` (planets.py's);
three variants each, as frames, timed to the drawn sidecars. (shots/viking.md)
- separation: over Mars, the capsule let go of the orbiter (0.8 s), its thrusters firing for the de-orbit burn
  (2.3 s). Glitch: the burn stops short and goes again (2.97 s). Failure: it puffs once and nothing more.
- descent: in the butterscotch sky, the lander in its backshell under the parachute, the ground far below; the
  lander drops from the backshell (2.7 s) and its engines light. Glitch: it drifts off its attitude and the engines
  bring it back. Failure: the engines never light: it falls away.
- landing: down on its engines onto the rock-strewn plain, the dust blowing. Success: it settles (3.3 s). Glitch:
  the engines cut too high (2.4 s), a hard landing (2.8 s). Failure: a leg finds a rock and it tips over.
- surface: on the ground, the camera turning (0.4 s), the sampler's boom reaching out (1.7 s) and scooping. Glitch:
  the boom jams half out. Failure: nothing more moves.

    blender -b --python assets-raw/3d/scripts/vk_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/viking_space.py -- --sidecars
"""
import json
import math
import os
import random
import sys
from pathlib import Path

os.environ["LW_ATLAS"] = "titan"

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import planets  # noqa: E402
import puffs  # noqa: E402
import space_fx  # noqa: E402
import ranger_space as rs  # noqa: E402
import style_tests  # noqa: E402
import surveyor_space  # noqa: E402
import viking  # noqa: E402
import vostok_flight  # noqa: E402

FPS = 30
smooth = launch_clip.smooth
keyed, cam_keys, unparent, key_flame = rs.keyed, rs.cam_keys, rs.unparent, rs.key_flame


def folded(col, parent=None):
    return viking.orbiter(col, parent)


def opened(col):
    r = viking.orbiter(col)
    viking.set_open(1.0)
    return r


def bare_orbiter(col):
    r = viking.orbiter(col, with_capsule=False)
    viking.set_open(1.0)
    return r


rs.PAYLOAD = dict(build=lambda col, parent: viking.orbiter(col, parent), root="vo", key_open=lambda f, u: viking.key_open(f, u), shroud_r=None)
rs.SHIP = opened
rs.VIEW = 2.0


# --- the capsule's separation and de-orbit burn ----------------------------------------------------------

SP_LET, SP_BURN, SP_SHORT, SP_AGAIN = 0.8, 2.3, 2.6, 2.967


def build_separation(variant, n):
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.2, 150.0)
    rs.black_space(sun_elev=25, sun_rot=150)
    r = 3.39e6 * planets.VENUS_SCALE
    planets.mars(common.collection("planet"), Vector((r * 0.4, r * 1.9, -r * 1.0)), r)
    o = opened(common.collection("vo"))
    along = Matrix.Rotation(math.radians(90), 4, "Y")              # the orbiter's +Z (the capsule's way) along +X
    o.matrix_world = along
    bpy.context.view_layer.update()
    cap = bpy.data.objects["vo-cap"]
    c0 = unparent(cap)
    pcol = common.collection("puffs")
    x, v = 0.0, 0.0
    for f in range(n + 1):
        t = f / FPS
        keyed(o, f, along)
        a = 0.0
        if t >= SP_LET:
            v = max(v, 0.3)
        burning = (variant == "success" and SP_BURN <= t < SP_BURN + 1.6) or \
                  (variant == "glitch" and (SP_BURN <= t < SP_SHORT or SP_AGAIN <= t < SP_AGAIN + 1.0)) or \
                  (variant == "failure" and SP_BURN <= t < SP_BURN + 0.15)
        if burning:
            a = 1.2
        v += a / FPS
        x += v / FPS if t >= SP_LET else 0.0
        turn = math.radians(20) * smooth((t - SP_BURN) / 1.5) if variant != "failure" else math.radians(3) * smooth((t - SP_BURN) / 1.5)
        keyed(cap, f, Matrix.Translation((x, 0, 0)) @ c0 @ Matrix.Rotation(turn, 4, "X"))
        if burning and f % 2 == 0:
            bpy.context.scene.frame_set(f)
            at = cap.matrix_world.translation.copy()
            for side in (1, -1):
                vostok_flight.jets(pcol, f"burn-{f:03d}-{side}", at + Vector((-0.9, side * 1.2, 0.3)), f, min(n, f + 12),
                                   Vector((-1, side * 0.4, 0)).normalized(), 31 + f)
    space_fx.gas(pcol, "let", Vector((3.0, 0, 0)), int(round(SP_LET * FPS)), n, count=6, reach=0.6, size=0.15)
    c0v, a0 = Vector((2.0, -14.0, 3.0)), Vector((4.0, 0, 0.0))
    cam = style_tests.camera(location=tuple(c0v), target=tuple(a0), lens=30)
    cam.data.clip_start, cam.data.clip_end = 0.1, 5.0e6
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, c0v + Vector((0.3, 0.1, 0.0)) * t, a0 + Vector((0.45, 0, 0)) * t)
    rs.blur(0.2)


# --- down through Mars's sky ------------------------------------------------------------------------

DS_DROP = 2.7


def _engines(col, prefix):
    exits = []
    for k in range(3):
        ch = bpy.data.objects[f"vl-tde{k}"]
        e = common.empty(f"{prefix}{k}", col, ch, (0, 0, 0))
        exhaust.flame(e, col, nozzle_r=0.1, length=1.6, name=f"{prefix}-flame{k}")
        exits.append(e)
    return exits


def build_descent(variant, n):
    rs.fresh()
    sc = bpy.context.scene
    style_tests.render_settings(samples=24)
    style_tests.clear_lights()
    planets.mars_world()
    style_tests.sun(elevation=40, rotation=150, strength=3.0)
    launch_clip.VOLUME_RANGE = (0.2, 400.0)
    planets.mars_ground(common.collection("ground"), size=6000.0)
    bpy.data.objects["venus-ground"].location.z = -900.0
    for o in bpy.data.objects:
        if o.name.startswith("stone"):
            o.location.z -= 900.0
    cap = viking.capsule(common.collection("cap"))
    for o in cap.children:                                         # the aeroshell long gone: the backshell only
        if o.name.endswith("aeroshell"):
            o.hide_render = True
    cap.rotation_euler = (math.pi, 0, 0)                           # the backshell's point up, toward the chute
    white = common.material("chute-cloth", (0.9, 0.88, 0.84), roughness=0.8)
    ccol = common.collection("chute")                              # (once: a second call empties it)
    chute = common.mesh_object("chute", common.lathe([(0.0, 0.0), (5.0, -0.8), (8.0, -2.8)], 48), ccol, white)
    chute.modifiers.new("solid", "SOLIDIFY").thickness = 0.03
    lines = bmesh.new()
    for k in range(16):
        a = 2 * math.pi * k / 16
        common.beam((0, 0, -18.0), (8.0 * math.cos(a), 8.0 * math.sin(a), -2.8), 0.012, lines)
    common.mesh_object("chute-lines", lines, ccol, white, chute)
    lnd = viking.lander(common.collection("vl"))
    excol = common.collection("exhaust")
    flames = _engines(excol, "tde-exit")
    lit = variant != "failure"
    for f in range(n + 1):
        t = f / FPS
        sway = math.radians(5) * math.sin(2 * math.pi * 0.3 * t)
        top = Matrix.Translation((0, 0, -12.0 * t)) @ Matrix.Rotation(sway, 4, "X")
        keyed(chute, f, top @ Matrix.Translation((0, 0, 19.5)))
        keyed(cap, f, top @ Matrix.Translation((0, 0, 1.0)) @ Matrix.Rotation(math.pi, 4, "X"))
        w = max(0.0, t - DS_DROP)
        drop = 4.0 * w * w * (0.35 if lit else 1.0)
        tilt = Matrix()
        if variant == "glitch" and t > 3.0:
            tilt = Matrix.Rotation(math.radians(22) * smooth((t - 3.0) / 0.5) * (1 - smooth((t - 4.2) / 1.0)), 4, "Y")
        keyed(lnd, f, top @ Matrix.Translation((0, 0, -0.6 - drop)) @ tilt)
        k = (min(1.0, (t - DS_DROP - 0.1) / 0.15) * (1 + 0.06 * math.sin(f * 3.1))) if lit and t > DS_DROP + 0.1 else 0.0
        for e in flames:
            key_flame(e, f, k, 1.0)
    c0, a0 = Vector((14.0, -22.0, -2.0)), Vector((0, 0, 4.0))
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=35)
    cam.data.clip_start, cam.data.clip_end = 0.1, 20000.0
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, c0 + Vector((0, 0, -12.0 * t)), a0 + Vector((0, 0, -12.0 * t - 1.2 * smooth((t - DS_DROP) / 2.0))))
    rs.blur(0.2)


# --- on the ground ----------------------------------------------------------------------------------

LD_TOUCH, LD_CUT, LD_HARD = 3.3, 2.4, 2.8


def mars_scene():
    rs.fresh()
    style_tests.render_settings(samples=24)
    style_tests.clear_lights()
    planets.mars_world()
    style_tests.sun(elevation=35, rotation=150, strength=3.2)
    launch_clip.VOLUME_RANGE = (0.2, 250.0)
    planets.mars_ground(common.collection("ground"))


def dust_mat():
    return puffs.material("puff-mdust", density=1.4, white=(0.62, 0.42, 0.28), dark=(0.25, 0.14, 0.08), noise_scale=2.0)


def build_landing(variant, n):
    mars_scene()
    lnd = viking.lander(common.collection("vl"))
    excol = common.collection("exhaust")
    flames = _engines(excol, "tde-exit")
    pcol = common.collection("puffs")
    dust = dust_mat()
    rnd = random.Random(29)
    touch = LD_HARD if variant == "glitch" else LD_TOUCH
    for f in range(n + 1):
        t = f / FPS
        att = Matrix()
        if variant == "glitch" and t >= LD_CUT:
            if t < LD_HARD:
                z = 2.4 * (1 - ((t - LD_CUT) / (LD_HARD - LD_CUT)) ** 2) * 0.6
            else:
                b = t - LD_HARD
                z = 0.15 * math.exp(-b * 3.0) * abs(math.sin(b * 7.0))
        elif t < LD_TOUCH:
            u = t / LD_TOUCH
            z = 9.0 * (1 - u) ** 1.6
        else:
            z = 0.0
            if variant == "failure":
                att = Matrix.Translation((1.1, 0, 0)) @ Matrix.Rotation(math.radians(-48) * smooth((t - LD_TOUCH) / 0.9), 4, "Y") \
                    @ Matrix.Translation((-1.1, 0, 0))
        if variant == "glitch" and LD_CUT - 0.45 <= t < LD_CUT:
            z = 9.0 * (1 - t / LD_TOUCH) ** 1.6
        keyed(lnd, f, Matrix.Translation((0, 0, z)) @ att)
        on = t < (LD_CUT if variant == "glitch" else touch)
        k = (1.0 + 0.06 * math.sin(f * 3.1)) if on else 0.0
        for e in flames:
            key_flame(e, f, k, 1.0)
        if on and z < 5.0 and f % 2 == 0:
            s = (5.0 - z) / 5.0
            for j in range(3):
                a = rnd.uniform(0, 2 * math.pi)
                d = Vector((math.cos(a), math.sin(a), 0.08))
                puffs.emit(pcol, dust, f"blast-{f:03d}-{j}", f, range(f, n + 1),
                           lambda age, d=d, s=s: Vector((0, 0, 0.1)) + d * (7.0 * s * age),
                           lambda age: 0.3 + 0.9 * math.sqrt(min(age, 1.5) / 1.5),
                           lambda age, s=s: s * min(1.0, age / 0.05) * max(0.0, 0.5 * (1 - age / 1.6)))
    c0, a0 = Vector((7.5, -11.0, 2.2)), Vector((0, 0, 1.6))
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=35)
    cam.data.clip_start, cam.data.clip_end = 0.05, 3000.0
    for f in range(n + 1):
        t = f / FPS
        u = min(t, LD_TOUCH) / LD_TOUCH
        cam_keys(cam, f, c0 + Vector((-0.1, 0.07, 0.0)) * t, a0 + Vector((0, 0, 3.0 * (1 - u) ** 1.6)))     # the success's path, every variant
    rs.blur(0.2)


SF_CAM, SF_ARM, SF_JAM = 0.4, 1.7, 2.4


def build_surface(variant, n):
    mars_scene()
    lnd = viking.lander(common.collection("vl"))
    keyed(lnd, 0, Matrix())
    cams = [bpy.data.objects[f"vl-cam{k}"] for k in range(2)]
    pcol = common.collection("puffs")
    dust = dust_mat()
    for f in range(n + 1):
        t = f / FPS
        turn = math.radians(40) * smooth((t - SF_CAM) / 1.0)
        for c in cams:
            c.rotation_euler = (0, 0, turn)
            c.keyframe_insert("rotation_euler", frame=f)
        if variant == "failure":
            u = 0.0
        elif variant == "glitch":
            u = 0.5 * smooth((t - SF_ARM) / (SF_JAM - SF_ARM))
        else:
            u = smooth((t - SF_ARM) / 0.8)
        viking.key_arm(f, u)
    if variant == "success":
        fs = int(round((SF_ARM + 0.8) * FPS))
        tip = Vector((3.3, -0.1, 0.05))
        for j in range(10):
            puffs.emit(pcol, dust, f"scoop-{j}", fs + j, range(fs + j, n + 1),
                       lambda age, j=j: tip + Vector((0.1 * math.cos(j), 0.1 * math.sin(j), 0.2 * age)),
                       lambda age: 0.08 + 0.15 * math.sqrt(min(age, 1.0)),
                       lambda age: min(1.0, age / 0.05) * max(0.0, 0.5 * (1 - age / 1.2)))
    c0, a0 = Vector((5.0, -7.5, 1.8)), Vector((1.2, 0, 0.8))
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=32)
    cam.data.clip_start, cam.data.clip_end = 0.05, 3000.0
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, c0 + Vector((-0.06, 0.05, 0.0)) * t, a0)
    rs.blur(0.2)


ENTRY = dict(glow=(0.8, 1.8, 3.6, 4.467), osc=2.95, brk=3.433, damp=4.0)

CLIPS_OF = {"ascent": "viking-ascent", "deploy": "viking-deployment", "tpi": "viking-tpi", "transit": "viking-earth-mars-transit",
            "approach": "viking-mars-approach", "separation": "viking-separation", "entry": "mars-entry", "descent": "mars-descent",
            "landing": "mars-landing", "surface": "mars-surface", "orbit": "viking-mars-orbit"}
surveyor_space.CLIPS_OF.clear()
surveyor_space.CLIPS_OF.update(CLIPS_OF)
surveyor_space.BUILD.update({
    "transit": rs.build_coast, "approach": planets.build_mars_approach, "separation": build_separation,
    "entry": lambda v, n: planets.build_venus_entry(v, n, lambda col: viking.capsule(col), 1.75, 0.85, view=2.2, planet="mars", **ENTRY),
    "descent": build_descent, "landing": build_landing, "surface": build_surface,
    "orbit": lambda v, n: planets.build_venus_orbit(v, n, bare_orbiter, spin=0.0, planet="mars")})


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            d = rs.deploy_sidecar(clip, v) if which == "deploy" else rs.drawn(clip, v)
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
