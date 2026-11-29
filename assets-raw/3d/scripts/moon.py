"""The Moon, real size (radius 1,737.4 km), for the clips that go there: NASA's LRO colour map
(`textures/fetch_moon.py`, public domain) on a sphere, a little relief drawn from the map's own light
and dark (craters' rims and floors), rough grey regolith, lit by the scene's sun. `turn` puts a
longitude towards the camera (0: the near side's centre).

`build(col, at, facing, turn=0.0)` returns the Moon object: its centre at `at`, the map's longitude
`turn` (degrees) facing the direction `facing` (a vector from the Moon towards the viewer).
"""
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

import common

R = 1.7374e6
MAP = Path(__file__).resolve().parents[1] / "textures" / "moon" / "color.jpg"


def material():
    mat = bpy.data.materials.get("moon") or bpy.data.materials.new("moon")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    uv = nt.nodes.new("ShaderNodeTexCoord")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = common.image(MAP)
    tex.interpolation = "Cubic"
    nt.links.new(uv.outputs["UV"], tex.inputs["Vector"])
    gain = nt.nodes.new("ShaderNodeBrightContrast")
    gain.inputs["Bright"].default_value = 0.02
    gain.inputs["Contrast"].default_value = 0.15
    nt.links.new(tex.outputs["Color"], gain.inputs["Color"])
    nt.links.new(gain.outputs["Color"], bsdf.inputs["Base Color"])
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(tex.outputs["Color"], bw.inputs[0])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 2000.0
    nt.links.new(bw.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.95
    bsdf.inputs["Specular IOR Level"].default_value = 0.1
    mat.diffuse_color = (0.45, 0.45, 0.43, 1)
    return mat


def build(col, at, facing, turn=0.0, segments=192):
    bm = bmesh.new()
    bm.loops.layers.uv.new("UVMap")              # calc_uvs fills a layer that must already be there
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=segments // 2, radius=R, calc_uvs=True)
    me = bpy.data.meshes.new("moon")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(material())
    obj = bpy.data.objects.new("moon", me)
    col.objects.link(obj)
    obj.visible_shadow = False
    # the sphere's UV seam is at -X; the map's centre (longitude 0) faces +X: turn it to `facing`
    spin = Matrix.Rotation(math.radians(-turn), 4, "Z")
    aim = Vector((1, 0, 0)).rotation_difference(Vector(facing).normalized()).to_matrix().to_4x4()
    obj.matrix_world = Matrix.Translation(Vector(at)) @ aim @ spin
    # far off: a far clip beyond it, and a near clip not too near (5 cm against thousands of km left
    # no depth precision: the sphere drew blank white)
    for cam in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        cam.data.clip_end = max(cam.data.clip_end, (Vector(at).length + R) * 1.2)
        cam.data.clip_start = max(cam.data.clip_start, 0.5)
    return obj


if __name__ == "__main__":
    build(common.collection("moon"), (0, 6.0e7, 0), (0, -1, 0))
