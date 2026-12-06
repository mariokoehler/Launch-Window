"""Gemini EOR's lander test in Earth orbit (#118; shots/lunar-gemini.md): the stack (lunar_gemini.py's "eor": Gemini on its service
module, the Langley lander in its open bay, the flared skirt) after the pad and ascent (geo_*.py):
- **the crossings** (`gemini-eor-transfer-out`, `-back`): out of Gemini's hatch, along the outside to the lander in its bay (and
  back); glitch: it tumbles (2.2 s) and steadies itself (3.0), late; failure: its visor fogs (3.0) and it goes back;
- **the lander out** (`langley-deployment`): the latches at 0.8 s, a puff (0.9), it drifts out of its bay with the pilot aboard;
  glitch: they hold, a second try (2.2) frees it; failure: they hold; **cast off** at the end (`langley-cast-off`), empty;
- **the engine test and restart** (`langley-engine-test`, `langley-restart`): the lander alone, the Earth below, its engine
  lit 0.8 to 3.4 s (the restart a shorter burn, to 2.2), climbing; glitch: it sputters (0.95) and burns steadily from 1.6;
  failure: it goes out at 1.6;
- **back in** (`langley-docking`): into its bay (contact 1.8 s); glitch: it bounces out and goes in again (2.8); failure: it
  backs away;
- **the trunk let go** (`gemini-eor-modules-separation`): Gemini turns for the reentry and lets the whole trunk go (Gemini's
  equipment-section timing, 3.6 s; glitch 4.6; failure: it holds).

    blender -b --python assets-raw/3d/scripts/geo_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/eor_space.py -- --sidecars
"""
import json
import math
import os
import random
import sys
from pathlib import Path

os.environ["LW_TITAN_TOP"] = "eor"

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import astronaut  # noqa: E402
import common  # noqa: E402
import gemini_space as gs  # noqa: E402
import launch_clip  # noqa: E402
import lunar_gemini as lg  # noqa: E402
import lunar_gemini_space as lgs  # noqa: E402
import mercury_space as ms  # noqa: E402
import ranger_space as rs  # noqa: E402
import space_fx  # noqa: E402

FPS = 30
smooth = launch_clip.smooth
keyed = rs.keyed
SIDE = Matrix.Rotation(math.radians(90), 4, "Y")          # the stack's nose along +X
STATE = {"lander": True}


def stack_craft(col, name="stack"):
    root = common.empty("stack", col)
    lg.eor(col, root, lander=STATE["lander"])
    return root


def stack_scene(n):
    ms.CRAFT = stack_craft
    cap, globe, air = ms.capsule_scene(1.8e5)
    keyed(cap, 0, SIDE)
    import craft_models
    craft_models.eor_doors(1.0)                               # (the user's model: its bay's doors open)
    bpy.context.view_layer.update()
    return cap


def unparent_keep(o):
    m = o.matrix_world.copy()
    o.parent = None
    o.matrix_world = m
    return m


def walker(seated=None):
    import voskhod_eva as ve
    ecol = common.collection("eva")
    w = astronaut.build(ecol, suit="gemini")
    fg = ve.fog(ecol, w)
    return w, fg, ve


def camera_on(at, n, back=(2.0, -11.0, 3.5)):
    gs.pair_camera(at + Vector(back), at, n)


def build_transfer(variant, n, back=False):
    cap = stack_scene(n)
    hatch = bpy.data.objects["gm-hatch0"].matrix_world.translation.copy()
    seat = (bpy.data.objects["ll-seat"].matrix_world @ Vector((0, 0, 0.1))).to_3d()
    up = (bpy.data.objects["stack"].matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()   # the stack's local +X: out of the bay's side
    a, b = (seat, hatch) if back else (hatch, seat)
    w, fg, ve = walker()
    tt = ve.tether(common.collection("tether"))
    out = Vector((0, -1.0, 0)) * 1.4
    body = Matrix.Rotation(math.radians(-90), 4, "Y")
    for f in range(n + 1):
        t = f / FPS
        u = smooth((t - 1.0) / 1.6)
        at = a.lerp(b, u) + out * math.sin(math.pi * u)
        tumble = 0.0
        if variant != "success" and t > 2.2:
            u0 = smooth((2.2 - 1.0) / 1.6)
            stop = a.lerp(b, u0) + out * math.sin(math.pi * u0)
            tumble = math.radians(140) * (t - 2.2) * (1 - 0.9 * smooth((t - 3.0) / 0.8))
            at = stop
            if variant == "glitch" and t > 3.4:
                v = smooth((t - 3.4) / 1.4)
                at = stop.lerp(b, v) + out * 0.5 * math.sin(math.pi * v)
            if variant == "failure" and t > 3.4:
                at = stop.lerp(a, smooth((t - 3.4) / 1.4))
        arrive = {"success": 2.6, "glitch": 4.8, "failure": 99}[variant]
        hidden = (not back and t < 0.6) or (back and t > arrive) or (variant == "failure" and not back and t > 4.8)
        ve.key_walker(w, f, at, Matrix.Rotation(tumble, 4, Vector((0.3, 0.2, 1.0)).normalized()) @ body, hidden)
        astronaut.pose("eva", f, t, "climb")
        ve.key_line(tt, f, hatch, at + Vector((0, 0, 0.3)), hidden)
        fg.hide_render = not (variant == "failure" and t >= 3.0) or hidden
        fg.keyframe_insert("hide_render", frame=f)
    camera_on((hatch + seat) / 2, n, back=(1.0, -10.0, 3.0))


def lander_out(variant, n, crew=True, back_in=False):
    """The lander out of its bay sideways (or back into it), with its pilot aboard (`crew`)."""
    cap = stack_scene(n)
    ll = bpy.data.objects["ll"]
    l0 = unparent_keep(ll)
    w = None
    if crew:
        w, fg, ve = walker()
        seat = (bpy.data.objects["ll-seat"].matrix_world @ Vector((0, 0, 0.1))).to_3d()
        rel = l0.inverted() @ Matrix.Translation(seat) @ Matrix.Rotation(math.radians(-90), 4, "Y")
        if lg.LPM_MODEL:                                      # (the user's lander rides upright in its bay: so does its pilot)
            import craft_models
            rel = l0.inverted() @ Matrix.Translation(seat) @ l0.to_3x3().to_4x4() @ Matrix.Rotation(craft_models.LL_PILOT, 4, "Z")
    pcol = common.collection("puffs")
    away = Vector((0, 0, 1))                                 # out of the bay's top side, across the view
    for f in range(n + 1):
        t = f / FPS
        if back_in:                                       # the docking: in from 5 m, contact 1.8
            gap = 5.0 * (1 - smooth(t / 1.8))
            if variant == "glitch" and t > 1.8:
                gap = 0.8 * math.sin(math.pi * min(1.0, (t - 1.8) / 1.0))
            if variant == "failure" and t > 1.8:
                gap = 1.6 * smooth((t - 2.4) / 1.4) + 1.0 * max(0.0, t - 3.2)
        else:
            go = {"success": 0.9, "glitch": 2.333, "failure": None}[variant]
            gap = 0.0 if go is None or t < go else 0.6 * (t - go) + 0.1 * (t - go) ** 2
        m = Matrix.Translation(away * gap) @ l0
        keyed(ll, f, m)
        if w is not None:
            ve.key_walker(w, f, (m @ rel).translation, (m @ rel).to_3x3().to_4x4(), False)
            astronaut.pose("eva", f, t, "work")
    if not back_in:
        for tp in ([0.8] + ([2.2] if variant != "success" else [])):
            space_fx.gas(pcol, f"latch{tp}", l0.translation + away * 1.3, int(round(tp * FPS)), n, count=4, reach=0.4, size=0.1)
    camera_on(l0.translation + away * 1.5, n, back=(2.0, -15.0, 2.0))


def build_burn(variant, n, off):
    """The lander alone, upright, the Earth below: its engine 0.8 s to `off`; glitch: it sputters (0.95) and burns steadily
    from 1.6; failure: it goes out at 1.6."""
    ms.CRAFT = lambda col, name="ll": lg.langley(col)
    cap, globe, air = ms.capsule_scene(2.0e5)
    w, fg, ve = walker()
    excol = common.collection("exhaust")
    e = common.empty("ll-exit", excol, bpy.data.objects["ll-engine"], (0, 0, 0))
    import exhaust
    exhaust.flame(e, excol, nozzle_r=0.22, length=3.0, name="ll-flame")
    rnd = random.Random(6)
    h = v = 0.0
    hs = []
    for f in range(n + 1):
        t = f / FPS
        k = 1.0 if 0.8 <= t < off else 0.0
        if variant != "success" and t >= 0.95:
            k = (0.2 + 0.6 * rnd.random()) if t < 1.6 else (k if variant == "glitch" else 0.0)
        rs.key_flame(e, f, k * (1 + 0.05 * math.sin(f * 2.6)), 1.0)
        v += 1.6 * k / FPS
        h += v / FPS
        hs.append(h)
        keyed(cap, f, Matrix.Translation((0, 0, h)))
        ve.key_walker(w, f, Vector((0, 0, h + 0.7)), Matrix(), False)
        astronaut.pose("eva", f, t, "work")
    c0, a0 = Vector((5.0, -8.0, 2.0)), Vector((0, 0, 1.0))
    camo = __import__("style_tests").camera(location=tuple(c0), target=tuple(a0), lens=32)
    camo.data.clip_start, camo.data.clip_end = 0.05, 2.0e7
    for f in range(n + 1):
        t = f / FPS
        hh = Vector((0, 0, hs[f]))
        rs.cam_keys(camo, f, c0 + hh * 0.7, a0 + hh)
    rs.blur(0.15)


def build_modules_sep(variant, n):
    """Gemini turns for the reentry and lets the trunk go (gemini_space's reentry preparations, the trunk its equipment section)."""
    STATE["lander"] = False
    ms.CRAFT = stack_craft
    def att(v, t):
        u = smooth((t - 0.8) / 1.8)
        m = Matrix.Rotation(math.radians(-34) * u, 4, "Y") @ ms.NOSE_UP
        return ms.hold(m, wob_from=3.0, tumble_from=2.9, settle=4.6)(v, t)
    ms.orbit_clip(variant, n, att, {"success": [0.8], "glitch": [0.8, 3.0, 3.7], "failure": [0.8, 3.3, 4.2]},
                  jettison=lambda v: gs.EQUIP_OFF[v], jettison_obj="eor-trunk")


CLIPS_OF = {"to_ll": "gemini-eor-transfer-out", "from_ll": "gemini-eor-transfer-back", "ll_out": "langley-deployment",
            "ll_engine": "langley-engine-test", "ll_restart": "langley-restart", "ll_dock": "langley-docking",
            "ll_castoff": "langley-cast-off", "sep": "gemini-eor-modules-separation"}
BUILD = {"to_ll": build_transfer, "from_ll": lambda v, n: build_transfer(v, n, back=True), "ll_out": lander_out,
         "ll_engine": lambda v, n: build_burn(v, n, 3.4), "ll_restart": lambda v, n: build_burn(v, n, 2.2),
         "ll_dock": lambda v, n: lander_out(v, n, back_in=True), "ll_castoff": lambda v, n: lander_out(v, n, crew=False),
         "sep": build_modules_sep}


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            p.write_text(json.dumps(rs.drawn(clip, v), indent=1) + "\n", encoding="utf-8")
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
