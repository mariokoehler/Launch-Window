"""Viking 1 and 2 (1975-76): the orbiter, the lander's capsule on it, and the lander (Wikipedia's Viking program, Viking
lander, Viking orbiter; NASA's NSSDCA pages) *(check the proportions)*.
- The orbiter: an octagonal bus about 2.5 m across and 0.5 m deep, the propulsion module above it (a cylinder with
  its engine), four solar panels in a cross (about 9.75 m tip to tip), a 1.5 m high-gain dish on the side. On its
  top, for the cruise, the capsule: `capsule()`.
- The capsule: the aeroshell (a blunt 70-degree cone, 3.5 m across, the heat shield) with the backshell over it, the
  lander inside. Its heat shield along +Z.
- The lander: a six-sided body about 1.5 m across on three legs with round pads, the two RTGs' covers on top, the
  S-band dish on its mast, two cameras on posts, the sampler's boom (it reaches out, `set_arm(u)`), the terminal
  descent engines (three clusters) under it.

`orbiter(col, parent=None, name="vo", with_capsule=True)`, `capsule(col, parent=None, name="vc")`, `lander(col, parent=None,
name="vl")`: each returns its root (the orbiter's at the bus's bottom, +Z up through the propulsion module to the capsule;
the capsule's at its middle; the lander's at its pads' plane, +Z up).
"""
import math

import bmesh
import bpy

import common
import r7


def _m(name):
    return dict(
        bus=common.material(f"{name}-bus", (0.55, 0.48, 0.3), roughness=0.4, metallic=0.9),
        cells=common.material(f"{name}-cells", (0.04, 0.06, 0.2), roughness=0.25, metallic=0.6),
        white=common.material(f"{name}-white", (0.86, 0.86, 0.84), roughness=0.5),
        alu=common.material(f"{name}-alu", (0.75, 0.75, 0.73), roughness=0.3, metallic=1.0),
        dark=common.material(f"{name}-dark", (0.08, 0.08, 0.08), roughness=0.4),
        shield=common.material(f"{name}-shield", (0.38, 0.3, 0.22), roughness=0.6),
        nozzle=common.material(f"{name}-nozzle", (0.08, 0.06, 0.05), roughness=0.4, metallic=0.9),
    )


def orbiter(col, parent=None, name="vo", with_capsule=True):
    m = _m(name)
    root = common.empty(name, col, parent)
    common.mesh_object(f"{name}-bus", common.lathe([(0.0, 0.0), (1.25, 0.0), (1.25, 0.5), (0.0, 0.5)], 8), col, m["bus"], root)
    common.mesh_object(f"{name}-prop", common.lathe([(0.0, 0.5), (0.7, 0.5), (0.7, 1.9), (0.0, 1.9)], 32), col, m["bus"], root,
                       smooth_angle=30)
    e = common.mesh_object(f"{name}-engine", r7._chamber(0.25, 0.7), col, m["nozzle"], root, smooth_angle=50)
    e.location = (0, 0, -0.05)
    for k in range(4):
        a = math.pi / 8 + k * math.pi / 2
        h = common.empty(f"{name}-panel{k}", col, root, (1.2 * math.cos(a), 1.2 * math.sin(a), 0.25))
        h.rotation_euler = (0, 0, a)
        common.mesh_object(f"{name}-panel{k}-cells", common.box((3.4, 1.25, 0.03), (1.75, 0, 0)), col, m["cells"], h)
    dish = common.mesh_object(f"{name}-hga", common.lathe([(0.0, 0.0), (0.4, 0.04), (0.75, 0.18), (0.75, 0.2), (0.0, 0.03)], 40), col,
                              m["white"], root, smooth_angle=50)
    dish.location = (0.6, -1.4, 0.1)
    dish.rotation_euler = (math.radians(-110), 0, 0)
    if with_capsule:
        c = capsule(col, root, f"{name}-cap")
        c.location = (0, 0, 1.9 + 1.1)                    # its heat shield up, away from the orbiter: it leaves along +Z
    return root


def capsule(col, parent=None, name="vc"):
    m = _m(name)
    root = common.empty(name, col, parent)
    # the aeroshell: a blunt 70-degree cone (the heat shield) toward +Z, the backshell behind it
    common.mesh_object(f"{name}-aeroshell", common.lathe([(0.0, 0.85), (0.5, 0.8), (1.75, 0.35), (1.75, 0.28), (0.0, 0.28)], 64), col,
                       m["shield"], root, smooth_angle=35)
    common.mesh_object(f"{name}-backshell", common.lathe([(1.7, 0.28), (1.4, -0.3), (0.65, -0.9), (0.45, -1.1), (0.0, -1.1)], 64), col,
                       m["white"], root, smooth_angle=35)
    return root


def lander(col, parent=None, name="vl"):
    m = _m(name)
    root = common.empty(name, col, parent)
    body = common.empty(f"{name}-body", col, root, (0, 0, 0.55))
    common.mesh_object(f"{name}-hex", common.lathe([(0.0, 0.0), (0.75, 0.0), (0.75, 0.45), (0.0, 0.45)], 6), col, m["alu"], body)
    legs = bmesh.new()
    for k in range(3):
        a = math.pi / 6 + 2 * math.pi * k / 3
        foot = (1.3 * math.cos(a), 1.3 * math.sin(a), -0.5)
        common.beam((0.65 * math.cos(a), 0.65 * math.sin(a), 0.05), foot, 0.04, legs)
        common.beam((0.45 * math.cos(a + 0.5), 0.45 * math.sin(a + 0.5), 0.0), foot, 0.025, legs)
    common.mesh_object(f"{name}-legs", legs, col, m["alu"], body)
    for k in range(3):
        a = math.pi / 6 + 2 * math.pi * k / 3
        p = common.mesh_object(f"{name}-pad{k}", common.lathe([(0.0, 0.0), (0.15, 0.0), (0.14, 0.06), (0.0, 0.06)], 20), col, m["alu"], body)
        p.location = (1.3 * math.cos(a), 1.3 * math.sin(a), -0.55)
        # a terminal descent engine cluster under the body between the legs
        e = common.mesh_object(f"{name}-tde{k}", r7._chamber(0.08, 0.2), col, m["nozzle"], body, smooth_angle=50)
        e.location = (0.55 * math.cos(a + math.pi / 3), 0.55 * math.sin(a + math.pi / 3), -0.02)
    for k, y in enumerate((-0.35, 0.35)):                  # the RTGs' covers
        common.mesh_object(f"{name}-rtg{k}", common.box((0.35, 0.3, 0.3), (-0.3, y, 0.6)), col, m["white"], body)
    mast = bmesh.new()
    common.beam((0.2, 0.0, 0.45), (0.2, 0.0, 1.2), 0.03, mast)
    for k, y in enumerate((-0.3, 0.3)):
        common.beam((0.5, y, 0.45), (0.5, y, 0.95), 0.025, mast)
    common.mesh_object(f"{name}-mast", mast, col, m["alu"], body)
    d = common.mesh_object(f"{name}-dish", common.lathe([(0.0, 0.0), (0.2, 0.02), (0.38, 0.1), (0.38, 0.11), (0.0, 0.02)], 32), col,
                           m["white"], body, smooth_angle=50)
    d.location = (0.2, 0.0, 1.2)
    d.rotation_euler = (0, math.radians(-60), 0)
    for k, y in enumerate((-0.3, 0.3)):
        c = common.mesh_object(f"{name}-cam{k}", common.lathe([(0.0, 0.0), (0.08, 0.0), (0.08, 0.3), (0.0, 0.3)], 16), col, m["dark"], body,
                               smooth_angle=40)
        c.location = (0.5, y, 0.95)
    arm = common.empty(f"{name}-arm", col, body, (0.75, -0.1, 0.25))
    b = bmesh.new()
    common.beam((0, 0, 0), (1.0, 0, 0), 0.04, b)
    common.mesh_object(f"{name}-arm-boom", b, col, m["white"], arm)
    common.mesh_object(f"{name}-arm-scoop", common.box((0.15, 0.1, 0.1), (1.05, 0, -0.03)), col, m["alu"], arm)
    set_arm(0.0, name)
    return root


def set_arm(u, name="vl"):
    """The sampler's boom stowed (0, its stub against the body) or reached out about 3 m and down to the ground (1)."""
    a = bpy.data.objects[f"{name}-arm"]
    a.scale = (0.3 + 2.7 * u, 1, 1)
    a.rotation_euler = (0, math.radians(14) * u, 0)


def key_arm(f, u, name="vl"):
    set_arm(u, name)
    bpy.data.objects[f"{name}-arm"].keyframe_insert("scale", frame=f)
    bpy.data.objects[f"{name}-arm"].keyframe_insert("rotation_euler", frame=f)


def set_open(u, name="vo"):
    for k in range(4):
        bpy.data.objects[f"{name}-panel{k}"].rotation_euler.y = math.radians(-80) * (1 - u)


def key_open(f, u, name="vo"):
    set_open(u, name)
    for k in range(4):
        bpy.data.objects[f"{name}-panel{k}"].keyframe_insert("rotation_euler", frame=f)


if __name__ == "__main__":
    orbiter(common.collection("vo"))
