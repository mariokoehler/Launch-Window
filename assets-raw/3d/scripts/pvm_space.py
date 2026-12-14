"""Pioneer Venus Multiprobe (August 1978) from the climb into Venus's air: `pioneer-venus-multiprobe-ascent`, `-deployment`,
`-tpi`, `-earth-departure`, `-venus-approach` (as the Orbiter's, pvo_space.py), `multiprobe-large-release`,
`multiprobe-small-release`, `multiprobe-large-entry`, `-large-descent`, `-small-entry`, `-small-descent`; three variants each,
as frames, timed to the drawn sidecars. (shots/pioneer-venus-multiprobe.md)
- large release: the bus spinning, Venus ahead; the large probe pushed off its nose (0.8 s). Glitch: it hangs on
  until a second firing (2.0 s). Failure: it never parts.
- small release: the large probe gone, the three small ones flung off round the cone (1.6 s). Glitch: one hangs on
  until 2.3 s. Failure: one never parts.
- entries: planets.py's, the probe plunging heat shield first. Descents: planets.py's, down through the clouds, the
  large probe under its parachute, the small ones falling free.
With the user's Multiprobe (craft_models.PVM_ON): the Orbiter's launch hardware, the small probes' clamps swinging out
as they go, the probes alone (craft_models.pvm_probe): the heat shields charring through the entries, the large
probe's vessel under its own main chute, the small ones' doors open in the descents.

    blender -b --python assets-raw/3d/scripts/pvm_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/pvm_space.py -- --sidecars
"""
import json
import math
import os
import sys
from pathlib import Path

os.environ["LW_ATLAS"] = "centaur"
PREFIX = "pioneer-venus-multiprobe"

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import launch_clip  # noqa: E402
import pioneer_venus  # noqa: E402
import planets  # noqa: E402
import ranger_space as rs  # noqa: E402
import space_fx  # noqa: E402
import style_tests  # noqa: E402
import surveyor_space  # noqa: E402

FPS = 30
smooth = launch_clip.smooth
keyed, cam_keys, unparent = rs.keyed, rs.cam_keys, rs.unparent


def bus(col, parent=None):
    return pioneer_venus.build(col, parent, name="mp", kind="multiprobe")


rs.PAYLOAD = dict(build=bus, root="mp", key_open=lambda f, u: None, shroud_r=1.65)
import craft_models  # noqa: E402
if craft_models.PVM_ON:            # (the Orbiter model's D-1A fairing, base ring, equipment cone and attach fitting)
    rs.PAYLOAD.update(shroud_r=None, shroud=craft_models.pvo_shroud)
rs.SHIP = lambda col: bus(col)
rs.VIEW = 1.3


def _charring(root):
    g = planets.EN_GLOW                                            # (the heat shield chars through the glow)
    craft_models.pvm_char(root, 0.0, int(round(g[0] * FPS)))
    craft_models.pvm_char(root, 1.0, int(round(g[2] * FPS)))


def large_probe(col, pose="entry"):
    if craft_models.PVM_ON:
        root = craft_models.pvm_probe(col, "lp", "large", pose)
        if pose == "entry":
            _charring(root)
        return root
    root = common.empty("lp", col)
    pioneer_venus.probe(col, root, "lp", 0.75)
    return root


def small_probe(col, pose="entry"):
    if craft_models.PVM_ON:
        root = craft_models.pvm_probe(col, "sp", "small", pose)
        if pose == "entry":
            _charring(root)
        else:
            craft_models.pvm_char(root, 1.0)
        return root
    root = common.empty("sp", col)
    pioneer_venus.probe(col, root, "sp", 0.4)
    return root


LP_ENTRY = (craft_models.PVM_LP_R, craft_models.PVM_LP_NOSE) if craft_models.PVM_ON else (0.75, 0.71)
SP_ENTRY = (craft_models.PVM_SP_R, craft_models.PVM_SP_NOSE) if craft_models.PVM_ON else (0.4, 0.38)
LP_DESCENT = dict(chute=1.6, size=1.0)
if craft_models.PVM_ON:            # (its own main chute, 9.3 m up its lines: the camera back to see it all)
    LP_DESCENT.update(draw_chute=False, look=((9.5, -15.0, 3.6), (0.0, 0.0, 4.6)))
CLAMP_OPEN = 0.25                  # s: a small probe's clamp swings out as it leaves (the model's first 0.35 of its path)


RL_PUSH = {"large": 0.8, "small": 1.6}
RL_LATE = {"large": 2.0, "small": 2.3}
SPIN = 0.25
rs.SPIN = SPIN                            # (the approach spins the bus as the departure and releases do)


def build_release(variant, n, which):
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.2, 150.0)
    rs.black_space(sun_elev=25, sun_rot=150)
    r = 6.05e6 * planets.VENUS_SCALE
    v = planets.venus(common.collection("planet"), Vector((r * 0.9, r * 2.6, -r * 0.6)), r)      # beyond the bus, from the camera
    b = bus(common.collection("mp"))
    along = Matrix.Rotation(math.radians(90), 4, "Y")              # the spin axis (its nose) along +X, to Venus
    b.matrix_world = along
    bpy.context.view_layer.update()
    if which == "small":
        for o in [bpy.data.objects["mp-large"]] + list(bpy.data.objects["mp-large"].children_recursive):
            o.hide_render = True
        names = [f"mp-small{k}" for k in range(3)]
    else:
        names = ["mp-large"]
    rel = {nm: (along.inverted() @ unparent(bpy.data.objects[nm])) for nm in names}
    clamps = {}
    if which == "small" and craft_models.PVM_ON:                  # (the clamps, swung in the bus's frame, then let go)
        bpy.context.view_layer.update()
        bus_m = along.inverted() @ bpy.data.objects["mp-model-PVM_Bus"].matrix_world
        for k in range(3):
            c = bpy.data.objects[f"mp-model-PVM_Clamp_{k + 1}"]
            hinge = (Vector(c["rest_loc"]), Vector(tuple(c.rotation_axis_angle)[1:]), math.radians(c["travel_deg"]))
            unparent(c)
            clamps[k] = (c, hinge)
    pcol = common.collection("puffs")
    for f in range(n + 1):
        t = f / FPS
        spin = Matrix.Rotation(2 * math.pi * SPIN * t, 4, "Z")
        keyed(b, f, along @ spin)
        for k, nm in enumerate(names):
            first = k == 0
            when = RL_PUSH[which]
            if variant == "glitch" and first:
                when = RL_LATE[which]
            stuck = variant == "failure" and first
            o = bpy.data.objects[nm]
            if k in clamps:                                         # (its clamp: open with the bus, then free of it)
                c, (rest, axis, travel) = clamps[k]
                w_ = -1.0 if stuck or t < when else t - when
                u = min(1.0, max(0.0, w_ / CLAMP_OPEN))
                swung = bus_m @ Matrix.Translation(rest) @ Matrix.Rotation(travel * u, 4, axis)
                if w_ <= CLAMP_OPEN:
                    keyed(c, f, along @ spin @ swung)
                else:
                    tg, w2 = when + CLAMP_OPEN, w_ - CLAMP_OPEN
                    let = along @ Matrix.Rotation(2 * math.pi * SPIN * tg, 4, "Z") @ swung
                    out = let.translation - Vector((let.translation.x, 0, 0))
                    out = out.normalized() if out.length > 1e-6 else Vector((0, 1, 0))
                    keyed(c, f, Matrix.Translation(out * (0.45 * w2) + Vector((0.1 * w2, 0, 0))) @ let
                          @ Matrix.Rotation(0.8 * w2, 4, "X"))                   # (straight on, tumbling slowly)
            if stuck or t < when:
                keyed(o, f, along @ spin @ rel[nm])
                continue
            w = t - when
            t0 = Matrix.Rotation(2 * math.pi * SPIN * when, 4, "Z")
            at = along @ t0 @ rel[nm]
            if which == "large":
                off = Vector((0.6 * w + 0.1 * w * w, 0, 0))                          # pushed off the nose, along the axis
            else:
                radial = (at.translation - Vector((at.translation.x, 0, 0)))
                radial = radial.normalized() if radial.length > 1e-6 else Vector((0, 1, 0))
                off = radial * (0.9 * w) + Vector((0.25 * w, 0, 0))                  # flung out by the spin
            keyed(o, f, Matrix.Translation(off) @ at @ Matrix.Rotation(2 * math.pi * SPIN * w, 4, "Z"))    # straight on, still turning
    for k, nm in enumerate(names):
        tries = [RL_PUSH[which]] + ([RL_LATE[which]] if variant != "success" and k == 0 else [])
        for i, when in enumerate(tries):
            sc = bpy.context.scene
            sc.frame_set(int(round(when * FPS)))
            space_fx.gas(pcol, f"rel-{k}-{i}", bpy.data.objects[nm].matrix_world.translation.copy(), int(round(when * FPS)), n, count=5,
                         reach=0.5, size=0.12)
    c0, a0 = Vector((-2.0, -9.5, 2.5)), Vector((2.2, 0, 0.0))
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=32)
    cam.data.clip_start, cam.data.clip_end = 0.1, 5.0e6
    for f in range(n + 1):
        t = f / FPS
        cam_keys(cam, f, c0 + Vector((0.12, 0.05, 0.0)) * t, a0 + Vector((0.2, 0, 0)) * t)
    rs.blur(0.2)


def _large_descent(v, n):
    planets.build_cloud_descent(v, n, lambda c: large_probe(c, "descent"), **LP_DESCENT)
    import recovery
    c = bpy.data.objects.get("lp-model-PVM_LP_MainChute")
    if c is not None and recovery.REAL_CHUTE:                      # the model's main as cloth (user, 2026-12-14)
        import real_chute
        fk = int(round(planets.DS_FORK * planets.FPS))
        real_chute.swap([c], n, fill=(lambda f: 0.2 if f > fk else 1.0) if v == "failure" else None)


CLIPS_OF = {"ascent": f"{PREFIX}-ascent", "deploy": f"{PREFIX}-deployment", "tpi": f"{PREFIX}-tpi",
            "departure": f"{PREFIX}-earth-departure", "approach": f"{PREFIX}-venus-approach",
            "large_release": "multiprobe-large-release", "small_release": "multiprobe-small-release",
            "large_entry": "multiprobe-large-entry", "large_descent": "multiprobe-large-descent",
            "small_entry": "multiprobe-small-entry", "small_descent": "multiprobe-small-descent"}
surveyor_space.CLIPS_OF.clear()
surveyor_space.CLIPS_OF.update(CLIPS_OF)
surveyor_space.BUILD.update({
    "departure": lambda v, n: planets.build_departure(v, n, bus, lambda f, u: None, spin=SPIN, opened=True),
    "approach": planets.build_venus_approach,
    "large_release": lambda v, n: build_release(v, n, "large"),
    "small_release": lambda v, n: build_release(v, n, "small"),
    "large_entry": lambda v, n: planets.build_venus_entry(v, n, large_probe, *LP_ENTRY, view=1.4),
    "small_entry": lambda v, n: planets.build_venus_entry(v, n, small_probe, *SP_ENTRY, view=0.9),
    "large_descent": lambda v, n: _large_descent(v, n),
    "small_descent": lambda v, n: planets.build_cloud_descent(v, n, lambda c: small_probe(c, "descent"), chute=None, size=0.6)})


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
