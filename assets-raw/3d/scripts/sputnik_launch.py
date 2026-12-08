"""Sputnik 1's launch (`sputnik-1-launch`): the R-7 leaving Site 1, in daylight (the real launch was
at night: daytime launches only, user, 2026-11-29). Three variants on the game's timing (the drawn
clip's sidecars: the same beats as Explorer's launch, so no sidecar of its own).

    blender -b --python assets-raw/3d/scripts/sputnik_launch.py -- <variant> [first last] [--still t]

Beats: the vents plume until 1 s; ignition at 0.85 s, the flame pouring into the pit and the cloud
rolling out of its far end; release at 1.6 s, the four support trusses swinging back as the rocket
rises out of them; the climb, the camera tilting after it.
- glitch: one strap-on (Block G, as on the night: its engine was late to full thrust) falters: its
  flames stutter and shorten, the climb sags, then it picks up. No drift.
- failure: a strap-on's engine dies at 3.0 s (dark smoke from it), and the emergency cut-off shuts
  the rest down a moment later; the rocket coasts, drifting a few degrees, slows and starts to
  fall back; range safety's destruct breaks it up over the pad (`r7_fx.break_up`).
"""
import math
import os
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import puffs  # noqa: E402
import r7  # noqa: E402
import r7_fx  # noqa: E402
import site1  # noqa: E402
import style_tests  # noqa: E402

CLIP = os.environ.get("LW_CLIP", "sputnik-1-launch")      # another R-7 mission's clip: vostok_pad.py
FPS = 30
CAM_AT = Vector((-34.0, -76.0, 3.0))
CAM_AIM = Vector((6.0, 0.0, 12.0))
GLITCH_BLOCK = 3            # the strap-on that falters (the camera's side)
DEAD_BLOCK = 3              # the failure's dead strap-on
if site1.MODEL:             # Baikonur's model: past its lamp post by the gate; its packet turned 225 degrees, block 0 the camera's
    CAM_AT = Vector((-20.0, -80.0, 3.0))
    CAM_AIM = Vector((4.0, 0.0, 12.0))
    GLITCH_BLOCK = DEAD_BLOCK = 0
CUTOFF = 0.25               # the failure: the rest shut down this long after the dead one

launch_clip.CG = r7.CG
launch_clip.ACCEL = 4.2     # the R-7 left its pad slowly: about 1.4 times its weight in thrust
launch_clip.VOLUME_RANGE = (20.0, 260.0)


class Flight(launch_clip.Flight):
    """Explorer's flight model, without Juno I's turn on its stand."""

    def matrix(self, f, lift):
        s = self.states[f]
        rot = Matrix.Rotation(s["tilt"], 4, self.across.cross(Vector((0, 0, 1))).normalized() * -1)
        return Matrix.Translation(s["base"] + Vector((0, 0, lift))) @ rot


def build(variant):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    lift = site1.build(common.collection("site1"))
    root = r7.build(common.collection("r7"))
    root.location.z = lift
    style_tests.look_clean()
    old = bpy.data.objects.get("lox-vent")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    cam = style_tests.camera(location=tuple(CAM_AT), target=tuple(CAM_AIM), lens=40)
    cam.data.clip_end = site1.CLIP_END
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(launch_clip.DURATION[variant] * FPS))
    sc.frame_start, sc.frame_end = 0, n
    across = tuple(cam.matrix_world.to_3x3().col[0])[:2]
    flight = Flight(variant, across)

    # the masts are already down (the countdown lowered them)
    site1.set_masts(site1.masts())

    col = common.collection("exhaust")
    exits = r7_fx.flames(col)
    light = bpy.data.lights.new("flame-light", "POINT")
    light.color = (1.0, 0.5, 0.18)
    light.shadow_soft_size = 3.0
    light.volume_factor = 0.25
    lo = bpy.data.objects.new("flame-light", light)
    col.objects.link(lo)
    lo.parent = root
    lo.location = (0, 0, -4.0)
    cloud = r7_fx.pit_cloud(col)
    cmat = cloud.data.materials[0]
    noises = [nd for nd in cmat.node_tree.nodes if nd.type == "TEX_NOISE"]
    for nd in noises:
        nd.noise_dimensions = "4D"
    glow_in = next(nd for nd in cmat.node_tree.nodes if nd.type == "MAP_RANGE"
                   and abs(nd.inputs["To Min"].default_value - 2.2) < 1e-6)

    vapour = puffs.material("puff-vapour", density=1.6, noise_scale=1.8)
    steam = puffs.material("puff-steam", density=5.0)
    smoke = puffs.material("puff-smoke", density=3.0, white=(0.55, 0.52, 0.48), dark=(0.05, 0.045, 0.04))
    fire = puffs.material("puff-fire", density=4.0, white=(0.2, 0.18, 0.16), dark=(0.04, 0.035, 0.03),
                          heat=9.0, heat_color=(1.0, 0.3, 0.03))
    pcol = common.collection("puffs")
    rest = flight.matrix(0, lift)
    r7_fx.vents(rest, pcol, vapour, n, lambda t: 1.0 if t < 0.9 else 0.0)
    r7_fx.skin_vapour(rest, pcol, vapour, n, lambda t: 1.0 if t < 1.2 else None, CAM_AT)

    rnd = random.Random(7)
    fork = int(round(launch_clip.FORK * FPS))
    for f in range(n + 1):
        s = flight.states[f]
        t = s["t"]
        whole = s["whole"]
        if whole or variant != "failure":
            root.matrix_world = flight.matrix(f, lift)
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
        flick = 1.0 + 0.06 * math.sin(f * 2.3) + 0.04 * math.sin(f * 5.1)
        base_len = (launch_clip.smooth((t - launch_clip.IGNITE) / 0.35)) if whole else 0.0
        for block, es in exits.items():
            length = base_len * flick
            if variant == "glitch" and block == GLITCH_BLOCK and s["rough"] > 0:
                length *= 1.0 - 0.85 * s["rough"] * (0.5 + 0.5 * rnd.random())
            if variant == "failure" and t >= launch_clip.FORK:
                dead_for = t - launch_clip.FORK
                if block == DEAD_BLOCK:
                    length *= max(0.0, 1 - dead_for / 0.12) * (0.4 + 0.6 * rnd.random())
                else:
                    length *= max(0.0, 1 - (dead_for - CUTOFF) / 0.15) if dead_for > CUTOFF else 1.0
            for k, e in enumerate(es):
                e.scale = (1.0, 1.0, max(length * (1 + 0.04 * math.sin(f * 1.7 + k)), 0.001))
                e.keyframe_insert("scale", frame=f)
                for c in e.children:
                    c.hide_render = length < 0.01
                    c.keyframe_insert("hide_render", frame=f)
        total = s["thrust"] if whole else 0.0
        light.energy = 4.0e5 * total * flick
        light.keyframe_insert("energy", frame=f)
        # the pit cloud grows from ignition, boiling; glowing while the flame's in the opening
        grow = 0.0 if t < launch_clip.IGNITE else 0.15 + 0.85 * (1 - math.exp(-(t - launch_clip.IGNITE) / 1.4))
        cloud.scale = (max(grow, 0.001),) * 3
        cloud.keyframe_insert("scale", frame=f)
        cloud.hide_render = grow < 0.01
        cloud.keyframe_insert("hide_render", frame=f)
        for nd in noises:
            launch_clip.key_node_input(nd.inputs["W"], t * 0.3, f)
        height = s["base"].z
        launch_clip.key_node_input(glow_in.inputs["To Min"], 2.2 * total * max(0.1, 1 - height / 20) if whole else 0.0, f)
        aim, lens = camera_at(flight, f, variant)
        cam.rotation_euler = (aim - CAM_AT).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)

    site1.swing_trusses(site1.trusses(), launch_clip.RELEASE + 0.05, 1.3)

    exit_ = common.empty("r7-exit", col, root, (0, 0, -1.0))
    if variant == "failure":
        fb = int(round(launch_clip.BREAKUP * FPS))
        wreck = r7_fx.break_up(root, lambda f: flight.matrix(f, lift), fb, n, col, pcol, smoke, fire)
        follow_wreckage(flight, cam, wreck, n, fb)
    launch_clip.trail(flight, exit_, pcol, steam, n, soot=smoke)
    for fc in puffs._fcurves(root) + puffs._fcurves(cam):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    return flight


def camera_at(flight, f, variant):
    s = flight.states[f]
    t = s["t"]
    follow = launch_clip.smooth((t - launch_clip.RELEASE - 0.3) / 1.4)
    climb = s["base"].z
    aim = CAM_AIM + Vector((0, 0, 0.8 * climb * follow))
    lens = 40 + 6 * launch_clip.smooth((t - 3.0) / 3.0)
    return aim, lens


def follow_wreckage(flight, cam, wreck, n, fb):
    held, lens0 = camera_at(flight, fb, "failure")
    aim = held.copy()
    for f in range(fb, n + 1):
        pts = wreck.get(f)
        if pts:
            mid = sum(pts, Vector()) / len(pts)
            mid.z = min(max(mid.z, 6.0), 18.0)
            k = launch_clip.smooth((f - fb) / (1.2 * FPS))
            aim = aim.lerp(held.lerp(mid, k), 0.25)
        cam.rotation_euler = (aim - CAM_AT).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens0 - 10 * launch_clip.smooth((f - fb) / (1.0 * FPS))
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    build(variant)
    if "--still" in argv:
        t = float(argv[argv.index("--still") + 1])
        launch_clip.render_still(variant, t, launch_clip.FRAMES.parent / "previews" / "sputnik-launch" / f"{variant}-{t:.2f}.png")
    else:
        nums = [int(a) for a in argv[1:3] if a.lstrip("-").isdigit()]
        launch_clip.render_frames(variant, *(nums + [None, None])[:2], clip=CLIP)
