"""The lunar Gemini proposals' Earth-orbit tests after the pad (shots/lunar-gemini.md): the stacks of lunar_gemini.py on a Titan
IIIC (atlas.py's "titan" kind with `LW_TITAN_TOP`), through gemini_space.py's and mercury_space.py's clips where they fit:
- the ascent and deployment (Ranger's), the stack in Earth orbit (Gemini's);
- **the high-orbit injection:** the stack's engine burns (1.0 to 2.6 s); glitch: it cuts out at 1.6 and
  relights at 2.2, to 3.2; failure: the relight dies at 2.6. The heat-shield test's Transtage lets go 0.4 s after the burn and
  drifts back, turning;
- **the high orbit:** far out, the Earth small; glitch: its attitude drifts (2.0 s) and the thrusters bring it back (3.4);
  failure: it drifts into a slow tumble (the ground loses it);
- **the trim at the high point:** it turns tail first (0.6 to 1.8 s), burns (2.0 to 2.6) and turns back (2.8 to 4.0); glitch:
  the burn cuts out at 2.2, a second at 3.0 finishes it; failure: the second only sputters;
- **the return:** heat shield first, down toward the air, the Earth big below (the Earth doesn't move: its air's shader
  is drawn for one altitude); glitch: its aim drifts (2.0 s), a puff (3.0)
  corrects it; failure: the puff misfires and it drifts on;
- the Transtage test's approach, docking (Gemini's, the Transtage the target), docked burn and undocking; the propulsion
  module's insertion burn (as the docked Agena's); the direct-ascent craft's reentry preparations (its modules let go as
  Gemini's equipment section).

    blender -b --python assets-raw/3d/scripts/lg_<which>.py -- <variant> [first last] [--still t]     (LW_TITAN_TOP set there)
    blender -b --python assets-raw/3d/scripts/lunar_gemini_space.py -- --sidecars
"""
import math
import os
import random
import sys
from pathlib import Path

os.environ["LW_ATLAS"] = "titan"
TOP = os.environ.setdefault("LW_TITAN_TOP", "gemini-transtage")

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import exhaust  # noqa: E402
import gemini  # noqa: E402
import gemini_space as gs  # noqa: E402
import launch_clip  # noqa: E402
import lunar_gemini as lg  # noqa: E402
import mercury_space as ms  # noqa: E402
import ranger_space as rs  # noqa: E402
import space_fx  # noqa: E402

FPS = 30
smooth = launch_clip.smooth
keyed = rs.keyed
PREFIX = {"gemini-transtage": "gemini-transtage", "transtage": "transtage", "lpm": "gemini-lpm", "da": "gemini-da", "eor": "gemini-eor",
          "da-stack": "gemini-da", "da-asc": "gemini-da", "lpm-centaur": "gemini-lpm-saturn"}[TOP]
if TOP == "lpm-centaur":                  # (lunar-orbit Gemini's parking orbit on the Centaur: its timings the game's lpm clip's)
    ms.drawn_clip = lambda clip: clip.replace("gemini-lpm-saturn-", "gemini-lpm-")
ALONE = {"craft": TOP}                    # what flies in the orbit clips ("gemini": the capsule alone, after the Transtage)


def craft(col, name="gm"):
    if ALONE["craft"] == "gemini":
        root = gemini.build(col)
        if ALONE.get("home"):                             # coming home: the equipment section gone
            for o in [bpy.data.objects["gm-equipment"]] + list(bpy.data.objects["gm-equipment"].children_recursive):
                o.hide_render = True
        return root
    return lg.stack(ALONE["craft"], col)


ms.CRAFT = craft
ms.CAM_SCALE = {"gemini-transtage": 2.4, "transtage": 1.6, "lpm": 2.2, "da": 2.0, "eor": 2.4, "da-stack": 3.6, "da-asc": 1.8,
                "lpm-centaur": 4.2}[TOP]
ms.JET_AT = Vector((1.5, 0.0, 1.2))


def burn_flames(excol, names, size=1.0):
    out = []
    for k, nm in enumerate(names):
        e = common.empty(f"exit{k}", excol, bpy.data.objects[nm], (0, 0, 0))
        exhaust.flame(e, excol, nozzle_r=0.4 * size, length=6.0 * size, name=f"lg-flame{k}")
        out.append(e)
    return out


def scene(alt):
    cap, globe, air = ms.capsule_scene(alt)
    bpy.context.view_layer.update()
    return cap, (globe, air)


SIDE = Matrix.Rotation(math.radians(90), 4, "Y")        # the stack's nose along +X


def middle(root):
    """The craft's middle along its axis (the root's own frame): its rendered meshes' extent's centre. Turned about it (the
    user, 2026-12-09: the trim and the reentry preparations turned about a point behind the engine bell)."""
    from mathutils import Vector as V
    bpy.context.view_layer.update()
    inv = root.matrix_world.inverted()
    zs = []
    for o in root.children_recursive:
        if o.type != "MESH" or any(p.hide_render for p in [o] + list(_parents(o))):
            continue
        zs += [(inv @ (o.matrix_world @ V(c))).z for c in o.bound_box]
    return V((0, 0, (min(zs) + max(zs)) / 2)) if zs else V()


def _parents(o):
    while o.parent is not None:
        o = o.parent
        yield o


LET_CLEAR = 1.3    # a stage let go after its burn backs straight off this long (s, about 0.9 m) before it turns
HOI = {"success": [(1.0, 2.6)], "glitch": [(1.0, 1.6), (2.2, 3.2)], "failure": [(1.0, 1.6), (2.2, 2.6)]}


def build_hoi(variant, n):
    """The stack's engines raise its orbit's far side; the Earth falls away. The heat-shield test's Transtage lets go after."""
    cap, ga = scene(1.6e5)
    pcol = common.collection("puffs")
    excol = common.collection("exhaust")
    keyed(cap, 0, SIDE)
    key = ALONE["craft"] if ALONE["craft"] in lg.ENGINES else TOP          # (the stack that flies: lunar_trip.py's stage too)
    fl = burn_flames(excol, lg.ENGINES[key])
    plan = HOI[variant]
    rnd = random.Random(5)
    for f in range(n + 1):
        t = f / FPS
        on = any(a <= t < b for a, b in plan)
        k = (1.0 + 0.05 * math.sin(f * 3.1)) if on else 0.0
        if variant == "failure" and 2.2 <= t < 2.6:
            k *= 0.3 + 0.6 * rnd.random()                 # the relight only sputters
        for e in fl:
            rs.key_flame(e, f, k, 1.0)
    if variant == "failure":
        space_fx.gas(pcol, "sputter", Vector((-1.6, 0, 0)), int(round(2.6 * FPS)), n, count=8, reach=1.2, size=0.3, opacity=0.5)
    sep = {"gemini-transtage": "tt", "da-stack": "hs", "lpm-centaur": "ce"}.get(key)
    if sep:                                               # the stage lets go after its burn, drifts back and turns
        let = plan[-1][1] + 0.4
        tt = bpy.data.objects[sep]
        sc = bpy.context.scene
        sc.frame_set(0)
        m0 = rs.unparent(tt)
        lf = int(round(let * FPS))
        h = {"tt": lg.TT_L, "hs": lg.HS_TOP, "ce": lg.CE_L}[sep]
        piv = Matrix.Translation((0, 0, h / 2))           # (it turns about its middle, once 1.3 s back: it turned about its tail at
        for f in range(n + 1):                            # once and swung its top through the adapter; the user, 2026-12-10)
            w = max(0.0, f / FPS - let)
            v = max(0.0, w - LET_CLEAR)
            ang = math.radians(14) * v * v / (v + 0.5)
            keyed(tt, f, Matrix.Translation((-(0.5 * w + 0.15 * w * w), 0, -0.1 * w)) @ m0 @ piv @ Matrix.Rotation(ang, 4, "X")
                  @ piv.inverted())
        space_fx.gas(pcol, "let", Vector((0.0, 0, 0)) + (SIDE.to_3x3() @ Vector((0, 0, {"tt": lg.TT_L, "hs": lg.HS_TOP, "ce": lg.CE_L}[sep]))), lf, n,
                     count=6,
                     reach=0.6, size=0.15)
    L = lg.LENGTH[key]
    gs.pair_camera(Vector((L * 0.2, -L * 2.1, L * 0.55)), Vector((L * 0.3, 0, 0.0)), n)


def build_high_orbit(variant, n):
    ms.orbit_clip(variant, n, ms.hold(SIDE @ Matrix.Rotation(math.radians(-20), 4, "X"), wob_from=2.0, tumble_from=2.0, settle=3.4,
                                      drift=math.radians(25)),
                  {"glitch": [3.4, 3.6]}, alt=9.0e6, cam=FAR_CAM())


def FAR_CAM():
    """Steeply down past the craft, so that the far Earth's disc is behind it."""
    s = ms.CAM_SCALE
    return Vector((2.0, -4.0, 8.0)) * s, Vector((0.0, 0.0, 0.0))


def build_trim(variant, n):
    """At the high point: tail first, a burn, nose first again (turned about its middle). The direct-ascent craft's is its
    ascent module's burn (build_asc_burn)."""
    if TOP == "da":
        return build_asc_burn(variant, n)
    cap, ga = scene(9.0e6)
    piv = middle(cap)
    held = SIDE @ piv
    pcol = common.collection("puffs")
    excol = common.collection("exhaust")
    fl = burn_flames(excol, lg.ENGINES[TOP], 0.8)
    plan = {"success": [(2.0, 2.6)], "glitch": [(2.0, 2.2), (3.0, 3.4)], "failure": [(2.0, 2.2), (3.0, 3.3)]}[variant]
    back = {"success": (2.8, 4.0), "glitch": (3.6, 4.8), "failure": (3.6, 4.8)}[variant]
    rnd = random.Random(7)
    for f in range(n + 1):
        t = f / FPS
        a = math.pi * smooth((t - 0.6) / 1.2) - math.pi * smooth((t - back[0]) / (back[1] - back[0]))
        keyed(cap, f, Matrix.Translation(held) @ Matrix.Rotation(a, 4, "Z") @ SIDE @ Matrix.Translation(-piv))
        on = any(p <= t < q for p, q in plan)
        k = (1.0 + 0.05 * math.sin(f * 2.9)) if on else 0.0
        if variant == "failure" and t >= 3.0 and on:
            k *= 0.2 + 0.5 * rnd.random()
        for e in fl:
            rs.key_flame(e, f, k, 1.0)
    for k, tp in enumerate([0.6, 1.6, back[0], back[1] - 0.4]):
        ms.jets_at(pcol, cap, tp, int(round(tp * FPS)), n, 1 if k % 2 == 0 else -1, 61 + k)
    c0, a0 = FAR_CAM()
    gs.pair_camera(c0 * 1.1, a0, n)


AB_SEP = 0.6                                   # the direct-ascent craft's ascent module burn (the user, 2026-12-09): the landing
AB_BURN = {"success": [(1.4, 2.3)], "glitch": [(1.4, 1.9), (2.8, 3.2)], "failure": [(1.4, 1.9), (2.8, 3.2)]}   # module lets go,
AB_RADIO = {"success": "radio-burn-good", "glitch": "radio-burn-short", "failure": "radio-burn-failed"}         # then it burns


def build_asc_burn(variant, n):
    """At the high point the landing module lets go (0.6 s) and falls back; the ascent module's engine burns (1.4 to 2.3 s),
    the craft drawing away. Glitch: it cuts out at 1.9 and relights at 2.8, to 3.2. Failure: the relight only sputters."""
    cap, ga = scene(9.0e6)
    pcol = common.collection("puffs")
    excol = common.collection("exhaust")
    keyed(cap, 0, SIDE)
    sc = bpy.context.scene
    sc.frame_set(0)
    bpy.context.view_layer.update()
    land = bpy.data.objects["gd-landing"]
    l0 = rs.unparent(land)
    fl = burn_flames(excol, lg.ENGINES["da-asc"], 0.6)
    plan = AB_BURN[variant]
    rnd = random.Random(7)
    x, v, xs = 0.0, 0.0, []
    for f in range(n + 1):
        t = f / FPS
        on = any(p <= t < q for p, q in plan)
        k = (1.0 + 0.05 * math.sin(f * 2.9)) if on else 0.0
        if variant == "failure" and t >= 2.8 and on:
            k *= 0.2 + 0.5 * rnd.random()
        for e in fl:
            rs.key_flame(e, f, k, 1.0)
        keyed(cap, f, Matrix.Translation((x, 0, 0)) @ SIDE)          # (drawn away by its burn: 0.8 m/s^2 lit)
        xs.append(x)
        v += 0.8 * k / FPS
        x += v / FPS
        w = max(0.0, t - AB_SEP)                                     # the landing module pushed back on its springs, turning
        keyed(land, f, Matrix.Translation((-(0.35 * w), 0, -0.04 * w)) @ l0 @ Matrix.Rotation(math.radians(6) * w, 4, "X"))
    space_fx.gas(pcol, "let", l0.translation + SIDE.to_3x3() @ Vector((0, 0, lg.LAND_H)), int(round(AB_SEP * FPS)), n,
                 count=8, reach=0.8, size=0.2)
    if variant == "failure":
        space_fx.gas(pcol, "sputter", Vector((lg.LAND_H - 0.4, 0, 0)), int(round(3.2 * FPS)), n, count=8, reach=1.0, size=0.25,
                     opacity=0.5)
    c0, a0 = FAR_CAM()
    gs.pair_camera(c0 * 1.1, a0, n)
    fc = next(c for c in bpy.context.scene.camera.animation_data.action.fcurves if c.data_path == "location" and c.array_index == 0)         if hasattr(bpy.context.scene.camera.animation_data.action, "fcurves") else None
    if fc is None:                                                   # (Blender 5's layered actions: the slot's channelbag)
        act = bpy.context.scene.camera.animation_data.action
        fc = next(c for c in act.layers[0].strips[0].channelbags[0].fcurves if c.data_path == "location" and c.array_index == 0)
    for kp in fc.keyframe_points:                                    # the camera along with the craft: the landing module falls
        f = int(round(kp.co[0]))                                     # behind out of the frame
        if 0 <= f < len(xs):
            kp.co[1] += xs[f]
            kp.handle_left[1] += xs[f]
            kp.handle_right[1] += xs[f]
    fc.update()


def _asc_burn_sidecar(d, v):
    """The drawn trim's timings, its story the ascent module's burn: the landing module let go, the burn's own radio call."""
    cues = [dict(c, sound=AB_RADIO[v]) if c["sound"].startswith("radio-") else c for c in d["cues"]]
    cues.append(dict(at=AB_SEP, sound="decoupler"))
    return dict(d, cues=sorted(cues, key=lambda c: c["at"]))


def build_return(variant, n):
    """Heat shield first (+X), down toward the air: the Earth grows. Glitch: the aim drifts, a puff corrects it. Failure: the
    puff misfires."""
    def extra(cap, pcol, n):
        if variant == "failure":
            space_fx.gas(pcol, "misfire", Vector((0.0, 0.0, -0.6)), int(round(3.0 * FPS)), n, count=10, reach=1.0, size=0.25, opacity=0.6)
    ms.orbit_clip(variant, n, ms.hold(ms.NOSE_UP @ Matrix.Rotation(math.radians(15), 4, "Y"), wob_from=2.0, tumble_from=3.0, settle=3.0,
                                      drift=math.radians(16)),
                  {"glitch": [3.0], "failure": [3.0]}, extra=extra, alt=2.5e6, cam=FAR_CAM())   # (above earth.FAR: a smooth limb)


def transtage_pair(target="agena"):
    """gemini_space.pair_scene with the Transtage as the target (its docking cone toward -X)."""
    cap, globe, air = ms.capsule_scene(1.6e5)
    tgt = lg.transtage(common.collection("tt"), cone=True)
    tgt.matrix_world = Matrix.Rotation(math.radians(-90), 4, "Y")
    bpy.context.view_layer.update()
    return cap, tgt, -(lg.TT_L + lg.TT_CONE) + TT_SEAT


TT_SEAT = 0.55          # Gemini's nose seated in the Transtage's funnel (its rim 0.9 m wide, 0.6 m deep): docked, it stopped at the
#                         rim (the user, 2026-12-09: "a small gap remaining"), its 0.45 m nose in where the funnel narrows to it


def build_docked_hoi(variant, n):
    """Docked nose first into the Transtage's cone, the Transtage burning (its engines toward +X)."""
    cap, tgt, front = transtage_pair()
    nose = gemini.CAPSULE_AT + gemini.CAP_H + 0.2
    gs.chaser_at(cap, 0, front - nose)
    pcol = common.collection("puffs")
    excol = common.collection("exhaust")
    fl = burn_flames(excol, ["tt-engine0", "tt-engine1"])
    rnd = random.Random(5)
    for f in range(n + 1):
        t = f / FPS
        on = any(a <= t < b for a, b in HOI[variant])
        k = (1.0 + 0.05 * math.sin(f * 3.1)) if on else 0.0
        if variant == "failure" and 2.2 <= t < 2.6:
            k *= 0.3 + 0.6 * rnd.random()
        for e in fl:
            rs.key_flame(e, f, k, 1.0)
    if variant == "failure":
        space_fx.gas(pcol, "sputter", Vector((1.6, 0, 0)), int(round(2.6 * FPS)), n, count=8, reach=1.2, size=0.3, opacity=0.5)
    gs.pair_camera(Vector((-4.0, -26.0, 6.0)), Vector((front * 0.6, 0, 0.0)), n)


UD = {"success": [0.8], "glitch": [0.8, 2.2], "failure": [0.8, 2.2]}


def build_undocking(variant, n):
    """The latches let go (0.8 s), a puff (0.9), Gemini backs off. Glitch: they hold; the second try (2.2) works. Failure:
    they hold again: it jerks and stays."""
    cap, tgt, front = transtage_pair()
    nose = gemini.CAPSULE_AT + gemini.CAP_H + 0.2
    pcol = common.collection("puffs")
    go = {"success": 0.9, "glitch": 2.333, "failure": None}[variant]
    for f in range(n + 1):
        t = f / FPS
        x = front - nose
        if go is not None and t > go:
            w = t - go
            x -= 0.35 * w + 0.05 * w * w
        if variant == "failure" and 2.333 < t < 2.9:
            x -= 0.06 * math.sin(math.pi * (t - 2.333) / 0.567)
        gs.chaser_at(cap, f, x)
    for k, tp in enumerate([0.9] + ([2.333] if variant != "success" else [])):
        gs.puff(pcol, cap, int(round(tp * FPS)), n, Vector((1, 0, 0)), 70 + k)
    for tp in UD[variant]:
        space_fx.gas(pcol, f"latch{tp}", Vector((front, 0, 0)), int(round(tp * FPS)), n, count=4, reach=0.4, size=0.1)
    gs.pair_camera(Vector((front - 4.0, -14.0, 3.5)), Vector((front - 2.0, 0, 0.0)), n)


def build_insertion(variant, n):
    """The propulsion module's engine raises the orbit (gemini_space's docked burn: lit 1.0 s, glitch cut 2.6, failure a burst
    at 3.27 s)."""
    cap, ga = scene(1.6e5)
    pcol = common.collection("puffs")
    excol = common.collection("exhaust")
    keyed(cap, 0, SIDE)
    fl = burn_flames(excol, lg.ENGINES[TOP])
    rnd = random.Random(11)
    for f in range(n + 1):
        t = f / FPS
        end = 4.6 if variant == "success" else (gs.IN_CUT if variant == "glitch" else gs.IN_BANG)
        on = gs.IN_FIRE <= t < end
        k = min(1.0, (t - gs.IN_FIRE) / 0.12) * (1 + 0.05 * math.sin(f * 3.1)) if on else 0.0
        if variant == "failure" and t > 2.5 and on:
            k *= 0.4 + 0.6 * rnd.random()
        for e in fl:
            rs.key_flame(e, f, k, 1.0)
    if variant == "failure":
        space_fx.gas(pcol, "bang", Vector((-0.8, 0, 0)), int(round(gs.IN_BANG * FPS)), n, count=12, reach=1.6, size=0.35, opacity=0.7)
    L = lg.LENGTH[TOP]
    gs.pair_camera(Vector((L * 0.2, -L * 2.1, L * 0.55)), Vector((L * 0.3, 0, 0.0)), n)


def build_insertion_on_titan(variant, n):
    """Gemini EOR's insertion: it comes before the deployment in every EOR mission, so the stack still rides the Titan's core
    and the core's engine burns it into orbit (the deployment's scene, nothing parting; the timings build_insertion's). Was the
    craft alone on its own engine, then put back on the rocket in the deployment (the user, 2026-12-10)."""
    sep = dict(rs.SEPARATE)
    rs.SEPARATE.update({k: 1.0e3 for k in sep})           # (never, within the clip)
    gas = space_fx.gas
    space_fx.gas = lambda pcol, name, at, f0, n_, *a, **k: None if f0 > n_ else gas(pcol, name, at, f0, n_, *a, **k)
    try:
        ms.build_deploy(variant, n)
    finally:
        rs.SEPARATE.update(sep)
        space_fx.gas = gas
    excol = common.collection("exhaust")
    sus = bpy.data.objects["atlas-sustainer"]
    e = common.empty("ins-exit", excol, sus, (0, 0, 0))
    exhaust.flame(e, excol, nozzle_r=0.57, length=13.0, name="ins-flame")
    rnd = random.Random(11)
    end = 4.6 if variant == "success" else (gs.IN_CUT if variant == "glitch" else gs.IN_BANG)
    for f in range(n + 1):
        t = f / FPS
        on = gs.IN_FIRE <= t < end
        k = min(1.0, (t - gs.IN_FIRE) / 0.12) * (1 + 0.05 * math.sin(f * 3.1)) if on else 0.0
        if variant == "failure" and t > 2.5 and on:
            k *= 0.4 + 0.6 * rnd.random()
        rs.key_flame(e, f, k, 1.6)
    bpy.context.scene.frame_set(0)
    bpy.context.view_layer.update()
    at = sus.matrix_world.to_translation()
    if variant == "failure":
        space_fx.gas(common.collection("puffs"), "bang", at, int(round(gs.IN_BANG * FPS)), n, count=12, reach=2.4, size=0.5,
                     opacity=0.7)
    cam = bpy.context.scene.camera                       # (the whole stage in view, its engine's flame too: the deployment's
    cam.animation_data_clear()                           # camera sat on the craft)
    nose = lg.LENGTH[TOP] + 1.0
    tail = at.x - 9.0
    mid, span = (nose + tail) / 2, nose - tail
    for f in range(n + 1):
        u = smooth((f / FPS - 0.3) / 5.5)
        rs.cam_keys(cam, f, Vector((mid - 0.08 * span + 0.10 * span * u, -0.8 * span, 0.2 * span)),
                    Vector((mid + 0.04 * span * u, 0, 0.0)))


def build_reentry_prep(variant, n):
    """The craft turns for the reentry (about its middle) and lets its module go (Gemini's equipment section's timing): the
    direct-ascent craft its ascent module (the landing module gone at the ascent module's burn), the lunar-orbit Gemini its
    propulsion module."""
    ms.PIVOT = middle
    def att(v, t):
        u = smooth((t - 0.8) / 1.8)
        m = Matrix.Rotation(math.radians(-34) * u, 4, "Y") @ ms.NOSE_UP
        return ms.hold(m, wob_from=3.0, tumble_from=2.9, settle=4.6)(v, t)
    ms.orbit_clip(variant, n, att, {"success": [0.8], "glitch": [0.8, 3.0, 3.7], "failure": [0.8, 3.3, 4.2]},
                  jettison=lambda v: gs.EQUIP_OFF[v], jettison_obj="gd-ascent" if TOP == "da" else "lpm")


STACK = "-stack" if TOP == "da-stack" else ""          # (the direct-ascent craft on its hydrogen stage: its own clips)
CLIPS = {"ascent": f"{PREFIX}-ascent", "deploy": f"{PREFIX}-deployment{STACK}", "orbit": f"{PREFIX}-earth-orbit{STACK}", "hoi": f"{PREFIX}-hoi",
         "high": "gemini-high-orbit" if TOP == "gemini-transtage" else f"{PREFIX}-high-orbit",
         "return": "gemini-high-orbit-return" if TOP == "gemini-transtage" else f"{PREFIX}-return",
         "trim": f"{PREFIX}-trim", "insertion": f"{PREFIX}-insertion", "prep": f"{PREFIX}-reentry-preparations",   # (lpm's: 3D only)
         "target": "transtage-target-approach", "docking": "transtage-docking", "docked_hoi": "gemini-transtage-docked-hoi",
         "undocking": "transtage-undocking"}
WHICH = {"gemini-transtage": ["ascent", "deploy", "orbit", "hoi", "high", "return"],
         "transtage": ["ascent", "deploy", "target", "docking", "docked_hoi", "undocking", "orbit"],
         "lpm": ["ascent", "deploy", "orbit", "hoi", "high", "trim", "return", "insertion", "prep"],
         "da": ["orbit", "hoi", "high", "trim", "return", "prep"],          # (its ascent and deployment: the Saturn V's, gda_*.py)
         "eor": ["orbit"],                                                  # (its ascent, insertion, deployment: the Saturn IB's, geo_*.py)
         "da-stack": ["deploy", "orbit"], "da-asc": [], "lpm-centaur": ["orbit"]}[TOP]
ms.CLIPS_OF.clear()
ms.CLIPS_OF.update({w: CLIPS[w] for w in WHICH})
ms.BUILD.update({"orbit": ms.build_orbit, "hoi": build_hoi, "high": build_high_orbit, "trim": build_trim, "return": build_return,
                 "insertion": build_insertion, "prep": build_reentry_prep, "docked_hoi": build_docked_hoi, "undocking": build_undocking,
                 "target": lambda v, n: _with_transtage(gs.build_target_approach, v, n),
                 "docking": lambda v, n: _with_transtage(gs.build_docking, v, n)})


rs.DRAWN_AS["gemini-lpm-reentry-preparations"] = "gemini-da-reentry-preparations"     # (3D only: the game plays Gemini's; the
if TOP == "da":                                                                         # 3D look's rules.json names it)
    ms.SIDECAR_EDIT["trim"] = _asc_burn_sidecar


AD_OFF = {"success": 4.2, "glitch": 4.6, "failure": None}      # the direct-ascent craft's launch adapter lets go of it, late in
#                                                                the deployment (the user, 2026-12-09: it rode on to the clip's end
#                                                                and was gone in the next); none in the failure (it never parts)


def _deploy_adapter_off(variant, n):
    """mercury_space's deployment, then the craft's adapter (`gd-model-DA_Adapter`, on the rocket's payload empty, riding
    away with the craft) let go at AD_OFF: it falls back from the craft, turning, a puff at the ring."""
    _deploy(variant, n)
    ad = bpy.data.objects.get("gd-model-DA_Adapter")
    off = AD_OFF[variant]
    if ad is None or off is None:
        return
    sc = bpy.context.scene
    sc.frame_set(0)
    a0 = rs.unparent(ad)
    top = a0 @ Vector((0, 0, 0))
    for f in range(n + 1):
        t = f / FPS
        x = 0.35 * rs.parted(variant, t)                 # (with the craft, as rs.build_deploy's carrier)
        w = max(0.0, t - off)
        x -= 0.45 * w + 0.06 * w * w
        keyed(ad, f, Matrix.Translation((x, 0, -0.05 * w)) @ a0 @ Matrix.Rotation(math.radians(9) * w, 4, "X"))
    at = Vector((0.35 * rs.parted(variant, off), 0, 0)) + top.to_3d()
    space_fx.gas(common.collection("puffs"), "adapter-off", at, int(round(off * FPS)), n, count=6, reach=0.8, size=0.18)


def _adapter_sidecar(d, v):
    if AD_OFF[v] is None:
        return d
    return dict(d, cues=sorted(d["cues"] + [dict(at=AD_OFF[v], sound="decoupler")], key=lambda c: c["at"]))


if TOP == "eor":
    ms.BUILD["insertion"] = build_insertion_on_titan

if TOP in ("transtage", "gemini-transtage"):         # the Transtage's aft 2.7 m sit inside the core's top: the core turns only
    rs.DP_CLEAR = 3.3                                # once it is clear (it turned at 2.5 s and swung through the engine
#                                                      bells; the user, 2026-12-10)

if TOP in ("da", "da-stack"):
    _deploy = ms.BUILD["deploy"]
    ms.BUILD["deploy"] = _deploy_adapter_off
    ms.SIDECAR_EDIT["deploy"] = _adapter_sidecar


def _with_transtage(builder, v, n):
    gs.pair_scene = transtage_pair
    ms.CRAFT = gs.craft
    builder(v, n)


def main(which):
    if which in ("high", "return") and TOP == "gemini-transtage":
        ALONE["craft"] = "gemini"
        ALONE["home"] = which == "return"
        ms.CAM_SCALE = 1.8
    if which in ("target", "docking", "docked_hoi", "undocking"):        # Gemini and the Transtage as its target
        gs.pair_scene = transtage_pair
        ms.CRAFT = gs.craft
    if TOP == "da" and which in ("return", "prep"):                     # the landing module gone at the ascent module's burn
        ALONE["craft"] = "da-asc"
    ms.main(which)


def _gd_modules_together():
    """The direct-ascent craft's ascent module rides on its landing module (one trunk to let go)."""
    orig = lg.direct

    def direct(col, parent=None, name="gd", **kw):
        root = orig(col, parent, name, **kw)
        land, asc = bpy.data.objects[f"{name}-landing"], bpy.data.objects[f"{name}-ascent"]
        asc.parent = land
        return root
    lg.direct = direct


if __name__ == "__main__":
    if "--sidecars" in sys.argv:
        ms.write_sidecars()  # (for the LW_TITAN_TOP given: run once a top)
