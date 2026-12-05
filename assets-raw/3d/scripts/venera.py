"""The Veneras: the 4V-1 (Venera 9-14, 1975-82) and the 4V-2 (Venera 15 and 16, 1983) share a bus: the propulsion
module below (its engine, a ring of tanks), a cylindrical instrument compartment above it, two solar panels and a
high-gain dish on the side. The 4V-1 carries the descent module on top, a sphere about 2.4 m across inside its
heat shield; the 4V-2 a side-looking radar's long antenna instead (about 6 by 1.4 m, its long side along the craft; drawn 3.5 m
long, to fit the fairing). Venera 7 (1970, the V-70)
is smaller: a cylindrical orbital compartment about 1.1 m across, two panels, a small dish, the descent sphere
about 1 m across at the top (Wikipedia's Venera 7, Venera 9, Venera 15; NASA's NSSDCA pages) *(check the
proportions)*.

`build(col, parent=None, name="vn", kind="4v2")` returns the root at the engine's end, +Z through the craft (to the
lander or the radar). With the user's Venera 15 (craft_models.VENERA15_ON, `LW_VENERA15_MODEL=` for ours) the 4V-2's root
is the model's separation plane and `set_open` unfolds it in the model's order. With the user's Venera 7
(craft_models.VENERA7_ON, `LW_VENERA7_MODEL=` for ours) the "venera-7" stands on its adapter on the Block L (or with
`flip` False), its lander down; free, its root is the engine's end with the lander leading along +Z. `set_open(u)`: the panels folded up along the craft (0) or out (1). The lander, for the
clips that release it: `vn-lander` (an empty at its middle). With the user's Venera 9 (craft_models.VENERA9_ON,
`LW_VENERA9_MODEL=` for ours) the 4V-1 is the model, its root the separation plane, `vn-lander` its descent vehicle;
`lander` and `surface_lander` give the model's descent vehicle and lander.
"""
import math

import bmesh
import bpy

import common
import r7


def build(col, parent=None, name="vn", kind="4v2", flip=None):
    import craft_models
    if kind == "4v2" and craft_models.VENERA15_ON:             # (the user's Venera 15)
        return craft_models.venera15(col, parent, name)
    if kind == "venera-7" and craft_models.VENERA7_ON:         # (the user's Venera 7)
        return craft_models.venera7(col, parent, name, flip=flip, yaw=r7.PACKET_YAW if parent is not None else 0.0)
    if kind == "4v1" and craft_models.VENERA9_ON:              # (the user's Venera 9)
        return craft_models.venera9(col, parent, name)
    small = kind == "venera-7"
    s = 0.55 if small else 1.0
    green = common.material(f"{name}-green", (0.3, 0.36, 0.3), roughness=0.55)
    alu = common.material(f"{name}-alu", (0.75, 0.75, 0.73), roughness=0.3, metallic=1.0)
    cells = common.material(f"{name}-cells", (0.04, 0.06, 0.18), roughness=0.25, metallic=0.6)
    white = common.material(f"{name}-white", (0.86, 0.86, 0.84), roughness=0.5)
    nozzle = common.material(f"{name}-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9)
    root = common.empty(name, col, parent)
    e = common.mesh_object(f"{name}-engine", r7._chamber(0.25 * s, 0.5 * s), col, nozzle, root, smooth_angle=50)
    e.location = (0, 0, 0.1)
    # the propulsion module: a ring of tanks round the engine
    for k in range(4 if small else 6):
        a = 2 * math.pi * k / (4 if small else 6)
        b = bmesh.new()
        bmesh.ops.create_uvsphere(b, u_segments=24, v_segments=12, radius=0.4 * s)
        o = common.mesh_object(f"{name}-tank{k}", b, col, green, root, smooth_angle=60)
        o.location = (0.75 * s * math.cos(a), 0.75 * s * math.sin(a), 0.7 * s)
    common.mesh_object(f"{name}-deck", common.lathe([(0.0, 1.05 * s), (1.2 * s, 1.05 * s), (1.2 * s, 1.15 * s), (0.0, 1.15 * s)], 32), col, alu,
                       root)
    # the instrument compartment
    top = 1.15 * s + 1.4 * s
    common.mesh_object(f"{name}-bus", common.lathe([(0.0, 1.15 * s), (0.6 * s, 1.15 * s), (0.6 * s, top), (0.0, top)], 40), col, green, root,
                       smooth_angle=30)
    for k, side in enumerate((1, -1)):
        h = common.empty(f"{name}-panel{k}", col, root, (0, side * 1.27 * s, 1.15 * s))         # on the deck's rim: folded up, they
        h.rotation_euler = (0, 0, 0 if side > 0 else math.pi)                                   # clear the lander
        common.mesh_object(f"{name}-panel{k}-cells", common.box((1.4 * s, 2.1 * s, 0.03), (0, 1.05 * s + 0.05, 0)), col, cells, h)
        common.mesh_object(f"{name}-panel{k}-arm", common.box((0.08, 0.1, 0.08), (0, 0.03, 0)), col, alu, h)
    dish = common.mesh_object(f"{name}-hga", common.lathe([(0.0, 0.0), (0.5 * s, 0.05 * s), (1.0 * s, 0.25 * s), (1.0 * s, 0.27 * s),
                                                         (0.0, 0.03)], 40), col, white, root, smooth_angle=50)
    dish.location = (-0.75 * s, 0, 1.9 * s)
    dish.rotation_euler = (0, math.radians(-80), 0)
    if kind == "4v2":
        # the radar's antenna: a long, shallow trough standing on top, its open side to -X
        r = common.empty(f"{name}-radar", col, root, (0.2, 0, top + 0.3))
        prof = []
        for i in range(13):
            y = -0.7 + 1.4 * i / 12
            prof.append((y, 0.25 * (y / 0.7) ** 2))
        bm = bmesh.new()
        rows = []
        for x in (0.0, 3.5):
            rows.append([bm.verts.new((p[1], p[0], x)) for p in prof])
        for i in range(12):
            bm.faces.new((rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]))
        o = common.mesh_object(f"{name}-radar-dish", bm, col, white, r)
        o.modifiers.new("solid", "SOLIDIFY").thickness = 0.04
        b = bmesh.new()
        common.beam((0, 0, top), (0, 0, top + 0.3), 0.08, b)
        common.mesh_object(f"{name}-radar-mast", b, col, alu, root)
    else:
        # the lander inside its heat shield (a sphere), on a truss on top
        rr = lander_r(kind)
        lander(col, root, f"{name}-lander", kind).location = (0, 0, top + 0.2 + rr)
        b = bmesh.new()
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            common.beam((0.5 * s * math.cos(a), 0.5 * s * math.sin(a), top), (0.4 * rr * math.cos(a), 0.4 * rr * math.sin(a), top + 0.25 + 0.1 * rr),
                        0.03, b)
        common.mesh_object(f"{name}-truss", b, col, alu, root)
    set_open(0.0, name)
    return root



def lander_r(kind):
    return 1.2 if kind == "4v1" else 0.5


def lander(col, parent=None, name="vl", kind="venera-7"):
    """The lander inside its heat shield: a sphere (Venera 7's about 1 m across, the 4V-1's 2.4 m), a band round it;
    the root at its middle. With the user's Venera 9 the 4V-1's is the model's descent vehicle (craft_models.venera9_dv)."""
    import craft_models
    if kind == "4v1" and parent is None and craft_models.VENERA9_ON:
        return craft_models.venera9_dv(col, name)
    rr = lander_r(kind)
    shield = common.material(f"{name}-shield", (0.42, 0.36, 0.3), roughness=0.6)
    alu = common.material(f"{name}-alu", (0.75, 0.75, 0.73), roughness=0.3, metallic=1.0)
    root = common.empty(name, col, parent)
    b = bmesh.new()
    bmesh.ops.create_uvsphere(b, u_segments=48, v_segments=24, radius=rr)
    common.mesh_object(f"{name}-shell", b, col, shield, root, smooth_angle=60)
    common.mesh_object(f"{name}-band", common.lathe([(rr + 0.01, -0.05), (rr + 0.01, 0.05)], 48), col, alu, root)
    return root


def surface_lander(col, parent=None, name="vs"):
    """The 4V-1's lander out of its shell (Venera 9-14): a pressure sphere about 0.8 m across, a disc-shaped drag brake
    (about 2.1 m) on a short neck above it, a crushable ring below to land on, the camera ports on the sphere's side
    *(check the proportions)*. The root at the ring's bottom, +Z up. With the user's Venera 9 the model's lander
    (craft_models.venera9_lander)."""
    import craft_models
    if craft_models.VENERA9_ON:
        return craft_models.venera9_lander(col, name)
    shell = common.material(f"{name}-shell", (0.78, 0.78, 0.75), roughness=0.35, metallic=0.8)
    dark = common.material(f"{name}-dark", (0.1, 0.1, 0.1), roughness=0.4)
    white = common.material(f"{name}-white", (0.86, 0.86, 0.84), roughness=0.5)
    root = common.empty(name, col, parent)
    ring = bmesh.new()
    bmesh.ops.create_cone(ring, cap_ends=True, segments=32, radius1=0.9, radius2=0.7, depth=0.35)
    common.mesh_object(f"{name}-ring", ring, col, shell, root).location = (0, 0, 0.18)
    b = bmesh.new()
    bmesh.ops.create_uvsphere(b, u_segments=40, v_segments=20, radius=0.4)
    sp = common.mesh_object(f"{name}-sphere", b, col, shell, root, smooth_angle=60)
    sp.location = (0, 0, 0.8)
    for k in range(2):
        c = common.mesh_object(f"{name}-port{k}", common.lathe([(0.0, 0.0), (0.06, 0.0), (0.06, 0.08), (0.0, 0.08)], 16), col, dark, root)
        c.location = (0.38 * math.cos(math.pi * k), 0.38 * math.sin(math.pi * k), 0.75)
        c.rotation_euler = (0, math.radians(90), math.pi * k)
    common.mesh_object(f"{name}-neck", common.lathe([(0.0, 1.15), (0.15, 1.15), (0.15, 1.5), (0.0, 1.5)], 24), col, shell, root)
    common.mesh_object(f"{name}-brake", common.lathe([(0.0, 1.5), (1.05, 1.42), (1.05, 1.46), (0.0, 1.58)], 48), col, white, root,
                       smooth_angle=30)
    return root

def set_open(u, name="vn"):
    if bpy.data.objects.get(f"{name}-model-V15_Bus") is not None:
        import craft_models
        craft_models.venera15_set(u, name)
        return
    if bpy.data.objects.get(f"{name}-model-V9_Bus") is not None:
        import craft_models
        craft_models.venera9_set(u, name)
        return
    if bpy.data.objects.get(f"{name}-model-V7_Bus") is not None:
        import craft_models
        craft_models.venera7_set(u, name)
        return
    for k in range(2):
        bpy.data.objects[f"{name}-panel{k}"].rotation_euler.x = math.radians(90) * (1 - u)


def key_open(f, u, name="vn"):
    if bpy.data.objects.get(f"{name}-model-V15_Bus") is not None:
        import craft_models
        craft_models.venera15_set(u, name, f)
        return
    if bpy.data.objects.get(f"{name}-model-V9_Bus") is not None:
        import craft_models
        craft_models.venera9_set(u, name, f)
        return
    if bpy.data.objects.get(f"{name}-model-V7_Bus") is not None:
        import craft_models
        craft_models.venera7_set(u, name, f)
        return
    set_open(u, name)
    for k in range(2):
        bpy.data.objects[f"{name}-panel{k}"].keyframe_insert("rotation_euler", frame=f)


if __name__ == "__main__":
    build(common.collection("vn"))
