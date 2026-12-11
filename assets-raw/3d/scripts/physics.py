"""Rigid-body debris (Blender's Bullet) for the 3D clips: pieces that fly apart, tumble, hit the
ground, bounce and settle, then baked to plain keyframes so any frame renders on its own (the
clips render in several processes, each a slice of the frames).

- `joined(name, parts, frame, col)`: several mesh objects as one rigid piece, its origin at the
  middle of its bounds (Bullet's centre of mass); materials that read object coordinates (the
  paint maps) are copied with the offset that keeps them in place.
- `simulate(pieces, release, last, colliders)`: each piece follows its keyed motion as an animated
  body until `release`, then is let go with the velocity that motion had (the rocket's momentum and
  the blast's kick, as keyed in its last frames); returns each piece's world positions per frame
  and leaves it keyed frame by frame, with the rigid bodies removed.
"""
import bmesh
import bpy
from mathutils import Matrix, Vector

import common


def _coords_offset(mat, offset, name):
    """A copy of `mat` whose object coordinates are shifted by `offset` (for a part moved into a
    joined piece whose origin isn't the part's own)."""
    nodes = mat.node_tree.nodes if mat.use_nodes else []
    tc = [n for n in nodes if n.type == "TEX_COORD" and n.outputs["Object"].is_linked]
    if not tc or offset.length < 1e-6:
        return mat
    copy = bpy.data.materials.get(name) or mat.copy()
    copy.name = name
    nt = copy.node_tree
    for coords in [n for n in nt.nodes if n.type == "TEX_COORD"]:
        links = [l for l in nt.links if l.from_socket == coords.outputs["Object"]]
        if not links:
            continue
        add = nt.nodes.new("ShaderNodeVectorMath")
        add.operation = "ADD"
        add.inputs[1].default_value = offset
        nt.links.new(coords.outputs["Object"], add.inputs[0])
        for l in links:
            to = l.to_socket
            nt.links.remove(l)
            nt.links.new(add.outputs[0], to)
    return copy


def joined(name, parts, space, col):
    """One mesh object from `parts`, built in the space of the 4x4 matrix `space` (the parts'
    world matrices taken relative to it), its origin moved to the middle of its bounds. Returns the
    object and that middle, in `space`."""
    bpy.context.view_layer.update()
    inv = space.inverted()
    bm = bmesh.new()
    materials = []
    chunks = []
    for part in parts:
        rel = inv @ part.matrix_world
        me = part.data.copy()
        me.transform(rel)
        before = len(bm.faces)
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        chunks.append((part, rel, before, len(bm.faces)))
        bpy.data.meshes.remove(me)
    zs = [v.co for v in bm.verts]
    lo = Vector((min(v.x for v in zs), min(v.y for v in zs), min(v.z for v in zs)))
    hi = Vector((max(v.x for v in zs), max(v.y for v in zs), max(v.z for v in zs)))
    mid = (lo + hi) / 2
    for v in bm.verts:
        v.co -= mid
    bm.faces.ensure_lookup_table()
    for part, rel, a, b in chunks:
        slots = list(part.data.materials)
        first = next((m for m in slots if m), None)
        if first is None:
            continue
        mapped = {}                                     # each face keeps its own slot's material (the models have many)
        for i in range(a, b):
            f = bm.faces[i]
            j = f.material_index if f.material_index < len(slots) else 0
            if j not in mapped:
                src = slots[j] or first
                # the part's own object coordinates are (piece coords + mid - its origin in `space`)
                mat = _coords_offset(src, mid - rel.translation, f"{src.name}@{name}")
                if mat not in materials:
                    materials.append(mat)
                mapped[j] = materials.index(mat)
            f.material_index = mapped[j]
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in materials:
        me.materials.append(m)
    for poly in me.polygons:
        poly.use_smooth = True
    me.set_sharp_from_angle(angle=1.0)
    obj = bpy.data.objects.new(name, me)
    col.objects.link(obj)
    return obj, mid


def _rigid(obj, kind, **props):
    vl = bpy.context.view_layer
    for o in vl.objects:
        o.select_set(False)
    vl.objects.active = obj
    obj.select_set(True)
    bpy.ops.rigidbody.object_add(type=kind)
    obj.select_set(False)
    rb = obj.rigid_body
    for key, value in props.items():
        setattr(rb, key, value)
    return rb


def simulate(pieces, release, last, colliders, fps=30, gravity=True, self_collide=True, shy=None):
    """`pieces`: (object, mass) already keyed (location and rotation) up to `release`. Runs Bullet
    from a little before `release` to `last` and bakes the result to keyframes. `self_collide=False`: the pieces pass
    through each other (each in its own collision collection), meeting only the colliders: for pieces whose convex hulls
    start inside one another (the Saturn I's interleaved tanks), which Bullet would push apart at hundreds of m/s. `shy`
    (with `self_collide=False`): {piece's name: colliders it passes through} (a hull that starts inside one)."""
    sc = bpy.context.scene
    if sc.rigidbody_world is None:
        bpy.ops.rigidbody.world_add()
    w = sc.rigidbody_world
    start = max(sc.frame_start, release - 3)
    w.point_cache.frame_start = start
    w.point_cache.frame_end = last
    w.substeps_per_frame = 12
    w.solver_iterations = 25
    w.time_scale = 1.0
    # in orbit (or anywhere in free fall) the pieces fall together: in a frame that falls with
    # them, there's no gravity, only their motion relative to each other
    w.effector_weights.gravity = 1.0 if gravity else 0.0
    for c in colliders:
        rb = _rigid(c, "PASSIVE", collision_shape="MESH", friction=0.8, restitution=0.15)
        if not self_collide:
            rb.collision_collections = [True] * 20
    for i, (obj, mass) in enumerate(pieces):
        rb = _rigid(obj, "ACTIVE", collision_shape="CONVEX_HULL", mass=mass, friction=0.7,
                    restitution=0.08, linear_damping=0.04, angular_damping=0.25)     # dead landings: heavy metal, not toys
        if not self_collide:
            rb.collision_collections = [k == 1 + i % 19 for k in range(20)]
            for c in (shy or {}).get(obj.name, ()):
                c.rigid_body.collision_collections[1 + i % 19] = False
        for f, kin in ((start, True), (release - 1, True), (release, False)):
            rb.kinematic = kin
            rb.keyframe_insert("kinematic", frame=f)
    track = {obj.name: {} for obj, _ in pieces}
    for f in range(start, last + 1):
        sc.frame_set(f)
        for obj, _ in pieces:
            track[obj.name][f] = obj.matrix_world.copy()
    # Bake: the simulated motion as keyframes, the rigid bodies gone.
    for obj, _ in pieces:
        obj.rotation_mode = "QUATERNION"
        prev = None
        for f in range(release, last + 1):
            loc, rot, scale = track[obj.name][f].decompose()
            if prev is not None:
                rot.make_compatible(prev)        # the short way round between frames
            prev = rot
            obj.location = loc
            obj.rotation_quaternion = rot
            obj.keyframe_insert("location", frame=f)
            obj.keyframe_insert("rotation_quaternion", frame=f)
    for obj in [o for o, _ in pieces] + list(colliders):
        vl = bpy.context.view_layer
        for o in vl.objects:
            o.select_set(False)
        vl.objects.active = obj
        obj.select_set(True)
        bpy.ops.rigidbody.object_remove()
        obj.select_set(False)
    bpy.ops.rigidbody.world_remove()
    return track


def plate(name, size, mat, col):
    """A small bent panel: a shard of skin for the breakup's smaller debris."""
    bm = bmesh.new()
    sx, sy = size
    verts = []
    n = 4
    for i in range(n + 1):
        for j in range(2):
            x = (i / n - 0.5) * sx
            z = (j - 0.5) * sy
            y = 0.08 * sx * (1 - (2 * i / n - 1) ** 2)
            verts.append(bm.verts.new((x, y, z)))
    for i in range(n):
        a, b, c, d = verts[2 * i], verts[2 * i + 2], verts[2 * i + 3], verts[2 * i + 1]
        bm.faces.new((a, b, c, d))
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.04)
    obj = common.mesh_object(name, bm, col, mat)
    return obj
