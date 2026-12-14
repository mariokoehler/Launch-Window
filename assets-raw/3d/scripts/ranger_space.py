"""Ranger from the climb to the Moon (`ranger-ascent`, `-deployment`, `-tpi`, `-trans-lunar-coast`,
`-lunar-approach`, `-lunar-impact`), three variants each, as frames, timed to the drawn clips' sidecars
(their cues kept as they are). (shots/ranger-3.md, steps 4-9)

With the user's models (atlas.MODEL, ranger.MODEL): the spent Atlas backs straight off until the Agena's engine is out of
the adapter, the booster section drops straight until clear of the tank, the one-piece shroud is thrown straight ahead
until clear of the Ranger; the ice layer is gone in space. The Ranger unfolds in stages: its panels and dish after it's
let go (the TPI, longer: `TPI_D`), the gamma-ray boom in the coast, the omni antenna and the radar altimeter in the
approach (the omni swung off the capsule's top and the altimeter out before the capsule would part), seen from behind on
the sunlit side (`AP_CAM`) in 2 s added at its start (`AP_HOLD`) before the camera swings round to the drawn view.

    blender -b --python assets-raw/3d/scripts/ranger_<ascent|deploy|tpi|coast|approach|impact>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/ranger_space.py -- --sidecars
"""
import json
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ascent_clip  # noqa: E402
import atlas  # noqa: E402
import atlas_fx  # noqa: E402
import biosat_return  # noqa: E402
import common  # noqa: E402
import craft_models  # noqa: E402
import earth  # noqa: E402
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import lc12  # noqa: E402
import lunar_ground  # noqa: E402
import moon  # noqa: E402
import puffs  # noqa: E402
import ranger  # noqa: E402
import space_fx  # noqa: E402
import sputnik_ascent  # noqa: E402
import style_tests  # noqa: E402
import vostok_flight  # noqa: E402

FPS = 30
CLIPS = biosat_return.CLIPS
REPLAY = Path(__file__).resolve().parents[2] / "replay" / "drawn-sidecars"   # (the drawn clips' timing: the base, kept)
SUN = Vector((0.35, -0.5, 0.78))
MOON_SCALE = 0.05
smooth = launch_clip.smooth
keyed, cam_keys, fresh, blur = vostok_flight.keyed, vostok_flight.cam_keys, biosat_return.fresh, vostok_flight.blur


DRAWN_AS = {}      # a 3D-only clip (no drawn one): the drawn clip whose timing it takes (pioneer10_space.py's cruise)


def drawn(clip, v):
    d = json.loads((REPLAY / f"{DRAWN_AS.get(clip, clip)}-{v}.json").read_text(encoding="utf-8"))
    import approach                                     # (the meetings' own lengths and moved cues: approach.RETIME)
    return approach.RETIME[clip](d, v) if clip in approach.RETIME else d


def D(clip):
    return {v: drawn(clip, v)["duration"] for v in ("success", "glitch", "failure")}


TPI_D = {"success": 9.0, "glitch": 9.0, "failure": 6.0}   # the model's TPI: 3 s longer where it unfolds (user, 2026-12-03:
# "if necessary make the clips longer to let the model shine"); the drawn timing (reveal, cues) kept


AP_HOLD = 2.0    # the model's approach: 2 s more at its start, the omni antenna and altimeter unfolding in a view of their own
# (as TPI_D); the drawn timeline after it (the Moon, the variants, the reveal and cues: shifted by this)


def hold(which):
    """Seconds added at the clip's start: the approach's with the Ranger's model (not another probe's), else none."""
    return AP_HOLD if which == "approach" and ranger.MODEL and SHIP is None else 0.0


def durations(which):
    """The clip's lengths: the drawn ones, the TPI's and the approach's own with the Ranger's model (not another probe's)."""
    if which == "tpi" and ranger.MODEL and PAYLOAD is None:
        return dict(TPI_D)
    return {v: d + hold(which) for v, d in D(CLIPS_OF[which]).items()}


def space(altitude, over, clouds=0.7):
    globe = earth.build(common.collection("orbit"), SUN, altitude=altitude, clouds=clouds, over=over)
    style_tests.render_settings(samples=24)
    bpy.context.scene.view_settings.exposure = -0.3
    return globe, bpy.data.objects["earth-atmosphere"]


def black_space(sun_elev=25, sun_rot=210, below=None, surface=False):
    """Black space, its stars and the sun. `surface`: on the Moon's ground (the landing sites, 2026-12-01, user): the Apollo
    photographs' harsh light, the sun 2.6 times as strong, almost no fill from below (0.04 for 0.45), exposure -0.85 (lit
    sides bright, shaded sides black); LW_NO_MOON_HARSH brings back the plain light. (The look stays AgX's Medium High
    Contrast: render_settings() sets it again at render time, and the user chose from stills rendered so.)"""
    sc = bpy.context.scene
    style_tests.render_settings(samples=24)
    style_tests.clear_lights()
    import os
    harsh = surface and not os.environ.get("LW_NO_MOON_HARSH")
    earth.sky(below=below, fill=0.04 if harsh else None)   # ("moon": the Moon below lights a craft with its grey)
    style_tests.sun(elevation=sun_elev, rotation=sun_rot, strength=4.0 * (2.6 if harsh else 1.0))
    sc.view_settings.exposure = -0.85 if harsh else -0.3


def key_flame(e, f, k, width=1.0):
    e.scale = (width, width, max(k, 0.001))
    e.keyframe_insert("scale", frame=f)
    for c in e.children:
        c.hide_render = k < 0.01
        c.keyframe_insert("hide_render", frame=f)


def unparent(o):
    bpy.context.view_layer.update()
    m = o.matrix_world.copy()
    o.parent = None
    o.matrix_world = m
    return m


def constant(*owners):
    for owner in owners:
        for fc in puffs._fcurves(owner):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


# --- ascent ---------------------------------------------------------------------------------------

A_CUT, A_STAGE, A_BREAK, A_DRIFT = 2.6, 2.9, 3.4, 3.2
A_CLEAR = 1.1       # the model's booster section, its ring 4.6 m up round the tank's foot: straight aft until clear (5.4 m)
A_PANELS = 4.6      # the Atlas-Centaur model's insulation panels go (after the reveals; in flight 31 s after the boosters,
A_PANEL_SWING = 0.5     # before the fairing and the Centaur's separation, the deployment's): hinged out from their feet
A_PANEL_FREE = math.radians(45)     # over this long, free at 45 degrees (the model's README), then tumbling away aft
A_AXIS = Vector((math.cos(math.radians(30)), 0.0, math.sin(math.radians(30))))


def centaur_model():
    return atlas.MODEL and atlas.KIND == "centaur"


def ascent_shroud():
    """The ascent's shroud: the Atlas-Centaur's as in the payload's deployment (the model's fairing holds only Surveyor),
    the Atlas-Agena's always the model's (or the payload's own: own_shroud)."""
    return PAYLOAD["shroud_r"] if PAYLOAD and atlas.KIND == "centaur" else None


def own_shroud():
    """The payload's own shroud for the Agena's, if it brings one (PAYLOAD's `shroud`: Lunar Orbiter's model)."""
    if PAYLOAD and PAYLOAD.get("shroud"):
        PAYLOAD["shroud"]()


def key_panels(n):
    """The Atlas-Centaur model's four insulation panels: each hinged out from its foot, then free, turning and falling
    behind (the stack's thrust), a little apart from the others."""
    for k, pn in enumerate(craft_models.atlas_centaur_panels()):
        rest = pn.location.copy()
        out = Vector((rest.x, rest.y, 0.0)).normalized()
        for f in range(n + 1):
            u = max(0.0, f / FPS - A_PANELS - 0.04 * k)
            w = max(0.0, u - A_PANEL_SWING)
            pn.rotation_axis_angle[0] = A_PANEL_FREE * min(1.0, u / A_PANEL_SWING) ** 2 + math.radians(60 + 12 * k) * w
            pn.location = rest + out * (1.1 * w) + Vector((0, 0, -0.5 * 9.0 * w * w))
            pn.keyframe_insert("rotation_axis_angle", index=0, frame=f)
            pn.keyframe_insert("location", frame=f)


def build_ascent(variant, n, shot):
    fresh()
    sc = bpy.context.scene
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    if shot == "ground":
        launch_clip.VOLUME_RANGE = (25.0, 140.0)
        lc12.build(common.collection("lc12"))
        root = atlas.build(common.collection("atlas"), shroud_r=ascent_shroud())
        own_shroud()
        style_tests.look_clean()
        o = bpy.data.objects.get("lox-vent")
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
        cam = style_tests.camera(location=tuple(ascent_clip.GROUND_CAM), target=tuple(ascent_clip.path(0)), lens=400)
        cam.data.clip_end = 40000
        main, small = atlas_fx.flames(excol)
        if atlas.KIND == "titan":                 # (the core lights near the solids' burnout, not at liftoff)
            atlas_fx.key([main[0]], 0, 0.0)
            main = main[1:]
        for e in main:
            e.scale = (1.6, 1.6, 1.0)
        for f in range(n + 1):
            t = f / FPS
            at = ascent_clip.path(t)
            root.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(ascent_clip.pitch(t), 4, "Y")
            root.keyframe_insert("location", frame=f)
            root.keyframe_insert("rotation_euler", frame=f)
            lag = ascent_clip.path(max(0.0, t - 0.15)) + Vector((0, 0, 16))
            cam.rotation_euler = (lag - ascent_clip.GROUND_CAM).to_track_quat("-Z", "Y").to_euler()
            cam.keyframe_insert("rotation_euler", frame=f)
        ascent_clip.trail(excol, n)
        sc.render.use_motion_blur = True
        return
    launch_clip.VOLUME_RANGE = (1.0, 300.0)
    root = atlas.build(common.collection("atlas"), shroud_r=ascent_shroud())
    own_shroud()
    atlas.frost(0.0)
    space(8.0e4, (27.0, -70.0))
    cam = style_tests.camera(location=(-10.0, -52.0, 10.0), target=(6.0, 0, 3.0), lens=30)
    cam.data.clip_start, cam.data.clip_end = 0.5, 2.0e7       # (made after the Earth: earth.build's range missed it)
    rest = Matrix.Translation(-A_AXIS * 12.0) @ sputnik_ascent.upright(A_AXIS)
    root.matrix_world = rest
    bpy.context.view_layer.update()
    main, small = atlas_fx.flames(excol)
    sus, boost = main[0], main[1:]
    bst = bpy.data.objects["atlas-boosters"]
    bst.rotation_mode = "QUATERNION"
    staged = variant != "failure"
    tumble = Vector((0.3, 1.0, 0.2)).normalized()
    clear = A_CLEAR if atlas.MODEL else 0.0
    solids = [(s, side, s.matrix_basis.copy()) for s, side in craft_models.titan3e_solids()]   # (the Titan IIIE model's)
    for f in range(n + 1):
        t = f / FPS
        dead = variant == "failure" and t >= A_BREAK
        key_flame(sus, f, 0.0 if dead else 1.0 + 0.05 * math.sin(f * 2.9), 2.2)
        for e in small:
            key_flame(e, f, 0.0 if dead else 1.0, 2.0)
        kb = 1.0 if t < A_STAGE - 0.1 else max(0.0, (A_STAGE + 0.02 - t) / 0.12)
        for e in boost:
            key_flame(e, f, kb, 2.4)
        u = max(0.0, t - A_STAGE) if staged else 0.0
        w = max(0.0, u - clear)
        w = w * w / (w + 0.4) if atlas.MODEL else w            # (the model's: eased in once clear)
        bst.matrix_basis = Matrix.Translation((0, 0, -0.5 * 9.0 * u * u)) @ Quaternion(tumble, math.radians(14) * w).to_matrix().to_4x4()
        bst.keyframe_insert("location", frame=f)
        bst.keyframe_insert("rotation_quaternion", frame=f)
        for s, side, s0 in solids:                     # (its staging rockets: each solid out and aft, its nose tipping out)
            s.matrix_basis = Matrix.Translation((0, side * (1.2 * u + 0.4 * u * u), 0)) @ s0 \
                @ Matrix.Rotation(-side * math.radians(16) * u / (u + 1.0), 4, "X")
            s.keyframe_insert("location", frame=f)
            s.keyframe_insert("rotation_euler", frame=f)
        if variant == "glitch":
            ang = math.radians(7) * smooth((t - A_DRIFT) / 0.7) * (1 - smooth((t - 4.6) / 1.2))
            root.matrix_world = rest @ Matrix.Translation((0, 0, atlas.CG)) @ Matrix.Rotation(ang, 4, "X") @ Matrix.Translation((0, 0, -atlas.CG))
        else:
            root.matrix_world = rest
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
    space_fx.gas(pcol, "staging", rest @ Vector((0, 0, 2.0)), int(round(A_STAGE * FPS)), n, count=10, reach=4.0, size=0.9, opacity=0.35)
    if centaur_model() and staged:
        key_panels(n)
    if variant == "failure":
        meshes = [o for o in root.children_recursive if o.type == "MESH"]
        groups = {"boosters": [o for o in meshes if o.name.startswith("atlas-booster")],
                  "core": [o for o in meshes if o.name.startswith("atlas-core") or o.name.startswith("atlas-sustainer")
                           or o.name.startswith("atlas-vernier")],
                  "top": [o for o in meshes if o.name.startswith("atlas-agena") or o.name.startswith("atlas-shroud")
                          or o.name.startswith("atlas-adapter")]}
        space_fx.break_apart(groups, rest @ Vector((0, 0, 6.0)), int(round(A_BREAK * FPS)), n, excol, pcol, speed=(4.0, 9.0), flash=0.6)
    for f in range(n + 1):
        t = f / FPS
        u = smooth((t - A_CUT) / (D("ranger-ascent")["success"] - A_CUT))
        cam_keys(cam, f, Vector((-10.0, -52.0, 10.0)) + Vector((5.0, 4.0, 1.5)) * u, Vector((6.0, 0, 3.0)) + Vector((2.0, 0, 1.0)) * u)
    constant(cam, cam.data)
    sc.render.use_motion_blur = True


# --- deployment: the Agena off the Atlas, the shroud off ---------------------------------------------

DP_SHROUD = 1.0     # the shroud opens (the drawn clips' decoupler cue), in every variant
DP_CLEAR = 2.5      # the model's Agena, its engine 2.6 m down in the adapter: the Atlas backs straight off until 3 m apart
TC_OPEN = 1.1      # the Titan IIIE model's shroud halves: out to their release angle in this long
DP_THROW, DP_FREE = 1.6, 4.0    # the model's one-piece shroud: thrown straight ahead (m/s), clear of the Ranger after (m)
SEPARATE = {"success": 1.8, "glitch": 2.3, "failure": None}   # the stages part; the glitch late (its second
# decoupler cue); the failure never (user, 2026-11-29: failures may be anti-climactic, and a collision clipped).
# 1.8 s: 0.5 s before the failure's reveal (2.3 s), where the variants may part.


def deploy_sidecar(clip, v):
    """The drawn deployment sidecar, with the success's separation cue and the failure's own ending."""
    d = drawn(clip, v)
    cues = [c for c in d["cues"] if c["sound"] != "radio-collision"]
    if v == "success":
        cues.append(dict(at=SEPARATE["success"], sound="decoupler"))
    if v == "failure":
        cues.append(dict(at=SEPARATE["success"], sound="hold-click"))
        cues.append(dict(at=d["revealAt"] + 0.05, sound="radio-separation-failed"))
    return dict(d, cues=sorted(cues, key=lambda c: c["at"]))


def parted(variant, t):
    """Seconds since the stages parted (0 before, and always in the failure)."""
    sep = SEPARATE[variant]
    return 0.0 if sep is None else max(0.0, t - sep)


R_ROLL = math.pi    # the model on its mount: its dish (on the yoke's side) swings out toward the TPI's camera, the panels across


def stack(with_ranger=True, boosters=False):
    """The Atlas's core (or none) with the Agena and shroud, along +X, the adapter's top near the origin."""
    root = atlas.build(common.collection("atlas"), shroud_r=PAYLOAD["shroud_r"] if PAYLOAD else None)
    own_shroud()
    if with_ranger and PAYLOAD:
        PAYLOAD["build"](common.collection("ranger"), bpy.data.objects["atlas-payload"])
    elif with_ranger:
        r = ranger.build(common.collection("ranger"), bpy.data.objects["atlas-payload"])
        ranger.set_open(0.0, 0.0)
        if ranger.MODEL:
            r.rotation_euler.z = R_ROLL
    if not boosters:
        for o in list(bpy.data.objects):
            if o.name.startswith("atlas-boosters") or o.name.startswith("atlas-booster"):
                bpy.data.objects.remove(o, do_unlink=True)
    if centaur_model():                              # (the Centaur's insulation panels went in the ascent)
        for o in craft_models.atlas_centaur_panels():
            bpy.data.objects.remove(o, do_unlink=True)
    root.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Translation((0, 0, -atlas.ADAPTER[1]))
    bpy.context.view_layer.update()
    return root


def build_deploy(variant, n):
    fresh()
    launch_clip.VOLUME_RANGE = (0.3, 200.0)
    globe, air = space(1.8e5, (25.0, -50.0))
    biosat_return.earth_turn(globe, air, n, math.radians(0.065) * 6)
    root = stack()
    atlas.frost(0.0)
    cam = style_tests.camera(location=(1.0, -16.0, 3.0), target=(1.0, 0, 0.0), lens=30)
    cam.data.clip_start, cam.data.clip_end = 0.5, 2.0e7
    core = bpy.data.objects["atlas-core"]
    clear = DP_CLEAR if atlas.MODEL else 0.0
    ag = bpy.data.objects["atlas-agena"]
    a0 = unparent(ag)
    c0 = core.matrix_world.copy()
    model_halves = craft_models.fairing_halves()           # (the Atlas-Centaur model's own, over Surveyor)
    halves = [bpy.data.objects["atlas-shroud-a"], bpy.data.objects["atlas-shroud-b"]]
    pcol = common.collection("puffs")
    tumble = Vector((0.2, 1.0, 0.3)).normalized()
    for f in range(n + 1):
        t = f / FPS
        u = parted(variant, t)
        back = -0.5 * u - 0.15 * u * u                   # its retro rockets push the spent Atlas back
        w = max(0.0, u - clear)
        spin = math.radians(9) * (w * w / (w + 0.5) if atlas.MODEL else w)
        pivot = Vector((-10.0, 0, 0))                    # about its middle
        cm = Matrix.Translation((back, 0, 0)) @ Matrix.Translation(pivot) @ Quaternion(tumble, spin).to_matrix().to_4x4() \
            @ Matrix.Translation(-pivot) @ c0
        keyed(core, f, cm)
        keyed(ag, f, Matrix.Translation((0.35 * u, 0, 0)) @ a0)
    # the shroud's halves: hinged open and away, in every variant
    bpy.context.scene.frame_set(0)
    bpy.context.view_layer.update()
    for k, h in enumerate(halves):
        h0 = h.matrix_local.copy()
        when = DP_SHROUD
        side = 1 if k == 0 else -1
        h.rotation_mode = "QUATERNION"
        for f in range(n + 1):
            t = f / FPS
            u = max(0.0, t - when)
            lm = Matrix.Translation((side * (0.8 * u + 0.6 * u * u), 0, 0.3 * u)) @ Matrix.Translation((0, 0, atlas.SHROUD[0])) \
                @ Matrix.Rotation(side * math.radians(70) * min(1.0, u / 0.8) + side * math.radians(25) * u, 4, "Y") \
                @ Matrix.Translation((0, 0, -atlas.SHROUD[0])) @ h0
            h.matrix_basis = lm
            h.keyframe_insert("location", frame=f)
            h.keyframe_insert("rotation_quaternion", frame=f)
    for h in model_halves or []:                          # (hinged at their feet on +-X: open on the hinge, then away)
        hold = h.parent.matrix_local                       # (the holder, on the Agena)
        h0 = hold @ h.matrix_local
        mid = sum((Vector(b) for b in h.bound_box), Vector()) / 8
        side = 1 if (h0 @ mid).x > 0 else -1
        pin = Vector((side * 1.559, 0, h.get("pin_z", craft_models.AC_FAIRING + craft_models.AC_Z)))   # (a payload's own: its hinges)
        back = (hold @ h.matrix_parent_inverse).inverted()
        h.rotation_mode = "QUATERNION"
        for f in range(n + 1):
            u = max(0.0, f / FPS - DP_SHROUD)
            lm = Matrix.Translation((side * (0.8 * u + 0.6 * u * u), 0, 0.3 * u)) @ Matrix.Translation(pin) \
                @ Matrix.Rotation(side * math.radians(35) * min(1.0, u / 0.8) + side * math.radians(25) * u, 4, "Y") \
                @ Matrix.Translation(-pin) @ h0
            h.matrix_basis = back @ lm
            h.keyframe_insert("location", frame=f)
            h.keyframe_insert("rotation_quaternion", frame=f)
    for h in craft_models.titan3e_halves() or []:        # (the Titan IIIE model's: out on its hinge line to its release
        rel = math.radians(h["release_deg"])              # angle, then free, turning on, away from the axis)
        loc0 = h.location.copy()
        out = Vector((loc0.x, loc0.y, 0.0)).normalized()
        for f in range(n + 1):
            u = max(0.0, f / FPS - DP_SHROUD)
            w = max(0.0, u - TC_OPEN)
            h.rotation_axis_angle[0] = rel * min(1.0, u / TC_OPEN) ** 2 + math.radians(18) * w
            h.location = loc0 + out * (1.0 * w + 0.5 * w * w)
            h.keyframe_insert("rotation_axis_angle", index=0, frame=f)
            h.keyframe_insert("location", frame=f)
    sh = bpy.data.objects.get("atlas-shroud-model")
    if sh is not None:                                    # (the model's one piece: straight ahead, then drifting, turning)
        s0 = sh.matrix_basis.copy()
        mid = s0 @ Vector((0, 0, 1.6))
        axis = Vector((0.2, 1.0, 0.3)).normalized()
        sh.rotation_mode = "QUATERNION"
        for f in range(n + 1):
            u = max(0.0, f / FPS - DP_SHROUD)
            w = max(0.0, u - DP_FREE / DP_THROW)
            ang = math.radians(25) * w * w / (w + 0.6)
            drift = Vector((-0.25 * w, 0.15 * w, DP_THROW * u))      # (its frame's -X: up in the shot's)
            sh.matrix_basis = Matrix.Translation(drift) @ Matrix.Translation(mid) @ Matrix.Rotation(ang, 4, axis) \
                @ Matrix.Translation(-mid) @ s0
            sh.keyframe_insert("location", frame=f)
            sh.keyframe_insert("rotation_quaternion", frame=f)
    sep_at = (Matrix.Rotation(math.radians(90), 4, "Y") @ Vector((0, 0, 0)))
    sep = SEPARATE[variant]
    space_fx.gas(pcol, "sep", sep_at, int(round((sep if sep is not None else SEPARATE["success"]) * FPS)), n,
                 count=10 if sep is not None else 4, reach=1.6 if sep is not None else 0.6, size=0.35)   # (the failure: the
    # bolts fire, a wisp, and nothing parts)
    for f in range(n + 1):
        t = f / FPS
        u = smooth((t - 0.5) / 5.0)
        cam_keys(cam, f, Vector((1.0, -16.0, 3.0)).lerp(Vector((5.0, -19.0, 4.5)), u), Vector((1.0, 0, 0.0)).lerp(Vector((4.0, 0, 0.2)), u))
    blur()


# --- TPI: the Agena's second burn, the Ranger let go ---------------------------------------------------

TP_FIRE, TP_SHORT, TP_END, TP_LET, TP_OPEN = 1.5, 2.9, 3.8, 4.4, 4.9     # the burn from 0.5 s before the first reveal (2.0 s)
TP_PANELS = 2.0     # the model's panels: unfolding over 2 s
TP_DISH = (6.4, 1.8)  # then the dish swings out (its rim sweeps 1.2 m aft of the base: 2.4 m clear of the Agena by then)
TP_CAM = Vector((3.8, -7.2, 2.4))   # the model's: the camera closes in to here off the Ranger as it unfolds (ahead: the cells show)


def build_tpi(variant, n):
    fresh()
    launch_clip.VOLUME_RANGE = (0.3, 200.0)
    globe, air = space(1.9e5, (10.0, -20.0))
    biosat_return.earth_turn(globe, air, n, math.radians(0.065) * 6)
    root = stack()
    for o in list(bpy.data.objects):
        if (o.name.startswith("atlas-core") or o.name.startswith("atlas-sustainer") or o.name.startswith("atlas-vernier")
                or o.name.startswith("atlas-adapter") or o.name.startswith("atlas-shroud")) and o.type == "MESH":
            bpy.data.objects.remove(o, do_unlink=True)
    cam = style_tests.camera(location=(0.5, -14.0, 3.0), target=(4.5, 0, 0.0), lens=30)
    cam.data.clip_start, cam.data.clip_end = 0.5, 2.0e7
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    ch = bpy.data.objects["atlas-agena-chamber"]
    e = common.empty("agena-exit", excol, ch, (0, 0, 0))
    exhaust.flame(e, excol, nozzle_r=0.42, length=5.0, name="agena-flame")
    e2 = None
    ch2 = bpy.data.objects.get("atlas-agena-chamber2")
    if ch2 is not None:                              # a Centaur's two RL10s, side by side (the Atlas's and the Titan IIIE's:
        e2 = common.empty("agena-exit2", excol, ch2, (0, 0, 0))   # Viking's burned on one flame, user, 2026-12-07)
        exhaust.flame(e2, excol, nozzle_r=0.42, length=5.0, name="agena-flame2")
    fired = variant != "failure"
    end = TP_SHORT if variant == "glitch" else TP_END
    r0 = root.matrix_world.copy()
    bpy.context.view_layer.update()
    base = (globe.matrix_world.copy(), air.matrix_world.copy())
    for f in range(n + 1):
        t = f / FPS
        on = fired and TP_FIRE <= t < end
        key_flame(e, f, (min(1.0, (t - TP_FIRE) / 0.1) * (1 + 0.05 * math.sin(f * 3.3))) if on else 0.0, 1.8)
        if e2 is not None:
            key_flame(e2, f, (min(1.0, (t - TP_FIRE) / 0.1) * (1 + 0.05 * math.sin(f * 3.1 + 1.0))) if on else 0.0, 1.8)
        b = max(0.0, min(t, end) - TP_FIRE) if fired else 0.0
        push = 0.5 * 2.5 * b * b + (2.5 * (end - TP_FIRE) * max(0.0, t - end) if fired and t > end else 0.0)
        keyed(root, f, Matrix.Translation((push * 0.3, 0, 0)) @ r0)
        earth.key_moved(globe, air, Vector((0, 0, -1.6e4 * b * b)), f, base)
    rg = bpy.data.objects[PAYLOAD["root"] if PAYLOAD else "ranger"]
    if variant != "failure":
        # let go after the burn: springs push it ahead of the Agena, which coasts on at the burn's speed
        sc = bpy.context.scene
        sc.frame_set(0)
        rel = r0.inverted() @ unparent(rg)
        v_stack = 0.3 * 2.5 * (end - TP_FIRE)
        fl = int(round(TP_LET * FPS))
        let_m = None
        for f in range(n + 1):
            t = f / FPS
            sc.frame_set(f)
            if f < fl:
                m = root.matrix_world @ rel
                let_m = m
            else:
                m = Matrix.Translation(((v_stack + 1.2) * (t - (fl - 1) / FPS), 0, 0)) @ let_m
            keyed(rg, f, m)
        for p in ([] if PAYLOAD or ranger.MODEL else ranger.panels()):
            for f in range(n + 1):
                p.rotation_euler.y = ranger.OPEN * smooth((f / FPS - TP_OPEN) / 1.2)
                p.keyframe_insert("rotation_euler", frame=f)
        if ranger.MODEL and not PAYLOAD:
            for f in range(n + 1):
                t = f / FPS
                ranger.key(f, panels=smooth((t - TP_OPEN) / TP_PANELS), dish=smooth((t - TP_DISH[0]) / TP_DISH[1]))
        if PAYLOAD:
            for f in range(n + 1):
                PAYLOAD["key_open"](f, smooth((f / FPS - TP_OPEN) / PAYLOAD.get("open_s", 1.2)))
        space_fx.gas(pcol, "let", let_m.translation, fl, n, count=6, reach=0.6, size=0.12)
    x0 = r0.translation.x
    close = ranger.MODEL and not PAYLOAD and variant != "failure"
    follow = bool(PAYLOAD and PAYLOAD.get("tpi_d")) and variant != "failure"   # (a longer TPI: the probe pulls well ahead,
    gap0 = None                                                                #  the camera keeps between the two)
    if follow:
        bpy.context.scene.frame_set(int(round(TP_LET * FPS)))
        gap0 = rg.matrix_world.translation.x - root.matrix_world.translation.x
    for f in range(n + 1):
        bpy.context.scene.frame_set(f)
        dx = root.matrix_world.translation.x - x0
        if follow:
            dx += 0.5 * max(0.0, rg.matrix_world.translation.x - root.matrix_world.translation.x - gap0)
        loc, aim = Vector((0.5 + dx * 0.9, -14.0, 3.0)), Vector((4.5 + dx * 0.95 + 1.5 * smooth((f / FPS - TP_LET) / 1.5), 0, 0.0))
        if close:
            k = smooth((f / FPS - TP_LET - 0.3) / 3.0)
            at = rg.matrix_world.translation + Vector((0.6, 0, 0))
            loc, aim = loc.lerp(at + TP_CAM, k), aim.lerp(at, k)
        cam_keys(cam, f, loc, aim)
    blur()


# --- the coast out, the approach, the impact ------------------------------------------------------------

JETS = 3.033
FORK = 2.9


SHIP = None      # another probe for the coast, approach and impact: a function (col) -> its root, deployed, +Z forward
PAYLOAD = None   # another probe on the Agena (deployment, TPI): dict(build=(col, parent) -> root, folded; root=its name;
                 # key_open=(f, u) unfolding it after it's let go; shroud_r=the shroud's radius, or None;
                 # shroud=() -> None, optional: swaps in its own shroud as `atlas-shroud-model`;
                 # open_s, optional: the seconds its unfolding takes in the TPI (1.2); tpi_d, optional: the TPI's
                 # durations by variant, longer than drawn to give that room (surveyor_space.main reads it))
VIEW = 1.0       # the coast's, approach's and impact dive's camera distance, for a probe smaller or bigger than Ranger (3 m)


def framed(loc, aim):
    """A camera `VIEW` times as far from the craft, looking the same way (the Earth or Moon behind framed alike)."""
    near = Vector(loc) * VIEW
    return near, near + (Vector(aim) - Vector(loc))


SPIN = 0.0          # a spin-stabilized probe's turns a second about its own axis in the coast and approach (0: Ranger's slow roll);
#                     set by its mission to the rate its other clips show (user, 2026-12-07: the spin mustn't come and go)


def spun(t):
    """The probe's own turn at `t` (about its axis, its Z), at SPIN."""
    return Matrix.Rotation(2 * math.pi * SPIN * t, 4, "Z")


def lone_ranger(col, along=Vector((1, 0, 0)), roll=0.0):
    if SHIP is not None:
        r = SHIP(col)
    else:
        r = ranger.build(col)
        ranger.set_open(1.0, 1.0)
    r.matrix_world = Vector((0, 0, 1)).rotation_difference(along).to_matrix().to_4x4() @ Matrix.Rotation(roll, 4, "Z")
    bpy.context.view_layer.update()
    return r


def attitude(variant, t, kind):
    """Off its line after FORK: brought back by the jets (glitch), or not (failure)."""
    if variant == "success" or t < FORK:
        return 0.0
    ang = math.radians(20) * smooth((t - FORK) / 0.8)
    if variant == "glitch":
        ang *= 1 - smooth((t - JETS - 0.3) / 1.0)
    return ang


CO_GAMMA = (0.4, 2.2)       # the model's gamma-ray boom: from, over (s); the same in every variant (they part at FORK)
AP_OMNI, AP_ALT = (0.4, 1.6), (1.2, 1.4)   # the model's omni antenna swung aside, then its radar altimeter out
AP_CAM = (Vector((-4.0, 7.5, 2.5)), Vector((1.2, 0.0, 0.3)))   # the model's: behind it on the sunlit side first (it rolled
AP_DRIFT = Vector((0.1, -0.12, 0.0))      # half a turn: the omni and altimeter there), drifting (m/s) while they unfold,
AP_ROUND = (2.6, 2.3)                     # then round to the drawn view by FORK (AP_HOLD + 2.9 s)


def build_coast(variant, n):
    fresh()
    launch_clip.VOLUME_RANGE = (0.3, 200.0)
    c0, a0 = framed((3.0, -5.0, 9.0), (0.6, 0.3, -3.0))
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=30)
    globe, air = space(1.4e7, (5.0, -60.0))
    cam.data.clip_start, cam.data.clip_end = 0.3, 1.0e5
    rg = lone_ranger(common.collection("ranger"))
    r0 = rg.matrix_world.copy()
    pcol = common.collection("puffs")
    if ranger.MODEL and SHIP is None:                     # (the model's gamma-ray boom telescopes out; the omni, altimeter stowed)
        craft_models.ranger_set("ranger", omni=0.0, altimeter=0.0)
        for f in range(n + 1):
            ranger.key(f, gamma=smooth((f / FPS - CO_GAMMA[0]) / CO_GAMMA[1]))
    for f in range(n + 1):
        t = f / FPS
        a = attitude(variant, t, "coast")
        turn = (r0 @ spun(t)) if SPIN else (Matrix.Rotation(math.radians(3) * t, 4, "X") @ r0)
        keyed(rg, f, Matrix.Rotation(a, 4, Vector((0.3, 0.4, 1.0)).normalized()) @ turn)
    if variant != "success":
        vostok_flight.jets(pcol, "jet", Vector((1.0, 0.8, 0.4)) * VIEW, int(round(JETS * FPS)), n, Vector((0, 1, 0)), 41)
    bpy.context.view_layer.update()
    base = (globe.matrix_world.copy(), air.matrix_world.copy())
    for f in range(n + 1):
        earth.key_moved(globe, air, base[0].translation * (0.04 * f / FPS), f, base)
        t = f / FPS
        cam_keys(cam, f, c0 + Vector((0.04, -0.05, 0.03)) * VIEW * t, a0)
    blur()


def build_approach(variant, n):
    """Behind the Ranger, the Moon ahead growing (drawn at a twentieth of its distance and size)."""
    fresh()
    launch_clip.VOLUME_RANGE = (0.3, 200.0)
    black_space(sun_elev=15, sun_rot=300)
    c0, a0 = framed((-12.0, -5.0, 2.5), (10.0, 0.0, 0.0))
    cam = style_tests.camera(location=tuple(c0), target=tuple(a0), lens=35)
    cam.data.clip_start, cam.data.clip_end = 0.3, 5.0e6
    dist0, dist1 = 2.2e7 * MOON_SCALE, 1.2e7 * MOON_SCALE
    m = moon.build(common.collection("moona"), Vector((dist0, 0, 0)), Vector((-1, 0, 0)), turn=-10.0)
    m.scale = (MOON_SCALE,) * 3
    bpy.context.view_layer.update()
    base = m.matrix_world.copy()
    rg = lone_ranger(common.collection("ranger"), roll=math.pi if ranger.MODEL and SHIP is None else 0.0)
    r0 = rg.matrix_world.copy()
    pcol = common.collection("puffs")
    h = hold("approach")                                  # (the drawn timeline starts here)
    if ranger.MODEL and SHIP is None:
        for f in range(n + 1):
            t = f / FPS
            ranger.key(f, omni=smooth((t - AP_OMNI[0]) / AP_OMNI[1]), altimeter=smooth((t - AP_ALT[0]) / AP_ALT[1]))
    for f in range(n + 1):
        t = f / FPS - h
        d = dist0 + (dist1 - dist0) * (t / 6.0)
        slide = Vector((0, 0, 0))
        if variant == "failure" and t > FORK:
            slide = Vector((0, d * 0.25 * smooth((t - FORK) / 2.5), d * 0.06 * smooth((t - FORK) / 2.5)))
        if variant == "glitch" and t > FORK:
            slide = Vector((0, d * 0.08 * smooth((t - FORK) / 0.6) * (1 - smooth((t - JETS - 0.3) / 1.0)), 0))
        m.matrix_world = Matrix.Translation(Vector((d, 0, 0)) - base.translation + slide) @ base
        m.keyframe_insert("location", frame=f)
        a = attitude(variant, t, "approach")
        keyed(rg, f, Matrix.Rotation(a * 0.5, 4, "Z") @ r0 @ spun(t))
    if variant != "success":
        vostok_flight.jets(pcol, "jet", Vector((1.5, 0.8, 0.3)) * VIEW, int(round((JETS + h) * FPS)), n, Vector((0, 1, 0)), 43)
    for f in range(n + 1):
        t = f / FPS
        loc, aim = c0 + Vector((0.1, 0.05, 0.0)) * VIEW * (t - h), a0
        if ranger.MODEL and SHIP is None:
            k = smooth((t - AP_ROUND[0]) / AP_ROUND[1])
            loc, aim = (AP_CAM[0] + AP_DRIFT * t).lerp(loc, k), AP_CAM[1].lerp(aim, k)
        cam_keys(cam, f, loc, aim)
    blur()


IMPACT = 4.033
DIVE = Vector((0.0, math.cos(math.radians(60)), -math.sin(math.radians(60))))
SPEED = 1500.0


MISS_CUT = 1.7     # the failure cuts from the shared dive to the miss here (0.5 s before the success's reveal, 2.2 s)


def build_impact(variant, n, shot="dive"):
    fresh()
    sc = bpy.context.scene
    launch_clip.VOLUME_RANGE = (1.0, 2000.0)
    if shot == "miss":
        return build_miss(n)
    if variant == "failure":
        variant = "success"                  # its dive shot is the success's, cut before anything differs
    black_space(sun_elev=22, sun_rot=120)
    ground = lunar_ground.build(common.collection("ground"))
    h0 = lunar_ground.height(0.0, 0.0)
    hit = Vector((0.0, 0.0, h0))
    cam = style_tests.camera(location=(0, -800, 2000), target=(0, 0, 0), lens=32)
    cam.data.clip_start, cam.data.clip_end = 0.5, 2.0e5
    rg = lone_ranger(common.collection("ranger"), along=DIVE)
    r0 = rg.matrix_world.copy()
    pcol = common.collection("puffs")
    fi = int(round(IMPACT * FPS))
    bend = Vector((0.0, 0.0, 0.0))
    shown = [c for c in rg.children_recursive if not c.hide_render]     # (what's hidden from the start stays hidden)
    for f in range(n + 1):
        t = f / FPS
        s = SPEED * (IMPACT - t)                                    # metres to go
        at = hit - DIVE * s
        if variant == "glitch":                # a sideways drift from the shared opening on, taken out by the last correction
            at += Vector((25.0, 0, 0)) * smooth((t - MISS_CUT) / 0.8) * (1 - smooth((t - JETS) / 0.7))
        keyed(rg, f, Matrix.Translation(at) @ r0)
        rg.hide_render = f >= fi
        rg.keyframe_insert("hide_render", frame=f)
        for c in shown:
            c.hide_render = f >= fi
            c.keyframe_insert("hide_render", frame=f)
        # the camera: 30 m behind (VIEW times that for another probe), then braking (3 to 4 s) to watch from about 800 m
        # back along the path
        u = min(max(t - 3.0, 0.0), 1.0)
        cam_s = (SPEED * t - 30.0 * VIEW) if t < 3.0 else SPEED * 3.0 - 30.0 * VIEW + SPEED * (u - u * u / 2.0)
        back = SPEED * IMPACT - cam_s - s
        cpos = hit - DIVE * (s + back) + Vector((0, 0, 6.0)) * VIEW + Vector((-8.0, 0, 0)) * VIEW
        aim = at if t < IMPACT else hit
        cam.location = cpos
        cam.rotation_euler = (aim - cpos).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    if variant == "glitch":
        vostok_flight.jets(pcol, "jet", hit - DIVE * SPEED * (IMPACT - JETS) + Vector((1.5, 0, 0)), int(round(JETS * FPS)), n,
                           Vector((1, 0, 0)), 47)
    # the impact: a flash, then a fan of dust thrown out on straight lines and falling back (no air)
    flash = puffs.material("puff-flash", density=4.0, white=(1.0, 0.95, 0.85), dark=(0.6, 0.55, 0.5), heat=12.0, heat_color=(1.0, 0.9, 0.7))
    dust = puffs.material("puff-dust", density=1.4, white=(0.1, 0.095, 0.09), dark=(0.05, 0.048, 0.045), noise_scale=2.0)
    rnd = random.Random(11)
    for j in range(10):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.2, 1.0))).normalized()
        puffs.emit(pcol, flash, f"flash-{j}", fi, range(fi, n + 1),
                   lambda age, d=d: hit + d * (40.0 * (1 - math.exp(-age / 0.08))),
                   lambda age: 6.0 + 30.0 * math.sqrt(min(age, 0.4) / 0.4),
                   lambda age: max(0.0, 1.0 - age / 0.45), None, lambda age: max(0.0, 1.0 - age / 0.3))
    for j in range(160):                     # the ejecta: a thin cone curtain of fine grains, falling back on straight paths
        a = rnd.uniform(0, 2 * math.pi)
        el = math.radians(rnd.uniform(35, 60))
        v = rnd.uniform(25.0, 110.0)
        d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
        puffs.emit(pcol, dust, f"dust-{j}", fi, range(fi, n + 1),
                   lambda age, d=d, v=v: hit + d * v * age + Vector((0, 0, -0.81 * age * age)),
                   lambda age, v=v: 1.5 + 0.08 * v * age,
                   lambda age: min(1.0, age / 0.05) * max(0.0, 0.4 * (1 - age / 2.2)))
    light = bpy.data.lights.new("impact-light", "POINT")
    light.color = (1.0, 0.92, 0.8)
    lo = bpy.data.objects.new("impact-light", light)
    common.collection("puffs", clear=False).objects.link(lo)
    lo.location = hit + Vector((0, 0, 30.0))
    for f in range(n + 1):
        u = (f - fi) / FPS
        light.energy = 0.0 if u < 0 else 6.0e7 * math.exp(-u / 0.1)
        light.keyframe_insert("energy", frame=f)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.3


def build_miss(n):
    """Ranger 3: the Moon slides past, too far off to hit."""
    black_space(sun_elev=15, sun_rot=300)
    cam = style_tests.camera(location=(-8.0, -4.0, 1.5), target=(10.0, 1.0, 0.0), lens=35)
    cam.data.clip_start, cam.data.clip_end = 0.3, 5.0e6
    dist = 4.0e6 * MOON_SCALE
    m = moon.build(common.collection("moonm"), Vector((dist, 0, 0)), Vector((-1, 0, 0)), turn=-10.0)
    m.scale = (MOON_SCALE,) * 3
    bpy.context.view_layer.update()
    base = m.matrix_world.copy()
    rg = lone_ranger(common.collection("ranger"))
    r0 = rg.matrix_world.copy()
    for f in range(n + 1):
        t = f / FPS
        side = dist * 0.9 * smooth((t - 1.0) / 4.5)
        m.matrix_world = Matrix.Translation((-dist * 0.3 * (t / 6.0), side, 0.0)) @ base
        m.keyframe_insert("location", frame=f)
        keyed(rg, f, r0)
        cam_keys(cam, f, Vector((-8.0, -4.0, 1.5)) + Vector((0.08, 0.03, 0.0)) * t, Vector((10.0, 1.0, 0.0)))
    blur()


# --- entry ---------------------------------------------------------------------------------------

CLIPS_OF = {"ascent": "ranger-ascent", "deploy": "ranger-deployment", "tpi": "ranger-tpi", "coast": "ranger-trans-lunar-coast",
            "approach": "ranger-lunar-approach", "impact": "ranger-lunar-impact"}
BUILD = {"deploy": build_deploy, "tpi": build_tpi, "coast": build_coast, "approach": build_approach, "impact": build_impact}


def shots_of(which, variant):
    if which == "ascent":
        return [("ground", 0), ("high", int(round(A_CUT * FPS)))]
    if which == "impact":
        return [("dive", 0)] + ([("miss", int(round(MISS_CUT * FPS)))] if variant == "failure" else [])
    return [("one", 0)]


def write_sidecars():
    CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = CLIPS / f"{clip}-{v}.json"
            d = deploy_sidecar(clip, v) if which == "deploy" else dict(drawn(clip, v), duration=durations(which)[v])
            if hold(which):                                 # (the drawn timeline later by the added start)
                d["revealAt"] = round(d["revealAt"] + hold(which), 3)
                d["cues"] = [dict(c, at=round(c["at"] + hold(which), 3)) for c in d["cues"]]
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    clip = CLIPS_OF[which]
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(durations(which)[variant] * FPS))
    shots = shots_of(which, variant)

    def build(shot):
        sc.frame_start, sc.frame_end = 0, n
        if which == "ascent":
            build_ascent(variant, n, shot)
        elif which == "impact":
            build_impact(variant, n, shot)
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
