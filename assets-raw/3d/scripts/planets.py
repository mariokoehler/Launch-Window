"""Planets for the deep-space clips: Venus (a pale, faintly banded cloud ball), Mercury (the Moon's far side drawn
darker: a stand-in, cratered without maria), and a flyby past one (`build_flyby`: Luna 3's, timed to the drawn
flyby sidecars) with any probe; `venus_behind()` swaps the Earth of Ranger's coast for Venus. Used by
mariner10_space.py and mariner5_space.py.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

import common
import earth
import launch_clip
import moon
import ranger_space as rs
import style_tests
import vostok_flight

FPS = 30
smooth = launch_clip.smooth
keyed, cam_keys = rs.keyed, rs.cam_keys

FB_TURN, FB_FORK, FB_JETS = (0.6, 2.4), 3.5, 4.033


def venus_material(name="venus"):
    """A pale cream cloud deck, faintly banded (stretched noise), the limb darkening by the shading alone."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 1.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 6.0)          # bands across the latitudes
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 6.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.72, 0.64, 0.48, 1.0)
    ramp.color_ramp.elements[1].color = (0.93, 0.88, 0.74, 1.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def venus(col, centre, radius):
    o = bpy.data.objects.new("venus", bpy.data.meshes.new("venus"))
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=64, radius=radius)
    bm.to_mesh(o.data)
    bm.free()
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(venus_material())
    col.objects.link(o)
    o.location = centre
    o.rotation_euler = (math.radians(15), 0, 0)
    return o


def mercury(col, centre, toward, scale):
    m = moon.build(col, centre, toward, turn=180.0)          # the Moon's far side: craters, hardly any maria
    m.scale = (scale,) * 3
    for mat in {s.material for o in [m] + list(m.children_recursive) if o.type == "MESH" for s in o.material_slots if s.material}:
        bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if mat.node_tree else None
        if bsdf is not None and not bsdf.inputs["Base Color"].is_linked:
            c = bsdf.inputs["Base Color"].default_value
            bsdf.inputs["Base Color"].default_value = (c[0] * 0.8, c[1] * 0.78, c[2] * 0.75, 1.0)
    return m


def build_flyby(variant, n, planet, ship):
    """`ship(col)` builds the probe, open, its cameras (or instruments) along its -Z."""
    rs.fresh()
    launch_clip.VOLUME_RANGE = (0.1, 120.0)
    rs.black_space(sun_elev=10, sun_rot=200)
    cam = style_tests.camera(location=(-7.0, -9.5, 2.0), target=(10.0, 3.0, 0.0), lens=35)
    cam.data.clip_start, cam.data.clip_end = 0.1, 5.0e6
    dist = 2.6e5
    centre = Vector((dist, dist * 0.25, 0))
    if planet == "venus":
        body = venus(common.collection("planet"), centre, 6.0e4)
    else:
        body = mercury(common.collection("planet"), centre, Vector((-1, -0.25, 0)).normalized(), 0.035)
    bpy.context.view_layer.update()                  # (a new object's matrix_world is stale until then)
    base = body.matrix_world.copy()
    p = ship(common.collection("probe"))
    toward = Vector((1, 0.25, 0)).normalized()
    pcol = common.collection("puffs")
    for f in range(n + 1):
        t = f / FPS
        slide = Vector((0, -dist * 0.05 * (t / 6.4), 0))
        if variant == "failure" and t > FB_FORK:
            slide += Vector((0, -dist * 0.35 * smooth((t - FB_FORK) / 2.5), dist * 0.1 * smooth((t - FB_FORK) / 2.5)))
        body.matrix_world = Matrix.Translation(slide) @ base
        body.keyframe_insert("location", frame=f)
        # its cameras (under the bus, -Z) turning to the planet, then holding there
        aim = Vector((0, -1, 0.3)).normalized().lerp(toward, smooth((t - FB_TURN[0]) / (FB_TURN[1] - FB_TURN[0]))).normalized()
        off = 0.0
        if variant == "glitch" and t > FB_FORK:
            off = math.radians(30) * smooth((t - FB_FORK) / 0.4) * (1 - smooth((t - FB_JETS - 0.1) / 0.8))
        if variant == "failure" and t > FB_FORK:
            off = math.radians(70) * smooth((t - FB_FORK) / 2.0)
        att = Matrix.Rotation(off, 4, "Z") @ Vector((0, 0, -1)).rotation_difference(aim).to_matrix().to_4x4()
        keyed(p, f, att)
        cam_keys(cam, f, Vector((-7.0, -9.5, 2.0)) + Vector((0.06, 0.04, 0)) * t, Vector((10.0, 3.0, 0.0)))
    if variant != "success":
        vostok_flight.jets(pcol, "jet", Vector((0.5, 0.9, 0.3)), int(round(FB_JETS * FPS)), n, Vector((0, 1, 0)), 81)
    rs.blur(0.2)


def venus_behind():
    """After Ranger's coast: Venus where the Earth was (a cloud ball the globe's size, carried by the globe's keys)."""
    globe = next(o for o in bpy.data.objects if o.name.startswith("earth") and o.type == "MESH" and "atmos" not in o.name)
    v = venus(common.collection("planet"), Vector(), earth.R * 0.95)
    v.parent = globe
    v.matrix_parent_inverse = Matrix()
    v.location = (0, 0, 0)
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith("earth"):
            o.hide_render = True
    return v
