"""Mariner 4 and 5 (1964, Mars; 1967, Venus), and the bigger 6, 7 and 9 (1969, 1971, Mars): an octagonal bus about
1.27 m across and 0.46 m deep; four solar panels in a cross, each about 1.8 by 0.9 m (Mariner 4's with solar-pressure vanes at their tips; Mariner 5's
without); an elliptical high-gain dish on top; the low-gain antenna on a mast about 2.2 m tall; Mariner 4's TV
camera on a scan platform under the bus, Mariner 5's a sunshade instead (Wikipedia's Mariner 4 and Mariner 5;
NASA's NSSDCA pages). Mariner 6 and 7: the bus 1.38 m across, four 2.15 by 0.9 m panels, a round 1 m dish, a scan
platform under the bus with the TV cameras and the spectrometers; Mariner 9 the same with its propulsion module
(two tanks and the 1,340 N engine) on top for its orbit insertion (Wikipedia's Mariner 6 and 7, Mariner 9)
*(check the proportions)*.

`build(col, parent=None, name="m4", kind="mariner-5")` returns the root at the bus's bottom, +Z through the bus.
`set_open(u)`: the panels folded up along +Z for the shroud (0) or out flat (1). With the user's Mariner 5, 6 or 9
(craft_models.MARINER5_ON, MARINER6_ON, MARINER9_ON) the root is the model's separation plane.
"""
import math

import bmesh
import bpy

import common

BUS_R = 0.64
BUS_H = 0.46


def build(col, parent=None, name="m4", kind="mariner-5"):
    import craft_models
    if kind == "mariner-5" and craft_models.MARINER5_ON:      # (the user's Mariner 5: root at its separation plane)
        return craft_models.mariner5(col, parent, name)
    if kind == "mariner-6" and craft_models.MARINER6_ON:      # (the user's Mariner 6: root at its separation plane)
        return craft_models.mariner6(col, parent, name)
    if kind == "mariner-9" and craft_models.MARINER9_ON:      # (the user's Mariner 9: root at its separation plane)
        return craft_models.mariner9(col, parent, name)
    big = kind in ("mariner-6", "mariner-9")
    pw, pl = (0.9, 2.15) if big else (0.9, 1.8)
    bus_m = common.material(f"{name}-bus", (0.6, 0.6, 0.58), roughness=0.35, metallic=0.9)
    black = common.material(f"{name}-black", (0.05, 0.05, 0.06), roughness=0.4)
    cells = common.material(f"{name}-cells", (0.04, 0.06, 0.2), roughness=0.25, metallic=0.6)
    white = common.material(f"{name}-white", (0.86, 0.86, 0.84), roughness=0.5)
    frame = common.material(f"{name}-frame", (0.7, 0.7, 0.68), roughness=0.35, metallic=1.0)
    root = common.empty(name, col, parent)
    common.mesh_object(f"{name}-bus", common.lathe([(0.0, 0.0), (BUS_R, 0.0), (BUS_R, BUS_H), (0.0, BUS_H)], 8), col, bus_m, root)
    for k in range(4):
        a = math.pi / 8 + k * math.pi / 2
        h = common.empty(f"{name}-panel{k}", col, root, (BUS_R * 0.92 * math.cos(a), BUS_R * 0.92 * math.sin(a), BUS_H))
        h.rotation_euler = (0, 0, a)
        common.mesh_object(f"{name}-panel{k}-cells", common.box((pl, pw, 0.03), (pl / 2, 0, 0)), col, cells, h)
        if kind == "mariner-4":                                  # the solar-pressure vane at the tip
            common.mesh_object(f"{name}-panel{k}-vane", common.box((0.5, 0.6, 0.01), (2.05, 0, 0)), col, white, h)
    # the elliptical dish on top, the low-gain mast beside it
    dish = common.mesh_object(f"{name}-hga", common.lathe([(0.0, 0.0), (0.3, 0.02), (0.58, 0.1), (0.58, 0.12), (0.0, 0.02)], 40), col, white,
                              root, smooth_angle=50)
    dish.location = (0, 0, BUS_H + 0.15)
    dish.scale = (0.86, 0.86, 1.0) if big else (1.0, 0.46, 1.0)
    b = bmesh.new()
    common.beam((0.0, 0.0, BUS_H), (0.0, 0.0, BUS_H + 0.15), 0.04, b)
    common.beam((0.35, 0.3, BUS_H), (0.35, 0.3, BUS_H + 2.2), 0.025, b)
    common.mesh_object(f"{name}-masts", b, col, frame, root)
    common.mesh_object(f"{name}-lga", common.lathe([(0.0, 0.0), (0.1, 0.0), (0.1, 0.25), (0.0, 0.25)], 16), col, white, root,
                       smooth_angle=40).location = (0.35, 0.3, BUS_H + 2.2)
    if big:
        sp = common.empty(f"{name}-scan", col, root, (0.25, 0, -0.1))
        common.mesh_object(f"{name}-scan-box", common.box((0.45, 0.35, 0.2), (0, 0, -0.1)), col, black, sp)
        for k, y in enumerate((-0.1, 0.1)):
            t = common.mesh_object(f"{name}-scan-tv{k}", common.lathe([(0.0, 0.0), (0.07, 0.0), (0.07, 0.35), (0.0, 0.35)], 16), col, white, sp,
                                   smooth_angle=40)
            t.location = (0.1, y, -0.2)
            t.rotation_euler = (0, math.radians(180), 0)
    if kind == "mariner-9":
        for k, y in enumerate((-0.32, 0.32)):
            b = bmesh.new()
            bmesh.ops.create_uvsphere(b, u_segments=24, v_segments=12, radius=0.3)
            o = common.mesh_object(f"{name}-tank{k}", b, col, bus_m, root, smooth_angle=60)
            o.location = (-0.3, y, BUS_H + 0.35)
        import r7
        e = common.mesh_object(f"{name}-engine", r7._chamber(0.12, 0.35), col, black, root, smooth_angle=50)
        e.location = (-0.3, 0, BUS_H + 0.75)
        e.rotation_euler = (math.pi, 0, 0)                     # its nozzle up: it fires along +Z (braking, +Z ahead)
    if kind == "mariner-4":
        cam = common.mesh_object(f"{name}-tv", common.lathe([(0.0, 0.0), (0.1, 0.0), (0.1, 0.4), (0.0, 0.4)], 20), col, black, root,
                                 smooth_angle=40)
        cam.location = (0.2, 0, 0.0)
        cam.rotation_euler = (0, math.radians(180 - 20), 0)
    elif not big:                                                # the sunshade under the bus
        common.mesh_object(f"{name}-shade", common.lathe([(0.0, -0.05), (0.75, -0.05), (0.75, -0.02), (0.0, -0.02)], 8), col, white, root)
    set_open(0.0, name)
    return root


def set_open(u, name="m4"):
    if bpy.data.objects.get(f"{name}-model-M5_Bus") is not None:
        import craft_models
        craft_models.mariner5_set(u, name)
        return
    if bpy.data.objects.get(f"{name}-model-M6_Bus") is not None:
        import craft_models
        craft_models.mariner6_set(u, name, scan=True)
        return
    if bpy.data.objects.get(f"{name}-model-M9_Bus") is not None:
        import craft_models
        craft_models.mariner9_set(u, name, scan=True)
        return
    for k in range(4):
        bpy.data.objects[f"{name}-panel{k}"].rotation_euler.y = math.radians(-90) * (1 - u)     # folded up (0), out flat (1)


def key_open(f, u, name="m4"):
    if bpy.data.objects.get(f"{name}-model-M5_Bus") is not None:
        import craft_models
        craft_models.mariner5_set(u, name, f)
        return
    if bpy.data.objects.get(f"{name}-model-M6_Bus") is not None:
        import craft_models
        craft_models.mariner6_set(u, name, f)
        return
    if bpy.data.objects.get(f"{name}-model-M9_Bus") is not None:
        import craft_models
        craft_models.mariner9_set(u, name, f)
        return
    set_open(u, name)
    for k in range(4):
        bpy.data.objects[f"{name}-panel{k}"].keyframe_insert("rotation_euler", frame=f)


if __name__ == "__main__":
    build(common.collection("m4"))
