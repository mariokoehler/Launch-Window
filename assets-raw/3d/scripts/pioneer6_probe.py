"""Pioneer 6 (to 9; 1965-68, in orbit round the Sun): a drum 0.94 m across and 0.89 m tall, its sides covered in
solar cells, spin-stabilized (about 60 turns a minute); a mast antenna standing up from the top; three booms
folded down along the sides at launch and swung out in space, one carrying the magnetometer, about 2.1 m long
(Wikipedia's Pioneer 6, 7, 8, 9; NASA's NSSDCA page) *(check the mast's length)*.

`build(col, parent=None, name="p2")` returns the root at the drum's bottom, +Z the spin axis. `booms(name)` the
booms' hinges (rotate about local Y: 0 folded down, `BOOM_OUT` out). With the user's Pioneer 6 (craft_models.PIONEER6_ON,
`LW_PIONEER6_MODEL=` for ours) the root holds the model's probe (`<name>-model-P6_*`, the root its separation plane), its
booms and Stanford antenna set by `set_booms` and keyed by `key_booms` (craft_models.pioneer6_set).
"""
import math

import bmesh
import bpy

import common

R = 0.47
H = 0.89
BOOM_OUT = math.radians(-90)


def build(col, parent=None, name="p2"):
    cells = common.material(f"{name}-cells", (0.05, 0.06, 0.16), roughness=0.25, metallic=0.6)
    frame = common.material(f"{name}-frame", (0.75, 0.75, 0.72), roughness=0.35, metallic=1.0)
    white = common.material(f"{name}-white", (0.85, 0.85, 0.83), roughness=0.45)
    root = common.empty(name, col, parent)
    import craft_models
    if craft_models.PIONEER6_ON:
        craft_models.pioneer6_probe(col, root, f"{name}-model-")
        return root
    common.mesh_object(f"{name}-drum", common.lathe([(0.0, 0.05), (R, 0.05), (R, H - 0.05), (0.0, H - 0.05)], 48), col, cells, root,
                       smooth_angle=20)
    for z in (0.0, H - 0.05):
        common.mesh_object(f"{name}-rim{z:.1f}", common.lathe([(0.0, z), (R + 0.01, z), (R + 0.01, z + 0.05), (0.0, z + 0.05)], 48), col,
                           frame, root, smooth_angle=20)
    mast = bmesh.new()
    common.beam((0, 0, H), (0, 0, H + 1.1), 0.03, mast)
    common.mesh_object(f"{name}-mast", mast, col, white, root)
    common.mesh_object(f"{name}-mast-tip", common.lathe([(0.0, 0.0), (0.06, 0.0), (0.06, 0.25), (0.0, 0.25)], 16), col, white, root,
                       smooth_angle=40).location = (0, 0, H + 1.1)
    for k in range(3):
        a = 2 * math.pi * k / 3
        hinge = common.empty(f"{name}-boom{k}", col, root, (R * math.cos(a), R * math.sin(a), H - 0.1))
        hinge.rotation_euler = (0, 0, a)
        b = bmesh.new()
        common.beam((0, 0, 0), (0, 0, -2.1 if k == 0 else -1.4), 0.018, b)
        common.mesh_object(f"{name}-boom{k}-rod", b, col, frame, hinge)
        if k == 0:                                         # the magnetometer at its end
            common.mesh_object(f"{name}-mag", common.lathe([(0.0, -0.1), (0.06, -0.1), (0.06, 0.1), (0.0, 0.1)], 16), col, white, hinge,
                               smooth_angle=40).location = (0, 0, -2.1)
    return root


def booms(name="p2"):
    return [bpy.data.objects[f"{name}-boom{k}"] for k in range(3)]


def set_booms(u, name="p2"):
    if bpy.data.objects.get(f"{name}-model-P6_Probe") is not None:
        import craft_models
        craft_models.pioneer6_set(f"{name}-model-", u)
        return
    for h in booms(name):
        h.rotation_euler.y = BOOM_OUT * u


def key_booms(f, name="p2"):
    """The booms (and the model's antenna) keyed at frame `f` as `set_booms` left them."""
    if bpy.data.objects.get(f"{name}-model-P6_Probe") is not None:
        import craft_models
        for n in craft_models.P6_BOOMS + craft_models.P6_ANTENNA:
            bpy.data.objects[f"{name}-model-{n}"].keyframe_insert("rotation_axis_angle", index=0, frame=f)
        return
    for h in booms(name):
        h.keyframe_insert("rotation_euler", frame=f)


if __name__ == "__main__":
    build(common.collection("p6"))
