"""Launch Complex 12 at Cape Canaveral (1958-67, the Atlas-Agena's pad for the Rangers and Mariners), for
the Atlas's pad clips: LC-17's build (LC-26's parts: the launch stand, the umbilical mast, the service
tower on its rails, the blockhouse, the scrub) scaled to the Atlas. LC-12's own layout differed (its
umbilical tower was taller and stood apart) *(check against photographs)*: proportions right, details
shared.

The rocket's axis is at the origin; `build(col)` returns the stand's top. The service tower is LC-17's
(`lc17.roll_gantry`), the colliders `lc17.COLLIDERS`.
"""
import common
import lc12_model
import lc17
import pad

MODEL = lc12_model.MODEL     # the user's model of the pad (lc12_model.py): `build`, `roll_gantry` and COLLIDERS hand over

SCALE = 1.8
GANTRY_SCALE = 1.45
STAND_TOP = pad.STAND_TOP * SCALE
COLLIDERS = lc12_model.COLLIDERS if MODEL else lc17.STANDIN_COLLIDERS


def build(col):
    if MODEL:
        return lc12_model.build(col)
    old = lc17.SCALE, lc17.GANTRY_SCALE
    lc17.SCALE, lc17.GANTRY_SCALE = SCALE, GANTRY_SCALE
    try:
        lc17.build(col, standin=True)
    finally:
        lc17.SCALE, lc17.GANTRY_SCALE = old
    return STAND_TOP


roll_gantry = lc12_model.roll_gantry if MODEL else lc17.standin_roll_gantry


if __name__ == "__main__":
    build(common.collection("lc12"))
