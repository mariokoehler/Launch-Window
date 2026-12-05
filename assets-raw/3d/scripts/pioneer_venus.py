"""Pioneer Venus (1978): the Orbiter and the Multiprobe's bus share a drum about 2.5 m across and 1.2 m tall, its
sides covered in solar cells, spin-stabilized. The Orbiter: a despun high-gain dish (about 1.1 m) on a mast on
top, a magnetometer boom reaching about 4.7 m out sideways (drawn telescoping out of its stub), a solid motor (the Star 24) under
the drum for the orbit insertion. The Multiprobe: no dish, a cone on top carrying the large probe (1.5 m across)
with three small probes (0.8 m) round it (Wikipedia's Pioneer Venus Orbiter and Pioneer Venus Multiprobe; NASA's
NSSDCA pages) *(check the proportions)*.

`build(col, parent=None, name="pv", kind="orbiter")` returns the root at the drum's bottom, +Z the spin axis.
`set_open(u)`: the Orbiter's boom in its stub (0) or out (1). With the user's Orbiter (craft_models.PVO_ON,
`LW_PVO_MODEL=` for ours) the orbiter's root is the model's separation plane and `set_open` unfolds its whips and boom;
with the user's Multiprobe (craft_models.PVM_ON, `LW_PVM_MODEL=` for ours) the multiprobe's root is too.
"""
import math

import bmesh
import bpy

import common
import r7

R = 1.26
H = 1.22


def build(col, parent=None, name="pv", kind="orbiter"):
    import craft_models
    if kind == "orbiter" and craft_models.PVO_ON:              # (the user's Pioneer Venus Orbiter)
        return craft_models.pvo(col, parent, name)
    if kind == "multiprobe" and craft_models.PVM_ON:           # (the user's Pioneer Venus Multiprobe)
        return craft_models.pvm(col, parent, name)
    cells = common.material(f"{name}-cells", (0.05, 0.06, 0.15), roughness=0.25, metallic=0.6)
    frame = common.material(f"{name}-frame", (0.72, 0.72, 0.7), roughness=0.35, metallic=1.0)
    white = common.material(f"{name}-white", (0.86, 0.86, 0.84), roughness=0.5)
    nozzle = common.material(f"{name}-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9)
    root = common.empty(name, col, parent)
    common.mesh_object(f"{name}-drum", common.lathe([(0.0, 0.08), (R, 0.08), (R, H - 0.06), (0.0, H - 0.06)], 64), col, cells, root,
                       smooth_angle=20)
    for z in (0.0, H - 0.06):
        common.mesh_object(f"{name}-rim{z:.1f}", common.lathe([(0.0, z), (R + 0.01, z), (R + 0.01, z + 0.08), (0.0, z + 0.08)], 64), col,
                           frame, root, smooth_angle=20)
    if kind == "orbiter":
        b = bmesh.new()
        common.beam((0, 0, H), (0, 0, H + 1.3), 0.06, b)
        common.mesh_object(f"{name}-mast", b, col, frame, root)
        dish = common.mesh_object(f"{name}-dish", common.lathe([(0.0, 0.0), (0.3, 0.03), (0.55, 0.14), (0.55, 0.16), (0.0, 0.02)], 40), col,
                                  white, root, smooth_angle=50)
        dish.location = (0.15, 0, H + 1.3)
        dish.rotation_euler = (0, math.radians(-90), 0)          # facing sideways (the Earth)
        m = common.mesh_object(f"{name}-motor", common.lathe([(0.0, 0.0), (0.3, 0.0), (0.3, 0.08), (0.0, 0.08)], 32), col, frame, root)
        m.location = (0, 0, -0.08)
        e = common.mesh_object(f"{name}-motor-nozzle", r7._chamber(0.18, 0.4), col, nozzle, root, smooth_angle=50)
        e.location = (0, 0, -0.1)
        hinge = common.empty(f"{name}-boom", col, root, (R, 0, H - 0.3))
        hinge.rotation_euler = (0, math.radians(-90), 0)          # its -Z out along +X
        b = bmesh.new()
        common.beam((0, 0, 0), (0, 0, -4.7), 0.025, b)
        common.mesh_object(f"{name}-boom-rod", b, col, frame, hinge)
        common.mesh_object(f"{name}-mag", common.lathe([(0.0, -0.1), (0.08, -0.1), (0.08, 0.1), (0.0, 0.1)], 16), col, white, hinge,
                           smooth_angle=40).location = (0, 0, -4.7)
        set_open(0.0, name)
    else:
        common.mesh_object(f"{name}-cone", common.lathe([(1.0, H), (0.45, H + 0.5), (0.0, H + 0.5)], 48), col, frame, root, smooth_angle=30)
        large = common.empty(f"{name}-large", col, root, (0, 0, H + 0.5))
        probe(col, large, f"{name}-large", 0.75)
        for k in range(3):
            a = 2 * math.pi * k / 3 + math.pi / 6
            s = common.empty(f"{name}-small{k}", col, root, (1.0 * math.cos(a), 1.0 * math.sin(a), H))
            probe(col, s, f"{name}-small{k}", 0.4)
    return root


def probe(col, parent, name, r):
    """A Venus entry probe: a blunt heat shield cone, a sphere behind it (its pressure vessel); its nose along +Z."""
    shield = common.material(f"{name}-shield", (0.35, 0.28, 0.2), roughness=0.6)
    shell = common.material(f"{name}-shell", (0.78, 0.78, 0.76), roughness=0.35, metallic=0.8)
    common.mesh_object(f"{name}-aft", common.lathe([(0.0, 0.0), (r * 0.7, 0.0), (r * 0.75, r * 0.35), (r * 0.5, r * 0.8), (0.0, r * 0.95)], 40),
                       col, shell, parent, smooth_angle=40)
    common.mesh_object(f"{name}-heatshield", common.lathe([(0.0, r * 0.95), (r, r * 0.5), (r * 0.98, r * 0.42), (0.0, r * 0.4)], 40),
                       col, shield, parent, smooth_angle=40)


def set_open(u, name="pv"):
    if bpy.data.objects.get(f"{name}-model-PVO_Drum") is not None:
        import craft_models
        craft_models.pvo_set(u, name)
        return
    k = 0.04 + 0.96 * u
    bpy.data.objects[f"{name}-boom-rod"].scale = (1, 1, k)
    bpy.data.objects[f"{name}-mag"].location = (0, 0, -4.7 * k)


def key_open(f, u, name="pv"):
    if bpy.data.objects.get(f"{name}-model-PVO_Drum") is not None:
        import craft_models
        craft_models.pvo_set(u, name, f)
        return
    set_open(u, name)
    bpy.data.objects[f"{name}-boom-rod"].keyframe_insert("scale", frame=f)
    bpy.data.objects[f"{name}-mag"].keyframe_insert("location", frame=f)


if __name__ == "__main__":
    build(common.collection("pv"))
