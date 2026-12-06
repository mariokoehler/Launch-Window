"""Launch Complex 37 at Cape Canaveral, 1965 (pad 37B, the Saturn I's), for the Saturn I's pad clips.

From the accounts (Moonport, SP-4204; the Canaveral Space Museum's LC-37 page; Wikipedia's LC-37): two
pads, each with its own launch pedestal and an umbilical tower (82 m, on a 10 m square base, swing
arms reaching the stages); one mobile service structure (92 m, the largest wheeled structure of its
day) on rails serving both, rolled back before launch; a domed blockhouse. The Cape's flat scrub round
it. The rest is plausible rather than surveyed.

The rocket's axis is at the origin; `build(col)` returns the pedestal's top (where the rocket's engines'
exits sit). Names the clips rely on: `lc37-arm<k>` (pivots at the tower: `swing_arms`),
`lc37-service` (the service structure, `roll_service`), Bullet's colliders `lc37-ground`,
`lc37-pedestal`, `lc37-tower`.
"""
import math
import random

import bmesh
import bpy
from mathutils import Vector

import common
import craft_models
import lc37_model
import pad

MODEL = lc37_model.MODEL     # the user's model of the pad (lc37_model.py): build, arms, roll_service, COLLIDERS hand over

PEDESTAL_TOP = 8.2
TOWER_AT = Vector((-14.0, 0.0, 0.0))      # the umbilical tower beside the rocket (the camera sees it to the left)
TOWER_W = 10.0
TOWER_H = 82.0
ARM_Z = (11.5, 22.0, 33.0, 43.5, 47.5)    # swing arms: S-I, S-IV low, S-IV high, IU, CSM
ARM_HEAD = 2.6                            # the arms' heads' centres from the rocket's axis
if craft_models.SATURN_ON:                # the Saturn IB model (saturn1.py): its tail, its tanks, the interstage, the S-IVB, the IU
    ARM_Z = tuple(round(PEDESTAL_TOP + z, 2) for z in (3.3, 13.8, 27.0, 36.5, 42.7))
    ARM_HEAD = 3.6
SERVICE_PARK = Vector((0.0, 190.0, 0.0))  # rolled back along its rails
SERVICE_H = 92.0


def _m(bm):
    me = bpy.data.meshes.new("tmp")
    bm.to_mesh(me)
    bm.free()
    pad._TMP.append(me)
    return me


def _materials():
    m = pad._materials()
    m["orange"] = pad._painted("lc37-orange", (0.6, 0.18, 0.05), (0.42, 0.13, 0.05))
    m["grey"] = pad._noise_mix("lc37-concrete", (0.3, 0.29, 0.27), (0.42, 0.41, 0.38), 0.7, 0.9)
    return m


def _pedestal(col, m):
    """The launch pedestal: a concrete block with a hole through it for the exhaust, the
    hold-down arms on its top, the flame deflector under it."""
    bm = bmesh.new()
    h = PEDESTAL_TOP
    for (ax, bx, ay, by) in ((-8, 8, 4.2, 8), (-8, 8, -8, -4.2), (-8, -4.2, -4.2, 4.2), (4.2, 8, -4.2, 4.2)):
        bm.from_mesh(_m(common.box((bx - ax, by - ay, h), ((ax + bx) / 2, (ay + by) / 2, h / 2))))
    common.mesh_object("lc37-pedestal", bm, col, m["grey"])
    arms = bmesh.new()
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        common.beam((4.0 * math.cos(a), 4.0 * math.sin(a), h), (3.2 * math.cos(a), 3.2 * math.sin(a), h + 1.4), 0.35, arms)
    common.mesh_object("lc37-holddowns", arms, col, m["steel"])
    d = common.mesh_object("lc37-deflector", common.prism([(-3.6, 0.2), (0, 3.4), (3.6, 0.2)], 7.0), col, m["steel"])
    d.rotation_euler.z = math.pi / 2
    apron = bmesh.new()
    bmesh.ops.create_circle(apron, cap_ends=True, segments=96, radius=55)
    common.mesh_object("lc37-apron", apron, col, m["concrete"]).location.z = 0.01


def _tower(col, m):
    bm = pad.lattice_tower(TOWER_W, TOWER_W, TOWER_H, 24, 0.22)
    o = common.mesh_object("lc37-tower", bm, col, m["orange"])
    o.location = TOWER_AT
    top = common.mesh_object("lc37-tower-crane", common.box((TOWER_W + 2, 3.0, 2.5), (0, 0, TOWER_H + 1.2)), col,
                             m["orange"], o)
    return o


def _arms(col, m):
    """The swing arms from the tower to the rocket, each pivoting at the tower's face."""
    out = []
    reach = -TOWER_AT.x - TOWER_W / 2 - ARM_HEAD
    for k, z in enumerate(ARM_Z):
        pivot = common.empty(f"lc37-arm{k}", col, None, (TOWER_AT.x + TOWER_W / 2, -TOWER_W / 2 + 1.0, z))
        bm = pad.lattice_tower(1.8, 1.4, reach, 6, 0.08)
        arm = common.mesh_object(f"lc37-arm{k}-truss", bm, col, m["orange"], pivot)
        # the lattice is built up its Z: lay it along +X, from the pivot towards the rocket
        arm.rotation_euler = (0, math.radians(90), 0)
        arm.location = (0, TOWER_W / 2 - 1.0, 0)
        common.mesh_object(f"lc37-arm{k}-head", common.box((0.8, 2.0, 1.2), (reach, TOWER_W / 2 - 1.0, 0)), col,
                           m["steel"], pivot)
        out.append(pivot)
    return out


def swing_arms(arms, schedule, n, fps=30):
    """Keys each arm swinging away from the rocket about its pivot (round the tower's face, 80
    degrees): `schedule` is a list of (start, seconds) per arm, or None to leave it in."""
    for p, when in zip(arms, schedule):
        for f in range(n + 1):
            t = f / fps
            u = 0.0 if when is None else max(0.0, min(1.0, (t - when[0]) / when[1]))
            p.rotation_euler = (0, 0, -math.radians(80) * (u * u * (3 - 2 * u)))
            p.keyframe_insert("rotation_euler", frame=f)


def _service(col, m):
    """The mobile service structure, rolled back on its rails: a tall open box of lattice with
    enclosed platforms, its open side towards the pad."""
    s = common.empty("lc37-service", col, None, tuple(SERVICE_PARK))
    bm = bmesh.new()
    for x in (-14, 14):
        bm.from_mesh(_m(pad.lattice_tower(10, 26, SERVICE_H, 22, 0.3, origin=(x, 0))))
    for z in (20, 36, 52, 66, 78):
        bm.from_mesh(_m(common.box((36, 26, 4.5), (0, 0, z))))
    bm.from_mesh(_m(common.box((38, 28, 5), (0, 0, SERVICE_H + 2.5))))
    common.mesh_object("lc37-service-frame", bm, col, m["orange"], s)
    trucks = bmesh.new()
    for x in (-16, -12, 12, 16):
        for y in (-12, 12):
            trucks.from_mesh(_m(common.box((3, 5, 2.4), (x, y, 1.2))))
    common.mesh_object("lc37-service-trucks", trucks, col, m["steel"], s)
    rails = bmesh.new()
    for x in (-16, -12, 12, 16):
        common.beam((x, -40, 0.08), (x, SERVICE_PARK.y + 30, 0.08), 0.25, rails)
    common.mesh_object("lc37-rails", rails, col, m["rail"])
    return s


def standin_roll_service(service, start, seconds, n, fps=30, distance=170.0, last=None):
    """Keys the service structure rolling back `distance` metres along its rails (it stands at the
    pad until `start`). `last`: the clip opens with it that many metres short of its park, already
    rolling, and it eases in over `seconds` (a structure this size moves slowly: user, 2026-11-29)."""
    park = SERVICE_PARK.copy()
    near = park - Vector((0.0, last if last is not None else distance, 0.0))
    for f in range(n + 1):
        t = f / fps
        u = max(0.0, min(1.0, (t - start) / seconds))
        ease = 1 - (1 - u) ** 2 if last is not None else u * u * (3 - 2 * u)
        service.location = near.lerp(park, ease)
        service.keyframe_insert("location", frame=f)


def build(col):
    if MODEL:                                             # (the command module's arm only with a CSM on top)
        import os
        return lc37_model.build(col, csm=os.environ.get("LW_SATURN", "1") == "1")
    m = _materials()
    ground = bmesh.new()
    bmesh.ops.create_grid(ground, x_segments=1, y_segments=1, size=3000)
    common.mesh_object("lc37-ground", ground, col, m["ground"]).location.z = -0.02
    _pedestal(col, m)
    _tower(col, m)
    _arms(col, m)
    _service(col, m)
    # the blockhouse: a low concrete dome off to the side
    dome = bmesh.new()
    bmesh.ops.create_uvsphere(dome, u_segments=48, v_segments=24, radius=24)
    for v in dome.verts:
        v.co.z = max(0.0, v.co.z) * 0.45
    o = common.mesh_object("lc37-blockhouse", dome, col, m["grey"], smooth_angle=50)
    o.location = (260.0, -230.0, 0.0)
    pad.distant_complexes(col, m)
    rnd = random.Random(37)
    scrub = bmesh.new()
    for ring, count, (w0, w1), (h0, h1) in (((380, 1100), 700, (12, 34), (4, 11)),
                                            ((70, 320), 500, (1.5, 5), (0.6, 1.8))):
        for _ in range(count):
            a = rnd.uniform(0, 2 * math.pi)
            dist = rnd.uniform(*ring)
            x, y = dist * math.cos(a), dist * math.sin(a)
            if -40 < x < 40 and -20 < y < SERVICE_PARK.y + 40:
                continue
            b = bmesh.new()
            bmesh.ops.create_icosphere(b, subdivisions=1, radius=0.5)
            w, h = rnd.uniform(w0, w1), rnd.uniform(h0, h1)
            for v in b.verts:
                v.co.x = v.co.x * w + x
                v.co.y = v.co.y * w + y
                v.co.z = (v.co.z + 0.2) * h
            scrub.from_mesh(_m(b))
    common.mesh_object("lc37-scrub", scrub, col, common.material("lc37-bush", (0.06, 0.08, 0.04), roughness=0.9),
                       smooth_angle=60)
    pad._cleanup()
    return PEDESTAL_TOP


def standin_arms():
    return [bpy.data.objects[f"lc37-arm{k}"] for k in range(len(ARM_Z))]


COLLIDERS = lc37_model.COLLIDERS if MODEL else ("lc37-ground", "lc37-apron", "lc37-pedestal", "lc37-deflector", "lc37-tower")
arms = lc37_model.arms if MODEL else standin_arms
roll_service = lc37_model.roll_service if MODEL else standin_roll_service


if __name__ == "__main__":
    build(common.collection("lc37"))
