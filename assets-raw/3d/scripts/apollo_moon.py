"""Apollo with its lunar module (#135, #136; shots/apollo.md), through builders that fit:
- **the docked CSM and LM** to the Moon and into orbit (`apollo-tlc`, `apollo-loi`, `apollo-lunar-orbit`): lunar_trip.py's
  coast, burn and orbit, the CSM's nose docked to the LM's top (the service module's engine the one that burns), the LM's
  legs folded until lunar orbit;
- **the LM on the Moon** (`apollo-powered-descent`, `-lunar-landing`, `-flag`, `-lunar-liftoff`, `-lunar-ascent`): da_moon.py's
  stories (the direct-ascent Gemini's, themselves after Apollo's drawn ones) with the LM in the craft's place: its descent
  stage the landing module, its ascent stage the ascent module, their engines the same.

    blender -b --python assets-raw/3d/scripts/am_<which>.py -- <variant> [first last] [--still t]
    blender -b --python assets-raw/3d/scripts/apollo_moon.py -- --sidecars
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import apollo_space  # noqa: E402  (its CSM, the lunar_trip hooks)
import common  # noqa: E402
import da_moon  # noqa: E402
import launch_clip  # noqa: E402
import lunar_gemini as lg  # noqa: E402
import lunar_trip as lt  # noqa: E402
import ranger_space as rs  # noqa: E402
import saturn5  # noqa: E402
import zond5_flight as zf  # noqa: E402

FPS = 30
ASC_AT = 1.7                                              # the ascent stage's seat above the LM's root (saturn5.lm)
TUNNEL_TOP = ASC_AT + 3.2
PAD_BOTTOM = 2.75 - 1.3                                   # the pads' bottom below the LM's root, legs out


FOLDED = False                                            # the LM's legs folded (in the adapter, and docked on the way out)


def lm_named(col, ascent_only=False):
    """saturn5's LM, its parts named as da_moon's craft (gd-landing, gd-ascent, gd-engine, gd-asc-engine; `gm` an empty on
    the ascent stage, where the direct ascent's capsule rode)."""
    root = saturn5.lm(col, name="lm", folded=FOLDED)
    for old, new in (("lm-descent", "gd-landing"), ("lm-ascent", "gd-ascent"), ("lm-descent-engine", "gd-engine"),
                     ("lm-ascent-engine", "gd-asc-engine")):
        bpy.data.objects[old].name = new
    common.empty("gm", col, bpy.data.objects["gd-ascent"])
    if ascent_only:
        land = bpy.data.objects["gd-landing"]
        for o in [land] + list(land.children_recursive):
            o.hide_render = True
    return root


def csm_lm(col):
    """The CSM (its root at the service module's foot, +Z forward) with the LM docked on its nose, upside down."""
    holder = apollo_space.csm(col)
    lmr = lm_named(col)
    lmr.parent = holder
    nose = saturn5.CM[1] - saturn5.SM[0]
    lmr.matrix_parent_inverse = Matrix()
    lmr.matrix_basis = Matrix.Translation((0, 0, nose + TUNNEL_TOP)) @ Matrix.Rotation(math.pi, 4, "X")
    return holder


def craft_root(col):
    return {"da-legs": lm_named, "da-asc": lambda c: lm_named(c, ascent_only=True), "csm-lm": csm_lm,
            "apollo-csm": apollo_space.csm}[lt.ALONE](col)


lt.craft_root = craft_root
rs.SHIP = craft_root
da_moon.legged = lm_named
da_moon.FOOT = PAD_BOTTOM
lg.LAND_H = ASC_AT
lg.ENGINES["csm-lm"] = ["sat5-sps"]
lg.LENGTH["csm-lm"] = saturn5.CM[1] - saturn5.SM[0] + TUNNEL_TOP + 1.5
lg.LENGTH["da-legs"] = 7.0
lg.LENGTH["da-asc"] = 9.0


def with_alone(alone, build, folded=False, cam=1.0):
    def run(v, n):
        global FOLDED
        lt.ALONE = alone
        FOLDED = folded
        zf.CO_CAM = zf.CO_CAM * cam                       # (the coast's camera drawn back for the longer stack)
        zf.CO_AIM = zf.CO_AIM * cam
        build(v, n)
    return run


# --- in lunar orbit: the CSM and the LM apart and together ---------------------------------------------

NOSE = saturn5.CM[1] - saturn5.SM[0]                      # the CSM's nose (the command module's apex) from its root
ON_X = Matrix.Rotation(math.radians(90), 4, "Y")          # the CSM's nose along +X (lunar_trip's lone())


def moon_pair(n, ascent_only):
    """Over the Moon (lunar_trip's scene): the LM at the origin, its top (the docking tunnel) toward -X; the CSM, keyed by the
    clip, nose along +X. Returns (csm, lm, front): `front` the tunnel's x."""
    lt.ALONE = "apollo-csm"
    csm = lt.moon_scene(n)
    lmr = lm_named(common.collection("lmc"), ascent_only=ascent_only)
    lmr.matrix_world = Matrix.Rotation(math.radians(-90), 4, "Y") @ Matrix.Translation((0, 0, -(ASC_AT if ascent_only else 0.0)))
    bpy.context.view_layer.update()
    return csm, lmr, -(TUNNEL_TOP - (ASC_AT if ascent_only else 0.0))


def _pair_camera(front, n):
    import gemini_space as gs
    gs.pair_camera(Vector((front - 9.0, -24.0, 7.0)), Vector((front - 3.0, 0, 0.0)), n)


def build_parting(variant, n, ascent_only):
    """lunar_gemini_space's undocking with the CSM backing off the LM (or, for the jettison, the empty ascent stage): the
    latches go (0.9 s). Glitch: they hold; the second try (2.33) works. Failure: they hold again: it jerks and stays."""
    import gemini_space as gs
    import lunar_gemini_space as lgs
    import space_fx
    csm, lmr, front = moon_pair(n, ascent_only)
    pcol = common.collection("puffs")
    go = {"success": 0.9, "glitch": 2.333, "failure": None}[variant]
    for f in range(n + 1):
        t = f / FPS
        x = front - NOSE
        if go is not None and t > go:
            w = t - go
            x -= 0.45 * w + 0.08 * w * w
        if variant == "failure" and 2.333 < t < 2.9:
            x -= 0.06 * math.sin(math.pi * (t - 2.333) / 0.567)
        rs.keyed(csm, f, Matrix.Translation((x, 0, 0)) @ ON_X)
    for k, tp in enumerate([0.9] + ([2.333] if variant != "success" else [])):
        gs.puff(pcol, csm, int(round(tp * FPS)), n, Vector((1, 0, 0)), 70 + k)
    for tp in lgs.UD[variant]:
        space_fx.gas(pcol, f"latch{tp}", Vector((front, 0, 0)), int(round(tp * FPS)), n, count=4, reach=0.5, size=0.12)
    _pair_camera(front, n)


def build_docking(variant, n):
    """gemini_space's docking with the CSM closing on the ascent stage (contact 1.8 s). Glitch: it bounces off and goes in
    again. Failure: contact, then it backs away (the docking aborted)."""
    import gemini_space as gs
    csm, lmr, front = moon_pair(n, True)
    pcol = common.collection("puffs")
    for f in range(n + 1):
        t = f / FPS
        gap = 6.0 * (1 - launch_clip.smooth(t / 1.8))
        if variant == "glitch" and t > 1.8:
            gap = 0.7 * math.sin(math.pi * min(1.0, (t - 1.8) / 1.0))
        if variant == "failure" and t > 1.8:
            gap = 1.8 * launch_clip.smooth((t - 2.4) / 1.4) + 1.1 * max(0.0, t - 3.2)
        rs.keyed(csm, f, Matrix.Translation((front - NOSE - gap, 0, 0)) @ ON_X)
    times = [0.4] + ([2.4] if variant != "success" else []) + ([3.2] if variant == "failure" else [])
    for k, tp in enumerate(times):
        gs.puff(pcol, csm, int(round(tp * FPS)), n, Vector((-1 if k == 0 else 1, 0, 0)), 90 + k)
    _pair_camera(front, n)


CLIPS_OF = {"tlc": "apollo-tlc", "loi": "apollo-loi", "lorbit": "apollo-lunar-orbit", "descent": "apollo-powered-descent",
            "landing": "apollo-lunar-landing", "flag": "apollo-flag", "liftoff": "apollo-lunar-liftoff", "ascent": "apollo-lunar-ascent",
            "undock": "apollo-undocking-moon", "dock": "apollo-docking-asc-moon", "jettison": "apollo-lem-jettison-moon"}
BUILD = {"tlc": with_alone("csm-lm", lambda v, n: zf.build_coast(v, n), folded=True, cam=1.7),
         "loi": with_alone("csm-lm", lambda v, n: lt.build_moon_burn(v, n, "loi"), folded=True),
         "lorbit": with_alone("csm-lm", lt.build_moon_orbit),
         "descent": lambda v, n: _descent(v, n), "landing": da_moon.build_landing, "flag": da_moon.build_flag,
         "liftoff": da_moon.build_liftoff, "ascent": da_moon.build_ascent,
         "undock": lambda v, n: build_parting(v, n, False), "dock": build_docking, "jettison": lambda v, n: build_parting(v, n, True)}
SIDECAR = {"tlc": zf.coast_sidecar}
DURATION = {"tlc": zf.CO_D}


def _descent(v, n):
    da_moon.build_descent(v, n)                           # (it sets lt.ALONE "da-legs" and LENGTH 15 itself)


def write_sidecars():
    rs.CLIPS.mkdir(parents=True, exist_ok=True)
    for which, clip in CLIPS_OF.items():
        for v in ("success", "glitch", "failure"):
            p = rs.CLIPS / f"{clip}-{v}.json"
            d = SIDECAR[which](v) if which in SIDECAR else rs.drawn(clip, v)
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
            print("wrote", p)


def main(which):
    clip = CLIPS_OF[which]
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    variant = argv[0] if argv else "success"
    sc = bpy.context.scene
    sc.render.fps = FPS
    n = int(round((DURATION[which][variant] if which in DURATION else rs.D(clip)[variant]) * FPS))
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
