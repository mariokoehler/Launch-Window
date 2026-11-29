"""The lift-off still: Juno I a few metres off the stand, flame and pad cloud, daylight, then
graded `archival` without grain (the chosen look, user 2026-11-29).

    blender -b --python assets-raw/3d/scripts/liftoff_test.py
    python assets-raw/3d/scripts/grade_archival.py <out>/liftoff.png <out>/liftoff-archival.png --no-grain
"""
import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
import exhaust  # noqa: E402
import juno1  # noqa: E402
import style_tests  # noqa: E402

RISE = 4.0           # metres off the stand


def build():
    root, lamps = style_tests.build_scene()
    root.location.z += RISE
    # Further back on a longer lens than the pad stills: the gantry no longer leans.
    style_tests.camera(location=(-26.0, -67.0, 3.0), target=(0.0, 0.0, 12.5), lens=55)
    style_tests.look_clean()
    for name in ("lox-vent",):               # the vent closes before lift-off
        obj = bpy.data.objects.get(name)
        if obj:
            bpy.data.objects.remove(obj, do_unlink=True)

    col = common.collection("exhaust")
    nozzle = bpy.data.objects["juno1-nozzle"]
    exit_ = common.empty("juno1-nozzle-exit", col, nozzle.parent,
                         (0, 0, juno1.z(juno1.NOZZLE_Y)))
    exhaust.flame(exit_, col, nozzle_r=juno1.r(21), length=7.0)
    bpy.context.view_layer.update()
    at = exit_.matrix_world.translation
    light = exhaust.flame_light((at.x, at.y, max(at.z - 2.5, 0.8)), col, energy=70000,
                                color=(1.0, 0.42, 0.13))

    # The cloud rolls out both ways across the camera's view from the deflector.
    cam = bpy.context.scene.camera
    right = cam.matrix_world.to_3x3().col[0]
    across = (right.x, right.y)
    exhaust.pad_cloud(col, exhaust.deflector_lobes(across, scale=0.8), density=2.5,
                      glow_at=(at.x, at.y, 1.5), glow=2.0)

    return root


def volumes():
    sc = bpy.context.scene
    sc.eevee.use_volume_custom_range = True
    sc.eevee.volumetric_start = 35.0
    sc.eevee.volumetric_end = 110.0
    sc.eevee.volumetric_tile_size = "2"
    sc.eevee.volumetric_samples = 128


if __name__ == "__main__":
    build()
    style_tests.render_settings(samples=128)
    volumes()
    style_tests.render(style_tests.OUT.parent / "liftoff" / "liftoff.png")
