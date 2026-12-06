"""The Soyuz's Earth-orbit clips (shots/soyuz.md): the 7K-L1's tests (`soyuz-l1-deployment`, `-suborbital-flight`,
`-earth-orbit`, `-duration-level-i`, `-reentry-preparations`, `-reentry-trim`, `-retrofire`, `-modules-separation`) and the
Soyuz family's `soyuz-descent` and `soyuz-landing-and-recovery`, from builders that fit:
- mercury_space.py's capsule clips (the same drawn timings) with the Soyuz (soyuz.py) through its hooks; its retrofire the
  main engine's own: one burn 1.0 to 4.4 s; glitch: it cuts out at 2.4 and relights at 2.9, to 5.2; failure: it cuts out at
  2.6 for good;
- vostok_flight.py's modules separation (the descent module from the service module; the same drawn timings), descent (in
  the air: the landing its own clip) and soft landing (the descent module's engines firing under the heat shield just
  before the touch), through its `SEP_SHIP` and `lander` hooks (`LW_SOYUZ`);
- the deployment: the L1 from its upper stage (Zond 5's Block D), the bolts at 1.0 s in every variant, parting at 1.8 (the fork); glitch: they hold, a second try (2.3)
  parts it; failure: it never parts.

    blender -b --python assets-raw/3d/scripts/sz_<which>.py -- <variant> [first last] [--still t]     (LW_SOYUZ set there)
    blender -b --python assets-raw/3d/scripts/soyuz_space.py -- --sidecars
"""
import json
import math
import os
import sys
from pathlib import Path

KIND = os.environ.setdefault("LW_SOYUZ", "l1")
os.environ.setdefault("LW_PROTON", "lk700" if KIND == "lk700" else "l1")    # (the LK-700 rides a plain fairing's payload hook)

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import launch_clip  # noqa: E402
import mercury_space as ms  # noqa: E402
import ranger_space as rs  # noqa: E402
import soyuz  # noqa: E402
import space_fx  # noqa: E402
import style_tests  # noqa: E402
import vostok_flight as vf  # noqa: E402

FPS = 30
smooth = launch_clip.smooth
PREFIX = {"l1": "soyuz-l1", "lok": "soyuz-lok", "lk700": "lk-700"}.get(KIND, "soyuz")
SHIP = "lk7" if KIND == "lk700" else "soyuz"              # the craft's root object


STAGE = {"sm": True, "om": True}           # what is still on (the LOK's jettisons drop the service module, then the orbital module)


def craft(col, name="soyuz"):
    if KIND == "lk700":
        import lk700
        root = lk700.build(col, name="lk7")
        if not STAGE["sm"]:                               # (the landing stage, its retro pack, gone)
            for o in [bpy.data.objects["lk7-landing"]] + list(bpy.data.objects["lk7-landing"].children_recursive):
                o.hide_render = True
        return root
    root, dm, sm, om = soyuz.build(col, KIND, name=name)
    for part, obj in (("sm", sm), ("om", om)):
        if obj is not None and not STAGE[part]:
            for o in [obj] + list(obj.children_recursive):
                o.hide_render = True
    return root


ms.CRAFT = craft
ms.JET_AT = Vector((1.15, 0.0, 2.4))
ms.CAM_SCALE = 1.9
ms.RETROS = ["soyuz-engine"]
ms.RETRO_SIZE = (0.4, 4.0)
ms.PACK = "soyuz-sm"
ms.RV_SIDE = 3.8                                          # (the joint flight's overshoot passes clear of a 2.9 m craft)
if KIND == "lok":
    ms.CAM_SCALE = 2.6
if KIND == "lk700":
    import lk700
    ms.CAM_SCALE = 2.8
    ms.RETROS = ["lk7-engine"]
    ms.RETRO_SIZE = (0.45, 4.5)
    ms.PACK = "lk7-landing"
    ms.JET_AT = Vector((1.5, 0.0, 6.0))

    def _lk7_rv(col, rv):
        """The capsule for the re-entry: its heat shield 1.3 m out along the rv's +Z."""
        root = lk700.build(col, rv, name="lk7")
        for nm in ("lk7-landing", "lk7-return"):
            for o in [bpy.data.objects[nm]] + list(bpy.data.objects[nm].children_recursive):
                o.hide_render = True
        root.location = (0, 0, 1.3 + lk700.CAPSULE_AT)
        root.rotation_euler = (math.pi, 0, 0)
        if lk700.craft_models.LK700_ON:
            lk700.craft_models.lk700_fold("lk7")
        return root
    ms.RV_CRAFT = _lk7_rv
    ms.RV_TOP = lk700.CAP_H
    ms.SHIELD_R = lk700.CAP_R


def _sep_ship():
    """The Soyuz along +X for the modules' separation: the descent module in front, the service module behind."""
    if KIND == "lk700":                                   # the capsule from the return stage (the landing stage long gone)
        import lk700
        root = lk700.build(common.collection("vostok"), name="lk7")
        root.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y")
        for o in [bpy.data.objects["lk7-landing"]] + list(bpy.data.objects["lk7-landing"].children_recursive):
            o.hide_render = True
        if lk700.craft_models.LK700_ON:
            lk700.craft_models.lk700_fold("lk7")
        bpy.context.view_layer.update()
        return root, bpy.data.objects["lk7-capsule"], bpy.data.objects["lk7-return"], lk700.CAPSULE_AT
    root, dm, sm, om = soyuz.build(common.collection("vostok"), KIND)
    root.matrix_world = Matrix.Rotation(math.radians(90), 4, "Y")
    bpy.context.view_layer.update()
    if om is not None:                                   # the orbital module gone already (its own separation clip) *(the 2D
        for o in [om] + list(om.children_recursive):     # clips drop both together; the two-way split is left out)*
            o.hide_render = True
    return root, dm, sm, dm.location.z - 0.05            # (soyuz.SM for ours; Zond 5's model's heat shield is lower)


vf.SEP_SHIP = _sep_ship


def _retro(variant):
    return [{"success": [(1.0, 4.4)], "glitch": [(1.0, 2.4), (2.9, 5.2)], "failure": [(1.0, 2.6)]}[variant]]


def build_retrofire(variant, n):
    def att(v, t):
        return ms.RETRO_M.copy()
    ms.orbit_clip(variant, n, att, {}, retro=_retro)


def build_deorbit(variant, n):
    """No preparations before it: the thrusters turn it base first (0.3, 1.6 s), the engine burns from 2.2 s. Glitch: it cuts
    out at 3.4 and relights at 3.9. Failure: it cuts out at 3.8 for good."""
    def att(v, t):
        u = smooth((t - 0.3) / 1.6)
        return Matrix.Rotation(math.radians(140) * (1 - u), 4, "Z") @ ms.RETRO_M
    def burn(v):
        return [{"success": [(2.2, 5.2)], "glitch": [(2.2, 3.4), (3.9, 5.8)], "failure": [(2.2, 3.8)]}[v]]
    ms.orbit_clip(variant, n, att, {"success": [0.3, 1.6], "glitch": [0.3, 1.6], "failure": [0.3, 1.6]}, retro=burn)


def build_jettison(variant, n):
    """The burn done, the service module (with its engine unit) let go (1.15 s, at the fork); glitch: a second try (2.8); failure:
    it holds."""
    ms.orbit_clip(variant, n, ms.hold(ms.RETRO_M), {}, jettison=lambda v: {"success": 1.15, "glitch": 2.8, "failure": None}[v],
                  jettison_obj=ms.PACK)


def build_om_sep(variant, n):
    """The orbital module let go off the nose (1.15 s: the latches fire at 0.8 in every variant), drifting ahead; glitch: one latch holds, a second try (2.8) frees it;
    failure: it holds, and the capsule rocks as it reaches the air (3.2)."""
    ms.JETTISON_DIR = Vector((0, 0, 1))
    def att(v, t):
        m = ms.RETRO_M.copy()
        if v == "failure" and t > 3.2:
            m = Matrix.Rotation(math.radians(9) * smooth((t - 3.2) / 0.5) * math.sin(5.0 * (t - 3.2)), 4, "Y") @ m
        return m
    ms.orbit_clip(variant, n, att, {}, jettison=lambda v: {"success": 1.15, "glitch": 2.8, "failure": None}[v], jettison_obj="soyuz-om")


def build_rendezvous(variant, n):
    """Two LOKs nose to nose (the automatic rendezvous): the chaser comes in, brakes (1.4 s) and holds a few metres off by 2.0.
    Glitch: holding, it drifts back and down (2.2), a puff (3.0) brings it back by 4.0. Failure: the same drift, and the puff
    is a sputter: it drifts on, out of reach."""
    import gemini_space as gs
    ms.CRAFT = craft                                      # (gemini_space's import hooks its own Gemini in)
    cap, globe, air = ms.capsule_scene(1.6e5)
    tgt = soyuz.build(common.collection("sb"), KIND, name="sb")[0]
    tgt.matrix_world = Matrix.Rotation(math.radians(-90), 4, "Y")
    nose = soyuz.SM + 0.05 + soyuz.DM_H + 0.05 + 3.2
    front = -nose
    pcol = common.collection("puffs")
    for f in range(n + 1):
        t = f / FPS
        gap = 6.0 + 40.0 * (1 - smooth(t / 2.0))
        z = 0.0
        if variant != "success" and t > 2.2:
            d = smooth((t - 2.2) / 0.8) * (t - 2.2)
            if variant == "glitch":
                d *= 1 - smooth((t - 3.0) / 1.0)
            else:
                d = (t - 2.2) * (0.6 + 0.4 * smooth((t - 3.0) / 0.5)) * 1.6
            gap += 2.0 * d
            z = -0.8 * d
        gs.chaser_at(cap, f, front - nose - gap, 0.0, z)
    times = [0.2, 1.4] + ([3.0] if variant != "success" else [])
    for k, tp in enumerate(times):
        if variant == "failure" and k == 2:
            space_fx.gas(pcol, "sputter", Vector((front - nose - 8.0, -1.2, -1.2)), int(round(tp * FPS)), n, count=2, reach=0.2, size=0.06)
            continue
        gs.puff(pcol, cap, int(round(tp * FPS)), n, Vector((1 if k else -1, 0, 0)), 60 + k)
    gs.pair_camera(Vector((front - 10.0, -30.0, 7.0)), Vector((front - 6.0, 0, 0.0)), n)


# --- two of them docking (the 7K-OK's Kosmos 186/188 and Soyuz 4/5): gemini_space.py's stories, the same drawn timings ---

def soyuz_pair():
    """The target at the origin, its docking drogue toward -X; the chaser (`craft`) keyed by the clip, nose along +X.
    Returns (chaser, front, nose): `front` the target's docking face, `nose` the chaser's from its root."""
    ms.CRAFT = craft
    cap, globe, air = ms.capsule_scene(1.6e5)
    tgt = soyuz.build(common.collection("sb"), KIND, name="sb")[0]
    bpy.context.view_layer.update()
    nose = max((o.matrix_world @ Vector(c)).z for o in tgt.children_recursive         # (measured: the probe's tip)
               if o.type == "MESH" and not o.hide_render for c in o.bound_box) - tgt.matrix_world.translation.z
    tgt.matrix_world = Matrix.Rotation(math.radians(-90), 4, "Y")
    return cap, -nose, nose


def build_target_approach(variant, n):
    """Closing on the target (40 m to 6 m), braking. Glitch: closing too fast, a hard brake stops it short. Failure: it can't
    brake and slides past."""
    import gemini_space as gs
    cap, front, nose = soyuz_pair()
    pcol = common.collection("puffs")
    for f in range(n + 1):
        t = f / FPS
        gap = 6.0 + 34.0 * (1 - smooth(t / 3.2))
        y = 0.0
        if variant == "glitch" and t > 1.9:
            gap = max(4.0, 6.0 + 34.0 * (1 - smooth(1.9 / 3.2)) - 14.0 * smooth((t - 1.9) / 0.9))
        if variant == "failure" and t > 1.9:
            gap = 6.0 + 34.0 * (1 - smooth(1.9 / 3.2)) - 9.0 * (t - 1.9)
            y = 3.5 * smooth((t - 1.9) / 1.0)
        gs.chaser_at(cap, f, front - nose - gap, y, 0.0)
    for k, tp in enumerate([0.2] + ([2.4] if variant != "success" else [])):
        gs.puff(pcol, cap, int(round(tp * FPS)), n, Vector((1 if k else -1, 0, 0)), 80 + k)
    gs.pair_camera(Vector((front - 14.0, -30.0, 7.0)), Vector((front - 7.0, 0, 0.0)), n)


def build_docking(variant, n):
    """Probe into drogue (contact 1.8 s). Glitch: it bounces off and goes in again. Failure: contact, then it backs away."""
    import gemini_space as gs
    cap, front, nose = soyuz_pair()
    pcol = common.collection("puffs")
    for f in range(n + 1):
        t = f / FPS
        gap = 5.0 * (1 - smooth(t / 1.8))
        if variant == "glitch" and t > 1.8:
            gap = 0.6 * math.sin(math.pi * min(1.0, (t - 1.8) / 1.0))
        if variant == "failure" and t > 1.8:
            gap = 1.6 * smooth((t - 2.4) / 1.4) + 1.0 * max(0.0, t - 3.2)
        gs.chaser_at(cap, f, front - nose - gap, 0.0, 0.0)
    for k, tp in enumerate([0.4] + ([2.4] if variant != "success" else []) + ([3.2] if variant == "failure" else [])):
        gs.puff(pcol, cap, int(round(tp * FPS)), n, Vector((-1 if k == 0 else 1, 0, 0)), 90 + k)
    gs.pair_camera(Vector((front - 6.0, -18.0, 4.5)), Vector((front - 3.0, 0, 0.0)), n)


def build_undocking(variant, n):
    """The latches let go (0.8 s), a puff (0.9), the chaser backs off. Glitch: they hold; the second try (2.33) works. Failure:
    they hold again: it jerks and stays (lunar_gemini_space.py's undocking)."""
    import gemini_space as gs
    import lunar_gemini_space as lgs
    cap, front, nose = soyuz_pair()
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
    for tp in lgs.UD[variant]:
        space_fx.gas(pcol, f"latch{tp}", Vector((front, 0, 0)), int(round(tp * FPS)), n, count=4, reach=0.4, size=0.1)
    gs.pair_camera(Vector((front - 6.0, -18.0, 4.5)), Vector((front - 3.0, 0, 0.0)), n)


def build_rv_approach(variant, n):
    """The chaser's burn closing on the target (drawn nearer). Glitch: the burn short, it stops farther off. Failure: it
    drifts away (gemini_space.py's)."""
    import gemini_space as gs
    cap, front, nose = soyuz_pair()
    pcol = common.collection("puffs")
    for f in range(n + 1):
        t = f / FPS
        gap = 70.0 - 55.0 * smooth(t / 2.6)
        if variant == "glitch" and t > 2.1:
            gap = 70.0 - 55.0 * smooth(2.1 / 2.6) - 4.0 * smooth((t - 2.1) / 1.0)
        if variant == "failure" and t > 2.1:
            gap = 70.0 - 55.0 * smooth(2.1 / 2.6) + 6.0 * (t - 2.1) ** 1.5
        gs.chaser_at(cap, f, front - nose - gap, 3.0, 0.8)
    for k, tp in enumerate((0.3, 0.9, 1.5)):
        gs.puff(pcol, cap, int(round(tp * FPS)), n, Vector((-1, 0, 0)), 60 + k)
    gs.pair_camera(Vector((front - 38.0, -44.0, 10.0)), Vector((front - 24.0, 0, 0)), n)


DP_BOLTS, DP_PART, DP_RETRY = 1.0, 1.8, 2.3       # the bolts fire in every variant; the success parts at the fork (1.8 s)


def build_deploy(variant, n):
    """The L1 on its Block D (Zond 5's stack), the bolts at 1.0 s; the Block D falls back."""
    import zond5_flight as zf
    if KIND == "lk700":
        import lk700
        zf.PAYLOAD_BUILD = lambda col, parent: lk700.build(col, parent, name="lk7")
    vf.fresh()
    launch_clip.VOLUME_RANGE = (0.3, 200.0)
    cam = style_tests.camera(location=(4.0, -14.0, 2.0), target=(6.0, 0, 0.4), lens=30)
    globe, air = vf.space(2.0e5, (5.0, 90.0))
    vf.earth_turn(globe, air, n, math.radians(0.065) * 6)
    zf.orbit_stack()
    for o in list(bpy.data.objects):                     # the third stage long gone (hidden: the Block D hangs from it)
        if o.name.startswith("proton-s3") and o.type == "MESH":
            o.hide_render = True
    ship = bpy.data.objects[SHIP]
    bpy.context.view_layer.update()
    s0 = ship.matrix_world.copy()
    ship.parent = None
    ship.matrix_world = s0
    bd = bpy.data.objects["proton-blockd"]
    b0 = bd.matrix_world.copy()
    pcol = common.collection("puffs")
    go = {"success": DP_PART, "glitch": DP_RETRY, "failure": None}[variant]
    for f in range(n + 1):
        t = f / FPS
        u = 0.0 if go is None else max(0.0, t - go)
        rs.keyed(ship, f, Matrix.Translation((0.5 * u, 0, 0)) @ s0)
        rs.keyed(bd, f, Matrix.Translation((-0.2 * u, 0, 0)) @ b0 @ Matrix.Rotation(math.radians(6) * u, 4, "X"))
    JOINT = (s0 @ Vector((0, 0, 0))).to_3d()
    space_fx.gas(pcol, "bolts", JOINT, int(round(DP_BOLTS * FPS)), n, count=5, reach=0.8, size=0.25)   # every variant alike
    if variant == "glitch":
        space_fx.gas(pcol, "bolts2", JOINT, int(round(DP_RETRY * FPS)), n, count=8, reach=1.4, size=0.3)
    for f in range(n + 1):
        t = f / FPS
        rs.cam_keys(cam, f, Vector((4.0, -14.0, 2.0)) + Vector((0.3, -0.6, 0.1)) * t, Vector((6.0, 0, 0.4)) + Vector((0.3, 0, 0)) * t)
    vf.blur()


CLIPS_OF = {"deploy": f"{PREFIX}-blok-d-deployment" if KIND == "lok" else f"{PREFIX}-deployment",
            "deorbit": f"{PREFIX}-deorbit-burn", "jettison": f"{PREFIX}-retrofire-jettison",
            "omsep": f"{PREFIX}-orbital-module-separation", "joint": f"{PREFIX}-joint", "rendezvous": f"{PREFIX}-rendezvous", "duration2": f"{PREFIX}-duration-level-ii",
            "insertion": f"{PREFIX}-insertion", "reentry": f"{PREFIX}-reentry", "suborbital": f"{PREFIX}-suborbital-flight", "orbit": f"{PREFIX}-earth-orbit",
            "duration": f"{PREFIX}-duration-level-i", "prep": f"{PREFIX}-reentry-preparations", "trim": f"{PREFIX}-reentry-trim",
            "retrofire": f"{PREFIX}-retrofire", "target": f"{PREFIX}-target-approach", "docking": f"{PREFIX}-docking",
            "undocking": f"{PREFIX}-undocking", "rv_approach": f"{PREFIX}-rendezvous-target-approach"}
BUILD = {"deploy": build_deploy, "deorbit": build_deorbit, "jettison": build_jettison, "omsep": build_om_sep,
         "joint": ms.build_rendezvous, "rendezvous": build_rendezvous, "duration2": ms.build_duration, "insertion": lambda v, n: build_insertion(v, n),
         "reentry": ms.build_reentry, "suborbital": ms.build_suborbital, "orbit": ms.build_orbit, "duration": ms.build_duration,
         "prep": ms.build_reentry_prep, "trim": ms.build_trim, "retrofire": build_retrofire, "target": build_target_approach,
         "docking": build_docking, "undocking": build_undocking, "rv_approach": build_rv_approach}
VF = {"separate": f"{PREFIX}-modules-separation", "landing": "soyuz-descent", "soft": "soyuz-landing-and-recovery"}
if KIND == "lk700":
    VF = {"separate": "lk-700-modules-separation", "landing": "lk-700-descent-chutes", "soft": "lk-700-landing-and-recovery"}


def build_insertion(variant, n):
    """The rocket's last burn with the craft on it (lk_space.py's, the Block I standing in for the stage)."""
    import lk_space
    ms.CRAFT = craft
    lk_space.STACK_CAM[:] = [Vector((4.0, -30.0, 6.0)), Vector((4.0, 0, 0))]
    lk_space.build_insertion(variant, n)



def _vf_names():
    """vostok_flight's clips by the Soyuz's names (its own timings for the separation and descent; the drawn for the landing)."""
    for which, clip in VF.items():
        c, d, side, b = vf.CLIPS_OF[which] if which in vf.CLIPS_OF else vf.CLIPS_OF_ALL[which]
        vf.CLIPS_OF[which] = (clip, d, side if which != "soft" else (lambda v, c=clip: rs.drawn(c, v)), b)


ONLY = {"l1": ("deploy", "suborbital", "orbit", "duration", "prep", "trim", "retrofire"),
        "lok": ("deploy", "suborbital", "orbit", "duration", "prep", "trim", "retrofire", "deorbit", "jettison", "omsep", "joint",
                "rendezvous"),
        "lk700": ("deploy", "suborbital", "orbit", "duration", "duration2", "retrofire", "deorbit", "jettison", "insertion", "reentry")}


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS_OF.items():
        if which not in ONLY.get(KIND, CLIPS_OF):
            continue
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            d = __import__("biosat_return").reentry_sidecar(v) if which == "reentry" else rs.drawn(clip, v)
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)
    _vf_names()
    for which in VF:
        clip, d, side, b = vf.CLIPS_OF[which]
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            p.write_text(json.dumps(side(v), indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    if which == "omsep":                                  # (the service module long gone)
        STAGE["sm"] = False
    if which in VF:
        _vf_names()
        return vf.main(which)
    clip = CLIPS_OF[which]
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round(rs.D(clip)[variant] * FPS))
    if which == "reentry":                                # (biosat_return's own timing)
        import biosat_return
        n = int(round(biosat_return.RE_DURATION[variant] * FPS))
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
