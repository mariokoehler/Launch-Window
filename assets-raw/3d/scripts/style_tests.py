"""Style tests: Juno I on its pad, one still per look, for choosing the replay's 3D style.

    blender -b --python assets-raw/3d/scripts/style_tests.py -- [look ...]

Looks: `clean` (daylight, a clean museum-model look), `archival` (the same frame graded like
1950s colour film: done after the render by `grade_archival.py`), `night` (the launch as it
was, at night under floodlights, with the LOX venting). Stills go to
X:\\Video\\LaunchWindow\\replay-3d\\previews\\style-tests\\.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import juno1  # noqa: E402
import lc26_model  # noqa: E402
import pad  # noqa: E402

LC26_KEY = "J2" if juno1.VARIANT == "juno2" else "JI"
LC26 = lc26_model.model_for(LC26_KEY)    # the user's LC-26 (lc26_model.py) in pad.py's place

OUT = Path(r"X:\Video\LaunchWindow\replay-3d\previews\style-tests")
LOOKS = ("clean", "archival", "night")


def build_scene():
    col = common.collection("juno1")
    root = juno1.build(col)
    if LC26:                                  # (turned round the rocket so its gantry parks behind it, seen from the
        top, _ = lc26_model.build(common.collection("pad"), LC26_KEY, -21.0, 69.0)   # wide shot's camera: launch_clip.CAM_AT)
        lamps = lc26_model.lamps()
    else:
        top, lamps = pad.build(common.collection("pad"))
    root.location.z = top - juno1.z(juno1.BASE_Y)
    root.rotation_euler.z = math.radians(-21)   # the roll stripes' apex towards the camera
    # the oxygen line's coupling at the tail plug: between two fins, at the tail's foot, on the side
    # the cameras see (and the trailer's)
    bpy.context.view_layer.update()
    a = math.radians(225)
    plug = root.matrix_world @ Vector((juno1.BODY_R * 0.82 * math.cos(a), juno1.BODY_R * 0.82 * math.sin(a),
                                      juno1.z(juno1.BASE_Y) + 0.35))
    if LC26:                                  # (the hose to the model's tail coupling)
        plug = lc26_model.coupling(LC26_KEY)
    pad.lox_service(common.collection("pad", clear=False), plug)
    return root, lamps


def render_settings(samples=64):
    sc = bpy.context.scene
    try:
        sc.render.engine = "BLENDER_EEVEE"
    except TypeError as e:
        print(e)
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    sc.render.resolution_percentage = 100
    sc.eevee.taa_render_samples = samples
    sc.eevee.use_raytracing = True
    sc.eevee.use_shadows = True
    sc.eevee.use_volumetric_shadows = True
    sc.eevee.volumetric_tile_size = "4"
    sc.eevee.use_volume_custom_range = False     # haze() narrows it; reset for every look
    sc.eevee.volumetric_samples = 64
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    sc.render.film_transparent = False


def camera(name="cam-pad", location=(-17.0, -44.0, 3.2), target=(0.0, 0.0, 11.0), lens=40):
    cam = bpy.data.objects.get(name)
    if cam is None:
        cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
        bpy.context.scene.collection.objects.link(cam)
    cam.location = location
    d = Vector(target) - Vector(location)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.clip_end = 3000
    bpy.context.scene.camera = cam
    return cam


def world_sky(elevation=32, rotation=200, strength=1.0):
    sc = bpy.context.scene
    world = bpy.data.worlds.get("lw-world") or bpy.data.worlds.new("lw-world")
    sc.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(elevation)
    sky.sun_rotation = math.radians(rotation)
    sky.sun_disc = False      # the sun lamp lights the scene; the disc would be a second sun
    sky.aerosol_density = 1.6
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return world


def world_night():
    sc = bpy.context.scene
    world = bpy.data.worlds.get("lw-world") or bpy.data.worlds.new("lw-world")
    sc.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    # A dark blue-black sky, a touch lighter at the horizon (the glow of the Cape's lights).
    coords = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coords.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.012, 0.010, 0.009, 1)
    ramp.color_ramp.elements[1].position = 0.18
    ramp.color_ramp.elements[1].color = (0.0015, 0.002, 0.004, 1)
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return world


def haze(density):
    """A thin scattering haze through the whole world (the humid night air the lights glow in)."""
    world = bpy.context.scene.world
    nt = world.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    vol = nt.nodes.new("ShaderNodeVolumeScatter")
    vol.inputs["Density"].default_value = density
    vol.inputs["Anisotropy"].default_value = 0.5
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    sc = bpy.context.scene
    # EEVEE's volumes live in a grid along the view: spend it on the stretch round the pad, or
    # small volumes (the vapour) come out blocky.
    sc.eevee.use_volume_custom_range = True
    sc.eevee.volumetric_start = 25.0
    sc.eevee.volumetric_end = 90.0
    sc.eevee.volumetric_tile_size = "2"
    sc.eevee.volumetric_samples = 128


def clear_lights():
    for obj in list(bpy.data.objects):
        if obj.type == "LIGHT":
            bpy.data.objects.remove(obj, do_unlink=True)


def sun(elevation=32, rotation=200, strength=4.0, angle=1.0):
    light = bpy.data.lights.new("sun", "SUN")
    light.energy = strength
    light.angle = math.radians(angle)
    obj = bpy.data.objects.new("sun", light)
    bpy.context.scene.collection.objects.link(obj)
    # The sky's sun_rotation is measured from +Y towards... match by pointing the light along the
    # sky's sun direction: elevation above the horizon, rotation about Z.
    el, rot = math.radians(elevation), math.radians(rotation)
    direction = Vector((math.sin(rot) * math.cos(el), math.cos(rot) * math.cos(el), math.sin(el)))
    obj.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
    # EEVEE scatters once in a volume; boosting the sun there stands in for the many bounces
    # that make real steam bright.
    light.volume_factor = 3.0
    return obj


def floodlights(lamps, target=(0, 0, 11), energy=38000):
    """The pad's floodlights on their poles, plus two banks on the ground on the camera's side
    (the press and tracking positions' lights) so the whole rocket stands out against the sky."""
    banks = [(-9.0, -26.0, 2.0), (7.0, -27.0, 2.0)]
    for i, (x, y, zz) in enumerate(list(lamps) + banks):
        light = bpy.data.lights.new(f"flood{i}", "SPOT")
        light.energy = energy if i < len(lamps) else energy * 0.3
        light.spot_size = math.radians(48)
        light.spot_blend = 0.6
        light.color = (1.0, 0.86, 0.68)
        light.shadow_soft_size = 0.6
        obj = bpy.data.objects.new(f"flood{i}", light)
        obj.location = (x, y, zz)
        d = Vector(target) - Vector((x, y, zz))
        obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(obj)


def vapour(name="lox-vent", origin=(-0.86, -0.25, 8.0), direction=(-1.0, -0.3, -0.14), length=7.0,
           density=1.2, parent="juno1-booster"):
    """The LOX boil-off venting from the tank's side: a stretched volume of noise that thins out
    along its length (as in the photo before launch). Origin and direction in the booster's
    space, so it stays at the vent however the rocket is turned."""
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    import bmesh
    bm = common.box((length, 4.0, 4.0), (length / 2, 0, 0))   # roomy: its edges must never show
    obj = common.mesh_object(name, bm, bpy.context.scene.collection,
                             parent=bpy.data.objects.get(parent))
    obj.location = origin
    obj.rotation_euler = Vector(direction).to_track_quat("X", "Z").to_euler()
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (0.92, 0.94, 0.97, 1)
    vol.inputs["Absorption Color"].default_value = (1, 1, 1, 1)   # scatter, don't darken
    vol.inputs["Anisotropy"].default_value = 0.0
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    coords = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coords.outputs["Object"], sep.inputs[0])
    # Radius of the plume grows along x; density falls off from its axis and along its length.
    radius = nt.nodes.new("ShaderNodeMath")
    radius.operation = "MULTIPLY_ADD"
    nt.links.new(sep.outputs["X"], radius.inputs[0])
    radius.inputs[1].default_value = 0.13
    radius.inputs[2].default_value = 0.18
    yz = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["Y"], yz.inputs["Y"])
    nt.links.new(sep.outputs["Z"], yz.inputs["Z"])
    rlen = nt.nodes.new("ShaderNodeVectorMath")
    rlen.operation = "LENGTH"
    nt.links.new(yz.outputs[0], rlen.inputs[0])
    ratio = nt.nodes.new("ShaderNodeMath")
    ratio.operation = "DIVIDE"
    nt.links.new(rlen.outputs["Value"], ratio.inputs[0])
    nt.links.new(radius.outputs[0], ratio.inputs[1])
    core = nt.nodes.new("ShaderNodeMapRange")
    core.inputs["From Min"].default_value = 0.0
    core.inputs["From Max"].default_value = 1.0
    core.interpolation_type = "SMOOTHSTEP"
    core.inputs["To Min"].default_value = 1.0
    core.inputs["To Max"].default_value = 0.0
    nt.links.new(ratio.outputs[0], core.inputs["Value"])
    along = nt.nodes.new("ShaderNodeMapRange")
    along.inputs["From Min"].default_value = 0.0
    along.inputs["From Max"].default_value = length
    along.inputs["To Min"].default_value = 1.0
    along.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["X"], along.inputs["Value"])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.2
    noise.inputs["Detail"].default_value = 12
    noise.inputs["Roughness"].default_value = 0.65
    noise.inputs["Distortion"].default_value = 1.2      # billows, not a smooth jet
    nt.links.new(coords.outputs["Object"], noise.inputs["Vector"])
    nmap = nt.nodes.new("ShaderNodeMapRange")
    nmap.inputs["From Min"].default_value = 0.38
    nmap.inputs["From Max"].default_value = 0.72
    nmap.inputs["To Min"].default_value = 0.0
    nt.links.new(noise.outputs["Fac"], nmap.inputs["Value"])
    d1 = nt.nodes.new("ShaderNodeMath")
    d1.operation = "MULTIPLY"
    nt.links.new(core.outputs[0], d1.inputs[0])
    nt.links.new(along.outputs[0], d1.inputs[1])
    d2 = nt.nodes.new("ShaderNodeMath")
    d2.operation = "MULTIPLY"
    nt.links.new(d1.outputs[0], d2.inputs[0])
    nt.links.new(nmap.outputs[0], d2.inputs[1])
    d3 = nt.nodes.new("ShaderNodeMath")
    d3.operation = "MULTIPLY"
    d3.inputs[1].default_value = density
    nt.links.new(d2.outputs[0], d3.inputs[0])
    nt.links.new(d3.outputs[0], vol.inputs["Density"])
    obj.data.materials.append(mat)
    return obj


def look_clean():
    render_settings()
    clear_lights()
    world_sky(elevation=28, rotation=260, strength=0.12)
    sun(elevation=28, rotation=260, strength=3.2)   # front-left of the camera
    bpy.context.scene.view_settings.exposure = 0.0
    vapour(density=18.0)


def look_night(lamps):
    render_settings()
    clear_lights()
    world_night()
    floodlights(lamps)
    bpy.context.scene.view_settings.exposure = 0.0
    vapour(density=6.0)
    haze(0.0012)


def render(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    sc = bpy.context.scene
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    print("rendered", path)


def main(looks):
    root, lamps = build_scene()
    camera()
    for look in looks:
        if look in ("clean", "archival"):
            look_clean()
            if (OUT / "clean.png").exists() and look == "archival":
                continue
            render(OUT / "clean.png")
        elif look == "night":
            look_night(lamps)
            render(OUT / "night.png")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    main(argv or LOOKS)
