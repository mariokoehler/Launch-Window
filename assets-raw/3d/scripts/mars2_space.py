"""Mars 2 and 3 (1971) from the climb to Mars's ground: `mars-2-ascent`, `-deployment`, `-tpi` (Luna 15's, the Proton with the
Block D, through zond5_flight's PAYLOAD_BUILD), `-earth-departure` (planets.py's), `-earth-mars-transit` (Ranger's coast),
`-mars-approach`, `-lander-detachment` (planets.py's separation), `-mars-descent` (planets.py's, the capsule under its
parachute in Mars's sky), `-mars-landing` (planets.py's, the station on its own), `-mars-surface`, `-mars-rover`,
`-mars-orbit` (planets.py's); three variants each, as frames, timed to the drawn sidecars. (shots/mars-2.md)
- surface: the petals open (0.4 s), the antennas swing up (1.7 s). Glitch: one antenna stops half way. Failure: the
  antennas never move; the signal stops (Mars 3's: some 20 seconds).
- rover: the arm sets the PrOP-M down (0.3 s), it walks off on its skis (1.9 s), its tether trailing. Glitch: its skis
  work but it sits stuck. Failure: it stops.

    blender -b --python assets-raw/3d/scripts/mt2_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/mars2_space.py -- --sidecars
"""
import json
import math
import os
import sys
from pathlib import Path

os.environ["LW_PROTON"] = "ye8"            # the plain fairing
os.environ["LW_PREFIX"] = "mars-2"

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import launch_clip  # noqa: E402
import luna15_space as l15  # noqa: E402
import mars2  # noqa: E402
import planets  # noqa: E402
import ranger_space as rs  # noqa: E402
import style_tests  # noqa: E402
import zond5_flight  # noqa: E402

FPS = 30
smooth = launch_clip.smooth
keyed, cam_keys = rs.keyed, rs.cam_keys


def folded(col, parent=None):
    return mars2.orbiter(col, parent)


def opened(col):
    r = mars2.orbiter(col)
    mars2.set_open(1.0)
    return r


def bare(col):
    r = mars2.orbiter(col, with_capsule=False)
    mars2.set_open(1.0)
    return r


import craft_models  # noqa: E402
M2_MODEL = craft_models.MARS2_ON
zond5_flight.PAYLOAD_BUILD = folded
if M2_MODEL:                # (the user's Mars 2 fits the Proton-K model's planetary fairing: 5.7 cm)
    zond5_flight.proton.PLAIN = "model"
l15.SHIP_ROOT = "m2"
rs.SHIP = opened
rs.VIEW = 1.6


def block_d(col):
    return planets.upper_stage(col, radius=1.85, length=5.7, name="blockd")


def capsule_down(col):
    """The capsule under its canopy (its heat shield gone, its back up)."""
    return mars2.capsule(col)


def station(col):
    return mars2.station(col)


# --- on the ground ----------------------------------------------------------------------------------

SF_PETALS, SF_ANT, SF_JAM = (0.4, 1.4), 1.7, 2.3


def ground_scene():
    rs.fresh()
    style_tests.render_settings(samples=24)
    style_tests.clear_lights()
    planets.mars_world()
    style_tests.sun(elevation=30, rotation=150, strength=3.0)
    launch_clip.VOLUME_RANGE = (0.2, 250.0)
    planets.mars_ground(common.collection("ground"))


SF_COVER = (0.0, 0.45)      # the model's cover thrown off, before the petals (alike in every variant)


def build_surface(variant, n):
    if M2_MODEL:
        return build_surface_model(variant, n)
    ground_scene()
    s = station(common.collection("m2s"))
    keyed(s, 0, Matrix())
    for f in range(n + 1):
        t = f / FPS
        pet = smooth((t - SF_PETALS[0]) / (SF_PETALS[1] - SF_PETALS[0]))
        if variant == "failure":
            ant = 0.0
        elif variant == "glitch":
            ant = 0.5 * smooth((t - SF_ANT) / (SF_JAM - SF_ANT))
        else:
            ant = smooth((t - SF_ANT) / 0.8)
        mars2.key_station(f, pet, ant)
    c0, a0 = Vector((5.7, -1.8, 1.2)), Vector((0.2, 0, 0.7))     # (round from the landing's side: a cut; user, 2026-12-07)
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=32)
    cam.data.clip_start, cam.data.clip_end = 0.05, 3000.0
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, c0 + Vector((-0.05, 0.04, 0.0)) * t, a0)
    rs.blur(0.2)


def build_surface_model(variant, n):
    """build_surface with the model: the cover thrown off first, then the petals, the antennas (as ours)."""
    ground_scene()
    s = station(common.collection("m2s"))
    keyed(s, 0, Matrix())
    craft_models.mars2_cover_settle()
    for f in range(n + 1):
        t = f / FPS
        pet = (t - SF_PETALS[0]) / (SF_PETALS[1] - SF_PETALS[0])
        if variant == "failure":
            ant = 0.0
        elif variant == "glitch":
            ant = 0.5 * smooth((t - SF_ANT) / (SF_JAM - SF_ANT))
        else:
            ant = (t - SF_ANT) / 0.8
        craft_models.mars2_surface(shell=(t - SF_COVER[0]) / (SF_COVER[1] - SF_COVER[0]), petals=pet, antennas=ant, frame=f)
    c0, a0 = Vector((5.7, -1.8, 1.2)), Vector((0.2, 0, 0.7))     # (round from the landing's side: a cut; user, 2026-12-07)
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=32)
    cam.data.clip_start, cam.data.clip_end = 0.05, 3000.0
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, c0 + Vector((-0.05, 0.04, 0.0)) * t, a0)
    rs.blur(0.2)


RV_SET, RV_WALK, RV_FORK = (0.3, 1.6), 1.9, 2.9
RV_SPEED = 0.15             # the model's PrOP-M, metres a second (sped up a lot, as ours)


def build_rover_model(variant, n):
    """build_rover with the model: the station turned so its arm faces +X (the camera's side), open, its cover beside
    it; the arm sets PrOP-M down, it walks off on its skis, its tether paying out. Glitch: its cranks turn but it sits
    stuck. Failure: it stops."""
    ground_scene()
    s = station(common.collection("m2s"))
    keyed(s, 0, Matrix.Rotation(-craft_models.M2_ARM_PHI, 4, "Z"))
    craft_models.mars2_cover_settle()
    step = craft_models._m2_gait(1.0)[0]
    for f in range(n + 1):
        t = f / FPS
        arm = (t - RV_SET[0]) / (RV_SET[1] - RV_SET[0])
        d = RV_SPEED * max(0.0, t - RV_WALK)
        turns = None
        if variant != "success" and t > RV_FORK:
            d = RV_SPEED * (RV_FORK - RV_WALK)
            if variant == "glitch":
                turns = RV_SPEED * (t - RV_WALK) / step       # (the cranks turn on, in place)
        craft_models.mars2_surface(shell=1.0, petals=1.0, antennas=1.0, arm=arm, walk_d=d, turns=turns, frame=f)
    c0, a0 = Vector((2.6, -3.6, 1.0)), Vector((1.1, 0, 0.3))
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=35)
    cam.data.clip_start, cam.data.clip_end = 0.02, 3000.0
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, c0 + Vector((0.02, 0.03, 0.0)) * t, a0 + Vector((0.03, 0, 0)) * t)
    rs.blur(0.2)


def build_rover(variant, n):
    if M2_MODEL:
        return build_rover_model(variant, n)
    ground_scene()
    s = station(common.collection("m2s"))
    keyed(s, 0, Matrix())
    mars2.set_petals(1.0)
    mars2.set_antennas(1.0)
    rv = mars2.rover()
    bpy.context.view_layer.update()
    r0 = rs.unparent(rv)
    tether_mat = common.material("tether", (0.1, 0.1, 0.1), roughness=0.6)
    tb = bmesh.new()
    common.beam((0, 0, 0), (1, 0, 0), 0.008, tb)
    tether = common.mesh_object("tether", tb, common.collection("tether"), tether_mat)
    start = r0.translation.copy()
    ground = Vector((1.5, 0.0, 0.02))
    x = 0.0
    for f in range(n + 1):
        t = f / FPS
        u = smooth((t - RV_SET[0]) / (RV_SET[1] - RV_SET[0]))
        arc = start.lerp(ground, u) + Vector((0, 0, 0.35 * math.sin(math.pi * u)))
        step = 0.0
        if t > RV_WALK:
            moving = variant == "success" or t < RV_FORK
            stepping = variant != "failure" or t < RV_FORK
            phase = (t - RV_WALK) * 1.2
            if moving:
                x += 0.12 / FPS * (0.5 + 0.5 * math.sin(2 * math.pi * phase))
            if stepping:
                step = 0.025 * abs(math.sin(2 * math.pi * phase))       # it hitches itself along on its skis
        at = arc + Vector((x, 0, step))
        keyed(rv, f, Matrix.Translation(at) @ r0.to_3x3().to_4x4())
        anchor = Vector((0.6, 0.0, 0.55))
        d = at + Vector((-0.12, 0, 0.05)) - anchor
        tether.matrix_world = Matrix.Translation(anchor) @ Vector((1, 0, 0)).rotation_difference(d.normalized()).to_matrix().to_4x4() \
            @ Matrix.Diagonal((d.length, 1, 1, 1))
        tether.keyframe_insert("location", frame=f)
        tether.keyframe_insert("rotation_euler", frame=f)
        tether.keyframe_insert("scale", frame=f)
    c0, a0 = Vector((2.6, -3.6, 1.0)), Vector((1.1, 0, 0.3))
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=35)
    cam.data.clip_start, cam.data.clip_end = 0.02, 3000.0
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, c0 + Vector((0.02, 0.03, 0.0)) * t, a0 + Vector((0.03, 0, 0)) * t)
    rs.blur(0.2)


DS_LOOK = ((14.0, -23.0, -1.5), (0.0, 0.0, 7.5))     # the model's descent: from below, the module and its big main chute
LANDING = dict(down={"success": 3.2, "glitch": 2.8, "failure": 3.3}, lets={"success": 2.667, "glitch": 2.667, "failure": 2.667}, fork=2.3)

l15.CLIPS_OF.clear()
l15.CLIPS_OF.update({"ascent": "mars-2-ascent", "deploy": "mars-2-deployment", "tpi": "mars-2-tpi", "departure": "mars-2-earth-departure",
                     "transit": "mars-2-earth-mars-transit", "approach": "mars-2-mars-approach", "detach": "mars-2-lander-detachment",
                     "descent": "mars-2-mars-descent", "landing": "mars-2-mars-landing", "surface": "mars-2-mars-surface",
                     "rover": "mars-2-mars-rover", "orbit": "mars-2-mars-orbit"})
l15.BUILD.update({
    "departure": lambda v, n: planets.build_departure(v, n, folded, mars2.key_open, stage=block_d, spin=0.0, view=1.4),
    "transit": rs.build_coast, "approach": planets.build_mars_approach,
    "detach": lambda v, n: planets.build_separation(v, n, opened, "m2-cap", view=1.2),
    "descent": lambda v, n: planets.build_cloud_descent(v, n, capsule_down, chute=2.4, size=1.2, flip=True, world="mars", fork=2.7,
                                                       draw_chute=not M2_MODEL, look=DS_LOOK if M2_MODEL else None),
    "landing": lambda v, n: planets.build_venus_landing(v, n, station, chute=None if M2_MODEL else 1.6, size=0.8, rest=0.0, world="mars",
                                                        **LANDING),
    "surface": build_surface, "rover": build_rover,
    "orbit": lambda v, n: planets.build_venus_orbit(v, n, bare, spin=0.0, planet="mars")})


def write_sidecars():
    l15.write_sidecars()


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        write_sidecars()
