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
        for f in range(n + 1):
            w = max(0.0, f / FPS - let)
            keyed(tt, f, Matrix.Translation((-(0.5 * w + 0.15 * w * w), 0, -0.1 * w)) @ m0 @ Matrix.Rotation(math.radians(14) * w, 4, "X"))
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
    """At the high point: tail first, a burn, nose first again."""
    cap, ga = scene(9.0e6)
    pcol = common.collection("puffs")
    excol = common.collection("exhaust")
    fl = burn_flames(excol, lg.ENGINES[TOP], 0.8)
    plan = {"success": [(2.0, 2.6)], "glitch": [(2.0, 2.2), (3.0, 3.4)], "failure": [(2.0, 2.2), (3.0, 3.3)]}[variant]
    back = {"success": (2.8, 4.0), "glitch": (3.6, 4.8), "failure": (3.6, 4.8)}[variant]
    rnd = random.Random(7)
    for f in range(n + 1):
        t = f / FPS
        a = math.pi * smooth((t - 0.6) / 1.2) - math.pi * smooth((t - back[0]) / (back[1] - back[0]))
        keyed(cap, f, Matrix.Rotation(a, 4, "Z") @ SIDE)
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
    return cap, tgt, -(lg.TT_L + lg.TT_CONE)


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


def build_reentry_prep(variant, n):
    """The direct-ascent craft turns for the reentry and lets its modules go (Gemini's equipment section's timing)."""
    def att(v, t):
        u = smooth((t - 0.8) / 1.8)
        m = Matrix.Rotation(math.radians(-34) * u, 4, "Y") @ ms.NOSE_UP
        return ms.hold(m, wob_from=3.0, tumble_from=2.9, settle=4.6)(v, t)
    ms.orbit_clip(variant, n, att, {"success": [0.8], "glitch": [0.8, 3.0, 3.7], "failure": [0.8, 3.3, 4.2]},
                  jettison=lambda v: gs.EQUIP_OFF[v], jettison_obj="gd-landing")


STACK = "-stack" if TOP == "da-stack" else ""          # (the direct-ascent craft on its hydrogen stage: its own clips)
CLIPS = {"ascent": f"{PREFIX}-ascent", "deploy": f"{PREFIX}-deployment{STACK}", "orbit": f"{PREFIX}-earth-orbit{STACK}", "hoi": f"{PREFIX}-hoi",
         "high": "gemini-high-orbit" if TOP == "gemini-transtage" else f"{PREFIX}-high-orbit",
         "return": "gemini-high-orbit-return" if TOP == "gemini-transtage" else f"{PREFIX}-return",
         "trim": f"{PREFIX}-trim", "insertion": f"{PREFIX}-insertion", "prep": f"{PREFIX}-reentry-preparations",
         "target": "transtage-target-approach", "docking": "transtage-docking", "docked_hoi": "gemini-transtage-docked-hoi",
         "undocking": "transtage-undocking"}
WHICH = {"gemini-transtage": ["ascent", "deploy", "orbit", "hoi", "high", "return"],
         "transtage": ["ascent", "deploy", "target", "docking", "docked_hoi", "undocking", "orbit"],
         "lpm": ["ascent", "deploy", "orbit", "hoi", "high", "trim", "return", "insertion"],
         "da": ["ascent", "deploy", "orbit", "hoi", "high", "trim", "return", "prep"],
         "eor": ["ascent", "deploy", "orbit", "insertion"],
         "da-stack": ["deploy", "orbit"], "da-asc": [], "lpm-centaur": ["orbit"]}[TOP]
ms.CLIPS_OF.clear()
ms.CLIPS_OF.update({w: CLIPS[w] for w in WHICH})
ms.BUILD.update({"orbit": ms.build_orbit, "hoi": build_hoi, "high": build_high_orbit, "trim": build_trim, "return": build_return,
                 "insertion": build_insertion, "prep": build_reentry_prep, "docked_hoi": build_docked_hoi, "undocking": build_undocking,
                 "target": lambda v, n: _with_transtage(gs.build_target_approach, v, n),
                 "docking": lambda v, n: _with_transtage(gs.build_docking, v, n)})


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
    if which == "prep":
        _gd_modules_together()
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
