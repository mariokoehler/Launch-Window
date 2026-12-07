"""The lunar Gemini proposals' flights to the Moon (#120-126; shots/lunar-gemini.md), through builders that already fly a craft
there, their timings the same as the drawn ones:
- **the trans-lunar injection** (`<prefix>-tli`): lunar_gemini_space.py's high-orbit injection (the same drawn timings: the burn
  1.0 to 2.6 s; the heat-shield stack's Transtage lets go after; lunar-orbit Gemini's Centaur, its Saturn IB's third stage,
  burns and lets go, 2026-12-03);
- **the coasts** (`-tlc`, `-tec`) and **the flyby** (`-lunar-flyby`): Zond 5's (zond5_flight.py, its `lone_ship` the craft);
- **the lunar approach** (`-lunar-approach`): Ranger's (ranger_space.py, its `SHIP` the craft);
- **the Earth approach** (`gemini-earth-approach`, `-lpm-earth-approach`, `-da-earth-approach`): the Earth big ahead, the craft
  turning heat shield first and letting its adapter (and module) go (Gemini's equipment-section timing).
`LW_TITAN_TOP` picks the stack; after the injection the heat-shield test's Gemini flies alone; Gemini EOR flies home without
its lander.

    blender -b --python assets-raw/3d/scripts/lt_<top>_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/lunar_trip.py -- --sidecars      (for the LW_TITAN_TOP given)
"""
import json
import math
import os
import sys
from pathlib import Path

TOP = os.environ.setdefault("LW_TITAN_TOP", "gemini-transtage")

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import gemini  # noqa: E402
import gemini_space as gs  # noqa: E402
import launch_clip  # noqa: E402
import lunar_gemini as lg  # noqa: E402
import lunar_gemini_space as lgs  # noqa: E402
import mercury_space as ms  # noqa: E402
import ranger_space as rs  # noqa: E402
import zond5_flight as zf  # noqa: E402

FPS = 30
PREFIX = {"gemini-transtage": "gemini", "transtage": "transtage", "lpm": "gemini-lpm", "da": "gemini-da", "da-asc": "gemini-da",
          "eor": "gemini-eor"}[TOP]
HOME = {"on": False}                                       # Gemini EOR on its way home: the lander left in lunar orbit
ASC = "-asc" if TOP == "da-asc" else ""                     # (after a landing: the ascent module and capsule, their own clips)
ALONE = "gemini" if TOP == "gemini-transtage" else TOP          # what flies on after the injection


def craft_root(col):
    if ALONE == "gemini":
        return gemini.build(col)
    if ALONE == "eor" and HOME["on"]:
        root = common.empty("stack", col)
        lg.eor(col, root, lander=False)
        return root
    return lg.stack(ALONE, col)


def lone(col):
    root = craft_root(col)
    root.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y")
    bpy.context.view_layer.update()
    return root


zf.lone_ship = lone
rs.SHIP = craft_root
rs.VIEW = {"gemini": 1.6, "transtage": 1.6, "lpm": 2.2, "da": 2.2, "da-asc": 1.6, "eor": 2.4}[ALONE]


def build_earth_approach(variant, n):
    """Heat shield first, the Earth big ahead; the adapter (and the module behind it) let go."""
    def craft(col, name="gm"):
        root = craft_root(col)
        if ALONE == "lpm":                               # the adapter rides with the module (they go together)
            eq, mod = bpy.data.objects["gm-equipment"], bpy.data.objects["lpm"]
            bpy.context.view_layer.update()
            m = eq.matrix_world.copy()
            eq.parent = mod
            eq.matrix_world = m
        return root
    ms.CRAFT = craft
    drop = {"gemini": "gm-equipment", "lpm": "lpm", "da": "gd-landing", "da-asc": "gd-ascent", "eor": "eor-trunk"}.get(ALONE, "gm-equipment")
    if ALONE == "da":
        lgs._gd_modules_together()

    def att(v, t):
        u = launch_clip.smooth((t - 0.8) / 1.8)
        m = Matrix.Rotation(math.radians(-34) * u, 4, "Y") @ ms.NOSE_UP
        return ms.hold(m, wob_from=3.0, tumble_from=2.9, settle=4.6)(v, t)

    ms.orbit_clip(variant, n, att, {"success": [0.8], "glitch": [0.8, 3.0, 3.7], "failure": [0.8, 3.3, 4.2]},
                  jettison=lambda v: {"success": 2.9, "glitch": 3.9, "failure": None}[v], jettison_obj=drop, alt=4.0e6,
                  cam=lgs.FAR_CAM())                       # (steeply down: the Earth's big disc behind it)


# Lunar orbit insertion, lunar orbit and trans-Earth injection play one after another on this scene: each on its own
# station round the camera's aim (azimuth, elevation in degrees; distance factor), so the cuts read as cuts (the user,
# 2026-12-07: a near-cut reads as a stutter; launch_clip.STATIONS for the Earth orbit chain).
MOON_STATIONS = {"loi": (0.0, 0.0, 1.0), "orbit": (-40.0, 12.0, 1.1), "tei": (35.0, 4.0, 0.95)}


def moon_scene(n, station="loi"):
    """Low over the Moon (Lunar Orbiter's scene), the craft along +X; returns (craft, camera)."""
    import moon
    import style_tests
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.1, 120.0)
    rs.black_space(sun_elev=25, sun_rot=210, below="moon")
    h = 1.2e5 * rs.MOON_SCALE
    c = Vector((0, 0, -(moon.R * rs.MOON_SCALE + h)))
    m = moon.build(common.collection("moono"), c, Vector((0, 0, 1)), turn=20.0)
    m.scale = (rs.MOON_SCALE,) * 3
    bpy.context.view_layer.update()
    base = m.matrix_world.copy()
    for f in range(n + 1):
        t = f / FPS
        m.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(math.radians(-1.6) * t, 4, "Y") @ Matrix.Translation(-c) @ base
        m.keyframe_insert("location", frame=f)
        m.keyframe_insert("rotation_euler", frame=f)
    craft = lone(common.collection("craft"))
    L = lg.LENGTH[ALONE] if ALONE in lg.LENGTH else 6.0
    aim = Vector((L * 0.4, 0.0, -0.3))
    rel = Vector((L * 0.5, -L * 1.6, L * 0.5)) - aim
    az, el, dist = MOON_STATIONS[station]
    yaw = math.atan2(rel.y, rel.x) + math.radians(az)
    pitch = math.asin(rel.z / rel.length) + math.radians(el)
    c0 = aim + Vector((math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch))) * rel.length * dist
    cam = style_tests.camera(location=tuple(c0), target=tuple(aim), lens=30)
    cam.data.clip_start, cam.data.clip_end = 0.1, 5.0e6
    for f in range(n + 1):
        rs.cam_keys(cam, f, c0 + Vector((0.05, -0.04, 0.0)) * (f / FPS), aim)
    rs.blur(0.2)
    return craft


BURNS = {"loi": {"success": [(1.0, 3.6)], "glitch": [(1.0, 2.35), (2.9, 4.2)], "failure": [(1.0, 2.35), (2.9, 3.1)]},
         "tei": {"success": [(1.0, 3.4)], "glitch": [(1.0, 2.2), (2.7, 3.9)], "failure": [(1.0, 2.2)]}}


def build_moon_burn(variant, n, which):
    """Into lunar orbit (the engine forward, braking) or out of it for home: the engine's burn; glitch: it cuts out and
    relights; failure: it cuts out (the relight sputters)."""
    import random
    craft = moon_scene(n, which)
    if which == "loi":                                    # turned round: the engine leads
        rs.keyed(craft, 0, Matrix.Rotation(math.radians(-90), 4, "Y"))
    excol = common.collection("exhaust")
    import exhaust
    fl = []
    for k, nm in enumerate(lg.ENGINES[ALONE] if ALONE in lg.ENGINES else []):
        e = common.empty(f"mb-exit{k}", excol, bpy.data.objects[nm], (0, 0, 0))
        exhaust.flame(e, excol, nozzle_r=0.45, length=5.0, name=f"mb-flame{k}")
        fl.append(e)
    rnd = random.Random(3)
    plan = BURNS[which][variant]
    for f in range(n + 1):
        t = f / FPS
        on = any(a <= t < b for a, b in plan)
        k = (1.0 + 0.05 * math.sin(f * 2.9)) if on else 0.0
        if variant == "failure" and len(plan) > 1 and t >= plan[1][0]:
            k *= 0.2 + 0.5 * rnd.random()
        for e in fl:
            rs.key_flame(e, f, k, 1.0)


def build_moon_orbit(variant, n):
    """In lunar orbit (Lunar Orbiter's story): glitch: its attitude drifts and is caught; failure: it tumbles."""
    craft = moon_scene(n, "orbit")
    p0 = craft.matrix_world.copy()
    for f in range(n + 1):
        t = f / FPS
        att = Matrix()
        if variant == "glitch" and t > 3.1:
            att = Matrix.Rotation(math.radians(25) * launch_clip.smooth((t - 3.1) / 0.6) * (1 - launch_clip.smooth((t - 4.4) / 1.2)),
                                  4, Vector((1.0, 0.4, 0.0)).normalized())
        if variant == "failure" and t > 3.1:
            att = Matrix.Rotation(math.radians(70) * (t - 3.1) ** 1.3, 4, Vector((1.0, 0.6, 0.3)).normalized())
        rs.keyed(craft, f, att @ p0)


CLIPS = {"tli": (f"{PREFIX}-tli" if TOP != "gemini-transtage" else "gemini-transtage-tli"),
         "tlc": f"{PREFIX}-tlc", "approach": f"{PREFIX}-lunar-approach", "flyby": f"{PREFIX}-lunar-flyby",
         "tec": f"{PREFIX}-tec{ASC}", "earth": f"{PREFIX}-earth-approach{ASC}",
         "loi": f"{PREFIX}-loi", "orbit": f"{PREFIX}-lunar-orbit", "tei": f"{PREFIX}-tei{ASC}"}
WHICH = {"gemini-transtage": ["tli", "tlc", "approach", "flyby", "tec", "earth"],
         "transtage": ["tli", "tlc", "approach", "flyby"],
         "lpm": ["tli", "tlc", "flyby", "tec", "earth", "loi", "orbit", "tei"],
         "da": ["tli", "tlc", "approach", "flyby", "tec", "earth", "loi", "orbit", "tei"],
         "da-asc": ["tei", "tec", "earth"],
         "eor": ["tli", "tlc", "approach", "flyby", "tec", "earth", "loi", "orbit", "tei"]}[TOP]
BUILD = {"tli": lgs.build_hoi, "tlc": lambda v, n: zf.build_coast(v, n), "tec": lambda v, n: zf.build_coast(v, n, home=True),
         "approach": rs.build_approach, "flyby": zf.build_flyby, "earth": build_earth_approach,
         "loi": lambda v, n: build_moon_burn(v, n, "loi"), "orbit": build_moon_orbit, "tei": lambda v, n: build_moon_burn(v, n, "tei")}
SIDECAR = {"tlc": zf.coast_sidecar, "tec": lambda v: zf.coast_sidecar(v, home=True), "flyby": zf.flyby_sidecar}
DURATION = {"tlc": zf.CO_D, "tec": zf.CO_D, "flyby": zf.FB_D}


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which in WHICH:
        clip = CLIPS[which]
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            try:
                d = SIDECAR[which](v) if which in SIDECAR else rs.drawn(clip, v)
            except FileNotFoundError:
                print("no drawn sidecar (only its uncrewed copy flies):", clip)
                continue
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    clip = CLIPS[which]
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    timing = os.environ.get("LW_CLIP_AS") or clip          # (an uncrewed copy's own sidecars: eor's approach has no crewed clip)
    n = int(round((DURATION[which][variant] if which in DURATION else rs.D(timing)[variant]) * FPS))
    sc.frame_start, sc.frame_end = 0, n
    if which == "tli" and TOP == "gemini-transtage":
        lgs.ALONE["craft"] = TOP
    if which == "tli" and TOP == "da":                    # the hydrogen stage burns for the Moon and lets the craft go
        lgs.ALONE["craft"] = "da-stack"
    if which == "tli" and TOP == "lpm":                   # so does lunar-orbit Gemini's Centaur (shots/lunar-gemini.md, 13)
        lgs.ALONE["craft"] = "lpm-centaur"
    HOME["on"] = TOP == "eor" and which in ("tei", "tec", "earth")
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
