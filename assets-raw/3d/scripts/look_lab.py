"""Look lab (2026-11-30): one orbit shot of the detailed LOK over the Earth, like the in-game configuration art, rendered with
several looks in one Blender session, for comparing lighting, grading and materials before they go into the shared code.

    blender -b --factory-startup --python look_lab.py -- <matset> <outdir> "<look>|<look>|..." [res%]

<matset>: now (the model's own materials), contrast, sheen, metal, dark (lab-only material sets). A look is "now" (the pipeline's
current lighting) or a spec "key=value;...": fill (the world's lower-hemisphere fill, 1.0 now), sun (strength), es (the
earthshine lamp's factor), look (punchy, mhc, hc, base: AgX's looks), exp (exposure), gi=1 (EEVEE's fast GI), ao=<m> (cavity
darkening in every craft material), grade=<0..1> (bloom, vignette, a cool lift; sat=<x>), probe=1 (a reflection probe).
Environment: LAB_OVER (lat,lon below), LAB_SUN (the sun's direction), LAB_DIST (the camera's distance factor), LAB_TZ (its aim's
height), and the shared switches (LW_EARTH_SIMPLE, LW_HISTORICAL, LW_NO_WEAR, LW_NO_GREEBLES: the 3D README). The best so far (X:/.../previews/look-lab/):
    LAB_DIST=0.72 LAB_SUN=-0.75,-0.15,0.65 LAB_OVER=20,-40 blender ... -- metal <out>
        "fill=0.6;es=0;look=hc;exp=-0.1;gi=1;grade=1;ao=0.3" 100     (one command)
"""
import math
import os
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
os.environ.setdefault("LW_SOYUZ", "lok")

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import common  # noqa: E402
import earth  # noqa: E402
import style_tests  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
MATSET, OUT, LOOKS = argv[0], Path(argv[1]), argv[2].split("|")
RES = int(argv[3]) if len(argv) > 3 else 67
OUT.mkdir(parents=True, exist_ok=True)

SUN = Vector(tuple(float(x) for x in os.environ.get("LAB_SUN", "-0.55,-0.45,0.62").split(","))).normalized()          # from the camera's left, a little towards it, above
OVER = tuple(float(x) for x in os.environ.get("LAB_OVER", "47.0,37.0").split(","))   # the Sea of Azov and the steppe


def matset(name):
    """Material sets: patched into soyuz_hq.materials before the build."""
    import soyuz_hq
    import surface
    base = soyuz_hq.materials
    if name == "now":
        return
    if name == "contrast":
        def mats(nm):
            m = base(nm)
            # the service module's paint a darker gunmetal, glossier; blankets greyer, less green; frames brighter
            m["grey"] = surface.paint(f"{nm}-hq-gun", (0.16, 0.165, 0.17), roughness=0.28, metallic=0.55, panel=(0.85, 0.55))
            m["green"] = surface.blanket(f"{nm}-hq-green2", (0.5, 0.53, 0.47), pad=0.45, puff=0.55)
            m["green_ball"] = surface.blanket(f"{nm}-hq-green-ball2", (0.5, 0.53, 0.47), pad=0.45, puff=0.55, radius=1.13, sphere=True)
            return m
        soyuz_hq.materials = mats
    if name == "sheen":
        def mats(nm):
            m = base(nm)
            # glossy enamel over metal, white paint with a shine, blankets with a satin sheen
            m["grey"] = surface.paint(f"{nm}-hq-grey4", (0.42, 0.44, 0.45), roughness=0.2, metallic=0.5, panel=(0.85, 0.55))
            m["white"] = surface.paint(f"{nm}-hq-white4", (0.8, 0.8, 0.78), roughness=0.25, metallic=0.1, panel=(2.0, 2.0), lines=0.004)
            m["green"] = surface.blanket(f"{nm}-hq-green4", (0.3, 0.34, 0.29), pad=0.45, puff=0.55, sheen=0.9)
            m["green_ball"] = surface.blanket(f"{nm}-hq-green-ball4", (0.3, 0.34, 0.29), pad=0.45, puff=0.55, radius=1.13, sphere=True, sheen=0.9)
            return m
        soyuz_hq.materials = mats
    if name == "metal":
        def mats(nm):
            m = base(nm)
            # the thumbnails' direction: dark polished metal that mirrors the Earth, white fittings, dark olive blankets
            m["grey"] = surface.paint(f"{nm}-hq-grey5", (0.2, 0.21, 0.22), roughness=0.18, metallic=0.85, panel=(0.85, 0.55))
            m["green"] = surface.blanket(f"{nm}-hq-green5", (0.11, 0.13, 0.1), pad=0.45, puff=0.55, sheen=0.25)
            m["green_ball"] = surface.blanket(f"{nm}-hq-green-ball5", (0.11, 0.13, 0.1), pad=0.45, puff=0.55, radius=1.13, sphere=True, sheen=0.25)
            return m
        soyuz_hq.materials = mats
    if name == "dark":
        def mats(nm):
            m = base(nm)
            # gunmetal service module; the blankets a darker grey-green with more sheen
            m["grey"] = surface.paint(f"{nm}-hq-gun", (0.16, 0.165, 0.17), roughness=0.28, metallic=0.55, panel=(0.85, 0.55))
            m["green"] = surface.blanket(f"{nm}-hq-green3", (0.2, 0.23, 0.2), pad=0.45, puff=0.55, sheen=0.6)
            m["green_ball"] = surface.blanket(f"{nm}-hq-green-ball3", (0.2, 0.23, 0.2), pad=0.45, puff=0.55, radius=1.13, sphere=True, sheen=0.6)
            return m
        soyuz_hq.materials = mats


CENTRE = Vector()


def build():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    import soyuz
    col = common.collection("soyuz")
    root = soyuz.build(col, kind="lok")[0]
    d = Vector((math.cos(math.radians(-28)), math.sin(math.radians(-28)), -0.12)).normalized()
    root.rotation_mode = "QUATERNION"
    root.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in root.children_recursive if o.type == "MESH" for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    centre = (lo + hi) / 2
    CENTRE[:] = centre
    cam = style_tests.camera(name="cam-look", location=tuple(centre + Vector((-6.5, -21.0, 11.5)) * float(os.environ.get("LAB_DIST", "1.0"))), target=tuple(centre + Vector((0.8, 0, float(os.environ.get("LAB_TZ", "1.8")))) * float(os.environ.get("LAB_DIST", "1.0"))),
                             lens=38)
    earth.build(common.collection("orbit"), SUN, altitude=2.5e5, clouds=0.7, over=OVER)
    style_tests.render_settings(samples=32)
    sc = bpy.context.scene
    sc.view_settings.exposure = -0.3
    sc.render.resolution_percentage = RES
    return cam


def world_fill(strength):
    w = bpy.context.scene.world
    for n in w.node_tree.nodes:
        if n.type == "BACKGROUND" and n.inputs["Color"].is_linked and n.inputs["Color"].links[0].from_node.type == "VALTORGB":
            n.inputs["Strength"].default_value = strength


def clouds(amount):
    rot = bpy.data.objects["earth"].matrix_world.to_3x3().normalized()
    earth.surface_material(rot.transposed() @ SUN, amount)


def grade(glare=0.0, vignette=0.0, tint=None, sat=1.0):
    sc = bpy.context.scene
    ng = bpy.data.node_groups.get("lw-grade")
    if ng:
        bpy.data.node_groups.remove(ng)
    ng = bpy.data.node_groups.new("lw-grade", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = ng.nodes.new("CompositorNodeRLayers")
    out = ng.nodes.new("NodeGroupOutput")
    img = rl.outputs["Image"]
    if glare > 0:
        g = ng.nodes.new("CompositorNodeGlare")
        g.inputs["Type"].default_value = "Bloom"
        g.inputs["Threshold"].default_value = 0.9
        g.inputs["Strength"].default_value = glare
        g.inputs["Size"].default_value = 0.6
        ng.links.new(img, g.inputs["Image"])
        img = g.outputs["Image"]
    if tint is not None:
        cb = ng.nodes.new("CompositorNodeColorBalance")
        ng.links.new(img, cb.inputs["Image"])
        lift, gamma, gain = tint
        ins = [s for s in cb.inputs]
        for nm, val in (("Lift", lift), ("Gamma", gamma), ("Gain", gain)):
            for s in ins:
                if s.name == nm and s.type == "RGBA":
                    s.default_value = (*val, 1.0)
        img = cb.outputs["Image"]
    if sat != 1.0:
        hs = ng.nodes.new("CompositorNodeHueSat")
        hs.inputs["Saturation"].default_value = sat
        ng.links.new(img, hs.inputs["Image"])
        img = hs.outputs["Image"]
    if vignette > 0:
        co = ng.nodes.new("CompositorNodeImageCoordinates")
        ng.links.new(rl.outputs["Image"], co.inputs["Image"])
        ln = ng.nodes.new("ShaderNodeVectorMath")
        ln.operation = "LENGTH"
        ng.links.new(co.outputs["Normalized"], ln.inputs[0])
        mr = ng.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.55
        mr.inputs["From Max"].default_value = 1.45
        mr.inputs["To Min"].default_value = 1.0
        mr.inputs["To Max"].default_value = 1.0 - vignette
        ng.links.new(ln.outputs["Value"], mr.inputs["Value"])
        mx = ng.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MULTIPLY"
        mx.inputs["Factor"].default_value = 1.0
        ng.links.new(img, mx.inputs[6])
        ng.links.new(mr.outputs["Result"], mx.inputs[7])
        img = mx.outputs[2]
    ng.links.new(img, out.inputs[0])
    sc.compositing_node_group = ng
    sc.render.use_compositing = True


def no_grade():
    bpy.context.scene.compositing_node_group = None


def lights(sun=None, earthshine=None):
    if sun is not None:
        bpy.data.objects["sun"].data.energy = sun
    if earthshine is not None:
        bpy.data.objects["earthshine"].data.energy = earthshine


def gi(on=True, distance=2.0):
    ev = bpy.context.scene.eevee
    ev.use_fast_gi = on
    if on:
        try:
            ev.fast_gi_method = "GLOBAL_ILLUMINATION"
        except TypeError as e:
            print(e)
        ev.fast_gi_distance = distance
        ev.fast_gi_quality = 0.75
        ev.fast_gi_ray_count = 4
        ev.fast_gi_step_count = 12


def ao(distance=0.25):
    """Cavity darkening: an Ambient Occlusion node multiplied into every craft material's base colour."""
    for mat in bpy.data.materials:
        if not mat.use_nodes or mat.name.startswith("earth") or "lab-ao" in mat.node_tree.nodes:
            continue
        nt = mat.node_tree
        b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b is None:
            continue
        a = nt.nodes.new("ShaderNodeAmbientOcclusion")
        a.name = "lab-ao"
        a.inputs["Distance"].default_value = distance
        a.samples = 8
        src = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].is_linked else None
        if src is not None:
            nt.links.new(src, a.inputs["Color"])
        else:
            a.inputs["Color"].default_value = b.inputs["Base Color"].default_value
        mr = nt.nodes.new("ShaderNodeMix")
        mr.data_type = "RGBA"
        mr.blend_type = "MULTIPLY"
        mr.inputs["Factor"].default_value = 1.0
        nt.links.new(a.outputs["Color"], mr.inputs[6])
        nt.links.new(a.outputs["AO"], mr.inputs[7])
        nt.links.new(mr.outputs[2], b.inputs["Base Color"])


def probe():
    if bpy.data.objects.get("lab-probe"):
        return
    lp = bpy.data.lightprobes.new("lab-probe", "SPHERE")
    ob = bpy.data.objects.new("lab-probe", lp)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = CENTRE
    lp.influence_distance = 12.0
    try:
        lp.clip_start = 0.5
        lp.clip_end = 2.0e7
    except AttributeError as e:
        print(e)


def look(name):
    sc = bpy.context.scene
    base_es = 0.5 * max(0.15, SUN.z * -1 + 0.5)
    # reset to the pipeline's current state
    world_fill(1.0)
    lights(5.0, base_es)
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = -0.3
    no_grade()
    gi(False)
    if name == "now":
        return
    if "=" in name:
        spec = dict(kv.split("=") for kv in name.split(";"))
        world_fill(float(spec.get("fill", 1.0)))
        lights(float(spec.get("sun", 5.0)), base_es * float(spec.get("es", 1.0)))
        sc.view_settings.look = {"punchy": "AgX - Punchy", "mhc": "AgX - Medium High Contrast", "hc": "AgX - High Contrast",
                                 "base": "AgX - Base Contrast"}[spec.get("look", "mhc")]
        sc.view_settings.exposure = float(spec.get("exp", -0.3))
        if spec.get("gi") == "1":
            gi(True)
        if spec.get("ao"):
            ao(float(spec["ao"]))
        if spec.get("probe") == "1":
            probe()
        g = float(spec.get("grade", 0))
        if g > 0:
            cool = float(spec.get("cool", 1.0))
            grade(glare=0.2 * g, vignette=0.35 * g, tint=((1 - 0.015 * cool, 1.0, 1 + 0.03 * cool), (1 - 0.02 * cool, 1.0, 1 + 0.03 * cool),
                                                           (1.03, 1.02, 1.0)), sat=float(spec.get("sat", 1.08)))
        return
    if name.startswith("hard"):                       # A: less fill, deeper shadows, punchier curve, occlusion
        world_fill(0.25)
        lights(6.0, base_es * 0.35)
        sc.view_settings.look = "AgX - Punchy"
        sc.view_settings.exposure = -0.1
        gi(True)
    if name in ("hard-grade", "hard-grade-clouds"):
        grade(glare=0.25, vignette=0.35, tint=((0.985, 1.0, 1.03), (0.98, 1.0, 1.03), (1.03, 1.02, 1.0)), sat=1.08)
    if name == "hard-grade-clouds":
        clouds(0.45)


cam = None
if MATSET != "none":
    matset(MATSET)
cam = build()
for i, nm in enumerate(LOOKS):
    look(nm)
    bpy.context.scene.render.filepath = str(OUT / f"{MATSET}_{i}.png")
    print("LOOK", i, nm)
    import time
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print("WROTE", bpy.context.scene.render.filepath, "RENDER %.1f s" % (time.time() - t0))
