"""The crewed LK test in Earth orbit with the LOK (#106; shots/lk.md): never flown, the rehearsal of the lunar sequence
(design.md §1.1): the LOK docked nose first on the LK's Kontakt plate, as they rode the N1.
- **insertion, deployment, Earth orbit** (`soyuz-lok-insertion-lk`, `-blok-d-deployment-lk`, `-earth-orbit-lk`): lk_space.py's
  and mercury_space.py's with the pair;
- **the crossings** (`soyuz-lok-transfer-to-lk`, `-from-lk`): out of the orbital module, along the outside to the LK's hatch
  and in (or back); glitch: it tumbles (2.2 s) and steadies itself on the rail (3.0); failure: its visor fogs (3.0) and it
  goes back the way it came;
- **the first engine test** (`lk-engine-test-undock`): the LOK backs off (0.3 s), the Blok E's three nozzles light (1.0),
  the backup's two shut down at 2.3, the main burns to 4.4; glitch: the main sputters (2.15 to 2.8) while the backup carries
  it; failure: both go out (2.7);
- **the check burn** (`lk-engine-test-check`): the main nozzle alone, 0.8 to 2.2 s; glitch: it sputters (0.95 to 1.6);
  failure: it goes out at 1.6; **the staging** (`lk-staging-check`): lk_space.py's;
- **the LOK docking with the ascent stage** (`soyuz-lok-docking-lk`): gemini_space.py's docking with the LOK as the chaser and
  the ascent stage's plate as the target; **undocking** (`soyuz-lok-undocking-lk`): the latches at 0.8 s; glitch: a second try
  (2.2); failure: they hold, and the pair tumbles.

    blender -b --python assets-raw/3d/scripts/lkc_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/lk_crew.py -- --sidecars
"""
import json
import math
import os
import random
import sys
from pathlib import Path

os.environ["LW_SOYUZ"] = "lok"

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import astronaut  # noqa: E402
import common  # noqa: E402
import gemini  # noqa: E402
import gemini_space as gs  # noqa: E402
import launch_clip  # noqa: E402
import lk  # noqa: E402
import lk_space  # noqa: E402
import mercury_space as ms  # noqa: E402
import ranger_space as rs  # noqa: E402
import soyuz  # noqa: E402
import space_fx  # noqa: E402

FPS = 30
smooth = launch_clip.smooth
keyed = rs.keyed
PLATE = lk.H_LPU + lk.H_E + lk.CAB_R * 0.85 + lk.CAB_R * 0.88 + 0.05      # the Kontakt plate's top above the LK's base
PROBE = soyuz.SM + 0.05 + soyuz.DM_H + 0.05 + 3.2                       # the LOK's probe tip ahead of its root
if lk.craft_models.L3LK_ON:                                               # (the user's LK and LOK: the probe 6 cm into the plate)
    PLATE = lk.craft_models.LKM_PLATE
    PROBE = lk.craft_models.LOKM_TIP - lk.craft_models.LOKM_AT - 0.06
STATE = {"lpu": True}


def pair(col, name="pair"):
    """The LK upright, the LOK upside down on its plate; the root at the LK's base."""
    root = common.empty(name, col)
    lk.build(col, root)
    if not STATE["lpu"]:
        for o in [bpy.data.objects["lk-lpu"]] + list(bpy.data.objects["lk-lpu"].children_recursive):
            o.hide_render = True
    lok, dm, sm, om = soyuz.build(col, "lok", root)
    lok.matrix_basis = Matrix.Translation((0, 0, PLATE + PROBE)) @ Matrix.Rotation(math.pi, 4, "X")
    return root


def use_pair():
    ms.CRAFT = lambda col, name="pair": pair(col, name)
    ms.CAM_SCALE = 4.2
    ms.JET_AT = Vector((1.25, 0.0, lk.H_LPU + lk.H_E + 0.6))
    lk_space.STACK_CAM[:] = [Vector((3.0, -30.0, 6.0)), Vector((5.0, 0, 0))]


def build_insertion(variant, n):
    use_pair()
    lk_space.build_insertion(variant, n)


def build_deploy(variant, n):
    use_pair()
    lk_space.build_deploy(variant, n)


def build_orbit(variant, n):
    use_pair()
    ms.build_orbit(variant, n)


# --- the crossings ----------------------------------------------------------------------------------

def crossing_scene(n):
    cap, globe, air = ms.capsule_scene(1.8e5)
    keyed(cap, 0, Matrix.Rotation(math.radians(90), 4, "Y"))           # the pair lying along +X, the LOK forward
    bpy.context.view_layer.update()
    om = bpy.data.objects["soyuz-om"]
    lok_hatch = (om.matrix_world @ Vector((0.0, -1.2, 1.05))).to_3d()
    hp = bpy.data.objects.get("soyuz-om-hatchpt")                     # (the 7K-OK's model: its hatch's opening)
    if hp is not None:
        lok_hatch = hp.matrix_world.translation.copy()
    lk_hatch = bpy.data.objects["lk-hatch"].matrix_world.translation.copy()
    return cap, lok_hatch, lk_hatch


CROSS_OFF = 3.2         # how far off the pair's axis (toward the camera) the cosmonaut drifts (clear of the LK's widest)
CROSS_SPAN = (0.12, 0.88)   # the stretch of that line the drift covers (it never reaches either hatch)


def build_transfer(variant, n, back=False):
    """A crossing: the cosmonaut already out, drifting slowly along the outside, well off the hull, from the LOK's end to the
    LK's (right to left; coming back, left to right), the viewer's imagination doing the rest (the user, 2026-12-09: it
    popped out of the LOK and through the hull into the LK). Glitch: it tumbles at 2.2 s, steadied by 3.0, and drifts on,
    late; failure: its visor fogs (3.0) and it drifts back the way it came."""
    STATE["lpu"] = not back                                   # (coming back, the ascent stage alone: the landing unit left behind)
    ms.CRAFT = lambda col, name="pair": pair(col, name)
    cap, a, b = crossing_scene(n)
    if back:
        a, b = b, a
    ecol = common.collection("eva")
    w = astronaut.build(ecol, suit=astronaut.DEFAULT_SUIT or astronaut.SOVIET_EVA_SUIT)
    tt = gs.tether(common.collection("tether"))
    import voskhod_eva as ve
    fg = ve.fog(ecol, w)
    bpy.context.view_layer.update()
    axis = cap.matrix_world.translation                       # (the pair along +X through its root)
    dur = n / FPS
    head = Matrix.Rotation(math.radians(90 if back else -90), 4, "Y")      # (head first, the way it drifts)

    def along(x):
        p = a.lerp(b, CROSS_SPAN[0] + (CROSS_SPAN[1] - CROSS_SPAN[0]) * x)
        return Vector((p.x, axis.y - CROSS_OFF, axis.z + 0.4))

    for f in range(n + 1):
        t = f / FPS
        te = t
        if variant == "glitch" and t > 2.2:                   # held while it tumbles, then on, late
            te = 2.2 + max(0.0, t - 3.4)
        x = 0.5 * te / dur + 0.5 * smooth(te / dur)
        at = along(x) + Vector((0, 0, 0.06 * math.sin(t * 1.2)))
        tumble = 0.0
        if variant != "success" and t > 2.2:
            tumble = math.radians(70) * smooth((t - 2.2) / 0.5) * (1 - smooth((t - 2.8) / 0.6))
        if variant == "failure" and t > 3.4:                  # back the way it came
            x0 = 0.5 * 3.4 / dur + 0.5 * smooth(3.4 / dur)
            at = along(x0 * (1 - 0.8 * smooth((t - 3.4) / (dur - 3.4)))) + Vector((0, 0, 0.06 * math.sin(t * 1.2)))
        m3 = Matrix.Rotation(tumble, 4, Vector((0.3, 0.2, 1.0)).normalized()) @ Matrix.Rotation(math.radians(8) * t, 4, "X") @ head
        ve.key_walker(w, f, at, m3, False)
        astronaut.pose("eva", f, t, "float")
        ve.key_line(tt, f, a, ve.waist(at, m3))
        fg.hide_render = not (variant == "failure" and t >= 3.0)
        fg.keyframe_insert("hide_render", frame=f)
    mid = (a + b) / 2
    mid = Vector((mid.x, axis.y, axis.z))
    gs.pair_camera(mid + Vector((1.5, -13.0, 3.0)), mid + Vector((0, -2.0, 0.2)), n)


def crossing_sidecar(d):
    """A crossing's timings with no hatch opening (it starts outside)."""
    return dict(d, cues=[c for c in d["cues"] if c["sound"] != "hatch-open"])


# --- the engine tests --------------------------------------------------------------------------------

def burn_test(variant, n, light, backup_off, off, sputter, out, undock=False, backup=True):
    """The Blok E's burn: the main nozzle (and the backup's two, if `backup`, until `backup_off`) lit at `light` to `off`. A
    glitch's main sputters from `sputter` to its end + 0.65 s (the backup carrying it); a failure's goes out at `out`."""
    if undock:
        ms.CRAFT = lambda col, name="pair": pair(col, name)
    cap = lk_space.lander_scene(n)
    excol = common.collection("exhaust")
    pcol = common.collection("puffs")
    main = lk_space.flame(excol, bpy.data.objects["lk-main"], 0.32, 5.0, "lk-flame-main")
    backs = [lk_space.flame(excol, bpy.data.objects[f"lk-backup{k}"], 0.16, 3.0, f"lk-flame-b{k}") for k in range(2)] if backup else []
    lok = bpy.data.objects.get("soyuz")
    if lok is not None:
        bpy.context.view_layer.update()
        l0 = lok.matrix_world.copy()
        lok.parent = None
        lok.matrix_world = l0
    rnd = random.Random(8)
    h, v, hs = 0.0, 0.0, []
    pos, vel, ps = Vector(), Vector(), []                     # (undocking: the LK's path, turned away from the LOK)
    for f in range(n + 1):
        t = f / FPS
        km = 1.0 if light <= t < off else 0.0
        kb = 1.0 if backup and light <= t < backup_off else 0.0
        if variant != "success" and t >= sputter:
            if variant == "glitch":
                km = (0.2 + 0.6 * rnd.random()) if t < sputter + 0.65 else km
                kb = 1.0 if backup and t < sputter + 1.05 else 0.0
            else:
                km = (0.2 + 0.6 * rnd.random()) if t < out else 0.0
                kb = kb if t < out else 0.0
        rs.key_flame(main, f, km * (1 + 0.04 * math.sin(f * 2.7)), 1.0)
        for b in backs:
            rs.key_flame(b, f, kb, 1.0)
        v += (2.0 * km + 0.6 * kb) / FPS
        h += v / FPS
        hs.append(h)
        if undock:                                            # it drops back from the plate, turns away, burns off sideways
            if t >= 0.3 and not vel.length:
                vel = Vector((0, 0, -UD_DROP))
            a = UD_TILT * smooth((t - 0.4) / 1.0)
            vel += Vector((-math.sin(a), 0, math.cos(a))) * (2.0 * km + 0.6 * kb) / FPS
            pos += vel / FPS
            ps.append(pos.copy())
            c = Vector((0, 0, UD_PIVOT))
            keyed(cap, f, Matrix.Translation(pos + c) @ Matrix.Rotation(-a, 4, "Y") @ Matrix.Translation(-c))
        else:
            keyed(cap, f, Matrix.Translation((0, 0, h)))
        if lok is not None:                                   # the LOK backs off and away above it
            w = max(0.0, t - 0.3)
            keyed(lok, f, Matrix.Translation((0.25 * w, 0, 0.9 * w + 0.15 * w * w)) @ l0)
    if lok is not None:
        space_fx.gas(pcol, "release", Vector((0, 0, PLATE)), int(round(0.3 * FPS)), n, count=5, reach=0.6, size=0.15)
    if undock:                                                # (along with it, drawn back: both in view)
        at = lambda t: ps[min(int(round(t * FPS)), n)]
        lk_space.lander_camera(n, lambda t: 0.5 * at(t).z, lambda t: 6.0 + 0.45 * abs(at(t).x),
                               shift=lambda t: Vector((0.5 * at(t).x, 0, 0)))
    else:
        lk_space.lander_camera(n, lambda t: hs[min(int(round(t * FPS)), n)])


UD_TILT = math.radians(65)   # the first engine test: the LK turns this far away from the LOK before its burn carries it off
UD_DROP = 0.35               # (m/s) the release's push back from the LOK's plate
UD_PIVOT = 2.6               # its turn about this height (the LK's middle): its top swings away from the plate


def build_engine_undock(variant, n):
    burn_test(variant, n, 1.0, 2.3, 4.4, 2.15, 2.7, undock=True)


def build_engine_check(variant, n):
    burn_test(variant, n, 0.8, 0.8, 2.2, 0.95, 1.6, backup=False)


def build_staging(variant, n):
    lk_space.build_staging(variant, n)


# --- docking with the ascent stage, and undocking -------------------------------------------------------

def lok_craft(col, name="soyuz"):
    root, dm, sm, om = soyuz.build(col, "lok", name=name)
    return root


WHOLE = {"on": False}                                     # the whole LK, its landing unit on (lk_moon_orbit.py's release)


def asc_pair(target="lk"):
    """gemini_space.pair_scene's: the ascent stage, its plate toward -X, at the origin; the LOK the chaser."""
    ms.CRAFT = lok_craft
    cap, globe, air = ms.capsule_scene(1.6e5)
    tgt = lk.build(common.collection("lk"), legs=WHOLE["on"])
    for o in [bpy.data.objects["lk-lpu"]] + list(bpy.data.objects["lk-lpu"].children_recursive) if not WHOLE["on"] else []:
        o.hide_render = True
    tgt.matrix_world = Matrix.Rotation(math.radians(-90), 4, "Y")
    bpy.context.view_layer.update()
    return cap, tgt, -PLATE


def build_docking(variant, n):
    gs.pair_scene = asc_pair
    gemini.CAPSULE_AT, gemini.CAP_H = 0.0, PROBE - 0.2          # (gemini_space's nose: the LOK's probe tip)
    gs.build_docking(variant, n)


def build_undocking(variant, n):
    cap, tgt, front = asc_pair()
    pcol = common.collection("puffs")
    go = {"success": 0.9, "glitch": 2.333, "failure": None}[variant]
    tumble = Vector((0.3, 0.2, 1.0)).normalized()
    for f in range(n + 1):
        t = f / FPS
        x = front - PROBE
        spin = Matrix()
        if go is not None and t > go:
            w = t - go
            x -= 0.35 * w + 0.05 * w * w
        if variant == "failure" and t > 2.4:                  # held together: the pair starts to turn
            spin = Matrix.Rotation(math.radians(12) * (t - 2.4) ** 2, 4, tumble)
        gs.chaser_at(cap, f, x, att=None)
        keyed(cap, f, spin @ cap.matrix_world)
        keyed(tgt, f, spin @ Matrix.Rotation(math.radians(-90), 4, "Y"))
    for k, tp in enumerate([0.9] + ([2.333] if variant != "success" else [])):
        gs.puff(pcol, cap, int(round(tp * FPS)), n, Vector((1, 0, 0)), 70 + k)
    for tp in ([0.8] + ([2.2] if variant != "success" else [])):
        space_fx.gas(pcol, f"latch{tp}", Vector((front, 0, 0)), int(round(tp * FPS)), n, count=4, reach=0.4, size=0.1)
    gs.pair_camera(Vector((front - 6.0, -20.0, 4.5)), Vector((front - 3.0, 0, 0.0)), n)


CLIPS_OF = {"insertion": "soyuz-lok-insertion-lk", "deploy": "soyuz-lok-blok-d-deployment-lk", "orbit": "soyuz-lok-earth-orbit-lk",
            "to_lk": "soyuz-lok-transfer-to-lk", "engine": "lk-engine-test-undock", "check": "lk-engine-test-check",
            "staging": "lk-staging-check", "docking": "soyuz-lok-docking-lk", "from_lk": "soyuz-lok-transfer-from-lk",
            "undocking": "soyuz-lok-undocking-lk"}
BUILD = {"insertion": build_insertion, "deploy": build_deploy, "orbit": build_orbit, "to_lk": build_transfer,
         "engine": build_engine_undock, "check": build_engine_check, "staging": build_staging, "docking": build_docking,
         "from_lk": lambda v, n: build_transfer(v, n, back=True), "undocking": build_undocking}


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            d = rs.drawn(clip, v)
            p.write_text(json.dumps(crossing_sidecar(d) if which in ("to_lk", "from_lk") else d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    clip = CLIPS_OF[which]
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
