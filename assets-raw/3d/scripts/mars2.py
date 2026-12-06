"""Mars 2 and 3 (the M-71, 1971): the orbiter, the lander's capsule on it, and the landed station with the PrOP-M rover
(Wikipedia's Mars 2, Mars 3, PrOP-M; NASA's NSSDCA pages) *(check the proportions)*.
- The orbiter: a big cylindrical propulsion unit about 2 m across and 3 m tall, two solar panels (about 6 m tip to
  tip), the 2.5 m high-gain dish on its side; the capsule on its top.
- The capsule: a wide, shallow aeroshell cone (about 2.9 m across, its heat shield along +Z) with the station behind it.
- The station: a sphere about 1.2 m across whose four petals open to stand it up, two whip antennas, the cameras on
  its top; the PrOP-M (a small box on two skis, tethered) on one petal, lifted down by an arm.

The M-69 (1969, two orbiters, both lost to their Protons): `orbiter(..., kind="m69")`, a big spherical propellant tank
about 2.4 m across with its engine under it, the instrument compartment above, two panels, the dish *(from recall:
check it)*.

`orbiter(col, parent=None, name="m2", with_capsule=True, kind="m71")`, `capsule(col, parent=None, name="m2c")`, `station(col,
parent=None, name="m2s")`: each returns its root (the orbiter's at its engine's end, +Z up to the capsule; the capsule's
at its middle; the station's at its base, +Z up). `set_petals(u)`, `set_antennas(u)`, `rover()`. With the user's Mars 2 (craft_models.MARS2_ON, `LW_MARS2_MODEL=` for
ours) the M-71's orbiter, capsule and station are the model's (the orbiter's root its separation plane, the capsule
`<name>-cap`); mars2_space.py moves the station's parts through craft_models.mars2_surface.
"""
import math

import bmesh
import bpy

import common
import r7


def _m(name):
    return dict(
        green=common.material(f"{name}-green", (0.3, 0.36, 0.3), roughness=0.55),
        cells=common.material(f"{name}-cells", (0.04, 0.06, 0.18), roughness=0.25, metallic=0.6),
        white=common.material(f"{name}-white", (0.86, 0.86, 0.84), roughness=0.5),
        alu=common.material(f"{name}-alu", (0.75, 0.75, 0.73), roughness=0.3, metallic=1.0),
        shield=common.material(f"{name}-shield", (0.38, 0.3, 0.22), roughness=0.6),
        dark=common.material(f"{name}-dark", (0.08, 0.08, 0.08), roughness=0.4),
        nozzle=common.material(f"{name}-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9),
    )


def orbiter(col, parent=None, name="m2", with_capsule=True, kind="m71"):
    import craft_models
    if kind == "m71" and craft_models.MARS2_ON:                # (the user's Mars 2)
        return craft_models.mars2(col, parent, name, with_capsule)
    if kind == "m69" and craft_models.MARS69_ON:               # (the user's M-69)
        return craft_models.mars69(col, parent, name)
    m = _m(name)
    root = common.empty(name, col, parent)
    if kind == "m69":
        b = bmesh.new()
        bmesh.ops.create_uvsphere(b, u_segments=40, v_segments=20, radius=1.2)
        common.mesh_object(f"{name}-tank", b, col, m["green"], root, smooth_angle=60).location = (0, 0, 1.5)
        common.mesh_object(f"{name}-module", common.lathe([(0.0, 2.5), (0.75, 2.5), (0.75, 3.5), (0.0, 3.5)], 40), col, m["green"], root,
                           smooth_angle=30)
        with_capsule = False
    else:
        common.mesh_object(f"{name}-tank", common.lathe([(0.0, 0.3), (1.0, 0.3), (1.0, 2.9), (0.6, 3.3), (0.0, 3.3)], 48), col, m["green"],
                           root, smooth_angle=30)
    e = common.mesh_object(f"{name}-engine", r7._chamber(0.3, 0.6), col, m["nozzle"], root, smooth_angle=50)
    e.location = (0, 0, 0.3)
    for k, side in enumerate((1, -1)):
        h = common.empty(f"{name}-panel{k}", col, root, (0, side * (0.75 if kind == "m69" else 1.0), 3.0 if kind == "m69" else 2.0))
        h.rotation_euler = (0, 0, 0 if side > 0 else math.pi)
        common.mesh_object(f"{name}-panel{k}-cells", common.box((1.6, 2.0, 0.03), (0, 1.05, 0)), col, m["cells"], h)
    dish = common.mesh_object(f"{name}-hga", common.lathe([(0.0, 0.0), (0.6, 0.06), (1.25, 0.3), (1.25, 0.32), (0.0, 0.04)], 48), col,
                              m["white"], root, smooth_angle=50)
    dish.location = (-1.3, 0, 1.6)
    dish.rotation_euler = (0, math.radians(-85), 0)
    if with_capsule:
        capsule(col, root, f"{name}-cap").location = (0, 0, 3.3 + 0.9)
    return root


def capsule(col, parent=None, name="m2c"):
    import craft_models
    if parent is None and craft_models.MARS2_ON:              # (the user's: under its own main chute)
        return craft_models.mars2_dm(col, name)
    m = _m(name)
    root = common.empty(name, col, parent)
    common.mesh_object(f"{name}-aeroshell", common.lathe([(0.0, 0.45), (0.4, 0.42), (1.45, 0.0), (1.45, -0.06), (0.0, -0.06)], 64), col,
                       m["shield"], root, smooth_angle=35)
    common.mesh_object(f"{name}-back", common.lathe([(1.0, -0.06), (0.75, -0.7), (0.4, -0.9), (0.0, -0.9)], 48), col, m["white"], root,
                       smooth_angle=35)
    return root


def station(col, parent=None, name="m2s"):
    import craft_models
    if parent is None and craft_models.MARS2_ON:              # (the user's)
        return craft_models.mars2_station(col, name)
    m = _m(name)
    root = common.empty(name, col, parent)
    b = bmesh.new()
    bmesh.ops.create_uvsphere(b, u_segments=40, v_segments=20, radius=0.6)
    sp = common.mesh_object(f"{name}-sphere", b, col, m["alu"], root, smooth_angle=60)
    sp.location = (0, 0, 0.65)
    for k in range(4):                                       # the petals: hinged round the sphere's foot
        a = k * math.pi / 2
        h = common.empty(f"{name}-petal{k}", col, root, (0.45 * math.cos(a), 0.45 * math.sin(a), 0.25))
        h.rotation_euler = (0, 0, a)
        common.mesh_object(f"{name}-petal{k}-leaf", common.prism([(0.0, -0.35), (0.0, 0.35), (0.9, 0.2), (0.9, -0.2)], 0.03), col, m["white"],
                           h).location = (0, 0, 0)
    for k, y in enumerate((-0.3, 0.3)):
        a = common.empty(f"{name}-whip{k}", col, root, (0.0, y, 1.15))
        w = bmesh.new()
        common.beam((0, 0, 0), (0, 0, 1.1), 0.012, w)
        common.mesh_object(f"{name}-whip{k}-rod", w, col, m["alu"], a)
    c = common.mesh_object(f"{name}-cams", common.box((0.25, 0.4, 0.15), (0.0, 0.0, 1.28)), col, m["dark"], root)
    # the PrOP-M on the +X petal
    rv = common.empty(f"{name}-rover", col, root, (0.9, 0.0, 0.32))
    common.mesh_object(f"{name}-rover-box", common.box((0.25, 0.22, 0.08), (0, 0, 0.06)), col, m["alu"], rv)
    for k, y in enumerate((-0.13, 0.13)):
        common.mesh_object(f"{name}-rover-ski{k}", common.box((0.3, 0.03, 0.02), (0, y, 0.0)), col, m["dark"], rv)
    set_petals(0.0, name)
    set_antennas(0.0, name)
    return root


def set_petals(u, name="m2s"):
    """The petals folded up round the sphere (0) or open flat on the ground (1)."""
    for k in range(4):
        bpy.data.objects[f"{name}-petal{k}"].rotation_euler.y = math.radians(-80) * (1 - u) + math.radians(14) * u


def set_antennas(u, name="m2s"):
    for k, s in enumerate((1, -1)):
        bpy.data.objects[f"{name}-whip{k}"].rotation_euler = (s * math.radians(90) * (1 - u) + s * math.radians(20) * u, 0, 0)


def key_station(f, petals, antennas, name="m2s"):
    set_petals(petals, name)
    set_antennas(antennas, name)
    for k in range(4):
        bpy.data.objects[f"{name}-petal{k}"].keyframe_insert("rotation_euler", frame=f)
    for k in range(2):
        bpy.data.objects[f"{name}-whip{k}"].keyframe_insert("rotation_euler", frame=f)


def rover(name="m2s"):
    return bpy.data.objects[f"{name}-rover"]


def set_open(u, name="m2"):
    if bpy.data.objects.get(f"{name}-model-M69_Bus") is not None:
        import craft_models
        craft_models.mars69_set(u, name)
        return
    if bpy.data.objects.get(f"{name}-model-M2_Bus") is not None:
        import craft_models
        craft_models.mars2_set(u, name)
        return
    for k in range(2):
        bpy.data.objects[f"{name}-panel{k}"].rotation_euler.x = math.radians(90) * (1 - u)


def key_open(f, u, name="m2"):
    if bpy.data.objects.get(f"{name}-model-M69_Bus") is not None:
        import craft_models
        craft_models.mars69_set(u, name, f)
        return
    if bpy.data.objects.get(f"{name}-model-M2_Bus") is not None:
        import craft_models
        craft_models.mars2_set(u, name, f)
        return
    set_open(u, name)
    for k in range(2):
        bpy.data.objects[f"{name}-panel{k}"].keyframe_insert("rotation_euler", frame=f)


if __name__ == "__main__":
    orbiter(common.collection("m2"))
