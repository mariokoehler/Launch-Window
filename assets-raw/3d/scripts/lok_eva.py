"""The LOK's lone spacewalk (`soyuz-lok-eva-out`, `-eva-rail`, `-eva-photo`; shots/soyuz.md): the crossing to the LK
rehearsed. voskhod_eva.py's figure and builders with the LOK in the Voskhod's place, the hatch on the orbital module's side
(no airlock), and the walk along the handrail its own:
- **out:** voskhod_eva.py's (up out of the hatch, away on the tether to where it floats; glitch: a tumble, 2.4, steadied
  at 3.0; failure: the visor fogs, 3.0, hauled back in);
- **along the rail:** in along the tether to the hatch (to 1.0 s), hand over hand along the rail to its end by the probe,
  where the LK would be (2.4), a moment there, back (3.0 to 4.2), and out to float again; glitch: its hand slips at 1.9 and
  it drifts off, turning, a puff of its gun brings it back (2.5) and it goes on, late; failure: the same slip, its visor fogs
  (2.5), and it is hauled in through the hatch;
- **the photo:** voskhod_eva.py's filming, the arm's beats after this clip's fork (1.2 s).

    blender -b --python assets-raw/3d/scripts/loke_<out|rail|photo>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/lok_eva.py -- --sidecars
"""
import json
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import astronaut  # noqa: E402
import common  # noqa: E402
import launch_clip  # noqa: E402
import ranger_space as rs  # noqa: E402
import soyuz  # noqa: E402
import space_fx  # noqa: E402
import voskhod_eva as ve  # noqa: E402
import vostok_flight as vf  # noqa: E402

FPS = 30
smooth = launch_clip.smooth
CRAFT = os.environ.get("LW_EVA_CRAFT", "lok")             # "lk700": the LK-700's spacewalk (lk7e_*.py), from its return stage
if CRAFT == "apollo":                                       # (Apollo's crews in apollo_moon's CREW_SUIT: voskhod_eva builds them)
    astronaut.DEFAULT_SUIT = os.environ.get("LW_APOLLO_SUIT", "a7l") or "stick"   # (no such suit: the stick figure)
PREFIX = {"lok": "soyuz-lok", "lk700": "lk-700", "apollo": "apollo", "ok": "soyuz"}[CRAFT]   # "ok": the 7K-OK's (oke_*.py)   # "apollo": the CSM's (ae_*.py)
CLIPS = {"out": f"{PREFIX}-eva-out", "rail": f"{PREFIX}-eva-rail", "photo": f"{PREFIX}-eva-photo"}
RAIL = {}


def scene(n):
    """The LOK along +X (its nose forward), the hatch on its orbital module's side; returns (mouth, axis, side)."""
    vf.fresh()
    launch_clip.VOLUME_RANGE = (0.3, 150.0)
    globe, air = vf.space(1.6e5, (10.0, 70.0))
    vf.earth_turn(globe, air, n, math.radians(0.065) * 6)
    if CRAFT == "apollo":                                    # the command module's side hatch; the rail aft along the service
        import apollo_space                                  # module (the deep-space spacewalks' route to its bay)
        import saturn5
        root = apollo_space.csm(common.collection("vostok"))
        root.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y")
        bpy.context.view_layer.update()
        mw = root.matrix_world
        zc = saturn5.CM[0] - saturn5.SM[0]                   # the command module's base above the root
        mouth = (mw @ Vector((0.0, -1.55, zc + 0.9))).to_3d()
        axis = (mw.to_3x3() @ Vector((0, -1, 0))).normalized()
        side = Vector((1, 0, 0)).cross(axis).normalized()
        RAIL["path"] = [(mw @ Vector((0.0, -2.1, zc + 0.6 - (zc - 0.4) * i / 12))).to_3d() for i in range(13)]
        return mouth, axis, side
    if CRAFT == "lk700":                                     # a hatch on the return stage's side, the rail up to the capsule
        import lk700
        root = lk700.build(common.collection("vostok"), name="lk7")
        root.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y")
        bpy.context.view_layer.update()
        mw = root.matrix_world
        mouth = (mw @ Vector((0.0, -1.5, 6.4))).to_3d()
        axis = (mw.to_3x3() @ Vector((0, -1, 0))).normalized()
        side = Vector((1, 0, 0)).cross(axis).normalized()
        RAIL["path"] = [(mw @ Vector((0.0, -1.55, 6.2 + 2.6 * i / 12))).to_3d() for i in range(13)]
        hp = bpy.data.objects.get("lk7-hatchpt")
        if hp is not None:                                   # the user's model: out of its service hatch, up to the cone
            import craft_models as cm
            cm.lk700_hatch("lk7", 1.0)
            bpy.context.view_layer.update()
            mouth = hp.matrix_world.translation.copy()
            z0 = (root.matrix_world.inverted() @ mouth).z
            zs = [z0 + 0.3 + 2.2 * i / 12 for i in range(13)]
            RAIL["path"] = [(mw @ Vector((0.0, -(cm.lk700_cone_r(z + cm.LK7M_LS) + 0.2), z))).to_3d() for z in zs]
        return mouth, axis, side
    root, dm, sm, om = soyuz.build(common.collection("vostok"), "ok" if CRAFT == "ok" else "lok")
    root.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y")
    bpy.context.view_layer.update()
    mw = om.matrix_world
    centre = (mw @ Vector((0, 0, 1.05))).to_3d()
    mouth = (mw @ Vector((-0.2, -1.1, 0.75))).to_3d()
    hp = bpy.data.objects.get("soyuz-om-hatchpt")
    if hp is not None:                                       # the 7K-OK's model: its hatch open, out through its opening
        import craft_models
        craft_models.soyuz7k_hatch("soyuz", 1.0)
        mouth = hp.matrix_world.translation.copy()
        centre = (mw @ Vector((0, 0, hp.location.z))).to_3d()
    axis = (mouth - centre).normalized()
    side = Vector((1, 0, 0)).cross(axis).normalized()
    RAIL["path"] = [(mw @ Vector((1.25 * math.cos(th), 0.0, 1.05 + 1.25 * math.sin(th)))).to_3d()
                    for th in (math.radians(-60 + 120 * i / 12) for i in range(13))]
    return mouth, axis, side


ve.scene = scene
ve.key_lid = lambda f, u: None                               # (a hatch with no lid drawn: it opens inward)
ve.FILM_UP.update({"glitch": [(0.9, 1.25), (2.0, 2.7)], "failure": [(0.9, 1.25), (2.0, 2.2)]})   # (the slip at 1.25: the fork 1.2)


def rail_at(u):
    """A point along the rail (0 at the hatch's end, 1 by the probe), a little off it."""
    pts = RAIL["path"]
    x = max(0.0, min(1.0, u)) * (len(pts) - 1)
    i = min(int(x), len(pts) - 2)
    return pts[i].lerp(pts[i + 1], x - i)


def build_rail(variant, n):
    mouth, axis, side = scene(n)
    ecol = common.collection("eva")
    w = astronaut.build(ecol, suit=astronaut.DEFAULT_SUIT or astronaut.SOVIET_EVA_SUIT)
    fg = ve.fog(ecol, w)
    tt = ve.tether(common.collection("tether"))
    pcol = common.collection("puffs")
    float_pt = ve.float_at(mouth, axis, side)
    for f in range(n + 1):
        t = f / FPS
        if t < 1.0:
            at = float_pt.lerp(rail_at(0.0) + axis * 0.6, smooth(t / 1.0))
        else:
            u = smooth((t - 1.0) / 1.4) - smooth((t - 3.0) / 1.2)
            at = rail_at(u) + axis * 0.6 + Vector((0, 0, 0.05 * math.sin(t * 9)))
            if t > 4.2:
                at = at.lerp(float_pt, smooth((t - 4.2) / 1.2))
        tumble = 0.0
        hidden = False
        if variant != "success" and t > 1.9:
            u_slip = smooth((1.9 - 1.0) / 1.4)
            slip_at = rail_at(u_slip) + axis * 0.6
            drift = axis * 1.2 * smooth((t - 1.9) / 0.6) + side * 0.4 * smooth((t - 1.9) / 0.6)
            tumble = math.radians(90) * smooth((t - 1.9) / 0.6)
            if variant == "glitch":
                back = smooth((t - 2.5) / 0.6)
                at = slip_at + drift * (1 - back)
                tumble *= 1 - back
                if t > 3.1:                                       # on, late: along to the probe end and back out
                    v = smooth((t - 3.1) / 1.2) - smooth((t - 4.6) / 0.9)
                    at = rail_at(u_slip + (1 - u_slip) * v) + axis * 0.6
            else:
                h = smooth((t - 2.7) / 1.4)
                at = (slip_at + drift).lerp(mouth - axis * 1.0, h)
                tumble *= 1 - h
                hidden = t > 4.1
        m3 = Matrix.Rotation(tumble, 4, side) @ ve.body_frame(axis, side, 0.0)
        ve.key_walker(w, f, at, m3, hidden)
        astronaut.pose("eva", f, t, "climb", toward="float", mix=smooth((t - 4.0) / 0.6))
        ve.key_line(tt, f, mouth, ve.waist(at, m3), hidden)
        fg.hide_render = not (variant == "failure" and t >= 2.5) or hidden
        fg.keyframe_insert("hide_render", frame=f)
    if variant == "glitch":
        space_fx.gas(pcol, "gun", rail_at(smooth(0.9 / 1.4)) + axis * 1.4, int(round(2.5 * FPS)), n, count=4, reach=0.6, size=0.1)
    ve.camera_on(mouth, axis, side, n, back=10.0)


def build_hatch(variant, n, kind):
    """The 7K-OK's short hatch clips (`kind`): "standup" (up through the open hatch to the waist, a look round; glitch: the
    hatch stiff, up late at 1.6 s; failure: it can't get up), "egress" (out of the hatch onto the hull, the line clipped;
    the same glitch and failure), "standing" (out and standing on the hull by the rail by 1.2 s; glitch: a foot slips, 1.6 s,
    caught; failure: back in), "ingress" (from the hull in through the other ship's hatch by 2.1 s; glitch: the suit snags at
    the rim, in at 3.0; failure: it can't get in, waiting outside)."""
    mouth, axis, side = scene(n)
    ecol = common.collection("eva")
    w = astronaut.build(ecol, suit=astronaut.DEFAULT_SUIT or astronaut.SOVIET_EVA_SUIT)
    tt = ve.tether(common.collection("tether"))
    inside, waist, hull = mouth - axis * 1.0, mouth + axis * 0.35, mouth + axis * 0.9 + side * 0.9
    for f in range(n + 1):
        t = f / FPS
        lean = 0.0
        if kind in ("standup", "egress"):                   # (alike to the fork, 0.5 s: then stuck, or held back)
            up = lambda x: smooth((x - 0.3) / 0.7)
            u = up(t)
            out_at = 1.2
            if variant == "glitch" and t > 0.55:               # the hatch stiff: held, then up at 1.3 s
                u = up(0.55) + (1 - up(0.55)) * smooth((t - 1.3) / 0.7)
                out_at = 2.2
            if variant == "failure" and t > 0.55:              # it can't get up: back down
                u = up(0.55) * (1 - smooth((t - 1.0) / 0.8))
            at = inside.lerp(waist, u)
            if kind == "egress" and variant != "failure":
                at = at.lerp(hull, smooth((t - out_at) / 1.0))
        elif kind == "standing":
            u = smooth((t - 0.2) / 0.9)
            at = inside.lerp(waist, u).lerp(hull, smooth((t - 0.7) / 0.6))
            if variant == "glitch" and t > 1.6:
                lean = math.radians(50) * smooth((t - 1.6) / 0.3) * (1 - smooth((t - 2.2) / 0.6))
                at = at + axis * 0.5 * smooth((t - 1.6) / 0.3) * (1 - smooth((t - 2.2) / 0.6))
            if variant == "failure" and t > 1.6:
                at = at.lerp(inside, smooth((t - 1.6) / 1.4))
        else:                                                # ingress: from the hull in through the hatch
            path = lambda x: hull.lerp(waist, smooth(x / 1.1)).lerp(inside, smooth((x - 1.2) / 0.9))   # in by 2.1 s
            at = path(t)
            if variant == "glitch" and t > 1.6:                # the suit snags at the rim (to 2.4 s), then in by 3.0
                at = path(1.6).lerp(inside, smooth((t - 2.4) / 0.6))
                lean = math.radians(15) * math.sin(math.pi * min(1.0, (t - 1.6) / 0.8))
            if variant == "failure" and t > 1.6:               # it can't get in: back out onto the hull, waiting
                at = path(1.6).lerp(hull, smooth((t - 1.8) / 1.2))
        hidden = (at - inside).length < 0.25
        m3 = Matrix.Rotation(lean, 4, side) @ ve.body_frame(axis, side, 0.0)
        ve.key_walker(w, f, at, m3, hidden)
        astronaut.pose("eva", f, t, "climb")
        ve.key_line(tt, f, mouth, ve.waist(at, m3), hidden or kind == "standup")
    ve.camera_on(mouth, axis, side, n, back=7.0)


OUT_START = 0.9         # the LOK's `out`: how far off the hatch (along its axis) the clip finds the cosmonaut


def build_out_lok(variant, n):
    """The LOK's `out`: its model's orbital module has no opening behind the lid, so the clip opens with the cosmonaut
    already out by the open hatch, drifting slowly away on the tether to where it floats (the user, 2026-12-09: it climbed
    out through the closed hull). Glitch: a tumble from 2.4, steadied by 3.0; failure: the visor fogs (3.0) and it is hauled
    back to the hatch (3.6)."""
    mouth, axis, side = scene(n)
    ecol = common.collection("eva")
    w = astronaut.build(ecol, suit=astronaut.DEFAULT_SUIT or astronaut.SOVIET_EVA_SUIT)
    fg = ve.fog(ecol, w)
    tt = ve.tether(common.collection("tether"))
    pcol = common.collection("puffs")
    start, end = mouth + axis * OUT_START, ve.float_at(mouth, axis, side)
    for f in range(n + 1):
        t = f / FPS
        v = smooth(t / 5.0)
        at = start.lerp(end, v)
        roll = math.radians(40) * v
        tumble = 0.0
        if variant != "success" and t > 2.4:
            tumble = (t - 2.4) * math.radians(110) * (1 - 0.85 * smooth((t - 3.0) / 0.8))
        if variant == "failure" and t > 3.6:
            h = smooth((t - 3.6) / 1.6)
            at = at.lerp(start, h)
            tumble *= 1 - h
        m3 = Matrix.Rotation(tumble, 4, axis.cross(side).normalized()) @ ve.body_frame(axis, side, roll)
        ve.key_walker(w, f, at, m3, False)
        astronaut.pose("eva", f, t, "float")
        ve.key_line(tt, f, mouth, ve.waist(at, m3))
        fg.hide_render = not (variant == "failure" and t >= 3.0)
        fg.keyframe_insert("hide_render", frame=f)
    if variant == "glitch":
        space_fx.gas(pcol, "tug", end, int(round(3.0 * FPS)), n, count=3, reach=0.3, size=0.08)
    ve.camera_on(mouth, axis, side, n)


def nose_x():
    """The LOK's nose (its probe's tip, the end the LK would dock to) along +X."""
    pr = bpy.data.objects.get("soyuz-lok-LOK_Probe")
    if pr is None:
        return None
    bpy.context.view_layer.update()
    return max((pr.matrix_world @ Vector(c)).x for c in pr.bound_box)


def build_rail_lok(variant, n):
    """The LOK's `rail`: from where it floats it drifts slowly along the ship toward the nose, where the LK would dock, well
    off the hull, turning gently (the user, 2026-12-09: along the rail it whirled and passed through the hull). Glitch: at
    1.9 s it drifts off, turning, a puff of its gun (2.5) brings it back and it goes on, late; failure: the same, its visor
    fogs (2.5), and it is hauled back to the hatch."""
    mouth, axis, side = scene(n)
    ecol = common.collection("eva")
    w = astronaut.build(ecol, suit=astronaut.DEFAULT_SUIT or astronaut.SOVIET_EVA_SUIT)
    fg = ve.fog(ecol, w)
    tt = ve.tether(common.collection("tether"))
    pcol = common.collection("puffs")
    start = ve.float_at(mouth, axis, side)
    nx = nose_x()
    goal = start + Vector(((nx - mouth.x) if nx is not None else 3.0, 0, 0)) - axis * 0.6
    if CRAFT == "apollo":                                     # (aft along the service module, its old rail's way)
        goal = start + Vector((RAIL["path"][-1].x - mouth.x, 0, 0)) - axis * 0.6
    for f in range(n + 1):
        t = f / FPS
        te = t
        if variant == "glitch" and t > 1.9:                       # held while it drifts off and back, then on, late
            te = 1.9 + max(0.0, t - 3.1)
        if variant == "failure":
            te = min(t, 1.9)
        at = start.lerp(goal, smooth(te / 5.0)) + Vector((0, 0, 0.08 * math.sin(t * 1.1)))
        roll = math.radians(40) + math.radians(6) * t
        tumble = 0.0
        if variant != "success" and t > 1.9:
            k = smooth((t - 1.9) / 0.6)
            off = axis * 1.0 * k + side * 0.4 * k
            tumble = math.radians(60) * k
            if variant == "glitch":
                back = smooth((t - 2.5) / 0.6)
                off, tumble = off * (1 - back), tumble * (1 - back)
            else:
                h = smooth((t - 2.7) / 1.6)
                at = (at + off).lerp(mouth + axis * OUT_START, h)
                off, tumble = Vector(), tumble * (1 - h)
            at = at + off
        m3 = Matrix.Rotation(tumble, 4, side) @ ve.body_frame(axis, side, roll)
        ve.key_walker(w, f, at, m3, False)
        astronaut.pose("eva", f, t, "float")
        ve.key_line(tt, f, mouth, ve.waist(at, m3))
        fg.hide_render = not (variant == "failure" and t >= 2.5)
        fg.keyframe_insert("hide_render", frame=f)
    if variant == "glitch":
        space_fx.gas(pcol, "gun", start.lerp(goal, smooth(1.9 / 5.0)) + axis * 1.0, int(round(2.5 * FPS)), n, count=4, reach=0.6, size=0.1)
    ve.camera_on(mouth, axis, side, n, back=11.0)


BUILD = {"out": ve.build_out, "rail": build_rail, "photo": ve.build_film}
if CRAFT in ("lok", "apollo"):                               # (Apollo's: the command module's hatch doesn't open, and it climbed
    BUILD.update({"out": build_out_lok, "rail": build_rail_lok})   # out through the wall, its rail erratic; the user's, 2026-12-13)


def sidecar(clip, v):
    d = rs.drawn(clip, v)
    if clip in (CLIPS["out"], CLIPS.get("standup")) and CRAFT in ("lok", "apollo", "ok"):   # (no hatch opens in the clip)
        d["cues"] = [c for c in d["cues"] if c["sound"] != "hatch-open"]
    return d
if CRAFT == "ok":                                            # the 7K-OK's (Soyuz 4 and 5's) hatch clips, by their game names
    CLIPS.update({"standup": "soyuz-eva-standup", "standing": "soyuz-eva-out-standing", "egress": "soyuz-transfer-egress",
                  "ingress": "soyuz-transfer-ingress"})
    for _k in ("egress", "ingress"):
        BUILD[_k] = (lambda k: (lambda v, n: build_hatch(v, n, k)))(_k)
    BUILD["standup"] = build_out_lok                         # (out already, drifting off on the line; then along the ship: it came
    BUILD["standing"] = build_rail_lok                       # up through the capsule's wall, and the next clip did it again; the
    #                                                         user's, 2026-12-13)


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS.items():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            p.write_text(json.dumps(sidecar(clip, v), indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    clip = CLIPS[which]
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
