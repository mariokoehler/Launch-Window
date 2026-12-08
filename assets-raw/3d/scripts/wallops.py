"""Wallops Island, Launch Area 3 (1970), the Scout's pad, for the Scout clips: a concrete pad on the
island's flat marsh, the Atlantic to the east; the Scout's launcher, a lattice boom on a turntable that
raises the rocket from horizontal to its launch angle (about 82 degrees here) and holds it on its rail;
the shelter it was assembled in, rolled back on rails; a blockhouse. Plausible, not surveyed *(check
against photographs: the launcher's form, the shelter)*.

The boom's pivot is at the origin, the rocket rides on it (`build` returns the pivot, the rocket's
root goes under it). The launch heads east (+X) over the sea. Names: `wallops-boom` (the pivot: its
rotation about Y raises it), `wallops-shelter` (`roll_shelter`), colliders `wallops-ground`, `wallops-pad`.
"""
import math
import random

import bmesh
import bpy
from mathutils import Vector

import common
import pad
import wallops_model

MODEL = wallops_model.MODEL      # the user's LA-3A (wallops_model.py) in place of our launcher, pad and shelter

ELEVATION = 82.0         # degrees above the horizon at launch
BOOM_LEN = 18.0
RAIL_OFF = 0.75          # the rocket's axis off the boom's
SHELTER_NEAR = Vector((11.0, 0.0, 0.0))      # over the rocket lying on the lowered boom
SHELTER_PARK = Vector((11.0, 42.0, 0.0))     # rolled sideways off it
UMBILICAL_FOOT = Vector((1.5, -6.0, 0.5)) if MODEL else Vector((-3.0, -5.0, 0.5))   # (the model's turntable's clear)


def _m(bm):
    me = bpy.data.meshes.new("tmp")
    bm.to_mesh(me)
    bm.free()
    pad._TMP.append(me)
    return me


def _marsh():
    mat = pad._noise_mix("wallops-marsh", (0.16, 0.18, 0.09), (0.3, 0.3, 0.15), 0.02, 0.9, detail=10.0)
    return mat


def build(col):
    m = pad._materials()
    ground = bmesh.new()
    bmesh.ops.create_grid(ground, x_segments=1, y_segments=1, size=1200)
    g = common.mesh_object("wallops-ground", ground, col, _marsh())
    g.location = (-200.0, 0, -0.02)
    sea = bmesh.new()
    bmesh.ops.create_grid(sea, x_segments=1, y_segments=1, size=60000)
    s = common.mesh_object("wallops-sea", sea, col, common.material("wallops-water", (0.02, 0.06, 0.09), roughness=0.08))
    s.location = (61000.0, 0, -0.4)
    beach = common.mesh_object("wallops-beach", common.box((60, 2400, 0.3), (1020, 0, -0.1)), col,
                               pad._noise_mix("wallops-sand", (0.45, 0.42, 0.33), (0.58, 0.54, 0.43), 0.1, 0.95))
    if MODEL:
        pivot = wallops_model.build(col)
        if wallops_model.SURROUNDINGS is not None:     # the user's island (cape_surroundings, CC_WI3) in place of ours
            for o in (s, beach):
                o.hide_render = o.hide_viewport = True
            g.hide_render = True                       # (only from the render: the debris' rigid bodies still meet it)
        else:
            pad.blockhouse(col, m, (-60.0, -90.0, 0.0), math.radians(70))
            _reeds(col)
        pad._cleanup()
        return pivot
    common.mesh_object("wallops-pad", common.box((26, 26, 0.5), (0, 0, 0.25)), col, m["concrete"])
    # the launcher: a turntable, the boom on its pivot
    common.mesh_object("wallops-turntable", common.lathe([(0.0, 0.5), (3.2, 0.5), (3.2, 1.3), (0.0, 1.3)], 48), col, m["steel"])
    pivot = common.empty("wallops-boom", col, None, (0, 0, 2.2))
    boom = pad.lattice_tower(1.4, 1.0, BOOM_LEN, 14, 0.09)
    common.mesh_object("wallops-boom-truss", boom, col, m["steel"], pivot).location = (-RAIL_OFF - 0.7, 0, 0)
    rail = bmesh.new()
    common.beam((-RAIL_OFF + 0.35, 0, 0.5), (-RAIL_OFF + 0.35, 0, BOOM_LEN), 0.18, rail)
    common.mesh_object("wallops-rail", rail, col, m["steel"], pivot)
    jack = bmesh.new()
    common.beam((-4.5, 0, -1.2), (-1.4, 0, 6.0), 0.4, jack)
    common.mesh_object("wallops-jack", jack, col, m["steel"])
    # the shelter, rolled back on its rails
    shelter = common.empty("wallops-shelter", col, None, tuple(SHELTER_PARK))
    # a shell open towards the rocket's side (-Y) and the ground: it rolls off over the rocket (a closed
    # box passed through it: user, 2026-11-29)
    sb = bmesh.new()
    for size, at in (((30.0, 9.0, 0.3), (0, 0, 8.35)),                  # the roof
                     ((30.0, 0.3, 8.5), (0, 4.35, 4.25)),                 # the back wall
                     ((0.3, 9.0, 8.5), (-14.85, 0, 4.25)), ((0.3, 9.0, 8.5), (14.85, 0, 4.25))):   # the ends
        sb.from_mesh(_m(common.box(size, at)))
    common.mesh_object("wallops-shelter-body", sb, col, pad._corrugated("wallops-shelter-skin", (0.7, 0.68, 0.62)), shelter)
    rails = bmesh.new()
    for x in (-3.5, 25.5):
        common.beam((x, -8.0, 0.55), (x, 56.0, 0.55), 0.2, rails)
    common.mesh_object("wallops-rails", rails, col, m["rail"])
    pad.blockhouse(col, m, (-60.0, -90.0, 0.0), math.radians(70))
    _reeds(col)
    pad._cleanup()
    return pivot


def _reeds(col):
    rnd = random.Random(70)
    grass = bmesh.new()
    for _ in range(1800):
        x, y = rnd.uniform(-900, 900), rnd.uniform(-900, 900)
        if -40 < x < 40 and -40 < y < 40 or x > 980:
            continue
        b = bmesh.new()
        bmesh.ops.create_icosphere(b, subdivisions=1, radius=0.5)
        w, h = rnd.uniform(1.0, 3.5), rnd.uniform(0.3, 0.9)
        for v in b.verts:
            v.co.x = v.co.x * w + x
            v.co.y = v.co.y * w + y
            v.co.z = (v.co.z + 0.2) * h
        grass.from_mesh(_m(b))
    common.mesh_object("wallops-grass", grass, col, common.material("wallops-reeds", (0.12, 0.13, 0.06), roughness=0.9),
                       smooth_angle=60)


def raise_boom(pivot, start, seconds, n, fps=30, hold=None, final=ELEVATION):
    """Keys the boom rising from horizontal to `final` degrees (over `seconds` from `start`); `hold`:
    (when, how long) a stall part way."""
    for f in range(n + 1):
        t = f / fps
        if hold is not None and t > hold[0]:
            t = max(hold[0], t - hold[1])
        u = max(0.0, min(1.0, (t - start) / seconds)) if seconds > 0 else 1.0
        el = final * (u * u * (3 - 2 * u))
        pivot.rotation_euler = (0, math.radians(90 - el), 0)      # tips towards +X (the sea)
        pivot.keyframe_insert("rotation_euler", frame=f)


def roll_shelter(start, seconds, n, fps=30, parked=True):
    if MODEL:                                       # the model's: along -X over the lying launcher, back to its park
        for f in range(n + 1):
            u = 1.0 if parked else max(0.0, min(1.0, (f / fps - start) / seconds))
            wallops_model.shelter_at(u * u * (3 - 2 * u)).keyframe_insert("location", frame=f)
        return
    s = bpy.data.objects["wallops-shelter"]
    near = SHELTER_NEAR
    for f in range(n + 1):
        t = f / fps
        u = 1.0 if parked else max(0.0, min(1.0, (t - start) / seconds))
        s.location = near.lerp(SHELTER_PARK, u * u * (3 - 2 * u))
        s.keyframe_insert("location", frame=f)


def umbilical(col, plug):
    """The umbilical cable from its mast's foot to the plug on the rocket's side (`plug`, world):
    returns its pivot at the foot (rotate about the pivot's local X to drop it away)."""
    pivot = common.empty("wallops-umbilical", col, None, tuple(UMBILICAL_FOOT))
    d = plug - UMBILICAL_FOOT
    pivot.rotation_euler = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
    cable = bmesh.new()
    common.beam((0, 0, 0), (0, 0, d.length), 0.09, cable)
    common.mesh_object("wallops-umbilical-cable", cable, col, common.material("wallops-cable", (0.04, 0.04, 0.04), roughness=0.6),
                       pivot)
    common.mesh_object("wallops-umbilical-plug", common.box((0.3, 0.3, 0.4), (0, 0, d.length)), col,
                       common.material("wallops-plug", (0.6, 0.6, 0.58), roughness=0.4, metallic=0.7), pivot)
    mast = bmesh.new()
    common.beam((UMBILICAL_FOOT.x, UMBILICAL_FOOT.y, 0.5), (UMBILICAL_FOOT.x, UMBILICAL_FOOT.y, 3.0), 0.25, mast)
    common.mesh_object("wallops-umbilical-mast", mast, col, common.material("wallops-mast", (0.3, 0.3, 0.3), roughness=0.5, metallic=0.5))
    return pivot


COLLIDERS = ("wallops-ground", "wallops-pad", "wallops-turntable") + (wallops_model.COLLIDERS if MODEL else ())


if __name__ == "__main__":
    build(common.collection("wallops"))
