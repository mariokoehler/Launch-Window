"""Luna 3 (the E-2A, October 1959, the first pictures of the Moon's far side): a sealed cylinder with domed ends,
about 1.3 m long and 1.2 m across at its widest, solar cells round its middle, four whip antennas at one
end and two at the other, the camera's port in the end that faced the Moon (Wikipedia's Luna 3; NASA's
NSSDCA page) *(check the proportions)*.

`build(col, parent=None, name="luna3")` returns the root at its middle, +Z towards the camera's end. With the user's
Luna 3 (craft_models.LUNA3_ON, `LW_LUNA3_MODEL=` for ours) the root holds the model's E-2A (`<name>-model-L3_*`) instead,
as flown: whips out, tapes paid out, the porthole's leaves shut (craft_models.luna3_set).
"""
import math

import bmesh
import bpy

import common


def build(col, parent=None, name="luna3"):
    shell = common.material(f"{name}-shell", (0.82, 0.82, 0.8), roughness=0.45, metallic=1.0)
    cells = common.material(f"{name}-cells", (0.05, 0.07, 0.2), roughness=0.3, metallic=0.5)
    rod = common.material(f"{name}-rod", (0.7, 0.7, 0.68), roughness=0.3, metallic=1.0)
    dark = common.material(f"{name}-dark", (0.04, 0.04, 0.05), roughness=0.2)
    root = common.empty(name, col, parent)
    import craft_models
    if craft_models.LUNA3_ON:
        craft_models.luna3_probe(col, root, f"{name}-model-")
        return root
    prof = [(0.0, -0.65), (0.3, -0.62), (0.5, -0.5), (0.6, -0.25), (0.6, 0.25), (0.5, 0.5), (0.3, 0.62), (0.0, 0.65)]
    common.mesh_object(f"{name}-body", common.lathe(prof, 48), col, shell, root, smooth_angle=40)
    common.mesh_object(f"{name}-cells", common.lathe([(0.605, -0.22), (0.605, 0.22)], 48), col, cells, root, smooth_angle=40)
    port = common.mesh_object(f"{name}-port", common.lathe([(0.0, 0.0), (0.12, 0.0), (0.12, 0.03), (0.0, 0.03)], 24), col, dark, root,
                              smooth_angle=50)
    port.location = (0, 0, 0.64)
    whips = bmesh.new()
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        common.beam((0.35 * math.cos(a), 0.35 * math.sin(a), 0.55), (1.2 * math.cos(a), 1.2 * math.sin(a), 1.6), 0.012, whips)
    for k in range(2):
        a = k * math.pi
        common.beam((0.3 * math.cos(a), 0.3 * math.sin(a), -0.58), (0.9 * math.cos(a), 0.9 * math.sin(a), -1.5), 0.012, whips)
    common.mesh_object(f"{name}-whips", whips, col, rod, root)
    return root


if __name__ == "__main__":
    build(common.collection("luna3"))
