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
import craft_models  # noqa: E402
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import planets  # noqa: E402
import puffs  # noqa: E402
import ranger_space as rs  # noqa: E402
import style_tests  # noqa: E402
import surveyor_space  # noqa: E402
import viking  # noqa: E402
import vostok_flight  # noqa: E402

FPS = 30
smooth = launch_clip.smooth
keyed, cam_keys, unparent, key_flame = rs.keyed, rs.cam_keys, rs.unparent, rs.key_flame


M = craft_models.VIKING_ON          # the user's Viking 1 (its orbiter, capsule, lander and adapter)


def folded(col, parent=None):
    if M:
        return craft_models.viking(col, parent, pose="launch")
    root = viking.orbiter(col, parent)
    viking.set_open(0.0)                                 # (its panels stowed: the TPI's failure never keys them open)
    return root


def opened(col):
    if M:
        return craft_models.viking(col, pose="cruise")
    r = viking.orbiter(col)
    viking.set_open(1.0)
    return r


def bare_orbiter(col):
    if M:
        return craft_models.viking(col, pose="cruise", with_capsule=False)
    r = viking.orbiter(col, with_capsule=False)
    viking.set_open(1.0)
    return r


rs.PAYLOAD = dict(build=folded, root="vo", shroud_r=None,
                  key_open=lambda f, u: craft_models.viking_deploy(u, key=f) if M else viking.key_open(f, u))
rs.SHIP = opened
rs.VIEW = 2.0


# --- down through Mars's sky ------------------------------------------------------------------------

DS_DROP = 2.7
DS_WIDE = (Vector((23.0, -37.0, 0.0)), Vector((0.0, 0.0, 17.0)))   # (the model) the opening view: canopy and capsule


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
    if M:                                                          # the base cover under its open chute, the lander
        cap, lnd = craft_models.viking_descent(common.collection("vl"))
        chute = None
    else:
        cap = viking.capsule(common.collection("cap"))
        for o in cap.children:                                     # the aeroshell long gone: the backshell only
            if o.name.endswith("aeroshell"):
                o.hide_render = True
        cap.rotation_euler = (math.pi, 0, 0)                       # the backshell's point up, toward the chute
        white = common.material("chute-cloth", (0.9, 0.88, 0.84), roughness=0.8)
        ccol = common.collection("chute")                          # (once: a second call empties it)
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
        if M:                                  # (the model's rim: the lander's pads 0.53 m under it, 0.6 under `top`)
            keyed(cap, f, top @ Matrix.Translation((0, 0, -0.6 + craft_models.VK_RIM - craft_models.VK_BODY + craft_models.VK_GROUND)))
        else:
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
        loc, aim = c0, a0 + Vector((0, 0, -1.2 * smooth((t - DS_DROP) / 2.0)))
        lens = None
        if M:                                  # (the model's canopy rides ~30 m up: open wide on all of it, then in)
            u = smooth((t - 1.0) / (DS_DROP - 0.8))
            loc, aim = DS_WIDE[0].lerp(loc, u), DS_WIDE[1].lerp(aim, u)
            lens = 24.0 + 11.0 * u
        cam_keys(cam, f, loc + Vector((0, 0, -12.0 * t)), aim + Vector((0, 0, -12.0 * t)), lens)
    rs.blur(0.2)
    import recovery
    if recovery.REAL_CHUTE:                                        # the cloth instead (user, 2026-12-14)
        import real_chute
        real_chute.swap([bpy.data.objects["vl-model-VK_Parachute"]] if M else [chute, bpy.data.objects["chute-lines"]], n,
                        radius=None if M else 8.0)


# --- on the ground ----------------------------------------------------------------------------------

LD_TOUCH, LD_CUT, LD_HARD = 3.3, 2.4, 2.8
LD_TIP, LD_TIP_EDGE = -42.0, ((0.0, 1.36, 0.0), (1.18, -0.68, 0.0))  # the failure: tipped over legs 2's and 3's pads, leg 1 up
LD_SINK = 0.02             # (m) the footpads bedded in the soil once down (the ground at z 0: user, 2026-12-07)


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
    lnd = craft_models.viking_lander(common.collection("vl"), pose="landing") if M else viking.lander(common.collection("vl"))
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
                zc = 9.0 * (1 - LD_CUT / LD_TOUCH) ** 1.6                  # (from where the success's path was at the cut)
                z = zc * (1 - ((t - LD_CUT) / (LD_HARD - LD_CUT)) ** 2)
            else:
                b = t - LD_HARD
                z = 0.15 * math.exp(-b * 3.0) * abs(math.sin(b * 7.0))
        elif t < LD_TOUCH:
            u = t / LD_TOUCH
            z = 9.0 * (1 - u) ** 1.6
        else:
            z = 0.0
            if variant == "failure":
                a, b = Vector(LD_TIP_EDGE[0]), Vector(LD_TIP_EDGE[1])     # over the edge between two pads, the third lifting
                att = Matrix.Translation(a) @ Matrix.Rotation(math.radians(LD_TIP) * smooth((t - LD_TOUCH) / 0.9), 4, b - a) \
                    @ Matrix.Translation(-a)
        if variant == "glitch" and LD_CUT - 0.45 <= t < LD_CUT:
            z = 9.0 * (1 - t / LD_TOUCH) ** 1.6
        keyed(lnd, f, Matrix.Translation((0, 0, z - LD_SINK)) @ att)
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


def arm_down():
    """(The model) how far below level the sampler's boom aims, fully out, for its head to reach the ground."""
    head = bpy.data.objects["vl-model-VK_SamplerHead"]
    for d in range(0, 62, 2):
        craft_models.viking_arm(1.0, down=float(d))
        bpy.context.view_layer.update()
        if head.matrix_world.translation.z <= 0.15:
            break
    craft_models.viking_arm(0.0)
    return float(d)


def build_surface(variant, n):
    mars_scene()
    lnd = craft_models.viking_lander(common.collection("vl")) if M else viking.lander(common.collection("vl"))
    keyed(lnd, 0, Matrix.Translation((0, 0, -LD_SINK)))
    cams = [bpy.data.objects[f"vl-cam{k}"] for k in range(2)]
    down = arm_down() if M else 0.0
    pcol = common.collection("puffs")
    dust = dust_mat()
    for f in range(n + 1):
        t = f / FPS
        turn = math.radians(40) * smooth((t - SF_CAM) / 1.0)
        for c in cams:
            if M:                                  # (the model's heads: AXIS_ANGLE about their posts)
                c.rotation_axis_angle[0] = turn
                c.keyframe_insert("rotation_axis_angle", frame=f)
            else:
                c.rotation_euler = (0, 0, turn)
                c.keyframe_insert("rotation_euler", frame=f)
        if variant == "failure":
            u = 0.0
        elif variant == "glitch":
            u = 0.5 * smooth((t - SF_ARM) / (SF_JAM - SF_ARM))
        else:
            u = smooth((t - SF_ARM) / 0.8)
        if M:
            craft_models.viking_arm(u, key=f, down=down)
        else:
            viking.key_arm(f, u)
    if variant == "success":
        fs = int(round((SF_ARM + 0.8) * FPS))
        tip = Vector((3.3, -0.1, 0.05))
        if M:                                      # (the model's collector head, where the boom put it)
            bpy.context.scene.frame_set(fs)
            tip = bpy.data.objects["vl-model-VK_SamplerHead"].matrix_world.translation.copy()
            tip.z = 0.05
        for j in range(10):
            puffs.emit(pcol, dust, f"scoop-{j}", fs + j, range(fs + j, n + 1),
                       lambda age, j=j: tip + Vector((0.1 * math.cos(j), 0.1 * math.sin(j), 0.2 * age)),
                       lambda age: 0.08 + 0.15 * math.sqrt(min(age, 1.0)),
                       lambda age: min(1.0, age / 0.05) * max(0.0, 0.5 * (1 - age / 1.2)))
    c0, a0 = Vector((8.6, -2.8, 1.5)), Vector((1.2, 0, 0.8))     # (round from the landing's side: a cut, not a stutter; user, 2026-12-07)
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
    "transit": rs.build_coast, "approach": planets.build_mars_approach, "separation": lambda v, n: planets.build_separation(v, n, opened, "vo-cap"),
    "entry": lambda v, n: planets.build_venus_entry(v, n, lambda col: craft_models.viking_entry(col) if M else viking.capsule(col),
                                                     1.75, 0.85, view=2.2, planet="mars", **ENTRY),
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
