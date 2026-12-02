"""The user's own craft models (the private Launch-Window-3d repo; render copies built by make_craft_cache.py, see the 3D
README) in place of our procedural builds, behind switches:
- `LW_GEMINI_MODEL` (default on; empty for gemini.py's and atlas.py's procedural Gemini and Titan II): the Titan II GLV +
  Gemini (2026-12-02), for `gemini.build` and `atlas._titan2`.
- `LW_LC19` (default on; empty for the LC-12 stand-in): Launch Complex 19 (lc19.py), the Gemini-Titans' pad.

The models are real scale, Z up, like ours, and their frames match ours: the Gemini's adapter base at 27.10 m in the
model is gemini.py's root, its heat shield 2.29 m above it (ours 2.3), its hatches on +X. Appended objects take our
names as prefixes (`gm-capsule-model`, `atlas-boosters-model`, ...), so the clips' name-based code (the pad
break-up's groups, the ascent's staging) picks them up, while our own empties stay the parts that move.
"""
import math
import os
from pathlib import Path

import bpy
from mathutils import Vector

MODELS = Path(r"O:\Video\LaunchWindow\replay-3d\models")
TITAN = MODELS / "titan-gemini" / "titan_gemini_cache.blend"
LC19 = MODELS / "lc19" / "lc19_cache.blend"
GEMINI_ON = bool(os.environ.get("LW_GEMINI_MODEL", "1"))
LC19_ON = bool(os.environ.get("LW_LC19", "1"))

SM_Z, CAP_Z, S2_Z = 27.10, 29.39, 20.80     # (the model's stations: the adapter's base, the heat shield, the staging plane)
S1_ENGINE_X, S1_EXIT_R = 0.74, 0.64         # (the LR87s on +-X, their exits at z 0)
S2_EXIT_Z = 18.60                           # (the LR91's exit, nested in the interstage)
RETRO_R, RETRO_Z = 0.52, 1.93               # (the four retro motors at 45 + 90k degrees, above the adapter's base)
OPEN_DEG = 100.0                            # (a hatch's "open": its hinge is checked to 110)


def append(path, names, prefix):
    """Appends objects `names` from `path`, renamed `<prefix><name>`; returns {name: object}. Children of appended
    objects keep their parents (the hatches stay the capsule's)."""
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        missing = [n for n in names if n not in src.objects]
        if missing:
            raise KeyError(f"{path.name} lacks {missing}")
        dst.objects = list(names)
    out = {}
    for name, o in zip(names, dst.objects):
        o.name = f"{prefix}{name}"
        out[name] = o
    return out


def place(o, col, parent, loc=(0, 0, 0), yaw=0.0):
    col.objects.link(o)
    o.parent = parent
    o.matrix_parent_inverse.identity()
    o.location = loc
    o.rotation_mode = "XYZ"
    o.rotation_euler = (0, 0, yaw)


# --- the Gemini ---------------------------------------------------------------------------------

def gemini(col, parent, name, consts):
    """gemini.build's names and frame with the model's parts: `<name>` (the adapter's base), `-equipment`, `-retro` (with
    `-retro0..3` at the motors), `-capsule` (at the heat shield, `-nose` at its tip), `-hatch0/1` (the openings' centres:
    0 the pilot's on -Y, 1 the command pilot's on +Y)."""
    import common
    root = common.empty(name, col, parent)
    eq = common.empty(f"{name}-equipment", col, root)
    rt = common.empty(f"{name}-retro", col, root)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        common.empty(f"{name}-retro{k}", col, rt, (RETRO_R * math.cos(a), RETRO_R * math.sin(a), RETRO_Z))
    cap = common.empty(f"{name}-capsule", col, root, (0, 0, consts.CAPSULE_AT))
    common.empty(f"{name}-nose", col, cap, (0, 0, consts.CAP_H))
    p = append(TITAN, ["Gemini_Equipment", "Gemini_Retro", "Gemini_Capsule", "Gemini_Hatch_Right", "Gemini_Hatch_Left"],
               f"{name}-model-")
    place(p["Gemini_Equipment"], col, eq)
    place(p["Gemini_Retro"], col, rt)
    place(p["Gemini_Capsule"], col, cap)                    # (its origin is the heat shield, like our capsule empty)
    p["Gemini_Equipment"].name, p["Gemini_Retro"].name = f"{name}-equipment-model", f"{name}-retro-model"
    p["Gemini_Capsule"].name = f"{name}-capsule-model"
    bpy.context.view_layer.update()
    for k, hn in ((0, "Gemini_Hatch_Right"), (1, "Gemini_Hatch_Left")):
        h = p[hn]
        col.objects.link(h)
        h.name = f"{name}-capsule-model-hatch{k}"
        h["lw_hatch"] = f"{name}-hatch{k}"
        bpy.context.view_layer.update()
        mid = sum((h.matrix_world @ Vector(c) for c in h.bound_box), Vector()) / 8
        e = common.empty(f"{name}-hatch{k}", col, cap)
        e.location = cap.matrix_world.inverted() @ mid
    return root


def hatch(k, name="gm"):
    tag = f"{name}-hatch{k}"
    return next((o for o in bpy.data.objects if o.get("lw_hatch") == tag), None)


def set_hatch(h, u):
    h.rotation_axis_angle[0] = math.radians(OPEN_DEG) * u


def key_hatch(h, f, u):
    set_hatch(h, u)
    h.keyframe_insert("rotation_axis_angle", index=0, frame=f)


# --- the Titan II GLV -----------------------------------------------------------------------------

TITAN_YAW = math.radians(104)   # (the stages turned so stage 1's "UNITED STATES" faces the pad shots' cameras; LC-19 is
                                # clearance-checked at this yaw, Launch-Complex-19/README.md)


def titan2(name, payload_z_setter):
    """atlas._titan2 with the model's stages: our meshes hidden, the model's under our `-boosters` and `-core` empties,
    the engines' exits (flames) moved to the model's, the payload's mount on the model's adapter base."""
    import common
    for nm in (f"{name}-boosters-body", f"{name}-boosters-band", f"{name}-core-body", f"{name}-core-seam",
               f"{name}-booster0", f"{name}-booster1", f"{name}-sustainer"):
        o = bpy.data.objects[nm]
        o.hide_render = True
    for k, x in enumerate((S1_ENGINE_X, -S1_ENGINE_X)):
        b = bpy.data.objects[f"{name}-booster{k}"]
        b.location = (x * math.cos(TITAN_YAW), x * math.sin(TITAN_YAW), 0.0)
    bpy.data.objects[f"{name}-sustainer"].location = (0, 0, S2_EXIT_Z)
    col = bpy.data.objects[f"{name}-boosters"].users_collection[0]
    p = append(TITAN, ["Stage1_Booster", "Stage2"], f"{name}-model-")
    place(p["Stage1_Booster"], col, bpy.data.objects[f"{name}-boosters"], yaw=TITAN_YAW)
    place(p["Stage2"], col, bpy.data.objects[f"{name}-core"], (0, 0, S2_Z), yaw=TITAN_YAW)
    p["Stage1_Booster"].name, p["Stage2"].name = f"{name}-boosters-model", f"{name}-core-model"
    payload_z_setter(SM_Z)
