"""Luna 2 from the staging to the Moon (`luna-2-deployment`, `-tpi`, `-trans-lunar-coast`, `-lunar-approach`,
`-lunar-impact`; another E-1 Luna's through `PREFIX`), three variants each, as frames, timed to the drawn
clips' sidecars (kept as they are). Direct ascent: no parking orbit; the Block E lit through its truss as
the core burned out. (shots/luna-2.md, steps 5-9)
- deployment: the Block E lights in its truss and pulls away from the core; the cone opens. Glitch: a
  half hangs on, then goes. Failure: the core, tailing off, catches the Block E.
- TPI: the Block E's burn out of the Earth's pull, then the probe let go, its whips swinging out.
- coast, approach, impact: Ranger's (ranger_space.py) with the E-1 in its place.

With the user's Luna 2 (r7.LUNA2: craft_models.luna2_upper; Luna 2's clips, never Luna 3's or the Molniya's, which build
other stacks): the deployment's fairing lifts straight off in one piece and is thrown aside, the Block E lights in its
truss at 1.5 s in every variant (its exhaust spreads out over the core's heat shield, out through the truss, its own
flame only as long as the room the core leaves it), the stages part at rs.SEPARATE (the failure's never: its Block E
shuts down still on the core at 2.3 s), and the core tumbles only once the engine is out of the truss. The TPI runs 3 s
longer (TPI_D): the sphere springs straight out of its basket, then its whips swing out and its two tapes unroll, the
camera closing in. The coast, approach and impact fly the model's sphere, unfolded, nearer the camera (L2_VIEW).

    blender -b --python assets-raw/3d/scripts/luna2_<deploy|tpi|coast|approach|impact>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/luna2_space.py -- --sidecars
"""
import json
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import biosat_return  # noqa: E402
import common  # noqa: E402
import craft_models  # noqa: E402
import earth  # noqa: E402
import exhaust  # noqa: E402
import launch_clip  # noqa: E402
import luna_probe  # noqa: E402
import r7  # noqa: E402
import ranger_space as rs  # noqa: E402
import space_fx  # noqa: E402
import style_tests  # noqa: E402

FPS = 30
PREFIX = os.environ.get("LW_PREFIX", "luna-2")
smooth = launch_clip.smooth
keyed, cam_keys, blur, unparent, key_flame = rs.keyed, rs.cam_keys, rs.blur, rs.unparent, rs.key_flame


L2 = r7.LUNA2       # the user's Luna 2 (r7.py's "luna" upper; off for Luna 3's E-2A, and the Molniya's stack has none)
L2_VIEW = 0.6       # its sphere (0.8 m, whips 0.87 m, tapes 1.4 m) about half our E-1's span: the coast's camera nearer


def probe(col):
    if L2:
        root = common.empty("luna2", col)
        craft_models.luna2_sphere(col, root, "luna2-")
        craft_models.luna2_set("luna2-", 1.0, 1.0)
        return root
    root = luna_probe.build(col)
    return root


rs.SHIP = probe
if L2:
    rs.VIEW = L2_VIEW


STACK_UPPER = "luna"     # r7.py's upper for the deployment and TPI (venera7_space.py: the Molniya's)
CONE_BASE = r7.LFAIRING[0]   # where the cone's halves hinge
WHIPS = os.environ.get("LW_LUNA_PROBE") != "e2a"     # the E-1's whips unfold after it is let go


def stack():
    """The core's top with the Block E, the probe and the cone, along +X, the truss's foot at the origin."""
    root = r7.build(common.collection("r7"), upper=STACK_UPPER)
    for o in list(bpy.data.objects):
        if o.name.startswith("r7-strapon"):
            bpy.data.objects.remove(o, do_unlink=True)
    root.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Translation((0, 0, -r7.FAIRING_BASE))
    bpy.context.view_layer.update()
    return root


def blocke_flame(col, length=4.5):
    ch = bpy.data.objects["r7-blocke-chamber"]
    e = common.empty("blocke-exit", col, ch, (0, 0, 0))
    r = ch.get("lw_nozzle_r", craft_models.L2_NOZZLE_R if l2_model() else 0.42)
    exhaust.flame(e, col, nozzle_r=r, length=length, name="blocke-flame")
    return e


def blocke_flames(col, length=4.5):
    """blocke_flame's, or one on each of the chamber's `lw_exits` (the user's Molniya's Block I: four chambers)."""
    ch = bpy.data.objects["r7-blocke-chamber"]
    exits = ch.get("lw_exits")
    if not exits:
        return [blocke_flame(col, length)]
    out = []
    for k, (x, y) in enumerate(exits):
        e = common.empty(f"blocke-exit{k}", col, ch, (x, y, 0))
        exhaust.flame(e, col, nozzle_r=ch.get("lw_nozzle_r", 0.42), length=length * 0.75, name=f"blocke-flame{k}")
        out.append(e)
    return out


def l2_model():
    """The user's Luna 2 is on the stack (built: venera7_space.py changes STACK_UPPER after this module is read)."""
    return bpy.data.objects.get("r7-lfairing-model") is not None


# --- the user's Luna 2: the deployment ----------------------------------------------------------------

DP_LIGHT = 1.5      # its Block E lights in the truss, in every variant (they match until rs.SEPARATE's 1.8 s)
DP_CUT = 2.3        # the failure's Block E shuts down still on the core (its reveal: the stages never part)
DP_CLEAR = 0.75     # the stages this far apart (m) before the core tumbles: the engine's exit hangs 0.55 m into the truss
DP_THROW, DP_FREE = 2.0, 2.8    # the fairing: lifted straight off (m/s), drifting aside and turning once 2.8 m up (the rod
                                # from its tip down to the mast's cup clears it at 2.5 m)
JET_Z, JET_R0 = craft_models.L2_HEAT_Z + 0.3, 0.6      # the exhaust's collar over the core's heat shield (clear of its rim,
                                                       # 0.09 m up, and of the engine's exit, 0.7 m up), from this far out
FLAME_L = 4.5       # blocke_flame's length
TAILS_AFTER = 1.0   # the user's Molniya: its Block I's aft segments let go this long after it parts


def core_rays(core, c0):
    """The core model's surfaces (its truss, its heat shield) as a BVH in its own frame, and its frame on the core's empty."""
    o = bpy.data.objects["r7-core-model"]
    bpy.context.view_layer.update()
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ev.to_mesh()
    tree = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    ev.to_mesh_clear()
    return tree, c0.inverted() @ o.matrix_world


def room(tree, model_m, exit, down, rho):
    """How far (m) a flame from `exit` along `down` may reach before the core's surfaces (`tree`, the model at the world
    matrix `model_m`), over a disc of radius `rho` round its axis (its outer glow's widest, at its tip)."""
    inv = model_m.inverted()
    d = (inv.to_3x3() @ down).normalized()
    side = down.orthogonal().normalized()
    other = down.cross(side)
    best = 40.0
    pts = [exit] + [exit + rho * s * (math.cos(a) * side + math.sin(a) * other)
                    for s in (0.25, 0.5, 0.75, 1.0) for a in (2 * math.pi * k / 32 for k in range(32))]
    for p in pts:
        hit = tree.ray_cast(inv @ p, d, 40.0)
        if hit[0] is not None:
            best = min(best, hit[3])
    return best


def truss_jets(col, core, count=10):
    """The Block E's exhaust while it's in the truss: spread out over the heat shield, out between the struts."""
    jets = []
    for k in range(count):
        a = 2 * math.pi * (k + 0.5) / count + r7.PACKET_YAW
        e = common.empty(f"truss-jet{k}", col, core, (JET_R0 * math.cos(a), JET_R0 * math.sin(a), JET_Z))
        e.rotation_euler = (0.0, -math.pi / 2, a)                 # its -Z out from the axis, its X along it
        exhaust.flame(e, col, nozzle_r=0.08, length=1.2, name=f"truss-jet{k}")
        jets.append(e)
    return jets


def key_jets(jets, f, k):
    for e in jets:
        e.scale = (0.8, 1.8, max(k, 0.001))                        # a collar: 0.35 m along the axis, wide round it
        e.keyframe_insert("scale", frame=f)
        for c in e.children:
            c.hide_render = k < 0.01
            c.keyframe_insert("hide_render", frame=f)


def deploy_model(variant, n, cam, root):
    core = bpy.data.objects["r7-core"]
    be = bpy.data.objects["r7-blocke"]
    b0 = unparent(be)
    fh = bpy.data.objects["r7-lfairing"]
    h0 = unparent(fh)
    c0 = core.matrix_world.copy()
    r0 = root.matrix_world.copy()
    tree, rel = core_rays(core, c0)
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    e = blocke_flame(excol, FLAME_L)
    jets = truss_jets(excol, core)
    e0 = bpy.data.objects["r7-blocke-chamber"].matrix_world.copy()
    axis = (b0.to_3x3() @ Vector((0, 0, 1))).normalized()
    sep = rs.SEPARATE[variant]
    cut = DP_CUT if sep is None else None
    a = (-0.4 + math.sqrt(0.16 + 4 * 1.1 * DP_CLEAR)) / 2.2    # (the gap, 0.4 u + 1.1 u^2, reaches DP_CLEAR)
    tumble = Vector((0.2, 1.0, 0.3)).normalized()
    pivot = Vector((-12.0, 0, 0))
    for f in range(n + 1):
        t = f / FPS
        u = rs.parted(variant, t)
        back = -0.4 * u - 0.6 * u * u                            # the Block E's flame shoves the spent core back
        w = max(0.0, u - a)
        spin = math.radians(6) * w * w / (w + 0.5)
        cm = Matrix.Translation((back, 0, 0)) @ Matrix.Translation(pivot) @ Quaternion(tumble, spin).to_matrix().to_4x4() \
            @ Matrix.Translation(-pivot) @ c0
        keyed(core, f, cm)
        fwd = 0.5 * u * u
        keyed(be, f, Matrix.Translation((fwd, 0, 0)) @ b0)
        on = 0.0 if t < DP_LIGHT else min(1.0, (t - DP_LIGHT) / 0.15)
        if cut is not None and t > cut:
            on *= max(0.0, 1.0 - (t - cut) / 0.1)
        gap = fwd - back
        width = 1.0 + 0.4 * smooth((gap - 1.0) / 1.5)
        rho = 2.6 * craft_models.L2_NOZZLE_R * width + 0.02
        reach = max(0.0, room(tree, cm @ rel, Matrix.Translation(axis * fwd) @ e0.translation, -axis, rho) - 0.15) / 1.05
        key_flame(e, f, on * min(1.0, reach / (FLAME_L * 1.02)) * (1 + 0.05 * math.sin(f * 3.3)), width)
        key_jets(jets, f, on * (1.0 - smooth(gap / 0.8)) * (1 + 0.08 * math.sin(t * 97.0)))
    # the fairing: straight off its rim, then aside (up the shot, away) and turning
    mid = h0 @ Vector((0, 0, 1.2))
    up = h0.to_3x3() @ Vector((0, 0, 1))
    aside = (h0.to_3x3() @ Vector((-1.0, 0.4, 0.0))).normalized()
    turn = (h0.to_3x3() @ Vector((0.2, 1.0, 0.3))).normalized()
    fh.rotation_mode = "QUATERNION"
    for f in range(n + 1):
        s = max(0.0, f / FPS - DP_CONE)
        w = max(0.0, s - DP_FREE / DP_THROW)
        m = Matrix.Translation(up * DP_THROW * s + aside * (0.5 * w + 0.25 * w * w)) @ Matrix.Translation(mid) \
            @ Matrix.Rotation(math.radians(30) * w * w / (w + 0.6), 4, turn) @ Matrix.Translation(-mid) @ h0
        keyed(fh, f, m)
    at = lambda z: r0 @ Vector((0, 0, z))                       # (a station on the rocket, in the world)
    space_fx.gas(pcol, "fairing", at(craft_models.VK_BLOCKE_Z + craft_models.L2_FAIR_Z), int(round(DP_CONE * FPS)), n,
                 count=6, reach=0.8, size=0.15, seed=12)
    for k in range(5):                                          # the exhaust's first gust out between the struts
        a5 = 2 * math.pi * k / 5 + 0.4
        d = r0.to_3x3() @ Vector((math.cos(a5), math.sin(a5), 0.0))
        space_fx.gas(pcol, f"truss{k}", r0 @ Vector((1.25 * math.cos(a5), 1.25 * math.sin(a5), JET_Z)), int(round(DP_LIGHT * FPS)),
                     n, count=3, reach=1.2, size=0.2, along=d, seed=k + 21, opacity=0.35)
    if sep is not None:
        space_fx.gas(pcol, "sep", at(craft_models.VK_BLOCKE_Z), int(round(sep * FPS)), n, count=10, reach=1.6, size=0.35)
    for f in range(n + 1):
        bpy.context.scene.frame_set(f)
        dx = be.matrix_world.translation.x - b0.translation.x
        cam_keys(cam, f, Vector((0.5 + 0.6 * dx, -15.0, 3.0)), Vector((1.5 + 0.8 * dx, 0, 0.0)))
    blur()


DP_CONE = rs.DP_SHROUD          # the cone opens; the stages part at rs.SEPARATE (never in the failure)


def build_deploy(variant, n):
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.3, 200.0)
    globe, air = rs.space(1.5e5, (10.0, 85.0))
    biosat_return.earth_turn(globe, air, n, math.radians(0.065) * 6)
    cam = style_tests.camera(location=(0.5, -15.0, 3.0), target=(1.5, 0, 0.0), lens=30)
    cam.data.clip_start, cam.data.clip_end = 0.5, 2.0e7
    root = stack()
    if l2_model():
        return deploy_model(variant, n, cam, root)
    core = bpy.data.objects["r7-core"]
    be = bpy.data.objects["r7-blocke"]
    truss = bpy.data.objects["r7-blocke-truss"]
    t0 = unparent(truss)
    truss.parent = core                          # the truss stays on the core
    truss.matrix_parent_inverse = core.matrix_world.inverted()
    b0 = unparent(be)
    c0 = core.matrix_world.copy()
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    es = blocke_flames(excol)
    tumble = Vector((0.2, 1.0, 0.3)).normalized()
    sep = rs.SEPARATE[variant]
    tails = craft_models.molniya_tails()          # (the user's Molniya: the Block I's aft segments, let go after it parts)
    for f in range(n + 1):
        t = f / FPS
        lit = sep is not None and t >= sep                       # the Block E lights as it parts (never in the failure)
        for e in es:
            key_flame(e, f, (min(1.0, (t - sep) / 0.15) * (1 + 0.05 * math.sin(f * 3.3))) if lit else 0.0, 1.6)
        if tails:
            craft_models.key_molniya_tails(tails, f, max(0.0, t - sep - TAILS_AFTER) if sep is not None else 0.0)
        u = rs.parted(variant, t)
        back = -0.4 * u - 0.6 * u * u                            # the Block E's flame shoves the spent core back
        spin = math.radians(6) * u
        pivot = Vector((-12.0, 0, 0))
        keyed(core, f, Matrix.Translation((back, 0, 0)) @ Matrix.Translation(pivot) @ Quaternion(tumble, spin).to_matrix().to_4x4()
              @ Matrix.Translation(-pivot) @ c0)
        keyed(be, f, Matrix.Translation((0.5 * u * u, 0, 0)) @ b0)
    bpy.context.scene.frame_set(0)
    for k, h in enumerate([bpy.data.objects["r7-lfairing-a"], bpy.data.objects["r7-lfairing-b"]]):
        h0 = h.matrix_basis.copy()
        when = DP_CONE
        side = 1 if k == 0 else -1
        base_z = CONE_BASE - r7.FAIRING_BASE
        pin = Vector((side * h.get("pin_x", 0.0), 0, base_z))      # (the user's Molniya: each half on its hinge, out on +-X)
        h.rotation_mode = "QUATERNION"
        for f in range(n + 1):
            u = max(0.0, f / FPS - when)
            h.matrix_basis = Matrix.Translation((side * (0.7 * u + 0.5 * u * u), 0, 0.2 * u)) @ Matrix.Translation(pin) \
                @ Matrix.Rotation(side * (math.radians(70) * min(1.0, u / 0.8) + math.radians(25) * u), 4, "Y") \
                @ Matrix.Translation(-pin) @ h0
            h.keyframe_insert("location", frame=f)
            h.keyframe_insert("rotation_quaternion", frame=f)
    space_fx.gas(pcol, "sep", Vector((0.2, 0, 0)), int(round((sep if sep is not None else rs.SEPARATE["success"]) * FPS)), n,
                 count=10 if sep is not None else 4, reach=1.6 if sep is not None else 0.6, size=0.35)
    for f in range(n + 1):
        t = f / FPS
        bpy.context.scene.frame_set(f)
        dx = be.matrix_world.translation.x - b0.translation.x
        cam_keys(cam, f, Vector((0.5 + 0.6 * dx, -15.0, 3.0)), Vector((1.5 + 0.8 * dx, 0, 0.0)))
    blur()


TP_FIRE, TP_SHORT, TP_END, TP_LET, TP_OPEN = 1.5, 2.9, 3.8, 4.4, 4.8     # the burn from 0.5 s before the first reveal
TPI_D = {"success": 9.0, "glitch": 9.0, "failure": 6.0}   # the model's TPI: 3 s longer where it unfolds (as Ranger's); the
# drawn timing (reveal, cues) kept
L2_SPIN = 0.7       # the model's sphere springs straight out of its basket's well (its tapes' drums 0.56 m down in it), then turns
L2_WHIPS = (5.0, 1.0)       # its whips swing out (from, over)
L2_TAPES = (6.2, 1.6)       # then its two tapes unroll, out and down: 1.8 m out by then, their 1.46 m drop clear of the basket
L2_CAM = Vector((1.3, -4.6, 1.1))   # the camera closes in to here off the sphere as it unfolds


def build_tpi(variant, n):
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.3, 200.0)
    globe, air = rs.space(2.5e5, (5.0, 110.0))
    biosat_return.earth_turn(globe, air, n, math.radians(0.065) * 6)
    cam = style_tests.camera(location=(0.0, -12.0, 2.5), target=(3.0, 0, 0.0), lens=30)
    cam.data.clip_start, cam.data.clip_end = 0.5, 2.0e7
    root = stack()
    model = l2_model()
    for o in list(bpy.data.objects):           # hidden, not deleted: the core is the Block E's parent
        if o.type == "MESH" and (o.name.startswith("r7-core") or o.name.startswith("r7-lfairing") or o.name.startswith("r7-blocke-truss")):
            o.hide_render = True
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    e = blocke_flame(excol)
    fired = variant != "failure"
    end = TP_SHORT if variant == "glitch" else TP_END
    r0 = root.matrix_world.copy()
    bpy.context.view_layer.update()
    base = (globe.matrix_world.copy(), air.matrix_world.copy())
    for f in range(n + 1):
        t = f / FPS
        on = fired and TP_FIRE <= t < end
        key_flame(e, f, (min(1.0, (t - TP_FIRE) / 0.1) * (1 + 0.05 * math.sin(f * 3.3))) if on else 0.0, 1.6)
        b = max(0.0, min(t, end) - TP_FIRE) if fired else 0.0
        push = 0.5 * 2.5 * b * b + (2.5 * (end - TP_FIRE) * max(0.0, t - end) if fired and t > end else 0.0)
        keyed(root, f, Matrix.Translation((push * 0.3, 0, 0)) @ r0)
        earth.key_moved(globe, air, Vector((0, 0, -1.2e4 * b * b)), f, base)
    lp = bpy.data.objects["r7-luna"]
    if variant != "failure":
        sc = bpy.context.scene
        sc.frame_set(0)
        rel = r0.inverted() @ unparent(lp)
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
                turn = max(0.0, t - TP_LET - (L2_SPIN if model else 0.0))
                m = Matrix.Translation(((v_stack + 1.0) * (t - (fl - 1) / FPS), 0, 0)) @ let_m @ Matrix.Rotation(math.radians(20) * turn, 4, "Z")
            keyed(lp, f, m)
        if model:
            e2a = bpy.data.objects.get("r7-luna-model-L3_Probe") is not None    # (the user's Luna 3: the same unfolding)
            for f in range(n + 1):
                t = f / FPS
                (craft_models.luna3_set if e2a else craft_models.luna2_set)(
                    "r7-luna-model-", smooth((t - L2_WHIPS[0]) / L2_WHIPS[1]), smooth((t - L2_TAPES[0]) / L2_TAPES[1]), frame=f)
        for w in (luna_probe.whips("r7-luna") if WHIPS and not model else []):
            for f in range(n + 1):
                u = smooth((f / FPS - TP_OPEN) / 1.0)
                w.rotation_euler.y = luna_probe.FOLDED * (1 - u) + luna_probe.OPEN * u
                w.keyframe_insert("rotation_euler", frame=f)
        space_fx.gas(pcol, "let", let_m.translation, fl, n, count=6, reach=0.6, size=0.12)
    x0 = r0.translation.x
    close = model and variant != "failure"
    for f in range(n + 1):
        bpy.context.scene.frame_set(f)
        dx = root.matrix_world.translation.x - x0
        loc, aim = Vector((0.0 + dx * 0.9, -12.0, 2.5)), Vector((3.0 + dx * 0.95 + 1.5 * smooth((f / FPS - TP_LET) / 1.5), 0, 0.0))
        if close:
            k = smooth((f / FPS - TP_LET - 0.3) / 3.0)
            p = lp.matrix_world.translation
            loc, aim = loc.lerp(p + L2_CAM, k), aim.lerp(p, k)
        cam_keys(cam, f, loc, aim)
    blur()


CLIPS_OF = {"deploy": f"{PREFIX}-deployment", "tpi": f"{PREFIX}-tpi", "coast": f"{PREFIX}-trans-lunar-coast",
            "approach": f"{PREFIX}-lunar-approach", "impact": f"{PREFIX}-lunar-impact"}
BUILD = {"deploy": build_deploy, "tpi": build_tpi, "coast": rs.build_coast, "approach": rs.build_approach, "impact": rs.build_impact}


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            d = rs.deploy_sidecar(clip, v) if which == "deploy" else dict(rs.drawn(clip, v), duration=durations(which, clip)[v])
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def durations(which, clip):
    """The clip's lengths: the drawn ones, the TPI's own with the user's Luna 2 (Luna 2's clip only: venera7_space.py runs
    this module's main with its own TPI in BUILD, and its prefix)."""
    if which == "tpi" and L2 and BUILD["tpi"] is build_tpi and clip == f"{PREFIX}-tpi":
        return dict(TPI_D)
    return rs.D(clip)


def main(which):
    clip = CLIPS_OF[which]
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(durations(which, clip)[variant] * FPS))
    shots = rs.shots_of(which, variant)

    def build(shot):
        sc.frame_start, sc.frame_end = 0, n
        if which == "impact":
            rs.build_impact(variant, n, shot)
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
